# Benchmark - runs all 4 solvers and compares them
# prints a table showing time and memory for each

import sys
import csv
import os

sys.setrecursionlimit(10000)

from utils import measure_performance
from exhaustive_dfs import solve_nqueens_dfs
from greedy_hill_climbing import solve_nqueens_hill_climbing
from simulated_annealing import solve_nqueens_simulated_annealing
from genetic_algorithm import solve_nqueens_genetic


def run_benchmarks():
    test_sizes = [10, 30, 50, 100, 200, 500]
    timeout = 3600

    solvers = [
        ("Exhaustive DFS", solve_nqueens_dfs),
        ("Greedy Hill Climbing", solve_nqueens_hill_climbing),
        ("Simulated Annealing", solve_nqueens_simulated_annealing),
        ("Genetic Algorithm", solve_nqueens_genetic),
    ]

    results = []

    print("N-Queens Benchmark")
    print(f"Testing sizes: {test_sizes}")
    print(f"Timeout: {timeout}s per run")
    print("-" * 80)

    for n in test_sizes:
        print(f"\n--- N = {n} ---")
        print(f"  {'Algorithm':<25} {'Solved':<8} {'Time (s)':<12} {'Memory (KB)':<12} {'Conflicts'}")
        print(f"  {'-'*25} {'-'*7} {'-'*11} {'-'*11} {'-'*9}")

        for name, solver in solvers:
            result = measure_performance(solver, n, timeout=timeout)
            solved_str = "YES" if result["solved"] else "NO"
            conflicts_str = str(result["conflicts"]) if result["conflicts"] >= 0 else "N/A"

            print(f"  {name:<25} {solved_str:<8} {result['time_sec']:<12.4f} {result['memory_kb']:<12.2f} {conflicts_str}")

            results.append({
                "N": n,
                "Algorithm": name,
                "Solved": result["solved"],
                "Time_sec": result["time_sec"],
                "Memory_KB": result["memory_kb"],
                "Conflicts": result["conflicts"],
            })

    # save to csv
    csv_path = os.path.join(os.path.dirname(__file__), "benchmark_results.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["N", "Algorithm", "Solved", "Time_sec", "Memory_KB", "Conflicts"])
        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to: {csv_path}")

    # summary table - time
    print(f"\n\n--- Time Summary (seconds) ---")
    print(f"  {'N':<8}", end="")
    for name, _ in solvers:
        print(f"{name:<22}", end="")
    print()

    for n in test_sizes:
        print(f"  {n:<8}", end="")
        for name, _ in solvers:
            matching = [r for r in results if r["N"] == n and r["Algorithm"] == name]
            if matching:
                r = matching[0]
                if r["Solved"]:
                    print(f"{r['Time_sec']:<22.4f}", end="")
                else:
                    print(f"{'TIMEOUT':<22}", end="")
            else:
                print(f"{'N/A':<22}", end="")
        print()

    # summary table - memory
    print(f"\n--- Memory Summary (KB) ---")
    print(f"  {'N':<8}", end="")
    for name, _ in solvers:
        print(f"{name:<22}", end="")
    print()

    for n in test_sizes:
        print(f"  {n:<8}", end="")
        for name, _ in solvers:
            matching = [r for r in results if r["N"] == n and r["Algorithm"] == name]
            if matching:
                print(f"{matching[0]['Memory_KB']:<22.2f}", end="")
            else:
                print(f"{'N/A':<22}", end="")
        print()

    print("\nBenchmark done!")


if __name__ == "__main__":
    run_benchmarks()
