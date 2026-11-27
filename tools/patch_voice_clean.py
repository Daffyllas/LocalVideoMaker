"""Cleaner ElevenLabs narration (idempotent):
 - ElevenLabs voice goes out almost untouched: no speed-stretch, no de-esser,
   no EQ, no compressor - only a rumble filter and a safety limiter.
 - Constant, calm voice settings: stability 0.5, similarity 0.75, style 0
   (style above ~0.2 makes the voice warble and change character).
 - Real pauses: ~0.45 s extra after a full stop, ~0.25 s after other lines,
   a short one after a line that runs on ("...", ",").
 - The final mix drives the voice into the limiter less (2.3 -> 1.5), so the
   quiet and loud moments of the reading survive.
Note: the settings change means ElevenLabs re-records once (the cache key includes them)."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else "."
MARK = "# ---- clean voice patch"

def patch(path, pairs):
    s = open(path, encoding="utf-8").read()
    if MARK in s:
        print("already patched:", path); return
    for old, new in pairs:
        if old not in s:
            raise SystemExit("could not find the spot in %s:\n%s" % (path, old[:160]))
        s = s.replace(old, new, 1)
    open(path, "w", encoding="utf-8").write(s + "\n" + MARK + "\n")
    print("patched:", path)

patch(os.path.join(root, "vm", "tts.py"), [
 ('''        run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af",
                    base + "," + post, out, "-loglevel", "error"], what)
        return''',
  '''        # an ElevenLabs take is already a finished recording: only a rumble
        # filter and a safety limiter - no stretch, EQ, de-esser or compressor
        run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af",
                    "highpass=f=60,alimiter=limit=0.89:level=disabled", out, "-loglevel", "error"], what)
        return'''),
 ('''    stab, sim, style = ELEVEN_MOOD["neutral"]
    speed = round(min(1.2, max(0.7, float(pace or 1.0))), 2)''',
  '''    stab, sim, style = 0.5, 0.75, 0.0         # constant and calm: style > 0.2 warbles
    speed = round(min(1.2, max(0.7, float(pace or 1.0))), 2)'''),
 ('''        seg = a[i0:i1].copy()
        if len(seg) > 2 * f:
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)''',
  '''        seg = a[i0:i1].copy()
        if len(seg) > 2 * f:
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
        # air after the line, the way a narrator breathes between thoughts
        _t = str(j.get("text") or "").rstrip()
        if _t.endswith(("...", "\\u2026", ",", ";", ":", "-")):
            _pad = 0.10
        elif _t.endswith((".", "!", "?")):
            _pad = 0.45
        else:
            _pad = 0.25
        seg = np.concatenate([seg, np.zeros(int(_pad * sr), seg.dtype)])'''),
])
patch(os.path.join(root, "vm", "style_sketch", "audio.py"), [
 ("float(os.environ.get('VM_DRIVE', 2.3))", "float(os.environ.get('VM_DRIVE', 1.5))"),
])
