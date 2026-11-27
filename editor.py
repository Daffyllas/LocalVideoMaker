#!/usr/bin/env python3
"""Visual editor for the video maker.

Runs a small local web server and opens a browser page: script on the left,
live preview of any shot on the right, click-to-insert for every scene, mood
and pose, and a Render button. Nothing leaves your machine and there are no
extra dependencies - it is the Python standard library plus the renderer that
is already here.

    python editor.py            (or double-click edit.bat on Windows)
"""
import base64, io, json, os, shutil, signal, subprocess, sys, threading, time, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "vm"))

PORT = int(os.environ.get("VM_EDITOR_PORT", "8733"))
SCRIPT_PATH = os.path.join(ROOT, "script.txt")
VOICES_DIR = os.path.join(ROOT, "voices", "custom")

# Read aloud when enrolling a voice. Varied phonetically so the clone has
# something to work with, and long enough to give the model real material.
ENROL_PHRASES = [
    "The quick brown fox jumps over the lazy dog while the sun sets behind "
    "the old stone bridge.",
    "I am recording my own voice, today, so that this application can speak "
    "with it later on.",
    "Seven bright yellow submarines floated quietly past the harbour wall as "
    "the evening bells rang out.",
    "She sells sea shells by the sea shore, and the shells she sells are "
    "surely sea shells.",
    "Numbers like one, two, three, forty seven and nine hundred should all "
    "sound perfectly natural here.",
]

import screenplay                                            # noqa: E402
import groove                                                # noqa: E402

# Something to open instead of a blank page. Nobody's first act should be
# inventing a script format from scratch, and every one of these is complete
# and renderable - so you can change one word, hit Render, and see the whole
# pipeline work before you learn a single directive.
#
# They live here rather than in scripts/ deliberately: they are part of the
# app, not files cluttering up your folder.
TEMPLATES = [
    ("A quiz", "asks the viewer questions and makes them answer", """\
TITLE: Three Questions Almost Everyone Gets Wrong
COVER: 3 QUESTIONS | ALMOST EVERYONE | GETS THEM WRONG
CAPTIONS: pop
MUSIC: thinking
CAST: max | stick | short | black | tan

[title] THREE QUESTIONS | ALMOST EVERYONE GETS WRONG

[scene desk]
NARRATOR: Three questions. Answer them out loud, before I do.

[label] QUESTION ONE
[list] QUESTION ONE | A bat and a ball cost one dollar ten | The bat costs one dollar more than the ball | How much is the ball?
[diagram meter] THINKING | 100 | 0
NARRATOR: You have ten seconds.
[pause] 1.4

[scene desk]
MAX (happy): Ten cents. Come on, that is easy.
NARRATOR (dazed): That is what almost everybody says. It is also wrong.
[list] THE ANSWER | The ball is 5 cents | The bat is 1 dollar 5 | Together, 1 dollar 10

[scene desk]
MAX (shock): Wait. Say that again.
NARRATOR: Your brain did not do the sum. It heard a dollar ten and a dollar, and handed you the ten.

[end] HOW MANY DID YOU GET? | Say it in the comments.
"""),
    ("An explainer", "one idea, taken apart", """\
TITLE: Why Do We Get Hiccups?
COVER: WHY DO WE | GET | HICCUPS?
MUSIC: steady
CAST: sam | stick | short | brown | pale

[title] WHY DO WE | GET HICCUPS?

[scene living]
NARRATOR: A hiccup is not a stomach problem. It is a nerve problem.
SAM (dazed): Then why does it happen after I eat?

[scene living]
[label] THE NERVE
NARRATOR: The phrenic nerve runs from your neck all the way down to your diaphragm.
[list] THE ROUTE | Starts at the neck | Runs past the stomach | Ends at the diaphragm
NARRATOR: A full stomach presses on it, the nerve fires, and the diaphragm jerks.

[scene living]
[shot] close
SAM (shock): So the hiccup is a misfire.
NARRATOR: A misfire on a wire that is far longer than it needs to be.

[note] Fish have the same nerve. In them, it is short.
[end] YOUR BODY IS SECOND-HAND. | Subscribe for more.
"""),
    ("A ranking", "a countdown list, the format that always works", """\
TITLE: Five Things That Are Older Than You Think
COVER: OLDER THAN | YOU | THINK
CAPTIONS: pop
MUSIC: driving
CAST: max | stick | short | black | tan

[title] FIVE THINGS | OLDER THAN YOU THINK

[scene desk]
NARRATOR: Five things that were already old when you assumed they were new.

[label] NUMBER FIVE
[list] THE FAX MACHINE | Patented in 1843 | Before the telephone | Before the light bulb
NARRATOR: The fax machine is older than the telephone. By thirty three years.
MAX (shock): That cannot be right.

[label] NUMBER FOUR
[list] OXFORD UNIVERSITY | Teaching since 1096 | Older than the Aztec Empire | By about 300 years
NARRATOR: Oxford was already teaching when the Aztec Empire had not been founded.

[scene desk]
MAX (dazed): I need to sit down.
NARRATOR: You are sitting down.

[end] WHICH ONE GOT YOU? | Tell me in the comments.
"""),
    ("A story", "two people, one problem", """\
TITLE: The Man Who Sold The Eiffel Tower
COVER: HE SOLD | THE EIFFEL | TOWER
MUSIC: tense
CAST: max | stick | short | black | tan
CAST: sam | heavy | bald | beard | olive

[title] THE MAN WHO SOLD | THE EIFFEL TOWER

[scene desk]
NARRATOR: In 1925, Victor Lustig read that the Eiffel Tower was rusting.
[label] PARIS, 1925
NARRATOR: The city could not afford the repairs. He decided that meant it was for sale.

[scene desk]
[stage] max, sam
MAX (happy): The government wishes to sell it for scrap. Discreetly, of course.
SAM (dazed): Discreetly.
MAX: A scandal, otherwise. You understand.

[scene desk]
[shot] close
NARRATOR: The dealer paid. Lustig took a train to Vienna the same afternoon.
[pause] 0.8
NARRATOR (wired): And when nobody reported it, he came back a month later and sold it again.

[end] HE WAS NEVER CHARGED FOR IT. | Subscribe for more.
"""),

    # ---- the creator pack. Seven of them, and three carry no spoken
    # line at all: a short whose whole job is a character being a
    # person in a room does not need a narrator, and the engine had to
    # be able to prove that before the pack could be called finished.
    ("Creator: they said they're outside", 'the whole creator pack in one Short - a message, a freeze, a messy room, a hunt for the keys, and a punchline with no narration at all', """\
TITLE: They Said They're Outside
COVER: THEY SAID | THEY'RE OUTSIDE
FORMAT: 9x16
STYLE: pastel
CAPTIONS: pop
CAST: mia | skirt | long | brown | tan
NARRATOR BODY: mia
MUSIC: steady

# ---------------------------------------------------------------- at home
# Nothing is happening. That is the whole first shot - the calm it costs
# nothing to establish and everything to skip.
[scene living]
[stage] mia
[hold] mia phone
[look] mia phone
[shot] close
MIA (lie, blissed):

[label] 7:58 PM
MIA (lie, happy):

# ---------------------------------------------------------------- the text
[sfx] ding
[message] MIA'S LIFT | I'm outside

[look] mia camera
[shot] close
MIA (shockphone, shock):

[title] OUTSIDE?

# ------------------------------------------------------------- not ready
[scene bed messy]
[stage] mia
[hold] mia none
[look] mia down
MIA (freeze, awkward):

[label] NOT READY
MIA (search, panic):

# ------------------------------------------------------------ the closet
[scene closet messy]
[stage] mia
MIA (search, strain):

[hold] mia clothes
MIA (dress, wired):

# ------------------------------------------------------------- the reply
[scene bed messy]
[stage] mia
[hold] mia phone
[look] mia phone
MIA (texting, awkward):

[comment] her | two minutes | (a lie)

[message] MIA'S LIFT | still outside

# -------------------------------------------------------------- the keys
[scene hallway]
[stage] mia
[hold] mia none
[look] mia down
MIA (search, panic):

[pop] key
MIA (celebrate, happy):

# --------------------------------------------------------------- the door
[hold] mia keys
[look] mia camera
MIA (rush, wired):

[scene street]
[stage] mia
MIA (rush, happy):

# -------------------------------------------------------- and the phone
[label] WAIT
MIA (freeze, shock):

[look] mia away
[shot] close
MIA (facepalm, embarrassed):

[title] THE PHONE | IS ON THE BED

[end] EVERY TIME | see you in the next one
"""),
    ('Creator: checking the views', 'posted it, waited, looked. Three counters and a face', """\
TITLE: Checking The Views
COVER: I POSTED IT | THEN I WAITED
FORMAT: 9x16
STYLE: pastel
CAPTIONS: pop
CAST: mia | skirt | long | brown | tan
NARRATOR BODY: mia
MUSIC: thinking

[scene creatorstudio]
[stage] mia
[hold] mia phone
[look] mia phone
[shot] mid
MIA (film, happy):

[label] POSTED
MIA (celebrate, happy):

# a minute later
[counter] VIEWS | 3
[shot] close
MIA (phone, neutral):

[pause] 0.8

[counter] VIEWS | 11
MIA (scroll, bored):

[counter] VIEWS | 1.2K
MIA (shockphone, shock):

[counter] VIEWS | 2.8M
MIA (celebrate, wired):

[comment] user_2481 | who let her cook | 4.2K
MIA (facepalm, embarrassed):

[end] EVERY TIME | see you in the next one
"""),
    ('Creator: POV, somebody walks in', 'a POV skit with two people and no narration', """\
TITLE: POV Somebody Walks In
COVER: POV | SOMEBODY WALKS IN
FORMAT: 9x16
STYLE: pastel
CAPTIONS: pop
CAST: mia | skirt | long | brown | tan
CAST: dan | stick | short | black
MUSIC: playful

[title] POV | you are two takes in

[scene creatorstudio]
[stage] mia
[look] mia camera
[shot] mid
MIA (film, happy):

[label] TAKE 3
MIA (vogue, smug):

[stage] mia, dan
[look] mia camera
MIA (freeze, awkward):

DAN (stand, confused): ...are you talking to me?

[look] mia away
MIA (hideface, embarrassed):

[end] TAKE 4 | see you in the next one
"""),
    ('Creator: acting normal after tripping', 'a visual joke - nobody says a word in it', """\
TITLE: Acting Normal
COVER: NOBODY SAW THAT | RIGHT?
FORMAT: 9x16
STYLE: pastel
CAPTIONS: none
CAST: mia | skirt | long | brown | tan
MUSIC: playful

[scene street]
[stage] mia
[hold] mia phone
[look] mia phone
MIA (rush, happy):

[sfx] thud
[fx] shake
MIA (collapse, shock):

[pause] 0.7

[look] mia left
MIA (peek, awkward):

[look] mia right
MIA (peek, sus):

[crowd] 8
MIA (freeze, embarrassed):

[crowd] 0
[hold] mia none
[look] mia camera
MIA (vogue, smug):

[end] NOBODY SAW THAT | nobody saw that
"""),
    ('Creator: replying to a comment', 'one comment, one reaction, one reply', """\
TITLE: Replying To This One
COVER: REPLYING TO | THIS ONE
FORMAT: 9x16
STYLE: pastel
CAPTIONS: pop
CAST: mia | skirt | long | brown | tan
NARRATOR BODY: mia
MUSIC: thinking

[scene living]
[stage] mia
[hold] mia phone
[look] mia phone
[shot] mid
MIA (scroll, neutral):

[comment] user_9210 | why does she walk like that | 12.4K
[shot] close
MIA (shockphone, shock):

MIA (bored, bored): Twelve thousand people agreed with this.

[look] mia camera
MIA (showphone, smug): So I filmed myself walking.

[comment] off
[scene street]
[stage] mia
[hold] mia none
MIA (rush, wired):

[label] IT IS WORSE
MIA (facepalm, embarrassed):

[end] THEY WERE RIGHT | see you in the next one
"""),
    ('Creator: two minutes away', 'getting ready against a clock, with the room getting worse', """\
TITLE: Two Minutes Away
COVER: TWO MINUTES | AWAY
FORMAT: 9x16
STYLE: pastel
CAPTIONS: pop
CAST: mia | skirt | long | brown | tan
MUSIC: tense

[scene bed]
[stage] mia
[hold] mia phone
[look] mia phone
MIA (lie, blissed):

[notification] TAXI | 2 minutes away
[shot] close
MIA (shockphone, shock):

[scene closet messy]
[stage] mia
[hold] mia none
MIA (search, panic):

[hold] mia clothes
MIA (dress, wired):

[scene vanity messy]
[stage] mia
[hold] mia brush
[look] mia down
MIA (makeup, strain):

[notification] TAXI | Your driver has arrived
MIA (freeze, awkward):

[scene hallway]
[stage] mia
[hold] mia none
MIA (search, panic):

[pop key]
[hold] mia keys
MIA (celebrate, happy):

[notification] TAXI | Trip cancelled
MIA (facepalm, exhausted):

[end] EVERY SINGLE TIME | see you in the next one
"""),
    ('Creator: the trend', 'a dance with no dialogue at all - the music carries it', """\
TITLE: Learning The Trend
COVER: I LEARNED IT | IN ONE DAY
FORMAT: 9x16
STYLE: pastel
CAPTIONS: none
CAST: mia | skirt | long | brown | tan
MUSIC: montage

[title] DAY 1

[scene creatorstudio]
[stage] mia
[look] mia camera
MIA (dance, strain):

MIA (dance, panic):

MIA (collapse, exhausted):

[title] DAY 2

[stage] mia
MIA (dance, strain):

MIA (dance, happy):

[title] DAY 3

[stage] mia
MIA (dance, wired):

MIA (vogue, smug):

[counter] VIEWS | 41
MIA (bored, bored):

[end] THREE DAYS | forty one views
"""),
]


def mix_under(music, voice, sr):
    """Music under speech, through the same chain the renderer uses.

    A tune played on its own tells you almost nothing: the question is whether
    it works underneath a talking voice, ducked and limited, and that is the
    one thing you could previously only find out by rendering a whole video.
    The numbers here are the renderer's, deliberately - a preview that flatters
    the music would be worse than no preview.
    """
    import numpy as np

    def smooth(x, seconds):
        k = max(1, int(seconds * sr))
        if k < 2:
            return x
        pad = np.concatenate([np.full(k, x[0]), x, np.full(k, x[-1])])
        c = np.cumsum(pad, dtype=np.float64)
        return ((c[k:] - c[:-k]) / k)[:len(x)].astype(np.float32)

    n = min(len(music), len(voice))
    music, voice = music[:n], voice[:n]
    rms = float(np.sqrt((music ** 2).mean()))
    if rms > 1e-9:
        music = music * (0.054 / rms)        # the level a bed sits at
    talking = (np.abs(voice) > 0.015).astype(np.float32)
    gate = np.clip(smooth(talking, 0.16) * 1.6, 0, 1)
    mix = music * 0.34 * (1.0 - 0.75 * gate) + voice * 0.92
    mix = (mix * 2.3).astype(np.float32)
    a, knee = np.abs(mix), 0.72
    over = a > knee
    if over.any():
        mix[over] = np.sign(mix[over]) * (knee + (1 - knee) *
                                          np.tanh((a[over] - knee) / (1 - knee)))
    peak = float(np.abs(mix).max()) or 1.0
    return mix * (0.97 / peak) if peak > 0.97 else mix

# The style modules are imported lazily: importing one pulls in Pillow and the
# whole drawing engine, which is slow, and we only need it once a preview is
# actually requested.
_styles = {}


# style name -> (renderer folder, art theme); mirrors make_video.ART, which
# now has exactly one renderer in it
_ART = {"sketch": ("style_sketch", "sketch"),
        "pastel": ("style_sketch", "pastel"),
        "pixel": ("style_sketch", "pixel"),
        "chibi": ("style_sketch", "chibi"),
        "inkline": ("style_sketch", "inkline")}


def get_style(name):
    """The module for a style, already switched to that style's look. Two style
    names can share one module, so the theme is re-applied on every call."""
    folder, theme = _ART.get(name, (None, None))
    if not folder:
        raise ValueError(f"no preview for style {name!r}")
    mod = _styles.get(folder)
    if mod is None:
        path = os.path.join(ROOT, "vm", folder)
        if path not in sys.path:
            sys.path.insert(0, path)
        import importlib
        mod = importlib.import_module("horizontal")
        if not hasattr(mod, "use"):
            raise ValueError(f"the {name} style does not support live preview")
        _styles[folder] = mod
    if theme and hasattr(mod, "set_theme"):
        mod.set_theme(theme)
    return mod


# --------------------------------------------------------------------- render
_render = {"running": False, "log": "", "done": False, "ok": False, "out": "",
           "cancelled": False, "removed": False}
# The running render, so it can be stopped. A render is a whole tree of
# processes - make_video, piper, ffmpeg, the voice worker - and killing only
# the one we started leaves the rest chewing the machine.
_proc = {"p": None}
_lock = threading.Lock()
_swatches = {}          # (style, kind, name) -> png bytes, drawn once
_sounds = {}            # (kind, name) -> wav bytes, synthesised once


def _brief_load():
    """The saved brief, or None if brief.py will not import."""
    try:
        sys.path.insert(0, os.path.join(ROOT, "vm"))
        import brief as _b
        return _b.load(ROOT)
    except Exception:
        return None


def _example_names():
    """Scripts that can serve as the shape example in the prompt.

    Your own, deliberately. A worked example is the largest single lever on
    what an AI hands back, and no example I could ship would be as good as a
    script of yours that already rendered and already works.
    """
    out = []
    if os.path.exists(SCRIPT_PATH):
        out.append("script.txt")
    d = os.path.join(ROOT, "scripts")
    if os.path.isdir(d):
        out += sorted(n for n in os.listdir(d) if n.lower().endswith(".txt"))
    return out


def _example_text(name):
    """The chosen example's text, or '' - never an exception."""
    if not name:
        return ""
    name = os.path.basename(str(name))
    for p in (os.path.join(ROOT, name), os.path.join(ROOT, "scripts", name)):
        try:
            if os.path.exists(p):
                with open(p, encoding="utf-8", errors="replace") as fh:
                    return fh.read().strip()
        except Exception:
            break
    return ""

# The renderer keeps the frame size and the current art style in module globals,
# so two drawing requests at once will move each other's format and style
# mid-picture. The browser fires a preview and a screenful of swatches together,
# so this is not a rare race - it is the normal case. One drawing at a time.
_draw = threading.Lock()


def kill_tree(p):
    """Stop a process and everything it started."""
    if p is None or p.poll() is not None:
        return False
    try:
        if os.name == "nt":
            # /T walks the children; without it ffmpeg keeps going on its own
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)],
                           capture_output=True)
        else:
            os.killpg(os.getpgid(p.pid), signal.SIGKILL)
    except Exception:
        try:
            p.kill()
        except Exception:
            pass
    return True


def force_writable(path):
    for root, dirs, files in os.walk(path):
        for n in dirs + files:
            try:
                os.chmod(os.path.join(root, n), 0o700)
            except OSError:
                pass


def remove_tree(path, tries=6, wait=0.5):
    """Delete a folder, allowing for Windows still holding the last file open.

    ffmpeg and piper have only just been killed; the handles they had can take
    a moment to go, so a single rmtree here fails often enough to be annoying.
    """
    for i in range(tries):
        try:
            shutil.rmtree(path)
            return True
        except FileNotFoundError:
            return True
        except OSError:
            force_writable(path)
            time.sleep(wait)
    return False



# --------------------------------------------------------------- add tiles
# The Add tab used to be a wall of words. A picture of what a button does is
# worth more than its name, and every one of these things is already something
# the renderer can draw - so the tile IS the thing, rendered small.
#
# Cards, diagrams and groups are drawn from a two-line script rather than a
# hand-built beat dict: that way the picture can never drift away from what the
# directive actually produces, because it went through the same parser.
TILE_SCRIPTS = {
    ("card", "title"): "[title] BIG LINE | small line\nNARRATOR: x",
    ("card", "list"): "[list] HEADING | one | two | three\nNARRATOR: x",
    ("card", "end"): "[end] THE END | subscribe\nNARRATOR: x",
    ("card", "note"): "[note] a line of small print on screen\nNARRATOR: x",
    ("card", "banner"): "[scene living]\n[label] HOUR 24\nNARRATOR: A whole day awake.",
    ("diagram", "brain"): "[diagram brain]\nNARRATOR: x",
    ("diagram", "clockface"): "[diagram clockface]\nNARRATOR: x",
    ("diagram", "meter"): "[diagram meter] WILLPOWER | 100 | 20\nNARRATOR: x",
    ("stage", "2"): "[scene living]\n[stage] sam, bob\nNARRATOR: Two of them.",
    ("stage", "4"): "[scene living]\n[stage] sam, bob, joe, hank\nNARRATOR: Four of them.",
    ("stage", "6"): "[scene living]\n[stage] sam, bob, joe, hank, pete, earl\nNARRATOR: Six.",
}

# ---- the CREATOR tab's pictures -------------------------------------------
# Generated from the parser's own lists rather than typed out here. The tab is
# fifty-odd buttons and every one of them needs a picture; a hand-written table
# that size drifts away from the vocabulary the first time anything is added,
# and the copy that drifts is always the one nobody regenerates.
_CR_CAST = "STYLE: pastel\nCAST: mia | skirt | long | brown\n"


def _creator_tiles():
    out = {}
    for name, _why in screenplay.vocabulary()["creator_poses"]:
        # a phone pose brings its own phone; everything else gets a plain room
        out[("creator", "pose:" + name)] = (
            _CR_CAST + "[scene creatorstudio]\n[stage] mia\n"
            "[shot] mid\nMIA (%s): x\n" % name)
    for name, _why in (screenplay.vocabulary()["fit_poses"]
                       + screenplay.vocabulary()["gear_poses"]):
        out[("creator", "pose:" + name)] = (
            _CR_CAST + "[scene creatorstudio]\n[stage] mia\n"
            "[shot] fit\nMIA (%s): x\n" % name)
    for dial, key in (("shoes", "shoes"), ("wrist", "wrist"), ("neck", "neck")):
        for row in screenplay.vocabulary()[key]:
            nm = row[0] if isinstance(row, (list, tuple)) else row
            out[("creator", "%s:%s" % (dial, nm))] = (
                "STYLE: pastel\nCAST: mia | skirt | long | brown | %s:%s\n"
                "[scene closet]\n[stage] mia\n[shot] fit\nMIA (fitfront): x\n"
                % (dial, nm))
    for name, _why in screenplay.vocabulary()["holds"]:
        out[("creator", "hold:" + name)] = (
            _CR_CAST + "[scene creatorstudio]\n[stage] mia\n"
            "[hold] mia %s\n[look] mia phone\n[shot] mid\nMIA: x\n" % name)
    for name in screenplay.vocabulary()["creator_scenes"]:
        out[("creator", "scene:" + name)] = (
            _CR_CAST + "[scene %s]\n[stage] mia\nMIA: x\n" % name)
    for name in screenplay.vocabulary()["creator_objects"]:
        out[("creator", "object:" + name)] = (
            _CR_CAST + "[scene creatorstudio]\n[stage] mia\n"
            "[pop %s]\nMIA: x\n" % name)
    for name, _why, example in screenplay.vocabulary()["socials"]:
        out[("creator", "social:" + name)] = (
            _CR_CAST + "[scene creatorstudio]\n[stage] mia\n"
            "[hold] mia phone\n%s\n" % example)
    for name in screenplay.vocabulary()["gazes"]:
        out[("creator", "gaze:" + name)] = (
            _CR_CAST + "[scene creatorstudio]\n[stage] mia\n"
            "[look] mia %s\n[shot] close\nMIA: x\n" % name)
    return out


TILE_SCRIPTS.update(_creator_tiles())
_tiles = {}


def tile_png(kind, name, text, index, style, portrait, width=248):
    """One small picture of what a button in the Add tab does."""
    from PIL import Image
    key = None
    if kind in ("camera", "caption"):
        # these two depend on the shot you are looking at, so the picture has
        # to be YOUR shot with the setting applied - a stock image would be
        # showing somebody else's scene
        beats, meta = screenplay.parse(text)
        if not beats:
            return None
        i = max(0, min(int(index), len(beats) - 1))
        b = dict(beats[i])
        if not b.get("chars"):
            for j in range(i, -1, -1):        # nearest shot with a person in it
                if beats[j].get("chars"):
                    b = dict(beats[j])
                    break
        if kind == "camera":
            b["shot"] = name
        else:
            b["captions"] = name
        cast = dict(meta.get("cast") or {})
        for sp in meta.get("speakers", []):
            if sp != "narr":
                cast.setdefault(sp, {"hair": screenplay.hair_index(sp),
                                     "beard": False, "hat": False})
        key = (kind, name, style, portrait, repr(b))
    else:
        src = TILE_SCRIPTS.get((kind, name))
        if not src:
            return None
        beats, meta = screenplay.parse(src)
        b = beats[0]
        cast = dict(meta.get("cast") or {})
        for sp in meta.get("speakers", []):
            if sp != "narr":
                cast.setdefault(sp, {"hair": screenplay.hair_index(sp),
                                     "beard": False, "hat": False})
        key = (kind, name, style, portrait)
    if key in _tiles:
        return _tiles[key]
    with _draw:
        mod = get_style(style)
        mod.use(beats, {}, b.get("captions") or meta.get("captions") or "on", cast,
                meta.get("narrator_body"), meta.get("tone"),
                # The preview has to be the render. A script that asks
                # for the director or for movement and does not get them
                # in the panel is a panel that lies.
                meta.get("director"), meta.get("debug"),
                meta.get("movement"))
        if hasattr(mod, "set_format"):
            mod.set_format(*((404, 720) if portrait else (720, 405)), 2)
        frames = mod.render_beat(b, 1.0, 11)
    im = Image.fromarray(frames[len(frames) // 2])
    im = im.resize((width, max(1, round(width * im.height / im.width))),
                   Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    _tiles[key] = buf.getvalue()
    return _tiles[key]


COVER_DIR = os.path.join(ROOT, "covers")


def cover_images():
    os.makedirs(COVER_DIR, exist_ok=True)
    return sorted(f for f in os.listdir(COVER_DIR)
                  if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))


def cover_background(text, style, portrait, layout, width=760):
    """The thumbnail WITHOUT its text, for the Cover tab to draw text over.

    Text is left off on purpose. The tab lays the three lines out as real HTML
    on top, which is what makes dragging them feel like dragging something
    rather than waiting for a server round trip per pixel.
    """
    from PIL import Image
    import cover as _cover
    beats, meta = screenplay.parse(text)
    cast = dict(meta.get("cast") or {})
    for sp in meta.get("speakers", []):
        if sp != "narr":
            cast.setdefault(sp, {"hair": screenplay.hair_index(sp),
                                 "beard": False, "hat": False})
    w, h = (1080, 1920) if portrait else (1920, 1080)
    with _draw:
        get_style(style)                       # puts the renderer on sys.path
        im = _cover.background(beats, cast, style, w, h, layout)
    im = im.resize((width, max(1, round(width * h / w))), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def render_worker(text, style, outdir):
    with _lock:
        _render.update(running=True, log="", done=False, ok=False, out=outdir,
                       cancelled=False, removed=False)
    # only a folder this render made is ours to throw away again
    ours = not os.path.isdir(outdir)
    try:
        tmp = os.path.join(ROOT, "_editor_script.txt")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
        cmd = [sys.executable, "-u", os.path.join(ROOT, "make_video.py"),
               "--script", tmp, "--out", outdir]
        if style:                # normally empty: the script's STYLE: line decides
            cmd[3:3] = ["--style", style]
        p = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, text=True,
                             encoding="utf-8", errors="replace",
                             # its own process group, so one signal stops the
                             # whole render rather than just the launcher
                             start_new_session=(os.name != "nt"))
        with _lock:
            _proc["p"] = p
        for line in p.stdout:
            with _lock:
                _render["log"] += line
        p.wait()
        with _lock:
            _proc["p"] = None
            cancelled = _render["cancelled"]
        removed = False
        if cancelled:
            if ours:
                removed = remove_tree(outdir)
                note = ("\nStopped. Deleted the half-finished folder:\n" + outdir
                        if removed else
                        "\nStopped. Could not delete " + outdir +
                        " - something still has a file open there.\n")
            else:
                # the folder was already there before this render, so it may
                # hold a video from last time. Not ours to delete.
                note = ("\nStopped. Left " + outdir +
                        " alone - it existed before this render.\n")
            with _lock:
                _render["log"] += note + "\n"
        with _lock:
            _render.update(running=False, done=True, removed=removed,
                           ok=(p.returncode == 0 and not cancelled))
    except Exception as e:                                   # pragma: no cover
        with _lock:
            _render.update(running=False, done=True, ok=False,
                           log=_render["log"] + f"\n{type(e).__name__}: {e}\n")


_try = {"running": False, "log": "", "ok": False, "done": False, "wav": None}


def try_worker(name, text, ref):
    def emit(m):
        with _lock:
            _try["log"] += m + "\n"
    with _lock:
        _try.update(running=True, log="", ok=False, done=False, wav=None)
    out = os.path.join(VOICES_DIR, name, "_preview.wav")
    try:
        sys.path.insert(0, os.path.join(ROOT, "vm"))
        import tts as _tts
        emit("starting - the first one loads the model, which takes a few minutes")
        _tts.clone_batch(ref, [{"text": text, "out": out}], on_log=emit)
        with open(out, "rb") as f:
            wav = base64.b64encode(f.read()).decode()
        with _lock:
            _try.update(running=False, ok=True, done=True, wav=wav)
    except SystemExit as e:
        emit(str(e).strip())
        with _lock:
            _try.update(running=False, ok=False, done=True)
    except Exception as e:
        emit(f"{type(e).__name__}: {e}")
        with _lock:
            _try.update(running=False, ok=False, done=True)


_install = {"running": False, "log": "", "ok": False, "done": False}


def install_worker():
    """Create the isolated cloning environment and install Chatterbox into it.

    Same work the batch file does, but driven from the UI so nobody has to find
    and run a script. CPU wheels first - the default index pulls ~2GB of CUDA
    libraries that are useless without an NVIDIA card.
    """
    def emit(m):
        with _lock:
            _install["log"] += m + "\n"

    with _lock:
        _install.update(running=True, log="", ok=False, done=False)
    try:
        env = os.path.join(ROOT, "tools", "voice_env")
        py = (os.path.join(env, "Scripts", "python.exe") if os.name == "nt"
              else os.path.join(env, "bin", "python"))
        if not os.path.exists(py):
            emit("[1/3] creating an isolated environment ...")
            r = subprocess.run([sys.executable, "-m", "venv", env],
                               capture_output=True, text=True)
            if r.returncode != 0:
                emit(r.stderr[-1500:] or "could not create the environment")
                raise RuntimeError("venv failed")

        def pip(args, label):
            emit(label)
            p = subprocess.Popen([py, "-m", "pip"] + args, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True,
                                 encoding="utf-8", errors="replace")
            for line in p.stdout:
                line = line.rstrip()
                # pip is extremely chatty; keep the lines that mean something
                if line and not line.startswith(("  ", "Requirement already")):
                    emit(line[:160])
            p.wait()
            return p.returncode

        pip(["install", "--quiet", "--upgrade", "pip"], "[2/3] preparing pip ...")
        rc = pip(["install", "--index-url", "https://download.pytorch.org/whl/cpu",
                  "torch==2.6.0", "torchaudio==2.6.0"],
                 "[2/3] installing PyTorch (CPU build) ...")
        if rc != 0:
            emit("      CPU index unavailable, using the default one ...")
            rc = pip(["install", "torch==2.6.0", "torchaudio==2.6.0"],
                     "[2/3] installing PyTorch ...")
        if rc != 0:
            raise RuntimeError("torch install failed")

        if pip(["install", "chatterbox-tts"], "[3/3] installing Chatterbox ...") != 0:
            raise RuntimeError("chatterbox install failed")

        ok = subprocess.run([py, "-c", "import chatterbox"], capture_output=True)
        if ok.returncode != 0:
            emit((ok.stderr or b"").decode("utf-8", "replace")[-800:])
            raise RuntimeError("chatterbox will not import")

        emit("")
        emit("Done. Press 'Try it' on a voice - the first one downloads the "
             "model (about 1 GB) so it will be slow once.")
        with _lock:
            _install.update(running=False, ok=True, done=True)
    except Exception as e:
        emit(f"FAILED: {e}")
        with _lock:
            _install.update(running=False, ok=False, done=True)


# --------------------------------------------------------------------- http
def visual_story_warnings(beats):
    """Conservative storyboard hints, not claims to understand narration."""
    warnings = []
    run = []
    for b in beats:
        chars = b.get('chars') or []
        explaining = any(b.get(k) for k in ('visual', 'diagram', 'chart', 'social'))
        # a [do] action or a [world] effect is movement too: a man crouched
        # over a fire drill is written as (mood, idle) plus [do] firedrill
        acting = any(v and str(v[0]) not in ('', 'off') for v in (b.get('actions') or {}).values()) or bool(b.get('world'))
        if b.get('line') and chars and not explaining and not acting and all(c[2] == 'stand' for c in chars):
            run.append(b)
            if len(run) == 5:
                warnings.append(f"Shots near line {run[0].get('_line', '?')}: five spoken shots only use standing poses. Consider an action, comparison or cutaway in Explain.")
        else:
            run = []
    return warnings


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):                               # keep the console quiet
        pass

    # ---- helpers
    def _send(self, code, body, ctype="application/json", extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        # The browser gives up on slow requests and closes the socket. Writing
        # to it then raises, and if that escapes the handler the whole request
        # thread dumps a traceback - so every write here is best-effort.
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
            self.close_connection = True

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj))

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    # ---- routes
    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            try:
                with open(os.path.join(ROOT, "editor.html"), "rb") as f:
                    return self._send(200, f.read(), "text/html; charset=utf-8")
            except FileNotFoundError:
                return self._send(500, "editor.html is missing", "text/plain")
        if path == "/api/script":
            text = ""
            if os.path.exists(SCRIPT_PATH):
                with open(SCRIPT_PATH, encoding="utf-8-sig") as f:
                    text = f.read()
            return self._json({"text": text})
        if path == "/api/status":
            with _lock:
                return self._json(dict(_render))
        if path == "/api/brief":
            sys.path.insert(0, os.path.join(ROOT, "vm"))
            import brief as _brief
            return self._json({"ok": True, "brief": _brief.load(ROOT),
                               "fields": [list(f) for f in _brief.FIELDS],
                               "examples": _example_names()})
        if path == "/api/vocab":
            return self._json({"ok": True, **screenplay.vocabulary()})
        if path == "/api/templates":
            return self._json({"ok": True, "templates": [
                {"name": n, "why": w, "text": t} for n, w, t in TEMPLATES]})
        if path == "/api/music":
            return self._json({"ok": True, "tracks": screenplay.music_names(),
                               "folder": screenplay.music_dir(),
                               "presets": groove.preset_list()})
        if path.startswith("/api/swatch"):
            from urllib.parse import parse_qs
            q = parse_qs(urlparse(self.path).query)
            kind = (q.get("kind") or ["mood"])[0]
            name = (q.get("name") or ["neutral"])[0]
            style = (q.get("style") or ["sketch"])[0]
            if kind == "style":
                style = name          # a style swatch is a picture of itself
            # the picker sends the CAST words of the person it is dressing, so
            # every picture shows YOUR character rather than a stranger
            words = [w for w in (q.get("look") or [""])[0].split(",") if w]
            who = (q.get("who") or ["swatch"])[0][:40] or "swatch"
            look = screenplay.look_from_words(words, who) if words else None
            key = (style, kind, name, ",".join(words), who)
            if key not in _swatches:
                with _draw:
                    mod = get_style(style)
                    if not hasattr(mod, "swatch"):
                        return self._send(404, "no swatches for this style",
                                          "text/plain")
                    if hasattr(mod, "set_format"):
                        mod.set_format(1280, 720, 2)
                    buf = io.BytesIO()
                    mod.swatch(kind, name, 132, look=look,
                               seed=who).save(buf, "PNG")
                    _swatches[key] = buf.getvalue()
            return self._send(200, _swatches[key], "image/png")
        if path.startswith("/api/sound"):
            # The picker plays the real thing rather than describing it. These
            # are synthesised, so there is no file to find and no folder of
            # samples to ship - see vm/style_sketch/sounds.py.
            from urllib.parse import parse_qs
            import wave as _wave
            q = parse_qs(urlparse(self.path).query)
            kind = (q.get("kind") or ["fx"])[0]
            name = (q.get("name") or [""])[0]
            key = (kind, name)
            if key not in _sounds:
                sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))
                try:
                    import sounds as _snd
                    import numpy as _np
                except Exception as e:
                    return self._send(500, f"no sound engine: {e}", "text/plain")
                sig = _snd.effect(name) if kind == "fx" else _snd.obj(name)
                if sig is None:
                    return self._send(404, "nothing makes that sound",
                                      "text/plain")
                amp = _snd.level(name) if kind == "fx" else _snd.OBJECT_LEVEL
                # Louder than it will be in the video, because here it is on
                # its own with no voice to sit underneath.
                a = _np.clip(sig * amp * 3.2, -1, 1)
                buf = io.BytesIO()
                w = _wave.open(buf, "wb")
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(_snd.SR)
                w.writeframes((a * 32767).astype("<i2").tobytes())
                w.close()
                _sounds[key] = buf.getvalue()
            return self._send(200, _sounds[key], "audio/wav")
        if path == "/api/cover-images":
            return self._json({"ok": True, "images": cover_images()})
        if path == "/api/font":
            # the Cover tab draws its draggable text in the same typeface the
            # renderer uses, or the preview would lie about where things sit
            sys.path.insert(0, os.path.join(ROOT, "vm"))
            import fonts as _f
            p = _f._resolve("bold")
            if not p or not os.path.exists(p):
                return self._send(404, "no font", "text/plain")
            with open(p, "rb") as fh:
                return self._send(200, fh.read(), "font/ttf")
        if path == "/api/voice-try-status":
            with _lock:
                return self._json(dict(_try))
        if path == "/api/voice-install-status":
            with _lock:
                return self._json(dict(_install))
        if path == "/api/voices":
            return self._json({"ok": True, "voices": list_voices(),
                               "phrases": ENROL_PHRASES,
                               "engine": clone_engine_status()})
        if path.startswith("/api/voice-audio/"):
            name = safe_name(path.rsplit("/", 1)[-1])
            f = os.path.join(VOICES_DIR, name, "reference.wav")
            if not os.path.exists(f):
                return self._send(404, "no such voice", "text/plain")
            with open(f, "rb") as fh:
                return self._send(200, fh.read(), "audio/wav")
        return self._send(404, "not found", "text/plain")

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            if path == "/api/check":
                return self.api_check()
            if path == "/api/review":
                return self.api_review()
            if path == "/api/brief":
                return self.api_brief()
            if path == "/api/preview":
                return self.api_preview()
            if path == "/api/tile":
                return self.api_tile()
            if path == "/api/cover":
                return self.api_cover()
            if path == "/api/cover-upload":
                return self.api_cover_upload()
            if path == "/api/cover-delete":
                return self.api_cover_delete()
            if path == "/api/tune-play":
                return self.api_tune_play()
            if path == "/api/save":
                return self.api_save()
            if path == "/api/render":
                return self.api_render()
            if path == "/api/cancel":
                return self.api_cancel()
            if path == "/api/voice-save":
                return self.api_voice_save()
            if path == "/api/voice-delete":
                return self.api_voice_delete()
            if path == "/api/voice-try":
                return self.api_voice_try()
            if path == "/api/voice-install":
                with _lock:
                    if _install["running"]:
                        return self._json({"ok": False})
                threading.Thread(target=install_worker, daemon=True).start()
                return self._json({"ok": True})
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True        # client walked away; nothing to say
            return
        except Exception as e:
            import traceback
            traceback.print_exc()
            return self._json({"ok": False, "error": {"message": f"{type(e).__name__}: {e}"}})
        return self._send(404, "not found", "text/plain")

    def api_brief(self):
        """Save the brief, and hand back the prompt it turns into.

        The prompt is the whole point: no model runs here, so what this
        produces is one block of text to paste into whichever AI you already
        have open - with the live vocabulary attached, because the parser
        refuses anything it does not recognise and that list is generated from
        the parser itself.
        """
        sys.path.insert(0, os.path.join(ROOT, "vm"))
        import brief as _brief
        body = self._body()
        kept = _brief.save(body.get("brief") or {}, ROOT)
        try:
            with open(os.path.join(ROOT, "VOCABULARY.md"), encoding="utf-8") as fh:
                vocab = fh.read()
        except Exception:
            vocab = screenplay.to_markdown()
        # A shape example. Few-shot is the largest single lever on what comes
        # back, and the best examples available are the scripts that already
        # work - so the example is one of your own, named here rather than
        # shipped with the app.
        ex = _example_text(kept.get("example"))
        w, ln = _brief.budget(kept)
        return self._json({"ok": True, "brief": kept,
                           "prompt": _brief.prompt(kept, vocab, ex),
                           "band": _brief.gap_band(kept),
                           "words": _brief.words_per_beat(kept),
                           "budget": [w, ln],
                           "examples": _example_names(),
                           "example_chars": len(ex)})

    def api_review(self):
        """Everything about a script you can know without rendering it.

        No model, no network, no cost - see vm/check.py. It exists because
        cloning a voice takes about twenty-five minutes and finding a
        ten-second dead patch afterwards is finding it too late.
        """
        text = self._body().get("text", "")
        try:
            beats, meta = screenplay.parse(text)
        except screenplay.ScriptError as e:
            return self._json({"ok": False, "error": str(e)})
        sys.path.insert(0, os.path.join(ROOT, "vm"))
        try:
            import check as _check
        except Exception as e:
            return self._json({"ok": False, "error": "checker missing: %s" % e})
        r = _check.report(beats, meta, ROOT)
        cal = _check.calibrate(ROOT)
        return self._json({
            "ok": True,
            "seconds": r["seconds"],
            "counts": r["counts"],
            "findings": [{"level": lv, "where": w, "what": t}
                         for lv, w, t in r["findings"]],
            "calibrated": os.path.exists(os.path.join(ROOT, _check.CAL_FILE)),
            "rate": cal[0],
            # The same findings, written as an instruction rather than a
            # verdict. This is what makes the arrangement a loop: the app
            # cannot write, but it can read the script better than whatever
            # wrote it, and handing that back costs nothing.
            "fix": _check.fix_prompt(text, r["findings"], _brief_load()),
        })

    def api_check(self):
        text = self._body().get("text", "")
        try:
            beats, meta = screenplay.parse(text)
        except screenplay.ScriptError as e:
            msg = str(e)
            lineno = None
            if msg.startswith("line "):
                try:
                    lineno = int(msg.split()[1].rstrip(":"))
                except (IndexError, ValueError):
                    pass
            return self._json({"ok": False, "error": {"line": lineno, "message": msg}})
        words = sum(len(b["line"].split()) for b in beats if b.get("line"))
        shots = [{
            "id": b["id"],
            "line_no": b.get("_line"),
            "bg": b.get("bg"),
            "speaker": b.get("speaker"),
            "line": b.get("line"),
            "who": [c[0] for c in b.get("chars") or []],
            "shot": b.get("shot"),
            "kind": ("title" if b.get("title") else "list" if b.get("list")
                     else "end" if b.get("endcard") else "note" if b.get("note")
                     else "visual" if b.get("visual") else "diagram" if b.get("diagram") else "shot"),
        } for b in beats]
        # A script you have not recorded voices for yet is still worth writing
        # and previewing, so this is a warning rather than an error. It becomes
        # an error at render time, where it actually stops something.
        warn = screenplay.voice_problem(meta) if meta.get("voice_missing") else ""
        visual_warnings = list(meta.get("visual_warnings") or [])
        visual_warnings.extend(visual_story_warnings(beats))
        if visual_warnings:
            warn = "\n".join(filter(None, [warn] + visual_warnings[:5]))
        tunes = {k: {"name": t["name"], "tempo": t["tempo"],
                     "chords": t.get("chordtext", ""),
                     "rows": {p: "".join(".xX"[v] for v in r)
                              for p, r in t["rows"].items()}}
                 for k, t in (meta.get("tunes") or {}).items()}
        return self._json({"ok": True, "shots": shots, "cast": meta.get("cast", {}),
                           "speakers": meta.get("speakers", []),
                           "warn": warn, "voices": meta.get("voice_map", {}),
                           "captions": meta.get("captions") or "on",
                           "tunes": tunes, "music": meta.get("music") or "synth",
                           "parts": list(groove.PARTS),
                           "runtime": round(words / 2.6 + sum(
                               b.get("dur", 0) for b in beats if not b.get("line")))})

    def api_tune_play(self):
        """A few bars of a tune, as a .wav, without rendering anything.

        Writing music you cannot hear until a ten-minute render finishes is not
        writing music, it is guessing. This takes the tune as it stands in the
        editor - saved or not - and hands back audio in well under a second.
        """
        import wave
        import numpy as np
        d = self._body()
        SR = 22050
        try:
            if d.get("name") == "groove":
                spec, bars, tempo = groove.BUILTIN, 8, groove.BUILTIN["calm"]["tempo"]
            else:
                t = self._tune_from(d)
                spec, tempo = t, t["tempo"]
                bars = max(4, groove.bars_of(t) * 2)
        except (ValueError, KeyError) as e:
            return self._json({"ok": False, "error": str(e)})
        secs = bars * 4 * 60.0 / tempo
        n = int(secs * SR)
        # the built-in is a mood pair, so give it a curve that visits both
        tense = None
        if d.get("name") == "groove":
            tense = np.zeros(n, np.float32)
            tense[n // 2:] = 1.0
        samples = os.path.join(screenplay.music_dir(), "samples")
        # intro=False: an audition should start with the tune, not with the
        # bar of introduction a finished video wants
        a = groove.build(n, SR, spec, tense, folder=samples,
                         seed=str(d.get("name") or "tune"), intro=False)
        voice = self._voice_clip(n, SR) if d.get("under") else None
        if voice is None:
            peak = float(np.abs(a).max()) or 1.0
            a = a / peak * 0.85           # on its own, so not levelled to a bed
        else:
            a = mix_under(a, voice, SR)
        buf = io.BytesIO()
        w = wave.open(buf, "wb")
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
        w.close()
        return self._send(200, buf.getvalue(), "audio/wav",
                          extra={"X-Voice": "none" if voice is None else "yes"})

    def _voice_clip(self, n, sr):
        """A recorded voice, repeated to fill `n` samples. None if there is
        none - a script you have not recorded for is still worth writing."""
        import wave
        import numpy as np
        for name in list_voices():
            f = os.path.join(VOICES_DIR, name.get("name", ""), "reference.wav")
            if not os.path.exists(f):
                continue
            try:
                w = wave.open(f, "rb")
                a = np.frombuffer(w.readframes(w.getnframes()), np.int16)
                ch, fr = w.getnchannels(), w.getframerate()
                w.close()
                a = a.astype(np.float32) / 32768.0
                if ch == 2:
                    a = a.reshape(-1, 2).mean(1)
                if fr != sr:
                    a = np.interp(np.arange(0, len(a), fr / sr),
                                  np.arange(len(a)), a).astype(np.float32)
                if len(a) < sr * 0.5:
                    continue
                # a gap either side, so you hear the music come up between
                # sentences - which is most of what you are judging
                gap = np.zeros(int(sr * 1.2), np.float32)
                one = np.concatenate([gap, a, gap])
                out = np.tile(one, int(np.ceil(n / len(one))))[:n]
                rms = float(np.sqrt((out ** 2).mean()))
                return out * (0.16 / rms) if rms > 1e-6 else out
            except Exception:
                continue
        return None

    def _tune_from(self, d):
        """Build a tune from what the editor has on screen right now."""
        if d.get("preset"):
            return groove.preset(d["preset"])
        chords = None
        if (d.get("chords") or "").strip():
            chords = [groove.chord_of(c)
                      for c in screenplay._split(d["chords"]) if c.strip()]
        rows = {p: v for p, v in (d.get("rows") or {}).items()
                if p in groove.PARTS and v}
        if not rows:
            raise ValueError("this tune has no parts in it yet - "
                             "click some steps in")
        tempo = float(d.get("tempo") or groove.DEFAULT_TEMPO)
        if not 40 <= tempo <= 200:
            raise ValueError(f"tempo {tempo:g} is outside 40-200")
        return groove.tune(d.get("name") or "tune", tempo, chords, **rows)

    def api_preview(self):
        d = self._body()
        text = d.get("text", "")
        idx = int(d.get("index", 0))
        portrait = bool(d.get("portrait"))
        # Where in the shot to look. A shot is not one picture: the meter
        # drains, the clock spins, the camera drifts and the captions light up
        # word by word. Showing a fixed frame made all of that look frozen -
        # the meter in particular looked stuck at 40%, which is simply the
        # value it has at the moment the old preview happened to sample.
        try:
            at = min(max(float(d.get("t", 0.35)), 0.0), 1.0)
        except (TypeError, ValueError):
            at = 0.35
        beats, meta = screenplay.parse(text)
        # the script's own STYLE: line wins - the picker writes into the script,
        # so there is only ever one answer to what this video looks like
        style = meta.get("style") or d.get("style") or "sketch"
        idx = max(0, min(idx, len(beats) - 1))
        cast = dict(meta.get("cast") or {})
        for sp in meta.get("speakers", []):
            if sp != "narr":
                cast.setdefault(sp, {"hair": screenplay.hair_index(sp),
                                     "beard": False, "hat": False})
        from PIL import Image
        with _draw:
            mod = get_style(style)
            mod.use(beats, {}, meta.get("captions") or "on", cast,
                    meta.get("narrator_body"), meta.get("tone"),
                    meta.get("director"), meta.get("debug"),
                    meta.get("movement"))
            if hasattr(mod, "set_format"):
                mod.set_format(*((404, 720) if portrait else (720, 405)), 2)
            frames = mod.render_beat(beats[idx], 1.0, idx * 17)
        im = Image.fromarray(frames[int(round(at * (len(frames) - 1)))])
        buf = io.BytesIO()
        im.save(buf, "PNG")
        return self._json({"ok": True, "index": idx,
                           "png": base64.b64encode(buf.getvalue()).decode()})

    def api_tile(self):
        d = self._body()
        try:
            png = tile_png(d.get("kind", ""), d.get("name", ""),
                           d.get("text", ""), int(d.get("index", 0)),
                           d.get("style") or "sketch", bool(d.get("portrait")))
        except Exception as e:
            return self._json({"ok": False, "error": {"message": str(e)}})
        if not png:
            return self._json({"ok": False, "error": {"message": "no tile"}})
        return self._json({"ok": True, "png": base64.b64encode(png).decode()})

    def api_cover(self):
        d = self._body()
        try:
            lay = screenplay.cover_layout(d.get("layout") or "")
            png = cover_background(d.get("text", ""), d.get("style") or "sketch",
                                   bool(d.get("portrait")), lay)
        except screenplay.ScriptError as e:
            return self._json({"ok": False, "error": {"message": str(e)}})
        except Exception as e:
            return self._json({"ok": False, "error": {"message": str(e)}})
        return self._json({"ok": True, "png": base64.b64encode(png).decode()})

    def api_cover_upload(self):
        """Your own picture, dropped in from the browser."""
        d = self._body()
        name = safe_name(os.path.splitext(d.get("name", "") or "image")[0])[:40]
        ext = os.path.splitext(d.get("name", "") or "")[1].lower()
        if ext not in (".png", ".jpg", ".jpeg", ".webp"):
            return self._json({"ok": False, "error": {
                "message": "Use a .png, .jpg or .webp picture."}})
        raw = base64.b64decode((d.get("data") or "").split(",")[-1])
        if len(raw) < 200:
            return self._json({"ok": False, "error": {"message": "That file is empty."}})
        if len(raw) > 20 * 1024 * 1024:
            return self._json({"ok": False, "error": {
                "message": "That picture is over 20 MB - shrink it first."}})
        os.makedirs(COVER_DIR, exist_ok=True)
        fn = (name or "image") + ext
        with open(os.path.join(COVER_DIR, fn), "wb") as fh:
            fh.write(raw)
        return self._json({"ok": True, "name": fn, "images": cover_images()})

    def api_cover_delete(self):
        """Throw away a picture you added. Only ever from the covers folder -
        a name with a path in it is not a name."""
        name = os.path.basename((self._body().get("name") or "").strip())
        p = os.path.join(COVER_DIR, name)
        if not name or not os.path.isfile(p) or \
                os.path.dirname(os.path.abspath(p)) != os.path.abspath(COVER_DIR):
            return self._json({"ok": False, "error": {"message": "no such picture"}})
        try:
            os.remove(p)
        except OSError as e:
            return self._json({"ok": False, "error": {"message": str(e)}})
        return self._json({"ok": True, "images": cover_images()})

    def api_save(self):
        text = self._body().get("text", "")
        with open(SCRIPT_PATH, "w", encoding="utf-8") as f:
            f.write(text)
        return self._json({"ok": True, "path": SCRIPT_PATH})

    def api_render(self):
        d = self._body()
        with _lock:
            if _render["running"]:
                return self._json({"ok": False, "error": {"message": "already rendering"}})
        outdir = d.get("out") or next_out_dir(d.get("text", ""))
        t = threading.Thread(target=render_worker,
                             args=(d.get("text", ""), d.get("style") or "", outdir),
                             daemon=True)
        t.start()
        return self._json({"ok": True})

    def api_cancel(self):
        """Stop the running render. The flag goes up before the kill so the
        worker, which wakes as soon as the pipe closes, knows this was asked
        for rather than a crash."""
        with _lock:
            if not _render["running"]:
                return self._json({"ok": False, "message": "nothing is rendering"})
            _render["cancelled"] = True
            p = _proc["p"]
        killed = kill_tree(p)
        return self._json({"ok": True, "killed": killed})

    # ---- voices
    def api_voice_save(self):
        d = self._body()
        name = safe_name(d.get("name", ""))
        if not name:
            return self._json({"ok": False, "error": {
                "message": "Give the voice a name (letters and numbers)."}})
        audio = base64.b64decode((d.get("audio") or "").split(",")[-1])
        if len(audio) < 8000:
            return self._json({"ok": False, "error": {
                "message": "That recording is too short - read the whole phrase."}})
        folder = os.path.join(VOICES_DIR, name)
        os.makedirs(folder, exist_ok=True)
        raw = os.path.join(folder, "_raw")
        with open(raw, "wb") as f:
            f.write(audio)
        # Whatever the browser handed us (webm/opus, ogg, mp4) becomes a plain
        # mono 24k wav, which is what the cloning model wants.
        wav = os.path.join(folder, "reference.wav")
        r = subprocess.run(["ffmpeg", "-y", "-i", raw, "-ac", "1", "-ar", "24000",
                            "-af", "highpass=f=60,dynaudnorm=f=250",
                            wav, "-loglevel", "error"], capture_output=True)
        try:
            os.remove(raw)
        except OSError:
            pass
        if r.returncode != 0 or not os.path.exists(wav):
            err = (r.stderr or b"").decode("utf-8", "replace")[-400:]
            return self._json({"ok": False, "error": {
                "message": "Could not convert the recording. Is ffmpeg installed?\n" + err}})
        secs = wav_seconds(wav)
        json.dump({"name": name, "seconds": round(secs, 2), "engine": "chatterbox"},
                  open(os.path.join(folder, "voice.json"), "w"))
        return self._json({"ok": True, "voice": {"name": name, "seconds": round(secs, 2)},
                           "voices": list_voices()})

    def api_voice_delete(self):
        name = safe_name(self._body().get("name", ""))
        folder = os.path.join(VOICES_DIR, name)
        if name and os.path.isdir(folder):
            import shutil as _sh
            _sh.rmtree(folder, ignore_errors=True)
        return self._json({"ok": True, "voices": list_voices()})

    def api_voice_try(self):
        """Kick off a preview. Generation can take minutes on the first run -
        far longer than a browser will hold a request open - so it runs in the
        background and the page polls for the result."""
        d = self._body()
        name = safe_name(d.get("name", ""))
        text = (d.get("text") or "This is what my own cloned voice sounds like.").strip()
        ref = os.path.join(VOICES_DIR, name, "reference.wav")
        if not os.path.exists(ref):
            return self._json({"ok": False, "error": {"message": "No such voice."}})
        with _lock:
            if _try["running"]:
                return self._json({"ok": False, "error": {
                    "message": "Already speaking - wait for that one to finish."}})
        threading.Thread(target=try_worker, args=(name, text, ref), daemon=True).start()
        return self._json({"ok": True, "started": True})


def slugify(t):
    out = "".join(c if c.isalnum() else "-" for c in (t or "").lower())
    while "--" in out:
        out = out.replace("--", "-")
    return out.strip("-")[:40]


def next_out_dir(text):
    """A fresh folder per render, inside out/video, named after the script.

    Everything used to land in out/video itself, so each render destroyed the
    one before it. Now out/video is the shelf and each video gets its own box.
    """
    base = os.path.join(ROOT, "out", "video")
    os.makedirs(base, exist_ok=True)
    name = ""
    try:
        _, meta = screenplay.parse(text)
        name = slugify(meta.get("title") or "")
    except Exception:
        pass
    name = name or "video"
    folder = os.path.join(base, name)
    n = 2
    while os.path.exists(folder):
        folder = os.path.join(base, f"{name}-{n}")
        n += 1
    return os.path.relpath(folder, ROOT)


def safe_name(n):
    return "".join(c for c in (n or "").strip().lower()
                   if c.isalnum() or c in "-_")[:32]


def wav_seconds(path):
    import wave
    try:
        with wave.open(path, "rb") as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return 0.0


def list_voices():
    out = []
    if os.path.isdir(VOICES_DIR):
        for n in sorted(os.listdir(VOICES_DIR)):
            f = os.path.join(VOICES_DIR, n, "reference.wav")
            if os.path.exists(f):
                out.append({"name": n, "seconds": round(wav_seconds(f), 2)})
    return out


def clone_engine_status():
    """Is the voice-cloning engine installed? Drives the UI's setup hint."""
    sys.path.insert(0, os.path.join(ROOT, "vm"))
    try:
        import tts as _tts
        return _tts.clone_status()
    except Exception as e:
        return {"ready": False, "message": str(e)}


def write_vocabulary():
    """Refresh VOCABULARY.md from the parser's own lists on every start, so the
    reference can never drift away from what the app actually accepts."""
    try:
        with open(os.path.join(ROOT, "VOCABULARY.md"), "w", encoding="utf-8") as f:
            f.write(screenplay.to_markdown() + "\n")
    except Exception as e:
        print("  (could not write VOCABULARY.md:", e, ")")


def main():
    # The bundled ffmpeg, the same way make_video finds it. Recording a voice
    # runs ffmpeg from the editor, and on a machine where run.bat downloaded
    # ffmpeg into tools/ the editor could not see it while rendering could.
    for sub in (os.path.join("tools", "ffmpeg", "bin"), os.path.join("tools", "ffmpeg")):
        p = os.path.join(ROOT, sub)
        if os.path.isdir(p):
            os.environ["PATH"] = p + os.pathsep + os.environ.get("PATH", "")
    write_vocabulary()
    # the default backlog is 5; a page load opens more sockets than that at
    # once and the extras come back to the browser as a reset connection
    ThreadingHTTPServer.request_queue_size = 64
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print("=" * 58)
    print("  VIDEO MAKER - visual editor")
    print("  open:", url)
    print("  (leave this window open; close it to stop the editor)")
    print("=" * 58)
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nbye")


if __name__ == "__main__":
    main()

