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
    """Extract the most relevant final solver statistics."""

    fields = {
        "cpu time": "CPU time",
        "restarts": "Restarts",
        "conflicts": "Conflicts",
        "decisions": "Decisions",
        "propagations": "Propagations",
    }

    statistics = {}

    for line in output.splitlines():
        if not line.startswith("c "):
            continue

        name, separator, value = line[2:].partition(":")
        name = name.strip().lower()

        if separator and name in fields:
            statistics[name] = value.split("(", 1)[0].strip()

    return "\n".join(
        f"{label}: {statistics[name]}"
        for name, label in fields.items()
        if name in statistics
    )
