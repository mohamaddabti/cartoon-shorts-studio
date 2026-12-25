"""
style.py - colors, fonts, text helpers and the background (a warm "office notebook" look).
"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"
W, H = 1080, 1920                     # vertical Shorts
SS = 2                                # pieces are drawn 2x and shrunk -> smooth edges

C = {
    "bg": (247, 241, 230), "bg2": (236, 226, 210), "grid": (229, 219, 202),
    "card": (255, 255, 255), "card2": (242, 244, 248), "line": (220, 222, 230),
    "ink": (30, 32, 42), "muted": (122, 122, 136), "white": (255, 255, 255),
    "blue": (56, 128, 246), "blue2": (30, 86, 190), "coral": (255, 92, 84), "coral2": (190, 48, 44),
    "yellow": (255, 204, 52), "green": (46, 196, 118), "green2": (22, 120, 70),
    "purple": (140, 96, 246), "orange": (255, 146, 48), "teal": (28, 184, 170), "pink": (246, 110, 170),
}


@lru_cache(maxsize=128)
def font(size, kind="bold"):
    name = {"black": "Poppins-ExtraBold", "bold": "Poppins-Bold", "semi": "Poppins-SemiBold",
            "medium": "Poppins-Medium"}[kind]
    return ImageFont.truetype(str(FONT_DIR / f"{name}.ttf"), int(size))


def text_w(text, size, kind="bold"):
    return font(size, kind).getlength(text)


def wrap(text, size, max_w, kind="bold"):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(trial, size, kind) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit(text, max_w, max_lines, big, small, kind="bold", step=4):
    """Biggest size where the text fits in max_lines lines of max_w."""
    size = big
    while size > small:
        lines = wrap(text, size, max_w, kind)
        if len(lines) <= max_lines and all(text_w(l, size, kind) <= max_w for l in lines):
            return size, lines
        size -= step
    return small, wrap(text, small, max_w, kind)


@lru_cache(maxsize=256)
def text_block(text, max_w, max_lines, big, small, color, kind="bold", align="center", lh=1.14,
               stroke=0, stroke_color=None, highlight=None):
    """Wrapped text as a tight RGBA image. highlight: tuple of lowercase words drawn in yellow."""
    size, lines = fit(text, max_w, max_lines, big, small, kind)
    f = font(size * SS, kind)
    line_h = size * lh
    widths = [text_w(l, size, kind) for l in lines]
    bw = int(max(widths or [1]) + stroke * 2 + 8)
    bh = int(line_h * len(lines) + size * 0.25 + stroke * 2)
    im = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sc = stroke_color or C["ink"]
    y = stroke + line_h / 2 + size * 0.06
    for line, lw in zip(lines, widths):
        x = {"center": bw / 2 - lw / 2, "left": stroke + 4, "right": bw - lw - stroke - 4}[align]
        for word in line.split(" "):
            key = word.strip(".,!?:;\"'()").lower()
            col = C["yellow"] if highlight and key in highlight else color
            d.text((x * SS, y * SS), word, font=f, fill=col, anchor="lm", stroke_width=stroke * SS, stroke_fill=sc)
            x += text_w(word + " ", size, kind)
        y += line_h
    return im.resize((bw, bh), Image.LANCZOS)


def rounded(w, h, r, fill, outline=None, width=0, shadow=True):
    """A rounded card with a soft shadow, as RGBA (shadow adds 24px around)."""
    pad = 24 if shadow else 0
    w, h = int(w), int(h)
    im = Image.new("RGBA", ((w + pad * 2) * SS, (h + pad * 2) * SS), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([pad * SS, (pad + 10) * SS, (pad + w) * SS, (pad + h + 10) * SS],
                                             radius=r * SS, fill=(60, 40, 20, 70))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(14 * SS)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([pad * SS, pad * SS, (pad + w) * SS, (pad + h) * SS], radius=r * SS, fill=fill,
                        outline=outline, width=width * SS if outline else 0)
    return im.resize((w + pad * 2, h + pad * 2), Image.LANCZOS)


@lru_cache(maxsize=64)
def pill(text, size, fg, bg, padx=26, pady=12, kind="bold"):
    tw = text_w(text, size, kind)
    w, h = int(tw + padx * 2), int(size * 1.3 + pady * 2)
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=h * SS // 2, fill=bg)
    d.text((w * SS / 2, h * SS / 2 + size * 0.06 * SS), text, font=font(size * SS, kind), fill=fg, anchor="mm")
    return im.resize((w, h), Image.LANCZOS)


@lru_cache(maxsize=2)
def background():
    """Warm paper gradient + a faint notebook dot grid + soft light in the middle."""
    img = Image.new("RGB", (W, H), C["bg"])
    d = ImageDraw.Draw(img)
    top, bot = C["bg"], C["bg2"]
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * k) for i in range(3)))
    step = 54
    for gy in range(step // 2, H, step):
        for gx in range(step // 2, W, step):
            d.ellipse([gx - 3, gy - 3, gx + 3, gy + 3], fill=C["grid"])
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    for k in range(30, 0, -1):
        r = 820 * k / 30
        gd.ellipse([W / 2 - r, 780 - r * 1.15, W / 2 + r, 780 + r * 1.15], fill=int(70 * (1 - k / 30)))
    return Image.composite(Image.new("RGB", (W, H), (255, 252, 246)), img, glow).convert("RGBA")


def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def back_out(t, s=1.7):
    t = max(0.0, min(1.0, t)) - 1
    return t * t * ((s + 1) * t + s) + 1


def with_alpha(im, a):
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a))))
    return im


def scaled(im, k):
    if abs(k - 1) < 0.01:
        return im
    return im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.BILINEAR)


def paste(frame, im, x, y):
    """alpha_composite that also works when the piece is partly off screen."""
    x, y = int(x), int(y)
    l, t = max(0, -x), max(0, -y)
    r, b = min(im.width, frame.width - x), min(im.height, frame.height - y)
    if r <= l or b <= t:
        return
    if (l, t, r, b) != (0, 0, im.width, im.height):
        im = im.crop((l, t, r, b))
    frame.alpha_composite(im, (x + l, y + t))


def paste_center(frame, im, cx, cy):
    paste(frame, im, cx - im.width / 2, cy - im.height / 2)
