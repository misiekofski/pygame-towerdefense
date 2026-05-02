"""1-of-3 tower offer cards rendered into the bottom HUD.

Public API:
    card_rect(idx)        -> pygame.Rect for the buy/arm region of card idx
    reroll_rect(idx)      -> pygame.Rect for the reroll button of card idx
    draw_cards(surf, offers, money, armed_idx, font, font_small)
"""

import math

import pygame

from config import WIDTH, HEIGHT, HUD_HEIGHT, TOWER_COST, REROLL_COST
from colors import HUD_TEXT, NEON_GREEN, DIM, PANEL
from data.elements import ELEMENTS


# Card geometry — three cards along the bottom HUD, leaving space at the
# right for the START WAVE button (drawn by Game.draw_hud).
CARD_W = 150
CARD_H = 110
CARD_GAP = 12
CARD_TOP_OFFSET = 38   # px below top of HUD

# Reroll button at bottom-right of each card
REROLL_W = 70
REROLL_H = 22
REROLL_PAD = 6


def _card_x(idx):
    return 16 + idx * (CARD_W + CARD_GAP)


def card_rect(idx):
    return pygame.Rect(
        _card_x(idx),
        HEIGHT - HUD_HEIGHT + CARD_TOP_OFFSET,
        CARD_W, CARD_H,
    )


def reroll_rect(idx):
    cr = card_rect(idx)
    return pygame.Rect(
        cr.right - REROLL_W - REROLL_PAD,
        cr.bottom - REROLL_H - REROLL_PAD,
        REROLL_W, REROLL_H,
    )


def _draw_shape(surf, shape, color, cx, cy, size=14):
    if shape == "triangle":
        pts = [(cx, cy - size), (cx + size * 0.95, cy + size * 0.7),
               (cx - size * 0.95, cy + size * 0.7)]
    elif shape == "square":
        pts = [(cx - size, cy - size), (cx + size, cy - size),
               (cx + size, cy + size), (cx - size, cy + size)]
    elif shape == "diamond":
        pts = [(cx, cy - size), (cx + size, cy), (cx, cy + size), (cx - size, cy)]
    elif shape == "hexagon":
        pts = [(cx + math.cos(i * math.pi / 3) * size,
                cy + math.sin(i * math.pi / 3) * size) for i in range(6)]
    elif shape == "pentagon":
        pts = [(cx + math.cos(-math.pi / 2 + i * 2 * math.pi / 5) * size,
                cy + math.sin(-math.pi / 2 + i * 2 * math.pi / 5) * size) for i in range(5)]
    else:
        pygame.draw.circle(surf, (40, 60, 100), (cx, cy), size)
        pygame.draw.circle(surf, color, (cx, cy), size, 2)
        return
    pygame.draw.polygon(surf, (40, 60, 100), pts)
    pygame.draw.polygon(surf, color, pts, 2)


def draw_cards(surf, offers, money, armed_idx, font, font_small):
    """Render the 3 offer cards.
    offers: list of 3 element_ids (or None for empty).
    armed_idx: int or None — which card the player armed.
    """
    for idx in range(3):
        cr = card_rect(idx)
        # Background panel
        bg = (16, 24, 44) if idx != armed_idx else (28, 60, 90)
        pygame.draw.rect(surf, bg, cr)
        border = NEON_GREEN if idx == armed_idx else (60, 90, 140)
        pygame.draw.rect(surf, border, cr, 2)

        offer = offers[idx] if idx < len(offers) else None
        if offer is None:
            empty = font_small.render("(empty)", True, DIM)
            surf.blit(empty, (cr.x + 10, cr.y + 10))
            continue

        spec = ELEMENTS[offer]

        # Element shape preview, top-left
        _draw_shape(surf, spec.shape, spec.color, cr.x + 22, cr.y + 24, size=14)

        # Element name
        name = font.render(spec.name, True, spec.color)
        surf.blit(name, (cr.x + 44, cr.y + 8))

        # Stats lines
        s1 = font_small.render(f"dmg {spec.damage:.0f}  rng {spec.rng}", True, HUD_TEXT)
        s2 = font_small.render(f"rate {spec.fire_rate}/s", True, HUD_TEXT)
        s3 = font_small.render(spec.role, True, DIM)
        surf.blit(s1, (cr.x + 44, cr.y + 26))
        surf.blit(s2, (cr.x + 44, cr.y + 42))
        surf.blit(s3, (cr.x + 10, cr.y + 60))

        # Cost label, bottom-left
        afford = money >= TOWER_COST
        cost_col = NEON_GREEN if afford else DIM
        cost = font_small.render(f"BUY {TOWER_COST}g", True, cost_col)
        surf.blit(cost, (cr.x + 10, cr.bottom - 22))

        # Reroll button
        rr = reroll_rect(idx)
        afford_rr = money >= REROLL_COST
        rr_col = HUD_TEXT if afford_rr else DIM
        pygame.draw.rect(surf, PANEL, rr)
        pygame.draw.rect(surf, rr_col, rr, 1)
        rr_label = font_small.render(f"REROLL {REROLL_COST}", True, rr_col)
        surf.blit(rr_label, (rr.x + (rr.w - rr_label.get_width()) // 2,
                             rr.y + (rr.h - rr_label.get_height()) // 2))
