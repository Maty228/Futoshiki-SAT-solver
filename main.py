import argparse
from pathlib import Path

from futoshiki.instance import load_instance
from futoshiki.encoding import encode_futoshiki_instance
from futoshiki.dimacs import to_dimacs
from futoshiki.solver import solve, extract_statistics
from futoshiki.solution import decode_solution, validate_solution, format_solution

def main():
    parser = argparse.ArgumentParser(description="Solve Futoshiki puzzle using Glucose.")

    parser.add_argument("input", type=Path, help="Path to a Futoshiki instance file")

    parser.add_argument("-o", "--output", type=Path, help="Path to the output DIMACS CNF file")

    parser.add_argument("--solver", default="glucose", help="Path to Glucose executable")

    parser.add_argument("--cnf-only", action="store_true", help="Generate DIMACS CNF without solving")

    parser.add_argument("--stats", action="store_true", help="Display SAT solver statistics")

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
        if args.cnf_only:
            if not args.output:
                print(dimacs, end="")
            return

        result = solve(dimacs, args.solver)

        if result.satisfiable:
            board = decode_solution(result.model, instance.size)
            if not validate_solution(board, instance):
                raise RuntimeError("Decoded solution is invalid")
            print("SATISFIABLE")
            print(format_solution(board))
        else:
            print("UNSATISFIABLE")

        if args.stats:
            print("\nEncoding statistics:")
            print(f"Variables: {instance.size ** 3}")
            print(f"Clauses: {len(clauses)}")
            print(f"Solver elapsed time: {result.elapsed_time:.6f} s")

            print("\nGlucose statistics:")
            print(extract_statistics(result.output))

    except (ValueError, OSError, RuntimeError) as error:
        parser.error(str(error))

if __name__ == "__main__":
    main()