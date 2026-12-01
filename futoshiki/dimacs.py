def to_dimacs(clauses: list[list[int]], num_variables: int) -> str:
    """Convert CNF clauses to DIMACS CNF format."""

    if num_variables < 0:
        raise ValueError("Number of variables cannot be negative")

    lines = [f"p cnf {num_variables} {len(clauses)}"]

    for clause in clauses:
        for literal in clause:
            if literal == 0 or abs(literal) > num_variables:
                raise ValueError(f"Invalid SAT literal: {literal}")

        lines.append(" ".join(map(str, [*clause, 0])))

    return "\n".join(lines) + "\n"
