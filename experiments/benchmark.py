import argparse
import csv
import math
import subprocess
import time
from datetime import datetime
from pathlib import Path

from experiments.generator import generate_instance
from futoshiki.instance import parse_instance
from futoshiki.encoding import encode_futoshiki_instance
from futoshiki.dimacs import to_dimacs
from futoshiki.solver import parse_model
from futoshiki.solution import decode_solution, validate_solution

CONFIGURATIONS = {
    "initial": [
        (0.00, 0.25),
        (0.10, 0.50),
        (0.25, 0.25),
        (0.35, 0.05),
        (0.50, 0.10),
    ],
    "focused": [
        (0.10, 0.50),
        (0.05, 0.50),
        (0.10, 0.60),
        (0.15, 0.50),
        (0.10, 0.40),
    ]
}

CSV_FIELDS = ["instance", "size", "givens", "inequalities", "seed", "encoding", "variables", "clauses", "literals", "encoding_time", "solver_time", "cpu_time", "status"]

def extract_cpu_time(output: str) -> float | None:
    """Read Glucose's reported CPU time in seconds."""
    for line in output.splitlines():
        if line.strip().lower().startswith("c cpu time"):
            _, separator, value = line.partition(":")
            if separator and value.strip():
                try:
                    seconds = float(value.split()[0])
                    if math.isfinite(seconds) and seconds >= 0:
                        return seconds
                except ValueError:
                    pass
    return None

def benchmark_instance(instance_path: Path, solver: str, timeout: float, encoding: str = "pairwise") -> dict:
    """Encode, solve and validate one puzzle."""
    instance = parse_instance(instance_path.read_text(encoding="utf-8"))

    start = time.perf_counter()

    clauses = encode_futoshiki_instance(instance, encoding)
    num_variables = instance.size ** 3
    num_clauses = len(clauses)
    num_literals = sum(len(clause) for clause in clauses)

    dimacs = to_dimacs(clauses, num_variables)

    encoding_time = time.perf_counter() - start

    del clauses

    result = {
        "encoding": encoding,
        "variables": num_variables,
        "clauses": num_clauses,
        "literals": num_literals,
        "encoding_time": encoding_time,
        "solver_time": None,
        "cpu_time": None,
        "status": "",
    }

    start = time.perf_counter()

    try:
        process = subprocess.run(
            [solver, "-model", "-verb=1"],
            input=dimacs,
            capture_output=True,
            text=True,
            timeout=timeout
        )

    except subprocess.TimeoutExpired:
        result["solver_time"] = time.perf_counter() - start
        result["status"] = "TIMEOUT"
        return result

    result["solver_time"] = time.perf_counter() - start
    result["cpu_time"] = extract_cpu_time(process.stdout)

    instance_path.with_suffix(".log").write_text(process.stdout + "\n" + process.stderr, encoding="utf-8")

    if process.returncode == 10:
        model = parse_model(process.stdout)
        board = decode_solution(model, instance.size)

        if not validate_solution(board, instance):
            result["status"] = "INVALID_MODEL"
        else:
            result["status"] = "SAT"

    elif process.returncode == 20:
        result["status"] = "UNSAT"

    else:
        result["status"] = "ERROR"

    return result

def generate_cases(start_size: int, max_size: int, step: int, seeds: int, profile: str):
    """Yield the size, constraint counts and seed for each experiment."""
    for n in range(start_size, max_size + 1, step):
        seen = set()

        for given_ratio, inequality_ratio in CONFIGURATIONS[profile]:
            givens = round(n ** 2 * given_ratio)
            inequalities = round(2 * n * (n-1) * inequality_ratio)
            # Different ratios may round to the same counts on small boards.
            if (givens, inequalities) in seen:
                continue
            seen.add((givens, inequalities))
            for seed in range(1, seeds + 1):
                yield n, givens, inequalities, seed


def run_benchmark(args: argparse.Namespace) -> None:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

    directory = Path(__file__).resolve().parent / "results" / f"{timestamp}_{args.profile}_{args.encoding}"
    directory.mkdir(parents=True)
    results_path = directory / "results.csv"

    best_time, best_instance = -1.0, None

    print(f"Results: {results_path}", flush=True)

    with results_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        writer.writeheader()
        file.flush()

        cases = generate_cases(args.start_size, args.max_size, args.step, args.seeds, args.profile)
        for n, givens, inequalities, seed in cases:
            path = directory / f"random_{n}_{givens}_{inequalities}_{seed}.in"
            path.write_text(generate_instance(n, givens, inequalities, seed), encoding="utf-8")

            print(f"Testing {path.name}...", end="", flush=True)
            result = benchmark_instance(path, args.solver, args.timeout, args.encoding)

            writer.writerow({"instance": path.name, "size": n, "givens": givens, "inequalities": inequalities, "seed": seed, **result})
            file.flush()

            status, cpu_time = result["status"], result["cpu_time"]
            print(f"{status}, elapsed: {result['solver_time']:.3f} s, cpu time: {cpu_time} s")

            if status == "TIMEOUT":
                continue
            if status != "SAT" or cpu_time is None:
                raise RuntimeError(f"Unexpected result for {path.name}: {status}, CPU: {cpu_time}")

            if cpu_time > best_time:
                best_time, best_instance = cpu_time, path
            if cpu_time >= args.target and not args.keep_going:
                break

    if best_instance is None:
        print("No successfully solved instances.")
    else:
        print("Target reached!" if best_time >= args.target else "Target not reached.")
        print(f"Hardest instance: {best_instance}")
        print(f"Best CPU time: {best_time:.3f} s")

def main():
    parser = argparse.ArgumentParser(description="Search for difficult Futoshiki instances")

    parser.add_argument("--profile", choices=CONFIGURATIONS, default="focused")
    parser.add_argument("--start-size", type=int, default=10)
    parser.add_argument("--max-size", type=int, default=30)
    parser.add_argument("--step", type=int, default=2)
    parser.add_argument("--seeds", type=int, default=3)
    parser.add_argument("--target", type=float, default=10.0, help="Target CPU time in seconds")
    parser.add_argument("--timeout", type=float, default=60.0, help="Solver timeout in seconds")
    parser.add_argument("--solver", default="glucose")
    parser.add_argument("--keep-going", action="store_true", help="Test all cases even after reaching the target.")
    parser.add_argument("--encoding", choices=["pairwise", "optimized"], default="pairwise", help="CNF encoding to use.")


    args = parser.parse_args()

    if args.start_size < 1:
        parser.error("Start size must be positive")

    if args.max_size < args.start_size:
        parser.error("Max size must be at least start size")

    if args.step < 1 or args.seeds < 1:
        parser.error("Step and seeds must be positive")

    if args.target <= 0 or args.timeout <= args.target:
        parser.error("Timeout must be greater than positive target")

    try:
        run_benchmark(args)

    except KeyboardInterrupt:
        print("\nBenchmark interrupted. Completed results saved.")

    except (ValueError, RuntimeError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()