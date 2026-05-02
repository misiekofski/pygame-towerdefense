"""Element vs. armor damage multipliers.

1.5  = strong ("super effective")
1.0  = neutral
0.75 = weak

Each element should have at least one armor it shines against and one
it struggles with, so no single tower spam is dominant.
"""

MATCHUP = {
    "fire":  {"light": 1.0,  "medium": 1.5, "heavy": 1.0,  "energy": 0.75, "organic": 1.5},
    "water": {"light": 1.5,  "medium": 1.0, "heavy": 1.0,  "energy": 0.75, "organic": 1.0},
    "earth": {"light": 0.75, "medium": 1.0, "heavy": 1.5,  "energy": 1.0,  "organic": 1.0},
    "air":   {"light": 1.5,  "medium": 1.0, "heavy": 0.75, "energy": 1.5,  "organic": 1.0},
    "light": {"light": 1.0,  "medium": 1.0, "heavy": 1.0,  "energy": 1.5,  "organic": 0.75},
    "dark":  {"light": 1.0,  "medium": 1.0, "heavy": 1.0,  "energy": 1.0,  "organic": 1.5},
}


def multiplier(element_id, armor_id):
    return MATCHUP.get(element_id, {}).get(armor_id, 1.0)
