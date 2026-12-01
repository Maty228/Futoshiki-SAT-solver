import unittest

from futoshiki.instance import FutoshikiInstance
from futoshiki.solution import decode_solution, validate_solution, format_solution

class TestSolutionDecode(unittest.TestCase):
    def test_valid_model(self):
        model = [
            1, -2, -3,
            -4, 5, -6,
            -7, -8, 9,
            -10, 11, -12,
            -13, -14, 15,
            16, -17, -18,
            -19, -20, 21,
            22, -23, -24,
            -25, 26, -27,
        ]

        expected = [
            [1, 2, 3],
            [2, 3, 1],
            [3, 1, 2],
        ]

        self.assertEqual(decode_solution(model, 3), expected)

    def test_incomplete_model(self):
        model = [1, 5, 9]

        with self.assertRaises(ValueError):
            decode_solution(model, 3)

    def test_multiple_values_in_cell(self):
        model = [1, 2, 5, 9, 11, 15, 16, 21, 22, 26]

        with self.assertRaises(ValueError):
            decode_solution(model, 3)

    def test_invalid_literal(self):
        for literal in (0, 28, -28):
            with self.assertRaises(ValueError):
                decode_solution([literal], 3)

    def test_single_cell(self):
        self.assertEqual(decode_solution([1], 1), [[1]])

class TestSolutionValidation(unittest.TestCase):
    def setUp(self):
        self.board = [
            [1, 2, 3],
            [2, 3, 1],
            [3, 1, 2],
        ]

        self.instance = FutoshikiInstance(size=3, givens=[(0, 0, 1), (1, 1, 3)], inequalities=[(0, 0, "<", 0, 1), (0, 2, ">", 1, 2)])

    def test_valid_solution(self):
        self.assertTrue(validate_solution(self.board, self.instance))

    def test_invalid_dimensions(self):
        board = [[1, 2], [2, 1]]

        self.assertFalse(validate_solution(board, self.instance))

    def test_invalid_row(self):
        board = [
            [1, 1, 1],
            [2, 2, 2],
            [3, 3, 3],
        ]

        self.assertFalse(validate_solution(board, self.instance))

    def test_invalid_column(self):
        board = [
            [1, 2, 3],
            [1, 2, 3],
            [1, 2, 3],
        ]

        self.assertFalse(validate_solution(board, self.instance))

    def test_violated_givens(self):
        instance = FutoshikiInstance(3, [(0, 0, 2)], [])

        self.assertFalse(validate_solution(self.board, instance))

    def test_violated_inequality(self):
        instance = FutoshikiInstance(3, [], [(0, 0, ">", 0, 1)])
        self.assertFalse(validate_solution(self.board, instance))

class TestSolutionFormatting(unittest.TestCase):
    def test_format_solution(self):
        board = [
            [1, 2, 3],
            [2, 3, 1],
            [3, 1, 2],
        ]

        expected = "1 2 3\n2 3 1\n3 1 2"

        self.assertEqual(format_solution(board), expected)





