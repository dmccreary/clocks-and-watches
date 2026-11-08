# Big Round Speaker Clock Kit: 30-second video recipe

This folder holds **only the steps** to build the kit's 30-second videos. The finished videos
are large and are **never stored in this repo**; they are written to `~/Movies`.

One build makes **two versions** of the same video, with the same picture story and the same
soundtrack:

| Version | Frame | Use it for | File in `~/Movies` | Instructions |
|---|---|---|---|---|
| **Portrait** (default) | 1080 x 1920, 9:16 | YouTube Shorts and other vertical feeds | `big-round-speaker-clock-30s.mp4` | [PORTRAIT.md](PORTRAIT.md) |
| Landscape | 1920 x 1080, 16:9 | regular YouTube video, the web site, slides | `big-round-speaker-clock-30s-landscape.mp4` | [LANDSCAPE.md](LANDSCAPE.md) |

YouTube only treats a short video as a Short when the frame is vertical (or square); a
horizontal 30-second video is just a regular video. Upload the portrait file for Shorts and the
landscape file everywhere else.

| File | What it is |
|---|---|
| `video.json` | the spec: formats, fps, storyboard, and the soundtrack (`music`) |
| `animation.html` | the picture: one self-contained CSS-animation page with both layouts, 30 s loop |
| `build.sh` | one-command rebuild |
| `README.md` | this file |
| `PORTRAIT.md` | build, layout and upload instructions for the portrait version |
| `LANDSCAPE.md` | build, layout and upload instructions for the landscape version |

## Rebuild

```bash
media/kits/big-round-speaker-clock/build.sh --preview                    # about a minute: both formats, half size, 10 fps
media/kits/big-round-speaker-clock/build.sh                              # full quality, both formats, a few minutes each
media/kits/big-round-speaker-clock/build.sh --format portrait            # only the portrait video
media/kits/big-round-speaker-clock/build.sh --format landscape           # only the landscape video
```

Output (outside the repo):

- `~/Movies/big-round-speaker-clock-30s.mp4`: portrait, with the soundtrack (this is the one for YouTube Shorts)
- `~/Movies/big-round-speaker-clock-30s-silent.mp4`: portrait, picture only
- `~/Movies/big-round-speaker-clock-30s-landscape.mp4`: landscape, with the soundtrack
- `~/Movies/big-round-speaker-clock-30s-landscape-silent.mp4`: landscape, picture only

## Needs

- `ffmpeg` and `ffprobe` (`brew install ffmpeg`)
- `python3` with `playwright` and `numpy` (`pip install playwright numpy && playwright install chromium`)
- a network connection for Google Fonts while rendering

## How it works

1. `make_soundtrack.py` synthesizes the chiptune track and the sound accents from `video.json`
   once; both versions use it.
2. For each format in `video.json` `formats`, `render_frames.py` opens `animation.html` in
   headless Chromium with `<html data-format="portrait|landscape">`, seeks every CSS animation
   to each frame time and saves PNGs to a temp directory.
3. `ffmpeg` encodes the frames to a silent H.264 MP4, then muxes the soundtrack.
4. The MP4s are copied to `~/Movies`, and `check_no_media_in_repo.sh` confirms no rendered
   media is inside the repo.

The engine lives in `skills/video-of-kit-generator/`. To change the videos, edit
`animation.html` (picture, both layouts) or `video.json` (sound and timing), then rebuild.
Keep animation event times and `music.accents` times in step.

## Storyboard

| Time | Scene | Caption |
|---|---|---|
| 0-3 s | Meet the kit | Meet the Big Round Speaker Clock |
| 3-8 s | Wire it | Wire the screen, amp and speaker |
| 8-12 s | Power on, set time | It sets its own time from the internet |
| 12-26 s | Ten modes | Tap MODE to step through ten faces |
| 26-30 s | 9 labs | Build it. Hear it. Make it yours. |

## Picture and sound events

Every row is a keyframe time in `animation.html` and a sound accent in `video.json`
(`music.accents`). Change one, change the other. A ring spreading from the speaker marks each
sound.

| t (s) | Event | Sound accent |
|---|---|---|
| 3.9 + 0.2 i (i = 0-13) | wire i lands: 8 display wires, then 6 amplifier wires | rising major scale, 14 bells |
| 7.0 | USB cable plugs in | click |
| 7.55-7.85 | power LED, start-up jingle (speaker rings) | 4 bells |
| 10.4 | real time appears on the Big Clock | single high bell (ring) |
| 12.0, 13.0, 15.4, 18.0, 20.2, 21.2, 22.2, 23.8, 24.8 | MODE tapped: the next face | click |
| 16.1, 16.5, 16.9 | DOWN pressed on the Alarm face: the tone plays (rings) | boop x 3 |
| 26.65 + 0.14 k (k = 0-8) | lab chip k + 1 lights | rising major scale |
| 29.0 | closing line done (ring) | final chord stab |

Face schedule: Big Clock 10.4-12.0 s, then Temp 12-13, Forecast 13-15.4, Alarm 15.4-18,
Timer 18-20.2, Stopwatch 20.2-21.2, Analog 21.2-22.2, Railway 22.2-23.8, Phrase 23.8-24.8,
Holidays 24.8 s to the end. The screen pictures are the kit's own lab screenshots
(`docs/kits/big-round-speaker-clock/img/09-mode-*.png`, `07-get-time.png`), loaded by relative path, so
the recipe must stay at `media/kits/big-round-speaker-clock/`.
