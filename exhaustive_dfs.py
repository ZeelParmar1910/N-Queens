# N-Queens using DFS (Backtracking approach)
# basically tries every possible placement row by row
# if it gets stuck it backtracks and tries the next option

import time
import sys
from utils import measure_performance, is_valid_solution, print_board


def solve_nqueens_dfs(n, timeout=60):
    # array to store which column each queen is in
    queens = [-1] * n
    cols_used = set()       # columns that already have a queen
    diag1_used = set()      # \ diagonals (row - col)
    diag2_used = set()      # / diagonals (row + col)
    start = time.time()

    def backtrack(row):
        # stop if taking too long
        if time.time() - start > timeout:
            return False

        # if we placed all queens we're done
        if row == n:
            return True

        # try each column in this row
        for col in range(n):
            if col in cols_used:
                continue
            d1 = row - col
            d2 = row + col
            if d1 in diag1_used or d2 in diag2_used:
                continue

            # place the queen here
            queens[row] = col
            cols_used.add(col)
            diag1_used.add(d1)
            diag2_used.add(d2)

            # try next row
            if backtrack(row + 1):
                return True

            # didnt work, remove queen and try next col
            queens[row] = -1
            cols_used.remove(col)
            diag1_used.remove(d1)
            diag2_used.remove(d2)

        return False

    if backtrack(0):
        return queens
    return None


def main():
    test_sizes = [10, 30, 50, 100, 200, 500]
    timeout = 3600

    print("N-Queens Solver - DFS Backtracking")
    print("-" * 40)

    for n in test_sizes:
        print(f"\nTrying N = {n}...")
        result = measure_performance(solve_nqueens_dfs, n, timeout=timeout)

        if result["solved"]:
            print(f"  Found a solution!")
            print(f"  Time: {result['time_sec']:.4f}s")
            print(f"  Memory: {result['memory_kb']:.2f} KB")
            print(f"  Conflicts: {result['conflicts']}")
            if n <= 10:
                print(f"  Queens: {result['solution']}")
                print_board(result['solution'])
        else:
            print(f"  Couldn't solve in {timeout}s")
            print(f"  Time: {result['time_sec']:.4f}s")
            print(f"  Memory: {result['memory_kb']:.2f} KB")

    print("\nDone!")


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
