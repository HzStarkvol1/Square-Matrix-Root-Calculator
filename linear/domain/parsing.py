"""Ham kullanıcı girdisini doğrulanmış bir denklem sistemine dönüştürür."""

from collections.abc import Sequence
from dataclasses import dataclass

from linear.domain.models import Matrix, MatrixKind, SystemInput, Vector
from linear.domain.numbers import parse_number


@dataclass(frozen=True, slots=True)
class InputIssue:
    """Tek bir hücreye ait giriş hatası."""

    kind: MatrixKind
    row: int
    col: int | None
    message: str

    @property
    def location(self) -> str:
        """Kullanıcıya gösterilecek 1 tabanlı hücre konumu (ör. `A[2,1]`)."""
        if self.col is None:
            return f"{self.kind.name}[{self.row + 1}]"
        return f"{self.kind.name}[{self.row + 1},{self.col + 1}]"


class SystemInputError(ValueError):
    """Girdide bir veya daha fazla geçersiz/boş hücre olduğunu bildirir."""

    def __init__(self, issues: Sequence[InputIssue]) -> None:
        self.issues: tuple[InputIssue, ...] = tuple(issues)
        super().__init__(f"{len(self.issues)} giriş hatası")


@dataclass(frozen=True, slots=True)
class LinearSystem:
    """AX = C biçiminde, kesin sayılardan oluşan kare denklem sistemi."""

    a: Matrix
    c: Vector

    def __post_init__(self) -> None:
        n = len(self.a)
        if n == 0 or any(len(row) != n for row in self.a) or len(self.c) != n:
            raise ValueError("A n × n, C n × 1 boyutunda olmalıdır.")

    @property
    def size(self) -> int:
        return len(self.a)


def parse_system(system: SystemInput) -> LinearSystem:
    """Aktif hücreleri ayrıştırır.

    Raises:
        SystemInputError: Boş veya geçersiz hücre varsa (tüm sorunlar listelenir).
    """
    issues: list[InputIssue] = []

    a_rows = []
    for i, row in enumerate(system.active_a):
        parsed_row = []
        for j, text in enumerate(row):
            try:
                parsed_row.append(parse_number(text))
            except ValueError as exc:
                issues.append(InputIssue(MatrixKind.A, i, j, str(exc)))
        a_rows.append(tuple(parsed_row))

    c_values = []
    for i, text in enumerate(system.active_c):
        try:
            c_values.append(parse_number(text))
        except ValueError as exc:
            issues.append(InputIssue(MatrixKind.C, i, None, str(exc)))

    if issues:
        raise SystemInputError(issues)
    return LinearSystem(a=tuple(a_rows), c=tuple(c_values))
