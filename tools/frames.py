"""frames.py script out.png "idx,idx,.." "0.1,0.5,0.9"  - beats by beat-sheet index (spoken beats), several moments each."""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "vm")); sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))
import importlib
from PIL import Image, ImageDraw
S = importlib.import_module("screenplay"); H = importlib.import_module("horizontal")
beats, meta = S.parse(open(sys.argv[1], encoding="utf-8").read())
H.set_theme("inkline"); H.set_format(640, 360, 2)
H.use(beats, meta.get("voices"), "off", meta.get("cast"), meta.get("narrator_body"), None, None, None, None)
spoken = [(i, b) for i, b in enumerate(beats) if b.get("line") or b.get("title")]
idx = [int(x) for x in sys.argv[3].split(",")]
ats = [float(x) for x in sys.argv[4].split(",")]
sheet = Image.new("RGB", (len(ats) * 650, len(idx) * 380), (30, 30, 30))
for r, k in enumerate(idx):
    i, b = spoken[k]
    dur = max(2.0, len(str(b.get("line") or "").split()) / 2.6)
    for c, at in enumerate(ats):
        fr = H.render_beat(b, dur, i * 7 + 3, None, _at=at)
        im = Image.fromarray(fr[0]).convert("RGB")
        sheet.paste(im, (c * 650, r * 380))
        ImageDraw.Draw(sheet).text((c * 650 + 6, r * 380 + 362), "%d @%.2f  %s" % (k, at, str(b.get("line"))[:80]), fill=(255, 220, 120))
sheet.save(sys.argv[2]); print("ok")
