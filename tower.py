"""Tower entity.

Phase 1.0: single tower archetype, hex base + barrel that rotates to track.
Phase 1.3 will turn this into an element-driven class with multiple shapes
and damage profiles.
"""

import math

import pygame

from config import TOWER_COST, TOWER_RANGE, TOWER_FIRE_RATE, TOWER_DAMAGE
from colors import NEON_BLUE, NEON_YELLOW
from grid import tile_center


class Tower:
    COST = TOWER_COST

    def __init__(self, tx, ty):
        self.tx, self.ty = tx, ty
        self.x, self.y = tile_center(tx, ty)
        self.range = TOWER_RANGE
        self.fire_rate = TOWER_FIRE_RATE
        self.cooldown = 0.0
        self.damage = TOWER_DAMAGE
        self.angle = 0.0
        self.shot_anim = 0.0  # remaining seconds of laser flash
        self.target = None

    def update(self, dt, enemies):
        self.cooldown = max(0.0, self.cooldown - dt)
        self.shot_anim = max(0.0, self.shot_anim - dt)
        # Acquire closest enemy in range
        self.target = None
        best = self.range
        for e in enemies:
            if e.dead or e.reached_end:
                continue
            d = math.hypot(e.x - self.x, e.y - self.y)
            if d <= best:
                best = d
                self.target = e
        if self.target is not None:
            self.angle = math.atan2(self.target.y - self.y, self.target.x - self.x)
            if self.cooldown <= 0.0:
                self.target.hp -= self.damage
                self.cooldown = 1.0 / self.fire_rate
                self.shot_anim = 0.08
                if self.target.hp <= 0:
                    self.target.dead = True

    def draw(self, surf, show_range=False):
        if show_range:
            r = self.range
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (90, 200, 255, 40), (r, r), r)
            pygame.draw.circle(s, (90, 200, 255, 120), (r, r), r, 1)
            surf.blit(s, (self.x - r, self.y - r))
        # Hex base
        pts = [
            (self.x + math.cos(i * math.pi / 3) * 16,
             self.y + math.sin(i * math.pi / 3) * 16)
            for i in range(6)
        ]
        pygame.draw.polygon(surf, (40, 60, 100), pts)
        pygame.draw.polygon(surf, NEON_BLUE, pts, 2)
        # Barrel
        bx = self.x + math.cos(self.angle) * 18
        by = self.y + math.sin(self.angle) * 18
        pygame.draw.line(surf, NEON_BLUE, (self.x, self.y), (bx, by), 4)
        # Laser flash
        if self.shot_anim > 0 and self.target is not None:
            pygame.draw.line(surf, NEON_YELLOW, (bx, by), (self.target.x, self.target.y), 2)
