# scripts/benchmark.py - runs every algorithm on 3 fixed boards and writes the numbers and chart
# the report uses into report/results/. Run it from the project root: python scripts/benchmark.py
import csv
import random
import sys
from functools import partial
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # draw to files only, no window
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from algorithms import ALGORITHMS
from algorithms.base import MAX_NODES, MAX_SECONDS, run_algorithm
from algorithms.local_search import simulated_annealing
from core.puzzle import Puzzle
from gui.theme import CATEGORY_COLORS

RESULTS_DIR = Path(__file__).resolve().parent.parent / "report" / "results"
SEED = 2026            # the same seed gives the same boards and the same Simulated Annealing walk
TIMING_RUNS = 3        # time = the best of this many runs (the other numbers never change)
HARD_3X3 = (8, 6, 7, 2, 5, 4, 3, 0, 1)  # the known 31-move board

# name, board size, shuffle moves (None = use the fixed board above)
CASES = [
    ("3x3 hard", 3, None),
    ("4x4", 4, 25),
    ("5x5", 5, 40),
]
SIZE_COLUMNS = ["3x3 hard", "4x4", "5x5"]


def make_start(size, moves):
    puzzle = Puzzle(size)
    if moves is None:
        return puzzle, HARD_3X3
    return puzzle, puzzle.shuffle(moves, random.Random(SEED))


def algorithm_for_run(info):
    """Simulated Annealing gets a fresh seeded random generator, so every run is identical."""
    if info.function is simulated_annealing:
        return partial(simulated_annealing, rng=random.Random(SEED))
    return info.function


def run_case(puzzle, start, info):
    """Run once; if it solved the puzzle, run twice more and keep the best time."""
    result = run_algorithm(algorithm_for_run(info), puzzle, start)
    if result.solved:
        for _ in range(TIMING_RUNS - 1):
            again = run_algorithm(algorithm_for_run(info), puzzle, start)
            result.time = min(result.time, again.time)
    return result


def outcome_word(result):
    """One short word for a table cell when the run did not solve the puzzle."""
    if result.solved:
        return "solved"
    if result.message.startswith(("Node limit", "Time limit")):
        return "limit"
    if result.message.startswith("Stuck"):
        return "stuck"
    return "no goal"


def path_cost(result):
    return len(result.path) - 1 if result.solved else None


def format_cost(result):
    """Path length with thousands separators, or '-' when the run did not solve the puzzle."""
    cost = path_cost(result)
    return f"{cost:,}" if cost is not None else "-"


def format_time(seconds):
    return f"{seconds:.4f}"


def markdown_table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    lines += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(lines) + "\n"


def write_table_3x3(results):
    rows = []
    for info in ALGORITHMS:
        result = results["3x3 hard"][info.name]
        rows.append([info.name, info.category, result.message, format_cost(result),
                     f"{result.expanded_nodes:,}", format_time(result.time)])
    header = ["Algorithm", "Category", "Result", "Path length", "Expanded nodes", "Time (s)"]
    (RESULTS_DIR / "table_3x3.md").write_text(markdown_table(header, rows), encoding="utf-8")


def write_table_sizes(results):
    rows = []
    for info in ALGORITHMS:
        cells = []
        for case in SIZE_COLUMNS:
            result = results[case][info.name]
            cells.append(format_cost(result) if result.solved else outcome_word(result))
        rows.append([info.name] + cells)
    (RESULTS_DIR / "table_sizes.md").write_text(
        markdown_table(["Algorithm"] + SIZE_COLUMNS, rows), encoding="utf-8")


def write_csv(results, starts):
    with open(RESULTS_DIR / "results.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["board", "start_state", "algorithm", "category", "outcome", "message",
                         "path_length", "expanded_nodes", "time_seconds"])
        for case, _, _ in CASES:
            for info in ALGORITHMS:
                result = results[case][info.name]
                cost = path_cost(result)
                writer.writerow([case, " ".join(map(str, starts[case])), info.name, info.category,
                                 outcome_word(result), result.message,
                                 cost if cost is not None else "", result.expanded_nodes,
                                 f"{result.time:.6f}"])


def write_nodes_chart(results):
    """Bar chart of expanded nodes on the hard 3x3 board. White background: it is printed."""
    infos = list(ALGORITHMS)
    nodes = [results["3x3 hard"][info.name].expanded_nodes for info in infos]
    colors = [CATEGORY_COLORS[info.category] for info in infos]
    figure, ax = plt.subplots(figsize=(7, 4), facecolor="white")
    bars = ax.bar([info.short for info in infos], nodes, color=colors)
    for bar, info in zip(bars, infos):
        if not results["3x3 hard"][info.name].solved:
            bar.set_facecolor("#9ca3af")
            bar.set_hatch("//")
            bar.set_edgecolor("black")
    for bar, value in zip(bars, nodes):
        ax.annotate(f"{value:,}", (bar.get_x() + bar.get_width() / 2, value),
                    ha="center", va="bottom", fontsize=8, xytext=(0, 2), textcoords="offset points")
    ax.set_yscale("log")
    ax.set_ylim(top=max(nodes) * 4)
    ax.set_ylabel("Expanded nodes (log scale)")
    ax.set_title("Expanded nodes on the hard 3x3 board (31 moves)")
    handles = [Patch(facecolor=color, label=category) for category, color in CATEGORY_COLORS.items()]
    if any(not results["3x3 hard"][info.name].solved for info in infos):
        handles.append(Patch(facecolor="#9ca3af", edgecolor="black", hatch="//", label="Not solved"))
    # Below the axes, so it never covers a bar or a number.
    ax.legend(handles=handles, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.1),
              ncol=len(handles), frameon=False)
    figure.tight_layout()
    figure.savefig(RESULTS_DIR / "nodes_3x3_hard.png", dpi=200)
    plt.close(figure)


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Limits: {MAX_NODES:,} nodes or {MAX_SECONDS} s. Seed: {SEED}.")
    results, starts = {}, {}
    for case, size, moves in CASES:
        puzzle, start = make_start(size, moves)
        starts[case] = start
        print(f"\n{case}: start = {start}")
        results[case] = {}
        for info in ALGORITHMS:
            result = run_case(puzzle, start, info)
            results[case][info.name] = result
            print(f"  {info.short:7} {outcome_word(result):8} cost={path_cost(result)} "
                  f"nodes={result.expanded_nodes:,} time={result.time:.3f}s")
    write_table_3x3(results)
    write_table_sizes(results)
    write_csv(results, starts)
    write_nodes_chart(results)
    print(f"\nWrote 4 files to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
