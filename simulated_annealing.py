# N-Queens using Simulated Annealing
# similar to hill climbing but sometimes accepts worse moves
# this helps it escape local minima
# temperature controls how likely it is to accept bad moves

import random
import math
import time
from utils import measure_performance, count_conflicts, print_board


def count_diag_conflicts(queens, n):
    # count diagonal conflicts using frequency counting
    diag1 = {}
    diag2 = {}
    for i in range(n):
        d1 = i - queens[i]
        d2 = i + queens[i]
        diag1[d1] = diag1.get(d1, 0) + 1
        diag2[d2] = diag2.get(d2, 0) + 1

    conflicts = 0
    for v in diag1.values():
        conflicts += v * (v - 1) // 2
    for v in diag2.values():
        conflicts += v * (v - 1) // 2
    return conflicts


def calc_swap_delta(queens, n, i, j, diag1_count, diag2_count):
    # figure out how much conflicts change if we swap queens[i] and queens[j]
    # without recalculating everything from scratch (way faster)
    old_d1_i = i - queens[i]
    old_d2_i = i + queens[i]
    old_d1_j = j - queens[j]
    old_d2_j = j + queens[j]

    new_d1_i = i - queens[j]
    new_d2_i = i + queens[j]
    new_d1_j = j - queens[i]
    new_d2_j = j + queens[i]

    delta = 0

    def remove(dct, key):
        old_c = dct.get(key, 0)
        new_c = old_c - 1
        dct[key] = new_c
        return (new_c * (new_c - 1) - old_c * (old_c - 1)) // 2

    def add(dct, key):
        old_c = dct.get(key, 0)
        new_c = old_c + 1
        dct[key] = new_c
        return (new_c * (new_c - 1) - old_c * (old_c - 1)) // 2

    # remove old positions
    delta += remove(diag1_count, old_d1_i)
    delta += remove(diag2_count, old_d2_i)
    delta += remove(diag1_count, old_d1_j)
    delta += remove(diag2_count, old_d2_j)

    # add new positions
    delta += add(diag1_count, new_d1_i)
    delta += add(diag2_count, new_d2_i)
    delta += add(diag1_count, new_d1_j)
    delta += add(diag2_count, new_d2_j)

    # undo the changes (we just wanted to know the delta)
    diag1_count[old_d1_i] = diag1_count.get(old_d1_i, 0) + 1
    diag2_count[old_d2_i] = diag2_count.get(old_d2_i, 0) + 1
    diag1_count[old_d1_j] = diag1_count.get(old_d1_j, 0) + 1
    diag2_count[old_d2_j] = diag2_count.get(old_d2_j, 0) + 1

    diag1_count[new_d1_i] = diag1_count.get(new_d1_i, 0) - 1
    diag2_count[new_d2_i] = diag2_count.get(new_d2_i, 0) - 1
    diag1_count[new_d1_j] = diag1_count.get(new_d1_j, 0) - 1
    diag2_count[new_d2_j] = diag2_count.get(new_d2_j, 0) - 1

    return delta


def do_swap(queens, i, j, diag1_count, diag2_count):
    # actually swap two queens and update the diagonal counts
    old_d1_i = i - queens[i]
    old_d2_i = i + queens[i]
    old_d1_j = j - queens[j]
    old_d2_j = j + queens[j]

    diag1_count[old_d1_i] -= 1
    diag2_count[old_d2_i] -= 1
    diag1_count[old_d1_j] -= 1
    diag2_count[old_d2_j] -= 1

    queens[i], queens[j] = queens[j], queens[i]

    new_d1_i = i - queens[i]
    new_d2_i = i + queens[i]
    new_d1_j = j - queens[j]
    new_d2_j = j + queens[j]

    diag1_count[new_d1_i] = diag1_count.get(new_d1_i, 0) + 1
    diag2_count[new_d2_i] = diag2_count.get(new_d2_i, 0) + 1
    diag1_count[new_d1_j] = diag1_count.get(new_d1_j, 0) + 1
    diag2_count[new_d2_j] = diag2_count.get(new_d2_j, 0) + 1


def solve_nqueens_simulated_annealing(n, timeout=60):
    start = time.time()

    # annealing parameters
    init_temp = n * 2.0
    cooling = 0.99995
    min_temp = 0.001
    max_iters = n * n * 500

    while time.time() - start < timeout:
        # random starting board
        queens = list(range(n))
        random.shuffle(queens)

        # build diagonal count maps
        diag1_count = {}
        diag2_count = {}
        for i in range(n):
            d1 = i - queens[i]
            d2 = i + queens[i]
            diag1_count[d1] = diag1_count.get(d1, 0) + 1
            diag2_count[d2] = diag2_count.get(d2, 0) + 1

        curr_conflicts = count_diag_conflicts(queens, n)
        if curr_conflicts == 0:
            return queens

        temp = init_temp

        for iteration in range(max_iters):
            if time.time() - start > timeout:
                return None

            if temp < min_temp:
                break  # too cold, restart

            # pick two random queens to swap
            i = random.randint(0, n - 1)
            j = random.randint(0, n - 1)
            while j == i:
                j = random.randint(0, n - 1)

            # see how much the swap changes conflicts
            delta = calc_swap_delta(queens, n, i, j, diag1_count, diag2_count)

            # decide whether to accept the swap
            if delta <= 0:
                # its better or same, always take it
                do_swap(queens, i, j, diag1_count, diag2_count)
                curr_conflicts += delta
            else:
                # its worse but maybe accept anyway (SA trick)
                prob = math.exp(-delta / temp)
                if random.random() < prob:
                    do_swap(queens, i, j, diag1_count, diag2_count)
                    curr_conflicts += delta

            if curr_conflicts == 0:
                return queens

            # cool down
            temp *= cooling

    return None


def main():
    test_sizes = [10, 30, 50, 100, 200, 500]
    timeout = 3600

    print("N-Queens Solver - Simulated Annealing")
    print("-" * 40)

    for n in test_sizes:
        print(f"\nTrying N = {n}...")
        result = measure_performance(solve_nqueens_simulated_annealing, n, timeout=timeout)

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
