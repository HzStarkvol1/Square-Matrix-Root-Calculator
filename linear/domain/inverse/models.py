"""Matris tersi (A⁻¹) hesaplama paketi için değişmez (immutable) veri modelleri.

Bu modül yalnızca veri yapılarını (enum ve dataclass) barındırır;
hesaplama mantığı kural modüllerinde (`rule_1x1`, `rule_2x2`,
`rule_gauss_jordan`), metin biçimlendirme ise `formatter.py` içindedir.
"""

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction

from linear.domain.models import Matrix


# =============================================================================
# 1. MATRİS TERSİ YÖNTEMLERİ VE DURUM ENUM'LARI
# =============================================================================
class InverseMethod(StrEnum):
    """Matris boyutuna göre otomatik seçilen ters alma kuralı."""

    SCALAR_1X1 = "1x1 Çarpmaya Göre Ters Kuralı (A⁻¹ = [1 / a11])"
    THEOREM_2_14 = "2x2 Matris Tersi Formülü (Theorem 2.14)"
    INVERSE_METHOD = (
        "Genişletilmiş Matris Satır İndirgeme Yöntemi "
        "([A | In] → [In | A⁻¹] — Inverse Method)"
    )


class InverseStatus(StrEnum):
    """A matrisinin tersinebilirlik durumu."""

    INVERTIBLE = "invertible"  # Tekil değil (non-singular) → A⁻¹ var
    SINGULAR = "singular"  # Tekil (singular) → A⁻¹ yok


# =============================================================================
# 2. TEMEL SATIR İŞLEMLERİ ([A | In] → [In | A⁻¹] İÇİN)
# =============================================================================
@dataclass(frozen=True, slots=True)
class InverseRowSwap:
    """Satır değişimi: Rᵢ ↔ Rⱼ (0-tabanlı indeksler)."""

    first: int
    second: int


@dataclass(frozen=True, slots=True)
class InverseRowScale:
    """Satır ölçekleme: Rᵢ ← factor · Rᵢ (pivot elemanını 1 yapmak için)."""

    row: int
    factor: Fraction


@dataclass(frozen=True, slots=True)
class InverseRowElimination:
    """Satır yok etme: R_target ← R_target − factor · R_source."""

    target: int
    source: int
    factor: Fraction


type InverseRowOperation = InverseRowSwap | InverseRowScale | InverseRowElimination


@dataclass(frozen=True, slots=True)
class InverseRowStep:
    """Genişletilmiş [A | In] matrisine uygulanan tek bir satır işlemi kaydı."""

    index: int
    phase: str
    operation: InverseRowOperation
    augmented_after: Matrix


# =============================================================================
# 3. GENEL ADIM VE SONUÇ MODELLERİ
# =============================================================================
@dataclass(frozen=True, slots=True)
class InverseStep:
    """Arayüzde sırayla yazdırılacak tek bir ters matris hesaplama adımı."""

    title: str
    detail: str


@dataclass(frozen=True, slots=True)
class InverseResult:
    """Bir n × n kare matrisin ters alma (A⁻¹) hesaplama çıktısı.

    Attributes:
        matrix: Tersi aranan kaynak kare matris (A).
        size: Matrisin boyutu (n × n için n).
        method: Hesaplamada kullanılan kural.
        status: Tersinebilirlik durumu (`INVERTIBLE` veya `SINGULAR`).
        inverse: A tersinebilirse kesin `A⁻¹` matrisi, tekilse `None`.
        steps: Okunaklı hesaplama adımları.
        determinant_value: 1x1 veya 2x2 kuralında kullanılan determinant (δ) değeri.
        adjugate: 2x2 (Theorem 2.14) kuralındaki `[d, -b; -c, a]` ek matrisi.
        initial_augmented: 3x3+ için başlangıç `[A | In]` genişletilmiş matrisi.
        rref_augmented: 3x3+ için indirgenmiş satır basamak biçimi `RREF([A | In])`.
        row_steps: 3x3+ için uygulanan tüm temel satır işlemleri ve ara matrisler.
        rank: 3x3+ için sol n sütunun rankı.
    """

    matrix: Matrix
    size: int
    method: InverseMethod
    status: InverseStatus
    inverse: Matrix | None
    steps: tuple[InverseStep, ...]
    determinant_value: Fraction | None = None
    adjugate: Matrix | None = None
    initial_augmented: Matrix | None = None
    rref_augmented: Matrix | None = None
    row_steps: tuple[InverseRowStep, ...] = ()
    rank: int | None = None

    @property
    def is_invertible(self) -> bool:
        """Matrisin tersi mevcutsa `True`, tekilse `False`."""
        return self.status is InverseStatus.INVERTIBLE and self.inverse is not None
