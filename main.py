"""World's Worst Guard Dog: The Snack Heist (make.fun entry).

Draws one wordless 1024x1024 cartoon frame with a tiny pure-stdlib
rasterizer (no PIL in the grader image) and writes entry.png to the
output directory ($MAKEFUN_OUTPUT_DIR, default /output).
"""

import math
import os
import struct
import zlib

W = H = 1024


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * H))

    def span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        start = (y * W + x0) * 3
        self.px[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0), int(y1) + 1):
            self.span(y, x0, x1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(y, cx - dx, cx + dx, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(y, nodes[i], nodes[i + 1], color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = 40
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            pt = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], pt[0], pt[1], width, color)
            prev = pt

    def star(self, cx, cy, r_out, r_in, color):
        pts = []
        for i in range(10):
            r = r_out if i % 2 == 0 else r_in
            a = -math.pi / 2 + i * math.pi / 5
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.poly(pts, color)

    def save_png(self, path):
        raw = b"".join(
            b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3]) for y in range(H)
        )

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 6))
               + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)


# Palette
WALL = (252, 238, 205)
FLOOR = (196, 140, 92)
COUNTER = (146, 92, 58)
CABINET = (96, 142, 150)
GLASS = (205, 232, 238)
COOKIE = (196, 132, 70)
CHIP = (92, 54, 30)
TAN = (232, 178, 106)
TAN_D = (186, 128, 66)
CREAM = (255, 240, 214)
NAVY = (38, 52, 96)
GOLD = (248, 196, 64)
PINK = (248, 150, 168)
GREY = (150, 152, 160)
GREY_D = (84, 86, 98)
WHITE = (255, 255, 255)
INK = (34, 28, 26)


def cookie(cv, cx, cy, r):
    cv.circle(cx, cy, r, COOKIE)
    for dx, dy in ((-0.4, -0.3), (0.35, -0.45), (0.05, 0.15),
                   (-0.45, 0.4), (0.5, 0.35)):
        cv.circle(cx + dx * r, cy + dy * r, max(4, r * 0.16), CHIP)


def draw_scene(cv):
    # Kitchen: wall, window with moon, floor.
    cv.rect(0, 0, W - 1, 760, WALL)
    cv.rect(0, 760, W - 1, H - 1, FLOOR)
    cv.rect(64, 64, 300, 330, NAVY)
    cv.rect(64, 64, 300, 330, NAVY)
    cv.circle(238, 138, 40, (252, 240, 180))
    cv.rect(172, 64, 190, 330, WHITE)
    cv.rect(64, 188, 300, 206, WHITE)
    # Counter with cabinets and snack jars.
    cv.rect(430, 566, 1024, 622, COUNTER)
    cv.rect(452, 622, 1024, 1024, CABINET)
    for cx in (560, 740, 920):
        cv.rect(cx - 70, 660, cx + 70, 880, (84, 126, 134))
        cv.circle(cx, 690, 12, GOLD)
    # Cookie jar the heist is targeting, lid already off.
    cv.rect(806, 368, 968, 566, GLASS)
    for cx, cy in ((856, 512), (922, 500), (888, 448), (844, 444), (930, 548)):
        cookie(cv, cx, cy, 34)
    cv.ellipse(887, 368, 86, 20, GREY_D)
    cv.ellipse(640, 556, 52, 14, GREY_D)        # lid tossed aside
    cookie(cv, 600, 540, 28)
    # Wagging tail + motion arcs (pure dopey pride).
    cv.line(238, 820, 118, 700, 54, TAN)
    cv.arc(150, 640, 74, -2.4, -0.7, 12, TAN_D)
    cv.arc(150, 640, 116, -2.4, -0.7, 12, TAN_D)
    # Dog body, belly, feet.
    cv.ellipse(392, 748, 196, 238, TAN)
    cv.ellipse(400, 790, 122, 168, CREAM)
    cv.ellipse(300, 982, 92, 40, TAN)
    cv.ellipse(500, 982, 92, 40, TAN)
    # Arms lifting the raccoon toward the jar: helping, not guarding.
    cv.line(520, 700, 668, 606, 66, TAN)
    cv.line(540, 790, 690, 672, 66, TAN)
    cv.circle(676, 600, 40, TAN)
    cv.circle(698, 668, 40, TAN)
    # Head, floppy ears, muzzle, tongue out.
    cv.ellipse(248, 428, 62, 138, TAN_D)
    cv.ellipse(536, 428, 62, 138, TAN_D)
    cv.circle(392, 412, 172, TAN)
    cv.ellipse(392, 486, 104, 76, CREAM)
    cv.ellipse(392, 452, 40, 28, INK)
    cv.poly([(362, 520), (422, 520), (416, 606), (368, 606)], PINK)
    cv.line(392, 528, 392, 592, 7, (226, 110, 134))
    # Happy closed eyes and raised brows.
    cv.arc(322, 404, 34, math.pi * 1.08, math.pi * 1.92, 13, INK)
    cv.arc(462, 404, 34, math.pi * 1.08, math.pi * 1.92, 13, INK)
    cv.line(288, 344, 352, 330, 12, TAN_D)
    cv.line(432, 330, 496, 344, 12, TAN_D)
    cv.ellipse(282, 478, 36, 22, PINK)
    cv.ellipse(502, 478, 36, 22, PINK)
    # Guard cap (no lettering) and shiny badge.
    cv.ellipse(392, 268, 150, 76, NAVY)
    cv.rect(300, 268, 560, 300, NAVY)
    cv.ellipse(500, 300, 96, 22, (28, 38, 72))
    cv.star(392, 238, 30, 13, GOLD)
    cv.star(400, 690, 44, 19, GOLD)
    # Raccoon, mid-heist and thrilled about it.
    cv.line(596, 636, 496, 742, 62, GREY)       # striped tail
    cv.line(528, 688, 566, 726, 20, GREY_D)
    cv.line(560, 652, 598, 690, 20, GREY_D)
    cv.ellipse(688, 592, 122, 98, GREY)         # body
    cv.ellipse(688, 618, 76, 62, (206, 208, 214))
    cv.line(764, 532, 852, 436, 44, GREY)       # arm into the jar
    cv.circle(858, 430, 28, GREY_D)
    cookie(cv, 862, 392, 42)                    # the prize cookie
    cv.poly([(700, 440), (686, 356), (762, 408)], GREY)   # ears
    cv.poly([(820, 440), (834, 356), (758, 408)], GREY)
    cv.poly([(712, 416), (706, 376), (744, 404)], PINK)
    cv.poly([(808, 416), (814, 376), (776, 404)], PINK)
    cv.circle(760, 474, 88, GREY)               # head
    cv.ellipse(760, 470, 84, 38, GREY_D)        # bandit mask
    cv.arc(724, 474, 19, math.pi * 1.1, math.pi * 1.9, 10, WHITE)
    cv.arc(796, 474, 19, math.pi * 1.1, math.pi * 1.9, 10, WHITE)
    cv.ellipse(760, 532, 46, 32, (226, 228, 232))
    cv.ellipse(760, 514, 17, 12, INK)
    cv.arc(760, 526, 24, math.pi * 0.15, math.pi * 0.85, 8, INK)
    # Crumbs of victory on the counter.
    for cx, cy in ((640, 590), (700, 598), (930, 592), (980, 600)):
        cv.circle(cx, cy, 8, COOKIE)


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas(WALL)
    draw_scene(cv)
    cv.save_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
