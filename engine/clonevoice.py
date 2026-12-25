"""
clonevoice.py - YOUR voice without recording: Chatterbox (free, runs on your PC, MIT license)
copies your voice from the recording in my_voices/me.wav.

Every line is made in your voice, listened to (Whisper) and remade if it said something wrong
(up to 3 takes). The result is saved as that line's "take", so it is made only once.
The other characters still get your voice deeper / higher afterwards (see VOICE_SHIFT).

Want one line to sound better? Record just that line yourself:
    python make_short.py record 1 --line 3       (your real recording always wins)
"""
import difflib
import hashlib
import re
import time
from pathlib import Path

import numpy as np

import config
from engine import audio

VOICES_DIR = config.ROOT / "my_voices"
TAKES_MAX = 5
_model = None


# ---- your voice sample ---------------------------------------------------------------
def reference():
    for ext in (".wav", ".mp3", ".m4a", ".ogg", ".flac"):
        src = VOICES_DIR / f"me{ext}"
        if src.exists():
            ref = VOICES_DIR / ".me_ref.wav"
            if not ref.exists() or ref.stat().st_mtime < src.stat().st_mtime:
                mean, peak = audio.level_db(src)
                if peak < -30:
                    raise SystemExit(f"{src.name} is almost silent. Record 10-20 seconds of you talking again.")
                audio.run_ffmpeg(["-i", str(src), "-ac", "1", "-ar", "24000", "-af",
                                  audio.TRIM + ",loudnorm=I=-18:TP=-2", str(ref)])
            return ref
    raise SystemExit(f"No voice sample. Put a 10-20 second recording of you talking in {VOICES_DIR / 'me.wav'}\n"
                     f"(or set VOICE_MODE=record in .env to record the lines yourself).")


# ---- Chatterbox ------------------------------------------------------------------------
def _stub_chinese():
    """Chatterbox imports spacy_pkuseg (Chinese only). It doesn't install on Windows without
    C++ build tools and we never speak Chinese, so stand in for it."""
    import importlib.util
    import sys
    import types
    if importlib.util.find_spec("spacy_pkuseg") is None and "spacy_pkuseg" not in sys.modules:
        mod = types.ModuleType("spacy_pkuseg")

        class pkuseg:                                    # noqa: N801
            def __init__(self, *a, **k):
                pass

            def cut(self, text):
                return list(text)

        mod.pkuseg = pkuseg
        sys.modules["spacy_pkuseg"] = mod


def _guard_short_text():
    """Chatterbox crashes on very short texts in its repeat checker: skip that step instead."""
    try:
        from chatterbox.models.t3.inference import alignment_stream_analyzer as asa
    except ImportError:
        return
    cls = asa.AlignmentStreamAnalyzer
    if getattr(cls, "_guarded", False):
        return
    original = cls.step

    def step(self, logits, *args, **kwargs):
        try:
            return original(self, logits, *args, **kwargs)
        except (IndexError, RuntimeError):
            return logits

    cls.step = step
    cls._guarded = True


def _load():
    global _model
    if _model is None:
        _stub_chinese()
        try:
            import torch
            from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        except ImportError as e:
            raise SystemExit(f"Chatterbox could not load in this Python ({e}).\n"
                             "Run  setup-voice.bat  first, then start the project with  run.bat  (see README).")
        device = "cuda" if torch.cuda.is_available() else "cpu"
        if device == "cpu":
            print("  (No NVIDIA card found: making the voice works, but slowly.)")
        print(f"  Loading the Chatterbox voice model on {device}...")
        _model = ChatterboxMultilingualTTS.from_pretrained(device=device)
        _guard_short_text()
    return _model


def _gen(model, text, ref, exaggeration):
    try:
        return model.generate(text, language_id="en", audio_prompt_path=ref, exaggeration=exaggeration,
                              cfg_weight=config.CLONE_CFG, temperature=config.CLONE_TEMPERATURE)
    except TypeError:
        return model.generate(text, language_id="en", audio_prompt_path=ref, exaggeration=exaggeration,
                              cfg_weight=config.CLONE_CFG)


# ---- text the voice can say well -------------------------------------------------------
_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
         "sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def _num(n):
    n = int(n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else "-" + _ONES[n % 10])
    if n < 1000:
        return _ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + _num(n % 100))
    if n < 1_000_000:
        return _num(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + _num(n % 1000))
    return str(n)


def speakable(text):
    t = audio.caption_text(text)
    t = re.sub(r"\b(\d{1,2}):00\b", lambda m: _num(m.group(1)), t)
    t = re.sub(r"\b(\d{1,2}):0(\d)\b", lambda m: f"{_num(m.group(1))} oh {_num(m.group(2))}", t)
    t = re.sub(r"\b(\d{1,2}):(\d\d)\b", lambda m: f"{_num(m.group(1))} {_num(m.group(2))}", t)
    t = re.sub(r"\$(\d[\d,]*)\.(\d\d)\b", lambda m: f"{_num(m.group(1).replace(',', ''))} dollars and "
                                                   f"{_num(m.group(2))} cents", t)
    t = re.sub(r"\$(\d[\d,]*)\b", lambda m: f"{_num(m.group(1).replace(',', ''))} dollars", t)
    t = re.sub(r"(\d+)%", lambda m: f"{_num(m.group(1))} percent", t)
    # "8 AM" -> "eight A.M." : the dots make the voice say the letters and stop cleanly
    t = re.sub(r"\b([AaPp])\.?\s?[Mm]\b\.?", lambda m: m.group(1).upper() + ".M.", t)
    t = re.sub(r"\.M\.\s*([.,!?])", r".M.", t)
    t = re.sub(r"\bASAP\b", "A S A P", t)
    t = re.sub(r"\b\d[\d,]*\b", lambda m: _num(m.group(0).replace(",", "")), t)
    t = re.sub(r"\s*\.\.\.\s*", ", ", t)                       # "..." makes it stumble
    t = t.replace('"', "").replace("“", "").replace("”", "")
    t = re.sub(r"\s+", " ", t).strip(" ,")
    if not t.endswith((".", "!", "?")):
        t = t.rstrip(":;,- ") + "."
    return t


def _words(text):
    return re.findall(r"[a-z']+", speakable(text).lower().replace("-", " ").replace("'", ""))


def _score(heard, wanted):
    a, b = _words(wanted), _words(heard)
    bad = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            bad += max(i2 - i1, j2 - j1)
    return bad


def _exaggeration(line):
    base = config.CLONE_EXAGGERATION
    mood = line.get("mood", "")
    how = (line.get("how") or "").lower()
    if mood in ("shocked", "angry", "happy", "nervous") or re.search(r"excit|shout|panic|yell|horrif|cheer", how):
        base += 0.15
    if mood in ("dead", "annoyed") or re.search(r"flat|deadpan|monotone|whisper|dry|tired", how):
        base -= 0.12
    return max(0.25, min(0.9, base))


def _trim_end(wav, sr):
    frame = int(sr * 0.02)
    n = wav.size // frame
    if n < 3:
        return wav
    rms = np.sqrt((wav[:n * frame].reshape(n, frame) ** 2).mean(axis=1))
    loud = np.where(rms > max(rms.max() * 0.05, 1e-4))[0]
    # quiet consonants at the end ("tops", "slides") are soft: keep 0.2 s after the last loud frame
    return wav if loud.size == 0 else wav[:min(wav.size, (loud[-1] + 10) * frame)]


def _crop_tail(wav, sr, heard, wanted):
    """Chatterbox sometimes keeps talking after the line ("Somebody hold me. Hold...").
    Cut right after the last word of the script, in the silence before the extra words."""
    want = _words(wanted)
    toks = []                                          # (token, start, end) of what was heard
    for a, b, w in heard:
        for tok in _words(w):
            toks.append((tok, a, b))
    if not want or not toks:
        return wav
    m = difflib.SequenceMatcher(None, want, [t[0] for t in toks], autojunk=False)
    last = None
    for blk in m.get_matching_blocks():
        if blk.size and blk.a + blk.size == len(want):   # only when the line's LAST word was clearly heard
            last = blk.b + blk.size - 1
    if last is None or last >= len(toks) - 1:
        return wav                                     # nothing extra after the last word
    end, nxt = toks[last][2], toks[last + 1][1]
    cut = end + min(0.25, max(0.05, (nxt - end) * 0.6))
    i = int(cut * sr)
    if i >= wav.size or i < sr * 0.3:
        return wav
    out = wav[:i].copy()
    f = min(out.size, int(sr * 0.04))
    out[-f:] *= np.linspace(1, 0, f)
    return out


def make_take(d: Path, n: int, line) -> Path:
    """Makes line n in your cloned voice and saves it as that line's take."""
    import torch
    from engine import recorder
    model = _load()
    ref = str(reference())
    text = speakable(line["text"])
    ex = _exaggeration(line)
    best = None
    tmp = d / "takes" / "_check.wav"
    tmp.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(TAKES_MAX):
        torch.manual_seed(int(hashlib.md5(f"{text}|{attempt}".encode()).hexdigest()[:8], 16))
        wav = _gen(model, text, ref, ex).squeeze().cpu().numpy().astype(np.float32)
        wav = _trim_end(wav, model.sr)
        audio.write_wav(tmp, wav, model.sr)
        heard = audio.transcribe_words(tmp, text)
        if heard is None:                              # no Whisper: can't check, keep the first take
            best = (0, wav, "")
            break
        cropped = _crop_tail(wav, model.sr, heard, line["text"])
        if cropped.size != wav.size:                   # listen again: the cut must keep every word
            wav = cropped
            audio.write_wav(tmp, wav, model.sr)
            heard = audio.transcribe_words(tmp, text) or heard
        said = " ".join(w for _, _, w in heard)
        score = _score(said, line["text"])
        expected = 0.5 + len(text.split()) * 0.45
        if len(wav) / model.sr > expected * 2:          # babbling / long silences: try again
            score += 3
        if best is None or score < best[0]:
            best = (score, wav, said)
        if score == 0:
            break
    tmp.unlink(missing_ok=True)
    if best[0] > 0:
        print(f"    (best take differs a little: heard '{best[2]}'. Re-record it yourself if it bugs you: "
              f"record {d.name[:3]} --line {n})")
    path = d / "takes" / f"{n:02}_ai_{line.get('who', 'me')}_{int(time.time() * 1000) % 10 ** 8}.wav"
    audio.write_wav(path, best[1], model.sr)
    recorder._register(d, line, path)
    return path


def make_missing(d: Path, script, log=print):
    from engine import recorder
    todo = recorder.missing(d, script)
    if not todo:
        return
    log(f"Making {len(todo)} line(s) in your voice (Chatterbox, from my_voices/me.wav)...")
    for i, (n, si, ln) in enumerate(todo, 1):
        log(f"  {i}/{len(todo)}  {ln.get('who', 'me').upper()}: {audio.caption_text(ln['text'])}")
        make_take(d, n, ln)
