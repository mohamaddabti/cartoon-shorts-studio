"""
config.py - all settings in one place. Values come from the .env file.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

VIDEOS_DIR = ROOT / "videos"          # one folder per video
MUSIC_DIR = ROOT / "music"            # optional background music (one file)
IDEAS_FILE = ROOT / "ideas.json"      # the idea list Claude writes for you


def _f(name, default):
    try:
        return float(os.getenv(name, default))
    except ValueError:
        return float(default)


def _b(name, default):
    return os.getenv(name, default).strip().lower() in ("1", "true", "yes")


# ---- Channel ------------------------------------------------------------------------
CHANNEL_NAME = os.getenv("CHANNEL_NAME", "My Comedy Shorts").strip()
CHANNEL_TAGLINE = os.getenv("CHANNEL_TAGLINE", "Work, money and adult life. Things everyone thinks but nobody says.").strip()
CHANNEL_HANDLE = os.getenv("CHANNEL_HANDLE", "").strip()
HOST_NAME = os.getenv("HOST_NAME", "Office Guy").strip()      # the recurring "me" character

# ---- Claude -------------------------------------------------------------------------
WRITER_MODEL = os.getenv("WRITER_MODEL", "claude-opus-5-5")         # writes the jokes (best one = funnier)
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")  # titles, descriptions, idea lists
TARGET_SECONDS = _f("TARGET_SECONDS", 30)       # aim for this length
MIN_SECONDS, MAX_SECONDS = 12, 45               # the sweet spot for this kind of Short is 15-35 s

# ---- Your voice ---------------------------------------------------------------------
# clone  = lines are made in YOUR voice by Chatterbox from my_voices/me.wav (no recording)
# record = you record every line yourself
VOICE_MODE = os.getenv("VOICE_MODE", "clone").strip().lower()
CLONE_EXAGGERATION = _f("CLONE_EXAGGERATION", 0.6)    # 0.3 calm ... 0.8 very animated
CLONE_SPEED = _f("CLONE_SPEED", 0.95)                  # 1.0 = natural; lower = slower, easier to follow
CLONE_CFG = _f("CLONE_CFG", 0.5)                       # higher = clearer, steadier
CLONE_TEMPERATURE = _f("CLONE_TEMPERATURE", 0.7)
# Other characters get your voice a little
# higher or lower so viewers can tell them apart. Semitones: -3 = deeper, +3 = higher.
VOICE_SHIFT = {
    "me": _f("SHIFT_ME", 0), "narrator": _f("SHIFT_NARRATOR", 0),
    "boss": _f("SHIFT_BOSS", -3), "coworker": _f("SHIFT_COWORKER", 2.5), "hr": _f("SHIFT_HR", 3.5),
    "mom": _f("SHIFT_MOM", 4.5), "friend": _f("SHIFT_FRIEND", 1.5), "client": _f("SHIFT_CLIENT", -1.5),
    "wife": _f("SHIFT_WIFE", 4), "bank": _f("SHIFT_BANK", -2),
    "dad": _f("SHIFT_DAD", -2.5), "landlord": _f("SHIFT_LANDLORD", -2), "cashier": _f("SHIFT_CASHIER", 2),
    "roommate": _f("SHIFT_ROOMMATE", 3), "date": _f("SHIFT_DATE", 4), "brain": _f("SHIFT_BRAIN", 1.5),
}
NOISE_REDUCTION = _b("NOISE_REDUCTION", "true")   # removes fan / room hiss from your recordings
SAMPLE_RATE = 48000                                # recording quality
MIC_DEVICE = os.getenv("MIC_DEVICE", "").strip()   # empty = Windows default microphone
# whisper = exact word times for the captions (free, runs on your PC) | estimate = by word length
WORD_TIMING = os.getenv("WORD_TIMING", "whisper").strip().lower()
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base.en").strip()
# used when faster-whisper is not installed (transformers version): "small" hears cut-off words much better
WHISPER_HF_MODEL = os.getenv("WHISPER_HF_MODEL", "openai/whisper-small").strip()

LINE_GAP = _f("LINE_GAP", 0.35)        # breathing room between two lines (seconds)
SCENE_GAP = _f("SCENE_GAP", 0.3)       # extra pause when the scene changes

# ---- Video --------------------------------------------------------------------------
FPS = int(_f("FPS", 30))
MUSIC_VOLUME = _f("MUSIC_VOLUME", 0.07)
SFX_VOLUME = _f("SFX_VOLUME", 0.45)              # pops, dings, whooshes (0 = off)
BURN_CAPTIONS = _b("BURN_CAPTIONS", "true")

# ---- YouTube ------------------------------------------------------------------------
YOUTUBE_PRIVACY = os.getenv("YOUTUBE_PRIVACY", "private")
YOUTUBE_CATEGORY_ID = os.getenv("YOUTUBE_CATEGORY_ID", "23")   # 23 = Comedy
MADE_FOR_KIDS = _b("MADE_FOR_KIDS", "false")
SYNTHETIC_MEDIA = _b("SYNTHETIC_MEDIA", "false")               # your real voice, cartoon characters
CLIENT_SECRET_FILE = ROOT / "client_secret.json"
TOKEN_FILE = ROOT / "token.json"
