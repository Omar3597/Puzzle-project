# algorithms/__init__.py - the registry: the GUI menu, the charts and the benchmark are built from it
from dataclasses import dataclass
from typing import Callable

from algorithms.informed import astar
from algorithms.local_search import hill_climbing
from algorithms.memory_bounded import idastar
from algorithms.uninformed import bfs


@dataclass(frozen=True)
class AlgorithmInfo:
    name: str         # shown in the menu: "A* (Manhattan)"
    short: str        # shown under the chart bars: "A*"
    category: str     # "Uninformed", "Informed", "Memory-bounded", "Local search"
    function: Callable


# The list order is the menu order: grouped by category, in lecture order.
# A new algorithm is one function plus one line here.
ALGORITHMS = [
    AlgorithmInfo("BFS", "BFS", "Uninformed", bfs),
    AlgorithmInfo("A* (Manhattan)", "A*", "Informed", astar),
    AlgorithmInfo("IDA* (Manhattan)", "IDA*", "Memory-bounded", idastar),
    AlgorithmInfo("Hill Climbing", "HC", "Local search", hill_climbing),
]
