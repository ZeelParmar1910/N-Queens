# N-Queens Solver — Algorithm Comparison

This project implements and benchmarks four algorithms for solving the N-Queens problem on board sizes from N=10 to N=500.

**Author:** Zeel Dharmendrakumar Parmar  
**Institution:** Univ. of Europe for Applied Sciences, Potsdam  
**Department:** Department of Business — I Hub Minds (Machine Intelligence and Data Science)

---

## Project Structure

```
.
├── exhaustive_dfs.py          # Exhaustive DFS backtracking solver
├── greedy_hill_climbing.py    # Greedy hill climbing with random restarts
├── simulated_annealing.py     # Simulated annealing with O(1) delta computation
├── genetic_algorithm.py       # Memetic genetic algorithm (GA + local search)
├── utils.py                   # Shared utility functions
├── benchmark.py               # Runs all four solvers and saves results
├── benchmark_results.csv      # Output file with all benchmark results
└── report_helpers/
    ├── generate_figures.py    # Generates all 5 PNG figures for the report
    ├── create_figures_pdf.py  # Combines all figures into a single PDF
```

---

## Algorithm Files

### `exhaustive_dfs.py`
Solves N-Queens using depth-first search with backtracking. Places queens row by row and uses Python sets to check column and diagonal conflicts in O(1). Backtracks when no valid column exists for the current row.

### `greedy_hill_climbing.py`
Starts from a random permutation (one queen per row and column). Counts diagonal conflicts as the objective function and repeatedly swaps queens to reduce conflicts. If stuck in a local optimum (no swap helps), restarts from a new random permutation. For N > 100, samples 60 random swap candidates instead of checking all pairs.

### `simulated_annealing.py`
Also starts from a random permutation. At each step, randomly picks two queens and computes the change in diagonal conflicts using an O(1) incremental delta (only 4 diagonals need to be checked per swap). Accepts better moves always; accepts worse moves with probability e^(-delta/T). Temperature starts at 2N and cools by factor 0.99995 each step.

### `genetic_algorithm.py`
Memetic GA — maintains a population of permutations. Uses 3-way tournament selection, OX1 order crossover, and conflict-directed mutation. After crossover and mutation, each child receives a short local search pass before entering the next generation (this is the "memetic" part). Population size is min(50, max(10, N/5)) with 2 elites preserved each generation.

### `utils.py`
Shared helper functions used by all solvers:
- Conflict counting
- O(1) delta computation for diagonal conflicts
- Timeout handling (caps recorded time at 3600s if process is killed)
- Memory measurement using `tracemalloc`

---

## Running the Benchmark

```bash
python benchmark.py
```

Runs all four solvers on N = 10, 30, 50, 100, 200, 500 with a 1-hour timeout each. Results are saved to `benchmark_results.csv`.

**Requirements:** Python 3.12, no external libraries needed for the solvers.

---

## Report Helpers

### `generate_figures.py`
Generates all 5 PNG figures used in the LaTeX report. Each figure has a "Self-generated using Python & Matplotlib" watermark.

```bash
cd report_helpers
python generate_figures.py
```

Outputs:
- `boards.png` — empty board, conflict board, and valid goal state for 10-Queens
- `workflow.png` — flowchart showing the overall algorithm workflow
- `runtime_comparison.png` — log-scale bar chart comparing runtimes for N=10 to 100
- `sa_scalability.png` — SA runtime across all board sizes (N=10 to 500)
- `memory_comparison.png` — peak memory usage for all four algorithms

### `create_figures_pdf.py`
Combines all 5 PNG figures into a single PDF (`all_figures.pdf`) with captions under each figure. Useful as a standalone submission artifact.

```bash
cd report_helpers
pip install reportlab
python create_figures_pdf.py
```

Output: `all_figures.pdf`

---

## Requirements

```
Python 3.12+
matplotlib        # for generate_figures.py
reportlab         # for create_figures_pdf.py only
```

Install:
```bash
pip install matplotlib reportlab
```
