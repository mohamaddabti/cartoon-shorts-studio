"""
places.py - where a skit happens. The office (office.py) is the default; these give every video
its own world so the channel never looks like the same clip twice:

  home      living room: couch, lamp, framed picture, window with curtains
  kitchen   tiles, cabinets, fridge with magnets, a counter in front
  store     grocery shelves full of products, aisle sign, checkout counter in front
  car       inside the car: windshield with the road, dashboard + steering wheel in front
  cafe      brick wall, chalkboard menu with prices, hanging lamps, counter in front
  bedroom   night: dark wall, moon in the window, glowing lamp, blanket in front
  restaurant warm wall, framed art, hanging lamps, a table with plates in front

background(place, evening) is the wall behind the characters; front(...) draws the piece of
furniture in front of them (the office desk's job for the other places).
"""
import math
import random
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter

from gfx import office
from gfx.style import C, H, W, font, rounded, text_block

PLACES = ("office", "home", "kitchen", "store", "car", "cafe", "bedroom", "restaurant")
FRONT_TOP = office.DESK_TOP
INK = C["ink"]


def norm(place):
    place = str(place or "office").strip().lower()
    return place if place in PLACES else "office"


CLOCK_XY = {"home": (780, 770), "kitchen": (880, 860)}       # where the wall clock hangs (office: office.py)


def has_clock(place):
    """Wall clock only where a wall clock makes sense."""
    return norm(place) in ("office", "home", "kitchen")


def is_night(place):
    return norm(place) == "bedroom"


# ---- small drawing helpers ---------------------------------------------------------------
def _stripes(d, col, col2, step=90, w=44):
    for x in range(0, W, step):
        d.rectangle([x, 0, x + w, H], fill=col2)


def _window(img, box, evening, curtains=None, night=False):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img)
    if night:
        sky = Image.new("RGB", (x1 - x0, y1 - y0), (28, 36, 74))
        sd = ImageDraw.Draw(sky)
        rnd = random.Random(5)
        for _ in range(26):
            sx, sy = rnd.randint(6, sky.width - 6), rnd.randint(6, sky.height - 6)
            sd.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(240, 236, 200))
        sd.ellipse([sky.width - 150, 40, sky.width - 50, 140], fill=(250, 240, 196))
        sd.ellipse([sky.width - 128, 30, sky.width - 32, 126], fill=(28, 36, 74))     # crescent
    else:
        sky = office._sky(x1 - x0, y1 - y0, evening)
        sd = ImageDraw.Draw(sky)
        sd.ellipse([40, sky.height - 150, 240, sky.height + 40], fill=(120, 190, 120))   # trees
        sd.ellipse([180, sky.height - 120, 380, sky.height + 60], fill=(98, 170, 104))
    img.paste(sky, (x0, y0))
    d.rectangle([x0, y0, x1, y1], outline=(250, 250, 252), width=16)
    d.rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], outline=INK, width=5)
    d.line([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], fill=(250, 250, 252), width=10)
    if curtains:
        for cx0, cx1 in ((x0 - 50, x0 + 40), (x1 - 40, x1 + 50)):
            d.rounded_rectangle([cx0, y0 - 40, cx1, y1 + 60], radius=18, fill=curtains, outline=INK, width=4)
            for k in range(1, 3):
                xx = cx0 + (cx1 - cx0) * k / 3
                d.line([(xx, y0 - 30), (xx, y1 + 50)], fill=tuple(int(v * 0.85) for v in curtains), width=4)
        d.rectangle([x0 - 70, y0 - 54, x1 + 70, y0 - 40], fill=(120, 86, 60), outline=INK, width=3)


def _frame_art(d, box, colors):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(250, 246, 238), outline=INK, width=5)
    d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], fill=colors[0])
    d.polygon([(x0 + 14, y1 - 14), ((x0 + x1) / 2 - 20, y0 + (y1 - y0) * 0.45), (x1 - 14, y1 - 14)], fill=colors[1])
    d.ellipse([x1 - 70, y0 + 26, x1 - 34, y0 + 62], fill=C["yellow"])


def _lamp_hanging(d, x, y, col, glow=True):
    d.line([(x, 0), (x, y)], fill=INK, width=4)
    d.chord([x - 70, y - 10, x + 70, y + 110], 180, 360, fill=col, outline=INK, width=5)
    if glow:
        d.ellipse([x - 22, y + 36, x + 22, y + 70], fill=(255, 236, 160))


def _floor(d, y, col, line=True):
    d.rectangle([0, y, W, H], fill=col)
    if line:
        d.line([(0, y), (W, y)], fill=INK, width=5)


# ---- the places ----------------------------------------------------------------------------
def _home(evening):
    img = Image.new("RGB", (W, H), (240, 224, 200))
    d = ImageDraw.Draw(img)
    for y in range(300, 1150, 120):                               # soft wallpaper pattern
        for x in range(30 + (60 if (y // 120) % 2 else 0), W, 120):
            d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(230, 210, 182))
    _window(img, (90, 520, 430, 900), evening, curtains=(230, 120, 96))
    _frame_art(d, (640, 430, 900, 640), [(150, 196, 230), (90, 150, 110)])
    # floor lamp on the right
    d.line([(980, 560), (980, 1150)], fill=INK, width=8)
    d.polygon([(900, 560), (1060, 560), (1030, 450), (930, 450)], fill=(255, 214, 120), outline=INK)
    if evening:
        d.ellipse([890, 540, 1070, 620], fill=(255, 236, 170))
    # couch behind the characters
    d.rounded_rectangle([20, 900, W - 20, 1160], radius=60, fill=(92, 120, 170), outline=INK, width=6)
    for x0 in (60, 380, 700):
        d.rounded_rectangle([x0, 930, x0 + 300, 1080], radius=36, fill=(110, 140, 192), outline=INK, width=4)
    _floor(d, 1150, (186, 140, 104))
    return img


def _kitchen(evening):
    img = Image.new("RGB", (W, H), (246, 246, 242))
    d = ImageDraw.Draw(img)
    for y in range(520, 1150, 70):                                # tiles
        d.line([(0, y), (W, y)], fill=(216, 222, 226), width=3)
    for x in range(0, W, 70):
        d.line([(x, 520), (x, 1150)], fill=(216, 222, 226), width=3)
    # upper cabinets
    d.rectangle([0, 280, W, 500], fill=(140, 190, 176), outline=INK, width=5)
    for x0 in range(20, W, 270):
        d.rounded_rectangle([x0, 300, x0 + 250, 480], radius=12, outline=(100, 150, 136), width=5)
        d.rounded_rectangle([x0 + 110, 440, x0 + 140, 452], radius=5, fill=(90, 96, 110))
    _window(img, (420, 560, 700, 820), evening)
    # fridge on the left
    d.rounded_rectangle([30, 520, 330, 1160], radius=26, fill=(232, 236, 240), outline=INK, width=6)
    d.line([(30, 760), (330, 760)], fill=INK, width=5)
    for y0, y1 in ((600, 700), (800, 940)):
        d.rounded_rectangle([290, y0, 306, y1], radius=6, fill=(150, 156, 170))
    for (mx, my, col) in ((90, 580, C["coral"]), (170, 620, C["yellow"]), (110, 840, C["blue"]),
                          (200, 880, C["green"])):
        d.rounded_rectangle([mx, my, mx + 54, my + 54], radius=10, fill=col, outline=INK, width=3)
    d.rectangle([150, 960, 250, 1050], fill=(255, 255, 255), outline=INK, width=3)     # a note on the fridge
    for k in range(3):
        d.line([(162, 980 + k * 22), (238, 980 + k * 22)], fill=(150, 150, 160), width=4)
    # shelf with jars on the right
    d.rectangle([760, 660, W - 30, 676], fill=(176, 122, 80), outline=INK, width=4)
    for i, col in enumerate((C["orange"], C["coral"], C["green"])):
        x = 790 + i * 92
        d.rounded_rectangle([x, 560, x + 70, 660], radius=14, fill=(250, 250, 250), outline=INK, width=4)
        d.rectangle([x + 10, 600, x + 60, 650], fill=col)
    _floor(d, 1150, (214, 200, 180))
    return img


PRODUCT_COLORS = [C["coral"], C["blue"], C["yellow"], C["green"], C["purple"], C["orange"], C["teal"], C["pink"],
                  (250, 250, 250)]


def _store(evening):
    img = Image.new("RGB", (W, H), (236, 240, 236))
    d = ImageDraw.Draw(img)
    rnd = random.Random(9)
    # ceiling lights
    for x in (180, 540, 900):
        d.rounded_rectangle([x - 120, 290, x + 120, 316], radius=10, fill=(255, 255, 240), outline=INK, width=3)
    # aisle sign
    d.line([(540, 0), (540, 360)], fill=INK, width=4)
    d.rounded_rectangle([380, 350, 700, 440], radius=16, fill=C["blue"], outline=INK, width=5)
    d.text((540, 396), "AISLE 7", font=font(50, "black"), fill=C["white"], anchor="mm")
    # shelves full of products
    for row, y in enumerate((620, 800, 980)):
        d.rectangle([0, y, W, y + 22], fill=(200, 206, 214), outline=INK, width=4)
        x = 10
        while x < W - 40:
            w_ = rnd.randint(56, 92)
            h_ = rnd.randint(90, 150)
            col = rnd.choice(PRODUCT_COLORS)
            if rnd.random() < 0.35:                               # cans
                d.rounded_rectangle([x, y - h_ + 30, x + w_ - 14, y], radius=14, fill=col, outline=INK, width=3)
                d.rectangle([x + 4, y - h_ + 70, x + w_ - 18, y - h_ + 96], fill=(250, 250, 250))
            else:                                                 # boxes
                d.rectangle([x, y - h_, x + w_, y], fill=col, outline=INK, width=3)
                d.rectangle([x + 10, y - h_ + 18, x + w_ - 10, y - h_ + 46], fill=(250, 250, 250))
            x += w_ + rnd.randint(4, 10)
        for px in range(60, W, 240):                              # price tags
            d.rectangle([px, y + 24, px + 70, y + 54], fill=C["yellow"], outline=INK, width=2)
    _floor(d, 1150, (210, 214, 218))
    for x in range(0, W, 120):
        d.line([(x, 1150), (x - 60, H)], fill=(196, 200, 206), width=3)
    return img


def _car(evening):
    img = Image.new("RGB", (W, H), (52, 56, 70))
    d = ImageDraw.Draw(img)
    # windshield: sky + road
    wx0, wy0, wx1, wy1 = 40, 300, W - 40, 1000
    view = office._sky(wx1 - wx0, wy1 - wy0, evening)
    vd = ImageDraw.Draw(view)
    hz = int(view.height * 0.55)
    vd.rectangle([0, hz, view.width, view.height], fill=(120, 170, 110))
    cx = view.width / 2
    vd.polygon([(cx - 60, hz), (cx + 60, hz), (view.width * 0.95, view.height), (view.width * 0.05, view.height)],
               fill=(90, 94, 106))
    for k in range(6):                                            # lane marks
        a, b = k / 6, (k + 0.5) / 6
        ya, yb = hz + (view.height - hz) * a * a, hz + (view.height - hz) * b * b
        vd.polygon([(cx - 3 - 10 * a, ya), (cx + 3 + 10 * a, ya), (cx + 3 + 14 * b, yb), (cx - 3 - 14 * b, yb)],
                   fill=(250, 230, 120))
    for tx in (120, 260, view.width - 200):                       # trees by the road
        vd.ellipse([tx - 50, hz - 110, tx + 50, hz + 10], fill=(80, 150, 90))
    mask = Image.new("L", view.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, view.width, view.height], radius=80, fill=255)
    img.paste(view, (wx0, wy0), mask)
    d.rounded_rectangle([wx0, wy0, wx1, wy1], radius=80, outline=INK, width=8)
    # rear-view mirror
    d.line([(540, 300), (540, 360)], fill=INK, width=8)
    d.rounded_rectangle([420, 350, 660, 420], radius=24, fill=(70, 74, 90), outline=INK, width=5)
    d.rounded_rectangle([436, 362, 644, 408], radius=18, fill=(170, 196, 226))
    # air freshener
    d.line([(600, 420), (600, 470)], fill=INK, width=3)
    d.polygon([(600, 470), (640, 520), (600, 600), (560, 520)], fill=C["green"], outline=INK)
    return img


def _cafe(evening):
    img = Image.new("RGB", (W, H), (176, 96, 72))
    d = ImageDraw.Draw(img)
    for row, y in enumerate(range(260, 1160, 46)):                # bricks
        off = 0 if row % 2 else 60
        for x in range(-off, W, 120):
            d.rectangle([x + 3, y + 3, x + 117, y + 43], fill=(190, 108, 82))
    # chalkboard menu
    d.rounded_rectangle([90, 440, 640, 900], radius=18, fill=(40, 52, 48), outline=(140, 96, 60), width=16)
    d.text((365, 500), "MENU", font=font(54, "black"), fill=(244, 240, 228), anchor="mm")
    for i, (item, price) in enumerate((("Coffee", "$6"), ("Latte", "$8"), ("Oat milk", "+$2"), ("Muffin", "$7"))):
        y = 590 + i * 74
        d.text((140, y), item, font=font(40, "semi"), fill=(236, 232, 220), anchor="lm")
        d.text((590, y), price, font=font(40, "bold"), fill=(255, 214, 120), anchor="rm")
    for x in (780, 960):
        _lamp_hanging(d, x, 420, (46, 110, 96), glow=True)
    # little plant on a shelf
    d.rectangle([720, 760, W - 30, 776], fill=(120, 80, 54), outline=INK, width=4)
    for i, col in enumerate(((250, 250, 250), (236, 196, 150), (250, 250, 250))):
        x = 750 + i * 100
        d.rounded_rectangle([x, 680, x + 64, 760], radius=10, fill=col, outline=INK, width=4)
        d.arc([x + 44, 696, x + 84, 736], 270, 90, fill=INK, width=5)
    _floor(d, 1150, (120, 84, 62))
    return img


def _bedroom(evening):
    img = Image.new("RGB", (W, H), (58, 66, 110))
    d = ImageDraw.Draw(img)
    _stripes(d, (58, 66, 110), (64, 72, 118))
    _window(img, (560, 420, 980, 820), True, night=True)
    _frame_art(d, (110, 480, 360, 680), [(90, 120, 180), (60, 90, 140)])
    # glowing bedside lamp
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([-120, 640, 420, 1180], fill=(255, 214, 120, 70))
    img = Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(40))).convert("RGB")
    d = ImageDraw.Draw(img)
    d.rectangle([60, 1000, 300, 1160], fill=(120, 84, 62), outline=INK, width=5)                 # nightstand
    d.line([(180, 860), (180, 1000)], fill=INK, width=6)
    d.polygon([(110, 860), (250, 860), (220, 770), (140, 770)], fill=(255, 214, 120), outline=INK)
    # headboard behind the characters
    d.rounded_rectangle([340, 860, W + 40, 1180], radius=50, fill=(150, 104, 80), outline=INK, width=6)
    _floor(d, 1150, (70, 60, 74))
    return img


def _restaurant(evening):
    img = Image.new("RGB", (W, H), (120, 50, 52))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 860, W, 1150], fill=(90, 52, 40))                 # wood panels
    for x in range(0, W, 120):
        d.line([(x, 860), (x, 1150)], fill=(70, 40, 30), width=4)
    d.line([(0, 860), (W, 860)], fill=INK, width=5)
    _frame_art(d, (90, 470, 380, 700), [(236, 180, 120), (170, 90, 60)])
    _frame_art(d, (700, 500, 960, 690), [(160, 200, 220), (80, 130, 120)])
    for x in (270, 540, 810):
        _lamp_hanging(d, x, 340, (230, 170, 70), glow=True)
    _floor(d, 1150, (70, 44, 36))
    return img


_MAKERS = {"home": _home, "kitchen": _kitchen, "store": _store, "car": _car, "cafe": _cafe, "bedroom": _bedroom,
           "restaurant": _restaurant}


@lru_cache(maxsize=32)
def background(place="office", evening=False):
    place = norm(place)
    if place == "office":
        return office.background(evening)
    return _MAKERS[place](evening).convert("RGBA")


@lru_cache(maxsize=32)
def background_soft(place="office", evening=False):
    """Blurred + lighter place, behind cards (chat, email, number, receipt...)."""
    if norm(place) == "office":
        return office.background_soft(evening)
    im = background(place, evening).filter(ImageFilter.GaussianBlur(14))
    veil = Image.new("RGBA", im.size, (250, 247, 240, 120))
    return Image.alpha_composite(im, veil)


# ---- the furniture in front of the characters ------------------------------------------------
def _note(frame, x, y, text, angle=4):
    if not text:
        return
    nt = text_block(text, 300, 2, 40, 26, INK, "black")
    card = rounded(nt.width + 40, nt.height + 24, 10, C["yellow"], outline=INK, width=4, shadow=False)
    card.alpha_composite(nt, (20, 12))
    card = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    frame.alpha_composite(card, (int(x - card.width / 2), int(y - card.height / 2)))


def front(frame, t, place, x_me, note=None):
    """The furniture in front of the characters (the desk's job outside the office)."""
    place = norm(place)
    if place == "office":
        office.desk(frame, t, x_me, note)
        return
    d = ImageDraw.Draw(frame)
    top = FRONT_TOP
    if place == "home":                                            # coffee table with snacks + phone
        d.rounded_rectangle([60, top, W - 60, top + 40], radius=16, fill=(150, 104, 70), outline=INK, width=5)
        d.rectangle([110, top + 40, 150, H], fill=(130, 90, 60))
        d.rectangle([W - 150, top + 40, W - 110, H], fill=(130, 90, 60))
        bx = x_me + 260 if x_me < W / 2 else x_me - 260
        d.chord([bx - 90, top - 70, bx + 90, top + 30], 0, 180, fill=(236, 120, 96), outline=INK, width=5)
        for k in range(4):
            d.ellipse([bx - 60 + k * 30, top - 46, bx - 30 + k * 30, top - 14], fill=(250, 200, 90), outline=INK,
                      width=2)
        d.rounded_rectangle([x_me - 60, top - 14, x_me + 60, top + 4], radius=6, fill=INK)          # phone
        _note(frame, x_me, top + 140, note, angle=-3)
    elif place == "kitchen":                                       # counter with a mug and a pan
        d.rectangle([0, top, W, top + 40], fill=(226, 226, 232), outline=INK, width=5)
        d.rectangle([0, top + 40, W, H], fill=(140, 190, 176))
        for x0 in range(30, W, 270):
            d.rounded_rectangle([x0, top + 70, x0 + 240, top + 320], radius=12, outline=(100, 150, 136), width=5)
        mx = x_me + 260 if x_me < W / 2 else x_me - 260
        d.rounded_rectangle([mx - 40, top - 96, mx + 40, top + 4], radius=12, fill=C["white"], outline=INK, width=5)
        d.arc([mx + 22, top - 76, mx + 70, top - 30], 270, 90, fill=INK, width=8)
        _note(frame, x_me, top + 150, note)
    elif place == "store":                                         # checkout belt + card reader
        d.rectangle([0, top, W, top + 60], fill=(60, 64, 76), outline=INK, width=5)
        for x in range(int(-(t * 120) % 80), W, 80):
            d.line([(x, top + 8), (x, top + 52)], fill=(80, 84, 98), width=6)
        d.rectangle([0, top + 60, W, H], fill=(200, 206, 214))
        d.line([(0, top + 60), (W, top + 60)], fill=INK, width=5)
        rx = x_me + 280 if x_me < W / 2 else x_me - 280
        d.rounded_rectangle([rx - 60, top - 150, rx + 60, top], radius=14, fill=(40, 44, 56), outline=INK, width=4)
        d.rounded_rectangle([rx - 44, top - 132, rx + 44, top - 80], radius=8, fill=(120, 220, 160))
        _note(frame, x_me, top + 180, note)
    elif place == "car":                                           # dashboard + steering wheel
        d.rounded_rectangle([-40, top - 40, W + 40, H + 40], radius=90, fill=(36, 38, 48), outline=INK, width=6)
        d.rounded_rectangle([x_me - 120, top + 10, x_me + 120, top + 90], radius=20, fill=(20, 22, 30))  # gauges
        for gx in (x_me - 60, x_me + 60):
            d.ellipse([gx - 36, top + 14, gx + 36, top + 86], outline=(120, 220, 255), width=4)
        cx, cy, r = x_me, top + 120, 230
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=44)
        d.ellipse([cx - r + 6, cy - r + 6, cx + r - 6, cy + r - 6], outline=(70, 74, 90), width=30)
        d.ellipse([cx - 64, cy - 64, cx + 64, cy + 64], fill=(60, 64, 80), outline=INK, width=5)
        d.line([(cx - r + 30, cy), (cx - 64, cy)], fill=(70, 74, 90), width=28)
        d.line([(cx + 64, cy), (cx + r - 30, cy)], fill=(70, 74, 90), width=28)
        _note(frame, x_me + 330 if x_me < W / 2 else x_me - 330, top + 40, note)
    elif place in ("cafe", "restaurant"):                          # counter / table with a cup
        wood = (150, 100, 66) if place == "cafe" else (236, 232, 224)
        d.rectangle([0, top, W, top + 40], fill=wood, outline=INK, width=5)
        if place == "cafe":
            d.rectangle([0, top + 40, W, H], fill=(120, 80, 54))
        else:                                                      # white tablecloth hanging down
            d.rectangle([0, top + 40, W, H], fill=(246, 242, 234))
            for x in range(60, W, 140):
                d.line([(x, top + 60), (x - 10, H)], fill=(226, 220, 210), width=6)
            d.rectangle([0, top + 40, W, top + 70], fill=(200, 64, 60))
        if place == "restaurant":                                  # plates
            for px in (x_me - 250, x_me + 250):
                d.ellipse([px - 90, top - 20, px + 90, top + 28], fill=(250, 250, 250), outline=INK, width=4)
        cx = x_me + 250 if x_me < W / 2 else x_me - 250
        d.polygon([(cx - 44, top - 110), (cx + 44, top - 110), (cx + 34, top), (cx - 34, top)], fill=C["white"],
                  outline=INK)
        d.rectangle([cx - 44, top - 80, cx + 44, top - 50], fill=(140, 96, 60))
        _note(frame, x_me, top + 160, note)
    elif place == "bedroom":                                       # the blanket
        pts = [(0, top + 20)]
        for x in range(0, W + 60, 60):
            pts.append((x, top + 20 + 14 * math.sin(x / 70 + t * 0.6)))
        pts += [(W, H), (0, H)]
        d.polygon(pts, fill=(110, 150, 210), outline=INK)
        for y in range(top + 120, H, 110):
            d.line([(0, y), (W, y + 30)], fill=(96, 134, 192), width=8)
        glow = (x_me - 70, top + 40, x_me + 70, top + 70)
        d.rounded_rectangle(glow, radius=10, fill=(190, 230, 255))                                   # phone glow
        _note(frame, x_me, top + 220, note)
