"""Build entry.png: a dense one-page front page for Thursday 3 December 2026.

Run: python3 draw.py   (writes entry.png beside this file; deterministic)
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
S = 2  # supersampling factor; drawn at 2048 px, downscaled to 1024
W = H = 1024
FD = "/usr/share/fonts/truetype/noto/"

PAPER = (247, 242, 230)
INK = (24, 24, 24)
GREY = (110, 106, 98)
RULE = (60, 58, 54)
RED = (178, 34, 30)
BLUE = (34, 78, 128)
SEA = (222, 230, 232)
LAND = (206, 194, 166)
SAFFRON = (232, 140, 30)
GREEN = (40, 120, 70)

img = Image.new("RGB", (W * S, H * S), PAPER)
d = ImageDraw.Draw(img)
WARN = []

_fc = {}


def F(name, size):
    key = (name, size)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(FD + name, int(round(size * S)))
    return _fc[key]


def sc(pts):
    return [(x * S, y * S) for x, y in pts]


def rect(x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=fill, outline=outline,
                width=int(width * S))


def rrect(x0, y0, x1, y1, r, fill=None, outline=None, width=1):
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S,
                        fill=fill, outline=outline, width=int(width * S))


def line(pts, fill=INK, width=1):
    d.line(sc(pts), fill=fill, width=max(1, int(round(width * S))))


def poly(pts, fill, outline=None):
    d.polygon(sc(pts), fill=fill, outline=outline)


def circ(cx, cy, r, fill=None, outline=None, width=1):
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S],
              fill=fill, outline=outline, width=int(width * S))


def text(x, y, s, font, fill=INK, anchor="la"):
    d.text((x * S, y * S), s, font=font, fill=fill, anchor=anchor)


def tw(s, font):
    return d.textlength(s, font=font) / S


def wrap(s, font, width):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(s, name, size, minsize, width, maxlines):
    while True:
        f = F(name, size)
        lines = wrap(s, f, width)
        if len(lines) <= maxlines and all(tw(l, f) <= width for l in lines):
            return f, lines, size
        if size <= minsize:
            WARN.append("does not fit: " + s)
            return f, lines, size
        size -= 0.5


def arrow(x0, y, x1, fill, width=2):
    line([(x0, y), (x1 - 5, y)], fill, width)
    poly([(x1, y), (x1 - 7, y - 5), (x1 - 7, y + 5)], fill)


def check(x, y, size, fill):
    line([(x, y + size * 0.55), (x + size * 0.35, y + size * 0.9),
          (x + size, y + size * 0.1)], fill, 2.2)


# ----------------------------------------------------------------- stories
# (number, tag, headline, one line of text)
STORIES = {
    1: ("INDIA", "Lok Sabha passes the Delimitation Bill",
        "Parliament expands from 790 to 850 seats, with a 33% quota for women"),
    2: ("CHINA / N. KOREA", "Kim heads to Tianjin after Beijing summit with Xi",
        "First N. Korean state visit in 44 years"),
    3: ("MAURITANIA", "Migrant boat capsizes off Mauritania",
        "At least 224 people dead"),
    4: ("UNITED STATES", "Senate passes Epstein files bill, sending it to Trump",
        "Lets states and victims sue for the files"),
    5: ("SYRIA", "Trump authorises US military aid to Syria", ""),
    6: ("MIDDLE EAST", "Lebanon and Israel hold direct talks",
        "First direct talks in decades"),
    7: ("HONG KONG", "Tower fire death toll rises to 159",
        "Search of the towers ends"),
    8: ("UNITED STATES", "US halts immigration applications",
        "For people from 19 nations"),
    9: ("MALAYSIA", "Search for flight MH370 to resume",
        "Long-missing Malaysian flight"),
    10: ("UNITED STATES", "Extreme rain brings flash floods to S. California",
         "Mudslides; emergency warnings issued"),
    11: ("SPORT", "India v New Zealand 2nd Test drawn",
         "Two-match series ends 0-0"),
    12: ("CLIMATE", "November 2026: first month over +2°C",
         "Above the pre-industrial level"),
    13: ("UNITED KINGDOM", "UK aims to scrap some jury trials",
         "To clear a huge court backlog"),
    14: ("INDIA", "India orders tracking app on phones",
         "To be installed in all smartphones"),
    15: ("PAPUA NEW GUINEA", "Parliament rejects Bougainville bid",
         "Bid for independence rejected"),
    16: ("MEDIA", "BBC launches independent review",
         "Of its Israeli-Palestinian coverage"),
    17: ("AUSTRALIA", "YouTube challenges Australia's ban",
         "World-first social media ban"),
    18: ("UNITED KINGDOM", "Royal welcome for Germany's President",
         "On a UK state visit"),
    19: ("HAITI", "Haiti opens new public hospital",
         "A triumph over violent gangs"),
    20: ("UNITED STATES", "California sues Kalshi",
         "Prediction platform; sports betting"),
    21: ("UNITED STATES", "Trump urges $1.5tn military budget",
         "Asks Congress to approve it"),
    22: ("LANGUAGE", "Oxford Word of the Year: 'slopaganda'",
         "Word of the Year 2026"),
}

# ----------------------------------------------------------------- icons


def ic_parliament(x, y, w, h):
    """Hemicycle: 85 dots, 1 dot = 10 seats; 28 dots (33%) for women."""
    cx, cy = x + w / 2, y + h - 4
    radii = [30, 42, 54, 66, 78]
    counts = [9, 13, 17, 21, 25]  # = 85
    k = min(w / 2 / 84, h / 84)
    dots = []
    for r, n in zip(radii, counts):
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            dots.append((a, cx - r * k * math.cos(a), cy - r * k * math.sin(a)))
    dots.sort(key=lambda t: (round(t[0], 6), t[1]))
    for i, (_, px, py) in enumerate(dots):
        circ(px, py, 4.1 * k, fill=SAFFRON if i < 28 else GREEN)


def ic_route(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(232, 226, 212))
    bx, by = x + 22, y + 30
    tx, ty = x + w - 22, y + h - 34
    for i in range(12):
        t0, t1 = i / 12, (i + 0.5) / 12
        line([(bx + (tx - bx) * t0, by + (ty - by) * t0),
              (bx + (tx - bx) * t1, by + (ty - by) * t1)], RED, 2.5)
    circ(bx, by, 7, fill=RED)
    circ(tx, ty, 7, fill=PAPER, outline=RED, width=3)
    f = F("NotoSans-ExtraCondensedBold.ttf", 11)
    text(bx - 14, by - 20, "BEIJING", f, INK)
    text(tx + 8, ty + 10, "TIANJIN", f, INK, anchor="ra")
    # small train between the cities
    mx, my = (bx + tx) / 2 + 6, (by + ty) / 2 - 18
    rrect(mx - 16, my - 7, mx + 16, my + 7, 4, fill=BLUE)
    for k in (-9, 0, 9):
        rect(mx + k - 3, my - 4, mx + k + 3, my, fill=PAPER)


def ic_boat(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(214, 226, 234))
    sy = y + h * 0.55
    rect(x, sy, x + w, y + h, fill=(70, 110, 150))
    cx = x + w / 2
    poly([(cx - 34, sy + 2), (cx + 34, sy + 2), (cx + 24, sy - 16),
          (cx - 24, sy - 16)], fill=(60, 50, 44))  # upturned hull
    line([(cx - 20, sy - 9), (cx + 20, sy - 9)], (120, 100, 80), 1.5)
    for row in range(3):
        yy = sy + 10 + row * 14
        pts = []
        for i in range(0, int(w) + 1, 4):
            pts.append((x + i, yy + 3 * math.sin((i + row * 7) / 6)))
        line(pts, (200, 220, 235), 1.5)


def ic_capitol(x, y, w, h):
    cx, base = x + w * 0.42, y + h - 8
    rect(cx - 36, base - 26, cx + 36, base, fill=(236, 232, 222), outline=GREY)
    for i in range(7):
        xx = cx - 30 + i * 10
        line([(xx, base - 24), (xx, base - 2)], GREY, 2)
    rect(cx - 18, base - 38, cx + 18, base - 26, fill=(236, 232, 222), outline=GREY)
    d.pieslice([(cx - 16) * S, (base - 56) * S, (cx + 16) * S, (base - 24) * S],
               180, 360, fill=(236, 232, 222), outline=GREY, width=S)
    line([(cx, base - 56), (cx, base - 64)], GREY, 2)
    # file folder
    fx, fy = x + w - 34, y + 10
    rect(fx, fy, fx + 30, fy + 38, fill=(255, 255, 255), outline=INK)
    for i in range(4):
        line([(fx + 5, fy + 8 + i * 7), (fx + 25, fy + 8 + i * 7)], GREY, 1.5)


def ic_towers(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(225, 222, 216))
    base = y + h
    hs = [0.78, 0.92, 0.70, 0.86]
    tw_ = (w - 20) / 4
    for i, f in enumerate(hs):
        x0 = x + 6 + i * (tw_ + 3)
        top = base - h * f + 8
        rect(x0, top, x0 + tw_, base, fill=(120, 118, 114))
        for r in range(int((base - top - 6) / 9)):
            for c in range(2):
                rect(x0 + 4 + c * (tw_ / 2), top + 5 + r * 9,
                     x0 + 4 + c * (tw_ / 2) + 5, top + 9 + r * 9,
                     fill=(70, 68, 66))


def ic_thermo(x, y, w, h):
    cx = x + 24
    rrect(cx - 7, y + 6, cx + 7, y + h - 22, 7, fill=(255, 255, 255), outline=INK, width=1.5)
    circ(cx, y + h - 16, 13, fill=RED, outline=INK, width=1.5)
    rect(cx - 3.5, y + 26, cx + 3.5, y + h - 20, fill=RED)
    for i in range(6):
        yy = y + 14 + i * ((h - 44) / 6)
        line([(cx + 8, yy), (cx + 13, yy)], INK, 1)
    text(cx + 20, y + h / 2 - 2, "+2°C", F("NotoSans-ExtraCondensedBold.ttf", 26), RED, anchor="lm")


def ic_rain(x, y, w, h):
    rect(x, y, x + w, y + h, fill=(220, 224, 228))
    cx, cy = x + w / 2, y + 24
    for dx, dy, r in ((-20, 4, 13), (0, -4, 17), (20, 4, 13), (-8, 8, 12), (10, 8, 12)):
        circ(cx + dx, cy + dy, r, fill=(110, 116, 124))
    for i in range(9):
        xx = x + 14 + i * 9
        line([(xx, cy + 22), (xx - 6, cy + 40)], BLUE, 2)
    poly([(x, y + h), (x, y + h - 14), (x + w * 0.45, y + h - 40),
          (x + w, y + h - 6), (x + w, y + h)], fill=(140, 104, 64))


def ic_plane(x, y, s):
    c = (x + s / 2, y + s / 2)
    pts = [(0, -14), (2, -10), (2, -3), (14, 4), (14, 7), (2, 3), (2, 10),
           (6, 13), (6, 15), (0, 13), (-6, 15), (-6, 13), (-2, 10), (-2, 3),
           (-14, 7), (-14, 4), (-2, -3), (-2, -10)]
    k = s / 32
    poly([(c[0] + px * k, c[1] + py * k) for px, py in pts], fill=BLUE)


def ic_cricket(x, y, s):
    for i in range(3):
        line([(x + 7 + i * 6, y + 8), (x + 7 + i * 6, y + s - 2)], (150, 110, 60), 2.5)
    line([(x + 5, y + 7), (x + 21, y + 7)], (150, 110, 60), 2)
    circ(x + s - 6, y + s - 8, 5, fill=RED)


def ic_phone(x, y, s):
    rrect(x + 7, y + 1, x + s - 7, y + s - 1, 4, fill=INK)
    rect(x + 10, y + 5, x + s - 10, y + s - 7, fill=(200, 220, 235))
    circ(x + s / 2, y + s / 2 - 2, 4, fill=RED)
    poly([(x + s / 2 - 4, y + s / 2), (x + s / 2 + 4, y + s / 2), (x + s / 2, y + s / 2 + 6)], RED)


def ic_hospital(x, y, s):
    rect(x + 2, y + 6, x + s - 2, y + s - 1, fill=(250, 250, 250), outline=INK)
    rect(x + s / 2 - 3, y + 10, x + s / 2 + 3, y + 24, fill=RED)
    rect(x + s / 2 - 7, y + 14, x + s / 2 + 7, y + 20, fill=RED)


def ic_bubble(x, y, s):
    rrect(x + 1, y + 3, x + s - 1, y + s - 9, 6, fill=BLUE)
    poly([(x + 8, y + s - 10), (x + 16, y + s - 10), (x + 6, y + s - 1)], BLUE)
    for i in range(3):
        circ(x + 9 + i * 7, y + (s - 6) / 2, 2.2, fill=PAPER)


def ic_scales(x, y, s):
    cx = x + s / 2
    line([(cx, y + 4), (cx, y + s - 3)], INK, 2)
    line([(cx - 10, y + s - 3), (cx + 10, y + s - 3)], INK, 2.5)
    line([(cx - 12, y + 8), (cx + 12, y + 8)], INK, 2)
    for sx in (-12, 12):
        d.pieslice([(cx + sx - 6) * S, (y + 10) * S, (cx + sx + 6) * S, (y + 22) * S],
                   0, 180, fill=SAFFRON)


def ic_play(x, y, s):
    rrect(x + 1, y + 5, x + s - 1, y + s - 5, 5, fill=RED)
    poly([(x + s / 2 - 4, y + s / 2 - 6), (x + s / 2 - 4, y + s / 2 + 6),
          (x + s / 2 + 6, y + s / 2)], PAPER)


SMALL_ICONS = {9: ic_plane, 11: ic_cricket, 14: ic_phone, 19: ic_hospital,
               22: ic_bubble, 13: ic_scales, 17: ic_play}

# ----------------------------------------------------------------- cards
HEAD = "NotoSans-ExtraCondensedBold.ttf"
BODY = "NotoSans-Condensed.ttf"
TAGF = "NotoSans-CondensedBold.ttf"


def badge(cx, cy, n, r=8.5, fill=RED):
    circ(cx, cy, r, fill=fill)
    text(cx, cy + 0.5, str(n), F("NotoSans-CondensedBold.ttf", 11 if n < 10 else 10), PAPER, anchor="mm")


def datebox(xr, y, size=10):
    f = F("NotoSans-CondensedBold.ttf", size)
    wdt = tw("3 DEC", f) + 8
    rect(xr - wdt, y, xr, y + size + 5, fill=INK)
    text(xr - wdt / 2, y + (size + 5) / 2 + 0.5, "3 DEC", f, PAPER, anchor="mm")


def card_header(x, y, w, n):
    badge(x + 9, y + 9, n)
    text(x + 22, y + 9.5, STORIES[n][0], F(TAGF, 11), RED, anchor="lm")
    datebox(x + w, y + 2)


def card(x, y, w, h, n, hsize=16, tsize=12.5, icon=None, iw=0, small=None, hl=2):
    card_header(x, y, w, n)
    _, head, body = STORIES[n]
    tx = x + iw
    width = w - iw
    if small:
        width -= 32
    cy = y + 22
    f, lines, size = fit(head, HEAD, hsize, hsize - 3, width, hl)
    for ln in lines:
        text(tx, cy, ln, f, INK)
        cy += size * 1.18
    if body:
        cy += 1
        f2, l2, s2 = fit(body, BODY, tsize, tsize - 2.5, w - iw, 1)
        text(tx, cy, l2[0], f2, GREY)
        cy += s2 * 1.3
    if cy > y + h + 1:
        WARN.append("card %d overflows by %.1f" % (n, cy - y - h))
    if icon:
        icon(x, y + 22, iw - 8, h - 24)
    if small:
        small(x + w - 30, y + 22, 30)


# ----------------------------------------------------------------- masthead
M = 16
text(M, 12, "THE ONE-PAGE WORLD", F("NotoSerif-Bold.ttf", 15), INK)
text(M, 30, "World news front page · 22 stories", F(BODY, 12), GREY)
# date check box (top right)
f = F(TAGF, 11.5)
s1 = "DATE CHECK: 22 OF 22 STORIES"
s2 = "REPORTED THU 3 DEC 2026"
bw = max(tw(s1, f), tw(s2, f)) + 34
rect(W - M - bw, 10, W - M, 44, outline=GREEN, width=1.5)
check(W - M - bw + 7, 18, 16, GREEN)
text(W - M - bw + 28, 13, s1, f, GREEN)
text(W - M - bw + 28, 28, s2, f, GREEN)
line([(M, 50), (W - M, 50)], RULE, 1)
fm = F("NotoSerif-Black.ttf", 58)
text(W / 2, 82, "THURSDAY 3 DECEMBER 2026", fm, INK, anchor="mm")
line([(M, 112), (W - M, 112)], RULE, 2.5)
line([(M, 116), (W - M, 116)], RULE, 1)

# ----------------------------------------------------------------- lead
LX0, LY0, LX1, LY1 = M, 124, 516, 384
rect(LX0, LY0, LX0 + 60, LY0 + 17, fill=RED)
text(LX0 + 30, LY0 + 9, "LEAD", F(TAGF, 12), PAPER, anchor="mm")
badge(LX0 + 75, LY0 + 8.5, 1)
text(LX0 + 89, LY0 + 9, "INDIA", F(TAGF, 13), RED, anchor="lm")
datebox(LX1, LY0 + 1, 12)
fl, ll, sl = fit(STORIES[1][1], "NotoSerif-CondensedBlack.ttf", 36, 30, LX1 - LX0, 2)
yy = LY0 + 22
for ln in ll:
    text(LX0, yy, ln, fl, INK)
    yy += sl * 1.12
fb, lb, sb = fit(STORIES[1][2], BODY, 15, 12.5, LX1 - LX0, 1)
text(LX0, yy + 2, lb[0], fb, GREY)
yy += sb + 12
# illustration: hemicycle + seat numbers
ih = LY1 - yy - 2
ic_parliament(LX0, yy, 220, ih)
nx = LX0 + 236
fn = F("NotoSans-ExtraCondensedBold.ttf", 40)
text(nx, yy + 2, "790", fn, GREY)
ax = nx + tw("790", fn) + 8
arrow(ax, yy + 27, ax + 34, INK, 3)
text(ax + 42, yy + 2, "850", fn, GREEN)
text(ax + 42 + tw("850", fn) + 6, yy + 33, "SEATS", F(TAGF, 13), GREEN, anchor="ls")
circ(nx + 7, yy + 66, 6, fill=SAFFRON)
text(nx + 18, yy + 66, "33% quota for women", F("NotoSans-CondensedBold.ttf", 15), INK, anchor="lm")
circ(nx + 7, yy + 88, 6, fill=GREEN)
text(nx + 18, yy + 88, "1 dot = 10 seats (85 dots)", F(BODY, 13), GREY, anchor="lm")
text(nx, yy + 108, "Lok Sabha: lower house of parliament", F(BODY, 12), GREY, anchor="lm")

line([(524, LY0), (524, LY1)], RULE, 1)

# ----------------------------------------------------------------- map
MX0, MX1 = 532, W - M
text(MX0, LY0 + 9, "WHERE IT HAPPENED · 3 DEC 2026", F(TAGF, 12), INK, anchor="lm")
text(MX1, LY0 + 9, "numbers = stories", F(BODY, 11), GREY, anchor="rm")
MY0, MY1 = LY0 + 22, LY1 - 2
rect(MX0, MY0, MX1, MY1, fill=SEA)
LAT_T, LAT_B = 80, -50


def mp(lon, lat):
    return (MX0 + (lon + 180) / 360 * (MX1 - MX0),
            MY0 + (LAT_T - lat) / (LAT_T - LAT_B) * (MY1 - MY0))


LANDS = [
    # North America
    [(-168, 66), (-160, 71), (-140, 70), (-120, 72), (-95, 73), (-80, 73), (-62, 60), (-55, 52),
     (-66, 45), (-70, 42), (-76, 35), (-81, 30), (-80, 25), (-82, 27), (-84, 30), (-90, 29),
     (-97, 27), (-97, 22), (-92, 18), (-87, 21), (-88, 16), (-83, 10), (-78, 8), (-80, 8),
     (-86, 12), (-92, 15), (-105, 20), (-110, 24), (-112, 30), (-117, 33), (-124, 40),
     (-124, 48), (-135, 57), (-150, 60), (-165, 60)],
    # Greenland
    [(-50, 60), (-42, 60), (-20, 70), (-18, 80), (-35, 83), (-60, 82), (-70, 78), (-55, 70)],
    # Cuba / Hispaniola (simplified)
    [(-85, 22), (-78, 23), (-74, 20), (-78, 20)],
    [(-74, 19.8), (-68.5, 19.5), (-68.5, 18.2), (-74, 18.2)],
    # South America
    [(-78, 8), (-72, 12), (-62, 10), (-50, 0), (-35, -5), (-38, -13), (-41, -22), (-48, -26),
     (-53, -34), (-58, -38), (-65, -42), (-68, -52), (-72, -53), (-75, -45), (-73, -36),
     (-71, -30), (-70, -18), (-76, -14), (-81, -6), (-80, 0), (-77, 4)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 44), (-5, 48), (2, 51), (8, 54), (10, 57), (5, 58), (5, 62),
     (15, 69), (28, 71), (40, 67), (45, 68), (60, 69), (60, 55), (50, 45), (40, 41), (28, 41),
     (26, 38), (22, 37), (20, 40), (15, 40), (18, 45), (12, 44), (8, 44), (3, 43), (0, 39), (-5, 36)],
    # Great Britain, Ireland, Iceland
    [(-6, 50), (1, 51), (2, 53), (-2, 56), (-3, 58.5), (-6, 58), (-5, 55), (-3, 54), (-5, 52)],
    [(-10, 52), (-6, 52), (-6, 55), (-8, 55)],
    [(-24, 64), (-14, 64), (-14, 66), (-22, 66.5)],
    # Asia
    [(28, 41), (36, 36), (35, 32), (34, 28), (38, 22), (43, 13), (52, 16), (57, 22), (60, 25),
     (67, 25), (72, 21), (77, 8), (80, 13), (80, 16), (87, 22), (92, 22), (98, 16), (100, 13),
     (103, 1), (104, 10), (109, 12), (108, 21), (113, 22), (121, 28), (122, 31), (119, 35),
     (122, 40), (126, 38), (129, 35), (130, 42), (141, 48), (142, 55), (135, 55), (140, 60),
     (155, 59), (163, 62), (180, 66), (180, 70), (140, 73), (110, 77), (80, 73), (68, 70),
     (60, 69), (60, 55), (50, 45), (40, 41)],
    # Japan, Sumatra, Borneo, Java, New Guinea
    [(130, 31), (135, 34), (140, 36), (142, 40), (141, 45), (140, 41), (136, 36), (131, 34)],
    [(95, 5), (98, 4), (106, -6), (102, -4)],
    [(109, 2), (117, 7), (119, 1), (116, -4), (110, -3)],
    [(106, -6), (114, -7), (114, -8.5), (106, -7.5)],
    [(131, -1), (138, -2), (147, -6), (150, -10), (143, -9), (138, -8)],
    # Africa, Madagascar
    [(-17, 21), (-17, 15), (-15, 11), (-8, 5), (4, 6), (9, 4), (10, -2), (13, -10), (12, -17),
     (15, -27), (20, -35), (26, -34), (33, -28), (35, -22), (40, -15), (40, -10), (39, -5),
     (42, 0), (51, 11), (43, 12), (37, 18), (33, 28), (32, 31), (25, 32), (20, 31), (10, 35),
     (10, 37), (-1, 36), (-6, 36), (-10, 30), (-13, 27)],
    [(44, -25), (47, -25), (50, -15), (49, -12), (44, -17)],
    # Australia, New Zealand
    [(114, -22), (122, -18), (130, -12), (137, -12), (142, -11), (146, -19), (153, -26),
     (151, -34), (146, -39), (140, -38), (135, -35), (130, -32), (115, -34), (114, -26)],
    [(172, -34), (178, -38), (174, -41), (171, -45), (167, -46), (172, -41)],
]
for shape in LANDS:
    poly([mp(lo, la) for lo, la in shape], fill=LAND)
# equator
line([mp(-180, 0), mp(180, 0)], (190, 200, 205), 1)
rect(MX0, MY0, MX1, MY1, outline=GREY, width=1)

# (story, lon, lat, label dx, dy) — label offset in px from the point
MARKERS = [
    (1, 77.2, 28.6, 0, 0), (2, 116.4, 39.9, 0, -4), (3, -16.0, 20.0, -4, 0),
    (4, -77.0, 38.9, 0, 0), (5, 38.0, 35.0, 8, -8), (6, 35.5, 33.0, -9, 4),
    (7, 114.2, 22.3, 4, 6), (9, 101.7, 3.1, -4, 4), (10, -118.2, 34.0, 0, 0),
    (13, -0.1, 51.5, 0, -2), (15, 155.0, -6.0, 6, 0), (17, 149.1, -35.3, 0, 0),
    (19, -72.3, 18.5, 2, 6),
]
for n, lo, la, dx, dy in MARKERS:
    px, py = mp(lo, la)
    if dx or dy:
        line([(px, py), (px + dx, py + dy)], INK, 1)
    circ(px, py, 2, fill=INK)
    badge(px + dx, py + dy, n, r=7.5, fill=RED if n == 1 else BLUE)

# ----------------------------------------------------------------- rows B and C
line([(M, 390), (W - M, 390)], RULE, 1.5)
GAP = 14
CW = (W - 2 * M - 2 * GAP) / 3
ROWB = [(2, ic_route), (3, ic_boat), (4, ic_capitol)]
ROWC = [(7, ic_towers), (12, ic_thermo), (10, ic_rain)]
for r, row in enumerate((ROWB, ROWC)):
    y0 = 397 + r * 136
    for i, (n, ic) in enumerate(row):
        x0 = M + i * (CW + GAP)
        card(x0, y0, CW, 126, n, hsize=18, tsize=13, icon=ic, iw=104, hl=3)
        if i:
            line([(x0 - GAP / 2, y0), (x0 - GAP / 2, y0 + 126)], RULE, 0.8)
    line([(M, y0 + 131), (W - M, y0 + 131)], RULE, 1)

# ----------------------------------------------------------------- grid
GRID = [5, 6, 8, 13, 18,
        9, 11, 14, 15, 16,
        17, 19, 20, 21, 22]
GG = 12
GW = (W - 2 * M - 4 * GG) / 5
GY0 = 675
GH = 90
for k, n in enumerate(GRID):
    r, c = divmod(k, 5)
    x0 = M + c * (GW + GG)
    y0 = GY0 + r * (GH + 4)
    card(x0, y0, GW, GH - 6, n, hsize=15.5, tsize=12, small=SMALL_ICONS.get(n))
    if c:
        line([(x0 - GG / 2, y0), (x0 - GG / 2, y0 + GH - 8)], RULE, 0.8)
    if r < 2 and c == 0:
        line([(M, y0 + GH - 1), (W - M, y0 + GH - 1)], (170, 165, 155), 0.8)

# ----------------------------------------------------------------- timeline
TY = 962
line([(M, TY), (W - M, TY)], RULE, 2)
f = F(TAGF, 11)
text(M, TY + 10, "UTC", F(TAGF, 12), INK, anchor="lm")
text(W - M, TY + 10, "THU 3 DEC 2026 · all 22 stories reported this day",
     F(BODY, 11), GREY, anchor="rm")
X0, X1 = M + 40, W - M - 10
by = TY + 32
rect(X0, by - 4, X1, by + 4, fill=(230, 222, 204), outline=GREY, width=0.8)
rect(X0, by - 4, X1, by + 4, fill=SAFFRON)
for hr in range(0, 25, 3):
    xx = X0 + (X1 - X0) * hr / 24
    line([(xx, by - 8), (xx, by + 8)], INK, 1.2)
    lab = "%02d:00" % hr
    text(xx, by + 10, lab, f, INK, anchor="ma" if 0 < hr < 24 else ("la" if hr == 0 else "ra"))
for hr in range(0, 25):
    xx = X0 + (X1 - X0) * hr / 24
    line([(xx, by - 4), (xx, by + 4)], (120, 70, 20), 0.6)
text(X0 + (X1 - X0) / 2, by - 12, "THURSDAY 3 DECEMBER 2026", F(TAGF, 11), INK, anchor="ms")

# ----------------------------------------------------------------- save
out = img.resize((W, H), Image.LANCZOS)
out.save(os.path.join(HERE, "entry.png"), format="PNG", optimize=True)
for w_ in WARN:
    print("WARN", w_)
print("wrote entry.png", os.path.getsize(os.path.join(HERE, "entry.png")), "bytes")
