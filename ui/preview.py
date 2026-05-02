"""Wave preview widget — top-of-screen strip showing the next 3 waves.

Each entry shows the wave number, archetype name + count, and a small
color-coded pill for the armor type so the player can plan elements.
"""

import pygame

from config import WIDTH
from colors import HUD_BG, HUD_TEXT, NEON_BLUE, DIM, NEON_GREEN
from data.armor import ARMORS
from data.enemies import ARCHETYPES


PREVIEW_HEIGHT = 36


def draw_wave_preview(surf, waves, current_wave_index, wave_active, font_small):
    """Draw a horizontal strip at y=0 showing the next 3 waves.

    `waves` is the WAVES list. `current_wave_index` is -1 before any wave
    starts, otherwise the index of the wave currently in progress.
    `wave_active` is True only while spawns/enemies are still in play.
    """
    pygame.draw.rect(surf, HUD_BG, (0, 0, WIDTH, PREVIEW_HEIGHT))
    pygame.draw.line(surf, NEON_BLUE, (0, PREVIEW_HEIGHT), (WIDTH, PREVIEW_HEIGHT), 1)

    label = font_small.render("NEXT:", True, DIM)
    surf.blit(label, (10, 9))

    # If the current wave is still active we show it as "now"; otherwise
    # the next 3 waves starting from current_wave_index + 1.
    start = current_wave_index + (0 if wave_active else 1)
    end = min(start + 3, len(waves))

    x = 10 + label.get_width() + 16
    for w_idx in range(start, end):
        groups = waves[w_idx]
        # Compose a compact summary like: "W3  Cruisers x10 [M]"
        first = groups[0]
        arch_id, count, _ = first
        arch = ARCHETYPES[arch_id]
        armor = ARMORS[arch.armor]

        # If the wave has multiple groups, append "+more"
        more = ""
        if len(groups) > 1:
            other_total = sum(g[1] for g in groups[1:])
            more = f" + {other_total} more"

        label_color = NEON_GREEN if (w_idx == current_wave_index and wave_active) else HUD_TEXT
        label_text = f"W{w_idx + 1}  {arch.name} x{count}{more}"
        lbl = font_small.render(label_text, True, label_color)
        surf.blit(lbl, (x, 9))
        x += lbl.get_width() + 8

        # Armor pill
        pill_w = 22
        pill_h = 18
        pygame.draw.rect(surf, armor.color, (x, 8, pill_w, pill_h))
        pygame.draw.rect(surf, (10, 10, 10), (x, 8, pill_w, pill_h), 1)
        glyph = font_small.render(armor.glyph, True, (10, 10, 10))
        surf.blit(glyph, (x + (pill_w - glyph.get_width()) // 2,
                          8 + (pill_h - glyph.get_height()) // 2))
        x += pill_w + 24

    if start >= len(waves):
        done = font_small.render("(no more waves)", True, DIM)
        surf.blit(done, (x, 9))
