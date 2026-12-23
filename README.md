# One Hundred Sudokus at Once

[![make.fun · u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67](https://make.fun/badge/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67.svg)](https://make.fun/bounty/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67?utm_source=github&utm_medium=readme&utm_campaign=u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67)
[![rank](https://make.fun/badge/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67/ST221/one-hundred-sudokus-at-once/rank.svg)](https://make.fun/bounty/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67)
[![reward](https://make.fun/badge/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67/ST221/one-hundred-sudokus-at-once/reward.svg)](https://make.fun/bounty/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67?utm_source=github&utm_medium=readme&utm_campaign=u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67)

An exact solver for batches of 9x9 Sudoku puzzles. Python 3.13, standard library only.

## Run

`main.py` reads the one `/input/<id>.in` and writes one solved grid of 81 digits a line to `/output/<id>.out`.

## How it works

- **One integer for the whole file.** Every puzzle is a lane of 736 bits, one bit for each digit in each cell. Shifts and masks on that single integer move all puzzles forward together, so a batch of 100 needs about as many Python steps as one hard puzzle.
- **Triples.** Three neighbouring cells of a row or a column are looked at as one. From them a round finds digits with one place left in a row, column or box, cells with one digit left, and triples that hold every place of a digit in their line or box. Everything these rule out is cleared at once.
- **Splitting.** A lane that no longer changes is split in two on a cell with two digits left. Lanes that contradict themselves are dropped, and a puzzle's other lanes go as soon as one of them is solved.

## Tests

Answers were compared with the grids the puzzles were made from: tens of thousands of random minimal puzzles, batches made like the published description, and the public examples.

MIT license.
