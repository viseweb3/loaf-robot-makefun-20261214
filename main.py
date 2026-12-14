#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.

The whole picture is drawn by this program with a tiny pure-stdlib raster
engine (scanline-filled shapes, alpha blending, 2x supersampling) and
written as a 1024x1024 PNG to /output/entry.png. No external assets.
"""

import math
import os
import struct
import zlib

SS = 2  # supersampling factor
W = H = 1024
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)


def _blend_row(y, x0, x1, rgb, alpha):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    base = (y * CW + x0) * 3
    n = x1 - x0 + 1
    if alpha >= 255:
        buf[base:base + n * 3] = bytes(rgb) * n
        return
    ia = 255 - alpha
    r, g, b = rgb
    for i in range(base, base + n * 3, 3):
        buf[i] = (r * alpha + buf[i] * ia) // 255
        buf[i + 1] = (g * alpha + buf[i + 1] * ia) // 255
        buf[i + 2] = (b * alpha + buf[i + 2] * ia) // 255


def rect(x, y, w, h, rgb, alpha=255):
    for yy in range(int(y * SS), int((y + h) * SS)):
        _blend_row(yy, int(x * SS), int((x + w) * SS) - 1, rgb, alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=255):
    y0, y1 = int((cy - ry) * SS), int((cy + ry) * SS)
    for yy in range(y0, y1 + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _blend_row(yy, int((cx - dx) * SS), int((cx + dx) * SS), rgb, alpha)


def polygon(points, rgb, alpha=255):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                xs.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _blend_row(yy, int(xs[i]), int(xs[i + 1]), rgb, alpha)


def rrect(x, y, w, h, r, rgb, alpha=255):
    rect(x + r, y, w - 2 * r, h, rgb, alpha)
    rect(x, y + r, w, h - 2 * r, rgb, alpha)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r), (x + r, y + h - r), (x + w - r, y + h - r)):
        ellipse(cx, cy, r, r, rgb, alpha)


def blob(points, rgb, alpha=255):
    """Smooth closed shape through control points (Catmull-Rom)."""
    pts = []
    n = len(points)
    for i in range(n):
        p0, p1, p2, p3 = points[i - 1], points[i], points[(i + 1) % n], points[(i + 2) % n]
        for s in range(14):
            t = s / 14
            t2, t3 = t * t, t * t * t
            pts.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    polygon(pts, rgb, alpha)


def line(x1, y1, x2, y2, width, rgb, alpha=255):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, width / 2, rgb, alpha)


def curve(points, width, rgb, alpha=255):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], width, rgb, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, rgb, alpha=255):
    steps = 40
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, rgb, alpha)
        prev = p


def gradient(top, bottom, y_end=H):
    for y in range(int(y_end * SS)):
        t = y / (y_end * SS)
        rgb = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        _blend_row(y, 0, CW - 1, rgb, 255)


# ---------------------------------------------------------------- palette
CREAM = (248, 231, 199)
WALL_B = (238, 196, 146)
WOOD = (150, 92, 52)
WOOD_D = (118, 68, 38)
WOOD_L = (196, 140, 88)
TEAL = (63, 128, 124)
TEAL_D = (44, 96, 94)
METAL = (226, 236, 228)
METAL_D = (178, 198, 192)
INK = (43, 52, 54)
AMBER = (255, 183, 64)
FLOUR = (255, 252, 244)
CRUST = (201, 126, 52)
CRUST_D = (163, 92, 36)
CRUST_L = (232, 170, 92)
PINK = (244, 150, 140)
RED = (196, 84, 70)
SAGE = (140, 168, 128)


def scene():
    gradient(CREAM, WALL_B)
    # soft sun glow, upper left
    for r, a in ((340, 26), (250, 30), (170, 36)):
        ellipse(180, 210, r, r, (255, 214, 140), a)

    # arched window, left
    blob([(78, 470), (78, 220), (120, 130), (205, 105), (290, 130), (332, 220), (332, 470)],
         (250, 240, 220))
    blob([(96, 452), (96, 228), (132, 150), (205, 128), (278, 150), (314, 228), (314, 452)],
         (252, 205, 150))
    ellipse(205, 250, 62, 62, (255, 226, 160))
    ellipse(205, 250, 44, 44, (255, 240, 196))
    blob([(96, 452), (96, 380), (170, 345), (250, 375), (314, 350), (314, 452)], (214, 164, 110))
    line(205, 128, 205, 452, 10, (250, 240, 220))
    line(96, 300, 314, 300, 10, (250, 240, 220))
    # curtains
    blob([(78, 130), (140, 118), (128, 300), (142, 470), (84, 470), (70, 300)], RED)
    blob([(332, 130), (272, 118), (284, 300), (270, 470), (328, 470), (342, 300)], RED)
    rect(60, 100, 292, 14, WOOD_D)

    # shelf with jars, right
    rect(716, 268, 252, 16, WOOD)
    rect(716, 268, 252, 5, WOOD_L)
    for x, w, h, c in ((736, 52, 78, (232, 196, 140)), (802, 44, 62, (196, 120, 84)),
                       (860, 56, 86, (240, 226, 196))):
        rrect(x, 268 - h, w, h, 10, c)
        rect(x + 4, 268 - h - 12, w - 8, 14, WOOD_D)
        ellipse(x + w / 2, 268 - h / 2, w / 4, h / 4, FLOUR, 90)
    # hanging plant
    line(940, 0, 940, 120, 5, WOOD_D)
    blob([(896, 118), (984, 118), (966, 178), (914, 178)], (178, 96, 66))
    for dx, dy, r in ((-34, -16, 26), (0, -30, 32), (36, -14, 26), (-16, 2, 24), (20, 4, 24)):
        ellipse(940 + dx, 118 + dy, r, r * 0.8, SAGE)
    # bunting
    curve([(360, 26), (520, 66), (700, 30)], 4, WOOD_D, 160)
    for i, c in enumerate((RED, AMBER, TEAL, PINK, SAGE, AMBER, RED)):
        x = 392 + i * 46
        y = 40 + 18 * math.sin(i / 6 * math.pi)
        polygon([(x, y), (x + 34, y + 3), (x + 17, y + 42)], c)

    # counter
    rect(0, 806, W, H - 806, WOOD)
    rect(0, 806, W, 26, WOOD_L)
    for x in range(60, W, 170):
        rect(x, 832, 6, H - 832, WOOD_D, 120)
    ellipse(512, 838, 330, 30, (90, 50, 26), 70)  # robot shadow pool

    # ------------------------------------------------------------- robot body
    # arms raised, hoisting the board (drawn first, behind head/body)
    curve([(408, 716), (330, 560), (306, 372)], 44, TEAL_D)
    curve([(616, 716), (700, 560), (724, 378)], 44, TEAL_D)
    curve([(408, 716), (330, 560), (306, 372)], 30, TEAL)
    curve([(616, 716), (700, 560), (724, 378)], 30, TEAL)
    # flour smears on arms
    for x, y in ((338, 520), (322, 440), (690, 520), (712, 446)):
        ellipse(x, y, 20, 13, FLOUR, 200)
    # body
    blob([(404, 668), (620, 668), (652, 812), (640, 880), (384, 880), (372, 812)], TEAL)
    blob([(404, 668), (512, 648), (620, 668), (600, 700), (424, 700)], TEAL_D)
    # apron, dusted white
    blob([(448, 692), (576, 692), (606, 880), (418, 880)], FLOUR)
    blob([(448, 692), (576, 692), (588, 790), (436, 790)], (244, 238, 224))
    line(448, 692, 512, 640, 12, FLOUR)
    line(576, 692, 512, 640, 12, FLOUR)
    rect(430, 786, 164, 14, (226, 214, 192))
    # apron pocket + flour handprint
    rrect(472, 806, 80, 58, 10, (240, 232, 212))
    ellipse(512, 838, 17, 20, (214, 198, 168), 220)
    for dx in (-16, -6, 5, 15):
        ellipse(512 + dx, 812, 5, 11, (214, 198, 168), 220)
    for x, y, r in ((462, 726, 26), (566, 748, 20), (500, 700, 15), (452, 838, 18)):
        ellipse(x, y, r, r * 0.7, (255, 255, 255), 170)
    # a little prize rosette pinned to the apron, because it earned one
    polygon([(556, 742), (574, 742), (580, 782), (565, 770), (550, 782)], RED)
    ellipse(565, 736, 19, 19, AMBER)
    ellipse(565, 736, 12, 12, (255, 205, 96))
    ellipse(565, 736, 6, 6, CRUST)

    # ------------------------------------------------------------- robot head
    ellipse(330, 566, 34, 52, METAL_D)   # ear caps
    ellipse(694, 566, 34, 52, METAL_D)
    ellipse(330, 566, 18, 34, AMBER)
    ellipse(694, 566, 18, 34, AMBER)
    ellipse(512, 556, 196, 172, METAL)
    ellipse(512, 580, 196, 148, (214, 228, 220))  # lower shading
    ellipse(512, 540, 182, 152, METAL)
    # droopy antenna with a flour blob on the tip
    curve([(612, 410), (676, 372), (716, 386)], 10, METAL_D)
    ellipse(722, 390, 17, 17, AMBER)
    ellipse(716, 378, 20, 13, FLOUR)
    ellipse(736, 388, 13, 9, FLOUR)
    # flour explosion on the head: cap, cheek, chin
    blob([(356, 470), (392, 404), (478, 380), (548, 396), (520, 446), (440, 462), (384, 492)], FLOUR)
    ellipse(404, 430, 42, 26, FLOUR)
    ellipse(636, 640, 44, 30, FLOUR, 235)
    ellipse(392, 648, 34, 22, FLOUR, 220)
    ellipse(512, 712, 58, 20, FLOUR, 200)
    for x, y, r in ((350, 540, 12), (668, 500, 14), (606, 424, 10), (430, 686, 11), (656, 596, 9)):
        ellipse(x, y, r, r * 0.75, FLOUR, 215)

    # the one glowing eye, squinting with pride
    ellipse(512, 548, 92, 80, (255, 240, 210))          # glow halo
    ellipse(512, 548, 80, 70, INK)
    ellipse(512, 552, 52, 48, AMBER)
    ellipse(512, 556, 26, 30, INK)
    ellipse(496, 532, 13, 13, (255, 255, 255))
    ellipse(530, 572, 7, 7, (255, 244, 214))
    # heavy proud eyelid sweeping down over the top third of the eye: a squint
    blob([(424, 556), (440, 486), (512, 464), (584, 486), (600, 556),
          (552, 528), (512, 522), (472, 528)], (198, 218, 208))
    blob([(424, 556), (440, 486), (512, 464), (584, 486), (600, 556),
          (552, 528), (512, 522), (472, 528)], FLOUR, 110)
    curve([(428, 552), (472, 530), (512, 524), (552, 530), (596, 552)], 9, INK)  # lid line
    for x, y in ((452, 540), (488, 528), (536, 528), (572, 540)):                # lashes
        line(x, y, x - 4, y + 16, 6, INK)
    arc(512, 500, 112, 62, 212, 328, 12, INK, 210)      # proud brow
    # blush + small triumphant smile
    ellipse(408, 622, 34, 18, PINK, 150)
    ellipse(616, 622, 34, 18, PINK, 150)
    arc(512, 636, 44, 34, 25, 155, 10, INK)
    ellipse(556, 652, 9, 9, INK)                        # smirk dimple

    # ------------------------------------------------- board + lopsided loaf
    # steam curls first (behind loaf top edge reads fine either way)
    for x0, ph in ((420, 0), (540, 2), (650, 4)):
        pts = [(x0 + 16 * math.sin(ph + i / 5 * math.pi), 150 - i * 17) for i in range(6)]
        curve(pts, 13, (255, 250, 238), 150)
    # the loaf: high proud left shoulder, sagging right end sliding off
    blob([(322, 292), (310, 224), (372, 168), (478, 138), (596, 146),
          (690, 182), (756, 238), (772, 306), (724, 348), (636, 330),
          (520, 318), (408, 316)], CRUST_D)
    blob([(330, 284), (322, 226), (380, 176), (482, 148), (592, 156),
          (682, 190), (742, 242), (756, 300), (714, 334), (632, 318),
          (520, 306), (414, 304)], CRUST)
    blob([(352, 238), (392, 188), (484, 162), (584, 170), (664, 202),
          (612, 232), (492, 224), (396, 248)], CRUST_L, 200)
    # pale score slashes, leaning with the loaf
    for x, y in ((408, 210), (506, 196), (604, 212)):
        curve([(x, y + 22), (x + 34, y - 6), (x + 72, y - 20)], 15, (246, 220, 172))
        curve([(x, y + 22), (x + 34, y - 6), (x + 72, y - 20)], 6, (252, 238, 204))
    # flour dusting on the crust
    for x, y, r in ((392, 262, 30), (560, 262, 36), (668, 258, 24), (478, 286, 26)):
        ellipse(x, y, r, r * 0.55, FLOUR, 150)
    # board, tilted a touch, held overhead
    polygon([(262, 322), (772, 344), (766, 378), (268, 356)], WOOD_D)
    polygon([(262, 318), (772, 340), (770, 356), (264, 334)], WOOD_L)
    line(300, 330, 730, 350, 4, WOOD, 160)
    # the loaf's heavy right end sags and droops over the board's edge
    blob([(676, 262), (756, 288), (778, 344), (752, 402), (706, 396), (682, 332)], CRUST)
    blob([(700, 292), (748, 314), (756, 356), (730, 384), (706, 340)], CRUST_L, 170)
    ellipse(724, 322, 26, 14, FLOUR, 140)
    # hands gripping the board underside, floury fingers
    for hx, hy in ((306, 368), (724, 382)):
        ellipse(hx, hy, 34, 28, METAL)
        ellipse(hx, hy, 34, 28, FLOUR, 110)
        for dx in (-22, -8, 7, 21):
            ellipse(hx + dx, hy - 22, 9, 16, METAL)
            ellipse(hx + dx, hy - 26, 8, 10, FLOUR, 200)
    # crumbs escaping the sagging end
    for x, y, r in ((788, 420, 8), (806, 478, 6), (776, 530, 5), (820, 420, 4)):
        ellipse(x, y, r, r, CRUST_L)

    # ---------------------------------------------- counter props: the crime scene
    # tipped flour bag, left, with spill
    ellipse(196, 822, 130, 24, FLOUR, 235)
    ellipse(150, 812, 70, 18, (255, 255, 255), 220)
    blob([(118, 806), (128, 700), (168, 662), (238, 662), (272, 706), (262, 806)], (238, 222, 190))
    blob([(128, 700), (168, 662), (238, 662), (272, 706), (240, 724), (160, 724)], (226, 204, 164))
    rrect(156, 736, 92, 52, 8, RED)
    ellipse(202, 762, 24, 17, FLOUR)
    curve([(186, 762), (202, 746), (218, 762)], 6, CRUST)
    ellipse(262, 690, 30, 18, FLOUR)  # flour bursting from the bag mouth
    ellipse(292, 712, 20, 13, FLOUR, 220)
    # mixing bowl with spare dough, right
    blob([(792, 742), (946, 742), (922, 820), (816, 820)], TEAL_D)
    ellipse(869, 742, 78, 20, TEAL)
    ellipse(869, 734, 62, 22, (246, 228, 192))
    ellipse(846, 724, 26, 15, FLOUR, 200)
    # rolling pin
    line(756, 852, 924, 838, 34, WOOD_L)
    line(724, 856, 762, 852, 16, WOOD_D)
    line(918, 838, 956, 834, 16, WOOD_D)
    ellipse(840, 846, 60, 12, FLOUR, 160)

    # flour dust hanging in the warm air + sparkles of triumph
    dust = [(286, 420, 7), (742, 470, 8), (240, 560, 6), (792, 600, 7), (360, 300, 6),
            (680, 300, 6), (196, 640, 8), (838, 680, 6), (452, 120, 6), (610, 104, 7),
            (316, 660, 5), (716, 660, 5)]
    for x, y, r in dust:
        ellipse(x, y, r, r, FLOUR, 190)
    for x, y, r in ((268, 238, 15), (786, 196, 17), (846, 330, 12), (214, 392, 11)):
        polygon([(x, y - r), (x + r * 0.28, y - r * 0.28), (x + r, y), (x + r * 0.28, y + r * 0.28),
                 (x, y + r), (x - r * 0.28, y + r * 0.28), (x - r, y), (x - r * 0.28, y - r * 0.28)],
                AMBER, 230)
    # gentle vignette
    for i in range(26):
        a = int(70 * (1 - i / 26))
        rect(0, i * 2, W, 2, (120, 70, 30), a // 3)
        rect(0, H - i * 2 - 2, W, 2, (120, 70, 30), a // 2)
        rect(i * 2, 0, 2, H, (120, 70, 30), a // 3)
        rect(W - i * 2 - 2, 0, 2, H, (120, 70, 30), a // 3)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        row0 = (2 * y) * CW * 3
        row1 = (2 * y + 1) * CW * 3
        base = y * W * 3
        for x in range(W):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            o = base + 3 * x
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    pixels = downsample()
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", pixels)
    assert size <= 1024 * 1024, f"entry.png is {size} bytes, over the 1 MiB gate"
    print(f"wrote /output/entry.png ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
