"""End-of-run summary screen (soft-lose model).

Score formula:
    score = max(0, lives) * 100 + waves_completed * 50 + banked_gold
"""

import pygame

from config import WIDTH, HEIGHT
from colors import HUD_TEXT, NEON_GREEN, NEON_BLUE, RED, PANEL, DIM
from data.elements import ELEMENTS


def compute_score(lives, waves_completed, money):
    return max(0, lives) * 100 + waves_completed * 50 + money


def draw_summary(surf, font_big, font, font_small,
                 lives, waves_completed, total_waves, money,
                 towers, leaks):
    score = compute_score(lives, waves_completed, money)

    # Translucent dim
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    surf.blit(overlay, (0, 0))

    # Panel centered
    pw, ph = 480, 380
    px = (WIDTH - pw) // 2
    py = (HEIGHT - ph) // 2
    pygame.draw.rect(surf, PANEL, (px, py, pw, ph))
    pygame.draw.rect(surf, NEON_BLUE, (px, py, pw, ph), 2)

    # Title
    title_color = NEON_GREEN if waves_completed == total_waves and lives > 0 else HUD_TEXT
    title = font_big.render("RUN COMPLETE", True, title_color)
    surf.blit(title, (px + (pw - title.get_width()) // 2, py + 20))

    # Final score
    score_label = font_big.render(f"SCORE: {score}", True, NEON_BLUE)
    surf.blit(score_label, (px + (pw - score_label.get_width()) // 2, py + 70))

    # Breakdown
    rows = [
        ("Waves cleared", f"{waves_completed} / {total_waves}", waves_completed * 50),
        ("Lives remaining", f"{max(0, lives)}", max(0, lives) * 100),
        ("Credits banked", f"{money}", money),
        ("Leaks", f"{leaks}", None),
    ]
    y = py + 140
    for label, value, contrib in rows:
        l = font.render(label, True, HUD_TEXT)
        v = font.render(value, True, HUD_TEXT)
        surf.blit(l, (px + 30, y))
        surf.blit(v, (px + 240, y))
        if contrib is not None:
            c = font_small.render(f"+{contrib} pts", True, DIM)
            surf.blit(c, (px + 340, y + 3))
        y += 26

    # Tower mix by element
    counts = {}
    for t in towers:
        counts[t.element_id] = counts.get(t.element_id, 0) + 1
    mix_label = font.render("Tower mix:", True, HUD_TEXT)
    surf.blit(mix_label, (px + 30, y + 14))
    y += 40
    if counts:
        x = px + 30
        for eid in counts:
            spec = ELEMENTS[eid]
            t = font_small.render(f"{spec.name} x{counts[eid]}", True, spec.color)
            surf.blit(t, (x, y))
            x += t.get_width() + 16
            if x > px + pw - 60:
                x = px + 30
                y += 18
    else:
        none_lbl = font_small.render("(none)", True, DIM)
        surf.blit(none_lbl, (px + 30, y))

    hint = font_small.render("Press R to restart, ESC to quit", True, DIM)
    surf.blit(hint, (px + (pw - hint.get_width()) // 2, py + ph - 30))
