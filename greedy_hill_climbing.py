# N-Queens using Greedy Hill Climbing
# starts with a random board and keeps swapping queens
# to reduce conflicts. if it gets stuck, just restart fresh

import random
import time
from utils import measure_performance, count_conflicts, print_board


def count_diag_conflicts(queens, n):
    # count how many queens are attacking each other diagonally
    diag1 = {}
    diag2 = {}
    conflicts = 0
    for i in range(n):
        d1 = i - queens[i]
        d2 = i + queens[i]
        diag1[d1] = diag1.get(d1, 0) + 1
        diag2[d2] = diag2.get(d2, 0) + 1

    for v in diag1.values():
        conflicts += v * (v - 1) // 2
    for v in diag2.values():
        conflicts += v * (v - 1) // 2
    return conflicts


def get_conflicting(queens, n):
    # find which queens are in conflict
    diag1 = {}
    diag2 = {}

    for i in range(n):
        d1 = i - queens[i]
        d2 = i + queens[i]
        diag1.setdefault(d1, []).append(i)
        diag2.setdefault(d2, []).append(i)

    bad_queens = set()
    for indices in diag1.values():
        if len(indices) > 1:
            bad_queens.update(indices)
    for indices in diag2.values():
        if len(indices) > 1:
            bad_queens.update(indices)

    return list(bad_queens)


def solve_nqueens_hill_climbing(n, timeout=60):
    start = time.time()

    while time.time() - start < timeout:
        # start with random arrangement (no row/col conflicts)
        queens = list(range(n))
        random.shuffle(queens)
        curr_conflicts = count_diag_conflicts(queens, n)

        if curr_conflicts == 0:
            return queens

        # keep trying to improve
        while time.time() - start < timeout:
            conflicting = get_conflicting(queens, n)

            if not conflicting:
                return queens  # solved!

            best_swap = None
            best_delta = 0

            # try swapping conflicting queens with others
            for i in conflicting:
                # for big boards just sample some candidates
                if n > 100:
                    candidates = random.sample(range(n), min(60, n))
                else:
                    candidates = range(n)

                for j in candidates:
                    if i == j:
                        continue

                    # swap and check if its better
                    queens[i], queens[j] = queens[j], queens[i]
                    new_conflicts = count_diag_conflicts(queens, n)
                    delta = new_conflicts - curr_conflicts
                    queens[i], queens[j] = queens[j], queens[i]

                    if delta < best_delta:
                        best_delta = delta
                        best_swap = (i, j)

            if best_swap is None:
                break  # stuck, restart

            # do the best swap we found
            i, j = best_swap
            queens[i], queens[j] = queens[j], queens[i]
            curr_conflicts += best_delta

            if curr_conflicts == 0:
                return queens

    return None


def main():
    test_sizes = [10, 30, 50, 100, 200, 500]
    timeout = 3600

    print("N-Queens Solver - Hill Climbing")
    print("-" * 40)

    for n in test_sizes:
        print(f"\nTrying N = {n}...")
        result = measure_performance(solve_nqueens_hill_climbing, n, timeout=timeout)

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
    main()
