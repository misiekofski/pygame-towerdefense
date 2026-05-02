"""1-of-3 tower offer cards rendered into the bottom HUD."""

import math

import pygame

from config import WIDTH, HEIGHT, HUD_HEIGHT, TOWER_COST, REROLL_COST
from colors import HUD_TEXT, NEON_GREEN, DIM, PANEL
from data.elements import ELEMENTS


CARD_W = 150
CARD_H = 110
CARD_GAP = 12
CARD_TOP_OFFSET = 38

REROLL_W = 70
REROLL_H = 22
REROLL_PAD = 6


def _card_x(idx):
    return 16 + idx * (CARD_W + CARD_GAP)


def card_rect(idx):
    return pygame.Rect(_card_x(idx), HEIGHT - HUD_HEIGHT + CARD_TOP_OFFSET, CARD_W, CARD_H)


def reroll_rect(idx):
    cr = card_rect(idx)
    return pygame.Rect(cr.right - REROLL_W - REROLL_PAD,
                       cr.bottom - REROLL_H - REROLL_PAD,
                       REROLL_W, REROLL_H)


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


def _dim(rgb, factor=0.45):
    return (int(rgb[0] * factor), int(rgb[1] * factor), int(rgb[2] * factor))


def draw_cards(surf, offers, money, armed_idx, font, font_small):
    for idx in range(3):
        cr = card_rect(idx)
        offer = offers[idx] if idx < len(offers) else None
        afford = offer is not None and money >= TOWER_COST
        afford_rr = money >= REROLL_COST and offer is not None

        # Background — armed > affordable > unaffordable
        if idx == armed_idx:
            bg = (28, 60, 90)
            border = NEON_GREEN
        elif afford:
            bg = (16, 24, 44)
            border = (60, 90, 140)
        else:
            bg = (10, 14, 24)
            border = (40, 50, 70)
        pygame.draw.rect(surf, bg, cr)
        pygame.draw.rect(surf, border, cr, 2)

        if offer is None:
            empty = font_small.render("(empty)", True, DIM)
            surf.blit(empty, (cr.x + 10, cr.y + 10))
            continue

        spec = ELEMENTS[offer]
        shape_col = spec.color if afford else _dim(spec.color)

        _draw_shape(surf, spec.shape, shape_col, cr.x + 22, cr.y + 24, size=14)

        name = font.render(spec.name, True, shape_col)
        surf.blit(name, (cr.x + 44, cr.y + 8))

        text_col = HUD_TEXT if afford else DIM
        s1 = font_small.render(f"dmg {spec.damage:.0f}  rng {spec.rng}", True, text_col)
        s2 = font_small.render(f"rate {spec.fire_rate}/s", True, text_col)
        s3 = font_small.render(spec.role, True, DIM)
        surf.blit(s1, (cr.x + 44, cr.y + 26))
        surf.blit(s2, (cr.x + 44, cr.y + 42))
        surf.blit(s3, (cr.x + 10, cr.y + 60))

        cost_col = NEON_GREEN if afford else DIM
        cost = font_small.render(f"BUY {TOWER_COST}g", True, cost_col)
        surf.blit(cost, (cr.x + 10, cr.bottom - 22))

        rr = reroll_rect(idx)
        rr_col = HUD_TEXT if afford_rr else DIM
        pygame.draw.rect(surf, PANEL, rr)
        pygame.draw.rect(surf, rr_col, rr, 1)
        rr_label = font_small.render(f"REROLL {REROLL_COST}", True, rr_col)
        surf.blit(rr_label, (rr.x + (rr.w - rr_label.get_width()) // 2,
                             rr.y + (rr.h - rr_label.get_height()) // 2))
