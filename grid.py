"""Grid math + A* pathfinding.

Pure functions and small constants. No pygame import — the path logic stays
testable without a display.
"""

import heapq

from config import TILE, GRID_W, GAME_TOP


DEFAULT_SPAWN_CELL = (0, 3)
DEFAULT_EXIT_CELL = (GRID_W - 1, 5)

_MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def tile_center(tx, ty):
    """Pixel coords at the center of tile (tx, ty), accounting for the
    top-strip offset reserved for the wave-preview widget."""
    return (tx * TILE + TILE // 2, GAME_TOP + ty * TILE + TILE // 2)


def tile_from_pixel(px, py):
    """Tile coords from a pixel position. Subtract GAME_TOP from py."""
    return (int(px // TILE), int((py - GAME_TOP) // TILE))


def in_bounds(tx, ty, grid_w, grid_h):
    return 0 <= tx < grid_w and 0 <= ty < grid_h


def find_path(start, goal, blocked, grid_w, grid_h):
    if start == goal:
        return [start]

    def h(c):
        return abs(c[0] - goal[0]) + abs(c[1] - goal[1])

    open_heap = [(h(start), 0, start)]
    came_from = {}
    g_score = {start: 0}

    while open_heap:
        _, g, current = heapq.heappop(open_heap)
        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return path
        if g > g_score.get(current, float("inf")):
            continue
        for dx, dy in _MOVES:
            nb = (current[0] + dx, current[1] + dy)
            if not in_bounds(nb[0], nb[1], grid_w, grid_h):
                continue
            if nb in blocked and nb != goal:
                continue
            tentative = g + 1
            if tentative < g_score.get(nb, float("inf")):
                came_from[nb] = current
                g_score[nb] = tentative
                f = tentative + h(nb)
                heapq.heappush(open_heap, (f, tentative, nb))
    return None


def path_to_pixels(path_cells):
    return [tile_center(*c) for c in path_cells]
