#!/usr/bin/env python3
"""The World Ledger - 29 November 2026 in one page.

Draws a 1024x1024 newspaper front page as a PNG using only the
Python standard library (a hand-rolled raster canvas, a 5x7 bitmap
font and a zlib-based PNG writer). Deterministic: same bytes on
every run. Writes entry.png into MAKEFUN_OUTPUT_DIR (default
/output).
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, seven rows of five pixels each.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", ".####", ".....", ".....", "....."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": (".##..", "..#..", "...#.", "...#.", "...#.", "..#..", ".##.."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "•": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}

# ---------------------------------------------------------------- canvas

PAPER = (243, 236, 218)
INK = (26, 29, 40)
RED = (168, 30, 38)
NAVY = (24, 52, 96)
GREY = (96, 96, 92)
SKY = (168, 198, 226)
SEA = (64, 110, 160)
SAND = (214, 192, 148)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ox in range(t):
                for oy in range(t):
                    self.set(x0 + ox, y0 + oy, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            nodes = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(int(x0 + (yy - y0) * (x1 - x0) / (y1 - y0)))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for xx in range(nodes[i], nodes[i + 1] + 1):
                    self.set(xx, yy, c)

    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale, c):
        return self.text(cx - self.text_width(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        words = s.split()
        lines = []
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, c, max_w, leading=None):
        leading = leading or (9 * scale)
        for ln in self.wrap(s, scale, max_w):
            self.text(x, y, ln, scale, c)
            y += leading
        return y


def save_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


# ---------------------------------------------------------------- scene

def quake_scene(cv, x, y, w, h):
    """Coast at dawn: skyline, a cracked tower, a jet going around,
    the sea, and a seismograph trace along the bottom."""
    cv.rect(x, y, w, h, SKY)
    # dawn bands
    for i, c in enumerate([(196, 214, 234), (182, 206, 230), (168, 198, 226)]):
        cv.rect(x, y + i * 10, w, 10, c)
    cv.circle(x + w - 62, y + 32, 20, (240, 205, 105))  # low sun
    ground = y + h - 58
    # skyline silhouettes
    towers = [(0, 62, 26), (30, 88, 20), (54, 48, 30), (88, 104, 24),
              (116, 70, 20), (140, 92, 34), (178, 56, 22), (204, 84, 26),
              (234, 64, 20), (258, 96, 30), (292, 52, 22), (318, 78, 24),
              (346, 60, 28), (378, 90, 22), (404, 50, 26), (434, 72, 24),
              (462, 58, 30)]
    for tx, th, tw in towers:
        cv.rect(x + tx, ground - th, tw, th, (52, 62, 84))
    # the cracked tower: split silhouette with a paper-white zigzag
    bx, bw, bh = x + 140, 34, 92
    pts = [(bx + 16, ground - bh), (bx + 8, ground - bh + 22),
           (bx + 20, ground - bh + 40), (bx + 9, ground - bh + 58),
           (bx + 18, ground - bh + 74), (bx + 12, ground)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], PAPER, 3)
    # ground + shore
    cv.rect(x, ground, w, 10, SAND)
    cv.rect(x, ground + 10, w, h - (ground - y) - 10, SEA)
    for i in range(26):  # wave dashes, fixed pattern
        wx = x + 12 + (i * 37) % (w - 40)
        wy = ground + 15 + (i * 13) % 11
        cv.rect(wx, wy, 16, 2, (140, 178, 214))
    # jet going around: body, wing, tail, dashed climb arc
    jx, jy = x + w - 190, y + 66
    cv.poly([(jx, jy), (jx + 74, jy + 10), (jx + 74, jy + 17),
             (jx, jy + 12)], INK)
    cv.poly([(jx + 30, jy + 10), (jx + 52, jy + 30), (jx + 40, jy + 30),
             (jx + 22, jy + 12)], INK)
    cv.poly([(jx, jy), (jx - 14, jy - 12), (jx - 4, jy + 10)], INK)
    for i in range(9):
        ax = jx + 86 + i * 14
        ay = jy + 8 - i * 7
        cv.rect(ax, ay, 7, 3, (90, 100, 120))
    # seismograph strip
    sy = y + h - 30
    cv.rect(x, sy, w, 26, (250, 248, 240))
    trace = [(0, 12), (30, 12), (44, 4), (56, 21), (68, 2), (82, 23),
             (96, 6), (110, 18), (124, 11), (150, 12), (176, 9), (190, 16),
             (204, 12), (240, 12), (262, 7), (276, 15), (292, 12),
             (330, 12), (352, 10), (366, 14), (380, 12), (w - 4, 12)]
    for i in range(len(trace) - 1):
        cv.line(x + trace[i][0], sy + trace[i][1],
                x + trace[i + 1][0], sy + trace[i + 1][1], RED, 2)
    cv.frame(x, y, w, h, INK, 3)


# ---------------------------------------------------------------- page

def build():
    cv = Canvas(W, H, PAPER)
    M = 36                      # page margin
    R = W - M                   # right edge

    # top info line
    cv.text(M, 24, "SUNDAY", 2, INK)
    cv.text_c(W // 2, 24, "29 NOVEMBER 2026", 2, INK)
    rtxt = "ONE PAGE - THE WHOLE DAY"
    cv.text(R - cv.text_width(rtxt, 2), 24, rtxt, 2, INK)
    cv.rect(M, 46, W - 2 * M, 3, INK)

    # masthead
    cv.text_c(W // 2, 60, "THE WORLD LEDGER", 10, INK)
    cv.rect(M, 140, W - 2 * M, 5, INK)
    cv.rect(M, 149, W - 2 * M, 2, INK)

    # dateline band
    cv.rect(M, 160, W - 2 * M, 34, INK)
    cv.text_c(W // 2, 170, "SUNDAY 29 NOVEMBER 2026 - ALL THE DAY'S NEWS "
                           "ON ONE PAGE - LATE FINAL", 2, PAPER)

    # ---------------- lead story (left column)
    LX = M
    LW = 586
    y = 214
    cv.text(LX, y, "EARTHQUAKE - LOS ANGELES", 3, RED)
    y += 28
    cv.text(LX, y, "QUAKE RATTLES", 7, INK)
    y += 52
    cv.text(LX, y, "LOS ANGELES", 7, INK)
    y += 56
    y = cv.para(LX, y, "A MAGNITUDE 5.0 EARTHQUAKE OFF THE SOUTHERN "
                       "CALIFORNIA COAST SHOOK LOS ANGELES BEFORE DAWN, "
                       "FORCING A DELTA JET TO ABANDON ITS LANDING AT LAX.",
                2, INK, LW)
    y += 8
    quake_scene(cv, LX, y, LW, 178)
    y += 186
    y = cv.para(LX, y, "THE US GEOLOGICAL SURVEY PUT THE EPICENTRE OFF "
                       "MANHATTAN BEACH. A REFINERY FIRE WAS REPORTED; "
                       "NO DEATHS WERE KNOWN BY MIDDAY.", 2, INK, LW)
    lead_bottom = y

    # ---------------- right rail
    RX = 654
    RW = R - RX
    y = 214
    cv.text(RX, y, "GULF - OIL", 3, RED)
    y += 28
    y = cv.para(RX, y, "MISSILES OVER RIYADH AS OPEC+ MEETS", 3, INK, RW,
                leading=27)
    y += 4
    y = cv.para(RX, y, "SAUDI DEFENCES DOWNED A CRUISE MISSILE OVER "
                       "RIYADH ON SATURDAY AND TWO BALLISTIC MISSILES "
                       "AIMED AT THE EASTERN PROVINCE ON SUNDAY, AS "
                       "OPEC+ MINISTERS MET TO SET 2027 OUTPUT.",
                2, INK, RW)
    y += 10
    cv.rect(RX, y, RW, 2, GREY)
    y += 14
    cv.text(RX, y, "ISRAEL - POLITICS", 3, RED)
    y += 28
    y = cv.para(RX, y, "NETANYAHU OFFERS RIVAL ROTATING PM DEAL",
                3, INK, RW, leading=27)
    y += 4
    y = cv.para(RX, y, "AT RISK OF LOSING POWER, NETANYAHU SAID HE "
                       "WOULD HAND OVER TEMPORARILY IN A UNITY "
                       "GOVERNMENT LED FIRST BY EX-MILITARY CHIEF GADI "
                       "EISENKOT. TALKS WERE SET FOR SUNDAY.", 2, INK, RW)
    rail_bottom = y

    # ---------------- numbers strip
    y = max(lead_bottom, rail_bottom) + 12
    cv.rect(M, y, W - 2 * M, 2, INK)
    y += 10
    cv.text(M, y, "THE DAY IN NUMBERS", 2, RED)
    y += 20
    stats = [("NASDAQ WK", "+5.6%"), ("DOW JONES", "+592"),
             ("BRENT", "$95.44"), ("BLACK FRIDAY", "$13.1B"),
             ("BITCOIN", "$59,000"), ("SENSEX", "83,339")]
    colw = (W - 2 * M) // 6
    for i, (lab, val) in enumerate(stats):
        cx = M + i * colw
        cv.text(cx, y, lab, 2, GREY)
        cv.text(cx, y + 18, val, 3, NAVY)
    y += 38
    cv.rect(M, y, W - 2 * M, 2, INK)
    y += 10

    # ---------------- bottom three columns
    cols = [
        ("WAR IN UKRAINE",
         "UKRAINE HITS 40 RUSSIAN SITES",
         "KYIV STRUCK 40 RUSSIAN SITES IN 50 DAYS; MOSCOW DOWNED "
         "1,200 DRONES."),
        ("CLIMATE - ANDES",
         "EL NINO FLOODS PERU, ECUADOR",
         "EL NINO FLOODS DRENCHED THE REGION; EIGHT DIED IN A "
         "HELICOPTER CRASH."),
        ("SPORT - FOOTBALL",
         "UNITED LOSE 4-0, MADRID FALL",
         "POCHETTINO'S DEBUT TURNED SOUR. MADRID LOST 2-1; "
         "BELLINGHAM SENT OFF."),
    ]
    colw3 = (W - 2 * M - 32) // 3
    bottoms = []
    for i, (kick, head, body) in enumerate(cols):
        cx = M + i * (colw3 + 16)
        cy = y
        cv.text(cx, cy, kick, 2, RED)
        cy += 20
        cy = cv.para(cx, cy, head, 3, INK, colw3, leading=27)
        cy += 2
        cy = cv.para(cx, cy, body, 2, INK, colw3)
        bottoms.append(cy)
        if i:
            cv.rect(cx - 9, y, 1, 150, GREY)

    # ticker
    tick = ("MACY'S PARADE RUNS TWO DAYS LATE AFTER STORM • UK PENSIONS "
            "DEPT CONFIRMS CYBER ATTACK • TAIPEI MAYOR RE-ELECTED • "
            "UNITED FIDELITY BANK SEIZED • JAPAN BIRTHS RISE, FIRST IN "
            "11 YEARS • KATE'S CANCER FILM")
    lines = cv.wrap(tick, 2, W - 2 * M - 24)
    band_h = len(lines) * 18 + 16
    cv.rect(M, H - 16 - band_h, W - 2 * M, band_h, INK)
    ty = H - 16 - band_h + 8
    for ln in lines:
        cv.text_c(W // 2, ty, ln, 2, PAPER)
        ty += 18
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    save_png(cv, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
