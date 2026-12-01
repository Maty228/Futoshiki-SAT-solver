import unittest
import shutil
from pathlib import Path

from futoshiki.solver import parse_model, solve, extract_statistics
from futoshiki.instance import load_instance
from futoshiki.encoding import encode_futoshiki_instance
from futoshiki.dimacs import to_dimacs
from futoshiki.solution import decode_solution, validate_solution


class TestModelParser(unittest.TestCase):
    def test_single_line_model(self):
        output = "s SATISFIABLE\nv 1 -2 3 0\n"

        self.assertEqual(parse_model(output), [1, -2, 3])

    def test_multiline_model(self):
        output = "s SATISFIABLE\nv 1 -2 3\nv -4 5 -6 0\n"

        self.assertEqual(parse_model(output), [1, -2, 3, -4, 5, -6])

    def test_unsat_output(self):
        self.assertEqual(parse_model("s UNSATISFIABLE\n"), [])

    def test_ignore_statistics(self):
        output = "c Number of variables: 3\nc Conflicts: 12\ns SATISFIABLE\nv 1 -2 3 0\n"

        self.assertEqual(parse_model(output), [1, -2, 3])

class TestGlucoseSolver(unittest.TestCase):

    def test_simple_sat(self):
        result = solve("p cnf 1 1\n1 0\n")

        self.assertTrue(result.satisfiable)
        self.assertIn(1, result.model)

    def test_simple_unsat(self):
        result = solve("p cnf 1 2\n1 0\n-1 0\n")

        self.assertFalse(result.satisfiable)
        self.assertEqual(result.model, [])

    def test_satisfiable_instance(self):
        root = Path(__file__).resolve().parent.parent

        instance = load_instance(root / "instances/satisfiable.in")

        clauses = encode_futoshiki_instance(instance)
        dimacs = to_dimacs(clauses, instance.size ** 3)

        result = solve(dimacs)

        self.assertTrue(result.satisfiable)
        self.assertTrue(result.model)

        board = decode_solution(result.model, instance.size)
        self.assertTrue(validate_solution(board, instance))

    def test_unsatisfiable_instance(self):
        root = Path(__file__).resolve().parent.parent

        instance = load_instance(root / "instances/unsatisfiable.in")

        clauses = encode_futoshiki_instance(instance)
        dimacs = to_dimacs(clauses, instance.size ** 3)

        result = solve(dimacs)

        self.assertFalse(result.satisfiable)
        self.assertEqual(result.model, [])

class TestStatistics(unittest.TestCase):
    def test_extract_statistics(self):
        output = """
c Number of variables: 3
c Conflicts: 12
c CPU time: 0.01 s
s SATISFIABLE
v 1 -2 3 0
    """

        expected = """c Number of variables: 3
c Conflicts: 12
c CPU time: 0.01 s
""".strip()

        self.assertEqual(extract_statistics(output), expected)

    def test_no_statistics(self):
        output = "s SATISFIABLE\nv 1 -2 3 0\n"

        self.assertEqual(extract_statistics(output), "")

    def test_unsat_statistics(self):
        output = "c conclicts: 5\ns UNSATISFIABLE\n"

        self.assertEqual(extract_statistics(output), "c conclicts: 5")