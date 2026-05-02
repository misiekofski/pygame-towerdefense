# Sci-Fi Tower Defense — Design & Roadmap

Single-player. Minimal geometric graphics. Built around what makes GemTD,
Element TD, and the DotA/SC2-era custom-map TDs hold up for hours.

**Locked decisions** (May 2026): 1-of-3 roll with re-roll · one 24×14 grid with 2–3 selectable obstacle layouts · 10 waves in Phase 1 · soft-lose (lives become a score modifier; runs always reach the summary).

---

## 1. Why GemTD / Element TD / their successors hooked people

Distilled to seven principles:

**Constrained randomness creates stories.** GemTD doesn't let you pick the gem you build — you roll one of N. Each run is a different hand of cards, so each run has a different shape. The game is about *adapting* to randomness, not optimizing a known build. This kills "I already know the optimal opener" syndrome on run two.

**Decisions matter and are spaced apart.** Element TD's element research happens at fixed checkpoints (every 5 rounds). Between checkpoints you play out the consequences of an earlier choice. Choose, play, choose, play. That rhythm is what makes the game feel like more than placing copies of the best tower.

**Player-built mazes turn placement into a puzzle.** When the path is determined by where you build, every tower has a positional meaning beyond DPS. A bad maze leaks even with strong towers; a good maze holds with weak ones. This is the single highest-leverage mechanic in the genre.

**Combination/fusion gives a long-term goal.** "Three identical towers → one stronger tower" gives you something to work toward across many waves, on top of the moment-to-moment placement. Players make plans 5 waves out.

**Type matchups force diversity.** If wave 12 is armored vs. fire and wave 13 is shielded vs. ice, you can't spam one element. You need a portfolio. This kills the dominant-strategy problem.

**Money is a meaningful resource over time.** Interest on unspent gold turns "save vs. spend" into a real decision — every dollar is a small recurring revenue stream.

**Setpiece waves break the rhythm.** Boss waves with abilities (regen, splits on death, fast) reset what "good play" looks like just often enough to keep you alert.

The "send a creep to your opponent" mechanic from those games is multiplayer-only; we adapt the same risk/reward pressure as **voluntary difficulty** ("Send extra creeps for bonus gold").

---

## 2. Target design — what we're building

Three pillars stacked together:

1. **Element research** (from Element TD): you don't have access to all towers. At fixed milestones you pick which elements to unlock from a limited choice. This shapes your run.
2. **Random tower rolls** (from GemTD): when you place a tower you don't pick its element/type — you spend gold and get a random tower from your researched element pool. You then decide where to place it.
3. **Maze pathing** (from GemTD): enemies pathfind through your tower placements. The path is a player-built feature, not a fixed track.

Around those three: armor/element matchups, merging, interest, boss waves, adjacency auras. Plus one global active ability for skill expression.

That's enough complexity for hours of play without exploding scope for a solo project.

---

## 3. Element & tower system

Six elements. Each is a distinct shape + color so they're instantly readable:

| Element | Color  | Shape    | Role                                |
|---------|--------|----------|-------------------------------------|
| Fire    | red    | triangle | high single-target damage           |
| Water   | blue   | circle   | slow / chill                        |
| Earth   | green  | square   | armor break, splash                 |
| Air     | cyan   | diamond  | high attack speed, low damage       |
| Light   | yellow | hexagon  | crit chance, true damage on crit    |
| Dark    | purple | pentagon | DoT (corrosion / curse)             |

**Tiers** (visual signal: outline glow + size):
- **T1** — base shape, dim outline.
- **T2** — bright outline + small inner shape.
- **T3** — pulsing glow, larger size.

**Merging.** Three identical T1 towers → one chosen T2 of that element. T2 → T3 same way. Merging costs no gold but consumes the towers. The merged tower lands in the cell of one of the three (player picks which) — so merging changes the maze, which makes it a *spatial* decision, not just a stat upgrade.

**Hybrid towers** *(stretch goal, Phase 3+)*: three same-tier towers spanning two elements that are all adjacent → merge into a hybrid (Steam = Fire+Water, Mud = Earth+Water, Lightning = Air+Fire, etc.). Adds combinatorial depth without new art.

**Armor / matchup matrix.** Five enemy armor types: light, medium, heavy, energy, organic. Each element does ×0.75–×1.5 vs. each armor type. The matchup chart is shown in the wave preview so the player can plan.

---

## 4. Map & maze

**Grid:** 24×14 (matches the MVP).

**Spawn / exit:** fixed entry on the left edge, fixed exit on the right edge.

**Obstacle layouts:** 2–3 pre-defined patterns of fixed-obstacle tiles on the same grid. The player picks one at run start (or the game cycles through them on each new run). Each layout shifts where the natural choke points are without changing the rules of the game, giving runs visible variety without splitting balance work.

**Pathing:** A* on the 4-connected grid. When you place a tower, the path recomputes. Enemies in flight re-pathfind on placement (so they can't get stuck behind a freshly-placed tower).

**Validity rule:** placement is rejected if it would completely block the path from spawn to exit. The placement preview shows red on illegal cells.

**Why this matters:** swapping fixed waypoints for grid pathing is a small code change that unlocks the entire GemTD-style maze design space. It is the highest-leverage single change we can make.

---

## 5. Economy

| Number               | Value             | Notes                                   |
|----------------------|-------------------|-----------------------------------------|
| Starting gold        | 100               |                                         |
| Lives                | 20                | soft lose: lives become a score modifier |
| Tower roll cost (T1) | 30                | gold in, **1 of 3** offered, you pick one |
| Re-roll cost         | 15                | replace **one** of the three offers     |
| Wave clear bonus     | 25 + 5 × wave#    | paid even if you leaked the wave        |
| Interest             | 5% of bank, capped at +20/wave | rewards saving, capped to prevent snowball |
| Send-extra bonus     | +30 gold          | makes the wave 50% bigger               |
| Enemy bounty         | 3–8 gold          | scales with armor tier                  |

**Soft-lose model.** Lives never end the run. A leak costs 1 life and contributes negatively to the final score. At 0 lives you keep going — the threat shifts from "game over" to "score collapse," which fits the random-roll loop where bad luck shouldn't end a run.

Interest is the engine that turns "save vs. spend" into a real decision. The cap stops snowballing.

---

## 6. Waves & enemies

**20 waves** is the Phase 3+ target. **Phase 1 ships 10 waves, no bosses** — escalating difficulty across single-armor waves designed to exercise the full element × armor matchup matrix. Phase 2 keeps 10 but adds bosses at 5 and 10. Phase 3+ extends to 20.

Phase 1 wave plan (10 waves, no bosses):

| Wave | Composition                                | Goal                          |
|------|--------------------------------------------|-------------------------------|
| 1    | Drones (light armor)                       | Tutorial: place a tower       |
| 2    | Drones (light armor), denser               | Tutorial: place 2–3 towers    |
| 3    | Cruisers (medium armor)                    | Tests medium-armor matchups   |
| 4    | Tanks (heavy armor)                        | Forces armor-break thinking   |
| 5    | Phasers (energy armor, fast)               | First "specialist" wave       |
| 6    | Bio (organic, regen)                       | Tests sustained DPS           |
| 7    | Cruisers + Drones (medium + light)         | Light maze-pressure swarm     |
| 8    | Tanks + Phasers                            | Forces multi-element coverage |
| 9    | Bio (organic, denser)                      | Sustained DPS at scale        |
| 10   | Mixed swarm (all archetypes, low HP each)  | Capstone: stress test         |

Phase 2 swaps wave 5 and 10 for boss variants:

| Waves    | Theme                                               |
|----------|-----------------------------------------------------|
| 1–4      | Tutorial difficulty, single armor type per wave     |
| **5**    | **Boss**: regenerator                               |
| 6–9      | Mixed armor                                         |
| **10**   | **Boss**: splits into 3 children on death           |

Phase 3+ continues to 20 waves with the additional bosses at 15 and 20.

**Enemy archetypes** (geometric: same polygon family, different fill/size):

- **Drone** — small fast triangle, light armor.
- **Cruiser** — medium hexagon, medium armor.
- **Tank** — slow square, heavy armor.
- **Phaser** — fast diamond, energy armor, immune to slow.
- **Bio** — pulsing circle, organic armor, regenerates while not in combat.
- **Boss** — large polygon with one tagged ability.

---

## 7. The decision the player makes every wave

Every wave should force at least one of these. If no decision has weight, the wave is filler and we cut it. Phase availability noted in brackets.

1. **Spend or save?** Roll a tower now, or bank for interest and a future merge? *(Phase 1; deeper in Phase 2 once interest exists)*
2. **Where to build?** Every placement re-shapes the maze. Greedily near the entrance = short engagement time per enemy. Serpentine deeper in = higher fire time per enemy but pulls towers off the kill zone. *(Phase 1)*
3. **Merge or hold?** Three Fire T1s — merge to a T2 now (lose two cells of maze geometry, gain DPS) or hold all three for adjacency auras and maze length? *(Phase 2)*
4. **Re-roll or place?** This Fire tower came up but the upcoming wave is fire-resistant. Re-roll for 15g, or accept and use it as maze filler? *(Phase 2)*
5. **Research path?** At wave 5/10/15, pick 1 of 2 new elements. Each element you don't pick stays locked forever this run. *(Phase 3)*
6. **Send extra?** Confident in your maze? Send a bonus wave for +30g. *(Phase 3)*

Even Phase 1 with only decisions 1 and 2 active is meatier than the current fixed-path MVP, because every placement matters for both DPS *and* maze geometry.

---

## 8. Implementation roadmap

Each phase ends in a fully playable build, so we can stop or pivot at any boundary.

### Phase 1 — Foundations *(replaces current MVP)*

End state: GemTD-style maze + 1-of-3 tower offers + element matchups across 10 waves with soft lose. A complete run from wave 1 through wave 10 produces a final score.

- Replace fixed-waypoint path with **grid + A* pathfinding**.
- Recompute path on every tower place; reject placements that would block the only path.
- Implement **6 elements** with distinct colors/shapes (T1 only).
- Implement the **armor × element matchup table** (5 armor × 6 elements).
- **1-of-3 offer UI**: at the bottom of the screen, three card slots show offered towers. Click a card → tower follows the cursor as a placement preview → click a valid cell to commit → 30g spent → new tower rolled into that slot.
- **Re-roll**: click a card's small re-roll button (15g) to replace just that one offer.
- **2–3 obstacle layouts** — pick at run start, hot-key to cycle.
- **Wave preview** widget — next 3 waves' armor types + count + recommended elements.
- **Soft lose** + **run summary** screen at end of wave 10 (lives × 100 + waves × 50 + banked gold).
- Implement the 10-wave Phase 1 plan from §6.

### Phase 2 — Strategic depth

- **Tier-up merging**: select 3 same-element towers → choose which cell becomes the merged T2 → other two are removed. T2 → T3 same way.
- **Interest** on banked gold (cap +20/wave).
- **Boss waves** every 5 waves with one ability each (regen, splits, immune-to-slow).
- **Re-roll button** (15g) on the offered tower.
- Expand to 15 waves with mixed-armor waves.

### Phase 3 — Player expression

- **Adjacency auras**: same-element towers next to each other get +10% to one stat (different stat per element — Fire boosts damage, Air boosts attack speed, etc.).
- **Element research milestones**: at waves 5, 10, 15, choose 1 of 2 elements to unlock. Reduce starting elements to 2.
- **Send-extra button** at start of each wave (+30g, +50% spawn rate).
- One **global active ability** with a long cooldown — e.g. "Singularity": pulls all on-screen enemies toward a clicked point and stuns them 1s. ~2-min cooldown.
- Expand to 20 waves with the structure from §6.

### Phase 4 — Polish & content

- **Run summary** screen (gold spent, towers built, elements rolled, time per wave, leaks).
- **Score**: `lives × 100 + waves × 50 + banked_gold`.
- **Hybrid towers** (Phase 3 stretch goal — see §3).
- **Sound + screen shake + small particle bursts** on hit, kill, merge.
- **Seeded runs** — same seed → same roll order, for sharing/competing.
- Optional **meta-progression**: clearing a run unlocks a starting bonus for next run (extra element, +25 starting gold, etc.).

---

## 9. Settled decisions

| # | Decision        | Choice                                                    |
|---|-----------------|-----------------------------------------------------------|
| 1 | Roll model      | **1-of-3 offer with per-card re-roll (15g)**              |
| 2 | Map variety     | **2–3 obstacle layouts on the same 24×14 grid**           |
| 3 | Phase 1 length  | **10 waves**                                              |
| 4 | Lose condition  | **Soft lose** — lives become a score modifier; runs always reach the summary |

---

## 10. What's explicitly out of scope for v1

- Multiplayer of any kind.
- Persistent saves between sessions (in-run only).
- Networking, leaderboards, online seed-sharing — though seeded runs leave the door open.
- Sprite art / animations beyond geometric primitives.
- A title screen or settings menu (Phase 4 polish).
- Localization.

---

## 11. Phase 1 build order

Tackle in this sequence — riskiest piece first, UI last:

1. **A\* pathfinding + maze validation.** Replace the fixed waypoint list with a grid graph; reject placements that would fully block the path. This is the foundation for everything else and the most likely thing to surprise us.
2. **Obstacle layouts.** Define 2–3 layouts as data. Add a hot-key (or run-start picker) to switch.
3. **6 elements + armor matchup matrix.** Define data tables and refactor `Tower` so the element drives color, shape, damage profile, and matchup multiplier.
4. **1-of-3 offer system.** Replace the "click empty cell to build" model with three card slots, click-to-arm, place-to-commit. Add per-card re-roll.
5. **Wave preview widget.** Show the next 3 waves' armor mix and counts.
6. **10-wave Phase 1 wave plan.** Rebuild the wave list per §6.
7. **Soft-lose + run summary screen.** Score formula, end-of-wave-10 modal.
8. **Playtest.** 3+ full runs. Tune numbers before touching Phase 2.

Move to Phase 2 only once Phase 1 feels good for ≥3 consecutive plays.
