#!/usr/bin/env python3
"""World's Worst Alarm Clock: Wake the Cat.

A frantic little alarm clock is being used as a pillow by a huge,
blissfully sleeping orange cat. Drawn entirely with PIL shapes:
bold flat cartoon, thick outlines, no text anywhere.
"""
import os
from PIL import Image, ImageDraw

S = 2  # supersample, downscale at the end for smooth edges
W = 1024 * S

OUT = (59, 35, 20)        # dark brown outline
WALL = (178, 226, 219)    # pale mint wall
WALL_D = (150, 208, 199)
BED = (255, 244, 224)     # cream mattress
BLANKET = (38, 132, 150)  # teal blanket
BLANKET_D = (28, 104, 120)
PILLOW = (255, 252, 245)
ORANGE = (245, 154, 35)
ORANGE_D = (214, 116, 18)
CREAM = (255, 226, 178)
PINK = (244, 130, 150)
PINK_D = (222, 96, 120)
RED = (222, 58, 52)
RED_D = (178, 38, 36)
FACE = (255, 250, 235)
GOLD = (250, 196, 64)
GOLD_D = (214, 156, 32)
BLUE = (96, 180, 240)
SHADOW = (120, 178, 170)

img = Image.new("RGB", (W, W), WALL)
d = ImageDraw.Draw(img)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def ell(x0, y0, x1, y1, fill, outline=OUT, width=9):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=sc(width) if outline else 1)


def circ(cx, cy, r, fill, outline=OUT, width=9):
    ell(cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def line(pts, fill=OUT, width=9):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill,
           width=sc(width), joint="curve")
    for x, y in (pts[0], pts[-1]):  # round caps
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def poly(pts, fill, outline=OUT, width=9):
    p = [(sc(x), sc(y)) for x, y in pts]
    d.polygon(p, fill=fill)
    if outline:
        d.line(p + [p[0]], fill=outline, width=sc(width), joint="curve")


def arc(x0, y0, x1, y1, a0, a1, fill=OUT, width=9):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(width))


def rrect(x0, y0, x1, y1, rad, fill, outline=OUT, width=9):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(rad), fill=fill,
                        outline=outline, width=sc(width) if outline else 1)


# ---------------------------------------------------------------- background
# wall bands + a big soft sun-disc behind the cat for silhouette contrast
d.rectangle(box(0, 760, 1024, 1024), fill=WALL_D)
circ(600, 470, 400, (255, 240, 196), outline=None)
circ(600, 470, 400, None, outline=(240, 214, 150), width=6)

# bed: mattress, blanket, pillow
rrect(40, 690, 990, 925, 60, BED)
rrect(40, 800, 990, 925, 55, BLANKET)
for x in range(120, 980, 110):  # blanket polka dots
    circ(x, 862, 17, (255, 240, 196), outline=None)
line([(40, 800), (990, 800)], fill=BLANKET_D, width=7)
ell(560, 600, 985, 790, PILLOW)          # pillow under the cat's rear
ell(585, 622, 960, 768, None, outline=(226, 214, 196), width=6)

# soft shadow where cat + clock press into the bed
ell(90, 790, 940, 905, SHADOW, outline=None)

# ---------------------------------------------------------------- cat tail
# thick tail curling around the clock (drawn first, tip pokes out front)
arc(60, 560, 500, 900, 300, 130, fill=ORANGE, width=58)
arc(60, 560, 500, 900, 300, 130, fill=OUT, width=5)
for a0 in (330, 15, 55):  # tail stripes
    arc(60, 560, 500, 900, a0, a0 + 14, fill=ORANGE_D, width=58)

# ---------------------------------------------------------------- alarm clock
# skinny kicking legs, slipping on the mattress
line([(205, 815), (150, 880), (105, 872)], fill=OUT, width=13)
line([(320, 815), (385, 862), (430, 838)], fill=OUT, width=13)
ell(72, 848, 140, 892, RED)       # left shoe, sliding away
ell(398, 812, 468, 856, RED)      # right shoe kicking up
line([(88, 884), (150, 884)], fill=BLUE, width=6)   # slip marks
line([(70, 902), (128, 902)], fill=BLUE, width=6)

# bells + hammer (the cat's paw will squash the left bell later)
line([(190, 640), (150, 585)], fill=OUT, width=12)
line([(335, 640), (378, 585)], fill=OUT, width=12)
ell(92, 520, 215, 625, GOLD)      # left bell
ell(315, 520, 438, 625, GOLD)     # right bell
arc(112, 535, 195, 610, 120, 300, fill=GOLD_D, width=8)
arc(335, 535, 418, 610, 240, 60, fill=GOLD_D, width=8)
line([(262, 612), (262, 560)], fill=OUT, width=11)   # hammer stem
circ(262, 548, 24, RED)           # hammer ball

# clock body + face
circ(262, 722, 128, RED)
circ(262, 722, 128, None, outline=RED_D, width=5)
circ(262, 722, 104, FACE)
# tick dots (no numerals anywhere)
import math
for i in range(12):
    a = math.radians(i * 30)
    x = 262 + 88 * math.sin(a)
    y = 722 - 88 * math.cos(a)
    circ(x, y, 6 if i % 3 else 9, OUT, outline=None)
# hands, frozen near wake-up time, drawn under the panicked face
line([(262, 722), (262, 648)], fill=OUT, width=11)
line([(262, 722), (316, 756)], fill=OUT, width=13)

# panicked face: wide eyes staring up at the cat, shouting mouth
ell(196, 648, 252, 716, (255, 255, 255))
ell(276, 648, 332, 716, (255, 255, 255))
circ(224, 668, 13, OUT, outline=None)   # pupils rolled upward
circ(304, 668, 13, OUT, outline=None)
circ(229, 662, 4, (255, 255, 255), outline=None)
circ(309, 662, 4, (255, 255, 255), outline=None)
arc(192, 622, 256, 668, 200, 330, fill=OUT, width=9)   # raised brows
arc(272, 622, 336, 668, 210, 340, fill=OUT, width=9)
ell(224, 742, 304, 822, (120, 30, 34))                 # open shout
ell(240, 782, 288, 820, PINK, outline=None)            # tongue
arc(224, 742, 304, 822, 0, 360, fill=OUT, width=8)
circ(262, 722, 11, RED)                                # nose hub

# ---------------------------------------------------------------- the cat
# huge sprawled body
ell(330, 330, 975, 810, ORANGE)
ell(470, 520, 880, 800, CREAM, outline=None)           # belly
# back stripes
for x0, y0, x1, y1 in [(520, 345, 640, 520), (640, 335, 770, 515),
                       (760, 360, 880, 540)]:
    arc(x0, y0, x1, y1, 200, 320, fill=ORANGE_D, width=20)
# hind paw flopped out at the right, toe beans up
ell(800, 700, 975, 830, ORANGE)
for cx, cy in [(855, 745), (905, 735), (940, 765)]:
    circ(cx, cy, 17, PINK, outline=None)
ell(868, 768, 935, 818, PINK, outline=None)
# front leg draped over the belly
line([(560, 640), (640, 740)], fill=ORANGE, width=78)
line([(560, 640), (640, 740)], fill=OUT, width=5)
ell(592, 700, 700, 792, ORANGE)
for dx in (-28, 0, 28):
    line([(646 + dx, 716), (646 + dx, 744)], fill=ORANGE_D, width=7)

# head, resting its heavy cheek right on top of the clock
poly([(150, 300), (185, 130), (300, 235)], ORANGE)     # left ear
poly([(185, 262), (205, 175), (262, 232)], PINK, outline=None)
poly([(400, 225), (520, 120), (545, 300)], ORANGE)     # right ear
poly([(438, 228), (505, 172), (515, 262)], PINK, outline=None)
circ(345, 425, 205, ORANGE)
ell(215, 470, 480, 625, CREAM, outline=None)           # muzzle/cheek patch
# forehead stripes
for x in (300, 345, 390):
    line([(x, 238), (x, 292)], fill=ORANGE_D, width=15)
# blissfully closed eyes (happy downward arcs)
arc(205, 385, 300, 465, 15, 165, fill=OUT, width=13)
arc(395, 385, 490, 465, 15, 165, fill=OUT, width=13)
# nose, contented mouth, tongue tip poking out
poly([(325, 492), (368, 492), (346, 518)], PINK_D)
arc(300, 495, 348, 545, 10, 170, fill=OUT, width=9)
arc(346, 495, 394, 545, 10, 170, fill=OUT, width=9)
ell(330, 528, 366, 578, PINK)                          # tongue tip
line([(348, 536), (348, 566)], fill=PINK_D, width=6)
# rosy cheek + whiskers
circ(215, 520, 30, (250, 170, 140), outline=None)
for y0, y1 in [(500, 478), (525, 525), (550, 572)]:
    line([(205, y0), (95, y1)], fill=OUT, width=7)
    line([(492, y0), (600, y1)], fill=OUT, width=7)

# heavy front paw pressing the left bell down like a snooze button
line([(430, 560), (300, 575), (185, 560)], fill=ORANGE, width=92)
ell(105, 505, 265, 625, ORANGE)                        # paw squashing bell
for dx in (-42, 0, 42):
    line([(185 + dx, 528), (185 + dx, 560)], fill=ORANGE_D, width=8)
arc(105, 505, 265, 625, 20, 200, fill=OUT, width=9)

# clock's skinny arms pushing uselessly against the cat's cheek
line([(150, 700), (95, 610), (150, 545)], fill=OUT, width=13)
line([(378, 700), (455, 625), (470, 560)], fill=OUT, width=13)
for cx, cy in [(152, 538), (472, 552)]:                # little pushing hands
    circ(cx, cy, 21, FACE)
    for dx in (-14, 0, 14):
        line([(cx + dx, cy - 16), (cx + dx, cy - 34)], fill=OUT, width=7)

# squash wrinkles where the heavy cheek flattens onto the clock,
# plus strain ticks on the clock's trembling arms and a drool bubble
arc(240, 555, 430, 665, 25, 130, fill=ORANGE_D, width=10)
arc(275, 580, 415, 675, 30, 120, fill=ORANGE_D, width=8)
for x, y in [(112, 648), (98, 600), (432, 668), (462, 612)]:
    line([(x - 16, y), (x + 16, y - 12)], fill=RED, width=8)
circ(392, 560, 16, (210, 240, 250), outline=BLUE, width=6)
circ(387, 554, 5, (255, 255, 255), outline=None)
# little impact stars where the paw mashes the bell down
for cx, cy in [(88, 492), (268, 478), (180, 452)]:
    line([(cx - 20, cy), (cx + 20, cy)], fill=GOLD_D, width=9)
    line([(cx, cy - 20), (cx, cy + 20)], fill=GOLD_D, width=9)

# tail tip curling in front of the clock, holding it prisoner
arc(120, 640, 470, 920, 20, 120, fill=ORANGE, width=52)
arc(120, 640, 470, 920, 20, 120, fill=OUT, width=5)
arc(120, 640, 470, 920, 58, 74, fill=ORANGE_D, width=52)

# ---------------------------------------------------------------- effects
# bells shaking: motion arcs
for r in (58, 88):
    arc(378 - r, 572 - r, 378 + r, 572 + r, -55, 45, fill=RED, width=10)
    arc(150 - r, 572 - r, 150 + r, 572 + r, 135, 235, fill=RED, width=10)
# sweat drops flying off the clock
for cx, cy, s in [(105, 660, 1.0), (425, 655, 1.1), (455, 745, 0.85),
                  (70, 760, 0.8), (400, 575, 0.7)]:
    poly([(cx, cy - 30 * s), (cx - 17 * s, cy + 12 * s),
          (cx + 17 * s, cy + 12 * s)], BLUE, outline=OUT, width=6)
    circ(cx, cy + 10 * s, 17 * s, BLUE)
# sleep bubbles drifting up from the cat (plain circles, no letters)
for cx, cy, r in [(565, 300, 20), (620, 235, 30), (695, 160, 44),
                  (540, 360, 13)]:
    circ(cx, cy, r, (210, 240, 250), outline=BLUE, width=7)
    circ(cx - r * 0.35, cy - r * 0.35, max(4, r * 0.22),
         (255, 255, 255), outline=None)

img = img.resize((1024, 1024), Image.LANCZOS)
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
img.save(os.path.join(out_dir, "entry.png"), optimize=True)
print("wrote entry.png 1024x1024")
