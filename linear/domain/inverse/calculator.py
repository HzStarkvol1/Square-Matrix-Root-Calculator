"""Matris tersi (A⁻¹) yönlendiricisi (Dispatcher).

Gelen kare matrisin boyutuna bakar ve görevi ilgili kural modülüne devreder:
  * 1x1      → `rule_1x1.inverse_1x1` (çarpmaya göre ters)
  * 2x2      → `rule_2x2.inverse_2x2_theorem_2_14` (Theorem 2.14)
  * 3x3 ve + → `rule_gauss_jordan.inverse_gauss_jordan` ([A | In] → [In | A⁻¹])
"""

from linear.domain.inverse.models import InverseMethod, InverseResult
from linear.domain.inverse.rule_1x1 import inverse_1x1
from linear.domain.inverse.rule_2x2 import inverse_2x2_theorem_2_14
from linear.domain.inverse.rule_gauss_jordan import inverse_gauss_jordan
from linear.domain.models import Matrix


# =============================================================================
# 1. BOYUT → YÖNTEM EŞLEŞTİRME YARDIMCISI
# =============================================================================
def describe_inverse_method_for_size(size: int) -> InverseMethod:
    """Verilen kare matris boyutunda hangi ters alma yönteminin uygulanacağını döndürür."""
    if size < 1:
        raise ValueError(f"Matris boyutu en az 1 olmalıdır (verilen: {size}).")
    if size == 1:
        return InverseMethod.SCALAR_1X1
    if size == 2:
        return InverseMethod.THEOREM_2_14
    return InverseMethod.INVERSE_METHOD


# =============================================================================
# 2. ANA MATRİS TERSİ HESAPLAYICI
# =============================================================================
def calculate_inverse(matrix: Matrix) -> InverseResult:
    """Herhangi bir n × n kare matrisin tersini (A⁻¹) boyutuna uygun kuralla hesaplar.

    Args:
        matrix: Kesin (`Fraction`) elemanlardan oluşan kare matris.

    Returns:
        Ters matris (varsa), kullanılan kural ve tüm işlem adımlarını içeren `InverseResult`.

    Raises:
        ValueError: Matris boşsa veya kare (n × n) değilse.
    """
    size = len(matrix)
    if size == 0 or any(len(row) != size for row in matrix):
        raise ValueError(
            "Ters matris yalnızca boş olmayan kare (n × n) matrisler için hesaplanır."
        )

    if size == 1:
        return inverse_1x1(matrix)
    if size == 2:
        return inverse_2x2_theorem_2_14(matrix)
    return inverse_gauss_jordan(matrix)
