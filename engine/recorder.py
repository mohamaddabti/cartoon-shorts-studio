"""
recorder.py - you record the lines yourself (free, and it sounds like a real person).

Two ways:
  A) record   : the program shows one line at a time. Press Enter, say it, press Enter.
                You hear it back: keep it or redo it. Only missing lines are asked.
  B) import   : record the whole script in one go on your phone (any app), copy the
                file to the PC, and the program cuts it into lines by itself (Whisper).

Takes are saved in videos/<video>/takes/ and matched to lines by their TEXT, so if you edit
one line in script.json, only that line needs a new take.
"""
import difflib
import json
import re
import time
from pathlib import Path

import numpy as np

import config
from engine import audio

SHIFT_NOTE = {True: "your voice will be made DEEPER", False: "your voice will be made HIGHER"}


def all_lines(script):
    out, n = [], 0
    for si, scn in enumerate(script["scenes"]):
        for ln in scn["lines"]:
            n += 1
            out.append((n, si, ln))
    return out


def _index_path(d):
    return d / "takes" / "takes.json"


def load_index(d):
    p = _index_path(d)
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            return {}
    return {}


def save_index(d, idx):
    _index_path(d).parent.mkdir(parents=True, exist_ok=True)
    _index_path(d).write_text(json.dumps(idx, indent=1, ensure_ascii=False), encoding="utf-8")


def take_for(d, line, idx=None):
    idx = load_index(d) if idx is None else idx
    name = idx.get(audio.norm_key(line["text"]))
    if name and (d / "takes" / name).exists():
        return d / "takes" / name
    return None


def missing(d, script):
    idx = load_index(d)
    return [(n, si, ln) for n, si, ln in all_lines(script) if take_for(d, ln, idx) is None]


def _register(d, line, path: Path):
    idx = load_index(d)
    idx[audio.norm_key(line["text"])] = path.name
    save_index(d, idx)


def _take_name(n, who):
    return f"{n:02}_{re.sub(r'[^a-z]+', '', who.lower()) or 'line'}_{int(time.time() * 1000) % 10 ** 8}.wav"


# =====================================================================================
#  A) record line by line
# =====================================================================================
def _sd():
    try:
        import sounddevice as sd
        return sd
    except Exception as e:
        raise SystemExit(f"Recording needs the sounddevice package: python -m pip install sounddevice\n({e})")


def _device(sd):
    if not config.MIC_DEVICE:
        return None
    if config.MIC_DEVICE.isdigit():
        return int(config.MIC_DEVICE)
    for i, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] > 0 and config.MIC_DEVICE.lower() in dev["name"].lower():
            return i
    print(f"  (MIC_DEVICE '{config.MIC_DEVICE}' not found, using the default microphone)")
    return None


def list_mics():
    sd = _sd()
    default_in = sd.default.device[0] if isinstance(sd.default.device, (list, tuple)) else sd.default.device
    print("Microphones (put the number or part of the name in MIC_DEVICE in .env):\n")
    for i, dev in enumerate(sd.query_devices()):
        if dev["max_input_channels"] > 0:
            print(f"  {i:>2}. {dev['name']}{'   <- default' if i == default_in else ''}")


def _capture(sd, dev):
    chunks = []

    def cb(indata, frames, t, status):
        chunks.append(indata.copy())

    with sd.InputStream(samplerate=config.SAMPLE_RATE, channels=1, dtype="float32", device=dev, callback=cb):
        input("   ●  RECORDING... say the line, then press Enter to stop ")
    data = np.concatenate(chunks)[:, 0] if chunks else np.zeros(1, dtype=np.float32)
    return data


def _show(n, total, ln, scene_type):
    who = ln.get("who", "me")
    shift = config.VOICE_SHIFT.get(who, 0)
    print("\n" + "-" * 64)
    print(f" Line {n} of {total}    {who.upper()}" + (f"   ({SHIFT_NOTE[shift < 0]})" if abs(shift) > 0.01 else ""))
    if ln.get("how"):
        print(f" How to say it: {ln['how']}")
    if ln.get("fx"):
        print(f" Effect added later: {ln['fx']}")
    print(f"\n   >>  {audio.caption_text(ln['text'])}\n")


def record(d, script, only=None, redo=False):
    sd = _sd()
    dev = _device(sd)
    lines = all_lines(script)
    idx = load_index(d)
    if only:
        todo = [x for x in lines if x[0] in only]
    elif redo:
        todo = lines
    else:
        todo = [x for x in lines if take_for(d, x[2], idx) is None]
    if not todo:
        print("Every line already has a take. (To redo one: python make_short.py record <video> --line 3)")
        return True
    (d / "takes").mkdir(parents=True, exist_ok=True)
    print(f"\nRECORDING {len(todo)} line(s).  Tips: phone/headset mic close to your mouth, quiet room,")
    print("act it out (big energy reads well in Shorts). Wait half a second after Enter before talking.")
    print("Keys at each line:  Enter = start   s = skip   q = quit (your takes so far are saved)")
    for n, si, ln in todo:
        scn = script["scenes"][si]
        while True:
            _show(n, len(lines), ln, scn["type"])
            k = input(" [Enter] start   s skip   q quit > ").strip().lower()
            if k == "q":
                return False
            if k == "s":
                break
            data = _capture(sd, dev)
            peak = 20 * np.log10(np.abs(data).max() + 1e-9)
            secs = len(data) / config.SAMPLE_RATE
            if secs < 0.4:
                print("   That was too short. Try again.")
                continue
            if peak < -40:
                print(f"   I heard almost nothing (loudest {peak:.0f} dB). Check Windows Settings > System > Sound > "
                      f"Input,\n   or run: python make_short.py mics")
                continue
            if peak > -0.3:
                print("   (A bit too loud, it clipped. Move back from the mic a little if it sounds crunchy.)")
            sd.play(data, config.SAMPLE_RATE)
            choice = ""
            while True:
                choice = input("   Playing it back.  [Enter] keep   r redo   p play again > ").strip().lower()
                if choice == "p":
                    sd.play(data, config.SAMPLE_RATE)
                    continue
                break
            sd.stop()
            if choice == "r":
                continue
            path = d / "takes" / _take_name(n, ln.get("who", "me"))
            audio.write_wav(path, data, config.SAMPLE_RATE)
            _register(d, ln, path)
            print(f"   Saved ({secs:.1f} s).")
            break
    left = missing(d, script)
    if left:
        print(f"\n{len(left)} line(s) still need a take: {', '.join(str(n) for n, _, _ in left)}")
        return False
    print("\nAll lines recorded.")
    return True


# =====================================================================================
#  B) one full recording (phone) -> cut into lines
# =====================================================================================
def _norm_tok(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def import_full(d, script, file: Path):
    if not file.exists():
        raise SystemExit(f"File not found: {file}")
    work = d / "takes"
    work.mkdir(parents=True, exist_ok=True)
    wav = work / "_full_take.wav"
    audio.run_ffmpeg(["-i", str(file), "-ac", "1", "-ar", "16000", str(wav)])
    print("Listening to your recording (Whisper)...")
    lines = all_lines(script)
    heard = audio.transcribe_words(wav, " ".join(audio.caption_text(ln["text"]) for _, _, ln in lines))
    if heard is None:
        raise SystemExit("Importing a full recording needs Whisper: python -m pip install faster-whisper\n"
                         "(or record line by line: python make_short.py record)")
    h_tok = [_norm_tok(w) for _, _, w in heard]
    s_tok, owner = [], []
    for i, (n, si, ln) in enumerate(lines):
        for w in audio.caption_text(ln["text"]).split():
            if _norm_tok(w):
                s_tok.append(_norm_tok(w))
                owner.append(i)
    sm = difflib.SequenceMatcher(None, s_tok, h_tok, autojunk=False)
    mapped = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            mapped[a + k] = b + k
    spans = [None] * len(lines)
    for i in range(len(lines)):
        ids = [j for j, o in enumerate(owner) if o == i]
        hit = [mapped[j] for j in ids if j in mapped]
        if ids and len(hit) >= max(1, int(len(ids) * 0.5)):
            spans[i] = [heard[min(hit)][0] - 0.12, heard[max(hit)][1] + 0.22]
    for i in range(len(lines) - 1):                 # never cut into the next line
        if spans[i] and spans[i + 1] and spans[i][1] > spans[i + 1][0]:
            mid = (spans[i][1] + spans[i + 1][0]) / 2
            spans[i][1], spans[i + 1][0] = mid, mid
    ok, bad = 0, []
    for (n, si, ln), sp in zip(lines, spans):
        if not sp:
            bad.append(n)
            continue
        path = work / _take_name(n, ln.get("who", "me"))
        audio.run_ffmpeg(["-ss", f"{max(0, sp[0]):.3f}", "-to", f"{sp[1]:.3f}", "-i", str(file), "-ac", "1",
                          "-ar", str(config.SAMPLE_RATE), str(path)])
        _register(d, ln, path)
        ok += 1
    wav.unlink(missing_ok=True)
    print(f"Cut {ok} of {len(lines)} lines from your recording.")
    if bad:
        print(f"Could not find line(s) {', '.join(map(str, bad))} in it (skipped or said differently).\n"
              f"Record just those:  python make_short.py record {d.name}")
    return not bad
