"""
office.py - the workspace every skit happens in: wall, window with the city outside,
a wall clock that shows the time of the scene, shelf, plant, and the desk with a laptop.
"""
import math
import re
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

from gfx.style import C, SS, W, H, rounded, text_block

WALL = (222, 230, 240)
WALL2 = (210, 220, 232)
FLOOR = (196, 168, 136)
DESK_TOP = 1110
CLOCK_XY, CLOCK_R = (860, 690), 96


def _sky(w, h, evening):
    top, bot = ((255, 170, 120), (255, 222, 170)) if evening else ((140, 196, 246), (206, 230, 252))
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        k = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    return im


@lru_cache(maxsize=4)
def background(evening=False, floor=True):
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 90):                                    # soft wallpaper stripes
        d.rectangle([x, 0, x + 44, H], fill=WALL2)
    # window with the city
    wx0, wy0, wx1, wy1 = 70, 560, 440, 980
    sky = _sky(wx1 - wx0, wy1 - wy0, evening)
    sd = ImageDraw.Draw(sky)
    import random
    rnd = random.Random(3)
    x = 0
    while x < sky.width:
        bw, bh = rnd.randint(40, 80), rnd.randint(120, 330)
        col = (122, 120, 150) if evening else (150, 166, 194)
        sd.rectangle([x, sky.height - bh, x + bw, sky.height], fill=col)
        for yy in range(sky.height - bh + 14, sky.height - 10, 26):
            for xx in range(x + 8, x + bw - 8, 16):
                if rnd.random() < (0.55 if evening else 0.25):
                    sd.rectangle([xx, yy, xx + 7, yy + 10], fill=(255, 220, 120) if evening else (220, 232, 246))
        x += bw + rnd.randint(4, 14)
    img.paste(sky, (wx0, wy0))
    d.rectangle([wx0, wy0, wx1, wy1], outline=(250, 250, 252), width=18)
    d.rectangle([wx0 - 9, wy0 - 9, wx1 + 9, wy1 + 9], outline=C["ink"], width=5)
    d.line([((wx0 + wx1) / 2, wy0), ((wx0 + wx1) / 2, wy1)], fill=(250, 250, 252), width=12)
    d.rectangle([wx0 - 24, wy1 + 4, wx1 + 24, wy1 + 26], fill=(250, 250, 252), outline=C["ink"], width=5)
    # shelf with binders (top right, above the clock)
    sx0, sy = 640, 470
    d.rectangle([sx0, sy, W - 40, sy + 18], fill=(176, 122, 80), outline=C["ink"], width=4)
    bx = sx0 + 20
    for col, bw, bh in ((C["coral"], 44, 120), (C["blue"], 40, 132), (C["yellow"], 46, 110), (C["green"], 40, 126),
                        (C["purple"], 42, 116)):
        d.rounded_rectangle([bx, sy - bh, bx + bw, sy], radius=6, fill=col, outline=C["ink"], width=4)
        d.rectangle([bx + 10, sy - bh + 20, bx + bw - 10, sy - bh + 46], fill=(250, 250, 250))
        bx += bw + 6
    # little plant on the shelf
    px = W - 120
    for a in (-60, -25, 10, 40, 75):
        r = math.radians(a - 90)
        d.ellipse([px + 50 * math.cos(r) - 22, sy - 60 + 50 * math.sin(r) - 12,
                   px + 50 * math.cos(r) + 22, sy - 60 + 50 * math.sin(r) + 12], fill=C["green"], outline=C["ink"],
                  width=3)
    d.rounded_rectangle([px - 34, sy - 70, px + 34, sy], radius=10, fill=(214, 120, 84), outline=C["ink"], width=4)
    # floor
    if floor:
        d.rectangle([0, 1150, W, H], fill=FLOOR)
        d.line([(0, 1150), (W, 1150)], fill=C["ink"], width=5)
    return img.convert("RGBA")


@lru_cache(maxsize=4)
def background_soft(evening=False):
    """Blurred + lighter office, behind cards (chat, email, invite, number)."""
    im = background(evening).filter(ImageFilter.GaussianBlur(14))
    veil = Image.new("RGBA", im.size, (250, 247, 240, 120))
    return Image.alpha_composite(im, veil)


def parse_time(text):
    """'4:55 PM' / '6:40' / '8 AM' -> (hours, minutes) or None."""
    m = re.search(r"\b(\d{1,2}):(\d{2})\s*(AM|PM|am|pm)?", text or "")
    if m:
        return int(m.group(1)) % 12, int(m.group(2))
    m = re.search(r"\b(\d{1,2})\s*(AM|PM|am|pm)\b", text or "")
    if m:
        return int(m.group(1)) % 12, 0
    return None


def is_evening(text):
    m = re.search(r"\b(\d{1,2})(?::\d{2})?\s*(PM|pm)\b", text or "")
    return bool(m and 5 <= int(m.group(1)) % 12 <= 11)


@lru_cache(maxsize=64)
def clock(hm, size=CLOCK_R * 2, spin=0.0):
    """A wall clock showing (hours, minutes); spin = extra turns of the minute hand."""
    r = size // 2
    im = Image.new("RGBA", ((size + 20) * SS, (size + 20) * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (size / 2 + 10) * SS
    d.ellipse([c - r * SS, c - r * SS, c + r * SS, c + r * SS], fill=(255, 255, 255), outline=C["ink"], width=9 * SS)
    for i in range(12):
        a = math.radians(i * 30)
        l1, l2 = r * 0.78, r * (0.66 if i % 3 == 0 else 0.72)
        d.line([(c + l1 * SS * math.sin(a), c - l1 * SS * math.cos(a)),
                (c + l2 * SS * math.sin(a), c - l2 * SS * math.cos(a))], fill=C["ink"], width=(6 if i % 3 == 0 else 3) * SS)
    h, m = hm
    mins = h * 60 + m + spin * 60
    am = math.radians(mins % 60 * 6)
    ah = math.radians((mins / 60) % 12 * 30)
    d.line([(c, c), (c + r * 0.62 * SS * math.sin(am), c - r * 0.62 * SS * math.cos(am))], fill=C["ink"],
           width=7 * SS)
    d.line([(c, c), (c + r * 0.42 * SS * math.sin(ah), c - r * 0.42 * SS * math.cos(ah))], fill=C["coral"],
           width=10 * SS)
    d.ellipse([c - 9 * SS, c - 9 * SS, c + 9 * SS, c + 9 * SS], fill=C["ink"])
    return im.resize((size + 20, size + 20), Image.LANCZOS)


def desk(frame, t, x_me, laptop_text=None, mug=True):
    d = ImageDraw.Draw(frame)
    top = DESK_TOP
    d.rectangle([0, top, W, top + 34], fill=(176, 122, 80), outline=C["ink"], width=5)
    d.rectangle([0, top + 34, W, H], fill=(168, 118, 80))
    for x in (60, W / 2 + 10):                                   # drawers
        d.rounded_rectangle([x, top + 70, x + W / 2 - 70, top + 300], radius=14, outline=(140, 96, 62), width=5)
        d.rounded_rectangle([x + W / 4 - 80, top + 170, x + W / 4 + 10, top + 192], radius=10, fill=(120, 82, 52))
    lw, lh = 340, 190
    lap = rounded(lw, lh, 18, (200, 205, 214), outline=C["ink"], width=5, shadow=False)
    frame.alpha_composite(lap, (int(x_me - lw / 2), int(top - lh + 6)))
    d.ellipse([x_me - 22, top - lh / 2 - 16, x_me + 22, top - lh / 2 + 28], fill=(240, 242, 246))
    if laptop_text:
        note = text_block(laptop_text, 300, 2, 40, 26, C["ink"], "black")
        card = rounded(note.width + 40, note.height + 24, 10, C["yellow"], outline=C["ink"], width=4, shadow=False)
        card.alpha_composite(note, (20, 12))
        card = card.rotate(4, expand=True, resample=Image.BICUBIC)
        frame.alpha_composite(card, (int(x_me - card.width / 2), int(top - lh / 2 - 6 - card.height / 2)))
    if mug:
        mx = x_me + 250 if x_me < W / 2 else x_me - 250
        d.rounded_rectangle([mx - 40, top - 96, mx + 40, top + 4], radius=12, fill=C["white"], outline=C["ink"],
                            width=5)
        d.arc([mx + 22, top - 76, mx + 70, top - 30], 270, 90, fill=C["ink"], width=8)
        for i in range(3):
            ph = (t * 1.5 + i * 0.33) % 1
            sx = mx - 20 + i * 20
            d.line([(sx + 6 * math.sin(ph * 6), top - 110 - ph * 70), (sx, top - 104 - ph * 40)],
                   fill=(180, 170, 160), width=5)
