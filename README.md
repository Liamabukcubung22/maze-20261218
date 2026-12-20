# maze-20261218

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Liamabukcubung22/maze-20261218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Liamabukcubung22/maze-20261218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest-Python maze shortest-path solver: for each maze in the input file,
the number of moves in a shortest S-to-E path, or -1 when unreachable.

Hybrid strategy, chosen per maze from its open-cell share and shape:

- **Bit-parallel BFS** for open/random grids: the whole frontier is one
  Python big int packed from the maze bytes; one BFS level is four shifts
  and a few boolean ops in C. It aborts to the cell BFS if the frontier
  stays narrow early on (corridor maze) or levels run far past the
  Manhattan distance, bounding the wasted work.
- **Cell BFS** for corridor/perfect/dense mazes: level-by-level over a
  padded `bytearray` grid that reuses the raw newline column as a wall
  column, so neighbour checks need no bounds tests.

## Run it

```sh
python3 -P -s main.py
```

The program reads the single file in `/input` (`<id>.in`) and writes one
answer line per maze to `/output/<id>.out`.
