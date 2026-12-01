from .encoding import decode_variable_id
from .instance import FutoshikiInstance

def decode_solution(model: list[int], n: int) -> list[list[int]]:
    """Decode a SAT model into a Futoshiki board."""
    if n < 1:
        raise ValueError("Grid size must be positive")

    board = [[0 for _ in range(n)] for _ in range(n)]

    for literal in model:
        if not 1 <= abs(literal) <= n ** 3:
            raise ValueError(f"Invalid literal {literal}")

        if literal < 0:
            continue

        row, col, value = decode_variable_id(literal, n)

        if board[row][col] != 0:
            raise ValueError(f"Multiple values assigned to cell ({row}, {col})")

        board[row][col] = value

    for row in board:
        if 0 in row:
            raise ValueError(f"Incomplete SAT model")

    return board

def validate_solution(board: list[list[int]], instance: FutoshikiInstance) -> bool:
    """Check whether the board satisfies all Futoshiki rules."""

    n = instance.size

    if n < 1 or len(board) != n:
        return False

    expected = set(range(1, n+1))

    # Check rows
    for row in board:
        if len(row) != n or set(row) != expected:
            return False

    for col in range(n):
        values = {board[row][col] for row in range(n)}

        if values != expected:
            return False

    # Check predefined values

    for row, col, value in instance.givens:
        if board[row][col] != value:
            return False

    # Check inequalities
    for row1, col1, operator, row2, col2 in instance.inequalities:
        a = board[row1][col1]
        b = board[row2][col2]
        if operator == "<":
            if a >= b:
                return False
        elif operator == ">":
            if a <= b:
                return False
        else:
            return False

    return True

def format_solution(board: list[list[int]]) -> str:
    """Format a Futoshiki board for readable output."""

    width = len(str(len(board)))
    lines = []

    for row in board:
        line = " ".join(str(value) for value in row)
        lines.append(line)

    return "\n".join(lines)