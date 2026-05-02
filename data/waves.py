"""Wave templates.

Phase 1.0 schema: tuple of (count, hp, speed_px_per_sec, spawn_interval, color).
Phase 1.6 will replace this with a richer dataclass that includes armor type
and per-spawn-slot composition.
"""

from colors import NEON_PINK, NEON_GREEN, RED


WAVES = [
    (8,  25,  70, 0.8, NEON_PINK),
    (12, 35,  80, 0.6, NEON_PINK),
    (10, 60,  90, 0.7, NEON_GREEN),
    (16, 80,  95, 0.5, NEON_GREEN),
    (12, 140, 100, 0.5, RED),
]
