"""Top-level Game class.

Phase 1 + polish pass (Commit 8):
  - Soft-lose model + run summary.
  - 1-of-3 offer cards with re-roll.
  - Right-click on a placed tower sells it (50% refund, anytime).
  - F key cycles speed 1x / 2x / 3x.
  - P key toggles pause.
  - Wave-clear popups float up and fade.
"""

import random

import pygame

from config import (
    WIDTH, HEIGHT, TILE, HUD_HEIGHT, GAME_TOP, FPS,
    GRID_W, GRID_H,
    STARTING_LIVES, STARTING_MONEY, TOWER_COST, REROLL_COST, WAVE_CLEAR_BONUS,
)
from colors import (
    BG, GRID_COL, HUD_BG, HUD_TEXT,
    NEON_BLUE, NEON_GREEN, RED, DIM, PANEL, NEON_YELLOW,
)
from grid import (
    DEFAULT_SPAWN_CELL, DEFAULT_EXIT_CELL,
    tile_center, tile_from_pixel, find_path, path_to_pixels, in_bounds,
)
from tower import Tower
from enemy import Enemy
from data.waves import WAVES
from data.layouts import LAYOUTS, get as get_layout
from data.elements import ELEMENT_IDS, ELEMENTS
from ui.cards import draw_cards, card_rect, reroll_rect, _draw_shape
from ui.preview import draw_wave_preview
from ui.summary import draw_summary


SPEED_OPTIONS = (1.0, 2.0, 3.0)
SELL_REFUND_FRACTION = 0.5  # 50% refund when selling a tower


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Sci-Fi Tower Defense")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 14)
        self.font_big = pygame.font.SysFont("Arial", 36, bold=True)
        self.layout_index = 0
        self.reset()

    def reset(self):
        self.towers = []
        self.enemies = []
        self.lives = STARTING_LIVES
        self.leaks = 0
        self.money = STARTING_MONEY
        self.wave_index = -1
        self.wave_active = False
        self.spawn_queue = []
        self.spawn_timer = 0.0
        self.run_complete = False
        self.offers = [self._roll_offer() for _ in range(3)]
        self.armed_idx = None
        self.speed_mult = 1.0
        self.paused = False
        self.popups = []  # list of [text, color, x, y, life, max_life]
        layout = get_layout(self.layout_index)
        self.layout = layout
        self.spawn_cell = layout.spawn_cell
        self.exit_cell = layout.exit_cell
        self.obstacles = set(layout.obstacles)
        self.current_path_cells = None
        self.current_path_pixels = None
        self._recompute_path()

    def _roll_offer(self):
        return random.choice(ELEMENT_IDS)

    def cycle_layout(self):
        if self.wave_active or self.towers or self.wave_index >= 0:
            return False
        self.layout_index = (self.layout_index + 1) % len(LAYOUTS)
        self.reset()
        return True

    def cycle_speed(self):
        i = SPEED_OPTIONS.index(self.speed_mult) if self.speed_mult in SPEED_OPTIONS else 0
        self.speed_mult = SPEED_OPTIONS[(i + 1) % len(SPEED_OPTIONS)]

    def toggle_pause(self):
        self.paused = not self.paused

    def _add_popup(self, text, color, x, y, life=1.4):
        self.popups.append([text, color, float(x), float(y), life, life])

    def _blocked_set(self, extra=None):
        b = set(self.obstacles)
        for t in self.towers:
            b.add((t.tx, t.ty))
        if extra:
            for c in extra:
                b.add(c)
        return b

    def _recompute_path(self):
        cells = find_path(self.spawn_cell, self.exit_cell, self._blocked_set(), GRID_W, GRID_H)
        self.current_path_cells = cells
        if cells is None:
            self.current_path_pixels = None
            return
        pixels = path_to_pixels(cells)
        ex_y = tile_center(*self.exit_cell)[1]
        pixels.append((WIDTH + TILE // 2, ex_y))
        self.current_path_pixels = pixels

    def _path_for_enemy(self, e):
        cur_tile = tile_from_pixel(e.x, e.y)
        if not in_bounds(cur_tile[0], cur_tile[1], GRID_W, GRID_H):
            cur_tile = self.spawn_cell
        cells = find_path(cur_tile, self.exit_cell, self._blocked_set(), GRID_W, GRID_H)
        if cells is None:
            return None
        pixels = path_to_pixels(cells)
        ex_y = tile_center(*self.exit_cell)[1]
        pixels.append((WIDTH + TILE // 2, ex_y))
        return pixels

    def start_next_wave(self):
        if self.wave_active or self.run_complete:
            return
        if self.wave_index + 1 >= len(WAVES):
            return
        self.wave_index += 1
        groups = WAVES[self.wave_index]
        self.spawn_queue = [list(g) for g in groups]
        self.spawn_timer = 0.0
        self.wave_active = True

    def can_place(self, tx, ty):
        if not in_bounds(tx, ty, GRID_W, GRID_H):
            return False
        if (tx, ty) == self.spawn_cell or (tx, ty) == self.exit_cell:
            return False
        if (tx, ty) in self.obstacles:
            return False
        for t in self.towers:
            if t.tx == tx and t.ty == ty:
                return False
        for e in self.enemies:
            if tile_from_pixel(e.x, e.y) == (tx, ty):
                return False
        blocked = self._blocked_set(extra=[(tx, ty)])
        if find_path(self.spawn_cell, self.exit_cell, blocked, GRID_W, GRID_H) is None:
            return False
        return True

    def start_button_rect(self):
        return pygame.Rect(WIDTH - 180, HEIGHT - HUD_HEIGHT + 60, 160, 70)

    def _try_sell_at(self, mx, my):
        """Right-click on a placed tower sells it (50% refund). Returns True if
        a tower was sold so the caller can stop processing the click."""
        if my < GAME_TOP or my >= HEIGHT - HUD_HEIGHT:
            return False
        tx, ty = tile_from_pixel(mx, my)
        for i, t in enumerate(self.towers):
            if t.tx == tx and t.ty == ty:
                refund = int(TOWER_COST * SELL_REFUND_FRACTION)
                self.money += refund
                cx, cy = t.x, t.y
                self.towers.pop(i)
                self._on_placement_changed()
                self._add_popup(f"+{refund}", NEON_YELLOW, cx, cy, life=0.9)
                return True
        return False

    def handle_click(self, mx, my, button=1):
        if self.run_complete:
            return
        if button == 3:
            # Right-click: cancel armed first, otherwise sell.
            if self.armed_idx is not None:
                self.armed_idx = None
                return
            self._try_sell_at(mx, my)
            return
        if self.start_button_rect().collidepoint(mx, my):
            self.armed_idx = None
            self.start_next_wave()
            return
        if my >= HEIGHT - HUD_HEIGHT:
            for i in range(3):
                if reroll_rect(i).collidepoint(mx, my):
                    if self.money >= REROLL_COST and self.offers[i] is not None:
                        self.money -= REROLL_COST
                        self.offers[i] = self._roll_offer()
                        if self.armed_idx == i:
                            self.armed_idx = None
                    return
            for i in range(3):
                if card_rect(i).collidepoint(mx, my):
                    if self.offers[i] is None:
                        return
                    if self.money < TOWER_COST:
                        return
                    self.armed_idx = None if self.armed_idx == i else i
                    return
            return
        if my < GAME_TOP:
            return
        if self.armed_idx is None:
            return
        tx, ty = tile_from_pixel(mx, my)
        if self.can_place(tx, ty) and self.money >= TOWER_COST:
            element_id = self.offers[self.armed_idx]
            self.towers.append(Tower(tx, ty, element_id))
            self.money -= TOWER_COST
            self.offers[self.armed_idx] = self._roll_offer()
            self.armed_idx = None
            self._on_placement_changed()

    def _on_placement_changed(self):
        self._recompute_path()
        for e in self.enemies:
            new_path = self._path_for_enemy(e)
            if new_path is not None:
                e.set_path(new_path)

    def _update_popups(self, dt):
        for p in self.popups:
            p[3] -= 35 * dt  # rise
            p[4] -= dt
        self.popups = [p for p in self.popups if p[4] > 0]

    def update(self, dt):
        if self.run_complete:
            return
        self._update_popups(dt)
        if self.wave_active and self.spawn_queue and self.current_path_pixels is not None:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                arch_id, remaining, interval = self.spawn_queue[0]
                self.enemies.append(Enemy(arch_id, self.current_path_pixels))
                remaining -= 1
                if remaining <= 0:
                    self.spawn_queue.pop(0)
                else:
                    self.spawn_queue[0][1] = remaining
                self.spawn_timer = interval

        for e in self.enemies:
            e.update(dt)
            if e.reached_end:
                self.lives -= 1
                self.leaks += 1
        for t in self.towers:
            t.update(dt, self.enemies)
        for e in self.enemies:
            if e.dead:
                self.money += e.bounty
        self.enemies = [e for e in self.enemies if not e.dead and not e.reached_end]

        if self.wave_active and not self.spawn_queue and not self.enemies:
            self.wave_active = False
            bonus = WAVE_CLEAR_BONUS + 5 * (self.wave_index + 1)
            self.money += bonus
            self._add_popup(f"WAVE {self.wave_index + 1} CLEAR  +{bonus}c",
                            NEON_GREEN, WIDTH // 2, GAME_TOP + 80, life=1.8)
            if self.wave_index >= len(WAVES) - 1:
                self.run_complete = True

    # ----- Draw -----
    def draw_grid(self, surf):
        surf.fill(BG)
        for x in range(GRID_W + 1):
            pygame.draw.line(surf, GRID_COL,
                             (x * TILE, GAME_TOP),
                             (x * TILE, HEIGHT - HUD_HEIGHT))
        for y in range(GRID_H + 1):
            pygame.draw.line(surf, GRID_COL,
                             (0, GAME_TOP + y * TILE),
                             (WIDTH, GAME_TOP + y * TILE))

    def draw_obstacles(self, surf):
        for (tx, ty) in self.obstacles:
            rect = pygame.Rect(tx * TILE + 2, GAME_TOP + ty * TILE + 2, TILE - 4, TILE - 4)
            pygame.draw.rect(surf, (35, 45, 80), rect)
            pygame.draw.rect(surf, (70, 90, 140), rect, 1)

    def draw_path(self, surf):
        if self.current_path_cells is not None:
            for (tx, ty) in self.current_path_cells:
                if (tx, ty) == self.spawn_cell or (tx, ty) == self.exit_cell:
                    continue
                tile_rect = pygame.Surface((TILE - 4, TILE - 4), pygame.SRCALPHA)
                tile_rect.fill((90, 200, 255, 36))
                surf.blit(tile_rect, (tx * TILE + 2, GAME_TOP + ty * TILE + 2))
        sx, sy = tile_center(*self.spawn_cell)
        pygame.draw.circle(surf, NEON_GREEN, (sx, sy), 12, 2)
        ex, ey = tile_center(*self.exit_cell)
        pygame.draw.circle(surf, RED, (ex, ey), 12, 2)
        if self.current_path_cells is None:
            warn = self.font.render("NO PATH - REMOVE A TOWER", True, RED)
            surf.blit(warn, (WIDTH // 2 - warn.get_width() // 2, GAME_TOP + 8))

    def draw_hud(self, surf):
        pygame.draw.rect(surf, HUD_BG, (0, HEIGHT - HUD_HEIGHT, WIDTH, HUD_HEIGHT))
        pygame.draw.line(surf, NEON_BLUE,
                         (0, HEIGHT - HUD_HEIGHT), (WIDTH, HEIGHT - HUD_HEIGHT), 1)
        live_display = max(0, self.lives)
        info = [
            f"LIVES: {live_display}",
            f"CREDITS: {self.money}",
            f"WAVE: {max(0, self.wave_index + 1)} / {len(WAVES)}",
            f"TOWERS: {len(self.towers)}",
            f"LEAKS: {self.leaks}",
            f"SPEED: {int(self.speed_mult)}x",
        ]
        x = 16
        for s in info:
            label = self.font.render(s, True, HUD_TEXT)
            surf.blit(label, (x, HEIGHT - HUD_HEIGHT + 8))
            x += label.get_width() + 22

        layout_label = f"LAYOUT: {self.layout.name}"
        can_cycle = (not self.wave_active and not self.towers and self.wave_index < 0)
        if can_cycle:
            layout_label += "  [L] cycle"
        ll = self.font_small.render(layout_label, True, HUD_TEXT if can_cycle else DIM)
        surf.blit(ll, (WIDTH - ll.get_width() - 16, HEIGHT - HUD_HEIGHT + 12))

        # Hotkey hint, second line of HUD top-right
        hint = self.font_small.render("[F] speed   [P] pause   [right-click] sell tower",
                                       True, DIM)
        surf.blit(hint, (WIDTH - hint.get_width() - 16, HEIGHT - HUD_HEIGHT + 32))

        draw_cards(surf, self.offers, self.money, self.armed_idx,
                   self.font, self.font_small)

        btn = self.start_button_rect()
        active = (not self.wave_active and not self.run_complete
                  and self.wave_index + 1 < len(WAVES))
        col = NEON_GREEN if active else DIM
        pygame.draw.rect(surf, PANEL, btn)
        pygame.draw.rect(surf, col, btn, 2)
        if self.run_complete:
            text = "DONE"
        elif self.wave_active:
            text = "WAVE ACTIVE"
        else:
            text = "START WAVE"
        t = self.font.render(text, True, col)
        surf.blit(t, (btn.x + (btn.w - t.get_width()) // 2,
                      btn.y + (btn.h - t.get_height()) // 2))

    def _draw_armed_preview(self, surf, mx, my):
        if self.armed_idx is None:
            return
        if my >= HEIGHT - HUD_HEIGHT or my < GAME_TOP:
            return
        tx, ty = tile_from_pixel(mx, my)
        if not in_bounds(tx, ty, GRID_W, GRID_H):
            return
        elem = ELEMENTS[self.offers[self.armed_idx]]
        cx, cy = tile_center(tx, ty)
        r = int(elem.rng)
        rs = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(rs, (*elem.color, 30), (r, r), r)
        pygame.draw.circle(rs, (*elem.color, 160), (r, r), r, 1)
        surf.blit(rs, (cx - r, cy - r))
        col = NEON_GREEN if self.can_place(tx, ty) else RED
        pygame.draw.rect(surf, col,
                         (tx * TILE, GAME_TOP + ty * TILE, TILE, TILE), 3)
        _draw_shape(surf, elem.shape, elem.color, cx, cy, size=14)

    def _draw_popups(self, surf):
        for text, color, x, y, life, max_life in self.popups:
            # Fade in at the very start, fade out near the end.
            alpha = 1.0
            if life < 0.4:
                alpha = max(0.0, life / 0.4)
            ts = self.font.render(text, True, color)
            ts.set_alpha(int(alpha * 255))
            surf.blit(ts, (int(x - ts.get_width() / 2), int(y - ts.get_height() / 2)))

    def _draw_pause_overlay(self, surf):
        overlay = pygame.Surface((WIDTH, HEIGHT - HUD_HEIGHT - GAME_TOP), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 90))
        surf.blit(overlay, (0, GAME_TOP))
        msg = self.font_big.render("PAUSED", True, HUD_TEXT)
        sub = self.font_small.render("Press P to resume", True, DIM)
        cx = WIDTH // 2
        cy = GAME_TOP + (HEIGHT - HUD_HEIGHT - GAME_TOP) // 2
        surf.blit(msg, (cx - msg.get_width() // 2, cy - 22))
        surf.blit(sub, (cx - sub.get_width() // 2, cy + 22))

    def draw(self):
        self.draw_grid(self.screen)
        self.draw_obstacles(self.screen)
        self.draw_path(self.screen)

        mx, my = pygame.mouse.get_pos()
        if self.armed_idx is None and GAME_TOP <= my < HEIGHT - HUD_HEIGHT:
            tx, ty = tile_from_pixel(mx, my)
            hover_tower = None
            for t in self.towers:
                if t.tx == tx and t.ty == ty:
                    hover_tower = t
                    break
            if hover_tower is not None:
                hover_tower.draw(self.screen, show_range=True)

        for t in self.towers:
            t.draw(self.screen)
        for e in self.enemies:
            e.draw(self.screen)

        self._draw_armed_preview(self.screen, mx, my)
        self._draw_popups(self.screen)

        draw_wave_preview(self.screen, WAVES, self.wave_index, self.wave_active,
                          self.font_small)

        self.draw_hud(self.screen)

        if self.paused and not self.run_complete:
            self._draw_pause_overlay(self.screen)

        if self.run_complete:
            waves_completed = self.wave_index + 1
            draw_summary(
                self.screen, self.font_big, self.font, self.font_small,
                lives=self.lives, waves_completed=waves_completed,
                total_waves=len(WAVES), money=self.money,
                towers=self.towers, leaks=self.leaks,
            )

        pygame.display.flip()

    def run(self):
        while True:
            raw_dt = self.clock.tick(FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self.armed_idx is not None:
                            self.armed_idx = None
                        else:
                            pygame.quit()
                            return
                    if event.key == pygame.K_SPACE:
                        self.start_next_wave()
                    if event.key == pygame.K_r:
                        self.reset()
                    if event.key == pygame.K_l:
                        self.cycle_layout()
                    if event.key == pygame.K_f:
                        self.cycle_speed()
                    if event.key == pygame.K_p:
                        self.toggle_pause()
                if event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(*event.pos, button=event.button)
            if not self.paused:
                self.update(raw_dt * self.speed_mult)
            self.draw()
