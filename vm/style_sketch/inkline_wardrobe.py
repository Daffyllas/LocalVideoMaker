# -*- coding: utf-8 -*-
"""What the Inkline cast wears: the 66 costumes, the body types, the builds.

The sketch engine's GARB table (horizontal.py) already says what every
outfit IS - a shape word (tunic, robe, jacket, suit, coat, plate...), a head
piece (hood, crown, helm, cap...) and three colours (cloth, legs, trim). It
is reused here as data; only the drawing is new, in ink on paper. A few
shapes cover many outfits on purpose: at ninety pixels tall a suit is a suit
and colour is the only channel left, so the palette does the rest.

Everything is drawn in the rig's own body space: shoulder and hip points,
`T` to map to the page, `scale` for size, `bw` for how wide the build is.
"""
import math

from inkline import ink, blob, circle_pts, taper, INK, INK_SOFT, PAPER_LIGHT

# ------------------------------------------------------------------ colours
HAIRCOLS = ["#5a3b22", "#25222a", "#d9b25a", "#9a9a9a", "#c25a2a"]   # brown black blond grey ginger
SKINS = ["#f6e6d2", "#e9cfae", "#d9b48c", "#b98a5e", "#6e4a32"]      # pale olive tan bronze dark
BUILD_W = {"skinny": 0.84, "slim": 0.92, "normal": 1.0, "fit": 1.08, "buff": 1.3, "huge": 1.5}
SHIRT_ACCENT = {0: "#c85a7a", 1: "#8fbf7a", 2: "#c9a227", 3: "#5b8db8", 4: "#8a5fb0",
                5: "#3f8f93", 6: "#7d8794", 7: "#6b4fa8", 8: "#3f7a4a", 9: "#b5502f"}


def hexrgb(c):
    if isinstance(c, str):
        return c
    try:
        r, g, b = c[:3]
        return "#%02x%02x%02x" % (int(r), int(g), int(b))
    except Exception:
        return "#888888"


def light(hexc, k=0.25):
    """A lighter version of a colour, for a highlight or a lining."""
    h = hexc.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return "#%02x%02x%02x" % (int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k))


def dark(hexc, k=0.25):
    h = hexc.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return "#%02x%02x%02x" % (int(r * (1 - k)), int(g * (1 - k)), int(b * (1 - k)))


LONG_SLEEVES = {"jacket", "suit", "coat", "jumper", "puffer", "tracksuit", "hoodie", "robe", "gown",
                "mail", "plate", "wrap", "sailor", "shawl", "leggings", "rags"}
LONG_SLEEVE_NAMES = {"furs", "shaman"}
BARE_NAMES = {"hides", "loincloth"}
WRAP_LEGS = {"hides", "furs", "loincloth", "gatherer", "shaman"}
TROUSERS = {"jacket", "suit", "coat", "jumper", "puffer", "tracksuit", "hoodie", "openshirt", "overvest",
            "wrap", "sailor", "vest", "singlet", "leggings", "trunks", "tunic", "rags", "apron", "mail", "plate", "shawl"}
LONG_BODY = {"robe", "gown"}        # to the ankles: legs are not seen


def garb_of(entry):
    """The wardrobe row for a CAST look, with hex colours, or None."""
    if not entry:
        return None
    name = entry.get("garb")
    if not name:
        return None
    try:
        from inkline import H
        row = (H().GARB or {}).get(name)
    except Exception:
        row = None
    if not row:
        return None
    g = dict(row)
    g["name"] = name
    g["cloth"] = hexrgb(row.get("cloth") or (120, 120, 120))
    g["trim"] = hexrgb(row.get("trim") or (230, 230, 230))
    g["legs"] = hexrgb(row["legs"]) if row.get("legs") else None
    g["body"] = row.get("body") or "tunic"
    g["head"] = row.get("head")
    return g


# ------------------------------------------------------------------ the body
def torso(out, T, shoulder, hip, scale, seed, bw, g, accent, skin, body_type, sx):
    """The garment over the torso. Returns the colour the sleeves should be."""
    S = scale
    sw, hw = 27 * bw, 23 * bw
    sy, hy = shoulder[1] - 8, hip[1] - 4
    sx0, hx0 = shoulder[0], hip[0]

    def P(pts):
        return [T(*p) for p in pts]

    def quad(top_w, bot_w, y0, y1, color, w=4.5, extra_top=None, amp=1.6, sharp=False):
        pts = [(sx0 - top_w, y0), (sx0 + top_w, y0), (hx0 + bot_w, y1), (hx0 - bot_w, y1)]
        out.append(blob(P(pts), seed + 3, color, amp * S, outline=INK, w=w * S, sharp=sharp))

    shape = g["body"] if g else ("skirt" if body_type == "skirt" else "plain")
    cloth = g["cloth"] if g else accent
    trim = g["trim"] if g else light(accent, 0.5)
    sleeve = cloth
    bare = bool(g and g.get("bare"))
    name = g["name"] if g else ""

    def fur_edge(x0, x1, yy, n, col, up=False):
        """A shaggy edge: little tufts along a line."""
        for k in range(n):
            xx = x0 + (x1 - x0) * (k + 0.5) / n
            d = -1 if up else 1
            out.append(taper(T(xx, yy), T(xx + (3 if k % 2 else -3), yy + d * 13), 5 * S, 1 * S, seed + 200 + k, color=col))

    if name == "hides":
        # a dark hide tunic with a lighter fur over one shoulder, a cord at
        # the waist with its ends hanging, and a ragged hem over a fur layer
        hem = hy + 62
        under = light(cloth, 0.35)
        out.append(blob(P([(sx0 - sw + 2, sy + 6), (sx0 + sw - 2, sy + 6), (hx0 + hw + 10, hem + 6), (hx0 + 12, hem - 2), (hx0 - 6, hem + 10), (hx0 - hw - 10, hem)]),
                        seed + 2, under, 2.0 * S, outline=INK, w=4 * S, sharp=True))
        out.append(blob(P([(sx0 - sw, sy + 2), (sx0 + sw * 0.4, sy - 4), (sx0 + sw, sy + 20), (hx0 + hw + 6, hem - 12),
                           (hx0 + 14, hem - 4), (hx0 - 2, hem - 14), (hx0 - 18, hem - 2), (hx0 - hw - 6, hem - 10)]),
                        seed + 3, cloth, 2.2 * S, outline=INK, w=4.5 * S, sharp=True))
        for k in range(6):
            xx = hx0 - hw + 6 + k * (2 * hw - 12) / 5.0
            out.append(ink(P([(xx, hy + 18 + (k % 3) * 6), (xx + 2, hy + 30 + (k % 3) * 6)]), 2 * S, seed + 40 + k, amp=0.5, color=dark(cloth, 0.35), opacity=0.7))
        # the fur mantle over one shoulder, shaggy along its lower edge
        m = [(sx0 - sw - 10, sy - 2), (sx0 - sw + 4, sy - 12), (sx0 + 4, sy - 6), (sx0 + sw + 6, sy + 10), (sx0 + sw + 22, sy + 44),
             (sx0 + sw + 8, sy + 52), (sx0 + sw - 8, sy + 36), (sx0 + 6, sy + 30), (sx0 - sw + 6, sy + 26), (sx0 - sw - 12, sy + 16)]
        out.append(blob(P(m), seed + 4, under, 2.4 * S, outline=INK, w=4 * S, sharp=True))
        for k in range(6):
            a, b = m[5 + (k % 4)], m[6 + (k % 4)]
            xx, yy = (a[0] + b[0]) / 2 + (k - 3) * 3, (a[1] + b[1]) / 2
            out.append(taper(T(xx, yy), T(xx + (4 if k % 2 else -4), yy + 12), 5 * S, 1 * S, seed + 200 + k, color=under))
        for k in range(5):
            xx, yy = sx0 - sw + 8 + k * 12, sy + 6 + (k % 2) * 6
            out.append(ink(P([(xx, yy), (xx + 5, yy + 8)]), 1.8 * S, seed + 60 + k, amp=0.4, color=dark(under, 0.4), opacity=0.6))
        # the cord belt and its tails
        out.append(ink(P([(hx0 - hw - 6, hy + 1), (hx0 + hw + 6, hy - 1)]), 5 * S, seed + 15, amp=0.6, color=dark(cloth, 0.5)))
        out.append(ink(P([(hx0 - hw - 6, hy + 7), (hx0 + hw + 6, hy + 5)]), 3 * S, seed + 16, amp=0.6, color=dark(cloth, 0.5)))
        out.append(blob(P(circle_pts(hx0 + 2, hy + 3, 5, 8)), seed + 17, dark(cloth, 0.5), 0.3 * S))
        out.append(ink(P([(hx0 - 1, hy + 6), (hx0 - 4, hy + 30)]), 3 * S, seed + 18, amp=0.7, color=dark(cloth, 0.5)))
        out.append(ink(P([(hx0 + 5, hy + 6), (hx0 + 6, hy + 28)]), 3 * S, seed + 19, amp=0.7, color=dark(cloth, 0.5)))
        return skin
    if name == "furs":
        # a heavy fur cloak, shaggy all round, tied at the neck
        hem = hy + 96
        out.append(blob(P([(sx0 - sw - 10, sy - 6), (sx0 + sw + 10, sy - 6), (hx0 + hw + 26, hem), (hx0 - hw - 26, hem)]), seed + 3, cloth, 2.6 * S, outline=INK, w=4.5 * S))
        fur_edge(hx0 - hw - 24, hx0 + hw + 24, hem - 2, 9, dark(cloth, 0.3))
        fur_edge(sx0 - sw - 8, sx0 + sw + 8, sy - 4, 7, trim, up=True)
        out.append(ink(P([(sx0 - 4, sy + 8), (hx0 - 2, hem - 6)]), 3 * S, seed + 15, amp=1.0, color=dark(cloth, 0.35)))
        out.append(ink(P([(sx0 - 10, sy + 2), (sx0 + 10, sy + 10)]), 4 * S, seed + 16, amp=0.6, color=dark(trim, 0.4)))
        return cloth
    if name == "loincloth":
        quad(sw, hw, sy, hy, skin, w=4)
        out.append(blob(P([(hx0 - hw - 6, hy - 14), (hx0 + hw + 6, hy - 14), (hx0 + hw + 2, hy + 40), (hx0 + 4, hy + 30), (hx0 - 6, hy + 44), (hx0 - hw - 2, hy + 34)]),
                        seed + 9, cloth, 1.6 * S, outline=INK, w=4 * S, sharp=True))
        out.append(ink(P([(hx0 - hw - 6, hy - 10), (hx0 + hw + 6, hy - 10)]), 4 * S, seed + 14, amp=0.8, color=dark(cloth, 0.45)))
        return skin
    if name == "gatherer":
        # a hide dress to the knee, fur at the hem, a shell necklace
        hem = hy + 74
        out.append(blob(P([(sx0 - sw, sy), (sx0 + sw, sy), (hx0 + hw + 18, hem), (hx0 - hw - 18, hem)]), seed + 3, cloth, 2.0 * S, outline=INK, w=4.5 * S))
        fur_edge(hx0 - hw - 16, hx0 + hw + 16, hem - 2, 8, dark(cloth, 0.3))
        out.append(ink(P([(hx0 - hw - 2, hy + 4), (hx0 + hw + 2, hy + 2)]), 4 * S, seed + 15, amp=0.9, color=dark(cloth, 0.45)))
        for k in range(5):
            xx = sx0 - 20 + k * 10
            out.append(blob(P(circle_pts(xx, sy + 10 + (6 if k in (1, 2, 3) else 0) + (4 if k == 2 else 0), 4, 8)), seed + 20 + k, trim, 0.3 * S, outline=INK, w=2 * S))
        return skin
    if name == "shaman":
        hem = hy + 104
        out.append(blob(P([(sx0 - sw - 6, sy - 4), (sx0 + sw + 6, sy - 4), (hx0 + hw + 22, hem), (hx0 - hw - 22, hem)]), seed + 3, cloth, 2.4 * S, outline=INK, w=4.5 * S))
        fur_edge(hx0 - hw - 20, hx0 + hw + 20, hem - 2, 9, dark(cloth, 0.3))
        for k in range(7):
            xx = sx0 - 30 + k * 10
            yy = sy + 14 + (10 if 1 <= k <= 5 else 2) + (5 if k == 3 else 0)
            out.append(blob(P([(xx - 3, yy - 8), (xx + 3, yy - 8), (xx + 2, yy + 8), (xx - 2, yy + 8)]), seed + 20 + k, trim, 0.4 * S, outline=INK, w=2 * S))
        out.append(ink(P([(sx0 - 32, sy + 10), (sx0 - 10, sy + 26), (sx0 + 10, sy + 26), (sx0 + 32, sy + 10)]), 2.5 * S, seed + 30, amp=0.5, color=dark(cloth, 0.5)))
        return cloth

    if shape in ("plain", "skirt"):
        quad(sw, hw, sy, hy, accent)
        if body_type == "heavy":
            out.append(blob(P(circle_pts(hx0, hy - 30, 30 * bw, 16, ry=34)), seed + 8, accent, 1.5 * S, outline=INK, w=4 * S))
        if body_type == "skirt":
            out.append(blob(P([(hx0 - hw, hy - 2), (hx0 + hw, hy - 2), (hx0 + hw + 22, hy + 64), (hx0 - hw - 22, hy + 64)]),
                            seed + 9, dark(accent, 0.18), 1.6 * S, outline=INK, w=4 * S))
        return accent
    if shape in ("vest", "singlet"):
        quad(sw * 0.8, hw, sy + 6, hy, cloth)
        out.append(ink(P([(sx0 - sw * 0.55, sy - 2), (sx0 - sw * 0.45, sy + 8)]), 4 * S, seed + 12, amp=0.6, color=trim))
        out.append(ink(P([(sx0 + sw * 0.55, sy - 2), (sx0 + sw * 0.45, sy + 8)]), 4 * S, seed + 13, amp=0.6, color=trim))
        return skin
    if name == "egyptian":
        # bare chest, a white linen kilt, a gold collar
        quad(sw, hw, sy, hy, skin, w=4)
        out.append(blob(P([(hx0 - hw - 6, hy - 18), (hx0 + hw + 6, hy - 18), (hx0 + hw + 14, hy + 46), (hx0 - hw - 14, hy + 46)]),
                        seed + 9, cloth, 1.2 * S, outline=INK, w=4 * S))
        out.append(ink(P([(hx0 - 2, hy - 14), (hx0 + 10, hy + 42)]), 2.5 * S, seed + 12, amp=0.4, color=dark(cloth, 0.2)))
        out.append(ink(P([(hx0 - hw - 6, hy - 14), (hx0 + hw + 6, hy - 14)]), 5 * S, seed + 14, amp=0.5, color=trim))
        out.append(blob(P([(sx0 - sw + 2, sy + 2), (sx0 + sw - 2, sy + 2), (sx0 + sw * 0.6, sy + 22), (sx0, sy + 30), (sx0 - sw * 0.6, sy + 22)]),
                        seed + 15, trim, 1.0 * S, outline=INK, w=3 * S))
        out.append(ink(P([(sx0 - sw * 0.5, sy + 12), (sx0, sy + 19), (sx0 + sw * 0.5, sy + 12)]), 2.5 * S, seed + 16, amp=0.3, color="#3f8f93"))
        return skin
    if name == "toga":
        # a white robe with a coloured band over one shoulder
        hem = hy + 110
        out.append(blob(P([(sx0 - sw - 4, sy - 2), (sx0 + sw + 4, sy - 2), (hx0 + hw + 16, hem), (hx0 - hw - 16, hem)]), seed + 3, cloth, 1.8 * S, outline=INK, w=4.5 * S))
        out.append(ink(P([(sx0 - sw, sy), (hx0 + hw + 8, hy + 10)]), 7 * S, seed + 15, amp=0.6, color=trim))
        for k in range(3):
            out.append(ink(P([(hx0 - 14 + 14 * k, hy + 30), (hx0 - 16 + 14 * k, hem - 10)]), 2 * S, seed + 20 + k, amp=0.6, color=dark(cloth, 0.12)))
        return skin
    if shape == "trunks":
        quad(sw, hw, sy, hy, skin, w=4)
        out.append(blob(P([(hx0 - hw - 4, hy - 16), (hx0 + hw + 4, hy - 16), (hx0 + hw + 8, hy + 30), (hx0 - hw - 8, hy + 30)]),
                        seed + 9, cloth, 1.2 * S, outline=INK, w=4 * S))
        out.append(ink(P([(hx0 - hw - 4, hy - 12), (hx0 + hw + 4, hy - 12)]), 5 * S, seed + 14, amp=0.5, color=trim))
        return skin
    if shape == "leggings":
        quad(sw, hw, sy, hy, cloth)
        return cloth
    if shape in ("tunic", "rags"):
        hem = hy + 58
        pts = [(sx0 - sw, sy), (sx0 + sw, sy), (hx0 + hw + 6, hem), (hx0 - hw - 6, hem)]
        if shape == "rags":
            pts = [(sx0 - sw, sy), (sx0 + sw, sy), (hx0 + hw + 6, hem), (hx0 + hw - 6, hem - 14), (hx0 + 4, hem + 4),
                   (hx0 - 8, hem - 12), (hx0 - hw + 2, hem + 2), (hx0 - hw - 6, hem - 10)]
            out.append(blob(P(pts), seed + 3, cloth, 2.4 * S, outline=INK, w=4 * S, sharp=True))
            out.append(ink(P([(sx0 - 8, sy + 30), (sx0 + 6, sy + 52)]), 3 * S, seed + 15, amp=0.4, color=dark(cloth, 0.3)))
        else:
            out.append(blob(P(pts), seed + 3, cloth, 1.8 * S, outline=INK, w=4.5 * S))
            out.append(ink(P([(hx0 - hw - 2, hy + 4), (hx0 + hw + 2, hy + 2)]), 6 * S, seed + 15, amp=0.6, color=trim))
            for k in range(4):
                xx = hx0 - hw + 6 + k * (2 * hw - 12) / 3.0
                out.append(ink(P([(xx, hem - 12), (xx + 3, hem)]), 2.5 * S, seed + 16 + k, amp=0.5, color=dark(cloth, 0.35)))
        return cloth if shape == "rags" else skin
    if shape in ("robe", "gown"):
        hem = hy + 118
        w2 = hw + (36 if shape == "gown" else 26)
        out.append(blob(P([(sx0 - sw, sy), (sx0 + sw, sy), (hx0 + w2, hem), (hx0 - w2, hem)]), seed + 3, cloth, 2.0 * S, outline=INK, w=4.5 * S))
        out.append(ink(P([(sx0 - 6, sy + 10), (hx0 - 4, hem - 2)]), 3 * S, seed + 15, amp=0.6, color=dark(cloth, 0.3)))
        out.append(ink(P([(hx0 - hw - 2, hy - 2), (hx0 + hw + 2, hy - 4)]), 6 * S, seed + 17, amp=0.6, color=trim))
        if shape == "gown":
            out.append(ink(P([(sx0 - sw + 4, sy + 2), (sx0 + sw - 4, sy + 2)]), 5 * S, seed + 18, amp=0.5, color=trim))
        return cloth
    if shape == "plate":
        quad(sw + 2, hw, sy, hy, cloth, w=4.5, sharp=True)
        out.append(ink(P([(sx0, sy + 8), (sx0, hy - 6)]), 3.5 * S, seed + 15, amp=0.4, color=dark(cloth, 0.3)))
        out.append(ink(P([(sx0 - sw + 6, sy + 30), (sx0 + sw - 6, sy + 30)]), 3 * S, seed + 16, amp=0.4, color=trim))
        for side in (-1, 1):
            out.append(blob(P(circle_pts(sx0 + side * (sw + 4), sy + 6, 16, 12, ry=12)), seed + 19 + side, trim, 1.0 * S, outline=INK, w=4 * S))
        return cloth
    if shape == "mail":
        quad(sw, hw, sy, hy + 24, cloth)
        for k in range(5):
            yy = sy + 14 + k * 22
            out.append(ink(P([(sx0 - sw + 6, yy), (sx0 + sw - 6, yy)]), 2.5 * S, seed + 20 + k, amp=1.2, color=dark(cloth, 0.3), opacity=0.7))
        out.append(ink(P([(hx0 - hw - 2, hy + 2), (hx0 + hw + 2, hy)]), 6 * S, seed + 26, amp=0.6, color=dark(trim, 0.5)))
        return cloth
    if shape == "apron":
        quad(sw, hw, sy, hy, cloth)
        out.append(blob(P([(sx0 - 16, sy + 10), (sx0 + 16, sy + 10), (hx0 + hw, hy + 50), (hx0 - hw, hy + 50)]), seed + 9, trim, 1.4 * S, outline=INK, w=4 * S))
        return skin
    if shape == "shawl":
        quad(sw, hw, sy, hy + 70, cloth)
        out.append(blob(P([(sx0 - sw - 8, sy - 4), (sx0 + sw + 8, sy - 4), (sx0, sy + 62)]), seed + 9, trim, 1.6 * S, outline=INK, w=4 * S))
        return cloth
    if shape == "jacket":
        quad(sw + 2, hw + 2, sy, hy + 10, cloth)
        out.append(ink(P([(sx0, sy + 4), (hx0, hy + 8)]), 3 * S, seed + 15, amp=0.5, color=trim))
        out.append(ink(P([(sx0 - 14, sy - 2), (sx0, sy + 16), (sx0 + 14, sy - 2)]), 3.5 * S, seed + 16, amp=0.5, color=trim))
        if g and g["name"] == "fringe":
            for k in range(7):
                xx = sx0 - sw + 4 + k * (2 * sw - 8) / 6.0
                out.append(ink(P([(xx, sy + 34), (xx + 2, sy + 52)]), 2.5 * S, seed + 20 + k, amp=0.4, color=trim))
        if g and g["name"] == "technical":
            out.append(ink(P([(sx0 - sw + 2, sy + 40), (sx0 + sw - 2, sy + 40)]), 3 * S, seed + 27, amp=0.4, color=trim))
        return cloth
    if shape == "suit":
        quad(sw + 2, hw + 2, sy, hy + 12, cloth)
        out.append(blob(P([(sx0 - 16, sy - 2), (sx0 + 16, sy - 2), (sx0, sy + 40)]), seed + 9, trim, 0.8 * S, outline=INK, w=3 * S))
        out.append(ink(P([(sx0 - 18, sy - 2), (sx0 - 4, sy + 36)]), 3.5 * S, seed + 15, amp=0.4, color=dark(cloth, 0.35)))
        out.append(ink(P([(sx0 + 18, sy - 2), (sx0 + 4, sy + 36)]), 3.5 * S, seed + 16, amp=0.4, color=dark(cloth, 0.35)))
        out.append(ink(P([(sx0, sy + 2), (sx0 + 1, sy + 42)]), 5 * S, seed + 17, amp=0.4, color=dark(trim, 0.6) if g["name"] != "creamsuit" else INK_SOFT))
        return cloth
    if shape == "openshirt":
        quad(sw, hw, sy, hy + 6, cloth)
        out.append(blob(P([(sx0 - 14, sy - 2), (sx0 + 14, sy - 2), (sx0, sy + 34)]), seed + 9, skin, 0.8 * S, outline=INK, w=3 * S))
        out.append(ink(P([(sx0 - 22, sy + 2), (sx0 - 10, sy + 14)]), 3 * S, seed + 15, amp=0.4, color=trim))
        out.append(ink(P([(sx0 + 22, sy + 2), (sx0 + 10, sy + 14)]), 3 * S, seed + 16, amp=0.4, color=trim))
        return cloth
    if shape == "coat":
        out.append(blob(P([(sx0 - sw - 2, sy), (sx0 + sw + 2, sy), (hx0 + hw + 16, hy + 84), (hx0 - hw - 16, hy + 84)]), seed + 3, cloth, 1.8 * S, outline=INK, w=4.5 * S))
        out.append(ink(P([(sx0 + 2, sy + 6), (hx0 + 2, hy + 80)]), 3 * S, seed + 15, amp=0.5, color=dark(cloth, 0.3)))
        out.append(ink(P([(sx0 - 16, sy - 2), (sx0, sy + 20), (sx0 + 16, sy - 2)]), 3.5 * S, seed + 16, amp=0.5, color=trim))
        for k in range(3):
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (T(sx0 - 6, sy + 36 + k * 22) + (3.2 * S, dark(trim, 0.4))))
        return cloth
    if shape == "jumper":
        quad(sw + 2, hw + 2, sy, hy + 8, cloth)
        out.append(ink(P([(hx0 - hw, hy + 2), (hx0 + hw, hy + 2)]), 4 * S, seed + 15, amp=0.8, color=dark(cloth, 0.25)))
        if g and g["name"] == "rugby":
            out.append(ink(P([(sx0 - sw, sy + 40), (sx0 + sw - 2, sy + 40)]), 12 * S, seed + 16, amp=0.6, color=trim))
        elif g and g["name"] == "cricketknit":
            out.append(ink(P([(sx0 - 16, sy - 2), (sx0, sy + 18), (sx0 + 16, sy - 2)]), 4 * S, seed + 16, amp=0.5, color=trim))
        else:
            out.append(blob(P(circle_pts(sx0, sy + 44, 16, 12, ry=14)), seed + 16, trim, 0.8 * S))
        return cloth
    if shape == "puffer":
        quad(sw + 8, hw + 8, sy - 2, hy + 12, cloth, w=4.5)
        for k in range(4):
            yy = sy + 16 + k * 24
            out.append(ink(P([(sx0 - sw - 4, yy), (sx0 + sw + 4, yy)]), 3 * S, seed + 20 + k, amp=1.0, color=dark(cloth, 0.3), opacity=0.8))
        out.append(ink(P([(sx0, sy + 2), (hx0, hy + 10)]), 3 * S, seed + 25, amp=0.5, color=trim))
        return cloth
    if shape == "overvest":
        quad(sw, hw, sy, hy, trim)
        out.append(blob(P([(sx0 - sw + 4, sy + 2), (sx0 - 10, sy + 2), (sx0 - 6, hy + 4), (hx0 - hw + 2, hy + 4)]), seed + 9, cloth, 1.2 * S, outline=INK, w=4 * S))
        out.append(blob(P([(sx0 + sw - 4, sy + 2), (sx0 + 10, sy + 2), (sx0 + 6, hy + 4), (hx0 + hw - 2, hy + 4)]), seed + 10, cloth, 1.2 * S, outline=INK, w=4 * S))
        return trim
    if shape == "wrap":
        quad(sw + 2, hw + 4, sy, hy + 14, cloth)
        out.append(ink(P([(sx0 - sw + 6, sy + 4), (hx0 + 12, hy + 10)]), 3.5 * S, seed + 15, amp=0.6, color=trim))
        out.append(ink(P([(hx0 - hw - 2, hy - 2), (hx0 + hw + 2, hy - 2)]), 6 * S, seed + 16, amp=0.6, color=trim))
        return cloth
    if shape == "sailor":
        quad(sw, hw, sy, hy + 6, cloth)
        out.append(blob(P([(sx0 - sw + 2, sy - 4), (sx0 + sw - 2, sy - 4), (sx0 + 16, sy + 34), (sx0 - 16, sy + 34)]), seed + 9, trim, 1.0 * S, outline=INK, w=3.5 * S, sharp=True))
        out.append(blob(P([(sx0 - 12, sy - 2), (sx0 + 12, sy - 2), (sx0, sy + 22)]), seed + 10, cloth, 0.6 * S))
        return cloth
    if shape in ("hoodie", "tracksuit"):
        quad(sw + 2, hw + 2, sy, hy + 10, cloth)
        if shape == "hoodie":
            out.append(ink(P([(sx0 - 14, sy - 6), (sx0 - 22, sy - 26), (sx0, sy - 34), (sx0 + 22, sy - 26), (sx0 + 14, sy - 6)]), 4 * S, seed + 15, amp=0.8, color=cloth, fill=cloth))
            out.append(ink(P([(sx0 - 6, sy + 4), (sx0 - 6, sy + 30)]), 2.5 * S, seed + 16, amp=0.5, color=trim))
            out.append(ink(P([(sx0 + 6, sy + 4), (sx0 + 6, sy + 30)]), 2.5 * S, seed + 17, amp=0.5, color=trim))
            out.append(ink(P([(hx0 - hw + 4, hy - 20), (hx0 + hw - 4, hy - 20), (hx0 + hw - 6, hy + 4), (hx0 - hw + 6, hy + 4)]), 3 * S, seed + 18, amp=0.6, color=dark(cloth, 0.3), closed=True))
        else:
            out.append(ink(P([(sx0, sy + 2), (hx0, hy + 8)]), 3 * S, seed + 15, amp=0.5, color=trim))
            out.append(ink(P([(sx0 - sw + 2, sy + 2), (hx0 - hw + 2, hy + 8)]), 4 * S, seed + 16, amp=0.5, color=trim))
            out.append(ink(P([(sx0 + sw - 2, sy + 2), (hx0 + hw - 2, hy + 8)]), 4 * S, seed + 17, amp=0.5, color=trim))
        return cloth
    quad(sw, hw, sy, hy, cloth)
    return cloth


def headpiece(out, hx, hy, R, scale, seed, g, sx, haircol):
    """Hood, crown, helmet, cap... drawn after the hair."""
    S = scale
    if g and g.get("name") == "shaman":
        for side in (-1, 1):
            bx, by = hx + side * 28 * S, hy - (R - 6) * S
            for (p0, p1, w0) in (((bx, by), (bx + side * 34 * S, by - 60 * S), 10),
                                 ((bx + side * 14 * S, by - 26 * S), (bx + side * 44 * S, by - 36 * S), 7),
                                 ((bx + side * 24 * S, by - 44 * S), (bx + side * 24 * S, by - 78 * S), 7)):
                out.append(taper(p0, p1, (w0 + 3) * S, 3 * S, seed + 150 + side, color=INK))
                out.append(taper(p0, p1, w0 * S, 1.5 * S, seed + 150 + side, color="#e6dcc4"))
        return
    if not g or not g.get("head"):
        return
    kind, cloth, trim = g["head"], g["cloth"], g["trim"]
    if kind in ("hood", "wimple", "coif", "kerchief"):
        # drawn behind the head by headpiece_back; only the rim goes in front
        rim = cloth if kind == "hood" else trim
        arc = circle_pts(hx + sx * 2 * S, hy, (R + 5) * S, 26)
        out.append(ink(arc[14:] + arc[:1], 5 * S, seed + 105, amp=0.8, color=rim))
    elif kind == "crown":
        y0 = hy - (R + 4) * S
        pts = [(hx - 30 * S, y0), (hx - 30 * S, y0 - 26 * S), (hx - 15 * S, y0 - 12 * S), (hx, y0 - 30 * S), (hx + 15 * S, y0 - 12 * S), (hx + 30 * S, y0 - 26 * S), (hx + 30 * S, y0)]
        out.append(blob(pts, seed + 100, "#e0b64a", 1.0 * S, outline=INK, w=3.5 * S, sharp=True))
    elif kind == "helm":
        out.append(blob(circle_pts(hx, hy - 6 * S, (R + 6) * S, 20)[9:] + [(hx + (R + 8) * S, hy + 6 * S), (hx - (R + 8) * S, hy + 6 * S)], seed + 100, cloth, 1.2 * S, outline=INK, w=4 * S))
        out.append(ink([(hx + sx * 2 * S, hy - 6 * S), (hx + sx * 2 * S, hy + 24 * S)], 5 * S, seed + 101, amp=0.4, color=cloth))
    elif kind == "wimple":
        out.append(blob(circle_pts(hx, hy - 2 * S, (R + 14) * S, 22)[9:] + [(hx + (R + 16) * S, hy + 50 * S), (hx - (R + 16) * S, hy + 50 * S)], seed + 100, trim, 1.4 * S, outline=INK, w=4 * S))
        out.append(blob(circle_pts(hx, hy - 12 * S, (R + 18) * S, 22)[9:] + [(hx + (R + 20) * S, hy - 4 * S), (hx - (R + 20) * S, hy - 4 * S)], seed + 101, cloth, 1.4 * S, outline=INK, w=4 * S))
    elif kind == "mitre":
        y0 = hy - (R - 2) * S
        out.append(blob([(hx - 34 * S, y0), (hx + 34 * S, y0), (hx, y0 - 70 * S)], seed + 100, trim if g["name"] == "bishop" else cloth, 1.2 * S, outline=INK, w=4 * S))
        out.append(ink([(hx, y0 - 60 * S), (hx, y0 - 4 * S)], 3 * S, seed + 101, amp=0.4, color="#e0b64a"))
    elif kind == "jester":
        y0 = hy - (R - 4) * S
        for k, (dx, dy) in enumerate(((-40, -40), (0, -60), (40, -40))):
            out.append(blob([(hx - 24 * S + k * 24 * S, y0), (hx + dx * S, y0 + dy * S), (hx + k * 24 * S, y0)], seed + 100 + k, cloth if k % 2 else trim, 1.0 * S, outline=INK, w=3.5 * S))
            out.append(blob(circle_pts(hx + dx * S, y0 + dy * S, 7 * S, 8), seed + 110 + k, "#e0b64a", 0.6 * S))
    elif kind == "coif":
        out.append(blob(circle_pts(hx, hy - 2 * S, (R + 8) * S, 22)[9:] + [(hx + (R + 10) * S, hy + 30 * S), (hx - (R + 10) * S, hy + 30 * S)], seed + 100, trim, 1.4 * S, outline=INK, w=4 * S))
    elif kind == "beak":
        out.append(blob(circle_pts(hx, hy - 6 * S, (R + 6) * S, 20), seed + 100, cloth, 1.4 * S, outline=INK, w=4 * S))
        out.append(blob([(hx + sx * 20 * S, hy - 6 * S), (hx + sx * 90 * S, hy + 24 * S), (hx + sx * 22 * S, hy + 22 * S)], seed + 101, trim, 1.2 * S, outline=INK, w=4 * S))
        for side in (-1, 1):
            out.append(blob(circle_pts(hx + side * 17 * S, hy - 4 * S, 11 * S, 12), seed + 102 + side, "#cfd8dc", 0.6 * S, outline=INK, w=3 * S))
    elif kind == "wig":
        # the Egyptian wig: a heavy black bob, square at the jaw, a straight fringe
        out.append(blob([(hx - (R + 12) * S, hy + 34 * S), (hx - (R + 14) * S, hy - 20 * S), (hx - (R - 4) * S, hy - (R + 8) * S),
                         (hx + (R - 4) * S, hy - (R + 8) * S), (hx + (R + 14) * S, hy - 20 * S), (hx + (R + 12) * S, hy + 34 * S),
                         (hx + (R - 6) * S, hy + 34 * S), (hx + (R - 6) * S, hy - 14 * S), (hx - (R - 6) * S, hy - 14 * S),
                         (hx - (R - 6) * S, hy + 34 * S)], seed + 100, "#1d1b22", 1.0 * S, outline=INK, w=3 * S))
        out.append(ink([(hx - (R - 4) * S, hy - 22 * S), (hx + (R - 4) * S, hy - 22 * S)], 3 * S, seed + 101, amp=0.3, color="#3a3640"))
    elif kind == "cap":
        y0 = hy - (R - 6) * S
        out.append(blob(circle_pts(hx, y0 + 4 * S, (R - 2) * S, 20)[10:] + [(hx + (R) * S, y0 + 8 * S), (hx - R * S, y0 + 8 * S)], seed + 100, trim, 1.2 * S, outline=INK, w=4 * S))
        out.append(blob([(hx + sx * 10 * S, y0 + 6 * S), (hx + sx * 78 * S, y0 + 6 * S), (hx + sx * 78 * S, y0 + 16 * S), (hx + sx * 10 * S, y0 + 16 * S)], seed + 101, trim, 0.8 * S, outline=INK, w=3.5 * S, sharp=True))
    elif kind == "kerchief":
        out.append(blob(circle_pts(hx, hy - 4 * S, (R + 8) * S, 22)[9:] + [(hx + (R + 10) * S, hy + 16 * S), (hx + sx * 50 * S, hy + 60 * S), (hx - (R + 10) * S, hy + 16 * S)], seed + 100, trim, 1.4 * S, outline=INK, w=4 * S))
    elif kind == "pointy":
        y0 = hy - (R - 2) * S
        out.append(blob([(hx - 70 * S, y0 + 4 * S), (hx + 70 * S, y0 + 4 * S), (hx + 70 * S, y0 - 4 * S), (hx - 70 * S, y0 - 4 * S)], seed + 100, cloth, 1.0 * S, outline=INK, w=3.5 * S, sharp=True))
        out.append(blob([(hx - 36 * S, y0), (hx + 36 * S, y0), (hx + sx * 14 * S, y0 - 96 * S)], seed + 101, cloth, 1.4 * S, outline=INK, w=4 * S))
    elif kind == "exemask":
        out.append(blob(circle_pts(hx, hy - 2 * S, (R + 6) * S, 22), seed + 100, cloth, 1.4 * S, outline=INK, w=4 * S))
        for side in (-1, 1):
            out.append(blob(circle_pts(hx + side * 17 * S, hy - 4 * S, 8 * S, 10, ry=5 * S), seed + 102 + side, PAPER_LIGHT, 0.5 * S))


def headpiece_back(out, hx, hy, R, scale, seed, g, sx):
    """The part of a hood, wimple or scarf that sits behind the head."""
    if not g or g.get("head") not in ("hood", "wimple", "coif", "kerchief"):
        return
    S = scale
    kind, cloth, trim = g["head"], g["cloth"], g["trim"]
    col = cloth if kind == "hood" else trim
    if kind == "hood":
        pts = circle_pts(hx, hy - 6 * S, (R + 16) * S, 24)
        out.append(blob(pts[13:] + pts[:1] + [(hx + 52 * S, hy + 62 * S), (hx - 52 * S, hy + 62 * S)], seed + 100, col, 1.8 * S, outline=INK, w=4 * S))
    elif kind == "wimple":
        pts = circle_pts(hx, hy - 4 * S, (R + 18) * S, 24)
        out.append(blob(pts[13:] + pts[:1] + [(hx + 60 * S, hy + 70 * S), (hx - 60 * S, hy + 70 * S)], seed + 100, col, 1.6 * S, outline=INK, w=4 * S))
        out.append(blob(circle_pts(hx, hy - 14 * S, (R + 20) * S, 24)[13:] + [(hx + (R + 20) * S, hy - 6 * S), (hx - (R + 20) * S, hy - 6 * S)], seed + 101, cloth, 1.4 * S, outline=INK, w=4 * S))
    elif kind == "coif":
        pts = circle_pts(hx, hy - 4 * S, (R + 10) * S, 24)
        out.append(blob(pts[13:] + pts[:1] + [(hx + 40 * S, hy + 40 * S), (hx - 40 * S, hy + 40 * S)], seed + 100, col, 1.4 * S, outline=INK, w=4 * S))
    elif kind == "kerchief":
        pts = circle_pts(hx, hy - 6 * S, (R + 12) * S, 24)
        out.append(blob(pts[13:] + pts[:1] + [(hx + 46 * S, hy + 30 * S), (hx + sx * 30 * S, hy + 78 * S), (hx - 46 * S, hy + 30 * S)], seed + 100, col, 1.6 * S, outline=INK, w=4 * S))


def leg_wrap(out, knee, foot, scale, seed, col="#8a6a48"):
    """Hide bindings crossed around the shin, just above the foot."""
    kx, ky = knee
    fx, fy = foot
    for k, f in enumerate((0.22, 0.32)):
        px, py = fx + (kx - fx) * f, fy + (ky - fy) * f
        out.append(ink([(px - 11 * scale, py + 5 * scale), (px + 11 * scale, py - 5 * scale)], 3.5 * scale, seed + k, amp=0.3, color=col, sharp=True))
        out.append(ink([(px - 11 * scale, py - 5 * scale), (px + 11 * scale, py + 5 * scale)], 3.5 * scale, seed + 5 + k, amp=0.3, color=col, sharp=True))
    out.append(blob(circle_pts(fx + (kx - fx) * 0.12, fy + (ky - fy) * 0.12, 12 * scale, 10, ry=7 * scale), seed + 9, col, 0.8 * scale, outline=INK, w=3 * scale))


def build_marks(out, T, shoulder, scale, seed, bw, cloth):
    """Shoulders for the big builds: a deltoid each side."""
    if bw < 1.2:
        return
    for side in (-1, 1):
        cx, cy = T(shoulder[0] + side * 30 * bw, shoulder[1] + 2)
        out.append(blob(circle_pts(cx, cy, 15 * scale * bw, 12, ry=13 * scale * bw), seed + 130 + side, cloth, 1.0 * scale, outline=INK, w=4 * scale))


def moustache(out, hx, hy, scale, seed, color):
    my = hy + 18 * scale
    out.append(taper((hx, my), (hx - 18 * scale, my + 2 * scale), 6 * scale, 1.5 * scale, seed + 140, color=color))
    out.append(taper((hx, my), (hx + 18 * scale, my + 2 * scale), 6 * scale, 1.5 * scale, seed + 141, color=color))
