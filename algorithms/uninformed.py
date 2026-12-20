# algorithms/uninformed.py - searches that use no knowledge about the goal: BFS
from collections import deque

from algorithms.base import build_path


def bfs(puzzle, start, stats):
    """Breadth-First Search: expands the shallowest node first (FIFO queue).

    Complete: yes. Optimal: yes (every move costs 1).
    Time and space: O(b^d), it keeps every generated state.
    """
    frontier = deque([start])
    parents = {start: None}  # also works as the 'visited' set
    while frontier:
        state = frontier.popleft()
        stats.expand(state)
        if puzzle.is_goal(state):
            return build_path(parents, state), "Solved"
        for _, child in puzzle.neighbors(state):
            if child not in parents:
                parents[child] = state
                frontier.append(child)
    return [start], "No solution"
