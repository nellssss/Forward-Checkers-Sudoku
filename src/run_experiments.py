import argparse
import csv
import os
import statistics
from functools import partial

from src import backtracking, csp_solver
from src.board import is_valid_solution
from src.loader import load_puzzles

# The solvers being compared. Each one has the shared signature
# solve(grid, max_nodes, max_seconds) -> (solution, stats).
SOLVERS = {
    "baseline": backtracking.solve,
    "mrv": partial(csp_solver.solve, use_mrv=True, use_fc=False),
    "fc": partial(csp_solver.solve, use_mrv=False, use_fc=True),
    "mrv+fc": partial(csp_solver.solve, use_mrv=True, use_fc=True),
}

DIFFICULTY_ORDER = ["easy", "medium", "hard"]

# Chart colours for each solver, fixed so a solver keeps its colour everywhere.
COLOURS = {"baseline": "#257de0", "mrv": "#f47230", "fc": "#00b894", "mrv+fc": "#f2a600"}


def run_all(puzzles, max_nodes, max_seconds):
    """Run each solver on each puzzle. Returns a list of result dicts."""
    rows = []
    for puzzle in puzzles:
        for name, solve in SOLVERS.items():
            solution, stats = solve(puzzle["grid"], max_nodes=max_nodes,
                                    max_seconds=max_seconds)
            # Correct = solved, follows the rules, and matches the stored answer.
            correct = (stats["solved"]
                       and is_valid_solution(solution)
                       and solution == puzzle["solution"])
            rows.append({
                "puzzle_id": puzzle["id"],
                "difficulty": puzzle["difficulty"],
                "solver": name,
                "nodes": stats["nodes"],
                "time_s": stats["time_s"],
                "solved": stats["solved"],
                "correct": correct,
            })
            status = "ok" if correct else ("WRONG" if stats["solved"] else "hit cap")
            print(f"{puzzle['id']:>8} {puzzle['difficulty']:<7} {name:<9}"
                  f"{stats['nodes']:>10} nodes {stats['time_s']:>9.4f}s  {status}")
    return rows


def summarise(rows):
    # Group runs by (difficulty, solver) and compute the summary numbers.

    summary = []
    for difficulty in DIFFICULTY_ORDER:
        for solver in SOLVERS:
            group = [r for r in rows if r["difficulty"] == difficulty and r["solver"] == solver]
            if not group:
                continue
            summary.append({
                "difficulty": difficulty,
                "solver": solver,
                "puzzles": len(group),
                "median_nodes": statistics.median(r["nodes"] for r in group),
                "median_time_s": round(statistics.median(r["time_s"] for r in group), 6),
                "pct_solved": round(100 * sum(r["correct"] for r in group) / len(group), 1),
            })
    return summary


def write_csv(path, rows):
    # Save a list of dicts as a CSV file, using the dict keys as the header row.
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

def draw_chart(summary, path, max_nodes):
    # Grouped bar chart: one group per difficulty, one bar per solver, log y-axis.

    
    import matplotlib
    matplotlib.use("Agg")  # draw to a file, no window needed
    import matplotlib.pyplot as plt

    difficulties = [d for d in DIFFICULTY_ORDER if any(s["difficulty"] == d for s in summary)]
    solvers = list(SOLVERS)
    width = 0.8 / len(solvers)  # the 4 bars in a group share 80% of the space

    fig, ax = plt.subplots(figsize=(7, 4), dpi=150)
    for i, solver in enumerate(solvers):
        heights = []
        for difficulty in difficulties:
            for s in summary:
                if s["difficulty"] == difficulty and s["solver"] == solver:
                    heights.append(max(s["median_nodes"], 1))  # a log scale can't show 0
        # Shift each solver's bar sideways so the 4 bars sit next to each other.
        offset = (i - (len(solvers) - 1) / 2) * width
        positions = [d + offset for d in range(len(difficulties))]
        ax.bar(positions, heights, width * 0.92, label=solver, color=COLOURS[solver])

    ax.axhline(max_nodes, color="#555555", linestyle="--", linewidth=1)
    ax.text(len(difficulties) - 0.5, max_nodes * 1.15, f"node cap ({max_nodes:,})",
            ha="right", va="bottom", fontsize=8, color="#555555")

    ax.set_yscale("log")
    ax.set_ylim(top=max_nodes * 4)
    ax.set_xticks(range(len(difficulties)))
    ax.set_xticklabels([d.capitalize() for d in difficulties])
    ax.set_ylabel("Median nodes expanded (log scale)")
    ax.set_title("Nodes expanded by difficulty and solver", loc="left", pad=28)
    ax.grid(axis="y", color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.legend(frameon=False, ncol=len(solvers), loc="lower left",
              bbox_to_anchor=(0, 1.0), fontsize=8)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Compare the Sudoku solvers.")
    parser.add_argument("--puzzles", default="data/puzzles.csv")
    parser.add_argument("--out", default="results")
    parser.add_argument("--max-nodes", type=int, default=1_000_000)
    parser.add_argument("--max-seconds", type=float, default=60)
    args = parser.parse_args()

    puzzles = load_puzzles(args.puzzles)
    print(f"Running {len(SOLVERS)} solvers on {len(puzzles)} puzzles "
          f"(cap: {args.max_nodes:,} nodes or {args.max_seconds}s)\n")
    rows = run_all(puzzles, args.max_nodes, args.max_seconds)
    summary = summarise(rows)

    os.makedirs(args.out, exist_ok=True)
    write_csv(os.path.join(args.out, "results.csv"), rows)
    write_csv(os.path.join(args.out, "summary.csv"), summary)
    draw_chart(summary, os.path.join(args.out, "nodes_chart.png"), args.max_nodes)

    print("\nSummary:")
    for s in summary:
        print(f"  {s['difficulty']:<7} {s['solver']:<9} median {s['median_nodes']:>10} nodes, "
              f"{s['median_time_s']:.4f}s, {s['pct_solved']}% solved")
    print(f"\nSaved results.csv, summary.csv and nodes_chart.png to {args.out}/")


if __name__ == "__main__":
    main()