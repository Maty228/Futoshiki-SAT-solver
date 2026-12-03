import unittest

from itertools import product

from futoshiki.encoding import (
    variable_id,
    at_most_one,
    encode_optimized_grid,
    encode_optimized_inequality,
    encode_optimized_futoshiki,
    encode_futoshiki,
    encode_futoshiki_instance,
)

from futoshiki.instance import load_instance

def satisfies(clauses: list[list[int]], true_variables: set[int]) -> bool:
    for clause in clauses:
        if not any(
                (literal > 0 and literal in true_variables) or
                (literal < 0 and -literal not in true_variables)
                for literal in clause):
            return False
    return True

class TestOptimizedEncoding(unittest.TestCase):
    def test_at_most_one(self):
        self.assertEqual(at_most_one([1, 2, 3]),[[-1, -2], [-1, -3], [-2, -3]])

    def test_grid_clause_count(self):
        n = 4
        expected = n**2 + n**3 * (n-1)

        self.assertEqual(len(encode_optimized_grid(n)), expected)

    def test_inequality_clause_count(self):
        n = 4

        clauses = encode_optimized_inequality(n, 0, 0, "<", 0, 1)
        self.assertEqual(len(clauses), n)

    def test_invalid_operator(self):
        with self.assertRaises(ValueError):
            encode_optimized_inequality(3, 0, 0, "=", 0, 1)

    def test_less_than(self):
        n = 4

        clauses = encode_optimized_inequality(n, 0, 0, "<", 0, 1)
        for a in range(1, n + 1):
            for b in range(1, n + 1):
                assignment = {variable_id(0, 0, a, n), variable_id(0, 1, b, n)}

                self.assertEqual(satisfies(clauses, assignment), a < b)

    def test_greater_than(self):
        n = 4

        clauses = encode_optimized_inequality(n, 0, 0, ">", 0, 1)
        for a in range(1, n + 1):
            for b in range(1, n + 1):
                assignment = {variable_id(0, 0, a, n), variable_id(0, 1, b, n)}

                self.assertEqual(satisfies(clauses, assignment), a > b)

    def test_encoding_equivalence(self):
        n = 2

        cases = [
            ([], []),
            ([(0, 0, 1)], []),
            ([], [(0, 0, "<", 0, 1)]),
            ([], [(0, 0, ">", 0, 1)]),
            ([(0, 0, 1), (0, 1, 1)], []),
        ]

        for givens, inequalities in cases:
            original = encode_futoshiki(n, givens, inequalities)

            optimized = encode_optimized_futoshiki(n, givens, inequalities)

            for values in product([False, True], repeat=n ** 3):
                assignment = {
                    i + 1
                    for i, value in enumerate(values)
                    if value
                }

                self.assertEqual(satisfies(original, assignment), satisfies(optimized, assignment))

    def test_sample_clause_count(self):
        instance = load_instance("instances/satisfiable.in")
        original = encode_futoshiki_instance(instance, "pairwise")
        optimized = encode_futoshiki_instance(instance, "optimized")

        self.assertEqual(len(original), 128)
        self.assertEqual(len(optimized), 74)

    def test_invalid_encoding(self):
        instance = load_instance("instances/satisfiable.in")

        with self.assertRaises(ValueError):

            encode_futoshiki_instance(instance, "unknown")
