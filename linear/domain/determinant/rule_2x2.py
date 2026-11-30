"""2x2 kare matrisler için pratik determinant hesaplama kuralı.

Kural:
    ⎡ a11  a12 ⎤
    ⎣ a21  a22 ⎦  için  det = a11·a22 - a12·a21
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
# YARDIMCI BİÇİMLENDİRME FONKSİYONU
# Negatif sayıları parantez içine alarak işlemin okunaklı olmasını sağlar.
# =============================================================================
def _paren(value: Fraction) -> str:
    """Sayı negatif veya kesirli ise parantez içinde, değilse sade metin döndürür."""
    text = format_number(value)
    if value < 0 or value.denominator != 1:
        return f"({text})"
    return text


# =============================================================================
# 2x2 DETERMINANT HESAPLAYICI
# =============================================================================
def determinant_2x2(matrix: Matrix) -> DeterminantResult:
    """2x2 matrisin determinantını `a11·a22 - a12·a21` pratik kuralı ile hesaplar.

    Args:
        matrix: 2x2 boyutunda kare matris.

    Raises:
        ValueError: Matris 2x2 boyutunda değilse.
    """
    # --- Girdi boyutu doğrulaması ---
    if len(matrix) != 2 or any(len(row) != 2 for row in matrix):
        raise ValueError("determinant_2x2 yalnızca 2x2 matrisler için kullanılabilir.")

    # --- Matris elemanlarının ayrıştırılması ---
    a11, a12 = matrix[0]
    a21, a22 = matrix[1]

    # --- Çapraz çarpımların ve farkın kesin (Fraction) aritmetikle hesaplanması ---
    main_diagonal_product = a11 * a22
    anti_diagonal_product = a12 * a21
    det_value = main_diagonal_product - anti_diagonal_product

    # --- Her hesaplama adımının okunaklı metne dönüştürülmesi ---
    steps = (
        DeterminantStep(
            title="Formül",
            detail="det = a11·a22 - a12·a21",
        ),
        DeterminantStep(
            title="Ana Köşegen Çarpımı (+)",
            detail=f"a11·a22 = {_paren(a11)} · {_paren(a22)} = {format_number(main_diagonal_product)}",
        ),
        DeterminantStep(
            title="Ters Köşegen Çarpımı (-)",
            detail=f"a12·a21 = {_paren(a12)} · {_paren(a21)} = {format_number(anti_diagonal_product)}",
        ),
        DeterminantStep(
            title="Fark (Sonuç)",
            detail=(
                f"det = {_paren(main_diagonal_product)} - {_paren(anti_diagonal_product)} "
                f"= {format_number(det_value)}"
            ),
        ),
    )

    return DeterminantResult(
        matrix=matrix,
        size=2,
        method=DeterminantMethod.RULE_2X2,
        value=det_value,
        steps=steps,
    )
