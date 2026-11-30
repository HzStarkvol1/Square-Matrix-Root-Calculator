"""1x1 kare matrisler için ters alma kuralı (çarpmaya göre ters).

Kural:
    A = [a11] matrisi için:
      * a11 ≠ 0 ise A⁻¹ = [1 / a11] (girdinin çarpmaya göre tersi).
      * a11 = 0 ise 1 / 0 tanımsızdır; A tekildir (singular) ve tersi yoktur.
"""

from fractions import Fraction

from linear.domain.inverse.models import (
    InverseMethod,
    InverseResult,
    InverseStatus,
    InverseStep,
)
from linear.domain.models import Matrix
from linear.domain.numbers import format_approx, format_number


def _format_exact_with_approx(value: Fraction) -> str:
    exact = format_number(value)
    if value.denominator == 1:
        return exact
    return f"{exact}  (≈ {format_approx(value)})"


def _paren(value: Fraction) -> str:
    text = format_number(value)
    if value < 0 or value.denominator != 1:
        return f"({text})"
    return text


# =============================================================================
# 1x1 MATRİS TERSİ HESAPLAYICI
# =============================================================================
def inverse_1x1(matrix: Matrix) -> InverseResult:
    """1x1 matrisin tersini, tek girdinin çarpmaya göre tersini alarak hesaplar.

    Args:
        matrix: 1x1 boyutunda kare matris.

    Raises:
        ValueError: Matris 1x1 boyutunda değilse.
    """
    if len(matrix) != 1 or len(matrix[0]) != 1:
        raise ValueError("inverse_1x1 yalnızca 1x1 matrisler için kullanılabilir.")

    a11 = matrix[0][0]
    a11_text = format_number(a11)

    if a11 == 0:
        steps = (
            InverseStep(
                title="1) 1×1 Ters Alma Kuralı",
                detail="A = [a11] matrisinin tersi, a11 ≠ 0 koşuluyla girdinin çarpmaya göre tersidir: A⁻¹ = [1 / a11]",
            ),
            InverseStep(
                title="2) Tekillik Kontrolü",
                detail=(
                    f"a11 = {a11_text} = 0 olduğundan 1 / a11 = 1 / 0 tanımsızdır.\n"
                    "Bu nedenle A matrisi tekildir (singular) ve tersi (A⁻¹) yoktur."
                ),
            ),
        )
        return InverseResult(
            matrix=matrix,
            size=1,
            method=InverseMethod.SCALAR_1X1,
            status=InverseStatus.SINGULAR,
            inverse=None,
            steps=steps,
            determinant_value=Fraction(0),
        )

    inv_entry = Fraction(1, 1) / a11
    inverse_matrix: Matrix = ((inv_entry,),)

    steps = (
        InverseStep(
            title="1) 1×1 Ters Alma Kuralı",
            detail="A = [a11] matrisinin tersi, a11 ≠ 0 koşuluyla girdinin çarpmaya göre tersidir: A⁻¹ = [1 / a11]",
        ),
        InverseStep(
            title="2) Çarpmaya Göre Tersin Hesaplanması",
            detail=(
                f"a11 = {a11_text} ≠ 0 olduğundan A matrisi tersinebilirdir.\n"
                f"1 / a11 = 1 / {_paren(a11)} = {_format_exact_with_approx(inv_entry)}"
            ),
        ),
        InverseStep(
            title="3) Sonuç (A⁻¹)",
            detail=f"A⁻¹ = [ {format_number(inv_entry)} ]",
        ),
    )

    return InverseResult(
        matrix=matrix,
        size=1,
        method=InverseMethod.SCALAR_1X1,
        status=InverseStatus.INVERTIBLE,
        inverse=inverse_matrix,
        steps=steps,
        determinant_value=a11,
    )
