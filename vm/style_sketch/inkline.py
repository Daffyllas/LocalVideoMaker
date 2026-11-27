# -*- coding: utf-8 -*-
"""INKLINE - the ink-and-paper style, drawn as vectors.

A second drawing engine behind the same renderer, the way `pixel` is. It
answers `render_beat` with the same frames the Pillow engine would have
handed back, and borrows everything that is not drawing from horizontal.py:
the beats, the cast, the frame clock, the voice envelope for the mouth, the
captions, the transitions. Nothing upstream or downstream knows.

Every frame is an SVG document built here and rasterised by resvg. The look:
warm paper with a real grain, confident ink that "boils" at 6 fps like a
hand-drawn line, one accent colour per character and one spot colour per
room, and a face rig (eyes, brows, mouth from the voice, gaze) on a body
whose poses are limb angles, so they tween.

Beats this engine does not draw yet (diagrams, charts, visual boards, social
cards) are handed to the sketch engine, so a script never fails - it just
shows its older art for that one shot, and says so once.
"""
import io
import math
import os
import re
import random
import zlib

import numpy as np
from PIL import Image

_H = None                       # horizontal, bound lazily (it imports us)
_WARNED = set()
_PAPER = {}                     # (w, h) -> grain * vignette multiplier
_FONT_FILES = None

PAPER = "#f3eee2"
PAPER_LIGHT = "#faf6ec"
INK = "#25222a"

# COLOUR: vivid at the top of a script. The paper look is deliberately muted;
# on a phone and in a thumbnail it reads as grey. Vivid keeps the ink and the
# paper but gives the outdoors a sky, greener ground, brighter fills, a
# lighter grain and a saturation lift after the paper is applied.
VIVID = os.environ.get("VM_COLOUR", "").lower() == "vivid"
# room fills in the paper palette -> the same thing, alive
VIVID_MAP = {
    "#dfe3c8": "#b9d68f",   # grass
    "#c9d2ac": "#a3c877",   # far hills
    "#c8c9c0": "#b7c6d3",   # mountains
    "#c9cdd6": "#b7c6d3",
    "#e9edf1": "#dde8f0",   # snow mountains
    "#dfe3e8": "#cfe1ee",   # grey winter sky
    "#e9e4d8": "#efe4cf",   # walls
    "#bdb5a4": "#b3aa96",   # rocks
    "#8cb0c6": "#6fb1d6",   # water
    "#8fb5c9": "#6fb1d6",
    "#cfe6f2": "#bfe3f7",
    "#3f4436": "#3a4a34",   # night ground
    "#b9d68f": "#b9d68f",
}
_VIVID_RX = re.compile("|".join(re.escape(k) for k in VIVID_MAP))


def vivid_fills(svg):
    """The room's fills, swapped for the vivid palette (only when COLOUR: vivid)."""
    if not VIVID:
        return svg
    return _VIVID_RX.sub(lambda m: VIVID_MAP[m.group(0)], svg)


def sky_svg(DW, DH, night=False, dusk=False):
    """A sky wash for the outdoors, top of the frame to the horizon."""
    if night:
        return ""
    top, bot = ("#f4b183", "#fbe3c4") if dusk else ("#8fc7ea", "#e3f1fa")
    return ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient></defs>'
            '<rect x="%d" y="%d" width="%d" height="%.1f" fill="url(#sky)"/>' % (top, bot, -DW, -DH, DW * 3, DH * 1.63))
INK_SOFT = "#5a5560"
SHADOW = "#c9c2b2"
RED = "#e0563f"
ACCENTS = ["#3f8f93", "#d9744f", "#6b7fc4", "#c9a227", "#8a5fb0", "#4c9a5a",
           "#c85a7a", "#5b8db8"]
SPOTS = {"day": "#f0c95c", "night": "#3b4557"}
NAME = "inkline"


def H():
    global _H
    if _H is None:
        import horizontal
        _H = horizontal
    return _H


def warn(key, msg):
    if key not in _WARNED:
        _WARNED.add(key)
        print("      inkline: " + msg)


def fonts():
    """The hand-lettering fonts, from assets/fonts, falling back to whatever
    fonts.py found so text is never missing."""
    global _FONT_FILES
    if _FONT_FILES is None:
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        d = os.path.join(root, "assets", "fonts")
        files = []
        if os.path.isdir(d):
            files = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.lower().endswith((".ttf", ".otf"))]
        _FONT_FILES = files
    return _FONT_FILES


HAND = "Patrick Hand, DejaVu Sans, sans-serif"


# ============================================================== geometry
def wob(pts, amp, seed):
    r = random.Random(seed)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def catmull(pts, closed=False, tension=0.5):
    if len(pts) < 2:
        return ""
    P = [pts[-1]] + list(pts) + [pts[0], pts[1]] if closed else [pts[0]] + list(pts) + [pts[-1]]
    d = ["M%.1f,%.1f" % P[1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        d.append("C%.1f,%.1f %.1f,%.1f %.1f,%.1f" % (c1 + c2 + p2))
    if closed:
        d.append("Z")
    return " ".join(d)


def subdiv(pts, closed=False, step=42.0):
    out = []
    n = len(pts) if closed else len(pts) - 1
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % len(pts)]
        k = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for j in range(k):
            t = j / k
            out.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    if not closed:
        out.append(pts[-1])
    return out


def poly(pts, closed=False):
    d = "M%.1f,%.1f " % pts[0] + " ".join("L%.1f,%.1f" % p for p in pts[1:])
    return d + (" Z" if closed else "")


def circle_pts(cx, cy, r, n=20, rx=None, ry=None):
    rx = rx or r
    ry = ry or r
    return [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)]


def ink(pts, w=5, seed=0, closed=False, amp=1.3, color=INK, fill="none", opacity=1.0, dash=None, sharp=False):
    d = poly(wob(subdiv(pts, closed), amp * 0.7, seed), closed) if sharp else catmull(wob(pts, amp, seed), closed)
    extra = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%.1f" stroke-linecap="round" '
            'stroke-linejoin="round" opacity="%.2f"%s/>' % (d, fill, color, w, opacity, extra))


def blob(pts, seed=0, color=INK, amp=1.3, outline=None, w=4, sharp=False, opacity=None):
    d = poly(wob(subdiv(pts, True), amp * 0.7, seed), True) if sharp else catmull(wob(pts, amp, seed), True)
    op = ' opacity="%.2f"' % opacity if opacity is not None else ""
    if outline:
        return '<path d="%s" fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"%s/>' % (d, color, outline, w, op)
    return '<path d="%s" fill="%s"%s/>' % (d, color, op)


def rect(x0, y0, x1, y1, seed=0, color=PAPER_LIGHT, outline=INK, w=4.5, amp=1.5):
    return blob([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], seed, color, amp, outline=outline, w=w, sharp=True)


def taper(p0, p1, w0, w1, seed=0, color=INK, amp=0.8):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    r = random.Random(seed)
    j = lambda: r.uniform(-amp, amp)
    pts = [(x0 + nx * w0 / 2 + j(), y0 + ny * w0 / 2 + j()),
           ((x0 + x1) / 2 + nx * (w0 + w1) / 4 + j(), (y0 + y1) / 2 + ny * (w0 + w1) / 4 + j()),
           (x1 + nx * w1 / 2, y1 + ny * w1 / 2), (x1 - nx * w1 / 2, y1 - ny * w1 / 2),
           ((x0 + x1) / 2 - nx * (w0 + w1) / 4 + j(), (y0 + y1) / 2 - ny * (w0 + w1) / 4 + j()),
           (x0 - nx * w0 / 2 + j(), y0 - ny * w0 / 2 + j())]
    return '<path d="%s" fill="%s"/>' % (catmull(pts, True, 0.35), color)


_TEXTS = []          # text drawn this frame: skia's SVG has no fonts, so text is drawn after the shapes
_TF = [None]         # (px, py, scale) of the group the text is being built inside
_LAYER = ["scene"]   # "scene" text follows the camera; "over" text is in screen space


class group_scale:
    """A swing-in: everything built inside is scaled about (px, py)."""
    def __init__(self, px, py, s):
        self.px, self.py, self.s = px, py, s

    def __enter__(self):
        _TF[0] = (self.px, self.py, self.s)
        return '<g transform="translate(%.1f %.1f) scale(%.3f) translate(%.1f %.1f)">' % (self.px, self.py, self.s, -self.px, -self.py)

    def __exit__(self, *a):
        _TF[0] = None


def text(x, y, s, size=34, color=INK, anchor="middle", weight="normal", opacity=1.0):
    """Recorded, not emitted: drawn on top of the frame by the rasteriser."""
    _TEXTS.append((x, y, str(s), size, color, anchor, opacity, _TF[0], _LAYER[0]))
    return ""


def label(x, y, s, size=36, seed=0, color=INK, underline=True, anchor="middle", draw=1.0, ucolor=RED):
    o = [text(x, y, s, size, color, anchor)]
    if underline and draw > 0:
        wdt = size * 0.43 * len(str(s))
        x0 = x - wdt / 2 if anchor == "middle" else x
        L = wdt * 1.05
        o.append(ink([(x0, y + 10), (x0 + wdt * 0.5, y + 13), (x0 + wdt, y + 9)], 4, seed, amp=0.8, color=ucolor,
                     dash="%.0f %.0f" % (L * draw, 99999)))
    return "\n".join(o)


def card(x, y, w, h, seed=0, fill="#fffdf6", rot=-1.5):
    pts = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    return ('<g transform="rotate(%.1f %.1f %.1f)">%s%s</g>'
            % (rot, x, y, blob([(px + 6, py + 8) for px, py in pts], seed + 1, SHADOW, 1.5, sharp=True),
               blob(pts, seed, fill, 1.5, outline=INK, w=4, sharp=True)))


def shadow(x, y, w=90, s=1.0):
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.55"/>' % (x, y + 6, w * s, 10 * s, SHADOW)


def lerp(a, b, t):
    return a + (b - a) * t


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def overshoot(t, k=1.7):
    t = max(0.0, min(1.0, t))
    return 1 + (k + 1) * (t - 1) ** 3 + k * (t - 1) ** 2


# ============================================================== poses
# Arms: shoulder angle (0 straight down, + = out to that side), elbow curl (+ = forearm swings in/up).
# Legs: thigh angle (+ = forward), knee. lean tilts the body, head tilts the head.
P0 = dict(la=6, le=8, ra=6, re=8, ll=0, lk=0, rl=0, rk=0, lean=0, head=0)


def pose(**kw):
    p = dict(P0)
    p.update(kw)
    return p


POSES = {
    "stand": pose(),
    "sit": pose(la=30, le=70, ra=30, re=70, ll=85, lk=-85, rl=80, rk=-80, lean=4),
    "cheer": pose(la=160, le=10, ra=160, re=10, ll=6, rl=6, lean=-4, head=-8),
    "point": pose(ra=95, re=0, ll=4, rl=4, lean=3, head=4),
    "think": pose(la=10, le=165, lean=2, head=10),
    "explain": pose(la=45, le=70, ra=45, re=70, ll=2, rl=2),
    "wobble": pose(la=40, le=30, ra=60, re=20, ll=15, lk=-10, rl=-10, lean=14, head=18),
    "shrug": pose(la=60, le=120, ra=60, re=120, ll=4, rl=4, head=6),
    "slump": pose(la=12, le=0, ra=12, re=0, lean=18, head=26),
    "scared": pose(la=100, le=130, ra=100, re=130, ll=10, rl=10, lean=-8, head=-6),
    "lie": pose(la=10, le=10, ra=10, re=10),
    "phone": pose(la=20, le=120, ra=25, re=125, head=14),
    "facepalm": pose(la=6, le=8, ra=20, re=160, head=14, lean=6),
    "armscrossed": pose(la=30, le=115, ra=30, re=115),
    "pockets": pose(la=2, le=2, ra=2, re=2),
    "lookup": pose(la=4, le=6, ra=4, re=6, head=-20, lean=-6),
    "kneel": pose(la=20, le=40, ra=20, re=40, ll=70, lk=-160, rl=70, rk=-160),
    "run": pose(la=70, le=100, ra=-40, re=90, ll=45, lk=-60, rl=-35, rk=40, lean=22),
    "sneak": pose(la=30, le=100, ra=30, re=100, ll=20, lk=-25, rl=-10, lean=24, head=8),
    "dance": pose(la=140, le=40, ra=50, re=120, ll=20, lk=-30, rl=-15, lean=-8, head=-10),
    "freeze": pose(la=25, le=0, ra=25, re=0, lean=-3),
    "victory": pose(la=170, le=0, ra=170, re=0, lean=-6, head=-10),
    "flex": pose(la=95, le=140, ra=95, re=140),
    "hurtarm": pose(la=25, le=95, ra=8, re=4, ll=6, lk=-8, rl=-4, lean=14, head=18),
    "examine": pose(la=60, le=60, ra=70, re=50, ll=2, rl=2, lean=16, head=22),
}

# The parser's vocabulary, mapped onto what is drawn today.
POSE_MAP = {
    "stand": "stand", "point": "point", "sit": "sit", "sitbed": "sit", "sitforward": "sit",
    "collapse": "lie", "lie": "lie", "freeze": "freeze",
    "gaming": "phone", "scroll": "phone", "phone": "phone", "texting": "phone", "showphone": "point",
    "shockphone": "phone", "selfie": "phone", "film": "phone", "watchshow": "sit",
    "unbox": "examine", "kneel": "kneel", "search": "think", "chinrub": "think", "rub": "think",
    "slump": "slump", "celebrate": "cheer", "victory": "victory", "jawdrop": "scared",
    "panic": "scared", "hideface": "facepalm", "facepalm": "facepalm", "cringe": "facepalm",
    "rush": "run", "run": "run", "sneak": "sneak", "peek": "sneak",
    "vogue": "dance", "dance": "dance", "fitfront": "explain", "shoeflex": "point",
    "lookdownatfit": "slump", "dress": "explain", "backpose": "stand", "shrug": "shrug",
    "lookup": "lookup", "turntoside": "stand", "armscrossed": "armscrossed",
    "handsinpockets": "pockets", "leanoncar": "pockets", "startcar": "sit", "drive": "sit",
    "hurtarm": "hurtarm", "makeup": "think", "curl": "flex", "stretch": "cheer",
    "doublebicep": "flex", "shoulderpose": "flex", "squat": "kneel", "deadlift": "slump",
    "press": "cheer", "pushup": "lie", "plank": "lie", "doubletake": "freeze", "eyeroll": "stand",
    "fakelaugh": "cheer", "adjustcuffs": "armscrossed", "sunglasseson": "think", "headseton": "think",
    "wired": "explain", "coffee": "think", "explain": "explain", "wobble": "wobble", "scared": "scared",
    "cheer": "cheer", "think": "think", "flex": "flex",
    "armsout": "explain", "wade": "sneak", "falling": "scared", "bow": "slump", "pray": "armscrossed",
    "sword": "point", "chained": "pockets", "carry": "phone", "ride": "sit", "typing": "phone",
    "hair": "think", "headphones": "think", "mirror": "explain", "checkwatch": "think",
    "onehandpocket": "pockets", "adjust": "armscrossed", "fistbump": "point", "brohug": "explain",
    "chestpose": "flex", "leanwall": "pockets", "manspread": "sit", "rage": "cheer",
}


def face(eyes="open", brow=0, lift=0, mouth="flat", gaze=(0, 0), blush=True):
    return dict(eyes=eyes, brow=brow, lift=lift, mouth=mouth, gaze=gaze, blush=blush)


FACES = {
    "neutral": face(),
    "happy": face(brow=-6, lift=2, mouth="smile"),
    "manic": face("wide", -10, 6, "grin"),
    "tired": face("squint", 6, -3, "flat", (0, 2)),
    "worried": face("open", 14, 4, "frown"),
    "shock": face("wide", 8, 10, "o"),
    "sleep": face("closed", 0, 0, "flat", blush=False),
    "smug": face("squint", -8, 0, "smile", (3, 0)),
    "sad": face("open", 16, 2, "frown", (0, 2)),
    "angry": face("squint", -18, -6, "frown"),
    "focused": face("squint", -6, -2, "flat"),
    "dazed": face("wide", 4, 2, "o", (2, 2)),
    "confused": face("open", 10, 4, "wavy", (2, 0)),
    "bored": face("squint", 4, -4, "flat", (3, 1)),
    "awkward": face("open", 12, 4, "wavy"),
    "laugh": face("closed", -8, 2, "grin"),
    "yell": face("squint", -16, -4, "o"),
    "love": face("closed", -6, 2, "smile"),
    "dead": face("x", 0, 0, "wavy", blush=False),
}
EXPR_MAP = {
    "neutral": "neutral", "happy": "happy", "focused": "focused", "shock": "shock", "dazed": "dazed",
    "smug": "smug", "strain": "angry", "awkward": "awkward", "wired": "manic", "panic": "shock",
    "tired": "tired", "sad": "sad", "bored": "bored", "exhausted": "tired", "angry": "angry",
    "blissed": "love", "shut": "sleep", "confused": "confused", "sus": "bored", "embarrassed": "awkward",
    "yell": "yell", "dead": "dead", "love": "love", "laugh": "laugh", "glazed": "dazed", "sleep": "sleep",
    "worried": "worried", "manic": "manic", "scared": "shock", "baked": "dazed", "drunk": "dazed",
    "cry": "sad", "evil": "smug", "disgust": "angry", "stoned": "dazed", "blazed": "dazed", "zonked": "dazed",
    "giggly": "laugh", "munchies": "manic", "couch": "bored", "paranoid": "worried", "wasted": "dazed",
}


def mix_pose(a, b, t):
    return {k: lerp(a[k], b[k], t) for k in a}


# ============================================================== character
class Character:
    def __init__(self, name, accent, hair="tuft", skin=PAPER_LIGHT, glasses=False, beard=False, hat=False,
                 body="stick", height=1.0, build="normal", haircol=INK, moustache=False, garb=None):
        self.name, self.accent, self.hair, self.skin = name, accent, hair, skin
        self.glasses, self.beard, self.hat = glasses, beard, hat
        self.body, self.height, self.build = body, float(height or 1.0), build or "normal"
        self.haircol, self.moustache, self.garb = haircol, moustache, garb
        # overall size: CAST height, and a child is a smaller person with a bigger head
        self.k = self.height * (0.72 if body == "child" else 1.0)
        import inkline_wardrobe as W
        self.bw = W.BUILD_W.get(self.build, 1.0) * (1.35 if body == "heavy" else 1.0)

    def draw(self, x, y, scale=1.0, pose=None, face=None, mouth_open=0.0, blink=0.0, breath=0.0,
             seed=0, flip=False, hold=None, walk=None, nod=0.0, hold_left=None):
        """Feet at (x, y) in design space. Returns (svg, hands).

        `walk` is a phase (0..1 per stride) for a walk cycle, or None; set it
        with a `run` key in the pose for a run. `nod` bobs the head with the
        voice. `hold`/`hold_left` draw an object in the right/left hand."""
        import inkline_wardrobe as W
        pose = dict(pose or POSES["stand"])
        face = face or FACES["neutral"]
        out = []
        sx = -1 if flip else 1
        bob = 0.0
        scale = scale * self.k
        bw = self.bw
        g = self.garb
        legs_col = g["legs"] if (g and g.get("legs") and g["body"] in W.TROUSERS and g["name"] not in W.BARE_NAMES) else None
        lw = 6 * (0.85 + 0.15 * bw)             # limb weight follows the build
        # fit / buff / huge: limbs with mass instead of lines, biceps and calves
        strong = self.build in ("fit", "buff", "huge")
        mw = {"fit": 12, "buff": 17, "huge": 22}.get(self.build, 6)
        if walk is not None:
            ph = walk * 2 * math.pi
            run = pose.get("run", 0.0)
            swing = 28 + 22 * run
            pose["ll"], pose["rl"] = swing * math.sin(ph), -swing * math.sin(ph)
            pose["lk"] = -(40 + 40 * run) * max(0.0, -math.sin(ph))
            pose["rk"] = -(40 + 40 * run) * max(0.0, math.sin(ph))
            pose["la"], pose["ra"] = -20 * math.sin(ph) * (1 + run), 20 * math.sin(ph) * (1 + run)
            pose["le"] = pose["re"] = 30 + 70 * run
            pose["lean"] = pose.get("lean", 0) + 4 + 14 * run
            bob = (3 + 4 * run) * abs(math.sin(ph))
        lean = pose["lean"]
        hip = (0, -118 - bob)
        shoulder = (lean * 0.9, -226 + breath * 2 - bob)
        headc = (lean * 1.6 + pose["head"] * 0.6, -282 + breath * 2 - bob - nod * 4)
        R = 58 if self.body == "child" else 50

        def T(px, py):
            return (x + sx * px * scale, y + py * scale)

        def limb(root, a1, len1, a2, len2):
            a1r = math.radians(a1)
            a2r = math.radians(a1 + a2)
            mid = (root[0] + math.sin(a1r) * len1, root[1] + math.cos(a1r) * len1)
            end = (mid[0] + math.sin(a2r) * len2, mid[1] + math.cos(a2r) * len2)
            return mid, end

        for side, sa, sk in ((-1, pose["ll"], pose["lk"]), (1, pose["rl"], pose["rk"])):
            root = (hip[0] + side * 6, hip[1])
            knee, foot = limb(root, sa, 62, sk, 58)
            if abs(sa) < 30 and walk is None:
                foot = (root[0] + side * 26 + sa * 0.3, 0)
                knee = ((root[0] + foot[0]) / 2 + side * 4 + sk * 0.2, (root[1] + foot[1]) / 2)
            if strong:
                # a strong build: legs with mass, a calf, drawn in skin (or trousers)
                col = legs_col or self.skin
                out.append(ink([T(*root), T(*knee), T(*foot)], (mw + 5) * scale, seed + 11 + side, amp=1.0 * scale))
                cx_, cy_ = T(knee[0] * 0.55 + foot[0] * 0.45 + side * 3, knee[1] * 0.6 + foot[1] * 0.4)
                out.append(blob(circle_pts(cx_, cy_, (mw * 0.75) * scale, 10, ry=(mw * 1.1) * scale), seed + 17 + side, col, 0.6 * scale, outline=INK, w=3 * scale))
                out.append(ink([T(*root), T(*knee), T(*foot)], mw * scale, seed + 11 + side, amp=1.0 * scale, color=col))
            else:
                if legs_col:
                    out.append(ink([T(*root), T(*knee), T(*foot)], (lw + 9) * scale, seed + 11 + side, amp=1.1 * scale, color=legs_col))
                out.append(ink([T(*root), T(*knee), T(*foot)], lw * scale, seed + 11 + side, amp=1.1 * scale))
            if g and g["name"] in W.WRAP_LEGS:
                W.leg_wrap(out, T(*knee), T(*foot), scale, seed + 15 + side)
            fx, fy = T(*foot)
            out.append(blob(circle_pts(fx + sx * side * 4 * scale, fy - 3 * scale, 15 * scale, 14, ry=7 * scale),
                            seed + 21 + side, INK, 0.9 * scale))
        # the torso: the plain shirt, or whatever the CAST line dressed them in
        sleeve_col = W.torso(out, T, shoulder, hip, scale, seed, bw, g, self.accent, self.skin, self.body, sx)
        long_sleeves = bool(g and (g["name"] in W.LONG_SLEEVE_NAMES or (g["body"] in W.LONG_SLEEVES and g["name"] not in W.BARE_NAMES)))
        for side in (-1, 1):
            sl = [(shoulder[0] + side * 22 * bw, shoulder[1] - 8), (shoulder[0] + side * 40 * bw, shoulder[1] - 2),
                  (shoulder[0] + side * 38 * bw, shoulder[1] + 26), (shoulder[0] + side * 20 * bw, shoulder[1] + 22)]
            if not (g and (g.get("bare") or g["name"] in W.BARE_NAMES)):
                out.append(blob([T(*p) for p in sl], seed + 6 + side, sleeve_col, 1.2 * scale, outline=INK, w=4 * scale))
        W.build_marks(out, T, shoulder, scale, seed, bw, sleeve_col)
        if not (g and g["body"] in ("hoodie", "plate", "mail", "helm")):
            out.append(ink([T(shoulder[0] - 10, shoulder[1] - 4), T(shoulder[0], shoulder[1] + 6), T(shoulder[0] + 10, shoulder[1] - 4)],
                           3 * scale, seed + 4, amp=0.6))
        hands = {}
        for side, sa, se in ((-1, pose["la"], pose["le"]), (1, pose["ra"], pose["re"])):
            root = (shoulder[0] + side * 30 * bw, shoulder[1] + 4)
            elbow, hand = limb(root, side * sa, 60, -side * se, 56)
            if strong:
                col = sleeve_col if long_sleeves else self.skin
                out.append(ink([T(*root), T(*elbow), T(*hand)], (mw + 5) * scale, seed + 31 + side, amp=0.9 * scale))
                bx_, by_ = T(root[0] * 0.5 + elbow[0] * 0.5, root[1] * 0.5 + elbow[1] * 0.5)
                out.append(blob(circle_pts(bx_, by_, (mw * 0.8) * scale, 10, ry=(mw * 1.15) * scale), seed + 37 + side, col, 0.6 * scale, outline=INK, w=3 * scale))
                fx_, fy_ = T(elbow[0] * 0.55 + hand[0] * 0.45, elbow[1] * 0.55 + hand[1] * 0.45)
                out.append(blob(circle_pts(fx_, fy_, (mw * 0.65) * scale, 10, ry=(mw * 0.95) * scale), seed + 39 + side, col, 0.5 * scale, outline=INK, w=2.5 * scale))
                out.append(ink([T(*root), T(*elbow), T(*hand)], mw * scale, seed + 31 + side, amp=0.9 * scale, color=col))
            else:
                if long_sleeves:
                    out.append(ink([T(*root), T(*elbow)], (lw + 10) * scale, seed + 31 + side, amp=0.8 * scale, color=sleeve_col))
                    out.append(ink([T(*elbow), T(*hand)], (lw + 8) * scale, seed + 33 + side, amp=0.8 * scale, color=sleeve_col))
                out.append(ink([T(*root), T(*elbow), T(*hand)], lw * scale, seed + 31 + side, amp=1.0 * scale))
            hx, hy = T(*hand)
            hands[side] = (hx, hy)
            out.append(blob(circle_pts(hx, hy, (9.5 if not strong else 7 + mw * 0.35) * scale, 12), seed + 41 + side, self.skin, 0.8 * scale,
                            outline=INK, w=3.5 * scale))
        hx, hy = T(*headc)
        W.headpiece_back(out, hx, hy, R, scale, seed, g, sx)
        out.append(blob(circle_pts(hx, hy, R * scale, 26), seed + 51, self.skin, 1.4 * scale, outline=INK, w=5 * scale))
        for side in (-1, 1):
            out.append(ink(circle_pts(hx + sx * side * R * scale, hy + 4 * scale, 7 * scale, 10)[2:9], 3 * scale,
                           seed + 60 + side, amp=0.5))
        self._hair(out, hx, hy, R, scale, seed)
        W.headpiece(out, hx, hy, R, scale, seed, g, sx, self.haircol)
        if self.moustache:
            W.moustache(out, hx, hy, scale, seed, self.haircol)
        if self.beard:
            # below the mouth, hugging the jaw, so a close-up reads as a beard and not a shout
            out.append(blob([(hx - 40 * scale, hy + 14 * scale), (hx - 30 * scale, hy + 36 * scale), (hx - 12 * scale, hy + 40 * scale),
                             (hx, hy + 38 * scale), (hx + 12 * scale, hy + 40 * scale), (hx + 30 * scale, hy + 36 * scale), (hx + 40 * scale, hy + 14 * scale),
                             (hx + 34 * scale, hy + 50 * scale), (hx + 14 * scale, hy + 66 * scale), (hx, hy + 70 * scale),
                             (hx - 14 * scale, hy + 66 * scale), (hx - 34 * scale, hy + 50 * scale)],
                            seed + 75, self.haircol, 1.4, outline=INK, w=3 * scale))
        # face
        gx, gy = face["gaze"]
        gx *= sx
        exl, exr = hx - 17 * scale, hx + 17 * scale
        ey = hy - 4 * scale
        eyes = "closed" if blink > 0.5 and face["eyes"] != "x" else face["eyes"]
        for ex in (exl, exr):
            if eyes == "open":
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (ex + gx * scale, ey + gy * scale, 4.2 * scale, INK))
            elif eyes == "wide":
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" stroke="%s" stroke-width="%.1f"/>' % (ex, ey, 10 * scale, INK, 3 * scale))
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (ex + gx * scale, ey + gy * scale, 4 * scale, INK))
            elif eyes == "squint":
                out.append(ink([(ex - 7 * scale, ey + 1), (ex, ey - 2 * scale), (ex + 7 * scale, ey + 1)], 3.5 * scale, seed + 80, amp=0.4))
            elif eyes == "x":
                out.append(ink([(ex - 6 * scale, ey - 6 * scale), (ex + 6 * scale, ey + 6 * scale)], 3 * scale, seed + 82, amp=0.3))
                out.append(ink([(ex + 6 * scale, ey - 6 * scale), (ex - 6 * scale, ey + 6 * scale)], 3 * scale, seed + 83, amp=0.3))
            else:
                out.append(ink([(ex - 7 * scale, ey - 1), (ex, ey + 3 * scale), (ex + 7 * scale, ey - 1)], 3.5 * scale, seed + 81, amp=0.4))
        if self.glasses:
            for ex in (exl, exr):
                out.append(ink(circle_pts(ex, ey, 13 * scale, 14), 2.8 * scale, seed + 84, closed=True, amp=0.5))
            out.append(ink([(exl + 13 * scale, ey), (exr - 13 * scale, ey)], 2.8 * scale, seed + 85, amp=0.3))
        b = math.radians(face["brow"])
        lift = face["lift"] * scale
        for side, ex in ((-1, exl), (1, exr)):
            by = ey - 16 * scale - lift
            dxb = 11 * scale
            out.append(taper((ex - dxb, by - side * math.sin(b) * dxb * sx), (ex + dxb, by + side * math.sin(b) * dxb * sx),
                             5 * scale, 2.5 * scale, seed + 90 + side))
        out.append(ink([(hx + sx * 3 * scale, hy + 4 * scale), (hx + sx * 9 * scale, hy + 12 * scale), (hx + sx * 2 * scale, hy + 13 * scale)],
                       3 * scale, seed + 95, amp=0.4))
        my = hy + 26 * scale
        mo = mouth_open
        mt = face["mouth"]
        if mo > 0.12:
            h = (6 + 16 * mo) * scale
            wdt = (14 + 6 * mo) * scale
            out.append(blob(circle_pts(hx, my + h * 0.3, wdt, 12, ry=h), seed + 96, INK, 0.5))
            if mo > 0.45:
                out.append(blob(circle_pts(hx, my + h * 0.75, wdt * 0.5, 10, ry=h * 0.35), seed + 97, "#c86a6a", 0.4))
        elif mt == "smile":
            out.append(ink([(hx - 16 * scale, my - 4 * scale), (hx, my + 5 * scale), (hx + 16 * scale, my - 4 * scale)], 3.5 * scale, seed + 98, amp=0.5))
        elif mt == "grin":
            out.append(ink([(hx - 20 * scale, my - 6 * scale), (hx, my + 8 * scale), (hx + 20 * scale, my - 6 * scale), (hx - 20 * scale, my - 6 * scale)],
                           3.5 * scale, seed + 98, closed=True, amp=0.5, fill="#fff"))
        elif mt == "frown":
            out.append(ink([(hx - 14 * scale, my + 4 * scale), (hx, my - 3 * scale), (hx + 14 * scale, my + 4 * scale)], 3.5 * scale, seed + 98, amp=0.5))
        elif mt == "o":
            out.append(blob(circle_pts(hx, my, 7 * scale, 12, ry=9 * scale), seed + 99, INK, 0.4))
        elif mt == "wavy":
            out.append(ink([(hx - 14 * scale, my), (hx - 7 * scale, my - 3 * scale), (hx, my + 2 * scale), (hx + 7 * scale, my - 3 * scale), (hx + 14 * scale, my)],
                           3.2 * scale, seed + 98, amp=0.3))
        else:
            out.append(ink([(hx - 12 * scale, my), (hx, my + 1.5 * scale), (hx + 12 * scale, my)], 3.5 * scale, seed + 98, amp=0.5))
        if face.get("blush", True):
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#e2a08c" opacity="0.45"/>' % (hx - sx * 30 * scale, hy + 18 * scale, 5 * scale))
        if self.hat:
            out.append(blob([(hx - 44 * scale, hy - 34 * scale), (hx + 44 * scale, hy - 34 * scale), (hx + 34 * scale, hy - 44 * scale),
                             (hx + 20 * scale, hy - 78 * scale), (hx - 20 * scale, hy - 78 * scale), (hx - 34 * scale, hy - 44 * scale)],
                            seed + 77, self.accent, 1.4, outline=INK, w=4 * scale))
        if hold:
            hx2, hy2 = hands[1]
            out.append(hold(hx2, hy2, scale, seed, sx))
        if hold_left:
            hx2, hy2 = hands[-1]
            out.append(hold_left(hx2, hy2, scale, seed + 1, sx))
        return "\n".join(out), hands

    def _hair(self, out, hx, hy, R, scale, seed):
        h = self.hair
        INK = self.haircol            # noqa: N806 - the hair's own colour, below
        if h in ("tuft", "short"):
            for k in range(3):
                a = -2.1 + k * 0.28
                bx, by = hx + math.cos(a) * (R - 2) * scale, hy + math.sin(a) * (R - 2) * scale
                out.append(taper((bx, by), (bx + math.cos(a - 0.9) * 30 * scale, by + math.sin(a - 0.9) * 30 * scale), 7 * scale, 1, seed + 70 + k))
        elif h == "long":
            out.append(blob([(hx - 52 * scale, hy - 10 * scale), (hx - 40 * scale, hy - 46 * scale), (hx, hy - 58 * scale), (hx + 40 * scale, hy - 46 * scale),
                             (hx + 52 * scale, hy - 10 * scale), (hx + 56 * scale, hy + 70 * scale), (hx + 36 * scale, hy + 70 * scale), (hx + 40 * scale, hy + 10 * scale),
                             (hx + 20 * scale, hy - 30 * scale), (hx - 20 * scale, hy - 30 * scale), (hx - 40 * scale, hy + 10 * scale), (hx - 36 * scale, hy + 70 * scale),
                             (hx - 56 * scale, hy + 70 * scale)], seed + 71, INK, 1.2))
        elif h == "bob":
            out.append(blob([(hx - 54 * scale, hy + 20 * scale), (hx - 46 * scale, hy - 40 * scale), (hx, hy - 58 * scale), (hx + 46 * scale, hy - 40 * scale),
                             (hx + 54 * scale, hy + 20 * scale), (hx + 42 * scale, hy + 24 * scale), (hx + 40 * scale, hy - 20 * scale), (hx, hy - 34 * scale),
                             (hx - 40 * scale, hy - 20 * scale), (hx - 42 * scale, hy + 24 * scale)], seed + 71, INK, 1.2))
        elif h == "bun":
            out.append(blob(circle_pts(hx, hy - 58 * scale, 14 * scale, 12), seed + 71, INK, 1.0))
            out.append(ink([(hx - 46 * scale, hy - 20 * scale), (hx - 30 * scale, hy - 44 * scale), (hx, hy - 52 * scale), (hx + 30 * scale, hy - 44 * scale), (hx + 46 * scale, hy - 20 * scale)],
                           5 * scale, seed + 72, amp=1.0))
        elif h == "ponytail":
            out.append(ink([(hx - 46 * scale, hy - 20 * scale), (hx - 30 * scale, hy - 44 * scale), (hx, hy - 52 * scale), (hx + 30 * scale, hy - 44 * scale), (hx + 46 * scale, hy - 20 * scale)],
                           5 * scale, seed + 72, amp=1.0))
            out.append(blob([(hx + 40 * scale, hy - 30 * scale), (hx + 60 * scale, hy - 20 * scale), (hx + 70 * scale, hy + 40 * scale), (hx + 54 * scale, hy + 44 * scale)], seed + 73, INK, 1.2))
        elif h == "curly":
            for k in range(7):
                a = -2.6 + k * 0.37
                out.append(blob(circle_pts(hx + math.cos(a) * (R - 6) * scale, hy + math.sin(a) * (R - 6) * scale, 14 * scale, 10), seed + 70 + k, INK, 1.0))
        # bald: nothing


# ============================================================== props
# Each takes (x, y) = the hand, s = character scale, and draws the object as
# a hand would hold it. `sx` is the facing (1 = right, -1 = left).
def mug(x, y, s=1.0, seed=0, sx=1, color=RED):
    y -= 20 * s
    body = [(x - 14 * s, y - 2 * s), (x + 14 * s, y - 2 * s), (x + 12 * s, y + 26 * s), (x - 12 * s, y + 26 * s)]
    o = [blob(body, seed, color, 1.0, outline=INK, w=4 * s)]
    c = circle_pts(x + sx * 18 * s, y + 11 * s, 8 * s, 10)
    o.append(ink(c[6:] + c[:2] if sx > 0 else c[1:7], 4 * s, seed + 1, amp=0.5))
    for k in range(2):
        o.append(ink([(x - 6 * s + k * 10 * s, y - 8 * s), (x - 2 * s + k * 10 * s, y - 18 * s), (x - 6 * s + k * 10 * s, y - 28 * s)],
                     2.5 * s, seed + 2 + k, amp=0.8, color=INK_SOFT, opacity=0.6))
    return "\n".join(o)


def phone(x, y, s=1.0, seed=0, sx=1):
    return rect(x - 11 * s, y - 24 * s, x + 11 * s, y + 12 * s, seed, "#2b2a33", INK, 3.5 * s) + \
        rect(x - 8 * s, y - 20 * s, x + 8 * s, y + 7 * s, seed + 1, "#cfe6f2", None, 0, 0.6)


def tablet(x, y, s=1.0, seed=0, sx=1):
    return rect(x - 30 * s, y - 28 * s, x + 30 * s, y + 12 * s, seed, "#2b2a33", INK, 4 * s) + \
        rect(x - 26 * s, y - 24 * s, x + 26 * s, y + 8 * s, seed + 1, "#cfe6f2", None, 0, 0.6)


def laptop(x, y, s=1.0, seed=0, sx=1):
    return rect(x - 34 * s, y - 40 * s, x + 34 * s, y - 2 * s, seed, "#e9e4d8", INK, 4 * s) + \
        rect(x - 30 * s, y - 36 * s, x + 30 * s, y - 8 * s, seed + 1, "#8fb5c9", None, 0, 0.6) + \
        rect(x - 38 * s, y - 2 * s, x + 38 * s, y + 6 * s, seed + 2, "#c9c2b2", INK, 3.5 * s)


def book(x, y, s=1.0, seed=0, sx=1):
    return rect(x - 22 * s, y - 26 * s, x + 22 * s, y + 6 * s, seed, "#6b7fc4", INK, 4 * s) + \
        ink([(x - 16 * s, y - 18 * s), (x + 16 * s, y - 18 * s)], 2.5 * s, seed + 1, color=PAPER_LIGHT) + \
        ink([(x - 16 * s, y - 10 * s), (x + 16 * s, y - 10 * s)], 2.5 * s, seed + 2, color=PAPER_LIGHT)


def box(x, y, s=1.0, seed=0, sx=1):
    return rect(x - 30 * s, y - 34 * s, x + 30 * s, y + 6 * s, seed, "#c9a978", INK, 4 * s) + \
        ink([(x, y - 34 * s), (x, y + 6 * s)], 3 * s, seed + 1, amp=0.6) + \
        ink([(x - 30 * s, y - 24 * s), (x + 30 * s, y - 24 * s)], 3 * s, seed + 2, amp=0.6)


def shoebox(x, y, s=1.0, seed=0, sx=1):
    return rect(x - 34 * s, y - 26 * s, x + 34 * s, y + 4 * s, seed, "#e9e4d8", INK, 4 * s) + \
        rect(x - 37 * s, y - 32 * s, x + 37 * s, y - 22 * s, seed + 1, "#d9744f", INK, 3.5 * s)


def shoe(x, y, s=1.0, seed=0, sx=1):
    pts = [(x - 26 * s, y), (x - 26 * s, y - 14 * s), (x - 6 * s, y - 20 * s), (x + 14 * s, y - 34 * s), (x + 30 * s, y - 30 * s), (x + 30 * s, y)]
    pts = [(x + sx * (px - x), py) for px, py in pts]
    o = [blob(pts, seed, "#f3eee2", 1.2, outline=INK, w=4 * s)]
    o.append(blob([(x - 28 * s, y + 2 * s), (x + 32 * s, y + 2 * s), (x + 32 * s, y + 8 * s), (x - 28 * s, y + 8 * s)], seed + 1, RED, 1.0, outline=INK, w=3 * s))
    for k in range(3):
        o.append(ink([(x + sx * (2 + k * 7) * s, y - (16 + k * 4) * s), (x + sx * (8 + k * 7) * s, y - (22 + k * 4) * s)], 2.5 * s, seed + 2 + k, amp=0.4))
    return "\n".join(o)


def bag(x, y, s=1.0, seed=0, sx=1):
    o = [blob([(x - 24 * s, y), (x + 24 * s, y), (x + 28 * s, y + 44 * s), (x - 28 * s, y + 44 * s)], seed, "#c9a978", 1.5, outline=INK, w=4 * s, sharp=True)]
    o.append(ink([(x - 12 * s, y), (x - 10 * s, y - 14 * s), (x + 10 * s, y - 14 * s), (x + 12 * s, y)], 3.5 * s, seed + 1, amp=0.5))
    return "\n".join(o)


def bottle(x, y, s=1.0, seed=0, sx=1):
    return blob([(x - 8 * s, y + 10 * s), (x - 8 * s, y - 20 * s), (x - 4 * s, y - 30 * s), (x - 4 * s, y - 40 * s), (x + 4 * s, y - 40 * s),
                 (x + 4 * s, y - 30 * s), (x + 8 * s, y - 20 * s), (x + 8 * s, y + 10 * s)], seed, "#8fb5c9", 1.0, outline=INK, w=3.5 * s) + \
        rect(x - 5 * s, y - 45 * s, x + 5 * s, y - 39 * s, seed + 1, INK, None, 0, 0.4)


def brush(x, y, s=1.0, seed=0, sx=1):
    return ink([(x, y + 6 * s), (x + sx * 6 * s, y - 34 * s)], 5 * s, seed, amp=0.4) + \
        blob([(x + sx * 2 * s, y - 34 * s), (x + sx * 16 * s, y - 40 * s), (x + sx * 14 * s, y - 52 * s), (x + sx * 2 * s, y - 46 * s)], seed + 1, "#e2a08c", 0.8, outline=INK, w=3 * s)


def camera(x, y, s=1.0, seed=0, sx=1):
    return rect(x - 24 * s, y - 28 * s, x + 24 * s, y + 2 * s, seed, "#2b2a33", INK, 4 * s) + \
        blob(circle_pts(x + sx * 4 * s, y - 13 * s, 11 * s, 14), seed + 1, "#8fb5c9", 0.6, outline=INK, w=3.5 * s) + \
        rect(x - 10 * s, y - 34 * s, x + 4 * s, y - 27 * s, seed + 2, "#2b2a33", INK, 3 * s)


def clothes(x, y, s=1.0, seed=0, sx=1):
    return blob([(x - 30 * s, y - 6 * s), (x + 30 * s, y - 2 * s), (x + 26 * s, y + 30 * s), (x - 26 * s, y + 34 * s)], seed, "#8a5fb0", 2.0, outline=INK, w=4 * s) + \
        blob([(x - 26 * s, y - 20 * s), (x + 22 * s, y - 24 * s), (x + 20 * s, y), (x - 24 * s, y + 4 * s)], seed + 1, "#4c9a5a", 2.0, outline=INK, w=4 * s)


def controller(x, y, s=1.0, seed=0, sx=1):
    o = [blob([(x - 30 * s, y - 14 * s), (x + 30 * s, y - 14 * s), (x + 34 * s, y + 8 * s), (x + 20 * s, y + 12 * s), (x, y + 6 * s), (x - 20 * s, y + 12 * s), (x - 34 * s, y + 8 * s)],
              seed, "#2b2a33", 1.2, outline=INK, w=4 * s)]
    for k, (dx, dy) in enumerate([(14, -6), (22, -2), (-18, -4)]):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + dx * s, y + dy * s, 3.5 * s, "#e0563f" if k < 2 else "#f3eee2"))
    return "\n".join(o)


def headset(x, y, s=1.0, seed=0, sx=1):
    c = circle_pts(x, y - 4 * s, 26 * s, 20)
    return ink(c[10:] + c[:1], 5 * s, seed, amp=0.6) + \
        blob(circle_pts(x - 26 * s, y - 2 * s, 9 * s, 12, ry=12 * s), seed + 1, "#2b2a33", 0.8, outline=INK, w=3 * s) + \
        blob(circle_pts(x + 26 * s, y - 2 * s, 9 * s, 12, ry=12 * s), seed + 2, "#2b2a33", 0.8, outline=INK, w=3 * s)


def keys(x, y, s=1.0, seed=0, sx=1):
    o = [ink(circle_pts(x, y - 4 * s, 7 * s, 12), 3.5 * s, seed, closed=True, amp=0.4)]
    for k, a in enumerate((0.9, 1.4, 1.9)):
        ex, ey = x + math.cos(a) * 30 * s, y - 4 * s + math.sin(a) * 30 * s
        o.append(ink([(x + math.cos(a) * 7 * s, y - 4 * s + math.sin(a) * 7 * s), (ex, ey)], 4 * s, seed + 1 + k, amp=0.4))
        o.append(ink([(ex, ey), (ex + math.cos(a + 1.57) * 6 * s, ey + math.sin(a + 1.57) * 6 * s)], 4 * s, seed + 5 + k, amp=0.3))
    return "\n".join(o)


def keyfob(x, y, s=1.0, seed=0, sx=1):
    return rect(x - 9 * s, y - 22 * s, x + 9 * s, y + 4 * s, seed, "#2b2a33", INK, 3.5 * s) + \
        '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#e0563f"/>' % (x, y - 12 * s, 3 * s) + \
        ink(circle_pts(x, y - 27 * s, 5 * s, 10), 2.5 * s, seed + 1, closed=True, amp=0.3)


def mic(x, y, s=1.0, seed=0, sx=1):
    return ink([(x, y + 4 * s), (x + sx * 4 * s, y - 30 * s)], 5 * s, seed, amp=0.4) + \
        blob(circle_pts(x + sx * 6 * s, y - 42 * s, 13 * s, 14), seed + 1, "#5a5560", 0.8, outline=INK, w=3.5 * s) + \
        ink([(x + sx * -4 * s, y - 42 * s), (x + sx * 16 * s, y - 42 * s)], 2 * s, seed + 2, amp=0.3, color=PAPER_LIGHT) + \
        ink([(x + sx * -3 * s, y - 36 * s), (x + sx * 15 * s, y - 36 * s)], 2 * s, seed + 3, amp=0.3, color=PAPER_LIGHT)


def remote(x, y, s=1.0, seed=0, sx=1):
    o = [rect(x - 8 * s, y - 34 * s, x + 8 * s, y + 8 * s, seed, "#2b2a33", INK, 3.5 * s)]
    for k in range(4):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y - 26 * s + k * 9 * s, 2.5 * s, "#e0563f" if k == 0 else "#c9c2b2"))
    return "\n".join(o)


def snack(x, y, s=1.0, seed=0, sx=1):
    return blob([(x - 16 * s, y - 30 * s), (x + 16 * s, y - 30 * s), (x + 20 * s, y + 6 * s), (x - 20 * s, y + 6 * s)], seed, "#f0c95c", 2.0, outline=INK, w=4 * s, sharp=True) + \
        ink([(x - 12 * s, y - 32 * s), (x - 4 * s, y - 26 * s), (x + 4 * s, y - 32 * s), (x + 12 * s, y - 26 * s)], 3 * s, seed + 1, amp=0.4) + \
        blob(circle_pts(x, y - 12 * s, 8 * s, 10, ry=5 * s), seed + 2, RED, 0.6)


def spear(x, y, s=1.0, seed=0, sx=1):
    """A straight shaft, a knapped stone point, lashed on with cord."""
    top = (x + sx * 6 * s, y - 150 * s)
    o = [ink([(x - sx * 4 * s, y + 100 * s), top], 7 * s, seed, amp=0.4, color="#8a6a48", sharp=True),
         ink([(x - sx * 4 * s, y + 100 * s), top], 2.5 * s, seed + 5, amp=0.4, color="#5e4630", opacity=0.5, sharp=True),
         blob([(top[0] - 8 * s, top[1] - 2 * s), (top[0], top[1] - 44 * s), (top[0] + 8 * s, top[1] - 2 * s), (top[0], top[1] + 4 * s)], seed + 1, "#a8a4a0", 0.8, outline=INK, w=3.5 * s, sharp=True),
         ink([(top[0] - 2 * s, top[1] - 34 * s), (top[0] + 1 * s, top[1] - 6 * s)], 1.8 * s, seed + 2, amp=0.3, color="#6e6a68")]
    for k in range(3):
        yy = top[1] + 4 * s + k * 6 * s
        o.append(ink([(top[0] - 8 * s, yy), (top[0] + 8 * s, yy + 3 * s)], 3 * s, seed + 10 + k, amp=0.3, color="#6b4a2c", sharp=True))
    return "\n".join(o)


def flake(x, y, s=1.0, seed=0, sx=1):
    return blob([(x - 12 * s, y - 4 * s), (x - 4 * s, y - 22 * s), (x + 10 * s, y - 26 * s), (x + 16 * s, y - 10 * s), (x + 8 * s, y + 4 * s), (x - 6 * s, y + 6 * s)],
                seed, "#c9c2b2", 1.0, outline=INK, w=3.5 * s) + \
        ink([(x - 6 * s, y - 6 * s), (x + 6 * s, y - 14 * s)], 2.5 * s, seed + 1, amp=0.3, color=INK_SOFT)


HOLDS = {"mug": mug, "coffee": mug, "cup": mug, "phone": phone, "smartphone": phone, "remote": remote,
         "controller": controller, "book": book, "notebook": book, "box": box, "parcel": box, "gift": box,
         "tablet": tablet, "laptop": laptop, "shoebox": shoebox, "shoe": shoe, "bag": bag, "bottle": bottle,
         "brush": brush, "camera": camera, "clothes": clothes, "headset": headset, "keys": keys,
         "keyfob": keyfob, "mic": mic, "snack": snack, "spear": spear, "flake": flake}


def brain(x, y, s=1.0, seed=0, color="#e8a3b5"):
    pts = [(x - 40, y), (x - 34, y - 26), (x - 14, y - 38), (x + 8, y - 34), (x + 30, y - 30), (x + 42, y - 10), (x + 34, y + 14), (x + 10, y + 24), (x - 18, y + 22), (x - 38, y + 14)]
    pts = [(x + (px - x) * s, y + (py - y) * s) for px, py in pts]
    o = [blob(pts, seed, color, 1.5 * s, outline=INK, w=4.5 * s)]
    o.append(ink([(x, y - 34 * s), (x - 4 * s, y - 10 * s), (x + 2 * s, y + 10 * s), (x - 2 * s, y + 24 * s)], 3.5 * s, seed + 1, amp=0.8))
    return "\n".join(o)


# ============================================================== rooms
# Every room is drawn into a design space of DW x DH. Landscape is 1280x720;
# portrait is 720x1280 and the same rooms re-flow by fractions.
class Room:
    def __init__(self, DW, DH, seed, night, spot=None):
        self.DW, self.DH, self.seed, self.night = DW, DH, seed, night
        self.P = DH > DW
        self.spot = spot or (SPOTS["night"] if night else SPOTS["day"])
        # where somebody can sit: (kind, x0, x1, seat_y, depth) - depth is how
        # far back the seat is, so a sofa sits deeper than a chair
        self.seats = []

    def X(self, f):
        return self.DW * f

    def Y(self, f):
        return self.DH * f

    def window(self, fx0, fy0, fx1, fy1):
        x0, y0, x1, y1 = self.X(fx0), self.Y(fy0), self.X(fx1), self.Y(fy1)
        s = self.seed
        o = [rect(x0, y0, x1, y1, s + 1, "#3b4557" if self.night else "#d9e6ea", INK, 5)]
        cx, cy = lerp(x0, x1, 0.72), lerp(y0, y1, 0.32)
        if self.night:
            o.append(blob(circle_pts(cx, cy, 26, 16), s + 2, "#f3eee2", 1.2))
            o.append(blob(circle_pts(cx - 11, cy - 8, 22, 16), s + 3, "#3b4557", 1.2))
            for k in range(4):
                r = random.Random(s + k)
                o.append('<circle cx="%.1f" cy="%.1f" r="2.5" fill="#f3eee2"/>' % (r.uniform(x0 + 10, x1 - 10), r.uniform(y0 + 10, y1 - 10)))
        else:
            o.append(blob(circle_pts(cx, cy, 38, 16), s + 2, self.spot, 1.5))
            w = x1 - x0
            o.append(blob([(x0 + w * .12, y1 - 60), (x0 + w * .28, y1 - 92), (x0 + w * .5, y1 - 78), (x0 + w * .7, y1 - 100),
                           (x0 + w * .88, y1 - 62), (x0 + w * .88, y1 - 36), (x0 + w * .12, y1 - 36)], s + 3, "#ffffff", 2.0))
        o.append(ink([((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], 4, s + 4, amp=0.8, sharp=True))
        o.append(ink([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], 4, s + 5, amp=0.8, sharp=True))
        return "\n".join(o)

    def floor(self, fy=0.885):
        return ink([(0, self.Y(fy)), (self.DW, self.Y(fy) - 3)], 3, self.seed + 11, amp=1.5, color=INK_SOFT, opacity=0.5, sharp=True)

    def picture(self, fx, fy, w=130, h=95):
        x, y = self.X(fx), self.Y(fy)
        s = self.seed
        return (rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, s + 20, "#fffdf6", INK, 4.5)
                + blob([(x - w * .3, y + h * .25), (x - w * .05, y - h * .2), (x + w * .3, y + h * .25)], s + 21, "#4c9a5a", 1.2)
                + blob(circle_pts(x + w * .28, y - h * .22, 9, 12), s + 22, self.spot, 0.8))

    def sofa(self, fx0, fx1, fy, h=110):
        x0, x1, y = self.X(fx0), self.X(fx1), self.Y(fy)
        s = self.seed
        col = "#d9744f"
        self.seats.append(("sofa", x0 + 40, x1 - 40, y - h * .55, 1.0))
        o = [rect(x0, y - h * .55, x1, y, s + 30, col, INK, 5),
             rect(x0 + 24, y - h, x1 - 24, y - h * .5, s + 31, col, INK, 5),
             rect(x0 - 6, y - h * .7, x0 + 34, y, s + 32, "#c4653f", INK, 4.5),
             rect(x1 - 34, y - h * .7, x1 + 6, y, s + 33, "#c4653f", INK, 4.5),
             ink([((x0 + x1) / 2, y - h * .5), ((x0 + x1) / 2, y - 8)], 3.5, s + 34, amp=0.8, sharp=True)]
        return "\n".join(o)

    def desk(self, fx0, fx1, fy, laptop=True, monitor=False):
        x0, x1, y = self.X(fx0), self.X(fx1), self.Y(fy)
        s = self.seed
        self.seats.append(("desk", x0 - 60, x1 + 60, y + 70, 0.0))
        o = [rect(x0, y, x1, y + 26, s + 6, "#c9a978", INK, 5),
             ink([(x0 + 30, y + 26), (x0 + 36, self.Y(0.97))], 6, s + 7, amp=1.0, sharp=True),
             ink([(x1 - 30, y + 26), (x1 - 36, self.Y(0.97))], 6, s + 8, amp=1.0, sharp=True)]
        cx = (x0 + x1) / 2
        if monitor:
            o.append(rect(cx - 120, y - 170, cx + 120, y - 30, s + 9, "#2b2a33", INK, 5))
            o.append(rect(cx - 108, y - 158, cx + 108, y - 42, s + 10, "#cfe6f2" if self.night else "#8fb5c9", None, 0))
            o.append(ink([(cx, y - 30), (cx, y)], 6, s + 12, amp=0.6, sharp=True))
        elif laptop:
            o.append(rect(cx - 95, y - 114, cx + 95, y, s + 9, "#e9e4d8", INK, 4.5))
            o.append(rect(cx - 83, y - 102, cx + 83, y - 14, s + 10, "#cfe6f2" if self.night else "#8fb5c9", None, 0))
        return "\n".join(o)

    def horizon(self, fy=0.62, grass=True):
        y = self.Y(fy)
        s = self.seed
        o = [blob([(0, y), (self.DW, y), (self.DW, self.DH), (0, self.DH)], s + 40, "#dfe3c8" if not self.night else "#6a7268", 2.0, sharp=True),
             ink([(0, y), (self.DW * .3, y - 8), (self.DW * .6, y + 4), (self.DW, y - 4)], 4, s + 41, amp=1.2)]
        if grass:
            r = random.Random(s)
            for k in range(26):
                gx = r.uniform(0, self.DW)
                gy = r.uniform(y + 10, self.DH - 30)
                o.append(ink([(gx - 6, gy), (gx - 2, gy - 14)], 2.5, s + 50 + k, amp=0.5, color=INK_SOFT, opacity=0.7))
                o.append(ink([(gx + 2, gy), (gx + 6, gy - 12)], 2.5, s + 80 + k, amp=0.5, color=INK_SOFT, opacity=0.7))
        cx, cy = self.X(0.78), self.Y(0.2)
        if self.night:
            o.append(blob(circle_pts(cx, cy, 30, 16), s + 42, "#f3eee2", 1.2))
            o.append(blob(circle_pts(cx - 12, cy - 9, 25, 16), s + 43, PAPER, 1.2))
        else:
            o.append(blob(circle_pts(cx, cy, 44, 16), s + 42, self.spot, 1.5))
            for k in range(8):
                a = k * math.pi / 4 + 0.3
                o.append(ink([(cx + math.cos(a) * 54, cy + math.sin(a) * 54), (cx + math.cos(a) * 70, cy + math.sin(a) * 70)], 3, s + 60 + k, amp=0.6, color=self.spot))
        return "\n".join(o)

    def buildings(self):
        s = self.seed
        r = random.Random(s)
        o = []
        x = -20
        base = self.Y(0.86)
        while x < self.DW + 40:
            w = r.uniform(90, 170)
            h = r.uniform(self.DH * 0.25, self.DH * 0.55)
            o.append(rect(x, base - h, x + w, base, s + int(x), "#e9e4d8", INK, 4.5))
            for wy in range(int(base - h + 28), int(base - 30), 44):
                for wx in range(int(x + 18), int(x + w - 30), 40):
                    lit = r.random() < (0.5 if self.night else 0.15)
                    o.append(rect(wx, wy, wx + 20, wy + 24, s + wx + wy, self.spot if lit else ("#3b4557" if self.night else "#d9e6ea"), INK, 2.5, 0.8))
            x += w + r.uniform(10, 40)
        o.append(ink([(0, base + 2), (self.DW, base)], 5, s + 90, amp=1.0, sharp=True))
        o.append(ink([(0, self.Y(0.955)), (self.DW, self.Y(0.955) - 2)], 4, s + 91, amp=1.2, sharp=True, dash="40 26", color=INK_SOFT))
        return "\n".join(o)

    def lamp(self, fx):
        x = self.X(fx)
        s = self.seed
        o = [ink([(x, self.Y(0.86)), (x + 2, self.Y(0.3))], 7, s + 95, amp=0.8, sharp=True),
             ink([(x + 2, self.Y(0.3)), (x + 40, self.Y(0.29))], 6, s + 96, amp=0.6, sharp=True),
             blob(circle_pts(x + 44, self.Y(0.31), 14, 12), s + 97, self.spot if self.night else "#e9e4d8", 1.0, outline=INK, w=4)]
        if self.night:
            o.append('<circle cx="%.1f" cy="%.1f" r="70" fill="%s" opacity="0.18"/>' % (x + 44, self.Y(0.31), self.spot))
        return "\n".join(o)

    def door(self, fx, fy=0.885, w=90, h=210):
        x, y = self.X(fx), self.Y(fy)
        s = self.seed + int(x)
        return rect(x - w / 2, y - h, x + w / 2, y, s, "#c9a978", INK, 5) + \
            '<circle cx="%.1f" cy="%.1f" r="5" fill="%s"/>' % (x + w * .3, y - h * .45, INK)

    def bed(self):
        s = self.seed
        x0, x1 = self.X(0.22), self.X(0.78)
        y = self.Y(0.55)
        self.seats.append(("bed", x0 + 250, x1 - 60, y + 6, 0.6))
        o = [rect(x0, y, x1, y + 160, s + 1, "#fffdf6", INK, 5),
             rect(x0 + 30, y - 24, x0 + 220, y + 36, s + 3, "#fffdf6", INK, 4.5),
             ink([(x0, y + 160), (x0 - 4, y + 250)], 6, s + 4, sharp=True), ink([(x1, y + 160), (x1 + 4, y + 250)], 6, s + 5, sharp=True),
             ink([(x0 - 20, y - 100), (x1 + 20, y - 104), (x1 + 24, y)], 6, s + 6, amp=1.2, sharp=True)]
        return "\n".join(o)

    def blanket(self):
        s = self.seed
        x0, x1 = self.X(0.42), self.X(0.78)
        y = self.Y(0.55)
        return rect(x0, y + 30, x1 + 2, y + 160, s + 2, "#7fb3b6", INK, 5)

    def rail(self):
        s = self.seed
        x0, x1, y = self.X(0.1), self.X(0.9), self.Y(0.22)
        o = [ink([(x0, y), (x1, y - 2)], 7, s + 1, amp=0.8, sharp=True)]
        r = random.Random(s)
        for k, cx in enumerate(np.linspace(x0 + 40, x1 - 40, 9)):
            col = ACCENTS[k % len(ACCENTS)]
            o.append(ink([(cx, y), (cx, y + 30)], 3, s + 10 + k, amp=0.5))
            o.append(blob([(cx - 34, y + 34), (cx + 34, y + 34), (cx + 40, y + 190 + r.uniform(-30, 30)), (cx - 40, y + 190 + r.uniform(-30, 30))],
                          s + 20 + k, col, 1.6, outline=INK, w=4, sharp=True))
        return "\n".join(o)

    def ringlight(self, fx):
        x, y = self.X(fx), self.Y(0.42)
        s = self.seed
        return (ink([(x, self.Y(0.885)), (x, y + 60)], 6, s + 1, amp=0.8, sharp=True)
                + ink(circle_pts(x, y, 64, 24), 12, s + 2, closed=True, amp=1.0, color="#fff6d5")
                + ink(circle_pts(x, y, 64, 24), 4, s + 3, closed=True, amp=1.0))

    def bench(self):
        s = self.seed
        x0, x1, y = self.X(0.35), self.X(0.95), self.Y(0.62)
        o = [rect(x0, y, x1, y + 24, s + 1, "#e9e4d8", INK, 5),
             ink([(x0 + 20, y + 24), (x0 + 24, self.Y(0.9))], 6, s + 2, sharp=True), ink([(x1 - 20, y + 24), (x1 - 24, self.Y(0.9))], 6, s + 3, sharp=True)]
        for k, (fx, col, hh) in enumerate([(0.45, "#7fb3b6", 70), (0.55, "#c85a7a", 50), (0.68, "#c9a227", 90)]):
            bx = self.X(fx)
            o.append(blob([(bx - 10, y - hh), (bx + 10, y - hh), (bx + 12, y - hh * .5), (bx + 28, y), (bx - 28, y), (bx - 12, y - hh * .5)], s + 10 + k, col, 1.2, outline=INK, w=4))
        return "\n".join(o)

    def rack(self):
        s = self.seed
        x, y = self.X(0.75), self.Y(0.885)
        o = [ink([(x - 90, y), (x - 90, y - 300)], 8, s + 1, sharp=True), ink([(x + 90, y), (x + 90, y - 300)], 8, s + 2, sharp=True),
             ink([(x - 100, y - 300), (x + 100, y - 302)], 8, s + 3, sharp=True),
             ink([(x - 150, y - 150), (x + 150, y - 152)], 9, s + 4, sharp=True)]
        for side in (-1, 1):
            o.append(rect(x + side * 150 - 14, y - 195, x + side * 150 + 14, y - 108, s + 5 + side, "#2b2a33", INK, 4))
        return "\n".join(o)

    def car(self, fx, fy=0.885):
        x, y = self.X(fx), self.Y(fy)
        s = self.seed
        o = [blob([(x - 170, y), (x - 170, y - 60), (x - 120, y - 66), (x - 80, y - 120), (x + 60, y - 120), (x + 110, y - 66), (x + 170, y - 60), (x + 170, y)],
                  s + 1, "#5b8db8", 1.8, outline=INK, w=5, sharp=True),
             blob([(x - 70, y - 66), (x - 60, y - 108), (x + 50, y - 108), (x + 90, y - 66)], s + 2, "#cfe6f2", 1.2, outline=INK, w=4, sharp=True)]
        for wx in (x - 105, x + 105):
            o.append(blob(circle_pts(wx, y - 4, 28, 16), s + 3, INK, 1.0))
            o.append(blob(circle_pts(wx, y - 4, 12, 12), s + 4, "#e9e4d8", 0.6))
        return "\n".join(o)

    def cave(self):
        s = self.seed
        return blob([(0, 0), (self.DW, 0), (self.DW, self.Y(0.3)), (self.X(0.8), self.Y(0.45)), (self.X(0.6), self.Y(0.25)), (self.X(0.4), self.Y(0.5)),
                     (self.X(0.2), self.Y(0.3)), (0, self.Y(0.45))], s + 1, "#5a5560", 3.0, outline=INK, w=6) + \
            blob([(0, self.Y(0.55)), (self.X(0.1), self.Y(0.8)), (0, self.DH)], s + 2, "#5a5560", 3.0, outline=INK, w=6)

    def plant(self, fx):
        x, y = self.X(fx), self.Y(0.885)
        s = self.seed
        o = [rect(x - 28, y - 60, x + 28, y, s + 1, "#c4653f", INK, 4.5)]
        for k, a in enumerate((-1.9, -1.4, -1.1, -2.2, -1.65)):
            o.append(taper((x, y - 60), (x + math.cos(a) * 110, y - 60 + math.sin(a) * 110), 22, 3, s + 5 + k, "#4c9a5a"))
        return "\n".join(o)


ROOMS = {}          # name -> fn(R, t, left) -> svg; filled by inkline_rooms.py
ALIASES = {"livingroom": "living", "home": "living", "lounge": "living", "bedroom": "bed", "corridor": "hallway",
           "outside": "street", "city": "street", "wardrobe": "closet", "hill": "field", "diagram": "explain"}


def room_svg(name, DW, DH, seed, night, tint=None, t=0.0, cast_x=()):
    """The room behind the people. Unknown places get a plain room and one warning.

    `cast_x` is where the people stand, 0..1 across; the furniture goes on
    the other side so nobody stands inside a desk."""
    R = Room(DW, DH, seed, night)
    n = ALIASES.get((name or "").lower(), (name or "").lower())
    if n in ("card", "black", "explain"):
        return "", R
    left = bool(cast_x) and sum(cast_x) / len(cast_x) > 0.5     # cast is right -> furniture left
    if not ROOMS:
        import inkline_rooms  # noqa: F401  (registers itself)
    fn = ROOMS.get(n)
    if fn is None:
        warn("room:" + n, "no drawing for scene %r yet - plain room" % n)
        return "\n".join([R.window(0.6 if not R.P else 0.2, 0.1, 0.9 if not R.P else 0.8, 0.42 if not R.P else 0.3), R.floor()]), R
    return fn(R, t, left), R


def room(*names):
    """Register a room drawer: @room("living", "lounge")."""
    def deco(fn):
        for nm in names:
            ROOMS[nm] = fn
        return fn
    return deco


# ============================================================== paper + post
def paper_mult(w, h):
    key = (w, h)
    if key not in _PAPER:
        def layer(scale, seed):
            rr = np.random.default_rng(seed)
            sm = rr.random((h // scale + 1, w // scale + 1)).astype(np.float32)
            return np.asarray(Image.fromarray((sm * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)).astype(np.float32) / 255
        g = 0.55 * layer(1, 1) + 0.3 * layer(3, 2) + 0.15 * layer(24, 3)
        grain = 1 - (0.04 if VIVID else 0.075) * (g - 0.5) * 2
        yy, xx = np.mgrid[0:h, 0:w]
        d = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.45) / (h / 2)) ** 2
        vig = 1 - (0.08 if VIVID else 0.16) * np.clip((np.sqrt(d) - 0.55) / 0.55, 0, 1) ** 1.6
        _PAPER[key] = ((grain * vig)[..., None] * np.array([1.0, 0.985, 0.955], np.float32)).astype(np.float32)
    return _PAPER[key]


_SKIA = {}


def _typeface():
    import skia
    if "tf" not in _SKIA:
        tf = None
        for f in fonts():
            if "patrickhand" in os.path.basename(f).lower():
                tf = skia.Typeface.MakeFromFile(f)
        if tf is None:
            for f in fonts():
                tf = tf or skia.Typeface.MakeFromFile(f)
        _SKIA["tf"] = tf or skia.Typeface()
    return _SKIA["tf"]


def _color(hexs, opacity=1.0):
    import skia
    h = hexs.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return skia.Color4f(r / 255.0, g / 255.0, b / 255.0, opacity)


_PLATES = {}
_PLATE_NOW = [None]       # the plate of the frame being built, for rasterise
PLATE_DIR = os.environ.get("VM_PLATES") or os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "plates")


def _cover(src, DW, DH):
    """scale to fill the design frame, crop the middle. A picture painted (or
    upscaled) bigger than the frame is KEPT at up to twice the frame, so a
    camera push into it stays sharp; im.info["k"] says how many picture
    pixels there are per design pixel (1 or 2)."""
    k = 2 if (src.width >= DW * 2 and src.height >= DH * 2) else 1
    W, H = DW * k, DH * k
    sc = max(W / float(src.width), H / float(src.height))
    src = src.resize((max(1, int(round(src.width * sc))), max(1, int(round(src.height * sc)))), Image.LANCZOS)
    x0, y0 = (src.width - W) // 2, (src.height - H) // 2
    out = src.crop((x0, y0, x0 + W, y0 + H))
    out.info["k"] = k
    return out


def _clip_frames(name):
    """plates\<name>.mp4 (a clip animated in AI Cartoon Lab) as a list of PIL frames,
    read once with ffmpeg into plates\_frames\<name>\; None if there is no clip."""
    for ext in (".mp4", ".webm", ".mov"):
        fp = os.path.join(PLATE_DIR, name + ext)
        if os.path.exists(fp):
            break
    else:
        return None
    cache = os.path.join(PLATE_DIR, "_frames", name)
    stamp = os.path.join(cache, "source.txt")
    want = "%s %d" % (os.path.basename(fp), int(os.path.getmtime(fp)))
    if not (os.path.exists(stamp) and open(stamp).read().strip() == want):
        import shutil, subprocess
        shutil.rmtree(cache, ignore_errors=True)
        os.makedirs(cache, exist_ok=True)
        ff = shutil.which("ffmpeg") or "ffmpeg"
        r = subprocess.run([ff, "-y", "-hide_banner", "-loglevel", "error", "-i", fp, "-vf", "fps=12",
                            os.path.join(cache, "%04d.png")], capture_output=True, text=True)
        if r.returncode != 0:
            warn("plate:" + name, "could not read plates\\%s - the still picture is used instead" % os.path.basename(fp))
            return None
        open(stamp, "w").write(want)
    files = sorted(f for f in os.listdir(cache) if f.endswith(".png"))
    if not files:
        return None
    return [Image.open(os.path.join(cache, f)).convert("RGB") for f in files]


def plate_image(name, DW, DH, t=None, dur=None):
    """plates\<name>.png (or .jpg/.webp), sized to the design frame; None if missing (with one warning).
    If plates\<name>.mp4 exists too, the plate MOVES: the clip (a few seconds from AI Cartoon Lab's
    AI video, or its camera animation) plays forward then back for the whole line, at 12 pictures a
    second, and the frame for time t of the beat is returned."""
    if t is not None:
        ckey = ("clip", name, DW, DH)
        if ckey not in _PLATES:
            fr = _clip_frames(name)
            _PLATES[ckey] = [_cover(f, DW, DH) for f in fr] if fr else None
        frames = _PLATES[ckey]
        if frames:
            n = len(frames)
            k = int((t * (dur or 1.0)) * 12.0)          # 12 pictures a second
            cyc = max(1, 2 * n - 2)
            k %= cyc
            if k >= n:
                k = cyc - k                             # and back again: no jump at the loop
            return frames[k]
    key = (name, DW, DH)
    if key in _PLATES:
        return _PLATES[key]
    im = None
    sub = os.environ.get("VM_PLATE_SUB") or ""          # PLATES: <folder> in the script
    dirs = ([os.path.join(PLATE_DIR, sub)] if sub else []) + [PLATE_DIR]
    for d in dirs:
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            fp = os.path.join(d, name + ext)
            if os.path.exists(fp):
                im = _cover(Image.open(fp).convert("RGB"), DW, DH)
                break
        if im is not None:
            break
    if im is None:
        warn("plate:" + name, "no picture plates\\%s.png - the drawn room is used instead" % name)
    _PLATES[key] = im
    return im


def rasterise(svg, w, h, vb=None, over=None, over_vb=None, plate=None):
    """SVG -> paper-textured RGB image. Skia when it is there (10 ms a frame),
    resvg otherwise (slower, but complete). Text is drawn by hand on top,
    because skia's SVG module has no fonts; resvg gets it inside the SVG.
    `over` is a second document in screen space (cards, icons, labels) that
    the camera never crops."""
    texts, _TEXTS[:] = list(_TEXTS), []
    try:
        import skia
    except ImportError:
        skia = None
    if skia is None:
        import resvg_py
        if plate is not None:
            import base64
            buf = io.BytesIO(); plate.save(buf, "PNG")
            _k = float(plate.info.get("k", 1))
            el = ('<image x="0" y="0" width="%.1f" height="%.1f" preserveAspectRatio="none" href="data:image/png;base64,%s"/>'
                  % (plate.width / _k, plate.height / _k, base64.b64encode(buf.getvalue()).decode()))
            svg = svg.replace(">", ">" + el, 1)
        if over:
            svg = svg.replace("</svg>", '<svg x="0" y="0" width="%.1f" height="%.1f" viewBox="0 0 %.1f %.1f">%s</svg></svg>'
                              % (vb[2], vb[3], over_vb[0], over_vb[1], over) if vb else over + "</svg>")
        for (x, y, s, size, color, anchor, opacity, tf, layer) in texts:
            el = ('<text x="%.1f" y="%.1f" font-family="%s" font-size="%d" fill="%s" text-anchor="%s" opacity="%.2f">%s</text>'
                  % (x, y, HAND, size, color, anchor, opacity, s.replace("&", "&amp;").replace("<", "&lt;")))
            if tf:
                el = '<g transform="translate(%.1f %.1f) scale(%.3f) translate(%.1f %.1f)">%s</g>' % (tf[0], tf[1], tf[2], -tf[0], -tf[1], el)
            svg = svg.replace("</svg>", el + "</svg>")
        png = bytes(resvg_py.svg_to_bytes(svg_string=svg, font_files=fonts(), skip_system_fonts=True, width=w, height=h))
        arr = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(np.float32)
        return _finish(Image.fromarray(np.clip(arr * paper_mult(w, h), 0, 255).astype(np.uint8)))
    key = (w, h)
    if key not in _SKIA:
        _SKIA[key] = skia.Surface(w, h)
    surface = _SKIA[key]
    dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(svg.encode("utf-8"), True))
    dom.setContainerSize(skia.Size(w, h))
    dom2 = None
    if over:
        osvg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %.1f %.1f">%s</svg>' % (w, h, over_vb[0], over_vb[1], over)
        dom2 = skia.SVGDOM.MakeFromStream(skia.MemoryStream(osvg.encode("utf-8"), True))
        dom2.setContainerSize(skia.Size(w, h))

    def draw_texts(canvas, which, box):
        sc = w / float(box[2])
        canvas.save()
        canvas.scale(sc, sc)
        canvas.translate(-box[0], -box[1])
        tf_face = _typeface()
        for (x, y, s, size, color, anchor, opacity, tf, layer) in texts:
            if layer != which:
                continue
            canvas.save()
            if tf:
                canvas.translate(tf[0], tf[1])
                canvas.scale(tf[2], tf[2])
                canvas.translate(-tf[0], -tf[1])
            font = skia.Font(tf_face, float(size))
            paint = skia.Paint(AntiAlias=True, Color4f=_color(color, opacity))
            tw = font.measureText(s)
            x0 = x - tw / 2 if anchor == "middle" else (x - tw if anchor == "end" else x)
            canvas.drawString(s, x0, y, font, paint)
            canvas.restore()
        canvas.restore()

    with surface as canvas:
        canvas.clear(skia.Color4f(0.953, 0.933, 0.886, 1.0))
        if plate is not None and vb:
            # the painted picture, under everything, in the camera's space
            canvas.save()
            sc = w / float(vb[2])
            canvas.scale(sc, sc)
            canvas.translate(-vb[0], -vb[1])
            _k = float(plate.info.get("k", 1))
            if _k != 1:
                canvas.scale(1.0 / _k, 1.0 / _k)      # a 2x plate drawn at design size: the detail is in the zoom
            pim = skia.Image.fromarray(np.ascontiguousarray(np.asarray(plate.convert("RGBA"))), skia.kRGBA_8888_ColorType)
            try:
                canvas.drawImage(pim, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
            except Exception:
                canvas.drawImage(pim, 0, 0)
            canvas.restore()
        dom.render(canvas)
        if texts and vb:
            draw_texts(canvas, "scene", vb)
        if dom2 is not None:
            dom2.render(canvas)
            if texts:
                draw_texts(canvas, "over", (0, 0, over_vb[0], over_vb[1]))
    arr = surface.toarray()                    # BGRA
    rgb = arr[..., :3][..., ::-1].astype(np.float32)
    return _finish(Image.fromarray(np.clip(rgb * paper_mult(w, h), 0, 255).astype(np.uint8)))


def _finish(im):
    """The colour lift of COLOUR: vivid, after the paper: more saturation, a
    touch more contrast. The ink stays ink."""
    if not VIVID:
        return im
    from PIL import ImageEnhance
    im = ImageEnhance.Color(im).enhance(1.35)
    return ImageEnhance.Contrast(im).enhance(1.06)


# ============================================================== the beat
_CHARS = {}


def character_for(name):
    """One consistent look per name, from the CAST line when there is one."""
    key = str(name).lower()
    if key in _CHARS:
        return _CHARS[key]
    Hm = H()
    entry = Hm.CAST.get(key) or {}
    rng = random.Random(zlib.crc32(key.encode()))
    import inkline_wardrobe as W
    shirt = entry.get("shirt")
    if isinstance(shirt, (int, float)) and not isinstance(shirt, bool):
        accent = W.SHIRT_ACCENT.get(int(shirt), ACCENTS[int(shirt) % len(ACCENTS)])
    else:
        # nobody said: a different colour for each name, in CAST order, so
        # two people in a scene never wear the same shirt by accident
        names = list(Hm.CAST.keys()) if Hm.CAST else []
        accent = ACCENTS[names.index(key) % len(ACCENTS)] if key in names else ACCENTS[rng.randrange(len(ACCENTS))]
    hair = entry.get("hair") if isinstance(entry.get("hair"), str) else rng.choice(["tuft", "tuft", "bob", "bun", "long", "curly", "ponytail"])
    skin_i = entry.get("skin")
    skin = W.SKINS[int(skin_i) % len(W.SKINS)] if isinstance(skin_i, (int, float)) and not isinstance(skin_i, bool) else PAPER_LIGHT
    hc = entry.get("haircol")
    haircol = W.HAIRCOLS[int(hc) % len(W.HAIRCOLS)] if isinstance(hc, (int, float)) and not isinstance(hc, bool) else INK
    c = Character(key, accent, hair or "tuft", skin, bool(entry.get("glasses")), bool(entry.get("beard")), bool(entry.get("hat")),
                  body=str(entry.get("body") or "stick"), height=entry.get("height") or 1.0, build=str(entry.get("build") or "normal"),
                  haircol=haircol, moustache=bool(entry.get("moustache")), garb=W.garb_of(entry))
    _CHARS[key] = c
    return c


def crowd_svg(n, DW, DH, seed, cast_x):
    """A background crowd: small, faint, standing well behind the cast."""
    r = random.Random(seed // 6)
    o = []
    gy = DH * 0.62
    for i in range(min(n, 24)):
        x = DW * (0.05 + 0.9 * r.random())
        if any(abs(x - DW * cx) < DW * 0.09 for cx in cast_x):
            continue
        s = 0.42 + 0.1 * r.random()
        col = ACCENTS[r.randrange(len(ACCENTS))]
        hy = gy - 282 * s
        o.append('<g opacity="0.55">')
        o.append(ink([(x - 3, gy - 118 * s), (x - 24 * s, gy)], 4 * s, seed + i, amp=0.8))
        o.append(ink([(x + 3, gy - 118 * s), (x + 24 * s, gy)], 4 * s, seed + i + 1, amp=0.8))
        o.append(blob([(x - 24 * s, gy - 226 * s), (x + 24 * s, gy - 226 * s), (x + 20 * s, gy - 114 * s), (x - 20 * s, gy - 114 * s)], seed + i, col, 1.2, outline=INK, w=3.5 * s))
        o.append(blob(circle_pts(x, hy, 48 * s, 16), seed + i + 2, PAPER_LIGHT, 1.2, outline=INK, w=4 * s))
        o.append("</g>")
    return "\n".join(o)


def blink_at(t, seed):
    r = random.Random(seed)
    tt = r.uniform(0.8, 2.0)
    while tt < t - 0.3:
        tt += r.uniform(2.2, 4.5)
    return 1.0 if 0 <= t - tt < 3 / float(H().FPS) else 0.0


def _needs_fallback(b):
    return bool(b.get("visual") or b.get("synfig") or b.get("anim"))


def _fallback(b, dur, gi, t0, _at):
    """The sketch engine draws this beat; said once per kind of thing."""
    Hm = H()
    kind = next(k for k in ("visual", "synfig", "anim") if b.get(k))
    warn("fb:" + kind, "%s beats are not drawn in inkline yet - using the sketch engine for them" % kind)
    w, h = Hm.OW, Hm.OH
    Hm.set_theme("sketch")
    try:
        Hm.set_format(w, h, 2)
        return Hm._render_beat(b, dur, gi, t0, _at)
    finally:
        Hm.set_theme(NAME)
        Hm.set_format(w, h, 2)


def camera(b, t, dur, DW, DH, chars_xy, head_y, focus=None, focus_is_person=True, follow=False, body=False):
    """viewBox for this frame: shot size, camera move, handheld drift."""
    Hm = H()
    shot = (Hm.shot_at(b, t, dur)[0] if dur else b.get("shot")) or "wide"
    mv = str(b.get("move") or "still")
    if follow and shot in ("wide", "far", "fit"):
        shot = "mid"                  # somebody is in the air: stay with them
    if body and shot in ("close", "mid"):
        shot = "wide"                 # somebody is doing something with their whole body,
                                      # on the ground, with the prints, the fire, the animal:
                                      # a mid shot cut the point of the action out of the frame
    u = min(1.0, t)
    if b.get("_punch") and dur and t >= 0.64 and shot != "close" and chars_xy and focus:
        # a question or a shout: cut to the face for the last third
        shot, mv, u = "close", "push", (t - 0.64) / 0.36
    zoom = {"wide": 1.0, "far": 0.82, "fit": 1.0, "mid": 1.55, "close": 2.3, "detail": 2.1}.get(shot, 1.0)
    if mv == "push":
        zoom *= 1 + 0.12 * ease(u)
    elif mv == "pull":
        zoom *= 1.12 - 0.12 * ease(u)
    elif mv == "drift":
        pass                                  # drift is stillness in ink: nothing slides
    w, h = DW / zoom, DH / zoom
    if chars_xy and shot in ("mid", "close") and len(chars_xy) > 1 and not focus_is_person:
        # nobody on screen is talking: frame the whole group instead of the gap between them
        spread = max(p[0] for p in chars_xy) - min(p[0] for p in chars_xy)
        zoom = min(zoom, max(1.0, DW * 0.78 / (spread + 380)))
        w, h = DW / zoom, DH / zoom
    if chars_xy:
        cx = focus[0] if focus else sum(p[0] for p in chars_xy) / len(chars_xy)
        cy = head_y if shot == "close" else (head_y + 60 if shot == "mid" else (focus[1] if (shot == "detail" and focus) else DH / 2))
    else:
        cx, cy = DW / 2, DH / 2
    if shot not in ("mid", "close", "detail"):
        cx, cy = DW / 2, DH / 2
    x, y = cx - w / 2, cy - h / 2
    pan = {"left": -1, "right": 1, "sweep": 1}.get(mv, 0)
    x += pan * DW * 0.06 * (ease(u) - 0.5) * 2
    if mv in ("up", "down"):
        y += (1 if mv == "down" else -1) * DH * 0.05 * (ease(u) - 0.5) * 2
    if mv == "hit":
        zoom_hit = 1 + 0.25 * max(0, 1 - u * 6)
        w2, h2 = w / zoom_hit, h / zoom_hit
        x += (w - w2) / 2
        y += (h - h2) / 2
        w, h = w2, h2
    # no handheld sway: a background that moves while nobody walks reads as
    # the background moving, which is worse than a still frame
    if w <= DW:
        x = max(0, min(DW - w, x))
    if h <= DH:
        y = max(0, min(DH - h, y))
    return (x, y, w, h)


_SCENE = {}
OUTDOORS = {"steppe", "coldsteppe", "steppedusk", "riverbank", "field", "park", "beach", "farm", "snow", "mountain", "creek",
            "campsite", "village", "square", "marketsquare", "playground", "suburb", "street", "driveway", "highway", "rooftop", "track",
            "frozenfalls", "frostfair", "chicago", "orangegrove", "drifts", "timessquare", "venice", "colosseum", "paris", "snowdunes",
            "redsquare", "tokyo", "harbour", "openocean", "hilltop", "waterfront", "port"}


def scene_seed(b):
    """One fixed seed (and one fixed cast layout) for a whole scene.

    The room is drawn from a random generator, so its seed decides where the
    mountains, rocks, clouds and tree are.  It used to take the frame's boil
    seed, which changes every two frames: the whole landscape was re-rolled
    twelve times a second and read as "the mountains never stop moving".
    Now a run of beats in the same place shares the seed of its first beat,
    and the room stands still until the location changes."""
    key = b.get("id")
    if key in _SCENE:
        return _SCENE[key]
    Hm = H()
    first = b
    beats = getattr(Hm, "BEATS", None) or []
    i = next((k for k, x in enumerate(beats) if x is b or (key is not None and x.get("id") == key)), None)
    if i is not None:
        while i > 0 and beats[i - 1].get("bg") == b.get("bg") and not beats[i - 1].get("diagram") and not beats[i - 1].get("chart"):
            i -= 1
        first = beats[i]
    seed = zlib.crc32(("%s|%s" % (b.get("bg"), first.get("id"))).encode()) % 100000
    cast_x = [c[1] / 1280.0 for c in (first.get("chars") or [])]
    _SCENE[key] = (seed, cast_x)
    return _SCENE[key]


def frame_svg(b, t, dur, idx, DW, DH, prev_state):
    """One frame of one beat, as an SVG document."""
    Hm = H()
    seed = idx // 2 + zlib.crc32(str(b.get("id")).encode()) % 1000   # the cast's ink boils
    rseed, scene_cast = scene_seed(b)                                  # the room does not
    night = bool(b.get("night")) or (b.get("look") == "night")
    bg = str(b.get("bg") or "living")
    plate = plate_image(str(b["plate"]), DW, DH, t, dur) if b.get("plate") else None
    _PLATE_NOW[0] = plate
    body = ['<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (-DW, -DH, DW * 3, DH * 3, PAPER)]
    if plate is not None:
        # the painted picture is drawn by the rasteriser under this document;
        # the paper stays only outside the picture (the camera never sees it)
        body = ['<path fill-rule="evenodd" fill="%s" d="M%d %d h%d v%d h%d z M0 0 h%d v%d h%d z"/>' % (PAPER, -DW, -DH, DW * 3, DH * 3, -DW * 3, DW, DH, -DW)]
        if b.get("diagram") or b.get("chart") or b.get("list"):
            # a sequence over a painting: the picture stays as the place it is
            # about, under a wash of paper so the ink and the labels still read
            body.append('<rect width="%d" height="%d" fill="%s" opacity="0.72"/>' % (DW, DH, PAPER))
    tint = b.get("tint")
    dark = bg == "black" or (bg == "card" and tint and (0.3 * tint[0] + 0.59 * tint[1] + 0.11 * tint[2]) < 110)
    ink_c = PAPER_LIGHT if dark else INK
    soft_c = "#d8d2c4" if dark else INK_SOFT
    if bg in ("card", "black") and tint:
        body.append('<rect width="%d" height="%d" fill="rgb(%d,%d,%d)" opacity="0.55"/>' % (DW, DH, tint[0], tint[1], tint[2]))
    elif bg == "black":
        body.append('<rect width="%d" height="%d" fill="#2b2a33" opacity="0.92"/>' % (DW, DH))
    if b.get("diagram") or b.get("chart"):
        room, R = "", Room(DW, DH, rseed, night)
    elif plate is not None:
        # the room is the painting; only its ground line and hearth are kept
        room, R = "", Room(DW, DH, rseed, night)
        room_svg(bg, DW, DH, rseed, night, tint, t * dur, scene_cast)
    else:
        room, R = room_svg(bg, DW, DH, rseed, night, tint, t * dur, scene_cast)
        if VIVID and bg in OUTDOORS:
            body.append(sky_svg(DW, DH, night, bg in ("steppedusk", "sunset")))
        room = vivid_fills(room)
    body.append(room)
    if b.get("crowd"):
        body.append(crowd_svg(int(b["crowd"]), DW, DH, rseed, scene_cast))
    if night and bg not in ("card", "black"):
        body.append('<rect width="%d" height="%d" fill="#3b4557" opacity="0.18"/>' % (DW, DH))

    # ---- the world reacting (staging.py decided what; inkline_acting draws it)
    import inkline_acting as ACT
    secs = t * dur
    gt = idx / float(Hm.FPS)                     # a clock that runs across beats
    gy = DH * (0.885 if DW > DH else 0.83)
    effects = []
    if not (b.get("diagram") or b.get("chart") or bg in ("card", "black")):
        for w in (b.get("world") or []):
            name, cue, strength = (list(w) + [None, 1.0])[:3]
            start = Hm.cue_seconds(b.get("id"), b.get("line"), cue, dur) if (cue and dur and b.get("line")) else 0.0
            start = min(start, dur * 0.55)       # a cue on the last word still gets seen
            if not dur or secs >= start:
                effects.append((str(name), float(strength or 1.0), secs - start))
    dirn = -1 if any(e[0] == "return" for e in effects) else 1
    near = None
    if b.get("chars") and not b.get("nochars"):
        c0 = b["chars"][0]
        x0 = DW * (c0[1] / 1280.0) if DW > DH else DW * (0.5 + (c0[1] - 640) / 640.0 * Hm.x_spread_for(len(b["chars"])))
        _shot0 = (Hm.shot_at(b, t, dur)[0] if dur else b.get("shot")) or "wide"
        near = (x0, -1 if x0 > DW * 0.55 and len(b["chars"]) == 1 else 1, _shot0)
    anchored = any(str((v or [""])[0]) in ("firedrill",) for v in (b.get("actions") or {}).values())
    if effects:
        body.append(ACT.world_back(effects, DW, DH, gy, gt, rseed + 300, near, skip=("ember",) if anchored else ()))
    contact = None                    # where a tool meets the work, for the ember and for [shot] detail
    detail = None
    wrot, wdx, wdy = ACT.world_transform(effects, DW, DH, gt) if effects else (0.0, 0.0, 0.0)

    # ---- the cast
    chars = [] if b.get("nochars") else (b.get("chars") or [])
    n = len(chars)
    fit = 1.0 if n <= 2 else (0.8 if n <= 4 else 0.66)
    sc = (DH / 720.0) * 1.12 * float(b.get("scale", 1.0)) * fit
    speaker = str(b.get("speaker") or "")
    acts = b.get("actions") or {}
    xy, head_y = [], gy - 282 * sc
    heads = {}
    holds = b.get("holds") or {}
    gazes = b.get("gazes") or {}
    order = [i for i in range(n) if i % 2] + [i for i in range(n) if not i % 2]

    def design_x(x):
        return DW * (x / 1280.0) if DW > DH else DW * (0.5 + (x - 640) / 640.0 * Hm.x_spread_for(n))

    xs = {str(c[0]).lower(): design_x(c[1]) for c in chars}
    spk_x = xs.get(speaker.lower())
    act_focus = None                 # a body in the air is what the shot is about
    act_wide = False                 # an action of the whole body: no close-ups
    for i in order:
        nm, x, pn, ex = chars[i][0], chars[i][1], chars[i][2], chars[i][3]
        key = str(nm).lower()
        c = character_for(nm)
        sck = sc * c.k                  # this person's own size (height, child)
        cx = design_x(x)
        pkey = POSE_MAP.get(str(pn).lower())
        if pkey is None:
            warn("pose:" + str(pn), "pose %r is not drawn in inkline yet - standing" % pn)
            pkey = "stand"
        target = POSES[pkey]
        for rc in (b.get("react") or []):
            if str(rc[0]).lower() == key and len(rc) >= 3:
                at = Hm.cue_seconds(b.get("id"), b.get("line"), rc[3], dur) if (len(rc) > 3 and rc[3]) else dur * 0.5
                if dur and secs >= at:
                    rp = POSE_MAP.get(str(rc[1]).lower())
                    if rp:
                        kk = overshoot(min(1, (secs - at) / 0.4))
                        target = mix_pose(target, POSES[rp], kk)
                    if rc[2]:
                        ex = rc[2]
        prev = prev_state.get(key)
        # arriving from the last beat: settle into the new pose, and WALK to a
        # new mark instead of teleporting
        walk = None
        if prev and dur:
            px_prev = design_x(prev[1])
            dist = cx - px_prev
            if abs(dist) > 30 * sc:
                wdur = min(0.8 * dur, 0.35 + abs(dist) / (420 * sc))
                if secs < wdur:
                    u = ease(secs / wdur)
                    cx = px_prev + dist * u
                    walk = (secs * 2.2) % 1.0
            k = overshoot(min(1, secs / 0.45))
            p = mix_pose(prev[0], target, k)
        else:
            p = dict(target)
        going = 0.0
        if str(pn).lower() in ("rush", "run"):
            walk = (secs * 2.6) % 1.0
            p["run"] = 1.0
            going = 230.0
        elif str(pn).lower() in ("sneak", "wade"):
            walk = (secs * 1.1) % 1.0
            going = 55.0
        # facing: alone, face the centre; in company, face the speaker or the group
        gz = str(gazes.get(key) or "").lower()
        if gz == "left":
            flip = True
        elif gz == "right" or gz == "camera":
            flip = False
        elif n == 1:
            flip = cx > DW * 0.55
        elif spk_x is not None and key != speaker.lower():
            flip = spk_x < cx
        else:
            mid = sum(xs.values()) / len(xs)
            flip = cx > mid + 1
        if str(pn).lower() in ("turntoside", "backpose"):
            flip = not flip
        if going and dur and walk is not None and not (prev and abs(cx - design_x(prev[1])) > 30 * sc):
            # legs that cycle on the spot look like a treadmill: cover ground,
            # facing the way they go, and stop short of the edge of the paper.
            # Only in a wide shot - in a mid or close shot the camera would
            # have to follow, and a background sliding behind somebody whose
            # feet you cannot see reads as the background moving. And once
            # they reach the edge they STOP: feet, bob, everything.
            shot_now = (Hm.shot_at(b, t, dur)[0] if dur else b.get("shot")) or "wide"
            if shot_now in ("wide", "far", "fit"):
                d = -1 if flip else 1
                lo, hi = DW * 0.12, DW * 0.88
                nx = cx + d * going * sc * secs
                if nx < lo or nx > hi:
                    cx = max(lo, min(hi, nx))
                    walk = None                    # arrived: stand
                    p = dict(target)
                else:
                    cx = nx
            else:
                walk = None
                p = dict(target)
        fkey = EXPR_MAP.get(str(ex).lower())
        if fkey is None:
            warn("expr:" + str(ex), "mood %r is not drawn in inkline yet - neutral" % ex)
            fkey = "neutral"
        f = dict(FACES[fkey])
        if gz in ("down", "phone"):
            f["gaze"] = (2, 3)
        elif gz == "up":
            f["gaze"] = (0, -3)
        elif gz == "away":
            f["gaze"] = (-3, 0)
        elif key != speaker.lower() and spk_x is not None:
            f["gaze"] = (2.5, 0)             # the listener looks at whoever is talking
        talking = speaker == str(nm) and bool(b.get("line"))
        mouth = Hm.mouth_open(b.get("id"), secs) if talking else 0.0
        breath = math.sin(secs * 2.6 + i) * 0.5 + 0.5
        blink = blink_at(secs, zlib.crc32(key.encode()) + int(b.get("id") or 0))
        nod = mouth * (0.5 + 0.5 * math.sin(secs * 5.0)) if talking else 0.0
        hold = None
        hk = str(holds.get(key) or (b.get("carry") or {}).get(key) or (Hm.CAST.get(key) or {}).get("held") or "").lower()
        if hk in ("crate", "package"):
            hk = "box"
        if (not hk or hk == "none") and str(pn).lower() in ("phone", "scroll", "texting", "showphone", "shockphone", "selfie", "film", "typing"):
            hk = "phone"
        elif (not hk or hk == "none") and str(pn).lower() == "gaming":
            hk = "controller"
        elif (not hk or hk == "none") and str(pn).lower() == "coffee":
            hk = "mug"
        if hk and hk != "none":
            fn = HOLDS.get(hk)
            if fn:
                hold = lambda hx, hy, s_, sd, sx_, fn=fn: fn(hx, hy, 0.9 * s_, sd, sx_)
            else:
                warn("hold:" + hk, "held object %r is not drawn in inkline yet" % hk)
        # a long prop in a close-up crosses the face: keep it out of the shot
        if hold and hk in ("spear", "javelin", "lance", "shoebox", "box", "laptop"):
            _shot_now = (Hm.shot_at(b, t, dur)[0] if dur else b.get("shot")) or "wide"
            if _shot_now == "close":
                hold = None
        # ---- what they are DOING for this line (inkline_acting)
        A = None
        ae = acts.get(key)
        if ae and dur and str(ae[0]) not in ("", "off"):
            # [action, cue, action2, cue2, ...]: the latest one whose cue has been spoken
            pairs = [(str(ae[j]), ae[j + 1] if j + 1 < len(ae) else None) for j in range(0, len(ae), 2)]
            chosen, start = None, 0.0
            for j, (an, cue) in enumerate(pairs):
                st = Hm.cue_seconds(b.get("id"), b.get("line"), cue, dur) if (cue and b.get("line")) else 0.0
                st = min(st, dur * (0.55 if j == 0 else 0.8))
                if secs >= st and an not in ("", "off"):
                    chosen, start = an, st
            import staging as _stg
            if chosen in _stg.PAIR_ACTIONS:
                # a pair: the first on stage does one half, the rest the other
                # (eat/give, limp/help, knap/watch)
                one, rest_ = _stg.PAIR_ACTIONS[chosen]
                chosen = one if key == str(chars[0][0]).lower() else rest_
            if chosen:
                partner = next((xs[k2] for k2 in xs if k2 != key), None)
                A = ACT.action(chosen, secs - start, p, sck, DW, DH, gy, cx, rseed + 500 + i * 17, gt,
                               dirn, -1 if flip else 1, bg, partner, getattr(R, "hearth", None))
                ae = [chosen, None]
        if A:
            if A.get("hold_name") and not hold and HOLDS.get(A["hold_name"]):
                fn0 = HOLDS[A["hold_name"]]
                hold = lambda hx, hy, s_, sd, sx_, fn=fn0: fn(hx, hy, 0.9 * s_, sd, sx_)
            hold_left = None
            if A.get("hold_left") and HOLDS.get(A["hold_left"]):
                fnl = HOLDS[A["hold_left"]]
                hold_left = lambda hx, hy, s_, sd, sx_, fn=fnl: fn(hx, hy, 0.9 * s_, sd, sx_)
            if A.get("prop_rot") and hold:
                # the thing in the hand points where the action points it
                rot = A["prop_rot"]
                hold = lambda hx, hy, s_, sd, sx_, fn=hold, rot=rot: '<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (rot, hx, hy, fn(hx, hy, s_, sd, sx_))
            if A["free"] and hold:
                # the object leaves the hand the moment the body stops standing still
                body.append(ACT.drop(hold, cx + (-1 if flip else 1) * 40 * sc, gy - 200 * sc, secs - start, sc, seed + 5, -1 if flip else 1, dirn))
                hold = None
            p = A["pose"]
            if A["walk"] is not None:
                walk = A["walk"]
                p["run"] = A["run"]
            for fk, fv in A["face"].items():
                f[fk] = fv
            if A["flip"] is not None:
                flip = A["flip"]
            breath *= A["breath"]
            if A["pre"]:
                body.append(A["pre"])
            if A["shadow"]:
                body.append(shadow(cx + A["dx"], gy, 80, sc))
            _skin0 = c.skin
            if A.get("skin"):
                c.skin = A["skin"]           # the action changes the skin colour (pale, purple, green...)
            svg, hands_ = c.draw(cx, gy, sc, p, f, mouth, blink, breath, seed + i, flip, hold, walk, nod, hold_left)
            if A.get("after"):
                # the tool in front of the body, with the hands drawn again on it
                svg += A["after"](hands_, c.skin)
            c.skin = _skin0
            body.append(ACT.wrap(svg, cx, gy, sck, A, -1 if flip else 1))
            if A["post"]:
                body.append(A["post"])
            hx_, hy_ = ACT.transform_head(cx, gy, sck, A, -1 if flip else 1)
            xy.append((cx + A["dx"], gy))
            heads[key] = (hx_, hy_)
            if A.get("contact") and contact is None:
                contact = A["contact"]
            if A.get("focus") and detail is None:
                detail = A["focus"]
            if str(ae[0]) in ("tumble", "hang", "dragged", "slide", "cling", "float", "sink"):
                act_focus = (hx_, hy_)
            elif str(ae[0]) in _PLEASURE_WIDE:
                act_wide = True                  # the pleasure pack: props at the feet, keep it wide
            elif str(ae[0]) in ("thrust", "throw", "limp", "tend", "track", "fall", "crawl", "eat", "give", "gather", "carry", "enter", "help", "watch", "knap",
                                "drink", "sick", "firedrill", "dig", "fish", "sew", "huddle", "hurtsit", "dress", "wake"):
                act_wide = True                  # the body is the point: never a close-up
            continue
        seat = None
        if pkey == "sit":
            want = "bed" if str(pn).lower() in ("sitbed",) or bg in ("bed", "bedroom") else None
            for kind, x0, x1, sy, depth in R.seats:
                if want and kind != want:
                    continue
                if kind == "desk" and not (x0 - 200 <= cx <= x1 + 200):
                    continue
                seat = (kind, min(max(cx, x0), x1), sy, depth)
                break
        if pkey == "lie":
            if bg in ("bed", "bedroom") and R.seats:
                k0, x0, x1, sy, depth = R.seats[0]
                px, py = x1 - 40, sy + 40
                svg, _ = c.draw(px, py, sc * 1.05, p, f, mouth * 0.5, blink, breath, seed + i, flip)
                body.append('<g transform="rotate(-90 %.1f %.1f)">%s</g>' % (px, py, svg))
                xy.append((px - 200 * sc, py))
                heads[key] = (px - 282 * sck, py)
            else:
                px, py = cx + 120 * sc, gy - 20
                svg, _ = c.draw(px, py, sc, p, f, mouth * 0.5, blink, breath, seed + i, flip)
                body.append(shadow(cx, gy - 10, 150, sc))
                body.append('<g transform="rotate(-90 %.1f %.1f)">%s</g>' % (px, py, svg))
                xy.append((cx, gy - 40))
                heads[key] = (px - 282 * sck, py)
        elif pkey == "sit":
            if seat and seat[0] in ("sofa", "bed"):
                kind, scx, sy, depth = seat
                pp = dict(p)
                pp["ll"], pp["lk"], pp["rl"], pp["rk"] = 70, -75, 66, -70      # a deeper, lazier sit
                svg, _ = c.draw(scx, sy + 132 * sck, sc, pp, f, mouth, blink, breath, seed + i, flip, hold, None, nod)
                body.append(svg)
                xy.append((scx, sy + 132 * sck))
                heads[key] = (scx, sy + 132 * sck - 282 * sck)
            elif not seat and (ACT._outdoors(bg) or bg in ("cave", "shelterfire", "shelter", "campsite", "steppe", "coldsteppe", "steppedusk", "beach", "field")):
                # nowhere to sit: on the ground, cross-legged. The hips go
                # down to the ground line (the rig's feet point is 118 below
                # the hip, so the draw point is BELOW the floor) and the legs
                # fold flat in front - before this the hips hung 160 px up
                # and everybody sat in mid-air.
                pp = dict(p)
                pp["ll"], pp["lk"], pp["rl"], pp["rk"] = 88, -168, 80, -160
                pp["lean"] = pp.get("lean", 0) + 6
                body.append(shadow(cx, gy + 2, 120, sc))
                base_y = gy + (118 - 16) * sck
                svg, _ = c.draw(cx, base_y, sc, pp, f, mouth, blink, breath, seed + i, flip, hold, None, nod)
                body.append(svg)
                xy.append((cx, gy))
                heads[key] = (cx, base_y - 282 * sck)
            else:
                sy = seat[2] if seat else gy - 92 * sc
                scx = seat[1] if seat else cx
                # a chair, drawn so it can be SEEN: a seat high enough to clear
                # the caption bar, a back rest behind the body (not under it),
                # four legs. Before this the back was hidden by the torso and
                # the seat by the subtitles, and people sat in mid-air.
                d = -1 if flip else 1
                bx0, bx1 = scx - d * 74 * sc, scx - d * 46 * sc
                body.append(blob([(bx0, sy + 2 * sc), (bx1, sy + 2 * sc), (bx1 + d * 4 * sc, sy - 150 * sc), (bx0 + d * 2 * sc, sy - 154 * sc)],
                                 seed + 2, "#8a6a48", 1.5, outline=INK, w=4 * sc))
                body.append(blob([(scx - 74 * sc, sy - 4 * sc), (scx + 74 * sc, sy - 4 * sc), (scx + 70 * sc, sy + 20 * sc), (scx - 70 * sc, sy + 20 * sc)],
                                 seed + 3, "#a8845c", 1.5, outline=INK, w=4 * sc))
                for lx in (scx - 62 * sc, scx + 62 * sc):
                    body.append(ink([(lx, sy + 20 * sc), (lx, gy)], 6 * sc, seed + 4, amp=0.6, sharp=True, color="#8a6a48"))
                    body.append(ink([(lx, sy + 20 * sc), (lx, gy)], 3 * sc, seed + 5, amp=0.6, sharp=True))
                svg, _ = c.draw(scx, sy + 132 * sck, sc, p, f, mouth, blink, breath, seed + i, flip, hold, None, nod)
                body.append(svg)
                xy.append((scx, gy))
                heads[key] = (scx, sy + 132 * sck - 282 * sck)
        elif pkey == "kneel":
            # the folded legs sit at hip height in this rig, so the draw point
            # goes BELOW the ground line to bring the hips down to it. It used
            # to go 58 px up, which left every kneeling person a foot in the air.
            body.append(shadow(cx, gy, 110, sc))
            svg, _ = c.draw(cx, gy + 82 * sck, sc, p, f, mouth, blink, breath, seed + i, flip, hold, None, nod)
            body.append(svg)
            xy.append((cx, gy))
            heads[key] = (cx, gy + 82 * sck - 282 * sck)
        else:
            body.append(shadow(cx, gy, 90 if walk is None else 70, sc))
            svg, _ = c.draw(cx, gy, sc, p, f, mouth, blink, breath, seed + i, flip, hold, walk, nod)
            body.append(svg)
            xy.append((cx, gy))
            heads[key] = (cx, gy - 282 * sck)
    if bg in ("bed", "bedroom") and any(POSE_MAP.get(str(c[2]).lower()) == "lie" for c in chars):
        body.append(R.blanket())
    if effects and anchored and contact is not None:
        for name, s_, tb in effects:
            if name == "ember":
                body.append(ACT.ember_svg(contact[0], contact[1], tb, gt, rseed + 316, DH / 720.0, s_))
    if effects:
        body.append(ACT.world_front(effects, DW, DH, gy, gt, rseed + 400))
    if wrot or wdx or wdy:
        # the whole picture lurches; the paper behind it does not
        body.insert(1, '<g transform="translate(%.1f %.1f) rotate(%.2f %.1f %.1f)">' % (wdx, wdy, wrot, DW / 2, DH / 2))
        body.append('</g>')

    # ---- the camera, so overlays can be placed where the faces are not
    if heads:
        fx_ = heads.get(speaker.lower()) or (sum(h[0] for h in heads.values()) / len(heads), min(h[1] for h in heads.values()))
        head_y, focus = fx_[1], fx_
        focus_is_person = speaker.lower() in heads
    else:
        focus, focus_is_person = None, False
    if bg in ("card", "black") or b.get("diagram") or b.get("chart"):
        vb = (0.0, 0.0, float(DW), float(DH))
    else:
        if act_focus is not None:
            focus, focus_is_person, head_y = act_focus, True, act_focus[1]
        _shot_now = (Hm.shot_at(b, t, dur)[0] if dur else b.get("shot")) or "wide"
        if _shot_now == "detail" and detail is not None:
            focus, focus_is_person, act_wide = detail, True, False
        vb = camera(b, t, dur, DW, DH, xy, head_y, focus, focus_is_person, follow=act_focus is not None, body=act_wide)

    def to_screen(pt):
        return ((pt[0] - vb[0]) / vb[2] * DW, (pt[1] - vb[1]) / vb[3] * DH)

    faces = [to_screen(h) for h in heads.values()]

    def free_slot(cands, w, h):
        """The candidate box centre farthest from every face on screen -
        chosen on the shot's first frame and then KEPT, so it never flips
        from side to side as the person sways."""
        _k = (str(b.get("id")), tuple((round(c[0]), round(c[1])) for c in cands), round(w), round(h))
        if _k in _FREE_SLOT:
            return _FREE_SLOT[_k]
        best, score = cands[0], -1
        for cx_, cy_ in cands:
            dmin = min([math.hypot(cx_ - fx, cy_ - fy) - (w + h) / 4 for fx, fy in faces] + [9999])
            if dmin > score:
                best, score = (cx_, cy_), dmin
        _FREE_SLOT[_k] = best
        return best

    # ---- diagrams, charts, cards and icons, in this look
    import inkline_art as A
    over = []                      # screen space: the camera never crops these
    D = A.Canvas(DW, DH, rseed, night)      # a diagram's layout holds still, like the room
    D.beat, D.secs, D.dur = b, secs, dur
    if b.get("diagram"):
        fn = A.DIAGRAMS.get(str(b["diagram"]))
        if fn:
            body.append(fn(D, t, b.get("diagramlabel"), b.get("meter")))
        else:
            warn("diag:" + str(b["diagram"]), "diagram %r is not drawn in inkline yet" % b["diagram"])
    if b.get("chart"):
        fn = A.CHARTS.get(str(b["chart"]))
        if fn:
            body.append(fn(D, t, [tuple(x) for x in (b.get("chartitems") or [])], b.get("charttitle")))
        else:
            warn("chart:" + str(b["chart"]), "chart %r is not drawn in inkline yet" % b["chart"])
    _LAYER[0] = "over"
    if b.get("social"):
        sd = b["social"]
        fn = A.SOCIAL.get(str(sd.get("kind") or ""))
        if fn:
            shot_now = (Hm.shot_at(b, t, dur)[0] if dur else b.get("shot")) or "wide"
            over.append(fn(D, t * dur if dur else 1.0, sd, shot_now == "close"))
        else:
            warn("social:" + str(sd.get("kind")), "social card %r is not drawn in inkline yet" % sd.get("kind"))
    if b.get("icon"):
        fn = A.ICONS.get(str(b["icon"]))
        if fn:
            at = Hm.cue_seconds(b.get("id"), b.get("line"), b["iconat"], dur) if (b.get("iconat") and dur) else 0.25
            k = overshoot(min(1, max(0, (secs - at) / 0.4))) if dur else 1.0
            if k > 0:
                isz = min(DW, DH) * 0.16
                cands = [(DW * 0.76, DH * 0.36), (DW * 0.24, DH * 0.36), (DW * 0.5, DH * 0.22)] if DW > DH else [(DW * 0.5, DH * 0.22), (DW * 0.25, DH * 0.2), (DW * 0.75, DH * 0.2)]
                ix, iy = free_slot(cands, isz * 2, isz * 2)
                over.append('<g transform="translate(%.1f %.1f) scale(%.3f) translate(%.1f %.1f)">%s</g>'
                            % (ix, iy, k, -ix, -iy, fn(ix, iy, isz, seed + 77)))
        else:
            warn("icon:" + str(b["icon"]), "icon %r is not drawn in inkline yet" % b["icon"])

    # ---- what the script put on the picture
    top_right = free_slot([(DW * 0.78, DH * 0.2), (DW * 0.22, DH * 0.2), (DW * 0.5, DH * 0.14)] if DW > DH
                          else [(DW * 0.5, DH * 0.12), (DW * 0.5, DH * 0.3)], DW * 0.3, DH * 0.12)
    if b.get("title"):
        lines = b["title"] if isinstance(b["title"], (list, tuple)) else [str(b["title"])]
        size = int(min(DW, DH) * (0.13 if len(lines) <= 2 else 0.1))
        y0 = DH * 0.42 - (len(lines) - 1) * size * 0.6
        for i, ln in enumerate(lines):
            d = ease(min(1, (t * dur - 0.25 * i) / 0.6)) if dur else 1.0
            over.append(label(DW / 2, y0 + i * size * 1.2, ln, size, seed + i, RED if i == len(lines) - 1 and len(lines) > 1 else ink_c,
                              underline=(i == len(lines) - 1), draw=d))
    if b.get("label") or b.get("labeltext"):
        s = str(b.get("label") if isinstance(b.get("label"), str) else b.get("labeltext"))
        lscale = float(b.get("labeltext")) if isinstance(b.get("labeltext"), (int, float)) and not isinstance(b.get("labeltext"), bool) else 1.0
        at = Hm.cue_seconds(b.get("id"), b.get("line"), b["labelat"], dur) if (b.get("labelat") and dur and b.get("line")) else 0.0
        at = min(at, dur * 0.6) if dur else 0.0
        d = min(1, max(0, (t * dur - at - 0.35) / 0.6)) if dur else 1.0
        size = int((44 if len(s) <= 18 else 34) * lscale)
        with group_scale(top_right[0], top_right[1], overshoot(min(1, max(0.0, t * dur - at) / 0.4)) if dur else 1.0) as g:
            over.append(g + card(top_right[0], top_right[1], size * 0.5 * len(s) + 60, size * 2.1, seed + 5)
                        + label(top_right[0], top_right[1] + size * 0.35, s, size, seed + 6, draw=d) + '</g>')
    if b.get("list"):
        items = list(b["list"])
        title = b.get("listtitle")
        lx, ly = free_slot([(DW * 0.62, DH * 0.18), (DW * 0.3, DH * 0.18)] if DW > DH else [(DW * 0.5, DH * 0.1)], DW * 0.3, DH * 0.4)
        if title:
            over.append(label(lx, ly, title, 40, seed + 7, RED, anchor="middle"))
        for i, it in enumerate(items):
            show = ease(min(1, (t * dur - 0.4 - i * 0.45) / 0.3)) if dur else 1.0
            if show > 0:
                yy = ly + 58 + i * 50
                over.append(ink([(lx - 200, yy - 10), (lx - 180, yy + 4), (lx - 160, yy - 20)], 4, seed + 8 + i, amp=0.6, color=RED, opacity=show))
                over.append(text(lx - 140, yy, it, 34, ink_c, anchor="start", opacity=show))
    if b.get("endcard"):
        lines = b["endcard"] if isinstance(b["endcard"], (list, tuple)) else [str(b["endcard"])]
        big = str(lines[0])
        size = int(min(DW, DH) * (0.1 if len(big) < 22 else 0.07))
        over.append(label(DW / 2, DH * 0.3, big, size, seed + 6, ink_c, draw=ease(min(1, (t * dur - 0.3) / 0.7)) if dur else 1.0))
        for i, ln in enumerate(lines[1:]):
            over.append(text(DW / 2, DH * 0.3 + size * (1.1 + i * 0.8), ln, int(size * 0.45), soft_c))
    if b.get("note"):
        over.append(text(DW * 0.5, DH * 0.93, b["note"], 26, soft_c))
    _LAYER[0] = "scene"
    return "\n".join(body), vb, "\n".join(over)


GROUND_ACTIONS = ("sitsand", "lietable", "oxymask", "countdown", "intubated", "liebed", "wakebed", "blanketed", "shiverbed", "aware", "gripfail", "stillchest", "armdrop", "sitbed", "gown", "track", "tend", "gather", "knap", "watch", "eat", "give", "fall", "crawl", "cover", "brush", "teach", "feed", "help", "limp",
                  "drink", "firedrill", "dig", "sew", "huddle", "hurtsit", "dress", "treat", "wake", "scoop", "pickup", "burnfurniture", "lighttracks", "lieice")
GROUND_POSES = ("kneel", "sit", "lie", "sitforward", "collapse", "pray", "squat", "plank", "pushup")


def _on_the_ground(b):
    """True when somebody in this beat is down on the ground, so the caption
    goes to the top of the frame instead of across their body."""
    if b.get("diagram") or b.get("chart") or b.get("bg") in ("card", "black"):
        return False
    for v in (b.get("actions") or {}).values():
        if v and str(v[0]) in GROUND_ACTIONS:
            return True
    for c in (b.get("chars") or []):
        if len(c) > 2 and POSE_MAP.get(str(c[2]).lower()) in GROUND_POSES and b.get("bg") not in ("living", "office", "desk", "kitchen", "bed", "bedroom", "car", "sofa", "lab"):
            return True
    return False


def render_beat(b, dur, gi, t0=None, _at=None):
    """Same contract as horizontal._render_beat: a list of RGB frames."""
    Hm = H()
    if _needs_fallback(b):
        return _fallback(b, dur, gi, t0, _at)
    FPS = Hm.FPS
    nf = 1 if _at is not None else (Hm.beat_frames(t0, dur) if t0 is not None else max(1, int(dur * FPS)))
    OW, OH = Hm.OW, Hm.OH
    DW, DH = (1280, 720) if OW >= OH else (720, 1280)
    speaker, line = b.get("speaker"), b.get("line")
    # the poses the cast are arriving from, so a new pose settles instead of cutting
    prev_state = {}
    pb = Hm._prev_beat(b)
    if pb and pb.get("bg") == b.get("bg"):
        for c in pb.get("chars") or []:
            prev_state[str(c[0]).lower()] = (POSES[POSE_MAP.get(str(c[2]).lower(), "stand")], c[1])
    out = []
    for k in range(nf):
        t = _at if _at is not None else (min(1.0, (k / float(FPS)) / dur) if (t0 is not None and dur > 0) else k / max(1, nf - 1))
        idx = gi + k
        _LAYER[0] = "scene"
        _TEXTS[:] = []
        svg_body, vb, over = frame_svg(b, t, dur, idx, DW, DH, prev_state)
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%.1f %.1f %.1f %.1f">%s</svg>'
               % (OW, OH, vb[0], vb[1], vb[2], vb[3], svg_body))
        im = rasterise(svg, OW, OH, vb, over, (DW, DH), plate=_PLATE_NOW[0])
        # captions: the app's own, so on/pop/off/none behave exactly as documented
        cap = b.get("captions", Hm.CAPTIONS)
        Hm.CAPTION_TOP[0] = _on_the_ground(b)
        spoken_yet = (t * dur) >= Hm.CAPTION_LEAD
        if speaker and line and spoken_yet:
            if cap == "pop":
                Hm.pop_caption(im, line, t, dur, b.get("id"))
            elif cap != "none":
                if speaker == "narr":
                    if cap == "on":
                        Hm.caption(im, line)
                else:
                    sx = next((c[1] for c in (b.get("chars") or []) if str(c[0]) == speaker), None)
                    if sx is None:
                        bx = OW // 2
                    else:
                        fx = DW * (sx / 1280.0) if DW > DH else DW * (0.5 + (sx - 640) / 640.0 * Hm.x_spread_for(len(b.get("chars") or [])))
                        bx = int((fx - vb[0]) / vb[2] * OW)
                        bx = max(0, min(OW, bx))
                    Hm.bubble(im, line, bx)
        if b.get("fx"):
            import effects as _fx
            aim = None
            if b.get("chars"):
                sp = str(b.get("speaker") or "")
                ax = next((c[1] for c in b["chars"] if str(c[0]) == sp), sum(c[1] for c in b["chars"]) / len(b["chars"]))
                aim = ax / 1280.0
            im = _fx.apply(im, b["fx"], t, "%s" % b.get("id"), False, spot=b.get("fxat"), aim=aim)
        a = np.asarray(im).astype(np.int16)
        if b.get("shake") and k < nf * 0.6:
            r = random.Random(idx)
            a = np.roll(a, (r.randint(-7, 7), r.randint(-7, 7)), axis=(0, 1))
        out.append(np.clip(a, 0, 255).astype(np.uint8))
    Hm.CAPTION_TOP[0] = False
    tr = b.get("trans")
    if tr and tr != "cut" and _at is None and out:
        prev = Hm._prev_beat(b)
        if prev is not None:
            tn = min(len(out), max(1, int(round(Hm._tr.seconds(tr) * FPS))))
            pf = Hm.render_beat(prev, dur, max(0, gi - 1), None, _at=1.0)[0]
            sd = zlib.crc32(str(b.get("id", "")).encode())
            for k in range(tn):
                out[k] = Hm._tr.apply(pf, out[k], tr, (k + 1) / float(tn), sd)
    return out


def swatch(kind, name, px=132):
    """A small picture for the editor's pickers: a mood, a pose or a place."""
    S = px * 2
    seed = 7
    if kind == "scene":
        toks = str(name).lower().split()
        night = "night" in toks[1:]
        body = ['<rect width="1280" height="720" fill="%s"/>' % PAPER, room_svg(toks[0], 1280, 720, seed, night)[0]]
        if night:
            body.append('<rect width="1280" height="720" fill="#3b4557" opacity="0.18"/>')
        svg = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 1280 720">%s</svg>' % (S, int(S * 9 / 16), "\n".join(body))
        return rasterise(svg, S, int(S * 9 / 16), (0, 0, 1280, 720))
    if kind == "style":
        a = Character("ava", ACCENTS[1], "long", "#f1dcc0")
        m = Character("max", ACCENTS[0], "tuft", "#c9a07a")
        svg = a.draw(240, 690, 1.0, POSES["stand"], FACES["happy"], 0, 0, 0, seed)[0] + m.draw(480, 690, 1.05, POSES["explain"], FACES["neutral"], 0, 0, 0, seed + 1)[0]
        doc = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 720 720"><rect width="720" height="720" fill="%s"/>%s</svg>' % (S, S, PAPER, svg)
        return rasterise(doc, S, S, (0, 0, 720, 720))
    c = character_for("swatch")
    if kind == "mood":
        f = FACES[EXPR_MAP.get(str(name).lower(), "neutral")]
        svg, _ = c.draw(360, 990, 2.0, POSES["stand"], f, 0.0, 0.0, 0.0, seed)
        vb = "160 240 400 400"
    else:
        p = POSES[POSE_MAP.get(str(name).lower(), "stand")]
        svg, _ = c.draw(360, 660, 1.0, p, FACES["neutral"], 0.0, 0.0, 0.0, seed)
        vb = "60 300 600 600" if POSE_MAP.get(str(name).lower()) != "lie" else "0 300 720 720"
    doc = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="%s"><rect x="-500" y="-500" width="2000" height="2000" fill="%s"/>%s</svg>' % (S, S, vb, PAPER, svg)
    return rasterise(doc, S, S, tuple(float(v) for v in vb.split()))


def check():
    """Is a rasteriser installed? Called by the preflight."""
    try:
        import skia  # noqa: F401
        return True, ""
    except Exception:
        pass
    try:
        import resvg_py  # noqa: F401
        warn("slow", "skia-python is not installed; using resvg (about ten times slower per frame)")
        return True, ""
    except Exception:
        return False, "the inkline style needs skia-python: python -m pip install skia-python"


# ---- the pleasure pack: its sitting and lying actions keep the caption off the body
_PLEASURE_WIDE = frozenset()
try:
    import pack_pleasure as _PP
    GROUND_ACTIONS = tuple(GROUND_ACTIONS) + tuple(a for a in _PP.GROUND if a not in GROUND_ACTIONS)
    _PLEASURE_WIDE = frozenset(_PP.ACTIONS)
except ImportError:
    pass

_FREE_SLOT = {}     # (shot id, candidates, size) -> the spot picked on its first frame
# ---- ink still patch
