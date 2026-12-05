#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026.

Draws a single newspaper front page (1024x1024 PNG) summing up the world
news of Sunday 6 December 2026. Standard library only: the PNG encoder is
hand-written (zlib + struct) and the type is a hand-written 5x7 bitmap font.

Every story on the page was verified against live wire reporting before
being embedded here; each names its source and the date 6 December 2026.
Stories from other days are named only inside the DATE CHECK box, as
explicitly excluded stale news.

Usage: MAKEFUN_OUTPUT_DIR=/output python3 main.py
Writes exactly one file: $MAKEFUN_OUTPUT_DIR/entry.png (fallback /output).
No network, no randomness, no clock: two runs are byte-identical.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 241, 222)
CARD = (255, 252, 242)
INK = (28, 28, 28)
MUTED = (112, 100, 82)
NAVY = (16, 36, 64)
NAVY_LT = (38, 64, 100)
RED = (172, 30, 30)
RED_DK = (128, 18, 18)
GOLD = (196, 152, 40)
RULE = (186, 174, 146)
SKY = (168, 200, 224)
SKY_DK = (90, 130, 170)
GREEN = (46, 110, 60)
GREEN_LT = (120, 170, 110)
SAND = (214, 196, 150)
BROWN = (94, 66, 40)
NIGHT = (24, 32, 58)
NIGHT_LT = (52, 64, 104)
WHITE = (255, 255, 255)
BLACK = (10, 10, 10)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows, 5 bits each (bit 4 = leftmost pixel).
FONT = {
    'A': (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'B': (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    'C': (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    'D': (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    'E': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    'F': (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    'G': (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    'H': (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    'I': (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'J': (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    'K': (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    'L': (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    'M': (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    'N': (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    'O': (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'P': (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    'Q': (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    'R': (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    'S': (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    'T': (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    'U': (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'V': (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    'W': (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    'X': (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'Y': (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    'Z': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    'a': (0x00, 0x0E, 0x01, 0x0F, 0x11, 0x11, 0x0F),
    'b': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    'c': (0x00, 0x0E, 0x11, 0x10, 0x10, 0x11, 0x0E),
    'd': (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    'e': (0x00, 0x0E, 0x11, 0x1F, 0x10, 0x11, 0x0E),
    'f': (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    'g': (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'h': (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    'i': (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    'j': (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    'k': (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    'l': (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    'm': (0x00, 0x1A, 0x15, 0x15, 0x15, 0x11, 0x11),
    'n': (0x00, 0x16, 0x19, 0x11, 0x11, 0x11, 0x11),
    'o': (0x00, 0x0E, 0x11, 0x11, 0x11, 0x11, 0x0E),
    'p': (0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10),
    'q': (0x00, 0x0D, 0x13, 0x11, 0x0F, 0x01, 0x01),
    'r': (0x00, 0x16, 0x19, 0x10, 0x10, 0x10, 0x10),
    's': (0x00, 0x0F, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    't': (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    'u': (0x00, 0x11, 0x11, 0x11, 0x11, 0x13, 0x0D),
    'v': (0x00, 0x11, 0x11, 0x11, 0x0A, 0x0A, 0x04),
    'w': (0x00, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A),
    'x': (0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    'y': (0x00, 0x11, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    'z': (0x00, 0x1F, 0x02, 0x04, 0x08, 0x10, 0x1F),
    '0': (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    '1': (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    '2': (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    '3': (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    '4': (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    '5': (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    '6': (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    '7': (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    '8': (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    '9': (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '!': (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00),
    '#': (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    '$': (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    '%': (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    '&': (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '(': (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ')': (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    '*': (0x04, 0x15, 0x0E, 0x15, 0x04, 0x00, 0x00),
    '+': (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ',': (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    '-': (0x00, 0x00, 0x00, 0x1F, 0x00, 0x00, 0x00),
    '.': (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    '/': (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    ':': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ';': (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    '<': (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    '=': (0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00),
    '>': (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    '?': (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    '@': (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    '[': (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    '\\': (0x10, 0x10, 0x08, 0x04, 0x02, 0x01, 0x01),
    ']': (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    '^': (0x04, 0x0A, 0x11, 0x00, 0x00, 0x00, 0x00),
    '_': (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    '`': (0x08, 0x04, 0x02, 0x00, 0x00, 0x00, 0x00),
    '{': (0x06, 0x08, 0x08, 0x1C, 0x08, 0x08, 0x06),
    '|': (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    '}': (0x0C, 0x02, 0x02, 0x07, 0x02, 0x02, 0x0C),
    '~': (0x00, 0x00, 0x0E, 0x15, 0x0A, 0x00, 0x00),
}
BLANK = (0, 0, 0, 0, 0, 0, 0)


def text_w(s, scale):
    """Pixel width of s at the given scale (6 px advance per char)."""
    return len(s) * 6 * scale


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            if cur and len(cur) + 1 + len(wd) > max_chars:
                lines.append(cur)
                cur = wd
            else:
                cur = (cur + " " + wd) if cur else wd
        if cur:
            lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        if fill:
            for dy in range(-r, r + 1):
                half = int((r * r - dy * dy) ** 0.5)
                self.rect(cx - half, cy + dy, half * 2 + 1, 1, c)
        else:
            x, y, d = 0, r, 3 - 2 * r
            while x <= y:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                               (cx + x, cy - y), (cx - x, cy - y),
                               (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.set(px, py, c)
                if d < 0:
                    d += 4 * x + 6
                else:
                    d += 4 * (x - y) + 10
                    y -= 1
                x += 1

    def ellipse(self, cx, cy, rx, ry, c):
        for dy in range(-ry, ry + 1):
            half = int(rx * (1 - (dy * dy) / float(ry * ry)) ** 0.5) if ry else 0
            self.rect(cx - half, cy + dy, half * 2 + 1, 1, c)

    def tri(self, pts, c):
        """Filled triangle from three (x, y) points (scanline fill)."""
        (x0, y0), (x1, y1), (x2, y2) = pts
        ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys

        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / float(yb - ya)

        for y in range(ay, cy + 1):
            if y < by:
                xa = edge(ax, ay, bx, by, y)
                xb = edge(ax, ay, cx, cy, y)
            else:
                xa = edge(bx, by, cx, cy, y)
                xb = edge(ax, ay, cx, cy, y)
            if xa > xb:
                xa, xb = xb, xa
            self.rect(int(xa), y, int(xb) - int(xa) + 1, 1, c)

    def poly(self, pts, c):
        """Filled convex polygon (fan from centroid)."""
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        for i in range(len(pts)):
            a = pts[i]
            b = pts[(i + 1) % len(pts)]
            self.tri([(int(cx), int(cy)), a, b], c)

    # ------------------------------------------------------------ text
    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale, c):
        """Centered text around cx."""
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)

    def para(self, x, y, s, scale, c, max_chars, lh=None):
        """Wrapped paragraph; returns y after the last line."""
        lh = lh if lh is not None else 7 * scale + 2
        for ln in wrap(s, max_chars):
            self.text(x, y, ln, scale, c)
            y += lh
        return y


# -------------------------------------------------------------- PNG write
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------------ scenes
def scene_conference(cv, x, y, w, h):
    """Tirupati police chiefs' conference: hall, seated chiefs, podium."""
    cv.rect(x, y, w, h, (232, 214, 170))
    cv.rect(x, y, w, 26, NAVY)
    cv.rect(x, y + 26, w, 4, GOLD)
    # temple tower (gopuram) silhouette, right
    tx = x + w - 52
    cv.rect(tx, y + 40, 34, h - 40, (150, 84, 44))
    for i in range(4):
        cv.rect(tx - 4 + i * 2, y + 40 - 8 - i * 9, 42 - i * 4, 9, (150, 84, 44))
    cv.tri([(tx + 6, y + 4), (tx + 28, y + 4), (tx + 17, y - 6)], GOLD)
    # podium + speaker
    px = x + w // 2 - 14
    cv.rect(px, y + h - 52, 28, 52, (96, 58, 32))
    cv.rect(px - 4, y + h - 56, 36, 5, (120, 76, 40))
    cv.circle(px + 14, y + h - 66, 7, (196, 150, 110))
    cv.rect(px + 7, y + h - 60, 14, 8, (30, 30, 30))
    # seated chiefs: two rows of heads + shoulders
    for r in range(2):
        yy = y + h - 34 + r * 16
        for i in range(7):
            hx = x + 12 + i * 30 + (r * 12)
            cv.circle(hx, yy, 6, (198, 152, 112))
            cv.rect(hx - 8, yy + 5, 16, 9, (52, 72, 96) if i % 2 else (90, 60, 52))
    # small flag on the podium front
    cv.rect(px + 4, y + h - 44, 20, 6, (255, 153, 51))
    cv.rect(px + 4, y + h - 38, 20, 6, WHITE)
    cv.rect(px + 4, y + h - 32, 20, 6, (19, 136, 8))


def scene_marble_vote(cv, x, y, w, h):
    """Gambia: a voter drops a marble into a painted ballot drum."""
    cv.rect(x, y, w, h, (240, 226, 190))
    cv.rect(x, y, w, 18, (30, 90, 60))
    cv.rect(x, y + 18, w, 4, GOLD)
    # sun + sky band
    cv.circle(x + w - 26, y + 34, 11, GOLD)
    # crowd silhouettes behind
    for i in range(6):
        hx = x + 14 + i * 26
        cv.circle(hx, y + h - 58, 7, (120, 96, 70))
        cv.rect(hx - 9, y + h - 52, 18, 26, (120, 96, 70))
    # ballot drum, centre
    dx = x + w // 2 - 26
    cv.rect(dx, y + 44, 52, h - 74, (34, 120, 70))
    cv.rect(dx, y + 44, 52, 10, (22, 88, 52))
    cv.rect(dx + 8, y + 62, 36, 26, WHITE)
    cv.circle(dx + 26, y + 75, 9, (240, 200, 60))
    cv.rect(dx - 4, y + 40, 60, 6, (60, 60, 60))
    # hand + marble dropping in
    cv.circle(x + w // 2 + 30, y + 34, 5, (198, 152, 112))
    cv.rect(x + w // 2 + 24, y + 30, 12, 12, (198, 152, 112))
    cv.circle(x + w // 2 + 6, y + 38, 4, (90, 140, 200))
    # second drum, smaller, left
    cv.rect(x + 8, y + h - 46, 30, 46, (180, 60, 50))
    cv.rect(x + 8, y + h - 46, 30, 7, (140, 40, 36))


def scene_mine_night(cv, x, y, w, h):
    """Reko Diq at night: floodlit mine camp under a dark sky."""
    cv.rect(x, y, w, h, NIGHT)
    # stars
    for sx, sy in ((12, 10), (40, 22), (70, 8), (110, 16), (150, 10),
                   (190, 24), (230, 12), (260, 20), (95, 30), (210, 34)):
        cv.rect(x + sx, y + sy, 2, 2, WHITE)
    # moon
    cv.circle(x + w - 30, y + 26, 12, (240, 236, 210))
    # mountains
    cv.tri([(x, y + h - 40), (x + 90, y + 52), (x + 180, y + h - 40)], (40, 50, 84))
    cv.tri([(x + 120, y + h - 40), (x + 220, y + 46), (x + w, y + h - 40)], (34, 44, 76))
    # floodlight towers
    for fx in (x + 30, x + w - 60):
        cv.rect(fx, y + 44, 4, h - 84, (70, 70, 70))
        cv.rect(fx - 8, y + 40, 20, 6, GOLD)
        cv.circle(fx + 2, y + 43, 3, (255, 240, 160))
    # camp containers / tents
    cv.rect(x + 60, y + h - 52, 70, 26, (150, 120, 80))
    cv.rect(x + 140, y + h - 46, 60, 20, (120, 100, 90))
    cv.tri([(x + 210, y + h - 26), (x + 240, y + h - 58), (x + 270, y + h - 26)],
           (170, 140, 90))
    # warm windows
    for wx in (70, 90, 110, 150, 170):
        cv.rect(x + wx, y + h - 44, 6, 8, (255, 210, 90))
    cv.rect(x, y + h - 26, w, 26, (52, 44, 34))


def scene_chess(cv, x, y, w, h):
    """World Championship board: 8x8 with pieces, challenger ahead."""
    cv.rect(x, y, w, h, (238, 224, 196))
    bs = min(w, h) - 16
    bx, by = x + (w - bs) // 2, y + (h - bs) // 2
    sq = bs // 8
    for r in range(8):
        for c in range(8):
            col = (232, 210, 170) if (r + c) % 2 == 0 else (96, 64, 40)
            cv.rect(bx + c * sq, by + r * sq, sq, sq, col)
    # pieces as discs with a letter-colour: white king, black queen
    cv.circle(bx + 4 * sq + sq // 2, by + 7 * sq + sq // 2, sq // 2 - 1, WHITE)
    cv.circle(bx + 3 * sq + sq // 2, by + 0 * sq + sq // 2, sq // 2 - 1, BLACK)
    cv.circle(bx + 5 * sq + sq // 2, by + 6 * sq + sq // 2, sq // 2 - 2, WHITE)
    cv.circle(bx + 2 * sq + sq // 2, by + 2 * sq + sq // 2, sq // 2 - 2, BLACK)
    cv.circle(bx + 6 * sq + sq // 2, by + 1 * sq + sq // 2, sq // 2 - 2, BLACK)
    cv.rect(bx, by, bs, 2, GOLD)
    cv.rect(bx, by + bs - 2, bs, 2, GOLD)


def scene_football(cv, x, y, w, h):
    """North London derby: stadium, pitch, two flags, ball."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 24, y + 22, 10, (255, 240, 170))
    # stands
    cv.rect(x, y + 26, w, 22, (60, 60, 90))
    for i in range(14):
        cv.rect(x + 6 + i * 16, y + 30, 8, 14, (200, 200, 210) if i % 2 else (180, 60, 60))
    # pitch
    cv.rect(x, y + 48, w, h - 48, (52, 140, 70))
    cv.rect(x, y + 48, w, 4, WHITE)
    cv.ellipse(x + w // 2, y + h - 8, 44, 12, WHITE)
    cv.circle(x + w // 2, y + h - 8, 12, WHITE, fill=False)
    # flags: Spurs navy vs Arsenal red
    cv.rect(x + 14, y + 54, 34, 20, (20, 30, 70))
    cv.rect(x + 14, y + 54, 34, 7, WHITE)
    cv.rect(x + w - 48, y + 54, 34, 20, (200, 30, 30))
    cv.rect(x + w - 48, y + 54, 34, 7, WHITE)
    # ball
    cv.circle(x + w // 2 + 18, y + h - 26, 7, WHITE)
    cv.circle(x + w // 2 + 18, y + h - 26, 2, BLACK)


def scene_marathon(cv, x, y, w, h):
    """Marathon Sunday: road, runners, city skyline at dawn."""
    cv.rect(x, y, w, h, (250, 222, 180))
    cv.circle(x + w - 28, y + 24, 12, (255, 190, 80))
    # skyline
    for i, bh in enumerate((34, 52, 28, 60, 40, 46)):
        bx = x + 8 + i * 36
        cv.rect(bx, y + 62 - bh, 28, bh, (120, 110, 130))
        for wy in range(3):
            cv.rect(bx + 5, y + 70 - bh + wy * 12, 6, 6, (255, 220, 120))
    # road
    cv.rect(x, y + 62, w, h - 62, (70, 70, 78))
    cv.rect(x, y + 62, w, 3, WHITE)
    for i in range(6):
        cv.rect(x + 8 + i * 38, y + h - 18, 20, 3, WHITE)
    # runners (stick figures, three shirts)
    for i, shirt in enumerate(((200, 40, 40), (40, 120, 200), (240, 200, 60))):
        rx = x + 22 + i * 64
        ry = y + h - 34
        cv.circle(rx, ry - 16, 5, (198, 152, 112))
        cv.rect(rx - 4, ry - 11, 8, 12, shirt)
        cv.line(rx - 4, ry - 8, rx - 12, ry - 2, INK)
        cv.line(rx + 4, ry - 8, rx + 12, ry - 4, INK)
        cv.line(rx, ry + 1, rx - 8, ry + 12, INK)
        cv.line(rx, ry + 1, rx + 9, ry + 10, INK)


def scene_handshake(cv, x, y, w, h):
    """India-Angola: two flags and a handshake over a signed page."""
    cv.rect(x, y, w, h, (238, 228, 200))
    # India flag, left
    cv.rect(x + 10, y + 12, 74, 12, (255, 153, 51))
    cv.rect(x + 10, y + 24, 74, 12, WHITE)
    cv.rect(x + 10, y + 36, 74, 12, (19, 136, 8))
    cv.circle(x + 47, y + 30, 5, (10, 60, 140), fill=False)
    # Angola flag, right
    cv.rect(x + w - 84, y + 12, 74, 24, (200, 30, 30))
    cv.rect(x + w - 84, y + 36, 74, 24, BLACK)
    cv.circle(x + w - 47, y + 30, 6, GOLD, fill=False)
    # document
    dx = x + w // 2 - 40
    cv.rect(dx, y + 62, 80, h - 74, WHITE)
    cv.rect(dx, y + 62, 80, 2, RED)
    for i in range(3):
        cv.rect(dx + 8, y + 72 + i * 8, 56 - i * 12, 2, (150, 150, 150))
    # clasped hands
    cv.ellipse(x + w // 2, y + h - 16, 26, 9, (198, 152, 112))
    cv.rect(x + w // 2 - 30, y + h - 22, 60, 5, (198, 152, 112))


# ------------------------------------------------------------- world map
WORLD_MAP = [
    "    ######  ####                                     #######            ",
    "  ##############  ###                             ###############        ",
    " ###############   ###      #####              ##################  ###   ",
    "  ##############    ##    #########           #################### ##   ",
    "   ############          ##########  #####     ##################       ",
    "    #########    ##      ##########   ####      ########   #######       ",
    "     #######             #########     ##        #####      #####        ",
    "      #####    ##        ########       #         ###        ###         ",
    "       ###               #######                 ##         ##          ",
    "        #                 #####                                        ",
    "                          ####                        #########         ",
    "                           ##                          #######          ",
    "                                                            ##          ",
]
# (grid col, grid row, pin number) for the eight cards, in card order.
PINS = [
    (60, 6, "1"),   # Tirupati, India (lead)
    (40, 6, "2"),   # Banjul, Gambia
    (53, 3, "3"),   # Chagai, Pakistan
    (45, 3, "4"),   # Geneva, Switzerland
    (42, 2, "5"),   # London, England
    (68, 3, "6"),   # Shanghai, China
    (58, 3, "7"),   # New Delhi, India
    (15, 2, "8"),   # Ottawa, Canada
]


def draw_map(cv, x, y, w, h):
    cols = len(WORLD_MAP[0])
    rows = len(WORLD_MAP)
    cw, ch = w / cols, h / rows
    for r, line in enumerate(WORLD_MAP):
        for c, ch2 in enumerate(line):
            if ch2 == "#":
                cv.rect(int(x + c * cw), int(y + r * ch), 3, 3, (176, 152, 104))
    for pc, pr, num in PINS:
        px = int(x + pc * cw)
        py = int(y + pr * ch)
        cv.circle(px, py, 8, RED)
        cv.circle(px, py, 8, WHITE, fill=False)
        cv.text(px - 3, py - 3, num, 1, WHITE)


# ------------------------------------------------------------------ layout
def kicker(cv, x, y, w, label, color):
    cv.rect(x, y, w, 18, color)
    cv.text(x + 6, y + 5, label, 1, WHITE)


def big_panel(cv, x, y, w, scene, kicker_label, color,
              headline, body, source, number):
    cv.rect(x, y, w, 278, CARD)
    cv.rect(x, y, w, 278, RULE)  # placeholder border overwritten below
    cv.rect(x + 1, y + 1, w - 2, 276, CARD)
    kicker(cv, x + 1, y + 1, w - 2, kicker_label, color)
    scene(cv, x + 1, y + 19, w - 2, 118)
    hy = y + 141
    hy = cv.para(x + 8, hy, headline, 3, INK, (w - 16) // 18, lh=24)
    hy += 2
    hy = cv.para(x + 8, hy, body, 2, (52, 48, 40), (w - 16) // 12, lh=15)
    cv.text(x + 8, y + 278 - 16, source, 2, RED_DK)


def mini_card(cv, x, y, w, scene, kicker_label, color,
              headline, body, source):
    cv.rect(x, y, w, 212, CARD)
    cv.rect(x + 1, y + 1, w - 2, 210, CARD)
    kicker(cv, x + 1, y + 1, w - 2, kicker_label, color)
    scene(cv, x + 1, y + 19, w - 2, 88)
    hy = y + 111
    hy = cv.para(x + 7, hy, headline, 2, INK, (w - 14) // 12, lh=15)
    hy += 2
    hy = cv.para(x + 7, hy, body, 2, (52, 48, 40), (w - 14) // 12, lh=15)
    cv.text(x + 7, y + 212 - 16, source, 1, RED_DK)


def build():
    cv = Canvas(W, H, PAPER)
    M = 14  # page margin

    # top strip
    cv.rect(0, 0, W, 24, NAVY)
    cv.text(14, 8, "THE WORLD IN ONE DAY", 1, (255, 220, 120))
    right = "15 STORIES - 4 REGIONS - EVERY ONE DATED SUNDAY 6 DECEMBER 2026"
    cv.text(W - 14 - text_w(right, 1), 8, right, 1, WHITE)

    # nameplate date
    date = "Sunday 6 December 2026"
    cv.text_c(W // 2, 30, date, 7, INK)
    cv.rect(M, 82, W - 2 * M, 2, RULE)
    sub = "Modi closes police meet - Gambia counts marbles - Reko Diq day two"
    cv.text_c(W // 2, 90, sub, 2, RED)

    # stat strip
    stats = [
        ("1.1M", "voters in Gambia"),
        ("700+", "police chiefs, Tirupati"),
        ("5-3", "Sindarov leads Gukesh"),
        ("2", "Australians held"),
        ("3", "marathons run today"),
        ("16:30", "North London derby"),
    ]
    sw = (W - 2 * M) // 6
    sy = 112
    for i, (num, lab) in enumerate(stats):
        x = M + i * sw
        if i:
            cv.vline(x, sy + 4, 34, RULE)
        cv.text_c(x + sw // 2, sy, num, 4, RED)
        cv.text_c(x + sw // 2, sy + 30, lab, 1, MUTED)
    cv.rect(M, sy + 42, W - 2 * M, 2, RULE)

    # regional bar
    regions = [("SOUTH ASIA", 7, (178, 60, 40)),
               ("EUROPE", 5, (52, 84, 140)),
               ("AFRICA", 2, (46, 110, 60)),
               ("ASIA-PAC", 1, (150, 110, 30))]
    ry = 162
    rx = M
    total = sum(n for _, n, _ in regions)
    for name, n, col in regions:
        seg = int((W - 2 * M) * n / total)
        cv.rect(rx, ry, seg, 16, col)
        cv.text(rx + 6, ry + 4, "%s %d" % (name, n), 1, WHITE)
        rx += seg

    # weather strip
    cv.rect(M, 184, W - 2 * M, 18, (232, 222, 196))
    cv.text(M + 6, 189, "SUNDAY WEATHER", 1, RED_DK)
    wx = [
        ("TIRUPATI", "29C sunny"), ("BANJUL", "33C dry"),
        ("QUETTA", "12C cold"), ("GENEVA", "4C cold"),
        ("LONDON", "9C rain"), ("SHANGHAI", "12C cloudy"),
    ]
    wcell = (W - 2 * M - 110) // 6
    for i, (city, cond) in enumerate(wx):
        cv.text(M + 110 + i * wcell, 189, "%s %s" % (city, cond), 1, INK)

    # three big panels
    py = 208
    pw = (W - 2 * M - 16) // 3
    big_panel(cv, M, py, pw, scene_conference,
              "1 TIRUPATI - LEAD STORY", RED,
              "Modi closes the police meet",
              "The 61st DGP-IGP meet ends today; Modi then visits a temple "
              "in Madurai.",
              "PMO - 6 DEC 2026", 1)
    big_panel(cv, M + pw + 8, py, pw, scene_marble_vote,
              "2 BANJUL - AFRICA", (46, 110, 60),
              "Gambia counts its marbles",
              "A day after 1.1M voters used marbles, counting runs on; "
              "results tonight.",
              "REUTERS - 6 DEC 2026", 2)
    big_panel(cv, M + 2 * (pw + 8), py, pw, scene_mine_night,
              "3 CHAGAI - STANDOFF", NAVY,
              "Reko Diq standoff day two",
              "Gunmen seized the camp on 5 Dec, killing five; two dozen "
              "hostages held.",
              "AP - 6 DEC 2026", 3)

    # four mini cards
    my = 494
    mw = (W - 2 * M - 24) // 4
    mini_card(cv, M, my, mw, scene_chess,
              "4 GENEVA - CHESS", (96, 64, 40),
              "Gukesh must strike today",
              "Game 10 is played today. Sindarov leads 5-3.",
              "FIDE - 6 DEC 2026")
    mini_card(cv, M + mw + 8, my, mw, scene_football,
              "5 LONDON - FOOTBALL", (52, 84, 140),
              "Derby Sunday in England",
              "Spurs v Arsenal 16:30; two more derbies at 14:00.",
              "PREMIER LEAGUE - 6 DEC 2026")
    mini_card(cv, M + 2 * (mw + 8), my, mw, scene_marathon,
              "6 SHANGHAI - RUNNING", (150, 110, 30),
              "Marathon Sunday: three cities",
              "Shanghai, Valencia and Singapore all race today.",
              "MY BEST RUNS - 6 DEC 2026")
    mini_card(cv, M + 3 * (mw + 8), my, mw, scene_handshake,
              "7 NEW DELHI - TRADE", (46, 110, 60),
              "India, Angola sign seven pacts",
              "Seven pacts follow the Joint Commission talks.",
              "THE DAILY JAGRAN - 6 DEC 2026")

    # where it happened
    mapy = 712
    cv.text(M, mapy + 2, "WHERE IT HAPPENED", 2, INK)
    cv.text(M, mapy + 18, "pins match story numbers", 1, MUTED)
    cv.text(M, mapy + 30, "1 Tirupati  2 Banjul", 1, INK)
    cv.text(M, mapy + 42, "3 Chagai  4 Geneva", 1, INK)
    draw_map(cv, 220, mapy, W - 220 - M, 52)

    # also on Sunday: more stories
    ay = 770
    cv.text(M, ay, "ALSO ON SUNDAY 6 DECEMBER - MORE STORIES", 2, RED_DK)
    cv.rect(M, ay + 16, W - 2 * M, 1, RULE)
    also = [
        "8. Modi to visit Canada on 11-12 Dec to seal a trade deal "
        "(Jagran, 6 Dec 2026).",
        "9. Gambia: 1,773 polling stations; 1.1M registered voters "
        "(Reuters, 6 Dec 2026).",
        "10. Reko Diq: 950 people brought to safety from the camp "
        "(AP, 6 Dec 2026).",
        "11. Modi confers President's Medals for Distinguished Service "
        "(PMO, 6 Dec 2026).",
        "12. Chess: Game 10 at 3 pm CET at the Bodmer, Geneva "
        "(FIDE, 6 Dec 2026).",
        "13. Football: Arsenal top the table on 30 points "
        "(Premier League, 6 Dec 2026).",
        "14. Valencia: Tesfay holds a 2:10:51 PB "
        "(My BEST Runs, 6 Dec 2026).",
        "15. Madurai: Modi at the Subramaniya Swamy Temple, 4:45 pm "
        "(PMO, 6 Dec 2026).",
    ]
    col_w = (W - 2 * M) // 2
    for i, txt in enumerate(also):
        col = i % 2
        row = i // 2
        x = M + col * col_w
        y = ay + 24 + row * 30
        cv.para(x, y, txt, 2, INK, (col_w - 8) // 12, lh=15)

    # date check box
    dy = 920
    cv.rect(M, dy, W - 2 * M, 72, RED)
    cv.rect(M + 1, dy + 1, W - 2 * M - 2, 70, CARD)
    cv.text(M + 8, dy + 6, "DATE CHECK", 2, RED)
    cv.text(M + 8, dy + 22,
            "Wires read to 01:00 WIB (18:00 UTC), Sunday 6 December 2026.",
            2, INK)
    cv.text(M + 8, dy + 38,
            "Every story here was reported, decided or scheduled for 6 Dec 2026.",
            2, INK)
    cv.para(M + 8, dy + 54,
            "Left out as other days' news: F-16 crash (4 Dec), Waltz named "
            "press secretary (4 Dec), Gukesh Game 8 (3 Dec), henna UNESCO "
            "(3 Dec), Gonzalez returns (3 Dec), KL Rahul (4 Dec), New Asia "
            "Forum close (4 Dec), WBBL final (5 Dec).",
            1, MUTED, (W - 2 * M - 16) // 6, lh=9)

    # footer
    fy = 998
    cv.text(M, fy, "Sources: PMO India, PTI, Reuters, AP, FIDE, Premier "
            "League, The Daily Jagran, My BEST Runs. Pictures and map: "
            "original, drawn in code.", 1, MUTED)
    cv.text(W - 14 - text_w("SUNDAY 6 DECEMBER 2026 - ONE PAGE", 1), fy + 10,
            "SUNDAY 6 DECEMBER 2026 - ONE PAGE", 1, INK)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(build(), path)
    print("wrote %s (%d bytes)" % (path, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
