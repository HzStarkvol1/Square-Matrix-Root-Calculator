"""Determinant görünümü, matris tersi (A^-1) kuralları ve duyarlı yatay kaydırma testleri."""

import unittest
from fractions import Fraction

from textual.widgets import ContentSwitcher, Input, Static

from linear.app import LinearApp
from linear.domain import MatrixKind, SystemInput, SystemInputError
from linear.domain.determinant import DeterminantMethod, calculate_determinant
from linear.domain.determinant_formatter import (
    format_determinant_overview,
    format_determinant_steps,
    format_determinant_summary,
)
from linear.domain.inverse import (
    InverseMethod,
    InverseStatus,
    calculate_inverse,
    format_inverse_overview,
    format_inverse_steps,
    format_inverse_summary,
    identity_matrix,
    multiply_matrices,
    render_split_augmented_matrix,
)
from linear.domain.matrix_a_parser import parse_matrix_a
from linear.ui.messages import (
    SystemCellUpdated,
    SystemMatrixCleared,
    SystemSizeChanged,
)
from linear.ui.views.cramer import CramerView
from linear.ui.views.determinant import DeterminantView
from linear.ui.views.inverse import InverseView
from linear.ui.views.roots import RootsView
from linear.ui.widgets.nav_menu import NavMenu
from linear.ui.widgets.responsive_scroll import ResponsiveScrollContainer


def _frac_matrix(rows: list[list[int | str]]) -> tuple[tuple[Fraction, ...], ...]:
    """Test matrislerini kısa yoldan kesin `Fraction` matrisine çevirir."""
    return tuple(tuple(Fraction(cell) for cell in row) for row in rows)


# =============================================================================
# 1. A MATRİSİ AYRIŞTIRICI VE DETERMINANT BİÇİMLENDİRİCİ TESTLERİ
# =============================================================================
class MatrixAParserAndDeterminantFormatterTests(unittest.TestCase):
    """`parse_matrix_a` ve `determinant_formatter` birim testleri."""

    def test_parse_matrix_a_ignores_empty_or_invalid_c_vector(self) -> None:
        raw = (
            SystemInput(size=2)
            .cleared(MatrixKind.C)
            .with_cell(MatrixKind.C, 0, 0, "gecersiz")
        )
        matrix_a = parse_matrix_a(raw)
        self.assertEqual(
            matrix_a,
            ((Fraction(2), Fraction(1)), (Fraction(2), Fraction(2))),
        )

    def test_parse_matrix_a_reports_only_a_issues(self) -> None:
        raw = (
            SystemInput(size=2)
            .with_cell(MatrixKind.A, 0, 1, "")
            .with_cell(MatrixKind.A, 1, 0, "xyz")
            .with_cell(MatrixKind.C, 0, 0, "xyz")
        )
        with self.assertRaises(SystemInputError) as ctx:
            parse_matrix_a(raw)
        self.assertEqual([i.location for i in ctx.exception.issues], ["A[1,2]", "A[2,1]"])

    def test_determinant_formatters_include_rule_and_singularity_for_all_sizes(self) -> None:
        base = SystemInput()
        expected_methods = {
            1: DeterminantMethod.SCALAR_1X1,
            2: DeterminantMethod.RULE_2X2,
            3: DeterminantMethod.BASKETWEAVE_3X3,
            4: DeterminantMethod.UPPER_TRIANGULAR,
        }
        for size, expected_method in expected_methods.items():
            matrix_a = parse_matrix_a(base.with_size(size))
            res = calculate_determinant(matrix_a)
            self.assertEqual(res.method, expected_method)

            overview = format_determinant_overview(res)
            steps = format_determinant_steps(res)
            summary = format_determinant_summary(res)

            self.assertIn(expected_method.value, overview)
            self.assertIn("|A| =", overview)
            self.assertIn(expected_method.value, steps)
            self.assertIn("det(A) =", summary)
            self.assertIn("tekil değildir", summary)

    def test_determinant_summary_reports_singular_and_fractional_values(self) -> None:
        singular = _frac_matrix([[1, 2], [2, 4]])
        res_sing = calculate_determinant(singular)
        self.assertEqual(res_sing.value, Fraction(0))
        self.assertIn("tekildir (singular)", format_determinant_summary(res_sing))

        fractional = _frac_matrix([["1/2", 0], [0, "1/3"]])
        res_frac = calculate_determinant(fractional)
        self.assertEqual(res_frac.value, Fraction(1, 6))
        summary = format_determinant_summary(res_frac)
        self.assertIn("1/6", summary)
        self.assertIn("≈", summary)


# =============================================================================
# 2. MATRİS TERSİ (A^-1) ALAN MANTIĞI TESTLERİ
#    1x1 Çarpmaya Göre Ters · 2x2 Theorem 2.14 · 3x3+ [A | In] → [In | A^-1]
# =============================================================================
class MatrixInverseDomainTests(unittest.TestCase):
    """Her boyut için doğru ters alma kuralını ve kesin matematiksel doğruluğu test eder."""

    def test_1x1_inverse_invertible_and_singular(self) -> None:
        # Çarpmaya göre ters: [-3/4]^-1 = [-4/3]
        res = calculate_inverse(_frac_matrix([["-3/4"]]))
        self.assertEqual(res.method, InverseMethod.SCALAR_1X1)
        self.assertTrue(res.is_invertible)
        self.assertEqual(res.status, InverseStatus.INVERTIBLE)
        self.assertEqual(res.inverse, ((Fraction(-4, 3),),))
        assert res.inverse is not None
        self.assertEqual(multiply_matrices(res.matrix, res.inverse), identity_matrix(1))
        self.assertIn("-4/3", format_inverse_summary(res))

        # Tekil 1x1: [0] -> tersi yok
        res_zero = calculate_inverse(_frac_matrix([[0]]))
        self.assertEqual(res_zero.method, InverseMethod.SCALAR_1X1)
        self.assertFalse(res_zero.is_invertible)
        self.assertEqual(res_zero.status, InverseStatus.SINGULAR)
        self.assertIsNone(res_zero.inverse)
        self.assertIn("YOKTUR", format_inverse_summary(res_zero))

    def test_2x2_inverse_uses_theorem_2_14(self) -> None:
        # A = [[4, 7], [2, 6]] -> delta = 24 - 14 = 10
        # A^-1 = (1/10) * [[6, -7], [-2, 4]] = [[3/5, -7/10], [-1/5, 2/5]]
        matrix = _frac_matrix([[4, 7], [2, 6]])
        res = calculate_inverse(matrix)
        self.assertEqual(res.method, InverseMethod.THEOREM_2_14)
        self.assertTrue(res.is_invertible)
        self.assertEqual(res.determinant_value, Fraction(10))
        self.assertEqual(res.adjugate, _frac_matrix([[6, -7], [-2, 4]]))
        expected_inv = _frac_matrix([["3/5", "-7/10"], ["-1/5", "2/5"]])
        self.assertEqual(res.inverse, expected_inv)
        assert res.inverse is not None
        self.assertEqual(multiply_matrices(matrix, res.inverse), identity_matrix(2))
        self.assertEqual(multiply_matrices(res.inverse, matrix), identity_matrix(2))

        overview = format_inverse_overview(res)
        steps = format_inverse_steps(res)
        summary = format_inverse_summary(res)
        self.assertIn("Theorem 2.14", overview)
        self.assertIn("Theorem 2.14", steps)
        self.assertIn("-7/10", summary)

    def test_2x2_singular_matrix_has_no_inverse(self) -> None:
        singular = _frac_matrix([[3, 6], [1, 2]])
        res = calculate_inverse(singular)
        self.assertEqual(res.method, InverseMethod.THEOREM_2_14)
        self.assertFalse(res.is_invertible)
        self.assertEqual(res.status, InverseStatus.SINGULAR)
        self.assertEqual(res.determinant_value, Fraction(0))
        self.assertIsNone(res.inverse)
        self.assertIn("Theorem 2.14", format_inverse_summary(res))
        self.assertIn("YOKTUR", format_inverse_summary(res))

    def test_3x3_and_4x4_default_matrices_use_inverse_method_and_verify_identity(self) -> None:
        base = SystemInput()
        for size in (3, 4):
            matrix_a = parse_matrix_a(base.with_size(size))
            res = calculate_inverse(matrix_a)
            self.assertEqual(res.method, InverseMethod.INVERSE_METHOD)
            self.assertTrue(res.is_invertible)
            self.assertEqual(res.rank, size)
            assert res.inverse is not None
            assert res.initial_augmented is not None
            assert res.rref_augmented is not None

            # Sol n sütun I_n, sağ n sütun A^-1 olmalı
            left_block = tuple(row[:size] for row in res.rref_augmented)
            right_block = tuple(row[size:] for row in res.rref_augmented)
            self.assertEqual(left_block, identity_matrix(size))
            self.assertEqual(right_block, res.inverse)

            # A * A^-1 == I_n ve A^-1 * A == I_n
            self.assertEqual(multiply_matrices(matrix_a, res.inverse), identity_matrix(size))
            self.assertEqual(multiply_matrices(res.inverse, matrix_a), identity_matrix(size))

            # Biçimlendirici kontrolleri
            steps_text = format_inverse_steps(res)
            self.assertIn(f"[ A | I{size} ]", steps_text)
            self.assertIn("RREF", steps_text)
            self.assertIn("│", render_split_augmented_matrix(res.initial_augmented, size))

    def test_3x3_and_4x4_with_row_swaps_and_zero_diagonal(self) -> None:
        perm_3x3 = _frac_matrix(
            [
                [0, 2, 0],
                [0, 0, 4],
                [5, 0, 0],
            ]
        )
        res3 = calculate_inverse(perm_3x3)
        self.assertTrue(res3.is_invertible)
        assert res3.inverse is not None
        self.assertEqual(multiply_matrices(perm_3x3, res3.inverse), identity_matrix(3))
        self.assertEqual(
            res3.inverse,
            _frac_matrix(
                [
                    [0, 0, "1/5"],
                    ["1/2", 0, 0],
                    [0, "1/4", 0],
                ]
            ),
        )

        swap_4x4 = _frac_matrix(
            [
                [0, 1, 2, 0],
                [1, 0, 1, 1],
                [0, 0, 0, 2],
                [0, 1, 0, 1],
            ]
        )
        res4 = calculate_inverse(swap_4x4)
        self.assertTrue(res4.is_invertible)
        assert res4.inverse is not None
        self.assertEqual(multiply_matrices(swap_4x4, res4.inverse), identity_matrix(4))
        self.assertEqual(multiply_matrices(res4.inverse, swap_4x4), identity_matrix(4))

    def test_identity_matrix_requires_no_row_operations(self) -> None:
        ident = identity_matrix(3)
        res = calculate_inverse(ident)
        self.assertTrue(res.is_invertible)
        self.assertEqual(res.inverse, ident)
        self.assertEqual(len(res.row_steps), 0)
        self.assertIn("ek satır işlemi gerekmedi", format_inverse_steps(res))

    def test_singular_3x3_and_4x4_matrices_detected_by_rref(self) -> None:
        # 1. sütun tamamen sıfır olan tekil 3x3 matris
        sing_3x3 = _frac_matrix(
            [
                [0, 1, 2],
                [0, 3, 4],
                [0, 5, 6],
            ]
        )
        res3 = calculate_inverse(sing_3x3)
        self.assertEqual(res3.method, InverseMethod.INVERSE_METHOD)
        self.assertFalse(res3.is_invertible)
        self.assertEqual(res3.status, InverseStatus.SINGULAR)
        self.assertIsNone(res3.inverse)
        self.assertEqual(res3.rank, 2)
        self.assertIn("tekildir (singular)", format_inverse_steps(res3))
        self.assertIn("YOKTUR", format_inverse_summary(res3))

        # Doğrusal bağımlı 4x4 matris
        sing_4x4 = _frac_matrix(
            [
                [1, 2, 3, 4],
                [2, 4, 6, 8],
                [0, 1, 1, 2],
                [1, 0, 2, 1],
            ]
        )
        res4 = calculate_inverse(sing_4x4)
        self.assertFalse(res4.is_invertible)
        self.assertEqual(res4.status, InverseStatus.SINGULAR)
        self.assertIsNone(res4.inverse)
        self.assertLess(res4.rank or 0, 4)

    def test_5x5_matrix_supported_by_inverse_method(self) -> None:
        matrix_5x5 = _frac_matrix(
            [
                [2, 1, 0, 0, 1],
                [4, 5, 1, 0, 2],
                [0, 0, 3, 1, 0],
                [0, 0, 6, 4, 1],
                [0, 0, 0, 0, 2],
            ]
        )
        res = calculate_inverse(matrix_5x5)
        self.assertEqual(res.method, InverseMethod.INVERSE_METHOD)
        self.assertTrue(res.is_invertible)
        assert res.inverse is not None
        self.assertEqual(multiply_matrices(matrix_5x5, res.inverse), identity_matrix(5))
        self.assertEqual(multiply_matrices(res.inverse, matrix_5x5), identity_matrix(5))

    def test_non_square_or_empty_matrix_raises(self) -> None:
        with self.assertRaises(ValueError):
            calculate_inverse(())
        with self.assertRaises(ValueError):
            calculate_inverse(_frac_matrix([[1, 2, 3], [4, 5, 6]]))


# =============================================================================
# 3. TEXTUAL ARAYÜZ VE DUYARLI YATAY KAYDIRMA ENTEGRASYON TESTLERİ
# =============================================================================
class DeterminantInverseAndResponsiveScrollUITests(unittest.IsolatedAsyncioTestCase):
    """Determinant, A^-1 sekmeleri ve yatay kaydırma davranışlarını doğrular."""

    async def test_determinant_and_inverse_tabs_exist_readonly_and_update_live(self) -> None:
        app = LinearApp()
        async with app.run_test(size=(120, 40)) as pilot:
            screen = app.screen
            menu = screen.query_one("#nav-menu", NavMenu)

            # 1) Menüde "Determinant" ve "A^-1" sekmeleri mevcut olmalı
            option_ids = [
                opt.id for opt in menu._options if opt is not None  # noqa: SLF001
            ]
            self.assertIn("determinant", option_ids)
            self.assertIn("inverse", option_ids)
            self.assertIn("cramer", option_ids)

            det_view = screen.query_one("#determinant", DeterminantView)
            inv_view = screen.query_one("#inverse", InverseView)
            self.assertEqual(det_view.META.label, "Determinant")
            self.assertEqual(inv_view.META.label, "A^-1")

            # 2) İki sekme de salt okunur olmalı (hiç Input içermemeli)
            self.assertEqual(len(det_view.query(Input)), 0)
            self.assertEqual(len(inv_view.query(Input)), 0)

            # 3) Varsayılan 3x3 matris için Determinant ve A^-1 çıktıları
            screen.query_one(ContentSwitcher).current = "determinant"
            await pilot.pause()

            det_banner = str(det_view.query_one("#det-banner", Static).render())
            det_summary = str(det_view.query_one("#det-summary", Static).render())
            self.assertIn("3×3", det_banner)
            self.assertIn("Basketweave", det_banner)
            self.assertIn("det(A) = 2", det_summary)

            screen.query_one(ContentSwitcher).current = "inverse"
            await pilot.pause()
            inv_banner = str(inv_view.query_one("#inv-banner", Static).render())
            inv_summary = str(inv_view.query_one("#inv-summary", Static).render())
            self.assertIn("3×3", inv_banner)
            self.assertIn("[A | In]", inv_banner)
            self.assertIn("11/2", inv_summary)
            self.assertIn("-7/2", inv_summary)

            # 4) C matrisi temizlense bile Determinant ve A^-1 çalışmaya devam etmeli
            screen.post_message(SystemMatrixCleared(MatrixKind.C))
            await pilot.pause()
            self.assertIn(
                "det(A) = 2",
                str(det_view.query_one("#det-summary", Static).render()),
            )
            self.assertIn(
                "11/2",
                str(inv_view.query_one("#inv-summary", Static).render()),
            )

            # 5) 2x2 → Determinant pratik kuralı + Inverse Theorem 2.14
            screen.post_message(SystemSizeChanged(2))
            await pilot.pause()
            self.assertIn(
                "a11·a22 - a12·a21",
                str(det_view.query_one("#det-banner", Static).render()),
            )
            self.assertIn(
                "Theorem 2.14",
                str(inv_view.query_one("#inv-banner", Static).render()),
            )
            self.assertIn(
                "-1/2",
                str(inv_view.query_one("#inv-summary", Static).render()),
            )

            # 6) 1x1 → Doğrudan değer kuralı + Çarpmaya göre ters
            screen.post_message(SystemSizeChanged(1))
            await pilot.pause()
            self.assertIn(
                "det = a11",
                str(det_view.query_one("#det-banner", Static).render()),
            )
            self.assertIn(
                "1 / a11",
                str(inv_view.query_one("#inv-banner", Static).render()),
            )
            self.assertIn(
                "1/2",
                str(inv_view.query_one("#inv-summary", Static).render()),
            )

            # 7) Tekil 1x1 ([0]) → det(A) = 0 ve A^-1 YOKTUR
            screen.post_message(SystemCellUpdated(MatrixKind.A, 0, 0, "0"))
            await pilot.pause()
            self.assertIn(
                "det(A) = 0",
                str(det_view.query_one("#det-summary", Static).render()),
            )
            self.assertIn(
                "YOKTUR",
                str(inv_view.query_one("#inv-summary", Static).render()),
            )

            # 8) Hatalı A hücresi girildiğinde çökmeden konum bildirimi
            screen.post_message(SystemCellUpdated(MatrixKind.A, 0, 0, "abc"))
            await pilot.pause()
            self.assertIn(
                "A[1,1]",
                str(det_view.query_one("#det-overview", Static).render()),
            )
            self.assertIn(
                "A[1,1]",
                str(inv_view.query_one("#inv-overview", Static).render()),
            )

    async def test_responsive_horizontal_scroll_on_narrow_screen(self) -> None:
        app = LinearApp()
        # Dar terminal boyutu (64 sütun): 4x4 [A | I4] ve formüller ekrana sığmaz,
        # yatay kaydırma otomatik etkinleşmeli ve klavyeyle sağa/sola kayabilmelidir.
        async with app.run_test(size=(64, 24)) as pilot:
            screen = app.screen
            menu = screen.query_one("#nav-menu", NavMenu)

            screen.post_message(SystemSizeChanged(4))
            screen.query_one(ContentSwitcher).current = "inverse"
            await pilot.pause()

            inv_view = screen.query_one("#inverse", InverseView)
            body = inv_view.query_one(".view-body", ResponsiveScrollContainer)
            self.assertGreater(body.max_scroll_x, 0)
            self.assertEqual(body.scroll_x, 0)

            # İçerik alanına odaklanıp sağ ok ile sağa kaydır
            body.focus()
            await pilot.pause()
            await pilot.press("right")
            await pilot.pause()
            self.assertGreater(body.scroll_x, 0)

            # Sol ok ile tekrar sola (0'a) kaydır
            await pilot.press("left")
            await pilot.pause()
            self.assertEqual(body.scroll_x, 0)

            # En soldayken (scroll_x == 0) tekrar sol ok menüye döndürmeli
            await pilot.press("left")
            await pilot.pause()
            self.assertIs(app.focused, menu)

            # Sağa kaydırılmış durumdayken Esc doğrudan menüye döndürmeli
            body.focus()
            await pilot.pause()
            await pilot.press("right")
            await pilot.pause()
            self.assertGreater(body.scroll_x, 0)
            await pilot.press("escape")
            await pilot.pause()
            self.assertIs(app.focused, menu)

            # Determinant sekmesinde de dar ekranda yatay kaydırma aktif olmalı
            screen.query_one(ContentSwitcher).current = "determinant"
            await pilot.pause()
            det_view = screen.query_one("#determinant", DeterminantView)
            det_body = det_view.query_one(".view-body", ResponsiveScrollContainer)
            self.assertGreater(det_body.max_scroll_x, 0)

            # Mevcut görünümler (Cramer, Kökler) kodları değiştirilmeden yükseltilmiş olmalı
            cramer_view = screen.query_one("#cramer", CramerView)
            self.assertIsInstance(
                cramer_view.query_one(".view-body"),
                ResponsiveScrollContainer,
            )
            roots_view = screen.query_one("#roots", RootsView)
            self.assertIsInstance(
                roots_view.query_one(".view-body"),
                ResponsiveScrollContainer,
            )


if __name__ == "__main__":
    unittest.main()
