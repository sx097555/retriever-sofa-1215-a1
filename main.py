#!/usr/bin/env python3
"""Deny Everything: a golden retriever sitting proudly in the middle of a
burst sofa cushion, stuffing everywhere, acting like nothing happened.

Pure standard library: hand-rolled raster drawing (2x supersampled) and a
hand-written PNG encoder. Writes /output/entry.png (1024x1024).

Composition: frontal and symmetric so the joke reads at a glance -- wide
teal sofa, dog dead centre in the torn cushion, stuffing erupting around
it and spilling over the seat front, half-lidded sideways glance.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
SS = 2                      # supersample factor for smooth cartoon edges
CW, CH = W * SS, H * SS
canvas = bytearray(CW * CH * 3)

# palette ---------------------------------------------------------------
INK    = (62, 39, 24)       # warm dark-brown outline
WALL   = (243, 229, 207)
WALL_D = (232, 211, 180)
FLOOR  = (176, 122, 79)
FLOOR_D= (150, 100, 62)
RUG    = (154, 62, 72)
RUG_L  = (196, 110, 104)
TEAL   = (46, 125, 134)     # sofa
TEAL_D = (33, 96, 104)
TEAL_L = (84, 160, 166)
TEAL_X = (24, 70, 78)       # inside the torn cushion
GOLD   = (232, 168, 62)     # retriever coat
GOLD_L = (244, 190, 92)
GOLD_D = (196, 123, 36)     # ears / shading
CREAM  = (255, 233, 196)
WHITE  = (255, 253, 248)    # cushion stuffing
FLUFF_S= (205, 208, 216)    # stuffing shadow / fibres
PINK   = (244, 164, 150)
NOSE   = (74, 44, 34)
STEEL  = (128, 134, 144)
SWEAT  = (120, 190, 230)


def _row(y, x0, x1, color):
    """Fill one canvas row segment (canvas coordinates)."""
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0); x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _row(y, int(x0 * SS), int(x1 * SS), color)


def ellipse(cx, cy, rx, ry, color):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        dy = (yy / SS - cy) / ry
        if abs(dy) >= 1:
            continue
        dx = rx * math.sqrt(1 - dy * dy)
        _row(yy, int((cx - dx) * SS), int((cx + dx) * SS), color)


def ellipse_o(cx, cy, rx, ry, fill, outline=INK, w=5):
    ellipse(cx, cy, rx + w, ry + w, outline)
    ellipse(cx, cy, rx, ry, fill)


def rrect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, color)


def rrect_o(x0, y0, x1, y1, r, fill, outline=INK, w=5):
    rrect(x0 - w, y0 - w, x1 + w, y1 + w, r + w, outline)
    rrect(x0, y0, x1, y1, r, fill)


def polygon(points, color):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _row(yy, int(nodes[i] * SS), int(nodes[i + 1] * SS), color)


def line(x1, y1, x2, y2, w, color):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, color)


def polyline(points, w, color, close=False):
    pts = points + [points[0]] if close else points
    for a, b in zip(pts, pts[1:]):
        line(a[0], a[1], b[0], b[1], w, color)


def polygon_o(points, fill, outline=INK, w=6):
    polygon(points, fill)
    polyline(points, w, outline, close=True)


def arc(cx, cy, rx, ry, a0, a1, w, color):
    pts = [(cx + rx * math.cos(math.radians(a)),
            cy + ry * math.sin(math.radians(a)))
           for a in range(int(a0), int(a1) + 1, 4)]
    polyline(pts, w, color)


def rot_ellipse_pts(cx, cy, rx, ry, deg):
    a = math.radians(deg)
    return [(cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
             cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a))
            for t in [i * math.pi / 24 for i in range(48)]]


def puff(cx, cy, r):
    """One clump of cushion stuffing: grey shade under, white on top,
    with little fibre strokes so it reads as stuffing, not a cloud."""
    blobs = [(0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.18, 0.66),
             (-0.3, -0.38, 0.62), (0.34, -0.34, 0.58)]
    for dx, dy, s in blobs:
        ellipse(cx + dx * r, cy + dy * r + r * 0.18, r * s, r * s * 0.82, FLUFF_S)
    for dx, dy, s in blobs:
        ellipse(cx + dx * r, cy + dy * r, r * s, r * s * 0.82, WHITE)
    if r >= 22:
        for fx, fy, fa in ((-0.35, 0.05, -18), (0.1, -0.22, 12), (0.42, 0.18, -8)):
            x, y = cx + fx * r, cy + fy * r
            dx = r * 0.23 * math.cos(math.radians(fa))
            dy = r * 0.23 * math.sin(math.radians(fa))
            line(x - dx, y - dy, x + dx, y + dy, max(2.0, r * 0.055), FLUFF_S)


# ---------------------------------------------------------------- scene
def draw():
    # room: wall, floorboards, rug, crooked picture, unbothered clock
    rect(0, 0, W, 712, WALL)
    rect(0, 712, W, H, FLOOR)
    for x in range(0, W + 160, 160):
        line(x, 712, x - 90, H, 4, FLOOR_D)
    line(0, 712, W, 712, 6, WALL_D)
    ellipse(512, 924, 446, 84, RUG)
    ellipse(512, 924, 396, 66, RUG_L)
    ellipse(512, 924, 336, 50, RUG)
    polygon_o([(96, 84), (268, 66), (282, 212), (110, 230)], (250, 246, 236), INK, 7)
    ellipse(188, 138, 44, 34, (250, 205, 90))
    polygon([(122, 214), (182, 140), (226, 190), (258, 158), (266, 206)], TEAL_L)
    ellipse_o(856, 140, 62, 62, (250, 246, 236), INK, 6)
    line(856, 140, 856, 102, 7, INK)
    line(856, 140, 886, 156, 7, INK)
    ellipse(856, 140, 8, 8, RUG)

    # burst lines radiating over the wall, behind everything
    for a in range(-165, -14, 15):
        x1 = 512 + 428 * math.cos(math.radians(a))
        y1 = 660 + 428 * math.sin(math.radians(a))
        x2 = 512 + 474 * math.cos(math.radians(a))
        y2 = 660 + 474 * math.sin(math.radians(a))
        line(x1, y1, x2, y2, 8, (205, 164, 110))

    # sofa shadow + legs
    ellipse(512, 878, 430, 40, (128, 84, 52))
    rect(150, 826, 188, 884, INK)
    rect(836, 826, 874, 884, INK)

    # sofa back: three padded panels with buttons
    rrect_o(126, 322, 898, 662, 72, TEAL, INK, 6)
    for px0, px1 in ((152, 372), (392, 632), (652, 872)):
        rrect(px0, 348, px1, 636, 44, TEAL_L)
        rrect(px0 + 14, 362, px1 - 14, 500, 36, (102, 174, 178))
    for bx in (262, 512, 762):
        for by in (448, 552):
            ellipse(bx, by, 10, 10, TEAL_D)
    # seat base
    rrect_o(150, 636, 874, 842, 40, TEAL_D, INK, 6)
    # surviving side cushions, knocked askew
    polygon_o([(216, 612), (404, 588), (424, 706), (236, 732)], TEAL_L, INK, 6)
    polygon_o([(620, 588), (808, 612), (788, 732), (600, 706)], TEAL_L, INK, 6)
    line(234, 640, 404, 618, 5, TEAL_D)
    line(620, 618, 790, 640, 5, TEAL_D)

    # burst centre cushion: stuffing mound erupting behind the dog
    for cx, cy, r in [(322, 664, 78), (416, 614, 92), (512, 596, 100),
                      (608, 614, 92), (702, 664, 78), (364, 716, 72),
                      (660, 716, 72), (512, 696, 108)]:
        puff(cx, cy, r)
    # torn fabric flaps, jagged edges pointing at the culprit
    polygon_o([(292, 632), (396, 662), (344, 698), (408, 722), (340, 758),
                (402, 794), (288, 802)], TEAL, INK, 6)
    polygon_o([(732, 632), (628, 662), (680, 698), (616, 722), (684, 758),
                (622, 794), (736, 802)], TEAL, INK, 6)

    # torn seat front: dark ripped opening across the base, stuffing
    # spilling over the edge and hanging fabric teeth
    tear = [(244, 756), (300, 730), (348, 762), (404, 734), (456, 764),
            (512, 738), (568, 764), (620, 734), (676, 762), (724, 730),
            (780, 756), (780, 838), (244, 838)]
    polygon_o(tear, TEAL_X, INK, 6)
    for cx in range(282, 760, 68):
        puff(cx, 750, 34)
    for fx in (268, 512, 756):                           # hanging flaps
        polygon_o([(fx - 32, 788), (fx + 32, 788), (fx + 8, 858),
                   (fx - 6, 830), (fx - 20, 864)], TEAL, INK, 5)
    puff(258, 862, 42)                                   # spill to the floor
    puff(766, 862, 42)

    # ---------------------------------------------------------- the dog
    # body, sitting square in the wreckage
    ellipse_o(512, 646, 168, 196, GOLD, INK, 6)
    ellipse(512, 676, 98, 142, CREAM)                    # chest
    for i in range(7):                                   # chest feathering
        x = 448 + i * 22
        polygon([(x, 768), (x + 11, 806), (x + 22, 768)], CREAM)
    # feathery tail curling round the front, wagging with innocence
    for i, (tx, ty) in enumerate([(640, 812), (706, 800), (762, 770),
                                  (796, 726)]):
        ellipse_o(tx, ty, 54 - i * 6, 36 - i * 4,
                  GOLD_D if i % 2 else GOLD, INK, 5)
    # hind paws splayed either side
    for px in (352, 672):
        ellipse_o(px, 832, 78, 38, GOLD_L, INK, 6)
        for t in (-28, 0, 28):
            line(px + t, 812, px + t, 842, 5, GOLD_D)
    # front legs, perfectly straight, paws together: a good dog pose
    for lx in (452, 572):
        rrect_o(lx - 32, 668, lx + 32, 846, 30, GOLD_L, INK, 6)
        ellipse_o(lx, 848, 46, 30, CREAM, INK, 5)
        for t in (-16, 16):
            line(lx + t, 832, lx + t, 858, 5, GOLD_D)

    # ears first (long, droopy, darker), then the head
    polygon_o(rot_ellipse_pts(368, 448, 64, 158, 16), GOLD_D, INK, 6)
    polygon_o(rot_ellipse_pts(656, 448, 64, 158, -16), GOLD_D, INK, 6)
    polygon(rot_ellipse_pts(376, 462, 34, 112, 16), GOLD)
    polygon(rot_ellipse_pts(648, 462, 34, 112, -16), GOLD)
    ellipse_o(512, 398, 160, 144, GOLD_L, INK, 6)
    for tx in (478, 512, 546):                           # soft head tuft
        ellipse_o(tx, 262, 26, 22, GOLD, INK, 4)
    ellipse(512, 276, 70, 26, GOLD_L)
    ellipse(420, 486, 52, 40, CREAM)                     # cheeks
    ellipse(604, 486, 52, 40, CREAM)
    ellipse(398, 452, 30, 18, PINK)                      # blush
    ellipse(626, 452, 30, 18, PINK)

    # muzzle, nose, and the smuggest little smile
    ellipse_o(512, 472, 94, 64, CREAM, INK, 5)
    ellipse_o(512, 442, 44, 30, NOSE, INK, 4)
    ellipse(496, 432, 14, 8, (170, 130, 115))
    line(512, 470, 512, 494, 6, INK)
    arc(478, 486, 36, 26, 15, 130, 7, INK)               # left smile
    arc(548, 482, 38, 28, 40, 168, 7, INK)               # right, smugger
    polygon_o([(540, 506), (562, 506), (551, 530)], WHITE, INK, 3)  # one tooth

    # eyes: half-lidded, glancing sideways. Saw nothing. Knows nothing.
    for ex in (446, 578):
        ellipse_o(ex, 386, 36, 40, WHITE, INK, 5)
        ellipse(ex - 15, 380, 17, 20, (122, 74, 38))     # iris, looking away
        ellipse(ex - 17, 380, 9, 11, (30, 20, 14))
        ellipse(ex - 21, 372, 5, 5, WHITE)
        polygon([(ex - 38, 386), (ex - 30, 348), (ex + 30, 348),
                 (ex + 38, 386), (ex + 20, 368), (ex - 20, 368)], GOLD_L)
        arc(ex, 384, 38, 40, 190, 345, 8, INK)           # heavy upper lid
    arc(446, 330, 40, 22, 200, 335, 8, GOLD_D)           # raised brows
    arc(578, 330, 40, 22, 205, 340, 8, GOLD_D)
    # one guilty sweat drop
    drop = [(322, 296)] + [(322 + 17 * math.sin(t), 338 - 24 * math.cos(t))
                            for t in [i * math.pi / 10 for i in range(21)]]
    polygon_o(drop, SWEAT, INK, 4)
    ellipse(316, 344, 5, 8, (220, 242, 252))

    # escaped cushion springs, sprung up beside the dog
    for sx, flip in ((300, 1), (724, -1)):
        pts = [(sx + flip * (i % 2) * 30, 706 - i * 24) for i in range(7)]
        polyline(pts, 12, INK)
        polyline(pts, 6, STEEL)

    # sofa arms in front, framing the scene (seat height, not pillars)
    for ax0, ax1 in ((66, 238), (786, 958)):
        rrect_o(ax0, 536, ax1, 812, 62, TEAL, INK, 6)
        ellipse((ax0 + ax1) / 2, 572, 66, 30, TEAL_L)
        line(ax0 + 26, 640, ax0 + 26, 760, 5, TEAL_D)
    # a second, smaller tear in the right arm, leaking stuffing
    polygon_o([(852, 656), (884, 682), (856, 700), (890, 724), (848, 736),
               (862, 694)], TEAL_X, INK, 5)
    puff(872, 700, 30)

    # ------------------------------------------- stuffing absolutely everywhere
    rng = random.Random(20251215)
    placed = 0
    while placed < 64:
        cx, cy = rng.uniform(40, 984), rng.uniform(56, 952)
        if 348 < cx < 676 and 238 < cy < 552:
            continue                                     # keep the face clear
        if 400 < cx < 624 and 560 < cy < 860 and rng.random() < 0.75:
            continue                                     # mostly off the body
        puff(cx, cy, rng.uniform(15, 42))
        placed += 1
    # big foreground puffs on the rug and arms
    for cx, cy, r in [(150, 884, 52), (874, 884, 52), (152, 536, 40),
                      (872, 536, 40), (512, 934, 46), (250, 944, 38),
                      (774, 944, 38)]:
        puff(cx, cy, r)
    # incriminating evidence: one puff on the head, one on an ear
    puff(596, 262, 34)
    puff(352, 560, 30)
    puff(668, 588, 26)


# ------------------------------------------------------------------- PNG
def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * CW * 3
        r1 = r0 + CW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + x * 6
            i1 = r1 + x * 6
            j = o + x * 3
            out[j]     = (canvas[i0]     + canvas[i0 + 3] +
                          canvas[i1]     + canvas[i1 + 3]) >> 2
            out[j + 1] = (canvas[i0 + 1] + canvas[i0 + 4] +
                          canvas[i1 + 1] + canvas[i1 + 4]) >> 2
            out[j + 2] = (canvas[i0 + 2] + canvas[i0 + 5] +
                          canvas[i1 + 2] + canvas[i1 + 5]) >> 2
    return out


def write_png(path, pixels):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    pixels = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.png"
        size = write_png(path, pixels)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = "output/entry.png"
        size = write_png(path, pixels)
    print(f"wrote {path}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
