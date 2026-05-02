"""Tunable constants. All gameplay numbers live here; tweak to rebalance."""

# --- Display / window ---
WIDTH = 960
GAME_TOP = 40           # top strip reserved for the wave-preview widget
TILE = 40
HUD_HEIGHT = 160        # bottom strip for stats + offer cards + start button
HEIGHT = GAME_TOP + 14 * TILE + HUD_HEIGHT  # 14 rows of grid
FPS = 60

GRID_W = WIDTH // TILE
GRID_H = (HEIGHT - HUD_HEIGHT - GAME_TOP) // TILE

# --- Economy ---
STARTING_LIVES = 20
STARTING_MONEY = 100
TOWER_COST = 30
REROLL_COST = 15
WAVE_CLEAR_BONUS = 25

# --- Tower defaults (kept for reference; per-element values live in data/elements.py) ---
TOWER_RANGE = 130
TOWER_FIRE_RATE = 1.5
TOWER_DAMAGE = 12
