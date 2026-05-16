# generates all the figures for the report
# all images are created by this script using matplotlib
# none of them are taken from the internet or any other source

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import csv
import os

# watermark text to show figures are self-made
WATERMARK = "Self-generated using Python & Matplotlib"


def add_watermark(fig):
    # adds a small note at bottom showing its our own figure
    fig.text(0.99, 0.01, WATERMARK, ha='right', va='bottom',
             fontsize=6, color='gray', alpha=0.6, style='italic')


# ---- helper to draw a chessboard ----

def draw_board(ax, n, queens=None, conflicts=None, title=""):
    # draw the chess board squares
    for r in range(n):
        for c in range(n):
            color = '#F0D9B5' if (r + c) % 2 == 0 else '#B58863'
            ax.add_patch(plt.Rectangle((c, n - 1 - r), 1, 1,
                         facecolor=color, edgecolor='#8B7355', linewidth=0.5))

    # draw red lines for conflicts
    if conflicts:
        for (r1, c1, r2, c2) in conflicts:
            ax.plot([c1 + 0.5, c2 + 0.5], [n - 1 - r1 + 0.5, n - 1 - r2 + 0.5],
                    color='red', linewidth=2.5, alpha=0.7, zorder=3)

    # put queen symbols on the board
    if queens is not None:
        for r, c in enumerate(queens):
            if c >= 0:
                ax.text(c + 0.5, n - 1 - r + 0.5, '\u265B', fontsize=18,
                        ha='center', va='center', color='#1a1a1a',
                        fontweight='bold', zorder=5)

    # row and column numbers
    for i in range(n):
        ax.text(i + 0.5, -0.3, str(i), ha='center', va='center', fontsize=6, color='#555')
        ax.text(-0.3, n - 1 - i + 0.5, str(i), ha='center', va='center', fontsize=6, color='#555')

    ax.set_xlim(-0.5, n + 0.5)
    ax.set_ylim(-0.5, n + 0.5)
    ax.set_aspect('equal')
    ax.set_title(title, fontsize=11, fontweight='bold', pad=8)
    ax.axis('off')


def find_diagonal_conflicts(queens):
    # find pairs of queens on the same diagonal
    conflicts = []
    n = len(queens)
    for i in range(n):
        for j in range(i + 1, n):
            if queens[i] < 0 or queens[j] < 0:
                continue
            if abs(i - j) == abs(queens[i] - queens[j]):
                conflicts.append((i, queens[i], j, queens[j]))
    return conflicts


def load_benchmark_data():
    # read the csv file with benchmark results
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'benchmark_results.csv')
    data = {}
    with open(csv_path) as f:
        for row in csv.DictReader(f):
            n = int(row['N'])
            alg = row['Algorithm']
            t = float(row['Time_sec'])
            mem = float(row['Memory_KB'])
            solved = row['Solved'] == 'True'
            data.setdefault(alg, {})[n] = {'time': t, 'memory': mem, 'solved': solved}
    return data


# ---- Figure 1: board examples ----

def generate_boards_figure():
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.5))
    fig.patch.set_facecolor('white')
    n = 10

    # empty board
    draw_board(axes[0], n, queens=None, title="(1) Empty 10x10 Board")

    # invalid - all on main diagonal
    invalid = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
    conflicts = find_diagonal_conflicts(invalid)
    draw_board(axes[1], n, queens=invalid, conflicts=conflicts[:12],
               title="(2) Invalid Placement\n(diagonal conflicts in red)")

    # valid solution
    valid = [0, 2, 5, 7, 9, 4, 8, 1, 3, 6]
    draw_board(axes[2], n, queens=valid, title="(3) Valid Solution\n(zero conflicts)")

    add_watermark(fig)
    plt.tight_layout(pad=1.5)
    plt.savefig('boards.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    print("Generated boards.png")


# ---- Figure 2: workflow diagram ----

def generate_workflow_figure():
    fig, ax = plt.subplots(1, 1, figsize=(14, 9))
    fig.patch.set_facecolor('white')
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 9)
    ax.set_aspect('equal')
    ax.axis('off')

    # colors for each algorithm
    colors = {
        'start': '#4A90D9', 'dfs': '#E74C3C', 'hc': '#F39C12',
        'sa': '#27AE60', 'ga': '#8E44AD', 'eval': '#2C3E50', 'result': '#1ABC9C'
    }

    def draw_box(x, y, w, h, text, color, fontsize=8, text_color='white'):
        rect = mpatches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.15",
                                        facecolor=color, edgecolor='#333', linewidth=1.2)
        ax.add_patch(rect)
        lines = text.split('\n')
        total_h = len(lines) * fontsize * 0.018
        for i, line in enumerate(lines):
            ly = y + h / 2 + total_h / 2 - (i + 0.5) * fontsize * 0.018
            ax.text(x + w / 2, ly, line, ha='center', va='center',
                    fontsize=fontsize, color=text_color, fontweight='bold')

    def arrow(x1, y1, x2, y2, color='#555'):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='->', color=color, lw=1.5))

    # input box
    draw_box(5.5, 7.8, 3, 0.8, 'N×N Chessboard\n(Input: N)', colors['start'], fontsize=9)
    arrow(7, 7.8, 7, 7.2)

    # algorithm selection
    draw_box(4.5, 6.5, 5, 0.7, 'Select Algorithm', '#7F8C8D', fontsize=9)
    arrow(5.5, 6.5, 2, 5.8)
    arrow(6.2, 6.5, 5, 5.8)
    arrow(7.8, 6.5, 9, 5.8)
    arrow(8.5, 6.5, 12, 5.8)

    # the 4 algorithm boxes
    bw, bh = 2.8, 3.2

    algo_info = [
        (0.6, 'Exhaustive DFS', colors['dfs'], [
            '1. Start with empty board', '2. Place queen in row 0',
            '3. For each col: check', '   column & diagonal sets',
            '4. If safe -> next row', '5. If stuck -> backtrack',
            '6. If all rows filled -> DONE', '',
            'Uses set-based O(1) checks', 'Row-by-row placement',
        ]),
        (3.7, 'Hill Climbing', colors['hc'], [
            '1. Random permutation', '2. Count diagonal conflicts',
            '3. Find conflicting queens', '4. Try swaps, pick best',
            '5. If improved -> accept', '6. If stuck -> restart',
            '7. If 0 conflicts -> DONE', '',
            'Conflict-focused swaps', 'Candidate sampling for big N',
        ]),
        (6.8, 'Simulated Annealing', colors['sa'], [
            '1. Random permutation', '2. Set temperature T=2N',
            '3. Random swap, compute', '   delta conflicts',
            '4. If better -> accept', '5. If worse -> accept with',
            '   P = exp(-delta/T)', '6. Cool: T = T * 0.99995',
            '7. If 0 conflicts -> DONE', 'O(1) incremental delta',
        ]),
        (9.9, 'Genetic Algorithm', colors['ga'], [
            '1. Create population', '2. Evaluate fitness',
            '3. Tournament selection', '4. Order crossover',
            '5. Mutation (swap-based)', '6. Local search improvement',
            '7. Keep best (elitism)', '8. If 0 conflicts -> DONE',
            'Array-based diagonals', 'Perturbation to escape stuck',
        ]),
    ]

    for x_pos, name, color, steps in algo_info:
        draw_box(x_pos, 2.5, bw, bh, '', color, fontsize=7)
        ax.text(x_pos + bw/2, 5.45, name, ha='center', va='center',
                fontsize=9, color='white', fontweight='bold')
        for i, s in enumerate(steps):
            ax.text(x_pos + 0.15, 5.1 - i * 0.26, s, fontsize=5.5, color='white', va='center')
        arrow(x_pos + bw/2, 2.5, x_pos + bw/2, 1.8)

    # evaluation and result boxes
    draw_box(3.5, 1.1, 7, 0.7, 'Benchmark: Time (s) / Memory (KB) / Solved?', colors['eval'], fontsize=9)
    arrow(7, 1.1, 7, 0.5)
    draw_box(4, 0.0, 6, 0.5, 'Results: CSV + Comparative Analysis', colors['result'], fontsize=9)

    add_watermark(fig)
    plt.savefig('workflow.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    print("Generated workflow.png")


# ---- Figure 3: runtime comparison bar chart ----

def generate_runtime_figure():
    data = load_benchmark_data()
    # only show sizes up to 100 for a cleaner chart
    all_sizes = sorted(set(n for d in data.values() for n in d))
    sizes = [s for s in all_sizes if s <= 100]

    alg_names = ['Exhaustive DFS', 'Greedy Hill Climbing', 'Simulated Annealing', 'Genetic Algorithm']
    alg_colors = ['#E74C3C', '#F39C12', '#27AE60', '#8E44AD']

    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor('white')

    x = np.arange(len(sizes))
    width = 0.2

    for i, (name, color) in enumerate(zip(alg_names, alg_colors)):
        times = [data.get(name, {}).get(s, {}).get('time', 3600) for s in sizes]
        offset = (i - 1.5) * width
        ax.bar(x + offset, times, width, label=name, color=color, edgecolor='#333', linewidth=0.5)

    ax.set_xlabel('N (Number of Queens)', fontsize=12)
    ax.set_ylabel('Time (seconds)', fontsize=12)
    ax.set_title('Runtime Comparison (N = 10 to 100)', fontsize=13, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(sizes)
    ax.set_yscale('log')
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)
    ax.set_axisbelow(True)

    add_watermark(fig)
    plt.tight_layout()
    plt.savefig('runtime_comparison.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    print("Generated runtime_comparison.png")


# ---- Figure 4: SA scalability ----

def generate_sa_scalability_figure():
    data = load_benchmark_data()
    sa_data = data.get('Simulated Annealing', {})

    sizes = []
    times = []
    for n in sorted(sa_data.keys()):
        if sa_data[n]['solved']:
            sizes.append(n)
            times.append(sa_data[n]['time'])

    fig, ax = plt.subplots(figsize=(7, 4.5))
    fig.patch.set_facecolor('white')

    ax.plot(sizes, times, 'o-', color='#27AE60', linewidth=2.5, markersize=8, label='Simulated Annealing')
    ax.fill_between(sizes, times, alpha=0.15, color='#27AE60')
    ax.axhline(y=3600, color='red', linestyle='--', alpha=0.5, label='3600s Timeout')

    for s, t in zip(sizes, times):
        ax.annotate(f'{t:.2f}s', (s, t), textcoords="offset points", xytext=(0, 12),
                    ha='center', fontsize=9, fontweight='bold', color='#1a6b3a')

    ax.set_xlabel('N (Number of Queens)', fontsize=12)
    ax.set_ylabel('Time (seconds)', fontsize=12)
    ax.set_title('Simulated Annealing: Scalability Across Board Sizes', fontsize=13, fontweight='bold')
    ax.legend(fontsize=10)
    ax.grid(alpha=0.3)
    ax.set_axisbelow(True)

    add_watermark(fig)
    plt.tight_layout()
    plt.savefig('sa_scalability.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    print("Generated sa_scalability.png")


# ---- Figure 5: memory comparison ----

def generate_memory_figure():
    data = load_benchmark_data()
    sizes = sorted(set(n for d in data.values() for n in d))

    alg_names = ['Exhaustive DFS', 'Greedy Hill Climbing', 'Simulated Annealing', 'Genetic Algorithm']
    alg_colors = ['#E74C3C', '#F39C12', '#27AE60', '#8E44AD']
    markers = ['s', 'D', 'o', '^']

    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor('white')

    for name, color, marker in zip(alg_names, alg_colors, markers):
        mem_vals = [data.get(name, {}).get(s, {}).get('memory', 0) for s in sizes]
        ax.plot(sizes, mem_vals, f'{marker}-', color=color, linewidth=2, markersize=6, label=name)

    ax.set_xlabel('N (Number of Queens)', fontsize=12)
    ax.set_ylabel('Peak Memory (KB)', fontsize=12)
    ax.set_title('Peak Memory Usage by Algorithm and Board Size', fontsize=13, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    ax.set_axisbelow(True)

    add_watermark(fig)
    plt.tight_layout()
    plt.savefig('memory_comparison.png', dpi=200, bbox_inches='tight', facecolor='white')
    plt.close()
    print("Generated memory_comparison.png")


if __name__ == '__main__':
    generate_boards_figure()
    generate_workflow_figure()
    generate_runtime_figure()
    generate_sa_scalability_figure()
    generate_memory_figure()
    print("\nAll figures generated successfully!")
    print("Note: All images are self-generated using Python and Matplotlib.")
    print("No external images or resources were used.")
