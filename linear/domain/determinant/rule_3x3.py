"""3x3 kare matrisler için Basketweave (Sarrus / Sepet Örgüsü) determinant kuralı.

Kural:
    İlk iki sütun matrisin sağına tekrarlanarak 3 pozitif (aşağı-sağ)
    ve 3 negatif (aşağı-sol) çapraz çarpım hesaplanır:

        a11  a12  a13 │ a11  a12
        a21  a22  a23 │ a21  a22
        a31  a32  a33 │ a31  a32

    Pozitif çarpımlar (P):
        p1 = a11 · a22 · a33
        p2 = a12 · a23 · a31
        p3 = a13 · a21 · a32
        P  = p1 + p2 + p3

    Negatif çarpımlar (N):
        n1 = a13 · a22 · a31
        n2 = a11 · a23 · a32
        n3 = a12 · a21 · a33
        N  = n1 + n2 + n3

    Determinant:
        det = P - N
"""

from fractions import Fraction

from linear.domain.determinant.models import (
    DeterminantMethod,
    DeterminantResult,
    DeterminantStep,
)
from linear.domain.models import Matrix
from linear.domain.numbers import format_number


# =============================================================================
# YARDIMCI BİÇİMLENDİRME FONKSİYONLARI
# =============================================================================
def _paren(value: Fraction) -> str:
    """Negatif veya kesirli değerleri çarpma/toplama içinde parantezleyerek netleştirir."""
    text = format_number(value)
    if value < 0 or value.denominator != 1:
        return f"({text})"
    return text


def _render_basketweave_table(matrix: Matrix) -> str:
    """İlk iki sütunu sağa eklenmiş 3x5 Basketweave yardımcı tablosunu metin olarak çizer."""
    # Her satır için [c0, c1, c2] + [c0, c1] metin hücreleri oluşturulur.
    left_rows = [[format_number(val) for val in row] for row in matrix]
    ext_rows = [[format_number(row[0]), format_number(row[1])] for row in matrix]

    left_widths = [max(len(left_rows[r][c]) for r in range(3)) for c in range(3)]
    ext_widths = [max(len(ext_rows[r][c]) for r in range(3)) for c in range(2)]

    lines: list[str] = []
    for r in range(3):
        left_part = "  ".join(left_rows[r][c].rjust(left_widths[c]) for c in range(3))
        ext_part = "  ".join(ext_rows[r][c].rjust(ext_widths[c]) for c in range(2))
        lines.append(f"  {left_part}  │  {ext_part}")
    return "\n".join(lines)


# =============================================================================
# 3x3 BASKETWEAVE DETERMINANT HESAPLAYICI
# =============================================================================
def determinant_3x3_basketweave(matrix: Matrix) -> DeterminantResult:
    """3x3 matrisin determinantını Basketweave (sepet örgüsü) kuralıyla hesaplar.

    Args:
        matrix: 3x3 boyutunda kare matris.

    Raises:
        ValueError: Matris 3x3 boyutunda değilse.
    """
    # --- Girdi boyutu doğrulaması ---
    if len(matrix) != 3 or any(len(row) != 3 for row in matrix):
        raise ValueError(
            "determinant_3x3_basketweave yalnızca 3x3 matrisler için kullanılabilir."
        )

    # --- 3x3 matris elemanlarının okunaklı isimlere ayrıştırılması ---
    a11, a12, a13 = matrix[0]
    a21, a22, a23 = matrix[1]
    a31, a32, a33 = matrix[2]

    # --- 1. Pozitif (aşağı-sağ) çapraz çarpımlar ---
    p1 = a11 * a22 * a33
    p2 = a12 * a23 * a31
    p3 = a13 * a21 * a32
    positive_sum = p1 + p2 + p3

    # --- 2. Negatif (aşağı-sol) çapraz çarpımlar ---
    n1 = a13 * a22 * a31
    n2 = a11 * a23 * a32
    n3 = a12 * a21 * a33
    negative_sum = n1 + n2 + n3

    # --- 3. Son determinant değeri (P - N) ---
    det_value = positive_sum - negative_sum

    # --- İşlem işlem adımların hazırlanması ---
    basketweave_visual = _render_basketweave_table(matrix)

    positive_detail = "\n".join(
        [
            f"p1 = a11·a22·a33 = {_paren(a11)} · {_paren(a22)} · {_paren(a33)} = {format_number(p1)}",
            f"p2 = a12·a23·a31 = {_paren(a12)} · {_paren(a23)} · {_paren(a31)} = {format_number(p2)}",
            f"p3 = a13·a21·a32 = {_paren(a13)} · {_paren(a21)} · {_paren(a32)} = {format_number(p3)}",
            (
                f"P  = p1 + p2 + p3 = {_paren(p1)} + {_paren(p2)} + {_paren(p3)} "
                f"= {format_number(positive_sum)}"
            ),
        ]
    )

    negative_detail = "\n".join(
        [
            f"n1 = a13·a22·a31 = {_paren(a13)} · {_paren(a22)} · {_paren(a31)} = {format_number(n1)}",
            f"n2 = a11·a23·a32 = {_paren(a11)} · {_paren(a23)} · {_paren(a32)} = {format_number(n2)}",
            f"n3 = a12·a21·a33 = {_paren(a12)} · {_paren(a21)} · {_paren(a33)} = {format_number(n3)}",
            (
                f"N  = n1 + n2 + n3 = {_paren(n1)} + {_paren(n2)} + {_paren(n3)} "
                f"= {format_number(negative_sum)}"
            ),
        ]
    )

    steps = (
        DeterminantStep(
            title="Basketweave Genişletilmiş Tablo (İlk 2 Sütun Tekrarı)",
            detail=basketweave_visual,
        ),
        DeterminantStep(
            title="Pozitif (↘) Çapraz Çarpımlar Toplamı (P)",
            detail=positive_detail,
        ),
        DeterminantStep(
            title="Negatif (↙) Çapraz Çarpımlar Toplamı (N)",
            detail=negative_detail,
        ),
        DeterminantStep(
            title="Sonuç (det = P - N)",
            detail=(
                f"det = {_paren(positive_sum)} - {_paren(negative_sum)} "
                f"= {format_number(det_value)}"
            ),
        ),
    )

    return DeterminantResult(
        matrix=matrix,
        size=3,
        method=DeterminantMethod.BASKETWEAVE_3X3,
        value=det_value,
        steps=steps,
    )
