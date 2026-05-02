"""Obstacle layouts.

Three layouts on the same 24x14 grid. Each defines a name, a set of
obstacle tiles enemies can't traverse and players can't build on, and a
spawn / exit cell.

Cycle layouts at run start with the L key.
"""

from dataclasses import dataclass, field

from config import GRID_W


@dataclass(frozen=True)
class Layout:
    name: str
    obstacles: frozenset
    spawn_cell: tuple
    exit_cell: tuple
    description: str = ""


def _cells(*coords):
    """Convenience helper for defining obstacle sets."""
    return frozenset(coords)


# Layout 1 — Open Field
# Almost entirely open; a few scattered blocks force a small detour.
_OPEN_FIELD = Layout(
    name="Open Field",
    obstacles=_cells(
        (3, 1), (17, 1),
        (8, 4), (15, 4),
        (3, 11), (20, 11),
    ),
    spawn_cell=(0, 3),
    exit_cell=(GRID_W - 1, 5),
    description="Almost entirely open. Maximum freedom; you build the maze.",
)

# Layout 2 — Pillars
# Vertical pillar columns at x=8 and x=16 with single-tile gaps create
# natural choke points where towers concentrate fire.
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
# Pre-built serpentine. Player has less placement freedom but the path
# is already long, so even a few towers can be effective.
_ZIGZAG = Layout(
    name="Zigzag",
    obstacles=_cells(
        # First barrier (top)
        (4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (4, 7), (4, 8),
        # Second barrier (bottom, gap at top)
        (10, 5), (10, 6), (10, 7), (10, 8), (10, 9), (10, 10), (10, 11), (10, 12), (10, 13),
        # Third barrier (top)
        (16, 0), (16, 1), (16, 2), (16, 3), (16, 4), (16, 5), (16, 6), (16, 7), (16, 8),
    ),
    spawn_cell=(0, 3),
    exit_cell=(GRID_W - 1, 5),
    description="Pre-mazed serpentine. Less freedom; longer path by default.",
)


LAYOUTS = (_OPEN_FIELD, _PILLARS, _ZIGZAG)


def get(idx):
    """Return layout at index, wrapping if needed."""
    return LAYOUTS[idx % len(LAYOUTS)]
