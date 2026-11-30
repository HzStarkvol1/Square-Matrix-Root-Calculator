"""Cramer Metodu için değişmez (immutable) veri modelleri.

Bu modül yalnızca veri taşıyan sınıfları (durum enum'u, sütun matrisi kaydı
ve genel Cramer çözüm sonucu) tanımlar; matematiksel hesaplama `solver.py`,
metin biçimlendirme ise `formatter.py` içindedir.
"""

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction

from linear.domain.determinant.models import DeterminantResult
from linear.domain.models import Matrix, Vector


# =============================================================================
# 1. CRAMER ÇÖZÜM DURUMU (ENUM)
#    det(A) ve det(Aᵢ) değerlerine göre sistemin Cramer açısından durumunu belirtir.
# =============================================================================
class CramerStatus(StrEnum):
    """Cramer Metodu çözümünün sonuç durumu."""

    # det(A) != 0 → Sistemin tek ve kesin bir çözümü vardır.
    UNIQUE = "unique"

    # det(A) == 0 ve en az bir det(Aᵢ) != 0 → Sistem tutarsızdır (çözüm yok).
    SINGULAR_INCONSISTENT = "singular_inconsistent"

    # det(A) == 0 ve tüm det(Aᵢ) == 0 → Tekil çözüm yoktur (sonsuz çözüm veya tutarsız).
    SINGULAR_INDETERMINATE = "singular_indeterminate"


# =============================================================================
# 2. TEK BİR DEĞİŞKENE AİT CRAMER ADIMI (Aᵢ ve det(Aᵢ))
#    Her xᵢ değişkeni için oluşturulan matrisi, determinant adımlarını ve kökü tutar.
# =============================================================================
@dataclass(frozen=True, slots=True)
class CramerColumnEntry:
    """i-inci bilinmeyen (xᵢ) için oluşturulan Aᵢ matrisi ve hesaplama sonucu.

    Attributes:
        index: 0-tabanlı sütun/değişken indeksi (0 → x1, 1 → x2, ...).
        variable_name: Değişkenin metin adı (ör. `"x1"`).
        matrix: A matrisinin `index` sütunu C ile değiştirilerek elde edilen Aᵢ matrisi.
        determinant: Aᵢ matrisinin adım adım determinant hesaplama sonucu.
        root: det(A) != 0 ise `det(Aᵢ) / det(A)`, aksi halde `None`.
    """

    index: int
    variable_name: str
    matrix: Matrix
    determinant: DeterminantResult
    root: Fraction | None


# =============================================================================
# 3. GENEL CRAMER ÇÖZÜM SONUCU
#    Tüm aşamaları (det(A), tüm Aᵢ / det(Aᵢ) kayıtları ve X kök vektörü) toplar.
# =============================================================================
@dataclass(frozen=True, slots=True)
class CramerResult:
    """AX = C sisteminin Cramer Metodu ile hesaplanan tüm ara ve son verileri."""

    size: int
    status: CramerStatus
    matrix_a: Matrix
    vector_c: Vector
    det_a: DeterminantResult
    entries: tuple[CramerColumnEntry, ...]
    roots: Vector | None = None
