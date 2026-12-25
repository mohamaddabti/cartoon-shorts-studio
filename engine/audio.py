"""
audio.py - turns YOUR raw recordings into clean, punchy voice lines.

For every line:
  1. clean it: cut the silence at the start/end, remove low rumble and room hiss,
     even out the volume (so it sounds like a podcast mic, not a laptop)
  2. give the character their voice: your voice shifted a few semitones up or down
     (boss deeper, coworker/HR/mom higher) so viewers hear who is talking
  3. optional effect for that line: "phone" (sounds like a call) or "echo" (dramatic)
  4. find the time of every word (for the captions) with Whisper, free on your PC

Everything is cached in the video's audio folder, so rendering again is instant.
"""
import hashlib
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

import config
from engine import tools

SR = 44100
TAG = re.compile(r"\[[^\]]{1,30}\]")
_whisper = {"model": None, "failed": False}


def caption_text(text):
    return re.sub(r"\s+", " ", TAG.sub("", text or "")).strip()


def norm_key(text):
    return re.sub(r"[^a-z0-9 ]+", "", caption_text(text).lower().replace("-", " ")).strip()


def run_ffmpeg(args):
    r = subprocess.run([tools.ffmpeg(), "-y", "-v", "error", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg failed: " + r.stderr[-800:])


def read_pcm(path) -> np.ndarray:
    out = subprocess.run([tools.ffmpeg(), "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR),
                          "-"], capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.int16).astype(np.float32) / 32768.0


def write_wav(path, samples: np.ndarray, sr=SR):
    data = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(data.tobytes())


def level_db(path):
    """(mean dB, peak dB) of a recording."""
    out = subprocess.run([tools.ffmpeg(), "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    mean = re.search(r"mean_volume: (-?[\d.]+) dB", out)
    peak = re.search(r"max_volume: (-?[\d.]+) dB", out)
    return (float(mean.group(1)) if mean else -99.0), (float(peak.group(1)) if peak else -99.0)


# ---- 1 + 2 + 3: clean, character voice, effect -----------------------------------------
TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,"
        "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15,areverse")


def clean(take: Path, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    st = take.stat()
    ai = "_ai_" in take.name                         # made by the voice clone (not a real recording)
    key = hashlib.sha1(f"{take.name}|{st.st_size}|{st.st_mtime_ns}|{config.NOISE_REDUCTION}|"
                       f"{config.CLONE_SPEED}|v5".encode()).hexdigest()[:14]
    out = out_dir / f"clean_{key}.wav"
    if out.exists() and out.stat().st_size > 2000:
        return out
    chain = ["highpass=f=70"]
    if config.NOISE_REDUCTION and not ai:
        chain.append("afftdn=nf=-32:nr=14")
    if ai and abs(config.CLONE_SPEED - 1) > 0.01:
        chain.append(f"atempo={config.CLONE_SPEED:.3f}")          # snappier comedy delivery
    chain += [TRIM, "acompressor=threshold=-20dB:ratio=3:attack=5:release=90:makeup=2"]
    if ai:                                            # a touch of mic presence + tiny room: less "synthetic"
        chain += ["equalizer=f=180:t=q:w=1.2:g=1.5", "equalizer=f=3200:t=q:w=1.4:g=2",
                  "aecho=0.85:0.3:17|31:0.07|0.045"]
    chain.append("loudnorm=I=-15:TP=-1.5:LRA=7")
    tmp = out_dir / f"_tmp_{key}.wav"
    run_ffmpeg(["-i", str(take), "-ac", "1", "-af", ",".join(chain), "-ar", str(SR), str(tmp)])
    x = read_pcm(tmp)
    tmp.unlink(missing_ok=True)
    x = tighten_pauses(x, max_gap=0.45 if ai else 0.55, keep=0.32)
    x = soft_edges(x)
    if len(x) < SR * 0.15:
        raise SystemExit(f"The take {take.name} is (almost) silent after cleaning. Make/record that line again.")
    write_wav(out, x)
    return out


def _frames_rms(x, hop):
    n = max(1, len(x) // hop)
    return np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12)


def tighten_pauses(x, max_gap=0.25, keep=0.15):
    """Long silences INSIDE a line (the voice 'thinking') are shortened: it sounds alive, not slow."""
    hop = SR // 100
    rms = _frames_rms(x, hop)
    thr = max(rms.max() * 0.03, 0.003)          # low, so soft consonants ("s", "f", "th") never count as silence
    quiet = rms < thr
    out, i, n = [], 0, len(quiet)
    last = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]:
                j += 1
            if (j - i) * hop > max_gap * SR and i > 0 and j < n:
                half = int(keep * SR / 2)
                a, b = i * hop + half, j * hop - half
                seg = x[last:a].copy()
                f = min(len(seg), int(SR * 0.025))
                if f:
                    seg[-f:] *= np.linspace(1, 0, f)
                out.append(seg)
                last = b
                nxt = x[b:b + int(SR * 0.025)]
                if len(nxt):
                    x[b:b + len(nxt)] *= np.linspace(0, 1, len(nxt))
            i = j
        else:
            i += 1
    out.append(x[last:])
    return np.concatenate(out)


def soft_edges(x, fade_in=0.008, fade_out=0.045):
    """No clicks: a tiny fade in and a soft fade out, plus a breath of silence at the end."""
    x = x.copy()
    a, b = int(SR * fade_in), int(SR * fade_out)
    if len(x) > a + b:
        x[:a] *= np.linspace(0, 1, a)
        x[-b:] *= np.linspace(1, 0, b)
    return np.concatenate([x, np.zeros(int(SR * 0.06), dtype=np.float32)])


def voiced_spans(x):
    hop = SR // 100
    rms = _frames_rms(x, hop)
    thr = max(rms.max() * 0.06, 0.004)
    spans, start = [], None
    for i, v in enumerate(rms > thr):
        if v and start is None:
            start = i
        if not v and start is not None:
            if i - start >= 3:
                spans.append((start * hop / SR, i * hop / SR))
            start = None
    if start is not None:
        spans.append((start * hop / SR, len(rms) * hop / SR))
    return spans


def estimate_on_speech(text, x):
    """No Whisper: put the words on the parts where there IS sound (not spread evenly)."""
    toks = caption_text(text).split()
    spans = voiced_spans(x)
    if not toks or not spans:
        return estimate_words(text, 0.03, max(0.2, len(x) / SR - 0.08))
    total = sum(b - a for a, b in spans)
    weights = [len(t) + 1 for t in toks]
    wsum = sum(weights)

    def at(p):                                        # p = 0..1 of the speaking time -> seconds
        rem = p * total
        for a, b in spans:
            if rem <= b - a:
                return a + rem
            rem -= b - a
        return spans[-1][1]

    out, acc = [], 0
    for tok, w in zip(toks, weights):
        t0, t1 = at(acc / wsum), at((acc + w) / wsum)
        out.append((round(t0, 3), round(max(t1, t0 + 0.08), 3), tok))
        acc += w
    return out


def room_tone(n):
    """Very quiet office air under everything (-55 dB), so pauses never sound like dead air."""
    rng = np.random.default_rng(11)
    w = rng.standard_normal(n + 64).astype(np.float32)
    b = np.convolve(w, np.ones(24, dtype=np.float32) / 24, mode="same")[:n]   # darker noise
    return b * 0.0045


def character_voice(clean_wav: Path, who: str, fx: str, out_dir: Path) -> Path:
    semis = float(config.VOICE_SHIFT.get(who, 0))
    fx = (fx or "").strip().lower()
    key = hashlib.sha1(f"{clean_wav.name}|{semis}|{fx}".encode()).hexdigest()[:14]
    out = out_dir / f"voice_{key}.wav"
    if out.exists() and out.stat().st_size > 2000:
        return out
    chain = []
    if abs(semis) > 0.01:
        r = 2 ** (semis / 12)
        chain.append(f"asetrate={SR * r:.0f},aresample={SR},atempo={1 / r:.5f}")
    if fx == "phone":
        chain.append("highpass=f=380,lowpass=f=3300,acompressor=threshold=-18dB:ratio=4,volume=1.5")
    elif fx == "echo":
        chain.append("aecho=0.8:0.55:140:0.32")
    elif fx == "whisper":
        chain.append("volume=0.75")
    if not chain:
        return clean_wav
    run_ffmpeg(["-i", str(clean_wav), "-af", ",".join(chain), "-ar", str(SR), str(out)])
    return out


# ---- 4: word times -------------------------------------------------------------------
def _model():
    """faster-whisper if installed; otherwise the Whisper from transformers
    (WHISPER_HF_MODEL). None if neither works."""
    if _whisper["model"] is None and not _whisper["failed"]:
        if config.WORD_TIMING != "whisper":
            _whisper["failed"] = True
            return None
        try:
            from faster_whisper import WhisperModel
            print(f"  (loading Whisper '{config.WHISPER_MODEL}' to check the voice and time the captions)")
            _whisper["model"] = ("fw", WhisperModel(config.WHISPER_MODEL, device="cpu", compute_type="int8"))
        except Exception as e1:
            try:
                import torch
                from transformers import pipeline
                print("  (loading Whisper (transformers) to check the voice and time the captions)")
                _whisper["model"] = ("hf", pipeline("automatic-speech-recognition", model=config.WHISPER_HF_MODEL,
                                                    device=0 if torch.cuda.is_available() else -1))
            except Exception as e2:
                print(f"  (Whisper is not available ({type(e1).__name__} / {type(e2).__name__}): the voice can't be\n"
                      f"   double-checked and captions use estimated timing. Fix: python -m pip install faster-whisper)")
                _whisper["failed"] = True
    return _whisper["model"]


def transcribe_words(path, prompt=None):
    """-> [(start, end, word)] or None"""
    m = _model()
    if m is None:
        return None
    kind, model = m
    out = []
    if kind == "fw":
        segs, _ = model.transcribe(str(path), language="en", word_timestamps=True, initial_prompt=prompt,
                                   vad_filter=False, beam_size=5)
        for s in segs:
            for w in (s.words or []):
                out.append((round(w.start, 3), round(w.end, 3), w.word.strip()))
        return out
    x = read_pcm(path)
    idx = np.arange(0, len(x), SR / 16000)
    x16 = np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    kw = {} if config.WHISPER_HF_MODEL.endswith(".en") else {"generate_kwargs": {"language": "en", "task": "transcribe"}}
    res = model({"raw": x16, "sampling_rate": 16000}, return_timestamps="word", **kw)
    for c in res.get("chunks", []):
        a, b = (c.get("timestamp") or (None, None))
        if a is None:
            continue
        out.append((round(a, 3), round(b if b is not None else a + 0.3, 3), c["text"].strip()))
    return out


def estimate_words(text, t0, t1):
    toks = caption_text(text).split()
    if not toks:
        return []
    total = sum(len(t) + 1 for t in toks)
    out, t = [], t0
    span = max(0.1, t1 - t0)
    for tok in toks:
        d = span * (len(tok) + 1) / total
        out.append((round(t, 3), round(t + d, 3), tok))
        t += d
    return out


def word_times(clean_wav: Path, text: str, duration: float):
    """Word times for the script's own words (so captions are spelled exactly like the script)."""
    meta = clean_wav.with_suffix(".words.json")
    key = norm_key(text)
    if meta.exists():
        data = json.loads(meta.read_text(encoding="utf-8"))
        if data.get("key") == key:
            return [tuple(x) for x in data["words"]]
    toks = caption_text(text).split()
    heard = transcribe_words(clean_wav, caption_text(text))
    if heard and len(heard) == len(toks):
        words = [(a, b, tok) for (a, b, _), tok in zip(heard, toks)]
    elif heard:
        x = read_pcm(clean_wav)
        a, b = max(0, heard[0][0] - 0.05), heard[-1][1] + 0.05
        words = [(round(p + a, 3), round(q + a, 3), w) for p, q, w in
                 estimate_on_speech(text, x[int(a * SR):int(b * SR)])]
    else:
        words = estimate_on_speech(text, read_pcm(clean_wav))
    if heard is not None:
        meta.write_text(json.dumps({"key": key, "words": words}), encoding="utf-8")
    return words


# ---- mouth movement ------------------------------------------------------------------
def envelope(samples: np.ndarray, fps: int):
    """Loudness per video frame, 0..1 (drives the mouths)."""
    hop = SR // fps
    n = max(1, len(samples) // hop)
    rms = np.sqrt(np.mean(samples[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-9)
    ref = np.percentile(rms, 92) if n > 3 else rms.max()
    lvl = np.clip(rms / (ref + 1e-6), 0, 1)
    lvl[lvl < 0.18] = 0
    sm = np.convolve(lvl, [0.25, 0.5, 0.25], mode="same")
    return sm.tolist()


# ---- sound effects (made with math, so no copyright problems) --------------------------
def _t(sec):
    return np.arange(int(SR * sec)) / SR


def sfx(name) -> np.ndarray:
    rng = np.random.default_rng(7)
    if name == "pop":
        t = _t(0.09)
        f = 500 + 900 * t / t[-1]
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 45)
    elif name == "ding":
        t = _t(0.6)
        s = (np.sin(2 * np.pi * 1318 * t) + 0.6 * np.sin(2 * np.pi * 1976 * t)) * np.exp(-t * 7) * 0.6
    elif name == "whoosh":
        t = _t(0.38)
        n = rng.standard_normal(len(t))
        n = np.convolve(n, np.ones(12) / 12, mode="same")
        s = n * np.sin(np.pi * t / t[-1]) ** 2 * 1.4
    elif name == "thud":
        t = _t(0.35)
        f = 110 - 60 * t / t[-1]
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)
        s[:300] += rng.standard_normal(300) * np.linspace(0.6, 0, 300)
    elif name == "boom":
        t = _t(0.9)
        f = 70 - 30 * t / t[-1]
        s = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t * 5)
    else:
        return np.zeros(1, dtype=np.float32)
    fade = min(len(s), 200)
    s[-fade:] *= np.linspace(1, 0, fade)
    return (s / (np.abs(s).max() + 1e-9) * 0.9).astype(np.float32)
