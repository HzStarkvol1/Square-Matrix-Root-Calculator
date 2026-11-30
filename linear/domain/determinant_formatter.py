"""Determinant sekmesi için anlaşılır ve okunaklı metin biçimlendiricileri.

Bu modül tamamen saf (UI'den bağımsız) fonksiyonlar içerir; mevcut
`linear.domain.determinant` paketinin ürettiği `DeterminantResult` verilerini
mevcut dosyalarda değişiklik yapmadan salt okunur sunum bloklarına dönüştürür.
"""

from collections.abc import Sequence
from fractions import Fraction

from linear.domain.determinant.models import DeterminantMethod, DeterminantResult
from linear.domain.formatting import render_matrix
from linear.domain.models import Matrix
from linear.domain.numbers import format_approx, format_number


# =============================================================================
# 1. YARDIMCI BİÇİMLENDİRME FONKSİYONLARI
# =============================================================================
def _format_value_with_approx(value: Fraction) -> str:
    """Tam sayıyı yalın, kesirli sayıyı ondalık yaklaşığıyla birlikte yazar."""
    exact = format_number(value)
    if value.denominator == 1:
        return exact
    return f"{exact}  (≈ {format_approx(value)})"


def _indent_lines(text: str, prefix: str = "    ") -> str:
    """Çok satırlı metnin her satırına okunaklı girinti ekler."""
    return "\n".join(f"{prefix}{line}" if line else "" for line in text.splitlines())


def render_determinant_bars(matrix: Matrix) -> str:
    """Matrisi determinant dikey çizgileriyle (`│ ... │`) hizalı biçimde çizer."""
    row_count = len(matrix)
    if row_count == 0:
        return "| |"
    str_rows: list[list[str]] = [
        [format_number(val) for val in row] for row in matrix
    ]
    col_count = len(str_rows[0])
    widths = [
        max(len(str_rows[r][c]) for r in range(row_count))
        for c in range(col_count)
    ]
    lines: list[str] = []
    for row in str_rows:
        body = "  ".join(cell.rjust(widths[c]) for c, cell in enumerate(row))
        lines.append(f"│ {body} │")
    return "\n".join(lines)


def describe_rule_explanation(method: DeterminantMethod) -> tuple[str, str]:
    """Seçilen determinant kuralının genel formülünü ve kısa açıklamasını döndürür.

    Returns:
        `(genel_formul, kisa_aciklama)` ikilisi.
    """
    if method is DeterminantMethod.SCALAR_1X1:
        return (
            "det([a11]) = a11",
            "1×1 kare matrislerde determinant, matrisin tek elemanına doğrudan eşittir.",
        )
    if method is DeterminantMethod.RULE_2X2:
        return (
            "det(A) = a11·a22 - a12·a21",
            "2×2 kare matrislerde ana köşegen elemanlarının çarpımından ters köşegen çarpımı çıkarılır.",
        )
    if method is DeterminantMethod.BASKETWEAVE_3X3:
        return (
            "det(A) = (a11·a22·a33 + a12·a23·a31 + a13·a21·a32) - (a13·a22·a31 + a11·a23·a32 + a12·a21·a33)",
            "3×3 kare matrislerde ilk iki sütun sağa tekrarlanır; pozitif (↘) çapraz çarpımlar toplamından (P) negatif (↙) çapraz çarpımlar toplamı (N) çıkarılır.",
        )
    return (
        "det(A) = (-1)^s · u11 · u22 · ... · unn",
        "4×4 ve daha büyük matrislerde temel satır işlemleriyle üst üçgen matris (U) elde edilir; satır değişimi (s) işareti belirler ve ana köşegen çarpılır.",
    )


def _join_side_by_side(left_lines: Sequence[str], right_lines: Sequence[str], gap: str = "    ") -> str:
    """İki çok satırlı bloğu (ör. A ve |A|) aynı taban yüksekliğinde yan yana yerleştirir."""
    height = max(len(left_lines), len(right_lines))
    left_width = max((len(line) for line in left_lines), default=0)
    padded_left = list(left_lines) + [""] * (height - len(left_lines))
    padded_right = list(right_lines) + [""] * (height - len(right_lines))
    return "\n".join(
        f"{l_line.ljust(left_width)}{gap}{r_line}".rstrip()
        for l_line, r_line in zip(padded_left, padded_right, strict=True)
    )


# =============================================================================
# 2. DETERMINANT SEKMESİ BÖLÜM BİÇİMLENDİRİCİLERİ
# =============================================================================
def format_determinant_overview(result: DeterminantResult) -> str:
    """1. Kart: Girilen A matrisini, |A| gösterimini ve kullanılan kuralı üretir."""
    formula, explanation = describe_rule_explanation(result.method)

    matrix_block = [f"A ({result.size}×{result.size}) =", *render_matrix(result.matrix).splitlines()]
    det_bar_block = ["|A| =", *render_determinant_bars(result.matrix).splitlines()]

    lines = [
        _join_side_by_side(matrix_block, det_bar_block, gap="      "),
        "",
        f"Kullanılan Kural : {result.method.value}",
        f"Genel Formül     : {formula}",
        f"Kural Açıklaması : {explanation}",
    ]
    return "\n".join(lines)


def format_determinant_steps(result: DeterminantResult) -> str:
    """2. Kart: Seçilen kurala göre adım adım determinant hesaplamasını metne döker."""
    lines: list[str] = [
        f"Yöntem: {result.method.value}",
        "",
    ]

    for idx, step in enumerate(result.steps, start=1):
        lines.append(f"[{idx}] {step.title}")
        lines.append(_indent_lines(step.detail, prefix="    "))
        if idx < len(result.steps):
            lines.append("")

    return "\n".join(lines)


def format_determinant_summary(result: DeterminantResult) -> str:
    """3. Kart: Son determinant değerini ve tekillik (tersinebilirlik) yorumunu üretir."""
    value_text = _format_value_with_approx(result.value)

    if result.value != 0:
        singularity_note = (
            "Durum   : det(A) ≠ 0  →  A matrisi tekil değildir (non-singular).\n"
            "Yorum   : A matrisinin tersi (A⁻¹) vardır; 'A^-1' sekmesinden adım adım inceleyebilirsiniz."
        )
    else:
        singularity_note = (
            "Durum   : det(A) = 0  →  A matrisi tekildir (singular).\n"
            "Yorum   : A matrisinin tersi (A⁻¹) yoktur ve AX = C sisteminin tekil çözümü bulunmaz."
        )

    return "\n".join(
        [
            f"Kullanılan Kural : {result.method.value}",
            f"Sonuç            : det(A) = {value_text}",
            "",
            singularity_note,
        ]
    )
