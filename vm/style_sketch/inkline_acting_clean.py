# -*- coding: utf-8 -*-
"""Acting for "How Did Cavemen Stay Clean Without Soap?" (the storyteller cut, the
funny one): the muddy hunter and his flies, animals cleaning themselves (cat, dust
bath, elephant, pig, snow monkeys, grooming chimps), lice (gorillas, clothing lice,
the Lachish comb), the caveman kit (water, sand, ash and lye, soapwort foam, scraping,
mud, fat, smoke, the Himba otjize, hot springs), nose blindness and sweat bacteria,
the first soap in Babylon (for wool), Egyptian natron, perfume, shaved priests and
cold baths, the Great Bath, Greek oil and the strigil, Roman baths, urine laundries,
Vespasian's coin, the Gauls' red-hair soap, and the modern shower.

Same contract as inkline_acting.action(). Pure functions of time and seed.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, RED, pose, mix_pose, ease, text
from inkline_acting import _base, _ramp, _clamp, reach
from inkline_acting_pleasure import (_W, _hearts, _heart, _bone, _stars, _drops, _sit, _bowl, BONE, BONE_D, WOOD, WOOD_D, WATER, GOLD)
from inkline_acting_afterdeath import _c, _e, _bubble, _arrow, _glow, _bacterium, _flies, _fly
from inkline_acting_pleasure2 import (_X, _spark, _puffs, _dirt, _magnifier, _scroll, _speech, _finish, _jar, _bubbles, STONE, STONE_D)
from inkline_acting_sleep import (_campfire, _tick, _snap, _moon)
from inkline_acting_injury import _icon_card, _onscreen_xy, _kneel
from inkline_acting_toilet import _pig, _pot, _tub, PEE
from inkline_acting_jealous import (_water, _splash, _man_icon, _woman_icon, _cloud, _steam, _helix, _bigheart)
from inkline_acting_pets import (_kitty, _canid, _tag, _card, _sign, _razor, _zzz, _snowfall, _sprout, _shoe)
from inkline_acting_injury import _chimp

MUD, MUD_D = "#7a5a3a", "#4e3a24"
BLOOD = "#b8322c"
SMOKE = "#9a9aa2"
STINK = "#9fbf4a"
ASH = "#b9b4ac"
SOAP, SOAP_D = "#f4c6d8", "#c98aa4"
FOAM = "#ffffff"
LOUSE = "#7a5a46"
IVORY, IVORY_D = "#efe4cc", "#b8a888"
OIL = "#e9c95a"
OCHRE = "#c4552e"
NATRON = "#f2efe6"
SEA, SEA_D = "#6fb3d6", "#3f86b0"
HOTW = "#7fc6d9"
BRICK, BRICK_D = "#c97a52", "#8a4a2e"
SNOW = "#f4f7fb"
MONK, MONK_D, MONK_F = "#b7aa96", "#7a6e5e", "#e88a8a"
GORI, GORI_D, GORI_F = "#3a3540", "#24202a", "#6a6070"
ELE, ELE_D = "#9a95a0", "#6f6a76"


# ------------------------------------------------------------------ small things
def _stinklines(x, y, s, seed, t, n=3, col=STINK, h=90):
    o = []
    for j in range(n):
        v = (t * 0.9 + j / n) % 1.0
        xx = x + (j - (n - 1) / 2) * 34 * s
        pts = [(xx + 10 * math.sin(v * 6 + k) * s, y - k * h / 4 * s - 30 * v * s) for k in range(5)]
        o.append(ink(pts, 4 * s, seed + j, amp=0.3, color=col, opacity=0.9 * (1 - 0.6 * v)))
    return "".join(o)


def _splotch(x, y, r, s, seed, col):
    return blob(circle_pts(x, y, r * s, 10, ry=r * 0.8 * s), seed, col, 1.2, opacity=0.95)


def _louse(x, y, s, seed, t=0.0, rot=0.0, dead=False):
    w = 0 if dead else 4 * math.sin(t * 20 + seed)
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)]
    for j in range(3):
        for d in (-1, 1):
            yy = y - 8 * s + j * 8 * s
            o.append(ink([(x + d * 8 * s, yy), (x + d * (20 + w * d * 0.2) * s, yy - 6 * s + w * s)], 2.2 * s, seed + j * 2 + d, amp=0.1))
    o.append(blob(circle_pts(x, y + 4 * s, 11 * s, 10, ry=15 * s), seed + 10, LOUSE, 0.3, outline=INK, w=2 * s))
    o.append(blob(circle_pts(x, y - 14 * s, 7 * s, 8, ry=6 * s), seed + 11, LOUSE, 0.3, outline=INK, w=1.8 * s))
    if dead:
        for d in (-1, 1):
            o.append(ink([(x + d * 4 * s - 2 * s, y - 17 * s), (x + d * 4 * s + 2 * s, y - 13 * s)], 1.4 * s, seed + 12 + d, amp=0.05))
    else:
        o.append(_c(x - 3 * s, y - 15 * s, 1.6 * s, "#ffffff"))
        o.append(_c(x + 3 * s, y - 15 * s, 1.6 * s, "#ffffff"))
    o.append('</g>')
    return "".join(o)


def _lice_jump(x, y, s, seed, t, n=4, R=60):
    o = []
    for j in range(n):
        r = random.Random(seed + j)
        v = (t * r.uniform(0.9, 1.4) + j / n) % 1.0
        a = r.uniform(0, 6.28)
        o.append(_louse(x + math.cos(a) * R * s * (0.5 + v), y - 60 * math.sin(v * math.pi) * s + math.sin(a) * 20 * s, s * 0.6, seed + 20 + j, t))
    return "".join(o)


def _soapbar(x, y, s, seed, rot=-8):
    return ('<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)
            + rect(x - 40 * s, y - 22 * s, x + 40 * s, y + 22 * s, seed, SOAP, INK, 3 * s, 0.4)
            + rect(x - 28 * s, y - 12 * s, x + 28 * s, y + 12 * s, seed + 1, "#f8d8e4", None, 0, 0.3)
            + _c(x - 16 * s, y - 6 * s, 5 * s, "#ffffff", 0.9) + '</g>')


def _foam(x, y, s, seed, w=60, n=9):
    r = random.Random(seed)
    o = []
    for j in range(n):
        o.append(_c(x + r.uniform(-w, w) * s, y + r.uniform(-w * 0.4, w * 0.4) * s, r.uniform(9, 20) * s, FOAM, 1.0, INK, 1.8 * s))
    for j in range(4):
        o.append(_c(x + r.uniform(-w, w) * s, y + r.uniform(-w * 0.4, w * 0.4) * s, r.uniform(3, 6) * s, "#dfeefa", 1.0))
    return "".join(o)


def _ic_soap(x, y, s):
    return _soapbar(x, y + 6 * s, s * 0.9, 3) + _c(x + 26 * s, y - 26 * s, 8 * s, FOAM, 1.0, INK, 1.6 * s) + _c(x + 10 * s, y - 36 * s, 5 * s, FOAM, 1.0, INK, 1.4 * s)


def _ic_shower(x, y, s):
    o = [ink([(x - 30 * s, y + 40 * s), (x - 30 * s, y - 30 * s), (x + 4 * s, y - 34 * s)], 6 * s, 4, amp=0.1, color="#8a8f9a"),
         blob([(x - 6 * s, y - 40 * s), (x + 30 * s, y - 34 * s), (x + 24 * s, y - 22 * s), (x - 2 * s, y - 26 * s)], 5, "#c9ccd2", 0.2, outline=INK, w=2.5 * s)]
    for j in range(4):
        xx = x + (0 + 8 * j) * s
        o.append(ink([(xx, y - 18 * s), (xx + 4 * s, y + 30 * s)], 2.5 * s, 6 + j, amp=0.1, color=SEA_D))
    return "".join(o)


def _ic_bottle(x, y, s):
    return (blob([(x - 22 * s, y + 40 * s), (x - 24 * s, y - 14 * s), (x - 10 * s, y - 26 * s), (x + 10 * s, y - 26 * s), (x + 24 * s, y - 14 * s),
                  (x + 22 * s, y + 40 * s)], 7, "#7ec4a8", 0.3, outline=INK, w=2.5 * s)
            + rect(x - 10 * s, y - 42 * s, x + 10 * s, y - 26 * s, 8, "#3d6bb0", INK, 2 * s, 0.2)
            + _c(x, y + 10 * s, 9 * s, "#ffffff", 0.9))


def _ic_spray(x, y, s):
    return (rect(x - 18 * s, y - 26 * s, x + 18 * s, y + 42 * s, 9, "#c9ccd2", INK, 2.5 * s, 0.3)
            + rect(x - 8 * s, y - 40 * s, x + 8 * s, y - 26 * s, 10, "#3a3a44", INK, 2 * s, 0.2)
            + _c(x + 22 * s, y - 36 * s, 4 * s, "#dfeefa", 1.0) + _c(x + 32 * s, y - 40 * s, 5 * s, "#dfeefa", 1.0))


def _ic_water(x, y, s):
    return blob([(x, y - 40 * s), (x + 24 * s, y), (x + 20 * s, y + 24 * s), (x, y + 34 * s), (x - 20 * s, y + 24 * s), (x - 24 * s, y)], 11, SEA, 0.3,
                outline=INK, w=2.5 * s) + _c(x - 8 * s, y + 4 * s, 6 * s, "#ffffff", 0.8)


def _ic_sand(x, y, s):
    r = random.Random(12)
    o = [blob([(x - 40 * s, y + 30 * s), (x - 10 * s, y - 20 * s), (x + 12 * s, y - 24 * s), (x + 40 * s, y + 30 * s)], 12, "#e9cf8a", 0.4, outline=INK, w=2.5 * s)]
    for j in range(10):
        o.append(_c(x + r.uniform(-24, 24) * s, y + r.uniform(-6, 24) * s, 2 * s, "#a8874a"))
    return "".join(o)


def _ic_ash(x, y, s):
    return (blob([(x - 40 * s, y + 30 * s), (x - 14 * s, y - 14 * s), (x + 10 * s, y - 18 * s), (x + 40 * s, y + 30 * s)], 13, ASH, 0.4, outline=INK, w=2.5 * s)
            + _c(x - 6 * s, y + 6 * s, 6 * s, "#e0573f", 0.8) + _c(x + 12 * s, y + 14 * s, 4 * s, "#f0a040", 0.8))


def _soapwort(x, gy, s, seed, n=3):
    o = []
    for j in range(n):
        xx = x + (j - (n - 1) / 2) * 22 * s
        top = gy - (110 + 20 * (j % 2)) * s
        o.append(ink([(xx, gy), (xx + 4 * s, top)], 4 * s, seed + j, amp=0.3, color="#4a8a3a"))
        for d in (-1, 1):
            o.append(blob([(xx, top + 50 * s), (xx + d * 22 * s, top + 36 * s), (xx + d * 4 * s, top + 64 * s)], seed + 10 + j + d, "#6fae4a", 0.2,
                          outline=INK, w=1.5 * s))
        for k in range(3):
            a = k * 2.1 + j
            o.append(_c(xx + 4 * s + math.cos(a) * 10 * s, top + math.sin(a) * 8 * s, 7 * s, "#f2a7c8", 1.0, INK, 1.2 * s))
        o.append(_c(xx + 4 * s, top, 4 * s, "#f6e06a"))
    return "".join(o)


def _ic_plant(x, y, s):
    return _soapwort(x, y + 50 * s, s * 0.6, 14, n=2)


def _ic_smoke(x, y, s):
    o = []
    for j, (dx, dy, r) in enumerate(((-14, 20, 16), (8, 0, 20), (-6, -24, 16), (12, -40, 12))):
        o.append(_c(x + dx * s, y + dy * s, r * s, SMOKE, 0.9, INK, 1.6 * s))
    return "".join(o)


def _ic_hand(x, y, s):
    o = [blob(circle_pts(x, y + 10 * s, 22 * s, 12, ry=26 * s), 15, "#f3d9bf", 0.3, outline=INK, w=2.5 * s)]
    for j in range(4):
        xx = x - 15 * s + j * 10 * s
        o.append(ink([(xx, y - 6 * s), (xx, y - 34 * s + (j == 0) * 8 * s)], 8 * s, 16 + j, amp=0.1, color=INK))
        o.append(ink([(xx, y - 6 * s), (xx, y - 34 * s + (j == 0) * 8 * s)], 5 * s, 20 + j, amp=0.1, color="#f3d9bf"))
    return "".join(o) + _louse(x + 26 * s, y - 34 * s, s * 0.6, 24)


def _ic_mammoth(x, y, s):
    o = [blob(circle_pts(x, y + 4 * s, 40 * s, 14, ry=30 * s), 30, "#7a5a3e", 0.8, outline=INK, w=2.5 * s),
         blob(circle_pts(x + 30 * s, y - 14 * s, 20 * s, 12), 31, "#7a5a3e", 0.6, outline=INK, w=2.5 * s),
         ink([(x + 44 * s, y - 6 * s), (x + 50 * s, y + 24 * s), (x + 42 * s, y + 40 * s)], 7 * s, 32, amp=0.2, color="#5a3e28"),
         ink([(x + 40 * s, y + 2 * s), (x + 62 * s, y + 10 * s), (x + 66 * s, y - 6 * s)], 4 * s, 33, amp=0.2, color=IVORY)]
    for lx in (-26, -8, 14, 28):
        o.append(ink([(x + lx * s, y + 26 * s), (x + lx * s, y + 46 * s)], 7 * s, 34 + lx, amp=0.1, color="#5a3e28"))
    o.append(_c(x + 32 * s, y - 18 * s, 2.5 * s, INK))
    return "".join(o)


def _comb(x, y, s, seed, rot=0.0, glint=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y), rect(x - 60 * s, y - 12 * s, x + 60 * s, y + 12 * s, seed, IVORY, INK, 2.5 * s, 0.3)]
    for j in range(12):
        xx = x - 55 * s + j * 10 * s
        o.append(ink([(xx, y - 12 * s), (xx, y - 40 * s)], 3 * s, seed + 1 + j, amp=0.05, color=IVORY_D))
        o.append(ink([(xx, y + 12 * s), (xx, y + 32 * s)], 2 * s, seed + 20 + j, amp=0.05, color=IVORY_D))
    for j in range(5):
        o.append(_c(x - 40 * s + j * 20 * s, y, 3 * s, "#6a5a40"))
    o.append('</g>')
    if glint > 0:
        o.append(_spark(x + 40 * s, y - 40 * s, s * glint, seed + 40, 0.0))
    return "".join(o)


def _strigil(x, y, s, seed, rot=0.0, goo=False):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         rect(x - 6 * s, y, x + 6 * s, y + 46 * s, seed, "#8a5a32", INK, 2 * s, 0.2),
         ink([(x, y), (x + 6 * s, y - 40 * s), (x + 30 * s, y - 70 * s), (x + 60 * s, y - 78 * s)], 9 * s, seed + 1, amp=0.1, color=INK),
         ink([(x, y), (x + 6 * s, y - 40 * s), (x + 30 * s, y - 70 * s), (x + 60 * s, y - 78 * s)], 6 * s, seed + 2, amp=0.1, color="#c9a24a")]
    if goo:
        for j in range(3):
            gx = x + (10 + 16 * j) * s
            gy_ = y - (48 + 10 * j) * s
            o.append(blob(circle_pts(gx, gy_, 9 * s, 8, ry=6 * s), seed + 3 + j, "#8f8a7a", 0.3, outline=INK, w=1.2 * s))
            o.append(ink([(gx, gy_ + 4 * s), (gx + 1 * s, gy_ + 22 * s)], 4 * s, seed + 8 + j, amp=0.2, color="#8f8a7a"))
    o.append('</g>')
    return "".join(o)


def _flask(x, y, s, seed, col=OIL, tilt=0.0):
    return ('<g transform="rotate(%.1f %.1f %.1f)">' % (tilt, x, y)
            + blob(circle_pts(x, y, 22 * s, 12, ry=24 * s), seed, "#c9783e", 0.3, outline=INK, w=2.5 * s)
            + rect(x - 7 * s, y - 44 * s, x + 7 * s, y - 20 * s, seed + 1, "#c9783e", INK, 2 * s, 0.2)
            + _e(x, y - 44 * s, 9 * s, 3 * s, col, 1.0, INK, 1.4 * s) + '</g>')


def _elephant(x, gy, s, seed, t, f=1, spray=0.0):
    o = []
    by = gy - 110 * s
    for j, lx in enumerate((-70, -40, 40, 70)):
        o.append(rect(x + f * lx * s - 16 * s, by + 30 * s, x + f * lx * s + 16 * s, gy, seed + j, ELE, INK, 3 * s, 0.3))
    o.append(blob(circle_pts(x, by, 120 * s, 18, ry=74 * s), seed + 5, ELE, 0.6, outline=INK, w=3 * s))
    hx, hy = x + f * 110 * s, by - 40 * s
    o.append(blob([(hx - f * 10 * s, hy - 50 * s), (hx - f * 70 * s, hy - 10 * s), (hx - f * 50 * s, hy + 60 * s), (hx - f * 6 * s, hy + 30 * s)], seed + 6, ELE_D, 0.4,
                  outline=INK, w=3 * s))
    o.append(blob(circle_pts(hx, hy, 50 * s, 14, ry=46 * s), seed + 7, ELE, 0.4, outline=INK, w=3 * s))
    up = spray
    tr = [(hx + f * 30 * s, hy + 10 * s), (hx + f * 50 * s, hy + 50 * s - 90 * up * s), (hx + f * (40 - 40 * up) * s, hy + 100 * s - 200 * up * s),
          (hx + f * (20 - 90 * up) * s, hy + 130 * s - 250 * up * s)]
    o.append(ink(tr, 22 * s, seed + 8, amp=0.2, color=INK))
    o.append(ink(tr, 16 * s, seed + 9, amp=0.2, color=ELE))
    o.append(_c(hx + f * 14 * s, hy - 10 * s, 5 * s, INK))
    o.append(ink([(x - f * 116 * s, by - 10 * s), (x - f * 140 * s, by + 30 * s)], 4 * s, seed + 10, amp=0.2))
    return "".join(o), tr[-1]


def _bird(x, gy, s, seed, t, f=1, flap=True):
    w = math.sin(t * 22) if flap else 0.0
    by = gy - 30 * s - 6 * abs(math.sin(t * 11)) * s
    o = [blob(circle_pts(x, by, 30 * s, 12, ry=20 * s), seed, "#a8845a", 0.4, outline=INK, w=2.5 * s),
         _c(x + f * 24 * s, by - 18 * s, 14 * s, "#a8845a", 1.0, INK, 2.5 * s),
         blob([(x + f * 36 * s, by - 20 * s), (x + f * 52 * s, by - 16 * s), (x + f * 36 * s, by - 12 * s)], seed + 1, "#e0a83a", 0.1, outline=INK, w=1.5 * s),
         _c(x + f * 28 * s, by - 21 * s, 2.5 * s, INK),
         blob([(x - f * 4 * s, by - 6 * s), (x - f * 40 * s, by - 30 * s - 30 * w * s), (x - f * 20 * s, by + 6 * s)], seed + 2, "#8a6a42", 0.2, outline=INK,
              w=1.8 * s),
         ink([(x - f * 26 * s, by + 4 * s), (x - f * 46 * s, by - 4 * s)], 5 * s, seed + 3, amp=0.1, color="#8a6a42")]
    return "".join(o)


def _dustcloud(x, gy, s, seed, t, n=8, col="#d9c08a"):
    r = random.Random(seed)
    o = []
    for j in range(n):
        v = (t * r.uniform(0.9, 1.4) + j / n) % 1.0
        a = r.uniform(3.4, 6.0)
        o.append(_c(x + math.cos(a) * (40 + 80 * v) * s, gy - 10 * s + math.sin(a) * (20 + 60 * v) * s, (8 + 16 * v) * s, col, 0.8 * (1 - v)))
    return "".join(o)


def _gorilla(x, y, s, seed):
    o = [blob(circle_pts(x, y, 60 * s, 16, ry=54 * s), seed, GORI, 0.5, outline=INK, w=3 * s),
         blob(circle_pts(x, y + 14 * s, 36 * s, 14, ry=28 * s), seed + 1, GORI_F, 0.4, outline=INK, w=2.5 * s),
         _c(x - 18 * s, y - 12 * s, 6 * s, "#ffffff", 1.0, INK, 1.5 * s), _c(x + 18 * s, y - 12 * s, 6 * s, "#ffffff", 1.0, INK, 1.5 * s),
         _c(x - 17 * s, y - 11 * s, 3 * s, INK), _c(x + 19 * s, y - 11 * s, 3 * s, INK),
         ink([(x - 30 * s, y - 26 * s), (x + 30 * s, y - 26 * s)], 6 * s, seed + 2, amp=0.2, color=GORI_D),
         _c(x - 8 * s, y + 12 * s, 3 * s, INK), _c(x + 8 * s, y + 12 * s, 3 * s, INK)]
    return "".join(o)


def _bigsmoke(x, y, s, seed, t, dirn=1, n=4, rate=0.5, op=0.75):
    o = []
    for j in range(n):
        u = (t * rate + j / n) % 1.0
        o.append(_c(x + dirn * 40 * u * s + 14 * math.sin(u * 7 + j) * s, y - 160 * u * s, (16 + 34 * u) * s, SMOKE, op * (1 - u), INK, 1.4 * s))
    return "".join(o)


def _head_xy(W, A_dy=0.0):
    return W(0, -300, A_dy)


def _icon_row(o, F, gy, sc, DW, seed, fns, t, t0=0.2, dt=0.5, crossed=None, x0=150, step=160, y=None):
    n = len(fns)
    for j, fn in enumerate(fns):
        if t > t0 + dt * j:
            xx = F(x0 + step * j)
            xx = min(max(xx, 80 * sc), DW - 80 * sc)
            yy = y if y is not None else max(gy - 470 * sc, 100 * sc + 20)
            o.append(_icon_card(xx, yy, sc, seed + 10 * j, fn, crossed=bool(crossed and t > t0 + dt * j + 0.35 and crossed[j])))


def _shower_head(x, y, s, seed, t, on=True):
    o = [ink([(x - 80 * s, y - 200 * s), (x - 80 * s, y - 60 * s), (x - 20 * s, y - 50 * s)], 9 * s, seed, amp=0.1, color="#9aa0a8"),
         blob([(x - 30 * s, y - 64 * s), (x + 40 * s, y - 50 * s), (x + 30 * s, y - 30 * s), (x - 24 * s, y - 40 * s)], seed + 1, "#c9ccd2", 0.2, outline=INK,
              w=3 * s)]
    if on:
        for j in range(7):
            v = (t * 3 + j / 7) % 1.0
            xx = x - 16 * s + j * 8 * s
            o.append(ink([(xx + 6 * v * s, y - 28 * s + 220 * v * s), (xx + 8 * v * s, y - 6 * s + 220 * v * s)], 3 * s, seed + 2 + j, amp=0.05, color=SEA_D,
                         opacity=0.9))
    return "".join(o)


def _notes(x, y, s, seed, t):
    o = []
    for j in range(3):
        v = (t * 0.8 + j / 3) % 1.0
        xx, yy = x + 30 * v * s + j * 14 * s, y - 70 * v * s
        o.append(_c(xx, yy, 7 * s, INK, 1 - v))
        o.append(ink([(xx + 6 * s, yy), (xx + 6 * s, yy - 26 * s)], 2.5 * s, seed + j, amp=0.05, opacity=1 - v))
    return "".join(o)


def _coin(x, y, s, seed):
    return _c(x, y, 22 * s, GOLD, 1.0, INK, 2.5 * s) + _c(x, y, 14 * s, "#f0c94a", 1.0, "#b8902a", 1.5 * s) + _c(x - 6 * s, y - 6 * s, 4 * s, "#ffffff", 0.8)


def _sheep(x, gy, s, seed, t, f=1, clean=True):
    col = "#ffffff" if clean else "#c9bda6"
    o = []
    for lx in (-30, -12, 16, 32):
        o.append(ink([(x + f * lx * s, gy - 30 * s), (x + f * lx * s, gy)], 6 * s, seed + lx, amp=0.1, color="#3a3540"))
    r = random.Random(seed)
    for j in range(9):
        o.append(_c(x + r.uniform(-40, 40) * s, gy - 50 * s + r.uniform(-20, 16) * s, 20 * s, col, 1.0, INK, 2 * s))
    hx, hy = x + f * 52 * s, gy - 62 * s
    o.append(blob(circle_pts(hx, hy, 16 * s, 10, ry=20 * s), seed + 20, "#3a3540", 0.3, outline=INK, w=2 * s))
    o.append(_c(hx + f * 6 * s, hy - 4 * s, 2.5 * s, "#ffffff"))
    if clean:
        o.append(_spark(x, gy - 110 * s, s * 0.6, seed + 21, t))
    return "".join(o)


def _bathwater(x0, x1, y, s, seed, t, col=HOTW, dirty=False):
    o = [rect(x0, y, x1, y + 400 * s, seed, col if not dirty else "#9aa078", None, 0, 0.3, )]
    for j in range(6):
        xx = x0 + (j + 0.5) * (x1 - x0) / 6 + 10 * math.sin(t * 2 + j) * s
        o.append(ink([(xx - 20 * s, y + 12 * s), (xx, y + 6 * s), (xx + 20 * s, y + 12 * s)], 3 * s, seed + 1 + j, amp=0.3, color="#ffffff"))
    o.append(ink([(x0, y), (x1, y)], 3 * s, seed + 9, amp=0.3, color=SEA_D))
    if dirty:
        r = random.Random(seed)
        for j in range(8):
            o.append(_c(r.uniform(x0, x1), y + r.uniform(4, 30) * s, r.uniform(4, 9) * s, "#6a6040", 0.8))
    return "".join(o)


def _steamwisps(x, y, s, seed, t, n=3, w=120):
    o = []
    for j in range(n):
        v = (t * 0.5 + j / n) % 1.0
        xx = x + (j - (n - 1) / 2) * w / max(1, n - 1) * s
        pts = [(xx + 14 * math.sin(v * 6 + k) * s, y - k * 26 * s - 40 * v * s) for k in range(5)]
        o.append(ink(pts, 6 * s, seed + j, amp=0.3, color="#ffffff", opacity=0.75 * (1 - v)))
    return "".join(o)


def _redhair_cap(x, y, s, seed):
    o = []
    for j in range(8):
        a = math.pi + j * math.pi / 7
        o.append(_c(x + math.cos(a) * 40 * s, y + math.sin(a) * 34 * s, 16 * s, "#d9502a", 1.0, INK, 2 * s))
    return "".join(o)


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    A = _base(base)
    k = _ramp(secs)
    t = secs
    o, pre = [], []
    W = lambda px, py, dy=0.0: _W(cx, gy, sc, sx, px, py, dy)  # noqa: E731
    F = lambda dxx: cx + sx * dxx * sc  # noqa: E731
    f = -sx
    px_ = partner_x if partner_x is not None else F(260)
    pf = 1 if px_ >= cx else -1
    gap = abs(px_ - cx) / sc
    NEAR = {"groomhead": 150, "groomsit": 150, "licecrush": 150, "sniffwhoa": 260}
    shift = 0.0
    if name in NEAR and partner_x is not None and gap > NEAR[name]:
        shift = pf * (gap - NEAR[name]) / 2 * sc
        cx = cx + shift
        px_ = px_ - shift
        gap = NEAR[name]

    def stand(lean=0, head=0):
        return pose(ll=6, rl=-6, lean=lean, head=head)

    def kneel(lean=14, head=10):
        A["dy"] = 82 * sc * k
        return _kneel(lean=lean, head=head)

    def sitd(lean=6, head=8):
        A["dy"] = 102 * sc * k
        return _sit(lean=lean, head=head)

    def face(**kw):
        A["face"] = kw

    def card_xy(dx=320, dy=-360, R=120):
        return _onscreen_xy(F(dx), gy + dy * sc, R * sc, DW, DH)

    def board(R=130, dx=330, dy=-340):
        bx, by = card_xy(dx, dy, R)
        return bx, by

    def mud_on(n=5, col=MUD, u=1.0, sd=0):
        spots = ((-14, -190, 16), (18, -150, 14), (-6, -240, 12), (20, -210, 10), (-20, -120, 12), (12, -300, 10), (-24, -310, 9))
        for j, (lx, ly, r) in enumerate(spots[:n]):
            if u > j / max(1, n):
                xx, yy = W(lx, ly, A.get("dy", 0.0))
                o.append(_splotch(xx + A.get("dx", 0.0), yy, r, sc, seed + 50 + j + sd, col))

    p = None
    # ============================================================ cold open: the dirty hunter
    if name in ("huntdirty", "mudlayers", "flybuzz", "beardbug", "stinkcloud", "sniffarmpit", "nosoapcards"):
        hx, hy = W(0, -300)
        if name == "huntdirty":
            ph = t * 5
            p = pose(ll=20 * math.sin(ph), rl=-20 * math.sin(ph), lean=16, head=10)
            reach(p, 1, -60, -150, lean=16)
            face(eyes="squint", mouth="wavy", brow=14)
            A["dx"] = sx * (40 * t - 60) * sc
            A["dy"] = -3 * abs(math.sin(ph)) * sc
            sp = W(-60, -150)
            o.append(ink([(sp[0] + A["dx"], sp[1]), (sp[0] + A["dx"] - sx * 170 * sc, gy - 4 * sc)], 6 * sc, seed + 2, amp=0.1, color=WOOD_D))
            mud_on(5)
            o.append(_drops(hx + A["dx"], hy - 20 * sc, sc, seed + 3, t * 2))
            o.append(_stinklines(hx + A["dx"] - sx * 60 * sc, hy - 40 * sc, sc * 0.8, seed + 4, t))
        elif name == "mudlayers":
            p = stand(4, 8)
            reach(p, 1, 50, -170, lean=4)
            reach(p, -1, -50, -170, lean=4)
            face(eyes="open", mouth="frown", brow=14, gaze=(2, 3))
            u = _clamp(t / 3.2, 0, 1)
            mud_on(4, MUD, u * 4 > 0 and 1.0 or 0, 0)
            if t > 0.8:
                o.append(_drops(hx, hy - 10 * sc, sc, seed + 3, t * 2))
            if t > 1.6:
                for j, (lx, ly) in enumerate(((10, -180), (-18, -140))):
                    xx, yy = W(lx, ly)
                    o.append(_splotch(xx, yy, 9, sc, seed + 60 + j, BLOOD))
            if t > 2.4:
                o.append(_puffs(hx, hy - 40 * sc, sc, seed + 4, t, dirn=sx, col=SMOKE, n=3))
            labs = (("MUD", 0.0), ("SWEAT", 0.8), ("BLOOD", 1.6), ("SMOKE", 2.4))
            for j, (lb, t0) in enumerate(labs):
                if t > t0:
                    o.append(_tag(F(250), max(gy - (470 - j * 90) * sc, 50 * sc + j * 80 * sc), sc * 0.9, seed + 70 + j, lb,
                                  col=("#d9b48a", "#cfe9f6", "#f2b0aa", "#dcdce2")[j]))
        elif name == "flybuzz":
            sw = math.sin(t * 9)
            p = stand(-4, -8)
            reach(p, 1, 60 + 30 * sw, -330, lean=-4)
            face(eyes="squint", mouth="frown", brow=-18, gaze=(2, -3))
            mud_on(4)
            o.append(_flies(hx, hy - 40 * sc, 110 * sc, 80 * sc, 5, sc, seed + 3, t))
        elif name == "beardbug":
            p = stand(0, 18)
            reach(p, 1, 30, -280, lean=0)
            face(eyes="open", mouth="o", brow=20, gaze=(1, 4))
            for j in range(3):
                tx_, ty_ = W(-24 + 20 * j, -350)
                o.append(ink([(tx_, ty_), (tx_ + 10 * sc, ty_ - 26 * sc), (tx_ + 4 * sc, ty_ - 40 * sc)], 3 * sc, seed + 2 + j, amp=0.3, color=WOOD_D))
                o.append(blob(circle_pts(tx_ + 12 * sc, ty_ - 30 * sc, 7 * sc, 8, ry=4 * sc), seed + 6 + j, "#6fae4a", 0.2))
            bx, by = W(14, -262)
            o.append(_louse(bx + 8 * math.sin(t * 3) * sc, by, sc * 0.5, seed + 9, t))
            o.append(_speech(W(60, -380)[0], gy - 420 * sc, sc * 0.7, seed + 10, "!"))
        elif name == "stinkcloud":
            p = stand(0, 4)
            reach(p, 1, 40, -170, lean=0)
            reach(p, -1, -40, -170, lean=0)
            face(eyes="open", mouth="smile", brow=-4)
            o.append(_glow(cx, gy - 200 * sc, 230 * sc, 0.25 + 0.05 * math.sin(t * 3), STINK))
            for j in range(3):
                o.append(_stinklines(cx + (j - 1) * 90 * sc, gy - 330 * sc, sc, seed + 3 + j, t + j))
            o.append(_flies(cx, gy - 250 * sc, 160 * sc, 110 * sc, 4, sc, seed + 7, t))
            mud_on(4)
        elif name == "sniffarmpit":
            p = stand(-6, 12)
            reach(p, -1, -10, -380, lean=-6)
            reach(p, 1, 20, -150, lean=-6)
            gag = (t % 2.0) > 0.8
            face(eyes="squint" if gag else "closed", mouth="wavy" if gag else "o", brow=22 if gag else 6, gaze=(-3, -1))
            if gag:
                o.append(_c(hx, hy, 46 * sc, STINK, 0.35))
            ax, ay = W(-34, -230)
            o.append(_stinklines(ax, ay, sc * 0.8, seed + 3, t, n=3))
        else:  # nosoapcards
            p = stand(0, 4)
            reach(p, 1, 70, -250, lean=0)
            reach(p, -1, -70, -250, lean=0)
            face(eyes="open", mouth="frown", brow=16)
            mud_on(3)
            _icon_row(o, F, gy, sc, DW, seed, (_ic_soap, _ic_shower, _ic_bottle, _ic_spray), t, t0=0.1, dt=0.45, crossed=(1, 1, 1, 1), x0=-60, step=140)

    elif name == "sniffwhoa":
        u = _clamp((t - 0.6) / 0.4, 0, 1)
        p = stand(-14 * u, -10 * u)
        reach(p, 1, 14, -296, lean=-14 * u)
        face(eyes="closed" if u < 0.5 else "wide", mouth="o", brow=26 * u)
        A["dx"] = -pf * 30 * u * sc
        mx = (cx + px_) / 2
        if u > 0:
            o.append(_stinklines(mx, gy - 320 * sc, sc, seed + 3, t, n=3))
            o.append(_c(px_, gy - 200 * sc, 140 * sc, STINK, 0.2 * u))

    # ============================================================ animals
    elif name in ("catlick", "dustbird", "elephantmud", "pigmud"):
        p = stand(4, 10)
        reach(p, 1, 90, -240, lean=4)
        face(eyes="open", mouth="o" if (t % 1.4) < 0.7 else "smile", brow=10, gaze=(3, 2))
        ax = F(280)
        if name == "catlick":
            pre.append(_kitty(ax, gy, sc * 1.6, seed + 2, t, f=f, eyes="closed"))
            hx_, hy_ = ax + f * 10 * sc * 1.6, gy - 36 * sc * 1.6 - 58 * sc * 1.6
            pw = 6 * math.sin(t * 8)
            o.append(blob(circle_pts(hx_ + f * 26 * sc, hy_ + (30 + pw) * sc, 12 * sc, 10, ry=9 * sc), seed + 3, "#b98d5e", 0.3, outline=INK, w=2 * sc))
            o.append(blob(circle_pts(hx_ + f * 16 * sc, hy_ + 22 * sc, 6 * sc, 8, ry=8 * sc), seed + 4, "#e86a7a", 0.2, outline=INK, w=1.2 * sc))
            o.append(_spark(hx_ + f * 40 * sc, hy_ - 10 * sc, sc * 0.6, seed + 5, t))
        elif name == "dustbird":
            o.append(_dustcloud(ax, gy, sc * 1.4, seed + 2, t, n=14, col="#b8955a"))
            o.append(_bird(ax, gy, sc * 1.4, seed + 3, t, f=f))
            o.append(_lice_jump(ax, gy - 60 * sc, sc * 0.8, seed + 4, t, n=3, R=70))
        elif name == "elephantmud":
            u = 0.5 + 0.5 * math.sin(t * 2.5)
            el, tip = _elephant(F(330), gy, sc * 0.95, seed + 2, t, f=f, spray=u)
            pre.append(el)
            if u > 0.6:
                for j in range(6):
                    v = (t * 2 + j / 6) % 1.0
                    o.append(_c(tip[0] - f * 60 * v * sc, tip[1] - 30 * math.sin(v * math.pi) * sc + 60 * v * sc, (8 + 4 * (j % 2)) * sc, MUD, 1 - 0.6 * v))
            for j in range(4):
                o.append(_splotch(F(330) + (j - 1.5) * 50 * sc, gy - 170 * sc - (j % 2) * 20 * sc, 14, sc, seed + 20 + j, MUD))
        else:  # pigmud
            pre.append(blob(circle_pts(ax, gy - 4 * sc, 150 * sc, 16, ry=26 * sc), seed + 2, MUD, 0.6, outline=INK, w=3 * sc))
            roll = math.sin(t * 3)
            pre.append(_pig(ax + roll * 10 * sc, gy + 4 * sc, sc * 1.2, seed + 3, t, f=f, chew=False))
            for j in range(4):
                o.append(_splotch(ax + (j - 1.5) * 34 * sc, gy - 70 * sc - (j % 2) * 18 * sc, 10, sc, seed + 10 + j, MUD))
            o.append(_lice_jump(ax, gy - 130 * sc, sc * 0.8, seed + 20, t, n=3, R=80))

    elif name == "snowmonkey":
        p = sitd(4, 8)
        reach(p, 1, 60, -150, lean=4)
        reach(p, -1, -50, -150, lean=4)
        A["dy"] = 140 * sc * k
        face(eyes="closed", mouth="smile", brow=-8)
        wy = gy - 50 * sc
        for j, dx in enumerate((210, 360)):
            body, hand, head = _chimp(F(dx), gy + 50 * sc, sc * 0.8, seed + 2 + j, t, f=f, arm=0.0, col=MONK, dark=MONK_D, facec=MONK_F)
            pre.append(body)
            o.append(_c(head[0], head[1] - 30 * sc, 16 * sc, SNOW, 0.9))
        o.append(_bathwater(0, DW, wy, sc, seed + 6, t))
        o.append(_steamwisps(cx, wy - 10 * sc, sc, seed + 7, t, n=4, w=500))
        o.append(_snowfall(DW, DH, sc, seed + 8, t, n=18))

    elif name in ("chimpwatch", "chimpgroom", "chimpgroom2", "chimphug"):
        p = kneel(14, 0)
        reach(p, 1, 50, -230, lean=14)
        reach(p, -1, 30, -240, lean=14)
        face(eyes="wide", mouth="o" if (t % 2) < 1 else "smile", brow=14, gaze=(3, 0))
        nx, ny = W(52, -236, A["dy"])
        o.append(rect(nx - 16 * sc, ny - 22 * sc, nx + 16 * sc, ny + 22 * sc, seed + 1, "#fffdf6", INK, 2 * sc, 0.2))
        ax = F(300)
        if name == "chimpwatch":
            for j, dx in enumerate((-90, 130)):
                body, hand, head = _chimp(ax + sx * dx * sc, gy, sc * 0.95, seed + 2 + j, t + j, f=f if j else -f, arm=0.3 * j)
                pre.append(body)
        elif name in ("chimpgroom", "chimpgroom2"):
            b2, h2, hd2 = _chimp(ax + sx * 120 * sc, gy, sc * 0.95, seed + 3, t, f=f, arm=0.0)
            pre.append(b2)
            b1, h1, hd1 = _chimp(ax - sx * 60 * sc, gy, sc * 0.95, seed + 2, t, f=sx, arm=0.9)
            pre.append(b1)
            px2, py2 = hd2[0] - f * 30 * sc, hd2[1] + 40 * sc
            pick = 6 * math.sin(t * 9)
            o.append(ink([(h1[0], h1[1]), (px2, py2 + pick * sc)], 8 * sc, seed + 4, amp=0.2, color="#3a2a20"))
            if name == "chimpgroom2":
                v = (t * 0.8) % 1.0
                o.append(_louse(px2 + f * 40 * v * sc, py2 - 40 * v * sc, sc * 0.5, seed + 5, t))
                for j in range(4):
                    vv = (t * 1.3 + j / 4) % 1.0
                    o.append(_c(px2 + (j - 1.5) * 8 * sc, py2 + 60 * vv * sc, 3 * sc, "#c9bda6", 1 - vv))
                bx, by = card_xy(330, -460, 70)
                o.append(_card(bx, by, 70, sc, seed + 6, _louse(bx, by, sc * 1.6, seed + 7, t)))
        else:
            for j, dx in enumerate((-10, 70)):
                body, hand, head = _chimp(ax + sx * dx * sc, gy, sc * 0.95, seed + 2 + j, t, f=sx if j == 0 else f, arm=0.8)
                pre.append(body)
            o.append(_hearts(ax + sx * 30 * sc, gy - 260 * sc, sc * 0.9, seed + 6, t, 3))

    elif name in ("groomhead", "licecrush"):
        p = stand(14, 22)
        reach(p, 1, min(120, gap - 10), -220 + 6 * math.sin(t * 8), lean=14)
        reach(p, -1, min(100, gap - 30), -230, lean=14)
        face(eyes="open", mouth="smile" if name == "groomhead" else "grin", brow=-4, gaze=(3, 3))
        hx_, hy_ = W(min(120, gap - 10), -222)
        if name == "groomhead":
            if (t % 1.6) > 0.8:
                o.append(_louse(hx_, hy_ - 14 * sc, sc * 0.4, seed + 3, t))
        else:
            if (t % 1.2) < 0.25:
                o.append(_snap(hx_, hy_ - 20 * sc, sc * 0.5, seed + 4, t))
                o.append(text(hx_ + sx * 40 * sc, hy_ - 50 * sc, "CRACK!", int(26 * sc), RED))
            else:
                o.append(_louse(hx_, hy_ - 12 * sc, sc * 0.4, seed + 3, t))
    elif name == "groomsit":
        p = sitd(4, 8)
        reach(p, 1, 40, -130, lean=4)
        face(eyes="closed", mouth="smile", brow=-8)
        o.append(_hearts(W(0, -360, A["dy"])[0], gy - 380 * sc + A["dy"], sc * 0.6, seed + 3, t, 1))

    # ============================================================ lice
    elif name in ("liceitch", "headshave", "licemove"):
        hx, hy = W(0, -300)
        if name == "liceitch":
            sc_ = math.sin(t * 22)
            p = stand(4, 10)
            reach(p, 1, 20 + 10 * sc_, -350, lean=4)
            reach(p, -1, -24 - 10 * sc_, -346, lean=4)
            face(eyes="squint", mouth="wavy", brow=20)
            o.append(_lice_jump(hx, hy - 40 * sc, sc, seed + 3, t, n=5, R=60))
        elif name == "headshave":
            p = stand(4, 12)
            reach(p, 1, 20, -350 + 10 * math.sin(t * 10), lean=4)
            face(eyes="squint", mouth="frown", brow=12)
            o.append(blob([(hx + sx * 20 * sc, hy - 50 * sc), (hx + sx * 50 * sc, hy - 70 * sc), (hx + sx * 40 * sc, hy - 40 * sc)], seed + 2, STONE, 0.2, outline=INK,
                          w=2 * sc))
            for j in range(5):
                v = (t * 1.3 + j / 5) % 1.0
                o.append(ink([(hx - 20 * sc + j * 10 * sc, hy - 40 * sc + 120 * v * sc), (hx - 16 * sc + j * 10 * sc, hy - 32 * sc + 120 * v * sc)], 2.5 * sc,
                             seed + 3 + j, amp=0.1, opacity=1 - v))
            if t > 1.5:
                o.append(_c(hx - 14 * sc, hy - 30 * sc, 8 * sc, "#ffffff", 0.8))
                o.append(_spark(hx + 30 * sc, hy - 60 * sc, sc * 0.5, seed + 9, t))
                o.append('<g opacity="0.8">' + _louse(hx + sx * 90 * sc, hy - 40 * sc + 60 * ((t - 1.5) % 1.0) * sc, sc * 0.5, seed + 10, t, dead=True) + '</g>')
        else:  # licemove
            p = stand(0, 6)
            reach(p, 1, 60, -230, lean=0)
            reach(p, -1, 40, -236, lean=0)
            face(eyes="open", mouth="smile", brow=-4)
            fx, fy = W(0, -170)
            o.append(blob([(fx - 50 * sc, fy - 60 * sc), (fx + 50 * sc, fy - 60 * sc), (fx + 60 * sc, fy + 60 * sc), (fx - 60 * sc, fy + 60 * sc)], seed + 2, "#a7825a",
                          0.6, outline=INK, w=3 * sc))
            for j in range(4):
                v = _clamp((t - 0.3 * j) / 1.6, 0, 1)
                lx = F(320 - 260 * v)
                o.append(_louse(lx, gy - 20 * sc - 140 * v * sc, sc * 0.55, seed + 10 + j, t, rot=-sx * 90 * (1 - v)))
            if t > 2.5:
                o.append(_hearts(fx, fy - 40 * sc, sc * 0.5, seed + 20, t, 1))

    elif name in ("licecard", "licetimeline", "gorillalice", "liceclothes", "licedna", "noseblind", "sweatdrop", "bacteriaeat", "bacteriamore",
                  "cleanclues", "soapequation", "doctorwarn", "facecover"):
        if name == "facecover":
            p = stand(8, 16)
            reach(p, 1, 20, -300, lean=8)
            reach(p, -1, -20, -300, lean=8)
            face(eyes="closed", mouth="wavy", brow=20)
            A["dx"] = 2 * math.sin(t * 6) * sc
            o.append(_c(W(0, -300)[0], gy - 300 * sc, 50 * sc, "#e0566f", 0.3))
        else:
            p = stand(0, 6)
            reach(p, 1, 110, -260 + 6 * math.sin(t * 3), lean=0)
            face(eyes="open", mouth="o" if (t % 1.4) < 0.7 else "smile", brow=10, gaze=(3, 0))
        bx, by = board()
        R = 130
        if name == "licecard":
            o.append(_card(bx, by, R, sc, seed + 2, _louse(bx, by + 10 * sc, sc * 4.0, seed + 3, t)))
            if (t % 1.6) > 0.8:
                o.append(_c(bx + 10 * sc, by - 70 * sc, 9 * sc, BLOOD, 1.0, INK, 1.5 * sc))
        elif name == "licetimeline":
            y0 = gy - 300 * sc
            x0, x1 = sorted((F(90), F(640)))
            x0, x1 = max(x0, 40.0), min(x1, DW - 40.0)
            o.append(_arrow((x0, y0), (x1, y0), 7 * sc, seed + 2))
            heads = (("ape", GORI), ("cave", "#f3d9bf"), ("you", "#f3d9bf"))
            for j, (lb, col) in enumerate(heads):
                if t > 0.2 + 0.5 * j:
                    xx = x0 + (x1 - x0) * (j + 0.6) / 3.4
                    if j == 0:
                        o.append(_gorilla(xx, y0 - 80 * sc, sc * 0.7, seed + 3))
                    else:
                        o.append(_c(xx, y0 - 80 * sc, 36 * sc, col, 1.0, INK, 3 * sc))
                        o.append(_c(xx - 10 * sc, y0 - 86 * sc, 3 * sc, INK) + _c(xx + 10 * sc, y0 - 86 * sc, 3 * sc, INK))
                        if j == 1:
                            o.append(blob(circle_pts(xx, y0 - 112 * sc, 34 * sc, 10, ry=12 * sc), seed + 5, "#3a2a1e", 0.6))
                    o.append(_louse(xx + 30 * sc, y0 - 130 * sc + 6 * math.sin(t * 6 + j) * sc, sc * 0.6, seed + 6 + j, t))
        elif name == "gorillalice":
            o.append(_card(bx, by, R, sc, seed + 2, _gorilla(bx - 50 * sc, by + 10 * sc, sc * 0.9, seed + 3)
                           + _c(bx + 70 * sc, by + 10 * sc, 40 * sc, "#f3d9bf", 1.0, INK, 3 * sc)
                           + _c(bx + 60 * sc, by + 4 * sc, 3 * sc, INK) + _c(bx + 80 * sc, by + 4 * sc, 3 * sc, INK)))
            v = (t * 0.6) % 1.0
            lx = bx - 40 * sc + 110 * v * sc
            ly = by - 50 * sc - 70 * math.sin(v * math.pi) * sc
            o.append(_louse(lx, ly, sc * 0.7, seed + 4, t, rot=60 * v))
            o.append(text(bx, by + 110 * sc, "3 MILLION YEARS", int(22 * sc), INK))
        elif name == "liceclothes":
            inner = blob([(bx - 60 * sc, by - 70 * sc), (bx + 60 * sc, by - 70 * sc), (bx + 76 * sc, by + 80 * sc), (bx - 76 * sc, by + 80 * sc)], seed + 3, "#a7825a",
                         0.6, outline=INK, w=3 * sc)
            inner += ink([(bx - 66 * sc, by + 10 * sc), (bx + 66 * sc, by + 10 * sc)], 2.5 * sc, seed + 4, amp=0.3, color="#6a4e30")
            for j in range(3):
                inner += _louse(bx + (j - 1) * 44 * sc, by + 10 * sc + 3 * math.sin(t * 4 + j) * sc, sc * 0.6, seed + 5 + j, t)
            o.append(_card(bx, by, R, sc, seed + 2, inner))
        elif name == "licedna":
            o.append(_helix(bx - 60 * sc, by, sc * 0.7, seed + 2, t, h=220))
            if t > 0.6:
                o.append(_arrow((bx - 20 * sc, by - 10 * sc), (bx + 50 * sc, by - 70 * sc), 4 * sc, seed + 3))
                o.append(_arrow((bx - 20 * sc, by + 10 * sc), (bx + 50 * sc, by + 70 * sc), 4 * sc, seed + 4))
                o.append(_c(bx + 90 * sc, by - 80 * sc, 34 * sc, "#3a2a1e", 1.0, INK, 2.5 * sc) + _louse(bx + 90 * sc, by - 80 * sc, sc * 0.6, seed + 5, t))
                o.append(_c(bx + 90 * sc, by + 80 * sc, 34 * sc, "#a7825a", 1.0, INK, 2.5 * sc) + _louse(bx + 90 * sc, by + 80 * sc, sc * 0.6, seed + 6, t))
                o.append(text(bx + 170 * sc, by - 74 * sc, "HAIR", int(22 * sc), INK, anchor="start"))
                o.append(text(bx + 170 * sc, by + 86 * sc, "CLOTHES", int(22 * sc), INK, anchor="start"))
        elif name == "noseblind":
            nose = (blob([(bx - 30 * sc, by + 40 * sc), (bx - 6 * sc, by - 60 * sc), (bx + 30 * sc, by + 40 * sc)], seed + 3, "#f3d9bf", 0.3, outline=INK, w=3 * sc)
                    + _c(bx - 10 * sc, by + 40 * sc, 5 * sc, INK) + _c(bx + 12 * sc, by + 40 * sc, 5 * sc, INK))
            fade = _clamp(1 - (t - 0.8) / 1.6, 0.15, 1)
            st = '<g opacity="%.2f">' % fade + _stinklines(bx + 70 * sc, by + 30 * sc, sc * 0.8, seed + 4, t) + '</g>'
            o.append(_card(bx, by, R, sc, seed + 2, nose + st))
            if t > 1.6:
                o.append(_zzz(bx - 30 * sc, by - 60 * sc, sc, seed + 5, t))
        elif name == "sweatdrop":
            inner = blob([(bx, by - 70 * sc), (bx + 40 * sc, by), (bx + 34 * sc, by + 40 * sc), (bx, by + 56 * sc), (bx - 34 * sc, by + 40 * sc), (bx - 40 * sc, by)],
                         seed + 3, "#cfe9f6", 0.3, outline=INK, w=3 * sc)
            o.append(_card(bx, by, R, sc, seed + 2, inner + _c(bx - 12 * sc, by + 6 * sc, 9 * sc, "#ffffff", 0.9)))
            if t > 0.8:
                o.append(_tick(bx + 90 * sc, by - 80 * sc, sc, seed + 4))
        elif name in ("bacteriaeat", "bacteriamore"):
            inner = ""
            n = 1 if name == "bacteriaeat" else min(7, 1 + int(t / 0.4))
            r = random.Random(seed)
            for j in range(n):
                ang = j * 2.4
                rr = 0 if j == 0 else 60 + 10 * (j % 2)
                inner += _bacterium(bx + math.cos(ang) * rr * sc, by + math.sin(ang) * rr * 0.7 * sc, sc * (1.2 if n == 1 else 0.7), seed + 10 + j, t=t)
            if name == "bacteriaeat":
                for j in range(3):
                    v = (t * 1.2 + j / 3) % 1.0
                    inner += _c(bx + 90 * sc - 70 * v * sc, by - 10 * sc + j * 14 * sc, 9 * sc, "#cfe9f6", 1 - v, INK, 1.5 * sc)
            o.append(_card(bx, by, R, sc, seed + 2, inner))
            o.append(_stinklines(bx + 100 * sc, by - 110 * sc, sc * (0.7 if name == "bacteriaeat" else 1.0 + 0.1 * n), seed + 30, t, n=2 if name == "bacteriaeat" else 4))
        elif name == "cleanclues":
            pre.append(rect(bx - 170 * sc, by - 160 * sc, bx + 170 * sc, by + 160 * sc, seed + 2, "#c9a06a", INK, 3 * sc, 0.4))
            pts = [(bx - 100 * sc, by - 90 * sc), (bx + 90 * sc, by - 80 * sc), (bx - 70 * sc, by + 80 * sc), (bx + 100 * sc, by + 90 * sc), (bx, by)]
            for a, b in ((0, 4), (1, 4), (2, 4), (3, 4)):
                o.append(ink([pts[a], pts[b]], 2.5 * sc, seed + 3 + a, amp=0.2, color=RED))
            for j, (x, y) in enumerate(pts):
                o.append(rect(x - 38 * sc, y - 28 * sc, x + 38 * sc, y + 28 * sc, seed + 10 + j, "#fffdf6", INK, 2 * sc, 0.3))
                o.append(_c(x, y - 24 * sc, 5 * sc, RED))
            o.append(_kitty(pts[0][0], pts[0][1] + 24 * sc, sc * 0.4, seed + 20, t, f=1))
            o.append(_louse(pts[1][0], pts[1][1] + 4 * sc, sc * 0.8, seed + 21, t))
            o.append(_ic_smoke(pts[2][0], pts[2][1], sc * 0.6))
            o.append(_woman_icon(pts[3][0], pts[3][1] - 2 * sc, sc * 0.9).replace("#e9a0b4", OCHRE))
            o.append(_speech(pts[4][0], pts[4][1], sc * 0.6, seed + 24, "?"))
        elif name == "soapequation":
            y0 = by
            items = (lambda x, y: blob(circle_pts(x, y, 34 * sc, 12, ry=26 * sc), 5, "#f6eedb", 0.4, outline=INK, w=2.5 * sc),
                     lambda x, y: _ic_ash(x, y, sc), lambda x, y: _soapbar(x, y, sc, 7))
            labels = ("FAT", "ASH", "SOAP")
            for j, fn in enumerate(items):
                if t > 0.2 + 0.5 * j:
                    xx = bx - 180 * sc + j * 180 * sc
                    xx = min(xx, DW - 70 * sc)
                    o.append(_c(xx, y0, 70 * sc, "#fffdf6", 1.0, INK, 3 * sc) + fn(xx, y0))
                    o.append(text(xx, y0 + 100 * sc, labels[j], int(26 * sc), INK))
                    if j:
                        o.append(text(xx - 90 * sc, y0 + 14 * sc, "+" if j == 1 else "=", int(48 * sc), RED))
        elif name == "doctorwarn":
            wag = math.sin(t * 9)
            p = stand(4, 4)
            reach(p, 1, 50 + 10 * wag, -340, lean=4)
            face(eyes="squint", mouth="frown", brow=-14)
            tub = (blob([(bx - 90 * sc, by - 10 * sc), (bx + 90 * sc, by - 10 * sc), (bx + 76 * sc, by + 60 * sc), (bx - 76 * sc, by + 60 * sc)], seed + 3, "#e9e6df",
                        0.3, outline=INK, w=3 * sc)
                   + _e(bx, by - 10 * sc, 88 * sc, 12 * sc, HOTW, 1.0, INK, 2 * sc))
            tub += _steamwisps(bx, by - 20 * sc, sc * 0.8, seed + 4, t, n=3, w=120)
            for j in range(3):
                tub += _bacterium(bx - 60 * sc + j * 60 * sc, by - 70 * sc - 10 * math.sin(t * 3 + j) * sc, sc * 0.5, seed + 5 + j, t=t)
            o.append(_card(bx, by, R, sc, seed + 2, tub))

    # ============================================================ the Lachish comb
    elif name in ("combfind", "combcard", "combtext", "combread", "combmagnify"):
        if name == "combfind":
            brush = math.sin(t * 12)
            p = kneel(30, 24)
            reach(p, 1, 110 + 12 * brush, -100, lean=30)
            reach(p, -1, 80, -110, lean=30)
            face(eyes="open", mouth="o", brow=10, gaze=(3, 3))
            gx = F(220)
            pre.append(blob(circle_pts(gx, gy + 6 * sc, 150 * sc, 18, ry=34 * sc), seed + 2, "#9a7150", 0.6, outline=INK, w=3 * sc))
            lift = ease(_clamp((t - 1.0) / 0.8, 0, 1))
            o.append(_comb(gx, gy - 10 * sc - 160 * lift * sc, sc * 0.9, seed + 3, rot=-10, glint=lift))
            o.append(_dirt(F(150), gy - 6 * sc, sc, seed + 4, t))
        else:
            p = stand(0, 8)
            reach(p, 1, 110, -260 + 6 * math.sin(t * 3), lean=0)
            face(eyes="wide" if name == "combmagnify" else "open", mouth="o", brow=14, gaze=(3, -1))
            bx, by = board(140, 330, -350)
            if name == "combcard":
                o.append(_card(bx, by, 130, sc, seed + 2, _comb(bx, by, sc * 1.4, seed + 3, rot=-6)))
                o.append(_tag(bx, by + 160 * sc, sc * 0.9, seed + 4, "IVORY"))
            elif name == "combtext":
                pre.append(rect(bx - 200 * sc, by - 110 * sc, bx + 200 * sc, by + 110 * sc, seed + 2, "#f6eedb", INK, 3 * sc, 0.4))
                o.append(_comb(bx, by, sc * 2.6, seed + 3, rot=0))
                for j in range(int(_clamp(t / 0.25, 0, 17))):
                    xx = bx - 120 * sc + j * 15 * sc
                    o.append(ink([(xx, by - 6 * sc), (xx + 6 * sc, by + 6 * sc)], 2.5 * sc, seed + 10 + j, amp=0.3, color="#5a4630"))
            elif name == "combread":
                pre.append(rect(bx - 200 * sc, by - 110 * sc, bx + 200 * sc, by + 110 * sc, seed + 2, "#f6eedb", INK, 3 * sc, 0.4))
                o.append(_comb(bx, by, sc * 2.6, seed + 3, rot=0))
                cxx, cyy = _onscreen_xy(bx, by - 200 * sc, 70 * sc, DW, DH)
                o.append(_bubble(cxx, cyy, 70 * sc, W(30, -330), seed + 4, _c(cxx, cyy, 70 * sc, "#fffdf6", 1.0) + _louse(cxx, cyy, sc * 1.4, seed + 5, t)
                                 + _X((cxx - 50 * sc, cyy - 50 * sc), (cxx + 50 * sc, cyy + 50 * sc), sc * 0.8, seed + 6)))
            else:
                pre.append(rect(bx - 200 * sc, by - 110 * sc, bx + 200 * sc, by + 110 * sc, seed + 2, "#f6eedb", INK, 3 * sc, 0.4))
                o.append(_comb(bx, by, sc * 2.6, seed + 3, rot=0))
                mx, my = bx + 40 * sc, by - 60 * sc
                o.append(_c(mx, my, 70 * sc, "#ffffff", 0.85, INK, 3 * sc))
                o.append(_louse(mx, my, sc * 1.6, seed + 4, t, dead=True))
                o.append(ink([(mx + 50 * sc, my + 50 * sc), (mx + 110 * sc, my + 110 * sc)], 12 * sc, seed + 5, amp=0.1, color="#8a5a32"))

    # ============================================================ water, sand, ash, plants, scraping, mud, fat, smoke
    elif name in ("riverdip", "riversplash", "icewater", "poolswim", "hotsoak"):
        wy = gy - 70 * sc
        if name in ("riverdip", "riversplash"):
            p = stand(10 if name == "riverdip" else -8, 12 if name == "riverdip" else -6)
            if name == "riverdip":
                reach(p, 1, 60, -150 + 10 * math.sin(t * 4), lean=10)
                reach(p, -1, 40, -160, lean=10)
                face(eyes="open", mouth="o", brow=6, gaze=(2, 4))
            else:
                ph = math.sin(t * 6)
                reach(p, 1, 60, -300 + 40 * ph, lean=-8)
                reach(p, -1, -40, -300 - 40 * ph, lean=-8)
                face(eyes="closed", mouth="grin", brow=-8)
                o.append(_splash(W(60, -260)[0], gy - 260 * sc, sc * 1.2, seed + 3, t))
                o.append(_sun_icon(F(380), max(gy - 520 * sc, 80 * sc), sc, seed + 4, t))
            o.append(_bathwater(0, DW, wy, sc, seed + 2, t, col=SEA))
        elif name == "icewater":
            p = stand(6, 12)
            reach(p, 1, 30, -180, lean=6)
            reach(p, -1, -30, -180, lean=6)
            face(eyes="wide", mouth="wavy", brow=26)
            A["dx"] = 3 * math.sin(t * 40) * sc
            o.append(_c(W(0, -300)[0], gy - 300 * sc, 48 * sc, "#8ac6f0", 0.35))
            o.append(_bathwater(0, DW, wy, sc, seed + 2, t, col="#a9d6ee"))
            for j in range(4):
                ix = F(-300 + 200 * j)
                o.append(blob([(ix - 40 * sc, wy + 4 * sc), (ix, wy - 18 * sc), (ix + 50 * sc, wy + 4 * sc)], seed + 5 + j, "#eaf6ff", 0.2, outline=INK, w=2 * sc))
            o.append(_snowfall(DW, DH, sc, seed + 9, t, n=20))
            o.append(_drops(W(0, -330)[0], gy - 350 * sc, sc, seed + 10, t * 3, col="#bfe4ff"))
        elif name == "poolswim":
            ph = t * 4
            p = pose(la=150 + 30 * math.sin(ph), le=10, ra=150 - 30 * math.sin(ph), re=10, ll=6, rl=-6, lean=0, head=-6)
            A["dy"] = 140 * sc * k
            face(eyes="closed", mouth="grin", brow=-8)
            o.append(_bathwater(0, DW, gy - 110 * sc, sc, seed + 2, t, col=SEA))
            o.append(_splash(W(0, -200, A["dy"])[0], gy - 110 * sc, sc, seed + 3, t))
        else:  # hotsoak
            p = sitd(4, 8)
            reach(p, 1, 80, -170, lean=4)
            reach(p, -1, -80, -170, lean=4)
            A["dy"] = 150 * sc * k
            face(eyes="closed", mouth="smile", brow=-10)
            wy = gy - 60 * sc
            o.append(_bathwater(0, DW, wy, sc, seed + 2, t))
            o.append(_steamwisps(cx, wy - 10 * sc, sc, seed + 3, t, n=5, w=600))
            o.append(_hearts(W(0, -420, A["dy"])[0], gy - 440 * sc + A["dy"], sc * 0.6, seed + 4, t, 1))

    elif name == "steamspot":
        p = stand(-4, -6)
        reach(p, 1, 120, -320, lean=-4)
        face(eyes="wide", mouth="grin", brow=16)
        A["dx"] = 2 * math.sin(t * 30) * sc
        o.append(_snowfall(DW, DH, sc, seed + 2, t, n=18))
        sx0 = F(420)
        pre.append(_e(sx0, gy - 20 * sc, 130 * sc, 26 * sc, HOTW, 1.0, INK, 3 * sc))
        o.append(_steamwisps(sx0, gy - 40 * sc, sc * 1.4, seed + 3, t, n=4, w=200))
        o.append(_speech(sx0, gy - 330 * sc, sc * 0.9, seed + 4, "!"))

    elif name in ("sandscrub", "bonescrape", "mudpeel", "fatlotion"):
        rub = math.sin(t * 10)
        p = stand(8, 14)
        reach(p, 1, 40 + 16 * rub, -200 + 20 * rub, lean=8)
        reach(p, -1, 60, -210, lean=8)
        face(eyes="squint" if name != "mudpeel" else "open", mouth="o", brow=6, gaze=(3, 3))
        hx_, hy_ = W(40 + 16 * rub, -200 + 20 * rub)
        if name == "sandscrub":
            for j in range(6):
                v = (t * 1.4 + j / 6) % 1.0
                o.append(_c(hx_ + (j - 3) * 6 * sc, hy_ + 150 * v * sc, 3 * sc, "#c9a86a", 1 - v))
            o.append(_ic_sand(F(260), gy - 30 * sc, sc * 1.4))
            mud_on(3, MUD, 1 - _clamp(t / 3, 0, 0.9))
        elif name == "bonescrape":
            o.append(_bone((hx_ - 30 * sc, hy_ + 10 * sc), (hx_ + 30 * sc, hy_ - 10 * sc), sc * 0.8, seed + 2))
            for j in range(4):
                v = (t * 1.3 + j / 4) % 1.0
                o.append(_c(hx_ + (j - 2) * 10 * sc, hy_ + 20 * sc + 140 * v * sc, 5 * sc, "#8f8a7a", 1 - v))
            o.append(_glow(W(0, -180)[0], gy - 180 * sc, 80 * sc, 0.2 * _clamp(t / 2, 0, 1), "#ffffff"))
        elif name == "mudpeel":
            u = _clamp((t - 1.0) / 2.0, 0, 1)
            if u < 1:
                cov = '<g opacity="%.2f">' % (1 - u)
                for j, (lx, ly, r) in enumerate(((0, -170, 46), (0, -240, 40), (0, -300, 44), (0, -100, 30))):
                    xx, yy = W(lx, ly)
                    cov += blob(circle_pts(xx, yy, r * sc, 12), seed + 10 + j, "#8a6a48", 0.8, opacity=0.9)
                cov += '</g>'
                o.append(cov)
            for j in range(5):
                if u > 0:
                    v = (t * 1.1 + j / 5) % 1.0
                    o.append(blob([(hx_ + (j - 2) * 14 * sc, hy_ + 140 * v * sc), (hx_ + (j - 2) * 14 * sc + 14 * sc, hy_ + 140 * v * sc + 6 * sc),
                                   (hx_ + (j - 2) * 14 * sc + 4 * sc, hy_ + 140 * v * sc + 14 * sc)], seed + 20 + j, "#8a6a48", 0.2, outline=INK, w=1.2 * sc,
                                  opacity=1 - v))
            if u >= 1:
                o.append(_spark(W(30, -330)[0], gy - 360 * sc, sc * 0.7, seed + 30, t))
        else:  # fatlotion
            o.append(blob(circle_pts(hx_, hy_, 16 * sc, 10, ry=12 * sc), seed + 2, "#f6eedb", 0.3, outline=INK, w=2 * sc))
            o.append(_glow(W(0, -190)[0], gy - 190 * sc, 70 * sc, 0.3, "#fff3c4"))
            o.append(_snowfall(DW, DH, sc, seed + 3, t, n=16))
            o.append(_puffs(W(30, -290)[0], gy - 290 * sc, sc * 0.6, seed + 4, t, dirn=sx, n=2, op=0.6))

    elif name in ("ashscoop", "ashmix", "lyeshow"):
        if name == "ashscoop":
            p = kneel(30, 24)
            reach(p, 1, 120 + 8 * math.sin(t * 5), -90, lean=30)
            face(eyes="open", mouth="flat", brow=6, gaze=(3, 4))
            ax = F(250)
            pre.append(blob(circle_pts(ax, gy - 4 * sc, 70 * sc, 12, ry=18 * sc), seed + 2, ASH, 0.6, outline=INK, w=2 * sc))
            pre.append(_campfire(ax, gy, sc * 0.6, seed + 3, t, lit=0.3))
            o.append(_bowl(F(150), gy - 14 * sc, sc * 0.9, seed + 4, fill=ASH))
        else:
            p = stand(6, 16)
            if name == "ashmix":
                reach(p, 1, 70 + 12 * math.sin(t * 6), -170, lean=6)
                reach(p, -1, 60, -150, lean=6)
                face(eyes="open", mouth="o", brow=8, gaze=(3, 4))
            else:
                reach(p, 1, 80, -250, lean=6)
                reach(p, -1, 60, -244, lean=6)
                face(eyes="closed", mouth="grin", brow=-6)
            bx_, by_ = W(70, -150 if name == "ashmix" else -240)
            o.append(_bowl(bx_, by_ + 10 * sc, sc * 1.1, seed + 2, fill="#c9c2b2"))
            if name == "ashmix":
                o.append(ink([(bx_, by_ - 30 * sc), (bx_ + 10 * sc * math.sin(t * 6), by_ + 4 * sc)], 5 * sc, seed + 3, amp=0.1, color=WOOD_D))
                o.append(_bubbles(bx_, by_, 30, sc, seed + 4, t, n=5, rate=0.8))
            else:
                v = (t * 0.8) % 1.0
                o.append(blob(circle_pts(bx_ + 40 * sc, by_ + 20 * sc + 60 * v * sc, 6 * sc, 8, ry=9 * sc), seed + 5, "#e9e2c8", 0.3, outline=INK, w=1.2 * sc))
                o.append(_glow(bx_, by_, 60 * sc, 0.35, "#ffffff"))
                o.append(_spark(bx_ + 50 * sc, by_ - 50 * sc, sc * 0.6, seed + 6, t))

    elif name in ("pickplant", "plantfoam", "foamhair"):
        if name == "pickplant":
            p = stand(24, 24)
            reach(p, 1, 110, -110 + 10 * math.sin(t * 4), lean=24)
            face(eyes="open", mouth="smile", brow=-2, gaze=(3, 4))
            pre.append(_soapwort(F(160), gy, sc * 1.2, seed + 2, n=3))
            pre.append(_soapwort(F(320), gy, sc, seed + 3, n=2))
        elif name == "plantfoam":
            p = stand(8, 16)
            rub = math.sin(t * 10)
            reach(p, 1, 60 + 10 * rub, -170, lean=8)
            reach(p, -1, 60 - 10 * rub, -176, lean=8)
            face(eyes="wide", mouth="grin", brow=10, gaze=(3, 4))
            bx_, by_ = W(60, -150)
            o.append(_bowl(bx_, by_ + 30 * sc, sc * 1.2, seed + 2, fill=SEA))
            o.append(_soapwort(bx_, by_ + 10 * sc, sc * 0.5, seed + 3, n=1))
            u = _clamp(t / 2.0, 0.2, 1)
            o.append(_foam(bx_, by_ + 6 * sc, sc * u, seed + 4, w=50, n=7))
            o.append(_bubbles(bx_, by_ - 20 * sc, 40, sc, seed + 5, t, n=5))
        else:
            p = stand(-4, -4)
            reach(p, 1, 30 + 10 * math.sin(t * 10), -350, lean=-4)
            reach(p, -1, -30 - 10 * math.sin(t * 10), -346, lean=-4)
            face(eyes="closed", mouth="grin", brow=-8)
            hx_, hy_ = W(0, -340)
            o.append(_foam(hx_, hy_, sc, seed + 2, w=50, n=10))
            o.append(_bubbles(hx_, hy_ - 30 * sc, 60, sc, seed + 3, t, n=7))

    elif name in ("smokecloud", "smokebath", "tribesmoke", "smokeflies"):
        if name == "smokecloud":
            p = stand(4, 6)
            reach(p, 1, 70, -260 + 40 * math.sin(t * 4), lean=4)
            reach(p, -1, -60, -240 - 30 * math.sin(t * 4), lean=4)
            face(eyes="closed", mouth="smile", brow=-4)
            for j in range(3):
                o.append(_bigsmoke(cx + (j - 1) * 80 * sc, gy - 80 * sc - j * 40 * sc, sc * 1.2, seed + 3 + j, t + j * 0.4, dirn=1 if j % 2 else -1))
        elif name == "smokebath":
            p = stand(40, 36)
            reach(p, 1, 60, -160, lean=40)
            reach(p, -1, -10, -160, lean=40)
            face(eyes="closed", mouth="flat", brow=6)
            px2 = F(100)
            pre.append(_pot(px2, gy, sc * 0.8, seed + 2, fill="#3a2a1e"))
            for j in range(2):
                o.append(_bigsmoke(px2 + (j - 0.5) * 40 * sc, gy - 90 * sc, sc * 1.2, seed + 4 + j, t + 0.3 * j, dirn=-sx))
            o.append(_drops(W(0, -260)[0], gy - 260 * sc, sc, seed + 9, t * 2))
        elif name == "tribesmoke":
            p = stand(-4, -4)
            reach(p, 1, 60, -300, lean=-4)
            face(eyes="closed", mouth="grin", brow=-8)
            for j, dx in enumerate((-300, -180, 180, 300)):
                xx = cx + dx * sc
                if 30 * sc < xx < DW - 30 * sc:
                    pre.append((_man_icon if j % 2 else _woman_icon)(xx, gy - 84 * sc, sc * 2.4))
                    pre.append(_stinklines(xx, gy - 200 * sc, sc * 0.6, seed + 10 + j, t + j, n=2))
            for j in range(3):
                o.append(_bigsmoke(cx + (j - 1) * 160 * sc, gy - 200 * sc, sc, seed + 20 + j, t + j, dirn=1, op=0.6))
            o.append(_tick(W(80, -380)[0], gy - 400 * sc, sc, seed + 30))
        else:
            p = stand(-4, -6)
            reach(p, 1, 70, -280 + 30 * math.sin(t * 6), lean=-4)
            face(eyes="closed", mouth="grin", brow=-6)
            for j in range(2):
                o.append(_bigsmoke(cx + sx * (60 + j * 90) * sc, gy - 180 * sc - j * 40 * sc, sc * 1.2, seed + 3 + j, t + j * 0.5, dirn=sx))
            for j in range(4):
                v = (t * 0.5 + j / 4) % 1.0
                o.append(_fly(F(160 + 400 * v), gy - 300 * sc - 80 * math.sin(j + v * 4) * sc, sc * 1.1, seed + 10 + j, t))

    elif name in ("nowater", "otjize", "redshine"):
        if name == "nowater":
            p = stand(0, 4)
            reach(p, 1, 70, -250, lean=0)
            reach(p, -1, -70, -250, lean=0)
            face(eyes="open", mouth="flat", brow=6)
            _icon_row(o, F, gy, sc, DW, seed, (_ic_water,), t, t0=0.2, crossed=(1,), x0=260)
        elif name == "otjize":
            p = stand(4, 10)
            rub = math.sin(t * 8)
            reach(p, 1, 30 + 10 * rub, -200 + 20 * rub, lean=4)
            reach(p, -1, 70, -160, lean=4)
            face(eyes="closed", mouth="smile", brow=-4)
            bx_, by_ = W(70, -150)
            o.append(_bowl(bx_, by_ + 10 * sc, sc, seed + 2, fill=OCHRE))
            u = _clamp(t / 3.0, 0, 1)
            o.append(_glow(W(0, -220)[0], gy - 220 * sc, 110 * sc, 0.35 * u, OCHRE))
        else:
            p = stand(-8, -6)
            reach(p, 1, 40, -170, lean=-8)
            reach(p, -1, -40, -170, lean=-8)
            face(eyes="closed", mouth="grin", brow=-6)
            o.append(_glow(W(0, -220)[0], gy - 220 * sc, 120 * sc, 0.4, OCHRE))
            o.append(_spark(W(40, -340)[0], gy - 360 * sc, sc * 0.8, seed + 2, t))
            def _ic_sun(x, y, s):
                return _sun_icon(x, y, s * 0.8, seed + 3, t)
            def _ic_bug(x, y, s):
                return _fly(x, y, s * 2.0, seed + 4, t)
            _icon_row(o, F, gy, sc, DW, seed, (_ic_sun, _ic_bug), t, t0=0.2, dt=0.6, crossed=(1, 1), x0=230, step=170)

    elif name == "toolkitrow":
        p = stand(0, 4)
        reach(p, 1, 70, -250, lean=0)
        reach(p, -1, -70, -250, lean=0)
        face(eyes="closed", mouth="grin", brow=-6)
        fns = (_ic_water, _ic_sand, _ic_ash, _ic_plant, _ic_smoke, _ic_hand)
        for j, fn in enumerate(fns):
            if t > 0.15 + 0.35 * j:
                xx = DW * (j + 0.5) / 6.0
                yy = max(gy - 500 * sc, 90 * sc) + (j % 2) * 110 * sc
                o.append(_icon_card(xx, yy, sc * 0.9, seed + 10 * j, fn))

    # ============================================================ smelly: today
    elif name in ("nosepinch", "cavevisit", "showersong", "soapthumb"):
        if name == "nosepinch":
            p = stand(-12, -10)
            reach(p, 1, 14, -296, lean=-12)
            reach(p, -1, -60, -260, lean=-12)
            face(eyes="squint", mouth="wavy", brow=24)
            A["dx"] = -sx * 3 * abs(math.sin(t * 8)) * sc
            gx = F(300)
            o.append('<g opacity="0.85">' + _man_icon(gx, gy - 84 * sc, sc * 2.6, col="#7a5a3a") + '</g>')
            o.append(_stinklines(gx, gy - 230 * sc, sc, seed + 3, t, n=3))
            o.append(_flies(gx, gy - 200 * sc, 90 * sc, 60 * sc, 3, sc, seed + 4, t))
        elif name == "cavevisit":
            ph = t * 5
            p = pose(ll=18 * math.sin(ph), rl=-18 * math.sin(ph), lean=4, head=-4)
            face(eyes="open", mouth="smile", brow=-4)
            A["dx"] = sx * (50 * t - 140) * sc
            for j in range(3):
                v = (t * 0.8 + j / 3) % 1.0
                o.append(_c(cx + A["dx"] - sx * (40 + 60 * v) * sc, gy - 250 * sc - 40 * v * sc, (6 + 6 * v) * sc, "#f2a7c8", 1 - v, INK, 1.2 * sc))
            o.append(_spark(cx + A["dx"], gy - 400 * sc, sc * 0.7, seed + 3, t))
            for j, dx in enumerate((300, 420)):
                xx = F(dx)
                if 30 * sc < xx < DW - 30 * sc:
                    pre.append((_man_icon if j else _woman_icon)(xx, gy - 84 * sc, sc * 2.4))
                    if t > 1.0:
                        o.append(_speech(xx, gy - 260 * sc, sc * 0.7, seed + 10 + j, "!"))
        elif name == "showersong":
            p = stand(-6, -10)
            reach(p, 1, 30 + 10 * math.sin(t * 8), -350, lean=-6)
            reach(p, -1, -30, -346, lean=-6)
            face(eyes="closed", mouth="o" if (t % 0.8) < 0.4 else "grin", brow=-8)
            hx_, hy_ = W(0, -300)
            o.append(_shower_head(hx_ + sx * 10 * sc, hy_ - 120 * sc, sc * 1.1, seed + 2, t))
            o.append(_foam(hx_, hy_ - 30 * sc, sc * 0.8, seed + 3, w=40, n=8))
            o.append(_notes(hx_ + sx * 70 * sc, hy_ - 40 * sc, sc, seed + 4, t))
            o.append(_bubbles(hx_, hy_ - 50 * sc, 80, sc, seed + 5, t, n=6))
        else:  # soapthumb
            p = stand(-4, -4)
            reach(p, 1, 60, -300, lean=-4)
            reach(p, -1, -40, -200, lean=-4)
            face(eyes="closed", mouth="grin", brow=-8)
            hx_, hy_ = W(64, -306)
            o.append(_soapbar(hx_, hy_, sc * 0.9, seed + 2))
            bx, by = card_xy(330, -330, 110)
            o.append(_card(bx, by, 110, sc, seed + 3, _ic_mammoth(bx, by, sc * 1.4)))
            o.append(_arrow((bx - 70 * sc, by + 120 * sc), (hx_ + sx * 60 * sc, hy_ + 10 * sc), 4 * sc, seed + 4))

    elif name in ("soapbar", "soapjealous"):
        if name == "soapbar":
            p = stand(-8, -10)
            reach(p, 1, 40, -380, lean=-8)
            face(eyes="wide", mouth="grin", brow=10)
            hx_, hy_ = W(40, -390)
            o.append(_soapbar(hx_, hy_ - 20 * sc, sc * 1.2, seed + 2))
            o.append(_glow(hx_, hy_ - 20 * sc, 90 * sc, 0.4, "#fff3c4"))
            o.append(_spark(hx_ + 60 * sc, hy_ - 70 * sc, sc, seed + 3, t))
            o.append(_bubbles(hx_, hy_ - 50 * sc, 50, sc, seed + 4, t, n=5))
            mud_on(3)
        else:
            p = stand(8, 10)
            reach(p, 1, 30, -160, lean=8)
            reach(p, -1, -30, -160, lean=8)
            face(eyes="squint", mouth="frown", brow=-20, gaze=(3, 1))
            mud_on(5)
            o.append(_flies(W(0, -300)[0], gy - 340 * sc, 90 * sc, 60 * sc, 3, sc, seed + 3, t))
            shx = F(300)
            pre.append(_sheep(shx, gy, sc * 1.3, seed + 4, t, f=f, clean=True))
            o.append(_bubbles(shx, gy - 140 * sc, 70, sc, seed + 5, t, n=6))
            o.append(_soapbar(shx + f * 80 * sc, gy - 20 * sc, sc * 0.6, seed + 6))

    # ============================================================ Babylon
    elif name in ("soapboil", "woolwash"):
        if name == "soapboil":
            p = stand(8, 12)
            st = math.sin(t * 5)
            reach(p, 1, 110 + 10 * st, -200, lean=8)
            face(eyes="open", mouth="o", brow=8, gaze=(3, 3))
            px2 = F(230)
            pre.append(_campfire(px2, gy, sc * 0.8, seed + 2, t))
            pre.append(_pot(px2, gy - 40 * sc, sc * 1.2, seed + 3, fill="#e9dcae"))
            o.append(ink([W(110 + 10 * st, -200), (px2 + 10 * st * sc, gy - 130 * sc)], 6 * sc, seed + 4, amp=0.1, color=WOOD_D))
            o.append(_bubbles(px2, gy - 140 * sc, 30, sc, seed + 5, t, n=6))
            o.append(_steamwisps(px2, gy - 160 * sc, sc * 0.8, seed + 6, t, n=3, w=80))
            if t > 0.6:
                o.append(_icon_card(F(420), max(gy - 470 * sc, 100 * sc + 20), sc * 0.9, seed + 10, lambda x, y, s: blob(circle_pts(x, y, 30 * s, 12, ry=22 * s), 5,
                                                                                                                           "#f6eedb", 0.4, outline=INK, w=2.5 * s)))
            if t > 1.1:
                o.append(_icon_card(F(560), max(gy - 470 * sc, 100 * sc + 20), sc * 0.9, seed + 11, _ic_ash))
        else:
            p = kneel(26, 20)
            rub = math.sin(t * 9)
            reach(p, 1, 110 + 12 * rub, -120, lean=26)
            reach(p, -1, 90 - 12 * rub, -124, lean=26)
            face(eyes="open", mouth="smile", brow=-2, gaze=(3, 3))
            tx_ = F(230)
            pre.append(_tub(tx_, gy, sc * 0.9, seed + 2, liquid="#cfe9f6", t=t))
            o.append(blob(circle_pts(tx_, gy - 90 * sc, 46 * sc, 12, ry=16 * sc), seed + 3, "#ffffff", 1.2, outline=INK, w=2 * sc))
            o.append(_bubbles(tx_, gy - 100 * sc, 70, sc, seed + 4, t, n=7))
            pre.append(_sheep(F(420), gy, sc * 1.1, seed + 5, t, f=f, clean=False))

    # ============================================================ Egypt
    elif name in ("natron", "perfume", "showerslab", "headcone", "conemelt", "baldshave", "coldwash", "shiverbath"):
        hx, hy = W(0, -300)
        if name == "natron":
            rub = math.sin(t * 9)
            p = stand(6, 12)
            reach(p, 1, 30 + 12 * rub, -200 + 20 * rub, lean=6)
            reach(p, -1, 60, -170, lean=6)
            face(eyes="closed", mouth="smile", brow=-4)
            hx_, hy_ = W(30 + 12 * rub, -200 + 20 * rub)
            o.append(blob(circle_pts(hx_, hy_, 14 * sc, 8), seed + 2, NATRON, 0.8, outline=INK, w=2 * sc))
            for j in range(4):
                xx = F(250 + 40 * j)
                pre.append(blob(circle_pts(xx, gy - 14 * sc, 22 * sc, 7, ry=14 * sc), seed + 3 + j, NATRON, 1.0, outline=INK, w=2 * sc))
            o.append(_spark(W(0, -200)[0] + sx * 50 * sc, gy - 260 * sc, sc * 0.7, seed + 9, t))
        elif name == "perfume":
            p = stand(-4, 4)
            reach(p, 1, 60, -250, lean=-4)
            face(eyes="closed", mouth="smile", brow=-6)
            jx, jy = W(64, -256)
            o.append(_flask(jx, jy + 10 * sc, sc * 0.9, seed + 2, col="#e9a0b4"))
            for j in range(3):
                v = (t * 0.7 + j / 3) % 1.0
                pts = [(jx + (10 * k - 40 * v) * sc * -sx, jy - 40 * sc - k * 18 * sc - 40 * v * sc + 6 * math.sin(k + t * 3) * sc) for k in range(5)]
                o.append(ink(pts, 3 * sc, seed + 3 + j, amp=0.3, color="#e07aa0", opacity=1 - v))
            for j in range(2):
                o.append(_heart(hx - sx * (40 + 30 * j) * sc, hy - 80 * sc - j * 30 * sc, sc * 0.5, seed + 8 + j))
        elif name == "showerslab":
            p = stand(-6, -12)
            reach(p, 1, 40, -330, lean=-6)
            reach(p, -1, -40, -330, lean=-6)
            face(eyes="closed", mouth="grin", brow=-8)
            pre.append(rect(cx - 110 * sc, gy - 18 * sc, cx + 110 * sc, gy + 6 * sc, seed + 2, STONE, INK, 3 * sc, 0.3))
            pre.append(_e(cx + sx * 150 * sc, gy, 30 * sc, 8 * sc, "#3a3530", 1.0, INK, 2 * sc))
            jx, jy = hx + sx * 60 * sc, max(hy - 170 * sc, 60 * sc)
            o.append(_flask(jx, jy, sc * 1.4, seed + 3, col=SEA, tilt=-sx * 120))
            for j in range(6):
                v = (t * 2.5 + j / 6) % 1.0
                o.append(_c(jx - sx * 30 * sc + 10 * math.sin(j) * sc, jy + (20 + 260 * v) * sc, 6 * sc, SEA, 0.9))
            for j in range(3):
                v = (t * 1.2 + j / 3) % 1.0
                o.append(_c(cx + sx * (60 + 80 * v) * sc, gy - 4 * sc, 5 * sc, SEA, 1 - v))
        elif name in ("headcone", "conemelt"):
            p = stand(-4, -4)
            reach(p, 1, 40, -170, lean=-4)
            face(eyes="closed" if name == "headcone" else "squint", mouth="smile" if name == "headcone" else "wavy", brow=-6 if name == "headcone" else 18)
            u = _clamp(t / 3.0, 0, 1) if name == "conemelt" else 0.0
            ch = (80 - 40 * u) * sc
            o.append(blob([(hx - 30 * sc, hy - 40 * sc), (hx, hy - 40 * sc - ch), (hx + 30 * sc, hy - 40 * sc)], seed + 2, "#f6eedb", 0.3, outline=INK, w=2.5 * sc))
            o.append(_spark(hx + 40 * sc, hy - 90 * sc, sc * 0.5, seed + 3, t))
            if name == "conemelt":
                for j in range(4):
                    v = (t * 0.8 + j / 4) % 1.0
                    o.append(blob(circle_pts(hx - 30 * sc + j * 20 * sc, hy - 30 * sc + 90 * v * sc, 5 * sc, 8, ry=8 * sc), seed + 4 + j, "#f6eedb", 0.3, outline=INK,
                                  w=1.2 * sc))
                o.append(_sun_icon(F(330), max(gy - 520 * sc, 80 * sc), sc, seed + 9, t))
        elif name == "baldshave":
            p = stand(4, 10)
            reach(p, 1, 30, -350 + 12 * math.sin(t * 9), lean=4)
            face(eyes="open", mouth="flat", brow=6)
            o.append(_razor(hx + sx * 30 * sc, hy - 50 * sc, sc * 1.4, seed + 2))
            for j in range(5):
                v = (t * 1.3 + j / 5) % 1.0
                o.append(ink([(hx - 20 * sc + j * 10 * sc, hy - 30 * sc + 160 * v * sc), (hx - 16 * sc + j * 10 * sc, hy - 22 * sc + 160 * v * sc)], 2.5 * sc,
                             seed + 3 + j, amp=0.1, opacity=1 - v))
            if t > 1.0:
                o.append(_icon_card(F(330), max(gy - 470 * sc, 100 * sc + 20), sc, seed + 10, lambda x, y, s: _louse(x, y, s * 1.6, seed + 11, t),
                                    crossed=t > 1.4))
        elif name == "coldwash":
            p = stand(-4, -8)
            reach(p, 1, 40, -400, lean=-4)
            reach(p, -1, -30, -400, lean=-4)
            face(eyes="squint", mouth="o", brow=24)
            bx_, by_ = W(10, -420)
            o.append(_flask(bx_, by_, sc * 1.3, seed + 2, col=SEA, tilt=-sx * 150))
            for j in range(6):
                v = (t * 2.5 + j / 6) % 1.0
                o.append(_c(bx_ + (j - 3) * 10 * sc, by_ + (30 + 200 * v) * sc, 6 * sc, "#a9d6ee", 0.9))
            for j, (ic, t0) in enumerate((("sun", 0.3), ("sun", 0.7), ("moon", 1.1), ("moon", 1.5))):
                if t > t0:
                    xx = F(250 + 110 * j)
                    xx = min(xx, DW - 60 * sc)
                    yy = max(gy - 500 * sc, 80 * sc)
                    o.append(_sun_icon(xx, yy, sc * 0.7, seed + 10 + j, t) if ic == "sun" else _moon(xx, yy, sc * 0.8, seed + 10 + j, t))
        else:  # shiverbath
            p = stand(6, 12)
            reach(p, 1, 30, -180, lean=6)
            reach(p, -1, -30, -180, lean=6)
            face(eyes="wide", mouth="wavy", brow=26)
            A["dx"] = 3 * math.sin(t * 40) * sc
            o.append(_c(hx, hy, 48 * sc, "#8ac6f0", 0.4))
            o.append(_tag(F(300), max(gy - 470 * sc, 70 * sc), sc * 1.3, seed + 2, "4 x COLD", col="#cfe9f6"))
            o.append(_drops(hx, hy - 50 * sc, sc, seed + 3, t * 3, col="#bfe4ff"))

    # ============================================================ the Great Bath
    elif name in ("pointbath", "brickseal"):
        if name == "pointbath":
            p = stand(-4, -4)
            reach(p, 1, 120, -320, lean=-4)
            face(eyes="wide", mouth="grin", brow=12, gaze=(3, -2))
            o.append(_spark(F(300), gy - 300 * sc, sc, seed + 2, t))
        else:
            p = kneel(26, 20)
            reach(p, 1, 110 + 10 * math.sin(t * 8), -120, lean=26)
            face(eyes="open", mouth="flat", brow=8, gaze=(3, 3))
            bx_ = F(260)
            for r_ in range(3):
                for c_ in range(4 - (r_ % 2)):
                    xx = bx_ + (c_ - 1.5 + 0.5 * (r_ % 2)) * 54 * sc
                    yy = gy - r_ * 28 * sc
                    pre.append(rect(xx - 26 * sc, yy - 26 * sc, xx + 26 * sc, yy, seed + r_ * 10 + c_, BRICK, INK, 2 * sc, 0.2))
            u = _clamp(t / 3.0, 0, 1)
            pre.append(rect(bx_ - 110 * sc, gy - 86 * sc, bx_ - 110 * sc + 220 * u * sc, gy - 80 * sc, seed + 40, "#1d1a18", None, 0, 0.2))
            hx_, hy_ = W(116, -124, A["dy"])
            o.append(ink([(hx_, hy_), (hx_ + sx * 30 * sc, hy_ + 30 * sc)], 6 * sc, seed + 41, amp=0.1, color=WOOD_D))
            o.append(_c(hx_ + sx * 32 * sc, hy_ + 32 * sc, 8 * sc, "#1d1a18"))
            pre.append(_pot(F(420), gy, sc * 0.7, seed + 42, fill="#1d1a18"))

    # ============================================================ Greece and Rome
    elif name in ("athleterun", "oilrub", "oilshine", "strigil", "googoo", "goosell", "facecream", "eww", "earscover", "armpitpluck", "coinsmell", "coinsniff",
                  "whiteteeth", "soapgaul", "redhair"):
        hx, hy = W(0, -300)
        if name == "athleterun":
            ph = t * 9
            p = pose(ll=34 * math.sin(ph), rl=-34 * math.sin(ph), la=40 * math.sin(ph), ra=-40 * math.sin(ph), lean=14, head=0)
            face(eyes="squint", mouth="o", brow=-10)
            A["dy"] = -8 * abs(math.sin(ph)) * sc
            o.append(_drops(hx, hy - 20 * sc, sc * 1.2, seed + 2, t * 3))
            o.append(_drops(W(0, -200)[0], gy - 200 * sc, sc, seed + 3, t * 3 + 0.5))
            o.append(_dirt(cx - sx * 40 * sc, gy - 4 * sc, sc, seed + 4, t))
        elif name in ("oilrub", "oilshine"):
            p = stand(6, 10)
            rub = math.sin(t * 8)
            if name == "oilrub":
                reach(p, 1, 40, -260, lean=6)
                reach(p, -1, 20 + 10 * rub, -190 + 20 * rub, lean=6)
                face(eyes="closed", mouth="smile", brow=-4)
                fx, fy = W(44, -266)
                o.append(_flask(fx, fy, sc * 0.8, seed + 2, tilt=sx * 110))
                v = (t * 1.5) % 1.0
                o.append(_c(fx + sx * 30 * sc, fy + 10 * sc + 60 * v * sc, 5 * sc, OIL, 1 - v))
            else:
                reach(p, 1, 40, -170, lean=6)
                reach(p, -1, -40, -170, lean=6)
                face(eyes="open", mouth="smile", brow=-4)
            u = _clamp(t / 2.5, 0.2, 1)
            o.append(_glow(W(0, -220)[0], gy - 220 * sc, 110 * sc, 0.35 * u, OIL))
            o.append(_spark(W(30, -240)[0], gy - 250 * sc, sc * 0.6, seed + 3, t))
            if name == "oilshine":
                r = random.Random(seed)
                for j in range(8):
                    o.append(_c(W(r.uniform(-30, 30), r.uniform(-280, -110))[0], gy + r.uniform(-280, -110) * sc, 4 * sc, MUD_D))
        elif name == "strigil":
            p = stand(6, 14)
            sw = math.sin(t * 5)
            reach(p, 1, 30, -260 + 50 * sw, lean=6)
            face(eyes="open", mouth="flat", brow=6, gaze=(3, 3))
            hx_, hy_ = W(30, -260 + 50 * sw)
            o.append(_strigil(hx_, hy_, sc * 0.9, seed + 2, rot=sx * 120, goo=True))
            o.append(_glow(W(0, -220)[0], gy - 220 * sc, 100 * sc, 0.25, OIL))
            for j in range(3):
                v = (t * 1.2 + j / 3) % 1.0
                o.append(_c(hx_ + sx * 20 * sc, hy_ + 30 * sc + 120 * v * sc, 6 * sc, "#8f8a7a", 1 - v))
        elif name == "googoo":
            p = stand(-6, -2)
            reach(p, 1, 60, -360, lean=-6)
            face(eyes="squint", mouth="wavy", brow=20)
            hx_, hy_ = W(60, -360)
            o.append(_strigil(hx_, hy_, sc * 1.1, seed + 2, rot=0, goo=True))
            o.append(_stinklines(hx_ + sx * 40 * sc, hy_ - 90 * sc, sc * 0.6, seed + 3, t, n=2))
        elif name == "goosell":
            p = stand(-4, 0)
            reach(p, 1, 80, -250, lean=-4)
            reach(p, -1, 50, -246, lean=-4)
            face(eyes="squint", mouth="grin", brow=-10)
            jx, jy = W(84, -250)
            o.append(_pot(jx, jy + 30 * sc, sc * 0.6, seed + 2, col="#c9783e", fill="#8f8a7a"))
            o.append(_tag(F(300), max(gy - 470 * sc, 70 * sc), sc * 0.9, seed + 3, "CHAMPION SWEAT"))
            for j in range(3):
                v = (t * 1.0 + j / 3) % 1.0
                o.append(_coin(F(260 + 40 * j), gy - 60 * sc - 200 * v * sc, sc * 0.8, seed + 4 + j))
        elif name == "facecream":
            p = stand(-2, 4)
            rub = math.sin(t * 8)
            reach(p, 1, 20 + 8 * rub, -300 + 10 * rub, lean=-2)
            reach(p, -1, 60, -200, lean=-2)
            face(eyes="closed", mouth="smile", brow=-4)
            jx, jy = W(60, -200)
            o.append(_pot(jx, jy + 30 * sc, sc * 0.5, seed + 2, col=GOLD, fill="#8f8a7a"))
            o.append(_c(hx - 16 * sc, hy + 6 * sc, 12 * sc, "#8f8a7a", 0.8))
            o.append(_c(hx + 16 * sc, hy + 6 * sc, 12 * sc, "#8f8a7a", 0.8))
            o.append(_speech(W(70, -400)[0], gy - 420 * sc, sc * 0.9, seed + 3, "?"))
        elif name == "eww":
            p = stand(-14, -10)
            reach(p, 1, 14, -296, lean=-14)
            reach(p, -1, -60, -260, lean=-14)
            face(eyes="squint", mouth="wavy", brow=26)
            A["dy"] = 110 * sc * k
            o.append(_c(hx, hy + A["dy"], 46 * sc, STINK, 0.35))
            o.append(_bathwater(0, DW, gy - 110 * sc, sc, seed + 2, t, dirty=True))
            o.append(_flies(cx, gy - 200 * sc, 140 * sc, 60 * sc, 3, sc, seed + 3, t))
        elif name == "earscover":
            p = stand(4, 10)
            reach(p, 1, 40, -300, lean=4)
            reach(p, -1, -40, -300, lean=4)
            face(eyes="squint", mouth="frown", brow=22)
            A["dx"] = 2 * math.sin(t * 30) * sc
            for j in range(3):
                v = (t * 1.5 + j / 3) % 1.0
                for d in (-1, 1):
                    xx = hx + d * (70 + 60 * v) * sc
                    o.append(ink([(xx, hy - 30 * sc), (xx + d * 10 * sc, hy), (xx, hy + 30 * sc)], 3 * sc, seed + 2 + j + d, amp=0.2, opacity=1 - v))
            o.append(text(F(330), max(gy - 470 * sc, 80 * sc), "!!!", int(60 * sc), RED))
        elif name == "armpitpluck":
            p = stand(-10, -6)
            reach(p, -1, -60, -400, lean=-10)
            reach(p, 1, 40, -170, lean=-10)
            yell = (t % 1.0) < 0.6
            face(eyes="squint" if yell else "wide", mouth="o", brow=26)
            A["dx"] = 2 * math.sin(t * 30) * sc
            ax_, ay_ = W(-34, -230)
            tw = 10 * math.sin(t * 6)
            o.append(ink([(ax_ - sx * 10 * sc, ay_), (ax_ - sx * (70 + tw) * sc, ay_ - 30 * sc)], 4 * sc, seed + 2, amp=0.05, color="#9aa0a8"))
            o.append(ink([(ax_ - sx * 10 * sc, ay_ + 6 * sc), (ax_ - sx * (70 + tw) * sc, ay_ - 20 * sc)], 4 * sc, seed + 3, amp=0.05, color="#9aa0a8"))
            if yell:
                o.append(text(W(80, -420)[0], gy - 420 * sc, "AAAH!", int(40 * sc), RED))
                o.append(_stars(hx, hy - 70 * sc, sc * 0.6, seed + 4, t, n=3))
        elif name in ("coinsmell", "coinsniff"):
            p = stand(-4, 4)
            reach(p, 1, 40 if name == "coinsniff" else 70, -300 if name == "coinsniff" else -280, lean=-4)
            face(eyes="closed" if name == "coinsniff" else "squint", mouth="smile" if name == "coinsniff" else "grin", brow=-6)
            cx_, cy_ = W(40 if name == "coinsniff" else 74, -306 if name == "coinsniff" else -290)
            o.append(_coin(cx_, cy_, sc, seed + 2))
            o.append(_spark(cx_ + 30 * sc, cy_ - 30 * sc, sc * 0.6, seed + 3, t))
            o.append(_laurel_mini(hx, hy - 40 * sc, sc, seed + 4))
            if name == "coinsmell":
                pre.append(_pot(F(260), gy, sc, seed + 5, col="#c9783e", fill=PEE))
                o.append(_stinklines(F(260), gy - 110 * sc, sc * 0.7, seed + 6, t, n=2))
                o.append(_tag(F(260), gy - 260 * sc, sc * 0.8, seed + 7, "PEE TAX"))
        elif name == "whiteteeth":
            p = stand(-6, -8)
            reach(p, 1, 60, -300, lean=-6)
            face(eyes="closed", mouth="grin", brow=-10)
            o.append(blob(circle_pts(hx + sx * 6 * sc, hy + 20 * sc, 18 * sc, 10, ry=7 * sc), seed + 2, "#ffffff", 0.2, outline=INK, w=1.5 * sc))
            o.append(_spark(hx + sx * 30 * sc, hy + 10 * sc, sc * 0.7, seed + 3, t))
            jx, jy = W(64, -300)
            o.append(_pot(jx, jy + 30 * sc, sc * 0.45, seed + 4, col="#c9783e", fill=PEE))
        elif name == "soapgaul":
            p = stand(0, 6)
            reach(p, 1, 110, -260, lean=0)
            face(eyes="open", mouth="o", brow=10)
            bx, by = card_xy(330, -340, 120)
            inner = _c(bx, by, 40 * sc, "#f3d9bf", 1.0, INK, 3 * sc) + _redhair_cap(bx, by - 10 * sc, sc, seed + 3)
            inner += _c(bx - 12 * sc, by + 6 * sc, 3 * sc, INK) + _c(bx + 12 * sc, by + 6 * sc, 3 * sc, INK)
            inner += ink([(bx - 26 * sc, by + 28 * sc), (bx, by + 40 * sc), (bx + 26 * sc, by + 28 * sc)], 8 * sc, seed + 4, amp=0.3, color="#d9502a")
            o.append(_card(bx, by, 120, sc, seed + 2, inner))
            o.append(_soapbar(bx + 90 * sc, by + 100 * sc, sc * 0.7, seed + 5))
            o.append(_tag(bx, by - 150 * sc, sc * 0.8, seed + 6, "GAULS"))
        else:  # redhair
            p = stand(-4, -6)
            reach(p, 1, 30, -350 + 10 * math.sin(t * 8), lean=-4)
            reach(p, -1, -30, -350, lean=-4)
            face(eyes="closed", mouth="grin", brow=-6)
            u = _clamp(t / 2.0, 0, 1)
            o.append('<g opacity="%.2f">' % (0.3 + 0.7 * u) + _redhair_cap(hx, hy - 20 * sc, sc * 1.1, seed + 2) + '</g>')
            o.append(_foam(hx, hy - 50 * sc, sc * 0.6, seed + 3, w=40, n=5))
            o.append(_spark(hx + 50 * sc, hy - 70 * sc, sc * 0.6, seed + 4, t))

    # ============================================================ the Roman baths
    elif name in ("bathwave", "bathday", "bathcrowd", "dirtywater", "hypocaust", "bathban", "bathclosed"):
        hx, hy = W(0, -300)
        if name in ("bathwave", "bathcrowd", "dirtywater"):
            p = stand(-4, -6)
            reach(p, 1, 60, -360 + 20 * math.sin(t * 6), lean=-4)
            face(eyes="closed" if name != "dirtywater" else "squint", mouth="grin" if name != "dirtywater" else "wavy", brow=-8 if name != "dirtywater" else 20)
            A["dy"] = 110 * sc * k
            if name == "bathcrowd":
                r = random.Random(seed)
                for j in range(14):
                    xx = r.uniform(40, DW - 40)
                    if abs(xx - cx) > 70 * sc and t > j * 0.12:
                        pre.append(_c(xx, gy - 140 * sc - r.uniform(0, 60) * sc, 26 * sc, "#f3d9bf", 1.0, INK, 2.5 * sc))
            o.append(_bathwater(0, DW, gy - 110 * sc, sc, seed + 2, t, dirty=(name == "dirtywater")))
            o.append(_steamwisps(cx, gy - 120 * sc, sc, seed + 3, t, n=4, w=500))
            if name == "dirtywater":
                o.append(_flies(cx, gy - 200 * sc, 160 * sc, 60 * sc, 3, sc, seed + 4, t))
                o.append(_stinklines(F(200), gy - 160 * sc, sc * 0.8, seed + 5, t, n=3))
        elif name == "bathday":
            p = stand(-4, -4)
            reach(p, 1, 110, -320, lean=-4)
            face(eyes="closed", mouth="grin", brow=-8)
            def _ic_hot(x, y, s):
                return _ic_fire(x, y, s)
            def _ic_cold(x, y, s):
                o_ = []
                for a in range(3):
                    ang = a * math.pi / 3
                    o_.append(ink([(x - math.cos(ang) * 30 * s, y - math.sin(ang) * 30 * s), (x + math.cos(ang) * 30 * s, y + math.sin(ang) * 30 * s)], 5 * s, 40 + a,
                                  amp=0.05, color="#6fb3d6"))
                return "".join(o_)
            def _ic_snack(x, y, s):
                return (ink([(x - 30 * s, y + 10 * s), (x + 30 * s, y - 10 * s)], 18 * s, 50, amp=0.1, color=INK)
                        + ink([(x - 30 * s, y + 10 * s), (x + 30 * s, y - 10 * s)], 13 * s, 51, amp=0.1, color="#b8522c"))
            _icon_row(o, F, gy, sc, DW, seed, (_ic_hot, _ic_water, _ic_cold, _ic_hand_plain, _ic_snack), t, t0=0.1, dt=0.4, x0=-30, step=130)
        elif name == "hypocaust":
            p = stand(0, 8)
            reach(p, 1, 110, -260, lean=0)
            face(eyes="open", mouth="o", brow=12)
            bx, by = card_xy(330, -330, 140)
            inner = rect(bx - 120 * sc, by - 30 * sc, bx + 120 * sc, by - 10 * sc, seed + 3, STONE, INK, 3 * sc, 0.3)
            for j in range(5):
                xx = bx - 100 * sc + j * 50 * sc
                inner += rect(xx - 10 * sc, by - 10 * sc, xx + 10 * sc, by + 70 * sc, seed + 4 + j, BRICK, INK, 2 * sc, 0.2)
            for j in range(4):
                xx = bx - 75 * sc + j * 50 * sc
                inner += _ic_fire(xx, by + 50 * sc - 4 * math.sin(t * 8 + j) * sc, sc * 0.6)
            inner += _steamwisps(bx, by - 40 * sc, sc * 0.7, seed + 10, t, n=3, w=150)
            o.append(_card(bx, by, 140, sc, seed + 2, inner))
        elif name == "bathban":
            p = stand(0, 4)
            reach(p, 1, 110, -300, lean=0)
            face(eyes="squint", mouth="flat", brow=-10)
            bx, by = card_xy(330, -330, 110)
            inner = _man_icon(bx - 36 * sc, by + 10 * sc, sc * 1.6) + _woman_icon(bx + 36 * sc, by + 10 * sc, sc * 1.6)
            o.append(_card(bx, by, 110, sc, seed + 2, inner))
            if t > 1.0:
                o.append(_X((bx - 80 * sc, by - 80 * sc), (bx + 80 * sc, by + 80 * sc), sc, seed + 3))
        else:  # bathclosed
            p = stand(10, 10)
            reach(p, 1, 110, -260 + 10 * math.sin(t * 10), lean=10)
            face(eyes="open", mouth="frown", brow=14)
            sx0 = F(300)
            pre.append(rect(sx0 - 140 * sc, gy - 300 * sc, sx0 + 140 * sc, gy - 220 * sc, seed + 2, WOOD, INK, 3 * sc, 0.3))
            pre.append(ink([(sx0 - 120 * sc, gy - 220 * sc), (sx0 - 120 * sc, gy)], 8 * sc, seed + 3, amp=0.1, color=WOOD_D))
            pre.append(ink([(sx0 + 120 * sc, gy - 220 * sc), (sx0 + 120 * sc, gy)], 8 * sc, seed + 4, amp=0.1, color=WOOD_D))
            o.append(text(sx0, gy - 248 * sc, "CLOSED", int(40 * sc), INK))
            for j in range(2):
                o.append(ink([(sx0 - 130 * sc, gy - 170 * sc + j * 70 * sc), (sx0 + 130 * sc, gy - 150 * sc + j * 70 * sc)], 14 * sc, seed + 5 + j, amp=0.1, color=WOOD_D))

    # ============================================================ urine laundry
    elif name in ("peepot", "peecollect", "stomp"):
        if name == "peepot":
            p = stand(-10, -4)
            reach(p, 1, 110, -230, lean=-10)
            face(eyes="squint", mouth="wavy", brow=20)
            px2 = F(250)
            pre.append(_pot(px2, gy, sc * 1.4, seed + 2, fill=PEE))
            o.append(_stinklines(px2, gy - 130 * sc, sc, seed + 3, t, n=3, col="#d9c23a"))
            o.append(_flies(px2, gy - 180 * sc, 70 * sc, 40 * sc, 3, sc, seed + 4, t))
        elif name == "peecollect":
            p = stand(14, 16)
            reach(p, 1, 90, -170, lean=14)
            face(eyes="squint", mouth="flat", brow=10, gaze=(3, 3))
            for j in range(3):
                pre.append(_pot(F(200 + 120 * j), gy, sc * (1.1 - 0.15 * j), seed + 2 + j, fill=PEE))
            hx_, hy_ = W(96, -176)
            o.append(_flask(hx_, hy_, sc * 0.8, seed + 6, col=PEE, tilt=sx * 120))
            v = (t * 2) % 1.0
            o.append(_c(hx_ + sx * 30 * sc, hy_ + 20 * sc + 60 * v * sc, 5 * sc, PEE, 1 - v))
            o.append(_stinklines(F(320), gy - 130 * sc, sc * 0.8, seed + 7, t, n=2, col="#d9c23a"))
        else:  # stomp
            ph = t * 7
            p = pose(ll=30 * max(0, math.sin(ph)), lk=-50 * max(0, math.sin(ph)), rl=-30 * max(0, -math.sin(ph)), rk=-50 * max(0, -math.sin(ph)), lean=0, head=-4)
            reach(p, 1, 60, -300, lean=0)
            reach(p, -1, -60, -300, lean=0)
            face(eyes="squint", mouth="wavy", brow=16)
            A["dy"] = -40 * sc * k
            tx_ = cx
            pre.append(_tub(tx_, gy + 30 * sc, sc * 1.2, seed + 2, liquid=PEE, t=t))
            o.append(blob(circle_pts(tx_ + 40 * sc, gy - 76 * sc, 40 * sc, 10, ry=12 * sc), seed + 3, "#d9c8a6", 0.6, outline=INK, w=2 * sc))
            o.append(_stinklines(tx_ - 60 * sc, gy - 200 * sc, sc * 0.8, seed + 4, t, n=2, col="#d9c23a"))

    else:
        A["face"] = dict(eyes="open", mouth="smile", brow=0)

    if p is not None:
        A["pose"] = mix_pose(base, p, k)
    if shift:
        A["dx"] = A.get("dx", 0.0) + shift
    return _finish(A, pre, o)


def _sun_icon(x, y, s, seed, t):
    o = []
    for j in range(8):
        a = j * math.pi / 4 + t * 0.5
        o.append(ink([(x + math.cos(a) * 36 * s, y + math.sin(a) * 36 * s), (x + math.cos(a) * 52 * s, y + math.sin(a) * 52 * s)], 4 * s, seed + j, amp=0.1,
                     color="#f0a83a"))
    o.append(_c(x, y, 28 * s, "#ffd24a", 1.0, INK, 2.5 * s))
    return "".join(o)


def _ic_fire(x, y, s):
    return (blob([(x - 26 * s, y + 30 * s), (x - 20 * s, y - 6 * s), (x, y - 40 * s), (x + 20 * s, y - 6 * s), (x + 26 * s, y + 30 * s)], 9, "#f08a2a", 0.4,
                 outline=INK, w=2.5 * s)
            + blob([(x - 12 * s, y + 30 * s), (x, y), (x + 12 * s, y + 30 * s)], 10, "#ffd24a", 0.2))


def _ic_hand_plain(x, y, s):
    o = [blob(circle_pts(x, y + 10 * s, 22 * s, 12, ry=26 * s), 15, "#f3d9bf", 0.3, outline=INK, w=2.5 * s)]
    for j in range(4):
        xx = x - 15 * s + j * 10 * s
        o.append(ink([(xx, y - 6 * s), (xx, y - 34 * s + (j == 0) * 8 * s)], 8 * s, 16 + j, amp=0.1, color=INK))
        o.append(ink([(xx, y - 6 * s), (xx, y - 34 * s + (j == 0) * 8 * s)], 5 * s, 20 + j, amp=0.1, color="#f3d9bf"))
    return "".join(o)


def _laurel_mini(x, y, s, seed):
    o = []
    for d in (-1, 1):
        for j in range(4):
            a = math.pi * (0.9 + 0.13 * j) if d < 0 else math.pi * (0.1 - 0.13 * j)
            lx, ly = x + math.cos(a) * 40 * s, y - math.sin(a) * 18 * s
            o.append(blob(circle_pts(lx, ly, 9 * s, 8, ry=5 * s), seed + j + 5 * d, "#6fae4a", 0.2, outline=INK, w=1.2 * s))
    return "".join(o)
