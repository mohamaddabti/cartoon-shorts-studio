"""
characters.py - the cartoon cast (drawn with code, no AI images).

Every character has the same simple flat style so the channel is recognisable:
"me" is the recurring main character (blue shirt + lanyard). The mouth opens with the
loudness of YOUR recording, so they really look like they are talking.

Moods: normal, happy, dead, shocked, annoyed, smug, sad, angry, nervous
"""
from functools import lru_cache

from PIL import Image, ImageDraw

from gfx.style import C, SS

SKIN = [(236, 190, 146), (214, 160, 112), (186, 128, 88), (150, 98, 64), (244, 208, 172)]

LOOKS = {
    "me":       dict(label="ME", shirt=(86, 140, 232), skin=SKIN[1], hair=(52, 36, 28), style="short",
                     acc=("collar", "lanyard")),
    "me_casual": dict(label="ME", shirt=(86, 140, 232), skin=SKIN[1], hair=(52, 36, 28), style="short",
                      acc=("hoodie",)),                    # "me" outside the office (no work lanyard)
    "boss":     dict(label="BOSS", shirt=(72, 76, 94), skin=SKIN[4], hair=(150, 150, 156), style="receding",
                     acc=("collar", "lapels", "tie"), tie=(222, 64, 60)),
    "coworker": dict(label="COWORKER", shirt=(52, 182, 120), skin=SKIN[2], hair=(36, 30, 30), style="curly",
                     acc=("glasses",)),
    "hr":       dict(label="HR", shirt=(146, 104, 240), skin=SKIN[0], hair=(150, 88, 48), style="bun",
                     acc=("badge",)),
    "mom":      dict(label="MOM", shirt=(240, 120, 146), skin=SKIN[1], hair=(84, 56, 40), style="bun",
                     acc=("cardigan",)),
    "friend":   dict(label="FRIEND", shirt=(255, 150, 52), skin=SKIN[3], hair=(30, 26, 26), style="cap",
                     cap=(48, 52, 76)),
    "client":   dict(label="CLIENT", shirt=(44, 62, 104), skin=SKIN[2], hair=(30, 26, 26), style="short",
                     acc=("collar", "lapels", "tie"), tie=(80, 150, 240)),
    "wife":     dict(label="WIFE", shirt=(30, 176, 164), skin=SKIN[0], hair=(74, 44, 32), style="long"),
    "dad":      dict(label="DAD", shirt=(116, 146, 104), skin=SKIN[1], hair=(176, 176, 182), style="receding",
                     acc=("collar", "glasses", "mustache")),
    "landlord": dict(label="LANDLORD", shirt=(132, 96, 64), skin=SKIN[4], hair=(70, 66, 64), style="receding",
                     acc=("collar", "beard")),
    "cashier":  dict(label="CASHIER", shirt=(226, 72, 72), skin=SKIN[3], hair=(30, 26, 26), style="cap",
                     cap=(196, 40, 40), acc=("apron", "badge")),
    "roommate": dict(label="ROOMMATE", shirt=(150, 96, 204), skin=SKIN[0], hair=(228, 186, 92), style="beanie",
                     cap=(36, 158, 146), acc=("hoodie",)),
    "date":     dict(label="DATE", shirt=(232, 96, 124), skin=SKIN[2], hair=(44, 30, 30), style="long",
                     acc=("earrings",)),
}

# speakers without a body (they still get their own name tag color)
TAG_COLORS = {"me": C["blue"], "boss": C["coral"], "coworker": C["green"], "hr": C["purple"], "mom": C["pink"],
              "friend": C["orange"], "client": C["teal"], "wife": C["teal"], "narrator": C["ink"],
              "dad": C["green2"], "landlord": C["orange"], "cashier": C["coral"], "roommate": C["purple"],
              "date": C["pink"], "brain": C["pink"],
              "bank": C["green2"]}
LABELS = {"narrator": "", "bank": "BANK", "brain": "BRAIN"}

BASE_W, BASE_H = 360, 600          # drawing units


def has_body(who):
    return who in LOOKS


def label(who):
    if who in LOOKS:
        return LOOKS[who]["label"]
    return LABELS.get(who, who.upper())


def tag_color(who):
    return TAG_COLORS.get(who, C["ink"])


def _darker(c, k=0.75):
    return tuple(int(v * k) for v in c)


@lru_cache(maxsize=600)
def draw(who, height=560, mood="normal", mouth=0, blink=False):
    """-> RGBA image of the character (bust, cut at the bottom). mouth: 0..4 (how open)."""
    lk = LOOKS.get(who, LOOKS["me"])
    u = height / BASE_H * SS
    im = Image.new("RGBA", (int(BASE_W * u), int(BASE_H * u)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink, ow = C["ink"], max(2, int(6 * u))

    def P(*xy):
        return [v * u for v in xy]

    skin, shirt, hair = lk["skin"], lk["shirt"], lk["hair"]
    style, acc = lk["style"], lk.get("acc", ())

    # long hair goes behind everything
    if style == "long":
        d.rounded_rectangle(P(48, 120, 312, 430), radius=90 * u, fill=hair, outline=ink, width=ow)

    # body
    d.rounded_rectangle(P(40, 352, 320, 680), radius=90 * u, fill=shirt, outline=ink, width=ow)
    if "hoodie" in acc:                                  # hood behind the neck + strings
        d.rounded_rectangle(P(96, 330, 264, 400), radius=34 * u, fill=_darker(shirt, 0.85), outline=ink, width=ow)
        for x in (160, 200):
            d.line(P(x, 380, x - 4, 470), fill=(250, 250, 252), width=int(7 * u))
    if "apron" in acc:
        d.rounded_rectangle(P(100, 420, 260, 680), radius=24 * u, fill=(46, 52, 70), outline=ink, width=ow)
        d.line(P(120, 422, 150, 362), fill=(46, 52, 70), width=int(12 * u))
        d.line(P(240, 422, 210, 362), fill=(46, 52, 70), width=int(12 * u))
    if "cardigan" in acc:
        d.rounded_rectangle(P(150, 360, 210, 680), radius=10 * u, fill=(250, 244, 236), outline=ink, width=ow)
    if "lapels" in acc:
        d.polygon(P(180, 470, 128, 362, 104, 420), fill=_darker(shirt), outline=ink, width=ow)
        d.polygon(P(180, 470, 232, 362, 256, 420), fill=_darker(shirt), outline=ink, width=ow)
    # neck
    d.rounded_rectangle(P(150, 300, 210, 372), radius=16 * u, fill=skin, outline=ink, width=ow)
    if "collar" in acc:
        d.polygon(P(146, 352, 180, 398, 132, 408), fill=(250, 250, 252), outline=ink, width=ow)
        d.polygon(P(214, 352, 180, 398, 228, 408), fill=(250, 250, 252), outline=ink, width=ow)
    if "tie" in acc:
        tie = lk.get("tie", C["coral"])
        d.polygon(P(170, 396, 190, 396, 196, 412, 164, 412), fill=tie, outline=ink, width=ow)
        d.polygon(P(166, 412, 194, 412, 204, 540, 180, 566, 156, 540), fill=tie, outline=ink, width=ow)
    if "lanyard" in acc:
        d.line(P(150, 366, 172, 470), fill=(230, 60, 60), width=int(8 * u))
        d.line(P(210, 366, 188, 470), fill=(230, 60, 60), width=int(8 * u))
        d.rounded_rectangle(P(150, 466, 210, 540), radius=8 * u, fill=(255, 255, 255), outline=ink, width=ow)
        d.rectangle(P(160, 478, 200, 498), fill=(180, 200, 230))
        d.line(P(160, 512, 200, 512), fill=ink, width=int(4 * u))
        d.line(P(160, 524, 190, 524), fill=ink, width=int(4 * u))
    if "badge" in acc:
        d.rounded_rectangle(P(222, 430, 270, 490), radius=8 * u, fill=(255, 255, 255), outline=ink, width=ow)
        d.line(P(232, 450, 260, 450), fill=ink, width=int(4 * u))
        d.line(P(232, 464, 252, 464), fill=ink, width=int(4 * u))

    # ears + head
    for ex in (62, 298):
        d.ellipse(P(ex - 24, 182, ex + 24, 238), fill=skin, outline=ink, width=ow)
    d.ellipse(P(58, 62, 302, 318), fill=skin, outline=ink, width=ow)

    # hair
    if style in ("short", "long", "curly"):
        d.chord(P(52, 48, 308, 260), 180, 360, fill=hair, outline=ink, width=ow)
        d.polygon(P(70, 150, 120, 150, 84, 196), fill=hair)
        if style == "curly":
            for cx in range(78, 300, 36):
                d.ellipse(P(cx - 26, 40, cx + 26, 92), fill=hair, outline=ink, width=ow)
            d.chord(P(56, 56, 304, 250), 180, 360, fill=hair)
        if style == "long":
            d.rectangle(P(60, 150, 92, 300), fill=hair)
            d.rectangle(P(268, 150, 300, 300), fill=hair)
    elif style == "receding":
        d.chord(P(60, 60, 300, 200), 200, 340, fill=hair, outline=ink, width=ow)
        d.ellipse(P(56, 120, 96, 200), fill=hair, outline=ink, width=ow)
        d.ellipse(P(264, 120, 304, 200), fill=hair, outline=ink, width=ow)
    elif style == "bun":
        d.ellipse(P(130, 4, 230, 96), fill=hair, outline=ink, width=ow)
        d.chord(P(52, 48, 308, 260), 180, 360, fill=hair, outline=ink, width=ow)
    elif style == "beanie":
        cap = lk.get("cap", (50, 50, 70))
        d.chord(P(60, 110, 300, 230), 180, 360, fill=hair)              # hair peeking out
        d.chord(P(54, 22, 306, 250), 180, 360, fill=cap, outline=ink, width=ow)
        d.rounded_rectangle(P(48, 112, 312, 150), radius=16 * u, fill=_darker(cap), outline=ink, width=ow)
        d.ellipse(P(156, 0, 204, 44), fill=cap, outline=ink, width=ow)
    elif style == "cap":
        cap = lk.get("cap", (50, 50, 70))
        d.chord(P(52, 40, 308, 250), 180, 360, fill=cap, outline=ink, width=ow)
        d.rounded_rectangle(P(150, 132, 330, 160), radius=14 * u, fill=cap, outline=ink, width=ow)

    if "beard" in acc:                                   # under the face, so the mouth stays visible
        d.chord(P(70, 150, 290, 330), 0, 180, fill=hair, outline=ink, width=ow)
        d.ellipse(P(120, 240, 240, 300), fill=skin)
    if "earrings" in acc:
        for ex in (62, 298):
            d.ellipse(P(ex - 9, 236, ex + 9, 254), fill=C["yellow"], outline=ink, width=int(3 * u))

    _face(d, u, ink, ow, skin, mood, mouth, blink)

    if "mustache" in acc:
        d.chord(P(132, 236, 228, 262), 180, 360, fill=hair, outline=ink, width=int(4 * u))

    if "glasses" in acc:
        for ex in (132, 228):
            d.ellipse(P(ex - 36, 172, ex + 36, 238), outline=ink, width=int(7 * u))
        d.line(P(168, 200, 192, 200), fill=ink, width=int(7 * u))

    return im.resize((int(BASE_W * height / BASE_H), height), Image.LANCZOS)


def _face(d, u, ink, ow, skin, mood, mouth, blink):
    def P(*xy):
        return [v * u for v in xy]

    lx, rx, ey = 132, 228, 206
    brow_y = 170
    # eyebrows (inner end, outer end offsets)
    tilt = {"angry": (14, -10), "sad": (-14, 6), "annoyed": (8, 0), "shocked": (-16, -16), "nervous": (-10, 4),
            "smug": (0, 0), "dead": (6, 6)}.get(mood, (0, -4))
    bw = int(9 * u)
    d.line(P(lx - 34, brow_y + tilt[1], lx + 26, brow_y + tilt[0]), fill=ink, width=bw)
    if mood == "smug":
        d.line(P(rx - 26, brow_y - 18, rx + 34, brow_y - 26), fill=ink, width=bw)
    else:
        d.line(P(rx - 26, brow_y + tilt[0], rx + 34, brow_y + tilt[1]), fill=ink, width=bw)

    if blink and mood not in ("dead", "happy"):
        for ex in (lx, rx):
            d.line(P(ex - 18, ey, ex + 18, ey), fill=ink, width=int(7 * u))
    elif mood == "happy":
        for ex in (lx, rx):
            d.arc(P(ex - 20, ey - 14, ex + 20, ey + 18), 200, 340, fill=ink, width=int(8 * u))
    elif mood == "dead":
        for ex in (lx, rx):
            d.line(P(ex - 20, ey, ex + 20, ey), fill=ink, width=int(8 * u))
            d.arc(P(ex - 20, ey + 4, ex + 20, ey + 26), 20, 160, fill=(170, 120, 100), width=int(5 * u))
    elif mood == "shocked":
        for ex in (lx, rx):
            d.ellipse(P(ex - 27, ey - 27, ex + 27, ey + 27), fill=(255, 255, 255), outline=ink, width=ow)
            d.ellipse(P(ex - 8, ey - 8, ex + 8, ey + 8), fill=ink)
    else:
        r = 10 if mood == "nervous" else 14
        for ex in (lx, rx):
            d.ellipse(P(ex - r, ey - r, ex + r, ey + r), fill=ink)
            d.ellipse(P(ex - r * 0.2, ey - r * 0.7, ex + r * 0.35, ey - r * 0.15), fill=(255, 255, 255))
        lids = {"annoyed": (lx, rx), "smug": (lx,)}.get(mood, ())
        for ex in lids:
            d.rectangle(P(ex - 22, ey - 24, ex + 22, ey - 1), fill=skin)
            d.line(P(ex - 22, ey - 1, ex + 22, ey - 1), fill=ink, width=int(7 * u))

    if mood == "nervous":
        d.polygon(P(292, 120, 280, 150, 304, 150), fill=(120, 190, 255))
        d.ellipse(P(278, 140, 306, 168), fill=(120, 190, 255))
    if mood in ("happy", "smug"):
        for cx in (98, 262):
            d.ellipse(P(cx - 20, 236, cx + 20, 256), fill=(250, 140, 130))
    if mood == "angry":
        d.ellipse(P(78, 232, 118, 256), fill=(240, 110, 100))
        d.ellipse(P(242, 232, 282, 256), fill=(240, 110, 100))

    # mouth
    mx, my = 180, 264
    if mouth > 0:
        h = 10 + mouth * 11
        wdt = 30 + mouth * 3
        d.rounded_rectangle(P(mx - wdt, my - h / 2, mx + wdt, my + h / 2), radius=h * u / 2.2, fill=(90, 28, 36),
                            outline=ink, width=ow)
        if mouth >= 2:
            d.chord(P(mx - wdt * 0.6, my, mx + wdt * 0.6, my + h / 2 + 2), 180, 360, fill=(236, 110, 120))
    elif mood in ("happy", "smug"):
        d.arc(P(mx - 34, my - 26, mx + 34, my + 14), 20, 160, fill=ink, width=int(8 * u))
    elif mood in ("sad", "angry"):
        d.arc(P(mx - 30, my - 4, mx + 30, my + 30), 200, 340, fill=ink, width=int(8 * u))
    elif mood == "shocked":
        d.ellipse(P(mx - 14, my - 16, mx + 14, my + 16), fill=(90, 28, 36), outline=ink, width=ow)
    elif mood == "nervous":
        pts = [(mx - 30 + i * 10, my + (6 if i % 2 else -2)) for i in range(7)]
        d.line([(x * u, y * u) for x, y in pts], fill=ink, width=int(7 * u), joint="curve")
    elif mood in ("dead", "annoyed"):
        d.line(P(mx - 26, my, mx + 26, my), fill=ink, width=int(8 * u))
    else:
        d.arc(P(mx - 26, my - 16, mx + 26, my + 8), 25, 155, fill=ink, width=int(8 * u))
