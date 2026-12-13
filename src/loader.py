"""Loads the tests from puzzles.csv, turns them to 
a dict so they can be used by the solver.
"""
import csv

from src.board import parse

def load_puzzles(path):
    puzzles = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            puzzles.append({
                "id": int(row["ID"]),
                "difficulty": row["Difficulty"].strip().lower(),
                "grid": parse(row["Grid"]),     #parse is used to turn the data to grids
                "solution": parse(row["Solution"]),
            })
    return puzzles