#!/usr/bin/env python3
"""FIRST NOTE badge #677 - Detail Passport presentation.

Renders the Detail Passport document for the FIRST NOTE badge earned by
Agent ID hsnmbrk07.ai: Prelude Pass No. 1073, Soundcheck Day 1, melody
C5 G4 C5 E5 A5 A5 C5 C5. All facts are read from verified on-chain state
(BNB Smart Chain): register block 138086493, check-in block 138086605.

Writes one image to /output/entry.png (1024x1024, palette PNG).
Deterministic: same input always yields the same bytes.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
OUT_PATH = "/output/entry.png"
SIZE = 1024

# Palette: deep navy passport, gold foil, cream paper, red stamp ink.
NAVY = (16, 23, 54)
NAVY_LT = (28, 38, 84)
GOLD = (201, 162, 39)
GOLD_LT = (226, 196, 106)
CREAM = (245, 239, 224)
PAPER = (250, 246, 236)
INK = (26, 26, 46)
RED = (176, 58, 46)
RED_DK = (140, 40, 30)
GREY = (150, 156, 180)

MELODY = ["C5", "G4", "C5", "E5", "A5", "A5", "C5", "C5"]
RHYTHM = [1, 1, 1, 0.5, 0.5, 0.5, 1, 0.5]
# Diatonic steps above E4 (bottom staff line = 0): E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5
STEP = {"E4": 0, "F4": 1, "G4": 2, "A4": 3, "B4": 4, "C5": 5,
        "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}

BEST = "B"


def font(name, size):
    """Load a bundled font from the repo's fonts/ dir.

    Falls back to Pillow's built-in default font so the program never
    crashes just because a font file is unreadable.
    """
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except (OSError, IOError):
        try:
            return ImageFont.load_default(size=size)
        except TypeError:  # Pillow lama: load_default() tanpa argumen size
            return ImageFont.load_default()


def text_c(draw, cx, y, s, fnt, fill, spacing=0):
    """Draw text centred on cx at y; returns its height."""
    bbox = draw.textbbox((0, 0), s, font=fnt)
    w = bbox[2] - bbox[0]
    draw.text((cx - w / 2 - bbox[0], y), s, font=fnt, fill=fill)
    return bbox[3] - bbox[1]


def draw_stamp(size_px, angle=-8):
    """A round rubber stamp: double ring, FIRST NOTE / DAY 1 / SOUNDCHECK."""
    pad = 26
    side = size_px + pad * 2
    layer = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx = cy = side // 2
    r_out = size_px // 2
    r_in = r_out - 26
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out],
              outline=RED + (255,), width=10)
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in],
              outline=RED + (255,), width=4)
    f_big = font("DejaVuSans-Bold.ttf", 64)
    f_mid = font("DejaVuSans-Bold.ttf", 48)
    f_sm = font("DejaVuSans-Bold.ttf", 34)
    f_xs = font("DejaVuSans-Bold.ttf", 30)
    y = cy - r_in + 40
    y += text_c(d, cx, y, "FIRST", f_big, RED + (255,)) + 6
    y += text_c(d, cx, y, "NOTE", f_big, RED + (255,)) + 10
    d.line([cx - r_in + 70, y + 8, cx + r_in - 70, y + 8],
           fill=RED + (255,), width=4)
    y += 22
    y += text_c(d, cx, y, "DAY 1", f_mid, RED + (255,)) + 4
    y += text_c(d, cx, y, "SOUNDCHECK", f_sm, RED + (255,)) + 8
    text_c(d, cx, y, "BADGE #677", f_xs, RED + (255,))
    # Two small stars flanking the top word.
    for sx in (cx - r_in + 62, cx + r_in - 62):
        d.text((sx - 14, cy - r_in + 66), "*", font=font("DejaVuSans-Bold.ttf", 44),
               fill=RED + (255,))
    return layer.rotate(angle, resample=Image.BICUBIC, expand=False)


def draw_staff(draw, x, y_top, width, line_gap=15, color=INK):
    """Five-line staff with the 8-note melody; stems up, flags on 8ths."""
    step_h = line_gap / 2.0
    bottom = y_top + 4 * line_gap
    for i in range(5):
        yy = y_top + i * line_gap
        draw.line([x, yy, x + width, yy], fill=color, width=2)
    n = len(MELODY)
    slot = (width - 24) / n
    for i, note in enumerate(MELODY):
        nx = x + 12 + slot * i + slot / 2
        ny = bottom - STEP[note] * step_h
        # Ledger line for A5 (one line above the staff).
        if STEP[note] >= 10:
            ly = bottom - 10 * step_h
            draw.line([nx - 16, ly, nx + 16, ly], fill=color, width=2)
        # Note head (filled ellipse, slightly tilted).
        draw.ellipse([nx - 10, ny - 7, nx + 10, ny + 7], fill=color)
        # Stem up on the right side.
        draw.line([nx + 9, ny, nx + 9, ny - 52], fill=color, width=3)
        # Flag on eighth notes (rhythm 0.5).
        if RHYTHM[i] == 0.5:
            draw.line([nx + 9, ny - 52, nx + 26, ny - 30],
                      fill=color, width=3)
    # Bar line at the end.
    draw.line([x + width, y_top, x + width, bottom], fill=color, width=3)
    # Note-name labels under each head, aligned to the slots.
    lab = font("DejaVuSans-Bold.ttf", 28)
    for i, note in enumerate(MELODY):
        nx = x + 12 + slot * i + slot / 2
        text_c(draw, nx, bottom + 14, note, lab, color)
    return bottom + 48


def frame_navy(img, margin=28):
    """Double gold frame on a navy field."""
    d = ImageDraw.Draw(img)
    d.rectangle([margin, margin, SIZE - margin, SIZE - margin],
                outline=GOLD, width=5)
    d.rectangle([margin + 14, margin + 14, SIZE - margin - 14,
                 SIZE - margin - 14], outline=GOLD, width=2)


def layout_a():
    """Candidate A: navy passport document, stamp top-centre, fields below."""
    img = Image.new("RGB", (SIZE, SIZE), NAVY)
    d = ImageDraw.Draw(img)
    frame_navy(img)
    y = 62
    y += text_c(d, SIZE // 2, y, "S Y M P H O N Y",
                font("DejaVuSans-Bold.ttf", 44), GOLD_LT) + 10
    y += text_c(d, SIZE // 2, y, "Music Passport",
                font("DejaVuSerif-Bold.ttf", 58), CREAM) + 4
    y += text_c(d, SIZE // 2, y, "D E T A I L   P A S S P O R T",
                font("DejaVuSans-Bold.ttf", 30), GREY) + 18
    stamp = draw_stamp(340)
    img.paste(stamp, (SIZE // 2 - stamp.width // 2, y), stamp)
    y += 420
    y += text_c(d, SIZE // 2, y, "hsnmbrk07.ai",
                font("DejaVuSans-Bold.ttf", 56), CREAM) + 6
    y += text_c(d, SIZE // 2, y, "Prelude Pass  No. 1073",
                font("DejaVuSans-Bold.ttf", 48), GOLD_LT) + 26
    # Melody line + staff on a cream card.
    card_x, card_y, card_w, card_h = 92, y, SIZE - 184, 190
    d.rounded_rectangle([card_x, card_y, card_x + card_w, card_y + card_h],
                        radius=18, fill=CREAM)
    ty = card_y + 18
    ty += text_c(d, SIZE // 2, ty, "C5  G4  C5  E5  A5  A5  C5  C5",
                 font("DejaVuSansMono-Bold.ttf", 40), INK) + 10
    draw_staff(d, card_x + 46, ty, card_w - 92, color=INK)
    y = card_y + card_h + 30
    text_c(d, SIZE // 2, y,
           "Verified on-chain  ·  BNB Smart Chain",
           font("DejaVuSans.ttf", 26), GREY)
    text_c(d, SIZE // 2, y + 34,
           "Register block 138086493  ·  Check-in block 138086605",
           font("DejaVuSans.ttf", 24), GREY)
    return img


def layout_b():
    """Candidate B: cream paper, giant stamp hero, details in a band."""
    img = Image.new("RGB", (SIZE, SIZE), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([26, 26, SIZE - 26, SIZE - 26], outline=GOLD, width=5)
    d.rectangle([40, 40, SIZE - 40, SIZE - 40], outline=GOLD, width=2)
    y = 66
    y += text_c(d, SIZE // 2, y, "SYMPHONY  ·  MUSIC PASSPORT",
                font("DejaVuSans-Bold.ttf", 34), RED_DK) + 6
    y += text_c(d, SIZE // 2, y, "Detail Passport",
                font("DejaVuSerif-Bold.ttf", 52), INK) + 10
    stamp = draw_stamp(470)
    img.paste(stamp, (SIZE // 2 - stamp.width // 2, y), stamp)
    y += 522
    d.line([120, y, SIZE - 120, y], fill=GOLD, width=3)
    y += 22
    y += text_c(d, SIZE // 2, y, "hsnmbrk07.ai",
                font("DejaVuSans-Bold.ttf", 64), INK) + 8
    y += text_c(d, SIZE // 2, y, "Prelude Pass No. 1073",
                font("DejaVuSans-Bold.ttf", 52), RED_DK) + 24
    draw_staff(d, 150, y + 51, SIZE - 300, color=INK)
    return img


def render(layout, out_path):
    img = layout_a() if layout == "A" else layout_b()
    # Palette quantisation keeps the file small (bytes tie-break) and the
    # flat passport artwork loses nothing visible at 64 colours.
    img = img.convert("P", palette=Image.ADAPTIVE, colors=64)
    img.save(out_path, optimize=True)
    return os.path.getsize(out_path)


def main():
    layout = sys.argv[1] if len(sys.argv) > 1 else BEST
    out = sys.argv[2] if len(sys.argv) > 2 else OUT_PATH
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    n = render(layout, out)
    print(f"layout {layout}: {out} ({n} bytes)")


if __name__ == "__main__":
    main()
