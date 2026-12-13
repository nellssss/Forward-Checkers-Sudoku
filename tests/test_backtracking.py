from src.loader import load_puzzles
from src.backtracking import solve

PUZZLES = load_puzzles("data/puzzles.csv")
EASY = [p for p in PUZZLES if p["difficulty"] == "easy"]

#This test the backtrackiing with easy grids and runs the solution against the stored solution
def test_backtracking():
    for p in EASY[:3]:
        solution,stats = solve(p["grid"])
        assert stats["solved"]
        assert solution == p["solution"]

#This is a sets a cap for the backtracking mechanism 
#The solve function should stopa at the cap, basically give up
def test_node_cap():
    p = EASY[0]
    solution, stats = solve(p["grid"], max_nodes=5)
    assert solution is None
    assert stats["solved"] == False
    assert stats["nodes"] == 5

#A test to see if the input grid is not changed by the solver
def test_input_grid_not_changed():
    p = EASY[0]
    before = [row[:] for row in p["grid"]]   
    solve(p["grid"])                        
    assert p["grid"] == before     #checks if its the same input grid          