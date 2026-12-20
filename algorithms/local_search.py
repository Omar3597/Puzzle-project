# algorithms/local_search.py - searches that keep only the current state: Hill Climbing


def hill_climbing(puzzle, start, stats):
    """Steepest-ascent Hill Climbing on Manhattan distance.

    Always moves to the best neighbor and stops when no neighbor is strictly better,
    so it can get stuck at a local optimum (this is real, not hidden).
    Complete: no. Optimal: no. Time: O(path length * b). Space: O(1) besides the path.
    """
    state = start
    path = [state]
    while True:
        stats.expand(state)
        if puzzle.is_goal(state):
            return path, "Solved"
        best = min((child for _, child in puzzle.neighbors(state)), key=puzzle.manhattan)
        if puzzle.manhattan(best) >= puzzle.manhattan(state):  # not strictly better
            return path, "Stuck at local optimum"
        state = best
        path.append(state)
