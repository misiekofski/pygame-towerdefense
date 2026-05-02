"""Enemy entity. Carries an archetype + armor id (for matchup math), and
follows a list of pixel waypoints. Path can be replaced mid-flight when a
tower placement reshapes the maze. Briefly flashes white when hit.
"""

import math

import pygame

from data.armor import ARMORS
from data.enemies import ARCHETYPES


class Enemy:
    HIT_FLASH_DURATION = 0.06  # seconds — bright white tick on each hit

    def __init__(self, archetype_id, path_pixels):
        spec = ARCHETYPES[archetype_id]
        self.archetype_id = archetype_id
        self.archetype = spec
        self.armor_id = spec.armor
        self.armor = ARMORS[spec.armor]
        self.color = self.armor.color
        self.x, self.y = path_pixels[0]
        self.path = list(path_pixels[1:])
        self.speed = spec.speed
        self.max_hp = spec.hp
        self.hp = spec.hp
        self.bounty = spec.bounty
        self.dead = False
        self.reached_end = False
        self.angle = 0.0
        self.hit_anim = 0.0  # remaining seconds of hit flash

    def take_hit(self, damage):
        """Apply damage and trigger the hit flash."""
        self.hp -= damage
        self.hit_anim = self.HIT_FLASH_DURATION
        if self.hp <= 0:
            self.dead = True

    def set_path(self, path_pixels):
        if len(path_pixels) > 1:
            self.path = list(path_pixels[1:])
        else:
            self.path = []

    def update(self, dt):
        if self.hit_anim > 0:
            self.hit_anim = max(0.0, self.hit_anim - dt)
        if not self.path:
            self.reached_end = True
            return
        tx, ty = self.path[0]
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        step = self.speed * dt
        if dist <= step:
            self.x, self.y = tx, ty
            self.path.pop(0)
            if not self.path:
                self.reached_end = True
        else:
            self.x += dx / dist * step
            self.y += dy / dist * step
            self.angle = math.atan2(dy, dx)

    def draw(self, surf):
        a = self.angle
        p1 = (self.x + math.cos(a) * 14, self.y + math.sin(a) * 14)
        p2 = (self.x + math.cos(a + 2.4) * 12, self.y + math.sin(a + 2.4) * 12)
        p3 = (self.x + math.cos(a - 2.4) * 12, self.y + math.sin(a - 2.4) * 12)
        # Flash white briefly when hit; otherwise draw armor color.
        body_col = (255, 255, 255) if self.hit_anim > 0 else self.color
        pygame.draw.polygon(surf, body_col, (p1, p2, p3))
        pygame.draw.polygon(surf, (255, 255, 255), (p1, p2, p3), 1)
        if self.hp < self.max_hp:
            w = 26
            x = self.x - w / 2
            y = self.y - 20
            pygame.draw.rect(surf, (60, 0, 0), (x, y, w, 4))
            pygame.draw.rect(surf, (0, 255, 80), (x, y, w * self.hp / self.max_hp, 4))
