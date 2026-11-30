"""Determinant hesaplama paketi.

Boyuta göre özelleştirilmiş, bağımsız ve kolay değiştirilebilir modüller:
  * `rule_1x1`              : 1x1 matrisler (det = a11)
  * `rule_2x2`              : 2x2 matrisler (a11·a22 - a12·a21)
  * `rule_3x3`              : 3x3 matrisler (Basketweave / Sarrus kuralı)
  * `rule_upper_triangular` : 4x4+ matrisler (Üst üçgen matrisi köşegen çarpımı)
  * `calculator`            : Boyuta göre otomatik yönlendirici
"""

from linear.domain.determinant.calculator import (
    calculate_determinant,
    describe_method_for_size,
)
from linear.domain.determinant.models import (
    DeterminantMethod,
    DeterminantResult,
    DeterminantStep,
)
from linear.domain.determinant.rule_1x1 import determinant_1x1
from linear.domain.determinant.rule_2x2 import determinant_2x2
from linear.domain.determinant.rule_3x3 import determinant_3x3_basketweave
from linear.domain.determinant.rule_upper_triangular import determinant_upper_triangular

__all__ = [
    "DeterminantMethod",
    "DeterminantResult",
    "DeterminantStep",
    "calculate_determinant",
    "describe_method_for_size",
    "determinant_1x1",
    "determinant_2x2",
    "determinant_3x3_basketweave",
    "determinant_upper_triangular",
]
