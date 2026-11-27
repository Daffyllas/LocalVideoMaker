# -*- coding: utf-8 -*-
"""The coast (batch 5): the places an asteroid-in-the-ocean episode needs.
Same contract as inkline_rooms.py: fn(R, t, left) -> svg, @room("name").

openocean   the open sea to the horizon, nothing else - for the impact
hilltop     a grass ridge you stand on, the coast and a town far below
waterfront  a promenade: sea wall, the sea, a row of seafront buildings
port        cranes, container stacks, fuel tanks, a ship at the quay
"""
import math
import random
from inkline import (room, ink, blob, rect, circle_pts, taper, INK, INK_SOFT, PAPER, PAPER_LIGHT, SHADOW, RED, ACCENTS)
from inkline_rooms_1 import _sun, _ground, _floor_f, _side, _l

SEA, SEA_N, SKY, SKY_N, SAND, STONE, DARK = "#4a90c0", "#2f4f6f", "#8fc7ea", "#3b4557", "#efe0b8", "#d5cfc0", "#2b2a33"


def _skyrect(R, col=None):
    return rect(0, 0, R.DW, R.DH, R.seed + 1, col or (SKY_N if R.night else SKY), "none", 0)


def _sea(R, y0, y1, t, seed, n=8, col=None):
    o = [blob([(-20, y0), (R.DW + 20, y0), (R.DW + 20, y1), (-20, y1)], seed, col or (SEA_N if R.night else SEA), 2.0)]
    r = random.Random(seed)
    for k in range(n):
        wx = R.X(r.random())
        wy = _l(y0 + 10, y1 - 10, r.random())
        o.append(ink([(wx - 30, wy), (wx + 30, wy - 3)], 3, seed + 10 + k, amp=0.8, color="#fffdf6", opacity=0.6))
    return "\n".join(o)


@room("openocean", "ocean", "opensea", "atsea")
def openocean(R, t, left):
    """Nothing but sea and sky: the horizon line, a few far waves."""
    s = R.seed
    o = [_skyrect(R), _sun(R, 0.2 if left else 0.8, 0.16)]
    hy = R.Y(0.55)
    o.append(_sea(R, hy, R.DH + 10, t, s + 2, 14))
    o.append(ink([(-10, hy), (R.DW + 10, hy)], 3, s + 3, amp=0.4, color=INK_SOFT, opacity=0.6, sharp=True))
    return "\n".join(o)


@room("hilltop", "ridge", "highground", "lookout")
def hilltop(R, t, left):
    """A grass ridge in the foreground; far below, the coast, a town and the sea."""
    s, W = R.seed, R.DW
    o = [_skyrect(R), _sun(R, 0.8, 0.14)]
    hy = R.Y(0.34)
    o.append(_sea(R, hy, R.Y(0.5), t, s + 2, 8))
    # the town on the shore below: small blocks
    r = random.Random(s)
    x = -10
    while x < W + 20:
        w = r.uniform(24, 60)
        h = r.uniform(14, 48)
        o.append(rect(x, R.Y(0.5) - h, x + w, R.Y(0.5), s + int(x), "#e9e4d8" if not R.night else "#4b5262", INK, 2.5))
        x += w + r.uniform(4, 14)
    o.append(blob([(-20, R.Y(0.5)), (W + 20, R.Y(0.5)), (W + 20, R.Y(0.56)), (-20, R.Y(0.56))], s + 40, SAND, 1.6, outline=INK, w=3))
    # the ridge we stand on
    pts = [(-20, R.Y(0.7))] + [(R.X(k / 6), R.Y(0.62) + 18 * math.sin(k * 1.9 + s)) for k in range(7)] + [(W + 20, R.Y(0.68)), (W + 20, R.DH + 10), (-20, R.DH + 10)]
    o.append(blob(pts, s + 50, "#9bb87a" if not R.night else "#4a5a3a", 2.6, outline=INK, w=4))
    for k in range(18):
        gx, gy2 = R.X(r.random()), R.Y(r.uniform(0.66, 0.95))
        o.append(ink([(gx - 6, gy2), (gx - 2, gy2 - 14)], 2.5, s + 60 + k, amp=0.5, color=INK_SOFT, opacity=0.6))
    return "\n".join(o)


@room("waterfront", "promenade", "seafront", "esplanade")
def waterfront(R, t, left):
    """A seafront: a row of buildings behind, a sea wall, the sea in front of it."""
    s, W = R.seed, R.DW
    o = [_skyrect(R)]
    r = random.Random(s)
    base = R.Y(0.6)
    x = -20
    k = 0
    cols = ["#e9e4d8", "#f2d9c4", "#d9e6ea", "#e6d9a8"]
    while x < W + 40:
        w = r.uniform(80, 150)
        h = R.DH * r.uniform(0.25, 0.42)
        o.append(rect(x, base - h, x + w, base, s + int(x), cols[k % 4] if not R.night else "#4b5262", INK, 4))
        for wy in range(int(base - h + 24), int(base - 30), 40):
            for wx in range(int(x + 14), int(x + w - 26), 36):
                o.append(rect(wx, wy, wx + 18, wy + 22, s + wx + wy, "#3b4557" if R.night else "#cfe6f2", INK, 2.2, 0.7))
        x += w + 6
        k += 1
    # the promenade, the sea wall, the sea
    o.append(rect(-20, base, W + 20, R.Y(0.68), s + 60, STONE, INK, 3.5))
    for k2 in range(int(W / 120) + 2):
        o.append(ink([(k2 * 120, R.Y(0.68)), (k2 * 120, R.Y(0.6))], 3, s + 70 + k2, amp=0.4, color=INK_SOFT, opacity=0.5, sharp=True))
    o.append(rect(-20, R.Y(0.68), W + 20, R.Y(0.74), s + 61, "#b9b2a3", INK, 3.5))
    o.append(_sea(R, R.Y(0.74), R.DH + 10, t, s + 62, 10))
    # lamps
    for fx in (0.25, 0.75):
        o.append(R.lamp(fx))
    return "\n".join(o)


@room("port", "harbourport", "docks", "containerport")
def port(R, t, left):
    """Gantry cranes, container stacks, fuel tanks, a ship alongside."""
    s, W = R.seed, R.DW
    o = [_skyrect(R)]
    y = R.Y(0.62)
    o.append(_sea(R, R.Y(0.5), R.Y(0.6), t, s + 2, 6))
    # the ship at the far quay
    sx0 = R.X(0.55 if left else 0.05)
    o.append(blob([(sx0, R.Y(0.5)), (sx0 + W * 0.4, R.Y(0.5)), (sx0 + W * 0.38, R.Y(0.6)), (sx0 + W * 0.02, R.Y(0.6))], s + 5, DARK, 1.6, outline=INK, w=4, sharp=True))
    for k in range(4):
        cx0 = sx0 + W * 0.05 + k * W * 0.075
        o.append(rect(cx0, R.Y(0.45), cx0 + W * 0.06, R.Y(0.5), s + 10 + k, ACCENTS[k % len(ACCENTS)], INK, 3))
    # the cranes
    for k, fx in enumerate((0.2, 0.42, 0.64) if not left else (0.36, 0.58, 0.8)):
        cx0 = R.X(fx)
        o.append(ink([(cx0 - 40, y), (cx0 - 40, R.Y(0.14))], 8, s + 20 + k, amp=0.4, color="#e0563f", sharp=True))
        o.append(ink([(cx0 + 40, y), (cx0 + 40, R.Y(0.14))], 8, s + 21 + k, amp=0.4, color="#e0563f", sharp=True))
        o.append(ink([(cx0 - 120, R.Y(0.16)), (cx0 + 160, R.Y(0.14))], 9, s + 22 + k, amp=0.4, color="#e0563f", sharp=True))
        o.append(ink([(cx0 - 40, R.Y(0.3)), (cx0 + 40, R.Y(0.3))], 5, s + 23 + k, amp=0.3, color="#e0563f", sharp=True))
        o.append(ink([(cx0 - 120, R.Y(0.16)), (cx0 - 40, R.Y(0.06)), (cx0 + 40, R.Y(0.06)), (cx0 + 160, R.Y(0.14))], 4, s + 24 + k, amp=0.3, color="#e0563f", sharp=True))
    # container stacks and tanks on the near quay
    o.append(_ground(R, 0.62, "#c9c2b2"))
    r = random.Random(s)
    qx0, qx1 = _side(R, left, 0.5)
    for k in range(3):
        bx = R.X(_l(qx0, qx1, (k + 0.5) / 3))
        for row in range(3):
            for col in range(2):
                o.append(rect(bx - 60 + col * 62, R.Y(0.86) - (row + 1) * 30, bx - 2 + col * 62, R.Y(0.86) - row * 30, s + 40 + k * 10 + row * 2 + col, ACCENTS[r.randrange(len(ACCENTS))], INK, 3))
    tx = R.X(0.92 if left else 0.08)
    o.append(blob(circle_pts(tx, R.Y(0.78), 60, 20, ry=44), s + 80, PAPER_LIGHT, 1.4, outline=INK, w=4))
    o.append(ink([(tx - 60, R.Y(0.78)), (tx + 60, R.Y(0.78))], 3, s + 81, amp=0.4, color=INK_SOFT, sharp=True))
    return "\n".join(o)
