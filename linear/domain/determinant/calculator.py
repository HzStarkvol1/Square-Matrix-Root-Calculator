"""Determinant yönlendiricisi (Dispatcher).

Bu modül, yap-boz mimarisindeki ana bağlantı noktasıdır:
Gelen kare matrisin boyutuna bakar ve görevi ilgili kural modülüne devreder:
  * 1x1       → `rule_1x1.determinant_1x1`
  * 2x2       → `rule_2x2.determinant_2x2`
  * 3x3       → `rule_3x3.determinant_3x3_basketweave`
  * 4x4 ve +  → `rule_upper_triangular.determinant_upper_triangular`
"""

from linear.domain.determinant.models import DeterminantMethod, DeterminantResult
from linear.domain.determinant.rule_1x1 import determinant_1x1
from linear.domain.determinant.rule_2x2 import determinant_2x2
from linear.domain.determinant.rule_3x3 import determinant_3x3_basketweave
from linear.domain.determinant.rule_upper_triangular import determinant_upper_triangular
from linear.domain.models import Matrix


# =============================================================================
# 1. BOYUT → YÖNTEM EŞLEŞTİRME YARDIMCISI
#    UI katmanında "bu boyut için hangi kural uygulanacak?" bilgisini verir.
# =============================================================================
def describe_method_for_size(size: int) -> DeterminantMethod:
    """Verilen kare matris boyutunda hangi determinant kuralının kullanılacağını döndürür."""
    if size < 1:
        raise ValueError(f"Matris boyutu en az 1 olmalıdır (verilen: {size}).")
    if size == 1:
        return DeterminantMethod.SCALAR_1X1
    if size == 2:
        return DeterminantMethod.RULE_2X2
    if size == 3:
        return DeterminantMethod.BASKETWEAVE_3X3
    return DeterminantMethod.UPPER_TRIANGULAR


# =============================================================================
# 2. ANA DETERMINANT HESAPLAMA FONKSİYONU
#    Kare matris doğrulaması yapar ve boyutuna uygun kural fonksiyonunu çağırır.
# =============================================================================
def calculate_determinant(matrix: Matrix) -> DeterminantResult:
    """Herhangi bir n × n kare matrisin determinantını boyutuna uygun kuralla hesaplar.

    Args:
        matrix: Kesin (Fraction) elemanlardan oluşan kare matris.

    Returns:
        Determinant değeri, kullanılan kural ve tüm işlem adımlarını içeren `DeterminantResult`.

    Raises:
        ValueError: Matris boşsa veya kare (n × n) değilse.
    """
    # --- Kare matris doğrulaması ---
    size = len(matrix)
    if size == 0 or any(len(row) != size for row in matrix):
        raise ValueError("Determinant yalnızca boş olmayan kare (n × n) matrisler için hesaplanır.")

    # --- Boyuta göre ilgili yap-boz modülüne yönlendirme ---
    if size == 1:
        return determinant_1x1(matrix)
    if size == 2:
        return determinant_2x2(matrix)
    if size == 3:
        return determinant_3x3_basketweave(matrix)
    return determinant_upper_triangular(matrix)
