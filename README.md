# Forward Checkers Sudoku (COMP3220)

## What it does
This project solves Sudoku puzzles by treating each one as a constraint satisfaction problem (CSP), then measures how much two course techniques speed up the search.

Variables: the empty cells. 

Domains: the digits 1–9 each cell could still hold. 

Constraints: no digit repeats in a row, column or 3×3 box.

Baseline: plain backtracking. It fills the first empty cell, tries 1–9 in order, and backs up when it reaches a dead end.

Our solver: backtracking with two switches that can be turned on and off:

MRV (minimum remaining values): fill the cell with the fewest legal digits first.

Forward checking: after placing a digit, remove it from every peer's domain, and back up at once if a peer has no options left.

The experiment runs four versions (baseline, MRV only, forward checking only, and both together) on 30 puzzles and compares nodes expanded, run time and how many puzzles each solves. One node is one digit placed in one cell, counted the same way in every solver.

## Setup
1. Clone the repository and go into it:
        git clone https://github.com/nellssss/Forward-Checkers-Sudoku.git
        cd Forward-Checkers-Sudoku
2. Create a virtual environment: python -m venv .venv
3. Activate it: on Windows .venv\Scripts\activate, on macOS or Linux source .venv/bin/activate
4. Install the packages: pip install -r requirements.txt
5. Run any command under "How to run" below.

## How to run
Run every command from the project folder, with the virtual environment active.

Solve one puzzle and compare the solvers:
        python -m src.cli --id 7 --solver both

        --id picks a puzzle from 0 to 29.
        --solver is baseline, csp or both.
        --max-nodes and --max-seconds change the caps (defaults: 1,000,000 nodes and 60 seconds).

See all four versions on one very hard puzzle:
        python -m src.csp_solver     

Run the full experiment (about 2–4 minutes; writes to results/):
        python -m src.run_experiments

Run tests: 
        pytest


## Test set (source and how difficulty was labelled)
data/puzzles.csv holds 30 puzzles: 10 easy, 10 medium and 10 hard. Each puzzle keeps the difficulty label of its source.

        Easy grids are from Peter Norvig's Solving Every Sudoku Puzzle. Their solutions were generated with Claude.

        Medium grids and solutions are from the QQWing Sudoku generator.

        Hard grids and solutions are from Norvig's list of 95 hard puzzles, which he took from magictour.free.fr.

Every stored solution was checked during the experiment: each solver's answer had to follow the Sudoku rules and match the stored solution, and none of the 120 runs gave a wrong answer.

## Results
Median nodes expanded, over 10 puzzles per level. "≥1,000,000" means more than half of that level's runs hit the node cap.
Solver	               | Easy	    |   Medium  |	Hard          |	Hard puzzles solved
Baseline	       | 2,619.5    |   32,335  |	≥1,000,000    |	     3 of 10
MRV only	       | 63	    |   107     |    	49,908.5      |      10 of 10
Forward checking only  |625.5	    |   7,041   |	≥1,000,000    |      3 of 10
MRV + forward checking |63	    |   107     |	49,908.5      |      10 of 10

Median nodes expanded by difficulty and solver

Times are in results/summary.csv. They depend on the computer; node counts are exactly repeatable.

What the results show:

- MRV cuts the search the most: 42 times fewer nodes than the baseline on easy puzzles, and 302 times fewer on medium. On hard puzzles it solves all 10, where the baseline solves 3.

- MRV only and MRV + forward checking expand exactly the same nodes. Our MRV recounts each cell's legal digits, so a cell left with none is picked next and fails at once. That's the same dead end forward checking detects.

- Forward checking makes each step cheaper. It keeps the domains up to date, so MRV doesn't have to recount every cell at every step. Together they run the same search about 5 times faster than MRV alone on hard puzzles.

- The comparison is fair. With both switches off, our solver expands exactly as many nodes as the baseline; tests/test_csp_solver.py checks this.

Limitations:

- Heuristics aren't guarantees. On hard puzzle 25, MRV + forward checking needed 298,450 nodes, against the baseline's 291,405. Forward checking alone did best there, with 102,518.

- Capped medians are lower bounds. The baseline's true median on hard puzzles is unknown.
The sample is small. There are 30 puzzles, and times come from one machine.

- Forward checking only looks one step ahead. It checks the direct peers of the cell just filled; arc consistency (AC-3) would catch dead ends further away.

## AI-use statement
ClaudeAI was used thorughout the assignment, it helped to find sources, generate code with input from each member, fix bugs and provide feedback on sections such as the report and explanation for certain parts of code.

## Who did what
Shanel Whitfield (Member 1):

Built src/board.py, src/loader.py, the baseline in src/backtracking.py and the demo tool in src/cli.py.
Assembled the 30-puzzle test set in data/puzzles.csv.
Wrote tests/test_board.py and tests/test_backtracking.py.
Set up the repository.

Chayil Walker (Member 2):

Built the CSP solver with MRV and forward checking in src/csp_solver.py.
Wrote the experiment script src/run_experiments.py and produced the results in results/.
Wrote tests/test_csp_solver.py, including the check that the comparison with the baseline is fair.

## References
1. P. Norvig, "Solving Every Sudoku Puzzle." [Online]. Available: https://www.norvig.com/sudoku.html
2. magictour.free.fr, "top95" list of hard Sudoku puzzles. [Online]. Available: http://magictour.free.fr/top95
3. QQWing Sudoku generator. [Online]. Available: https://qqwing.com/generate.html
4. A. Stuart, "Arto Inkala Sudoku," SudokuWiki.org, Jun. 2012. [Online]. Available: https://www.sudokuwiki.org/Arto_Inkala_Sudoku. This is the demo puzzle (DEMO_PUZZLE) in src/csp_solver.py.
5. @hadiyahqureshi, "Beginner-friendly Python project: creating your own Sudoku solver," Medium. [Online]. Available: https://medium.com/@hadiyahqureshi/beginner-friendly-python-project-creating-your-own-sudoku-solver-6b5c700db43a. The baseline backtracking in src/backtracking.py is adapted from it.