"""Grid math + path data.

Phase 1.0 still uses the original fixed waypoint list; Phase 1.1 replaces
it with A* over a tile graph. Pure functions, no pygame import — keeps it
testable without a display.
"""

from config import TILE, GRID_W


# Path waypoints in tile coordinates. -1 and GRID_W are intentionally
# off-grid so enemies enter from outside the screen and exit off the far edge.
PATH_TILES = [
    (-1, 3), (3, 3), (3, 8), (10, 8), (10, 2),
    (16, 2), (16, 11), (22, 11), (22, 5), (GRID_W, 5),
]


def tile_center(tx, ty):
    """Pixel coords at the center of tile (tx, ty)."""
    return (tx * TILE + TILE // 2, ty * TILE + TILE // 2)


def tile_from_pixel(px, py):
    """Tile coords from a pixel position. May return out-of-bounds tiles."""
    return (px // TILE, py // TILE)


# Pixel-space waypoints for enemy movement.
PATH_POINTS = [tile_center(*t) for t in PATH_TILES]


def _build_path_tile_set():
    """Set of all tile coords the path passes through (used for build-validation)."""
    tiles = set()
    for a, b in zip(PATH_TILES, PATH_TILES[1:]):
        ax, ay = a
        bx, by = b
        if ax == bx:
            for y in range(min(ay, by), max(ay, by) + 1):
                tiles.add((ax, y))
        else:
            for x in range(min(ax, bx), max(ax, bx) + 1):
                tiles.add((x, ay))
    return tiles


PATH_TILES_SET = _build_path_tile_set()
