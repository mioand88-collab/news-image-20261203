#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news poster as a 1024x1024 PNG.

Stdlib only, no network, no randomness, no clock: the same input always
produces the same bytes. A small built-in 5x7 bitmap font and a hand-rolled
PNG writer (zlib + CRC) do all the work.

Usage: python3 draw_poster.py [output.png]
"""

import struct
import sys
import zlib

# ---------------------------------------------------------------- font ----
# Each glyph is 7 rows of 5 bits, '#' = ink, '.' = empty.
_GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

# ------------------------------------------------------------- canvas ----
W, H = 1024, 1024
PAPER = (246, 241, 230)
INK = (20, 20, 20)
WHITE = (255, 255, 255)
GREY = (90, 86, 76)
RED = (179, 38, 30)
ORANGE = (214, 108, 0)
TEAL = (15, 118, 110)
BLUE = (29, 78, 216)
PURPLE = (109, 40, 217)
GREEN = (21, 128, 61)
GOLD = (184, 134, 11)
DARKBLUE = (23, 52, 96)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg[0] for _ in range(w * h * 3))
        for i in range(w * h):
            self.px[i * 3] = bg[0]
            self.px[i * 3 + 1] = bg[1]
            self.px[i * 3 + 2] = bg[2]

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, t, color):
        for ox in range(-t // 2, t // 2 + 1):
            for oy in range(-t // 2, t // 2 + 1):
                self.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, color)

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, color)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, color)

    def polygon(self, points, color):
        # Simple scanline fill for convex-ish polygons.
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for x in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.set(x, y, color)

    def text(self, x, y, s, scale, color):
        """Draw uppercase text; returns width in pixels."""
        s = s.upper()
        cx = x
        for ch in s:
            glyph = _GLYPHS.get(ch, _GLYPHS[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(
                            cx + col * scale, y + row * scale, scale, scale, color
                        )
            cx += 6 * scale
        return cx - x - scale

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_centered(self, cx, y, s, scale, color):
        w = self.text_width(s, scale)
        self.text(cx - w // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines."""
        words = s.upper().split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# -------------------------------------------------------------- png ------
def write_png(path, canvas):
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# --------------------------------------------------------- pictograms -----
def burst(cv, cx, cy, r_outer, r_inner, color, spikes=12):
    pts = []
    import math

    for i in range(spikes * 2):
        ang = i * math.pi / spikes
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((int(cx + r * math.cos(ang)), int(cy + r * math.sin(ang))))
    cv.polygon(pts, color)


def draw_kyiv(cv, x, y, w, h):
    # A shopping centre block with a blast bursting from its roof.
    bx, by = x + 40, y + 78
    bw, bh = w - 80, 92
    cv.rect(bx, by, bw, bh, (70, 70, 78))
    cv.rect(bx, by, bw, 10, (44, 44, 52))
    for i in range(6):
        cv.rect(bx + 12 + i * 34, by + 24, 22, 26, (255, 214, 120))
    for i in range(6):
        cv.rect(bx + 12 + i * 34, by + 58, 22, 26, (200, 210, 225))
    cv.rect(bx + 78, by + bh - 26, 34, 26, INK)
    burst(cv, x + w // 2, y + 52, 58, 26, ORANGE)
    burst(cv, x + w // 2, y + 52, 34, 16, (255, 214, 60))
    cv.circle(x + w // 2, y + 52, 12, RED)
    # falling debris
    cv.rect(x + 52, y + 34, 10, 10, RED)
    cv.rect(x + w - 66, y + 44, 8, 8, ORANGE)
    cv.rect(x + w - 96, y + 22, 6, 6, INK)


def draw_hormuz(cv, x, y, w, h):
    # An oil tanker on the sea, flame rising from its deck.
    hx, hy = x + 30, y + 96
    cv.polygon([(hx, hy), (hx + w - 60, hy), (hx + w - 84, hy + 44),
                (hx + 24, hy + 44)], (120, 30, 24))
    cv.rect(hx + 30, hy - 34, 60, 34, (200, 60, 40))
    cv.rect(hx + 110, hy - 34, 60, 34, (200, 60, 40))
    cv.rect(hx + 190, hy - 34, 44, 34, (200, 60, 40))
    cv.rect(hx + 60, hy - 62, 26, 28, WHITE)
    cv.rect(hx + 60, hy - 62, 26, 6, INK)
    # flame
    burst(cv, hx + 130, hy - 58, 40, 18, ORANGE)
    burst(cv, hx + 130, hy - 58, 24, 10, (255, 214, 60))
    # sea
    for i, wy in enumerate((y + 150, y + 162, y + 174)):
        col = (30, 90, 140) if i % 2 == 0 else (60, 130, 180)
        for xx in range(x + 14, x + w - 14, 26):
            cv.rect(xx, wy, 16, 4, col)
    # mine bobbing
    cv.circle(x + w - 52, y + 146, 8, INK)
    for dx, dy in ((-9, -3), (9, -3), (0, -9), (-6, 6), (6, 6)):
        cv.line(x + w - 52, y + 146, x + w - 52 + dx, y + 146 + dy, INK)


def draw_riyadh(cv, x, y, w, h):
    # A missile streaking down, stopped by a shield burst.
    cv.thick_line(x + 52, y + 16, x + 150, y + 96, 7, (90, 90, 96))
    cv.polygon([(x + 150, y + 96), (x + 128, y + 86), (x + 140, y + 116)],
               (90, 90, 96))
    cv.thick_line(x + 52, y + 16, x + 40, y + 8, 3, ORANGE)
    cv.thick_line(x + 60, y + 22, x + 46, y + 12, 3, ORANGE)
    # shield
    sx, sy = x + w - 96, y + 96
    cv.polygon([(sx, sy - 44), (sx + 52, sy - 44), (sx + 52, sy),
                (sx + 26, sy + 34), (sx, sy)], (29, 78, 216))
    cv.polygon([(sx + 6, sy - 38), (sx + 46, sy - 38), (sx + 46, sy - 2),
                (sx + 26, sy + 26), (sx + 6, sy - 2)], WHITE)
    cv.thick_line(sx + 12, sy - 18, sx + 40, sy + 6, 6, (29, 78, 216))
    cv.thick_line(sx + 40, sy - 18, sx + 12, sy + 6, 6, (29, 78, 216))
    # skyline below
    cv.rect(x + 24, y + 148, 26, 34, (70, 70, 78))
    cv.rect(x + 58, y + 132, 30, 50, (70, 70, 78))
    cv.rect(x + 96, y + 156, 22, 26, (70, 70, 78))
    cv.rect(x + 126, y + 140, 26, 42, (70, 70, 78))
    cv.rect(x + 160, y + 158, 24, 24, (70, 70, 78))
    # debris sparks
    burst(cv, x + 150, y + 96, 22, 10, (255, 214, 60), spikes=8)


def draw_huang(cv, x, y, w, h):
    # Capitol dome above a computer chip.
    cx = x + w // 2
    # dome
    cv.polygon([(cx - 52, y + 96), (cx - 52, y + 78), (cx - 30, y + 56),
                (cx + 30, y + 56), (cx + 52, y + 78), (cx + 52, y + 96)],
               (60, 70, 90))
    cv.rect(cx - 4, y + 40, 8, 18, (60, 70, 90))
    cv.circle(cx, y + 38, 6, (60, 70, 90))
    cv.rect(cx - 66, y + 96, 132, 8, (60, 70, 90))
    for i in range(5):
        cv.rect(cx - 58 + i * 26, y + 104, 12, 34, (60, 70, 90))
    cv.rect(cx - 72, y + 138, 144, 8, (60, 70, 90))
    # chip
    chip_x, chip_y = x + w - 108, y + 20
    cv.rect(chip_x, chip_y, 72, 72, (20, 20, 20))
    cv.rect(chip_x + 10, chip_y + 10, 52, 52, (16, 120, 90))
    cv.rect(chip_x + 24, chip_y + 24, 24, 24, (20, 20, 20))
    for i in range(4):
        cv.rect(chip_x + 10 + i * 16, chip_y - 10, 6, 10, (20, 20, 20))
        cv.rect(chip_x + 10 + i * 16, chip_y + 72, 6, 10, (20, 20, 20))
        cv.rect(chip_x - 10, chip_y + 10 + i * 16, 10, 6, (20, 20, 20))
        cv.rect(chip_x + 72, chip_y + 10 + i * 16, 10, 6, (20, 20, 20))
    # gavel lines / question mark
    cv.text(x + 24, y + 24, "?", 6, RED)


def draw_bitcoin(cv, x, y, w, h):
    # A gold coin marked B, with a red falling chart.
    cx, cy = x + 84, y + 96
    cv.circle(cx, cy, 62, GOLD)
    cv.circle(cx, cy, 52, (255, 196, 0))
    cv.text(cx - 27, cy - 30, "B", 6, (120, 80, 0))
    # falling chart
    pts = [(x + 168, y + 36), (x + 210, y + 66), (x + 238, y + 56),
           (x + 282, y + 110), (x + 306, y + 96)]
    for i in range(len(pts) - 1):
        cv.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 6, RED)
    # arrow head
    cv.polygon([(x + 306, y + 96), (x + 286, y + 92), (x + 300, y + 116)], RED)
    cv.text(x + 168, y + 128, "-14%", 4, RED)
    cv.text(x + 168, y + 158, "IN A DAY", 3, GREY)


def draw_denmark_france(cv, x, y, w, h):
    # Denmark's red flag with white cross beside France's tricolore,
    # joined over a shield.
    fx, fy = x + 34, y + 40
    # Denmark
    cv.rect(fx, fy, 108, 72, (200, 16, 46))
    cv.rect(fx + 32, fy, 18, 72, WHITE)
    cv.rect(fx, fy + 27, 108, 18, WHITE)
    # France
    cv.rect(fx + 150, fy, 108, 72, WHITE)
    cv.rect(fx + 150, fy, 36, 72, (0, 85, 164))
    cv.rect(fx + 222, fy, 36, 72, (239, 65, 53))
    # thin outline around the tricolore so the white stripe reads
    cv.rect(fx + 150, fy, 108, 2, INK)
    cv.rect(fx + 150, fy + 70, 108, 2, INK)
    cv.rect(fx + 150, fy, 2, 72, INK)
    cv.rect(fx + 256, fy, 2, 72, INK)
    # shield below
    sx, sy = x + w // 2 - 40, y + 128
    cv.polygon([(sx, sy), (sx + 80, sy), (sx + 80, sy + 30),
                (sx + 40, sy + 62), (sx, sy + 30)], (23, 52, 96))
    cv.polygon([(sx + 6, sy + 5), (sx + 74, sy + 5), (sx + 74, sy + 28),
                (sx + 40, sy + 54), (sx + 6, sy + 28)], WHITE)
    cv.text(sx + 16, sy + 12, "N", 4, (23, 52, 96))


# ------------------------------------------------------------ layout -----
PANELS = [
    {
        "kicker": "KYIV, UKRAINE",
        "accent": RED,
        "headline": "MISSILE HITS KYIV MALL",
        "caption": "AT LEAST 4 KILLED, 26 WOUNDED IN OBOLON DISTRICT",
        "draw": draw_kyiv,
    },
    {
        "kicker": "STRAIT OF HORMUZ",
        "accent": ORANGE,
        "headline": "TANKER HITS MINE, BURNS",
        "caption": "OIL TANKER EXPLODES AFTER STRIKING A SEA MINE",
        "draw": draw_hormuz,
    },
    {
        "kicker": "RIYADH, SAUDI ARABIA",
        "accent": BLUE,
        "headline": "MISSILE SHOT DOWN OVER RIYADH",
        "caption": "HOUTHI MISSILE DOWN; DEBRIS INJURES 4",
        "draw": draw_riyadh,
    },
    {
        "kicker": "WASHINGTON, USA",
        "accent": TEAL,
        "headline": "NVIDIA CHIEF GRILLED IN SENATE",
        "caption": "HUANG GRILLED OVER CHIP SMUGGLING",
        "draw": draw_huang,
    },
    {
        "kicker": "MARKETS",
        "accent": PURPLE,
        "headline": "BITCOIN SINKS TO TWO-YEAR LOW",
        "caption": "CRYPTO FALLS AFTER US WARNING ON ENCRYPTION",
        "draw": draw_bitcoin,
    },
    {
        "kicker": "EUROPE",
        "accent": GREEN,
        "headline": "DENMARK JOINS FRENCH SHIELD",
        "caption": "COPENHAGEN SIGNS PARIS PACT",
        "draw": draw_denmark_france,
    },
]


def draw_panel(cv, px, py, pw, ph, panel):
    cv.rect(px, py, pw, ph, WHITE)
    cv.rect(px, py, pw, 8, panel["accent"])
    # border
    cv.rect(px, py, pw, 2, INK)
    cv.rect(px, py + ph - 2, pw, 2, INK)
    cv.rect(px, py, 2, ph, INK)
    cv.rect(px + pw - 2, py, 2, ph, INK)
    # pictogram
    panel["draw"](cv, px, py + 8, pw, 190)
    ty = py + 198
    # kicker
    cv.text(px + 14, ty, panel["kicker"], 2, panel["accent"])
    ty += 22
    # headline, scale 4
    for line in cv.wrap(panel["headline"], 4, pw - 28):
        cv.text(px + 14, ty, line, 4, INK)
        ty += 32
    ty += 6
    # caption, scale 2
    for line in cv.wrap(panel["caption"], 2, pw - 28):
        cv.text(px + 14, ty, line, 2, GREY)
        ty += 18


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    cv = Canvas(W, H, PAPER)

    # ---- masthead ----
    cv.text_centered(W // 2, 18, "THE WORLD IN ONE IMAGE", 4, INK)
    cv.hline(212, 58, 600, INK)
    cv.text_centered(W // 2, 68, "THURSDAY 3 DECEMBER 2026", 6, RED)
    cv.hline(212, 118, 600, INK)
    cv.text_centered(
        W // 2, 130, "SIX STORIES FROM ONE DAY - AS REPORTED THAT DAY", 3, GREY
    )

    # ---- grid ----
    gx, gy = 16, 160
    pw, ph = 322, 372
    gap = 8
    for i, panel in enumerate(PANELS):
        px = gx + (i % 3) * (pw + gap)
        py = gy + (i // 3) * (ph + gap)
        draw_panel(cv, px, py, pw, ph, panel)

    # ---- footer ----
    fy = gy + 2 * ph + gap + 12
    cv.text(16, fy, "ALSO TODAY:", 3, INK)
    cv.text(
        16, fy + 26,
        "STRONGEST EL NINO ON RECORD, SAYS WMO - HAITI FORCES RETAKE",
        2, GREY,
    )
    cv.text(16, fy + 46, "CARREFOUR SITES FROM GANGS", 2, GREY)
    cv.text(
        16, fy + 72,
        "SOURCES: REUTERS, AP, AFP, JUST SECURITY, INVESTOPEDIA",
        2, GREY,
    )

    write_png(out, cv)
    print("wrote", out)


if __name__ == "__main__":
    main()
