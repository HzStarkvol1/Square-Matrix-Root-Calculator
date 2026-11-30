"""2x2 kare matrisler için Theorem 2.14 ters alma kuralı.

Theorem 2.14:
    A = ⎡ a  b ⎤  matrisinin tersi ancak ve ancak  δ = ad - bc ≠ 0  ise vardır.
        ⎣ c  d ⎦
    Bu durumda:
        A⁻¹ = (1 / δ) · ⎡  d  -b ⎤
                        ⎣ -c   a ⎦
"""

from fractions import Fraction

from linear.domain.formatting import render_matrix
from linear.domain.inverse.models import (
    InverseMethod,
    InverseResult,
    InverseStatus,
    InverseStep,
)
from linear.domain.models import Matrix
from linear.domain.numbers import format_number


def _paren(value: Fraction) -> str:
    """Negatif veya kesirli değerleri formüllerde parantez içine alır."""
    text = format_number(value)
    if value < 0 or value.denominator != 1:
        return f"({text})"
    return text


def _render_scalar_times_matrix(scalar_label: str, matrix: Matrix) -> str:
    """`scalar · [matrix]` ifadesini orta satırdan hizalı biçimde çizer."""
    mat_lines = render_matrix(matrix).splitlines()
    mid = (len(mat_lines) - 1) // 2
    prefix_full = f"{scalar_label} · "
    blank = " " * len(prefix_full)
    return "\n".join(
        f"{prefix_full if idx == mid else blank}{line}"
        for idx, line in enumerate(mat_lines)
    )


# =============================================================================
# 2x2 MATRİS TERSİ HESAPLAYICI (THEOREM 2.14)
# =============================================================================
def inverse_2x2_theorem_2_14(matrix: Matrix) -> InverseResult:
    """2x2 matrisin tersini determinant kullanarak Theorem 2.14 formülüyle hesaplar.

    Args:
        matrix: 2x2 boyutunda kare matris.

    Raises:
        ValueError: Matris 2x2 boyutunda değilse.
    """
    if len(matrix) != 2 or any(len(row) != 2 for row in matrix):
        raise ValueError(
            "inverse_2x2_theorem_2_14 yalnızca 2x2 matrisler için kullanılabilir."
        )

    # --- Theorem 2.14 notasyonuyla elemanların ayrıştırılması ---
    a, b = matrix[0]
    c, d = matrix[1]

    # --- 1. Determinant (δ = ad - bc) hesabı ---
    ad = a * d
    bc = b * c
    delta = ad - bc

    # --- 2. Ek matris (adjugate): [[d, -b], [-c, a]] ---
    adjugate: Matrix = (
        (d, -b),
        (-c, a),
    )

    theorem_step = InverseStep(
        title="1) Theorem 2.14 — 2×2 Matris Tersi Formülü",
        detail=(
            "A = [a  b ; c  d] matrisinin tersi ancak ve ancak δ = det(A) = ad - bc ≠ 0 ise vardır.\n"
            "Bu durumda:  A⁻¹ = (1 / δ) · [ d  -b ; -c  a ]"
        ),
    )

    det_step = InverseStep(
        title="2) Determinant (δ = ad - bc) Hesabı",
        detail=(
            f"a = {format_number(a)},  b = {format_number(b)},  "
            f"c = {format_number(c)},  d = {format_number(d)}\n"
            f"a·d = {_paren(a)} · {_paren(d)} = {format_number(ad)}\n"
            f"b·c = {_paren(b)} · {_paren(c)} = {format_number(bc)}\n"
            f"δ = ad - bc = {_paren(ad)} - {_paren(bc)} = {format_number(delta)}"
        ),
    )

    # --- Durum A: δ == 0 → Matris tekildir, tersi yoktur ---
    if delta == 0:
        singular_step = InverseStep(
            title="3) Tekillik Sonucu (Theorem 2.14)",
            detail=(
                "δ = ad - bc = 0 olduğundan (1 / δ) tanımsızdır.\n"
                "Theorem 2.14 gereği A matrisi tekildir (singular) ve tersi (A⁻¹) yoktur."
            ),
        )
        return InverseResult(
            matrix=matrix,
            size=2,
            method=InverseMethod.THEOREM_2_14,
            status=InverseStatus.SINGULAR,
            inverse=None,
            steps=(theorem_step, det_step, singular_step),
            determinant_value=delta,
            adjugate=adjugate,
        )

    # --- Durum B: δ != 0 → A⁻¹ = (1/δ) · adj(A) kesin hesaplanır ---
    inv_factor = Fraction(1, 1) / delta
    inverse_matrix: Matrix = (
        (d / delta, -b / delta),
        (-c / delta, a / delta),
    )

    scalar_expr = f"1 / {_paren(delta)}"
    if inv_factor.denominator == 1 or delta.denominator != 1:
        scalar_label = f"{scalar_expr} = {format_number(inv_factor)}"
    else:
        scalar_label = format_number(inv_factor)

    formula_step = InverseStep(
        title="3) Ek Matris Oluşturma ve (1 / δ) ile Çarpım",
        detail=(
            f"δ = {format_number(delta)} ≠ 0 olduğundan tersi vardır.\n"
            "Ana köşegen elemanları yer değiştirir (a ↔ d), ters köşegenin işareti değişir (-b, -c):\n\n"
            + _render_scalar_times_matrix(f"A⁻¹ = ({scalar_label})", adjugate)
        ),
    )

    result_step = InverseStep(
        title="4) Eleman Eleman Çarpım Sonucu (A⁻¹)",
        detail=(
            f"(1,1): {_paren(d)} / {_paren(delta)} = {format_number(inverse_matrix[0][0])}\n"
            f"(1,2): {_paren(-b)} / {_paren(delta)} = {format_number(inverse_matrix[0][1])}\n"
            f"(2,1): {_paren(-c)} / {_paren(delta)} = {format_number(inverse_matrix[1][0])}\n"
            f"(2,2): {_paren(a)} / {_paren(delta)} = {format_number(inverse_matrix[1][1])}\n\n"
            + render_matrix(inverse_matrix)
        ),
    )

    return InverseResult(
        matrix=matrix,
        size=2,
        method=InverseMethod.THEOREM_2_14,
        status=InverseStatus.INVERTIBLE,
        inverse=inverse_matrix,
        steps=(theorem_step, det_step, formula_step, result_step),
        determinant_value=delta,
        adjugate=adjugate,
    )
