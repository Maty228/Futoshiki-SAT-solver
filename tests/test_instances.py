import unittest

from futoshiki.instance import parse_instance, load_instance
from futoshiki.encoding import encode_futoshiki_instance, encode_futoshiki


class TestInstanceParser(unittest.TestCase):
    def test_valid_instance(self):
        text = """
        # Example puzzle
        size 3

        given 0 0 1
        given 1 1 3
        ineq 0 0 < 0 1
        """

        instance = parse_instance(text)
        self.assertEqual(instance.size, 3)
        self.assertEqual(instance.givens, [(0, 0, 1), (1, 1, 3)])
        self.assertEqual(instance.inequalities, [(0, 0, "<", 0, 1)])

    def test_missing_size(self):
        with self.assertRaises(ValueError):
            parse_instance("given 0 0 1")

    def test_invalid_size(self):
        with self.assertRaises(ValueError):
            parse_instance("size 0")

    def test_invalid_givens(self):
        with self.assertRaises(ValueError):
            parse_instance("size 3\n given 0 0 4")

    def test_duplicate_given(self):
        text = """
        size 3
        given 0 0 1
        given 0 0 2
        """

        with self.assertRaises(ValueError):
            parse_instance(text)

    def test_invalid_inequality(self):
        with self.assertRaises(ValueError):
            parse_instance("size 3\nineq 0 0 = 0 1")

    def test_non_adjacent_cells(self):
        with self.assertRaises(ValueError):
            parse_instance("size 3\nineq 0 0 < 2 2")

    def test_unknown_command(self):
        with self.assertRaises(ValueError):
            parse_instance("size 3\ninvalid 0 0 1")

    def test_satisfiable_example(self):
        instance = load_instance("instances/satisfiable.in")

        self.assertEqual(instance.size, 3)
        self.assertEqual(len(instance.givens), 2)
        self.assertEqual(len(instance.inequalities), 3)

        clauses = encode_futoshiki_instance(instance)

        # 108 base clauses + 2 givens + 18 inequality clauses
        self.assertEqual(len(clauses), 128)

    def test_encode_futoshiki_instance(self):
        instance = load_instance("instances/satisfiable.in")

        expected = encode_futoshiki(instance.size, instance.givens, instance.inequalities)

        self.assertEqual(expected, encode_futoshiki_instance(instance))

    def test_unsatisfiable_exampl_is_valid_input(self):
        instance = load_instance("instances/unsatisfiable.in")

        # The parser should accept structurally valid UNSAT instances

        self.assertEqual(instance.size, 2)
        self.assertEqual(len(instance.givens), 2)