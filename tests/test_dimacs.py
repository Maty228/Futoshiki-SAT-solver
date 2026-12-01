import unittest
from pathlib import Path

from futoshiki.dimacs import to_dimacs
from futoshiki.instance import load_instance
from futoshiki.encoding import encode_futoshiki_instance

class TestDimacs(unittest.TestCase):

    def test_simple_formula(self):
        clauses = [
            [1, 2, 3],
            [-1, -2],
            [-1, -3],
            [-2, -3],
        ]

        expected = (
            "p cnf 3 4\n"
            "1 2 3 0\n"
            "-1 -2 0\n"
            "-1 -3 0\n"
            "-2 -3 0\n"
        )

        self.assertEqual(to_dimacs(clauses, 3), expected)

    def test_empty_formula(self):
        self.assertEqual(to_dimacs([], 3), "p cnf 3 0\n")

    def test_empty_clause(self):
        self.assertEqual(to_dimacs([[]], 3), "p cnf 3 1\n0\n")

    def test_invalid_literal(self):
        with self.assertRaises(ValueError):
            to_dimacs([[1, 4]], 3)

    def test_zero_literal(self):
        with self.assertRaises(ValueError):
            to_dimacs([[1, 0]], 3)

    def test_real_instance(self):
        root = Path(__file__).resolve().parent.parent
        instance = load_instance(root / "instances/satisfiable.in")

        clauses = encode_futoshiki_instance(instance)
        dimacs = to_dimacs(clauses, instance.size ** 3)

        lines = dimacs.splitlines()

        self.assertEqual(lines[0], "p cnf 27 128")

        self.assertEqual(len(lines), 129)

        for line in lines[1:]:
            self.assertEqual(line.split()[-1], "0")

