import argparse
from pathlib import Path

from futoshiki.instance import load_instance
from futoshiki.encoding import encode_futoshiki_instance
from futoshiki.dimacs import to_dimacs

def main():
    parser = argparse.ArgumentParser(description="Encode a Futoshiki puzzle into DIMACS CNF.")

    parser.add_argument("input", type=Path, help="Path to a Futoshiki instance file")

    parser.add_argument("-o", "--output", type=Path, help="Path to the output DIMACS CNF file")

    args = parser.parse_args()

    try:
        # Load the puzzle
        instance = load_instance(args.input)

        # Encode it into SAT
        clauses = encode_futoshiki_instance(instance)

        # Convert the clauses to DIMACS
        dimacs = to_dimacs(clauses, instance.size ** 3)

        if args.output:
            args.output.write_text(dimacs, encoding="utf-8")
            print(f"CNF written to {args.output}")
        else:
            print(dimacs, end="")

    except (ValueError, OSError) as error:
        parser.error(str(error))

if __name__ == "__main__":
    main()