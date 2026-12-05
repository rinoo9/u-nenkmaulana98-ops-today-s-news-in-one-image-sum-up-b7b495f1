#!/usr/bin/env python3
"""Compose the 6 December 2026 world-news front page (1024x1024).

Reads the four press-style illustrations in assets/ (generated in the
build session from the day's verified reports) and lays them out as a
newspaper front page: masthead with the date, one hero story, three
supporting stories with captions, and a bottom strip for chess and a
second brief. Writes entry.png next to this script.

Deterministic: fixed layout, fixed fonts, fixed crops, no timestamps,
no randomness. Run twice and the bytes are identical.
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

W, H = 1024, 1024
PAPER = (248, 245, 238)      # warm newsprint
INK = (20, 20, 20)           # near-black
RED = (158, 27, 27)          # masthead date accent
GREY = (96, 92, 84)          # source lines
RULE = (20, 20, 20)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(img, w, h):
    """Centre-crop to the exact aspect, deterministic."""
    return ImageOps.fit(img, (w, h), Image.LANCZOS)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap to a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- Masthead -------------------------------------------------
    title_f = font(SERIF_BOLD, 58)
    d.text((W // 2, 8), "WORLD NEWS", font=title_f, fill=INK, anchor="ma")
    date_f = font(SANS_BOLD, 25)
    d.text((W // 2, 72), "SUNDAY  6  DECEMBER  2026", font=date_f,
           fill=RED, anchor="ma")
    d.line([(16, 104), (W - 16, 104)], fill=RULE, width=3)

    # ---- Hero: F-16 down near the Strait of Hormuz ----------------
    hero = fit(Image.open(os.path.join(ASSETS, "hormuz.png")), 992, 360)
    page.paste(hero, (16, 114))
    hero_head = font(SANS_BOLD, 29)
    d.text((16, 482), "F-16 down near Hormuz; pilot saved by drone boat",
           font=hero_head, fill=INK)
    hero_sub = font(SANS, 19)
    d.text((16, 516),
           "Pentagon suspects an Iranian missile; Iran claims friendly fire,",
           font=hero_sub, fill=INK)
    d.text((16, 538),
           "and its navy says it seized a US unmanned vessel overnight.",
           font=hero_sub, fill=INK)
    src_f = font(SANS, 15)
    d.text((16, 562), "US CENTCOM \u00b7 AP \u00b7 Wall Street Journal \u00b7 Fox News \u2014 4\u20135 Dec 2026",
           font=src_f, fill=GREY)
    d.line([(16, 588), (W - 16, 588)], fill=RULE, width=2)

    # ---- Three supporting stories ----------------------------------
    stories = [
        ("bitcoin.png", "Bitcoin crashes to $40,907",
         "Worst week in six years as AI encryption fears bite; "
         "it steadied near $44,410 by Saturday evening.",
         "TokenPost \u00b7 TradingView \u2014 5 Dec 2026"),
        ("gambia.png", "Gambia votes for president",
         "Barrow seeks a third term; 1.1m voters, seven candidates, "
         "results due Sunday night.",
         "France 24 \u00b7 Reuters \u2014 5\u20136 Dec 2026"),
        ("waltz.png", "Waltz to run White House briefings",
         "Trump names UN envoy Mike Waltz press secretary "
         "from 1 Jan 2027.",
         "AP \u00b7 Daily Jagran \u00b7 6 Dec 2026"),
    ]
    col_w, gap, x0, photo_y, photo_h = 320, 16, 16, 600, 176
    head_f = font(SANS_BOLD, 20)
    body_f = font(SANS, 16)
    for i, (fname, head, body, src) in enumerate(stories):
        x = x0 + i * (col_w + gap)
        img = fit(Image.open(os.path.join(ASSETS, fname)), col_w, photo_h)
        page.paste(img, (x, photo_y))
        y = photo_y + photo_h + 8
        y = draw_lines(d, wrap(d, head, head_f, col_w), x, y,
                       head_f, INK, 23)
        y = draw_lines(d, wrap(d, body, body_f, col_w), x, y + 2,
                       body_f, INK, 19)
        d.text((x, y + 4), src, font=src_f, fill=GREY)
    d.line([(16, 934), (W - 16, 934)], fill=RULE, width=2)

    # ---- Bottom strip: chess + Fujian -------------------------------
    strip_f = font(SANS_BOLD, 19)
    d.text((16, 944),
           "CHESS \u2014 Sindarov leads Gukesh 5.5\u20133.5 after Game 9 draw; Game 10 today",
           font=strip_f, fill=INK)
    d.text((16, 970),
           "FUJIAN \u2014 Truck fire in a highway tunnel kills 22 (SCMP \u00b7 5 Dec 2026)",
           font=strip_f, fill=INK)
    foot_f = font(SANS, 13)
    d.text((W - 16, 998), "FIDE \u00b7 Chess.com \u00b7 Reuters \u00b7 CNN \u00b7 AP",
           font=foot_f, fill=GREY, anchor="ra")

    out = os.path.join(HERE, "entry.png")
    page.save(out, "PNG", optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes)" % (out, size))
    if size > 1048576:
        # PNG too heavy: JPEG bytes in entry.png are allowed by the rules.
        page.save(out, "JPEG", quality=85, optimize=True)
        size = os.path.getsize(out)
        print("PNG over 1 MiB; saved JPEG bytes instead (%d bytes)" % size)
    if size > 1048576:
        page.save(out, "JPEG", quality=75, optimize=True)
        size = os.path.getsize(out)
        print("still over 1 MiB; saved JPEG q75 (%d bytes)" % size)
    digest = hashlib.sha256(open(out, "rb").read()).hexdigest()
    # Verification only: the digest is printed, the file bytes are untouched.
    print("entry sha256 %s" % digest)


if __name__ == "__main__":
    main()
