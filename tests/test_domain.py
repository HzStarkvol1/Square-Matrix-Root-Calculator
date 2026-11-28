"""Alan mantığı (Gauss-Jordan, ayrıştırma ve denklem üretimi) birim testleri."""

import unittest
from fractions import Fraction

from linear.domain import (
    MatrixKind,
    SolutionStatus,
    SystemInput,
    SystemInputError,
    format_numeric_equations,
    format_symbolic_equations,
    parse_system,
    solve,
)


class GaussJordanDomainTests(unittest.TestCase):
    """1x1, 2x2, 3x3 ve 4x4 sistemler için Gauss-Jordan çözüm testleri."""

    def test_default_systems_for_all_supported_sizes(self) -> None:
        expected_roots = {
            1: (Fraction(2),),
            2: (Fraction(1), Fraction(2)),
            3: (Fraction(4), Fraction(-2), Fraction(2)),
            4: (Fraction(-1), Fraction(4), Fraction(0), Fraction(2)),
        }
        base = SystemInput()
        for size, expected in expected_roots.items():
            system = parse_system(base.with_size(size))
            result = solve(system)
            self.assertEqual(result.status, SolutionStatus.UNIQUE)
            self.assertEqual(result.roots, expected)
            assert result.diagonal is not None
            # Üst üçgen matriste köşegenin altı 0 olmalı
            for r in range(size):
                for c in range(r):
                    self.assertEqual(result.upper[r][c], 0)
            # Köşegen matriste köşegen dışı tüm A elemanları 0 olmalı
            for r in range(size):
                for c in range(size):
                    if r != c:
                        self.assertEqual(result.diagonal[r][c], 0)

    def test_inconsistent_and_infinite_systems(self) -> None:
        # x1 + x2 = 1, 2x1 + 2x2 = 5 -> Tutarsız
        inconsistent_input = (
            SystemInput(size=2)
            .with_cell(MatrixKind.A, 0, 0, "1")
            .with_cell(MatrixKind.A, 0, 1, "1")
            .with_cell(MatrixKind.A, 1, 0, "2")
            .with_cell(MatrixKind.A, 1, 1, "2")
            .with_cell(MatrixKind.C, 0, 0, "1")
            .with_cell(MatrixKind.C, 1, 0, "5")
        )
        res_inc = solve(parse_system(inconsistent_input))
        self.assertEqual(res_inc.status, SolutionStatus.INCONSISTENT)
        self.assertIsNone(res_inc.roots)

        # x1 + x2 = 1, 2x1 + 2x2 = 2 -> Sonsuz çözüm
        infinite_input = inconsistent_input.with_cell(MatrixKind.C, 1, 0, "2")
        res_inf = solve(parse_system(infinite_input))
        self.assertEqual(res_inf.status, SolutionStatus.INFINITE)
        self.assertIsNone(res_inf.roots)

    def test_invalid_or_empty_input_reports_locations(self) -> None:
        broken = (
            SystemInput(size=2)
            .with_cell(MatrixKind.A, 0, 1, "")
            .with_cell(MatrixKind.C, 1, 0, "abc")
        )
        with self.assertRaises(SystemInputError) as ctx:
            parse_system(broken)
        locations = [issue.location for issue in ctx.exception.issues]
        self.assertEqual(locations, ["A[1,2]", "C[2]"])

    def test_equations_for_each_dimension(self) -> None:
        for size in (1, 2, 3, 4):
            sym = format_symbolic_equations(size)
            self.assertEqual(len(sym), size)
            self.assertIn(f"x{size}", sym[-1])
        parsed_2x2 = parse_system(SystemInput(size=2))
        eqs = format_numeric_equations(parsed_2x2.a, parsed_2x2.c)
        self.assertEqual(eqs, ["(1)  2·x1 + 1·x2 = 4", "(2)  2·x1 + 2·x2 = 6"])


if __name__ == "__main__":
    unittest.main()
