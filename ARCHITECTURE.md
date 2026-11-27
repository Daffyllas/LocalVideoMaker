# How this project works

Every file, what it does, and how they fit together.

---

## The one-paragraph version

You write a **plain text script**. A parser turns it into a list of **beats**
(one moment on screen each). A **voice engine** speaks every line and measures
how long each clip is — that measurement is what times the whole video. A
**drawing engine** draws every frame with code. **ffmpeg** glues the frames and
audio into MP4s. Nothing is downloaded, nothing is uploaded, no account exists.

```
script.txt
    |
    |  screenplay.py          text  ->  beats
    v
  BEATS  ────────────────────────────────────────┐
    |                                            |
    |  tts.py + clone_worker.py                  |  style_*/horizontal.py
    |  speak every line, measure each one        |  draw every frame
    v                                            v
durations.json  ──── timing drives ───────>   frames/*.png
    |                                            |
    |  style_*/audio.py                          |
    |  music + sfx + voices -> one track         |
    v                                            v
audio/bed.wav                                 vframes/*.png
    |                                            |
    └──────────────  make_video.py  ─────────────┘
                     ffmpeg encode
                            |
                            v
              video_16x9.mp4, video_9x16.mp4,
              cover_16x9.png, cover_9x16.png
```

---

## Things you open

### `edit.bat`
Double-click target for the visual editor. Checks Python is installed, installs
numpy and Pillow if missing, then starts `editor.py`. That's all it does.

### `run.bat`
Double-click target for rendering without the editor. Does more work: finds
Python, downloads ffmpeg into `tools/` the first time, checks that the voice
engine and at least one recorded voice exist, then calls `make_video.py`.
Takes optional arguments — `run.bat --style studio script.txt out\v2`.

### `script.txt`
**Your script.** The thing you actually edit. Plain text. The Save button in the
editor writes here.

### `scripts/`
Saved scripts you can render without disturbing `script.txt` -
`wardrobe.txt`, `procrastination.txt`, `militia.txt`, `wedding.txt`,
`test_room_reset.txt`.

### `SCRIPT_FORMAT.md`
The reference for writing scripts — every directive, mood, pose and scene.

### `README.md`
Setup and overview.

---

## The pipeline

### `editor.py`
The visual editor's **server**. Runs a small web server on your machine
(127.0.0.1:8733) and opens a browser page. It never touches the internet.

It handles:
- serving `editor.html`
- `/api/check` — parse the script, return the shot list or the error
- `/api/preview` — render one frame of one shot, as a PNG, in about half a second
- `/api/save` — write `script.txt`
- `/api/render` — launch `make_video.py` as a separate process, stream its log
- `/api/voice-*` — record, save, delete, preview and install voices

Two things worth knowing. It **imports the drawing engine directly** for
previews (fast, no process launch), but runs **rendering as a subprocess** (so a
crash mid-render can't take the editor down). And it decides the output folder:
`next_out_dir()` names each render after the script title so nothing is
overwritten.

### `editor.html`
The editor's **entire user interface** — one file, no framework, no build step.
The script pane, the shot list, the preview, the button palette, the Voices,
Cover and Music tabs. Talks to `editor.py` over JSON.

Everything that writes into the script goes through `setScript()`, and nothing
may assign `text.value` directly. A direct assignment wipes the browser's undo
history, so clicking a mood chip used to destroy your ability to undo anything
you had typed — measured: type two lines, Ctrl+Z works; click one step in the
music grid, Ctrl+Z never works again. Routing the change through the browser's
own editing command makes each click a normal undo step instead.

Kept deliberately separate from the Python: it communicates only over HTTP, so
if this ever becomes a real web app, this file survives unchanged.

### `make_video.py`
The **conductor**. Everything the pipeline does, in order:

1. Put the bundled ffmpeg on PATH; check fonts, the voice engine and
   recorded voices exist
2. If given a `.txt`, call the parser to produce beats
3. Ask the drawing engine for narration and timing
4. Ask it to draw all the frames (twice for the sketch style — landscape and portrait)
5. Run the audio mixer
6. Call ffmpeg to encode
7. Make the thumbnails

Run it directly if you prefer the command line:
`python make_video.py --script script.txt --out out/video/mine`

---

## `vm/` — the engine room

### `vm/screenplay.py`
**Text into beats.** The most important file in the project.

Reads your script line by line and produces a list of dictionaries — one per
shot — recording location, who is on screen, their pose and mood, what is
spoken, and any card or diagram. It also handles `CAST`, `VOICE`, `CAPTIONS`,
`[stage]`, and assigns each character a screen position.

Two design choices matter. It **never guesses**: anything it doesn't recognise
stops with a line number and a list of what it expected, rather than silently
producing a wrong video. And it records which script line each beat came from,
which is how the editor follows your cursor.

`to_module()` writes the beats out as a Python file — that's the
`_generated_beats.py` you'll find in output folders.

### `vm/tts.py`
**Narration and timing.** Wraps both voice engines:

- **Chatterbox** (`pregenerate_clones`) — your recorded voices, cached per line
- **Cloning** (`clone_batch`) — your own voice, via the worker below

It also holds `beat_duration()`, which is where the video's timing is decided: a
scene lasts as long as its speech, but never less than an explicit `dur`.

It keeps the cloning worker **alive between requests**. Loading that model costs
30-235 seconds, so a fresh process per line would spend the entire render
loading the same model over and over.

`take_check()` listens back to every line the model produces. A cloning model
occasionally gets stuck and hands back a flat, consonant-free drone instead of
speech — a real one measured 0.13 loudness variation and 0.049 zero-crossings
against 0.88 and 0.102 for the same voice working properly. Any line that
looks like that is thrown away and said again, up to `TAKE_TRIES` times, and
the best-scoring take is what survives. Every rule needs two signals to agree
before it rejects anything, the thresholds sit as named constants at the top of
the block, and a take that never comes clean is never written to the cache —
otherwise one bad clip would be frozen in for every future render.

### `vm/clone_worker.py`
**The voice cloning process.** The only file that imports torch and chatterbox,
and it runs under a *different Python* than everything else — see `tools/`.

Has two modes: one-shot batch, and `--serve`, where it stays alive and takes
jobs on stdin.

It captures the real stdout at startup and points `sys.stdout` at the log,
because libraries underneath it print uninvited — the watermarker announces
`loaded PerthNet (Implicit) at step 250,000` — and one stray line would corrupt
the JSON protocol.

### `vm/fonts.py`
**Finds a usable font on any operating system.** Checks the bundled fonts first,
then Windows, macOS and Linux system paths.

This exists because the original code hardcoded Linux font paths, so on Windows
every caption silently fell back to a tiny bitmap font and the thumbnail
generator crashed outright.

### `vm/cover.py`
**Thumbnails.** Draws `cover_16x9.png` and `cover_9x16.png` from the `COVER`
line in your script.

It draws the same characters the video does, through the same renderer.

---

## `vm/style_*/` — the drawing engines

Four art styles. Each folder is self-contained — **changing how something looks
means editing one file.**

| Folder | Styles | Notes |
|---|---|---|
| `style_sketch/` | `sketch`, `pastel`, `pixel` | The only renderer. Native 9:16 |

There were three others - `style_toon`, `style_pixel`, `style_studio`. Each
carried its own copy of the audio mixer and its own frame loop, accepted only
hand-written Python beat files, and had to be fixed separately every time
anything changed. They were deleted rather than maintained four times over.

### `style_sketch/horizontal.py`
The one that matters. Roughly:

- `P = dict(...)` — every colour. Recolouring the world is editing this
- `jpts`, `stroke`, `wob_ellipse` — the hand-drawn wobble. Seeded off each
  *shape*, not the frame number, so lines wobble like ink without shimmering
- `head()` — the face: eyes, brows, nose, mouth, beard, hat
- `character()` — the stick body and every pose. A person is a set of dials
  (`LOOK`), not a drawing: body, hair, costume (`GARB`), muscle (`BUILD`),
  what is in their hand (`HELD`) and where they are looking (`GAZE`)
- `HELD` — objects drawn around a **hand**, not a place in the frame. Every
  pose publishes one number, `HAND`, and the object is drawn there. That is
  why a phone survives standing, sitting, running and lying on the floor
  without twenty near-identical poses existing for it
- `SOCIAL_FN` — the phone's own furniture: a notification, a message, a
  comment, a counter. Drawn in `overlay()`, on the finished frame, above
  everything, in the top half where no subtitle can reach it
- `bg_image()` / `fg_image()` — locations. Foreground is what the character
  stands *behind*, like the desk
- `diagram()` — brain, clock, meter
- `caption()`, `bubble()`, `overlay()` — all on-screen text
- `render_beat()` — draws one shot, frame by frame
- `set_format()` — switches to portrait for the 9:16 pass

### `vm/groove.py`
**The music.** A step sequencer: six one-shot sounds — kick, snare, hat,
openhat, bass, chord — laid on a sixteenth-note grid from a *tune*, which is
tempo, a chord sequence, and one `x...x...` row per part. `TUNE` blocks in a
script are tunes; so is the built-in `groove`, which is defined here as a
calm/tense pair in exactly the same notation a writer would use.

`PRESETS` holds twelve ready-made tunes — `steady`, `tense`, `epic` and so on —
usable straight from `MUSIC:` without writing anything, and offered in the
editor as buttons that paste one into the script as an editable `TUNE` block. A
tune written in a script always beats a preset of the same name.

The sounds are synthesised, so this needs no audio files; anything in
`music/samples/` overrides its generated counterpart. Chord roots are folded
into the nearest octave (`_near`) — better voice leading, and it also stops the
level lurching bar to bar, because resampling a sample upward shortens and
loudens it. A ten-minute bed costs about a second to build and is deterministic,
so two renders of a video produce identical audio.

### `style_*/audio.py`
**The soundtrack.** Builds the sound effects and whichever music bed the script
asked for, lays the voice clips onto a timeline at the right moments, and writes
one `bed.wav`.

`MUSIC:` / `[music]` can name a tune, the built-in kit, the old tone bed, a file
in the music folder, or `off`, and the timeline is cut into segments accordingly
with a 1.6-second cross-fade at each change. Sequenced beds are built once
across the *whole* timeline and then sliced, so a tune that stops and comes back
comes back in time with itself rather than restarting its bar grid. Files are
decoded with ffmpeg and looped with a 2-second cross-fade if they are shorter
than the video. Everything is matched to the level the original synth bed sat
at, which is why the ducking, the limiter and the loudness pass did not have to
change. The beats module carries `MUSIC` (`{name: path}`) and `TUNES`, so this
file never has to know where the music folder is or how a name was spelled.

---

## Supporting folders

### `assets/fonts/`
Three DejaVu fonts, bundled so output is identical on every machine.

### `music/`
- your own audio files, named by `MUSIC:`
- `samples/` — optional `kick.wav`, `snare.wav`, `hat.wav`, `openhat.wav`,
  `bass.wav`, `chord.wav` that replace the generated ones

### `voices/`
- `custom/<name>/reference.wav` — a voice you recorded, with its clip cache beside it
- `custom/<name>/reference.wav` — **your recorded voice**, plus `voice.json`

### `tools/`
- `ffmpeg/` — downloaded on first run
- `voice_env/` — **a completely separate Python** with torch and chatterbox in it

That separation is deliberate. Chatterbox pins `torch` and `numpy<2`, which
would fight with the renderer's dependencies. Keeping it isolated means the base
app stays light, cloning is optional, and if the install goes wrong you delete
one folder and everything else still works.

- `install_voice_cloning.bat` — the same install the editor's button does

### `out/`
Rendered videos, one folder per render.

Inside each: the four deliverables, plus `frames/` and `vframes/` (every PNG),
`audio/` (each spoken line and the final mix), `durations.json` (the timing),
and `_generated_beats.py` (what the parser produced).

Safe to delete any of it. Keeping the intermediates means you can re-encode
without re-rendering.

### `requirements.txt`
`numpy`, `Pillow`. That's the whole base app; the voice engine installs
separately into `tools/voice_env`.

### `_editor_script.txt`
Scratch file — the editor writes your script here before rendering. Ignore it.

---

## Where to change things

| You want to... | Edit |
|---|---|
| Change colours | `P` at the top of `style_sketch/horizontal.py` |
| Change the face | `head()` in the same file |
| Change poses | `character()` |
| Add a location | `bg_image()` — **and** `SCENES` in `screenplay.py` |
| Add a mood or pose | `head()`/`character()` — **and** `POSES`/`EXPRS` in `screenplay.py` |
| Add a held object | `HELD` in `style_sketch/horizontal.py` — **and** `HOLDS` in `screenplay.py` |
| Add a social UI card | `SOCIAL_FN` in the same file — **and** `SOCIAL_KINDS` in `screenplay.py` |
| Change captions | `caption()`, `bubble()`, `overlay()` |
| Change the music | write a `TUNE` block, or use the editor's Music tab — `vm/groove.py` for the sounds and the built-in kit |
| Change when a take is rejected | `TAKE_*` constants in `vm/tts.py` |
| Change the script language | `screenplay.py` |
| Change the editor UI | `editor.html` |
| Change video quality | `encode()` in `make_video.py` |

The rule: **appearance is one file, new vocabulary is two** — the drawing code
and the parser's list of allowed words.
