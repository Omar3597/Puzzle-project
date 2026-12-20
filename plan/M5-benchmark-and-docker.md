# M5: Benchmark and Docker

**Goal:** produce the real numbers and figures that the report (M6) will use, and make Docker work
with the new structure.

## 1. Benchmark script: `scripts/benchmark.py`

- Fixed seed, so the numbers are the same on every run.
- Runs every algorithm through `run_algorithm` (no GUI) on these boards:

  | Name | Board |
  |---|---|
  | 3x3 easy | shuffle 10 moves |
  | 3x3 medium | shuffle 20 moves |
  | 3x3 hard | the known 31-move board `8,6,7,2,5,4,3,0,1` |
  | 4x4 easy | shuffle 15 moves |
  | 4x4 medium | shuffle 30 moves |
  | 5x5 | shuffle 40 moves (mostly to show which algorithms reach the limit) |

- Time = the best of 3 runs (the other numbers are the same on every run).
- Writes its output to `report/results/`. **The report takes every number from here and from
  nowhere else.**
  - `results.md`: one Markdown table with these columns: board, algorithm, solved / message,
    path length, expanded nodes, time.
  - `results.csv`: the same data.
  - `nodes_3x3_hard.png` and `time_3x3_hard.png`: bar charts, colored by category, white
    background (they will be printed).
- Prints the board of every shuffled case too, so the report can show which boards were used.

## 2. Docker

- `Dockerfile`: `COPY puzzle.py algorithms.py app.py test_puzzle.py ./` no longer matches.
  Use `COPY . .`, and list everything that is not part of the app in `.dockerignore`:
  `plan/`, `report/`, `Team_Guide/`, `scripts/` and `AGENT.md`.
- `CMD ["python", "main.py"]`
- `docker-compose.yml`, `test` service: `command: python -m pytest -q`
- `requirements.txt`: add `pytest`.

## Done when

- [ ] `python scripts/benchmark.py` writes the 4 files to `report/results/`.
- [ ] Running it twice gives the same table (except the time column).
- [ ] `docker compose run --rm test` passes and `docker compose up app` starts the app.
