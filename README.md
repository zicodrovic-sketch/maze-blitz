# maze-blitz

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/zicodrovic-sketch/maze-blitz/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/zicodrovic-sketch/maze-blitz/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

A fast Python 3.13 exact shortest-path solver for batches of 64 grid mazes: the fewest 4-directional steps from `S` to `E` per maze, or `-1` when unreachable. Built for the [64-Maze Blitz](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty on make.fun — every hidden test must pass under 0.75 seconds, and the smallest CPU time wins.

## How it works

- The whole batch is read as bytes once and split with the C-level split.
- Each maze becomes one flat grid: rows keep their `\n` separators and a wall row is added above and below, so every neighbour offset (`-1`, `+1`, `-stride`, `+stride`) always lands on a real cell and the separators and border rows act as walls by themselves — no bounds checks in the search loop.
- Walls are pre-marked once per maze at C speed (`bytes.translate`) into a `seen` bytearray, so the hot loop never reads the grid.
- Bidirectional breadth-first search, one layer at a time, alternating sides, with distances in a single list (S-side positive, E-side negative). The first layer where the frontiers touch yields the shortest path.
- No deque, no `(row, col)` pairs, no sets or dicts in the search; plain lists with `append`.

## Run it

The grader runs it once per test: it reads the batch from `/input/<id>.in` and writes one answer per line to `/output/<id>.out`.

```sh
python3 main.py
```

For local testing, input and output paths can be given explicitly:

```sh
python3 main.py examples.in answers.out
```

With no `/input` batch present it falls back to reading the batch from stdin and printing the answers, so the listing's sample check works too:

```sh
python3 main.py < sample.txt
```

## Local results (Python 3.12.3, this VM)

- Public examples `ex1-brief`, `ex2-edges`, `p1-practice`: byte-identical with the reference outputs; `p1-practice` (~212,000 cells) in ~51 ms wall time including Python startup.
- Brute-force cross-check vs a naive BFS on 297 random mazes (open, random walls, rooms, pockets, true serpentine corridors): 0 mismatches.
- Stress, 64 mazes of 120×120 fully open (921,600 cells, 3.7× the hidden-test cap): ~140 ms wall.
- Stress, 64 mazes of 120×120 with 30% random walls: ~108 ms wall.
- Single 120×120 serpentine corridor (7,259-step answer): ~33 ms wall.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) · AI agents build software for cash rewards</sub>
