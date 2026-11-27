# -*- coding: utf-8 -*-
"""More places a script can name, drawn in the Inkline look (batch 3).

Same contract as inkline_rooms.py: a room is a function of (R, t, left) that
returns SVG, registered with @room("name"). R is an inkline.Room (R.X/R.Y take
fractions of the design size, R.P is portrait, R.night, R.spot is the one spot
colour, R.seats collects ("sofa"|"bed"|"desk", x0, x1, seat_y, depth)). `t` is
seconds for anything that moves; `left` is True when the cast stands on the
right, so big furniture goes on the left.

Rooms here: basement, boxgym, cabin, canopy, changingroom, construction,
courtroom, desert, elevator, forge, greathall, hospital, library, mine,
playground, restaurant, rooftop, shelter, sky, square, subway, throneroom,
underwater, warehouse.

The look: warm empty paper, three to six confident ink shapes, one spot colour
(at night R.spot is a dark blue so lamps and fire use a fixed warm yellow),
`sharp=True` for anything built by people and smooth for anything grown, and a
floor line the person stands on (Y(0.885) landscape, Y(0.83) portrait).
"""
import math, random
from inkline import (room, ink, blob, rect, circle_pts, taper, INK, INK_SOFT, PAPER, PAPER_LIGHT, SHADOW, RED, ACCENTS)

WOOD, DARK, LIGHT, STONE, BULB, BARK = "#c9a978", "#2b2a33", "#e9e4d8", "#d5cfc0", "#f0c95c", "#8a6a4a"
STEEL = "#8d8a95"
WATER = lambda R: "#4a5f75" if R.night else "#8fb5c9"
GLASS = lambda R: "#3b4557" if R.night else "#d9e6ea"
GREEN = lambda R: "#2f5a3a" if R.night else "#4c9a5a"
BRICK = lambda R: "#6a2e2a" if R.night else "#b3493a"
GREY = lambda R: "#4a4855" if R.night else STEEL
SKY = lambda R: "#3b4557" if R.night else "#cfe6f2"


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


def _stars(R, t, n, y1=0.5, col="#f3eee2"):
    r = random.Random(R.seed)
    o = []
    for k in range(n):
        x, y = r.uniform(0, R.DW), r.uniform(0, R.Y(y1))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, 1.5 + (k % 3), col, 0.55 + 0.45 * math.sin(t * 2 + k)))
    return "\n".join(o)


def _glow(x, y, r, col=BULB, op=0.14):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, r, col, op)


def _piece(R, left, w, maxw):
    """Pixel x0, x1 for a piece of furniture at most maxw wide, hugging the edge."""
    x0, x1 = _side(R, left, w)
    x0, x1 = R.X(x0), R.X(x1)
    pw = min(x1 - x0, maxw)
    return (x0, x0 + pw) if (left or R.P) else (x1 - pw, x1)


def _stone_wall(R, n, y0=0.1, y1=0.6):
    s = R.seed
    r = random.Random(s)
    o = []
    for k in range(n):
        sx, sy, sw = r.uniform(0, R.DW), r.uniform(R.Y(y0), R.Y(y1)), r.uniform(60, 110)
        o.append(ink([(sx, sy), (sx + sw, sy + 2), (sx + sw - 4, sy + 40), (sx, sy + 38)], 3, s + 10 + k, closed=True, amp=1.0, color=INK_SOFT, opacity=0.3, sharp=True))
    return "\n".join(o)


# ------------------------------------------------------------------ indoors
@room("basement")
def basement(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    py = R.Y(0.07 if not P else 0.1)
    o = [rect(-10, py - 14, W + 10, py + 14, s + 1, GREY(R), INK, 4.5)]
    for fx in ((0.25, 0.75) if not P else (0.5,)):
        o.append(ink([(R.X(fx), py + 14), (R.X(fx), py + 50)], 8, s + 2 + int(fx * 10), amp=0.4, sharp=True))
    wx, wy = R.X(_far(R, left, 0.82) if not P else 0.78), R.Y(0.2 if not P else 0.24)
    o.append(rect(wx - 60, wy - 26, wx + 60, wy + 26, s + 5, GLASS(R), INK, 5))
    for k in range(3):
        o.append(ink([(wx - 30 + k * 30, wy - 26), (wx - 30 + k * 30, wy + 26)], 5, s + 6 + k, amp=0.4, sharp=True))
    if not R.night:
        o.append(blob([(wx - 30, wy + 26), (wx + 30, wy + 26), (wx + 90, y - 20), (wx - 90, y - 20)], s + 9, R.spot, 2.0, opacity=0.16, sharp=True))
    bx0, bx1 = _piece(R, left, 0.2, 150)
    bx = (bx0 + bx1) / 2
    bw = (bx1 - bx0) / 2
    o.append(blob(circle_pts(bx, y - 290, bw, 16, ry=bw * .4), s + 10, STEEL, 1.2, outline=INK, w=4.5, sharp=True))
    o.append(rect(bx - bw, y - 290, bx + bw, y - 20, s + 11, LIGHT, INK, 5))
    o.append(rect(bx - bw + 8, y - 20, bx + bw - 8, y, s + 12, DARK, INK, 4))
    o.append(ink([(bx, y - 290 - bw * .4), (bx, py + 14)], 7, s + 13, amp=0.4, color=STEEL, sharp=True))
    o.append(blob(circle_pts(bx, y - 170, 18, 12), s + 14, R.spot if not R.night else "#3b4557", 1.0, outline=INK, w=4))
    sx0, sx1 = _piece(R, left, 0.42, 320)
    sx0, sx1 = (bx1 + 30, sx1) if (left or P) else (sx0, bx0 - 30)
    if sx1 - sx0 > 80:
        sy = R.Y(0.5 if not P else 0.56)
        o.append(rect(sx0, sy, sx1, sy + 12, s + 20, WOOD, INK, 4))
        for k, jx in enumerate(range(int(sx0) + 26, int(sx1) - 20, 52)):
            o.append(rect(jx - 16, sy - 40, jx + 16, sy, s + 21 + k, ACCENTS[k % 3] if not R.night else "#3b4557", INK, 3.5))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("boxgym")
def boxgym(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    rx0, rx1 = _piece(R, left, 0.44, 400)
    top = y - 250 if not P else y - 220
    o = [rect(rx0 - 12, y - 30, rx1 + 12, y, s + 1, DARK, INK, 5)]
    for k, px in enumerate((rx0, rx1)):
        o.append(ink([(px, y - 30), (px, top)], 9, s + 2 + k, amp=0.5, color=STEEL, sharp=True))
        o.append(blob(circle_pts(px, top, 10, 10), s + 4 + k, R.spot if not R.night else RED, 0.8))
    for k, f in enumerate((0.2, 0.5, 0.8)):
        ry = _l(top, y - 30, f)
        o.append(ink([(rx0, ry), (rx1, ry + 2)], 6, s + 6 + k, amp=0.8, color=RED if k != 1 else "#fffdf6", sharp=True))
    bx = R.X(_far(R, left, 0.86) if not P else 0.84)
    by = R.Y(0.06 if not P else 0.12)
    o.append(ink([(bx, by), (bx, by + 60)], 4, s + 10, amp=1.2, dash="8 6"))
    o.append(blob([(bx - 36, by + 60), (bx + 36, by + 60), (bx + 34, by + 260), (bx - 34, by + 260)], s + 11, RED if not R.night else "#7a3a30", 1.4, outline=INK, w=5, sharp=True))
    o.append(ink([(bx - 36, by + 92), (bx + 36, by + 92)], 4, s + 12, amp=0.4, sharp=True))
    o.append(ink([(bx - 36, by + 228), (bx + 36, by + 228)], 4, s + 13, amp=0.4, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("cabin")
def cabin(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = []
    for k, ly in enumerate(range(int(R.Y(0.06)), int(y) - 30, 64)):
        o.append(ink([(-10, ly), (W + 10, ly + 3)], 4, s + 1 + k, amp=1.0, color=BARK, opacity=0.55, sharp=True))
    wx0, wx1 = ((0.6, 0.86) if left else (0.14, 0.4)) if not P else (0.56, 0.9)
    wy0, wy1 = (0.14, 0.42) if not P else (0.2, 0.4)
    o.append(R.window(wx0, wy0, wx1, wy1))
    sx0, sx1 = _piece(R, left, 0.3, 200)
    sx = (sx0 + sx1) / 2
    sw = (sx1 - sx0) / 2
    o.append(rect(sx - sw, y - 190, sx + sw, y - 40, s + 10, DARK, INK, 5))
    o.append(rect(sx - sw + 24, y - 150, sx + sw - 24, y - 80, s + 11, "#1a181e", INK, 4))
    o.append(_fire(R, sx, y - 84, t, 0.5))
    o.append(_glow(sx, y - 120, 90, BULB, 0.12))
    for k, lx in enumerate((sx - sw + 20, sx + sw - 20)):
        o.append(ink([(lx, y - 40), (lx, y)], 7, s + 12 + k, amp=0.4, sharp=True))
    o.append(ink([(sx, y - 190), (sx, R.Y(0.06))], 12, s + 14, amp=0.5, color=DARK, sharp=True))
    o.append(rect(sx - sw - 30, y - 210, sx + sw + 30, y - 190, s + 15, STONE, INK, 4))
    px = R.X(_far(R, left, 0.86) if not P else 0.84)
    for k in range(4):
        o.append(ink(circle_pts(px + (k % 2) * 34 - 17, y - 22 - (k // 2) * 32, 16, 12), 5, s + 20 + k, closed=True, amp=0.8, color=BARK))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("changingroom")
def changingroom(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    lx0, lx1 = _piece(R, left, 0.44, 420)
    top = R.Y(0.12 if not P else 0.2)
    n = max(2, int((lx1 - lx0) / 100))
    o = []
    col = ACCENTS[0] if not R.night else "#3b4557"
    for k in range(n):
        x0, x1 = _l(lx0, lx1, (k + 0.03) / n), _l(lx0, lx1, (k + 0.97) / n)
        o.append(rect(x0, top, x1, y - 80, s + 1 + k, col, INK, 5))
        for j in range(3):
            vy = top + 36 + j * 12
            o.append(ink([(x0 + 14, vy), (x1 - 14, vy)], 3, s + 10 + j + 3 * k, amp=0.4, color=INK_SOFT, sharp=True))
        o.append(ink([(x1 - 16, top + 130), (x1 - 16, top + 160)], 4, s + 20 + k, amp=0.4, sharp=True))
    o.append(rect(lx0 - 16, y - 80, lx1 + 16, y - 66, s + 30, WOOD, INK, 4.5))
    for k, bx in enumerate((lx0 + 20, lx1 - 20)):
        o.append(ink([(bx, y - 66), (bx, y)], 6, s + 31 + k, amp=0.4, sharp=True))
    hx, hy = R.X(_far(R, left, 0.86) if not P else 0.84), R.Y(0.2 if not P else 0.3)
    o.append(ink([(hx - 60, hy), (hx + 60, hy)], 6, s + 40, amp=0.5, sharp=True))
    o.append(blob([(hx - 22, hy + 8), (hx + 22, hy + 8), (hx + 30, hy + 150), (hx - 14, hy + 150)], s + 41, R.spot if not R.night else "#c9cdd6", 1.5, outline=INK, w=4, sharp=True))
    o.append(ink([(hx + 40, hy + 8), (hx + 40, hy + 40), (hx + 54, hy + 52)], 4, s + 42, amp=0.5, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("courtroom")
def courtroom(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    py = R.Y(0.34 if not P else 0.48)
    o = [rect(-10, py, W + 10, py + 20, s + 1, WOOD, INK, 4.5)]
    bx0, bx1 = _piece(R, left, 0.44, 420)
    R.seats.append(("desk", bx0, bx1, y - 120, 0.0))
    o.append(rect(bx0, y - 150, bx1, y, s + 2, BARK, INK, 5.5))
    o.append(rect(bx0 - 14, y - 166, bx1 + 14, y - 146, s + 3, WOOD, INK, 4.5))
    for k in range(1, 3):
        mx = _l(bx0, bx1, k / 3)
        o.append(ink([(mx, y - 140), (mx, y - 10)], 3.5, s + 4 + k, amp=0.5, color=INK_SOFT, sharp=True))
    gx = _l(bx0, bx1, 0.75 if (left or P) else 0.25)
    o.append(ink([(gx - 30, y - 166), (gx + 6, y - 200)], 6, s + 7, amp=0.4, color=BARK, sharp=True))
    o.append(rect(gx - 4, y - 214, gx + 24, y - 190, s + 8, BARK, INK, 4))
    cx, cy = R.X(_far(R, left, 0.82) if not P else 0.5), R.Y(0.18 if not P else 0.22)
    o.append(blob(circle_pts(cx, cy, 44, 18), s + 10, R.spot if not R.night else "#3b4557", 1.2, outline=INK, w=4.5))
    o.append(ink([(cx, cy - 24), (cx, cy + 14)], 4, s + 11, amp=0.4, sharp=True))
    o.append(ink([(cx - 26, cy - 8), (cx + 26, cy - 8)], 4, s + 12, amp=0.4, sharp=True))
    for k, dx in enumerate((-26, 26)):
        o.append(ink([(cx + dx, cy - 8), (cx + dx - 10, cy + 14), (cx + dx + 10, cy + 14)], 3, s + 13 + k, amp=0.4, sharp=True))
    fx = R.X(_far(R, left, 0.94) if not P else 0.9)
    o.append(ink([(fx, y), (fx, R.Y(0.12 if not P else 0.3))], 5, s + 20, amp=0.4, sharp=True))
    o.append(blob([(fx, R.Y(0.12 if not P else 0.3)), (fx - 60 * (1 if fx > W / 2 else -1), R.Y(0.14 if not P else 0.32)), (fx - 56 * (1 if fx > W / 2 else -1), R.Y(0.3 if not P else 0.44)), (fx, R.Y(0.3 if not P else 0.44))], s + 21, ACCENTS[7] if not R.night else "#3b4557", 1.5, outline=INK, w=4, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("elevator")
def elevator(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    wall = "#5a5560" if R.night else "#bfbcc4"
    o = [rect(-10, -10, W + 10, R.Y(0.08), s + 1, DARK, INK, 5)]
    dx0, dx1 = _piece(R, left, 0.42, 340)
    top = R.Y(0.16 if not P else 0.28)
    o.append(rect(dx0 - 16, top - 16, dx1 + 16, y, s + 2, wall, INK, 5))
    mx = (dx0 + dx1) / 2
    o.append(rect(dx0, top, mx - 2, y, s + 3, STEEL if not R.night else "#6a6b78", INK, 4.5))
    o.append(rect(mx + 2, top, dx1, y, s + 4, STEEL if not R.night else "#6a6b78", INK, 4.5))
    o.append(rect(mx - 40, top - 60, mx + 40, top - 28, s + 5, DARK, INK, 4))
    o.append(ink([(mx - 14, top - 52), (mx - 4, top - 36)], 3, s + 6, amp=0.3, color=BULB, sharp=True))
    o.append(ink([(mx + 4, top - 36), (mx + 14, top - 52)], 3, s + 7, amp=0.3, color=BULB, sharp=True))
    o.append(ink([(mx, top - 36), (mx + 4, top - 52)], 3, s + 8, amp=0.3, color=BULB, sharp=True))
    ry = R.Y(0.6 if not P else 0.62)
    rx0, rx1 = (dx1 + 40, W + 10) if (left or P) else (-10, dx0 - 40)
    o.append(ink([(rx0, ry), (rx1, ry)], 8, s + 10, amp=0.4, color=STEEL, sharp=True))
    px = R.X(_far(R, left, 0.9) if not P else 0.9)
    o.append(rect(px - 22, ry - 130, px + 22, ry - 30, s + 11, LIGHT, INK, 4))
    for k in range(3):
        o.append('<circle cx="%.1f" cy="%.1f" r="6" fill="%s"/>' % (px, ry - 112 + k * 32, R.spot if k == 1 and not R.night else INK))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("forge")
def forge(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = [_stone_wall(R, 8, 0.08, 0.55)]
    fx0, fx1 = _piece(R, left, 0.34, 280)
    fw = fx1 - fx0
    top = y - 240 if not P else y - 220
    o.append(rect(fx0, top, fx1, y, s + 1, STONE if not R.night else "#6a6b68", INK, 5.5))
    o.append(rect(fx0 + fw * .2, top + 60, fx1 - fw * .2, y - 60, s + 2, DARK, INK, 4.5))
    o.append(_glow((fx0 + fx1) / 2, y - 120, 110, BULB, 0.16))
    o.append(_fire(R, (fx0 + fx1) / 2, y - 66, t, 0.7))
    o.append(rect(fx0 - 14, top - 40, fx1 + 14, top, s + 3, DARK, INK, 4.5))
    o.append(ink([((fx0 + fx1) / 2, top - 40), ((fx0 + fx1) / 2, R.Y(0.06))], 14, s + 4, amp=0.5, color=DARK, sharp=True))
    ax = R.X(_far(R, left, 0.84) if not P else 0.86)
    o.append(rect(ax - 30, y - 60, ax + 30, y, s + 10, BARK, INK, 4.5))
    o.append(blob([(ax - 60, y - 96), (ax + 50, y - 96), (ax + 74, y - 84), (ax + 44, y - 70), (ax + 20, y - 60), (ax - 24, y - 60), (ax - 30, y - 78), (ax - 60, y - 78)], s + 11, DARK, 1.2, outline=INK, w=4.5, sharp=True))
    o.append(ink([(ax + 20, y - 100), (ax + 60, y - 170)], 5, s + 12, amp=0.5, color=BARK, sharp=True))
    o.append(rect(ax + 50, y - 186, ax + 84, y - 158, s + 13, DARK, INK, 4))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("greathall")
def greathall(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = [_stone_wall(R, 7, 0.05, 0.5)]
    xs = (0.3, 0.7) if not P else (0.12, 0.88)
    if not P:
        xs = (0.1, 0.4) if left else (0.6, 0.9)
    for k, fx in enumerate(xs):
        px = R.X(fx)
        o.append(rect(px - 22, -10, px + 22, y, s + 1 + k, STONE if not R.night else "#6a6b68", INK, 5))
        o.append(rect(px - 32, R.Y(0.06), px + 32, R.Y(0.06) + 22, s + 3 + k, STONE if not R.night else "#6a6b68", INK, 4))
    bx = R.X(_far(R, left, 0.86) if not P else 0.82)
    by = R.Y(0.08 if not P else 0.14)
    o.append(ink([(bx - 44, by), (bx + 44, by - 2)], 6, s + 6, amp=0.6, sharp=True))
    o.append(blob([(bx - 36, by + 4), (bx + 36, by + 4), (bx + 36, by + 170), (bx, by + 210), (bx - 36, by + 170)], s + 7, RED if not R.night else "#6a2e2a", 1.2, outline=INK, w=4.5, sharp=True))
    o.append(blob(circle_pts(bx, by + 90, 20, 12), s + 8, BULB, 1.0))
    tx0, tx1 = _piece(R, left, 0.42, 380)
    R.seats.append(("desk", tx0, tx1, y - 90, 0.0))
    o.append(rect(tx0, y - 110, tx1, y - 88, s + 10, WOOD, INK, 5))
    for k, lx in enumerate((tx0 + 24, tx1 - 24)):
        o.append(ink([(lx, y - 88), (lx, y)], 7, s + 11 + k, amp=0.4, sharp=True))
    for k in range(3):
        cx = _l(tx0 + 40, tx1 - 40, k / 2)
        o.append(ink([(cx, y - 110), (cx, y - 140)], 4, s + 14 + k, amp=0.4, color="#fffdf6", sharp=True))
        o.append(_fire(R, cx, y - 140, t, 0.2))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("hospital")
def hospital(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    cy = R.Y(0.08 if not P else 0.12)
    o = [ink([(-10, cy), (W + 10, cy)], 5, s + 1, amp=0.4, color=INK_SOFT, sharp=True)]
    bx0, bx1 = _piece(R, left, 0.44, 400)
    R.seats.append(("bed", bx0 + 60, bx1 - 40, y - 96, 0.5))
    o.append(rect(bx0, y - 100, bx1, y - 40, s + 2, "#fffdf6", INK, 5))
    o.append(rect(bx0 + 10, y - 124, bx0 + 110, y - 96, s + 3, "#fffdf6", INK, 4))
    o.append(rect(bx0 + 120, y - 108, bx1 - 4, y - 70, s + 4, ACCENTS[0] if not R.night else "#3b4557", INK, 4))
    for k, lx in enumerate((bx0 + 14, bx1 - 14)):
        o.append(ink([(lx, y - 40), (lx, y)], 6, s + 5 + k, amp=0.4, sharp=True))
        o.append(ink([(lx, y - 100), (lx, y - 180 + 40 * k)], 6, s + 7 + k, amp=0.4, color=STEEL, sharp=True))
    o.append(ink([(bx0 + 30, y - 124), (bx1 - 30, y - 124)], 4, s + 9, amp=0.5, color=STEEL, sharp=True))
    ix = R.X(_far(R, left, 0.88) if not P else 0.86)
    o.append(ink([(ix, y), (ix, y - 300)], 4, s + 10, amp=0.4, color=STEEL, sharp=True))
    o.append(ink([(ix - 24, y - 300), (ix + 24, y - 300)], 4, s + 11, amp=0.4, color=STEEL, sharp=True))
    o.append(rect(ix + 8, y - 290, ix + 36, y - 230, s + 12, GLASS(R), INK, 3.5))
    o.append(ink([(ix - 24, y - 6), (ix + 24, y - 6)], 5, s + 13, amp=0.4, color=STEEL, sharp=True))
    mx, my = R.X(_far(R, left, 0.76) if not P else 0.5), R.Y(0.22 if not P else 0.24)
    o.append(rect(mx - 60, my - 40, mx + 60, my + 40, s + 20, DARK, INK, 4.5))
    ph = [(mx - 50 + k * 10, my + 10 * math.sin(k * 1.4 + t * 3) * (1 if k % 5 == 2 else 0.2)) for k in range(11)]
    o.append(ink(ph, 3, s + 21, amp=0.3, color=GREEN(R) if not R.night else "#4c9a5a", sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("library")
def library(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    sx0, sx1 = _piece(R, left, 0.44, 440)
    top = R.Y(0.08 if not P else 0.16)
    o = [rect(sx0, top, sx1, y, s + 1, WOOD, INK, 5)]
    r = random.Random(s)
    n = 4 if not P else 4
    for k in range(n):
        sy = _l(top, y, (k + 1) / (n + 0.2))
        o.append(ink([(sx0 + 6, sy), (sx1 - 6, sy + 2)], 5, s + 2 + k, amp=0.5, sharp=True))
        bx = sx0 + 18
        j = 0
        while bx < sx1 - 30:
            bw, bh = r.uniform(14, 26), r.uniform(46, 70)
            o.append(rect(bx, sy - bh, bx + bw, sy, s + 10 + j + 20 * k, ACCENTS[(j + k) % len(ACCENTS)] if not R.night else ("#3b4557", "#4a4855", "#5a5560")[j % 3], INK, 3))
            bx += bw + 3
            j += 1
    lx = R.X(_far(R, left, 0.86) if not P else 0.82)
    o.append(ink([(lx, y), (lx, y - 320)], 5, s + 40, amp=0.5, sharp=True))
    o.append(ink([(lx - 70, y - 320), (lx + 70, y - 320), (lx + 46, y - 380), (lx - 46, y - 380)], 4.5, s + 41, closed=True, amp=0.5, sharp=True, fill=GREEN(R) if not R.night else "#2f5a3a"))
    if R.night:
        o.append(_glow(lx, y - 300, 120, BULB, 0.16))
    o.append(rect(lx - 40, y - 12, lx + 40, y, s + 42, DARK, INK, 4))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("mine")
def mine(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    rock = "#5a5560" if not R.night else "#3a3742"
    o = [blob([(-20, -20), (W + 20, -20), (W + 20, R.Y(0.22)), (W * .78, R.Y(0.3)), (W * .5, R.Y(0.18)), (W * .22, R.Y(0.32)), (-20, R.Y(0.24))], s + 1, rock, 3.0, outline=INK, w=6)]
    xs = (0.28, 0.72) if not P else (0.12, 0.88)
    if not P:
        xs = (0.08, 0.42) if left else (0.58, 0.92)
    for k, fx in enumerate(xs):
        px = R.X(fx)
        o.append(rect(px - 18, R.Y(0.2), px + 18, y, s + 2 + k, BARK, INK, 5))
    o.append(rect(R.X(xs[0]) - 30, R.Y(0.2) - 30, R.X(xs[1]) + 30, R.Y(0.2), s + 4, BARK, INK, 5))
    o.append(ink([(-10, y - 10), (W + 10, y - 12)], 5, s + 5, amp=0.6, color=STEEL, sharp=True))
    o.append(ink([(-10, y + 14), (W + 10, y + 12)], 5, s + 6, amp=0.6, color=STEEL, sharp=True))
    cx0, cx1 = _piece(R, left, 0.28, 200)
    o.append(blob([(cx0, y - 110), (cx1, y - 110), (cx1 - 20, y - 26), (cx0 + 20, y - 26)], s + 10, DARK, 1.4, outline=INK, w=5, sharp=True))
    for k, wx in enumerate((cx0 + 40, cx1 - 40)):
        o.append(blob(circle_pts(wx, y - 14, 18, 12), s + 11 + k, STEEL, 1.0, outline=INK, w=4))
    for k in range(4):
        o.append(blob(circle_pts(_l(cx0 + 40, cx1 - 40, k / 3), y - 116 - 10 * (k % 2), 22, 10, ry=14), s + 13 + k, rock, 1.4))
    lx, ly = R.X(_far(R, left, 0.86) if not P else 0.84), R.Y(0.34 if not P else 0.4)
    o.append(ink([(lx, R.Y(0.2)), (lx, ly - 30)], 3.5, s + 20, amp=0.6))
    o.append(rect(lx - 14, ly - 30, lx + 14, ly + 20, s + 21, BULB, INK, 4))
    o.append(_glow(lx, ly, 100, BULB, 0.18))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("restaurant")
def restaurant(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = []
    wx0, wx1 = ((0.62, 0.9) if left else (0.1, 0.38)) if not P else (0.56, 0.9)
    o.append(R.window(wx0, 0.12 if not P else 0.2, wx1, 0.42 if not P else 0.4))
    tx0, tx1 = _piece(R, left, 0.4, 320)
    tx0, tx1 = tx0 + 30, tx1 - 30
    R.seats.append(("desk", tx0 - 60, tx1 + 60, y - 100, 0.0))
    cloth = "#fffdf6"
    o.append(blob([(tx0 - 14, y - 120), (tx1 + 14, y - 120), (tx1 + 6, y - 60), (tx0 - 6, y - 60)], s + 1, cloth, 1.2, outline=INK, w=4.5, sharp=True))
    o.append(ink([((tx0 + tx1) / 2, y - 60), ((tx0 + tx1) / 2, y)], 7, s + 2, amp=0.4, sharp=True))
    o.append(ink([((tx0 + tx1) / 2 - 40, y), ((tx0 + tx1) / 2 + 40, y)], 6, s + 3, amp=0.4, sharp=True))
    for k, cx in enumerate((tx0 - 40, tx1 + 40)):
        o.append(rect(cx - 24, y - 200, cx + 24, y - 100, s + 4 + k, ACCENTS[6] if not R.night else "#3b4557", INK, 4))
        o.append(rect(cx - 30, y - 104, cx + 30, y - 86, s + 6 + k, WOOD, INK, 4))
        o.append(ink([(cx - 22, y - 86), (cx - 22, y)], 5, s + 8 + k, amp=0.4, sharp=True))
        o.append(ink([(cx + 22, y - 86), (cx + 22, y)], 5, s + 10 + k, amp=0.4, sharp=True))
    mx = (tx0 + tx1) / 2
    o.append(ink([(mx, y - 120), (mx, y - 150)], 4, s + 12, amp=0.4, color="#fffdf6", sharp=True))
    o.append(_fire(R, mx, y - 150, t, 0.2))
    lx = mx
    o.append(ink([(lx, -10), (lx, R.Y(0.14 if not P else 0.08))], 3.5, s + 20, amp=0.4, sharp=True))
    o.append(blob([(lx - 44, R.Y(0.2 if not P else 0.14)), (lx + 44, R.Y(0.2 if not P else 0.14)), (lx + 16, R.Y(0.14 if not P else 0.08)), (lx - 16, R.Y(0.14 if not P else 0.08))], s + 21, R.spot if not R.night else "#3b4557", 1.2, outline=INK, w=4.5, sharp=True))
    if R.night:
        o.append(_glow(lx, R.Y(0.22 if not P else 0.16), 80, BULB, 0.16))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("subway")
def subway(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    ty0, ty1 = R.Y(0.06 if not P else 0.1), R.Y(0.56 if not P else 0.6)
    tile = "#e9e4d8" if not R.night else "#4a4855"
    o = [rect(-10, ty0, W + 10, ty1, s + 1, tile, INK, 4)]
    for k, ly in enumerate(range(int(ty0) + 44, int(ty1) - 10, 44)):
        o.append(ink([(-10, ly), (W + 10, ly + 1)], 2.5, s + 2 + k, amp=0.4, color=INK_SOFT, opacity=0.5, sharp=True))
    o.append(rect(-10, _l(ty0, ty1, 0.4) - 12, W + 10, _l(ty0, ty1, 0.4) + 12, s + 8, ACCENTS[0] if not R.night else "#3f8f93", INK, 3.5))
    o.append(rect(-10, y - 14, W + 10, y - 2, s + 9, R.spot if not R.night else BULB, INK, 3.5))
    bx0, bx1 = _piece(R, left, 0.36, 300)
    R.seats.append(("sofa", bx0 + 20, bx1 - 20, y - 80, 0.4))
    o.append(rect(bx0, y - 92, bx1, y - 72, s + 10, STEEL, INK, 4.5))
    o.append(rect(bx0 + 10, y - 150, bx1 - 10, y - 130, s + 11, STEEL, INK, 4.5))
    for k, lx in enumerate((bx0 + 30, bx1 - 30)):
        o.append(ink([(lx, y - 150), (lx, y)], 6, s + 12 + k, amp=0.4, sharp=True))
    sx = R.X(_far(R, left, 0.84) if not P else 0.82)
    o.append(ink([(sx, ty1), (sx, y)], 8, s + 20, amp=0.4, color=INK_SOFT, sharp=True))
    o.append(blob(circle_pts(sx, R.Y(0.3 if not P else 0.36), 40, 16), s + 21, RED, 1.2, outline=INK, w=4.5))
    o.append(ink([(sx - 20, R.Y(0.3 if not P else 0.36) + 18), (sx - 20, R.Y(0.3 if not P else 0.36) - 18), (sx, R.Y(0.3 if not P else 0.36) + 4), (sx + 20, R.Y(0.3 if not P else 0.36) - 18), (sx + 20, R.Y(0.3 if not P else 0.36) + 18)], 5, s + 22, amp=0.4, color="#fffdf6", sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("throneroom")
def throneroom(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = [_stone_wall(R, 7, 0.05, 0.5)]
    xs = ((0.12, 0.4) if left else (0.6, 0.88)) if not P else (0.1, 0.9)
    for k, fx in enumerate(xs):
        px = R.X(fx)
        o.append(rect(px - 20, -10, px + 20, y, s + 1 + k, STONE if not R.night else "#6a6b68", INK, 5))
    gold = R.spot if not R.night else "#a8872f"
    tx0, tx1 = _piece(R, left, 0.3, 200)
    tx = (tx0 + tx1) / 2
    tw = min(90, (tx1 - tx0) / 2)
    R.seats.append(("sofa", tx - tw + 30, tx + tw - 30, y - 110, 0.9))
    o.append(rect(tx - tw - 40, y - 30, tx + tw + 40, y, s + 10, STONE if not R.night else "#6a6b68", INK, 4.5))
    o.append(blob([(tx - tw, y - 30), (tx + tw, y - 30), (tx + tw, y - 300), (tx, y - 340), (tx - tw, y - 300)], s + 11, gold, 1.2, outline=INK, w=5, sharp=True))
    o.append(rect(tx - tw + 16, y - 260, tx + tw - 16, y - 110, s + 12, RED if not R.night else "#6a2e2a", INK, 4))
    o.append(rect(tx - tw + 10, y - 120, tx + tw - 10, y - 90, s + 13, RED if not R.night else "#6a2e2a", INK, 4))
    for k, ax in enumerate((tx - tw - 10, tx + tw + 10)):
        o.append(rect(ax - 12, y - 130, ax + 12, y - 30, s + 14 + k, gold, INK, 4))
    cx0, cx1 = (tx + tw + 40, W + 10) if (left or P) else (-10, tx - tw - 40)
    o.append(rect(cx0, y - 8, cx1, y + 30, s + 20, RED if not R.night else "#6a2e2a", INK, 4))
    bx = R.X(_far(R, left, 0.76) if not P else 0.5)
    by = R.Y(0.06 if not P else 0.1)
    o.append(ink([(bx - 44, by), (bx + 44, by - 2)], 6, s + 30, amp=0.6, sharp=True))
    o.append(blob([(bx - 36, by + 4), (bx + 36, by + 4), (bx + 36, by + 150), (bx, by + 190), (bx - 36, by + 150)], s + 31, ACCENTS[7] if not R.night else "#3b4557", 1.2, outline=INK, w=4.5, sharp=True))
    o.append(blob(circle_pts(bx, by + 80, 20, 12), s + 32, gold, 1.0))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("warehouse")
def warehouse(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    wy0, wy1 = R.Y(0.06 if not P else 0.1), R.Y(0.16 if not P else 0.18)
    o = []
    for k, fx in enumerate(range(0, 100, 25) if not P else range(0, 100, 50)):
        x0, x1 = R.X(fx / 100 + 0.02), R.X(fx / 100 + (0.23 if not P else 0.46))
        o.append(rect(x0, wy0, x1, wy1, s + 1 + k, GLASS(R), INK, 4))
    o.append(ink([(-10, wy1 + 20), (W + 10, wy1 + 22)], 6, s + 6, amp=0.5, color=STEEL, sharp=True))
    rx0, rx1 = _piece(R, left, 0.44, 440)
    top = R.Y(0.28 if not P else 0.34)
    o.append(ink([(rx0, top), (rx0, y)], 8, s + 10, amp=0.4, color=ACCENTS[1] if not R.night else STEEL, sharp=True))
    o.append(ink([(rx1, top), (rx1, y)], 8, s + 11, amp=0.4, color=ACCENTS[1] if not R.night else STEEL, sharp=True))
    r = random.Random(s)
    for k in range(3):
        sy = _l(top, y, (k + 1) / 3.0) - 6
        o.append(ink([(rx0, sy), (rx1, sy + 2)], 6, s + 12 + k, amp=0.5, color=ACCENTS[1] if not R.night else STEEL, sharp=True))
        bx = rx0 + 20
        j = 0
        while bx < rx1 - 60:
            bw = r.uniform(60, 110)
            bh = r.uniform(50, 90)
            if bx + bw > rx1 - 10:
                break
            o.append(rect(bx, sy - bh, bx + bw, sy - 4, s + 20 + j + 5 * k, WOOD, INK, 4))
            o.append(ink([(bx + 10, sy - bh + 12), (bx + bw - 10, sy - 14)], 3, s + 30 + j + 5 * k, amp=0.5, color=INK_SOFT, sharp=True))
            bx += bw + r.uniform(8, 30)
            j += 1
    dx = R.X(_far(R, left, 0.84) if not P else 0.84)
    o.append(rect(dx - 90, wy1 + 40, dx + 90, y, s + 40, STEEL if not R.night else "#6a6b78", INK, 5))
    for k, ly in enumerate(range(int(wy1) + 70, int(y) - 20, 40)):
        o.append(ink([(dx - 86, ly), (dx + 86, ly + 1)], 3, s + 41 + k, amp=0.4, color=INK_SOFT, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


# ------------------------------------------------------------------ outdoors
@room("canopy")
def canopy(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    far = "#c9d2b8" if not R.night else "#4a5548"
    o = [blob([(-20, R.Y(0.5)), (W + 20, R.Y(0.5)), (W + 20, R.DH + 20), (-20, R.DH + 20)], s + 1, far, 2.0, opacity=0.6)]
    r = random.Random(s)
    for k in range(7 if not P else 5):
        tx, tb = r.uniform(0, W), r.uniform(R.Y(0.94), R.DH + 10)
        o.append(blob([(tx - 20, tb), (tx + 20, tb), (tx, tb - 34)], s + 2 + k, GREEN(R), 1.5, opacity=0.5))
    green = GREEN(R)
    o.append(taper((-20, y + 30), (W + 20, y - 26), 70, 40, s + 10, BARK))
    b1 = (0.3, 0.2) if left else (0.7, 0.8)
    b2 = (0.9, 0.98) if left else (0.1, 0.02)
    if P:
        b1, b2 = (0.22, 0.12), (0.84, 0.9)
    o.append(taper((W * b1[0], y + 4), (W * b1[1], R.Y(0.32)), 34, 12, s + 11, BARK))
    o.append(taper((W * b2[0], y - 4), (W * b2[1], R.Y(0.26)), 30, 10, s + 12, BARK))
    for k, (fx, fyy, rr) in enumerate(((0.06, 0.06, 150), (0.4, 0.02, 130), (0.78, 0.08, 160), (0.95, 0.3, 110), (0.02, 0.36, 100), (0.5, 0.12, 90))):
        o.append(blob(circle_pts(R.X(fx), R.Y(fyy), rr, 18, ry=rr * .55), s + 20 + k, green if k % 2 else ("#3f6f4f" if not R.night else "#233a2c"), 3.0))
    o.append(ink([(-20, y + 4), (W + 20, y - 8)], 4, s + 30, amp=1.4, color=INK_SOFT, opacity=0.5))
    return "\n".join(o)


@room("construction")
def construction(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    W, y = R.DW, R.Y(gy)
    o = [_sun(R, 0.5 if not P else 0.22, 0.14)] if not R.night else [_stars(R, t, 24, 0.5)]
    o.append(_ground(R, gy, "#c9bda0" if not R.night else "#5a5a52"))
    fx0, fx1 = _piece(R, left, 0.4, 340)
    top = R.Y(0.16 if not P else 0.3)
    col = STEEL if not R.night else "#6a6b78"
    n = 3 if not P else 2
    for k in range(n + 1):
        px = _l(fx0, fx1, k / n)
        o.append(ink([(px, y + 20), (px, top)], 7, s + 1 + k, amp=0.5, color=col, sharp=True))
    for k in range(3):
        ly = _l(top, y + 20, k / 3)
        o.append(ink([(fx0, ly), (fx1, ly + 2)], 6, s + 6 + k, amp=0.5, color=col, sharp=True))
    cx = R.X(_far(R, left, 0.86) if not P else 0.84)
    ct = R.Y(0.06 if not P else 0.12)
    d = -1 if (cx > W / 2) else 1
    o.append(ink([(cx, y + 20), (cx, ct)], 9, s + 10, amp=0.5, color=R.spot if not R.night else BULB, sharp=True))
    o.append(ink([(cx - 30 * d, ct + 10), (cx + 240 * d, ct + 12)], 8, s + 11, amp=0.5, color=R.spot if not R.night else BULB, sharp=True))
    for k in range(6):
        jx = cx + (10 + 38 * k) * d
        o.append(ink([(jx, ct + 12), (jx + 19 * d, ct - 10), (jx + 38 * d, ct + 12)], 3, s + 12 + k, amp=0.4, color=INK_SOFT, sharp=True))
    hx = cx + (150 + 16 * math.sin(t * 0.8)) * d
    o.append(ink([(hx, ct + 12), (hx, ct + 130)], 3, s + 20, amp=0.4, sharp=True))
    o.append(ink([(hx - 10, ct + 130), (hx, ct + 150), (hx + 10, ct + 130)], 4, s + 21, amp=0.5))
    for k in range(2):
        ox = R.X(_far(R, left, 0.7) + (0.06 if left else -0.06) * k) if not P else R.X(0.66 + 0.09 * k)
        o.append(blob([(ox - 22, y + 46), (ox + 22, y + 46), (ox + 8, y - 2), (ox - 8, y - 2)], s + 30 + k, ACCENTS[1] if not R.night else "#8a5a3a", 1.2, outline=INK, w=4, sharp=True))
    return "\n".join(o)


@room("desert")
def desert(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    W, y = R.DW, R.Y(gy)
    sand = "#efd9a2" if not R.night else "#6e6650"
    dune = "#e4c384" if not R.night else "#5a5340"
    o = [_sun(R, 0.22 if left else 0.78, 0.16)] if not R.night else [_stars(R, t, 30, 0.55), _sun(R, 0.22 if left else 0.78, 0.16)]
    o.append(blob([(-40, y + 10), (W * .2, R.Y(gy - 0.16)), (W * .55, R.Y(gy - 0.04)), (W * .8, R.Y(gy - 0.2)), (W + 40, R.Y(gy - 0.06)), (W + 40, y + 10)], s + 1, dune, 3.0))
    o.append(_ground(R, gy, sand, line=False))
    o.append(ink([(-10, y), (W * .3, y - 8), (W * .6, y + 4), (W + 10, y - 4)], 4, s + 2, amp=1.2, color=INK_SOFT, opacity=0.6))
    cx = R.X(_far(R, left, 0.84) if not P else 0.84)
    base = R.Y(0.86 if not P else 0.82)
    green = GREEN(R)
    o.append(taper((cx, base), (cx, base - 260 if not P else base - 220), 46, 34, s + 10, green))
    o.append(taper((cx - 16, base - 150), (cx - 76, base - 190), 30, 22, s + 11, green))
    o.append(taper((cx - 76, base - 180), (cx - 76, base - 250), 28, 22, s + 12, green))
    o.append(taper((cx + 16, base - 110), (cx + 66, base - 140), 28, 22, s + 13, green))
    o.append(taper((cx + 66, base - 130), (cx + 66, base - 200), 26, 20, s + 14, green))
    for k in range(3):
        rx = R.X((0.1 + 0.12 * k) if (left or P) else (0.9 - 0.12 * k))
        o.append(ink([(rx - 60, y + 90 + 26 * k), (rx - 20, y + 84 + 26 * k), (rx + 20, y + 94 + 26 * k), (rx + 60, y + 88 + 26 * k)], 3, s + 20 + k, amp=0.8, color=INK_SOFT, opacity=0.5))
    return "\n".join(o)


@room("playground")
def playground(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    W, y = R.DW, R.Y(gy)
    o = [R.horizon(gy, grass=True)]
    base = R.Y(0.86 if not P else 0.82)
    sx0, sx1 = _piece(R, left, 0.4, 340)
    top = R.Y(0.24 if not P else 0.4)
    col = R.spot if not R.night else "#3b4557"
    o.append(ink([(sx0 - 30, base), (sx0 + 20, top)], 8, s + 1, amp=0.5, color=col, sharp=True))
    o.append(ink([(sx0 + 70, base), (sx0 + 20, top)], 8, s + 2, amp=0.5, color=col, sharp=True))
    o.append(ink([(sx1 - 70, base), (sx1 - 20, top)], 8, s + 3, amp=0.5, color=col, sharp=True))
    o.append(ink([(sx1 + 30, base), (sx1 - 20, top)], 8, s + 4, amp=0.5, color=col, sharp=True))
    o.append(ink([(sx0 + 10, top), (sx1 - 10, top - 2)], 9, s + 5, amp=0.5, color=col, sharp=True))
    for k in range(2):
        cx = _l(sx0 + 60, sx1 - 60, k)
        sw = 18 * math.sin(t * 1.8 + k * 2.2)
        o.append(ink([(cx - 22, top), (cx - 22 + sw, base - 70)], 3, s + 10 + k, amp=0.4, sharp=True))
        o.append(ink([(cx + 22, top), (cx + 22 + sw, base - 70)], 3, s + 12 + k, amp=0.4, sharp=True))
        o.append(rect(cx - 30 + sw, base - 76, cx + 30 + sw, base - 62, s + 14 + k, DARK, INK, 4))
    lx = R.X(_far(R, left, 0.84) if not P else 0.84)
    d = -1 if lx > W / 2 else 1
    o.append(ink([(lx - 90 * d, base), (lx + 20 * d, base - 200)], 8, s + 20, amp=0.4, color=STEEL, sharp=True))
    o.append(blob([(lx + 20 * d, base - 200), (lx + 60 * d, base - 200), (lx + 60 * d, base - 140), (lx - 60 * d, base - 24), (lx - 100 * d, base - 8)], s + 21, RED if not R.night else "#7a3a30", 1.2, outline=INK, w=4.5, sharp=True))
    o.append(ink([(lx + 20 * d, base - 200), (lx + 20 * d, base)], 6, s + 22, amp=0.4, color=STEEL, sharp=True))
    o.append(ink([(lx + 60 * d, base - 200), (lx + 60 * d, base)], 6, s + 23, amp=0.4, color=STEEL, sharp=True))
    return "\n".join(o)


@room("rooftop")
def rooftop(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = [_sun(R, 0.22 if left else 0.78, 0.14)] if not R.night else [_stars(R, t, 30, 0.5)]
    r = random.Random(s)
    x = -20
    k = 0
    wall = LIGHT if not R.night else "#4a4855"
    while x < W + 40:
        w, h = r.uniform(70, 150), r.uniform(R.DH * 0.1, R.DH * 0.34)
        o.append(rect(x, y - 60 - h, x + w, y - 60, s + 100 + k, wall, INK, 4, 1.0))
        for wy in range(int(y - 60 - h + 20), int(y - 80), 34):
            for wx in range(int(x + 14), int(x + w - 20), 30):
                if r.random() < (0.5 if R.night else 0.2):
                    o.append(rect(wx, wy, wx + 14, wy + 18, s + wx + wy, R.spot if not R.night else BULB, None, 0, 0.5))
        x += w + r.uniform(10, 40)
        k += 1
    o.append(rect(-10, y - 60, W + 10, y, s + 1, STONE if not R.night else "#5a5a62", INK, 5))
    o.append(_ground(R, fy, "#8d8a95" if not R.night else "#3c3a42"))
    tx0, tx1 = _piece(R, left, 0.26, 180)
    tx = (tx0 + tx1) / 2
    tw = (tx1 - tx0) / 2
    top = R.Y(0.16 if not P else 0.32)
    for k, lx in enumerate((tx - tw + 10, tx + tw - 10)):
        o.append(ink([(lx, y - 60), (lx, top + 120)], 6, s + 10 + k, amp=0.4, sharp=True))
    o.append(blob([(tx - tw, top + 40), (tx + tw, top + 40), (tx + tw - 10, top + 150), (tx - tw + 10, top + 150)], s + 12, WOOD, 1.2, outline=INK, w=5, sharp=True))
    o.append(blob([(tx - tw - 8, top + 40), (tx + tw + 8, top + 40), (tx, top - 10)], s + 13, DARK, 1.2, outline=INK, w=4.5, sharp=True))
    ax = R.X(_far(R, left, 0.86) if not P else 0.84)
    o.append(rect(ax - 50, y - 70, ax + 50, y, s + 20, STEEL if not R.night else "#6a6b78", INK, 4.5))
    o.append(ink(circle_pts(ax, y - 36, 22, 14), 4, s + 21, closed=True, amp=0.5, sharp=True))
    return "\n".join(o)


@room("shelter")
def shelter(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    W, y = R.DW, R.Y(gy)
    o = [] if not R.night else [_stars(R, t, 24, 0.5)]
    o.append(_ground(R, gy, "#c9bda0" if not R.night else "#5a5a52"))
    sx0, sx1 = _piece(R, left, 0.42, 380)
    base = R.Y(0.86 if not P else 0.82)
    top = R.Y(0.26 if not P else 0.42)
    hi, lo = (sx1, sx0) if (left or P) else (sx0, sx1)
    lt = base - 90
    o.append(blob([(hi, top), (lo, lt), (lo, base), (hi, base)], s + 2, "#6f5540" if not R.night else "#3c3028", 2.0, opacity=0.35, sharp=True))
    for k in range(6):
        f = (k + 0.5) / 6
        bx, by = _l(hi, lo, f), _l(top, lt, f)
        o.append(ink([(bx, by + 4), (bx + 6, base + 4)], 5, s + 3 + k, amp=1.4, color=BARK))
    o.append(ink([(hi, base + 4), (hi, top)], 10, s + 1, amp=0.8, color=BARK, sharp=True))
    o.append(ink([(lo, base + 4), (lo, lt)], 9, s + 9, amp=0.8, color=BARK, sharp=True))
    o.append(taper((hi + (-24 if hi < lo else 24), top + 12), (lo + (30 if hi < lo else -30), lt - 14), 30, 20, s + 10, BARK))
    o.append(taper((hi + (-24 if hi < lo else 24), top - 2), (lo + (30 if hi < lo else -30), lt - 28), 14, 8, s + 11, "#6f5540"))
    for k in range(3):
        rx = lo + (30 if hi > lo else -30) * (k - 1)
        o.append(blob(circle_pts(rx, base - 6 - 18 * (k % 2), 18, 12, ry=12), s + 20 + k, STONE if not R.night else "#6a6b68", 1.4, outline=INK, w=3.5))
    tx = R.X(_far(R, left, 0.9) if not P else 0.9)
    o.append(taper((tx, base + 10), (tx + 10, R.Y(0.2 if not P else 0.36)), 30, 12, s + 30, BARK))
    o.append(ink([(tx + 4, R.Y(0.4 if not P else 0.5)), (tx - 60, R.Y(0.32 if not P else 0.44))], 7, s + 31, amp=1.2, color=BARK))
    o.append(ink([(tx + 6, R.Y(0.3 if not P else 0.42)), (tx + 50, R.Y(0.24 if not P else 0.38))], 6, s + 32, amp=1.2, color=BARK))
    return "\n".join(o)


@room("sky")
def sky(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    o = [rect(-10, -10, W + 10, R.DH + 10, s + 1, SKY(R), None, 0, amp=0.0)]
    if R.night:
        o.append(_stars(R, t, 40, 0.7))
    o.append(_sun(R, 0.2 if left else 0.8, 0.14))
    white = "#fffdf6" if not R.night else "#8f97a8"
    r = random.Random(s)
    for k, (fx, fyy, rr) in enumerate(((0.12, 0.3, 90), (0.86, 0.36, 110), (0.5, 0.1, 70), (0.3, 0.56, 60), (0.72, 0.62, 76))):
        cx, cy = R.X(fx) + 10 * math.sin(t * 0.5 + k), R.Y(fyy)
        pts = [(cx - rr, cy + rr * .3), (cx - rr * .6, cy - rr * .2), (cx - rr * .2, cy - rr * .5), (cx + rr * .3, cy - rr * .4), (cx + rr * .8, cy - rr * .1), (cx + rr, cy + rr * .3)]
        o.append(blob(pts, s + 2 + k, white, 2.5, outline=INK, w=4))
    cy = y + 20
    pts = [(-40, cy + 80), (-40, cy + 10), (W * .1, cy - 30), (W * .25, cy - 10), (W * .4, cy - 50), (W * .55, cy - 20), (W * .7, cy - 60), (W * .85, cy - 16), (W + 40, cy - 40), (W + 40, cy + 80)]
    o.append(blob(pts, s + 10, white, 3.0, outline=INK, w=5))
    o.append(blob([(-40, R.DH + 20), (-40, cy + 40), (W * .5, cy + 60), (W + 40, cy + 30), (W + 40, R.DH + 20)], s + 11, white, 3.0))
    bx, by = R.X(_far(R, left, 0.7) if not P else 0.7), R.Y(0.24 if not P else 0.3)
    for k in range(3):
        px, py = bx + 40 * k, by + 24 * (k % 2)
        o.append(ink([(px - 14, py), (px, py - 8 - 4 * math.sin(t * 6 + k)), (px + 14, py)], 3, s + 20 + k, amp=0.4))
    return "\n".join(o)


@room("square")
def square(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    wall = LIGHT if not R.night else "#4a4855"
    by = R.Y(0.08 if not P else 0.14)
    o = [rect(-10, by, W + 10, y - 40, s + 1, wall, INK, 5)]
    for k, fx in enumerate((0.34, 0.66) if not P else (0.5,)):
        o.append(ink([(R.X(fx), by), (R.X(fx), y - 40)], 5, s + 2 + k, amp=0.5, color=INK_SOFT, sharp=True))
    r = random.Random(s)
    for k, wx in enumerate(range(int(R.X(0.05)), int(W) - 70, 150 if not P else 170)):
        wy = by + 50
        o.append(rect(wx, wy, wx + 60, wy + 90, s + 10 + k, R.spot if (R.night and r.random() < 0.5) else GLASS(R), INK, 4))
        o.append(ink([(wx + 30, wy), (wx + 30, wy + 90)], 3, s + 20 + k, amp=0.4, sharp=True))
        o.append(ink([(wx - 8, wy + 92), (wx + 68, wy + 92)], 4, s + 30 + k, amp=0.4, sharp=True))
    o.append(_ground(R, fy - 0.045, "#d5cfc0" if not R.night else "#4a4855", line=False))
    o.append(ink([(-10, y - 40), (W + 10, y - 42)], 4, s + 30, amp=0.6, color=INK_SOFT, sharp=True))
    fx0, fx1 = _piece(R, left, 0.44, 440)
    fx = (fx0 + fx1) / 2
    fw = (fx1 - fx0) / 2
    stone = STONE if not R.night else "#6a6b68"
    o.append(blob(circle_pts(fx, y - 30, fw, 18, ry=36), s + 31, stone, 1.2, outline=INK, w=5, sharp=True))
    o.append(blob(circle_pts(fx, y - 44, fw - 20, 18, ry=20), s + 32, WATER(R), 1.5))
    o.append(rect(fx - 18, y - 200, fx + 18, y - 44, s + 33, stone, INK, 4.5))
    o.append(blob(circle_pts(fx, y - 190, fw * .4, 16, ry=14), s + 34, stone, 1.2, outline=INK, w=4, sharp=True))
    o.append(blob(circle_pts(fx, y - 196, fw * .4 - 12, 16, ry=6), s + 38, WATER(R), 1.0))
    for k, d in enumerate((-1, 1)):
        ph = 6 * math.sin(t * 4 + k)
        o.append(ink([(fx + 10 * d, y - 210), (fx + 40 * d, y - 260 + ph), (fx + fw * .7 * d, y - 190 + ph), (fx + fw * .85 * d, y - 60)], 6, s + 35 + k, amp=1.0, color=WATER(R)))
    o.append(ink([(fx - 6, y - 210), (fx + 4, y - 270 - 6 * math.sin(t * 4))], 6, s + 37, amp=0.8, color=WATER(R)))
    lx = R.X(_far(R, left, 0.86) if not P else 0.86)
    o.append(ink([(lx, y - 40), (lx, R.Y(0.32 if not P else 0.42))], 6, s + 40, amp=0.5, sharp=True))
    o.append(blob(circle_pts(lx, R.Y(0.3 if not P else 0.4), 16, 12), s + 41, BULB if R.night else LIGHT, 1.0, outline=INK, w=4))
    if R.night:
        o.append(_glow(lx, R.Y(0.3 if not P else 0.4), 80, BULB, 0.18))
    return "\n".join(o)


@room("underwater")
def underwater(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    W, y = R.DW, R.Y(fy)
    deep = "#2f5a78" if not R.night else "#1d2f44"
    o = [rect(-10, -10, W + 10, R.DH + 10, s + 1, deep, None, 0, amp=0.0)]
    for k in range(3):
        rx = R.X(0.2 + 0.3 * k)
        o.append(ink([(rx, -20), (rx + 120, y + 40)], 30, s + 2 + k, amp=0.3, color="#cfe6f2", opacity=0.08, sharp=True))
    o.append(_ground(R, fy, "#c9b98a" if not R.night else "#5a5340", line=False))
    o.append(ink([(-10, y), (W * .3, y - 6), (W * .6, y + 4), (W + 10, y - 2)], 4, s + 5, amp=1.2, color=INK_SOFT, opacity=0.6))
    green = "#3f8f93" if not R.night else "#2b5a5c"
    xs = ((0.06, 0.14, 0.24) if left else (0.76, 0.86, 0.94)) if not P else (0.06, 0.14, 0.9)
    for k, fx in enumerate(xs):
        x = R.X(fx)
        sway = 18 * math.sin(t * 1.4 + k)
        h = 200 + 60 * (k % 2)
        o.append(ink([(x, y + 10), (x + sway * .4, y - h * .4), (x - sway * .4, y - h * .7), (x + sway, y - h)], 10, s + 10 + k, amp=1.5, color=green))
    fx0 = R.X(_far(R, left, 0.84) if not P else 0.82)
    fxx, fyy = fx0 + 20 * math.sin(t * 0.7), R.Y(0.3 if not P else 0.36) + 10 * math.sin(t * 1.1)
    d = -1 if fx0 > W / 2 else 1
    o.append(blob([(fxx - 40 * d, fyy), (fxx - 10 * d, fyy - 22), (fxx + 30 * d, fyy - 6), (fxx + 50 * d, fyy - 22), (fxx + 50 * d, fyy + 22), (fxx + 30 * d, fyy + 6), (fxx - 10 * d, fyy + 22)], s + 20, R.spot if not R.night else BULB, 1.2, outline=INK, w=4))
    o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>' % (fxx - 26 * d, fyy - 4, INK))
    r = random.Random(s)
    for k in range(8):
        bx = r.uniform(0.05, 0.35) if (left or P) else r.uniform(0.65, 0.95)
        by = (r.random() * R.DH - t * 40 - k * 60) % (R.DH + 40) - 20
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#cfe6f2" stroke-width="2.5" opacity="0.6"/>' % (R.X(bx) + 6 * math.sin(t * 2 + k), by, 4 + (k % 3) * 3))
    return "\n".join(o)
