#!/usr/bin/env python3
"""Build-time script: draws the newspaper front page for
"The World in One Picture - Thursday 3 December 2026"
(news-image-20261203) as a 1024x1024 PNG.

Deterministic: fixed palette, fixed fonts, no timestamps,
no randomness, no network. Run: python3 draw.py
Writes entry.png next to this file.
"""

import hashlib
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 26
CONTENT_W = W - 2 * MARGIN          # 972
GUTTER = 18

# ---- fixed palette -------------------------------------------------------
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (179, 39, 30)
BLUE = (27, 42, 74)                # deep blue, lead illustration only
BLUE_MID = (44, 74, 110)
BLUE_LT = (70, 100, 140)
BLUE_PALE = (198, 214, 228)
GOLD = (201, 162, 39)
SKY = (207, 224, 234)
DUSK_TOP = (38, 48, 84)
DUSK_MID = (74, 62, 96)
DUSK_LOW = (120, 80, 86)
SEA = (18, 50, 74)
SEA_LT = (140, 180, 200)
GREY = (138, 131, 120)
WARM_GREY = (176, 164, 140)
GROUND = (232, 221, 196)
CLOUD_DARK = (52, 60, 76)
RAIN = (180, 190, 205)
TRAIN = (8, 14, 30)
WHITE = (255, 255, 255)
YELLOW = (240, 200, 60)

# ---- fonts ---------------------------------------------------------------
FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/noto",
    "/usr/share/fonts/truetype/liberation",
]


def find_font(names):
    for name in names:
        for folder in FONT_DIRS:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return path
    raise FileNotFoundError("none of these fonts found: %s" % (names,))


SERIF_BOLD = find_font(
    ["DejaVuSerif-Bold.ttf", "NotoSerif-Bold.ttf", "LiberationSerif-Bold.ttf"])
SERIF = find_font(
    ["DejaVuSerif.ttf", "NotoSerif-Regular.ttf", "LiberationSerif-Regular.ttf"])
SERIF_ITALIC = find_font(
    ["NotoSerif-Italic.ttf", "LiberationSerif-Italic.ttf"])
SANS = find_font(
    ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"])
SANS_BOLD = find_font(
    ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"])

_font_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


# ---- text helpers --------------------------------------------------------
def wrap(d, text, f, max_w):
    """Word-wrap text to max_w, returning a list of lines."""
    lines = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if not current or d.textlength(trial, font=f) <= max_w:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def fit_lines(d, text, path, size, max_w, max_lines, min_size=12):
    """Shrink the font until the wrapped text fits in max_lines."""
    while size > min_size:
        f = font(path, size)
        lines = wrap(d, text, f, max_w)
        if len(lines) <= max_lines:
            return f, lines
        size -= 1
    f = font(path, min_size)
    return f, wrap(d, text, f, max_w)


def fit_one_line(d, text, path, size, max_w, min_size=12):
    """Shrink the font until the text fits on one line."""
    while size > min_size:
        f = font(path, size)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, min_size)


def draw_lines(d, x, y, lines, f, fill, line_h):
    for i, line in enumerate(lines):
        d.text((x, y + i * line_h), line, font=f, fill=fill)
    return y + len(lines) * line_h


def text_h(f):
    asc, desc = f.getmetrics()
    return asc + desc


def rule(d, x, y, w, weight=1, fill=INK):
    d.rectangle([x, y, x + w - 1, y + weight - 1], fill=fill)


def star_points(cx, cy, r_out, r_in, rot=-90.0):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 36.0)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ---- thumbnails ----------------------------------------------------------
def frame(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], outline=INK, width=1)


def india_thumb(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=SKY)
    # sun
    d.ellipse([x + w - 52, y + 10, x + w - 22, y + 40], fill=GOLD)
    # ground
    d.rectangle([x, y + h - 32, x + w - 1, y + h - 1], fill=GROUND)
    cx = x + w // 2
    # parliament building + dome
    d.rectangle([x + 110, y + 62, x + w - 111, y + h - 33], fill=WARM_GREY)
    d.pieslice([cx - 68, y + 14, cx + 68, y + 82], 180, 360, fill=WARM_GREY)
    d.line([cx, y + 6, cx, y + 16], fill=INK, width=2)
    d.ellipse([cx - 3, y + 3, cx + 3, y + 9], fill=GOLD)
    # colonnade on the facade
    for i in range(5):
        col_x = x + 132 + i * 52
        d.rectangle([col_x, y + 74, col_x + 10, y + h - 33], fill=PAPER)
    # big 850 on the facade, on a small paper plaque so it stays legible
    f850 = font(SERIF_BOLD, 40)
    label = "850"
    lw = d.textlength(label, font=f850)
    d.rectangle([cx - lw / 2 - 8, y + 74, cx + lw / 2 + 8, y + 118],
                fill=PAPER)
    d.text((cx - lw / 2, y + 76), label, font=f850, fill=RED)
    # row of seats along the bottom
    for i in range(9):
        sx = x + 44 + i * 46
        d.rectangle([sx, y + h - 28, sx + 26, y + h - 18], fill=INK)
        d.rectangle([sx + 3, y + h - 18, sx + 23, y + h - 12], fill=INK)
    # small Indian tricolour on a pole
    d.line([x + 26, y + 34, x + 26, y + h - 32], fill=INK, width=2)
    d.rectangle([x + 26, y + 34, x + 56, y + 42], fill=(255, 153, 51))
    d.rectangle([x + 26, y + 42, x + 56, y + 50], fill=WHITE)
    d.rectangle([x + 26, y + 50, x + 56, y + 58], fill=(19, 136, 8))
    frame(d, x, y, w, h)


def kyiv_thumb(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + 48], fill=DUSK_TOP)
    d.rectangle([x, y + 48, x + w - 1, y + 96], fill=DUSK_MID)
    d.rectangle([x, y + 96, x + w - 1, y + h - 1], fill=DUSK_LOW)
    # dusk skyline
    heights = [58, 40, 72, 48, 64, 36, 56, 44]
    bx = x + 6
    for i, bh in enumerate(heights):
        bw = 52
        d.rectangle([bx, y + h - bh, bx + bw, y + h - 1], fill=(20, 22, 38))
        # only as many lit-window rows as fit inside this building
        rows = max(0, (bh - 16) // 14)
        for wy in range(rows):
            for wx in range(2):
                wxp = bx + 8 + wx * 22
                wyp = y + h - bh + 8 + wy * 14
                d.rectangle([wxp, wyp, wxp + 5, wyp + 4], fill=GOLD)
        bx += bw + 4
    # missile trails
    d.line([x + 52, y + 14, x + 178, y + 66], fill=WHITE, width=2)
    d.ellipse([x + 172, y + 60, x + 184, y + 72], fill=YELLOW)
    d.line([x + 300, y + 8, x + 384, y + 58], fill=WHITE, width=2)
    d.ellipse([x + 378, y + 52, x + 390, y + 64], fill=YELLOW)
    # residence with shrapnel burst above its roof
    hx, hy = x + w - 118, y + 92
    d.polygon([(hx, hy), (hx + 34, hy - 22), (hx + 68, hy)], fill=(20, 22, 38))
    d.rectangle([hx + 6, hy, hx + 62, hy + 26], fill=(20, 22, 38))
    d.rectangle([hx + 26, hy + 10, hx + 40, hy + 26], fill=GOLD)
    burst_cx, burst_cy = hx + 34, hy - 34
    for k in range(8):
        a = math.radians(k * 45.0)
        ex = burst_cx + 22 * math.cos(a)
        ey = burst_cy + 22 * math.sin(a)
        d.line([burst_cx, burst_cy, ex, ey], fill=YELLOW, width=2)
    d.ellipse([burst_cx - 4, burst_cy - 4, burst_cx + 4, burst_cy + 4],
              fill=YELLOW)
    frame(d, x, y, w, h)


def mauritania_thumb(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=SEA)
    # waves
    for wy, wx0 in ((y + 22, x + 8), (y + 48, x + 40), (y + 74, x + 4)):
        d.arc([wx0, wy, wx0 + 70, wy + 22], 200, 340, fill=SEA_LT, width=2)
    # upturned boat hull
    d.pieslice([x + 78, y + 26, x + 178, y + 74], 180, 360, fill=(40, 32, 24))
    d.rectangle([x + 78, y + 48, x + 178, y + 54], fill=(40, 32, 24))
    # life ring
    rx, ry = x + 232, y + 56
    d.ellipse([rx - 24, ry - 24, rx + 24, ry + 24], outline=RED, width=6)
    for dx, dy in ((0, -24), (0, 24), (-24, 0), (24, 0)):
        d.rectangle([rx + dx - 5, ry + dy - 5, rx + dx + 5, ry + dy + 5],
                    fill=WHITE)
    # people in the water
    for px, py in ((x + 40, y + 66), (x + 58, y + 80), (x + 268, y + 82)):
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=INK)
    frame(d, x, y, w, h)


def buffett_thumb(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=BLUE)
    # faint grid
    for gy in (y + 28, y + 56, y + 84):
        d.line([x + 6, gy, x + w - 7, gy], fill=(40, 60, 95), width=1)
    # gold Berkshire B monogram
    fb = font(SERIF_BOLD, 68)
    d.text((x + 16, y + 14), "B", font=fb, fill=GOLD)
    # rising chart line
    pts = [(x + 108, y + 80), (x + 148, y + 64), (x + 182, y + 68),
           (x + 222, y + 46), (x + 262, y + 32), (x + 294, y + 18)]
    d.line(pts, fill=GOLD, width=3, joint="curve")
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=WHITE)
    d.polygon([(x + 294, y + 18), (x + 282, y + 16), (x + 292, y + 30)],
              fill=GOLD)
    frame(d, x, y, w, h)


def california_thumb(d, x, y, w, h):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=(74, 84, 104))
    # rain clouds
    for ex, ey, ew, eh in ((x + 6, y + 6, 110, 30), (x + 70, y + 2, 130, 34),
                           (x + 180, y + 10, 120, 28), (x + 130, y + 20, 110, 26)):
        d.ellipse([ex, ey, ex + ew, ey + eh], fill=CLOUD_DARK)
    # lightning bolt
    d.polygon([(x + 208, y + 20), (x + 196, y + 48), (x + 206, y + 48),
               (x + 196, y + 74), (x + 218, y + 42), (x + 208, y + 42)],
              fill=YELLOW)
    # rain streaks
    for i in range(12):
        rx = x + 14 + i * 24
        ry = y + 44 + (i % 3) * 8
        d.line([rx, ry, rx - 6, ry + 14], fill=RAIN, width=2)
    # flood waves over a low skyline
    for bx, bw, bh in ((x + 8, 60, 22), (x + 76, 44, 16), (x + 128, 70, 26),
                       (x + 206, 52, 18), (x + 264, 40, 14)):
        d.rectangle([bx, y + h - bh, bx + bw, y + h - 1], fill=(24, 28, 44))
    d.arc([x + 4, y + h - 22, x + 120, y + h + 2], 200, 340, fill=WHITE, width=2)
    d.arc([x + 150, y + h - 18, x + 300, y + h + 4], 200, 340, fill=WHITE, width=2)
    frame(d, x, y, w, h)


# ---- lead illustration ---------------------------------------------------
def hero_illustration(d, x, y, w, h):
    """Great Hall of the People, the two flags, red carpet, armoured train."""
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=BLUE)
    cx = x + w // 2
    # roof slabs
    d.rectangle([x + 14, y + 40, x + w - 15, y + 46], fill=BLUE_LT)
    d.rectangle([x + 22, y + 46, x + w - 23, y + 58], fill=BLUE_LT)
    # hall body
    d.rectangle([x + 28, y + 58, x + w - 29, y + 130], fill=BLUE_MID)
    # colonnade
    for i in range(9):
        col_x = x + 44 + i * 36
        d.rectangle([col_x, y + 66, col_x + 8, y + 128], fill=BLUE_PALE)
    # central door
    d.rectangle([cx - 15, y + 98, cx + 15, y + 128], fill=(10, 18, 36))
    d.rectangle([cx - 15, y + 98, cx + 15, y + 128], outline=GOLD, width=1)
    # steps
    for sy in (y + 132, y + 137, y + 142):
        d.line([x + 58, sy, x + w - 59, sy], fill=BLUE_PALE, width=1)
    # red carpet down the steps
    d.polygon([(cx - 15, y + 128), (cx + 15, y + 128),
               (cx + 30, y + 142), (cx - 30, y + 142)], fill=RED)
    # China flag (left) and North Korea flag (right)
    # China: red field, one large gold star + four small ones
    fx = x + 52
    d.line([fx, y + 58, fx, y + 104], fill=BLUE_PALE, width=2)
    d.rectangle([fx, y + 60, fx + 52, y + 94], fill=RED)
    d.polygon(star_points(fx + 13, y + 72, 7, 3), fill=GOLD)
    for sx, sy in ((fx + 30, y + 66), (fx + 38, y + 72),
                   (fx + 38, y + 80), (fx + 30, y + 86)):
        d.polygon(star_points(sx, sy, 3, 1.2), fill=GOLD)
    # North Korea: blue-white-red-white-blue bands, white disc, red star
    nx = x + w - 104
    d.line([nx + 52, y + 58, nx + 52, y + 104], fill=BLUE_PALE, width=2)
    d.rectangle([nx, y + 60, nx + 52, y + 66], fill=(0, 82, 180))
    d.rectangle([nx, y + 66, nx + 52, y + 70], fill=WHITE)
    d.rectangle([nx, y + 70, nx + 52, y + 84], fill=RED)
    d.rectangle([nx, y + 84, nx + 52, y + 88], fill=WHITE)
    d.rectangle([nx, y + 88, nx + 52, y + 94], fill=(0, 82, 180))
    d.ellipse([nx + 18, y + 69, nx + 34, y + 85], fill=WHITE)
    d.polygon(star_points(nx + 26, y + 77, 6, 2.4), fill=RED)
    # armoured train silhouette along the bottom
    d.rectangle([x + 8, y + h - 22, x + w - 9, y + h - 8], fill=TRAIN)
    for i in range(6):
        wx0 = x + 22 + i * 60
        d.rectangle([wx0, y + h - 19, wx0 + 26, y + h - 11],
                    fill=(150, 160, 190))
    d.line([x + 4, y + h - 5, x + w - 5, y + h - 5], fill=BLUE_PALE, width=1)
    frame(d, x, y, w, h)


# ---- page ----------------------------------------------------------------
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead (y 0-118) ----------------------------------------------
    name = "THE WORLD IN ONE PICTURE"
    fname = fit_one_line(d, name, SERIF_BOLD, 56, CONTENT_W, min_size=40)
    nw = d.textlength(name, font=fname)
    d.text((MARGIN + (CONTENT_W - nw) / 2, 10), name, font=fname, fill=INK)
    rule(d, MARGIN, 84, CONTENT_W, 1)
    rule(d, MARGIN, 88, CONTENT_W, 1)
    fdate = font(SANS_BOLD, 15)
    left = "THURSDAY, 3 DECEMBER 2026"
    centre = "ONE DAY \u00b7 ONE PAGE \u00b7 ALL THE NEWS"
    right = "PRICE: FREE"
    d.text((MARGIN, 96), left, font=fdate, fill=INK)
    cw = d.textlength(centre, font=fdate)
    d.text((MARGIN + (CONTENT_W - cw) / 2, 96), centre, font=fdate, fill=INK)
    rw = d.textlength(right, font=fdate)
    d.text((MARGIN + CONTENT_W - rw, 96), right, font=fdate, fill=INK)
    rule(d, MARGIN, 114, CONTENT_W, 2)

    # ---- lead (y 118-470) -------------------------------------------------
    fkick = font(SANS_BOLD, 16)
    d.text((MARGIN, 126), "CHINA \u00b7 KIM'S FIRST STATE VISIT",
           font=fkick, fill=RED)

    lead_head = "KIM IN BEIJING \u2014 RED CARPET FOR THE HERMIT KING"
    fhead, head_lines = fit_lines(d, lead_head, SERIF_BOLD, 46,
                                  CONTENT_W, 2, min_size=30)
    head_lh = int(text_h(fhead) * 1.12)
    draw_lines(d, MARGIN, 148, head_lines, fhead, INK, head_lh)
    content_top = 148 + len(head_lines) * head_lh + 10

    left_x = MARGIN
    left_w = 556
    right_x = left_x + left_w + GUTTER          # 600
    right_w = W - MARGIN - right_x             # 398

    deck = ("Kim Jong Un rides his armoured train into Beijing for the first "
            "state visit by a North Korean leader in 44 years \u2014 a "
            "21-gun salute, a red carpet, and tea with Xi Jinping.")
    fdeck = font(SERIF_ITALIC, 18)
    deck_lines = wrap(d, deck, fdeck, left_w)
    y = draw_lines(d, left_x, content_top, deck_lines, fdeck, INK, 23)

    body = ("Xi calls the visit \u2018historic\u2019 and says the two sides "
            "reached important agreements at Zhongnanhai. Kim\u2019s seventh "
            "trip to China \u2014 and his first with full state-visit "
            "honours \u2014 comes weeks after he snubbed President Trump\u2019s "
            "offer of talks.")
    fbody = font(SERIF, 16)
    body_lines = wrap(d, body, fbody, left_w)
    y = draw_lines(d, left_x, y + 10, body_lines, fbody, INK, 21)
    assert y <= 468, "lead body overflows: ends at %d" % y

    panel_h = 160
    hero_illustration(d, right_x, content_top, right_w, panel_h)
    caption = "First state visit by a North Korean leader since 1982."
    fcap = font(SERIF_ITALIC, 12)
    cap_lines = wrap(d, caption, fcap, right_w)
    cap_y = content_top + panel_h + 6
    draw_lines(d, right_x, cap_y, cap_lines, fcap, INK, 17)
    assert cap_y + len(cap_lines) * 17 <= 468, "caption overflows"

    # ---- second row: India + Kyiv (y 470-650) ----------------------------
    rule(d, MARGIN, 470, CONTENT_W, 1)
    col_w = (CONTENT_W - GUTTER) // 2           # 477
    col2_x = MARGIN + col_w + GUTTER            # 521
    row2 = [
        (MARGIN, "INDIA VOTES TO EXPAND PARLIAMENT TO 850 SEATS",
         india_thumb),
        (col2_x, "SHRAPNEL HITS BRITISH ENVOY'S HOME IN KYIV",
         kyiv_thumb),
    ]
    for cx, headline, thumb_fn in row2:
        fh = fit_one_line(d, headline, SERIF_BOLD, 22, col_w, min_size=15)
        d.text((cx, 474), headline, font=fh, fill=INK)
        thumb_fn(d, cx, 500, col_w, 150)
    rule(d, MARGIN + col_w + GUTTER // 2, 474, 1, 176, fill=GREY)

    # ---- third row: Mauritania + Buffett + California (y 650-830) --------
    rule(d, MARGIN, 656, CONTENT_W, 1)
    col3_w = (CONTENT_W - 2 * GUTTER) // 3      # 312
    col3_xs = [MARGIN, MARGIN + col3_w + GUTTER,
               MARGIN + 2 * (col3_w + GUTTER)]
    row3 = [
        ("224 DEAD AS MIGRANT BOAT CAPSIZES OFF MAURITANIA",
         mauritania_thumb),
        ("BUFFETT DIES AT 96 \u2014 THE ORACLE BOWS OUT", buffett_thumb),
        ("STORM BEARING DOWN ON SOUTHERN CALIFORNIA", california_thumb),
    ]
    for cx, (headline, thumb_fn) in zip(col3_xs, row3):
        fh, lines = fit_lines(d, headline, SERIF_BOLD, 20, col3_w, 2,
                              min_size=14)
        draw_lines(d, cx, 664, lines, fh, INK, 24)
        thumb_fn(d, cx, 718, col3_w, 100)
    for gx in (MARGIN + col3_w + GUTTER // 2,
               MARGIN + 2 * col3_w + 3 * GUTTER // 2):
        rule(d, gx, 664, 1, 154, fill=GREY)

    # ---- IN BRIEF strip (y 830-972) ---------------------------------------
    rule(d, MARGIN, 828, CONTENT_W, 2)
    d.rectangle([MARGIN, 834, MARGIN + CONTENT_W - 1, 863], fill=INK)
    fbrief_head = font(SANS_BOLD, 18)
    d.text((MARGIN + 10, 838), "IN BRIEF", font=fbrief_head, fill=WHITE)
    briefs_left = [
        "Michael Caine dies at 93",
        "US Senate passes Epstein files bill unanimously",
        "Trump seeks a $1.5tn defence budget",
        "Estonia closes its border with Russia indefinitely",
    ]
    briefs_right = [
        "Gukesh draws Game 7, trails Sindarov by two",
        "India-New Zealand Test drawn 0-0",
        "UN probe: Israel may have committed war crimes in Lebanon",
        "Oxford Word of the Year is \u201cslopaganda\u201d",
    ]
    fbrief = font(SANS, 14)
    for col_x, items in ((MARGIN, briefs_left), (col2_x, briefs_right)):
        for i, item in enumerate(items):
            iy = 872 + i * 25
            d.rectangle([col_x, iy + 4, col_x + 8, iy + 12], fill=RED)
            d.text((col_x + 16, iy), item, font=fbrief, fill=INK)

    # ---- footer (y 972-1000) ----------------------------------------------
    rule(d, MARGIN, 976, CONTENT_W, 1)
    ffoot = font(SANS, 13)
    foot = ("Drawn entirely in code \u00b7 No photographs \u00b7 Headlines as "
            "reported on Thursday 3 December 2026")
    fw = d.textlength(foot, font=ffoot)
    d.text((MARGIN + (CONTENT_W - fw) / 2, 983), foot, font=ffoot, fill=INK)

    img.save(OUT_PATH, format="PNG")
    data = open(OUT_PATH, "rb").read()
    print("wrote %s 1024x1024 %d bytes sha256 %s"
          % (OUT_PATH, len(data), hashlib.sha256(data).hexdigest()))
    return OUT_PATH


if __name__ == "__main__":
    build()
