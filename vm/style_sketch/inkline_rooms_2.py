# -*- coding: utf-8 -*-
"""More places a script can name, drawn in the Inkline look (batch 2).

Same contract as inkline_rooms.py: a room is a function of (R, t, left) that
returns SVG, registered with @room("name"). R is an inkline.Room (R.X/R.Y take
fractions of the design size, R.P is portrait, R.night, R.spot is the one spot
colour, R.seats collects ("sofa"|"bed"|"desk", x0, x1, seat_y, depth)). `t` is
seconds for anything that moves; `left` is True when the cast stands on the
right, so big furniture goes on the left.

Rooms here: attic, beach, bus, campsite, castle, classroom, cottage,
deepforest, dungeon, farm, garage_forecourt, homegym, kitchen, mars, mountain,
rainforest, rivershack, server, siege, space, suburb, tavern, train, warcamp.

The look: warm empty paper, three to six confident ink shapes, one spot colour
(a second muted accent at most; at night R.spot is a dark blue so lamps and
fire use a fixed warm yellow), `sharp=True` for anything built by people and
smooth for anything grown, and a floor line the person stands on
(Y(0.885) landscape, Y(0.83) portrait).
"""
import math, random
from inkline import (room, ink, blob, rect, circle_pts, taper, INK, INK_SOFT, PAPER, PAPER_LIGHT, SHADOW, RED, ACCENTS)

WOOD, DARK, LIGHT, STONE, BULB, BARK = "#c9a978", "#2b2a33", "#e9e4d8", "#d5cfc0", "#f0c95c", "#8a6a4a"
WATER = lambda R: "#4a5f75" if R.night else "#8fb5c9"
GLASS = lambda R: "#3b4557" if R.night else "#d9e6ea"
GREEN = lambda R: "#2f5a3a" if R.night else "#4c9a5a"
BRICK = lambda R: "#6a2e2a" if R.night else "#b3493a"


def _l(a, b, t):
    return a + (b - a) * t


def _floor_f(R):
    """Where the person stands."""
    return 0.83 if R.P else 0.885


def _side(R, left, w=0.42):
    """x0, x1 fractions for a big piece of furniture, away from the cast.
    In portrait the cast is centred, so nothing goes past x=0.38."""
    if R.P:
        return 0.06, min(0.38, 0.06 + w * 1.1)
    return (0.05, 0.05 + w) if left else (0.95 - w, 0.95)


def _far(R, left, f=0.86):
    """x fraction on the far edge of the cast's own side, for a thin thing."""
    if R.P:
        return f
    return f if left else 1 - f


def _sun(R, fx=0.78, fy=0.2):
    """Sun by day, moon by night (same drawing as Room.horizon)."""
    cx, cy, s = R.X(fx), R.Y(fy), R.seed
    if R.night:
        return blob(circle_pts(cx, cy, 30, 16), s + 42, "#f3eee2", 1.2) + blob(circle_pts(cx - 12, cy - 9, 25, 16), s + 43, PAPER, 1.2)
    o = [blob(circle_pts(cx, cy, 44, 16), s + 42, R.spot, 1.5)]
    for k in range(8):
        a = k * math.pi / 4 + 0.3
        o.append(ink([(cx + math.cos(a) * 54, cy + math.sin(a) * 54), (cx + math.cos(a) * 70, cy + math.sin(a) * 70)], 3, s + 60 + k, amp=0.6, color=R.spot))
    return "\n".join(o)


def _ground(R, fy, color, line=True):
    """A flat band of ground from fy to the bottom of the paper."""
    y, s = R.Y(fy), R.seed
    o = [blob([(0, y), (R.DW, y), (R.DW, R.DH), (0, R.DH)], s + 40, color, 2.0, sharp=True)]
    if line:
        o.append(ink([(0, y), (R.DW, y - 3)], 4, s + 41, amp=1.0, sharp=True))
    return "\n".join(o)


def _fire(R, fx, fy, t, k=1.0):
    """A flame, warm yellow whatever the hour."""
    flick = 1 + 0.12 * math.sin(t * 9)
    s = R.seed + int(t * 6)
    return (blob([(fx - 40 * k, fy), (fx + 40 * k, fy), (fx + 20 * k, fy - 60 * k * flick), (fx + 4 * k, fy - 30 * k), (fx - 10 * k, fy - 80 * k * flick), (fx - 24 * k, fy - 40 * k)], s, RED, 3.0)
            + blob([(fx - 22 * k, fy), (fx + 22 * k, fy), (fx + 8 * k, fy - 34 * k * flick), (fx - 8 * k, fy - 44 * k * flick)], s + 7, BULB, 2.5))


def _tent(R, cx, base, w, h, col, seed):
    return (blob([(cx - w / 2, base), (cx + w / 2, base), (cx, base - h)], seed, col, 1.5, outline=INK, w=5, sharp=True)
            + blob([(cx - w * .14, base), (cx + w * .14, base), (cx, base - h * .55)], seed + 1, DARK, 1.2, sharp=True))


def _stars(R, t, n, y1=0.5, col="#f3eee2"):
    r = random.Random(R.seed)
    o = []
    for k in range(n):
        x, y = r.uniform(0, R.DW), r.uniform(0, R.Y(y1))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, 1.5 + (k % 3), col, 0.55 + 0.45 * math.sin(t * 2 + k)))
    return "\n".join(o)


# ------------------------------------------------------------------ indoors
@room("attic")
def attic(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    ry, ey = R.Y(0.04 if not P else 0.1), R.Y(0.48 if not P else 0.42)
    o = [ink([(-10, ey), (W * .5, ry), (W + 10, ey)], 7, s + 1, amp=1.0, sharp=True),
         ink([(W * .18, _l(ey, ry, 0.36)), (W * .82, _l(ey, ry, 0.36) + 2)], 5, s + 2, amp=0.8, color=INK_SOFT, sharp=True)]
    cx, cy = W * .5, _l(ey, ry, 0.5) + 30
    o.append(blob(circle_pts(cx, cy, 46, 18), s + 3, GLASS(R), 1.2, outline=INK, w=5))
    if R.night:
        o.append(blob(circle_pts(cx + 8, cy - 6, 16, 12), s + 4, "#f3eee2", 1.0) + blob(circle_pts(cx + 1, cy - 11, 14, 12), s + 5, GLASS(R), 1.0))
    else:
        o.append(blob(circle_pts(cx + 10, cy - 8, 18, 12), s + 4, R.spot, 1.2))
    o.append(ink([(cx - 46, cy), (cx + 46, cy)], 4, s + 6, amp=0.6, sharp=True))
    o.append(ink([(cx, cy - 46), (cx, cy + 46)], 4, s + 7, amp=0.6, sharp=True))
    bx0, bx1 = _side(R, left, 0.3)
    bx0, bx1 = R.X(bx0), R.X(bx1)
    for k, (fa, fb, h, lift) in enumerate(((0.0, 0.55, 90, 0), (0.58, 1.0, 70, 0), (0.12, 0.48, 70, 90))):
        x0, x1 = _l(bx0, bx1, fa), _l(bx0, bx1, fb)
        o.append(rect(x0, y - lift - h, x1, y - lift, s + 10 + k, WOOD, INK, 4.5))
        o.append(ink([((x0 + x1) / 2, y - lift - h), ((x0 + x1) / 2, y - lift)], 3, s + 20 + k, amp=0.5, color=INK_SOFT, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("bus")
def bus(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    x0, x1, y0, y1 = R.X(0.04), R.X(0.96), R.Y(0.1 if not P else 0.14), R.Y(0.42 if not P else 0.36)
    o = [rect(x0, y0, x1, y1, s + 1, GLASS(R), INK, 5),
         blob([(x0 + 10, y1 - 12), (_l(x0, x1, .2), y1 - 70), (_l(x0, x1, .45), y1 - 30), (_l(x0, x1, .7), y1 - 90), (x1 - 10, y1 - 40), (x1 - 10, y1 - 12)], s + 2, GREEN(R), 2.0)]
    n = 4 if not P else 3
    for k in range(1, n):
        mx = _l(x0, x1, k / n)
        o.append(ink([(mx, y0), (mx, y1)], 6, s + 3 + k, amp=0.6, sharp=True))
    o.append(ink([(x0, y0 - 30), (x1, y0 - 32)], 5, s + 8, amp=0.6, color=INK_SOFT, sharp=True))
    sx0, sx1 = _side(R, left, 0.4)
    sx0, sx1 = R.X(sx0), R.X(sx1)
    R.seats.append(("sofa", sx0 + 20, sx1 - 20, y - 70, 0.8))
    col = ACCENTS[7] if not R.night else "#3b4557"
    for k in range(2):
        cx = _l(sx0 + 60, sx1 - 70, k)
        o.append(rect(cx - 40, y - 190, cx + 40, y - 70, s + 10 + k, col, INK, 4.5))
        o.append(rect(cx - 50, y - 76, cx + 60, y - 46, s + 12 + k, col, INK, 4.5))
        o.append(ink([(cx - 40, y - 46), (cx - 40, y)], 5, s + 14 + k, sharp=True))
        o.append(ink([(cx + 50, y - 46), (cx + 50, y)], 5, s + 16 + k, sharp=True))
    px = sx0 - 26 if (left or P) else sx1 + 26
    o.append(ink([(px, y0 - 30), (px, y)], 4, s + 20, amp=0.4, color=INK_SOFT, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("castle")
def castle(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = []
    r = random.Random(s)
    for k in range(9 if not P else 8):
        sx, sy, sw = r.uniform(0, W), r.uniform(R.Y(0.05), R.Y(0.55)), r.uniform(60, 110)
        o.append(ink([(sx, sy), (sx + sw, sy + 2), (sx + sw - 4, sy + 40), (sx, sy + 38)], 3, s + 10 + k, closed=True, amp=1.0, color=INK_SOFT, opacity=0.3, sharp=True))
    ax0, ax1 = _side(R, left, 0.3)
    cx, w, h = R.X((ax0 + ax1) / 2), 130, 330 if not P else 300
    top = R.Y(0.14 if not P else 0.24)
    arc = [(cx + (w / 2) * math.cos(a), top + w / 2 - (w / 2) * math.sin(a)) for a in [math.pi - i * math.pi / 10 for i in range(11)]]
    o.append(blob([(cx - w / 2, top + h)] + arc + [(cx + w / 2, top + h)], s + 1, GLASS(R), 1.2, outline=INK, w=5.5, sharp=True))
    o.append(ink([(cx, top + w / 2), (cx, top + h)], 4, s + 2, amp=0.6, sharp=True))
    if not R.night:
        o.append(blob(circle_pts(cx + 20, top + 60, 24, 14), s + 3, R.spot, 1.2))
    bx, by = R.X(_far(R, left, 0.84)), R.Y(0.08)
    o.append(ink([(bx - 50, by), (bx + 50, by - 2)], 6, s + 4, amp=0.6, sharp=True))
    o.append(blob([(bx - 42, by + 4), (bx + 42, by + 4), (bx + 42, by + 180), (bx, by + 220), (bx - 42, by + 180)], s + 5, BRICK(R), 1.2, outline=INK, w=4.5, sharp=True))
    o.append(blob(circle_pts(bx, by + 100, 22, 12), s + 6, BULB, 1.0))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("classroom")
def classroom(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    x0, x1, y0, y1 = R.X(0.22 if not P else 0.08), R.X(0.78 if not P else 0.92), R.Y(0.1), R.Y(0.4 if not P else 0.32)
    o = [rect(x0, y0, x1, y1, s + 1, "#fffdf6", INK, 5), rect(x0, y1, x1, y1 + 14, s + 2, WOOD, INK, 3.5)]
    for k, (fb, fyy) in enumerate(((0.6, 0.28), (0.45, 0.5), (0.7, 0.72))):
        ly = _l(y0, y1, fyy)
        o.append(ink([(_l(x0, x1, 0.08), ly), (_l(x0, x1, fb), ly + 2)], 4, s + 5 + k, amp=1.2, color=ACCENTS[7]))
    cx, cy = R.X(0.9 if not P else 0.5), R.Y(0.16 if not P else 0.42)
    o.append(blob(circle_pts(cx, cy, 30, 16), s + 8, "#fffdf6", 1.0, outline=INK, w=4.5))
    o.append(ink([(cx, cy), (cx, cy - 18)], 3.5, s + 9, sharp=True))
    o.append(ink([(cx, cy), (cx + 12, cy + 8)], 3.5, s + 10, sharp=True))
    dx0, dx1 = _side(R, left, 0.42)
    dx0, dx1 = R.X(dx0), R.X(dx1)
    R.seats.append(("desk", dx0, dx1, y - 40, 0.0))
    for k in range(2):
        a, b = _l(dx0, dx1, k * 0.55), _l(dx0, dx1, k * 0.55 + 0.45)
        o.append(rect((a + b) / 2 - 24, y - 175, (a + b) / 2 + 24, y - 110, s + 16 + k, LIGHT, INK, 4))
        o.append(rect(a, y - 112, b, y - 92, s + 11 + k, WOOD, INK, 4.5))
        o.append(ink([(a + 12, y - 92), (a + 12, y)], 5, s + 13 + k, sharp=True))
        o.append(ink([(b - 12, y - 92), (b - 12, y)], 5, s + 15 + k, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("cottage")
def cottage(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    by = R.Y(0.08 if not P else 0.1)
    o = [rect(-10, by, W + 10, by + 26, s + 1, WOOD, INK, 4.5)]
    wx0, wx1, wy0, wy1 = ((0.66, 0.9) if left else (0.1, 0.34)) + ((0.18, 0.44) if not P else (0, 0))
    if P:
        wx0, wx1, wy0, wy1 = 0.56, 0.9, 0.2, 0.4
    o.append(R.window(wx0, wy0, wx1, wy1))
    cw = R.X(wx1 - wx0) * 0.16
    for fx in (wx0, wx1):
        x = R.X(fx)
        o.append(blob([(x - cw * .5, R.Y(wy0) - 12), (x + cw * .5, R.Y(wy0) - 12), (x + cw * .8, R.Y(wy1) + 16), (x - cw * .8, R.Y(wy1) + 16)], s + 2 + int(x), BRICK(R), 1.4, outline=INK, w=4, sharp=True))
    fx0, fx1 = _side(R, left, 0.3)
    fx0, fx1 = R.X(fx0), R.X(fx1)
    fw = min(fx1 - fx0, 260)
    fx0, fx1 = (fx0, fx0 + fw) if (left or P) else (fx1 - fw, fx1)
    top = y - 250
    o.append(rect(fx0, top, fx1, y, s + 5, STONE, INK, 5.5))
    o.append(rect(fx0 - 16, top - 16, fx1 + 16, top + 10, s + 6, WOOD, INK, 4.5))
    o.append(rect(fx0 + 40, top + 60, fx1 - 40, y, s + 7, DARK, INK, 4))
    o.append(_fire(R, (fx0 + fx1) / 2, y - 10, t, 0.9))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("dungeon")
def dungeon(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = [rect(-10, -10, W + 10, R.Y(0.08), s + 1, "#5a5560", INK, 5)]
    r = random.Random(s)
    for k in range(8):
        sx, sy, sw = r.uniform(0, W), r.uniform(R.Y(0.12), R.Y(0.6)), r.uniform(60, 110)
        o.append(ink([(sx, sy), (sx + sw, sy + 2), (sx + sw - 4, sy + 40), (sx, sy + 38)], 3, s + 10 + k, closed=True, amp=1.0, color=INK_SOFT, opacity=0.3, sharp=True))
    wx, wy = R.X(_far(R, left, 0.82) if not P else 0.5), R.Y(0.2)
    o.append(rect(wx - 50, wy - 40, wx + 50, wy + 40, s + 20, "#3b4557" if R.night else "#9fb0bc", INK, 5))
    for k in range(3):
        o.append(ink([(wx - 30 + k * 30, wy - 40), (wx - 30 + k * 30, wy + 40)], 5, s + 21 + k, amp=0.4, sharp=True))
    cx0, cx1 = _side(R, left, 0.26)
    for k, fx in enumerate((cx0 + 0.05, cx1 - 0.05)):
        x = R.X(fx) + 10 * k
        o.append(ink([(x, R.Y(0.08)), (x + 6, y - 130)], 5, s + 30 + k, amp=1.5, dash="10 8"))
        o.append(ink(circle_pts(x + 6, y - 110, 20, 12), 5, s + 32 + k, closed=True, amp=0.8))
    tx, ty = R.X((cx1 + 0.1) if (left or P) else (cx0 - 0.1)), R.Y(0.36 if not P else 0.4)
    o.append(ink([(tx - 14, ty + 30), (tx, ty), (tx + 14, ty + 30)], 5, s + 40, amp=0.5, sharp=True))
    o.append(taper((tx, ty + 10), (tx, ty - 40), 14, 10, s + 41, BARK))
    o.append('<circle cx="%.1f" cy="%.1f" r="60" fill="%s" opacity="0.18"/>' % (tx, ty - 60, BULB))
    o.append(_fire(R, tx, ty - 36, t, 0.45))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("homegym")
def homegym(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    o = [R.window(0.6 if left else 0.08, 0.1, 0.92 if left else 0.4, 0.42) if not P else R.window(0.5, 0.08, 0.92, 0.32)]
    bx0, bx1 = _side(R, left, 0.34)
    bx0, bx1 = R.X(bx0), R.X(bx1)
    bw = min(bx1 - bx0, 300)
    bx0, bx1 = (bx0, bx0 + bw) if (left or P) else (bx1 - bw, bx1)
    R.seats.append(("sofa", bx0 + 20, bx1 - 20, y - 96, 0.2))
    o.append(rect(bx0, y - 110, bx1, y - 82, s + 1, DARK, INK, 5))
    for k, x in enumerate((bx0 + 30, bx1 - 30)):
        o.append(ink([(x, y - 82), (x, y)], 6, s + 2 + k, sharp=True))
    o.append(ink([(bx0 + 30, y - 40), (bx1 - 30, y - 40)], 5, s + 4, amp=0.6, sharp=True))
    dx = R.X(_far(R, left, 0.9) if not P else 0.9)
    for k, (dxx, dyy) in enumerate(((dx - 46, y - 14), (dx + 46, y - 14))):
        o.append(rect(dxx - 8, dyy - 28, dxx + 8, dyy + 14, s + 10 + k, DARK, INK, 4))
    o.append(ink([(dx - 40, y - 14), (dx + 40, y - 14)], 7, s + 12, amp=0.4, sharp=True))
    mx = (bx0 + bx1) / 2 if not P else R.X(0.24)
    my = y - 150 if not P else y - 160
    o.append(blob(circle_pts(mx, y - 18, 30, 16, ry=14), s + 20, R.spot, 1.2, outline=INK, w=4, sharp=True))
    o.append(ink([(mx - 14, y - 26), (mx, y - 52), (mx + 14, y - 26)], 5, s + 21, amp=0.6))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("kitchen")
def kitchen(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    cx0, cx1 = _side(R, left, 0.46)
    cx0, cx1 = R.X(cx0), R.X(cx1)
    top = y - 150
    o = [rect(cx0, top, cx1, y, s + 1, LIGHT, INK, 5), rect(cx0 - 12, top - 16, cx1 + 12, top + 4, s + 2, WOOD, INK, 4.5)]
    n = 3 if not P else 2
    for k in range(1, n):
        mx = _l(cx0, cx1, k / n)
        o.append(ink([(mx, top + 4), (mx, y)], 4, s + 3 + k, amp=0.6, color=INK_SOFT, sharp=True))
    for k in range(n):
        hx = _l(cx0, cx1, (k + 0.5) / n)
        o.append(ink([(hx - 16, top + 40), (hx + 16, top + 40)], 5, s + 6 + k, amp=0.4, sharp=True))
    sx = _l(cx0, cx1, 0.5 if not P else 0.5)
    o.append(rect(sx - 60, top - 26, sx + 60, top - 14, s + 10, GLASS(R), INK, 4))
    o.append(ink([(sx, top - 26), (sx, top - 66), (sx + 28, top - 66), (sx + 28, top - 50)], 5, s + 11, amp=0.6, sharp=True))
    uy0, uy1 = R.Y(0.1 if not P else 0.12), R.Y(0.34 if not P else 0.3)
    o.append(rect(cx0, uy0, cx1, uy1, s + 12, LIGHT, INK, 5))
    for k in range(1, n):
        mx = _l(cx0, cx1, k / n)
        o.append(ink([(mx, uy0), (mx, uy1)], 4, s + 13 + k, amp=0.6, color=INK_SOFT, sharp=True))
    wx = R.X(_far(R, left, 0.8) if not P else 0.8)
    if not P:
        o.append(R.window(wx / R.DW - 0.13, 0.1, wx / R.DW + 0.13, 0.4))
    px = R.X(_far(R, left, 0.86) if not P else 0.86)
    o.append(rect(px - 40, y - 70, px + 40, y, s + 30, R.spot if not R.night else "#3b4557", INK, 5))
    o.append(ink([(px - 44, y - 68), (px + 44, y - 68)], 5, s + 31, amp=0.4, sharp=True))
    o.append(ink([(px - 14, y - 96), (px + 14, y - 96), (px + 14, y - 70), (px - 14, y - 70)], 4, s + 32, closed=True, amp=0.5, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("server")
def server(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    o = [rect(-10, -10, R.DW + 10, R.Y(0.08), s + 1, DARK, INK, 5)]
    rx0, rx1 = _side(R, left, 0.44)
    rx0, rx1 = R.X(rx0), R.X(rx1)
    n = 3 if not P else 2
    top = R.Y(0.2 if not P else 0.3)
    r = random.Random(s)
    for k in range(n):
        x0, x1 = _l(rx0, rx1, (k + 0.04) / n), _l(rx0, rx1, (k + 0.96) / n)
        o.append(rect(x0, top, x1, y, s + 2 + k, "#5a5560", INK, 5))
        for j in range(6):
            ly = _l(top, y, (j + 0.9) / 6.8)
            o.append(ink([(x0 + 10, ly), (x1 - 10, ly)], 3, s + 10 + j + 6 * k, amp=0.5, color=INK_SOFT, sharp=True))
            on = (int(t * 3 + j * 1.7 + k * 2.3) + r.randint(0, 2)) % 3 != 0
            o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (x1 - 22, ly - 10, GREEN(R) if on else RED))
    lx = R.X(_far(R, left, 0.85) if not P else 0.85)
    o.append(ink([(lx - 60, R.Y(0.08)), (lx - 60, R.Y(0.14)), (lx + 60, R.Y(0.14)), (lx + 60, R.Y(0.08))], 4, s + 40, amp=0.5, sharp=True))
    o.append(rect(lx - 70, R.Y(0.14), lx + 70, R.Y(0.16), s + 41, BULB, INK, 3))
    o.append('<rect x="%.1f" y="%.1f" width="140" height="200" fill="%s" opacity="0.12"/>' % (lx - 70, R.Y(0.16), BULB))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("tavern")
def tavern(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    by = R.Y(0.1 if not P else 0.12)
    o = [rect(-10, by, W + 10, by + 30, s + 1, BARK, INK, 4.5)]
    for fx in (0.3, 0.7) if not P else (0.5,):
        o.append(rect(R.X(fx) - 14, by + 30, R.X(fx) + 14, by + 60, s + 2 + int(fx * 10), BARK, INK, 4))
    bx0, bx1 = _side(R, left, 0.44)
    bx0, bx1 = R.X(bx0), R.X(bx1)
    R.seats.append(("desk", bx0, bx1, y - 100, 0.0))
    o.append(rect(bx0, y - 120, bx1, y - 96, s + 5, WOOD, INK, 5))
    o.append(rect(bx0 + 12, y - 96, bx1 - 12, y, s + 6, BARK, INK, 5))
    for k in range(2):
        kx = _l(bx0 + 40, bx1 - 40, k)
        o.append(blob([(kx - 22, y - 122), (kx + 22, y - 122), (kx + 18, y - 168), (kx - 18, y - 168)], s + 10 + k, WOOD, 1.2, outline=INK, w=4, sharp=True))
        o.append(ink([(kx - 22, y - 138), (kx + 22, y - 138)], 3.5, s + 12 + k, amp=0.4, sharp=True))
    mx = (bx0 + bx1) / 2
    o.append(rect(mx - 16, y - 150, mx + 16, y - 122, s + 14, LIGHT, INK, 4))
    o.append(blob([(mx - 14, y - 150), (mx + 14, y - 150), (mx + 10, y - 162), (mx - 10, y - 162)], s + 15, "#fffdf6", 1.0))
    cx, cy = R.X(_far(R, left, 0.82) if not P else 0.8), R.Y(0.26 if not P else 0.36)
    o.append(ink([(cx, by + 30), (cx, cy - 40)], 3.5, s + 20, amp=0.4, sharp=True))
    o.append(ink([(cx - 70, cy), (cx + 70, cy)], 6, s + 21, amp=0.5, sharp=True))
    o.append('<circle cx="%.1f" cy="%.1f" r="90" fill="%s" opacity="0.14"/>' % (cx, cy - 20, BULB))
    for k, dx in enumerate((-56, 0, 56)):
        o.append(ink([(cx + dx, cy), (cx + dx, cy - 28)], 4, s + 22 + k, amp=0.4, color="#fffdf6", sharp=True))
        o.append(_fire(R, cx + dx, cy - 28, t, 0.22))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("train")
def train(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    x0, x1, y0, y1 = R.X(0.04), R.X(0.96), R.Y(0.12 if not P else 0.14), R.Y(0.44 if not P else 0.36)
    cid = "trainwin%d" % s
    o = [rect(x0, y0, x1, y1, s + 1, GLASS(R), INK, 5),
         '<clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath><g clip-path="url(#%s)">' % (cid, x0, y0, x1 - x0, y1 - y0, cid)]
    sh = (t * 90) % 260
    for k in range(-1, int(W / 260) + 2):
        hx = x0 + k * 260 - sh
        o.append(blob([(hx - 90, y1 + 10), (hx - 40, y1 - 90), (hx + 30, y1 - 60), (hx + 80, y1 - 110), (hx + 140, y1 - 50), (hx + 170, y1 + 10)], s + 2 + k, GREEN(R), 2.0))
    o.append('</g>')
    o.append(ink([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 5, s + 4, closed=True, amp=0.8, sharp=True))
    n = 3 if not P else 2
    for k in range(1, n):
        mx = _l(x0, x1, k / n)
        o.append(ink([(mx, y0), (mx, y1)], 7, s + 5 + k, amp=0.5, sharp=True))
    o.append(ink([(x0, y1 + 30), (x1, y1 + 32)], 6, s + 8, amp=0.5, color=INK_SOFT, sharp=True))
    sx0, sx1 = _side(R, left, 0.4)
    sx0, sx1 = R.X(sx0), R.X(sx1)
    col = ACCENTS[7] if not R.night else "#3b4557"
    R.seats.append(("sofa", sx0 + 20, sx1 - 20, y - 70, 0.8))
    o.append(rect(sx0 + 20, y - 200, sx1 - 20, y - 70, s + 10, col, INK, 4.5))
    o.append(rect(sx0, y - 76, sx1, y - 44, s + 11, col, INK, 4.5))
    o.append(ink([(sx0 + 24, y - 44), (sx0 + 24, y)], 5, s + 12, sharp=True))
    o.append(ink([(sx1 - 24, y - 44), (sx1 - 24, y)], 5, s + 13, sharp=True))
    o.append(rect(sx0 - 6, y - 230, sx1 + 6, y - 216, s + 14, LIGHT, INK, 4))
    o.append(R.floor(fy))
    return "\n".join(o)


# ------------------------------------------------------------------ outdoors
@room("farm")
def farm(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    o = [R.horizon(gy, grass=True)]
    base = R.Y(gy) + 24
    bx0, bx1 = _side(R, left, 0.34)
    bx0, bx1 = R.X(bx0), R.X(bx1)
    bw = min(bx1 - bx0, 300)
    bx0, bx1 = (bx0, bx0 + bw) if (left or P) else (bx1 - bw, bx1)
    h = 150 if not P else 130
    o.append(rect(bx0, base - h, bx1, base, s + 1, BRICK(R), INK, 5))
    o.append(blob([(bx0 - 14, base - h), (bx0 + bw * .18, base - h - 50), (bx1 - bw * .18, base - h - 50), (bx1 + 14, base - h)], s + 2, DARK, 1.2, outline=INK, w=4.5, sharp=True))
    dx = (bx0 + bx1) / 2
    o.append(rect(dx - 40, base - 90, dx + 40, base, s + 3, WOOD, INK, 4))
    o.append(ink([(dx - 40, base - 90), (dx + 40, base)], 3.5, s + 4, amp=0.4, sharp=True))
    o.append(ink([(dx + 40, base - 90), (dx - 40, base)], 3.5, s + 5, amp=0.4, sharp=True))
    fx0, fx1 = (R.X(0.62), R.DW + 10) if (left or P) else (-10, R.X(0.38))
    if P:
        fx0, fx1 = R.X(0.52), R.DW + 10
    fy = base - 30
    o.append(ink([(fx0, fy - 40), (fx1, fy - 44)], 4.5, s + 10, amp=0.8, sharp=True))
    o.append(ink([(fx0, fy - 14), (fx1, fy - 18)], 4.5, s + 11, amp=0.8, sharp=True))
    k = 0
    px = fx0 + 20
    while px < fx1:
        o.append(ink([(px, fy + 8), (px + 2, fy - 64)], 6, s + 12 + k, amp=0.6, sharp=True))
        px += 110 if not P else 90
        k += 1
    return "\n".join(o)


@room("garage_forecourt")
def garage_forecourt(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    road = "#3c3a42" if R.night else "#8a878e"
    o = [_ground(R, gy, road)]
    W, y = R.DW, R.Y(gy) + 20
    cy = R.Y(0.12 if not P else 0.16)
    o.append(rect(R.X(0.04), cy, R.X(0.96), cy + 40, s + 1, LIGHT if not R.night else "#3b4557", INK, 5.5))
    o.append(rect(R.X(0.04), cy + 40, R.X(0.96), cy + 54, s + 2, R.spot if not R.night else BULB, INK, 3.5))
    for fx in ((0.12, 0.88) if not P else (0.1, 0.9)):
        px = R.X(fx)
        o.append(ink([(px, cy + 54), (px, y + 6)], 9, s + 3 + int(fx * 10), amp=0.6, sharp=True))
    if R.night:
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="0.1"/>' % (R.X(0.04), cy + 54, R.X(0.92), y - cy - 54, BULB))
    mx0, mx1 = _side(R, left, 0.24)
    mx0, mx1 = R.X(mx0), R.X(mx1)
    mw = min(mx1 - mx0, 130)
    mx0, mx1 = (mx0, mx0 + mw) if (left or P) else (mx1 - mw, mx1)
    top = y - 190
    o.append(rect(mx0 - 20, y - 22, mx1 + 20, y, s + 10, STONE, INK, 4))
    o.append(rect(mx0, top, mx1, y - 22, s + 11, LIGHT, INK, 5))
    o.append(rect(mx0 + 16, top + 16, mx1 - 16, top + 60, s + 12, GLASS(R), INK, 3.5))
    o.append(rect(mx0 + 16, top + 76, mx1 - 16, top + 100, s + 13, R.spot if not R.night else "#3b4557", INK, 3.5))
    hx = mx1 if (left or P) else mx0
    d = 1 if (left or P) else -1
    o.append(ink([(hx, top + 90), (hx + 30 * d, top + 100), (hx + 34 * d, y - 60), (hx + 14 * d, y - 40)], 5, s + 14, amp=1.0))
    return "\n".join(o)


MARS = lambda R: "#7a4538" if R.night else "#c96a4c"


@room("mars")
def mars(R, t, left):
    P, s = R.P, R.seed
    gy = 0.6 if not P else 0.64
    W, y = R.DW, R.Y(gy)
    o = []
    if R.night:
        o.append(_stars(R, t, 30, gy))
    sky = "#e8c6a6" if not R.night else "#3b3541"
    o.append(blob([(-20, R.Y(0.32)), (W * .3, R.Y(0.36)), (W * .7, R.Y(0.3)), (W + 20, R.Y(0.34)), (W + 20, y + 10), (-20, y + 10)], s + 1, sky, 2.0, opacity=0.5))
    o.append(blob(circle_pts(R.X(0.78 if left else 0.22), R.Y(0.16), 16, 14), s + 2, "#fffdf6" if R.night else R.spot, 1.0))
    o.append(_ground(R, gy, MARS(R)))
    r = random.Random(s)
    for k in range(4):
        fx = r.uniform(0.05, 0.3) if (k % 2 == 0) == (left or P) else r.uniform(0.7, 0.95)
        rx, ry = R.X(fx), _l(y + 20, R.DH - 20, r.random())
        w, h = r.uniform(30, 60), r.uniform(18, 30)
        o.append(blob([(rx - w, ry), (rx - w * .5, ry - h), (rx + w * .2, ry - h * 1.1), (rx + w, ry)], s + 10 + k, "#9a4a38" if not R.night else "#5a3028", 1.6, outline=INK, w=3.5))
    cx = R.X(_far(R, left, 0.8) if not P else 0.28)
    cyy = R.Y(0.78 if not P else 0.76)
    o.append(ink(circle_pts(cx, cyy, 90 if not P else 70, 18, ry=22), 4, s + 20, closed=True, amp=1.0, opacity=0.6))
    o.append(ink(circle_pts(cx, cyy - 8, 66 if not P else 50, 16, ry=14), 3, s + 21, closed=True, amp=0.8, opacity=0.4))
    return "\n".join(o)


@room("mountain")
def mountain(R, t, left):
    P, s = R.P, R.seed
    gy = 0.64 if not P else 0.68
    W, y = R.DW, R.Y(gy)
    o = [_sun(R, 0.22 if left else 0.78, 0.18)]
    rock = "#8d8a95" if not R.night else "#4a4855"
    snow = "#fffdf6" if not R.night else "#c9cdd6"
    peaks = [(0.05, 0.36), (0.3, 0.14), (0.5, 0.34), (0.72, 0.08), (0.92, 0.3)] if not P else [(0.0, 0.42), (0.28, 0.24), (0.55, 0.36), (0.82, 0.2), (1.0, 0.4)]
    pts = [(-40, y + 10)] + [(R.X(fx), R.Y(fyy)) for fx, fyy in peaks] + [(W + 40, y + 10)]
    o.append(blob(pts, s + 1, rock, 2.5, outline=INK, w=5))
    for fx, fyy in peaks[1::2]:
        px, py = R.X(fx), R.Y(fyy)
        o.append(blob([(px - 62, py + 80), (px - 30, py + 60), (px - 10, py + 84), (px + 14, py + 56), (px + 40, py + 78), (px + 66, py + 88), (px, py - 2)], s + 2 + int(fx * 10), snow, 2.0))
    o.append(_ground(R, gy, "#dfe3c8" if not R.night else "#6a7268"))
    tx = R.X(_far(R, left, 0.86) if not P else 0.14)
    green = "#3f6f4f" if not R.night else "#2f4a3a"
    for k, (w, h) in enumerate(((80, 90), (64, 84), (44, 76))):
        base = y + 30 - k * 56
        o.append(blob([(tx - w, base), (tx + w, base), (tx, base - h)], s + 10 + k, green, 2.5, outline=INK, w=4))
    o.append(taper((tx, y + 60), (tx, y + 28), 20, 14, s + 14, BARK))
    return "\n".join(o)


@room("rainforest")
def rainforest(R, t, left):
    P, s = R.P, R.seed
    gy = 0.66 if not P else 0.7
    W, y = R.DW, R.Y(gy)
    o = []
    can = "#3f8a4f" if not R.night else "#2b4d35"
    o.append(blob([(-40, -20), (W + 40, -20), (W + 40, R.Y(0.22)), (W * .75, R.Y(0.34)), (W * .5, R.Y(0.24)), (W * .25, R.Y(0.38)), (-40, R.Y(0.26))], s + 1, can, 3.0))
    o.append(_ground(R, gy, "#5f7a4c" if not R.night else "#3c4a38"))
    tx0, tx1 = _side(R, left, 0.3)
    for k, fx in enumerate((tx0 + 0.04, tx1 - 0.04)):
        x = R.X(fx)
        o.append(taper((x, y + 40), (x + 8 * (1 - 2 * k), -10), 40 - 10 * k, 22 - 6 * k, s + 10 + k, BARK))
        for j in range(3):
            vy = R.Y(0.2 + 0.16 * j)
            o.append(ink([(x + 10, vy), (x + 60 + 10 * j, vy + 60 + 8 * math.sin(t + j)), (x + 30, vy + 140)], 4, s + 20 + j + 4 * k, amp=1.5, color=can))
    fx = R.X(_far(R, left, 0.88) if not P else 0.88)
    for k, a in enumerate((-2.4, -1.9, -1.5, -1.1, -0.7)):
        o.append(taper((fx, y + 30), (fx + math.cos(a) * 150, y + 30 + math.sin(a) * 150), 22, 3, s + 30 + k, "#4c9a5a" if not R.night else "#2f5a3a"))
    o.append(blob(circle_pts(fx - 120, y + 60, 30, 12, ry=10), s + 40, RED, 1.2))
    return "\n".join(o)


@room("rivershack")
def rivershack(R, t, left):
    P, s = R.P, R.seed
    gy = 0.56 if not P else 0.62
    W = R.DW
    o = [R.horizon(gy, grass=True)]
    y0, y1 = R.Y(0.66 if not P else 0.68), R.Y(0.8 if not P else 0.78)
    o.append(blob([(-20, y0 + 6), (W * .3, y0 - 6), (W * .7, y0 + 4), (W + 20, y0 - 4), (W + 20, y1), (W * .6, y1 + 8), (W * .3, y1 - 6), (-20, y1 + 4)], s + 1, WATER(R), 2.5))
    for k in range(3):
        rx = W * (0.2 + 0.3 * k) + 26 * math.sin(t * 0.9 + k * 2)
        ry = _l(y0, y1, 0.3 + 0.2 * k)
        o.append(ink([(rx - 50, ry), (rx - 15, ry - 5), (rx + 20, ry + 4), (rx + 60, ry - 2)], 3, s + 10 + k, amp=0.8, color="#fffdf6", opacity=0.8))
    hx0, hx1 = _side(R, left, 0.34)
    hx0, hx1 = R.X(hx0), R.X(hx1)
    hw = min(hx1 - hx0, 260)
    hx0, hx1 = (hx0, hx0 + hw) if (left or P) else (hx1 - hw, hx1)
    base = y0 - 6
    h = 130 if not P else 110
    o.append(rect(hx0, base - h, hx1, base, s + 20, WOOD, INK, 5))
    for k in range(1, 5):
        ly = _l(base - h, base, k / 5)
        o.append(ink([(hx0 + 6, ly), (hx1 - 6, ly + 2)], 3, s + 21 + k, amp=0.6, color=INK_SOFT, sharp=True))
    o.append(blob([(hx0 - 20, base - h), (hx1 + 20, base - h), (hx1 - hw * .2, base - h - 56), (hx0 + hw * .2, base - h - 56)], s + 26, BARK, 1.2, outline=INK, w=4.5, sharp=True))
    dx = hx0 + hw * (0.3 if (left or P) else 0.7)
    o.append(rect(dx - 24, base - 80, dx + 24, base, s + 27, DARK, INK, 4))
    wx = hx0 + hw * (0.72 if (left or P) else 0.28)
    o.append(rect(wx - 20, base - 100, wx + 20, base - 64, s + 28, R.spot if R.night else GLASS(R), INK, 4))
    px0, px1 = (hx1 - 20, hx1 + 90) if (left or P) else (hx0 - 90, hx0 + 20)
    o.append(rect(px0, base + 6, px1, base + 22, s + 30, BARK, INK, 4.5))
    for px in (px0 + 14, px1 - 14):
        o.append(ink([(px, base + 22), (px, y0 + 40)], 5, s + 31 + int(px), amp=0.5, sharp=True))
    return "\n".join(o)


@room("siege")
def siege(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    W = R.DW
    o = [_sun(R, 0.5, 0.14)] if not R.night else [_stars(R, t, 24, 0.3), _sun(R, 0.5, 0.14)]
    wy0, wy1 = R.Y(0.3 if not P else 0.4), R.Y(gy) + 6
    wall = STONE if not R.night else "#6a6b68"
    o.append(rect(-10, wy0, W + 10, wy1, s + 1, wall, INK, 5))
    k = 0
    x = -10
    while x < W + 10:
        o.append(rect(x, wy0 - 26, x + 50, wy0 + 4, s + 2 + k, wall, INK, 4))
        x += 100
        k += 1
    tx = R.X(_far(R, left, 0.85) if not P else 0.82)
    o.append(rect(tx - 60, R.Y(0.1 if not P else 0.22), tx + 60, wy1, s + 20, wall, INK, 5))
    o.append(ink([(tx - 60, R.Y(0.1 if not P else 0.22)), (tx + 60, R.Y(0.1 if not P else 0.22))], 6, s + 21, amp=0.6, sharp=True))
    o.append(rect(tx - 12, R.Y(0.2 if not P else 0.3), tx + 12, R.Y(0.26 if not P else 0.36), s + 22, DARK, INK, 3))
    o.append(_ground(R, gy, "#c9bda0" if not R.night else "#5a5a52"))
    y = R.Y(gy) + 40
    cx0, cx1 = _side(R, left, 0.34)
    cx0, cx1 = R.X(cx0), R.X(cx1)
    cx = (cx0 + cx1) / 2
    o.append(_tent(R, cx, y, min(cx1 - cx0, 240), 130, LIGHT if not R.night else "#8a8a88", s + 30))
    fx = R.X(_far(R, left, 0.84) if not P else 0.84)
    o.append(_fire(R, fx, y + 20, t, 0.7))
    o.append(ink([(fx - 40, y + 28), (fx + 40, y + 24)], 5, s + 40, amp=0.8, color=BARK))
    return "\n".join(o)


@room("space")
def space(R, t, left):
    P, s = R.P, R.seed
    W, Hh = R.DW, R.DH
    o = [rect(-10, -10, W + 10, Hh + 10, s + 1, "#1e2233", None, 0, amp=0.0)]
    r = random.Random(s)
    for k in range(60):
        x, y = r.uniform(0, W), r.uniform(0, Hh)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f3eee2" opacity="%.2f"/>' % (x, y, 1.2 + (k % 3) * 0.8, 0.5 + 0.5 * abs(math.sin(t * 1.5 + k))))
    rad = W * 1.2
    cx, cy = R.X(0.5), R.Y(0.72 if not P else 0.78) + rad
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#8fb5c9" stroke-width="30" opacity="0.25"/>' % (cx, cy, rad + 10))
    o.append(blob(circle_pts(cx, cy, rad, 48), s + 2, "#4a6f9a" if not R.night else "#33506f", 3.0, outline="#cfe6f2", w=5))
    o.append(blob([(cx - W * .3, cy - rad + 30), (cx - W * .1, cy - rad + 12), (cx + W * .15, cy - rad + 26), (cx + W * .05, cy - rad + 60), (cx - W * .2, cy - rad + 54)], s + 3, "#5b8db8" if not R.night else "#3d6080", 3.0))
    mx, my = R.X(0.14 if left else 0.86), R.Y(0.16)
    if P:
        mx = R.X(0.8)
    o.append(blob(circle_pts(mx, my, 34, 18), s + 5, "#d5cfc0", 1.5))
    o.append(blob(circle_pts(mx - 8, my + 6, 8, 10), s + 6, "#a8a293", 0.8))
    o.append(blob(circle_pts(mx + 12, my - 10, 5, 10), s + 7, "#a8a293", 0.8))
    return "\n".join(o)


@room("suburb")
def suburb(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    W = R.DW
    o = [R.horizon(gy, grass=True)]
    base = R.Y(gy) + 20
    hx0, hx1 = _side(R, left, 0.42)
    hx0, hx1 = R.X(hx0), R.X(hx1)
    hw = min(hx1 - hx0, 340)
    hx0, hx1 = (hx0, hx0 + hw) if (left or P) else (hx1 - hw, hx1)
    h = 170 if not P else 140
    o.append(rect(hx0, base - h, hx1, base, s + 1, LIGHT, INK, 5))
    o.append(blob([(hx0 - 18, base - h), (hx0 + hw * .5, base - h - 90), (hx1 + 18, base - h)], s + 2, BRICK(R), 1.2, outline=INK, w=4.5, sharp=True))
    dx = hx0 + hw * 0.28
    o.append(rect(dx - 24, base - 84, dx + 24, base, s + 3, R.spot if not R.night else "#3b4557", INK, 4))
    for k in range(2):
        wx = hx0 + hw * (0.62 + 0.24 * k) if not P else hx0 + hw * 0.7
        if P and k:
            break
        o.append(rect(wx - 22, base - h + 34, wx + 22, base - h + 78, s + 4 + k, R.spot if R.night else GLASS(R), INK, 4))
        o.append(ink([(wx, base - h + 34), (wx, base - h + 78)], 3, s + 6 + k, amp=0.4, sharp=True))
    o.append(ink([(-10, base + 8), (W + 10, base + 4)], 4, s + 10, amp=0.8, color=INK_SOFT, sharp=True))
    fx0, fx1 = (hx1 + 30, W + 10) if (left or P) else (-10, hx0 - 30)
    if P:
        fx0, fx1 = R.X(0.56), W + 10
    for k, x in enumerate(range(int(fx0), int(fx1), 34)):
        o.append(ink([(x, base + 6), (x, base - 34), (x + 8, base - 44), (x + 16, base - 34), (x + 16, base + 6)], 3.5, s + 20 + k, amp=0.6, color="#fffdf6" if not R.night else "#c9cdd6", sharp=True))
    o.append(ink([(fx0, base - 20), (fx1, base - 22)], 3.5, s + 40, amp=0.6, color="#fffdf6" if not R.night else "#c9cdd6", sharp=True))
    mx = R.X(_far(R, left, 0.86) if not P else 0.88)
    o.append(ink([(mx, base + 4), (mx, base - 80)], 5, s + 50, amp=0.4, sharp=True))
    o.append(rect(mx - 16, base - 106, mx + 16, base - 80, s + 51, DARK, INK, 4))
    return "\n".join(o)


@room("warcamp")
def warcamp(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    o = [_sun(R, 0.22 if left else 0.78, 0.18) if not R.night else _stars(R, t, 24, 0.5) + _sun(R, 0.22 if left else 0.78, 0.18)]
    o.append(_ground(R, gy, "#c9bda0" if not R.night else "#5a5a52"))
    y = R.Y(gy) + 36
    tx0, tx1 = _side(R, left, 0.4)
    tx0, tx1 = R.X(tx0), R.X(tx1)
    col = LIGHT if not R.night else "#8a8a88"
    if P:
        o.append(_tent(R, (tx0 + tx1) / 2, y, tx1 - tx0, 130, col, s + 1))
    else:
        o.append(_tent(R, _l(tx0, tx1, 0.7), y - 30, (tx1 - tx0) * .6, 100, col, s + 1))
        o.append(_tent(R, _l(tx0, tx1, 0.3), y + 10, (tx1 - tx0) * .7, 140, col, s + 3))
    bx = R.X(_far(R, left, 0.86) if not P else 0.9)
    top = R.Y(0.16 if not P else 0.28)
    d = 1 if (left and not P) else -1
    o.append(ink([(bx, y + 20), (bx, top)], 6, s + 10, amp=0.6, sharp=True))
    sway = 12 * math.sin(t * 1.6)
    o.append(blob([(bx + 2 * d, top), (bx + 2 * d, top + 130), (bx + (60 + sway) * d, top + 108), (bx + (90 + sway) * d, top + 60), (bx + (60 + sway) * d, top + 16)], s + 11, RED, 2.0, outline=INK, w=4.5, sharp=True))
    o.append(ink([(bx - 10 * d, top), (bx + 10 * d, top - 16), (bx + 22 * d, top + 4)], 4.5, s + 12, amp=0.6, color=BULB, sharp=True))
    fx = _l(tx0, tx1, 0.5) if not P else R.X(0.72)
    o.append(_fire(R, fx, y + 44, t, 0.5))
    return "\n".join(o)


@room("beach")
def beach(R, t, left):
    P, s = R.P, R.seed
    W = R.DW
    o = [_sun(R, 0.78, 0.18)]
    sy = R.Y(0.5 if not P else 0.56)
    o.append(blob([(-20, sy), (W + 20, sy), (W + 20, R.Y(0.68 if not P else 0.7)), (-20, R.Y(0.7 if not P else 0.72))], s + 1, WATER(R), 2.0))
    o.append(ink([(-10, sy), (W + 10, sy)], 3.5, s + 2, amp=0.6, color=INK_SOFT, opacity=0.6))
    wy = R.Y(0.68 if not P else 0.7)
    ph = 10 * math.sin(t * 1.2)
    o.append(blob([(-20, wy - 6 + ph), (W * .25, wy - 14), (W * .5, wy - 4 + ph), (W * .75, wy - 16), (W + 20, wy - 6 + ph), (W + 20, wy + 40), (-20, wy + 40)], s + 3, "#fffdf6", 3.0, opacity=0.85))
    o.append(_ground(R, 0.7 if not P else 0.72, "#efe0b8" if not R.night else "#8c8570", line=False))
    o.append(ink([(-10, wy + 12), (W * .3, wy + 4), (W * .7, wy + 16), (W + 10, wy + 8)], 4, s + 4, amp=1.2, opacity=0.7))
    px = R.X(_far(R, left, 0.86) if not P else 0.84)
    base = R.Y(0.86 if not P else 0.82)
    o.append(taper((px - 10, base), (px + 20, base - 280), 26, 12, s + 10, BARK))
    for k, a in enumerate((-2.9, -2.4, -1.6, -0.9, -0.3)):
        L = 130 + 20 * (k % 2)
        tip = (px + 20 + math.cos(a) * L, base - 280 + math.sin(a) * L * 0.55 + 30)
        o.append(taper((px + 20, base - 280), tip, 26, 4, s + 11 + k, GREEN(R)))
    ux0, ux1 = _side(R, left, 0.2)
    ux = R.X((ux0 + ux1) / 2)
    o.append(rect(ux - 90, wy + 30, ux + 90, wy + 40, s + 20, R.spot, INK, 3.5))
    return "\n".join(o)


@room("campsite")
def campsite(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    o = [R.horizon(gy, grass=True)]
    if R.night:
        o.insert(0, _stars(R, t, 26, 0.5))
    y = R.Y(gy) + 36
    tx0, tx1 = _side(R, left, 0.38)
    tx0, tx1 = R.X(tx0), R.X(tx1)
    o.append(_tent(R, (tx0 + tx1) / 2, y, min(tx1 - tx0, 300), 150 if not P else 130, R.spot if not R.night else "#4a6f9a", s + 1))
    fx = R.X(_far(R, left, 0.82) if not P else 0.82)
    fy = y + 20
    for k in range(3):
        o.append(blob(circle_pts(fx - 40 + 40 * k, fy + 6, 16, 10, ry=10), s + 10 + k, STONE, 1.2, outline=INK, w=3.5))
    o.append(ink([(fx - 30, fy - 10), (fx + 34, fy - 4)], 6, s + 20, amp=0.8, color=BARK))
    o.append(ink([(fx - 30, fy - 2), (fx + 30, fy - 14)], 6, s + 21, amp=0.8, color=BARK))
    if R.night:
        o.append('<circle cx="%.1f" cy="%.1f" r="110" fill="%s" opacity="0.14"/>' % (fx, fy - 30, BULB))
    o.append(_fire(R, fx, fy - 8, t, 0.7))
    tx = R.X((0.06 if left else 0.94) if not P else 0.9)
    green = "#3f6f4f" if not R.night else "#2f4a3a"
    for k, (w, h) in enumerate(((70, 80), (54, 74), (38, 66))):
        base = R.Y(gy) + 16 - k * 48
        o.append(blob([(tx - w, base), (tx + w, base), (tx, base - h)], s + 30 + k, green, 2.5, outline=INK, w=4))
    return "\n".join(o)


@room("deepforest")
def deepforest(R, t, left):
    P, s = R.P, R.seed
    gy = 0.66 if not P else 0.7
    W, y = R.DW, R.Y(gy)
    dark = "#2f4a3a" if not R.night else "#1f3028"
    o = [blob([(-40, -20), (W + 40, -20), (W + 40, R.Y(0.3)), (W * .7, R.Y(0.42)), (W * .4, R.Y(0.3)), (W * .15, R.Y(0.44)), (-40, R.Y(0.34))], s + 1, dark, 3.0)]
    o.append(_ground(R, gy, "#4f6a44" if not R.night else "#2c3a2c"))
    r = random.Random(s)
    xs = [0.06, 0.16, 0.3, 0.7, 0.84, 0.94] if not P else [0.06, 0.2, 0.8, 0.94]
    for k, fx in enumerate(xs):
        x = R.X(fx)
        w = r.uniform(26, 48)
        o.append(taper((x, y + 30 + r.uniform(0, 40)), (x + r.uniform(-14, 14), -10), w, w * .5, s + 10 + k, BARK if k % 2 else "#6f5540"))
    for k in range(3):
        rx, ry = R.X(0.1 + 0.4 * k), R.Y(0.16 + 0.1 * k)
        o.append(ink([(rx, ry - 10), (rx + 90, ry + 220)], 22, s + 30 + k, amp=0.3, color=BULB if not R.night else "#c9cdd6", opacity=0.14 if not R.night else 0.08, sharp=True))
    for k in range(3):
        mx = R.X(r.uniform(0.05, 0.3) if (left or P) else r.uniform(0.7, 0.95)) if not P else R.X(r.uniform(0.05, 0.28))
        o.append(blob(circle_pts(mx, y + 60 + 10 * k, 22, 12, ry=8), s + 40 + k, RED, 1.2))
    return "\n".join(o)
