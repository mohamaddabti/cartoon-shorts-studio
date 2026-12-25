"""
thumbnail.py - a click-worthy thumbnail for every Short:
  huge title words (one word in yellow) + the characters with big reactions + the skit's stamp,
  in the office. Vertical 1080x1920 (Shorts / TikTok / Instagram cover).
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

from config import CHANNEL_HANDLE
from gfx import characters as chars
from gfx import office
from gfx import places
from gfx.scenes import mark
from gfx.style import C, H, W, font, text_block

MOODS = {"shocked", "dead", "angry", "nervous", "smug", "sad", "annoyed", "happy"}


def _info(script):
    pkg = script.get("package") or {}
    text = (pkg.get("cover_text") or script.get("title") or "").strip().upper()
    word = (pkg.get("thumb_word") or "").strip().upper()
    mood = pkg.get("thumb_mood") if pkg.get("thumb_mood") in MOODS else "shocked"
    cast = []
    for scn in script["scenes"]:
        for c in (scn.get("cast") or []) + [ln.get("who") for ln in scn["lines"]]:
            if c and chars.has_body(c) and c not in cast:
                cast.append(c)
    other = next((c for c in cast if c != "me"), None)
    stamp = next((scn.get("stamp") for scn in script["scenes"] if scn.get("stamp")), None)
    other_mood = "happy" if other in ("boss", "client", "hr") else "smug"
    evening = any(scn.get("_evening") for scn in script["scenes"])
    return text, word, mood, other, other_mood, stamp, evening


# burst colors behind "me": a different pair per video, so covers don't all look the same
BURSTS = [((255, 214, 64), (255, 236, 160)), ((120, 196, 255), (196, 228, 255)), ((255, 140, 120), (255, 200, 186)),
          ((140, 220, 160), (204, 242, 212)), ((196, 160, 255), (228, 212, 255)), ((255, 176, 90), (255, 220, 170))]


def _place(script):
    return places.norm(script.get("place") or next((s.get("place") for s in script["scenes"] if s.get("place")),
                                                    "office"))


def _stamp(text, size):
    text = text.upper()
    tw = font(size, "black").getlength(text)
    w_, h_ = int(tw + size * 1.2), int(size * 1.55)
    im = Image.new("RGBA", (w_ * 2, h_ * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w_ * 2 - 8, h_ * 2 - 8], radius=size // 2, fill=(255, 255, 255, 235),
                        outline=C["coral"], width=size // 4)
    d.text((w_, h_ + size * 0.12), text, font=font(size * 2, "black"), fill=C["coral"], anchor="mm")
    return im.resize((w_, h_), Image.LANCZOS).rotate(-9, expand=True, resample=Image.BICUBIC)


def _title(text, word, max_w, lines, big, small):
    hl = tuple(w.strip(".,!?:;\"'()").lower() for w in word.split()) if word else None
    return text_block(text, max_w, lines, big, small, C["white"], "black", stroke=max(8, big // 12),
                      stroke_color=C["ink"], highlight=hl)


def _arrow(d, x0, y0, x1, y1, width=26, color=None):
    color = color or C["coral"]
    ang = math.atan2(y1 - y0, x1 - x0)
    d.line([(x0, y0), (x1 - math.cos(ang) * width * 1.6, y1 - math.sin(ang) * width * 1.6)], fill=C["ink"],
           width=width + 12)
    d.line([(x0, y0), (x1 - math.cos(ang) * width * 1.6, y1 - math.sin(ang) * width * 1.6)], fill=color,
           width=width)
    hx, hy = x1, y1
    pts = [(hx, hy), (hx - math.cos(ang - 0.5) * width * 3, hy - math.sin(ang - 0.5) * width * 3),
           (hx - math.cos(ang + 0.5) * width * 3, hy - math.sin(ang + 0.5) * width * 3)]
    d.polygon(pts, fill=color, outline=C["ink"], width=6)


def vertical(script):
    text, word, mood, other, other_mood, stamp, evening = _info(script)
    place = _place(script)
    bg = places.background(place, evening).copy()
    bg = bg.resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS).crop((60, 120, 60 + W, 120 + H))
    img = ImageEnhance.Brightness(bg.convert("RGB")).enhance(0.92).convert("RGBA")
    d = ImageDraw.Draw(img)
    # a burst of color behind the main character
    cx, cy = (330 if other else W / 2), 1150
    for i in range(18):
        a0 = i * 20
        burst = BURSTS[script.get("burst", sum(map(ord, script.get("topic", ""))) if place != "office" else 0)
                       % len(BURSTS)]
        d.pieslice([cx - 1400, cy - 1400, cx + 1400, cy + 1400], a0, a0 + 10, fill=burst[0] if i % 2 else burst[1])
        # dark band behind the title (+ the stamp under it) so it reads on any background
    t = _title(text, word, 1000, 3, 200, 90)
    st = _stamp(stamp, 70) if stamp else None
    if st is not None and st.width > 900:
        st = st.resize((900, int(st.height * 900 / st.width)), Image.LANCZOS)
    band_h = t.height + 110 + (st.height - 10 if st is not None else 0)
    img.alpha_composite(Image.new("RGBA", (W, band_h), (20, 22, 32, 215)), (0, 170))
    size = 940 if other else 1060
    bottom = 1880
    me = chars.draw("me" if place == "office" else "me_casual", size, mood, 3 if mood in ("shocked", "angry") else 0,
                    False)
    if other:
        o = chars.draw(other, 840, other_mood, 2, False)
        img.alpha_composite(o, (int(W - o.width + 60), bottom - 20 - o.height))
    img.alpha_composite(me, (int(cx - me.width / 2), bottom - me.height))
    mk = mark(mood)
    if mk is not None:
        m = mk.resize((240, 240), Image.LANCZOS)
        img.alpha_composite(m, (int(cx + size * 0.17), int(bottom - me.height + size * 0.04)))
    img.alpha_composite(t, (int(W / 2 - t.width / 2), 170 + 50))
    if st is not None:
        img.alpha_composite(st, (int(W / 2 - st.width / 2), 170 + 50 + t.height - 20))
    d = ImageDraw.Draw(img)
    if CHANNEL_HANDLE:
        d.text((W / 2, 110), CHANNEL_HANDLE, font=font(44, "black"), fill=C["white"], anchor="mm",
               stroke_width=6, stroke_fill=C["ink"])
    return img.convert("RGB")


def wide(script):
    text, word, mood, other, other_mood, stamp, evening = _info(script)
    tw_, th_ = 1280, 720
    bg = office.background(evening).crop((0, 380, W, 380 + int(W * th_ / tw_))).resize((tw_, th_), Image.LANCZOS)
    img = bg.convert("RGBA")
    d = ImageDraw.Draw(img)
    cx, cy = 980, 520
    for i in range(18):
        a0 = i * 20
        d.pieslice([cx - 1200, cy - 1200, cx + 1200, cy + 1200], a0, a0 + 10,
                   fill=(255, 214, 64) if i % 2 else (255, 236, 160))
    panel = Image.new("RGBA", (680, th_), (20, 22, 32, 225))
    img.alpha_composite(panel, (0, 0))
    me = chars.draw("me", 700, mood, 3 if mood in ("shocked", "angry") else 0, False)
    img.alpha_composite(me, (int(cx - me.width / 2), th_ + 40 - me.height))
    mk = mark(mood)
    if mk is not None:
        img.alpha_composite(mk.resize((170, 170), Image.LANCZOS), (int(cx + 110), int(th_ + 40 - me.height)))
    t = _title(text, word, 620, 4, 120, 56)
    img.alpha_composite(t, (int(340 - t.width / 2), int(th_ / 2 - t.height / 2)))
    if stamp:
        st = _stamp(stamp, 44)
        if st.width > 600:
            st = st.resize((600, int(st.height * 600 / st.width)), Image.LANCZOS)
        img.alpha_composite(st, (int(340 - st.width / 2), int(th_ / 2 + t.height / 2 + 10)))
    return img.convert("RGB")


def save_jpeg(im, out: Path, max_bytes=1_900_000):
    q = 92
    while True:
        im.save(out, "JPEG", quality=q, optimize=True)
        if out.stat().st_size <= max_bytes or q <= 60:
            return out
        q -= 6


def make_thumbnail(script, out: Path):
    out = Path(out)
    save_jpeg(vertical(script), out)
    return out
