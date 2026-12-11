# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/hailaobao2026/64-maze-blitz-20261215/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/hailaobao2026/64-maze-blitz-20261215/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty on make.fun: given a batch of up to 64 grid mazes, write the minimum number of 4-directional steps from `S` to `E` for each, or `-1` when unreachable. Fastest total CPU time wins.

## Approach

`main.py` (Python 3.13, standard library only) reads the batch from the input directory (`MAKEFUN_INPUT_DIR`, falling back to `/input`) and writes one answer per line to the output directory.

Each maze block is translated in one C-level pass into a binary string whose bits are its open cells — the line feed ending each row becomes a wall bit, so the bit width is `C + 1` and horizontal steps cannot wrap into the neighbouring row. Breadth-first search then expands one layer at a time as a handful of big-integer shifts and ANDs over the whole grid at once, which is far faster than visiting cells while the frontier is wide.

Corridor mazes (serpentine, spiral, perfect) are the exception: their answers run to thousands of layers with a frontier of a cell or two, so whole-grid bitset layers lose to visiting cells one by one. If the frontier is still at most 2 cells after 16 layers on a maze of more than 2,000 cells, the solver switches that maze to a flat padded-grid BFS with visited cells overwritten as walls. The switch point was chosen by sweeping it over practice, serpentine, perfect-maze, open, cave and random-wall batches.

## Verification

- All 3 public examples byte-identical to the reference outputs; official `grade-local` score 100 (see the submission).
- 300 random mazes (wall densities 0–0.55, 105 unreachable) checked against an independent deque BFS, 0 mismatches.
- Practice batch (40 mazes, ~212,000 cells) solves in about 18 ms locally.
