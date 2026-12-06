#!/usr/bin/env python3
"""news-image-20261206 r3: Gambia votes with marbles — Dec 6, 2026.

Flat illustration, pure Python stdlib only (math/os/random/struct/zlib).
Own rasterizer + hand-rolled PNG encoder. Writes a single 1024x1024 scene
to MAKEFUN_OUTPUT_DIR/entry.png (default /output), chmod 0644.
"""
import math
import os
import random
import struct
import zlib

W = 1024
H = 1024

# ---------------- framebuffer ----------------
fb = bytearray(W * H * 3)


def _px(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        fb[i] = rgb[0]
        fb[i + 1] = rgb[1]
        fb[i + 2] = rgb[2]


def fill_rect(x0, y0, x1, y1, rgb):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(rgb) * (x1 - x0)
    for y in range(y0, y1):
        fb[y * W * 3 + x0 * 3: y * W * 3 + x1 * 3] = row


def hline(x0, x1, y, rgb):
    if 0 <= y < H:
        fill_rect(x0, y, x1 + 1, y + 1, rgb)


def disc(cx, cy, r, rgb):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        hline(cx - dx, cx + dx, cy + dy, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, t)))
        hline(cx - dx, cx + dx, cy + dy, rgb)


def line(x0, y0, x1, y1, rgb):
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        _px(x, y, rgb)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def poly(points, rgb):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                t = (y - y0) / float(y1 - y0)
                xs.append(x0 + t * (x1 - x0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hline(int(xs[i]), int(xs[i + 1]), y, rgb)


def star(cx, cy, r, rgb):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    poly([(int(a), int(b)) for a, b in pts], rgb)


# ---------------- 5x7 bitmap font ----------------
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "...#.", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", "..##.", "..##."),
    ',': (".....", ".....", ".....", ".....", "..##.", "..##.", ".#..."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
}


def draw_text(s, cx, y, scale, rgb):
    cw = 6 * scale
    total = len(s) * cw - scale
    x = cx - total // 2
    for ch in s:
        g = FONT.get(ch)
        if g:
            for r, row in enumerate(g):
                for c, bit in enumerate(row):
                    if bit == '#':
                        fill_rect(x + c * scale, y + r * scale,
                                  x + (c + 1) * scale, y + (r + 1) * scale, rgb)
        x += cw


# ---------------- scene pieces ----------------
def marble(cx, cy, r, base):
    disc(cx, cy, r, base)
    light = tuple(min(255, c + 70) for c in base)
    disc(cx - r // 3, cy - r // 3, int(r * 0.55), light)
    disc(cx - r // 3, cy - r // 2, max(2, r // 5), (255, 255, 255))


def drum(cx, top, w, h, body, dark, band):
    x0 = cx - w // 2
    x1 = cx + w // 2
    fill_rect(x0, top, x1, top + h, body)
    ellipse(cx, top, w // 2, 20, dark)
    ellipse(cx, top, w // 2 - 14, 13, (20, 16, 28))
    fill_rect(x0, top + h // 3, x1, top + h // 3 + 10, band)
    fill_rect(x0, top + 2 * h // 3, x1, top + 2 * h // 3 + 10, band)
    ellipse(cx, top + h, w // 2, 16, dark)
    star(cx, top + h // 2, 34, (255, 244, 214))


def figure(x, base_y, rgb):
    disc(x, base_y - 170, 24, rgb)
    fill_rect(x - 30, base_y - 140, x + 30, base_y, rgb)
    ellipse(x, base_y - 140, 30, 16, rgb)


def build_scene():
    # dusk sky gradient: indigo -> purple -> orange horizon
    stops = [(0, (24, 30, 68)), (380, (96, 58, 110)), (640, (255, 140, 66))]
    for y in range(0, 640):
        if y < 380:
            a = stops[0]
            b = stops[1]
            t = y / 380.0
        else:
            a = stops[1]
            b = stops[2]
            t = (y - 380) / 260.0
        rgb = tuple(int(a[1][i] + (b[1][i] - a[1][i]) * t) for i in range(3))
        fb[y * W * 3:(y + 1) * W * 3] = bytes(rgb) * W

    # low sun
    disc(780, 420, 105, (255, 190, 95))
    disc(780, 420, 70, (255, 220, 150))

    # Banjul skyline silhouette
    SIL = (40, 30, 62)
    for x0, x1, top in [(0, 90, 560), (100, 210, 520), (230, 330, 580),
                        (700, 800, 540), (820, 900, 590), (920, 1024, 560)]:
        fill_rect(x0, top, x1, 640, SIL)
    # dome + minaret
    disc(150, 620, 60, SIL)
    fill_rect(880, 480, 896, 640, SIL)
    disc(888, 478, 18, SIL)
    poly([(880, 478), (896, 478), (888, 440)], SIL)

    # lit windows on the skyline
    rng = random.Random(20261206)
    WIN = (255, 200, 90)
    for _ in range(40):
        bx = rng.choice([(0, 90), (100, 210), (230, 330), (700, 800),
                         (820, 900), (920, 1024)])
        wx = rng.randint(bx[0] + 8, bx[1] - 14)
        wy = rng.randint(540, 620)
        fill_rect(wx, wy, wx + 6, wy + 8, WIN)

    # sandy ground
    fill_rect(0, 640, W, H, (214, 164, 102))
    fill_rect(0, 640, W, 648, (190, 140, 84))

    # date strip
    fill_rect(0, 936, W, 990, (40, 30, 62))
    draw_text("DEC 6, 2026", 512, 948, 3, (255, 240, 200))

    # voter silhouettes at the sides, one holding a marble
    FIG = (50, 35, 60)
    figure(110, 900, FIG)
    figure(170, 905, FIG)
    figure(900, 900, FIG)
    figure(955, 905, FIG)
    marble(150, 745, 14, (230, 170, 40))

    # three voting drums
    drum(280, 640, 180, 260, (36, 110, 190), (24, 72, 130), (120, 180, 235))
    drum(512, 640, 180, 260, (34, 150, 90), (20, 96, 58), (110, 210, 150))
    drum(744, 640, 180, 260, (200, 60, 60), (140, 36, 36), (240, 140, 130))

    # a marble resting in the middle drum's opening
    marble(512, 632, 16, (230, 170, 40))

    # the big falling marble above the middle drum, with speed lines
    for lx in (478, 512, 546):
        fill_rect(lx - 2, 400, lx + 2, 448, (255, 240, 200))
    marble(512, 505, 42, (200, 60, 60))

    # scattered marbles on the ground
    palette = [(200, 60, 60), (36, 110, 190), (34, 150, 90),
               (230, 170, 40), (140, 80, 190)]
    spots = [(70, 922, 20), (120, 928, 16), (880, 922, 22),
             (940, 930, 18), (200, 920, 15), (830, 928, 15),
             (400, 922, 17), (620, 926, 16)]
    for i, (mx, my, mr) in enumerate(spots):
        marble(mx, my, mr, palette[i % len(palette)])

    # headline
    draw_text("GAMBIA VOTES", 512, 64, 7, (255, 240, 200))
    fill_rect(512 - 252, 124, 512 + 252, 130, (255, 200, 90))
    draw_text("WITH MARBLES", 512, 140, 5, (255, 200, 90))


# ---------------- PNG encoder ----------------
def _chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    c += struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    return c


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += fb[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    build_scene()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))
    # best-effort local copy next to the script; silently skip on read-only
    try:
        base = os.path.dirname(os.path.abspath(__file__))
        write_png(os.path.join(base, "entry.png"))
    except Exception:
        pass


if __name__ == "__main__":
    main()
