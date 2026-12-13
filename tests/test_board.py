#Test fully developed by ClaudeAI
import pytest

from src.board import parse, peers, is_consistent, is_valid_solution
from src.loader import load_puzzles

FIRST = load_puzzles("data/puzzles.csv")[0]

#Tests that the grid 9x9
def test_parse_shape():
    grid = FIRST["grid"]
    assert len(grid) == 9
    assert all(len(row) == 9 for row in grid)


def test_parse_dots_equal_zeros():
    assert parse("." * 81) == parse("0" * 81)


def test_parse_rejects_bad_length():
    with pytest.raises(ValueError):
        parse("123")

#tests the cells have 20 neighbours
def test_peers_has_20_cells_and_excludes_self():
    p = peers(4, 4)
    assert len(p) == 20
    assert (4, 4) not in p


def test_peers_corner_cell():
    p = peers(0, 0)
    assert len(p) == 20
    assert (0, 8) in p      # same row
    assert (8, 0) in p      # same column
    assert (2, 2) in p      # same box
    assert (3, 3) not in p  # none of the above


def test_is_consistent_rejects_a_value_a_peer_has():
    grid = FIRST["grid"]
    for r in range(9):
        for c in range(9):
            value = grid[r][c]
            if value != 0:
                for pr, pc in peers(r, c):
                    if grid[pr][pc] == 0:
                        assert not is_consistent(grid, pr, pc, value)


def test_is_consistent_accepts_correct_value():
    solution = FIRST["solution"]
    assert is_consistent(solution, 0, 0, solution[0][0])


def test_valid_solution_accepted():
    assert is_valid_solution(FIRST["solution"])


def test_broken_solution_rejected():
    grid = [row[:] for row in FIRST["solution"]]
    grid[0][0], grid[0][1] = grid[0][1], grid[0][0]  # swap breaks columns
    assert not is_valid_solution(grid)


def test_incomplete_grid_rejected():
    assert not is_valid_solution(FIRST["grid"])