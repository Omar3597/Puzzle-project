# algorithms/memory_bounded.py - optimal search that keeps only one path in memory: IDA*


def idastar(puzzle, start, stats):
    """IDA*: repeated depth-first search with a growing f-limit (f = g + Manhattan).

    Each round goes as deep as f allows; the next round's limit is the smallest f that
    was cut off. Same answers as A* with memory proportional to the path only.
    Complete: yes. Optimal: yes. Time: O(b^d), it re-expands nodes each round.
    Space: O(b*d), only the current path and the neighbors of each state on it.
    """
    path = [start]
    on_path = {start}  # same states as `path`, as a set so the "in a loop?" check is O(1)

    def search(g, limit):
        """Returns (found, value): the f that was cut off, or the goal's f when found."""
        state = path[-1]
        f = g + puzzle.manhattan(state)
        if f > limit:
            return False, f  # too expensive: report the f that broke the limit
        stats.expand(state)
        if puzzle.is_goal(state):
            return True, f
        smallest = float("inf")
        for _, child in puzzle.neighbors(state):
            if child in on_path:
                continue  # do not walk in circles
            path.append(child)
            on_path.add(child)
            found, value = search(g + 1, limit)
            if found:
                return True, value
            path.pop()
            on_path.remove(child)
            smallest = min(smallest, value)
        return False, smallest

    limit = puzzle.manhattan(start)
    while True:
        found, value = search(0, limit)
        if found:
            return list(path), "Solved"
        if value == float("inf"):
            return [start], "No solution"
        limit = value  # next round: allow the smallest f that was cut off
