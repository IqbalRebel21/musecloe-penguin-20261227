#!/usr/bin/env python3
"""The Penguin on the Night Shift at the Tiny Lighthouse.

One wordless picture, drawn from scratch with the Python standard library
only (no Pillow in the grader): a very large, very sleepy penguin works
the night shift alone at a lighthouse barely taller than he is. One
flipper cranks the lamp by hand, the other holds a mug of cocoa, his
nightcap has flopped over one eye, and the beam he is keeping lit falls
on two little boats fast asleep under it.

Rendered at 2x and box-downsampled for clean edges, written as a
1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (or /output/entry.png).
"""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = H = 1024          # final size
CW = W * S            # canvas size


def C(hexcode):
    return (int(hexcode[0:2], 16), int(hexcode[2:4], 16), int(hexcode[4:6], 16))


# palette: deep night blues, one warm amber light, red accents
SKY_TOP, SKY_LOW = C("0a1c3d"), C("24406b")
SEA_TOP, SEA_LOW = C("173a5e"), C("0d2440")
INK = C("141e2c")          # penguin back / outlines
INK_SOFT = C("22334a")
CREAM = C("fdf3dd")
BELLY = C("fff8ea")
RED = C("d94f3d")
RED_DARK = C("b23a2c")
AMBER = C("ffc65c")
AMBER_PALE = C("ffe6a8")
ORANGE = C("f59a3c")
TEAL = C("2e8b8b")
TEAL_DARK = C("1f6668")
ROCK = C("2b3a52")
ROCK_LIT = C("3d5170")
PINK = C("f6a9a0")
WHITE = C("ffffff")


class Canvas:
    def __init__(self):
        self.px = bytearray(CW * CW * 3)

    def _blend(self, i, col, a):
        if a >= 255:
            self.px[i], self.px[i + 1], self.px[i + 2] = col
        elif a > 0:
            ia = 255 - a
            self.px[i] = (col[0] * a + self.px[i] * ia) // 255
            self.px[i + 1] = (col[1] * a + self.px[i + 1] * ia) // 255
            self.px[i + 2] = (col[2] * a + self.px[i + 2] * ia) // 255

    def vgrad(self, y0, y1, top, low):
        """Vertical gradient band, full width."""
        for y in range(int(y0 * S), int(y1 * S)):
            t = (y / S - y0) / max(1.0, (y1 - y0))
            col = bytes((int(top[0] + (low[0] - top[0]) * t),
                         int(top[1] + (low[1] - top[1]) * t),
                         int(top[2] + (low[2] - top[2]) * t)))
            i = y * CW * 3
            self.px[i:i + CW * 3] = col * CW

    def rect(self, x0, y0, x1, y1, col, a=255):
        x0, y0, x1, y1 = (int(v * S) for v in (x0, y0, x1, y1))
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(CW, x1), min(CW, y1)
        if a >= 255:
            row = bytes(col) * (x1 - x0)
            for y in range(y0, y1):
                i = (y * CW + x0) * 3
                self.px[i:i + len(row)] = row
        else:
            for y in range(y0, y1):
                i = (y * CW + x0) * 3
                for _ in range(x0, x1):
                    self._blend(i, col, a)
                    i += 3

    def ellipse(self, cx, cy, rx, ry, col, a=255):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        y0, y1 = max(0, int(cy - ry)), min(CW - 1, int(cy + ry))
        for y in range(y0, y1 + 1):
            t = (y - cy) / ry
            if abs(t) >= 1:
                continue
            half = rx * math.sqrt(1 - t * t)
            xa, xb = max(0, int(cx - half)), min(CW - 1, int(cx + half))
            i = (y * CW + xa) * 3
            if a >= 255:
                row = bytes(col) * (xb - xa + 1)
                self.px[i:i + len(row)] = row
            else:
                for _ in range(xa, xb + 1):
                    self._blend(i, col, a)
                    i += 3

    def circle(self, cx, cy, r, col, a=255):
        self.ellipse(cx, cy, r, r, col, a)

    def ring(self, cx, cy, r, width, col, a=255):
        cx, cy, r, w = cx * S, cy * S, r * S, width * S / 2
        ro, ri = r + w, max(0.0, r - w)
        y0, y1 = max(0, int(cy - ro)), min(CW - 1, int(cy + ro))
        for y in range(y0, y1 + 1):
            dy = y - cy
            if abs(dy) >= ro:
                continue
            xo = math.sqrt(ro * ro - dy * dy)
            spans = [(cx - xo, cx + xo)]
            if abs(dy) < ri:
                xi = math.sqrt(ri * ri - dy * dy)
                spans = [(cx - xo, cx - xi), (cx + xi, cx + xo)]
            for xa_f, xb_f in spans:
                xa, xb = max(0, int(xa_f)), min(CW - 1, int(xb_f))
                i = (y * CW + xa) * 3
                if a >= 255:
                    row = bytes(col) * (xb - xa + 1)
                    self.px[i:i + len(row)] = row
                else:
                    for _ in range(xa, xb + 1):
                        self._blend(i, col, a)
                        i += 3

    def polygon(self, pts, col, a=255):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        y0, y1 = max(0, int(min(ys))), min(CW - 1, int(max(ys)))
        n = len(pts)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            nodes = []
            for k in range(n):
                x1, y1p = pts[k]
                x2, y2p = pts[(k + 1) % n]
                if (y1p <= yc < y2p) or (y2p <= yc < y1p):
                    nodes.append(x1 + (yc - y1p) / (y2p - y1p) * (x2 - x1))
            nodes.sort()
            for k in range(0, len(nodes) - 1, 2):
                xa = max(0, int(nodes[k]))
                xb = min(CW - 1, int(nodes[k + 1]))
                if xb < xa:
                    continue
                i = (y * CW + xa) * 3
                if a >= 255:
                    row = bytes(col) * (xb - xa + 1)
                    self.px[i:i + len(row)] = row
                else:
                    for _ in range(xa, xb + 1):
                        self._blend(i, col, a)
                        i += 3

    def capsule(self, x1, y1, x2, y2, width, col, a=255):
        """Thick round-ended line segment."""
        x1, y1, x2, y2, r = x1 * S, y1 * S, x2 * S, y2 * S, width * S / 2
        xa, xb = int(min(x1, x2) - r), int(max(x1, x2) + r)
        ya, yb = int(min(y1, y2) - r), int(max(y1, y2) + r)
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy or 1.0
        for y in range(max(0, ya), min(CW - 1, yb) + 1):
            i = (y * CW + max(0, xa)) * 3
            for x in range(max(0, xa), min(CW - 1, xb) + 1):
                t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
                ddx, ddy = x - (x1 + t * dx), y - (y1 + t * dy)
                if ddx * ddx + ddy * ddy <= r * r:
                    self._blend(i, col, a)
                i += 3

    def polyline(self, pts, width, col, a=255):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            self.capsule(x1, y1, x2, y2, width, col, a)

    def arc(self, cx, cy, rx, ry, a0, a1, width, col, alpha=255):
        steps = max(8, int(abs(a1 - a0) / 6))
        pts = []
        for k in range(steps + 1):
            t = math.radians(a0 + (a1 - a0) * k / steps)
            pts.append((cx + rx * math.cos(t), cy + ry * math.sin(t)))
        self.polyline(pts, width, col, alpha)

    def zzz(self, x, y, size, col, a=255):
        """A sleepy Z: top bar, diagonal, bottom bar."""
        w = max(4.0, size * 0.16)
        self.polyline([(x, y), (x + size, y), (x, y + size), (x + size, y + size)],
                      w, col, a)


def draw(cv):
    # ---- sky, stars, moon -------------------------------------------
    cv.vgrad(0, 700, SKY_TOP, SKY_LOW)
    seed = 20261227
    for _ in range(150):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = seed % 640
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        r = 1.6 + (seed % 3)
        cv.circle(x, y, r, WHITE, 90 + seed % 130)
    # crescent moon, top left
    cv.circle(118, 112, 54, AMBER_PALE)
    cv.circle(146, 96, 48, C("10264a"))

    # ---- sea ---------------------------------------------------------
    cv.vgrad(700, 1024, SEA_TOP, SEA_LOW)
    for k in range(26):                       # wave glints
        y = 728 + (k * 53) % 270
        x = (k * 197 + 60) % 980
        ln = 26 + (k * 29) % 46
        cv.capsule(x, y, x + ln, y, 5, C("7fb2d9"), 70)

    # ---- the beam (behind boats, in front of sky/sea) ----------------
    # saturated amber at honest alpha: pale alpha over navy turns grey-olive
    cv.polygon([(528, 322), (1024, 540), (1024, 880), (528, 378)], C("ffc93c"), 150)
    cv.polygon([(528, 334), (1024, 620), (1024, 812), (528, 368)], C("ffe27a"), 145)
    for k in range(12, 0, -1):                         # soft lamp glow
        cv.circle(500, 348, 24 + k * 8, AMBER, 5)

    # ---- sleepy boats in the beam ------------------------------------
    # small boat, farther out
    cv.polygon([(852, 618), (986, 618), (956, 656), (878, 656)], TEAL_DARK)
    cv.capsule(918, 618, 918, 528, 7, INK)
    cv.polygon([(922, 534), (922, 612), (972, 612)], CREAM)
    cv.circle(916, 640, 7, AMBER)                      # its little lamp
    cv.zzz(958, 540, 24, WHITE, 220)
    cv.zzz(984, 500, 32, WHITE, 240)
    # big boat, near: cabin window warm, chimney puffing sleepily
    cv.rect(828, 652, 856, 716, INK)
    cv.rect(822, 642, 862, 658, RED_DARK)
    cv.rect(758, 712, 868, 794, CREAM)
    cv.polygon([(748, 714), (878, 714), (852, 688), (774, 688)], RED_DARK)
    cv.rect(786, 730, 830, 770, AMBER)                 # lit cabin window
    cv.rect(804, 730, 812, 770, RED_DARK)
    cv.polygon([(692, 792), (948, 792), (892, 872), (742, 872)], RED)
    cv.polygon([(692, 792), (948, 792), (932, 820), (708, 820)], RED_DARK)
    cv.arc(790, 838, 17, 12, 15, 165, 6, CREAM)        # closed sleepy eye
    cv.circle(862, 842, 11, PINK, 200)                 # cheek
    cv.zzz(706, 652, 28, WHITE, 225)
    cv.zzz(748, 606, 40, WHITE, 245)
    for x, y, ln in ((700, 892, 90), (820, 908, 120), (660, 930, 70)):
        cv.capsule(x, y, x + ln, y, 6, C("9fd0ee"), 110)

    # ---- rocky island -------------------------------------------------
    cv.polygon([(0, 1024), (0, 836), (70, 772), (250, 738), (470, 742),
                (620, 782), (668, 856), (626, 1024)], ROCK)
    cv.polygon([(70, 772), (250, 738), (470, 742), (620, 782), (560, 806),
                (300, 790), (120, 806)], ROCK_LIT)
    cv.ellipse(330, 792, 240, 26, C("1c2940"), 120)    # contact shadow
    # rock facets, a warm puddle of lamplight, foam where sea meets stone
    cv.polygon([(60, 900), (220, 852), (330, 930), (180, 1000), (40, 980)], C("33465f"))
    cv.polygon([(380, 880), (540, 850), (600, 950), (440, 1010)], C("24344c"))
    for x, y, ln in ((628, 884, 44), (612, 936, 52), (596, 988, 46)):
        cv.capsule(x, y, x + ln, y, 6, C("cfe8f7"), 130)
    for x, y in ((120, 856), (470, 824), (180, 958), (520, 968)):
        cv.circle(x, y, 7, C("546b8a"))

    # ---- tiny lighthouse (barely taller than the penguin) -------------
    # tapered tower in red/cream bands
    bands = [(395, 470, RED), (470, 545, CREAM), (545, 620, RED),
             (620, 695, CREAM), (695, 772, RED)]
    for y0, y1, col in bands:
        def half(y):
            return 55 + (y - 395) * 22 / 377
        cv.polygon([(500 - half(y0), y0), (500 + half(y0), y0),
                    (500 + half(y1), y1), (500 - half(y1), y1)], col)
    cv.polygon([(500, 395), (555, 395), (577, 772), (500, 772)], INK, 36)  # shade
    # door + round windows, warm inside
    cv.polygon([(472, 772), (472, 700), (500, 678), (528, 700), (528, 772)], INK)
    cv.circle(516, 738, 6, AMBER)
    for wy in (505, 655):
        cv.circle(500, wy, 17, INK)
        cv.circle(500, wy, 12, AMBER)
    # gallery + railing
    cv.rect(428, 386, 572, 404, INK)
    for x in range(438, 566, 18):
        cv.capsule(x, 386, x, 360, 5, INK)
    cv.capsule(432, 360, 568, 360, 6, INK)
    # lamp room: glowing glass, the lamp itself, red cone roof
    cv.rect(452, 300, 548, 388, AMBER)
    cv.rect(452, 300, 548, 388, AMBER_PALE, 90)
    for x in (452, 484, 516, 548):
        cv.capsule(x, 300, x, 388, 7, INK)
    cv.capsule(452, 300, 548, 300, 8, INK)
    cv.circle(500, 346, 29, AMBER_PALE)
    cv.circle(500, 346, 16, WHITE)
    cv.polygon([(432, 304), (568, 304), (500, 228)], RED)
    cv.polygon([(500, 228), (568, 304), (500, 304)], RED_DARK)
    cv.capsule(500, 228, 500, 206, 7, INK)
    cv.circle(500, 200, 10, AMBER)

    # hand crank on the tower's side -- the lamp is penguin-powered
    cv.ring(596, 566, 44, 13, INK)
    for ang in (20, 110, 200, 290):
        t = math.radians(ang)
        cv.capsule(596, 566, 596 + 40 * math.cos(t), 566 + 40 * math.sin(t), 9, INK)
    cv.circle(596, 566, 13, RED)
    cv.capsule(596, 566, 566, 528, 11, INK)            # crank arm
    cv.circle(562, 524, 15, ORANGE)                    # handle knob

    # ---- the penguin: huge, sleepy, on duty ---------------------------
    # feet first, planted on the rock
    cv.ellipse(178, 772, 52, 19, ORANGE)
    cv.ellipse(318, 772, 52, 19, ORANGE)
    # body
    cv.ellipse(248, 548, 172, 232, INK)
    cv.ellipse(248, 548, 172, 232, INK)               # (solid silhouette)
    cv.arc(248, 548, 166, 226, -72, 38, 10, C("48688f"), 160)   # rim light
    # belly
    cv.ellipse(272, 592, 112, 172, BELLY)
    # face patch
    cv.ellipse(262, 372, 108, 98, BELLY)
    cv.ellipse(262, 300, 96, 52, INK)                 # dark cap of head
    cv.ellipse(262, 372, 108, 98, BELLY)
    # eyes: one fighting to stay open, one already gone
    cv.arc(222, 356, 19, 13, 12, 168, 7, INK)          # lid nearly shut...
    cv.ellipse(222, 374, 7, 5, INK)                    # ...one peek left
    cv.arc(308, 360, 17, 12, 10, 170, 7, INK)          # closed eye
    cv.circle(196, 402, 17, PINK, 190)                 # cheeks
    cv.circle(332, 402, 17, PINK, 190)
    # beak, pointing at his work, slightly open in a yawn
    cv.polygon([(252, 392), (316, 410), (254, 424)], ORANGE)
    cv.polygon([(256, 416), (300, 424), (258, 434)], C("d97c26"))
    # nightcap flopped over toward the closed eye, pompom swinging
    cv.ellipse(272, 282, 112, 62, TEAL)
    cv.polygon([(330, 240), (396, 292), (402, 352), (356, 356),
                (336, 296)], TEAL)
    cv.ellipse(252, 258, 84, 40, TEAL_DARK, 90)
    cv.capsule(172, 322, 356, 298, 26, CREAM)          # cap brim
    cv.capsule(388, 322, 402, 372, 20, TEAL)           # floppy tip
    cv.circle(404, 388, 24, CREAM)                     # pompom
    cv.circle(396, 380, 8, WHITE)
    # scarf: a snug band hugging the neck, tail tucked at the side
    cv.arc(262, 438, 92, 44, 8, 172, 34, RED_DARK)
    cv.arc(262, 432, 92, 44, 8, 172, 30, RED)
    cv.polygon([(330, 466), (374, 458), (386, 552), (342, 564)], RED)
    cv.polygon([(342, 538), (384, 528), (386, 552), (342, 564)], CREAM)
    # right flipper stretched out to the crank: tapered, tip past the knob
    cv.polygon([(356, 548), (548, 506), (574, 524), (386, 612)], INK)
    cv.capsule(372, 556, 536, 516, 10, C("48688f"), 130)
    cv.ellipse(566, 522, 24, 17, INK)                  # flipper tip
    cv.circle(562, 524, 13, ORANGE)                    # knob gripped on top
    # left flipper cradling the cocoa mug against his belly
    cv.polygon([(128, 540), (196, 620), (178, 676), (104, 612)], INK)
    cv.rect(150, 624, 238, 702, RED)
    cv.rect(150, 624, 238, 642, RED_DARK)
    cv.ellipse(194, 628, 44, 11, C("6b3a24"))          # cocoa surface
    cv.arc(246, 662, 22, 26, -80, 80, 11, RED_DARK)    # handle
    cv.circle(194, 672, 13, CREAM)                     # mug spot
    cv.ellipse(176, 702, 30, 14, INK)                  # flipper cupping the mug
    for x0 in (180, 210):                              # steam curls
        pts = [(x0 + 10 * math.sin(k / 2.2), 614 - k * 9) for k in range(7)]
        cv.polyline(pts, 7, C("8aa3b8"), 200)
    # one small z escaping despite his best efforts
    cv.zzz(96, 300, 30, WHITE, 200)

    # ---- alarm clock on the rock: 3 a.m., shift not over --------------
    cv.circle(96, 742, 34, CREAM)
    cv.ring(96, 742, 34, 9, RED)
    cv.circle(72, 706, 13, RED)                        # bells
    cv.circle(120, 706, 13, RED)
    cv.capsule(96, 742, 96, 718, 6, INK)               # hands at three
    cv.capsule(96, 742, 114, 742, 6, INK)
    cv.capsule(78, 772, 68, 790, 7, INK)
    cv.capsule(114, 772, 124, 790, 7, INK)


def downsample(px):
    out = bytearray(W * H * 3)
    stride = CW * 3
    for y in range(H):
        r0 = (2 * y) * stride
        r1 = r0 + stride
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            out[o] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[o + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[o + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
            o += 3
    return out


def write_png(path, rgb):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += rgb[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    cv = Canvas()
    draw(cv)
    rgb = downsample(cv.px)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        size = write_png(path, rgb)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
        size = write_png(path, rgb)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
