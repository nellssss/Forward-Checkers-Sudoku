Grid = list[list[int]]

#Turn grid string into grid
def parse(text: str) -> Grid:
    text = "".join(text.split())
    if len(text) != 81:
        raise ValueError(f"Expected 81 characters, got {len(text)}")
    grid = []
    for r in range(9):
        row = []
        for c in range(9):
            ch = text[r * 9 + c]
            if ch == ".":   #treats "." as "0"
                row.append(0)
            elif ch in "0123456789":
                row.append(int(ch))
            else:
                raise ValueError(f"Bad character {ch!r} in puzzle") #error
        grid.append(row)
    return grid

#Printing the sudoku board out in 3x3 sections
def show(grid: Grid) -> None:
    for r in range(9):
        if r % 3 == 0 and r != 0:
            print("------+-------+------")
        parts = []
        for c in range(9):
            if c % 3 == 0 and c != 0:
                parts.append("|")
            parts.append(str(grid[r][c]) if grid[r][c] != 0 else ".")
        print(" ".join(parts))

#Allows a cell to identify its neighbours/peers (those in the same column, row and box)
def peers(row: int, col: int) -> set[tuple[int, int]]:
    result = set() #helps to not repeat values (peers only appear once)
    for i in range(9):
        result.add((row, i)) #adds the rows
        result.add((i, col)) #adds the col
    br, bc = 3 * (row // 3), 3 * (col // 3)
    for r in range(br, br + 3):
        for c in range(bc, bc + 3):
            result.add((r, c)) #adds peers in the shared boxes
    result.discard((row, col))
    return result

#Uses peers to check if a new value is valid
def is_consistent(grid: Grid, row: int, col: int, value: int) -> bool:
    for r, c in peers(row, col):
        if grid[r][c] == value:
            return False
    return True

#Ckecks if the game is complete with 1-9s in the right positions
def is_valid_solution(grid: Grid) -> bool:
    if len(grid) != 9 or any(len(row) != 9 for row in grid):
        return False
    target = set(range(1, 10)) #What we want to see
    for i in range(9):
        if set(grid[i]) != target:  #check the rows
            return False
        if {grid[r][i] for r in range(9)} != target: #check the cols
            return False
    for br in range(0, 9, 3):
        for bc in range(0, 9, 3):
            box = {grid[r][c] for r in range(br, br + 3)
                   for c in range(bc, bc + 3)}
            if box != target:   #checks the boxes
                return False
    return True