# Commit log

Each entry summarizes a self-contained change you can record as a git commit
when you're ready (e.g. once you've run `git init` on Windows). Newest first.

---

## Commit 0 — `refactor: split main.py into modules`

**Date:** 2026-05-02
**Behavior change:** none. Game plays identically to the previous single-file MVP.

**Added files**

- `config.py` — tunable constants (display, economy, tower defaults).
- `colors.py` — palette.
- `grid.py` — tile math + fixed waypoint data. Pure functions, no pygame.
- `tower.py` — `Tower` class.
- `enemy.py` — `Enemy` class.
- `game.py` — `Game` class (loop, state, dispatch).
- `data/__init__.py`
- `data/waves.py` — wave templates.
- `.gitignore` — Python build artifacts, IDE, OS junk.

**Modified files**

- `main.py` — collapsed from ~330 lines to ~30 lines; now imports `Game`
  and runs it.

**Why this split:** sets up the architecture for later commits.
`config.py` is the single source of tunable numbers. `data/` will grow
to hold elements, armor, matchups, layouts. `tower.py` / `enemy.py` keep
entity logic isolated. `grid.py` is kept pygame-free so pathfinding (next
commit) can be unit-tested without a display.
