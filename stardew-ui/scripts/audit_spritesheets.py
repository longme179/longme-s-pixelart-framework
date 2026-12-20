#!/usr/bin/env python3
"""
Reusable Stardew-UI Pixel-Art Spritesheet Audit & Contact-Sheet Tool (v2.1)

Validates crisp pixel-art spritesheets before shipping:
  1. Exact integer frame widths (width % frame_height == 0 or --frames N)
  2. ZERO horizontal edge bleed (x=0 and x=frame_w-1 strictly transparent on every frame)
  3. Optional 4-side margin check (--strict-vertical: y=0 and y=frame_h-1 transparent)
  4. ZERO pure black #000000 pixels (enforces Stardew hue-shifted colored outlines)
  5. Optional zoomed Contact Sheet generator (--contact-sheet out.png --zoom 4 --bg #D68F54)

Usage examples:
  python3 scripts/audit_spritesheets.py assets/ui/*-sheet.png
  python3 scripts/audit_spritesheets.py public/artifacts/*.png --frames 6 --strict-vertical --contact-sheet qa.png --zoom 4
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def parse_hex_rgba(hex_color: str) -> tuple[int, int, int, int]:
    h = hex_color.strip().lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Expected 6-digit hex color, got {hex_color!r}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def audit_file(
    path: Path,
    forced_frames: int | None,
    strict_vertical: bool,
    allow_black: bool,
) -> tuple[list[str], int, int, int, int]:
    arr = np.array(Image.open(path).convert("RGBA"))
    h, w = arr.shape[:2]
    errors: list[str] = []

    if forced_frames is not None:
        if w % forced_frames != 0:
            errors.append(f"width {w} is not divisible by --frames {forced_frames}")
            return errors, w, h, forced_frames, 0
        nf = forced_frames
        fw = w // nf
    else:
        if w % h == 0:
            nf = w // h
            fw = h
        else:
            nf = 1
            fw = w

    h_bleed: list[str] = []
    v_bleed: list[str] = []
    uniq_rgb: set[tuple[int, int, int]] = set()

    for i in range(nf):
        sub = arr[:, i * fw : (i + 1) * fw, :]
        alpha = sub[:, :, 3] > 0
        l_touch = int(np.sum(alpha[:, 0]))
        r_touch = int(np.sum(alpha[:, -1]))
        if l_touch or r_touch:
            h_bleed.append(f"f{i}(L={l_touch},R={r_touch})")
        if strict_vertical:
            t_touch = int(np.sum(alpha[0, :]))
            b_touch = int(np.sum(alpha[-1, :]))
            if t_touch or b_touch:
                v_bleed.append(f"f{i}(T={t_touch},B={b_touch})")
        vis = sub[alpha][:, :3]
        if len(vis):
            for rgb in np.unique(vis, axis=0):
                uniq_rgb.add((int(rgb[0]), int(rgb[1]), int(rgb[2])))

    if h_bleed:
        errors.append(f"horizontal edge bleed: {', '.join(h_bleed)}")
    if v_bleed:
        errors.append(f"vertical edge touch: {', '.join(v_bleed)}")
    if not allow_black and (0, 0, 0) in uniq_rgb:
        errors.append("pure black #000000 detected (use Stardew hue-shifted outline like #44121C/#1E2046)")

    return errors, fw, h, nf, len(uniq_rgb)


def write_contact_sheet(
    items: list[tuple[Path, int, int, int]],
    out_path: Path,
    zoom: int,
    bg_hex: str,
) -> None:
    bg_rgba = parse_hex_rgba(bg_hex)
    max_nf = max(nf for _, _, _, nf in items)
    max_fw = max(fw for _, fw, _, _ in items)
    max_fh = max(fh for _, _, fh, _ in items)
    cell_w = max_fw * zoom
    cell_h = max_fh * zoom
    pad = 10
    label_w = 210
    board_w = label_w + max_nf * (cell_w + pad) + pad * 2
    board_h = 40 + len(items) * (cell_h + pad) + pad * 2

    board = Image.new("RGBA", (board_w, board_h), (46, 25, 29, 255))
    draw = ImageDraw.Draw(board)
    draw.text((14, 12), f"STARDEW-UI SPRITESHEET QA CONTACT SHEET ({zoom}x on {bg_hex.upper()})", fill=(255, 240, 186, 255))

    for r, (path, fw, fh, nf) in enumerate(items):
        y = 40 + r * (cell_h + pad)
        draw.text((14, y + cell_h // 2 - 6), path.stem[:26], fill=(255, 229, 186, 255))
        sheet = Image.open(path).convert("RGBA")
        for f in range(nf):
            x = label_w + f * (cell_w + pad)
            draw.rectangle([x - 2, y - 2, x + cell_w + 1, y + cell_h + 1], fill=bg_rgba, outline=(68, 18, 28, 255), width=2)
            crop = sheet.crop((f * fw, 0, (f + 1) * fw, fh)).resize((fw * zoom, fh * zoom), Image.Resampling.NEAREST)
            ox = x + (cell_w - fw * zoom) // 2
            oy = y + (cell_h - fh * zoom) // 2
            board.alpha_composite(crop, (ox, oy))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    board.convert("RGB").save(out_path, "PNG")
    print(f"Contact sheet written -> {out_path} ({board_w}x{board_h})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit pixel-art spritesheets for bleed, outlines, and dimensions.")
    parser.add_argument("files", nargs="+", type=Path, help="PNG spritesheet(s) to audit")
    parser.add_argument("--frames", type=int, default=None, help="Explicit frame count (default: infer width // height)")
    parser.add_argument("--strict-vertical", action="store_true", help="Also fail if pixels touch top (y=0) or bottom (y=H-1)")
    parser.add_argument("--allow-black", action="store_true", help="Allow pure #000000 pixels")
    parser.add_argument("--contact-sheet", type=Path, default=None, help="Optional output path for zoomed QA contact sheet")
    parser.add_argument("--zoom", type=int, default=4, help="Nearest-neighbor zoom factor for contact sheet (default: 4)")
    parser.add_argument("--bg", default="#D68F54", help="Slot/button hex backdrop for contact sheet (default: #D68F54)")
    args = parser.parse_args()

    failed = 0
    board_items: list[tuple[Path, int, int, int]] = []
    for path in args.files:
        if not path.exists():
            print(f"[FAIL] {path}: file not found")
            failed += 1
            continue
        errors, fw, fh, nf, n_colors = audit_file(path, args.frames, args.strict_vertical, args.allow_black)
        board_items.append((path, fw, fh, nf))
        status = "PASS" if not errors else "FAIL"
        detail = f"{fw}x{fh} x {nf}f ({n_colors:2d} colors)"
        if errors:
            print(f"[{status}] {path.name:<28s} {detail}  -> {'; '.join(errors)}")
            failed += 1
        else:
            print(f"[{status}] {path.name:<28s} {detail}  bleed=ZERO")

    if args.contact_sheet and board_items:
        write_contact_sheet(board_items, args.contact_sheet, args.zoom, args.bg)

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
