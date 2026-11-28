#!/usr/bin/env python3
"""The World in One Day -- Saturday 28 November 2026.

Pure-stdlib program: draws one 1024x1024 PNG that sums up the day's
world news. No network, no clock, no randomness, so two runs produce
byte-identical output. Writes $MAKEFUN_OUTPUT_DIR/entry.png
(default /output).

Lead story: the blast beside a school in Kunar, Afghanistan --
10 killed, about 110 hurt, most of them children.
"""
import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ------------------------------------------------------------------ font
# 5x7 bitmap font: each glyph is 7 rows of 5 bits, '1' = ink.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '>': ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
}

STEP = 6  # 5 px glyph + 1 px gap, times scale


def text_w(text, scale):
    return len(text) * STEP * scale - scale


def draw_text(px, x, y, text, scale, color):
    """Draw text with top-left at (x, y); unknown chars become spaces."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(px, cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += STEP * scale


def draw_center(px, cx, y, text, scale, color):
    draw_text(px, cx - text_w(text, scale) // 2, y, text, scale, color)


def wrap(text, scale, max_w):
    """Greedy word wrap into lines that fit max_w pixels."""
    lines, cur = [], ''
    for word in text.split(' '):
        trial = word if not cur else cur + ' ' + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
def new_canvas():
    return bytearray([10, 20, 36] * (W * H))


def put(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(px, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def border(px, x, y, w, h, color, t=2):
    fill_rect(px, x, y, w, t, color)
    fill_rect(px, x, y + h - t, w, t, color)
    fill_rect(px, x, y, t, h, color)
    fill_rect(px, x + w - t, y, t, h, color)


def line(px, x0, y0, x1, y1, color, thick=1):
    """Bresenham line with a square brush of side `thick`."""
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        fill_rect(px, x0 - thick // 2, y0 - thick // 2, thick, thick, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def disc(px, cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(px, xx, yy, color)


# -------------------------------------------------------------------- png
def chunk(typ, data):
    c = struct.pack('>I', len(data)) + typ + data
    return c + struct.pack('>I', binascii.crc32(typ + data) & 0xFFFFFFFF)


def write_png(px, path):
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])
    blob = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(blob)


# --------------------------------------------------------------- palette
NAVY = (10, 20, 36)
PANEL = (17, 32, 54)
PANEL2 = (21, 40, 66)
WHITE = (245, 247, 250)
MUTED = (168, 184, 204)
GOLD = (232, 184, 72)
RED = (214, 72, 62)
RED_DARK = (122, 31, 31)
ORANGE = (238, 130, 48)
TEAL = (64, 190, 178)
BLUE = (86, 156, 232)
GREEN = (96, 196, 110)
PURPLE = (178, 132, 224)
PINK = (232, 110, 168)
RULE = (52, 74, 102)


# ---------------------------------------------------------------- header
def draw_header(px):
    draw_center(px, W // 2, 26, "THE WORLD IN ONE DAY", 5, WHITE)
    draw_center(px, W // 2, 72, "SATURDAY 28 NOVEMBER 2026", 2, GOLD)
    fill_rect(px, 24, 106, W - 48, 3, GOLD)


# ------------------------------------------------------------------ lead
def draw_school_blast(px, cx, cy):
    """A schoolhouse under a blast starburst: the Kunar story in one glyph."""
    # starburst rays above the roof, kept inside the lead panel
    for k in range(12):
        a = 2 * math.pi * k / 12
        x1 = int(cx + 40 * math.cos(a))
        y1 = int(cy - 52 + 40 * math.sin(a))
        x2 = int(cx + 64 * math.cos(a))
        y2 = int(cy - 52 + 64 * math.sin(a))
        line(px, x1, y1, x2, y2, GOLD if k % 2 == 0 else ORANGE, 5)
    disc(px, cx, cy - 52, 20, GOLD)
    disc(px, cx, cy - 52, 12, ORANGE)
    # roof: two sloping lines meeting at a peak
    line(px, cx - 78, cy + 6, cx, cy - 34, WHITE, 7)
    line(px, cx, cy - 34, cx + 78, cy + 6, WHITE, 7)
    # walls, door, windows
    fill_rect(px, cx - 66, cy + 6, 132, 74, PANEL2)
    border(px, cx - 66, cy + 6, 132, 74, WHITE, 3)
    fill_rect(px, cx - 12, cy + 38, 24, 42, GOLD)
    fill_rect(px, cx - 52, cy + 22, 22, 22, TEAL)
    fill_rect(px, cx + 30, cy + 22, 22, 22, TEAL)


def draw_lead(px):
    x, y, w, h = 24, 122, W - 48, 224
    fill_rect(px, x, y, w, h, RED_DARK)
    border(px, x, y, w, h, GOLD, 3)
    draw_text(px, x + 24, y + 18, "LEAD STORY - KUNAR, AFGHANISTAN", 2, GOLD)
    draw_text(px, x + 24, y + 48, "BLAST BESIDE A SCHOOL", 4, WHITE)
    draw_text(px, x + 24, y + 100, "10 KILLED - 110 HURT", 4, GOLD)
    draw_text(px, x + 24, y + 152, "MOSTLY CHILDREN - MINING EXPLOSIVES DEPOT BLEW UP", 2, WHITE)
    draw_text(px, x + 24, y + 184,
              "OFFICIALS BLAME CARELESSNESS - TOLL MAY RISE", 1, MUTED)
    draw_school_blast(px, 856, y + 118)


# ------------------------------------------------------------------ cards
CARDS = [
    ("UKRAINE", "RECORD DRONE NIGHT", "1,246 DOWNED, TRUCE BID", RED),
    ("TAIPEI", "TAIWAN VOTES AS JETS FLY OVER", "KMT HOLDS TAIPEI", ORANGE),
    ("MELBOURNE", "VICTORIA TURNS BLUE", "LABOR OUT AFTER 12 YRS", BLUE),
    ("MADRID", "SPAIN VOTES SUNDAY", "RIGHT LEADS THE POLLS", PURPLE),
    ("GAZA CITY", "MSF GUARDS KILLED", "IDF CONFIRMS THE STRIKE", GREEN),
    ("WALL STREET", "STOCKS REBOUND", "S&P +1.6% - $13.1BN DAY", PINK),
]


def draw_cards(px):
    x0, y0 = 24, 362
    cw, ch, gap = 318, 196, 12
    for i, (kicker, head, sub, accent) in enumerate(CARDS):
        cx = x0 + (i % 3) * (cw + gap)
        cy = y0 + (i // 3) * (ch + gap)
        fill_rect(px, cx, cy, cw, ch, PANEL)
        border(px, cx, cy, cw, ch, RULE, 2)
        fill_rect(px, cx, cy, cw, 8, accent)
        draw_text(px, cx + 16, cy + 22, kicker, 2, accent)
        lines = wrap(head, 3, cw - 32)
        ly = cy + 52
        for ln in lines[:2]:
            draw_text(px, cx + 16, ly, ln, 3, WHITE)
            ly += 3 * 8 + 6
        draw_text(px, cx + 16, cy + ch - 34, sub, 2, MUTED)


# --------------------------------------------------------------- numbers
NUMBERS = [
    ("1,246", "DRONES CLAIMED DOWNED"),
    ("110", "HURT IN KUNAR BLAST"),
    ("123", "CULT DEATHS RULED"),
    ("$6.3BN", "N. KOREA CRYPTO HAUL"),
]


def draw_numbers(px):
    x, y, w, h = 24, 782, W - 48, 92
    fill_rect(px, x, y, w, h, PANEL2)
    border(px, x, y, w, h, GOLD, 2)
    draw_text(px, x + 16, y + 10, "BY THE NUMBERS", 2, GOLD)
    col_w = w // 4
    for i, (big, label) in enumerate(NUMBERS):
        cx = x + i * col_w + col_w // 2
        draw_center(px, cx, y + 34, big, 4, WHITE)
        draw_center(px, cx, y + 70, label, 1, MUTED)


# ---------------------------------------------------------------- ticker
TICKER_1 = ("HOUTHI MISSILE OVER RIYADH SHOT DOWN - MYANMAR WEDDING "
            "STRIKE KILLS ABOUT 20")
TICKER_2 = ("PERU HELICOPTER CRASH KILLS 8 - UGANDA MRNA EBOLA TRIAL "
            "- US DISABLES SHIP")


def draw_ticker(px):
    x, y, w = 24, 890, W - 48
    fill_rect(px, x, y, w, 2, GOLD)
    draw_text(px, x + 8, y + 14, TICKER_1, 2, WHITE)
    draw_text(px, x + 8, y + 48, TICKER_2, 2, WHITE)
    draw_center(px, W // 2, y + 84,
                "SOURCES: REUTERS - AP - BBC - AL JAZEERA - 28 NOV 2026", 1, MUTED)


# ------------------------------------------------------------------ main
def render():
    px = new_canvas()
    draw_header(px)
    draw_lead(px)
    draw_cards(px)
    draw_numbers(px)
    draw_ticker(px)
    return px


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    # Clear only the contents of the grader-provided directory,
    # never the directory itself.
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path) or os.path.islink(path):
            os.remove(path)
    write_png(render(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
