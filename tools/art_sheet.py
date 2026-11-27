"""Contact sheet of inkline icons or diagrams.
  python tools/art_sheet.py icons out.png name1 name2 ...
  python tools/art_sheet.py diagrams out.png kind1 kind2 ...   (each at t=0.15, 0.6, 1.0)"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "vm")); sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))
import inkline as I, inkline_art as A
from PIL import Image
what, out, names = sys.argv[1], sys.argv[2], sys.argv[3:]
tiles = []
if what == "icons":
    for nm in names:
        fn = A.ICONS.get(nm)
        I._LAYER[0] = "scene"; I._TEXTS[:] = []
        body = ['<rect width="300" height="300" fill="%s"/>' % I.PAPER]
        body.append(fn(150, 150, 110, 5) if fn else I.text(150, 160, "?" + nm, 30))
        svg = '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="0 0 300 300">%s</svg>' % "\n".join(body)
        im = I.rasterise(svg, 300, 300, (0, 0, 300, 300))
        I._LAYER[0] = "scene"; I._TEXTS[:] = []
        lab = I.rasterise('<svg xmlns="http://www.w3.org/2000/svg" width="300" height="34" viewBox="0 0 300 34"><rect width="300" height="34" fill="#ddd"/>%s</svg>' % I.text(150, 26, nm, 24), 300, 34, (0, 0, 300, 34))
        tile = Image.new("RGB", (300, 334)); tile.paste(im, (0, 0)); tile.paste(lab, (0, 300))
        tiles.append(tile)
    cols = 6
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 310, rows * 344), (30, 30, 30))
    for i, tl in enumerate(tiles):
        sheet.paste(tl, ((i % cols) * 310, (i // cols) * 344))
else:
    for nm in names:
        fn = A.DIAGRAMS.get(nm)
        for k, (w, h, t) in enumerate(((640, 360, 0.15), (640, 360, 0.6), (640, 360, 1.0), (203, 360, 0.6))):
            DW, DH = (1280, 720) if w > h else (720, 1280)
            I._LAYER[0] = "scene"; I._TEXTS[:] = []
            D = A.Canvas(DW, DH, 7, False)
            body = ['<rect width="%d" height="%d" fill="%s"/>' % (DW, DH, I.PAPER), fn(D, t, None, None) if fn else I.text(DW / 2, DH / 2, "?" + nm, 60)]
            svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">%s</svg>' % (w, h, DW, DH, "\n".join(body))
            tiles.append(I.rasterise(svg, w, h, (0, 0, DW, DH)))
    sheet = Image.new("RGB", (640 * 3 + 203 + 60, 370 * len(names)), (30, 30, 30))
    for i in range(len(names)):
        x = 0
        for k in range(4):
            im = tiles[i * 4 + k]; sheet.paste(im, (x, i * 370)); x += im.size[0] + 20
sheet.save(out); print("wrote", out)
