"""Five enemy armor types.

Each enemy archetype has one armor type; element vs. armor multipliers
live in data/matchups.py.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Armor:
    id: str
    name: str
    color: tuple
    glyph: str  # one-char indicator for the wave preview


ARMORS = {
    "light":   Armor("light",   "Light",   (200, 220, 255), "L"),
    "medium":  Armor("medium",  "Medium",  (200, 200, 200), "M"),
    "heavy":   Armor("heavy",   "Heavy",   (200, 150,  90), "H"),
    "energy":  Armor("energy",  "Energy",  (180, 130, 220), "E"),
    "organic": Armor("organic", "Organic", (140, 220, 100), "O"),
}
