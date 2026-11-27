"""sweep.py script - render each spoken beat at several moments, report crashes."""
import sys, os, traceback
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "vm")); sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))
import importlib
S = importlib.import_module("screenplay"); H = importlib.import_module("horizontal")
beats, meta = S.parse(open(sys.argv[1], encoding="utf-8").read())
H.set_theme("inkline"); H.set_format(320, 180, 1)
H.use(beats, meta.get("voices"), "off", meta.get("cast"), meta.get("narrator_body"), None, None, None, None)
spoken = [(i, b) for i, b in enumerate(beats) if b.get("line") or b.get("title")]
bad = 0
for k, (i, b) in enumerate(spoken):
    dur = max(2.0, len(str(b.get("line") or "").split()) / 2.6)
    for at in (0.03, 0.35, 0.7, 0.97):
        try:
            H.render_beat(b, dur, i * 7 + 3, None, _at=at)
        except Exception as e:
            bad += 1
            tb = traceback.extract_tb(e.__traceback__)[-1]
            print(k, at, (b.get("actions") or {}), type(e).__name__, e, "@", os.path.basename(tb.filename), tb.lineno)
            break
print("beats", len(spoken), "bad", bad)
