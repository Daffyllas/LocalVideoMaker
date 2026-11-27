"""Contact sheet of rooms in the inkline style: python tools/room_sheet.py out.png name1 name2 ..."""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "vm")); sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))
import importlib
from PIL import Image
H = importlib.import_module("horizontal")
H.set_theme("inkline")
out, names = sys.argv[1], sys.argv[2:]
tiles = []
for nm in names:
    for (w, h, night) in ((640, 360, False), (640, 360, True), (203, 360, False)):
        H.set_format(w, h, 2)
        b = {"id": 1, "bg": nm, "night": night, "chars": [["sam", 760, "stand", "neutral"]], "speaker": "narr", "line": nm, "captions": "off"}
        H.use([b], {}, "off", {}, None, None, None, None, None)
        fr = H.render_beat(b, 1.0, 3, None, _at=0.5)
        tiles.append(Image.fromarray(fr[0]))
cols = 3
rowh = 370
sheet = Image.new("RGB", (640 + 640 + 203 + 40, rowh * len(names)), (30, 30, 30))
for i, nm in enumerate(names):
    x = 0
    for j in range(3):
        im = tiles[i * 3 + j]
        sheet.paste(im, (x, i * rowh)); x += im.size[0] + 20
sheet.save(out)
print("wrote", out)
