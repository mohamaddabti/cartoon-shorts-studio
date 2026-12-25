"""
scenes.py - what the screen shows for each scene of a skit. Everything happens in the OFFICE
(wall, window, a wall clock showing the scene's time, desk + laptop), with a moving camera.

  pov     the hook: the office + "me" at the desk + a big POV banner + the clock
  talk    1 or 2 characters talking (mouths move with the voice), camera cuts to who talks
  chat    a phone chat: every line pops in as a bubble (me on the right), "me" reacts in the corner
  email   an email card, "me" reacts in the corner
  invite  a calendar invite card, "me" reacts in the corner
  number  one big number that counts up/down, "me" reacts in the corner
  cut     a full-screen time-skip card with a clock spinning to the new time
  punch   the punchline banner + "me" + "follow for more"
  split   two panels side by side (expectation vs reality, then vs now), each with its own character
  receipt a receipt that prints line by line, with prices and a total
  list    a numbered ranking / list that fills in line by line, "me" reacts in the corner

"place" (on the script or a scene) moves everything out of the office: home, kitchen, store, car,
cafe, bedroom, restaurant (see places.py). A talk scene can show a "chip": {"n": 1, "text": "..."},
a numbered banner for "types of people" style videos.

Any scene can have "stamp": a big rubber stamp that slams in on the last line (with a shake).
"""
import math
import re

from PIL import Image, ImageDraw

from gfx import characters as chars
from gfx import office
from gfx import places
from gfx.style import (C, H, SS, W, back_out, ease_out, font, paste, paste_center, pill, rounded, scaled,
                       text_block, text_w, with_alpha)

STAGE_TOP, STAGE_BOTTOM = 270, 1250
CAPTIONED = {"talk", "email", "invite", "number", "list", "receipt", "split"}
CARDS = {"chat", "email", "invite", "number", "list", "receipt", "split"}
ON_SCREEN = {"list", "receipt", "split"}
LIST_W = 730                                    # list rows leave room for "me" in the corner        # cards whose own text may already say the line
COLORS = {"blue": C["blue"], "coral": C["coral"], "yellow": C["yellow"], "green": C["green"],
          "purple": C["purple"], "orange": C["orange"], "ink": C["ink"], "teal": C["teal"], "pink": C["pink"]}


def show_caption(scn, line):
    """Burn word-by-word captions for this line? (not when the words are already on screen)"""
    if "captions" in scn:
        return bool(scn["captions"])
    if scn["type"] == "chat":
        return line.get("who") == "narrator"
    if scn["type"] in ON_SCREEN:
        def ws(x):
            return set(re.sub(r"[^a-z0-9 ]+", " ", str(x).lower()).split())
        screen = ws(" ".join(_screen_texts(scn)))
        said = ws(line.get("text"))
        return not said or len(said & screen) / len(said) < 0.6
    if scn["type"] in ("pov", "punch", "cut"):
        if scn["type"] == "pov" and line.get("who") == "narrator":
            return False
        # never show the same words twice: skip lines already written on the banner / card
        def ws(x):
            return set(re.sub(r"[^a-z0-9 ]+", " ", str(x).lower()).split())
        said, banner = ws(line.get("text")), ws(scn.get("text"))
        return not said or len(said & banner) / len(said) < 0.6
    return scn["type"] in CAPTIONED


def _screen_texts(scn):
    out = [str(scn.get(k, "")) for k in ("title", "text", "store")]
    for it in scn.get("items") or []:
        out += [str(it.get("name", "")), str(it.get("text", ""))] if isinstance(it, dict) else [str(it)]
    for side in ("left", "right"):
        out += [str((scn.get(side) or {}).get(k, "")) for k in ("title", "text")]
    return out


def _hl(scn):
    words = []
    for h in scn.get("highlight") or []:
        words += [w.strip(".,!?:;\"'()").lower() for w in str(h).split()]
    return tuple(w for w in words if w) or None


# ---- little reaction marks over the heads -------------------------------------------------
def _mark(kind, size=110):
    im = Image.new("RGBA", (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c, r = size * SS / 2, size * SS / 2 - 6 * SS
    ink = C["ink"]
    if kind == "shocked":
        pts = []
        for i in range(16):
            rr = r if i % 2 == 0 else r * 0.6
            a = math.pi * 2 * i / 16
            pts.append((c + rr * math.cos(a), c + rr * math.sin(a)))
        d.polygon(pts, fill=C["yellow"], outline=ink, width=4 * SS)
        d.text((c, c + 4 * SS), "!", font=font(size * 0.62 * SS, "black"), fill=ink, anchor="mm")
    elif kind == "angry":
        for ang in (45, 135, 225, 315):
            a = math.radians(ang)
            x, y = c + r * 0.45 * math.cos(a), c + r * 0.45 * math.sin(a)
            d.arc([x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45], ang + 135, ang + 225,
                  fill=(230, 50, 50), width=9 * SS)
    elif kind == "dead":
        d.ellipse([c - r, c - r * 0.7, c + r, c + r * 0.7], fill=(255, 255, 255), outline=ink, width=4 * SS)
        for i in (-1, 0, 1):
            d.ellipse([c + i * r * 0.45 - 7 * SS, c - 7 * SS, c + i * r * 0.45 + 7 * SS, c + 7 * SS], fill=ink)
    elif kind == "happy":
        for (x, y, k) in ((0.35, 0.35, 1.0), (0.72, 0.62, 0.6)):
            px, py, rr = x * size * SS, y * size * SS, r * 0.45 * k
            d.polygon([(px, py - rr), (px + rr * 0.25, py - rr * 0.25), (px + rr, py), (px + rr * 0.25, py + rr * 0.25),
                       (px, py + rr), (px - rr * 0.25, py + rr * 0.25), (px - rr, py), (px - rr * 0.25, py - rr * 0.25)],
                      fill=C["yellow"], outline=ink, width=3 * SS)
    elif kind == "annoyed":
        pts = [(c - r + i * r / 4, c + (r * 0.3 if i % 2 else -r * 0.3)) for i in range(9)]
        d.line(pts, fill=ink, width=7 * SS, joint="curve")
    elif kind == "sad":
        d.ellipse([c - r * 0.8, c - r * 0.5, c + r * 0.1, c + r * 0.3], fill=(160, 170, 190))
        d.ellipse([c - r * 0.3, c - r * 0.75, c + r * 0.8, c + r * 0.3], fill=(160, 170, 190))
        for x in (-0.4, 0.0, 0.4):
            d.line([(c + x * r, c + r * 0.45), (c + x * r - 6 * SS, c + r * 0.8)], fill=C["blue"], width=6 * SS)
    else:
        return None
    return im.resize((size, size), Image.LANCZOS)


_MARKS = {}


def mark(kind):
    if kind not in _MARKS:
        _MARKS[kind] = _mark(kind)
    return _MARKS[kind]


class Scene:
    """lines: [(start, dur, who, envelope, line_dict)] with times relative to the scene start."""

    def __init__(self, scn, dur, lines, fps=30):
        self.s, self.dur, self.lines, self.fps = scn, dur, lines, fps
        self.kind = scn["type"]
        self._cache = {}
        self._cam = None
        self.clock = scn.get("_clock")
        self.place = places.norm(scn.get("_place") or scn.get("place"))
        self.evening = bool(scn.get("_evening"))

    # ---- helpers -------------------------------------------------------------------
    def speaking(self, t):
        """-> (who, loudness 0..1, index) of the line being said at time t."""
        for i, (st, du, who, env, _ln) in enumerate(self.lines):
            if st <= t < st + du:
                k = int((t - st) * self.fps)
                lvl = env[k] if env is not None and 0 <= k < len(env) else 0.0
                return who, lvl, i
        return None, 0.0, -1

    def line_start(self, i):
        i = max(0, min(i, len(self.lines) - 1))
        return self.lines[i][0] if self.lines else 0.0

    def stamp_time(self):
        return self.line_start(self.s.get("stamp_at", len(self.lines) - 1)) if self.s.get("stamp") else None

    def background(self):
        if self.kind == "cut":
            return Image.new("RGBA", (W, H), COLORS.get(self.s.get("color", "ink"), C["ink"]) + (255,))
        if self.kind in CARDS:
            return places.background_soft(self.place, self.evening)
        return places.background(self.place, self.evening)

    def draw(self, frame, t):
        if self.kind not in CARDS and self.kind != "cut" and self.clock and places.has_clock(self.place):
            self._wall_clock(frame, t)
        getattr(self, "_" + self.kind, self._pov)(frame, t)
        if self.kind in CARDS and self.kind != "split" and self.s.get("peek", True):
            self._peek(frame, t)
        if self.s.get("stamp"):
            self._stamp(frame, t)

    # ---- camera --------------------------------------------------------------------
    def camera(self, t):
        """-> (zoom, focus_x, focus_y, shake_x, shake_y)"""
        z = 1.0 + 0.045 * min(1.0, t / max(1.0, self.dur))            # slow push-in
        z += 0.07 * (1 - ease_out(t / 0.28))                           # punch-in when the scene starts
        fx, fy = W / 2, 860
        if self.kind == "talk":
            cast = self._cast()
            who, lvl, _ = self.speaking(t)
            if len(cast) == 2 and who in cast:
                tx = 330 if cast.index(who) == 0 else 750
                target = (1.13, tx, 820)
            elif len(cast) == 2:
                target = (1.0, W / 2, 860)
            else:
                target = (1.08, W / 2, 820)
            if self._cam is None:
                self._cam = list(target)
            for i in range(3):
                self._cam[i] += (target[i] - self._cam[i]) * 0.16
            z *= self._cam[0]
            fx, fy = self._cam[1], self._cam[2]
        elif self.kind == "pov":
            fy = 760
        sx = sy = 0.0
        hits = []
        st = self.stamp_time()
        if st is not None:
            hits.append((st, 18))
        for when, k in self._mood_hits():
            hits.append((when, k))
        for when, amp in hits:
            dt = t - when
            if 0 <= dt < 0.45:
                a = amp * math.exp(-dt * 9)
                sx += a * math.sin(dt * 70)
                sy += a * math.cos(dt * 55)
        return z, fx, fy, sx, sy

    def _mood_hits(self):
        out = []
        for st, du, who, env, ln in self.lines:
            if ln.get("mood") in ("shocked", "angry"):
                out.append((st, 9))
            for v in (ln.get("react") or {}).values():
                if v in ("shocked", "angry"):
                    out.append((st, 9))
        return out

    # ---- office pieces ---------------------------------------------------------------
    def _wall_clock(self, frame, t):
        two = self.kind == "talk" and len(self._cast()) == 2
        if self.place != "office":                     # each room has its own spot on the wall
            ck, xy = office.clock(tuple(self.clock), 160), places.CLOCK_XY[self.place]
        else:
            ck = office.clock(tuple(self.clock), 160 if two else office.CLOCK_R * 2)
            xy = (540, 560) if two else ((900, 800) if self.kind in ("pov", "punch") else office.CLOCK_XY)
        k = 1.0
        if self.kind == "pov":
            k = 1 + 0.08 * math.sin(t * 6) * max(0, 1 - t / 2.5)
        paste_center(frame, scaled(ck, k), *xy)

    def _outfit(self, who, place=None):
        """'me' wears the work lanyard only at the office."""
        return "me_casual" if who == "me" and places.norm(place or self.place) != "office" else who

    def _cast(self):
        cast = [c for c in (self.s.get("cast") or []) if chars.has_body(c)][:2]
        return cast or ["me"]

    def _moods(self, t):
        moods = dict(self.s.get("moods") or {})
        changed = {}
        for st, du, who, env, ln in self.lines:
            if st > t:
                break
            if ln.get("mood") and moods.get(who) != ln["mood"]:
                moods[who] = ln["mood"]
                changed[who] = st
            for k, v in (ln.get("react") or {}).items():
                if moods.get(k) != v:
                    moods[k] = v
                    changed[k] = st
        return moods, changed

    # ---- pov (the hook) -----------------------------------------------------------------
    def _banner(self, frame, text, t, y=250, delay=0.0):
        key = ("banner", text)
        if key not in self._cache:
            tb = text_block(text, 900, 3, 80, 54, C["white"], "black", highlight=_hl(self.s))
            card = rounded(980, tb.height + 120, 40, C["ink"], shadow=True)
            card.alpha_composite(tb, (int(24 + 490 - tb.width / 2), 24 + 92))
            label = str(self.s.get("tag", "POV")).strip().upper() if self.kind == "pov" else ""
            tag = pill(label, 40, C["white"], C["coral"], padx=26, pady=8, kind="black") if label else None
            if tag:
                card.alpha_composite(tag, (24 + 40, 24 + 24))
            self._cache[key] = card
        card = self._cache[key]
        k = back_out((t - delay) / 0.4)
        im = with_alpha(scaled(card, 0.7 + 0.3 * k), min(1, max(0, t - delay) / 0.12))
        paste(frame, im, W / 2 - im.width / 2, y - 24 + (card.height - im.height) / 2)

    def _pov(self, frame, t):
        text = self.s.get("text") or (self.lines[0][4]["text"] if self.lines else "")
        text = re.sub(r"^\s*POV\s*:\s*", "", text, flags=re.I)
        cast = self._cast()
        who, lvl, _ = self.speaking(t)
        moods, changed = self._moods(t)
        mood = moods.get(cast[0], self.s.get("mood", "happy"))
        self._person(frame, cast[0], W / 2, 1190, 540, t, who, lvl, mood, changed.get(cast[0]), tag=False)
        if self.s.get("desk", True):
            places.front(frame, t, self.place, W / 2, self.s.get("laptop_text"))
        self._banner(frame, text, t)

    # ---- talk ----------------------------------------------------------------------
    def _talk(self, frame, t):
        cast = self._cast()
        who, lvl, _ = self.speaking(t)
        moods, changed = self._moods(t)
        xs = [W / 2] if len(cast) == 1 else [300, 780]
        desk = self.s.get("desk", "me" in cast)
        size = (700 if len(cast) == 1 else 600) - (70 if desk else 0)
        base = 1190 if desk else 1290
        for i, c in enumerate(cast):
            self._person(frame, c, xs[i], base, size, t + i * 1.3, who, lvl, moods.get(c, "normal"), changed.get(c),
                         tag=True, delay=i * 0.08, enter=self.s.get("enter", True))
        if desk:
            places.front(frame, t, self.place, xs[cast.index("me")] if "me" in cast else xs[0],
                         self.s.get("laptop_text"))
        if self.s.get("chip"):
            self._chip(frame, t)
        elif self.s.get("sign"):
            store = self.place == "store"                # in the store the sign replaces the aisle sign
            sg = text_block(self.s["sign"], 860, 2, 64, 40, C["white"] if store else C["ink"], "black")
            card = rounded(max(sg.width + 70, 360), max(sg.height + 40, 110), 26, C["blue"] if store else C["yellow"],
                           outline=C["ink"], width=5)
            card.alpha_composite(sg, (int(24 + (card.width - 48) / 2 - sg.width / 2), int(24 + (card.height - 48) / 2
                                                                                          - sg.height / 2)))
            paste_center(frame, with_alpha(scaled(card, back_out(t / 0.35)), min(1, t / 0.12)), W / 2,
                         396 if store else 330)

    def _person(self, frame, who_c, cx, bottom, size, t, who, lvl, mood, changed_at=None, tag=False, delay=0.0,
                rise=0.3, enter=True):
        talking = who == who_c
        mouth = min(4, int(round(lvl * 4.4))) if talking else 0
        blink = (t % 3.7) < 0.12
        im = chars.draw(self._outfit(who_c), int(size), mood, mouth, blink)
        if talking and lvl > 0.05:                                   # head/body sway while talking
            ang = 2.6 * math.sin(t * 7.3) * min(1.0, lvl * 1.6)
            im = im.rotate(ang, resample=Image.BICUBIC, center=(im.width / 2, im.height))
        k = ease_out((t - delay) / rise) if enter else 1.0
        bob = -12 * lvl if talking else 2 * math.sin(t * 2.2)
        pop = 0.0
        if changed_at is not None and 0 <= t - changed_at < 0.3:     # a little jump when the mood changes
            pop = -30 * math.sin(math.pi * (t - changed_at) / 0.3)
        y = bottom - im.height + (1 - k) * 260 + bob + pop
        paste(frame, im, cx - im.width / 2, y)
        mk = mark(mood)
        if mk is not None and k > 0.9:
            since = t - (changed_at if changed_at is not None else 0)
            sc = back_out(since / 0.3) if since < 0.3 else 1 + 0.05 * math.sin(t * 5)
            m = scaled(mk, max(0.05, sc) * size / 600)
            paste_center(frame, m, cx + size * 0.30, y + size * 0.10 + 4 * math.sin(t * 3))
        if tag and chars.label(who_c):
            col = chars.tag_color(who_c) if talking else (160, 156, 150)
            p = pill(chars.label(who_c), 34, C["white"], col, padx=22, pady=8, kind="black")
            paste_center(frame, with_alpha(p, k), cx, y - 30)

    def _peek(self, frame, t):
        """'me' reacting in the bottom corner during cards."""
        who, lvl, _ = self.speaking(t)
        moods, changed = self._moods(t)
        mood = moods.get("me") or self.s.get("mood") or "normal"
        x = 190 if self.kind == "chat" else W - 190
        self._person(frame, "me", x, 1330, 400, t, who, lvl, mood, changed.get("me"), delay=0.15)

    # ---- chat ----------------------------------------------------------------------
    def _chat(self, frame, t):
        x0, y0, cw, ch = 70, 300, 940, 740
        k = ease_out(t / 0.3)
        card = self._cache.get("chatcard")
        if card is None:
            card = rounded(cw, ch, 44, C["card"], outline=C["line"], width=3)
            d = ImageDraw.Draw(card)
            d.rounded_rectangle([24, 24, 24 + cw, 24 + 130], radius=44, fill=C["card2"])
            d.rectangle([24, 24 + 90, 24 + cw, 24 + 130], fill=C["card2"])
            d.line([24, 24 + 130, 24 + cw, 24 + 130], fill=C["line"], width=3)
            name = self.s.get("chat_name") or chars.label(next((ln[2] for ln in self.lines if ln[2] != "me"),
                                                               "boss")).title()
            other = next((ln[2] for ln in self.lines if ln[2] not in ("me", "narrator")), "boss")
            col = chars.tag_color(other)
            d.ellipse([24 + 40, 24 + 25, 24 + 120, 24 + 105], fill=col)
            d.text((24 + 80, 24 + 66), name[:1].upper(), font=font(44, "black"), fill=C["white"], anchor="mm")
            d.text((24 + 145, 24 + 50), name[:22], font=font(42, "bold"), fill=C["ink"], anchor="lm")
            d.text((24 + 145, 24 + 92), self.s.get("chat_status", "online"), font=font(28, "medium"),
                   fill=C["green2"], anchor="lm")
            self._cache["chatcard"] = card
        paste(frame, with_alpha(card, k), x0 - 24, y0 - 24 + (1 - k) * 80)

        # bubbles
        area_top, area_bot = y0 + 160, y0 + ch - 40
        bubbles, total_h = [], 0
        for i, (st, du, who, env, ln) in enumerate(self.lines):
            if who == "narrator" or t < st - 0.05:
                continue
            b = self._bubble(i, ln, who)
            bubbles.append((st, who, b))
            total_h += b.height + 22
        shift = max(0, total_h - (area_bot - area_top))
        # bubbles scroll up inside their own layer, so old ones slide under the header instead of over it
        layer = Image.new("RGBA", (W, area_bot - area_top), (0, 0, 0, 0))
        y = -shift
        for st, who, b in bubbles:
            kk = back_out((t - st + 0.05) / 0.3)
            im = scaled(b, 0.6 + 0.4 * kk)
            x = x0 + cw - 40 - im.width if who == "me" else x0 + 40
            if y + b.height > 0:
                paste(layer, with_alpha(im, min(1, (t - st + 0.05) / 0.12)), x, y + (b.height - im.height) / 2)
            y += b.height + 22
        frame.alpha_composite(layer, (0, area_top))

    def _bubble(self, i, ln, who):
        key = ("bubble", i)
        if key not in self._cache:
            mine = who == "me"
            fg = C["white"] if mine else C["ink"]
            txt = re.sub(r"\s+", " ", ln.get("bubble") or ln["text"]).strip()
            tb = text_block(txt, 600, 6, 44, 44, fg, "semi", align="left", lh=1.2)
            bg = C["blue"] if mine else (236, 238, 244)
            b = rounded(tb.width + 56, tb.height + 36, 34, bg, shadow=False)
            b.alpha_composite(tb, (28, 18))
            self._cache[key] = b
        return self._cache[key]

    # ---- email ---------------------------------------------------------------------
    def _email(self, frame, t):
        card = self._cache.get("email")
        if card is None:
            cw = 940
            sender = self.s.get("from", "Manager")
            subj = self.s.get("subject", "Quick question")
            body = self.s.get("body", "")
            bb = text_block(body, cw - 100, 9, 44, 32, C["ink"], "medium", align="left", lh=1.3) if body else None
            ch = 330 + (bb.height + 40 if bb else 0)
            card = rounded(cw, ch, 36, C["card"], outline=C["line"], width=3)
            d = ImageDraw.Draw(card)
            o = 24
            d.text((o + 50, o + 60), "New message", font=font(30, "semi"), fill=C["muted"], anchor="lm")
            d.ellipse([o + 50, o + 105, o + 140, o + 195], fill=C["coral"])
            d.text((o + 95, o + 150), sender[:1].upper(), font=font(46, "black"), fill=C["white"], anchor="mm")
            d.text((o + 165, o + 128), sender[:26], font=font(40, "bold"), fill=C["ink"], anchor="lm")
            d.text((o + 165, o + 172), "to me", font=font(28, "medium"), fill=C["muted"], anchor="lm")
            st = text_block(subj, cw - 100, 2, 50, 36, C["ink"], "black", align="left")
            card.alpha_composite(st, (o + 46, o + 225))
            d.line([o + 50, o + 225 + st.height + 14, o + cw - 50, o + 225 + st.height + 14], fill=C["line"], width=3)
            if bb:
                card.alpha_composite(bb, (o + 46, o + 225 + st.height + 34))
            self._cache["email"] = card
        k = back_out(t / 0.4)
        paste_center(frame, with_alpha(scaled(card, 0.68 + 0.22 * k), min(1, t / 0.15)), W / 2, 680)

    # ---- invite --------------------------------------------------------------------
    def _invite(self, frame, t):
        card = self._cache.get("invite")
        if card is None:
            cw, ch = 900, 640
            card = rounded(cw, ch, 36, C["card"], outline=C["line"], width=3)
            d = ImageDraw.Draw(card)
            o = 24
            d.rounded_rectangle([o, o, o + cw, o + 120], radius=36, fill=C["blue"])
            d.rectangle([o, o + 80, o + cw, o + 120], fill=C["blue"])
            d.text((o + 50, o + 62), "Meeting invite", font=font(40, "bold"), fill=C["white"], anchor="lm")
            title = text_block(self.s.get("title", "Quick sync"), cw - 100, 2, 70, 44, C["ink"], "black", align="left")
            card.alpha_composite(title, (o + 46, o + 150))
            y = o + 160 + title.height + 20
            for icon, val in (("time", self.s.get("time", "4:55 PM - 5:55 PM")),
                              ("who", "Organizer: " + self.s.get("organizer", "Your manager"))):
                d.ellipse([o + 50, y + 4, o + 96, y + 50], outline=C["muted"], width=5)
                if icon == "time":
                    d.line([o + 73, y + 27, o + 73, y + 12], fill=C["muted"], width=5)
                    d.line([o + 73, y + 27, o + 86, y + 27], fill=C["muted"], width=5)
                else:
                    d.ellipse([o + 64, y + 12, o + 82, y + 30], fill=C["muted"])
                d.text((o + 120, y + 28), val[:34], font=font(40, "semi"), fill=C["ink"], anchor="lm")
                y += 80
            bw = (cw - 140) / 3
            for i, (lab, col) in enumerate((("Accept", C["green"]), ("Maybe", C["muted"]), ("Decline", C["coral"]))):
                bx = o + 50 + i * (bw + 20)
                d.rounded_rectangle([bx, o + ch - 130, bx + bw, o + ch - 50], radius=40, outline=col, width=5)
                d.text((bx + bw / 2, o + ch - 90), lab, font=font(38, "bold"), fill=col, anchor="mm")
            self._cache["invite"] = card
        k = back_out(t / 0.4)
        paste_center(frame, with_alpha(scaled(card, 0.68 + 0.22 * k), min(1, t / 0.15)), W / 2, 680)

    # ---- number --------------------------------------------------------------------
    def _number(self, frame, t):
        lab = self.s.get("label", "")
        if lab:
            lb = text_block(lab, 920, 2, 64, 40, C["muted"] if self.place == "office" else C["ink"], "bold")
            paste_center(frame, with_alpha(lb, min(1, t / 0.2)), W / 2, 420)
        value = str(self.s.get("value", "0"))
        cf = self.s.get("count_from")
        if cf is not None:
            m = re.search(r"-?[\d,]*\.?\d+", value)
            if m:
                end = float(m.group(0).replace(",", ""))
                k = ease_out(t / max(0.4, min(1.6, self.dur * 0.5)))
                cur = float(cf) + (end - float(cf)) * k
                dec = len(m.group(0).split(".")[1]) if "." in m.group(0) else 0
                num = f"{cur:,.{dec}f}" if "," in m.group(0) or abs(end) >= 1000 or abs(float(cf)) >= 1000 \
                    else f"{cur:.{dec}f}"
                value = value[:m.start()] + num + value[m.end():]
        col = COLORS.get(self.s.get("color", "coral"), C["coral"])
        vb = text_block(value, 980, 1, 230, 90, col, "black", stroke=8, stroke_color=C["ink"])
        k = back_out(t / 0.35)
        paste_center(frame, scaled(vb, 0.5 + 0.5 * k), W / 2, 640)
        if self.s.get("sub"):
            sb = text_block(self.s["sub"], 920, 2, 56, 36, C["ink"], "bold")
            paste_center(frame, with_alpha(sb, min(1, max(0, t - 0.25) / 0.2)), W / 2, 830)

    # ---- chip (numbered banner on a talk scene: "types of people") ----------------------
    def _chip(self, frame, t):
        chip = self.s["chip"] if isinstance(self.s["chip"], dict) else {"text": str(self.s["chip"])}
        card = self._cache.get("chip")
        if card is None:
            n = str(chip.get("n", "")).strip()
            tb = text_block(chip.get("text", ""), 720 if n else 860, 2, 66, 42, C["white"], "black")
            cw = tb.width + (190 if n else 90)
            ch = max(tb.height + 56, 150)
            card = rounded(cw, ch, 34, C["ink"], outline=C["white"], width=5, shadow=True)
            x = 24 + 45
            if n:
                col = COLORS.get(chip.get("color", "coral"), C["coral"])
                d = ImageDraw.Draw(card)
                d.ellipse([x - 10, 24 + ch / 2 - 56, x + 102, 24 + ch / 2 + 56], fill=col, outline=C["white"], width=5)
                label = "#" + n if len(n) < 2 else n
                d.text((x + 46, 24 + ch / 2 + 4), label, font=font(56 if len(n) < 2 else 46, "black"),
                       fill=C["white"], anchor="mm")
                x += 140
            card.alpha_composite(tb, (int(x), int(24 + ch / 2 - tb.height / 2)))
            self._cache["chip"] = card
        k = back_out(t / 0.35)
        paste_center(frame, with_alpha(scaled(card, 0.6 + 0.4 * k), min(1, t / 0.12)), W / 2, 350)

    # ---- split (expectation vs reality) ---------------------------------------------------
    PANEL_W, PANEL_H, PANEL_Y = 490, 860, 300

    def _split_panel(self, side, cfg):
        key = ("panel", side)
        if key not in self._cache:
            pw, ph = self.PANEL_W, self.PANEL_H
            bg = places.background(cfg.get("place") or self.place, self.evening)
            bg = bg.crop((270, 380, 810, 380 + int(540 * ph / pw))).resize((pw, ph), Image.LANCZOS)
            if cfg.get("dim", side == "right"):
                bg = Image.alpha_composite(bg, Image.new("RGBA", bg.size, (30, 32, 42, 70)))
            col = COLORS.get(cfg.get("color", "green" if side == "left" else "coral"), C["coral"])
            title = pill(str(cfg.get("title", "EXPECTATION" if side == "left" else "REALITY")).upper(), 46,
                         C["white"], col, padx=30, pady=12, kind="black")
            text = cfg.get("text")
            tb = text_block(text, pw - 60, 3, 46, 30, C["white"], "black", stroke=6, stroke_color=C["ink"]) \
                if text else None
            self._cache[key] = (bg, title, tb)
        return self._cache[key]

    def _split(self, frame, t):
        sides = (("left", self.s.get("left") or {}), ("right", self.s.get("right") or {}))
        reveal = self.s.get("reveal_at")
        if reveal is None:
            reveal = next((i for i, l in enumerate(self.lines) if l[4].get("side") == "right"), 1)
        t_rev = self.line_start(reveal) if self.lines else 0.8
        who, lvl, idx = self.speaking(t)
        talk_side = None
        if idx >= 0:
            talk_side = self.lines[idx][4].get("side") or ("left" if idx < reveal else "right")
        pw, ph, py = self.PANEL_W, self.PANEL_H, self.PANEL_Y
        for i, (side, cfg) in enumerate(sides):
            x0 = 40 if side == "left" else W - 40 - pw
            t0 = 0.0 if side == "left" else t_rev
            if t < t0:                                   # the reality is still a mystery
                box = rounded(pw, ph, 36, (52, 54, 68), outline=C["ink"], width=5)
                ImageDraw.Draw(box).text((24 + pw / 2, 24 + ph / 2), "?", font=font(220, "black"),
                                         fill=(90, 94, 110), anchor="mm")
                paste(frame, box, x0 - 24, py - 24)
                continue
            bg, title, tb = self._split_panel(side, cfg)
            panel = bg.copy()
            c = cfg.get("who", "me")
            mood = cfg.get("mood", "happy" if side == "left" else "dead")
            talking = talk_side == side and who == c
            mouth = min(4, int(round(lvl * 4.4))) if talking else 0
            body = chars.draw(self._outfit(c, cfg.get("place")), 520, mood, mouth, (t % 3.7) < 0.12)
            bob = -10 * lvl if talking else 2 * math.sin(t * 2.2 + i)
            top = ph - body.height + 60 + bob
            panel.alpha_composite(body, (int(pw / 2 - body.width / 2), int(top)))
            mk = mark(mood)
            if mk is not None:
                panel.alpha_composite(scaled(mk, 0.9), (int(pw / 2 + 90), int(top + 10)))
            if tb is not None:
                panel.alpha_composite(tb, (int(pw / 2 - tb.width / 2), 140))
            mask = Image.new("L", (pw, ph), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=36, fill=255)
            framed = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
            framed.paste(panel, (0, 0), mask)
            ImageDraw.Draw(framed).rounded_rectangle([0, 0, pw - 1, ph - 1], radius=36, outline=C["ink"], width=6)
            framed.alpha_composite(title, (int(pw / 2 - title.width / 2), 30))
            alpha = min(1, (t - t0) / 0.15)
            if talk_side and talk_side != side:          # the side that isn't talking steps back a little
                alpha *= 0.8
            k = back_out((t - t0) / 0.35)
            dx = (1 - k) * (220 if side == "right" else -220)
            paste(frame, with_alpha(framed, alpha), x0 + dx, py)

    # ---- receipt ---------------------------------------------------------------------
    def _item_times(self, items):
        out = []
        for i, it in enumerate(items):
            at = it.get("at", i) if isinstance(it, dict) else i
            out.append(self.line_start(at) if self.lines else 0.4 + i * 0.6)
        return out

    def _receipt(self, frame, t):
        items = [it for it in (self.s.get("items") or []) if isinstance(it, dict)][:9]
        times = self._item_times(items)
        total = self.s.get("total")
        t_total = self.line_start(self.s.get("total_at", len(self.lines) - 1)) if self.lines \
            else 0.4 + len(items) * 0.6
        pw, x0, y0 = 660, 90, 300
        row_h, head_h = 74, 230
        shown = [i for i, tt in enumerate(times) if t >= tt - 0.05]
        grow = min(1.0, (t - times[shown[-1]] + 0.05) / 0.25) if shown else 0.0
        n_rows = max(0, len(shown) - 1) + grow
        show_total = total is not None and t >= t_total
        ph = int(head_h + n_rows * row_h + (120 if show_total else 30) + 40)
        paper = Image.new("RGBA", (pw, ph), (255, 255, 252, 255))
        d = ImageDraw.Draw(paper)
        for x in range(0, pw, 28):                       # torn bottom edge
            d.polygon([(x, ph), (x + 14, ph - 18), (x + 28, ph)], fill=(0, 0, 0, 0))
        d.text((pw / 2, 70), str(self.s.get("store", "SUPERMARKET")).upper()[:20], font=font(54, "black"),
               fill=C["ink"], anchor="mm")
        d.text((pw / 2, 130), str(self.s.get("sub", "Thank you for shopping!"))[:34], font=font(30, "medium"),
               fill=C["muted"], anchor="mm")
        for x in range(30, pw - 30, 24):
            d.line([(x, 190), (x + 12, 190)], fill=C["muted"], width=3)

        def fade(col, a):
            return tuple(int(255 - (255 - v) * a) for v in col)

        y = head_h
        for k, i in enumerate(shown):
            it = items[i]
            a = 1.0 if k < len(shown) - 1 else grow
            d.text((40, y + row_h / 2), str(it.get("name", ""))[:22], font=font(40, "semi"), fill=fade(C["ink"], a),
                   anchor="lm")
            pcol = C["coral"] if it.get("bad") else C["ink"]
            d.text((pw - 40, y + row_h / 2), str(it.get("price", "")), font=font(42, "bold"), fill=fade(pcol, a),
                   anchor="rm")
            y += row_h
        if show_total:
            for x in range(30, pw - 30, 24):
                d.line([(x, y + 14), (x + 12, y + 14)], fill=C["muted"], width=3)
            d.text((40, y + 70), "TOTAL", font=font(52, "black"), fill=C["ink"], anchor="lm")
            kk = back_out((t - t_total) / 0.3)
            tv = text_block(str(total), 360, 1, int(64 * (0.6 + 0.4 * kk)), 30, C["coral"], "black")
            paper.alpha_composite(tv, (int(pw - 40 - tv.width), int(y + 70 - tv.height / 2)))
        paste(frame, rounded(pw, ph, 6, (255, 255, 252), shadow=True), x0 - 24, y0 - 24)
        paste(frame, paper, x0, y0)

    # ---- list (a ranking that fills in) ------------------------------------------------
    def _list(self, frame, t):
        title = self.s.get("title")
        if title:
            card = self._cache.get("list_title")
            if card is None:
                tb = text_block(title, 880, 2, 66, 44, C["white"], "black", highlight=_hl(self.s))
                card = rounded(960, tb.height + 70, 34, C["ink"], shadow=True)
                card.alpha_composite(tb, (int(24 + 480 - tb.width / 2), 24 + 35))
                self._cache["list_title"] = card
            paste_center(frame, with_alpha(scaled(card, 0.7 + 0.3 * back_out(t / 0.35)), min(1, t / 0.12)),
                         W / 2, 360)
        items = [it if isinstance(it, dict) else {"text": str(it)} for it in (self.s.get("items") or [])][:5]
        times = self._item_times(items)
        countdown = self.s.get("countdown", False)
        palette = [C["coral"], C["blue"], C["green"], C["purple"], C["orange"]]
        current = max([i for i, tt in enumerate(times) if t >= tt - 0.05], default=-1)
        y = 520
        for i, (it, tt) in enumerate(zip(items, times)):
            if t >= tt - 0.05:
                key = ("row", i)
                if key not in self._cache:
                    n = len(items) - i if countdown else i + 1
                    row = rounded(LIST_W, 100, 26, C["card"], outline=C["line"], width=3)
                    d = ImageDraw.Draw(row)
                    d.ellipse([24 + 18, 24 + 14, 24 + 90, 24 + 86], fill=palette[i % len(palette)])
                    d.text((24 + 54, 24 + 52), str(n), font=font(44, "black"), fill=C["white"], anchor="mm")
                    tb = text_block(it.get("text", ""), LIST_W - 140, 2, 44, 30, C["ink"], "bold", align="left")
                    row.alpha_composite(tb, (24 + 116, int(24 + 50 - tb.height / 2)))
                    self._cache[key] = row
                k = back_out((t - tt + 0.05) / 0.3)
                x = 40 - (1 - k) * 300
                paste(frame, with_alpha(self._cache[("row", i)], min(1, (t - tt + 0.05) / 0.12)), x - 24, y - 24)
                if i == current:                          # the newest row is highlighted
                    ImageDraw.Draw(frame).rounded_rectangle([x, y, x + LIST_W, y + 100], radius=26,
                                                            outline=C["yellow"], width=7)
            y += 118

    # ---- cut -----------------------------------------------------------------------
    def _cut(self, frame, t):
        col = COLORS.get(self.s.get("color", "ink"), C["ink"])
        k = ease_out(t / 0.18)
        text = (self.s.get("text") or "Later...").upper()
        fg = C["ink"] if col == C["yellow"] else C["white"]
        new = self.clock
        old = self.s.get("_clock_prev")
        ty = 900
        if new:
            spin = 0.0
            if old:
                diff = ((new[0] * 60 + new[1]) - (old[0] * 60 + old[1])) % 720
                p = ease_out(t / max(0.5, self.dur * 0.8))
                h0 = old[0] * 60 + old[1] + diff * p
                hm = (int(h0 // 60) % 12, int(h0 % 60))
            else:
                hm = tuple(new)
            ck = office.clock(hm, 300)
            paste_center(frame, with_alpha(scaled(ck, 0.6 + 0.4 * back_out(t / 0.35)), k), W / 2, 650)
            ty = 1000
        tb = text_block(text, 920, 3, 150, 70, fg, "black")
        paste_center(frame, with_alpha(scaled(tb, 0.85 + 0.15 * k), k), W / 2, ty)

    # ---- punch ---------------------------------------------------------------------
    def _punch(self, frame, t):
        text = self.s.get("text") or (self.lines[-1][4]["text"] if self.lines else "")
        cast = [c for c in (self.s.get("cast") or ["me"]) if chars.has_body(c)] or ["me"]
        who, lvl, _ = self.speaking(t)
        moods, changed = self._moods(t)
        mood = moods.get(cast[0], self.s.get("mood", "dead"))
        self._person(frame, cast[0], W / 2, 1190, 540, t, who, lvl, mood, changed.get(cast[0]), rise=0.3)
        places.front(frame, t, self.place, W / 2, self.s.get("laptop_text"))
        self._banner(frame, text, t)
        # the button waits until the punchline is said, so it never sits under its caption
        t0 = max([0.6] + [st + du + 0.15 for st, du, *_ in self.lines])
        if t > t0:
            kk = back_out((t - t0) / 0.35)
            cta = self.s.get("cta", "Follow for more")
            p = pill(cta, 46, C["white"], C["coral"], padx=42, pady=16, kind="black")
            pulse = 1 + 0.04 * math.sin((t - t0) * 6)
            paste_center(frame, scaled(p, (0.5 + 0.5 * kk) * pulse), W / 2, 1400)

    # ---- stamp ---------------------------------------------------------------------
    def _stamp(self, frame, t):
        at = self.stamp_time()
        if at is None or t < at:
            return
        im = self._cache.get("stamp")
        if im is None:
            text = str(self.s["stamp"]).upper()
            size = 120 if len(text) <= 8 else 90
            tw = text_w(text, size, "black")
            w_, h_ = int(tw + 90), int(size * 1.5)
            im = Image.new("RGBA", (w_ * SS, h_ * SS), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rounded_rectangle([8 * SS, 8 * SS, (w_ - 8) * SS, (h_ - 8) * SS], radius=20 * SS,
                                fill=(255, 255, 255, 200), outline=C["coral"] + (245,), width=12 * SS)
            d.text((w_ * SS / 2, h_ * SS / 2 + size * 0.08 * SS), text, font=font(size * SS, "black"),
                   fill=C["coral"] + (245,), anchor="mm")
            im = im.resize((w_, h_), Image.LANCZOS).rotate(-10, expand=True, resample=Image.BICUBIC)
            if im.width > 1000:
                im = scaled(im, 1000 / im.width)
            self._cache["stamp"] = im
        k = ease_out((t - at) / 0.16)
        if self.kind == "chat":                   # under the chat card, beside "me": never on the last message
            paste_center(frame, with_alpha(scaled(im, (1.8 - 0.8 * k) * 0.8), k), W / 2 + 170, 1170)
            return
        y = 980 if self.kind in CARDS else 470
        paste_center(frame, with_alpha(scaled(im, 1.8 - 0.8 * k), k), W / 2, y)
