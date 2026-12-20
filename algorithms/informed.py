# algorithms/informed.py - searches guided by a heuristic: A*
import heapq

from algorithms.base import build_path


def astar(puzzle, start, stats):
    """A*: expands the node with the smallest f = g + h (g = cost so far, h = Manhattan).

    Complete: yes. Optimal: yes (Manhattan never overestimates).
    Time and space: O(b^d) worst case, but far fewer nodes than BFS in practice.
    """
    counter = 0  # tie-breaker so the heap never has to compare two states
    frontier = [(puzzle.manhattan(start), counter, 0, start)]  # (f, counter, g, state)
    parents = {start: None}
    best_g = {start: 0}
    while frontier:
        _, _, g, state = heapq.heappop(frontier)
        if g > best_g[state]:
            continue  # old, worse entry for this state: skip it
        stats.expand(state)
        if puzzle.is_goal(state):
            return build_path(parents, state), "Solved"
        for _, child in puzzle.neighbors(state):
            child_g = g + 1  # every move costs 1
            if child not in best_g or child_g < best_g[child]:
                best_g[child] = child_g
                parents[child] = state
                counter += 1
                heapq.heappush(frontier, (child_g + puzzle.manhattan(child), counter, child_g, child))
    return [start], "No solution"
