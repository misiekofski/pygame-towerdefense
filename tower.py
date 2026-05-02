"""Tower entity. Element-driven: shape, color, and stats come from data/elements.py.

Damage on hit is multiplied by the element-vs-armor matchup. Killing shots
draw a fatter, longer-lasting laser flash so kills feel weighty.
"""

import math

import pygame

from config import TOWER_COST
from colors import NEON_YELLOW
from grid import tile_center
from data.elements import ELEMENTS
from data.matchups import multiplier


class Tower:
    COST = TOWER_COST

    SHOT_FLASH = 0.08      # normal shot persistence
    KILL_FLASH = 0.18      # kill-shot persistence (longer)
    SHOT_WIDTH = 2
    KILL_WIDTH = 6

    def __init__(self, tx, ty, element_id):
        self.tx, self.ty = tx, ty
        self.x, self.y = tile_center(tx, ty)
        self.element_id = element_id
        spec = ELEMENTS[element_id]
        self.element = spec
        self.range = spec.rng
        self.fire_rate = spec.fire_rate
        self.damage = spec.damage
        self.color = spec.color
        self.shape = spec.shape
        self.cooldown = 0.0
        self.angle = 0.0
        self.shot_anim = 0.0
        self.is_kill_shot = False
        self.last_shot_target = None  # captured at fire time so flash survives target removal
        self.target = None

    def update(self, dt, enemies):
        self.cooldown = max(0.0, self.cooldown - dt)
        self.shot_anim = max(0.0, self.shot_anim - dt)
        if self.shot_anim <= 0:
            self.is_kill_shot = False
            self.last_shot_target = None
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
                mult = multiplier(self.element_id, self.target.armor_id)
                # Capture position before damage in case the target dies and is removed.
                self.last_shot_target = (self.target.x, self.target.y)
                self.target.take_hit(self.damage * mult)
                self.cooldown = 1.0 / self.fire_rate
                if self.target.dead:
                    self.is_kill_shot = True
                    self.shot_anim = self.KILL_FLASH
                else:
                    self.is_kill_shot = False
                    self.shot_anim = self.SHOT_FLASH

    def _shape_points(self, scale=1.0):
        s = 16 * scale
        sh = self.shape
        cx, cy = self.x, self.y
        if sh == "triangle":
            return [(cx, cy - s), (cx + s * 0.95, cy + s * 0.7), (cx - s * 0.95, cy + s * 0.7)]
        if sh == "square":
            return [(cx - s, cy - s), (cx + s, cy - s), (cx + s, cy + s), (cx - s, cy + s)]
        if sh == "diamond":
            return [(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)]
        if sh == "hexagon":
            return [(cx + math.cos(i * math.pi / 3) * s,
                     cy + math.sin(i * math.pi / 3) * s) for i in range(6)]
        if sh == "pentagon":
            return [(cx + math.cos(-math.pi / 2 + i * 2 * math.pi / 5) * s,
                     cy + math.sin(-math.pi / 2 + i * 2 * math.pi / 5) * s) for i in range(5)]
        return None

    def draw(self, surf, show_range=False):
        if show_range:
            r = int(self.range)
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, 30), (r, r), r)
            pygame.draw.circle(s, (*self.color, 140), (r, r), r, 1)
            surf.blit(s, (self.x - r, self.y - r))

        if self.shape == "circle":
            pygame.draw.circle(surf, (40, 60, 100), (self.x, self.y), 16)
            pygame.draw.circle(surf, self.color, (self.x, self.y), 16, 2)
        else:
            pts = self._shape_points()
            pygame.draw.polygon(surf, (40, 60, 100), pts)
            pygame.draw.polygon(surf, self.color, pts, 2)

        bx = self.x + math.cos(self.angle) * 18
        by = self.y + math.sin(self.angle) * 18
        pygame.draw.line(surf, self.color, (self.x, self.y), (bx, by), 4)

        # Laser flash. Use captured last_shot_target so it survives removal.
        if self.shot_anim > 0 and self.last_shot_target is not None:
            width = self.KILL_WIDTH if self.is_kill_shot else self.SHOT_WIDTH
            pygame.draw.line(surf, NEON_YELLOW, (bx, by), self.last_shot_target, width)
