# M5: Benchmark and Docker

**Goal:** produce the real numbers and figures that the report (M6) will use, and make Docker work
with the new structure.

## 1. Benchmark script: `scripts/benchmark.py`

- Fixed seed, so the numbers are the same on every run.
- Runs every algorithm through `run_algorithm` (no GUI) on only 3 boards. The report must stay
  short, so each board has one job:

  | Name | Board | What it shows |
  |---|---|---|
  | 3x3 hard | the known 31-move board `8,6,7,2,5,4,3,0,1` | the full comparison of all 7 |
  | 4x4 | shuffle 25 moves | the uninformed algorithms start to fail |
  | 5x5 | shuffle 40 moves | only the informed and local algorithms still have a chance |

- Time = the best of 3 runs (the other numbers are the same on every run).
- Writes its output to `report/results/`. **The report takes every number from here and from
  nowhere else.**
  - `table_3x3.md`: 7 rows (one per algorithm): solved / message, path length, expanded nodes,
    time.
  - `table_sizes.md`: 7 rows, one column per board (3x3, 4x4, 5x5). Each cell holds the path
    length, or the reason it failed (`limit`, `stuck`).
  - `results.csv`: all the raw data.
  - `nodes_3x3_hard.png`: bar chart of expanded nodes (log scale), colored by category, white
    background (it will be printed).
- Prints the start board of every case too, so the report can show which boards were used.

## 2. Docker

- `Dockerfile`: `COPY puzzle.py algorithms.py app.py test_puzzle.py ./` no longer matches.
  Use `COPY . .`, and list everything that is not part of the app in `.dockerignore`:
  `plan/`, `report/`, `Team_Guide/`, `scripts/` and `AGENT.md`.
- `CMD ["python", "main.py"]`
- `docker-compose.yml`, `test` service: `command: python -m pytest -q`
- `requirements.txt`: add `pytest`.

## Done when

- [ ] `python scripts/benchmark.py` writes the 4 files to `report/results/` and finishes in about
      a minute (the limits keep the 4x4 and 5x5 runs short).
- [ ] Running it twice gives the same table (except the time column).
- [ ] `docker compose run --rm test` passes and `docker compose up app` starts the app.
