"""1x1 kare matrisler için determinant hesaplama kuralı.

Kural:
    Tek elemanlı bir matrisin determinantı, doğrudan o elemanın kendisine eşittir:
    det([a11]) = a11
"""

from linear.domain.determinant.models import (
    DeterminantMethod,
    DeterminantResult,
    DeterminantStep,
)
from linear.domain.models import Matrix
from linear.domain.numbers import format_number


# =============================================================================
# 1x1 DETERMINANT HESAPLAYICI
# =============================================================================
def determinant_1x1(matrix: Matrix) -> DeterminantResult:
    """1x1 boyutundaki matrisin determinantını doğrudan eleman değeri olarak döndürür.

    Args:
        matrix: 1 satır ve 1 sütundan oluşan kare matris.

    Raises:
        ValueError: Matris 1x1 boyutunda değilse.
    """
    # --- Girdi boyutu doğrulaması ---
    if len(matrix) != 1 or len(matrix[0]) != 1:
        raise ValueError("determinant_1x1 yalnızca 1x1 matrisler için kullanılabilir.")

    # --- Tek elemanın alınması (det([a11]) = a11) ---
    a11 = matrix[0][0]
    a11_text = format_number(a11)

    # --- İşlem adımlarının hazırlanması ---
    steps = (
        DeterminantStep(
            title="Kural",
            detail="1x1 matrislerde determinant, tek girdinin kendisine eşittir: det = a11",
        ),
        DeterminantStep(
            title="Sonuç",
            detail=f"det = {a11_text}",
        ),
    )

    return DeterminantResult(
        matrix=matrix,
        size=1,
        method=DeterminantMethod.SCALAR_1X1,
        value=a11,
        steps=steps,
    )
