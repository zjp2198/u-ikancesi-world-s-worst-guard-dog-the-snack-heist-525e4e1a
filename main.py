#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist entry.

Draws one wordless cartoon frame with the standard library
only: a huge dopey guard dog stands on its hind legs and
proudly boosts a tiny raccoon up to the cookie jar on the
kitchen counter. The raccoon's cheeks are stuffed, one paw
is in the jar, crumbs rain on the dog's nose unnoticed, and
the dog beams with its tail wagging. No text anywhere.

Writes a 1024x1024 PNG to /output/entry.png (or argv[1]).
Deterministic: same bytes every run.
"""
import math
import os
import struct
import sys
import zlib

W = H = 1024
INK = (43, 32, 28)


class Canvas:
    def __init__(self, color):
        self.px = bytearray(bytes(color) * (W * H))

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def span(self, x0, x1, y, color):
        # One slice assignment per scanline keeps the whole
        # drawing to a couple of seconds in pure Python.
        x0, x1 = max(0, int(x0)), min(W - 1, int(x1))
        if x1 < x0 or not 0 <= y < H:
            return
        i = (y * W + x0) * 3
        self.px[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def ellipse(self, cx, cy, rx, ry, color, outline=0):
        if outline:
            self.ellipse(cx, cy, rx + outline, ry + outline, INK)
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(cx - dx, cx + dx, y, color)

    def circle(self, cx, cy, r, color, outline=0):
        self.ellipse(cx, cy, r, r, color, outline)

    def rect(self, x0, y0, x1, y1, color, outline=0):
        if outline:
            self.rect(x0 - outline, y0 - outline, x1 + outline,
                      y1 + outline, INK)
        for y in range(y0, y1 + 1):
            self.span(x0, x1, y, color)

    def poly(self, pts, color, outline=0):
        if outline:
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            big = []
            for x, y in pts:
                d = math.hypot(x - cx, y - cy) or 1
                big.append((x + (x - cx) / d * outline,
                            y + (y - cy) / d * outline))
            self.poly(big, INK)
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(xs[i], xs[i + 1], y, color)

    def line(self, x0, y0, x1, y1, width, color, outline=0):
        if outline:
            self.line(x0, y0, x1, y1, width + outline * 2, INK)
        steps = int(math.hypot(x1 - x0, y1 - y0)) + 1
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                        width / 2, color)

    def arc(self, cx, cy, r, a0, a1, width, color):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], width, color)
            prev = p

    def png(self):
        raw = b"".join(
            b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
            for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data)))

        return (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw, 9))
                + chunk(b"IEND", b""))


def cookie(c, cx, cy, r):
    c.circle(cx, cy, r, (196, 132, 66), outline=5)
    for dx, dy in [(-0.4, -0.3), (0.35, -0.45), (0.1, 0.25),
                   (-0.45, 0.4), (0.5, 0.45)]:
        c.circle(cx + dx * r, cy + dy * r, max(4, r * 0.16), (92, 52, 28))


def draw():
    c = Canvas((252, 238, 205))                     # warm kitchen wall
    c.rect(0, 880, W, H, (222, 178, 128))           # floor
    c.line(0, 880, W, 880, 6, INK)
    for x in range(60, W, 170):                     # floor boards
        c.line(x, 884, x - 40, H, 4, (198, 152, 104))

    # Kitchen counter on the right, cookie jar on top.
    c.rect(690, 620, W, H, (84, 138, 140), outline=6)
    c.rect(660, 580, W, 626, (168, 108, 62), outline=6)
    c.rect(740, 700, 950, 860, (72, 122, 124), outline=5)   # cabinet door
    c.circle(925, 780, 13, (240, 205, 110), outline=4)      # knob
    c.rect(812, 408, 972, 584, (205, 233, 238), outline=6)  # glass jar
    for cx, cy in [(862, 520), (928, 512), (892, 452), (940, 560),
                   (845, 566)]:
        cookie(c, cx, cy, 34)                       # cookies show through
    c.line(830, 436, 830, 556, 10, (240, 250, 252))  # glass sheen
    c.line(812, 408, 812, 584, 7, INK)
    c.line(972, 408, 972, 584, 7, INK)
    c.line(812, 584, 972, 584, 7, INK)
    c.ellipse(892, 404, 88, 20, (120, 180, 190), outline=6)  # jar mouth
    c.ellipse(892, 400, 66, 13, (70, 96, 104))
    c.ellipse(790, 566, 52, 16, (214, 84, 74), outline=5)   # lid, cast aside
    c.circle(790, 552, 13, (214, 84, 74), outline=4)

    dog = (238, 178, 96)
    dog_dark = (196, 132, 62)
    cream = (252, 232, 196)

    # Tail wag blur: three ghost tails.
    for dx, dy, col in [(-38, -46, (246, 204, 140)),
                        (6, -70, (242, 192, 118)), (48, -52, dog)]:
        c.line(212, 800, 96 + dx, 690 + dy, 44, col, outline=5)

    # Hind legs and feet planted wide, body rearing up.
    c.line(300, 820, 258, 958, 92, dog, outline=6)
    c.line(470, 820, 528, 958, 92, dog, outline=6)
    c.ellipse(240, 972, 78, 30, dog, outline=6)
    c.ellipse(556, 972, 78, 30, dog, outline=6)
    for fx in (196, 240, 284, 512, 556, 600):       # toe lines
        c.line(fx, 952, fx, 982, 6, INK)
    c.ellipse(392, 690, 196, 252, dog, outline=7)   # body
    c.ellipse(404, 726, 128, 186, cream)           # belly

    # Head tilted up in dopey pride.
    c.ellipse(232, 392, 56, 128, dog_dark, outline=6)   # floppy ears
    c.ellipse(520, 392, 56, 128, dog_dark, outline=6)
    c.circle(378, 376, 158, dog, outline=7)
    c.ellipse(378, 300, 96, 62, (246, 198, 128))    # forehead shine
    c.ellipse(404, 452, 104, 74, cream, outline=5)  # snout
    c.ellipse(446, 420, 30, 22, INK)                # nose, up toward jar
    c.circle(436, 412, 8, (255, 255, 255))
    c.arc(404, 452, 62, 25, 130, 9, INK)            # huge grin
    c.ellipse(352, 520, 34, 58, (244, 120, 140), outline=5)  # tongue
    c.line(352, 478, 352, 548, 6, (206, 84, 108))
    c.arc(312, 356, 34, 200, 340, 11, INK)          # eyes squeezed shut
    c.arc(448, 344, 34, 200, 340, 11, INK)          #   in happy arcs
    c.arc(306, 306, 30, 210, 320, 8, dog_dark)      # raised brows
    c.arc(452, 294, 30, 220, 330, 8, dog_dark)
    c.circle(268, 448, 30, (246, 160, 130))         # blush
    c.circle(512, 436, 30, (246, 160, 130))
    for cx, cy in [(462, 372), (486, 398), (440, 388)]:  # crumbs on nose
        c.circle(cx, cy, 7, (196, 132, 66), outline=3)

    # Raccoon's striped tail hangs behind the dog's raised arms.
    grey, grey_dark = (140, 146, 158), (92, 98, 112)
    for i, (cx, cy, r) in enumerate([(500, 486, 38), (462, 524, 42),
                                      (438, 574, 44), (448, 626, 40)]):
        c.circle(cx, cy, r, grey if i % 2 else grey_dark, outline=5)

    # Front legs raised high, paws cupping the raccoon's feet.
    c.line(300, 600, 520, 452, 76, dog, outline=6)
    c.line(486, 596, 646, 500, 76, dog, outline=6)
    c.ellipse(540, 446, 58, 34, dog, outline=6)
    c.ellipse(664, 496, 58, 34, dog, outline=6)

    # The tiny thief, boosted overhead, leaning into the jar.
    c.ellipse(612, 392, 92, 108, grey, outline=6)   # body
    c.ellipse(626, 424, 56, 72, (206, 212, 220))    # belly
    c.line(576, 478, 548, 440, 40, grey, outline=5)  # feet on dog's paws
    c.line(664, 486, 662, 492, 40, grey, outline=5)
    c.poly([(618, 268), (646, 196), (682, 252)], grey, outline=5)  # ears
    c.poly([(706, 252), (752, 196), (764, 272)], grey, outline=5)
    c.poly([(634, 252), (646, 220), (664, 248)], (240, 180, 190))
    c.poly([(722, 248), (748, 220), (750, 256)], (240, 180, 190))
    c.circle(692, 320, 86, grey, outline=6)         # head
    c.ellipse(640, 372, 44, 38, (222, 226, 232), outline=4)  # stuffed cheeks
    c.ellipse(744, 372, 44, 38, (222, 226, 232), outline=4)
    c.ellipse(692, 384, 42, 32, (222, 226, 232))    # muzzle
    c.ellipse(692, 316, 84, 34, grey_dark)          # bandit mask
    c.circle(656, 316, 17, (255, 255, 255))         # wide delighted eyes
    c.circle(728, 316, 17, (255, 255, 255))
    c.circle(662, 318, 9, INK)
    c.circle(734, 318, 9, INK)
    c.circle(665, 314, 3, (255, 255, 255))
    c.circle(737, 314, 3, (255, 255, 255))
    c.ellipse(692, 368, 15, 11, INK)                # nose
    c.arc(692, 380, 26, 30, 150, 7, INK)            # smug little grin
    cookie(c, 636, 402, 20)                         # cookie peeking out
    c.line(700, 430, 858, 398, 34, grey, outline=5)  # arm deep in the jar
    c.circle(866, 398, 22, grey_dark, outline=5)
    cookie(c, 560, 330, 40)                         # spare cookie in paw
    c.line(548, 396, 556, 356, 40, grey, outline=5)
    c.circle(558, 350, 24, grey_dark, outline=5)

    # Falling crumbs and one cookie mid-air; pride sparkles.
    for cx, cy, r in [(800, 470, 9), (760, 520, 7), (716, 462, 6),
                      (668, 540, 8), (590, 560, 6), (520, 300, 7)]:
        c.circle(cx, cy, r, (196, 132, 66), outline=3)
    cookie(c, 782, 300, 30)
    for cx, cy, s in [(150, 220, 26), (600, 150, 20), (110, 420, 18)]:
        c.poly([(cx, cy - s), (cx + s // 3, cy - s // 3), (cx + s, cy),
                (cx + s // 3, cy + s // 3), (cx, cy + s),
                (cx - s // 3, cy + s // 3), (cx - s, cy),
                (cx - s // 3, cy - s // 3)], (248, 196, 84), outline=4)
    return c


def main():
    data = draw().png()
    # Gate self-check: whole PNG, 1024x1024, at most 1 MiB.
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    assert struct.unpack(">II", data[16:24]) == (1024, 1024)
    assert len(data) <= 1024 * 1024
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
