"""Tunable constants. All gameplay numbers live here; tweak to rebalance."""

# --- Display / window ---
WIDTH = 960
HEIGHT = 640
TILE = 40
HUD_HEIGHT = 80
FPS = 60

# Derived grid dimensions (tiles)
GRID_W = WIDTH // TILE
GRID_H = (HEIGHT - HUD_HEIGHT) // TILE

# --- Economy ---
STARTING_LIVES = 20
STARTING_MONEY = 150
TOWER_COST = 50
ENEMY_BOUNTY = 5
WAVE_CLEAR_BONUS = 25

# --- Tower defaults (will be replaced by per-element data in Phase 1.3) ---
TOWER_RANGE = 130
TOWER_FIRE_RATE = 1.5  # shots per second
TOWER_DAMAGE = 12
