# Futoshiki SAT Solver

A Python implementation of a Futoshiki solver using SAT encoding and Glucose 4.2.

The program reads a Futoshiki puzzle, creates a CNF formula in DIMACS format, solves it using Glucose and converts
the resulting SAT model back into a board. I implemented two different encodings to compare their size and solving time.

## Problem definition

Futoshiki is a logic puzzle played on an $n \times n$ grid. The goal is to fill the grid with numbers from 1 to $n$ such
that every number appears exactly once in each row and column. Some cells have predefined values and some pairs of adjacent cells
have inequality constraints.

Let:

- $n \in \mathbb{N}, n \geq 1$ be the size of the grid.
- $R = \{0, \ldots, n-1\}$ be the set of row and column indices.
- $V = \{1, \ldots, n\}$ be the set of possible values.
- $G \subseteq R \times R \times V$ be the predefined values, with at most one given per cell.
- $I$ be the set of inequalities $(r_1, c_1, op, r_2, c_2)$, where $r_1, c_1, r_2, c_2 \in R$, $op \in \{<, >\}$ and $|r_1-r_2| + |c_1-c_2| = 1$.

The decision variables of the original problem are the cell values $b_{r,c} \in V$, for every $r, c \in R$.

The constraints are

+ For every row $r$ and distinct columns $c, d$, $b_{r, c} \ne b_{r, d}$
+ For every column $c$ and distinct rows $r, s$, $b_{r, c} \ne b_{s, c}$
+ For every $(r, c, v) \in G$, $b_{r,c}=v$
+ For every inequality in $I$, $b_{r_1, c_1}\ op\ b_{r_2, c_2}$

Since a row or column has $n$ cells and there are $n$ possible values, the first two constraints ensure that every value 
occurs exactly once in each row and column.

The decision problem is whether there exists a board satisfying all these constraints. The program finds one solution 
if there is one. It does not check whether the solution is unique.

## SAT encoding

### Variables

For every cell $(r, c)$ and value $v\in V$, I use a propositional variable $x_{r, c, v}$ which is true if the cell $(r, c)$
contains the value $v$.

There are $n^3$ variables in both encodings. To give each variable a unique positive integer for DIMACS, I use the following mapping:

$$id(r, c, v) = (rn + c)n+ v$$

The IDs range from 1 to $n^3$. For example, on a $3\times 3$ board, $x_{0, 0, 1}$ has ID 1 and $x_{0, 1, 1}$ has ID 4.

### Pairwise encoding

For a list of propositional variables $y_1, \ldots, y_n$, I can express that exactly one is true using an at-least-one 
clause and a binary clause for each pair of variables:

$$
\text{At-least-one}(y_1, \ldots, y_n) = \bigvee_{i=1}^{n} y_i
$$

$$
\text{At-most-one}(y_1, \ldots, y_n) = \bigwedge_{1 \leq i < j \leq n} (\neg y_i \lor \neg y_j)
$$

$$
\text{Exactly-one}(y_1, \ldots, y_n) = \text{At-least-one}(y_1, \ldots, y_n)\wedge \text{At-most-one}(y_1, \ldots, y_n)
$$

I use exactly-one constraints in three places:

**Cells:** each cell contains exactly one value:

$$
\bigwedge_{r,c \in R}
\text{Exactly-one}(x_{r,c,1}, \ldots, x_{r,c,n})
$$

**Rows:** each value occurs exactly once in each row:

$$
\bigwedge_{r \in R, v \in V}
\text{Exactly-one}(x_{r,0,v}, \ldots, x_{r,n-1,v})
$$

**Columns:** each value occurs exactly once in each column:

$$
\bigwedge_{c \in R, v \in V}
\text{Exactly-one}(x_{0,c,v}, \ldots, x_{n-1,c,v})
$$

**Given values:** for each $(r,c,v) \in G$, I add the unit clause $(x_{r,c,v})$.

**Inequalities:** for each inequality, let $A_v = x_{r_1,c_1,v}$ and $B_v = x_{r_2,c_2,v}$ denote the variables of the two cells. I forbid every pair of values which violates the inequality.

For $A < B$, the formula is:

$$
\bigwedge_{\substack{a,b \in V \\ a \geq b}}
(\neg A_a \lor \neg B_b)
$$

For $A > B$, the formula is:

$$
\bigwedge_{\substack{a,b \in V \\ a \leq b}}
(\neg A_a \lor \neg B_b)
$$

The conjunction of all these constraints is the final CNF formula. Every solution of the puzzle gives a satisfying assignment by setting exactly the variables representing its cell values to true. Conversely, every satisfying assignment describes a board satisfying the puzzle rules.

### Optimized encoding

I then tried to reduce the number of clauses without adding any new propositional variables. There are two differences from the original encoding.

#### Removing redundant constraints

Instead of requiring exactly one value in every cell and exactly one occurrence of every value in every row and column, I only require:

$$
\begin{aligned}
&\bigwedge_{r,c \in R}
\text{At-least-one}(x_{r,c,1}, \ldots, x_{r,c,n}) \\
{}\land{}&
\bigwedge_{r \in R, v \in V}
\text{At-most-one}(x_{r,0,v}, \ldots, x_{r,n-1,v}) \\
{}\land{}&
\bigwedge_{c \in R, v \in V}
\text{At-most-one}(x_{0,c,v}, \ldots, x_{n-1,c,v})
\end{aligned}
$$

To see why this is enough, consider one row. Every cell must contain at least one value, so at least $n$ 
variables in that row must be true. Since every value can occur at most once in the row, at most $n$ variables can be true. 
Therefore, exactly $n$ variables are true, each cell contains exactly one value and each value occurs exactly once. The same
argument applies to columns.

The removed constraints therefore follow from the remaining ones

#### Inequalities

Instead of forbidding every invalid combination of values, I express which values are allowed in the second cell. For an 
inequality $A < B$ and a value $a \in V$:

$$
A_a \rightarrow \bigvee_{b=a+1}^{n} B_b
$$

After removing the implication, the complete inequality encoding is:

$$
\bigwedge_{a=1}^{n} \left(\neg A_a \lor \bigvee_{b=a+1}^n B_b\right)
$$

For $a=n$, the disjunction of possible greater values is empty (false), so the clause is simply $(\neg A_n)$. I handle $A > B$
by swapping the two cells.

For example, for $n=4$ and $A < B$, I get:

$$
\begin{aligned}
&(\neg A_1 \lor B_2 \lor B_3 \lor B_4) \\
{}\land{}&(\neg A_2 \lor B_3 \lor B_4) \\
{}\land{}&(\neg A_3 \lor B_4) \\
{}\land{}&(\neg A_4)
\end{aligned}
$$

Since the grid constraints already ensure that each cell has exactly one value, these clauses are satisfied precisely when the inequality
holds. The encoding of given values remains unchanged.

#### Comparison of formula sizes

Let $g$ be the number of given values and $m$ the number of inequality constraints in the input. The counts below are for the generated CNF

|                    |               Pairwise |              Optimized |
|--------------------|-----------------------:|-----------------------:|
| Variables          |                  $n^3$ |                  $n^3$ |
| Grid clauses       | $3n^2(1+\binom{n}{2})$ | $n^2+2n^2\binom{n}{2}$ |
| Given clauses      |                    $g$ |                    $g$ |
| Inequality clauses |    $m\frac{n(n+1)}{2}$ |                   $mn$ |

The grid encoding still has $\Theta(n^4)$ clauses, but the optimized version has fewer of them. The number of clauses per 
inequality decreases from quadratic to linear in $n$. Some of the new clauses are longer, so the number of literal occurrences per
inequality is still quadratic.

## User documentation

### Requirements

+ Python 3
+ [Glucose 4.2](https://github.com/audemard/glucose), version 4.2.1 used in my experiments.

The program only uses Python's standard library. No additional Python packages are needed
d
Glucose needs to be installed separately. I used the sequential `glucose-simp` executable. Make the executable available as `glucose`
on your `PATH`, or pass its path using `--solver`

For example, Glucose can be built from source using Git and CMake in a separate directory:

```bash
git clone --branch 4.2.1 --depth 1 https://github.com/audemard/glucose.git glucose-4.2.1
cd glucose-4.2.1
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

Run the following project commands from the root of this repository.

### Input format

Instances are plain text files with the following commands:

| Command                      | Meaning                                                                     |
|------------------------------|-----------------------------------------------------------------------------|
| `size N`                     | Size of the square grid (must be positive and declared first, exactly once) |
| `given row col value`        | Predefined value in a cell                                                  |
| `ineq row1 col1 < row2 col2` | First cell is smaller than the second                                       |
| `ineq row1 col1 > row2 col2` | First cell is greater than the second                                       |

Rows and columns are indexed from 0, while values are from 1 to $N$. Inequalities must be between horizontally or vertically
adjacent cells. A given cell cannot be declared twice. Empty lines and comments starting with `#` are ignored, including comments
at the end of a line.

An example is `instances/satisfiable.in`:

```text
size 3
given 0 0 1
given 1 1 3
ineq 0 0 < 0 1
ineq 0 2 > 1 2
ineq 0 1 < 1 1
```

### Running the solver

```bash
python3 main.py instances/satisfiable.in
```

One possible output is:

```text
SATISFIABLE
1 2 3
2 3 1
3 1 2
```

If there is no solution, the program prints `UNSATISFIABLE`. Invalid input or a solver error is reported as an error instead.

| Argument                        | Description                                                  |
|---------------------------------|--------------------------------------------------------------|
| `input`                         | Path to the instance file (required)                         |
| `--encoding pairwise/optimized` | Select the encoding; default is `pairwise`                   |
| `--solver PATH`                 | Path or name of the Glucose executable; default is `glucose` |
| `-o PATH`, `--output PATH`      | Save the DIMACS formula to a file                            |
| `--cnf-only`                    | Generate the formula without running Glucose                 |
| `--stats`                       | Print encoding and solver statistics after solving           |
| `-h`, `--help`                  | Display help                                                 |

Examples:

```bash
# Solve using the optimized encoding and print statistics
python3 main.py instances/satisfiable.in --encoding optimized --stats

# Generate and print DIMACS CNF without solving
python3 main.py instances/satisfiable.in --cnf-only

# Save the formula without solving
python3 main.py instances/satisfiable.in --cnf-only -o puzzle.cnf

# Save the formula and also solve the puzzle
python3 main.py instances/satisfiable.in -o puzzle.cnf

# Use a Glucose executable at a custom location
python3 main.py instances/satisfiable.in --solver /path/to/glucose-simp
```

The DIMACS output starts with `p cnf <variables> <clauses>`. Each clause is written as a list of signed integer variable IDs
ending with `0`. Negative IDs represent negated variables.

The program sends the CNF to Glucose through standard input with the `-model` option. It interprets exit codes 10 and 20 as SAT
and UNSAT, respectively. If the result is SAT, the positive literals in the model are decoded using the inverse of the variable mapping
and the board is checked against the original puzzle before it is printed.

With `--stats`, the program prints the encoding name, variable, literal and clause counts, elapsed solver time and the available final Glucose
statistics (CPU time, restarts, conflicts, decisions and propagations). The elapsed solver time includes starting Glucose and communicating
with it, but not generating the CNF. The main program has no solver timeout.

## Included instances

| File                            |    Size | Givens | Inequalities | Result |
|---------------------------------|--------:|-------:|-------------:|--------|
| `instances/satisfiable.in`      |   3 × 3 |      2 |            3 | SAT    |
| `instances/unsatisfiable.in`    |   2 × 2 |      2 |            0 | UNSAT  |
| `instances/satisfiable-hard.in` | 28 × 28 |     39 |          756 | SAT    |

The first instance is small enough to solve by hand. One solution is shown above.

The second instance contains two given values of 1 in the first row, so it cannot have a solution.

The last instance was generated during my experiments. With the pairwise encoding, the formula has 21 952 variables and
1 198 383 clauses. During the search, Glucose solved it in 46.836 seconds of CPU time. 

## Experiments

### Generating instances

To generate larger instances, I first create a complete valid board. I randomly permute the rows, columns
and values. These operations preserve the rule that each value occurs exactly once in each row and column.

I then randomly select cells to keep as given values and pairs of adjacent cells for which I add inequalities. The signs of the inequalities
are determined by the complete board. This guarantees that the generated instance is satisfiable, because the original board is always a solution.
It does not guarantee a unique solution.

The generator uses a random seed so that the same parameters reproduce the same instance. For example, the hard instance can be recreated with:

```bash
python3 -m experiments.generator 28 --givens 39 --inequalities 756 --seed 3 -o hard-reproduced.in
```

### Benchmarking

I ran the experiments locally on macOS using Glucose 4.2.1 and Python 3.15. The benchmark gradually increases the board size and 
tries different combinations of givens, inequalities and seeds.

The generator and benchmark are in `experiments/`. The benchmark saves the generated instances, Glucose logs for completed solver runs
and a CSV with the measurements in `experiments/results/`. These generated files are not included in the repository.

I measure CNF generation time (including DIMACS conversion), elapsed solver time and Glucose's CPU time separately. The current benchmark also
records the number of literal occurrences. I use a 60–second timeout for each solver invocation. A timeout does not mean that an instance is unsatisfiable
and it does not give the actual solving time. The benchmark normally stops when a validated solution reaches the target CPU time (10 seconds by default).
`--keep-going` disables this behavior.

### Initial experiment and search for a hard instance

In the first experiment, I tested sizes from 10 to 30 in steps of 2. For each size, I tested three seeds for each of the following
five configurations:

| Given cells | Adjacent pairs with inequalities |
|------------:|---------------------------------:|
|          0% |                              25% |
|         10% |                              50% |
|         25% |                              25% |
|         35% |                               5% |
|         50% |                              10% |


The percentages are converted to counts by rounding, using $n^2$ possible given cells and $2n(n-1)$ possible adjacent pairs.

All 165 instances were solved using the pairwise encoding. Some of the results are shown below (CPU time in seconds, 15 instances for each size)

| Size | Median | Maximum |
|-----:|-------:|--------:|
|   10 |  0.006 |   0.009 |
|   14 |  0.018 |   0.034 |
|   18 |  0.052 |   0.309 |
|   22 |  0.147 |   1.342 |
|   26 |  0.381 |   4.142 |
|   30 |  0.841 |   6.762 |

The configuration with 10% givens and 50% inequalities gave the longest CPU time of the first experiment, but it was still below 10 seconds.

I therefore tried configurations around it in a second experiment (`focused` profile), changing the two percentages to (10%, 50%), (5%, 50%), (10%, 60%), (15%, 50%) and (10%, 40%).
I tested five seeds per configuration, starting at size 26. After 33 completed runs, I found the hard instance at size 28 with 5% givens, 50% inequalities
and seed 3.

The following commands reproduce the search ranges needed for these experiments.

```bash
python3 -m experiments.benchmark --profile initial --encoding pairwise \
    --start-size 10 --max-size 30 --step 2 --seeds 3 --timeout 60 --keep-going

python3 -m experiments.benchmark --profile focused --encoding pairwise \
    --start-size 26 --max-size 28 --step 2 --seeds 5 --target 10 --timeout 60
```

### Comparison of the two encodings

I first tested the optimized encoding on 15 small generated instances of sizes 5 to 7, all of which were solved. I then compared the two encodings using
the initial profile, sizes 10 to 20 in steps of 2 and two seeds per configuration.

```bash
python3 -m experiments.benchmark --profile initial --encoding pairwise \
    --start-size 10 --max-size 20 --step 2 --seeds 2 --timeout 60 --keep-going

python3 -m experiments.benchmark --profile initial --encoding optimized \
    --start-size 10 --max-size 20 --step 2 --seeds 2 --timeout 60 --keep-going
```

The pairwise encoding solved all 60 instances. I interrupted the optimized benchmark at size 18 because some instances were taking
much longer than expected. There were 43 recorded results for the optimized encoding: 41 SAT and 2 timeouts. I only compare
the 43 instances for which both encodings have a recorded result, matching them by size, givens, inequalities and seed.

| Total across the 43 matching instances |  Pairwise | Optimized | Reduction |
|----------------------------------------|----------:|----------:|----------:|
| Clauses                                | 2,761,062 | 1,610,064 |     41.7% |
| Literal occurrences                    | 5,812,356 | 3,624,758 |     37.6% |
| Encoding time (s)                      |     1.959 |     0.844 |     56.9% |

The optimized encoding was faster to construct in all 43 cases. However, it was faster to solve (by CPU time) in only 21 of the 41 cases
solved by both encodings. Some examples of slower solving times are:

| Size | Givens | Inequalities | Seed | Pairwise CPU (s) | Optimized CPU (s) |
|-----:|-------:|-------------:|-----:|-----------------:|------------------:|
|   14 |     20 |          182 |    1 |         0.030433 |          2.893200 |
|   16 |     26 |          240 |    1 |         0.077025 |          6.262940 |
|   16 |     26 |          240 |    2 |         0.123488 |           Timeout |
|   18 |     32 |          306 |    1 |         0.328741 |           Timeout |

Both timed-out cases reached the 60-second elapsed solver time limit.

I also tried the timed-out instance of size 16, seed 2, again without a timeout, using the main program:

```bash
python3 -m experiments.generator 16 --givens 26 --inequalities 240 --seed 2 -o slow.in
python3 main.py slow.in --encoding optimized --stats
```

This time it returned a valid solution after 74.877 seconds of CPU time.
Compared to the earlier pairwise run, the CPU time was about 606 times higher, even though the number of clauses decreased from 
125 594 to 65 562.

### Conclusion

I expected the optimized encoding to be faster because it produces fewer clauses. However, the experiments showed that this is not always the case.

The optimized encoding was faster to generate and contained fewer clauses, but some instances took much longer to solve.

This might be because I removed some constraints that were redundant but could still help the SAT solver. For example, in the original
encoding, when a value is assigned to a cell, the solver can immediately rule out all other values in that cell. 
In the optimized encoding, this information has to be derived from other constraints.

I did not test the two optimizations separately, so I do not know which one had a greater effect on the solving time.

Based on these results, I decided to keep the pairwise encoding as the default and leave the optimized encoding as an alternative.

## Tests

Run the tests from the project root:

```bash
python3 -m unittest discover -s tests -v
```

The test suite includes tests for variable mapping, constraint encoding, instance parsing, DIMACS output, solution decoding and validation,
statistics extraction and Glucose integration. The integration tests require the executable to be available as `glucose` on `PATH`.

For the optimized encoding, I also compare both formulas on every possible truth assignment for several small $2\times 2$ instances (256 assignments per instance).
This helps check that the optimized encoding does not change the set of satisfying assignments in these cases.