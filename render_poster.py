#!/usr/bin/env python3
"""Draw the front page for news-image-20261206b: one PNG, 1024x1024,
summing up the world news of Sunday 6 December 2026.

Everything on the page is drawn with Pillow: no photographs, no network.
Run: python3 render_poster.py   -> writes entry.png next to this file.
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (24, 24, 22)
RED = (163, 22, 33)
GREY = (96, 90, 80)
RULE = (60, 56, 48)
SEA = (38, 68, 96)
SEA_DARK = (24, 48, 72)
FLAME = (232, 116, 24)
FLAME2 = (244, 178, 44)
SMOKE = (120, 118, 112)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to a pixel width; returns list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            trial = cur + " " + w
            if draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, width, fill=INK, leading=None):
    x, y = xy
    lh = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, y, x1, w=2, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=w)


def scene_strait(draw, box):
    """Burning tankers on a dark strait at dusk."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SEA_DARK)
    # dusk sky band
    draw.rectangle([x0, y0, x1, y0 + 52], fill=(214, 132, 66))
    draw.rectangle([x0, y0 + 52, x1, y0 + 64], fill=(232, 116, 24))
    # sun
    draw.ellipse([x1 - 92, y0 + 8, x1 - 44, y0 + 56], fill=(244, 178, 44))
    # sea
    for i in range(5):
        yy = y0 + 78 + i * 26
        draw.line([(x0, yy), (x1, yy)], fill=SEA, width=3)
    # tanker 1 (left, listing)
    draw.rectangle([x0 + 18, y0 + 118, x0 + 168, y0 + 150], fill=(16, 16, 18))
    draw.rectangle([x0 + 30, y0 + 96, x0 + 62, y0 + 118], fill=(16, 16, 18))
    # tanker 2 (right)
    draw.rectangle([x0 + 196, y0 + 128, x0 + 330, y0 + 156], fill=(16, 16, 18))
    draw.rectangle([x0 + 286, y0 + 106, x0 + 312, y0 + 128], fill=(16, 16, 18))
    # flames on both
    for fx, fy, s in [(x0 + 52, y0 + 96, 26), (x0 + 96, y0 + 100, 20),
                      (x0 + 250, y0 + 106, 24), (x0 + 300, y0 + 100, 18)]:
        draw.polygon([(fx - s // 2, fy), (fx, fy - s), (fx + s // 2, fy)],
                     fill=FLAME)
        draw.polygon([(fx - s // 4, fy), (fx, fy - s // 2), (fx + s // 4, fy)],
                     fill=FLAME2)
    # smoke
    for sx, sy, r in [(x0 + 60, y0 + 66, 16), (x0 + 92, y0 + 58, 20),
                      (x0 + 268, y0 + 70, 15), (x0 + 300, y0 + 60, 18)]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=SMOKE)
    # jet silhouette high left, clear of the sun
    jx, jy = x0 + 150, y0 + 16
    draw.polygon([(jx, jy + 4), (jx + 30, jy + 4), (jx + 38, jy + 8),
                  (jx + 30, jy + 10), (jx, jy + 10)], fill=(20, 20, 22))
    draw.polygon([(jx + 12, jy), (jx + 18, jy + 4), (jx + 14, jy + 10)],
                 fill=(20, 20, 22))


def scene_courthouse(draw, box):
    """Courthouse columns in flat ink (geometry relative to box height)."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    w = x1 - x0
    draw.rectangle(box, fill=(226, 219, 202))
    ped_base = y0 + int(h * 0.42)
    # pediment
    draw.polygon([(x0 + 10, ped_base), ((x0 + x1) // 2, y0 + 6),
                  (x1 - 10, ped_base)], fill=INK)
    # architrave bar under the pediment
    draw.rectangle([x0 + 10, ped_base, x1 - 10, ped_base + 7], fill=INK)
    # four columns
    col_top = ped_base + 7
    col_bot = y1 - 10
    col_w = max(10, w // 14)
    gap = (w - 20 - 4 * col_w) // 3
    cx = x0 + 10
    for _ in range(4):
        draw.rectangle([cx, col_top, cx + col_w, col_bot], fill=INK)
        cx += col_w + gap
    # base bar
    draw.rectangle([x0 + 10, col_bot, x1 - 10, y1 - 3], fill=INK)


def scene_tunnel(draw, box):
    """Tunnel mouth glowing orange, road running out."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(58, 54, 48))
    cx = (x0 + x1) // 2
    draw.pieslice([cx - 62, y0 + 18, cx + 62, y1 + 30], 180, 360, fill=(20, 18, 16))
    draw.pieslice([cx - 40, y0 + 44, cx + 40, y1 + 10], 180, 360, fill=FLAME)
    draw.pieslice([cx - 20, y0 + 66, cx + 20, y1], 180, 360, fill=FLAME2)
    draw.rectangle([x0, y1 - 26, x1, y1], fill=(34, 32, 30))
    draw.line([(cx - 90, y1 - 13), (cx + 90, y1 - 13)], fill=(240, 220, 120), width=2)


def scene_mine(draw, box):
    """Open-pit mine: terraced pit under mountains."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(214, 200, 170))
    draw.polygon([(x0, y0 + 52), (x0 + 70, y0 + 8), (x0 + 140, y0 + 52)],
                 fill=(120, 110, 96))
    draw.polygon([(x0 + 110, y0 + 52), (x0 + 190, y0 + 2), (x0 + 260, y0 + 52)],
                 fill=(96, 88, 76))
    # terraced pit
    for i, w in enumerate([150, 120, 90, 60]):
        yy = y0 + 58 + i * 16
        draw.rectangle([x0 + (x1 - x0 - w) // 2, yy,
                        x0 + (x1 - x0 + w) // 2, yy + 14],
                       fill=(150 - i * 18, 116 - i * 14, 74 - i * 8))
    draw.rectangle([x0, y1 - 12, x1, y1], fill=(120, 104, 84))


def story_block(draw, x, y, w, kicker, headline, body, source, scene=None,
                head_size=30, body_size=16, scene_h=0):
    """One story: kicker, headline, body, source line, optional scene."""
    draw.text((x, y), kicker, font=font(SANS_B, 13), fill=RED)
    y += 20
    y = para(draw, (x, y), headline, font(SERIF_B, head_size), w,
             leading=int(head_size * 1.08))
    y += 6
    y = para(draw, (x, y), body, font(SERIF, body_size), w)
    y += 4
    draw.text((x, y), source, font=font(SANS, 12), fill=GREY)
    y += 20
    if scene is not None:
        scene(draw, (x, y, x + w, y + scene_h))
        y += scene_h
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36  # margin
    CW = W - 2 * M  # 952

    # ---- masthead ----
    y = 30
    d.text((M, y), "THE SUNDAY GLOBE", font=font(SERIF_B, 62), fill=INK)
    y += 78
    rule(d, M, y, W - M, 3)
    y += 8
    d.text((M, y), "SUNDAY 6 DECEMBER 2026  ·  THE WORLD IN ONE PAGE",
           font=font(SANS_B, 15), fill=INK)
    d.text((W - M - d.textlength("No. 341", font=font(SANS_B, 15)), y),
           "No. 341", font=font(SANS_B, 15), fill=INK)
    y += 26
    rule(d, M, y, W - M, 2)
    y += 14

    # ---- lead story: left text, right scene ----
    lead_w = 560
    lx, ly = M, y
    d.text((lx, ly), "STRAIT OF HORMUZ — LEAD", font=font(SANS_B, 13), fill=RED)
    ly += 22
    ly = para(d, (lx, ly), "Fire on the Strait",
              font(SERIF_B, 46), lead_w, leading=48)
    ly += 8
    ly = para(d, (lx, ly),
              "A US F-16 fighter jet went down over the Strait of Hormuz "
              "and its pilot was rescued, as five oil tankers reported "
              "explosions and fires in the waterway. Iran blamed American "
              "friendly fire; Washington says the crash is under "
              "investigation while its war with Iran rages on.",
              font(SERIF, 18), lead_w, leading=24)
    ly += 6
    d.text((lx, ly), "Source: Associated Press · 6 December 2026",
           font=font(SANS, 12), fill=GREY)
    # scene right
    sx0, sy0 = M + lead_w + 24, y
    sx1, sy1 = W - M, y + 190
    scene_strait(d, (sx0, sy0, sx1, sy1))
    d.text((sx0, sy1 + 6), "Tankers ablaze in the Strait of Hormuz. — Illustration",
           font=font(SERIF_I, 12), fill=GREY)
    y = max(ly + 20, sy1 + 30)
    rule(d, M, y, W - M, 2)
    y += 14

    # ---- second row: two stories ----
    col_w = (CW - 24) // 2
    y2 = y
    y2a = story_block(
        d, M, y2, col_w,
        "FORT HOOD, TEXAS",
        "Firing squad at dawn",
        "Former US Army major Nidal Hasan was executed by firing squad "
        "at Fort Hood for the 2009 rampage that killed 13 — the first "
        "US military execution in 65 years. President Trump called it "
        "an act of justice.",
        "Source: Associated Press · 6 December 2026",
        scene=scene_courthouse, head_size=28, scene_h=84)
    y2b = story_block(
        d, M + col_w + 24, y2, col_w,
        "FUJIAN, CHINA",
        "26 die in tunnel fire",
        "A truck caught fire in the Jikeng expressway tunnel in eastern "
        "China, trapping a bus and dozens of vehicles in smoke. 26 people "
        "were killed in the deadliest tunnel fire in years.",
        "Source: Associated Press · 6 December 2026",
        scene=scene_tunnel, head_size=28, scene_h=84)
    y = max(y2a, y2b) + 8
    rule(d, M, y, W - M, 2)
    y += 14

    # ---- third row: three stories ----
    col3 = (CW - 48) // 3
    y3 = y
    y3a = story_block(
        d, M, y3, col3,
        "PAKISTAN",
        "Mine attack kills eight",
        "Militants stormed Barrick's Reko Diq copper-gold mine in "
        "Pakistan; eight people died, among them an Australian and two "
        "South Africans.",
        "Source: Associated Press · 6 Dec 2026",
        head_size=24, body_size=15)
    y3b = story_block(
        d, M + col3 + 24, y3, col3,
        "LONDON",
        "MI6: 600,000 Russians dead",
        "Britain's MI6 chief Blaise Metreweli said more than 600,000 "
        "Russian troops have been killed in Ukraine, with 1.6 million "
        "casualties in total.",
        "Source: Associated Press · 6 Dec 2026",
        head_size=24, body_size=15)
    y3c = story_block(
        d, M + 2 * (col3 + 24), y3, col3,
        "WASHINGTON",
        "Trump at the Reagan Library",
        "President Trump defended his foreign policy in a prime-time "
        "speech at the Reagan Library and named UN ambassador Mike Waltz "
        "as White House press secretary.",
        "Source: Associated Press · 6 Dec 2026",
        head_size=24, body_size=15)
    y = max(y3a, y3b, y3c) + 8
    rule(d, M, y, W - M, 2)
    y += 12

    # ---- also today strip ----
    d.text((M, y), "ALSO TODAY", font=font(SANS_B, 13), fill=RED)
    y += 20
    also = ("Saudi coalition downs a missile bound for Riyadh  ·  "
            "China stages its largest air force exercise  ·  France to halve "
            "Russian tourist visas  ·  Manchester United beat Coventry 3–1")
    y = para(d, (M, y), also, font(SERIF, 15), CW, leading=20)
    y += 8
    rule(d, M, y, W - M, 3)
    y += 8
    d.text((M, y), "Every story sourced — see SOURCES.md. Drawn, not photographed.",
           font=font(SERIF_I, 13), fill=GREY)
    d.text((W - M - d.textlength("THE SUNDAY GLOBE", font=font(SANS_B, 12)), y),
           "THE SUNDAY GLOBE", font=font(SANS_B, 12), fill=GREY)

    img.save("entry.png")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
