import math
import os
import struct
import zlib

S = 2
W = H = 1024 * S
px = bytearray(W * H * 3)


def rect(x, y, w, h, c):
    x0, y0 = int(x * S), int(y * S)
    x1, y1 = int((x + w) * S), int((y + h) * S)
    row = bytes(c) * max(0, x1 - x0)
    for yy in range(max(0, y0), min(H, y1)):
        i = (yy * W + max(0, x0)) * 3
        px[i:i + len(row)] = row


def poly(pts, c):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for yy in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            rect(a / S, yy / S, (b - a) / S + 1 / S, 1 / S, c)


def ell(cx, cy, rx, ry, c, rot=0.0, a0=0.0, a1=2 * math.pi):
    pts = []
    n = 80
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    if a1 - a0 < 2 * math.pi - 0.01:
        pts.append((cx, cy))
    poly(pts, c)


def ring(cx, cy, r, w, c, a0=0.0, a1=2 * math.pi, ry=None, rot=0.0):
    ry = r if ry is None else ry
    pts = []
    n = 96
    for i in range(n + 1):
        t = a0 + (a1 - a0) * i / n
        x, y = r * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    for i in range(n, -1, -1):
        t = a0 + (a1 - a0) * i / n
        x, y = (r - w) * math.cos(t), (ry - w) * math.sin(t)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    poly(pts, c)


def line(p1, p2, w, c):
    steps = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / 3))
    for i in range(steps + 1):
        t = i / steps
        ell(p1[0] + (p2[0] - p1[0]) * t, p1[1] + (p2[1] - p1[1]) * t,
            w / 2, w / 2, c)


def star(cx, cy, r, c, points=4):
    pts = []
    for i in range(points * 2):
        t = math.pi * i / points - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(t), cy + rad * math.sin(t)))
    poly(pts, c)


FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    " ": ["00000"] * 7,
}


def text(cx, cy, s, scale, c):
    w = len(s) * 6 * scale - scale
    x = cx - w / 2
    for ch in s:
        for row_i, row in enumerate(FONT[ch]):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(x + col_i * scale, cy + row_i * scale, scale, scale, c)
        x += 6 * scale


NAVY = (16, 24, 54)
DEEP = (8, 12, 32)
CREAM = (246, 232, 200)
ORANGE = (244, 124, 52)
RED = (214, 72, 60)
TEAL = (52, 178, 168)
GOLD = (250, 196, 84)


# ---- backdrop and patch blank ----
rect(0, 0, 1024, 1024, DEEP)
for i in range(70):
    sx = (i * 173 + 41) % 1024
    sy = (i * 271 + 83) % 1024
    ell(sx, sy, 2.5, 2.5, (90, 110, 160))
ell(512, 512, 478, 478, (10, 14, 36))
ell(512, 512, 468, 468, CREAM)
ell(512, 512, 440, 440, NAVY)

# ---- retro horizon stripes, clipped to the field below ----
for i, col in enumerate([RED, ORANGE, GOLD, TEAL]):
    ell(512, 1080, 560 - i * 8, 430 - i * 46, col)
ell(512, 1096, 560, 400, NAVY)
for i in range(9):  # perspective grid over the horizon
    line((512 + (i - 4) * 46, 742), (512 + (i - 4) * 150, 980), 4, (38, 58, 110))
for gy in (776, 822, 880, 950):
    line((90, gy), (934, gy), 4, (38, 58, 110))

# ---- sky: crescent moon, planet, stars, orbit ring ----
ell(268, 300, 96, 96, GOLD)
ell(306, 272, 86, 86, NAVY)
ell(776, 268, 44, 44, TEAL)
ring(776, 268, 78, 10, ORANGE, ry=22, rot=-0.32)
ell(762, 254, 13, 10, (140, 220, 208))
for sx, sy, sr in [(196, 520, 20), (838, 452, 24), (716, 150, 16),
                   (330, 140, 14), (884, 612, 15), (140, 668, 14),
                   (640, 330, 12), (392, 238, 11)]:
    star(sx, sy, sr, CREAM)
for i in range(46):
    sx = 130 + (i * 197) % 770
    sy = 120 + (i * 149) % 560
    ell(sx, sy, 3, 3, (200, 214, 240))

# ---- the operator: dome head, visor eyes, headset, jacket ----
# shoulders and jacket
poly([(330, 806), (392, 660), (632, 660), (694, 806)], (24, 34, 74))
poly([(344, 806), (400, 672), (624, 672), (680, 806)], TEAL)
poly([(452, 672), (572, 672), (512, 792)], CREAM)          # shirt V
poly([(452, 672), (512, 792), (486, 806), (414, 690)], (38, 140, 132))
poly([(572, 672), (512, 792), (538, 806), (610, 690)], (38, 140, 132))
rect(492, 700, 40, 106, RED)                                # tie / chest stripe
for bx, by, col in [(420, 736, GOLD), (420, 776, ORANGE), (604, 736, GOLD)]:
    ell(bx, by, 15, 15, col)
    ell(bx, by, 7, 7, NAVY)
rect(556, 756, 92, 44, NAVY)                                # 03:00 chest badge
text(602, 766, "03:00", 3.4, GOLD)
# neck and head dome
rect(478, 612, 68, 66, (196, 204, 214))
for i in range(3):
    rect(478, 626 + i * 16, 68, 6, (140, 152, 168))
ell(512, 470, 176, 186, (24, 34, 74))
ell(512, 464, 164, 174, CREAM)
ell(512, 430, 164, 140, (252, 242, 216))
# riveted dome seam and forehead lamp
ring(512, 464, 146, 7, (214, 196, 164), math.pi * 1.08, math.pi * 1.92)
ell(512, 330, 26, 26, ORANGE)
ell(512, 330, 15, 15, GOLD)
star(512, 330, 11, CREAM)
# antenna with a star tip
line((512, 292), (512, 216), 10, (196, 204, 214))
star(512, 196, 30, GOLD)
# headset ear cups and boom microphone
for ex in (346, 678):
    ell(ex, 486, 42, 66, RED)
    ell(ex, 486, 28, 50, ORANGE)
    ell(ex, 486, 13, 26, GOLD)
line((678, 540), (624, 606), 11, (196, 204, 214))
ell(614, 612, 17, 17, RED)
# visor face: dark glass, one round eye, one crescent sleepy eye
ell(512, 478, 128, 104, NAVY)
ell(512, 462, 128, 88, (24, 38, 84))
ell(458, 478, 27, 33, TEAL)
ell(458, 478, 14, 19, CREAM)
ell(566, 478, 27, 33, GOLD)
ell(578, 466, 24, 30, NAVY)                                 # crescent bite
# grille mouth and cheek dials
for i in range(5):
    rect(474 + i * 17, 548, 9, 26, TEAL)
ell(414, 548, 13, 13, ORANGE)
ell(610, 548, 13, 13, ORANGE)
# orbit ring sweeping around the head, satellite riding it
ring(512, 486, 268, 9, GOLD, 0.15 * math.pi, 0.92 * math.pi, ry=86, rot=-0.16)
ring(512, 486, 268, 9, GOLD, 1.08 * math.pi, 1.86 * math.pi, ry=86, rot=-0.16)
sx, sy = 764, 402
rect(sx - 20, sy - 14, 40, 28, CREAM)
rect(sx - 62, sy - 10, 38, 20, TEAL)
rect(sx + 24, sy - 10, 38, 20, TEAL)
ell(sx, sy, 8, 8, RED)

# ---- clip everything to the patch field, restore rim and stitching ----
for y in range(1024):
    dy = y - 512
    if abs(dy) < 440:
        dx = math.sqrt(440 ** 2 - dy ** 2)
        rect(0, y, 512 - dx, 1, CREAM)
        rect(512 + dx, y, 512 - dx, 1, CREAM)
    else:
        rect(0, y, 1024, 1, CREAM)
for y in range(1024):
    dy = y - 512
    if abs(dy) < 468:
        dx = math.sqrt(468 ** 2 - dy ** 2)
        rect(0, y, 512 - dx, 1, DEEP)
        rect(512 + dx, y, 512 - dx, 1, DEEP)
    else:
        rect(0, y, 1024, 1, DEEP)
ring(512, 512, 468, 8, (196, 172, 132))
for i in range(56):  # stitched dashes
    a = 2 * math.pi * i / 56
    ring(512, 512, 456, 7, RED, a, a + 0.055)
ring(512, 512, 442, 6, NAVY)

# ---- banners with crisp lettering ----
poly([(212, 118), (812, 118), (846, 158), (812, 198), (212, 198), (178, 158)], RED)
poly([(226, 130), (798, 130), (824, 158), (798, 186), (226, 186), (200, 158)], CREAM)
text(512, 136, "NIGHT SHIFT", 6.4, NAVY)
poly([(262, 822), (762, 822), (796, 862), (762, 902), (262, 902), (228, 862)], RED)
poly([(276, 834), (748, 834), (774, 862), (748, 890), (276, 890), (250, 862)], NAVY)
text(512, 840, "OPERATOR", 6.4, GOLD)
star(300, 862, 15, TEAL)
star(724, 862, 15, TEAL)



def save_png(path):
    raw = bytearray()
    for y in range(1024):
        raw.append(0)
        for x in range(1024):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y * S + dy) * W + x * S) * 3
                for dx in range(S):
                    i = base + dx * 3
                    acc[0] += px[i]
                    acc[1] += px[i + 1]
                    acc[2] += px[i + 2]
            raw += bytes(v // (S * S) for v in acc)

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


try:
    os.makedirs("/output", exist_ok=True)
    save_png("/output/entry.png")
except OSError:
    save_png("entry.png")
