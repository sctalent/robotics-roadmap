"""Shortest four-neighbour path on a 7 by 5 map with one opening in a wall."""
from collections import deque
from common import FAULT, trace

def shortest_path(opening):
    start, goal = (0, 2), (6, 2)
    parents = {start: None}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            path = []
            node = goal
            while node is not None:
                path.append(node)
                node = parents[node]
            return path[::-1]
        for dx, dy in [(1,0),(0,1),(-1,0),(0,-1)]:
            nxt = x+dx, y+dy
            if not (0 <= nxt[0] < 7 and 0 <= nxt[1] < 5): continue
            if nxt in parents or (nxt[0] == 3 and nxt[1] != opening): continue
            parents[nxt] = (x,y)
            queue.append(nxt)
    return []

path = shortest_path(-1 if FAULT else 0)
trace(["x_cell", "y_cell"], path)
print("route length:", f"{len(path)-1} moves" if path else "unreachable")
