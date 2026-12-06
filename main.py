"""news-image-20261206 r2: one image summing up Dec 6, 2026 world news.

The story: Bitcoin flash-crashed below $41,000 on Friday Dec 5 -- its
lowest since January 2024, about 67% below the $126,198 all-time high --
after the NSA/CISA/White House post-quantum cryptography warning and
OpenAI/Anthropic disclosing AI models that found weaknesses in the
cryptography protecting the internet. Over $9B liquidated in a week,
ETFs bled $1.25B in 48 hours, and the Fear & Greed Index sits at 6:
extreme fear.

The image: one flat-illustration scene. A giant gold Bitcoin coin,
cracked, tumbles down a plunging red chart from a $126K peak to $41K.
A looming quantum-computer robot zaps it with lightning. A fear gauge
reads 6, extreme fear. Red arrows mark $9B liquidated.

Pure stdlib (hashlib/math/os/random/struct/zlib). No Pillow anywhere.
Deterministic: fixed seed, byte-identical across runs.
"""

import hashlib
import math
import os
import random
import struct
import zlib

W = 1024
H = 1024

# ------------------------------------------------------------------ canvas
img = bytearray(W * H * 3)


def _set(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        img[i] = c[0]
        img[i + 1] = c[1]
        img[i + 2] = c[2]


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, int(x0))
    y0 = max(0, int(y0))
    x1 = min(W, int(x1))
    y1 = min(H, int(y1))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        img[i:i + len(row)] = row


def disc(cx, cy, r, c):
    for dy in range(-r, r + 1):
        dx = math.isqrt(max(0, r * r - dy * dy))
        y = cy + dy
        if 0 <= y < H:
            x0 = max(0, cx - dx)
            x1 = min(W - 1, cx + dx)
            i0 = (y * W + x0) * 3
            img[i0:(y * W + x1 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def line(x0, y0, x1, y1, c, t=1):
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    r = max(0, t // 2)
    for s in range(steps + 1):
        x = x0 + dx * s // steps
        y = y0 + dy * s // steps
        if r:
            disc(x, y, r, c)
        else:
            _set(x, y, c)


def polyline(points, c, t=1):
    for a, b in zip(points, points[1:]):
        line(a[0], a[1], b[0], b[1], c, t)


def poly(points, c):
    ys = [p[1] for p in points]
    y0 = max(0, int(math.floor(min(ys))))
    y1 = min(H - 1, int(math.ceil(max(ys))))
    n = len(points)
    for y in range(y0, y1 + 1):
        xs = []
        for i in range(n):
            x0, ya = points[i]
            x1, yb = points[(i + 1) % n]
            if ya == yb:
                continue
            if (ya <= y < yb) or (yb <= y < ya):
                xs.append(x0 + (y - ya) * (x1 - x0) / (yb - ya))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[k])))
            xb = min(W - 1, int(math.floor(xs[k + 1])))
            if xa <= xb:
                i0 = (y * W + xa) * 3
                img[i0:(y * W + xb + 1) * 3] = bytes(c) * (xb - xa + 1)


def wedge(cx, cy, r_out, r_in, a0, a1, c):
    """Fill an annular sector from angle a0 to a1 (degrees, 0=right, 90=up)."""
    pts = []
    steps = max(2, int(abs(a1 - a0) / 3) + 1)
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        pts.append((cx + r_out * math.cos(a), cy - r_out * math.sin(a)))
    for i in range(steps + 1):
        a = math.radians(a1 + (a0 - a1) * i / steps)
        pts.append((cx + r_in * math.cos(a), cy - r_in * math.sin(a)))
    poly(pts, c)


# -------------------------------------------------------------------- font
# 5x7 bitmap font, each glyph one 35-char string of "0"/"1" rows.
FONT = {
    "A": "01110100011000111111100011000110001",
    "B": "11110100011000111110100011000111110",
    "C": "01110100011000010000100001000101110",
    "D": "11110100011000110001100011000111110",
    "E": "11111100001000011110100001000011111",
    "F": "11111100001000011110100001000010000",
    "G": "01110100011000010111100011000101111",
    "H": "10001100011000111111100011000110001",
    "I": "01110001000010000100001000010001110",
    "J": "00111000100001000010000101001001100",
    "K": "10001100101010011000101001001010001",
    "L": "10000100001000010000100001000011111",
    "M": "10001110111010110101100011000110001",
    "N": "10001110011010110011100011000110001",
    "O": "01110100011000110001100011000101110",
    "P": "11110100011000111110100001000010000",
    "Q": "01110100011000110001101011001001101",
    "R": "11110100011000111110101001001010001",
    "S": "01111100001000001110000010000111110",
    "T": "11111001000010000100001000010000100",
    "U": "10001100011000110001100011000101110",
    "V": "10001100011000110001100010101000100",
    "W": "10001100011000110101101011101110001",
    "X": "10001100010101000100010101000110001",
    "Y": "10001100010101000100001000010000100",
    "Z": "11111000010001000100010001000011111",
    "0": "01110100011001110101110011000101110",
    "1": "00100011000010000100001000010001110",
    "2": "01110100010000100110010001000011111",
    "3": "11111000100010000010000011000101110",
    "4": "00010001100101010010111110001000010",
    "5": "11111100001111000001000011000101110",
    "6": "00110010001000011110100011000101110",
    "7": "11111000010001000100010001000010000",
    "8": "01110100011000101110100011000101110",
    "9": "01110100011000101111000010001001100",
    "$": "00100011111010001110001011111000100",
    "%": "11001110100001000100010000101110011",
    ",": "00000000000000000000001100010001000",
    ".": "00000000000000000000000000110001100",
    "-": "00000000000000001110000000000000000",
    ":": "00000011000110000000011000110000000",
    "!": "00100001000010000100001000000000100",
    " ": "00000000000000000000000000000000000",
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, x, y, scale, c):
    cx = x
    for ch in s.upper():
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r * 5:(r + 1) * 5]
            for col, bit in enumerate(row):
                if bit == "1":
                    fill_rect(cx + col * scale, y + r * scale,
                              cx + (col + 1) * scale, y + (r + 1) * scale, c)
        cx += 6 * scale


# ------------------------------------------------------------------ palette
BG_TOP = (10, 14, 36)
BG_BOT = (30, 12, 40)
WHITE = (255, 255, 255)
GOLD = (242, 183, 5)
GOLD_LT = (255, 201, 60)
GOLD_DK = (184, 124, 4)
COIN_B = (122, 74, 0)
CRACK = (107, 63, 0)
RED = (230, 57, 70)
RED_DK = (185, 28, 28)
RED_LT = (255, 107, 107)
CYAN = (34, 211, 238)
BOLT = (253, 224, 71)
GRID = (35, 43, 69)
GRAY = (154, 163, 178)
STEEL = (138, 147, 166)
ROBOT = (35, 40, 56)
ROBOT_EDGE = (74, 85, 120)
ROBOT_DK = (16, 19, 32)
GREEN = (34, 197, 94)
GREEN_LT = (163, 230, 53)
YELLOW = (234, 179, 8)


# ------------------------------------------------------------------- scene
def draw():
    # Night-sky gradient.
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        i0 = y * W * 3
        img[i0:i0 + W * 3] = bytes(c) * W

    # Stars in the upper sky.
    rng = random.Random(20261206)
    for _ in range(140):
        x = rng.randrange(20, W - 20)
        y = rng.randrange(20, 520)
        r = 1 if rng.random() < 0.7 else 2
        c = WHITE if rng.random() < 0.7 else (255, 220, 150)
        disc(x, y, r, c)

    # Headline.
    title = "BITCOIN FLASH CRASH"
    tx = (W - text_width(title, 7)) // 2
    draw_text(title, tx, 48, 7, GOLD)
    fill_rect(tx, 108, tx + text_width(title, 7), 112, GOLD)
    sub = "FALLS BELOW $41,000"
    draw_text(sub, (W - text_width(sub, 4)) // 2, 128, 4, (255, 82, 82))

    # Faint horizontal grid.
    for gy in (260, 380, 500, 620, 740, 860):
        fill_rect(60, gy, 964, gy + 1, GRID)

    # Dashed support line at the $41K level.
    for dx in range(360, 961, 20):
        fill_rect(dx, 820, min(dx + 12, 961), 821, (74, 85, 120))

    # Plunging red chart, $126K peak down to $41K.
    chart = [(120, 300), (200, 335), (280, 320), (360, 405), (440, 385),
             (520, 480), (600, 465), (680, 570), (760, 650), (820, 730),
             (880, 820)]
    polyline(chart, RED, 7)

    # Red candlesticks along the fall.
    for cx, wy0, wy1, by0, by1 in ((280, 300, 345, 312, 338),
                                   (440, 365, 410, 377, 402),
                                   (600, 445, 490, 457, 482),
                                   (760, 628, 675, 640, 668)):
        line(cx, wy0, cx, wy1, RED_DK, 2)
        fill_rect(cx - 8, by0, cx + 9, by1, RED_DK)

    # Peak flag and label.
    line(120, 300, 120, 248, GOLD, 3)
    poly([(120, 248), (152, 256), (120, 264)], GOLD)
    draw_text("$126K", 160, 232, 3, GOLD)

    # Motion streaks behind the tumbling coin.
    for a, b in (((505, 455), (560, 490)), ((495, 520), (550, 550)),
                 ((530, 415), (580, 445))):
        line(a[0], a[1], b[0], b[1], STEEL, 4)

    # The giant cracked gold coin.
    disc(690, 620, 150, GOLD_DK)
    disc(690, 620, 138, GOLD)
    disc(690, 620, 118, GOLD_LT)
    draw_text("B", 650, 564, 16, COIN_B)
    line(676, 548, 676, 692, COIN_B, 5)
    line(704, 548, 704, 692, COIN_B, 5)
    polyline([(600, 520), (645, 560), (615, 605), (680, 650), (650, 700),
              (720, 740)], CRACK, 7)

    # "$41K" label at the end of the fall.
    draw_text("$41K", 884, 836, 3, RED_LT)

    # Quantum-computer robot looming top-right.
    line(890, 190, 890, 158, ROBOT_EDGE, 4)
    disc(890, 152, 8, CYAN)
    disc(890, 152, 3, WHITE)
    fill_rect(800, 190, 981, 331, ROBOT)
    fill_rect(800, 190, 981, 194, ROBOT_EDGE)
    fill_rect(800, 327, 981, 331, ROBOT_EDGE)
    fill_rect(800, 190, 804, 331, ROBOT_EDGE)
    fill_rect(977, 190, 981, 331, ROBOT_EDGE)
    disc(845, 252, 15, CYAN)
    disc(935, 252, 15, CYAN)
    disc(841, 248, 5, WHITE)
    disc(931, 248, 5, WHITE)
    fill_rect(828, 292, 953, 308, ROBOT_DK)
    for i in range(5):
        fill_rect(836 + i * 24, 296, 852 + i * 24, 304, CYAN)
    polyline([(850, 331), (822, 400), (858, 428), (828, 498), (868, 545)],
             BOLT, 5)
    polyline([(925, 331), (955, 405), (920, 448), (950, 520)], BOLT, 5)
    draw_text("QUANTUM SCARE", 775, 348, 3, CYAN)

    # Fear gauge, bottom-left: index 6 of 100, extreme fear.
    gx, gy = 215, 850
    wedge(gx, gy, 120, 96, 180, 135, RED)
    wedge(gx, gy, 120, 96, 135, 90, YELLOW)
    wedge(gx, gy, 120, 96, 90, 45, GREEN_LT)
    wedge(gx, gy, 120, 96, 45, 0, GREEN)
    for v in (0, 25, 50, 75, 100):
        a = math.radians(180 - v * 1.8)
        line(int(gx + 124 * math.cos(a)), int(gy - 124 * math.sin(a)),
             int(gx + 132 * math.cos(a)), int(gy - 132 * math.sin(a)),
             WHITE, 3)
    na = math.radians(180 - 6 * 1.8)
    line(gx, gy, int(gx + 88 * math.cos(na)), int(gy - 88 * math.sin(na)),
         WHITE, 6)
    disc(gx, gy, 10, WHITE)
    disc(gx, gy, 5, RED)
    draw_text("FEAR 6", gx - text_width("FEAR 6", 4) // 2, 688, 4, WHITE)
    draw_text("EXTREME FEAR", gx - text_width("EXTREME FEAR", 3) // 2,
              872, 3, RED_LT)

    # Liquidation arrows and label, bottom-right.
    for ax in (672, 732, 792):
        fill_rect(ax + 9, 838, ax + 18, 854, RED)
        poly([(ax, 852), (ax + 26, 852), (ax + 13, 880)], RED)
    draw_text("$9B LIQUIDATED", 640, 905, 4, RED_LT)
    draw_text("DEC 6, 2026", 700, 955, 3, GRAY)


# --------------------------------------------------------------------- png
def png_bytes(rgb, w, h):
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    assert all(len(v) == 35 for v in FONT.values()), "font glyph length"
    draw()
    data = png_bytes(img, W, H)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    with open(out, "wb") as f:
        f.write(data)
    os.chmod(out, 0o644)
    # Best-effort local copy next to this script; the grader copy may be
    # read-only, so a failure here must never break the entry.
    try:
        local = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "entry.png")
        if local != out:
            with open(local, "wb") as f:
                f.write(data)
            os.chmod(local, 0o644)
    except OSError:
        pass
    print("wrote %s (%d bytes, sha256 %s)"
          % (out, len(data), hashlib.sha256(data).hexdigest()))
    # Read-back verification: the written PNG must be a valid 1024x1024
    # image, or the run is a failure even if nothing raised above.
    with open(out, "rb") as f:
        head = f.read(33)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    w_png, h_png = struct.unpack(">II", head[16:24])
    assert (w_png, h_png) == (W, H), "bad PNG size %dx%d" % (w_png, h_png)
    print("read-back OK: %dx%d" % (w_png, h_png))


if __name__ == "__main__":
    main()
