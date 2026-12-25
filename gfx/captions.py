"""
captions.py - big word-by-word captions (the word being said lights up yellow), with a small
name tag on top when someone other than you is talking, plus the handle and the progress bar.
"""
import re
from functools import lru_cache

from PIL import Image, ImageDraw

from gfx import characters as chars
from gfx.style import C, SS, W, font, pill, text_w, with_alpha

CAP_Y = 1395            # center of the captions (above YouTube's title/buttons area)
CAP_SIZE = 74
CAP_MAX_W = 920


def chunks(words, max_words=4, max_chars=22):
    """Group timed words [(t0, t1, word, who)] into short caption groups."""
    out, cur = [], []
    for i, wd in enumerate(words):
        cur.append(wd)
        text = " ".join(x[2] for x in cur)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = nxt is None or nxt[3] != wd[3] or nxt[0] - wd[1] > 0.35
        if brk or len(cur) >= max_words or len(text) >= max_chars or re.search(r"[.?!,:;]$", wd[2]):
            out.append(cur)
            cur = []
    groups = []
    for i, g in enumerate(out):
        end = g[-1][1] + 0.25
        if i + 1 < len(out):
            end = min(max(g[-1][1], out[i + 1][0][0] - 0.02), g[-1][1] + 0.5)
        groups.append((g[0][0], end, g))
    return groups


@lru_cache(maxsize=512)
def render(words, active):
    size = CAP_SIZE
    line = " ".join(words)
    while text_w(line, size, "black") > CAP_MAX_W and size > 48:
        size -= 4
    lines = [list(range(len(words)))]
    if text_w(line, size, "black") > CAP_MAX_W:
        half = (len(words) + 1) // 2
        lines = [list(range(half)), list(range(half, len(words)))]
    stroke = 8
    lh = size * 1.15
    bw = int(CAP_MAX_W + 80)
    bh = int(lh * len(lines) + stroke * 2 + 20)
    im = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font(size * SS, "black")
    space = text_w(" ", size, "black") + stroke * 1.6
    for li, idxs in enumerate(lines):
        lw = sum(text_w(words[i], size, "black") for i in idxs) + space * (len(idxs) - 1)
        x = bw / 2 - lw / 2
        y = stroke + 10 + lh * li + lh / 2
        for i in idxs:
            col = C["yellow"] if i == active else C["white"]
            d.text((x * SS, y * SS), words[i], font=f, fill=col, anchor="lm", stroke_width=stroke * SS,
                   stroke_fill=C["ink"])
            x += text_w(words[i], size, "black") + space
    return im.resize((bw, bh), Image.LANCZOS)


def draw_caption(frame, groups, t, state, tags=True):
    gi = state.get("gi", 0)
    while gi < len(groups) and groups[gi][1] <= t:
        gi += 1
    state["gi"] = gi
    if gi >= len(groups) or groups[gi][0] > t:
        return
    start, end, g = groups[gi]
    active = 0
    for k, wd in enumerate(g):
        if t >= wd[0]:
            active = k
    img = render(tuple(x[2] for x in g), active)
    y = int(CAP_Y - img.height / 2)
    frame.alpha_composite(img, (int(W / 2 - img.width / 2), y))
    who = g[0][3]
    if tags and who not in ("me", "narrator") and chars.label(who):
        p = pill(chars.label(who), 32, C["white"], chars.tag_color(who), padx=20, pady=6, kind="black")
        frame.alpha_composite(p, (int(W / 2 - p.width / 2), y - p.height + 6))


@lru_cache(maxsize=4)
def top_layer(handle):
    im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
    if handle:
        ImageDraw.Draw(im).text((W / 2, 150), handle, font=font(34, "bold"), fill=C["muted"], anchor="mm")
    return im


def progress(frame, k):
    d = ImageDraw.Draw(frame)
    d.rectangle([0, 0, W, 10], fill=(228, 218, 202))
    d.rectangle([0, 0, int(W * max(0, min(1, k))), 10], fill=C["coral"])


# ---- two-row dialogue captions ----------------------------------------------------------
# One caption = one spoken line, shown ONLY while it is being said (no leftovers, no repeats).
# "me" talks on the BOTTOM row (right side, blue ME tag); everyone else on the TOP row (left side,
# their own colored tag); the narrator in the middle. The word being said lights up.
ROW_Y = {"top": 1290, "bottom": 1420, "mid": 1360}
ROW_SIZE = 60
ROW_MAX_W = 800


def lane(who):
    return "bottom" if who == "me" else ("mid" if who == "narrator" else "top")


def line_groups(words):
    """[(t0, t1, word, who, line_id)] -> [(start, end, words)] one group per line
    (a long line is split at its sentence ends so it never gets too long to read)."""
    by_line = {}
    for wd in words:
        by_line.setdefault(wd[4], []).append(wd)
    out = []
    for lid in sorted(by_line):
        ws = by_line[lid]
        cur = []
        for i, wd in enumerate(ws):
            cur.append(wd)
            last = i == len(ws) - 1
            sentence_end = re.search(r"[.?!]$", wd[2]) and len(cur) >= 3 and len(ws) > 9
            if last or sentence_end:
                out.append(cur)
                cur = []
    groups = []
    for i, g in enumerate(out):
        start = g[0][0] - 0.05                      # appears with the first sound
        end = g[-1][1] + 0.15
        if i + 1 < len(out):
            end = min(end, out[i + 1][0][0] - 0.06)
        groups.append((start, max(end, g[-1][1]), g))
    return groups


def _split2(words, size, max_w, space):
    total = sum(text_w(w, size, "black") for w in words) + space * (len(words) - 1)
    if total <= max_w or len(words) < 2:
        return [list(range(len(words)))]
    best, cut = None, 1
    for k in range(1, len(words)):
        a = sum(text_w(w, size, "black") for w in words[:k]) + space * (k - 1)
        b = total - a - space
        if best is None or max(a, b) < best:
            best, cut = max(a, b), k
    return [list(range(cut)), list(range(cut, len(words)))]


@lru_cache(maxsize=1024)
def render_row(words, active, who):
    stroke = 7
    gap = 16
    lab = chars.label(who)
    tag = pill(lab, 36, C["white"], chars.tag_color(who), padx=20, pady=7, kind="black") if lab else None
    # the name tag sits beside the words: leave room for it so the line never runs off screen
    max_w = min(ROW_MAX_W, W - 2 * 40 - (tag.width + gap if tag else 0) - stroke * 2 - 12)
    size = ROW_SIZE
    while size > 44:
        space = text_w(" ", size, "black") + stroke * 1.4
        rows = _split2(words, size, max_w, space)
        if all(sum(text_w(words[i], size, "black") for i in r) + space * (len(r) - 1) <= max_w for r in rows):
            break
        size -= 3
    space = text_w(" ", size, "black") + stroke * 1.4
    rows = _split2(words, size, max_w, space)
    widths = [sum(text_w(words[i], size, "black") for i in r) + space * (len(r) - 1) for r in rows]
    lh = size * 1.18
    text_wd = max(widths)
    bw = int((tag.width + gap if tag else 0) + text_wd + stroke * 2 + 12)
    bh = int(max(lh * len(rows) + size * 0.2, tag.height if tag else 0) + stroke * 2)
    im = Image.new("RGBA", (bw * SS, bh * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    hi = (120, 196, 255) if who == "me" else C["yellow"]
    left_tag = tag is not None and who != "me"
    x0 = stroke + 4 + (tag.width + gap if left_tag else 0)
    if tag:
        tx = stroke + 4 if left_tag else x0 + text_wd + gap
        im.alpha_composite(tag.resize((tag.width * SS, tag.height * SS)),
                           (int(tx * SS), int((stroke + lh / 2 + size * 0.05 - tag.height / 2) * SS)))
    f = font(size * SS, "black")
    for li, r in enumerate(rows):
        x = x0 + (text_wd - widths[li] if who == "me" else 0)        # me: right-aligned, others: left
        y = stroke + lh * li + lh / 2 + size * 0.05
        for i in r:
            col = hi if i == active else C["white"]
            d.text((x * SS, y * SS), words[i], font=f, fill=col, anchor="lm", stroke_width=stroke * SS,
                   stroke_fill=C["ink"])
            x += text_w(words[i], size, "black") + space
    return im.resize((bw, bh), Image.LANCZOS)


def draw_rows(frame, groups, t, state):
    gi = state.get("gi", 0)
    while gi < len(groups) and groups[gi][1] <= t:
        gi += 1
    state["gi"] = gi
    if gi >= len(groups) or groups[gi][0] > t:
        return
    a, b, g = groups[gi]
    active = 0
    for k, wd in enumerate(g):
        if t >= wd[0] - 0.03:
            active = k
    who = g[0][3]
    img = render_row(tuple(x[2] for x in g), active, who)
    ln = lane(who)
    x = {"top": 40, "bottom": W - 40 - img.width, "mid": W / 2 - img.width / 2}[ln]
    frame.alpha_composite(img, (int(max(0, x)), int(ROW_Y[ln] - img.height / 2)))
