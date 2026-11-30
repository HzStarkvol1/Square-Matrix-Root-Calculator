"""Yalnızca Katsayılar Matrisi (A) girdisini doğrulayan saf ayrıştırıcı.

`Determinant` ve `A^-1` gibi yalnızca A matrisine bağlı işlemler,
Sonuç Matrisi (C) boş veya eksik olsa dahi çalışabilmelidir. Bu modül
mevcut `parsing.py` dosyasında değişiklik yapmadan yalnızca `system.active_a`
bölümünü kesin (`Fraction`) sayılara çevirir.
"""

from linear.domain.models import Matrix, MatrixKind, SystemInput
from linear.domain.numbers import parse_number
from linear.domain.parsing import InputIssue, SystemInputError


def parse_matrix_a(system: SystemInput) -> Matrix:
    """Aktif `size × size` Katsayılar Matrisi (A) hücrelerini kesin sayılara çevirir.

    Args:
        system: Kullanıcının ham metin matris girdisi.

    Returns:
        `size × size` boyutunda, `Fraction` elemanlı değişmez kare matris.

    Raises:
        SystemInputError: A matrisinde boş veya geçersiz sayı içeren hücre varsa
            tüm hatalı A konumlarını (`A[r,c]`) içeren hata fırlatır.
    """
    issues: list[InputIssue] = []
    parsed_rows = []

    for row_idx, row in enumerate(system.active_a):
        parsed_row = []
        for col_idx, raw_text in enumerate(row):
            try:
                parsed_row.append(parse_number(raw_text))
            except ValueError as exc:
                issues.append(InputIssue(MatrixKind.A, row_idx, col_idx, str(exc)))
        parsed_rows.append(tuple(parsed_row))

    if issues:
        raise SystemInputError(issues)

    return tuple(parsed_rows)
