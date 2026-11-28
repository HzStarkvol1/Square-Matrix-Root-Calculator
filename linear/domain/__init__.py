"""Doğrusal denklem sistemleri için saf (UI'den bağımsız) alan mantığı.

Bu paket Textual'a bağımlı değildir; tek başına test edilebilir.
"""

from linear.domain.formatting import (
    format_numeric_equations,
    format_raw_equations,
    format_root_line,
    format_row_operation,
    format_symbolic_equations,
    render_augmented_matrix,
    render_matrix,
    render_matrix_equation,
    render_text_matrix,
    render_vector,
    variable_names,
)
from linear.domain.gauss_jordan import (
    GaussJordanResult,
    RowElimination,
    RowOperation,
    RowSwap,
    SolutionStatus,
    solve,
)
from linear.domain.models import (
    DEFAULT_A,
    DEFAULT_C,
    DEFAULT_SIZE,
    MAX_SIZE,
    SUPPORTED_SIZES,
    Matrix,
    MatrixKind,
    SystemInput,
    Vector,
)
from linear.domain.numbers import format_approx, format_number, is_valid_number_text, parse_number
from linear.domain.parsing import InputIssue, LinearSystem, SystemInputError, parse_system

__all__ = [
    "DEFAULT_A",
    "DEFAULT_C",
    "DEFAULT_SIZE",
    "MAX_SIZE",
    "SUPPORTED_SIZES",
    "GaussJordanResult",
    "InputIssue",
    "LinearSystem",
    "Matrix",
    "MatrixKind",
    "RowElimination",
    "RowOperation",
    "RowSwap",
    "SolutionStatus",
    "SystemInput",
    "SystemInputError",
    "Vector",
    "format_approx",
    "format_number",
    "format_numeric_equations",
    "format_raw_equations",
    "format_root_line",
    "format_row_operation",
    "format_symbolic_equations",
    "is_valid_number_text",
    "parse_number",
    "parse_system",
    "render_augmented_matrix",
    "render_matrix",
    "render_matrix_equation",
    "render_text_matrix",
    "render_vector",
    "solve",
    "variable_names",
]
