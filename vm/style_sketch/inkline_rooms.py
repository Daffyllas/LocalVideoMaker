# -*- coding: utf-8 -*-
"""Every place a script can name, drawn in the Inkline look.

A room is a function of (R, t, left) that returns SVG. R is an inkline.Room:
R.DW/R.DH (design size), R.X(f)/R.Y(f) (fractions to pixels), R.P (portrait),
R.seed, R.night, R.spot (the room's one spot colour), R.seats (append
("sofa"|"bed"|"desk", x0, x1, seat_y, depth) wherever someone could sit), and
the furniture helpers window/floor/picture/sofa/desk/horizon/buildings/lamp/
door/bed/rail/ringlight/bench/rack/car/cave/plant. `t` is seconds into the
beat, for anything that moves (fire, water). `left` is True when the cast
stands on the right, so big furniture should go on the left.

The rules of the look: paper stays mostly empty (three to six things, not
twenty), one spot colour per room, ink lines with `sharp=True` for anything
built by people and smooth for anything grown, and a floor line.
"""
import math
import random
from inkline import (room, ink, blob, rect, circle_pts, taper, INK, INK_SOFT, PAPER, PAPER_LIGHT, SHADOW, RED, ACCENTS)


@room("living")
def living(R, t, left):
    P = R.P
    if P:
        return "\n".join([R.window(0.1, 0.1, 0.5, 0.3), R.picture(0.75, 0.22), R.sofa(0.15, 0.85, 0.885, 120), R.floor()])
    if left:
        return "\n".join([R.window(0.68, 0.1, 0.93, 0.42), R.picture(0.38, 0.22), R.sofa(0.05, 0.5, 0.885, 120), R.floor()])
    return "\n".join([R.window(0.07, 0.1, 0.32, 0.42), R.picture(0.62, 0.22), R.sofa(0.5, 0.95, 0.885, 120), R.floor()])


def _deskroom(R, left, **kw):
    P = R.P
    o = [R.window(0.37 if not P else 0.12, 0.1, 0.63 if not P else 0.88, 0.44 if not P else 0.3)]
    dx0, dx1 = ((0.05, 0.5) if left else (0.5, 0.95)) if not P else (0.1, 0.9)
    o.append(R.desk(dx0, dx1, 0.65, **kw))
    return o


@room("desk", "studio")
def desk(R, t, left):
    return "\n".join(_deskroom(R, left) + [R.floor()])


@room("office")
def office(R, t, left):
    return "\n".join(_deskroom(R, left) + [R.plant(0.9 if not R.P else 0.88), R.floor()])


@room("creatorstudio")
def creatorstudio(R, t, left):
    return "\n".join(_deskroom(R, left) + [R.ringlight(0.88 if not R.P else 0.85), R.floor()])


@room("gamingroom")
def gamingroom(R, t, left):
    return "\n".join(_deskroom(R, left, monitor=True) + [R.floor()])


@room("lab")
def lab(R, t, left):
    """A research collection: drawers of specimens, a bench, a skull on it."""
    s = R.seed
    P = R.P
    o = [R.window(0.37 if not P else 0.12, 0.1, 0.63 if not P else 0.88, 0.44 if not P else 0.3), R.bench(), R.floor()]
    # a cabinet of drawers on the free side, one drawer open
    cx0, cx1 = (R.X(0.03), R.X(0.28)) if not P else (R.X(0.02), R.X(0.3))
    top, bot = R.Y(0.34), R.Y(0.885)
    o.append(rect(cx0, top, cx1, bot, s + 70, "#d9c7a6", INK, 5))
    n = 6
    for k in range(n):
        y0 = top + (bot - top) * k / n
        y1 = top + (bot - top) * (k + 1) / n
        o.append(ink([(cx0 + 2, y1), (cx1 - 2, y1)], 3, s + 71 + k, amp=0.6, color=INK_SOFT))
        o.append(ink([((cx0 + cx1) / 2 - 16, (y0 + y1) / 2), ((cx0 + cx1) / 2 + 16, (y0 + y1) / 2)], 5, s + 80 + k, amp=0.5))
    y0 = top + (bot - top) * 2 / n
    o.append(rect(cx0 + 6, y0 + 6, cx1 + 40, y0 + (bot - top) / n - 4, s + 90, "#e9e4d8", INK, 4))
    o.append(blob(circle_pts(cx1 + 8, y0 + 22, 14, 10, ry=9), s + 91, "#f3eee2", 1.0, outline=INK, w=3))
    # the skull on the bench
    bx, by = R.X(0.62), R.Y(0.62)
    o.append(blob(circle_pts(bx, by - 26, 24, 16, ry=22), s + 95, "#f3eee2", 1.4, outline=INK, w=4))
    o.append(blob([(bx - 14, by - 10), (bx + 14, by - 10), (bx + 10, by + 2), (bx - 10, by + 2)], s + 96, "#f3eee2", 1.0, outline=INK, w=3.5))
    for side in (-1, 1):
        o.append(blob(circle_pts(bx + side * 9, by - 28, 6, 8), s + 97 + side, INK, 0.4))
    return "\n".join(o)


@room("bed")
def bed(R, t, left):
    P = R.P
    return "\n".join([R.window(0.78 if not P else 0.55, 0.1, 0.96 if not P else 0.92, 0.4 if not P else 0.28), R.bed(), R.floor(0.92)])


@room("street")
def street(R, t, left):
    return "\n".join([R.buildings(), R.lamp(0.86 if not R.P else 0.8)])


@room("driveway", "parking")
def driveway(R, t, left):
    return "\n".join([R.buildings(), R.lamp(0.86 if not R.P else 0.8), R.car(0.28 if left else 0.72)])


@room("field", "park")
def field(R, t, left):
    return R.horizon(0.62, grass=True)


def _hills(R, y, col, seed, amp=40, n=5):
    """A far ridge of rolling hills along a horizon line."""
    pts = [(0, y)]
    r = random.Random(seed)
    for k in range(1, n + 1):
        pts.append((R.DW * k / n, y - r.uniform(0.2, 1.0) * amp))
    pts += [(R.DW, y + 4), (R.DW, y + 60), (0, y + 60)]
    return blob(pts, seed, col, 2.4, outline=INK, w=3.5)


def _mountains(R, y, col, seed, h=140):
    r = random.Random(seed)
    o = []
    x = -80
    while x < R.DW + 100:
        w = r.uniform(140, 260)
        hh = h * r.uniform(0.5, 1.0)
        o.append(blob([(x, y + 6), (x + w * 0.5, y - hh), (x + w, y + 6)], seed + int(x), col, 2.0, outline=INK, w=3.5, sharp=True))
        if hh > h * 0.75:
            o.append(blob([(x + w * 0.5, y - hh), (x + w * 0.62, y - hh * 0.72), (x + w * 0.5, y - hh * 0.66), (x + w * 0.38, y - hh * 0.72)], seed + int(x) + 1, "#fffdf6", 1.0))
        x += w * 0.7
    return "\n".join(o)


def _rocks(R, y, seed, n=4, col="#bdb5a4"):
    r = random.Random(seed)
    o = []
    for k in range(n):
        x = R.X(r.uniform(0.04, 0.96))
        yy = y + r.uniform(20, R.DH * 0.22)
        w = r.uniform(26, 60)
        o.append(blob(circle_pts(x, yy, w, 10, ry=w * 0.55), seed + 3 + k, col, 2.0, outline=INK, w=4))
        o.append(ink([(x - w * 0.4, yy - w * 0.1), (x + w * 0.1, yy - w * 0.35)], 2.5, seed + 30 + k, amp=0.5, color=INK_SOFT, opacity=0.6))
    return "\n".join(o)


def _clouds(R, seed, n=2, col="#fffdf6"):
    r = random.Random(seed)
    o = []
    for k in range(n):
        x, y = R.X(r.uniform(0.1, 0.6)), R.Y(r.uniform(0.08, 0.3))
        for j, (dx, rr) in enumerate(((0, 34), (36, 26), (-34, 24), (14, 20))):
            o.append(blob(circle_pts(x + dx, y - (6 if j == 0 else 0), rr, 12, ry=rr * 0.7), seed + 10 * k + j, col, 1.4, outline=INK, w=3, opacity=0.9))
    return "\n".join(o)


def _bare_tree(R, x, y, seed, h=150):
    o = [taper((x, y), (x + 4, y - h), 14, 5, seed, color="#6b5238")]
    r = random.Random(seed)
    for k in range(4):
        by = y - h * r.uniform(0.45, 0.9)
        side = -1 if k % 2 else 1
        o.append(taper((x + 2, by), (x + side * r.uniform(30, 60), by - r.uniform(20, 50)), 6, 2, seed + 1 + k, color="#6b5238"))
    return "\n".join(o)


@room("steppe")
def steppe(R, t, left):
    """Open grass to the horizon: a far ridge, mountains, a few rocks."""
    s = R.seed
    y = R.Y(0.62)
    o = [_sun(R, 0.78, 0.18), _clouds(R, s + 200),
         _mountains(R, y - 24, "#c8c9c0" if not R.night else "#5a6270", s + 300, 120),
         _hills(R, y - 6, "#c9d2ac" if not R.night else "#5e6a5c", s + 310, 36),
         R.horizon(0.62, grass=True).split("\n", 2)[0]]
    o = o[:-1] + [R.horizon(0.62, grass=True)]
    o.append(_rocks(R, y, s + 320, 3))
    if left:
        o.append(_bare_tree(R, R.X(0.9), y + 30, s + 330, 120))
    else:
        o.append(_bare_tree(R, R.X(0.08), y + 30, s + 330, 120))
    return "\n".join(o)


@room("coldsteppe")
def coldsteppe(R, t, left):
    """The same country in the ice age: snow, grey sky, bare trees, wind."""
    s = R.seed
    gy = 0.62
    y = R.Y(gy)
    o = [rect(0, 0, R.DW, y, s + 1, "#dfe3e8" if not R.night else "#3b4557", "none", 0),
         _sun(R, 0.78, 0.18) if not R.night else "",
         _mountains(R, y - 20, "#e9edf1" if not R.night else "#6d7684", s + 300, 150),
         _ground(R, gy, "#fbfbf8" if not R.night else "#aeb4bf")]
    r = random.Random(s)
    for k in range(8):
        gx, gy2 = R.X(r.uniform(0, 1)), R.Y(r.uniform(gy + 0.06, 0.92))
        o.append(ink([(gx - 8, gy2), (gx - 2, gy2 - 12)], 2.5, s + 50 + k, amp=0.5, color="#9aa08e", opacity=0.8))
    o.append(_bare_tree(R, R.X(0.9 if left else 0.1), y + 30, s + 330, 140))
    o.append(_rocks(R, y, s + 320, 2, "#c9ccd0"))
    for k in range(18):
        fx = r.random()
        x = R.X(fx) + 40 * math.sin(t * 1.4 + k) + t * 60
        yy = (r.random() * R.DH + t * 30 + k * 37) % R.DH
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.8"/>' % (x % (R.DW + 40) - 20, yy, 3 + 2 * (k % 3), "#fffdf6" if R.night else "#b7c3cc"))
    return "\n".join(o)


@room("steppedusk")
def steppedusk(R, t, left):
    s = R.seed
    y = R.Y(0.62)
    o = [rect(0, 0, R.DW, y, s + 1, "#f0c58f", "none", 0),
         rect(0, 0, R.DW, R.Y(0.28), s + 2, "#e8a06a", "none", 0),
         blob(circle_pts(R.X(0.72), y - 30, 52, 18), s + 42, "#e8703f", 1.5),
         _mountains(R, y - 24, "#7a6a72", s + 300, 120),
         _hills(R, y - 6, "#8c8a6a", s + 310, 36),
         _ground(R, 0.62, "#a9a284")]
    o.append(_bare_tree(R, R.X(0.9 if left else 0.1), y + 30, s + 330, 120))
    return "\n".join(o)


@room("mercury", "marsbare", "venus", "moon")
def barren(R, t, left):
    return R.horizon(0.62, grass=False)


@room("closet", "vanity")
def closet(R, t, left):
    return "\n".join([R.rail(), R.floor()])


@room("hallway")
def hallway(R, t, left):
    P = R.P
    return "\n".join([R.door(0.2 if not P else 0.25), R.door(0.5), R.door(0.8 if not P else 0.75), R.floor()])


@room("gym", "weightroom")
def gym(R, t, left):
    return "\n".join([R.rack(), R.floor()])


@room("carinterior")
def carinterior(R, t, left):
    return "\n".join([R.window(0.05, 0.08, 0.95, 0.5), rect(0, R.Y(0.55), R.DW, R.Y(0.62), R.seed + 3, "#2b2a33", INK, 5), R.floor(0.95)])


def _hearth(R, fx, fy, seed, lit, t):
    """A ring of stones; flames and smoke when lit, ash when not."""
    o = []
    r = random.Random(seed)
    for k in range(7):
        a = math.pi + k * math.pi / 6
        x, y = fx + math.cos(a) * 52, fy + math.sin(a) * 16 + 4
        o.append(blob(circle_pts(x, y, r.uniform(10, 15), 9, ry=8), seed + k, "#a8a196", 1.2, outline=INK, w=3.5))
    if lit:
        flick = 1 + 0.12 * math.sin(t * 9)
        o.append(blob([(fx - 34, fy), (fx + 34, fy), (fx + 18, fy - 60 * flick), (fx + 4, fy - 30), (fx - 8, fy - 82 * flick), (fx - 22, fy - 40)], seed + 20 + int(t * 6), "#e0563f", 3.0))
        o.append(blob([(fx - 18, fy), (fx + 18, fy), (fx + 7, fy - 34 * flick), (fx - 7, fy - 46 * flick)], seed + 27 + int(t * 6), "#f0c95c", 2.5))
        for k in range(3):
            ph = (t * 0.5 + k * 0.33) % 1.0
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (fx + 14 * math.sin(ph * 6 + k), fy - 90 - ph * 120, 8 + 14 * ph, "#c9c2b2", 0.35 * (1 - ph)))
    else:
        o.append(blob(circle_pts(fx, fy - 2, 30, 12, ry=9), seed + 30, "#6f6a70", 1.5))
        for k in range(3):
            o.append(ink([(fx - 20 + k * 16, fy - 4), (fx - 4 + k * 16, fy - 18)], 4, seed + 31 + k, amp=0.6, color="#3b3a44"))
    for k in range(3):
        o.append(blob(circle_pts(fx + r.uniform(-30, 30), fy + r.uniform(2, 10), 6, 8, ry=4), seed + 40 + k, "#3b3a44", 0.6))
    return "\n".join(o)


def _cave_wall(R, seed, dark=False):
    """The inside of a rock shelter: a ceiling, a back wall with texture."""
    s = seed
    col = "#4d4852" if dark else "#5a5560"
    o = [blob([(0, 0), (R.DW, 0), (R.DW, R.Y(0.3)), (R.X(0.8), R.Y(0.45)), (R.X(0.6), R.Y(0.25)), (R.X(0.4), R.Y(0.5)),
               (R.X(0.2), R.Y(0.3)), (0, R.Y(0.45))], s + 1, col, 3.0, outline=INK, w=6),
         blob([(0, R.Y(0.55)), (R.X(0.1), R.Y(0.8)), (0, R.DH)], s + 2, col, 3.0, outline=INK, w=6)]
    r = random.Random(s)
    for k in range(6):
        x, y = R.X(r.uniform(0.1, 0.9)), R.Y(r.uniform(0.2, 0.6))
        o.append(ink([(x, y), (x + r.uniform(20, 60), y + r.uniform(-8, 8))], 2.5, s + 10 + k, amp=0.8, color=INK_SOFT, opacity=0.35))
    for k in range(4):
        x = R.X(0.15 + k * 0.22)
        o.append(blob([(x - 14, R.Y(0.3) - 10), (x + 14, R.Y(0.3) - 10), (x + 2, R.Y(0.3) + 46)], s + 20 + k, col, 1.5, outline=INK, w=4))
    return "\n".join(o)


@room("cave")
def cave(R, t, left):
    """A shelter nobody lives in any more: a cold hearth, things left."""
    s = R.seed
    fy = R.Y(0.86)
    o = [_cave_wall(R, s, dark=True), R.floor(), _hearth(R, R.X(0.62 if left else 0.38), fy, s + 100, False, t)]
    hx = R.X(0.2 if left else 0.8)
    o.append(blob([(hx - 40, fy + 6), (hx + 40, fy + 2), (hx + 50, fy + 22), (hx - 46, fy + 24)], s + 60, "#b39a78", 1.8, outline=INK, w=4))
    o.append(blob([(hx + 60, fy + 8), (hx + 82, fy + 2), (hx + 90, fy + 12), (hx + 66, fy + 18)], s + 61, "#c9c2b2", 1.0, outline=INK, w=3.5, sharp=True))
    return "\n".join(o)


@room("shelterfire")
def shelterfire(R, t, left):
    """Home: a lit hearth, hides on the floor, a stone tool by the wall."""
    s = R.seed
    fy = R.Y(0.86)
    o = [_cave_wall(R, s), R.floor()]
    hx = R.X(0.18 if left else 0.82)
    o.append(blob([(hx - 60, fy + 4), (hx + 60, fy), (hx + 74, fy + 26), (hx - 70, fy + 28)], s + 60, "#b39a78", 2.2, outline=INK, w=4))
    o.append(blob([(hx - 30, fy + 10), (hx + 34, fy + 8), (hx + 40, fy + 22), (hx - 36, fy + 24)], s + 61, "#8f7455", 1.6, outline=INK, w=3.5))
    R.hearth = (R.X(0.7 if not left else 0.3), fy)
    o.append(_hearth(R, R.X(0.7 if not left else 0.3), fy, s + 100, True, t))
    return "\n".join(o)


@room("nightfire", "campfire")
def nightfire(R, t, left):
    """Open ground at night: stars, a fire ring, the light going only so far."""
    s = R.seed
    y = R.Y(0.62)
    o = [rect(0, 0, R.DW, R.DH, s + 1, "#2b2f3d", "none", 0)]
    r = random.Random(s)
    for k in range(40):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f3eee2" opacity="%.2f"/>' % (R.X(r.random()), R.Y(r.uniform(0.02, 0.5)), r.uniform(1, 2.5), 0.5 + 0.4 * math.sin(t * 2 + k)))
    o.append(_mountains(R, y - 24, "#3a4050", s + 300, 110))
    o.append(_ground(R, 0.62, "#3f4436"))
    fy = R.Y(0.86)
    fx = R.X(0.7 if not left else 0.3)
    R.hearth = (fx, fy)
    o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#f0a040" opacity="0.18"/>' % (fx, fy - 20, R.DW * 0.32, R.DH * 0.3))
    o.append(_hearth(R, fx, fy, s + 100, True, t))
    o.append(_rocks(R, y, s + 320, 2, "#4b4f45"))
    return "\n".join(o)


@room("bonehut", "mammothhut")
def bonehut(R, t, left):
    """Inside a hut of mammoth bones and hides: ribs arching over, hides
    lashed between them, a hearth in the middle."""
    s = R.seed
    o = [rect(0, 0, R.DW, R.DH, s + 1, "#6b5a4a", "none", 0)]
    cx, top = R.X(0.5), R.Y(0.08)
    # hides between the ribs
    o.append(blob([(0, R.Y(0.62)), (R.X(0.08), R.Y(0.3)), (R.X(0.3), top + 20), (cx, top), (R.X(0.7), top + 20), (R.X(0.92), R.Y(0.3)), (R.DW, R.Y(0.62))], s + 2, "#8d7357", 3.0, outline=INK, w=5))
    # ribs
    for k, fx in enumerate((0.1, 0.24, 0.38, 0.5, 0.62, 0.76, 0.9)):
        x0 = R.X(fx)
        pts = [(x0, R.Y(0.62)), (x0 + (cx - x0) * 0.25, R.Y(0.3)), (x0 + (cx - x0) * 0.7, top + 30)]
        o.append(ink(pts, 14, s + 10 + k, amp=1.2, color="#efe6d2"))
        o.append(ink(pts, 4, s + 20 + k, amp=1.0))
    # tusks at the entrance
    o.append(ink([(R.X(0.03), R.Y(0.9)), (R.X(0.08), R.Y(0.55)), (R.X(0.18), R.Y(0.4))], 12, s + 40, amp=0.8, color="#efe6d2"))
    o.append(ink([(R.X(0.03), R.Y(0.9)), (R.X(0.08), R.Y(0.55)), (R.X(0.18), R.Y(0.4))], 3.5, s + 41, amp=0.8))
    o.append(R.floor())
    fy = R.Y(0.86)
    hx = R.X(0.18 if left else 0.82)
    o.append(blob([(hx - 60, fy + 4), (hx + 60, fy), (hx + 74, fy + 26), (hx - 70, fy + 28)], s + 60, "#b39a78", 2.2, outline=INK, w=4))
    fx = R.X(0.7 if not left else 0.3)
    R.hearth = (fx, fy)
    o.append(_hearth(R, fx, fy, s + 100, True, t))
    return "\n".join(o)


@room("anatomy")
def anatomy(R, t, left):
    return R.floor()


# The rest of the places, in three files so several people could draw at once.
import inkline_rooms_1  # noqa: E402,F401
import inkline_rooms_2  # noqa: E402,F401
import inkline_rooms_3  # noqa: E402,F401
import inkline_rooms_4  # noqa: E402,F401  (the frozen landmarks)
import inkline_rooms_5  # noqa: E402,F401  (the coast)
from inkline_rooms_1 import _sun, _ground  # noqa: E402,F401  (the steppe rooms above use them)
