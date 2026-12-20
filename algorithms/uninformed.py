# algorithms/uninformed.py - searches that use no knowledge about the goal: BFS and DFS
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


def dfs(puzzle, start, stats):
    """Depth-First Search: expands the deepest node first (LIFO stack).

    Same shape as BFS, with a stack (`pop()`) in place of a queue (`popleft()`). It is
    iterative because a recursive version would pass Python's recursion limit on long paths.
    Complete: yes here (finite graph with a visited set). Optimal: no, the path it
    finds is usually thousands of moves long.
    Time: O(b^m), m = longest path. Space: the stack is O(b*m), but the visited set can
    grow to every reachable state.
    """
    frontier = [start]  # a list used as a stack
    parents = {start: None}  # also works as the 'visited' set; without it DFS loops forever
    while frontier:
        state = frontier.pop()
        stats.expand(state)
        if puzzle.is_goal(state):
            return build_path(parents, state), "Solved"
        # Push in reverse so the first neighbor is popped (expanded) first.
        for _, child in reversed(puzzle.neighbors(state)):
            if child not in parents:
                parents[child] = state
                frontier.append(child)
    return [start], "No solution"
