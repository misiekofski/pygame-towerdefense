"""Obstacle layouts.

Three layouts on the same 24x14 grid. Each defines a name, a set of
obstacle tiles enemies can't traverse and players can't build on, and a
spawn / exit cell.

Cycle layouts at run start with the L key.
"""

from dataclasses import dataclass

from config import GRID_W


@dataclass(frozen=True)
class Layout:
    name: str
    obstacles: frozenset
    spawn_cell: tuple
    exit_cell: tuple
    description: str = ""


def _cells(*coords):
    return frozenset(coords)


# Layout 1 — Open Approach
# Three staggered walls force a real zigzag: each wall extends across the
# row the previous wall pushed the path into, so the path dives, climbs,
# dives again. Plenty of build space remains around the walls.
_OPEN_APPROACH = Layout(
    name="Open Approach",
    obstacles=_cells(
        # Wall at x=6: blocks rows 0..6 (path forced to y>=7)
        (6, 0), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (6, 6),
        # Wall at x=12: blocks rows 7..13 (path forced back up to y<=6)
        (12, 7), (12, 8), (12, 9), (12, 10), (12, 11), (12, 12), (12, 13),
        # Wall at x=18: blocks rows 0..6 (path forced down again to y>=7)
        (18, 0), (18, 1), (18, 2), (18, 3), (18, 4), (18, 5), (18, 6),
    ),
    spawn_cell=(0, 3),
    exit_cell=(GRID_W - 1, 5),
    description="Three staggered walls force a zigzag; lots of room to build.",
)

# Layout 2 — Pillars
_PILLARS = Layout(
    name="Pillars",
    obstacles=_cells(
        # Column at x=8: gap at y=6
        (8, 1), (8, 2), (8, 3), (8, 4), (8, 5),
        (8, 7), (8, 8), (8, 9), (8, 10), (8, 11), (8, 12),
        # Column at x=16: gap at y=8
        (16, 1), (16, 2), (16, 3), (16, 4), (16, 5), (16, 6), (16, 7),
        (16, 9), (16, 10), (16, 11), (16, 12),
    ),
    spawn_cell=(0, 3),
    exit_cell=(GRID_W - 1, 9),
    description="Two pillar columns with one-tile gaps. Natural choke points.",
)

# Layout 3 — Zigzag
_ZIGZAG = Layout(
    name="Zigzag",
    obstacles=_cells(
        (4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8),
        (10, 5), (10, 6), (10, 7), (10, 8), (10, 9), (10, 10), (10, 11), (10, 12), (10, 13),
        (16, 0), (16, 1), (16, 2), (16, 3), (16, 4), (16, 5), (16, 6), (16, 7), (16, 8),
    ),
    spawn_cell=(0, 3),
    exit_cell=(GRID_W - 1, 5),
    description="Pre-mazed serpentine. Less freedom; longer path by default.",
)


LAYOUTS = (_OPEN_APPROACH, _PILLARS, _ZIGZAG)


def get(idx):
    return LAYOUTS[idx % len(LAYOUTS)]
