import argparse
import random

from pathlib import Path


def generate_board(n: int, rng: random.Random) -> list[list[int]]:
    """Build a board with shuffled rows, columns and values."""

    rows = list(range(n))
    cols = list(range(n))
    values = list(range(1, n+1))

    # Shuffling rows, columns and values preserves board validity
    rng.shuffle(rows)
    rng.shuffle(cols)
    rng.shuffle(values)

    board = []
    for row in rows:
        board_row = []

        for col in cols:
            ## Cycling indexing ensures each value appears once in every row and column.
            value = values[(row+col) % n]
            board_row.append(value)

        board.append(board_row)

    return board


def generate_givens(board: list[list[int]], count: int, rng: random.Random) -> list[tuple[int, int, int]]:
    """Select distinct cells and copy their values from the solution."""
    n = len(board)

    cells = [
        (row, col)
        for row in range(n)
        for col in range(n)
    ]

    selected = rng.sample(cells, count)

    givens = []

    for row, col in selected:
        givens.append((row, col, board[row][col]))

    return givens

def generate_inequalities(board: list[list[int]], count: int, rng: random.Random) -> list[tuple[int, int, str, int, int]]:
    """Sample adjacent pairs and choose signs consistent with the solution."""
    n = len(board)
    neighbours = []

    # Look only right and down so each neighboring pair appears once.
    for row in range(n):
        for col in range(n):
            if col + 1 < n:
                neighbours.append((row, col, row, col+1))
            if row + 1 < n:
                neighbours.append((row, col, row+1, col))

    selected = rng.sample(neighbours, count)
    inequalities = []

    for row1, col1, row2, col2 in selected:
        a = board[row1][col1]
        b = board[row2][col2]

        operator = "<" if a < b else ">"

        inequalities.append((row1, col1, operator, row2, col2))

    return inequalities

def generate_instance(n: int, given_count: int, inequality_count: int, seed: int) -> str:
    """Return an instance in the solver input format, with a known solution."""
    if n < 1:
        raise ValueError("Grid size must be positive")

    if not 0 <= given_count <= n**2:
        raise ValueError("Invalid number of givens")

    if not 0 <= inequality_count <= 2 * n * (n-1):
        raise ValueError("Invalid number of inequalities")

    rng = random.Random(seed)

    board = generate_board(n, rng)
    givens = generate_givens(board, given_count, rng)
    inequalities = generate_inequalities(board, inequality_count, rng)

    lines = [f"size {n}"]
    for row, col, value in givens:
        lines.append(f"given {row} {col} {value}")
    for r1, c1, operator, r2, c2 in inequalities:
        lines.append(f"ineq {r1} {c1} {operator} {r2} {c2}")

    return "\n".join(lines) + "\n"

def main():
    parser = argparse.ArgumentParser(description="Generate random Futoshiki instance.")

    parser.add_argument("size", type=int)
    parser.add_argument("--givens", type=int, default=0)
    parser.add_argument("--inequalities", type=int, default=0)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args()

    try:
        instance = generate_instance(args.size, args.givens, args.inequalities, args.seed)
        if args.output is not None:
            args.output.write_text(instance, encoding="utf-8")
            print(f"Instance was written to {args.output}")
        else:
            print(instance, end="")

    except (ValueError, OSError) as error:
        parser.error(str(error))

if __name__ == "__main__":
    main()