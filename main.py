"""Sci-Fi Tower Defense — entry point.

Run: python main.py

Code is split into modules:
    config.py      tunable constants
    colors.py      palette
    grid.py        tile math + path data (A* coming in Phase 1.1)
    tower.py       Tower class
    enemy.py       Enemy class
    game.py        Game class (loop + state)
    data/waves.py  wave templates

Controls
  Left click on an empty grid cell .. place a turret (costs CREDITS)
  Hover an existing turret .......... show its range
  SPACE or "START WAVE" button ...... begin the next wave
  R ................................. restart after game over / victory
  ESC ............................... quit
"""

import sys

from game import Game


if __name__ == "__main__":
    Game().run()
    sys.exit(0)
