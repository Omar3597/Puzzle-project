# algorithms/base.py - the machinery every algorithm shares: limits, counting, results, run_algorithm
import time
from dataclasses import dataclass

MAX_NODES = 300_000   # above 181,440 = every solvable 3x3 state, so BFS can still solve any 3x3
MAX_SECONDS = 15
MAX_EXPLORED = 200    # states kept for the "searching" animation
CLOCK_CHECK_EVERY = 1000  # reading the clock is slow, so only look at it now and then
CANCELLED_MESSAGE = "Cancelled"  # the GUI looks for this message to tell Cancel from a limit


class LimitReached(Exception):
    """Raised inside a search when the node limit, time limit or Cancel is hit."""


class SearchStats:
    """Counts expansions and enforces the limits. Passed to every algorithm.

    An algorithm calls `stats.expand(state)` once each time it expands a node,
    and does nothing else about counting, timing or limits.
    """

    def __init__(self, max_nodes=MAX_NODES, max_seconds=MAX_SECONDS, cancel_event=None):
        self.max_nodes = max_nodes
        self.max_seconds = max_seconds
        self.cancel_event = cancel_event
        self.expanded = 0
        self.explored = []
        self.start = time.perf_counter()

    def expand(self, state):
        """Count one expansion; stop the search if a limit is hit."""
        self.expanded += 1
        if len(self.explored) < MAX_EXPLORED:
            self.explored.append(state)
        if self.expanded > self.max_nodes:
            raise LimitReached(f"Node limit reached ({self.max_nodes:,})")
        # Checking an Event is cheap, so Cancel reacts on every node.
        if self.cancel_event is not None and self.cancel_event.is_set():
            raise LimitReached(CANCELLED_MESSAGE)
        if self.expanded % CLOCK_CHECK_EVERY == 0:
            if time.perf_counter() - self.start > self.max_seconds:
                raise LimitReached(f"Time limit reached ({self.max_seconds} s)")


@dataclass
class SearchResult:
    path: list            # states from start to where the search ended
    solved: bool
    message: str          # "Solved", "No solution", "Stuck at local optimum", "Node limit reached ..."
    expanded_nodes: int
    time: float           # seconds, algorithm only (no animation)
    explored: list        # first MAX_EXPLORED expanded states


def run_algorithm(algorithm, puzzle, start, cancel_event=None, **limits):
    """The only function the GUI, the tests and the benchmark call.

    It builds the stats object, runs the algorithm, turns a hit limit into a normal
    result, and packs everything into a SearchResult.
    """
    stats = SearchStats(cancel_event=cancel_event, **limits)
    try:
        path, message = algorithm(puzzle, start, stats)
    except LimitReached as stop:
        path, message = [start], str(stop)
    return SearchResult(
        path=path,
        solved=path[-1] == puzzle.goal,
        message=message,
        expanded_nodes=stats.expanded,
        time=time.perf_counter() - stats.start,
        explored=stats.explored,
    )


def build_path(parents, state):
    """Follow parent links back to the start, then reverse."""
    path = [state]
    while parents[state] is not None:
        state = parents[state]
        path.append(state)
    path.reverse()
    return path
