# -*- coding: utf-8 -*-
"""Finding Synfig, running it, and not running it twice for the same thing.

Everything in here is about the boundary with a program we do not control.
It is a separate process on a separate binary with its own ideas about time
and its own way of failing, so the rules are: name the binary before using
it, pass arguments as a list and never as a shell string, give it a folder
of its own to write into, bound how long it may take, count what came back,
and say plainly what is missing when something is.

The cache is the reason this is worth doing at all. A Synfig render is
seconds of wall time per beat, and a ten-minute video re-rendered because
one line of narration changed would be minutes of waiting for frames that
did not change. So a render is keyed on everything that could alter a pixel
and nothing that could not.
"""
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Where to look, in order. The bundled copy comes before anything installed
# system-wide on purpose: the app should render the same way on this machine
# tomorrow as it does today, and a system Synfig can be upgraded out from
# under us without anybody touching this project.
CANDIDATES = (
    os.path.join(ROOT, "tools", "synfig", "bin", "synfig.exe"),
    os.path.join(ROOT, "tools", "synfig", "bin", "synfig"),
    r"C:\Program Files\Synfig\bin\synfig.exe",
    r"C:\Program Files (x86)\Synfig\bin\synfig.exe",
    "/usr/bin/synfig",
    "/usr/local/bin/synfig",
)

TIMEOUT = 600.0          # seconds for one beat. Generous; it is a ceiling.
_FOUND = []


class SynfigMissing(RuntimeError):
    """Synfig is not where we can see it. Carries the full search."""


class SynfigFailed(RuntimeError):
    """Synfig ran and did not produce what it promised."""


def find(explicit=None):
    """The Synfig binary, or a refusal that says exactly where we looked.

    Never guesses and never silently falls back to some other renderer. A
    video that came out because the app quietly drew it a different way is
    worse than a video that did not come out, because nobody notices until
    it is published.
    """
    if _FOUND and not explicit:
        return _FOUND[0]
    # An explicit path is an instruction, not a hint. If somebody names a
    # binary and it is not there, the answer is to say so - falling through
    # to whatever else happens to be installed is how you end up rendering
    # with a version nobody chose and cannot reproduce.
    if explicit and not os.path.isfile(explicit):
        raise SynfigMissing(
            "Synfig was asked for at %r and there is no file there.\n"
            "  Nothing else was tried, because you named this one."
            % explicit)
    tried = []
    for c in ([explicit] if explicit else []) + \
             [os.environ.get("SYNFIG_EXE")] + list(CANDIDATES):
        if not c:
            continue
        tried.append(c)
        # A .exe is a Windows binary. Whether THIS machine can run it is
        # settled by running it, not by an execute bit that a Windows file
        # on a mounted drive was never going to have - testing os.X_OK on
        # one is how the bundled copy came back "not found" while sitting
        # right there.
        _ok = os.path.isfile(c) and (c.lower().endswith(".exe")
                                     or os.name == "nt"
                                     or os.access(c, os.X_OK))
        if _ok:
            if not explicit:
                _FOUND.append(c)
            return c
    onpath = shutil.which("synfig")
    if onpath:
        if not explicit:
            _FOUND.append(onpath)
        return onpath
    tried.append("synfig, anywhere on PATH")
    raise SynfigMissing(
        "Synfig was not found, so animated scenes cannot be rendered.\n"
        "  Looked in:\n    " + "\n    ".join(tried) + "\n"
        "  Either put a copy in tools/synfig/ (bin/synfig.exe inside it),\n"
        "  or set SYNFIG_EXE to the full path of the binary.")


def version(exe=None):
    """What we are actually talking to. Part of the cache key, because a
    different Synfig can legitimately draw the same document differently."""
    exe = exe or find()
    try:
        r = subprocess.run([exe, "--version"], capture_output=True,
                           timeout=60)
        out = ((r.stdout or b"") + (r.stderr or b"")).decode("utf-8", "replace")
        m = re.search(r"(\d+\.\d+\.\d+)", out)
        return m.group(1) if m else out.strip()[:32] or "unknown"
    except Exception as e:
        raise SynfigMissing("Synfig is at %s but would not run: %s" % (exe, e))


def check():
    """A one-line answer for the app to show. Never raises."""
    try:
        exe = find()
        return {"ok": True, "exe": exe, "version": version(exe)}
    except SynfigMissing as e:
        return {"ok": False, "exe": None, "version": None, "message": str(e)}


# ------------------------------------------------------------------ cache
def key(sif_text, w, h, fps, frames, extra=None, exe=None):
    """Everything that could change a pixel, and nothing that could not.

    The document itself rather than the path, because two beats can share a
    template and differ only in parameters - and the whole point is that
    those are different renders. The renderer's version is in here for the
    same reason a compiler version belongs in a build cache.
    """
    h_ = hashlib.sha256()
    h_.update(sif_text.encode("utf-8"))
    h_.update(("|%d|%d|%.4f|%d|" % (int(w), int(h), float(fps), int(frames)))
              .encode("ascii"))
    try:
        h_.update(version(exe).encode("ascii", "replace"))
    except SynfigMissing:
        h_.update(b"no-synfig")
    if extra:
        h_.update(json.dumps(extra, sort_keys=True, default=str)
                  .encode("utf-8"))
    return h_.hexdigest()[:24]


def cache_dir():
    d = os.environ.get("VM_SYNFIG_CACHE") or os.path.join(ROOT, ".cache",
                                                          "synfig")
    os.makedirs(d, exist_ok=True)
    return d


# ----------------------------------------------------------------- render
def render(sif_text, w, h, fps, frames, extra=None, exe=None, cache=True,
           on_progress=None, cancel=None):
    """A document in, a list of PNG paths out, in frame order.

    The frames are written into a directory of this render's own, named
    after the cache key, so two renders can never tread on each other's
    output and a half-finished one can never be mistaken for a good one -
    the directory is only given its final name once the count has been
    checked.
    """
    exe = exe or find()
    k = key(sif_text, w, h, fps, frames, extra, exe)
    out = os.path.join(cache_dir(), k)
    done = os.path.join(out, "_complete")
    if cache and os.path.isfile(done):
        got = sorted(f for f in os.listdir(out) if f.endswith(".png"))
        if len(got) == frames:
            if on_progress:
                on_progress(frames, frames, "cached")
            return [os.path.join(out, f) for f in got], True
        shutil.rmtree(out, ignore_errors=True)     # a bad cache entry is worse
                                                   # than none
    work = tempfile.mkdtemp(prefix="vmsynfig_", dir=cache_dir())
    try:
        src = os.path.join(work, "scene.sif")
        with io.open(src, "w", encoding="utf-8") as fh:
            fh.write(sif_text)
        cmd = [exe, "-i", src, "-o", os.path.join(work, "f.png"),
               "-t", "png", "-w", str(int(w)), "-h", str(int(h)),
               # Frame units, not seconds. `--end-time 6.1` is accepted,
               # means six point one SECONDS, and quietly renders seven
               # frames of a six-second shot. It took a while to notice.
               "--begin-time", "0f", "--end-time", "%df" % (int(frames) - 1),
               "-q", "-T", str(max(1, min(8, (os.cpu_count() or 2) // 2)))]
        if on_progress:
            on_progress(0, frames, "rendering")
        try:
            p = subprocess.run(cmd, capture_output=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            raise SynfigFailed(
                "Synfig did not finish within %.0f seconds and was stopped."
                % TIMEOUT)
        if cancel is not None and cancel():
            raise SynfigFailed("cancelled")
        pngs = sorted(f for f in os.listdir(work) if f.endswith(".png"))
        if p.returncode != 0 or not pngs:
            err = ((p.stderr or b"") + (p.stdout or b"")).decode(
                "utf-8", "replace")
            err = "\n".join(l for l in err.splitlines()
                            if l.strip() and "info:" not in l
                            and "LADSPA" not in l)[:900]
            raise SynfigFailed("Synfig failed (exit %d).\n%s"
                               % (p.returncode, err or "no message"))
        if len(pngs) != frames:
            raise SynfigFailed(
                "Synfig wrote %d frames and the beat is %d. The document's "
                "end-time and the timeline disagree." % (len(pngs), frames))
        _check_size(os.path.join(work, pngs[0]), w, h)
        with io.open(os.path.join(work, "_complete"), "w") as fh:
            fh.write(k)
        if os.path.isdir(out):
            shutil.rmtree(out, ignore_errors=True)
        os.replace(work, out)
        work = None
        if on_progress:
            on_progress(frames, frames, "rendered")
        return [os.path.join(out, f) for f in pngs], False
    finally:
        if work and os.path.isdir(work):
            shutil.rmtree(work, ignore_errors=True)


def _check_size(png, w, h):
    from PIL import Image
    with Image.open(png) as im:
        if im.size != (int(w), int(h)):
            raise SynfigFailed(
                "Synfig rendered %dx%d and the video is %dx%d."
                % (im.size[0], im.size[1], int(w), int(h)))
