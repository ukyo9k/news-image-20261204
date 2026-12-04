#!/usr/bin/env python3
"""Draw the 4 December 2026 world-news poster.

Original work written for the make.fun news-image-20261204 bounty.
Renders a 1024x1024 newspaper-style poster with six stories that
happened or were first reported on Friday 4 December 2026.
Only the Python standard library and Pillow are used; the output is
fully deterministic (fixed palette, fixed fonts, no timestamps).
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

PAPER = (247, 243, 234)      # warm newsprint
INK = (24, 24, 28)           # near-black
NAVY = (20, 33, 61)          # masthead band
GOLD = (212, 175, 55)        # masthead date line
RED = (178, 34, 34)          # rules and kickers
MUTED = (90, 86, 78)         # captions
LINE = (200, 192, 176)       # hairlines

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap returning a list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_icon(draw, kind, x, y, s, color):
    """Small geometric pictogram for a story, drawn inside a s x s box."""
    if kind == "train":
        # locomotive front: body, roof, windows, wheels
        draw.rectangle([x + 8, y + 14, x + s - 8, y + s - 22], fill=color)
        draw.rectangle([x + 14, y + 4, x + s - 14, y + 18], fill=color)
        draw.rectangle([x + 16, y + 24, x + s // 2 - 4, y + 40], fill=PAPER)
        draw.rectangle([x + s // 2 + 4, y + 24, x + s - 16, y + 40], fill=PAPER)
        for wx in (x + 20, x + s - 28):
            draw.ellipse([wx, y + s - 22, wx + 12, y + s - 10], fill=INK)
        draw.rectangle([x + 4, y + s - 8, x + s - 4, y + s - 4], fill=INK)
    elif kind == "gavel":
        # gavel: head, handle, sound block
        draw.rectangle([x + 10, y + 12, x + s - 10, y + 26], fill=color)
        draw.rectangle([x + s // 2 - 4, y + 26, x + s // 2 + 4, y + s - 16],
                       fill=color)
        draw.rectangle([x + 12, y + s - 16, x + s - 12, y + s - 8], fill=INK)
    elif kind == "dome":
        # church dome and cross
        draw.rectangle([x + s // 2 - 2, y + 2, x + s // 2 + 2, y + 12],
                       fill=color)
        draw.rectangle([x + s // 2 - 8, y + 6, x + s // 2 + 8, y + 10],
                       fill=color)
        draw.pieslice([x + 8, y + 12, x + s - 8, y + s - 8], 180, 360,
                      fill=color)
        draw.rectangle([x + 8, y + s - 22, x + s - 8, y + s - 8], fill=color)
        draw.rectangle([x + s // 2 - 7, y + s - 18, x + s // 2 + 7, y + s - 8],
                       fill=PAPER)
    elif kind == "blast":
        # explosion starburst
        cx, cy = x + s // 2, y + s // 2
        pts = []
        import math
        for i in range(16):
            ang = math.pi * i / 8
            r = s // 2 - 2 if i % 2 == 0 else s // 5
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        draw.polygon(pts, fill=color)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=PAPER)
    elif kind == "sun":
        # sun over waves
        cx, cy = x + s // 2, y + s // 2 - 8
        draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=color)
        for k in range(8):
            import math
            ang = math.pi * k / 4
            x0 = cx + 22 * math.cos(ang)
            y0 = cy + 22 * math.sin(ang)
            x1 = cx + 30 * math.cos(ang)
            y1 = cy + 30 * math.sin(ang)
            draw.line([x0, y0, x1, y1], fill=color, width=4)
        for wy in (y + s - 18, y + s - 8):
            draw.arc([x + 4, wy - 6, x + s // 2, wy + 6], 0, 180, fill=INK,
                     width=3)
            draw.arc([x + s // 2, wy - 6, x + s - 4, wy + 6], 0, 180,
                     fill=INK, width=3)
    elif kind == "mountain":
        # mountains above a flood line
        draw.polygon([(x + 4, y + s - 12), (x + s // 2 - 6, y + 10),
                      (x + s // 2 + 14, y + s - 12)], fill=color)
        draw.polygon([(x + s // 2 - 2, y + s - 12), (x + s - 14, y + 22),
                      (x + s - 2, y + s - 12)], fill=INK)
        draw.rectangle([x + 4, y + s - 10, x + s - 4, y + s - 4], fill=INK)


STORIES = [
    {
        "kicker": "KOREA  ·  DIPLOMACY",
        "headline": "Kim home after first state visit to China",
        "caption": "Kim Jong Un crosses back into North Korea at dawn, "
                   "calling ties with Xi at a \u201cnew higher stage\u201d.",
        "icon": "train",
    },
    {
        "kicker": "BRITAIN  ·  JUSTICE",
        "headline": "Russell Brand appeals rape conviction",
        "caption": "Police confirm the comedian has lodged an appeal "
                   "against his convictions and 10\u00bd-year sentence.",
        "icon": "gavel",
    },
    {
        "kicker": "VATICAN  ·  FAITH",
        "headline": "Nuns and friars abused, Vatican finds",
        "caption": "A 192-page commission report finds 24,000 abuse "
                   "reports reached the Vatican in a year.",
        "icon": "dome",
    },
    {
        "kicker": "UKRAINE  ·  WAR",
        "headline": "Russian strike hits Kyiv shopping centre",
        "caption": "Four killed in a daytime strike on Obolon, the third "
                   "straight day of attacks on the capital.",
        "icon": "blast",
    },
    {
        "kicker": "CLIMATE  ·  WEATHER",
        "headline": "Record El Ni\u00f1o to peak in Dec\u2013Jan",
        "caption": "The UN weather agency warns the record event will "
                   "last well into 2027.",
        "icon": "sun",
    },
    {
        "kicker": "NEPAL  ·  DISASTER",
        "headline": "Nepal declares 3,915 flood missing dead",
        "caption": "The toll from August\u2019s glacier floods rises to "
                   "5,366, with 623 foreign nationals among the dead.",
        "icon": "mountain",
    },
]


def build_poster():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    d.rectangle([0, 0, W, 148], fill=NAVY)
    title_f = font(SERIF_BOLD, 62)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, 22), title, font=title_f, fill=(250, 247, 240))
    date_f = font(SANS_BOLD, 34)
    date = "F R I D A Y   4   D E C E M B E R   2 0 2 6"
    dw = d.textlength(date, font=date_f)
    d.text(((W - dw) / 2, 96), date, font=date_f, fill=GOLD)
    d.rectangle([0, 148, W, 156], fill=RED)

    # ---- standfirst ----
    stand_f = font(SANS, 20)
    stand = "Six stories from around the globe \u2014 one day, in one picture"
    sw = d.textlength(stand, font=stand_f)
    d.text(((W - sw) / 2, 172), stand, font=stand_f, fill=MUTED)

    # ---- story grid: 2 columns x 3 rows ----
    margin = 32
    gutter = 24
    cell_w = (W - 2 * margin - gutter) // 2
    top = 216
    cell_h = 236
    row_gap = 14

    kick_f = font(SANS_BOLD, 17)
    head_f = font(SERIF_BOLD, 27)
    cap_f = font(SANS, 19)

    for idx, story in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        x0 = margin + col * (cell_w + gutter)
        y0 = top + row * (cell_h + row_gap)

        # cell background and hairline frame
        d.rectangle([x0, y0, x0 + cell_w, y0 + cell_h],
                    outline=LINE, width=2)
        d.rectangle([x0, y0, x0 + cell_w, y0 + 6], fill=NAVY)

        # icon in a tinted square
        ix, iy, isize = x0 + 18, y0 + 26, 76
        d.rectangle([ix, iy, ix + isize, iy + isize],
                    outline=NAVY, width=2)
        draw_icon(d, story["icon"], ix + 4, iy + 4, isize - 8, RED)

        # text column next to the icon
        tx = x0 + 112
        twidth = x0 + cell_w - 18 - tx
        d.text((tx, y0 + 26), story["kicker"], font=kick_f, fill=RED)
        lines = wrap(d, story["headline"], head_f, twidth)
        hy = y0 + 54
        for line in lines[:2]:
            d.text((tx, hy), line, font=head_f, fill=INK)
            hy += 32
        # caption under the headline block, full cell width
        cap_lines = wrap(d, story["caption"], cap_f, cell_w - 36)
        cy = y0 + 54 + 2 * 32 + 10
        for line in cap_lines[:3]:
            d.text((x0 + 18, cy), line, font=cap_f, fill=MUTED)
            cy += 25

    # ---- footer ----
    foot_y = 962
    d.line([margin, foot_y, W - margin, foot_y], fill=LINE, width=2)
    foot_f = font(SANS, 16)
    foot = ("All six stories happened or were first reported on 4 December 2026  "
            "\u00b7  Sources: Reuters, AP, WMO, KCNA")
    fw = d.textlength(foot, font=foot_f)
    d.text(((W - fw) / 2, foot_y + 12), foot, font=foot_f, fill=MUTED)

    return img


def main():
    img = build_poster()
    img.save("entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    main()
