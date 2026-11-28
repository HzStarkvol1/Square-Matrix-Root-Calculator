"""Denklem sistemi girdisinin değişmez (immutable) veri modelleri."""

from dataclasses import dataclass, field, replace
from enum import StrEnum
from fractions import Fraction
from typing import Final

MAX_SIZE: Final = 4
SUPPORTED_SIZES: Final = (1, 2, 3, 4)
DEFAULT_SIZE: Final = 3

type Matrix = tuple[tuple[Fraction, ...], ...]
type Vector = tuple[Fraction, ...]
type RawMatrix = tuple[tuple[str, ...], ...]
type RawVector = tuple[str, ...]


class MatrixKind(StrEnum):
    """AX = C denklemindeki girdi matrisleri."""

    A = "a"  # Katsayılar matrisi (n × n)
    C = "c"  # Sonuç matrisi (n × 1)


DEFAULT_A: Final[RawMatrix] = (
    ("2", "1", "-1", "1"),
    ("2", "2", "1", "0"),
    ("-2", "1", "6", "-2"),
    ("2", "0", "-2", "4"),
)

DEFAULT_C: Final[RawVector] = ("4", "6", "2", "6")


def _default_matrix() -> RawMatrix:
    return DEFAULT_A


def _default_vector() -> RawVector:
    return DEFAULT_C


def _empty_matrix() -> RawMatrix:
    return tuple(("",) * MAX_SIZE for _ in range(MAX_SIZE))


def _empty_vector() -> RawVector:
    return ("",) * MAX_SIZE


@dataclass(frozen=True, slots=True)
class SystemInput:
    """Kullanıcının girdiği ham (metin) değerler.

    Hücreler her zaman `MAX_SIZE` boyutunda saklanır; böylece boyut
    küçültülüp yeniden büyütüldüğünde girilen değerler kaybolmaz.
    Hesaplamalarda yalnızca `size` kadar aktif bölüm kullanılır.
    """

    size: int = DEFAULT_SIZE
    a: RawMatrix = field(default_factory=_default_matrix)
    c: RawVector = field(default_factory=_default_vector)

    def __post_init__(self) -> None:
        if self.size not in SUPPORTED_SIZES:
            raise ValueError(f"Desteklenmeyen boyut: {self.size}")

    @classmethod
    def empty(cls, size: int = DEFAULT_SIZE) -> SystemInput:
        """Tüm hücreleri boş olan yeni bir girdi oluşturur."""
        return cls(size=size, a=_empty_matrix(), c=_empty_vector())

    def cleared(self, kind: MatrixKind) -> SystemInput:
        """Yalnızca belirtilen matrisin (A veya C) hücrelerini temizler."""
        if kind is MatrixKind.A:
            return replace(self, a=_empty_matrix())
        return replace(self, c=_empty_vector())

    def reset_defaults(self) -> SystemInput:
        """Varsayılan örnek matris değerlerine geri döner."""
        return replace(self, a=DEFAULT_A, c=DEFAULT_C)

    @property
    def active_a(self) -> RawMatrix:
        """A matrisinin `size × size` aktif bölümü."""
        return tuple(row[: self.size] for row in self.a[: self.size])

    @property
    def active_c(self) -> RawVector:
        """C matrisinin `size × 1` aktif bölümü."""
        return self.c[: self.size]

    def with_size(self, size: int) -> SystemInput:
        """Boyutu değiştirilmiş yeni bir girdi döndürür."""
        return replace(self, size=size)

    def with_cell(self, kind: MatrixKind, row: int, col: int, value: str) -> SystemInput:
        """Tek bir hücresi güncellenmiş yeni bir girdi döndürür."""
        if kind is MatrixKind.A:
            rows = [list(r) for r in self.a]
            rows[row][col] = value
            return replace(self, a=tuple(tuple(r) for r in rows))
        values = list(self.c)
        values[row] = value
        return replace(self, c=tuple(values))
