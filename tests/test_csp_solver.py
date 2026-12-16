import pytest

from src import csp_solver
from src.backtracking import solve as baseline_solve
from src.board import peers
from src.loader import load_puzzles

PUZZLES = load_puzzles("data/puzzles.csv")
EASY = [p for p in PUZZLES if p["difficulty"] == "easy"][:3]
FIRST = PUZZLES[0]

# The four switch settings the experiment compares.
VERSIONS = {
    "neither": dict(use_mrv=False, use_fc=False),
    "mrv": dict(use_mrv=True, use_fc=False),
    "fc": dict(use_mrv=False, use_fc=True),
    "mrv+fc": dict(use_mrv=True, use_fc=True),
}


# --- Peers and domains ---

def test_every_cell_has_20_peers_and_excludes_itself():
    for cell, cell_peers in csp_solver.PEERS.items():
        assert len(cell_peers) == 20
        assert cell not in cell_peers


def test_peers_match_member_1s_board():
    for (r, c), cell_peers in csp_solver.PEERS.items():
        assert sorted(cell_peers) == sorted(peers(r, c))


def test_only_empty_cells_get_domains():
    grid = FIRST["grid"]
    domains = csp_solver.initial_domains(grid)
    empty = sum(row.count(0) for row in grid)
    assert len(domains) == empty


def test_domains_exclude_digits_used_by_peers():
    grid = FIRST["grid"]
    for (r, c), domain in csp_solver.initial_domains(grid).items():
        for pr, pc in csp_solver.PEERS[(r, c)]:
            assert grid[pr][pc] not in domain


def test_domains_contain_the_true_answer():
    for (r, c), domain in csp_solver.initial_domains(FIRST["grid"]).items():
        assert FIRST["solution"][r][c] in domain


# --- Choosing a cell ---

def test_mrv_picks_cell_with_fewest_options():
    grid = [[0] * 9 for _ in range(9)]
    domains = {(0, 0): {1, 2, 3}, (5, 5): {7}, (8, 8): {4, 5}}
    assert csp_solver.select_cell(grid, domains, use_mrv=True, use_fc=True) == (5, 5)


def test_without_mrv_picks_first_in_reading_order():
    grid = [[0] * 9 for _ in range(9)]
    domains = {(5, 5): {7}, (0, 3): {1, 2, 3}, (8, 8): {4, 5}}
    assert csp_solver.select_cell(grid, domains, use_mrv=False, use_fc=True) == (0, 3)


# --- Forward checking ---

def test_forward_check_removes_value_from_peers_only():
    domains = {(0, 1): {5, 6}, (1, 0): {5, 7}, (8, 8): {5, 9}}
    ok, removed = csp_solver.forward_check(domains, (0, 0), 5)
    assert ok
    assert domains[(0, 1)] == {6}
    assert domains[(1, 0)] == {7}
    assert domains[(8, 8)] == {5, 9}  # not a peer of (0, 0), so untouched
    assert sorted(removed) == [(0, 1), (1, 0)]


def test_forward_check_spots_a_dead_end():
    # (0, 1) can only be 5, so putting 5 in its peer (0, 0) leaves it nothing.
    domains = {(0, 1): {5}, (0, 2): {5, 6}}
    ok, _ = csp_solver.forward_check(domains, (0, 0), 5)
    assert not ok


def test_undo_restores_domains():
    domains = {(0, 1): {5, 6}, (1, 0): {5, 7}}
    before = {cell: set(d) for cell, d in domains.items()}
    _, removed = csp_solver.forward_check(domains, (0, 0), 5)
    csp_solver.undo(domains, removed, 5)
    assert domains == before


@pytest.mark.parametrize("version", VERSIONS)
def test_every_version_solves_easy_puzzles(version):
    for p in EASY:
        solution, stats = csp_solver.solve(p["grid"], **VERSIONS[version])
        assert stats["solved"]
        assert solution == p["solution"]


def test_input_grid_not_changed():
    before = [row[:] for row in FIRST["grid"]]
    csp_solver.solve(FIRST["grid"])
    assert FIRST["grid"] == before


def test_node_cap_stops_the_search():
    solution, stats = csp_solver.solve(FIRST["grid"], max_nodes=5, use_mrv=False, use_fc=False)
    assert solution is None
    assert not stats["solved"]
    assert stats["nodes"] == 5


def test_clashing_givens_have_no_solution():
    broken = [row[:] for row in FIRST["grid"]]
    broken[0][0] = broken[0][2]  # copy row 0's given 3 into the same row
    solution, stats = csp_solver.solve(broken)
    assert solution is None
    assert not stats["solved"]


def test_neither_matches_baseline_node_count():
    # With both switches off we should make exactly the baseline's choices.
    # This is what makes the comparison in the experiment fair.
    for p in EASY:
        _, ours = csp_solver.solve(p["grid"], use_mrv=False, use_fc=False)
        _, theirs = baseline_solve(p["grid"])
        assert ours["nodes"] == theirs["nodes"]


def test_mrv_and_fc_expand_fewer_nodes_than_neither():
    for p in EASY:
        _, plain = csp_solver.solve(p["grid"], use_mrv=False, use_fc=False)
        _, smart = csp_solver.solve(p["grid"], use_mrv=True, use_fc=True)
        assert smart["nodes"] < plain["nodes"]