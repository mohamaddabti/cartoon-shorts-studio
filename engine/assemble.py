"""
assemble.py - builds the Short from the script + your recordings.

  1. every line: your take -> cleaned -> character voice -> word times + mouth movement
  2. all lines go on one timeline with snappy comedy timing (tiny gaps, "pause_before" for beats)
  3. sound effects (pops, dings, whooshes, stamp thuds) + optional music, ducked under the voice
  4. every frame is drawn and sent straight into ffmpeg -> short.mp4 (1080x1920)
"""
import math
import re
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image

import config
from config import BURN_CAPTIONS, CHANNEL_HANDLE, FPS, MUSIC_DIR, MUSIC_VOLUME, SFX_VOLUME
from engine import audio, recorder, tools
from gfx import captions as cap
from gfx.scenes import Scene, show_caption
from gfx import office
from gfx.style import H, W

SR = audio.SR
LINE_GAP = config.LINE_GAP
SCENE_GAP = config.SCENE_GAP
TAIL = 0.12
END_HOLD = 1.4
MIN_SCENE = {"pov": 1.5, "cut": 1.1, "number": 1.6, "punch": 2.2, "email": 2.0, "invite": 2.0, "chat": 1.2,
             "talk": 1.0}


def _fmt(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def _line_audio(d, ln, silent):
    """-> (samples, words_rel, envelope)"""
    work = d / "audio"
    work.mkdir(parents=True, exist_ok=True)
    take = recorder.take_for(d, ln)
    if take is None:
        if not silent:
            raise SystemExit(f"Line not recorded yet: \"{ln['text']}\"\nRun: python make_short.py record {d.name[:3]}"
                             f"  (or set VOICE_MODE=clone in .env)")
        secs = max(0.7, len(audio.caption_text(ln["text"]).split()) / 2.7)
        samples = np.zeros(int(secs * SR), dtype=np.float32)
        words = audio.estimate_words(ln["text"], 0.05, secs - 0.05)
        fake = (np.abs(np.sin(np.arange(int(secs * FPS)) * 1.9)) * 0.9).tolist()   # mouths still move
        return samples, words, fake
    clean = audio.clean(take, work)
    voice = audio.character_voice(clean, ln.get("who", "me"), ln.get("fx", ""), work)
    samples = audio.read_pcm(voice)
    words = audio.word_times(clean, ln["text"], len(samples) / SR)
    return samples, words, audio.envelope(samples, FPS)


def make_timeline(script, d, silent=False, log=print):
    lines = recorder.all_lines(script)
    log(f"Voice: {len(lines)} lines (cleaning your takes, character voices, word timing)...")
    timeline, parts, sfx, words_all = [], [], [], []
    t = 0.0
    for si, scn in enumerate(script["scenes"]):
        start = t
        kind = scn["type"]
        quiet = scn.get("sfx") == "none"
        if not quiet and si > 0:
            sfx.append((start - 0.05, "whoosh", 0.8 if kind in ("cut", "number") else 0.35))
        if not quiet and kind in ("email", "invite"):
            sfx.append((start + 0.05, "ding", 0.7))
        if not quiet and kind == "pov" and si == 0:
            sfx.append((start + 0.02, "pop", 0.8))
        scene_lines = []
        if not quiet and si > 0 and scn["lines"]:
            t += 0.12                                  # let the whoosh finish before the first word
        for j, ln in enumerate(scn["lines"]):
            if j > 0:
                t += LINE_GAP
            t += float(ln.get("pause_before", 0) or 0)
            samples, words, env = _line_audio(d, ln, silent)
            dur = len(samples) / SR
            parts.append((t, samples))
            who = ln.get("who", "me")
            if kind == "chat" and who != "narrator" and not quiet:
                sfx.append((t - 0.03, "pop" if who == "me" else "ding", 0.55 if who == "me" else 0.45))
            if show_caption(scn, ln):
                words_all += [(a + t, b + t, w, who, len(parts)) for a, b, w in words]
            scene_lines.append((t - start, dur, who, env, ln))
            t += dur
        if not scn["lines"]:
            t += float(scn.get("seconds", 1.2))
        t += TAIL
        t = max(t, start + MIN_SCENE.get(kind, 1.0))
        if scn.get("stamp") and scene_lines and not quiet:
            at = scene_lines[min(int(scn.get("stamp_at", len(scene_lines) - 1)), len(scene_lines) - 1)][0]
            sfx.append((start + at, "thud", 1.0))
        timeline.append((scn, start, t - start, scene_lines))
        if si < len(script["scenes"]) - 1:
            t += SCENE_GAP
    total = t + END_HOLD
    sc, st, du, sl = timeline[-1]
    timeline[-1] = (sc, st, du + END_HOLD, sl)
    return timeline, parts, sfx, words_all, total


def _mix(parts, sfx_events, total, out_wav: Path):
    buf = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for start, s in parts:
        i0 = int(start * SR)
        buf[i0:i0 + len(s)] += s[:len(buf) - i0]
    if SFX_VOLUME > 0:
        cache = {}
        for at, name, vol in sfx_events:
            s = cache.setdefault(name, audio.sfx(name))
            i0 = max(0, int(at * SR))
            seg = s[:len(buf) - i0] * vol * SFX_VOLUME
            buf[i0:i0 + len(seg)] += seg
    buf = buf[:int(total * SR)]
    buf += audio.room_tone(len(buf))          # quiet office air: no "dead" digital silence between lines
    peak = np.abs(buf).max()
    if peak > 0.98:
        buf *= 0.98 / peak
    audio.write_wav(out_wav, buf)


def _clocks(script):
    """The wall clock follows the story: each scene shows the last time mentioned so far."""
    last, evening = None, False
    for scn in script["scenes"]:
        scn["_place"] = scn.get("place") or script.get("place") or "office"     # where it happens
        fields = [str(scn.get(k, "")) for k in ("clock", "text", "time", "title", "label", "value")]
        fields += [ln["text"] for ln in scn["lines"] if ln.get("who") == "narrator"]
        hm = None
        for f in fields:
            hm = office.parse_time(f)
            if hm:
                evening = office.is_evening(f) or (evening and not re.search(r"\bAM\b", f, re.I))
                break
        scn["_clock_prev"] = last
        if hm and scn["type"] in ("pov", "cut", "talk", "punch") or (hm and last is None):
            last = hm
        scn["_clock"] = last
        scn["_evening"] = evening


def _camera(frame, z, fx, fy, sx, sy):
    """Zoom towards (fx, fy) and shake."""
    if abs(z - 1) < 0.003 and abs(sx) < 0.5 and abs(sy) < 0.5:
        return frame
    cw, ch = W / z, H / z
    x0 = min(max(fx - cw / 2, 0), W - cw) - sx / z
    y0 = min(max(fy - ch / 2, 0), H - ch) - sy / z
    x0, y0 = min(max(x0, 0), W - cw), min(max(y0, 0), H - ch)
    return frame.transform((W, H), Image.Transform.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)


def build(script, d: Path, silent=False, log=print, out_name="short.mp4"):
    build_dir = d / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    if not silent and config.VOICE_MODE == "clone":
        from engine import clonevoice
        clonevoice.make_missing(d, script, log)
    _clocks(script)
    timeline, parts, sfx_events, words, total = make_timeline(script, d, silent, log)
    log(f"Length: {total:.1f} s")

    voice_wav = build_dir / "voice.wav"
    _mix(parts, sfx_events, total, voice_wav)
    audio_file = voice_wav
    music = next((p for p in sorted(MUSIC_DIR.glob("*")) if p.suffix.lower() in (".mp3", ".m4a", ".wav", ".ogg")),
                 None) if MUSIC_DIR.exists() else None
    if music:
        log(f"Mixing background music: {music.name}")
        audio_file = build_dir / "audio.m4a"
        fade = max(0.0, total - 1.5)
        flt = (f"[0:a]asplit=2[v1][v2];"
               f"[1:a]volume={MUSIC_VOLUME},afade=t=in:d=0.5,afade=t=out:st={fade:.2f}:d=1.5[m];"
               f"[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];"
               f"[v1][md]amix=inputs=2:duration=first:normalize=0[a]")
        subprocess.run([tools.ffmpeg(), "-y", "-v", "error", "-i", str(voice_wav), "-stream_loop", "-1",
                        "-i", str(music), "-filter_complex", flt, "-map", "[a]", "-t", f"{total:.2f}",
                        "-c:a", "aac", "-b:a", "192k", str(audio_file)], check=True)

    groups = cap.line_groups(words)
    out = build_dir / out_name
    log(f"Drawing the video ({W}x{H}, {math.ceil(total * FPS)} frames)...")
    cmd = [tools.ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(audio_file), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", "-t", f"{total:.3f}", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    top = cap.top_layer(CHANNEL_HANDLE)
    n_frames = int(math.ceil(total * FPS))
    state, scene_obj, si, t0 = {}, None, -1, time.time()
    try:
        for fi in range(n_frames):
            t = fi / FPS
            k = si
            while k + 1 < len(timeline) and t >= timeline[k + 1][1]:
                k += 1
            k = max(k, 0)
            scn, start, dur, lines = timeline[k]
            if k != si:
                si = k
                scene_obj = Scene(scn, dur, lines, FPS)
                log(f"  scene {si + 1}/{len(timeline)} ({scn['type']})  [{time.time() - t0:.0f} s]")
            frame = scene_obj.background().copy()
            scene_obj.draw(frame, t - start)
            frame = _camera(frame, *scene_obj.camera(t - start))
            frame.alpha_composite(top, (0, 0))
            if BURN_CAPTIONS:
                cap.draw_rows(frame, groups, t, state)
            cap.progress(frame, t / total)
            proc.stdin.write(frame.convert("RGB").tobytes())
        proc.stdin.close()
    except BrokenPipeError:
        pass
    err = proc.stderr.read().decode(errors="replace")
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg failed:\n" + err[-1500:])

    srt = []
    for n, (a, b, g) in enumerate(groups, 1):
        srt.append(f"{n}\n{_fmt(a)} --> {_fmt(b)}\n{' '.join(x[2] for x in g)}\n")
    (build_dir / "subtitles.srt").write_text("\n".join(srt), encoding="utf-8")
    return {"video": out, "duration": total, "build_dir": build_dir}
