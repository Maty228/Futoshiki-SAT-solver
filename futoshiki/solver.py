import subprocess
from dataclasses import dataclass
from time import perf_counter

@dataclass
class SolverResult:
    satisfiable: bool
    model: list[int]
    output: str
    elapsed_time: float


def parse_model(output: str) -> list[int]:
    """Extract the SAT model from Glucose output."""
    model = []

    for line in output.splitlines():
        parts = line.split()

        if not parts or parts[0] != "v":
            continue
        for value in parts[1:]:
            literal = int(value)
            if literal == 0:
                break
            model.append(literal)
    return model

def solve(dimacs: str, executable: str="glucose") -> SolverResult:
    """Solve a DIMACS CNF formula using Glucose."""

    start = perf_counter()
    process = subprocess.run(
        [executable, "-model"],
        input=dimacs,
        capture_output=True,
        text=True,
    )

    elapsed_time = perf_counter() - start

    output = process.stdout

    if process.returncode == 10:
        model = parse_model(output)

        return SolverResult(True, model, output, elapsed_time)
    if process.returncode == 20:
        return SolverResult(False, [], output, elapsed_time)

    raise RuntimeError(f"Glucose failed with exit code {process.returncode}:\n{process.stderr}\n{process.stdout}")


def extract_statistics(output: str) -> str:
    """Extract statistics and information from Glucose output."""

    lines = []

    for line in output.splitlines():
        if line.startswith("c ") or line == "c":
            lines.append(line)

    return "\n".join(lines)
