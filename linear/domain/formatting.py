"""Matrisleri, satır işlemlerini ve cebirsel denklem sistemlerini metne dönüştürür.

Bu modül tamamen saf fonksiyonlardan oluşur; arayüz katmanı yalnızca
burada üretilen çok satırlı metinleri gösterir.
"""

from collections.abc import Sequence
from fractions import Fraction

from linear.domain.gauss_jordan import RowElimination, RowOperation, RowSwap
from linear.domain.models import Matrix, Vector
from linear.domain.numbers import format_approx, format_number


def variable_names(size: int) -> tuple[str, ...]:
    """`("x1", "x2", ..., "xn")` değişken adlarını döndürür."""
    return tuple(f"x{i + 1}" for i in range(size))


def render_text_matrix(rows: Sequence[Sequence[str]]) -> list[str]:
    """Metin hücrelerinden oluşan 2B diziyi köşeli parantezli matris satırlarına çevirir."""
    row_count = len(rows)
    if row_count == 0:
        return ["[ ]"]
    col_count = len(rows[0])
    widths = [
        max(len(rows[r][c]) for r in range(row_count))
        for c in range(col_count)
    ]
    lines: list[str] = []
    for r, row in enumerate(rows):
        left, right = _brackets(r, row_count)
        body = " ".join(cell.rjust(widths[c]) for c, cell in enumerate(row))
        lines.append(f"{left} {body} {right}")
    return lines


def render_matrix(matrix: Matrix) -> str:
    """Rasyonel sayı matrisini köşeli parantezli metin olarak biçimlendirir."""
    str_rows = [[format_number(val) for val in row] for row in matrix]
    return "\n".join(render_text_matrix(str_rows))


def render_vector(vector: Vector) -> str:
    """Sütun vektörünü (`n × 1` matris) köşeli parantezli metin olarak biçimlendirir."""
    str_rows = [[format_number(val)] for val in vector]
    return "\n".join(render_text_matrix(str_rows))


def render_augmented_matrix(matrix: Matrix) -> str:
    """Genişletilmiş `[A | C]` matrisini ayraç çizgisiyle biçimlendirir."""
    row_count = len(matrix)
    if row_count == 0:
        return "[ ]"
    n = len(matrix[0]) - 1
    str_rows = [[format_number(val) for val in row] for row in matrix]
    left_widths = [
        max(len(str_rows[r][c]) for r in range(row_count))
        for c in range(n)
    ]
    right_width = max(len(str_rows[r][n]) for r in range(row_count))

    lines: list[str] = []
    for r, row in enumerate(str_rows):
        left_br, right_br = _brackets(r, row_count)
        left_part = "  ".join(row[c].rjust(left_widths[c]) for c in range(n))
        right_part = row[n].rjust(right_width)
        lines.append(f"{left_br} {left_part} │ {right_part} {right_br}")
    return "\n".join(lines)


def render_matrix_equation(
    a_rows: Sequence[Sequence[str]],
    x_rows: Sequence[str],
    c_rows: Sequence[str],
) -> str:
    """`A · X = C` matris denklemini yan yana hizalanmış blok olarak üretir."""
    n = len(a_rows)
    a_lines = render_text_matrix(a_rows)
    x_lines = render_text_matrix([[x] for x in x_rows])
    c_lines = render_text_matrix([[c] for c in c_rows])
    mid = (n - 1) // 2

    combined: list[str] = []
    for i in range(n):
        dot = "·" if i == mid else " "
        eq = "=" if i == mid else " "
        combined.append(f"{a_lines[i]} {dot} {x_lines[i]} {eq} {c_lines[i]}")
    return "\n".join(combined)


def format_row_operation(op: RowOperation) -> str:
    """Tek bir Gauss-Jordan satır işlemini matematiksel gösterime çevirir."""
    if isinstance(op, RowSwap):
        return f"R{op.first + 1} ↔ R{op.second + 1}"
    if isinstance(op, RowElimination):
        factor_str = format_number(op.factor)
        if op.factor < 0:
            abs_str = format_number(-op.factor)
            return f"R{op.target + 1} ← R{op.target + 1} + ({abs_str})·R{op.source + 1}"
        return f"R{op.target + 1} ← R{op.target + 1} - ({factor_str})·R{op.source + 1}"
    raise TypeError(f"Bilinmeyen satır işlemi: {op!r}")


def format_symbolic_equations(size: int) -> list[str]:
    """Seçilen boyut için sembolik denklem sistemini üretir.

    Örnek (2x2):
        (1)  a11·x1 + a12·x2 = c1
        (2)  a21·x1 + a22·x2 = c2
    """
    vars_ = variable_names(size)
    equations: list[str] = []
    for i in range(size):
        terms = " + ".join(f"a{i + 1}{j + 1}·{vars_[j]}" for j in range(size))
        equations.append(f"({i + 1})  {terms} = c{i + 1}")
    return equations


def format_numeric_equations(a: Matrix, c: Vector) -> list[str]:
    """Katsayılar, değişkenler (`x1..xn`) ve sonuçlardan cebirsel eşitlikler üretir."""
    size = len(a)
    vars_ = variable_names(size)
    equations: list[str] = []
    for i in range(size):
        lhs = _format_linear_combination(a[i], vars_)
        rhs = format_number(c[i])
        equations.append(f"({i + 1})  {lhs} = {rhs}")
    return equations


def format_raw_equations(
    a_rows: Sequence[Sequence[str]],
    c_rows: Sequence[str],
) -> list[str]:
    """Henüz tamamlanmamış ham girdilerden önizleme denklemleri üretir."""
    size = len(a_rows)
    vars_ = variable_names(size)
    equations: list[str] = []
    for i in range(size):
        pieces: list[str] = []
        for j in range(size):
            cell = a_rows[i][j].strip() or f"a{i + 1}{j + 1}"
            pieces.append(f"({cell})·{vars_[j]}")
        rhs = c_rows[i].strip() or f"c{i + 1}"
        equations.append(f"({i + 1})  {' + '.join(pieces)} = {rhs}")
    return equations


def format_root_line(index: int, value: Fraction) -> str:
    """`x1 = 4` veya kesirliyse `x1 = 7/3  (≈ 2.3333)` biçiminde kök satırı üretir."""
    exact = format_number(value)
    if value.denominator == 1:
        return f"x{index + 1} = {exact}"
    return f"x{index + 1} = {exact}   (≈ {format_approx(value)})"


def _format_linear_combination(coeffs: Sequence[Fraction], vars_: Sequence[str]) -> str:
    parts: list[str] = []
    for coeff, var in zip(coeffs, vars_, strict=True):
        sign = "-" if coeff < 0 else "+"
        abs_val = abs(coeff)
        coeff_text = format_number(abs_val)
        if not parts:
            prefix = "-" if coeff < 0 else ""
            parts.append(f"{prefix}{coeff_text}·{var}")
        else:
            parts.append(f"{sign} {coeff_text}·{var}")
    return " ".join(parts)


def _brackets(row_index: int, row_count: int) -> tuple[str, str]:
    if row_count == 1:
        return ("[", "]")
    if row_index == 0:
        return ("⎡", "⎤")
    if row_index == row_count - 1:
        return ("⎣", "⎦")
    return ("⎢", "⎥")
