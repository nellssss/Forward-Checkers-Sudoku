"""Command-line demo: solve one puzzle and compare nodes and time."""

import argparse

from src.board import show, is_valid_solution
from src.loader import load_puzzles
from src.backtracking import solve as baseline_solve


#Load Member 2's solver only when it is asked for
def get_csp_solve():
    try:
        from src.csp_solver import solve
    except ImportError:
        raise SystemExit("csp_solver.py is not ready yet. Use --solver baseline.")
    return solve

#Runs a solver on a puzzle
def run_solver(name, solve_fn, puzzle, args):
    solution, stats = solve_fn(puzzle["grid"], args.max_nodes, args.max_seconds)
    correct = (solution is not None
               and is_valid_solution(solution)
               and solution == puzzle["solution"])
    return {"name": name, "solution": solution, "stats": stats, "correct": correct}


def main():
    #Layout of solvers in the CMD
    parser = argparse.ArgumentParser(description="Sudoku CSP demo")
    parser.add_argument("--id", type=int, required=True, help="puzzle id")
    parser.add_argument("--solver", choices=["baseline", "csp", "both"],
                        default="both")
    parser.add_argument("--file", default="data/puzzles.csv")
    parser.add_argument("--max-nodes", type=int, default=1_000_000)
    parser.add_argument("--max-seconds", type=float, default=60)
    args = parser.parse_args()

    puzzles = load_puzzles(args.file) #Reads puzzlesand check the id provided is in file
    puzzle = next((p for p in puzzles if p["id"] == args.id), None)
    if puzzle is None:
        ids = [p["id"] for p in puzzles]
        raise SystemExit(f"No puzzle with id {args.id}. Ids run from {min(ids)} to {max(ids)}.")

    print(f"Puzzle {puzzle['id']} ({puzzle['difficulty']})")
    show(puzzle["grid"])

    results = []
    if args.solver in ("baseline", "both"):
        results.append(run_solver("baseline", baseline_solve, puzzle, args))
    if args.solver in ("csp", "both"):
        results.append(run_solver("csp", get_csp_solve(), puzzle, args))

    for r in results:
        print()
        if r["solution"] is not None:
            print(f"Solution from {r['name']}:")
            show(r["solution"])
        else:
            print(f"{r['name']}: not solved within limit") #puzzle not solved in cap provided

    print()
    print(f"{'Solver':<10} {'Nodes':>10} {'Time (s)':>10}  Result")
    for r in results:
        s = r["stats"]
        if not s["solved"]:
            result = "not solved within limit"
        elif r["correct"]:
            result = "solved, CORRECT"
        else:
            result = "solved, WRONG"
        print(f"{r['name']:<10} {s['nodes']:>10} {s['time_s']:>10.4f}  {result}")


if __name__ == "__main__":
    main()