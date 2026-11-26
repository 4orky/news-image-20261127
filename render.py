# Front-page painter for news-image-20261127, written from scratch in this
# session: it draws one 1024 by 1024 newspaper sheet summing up Friday
# 27 November 2026. Layout: masthead, a lead story with a rocket drawing,
# three stories across the middle, three short items, and an "also today"
# ticker along the foot. Every element sits at a fixed coordinate, so the
# picture is byte-identical on every run; it is painted once here and the
# entrypoint main.py only copies the finished bytes onward.
# News as reported on 27 November 2026 (Reuters / Economic Times / NDTV /
# Manila Times / Straits Times roundups of the day): Musk's two-SpaceX-share
# pledge to every US child (~$18bn); a proposed 25% US tariff on Indian
# goods; EU leaders split over a $49bn loan to Ukraine; a tanker crash
# killing 31 near Cairo; a major fire at Bangkok's Bangchak refinery; UK net
# migration at 77,000, its lowest since 1997; Shenzhou-24 carrying the first
# foreign astronaut on a Chinese mission.
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
PAPER = (247, 242, 228)
INK = (24, 24, 24)
CRIMSON = (164, 24, 34)
NAVY = (30, 76, 134)
GOLD = (198, 148, 44)
MUTED = (96, 90, 78)
FAINT = (176, 168, 146)
SKY_TOP = (168, 208, 232)
SKY_BOT = (232, 240, 244)
TEAL = (32, 120, 110)
ORANGE = (214, 96, 32)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def face(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, limit):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= limit:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, font, limit, fill=INK, leading=None):
    if leading is None:
        leading = font.size + 7
    for line in wrap(draw, text, font, limit):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def kicker(draw, x, y, text):
    font = face(SANS_B, 17)
    draw.text((x, y), text, font=font, fill=CRIMSON)
    return y + 24


def star(draw, cx, cy, r, fill):
    import math

    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def rocket(draw, x0, y0, x1, y1):
    # A small flat rocket climbing past stars, inside its own sky panel.
    draw.rectangle([x0, y0, x1, y1], fill=SKY_BOT)
    for i in range(10):
        t = i / 9.0
        col = tuple(int(SKY_TOP[k] + (SKY_BOT[k] - SKY_TOP[k]) * t) for k in range(3))
        draw.rectangle([x0, y0 + (y1 - y0) * i // 10, x1, y0 + (y1 - y0) * (i + 1) // 10], fill=col)
    for sx, sy, sr in [(x0 + 30, y0 + 26, 5), (x0 + 210, y0 + 44, 4), (x0 + 250, y0 + 120, 5),
                       (x0 + 60, y0 + 170, 4), (x0 + 150, y0 + 200, 3), (x0 + 280, y0 + 210, 4)]:
        star(draw, sx, sy, sr, (255, 255, 255))
    cx = (x0 + x1) // 2
    top = y0 + 34
    body_top = top + 52
    body_bot = y1 - 78
    draw.polygon([(cx, top), (cx - 34, body_top), (cx + 34, body_top)], fill=CRIMSON)
    draw.rectangle([cx - 34, body_top, cx + 34, body_bot], fill=(235, 238, 240))
    draw.rectangle([cx - 34, body_top, cx + 34, body_bot], outline=NAVY, width=3)
    draw.ellipse([cx - 15, body_top + 26, cx + 15, body_top + 56], fill=SKY_TOP, outline=NAVY, width=3)
    draw.polygon([(cx - 34, body_bot - 26), (cx - 62, body_bot + 22), (cx - 34, body_bot)], fill=CRIMSON)
    draw.polygon([(cx + 34, body_bot - 26), (cx + 62, body_bot + 22), (cx + 34, body_bot)], fill=CRIMSON)
    draw.polygon([(cx - 16, body_bot), (cx + 16, body_bot), (cx + 7, body_bot + 34), (cx - 7, body_bot + 34)],
                 fill=GOLD)
    draw.polygon([(cx - 9, body_bot), (cx + 9, body_bot), (cx, body_bot + 20)], fill=ORANGE)
    draw.rectangle([x0, y1 - 2, x1, y1], fill=NAVY)


def ship(draw, x0, y0, x1, y1):
    # A container ship on flat waves: three boxes, then the bridge.
    draw.rectangle([x0, y0, x1, y1], fill=(214, 230, 240))
    draw.rectangle([x0, y0, x1, y1], outline=FAINT, width=1)
    hull_y = y0 + 108
    draw.polygon([(x0 + 8, hull_y), (x1 - 8, hull_y), (x1 - 34, y1 - 22), (x0 + 34, y1 - 22)],
                 fill=NAVY)
    cols = [CRIMSON, GOLD, TEAL]
    for i, c in enumerate(cols):
        bx = x0 + 26 + i * 62
        draw.rectangle([bx, hull_y - 52, bx + 56, hull_y - 4], fill=c, outline=INK, width=2)
        draw.line([(bx, hull_y - 28), (bx + 56, hull_y - 28)], fill=INK, width=2)
    draw.rectangle([x1 - 76, hull_y - 84, x1 - 20, hull_y - 4], fill=(240, 240, 240), outline=INK, width=2)
    draw.line([(x1 - 76, hull_y - 58), (x1 - 20, hull_y - 58)], fill=INK, width=2)
    draw.line([(x1 - 76, hull_y - 32), (x1 - 20, hull_y - 32)], fill=INK, width=2)
    for wy in (y1 - 16, y1 - 8):
        for wx in range(x0 + 10, x1 - 10, 26):
            draw.arc([wx, wy - 6, wx + 18, wy + 6], 180, 360, fill=NAVY, width=2)


def eu_stars(draw, x0, y0, x1, y1):
    # Twelve gold stars in a ring on a navy disc, with a coin stack.
    import math

    draw.rectangle([x0, y0, x1, y1], fill=(226, 232, 240))
    draw.rectangle([x0, y0, x1, y1], outline=FAINT, width=1)
    cx, cy = (x0 + x1) // 2 - 30, (y0 + y1) // 2
    draw.ellipse([cx - 74, cy - 74, cx + 74, cy + 74], fill=NAVY)
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        star(draw, cx + 56 * math.cos(ang), cy + 56 * math.sin(ang), 9, GOLD)
    draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=GOLD, outline=(150, 108, 20), width=2)
    draw.text((cx - 8, cy - 13), "$", font=face(SANS_B, 26), fill=INK)
    for i in range(3):
        coin_y = y1 - 34 - i * 12
        draw.rectangle([x1 - 62, coin_y, x1 - 28, coin_y + 10], fill=GOLD,
                       outline=(150, 108, 20), width=2)


def flame(draw, x0, y0, x1, y1):
    # A flame over a road: the Cairo tanker fire.
    draw.rectangle([x0, y0, x1, y1], fill=(250, 226, 200))
    draw.rectangle([x0, y0, x1, y1], outline=FAINT, width=1)
    cx = (x0 + x1) // 2
    base = y1 - 34
    draw.polygon([(cx - 66, base), (cx - 74, base - 52), (cx - 40, base - 74),
                  (cx - 52, base - 104), (cx - 18, base - 88), (cx, base - 128),
                  (cx + 22, base - 92), (cx + 52, base - 108), (cx + 40, base - 70),
                  (cx + 72, base - 50), (cx + 62, base)],
                 fill=ORANGE)
    draw.polygon([(cx - 34, base), (cx - 38, base - 34), (cx - 12, base - 46),
                  (cx - 18, base - 66), (cx, base - 84), (cx + 16, base - 60),
                  (cx + 34, base - 40), (cx + 30, base)],
                 fill=(240, 190, 40))
    draw.rectangle([x0 + 20, y1 - 30, x1 - 20, y1 - 18], fill=(70, 70, 70))
    for wx in range(x0 + 34, x1 - 30, 34):
        draw.rectangle([wx, y1 - 26, wx + 18, y1 - 22], fill=(250, 240, 120))


def paint():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Double outer frame.
    d.rectangle([16, 16, W - 17, H - 17], outline=INK, width=3)
    d.rectangle([24, 24, W - 25, H - 25], outline=INK, width=1)

    # ---- Masthead ----
    d.text((512, 30), "ONE DAY  ·  ONE PAGE  ·  THE WORLD", font=face(SANS_B, 15),
           fill=MUTED, anchor="ma")
    d.text((512, 52), "THE WORLD TODAY", font=face(SERIF_B, 64), fill=INK, anchor="ma")
    rule(d, 44, 128, 980, 2)
    d.text((512, 136), "FRIDAY, 27 NOVEMBER 2026", font=face(SANS_B, 22), fill=CRIMSON, anchor="ma")
    d.text((512, 164), "The day's world news, summed up in one page",
           font=face(SERIF_R, 19), fill=MUTED, anchor="ma")
    rule(d, 44, 196, 980, 3)

    # ---- Lead story: Musk ----
    y = 214
    kicker(d, 44, y, "LEAD STORY  ·  UNITED STATES")
    d.text((44, y + 26), "Musk pledges two", font=face(SERIF_B, 36), fill=INK)
    d.text((44, y + 70), "SpaceX shares to", font=face(SERIF_B, 36), fill=INK)
    d.text((44, y + 114), "every child in America", font=face(SERIF_B, 36), fill=INK)
    para(d, 44, y + 172,
         "One share from the company, one from Musk himself — an $18bn "
         "giveaway for 72 million children.",
         face(SANS_R, 20), 560)
    para(d, 44, y + 172 + 62,
         "Shares closed at $127.44; company share out next month.",
         face(SANS_R, 15), 560, fill=MUTED)
    rocket(d, 640, y + 8, 980, y + 252)
    rule(d, 44, 486, 980, 2)

    # ---- Three stories across ----
    cols = [
        ("TRADE  ·  UNITED STATES / INDIA",
         "US plans 25% tariff on India",
         "Two Section 301 probes cite forced labour and overcapacity; "
         "duties rise for China and the EU.",
         ship),
        ("EUROPE  ·  UKRAINE",
         "EU split over $49bn loan to Ukraine",
         "Leaders meeting in Brussels divide over budget spending as the "
         "bloc weighs fresh aid for Kyiv.",
         eu_stars),
        ("MIDDLE EAST  ·  EGYPT",
         "Tanker crash kills 31 near Cairo",
         "A fuel tanker crash sets off a huge highway fire; the driver "
         "is detained.",
         flame),
    ]
    top = 504
    for i, (kick, head, body, art) in enumerate(cols):
        x = 44 + i * 320
        kicker(d, x, top, kick)
        hy = para(d, x, top + 26, head, face(SERIF_B, 26), 292)
        art(d, x, hy + 6, x + 292, hy + 6 + 140)
        para(d, x, hy + 6 + 152, body, face(SANS_R, 16), 292)
    rule(d, 44, 824, 980, 2)

    # ---- Three short items ----
    shorts = [
        ("ASIA  ·  THAILAND", "Refinery fire in Bangkok",
         "A major blaze at a Bangchak refinery injures several and shuts all units."),
        ("BRITAIN", "UK migration at a 29-year low",
         "Net migration falls to 77,000, the lowest since 1997 as rules tighten."),
        ("SPACE  ·  CHINA", "First foreign astronaut on a Chinese mission",
         "Shenzhou-24 carries a Pakistani astronaut to Tiangong — a first."),
    ]
    top = 838
    for i, (kick, head, body) in enumerate(shorts):
        x = 44 + i * 320
        kicker(d, x, top, kick)
        hy = para(d, x, top + 26, head, face(SERIF_B, 19), 292)
        para(d, x, hy + 4, body, face(SANS_R, 14), 292)

    # ---- Footer ticker ----
    rule(d, 44, 968, 980, 1, fill=FAINT)
    d.text((512, 974), "ALSO TODAY: Kim Jong Un vows to expand the North's nuclear arsenal  ·  "
           "Ramaphosa wins court fight  ·  Ebola in Congo passes 12,000 cases",
           font=face(SANS_R, 11), fill=MUTED, anchor="ma")

    img.save(OUT, "PNG", optimize=True)
    return OUT


if __name__ == "__main__":
    paint()
    print("wrote", OUT, os.path.getsize(OUT), "bytes")
