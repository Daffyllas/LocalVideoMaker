# -*- coding: utf-8 -*-
"""More acting for the pleasure videos (the 'storyteller' cut): every
sentence of the narration acted out exactly - the eyes in the dark, the
hunt-eat-sleep loop, digging up the finds, the child's hand on the wall,
the torchlit cave cinema, the bubbling mash, the feast for the dead, the
knucklebones, the Senet tomb, the fart joke on the husband's lap, the
bragger laughed out of the hall, the lovers of Valdaro, the Roman baths.

Same contract as inkline_acting.action(). Pure functions of time and seed.
Fast on purpose: something moves on every one of them all the time.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, PAPER_LIGHT, RED, pose, mix_pose, ease
from inkline_acting import _base, _ramp, _clamp, _streaks, _dust, reach
from inkline_acting_pleasure import (_W, _notes, _heart, _hearts, _bowl, _bone, _flute, _stars, _torch, _drops, _sit,
                                     BONE, BONE_D, WOOD, WOOD_D, BEER, FOAM, OCHRE, WATER, WATER_D, GOLD, GREEN_STINK, HEART)
from inkline_acting_afterdeath import _c, _e, _bubble, _arrow, _cloud, _glow, _stink

SNOW = "#ffffff"
EYE_Y = "#f4d34c"
DARK = "#0d0b12"
STONE, STONE_D = "#b9b2a6", "#8e877b"
GOLD_D = "#b98a2a"
LAGER = "#f2c94c"
GLASS = "#dff1fb"
IVORY = "#f3ead2"
PAPYRUS = "#e9d9a6"
MARBLE = "#efece6"
GRAPE = "#7d4f9e"
COIN = "#e6bd4a"
GREEN = "#6fae5a"


# ------------------------------------------------------------------ helpers
def _X(p0, p1, s, seed, col=RED):
    """A big red cross through a thing (corners p0, p1)."""
    (x0, y0), (x1, y1) = p0, p1
    return (ink([(x0, y0), (x1, y1)], 9 * s, seed, amp=0.6, color=col)
            + ink([(x1, y0), (x0, y1)], 9 * s, seed + 1, amp=0.6, color=col))


def _spark(x, y, s, seed, t, n=6, col=GOLD):
    o = []
    for j in range(n):
        a = j * 2 * math.pi / n + t * 1.5
        r0, r1 = 14 * s, (30 + 8 * math.sin(t * 9 + j)) * s
        o.append(ink([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)], 4 * s, seed + j, amp=0.2, color=col))
    return "".join(o)


def _zzz(x, y, s, seed, t):
    o = []
    for j in range(3):
        u = (t * 0.6 + j / 3) % 1.0
        zx, zy, zs = x + 30 * u * s, y - 90 * u * s, (10 + 8 * u) * s
        o.append(ink([(zx - zs, zy - zs), (zx + zs, zy - zs), (zx - zs, zy + zs), (zx + zs, zy + zs)], 3.5 * s, seed + j, amp=0.2,
                     color="#5a6aa8", opacity=1 - u, sharp=True))
    return "".join(o)


def _puffs(x, y, s, seed, t, dirn=1, col="#ffffff", n=3, rate=1.4, op=0.8):
    o = []
    for j in range(n):
        u = (t * rate + j / n) % 1.0
        o.append(blob(circle_pts(x + dirn * 50 * u * s, y - 16 * u * s, (5 + 12 * u) * s, 10), seed + j, col, 0.4,
                      outline=INK, w=1.5 * s, opacity=op * (1 - u)))
    return "".join(o)


def _snowfall(cx, gy, sc, seed, t, n=16, w=520, h=520):
    r = random.Random(seed)
    o = []
    for j in range(n):
        x0 = cx + r.uniform(-w, w) * sc
        sp = r.uniform(60, 120)
        y = gy - h * sc + ((t * sp + r.uniform(0, h)) % h) * sc
        o.append(_c(x0 + 10 * sc * math.sin(t * 2 + j), y, r.uniform(3, 6) * sc, SNOW, 0.95, INK, 1.0 * sc))
    return "".join(o)


def _eye_pair(x, y, s, seed, t, blink_ph=0.0, look=0.0):
    """Two glowing animal eyes in the dark."""
    b = (t * 0.7 + blink_ph) % 1.0
    open_ = 0.12 if b > 0.93 else 1.0
    o = []
    for side in (-1, 1):
        ex = x + side * 26 * s
        o.append(_c(ex, y, 34 * s, EYE_Y, 0.22))
        o.append(_c(ex, y, 22 * s, EYE_Y, 0.25))
        o.append(blob(circle_pts(ex, y, 16 * s, 14, ry=9 * s * open_), seed + side, "#ffe36a", 0.3, outline="#2a1e0a", w=2 * s))
        if open_ > 0.5:
            o.append(_e(ex + look * 4 * s, y, 2.6 * s, 7 * s, "#1a1208"))
    return "".join(o)


def _wolf_head(x, y, s, seed, f, t):
    """A dark wolf head leaning out of the black, its snout pointing at -f (the hero)."""
    d = -f
    jaw = 0.5 + 0.5 * math.sin(t * 3)
    col, edge = "#2c2732", "#5a5166"
    o = []
    # neck and skull
    o.append(blob(circle_pts(x - d * 40 * s, y + 40 * s, 80 * s, 16, ry=90 * s), seed, col, 0.6, outline=edge, w=3 * s))
    o.append(blob(circle_pts(x, y, 62 * s, 16, ry=52 * s), seed + 1, col, 0.6, outline=edge, w=3 * s))
    # ears
    for e, ex in enumerate((-30, 10)):
        o.append(blob([(x + d * (ex - 16) * s, y - 36 * s), (x + d * (ex - 4) * s, y - 104 * s), (x + d * (ex + 18) * s, y - 40 * s)], seed + 2 + e, col, 0.3,
                      outline=edge, w=3 * s))
    # snout (upper jaw) and the lower jaw hanging open
    o.append(blob([(x + d * 30 * s, y - 24 * s), (x + d * 130 * s, y - 4 * s), (x + d * 136 * s, y + 10 * s), (x + d * 30 * s, y + 18 * s)], seed + 4, col, 0.4,
                  outline=edge, w=3 * s))
    o.append(blob([(x + d * 30 * s, y + 24 * s), (x + d * 120 * s, y + (24 + 26 * jaw) * s), (x + d * 112 * s, y + (36 + 26 * jaw) * s), (x + d * 26 * s, y + 44 * s)],
                  seed + 5, col, 0.4, outline=edge, w=3 * s))
    o.append(_c(x + d * 136 * s, y - 2 * s, 9 * s, "#0c0a0e", 1.0, edge, 1.5 * s))
    for j in range(4):
        tx = x + d * (56 + 20 * j) * s
        o.append(blob([(tx - 5 * s, y + 16 * s), (tx + 5 * s, y + 16 * s), (tx, y + 32 * s)], seed + 10 + j, "#f4f0e6", 0.2, outline=INK, w=1.2 * s))
        o.append(blob([(tx - 5 * s, y + (26 + 24 * jaw) * s), (tx + 5 * s, y + (26 + 24 * jaw) * s), (tx, y + (12 + 24 * jaw) * s)], seed + 20 + j, "#f4f0e6", 0.2,
                      outline=INK, w=1.2 * s))
    o.append(_eye_pair(x + d * 4 * s, y - 14 * s, 0.6 * s, seed + 3, t, look=d))
    dd = (t * 0.8) % 1.0
    o.append(ink([(x + d * 96 * s, y + 30 * s), (x + d * 96 * s, y + (36 + 40 * dd) * s)], 3 * s, seed + 30, amp=0.2, color="#bfe3f5", opacity=1 - dd))
    return "".join(o)


def _spear(p0, p1, s, seed):
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    tip = (p1[0] + math.cos(ang) * 26 * s, p1[1] + math.sin(ang) * 26 * s)
    w = 10 * s
    o = [ink([p0, p1], 7 * s, seed, amp=0.3, color=WOOD_D)]
    o.append(blob([(p1[0] + math.cos(ang + 1.57) * w, p1[1] + math.sin(ang + 1.57) * w), tip,
                   (p1[0] + math.cos(ang - 1.57) * w, p1[1] + math.sin(ang - 1.57) * w)], seed + 1, "#8d8a84", 0.3, outline=INK, w=2 * s))
    return "".join(o)


def _drumstick(x, y, s, seed, bite=0.0, rot=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)]
    o.append(_bone((x - 40 * s, y), (x - 10 * s, y), s * 0.8, seed))
    meat = circle_pts(x + 14 * s, y, 30 * s, 16, ry=22 * s)
    o.append(blob(meat, seed + 2, "#b5563b", 0.6, outline=INK, w=3 * s))
    if bite > 0:
        o.append(_c(x + 40 * s, y - 8 * s, 12 * s * bite, PAPER_LIGHT, 1.0))
    o.append('</g>')
    return "".join(o)


def _dirt(x, y, s, seed, t, n=5):
    o = []
    for j in range(n):
        u = (t * 1.8 + j / n) % 1.0
        d = -1 if j % 2 else 1
        o.append(_c(x + d * (10 + 60 * u) * s, y - 50 * math.sin(u * math.pi) * s, 4.5 * s, "#8a6a45", 1 - u))
    return "".join(o)


def _lamp(x, y, s, seed, t):
    """A little stone bowl lamp with a burning fat wick."""
    f = 1 + 0.15 * math.sin(t * 19) + 0.1 * math.sin(t * 31)
    o = [_c(x, y - 20 * s, 60 * s * f, "#f0c95c", 0.18),
         blob([(x - 22 * s, y - 6 * s), (x + 22 * s, y - 6 * s), (x + 16 * s, y + 8 * s), (x - 16 * s, y + 8 * s)], seed, STONE, 0.5, outline=INK, w=2.5 * s),
         blob([(x - 7 * s, y - 8 * s), (x, y - 30 * s * f), (x + 7 * s, y - 8 * s)], seed + 1, "#e0563f", 0.8, outline=INK, w=1.8 * s),
         blob([(x - 3 * s, y - 9 * s), (x, y - 20 * s * f), (x + 3 * s, y - 9 * s)], seed + 2, "#f0c95c", 0.5)]
    return "".join(o)


def _horse(x, y, s, seed, t, run=True, col=OCHRE, op=0.9):
    """A cave-painting horse in ochre, its legs galloping."""
    ph = t * 7 if run else 0.6
    o = [blob([(x - 60 * s, y - 10 * s), (x - 20 * s, y - 26 * s), (x + 30 * s, y - 24 * s), (x + 56 * s, y - 46 * s), (x + 74 * s, y - 40 * s),
               (x + 66 * s, y - 20 * s), (x + 44 * s, y - 4 * s), (x + 20 * s, y + 10 * s), (x - 40 * s, y + 10 * s)], seed, col, 0.6, opacity=op)]
    for j, (lx, ph0) in enumerate(((-44, 0.0), (-28, 1.6), (22, 3.1), (36, 4.7))):
        a = 0.5 * math.sin(ph + ph0)
        o.append(ink([(x + lx * s, y + 6 * s), (x + (lx + 30 * math.sin(a)) * s, y + 44 * s)], 7 * s, seed + 2 + j, amp=0.3, color=col, opacity=op))
    o.append(ink([(x - 58 * s, y - 6 * s), (x - 84 * s, y + 10 * s + 8 * math.sin(ph) * s)], 6 * s, seed + 9, amp=0.4, color=col, opacity=op))
    return "".join(o)


def _bison(x, y, s, seed, t, col="#5a3a2a", op=0.85):
    ph = t * 6
    o = [blob([(x - 60 * s, y), (x - 50 * s, y - 34 * s), (x - 10 * s, y - 50 * s), (x + 30 * s, y - 40 * s), (x + 60 * s, y - 20 * s),
               (x + 64 * s, y + 6 * s), (x - 30 * s, y + 14 * s)], seed, col, 0.6, opacity=op)]
    for j, lx in enumerate((-40, -20, 30, 46)):
        a = 0.45 * math.sin(ph + j * 1.5)
        o.append(ink([(x + lx * s, y + 8 * s), (x + (lx + 24 * math.sin(a)) * s, y + 40 * s)], 7 * s, seed + 3 + j, amp=0.3, color=col, opacity=op))
    return "".join(o)


def _bubbles(x, y, w, s, seed, t, n=7, rate=0.9, big=1.0):
    r = random.Random(seed)
    o = []
    for j in range(n):
        u = (t * rate * r.uniform(0.8, 1.4) + j / n) % 1.0
        bx = x + r.uniform(-w, w) * s
        rr = (4 + 12 * u * big) * s
        if u > 0.85:
            # pop
            o.append(ink([(bx - rr, y - 20 * s - 60 * u * s), (bx + rr, y - 20 * s - 60 * u * s)], 2 * s, seed + j, amp=0.5, color=INK, opacity=0.6))
        else:
            o.append(blob(circle_pts(bx, y - 4 * s - 60 * u * s, rr, 10), seed + j, "#f6e6b0", 0.3, outline=INK, w=1.8 * s, opacity=0.95))
    return "".join(o)


def _lager(x, y, s, seed, frost=1.0):
    """A tall glass of cold lager, foam on top, drips of cold."""
    o = [blob([(x - 22 * s, y - 80 * s), (x + 22 * s, y - 80 * s), (x + 18 * s, y), (x - 18 * s, y)], seed, LAGER, 0.4, outline=INK, w=3 * s),
         blob(circle_pts(x - 10 * s, y - 84 * s, 14 * s, 10), seed + 1, "#ffffff", 0.3, outline=INK, w=2 * s),
         blob(circle_pts(x + 8 * s, y - 86 * s, 16 * s, 10), seed + 2, "#ffffff", 0.3, outline=INK, w=2 * s),
         ink([(x + 26 * s, y - 70 * s), (x + 40 * s, y - 70 * s), (x + 40 * s, y - 30 * s), (x + 24 * s, y - 30 * s)], 4 * s, seed + 3, amp=0.3)]
    for j in range(4):
        o.append(_c(x - 12 * s + j * 8 * s, y - 50 * s + (j % 2) * 14 * s, 2.5 * s, "#ffffff", 0.8 * frost))
    return "".join(o)


def _grave(x, gy, s, seed, t):
    """A low stone grave mound with a ring of stones and flowers."""
    o = [blob([(x - 120 * s, gy), (x - 90 * s, gy - 40 * s), (x, gy - 58 * s), (x + 90 * s, gy - 40 * s), (x + 120 * s, gy)], seed, "#8a7357", 0.8,
              outline=INK, w=3 * s)]
    for j in range(7):
        sx_ = x - 110 * s + j * 36 * s
        o.append(blob(circle_pts(sx_, gy - 4 * s, 13 * s, 8, ry=9 * s), seed + 3 + j, STONE, 0.6, outline=INK, w=2 * s))
    for j in range(3):
        fx = x - 40 * s + j * 40 * s
        o.append(ink([(fx, gy - 50 * s), (fx + 4 * s, gy - 80 * s)], 3 * s, seed + 20 + j, amp=0.3, color=GREEN))
        o.append(_c(fx + 4 * s, gy - 86 * s, 8 * s, ("#e3667a", "#f0c14a", "#8c6bd6")[j], 1.0, INK, 1.5 * s))
    o.append(_glow(x, gy - 90 * s, 50 * s, 0.25 + 0.1 * math.sin(t * 3), "#ffe9a8"))
    return "".join(o)


def _jar(x, y, s, seed):
    """A big painted clay jar standing with its foot at y."""
    o = [blob([(x - 18 * s, y), (x - 40 * s, y - 40 * s), (x - 34 * s, y - 80 * s), (x - 16 * s, y - 96 * s), (x + 16 * s, y - 96 * s),
               (x + 34 * s, y - 80 * s), (x + 40 * s, y - 40 * s), (x + 18 * s, y)], seed, "#c9783e", 0.6, outline=INK, w=3 * s),
         ink([(x - 34 * s, y - 56 * s), (x - 20 * s, y - 64 * s), (x - 6 * s, y - 56 * s), (x + 8 * s, y - 64 * s), (x + 22 * s, y - 56 * s), (x + 34 * s, y - 64 * s)],
             3 * s, seed + 1, amp=0.3, color="#7a3a1c")]
    return "".join(o)


def _knuckle(x, y, s, seed, rot=0.0):
    pts = [(x - 16 * s, y - 8 * s), (x - 5 * s, y - 13 * s), (x + 5 * s, y - 8 * s), (x + 16 * s, y - 12 * s), (x + 16 * s, y + 9 * s),
           (x + 5 * s, y + 12 * s), (x - 5 * s, y + 7 * s), (x - 16 * s, y + 11 * s)]
    return '<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (rot, x, y, blob(pts, seed, BONE, 0.3, outline=INK, w=2.4 * s))


def _cube(x, y, s, seed):
    o = [rect(x - 20 * s, y - 20 * s, x + 20 * s, y + 20 * s, seed, "#ffffff", INK, 3 * s, 0.4)]
    for (dx, dy) in ((-9, -9), (9, 9), (0, 0)):
        o.append(_c(x + dx * s, y + dy * s, 3.5 * s, INK))
    return "".join(o)


def _sheep(x, y, s, seed, t):
    o = []
    for j in range(7):
        a = j * 0.9
        o.append(_c(x + math.cos(a) * 34 * s, y - 40 * s + math.sin(a) * 18 * s, 22 * s, "#ffffff", 1.0, INK, 2.5 * s))
    o.append(_c(x, y - 40 * s, 34 * s, "#ffffff"))
    o.append(blob(circle_pts(x + 58 * s, y - 52 * s, 16 * s, 12, ry=12 * s), seed + 1, "#3b3a44", 0.4))
    o.append(_c(x + 62 * s, y - 56 * s, 2.5 * s, "#ffffff"))
    for j, lx in enumerate((-24, -8, 14, 28)):
        o.append(ink([(x + lx * s, y - 22 * s), (x + lx * s, y + 8 * s)], 5 * s, seed + 3 + j, amp=0.2, color="#3b3a44"))
    return "".join(o)


def _sarcophagus(x, gy, s, seed, open_=1.0):
    """An open golden coffin on the floor, side view; lid leaning behind."""
    o = []
    if open_ > 0:
        o.append(rect(x - 150 * s, gy - 150 * s, x + 140 * s, gy - 130 * s, seed + 9, "#d9a63c", INK, 3 * s, 0.4))
    o.append(rect(x - 160 * s, gy - 70 * s, x + 160 * s, gy, seed, GOLD, INK, 3.5 * s, 0.5))
    o.append(rect(x - 160 * s, gy - 70 * s, x + 160 * s, gy - 58 * s, seed + 1, GOLD_D, INK, 2 * s, 0.3))
    for j in range(5):
        xx = x - 120 * s + j * 60 * s
        o.append(ink([(xx, gy - 50 * s), (xx + 14 * s, gy - 40 * s), (xx, gy - 30 * s)], 3 * s, seed + 2 + j, amp=0.2, color="#3d6bb0"))
    return "".join(o)


def _mummy(x, y, s, seed):
    """A wrapped figure lying in the coffin with a striped golden mask (no face detail)."""
    o = [blob(circle_pts(x, y, 120 * s, 18, ry=22 * s), seed, "#efe4c6", 0.6, outline=INK, w=2.5 * s)]
    for j in range(7):
        xx = x - 100 * s + j * 30 * s
        o.append(ink([(xx, y - 18 * s), (xx + 12 * s, y + 18 * s)], 2 * s, seed + 2 + j, amp=0.3, color="#c9b98f"))
    hx = x + 130 * s
    o.append(blob(circle_pts(hx, y - 6 * s, 30 * s, 14, ry=26 * s), seed + 20, GOLD, 0.4, outline=INK, w=2.5 * s))
    for j in range(3):
        o.append(ink([(hx - 22 * s, y - 20 * s + j * 14 * s), (hx - 6 * s, y - 20 * s + j * 14 * s)], 4 * s, seed + 21 + j, amp=0.2, color="#3d6bb0"))
    return "".join(o)


def _senet(x, y, s, seed, piece=None, glow=0.0):
    """A small Senet board (3 x 10), top at y; `piece` (0..29) draws a lit soul-piece on that square."""
    w, h = 220 * s, 66 * s
    o = [rect(x - w / 2, y, x + w / 2, y + h, seed, "#d9b27a", INK, 3 * s, 0.4)]
    for i in range(1, 10):
        xx = x - w / 2 + i * w / 10
        o.append(ink([(xx, y + 3 * s), (xx, y + h - 3 * s)], 1.5 * s, seed + i, amp=0.1, color=WOOD_D))
    for j in (1, 2):
        yy = y + j * h / 3
        o.append(ink([(x - w / 2 + 3 * s, yy), (x + w / 2 - 3 * s, yy)], 1.5 * s, seed + 20 + j, amp=0.1, color=WOOD_D))
    if piece is not None:
        row, col = int(piece) // 10, int(piece) % 10
        if row == 1:
            col = 9 - col
        px = x - w / 2 + (col + 0.5) * w / 10
        py = y + (row + 0.5) * h / 3
        o.append(_glow(px, py, 26 * s, 0.6 + 0.3 * glow))
        o.append(blob([(px - 7 * s, py + 8 * s), (px + 7 * s, py + 8 * s), (px, py - 12 * s)], seed + 40, "#ffffff", 0.2, outline=INK, w=2 * s))
    return "".join(o)


def _soul(x, y, s, seed, t):
    """A little glowing ghost-bird (the soul) bobbing."""
    b = 6 * math.sin(t * 5) * s
    o = [_glow(x, y + b, 40 * s, 0.6, "#fff4b0"),
         blob([(x - 18 * s, y + b), (x - 26 * s, y - 14 * s + b), (x - 8 * s, y - 8 * s + b), (x, y - 26 * s + b), (x + 8 * s, y - 8 * s + b),
               (x + 26 * s, y - 14 * s + b), (x + 18 * s, y + b), (x, y + 18 * s + b)], seed, "#fffdf0", 0.4, outline=INK, w=2 * s),
         _c(x - 5 * s, y - 4 * s + b, 2.4 * s, INK), _c(x + 5 * s, y - 4 * s + b, 2.4 * s, INK)]
    return "".join(o)


def _tablet(x, y, s, seed, rot=0.0, lines=5, heart=False):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         blob([(x - 30 * s, y - 40 * s), (x + 30 * s, y - 42 * s), (x + 32 * s, y + 40 * s), (x - 32 * s, y + 42 * s)], seed, "#c89f6e", 0.8, outline=INK, w=3 * s)]
    for j in range(lines):
        yy = y - 28 * s + j * 14 * s
        for k in range(4):
            xx = x - 20 * s + k * 12 * s
            o.append(blob([(xx, yy), (xx + 7 * s, yy - 3 * s), (xx + 7 * s, yy + 3 * s)], seed + 10 + j * 4 + k, "#7a5028", 0.1))
    if heart:
        o.append(_heart(x, y + 2 * s, 1.1 * s, seed + 60))
    o.append('</g>')
    return "".join(o)


def _magnifier(x, y, s, seed, rot=-30):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         ink([(x, y + 34 * s), (x, y + 80 * s)], 9 * s, seed, amp=0.2, color=WOOD_D),
         _c(x, y, 32 * s, "#dff1fb", 0.6, INK, 4 * s),
         ink([(x - 14 * s, y - 14 * s), (x - 4 * s, y - 22 * s)], 3 * s, seed + 1, amp=0.1, color="#ffffff"),
         '</g>']
    return "".join(o)


def _scroll(x, y, s, seed, unroll=1.0, glyphs=True, blank=False):
    """A papyrus scroll unrolling downward from a rod at y."""
    L = 140 * s * unroll
    o = [rect(x - 50 * s, y, x + 50 * s, y + L + 4 * s, seed, PAPYRUS, INK, 2.5 * s, 0.5),
         blob(circle_pts(x, y, 60 * s, 12, ry=9 * s), seed + 1, "#cdb27a", 0.3, outline=INK, w=2.5 * s),
         blob(circle_pts(x, y + L + 4 * s, 60 * s, 12, ry=9 * s), seed + 2, "#cdb27a", 0.3, outline=INK, w=2.5 * s)]
    if glyphs and not blank:
        r = random.Random(seed)
        rows = int(L / (18 * s))
        for j in range(rows):
            yy = y + 16 * s + j * 18 * s
            for k in range(4):
                xx = x - 36 * s + k * 24 * s
                kind = r.randint(0, 3)
                if kind == 0:
                    o.append(_c(xx, yy, 4 * s, "#6b4a2a"))
                elif kind == 1:
                    o.append(ink([(xx - 6 * s, yy + 4 * s), (xx, yy - 6 * s), (xx + 6 * s, yy + 4 * s)], 2 * s, seed + j * 4 + k, amp=0.2, color="#6b4a2a"))
                elif kind == 2:
                    o.append(ink([(xx - 7 * s, yy), (xx + 7 * s, yy)], 2.5 * s, seed + j * 4 + k, amp=0.3, color="#6b4a2a"))
                else:
                    o.append(ink([(xx - 5 * s, yy - 5 * s), (xx + 5 * s, yy - 5 * s), (xx + 5 * s, yy + 5 * s)], 2 * s, seed + j * 4 + k, amp=0.2, color="#6b4a2a"))
    return "".join(o)


def _bench(x0, x1, top, gy, s, seed, col=WOOD):
    return (rect(x0, top, x1, top + 18 * s, seed, col, INK, 3 * s, 0.6)
            + ink([(x0 + 14 * s, top + 16 * s), (x0 + 14 * s, gy)], 8 * s, seed + 1, amp=0.3, color=WOOD_D)
            + ink([(x1 - 14 * s, top + 16 * s), (x1 - 14 * s, gy)], 8 * s, seed + 2, amp=0.3, color=WOOD_D))


def _venus(x, y, s, seed, col=IVORY):
    """The figurine: an abstract stacked-oval ivory carving (no detail), base at y."""
    o = [blob(circle_pts(x, y - 30 * s, 26 * s, 14, ry=30 * s), seed, col, 0.4, outline=INK, w=2.5 * s),
         blob(circle_pts(x, y - 76 * s, 34 * s, 16, ry=26 * s), seed + 1, col, 0.4, outline=INK, w=2.5 * s),
         blob(circle_pts(x, y - 110 * s, 14 * s, 10, ry=12 * s), seed + 2, col, 0.3, outline=INK, w=2.5 * s)]
    for j in range(3):
        o.append(ink([(x - 10 * s, y - 106 * s + j * 5 * s), (x + 10 * s, y - 106 * s + j * 5 * s)], 1.5 * s, seed + 5 + j, amp=0.2, color=BONE_D))
    return "".join(o)


def _pedestal(x, gy, s, seed, h=160):
    return (rect(x - 50 * s, gy - h * s, x + 50 * s, gy, seed, MARBLE, INK, 3 * s, 0.5)
            + rect(x - 60 * s, gy - (h + 12) * s, x + 60 * s, gy - h * s, seed + 1, MARBLE, INK, 3 * s, 0.4))


def _case(x, gy, s, seed, h=160, top=150):
    y0 = gy - (h + 12 + top) * s
    return (rect(x - 64 * s, y0, x + 64 * s, gy - (h + 12) * s, seed, "#dff1fb", "#7f97a8", 3 * s, 0.4).replace('fill="#dff1fb"', 'fill="#dff1fb" fill-opacity="0.35"')
            + ink([(x - 50 * s, y0 + 16 * s), (x - 30 * s, y0 + 50 * s)], 3 * s, seed + 2, amp=0.1, color="#ffffff", opacity=0.8))


def _skeleton(hx, hy, s, seed, f=1, hug=1.0):
    """A simple skeleton lying on its side, head at (hx, hy), body towards -f, facing f; arms reaching forward."""
    o = []
    o.append(blob(circle_pts(hx, hy, 18 * s, 12, ry=16 * s), seed, BONE, 0.3, outline=INK, w=2.2 * s))
    o.append(_c(hx + f * 6 * s, hy - 3 * s, 3.5 * s, INK))
    spine = [(hx - f * 20 * s, hy + 4 * s), (hx - f * 70 * s, hy + 8 * s), (hx - f * 110 * s, hy + 4 * s)]
    o.append(ink(spine, 5 * s, seed + 1, amp=0.2, color=BONE))
    for j in range(4):
        rx = hx - f * (34 + 12 * j) * s
        o.append(ink([(rx, hy - 6 * s), (rx + f * 4 * s, hy + 14 * s)], 3 * s, seed + 2 + j, amp=0.2, color=BONE))
    sh = (hx - f * 30 * s, hy + 6 * s)
    el = (sh[0] + f * 30 * s * hug, sh[1] + 20 * s)
    hd = (el[0] + f * 40 * s * hug, el[1] - 8 * s)
    o.append(_bone(sh, el, 0.45 * s, seed + 10))
    o.append(_bone(el, hd, 0.45 * s, seed + 11))
    kn = (hx - f * 140 * s, hy + 26 * s)
    o.append(_bone((hx - f * 110 * s, hy + 4 * s), kn, 0.5 * s, seed + 12))
    o.append(_bone(kn, (hx - f * 175 * s, hy + 18 * s), 0.5 * s, seed + 13))
    return "".join(o)


def _coins(x, y, s, seed, n=3):
    o = []
    for j in range(n):
        o.append(blob(circle_pts(x + j * 10 * s, y - j * 6 * s, 12 * s, 12, ry=8 * s), seed + j, COIN, 0.3, outline=INK, w=2 * s))
    return "".join(o)


def _speech(x, y, s, seed, sym="!", col="#fffdf6"):
    o = [blob(circle_pts(x, y, 40 * s, 16, ry=30 * s), seed, col, 0.4, outline=INK, w=3 * s),
         blob([(x - 10 * s, y + 24 * s), (x - 24 * s, y + 46 * s), (x + 4 * s, y + 28 * s)], seed + 1, col, 0.2, outline=INK, w=3 * s)]
    if sym == "!":
        o.append(ink([(x, y - 18 * s), (x, y + 4 * s)], 7 * s, seed + 2, amp=0.2))
        o.append(_c(x, y + 15 * s, 4 * s, INK))
    elif sym == "?":
        o.append(ink([(x - 10 * s, y - 10 * s), (x - 4 * s, y - 20 * s), (x + 8 * s, y - 18 * s), (x + 8 * s, y - 6 * s), (x, y), (x, y + 6 * s)], 5 * s, seed + 2, amp=0.2))
        o.append(_c(x, y + 16 * s, 4 * s, INK))
    elif sym == "...":
        for k in (-1, 0, 1):
            o.append(_c(x + k * 14 * s, y, 5 * s, INK))
    return "".join(o)


def _onscreen(x, y, R, DW, DH):
    return (min(max(x, R + 30), DW - R - 30), min(max(y, R + 30), DH - R - 30))


def _dark(DW, DH, op=0.55):
    return '<rect x="0" y="0" width="%d" height="%d" fill="%s" opacity="%.2f"/>' % (DW, DH, DARK, op)


def _water_band(DW, wy, gy, sc, seed, t, col=WATER):
    """A pool of water across the whole width, surface at wy."""
    o = [blob([(-20, wy), (DW + 20, wy), (DW + 20, gy + 200 * sc), (-20, gy + 200 * sc)], seed, col, 0.6),
         blob([(-20, wy + 60 * sc), (DW + 20, wy + 60 * sc), (DW + 20, gy + 200 * sc), (-20, gy + 200 * sc)], seed + 1, WATER_D, 0.6, opacity=0.35)]
    n = int(DW / (110 * sc)) + 1
    for j in range(n):
        xx = j * 110 * sc + 30 * sc * math.sin(t * 1.2 + j)
        o.append(ink([(xx - 30 * sc, wy + 4 * sc), (xx, wy - 2 * sc), (xx + 30 * sc, wy + 4 * sc)], 2.5 * sc, seed + 10 + j, amp=0.4, color=WATER_D))
    return "".join(o)


def _steam(x, y, sc, seed, t, n=3, w=160):
    o = []
    for j in range(n):
        v = (t * 0.35 + j / n) % 1.0
        xx = x + (j - (n - 1) / 2) * w / n * sc + 16 * math.sin(v * 6 + j) * sc
        o.append(ink([(xx, y - 140 * v * sc), (xx + 12 * sc, y - 30 * sc - 140 * v * sc), (xx - 6 * sc, y - 60 * sc - 140 * v * sc)], 5 * sc, seed + j,
                     amp=0.8, color="#ffffff", opacity=0.65 * (1 - v)))
    return "".join(o)


def _laptop(x, y, s, seed, t):
    o = [rect(x - 46 * s, y - 70 * s, x + 46 * s, y - 8 * s, seed, "#3b3a44", INK, 3 * s, 0.3),
         rect(x - 40 * s, y - 64 * s, x + 40 * s, y - 14 * s, seed + 1, "#8fc3df", INK, 1.5 * s, 0.2),
         rect(x - 56 * s, y - 8 * s, x + 56 * s, y, seed + 2, "#c9ccd2", INK, 3 * s, 0.3)]
    for j in range(3):
        o.append(ink([(x - 30 * s, y - 52 * s + j * 12 * s), (x - 30 * s + (40 + 20 * math.sin(t * 3 + j)) * s, y - 52 * s + j * 12 * s)], 3 * s, seed + 5 + j,
                     amp=0.1, color="#ffffff"))
    return "".join(o)


def _phone(x, y, s, seed):
    return (rect(x - 18 * s, y - 34 * s, x + 18 * s, y + 34 * s, seed, "#3b3a44", INK, 3 * s, 0.3)
            + rect(x - 14 * s, y - 28 * s, x + 14 * s, y + 26 * s, seed + 1, "#cfe6f5", INK, 1.2 * s, 0.2))


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    import pack_pleasure as _PPK
    if name in getattr(_PPK, "HIGH", {}):
        import inkline_acting_high as _HI
        return _HI.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    if name in getattr(_PPK, "CLEAN", {}):
        import inkline_acting_clean as _CLN
        return _CLN.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    if name in getattr(_PPK, "PETS", {}):
        import inkline_acting_pets as _PET
        return _PET.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    if name in getattr(_PPK, "JEALOUS", {}):
        import inkline_acting_jealous as _JEA
        return _JEA.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    if name in getattr(_PPK, "INJURY", {}):
        import inkline_acting_injury as _INJ
        return _INJ.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    if name in getattr(_PPK, "TOILET", {}):
        import inkline_acting_toilet as _TLT
        return _TLT.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    if name in getattr(_PPK, "SLEEP", {}):
        import inkline_acting_sleep as _SLP
        return _SLP.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    A = _base(base)
    k = _ramp(secs)
    r = random.Random(seed)
    t = secs
    o, pre = [], []
    W = lambda px, py, dy=0.0: _W(cx, gy, sc, sx, px, py, dy)  # noqa: E731

    # ============================================================ the hook
    if name == "coldhungry":
        sh = math.sin(t * 38)
        p = pose(ll=8, lk=-10, rl=-8, rk=-8, lean=10, head=14)
        reach(p, 1, 34, -150 + 6 * math.sin(t * 6), lean=10)       # holding the empty belly
        reach(p, -1, 30, -206, lean=10)                           # hugging the chest
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 3.5 * sh * sc
        A["face"] = dict(eyes="wide", mouth="wavy", brow=16)
        bx, by = W(46, -150)
        g = 0.5 + 0.5 * math.sin(t * 5)
        o.append(ink([(bx + sx * 20 * sc, by - 10 * sc), (bx + sx * 34 * sc, by - 20 * sc), (bx + sx * 46 * sc, by - 6 * sc),
                      (bx + sx * 58 * sc, by - 18 * sc), (bx + sx * 72 * sc, by - 4 * sc)], 4 * sc, seed + 3, amp=0.8, color=RED, opacity=0.4 + 0.6 * g))
        mx, my = W(40, -258)
        o.append(_puffs(mx, my, sc, seed + 10, t, dirn=sx))
        o.append(_snowfall(cx, gy, sc, seed + 30, t))

    elif name in ("darkeyes", "eyesclose"):
        sh = math.sin(t * 30)
        close = name == "eyesclose"
        p = pose(la=150, le=110, ra=150, re=110, ll=28, lk=-46, rl=-20, rk=-40, lean=-14 if close else -6, head=12)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = (2.5 + (3 if close else 0)) * sh * sc
        A["dy"] = 26 * sc * k
        A["face"] = dict(eyes="wide", mouth="o", brow=18, gaze=(3, -1))
        pre.append(_dark(DW, DH, 0.5 if not close else 0.62))
        f = sx
        if not close:
            spots = ((420, -180, 1.1, 0.0), (650, -270, 0.9, 0.4), (330, -360, 0.8, 0.8), (800, -150, 1.0, 1.2), (-420, -300, 0.8, 1.5), (-650, -180, 0.9, 1.8))
            for j, (ox, oy, s_, t0) in enumerate(spots):
                if t > t0:
                    a = _clamp((t - t0) / 0.3, 0, 1)
                    ex = cx + f * (ox - 40 * min(1.0, t * 0.2)) * sc
                    o.append('<g opacity="%.2f">%s</g>' % (a, _eye_pair(ex, gy + oy * sc, s_ * sc * 1.3, seed + 10 * j, t, blink_ph=0.3 * j, look=-f)))
        else:
            u = ease(_clamp(t / 2.4, 0, 1))
            wx = cx + f * (640 - 200 * u) * sc
            o.append(_wolf_head(wx, gy - 250 * sc, (1.2 + 0.35 * u) * sc, seed + 20, f, t))
            o.append(_eye_pair(cx + f * 900 * sc, gy - 300 * sc, 0.8 * sc, seed + 40, t, 0.5, -f))
            hx, hy = W(0, -300, A["dy"])
            o.append(_drops(hx, hy, sc, seed + 50, t * 1.5))

    elif name == "trudge":
        ph = t * 1.0
        A["walk"] = ph % 1.0
        p = pose(la=-10, le=10, ra=-14, re=10, lean=26, head=24)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = sx * _clamp(DW * 0.03 * t, 0, DW * 0.12)
        A["face"] = dict(eyes="squint", mouth="wavy", brow=18)
        A["flip"] = sx < 0
        X = cx + A["dx"]
        hx = X - sx * 30 * sc
        tip = (X - sx * 200 * sc, gy - 4 * sc)
        o.append(ink([(hx, gy - 120 * sc), tip], 16 * sc, seed + 2, amp=0.6, color=INK))
        o.append(ink([(hx, gy - 120 * sc), tip], 11 * sc, seed + 3, amp=0.6, color=WOOD))
        o.append(_dust(tip[0], gy, sc, seed + 5, t))
        o.append(_drops(X + sx * 10 * sc, gy - 300 * sc, sc, seed + 6, t * 1.2))

    elif name == "hunt":
        ph = (t % 1.4) / 1.4
        thr = _clamp((ph - 0.25) / 0.2, 0, 1)
        p = pose(ll=30, lk=-30, rl=-34, rk=-10, lean=14 - 20 * thr, head=-4)
        p["ra"], p["re"] = 160 - 120 * ease(thr), 20
        reach(p, -1, 50, -230, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = sx * 10 * math.sin(t * 9) * sc
        A["face"] = dict(eyes="squint", mouth="o", brow=-14)
        if thr < 1:
            a = math.radians(160 - 120 * ease(thr))
            hx = cx + A["dx"] + sx * (30 + math.sin(a) * 116) * sc
            hy = gy + (-222 + math.cos(a) * 116) * sc
            o.append(_spear((hx - sx * 80 * sc, hy + 10 * sc), (hx + sx * 80 * sc, hy - 10 * sc), sc, seed + 3))
        else:
            v = (ph - 0.45) / 0.55
            x0 = cx + sx * (140 + 900 * v) * sc
            y0 = gy - (250 - 60 * v) * sc
            o.append(_spear((x0 - sx * 120 * sc, y0 + 10 * sc), (x0, y0), sc, seed + 3))
            o.append(_streaks(x0 - sx * 140 * sc, y0, 4, 120 * sc, seed + 9, sx, gt, 20 * sc, op=0.6))

    elif name == "eatmeat":
        ph = t * 2.6
        bite = max(0.0, math.sin(ph * 3.14))
        p = _sit(lean=6, head=6 - 8 * bite)
        reach(p, 1, 54, -248 + 10 * bite, lean=6)
        reach(p, -1, 40, -232 + 10 * bite, lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="closed" if bite > 0.5 else "squint", mouth="grin", brow=4)
        mx, my = W(60, -250 + 10 * bite, A["dy"])
        o.append(_drumstick(mx, my, sc, seed + 4, bite=_clamp(t / 1.2, 0, 1), rot=-sx * 20))
        for j in range(3):
            u = (t * 2 + j / 3) % 1
            o.append(_c(mx + sx * (20 + 50 * u) * sc, my - 30 * math.sin(u * 3.1) * sc + 40 * u * sc, 3.5 * sc, "#b5563b", 1 - u))

    elif name == "sleep":
        u = ease(_clamp(t / 0.5, 0, 1))
        p = pose(la=170, le=40, ra=170, re=40, ll=10, rl=-6, lk=-20, rk=-10, lean=0, head=0)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = -90 * sx * u
        A["pivot"] = "hip"
        A["dy"] = 96 * sc * u
        A["free"] = True
        A["face"] = dict(eyes="closed", mouth="o", brow=0)
        A["breath"] = 2.5
        hx, hy = W(-164, -40)
        o.append(_zzz(hx, hy - 30 * sc, sc * 1.4, seed + 3, t))

    elif name == "repeat":
        p = pose(ll=8, rl=-8, lean=-4, head=-6)
        reach(p, 1, 50, -330, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="flat", brow=-6)
        hx, hy = W(50, -330)
        o.append(_spear((hx - sx * 6 * sc, hy + 140 * sc), (hx, hy - 30 * sc), sc, seed + 2))
        # a looping arrow around him
        R_ = 210 * sc
        c0 = (cx, gy - 170 * sc)
        a0 = t * 4.0
        pts = [(c0[0] + math.cos(a0 + a) * R_, c0[1] + math.sin(a0 + a) * R_ * 0.55) for a in [i * 0.25 for i in range(19)]]
        o.append(ink(pts, 7 * sc, seed + 6, amp=0.3, color=RED))
        o.append(_arrow(pts[-2], pts[-1], 8 * sc, seed + 7))

    elif name in ("dig_spear", "dig_flutedice", "dig_beer"):
        u = _clamp((t - 0.25) / 1.0, 0, 1)
        brush = math.sin(t * 14)
        lift = ease(_clamp((t - 1.0) / 0.5, 0, 1))
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=30 - 34 * lift, head=24 - 30 * lift)
        if lift < 0.5:
            reach(p, 1, 100 + 14 * brush, -110, lean=30)
        else:
            reach(p, 1, 62, -300, lean=-4)
        reach(p, -1, 70, -130, lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide" if lift > 0.3 else "squint", mouth="o" if lift > 0.3 else "flat", brow=10, gaze=(3, 3) if lift < 0.3 else (2, -3))
        gx = cx + sx * 150 * sc
        pre.append(blob(circle_pts(gx, gy - 4 * sc, 80 * sc, 14, ry=14 * sc), seed + 2, "#8a6a45", 0.6, outline=INK, w=2.5 * sc))
        if lift < 0.5:
            o.append(_dirt(gx, gy - 10 * sc, sc, seed + 3, t))
        hx, hy = W(62, -300, A["dy"]) if lift >= 0.5 else (gx, gy - (12 + 30 * u) * sc)
        # the find rises out of the earth and into the raised hand
        fx = gx + (hx - gx) * lift
        fy = gy - (14 + 30 * u) * sc + (hy - (gy - (14 + 30 * u) * sc)) * lift
        if name == "dig_spear":
            o.append(_spear((fx - sx * 90 * sc, fy + 20 * sc), (fx + sx * 70 * sc, fy - 20 * sc), sc, seed + 6))
        elif name == "dig_flutedice":
            o.append(_flute((fx - 60 * sc, fy + 8 * sc), (fx + 60 * sc, fy - 8 * sc), sc, seed + 6))
            for j in range(3):
                o.append(_knuckle(gx + (j - 1) * 50 * sc + sx * 40 * sc, gy - (20 + 26 * u) * sc - 40 * sc * ease(_clamp((t - 0.6 - 0.15 * j) / 0.4, 0, 1)),
                                  sc * 1.2, seed + 20 + j, rot=40 * j))
        else:
            o.append(_jar(fx, fy + 40 * sc, sc * 0.8, seed + 6))
            o.append(_bubbles(fx, fy - 40 * sc, 20, sc, seed + 30, t, n=4))
        if lift > 0.6:
            o.append(_spark(fx, fy, sc * 1.4, seed + 40, t))

    # ============================================================ music
    elif name == "vulture":
        # holding the flute up to the light, the vulture it came from beside it
        p = pose(ll=8, rl=-8, lean=-6, head=-10)
        reach(p, 1, 70, -300, lean=-6)
        reach(p, -1, 50, -290, lean=-6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="o", brow=10, gaze=(3, -2))
        hx, hy = W(64, -300)
        o.append(_flute((hx - 60 * sc, hy + 6 * sc), (hx + 60 * sc, hy - 6 * sc), sc, seed + 3))
        u = ease(_clamp(t / 0.6, 0, 1))
        R_ = 190 * sc * u
        bx, by = _onscreen(cx + sx * 430 * sc, gy - 420 * sc, 190 * sc, DW, DH)
        if u > 0.05:
            # the bird, wings out, one wing bone glowing gold
            fl = math.sin(t * 5) * 0.25
            body = [(bx - 30 * sc, by + 10 * sc), (bx, by - 20 * sc), (bx + 30 * sc, by + 10 * sc), (bx + 16 * sc, by + 60 * sc), (bx - 16 * sc, by + 60 * sc)]
            cont = [rect(bx - 220 * sc, by - 220 * sc, bx + 220 * sc, by + 220 * sc, seed + 4, "#cfe6f5", None, 0, 0.4)]
            cont.append(blob(body, seed + 5, "#4a3c34", 0.5, outline=INK, w=2.5 * sc))
            cont.append(blob(circle_pts(bx, by - 26 * sc, 26 * sc, 10, ry=10 * sc), seed + 14, "#f3eee2", 0.4))
            cont.append(blob(circle_pts(bx, by - 46 * sc, 16 * sc, 10), seed + 6, "#e7b7a0", 0.3, outline=INK, w=2 * sc))
            cont.append(_c(bx + 6 * sc, by - 50 * sc, 2.5 * sc, INK))
            cont.append(blob([(bx + 12 * sc, by - 50 * sc), (bx + 34 * sc, by - 42 * sc), (bx + 14 * sc, by - 38 * sc)], seed + 7, GOLD, 0.2, outline=INK, w=1.5 * sc))
            for side in (-1, 1):
                wpts = [(bx, by), (bx + side * 80 * sc, by - (40 + 40 * fl) * sc), (bx + side * 170 * sc, by - (10 + 60 * fl) * sc),
                        (bx + side * 150 * sc, by + 20 * sc), (bx + side * 60 * sc, by + 26 * sc)]
                cont.append(blob(wpts, seed + 8 + side, "#4a3c34", 0.6, outline=INK, w=2.5 * sc))
                for fth in range(4):
                    fx_ = bx + side * (70 + 26 * fth) * sc
                    cont.append(ink([(fx_, by + 18 * sc), (fx_ + side * 6 * sc, by + 40 * sc)], 5 * sc, seed + 30 + fth, amp=0.2, color="#4a3c34"))
            gx0, gy0 = bx + 20 * sc, by - 6 * sc
            gx1, gy1 = bx + 120 * sc, by - (30 + 50 * fl) * sc
            cont.append(_glow((gx0 + gx1) / 2, (gy0 + gy1) / 2, 50 * sc, 0.5 + 0.3 * math.sin(t * 6)))
            cont.append(_bone((gx0, gy0), (gx1, gy1), sc * 0.8, seed + 12, col="#fff1b8"))
            o.append(_bubble(bx, by, R_, (hx + sx * 50 * sc, hy - 10 * sc), seed + 13, "".join(cont)))

    elif name == "nometal":
        from inkline_acting_pleasure import action as _pl1
        A = _pl1("carve", secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
        ix, iy = cx + sx * 40 * sc, gy - 420 * sc
        u = ease(_clamp(t / 0.4, 0, 1))
        # a steel knife, struck out
        kn = [rect(ix - 70 * sc * u, iy - 10 * sc, ix + 20 * sc * u, iy + 10 * sc, seed + 70, "#c9d0d8", INK, 3 * sc, 0.3),
              rect(ix + 20 * sc * u, iy - 12 * sc, ix + 70 * sc * u, iy + 12 * sc, seed + 71, WOOD_D, INK, 3 * sc, 0.3)]
        if u > 0.9 and t > 0.6:
            kn.append(_X((ix - 80 * sc, iy - 50 * sc), (ix + 80 * sc, iy + 50 * sc), sc, seed + 72))
        A["post"] = A["post"] + "".join(kn)
        return A

    elif name == "singclap":
        ph = (t * 2.2 + (seed % 3) * 0.0) % 1.0
        cl = abs(math.cos(ph * math.pi))
        p = pose(ll=10 * math.sin(ph * 6.28), lk=-14, rl=-10 * math.sin(ph * 6.28), rk=-10, lean=-4, head=-12)
        reach(p, 1, 60 + 26 * (1 - cl), -246, lean=-4)
        reach(p, -1, 40 - 26 * (1 - cl), -246, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -10 * sc * abs(math.sin(ph * 6.28)) * k
        A["face"] = dict(eyes="closed", mouth="o" if (t * 3) % 1 < 0.5 else "grin", brow=8)
        hx, hy = W(50, -250, A["dy"])
        if cl > 0.9:
            o.append(_spark(hx, hy, sc, seed + 3, t, n=8))
        mx, my = W(30, -290, A["dy"])
        o.append(_notes(mx, my, sc, seed + 10, t, n=2))

    elif name == "circledance":
        ph = (t * 1.3) % 1.0           # in step: everyone on the same beat
        s1 = math.sin(ph * 6.28)
        p = pose(la=95, le=10, ra=95, re=10, ll=22 * max(0, s1), lk=-30 * max(0, s1), rl=22 * max(0, -s1), rk=-30 * max(0, -s1), lean=0, head=-8)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 30 * s1 * sc
        A["dy"] = -12 * sc * abs(s1) * k
        A["face"] = dict(eyes="closed", mouth="grin", brow=6)
        if partner_x is not None and partner_x > cx:
            y0 = gy - 222 * sc + A["dy"]
            x0 = cx + A["dx"] + 116 * sc
            x1 = partner_x + A["dx"] - 116 * sc
            if x1 > x0:
                o.append(ink([(x0, y0), ((x0 + x1) / 2, y0 + 30 * sc), (x1, y0)], 9 * sc, seed + 3, amp=0.3, color="#f4c45a", opacity=0.7))
                o.append(_hearts((x0 + x1) / 2, y0 - 40 * sc, sc, seed + 5, t, 1))

    elif name == "rotaway":
        u = _clamp((t - 0.3) / 2.2, 0, 1)
        p = pose(ll=6, rl=-6, lean=10, head=18)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="frown", brow=14, gaze=(3, 3))
        dx0 = cx + sx * 230 * sc
        col = "#a8743f" if u < 0.01 else ("#%02x%02x%02x" % (int(168 - 60 * u), int(116 - 30 * u), int(63 + 20 * u)))
        op = 1.0 - 0.85 * u
        lg = [rect(dx0 - 110 * sc, gy - 70 * sc + 40 * sc * u, dx0 + 110 * sc - 80 * sc * u, gy - 2 * sc, seed + 3, col, INK, 3.5 * sc, 1.2),
              blob(circle_pts(dx0 + 110 * sc - 80 * sc * u, gy - 36 * sc + 20 * sc * u, 16 * sc * (1 - 0.5 * u), 12, ry=34 * sc * (1 - 0.6 * u)), seed + 5, WOOD_D, 0.5,
                   outline=INK, w=3 * sc)]
        for cr in range(int(5 * u)):
            lg.append(ink([(dx0 - 90 * sc + cr * 40 * sc, gy - 60 * sc + 40 * sc * u), (dx0 - 80 * sc + cr * 40 * sc, gy - 30 * sc)], 2.5 * sc, seed + 40 + cr, amp=0.6))
        gr = [blob(circle_pts(dx0 + 190 * sc, gy - 40 * sc + 20 * sc * u, 30 * sc * (1 - 0.6 * u), 12, ry=36 * sc * (1 - 0.5 * u)), seed + 4, "#d9a441", 0.8,
                   outline=INK, w=3 * sc)]
        pre.append('<g opacity="%.2f">%s</g>' % (op, "".join(lg + gr)))
        for j in range(10):
            v = (t * 0.6 + j / 10) % 1.0
            if u > 0.1:
                o.append(_c(dx0 + r.uniform(-80, 120) * sc, gy - 40 * sc + 40 * v * sc, 3.5 * sc, "#7a6a55", (1 - v) * min(1, u * 3)))
        if u > 0.4:
            o.append(_cloud(dx0 + 20 * sc, gy - 40 * sc - 30 * u * sc, 0.8 * sc, seed + 30, col="#d6cfc2", op=0.5 * u))

    # ============================================================ art
    elif name == "ochre":
        ph = t * 2.4
        g = math.sin(ph * 6.28)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=30, head=26)
        reach(p, 1, 110 + 14 * g, -118 + 6 * abs(g), lean=30)
        reach(p, -1, 90, -104, lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="o", brow=-8, gaze=(3, 4))
        bx = cx + sx * 160 * sc
        pre.append(blob([(bx - 50 * sc, gy - 30 * sc), (bx + 50 * sc, gy - 30 * sc), (bx + 40 * sc, gy), (bx - 40 * sc, gy)], seed + 2, STONE, 0.5, outline=INK, w=3 * sc))
        pre.append(blob(circle_pts(bx, gy - 30 * sc, 44 * sc, 14, ry=8 * sc), seed + 3, OCHRE, 0.4))
        hx, hy = W(110 + 14 * g, -118 + 6 * abs(g), A["dy"])
        o.append(blob(circle_pts(hx, hy + 16 * sc, 12 * sc, 10, ry=18 * sc), seed + 4, STONE_D, 0.3, outline=INK, w=2 * sc))
        for j in range(5):
            v = (t * 1.5 + j / 5) % 1.0
            o.append(_c(bx + (j - 2) * 18 * sc + 20 * v * sc, gy - 34 * sc - 70 * v * sc, (4 + 6 * v) * sc, OCHRE, 0.7 * (1 - v)))

    elif name == "kidpress":
        # the child's hand flat on the wall (palm to us), then a laugh
        laugh = t > 1.6
        if partner_x is not None:
            A["flip"] = partner_x > cx          # the hand goes up on the side away from the grown-up
            sx = -1 if A["flip"] else 1
        p = pose(ll=6, rl=-6, lean=-4, head=-10)
        reach(p, 1, 76, -330, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed" if laugh else "wide", mouth="grin" if laugh else "o", brow=10)
        if laugh:
            A["dy"] = -10 * sc * abs(math.sin(t * 9))
        hx, hy = cx + sx * 86 * sc, gy - 340 * sc + A["dy"]     # (sc is the child's own size)
        A["focus"] = (hx, hy)
        u = _clamp((t - 0.4) / 1.0, 0, 1)
        if u > 0:
            rr = random.Random(seed + 9)
            for j in range(40):
                a = rr.uniform(0, 6.28)
                d = rr.uniform(36, 80) * sc
                o.append(_c(hx + math.cos(a) * d, hy + math.sin(a) * d, rr.uniform(2, 5) * sc, OCHRE, 0.8 * min(1, u * 1.5)))
            o.append(_c(hx, hy, 72 * sc, OCHRE, 0.22 * u))
        if laugh:
            o.append(_drops(hx - sx * 70 * sc, hy - 40 * sc, sc, seed + 20, t))

    elif name == "blowpaint":
        # kneeling next to the child, blowing paint through a hollow bone over the child's hand
        X = cx
        if partner_x is not None:
            side = 1 if cx >= partner_x else -1
            X = partner_x + side * 120 * sc
            A["dx"] = X - cx
            A["flip"] = partner_x < X
        f = -1 if A["flip"] else 1
        p = pose(ll=8, rl=-8, lean=10, head=-14)
        reach(p, 1, 86, -268, lean=10)
        reach(p, -1, 60, -262, lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o", brow=4, blush=True, gaze=(3, -2))
        sk = 0.72 * sc
        kx = partner_x if partner_x is not None else X + f * 120 * sc
        tx, ty = kx + f * 86 * sk, gy - 340 * sk
        mx, my = X + f * 46 * sc, gy - 262 * sc
        ang = math.atan2(ty - my, tx - mx)
        tube = (mx + math.cos(ang) * 80 * sc, my + math.sin(ang) * 80 * sc)
        o.append(_bone((mx, my), tube, sc * 0.55, seed + 3))
        mx, my = tube[0] - f * 90 * sc, tube[1]
        for j in range(10):
            v = (t * 2.4 + j / 10) % 1.0
            o.append(_c(mx + f * 90 * sc + (tx - mx - f * 90 * sc) * v + r.uniform(-8, 8) * sc, my + (ty - my) * v + r.uniform(-8, 8) * sc, 3.5 * sc, OCHRE, 0.85 * (1 - v * 0.5)))

    elif name == "crawllamp":
        ph = t * 1.8
        s1 = math.sin(ph * 6.28)
        p = pose(ll=100 + 8 * s1, lk=-118, rl=90 - 8 * s1, rk=-100, lean=62, head=-40)
        reach(p, 1, 150 + 12 * s1, -40, lean=62)
        reach(p, -1, 120 - 12 * s1, -30, lean=62)
        A["pose"] = mix_pose(base, p, k)
        A["flip"] = sx < 0
        A["dy"] = (82 * sc + 4 * sc * abs(s1)) * k
        A["dx"] = sx * _clamp(DW * 0.025 * t, 0, DW * 0.1)
        A["face"] = dict(eyes="wide", mouth="flat", brow=6, gaze=(3, -3))
        X = cx + A["dx"]
        lx, ly = X + sx * 160 * sc, gy - 4 * sc
        pre.append(_dark(DW, DH, 0.45))
        o.append(_lamp(lx, ly, sc * 1.2, seed + 3, t))

    elif name == "cavecinema":
        # holding a torch up to the wall: painted horses and bison GALLOP across it
        p = pose(la=10, le=20, ll=4, rl=-4, lean=-6, head=-18)
        reach(p, 1, 46 + 10 * math.sin(t * 2), -330, lean=-6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="o", brow=12, gaze=(1, -4))
        hx, hy = W(46 + 10 * math.sin(t * 2), -330)
        o.append(_torch(hx, hy, sc, seed + 5, t))
        fl = 0.85 + 0.15 * math.sin(t * 13) * math.sin(t * 7)
        wy = gy - 470 * sc
        span = DW * 0.9
        for j in range(4):
            ax = DW * 0.05 + ((t * 170 * sc + j * span / 4) % span)
            if j % 2:
                pre.append(_bison(ax, wy + 50 * sc, 1.2 * sc, seed + 30 + j, t, op=0.9 * fl))
            else:
                pre.append(_horse(ax, wy + (j * 20) * sc, 1.3 * sc, seed + 30 + j, t, op=0.95 * fl))
        pre.append(_glow(hx, hy - 60 * sc, 120 * sc, 0.25 * fl, "#ffd98a"))

    elif name == "sitwatch":
        p = _sit(lean=-4, head=-20)
        reach(p, 1, 50, -150, lean=-4)
        reach(p, -1, 30, -140, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="wide", mouth="o", brow=12, gaze=(0, -4))
        A["breath"] = 0.4

    # ============================================================ beer
    elif name == "brewbubble":
        from inkline_acting_pleasure import action as _pl1
        A = _pl1("stir", secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
        hc = cx + sx * 150 * sc
        grow = ease(_clamp(t / 1.2, 0, 1))
        A["post"] = A["post"] + _bubbles(hc, gy - 12 * sc, 46, sc, seed + 60, t, n=9, rate=1.2, big=1.0 + grow)
        A["post"] = A["post"] + blob(circle_pts(hc, gy - 14 * sc - 16 * grow * sc, 54 * sc, 16, ry=(10 + 10 * grow) * sc), seed + 61, FOAM, 0.6,
                                     outline=INK, w=2 * sc, opacity=0.9 * grow)
        if t > 0.8:
            A["face"] = dict(eyes="wide", mouth="o", brow=16, gaze=(3, 4))
        return A

    elif name == "nolager":
        u = _clamp(t / 0.5, 0, 1)
        swap = t > 1.3
        p = pose(ll=6, rl=-6, lean=-2, head=-6)
        reach(p, 1, 70, -250, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open" if not swap else "squint", mouth="smile" if not swap else "wavy", brow=4 if not swap else 14)
        hx, hy = W(70, -250)
        if not swap:
            o.append(_lager(hx, hy + 40 * sc, sc * 1.2, seed + 3))
            if t > 0.7:
                v = ease(_clamp((t - 0.7) / 0.25, 0, 1))
                o.append(_X((hx - 70 * sc * v, hy - 90 * sc * v), (hx + 70 * sc * v, hy + 50 * sc * v), sc, seed + 4))
        else:
            o.append(_bowl(hx, hy, sc * 1.2, seed + 6))
            o.append(_drops(hx, hy - 40 * sc, sc, seed + 7, t))

    elif name == "gravefeast":
        # a toast to the grave in the middle of the feast
        u = ease(_clamp(t / 0.8, 0, 1))
        p = pose(la=20, le=30, ll=4, rl=-4, lean=-4, head=-8 * u)
        reach(p, 1, 40 + 10 * u, -230 - 100 * u, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed" if u > 0.8 else "open", mouth="smile", brow=10)
        bx, by = W(40 + 10 * u, -238 - 100 * u)
        o.append(_bowl(bx, by, sc, seed + 5))
        gx = DW * 0.5
        if partner_x is None or partner_x > cx:
          pre.append(_grave(gx, gy, sc * 1.1, seed + 2, t))
          for j in range(3):
            fx = gx - 200 * sc + j * 200 * sc
            pre.append(blob(circle_pts(fx, gy + 30 * sc, 30 * sc, 12, ry=11 * sc), seed + 20 + j, WOOD, 0.4, outline=INK, w=2 * sc))
            pre.append(blob(circle_pts(fx, gy + 20 * sc, 20 * sc, 10, ry=11 * sc), seed + 30 + j, ("#b5563b", "#d9a441", "#7d4f9e")[j], 0.4, outline=INK, w=1.8 * sc))

    elif name == "carryjar":
        A["walk"] = (t * 1.4) % 1.0
        p = pose(lean=4, head=-2)
        reach(p, 1, 20, -330, lean=4)
        reach(p, -1, -20, -330, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = sx * _clamp(DW * 0.05 * t, 0, DW * 0.16)
        A["flip"] = sx < 0
        A["face"] = dict(eyes="open", mouth="smile", brow=4)
        X = cx + A["dx"]
        o.append(_jar(X, gy - 330 * sc, sc * 0.9, seed + 3))

    # ============================================================ games
    elif name == "armwrestle":
        X = cx
        f = sx
        if partner_x is not None:
            f = 1 if partner_x > cx else -1
            mid = (cx + partner_x) / 2
            X = mid - f * 150 * sc
            A["dx"] = X - cx
            A["flip"] = f < 0
        push = math.sin(t * 2.2) * (1 if f > 0 else -1)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=34, head=16)
        reach(p, 1, 128 + 14 * push, -170 - 10 * abs(push), lean=34)
        reach(p, -1, 80, -110, lean=34)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["dx"] += 4 * math.sin(t * 31) * sc
        A["face"] = dict(eyes="squint", mouth="wavy", brow=-18)
        if f > 0:
            rx = X + 150 * sc
            pre.append(blob([(rx - 70 * sc, gy), (rx - 60 * sc, gy - 60 * sc), (rx, gy - 76 * sc), (rx + 60 * sc, gy - 60 * sc), (rx + 70 * sc, gy)], seed + 2,
                            STONE, 0.8, outline=INK, w=3 * sc))
            o.append(_spark(rx + push * 10 * sc, gy - 160 * sc, sc, seed + 3, t, n=7))
        hx, hy = W(0, -300, A["dy"])
        o.append(_drops(X, hy, sc, seed + 6, t * 1.3))

    elif name == "cubevsbone":
        p = pose(ll=6, rl=-6, lean=-4, head=-8)
        reach(p, 1, 60, -320, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="grin", brow=6)
        hx, hy = W(60, -320)
        o.append(_knuckle(hx, hy - 20 * sc, sc * 2.0, seed + 3, rot=10 * math.sin(t * 3)))
        o.append(_spark(hx, hy - 20 * sc, sc * 1.4, seed + 4, t))
        qx, qy = cx - sx * 230 * sc, gy - 380 * sc
        o.append(_cube(qx, qy, sc * 2.0, seed + 5))
        if t > 0.5:
            v = ease(_clamp((t - 0.5) / 0.25, 0, 1))
            o.append(_X((qx - 60 * sc * v, qy - 60 * sc * v), (qx + 60 * sc * v, qy + 60 * sc * v), sc, seed + 6))

    elif name == "sheepankle":
        p = pose(ll=6, rl=-6, lean=-4, head=-6)
        reach(p, 1, 128, -300, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 1.2) < 0.6 else "flat", brow=6)
        bx, by = _onscreen(cx + sx * 420 * sc, gy - 400 * sc, 200 * sc, DW, DH)
        u = ease(_clamp(t / 0.5, 0, 1))
        cont = [_sheep(bx - 30 * sc, by + 30 * sc, 1.5 * sc, seed + 3, t)]
        ax_, ay_ = bx - 30 * sc + 14 * 1.5 * sc, by + 30 * sc - 4 * sc
        cont.append(_glow(ax_, ay_, 26 * sc, 0.8))
        cont.append(_c(ax_, ay_, 18 * sc, "none", 1.0, RED, 4 * sc))
        if t > 0.8:
            v = ease(_clamp((t - 0.8) / 0.5, 0, 1))
            cont.append(_arrow((ax_ + 20 * sc, ay_ - 10 * sc), (ax_ + (20 + 80 * v) * sc, ay_ - (10 + 60 * v) * sc), 6 * sc, seed + 6))
            cont.append(_knuckle(ax_ + 130 * sc, ay_ - 100 * sc, sc * 1.8 * v, seed + 7))
        o.append(_bubble(bx, by, 200 * sc * u, W(128, -300), seed + 8, "".join(cont)))

    elif name == "knuckleroll":
        ph = t % 2.4
        throw = _clamp(ph / 0.35, 0, 1)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=24, head=18)
        reach(p, 1, 60 + 70 * ease(throw), -170 + 70 * ease(throw), lean=24)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide", mouth="o", brow=10, gaze=(3, 4))
        v = ease(_clamp((ph - 0.3) / 1.1, 0, 1))
        bx = cx + sx * (140 + 300 * v) * sc
        by = gy - (30 + 160 * math.sin(v * math.pi) * (1 - v * 0.6)) * sc
        landed = v >= 0.999
        o.append(_knuckle(bx, by, sc * 2.6, seed + 3, rot=0 if landed else v * 720))
        if not landed and v > 0:
            o.append(_streaks(bx - sx * 40 * sc, by, 3, 50 * sc, seed + 4, sx, gt, 16 * sc, op=0.5))
        if ph > 1.2:
            # the four ways a knucklebone can land
            for j in range(4):
                qx = cx + sx * (60 + 110 * j) * sc
                qy = gy - 470 * sc
                pop = ease(_clamp((ph - 1.2 - 0.12 * j) / 0.2, 0, 1))
                o.append(_knuckle(qx, qy, sc * 1.3 * pop, seed + 10 + j, rot=(0, 90, 180, 45)[j]))
            o.append(_c(cx + sx * 60 * sc, gy - 470 * sc, 34 * sc, "none", 1.0, RED, 4 * sc))

    elif name == "wincheer":
        ph = (t * 2.0) % 1.0
        p = pose(la=160, le=20, ra=160, re=20, ll=20, lk=-40, rl=-20, rk=-40, lean=-6, head=-14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -40 * sc * abs(math.sin(ph * math.pi)) * k
        A["face"] = dict(eyes="closed", mouth="grin", brow=10)
        hx, hy = W(0, -340, A["dy"])
        o.append(_stars(hx, hy - 30 * sc, sc, seed + 3, t, n=5, r=80))

    elif name == "losegroan":
        p = pose(ll=6, rl=-6, lean=24, head=30)
        reach(p, 1, 30, -270, lean=24)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="frown", brow=18)
        hx, hy = W(30, -380)
        o.append(_cloud(hx, hy - 30 * sc, 0.8 * sc, seed + 3, col="#9aa4b5", op=0.95))
        for j in range(4):
            v = (t * 1.6 + j / 4) % 1.0
            o.append(ink([(hx - 40 * sc + j * 26 * sc, hy - 10 * sc + 80 * v * sc), (hx - 44 * sc + j * 26 * sc, hy + 6 * sc + 80 * v * sc)], 3 * sc, seed + 10 + j,
                         amp=0.1, color="#5b8fd1", opacity=1 - v))

    elif name == "placeboard":
        # lowering a Senet board into an open coffin
        u = ease(_clamp(t / 1.4, 0, 1))
        p = pose(ll=24, lk=-30, rl=-10, rk=-20, lean=10 + 30 * u, head=10 + 20 * u)
        reach(p, 1, 110, -240 + 120 * u, lean=10 + 30 * u)
        reach(p, -1, 80, -240 + 120 * u, lean=10 + 30 * u)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="flat", brow=8)
        gx = cx + sx * 300 * sc
        pre.append(_sarcophagus(gx, gy, sc * 0.9, seed + 2))
        hx, hy = W(100, -250 + 120 * u)
        o.append(_senet(hx, hy - 40 * sc, sc * 0.7, seed + 4))
        if u > 0.95:
            o.append(_spark(gx, gy - 90 * sc, sc * 1.3, seed + 5, t))

    elif name == "kingtomb":
        p = pose(la=10, le=40, ra=10, re=40, ll=6, rl=-6, lean=24, head=34)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="flat", brow=6)
        gx = cx + sx * 330 * sc
        pre.append(_sarcophagus(gx, gy, sc * 1.1, seed + 2))
        pre.append(_mummy(gx - 10 * sc, gy - 82 * sc, sc * 1.0, seed + 3))
        for j in range(3):
            pop = ease(_clamp((t - 0.3 - 0.3 * j) / 0.3, 0, 1))
            if pop > 0:
                bx = gx - 160 * sc + j * 160 * sc
                o.append(_senet(bx, gy - (190 + 20 * j) * sc - 20 * (1 - pop) * sc, sc * 0.6 * pop, seed + 10 + j))
        o.append(_spark(gx + 120 * sc, gy - 120 * sc, sc, seed + 20, t, col=GOLD))

    elif name == "soulboard":
        # sitting at a big Senet board while a little soul hops square to square towards the sun
        p = _sit(lean=18, head=16)
        reach(p, 1, 130, -150 - 20 * abs(math.sin(t * 2)), lean=18)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="squint", mouth="o", brow=-6, gaze=(3, 3))
        bx, by = cx + sx * 330 * sc, gy - 120 * sc
        sq = min(29, int(t * 5))
        o.append(_senet(bx, by, sc * 1.6, seed + 3, piece=sq, glow=math.sin(t * 6)))
        # the sun the soul is travelling to
        sx_, sy_ = _onscreen(bx + sx * 220 * sc, gy - 420 * sc, 100 * sc, DW, DH)
        o.append(_glow(sx_, sy_, 90 * sc, 0.7, "#ffd76a") + _c(sx_, sy_, 46 * sc, "#f7c64a", 1.0, INK, 3 * sc))
        row, col = sq // 10, sq % 10
        if row == 1:
            col = 9 - col
        px = bx - 176 * sc + (col + 0.5) * 35.2 * sc
        o.append(_soul(px, by - 60 * sc, sc * 1.1, seed + 9, t))

    elif name == "readtablet":
        p = pose(ll=6, rl=-6, lean=6, head=14)
        reach(p, 1, 80, -240, lean=6)
        reach(p, -1, 70, -270, lean=6)
        A["pose"] = mix_pose(base, p, k)
        aha = t > 1.4
        A["face"] = dict(eyes="wide" if aha else "squint", mouth="o" if aha else "flat", brow=14 if aha else -6, gaze=(3, 1))
        tx, ty = W(84, -244)
        o.append(_tablet(tx, ty, sc * 1.2, seed + 3, rot=-sx * 8))
        mx, my = W(70, -282)
        o.append(_magnifier(mx + sx * 20 * math.sin(t * 2) * sc, my, sc * 0.8, seed + 4))
        if aha:
            hx, hy = W(0, -400)
            o.append(_spark(hx, hy, sc * 1.5, seed + 5, t, col=GOLD))
            o.append(blob(circle_pts(hx, hy, 22 * sc, 12), seed + 6, "#ffe27a", 0.3, outline=INK, w=2.5 * sc))
            o.append(rect(hx - 9 * sc, hy + 18 * sc, hx + 9 * sc, hy + 30 * sc, seed + 7, "#c9ccd2", INK, 2 * sc, 0.2))

    elif name == "lovetablet":
        p = pose(ll=6, rl=-6, lean=4, head=10)
        reach(p, 1, 80, -250, lean=4)
        reach(p, -1, 60, -260, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=10, blush=True, gaze=(3, 1))
        tx, ty = W(84, -254)
        o.append(_tablet(tx, ty, sc * 1.3, seed + 3, rot=-sx * 6, lines=3, heart=True))
        o.append(_hearts(tx, ty - 60 * sc, sc, seed + 4, t, 3))

    elif name == "walkdinner":
        A["walk"] = (t * 1.8) % 1.0
        p = pose(lean=-2, head=-6)
        reach(p, 1, 60, -230, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = sx * _clamp(DW * 0.06 * t, 0, DW * 0.2)
        A["dy"] = -6 * sc * abs(math.sin(t * 11))
        A["flip"] = sx < 0
        A["face"] = dict(eyes="closed", mouth="smile", brow=6)
        X = cx + A["dx"]
        bx, by = X + sx * 60 * sc, gy - 236 * sc + A["dy"]
        o.append(_bowl(bx, by, sc, seed + 3, fill="#b5563b"))
        o.append(_steam(bx, by - 10 * sc, sc * 0.6, seed + 4, t, n=3, w=60))
        o.append(_notes(X + sx * 40 * sc, gy - 300 * sc, sc * 0.8, seed + 5, t, n=2))

    elif name == "blankscroll":
        p = pose(ll=6, rl=-6, lean=-4, head=-2)
        reach(p, 1, 80, -250, lean=-4)
        reach(p, -1, -20, -250, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="frown", brow=16)
        hx, hy = W(30, -270)
        o.append(_scroll(hx, hy, sc * 1.1, seed + 3, unroll=ease(_clamp(t / 0.6, 0, 1)), blank=True))
        if t > 0.7:
            o.append(_speech(hx + sx * 120 * sc, hy - 80 * sc, sc * 1.1, seed + 4, "?"))

    elif name == "objtable":
        idx = min(3, int(t / 0.65))
        tx0 = cx + sx * 160 * sc
        items_x = [tx0 + sx * j * 110 * sc for j in range(4)]
        p = pose(ll=6, rl=-6, lean=4, head=10)
        tgt = items_x[idx]
        lx = (tgt - cx) / (sx * sc)
        reach(p, 1, min(140, lx * 0.6), -200, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 0.65) < 0.3 else "smile", brow=6, gaze=(3, 2))
        ty = gy - 120 * sc
        x0, x1 = min(items_x) - 70 * sc, max(items_x) + 70 * sc
        pre.append(_bench(x0, x1, ty, gy, sc, seed + 2, col="#c9a777"))
        for j in range(idx + 1):
            pop = ease(_clamp((t - j * 0.65) / 0.25, 0, 1))
            ix = items_x[j]
            if j == 0:
                o.append(_flute((ix - 44 * sc * pop, ty - 12 * sc), (ix + 44 * sc * pop, ty - 18 * sc), sc * pop, seed + 10))
            elif j == 1:
                for b in range(7):
                    a = b / 6 * math.pi
                    o.append(_c(ix + math.cos(a) * 38 * sc * pop, ty - 10 * sc - math.sin(a) * 26 * sc * pop, 7 * sc * pop, ("#e3667a", "#f0c14a", "#5b8fd1")[b % 3], 1.0, INK, 1.5 * sc))
            elif j == 2:
                o.append(_bone((ix - 40 * sc * pop, ty - 14 * sc), (ix + 40 * sc * pop, ty - 14 * sc), sc * pop, seed + 12))
            else:
                o.append(blob(circle_pts(ix, ty - 22 * sc, 30 * sc * pop, 12, ry=20 * sc * pop), seed + 13, STONE, 0.4, outline=INK, w=2.5 * sc))
                o.append(blob(circle_pts(ix, ty - 32 * sc, 24 * sc * pop, 12, ry=8 * sc * pop), seed + 14, OCHRE, 0.3))
            if j == idx:
                o.append(_spark(ix, ty - 30 * sc, sc * pop, seed + 20 + j, t))

    # ============================================================ jokes
    elif name == "lapseat":
        # the husband on a bench; then the puff, and he holds his nose
        smell = t > 1.0
        p = pose(ll=82, lk=-84, rl=78, rk=-80, lean=-4, head=-4 if not smell else -10)
        if smell:
            reach(p, 1, 40, -258, lean=-4)
            p["la"], p["le"] = 120 + 30 * math.sin(t * 12), 60
        else:
            reach(p, 1, 80, -170, lean=-4)
            reach(p, -1, 70, -175, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 50 * sc * k
        A["face"] = dict(eyes="squint" if smell else "open", mouth="wavy" if smell else "smile", brow=18 if smell else 6, blush=not smell)
        pre.append(_bench(cx - 120 * sc, cx + 120 * sc, gy - 80 * sc, gy, sc, seed + 2))
        if partner_x is not None:
            A["flip"] = partner_x < cx

    elif name == "lapsit":
        X = cx
        f = sx
        if partner_x is not None:
            f = 1 if partner_x > cx else -1          # we sit facing away from him, on his knee
            X = partner_x + f * 84 * sc
            u = ease(_clamp(t / 0.5, 0, 1))
            A["dx"] = (X - cx) * u
            A["flip"] = f < 0
        sit = ease(_clamp((t - 0.3) / 0.4, 0, 1))
        p = pose(ll=84 * sit, lk=-84 * sit, rl=78 * sit, rk=-80 * sit, lean=-8, head=-6)
        reach(p, 1, 40, -170, lean=-8)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = (34 * sit) * sc
        A["face"] = dict(eyes="closed" if t > 1.0 else "open", mouth="grin" if t > 1.0 else "smile", brow=8, blush=True)
        if t > 0.9:
            v = (t - 0.9)
            pf = ease(_clamp(v / 0.35, 0, 1))
            bx = cx + A["dx"] - f * 70 * sc
            by = gy - 70 * sc
            o.append(_cloud(bx, by, (0.5 + 0.7 * pf) * sc, seed + 5, col="#b7d77a", op=0.85 * (1 - _clamp((v - 3.0) / 1.0, 0, 1))))
            o.append(_stink(bx, by - 40 * sc, sc, seed + 6, t, n=3, col=GREEN_STINK))

    elif name == "brag":
        ph = math.sin(t * 3)
        p = pose(la=100, le=-110 - 10 * ph, ra=100, re=-110 - 10 * ph, ll=12, rl=-12, lean=-10, head=-16)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -6 * sc * abs(math.sin(t * 6))
        A["face"] = dict(eyes="closed", mouth="grin", brow=-10)
        A["breath"] = 2.2
        hx, hy = W(0, -282, A["dy"])
        o.append(_spark(hx + sx * 90 * sc, hy - 40 * sc, sc * 1.2, seed + 3, t, col=GOLD))

    elif name == "pointlaugh":
        sh = math.sin(t * 18)
        p = pose(ll=10, lk=-14, rl=-10, rk=-8, lean=22 + 4 * sh, head=4)
        reach(p, -1, 30, -140, lean=22)
        A["pose"] = mix_pose(base, p, k)
        if partner_x is not None:
            A["flip"] = partner_x < cx
        p2 = A["pose"]
        p2["ra"], p2["re"] = 80 + 6 * sh, 4
        A["dx"] = 2 * sh * sc
        A["face"] = dict(eyes="closed", mouth="grin", brow=12)
        f = -1 if A["flip"] else 1
        hx, hy = cx + f * 20 * sc, gy - 290 * sc
        o.append(_drops(hx, hy, sc, seed + 5, t * 1.4))
        for j in range(2):
            u = (t * 1.2 + j / 2) % 1.0
            o.append(ink([(hx + f * (40 + 30 * u) * sc, hy - 40 * sc - 60 * u * sc), (hx + f * (56 + 30 * u) * sc, hy - 56 * sc - 60 * u * sc)], 4 * sc, seed + 7 + j,
                         amp=0.2, color=INK, opacity=1 - u))

    # ============================================================ love / museum
    elif name == "showvenus":
        p = pose(ll=6, rl=-6, lean=-2, head=4)
        reach(p, 1, 120, -220 + 10 * math.sin(t * 2), lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 1.2) < 0.6 else "smile", brow=6, gaze=(3, 0), blush=True)
        vx = cx + sx * 260 * sc
        pre.append(_pedestal(vx, gy, sc, seed + 2))
        o.append(_venus(vx, gy - 172 * sc, sc * (0.95 + 0.04 * math.sin(t * 3)), seed + 3))
        o.append(_case(vx, gy, sc, seed + 4))
        o.append(_spark(vx + 50 * sc, gy - 300 * sc, sc * 0.9, seed + 5, t))

    elif name == "ivorycarve":
        p = pose(ll=6, rl=-6, lean=-4, head=-6)
        reach(p, 1, 128, -300, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 1.2) < 0.6 else "flat", brow=6)
        bx, by = _onscreen(cx + sx * 440 * sc, gy - 400 * sc, 200 * sc, DW, DH)
        u = ease(_clamp(t / 0.5, 0, 1))
        cont = []
        mx_, my_ = bx - 60 * sc, by + 40 * sc
        cont.append(blob(circle_pts(mx_, my_, 70 * sc, 16, ry=52 * sc), seed + 3, "#8a6a52", 0.6))
        cont.append(blob(circle_pts(mx_ + 60 * sc, my_ - 30 * sc, 36 * sc, 12, ry=34 * sc), seed + 4, "#8a6a52", 0.5))
        cont.append(ink([(mx_ + 80 * sc, my_ - 10 * sc), (mx_ + 90 * sc, my_ + 60 * sc), (mx_ + 84 * sc, my_ + 90 * sc)], 12 * sc, seed + 5, amp=0.4, color="#8a6a52"))
        for lx in (-40, -10, 20, 40):
            cont.append(ink([(mx_ + lx * sc, my_ + 40 * sc), (mx_ + lx * sc, my_ + 90 * sc)], 12 * sc, seed + 6 + lx, amp=0.3, color="#7a5a44"))
        tusk = [(mx_ + 74 * sc, my_ - 14 * sc), (mx_ + 110 * sc, my_ + 10 * sc), (mx_ + 130 * sc, my_ - 20 * sc)]
        cont.append(_glow(mx_ + 110 * sc, my_, 36 * sc, 0.6 + 0.3 * math.sin(t * 6)))
        cont.append(ink(tusk, 11 * sc, seed + 9, amp=0.3, color=INK) + ink(tusk, 7 * sc, seed + 10, amp=0.3, color=IVORY))
        if t > 0.8:
            v = ease(_clamp((t - 0.8) / 0.4, 0, 1))
            cont.append(_arrow((mx_ + 130 * sc, my_ - 30 * sc), (mx_ + (130 + 50 * v) * sc, my_ - (30 + 60 * v) * sc), 6 * sc, seed + 11))
            cont.append(_venus(bx + 120 * sc, by - 20 * sc, sc * 0.7 * v, seed + 12))
        o.append(_bubble(bx, by, 200 * sc * u, W(128, -300), seed + 13, "".join(cont)))

    elif name == "flintmarks":
        p = pose(ll=6, rl=-6, lean=24, head=26)
        reach(p, 1, 120, -200, lean=24)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="flat", brow=-8, gaze=(3, 3))
        sx0 = cx + sx * 200 * sc
        pre.append(_bench(sx0 - 90 * sc, sx0 + 90 * sc, gy - 130 * sc, gy, sc, seed + 2, col="#c9a777"))
        st = [(sx0 - 60 * sc, gy - 140 * sc), (sx0 - 30 * sc, gy - 160 * sc), (sx0 + 40 * sc, gy - 158 * sc), (sx0 + 64 * sc, gy - 140 * sc)]
        o.append(blob(st, seed + 3, "#7b7a80", 0.6, outline=INK, w=3 * sc))
        mx, my = W(120 + 10 * math.sin(t * 2), -210)
        o.append(_magnifier(mx, my, sc * 0.9, seed + 4))
        bx, by = _onscreen(sx0 + sx * 40 * sc, gy - 420 * sc, 130 * sc, DW, DH)
        u = ease(_clamp(t / 0.5, 0, 1))
        cont = [rect(bx - 200 * sc, by - 200 * sc, bx + 200 * sc, by + 200 * sc, seed + 5, "#8a898f", None, 0, 0.4)]
        for j in range(7):
            yy = by - 80 * sc + j * 24 * sc
            cont.append(ink([(bx - 100 * sc, yy), (bx + 90 * sc, yy - 18 * sc)], 4 * sc, seed + 6 + j, amp=0.6, color="#4b4a50"))
        for j in range(3):
            v = (t * 1.2 + j / 3) % 1.0
            cont.append(blob([(bx + 60 * sc + 40 * v * sc, by + 60 * sc - 60 * v * sc), (bx + 76 * sc + 40 * v * sc, by + 54 * sc - 60 * v * sc),
                              (bx + 70 * sc + 40 * v * sc, by + 74 * sc - 60 * v * sc)], seed + 20 + j, "#cfd2d8", 0.2, outline=INK, w=1.5 * sc))
        o.append(_bubble(bx, by, 130 * sc * u, (mx, my), seed + 30, "".join(cont)))

    elif name == "politeargue":
        turn = int(t / 0.8) % 2 == (seed % 2)
        p = pose(ll=6, rl=-6, lean=-4, head=-6)
        reach(p, 1, 70, -330 if turn else -230, lean=-4)
        reach(p, -1, 40, -130, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        if partner_x is not None:
            A["flip"] = partner_x < cx
        A["face"] = dict(eyes="squint" if turn else "open", mouth="o" if turn else "flat", brow=-12 if turn else 8)
        f = -1 if A["flip"] else 1
        if turn:
            o.append(_speech(cx + f * 120 * sc, gy - 420 * sc, sc * 1.2, seed + 3, "!" if seed % 2 else "?"))

    elif name == "brushskel":
        # kneeling at the pit, brushing the dust off two skeletons that hold each other
        brush = math.sin(t * 12)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=32, head=26)
        reach(p, 1, 120 + 16 * brush, -100, lean=32)
        reach(p, -1, 80, -120, lean=32)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="open", mouth="o", brow=10, gaze=(3, 3))
        gx = cx + sx * 330 * sc
        pit_y = gy + 10 * sc
        pre.append(blob(circle_pts(gx, pit_y, 230 * sc, 18, ry=46 * sc), seed + 2, "#9a7150", 0.6, outline=INK, w=3 * sc))
        hug = ease(_clamp(t / 1.0, 0, 1))
        pre.append(_skeleton(gx - 26 * sc, pit_y - 14 * sc, sc * 1.05, seed + 3, f=1, hug=hug))
        pre.append(_skeleton(gx + 26 * sc, pit_y - 14 * sc, sc * 1.05, seed + 20, f=-1, hug=hug))
        o.append(_dirt(cx + sx * 160 * sc, gy - 6 * sc, sc, seed + 30, t))
        if t > 0.8:
            o.append(_hearts(gx, gy - 90 * sc, sc * 1.2, seed + 40, t, 2))

    elif name == "papyrus":
        p = pose(ll=6, rl=-6, lean=4, head=12)
        reach(p, 1, 70, -280, lean=4)
        reach(p, -1, 20, -258, lean=4)        # hand to the chin
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="flat", brow=-6, gaze=(3, 2))
        hx, hy = W(90, -300)
        o.append(_scroll(hx, hy, sc * 1.05, seed + 3, unroll=ease(_clamp(t / 0.8, 0, 1))))

    # ============================================================ baths
    elif name == "poolsoak":
        bob = math.sin(t * 1.6 + (seed % 5))
        p = pose(la=120, le=60, ra=120, re=60, ll=60, lk=-40, rl=50, rk=-30, lean=-6, head=-6)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = (150 + 5 * bob) * sc * k
        A["shadow"] = False
        A["face"] = dict(eyes="closed", mouth="smile", brow=6)
        wy = gy - 70 * sc
        o.append(_water_band(DW, wy, gy, sc, 4242, t))
        o.append(_steam(cx, wy, sc, seed + 6, t))
        A["focus"] = (cx, wy - 80 * sc)

    elif name == "snackbench":
        ph = (t * 1.2) % 1.0
        up = math.sin(ph * math.pi)
        p = pose(ll=82, lk=-84, rl=78, rk=-80, lean=-10, head=-14)
        reach(p, 1, 40, -200 - 70 * up, lean=-10)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 50 * sc * k
        A["face"] = dict(eyes="closed", mouth="o" if up > 0.7 else "smile", brow=6)
        pre.append(_bench(cx - 130 * sc, cx + 130 * sc, gy - 80 * sc, gy, sc, seed + 2, col=MARBLE))
        hx, hy = W(40, -200 - 70 * up, A["dy"])
        for j in range(5):
            o.append(_c(hx + (j % 3 - 1) * 9 * sc, hy + 6 * sc + (j // 3) * 9 * sc, 6 * sc, GRAPE, 1.0, INK, 1.2 * sc))
        if partner_x is not None:
            A["flip"] = partner_x > cx       # back to the masseuse

    elif name == "massage":
        X = cx
        if partner_x is not None:
            side = 1 if cx >= partner_x else -1
            X = partner_x + side * 130 * sc
            A["dx"] = X - cx
            A["flip"] = partner_x < X
        kn = math.sin(t * 9)
        p = pose(ll=8, rl=-8, lean=16, head=18)
        reach(p, 1, 118, -176 + 10 * kn, lean=16)
        reach(p, -1, 100, -170 - 10 * kn, lean=16)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="smile", brow=4)

    elif name == "liftstone":
        ph = (t * 0.9) % 1.0
        up = math.sin(ph * math.pi)
        p = pose(ll=30, lk=-30 + 20 * up, rl=-30, rk=-30 + 20 * up, lean=-4, head=-10)
        reach(p, 1, 30, -260 - 90 * up, lean=-4)
        reach(p, -1, -10, -260 - 90 * up, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = (16 - 16 * up) * sc
        A["face"] = dict(eyes="squint", mouth="wavy" if up < 0.8 else "grin", brow=-16)
        hx, hy = W(10, -260 - 90 * up, A["dy"])
        o.append(blob(circle_pts(hx, hy - 30 * sc, 42 * sc, 14, ry=36 * sc), seed + 3, STONE, 0.6, outline=INK, w=3 * sc))
        o.append(_drops(cx, gy - 300 * sc, sc, seed + 4, t * 1.4))

    elif name == "newsscroll":
        p = pose(ll=6, rl=-6, lean=-4, head=-4)
        reach(p, 1, 70, -280, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t * 3) % 1 < 0.5 else "grin", brow=12)
        hx, hy = W(90, -300)
        o.append(_scroll(hx, hy, sc * 0.9, seed + 3, unroll=ease(_clamp(t / 0.5, 0, 1))))
        o.append(_speech(hx - (-1 if sx < 0 else 1) * 30 * sc, hy - 90 * sc, sc * 0.9, seed + 4, "!"))

    elif name == "handshake":
        X = cx
        f = sx
        if partner_x is not None:
            f = 1 if partner_x > cx else -1
            mid = (cx + partner_x) / 2
            X = mid - f * 110 * sc
            A["dx"] = (X - cx) * ease(_clamp(t / 0.5, 0, 1))
            A["flip"] = f < 0
        sh = math.sin(t * 10)
        p = pose(ll=6, rl=-6, lean=4, head=-4)
        reach(p, 1, 108, -200 + 14 * sh, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="grin", brow=6)
        if f > 0 and t > 0.5 and partner_x is not None:
            mx = (cx + partner_x) / 2
            o.append(_spark(mx, gy - 240 * sc, sc * 1.3, seed + 3, t))
            o.append(_hearts(mx, gy - 330 * sc, sc, seed + 4, t, 2))
            o.append(_coins(mx - 20 * sc, gy - 380 * sc, sc * 1.1, seed + 5))

    # ============================================================ the end
    elif name == "toil":
        ph = t % 1.1
        up = _clamp(ph / 0.6, 0, 1)
        down = _clamp((ph - 0.6) / 0.15, 0, 1)
        arm = 60 + 120 * ease(up) - 150 * ease(down)
        p = pose(ll=24, lk=-20, rl=-20, rk=-8, lean=10 + 26 * down, head=8 + 16 * down)
        p["ra"], p["re"] = arm, 20
        p["la"], p["le"] = arm - 10, 30
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="wavy", brow=-16)
        a = math.radians(arm)
        hx = cx + sx * (30 + math.sin(a) * 116) * sc
        hy = gy + (-222 + math.cos(a) * 116) * sc
        tip = (hx + sx * math.sin(a) * 40 * sc, hy + math.cos(a) * 40 * sc)
        o.append(blob(circle_pts(tip[0], tip[1], 22 * sc, 12, ry=18 * sc), seed + 3, STONE_D, 0.5, outline=INK, w=2.5 * sc))
        rx = cx + sx * 170 * sc
        pre.append(blob([(rx - 70 * sc, gy), (rx - 50 * sc, gy - 70 * sc), (rx + 30 * sc, gy - 80 * sc), (rx + 70 * sc, gy)], seed + 4, STONE, 0.7, outline=INK, w=3 * sc))
        if 0.72 < ph < 0.95:
            o.append(_spark(rx, gy - 80 * sc, sc * 1.2, seed + 5, t))
        o.append(_drops(cx, gy - 300 * sc, sc, seed + 6, t * 1.5))
        # the sun racing across the sky: all day long
        sa = (t * 0.5) % 1.0
        sxp = DW * (0.1 + 0.8 * sa)
        syp = DH * (0.45 - 0.35 * math.sin(sa * math.pi))
        o.append(_glow(sxp, syp, 60 * sc, 0.6, "#ffd76a") + _c(sxp, syp, 30 * sc, "#f7c64a", 1.0, INK, 2.5 * sc))

    elif name == "typework":
        p = pose(ll=82, lk=-84, rl=78, rk=-80, lean=18, head=16)
        tp = math.sin(t * 24)
        reach(p, 1, 110, -150 + 6 * tp, lean=18)
        reach(p, -1, 96, -150 - 6 * tp, lean=18)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 50 * sc * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-12, gaze=(3, 3))
        pre.append(blob([(cx - 70 * sc, gy), (cx - 60 * sc, gy - 76 * sc), (cx + 50 * sc, gy - 80 * sc), (cx + 70 * sc, gy)], seed + 2, STONE, 0.7, outline=INK, w=3 * sc))
        lx = cx + sx * 170 * sc
        pre.append(_bench(lx - 80 * sc, lx + 80 * sc, gy - 110 * sc, gy, sc, seed + 3))
        o.append(_laptop(lx, gy - 110 * sc, sc, seed + 4, t))
        o.append(_drops(cx, gy - 260 * sc, sc, seed + 5, t))

    elif name == "paycoins":
        p = pose(ll=6, rl=-6, lean=8, head=6)
        reach(p, 1, 110, -220, lean=8)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=10)
        hx, hy = W(110, -220)
        o.append(_coins(hx, hy - 6 * sc, sc * 1.2, seed + 3, n=3))
        if t > 0.5:
            v = ease(_clamp((t - 0.5) / 0.3, 0, 1))
            px, py = W(0, -350)
            hat = [(px - 26 * sc * v, py + 10 * sc), (px, py - 56 * sc * v), (px + 26 * sc * v, py + 10 * sc)]
            o.append(blob(hat, seed + 4, "#e3667a", 0.3, outline=INK, w=2.5 * sc))
            o.append(_c(px, py - 58 * sc * v, 7 * sc * v, GOLD, 1.0, INK, 1.5 * sc))
            o.append(_spark(px, py - 30 * sc, sc * v, seed + 5, t))

    elif name == "readcomments":
        p = pose(ll=6, rl=-6, lean=6, head=16)
        reach(p, 1, 70, -220 + 4 * math.sin(t * 6), lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=8, gaze=(3, 3))
        hx, hy = W(76, -230)
        o.append(_phone(hx, hy, sc * 1.1, seed + 3))
        for j in range(4):
            v = (t * 0.55 + j / 4) % 1.0
            bx = hx + (-1 if sx < 0 else 1) * (60 + 40 * math.sin(j * 2.1)) * sc
            o.append('<g opacity="%.2f">%s</g>' % (min(1.0, (1 - v) * 3) * min(1.0, v * 5), _speech(bx, hy - 80 * sc - 260 * v * sc, sc * 0.8, seed + 10 + j,
                                                                                                     ("...", "!", "...", "?")[j], col=("#fffdf6", "#e8f5e0", "#fdeef0", "#eaf2fd")[j])))

    return _finish(A, pre, o)


def _finish(A, pre, o):
    if pre:
        A["pre"] = "".join(pre) + A["pre"]
    if o:
        A["post"] = A["post"] + "".join(o)
    return A
