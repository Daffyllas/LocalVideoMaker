"""Contact sheet of every spoken beat of a script, in inkline - the check
you do BEFORE the render: one frame per line, the line under it, and who
is doing what. A beat where the picture does not match the words is a
beat to fix in the script, and it costs seconds here instead of minutes
in the video.

  python tools\\beat_sheet.py scripts\\x.txt out\\x\\beats [cols] [at]

writes out\\x\\beats_1.png, beats_2.png ... (24 beats a page). `at` is
where in the line the frame is taken (0..1, default 0.6)."""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "vm")); sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))
import importlib
from PIL import Image, ImageDraw, ImageFont
S = importlib.import_module("screenplay")
H = importlib.import_module("horizontal")

if len(sys.argv) < 3:
    print(__doc__)
    sys.exit(1)
path, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 4
at = float(sys.argv[4]) if len(sys.argv) > 4 else 0.6
os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
txt = open(path, encoding="utf-8").read()
beats, meta = S.parse(txt)
if meta.get("colour"):
    os.environ["VM_COLOUR"] = meta["colour"]
H.set_theme(meta.get("style") or "inkline")
H.set_format(640, 360, 2)
H.use(beats, meta.get("voices"), meta.get("captions") or "on", meta.get("cast"), meta.get("narrator_body"), None, None, None, None)

try:
    FONT = ImageFont.truetype("DejaVuSans.ttf", 13)
    FONT_B = ImageFont.truetype("DejaVuSans-Bold.ttf", 13)
except Exception:
    FONT = FONT_B = ImageFont.load_default()

TW, TH, CAP = 640, 360, 58      # tile, and the caption strip under it


def wrap(d, text, width, font):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) > width and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


tiles = []
for i, b in enumerate(beats):
    if not b.get("line") and not b.get("title"):
        continue
    dur = max(2.0, len(str(b.get("line") or "").split()) / 2.6)
    fr = H.render_beat(b, dur, i * 7 + 3, None, _at=at)
    im = Image.fromarray(fr[0]).convert("RGB")
    tile = Image.new("RGB", (TW, TH + CAP), (24, 24, 24))
    tile.paste(im, (0, 0))
    d = ImageDraw.Draw(tile)
    d.rectangle((0, 0, 44, 20), fill=(20, 20, 20)); d.text((5, 3), str(i), fill=(255, 255, 255), font=FONT_B)
    acts = b.get("actions") or {}
    who = ", ".join("%s:%s" % (c[0], (acts.get(c[0]) or ["-"])[0]) for c in (b.get("chars") or [])) or "(nobody)"
    extra = []
    if b.get("diagram"):
        extra.append("seq:" + str(b["diagram"]))
    if b.get("world"):
        extra.append("world:" + "+".join(str(w[0]) for w in b["world"] if w and w[0] not in ("off",)))
    if b.get("plate"):
        extra.append("@" + str(b["plate"]))
    line = str(b.get("line") or b.get("title") or "")
    y = TH + 4
    for ln in wrap(d, line, TW - 12, FONT)[:2]:
        d.text((6, y), ln, fill=(235, 235, 235), font=FONT); y += 16
    d.text((6, y), (who + "   " + " ".join(extra))[:110], fill=(255, 200, 90), font=FONT_B)
    tiles.append(tile)

per = 24
for page in range(0, len(tiles), per):
    chunk = tiles[page:page + per]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (TW + 10), rows * (TH + CAP + 10)), (30, 30, 30))
    for j, im in enumerate(chunk):
        sheet.paste(im, ((j % cols) * (TW + 10), (j // cols) * (TH + CAP + 10)))
    fn = "%s_%d.png" % (out, page // per + 1)
    sheet.save(fn); print("wrote", fn)
print("%d beats on %d page(s)." % (len(tiles), (len(tiles) + per - 1) // per))
