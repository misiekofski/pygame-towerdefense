"""Enemy entity. Walks PATH_POINTS, drawn as a triangular ship."""

import math

import pygame

from grid import PATH_POINTS


class Enemy:
    def __init__(self, hp, speed, color):
        self.x, self.y = PATH_POINTS[0]
        self.path_idx = 1
        self.speed = speed  # pixels per second
        self.max_hp = hp
        self.hp = hp
        self.color = color
        self.dead = False
        self.reached_end = False
        self.angle = 0.0

    def update(self, dt):
        if self.path_idx >= len(PATH_POINTS):
            self.reached_end = True
            return
        tx, ty = PATH_POINTS[self.path_idx]
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        step = self.speed * dt
        if dist <= step:
            self.x, self.y = tx, ty
            self.path_idx += 1
        else:
            self.x += dx / dist * step
            self.y += dy / dist * step
            self.angle = math.atan2(dy, dx)

    def draw(self, surf):
        a = self.angle
        p1 = (self.x + math.cos(a) * 14, self.y + math.sin(a) * 14)
        p2 = (self.x + math.cos(a + 2.4) * 12, self.y + math.sin(a + 2.4) * 12)
        p3 = (self.x + math.cos(a - 2.4) * 12, self.y + math.sin(a - 2.4) * 12)
        pygame.draw.polygon(surf, self.color, (p1, p2, p3))
        pygame.draw.polygon(surf, (255, 255, 255), (p1, p2, p3), 1)
        if self.hp < self.max_hp:
            w = 26
            x = self.x - w / 2
            y = self.y - 20
            pygame.draw.rect(surf, (60, 0, 0), (x, y, w, 4))
            pygame.draw.rect(surf, (0, 255, 80), (x, y, w * self.hp / self.max_hp, 4))
