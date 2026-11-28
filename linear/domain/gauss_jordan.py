"""Gauss-Jordan yok etme yöntemi.

Genişletilmiş matris [A | C] üzerinde üç aşamada çalışır:

1. İleri yok etme  → üst üçgen matris
2. Geri yok etme   → köşegen matris
3. Bölme           → kökler: xᵢ = dᵢ / aᵢᵢ

Kesin aritmetik için `Fraction` kullanılır; bu nedenle pivot seçiminde
sayısal kararlılık yerine ilk sıfır olmayan eleman yeterlidir.
"""

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction

from linear.domain.models import Matrix, Vector
from linear.domain.parsing import LinearSystem

type _Rows = list[list[Fraction]]


class SolutionStatus(StrEnum):
    UNIQUE = "unique"  # Tek çözüm
    INCONSISTENT = "inconsistent"  # Çözüm yok
    INFINITE = "infinite"  # Sonsuz çözüm


@dataclass(frozen=True, slots=True)
class RowSwap:
    """Rᵢ ↔ Rⱼ"""

    first: int
    second: int


@dataclass(frozen=True, slots=True)
class RowElimination:
    """R_target ← R_target − factor · R_source"""

    target: int
    source: int
    factor: Fraction


type RowOperation = RowSwap | RowElimination


@dataclass(frozen=True, slots=True)
class GaussJordanResult:
    """Çözümün tüm ara adımları.

    `diagonal`, `diagonal_operations` ve `roots` yalnızca sistem tek
    çözümlü (`SolutionStatus.UNIQUE`) olduğunda doludur.
    """

    status: SolutionStatus
    augmented: Matrix
    upper: Matrix
    upper_operations: tuple[RowOperation, ...]
    diagonal: Matrix | None = None
    diagonal_operations: tuple[RowOperation, ...] = ()
    roots: Vector | None = None

    @property
    def size(self) -> int:
        return len(self.augmented)


def solve(system: LinearSystem) -> GaussJordanResult:
    """AX = C sistemini Gauss-Jordan yöntemiyle çözer."""
    n = system.size
    rows: _Rows = [[*row, c] for row, c in zip(system.a, system.c, strict=True)]
    augmented = _snapshot(rows)

    upper_ops, rank = _forward_elimination(rows, n)
    upper = _snapshot(rows)

    if rank < n:
        inconsistent = any(
            all(value == 0 for value in row[:n]) and row[n] != 0 for row in rows
        )
        return GaussJordanResult(
            status=SolutionStatus.INCONSISTENT if inconsistent else SolutionStatus.INFINITE,
            augmented=augmented,
            upper=upper,
            upper_operations=upper_ops,
        )

    diagonal_ops = _backward_elimination(rows, n)
    diagonal = _snapshot(rows)
    roots = tuple(rows[i][n] / rows[i][i] for i in range(n))

    return GaussJordanResult(
        status=SolutionStatus.UNIQUE,
        augmented=augmented,
        upper=upper,
        upper_operations=upper_ops,
        diagonal=diagonal,
        diagonal_operations=diagonal_ops,
        roots=roots,
    )


def _forward_elimination(rows: _Rows, n: int) -> tuple[tuple[RowOperation, ...], int]:
    """Köşegenin altını sıfırlar; yapılan işlemleri ve rank(A)'yı döndürür."""
    operations: list[RowOperation] = []
    pivot_row = 0
    for col in range(n):
        pivot = next((r for r in range(pivot_row, n) if rows[r][col] != 0), None)
        if pivot is None:
            continue
        if pivot != pivot_row:
            rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
            operations.append(RowSwap(pivot_row, pivot))
        for r in range(pivot_row + 1, n):
            factor = rows[r][col] / rows[pivot_row][col]
            if factor:
                _eliminate(rows, target=r, source=pivot_row, factor=factor)
                operations.append(RowElimination(r, pivot_row, factor))
        pivot_row += 1
    return tuple(operations), pivot_row


def _backward_elimination(rows: _Rows, n: int) -> tuple[RowOperation, ...]:
    """Köşegenin üstünü sıfırlar (tam rank varsayılır)."""
    operations: list[RowOperation] = []
    for col in reversed(range(n)):
        for r in range(col):
            factor = rows[r][col] / rows[col][col]
            if factor:
                _eliminate(rows, target=r, source=col, factor=factor)
                operations.append(RowElimination(r, col, factor))
    return tuple(operations)


def _eliminate(rows: _Rows, *, target: int, source: int, factor: Fraction) -> None:
    rows[target] = [t - factor * s for t, s in zip(rows[target], rows[source], strict=True)]


def _snapshot(rows: _Rows) -> Matrix:
    return tuple(tuple(row) for row in rows)
