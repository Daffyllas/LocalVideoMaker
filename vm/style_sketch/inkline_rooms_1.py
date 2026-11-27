# -*- coding: utf-8 -*-
"""More places a script can name, drawn in the Inkline look (batch 1).

Same contract as inkline_rooms.py: a room is a function of (R, t, left) that
returns SVG, registered with @room("name"). R is an inkline.Room (R.X/R.Y take
fractions of the design size, R.P is portrait, R.night, R.spot is the one spot
colour, R.seats collects ("sofa"|"bed"|"desk", x0, x1, seat_y, depth)). `t` is
seconds for anything that moves; `left` is True when the cast stands on the
right, so big furniture goes on the left.

Rooms here: airport, bathroom, bunker, calisthenics, cardio, cinema,
controlroom, creek, duckingpond, explain, garage, highway, hotel, marketsquare,
monastery, powerstation, riverbank, school, shop, snow, station, supermarket,
track, village.

The look: warm empty paper, three to six confident ink shapes, one spot colour
(a second muted accent at most), `sharp=True` for anything built by people and
smooth for anything grown, and a floor line the person stands on
(Y(0.885) landscape, Y(0.83) portrait).
"""
import math, random
from inkline import (room, ink, blob, rect, circle_pts, taper, INK, INK_SOFT, PAPER, PAPER_LIGHT, SHADOW, RED, ACCENTS)

WOOD, DARK, LIGHT, STONE, BULB = "#c9a978", "#2b2a33", "#e9e4d8", "#d5cfc0", "#f0c95c"
WATER = lambda R: "#4a5f75" if R.night else "#8fb5c9"
GLASS = lambda R: "#3b4557" if R.night else "#d9e6ea"


def _l(a, b, t):
    return a + (b - a) * t


def _floor_f(R):
    """Where the person stands."""
    return 0.83 if R.P else 0.885


def _side(R, left, w=0.42):
    """x0, x1 fractions for a big piece of furniture, away from the cast."""
    if R.P:
        return 0.06, 0.06 + w * 1.1
    return (0.05, 0.05 + w) if left else (0.95 - w, 0.95)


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


# ------------------------------------------------------------------ indoors
@room("airport")
def airport(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    x0, x1, y0, y1 = R.X(0.05), R.X(0.95), R.Y(0.08), R.Y(0.4 if not P else 0.34)
    o = [rect(x0, y0, x1, y1, s + 1, GLASS(R), INK, 5)]
    for k in range(1, 4 if not P else 3):
        mx = _l(x0, x1, k / (4 if not P else 3))
        o.append(ink([(mx, y0), (mx, y1)], 4, s + 2 + k, amp=0.8, sharp=True))
    o.append(_sun(R, 0.8 if not P else 0.76, 0.17))
    px, py = _l(x0, x1, 0.28), _l(y0, y1, 0.42)
    body = PAPER if R.night else "#fffdf6"
    o.append(blob([(px - 26, py - 6), (px + 4, py - 42), (px + 16, py - 42), (px + 8, py - 6)], s + 9, body, 1.0, outline=INK, w=3, sharp=True))
    o.append(blob([(px - 80, py), (px - 60, py - 10), (px + 60, py - 10), (px + 86, py - 2), (px + 60, py + 10), (px - 60, py + 10)], s + 8, body, 1.0, outline=INK, w=3.5, sharp=True))
    o.append(blob([(px - 8, py + 4), (px + 30, py + 4), (px + 4, py + 34), (px - 16, py + 34)], s + 10, body, 1.0, outline=INK, w=3, sharp=True))
    sx0, sx1 = _side(R, left, 0.4)
    sx0, sx1, y = R.X(sx0), R.X(sx1), R.Y(fy)
    R.seats.append(("sofa", sx0 + 30, sx1 - 30, y - 62, 0.8))
    o.append(ink([(sx0, y - 62), (sx1, y - 64)], 7, s + 20, amp=0.8, sharp=True))
    n = 3
    for k in range(n):
        cx = _l(sx0 + 40, sx1 - 40, k / (n - 1))
        o.append(rect(cx - 36, y - 118, cx + 36, y - 62, s + 21 + k, DARK, INK, 4))
        o.append(rect(cx - 40, y - 68, cx + 40, y - 48, s + 25 + k, DARK, INK, 4))
    o.append(ink([(sx0 + 30, y - 48), (sx0 + 30, y)], 6, s + 30, sharp=True))
    o.append(ink([(sx1 - 30, y - 48), (sx1 - 30, y)], 6, s + 31, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("bathroom")
def bathroom(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    ty = R.Y(0.5 if not P else 0.56)
    o = [ink([(0, ty), (R.DW, ty - 2)], 7, s + 1, amp=0.8, color=R.spot, sharp=True)]
    tx0, tx1 = _side(R, left, 0.42)
    tx0, tx1, y = R.X(tx0), R.X(tx1), R.Y(fy)
    mx, my = (tx0 + tx1) / 2, R.Y(0.24 if not P else 0.3)
    o.append(blob(circle_pts(mx, my, 62, 20), s + 2, GLASS(R), 1.0, outline=INK, w=5))
    o.append(ink([(mx - 80, my + 84), (mx + 80, my + 82)], 5, s + 3, amp=0.8, sharp=True))
    o.append(blob([(tx0, y - 130), (tx1, y - 130), (tx1 - 16, y - 12), (tx0 + 16, y - 12)], s + 4, "#fffdf6", 1.2, outline=INK, w=5, sharp=True))
    o.append(ink([(tx0 + 20, y - 130), (tx1 - 20, y - 132)], 4, s + 5, amp=0.6, color=INK_SOFT, sharp=True))
    o.append(ink([(tx0 + 40, y - 12), (tx0 + 40, y)], 5, s + 6, sharp=True))
    o.append(ink([(tx1 - 40, y - 12), (tx1 - 40, y)], 5, s + 7, sharp=True))
    tapx = tx1 - 60
    o.append(ink([(tapx, y - 130), (tapx, y - 172), (tapx + 30, y - 172), (tapx + 30, y - 156)], 5, s + 8, amp=0.6, sharp=True))
    wx = mx + 110
    o.append(ink([(wx - 10, my + 60), (wx + 60, my + 58)], 5, s + 9, amp=0.6, sharp=True))
    o.append(rect(wx, my + 60, wx + 50, my + 150, s + 10, R.spot, INK, 4))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("bunker")
def bunker(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    cy = R.Y(0.1)
    o = [rect(-10, -10, R.DW + 10, cy, s + 1, "#5a5560", INK, 6)]
    py = cy + 36
    o.append(ink([(0, py), (R.X(0.62), py + 2), (R.X(0.66), py + 30), (R.DW, py + 32)], 9, s + 2, amp=0.8, color=INK_SOFT, sharp=True))
    o.append(ink([(R.X(0.25), cy), (R.X(0.25), py)], 5, s + 3, sharp=True))
    o.append(ink([(R.X(0.85), cy), (R.X(0.85), py + 30)], 5, s + 4, sharp=True))
    bx = R.X((0.74 if left else 0.26) if not P else 0.25)
    by = R.Y(0.3 if not P else 0.28)
    o.append(ink([(bx, cy), (bx, by - 20)], 3, s + 5, amp=0.6, sharp=True))
    o.append('<circle cx="%.1f" cy="%.1f" r="60" fill="%s" opacity="0.2"/>' % (bx, by, BULB))
    o.append(blob(circle_pts(bx, by, 20, 14), s + 6, BULB, 1.0, outline=INK, w=4))
    dx0, dx1 = _side(R, left, 0.22)
    dx0, dx1, y = R.X(dx0), R.X(dx1), R.Y(fy)
    dw = min(dx1 - dx0, 200)
    dx1 = dx0 + dw
    o.append(rect(dx0, y - 290, dx1, y, s + 7, "#7a7680", INK, 6))
    o.append(rect(dx0 + 14, y - 276, dx1 - 14, y - 14, s + 8, "#7a7680", INK, 3.5))
    hx, hy = (dx0 + dx1) / 2, y - 150
    o.append(ink(circle_pts(hx, hy, 34, 16), 5, s + 9, closed=True, amp=0.8))
    o.append(ink([(hx - 34, hy), (hx + 34, hy)], 4, s + 10, sharp=True))
    o.append(ink([(hx, hy - 34), (hx, hy + 34)], 4, s + 11, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("cardio")
def cardio(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    o = [R.window(0.6 if left else 0.08, 0.1, 0.92 if left else 0.4, 0.42) if not P else R.window(0.5, 0.08, 0.92, 0.32)]
    x0, x1 = _side(R, left, 0.38)
    x0, x1, y = R.X(x0), R.X(x1), R.Y(fy)
    far = left and not P                      # upright on the side away from the cast
    bx0, bx1, ux, d = x0, x1, (x1 - 20 if far else x0 + 20), (1 if far else -1)
    o.append(blob([(bx0, y - 34), (bx1, y - 46), (bx1, y - 6), (bx0, y)], s + 1, DARK, 1.2, outline=INK, w=5, sharp=True))
    o.append(ink([(bx0 + 14, y - 18), (bx1 - 14, y - 26)], 3, s + 2, amp=0.6, color=INK_SOFT, sharp=True))
    top = y - 250
    o.append(ink([(ux, y - 40), (ux + 8 * d, top)], 9, s + 3, amp=0.8, sharp=True))
    cx = ux + 8 * d
    o.append(rect(cx - 70, top - 40, cx + 70, top + 6, s + 4, LIGHT, INK, 4.5))
    o.append(rect(cx - 36, top - 30, cx + 36, top - 6, s + 5, GLASS(R) if not R.night else R.spot, None, 0))
    o.append(ink([(cx - 90, top + 30), (cx + 90, top + 28)], 6, s + 6, amp=0.6, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("cinema")
def cinema(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    x0, x1, y0, y1 = R.X(0.2 if not P else 0.1), R.X(0.8 if not P else 0.9), R.Y(0.08), R.Y(0.42 if not P else 0.34)
    o = [rect(x0, y0, x1, y1, s + 1, "#fffdf6", INK, 5)]
    o.append(blob(circle_pts(_l(x0, x1, 0.62), _l(y0, y1, 0.42), 52, 16, rx=86), s + 2, R.spot, 1.6))
    o.append(blob([(x0 + 30, y1 - 20), (x0 + 120, y1 - 90), (x0 + 220, y1 - 40), (x0 + 300, y1 - 70), (x1 - 30, y1 - 20)], s + 3, GLASS(R), 1.8))
    cur = "#b3493a" if not R.night else "#6a2e2a"
    for cx0, cx1 in ((x0 - 40, x0 + 20), (x1 - 20, x1 + 40)):
        o.append(blob([(cx0, y0 - 14), (cx1, y0 - 14), (cx1, y1 + 30), ((cx0 + cx1) / 2, y1 + 40), (cx0, y1 + 30)], s + 4, cur, 1.6, outline=INK, w=4.5, sharp=True))
    y = R.Y(fy)
    n = 6 if not P else 4
    R.seats.append(("sofa", R.X(0.08), R.X(0.92), y - 60, 1.0))
    for k in range(n):
        cx = _l(R.X(0.1), R.X(0.9), (k + 0.5) / n)
        o.append(rect(cx - 44, y - 120, cx + 44, y - 58, s + 10 + k, DARK, INK, 4))
        o.append(rect(cx - 48, y - 62, cx + 48, y - 36, s + 20 + k, DARK, INK, 4))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("controlroom")
def controlroom(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    x0, x1, y0, y1 = R.X(0.08), R.X(0.92), R.Y(0.07), R.Y(0.4 if not P else 0.36)
    o = [rect(x0, y0, x1, y1, s + 1, DARK, INK, 5)]
    cols, rows = (3, 2) if not P else (2, 3)
    r = random.Random(s)
    for j in range(rows):
        for i in range(cols):
            sx0, sx1 = _l(x0, x1, (i + 0.08) / cols), _l(x0, x1, (i + 0.92) / cols)
            sy0, sy1 = _l(y0, y1, (j + 0.1) / rows), _l(y0, y1, (j + 0.9) / rows)
            lit = r.random() < 0.35
            o.append(rect(sx0, sy0, sx1, sy1, s + 2 + i + 3 * j, R.spot if lit else GLASS(R), INK, 2.5, 0.8))
            if not lit:
                py = _l(sy0, sy1, 0.5)
                o.append(ink([(sx0 + 10, py), (_l(sx0, sx1, 0.3), py - 14 + 6 * math.sin(t * 2 + i)), (_l(sx0, sx1, 0.6), py + 10), (sx1 - 10, py - 8)], 3, s + 30 + i + 3 * j, amp=0.8, color=INK_SOFT))
    dx0, dx1 = _side(R, left, 0.42)
    o.append(R.desk(dx0, dx1, 0.62 if not P else 0.58, laptop=False))
    cx, cy = R.X((dx0 + dx1) / 2), R.Y(0.62 if not P else 0.58)
    o.append(rect(cx - 60, cy - 90, cx + 60, cy - 6, s + 50, LIGHT, INK, 4.5))
    o.append(rect(cx - 48, cy - 78, cx + 48, cy - 18, s + 51, GLASS(R), None, 0))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("garage")
def garage(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    gx0, gx1 = _side(R, left, 0.48)
    gx0, gx1 = R.X(gx0), R.X(gx1)
    top = R.Y(0.16 if not P else 0.24)
    o = [rect(gx0, top, gx1, y, s + 1, LIGHT, INK, 5.5)]
    for k in range(1, 6):
        ly = _l(top, y, k / 6)
        o.append(ink([(gx0 + 6, ly), (gx1 - 6, ly + 2)], 3.5, s + 2 + k, amp=0.6, color=INK_SOFT, sharp=True))
    sx = R.X((0.72 if left else 0.28) if not P else 0.78)
    sy = R.Y(0.32 if not P else 0.4)
    o.append(ink([(sx - 110, sy), (sx + 110, sy - 2)], 6, s + 10, amp=0.6, sharp=True))
    for k, col in enumerate((R.spot, "#3f8f93", LIGHT)):
        tx = sx - 70 + k * 70
        o.append(rect(tx - 24, sy - 46, tx + 24, sy, s + 12 + k, col, INK, 4))
    tx = R.X((0.9 if left else 0.1) if not P else 0.9)
    o.append(ink(circle_pts(tx, y - 52, 52, 20), 22, s + 20, closed=True, amp=1.0, color=DARK))
    o.append(ink(circle_pts(tx, y - 52, 52, 20), 3, s + 21, closed=True, amp=1.0))
    o.append(ink(circle_pts(tx, y - 52, 30, 16), 3, s + 22, closed=True, amp=0.8))
    o.append(ink([((gx0 + gx1) / 2 - 30, y - 60), ((gx0 + gx1) / 2 + 30, y - 60)], 6, s + 23, amp=0.6, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("hotel")
def hotel(R, t, left):
    P, s = R.P, R.seed
    o = [R.window(0.78 if not P else 0.55, 0.1, 0.96 if not P else 0.92, 0.4 if not P else 0.28), R.bed()]
    o.append(R.picture(0.5, 0.26 if not P else 0.3))
    nx, ny = R.X(0.1 if not P else 0.1), R.Y(0.55) + 160
    o.append(rect(nx - 40, ny - 70, nx + 40, ny, s + 30, WOOD, INK, 4.5))
    o.append(ink([(nx, ny - 70), (nx, ny - 100)], 4, s + 31, sharp=True))
    if R.night:
        o.append('<circle cx="%.1f" cy="%.1f" r="70" fill="%s" opacity="0.18"/>' % (nx, ny - 120, BULB))
    o.append(blob([(nx - 34, ny - 100), (nx + 34, ny - 100), (nx + 24, ny - 140), (nx - 24, ny - 140)], s + 32, BULB, 1.0, outline=INK, w=4, sharp=True))
    o.append(R.floor(0.92))
    return "\n".join(o)


@room("monastery")
def monastery(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    ax0, ax1 = _side(R, left, 0.42)
    w, h = (150, 400) if not P else (120, 340)
    o = []
    for k in range(2):
        cx = R.X(_l(ax0, ax1, 0.25 + 0.5 * k))
        arc = [(cx + (w / 2) * math.cos(a), y - h + w / 2 - (w / 2) * math.sin(a)) for a in [math.pi - i * math.pi / 10 for i in range(11)]]
        o.append(blob([(cx - w / 2, y)] + arc + [(cx + w / 2, y)], s + 1 + k, GLASS(R), 1.2, outline=INK, w=5.5, sharp=True))
        for side in (-1, 1):
            px = cx + side * (w / 2 + 22)
            o.append(ink([(px, y - h + 10), (px + side * 2, y)], 6, s + 10 + k + side, amp=0.8, color=INK_SOFT, sharp=True))
            o.append(rect(px - 16, y - h - 4, px + 16, y - h + 14, s + 20 + k + side, STONE, INK, 3.5))
    cx = R.X((0.8 if left else 0.2) if not P else 0.82)
    cy = R.Y(0.2 if not P else 0.3)
    o.append(ink([(cx, cy - 34), (cx, cy + 40)], 5.5, s + 40, sharp=True))
    o.append(ink([(cx - 24, cy - 10), (cx + 24, cy - 10)], 5.5, s + 41, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("school")
def school(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    x0, x1, y0, y1 = R.X(0.25 if not P else 0.1), R.X(0.75 if not P else 0.9), R.Y(0.1), R.Y(0.42 if not P else 0.34)
    o = [rect(x0 - 10, y0 - 10, x1 + 10, y1 + 10, s + 1, WOOD, INK, 5),
         rect(x0, y0, x1, y1, s + 2, "#3f5f4f" if not R.night else "#2e4238", INK, 3)]
    for k, (fa, fb, fyy) in enumerate(((0.1, 0.5, 0.3), (0.1, 0.7, 0.5), (0.1, 0.4, 0.7))):
        ly = _l(y0, y1, fyy)
        o.append(ink([(_l(x0, x1, fa), ly), (_l(x0, x1, fb), ly + 2)], 4, s + 5 + k, amp=1.2, color="#fffdf6", opacity=0.85))
    o.append(blob(circle_pts(_l(x0, x1, 0.8), _l(y0, y1, 0.45), 26, 14), s + 9, R.spot, 1.2))
    cx, cy = R.X(0.9 if not P else 0.5), R.Y(0.2 if not P else 0.42)
    if not P:
        o.append(blob(circle_pts(cx, cy, 34, 16), s + 10, "#fffdf6", 1.0, outline=INK, w=4.5))
        o.append(ink([(cx, cy), (cx, cy - 20)], 3.5, s + 11, sharp=True))
        o.append(ink([(cx, cy), (cx + 14, cy + 8)], 3.5, s + 12, sharp=True))
    dx0, dx1 = _side(R, left, 0.34)
    o.append(R.desk(dx0, dx1, 0.62 if not P else 0.6, laptop=False))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("shop")
def shop(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    sx0, sx1 = _side(R, left, 0.44)
    sx0, sx1 = R.X(sx0), R.X(sx1)
    cols = [ACCENTS[0], R.spot, ACCENTS[7], "#c85a7a"]
    o = []
    if P:
        sx0, sx1 = R.X(0.06), R.X(0.94)
    for j, fyy in enumerate((0.24, 0.44) if not P else (0.3, 0.46)):
        sy = R.Y(fyy)
        o.append(ink([(sx0, sy), (sx1, sy - 2)], 7, s + 1 + j, amp=0.8, sharp=True))
        r = random.Random(s + j)
        for k in range(4 if not P else 5):
            bx = _l(sx0 + 30, sx1 - 30, k / (3 if not P else 4))
            h = r.uniform(40, 70)
            o.append(rect(bx - 22, sy - h, bx + 22, sy - 4, s + 10 + k + 4 * j, cols[(k + j) % 4], INK, 4))
    cx0, cx1 = (R.X(0.72), R.X(0.97)) if left else (R.X(0.03), R.X(0.28))
    if P:
        sx0, sx1 = R.X(0.06), R.X(0.94)
        cx0, cx1 = R.X(0.04), R.X(0.42)
    o.append(rect(cx0, y - 120, cx1, y, s + 30, WOOD, INK, 5))
    o.append(rect(cx0 + 20, y - 176, cx0 + 110, y - 120, s + 31, DARK, INK, 4))
    o.append(rect(cx0 + 30, y - 168, cx0 + 100, y - 146, s + 32, GLASS(R), None, 0))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("supermarket")
def supermarket(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    sx0, sx1 = _side(R, left, 0.4)
    sx0, sx1 = R.X(sx0), R.X(sx1)
    top = R.Y(0.14 if not P else 0.24)
    o = [rect(sx0, top, sx1, y, s + 1, LIGHT, INK, 5)]
    cols = [ACCENTS[0], R.spot, ACCENTS[7], "#c85a7a"]
    for j in range(3):
        sy = _l(top, y, (j + 1) / 3.3)
        o.append(ink([(sx0 + 6, sy), (sx1 - 6, sy + 2)], 4, s + 2 + j, amp=0.6, sharp=True))
        for k in range(4):
            bx = _l(sx0 + 34, sx1 - 34, k / 3)
            o.append(rect(bx - 20, sy - 48, bx + 20, sy - 3, s + 10 + k + 4 * j, cols[(k + 2 * j) % 4], INK, 3.5))
    tx = R.X((0.82 if left else 0.18) if not P else 0.8)
    d = 1 if (left or P) else -1
    o.append(blob([(tx - 70 * d, y - 110), (tx + 60 * d, y - 110), (tx + 50 * d, y - 40), (tx - 60 * d, y - 40)], s + 30, GLASS(R), 1.0, outline=INK, w=5, sharp=True))
    o.append(ink([(tx + 60 * d, y - 110), (tx + 90 * d, y - 160), (tx + 120 * d, y - 162)], 5, s + 31, amp=0.6, sharp=True))
    o.append(ink([(tx - 60 * d, y - 40), (tx - 56 * d, y - 12)], 5, s + 32, sharp=True))
    o.append(ink([(tx + 44 * d, y - 40), (tx + 44 * d, y - 12)], 5, s + 33, sharp=True))
    for wx in (tx - 56 * d, tx + 44 * d):
        o.append(blob(circle_pts(wx, y - 8, 9, 10), s + 34, INK, 0.5))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("station")
def station(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    ry = R.Y(0.1 if not P else 0.14)
    o = [ink([(-10, ry), (R.DW + 10, ry - 2)], 9, s + 1, amp=0.8, sharp=True)]
    for fx in (0.06, 0.94):
        o.append(ink([(R.X(fx), ry), (R.X(fx), y)], 8, s + 2, amp=0.8, sharp=True))
    cx = R.X((0.72 if left else 0.28) if not P else 0.5)
    cy = ry + 90
    o.append(ink([(cx, ry), (cx, cy - 44)], 4, s + 3, sharp=True))
    o.append(blob(circle_pts(cx, cy, 44, 16), s + 4, "#fffdf6", 1.0, outline=INK, w=4.5))
    o.append(ink([(cx, cy), (cx, cy - 26)], 3.5, s + 5, sharp=True))
    o.append(ink([(cx, cy), (cx + 18, cy + 10)], 3.5, s + 6, sharp=True))
    bx0, bx1 = _side(R, left, 0.3)
    bx0, bx1 = R.X(bx0), R.X(bx1)
    R.seats.append(("sofa", bx0 + 20, bx1 - 20, y - 60, 0.6))
    o.append(rect(bx0, y - 68, bx1, y - 50, s + 7, WOOD, INK, 4.5))
    o.append(rect(bx0 + 10, y - 128, bx1 - 10, y - 108, s + 8, WOOD, INK, 4.5))
    o.append(ink([(bx0 + 24, y - 108), (bx0 + 24, y)], 5.5, s + 9, sharp=True))
    o.append(ink([(bx1 - 24, y - 108), (bx1 - 24, y)], 5.5, s + 10, sharp=True))
    o.append(ink([(0, y + 16), (R.DW, y + 14)], 5, s + 11, amp=0.8, color=BULB, sharp=True, dash="50 30"))
    o.append(blob([(0, y + 34), (R.DW, y + 32), (R.DW, R.DH + 10), (0, R.DH + 10)], s + 12, DARK, 1.5, sharp=True))
    o.append(R.floor(fy))
    return "\n".join(o)


# ------------------------------------------------------------------ outdoors
@room("calisthenics")
def calisthenics(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    o = [R.horizon(0.62 if not P else 0.66, grass=True)]
    x0, x1 = _side(R, left, 0.3)
    x0, x1 = R.X(x0), R.X(x1)
    o.append(ink([(x0, y), (x0 + 2, y - 300)], 8, s + 1, amp=0.8, sharp=True))
    o.append(ink([(x1, y), (x1 - 2, y - 300)], 8, s + 2, amp=0.8, sharp=True))
    o.append(ink([(x0 - 10, y - 300), (x1 + 10, y - 302)], 7, s + 3, amp=0.6, sharp=True))
    o.append(ink([(x0 - 10, y - 150), (x0 + 120, y - 152)], 7, s + 4, amp=0.6, sharp=True))
    o.append(ink([(x0 + 118, y - 150), (x0 + 118, y)], 6, s + 5, amp=0.6, sharp=True))
    return "\n".join(o)


@room("creek")
def creek(R, t, left):
    P, s = R.P, R.seed
    o = [R.horizon(0.6 if not P else 0.64, grass=True)]
    y0, y1 = R.Y(0.68 if not P else 0.68), R.Y(0.8 if not P else 0.78)
    W = R.DW
    o.append(blob([(-20, y0 + 10), (W * .2, y0 - 8), (W * .5, y0 + 6), (W * .8, y0 - 6), (W + 20, y0 + 4), (W + 20, y1 - 4), (W * .7, y1 + 6), (W * .4, y1 - 8), (W * .1, y1 + 4), (-20, y1)], s + 1, WATER(R), 2.5))
    for k in range(3):
        rx = W * (0.15 + 0.3 * k) + 30 * math.sin(t * 0.8 + k)
        ry = _l(y0, y1, 0.35 + 0.2 * k)
        o.append(ink([(rx - 40, ry), (rx - 10, ry - 5), (rx + 20, ry + 4), (rx + 50, ry - 2)], 3, s + 10 + k, amp=0.8, color="#fffdf6", opacity=0.8))
    for k, fx in enumerate((0.3, 0.65, 0.85)):
        sx, sy = R.X(fx), _l(y0, y1, 0.7 + 0.3 * math.sin(k))
        o.append(blob(circle_pts(sx, sy, 20 + 8 * k, 12, ry=12 + 4 * k), s + 20 + k, STONE, 1.5, outline=INK, w=3.5))
    return "\n".join(o)


@room("duckingpond")
def duckingpond(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    o = [R.horizon(0.62 if not P else 0.66, grass=True)]
    px0, px1 = _side(R, left, 0.44)
    px0, px1 = R.X(px0), R.X(px1)
    cy = R.Y(0.78 if not P else 0.76)
    ry = 40 if not P else 34
    o.append(blob(circle_pts((px0 + px1) / 2, cy, (px1 - px0) / 2, 22, ry=ry), s + 1, WATER(R), 2.5))
    o.append(ink([(px0 + 40, cy - 8 + 3 * math.sin(t * 1.5)), (px0 + 90, cy - 14), (px0 + 140, cy - 6)], 3, s + 2, amp=0.8, color="#fffdf6", opacity=0.8))
    post = px0 - 10 if (left or P) else px1 + 10
    d = 1 if (left or P) else -1
    top = cy - 270
    o.append(rect(post - 9, top, post + 9, cy + 10, s + 3, WOOD, INK, 4.5))
    end = post + d * (px1 - px0) * 0.6
    o.append(ink([(post - d * 50, top + 50), (end, top - 30)], 8, s + 5, amp=0.8, color=WOOD, sharp=True))
    o.append(ink([(post - d * 50, top + 50), (end, top - 30)], 3, s + 6, amp=0.8, sharp=True, opacity=0.7))
    o.append(ink([(end, top - 30), (end, cy - 110)], 3.5, s + 7, sharp=True, dash="8 8"))
    o.append(rect(end - 36, cy - 110, end + 36, cy - 94, s + 8, WOOD, INK, 4))
    o.append(rect(end + d * 26, cy - 180, end + d * 38, cy - 110, s + 9, WOOD, INK, 4))
    o.append(ink([(end - 30, cy - 94), (end - 30, cy - 50)], 4, s + 10, sharp=True))
    o.append(ink([(end + 30, cy - 94), (end + 30, cy - 50)], 4, s + 11, sharp=True))
    return "\n".join(o)


@room("highway")
def highway(R, t, left):
    P, s = R.P, R.seed
    hy = R.Y(0.6 if not P else 0.64)
    W, Hh = R.DW, R.DH
    o = [_sun(R, 0.2 if left else 0.8, 0.2), _ground(R, 0.6 if not P else 0.64, "#dfe3c8" if not R.night else "#6a7268")]
    road = "#3c3a42" if R.night else "#7a777e"
    o.append(blob([(-W * .3, Hh + 10), (W * 1.3, Hh + 10), (W * .56, hy), (W * .44, hy)], s + 1, road, 1.5, outline=INK, w=4.5, sharp=True))
    for k in range(5):
        f0, f1 = 0.06 + k * 0.2, 0.06 + k * 0.2 + 0.09
        xa, ya = _l(W * .5, W * .5, 0), _l(hy, Hh, f0)
        xb, yb = W * .5, _l(hy, Hh, f1)
        o.append(ink([(xa, ya), (xb, yb)], 3 + 6 * f0, s + 10 + k, amp=0.6, color="#fffdf6", sharp=True, opacity=0.9))
    gx = R.X((0.86 if left else 0.14) if not P else 0.88)
    gy = R.Y(0.62 if not P else 0.66)
    gw = 80 if not P else 56
    o.append(ink([(gx, gy + 40), (gx, gy - 170)], 6, s + 20, amp=0.6, sharp=True))
    o.append(rect(gx - gw, gy - 250, gx + gw, gy - 170, s + 21, "#4c9a5a" if not R.night else "#2f5a3a", INK, 4.5))
    o.append(ink([(gx - gw * .7, gy - 210), (gx + gw * .5, gy - 212)], 4, s + 22, amp=0.6, color="#fffdf6", sharp=True))
    return "\n".join(o)


@room("marketsquare")
def marketsquare(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    y = R.Y(fy)
    r = random.Random(s)
    o = []
    x = -20
    while x < R.DW + 40:
        w = r.uniform(150, 240)
        h = r.uniform(R.DH * 0.28, R.DH * 0.42)
        o.append(rect(x, y - h, x + w, y, s + int(x), LIGHT, INK, 4.5))
        o.append(blob([(x - 8, y - h), (x + w / 2, y - h - 70), (x + w + 8, y - h)], s + int(x) + 1, WOOD, 1.2, outline=INK, w=4.5, sharp=True))
        x += w + r.uniform(12, 40)
    sx0, sx1 = _side(R, left, 0.36)
    sx0, sx1 = R.X(sx0), R.X(sx1)
    o.append(rect(sx0, y - 100, sx1, y - 20, s + 50, WOOD, INK, 5))
    o.append(ink([(sx0 + 10, y - 20), (sx0 + 10, y)], 5, s + 51, sharp=True))
    o.append(ink([(sx1 - 10, y - 20), (sx1 - 10, y)], 5, s + 52, sharp=True))
    o.append(ink([(sx0, y - 100), (sx0 - 6, y - 260)], 5, s + 53, sharp=True))
    o.append(ink([(sx1, y - 100), (sx1 + 6, y - 260)], 5, s + 54, sharp=True))
    o.append(blob([(sx0 - 24, y - 250), (sx1 + 24, y - 250), (sx1 + 14, y - 300), (sx0 - 14, y - 300)], s + 55, R.spot, 1.2, outline=INK, w=4.5, sharp=True))
    for k in range(3):
        bx = _l(sx0 + 30, sx1 - 30, k / 2)
        o.append(blob(circle_pts(bx, y - 122, 26, 14, ry=20), s + 60 + k, ["#4c9a5a", RED, "#c9a227"][k], 1.4, outline=INK, w=3.5))
    o.append(R.floor(fy))
    return "\n".join(o)


@room("powerstation")
def powerstation(R, t, left):
    P, s, fy = R.P, R.seed, _floor_f(R)
    gy = 0.62 if not P else 0.66
    o = [_sun(R, 0.68 if left else 0.32, 0.16), _ground(R, gy, STONE if not R.night else "#6a6b68")]
    y = R.Y(gy) + 4
    tx0, tx1 = _side(R, left, 0.4)
    for k, fx in enumerate((tx0 + 0.11, tx1 - 0.11)):
        cx = R.X(fx)
        h = 290 if not P else 250
        pts = [(cx - 90, y), (cx - 60, y - h * .55), (cx - 56, y - h), (cx + 56, y - h), (cx + 60, y - h * .55), (cx + 90, y)]
        o.append(blob(pts, s + 1 + k, STONE if not R.night else "#8a8a88", 1.4, outline=INK, w=5, sharp=True))
        o.append(ink([(cx - 62, y - h * .5), (cx + 62, y - h * .5 + 2)], 3.5, s + 5 + k, amp=0.6, color=INK_SOFT, sharp=True))
        for j in range(2):
            ph = (t * 30 + j * 60 + k * 40) % 120
            sy = y - h - 30 - ph
            sx = cx + 24 * math.sin(t * 0.7 + j + k)
            o.append(blob(circle_pts(sx, sy, 30 + j * 12 + ph * 0.15, 14, rx=48 + j * 14 + ph * 0.3), s + 10 + j + 2 * k, "#d9d6cf" if not R.night else "#8f97a3", 2.5, opacity=max(0.0, 0.85 - ph / 140)))
    px = R.X((0.88 if left else 0.12) if not P else 0.88)
    o.append(ink([(px - 30, y), (px - 6, y - 300)], 4, s + 20, amp=0.6, sharp=True))
    o.append(ink([(px + 30, y), (px + 6, y - 300)], 4, s + 21, amp=0.6, sharp=True))
    for j, fyy in enumerate((0.3, 0.6, 0.85)):
        yy = y - 300 * fyy
        o.append(ink([(px - 60 * (1.1 - fyy), yy), (px + 60 * (1.1 - fyy), yy)], 3.5, s + 22 + j, amp=0.5, sharp=True))
    o.append(ink([(px - 6, y - 300), (px + 6, y - 300)], 4, s + 26, sharp=True))
    return "\n".join(o)


@room("riverbank")
def riverbank(R, t, left):
    P, s = R.P, R.seed
    o = [R.horizon(0.58 if not P else 0.62, grass=True)]
    y0, y1 = R.Y(0.64 if not P else 0.66), R.Y(0.78 if not P else 0.76)
    W = R.DW
    o.append(blob([(-20, y0 + 6), (W * .3, y0 - 6), (W * .7, y0 + 4), (W + 20, y0 - 4), (W + 20, y1), (W * .6, y1 + 8), (W * .3, y1 - 6), (-20, y1 + 4)], s + 1, WATER(R), 2.5))
    for k in range(3):
        rx = W * (0.2 + 0.3 * k) + 26 * math.sin(t * 0.9 + k * 2)
        ry = _l(y0, y1, 0.3 + 0.2 * k)
        o.append(ink([(rx - 50, ry), (rx - 15, ry - 5), (rx + 20, ry + 4), (rx + 60, ry - 2)], 3, s + 10 + k, amp=0.8, color="#fffdf6", opacity=0.8))
    tx = R.X((0.14 if left else 0.86) if not P else 0.18)
    ty = R.Y(0.6 if not P else 0.64)
    o.append(taper((tx, ty + 10), (tx + 6, ty - 150), 30, 10, s + 20, "#8a6a4a"))
    o.append(blob(circle_pts(tx + 4, ty - 200, 90, 18, ry=70), s + 21, "#4c9a5a" if not R.night else "#2f5a3a", 3.5))
    for k in range(4):
        rx = R.X((0.7 if left else 0.3) if not P else 0.82) + k * 16
        o.append(taper((rx, y1 + 10), (rx + 4, y1 - 60 - 10 * k), 6, 2, s + 30 + k, "#4c9a5a"))
    return "\n".join(o)


@room("snow")
def snow(R, t, left):
    P, s = R.P, R.seed
    gy = 0.62 if not P else 0.66
    o = [_sun(R, 0.78, 0.2), _ground(R, gy, "#fffdf6" if not R.night else "#aeb4bf")]
    tx = R.X((0.14 if left else 0.86) if not P else 0.2)
    ty = R.Y(gy) + 20
    green = "#3f6f4f" if not R.night else "#2f4a3a"
    for k, (w, h) in enumerate(((100, 110), (80, 100), (56, 90))):
        base = ty - k * 70
        o.append(blob([(tx - w, base), (tx + w, base), (tx, base - h)], s + 1 + k, green, 2.5, outline=INK, w=4))
    o.append(taper((tx, ty + 30), (tx, ty), 22, 16, s + 5, "#8a6a4a"))
    r = random.Random(s)
    for k in range(16):
        fx = r.random()
        x = R.X(fx) + 16 * math.sin(t * 1.2 + k)
        y = (r.random() * R.DH + t * 40 + k * 30) % R.DH
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.85"/>' % (x, y, 4 + 2.5 * (k % 3), "#fffdf6" if R.night else "#9db0bd"))
    return "\n".join(o)


@room("track")
def track(R, t, left):
    P, s = R.P, R.seed
    gy = 0.56 if not P else 0.6
    W = R.DW
    o = [_sun(R, 0.8, 0.2), _ground(R, gy, "#dfe3c8" if not R.night else "#6a7268")]
    ty = R.Y(0.66 if not P else 0.68)
    o.append(blob([(-20, ty), (W * .4, ty - 6), (W + 20, ty + 4), (W + 20, R.DH + 10), (-20, R.DH + 10)], s + 1, "#c96a4c" if not R.night else "#7a4538", 2.0, outline=INK, w=4.5, sharp=True))
    for k in range(1, 5):
        ly = _l(ty, R.DH, k / 5)
        o.append(ink([(-10, ly + 4), (W * .5, ly - 4 * k), (W + 10, ly + 2)], 3.5, s + 10 + k, amp=0.6, color="#fffdf6", opacity=0.9, sharp=True))
    fx = R.X((0.15 if left else 0.85) if not P else 0.15)
    o.append(ink([(fx, ty - 6), (fx, ty - 110)], 5, s + 20, amp=0.6, sharp=True))
    o.append(blob([(fx, ty - 110), (fx + 60, ty - 96), (fx, ty - 82)], s + 21, R.spot, 1.2, outline=INK, w=3.5, sharp=True))
    return "\n".join(o)


@room("village")
def village(R, t, left):
    P, s = R.P, R.seed
    o = [R.horizon(0.62 if not P else 0.66, grass=True)]
    base = R.Y(0.64 if not P else 0.68)
    hx0, hx1 = _side(R, left, 0.42)
    hx0, hx1 = R.X(hx0), R.X(hx1)
    for k, (fa, w, h) in enumerate(((0.05, 130, 90), (0.5, 160, 110), (0.95, 110, 80))):
        cx = _l(hx0, hx1, fa)
        o.append(rect(cx - w / 2, base - h, cx + w / 2, base, s + 1 + k, LIGHT, INK, 4.5))
        o.append(blob([(cx - w / 2 - 12, base - h), (cx, base - h - 60), (cx + w / 2 + 12, base - h)], s + 5 + k, "#b3493a" if not R.night else "#6a2e2a", 1.2, outline=INK, w=4.5, sharp=True))
        o.append(rect(cx - 16, base - h * .55, cx + 16, base - h * .15, s + 9 + k, R.spot if R.night else GLASS(R), INK, 3))
    tx = R.X((0.9 if left else 0.1) if not P else 0.88)
    o.append(taper((tx, base + 16), (tx + 4, base - 90), 24, 8, s + 30, "#8a6a4a"))
    o.append(blob(circle_pts(tx + 2, base - 130, 60, 16, ry=52), s + 31, "#4c9a5a" if not R.night else "#2f5a3a", 3.0))
    return "\n".join(o)


# ------------------------------------------------------------------ nothing
@room("explain")
def explain(R, t, left):
    y = R.Y(0.7)
    return ink([(R.X(0.06), y), (R.X(0.94), y + 2)], 3, R.seed + 1, amp=1.2, color=INK_SOFT, opacity=0.35, sharp=True)
