"""Determinant hesaplama paketi için değişmez (immutable) veri modelleri.

Bu dosya yalnızca veri yapılarını (enum ve dataclass) barındırır;
hesaplama mantığı içermez. Her determinant kuralı (1x1, 2x2, 3x3, 4x4+)
sonucunu ortak `DeterminantResult` yapısıyla döndürür.
"""

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction

from linear.domain.models import Matrix


# =============================================================================
# 1. DETERMINANT HESAPLAMA YÖNTEMLERİ (ENUM)
#    Matris boyutuna göre hangi pratik kuralın seçildiğini tanımlar.
# =============================================================================
class DeterminantMethod(StrEnum):
    """Matris boyutuna göre otomatik seçilen determinant hesaplama kuralı."""

    SCALAR_1X1 = "1x1 Doğrudan Değer Kuralı (det = a11)"
    RULE_2X2 = "2x2 Pratik Kuralı (a11·a22 - a12·a21)"
    BASKETWEAVE_3X3 = "3x3 Basketweave (Sarrus) Pratik Kuralı"
    UPPER_TRIANGULAR = "Üst Üçgen Matrisi Yöntemi (Köşegen Çarpımı)"


# =============================================================================
# 2. ADIM MODELİ
#    Arayüzde işlem işlem gösterilecek tek bir hesaplama adımını temsil eder.
# =============================================================================
@dataclass(frozen=True, slots=True)
class DeterminantStep:
    """Determinant hesabındaki tek bir ara adımın başlığı ve açıklaması."""

    title: str
    detail: str


# =============================================================================
# 3. SONUÇ MODELİ
#    Determinant değeri, seçilen yöntem ve tüm işlem adımlarını bir arada tutar.
# =============================================================================
@dataclass(frozen=True, slots=True)
class DeterminantResult:
    """Bir kare matrisin determinant hesaplama çıktısı.

    Attributes:
        matrix: Determinantı hesaplanan kaynak kare matris.
        size: Matrisin boyutu (n × n için n).
        method: Hesaplamada kullanılan kural.
        value: Kesin (Fraction) determinant değeri.
        steps: Arayüzde sırayla yazdırılacak işlem adımları.
        upper_matrix: Üst üçgen yöntemi kullanıldıysa elde edilen U matrisi.
        swap_count: Üst üçgen dönüşümünde yapılan satır değişimi (Rᵢ ↔ Rⱼ) sayısı.
        diagonal_values: Üst üçgen matrisin ana köşegen elemanları (u₁₁..uₙₙ).
    """

    matrix: Matrix
    size: int
    method: DeterminantMethod
    value: Fraction
    steps: tuple[DeterminantStep, ...]
    upper_matrix: Matrix | None = None
    swap_count: int = 0
    diagonal_values: tuple[Fraction, ...] = ()
