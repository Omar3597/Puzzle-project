# algorithms/informed.py - searches guided by a heuristic: Greedy Best-First and A*
import heapq

from algorithms.base import build_path


def greedy(puzzle, start, stats):
    """Greedy Best-First: expands the node with the smallest h (Manhattan), ignoring g.

    Same heuristic as A* but it forgets the cost so far, so it runs much faster and
    reaches 5x5 and 6x6, but the path is usually longer than the optimal one.
    Complete: yes here (finite graph with a visited set). Optimal: no.
    Time and space: O(b^m) worst case, usually far less.
    """
    counter = 0  # tie-breaker so the heap never has to compare two states
    frontier = [(puzzle.manhattan(start), counter, start)]  # (h, counter, state)
    parents = {start: None}  # also works as the 'visited' set: a state is pushed only once
    while frontier:
        _, _, state = heapq.heappop(frontier)
        stats.expand(state)
        if puzzle.is_goal(state):
            return build_path(parents, state), "Solved"
        for _, child in puzzle.neighbors(state):
            if child not in parents:
                parents[child] = state
                counter += 1
                heapq.heappush(frontier, (puzzle.manhattan(child), counter, child))
    return [start], "No solution"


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
