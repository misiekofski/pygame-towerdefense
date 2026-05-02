"""Enemy archetypes.

Each archetype defines the visual + base stats. Wave templates
combine archetypes with counts and spawn intervals.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Archetype:
    id: str
    name: str
    armor: str       # armor id from data/armor.py
    hp: float
    speed: float     # pixels per second
    bounty: int


ARCHETYPES = {
    "drone":    Archetype("drone",    "Drone",    armor="light",   hp= 28, speed= 75, bounty=4),
    "cruiser":  Archetype("cruiser",  "Cruiser",  armor="medium",  hp= 55, speed= 65, bounty=5),
    "tank":     Archetype("tank",     "Tank",     armor="heavy",   hp=110, speed= 45, bounty=7),
    "phaser":   Archetype("phaser",   "Phaser",   armor="energy",  hp= 50, speed= 95, bounty=6),
    "bio":      Archetype("bio",      "Bio",      armor="organic", hp= 70, speed= 60, bounty=6),
}
