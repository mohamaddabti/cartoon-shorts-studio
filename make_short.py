"""
make_short.py - relatable work / money / adult-life comedy Shorts,
voiced by YOU (no paid AI voice).

EVERYDAY USE (one command, run it again to continue):

    python make_short.py

  1st run : Claude picks the next idea and writes the skit  -> videos/<video>/script.txt
            then the RECORDER opens: one line at a time, Enter to start, Enter to stop
  then    : your voice is cleaned, the other characters get your voice deeper/higher,
            and the video is made -> videos/<video>/build/short.mp4 + cover.jpg + upload_info.txt
  If you stop halfway (q), just run it again: it continues where you left off.

Other commands:
  ideas [--n 20]               Claude writes new ideas (saved in ideas.json)
  new [N | "your premise"]     write a skit from idea N, or from your own premise
  rewrite <video>              write that skit again (same premise)
  record <video> [--line 3] [--all]   record missing lines / one line / everything again
  import <video> "file.m4a"    you recorded the whole script on your phone: cut it into lines
  preview <video> [--silent]   quick video (--silent: no recordings needed, to check the look)
  render <video>               make the final video
  titles <video> [--pick 2]    new titles / choose another one
  upload <video> --publish "2026-10-25 18:00"
  list                         your videos and what is done
  mics                         list microphones
  auth                         log in to YouTube
"""
import argparse
import json
import re
import sys
from pathlib import Path

import config
from config import IDEAS_FILE, MAX_SECONDS, MIN_SECONDS, VIDEOS_DIR


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40] or "skit"


def videos():
    VIDEOS_DIR.mkdir(exist_ok=True)
    return sorted(p for p in VIDEOS_DIR.iterdir() if p.is_dir() and re.match(r"\d{3}-", p.name)
                  and not p.name.startswith("000-"))      # 000-example is only a demo


def find_video(name) -> Path:
    vs = videos()
    if name in ("last", "latest") and vs:
        return vs[-1]
    if name.isdigit() and int(name) == 0:
        return VIDEOS_DIR / "000-example"
    if name.isdigit():
        for p in vs:
            if int(p.name[:3]) == int(name):
                return p
    for p in vs:
        if p.name == name:
            return p
    matches = [p for p in vs if slugify(name) in p.name]
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        sys.exit(f"'{name}' matches more than one video: {', '.join(m.name for m in matches)}")
    sys.exit(f"Video '{name}' not found. Run: python make_short.py list")


def load_script(d):
    from engine.writer import clean_script
    p = d / "script.json"
    if not p.exists():
        sys.exit(f"No script in {d}. Run: python make_short.py new")
    return clean_script(json.loads(p.read_text(encoding="utf-8")))


def save_script(d, script):
    from engine.writer import readable
    (d / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False), encoding="utf-8")
    (d / "script.txt").write_text(readable(script), encoding="utf-8")


# ---- ideas -------------------------------------------------------------------------
def load_ideas():
    if IDEAS_FILE.exists():
        try:
            return json.loads(IDEAS_FILE.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return []


def save_ideas(ideas):
    IDEAS_FILE.write_text(json.dumps(ideas, indent=1, ensure_ascii=False), encoding="utf-8")


def cmd_ideas(n=20, show=True):
    from engine.writer import write_ideas
    ideas = load_ideas()
    print(f"Claude is writing {n} new ideas...")
    new = write_ideas(n, [i["premise"] for i in ideas])
    ideas += new
    save_ideas(ideas)
    if show:
        show_ideas(ideas)
    return ideas


def show_ideas(ideas):
    print()
    for i, it in enumerate(ideas, 1):
        mark = "x" if it.get("used") else " "
        print(f"[{mark}] {i:>3}. ({it['category']}) {it['hook'] or it['premise']}")
    print(f"\nMake one:  python make_short.py new <number>      (ideas file: {IDEAS_FILE})")


# ---- write ---------------------------------------------------------------------------
def cmd_new(target=None, hint=True):
    from engine.writer import punch_up, write_script
    ideas = load_ideas()
    idea_no = None
    if target and target.isdigit():
        idea_no = int(target)
        if not 1 <= idea_no <= len(ideas):
            sys.exit(f"There is no idea {idea_no}. See: python make_short.py ideas")
        premise, category = ideas[idea_no - 1]["premise"], ideas[idea_no - 1]["category"]
    elif target:
        premise, category = target, "work"
    else:
        free = [i for i, it in enumerate(ideas) if not it.get("used")]
        if not free:
            ideas = cmd_ideas(20, show=False)
            free = [i for i, it in enumerate(ideas) if not it.get("used")]
        idea_no = free[0] + 1
        premise, category = ideas[free[0]]["premise"], ideas[free[0]]["category"]
    print(f"Idea: {premise}\nClaude is writing the skit...")
    script = write_script(premise, category)
    print("Punching it up (second pass to make it funnier)...")
    try:
        script = punch_up(script)
    except Exception as e:
        print(f"  (punch-up skipped: {e})")
    num = max([int(p.name[:3]) for p in videos()] or [0]) + 1
    d = VIDEOS_DIR / f"{num:03}-{slugify(script.get('topic') or premise)}"
    d.mkdir(parents=True)
    _package(script)
    save_script(d, script)
    if idea_no:
        ideas[idea_no - 1]["used"] = True
        ideas[idea_no - 1]["video"] = d.name
        save_ideas(ideas)
    _report(d, script)
    if hint:
        nxt = "render" if config.VOICE_MODE == "clone" else "record"
        print(f"\nNext:  python make_short.py {nxt} {num}      (or just: python make_short.py)")
    return d


def cmd_rewrite(d):
    from engine.writer import punch_up, write_script
    old = load_script(d)
    premise = old.get("premise") or old.get("topic")
    print(f"Rewriting: {premise}")
    script = punch_up(write_script(premise, old.get("category", "work")))
    _package(script)
    save_script(d, script)
    _report(d, script)


def _report(d, script):
    from engine.recorder import all_lines
    from engine.writer import estimate_seconds
    secs = estimate_seconds(script)
    print(f"\n{script.get('title')}\n{len(script['scenes'])} scenes, {len(all_lines(script))} lines, "
          f"about {secs:.0f} seconds")
    print(f"Recording sheet: {d / 'script.txt'}")
    print("\n" + (d / "script.txt").read_text(encoding="utf-8"))


def _package(script):
    from engine.packaging import apply_package, make_package
    from engine.writer import readable
    try:
        apply_package(script, make_package(readable(script)))
    except Exception as e:
        print(f"  (Could not make the titles: {e}. Run the 'titles' step later.)")


# ---- record / render -------------------------------------------------------------------
def cmd_record(d, only=None, redo=False):
    from engine import recorder
    script = load_script(d)
    print(f"Video: {d.name}   (the full script is in {d / 'script.txt'})")
    return recorder.record(d, script, only=only, redo=redo)


def cmd_import(d, file):
    from engine import recorder
    return recorder.import_full(d, load_script(d), Path(file.strip('"')))


def cmd_render(d, preview=False, silent=False):
    from engine import assemble
    from engine.packaging import make_cover
    script = load_script(d)
    info = assemble.build(script, d, silent=silent, out_name="preview.mp4" if preview else "short.mp4")
    secs = info["duration"]
    if preview:
        print(f"\nPreview ready: {info['video']}  ({secs:.0f} s)")
        return
    if not (script.get("package") or {}).get("thumb_mood"):          # older videos: make the new packaging
        _package(script)
        save_script(d, script)
    make_cover(script, info["build_dir"] / "thumbnail.jpg")
    write_upload_info(d, script)
    print(f"\nDone! {info['video']}  ({secs:.0f} s)")
    print(f"  Thumbnail (YouTube + TikTok/Instagram cover): {info['build_dir'] / 'thumbnail.jpg'}")
    print(f"  Title, description, caption: {info['build_dir'] / 'upload_info.txt'}")
    if secs > MAX_SECONDS:
        print(f"!! {secs:.0f} s is long for this format. Cut a line in script.json (shorter = funnier).")
    elif secs < MIN_SECONDS:
        print(f"!! Only {secs:.0f} s. Fine if it's funny, but most Shorts like this are 15-35 s.")


def write_upload_info(d, script):
    from engine.packaging import description, tags
    pkg = script.get("package") or {}
    title = script.get("title", "")[:100]
    others = [t for t in pkg.get("titles", []) if t != title]
    text = ("############  YOUTUBE SHORTS  (short.mp4)  ############\n\n"
            f"=== TITLE ===\n{title}\n\n=== DESCRIPTION ===\n{description(script)}\n\n"
            f"=== TAGS ===\n{', '.join(tags(script))}\n\n")
    if others:
        text += "=== OTHER TITLE IDEAS ===\n" + "\n".join(f"- {t}" for t in others) + "\n\n"
    if pkg.get("pinned_comment"):
        text += f"=== PINNED COMMENT (post it, then pin it) ===\n{pkg['pinned_comment']}\n\n"
    text += ("=== CHECKLIST ===\n- Audience: No, it is not made for kids\n- Category: Comedy\n"
             "- Altered or synthetic content: check YouTube's current rules for your video\n\n")
    text += ("############  TIKTOK / INSTAGRAM REELS / FACEBOOK REELS  (same short.mp4 + thumbnail.jpg as cover)  ############\n\n"
             f"=== CAPTION ===\n{pkg.get('social_caption') or title}\n")
    (d / "build").mkdir(exist_ok=True)
    (d / "build" / "upload_info.txt").write_text(text, encoding="utf-8")


def cmd_titles(d, pick=None):
    script = load_script(d)
    if pick:
        pkg = script.get("package") or {}
        if not pkg.get("titles") or not 1 <= pick <= len(pkg["titles"]):
            sys.exit("Pick a number from the title list.")
        pkg["best"] = pick - 1
        script["title"] = pkg["titles"][pick - 1]
    else:
        _package(script)
    save_script(d, script)
    for i, t in enumerate((script.get("package") or {}).get("titles", []), 1):
        print(f"  {'*' if t == script['title'] else ' '} {i}. {t}")
    if (d / "build").exists():
        from engine.packaging import make_cover
        write_upload_info(d, script)
        from engine import assemble
        assemble._clocks(script)
        make_cover(script, d / "build" / "thumbnail.jpg")


def _publish_time(text):
    from datetime import datetime, timezone
    try:
        local = datetime.strptime(text.strip(), "%Y-%m-%d %H:%M").astimezone()
    except ValueError:
        sys.exit('Use this format for --publish: "2026-10-25 18:00" (your local time, 24-hour)')
    if local <= datetime.now().astimezone():
        sys.exit("The --publish time must be in the future.")
    return local, local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def cmd_upload(d, publish=None):
    from engine import uploader
    from engine.packaging import description, tags
    video = d / "build" / "short.mp4"
    if not video.exists():
        sys.exit(f"No video yet. Run: python make_short.py render {d.name[:3]}")
    script = load_script(d)
    when, at = _publish_time(publish) if publish else (None, None)
    print("Uploading to YouTube...")
    thumb = d / "build" / "thumbnail.jpg"
    url = uploader.upload_video(video, thumb if thumb.exists() else None, script["title"][:100], description(script),
                                tags(script), at)
    print(f"Uploaded: {url}")
    if when:
        print(f"It is private now and goes PUBLIC by itself on {when:%A %d %B %Y at %H:%M}.")
    (d / "build" / "upload_result.txt").write_text(url + "\n", encoding="utf-8")


# ---- 20 videos + a posting schedule ----------------------------------------------------------
def ready_videos():
    """Rendered and not uploaded yet, in order."""
    return [d for d in videos() if (d / "build" / "short.mp4").exists()
            and not (d / "build" / "upload_result.txt").exists()]


def cmd_batch(n):
    """Make videos until N are ready to post (written, voiced, rendered, with thumbnail)."""
    import time
    t0 = time.time()
    made, fails = 0, 0
    while len(ready_videos()) < n:
        have = len(ready_videos())
        print(f"\n==================  video {have + 1} of {n}  ==================")
        unfinished = [v for v in videos() if (v / "script.json").exists() and not (v / "build" / "short.mp4").exists()]
        try:
            d = unfinished[0] if unfinished else cmd_new(hint=False)
            cmd_render(d)
            made += 1
        except KeyboardInterrupt:
            raise
        except SystemExit as e:
            sys.exit(e)
        except Exception as e:
            fails += 1
            print(f"!! This one failed ({type(e).__name__}: {e}). Trying the next idea.")
            if unfinished:                       # don't get stuck on the same broken video
                (unfinished[0] / "FAILED.txt").write_text(str(e), encoding="utf-8")
                unfinished[0].rename(unfinished[0].with_name(unfinished[0].name + "-failed"))
            if fails >= 5:
                sys.exit("5 videos failed in a row. Read the error above, fix it, and run it again.")
    print(f"\n{len(ready_videos())} videos are ready ({made} new, {(time.time() - t0) / 60:.0f} min).")
    print("Watch them (videos\\<number>\\build\\short.mp4), then schedule them:")
    print("   .\\run.bat schedule")


SCHEDULE_FILE = VIDEOS_DIR.parent / "schedule.json"


def _load_schedule():
    if SCHEDULE_FILE.exists():
        return json.loads(SCHEDULE_FILE.read_text(encoding="utf-8"))
    return {}


def cmd_schedule(start=None, at="10:00", per_day=1):
    """Upload every ready video to YouTube, one per day at the same time, with its thumbnail.
    YouTube allows about 6 uploads a day for a new project; when the limit is hit, run it again
    tomorrow and it continues where it stopped (the dates stay the same)."""
    from datetime import date, datetime, timedelta, timezone
    from engine import uploader
    from engine.packaging import description, tags
    from googleapiclient.errors import HttpError
    todo = ready_videos()
    if not todo:
        sys.exit("No videos waiting. Make some first:  .\\run.bat batch 20")
    sched = _load_schedule()
    try:
        hh, mm = [int(x) for x in at.split(":")]
    except ValueError:
        sys.exit('Use --time like 10:00')
    taken = sorted(date.fromisoformat(v["date"]) for v in sched.values())
    if start:
        day = date.fromisoformat(start)
    else:
        day = (taken[-1] + timedelta(days=1)) if taken else date.today() + timedelta(days=1)
    now = datetime.now().astimezone()
    print(f"{len(todo)} video(s) to upload, one per day at {at}, starting {day:%A %d %B}.\n")
    for d in todo:
        script = load_script(d)
        if d.name in sched:                       # already given a day before (a stopped run)
            day_d = date.fromisoformat(sched[d.name]["date"])
        else:
            while day in taken:
                day += timedelta(days=1)
            day_d = day
            taken.append(day)
        when = datetime(day_d.year, day_d.month, day_d.day, hh, mm).astimezone()
        if when <= now + timedelta(minutes=30):
            sys.exit(f"{when:%d %B %H:%M} is too soon or in the past. Use --start with a later date.")
        publish_at = when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        thumb = d / "build" / "thumbnail.jpg"
        if not thumb.exists():
            from engine import assemble
            from engine.packaging import make_cover
            assemble._clocks(script)
            make_cover(script, thumb)
        print(f"{d.name}  ->  {when:%a %d %b %H:%M}\n   title: {script['title']}")
        try:
            url = uploader.upload_video(d / "build" / "short.mp4", thumb, script["title"][:100], description(script),
                                        tags(script), publish_at)
        except HttpError as e:
            if "quota" in str(e).lower():
                SCHEDULE_FILE.write_text(json.dumps(sched, indent=1), encoding="utf-8")
                print("\nYouTube's daily upload limit is reached (normal: about 6 uploads per day).")
                print("Run  .\\run.bat schedule  again tomorrow: it continues with the same dates.")
                return
            raise
        sched[d.name] = {"date": day_d.isoformat(), "time": at, "url": url, "title": script["title"]}
        SCHEDULE_FILE.write_text(json.dumps(sched, indent=1), encoding="utf-8")
        (d / "build" / "upload_result.txt").write_text(f"{url}\npublic on {when:%Y-%m-%d %H:%M}\n", encoding="utf-8")
        print(f"   uploaded: {url}  (private until then, goes public by itself)\n")
        day = day_d + timedelta(days=1)
    print("All done. See every date in schedule.json, or in YouTube Studio > Content (Scheduled).")


def _status(d):
    from engine.recorder import all_lines, missing
    if not (d / "script.json").exists():
        return "no script"
    s = load_script(d)
    miss = len(missing(d, s))
    if miss:
        return f"recorded {len(all_lines(s)) - miss}/{len(all_lines(s))}"
    if (d / "build" / "upload_result.txt").exists():
        return "uploaded"
    if (d / "build" / "short.mp4").exists():
        return "video ready"
    return "recorded, not rendered"


def cmd_list():
    ideas = load_ideas()
    print(f"Ideas: {sum(1 for i in ideas if not i.get('used'))} unused of {len(ideas)}  (python make_short.py ideas)\n")
    vs = videos()
    if not vs:
        print("No videos yet. Run:  python make_short.py")
    for d in vs:
        print(f"  {d.name:<46} {_status(d)}")


def cmd_auto():
    """Continue the newest unfinished video, or start a new one."""
    from engine.recorder import missing
    vs = [d for d in videos() if (d / "script.json").exists()]
    d = next((v for v in reversed(vs) if not (v / "build" / "short.mp4").exists()), None)
    clone = config.VOICE_MODE == "clone"
    if d is None:
        d = cmd_new(hint=False)
        if not clone:
            input("\nRead the lines above. Press Enter when you're ready to record (Ctrl+C to stop) ")
    else:
        print(f"Continuing: {d.name}")
    if not clone and missing(d, load_script(d)):
        if not cmd_record(d):
            print(f"\nStopped. Run  python make_short.py  again to continue.")
            return
    cmd_render(d)
    print("\nWatch it, then post it with the text in upload_info.txt. Next video: python make_short.py")


def main():
    ap = argparse.ArgumentParser(description="Relatable work-humor Shorts, voiced by you.")
    ap.add_argument("command", nargs="?", default="auto",
                    choices=["auto", "ideas", "new", "rewrite", "record", "import", "preview", "render", "titles",
                             "upload", "list", "mics", "auth", "batch", "schedule"])
    ap.add_argument("target", nargs="?", help="a video (number or name), an idea number, or your own premise")
    ap.add_argument("file", nargs="?", help="with import: your recording")
    ap.add_argument("--n", type=int, default=20, help="with ideas: how many")
    ap.add_argument("--line", type=int, action="append", help="with record: only this line number (repeatable)")
    ap.add_argument("--all", action="store_true", help="with record: record every line again")
    ap.add_argument("--silent", action="store_true", help="with preview: no recordings needed (look test)")
    ap.add_argument("--pick", type=int, default=None, help="with titles: use title idea number N")
    ap.add_argument("--publish", default=None, metavar='"YYYY-MM-DD HH:MM"', help="with upload: schedule it")
    ap.add_argument("--start", default=None, metavar="YYYY-MM-DD", help="with schedule: first day (default tomorrow)")
    ap.add_argument("--time", default="10:00", help="with schedule: time of day (default 10:00)")
    a = ap.parse_args()

    if a.command == "auto":
        return cmd_auto()
    if a.command == "list":
        return cmd_list()
    if a.command == "ideas":
        return cmd_ideas(a.n) if (a.target != "show") else show_ideas(load_ideas())
    if a.command == "new":
        return cmd_new(a.target)
    if a.command == "batch":
        return cmd_batch(int(a.target or 20))
    if a.command == "schedule":
        return cmd_schedule(a.start, a.time)
    if a.command == "mics":
        from engine.recorder import list_mics
        return list_mics()
    if a.command == "auth":
        from engine import uploader
        uploader.get_credentials()
        ch = uploader.linked_channel()
        print(f"Linked channel: {ch[0]}  {ch[1]}  ({ch[2]} subscribers)" if ch else
              "This Google account has no YouTube channel. Delete token.json and log in with the channel's account.")
        return
    d = find_video(a.target or "last")
    if a.command == "rewrite":
        return cmd_rewrite(d)
    if a.command == "record":
        return cmd_record(d, only=a.line, redo=a.all)
    if a.command == "import":
        if not a.file:
            sys.exit('Example: python make_short.py import 1 "C:\\recordings\\take.m4a"')
        return cmd_import(d, a.file)
    if a.command == "titles":
        return cmd_titles(d, a.pick)
    if a.command == "upload":
        return cmd_upload(d, a.publish)
    if a.command == "render":
        return cmd_render(d)
    return cmd_render(d, preview=True, silent=a.silent)


if __name__ == "__main__":
    main()
