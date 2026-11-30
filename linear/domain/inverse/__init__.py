"""Matris tersi (A⁻¹) hesaplama paketi.

Boyuta göre özelleştirilmiş, bağımsız ve kolay değiştirilebilir modüller:
  * `rule_1x1`          : 1x1 matrisler (girdinin çarpmaya göre tersi: 1 / a11)
  * `rule_2x2`          : 2x2 matrisler (Theorem 2.14 determinant formülü)
  * `rule_gauss_jordan` : 3x3+ matrisler ([A | In] → [In | A⁻¹] Inverse Method)
  * `calculator`        : Boyuta göre otomatik yönlendirici
  * `formatter`         : Adım adım okunaklı metin biçimlendiricileri
"""

from linear.domain.inverse.calculator import (
    calculate_inverse,
    describe_inverse_method_for_size,
)
from linear.domain.inverse.formatter import (
    format_inverse_overview,
    format_inverse_row_operation,
    format_inverse_steps,
    format_inverse_summary,
    render_split_augmented_matrix,
)
from linear.domain.inverse.models import (
    InverseMethod,
    InverseResult,
    InverseRowElimination,
    InverseRowOperation,
    InverseRowScale,
    InverseRowStep,
    InverseRowSwap,
    InverseStatus,
    InverseStep,
)
from linear.domain.inverse.rule_1x1 import inverse_1x1
from linear.domain.inverse.rule_2x2 import inverse_2x2_theorem_2_14
from linear.domain.inverse.rule_gauss_jordan import (
    identity_matrix,
    inverse_gauss_jordan,
    multiply_matrices,
)

__all__ = [
    "InverseMethod",
    "InverseResult",
    "InverseRowElimination",
    "InverseRowOperation",
    "InverseRowScale",
    "InverseRowStep",
    "InverseRowSwap",
    "InverseStatus",
    "InverseStep",
    "calculate_inverse",
    "describe_inverse_method_for_size",
    "format_inverse_overview",
    "format_inverse_row_operation",
    "format_inverse_steps",
    "format_inverse_summary",
    "identity_matrix",
    "inverse_1x1",
    "inverse_2x2_theorem_2_14",
    "inverse_gauss_jordan",
    "multiply_matrices",
    "render_split_augmented_matrix",
]
