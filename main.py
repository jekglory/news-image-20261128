#!/usr/bin/env python3
"""The World in One Day -- Saturday 28 November 2026.

A pure-stdlib program that paints one 1024x1024 PNG summing up the
day's world news: the school blast in Kunar, the record drone night
over Ukraine, Taiwan's vote, Victoria's election, Spain's vote,
the MSF deaths in Gaza, and the Wall Street rebound. No network,
no clock, no randomness -- two runs write byte-identical PNGs.
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import binascii
import math
import os
import struct
import zlib

WIDTH, HEIGHT = 1024, 1024

# ------------------------------------------------------------- bitmap font
# Each glyph is 7 rows; each row is a 5-bit integer, bit 4 = leftmost pixel.
# '1' bits below are only a reading aid for humans: the numbers are what run.
GLYPHS = {
    'A': (14, 17, 17, 31, 17, 17, 17),
    'B': (30, 17, 17, 30, 17, 17, 30),
    'C': (14, 17, 16, 16, 16, 17, 14),
    'D': (30, 17, 17, 17, 17, 17, 30),
    'E': (31, 16, 16, 30, 16, 16, 31),
    'F': (31, 16, 16, 30, 16, 16, 16),
    'G': (14, 17, 16, 23, 17, 17, 15),
    'H': (17, 17, 17, 31, 17, 17, 17),
    'I': (14, 4, 4, 4, 4, 4, 14),
    'J': (7, 2, 2, 2, 2, 18, 12),
    'K': (17, 18, 20, 24, 20, 18, 17),
    'L': (16, 16, 16, 16, 16, 16, 31),
    'M': (17, 27, 21, 21, 17, 17, 17),
    'N': (17, 25, 21, 19, 17, 17, 17),
    'O': (14, 17, 17, 17, 17, 17, 14),
    'P': (30, 17, 17, 30, 16, 16, 16),
    'Q': (14, 17, 17, 17, 21, 18, 13),
    'R': (30, 17, 17, 30, 20, 18, 17),
    'S': (15, 16, 16, 14, 1, 1, 30),
    'T': (31, 4, 4, 4, 4, 4, 4),
    'U': (17, 17, 17, 17, 17, 17, 14),
    'V': (17, 17, 17, 17, 17, 10, 4),
    'W': (17, 17, 17, 21, 21, 27, 17),
    'X': (17, 17, 10, 4, 10, 17, 17),
    'Y': (17, 17, 10, 4, 4, 4, 4),
    'Z': (31, 1, 2, 4, 8, 16, 31),
    '0': (14, 17, 19, 21, 25, 17, 14),
    '1': (4, 12, 4, 4, 4, 4, 14),
    '2': (14, 17, 1, 6, 8, 16, 31),
    '3': (31, 2, 4, 2, 1, 17, 14),
    '4': (2, 6, 10, 18, 31, 2, 2),
    '5': (31, 16, 30, 1, 1, 17, 14),
    '6': (6, 8, 16, 30, 17, 17, 14),
    '7': (31, 1, 2, 4, 8, 8, 8),
    '8': (14, 17, 17, 14, 17, 17, 14),
    '9': (14, 17, 17, 15, 1, 2, 12),
    ' ': (0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 12, 12),
    ',': (0, 0, 0, 0, 12, 4, 8),
    ':': (0, 12, 12, 0, 12, 12, 0),
    ';': (0, 12, 12, 0, 12, 4, 8),
    '!': (4, 4, 4, 4, 4, 0, 4),
    '?': (14, 17, 1, 6, 4, 0, 4),
    "'": (4, 4, 8, 0, 0, 0, 0),
    '"': (10, 10, 0, 0, 0, 0, 0),
    '-': (0, 0, 0, 14, 0, 0, 0),
    '/': (1, 2, 2, 4, 8, 8, 16),
    '%': (25, 26, 2, 4, 8, 11, 19),
    '(': (2, 4, 8, 8, 8, 4, 2),
    ')': (8, 4, 2, 2, 2, 4, 8),
    '&': (12, 18, 20, 8, 21, 18, 13),
    '+': (0, 4, 4, 31, 4, 4, 0),
    '=': (0, 0, 31, 0, 31, 0, 0),
    '*': (0, 21, 14, 31, 14, 21, 0),
    '>': (16, 8, 4, 2, 4, 8, 16),
    '$': (4, 15, 20, 14, 5, 30, 4),
    '[': (14, 8, 8, 8, 8, 8, 14),
    ']': (14, 2, 2, 2, 2, 2, 14),
}
CELL = 6  # glyph pitch in pixels at scale 1 (5 px + 1 px gap)


def glyph_rows(ch):
    return GLYPHS.get(ch, GLYPHS[' '])


def measure(text, scale):
    """Pixel width of `text` at the given scale."""
    return len(text) * CELL * scale - scale


# ------------------------------------------------------------- pixel buffer
class Sheet:
    """An RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, bg):
        self.buf = bytearray(bytes(bg) * (WIDTH * HEIGHT))

    def dot(self, x, y, rgb):
        if 0 <= x < WIDTH and 0 <= y < HEIGHT:
            i = (y * WIDTH + x) * 3
            self.buf[i:i + 3] = bytes(rgb)

    def block(self, x, y, w, h, rgb):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(WIDTH, x + w), min(HEIGHT, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(rgb) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * WIDTH + x0) * 3
            self.buf[i:i + len(row)] = row

    def frame(self, x, y, w, h, rgb, t=2):
        self.block(x, y, w, t, rgb)
        self.block(x, y + h - t, w, t, rgb)
        self.block(x, y, t, h, rgb)
        self.block(x + w - t, y, t, h, rgb)

    def segment(self, x0, y0, x1, y1, rgb, thick=1):
        """Bresenham segment with a square brush."""
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.block(x0 - thick // 2, y0 - thick // 2, thick, thick, rgb)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def blob(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.dot(xx, yy, rgb)

    def text(self, x, y, s, scale, rgb):
        """Draw `s` with its top-left corner at (x, y)."""
        cx = x
        for ch in s:
            rows = glyph_rows(ch)
            for r in range(7):
                bits = rows[r]
                for c in range(5):
                    if bits & (1 << (4 - c)):
                        self.block(cx + c * scale, y + r * scale,
                                   scale, scale, rgb)
            cx += CELL * scale

    def centred(self, cx, y, s, scale, rgb):
        self.text(cx - measure(s, scale) // 2, y, s, scale, rgb)


def wrap_lines(s, scale, max_w):
    """Greedy word wrap; every returned line fits max_w pixels."""
    out, cur = [], ''
    for word in s.split(' '):
        trial = word if not cur else cur + ' ' + word
        if measure(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------- png encoding
def _chunk(kind, payload):
    head = struct.pack('>I', len(payload)) + kind + payload
    return head + struct.pack('>I', binascii.crc32(kind + payload) & 0xFFFFFFFF)


def save_png(sheet, path):
    ihdr = struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(HEIGHT):
        raw.append(0)
        raw += sheet.buf[y * WIDTH * 3:(y + 1) * WIDTH * 3]
    png = (b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', ihdr)
           + _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
           + _chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)


# ------------------------------------------------------------------ colours
INK_BG = (10, 20, 36)
CARD = (17, 32, 54)
CARD2 = (21, 40, 66)
PAPER = (245, 247, 250)
FAINT = (168, 184, 204)
GOLD = (232, 184, 72)
ALARM = (214, 72, 62)
ALARM_BG = (122, 31, 31)
TANGERINE = (238, 130, 48)
AQUA = (64, 190, 178)
SKY = (86, 156, 232)
LEAF = (96, 196, 110)
LILAC = (178, 132, 224)
ROSE = (232, 110, 168)
EDGE = (52, 74, 102)


# ------------------------------------------------------------------ masthead
def paint_masthead(sh):
    sh.centred(WIDTH // 2, 26, "THE WORLD IN ONE DAY", 5, PAPER)
    sh.centred(WIDTH // 2, 72, "SATURDAY 28 NOVEMBER 2026", 2, GOLD)
    sh.block(24, 106, WIDTH - 48, 3, GOLD)


# ---------------------------------------------------------------- lead story
def paint_school(sh, cx, cy):
    """Schoolhouse under a blast burst: the Kunar story as one picture."""
    for k in range(12):
        ang = 2 * math.pi * k / 12
        x1 = int(cx + 40 * math.cos(ang))
        y1 = int(cy - 52 + 40 * math.sin(ang))
        x2 = int(cx + 64 * math.cos(ang))
        y2 = int(cy - 52 + 64 * math.sin(ang))
        sh.segment(x1, y1, x2, y2, GOLD if k % 2 == 0 else TANGERINE, 5)
    sh.blob(cx, cy - 52, 20, GOLD)
    sh.blob(cx, cy - 52, 12, TANGERINE)
    sh.segment(cx - 78, cy + 6, cx, cy - 34, PAPER, 7)
    sh.segment(cx, cy - 34, cx + 78, cy + 6, PAPER, 7)
    sh.block(cx - 66, cy + 6, 132, 74, CARD2)
    sh.frame(cx - 66, cy + 6, 132, 74, PAPER, 3)
    sh.block(cx - 12, cy + 38, 24, 42, GOLD)
    sh.block(cx - 52, cy + 22, 22, 22, AQUA)
    sh.block(cx + 30, cy + 22, 22, 22, AQUA)


def paint_lead(sh):
    x, y, w, h = 24, 122, WIDTH - 48, 224
    sh.block(x, y, w, h, ALARM_BG)
    sh.frame(x, y, w, h, GOLD, 3)
    sh.text(x + 24, y + 18, "LEAD STORY - ASADABAD, KUNAR", 2, GOLD)
    sh.text(x + 24, y + 48, "BLAST BESIDE A SCHOOL", 4, PAPER)
    sh.text(x + 24, y + 100, "10 KILLED - 110 HURT", 4, GOLD)
    sh.text(x + 24, y + 152,
            "MOSTLY CHILDREN - MINING EXPLOSIVES DEPOT BLEW UP", 2, PAPER)
    sh.text(x + 24, y + 184,
            "OFFICIALS BLAME CARELESSNESS - TOLL MAY RISE", 1, FAINT)
    paint_school(sh, 856, y + 118)


# ---------------------------------------------------------------- story grid
STORIES = [
    ("UKRAINE", "RECORD DRONE NIGHT", "1,246 DOWNED, TRUCE BID", ALARM),
    ("TAIPEI", "TAIWAN VOTES AS 33 JETS FLY OVER", "KMT HOLDS TAIPEI", TANGERINE),
    ("MELBOURNE", "VICTORIA TURNS BLUE", "LABOR OUT AFTER 12 YRS", SKY),
    ("MADRID", "SPAIN VOTES SUNDAY", "RIGHT LEADS THE POLLS", LILAC),
    ("GAZA CITY", "MSF GUARDS KILLED", "IDF CONFIRMS THE STRIKE", LEAF),
    ("WALL STREET", "STOCKS REBOUND", "S&P +1.6% - $13.1BN DAY", ROSE),
]


def paint_grid(sh):
    x0, y0 = 24, 362
    cw, ch, gap = 318, 196, 12
    for i, (place, head, foot, accent) in enumerate(STORIES):
        cx = x0 + (i % 3) * (cw + gap)
        cy = y0 + (i // 3) * (ch + gap)
        sh.block(cx, cy, cw, ch, CARD)
        sh.frame(cx, cy, cw, ch, EDGE, 2)
        sh.block(cx, cy, cw, 8, accent)
        sh.text(cx + 16, cy + 22, place, 2, accent)
        ly = cy + 52
        for ln in wrap_lines(head, 3, cw - 32)[:2]:
            sh.text(cx + 16, ly, ln, 3, PAPER)
            ly += 3 * 8 + 6
        sh.text(cx + 16, cy + ch - 34, foot, 2, FAINT)


# ------------------------------------------------------------ numbers strip
FIGURES = [
    ("1,246", "DRONES CLAIMED DOWNED"),
    ("110", "HURT IN KUNAR BLAST"),
    ("123", "CULT DEATHS RULED"),
    ("$6.3BN", "N. KOREA CRYPTO HAUL"),
]


def paint_figures(sh):
    x, y, w, h = 24, 782, WIDTH - 48, 92
    sh.block(x, y, w, h, CARD2)
    sh.frame(x, y, w, h, GOLD, 2)
    sh.text(x + 16, y + 10, "BY THE NUMBERS", 2, GOLD)
    col = w // 4
    for i, (big, label) in enumerate(FIGURES):
        cx = x + i * col + col // 2
        sh.centred(cx, y + 34, big, 4, PAPER)
        sh.centred(cx, y + 70, label, 1, FAINT)


# ------------------------------------------------------------------- ticker
TICKER_TOP = ("HOUTHI MISSILE OVER RIYADH SHOT DOWN - MYANMAR WEDDING "
              "STRIKE KILLS ABOUT 20")
TICKER_BOT = ("PERU HELICOPTER CRASH KILLS 8 - UGANDA MRNA EBOLA TRIAL "
              "- US DISABLES SHIP")


def paint_ticker(sh):
    x, y, w = 24, 890, WIDTH - 48
    sh.block(x, y, w, 2, GOLD)
    sh.text(x + 8, y + 14, TICKER_TOP, 2, PAPER)
    sh.text(x + 8, y + 48, TICKER_BOT, 2, PAPER)
    sh.centred(WIDTH // 2, y + 84,
               "SOURCES: REUTERS - AP - BBC - AL JAZEERA - 28 NOV 2026",
               1, FAINT)


# ---------------------------------------------------------------------- run
def render():
    sh = Sheet(INK_BG)
    paint_masthead(sh)
    paint_lead(sh)
    paint_grid(sh)
    paint_figures(sh)
    paint_ticker(sh)
    return sh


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
    save_png(render(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
