# helper functions for the n-queens solvers
# stuff like counting conflicts, printing the board, timing, etc

import time
import tracemalloc
import multiprocessing


def count_conflicts(queens):
    # counts how many pairs of queens are attacking each other diagonally
    # we dont need to check rows/cols because we use permutation representation
    n = len(queens)
    conflicts = 0
    for i in range(n):
        for j in range(i + 1, n):
            if abs(queens[i] - queens[j]) == abs(i - j):
                conflicts += 1
    return conflicts


def is_valid_solution(queens):
    # check if no queens are attacking each other
    n = len(queens)
    if len(set(queens)) != n:
        return False  # two queens in same column
    return count_conflicts(queens) == 0


def print_board(queens):
    # prints the board with Q for queens and . for empty
    n = len(queens)
    for row in range(n):
        line = ""
        for col in range(n):
            if queens[row] == col:
                line += " Q"
            else:
                line += " ."
        print(line)
    print()


def _solver_worker(solver_func, n, timeout, result_queue):
    # this runs in a separate process
    try:
        result = solver_func(n, timeout=timeout)
        result_queue.put(result)
    except Exception:
        result_queue.put(None)


def measure_performance(solver_func, n, timeout=60):
    # runs the solver and measures how long it takes and how much memory it uses
    # uses a child process so we can kill it if it takes too long
    tracemalloc.start()
    start_time = time.time()

    result_queue = multiprocessing.Queue()
    process = multiprocessing.Process(
        target=_solver_worker,
        args=(solver_func, n, timeout, result_queue),
        daemon=True,
    )
    process.start()
    process.join(timeout=timeout)

    solution = None
    timed_out = False
    if process.is_alive():
        # took too long, kill it
        timed_out = True
        process.terminate()
        process.join(timeout=3)
        if process.is_alive():
            process.kill()
            process.join(timeout=2)
    else:
        try:
            if not result_queue.empty():
                solution = result_queue.get_nowait()
        except Exception:
            solution = None

    elapsed = time.time() - start_time
    # cap the reported time at timeout so it never shows more than 3600
    if timed_out or elapsed > timeout:
        elapsed = float(timeout)
    _, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    # figure out if it actually worked
    if solution is not None:
        conflicts = count_conflicts(solution)
        solved = (conflicts == 0)
    else:
        conflicts = -1
        solved = False

    return {
        "solution": solution,
        "time_sec": elapsed,
        "memory_kb": peak_mem / 1024,
        "conflicts": conflicts,
        "solved": solved,
    }
