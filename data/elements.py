"""Six element archetypes for towers.

Each element has a distinct shape and color so it's instantly readable on
the grid. Stats here are the T1 baselines; tiers (Phase 2) will scale them.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Element:
    id: str
    name: str
    color: tuple
    shape: str       # "triangle" | "circle" | "square" | "diamond" | "hexagon" | "pentagon"
    damage: float
    rng: float       # range in pixels
    fire_rate: float # shots per second
    role: str


ELEMENTS = {
    "fire":  Element("fire",  "Fire",  (255,  90,  60), "triangle", damage=18, rng=120, fire_rate=1.2, role="Single-target burst"),
    "water": Element("water", "Water", ( 70, 160, 255), "circle",   damage= 8, rng=130, fire_rate=1.5, role="Slow / chill"),
    "earth": Element("earth", "Earth", ( 90, 200,  90), "square",   damage=12, rng=110, fire_rate=0.9, role="Splash / armor break"),
    "air":   Element("air",   "Air",   (130, 240, 240), "diamond",  damage= 5, rng=130, fire_rate=3.0, role="Fast"),
    "light": Element("light", "Light", (255, 230, 100), "hexagon",  damage=14, rng=140, fire_rate=1.4, role="Crit"),
    "dark":  Element("dark",  "Dark",  (180, 110, 220), "pentagon", damage= 6, rng=130, fire_rate=1.5, role="DoT"),
}

ELEMENT_IDS = list(ELEMENTS.keys())
