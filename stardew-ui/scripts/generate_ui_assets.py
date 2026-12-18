#!/usr/bin/env python3
"""Phase 3: Deterministic 100% Original Pixel-Art UI Asset Generator.

Generates crisp 1x native PNG sprites (zero anti-aliasing, zero mixels) locked
strictly to tokens.css into stardew-ui/assets/ui/, plus 2x CSS cursor PNGs and
a 1x/3x inspection preview sheet in .ref-analysis/samples/phase3_generated_preview.png.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path("/home/kimhoanglong/agent-collab/longme's-pixelart-framework")
OUT_DIR = ROOT / "stardew-ui/assets/ui"
PREVIEW_PATH = ROOT / ".ref-analysis/samples/phase3_generated_preview.png"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PREVIEW_PATH.parent.mkdir(parents=True, exist_ok=True)

# Exact semantic palette locked to stardew-ui/src/styles/tokens.css
T = (0, 0, 0, 0)  # Transparent


def hx(code: str, alpha: int = 255) -> tuple[int, int, int, int]:
    c = code.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha)


P = {
    "outline_deep": hx("#44121C"),
    "outline": hx("#5B2B2A"),
    "wood_shadow": hx("#853605"),
    "wood_mid": hx("#B14E05"),
    "wood_light": hx("#DC7B05"),
    "wood_bright": hx("#FA9305"),
    "wood_glint": hx("#F7BA00"),
    "wood_amber_hi": hx("#FFB22E"),
    "wood_rivet": hx("#967B65"),
    "parch_hi": hx("#FFF0BA"),
    "parch_light": hx("#FFE5BA"),
    "parch_letter": hx("#FFE4B3"),
    "parch_base": hx("#FFD284"),
    "parch_input": hx("#F9BA66"),
    "parch_bevel": hx("#ECA65F"),
    "parch_sunken": hx("#E4AE6E"),
    "slot_surface": hx("#D68F54"),
    "slot_shadow": hx("#C47A48"),
    "input_shadow": hx("#965C3A"),
    "disabled_out": hx("#6B5042"),
    "disabled_dark": hx("#8A6C52"),
    "disabled_mid": hx("#B59672"),
    "disabled_fill": hx("#C9AC88"),
    "disabled_hi": hx("#DEC6A4"),
    "energy_deep": hx("#388727"),
    "energy_mid": hx("#528B2E"),
    "energy_bright": hx("#48B221"),
    "energy_glow": hx("#97E44B"),
    "danger": hx("#D43200"),
    "danger_bright": hx("#FF303A"),
    "danger_hi": hx("#FF8066"),
    "water": hx("#4877BA"),
    "water_hi": hx("#63A8FF"),
    "trough_dark": hx("#361A16"),
    "trough_mid": hx("#4C241E"),
    "white": hx("#FFFFFF"),
    "shadow_alpha": hx("#393641", 66),
}


def new_img(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), T)


def draw_pattern(lines: list[str], legend: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    h = len(lines)
    w = len(lines[0])
    im = new_img(w, h)
    px = im.load()
    for y, row in enumerate(lines):
        assert len(row) == w, f"Row {y} width {len(row)} != {w}"
        for x, ch in enumerate(row):
            if ch != ".":
                px[x, y] = legend[ch]
    return im


def make_wood_panel() -> Image.Image:
    """20x20 1x native 9-slice wooden panel (slice = 6 on all sides).
    Light from top / top-right; sunken parchment interior inverts inner bevel.
    Middle 8px edges are strictly uniform so CSS border-image stretch is artifact-free.
    """
    w = h = 20
    im = new_img(w, h)
    px = im.load()

    # Fill interior parchment base
    for y in range(6, h - 6):
        for x in range(6, w - 6):
            px[x, y] = P["parch_base"]

    # Layer rings outer -> inner (layer 0..5)
    top_layers = [P["outline_deep"], P["wood_light"], P["wood_bright"], P["wood_mid"], P["wood_shadow"], P["parch_bevel"]]
    right_layers = [P["outline_deep"], P["wood_light"], P["wood_mid"], P["wood_shadow"], P["wood_shadow"], P["parch_bevel"]]
    bottom_layers = [P["outline_deep"], P["wood_shadow"], P["wood_mid"], P["wood_shadow"], P["wood_shadow"], P["parch_light"]]
    left_layers = [P["outline_deep"], P["wood_shadow"], P["wood_mid"], P["wood_shadow"], P["wood_shadow"], P["parch_light"]]

    for d in range(6):
        # Top strip
        for x in range(d, w - d):
            px[x, d] = top_layers[d]
        # Bottom strip
        for x in range(d, w - d):
            px[x, h - 1 - d] = bottom_layers[d]
        # Left strip
        for y in range(d + 1, h - 1 - d):
            px[d, y] = left_layers[d]
        # Right strip
        for y in range(d + 1, h - 1 - d):
            px[w - 1 - d, y] = right_layers[d]

    # Clean diagonal miter junctions on inner bevel (d=5)
    px[5, 5] = P["parch_bevel"]
    px[w - 6, 5] = P["parch_bevel"]
    px[5, h - 6] = P["parch_light"]
    px[w - 6, h - 6] = P["parch_base"]

    # Corner wood-pin rivets (inside 6x6 corners, outside stretch zone)
    rivets = [(2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3)]
    for rx, ry in rivets:
        px[rx, ry] = P["wood_rivet"]
    # Subtle highlight dot beside top rivets
    px[3, 2] = P["wood_bright"]
    px[w - 4, 2] = P["wood_bright"]

    # Stepped 2-pixel rounded outer corners (..## / .###)
    cut_transparent = [
        (0, 0), (1, 0), (0, 1),
        (w - 1, 0), (w - 2, 0), (w - 1, 1),
        (0, h - 1), (1, h - 1), (0, h - 2),
        (w - 1, h - 1), (w - 2, h - 1), (w - 1, h - 2),
    ]
    for cx, cy in cut_transparent:
        px[cx, cy] = T

    # Re-close outer dark outline along the stepped corner diagonal
    corner_outline = [
        (2, 0), (1, 1), (0, 2),
        (w - 3, 0), (w - 2, 1), (w - 1, 2),
        (2, h - 1), (1, h - 2), (0, h - 3),
        (w - 3, h - 1), (w - 2, h - 2), (w - 1, h - 3),
    ]
    for cx, cy in corner_outline:
        px[cx, cy] = P["outline_deep"]

    return im


def make_parchment_card() -> Image.Image:
    """18x18 1x native 9-slice parchment letter/card frame (slice = 5)."""
    w = h = 18
    im = new_img(w, h)
    px = im.load()

    # Fill interior
    for y in range(5, h - 5):
        for x in range(5, w - 5):
            px[x, y] = P["parch_letter"]

    top_l = [P["outline_deep"], P["parch_hi"], P["wood_shadow"], P["parch_bevel"], P["parch_letter"]]
    right_l = [P["outline_deep"], P["parch_hi"], P["wood_shadow"], P["parch_bevel"], P["parch_letter"]]
    bot_l = [P["outline_deep"], P["parch_light"], P["wood_shadow"], P["parch_hi"], P["parch_letter"]]
    left_l = [P["outline_deep"], P["parch_light"], P["wood_shadow"], P["parch_hi"], P["parch_letter"]]

    for d in range(5):
        for x in range(d, w - d):
            px[x, d] = top_l[d]
            px[x, h - 1 - d] = bot_l[d]
        for y in range(d + 1, h - 1 - d):
            px[d, y] = left_l[d]
            px[w - 1 - d, y] = right_l[d]

    # Decorative corner inner notch accents (strictly inside 5x5 corners)
    for cx, cy in [(3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)]:
        px[cx, cy] = P["wood_mid"]
    for cx, cy in [(4, 3), (3, 4), (w - 5, 3), (w - 4, 4), (4, h - 4), (3, h - 5), (w - 5, h - 4), (w - 4, h - 5)]:
        px[cx, cy] = P["parch_sunken"]

    # Stepped 1px corners
    for cx, cy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        px[cx, cy] = T
    for cx, cy in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)]:
        px[cx, cy] = P["outline_deep"]

    return im


def make_slot(hover: bool = False) -> Image.Image:
    """16x16 1x native 9-slice sunken inventory slot (slice = 3)."""
    w = h = 16
    im = new_img(w, h)
    px = im.load()

    fill = P["parch_sunken"] if hover else P["slot_surface"]
    for y in range(3, h - 3):
        for x in range(3, w - 3):
            px[x, y] = fill

    if hover:
        top_l = [P["outline_deep"], P["wood_glint"], P["parch_hi"]]
        right_l = [P["outline_deep"], P["wood_glint"], P["wood_bright"]]
        bot_l = [P["outline_deep"], P["wood_bright"], P["parch_hi"]]
        left_l = [P["outline_deep"], P["wood_bright"], P["parch_hi"]]
    else:
        top_l = [P["outline"], P["wood_light"], P["slot_shadow"]]
        right_l = [P["outline"], P["wood_light"], P["slot_shadow"]]
        bot_l = [P["outline"], P["wood_shadow"], P["parch_bevel"]]
        left_l = [P["outline"], P["wood_shadow"], P["parch_bevel"]]

    for d in range(3):
        for x in range(d, w - d):
            px[x, d] = top_l[d]
            px[x, h - 1 - d] = bot_l[d]
        for y in range(d + 1, h - 1 - d):
            px[d, y] = left_l[d]
            px[w - 1 - d, y] = right_l[d]

    # Stepped 1px corners
    for cx, cy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        px[cx, cy] = T
    corner_out = P["outline_deep"] if hover else P["outline"]
    for cx, cy in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)]:
        px[cx, cy] = corner_out

    return im


def make_input(focused: bool = False) -> Image.Image:
    """16x14 1x native 9-slice text input field (slice = 3)."""
    w, h = 16, 14
    im = new_img(w, h)
    px = im.load()

    fill = P["parch_base"] if focused else P["parch_input"]
    for y in range(3, h - 3):
        for x in range(3, w - 3):
            px[x, y] = fill

    if focused:
        top_l = [P["outline_deep"], P["wood_glint"], P["parch_bevel"]]
        right_l = [P["outline_deep"], P["wood_glint"], P["parch_bevel"]]
        bot_l = [P["outline_deep"], P["wood_bright"], P["parch_hi"]]
        left_l = [P["outline_deep"], P["wood_bright"], P["parch_hi"]]
    else:
        top_l = [P["outline"], P["wood_light"], P["parch_bevel"]]
        right_l = [P["outline"], P["wood_light"], P["parch_bevel"]]
        bot_l = [P["outline"], P["input_shadow"], P["parch_light"]]
        left_l = [P["outline"], P["input_shadow"], P["parch_light"]]

    for d in range(3):
        for x in range(d, w - d):
            px[x, d] = top_l[d]
            px[x, h - 1 - d] = bot_l[d]
        for y in range(d + 1, h - 1 - d):
            px[d, y] = left_l[d]
            px[w - 1 - d, y] = right_l[d]

    for cx, cy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        px[cx, cy] = T
    out_c = P["outline_deep"] if focused else P["outline"]
    for cx, cy in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)]:
        px[cx, cy] = out_c

    return im


def make_button(
    *,
    outline: tuple[int, int, int, int],
    rim_top: tuple[int, int, int, int],
    rim_bot: tuple[int, int, int, int],
    inner_top: tuple[int, int, int, int],
    inner_bot: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    corner_dot: tuple[int, int, int, int],
) -> Image.Image:
    """15x15 1x native 9-slice button (slice = 4)."""
    w = h = 15
    im = new_img(w, h)
    px = im.load()

    for y in range(4, h - 4):
        for x in range(4, w - 4):
            px[x, y] = fill

    top_l = [outline, rim_top, inner_top, fill]
    right_l = [outline, rim_top, inner_top, fill]
    bot_l = [outline, rim_bot, inner_bot, fill]
    left_l = [outline, rim_bot, inner_bot, fill]

    for d in range(4):
        for x in range(d, w - d):
            px[x, d] = top_l[d]
            px[x, h - 1 - d] = bot_l[d]
        for y in range(d + 1, h - 1 - d):
            px[d, y] = left_l[d]
            px[w - 1 - d, y] = right_l[d]

    # Subtle 1px inner corner detail strictly inside 4x4 corner region
    for cx, cy in [(3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4)]:
        px[cx, cy] = corner_dot

    # Stepped 1px corners
    for cx, cy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        px[cx, cy] = T
    for cx, cy in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)]:
        px[cx, cy] = outline

    return im


def make_tab(active: bool = False) -> Image.Image:
    """16x16 1x native 9-slice wooden tab (slice = 4 4 2 4).
    Stepped 2px rounded top corners; active tab leaves bottom open in #FFD284
    to merge cleanly into the top wooden rim of panel-wood.png.
    """
    w = h = 16
    im = new_img(w, h)
    px = im.load()

    fill = P["parch_base"] if active else P["parch_sunken"]
    for y in range(4, h):
        for x in range(4, w - 4):
            px[x, y] = fill

    if active:
        top_l = [P["outline_deep"], P["wood_bright"], P["wood_light"], P["parch_hi"]]
        side_r = [P["outline_deep"], P["wood_light"], P["wood_mid"], P["parch_bevel"]]
        side_l = [P["outline_deep"], P["wood_shadow"], P["wood_mid"], P["parch_light"]]
    else:
        top_l = [P["outline"], P["wood_light"], P["wood_mid"], P["parch_bevel"]]
        side_r = [P["outline"], P["wood_mid"], P["wood_shadow"], P["parch_bevel"]]
        side_l = [P["outline"], P["wood_shadow"], P["wood_mid"], P["parch_bevel"]]

    for d in range(4):
        for x in range(d, w - d):
            px[x, d] = top_l[d]
        for y in range(d + 1, h):
            px[d, y] = side_l[d]
            px[w - 1 - d, y] = side_r[d]

    # Bottom seam: inactive is closed, active stays open in #FFD284 across center!
    if not active:
        for x in range(1, w - 1):
            px[x, h - 2] = P["wood_shadow"]
            px[x, h - 1] = P["outline"]
    else:
        for x in range(3, w - 3):
            px[x, h - 1] = P["parch_base"]
            px[x, h - 2] = P["parch_base"]

    # Stepped 2-pixel rounded top corners only
    for cx, cy in [(0, 0), (1, 0), (0, 1), (w - 1, 0), (w - 2, 0), (w - 1, 1)]:
        px[cx, cy] = T
    out_c = P["outline_deep"] if active else P["outline"]
    for cx, cy in [(2, 0), (1, 1), (0, 2), (w - 3, 0), (w - 2, 1), (w - 1, 2)]:
        px[cx, cy] = out_c

    return im


def make_bar_frame() -> Image.Image:
    """14x14 1x native 9-slice progress/energy bar frame (slice = 4)."""
    w = h = 14
    im = new_img(w, h)
    px = im.load()

    for y in range(4, h - 4):
        for x in range(4, w - 4):
            px[x, y] = P["trough_mid"]

    top_l = [P["outline_deep"], P["wood_light"], P["wood_mid"], P["trough_dark"]]
    right_l = [P["outline_deep"], P["wood_light"], P["wood_mid"], P["trough_dark"]]
    bot_l = [P["outline_deep"], P["wood_shadow"], P["wood_mid"], P["wood_shadow"]]
    left_l = [P["outline_deep"], P["wood_shadow"], P["wood_mid"], P["trough_dark"]]

    for d in range(4):
        for x in range(d, w - d):
            px[x, d] = top_l[d]
            px[x, h - 1 - d] = bot_l[d]
        for y in range(d + 1, h - 1 - d):
            px[d, y] = left_l[d]
            px[w - 1 - d, y] = right_l[d]

    for cx, cy in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        px[cx, cy] = T
    for cx, cy in [(1, 1), (w - 2, 1), (1, h - 2), (w - 2, h - 2)]:
        px[cx, cy] = P["outline_deep"]

    return im


def make_bar_fill(hi, mid, dark) -> Image.Image:
    """8x8 1x native 9-slice crisp beveled fill strip (slice = 2)."""
    im = new_img(8, 8)
    px = im.load()
    for y in range(8):
        for x in range(8):
            if y == 0 or x == 0:
                px[x, y] = hi
            elif y == 7 or x == 7:
                px[x, y] = dark
            else:
                px[x, y] = mid
    return im


def make_icons_and_cursors() -> dict[str, Image.Image]:
    out: dict[str, Image.Image] = {}

    # 1. Default wooden-brass pixel pointer cursor (16x16, hotspot at 1,1 -> 2,2 @ 2x)
    out["cursor-default"] = draw_pattern(
        [
            "................",
            ".OO.............",
            ".OGO............",
            ".OGBO...........",
            ".OGBBO..........",
            ".OGBBBO.........",
            ".OGBBBBO........",
            ".OGBBBBBO.......",
            ".OGBBBBBBO......",
            ".OGBBBBBBBO.....",
            ".OGBBBMMMMO.....",
            ".OGBMOOBO.......",
            ".OOMO..OBO......",
            ".OO.....OBO.....",
            "........OO......",
            "................",
        ],
        {
            "O": P["outline_deep"],
            "G": P["wood_glint"],
            "B": P["wood_bright"],
            "M": P["wood_mid"],
        },
    )

    # 2. Interactive pointer hand cursor (16x16, hotspot at 5,1 -> 10,2 @ 2x)
    out["cursor-pointer"] = draw_pattern(
        [
            ".....OO.........",
            "....OHBO........",
            "....OHBO........",
            "....OHBO........",
            "....OHBOO.......",
            "....OHBBOOO.....",
            ".OO.OHBBOBBO....",
            "OHBOOHBBOBBBO...",
            ".OHBOHBBOBBBO...",
            "..OHBBBBBBBBO...",
            "..OOBBBBBBBBO...",
            "...OBBBBBBBMO...",
            "...OBBBBBMMO....",
            "....OBBBMMO.....",
            "....OOMMMO......",
            ".....OOOO.......",
        ],
        {
            "O": P["outline_deep"],
            "H": P["parch_hi"],
            "B": P["parch_base"],
            "M": P["parch_bevel"],
        },
    )

    # 3. Close X button icon (12x12) — default & hover
    close_grid = [
        ".OOOOOOOOOO.",
        "OHHHHHHHHHBO",
        "OHRROOOORRLO",
        "OHRRROORRRLO",
        "OHBRRRORRBLO",
        "OHBBRRRRBBMO",
        "OHBBRRRRBBMO",
        "OHBRRRORRBLO",
        "OHRRROORRRLO",
        "OHRROOOORRLO",
        "OBBMMMMMMBMO",
        ".OOOOOOOOOO.",
    ]
    # Cleaner crisp red X on cream parchment tile (no stray dark pixels inside)
    close_clean = [
        ".OOOOOOOOOO.",
        "OHHHHHHHHHBO",
        "OHrRBBBBhRLO",
        "OHrRRBBhRRLO",
        "OHBrRRhRRBLO",
        "OHBBrRRRBBMO",
        "OHBBrRRRBBMO",
        "OHBrRRhRRBLO",
        "OHrRRBBhRRLO",
        "OHrRBBBBhRLO",
        "OBBMMMMMMBMO",
        ".OOOOOOOOOO.",
    ]
    out["icon-close"] = draw_pattern(
        close_clean,
        {
            "O": P["outline"],
            "H": P["parch_hi"],
            "B": P["parch_base"],
            "L": P["parch_bevel"],
            "M": P["parch_sunken"],
            "R": P["danger"],
            "r": P["danger_bright"],
            "h": P["danger_bright"],
        },
    )
    out["icon-close-hover"] = draw_pattern(
        close_clean,
        {
            "O": P["outline_deep"],
            "H": P["white"],
            "B": P["parch_hi"],
            "L": P["parch_light"],
            "M": P["parch_base"],
            "R": P["danger_bright"],
            "r": P["danger_hi"],
            "h": P["danger_hi"],
        },
    )

    # 4. Crisp pixel arrows (11x11): right, left, down
    arrow_right = draw_pattern(
        [
            "....OO.....",
            "....OGO....",
            "....OGBO...",
            ".OO.OGBBO..",
            "OGGGGGGBBO.",
            "OGBBBBBBBBO",
            "OMMMMMMBBO.",
            ".OO.OMBBO..",
            "....OMBO...",
            "....OMO....",
            "....OO.....",
        ],
        {
            "O": P["outline_deep"],
            "G": P["wood_glint"],
            "B": P["wood_bright"],
            "M": P["wood_mid"],
        },
    )
    out["icon-arrow-right"] = arrow_right
    out["icon-arrow-left"] = arrow_right.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    out["icon-arrow-down"] = arrow_right.transpose(Image.Transpose.ROTATE_270)

    # 5. Star badge (12x12)
    out["icon-star"] = draw_pattern(
        [
            ".....OO.....",
            "....OHGO....",
            "....OGGO....",
            ".OOOHGGGOOO.",
            "OHGGGGGGGGBO",
            ".OGGGGGGGBO.",
            "..OGGGGGBO..",
            "..OGGGGBMO..",
            ".OGGBOOBGMO.",
            ".OGMO..OMGO.",
            ".OO......OO.",
            "............",
        ],
        {
            "O": P["outline_deep"],
            "H": P["parch_hi"],
            "G": P["wood_glint"],
            "B": P["wood_bright"],
            "M": P["wood_mid"],
        },
    )

    # 6. Gold coin badge (12x12)
    out["icon-coin"] = draw_pattern(
        [
            "...OOOOOO...",
            "..OHGGGGMO..",
            ".OHGGGGGGBO.",
            ".OGGHBBGGBO.",
            ".OGGHBBGGMO.",
            ".OGGHBBGGMO.",
            ".OGGHBBGGMO.",
            ".OGGMBBGGMO.",
            ".OBGGGGGBMO.",
            "..OBBBBBMO..",
            "...OOOOOO...",
            "............",
        ],
        {
            "O": P["outline_deep"],
            "H": P["parch_hi"],
            "G": P["wood_glint"],
            "B": P["wood_bright"],
            "M": P["wood_mid"],
        },
    )

    # 7. Crisp green checkbox checkmark (11x11)
    out["icon-check"] = draw_pattern(
        [
            "........OO.",
            ".......OHO.",
            "......OHGO.",
            ".OO..OHGDO.",
            "OHO.OHGDO..",
            "OGHOHGDO...",
            ".OGGGDO....",
            "..OGDO.....",
            "...OO......",
            "...........",
            "...........",
        ],
        {
            "O": P["outline_deep"],
            "H": P["energy_glow"],
            "G": P["energy_bright"],
            "D": P["energy_deep"],
        },
    )

    # 8. Energy emblem (11x11)
    out["icon-energy"] = draw_pattern(
        [
            "....OOOO...",
            "...OHGGO...",
            "..OHGGO....",
            ".OHGGGOOO..",
            ".OHGGGGGBO.",
            "..OOOGGBO..",
            "....OGBO...",
            "...OGBO....",
            "..OGMO.....",
            "..OMO......",
            "..OO.......",
        ],
        {
            "O": P["outline_deep"],
            "H": P["parch_hi"],
            "G": P["wood_glint"],
            "B": P["wood_bright"],
            "M": P["wood_mid"],
        },
    )

    return out


def main() -> None:
    sprites: dict[str, tuple[Image.Image, dict]] = {}

    # 1. Primary wooden panel
    sprites["panel-wood"] = (make_wood_panel(), {"slice": "6 fill", "border_px": 6})
    # 2. Parchment letter/card frame
    sprites["panel-parchment"] = (make_parchment_card(), {"slice": "5 fill", "border_px": 5})
    # 3. Sunken inventory slots
    sprites["slot-sunken"] = (make_slot(False), {"slice": "3 fill", "border_px": 3})
    sprites["slot-sunken-hover"] = (make_slot(True), {"slice": "3 fill", "border_px": 3})
    # 4. Input fields
    sprites["input-field"] = (make_input(False), {"slice": "3 fill", "border_px": 3})
    sprites["input-field-focus"] = (make_input(True), {"slice": "3 fill", "border_px": 3})

    # 5. Standard parchment-wood buttons (4 states)
    sprites["btn-default"] = (
        make_button(
            outline=P["outline_deep"],
            rim_top=P["parch_hi"],
            rim_bot=P["wood_shadow"],
            inner_top=P["wood_light"],
            inner_bot=P["parch_bevel"],
            fill=P["parch_base"],
            corner_dot=P["wood_mid"],
        ),
        {"slice": "4 fill", "border_px": 4},
    )
    sprites["btn-hover"] = (
        make_button(
            outline=P["outline_deep"],
            rim_top=P["white"],
            rim_bot=P["wood_mid"],
            inner_top=P["wood_bright"],
            inner_bot=P["parch_sunken"],
            fill=P["parch_light"],
            corner_dot=P["wood_light"],
        ),
        {"slice": "4 fill", "border_px": 4},
    )
    sprites["btn-active"] = (
        make_button(
            outline=P["outline_deep"],
            rim_top=P["wood_shadow"],
            rim_bot=P["parch_light"],
            inner_top=P["parch_bevel"],
            inner_bot=P["parch_sunken"],
            fill=P["parch_sunken"],
            corner_dot=P["wood_shadow"],
        ),
        {"slice": "4 fill", "border_px": 4},
    )
    sprites["btn-disabled"] = (
        make_button(
            outline=P["disabled_out"],
            rim_top=P["disabled_hi"],
            rim_bot=P["disabled_dark"],
            inner_top=P["disabled_mid"],
            inner_bot=P["disabled_dark"],
            fill=P["disabled_fill"],
            corner_dot=P["disabled_dark"],
        ),
        {"slice": "4 fill", "border_px": 4},
    )

    # 6. Amber primary action buttons (3 states)
    sprites["btn-amber-default"] = (
        make_button(
            outline=P["outline_deep"],
            rim_top=P["wood_glint"],
            rim_bot=P["wood_shadow"],
            inner_top=P["wood_amber_hi"],
            inner_bot=P["wood_mid"],
            fill=P["wood_bright"],
            corner_dot=P["wood_light"],
        ),
        {"slice": "4 fill", "border_px": 4},
    )
    sprites["btn-amber-hover"] = (
        make_button(
            outline=P["outline_deep"],
            rim_top=P["parch_hi"],
            rim_bot=P["wood_mid"],
            inner_top=P["wood_glint"],
            inner_bot=P["wood_light"],
            fill=P["wood_amber_hi"],
            corner_dot=P["wood_glint"],
        ),
        {"slice": "4 fill", "border_px": 4},
    )
    sprites["btn-amber-active"] = (
        make_button(
            outline=P["outline_deep"],
            rim_top=P["wood_shadow"],
            rim_bot=P["wood_glint"],
            inner_top=P["wood_mid"],
            inner_bot=P["wood_bright"],
            fill=P["wood_light"],
            corner_dot=P["wood_shadow"],
        ),
        {"slice": "4 fill", "border_px": 4},
    )

    # 7. Tabs
    sprites["tab-inactive"] = (make_tab(False), {"slice": "4 4 2 4 fill", "border_px": [4, 4, 2, 4]})
    sprites["tab-active"] = (make_tab(True), {"slice": "4 4 2 4 fill", "border_px": [4, 4, 2, 4]})

    # 8. Progress / Energy bar frame & fills
    sprites["bar-frame"] = (make_bar_frame(), {"slice": "4 fill", "border_px": 4})
    sprites["bar-fill-green"] = (make_bar_fill(P["energy_glow"], P["energy_bright"], P["energy_deep"]), {"slice": "2 fill", "border_px": 2})
    sprites["bar-fill-gold"] = (make_bar_fill(P["parch_hi"], P["wood_glint"], P["wood_light"]), {"slice": "2 fill", "border_px": 2})
    sprites["bar-fill-red"] = (make_bar_fill(P["danger_hi"], P["danger_bright"], P["danger"]), {"slice": "2 fill", "border_px": 2})

    # 9. Icons & cursors
    for name, im in make_icons_and_cursors().items():
        sprites[name] = (im, {"type": "cursor" if name.startswith("cursor-") else "icon"})

    # Save all 1x native PNGs (plus 2x PNGs for CSS cursor: url() which does not scale)
    manifest = {}
    for name, (im, meta) in sprites.items():
        path = OUT_DIR / f"{name}.png"
        im.save(path)
        manifest[name] = {"file": path.name, "size_1x": [im.width, im.height], **meta}
        if name.startswith("cursor-"):
            up2 = im.resize((im.width * 2, im.height * 2), Image.Resampling.NEAREST)
            up2.save(OUT_DIR / f"{name}-2x.png")
            manifest[name]["file_2x"] = f"{name}-2x.png"

    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Build a crisp 1x + 3x preview sheet on dark backdrop (#221C24) for Phase 3 checkpoint review
    cols = 6
    cell_w, cell_h = 128, 108
    names = list(sprites.keys())
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 24, rows * cell_h + 40), hx("#221C24"))
    draw = ImageDraw.Draw(sheet)
    draw.text((16, 10), "Phase 3 Original Generated UI Sprites — Left: 1x native | Right: 3x nearest-neighbor", fill=P["parch_hi"])

    for idx, name in enumerate(names):
        im, _ = sprites[name]
        r, c = divmod(idx, cols)
        x0 = 14 + c * cell_w
        y0 = 36 + r * cell_h
        draw.rectangle([x0, y0, x0 + cell_w - 8, y0 + cell_h - 8], fill=hx("#2C242F"), outline=hx("#4A3D4F"))
        # 1x sprite on left
        sheet.alpha_composite(im, (x0 + 8, y0 + 28))
        # 3x nearest-neighbor sprite on right
        up3 = im.resize((im.width * 3, im.height * 3), Image.Resampling.NEAREST)
        sheet.alpha_composite(up3, (x0 + 40, y0 + 20))
        draw.text((x0 + 6, y0 + cell_h - 24), name[:18], fill=P["parch_base"])

    sheet.save(PREVIEW_PATH)
    print(f"Generated {len(sprites)} original 1x sprites (+ 2x cursors) in {OUT_DIR}")
    print(f"Saved preview sheet: {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
