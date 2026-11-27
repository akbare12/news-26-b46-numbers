#!/usr/bin/env python3
"""news-26 b46, layout V44 (NEW): masthead + DATE CHECK -> ALSO 3 columns
full-width FIRST (37 items) -> cards 2x5 full-width middle -> 3 HORIZONTAL
hero cards side by side at the bottom -> short full-width map strip (12 pins)
+ thin timeline -> footer. 50 stories, numbers-only. 1024x1024."""
import math
import re
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (250, 247, 238)
INK = (20, 20, 25)
RED = (178, 34, 34)
NAVY = (28, 58, 104)
GREEN = (18, 105, 72)
BLUE = (30, 90, 160)
GREY = (90, 88, 84)
LIGHT = (232, 228, 216)
SEA = (214, 228, 238)
LAND = (168, 188, 160)
FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FSE = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
ALL_TEXT = []


def F(p, s):
    return ImageFont.truetype(p, s)


def tw(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, text, font, maxw, maxlines):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(d, t, font) <= maxw + 0.5:
            cur = t
        else:
            assert cur, "single word too wide: %r" % w
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    assert len(lines) <= maxlines, "wrap %d lines > %d: %r" % (len(lines), maxlines, text)
    for ln in lines:
        assert tw(d, ln, font) <= maxw + 0.5, "line too wide: %r" % ln
    return lines


def draw_lines(d, lines, x, y, font, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


HEROES = [
    {"tag": "1", "city": "NEW YORK", "color": RED, "taglit": "[C]",
     "head": "MACY'S 100TH PARADE POSTPONED",
     "deck": "Thanksgiving Day parade in New York halted by a major East Coast storm; "
             "Philadelphia's oldest parade also cancelled.",
     "why": "WHY IT MATTERS: The first weather postponement in a century of parades shows "
            "extreme weather now disrupting America's biggest holiday tradition.",
     "stat": "FIRST EVER \u2022 GUSTS 60 MPH \u2022 SAT 08:30 ET"},
    {"tag": "2", "city": "HORMUZ", "color": NAVY, "taglit": "[CL]",
     "head": "MINES HIT TANKERS OFF HORMUZ",
     "deck": "IRGC claims two tankers exploded and burned after hitting sea mines near "
             "Khasab; one is a supertanker with over two million barrels of crude.",
     "why": "WHY IT MATTERS: A mine strike in the world's busiest oil chokepoint threatens "
            "global energy flows and widens the Iran war to the seas.",
     "stat": "2 TANKERS \u2022 2M BARRELS \u2022 BRENT $93.8"},
    {"tag": "3", "city": "GLOBAL", "color": GREEN, "taglit": "[C]",
     "head": "TARIFFS: MARKETS REBOUND",
     "deck": "European and Asian markets rally as the new US tariff salvo looks milder than "
             "feared; duties would not stack on July levies.",
     "why": "WHY IT MATTERS: The rebound signals investors expect a limited macro hit from "
            "duties on 14 partners, easing fears of a new trade shock.",
     "stat": "STOXX +1.6% \u2022 MSCI +0.4% \u2022 FUTURES +0.5%"},
]

CARDS = [
    {"city": "GAZA", "tag": "[C]", "color": RED,
     "head": "Israel kills senior Hamas education official",
     "deck": "Khaled Abu Nada and his wife die in a Deir al-Balah strike; 9 killed overnight.",
     "stat": "3RD NIGHT OF STRIKES \u2022 CEASEFIRE 1 YEAR ON"},
    {"city": "KYIV", "tag": "[C]", "color": NAVY,
     "head": "Russian ballistic missiles hit Kyiv mall",
     "deck": "Seven wounded as Iskander and Zircon missiles strike; 113 drones rain down overnight.",
     "stat": "7 WOUNDED \u2022 113 DRONES \u2022 DESNIANSKYI MALL"},
    {"city": "BOGOR", "tag": "[C]", "color": (120, 70, 20),
     "head": "Flooded illegal gold mine kills 13 in Bogor",
     "deck": "Thirteen dead and 13 missing, about 100 metres underground after heavy rain.",
     "stat": "13 DEAD \u2022 13 MISSING \u2022 ~100M UNDERGROUND"},
    {"city": "JERUSALEM", "tag": "[C]", "color": (90, 60, 120),
     "head": "Judge urges dropping Netanyahu bribery case",
     "deck": "Court recommends prosecutors drop Case 4000, the only bribery charge against the PM.",
     "stat": "CASE 4000 \u2022 ONLY BRIBERY CHARGE"},
    {"city": "PYONGYANG", "tag": "[C]", "color": (140, 30, 60),
     "head": "Kim tours nuclear plant, urges tactical nukes",
     "deck": "Kim Jong Un visits a nuclear-materials plant and calls for wider tactical nuclear use.",
     "stat": "KCNA \u2022 NUCLEAR-MATERIALS PLANT"},
    {"city": "WASHINGTON", "tag": "[C]", "color": (20, 80, 110),
     "head": "FCC clears 1M SpaceX orbital data satellites",
     "deck": "First US approval for space-based data centres; satellites will carry AI chips in orbit.",
     "stat": "1M SATELLITES \u2022 STARMIND \u2022 APPROVED 25 NOV"},
    {"city": "LONDON", "tag": "[C]", "color": (40, 90, 40),
     "head": "UK net migration falls to 77,000",
     "deck": "Lowest since 1997 outside the pandemic, in the year to June 2026, ONS data shows.",
     "stat": "77,000 \u2022 LOWEST SINCE 1997"},
    {"city": "MOSCOW", "tag": "[C]", "color": (110, 40, 40),
     "head": "Russia approves record post-Soviet war budget",
     "deck": "Military spending hits a post-Soviet record as the war economy deepens.",
     "stat": "RECORD POST-SOVIET MILITARY BUDGET"},
    {"city": "BANGKOK", "tag": "[C]", "color": (150, 90, 10),
     "head": "Blast at Bangkok oil depot injures 7",
     "deck": "Blast at a Bangkok oil depot hurts seven; evacuations ordered, fire out in 30 minutes.",
     "stat": "7 HURT \u2022 FIRE OUT IN 30 MIN"},
    {"city": "COLOGNE", "tag": "[C]", "color": (60, 60, 100),
     "head": "Two held over plot to attack synagogue",
     "deck": "Iraqi suspects arrested in Cologne and Heidelberg over a planned March synagogue attack.",
     "stat": "2 SUSPECTS \u2022 COLOGNE + HEIDELBERG"},
]

# 37 ALSO items: (text, tag). 3 columns x 13/12/12, 12px font, text width ~306px.
ALSO = [
    ("Eisenkot seals coalition deal", "[C]"),
    ("Merz warns on Russia aims", "[C]"),
    ("UK on drone alert at airbases", "[C]"),
    ("Norse Atlantic halts flights", "[C]"),
    ("Poundland fails; 11,000 jobs", "[C]"),
    ("Malaysia sues Google $146m", "[C]"),
    ("Kenya halts Ebola facility", "[C]"),
    ("Belarus offers Zelensky flight", "[C]"),
    ("Kushner: Putin \"grandmaster of politics\"", "[C]"),
    ("Estonia decides to close border", "[C]"),
    ("Copernicus: warming over 2C", "[C]"),
    ("Bitcoin funds at record $4.94bn", "[C]"),
    ("Hernandez de Cos to lead ECB", "[C]"),
    ("Musk gives kids 2 SpaceX shares", "[C]"),
    ("Ras Tanura: Houthis claim, 25 Nov", "[CL]"),
    ("Iran war day 272", "[C]"),
    ("Brent Wed $94.61, up 3.5%", "[C]"),
    ("Gold $3,572/oz, down 0.2%", "[C]"),
    ("Dollar flat at 103.71", "[C]"),
    ("Nvidia falls 3.91% to $149.30", "[C]"),
    ("UKMTO: Dubai blast; crew safe", "[C]"),
    ("Saudi downs 2 Riyadh missiles", "[CL]"),
    ("OPEC+ meets Sun on output", "[C]"),
    ("WTI up 0.2% to $83.32", "[C]"),
    ("S&P -0.25%, Nasdaq -0.62%", "[C]"),
    ("US markets shut, Thanksgiving", "[C]"),
    ("Turk warns on Palestinian risk", "[C]"),
    ("Savasleyka hit; 5 jets damaged", "[C]"),
    ("18 hurt in Kryvyi Rih strikes", "[C]"),
    ("Subkhankulovo station burns", "[C]"),
    ("Parade balloons deflated", "[C]"),
    ("NBC: 2025 parade Thu, live Sat", "[C]"),
    ("Mamdani misses parade: surgery", "[C]"),
    ("Indonesia faces 18% tariff rate", "[C]"),
    ("Cartagena: 76 hostages freed", "[CL]"),
    ("Australia-Solomons pact", "[CL]"),
    ("Cairo tanker fire kills 31, 25 Nov", "[CL]"),
]

# Map pins: (label, lon, lat, nudge_dx, nudge_dy, label_x_off, label_y_off).
# Label offsets are relative to the map interior top (map_top + 18).
# Dots are staggered in x AND y; labels sit in free lanes with real leader lines.
PINS = [
    ("NEW YORK", -74.0, 40.7, -22, -16, 180, 8),
    ("WASHINGTON", -77.0, 38.9, 20, 18, 300, 62),
    ("LONDON", -0.1, 51.5, -18, -14, 380, 2),
    ("BRUSSELS", 4.3, 50.9, 20, 14, 500, 56),
    ("KYIV", 30.5, 50.4, 6, -16, 600, 30),
    ("JERUSALEM", 35.2, 31.8, 24, 4, 640, 88),
    ("HORMUZ", 56.2, 26.2, 18, -10, 700, 48),
    ("RIYADH", 46.7, 24.7, -28, 26, 470, 96),
    ("BANGKOK", 100.5, 13.8, 0, -8, 770, 100),
    ("BOGOR", 106.8, -6.6, 0, 6, 690, 124),
    ("PYONGYANG", 125.8, 39.0, 8, -12, 860, 30),
    ("NAIROBI", 36.8, -1.3, 14, 8, 620, 118),
]


# ---------------- ART (each drawn on its own layer, clamped to its box) ----------------
def art_balloon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 222, 120))
    for i in range(6):
        bx = x + w * (0.03 + i * 0.17)
        d.rectangle([bx, y + h - 26, bx + w * 0.10, y + h], fill=(70, 70, 78))
    d.ellipse([x + w * 0.16, y + 6, x + w * 0.84, y + h * 0.66], fill=RED,
              outline=(120, 20, 16), width=2)
    d.ellipse([x + w * 0.38, y + 12, x + w * 0.62, y + h * 0.58], fill=PAPER)
    d.rectangle([x + w * 0.42, y + h * 0.70, x + w * 0.58, y + h * 0.86], fill=(90, 60, 30))
    d.ellipse([x + w - 52, y + 8, x + w - 8, y + 52], fill=RED, outline=(255, 255, 255), width=2)
    d.text((x + w - 40, y + 22), "100", font=F(FDB, 16), fill=(255, 255, 255))


def art_tanker(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 60, 80))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(20, 90, 130))
    d.polygon([(x + w * 0.55, y + h * 0.30), (x + w * 0.65, y + h * 0.10),
               (x + w * 0.75, y + h * 0.30)], fill=(250, 180, 40))
    d.polygon([(x + w * 0.62, y + h * 0.34), (x + w * 0.70, y + h * 0.18),
               (x + w * 0.78, y + h * 0.34)], fill=(250, 120, 30))
    d.rectangle([x + w * 0.10, y + h * 0.52, x + w * 0.90, y + h * 0.72], fill=(40, 40, 46))
    d.rectangle([x + w * 0.68, y + h * 0.34, x + w * 0.80, y + h * 0.52], fill=(60, 60, 66))
    d.ellipse([x + w * 0.10, y + h * 0.78, x + w * 0.24, y + h * 0.92], fill=(40, 40, 46))
    for k in range(8):
        ang = k * 0.785
        cx, cy = x + w * 0.17, y + h * 0.85
        d.line([(cx - 9 * math.cos(ang), cy - 9 * math.sin(ang)),
                (cx + 9 * math.cos(ang), cy + 9 * math.sin(ang))], fill=(250, 200, 60), width=2)


def art_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 240, 228))
    for i in range(1, 4):
        gy = y + h * i / 4
        d.line([(x + 8, gy), (x + w - 8, gy)], fill=(200, 205, 195), width=1)
    vals = [0.62, 0.55, 0.58, 0.42, 0.45, 0.30, 0.22, 0.12]
    pts = []
    for i, v in enumerate(vals):
        px = x + 14 + i * (w - 28) / (len(vals) - 1)
        py = y + 10 + v * (h - 24)
        pts.append((px, py))
        d.rectangle([px - 5, y + h - 14 - (1 - v) * (h - 30), px + 5, y + h - 12],
                    fill=(120, 170, 130))
    d.line(pts, fill=GREEN, width=3)
    d.polygon([(pts[-1][0] - 12, pts[-1][1] + 2), (pts[-1][0] + 2, pts[-1][1] - 12),
               (pts[-1][0] + 2, pts[-1][1] + 10)], fill=GREEN)


ARTS = [art_balloon, art_tanker, art_chart]

def main():
    global ALL_TEXT
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    f_title = F(FSE, 34)
    f_sub = F(FDB, 13)
    f_dc = F(FDB, 13)
    f_dc2 = F(FD, 12)
    f_tl = F(FDB, 11)
    f_also = F(FD, 12)
    f_num = F(FDB, 8)
    f_tag = F(FDB, 11)
    f_hcity = F(FDB, 11)
    f_hhead = F(FDB, 14)
    f_hdeck = F(FD, 11)
    f_hwhy = F(FD, 10)
    f_hstat = F(FDB, 11)
    f_ccity = F(FDB, 11)
    f_chead = F(FDB, 12)
    f_cdeck = F(FD, 10)
    f_cstat = F(FDB, 10)
    f_map = F(FDB, 9)
    f_maph = F(FDB, 12)
    f_foot = F(FD, 10)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 56], fill=INK)
    t = "THE WORLD IN ONE PAGE"
    ALL_TEXT.append(t)
    d.text((12, 8), t, font=f_title, fill=(250, 247, 238))
    assert tw(d, t, f_title) <= 700
    r1 = "THURSDAY 26 NOVEMBER 2026"
    r2 = "50 STORIES  |  $100  |  TOP 50"
    ALL_TEXT += [r1, r2]
    d.text((W - 12 - tw(d, r1, f_sub), 8), r1, font=f_sub, fill=(250, 222, 120))
    d.text((W - 12 - tw(d, r2, f_sub), 30), r2, font=f_sub, fill=(250, 247, 238))
    d.rectangle([0, 56, W, 58], fill=RED)

    # ---- DATE CHECK (2 lines) ----
    dc1 = "DATE CHECK: THURSDAY 26 NOVEMBER 2026 \u2014 EVERY STORY IS DATED 26 NOV UNLESS TAGGED [CL]."
    dc2 = "[C] CONFIRMED 26 NOV  |  [R] REPORTED 26 NOV  |  [CL] CLAIM OR 25 NOV EVENT \u2014 NOT CONFIRMED AS 26 NOV."
    ALL_TEXT += [dc1, dc2]
    assert tw(d, dc1, f_dc) <= W - 24, "dc1 too wide"
    assert tw(d, dc2, f_dc2) <= W - 24, "dc2 too wide"
    d.text((12, 62), dc1, font=f_dc, fill=INK)
    d.text((12, 79), dc2, font=f_dc2, fill=INK)
    d.line([(12, 94), (W - 12, 94)], fill=INK, width=2)

    # ---- ALSO FIRST: 37 items, 3 columns full-width (V44) ----
    sec = "ALSO TODAY \u2014 37 MORE STORIES"
    ALL_TEXT.append(sec)
    d.text((12, 98), sec, font=F(FDB, 13), fill=RED)
    assert tw(d, sec, F(FDB, 13)) <= 600
    assert len(ALSO) == 37
    cols_x = [12, 348, 684]
    col_w = 328
    also_bottom = 118
    idx = 0
    for ci in range(3):
        n_items = 13 if ci == 0 else 12
        y = 118
        for _ in range(n_items):
            text, tag = ALSO[idx]
            idx += 1
            full = text + " " + tag
            ALL_TEXT.append(full)
            cx, cy = cols_x[ci] + 8, y + 6
            d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=BLUE)
            num = str(idx)
            d.text((cx - tw(d, num, f_num) / 2, cy - 5), num, font=f_num, fill=(255, 255, 255))
            lines = wrap(d, full, f_also, col_w - 22, 2)
            y = draw_lines(d, lines, cols_x[ci] + 22, y, f_also, INK, 13)
            y += 2
        also_bottom = max(also_bottom, y)
    assert idx == 37

    # ---- Cards 2x5 full-width (middle) ----
    cx0, cy0 = 12, also_bottom + 6
    cw, chh, cg = 496, 48, 2
    for i, cv in enumerate(CARDS):
        r, c = divmod(i, 2)
        x0 = cx0 + c * (cw + cg)
        y0 = cy0 + r * (chh + cg)
        y1 = y0 + chh
        ALL_TEXT.append("%s %s %s" % (cv["city"], cv["tag"], cv["head"]))
        d.rectangle([x0, y0, x0 + cw, y1], outline=INK, width=1)
        d.rectangle([x0, y0, x0 + cw, y0 + 12], fill=cv["color"])
        d.text((x0 + 5, y0 + 1), cv["city"], font=f_ccity, fill=(255, 255, 255))
        d.text((x0 + cw - 5 - tw(d, cv["tag"], f_tag), y0 + 1), cv["tag"],
               font=f_tag, fill=(255, 255, 255))
        y = draw_lines(d, wrap(d, cv["head"], f_chead, cw - 10, 1), x0 + 5, y0 + 13, f_chead, INK, 13)
        y = draw_lines(d, wrap(d, cv["deck"], f_cdeck, cw - 10, 1), x0 + 5, y0 + 25, f_cdeck, INK, 10)
        deck_bottom = y
        stat_y = y1 - 10
        assert stat_y - deck_bottom >= 3, "card %d deck/stat gap %d" % (i, stat_y - deck_bottom)
        d.rectangle([x0, stat_y, x0 + cw, y1], fill=LIGHT)
        st = cv["stat"]
        assert tw(d, st, f_cstat) <= cw - 10, "card %d stat too wide: %r" % (i, st)
        d.text((x0 + 5, stat_y + 1), st, font=f_cstat, fill=cv["color"])
        ALL_TEXT += [cv["deck"], cv["stat"]]
    cards_bottom = cy0 + 5 * chh + 4 * cg

    # ---- Heroes: 3 HORIZONTAL cards side by side at the bottom (V44) ----
    hy0 = cards_bottom + 6
    hh = 196
    hy1 = hy0 + hh
    hw = 328
    for i, hv in enumerate(HEROES):
        hx = 12 + i * (hw + 8)
        ALL_TEXT.append("HERO %s - %s %s" % (hv["tag"], hv["city"], hv["taglit"]))
        d.rectangle([hx, hy0, hx + hw, hy1], outline=INK, width=2)
        d.rectangle([hx, hy0, hx + hw, hy0 + 16], fill=hv["color"])
        d.text((hx + 6, hy0 + 3), "HERO %s  -  %s" % (hv["tag"], hv["city"]),
               font=f_hcity, fill=(255, 255, 255))
        d.text((hx + hw - 6 - tw(d, hv["taglit"], f_tag), hy0 + 3), hv["taglit"],
               font=f_tag, fill=(255, 255, 255))
        art_y0, art_h = hy0 + 16, 58
        layer = Image.new("RGB", (hw - 2, art_h), PAPER)
        ld = ImageDraw.Draw(layer)
        ARTS[i](ld, 0, 0, hw - 2, art_h)
        img.paste(layer, (hx + 1, art_y0))
        d.rectangle([hx + 1, art_y0, hx + hw - 1, art_y0 + art_h], outline=INK, width=1)
        tx = hx + 8
        y = draw_lines(d, wrap(d, hv["head"], f_hhead, hw - 16, 2), tx, hy0 + 78, f_hhead, INK, 16)
        y = draw_lines(d, wrap(d, hv["deck"], f_hdeck, hw - 16, 3), tx, y + 2, f_hdeck, INK, 12)
        y = draw_lines(d, wrap(d, hv["why"], f_hwhy, hw - 16, 3), tx, y + 2, f_hwhy, GREY, 11)
        why_bottom = y
        stat_y = hy1 - 16
        assert stat_y - why_bottom >= 6, "hero %d why/stat gap %d" % (i + 1, stat_y - why_bottom)
        d.rectangle([hx, stat_y, hx + hw, hy1], fill=hv["color"])
        st = hv["stat"]
        assert tw(d, st, f_hstat) <= hw - 12, "hero %d stat too wide: %r" % (i + 1, st)
        d.text((hx + 6, stat_y + 3), st, font=f_hstat, fill=(255, 255, 255))
        ALL_TEXT += [hv["head"], hv["deck"], hv["why"], hv["stat"]]

    # ---- Map strip: full-width, short (V44) ----
    map_y0 = hy1 + 6
    map_h = 160
    map_y1 = map_y0 + map_h
    map_x0, map_x1 = 12, 1012
    d.rectangle([map_x0, map_y0, map_x1, map_y1], fill=SEA, outline=INK, width=1)
    inner_top = map_y0 + 18
    inner_h = map_h - 18
    SX = (map_x1 - map_x0) / 360.0
    SY = 1.55

    def proj(lon, lat):
        return map_x0 + (lon + 170) * SX, inner_top + (72 - lat) * SY

    # Land polygons drawn on their own layer FIRST, clamped to the strip box.
    mlayer = Image.new("RGB", (map_x1 - map_x0, inner_h), SEA)
    md = ImageDraw.Draw(mlayer)

    def mproj(lon, lat):
        return (lon + 170) * SX, (72 - lat) * SY

    def poly(coords):
        md.polygon([mproj(lo, la) for lo, la in coords], fill=LAND)

    poly([(-168, 66), (-140, 70), (-120, 71), (-95, 68), (-80, 62), (-75, 45), (-80, 32),
          (-95, 29), (-105, 22), (-115, 30), (-125, 40), (-130, 55), (-160, 58)])
    poly([(-80, 10), (-60, 5), (-50, -5), (-60, -20), (-70, -35), (-75, -50), (-70, -20),
          (-75, 0), (-85, 8)])
    poly([(-10, 36), (-5, 43), (0, 50), (5, 58), (15, 60), (25, 60), (30, 55), (28, 45),
          (20, 40), (12, 38), (3, 38), (-9, 38)])
    poly([(20, 35), (35, 36), (45, 30), (55, 25), (60, 25), (70, 20), (80, 8), (90, 20),
          (100, 10), (105, 20), (110, 35), (120, 40), (130, 45), (140, 40), (135, 35),
          (125, 40), (110, 50), (90, 60), (60, 65), (40, 65), (30, 60), (20, 50)])
    poly([(-18, 35), (-10, 30), (-5, 15), (10, 5), (20, -5), (30, -10), (35, -25), (30, -35),
          (20, -35), (12, -18), (10, 0), (0, 5), (-15, 15)])
    poly([(113, -22), (130, -12), (142, -11), (150, -25), (145, -38), (130, -32), (115, -33)])
    img.paste(mlayer, (map_x0, inner_top))
    # Map header in its own solid band, drawn AFTER the land polygons (b41).
    d.rectangle([map_x0, map_y0, map_x1, map_y0 + 18], fill=INK)
    mtitle = "WHERE IT HAPPENED \u2022 12 PINS"
    mleg = "RED DOT = STORY SITE"
    assert tw(d, mtitle, f_maph) + tw(d, mleg, f_map) + 48 <= (map_x1 - map_x0), "map header too wide"
    d.text((map_x0 + 12, map_y0 + 3), mtitle, font=f_maph, fill=(255, 255, 255))
    d.text((map_x1 - 12 - tw(d, mleg, f_map), map_y0 + 4), mleg, font=f_map, fill=(250, 222, 120))
    ALL_TEXT += [mtitle, mleg]
    dots = []
    label_boxes = []
    for name, lon, lat, ndx, ndy, lox, loy in PINS:
        px, py = proj(lon, lat)
        px += ndx
        py += ndy
        dots.append((px, py, name))
        lw = tw(d, name, f_map) + 6
        lx, ly = map_x0 + lox, inner_top + loy
        label_boxes.append((lx, ly, lx + lw, ly + 12, name))
        ALL_TEXT.append(name)
    for (px, py, name), (lx, ly, lx2, ly2, _) in zip(dots, label_boxes):
        ex = min(max(px, lx), lx2)
        ey = ly2 if ly < py else ly
        d.line([(px, py), (ex, ey)], fill=INK, width=1)
    for (lx, ly, lx2, ly2, name) in label_boxes:
        d.rectangle([lx, ly, lx2, ly2], fill=(255, 255, 255), outline=INK, width=1)
        d.text((lx + 3, ly + 1), name, font=f_map, fill=INK)
    for (px, py, name) in dots:
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED, outline=(255, 255, 255), width=1)
    for i, (px, py, n1) in enumerate(dots):
        for j, (qx, qy, n2) in enumerate(dots):
            if j > i:
                assert ((px - qx) ** 2 + (py - qy) ** 2) ** 0.5 >= 18, "dots too close %s/%s" % (n1, n2)
        for (lx, ly, lx2, ly2, nm) in label_boxes:
            assert not (lx <= px <= lx2 and ly <= py <= ly2), "dot %s inside label %s" % (n1, nm)
            dx = max(lx - px, 0, px - lx2)
            dy = max(ly - py, 0, py - ly2)
            dist = (dx * dx + dy * dy) ** 0.5
            assert dist >= 9, "dot %s too close to label %s: %.1f" % (n1, nm, dist)
    for i, (ax, ay, ax2, ay2, n1) in enumerate(label_boxes):
        assert map_x0 + 1 <= ax and ax2 <= map_x1 - 1 and inner_top <= ay and ay2 <= map_y1 - 1, \
            "label %s out of map" % n1
        for (bx, by, bx2, by2, n2) in label_boxes[i + 1:]:
            assert ax2 <= bx or bx2 <= ax or ay2 <= by or by2 <= ay, "labels overlap %s/%s" % (n1, n2)
    assert len(dots) == 12 and len(label_boxes) == 12

    # ---- Timeline strip (thin, below map) ----
    tl_y0 = map_y1 + 4
    d.rectangle([12, tl_y0, W - 12, tl_y0 + 22], fill=LIGHT, outline=INK, width=1)
    tl = ("TIMELINE: 10:00 ET NYC WIND WARNING \u2022 12:40 IRGC MINE CLAIM \u2022 15:30 EUROPE RALLY "
          "\u2022 23:50 EU PICKS DE COS AS ECB CHIEF")
    ALL_TEXT.append(tl)
    assert tw(d, tl, f_tl) <= W - 36, "timeline too wide"
    d.text((20, tl_y0 + 5), tl, font=f_tl, fill=INK)

    # ---- Footer ----
    fy = tl_y0 + 26
    d.line([(12, fy), (W - 12, fy)], fill=INK, width=1)
    foot = ("SOURCES: REUTERS \u2022 AP \u2022 BBC \u2022 CNN \u2022 UKMTO \u2022 ONS \u2022 KCNA \u2022 FCC "
            "\u2022 EUROPEAN COUNCIL  |  50 STORIES: 3 HERO + 10 CARDS + 37 ALSO  |  NEWS-IMAGE-20261126")
    ALL_TEXT.append(foot)
    assert tw(d, foot, f_foot) <= W - 24, "footer too wide"
    d.text((12, fy + 4), foot, font=f_foot, fill=GREY)
    assert fy + 18 <= H, "footer overflow: %d" % (fy + 18)
    assert also_bottom <= cy0 - 6 + 4, "ALSO bottom mismatch"

    # ---- Duplicate + global-count asserts (whole render incl. timeline/footer) ----
    STOP = set("the and with from after over into under that this then than when where which while about being been have has had will would could should their there here what".split())

    def distinctive(s):
        out = set()
        for w in re.findall(r"[A-Za-z]+", s.lower()):
            if len(w) >= 4 and w not in STOP:
                out.add(w)
        return out

    blobs = []
    for hv in HEROES:
        blobs.append(("hero " + hv["tag"], hv["head"] + " " + hv["deck"] + " " + hv["why"] + " " + hv["stat"]))
    for i, cv in enumerate(CARDS):
        blobs.append(("card %d %s" % (i, cv["city"]), cv["head"] + " " + cv["deck"] + " " + cv["stat"]))
    for i, (text, tag) in enumerate(ALSO):
        blobs.append(("also %d" % (i + 1), text))
    for i, (n1, b1) in enumerate(blobs):
        for n2, b2 in blobs[i + 1:]:
            shared = distinctive(b1) & distinctive(b2)
            assert len(shared) < 3, "duplicate story %s vs %s: %s" % (n1, n2, sorted(shared))
    whole = "\n".join(ALL_TEXT)
    whole_low = whole.lower()

    def count(sub):
        return whole.count(sub)

    assert count("Philadelphia") == 1, "Philadelphia count %d" % count("Philadelphia")
    assert count("60 MPH") == 1, "60 MPH count %d" % count("60 MPH")
    assert count("93.8") == 1, "93.8 count %d" % count("93.8")
    assert count("STOXX") == 1, "STOXX count %d" % count("STOXX")
    assert count("2M BARRELS") == 1, "2M BARRELS count %d" % count("2M BARRELS")
    assert count("Ras Tanura") == 1, "Ras Tanura count %d" % count("Ras Tanura")
    assert count("Bangchak") == 0, "Bangchak present"
    assert count("186") == 0 and count("161") == 0 and count("720") == 0, "22 Nov numbers present"
    assert count("Tuesday") == 0 and count("Wednesday") == 0, "wrong weekday present"
    assert "significant figure" not in whole_low, "wrong Kushner paraphrase present"
    assert "third senior hamas" not in whole_low, "banned Hamas item present"
    assert count("100TH") == 1, "100TH count %d" % count("100TH")
    print("OK heroes=%d cards=%d also=%d total=%d also_bottom=%d cards_bottom=%d heroes=%d-%d map=%d-%d footer=%d" %
          (len(HEROES), len(CARDS), len(ALSO), 3 + 10 + 37, also_bottom, cards_bottom, hy0, hy1,
           map_y0, map_y1, fy))
    img.save("entry.png")
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
