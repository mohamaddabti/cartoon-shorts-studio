"""
writer.py - everything Claude writes:

  ideas    a list of relatable premises (work, money, adulting, remote work...)
  script   one 15-35 second skit: who says what, how to say it, and what the screen shows
  package  title, description, tags, caption, pinned comment
"""
import json
import re

import anthropic

from config import (ANTHROPIC_MODEL, CHANNEL_NAME, HOST_NAME, MAX_SECONDS, MIN_SECONDS, TARGET_SECONDS,
                    VOICE_SHIFT, WRITER_MODEL)

WORDS_PER_SEC = 2.3
SPEAKERS = ["me", "narrator", "boss", "coworker", "hr", "client", "mom", "friend", "wife", "bank",
            "dad", "landlord", "cashier", "roommate", "date", "brain"]
SCENE_TYPES = ["pov", "talk", "chat", "email", "invite", "number", "cut", "punch", "split", "receipt", "list"]
PLACES = ["office", "home", "kitchen", "store", "car", "cafe", "bedroom", "restaurant"]
MOODS = ["normal", "happy", "dead", "shocked", "annoyed", "smug", "sad", "angry", "nervous"]
CATEGORIES = ["work", "remote work", "money", "adulting", "social"]


def _client():
    return anthropic.Anthropic()


def _ask(content, max_tokens=8000, model=None):
    resp = _client().messages.create(model=model or ANTHROPIC_MODEL, max_tokens=max_tokens,
                                     messages=[{"role": "user", "content": content}])
    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    if resp.stop_reason == "max_tokens":
        raise ValueError("Claude's reply was cut off (too long). Try again.")
    return text


def _json(raw, kind="{"):
    """The first complete JSON object/array in Claude's reply (ignores any text before or after it)."""
    raw = re.sub(r"```(?:json)?", "", raw)
    dec = json.JSONDecoder()
    i = raw.find(kind)
    while i != -1:
        try:
            return dec.raw_decode(raw[i:])[0]
        except ValueError:
            i = raw.find(kind, i + 1)
    raise ValueError("Claude did not return JSON:\n" + raw[:400])


# =====================================================================================
#  ideas
# =====================================================================================
IDEAS_PROMPT = """You come up with ideas for "{channel}", a faceless YouTube Shorts / TikTok / Reels comedy
channel: short animated skits (15-35 seconds) about WORK, MONEY and ADULT LIFE. The main
character is "{host}" ("me" in the skits), a regular office worker. All voices are recorded
by one guy, so a skit has at most 3 speaking characters.

Write {n} NEW ideas. Mix: about 45% work/office, 20% remote work, 20% money/being broke,
15% adulting/social.

What makes an idea good here:
- Instantly recognisable: the viewer thinks "that's literally me" in the first 2 seconds.
- A SPECIFIC moment, not a topic ("manager says 'quick meeting' at 4:55 PM on a Friday",
  not "meetings are long"). Specific numbers and details are funnier.
- Has a twist or escalation at the end, not just a statement.
- Clean (no swearing, no sex, no politics, no religion), works for any workplace and any
  country. Never mocks a group of people; the joke is on situations, corporate habits and
  ourselves. No real companies, brands, apps or celebrities.

Do NOT repeat or closely copy these premises (already used):
{used}

Reply with ONLY a JSON array:
[{{"category": "work|remote work|money|adulting|social", "premise": "one sentence: the situation and the twist",
   "hook": "the first line on screen, max 10 words (often 'POV: ...' or 'When ...')"}}]
"""


def write_ideas(n=20, used=()):
    used_text = "\n".join(f"- {u}" for u in list(used)[-150:]) or "(none yet)"
    raw = _ask(IDEAS_PROMPT.format(channel=CHANNEL_NAME, host=HOST_NAME, n=n, used=used_text), 6000)
    out = []
    for it in _json(raw, "["):
        if isinstance(it, dict) and str(it.get("premise", "")).strip():
            out.append({"category": str(it.get("category", "work")).strip().lower(),
                        "premise": str(it["premise"]).strip(), "hook": str(it.get("hook", "")).strip(),
                        "used": False})
    return out


# =====================================================================================
#  script
# =====================================================================================
SCRIPT_PROMPT = """You write one comedy Short for "{channel}": a faceless animated skit about work, money
and adult life, for YouTube Shorts, TikTok, Instagram Reels and Facebook Reels.

PREMISE: {premise}

WHO SAYS IT: every line is spoken by ONE voice (his cloned voice); other characters get it
pitched up or down. So:
- At most 3 speakers in the whole skit (narrator counts). Lines are 4 to 12 words, natural
  spoken American English, easy to act out. Contractions. No tongue twisters.
- The voice engine stumbles on: lines under 4 words ("Slower.", "Declined."), stretched words
  ("Friiiday", "Aaand"), ALL CAPS, sound words ("Squeak", "Uh oh", "Shh"), "Ma'am", made-up
  spellings, quotes inside a line, and ordinals/times as digits. Write numbers the way you SAY
  them ("nine A.M.", "forty-seven times") in spoken lines; digits are fine on screen fields.
- Every line has "how": a 3-8 word acting note (e.g. "fake cheerful, too fast",
  "dead inside, flat", "whispering to himself").

CLARITY (the viewer sees each line once, with the sound maybe off):
- Every joke must make sense from what is SAID or SHOWN in this video. Never refer to a
  detail the viewer hasn't seen or heard ("it has teeth now", "tab fourteen works").
- One idea per line. No inside logic that needs a second watch to get.
- The punch scene text and the last spoken line must not say the same thing twice.
- Good joke fuel: bosses, micromanaging, toxic positivity ("we're a family"), the annoying
  coworker, money never lasting, rent, meetings that should be emails, Monday vs Friday moods,
  pretending to be busy, burnout. Keep it relatable, not absurd.

THE CAST (use these ids for "who"):
  me        = {host}, the main character, a tired but likeable office worker (the viewer)
  narrator  = the voice-over that sets the scene (no body)
  boss, coworker, hr, client, mom, friend, wife, dad, landlord, cashier, roommate, date
            = cartoon characters with bodies
  bank      = a voice for the bank app / notifications (no body)

LENGTH: about {target} seconds when spoken = about {words} spoken words in total
(never under {min_s} s or over {max_s} s). Shorter is funnier. 3 to 7 scenes.

COMEDY RULES (this is what makes or breaks the channel)
- First line = the hook, said in the first 2 seconds, max 8 words. It sets up the
  situation so clearly that the viewer recognises it instantly. No greeting, no channel name.
- Specific beats generic: exact times, amounts, numbers of tabs, "the same Excel cell for
  47 minutes". One concrete image per joke.
- Build: setup -> escalation -> twist/punchline. The punchline is the LAST line or the last
  scene, short, and it lands on its final word. Use "pause_before" (0.3-0.8 s) right before a
  punchline line for comic timing.
- Contrast between what people SAY and what they MEAN/DO is the engine of this genre.
- Clean: no swearing, no sex, no politics, no religion, no real brands/companies/apps/people.
  Never punch down at any group; laugh at situations, corporate habits and ourselves.
- Do not explain the joke. Do not end with a moral. No hashtags or emojis in lines.
- NO REPETITION: never double a word ("Cool. Cool.", "No no no"), never echo a word or phrase from
  the line before ("Got five minutes?" -> "Five minutes, tops"), never repeat the same number or
  time in two lines, and never put on screen (banner, stamp, cut card, number) the same words a
  character says. Every line must add something new.

SCENES (what the screen shows; pick what fits, vary them):
  "pov"    : THE HOOK (first scene, always). The screen shows the office, "me" at his desk, the wall
             clock, and a dark banner with "text". The text must make the situation clear in ONE glance:
             who + when/where, max 8 words (e.g. "Friday, 4:55 PM. Laptop half closed."). The banner is
             the SETUP only: never put a character's spoken line on it (that line gets its own subtitle).
             "clock": "H:MM" when a time matters (the wall clock shows it), "mood" for me's face,
             optional "laptop_text", "highlight": [1-2 words to color yellow].
             1 short line (max 8 words), usually narrator, saying the same thing as the banner or less.
  "talk"   : characters talking in the office (the camera cuts to whoever talks). "cast": ["me"] or
             ["me","boss"] (max 2 bodies). "moods": starting mood per character. "desk": true/false
             (default true when me is in it), "laptop_text" (max 3 words on a sticky note on the laptop),
             or "sign": a short label on top. Faces react: change moods line by line ("mood", "react").
  "chat"   : a phone chat; each non-narrator line pops in as a bubble ("me" on the right).
             "chat_name": who it is (e.g. "Manager", "Mom"). Optional bubble text per line
             ("bubble") when the written text differs from what is said.
  "email"  : "from", "subject", "body" (max 35 words). Lines read it or react to it.
  "invite" : calendar invite. "title", "time" (e.g. "4:55 PM - 5:55 PM"), "organizer".
  "number" : one big number. "label" (above), "value" (e.g. "$3.17", "47 min"), optional
             "count_from" (a number to count from), "sub" (small line under), "color"
             (coral|green|blue|yellow|purple).
  "cut"    : time-skip card. "text" (e.g. "3 days later"), "color" (ink|coral|blue|purple),
             usually "lines": [] (silent, 1 s) or 1 narrator line.
  "punch"  : the final scene: "text" (the punchline or the "everyone knows" tag line, max 10
             words), optional "cast": ["me"] + "mood", optional "cta" (default "Follow for more").
  "split"  : two panels side by side, each with a character: "left" and "right" =
             {{"title": "EXPECTATION", "text": "max 8 words", "who": "me", "mood": "happy", "place": "..."}}.
             Lines get "side": "left" | "right"; the right panel is a "?" until its first line.
  "receipt": a receipt printing line by line: "store", "items": [{{"name": "Milk", "price": "$4.29",
             "at": <line index>, "bad": true for the painful ones}}], "total": "$87.40", "total_at".
  "list"   : a numbered ranking that fills in: "title", "items": [{{"text": "...", "at": <line index>}}],
             "countdown": true to number it 5..1.
A "talk" scene may have "chip": {{"n": 1, "text": "The Calculator"}}: a numbered banner ("types of people").
WHERE: "place" on the script (and optionally per scene): {places}. Pick the place the story
happens in; the office is only for work stories.
Any scene may have "stamp": 1-2 words slammed on screen on the last line ("DECLINED", "BROKE"),
and "clock": "H:MM" (the wall clock follows the story; "cut" scenes spin it to the new time).
KEEP IT DYNAMIC: characters on screen most of the time (talk/pov/punch), never two card scenes
(chat/email/invite/number) in a row, every scene 2-5 seconds, something changes every 2 seconds
(a new line, a mood change, a stamp, a cut).

LINES: {{"who": "...", "text": "what he says", "how": "acting note", "mood": "<the speaker's
face from now on>", "pause_before": 0.0, "fx": ""}}
  mood: {moods}
  fx (optional): "phone" (sounds like a call/voice note) or "echo" (dramatic).
  "react" (optional): moods of the OTHER character, e.g. {{"boss": "shocked"}}.

Reply with ONLY valid JSON:
{{"topic": "2-5 word label", "category": "{category}", "scenes": [ ... ]}}
"""


def words_for(seconds):
    return int(max(8, seconds - 3) * WORDS_PER_SEC)


def write_script(premise, category="work"):
    raw = _ask(SCRIPT_PROMPT.format(channel=CHANNEL_NAME, host=HOST_NAME, premise=premise, target=int(TARGET_SECONDS),
                                    words=words_for(TARGET_SECONDS), min_s=MIN_SECONDS, max_s=MAX_SECONDS,
                                    moods=", ".join(MOODS), category=category, places=", ".join(PLACES)), 8000,
                                    model=WRITER_MODEL)
    s = clean_script(_json(raw))
    s["premise"] = premise
    return s


PUNCHUP_PROMPT = """You are the head writer of a comedy Shorts channel. Here is a draft skit (JSON).
Make it FUNNIER and tighter without changing the format rules:
- The hook must be instantly recognisable in under 2 seconds.
- Cut every word that is not setup or joke. Lines 4-12 words. Keep at most 3 speakers.
- Every joke must be understandable from what is said or shown in THIS video (no hidden logic).
- Lines must be easy for a voice engine: no stretched words, ALL CAPS, sound words or "Ma'am".
- Make details more specific and visual. Make the punchline land on its last word.
- Keep it clean (no swearing, politics, religion, real brands or people).
- Keep the same JSON structure, scene types and fields. Keep "how" acting notes on every line.
Then reply with ONLY the improved JSON.

DRAFT:
{draft}
"""


def punch_up(script):
    raw = _ask(PUNCHUP_PROMPT.format(draft=json.dumps(script, ensure_ascii=False, indent=1)), 8000, model=WRITER_MODEL)
    s = clean_script(_json(raw))
    s["premise"] = script.get("premise", "")
    return s


def _str(v, n=200):
    return re.sub(r"\s+", " ", str(v or "")).strip()[:n]


def clean_script(s):
    """Make Claude's (or your edited) script safe to render."""
    scenes = []
    for scn in s.get("scenes") or []:
        if not isinstance(scn, dict):
            continue
        typ = scn.get("type") if scn.get("type") in SCENE_TYPES else "talk"
        out = dict(scn)
        out["type"] = typ
        lines = []
        for ln in scn.get("lines") or []:
            if not isinstance(ln, dict) or not _str(ln.get("text")):
                continue
            who = _str(ln.get("who", "me"), 20).lower() or "me"
            if who not in SPEAKERS:
                who = "narrator" if who in ("voiceover", "voice", "vo") else who
            l2 = dict(ln)
            l2["who"], l2["text"] = who, _str(ln["text"], 240)
            if l2.get("mood") and l2["mood"] not in MOODS:
                l2.pop("mood")
            try:
                l2["pause_before"] = max(0.0, min(2.0, float(ln.get("pause_before") or 0)))
            except (TypeError, ValueError):
                l2["pause_before"] = 0.0
            lines.append(l2)
        out["lines"] = lines
        if typ == "talk":
            out["cast"] = [c for c in (scn.get("cast") or []) if isinstance(c, str)][:2] or \
                          list(dict.fromkeys(l["who"] for l in lines if l["who"] not in ("narrator", "bank")))[:2] \
                          or ["me"]
        if typ != "cut" and not lines and typ != "punch":
            continue
        scenes.append(out)
    seen = set()                                   # the same sentence said twice = a writing mistake
    for scn in scenes:
        keep = []
        for ln in scn["lines"]:
            k = (ln["who"], re.sub(r"[^a-z0-9]+", " ", ln["text"].lower()).strip())
            if k not in seen:
                seen.add(k)
                keep.append(ln)
        scn["lines"] = keep
    scenes = [s_ for s_ in scenes if s_["lines"] or s_["type"] in ("cut", "punch")]
    if not scenes:
        raise ValueError("The script has no scenes.")
    s["scenes"] = scenes
    s.setdefault("topic", "Untitled")
    s.setdefault("title", s["topic"])
    return s


def word_count(script):
    return sum(len(re.sub(r"\[[^\]]*\]", "", ln["text"]).split()) for s in script["scenes"] for ln in s["lines"])


def estimate_seconds(script):
    pauses = sum(ln.get("pause_before", 0) for s in script["scenes"] for ln in s["lines"])
    return word_count(script) / WORDS_PER_SEC + len(script["scenes"]) * 0.35 + pauses + 0.9


def readable(script):
    """The RECORDING SHEET: what you read out loud, line by line."""
    out = [f"{script.get('topic', '')}".upper(), f"Premise: {script.get('premise', '')}", ""]
    n = 0
    for i, scn in enumerate(script["scenes"], 1):
        extra = ""
        for k in ("text", "title", "subject", "value", "chat_name", "stamp"):
            if scn.get(k):
                extra += f"  {k}: {scn[k]}"
        out.append(f"--- scene {i}: {scn['type'].upper()}{extra}")
        for ln in scn["lines"]:
            n += 1
            who = ln["who"]
            shift = VOICE_SHIFT.get(who, 0)
            voice = "" if abs(shift) < 0.01 else (" (deeper)" if shift < 0 else " (higher)")
            pause = f" [wait {ln['pause_before']:.1f}s]" if ln.get("pause_before") else ""
            out.append(f"{n:>2}. {who.upper()}{voice}{pause}: {ln['text']}")
            if ln.get("how"):
                out.append(f"     how: {ln['how']}")
        out.append("")
    return "\n".join(out)
