#!/usr/bin/env python3
"""STAY WITH ME, GREG! - a guilty cat performs CPR on a spilled coffee mug.

Pure Python 3 standard library. Renders a 1024x1024 PNG by supersampling
at 2048x2048 and box-averaging down. Deterministic output.
"""
import math
import os
import struct
import sys
import zlib

SS = 2                 # supersample factor
W = 1024 * SS          # internal canvas width
H = 1024 * SS          # internal canvas height
buf = bytearray(W * H * 3)

# palette
INK = (38, 34, 48)
TEAL = (43, 122, 128)
TEAL_D = (33, 98, 104)
TEAL_L = (64, 146, 150)
WOOD = (176, 118, 72)
WOOD_D = (146, 94, 54)
WOOD_L = (198, 140, 90)
CAT = (116, 130, 156)
CAT_D = (88, 101, 128)
CAT_L = (146, 159, 184)
CREAM = (245, 240, 228)
PINK = (238, 150, 160)
RED = (205, 48, 52)
RED_D = (158, 32, 40)
COFFEE = (94, 55, 30)
COFFEE_L = (128, 80, 44)
WHITE = (255, 253, 248)
YELLOW = (250, 197, 66)
BLUE_DROP = (120, 200, 240)


def px(v):
    return int(round(v * SS))


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W, x1)
    if x1 <= x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def rect(x, y, w, h, color):
    x0, x1 = px(x), px(x + w)
    for yy in range(px(y), px(y + h)):
        span(yy, x0, x1, color)


def ellipse(cx, cy, rx, ry, color):
    cyi, ryi = px(cy), max(1, px(ry))
    for yy in range(cyi - ryi, cyi + ryi + 1):
        t = (yy - cyi) / ryi
        if abs(t) > 1:
            continue
        dx = px(rx) * math.sqrt(1 - t * t)
        span(yy, px(cx) - int(dx), px(cx) + int(dx), color)


def ellipse_o(cx, cy, rx, ry, color, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, color)


def poly(points, color):
    pts = [(px(x), px(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if y1 == y2:
                continue
            if min(y1, y2) <= yy < max(y1, y2):
                nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(yy, int(nodes[i]), int(nodes[i + 1]), color)


def poly_o(points, color, ow=5):
    poly(points, color)
    n = len(points)
    for i in range(n):
        capsule(points[i], points[(i + 1) % n], ow, INK)


def capsule(a, b, r, color):
    ax, ay = a
    bx, by = b
    dist = math.hypot(bx - ax, by - ay)
    steps = max(1, int(dist / 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(ax + (bx - ax) * t, ay + (by - ay) * t, r, r, color)


def capsule_o(a, b, r, color, ow=5):
    capsule(a, b, r + ow, INK)
    capsule(a, b, r, color)


def arc(cx, cy, rx, ry, a0, a1, r, color):
    steps = max(8, int(abs(a1 - a0) * 40))
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        ellipse(cx + rx * math.cos(t), cy + ry * math.sin(t), r, r, color)


def rrect(x, y, w, h, rad, color):
    rect(x + rad, y, w - 2 * rad, h, color)
    rect(x, y + rad, w, h - 2 * rad, color)
    for cx, cy in ((x + rad, y + rad), (x + w - rad, y + rad),
                   (x + rad, y + h - rad), (x + w - rad, y + h - rad)):
        ellipse(cx, cy, rad, rad, color)


def rrect_o(x, y, w, h, rad, color, ow=5):
    rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, rad + ow, INK)
    rrect(x, y, w, h, rad, color)


# ---- tiny 5x7 bitmap font (uppercase) ----
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    ',': ["00000", "00000", "00000", "00000", "00110", "00100", "01000"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '.': ["00000", "00000", "00000", "00000", "00000", "00110", "00110"],
    ' ': ["00000"] * 7,
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def text(s, cx, y, scale, color):
    x = cx - text_width(s, scale) / 2
    for ch in s:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == '1':
                    rect(x + col * scale, y + row * scale,
                         scale + 0.6, scale + 0.6, color)
        x += 6 * scale


def drop(cx, cy, s, color=BLUE_DROP):
    poly_o([(cx, cy - s * 1.6), (cx - s * 0.75, cy + s * 0.4),
            (cx + s * 0.75, cy + s * 0.4)], color, 3)
    ellipse(cx, cy + s * 0.45, s * 0.78, s * 0.72, color)
    arc(cx, cy + s * 0.45, s * 0.78, s * 0.72, 0.15 * math.pi,
        0.85 * math.pi, 3, INK)
    ellipse(cx - s * 0.28, cy + s * 0.3, s * 0.18, s * 0.3, WHITE)


def scene():
    # ---- room ----
    rect(0, 0, 1024, 700, TEAL)
    rect(0, 0, 1024, 90, TEAL_L)
    # wall picture frame (crooked, of course)
    poly_o([(70, 90), (250, 70), (262, 215), (82, 235)], WOOD_D, 5)
    poly([(92, 108), (232, 92), (240, 198), (100, 214)], (250, 238, 205))
    ellipse(168, 150, 34, 30, YELLOW)          # sun in the picture
    poly([(100, 214), (150, 160), (195, 214)], TEAL_D)
    poly([(160, 214), (205, 168), (240, 198), (240, 214)], TEAL)
    rect(0, 668, 1024, 34, TEAL_D)             # skirting board
    rect(0, 702, 1024, 322, WOOD)              # floor
    for i, yy in enumerate(range(742, 1024, 56)):
        rect(0, yy, 1024, 5, WOOD_D)
        rect(0, yy + 5, 1024, 3, WOOD_L)
    for xx, yy in ((180, 742), (620, 798), (330, 854), (820, 910),
                   (120, 966), (560, 742), (900, 854)):
        rect(xx, yy, 5, 56, WOOD_D)
    # rug
    ellipse_o(500, 880, 460, 105, (154, 64, 78), 5)
    ellipse(500, 880, 410, 86, (178, 84, 96))
    ellipse(500, 880, 340, 64, (154, 64, 78))

    # ---- coffee puddle (under everything) ----
    puddle = [(560, 838), (640, 806), (760, 800), (872, 818), (940, 852),
              (928, 892), (840, 918), (700, 922), (590, 904), (540, 872)]
    poly_o(puddle, COFFEE, 5)
    ellipse(740, 856, 150, 34, COFFEE_L)
    ellipse(660, 838, 60, 13, (160, 108, 66))
    ellipse(852, 880, 46, 10, (160, 108, 66))
    ellipse_o(520, 900, 26, 10, COFFEE, 4)     # stray splashes
    ellipse_o(966, 828, 18, 8, COFFEE, 4)
    ellipse_o(610, 936, 15, 7, COFFEE, 4)

    # ---- tail (behind body) ----
    arc(150, 800, 105, 95, math.pi * 0.55, math.pi * 1.75, 30, INK)
    arc(150, 800, 105, 95, math.pi * 0.55, math.pi * 1.75, 24, CAT)
    arc(150, 800, 105, 95, math.pi * 1.45, math.pi * 1.75, 24, CAT_D)

    # ---- cat body ----
    ellipse_o(350, 640, 235, 265, CAT, 6)
    ellipse(350, 705, 140, 175, CREAM)         # belly
    # body stripes
    for yy in (520, 575, 630):
        arc(168, yy, 42, 26, -0.4, 1.5, 9, CAT_D)
        arc(532, yy, 42, 26, math.pi - 1.5, math.pi + 0.4, 9, CAT_D)
    # feet
    ellipse_o(225, 892, 88, 40, CAT, 6)
    ellipse_o(480, 892, 88, 40, CAT, 6)
    for fx in (195, 232, 450, 487):
        capsule((fx, 866), (fx, 892), 4, INK)

    # ---- mug "GREG", tipped on its side ----
    # handle first (behind body of mug)
    arc(820, 752, 60, 82, -1.25, 1.25, 21, INK)
    arc(820, 752, 60, 82, -1.25, 1.25, 14, RED)
    # body: rotated rectangle, opening at upper-left end
    mug = [(652, 640), (842, 695), (806, 842), (616, 787)]
    poly_o(mug, RED, 6)
    poly([(652, 640), (842, 695), (832, 738), (642, 683)], (226, 82, 84))
    # opening rim + coffee inside
    ellipse_o(634, 713, 42, 78, RED_D, 6)
    ellipse(634, 713, 30, 64, COFFEE)
    ellipse(627, 686, 12, 24, COFFEE_L)
    # coffee streaming from the mouth into the puddle
    poly([(614, 762), (652, 774), (676, 834), (630, 838)], COFFEE)
    # name label
    rrect_o(692, 742, 124, 50, 12, WHITE, 5)
    text("GREG", 754, 751, 4.6, RED_D)

    # ---- arms doing CPR compressions on the mug ----
    capsule_o((505, 560), (662, 662), 42, CAT, 6)   # far arm
    capsule_o((470, 620), (598, 688), 46, CAT, 6)   # near arm
    # paws stacked on the mug
    ellipse_o(678, 674, 56, 42, CAT_L, 6)
    ellipse_o(610, 700, 58, 44, CREAM, 6)
    for tx in (656, 682, 708):
        capsule((tx, 650), (tx - 4, 676), 4, INK)
    for tx in (586, 614, 642):
        capsule((tx, 676), (tx - 4, 704), 4, INK)
    # coffee-stained paw (the evidence!)
    ellipse(628, 718, 30, 20, COFFEE)
    ellipse(600, 692, 16, 11, COFFEE_L)
    ellipse(652, 700, 12, 9, COFFEE)
    # compression arrows
    for ax, ay in ((616, 506), (716, 542)):
        poly_o([(ax - 17, ay), (ax + 17, ay), (ax + 17, ay + 34),
                (ax + 34, ay + 34), (ax, ay + 74), (ax - 34, ay + 34),
                (ax - 17, ay + 34)], YELLOW, 5)
    # motion arcs
    arc(640, 690, 105, 80, math.pi * 1.15, math.pi * 1.55, 6, WHITE)
    arc(640, 690, 130, 100, math.pi * 1.18, math.pi * 1.5, 6, WHITE)

    # ---- head ----
    # droopy guilty ears
    poly_o([(215, 268), (128, 150), (300, 168)], CAT, 6)
    poly_o([(485, 268), (572, 150), (400, 168)], CAT, 6)
    poly([(212, 240), (162, 176), (268, 188)], PINK)
    poly([(488, 240), (538, 176), (432, 188)], PINK)
    ellipse_o(350, 372, 198, 182, CAT, 6)
    # forehead stripes
    for sx in (300, 350, 400):
        capsule((sx, 205), (sx, 248), 8, CAT_D)
    ellipse(350, 452, 128, 92, CREAM)          # muzzle area
    # guilty brows: inner ends raised, slanting down outward
    capsule((238, 300), (322, 268), 11, INK)
    capsule((462, 300), (378, 268), 11, INK)
    # wide panicked eyes, pupils darting toward the mug (right-down)
    ellipse_o(282, 348, 47, 56, WHITE, 6)
    ellipse_o(418, 348, 47, 56, WHITE, 6)
    ellipse(300, 366, 19, 25, INK)
    ellipse(436, 366, 19, 25, INK)
    ellipse(307, 356, 7, 9, WHITE)
    ellipse(443, 356, 7, 9, WHITE)
    # nose + small open guilty mouth
    poly_o([(326, 432), (374, 432), (350, 458)], PINK, 4)
    ellipse_o(350, 492, 26, 32, (120, 44, 52), 5)
    ellipse(350, 508, 16, 13, (226, 120, 130))
    # whiskers
    for wy, tilt in ((438, -14), (462, 2), (486, 18)):
        capsule((238, wy), (128, wy + tilt), 4, INK)
        capsule((462, wy), (572, wy + tilt), 4, INK)
    # sweat drops of panic
    drop(150, 330, 20)
    drop(560, 300, 24)
    drop(596, 392, 16)

    # ---- first-aid kit ----
    capsule_o((118, 812), (196, 812), 9, INK, 3)
    rrect_o(66, 818, 182, 118, 16, WHITE, 6)
    rect(66, 858, 182, 8, (210, 214, 220))
    rect(140, 840, 34, 74, RED)
    rect(120, 860, 74, 34, RED)

    # ---- speech bubble ----
    poly_o([(700, 238), (612, 330), (770, 262)], WHITE, 6)
    rrect_o(512, 66, 472, 196, 44, WHITE, 6)
    text("STAY WITH ME,", 748, 108, 5.6, INK)
    text("GREG!", 748, 170, 10.0, RED_D)

    # ---- caption band ----
    rect(0, 946, 1024, 78, INK)
    text("HE WAS LIKE THIS WHEN I FOUND HIM.", 512, 968, 4.4, YELLOW)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + x * 6
            i1 = r1 + x * 6
            j = o + x * 3
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1]
                          + buf[i1 + 4]) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2]
                          + buf[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    if len(sys.argv) > 1:
        path = sys.argv[1]
    elif os.path.isdir("/output"):
        path = "/output/entry.png"
    else:
        path = "entry.png"
    scene()
    write_png(path, downsample())
    print("wrote", path)


if __name__ == "__main__":
    main()
