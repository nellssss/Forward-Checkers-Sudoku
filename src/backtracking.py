# Baseline solver: plain backtracking.
# Adapted from https://medium.com/@hadiyahqureshi/beginner-friendly-python-project-creating-your-own-sudoku-solver-6b5c700db43a
import time
from src.board import is_valid_solution

class LimitReached(Exception):
    pass

def is_valid(grid, row_index, column_index, number):
    for n in range(0,9):
        if grid[row_index][n] == number: #Checks if the number right for the row
            return False
        
    for n in range(0,9):
        if grid[n][column_index] == number: #Checks if the number right for the col
            return False
        
    square_col = (column_index // 3) * 3
    square_row = (row_index // 3) * 3   #searchs the cols and row in the square
    for n in range(0,3):
        for m in range(0,3):
            if grid[square_row+n][square_col+m] == number:  ##Checks if the number right for the squ
                return False
    return True

"""  
def solve(grid, counter):
    for row in range(0, 9):
        for column in range(0, 9):
            if grid[row][column] == 0:
                for number in range(1, 10):
                    if is_valid(grid, row, column, number):
                        grid[row][column] = number
                        counter[0] += 1         #the counter is shared so each call ahs the same value
                        if solve(grid, counter):
                            return True
                        grid[row][column] = 0
                return False #Represents a dead end
    return True #No empty cells (solved)
    """


def solve(grid, max_nodes=1_000_000, max_seconds=60):
    work = [row[:] for row in grid]   # copy, so the caller's grid is untouched
    stats = {"nodes": 0, "time_s": 0.0, "solved": False}
    start = time.perf_counter()

    def search():
        for row in range(0, 9):
            for column in range(0, 9):
                if work[row][column] == 0:
                    for number in range(1, 10):
                        if is_valid(work, row, column, number):
                            work[row][column] = number
                            stats["nodes"] += 1   # one value placed = one node
                            if (stats["nodes"] >= max_nodes
                                    or time.perf_counter() - start >= max_seconds):
                                raise LimitReached
                            if search():
                                return True
                            work[row][column] = 0
                    return False   # dead end
        return True   # no empty cells (solved)

    try:
        stats["solved"] = search()
    except LimitReached:
        stats["solved"] = False

    stats["time_s"] = time.perf_counter() - start
    return (work if stats["solved"] else None), stats

""" 
#Run backtracking 
if __name__ == "__main__":
    from src.board import show

    test = [
        [0,0,8,0,0,0,0,1,6],
        [5,0,0,0,9,2,0,0,8],
        [0,0,0,1,0,0,0,0,0],
        [9,0,0,3,0,0,8,2,0],
        [0,2,0,0,0,0,0,7,0],
        [0,8,4,0,0,6,0,0,5],
        [0,0,0,0,0,3,0,0,0],
        [4,0,0,9,6,0,0,0,2],
        [1,6,0,0,0,0,7,0,0],
    ]
    solution, stats = solve(test)
    print(stats)
    if solution:
        show(solution)
        print(is_valid_solution(solution))"""