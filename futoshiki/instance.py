from dataclasses import dataclass
from pathlib import Path

@dataclass
class FutoshikiInstance:
    size: int
    givens: list[tuple[int, int, int]]
    inequalities: list[tuple[int, int, str, int, int]]

def parse_integer(value: str, line_number: int) -> int:
    """Parse an integer and report its line on error."""

    try:
        return int(value)
    except ValueError:
        raise ValueError(f"Line {line_number}: expected an integer, got {value}.")

def parse_instance(text: str) -> FutoshikiInstance:

    size = None
    givens = []
    inequalities = []
    used_cells = set()

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        # Remove comments and surrounding whitespace
        line = raw_line.split("#", 1)[0].strip()

        if not line:
            continue

        parts = line.split()
        command = parts[0]

        if size is None and command != "size":
            raise ValueError(f"Line {line_number}: expected 'size N' first, got {command}.")


        if command == "size":
            if size is not None or len(parts) != 2:
                raise ValueError(f"Line {line_number}: invalid size declaration")

            size = parse_integer(parts[1], line_number)

            if size < 1:
                raise ValueError("Grid size must be positive")

        elif command == "given":
            if len(parts) != 4:
                raise ValueError(f"Line {line_number}: expected 'given row col value'")
            row, col, value = [parse_integer(x, line_number) for x in parts[1:]]

            if not (0 <= row < size and 0 <= col < size):
                raise ValueError(f"Line {line_number}: cell out of bounds")

            if not (1 <= value <= size):
                raise ValueError(f"Line {line_number}: invalid given value")

            if (row, col) in used_cells:
                raise ValueError(f"Line {line_number}: duplicate given cell")

            used_cells.add((row, col))
            givens.append((row, col, value))

        elif command == "ineq":
            if len(parts) != 6:
                raise ValueError(f"Line {line_number}: invalid inequality")

            row1 = parse_integer(parts[1], line_number)
            col1 = parse_integer(parts[2], line_number)
            operator = parts[3]
            row2 = parse_integer(parts[4], line_number)
            col2 = parse_integer(parts[5], line_number)

            if operator not in ("<", ">"):
                raise ValueError(f"Line {line_number}: invalid operator '{operator}'")

            for row, col in [(row1, col1), (row2, col2)]:

                if not (0 <= row < size and 0 <= col < size):
                    raise ValueError(f"Line {line_number}: cell out of bounds")

            # Inequalities are allowed only between adjacent cells
            distance = abs(row1 - row2) + abs(col1 - col2)
            if distance != 1:
                raise ValueError(f"Line {line_number}: inequality cells must be adjacent")

            inequalities.append((row1, col1, operator, row2, col2))

        else:
            raise ValueError(f"Line {line_number}: unknown command '{command}'")

    if size is None:
        raise ValueError("Missing grid size")

    return FutoshikiInstance(size, givens, inequalities)

def load_instance(path: str | Path) -> FutoshikiInstance:
    """Load a Futoshiki instance from a file."""
    text = Path(path).read_text(encoding="utf-8")
    return parse_instance(text)

