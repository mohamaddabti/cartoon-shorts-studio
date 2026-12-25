"""
tools.py - find the ffmpeg and ffprobe programs.

On Windows, a freshly installed program is often not on the PATH of an
already-open terminal (or of a scheduled task), so typing "ffmpeg" fails with
"The system cannot find the file specified". Instead of relying on PATH only,
we look in the usual install places too.

Search order:
  1. FFMPEG_DIR in .env (the folder that contains ffmpeg.exe), if you set it
  2. the PATH
  3. where `winget install Gyan.FFmpeg` puts it, and other common folders
"""
import glob
import os
import shutil
from functools import lru_cache

import config  # noqa: F401  (loads .env so FFMPEG_DIR is available)


@lru_cache(maxsize=None)
def find(name: str) -> str:
    exe = name + (".exe" if os.name == "nt" else "")

    custom = os.getenv("FFMPEG_DIR", "").strip().strip('"')
    if custom and os.path.isfile(os.path.join(custom, exe)):
        return os.path.join(custom, exe)

    on_path = shutil.which(name)
    if on_path:
        return on_path

    if os.name == "nt":
        local = os.getenv("LOCALAPPDATA", os.path.expanduser(r"~\AppData\Local"))
        program_files = os.getenv("ProgramFiles", r"C:\Program Files")
        patterns = [
            os.path.join(local, "Microsoft", "WinGet", "Links", exe),
            os.path.join(local, "Microsoft", "WinGet", "Packages", "*FFmpeg*", "*", "bin", exe),
            os.path.join(local, "Microsoft", "WinGet", "Packages", "*FFmpeg*", "**", exe),
            os.path.join(program_files, "ffmpeg", "bin", exe),
            os.path.join("C:\\", "ffmpeg", "bin", exe),
            os.path.join(os.path.expanduser("~"), "scoop", "shims", exe),
            os.path.join("C:\\", "ProgramData", "chocolatey", "bin", exe),
        ]
        for pattern in patterns:
            hits = sorted(glob.glob(pattern, recursive=True))
            if hits:
                return hits[-1]          # newest version folder sorts last

    raise SystemExit(
        f"Could not find {name}. Install it with:  winget install Gyan.FFmpeg\n"
        f"or set FFMPEG_DIR in .env to the folder that contains {exe}."
    )


def ffmpeg() -> str:
    return find("ffmpeg")


def ffprobe() -> str:
    return find("ffprobe")
