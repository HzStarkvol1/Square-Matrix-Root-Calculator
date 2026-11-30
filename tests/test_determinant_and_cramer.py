"""Determinant kuralları, Cramer Metodu çözücüsü ve CramerView arayüz testleri."""

import unittest
from fractions import Fraction

from textual.widgets import ContentSwitcher, Input, Static

from linear.app import LinearApp
from linear.domain import MatrixKind, SystemInput, parse_system, solve
from linear.domain.cramer import (
    CramerStatus,
    format_column_entry_block,
    format_cramer_roots_summary,
    format_determinant_block,
    solve_cramer,
)
from linear.domain.determinant import (
    DeterminantMethod,
    calculate_determinant,
)
from linear.ui.messages import SystemCellUpdated, SystemSizeChanged
from linear.ui.views.cramer import CramerView
from linear.ui.widgets.nav_menu import NavMenu


def _frac_matrix(rows: list[list[int | str]]) -> tuple[tuple[Fraction, ...], ...]:
    """Test matrislerini kısa yoldan `Fraction` matrisine çeviren yardımcı."""
    return tuple(tuple(Fraction(cell) for cell in row) for row in rows)


# =============================================================================
# 1. DETERMINANT KURALLARI TESTLERİ (1x1, 2x2, 3x3 BASKETWEAVE, 4x4+ ÜST ÜÇGEN)
# =============================================================================
class DeterminantRuleTests(unittest.TestCase):
    """Her boyut için doğru determinant kuralının uygulandığını doğrular."""

    def test_1x1_determinant_returns_entry_itself(self) -> None:
        matrix = _frac_matrix([["-7/3"]])
        result = calculate_determinant(matrix)
        self.assertEqual(result.method, DeterminantMethod.SCALAR_1X1)
        self.assertEqual(result.value, Fraction(-7, 3))
        self.assertTrue(any("-7/3" in step.detail for step in result.steps))

    def test_2x2_determinant_uses_practical_rule(self) -> None:
        # det([[3, 5], [2, 4]]) = 3*4 - 5*2 = 12 - 10 = 2
        matrix = _frac_matrix([[3, 5], [2, 4]])
        result = calculate_determinant(matrix)
        self.assertEqual(result.method, DeterminantMethod.RULE_2X2)
        self.assertEqual(result.value, Fraction(2))
        joined = "\n".join(step.detail for step in result.steps)
        self.assertIn("a11·a22 - a12·a21", joined)
        self.assertIn("12", joined)
        self.assertIn("10", joined)

    def test_3x3_determinant_uses_basketweave_rule(self) -> None:
        # Varsayılan 3x3 A matrisi: det = 20 - 18 = 2
        system = parse_system(SystemInput(size=3))
        result = calculate_determinant(system.a)
        self.assertEqual(result.method, DeterminantMethod.BASKETWEAVE_3X3)
        self.assertEqual(result.value, Fraction(2))
        joined = "\n".join(f"{s.title}\n{s.detail}" for s in result.steps)
        self.assertIn("Basketweave", joined)
        self.assertIn("P  =", joined)
        self.assertIn("N  =", joined)
        self.assertIn("20", joined)
        self.assertIn("18", joined)

    def test_4x4_determinant_uses_upper_triangular_no_swap(self) -> None:
        # Varsayılan 4x4 A matrisi: det = 2, satır değişimi yok
        system = parse_system(SystemInput(size=4))
        result = calculate_determinant(system.a)
        self.assertEqual(result.method, DeterminantMethod.UPPER_TRIANGULAR)
        self.assertEqual(result.value, Fraction(2))
        self.assertEqual(result.swap_count, 0)
        assert result.upper_matrix is not None
        # Köşegenin altı tamamen 0 olmalı
        for r in range(4):
            for c in range(r):
                self.assertEqual(result.upper_matrix[r][c], 0)

    def test_4x4_upper_triangular_respects_row_swap_sign(self) -> None:
        # Tek satır değişimi gerektiren 4x4 matris (ilk sütunda a11=0)
        one_swap = _frac_matrix(
            [
                [0, 2, 0, 0],
                [3, 0, 0, 0],
                [0, 0, 4, 0],
                [0, 0, 0, 5],
            ]
        )
        res_odd = calculate_determinant(one_swap)
        self.assertEqual(res_odd.method, DeterminantMethod.UPPER_TRIANGULAR)
        self.assertEqual(res_odd.swap_count, 1)
        # (-1)^1 * (3 * 2 * 4 * 5) = -120
        self.assertEqual(res_odd.value, Fraction(-120))

        # İki satır değişimi gerektiren 4x4 matris → işaret (+1)
        two_swaps = _frac_matrix(
            [
                [0, 2, 0, 0],
                [3, 0, 0, 0],
                [0, 0, 0, 5],
                [0, 0, 4, 0],
            ]
        )
        res_even = calculate_determinant(two_swaps)
        self.assertEqual(res_even.swap_count, 2)
        # (-1)^2 * (3 * 2 * 4 * 5) = +120
        self.assertEqual(res_even.value, Fraction(120))

    def test_4x4_singular_matrix_returns_zero_and_valid_upper(self) -> None:
        singular = _frac_matrix(
            [
                [1, 2, 3, 4],
                [2, 4, 6, 8],
                [0, 1, 1, 2],
                [1, 0, 2, 1],
            ]
        )
        result = calculate_determinant(singular)
        self.assertEqual(result.value, Fraction(0))
        assert result.upper_matrix is not None
        for r in range(4):
            for c in range(r):
                self.assertEqual(result.upper_matrix[r][c], 0)

    def test_5x5_matrix_uses_upper_triangular_method(self) -> None:
        # 5x5 üçgen/genel matris testi (4x4'ten büyük matrisler için doğrulama)
        matrix_5x5 = _frac_matrix(
            [
                [2, 1, 0, 0, 1],
                [4, 5, 1, 0, 2],
                [0, 0, 3, 1, 0],
                [0, 0, 6, 4, 1],
                [0, 0, 0, 0, 2],
            ]
        )
        # Blok yapı: det([[2,1],[4,5]])=6, det([[3,1],[6,4]])=6, son pivot=2 → 6*6*2=72
        result = calculate_determinant(matrix_5x5)
        self.assertEqual(result.method, DeterminantMethod.UPPER_TRIANGULAR)
        self.assertEqual(result.value, Fraction(72))

    def test_non_square_or_empty_matrix_raises(self) -> None:
        with self.assertRaises(ValueError):
            calculate_determinant(())
        with self.assertRaises(ValueError):
            calculate_determinant(_frac_matrix([[1, 2, 3], [4, 5, 6]]))


# =============================================================================
# 2. CRAMER METODU ÇÖZÜCÜ VE BİÇİMLENDİRME TESTLERİ
# =============================================================================
class CramerSolverTests(unittest.TestCase):
    """Cramer Metodu çözümlerinin Gauss-Jordan ile birebir uyumlu olduğunu doğrular."""

    def test_cramer_matches_gauss_jordan_for_all_default_sizes(self) -> None:
        base = SystemInput()
        for size in (1, 2, 3, 4):
            linear_system = parse_system(base.with_size(size))
            gj_result = solve(linear_system)
            cramer_result = solve_cramer(linear_system)

            self.assertEqual(cramer_result.status, CramerStatus.UNIQUE)
            self.assertEqual(cramer_result.roots, gj_result.roots)
            self.assertEqual(len(cramer_result.entries), size)

            # Biçimlendirici çıktıların boş olmadığını ve temel başlıkları içerdiğini kontrol et
            det_a_text = format_determinant_block("A", cramer_result.det_a)
            self.assertIn("det(A)", det_a_text)
            for entry in cramer_result.entries:
                block = format_column_entry_block(entry, cramer_result.det_a.value)
                self.assertIn(entry.variable_name, block)
            summary = format_cramer_roots_summary(cramer_result)
            self.assertIn("Kökler:", summary)

    def test_cramer_fractional_roots(self) -> None:
        # 2x1 + x2 = 1, x1 + 2x2 = 2 → det(A) = 3, det(A1) = 0, det(A2) = 3 → x1=0, x2=1
        # 3x1 + x2 = 2, x1 + 2x2 = 5 → det(A) = 5, det(A1) = -1, det(A2) = 13 → x1=-1/5, x2=13/5
        raw = (
            SystemInput(size=2)
            .with_cell(MatrixKind.A, 0, 0, "3")
            .with_cell(MatrixKind.A, 0, 1, "1")
            .with_cell(MatrixKind.A, 1, 0, "1")
            .with_cell(MatrixKind.A, 1, 1, "2")
            .with_cell(MatrixKind.C, 0, 0, "2")
            .with_cell(MatrixKind.C, 1, 0, "5")
        )
        res = solve_cramer(parse_system(raw))
        self.assertEqual(res.status, CramerStatus.UNIQUE)
        self.assertEqual(res.det_a.value, Fraction(5))
        self.assertEqual(res.roots, (Fraction(-1, 5), Fraction(13, 5)))
        summary = format_cramer_roots_summary(res)
        self.assertIn("-1/5", summary)
        self.assertIn("13/5", summary)

    def test_cramer_singular_inconsistent_and_indeterminate(self) -> None:
        # Tutarsız: x1 + x2 = 1, 2x1 + 2x2 = 5 → det(A)=0, det(A1)=-3, det(A2)=3
        inconsistent = (
            SystemInput(size=2)
            .with_cell(MatrixKind.A, 0, 0, "1")
            .with_cell(MatrixKind.A, 0, 1, "1")
            .with_cell(MatrixKind.A, 1, 0, "2")
            .with_cell(MatrixKind.A, 1, 1, "2")
            .with_cell(MatrixKind.C, 0, 0, "1")
            .with_cell(MatrixKind.C, 1, 0, "5")
        )
        res_inc = solve_cramer(parse_system(inconsistent))
        self.assertEqual(res_inc.det_a.value, 0)
        self.assertEqual(res_inc.status, CramerStatus.SINGULAR_INCONSISTENT)
        self.assertIsNone(res_inc.roots)
        self.assertIn("tutarsızdır", format_cramer_roots_summary(res_inc))

        # Bağımlı: x1 + x2 = 1, 2x1 + 2x2 = 2 → det(A)=0, det(A1)=0, det(A2)=0
        indeterminate = inconsistent.with_cell(MatrixKind.C, 1, 0, "2")
        res_ind = solve_cramer(parse_system(indeterminate))
        self.assertEqual(res_ind.det_a.value, 0)
        self.assertEqual(res_ind.status, CramerStatus.SINGULAR_INDETERMINATE)
        self.assertIsNone(res_ind.roots)
        self.assertIn("tekil", format_cramer_roots_summary(res_ind))


# =============================================================================
# 3. TEXTUAL ARAYÜZ ENTEGRASYON TESTLERİ ("Cramer Metodu" SEKMESİ)
# =============================================================================
class CramerViewUITests(unittest.IsolatedAsyncioTestCase):
    """Menüde 'Cramer Metodu' sekmesinin salt okunur çalıştığını doğrular."""

    async def test_cramer_tab_exists_is_readonly_and_updates_live(self) -> None:
        app = LinearApp()
        async with app.run_test(size=(120, 40)) as pilot:
            screen = app.screen
            menu = screen.query_one("#nav-menu", NavMenu)

            # 1) Menüde "Cramer Metodu" sekmesi mevcut olmalı
            option_ids = [
                opt.id for opt in menu._options if opt is not None  # noqa: SLF001
            ]
            self.assertIn("cramer", option_ids)

            # 2) CramerView salt okunur olmalı (hiç Input bileşeni içermemeli)
            cramer_view = screen.query_one("#cramer", CramerView)
            self.assertEqual(cramer_view.META.label, "Cramer Metodu")
            self.assertEqual(len(cramer_view.query(Input)), 0)

            # 3) Sekmeye geçiş ve varsayılan 3x3 (Basketweave) çıktısının kontrolü
            screen.query_one(ContentSwitcher).current = "cramer"
            await pilot.pause()

            banner_text = str(cramer_view.query_one("#cramer-banner", Static).render())
            self.assertIn("3x3", banner_text)
            self.assertIn("Basketweave", banner_text)

            roots_text = str(cramer_view.query_one("#cramer-roots", Static).render())
            self.assertIn("x1 = 4", roots_text)
            self.assertIn("x2 = -2", roots_text)
            self.assertIn("x3 = 2", roots_text)

            # 4) Boyut 4x4 yapıldığında Üst Üçgen kuralına otomatik geçiş
            screen.post_message(SystemSizeChanged(4))
            await pilot.pause()

            banner_4x4 = str(cramer_view.query_one("#cramer-banner", Static).render())
            self.assertIn("4x4", banner_4x4)
            self.assertIn("Üst Üçgen", banner_4x4)
            roots_4x4 = str(cramer_view.query_one("#cramer-roots", Static).render())
            self.assertIn("x1 = -1", roots_4x4)
            self.assertIn("x2 = 4", roots_4x4)
            self.assertIn("x3 = 0", roots_4x4)
            self.assertIn("x4 = 2", roots_4x4)

            # 5) Boyut 2x2 yapıldığında a11·a22 - a12·a21 kuralı ve canlı güncelleme
            screen.post_message(SystemSizeChanged(2))
            await pilot.pause()
            banner_2x2 = str(cramer_view.query_one("#cramer-banner", Static).render())
            self.assertIn("a11·a22 - a12·a21", banner_2x2)

            # 6) Geçersiz hücre girildiğinde uygulama çökmeden uyarı göstermeli
            screen.post_message(SystemCellUpdated(MatrixKind.A, 0, 0, "abc"))
            await pilot.pause()
            overview_err = str(
                cramer_view.query_one("#cramer-system-overview", Static).render()
            )
            self.assertIn("A[1,1]", overview_err)


if __name__ == "__main__":
    unittest.main()
