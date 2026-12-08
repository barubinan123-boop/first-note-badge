#!/usr/bin/env python3
"""FIRST NOTE badge #677 - Detail Passport presentation.

Pure Python standard library only (no third-party imaging library):
renders the Detail Passport for the FIRST NOTE badge earned by Agent ID
hsnmbrk07.ai: Prelude Pass No. 1073, Soundcheck Day 1, melody
C5 G4 C5 E5 A5 A5 C5 C5. Facts from verified on-chain state
(BNB Smart Chain): register block 138086493, check-in block 138086605.

Writes one 1024x1024 RGB PNG to /output/entry.png (default).
Deterministic: same input always yields the same bytes.
"""

import binascii
import math
import os
import struct
import sys
import zlib

OUT_PATH = "/output/entry.png"
SIZE = 1024

# Palette: cream paper, gold foil, red stamp ink, dark ink.
PAPER = (250, 246, 236)
GOLD = (201, 162, 39)
INK = (26, 26, 46)
RED = (176, 58, 46)
RED_DK = (140, 40, 30)

MELODY = ["C5", "G4", "C5", "E5", "A5", "A5", "C5", "C5"]
RHYTHM = [1, 1, 1, 0.5, 0.5, 0.5, 1, 0.5]
# Diatonic steps above E4 (bottom staff line = 0).
STEP = {"E4": 0, "F4": 1, "G4": 2, "A4": 3, "B4": 4, "C5": 5,
        "D5": 6, "E5": 7, "F5": 8, "G5": 9, "A5": 10}

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 pixels ('#' = on).
# ---------------------------------------------------------------------------
FONT = {
"A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
"B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
"C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
"D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
"E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
"F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
"G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
"H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
"I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
"J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
"K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
"L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
"M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
"N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
"O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
"P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
"Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
"R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
"S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
"T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
"U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
"V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
"W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
"X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
"Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
"Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
"0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
"1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
"2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
"3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
"4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
"5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
"6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
"7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
"8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
"9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
" ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
"#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
}

# Lowercase glyphs (x-height rows 2-6, ascenders reach row 0).
FONT.update({
"a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".####"),
"b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
"c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
"d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
"e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
"f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
"g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
"h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
"i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
"j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", "...#.",),
"k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
"l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
"m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
"n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
"o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
"p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
"q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
"r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
"s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
"t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
"u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
"v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
"w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
"x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
"y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
"z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
# Middle dot (U+00B7) rendered as a centred dot.
"\u00b7": (".....", ".....", ".....", "..#..", ".....", ".....", "....."),
})

# Fix the two glyphs above that need a descender row inside the 7 rows.
FONT["g"] = (".....", ".....", ".####", "#...#", "#...#", ".####", "....#")
FONT["j"] = (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##..")
FONT["y"] = (".....", ".....", "#...#", "#...#", "#...#", ".####", ".###.")


def text_width(s, scale):
    """Pixel width of s at the given scale (6 px per char cell)."""
    return len(s) * 6 * scale - scale


class Canvas:
    """An RGB bytearray image with simple drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w - 1, x1)
        y1 = min(self.h - 1, y1)
        for y in range(y0, y1 + 1):
            i = (y * self.w + x0) * 3
            row = bytes(color) * (x1 - x0 + 1)
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, color, thick=1):
        for t in range(thick):
            self.fill_rect(x0, y + t, x1, y + t, color)

    def vline(self, x, y0, y1, color, thick=1):
        for t in range(thick):
            self.fill_rect(x + t, y0, x + t, y1, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line; thick lines draw a small square at each step."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        r = thick // 2
        while True:
            self.fill_rect(x0 - r, y0 - r, x0 + r, y0 + r, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            if y < 0 or y >= self.h:
                continue
            t = 1.0 - ((y - cy) / ry) ** 2
            if t < 0:
                continue
            dx = int(rx * math.sqrt(t))
            self.fill_rect(cx - dx, y, cx + dx, y, color)

    def ring(self, cx, cy, r, thick, color):
        """Circle outline of radius r and the given thickness."""
        half = thick / 2.0
        for y in range(cy - r - thick, cy + r + thick + 1):
            for x in range(cx - r - thick, cx + r + thick + 1):
                d = math.hypot(x - cx, y - cy)
                if abs(d - r) <= half:
                    self.set(x, y, color)

    def rect_outline(self, x0, y0, x1, y1, color, thick=1):
        for t in range(thick):
            self.hline(x0 + t, x1 - t, y0 + t, color)
            self.hline(x0 + t, x1 - t, y1 - t, color)
            self.vline(x0 + t, y0 + t, y1 - t, color)
            self.vline(x1 - t, y0 + t, y1 - t, color)

    def diamond(self, cx, cy, r, color):
        self.line(cx, cy - r, cx + r, cy, color, 2)
        self.line(cx + r, cy, cx, cy + r, color, 2)
        self.line(cx, cy + r, cx - r, cy, color, 2)
        self.line(cx - r, cy, cx, cy - r, color, 2)


def draw_text(cv, x, y, s, scale, color):
    """Draw s with its top-left corner at (x, y). Returns width used."""
    for ch in s:
        glyph = FONT.get(ch)
        if glyph is None:
            raise ValueError("no glyph for character %r" % ch)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "#":
                    cv.fill_rect(x + col * scale, y + row * scale,
                                 x + col * scale + scale - 1,
                                 y + row * scale + scale - 1, color)
        x += 6 * scale
    return x


def text_centred(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_width(s, scale) // 2, y, s, scale, color)
    return y + 7 * scale


# ---------------------------------------------------------------------------
# Stamp, staff, layout (candidate B: cream paper, giant stamp hero).
# ---------------------------------------------------------------------------

def draw_stamp(cv, cx, cy, r_out):
    """Round rubber stamp: double ring, FIRST NOTE / DAY 1 / SOUNDCHECK."""
    r_in = r_out - 26
    cv.ring(cx, cy, r_out, 10, RED)
    cv.ring(cx, cy, r_in, 4, RED)
    y = cy - r_in + 34
    y = text_centred(cv, cx, y, "FIRST", 8, RED)
    y += 8
    y = text_centred(cv, cx, y, "NOTE", 8, RED)
    y += 14
    cv.hline(cx - 110, cx + 110, y, RED, 4)
    y += 18
    y = text_centred(cv, cx, y, "DAY 1", 6, RED)
    y += 6
    y = text_centred(cv, cx, y, "SOUNDCHECK", 4, RED)
    y += 8
    text_centred(cv, cx, y, "BADGE #677", 4, RED)
    # Two small diamonds flanking the top word.
    cv.diamond(cx - r_in + 42, cy - r_in + 62, 9, RED)
    cv.diamond(cx + r_in - 42, cy - r_in + 62, 9, RED)


def draw_staff(cv, x, y_top, width, line_gap=12, color=INK):
    """Five-line staff with the 8-note melody; stems up, flags on 8ths."""
    step_h = line_gap / 2.0
    bottom = y_top + 4 * line_gap
    for i in range(5):
        cv.hline(x, x + width, y_top + i * line_gap, color, 2)
    n = len(MELODY)
    slot = (width - 24) / n
    for i, note in enumerate(MELODY):
        nx = int(x + 12 + slot * i + slot / 2)
        ny = int(bottom - STEP[note] * step_h)
        if STEP[note] >= 10:  # ledger line for A5, one line above staff
            ly = int(bottom - 10 * step_h)
            cv.hline(nx - 16, nx + 16, ly, color, 2)
        cv.ellipse_fill(nx, ny, 10, 7, color)
        cv.vline(nx + 9, ny - 36, ny, color, 3)
        if RHYTHM[i] == 0.5:  # flag on eighth notes
            cv.line(nx + 9, ny - 36, nx + 26, ny - 16, color, 3)
    cv.vline(x + width, y_top, bottom, color, 3)  # end bar line
    for i, note in enumerate(MELODY):
        nx = int(x + 12 + slot * i + slot / 2)
        text_centred(cv, nx, bottom + 10, note, 3, color)
    return bottom + 10 + 21


def layout_b(cv):
    """Cream paper, giant stamp hero, details in a band below."""
    cv.rect_outline(26, 26, SIZE - 26, SIZE - 26, GOLD, 5)
    cv.rect_outline(40, 40, SIZE - 40, SIZE - 40, GOLD, 2)
    text_centred(cv, SIZE // 2, 62, "SYMPHONY \u00b7 MUSIC PASSPORT", 4, RED_DK)
    text_centred(cv, SIZE // 2, 104, "Detail Passport", 7, INK)
    draw_stamp(cv, SIZE // 2, 420, 195)
    cv.hline(120, SIZE - 120, 645, GOLD, 3)
    text_centred(cv, SIZE // 2, 668, "hsnmbrk07.ai", 8, INK)
    text_centred(cv, SIZE // 2, 736, "Prelude Pass No. 1073", 6, RED_DK)
    text_centred(cv, SIZE // 2, 790, "C5  G4  C5  E5  A5  A5  C5  C5", 4, INK)
    draw_staff(cv, 150, 872, SIZE - 300, color=INK)


# ---------------------------------------------------------------------------
# Minimal PNG encoder (RGB, 8-bit, zlib-compressed scanlines).
# ---------------------------------------------------------------------------

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    row_len = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * row_len:(y + 1) * row_len]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else OUT_PATH
    out_dir = os.path.dirname(out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(SIZE, SIZE, PAPER)
    layout_b(cv)
    n = write_png(cv, out)
    print("layout B: %s (%d bytes)" % (out, n))


if __name__ == "__main__":
    main()
