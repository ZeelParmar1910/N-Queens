# N-Queens using Genetic Algorithm
# starts with random boards and evolves them over generations
# picks the best ones, combines them, mutates, and does local search
# kinda like natural selection but for chess boards lol

import random
import time
from utils import measure_performance, count_conflicts, print_board


def count_diag_conflicts(queens, n):
    # count diagonal attacks using diagonal frequency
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


def get_conflicting(queens, n):
    # find queens that are attacking something
    diag1 = {}
    diag2 = {}
    for i in range(n):
        d1 = i - queens[i]
        d2 = i + queens[i]
        diag1.setdefault(d1, []).append(i)
        diag2.setdefault(d2, []).append(i)
    bad = set()
    for indices in diag1.values():
        if len(indices) > 1:
            bad.update(indices)
    for indices in diag2.values():
        if len(indices) > 1:
            bad.update(indices)
    return list(bad)


def calc_fitness(queens, n):
    # higher = better (less conflicts)
    max_pairs = n * (n - 1) // 2
    return max_pairs - count_diag_conflicts(queens, n)


def pick_parent(population, fitnesses, tourn_size=5):
    # tournament selection - pick random few and keep the best
    indices = random.sample(range(len(population)), min(tourn_size, len(population)))
    best = max(indices, key=lambda i: fitnesses[i])
    return population[best]


def crossover(p1, p2, n):
    # order crossover - keeps things valid (no duplicate columns)
    child = [-1] * n
    start = random.randint(0, n - 1)
    end = random.randint(start + 1, n)

    # copy a chunk from parent1
    child[start:end] = p1[start:end]
    used = set(child[start:end])

    # fill the rest from parent2
    remaining = [v for v in p2 if v not in used]
    idx = 0
    for i in range(n):
        if child[i] == -1:
            child[i] = remaining[idx]
            idx += 1

    return child


def mutate(chrom, n):
    # random swap mutation
    i, j = random.sample(range(n), 2)
    chrom[i], chrom[j] = chrom[j], chrom[i]

    # sometimes also swap a conflicting queen
    if random.random() < 0.5:
        bad = get_conflicting(chrom, n)
        if bad:
            ci = random.choice(bad)
            cj = random.randint(0, n - 1)
            while cj == ci:
                cj = random.randint(0, n - 1)
            chrom[ci], chrom[cj] = chrom[cj], chrom[ci]

    return chrom


def local_improve(queens, n, max_steps):
    # try random swaps and keep improvements (greedy local search)
    # uses arrays for fast diagonal tracking
    d1 = [0] * (2 * n - 1)
    d2 = [0] * (2 * n - 1)
    offset = n - 1

    for i in range(n):
        d1[i - queens[i] + offset] += 1
        d2[i + queens[i]] += 1

    curr_conflicts = 0
    for v in d1:
        curr_conflicts += v * (v - 1) // 2
    for v in d2:
        curr_conflicts += v * (v - 1) // 2

    if curr_conflicts == 0:
        return queens, 0

    _randint = random.randint
    stale = 0
    max_stale = n * 3
    perturb_count = 0
    max_perturbs = 5

    for _ in range(max_steps):
        i = _randint(0, n - 1)
        j = _randint(0, n - 2)
        if j >= i:
            j += 1

        qi = queens[i]
        qj = queens[j]

        # old diagonal positions
        od1i = i - qi + offset
        od2i = i + qi
        od1j = j - qj + offset
        od2j = j + qj

        # new diagonal positions after swap
        nd1i = i - qj + offset
        nd2i = i + qj
        nd1j = j - qi + offset
        nd2j = j + qi

        # calculate change in conflicts
        delta = 0

        c = d1[od1i]; d1[od1i] = c - 1; delta += (c - 1) * (c - 2) // 2 - c * (c - 1) // 2
        c = d2[od2i]; d2[od2i] = c - 1; delta += (c - 1) * (c - 2) // 2 - c * (c - 1) // 2
        c = d1[od1j]; d1[od1j] = c - 1; delta += (c - 1) * (c - 2) // 2 - c * (c - 1) // 2
        c = d2[od2j]; d2[od2j] = c - 1; delta += (c - 1) * (c - 2) // 2 - c * (c - 1) // 2

        c = d1[nd1i]; d1[nd1i] = c + 1; delta += (c + 1) * c // 2 - c * (c - 1) // 2
        c = d2[nd2i]; d2[nd2i] = c + 1; delta += (c + 1) * c // 2 - c * (c - 1) // 2
        c = d1[nd1j]; d1[nd1j] = c + 1; delta += (c + 1) * c // 2 - c * (c - 1) // 2
        c = d2[nd2j]; d2[nd2j] = c + 1; delta += (c + 1) * c // 2 - c * (c - 1) // 2

        if delta < 0:
            # good swap, keep it
            queens[i] = qj
            queens[j] = qi
            curr_conflicts += delta
            stale = 0
            if curr_conflicts == 0:
                return queens, 0
        else:
            # bad swap, undo diagonal changes
            d1[od1i] += 1; d2[od2i] += 1
            d1[od1j] += 1; d2[od2j] += 1
            d1[nd1i] -= 1; d2[nd2i] -= 1
            d1[nd1j] -= 1; d2[nd2j] -= 1
            stale += 1
            if stale >= max_stale:
                # stuck, shake things up with random swaps
                perturb_count += 1
                if perturb_count > max_perturbs:
                    break

                num_shakes = min(3 + curr_conflicts, n // 4)
                for _ in range(num_shakes):
                    pi = _randint(0, n - 1)
                    pj = _randint(0, n - 2)
                    if pj >= pi:
                        pj += 1
                    pqi = queens[pi]
                    pqj = queens[pj]
                    d1[pi - pqi + offset] -= 1; d2[pi + pqi] -= 1
                    d1[pj - pqj + offset] -= 1; d2[pj + pqj] -= 1
                    queens[pi] = pqj; queens[pj] = pqi
                    d1[pi - pqj + offset] += 1; d2[pi + pqj] += 1
                    d1[pj - pqi + offset] += 1; d2[pj + pqi] += 1

                # recount conflicts
                curr_conflicts = 0
                for v in d1:
                    curr_conflicts += v * (v - 1) // 2
                for v in d2:
                    curr_conflicts += v * (v - 1) // 2
                stale = 0

    return queens, curr_conflicts


def solve_nqueens_genetic(n, timeout=60):
    start = time.time()

    # GA settings
    pop_size = min(50, max(10, n // 5))
    mut_rate = 0.9
    tourn_size = 3
    elite_count = 2
    max_pairs = n * (n - 1) // 2
    ls_steps = n * n * 5  # local search steps

    # make initial random population
    population = []
    for _ in range(pop_size):
        ind = list(range(n))
        random.shuffle(ind)
        population.append(ind)

    # run local search on initial population
    for i in range(len(population)):
        population[i], c = local_improve(population[i], n, ls_steps)
        if c == 0:
            return population[i]

    for gen in range(1000000):
        if time.time() - start > timeout:
            return None

        # get fitness of everyone
        fitnesses = [calc_fitness(ind, n) for ind in population]

        # check if anyone is perfect
        best_idx = max(range(pop_size), key=lambda i: fitnesses[i])
        if fitnesses[best_idx] == max_pairs:
            return population[best_idx]

        # build next generation
        new_pop = []

        # keep the best few (elitism)
        sorted_idx = sorted(range(pop_size), key=lambda i: fitnesses[i], reverse=True)
        for i in range(elite_count):
            new_pop.append(population[sorted_idx[i]][:])

        # make babies to fill the rest
        while len(new_pop) < pop_size:
            if time.time() - start > timeout:
                return None

            # pick parents
            p1 = pick_parent(population, fitnesses, tourn_size)
            p2 = pick_parent(population, fitnesses, tourn_size)

            # combine them
            child = crossover(p1, p2, n)

            # mutate
            if random.random() < mut_rate:
                child = mutate(child, n)

            # local search to polish the child
            child, c = local_improve(child, n, ls_steps)
            if c == 0:
                return child

            new_pop.append(child)

        population = new_pop

    return None


def main():
    test_sizes = [10, 30, 50, 100, 200, 500]
    timeout = 3600

    print("N-Queens Solver - Genetic Algorithm")
    print("-" * 40)

    for n in test_sizes:
        print(f"\nTrying N = {n}...")
        result = measure_performance(solve_nqueens_genetic, n, timeout=timeout)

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
