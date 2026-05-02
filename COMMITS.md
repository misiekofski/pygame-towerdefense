# Commit log

Each entry summarizes a self-contained change. Newest first.

---

## Commit 7 — `polish: range preview when armed + redesign Open Approach`

**Behavior change:** when a card is armed and the cursor is over a valid grid cell, the offered tower's range circle is shown in the element's color so you can see how far it'll reach before committing. Layout 1 renamed to "Open Approach" and redesigned: three staggered partial walls now force a real zigzag (path 32 cells with three valleys instead of the previous near-straight 25-cell line).

**Modified**
- `data/layouts.py` — renamed "Open Field" → "Open Approach"; rebuilt obstacles so each wall blocks the row the previous wall pushed the path into.
- `game.py` — `_draw_armed_preview` now draws a translucent range circle in the element's color before the tile-validity rectangle and shape preview.

**Smoke test:** Open Approach path y-trajectory is `[3,4,5,5,5,5,5,5,6,7,7,7,6,6,6,6,6,6,6,6,6,6,6,7,7,7,6,5,5,5,5,5]` — descends, stays low, dips again, recovers to exit.

---

## Commit 6 — `feat: 10-wave plan + soft lose + run summary`

**Behavior change:** wave list expanded to the 10-wave Phase 1 plan from DESIGN.md §6 (drones → cruisers → tanks → phasers → bio → mixed → swarm capstone). Soft-lose model: lives can drop to 0 (and below internally) but the run continues; the only end-state is the summary modal after wave 10. Leaks tracked across the run.

**Added**
- `ui/summary.py` — `draw_summary(...)` plus `compute_score(lives, waves, money) = max(0,lives)*100 + waves*50 + money`. Shows breakdown per row + tower-mix-by-element.

**Modified**
- `data/waves.py` — 10 waves with mixed-armor capstone (wave 10).
- `game.py` — `run_complete` flag replaces `game_over`/`victory`. Lives floor to 0 visually but stay tracked; `leaks` counter incremented on every escape. Summary modal drawn when `run_complete`. HUD shows lives + leaks. R key restarts at any time (not only on game-over).

**Smoke test:** placed 12 towers across 5 elements; ran all 10 waves to completion; summary modal drew cleanly. Soft-lose case (lives=-50) capped score's lives component at 0 as expected.

---

## Commit 5 — `feat: wave preview widget`

**Behavior change:** a 40px strip at the top of the screen shows the next 3 waves — wave number, archetype name + count, and a color-coded armor pill so the player can plan element matchups in advance.

**Added**
- `ui/preview.py` — `draw_wave_preview(...)` and `PREVIEW_HEIGHT`.

**Modified**
- `config.py` — added `GAME_TOP=40`; HEIGHT computed as `GAME_TOP + 14×TILE + HUD_HEIGHT = 760`.
- `grid.py` — `tile_center` and `tile_from_pixel` apply the GAME_TOP offset.
- `game.py` — grid/obstacle/path drawing offset by GAME_TOP; click handling accounts for the new top strip; preview drawn last so it stays on top.

**Smoke test:** placed 5 towers via card-arm flow at the offset coordinates; wave 1 ran without errors.

---

## Commit 4 — `feat: 1-of-3 offer system with re-roll`

**Behavior change:** placement is now mediated by 3 offer cards in the HUD. Click a card to arm; click a valid grid cell to commit (30g) and the slot rerolls. Each card has its own reroll button (15g). Right-click or Escape cancels an armed card.

**Added**
- `ui/__init__.py`, `ui/cards.py` — card geometry + rendering. Exports `card_rect(idx)`, `reroll_rect(idx)`, `draw_cards(...)`.

**Modified**
- `config.py` — bumped HEIGHT to 720, HUD_HEIGHT to 160. Added `REROLL_COST=15`, `TOWER_COST=30`. STARTING_MONEY = 100.
- `game.py` — three-offer state, armed_idx, two-phase click flow (arm → place), armed preview at the cursor showing the element shape and validity color.

**Smoke test:** rerolled card 0 (-15g), armed card 1 → placed fire tower at (4,4) (-30g), card 1 auto-rerolled, right-click cancelled an arm. Wave 1 ran without errors.

---

## Commit 3 — `feat: 6 elements + 5 armor types + matchup matrix`

**Behavior change:** towers now have an element (Fire/Water/Earth/Air/Light/Dark) with distinct shape, color, and stats. Enemies have an armor type (Light/Medium/Heavy/Energy/Organic). Damage on hit is multiplied by the element-vs-armor matchup (×0.75 to ×1.5). Placement rolls a random element.

**Added**
- `data/elements.py` — 6 element specs.
- `data/armor.py` — 5 armor types.
- `data/matchups.py` — multiplier matrix.
- `data/enemies.py` — 5 archetypes (Drone, Cruiser, Tank, Phaser, Bio).

**Modified**
- `tower.py` — element-driven; renders the element's shape (triangle, circle, square, diamond, hexagon, pentagon).
- `enemy.py` — uses archetype id; bounty per archetype.
- `data/waves.py` — new schema: list of spawn-groups.
- `game.py` — random element on placement; matchup applied; wave clear bonus scales with wave number.

**Smoke test:** placed 5 random-element towers, ran wave 1 to completion with no leaks.

---

## Commit 2 — `feat: 2-3 obstacle layouts with hot-key cycle`

**Behavior change:** at run start (before any towers placed and no wave active) you can press **L** to cycle through three layouts. Each layout sets the obstacle tiles, spawn cell, and exit cell.

**Added**
- `data/layouts.py` — three layouts (Open Field, Pillars, Zigzag) as frozen dataclasses.

**Modified**
- `game.py` — Game tracks `layout_index`; `reset()` applies it; `cycle_layout()` advances and re-resets. Layout name + `[L] cycle` hint shown in HUD; hint dims once a tower is placed or a wave starts. Obstacles drawn as dark blocks distinct from path tiles.

**Smoke test:** all three layouts load with expected paths (26 / 30 / 44 cells); cycling correctly rejected after placement or during a wave.

---

## Commit 1 — `feat: A* pathfinding + maze validation`

**Behavior change:** enemies now follow a dynamic A*-computed path instead of fixed waypoints. Tower placements that would block the only route from spawn to exit are rejected. When a tower is placed mid-wave, live enemies re-route automatically.

**Modified**

- `grid.py` — replaced fixed-waypoint constants with `find_path()` (A*), `tile_from_pixel`, `in_bounds`, `path_to_pixels`. Spawn/exit are configurable per Game instance via `DEFAULT_SPAWN_CELL` / `DEFAULT_EXIT_CELL`.
- `enemy.py` — `Enemy` now takes a path on construction and exposes `set_path()` for mid-flight re-routing.
- `game.py` — adds `_blocked_set`, `_recompute_path`, `_path_for_enemy`, `_on_placement_changed`. Path is recomputed on every placement; live enemies re-pathed. Visualization tints path tiles light-blue and shows spawn (green) / exit (red) markers.

**Smoke test:** built a 13-cell wall to verify length grows as the path detours (26 → 42 cells) and the cell that would fully seal the route was correctly rejected.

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
