"""Top-level Game class: state, loop, dispatch.

Owns the screen, the entities, the wave controller, and the HUD. Methods
roughly group as: state mutation (start_next_wave, handle_click, update),
rendering (draw_*), and the run() loop.
"""

import pygame

from config import (
    WIDTH, HEIGHT, TILE, HUD_HEIGHT, FPS,
    GRID_W, GRID_H,
    STARTING_LIVES, STARTING_MONEY, ENEMY_BOUNTY, WAVE_CLEAR_BONUS,
)
from colors import (
    BG, GRID_COL, PATH_COL, PATH_EDGE, HUD_BG, HUD_TEXT,
    NEON_BLUE, NEON_GREEN, RED, DIM, PANEL,
)
from grid import PATH_POINTS, PATH_TILES_SET
from tower import Tower
from enemy import Enemy
from data.waves import WAVES


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Sci-Fi Tower Defense")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_big = pygame.font.SysFont("Arial", 36, bold=True)
        self.reset()

    def reset(self):
        self.towers = []
        self.enemies = []
        self.lives = STARTING_LIVES
        self.money = STARTING_MONEY
        self.wave_index = -1
        self.wave_active = False
        self.spawn_left = 0
        self.spawn_timer = 0.0
        self.spawn_interval = 0.8
        self.current_wave_template = None
        self.game_over = False
        self.victory = False

    # ----- Wave control -----
    def start_next_wave(self):
        if self.wave_active or self.game_over or self.victory:
            return
        if self.wave_index + 1 >= len(WAVES):
            return
        self.wave_index += 1
        count, hp, speed, interval, color = WAVES[self.wave_index]
        self.spawn_left = count
        self.spawn_interval = interval
        self.spawn_timer = 0.0
        self.current_wave_template = (hp, speed, color)
        self.wave_active = True

    # ----- Placement -----
    def can_place(self, tx, ty):
        if not (0 <= tx < GRID_W and 0 <= ty < GRID_H):
            return False
        if (tx, ty) in PATH_TILES_SET:
            return False
        for t in self.towers:
            if t.tx == tx and t.ty == ty:
                return False
        return True

    def start_button_rect(self):
        return pygame.Rect(WIDTH - 180, HEIGHT - HUD_HEIGHT + 20, 160, 40)

    def handle_click(self, mx, my):
        if self.start_button_rect().collidepoint(mx, my):
            self.start_next_wave()
            return
        if my >= HEIGHT - HUD_HEIGHT:
            return
        tx, ty = mx // TILE, my // TILE
        if self.can_place(tx, ty) and self.money >= Tower.COST:
            self.towers.append(Tower(tx, ty))
            self.money -= Tower.COST

    # ----- Update -----
    def update(self, dt):
        if self.game_over or self.victory:
            return
        if self.wave_active and self.spawn_left > 0:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                hp, speed, color = self.current_wave_template
                self.enemies.append(Enemy(hp=hp, speed=speed, color=color))
                self.spawn_left -= 1
                self.spawn_timer = self.spawn_interval

        for e in self.enemies:
            e.update(dt)
            if e.reached_end:
                self.lives -= 1
        for t in self.towers:
            t.update(dt, self.enemies)
        for e in self.enemies:
            if e.dead:
                self.money += ENEMY_BOUNTY
        self.enemies = [e for e in self.enemies if not e.dead and not e.reached_end]

        if self.wave_active and self.spawn_left == 0 and not self.enemies:
            self.wave_active = False
            self.money += WAVE_CLEAR_BONUS
            if self.wave_index >= len(WAVES) - 1:
                self.victory = True
        if self.lives <= 0:
            self.lives = 0
            self.game_over = True

    # ----- Draw -----
    def draw_grid(self, surf):
        surf.fill(BG)
        for x in range(GRID_W + 1):
            pygame.draw.line(surf, GRID_COL, (x * TILE, 0), (x * TILE, HEIGHT - HUD_HEIGHT))
        for y in range(GRID_H + 1):
            pygame.draw.line(surf, GRID_COL, (0, y * TILE), (WIDTH, y * TILE))

    def draw_path(self, surf):
        pygame.draw.lines(surf, PATH_COL, False, PATH_POINTS, TILE - 4)
        pygame.draw.lines(surf, PATH_EDGE, False, PATH_POINTS, 2)
        pygame.draw.circle(surf, NEON_GREEN, PATH_POINTS[0], 10, 2)
        pygame.draw.circle(surf, RED, PATH_POINTS[-1], 10, 2)

    def draw_hud(self, surf):
        pygame.draw.rect(surf, HUD_BG, (0, HEIGHT - HUD_HEIGHT, WIDTH, HUD_HEIGHT))
        pygame.draw.line(surf, NEON_BLUE,
                         (0, HEIGHT - HUD_HEIGHT), (WIDTH, HEIGHT - HUD_HEIGHT), 1)
        info = [
            f"LIVES: {self.lives}",
            f"CREDITS: {self.money}",
            f"WAVE: {max(0, self.wave_index + 1)} / {len(WAVES)}",
            f"TOWER COST: {Tower.COST}",
        ]
        x = 16
        for s in info:
            label = self.font.render(s, True, HUD_TEXT)
            surf.blit(label, (x, HEIGHT - HUD_HEIGHT + 30))
            x += label.get_width() + 30

        btn = self.start_button_rect()
        active = (not self.wave_active and not self.game_over and not self.victory
                  and self.wave_index + 1 < len(WAVES))
        col = NEON_GREEN if active else DIM
        pygame.draw.rect(surf, PANEL, btn)
        pygame.draw.rect(surf, col, btn, 2)
        if self.victory:
            text = "VICTORY!"
        elif self.game_over:
            text = "GAME OVER"
        elif self.wave_active:
            text = "WAVE ACTIVE"
        else:
            text = "START WAVE"
        t = self.font.render(text, True, col)
        surf.blit(t, (btn.x + (btn.w - t.get_width()) // 2,
                      btn.y + (btn.h - t.get_height()) // 2))

    def draw(self):
        self.draw_grid(self.screen)
        self.draw_path(self.screen)

        # Hover preview / range display
        mx, my = pygame.mouse.get_pos()
        if my < HEIGHT - HUD_HEIGHT:
            tx, ty = mx // TILE, my // TILE
            if self.can_place(tx, ty):
                col = NEON_BLUE if self.money >= Tower.COST else (140, 70, 70)
                pygame.draw.rect(self.screen, col, (tx * TILE, ty * TILE, TILE, TILE), 2)
            else:
                for t in self.towers:
                    if t.tx == tx and t.ty == ty:
                        t.draw(self.screen, show_range=True)
                        break

        for t in self.towers:
            t.draw(self.screen)
        for e in self.enemies:
            e.draw(self.screen)

        self.draw_hud(self.screen)

        if self.game_over or self.victory:
            msg = "VICTORY!" if self.victory else "GAME OVER"
            color = NEON_GREEN if self.victory else RED
            t = self.font_big.render(msg, True, color)
            sub = self.font.render("Press R to restart, ESC to quit", True, HUD_TEXT)
            self.screen.blit(t, ((WIDTH - t.get_width()) // 2, (HEIGHT - HUD_HEIGHT) // 2 - 40))
            self.screen.blit(sub, ((WIDTH - sub.get_width()) // 2, (HEIGHT - HUD_HEIGHT) // 2 + 4))

        pygame.display.flip()

    # ----- Loop -----
    def run(self):
        while True:
            dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        return
                    if event.key == pygame.K_SPACE:
                        self.start_next_wave()
                    if event.key == pygame.K_r and (self.game_over or self.victory):
                        self.reset()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(*event.pos)
            self.update(dt)
            self.draw()
