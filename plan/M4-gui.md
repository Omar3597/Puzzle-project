# M4: GUI split into components

**Goal:** replace `app.py` (one 222-line class) with a `gui/` package of small parts, support
N x N boards, and never freeze the window.

## The parts

| File | Class | Job | Knows about |
|---|---|---|---|
| `gui/theme.py` | (constants) | colors, tile sizes, delays, limits for the animation | nothing |
| `gui/board_view.py` | `BoardView(CTkFrame)` | draws a state; rebuilds the grid when N changes | theme |
| `gui/charts_view.py` | `ChartsView(CTkFrame)` | draws the comparison charts from a dict of results | theme, `AlgorithmInfo` |
| `gui/sidebar.py` | `Sidebar(CTkFrame)` | the controls; **calls callbacks**, has no logic of its own | theme |
| `gui/app.py` | `App(CTk)` | owns the state (puzzle, start, results), connects the parts, runs the worker thread, animates | everything |
| `main.py` | | `App().mainloop()` | `gui.app` |

The rule that makes this readable: **views only draw, the sidebar only reports clicks, the App
decides.** For example, the Sidebar does not know what Shuffle does. It only calls
`on_shuffle(size, moves)`.

## Window title

`N-Puzzle AI Solver` (today it is `AIM 315 - Intelligent Agent & Search Problem`).

## Sidebar controls

1. **Board size N**: option menu `2, 3, 4, 5, 6` (default 3)
2. **Shuffle moves**: slider or entry (default 20; range 1..200)
3. **Shuffle** button
4. **Algorithm**: option menu filled from `ALGORITHMS`
5. **Run** button and **Run all** button (Run all is NICE: it fills the chart in one click)
6. **Cancel** button: enabled only while a search runs
7. **Status** label: running / solved, cost, moves / failed + message

The custom state text box is removed.

## BoardView

- `set_size(n)`: destroy the old labels and create n*n new ones.
- Tile size `= min(100, BOARD_PIXELS // n)`, and the font size follows the tile size, so 6x6 fits
  in the same area as 3x3.
- **Tile color = the tile's goal row** (one color per row, N colors). With 35 tiles, one color per
  tile is noise; row colors show rows "forming" while the solution plays.
- `show(state, color=None)`: same as today's `show_state`.

## ChartsView

- Same two charts as today: time, and expanded nodes vs path length (symlog).
- Up to 7 bars, so use `info.short` labels, and color the bars **by category** (4 colors plus a
  legend). The chart then shows the categories visually.
- An unsolved result (limit, stuck) gets a hatched or grey bar, so a failure never looks like a
  fast success.

## Running without freezing: the worker thread

```
[Run] ─► App.start_search()
           ├─ disable controls, enable Cancel
           ├─ cancel_event = threading.Event()
           ├─ Thread(target=worker).start()      # worker: run_algorithm(...) -> queue.put(result)
           └─ self.after(50, self.poll_result)

App.poll_result()
   ├─ queue empty?  -> after(50, poll_result) again
   └─ got result    -> save it, redraw charts, start the animation

[Cancel] ─► cancel_event.set()    # the search raises LimitReached("Cancelled") on its next node
```

Python detail found while testing: with the default GIL switch interval (5 ms) the search thread
starves Tk, and redrawing 7 buttons took 2.7 s during a search. `App` sets
`sys.setswitchinterval(0.0005)` (named constant `GIL_SWITCH_INTERVAL`), which brings it back to
0.02 s.

Rule to say in the defense: **only the main thread touches widgets.** Tkinter is not thread-safe,
so the worker only computes and puts the result on a `queue.Queue`. The main thread reads it with
`after()`.

## Animation

Same two phases as today (explored states fast, then the solution move by move), with two
additions:

- If the path is longer than `MAX_ANIMATED_MOVES = 100` (DFS, Simulated Annealing), skip the move
  by move part: show the final board and the cost, and say in the status that the animation was
  skipped.
- The move list in the status is cut to the first 30 moves plus "...", so a 5,000-move DFS path
  does not fill the screen.

## Changing N or shuffling

- Changing N: create `Puzzle(n)`, shuffle, rebuild the board, **clear the results** (a chart that
  mixes board sizes means nothing).
- Shuffle: new start state, clear the results.

## Done when

- [x] `app.py` is deleted; `python main.py` starts the app.
- [x] N = 2..6 all draw correctly and fit the window.
- [x] BFS on a 5x5 with 60 shuffle moves: the window stays responsive, Cancel stops it, and it
      ends with "limit" or "Cancelled".
- [x] DFS on 3x3 finishes without a 5,000-step animation.
- [x] No file in `gui/` contains search logic.
