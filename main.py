#!/usr/bin/env python3
"""Editorial cartoon: a golden retriever denying the exploded cushion.

Pure standard library. Draws a 1024x1024 scene into a pixel buffer
(sofa, burst middle cushion, white fluff everywhere, and the dog
planted proudly in the middle of it wearing total innocence) and
writes it as a PNG to /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            px[i:i + 3] = bytes(color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        span = rx * math.sqrt(1 - t * t)
        rect(int(cx - span), y, int(cx + span) + 1, y + 1, color)


def ring(cx, cy, rx, ry, width, color):
    for y in range(int(cy - ry - width), int(cy + ry + width) + 1):
        for x in range(int(cx - rx - width), int(cx + rx + width) + 1):
            d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
            if 1.0 - width / max(rx, ry) <= d <= 1.0 + width / max(rx, ry):
                put(x, y, color)


def poly(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s / steps
        y = y0 + (y1 - y0) * s / steps
        ellipse(x, y, width, width, color)


def fluff(cx, cy, r, seed):
    # a puffball: overlapping white circles with a soft grey underside
    for k in range(7):
        a = seed * 1.7 + k * 0.9
        ox = math.cos(a) * r * 0.55
        oy = math.sin(a) * r * 0.4
        ellipse(cx + ox, cy + oy + r * 0.18, r * 0.62, r * 0.5,
                (214, 220, 228))
    for k in range(7):
        a = seed * 1.7 + k * 0.9
        ox = math.cos(a) * r * 0.55
        oy = math.sin(a) * r * 0.4
        ellipse(cx + ox, cy + oy, r * 0.6, r * 0.48, (252, 252, 250))


# ---- room ----
rect(0, 0, W, 760, (246, 233, 211))            # warm wall
rect(0, 760, W, H, (196, 154, 110))            # floor
for i in range(6):
    rect(0, 790 + i * 42, W, 794 + i * 42, (176, 134, 92))
ellipse(512, 905, 430, 78, (172, 88, 76))      # rug
ellipse(512, 905, 380, 62, (188, 104, 90))
# picture frame, slightly crooked after the incident
poly([(120, 110), (330, 92), (344, 272), (134, 292)], (120, 82, 52))
poly([(140, 128), (314, 112), (326, 254), (152, 272)], (214, 230, 238))
ellipse(232, 178, 34, 34, (244, 200, 92))
poly([(152, 272), (240, 190), (326, 254)], (140, 178, 132))

# ---- sofa ----
SOFA = (64, 128, 140)
SOFA_D = (46, 100, 112)
rect(150, 380, 874, 700, SOFA_D)               # back
ellipse(512, 386, 362, 66, SOFA)
rect(150, 420, 874, 700, SOFA)
ellipse(178, 600, 84, 150, SOFA_D)             # arms
ellipse(846, 600, 84, 150, SOFA_D)
ellipse(178, 512, 78, 60, SOFA)
ellipse(846, 512, 78, 60, SOFA)
rect(238, 612, 470, 712, (82, 150, 160))       # left cushion, intact
rect(554, 612, 786, 712, (82, 150, 160))       # right cushion, intact
# the middle cushion: burst seam, stuffing erupting
poly([(462, 640), (512, 596), (562, 640), (548, 712), (476, 712)],
     (240, 238, 232))
thick_line(470, 648, 512, 610, 5, (90, 70, 60))
thick_line(512, 610, 556, 650, 5, (90, 70, 60))
rect(150, 700, 874, 748, SOFA_D)               # sofa base
rect(196, 748, 226, 800, (90, 62, 40))
rect(798, 748, 828, 800, (90, 62, 40))

# fluff drifts on the seat and floor, before the dog sits in it
for cx, cy, r, s in [(330, 648, 44, 1), (700, 652, 48, 2), (420, 690, 38, 3),
                     (616, 694, 40, 4), (262, 828, 52, 5), (768, 838, 56, 6),
                     (512, 868, 46, 7), (150, 700, 34, 8), (880, 706, 36, 9)]:
    fluff(cx, cy, r, s)

# ---- the dog, planted proudly in the middle of the wreckage ----
GOLD = (222, 164, 82)
GOLD_D = (196, 132, 58)
CREAM = (248, 226, 182)
ellipse(640, 668, 96, 34, GOLD_D)              # tail, thumping happily
ellipse(512, 612, 132, 128, GOLD)              # body
ellipse(512, 648, 84, 92, CREAM)               # chest
ellipse(420, 716, 58, 30, GOLD)                # hind paws
ellipse(604, 716, 58, 30, GOLD)
rect(452, 640, 492, 736, GOLD)                 # front legs, perfectly posed
rect(532, 640, 572, 736, GOLD)
ellipse(472, 740, 34, 18, CREAM)
ellipse(552, 740, 34, 18, CREAM)
for tx in (458, 472, 486, 538, 552, 566):      # toe lines
    thick_line(tx, 730, tx, 744, 2, GOLD_D)
ellipse(404, 420, 52, 108, GOLD_D)             # floppy ears
ellipse(620, 420, 52, 108, GOLD_D)
ellipse(512, 408, 122, 112, GOLD)              # head
ellipse(512, 470, 66, 48, CREAM)               # muzzle
ellipse(512, 448, 26, 18, (52, 40, 36))        # nose
thick_line(512, 464, 512, 486, 3, (120, 84, 54))
# serene closed-mouth smile: innocence itself
for s in range(41):
    a = math.pi * (0.15 + 0.7 * s / 40)
    put(int(512 + 34 * math.cos(a)), int(478 + 18 * math.sin(a)),
        (120, 84, 54))
    put(int(512 + 34 * math.cos(a)), int(479 + 18 * math.sin(a)),
        (120, 84, 54))
# eyes glancing sideways, butter would not melt
for ex in (462, 562):
    ellipse(ex, 398, 17, 20, (255, 255, 255))
    ellipse(ex + 8, 398, 9, 12, (48, 36, 30))
    ellipse(ex + 11, 392, 3, 4, (255, 255, 255))
thick_line(438, 362, 486, 354, 5, GOLD_D)      # raised brows
thick_line(538, 354, 586, 362, 5, GOLD_D)
ellipse(446, 452, 20, 13, (238, 172, 120))     # cheeks
ellipse(578, 452, 20, 13, (238, 172, 120))

# fluff still in the air, and settling on the culprit
for cx, cy, r, s in [(300, 330, 30, 11), (724, 310, 34, 12),
                     (392, 238, 24, 13), (648, 222, 26, 14),
                     (512, 168, 22, 15), (196, 486, 28, 16),
                     (836, 470, 30, 17), (512, 292, 26, 18)]:
    fluff(cx, cy, r, s)
fluff(420, 640, 30, 19)                        # drift against his chest
fluff(612, 636, 32, 20)
# torn cushion fabric flapping either side of him, seam ripped open
poly([(368, 612), (452, 588), (446, 668), (384, 690)], (82, 150, 160))
poly([(656, 612), (572, 588), (578, 668), (640, 690)], (82, 150, 160))
for sx in range(392, 446, 14):
    thick_line(sx, 606, sx + 7, 618, 2, (240, 238, 232))
for sx in range(586, 640, 14):
    thick_line(sx, 606, sx + 7, 618, 2, (240, 238, 232))
fluff(512, 430, 15, 21)                        # one puff stuck to his nose


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


data = png_bytes()
assert len(data) <= 1024 * 1024, len(data)
if os.path.isdir("/output"):
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)
else:
    with open("entry.png", "wb") as fh:
        fh.write(data)
    print("wrote entry.png", len(data), "bytes", W, "x", H)
