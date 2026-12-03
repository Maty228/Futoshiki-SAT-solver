from itertools import combinations
from .instance import FutoshikiInstance
def variable_id(row: int, col: int, value: int, n: int) -> int:
    """Return the SAT variable ID for a cell and its value."""
    return (row * n + col) * n + value

def decode_variable_id(variable: int, n: int) -> tuple[int, int, int]:
    """Convert a SAT variable ID back to its row, column and value."""
    if n < 1:
        raise ValueError(f"Grid size must be positive")

    if not 1 <= variable <= n ** 3:
        raise ValueError(f"Invalid variable ID: {variable}")

    index = variable - 1

    row = index // (n * n)
    col = (index // n) % n
    value = index % n +1

    return row, col, value


def at_most_one(variables: list[int]) -> list[list[int]]:
    """Prevent any two variables from being true simultaneously."""
    clauses = []
    for a, b in combinations(variables, 2):
        clauses.append([-a, -b])
    return clauses

def exactly_one(variables: list[int]) -> list[list[int]]:
    """Encode exactly one true variable using pairwise constraints."""
    clauses = [variables]
    clauses.extend(at_most_one(variables))

    return clauses

def encode_cells(n: int) -> list[list[int]]:
    """Each cell must contain exactly one value."""
    clauses = []

    for row in range(n):
        for col in range(n):
            variables = [
                variable_id(row, col, value, n)
                for value in range(1, n + 1)
            ]
            clauses.extend(exactly_one(variables))

    return clauses

def encode_rows(n: int) -> list[list[int]]:
    """Each value must occur exactly once in every row."""
    clauses = []

    for row in range(n):
        for value in range (1, n + 1):
            variables = [
                variable_id(row, col, value, n)
                for col in range(n)
            ]
            clauses.extend(exactly_one(variables))

    return clauses

def encode_columns(n: int) -> list[list[int]]:
    """Each value must occur exactly once in every column."""
    clauses = []

    for col in range(n):
        for value in range(1, n + 1):
            variables = [
                variable_id(row, col, value, n)
                for row in range(n)
            ]

            clauses.extend(exactly_one(variables))

    return clauses


def encode_inequality(n: int, row1: int, col1: int, operator: str, row2: int, col2: int) -> list[list[int]]:
    """Encode an inequality between two cells."""
    if operator not in ("<", ">"):
        raise ValueError(f"Invalid inequality operator: {operator}")

    clauses = []

    for value1 in range(1, n + 1):
        for value2 in range(1, n + 1):
            # Check if the combination violates the inequality
            if operator == "<":
                invalid = value1 >= value2
            else:
                invalid = value1 <= value2

            if invalid:
                a = variable_id(row1, col1, value1, n)
                b = variable_id(row2, col2, value2, n)
                clauses.append([-a, -b])

    return clauses

def encode_inequalities(n: int, inequalities: list[tuple[int, int, str, int, int]]) -> list[list[int]]:
    """Encode all inequality constraints."""
    clauses = []

    for row1, col1, operator, row2, col2 in inequalities:
        clauses.extend(encode_inequality(n, row1, col1, operator, row2, col2))

    return clauses


def encode_givens(n: int, givens: list[tuple[int, int, int]]) -> list[list[int]]:
    """Encode predefined cell values as unit clauses."""

    clauses = []

    for row, col, value in givens:
        if not (0 <= row < n and 0 <= col < n and 1 <= value <= n):
            raise ValueError(f"Invalid given: ({row}, {col}, {value})")

        clauses.append([variable_id(row, col, value, n)])

    return clauses

def encode_optimized_grid(n: int) -> list[list[int]]:
    """Encode the grid using only necessary constraints."""
    clauses = []

    # Every cell must contain at least one value.
    for row in range(n):
        for col in range(n):
            variables = [variable_id(row, col, value, n)
                         for value in range(1, n + 1)
                         ]
            clauses.append(variables)

    # Every value may occur at most once in each row.
    for row in range(n):
        for value in range(1, n + 1):
            variables = [variable_id(row, col, value, n)
                         for col in range(n)]
            clauses.extend(at_most_one(variables))

    # Every value may occur at most once in every column.
    for col in range(n):
        for value in range(1, n + 1):
            variables = [variable_id(row, col, value, n)
                         for row in range(n)]
            clauses.extend(at_most_one(variables))

    return clauses

def encode_optimized_inequality(n: int, row1: int, col1: int, operator: str, row2: int, col2: int) -> list[list[int]]:
    """Encode an inequality using allowed values of the second cell."""
    if operator == ">":
        # Just swap the values
        row1, col1, row2, col2 = row2, col2, row1, col1
    elif operator != "<":
        raise ValueError(f"Invalid inequality operator: {operator}")

    clauses = []

    for a in range(1, n + 1):
        clause = [-variable_id(row1, col1, a, n)]

        # if the first cell contains a, the second must contain one of the values greater than a.
        for b in range(a+1, n+1):
            clause.append(variable_id(row2, col2, b, n))

        clauses.append(clause)

    return clauses

def encode_optimized_inequalities(n: int, inequalities: list[tuple[int, int, str, int, int]]) -> list[list[int]]:
    clauses = []

    for row1, col1, operator, row2, col2 in inequalities:
        clauses.extend(encode_optimized_inequality(n, row1, col1, operator, row2, col2))

    return clauses

def encode_futoshiki(n: int, givens: list[tuple[int, int, int]], inequalities: list[tuple[int, int, str, int ,int]]) -> list[list[int]]:
    """Encode a complete Futoshiki puzzle into CNF."""
    if n < 1:
        raise ValueError("Grid size must be positive")

    clauses = []

    clauses.extend(encode_cells(n))
    clauses.extend(encode_rows(n))
    clauses.extend(encode_columns(n))
    clauses.extend(encode_givens(n, givens))
    clauses.extend(encode_inequalities(n, inequalities))

    return clauses


def encode_optimized_futoshiki(n: int, givens: list[tuple[int, int, int]], inequalities: list[tuple[int, int, str, int ,int]]) -> list[list[int]]:
    if n < 1:
        raise ValueError("Grid size must be positive")

    clauses = []

    clauses.extend(encode_optimized_grid(n))
    clauses.extend(encode_givens(n, givens))
    clauses.extend(encode_optimized_inequalities(n, inequalities))

    return clauses


def encode_futoshiki_instance(instance: FutoshikiInstance, encoding: str = "pairwise") -> list[list[int]]:
    """Encode a FutoshikiInstance into CNF."""
    if encoding == "pairwise":
        return encode_futoshiki(instance.size, instance.givens, instance.inequalities)
    if encoding == "optimized":
        return encode_optimized_futoshiki(instance.size, instance.givens, instance.inequalities)

    raise ValueError(f"Invalid encoding: {encoding}")

