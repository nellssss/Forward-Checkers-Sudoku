import time

def _peers(row, col):
    # Return the 20 cells that share qa row, column or 3x3 box with (row, col).
    cells = {(row, i) for i in range(9)} | {(i, col) for i in range(9)}
    box_r, box_c = 3 * (row // 3), 3 * (col // 3)
    cells |= {(r, c) for r in range (box_r, box_r + 3) for c in range (box_c, box_c + 3)}
    cells.discard((row, col))
    return sorted(cells)

PEERS = {(r, c): _peers(r, c) for r in range(9) for c in range(9)}


def givens_consistent(grid):
    #Return TRUE if no digit repeats in a row, column or box.
    for r in range(9):
        for c in range(9):
            value = grid[r][c]
            if value == 0:
                continue # empty cells can't clash
            for pr, pc in PEERS[(r, c)]:
                if grid[pr][pc] == value:
                    return False # a peer already holds the same digit
    return True

def initial_domains(grid):
    # Return a dict mapping each empty cell (row, col) to its set of legal digits.
    """A digit is legal if none of the cell's peers a;ready holds it in the
    starting grid. Filled cells are not variables, so they are left out."""

    domains = {}
    for r in range(9):
        for c in range(9):
            if grid[r][c] == 0:
                used = {grid[pr][pc] for pr, pc in PEERS[(r, c)]}
                domains[(r, c)] = set(range(1, 10)) - used
    return domains

def legal_values(grid, domains, cell, use_fc):
    # Return the digits that can go in 'cell' right now.
    if use_fc:
        return domains[cell]
    taken = {grid[pr][pc] for pr, pc in PEERS[cell]} #digits the peers hold now
    return domains[cell] - taken

def select_cell(grid, domains, use_mrv, use_fc):
    # Pick the next empty cell to fill.
    if not use_mrv:
        return min(domains) #(row, col) pairs sort in reading order

    best_cell = None
    best_count = 10 # more than any cell can have, so the first cell always wins
    for cell in sorted(domains): # reading order
        count = len(legal_values(grid, domains, cell, use_fc))
        if count < best_count : # strictly fewer, so ties keep the earlier cell
            best_cell = cell
            best_count = count
    return best_cell


def forward_check(domains, cell, value):
    # Remove 'value' from the domain of every empty peer of 'cell'.

    removed = []
    for peer in PEERS[cell]:
        if peer in domains and value in domains[peer]:
            domains[peer].discard(value)
            removed.append(peer)
            if not domains[peer]:
                return False, removed
    return True, removed

def undo(domains, removed, value):
    # Put 'value' back into the domains that forward_check removed it from.
    for peer in removed:
        domains[peer].add(value)


class _LimitReached(Exception):
    """ Raised inside the search when the node cap or time cap is hit."""


def solve(grid, max_nodes=1_000_000, max_seconds=60, use_mrv=True, use_fc=True):
    # SOlve a sudoku weith backtracking, optimally using MRV and forward checking.

    work = [row[:] for row in grid]
    domains = initial_domains(work)
    stats = {"nodes": 0, "time_s": 0.0, "solved": False}
    start = time.perf_counter()

    def backtrack():
        if not domains: # no empty cells left: every cell is filled
            return True
        if stats["nodes"] >= max_nodes or time.perf_counter() - start > max_seconds:
            raise _LimitReached

        cell = select_cell(work, domains, use_mrv, use_fc)
        values = sorted(legal_values(work, domains, cell, use_fc)) # try 1-9 in order
        cell_domain = domains.pop(cell) # the cell is no longer unassigned
        r, c = cell

        for value in values:
            work[r][c] = value
            stats["nodes"] += 1
            if use_fc:
                ok, removed = forward_check(domains, cell, value)
                if ok and backtrack():
                    return True
                undo(domains, removed, value)
            else:
                if backtrack():
                    return True
            work[r][c] = 0 # this value failed: clear the cell, try the next one

        domains[cell] = cell_domain # every value failed: hand the cell back
        return False

    # No solution exists if two given digits already clash, or if some
    # empty cell has no legal digits in the starting grid.

    solvable = givens_consistent(work) and all(domains.values())
    try:
        stats["solved"] = solvable and backtrack()
    except _LimitReached:
        stats["solved"] = False
    stats["time_s"] = round(time.perf_counter() - start, 6)

    return (work if stats["solved"] else None), stats


# A very hard puzzle (published by Arto Inkala in 2012). 0 = empty.
DEMO_PUZZLE = "800000000003600000070090200050007000000045700000100030001000068008500010090000400"


def show(grid):
    """Print a grid with lines between the 3x3 boxes."""
    for r, row in enumerate(grid):
        if r in (3, 6):
            print("------+-------+------")
        cells = [str(v) if v else "." for v in row]
        print(" ".join(cells[0:3]), "|", " ".join(cells[3:6]), "|", " ".join(cells[6:9]))


if __name__ == "__main__":
    digits = [int(ch) for ch in DEMO_PUZZLE]
    puzzle = [digits[i * 9:(i + 1) * 9] for i in range(9)]
    print("Puzzle:\n")
    show(puzzle)
    print()
    solution = None
    for label, mrv, fc in [("neither (like the baseline)", False, False),
                           ("MRV only", True, False),
                           ("forward checking only", False, True),
                           ("MRV + forward checking", True, True)]:
        solution, stats = solve(puzzle, use_mrv=mrv, use_fc=fc)
        print(f"{label:<28} {stats['nodes']:>7} nodes  {stats['time_s']:.3f}s  "
              f"solved: {stats['solved']}")
    print("\nSolution:\n")
    show(solution)