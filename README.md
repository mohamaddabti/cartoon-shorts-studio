# Cartoon Shorts Studio

Type one idea, get a finished cartoon Short: script, voices, animation, captions, sound, thumbnail and YouTube upload.
This is the code behind the YouTube channel [Per My Last Email](https://www.youtube.com/@PerMyLastEmailComedy).

<p align="center"><img src="docs/demo.gif" width="260" alt="Greg's wallet tells him they need to talk"></p>

- **Runs on your own computer.** Voices, captions, drawing and video are free. Only the script writing uses a paid API (Claude).
- **No stock footage, no image generator.** Every character is drawn by code, and mouths move with the sound.
- **No borrowed sound.** Effects are made with math, and so is the music in the studio engine.

## Try it in 5 minutes (no key, no graphics card)

You need Windows, [Python 3.12](https://www.python.org/downloads/), Google Chrome and ffmpeg (`winget install Gyan.FFmpeg`).

```powershell
git clone https://github.com/mohamaddabti/cartoon-shorts-studio.git
cd cartoon-shorts-studio
.\setup.bat
.\run.bat preview 0 --silent
.\studio.bat example --silent
```

The last two commands make two silent sample videos:

| Engine | Result |
|---|---|
| Autopilot | `videos\000-example\build\preview.mp4` |
| Studio | `studio\videos\studio-example\build\short.mp4` |

No git? Use the green **Code** button, then **Download ZIP**.

## Two engines

| | Autopilot (`run.bat`) | Studio (`studio.bat`) |
|---|---|---|
| Who writes the script | Claude, from an idea | You, in a short text format |
| Look | Half-body characters, chats, emails, receipts | Full-body cast, arms, props, 14 sets, camera moves |
| Voices | Yours, pitched up or down per character | 30 different AI voices |
| YouTube upload | Built in | By hand, or with your own script |
| Drawn with | Python (Pillow) | JavaScript canvas in headless Chrome |

<p align="center"><img src="docs/cast.jpg" width="760" alt="The studio cast: 18 people and 12 talking objects"></p>

## How it works

```mermaid
flowchart LR
  A[Idea] --> B[Claude writes the skit]
  B --> C[Second pass: funnier, shorter]
  C --> D[Chatterbox speaks each line]
  D --> E{Whisper listens:<br>right words?}
  E -- no --> D
  E -- yes --> F[Clean the sound,<br>time every word]
  F --> G[Draw each frame,<br>mouths follow the sound]
  G --> H[ffmpeg: 1080x1920 video]
  H --> I[Thumbnail, title, upload]
```

The step that matters most is the check in the middle. AI voices sometimes skip or invent words, so Whisper
listens to every line and compares it with the script. A wrong line is made again, up to 5 times, and the best take is kept.

## Full setup

### 1. Voices

```powershell
.\setup-voice.bat
```

This installs PyTorch and [Chatterbox](https://github.com/resemble-ai/chatterbox). The voice model downloads the first time you use it,
so keep several GB free. An NVIDIA card is strongly recommended; without one it works, but slowly.

- **Studio** is ready now: its 30 character voices are included.
- **Autopilot** needs your voice: put 10 to 20 seconds of you talking in `my_voices\me.wav`.
  Rather read the lines yourself? Set `VOICE_MODE=record` in `.env`.

### 2. Claude key (Autopilot only)

Get a key at [platform.claude.com](https://platform.claude.com), open `.env` and fill in `ANTHROPIC_API_KEY=`.
In the same file, set your channel name and handle.

### 3. YouTube upload (optional)

1. In [Google Cloud](https://console.cloud.google.com), create a project and turn on **YouTube Data API v3**.
2. Under **Google Auth Platform**, add your own Google account as a test user.
3. Create an OAuth client of type **Desktop app**, download it, and save it here as `client_secret.json`.
4. Run `.\run.bat auth` and log in with the channel's account.

Videos upload as private or scheduled. Google can keep uploads from new, unreviewed projects private;
if that happens, publish them by hand in YouTube Studio. Custom thumbnails need a [verified channel](https://www.youtube.com/verify).

## Autopilot: from idea to upload

```powershell
.\run.bat                                       # next idea -> script -> voices -> video
.\run.bat new "my boss calls a 5 minute meeting at 4:55 PM"
.\run.bat render 1
.\run.bat upload 1 --publish "2027-01-15 18:00"
```

| Command | What it does |
|---|---|
| `ideas` | Claude writes 20 ideas. `ideas show` lists them |
| `new 7` or `new "your idea"` | Writes a skit |
| `rewrite 1` | Writes video 1 again |
| `record 1 --line 3` | Lets you say one line yourself (your recording always wins) |
| `render 1` | Makes the video, thumbnail and `upload_info.txt` |
| `titles 1 --pick 2` | Picks another title |
| `batch 20` | Makes videos until 20 are ready |
| `schedule --time 10:00` | Uploads the ready videos, one per day |
| `list` | Shows every video and how far it is |

To change a skit, edit `videos\001-...\script.json` and render again. Only the lines you changed get a new voice.

## Studio: write your own skit

Skits live in `studio\scripts\all.txt`. This one is included:

```
# 001|coffee-machine|The coffee machine has a meeting policy|office||104|Description...|work,office
C boss 290 smug hips
C greg 800 happy
greg happy wave med|Good morning! I just need one coffee.|hook=The coffee machine is "down"
boss smug palm med|The machine is down until further notice.
```

- `#` line: number, folder name, title, set, `night` or empty, music speed, description, tags
- `C` line: character, position from left to right (0 to 1080), mood, gesture
- Every other line: `who mood gesture shot|what they say|extras`

```powershell
.venv\Scripts\python.exe studio\compile.py     # text -> json
.\studio.bat 001 --stills                      # a sheet of still frames in studio\lab
.\studio.bat 001                               # the finished video
.venv\Scripts\python.exe studio\check.py 001   # checks loudness, silence and spoken words
```

| | Choices |
|---|---|
| Moods | normal, happy, smug, angry, annoyed, sad, shocked, nervous, dead, plead, sus |
| Gestures | idle, shrug, hips, crossed, point, pointup, self, palm, palms, facepalm, chin, plead, up, stop, heart, hold, lean, wave, count, throw |
| Shots | all, med, cu (close-up) |
| Sets | living, hall, kitchen, office, bedroom, cafe, shop, gym, court, yard, plane, airport, tiny, body |
| Extras | `hook=`, `stamp=`, `num=$26~for $9 tacos`, `ask=`, `vote=Question~A~B`, `prop=phone`, `gap=0.3`, `take=1` (raise the number to get a new reading of the line). Put `;` between two extras |

While it makes the voices, each line prints `OK` or `CHECK`. `CHECK` means Whisper heard something different: listen to that line,
and if it is wrong, add `take=1` to it, compile and build again. `check.py` listens over the music, so it can also flag good lines.

Characters are in `studio\stage\rig.js` and sets in `studio\stage\sets.js` and `sets2.js`.
Want Greg to have your voice? Add `--greg me`.

## What the first 41 videos taught me

Channel numbers from 25 December 2026, two months after the first video:

| | |
|---|---|
| Public Shorts | 41 |
| Views | 8,778 |
| Videos over 1,000 views | 4 |
| Best video | [Me at a party: age 22 vs age 32](https://www.youtube.com/watch?v=f-FHt5n0xWA), 1,257 views |
| Median video | 73 views |
| Subscribers | 2 |

YouTube Studio showed where the first version failed (40 videos, 23 December):

- **72.5% of viewers swiped away.** Every video opened with the same card and a narrator.
- **Life beat office.** The top five were about friends, dating, food and money. The best office video had 216 views.
- **Shorter held better.** The two best 28-second videos kept 63% of the watch time; the 34 to 36 second ones kept 40 to 59%.
- **Zero comments.** No video gave people anything to answer.

The Studio engine is the answer to that list: it starts mid-argument, gives each character a real voice, and ends on a question.
It has only just launched on the channel, so there is no proof yet that it does better.

## Problems and fixes

| You see | Fix |
|---|---|
| `Could not find ffmpeg` | `winget install Gyan.FFmpeg`, then open a new terminal |
| `Google Chrome was not found` | Install Chrome, or set `CHROME_PATH` in `.env` |
| `Chatterbox could not load` | Run `setup-voice.bat` |
| `NVIDIA card found: False` | Update your NVIDIA driver, then run `setup-voice.bat` again |
| `No voice sample` | Add `my_voices\me.wav`, or set `VOICE_MODE=record` |
| Graphics card out of memory | Make one video's voices at a time |

Made and tested on Windows 11. The Python code has paths for Mac and Linux, but they are untested.

## Please use it well

- Clone only your own voice, or the voice of someone who clearly said yes.
- Check YouTube's current rules on AI content before you upload.
- Never share `.env`, `client_secret.json` or `token.json`. They are in `.gitignore`, and so is your voice sample.

## License

The code is [MIT](LICENSE): use it, change it, sell what you make with it. Please give your channel its own name.
The Poppins font has the [Open Font License](fonts/OFL-Poppins.txt). The included character voices were made with
[Kokoro](https://github.com/hexgrad/kokoro) (Apache 2.0).

Made by [Mohammad Dabti](https://mdabti.com).
