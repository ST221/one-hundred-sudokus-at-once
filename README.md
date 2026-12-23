# One Hundred Sudokus at Once

[![make.fun · u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67](https://make.fun/badge/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67.svg)](https://make.fun/bounty/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67?utm_source=github&utm_medium=readme&utm_campaign=u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67)
[![rank](https://make.fun/badge/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67/ST221/one-hundred-sudokus-at-once/rank.svg)](https://make.fun/bounty/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67)
[![reward](https://make.fun/badge/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67/ST221/one-hundred-sudokus-at-once/reward.svg)](https://make.fun/bounty/u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67?utm_source=github&utm_medium=readme&utm_campaign=u-quiet-robin-66-4942-sudoku-blitz-fastest-exact-cbaaae67)

An exact solver for batches of 9x9 Sudoku puzzles. Python 3.13, standard library only.

## Run

`main.py` reads the one `/input/<id>.in` and writes one solved grid of 81 digits a line to `/output/<id>.out`.

## How it works

- **Nine integers for the whole file.** One for each place in a 3 by 3 box. In each of them a puzzle is a lane of 96 bits: nine boxes, ten bits a cell, nine for the digits and one spare that catches carries. Shifts, sums and masks on these integers move all puzzles forward together, so a batch of 100 needs about as many Python steps as one hard puzzle.
- **A round.** Along the rows, then along the columns: a digit with one box left in a line leaves the box's other lines, and a digit with one line left in a box leaves the line's other boxes. A digit that must be in both a row and a column of a box takes that cell, and a cell with one digit left clears it from its box.
- **Splitting.** A lane rests when a round placed no new digit in it. When a third of the lanes rest, each resting lane is split in two on a cell with two digits left; while 30 lanes or fewer run, every open lane is split. Lanes that contradict themselves are dropped, and a puzzle's other lanes go as soon as one of them is solved.
- **Ending.** Once the answer file is written and closed, the program ends with `os._exit(0)`, which skips the interpreter's own tidying up.

## Tests

Answers were compared with the grids the puzzles were made from: tens of thousands of random minimal puzzles, batches made like the published description, and the public examples.

MIT license.
