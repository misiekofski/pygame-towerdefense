"""Wave templates.

Each wave is a list of spawn-groups; each group is
(archetype_id, count, spawn_interval_seconds).
Multiple groups in one wave spawn sequentially.
"""

# Phase 1 (10 waves, no bosses): drones -> cruisers -> tanks -> phasers -> bio
# -> mixed -> swarm capstone. Designed to exercise the full element x armor
# matchup matrix.
WAVES = [
    # 1 - Drones (light), tutorial
    [("drone", 8, 0.85)],
    # 2 - Drones (light), denser
    [("drone", 12, 0.55)],
    # 3 - Cruisers (medium)
    [("cruiser", 10, 0.75)],
    # 4 - Tanks (heavy)
    [("tank", 8, 0.95)],
    # 5 - Phasers (energy, fast)
    [("phaser", 12, 0.55)],
    # 6 - Bio (organic, regen-flavored)
    [("bio", 10, 0.70)],
    # 7 - Cruisers + Drones (medium + light)
    [("cruiser", 8, 0.65), ("drone", 8, 0.45)],
    # 8 - Tanks + Phasers (heavy + energy)
    [("tank", 5, 1.00), ("phaser", 8, 0.50)],
    # 9 - Bio (organic, denser)
    [("bio", 14, 0.55)],
    # 10 - Mixed swarm capstone
    [("drone", 10, 0.30), ("cruiser", 6, 0.40), ("phaser", 6, 0.40), ("bio", 4, 0.50)],
]
