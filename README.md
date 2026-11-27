# 🎬 Video Maker

Paste a script. Get a finished animated video, with narration, music, sound
effects and thumbnails. Everything is drawn by code and spoken by a local neural
voice — **no AI image credits, no API keys, works offline.**

Each run produces **`video_16x9.mp4`** (YouTube), **`video_9x16.mp4`**
(Shorts/Reels/TikTok), and matching **`cover_16x9.png`** / **`cover_9x16.png`**
thumbnails.

---

## Quick start

Install Python, download this repo, double-click **`edit.bat`**, write your
script in the app and press **Render video**. Step by step: [Use it](#use-it).

## The visual editor

Double-click **`edit.bat`**. A page opens in your browser with your script on
the left and a live preview on the right.

- **Start from an example** opens a complete, working script you can render
  straight away and then change — nobody should have to begin from a blank page
- Click any shot in the list, or just put the cursor on a line, to see that shot
- Buttons along the top insert scenes, moods, poses, cast and cards for you -
  moods attach to the dialogue line you're on, everything else gets its own line
- Mistakes are underlined as you type, with the line number and what was expected
- Toggle **9:16** to check how it looks on a phone
- **Render video** runs the whole pipeline and shows progress

It runs entirely on your machine - a small local server, no account, no upload,
and no dependencies beyond the ones the renderer already needs.

Prefer a text editor? `script.txt` plus `run.bat` still works exactly as before.

### Your own voice

The **Voices** tab records you reading a short phrase and turns it into a voice
the app can speak any text with. Put `VOICE: narrator | clone:yourname` at the
top of a script to use it.

Run `tools\install_voice_cloning.bat` once first (~2 GB). It installs into its
own folder and cannot disturb the rest of the app. Uses Chatterbox by Resemble
AI - MIT licensed for both the code and the model weights, so it is fine for
commercial use, unlike most of the alternatives.

---

## Use it

1. Install **Python 3.9+** from [python.org](https://www.python.org/downloads/)
   (tick **"Add Python to PATH"** during setup).
2. Download this repo (**Code → Download ZIP**) and unzip it.
3. Double-click **`edit.bat`**. The app opens in your browser.
4. Write or paste your script on the left, or pick **Start from an example**.
5. Click **Render video** and wait a few minutes. The finished videos open by
   themselves.

Prefer a text editor? Paste your script into **`script.txt`** and double-click
**`run.bat`** instead: it makes the same video without the app.

A script is just dialogue:

```
NARRATOR: The sun is a star, and it is closer than you think.
SAM: How close?
NARRATOR: Eight light-minutes.
```

That is a valid, complete script. Timing is automatic — every line stays on
screen exactly as long as it takes to say.

Stage directions are optional extras:

```
[scene bedroom night]
[label] HOUR 24
NARRATOR: After a full day awake, judgement starts to slip.
SAM (tired): I'll just push through it.
[list] WHAT SLIPS | Reaction time | Memory | Emotional control
[end] SLEEP IS NOT OPTIONAL. | Subscribe for more.
```

**→ Full format reference: [SCRIPT_FORMAT.md](SCRIPT_FORMAT.md)**

The first run downloads ffmpeg (~80 MB) and two neural voices (~260 MB). After
that it's offline.

---

## Art styles

Write `STYLE: pastel` at the top of your script - or click one in the editor's
**Look** tab - and the whole video is drawn that way.

| Style | Looks like | How to run |
|-------|-----------|------------|
| `sketch` *(default)* | Stick-figure bodies, oversized hand-drawn white faces, flat saturated colour, heavy black line. **Native 9:16.** | `run.bat` |
| `pastel` | Flat modern cartoon: thick even outlines, soft muted colour, filled-in bodies with clothes and skin tones, dot eyes. **Native 9:16.** | `STYLE: pastel` in the script |
| `pixel` | Pixel art, painted on a 320x180 grid and blown up 4x. **Native 9:16.** | `STYLE: pixel` in the script |
| `inkline` | Ink and paper, drawn as vectors: a hand-drawn line that boils, one accent colour per person, a face rig whose mouth follows the voice. **Native 9:16.** | `STYLE: inkline` in the script |

All three are the same renderer answering different questions about line,
colour and faces, so every feature works in every style.

`FORMAT: 9x16` at the top of the script renders the phone cut only; `16x9` the
wide one only; leave it out and you get both. The phone cut is a second full
render at more pixels than the wide one — measured on a 13-shot script it was
63s against 30s — so if you only post to one place, say so and halve the wait.
The editor has the same choice in the toolbar.

Subtitles are **off by default** in the shipped scripts (`CAPTIONS: off` at the
top of `script.txt`). Narration still plays; only the on-screen narrator bar is
gone. Set `CAPTIONS: on` to bring it back, or `none` to also drop speech bubbles.

---

## What it actually does

1. **Parse** — `vm/screenplay.py` turns your text into a list of shots.
2. **Voice** — each line is spoken in a voice you recorded yourself, into a
   `.wav`, and its length is measured so the visuals sync to the speech. Every
   clip is listened back to: if the model gets stuck and returns a flat drone
   instead of speech, that line is thrown away and said again.
3. **Frames** — a Python program (Pillow) draws every frame at 12 fps, 2×
   supersampled, with cel shading, soft shadows and a colour grade. The beats
   are shared out across every core you have and the finished frames go
   straight down a pipe into ffmpeg — no PNG files are ever written.
4. **Audio** — sound effects and the music are synthesised with numpy and
   mixed with the voice clips. You can write your own music in the script — a
   `TUNE` block of `x...x...` drum patterns, or the clickable grid in the
   editor's Music tab, which plays instantly without rendering. Files you drop
   into `music/` work too. Whichever it is, it is levelled, ducked under the
   voice and fitted to the video.
5. **Assemble** — ffmpeg is already running: it takes the frames and the
   soundtrack together, so drawing and encoding are one pass, not two.

Before rendering, a `[0/4] checking environment` block reports which fonts it
found, whether the voice engine is installed and which voices you have
recorded, and stops with an explanation if something is missing rather than
failing halfway through.

Folder map: `vm/screenplay.py` is the text parser · `vm/style_sketch/` is the
drawing engine · `vm/cover.py`
makes thumbnails · `vm/fonts.py` finds a usable font on any OS · `vm/tts.py`
speaks and caches the lines · `assets/fonts/` holds the bundled fonts · `make_video.py` runs the
pipeline.

---

## 4. Hand-written beat files (advanced)

You can hand-tune a text script's output: every run writes
`_generated_beats.py` into the output folder, which you can edit and render
directly with `python make_video.py --script out\video\_generated_beats.py --out out\video2`.

---

## 5. Limitations
- Art is **code-drawn** — clean, consistent, cel-shaded vector cartoon, but not
  hand-illustrated detail or photorealism.
- The 9:16 cut is a **native second render**, composed for the taller frame,
  not a crop of the wide one.
- Voices are **yours** — recorded once and cloned. Nothing is licensed from
  anyone and no audio leaves the machine, but the first render of a script is
  slow (about 7× realtime on a CPU) before the cache warms up.
- Animation is **simple** — breathing, blinks, camera pushes — not full
  character acting.

---

## 6. Troubleshooting
- **A line in my script was rejected** → the error names the line number and
  what it expected. See [SCRIPT_FORMAT.md](SCRIPT_FORMAT.md).
- **"no voices recorded yet"** → open `edit.bat`, Voices tab, and record one.
  Name it after a character (`sam`) and it is used for them automatically;
  name one `narrator` for the narration.
- **`ffmpeg not found`** → install ffmpeg and put it on PATH, or drop a build in
  `tools/ffmpeg/` — `make_video.py` adds `tools/ffmpeg/bin` to PATH itself.
- **"voice cloning is not installed"** → run `tools\install_voice_cloning.bat`
  once (about 2 GB). The first line you speak downloads the model (~1 GB).
- **Text comes out tiny, or thumbnails don't appear** → no TrueType font was
  found. The fonts in `assets/fonts/` cover this; if you deleted them, point
  `VM_FONT_BOLD` / `VM_FONT_REGULAR` / `VM_FONT_MONO` at any `.ttf`.
- **Video too big to upload** → raise the CRF number in `make_video.py`
  (e.g. `-crf` from 24 to 28).


## Inkline (vector) art

`STYLE: inkline` draws the whole video as vector art rasterised by skia
(`skia-python`, installed by `run.bat`/`edit.bat` with the other packages;
`resvg-py` works as a slower stand-in). Same scripts, same directives, same
captions and covers - it is a second drawing engine behind the same renderer,
the way `pixel` is. It draws every place, pose, mood, held object, icon,
diagram, chart and social card the parser knows; people face each other,
walk to a new mark, sit on the room's own furniture and look at whoever is
talking. Only `[visual]` boards and `[synfig]` beats still come from the
sketch engine. The files: `vm/style_sketch/inkline.py` (engine and rig),
`inkline_rooms*.py` (places), `inkline_art.py` (charts, cards, core
diagrams), `inkline_icons.py`, `inkline_diagrams.py`. Fonts live in
`assets/fonts/` (Patrick Hand and Caveat, both OFL).

Inkline also **acts**. Every narration line is read for what it says, and the
people on screen do it for the whole line - thrown, sliding, hanging off a
post, bracing into the wind, crouching under a wall of water, holding on to
each other - while the room does its part (things leave east, the ground
lurches, the water comes in). Held objects are dropped, named things get
their picture on the word, and a question cuts to the face. `[do]` and
`[world]` direct it by hand; see SCRIPT_FORMAT.md. The logic is in
`vm/staging.py` (what happens) and `vm/style_sketch/inkline_acting.py`
(how it is drawn).

The CAST line is honoured in full: all 71 costumes (including five ice-age
ones - `hides`, `furs`, `loincloth`, `gatherer`, `shaman`), the `skirt`,
`heavy` and `child` bodies, builds from `skinny` to `huge`, height, hair
colour, beard, moustache and glasses (`vm/style_sketch/inkline_wardrobe.py`).
A script whose shots are all the same is cut automatically - wide to
establish, then mid and close by who is on screen - and every number said
out loud becomes a card on its word.

## Chibi art

Choose **Chibi** in the editor's style picker, or write `STYLE: chibi` at the
top of a script (`--style chibi` on the command line). The old `minimal`,
`toon`, `blob` and `doodle` styles were retired in favour of `inkline`; a script that
still names one is told so.

## Explain what the narration says

Open **Explain** in the editor for editable visual examples: comparisons,
processes, routes, cutaways, eye tests and objects moving together. Objects can
move, fill, change, fade and persist across narration lines. `[act] name pose mood`
directs a character independently of the narrator's voice. Ambiguous narrator
directions and repeated standing shots now appear as review warnings.

See **Visual storytelling: Explain panel** in SCRIPT_FORMAT.md and the
`scripts/explain_*.txt` examples. This is a local visual-authoring toolkit;
it does not automatically invent arbitrary visual scenes from prose.


## Continuous visual actions

In an existing `[visual board]`, define and `[place]` both items, then add:

```text
[action] pick | person | parcel
NARRATOR: First, pick it up.
[action] give | person | friend
NARRATOR: Then pass it over.
```

Actions run during the following narration beat and persist into the next beat.
Optional fourth field `@word` starts at a word in that narration (estimated timing).
Supported recipes: `pick`, `give`, `put`, `sit`, `walk`, `pour`, `spill`, `open`, `close`, `break`, `flow`.
Give/put use the prop previously picked up. Sit targets a `seat`; open/close target a `door`.
Pour transfers a free cup/jug into another free cup/jug; spill transfers into a `puddle`.
Fluid uses the item's 0–100 value. Break targets a box, gear or machine.
Flow sends a signal to a target; a machine's lamps turn green.
New symbols: cup, jug, puddle, door, gear, machine.
Use one action per involved object per beat; conflicting animations are rejected.

Open Explain for five runnable examples, also saved as `scripts/actions_*.txt`.
These are deterministic schematic interactions, not a physics simulation or automatic interpretation of narration.
Contact actions use a simplified articulated body with existing character heads and colours.
Existing ordinary character poses remain available outside these actions.
