#!/usr/bin/env python3
"""Build the WORLD NEWS front page for Thursday 26 November 2026.

Renders a 1024x1024 newspaper image (entry.png) from verified stories of
that day, using Pillow only. Deterministic: same input -> same bytes.
Run:  python3 dev/build.py   (writes entry.png next to the repo root)
"""

import hashlib
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 227)      # newsprint cream
INK = (17, 17, 17)           # near-black
RED = (163, 22, 33)          # kicker red
GREY = (90, 86, 74)          # secondary text
RULE = (17, 17, 17)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, max_w, lines, fnt, fill=INK, leading=None):
    """Draw wrapped lines; returns the y just below the block."""
    if leading is None:
        leading = int(fnt.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hrule(draw, x0, x1, y, width=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)


def art_tariffs(draw, x, y, w, h):
    """Flat cargo ship on the sea with stacked containers and a % tag."""
    sea = (28, 78, 128)
    draw.rectangle([x, y, x + w, y + h], fill=sea)
    draw.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=(16, 52, 92))
    # hull
    draw.polygon([(x + 18, y + int(h * 0.60)), (x + w - 18, y + int(h * 0.60)),
                  (x + w - 42, y + int(h * 0.78)), (x + 42, y + int(h * 0.78))],
                 fill=(20, 20, 20))
    # containers
    cols = [(163, 22, 33), (232, 176, 44), (38, 120, 90)]
    cw, ch = (w - 90) // 3, int(h * 0.16)
    for i, c in enumerate(cols):
        draw.rectangle([x + 34 + i * (cw + 6), y + int(h * 0.60) - ch,
                        x + 34 + (i + 1) * cw, y + int(h * 0.60)], fill=c,
                       outline=(255, 255, 255), width=2)
    # bridge tower
    draw.rectangle([x + w - 78, y + int(h * 0.30), x + w - 34,
                    y + int(h * 0.60)], fill=(240, 240, 235))
    for j in range(3):
        draw.rectangle([x + w - 72, y + int(h * 0.33) + j * 14,
                        x + w - 40, y + int(h * 0.33) + j * 14 + 8],
                       fill=(28, 78, 128))
    # percent tag
    tag = "20%"
    tf = font(SANS_BOLD, 44)
    tw = draw.textlength(tag, font=tf)
    draw.ellipse([x + w - tw - 66, y + 14, x + w - 14, y + 66], fill=(255, 255, 255))
    draw.text((x + w - tw - 40, y + 18), tag, font=tf, fill=RED)


def art_drone(draw, x, y, w, h):
    """Dusk sky with a quad-rotor drone silhouette."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 128, 60))
    draw.rectangle([x, y + int(h * 0.68), x + w, y + h], fill=(64, 48, 40))
    cx, cy = x + w // 2, y + int(h * 0.42)
    draw.ellipse([cx - 26, cy - 12, cx + 26, cy + 12], fill=(20, 20, 20))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax, ay = cx + sx * 52, cy + sy * 26
            draw.line([(cx + sx * 22, cy + sy * 8), (ax, ay)], fill=(20, 20, 20), width=5)
            draw.ellipse([ax - 20, ay - 4, ax + 20, ay + 4], fill=(40, 40, 40))
    draw.ellipse([cx - 5, cy - 22, cx + 5, cy - 12], fill=(255, 220, 120))


def art_fire(draw, x, y, w, h):
    """Night road with a burning tanker: flame triangles over a truck."""
    draw.rectangle([x, y, x + w, y + h], fill=(26, 22, 28))
    draw.rectangle([x, y + int(h * 0.72), x + w, y + h], fill=(52, 44, 44))
    # tanker body
    draw.rounded_rectangle([x + 22, y + int(h * 0.52), x + w - 22, y + int(h * 0.70)],
                           radius=12, fill=(200, 196, 188))
    draw.ellipse([x + 34, y + int(h * 0.70), x + 58, y + int(h * 0.78)], fill=(10, 10, 10))
    draw.ellipse([x + w - 58, y + int(h * 0.70), x + w - 34, y + int(h * 0.78)],
                 fill=(10, 10, 10))
    # flames
    for fx, fh, col in ((0.30, 0.52, (232, 120, 20)), (0.52, 0.40, (240, 180, 40)),
                        (0.70, 0.58, (214, 60, 20))):
        bx = x + int(w * fx)
        by = y + int(h * 0.52)
        fw, fhh = int(w * 0.16), int(h * fh)
        draw.polygon([(bx - fw, by), (bx, by - fhh), (bx + fw, by)], fill=col)
    # smoke dots
    for sx, sy in ((0.22, 0.16), (0.45, 0.10), (0.68, 0.18), (0.85, 0.10)):
        draw.ellipse([x + int(w * sx) - 9, y + int(h * sy) - 9,
                      x + int(w * sx) + 9, y + int(h * sy) + 9], fill=(120, 112, 108))


def art_kyiv(draw, x, y, w, h):
    """City skyline at night with a blast star above the rooftops."""
    draw.rectangle([x, y, x + w, y + h], fill=(70, 90, 120))
    draw.rectangle([x, y + int(h * 0.66), x + w, y + h], fill=(38, 48, 64))
    # buildings
    for bx, bw, bh in ((0.06, 0.20, 0.42), (0.30, 0.16, 0.55), (0.50, 0.22, 0.38),
                       (0.74, 0.18, 0.50)):
        draw.rectangle([x + int(w * bx), y + int(h * 0.66) - int(h * bh),
                        x + int(w * (bx + bw)), y + int(h * 0.66)],
                       fill=(24, 30, 44))
        for wy in range(3):
            for wx in range(2):
                draw.rectangle([x + int(w * bx) + 10 + wx * 18,
                                y + int(h * 0.66) - int(h * bh) + 10 + wy * 16,
                                x + int(w * bx) + 20 + wx * 18,
                                y + int(h * 0.66) - int(h * bh) + 20 + wy * 16],
                               fill=(255, 214, 110))
    # blast star
    cx, cy = x + int(w * 0.62), y + int(h * 0.26)
    for ang in range(0, 360, 45):
        import math
        r = 34 if ang % 90 == 0 else 16
        x2 = cx + int(r * math.cos(math.radians(ang)))
        y2 = cy + int(r * math.sin(math.radians(ang)))
        draw.line([(cx, cy), (x2, y2)], fill=(255, 214, 110), width=6)
    draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 236, 170))


def art_mine(draw, x, y, w, h):
    """Hillside cross-section: a dark flooded shaft with a rescue rope."""
    draw.rectangle([x, y, x + w, y + h], fill=(122, 90, 58))
    draw.polygon([(x, y + int(h * 0.42)), (x + int(w * 0.45), y + int(h * 0.18)),
                  (x + w, y + int(h * 0.42)), (x + w, y + h), (x, y + h)],
                 fill=(96, 70, 44))
    # shaft
    draw.rectangle([x + int(w * 0.42), y + int(h * 0.30), x + int(w * 0.58), y + h],
                   fill=(18, 14, 12))
    draw.rectangle([x + int(w * 0.42), y + int(h * 0.72), x + int(w * 0.58), y + h],
                   fill=(28, 78, 128))
    # rope and hook
    draw.line([(x + int(w * 0.50), y + int(h * 0.30)),
               (x + int(w * 0.50), y + int(h * 0.58))], fill=(240, 230, 200), width=4)
    draw.ellipse([x + int(w * 0.50) - 8, y + int(h * 0.58) - 8,
                  x + int(w * 0.50) + 8, y + int(h * 0.58) + 8], fill=(255, 220, 120))
    # trees
    for tx in (0.12, 0.85):
        draw.polygon([(x + int(w * tx) - 14, y + int(h * 0.42)),
                      (x + int(w * tx), y + int(h * 0.42) - 34),
                      (x + int(w * tx) + 14, y + int(h * 0.42))], fill=(38, 90, 50))


# ---- story copy: every figure verified from Reuters / AP / CNN / BBC ----
LEAD = {
    "kicker": "TRADE  ·  WASHINGTON",
    "headline": "US PROPOSES TARIFFS ON 14 PARTNERS",
    "summary": ("Washington proposes new duties on imports from 14 economies to "
                "counter excess factory capacity. China faces 20%, rising to 40% "
                "if the truce lapses on 10 January; Vietnam up to 35%, India 25%, "
                "the EU 15%. A hearing is set for 25 January; nothing takes "
                "effect before then."),
    "art": art_tariffs,
}

GRID = [
    {
        "kicker": "MIDDLE EAST  ·  KUWAIT",
        "headline": "DRONE STRIKE KILLS 2 ITALIANS IN KUWAIT",
        "summary": ("Two Italian technicians die at an air-defence station hit by "
                    "drones Kuwait and Italy blame on Iran. Tehran denies any role."),
        "art": art_drone,
    },
    {
        "kicker": "DISASTER  ·  CAIRO",
        "headline": "31 KILLED IN CAIRO TANKER FIRE",
        "summary": ("A fuel tanker overturns and explodes on Cairo's Ring Road, "
                    "killing 31 and injuring 21. Lawmakers demand accountability."),
        "art": art_fire,
    },
    {
        "kicker": "WAR  ·  KYIV",
        "headline": "MISSILES HIT KYIV MALL; 7 WOUNDED",
        "summary": ("Russian missiles strike a shopping centre and two buildings "
                    "east of the Dnipro. Air defences downed 87 of 113 drones."),
        "art": art_kyiv,
    },
    {
        "kicker": "INDONESIA  ·  BOGOR",
        "headline": "BOGOR MINE TOLL RISES TO 13 DEAD",
        "summary": ("Thirteen miners are confirmed dead and 13 remain trapped in "
                    "the flooded illegal gold mine. Heavy rain halts the rescue."),
        "art": art_mine,
    },
]

STRIP = [
    ("ECB PICKS DE COS",
     "Pablo Hernandez de Cos is picked as the next ECB president, "
     "succeeding Lagarde in February."),
    ("GAZA: 9 KILLED",
     "Israeli strikes kill Hamas deputy education minister Abu Nada "
     "\u2014 a third straight night of attacks."),
    ("STORM HALTS MACY'S",
     "Thanksgiving storms cut power to 800,000+; the 100th Macy's "
     "parade moves to Saturday, a first."),
]


def draw_lead(draw, story, x, y, w, h):
    """Full-width lead: art panel left, kicker + headline + summary right."""
    art_w = 306
    story["art"](draw, x, y, art_w, h)
    tx = x + art_w + 22
    tw = w - art_w - 22
    cy = y + 6
    draw.text((tx, cy), story["kicker"], font=font(SANS_BOLD, 20), fill=RED)
    cy += 30
    head_f = font(SANS_BOLD, 36)
    cy = block(draw, tx, cy, tw, wrap(draw, story["headline"], head_f, tw),
               head_f, leading=42)
    cy += 6
    sum_f = font(SANS, 20)
    block(draw, tx, cy, tw, wrap(draw, story["summary"], sum_f, tw),
          sum_f, leading=25)


def draw_cell(draw, story, x, y, w, h):
    """Grid cell: small art thumb left, kicker + headline + summary right."""
    thumb = 150
    story["art"](draw, x, y, thumb, h)
    tx = x + thumb + 14
    tw = w - thumb - 14
    cy = y + 2
    draw.text((tx, cy), story["kicker"], font=font(SANS_BOLD, 15), fill=RED)
    cy += 23
    head_f = font(SANS_BOLD, 22)
    cy = block(draw, tx, cy, tw, wrap(draw, story["headline"], head_f, tw),
               head_f, leading=26)
    cy += 4
    sum_f = font(SANS, 18)
    block(draw, tx, cy, tw, wrap(draw, story["summary"], sum_f, tw),
          sum_f, leading=22)


def draw_strip(draw, x, y, w, h):
    """Three briefs across the foot of the page."""
    cols = 3
    cw = w // cols
    draw.text((x, y), "IN BRIEF", font=font(SANS_BOLD, 18), fill=RED)
    y += 30
    hrule(draw, x, x + w, y - 6, width=2)
    for i, (lead, text) in enumerate(STRIP):
        cx = x + i * cw
        if i:
            draw.line([(cx - 10, y), (cx - 10, y + h - 30)], fill=GREY, width=1)
        lead_f = font(SANS_BOLD, 18)
        ly = block(draw, cx, y + 4, cw - 20,
                   wrap(draw, lead, lead_f, cw - 20), lead_f, leading=22)
        txt_f = font(SANS, 16)
        block(draw, cx, ly + 2, cw - 20,
              wrap(draw, text, txt_f, cw - 20), txt_f, leading=20)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([8, 8, W - 9, H - 9], outline=INK, width=4)

    # ---- masthead ----
    mast_f = font(SERIF_BOLD, 78)
    title = "WORLD NEWS"
    tw = draw.textlength(title, font=mast_f)
    draw.text(((W - tw) / 2, 22), title, font=mast_f, fill=INK)
    hrule(draw, 24, W - 24, 122, width=3)
    date_f = font(SANS_BOLD, 26)
    date = "THURSDAY  26  NOVEMBER  2026"
    dw = draw.textlength(date, font=date_f)
    draw.text(((W - dw) / 2, 132), date, font=date_f, fill=INK)
    hrule(draw, 24, W - 24, 168, width=3)

    # ---- lead story ----
    draw_lead(draw, LEAD, 24, 182, W - 48, 250)
    hrule(draw, 24, W - 24, 448, width=2)

    # ---- 2x2 grid ----
    gx, gy = 24, 464
    cw, ch, gapx, gapy = 468, 190, 20, 12
    for i, story in enumerate(GRID):
        cx = gx + (i % 2) * (cw + gapx)
        cy = gy + (i // 2) * (ch + gapy)
        draw_cell(draw, story, cx, cy, cw, ch)
    hrule(draw, 24, W - 24, 864, width=2)

    # ---- strip ----
    draw_strip(draw, 24, 878, W - 48, 122)
    return img


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, "entry.png")
    img = build()
    img.save(out, format="PNG", optimize=True)
    data = open(out, "rb").read()
    print("wrote", out)
    print("size", img.size, "bytes", len(data))
    print("sha256", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
