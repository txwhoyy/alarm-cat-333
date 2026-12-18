#!/usr/bin/env python3
"""World's worst alarm clock: a cat sleeping on it, paw on the bell.

Stdlib only. Renders a 1024x1024 flat-cartoon PNG (no text) with a tiny
scanline rasterizer at 2x supersampling, then box-downscales and encodes
PNG by hand (zlib + struct). No PIL / numpy / external packages.
"""
import math
import os
import struct
import zlib

OUT = 1024
SS = 2                      # supersample factor
W = H = OUT * SS

# Palette
INK = (43, 45, 66)          # thick cartoon outline
ORANGE = (245, 158, 66)
ORANGE_LT = (255, 178, 94)
STRIPE = (201, 106, 27)
CREAM = (255, 241, 220)
PINK = (255, 143, 163)
BLUSH = (255, 179, 167)
TEAL = (42, 157, 143)
TEAL_DK = (31, 122, 110)
TEAL_LT = (127, 209, 192)
CORAL = (239, 99, 81)
FACE = (255, 248, 231)
GOLD = (255, 201, 77)
SUN = (255, 217, 61)
WHITE = (255, 255, 255)


def _b(color):
    return bytes(color)


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    # -- low level -----------------------------------------------------
    def span(self, y, x1, x2, color):
        """Fill one horizontal run on supersampled row y."""
        if y < 0 or y >= H:
            return
        x1 = max(0, x1)
        x2 = min(W - 1, x2)
        if x2 < x1:
            return
        a = (y * W + x1) * 3
        self.buf[a:a + (x2 - x1 + 1) * 3] = _b(color) * (x2 - x1 + 1)

    def background(self, top, bottom):
        for y in range(H):
            t = y / (H - 1)
            c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
            self.span(y, 0, W - 1, c)

    # -- shapes (coords in 1024-space) ---------------------------------
    def ellipse(self, cx, cy, rx, ry, color, outline=None, ow=7):
        if outline is not None:
            self.ellipse(cx, cy, rx + ow, ry + ow, outline)
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        for y in range(int(cy - ry), int(cy + ry) + 1):
            dy = (y - cy) / ry
            if abs(dy) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - dy * dy)
            self.span(y, int(cx - dx), int(cx + dx), color)

    def circle(self, cx, cy, r, color, outline=None, ow=7):
        self.ellipse(cx, cy, r, r, color, outline, ow)

    def rrect(self, x1, y1, x2, y2, r, color, outline=None, ow=7):
        if outline is not None:
            self.rrect(x1 - ow, y1 - ow, x2 + ow, y2 + ow, r + ow, outline)
        x1, y1, x2, y2, r = x1 * SS, y1 * SS, x2 * SS, y2 * SS, r * SS
        for y in range(int(y1), int(y2) + 1):
            if y < y1 + r:
                dy = (y1 + r - y) / r
                inset = r - r * math.sqrt(max(0.0, 1.0 - dy * dy))
            elif y > y2 - r:
                dy = (y - (y2 - r)) / r
                inset = r - r * math.sqrt(max(0.0, 1.0 - dy * dy))
            else:
                inset = 0
            self.span(y, int(x1 + inset), int(x2 - inset), color)

    def polygon(self, pts, color):
        pts = [(x * SS, y * SS) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, int(xs[i]), int(xs[i + 1]), color)

    def line(self, p1, p2, width, color, outline=None):
        """Thick round-capped line via stamped circles."""
        if outline is not None:
            self.line(p1, p2, width + 14, outline)
        dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        steps = max(2, int(dist / max(2.0, width / 3.0)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(p1[0] + (p2[0] - p1[0]) * t,
                        p1[1] + (p2[1] - p1[1]) * t, width / 2.0, color)

    def curve(self, p0, p1, p2, width, color, outline=None):
        """Quadratic bezier, thick."""
        if outline is not None:
            self.curve(p0, p1, p2, width + 14, outline)
        steps = 48
        prev = None
        for i in range(steps + 1):
            t = i / steps
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
            if prev is not None:
                self.line(prev, (x, y), width, color)
            prev = (x, y)

    def arc(self, cx, cy, r, a1, a2, width, color):
        steps = max(8, int(abs(a2 - a1) / 4))
        prev = None
        for i in range(steps + 1):
            a = math.radians(a1 + (a2 - a1) * i / steps)
            p = (cx + r * math.cos(a), cy + r * math.sin(a))
            if prev is not None:
                self.line(prev, p, width, color)
            prev = p


def draw(cv):
    # Morning room: mint -> cream wall
    cv.background((191, 234, 217), (255, 240, 210))

    # Sun + clouds
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        cv.line((120 + 78 * math.cos(a), 118 + 78 * math.sin(a)),
                (120 + 104 * math.cos(a), 118 + 104 * math.sin(a)), 12, SUN)
    cv.circle(120, 118, 62, SUN, outline=INK, ow=6)
    for cx, cy, rx in ((830, 105, 95), (905, 125, 70), (770, 130, 60)):
        cv.ellipse(cx, cy, rx, 38, WHITE)
    cv.ellipse(120, 300, 70, 30, WHITE)
    cv.ellipse(175, 285, 52, 26, WHITE)

    # Bed sheet + teal blanket (cat body lump under it, right side)
    cv.rrect(-20, 748, 1044, 1044, 40, CREAM)
    cv.ellipse(745, 822, 205, 82, TEAL, outline=INK, ow=7)      # body lump
    cv.rrect(48, 800, 976, 992, 70, TEAL, outline=INK, ow=7)
    for x in range(130, 960, 120):                              # blanket dots
        cv.circle(x, 925, 13, TEAL_LT)
        cv.circle(x + 55, 868, 9, TEAL_LT)
    cv.curve((90, 845), (512, 885), (934, 845), 9, TEAL_DK)     # fold

    # ---- Alarm clock (the pillow) ----
    # Feet on the blanket
    cv.line((392, 845), (348, 935), 26, INK)
    cv.line((632, 845), (676, 935), 26, INK)
    # Bells (right one gets squashed by the paw later)
    cv.line((405, 500), (318, 445), 20, INK)
    cv.line((619, 500), (706, 445), 20, INK)
    cv.ellipse(282, 448, 92, 68, GOLD, outline=INK, ow=7)
    cv.ellipse(724, 432, 92, 68, GOLD, outline=INK, ow=7)
    cv.circle(282, 448, 14, CORAL, outline=INK, ow=5)
    cv.circle(724, 432, 14, CORAL, outline=INK, ow=5)
    # Body + face
    cv.circle(512, 640, 252, CORAL, outline=INK, ow=8)
    cv.circle(512, 640, 218, FACE, outline=INK, ow=6)
    for k in range(12):                                          # tick marks
        a = math.radians(k * 30 - 90)
        r1 = 182 if k % 3 == 0 else 192
        cv.line((512 + r1 * math.cos(a), 640 + r1 * math.sin(a)),
                (512 + 204 * math.cos(a), 640 + 204 * math.sin(a)),
                13 if k % 3 == 0 else 8, INK)
    cv.line((512, 640), (512, 488), 17, INK)                     # minute: 12
    cv.line((512, 640), (424, 716), 21, INK)                     # hour: 7
    cv.circle(512, 640, 22, CORAL, outline=INK, ow=5)

    # Left paw draped over the clock's left edge
    cv.curve((330, 560), (268, 610), (282, 692), 62, ORANGE, outline=INK)
    cv.ellipse(284, 700, 46, 54, ORANGE, outline=INK, ow=6)
    cv.line((262, 728), (262, 748), 7, STRIPE)
    cv.line((288, 734), (288, 754), 7, STRIPE)

    # ---- Cat head resting on top of the clock ----
    # Ears
    for outer, inner in (
            ([(322, 205), (378, 58), (468, 158)],
             [(352, 178), (386, 100), (434, 152)]),
            ([(702, 205), (646, 58), (556, 158)],
             [(672, 178), (638, 100), (590, 152)])):
        cv.polygon(outer, INK)
        cx = sum(p[0] for p in outer) / 3
        cy = sum(p[1] for p in outer) / 3
        shrunk = [(cx + (x - cx) * 0.88, cy + (y - cy) * 0.88) for x, y in outer]
        cv.polygon(shrunk, ORANGE)
        cv.polygon(inner, PINK)
    # Head
    cv.ellipse(512, 292, 252, 176, ORANGE, outline=INK, ow=8)
    # Forehead + cheek stripes
    for x in (452, 512, 572):
        cv.line((x, 132), (x, 178), 15, STRIPE)
    cv.line((288, 300), (340, 312), 13, STRIPE)
    cv.line((736, 300), (684, 312), 13, STRIPE)
    # Muzzle, blush
    cv.ellipse(512, 388, 118, 66, CREAM)
    cv.ellipse(356, 368, 44, 26, BLUSH)
    cv.ellipse(668, 368, 44, 26, BLUSH)
    # Closed sleeping eyes (happy arcs)
    cv.arc(408, 322, 46, 200, 340, 13, INK)
    cv.arc(616, 322, 46, 200, 340, 13, INK)
    # Nose + mouth
    cv.polygon([(488, 356), (536, 356), (512, 384)], PINK)
    cv.arc(488, 384, 24, 20, 160, 8, INK)
    cv.arc(536, 384, 24, 20, 160, 8, INK)
    # Whiskers
    for y1, y2 in ((352, 336), (378, 378), (404, 420)):
        cv.line((398, y1), (272, y2), 7, INK)
        cv.line((626, y1), (752, y2), 7, INK)

    # ---- Right arm reaching down, paw pressing the right bell (snooze) ----
    cv.curve((838, 915), (856, 615), (742, 478), 66, ORANGE, outline=INK)
    cv.line((812, 700), (862, 688), 14, STRIPE)                 # arm stripe
    cv.ellipse(724, 438, 88, 58, GOLD, outline=INK, ow=7)       # bell, redrawn
    cv.ellipse(724, 402, 80, 52, ORANGE, outline=INK, ow=7)     # paw on bell
    for dx in (-42, 0, 42):                                      # toe beans
        cv.ellipse(724 + dx, 372, 15, 12, PINK)
    cv.line((682, 420), (682, 442), 7, STRIPE)
    cv.line((724, 428), (724, 450), 7, STRIPE)
    cv.line((766, 420), (766, 442), 7, STRIPE)

    # Blanket front fold over the arm's base
    cv.rrect(48, 892, 976, 992, 60, TEAL)
    for x in range(130, 960, 120):
        cv.circle(x, 945, 13, TEAL_LT)
    cv.line((70, 900), (954, 900), 8, TEAL_DK)
    # Clock feet planted on the blanket front
    cv.line((402, 862), (362, 948), 26, INK)
    cv.line((622, 862), (662, 948), 26, INK)
    # Sleep bubbles drifting up from the cat (plain circles, no letters)
    for cx, cy, r in ((798, 292, 15), (842, 238, 22), (892, 176, 30)):
        cv.circle(cx, cy, r, (210, 240, 250), outline=(96, 180, 240), ow=5)
        cv.circle(cx - r * 0.35, cy - r * 0.35, max(4, r * 0.22), WHITE)


def downscale(buf):
    """2x box downscale -> raw PNG scanlines (filter 0)."""
    raw = bytearray()
    stride = W * 3
    for y in range(OUT):
        raw.append(0)
        r0 = (2 * y) * stride
        r1 = r0 + stride
        row = bytearray(OUT * 3)
        for x in range(OUT):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            o = 3 * x
            row[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            row[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            row[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
        raw += row
    return bytes(raw)


def png_bytes(raw):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0)   # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    cv = Canvas()
    draw(cv)
    data = png_bytes(downscale(cv.buf))
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        with open(path, "wb") as f:
            f.write(data)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
        with open(path, "wb") as f:
            f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
