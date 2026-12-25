"""
packaging.py - title, description, tags, captions and the cover image for each Short.
"""
import re

from PIL import ImageDraw

from config import CHANNEL_HANDLE, CHANNEL_NAME, CHANNEL_TAGLINE

PROMPT = """You do the packaging for "{channel}", a faceless animated comedy Shorts channel about work,
money and adult life (YouTube Shorts, TikTok, Instagram Reels, Facebook Reels).

Write the packaging for this skit.
- "titles": 5 titles, 25-55 characters, written to make people CLICK and feel "that's me":
  a specific relatable moment + a twist or curiosity gap ("The 5-minute meeting that ate my
  weekend", "My boss said 'quick sync' at 4:55 PM"). First 3 words carry the hook. Honest (only
  what happens in the skit), no ALL CAPS sentences, max 1 emoji. Then "best": the index of the
  title most likely to get clicked.
- "hook": 1 line for the top of the description.
- "tags": 12 search tags (e.g. "office humor", "corporate humor", "work memes", "relatable").
- "hashtags": exactly 4, including "#shorts".
- "social_caption": TikTok/Instagram/Facebook caption: a short relatable line + a question
  that makes people comment or tag a coworker, then 5 hashtags.
- "pinned_comment": a question that gets comments ("What time does YOUR boss schedule these?").
- "cover_text": the THUMBNAIL text: 2-5 huge words that make people curious, NOT the title
  repeated (e.g. title "My boss said 'quick sync' at 4:55" -> thumbnail "5 MINUTES?!").
- "thumb_word": the 1 word of cover_text to color yellow.
- "thumb_mood": the main character's face on the thumbnail: shocked | dead | angry | nervous | smug.

Reply with ONLY valid JSON:
{{"titles": ["..."], "best": 0, "hook": "...", "tags": ["..."], "hashtags": ["#shorts", "..."],
  "social_caption": "...", "pinned_comment": "...", "cover_text": "...", "thumb_word": "...",
  "thumb_mood": "shocked"}}

SKIT:
{script}
"""


def make_package(script_text):
    from engine.writer import _ask, _json
    p = _json(_ask(PROMPT.format(channel=CHANNEL_NAME, script=script_text), 3000))
    titles = [str(t).strip() for t in p.get("titles", []) if str(t).strip()][:5]
    best = p.get("best", 0)
    tags = [h if str(h).startswith("#") else "#" + str(h) for h in p.get("hashtags", [])][:5]
    if "#shorts" not in [t.lower() for t in tags]:
        tags = ["#shorts"] + tags[:4]
    return {"titles": titles, "best": best if isinstance(best, int) and 0 <= best < len(titles) else 0,
            "hook": str(p.get("hook", "")).strip(),
            "tags": [str(x).strip() for x in p.get("tags", []) if str(x).strip()][:20], "hashtags": tags,
            "social_caption": str(p.get("social_caption", "")).strip(),
            "pinned_comment": str(p.get("pinned_comment", "")).strip(),
            "cover_text": str(p.get("cover_text", "")).strip(),
            "thumb_word": str(p.get("thumb_word", "")).strip(),
            "thumb_mood": str(p.get("thumb_mood", "shocked")).strip().lower()}


def apply_package(script, pkg):
    script["package"] = pkg
    if pkg["titles"]:
        script["title"] = pkg["titles"][pkg["best"]]
    return script


def description(script):
    pkg = script.get("package") or {}
    parts = [pkg["hook"]] if pkg.get("hook") else []
    if CHANNEL_HANDLE:
        parts.append(f"New one every day: https://www.youtube.com/{CHANNEL_HANDLE}?sub_confirmation=1")
    if CHANNEL_TAGLINE:
        parts.append(f"{CHANNEL_NAME}: {CHANNEL_TAGLINE}")
    parts.append(" ".join(pkg.get("hashtags") or ["#shorts", "#officehumor"]))
    return "\n\n".join(parts)[:4900]


def tags(script):
    out, used = [], 0
    for t in (script.get("package") or {}).get("tags", []):
        if used + len(t) + 2 <= 450:
            out.append(t)
            used += len(t) + 2
    return out


def make_cover(script, out):
    """The thumbnail (vertical 1080x1920, used for YouTube and as the TikTok/Instagram cover)."""
    from gfx.thumbnail import make_thumbnail
    return make_thumbnail(script, out)
