# gui/app.py - the main window: owns the state, connects the parts, runs the worker thread
import queue
import sys
import threading

import customtkinter as ctk

from algorithms import ALGORITHMS
from algorithms.base import CANCELLED_MESSAGE, run_algorithm
from core.puzzle import Puzzle
from gui import theme
from gui.board_view import BoardView
from gui.charts_view import ChartsView
from gui.sidebar import Sidebar

ctk.set_appearance_mode("dark")

# How often Python lets another thread run (seconds). The default, 5 ms, lets the search thread
# starve the window: drawing 7 buttons took 2.7 s while a search ran, 0.02 s with this value.
GIL_SWITCH_INTERVAL = 0.0005

# What the app is doing. Cancel means "stop the search" in one and "skip the animation" in the other.
IDLE, SEARCHING, ANIMATING = "idle", "searching", "animating"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        sys.setswitchinterval(GIL_SWITCH_INTERVAL)
        self.title(theme.WINDOW_TITLE)
        self.geometry(theme.WINDOW_SIZE)

        self.puzzle = Puzzle(theme.DEFAULT_SIZE)
        self.start = self.puzzle.shuffle(theme.DEFAULT_SHUFFLE_MOVES)
        self.results = {}                 # algorithm name -> SearchResult
        self.phase = IDLE
        self.runs_requested = 0           # 1 = one algorithm (animate it), more = Run all
        self.last_info = self.last_result = None  # the newest finished run
        self.cancel_event = threading.Event()
        self.result_queue = queue.Queue()  # the worker puts results here, the main thread reads
        self.animation_id = 0              # a new animation (or Cancel) makes older steps stop

        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=0, minsize=theme.BOARD_COLUMN_WIDTH)
        self.columnconfigure(2, weight=1)
        self.rowconfigure(0, weight=1)

        self.sidebar = Sidebar(self, [info.name for info in ALGORITHMS], self.on_shuffle,
                               self.on_run, self.on_run_all, self.on_cancel)
        self.sidebar.grid(row=0, column=0, sticky="ns", padx=10, pady=10)

        board_frame = ctk.CTkFrame(self)
        board_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=10)
        board_frame.rowconfigure(0, weight=1)
        board_frame.columnconfigure(0, weight=1)
        self.board = BoardView(board_frame, self.puzzle.n)
        self.board.grid(row=0, column=0)

        self.charts = ChartsView(self, ALGORITHMS)
        self.charts.grid(row=0, column=2, sticky="nsew", padx=10, pady=10)

        self.board.show(self.start)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- button actions ----------
    def on_shuffle(self, size, moves):
        """New start state. A new size also rebuilds the board. Old results are cleared
        because a chart that mixes puzzles means nothing."""
        if size != self.puzzle.n:
            self.puzzle = Puzzle(size)
            self.board.set_size(size)
        self.start = self.puzzle.shuffle(moves)
        self.results = {}
        self.board.show(self.start)
        self.charts.show(self.results)
        self.sidebar.set_status(f"Shuffled {size}x{size} board ({moves} moves). Choose an algorithm.")

    def on_run(self, algorithm_name):
        info = next(info for info in ALGORITHMS if info.name == algorithm_name)
        self.start_search([info])

    def on_run_all(self):
        self.start_search(list(ALGORITHMS))

    def on_cancel(self):
        if self.phase == SEARCHING:
            self.cancel_event.set()  # the worker stops within a node and sends its last result
        elif self.phase == ANIMATING:
            self.animation_id += 1   # older animation steps see the new id and stop
            self.finish(self.last_info, self.last_result, "Animation skipped.")

    def on_close(self):
        self.cancel_event.set()  # let a running worker stop; it is a daemon thread anyway
        self.destroy()

    # ---------- the worker thread ----------
    def start_search(self, infos):
        self.phase = SEARCHING
        self.runs_requested = len(infos)
        self.cancel_event = threading.Event()
        self.sidebar.set_running(True)
        names = ", ".join(info.short for info in infos) if len(infos) > 1 else infos[0].name
        self.sidebar.set_status(f"Running {names}...")
        worker = threading.Thread(
            target=self.search_worker, daemon=True,
            args=(infos, self.puzzle, self.start, self.cancel_event, self.result_queue))
        worker.start()
        self.after(theme.POLL_DELAY, self.poll_results)

    @staticmethod
    def search_worker(infos, puzzle, start, cancel_event, result_queue):
        """Runs in the worker thread. It only computes: it never touches a widget
        (tkinter is not thread-safe). Results go back through the queue."""
        for info in infos:
            if cancel_event.is_set():
                break
            result_queue.put((info, run_algorithm(info.function, puzzle, start, cancel_event)))
        result_queue.put(None)  # "no more results"

    def poll_results(self):
        """Runs in the main thread: take what the worker has produced, or look again later."""
        try:
            while True:
                item = self.result_queue.get_nowait()
                if item is None:
                    self.search_finished()
                    return
                self.add_result(*item)
        except queue.Empty:
            pass
        self.after(theme.POLL_DELAY, self.poll_results)

    def add_result(self, info, result):
        self.last_info, self.last_result = info, result
        if result.message != CANCELLED_MESSAGE:  # a cancelled run is not a result
            self.results[info.name] = result
            self.charts.show(self.results)

    def search_finished(self):
        if self.cancel_event.is_set():
            self.phase = IDLE
            self.sidebar.set_running(False)
            self.sidebar.set_status("Cancelled.")
        elif self.runs_requested == 1:
            self.start_animation(self.last_info, self.last_result)
        else:
            self.phase = IDLE
            self.sidebar.set_running(False)
            self.sidebar.set_status("All algorithms finished. See the charts.")

    # ---------- animation (uses after(), never sleep) ----------
    def start_animation(self, info, result):
        self.phase = ANIMATING
        self.animation_id += 1
        self.sidebar.set_status(f"Searching... ({info.name})")
        self.animate_search(self.animation_id, info, result, 0)

    def animate_search(self, animation_id, info, result, index):
        """Phase 1: show the explored states quickly."""
        if animation_id != self.animation_id:
            return
        if index < len(result.explored):
            self.board.show(result.explored[index])
            self.after(theme.SEARCH_DELAY, self.animate_search, animation_id, info, result, index + 1)
        elif len(result.path) - 1 > theme.MAX_ANIMATED_MOVES:
            self.finish(info, result, "The path is too long to animate.")
        else:
            self.sidebar.set_status(f"Solving... ({info.name})")
            self.board.show(result.path[0])
            self.after(theme.SOLVE_DELAY, self.animate_solution, animation_id, info, result, 1)

    def animate_solution(self, animation_id, info, result, index):
        """Phase 2: show the path one move at a time."""
        if animation_id != self.animation_id:
            return
        if index < len(result.path):
            self.board.show(result.path[index])
            self.after(theme.SOLVE_DELAY, self.animate_solution, animation_id, info, result, index + 1)
        else:
            self.finish(info, result)

    def finish(self, info, result, note=""):
        moves = self.puzzle.moves_from_path(result.path)
        shown = ", ".join(moves[:theme.MAX_MOVES_SHOWN]) + (", ..." if len(moves) > theme.MAX_MOVES_SHOWN else "")
        if result.solved:
            self.board.show(result.path[-1], theme.GOAL_COLOR)  # whole board turns green
            text = f"Goal reached! ({info.name})\nCost: {len(moves)}\nMoves: {shown or 'none'}"
        else:
            self.board.show(result.path[-1], theme.STUCK_COLOR)  # red = did not reach the goal
            text = (f"Failed: {result.message} ({info.name})\nMoves made: {len(moves)}\n"
                    f"{shown or 'no move was possible'}")
        if note:
            text += "\n" + note
        self.sidebar.set_status(text)
        self.sidebar.set_running(False)
        self.phase = IDLE
