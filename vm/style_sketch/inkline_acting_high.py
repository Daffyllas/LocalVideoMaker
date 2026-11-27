# -*- coding: utf-8 -*-
"""Acting for "When Did Humans First Get High?" (documentary storyteller cut): the
13,000-year-old beer in Raqefet cave, reindeer and fly agaric, poppy-munching wallabies,
the vine-chewing jaguar, pufferfish dolphins, the elephant myth, palm-wine chimps,
Siegel's fourth drive, the drunken-monkey fruit, the evidence problem (rotting, the
flower burial and the rodents, the iceberg), opium poppies in grass bags, peyote
buttons, the cannabis braziers and harps, the Menorca hair tubes, mushroom stones,
the fox-snout bag and ayahuasca, shamans and visions, Jiahu and beer-before-bread,
Ninkasi, the doubtful joy plant, the blue lily, Eleusis and the kykeon, ergot, the
stoned ape, neurons, and the first sip.

Same contract as inkline_acting.action(). Pure functions of time and seed.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, RED, pose, mix_pose, ease, text
from inkline_acting import _base, _ramp, _clamp, reach
from inkline_acting_pleasure import (_W, _hearts, _heart, _bone, _stars, _drops, _sit, _bowl, BONE, BONE_D, WOOD, WOOD_D, WATER, GOLD)
from inkline_acting_afterdeath import _c, _e, _bubble, _arrow, _glow
from inkline_acting_pleasure2 import (_X, _spark, _puffs, _dirt, _magnifier, _scroll, _speech, _finish, _jar, _bubbles, STONE, STONE_D)
from inkline_acting_sleep import (_campfire, _tick, _snap, _moon, _cat)
from inkline_acting_injury import _icon_card, _onscreen_xy, _kneel, _chimp, _skull, _ic_phone
from inkline_acting_toilet import _pot
from inkline_acting_jealous import (_water, _splash, _man_icon, _woman_icon, _cloud, _helix, _brainpic, _screen, _monster, _bigheart)
from inkline_acting_pets import (_kitty, _tag, _card, _human_skel, _animal_skel, _pit, _snowfall, _sprout)
from inkline_acting_clean import _elephant, _bigsmoke, _stinklines, _sun_icon, _ic_fire

RED_CAP, WHITE = "#d9372c", "#fffaf0"
PSILO, PSILO_D = "#b58a5a", "#7a5a38"
POPPY, POPPY_D = "#e0563f", "#a8382a"
POD = "#9fbf7a"
LILY, LILY_D = "#6f8fd9", "#3f5aa8"
REIN, REIN_D = "#9a7a5a", "#5e4630"
WALL, WALL_D = "#a8927a", "#6e5c48"
DOLPH, DOLPH_D = "#8aa6bf", "#5a7690"
PUFF, PUFF_D = "#e9c96a", "#a8882a"
SEA, SEA_D = "#5fa6cf", "#3a7ca8"
VINE, VINE_D = "#6a8a3a", "#3f5a22"
LEAF, LEAF_D = "#6fae4a", "#3f7a2a"
BEER = "#d9a63a"
BRAZ = "#7a5a3a"
ERGOT = "#3a2a3e"
HAIR = "#4a3220"
CACT, CACT_D = "#7fae7a", "#4a7a4a"
SPIRIT = "#c9e4ff"
VISION = ("#e0563f", "#f0c14a", "#6fae4a", "#5fa6cf", "#8c6bd6")


# ------------------------------------------------------------------ plants and mushrooms
def _mushroom(x, gy, s, seed, kind="fly", t=0.0, wob=0.0):
    """A mushroom standing on gy: kind 'fly' (red with white spots) or 'psilo' (small brown cone)."""
    o = []
    if kind == "fly":
        o.append(blob([(x - 12 * s, gy), (x - 10 * s, gy - 60 * s), (x + 10 * s, gy - 60 * s), (x + 12 * s, gy)], seed, WHITE, 0.3, outline=INK, w=2.5 * s))
        cx_, cy_ = x + wob * s, gy - 66 * s
        o.append(blob([(cx_ - 48 * s, cy_ + 8 * s), (cx_ - 40 * s, cy_ - 24 * s), (cx_, cy_ - 38 * s), (cx_ + 40 * s, cy_ - 24 * s), (cx_ + 48 * s, cy_ + 8 * s)],
                      seed + 1, RED_CAP, 0.4, outline=INK, w=3 * s))
        r = random.Random(seed)
        for j in range(5):
            o.append(_c(cx_ + r.uniform(-32, 32) * s, cy_ - r.uniform(2, 26) * s, r.uniform(4, 7) * s, WHITE, 1.0))
    else:
        o.append(ink([(x, gy), (x + 3 * s, gy - 50 * s)], 5 * s, seed, amp=0.3, color="#efe4cc"))
        cx_, cy_ = x + 3 * s + wob * s, gy - 52 * s
        o.append(blob([(cx_ - 20 * s, cy_ + 4 * s), (cx_ - 6 * s, cy_ - 24 * s), (cx_, cy_ - 28 * s), (cx_ + 6 * s, cy_ - 24 * s), (cx_ + 20 * s, cy_ + 4 * s)],
                      seed + 1, PSILO, 0.3, outline=INK, w=2.2 * s))
        o.append(_c(cx_, cy_ - 22 * s, 3 * s, "#e9c49a"))
    return "".join(o)


def _poppy(x, gy, s, seed, t=0.0, pod=False, h=110):
    o = [ink([(x, gy), (x + 6 * math.sin(t * 2 + seed) * s, gy - h * s)], 3.5 * s, seed, amp=0.3, color=LEAF_D)]
    hx, hy = x + 6 * math.sin(t * 2 + seed) * s, gy - h * s
    if pod:
        o.append(blob(circle_pts(hx, hy, 14 * s, 12, ry=16 * s), seed + 1, POD, 0.3, outline=INK, w=2 * s))
        o.append(blob([(hx - 12 * s, hy - 14 * s), (hx, hy - 22 * s), (hx + 12 * s, hy - 14 * s)], seed + 2, "#7a9a5a", 0.2, outline=INK, w=1.5 * s))
    else:
        for j in range(4):
            a = j * math.pi / 2 + 0.4
            o.append(blob(circle_pts(hx + math.cos(a) * 12 * s, hy + math.sin(a) * 10 * s, 13 * s, 10), seed + 3 + j, POPPY, 0.4, outline=INK, w=1.8 * s))
        o.append(_c(hx, hy, 6 * s, "#2a2228"))
    o.append(blob([(x, gy - 30 * s), (x - 22 * s, gy - 46 * s), (x - 6 * s, gy - 24 * s)], seed + 9, LEAF, 0.2, outline=INK, w=1.4 * s))
    return "".join(o)


def _poppyfield(x0, x1, gy, s, seed, t, n=8, pod=False):
    r = random.Random(seed)
    o = []
    for j in range(n):
        xx = x0 + (x1 - x0) * (j + 0.5) / n + r.uniform(-12, 12) * s
        o.append(_poppy(xx, gy + r.uniform(-6, 6) * s, s * r.uniform(0.8, 1.1), seed + 10 * j, t, pod=pod, h=r.uniform(90, 130)))
    return "".join(o)


def _vine(x0, y0, x1, y1, s, seed, t=0.0, leaves=6):
    pts = []
    for j in range(9):
        u = j / 8.0
        pts.append((x0 + (x1 - x0) * u + 14 * math.sin(u * 7 + seed) * s, y0 + (y1 - y0) * u + 10 * math.cos(u * 5 + seed) * s))
    o = [ink(pts, 8 * s, seed, amp=0.2, color=VINE_D), ink(pts, 5 * s, seed + 1, amp=0.2, color=VINE)]
    for j in range(leaves):
        px, py = pts[1 + j % 8]
        d = 1 if j % 2 else -1
        o.append(blob([(px, py), (px + d * 22 * s, py - 14 * s), (px + d * 8 * s, py + 12 * s)], seed + 3 + j, LEAF, 0.2, outline=INK, w=1.5 * s))
    return "".join(o)


def _leafbig(x, y, s, seed, col="#4f8f3a", rot=0.0):
    return ('<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)
            + blob([(x - 40 * s, y), (x - 10 * s, y - 24 * s), (x + 40 * s, y - 6 * s), (x + 10 * s, y + 20 * s)], seed, col, 0.3, outline=INK, w=2.5 * s)
            + ink([(x - 36 * s, y), (x + 36 * s, y - 4 * s)], 2 * s, seed + 1, amp=0.1, color="#2f5a22") + '</g>')


def _cactus(x, gy, s, seed, n=3):
    o = []
    for j in range(n):
        xx = x + (j - (n - 1) / 2) * 50 * s
        o.append(blob(circle_pts(xx, gy - 18 * s, 26 * s, 12, ry=20 * s), seed + j, CACT, 0.4, outline=INK, w=2.5 * s))
        for k in range(4):
            a = k * math.pi / 2
            o.append(_c(xx + math.cos(a) * 12 * s, gy - 22 * s + math.sin(a) * 8 * s, 2.5 * s, "#f6f1e6"))
        o.append(_c(xx, gy - 30 * s, 6 * s, "#f2a7c8", 1.0, INK, 1.2 * s))
    return "".join(o)


def _lotus(x, y, s, seed, t=0.0):
    o = []
    for j in range(5):
        a = math.pi + (j + 0.5) * math.pi / 5
        tx, ty = x + math.cos(a) * 40 * s, y + math.sin(a) * 40 * s
        o.append(blob([(x - 8 * s, y), (tx, ty), (x + 8 * s, y)], seed + j, LILY, 0.2, outline=INK, w=2 * s))
    o.append(_c(x, y - 4 * s, 7 * s, "#f0c14a", 1.0, INK, 1.4 * s))
    o.append(ink([(x, y + 2 * s), (x - 4 * s, y + 60 * s)], 3 * s, seed + 9, amp=0.2, color=LEAF_D))
    return "".join(o)


def _ergotgrain(x, y, s, seed):
    o = [ink([(x, y + 80 * s), (x, y - 40 * s)], 3 * s, seed, amp=0.2, color="#b8a04a")]
    for j in range(6):
        for d in (-1, 1):
            yy = y - 30 * s + j * 16 * s
            o.append(blob(circle_pts(x + d * 10 * s, yy, 7 * s, 8, ry=10 * s), seed + j * 2 + d, "#e9c46a", 0.3, outline=INK, w=1.4 * s))
    for j, (dx, dy) in enumerate(((-12, -6), (12, 26))):
        o.append(blob([(x + dx * s - 4 * s, y + dy * s + 8 * s), (x + dx * s, y + dy * s - 26 * s), (x + dx * s + 5 * s, y + dy * s + 8 * s)], seed + 30 + j, ERGOT,
                      0.2, outline=INK, w=1.4 * s))
    return "".join(o)


# ------------------------------------------------------------------ animals
def _reindeer(x, gy, s, seed, t, f=1, wobble=0.0, eat=False, spin=0.0):
    o = []
    ph = t * 7 * (1 if wobble else 0)
    by = gy - 90 * s
    for j, lx in enumerate((-50, -30, 34, 54)):
        a = 0.4 * math.sin(ph + j * 1.6) * wobble
        o.append(ink([(x + f * lx * s, by + 16 * s), (x + f * (lx + 24 * math.sin(a)) * s, gy)], 8 * s, seed + j, amp=0.2, color=REIN_D))
    tilt = 10 * math.sin(t * 4) * wobble
    o.append('<g transform="rotate(%.1f %.1f %.1f)">' % (tilt, x, by))
    o.append(blob(circle_pts(x, by, 76 * s, 16, ry=36 * s), seed + 5, REIN, 0.6, outline=INK, w=3 * s))
    o.append(blob(circle_pts(x + f * 30 * s, by + 10 * s, 30 * s, 10, ry=18 * s), seed + 6, "#efe4cc", 0.3))
    nx, ny = x + f * 70 * s, by - 30 * s
    hx, hy = x + f * 100 * s, (by + 40 * s) if eat else (by - 70 * s)
    o.append(ink([(nx, ny), (hx, hy)], 24 * s, seed + 7, amp=0.1, color=INK))
    o.append(ink([(nx, ny), (hx, hy)], 18 * s, seed + 8, amp=0.1, color=REIN))
    o.append(blob(circle_pts(hx + f * 10 * s, hy, 28 * s, 12, ry=18 * s), seed + 9, REIN, 0.3, outline=INK, w=2.5 * s))
    o.append(_c(hx + f * 34 * s, hy + 2 * s, 5 * s, INK))
    if wobble:
        for d in (-1, 1):
            o.append(ink([(hx + f * 4 * s + d * 4 * s, hy - 10 * s), (hx + f * 10 * s + d * 4 * s, hy - 4 * s)], 2 * s, seed + 10 + d, amp=0.3))
    else:
        o.append(_c(hx + f * 8 * s, hy - 6 * s, 3.5 * s, INK))
    if not eat:
        for d in (-1, 1):
            b0 = (hx - f * 4 * s + d * 8 * s, hy - 16 * s)
            o.append(ink([b0, (b0[0] - f * 10 * s + d * 14 * s, b0[1] - 50 * s), (b0[0] - f * 30 * s + d * 26 * s, b0[1] - 70 * s)], 5 * s, seed + 12 + d, amp=0.2,
                         color="#6e5634"))
            o.append(ink([(b0[0] - f * 6 * s + d * 10 * s, b0[1] - 34 * s), (b0[0] + f * 14 * s + d * 18 * s, b0[1] - 52 * s)], 4 * s, seed + 14 + d, amp=0.2,
                         color="#6e5634"))
    o.append('</g>')
    return "".join(o)


def _wallaby(x, gy, s, seed, t, f=1, hop=0.0, eat=False):
    up = hop * abs(math.sin(t * 6)) * 40 * s
    by = gy - 70 * s - up
    o = [blob([(x - f * 60 * s, gy - 10 * s - up), (x - f * 110 * s, gy - 6 * s - up), (x - f * 40 * s, gy - 30 * s - up)], seed, WALL_D, 0.3, outline=INK, w=2 * s),
         blob(circle_pts(x, by, 40 * s, 14, ry=56 * s), seed + 1, WALL, 0.5, outline=INK, w=3 * s),
         blob(circle_pts(x + f * 4 * s, gy - 14 * s - up, 34 * s, 10, ry=14 * s), seed + 2, WALL_D, 0.3, outline=INK, w=2.5 * s)]
    hx, hy = x + f * 26 * s, by - 60 * s + (40 * s if eat else 0)
    o.append(blob(circle_pts(hx, hy, 22 * s, 12, ry=18 * s), seed + 3, WALL, 0.3, outline=INK, w=2.5 * s))
    for d in (-1, 1):
        o.append(blob([(hx - f * 6 * s + d * 6 * s, hy - 12 * s), (hx - f * 10 * s + d * 8 * s, hy - 44 * s), (hx - f * 2 * s + d * 12 * s, hy - 12 * s)], seed + 4 + d,
                      WALL, 0.2, outline=INK, w=2 * s))
    o.append(_c(hx + f * 22 * s, hy + 2 * s, 4 * s, INK))
    if hop:
        for d in (-1, 1):
            o.append(ink([(hx + f * 6 * s + d * 3 * s, hy - 6 * s), (hx + f * 12 * s + d * 3 * s, hy)], 2 * s, seed + 8 + d, amp=0.2))
    else:
        o.append(_c(hx + f * 8 * s, hy - 4 * s, 3 * s, INK))
    o.append(ink([(x + f * 24 * s, by - 10 * s), (x + f * 40 * s, by + 14 * s)], 5 * s, seed + 9, amp=0.2, color=WALL_D))
    return "".join(o)


def _dolphin(x, y, s, seed, t, f=1, dreamy=False, tilt=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (tilt, x, y)]
    o.append(blob([(x - f * 110 * s, y - 6 * s), (x - f * 60 * s, y - 34 * s), (x + f * 40 * s, y - 34 * s), (x + f * 90 * s, y - 14 * s), (x + f * 120 * s, y - 6 * s),
                   (x + f * 90 * s, y + 8 * s), (x + f * 30 * s, y + 20 * s), (x - f * 60 * s, y + 16 * s)], seed, DOLPH, 0.5, outline=INK, w=3 * s))
    o.append(blob([(x - f * 10 * s, y - 30 * s), (x - f * 30 * s, y - 70 * s), (x + f * 20 * s, y - 32 * s)], seed + 1, DOLPH_D, 0.3, outline=INK, w=2.5 * s))
    o.append(blob([(x - f * 106 * s, y - 4 * s), (x - f * 140 * s, y - 30 * s), (x - f * 128 * s, y), (x - f * 140 * s, y + 26 * s)], seed + 2, DOLPH_D, 0.3, outline=INK,
                  w=2.5 * s))
    o.append(blob(circle_pts(x + f * 30 * s, y + 6 * s, 30 * s, 10, ry=10 * s), seed + 3, "#dfe9f2", 0.3))
    ex, ey = x + f * 70 * s, y - 16 * s
    if dreamy:
        o.append(ink([(ex - 6 * s, ey), (ex, ey + 3 * s), (ex + 6 * s, ey)], 2.5 * s, seed + 4, amp=0.1))
    else:
        o.append(_c(ex, ey, 5 * s, INK))
    o.append(ink([(x + f * 92 * s, y - 2 * s), (x + f * 116 * s, y - 4 * s)], 2 * s, seed + 5, amp=0.1))
    o.append('</g>')
    return "".join(o)


def _puffer(x, y, s, seed, t=0.0, puffed=True):
    R = (34 if puffed else 22) * s
    o = [blob(circle_pts(x, y, R, 14), seed, PUFF, 0.4, outline=INK, w=2.5 * s)]
    if puffed:
        for j in range(12):
            a = j * math.pi / 6
            o.append(ink([(x + math.cos(a) * R, y + math.sin(a) * R), (x + math.cos(a) * (R + 9 * s), y + math.sin(a) * (R + 9 * s))], 2 * s, seed + j, amp=0.05))
    o.append(blob([(x - R, y), (x - R - 18 * s, y - 12 * s), (x - R - 18 * s, y + 12 * s)], seed + 20, PUFF_D, 0.2, outline=INK, w=2 * s))
    o.append(_c(x + R * 0.5, y - R * 0.3, 6 * s, "#ffffff", 1.0, INK, 1.5 * s) + _c(x + R * 0.55, y - R * 0.3, 3 * s, INK))
    o.append(_c(x + R * 0.9, y + 4 * s, 4 * s, "#c9584a", 1.0, INK, 1 * s))
    return "".join(o)


def _palm(x, gy, s, seed, t=0.0, pot=True):
    o = []
    pts = [(x + 20 * math.sin(k * 0.5) * s, gy - k * 60 * s) for k in range(8)]
    o.append(ink(pts, 26 * s, seed, amp=0.1, color=INK))
    o.append(ink(pts, 20 * s, seed + 1, amp=0.1, color="#8a6a42"))
    top = pts[-1]
    for j in range(7):
        a = math.pi * (1.1 + j * 0.13) + 0.06 * math.sin(t * 2 + j)
        tip = (top[0] + math.cos(a) * 140 * s, top[1] + math.sin(a) * 60 * s + 50 * s)
        mid = ((top[0] + tip[0]) / 2, top[1] + math.sin(a) * 50 * s - 10 * s)
        o.append(ink([top, mid, tip], 10 * s, seed + 2 + j, amp=0.2, color="#3f7a2a"))
    if pot:
        px, py = pts[-2][0] + 30 * s, pts[-2][1]
        o.append(rect(px - 18 * s, py - 10 * s, px + 18 * s, py + 34 * s, seed + 20, "#e9e2c8", INK, 2.5 * s, 0.2))
        o.append(_e(px, py - 10 * s, 18 * s, 5 * s, "#f6eedb", 1.0, INK, 1.5 * s))
    return "".join(o), (pts[-2][0] + 30 * s, pts[-2][1])


def _herd(x, gy, s, seed, t, n=3, f=1):
    o = []
    for j in range(n):
        xx = x + j * 140 * s * f
        ph = t * 3 + j
        by = gy - 70 * s
        for k, lx in enumerate((-40, -20, 30, 46)):
            a = 0.3 * math.sin(ph + k)
            o.append(ink([(xx + f * lx * s, by + 10 * s), (xx + f * (lx + 12 * math.sin(a)) * s, gy)], 8 * s, seed + j * 10 + k, amp=0.2, color="#4a3628"))
        o.append(blob(circle_pts(xx, by, 64 * s, 14, ry=30 * s), seed + j * 10 + 5, "#6a4e3a", 0.6, outline=INK, w=3 * s))
        hx, hy = xx + f * 66 * s, by - 10 * s
        o.append(blob(circle_pts(hx, hy, 22 * s, 10, ry=18 * s), seed + j * 10 + 6, "#6a4e3a", 0.3, outline=INK, w=2.5 * s))
        o.append(ink([(hx - f * 6 * s, hy - 14 * s), (hx - f * 20 * s, hy - 34 * s)], 4 * s, seed + j * 10 + 7, amp=0.2, color="#efe4cc"))
        o.append(_c(hx + f * 8 * s, hy - 4 * s, 3 * s, INK))
    return "".join(o)


def _dung(x, gy, s, seed):
    o = []
    for j, (w, h) in enumerate(((40, 0), (30, 16), (18, 30))):
        o.append(blob(circle_pts(x, gy - h * s - 10 * s, w * s, 12, ry=12 * s), seed + j, "#7a5230", 0.3, outline=INK, w=2 * s))
    return "".join(o)


def _gerbil(x, gy, s, seed, t, f=1):
    by = gy - 16 * s
    o = [ink([(x - f * 20 * s, by + 4 * s), (x - f * 50 * s, by - 6 * s), (x - f * 60 * s, by + 4 * s)], 3 * s, seed, amp=0.2, color="#a8845a"),
         blob(circle_pts(x, by, 24 * s, 12, ry=16 * s), seed + 1, "#c9a26a", 0.3, outline=INK, w=2 * s),
         _c(x + f * 18 * s, by - 10 * s, 12 * s, "#c9a26a", 1.0, INK, 2 * s),
         _c(x + f * 22 * s, by - 13 * s, 2.5 * s, INK), _c(x + f * 12 * s, by - 22 * s, 6 * s, "#e9b0b8", 1.0, INK, 1.2 * s)]
    return "".join(o)


# ------------------------------------------------------------------ objects
def _mortar(x, gy, s, seed, fill=None, t=0.0):
    o = [blob(circle_pts(x, gy - 6 * s, 90 * s, 16, ry=26 * s), seed, STONE, 0.5, outline=INK, w=3 * s),
         _e(x, gy - 10 * s, 50 * s, 13 * s, "#3a3530" if fill is None else fill, 1.0, INK, 2.5 * s)]
    if fill is not None:
        o.append(_bubbles(x, gy - 12 * s, 30, s, seed + 2, t, n=5, rate=0.7))
    return "".join(o)


def _stonebowl(x, y, s, seed, fill=BEER):
    return (blob([(x - 40 * s, y - 20 * s), (x + 40 * s, y - 20 * s), (x + 30 * s, y + 10 * s), (x - 30 * s, y + 10 * s)], seed, STONE, 0.3, outline=INK, w=2.5 * s)
            + _e(x, y - 20 * s, 38 * s, 7 * s, fill, 1.0, INK, 1.8 * s))


def _harp(x, y, s, seed, t=0.0, pluck=True):
    o = [ink([(x - 40 * s, y + 60 * s), (x - 30 * s, y - 70 * s), (x + 40 * s, y - 60 * s)], 9 * s, seed, amp=0.2, color=WOOD_D),
         ink([(x - 40 * s, y + 60 * s), (x + 40 * s, y + 50 * s)], 7 * s, seed + 1, amp=0.2, color=WOOD_D)]
    for j in range(5):
        xx = x - 26 * s + j * 14 * s
        v = 2 * math.sin(t * 30 + j) * s if pluck and j == int(t * 4) % 5 else 0
        o.append(ink([(xx, y - 64 * s + j * 2 * s), (xx + v, y + 54 * s)], 1.6 * s, seed + 2 + j, amp=0.02, color="#efe4cc"))
    return "".join(o)


def _notes(x, y, s, seed, t):
    o = []
    for j in range(3):
        v = (t * 0.8 + j / 3) % 1.0
        xx, yy = x + 40 * v * s + j * 18 * s, y - 80 * v * s
        o.append(_c(xx, yy, 7 * s, INK, 1 - v))
        o.append(ink([(xx + 6 * s, yy), (xx + 6 * s, yy - 26 * s)], 2.5 * s, seed + j, amp=0.05, opacity=1 - v))
    return "".join(o)


def _brazier(x, gy, s, seed, t=0.0, lit=True):
    o = [blob([(x - 60 * s, gy - 50 * s), (x + 60 * s, gy - 50 * s), (x + 44 * s, gy), (x - 44 * s, gy)], seed, BRAZ, 0.4, outline=INK, w=3 * s)]
    for j in range(5):
        o.append(blob(circle_pts(x - 36 * s + j * 18 * s, gy - 54 * s, 11 * s, 8), seed + 1 + j, "#5a5560" if not lit else "#7a6a6a", 0.4, outline=INK, w=1.6 * s))
    if lit:
        for j in range(3):
            o.append(_c(x - 20 * s + j * 20 * s, gy - 58 * s, 5 * s, "#f08a2a", 0.8 + 0.2 * math.sin(t * 8 + j)))
    return "".join(o)


def _tube(x, y, s, seed, rot=0.0, open_=False):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         rect(x - 46 * s, y - 14 * s, x + 46 * s, y + 14 * s, seed, "#e9dcc0", INK, 2.5 * s, 0.3)]
    for j in range(3):
        o.append(ink([(x - 30 * s + j * 30 * s, y - 14 * s), (x - 30 * s + j * 30 * s, y + 14 * s)], 2 * s, seed + 1 + j, amp=0.1, color="#a8916a"))
    if not open_:
        o.append(rect(x + 44 * s, y - 16 * s, x + 54 * s, y + 16 * s, seed + 5, WOOD, INK, 2 * s, 0.2))
    else:
        for j in range(3):
            o.append(ink([(x + 46 * s, y - 6 * s + j * 6 * s), (x + 80 * s, y - 14 * s + j * 12 * s), (x + 96 * s, y - 4 * s + j * 10 * s)], 2.5 * s, seed + 6 + j, amp=0.3,
                         color=HAIR))
    o.append('</g>')
    return "".join(o)


def _hairlock(x, y, s, seed):
    o = []
    for j in range(7):
        o.append(ink([(x - 20 * s + j * 6 * s, y - 40 * s), (x - 10 * s + j * 5 * s, y), (x - 20 * s + j * 7 * s, y + 40 * s)], 3 * s, seed + j, amp=0.3, color=HAIR))
    o.append(ink([(x - 24 * s, y - 34 * s), (x + 24 * s, y - 34 * s)], 6 * s, seed + 10, amp=0.1, color=RED))
    return "".join(o)


def _mushstone(x, gy, s, seed):
    o = [rect(x - 22 * s, gy - 120 * s, x + 22 * s, gy, seed, "#a8a29a", INK, 3 * s, 0.4),
         blob([(x - 70 * s, gy - 110 * s), (x - 50 * s, gy - 170 * s), (x, gy - 190 * s), (x + 50 * s, gy - 170 * s), (x + 70 * s, gy - 110 * s)], seed + 1, "#a8a29a", 0.3,
              outline=INK, w=3 * s)]
    o.append(_c(x - 6 * s, gy - 70 * s, 5 * s, INK) + _c(x + 8 * s, gy - 70 * s, 5 * s, INK))
    o.append(ink([(x - 8 * s, gy - 48 * s), (x + 10 * s, gy - 48 * s)], 3 * s, seed + 2, amp=0.2))
    o.append(rect(x - 60 * s, gy - 10 * s, x + 60 * s, gy + 6 * s, seed + 3, "#8a8278", INK, 2.5 * s, 0.3))
    return "".join(o)


def _foxbag(x, y, s, seed, open_=False):
    o = [blob([(x - 70 * s, y - 20 * s), (x + 70 * s, y - 20 * s), (x + 60 * s, y + 40 * s), (x - 60 * s, y + 40 * s)], seed, "#c9783e", 0.5, outline=INK, w=3 * s)]
    for j in range(3):
        sx_ = x - 46 * s + j * 46 * s
        o.append(blob([(sx_ - 16 * s, y - 20 * s), (sx_, y - 70 * s), (sx_ + 16 * s, y - 20 * s)], seed + 1 + j, "#d9894a", 0.2, outline=INK, w=2.5 * s))
        o.append(_c(sx_, y - 66 * s, 5 * s, INK))
        o.append(_c(sx_ - 6 * s, y - 40 * s, 3 * s, INK) + _c(sx_ + 6 * s, y - 40 * s, 3 * s, INK))
    if open_:
        o.append(_glow(x, y - 30 * s, 90 * s, 0.4, "#c9f0a0"))
    return "".join(o)


def _cup(x, y, s, seed, fill="#c9b07a", tilt=0.0):
    return ('<g transform="rotate(%.1f %.1f %.1f)">' % (tilt, x, y)
            + blob([(x - 46 * s, y - 30 * s), (x + 46 * s, y - 30 * s), (x + 26 * s, y + 6 * s), (x - 26 * s, y + 6 * s)], seed, "#c9783e", 0.3, outline=INK, w=2.5 * s)
            + _e(x, y - 30 * s, 44 * s, 8 * s, fill, 1.0, INK, 1.8 * s)
            + rect(x - 6 * s, y + 6 * s, x + 6 * s, y + 30 * s, seed + 1, "#c9783e", INK, 2 * s, 0.2)
            + _e(x, y + 32 * s, 24 * s, 6 * s, "#c9783e", 1.0, INK, 2 * s)
            + ink([(x - 30 * s, y - 14 * s), (x + 30 * s, y - 14 * s)], 3 * s, seed + 2, amp=0.2, color="#2a2228") + '</g>')


def _neuron(x, y, s, seed, t=0.0, grow=1.0):
    r = random.Random(seed)
    o = [_c(x, y, 18 * s, "#f2a7c8", 1.0, INK, 2.5 * s)]
    for j in range(6):
        a = j * math.pi / 3 + r.uniform(-0.2, 0.2)
        L = (40 + 30 * grow) * s
        tip = (x + math.cos(a) * L, y + math.sin(a) * L)
        o.append(ink([(x, y), tip], 4 * s, seed + j, amp=0.3, color="#c97a9a"))
        for k in range(int(1 + 2 * grow)):
            b = a + (k - 1) * 0.5
            o.append(ink([tip, (tip[0] + math.cos(b) * 20 * s * grow, tip[1] + math.sin(b) * 20 * s * grow)], 2.5 * s, seed + 10 + j * 3 + k, amp=0.3, color="#c97a9a"))
    return "".join(o)


def _spiral(x, y, s, seed, t=0.0, col=None):
    pts = []
    for k in range(40):
        a = k * 0.45 + t * 3
        r = 2 + k * 1.1
        pts.append((x + math.cos(a) * r * s, y + math.sin(a) * r * s))
    return ink(pts, 3.5 * s, seed, amp=0.05, color=col or "#8c6bd6")


def _visions(cx, cy, s, seed, t, n=7, R=150):
    o = []
    for j in range(n):
        a = j * 2 * math.pi / n + t * 0.6
        x, y = cx + math.cos(a) * R * s, cy + math.sin(a) * R * 0.6 * s
        col = VISION[j % len(VISION)]
        o.append(_c(x, y, (14 + 6 * math.sin(t * 3 + j)) * s, col, 0.85, INK, 1.5 * s))
    o.append(_spiral(cx, cy, s, seed + 30, t))
    return "".join(o)


def _spirit(x, y, s, seed, t=0.0, op=0.75):
    bob = 8 * math.sin(t * 2 + seed) * s
    return ('<g opacity="%.2f">' % op
            + blob([(x - 30 * s, y + 50 * s + bob), (x - 34 * s, y - 10 * s + bob), (x, y - 50 * s + bob), (x + 34 * s, y - 10 * s + bob), (x + 30 * s, y + 50 * s + bob),
                    (x + 14 * s, y + 36 * s + bob), (x, y + 52 * s + bob), (x - 14 * s, y + 36 * s + bob)], seed, SPIRIT, 0.4, outline="#7f97a8", w=2.5 * s)
            + _c(x - 10 * s, y - 14 * s + bob, 4 * s, "#3a4a5a") + _c(x + 10 * s, y - 14 * s + bob, 4 * s, "#3a4a5a") + '</g>')


def _iceberg(x, y, s, seed, t=0.0):
    o = [rect(x - 200 * s, y, x + 200 * s, y + 180 * s, seed, "#5fa6cf", None, 0, 0.3),
         blob([(x - 60 * s, y), (x - 20 * s, y - 60 * s), (x + 30 * s, y - 40 * s), (x + 60 * s, y)], seed + 1, "#ffffff", 0.3, outline=INK, w=3 * s),
         blob([(x - 150 * s, y + 4 * s), (x - 90 * s, y + 160 * s), (x + 110 * s, y + 170 * s), (x + 160 * s, y + 4 * s)], seed + 2, "#cfe9f6", 0.4, outline=INK, w=3 * s,
              opacity=0.85),
         ink([(x - 200 * s, y), (x + 200 * s, y)], 3 * s, seed + 3, amp=0.2, color="#3a7ca8")]
    return "".join(o)


def _worldmap(x, y, s, seed, t=0.0, dots=6):
    o = [rect(x - 220 * s, y - 120 * s, x + 220 * s, y + 120 * s, seed, "#bfe1f2", INK, 3 * s, 0.4)]
    blobs = ((-130, -30, 60, 50), (-90, 60, 30, 50), (10, -40, 40, 50), (30, 50, 40, 40), (120, -30, 80, 50), (160, 80, 30, 20))
    for j, (bx, by, rx, ry) in enumerate(blobs):
        o.append(blob(circle_pts(x + bx * s, y + by * s, rx * s, 12, ry=ry * s), seed + 1 + j, "#9fcf7a", 0.6, outline=INK, w=2 * s))
    for j in range(min(dots, len(blobs))):
        if t > 0.2 + 0.3 * j:
            bx, by, _, _ = blobs[j]
            o.append(_c(x + bx * s, y + by * s, 10 * s, RED, 1.0, INK, 2 * s))
    return "".join(o)


def _bookcover(x, y, s, seed, label="1992"):
    return (rect(x - 60 * s, y - 80 * s, x + 60 * s, y + 80 * s, seed, "#3d6bb0", INK, 3 * s, 0.3)
            + _mushroom(x, y + 40 * s, s * 0.8, seed + 1, kind="psilo")
            + text(x, y - 40 * s, label, int(26 * s), "#ffffff"))


def _phonepost(x, y, s, seed, t):
    o = [rect(x - 70 * s, y - 120 * s, x + 70 * s, y + 120 * s, seed, "#1d2733", INK, 3 * s, 0.3),
         rect(x - 60 * s, y - 108 * s, x + 60 * s, y + 104 * s, seed + 1, "#f6f1e6", None, 0, 0.2)]
    for j in range(4):
        o.append(rect(x - 50 * s, y - 90 * s + j * 50 * s, x + 50 * s, y - 60 * s + j * 50 * s, seed + 2 + j, "#e0e4ea", None, 0, 0.2))
    return "".join(o)


def _shaman_extra(o, W, sc, seed, t):
    hx, hy = W(0, -300)
    o.append(_c(hx, hy - 40 * sc, 6 * sc, "#e0563f"))
    for j in range(3):
        o.append(ink([(hx - 30 * sc + j * 30 * sc, hy - 36 * sc), (hx - 26 * sc + j * 30 * sc, hy - 70 * sc)], 4 * sc, seed + j, amp=0.3, color=VISION[j]))


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    A = _base(base)
    k = _ramp(secs)
    t = secs
    o, pre = [], []
    W = lambda px, py, dy=0.0: _W(cx, gy, sc, sx, px, py, dy)  # noqa: E731
    F = lambda dxx: cx + sx * dxx * sc  # noqa: E731
    f = -sx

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

    def card_xy(dx=330, dy=-360, R=120):
        return _onscreen_xy(F(dx), gy + dy * sc, R * sc, DW, DH)

    def icons(fns, t0=0.2, dt=0.5, crossed=None, x0=160, step=160):
        xs = [F(x0 + step * j) for j in range(len(fns))]
        lo, hi = min(xs), max(xs)
        if hi > DW - 85 * sc:
            xs = [x - (hi - (DW - 85 * sc)) for x in xs]
        if lo < 85 * sc:
            xs = [x + (85 * sc - lo) for x in xs]
        for j, fn in enumerate(fns):
            if t > t0 + dt * j:
                xx = xs[j]
                yy = max(gy - 470 * sc, 100 * sc + 20)
                o.append(_icon_card(xx, yy, sc, seed + 10 * j, fn, crossed=bool(crossed and crossed[j] and t > t0 + dt * j + 0.4)))

    def point(lean=0, head=6):
        p_ = stand(lean, head)
        reach(p_, 1, 110, -260 + 6 * math.sin(t * 3), lean=lean)
        face(eyes="open", mouth="o" if (t % 1.4) < 0.7 else "smile", brow=10, gaze=(3, 0))
        return p_

    p = None
    hx, hy = W(0, -300)

    # ============================================================ the first beer (Raqefet)
    if name in ("mortarpound", "mortarbubble", "firstsip", "ohthat", "ohthat2", "wildgrain", "jiahubrew"):
        if name == "mortarpound":
            p = kneel(30, 22)
            st = abs(math.sin(t * 5))
            reach(p, 1, 110, -170 + 60 * st, lean=30)
            reach(p, -1, 100, -160 + 60 * st, lean=30)
            face(eyes="open", mouth="flat", brow=6, gaze=(3, 4))
            mx = F(200)
            pre.append(_mortar(mx, gy, sc, seed + 2))
            px_, py_ = W(110, -170 + 60 * st, A["dy"])
            o.append(ink([(px_, py_ - 40 * sc), (px_, py_ + 30 * sc)], 16 * sc, seed + 3, amp=0.1, color=INK))
            o.append(ink([(px_, py_ - 40 * sc), (px_, py_ + 30 * sc)], 11 * sc, seed + 4, amp=0.1, color=STONE))
            if st < 0.2:
                o.append(_dirt(mx, gy - 14 * sc, sc * 0.7, seed + 5, t))
        elif name == "mortarbubble":
            p = kneel(26, 26)
            reach(p, 1, 100, -100, lean=26)
            face(eyes="open" if (t % 2) < 1 else "squint", mouth="o", brow=14, gaze=(3, 4))
            mx = F(200)
            pre.append(_mortar(mx, gy, sc, seed + 2, fill=BEER, t=t))
            if t > 3.6:
                o.append(_stinklines(mx, gy - 40 * sc, sc * 1.1, seed + 3, t, n=3, col="#9aa84a"))
                face(eyes="squint", mouth="frown", brow=-10, gaze=(3, 4))
                o.append(text(mx, gy - 230 * sc, "?!", int(40 * sc), INK))
            else:
                o.append(_stinklines(mx, gy - 40 * sc, sc * 0.6, seed + 3, t, n=2, col="#c9a24a"))
            for j in range(min(3, int(t / 0.8) + 1)):
                o.append(_sun_icon(F(290 + 90 * j), max(gy - 500 * sc, 70 * sc), sc * 0.5, seed + 4 + j, t))
        elif name == "firstsip":
            p = stand(-6, -10)
            reach(p, 1, 20, -300, lean=-6)
            reach(p, -1, 30, -296, lean=-6)
            face(eyes="closed", mouth="flat", brow=-2)
            bx, by = W(26, -296)
            o.append(_stonebowl(bx, by, sc * 0.9, seed + 2))
            if t > 1.2:
                face(eyes="wide", mouth="o", brow=20)
                o.append(_spiral(hx, hy - 90 * sc, sc * 1.2, seed + 3, t, col="#f0a83a"))
                o.append(_stars(hx, hy - 80 * sc, sc * 0.6, seed + 4, t, n=3))
        elif name in ("ohthat", "ohthat2"):
            p = stand(-4, -6)
            reach(p, 1, 60, -200, lean=-4)
            face(eyes="closed" if name == "ohthat" else "wide", mouth="smile" if name == "ohthat" else "grin", brow=-8 if name == "ohthat" else 14)
            bx, by = W(64, -200)
            o.append(_stonebowl(bx, by, sc * 0.9, seed + 2))
            o.append(_glow(hx, hy, 110 * sc, 0.25, "#ffe9a8"))
            if name == "ohthat2":
                o.append(_spark(hx + 50 * sc, hy - 70 * sc, sc, seed + 3, t))
                o.append(_spark(hx - 60 * sc, hy - 50 * sc, sc * 0.7, seed + 4, t + 0.5))
            else:
                o.append(_spiral(hx, hy - 100 * sc, sc, seed + 5, t, col="#f0a83a"))
        elif name == "wildgrain":
            p = stand(20, 20)
            reach(p, 1, 100, -160 + 10 * math.sin(t * 6), lean=20)
            reach(p, -1, 40, -200, lean=20)
            face(eyes="open", mouth="smile", brow=-2, gaze=(3, 3))
            o.append(blob([(W(30, -200)[0] - 40 * sc, gy - 200 * sc), (W(30, -200)[0] + 40 * sc, gy - 200 * sc), (W(30, -200)[0] + 30 * sc, gy - 150 * sc),
                           (W(30, -200)[0] - 30 * sc, gy - 150 * sc)], seed + 2, "#c9a46a", 0.4, outline=INK, w=2.5 * sc))
            if t > 1.5:
                bx, by = card_xy(350, -420, 80)
                o.append(_card(bx, by, 80, sc, seed + 3, _mortar(bx, by + 40 * sc, sc * 0.6, seed + 4, fill=BEER, t=t)))
        else:  # jiahubrew
            p = stand(6, 14)
            st = math.sin(t * 5)
            reach(p, 1, 110 + 10 * st, -200, lean=6)
            face(eyes="open", mouth="smile", brow=-2, gaze=(3, 3))
            jx = F(230)
            pre.append(_pot(jx, gy, sc * 1.3, seed + 2, fill="#e9d4a0"))
            o.append(ink([W(110 + 10 * st, -200), (jx + 10 * st * sc, gy - 110 * sc)], 6 * sc, seed + 3, amp=0.1, color=WOOD_D))
            o.append(_bubbles(jx, gy - 110 * sc, 30, sc, seed + 4, t, n=5))
            def _ic_rice(x, y, s):
                return "".join(blob(circle_pts(x + (j % 3 - 1) * 14 * s, y + (j // 3 - 1) * 14 * s, 6 * s, 8, ry=10 * s), 40 + j, "#f6f1e6", 0.2, outline=INK,
                                    w=1.4 * s) for j in range(9))
            def _ic_honey(x, y, s):
                return _pot(x, y + 30 * s, s * 0.6, 50, col="#e9b84a", fill="#d9902a")
            def _ic_fruit(x, y, s):
                return _c(x - 12 * s, y, 18 * s, "#c9584a", 1.0, INK, 2 * s) + _c(x + 14 * s, y + 4 * s, 16 * s, "#8a4fa8", 1.0, INK, 2 * s)
            icons((_ic_rice, _ic_honey, _ic_fruit), t0=0.2, dt=0.5, x0=300, step=150)

    elif name in ("residuescrape", "jarresidue", "beertimeline", "hairtest", "cannabischem", "readbook", "drivechart", "fruitape", "fruitsmell",
                  "cluewall", "ergotgrain", "brainswell", "wavesno", "dnano", "neurongrow", "mushroomexpert", "clinictrial", "circleback", "timelinepush", "worldmap"):
        if name == "residuescrape":
            p = kneel(30, 26)
            sc_ = math.sin(t * 10)
            reach(p, 1, 110 + 10 * sc_, -96, lean=30)
            face(eyes="open", mouth="o", brow=10, gaze=(3, 4))
            mx = F(220)
            pre.append(_mortar(mx, gy, sc, seed + 2))
            if t > 1.2:
                bx, by = card_xy(330, -420, 90)
                o.append(_card(bx, by, 90, sc, seed + 3, _helix(bx, by, sc * 0.4, seed + 4, t, h=140) + _c(bx + 40 * sc, by + 30 * sc, 18 * sc, BEER, 1.0, INK, 2 * sc)))
        elif name == "jarresidue":
            p = point()
            bx, by = card_xy(330, -340, 130)
            o.append(_card(bx, by, 130, sc, seed + 2, _pot(bx, by + 70 * sc, sc * 1.1, seed + 3, fill="#e9d4a0")
                           + _magnifier(bx + 40 * sc, by - 10 * sc, sc * 1.2, seed + 4)))
            o.append(_tag(bx, by + 160 * sc, sc * 0.9, seed + 5, "RICE + HONEY + FRUIT"))
        elif name == "beertimeline":
            p = point()
            y0 = gy - 300 * sc
            x0, x1 = sorted((F(90), F(640)))
            x0, x1 = max(x0, 40.0), min(x1, DW - 40.0)
            o.append(_arrow((x0, y0), (x1, y0), 7 * sc, seed + 2))
            labs = (("BEER", lambda x, y: _stonebowl(x, y + 20 * sc, sc * 0.9, seed + 3)), ("FARMS", lambda x, y: _sprout(x, y + 40 * sc, sc, seed + 4)),
                    ("TOWNS", lambda x, y: _man_icon(x - 16 * sc, y + 10 * sc, sc * 1.3) + _woman_icon(x + 16 * sc, y + 10 * sc, sc * 1.3)),
                    ("WRITING", lambda x, y: _scroll(x, y + 10 * sc, sc * 0.6, seed + 6)))
            for j, (lb, fn) in enumerate(labs):
                if t > 0.2 + 0.45 * j:
                    xx = x0 + (x1 - x0) * (j + 0.6) / 4.4
                    o.append(fn(xx, y0 - 80 * sc))
                    o.append(text(xx, y0 + 46 * sc, lb, int(24 * sc), RED if j == 0 else INK))
        elif name == "hairtest":
            p = point()
            bx, by = card_xy(330, -340, 130)
            o.append(_card(bx, by, 130, sc, seed + 2, _hairlock(bx - 40 * sc, by, sc * 1.4, seed + 3)))
            for j, (lb, col) in enumerate((("HENBANE", "#8a6bb8"), ("MANDRAKE", "#6a8a3a"))):
                if t > 0.8 + 0.5 * j:
                    o.append(_tag(bx + 60 * sc, by - 40 * sc + j * 70 * sc, sc * 0.8, seed + 4 + j, lb))
        elif name == "cannabischem":
            p = point()
            bx, by = card_xy(330, -340, 130)
            inner = _brazier(bx, by + 50 * sc, sc * 1.1, seed + 3, t)
            for j in range(3):
                inner += _leafbig(bx - 60 * sc + j * 60 * sc, by - 60 * sc, sc * 0.6, seed + 4 + j, col="#4f8f3a", rot=-30 + 30 * j)
            o.append(_card(bx, by, 130, sc, seed + 2, inner))
            o.append(_bigsmoke(bx, by + 10 * sc, sc * 0.6, seed + 8, t))
        elif name == "readbook":
            p = stand(4, 16)
            reach(p, 1, 50, -220, lean=4)
            reach(p, -1, 30, -224, lean=4)
            face(eyes="open", mouth="flat", brow=6, gaze=(3, 4))
            bx, by = W(46, -226)
            o.append(_bookcover(bx, by, sc * 0.6, seed + 2, label="BOOK"))
        elif name == "drivechart":
            p = point()
            labs = (("HUNGER", lambda x, y, s: _c(x, y, 24 * s, "#c9584a", 1.0, INK, 2 * s)),
                    ("THIRST", lambda x, y, s: blob([(x, y - 30 * s), (x + 20 * s, y + 4 * s), (x, y + 24 * s), (x - 20 * s, y + 4 * s)], 5, SEA, 0.3, outline=INK, w=2 * s)),
                    ("LOVE", lambda x, y, s: _heart(x, y, s * 0.9, 6)),
                    ("CHANGE THE MIND", lambda x, y, s: _spiral(x, y, s, 7, t)))
            for j, (lb, fn) in enumerate(labs):
                if t > 0.2 + 0.5 * j:
                    xx = DW / 2 + (j - 1.5) * 180 * sc
                    yy = max(gy - 500 * sc, 90 * sc)
                    o.append(_icon_card(xx, yy, sc, seed + 10 * j, fn))
                    o.append(text(xx, yy + 95 * sc, lb, int(19 * sc), RED if j == 3 else INK))
        elif name in ("fruitape", "fruitsmell"):
            p = point()
            bx, by = card_xy(330, -340, 130)
            body, hand, head = _chimp(bx - 40 * sc, by + 120 * sc, sc * 0.6, seed + 3, t, f=1, arm=0.7)
            inner = body
            for j in range(4):
                inner += _c(bx + 30 * sc + j * 22 * sc, by + 90 * sc - (j % 2) * 10 * sc, 13 * sc, ("#c9584a", "#f0a83a", "#8a4fa8", "#c9584a")[j], 1.0, INK, 1.5 * sc)
            if name == "fruitsmell":
                inner += _stinklines(bx + 60 * sc, by + 40 * sc, sc * 0.5, seed + 9, t, n=3, col="#c9a24a")
                inner += text(bx, by - 85 * sc, "SUGAR = ENERGY", int(17 * sc), INK)
            o.append(_card(bx, by, 130, sc, seed + 2, inner))
        elif name == "cluewall":
            p = point()
            bx, by = card_xy(330, -340, 160)
            pre.append(rect(bx - 170 * sc, by - 160 * sc, bx + 170 * sc, by + 160 * sc, seed + 2, "#c9a06a", INK, 3 * sc, 0.4))
            pts = [(bx - 100 * sc, by - 90 * sc), (bx + 90 * sc, by - 80 * sc), (bx - 70 * sc, by + 80 * sc), (bx + 100 * sc, by + 90 * sc), (bx, by)]
            for a_, b_ in ((0, 4), (1, 4), (2, 4), (3, 4)):
                o.append(ink([pts[a_], pts[b_]], 2.5 * sc, seed + 3 + a_, amp=0.2, color=RED))
            fns = (lambda x, y: _poppy(x, y + 30 * sc, sc * 0.45, seed + 20, t, h=80), lambda x, y: _stonebowl(x, y + 10 * sc, sc * 0.6, seed + 21),
                   lambda x, y: _mushroom(x, y + 26 * sc, sc * 0.5, seed + 22, kind="fly"), lambda x, y: _hairlock(x, y, sc * 0.6, seed + 23),
                   lambda x, y: _speech(x, y, sc * 0.6, seed + 24, "?"))
            for j, (x, y) in enumerate(pts):
                o.append(rect(x - 40 * sc, y - 30 * sc, x + 40 * sc, y + 30 * sc, seed + 10 + j, "#fffdf6", INK, 2 * sc, 0.3))
                o.append(fns[j](x, y))
        elif name == "ergotgrain":
            p = point()
            bx, by = card_xy(330, -340, 130)
            o.append(_card(bx, by, 130, sc, seed + 2, _ergotgrain(bx - 30 * sc, by, sc * 1.4, seed + 3)))
            if t > 1.2:
                o.append(_arrow((bx + 10 * sc, by - 30 * sc), (bx + 80 * sc, by - 30 * sc), 4 * sc, seed + 4))
                o.append(_tag(bx + 110 * sc, by - 90 * sc, sc * 0.8, seed + 5, "LSD (1938)"))
        elif name == "brainswell":
            p = point()
            bx, by = card_xy(330, -340, 130)
            u = 0.6 + 0.4 * _clamp(t / 2.5, 0, 1)
            o.append(_card(bx, by, 130, sc, seed + 2, _brainpic(bx, by, sc * 1.4 * u, seed + 3, glow=u, t=t)))
            o.append(_mushroom(bx + 100 * sc, by + 110 * sc, sc * 0.6, seed + 4, kind="psilo"))
        elif name == "wavesno":
            p = stand(0, 4)
            sw = math.sin(t * 7)
            reach(p, 1, 60 + 30 * sw, -300, lean=0)
            reach(p, -1, -60 - 30 * sw, -300, lean=0)
            face(eyes="squint", mouth="flat", brow=-12)
            bx, by = card_xy(330, -360, 100)
            o.append(_card(bx, by, 100, sc, seed + 2, _mushroom(bx, by + 50 * sc, sc * 0.9, seed + 3, kind="psilo")))
            o.append(_X((bx - 70 * sc, by - 70 * sc), (bx + 70 * sc, by + 70 * sc), sc, seed + 4))
        elif name == "dnano":
            p = point()
            bx, by = card_xy(330, -340, 130)
            o.append(_card(bx, by, 130, sc, seed + 2, _helix(bx - 40 * sc, by, sc * 0.6, seed + 3, t, h=200) + _spiral(bx + 50 * sc, by, sc * 0.9, seed + 4, t)))
            if t > 0.8:
                o.append(_X((bx + 10 * sc, by - 50 * sc), (bx + 100 * sc, by + 50 * sc), sc * 0.7, seed + 5))
            if t > 1.6:
                o.append(_tag(bx, by + 160 * sc, sc * 0.9, seed + 6, "NO FOSSILS"))
        elif name == "neurongrow":
            p = point()
            bx, by = card_xy(330, -340, 130)
            g = _clamp(t / 2.5, 0.1, 1.0)
            o.append(_card(bx, by, 130, sc, seed + 2, _neuron(bx - 40 * sc, by - 20 * sc, sc, seed + 3, t, grow=g) + _neuron(bx + 50 * sc, by + 40 * sc, sc * 0.8, seed + 4, t, grow=g)))
            o.append(_tag(bx, by + 160 * sc, sc * 0.9, seed + 5, "IN MICE"))
        elif name == "mushroomexpert":
            p = stand(-4, 0)
            reach(p, 1, 60, -260, lean=-4)
            face(eyes="open", mouth="smile", brow=-2)
            mx, my = W(66, -266)
            o.append(_mushroom(mx, my + 50 * sc, sc * 1.2, seed + 2, kind="psilo"))
            o.append(_magnifier(mx - 30 * sc, my - 10 * sc, sc, seed + 3))
            o.append(_speech(F(330), max(gy - 460 * sc, 80 * sc), sc * 0.9, seed + 4, "?"))
        elif name == "clinictrial":
            p = point()
            bx, by = card_xy(330, -340, 130)
            inner = rect(bx - 90 * sc, by + 10 * sc, bx + 90 * sc, by + 40 * sc, seed + 3, "#e9e6df", INK, 2.5 * sc, 0.3)
            inner += _c(bx - 70 * sc, by - 6 * sc, 18 * sc, "#f3d9bf", 1.0, INK, 2 * sc)
            inner += _man_icon(bx + 60 * sc, by - 50 * sc, sc * 1.4, col="#f6f6f6")
            inner += rect(bx - 20 * sc, by - 90 * sc, bx + 10 * sc, by - 60 * sc, seed + 4, "#ffffff", INK, 2 * sc, 0.2)
            o.append(_card(bx, by, 130, sc, seed + 2, inner))
            o.append(_tag(bx, by + 160 * sc, sc * 0.9, seed + 5, "CAREFUL TESTS"))
        elif name == "circleback":
            p = point()
            bx, by = card_xy(330, -340, 130)
            pts = [(bx + math.cos(a) * 90 * sc, by + math.sin(a) * 90 * sc) for a in [i * 0.2 for i in range(28)]]
            inner = ink(pts, 5 * sc, seed + 3, amp=0.1, color=RED)
            inner += _ic_fire(bx - 60 * sc, by + 60 * sc, sc * 0.8) + _man_icon(bx + 60 * sc, by - 50 * sc, sc * 1.2, col="#f6f6f6")
            o.append(_card(bx, by, 130, sc, seed + 2, inner))
        elif name == "timelinepush":
            p = point()
            y0 = gy - 300 * sc
            x0, x1 = sorted((F(90), F(640)))
            x0, x1 = max(x0, 40.0), min(x1, DW - 40.0)
            o.append(_arrow((x1, y0), (x0, y0), 7 * sc, seed + 2))
            u = _clamp(t / 3.0, 0, 1)
            mx = x1 - (x1 - x0) * (0.3 + 0.6 * u)
            o.append(_c(mx, y0, 14 * sc, RED, 1.0, INK, 2 * sc))
            o.append(_speech(mx, y0 - 70 * sc, sc * 0.7, seed + 3, "?"))
        else:  # worldmap
            p = point()
            bx, by = card_xy(330, -330, 150)
            o.append(_worldmap(bx, by, sc * 0.8, seed + 2, t))

    # ============================================================ animals
    elif name in ("reindeermush", "reindeerwobble"):
        p = stand(4, 8)
        reach(p, 1, 90, -240, lean=4)
        face(eyes="wide" if name == "reindeerwobble" else "open", mouth="o", brow=14, gaze=(3, 1))
        rx = F(300)
        if name == "reindeermush":
            pre.append(_mushroom(rx + f * 110 * sc, gy, sc * 0.8, seed + 3, kind="fly"))
            pre.append(_mushroom(rx + f * 180 * sc, gy, sc * 0.6, seed + 4, kind="fly"))
            pre.append(_reindeer(rx, gy, sc * 1.1, seed + 2, t, f=f, eat=(t % 2) > 1))
        else:
            spin = math.sin(t * 2)
            pre.append(_reindeer(rx + 30 * math.sin(t * 2) * sc, gy, sc * 1.1, seed + 2, t, f=f if spin > 0 else -f, wobble=1.0))
            o.append(_stars(rx, gy - 260 * sc, sc * 0.8, seed + 3, t, n=4))

    elif name in ("wallabypoppy", "wallabycircle", "cropreport"):
        p = stand(4, 8)
        reach(p, 1, 90, -240, lean=4)
        face(eyes="wide", mouth="o", brow=16, gaze=(3, 1))
        pre.append(_poppyfield(F(120), F(560), gy, sc, seed + 2, t, n=8, pod=(name != "wallabypoppy")))
        if name == "wallabypoppy":
            o.append(_wallaby(F(300), gy, sc * 1.1, seed + 3, t, f=f, eat=True))
        elif name == "wallabycircle":
            a = t * 2.4
            wx = F(340) + math.cos(a) * 120 * sc
            o.append(_wallaby(wx, gy + math.sin(a) * 10 * sc, sc, seed + 3, t, f=1 if math.sin(a) < 0 else -1, hop=1.0))
            o.append(_e(F(340), gy - 4 * sc, 140 * sc, 20 * sc, "none", 1.0, "#8a6a42", 3 * sc))
            o.append(_stars(wx, gy - 180 * sc, sc * 0.6, seed + 4, t, n=3))
        else:
            face(eyes="squint", mouth="grin", brow=-6)
            p = stand(0, 6)
            reach(p, 1, 60, -250, lean=0)
            reach(p, -1, 40, -256, lean=0)
            bx, by = W(64, -256)
            o.append(rect(bx - 40 * sc, by - 54 * sc, bx + 40 * sc, by + 54 * sc, seed + 5, "#f6f1e6", INK, 2.5 * sc, 0.3))
            o.append(_wallaby(bx, by + 40 * sc, sc * 0.35, seed + 6, t, f=1))
            o.append(text(bx, by - 30 * sc, "REPORT", int(16 * sc), INK))
            o.append(_wallaby(F(330), gy, sc, seed + 3, t, f=f, hop=1.0))

    elif name in ("jaguarvine", "jaguarroll"):
        p = kneel(14, 4)
        reach(p, 1, 50, -230, lean=14)
        reach(p, -1, 30, -240, lean=14)
        face(eyes="wide", mouth="o", brow=14, gaze=(3, 0))
        nx, ny = W(52, -236, A["dy"])
        o.append(rect(nx - 16 * sc, ny - 22 * sc, nx + 16 * sc, ny + 22 * sc, seed + 1, "#fffdf6", INK, 2 * sc, 0.2))
        jx = F(330)
        pre.append(_vine(jx - 200 * sc, gy - 420 * sc, jx + 80 * sc, gy - 20 * sc, sc, seed + 2, t))
        if name == "jaguarvine":
            pre.append(_cat(jx, gy, sc * 0.95, seed + 3, t, f=f, kind="leopard", walk=False))
        else:
            roll = math.sin(t * 3)
            pre.append('<g transform="rotate(%.1f %.1f %.1f)">' % (170 * (0.5 + 0.5 * roll), jx, gy - 70 * sc) + _cat(jx, gy, sc * 0.95, seed + 3, t, f=f,
                                                                                                                     kind="leopard", walk=False) + '</g>')
            o.append(_stars(jx, gy - 220 * sc, sc * 0.7, seed + 4, t, n=3))

    elif name in ("dolphinsea", "dolphinpass", "dolphinfloat"):
        p = stand(-4, -4)
        reach(p, 1, 100, -280, lean=-4)
        face(eyes="wide", mouth="o" if name != "dolphinfloat" else "smile", brow=14)
        sea_y = gy - 60 * sc
        o.append(rect(0, sea_y, DW, DH, seed + 2, SEA, None, 0, 0.3))
        for j in range(7):
            xx = (j + 0.5) * DW / 7 + 10 * math.sin(t * 2 + j) * sc
            o.append(ink([(xx - 24 * sc, sea_y + 20 * sc), (xx, sea_y + 12 * sc), (xx + 24 * sc, sea_y + 20 * sc)], 3 * sc, seed + 3 + j, amp=0.3, color="#ffffff"))
        A["dy"] = 140 * sc * k
        dx_ = F(330)
        if name == "dolphinsea":
            u = (t * 0.5) % 1.0
            o.append(_dolphin(dx_, sea_y - 60 * math.sin(u * math.pi) * sc + 30 * sc, sc, seed + 4, t, f=f, tilt=-f * (40 - 80 * u)))
            o.append(_splash(dx_, sea_y, sc, seed + 5, t))
        elif name == "dolphinpass":
            v = (t * 0.6) % 1.0
            o.append(_dolphin(dx_ - 120 * sc, sea_y + 10 * sc, sc * 0.8, seed + 4, t, f=1))
            o.append(_dolphin(dx_ + 160 * sc, sea_y + 14 * sc, sc * 0.8, seed + 5, t, f=-1))
            px2 = dx_ - 20 * sc + 140 * v * sc
            o.append(_puffer(px2, sea_y - 40 * sc - 40 * math.sin(v * math.pi) * sc, sc * 0.8, seed + 6, t))
        else:
            for j, dd in enumerate((-140, 140)):
                o.append(_dolphin(dx_ + dd * sc, sea_y + 6 * sc + 4 * math.sin(t * 2 + j) * sc, sc * 0.8, seed + 4 + j, t, f=1 if dd < 0 else -1, dreamy=True,
                                  tilt=-60 * (1 if dd < 0 else -1)))
            o.append(_puffer(dx_, sea_y + 20 * sc, sc * 0.5, seed + 6, t, puffed=False))
            o.append(_spiral(dx_ - 140 * sc, sea_y - 90 * sc, sc * 0.8, seed + 7, t))
            o.append(_spiral(dx_ + 140 * sc, sea_y - 90 * sc, sc * 0.8, seed + 8, t))

    elif name in ("elephantmyth", "elephantfruitpile"):
        p = stand(0, 4)
        reach(p, 1, 90, -260, lean=0)
        face(eyes="squint" if name == "elephantmyth" else "wide", mouth="flat" if name == "elephantmyth" else "o", brow=-6 if name == "elephantmyth" else 18)
        ex = F(340)
        el, tip = _elephant(ex, gy, sc * 0.9, seed + 2, t, f=f, spray=0.1)
        pre.append(el)
        if name == "elephantmyth":
            o.append(_stars(ex, gy - 330 * sc, sc * 0.7, seed + 3, t, n=3))
            if t > 1.2:
                o.append(_tag(ex, max(gy - 470 * sc, 70 * sc), sc * 1.2, seed + 4, "MYTH?", col="#ffd6d6"))
        else:
            r = random.Random(seed)
            n = min(40, int(t * 14))
            for j in range(n):
                xx = F(140) + r.uniform(-90, 90) * sc
                yy = gy - 10 * sc - r.uniform(0, 1) ** 0.6 * 160 * sc * (j / 40.0) - 10 * sc
                o.append(_c(xx, yy, 13 * sc, "#e0c04a", 1.0, INK, 1.5 * sc))

    elif name == "chimpcousin":
        p = point()
        body, hand, head = _chimp(F(260), gy, sc * 1.0, seed + 4, t, f=-f, arm=0.6 + 0.2 * math.sin(t * 2))
        pre.append(body)
        o.append(_cup(hand[0], hand[1], sc * 0.9, seed + 5, tilt=-sx * (20 + 25 * (0.5 + 0.5 * math.sin(t * 2)))))
        if t > 0.8:
            o.append(_stars(head[0], head[1] - 70 * sc, sc * 0.5, seed + 6, t, n=2))
        if t > 0.3:
            o.append(_tag(DW / 2 + sx * 230 * sc, max(gy - 520 * sc, 70 * sc), sc, seed + 7, "OUR CLOSEST COUSINS"))
    elif name in ("palmtap", "chimpsponge", "chimpsleepy"):
        p = kneel(14, 0)
        reach(p, 1, 50, -230, lean=14)
        reach(p, -1, 30, -240, lean=14)
        face(eyes="wide", mouth="o" if (t % 2) < 1 else "smile", brow=14, gaze=(3, -2))
        nx, ny = W(52, -236, A["dy"])
        o.append(rect(nx - 16 * sc, ny - 22 * sc, nx + 16 * sc, ny + 22 * sc, seed + 1, "#fffdf6", INK, 2 * sc, 0.2))
        palm, potxy = _palm(F(350), gy, sc * 0.9, seed + 2, t)
        pre.append(palm)
        if name == "palmtap":
            for j in range(3):
                v = (t * 1.5 + j / 3) % 1.0
                o.append(_c(potxy[0], potxy[1] - 20 * sc + 10 * v * sc, 4 * sc, "#f6eedb", 1 - v))
            o.append(_bubbles(potxy[0], potxy[1] - 10 * sc, 10, sc, seed + 3, t, n=3))
        elif name == "chimpsponge":
            body, hand, head = _chimp(potxy[0] + f * 40 * sc, potxy[1] + 140 * sc, sc * 0.8, seed + 4, t, f=-f, arm=0.8)
            o.append(body)
            dip = 0.5 + 0.5 * math.sin(t * 3)
            o.append(_leafbig(potxy[0], potxy[1] - 10 * sc - 40 * dip * sc, sc * 0.5, seed + 5, col="#5a8a3a"))
        else:
            body, hand, head = _chimp(F(220), gy, sc * 0.9, seed + 4, t, f=-f, arm=0.2)
            pre.append('<g transform="rotate(%.1f %.1f %.1f)">' % (-sx * 10 * math.sin(t * 2), F(220), gy) + body + '</g>')
            o.append(_stars(head[0], head[1] - 60 * sc, sc * 0.6, seed + 5, t, n=3))
            if t > 2.0:
                o.append(text(head[0] + 40 * sc, head[1] - 80 * sc, "z z", int(28 * sc), INK))

    elif name in ("pickmushroom", "sniffplant"):
        if name == "pickmushroom":
            p = stand(30, 26)
            reach(p, 1, 110, -80 + 10 * math.sin(t * 4), lean=30)
            face(eyes="open", mouth="o", brow=10, gaze=(3, 4))
            for j, (dx, kd) in enumerate(((140, "psilo"), (190, "fly"), (250, "psilo"))):
                pre.append(_mushroom(F(dx), gy, sc * 0.8, seed + 2 + j, kind=kd))
            pre.append(_poppy(F(320), gy, sc, seed + 6, t))
        else:
            p = stand(10, 14)
            reach(p, 1, 20, -290, lean=10)
            face(eyes="closed", mouth="o", brow=4)
            fx, fy = W(24, -296)
            o.append(_mushroom(fx, fy + 30 * sc, sc * 0.6, seed + 2, kind="psilo"))
            o.append(_speech(W(60, -380)[0], gy - 420 * sc, sc * 0.7, seed + 3, "?"))

    # ============================================================ the evidence problem
    elif name in ("rotaway", "luckyfinds", "flowergrave", "gerbilpollen", "iceberg", "grassbag", "poppypod", "peyotebutton", "mountaingrave",
                  "brazierfind", "torchcave", "tubefind", "hairlock", "foxbag", "bagopen", "gravetrio", "ergotcup"):
        if name in ("rotaway", "luckyfinds", "iceberg", "gravetrio", "ergotcup", "hairlock", "bagopen"):
            p = point()
        else:
            p = kneel(30, 24)
            brush = math.sin(t * 12)
            reach(p, 1, 110 + 12 * brush, -100, lean=30)
            reach(p, -1, 80, -110, lean=30)
            face(eyes="open", mouth="o", brow=10, gaze=(3, 3))
            A["dx"] = -sx * 120 * sc
        gx = F(140)
        if name == "rotaway":
            u = _clamp(t / 3.0, 0, 1)
            items = (lambda x, y: _leafbig(x, y, sc, seed + 2), lambda x, y: _bigsmoke(x, y + 40 * sc, sc * 0.6, seed + 3, t),
                     lambda x, y: _mushroom(x, y + 40 * sc, sc * 0.8, seed + 4, kind="psilo"), lambda x, y: _bone((x - 40 * sc, y), (x + 40 * sc, y), sc, seed + 5))
            for j, fn in enumerate(items):
                xx = min(max(F(140 + 150 * j), 80 * sc), DW - 80 * sc)
                yy = max(gy - 460 * sc, 100 * sc + 20)
                o.append('<g opacity="%.2f">' % max(0.05, 1 - u * 1.2 + 0.1 * j) + _c(xx, yy, 70 * sc, "#fffdf6", 1.0, INK, 3 * sc) + fn(xx, yy) + '</g>')
        elif name == "luckyfinds":
            icons((lambda x, y, s: _pot(x, y + 30 * s, s * 0.7, 3, fill="#8a5a32"), lambda x, y, s: _poppy(x, y + 40 * s, s * 0.5, 4, t, pod=True, h=70),
                   lambda x, y, s: _hairlock(x, y, s * 0.8, 5)), t0=0.2, dt=0.6, x0=160, step=170)
        elif name == "flowergrave":
            pre.append(_pit(gx, gy, sc, seed + 2, w=240))
            pre.append(_human_skel(gx, gy - 6 * sc, sc * 0.65, seed + 3, f=-sx))
            for j in range(7):
                xx = gx + (j - 3) * 40 * sc
                o.append(_c(xx, gy - 30 * sc - (j % 2) * 16 * sc, 9 * sc, VISION[j % 5], 1.0, INK, 1.5 * sc))
            o.append(_tag(gx, max(gy - 330 * sc, 70 * sc), sc, seed + 4, "FLOWER BURIAL?"))
        elif name == "gerbilpollen":
            pre.append(_pit(gx, gy, sc, seed + 2, w=240))
            pre.append(_human_skel(gx, gy - 6 * sc, sc * 0.65, seed + 3, f=-sx))
            v = (t * 0.6) % 1.0
            o.append(_gerbil(gx - 160 * sc + 300 * v * sc, gy - 10 * sc, sc * 1.4, seed + 4, t, f=sx))
            o.append(_c(gx - 160 * sc + 300 * v * sc + sx * 30 * sc, gy - 46 * sc, 8 * sc, "#f0c14a", 1.0, INK, 1.4 * sc))
        elif name == "iceberg":
            bx, by = card_xy(330, -300, 150)
            o.append(_iceberg(bx, by, sc * 0.8, seed + 2, t))
            o.append(_tag(bx, by - 90 * sc, sc * 0.7, seed + 3, "WHAT WE FOUND"))
            if t > 1.0:
                o.append(_tag(bx, by + 90 * sc, sc * 0.7, seed + 4, "WHAT REALLY HAPPENED"))
        elif name == "grassbag":
            pre.append(_pit(gx, gy, sc, seed + 2, w=240))
            pre.append(_human_skel(gx, gy - 6 * sc, sc * 0.65, seed + 3, f=-sx))
            bx = gx + sx * 150 * sc
            o.append(blob([(bx - 40 * sc, gy - 10 * sc), (bx - 46 * sc, gy - 60 * sc), (bx, gy - 80 * sc), (bx + 46 * sc, gy - 60 * sc), (bx + 40 * sc, gy - 10 * sc)],
                          seed + 4, "#c9b07a", 0.4, outline=INK, w=2.5 * sc))
            for j in range(4):
                o.append(ink([(bx - 40 * sc, gy - 20 * sc - j * 14 * sc), (bx + 40 * sc, gy - 20 * sc - j * 14 * sc)], 2 * sc, seed + 5 + j, amp=0.3, color="#8a7040"))
        elif name == "poppypod":
            pre.append(_pit(gx, gy, sc, seed + 2, w=240))
            bx = gx + sx * 40 * sc
            lift = ease(_clamp((t - 0.8) / 0.8, 0, 1))
            for j in range(3):
                o.append(_poppy(bx + (j - 1) * 40 * sc, gy - 160 * lift * sc + 80 * sc, sc * 0.8, seed + 3 + j, 0.0, pod=True, h=80))
            if lift >= 1:
                o.append(_spark(bx, gy - 200 * sc, sc, seed + 7, t))
        elif name == "peyotebutton":
            pre.append(_pit(gx, gy, sc, seed + 2, w=180))
            lift = ease(_clamp((t - 0.6) / 0.8, 0, 1))
            o.append(_cactus(gx, gy - 140 * lift * sc + 10 * sc, sc * 0.9, seed + 3, n=3))
            if lift >= 1:
                o.append(_tag(gx, max(gy - 330 * sc, 70 * sc), sc, seed + 4, "5,700 YEARS"))
        elif name == "mountaingrave":
            pre.append(blob([(gx - 200 * sc, gy), (gx - 120 * sc, gy - 60 * sc), (gx, gy - 70 * sc), (gx + 130 * sc, gy - 56 * sc), (gx + 200 * sc, gy)], seed + 2, "#8a8278",
                            0.6, outline=INK, w=3 * sc))
            for j in range(6):
                pre.append(_c(gx - 150 * sc + j * 60 * sc, gy - 30 * sc - (j % 2) * 20 * sc, 16 * sc, "#cfcac2", 1.0, INK, 2 * sc))
            o.append(_snowfall(DW, DH, sc, seed + 3, t, n=14))
        elif name == "brazierfind":
            pre.append(_pit(gx, gy, sc, seed + 2, w=200))
            lift = ease(_clamp((t - 0.6) / 0.8, 0, 1))
            o.append(_brazier(gx, gy - 120 * lift * sc + 40 * sc, sc, seed + 3, t, lit=False))
        elif name == "torchcave":
            p = stand(0, -4)
            reach(p, 1, 60, -330 + 6 * math.sin(t * 3), lean=0)
            face(eyes="wide", mouth="o", brow=14, gaze=(3, -1))
            A["dx"] = 0.0
            A["dy"] = 0.0
            tx, ty = W(64, -340)
            o.append(ink([(tx, ty + 40 * sc), (tx + 6 * sc, ty - 20 * sc)], 8 * sc, seed + 2, amp=0.1, color=WOOD_D))
            o.append(_ic_fire(tx + 6 * sc, ty - 40 * sc, sc * 0.8))
            o.append(_glow(tx, ty - 40 * sc, 200 * sc, 0.25, "#ffd27a"))
        elif name == "tubefind":
            pre.append(_pit(gx, gy, sc, seed + 2, w=200))
            lift = ease(_clamp((t - 0.6) / 0.8, 0, 1))
            o.append(_tube(gx, gy - 150 * lift * sc + 10 * sc, sc * 1.2, seed + 3, rot=-10))
            if lift >= 1:
                o.append(_spark(gx + 60 * sc, gy - 210 * sc, sc, seed + 4, t))
        elif name == "hairlock":
            bx, by = card_xy(330, -340, 130)
            o.append(_card(bx, by, 130, sc, seed + 2, _tube(bx - 30 * sc, by + 50 * sc, sc * 1.1, seed + 3, open_=True) + _hairlock(bx + 60 * sc, by - 40 * sc, sc * 1.2,
                                                                                                                                   seed + 4)))
        elif name == "foxbag":
            pre.append(_pit(gx, gy, sc, seed + 2, w=200))
            lift = ease(_clamp((t - 0.6) / 0.8, 0, 1))
            o.append(_foxbag(gx, gy - 160 * lift * sc + 30 * sc, sc * 0.9, seed + 3))
        elif name == "bagopen":
            bx, by = card_xy(330, -340, 140)
            inner = _foxbag(bx, by + 40 * sc, sc * 0.9, seed + 3, open_=True)
            inner += _vine(bx - 100 * sc, by - 90 * sc, bx - 10 * sc, by - 20 * sc, sc * 0.6, seed + 4, t, leaves=3)
            inner += _leafbig(bx + 60 * sc, by - 60 * sc, sc * 0.7, seed + 5)
            o.append(_card(bx, by, 140, sc, seed + 2, inner))
        elif name == "gravetrio":
            icons((lambda x, y, s: _poppy(x, y + 40 * s, s * 0.5, 3, t, pod=True, h=70), lambda x, y, s: _brazier(x, y + 30 * s, s * 0.6, 4, t),
                   lambda x, y, s: _tube(x, y, s * 0.6, 5, open_=True)), t0=0.2, dt=0.6, x0=160, step=170)
        else:  # ergotcup
            bx, by = card_xy(330, -340, 130)
            inner = _cup(bx - 40 * sc, by + 10 * sc, sc * 1.1, seed + 3)
            inner += _skull(bx + 70 * sc, by + 30 * sc, sc * 0.6, seed + 4)
            for j in range(2):
                inner += blob([(bx - 50 * sc + j * 120 * sc, by - 14 * sc), (bx - 46 * sc + j * 120 * sc, by - 40 * sc), (bx - 42 * sc + j * 120 * sc, by - 14 * sc)],
                              seed + 5 + j, ERGOT, 0.2, outline=INK, w=1.4 * sc)
            o.append(_card(bx, by, 130, sc, seed + 2, inner))
            o.append(_magnifier(bx + 100 * sc, by - 90 * sc, sc, seed + 7))

    # ============================================================ shamans and ceremonies
    elif name in ("peyoteceremony", "smokefuneral", "harpplay", "flyvision", "skullwarn", "vineleaf", "vinealone", "plantmaze", "plantwhisper",
                  "spiritcall", "visionwall", "tribetell", "mourn4"):
        _shaman_extra(o, W, sc, seed + 90, t)
        if name == "peyoteceremony":
            p = sitd(6, 8)
            reach(p, 1, 70, -160, lean=6)
            reach(p, -1, -50, -170, lean=6)
            face(eyes="closed", mouth="smile", brow=-4)
            pre.append(_campfire(F(200), gy, sc * 0.8, seed + 2, t))
            o.append(_cactus(F(120), gy - 6 * sc, sc * 0.6, seed + 3, n=2))
            o.append(_notes(W(0, -380, A["dy"])[0], gy - 380 * sc + A["dy"], sc, seed + 4, t))
        elif name == "smokefuneral":
            p = stand(8, 20)
            reach(p, 1, 40, -160, lean=8)
            face(eyes="closed", mouth="frown", brow=18)
            bx = F(220)
            pre.append(_brazier(bx, gy, sc * 1.2, seed + 2, t))
            o.append(_bigsmoke(bx, gy - 80 * sc, sc * 1.4, seed + 3, t, dirn=-sx))
            o.append(_bigsmoke(bx + 30 * sc, gy - 100 * sc, sc * 1.2, seed + 4, t + 0.6, dirn=sx))
            o.append(_drops(hx, hy, sc, seed + 5, t))
        elif name == "harpplay":
            p = sitd(6, 10)
            pl = math.sin(t * 8)
            reach(p, 1, 60 + 6 * pl, -200, lean=6)
            reach(p, -1, 40, -160, lean=6)
            face(eyes="closed", mouth="flat", brow=12)
            hx2, hy2 = W(70, -190, A["dy"])
            o.append(_harp(hx2 + sx * 20 * sc, hy2 + 10 * sc, sc * 1.1, seed + 2, t))
            o.append(_notes(hx2 + sx * 60 * sc, hy2 - 80 * sc, sc, seed + 3, t))
            pre.append(_brazier(F(-180), gy, sc, seed + 4, t))
            o.append(_bigsmoke(F(-180), gy - 80 * sc, sc, seed + 5, t))
        elif name == "flyvision":
            p = pose(la=120, le=20, ra=120, re=20, ll=6, rl=-6, lean=-6, head=-14)
            face(eyes="closed", mouth="o", brow=10)
            A["dy"] = -30 * sc * (0.5 + 0.5 * math.sin(t * 2))
            lift = 60 * sc * _clamp(t / 2.5, 0, 1)
            lift = 160 * sc * _clamp(t / 3.0, 0, 1)
            o.append(_spirit(cx + sx * 150 * sc, gy - 260 * sc - lift, sc * 1.2, seed + 3, t, op=0.3 + 0.4 * _clamp(t / 1.5, 0, 1)))
            o.append(_visions(cx - sx * 40 * sc, gy - 520 * sc, sc, seed + 2, t, n=7, R=150))
        elif name == "skullwarn":
            p = stand(0, 4)
            wag = math.sin(t * 9)
            reach(p, 1, 50 + 10 * wag, -340, lean=0)
            face(eyes="squint", mouth="flat", brow=-14)
            bx, by = card_xy(330, -360, 110)
            inner = _skull(bx, by + 10 * sc, sc * 1.4, seed + 3)
            o.append(_card(bx, by, 110, sc, seed + 2, inner))
            o.append(_tag(bx, by + 150 * sc, sc * 0.9, seed + 4, "POISON", col="#ffd6d6"))
        elif name in ("vineleaf", "vinealone"):
            p = stand(0, 6)
            face(eyes="open", mouth="smile" if name == "vineleaf" else "flat", brow=4 if name == "vineleaf" else 10, gaze=(3, 2))
            if name == "vineleaf":
                reach(p, 1, 120, -170, lean=0)
                px_, py_ = F(250), gy
                pre.append(_pot(px_, py_ - 10 * sc, sc * 0.9, seed + 4, fill="#7a4a2a"))
                u1 = ease(_clamp((t - 1.2) / 2.0, 0, 1))
                u2 = ease(_clamp((t - 2.6) / 2.0, 0, 1))
                ax, ay = F(80), gy - 430 * sc
                bx_, by_ = F(430), gy - 430 * sc
                tx, ty = px_, py_ - 120 * sc
                if u1 < 1:
                    vx2, vy2 = ax + (tx - ax) * u1, ay + (ty - ay) * u1
                    o.append(_vine(vx2 - 30 * sc, vy2 - 80 * sc, vx2 + 30 * sc, vy2 + 60 * sc, sc * 0.9, seed + 2, t, leaves=4))
                    o.append(text(vx2, vy2 - 110 * sc, "VINE", int(30 * sc), INK))
                if u2 < 1:
                    lx2, ly2 = bx_ + (tx - bx_) * u2, by_ + (ty - by_) * u2
                    o.append(_leafbig(lx2, ly2, sc * 0.9, seed + 3))
                    o.append(text(lx2, ly2 - 70 * sc, "LEAF", int(30 * sc), INK))
                if u2 >= 1:
                    o.append(_bubbles(px_, py_ - 130 * sc, 16, sc, seed + 6, t, n=4))
                    o.append(_spark(px_ + 60 * sc, py_ - 200 * sc, sc, seed + 5, t))
            else:
                reach(p, 1, 150, -230, lean=0)
                reach(p, -1, -150, -230, lean=0)
                vx, vy = W(185, -260)
                lx, ly = W(-185, -260)
                o.append(_vine(vx - 30 * sc, vy - 80 * sc, vx + 30 * sc, vy + 60 * sc, sc * 0.9, seed + 2, t, leaves=4))
                o.append(_leafbig(lx, ly, sc * 0.9, seed + 3))
                o.append(text(vx, vy - 120 * sc, "VINE", int(30 * sc), INK) + text(lx, ly - 80 * sc, "LEAF", int(30 * sc), INK))
                for k_, (x, y) in enumerate(((vx, vy), (lx, ly))):
                    if t > 0.6 + 0.5 * k_:
                        o.append(_X((x - 45 * sc, y - 45 * sc), (x + 45 * sc, y + 45 * sc), sc * 0.6, seed + 6 + k_))
        elif name == "plantmaze":
            p = stand(4, 8)
            reach(p, 1, 60, -300, lean=4)
            face(eyes="open", mouth="o", brow=14)
            r = random.Random(seed)
            for j in range(18):
                xx = r.uniform(60, DW - 60)
                yy = r.uniform(80, gy - 380 * sc)
                if abs(xx - cx) > 80 * sc:
                    o.append(_leafbig(xx, yy, sc * r.uniform(0.4, 0.7), seed + 10 + j, col=("#4f8f3a", "#6fae4a", "#3f7a2a")[j % 3], rot=r.uniform(-60, 60)))
            if t > 1.5:
                xx, yy = F(260), max(gy - 460 * sc, 90 * sc)
                o.append(_c(xx, yy, 70 * sc, "#fff3c4", 1.0, RED, 4 * sc) + _vine(xx - 30 * sc, yy - 40 * sc, xx, yy + 30 * sc, sc * 0.4, seed + 40, t, leaves=2)
                         + _leafbig(xx + 30 * sc, yy, sc * 0.4, seed + 41))
        elif name == "plantwhisper":
            p = stand(14, 18)
            reach(p, 1, 30, -300, lean=14)
            face(eyes="closed", mouth="smile", brow=-4)
            px2 = F(200)
            pre.append(_vine(px2 - 60 * sc, gy - 400 * sc, px2 + 20 * sc, gy, sc, seed + 2, t))
            for j in range(3):
                v = (t * 0.7 + j / 3) % 1.0
                o.append(_c(px2 + (cx - px2) * v, gy - 320 * sc - 20 * math.sin(v * 6) * sc, 6 * sc, "#c9f0a0", 1 - v, INK, 1 * sc))
            o.append(_speech(px2, gy - 450 * sc, sc * 0.7, seed + 3, "..."))
        elif name == "spiritcall":
            p = pose(la=150, le=20, ra=150, re=20, ll=6, rl=-6, lean=-6, head=-12)
            face(eyes="closed", mouth="o", brow=6)
            for j in range(3):
                xx = F(200 + 130 * j)
                o.append(_spirit(min(xx, DW - 60 * sc), gy - 380 * sc - 30 * j * sc, sc * 1.1, seed + 3 + j, t))
            o.append(_bigsmoke(W(60, -100)[0], gy - 100 * sc, sc, seed + 7, t))
        elif name == "visionwall":
            p = stand(-6, -10)
            reach(p, 1, 110, -300, lean=-6)
            face(eyes="wide", mouth="o", brow=14)
            o.append(_visions(F(330), gy - 380 * sc, sc * 1.2, seed + 2, t, n=8, R=130))
            o.append(_spirit(F(330), gy - 380 * sc, sc * 0.9, seed + 3, t, op=0.6))
        elif name == "tribetell":
            p = stand(-6, -8)
            reach(p, 1, 100, -360, lean=-6)
            reach(p, -1, -60, -300, lean=-6)
            face(eyes="wide", mouth="o", brow=16)
            for j, dx in enumerate((-260, 230, 340)):
                xx = cx + sx * dx * sc
                if 30 * sc < xx < DW - 30 * sc:
                    pre.append((_man_icon if j % 2 else _woman_icon)(xx, gy - 84 * sc, sc * 2.4))
            bx, by = _onscreen_xy(W(-100, -480)[0], gy - 480 * sc, 90 * sc, DW, DH)
            o.append(_bubble(bx, by, 90 * sc, W(-20, -360), seed + 4, _c(bx, by, 90 * sc, "#fffdf6", 1.0) + _spirit(bx, by + 10 * sc, sc * 0.8, seed + 5, t)
                             + _visions(bx, by, sc * 0.4, seed + 6, t, n=5, R=120)))
        else:  # mourn4
            p = kneel(20, 20)
            reach(p, 1, 90, -150, lean=20)
            face(eyes="closed", mouth="frown", brow=18)
            fns = (lambda x, y, s: _skull(x, y + 4 * s, s * 0.8, 3),
                   lambda x, y, s: _leafbig(x, y, s * 0.6, 4),
                   lambda x, y, s: _cup(x, y + 10 * s, s * 0.8, 5),
                   lambda x, y, s: _moon(x - 8 * s, y, s * 0.6, 6, t) + _stars(x + 10 * s, y, s * 0.5, 7, t, n=3, r=30))
            icons(fns, t0=0.2, dt=0.6, x0=120, step=170)
            labs = ("MOURN", "HEAL", "CELEBRATE", "UNDERSTAND")
            xs = [F(120 + 170 * k_) for k_ in range(4)]
            lo, hi = min(xs), max(xs)
            if hi > DW - 85 * sc:
                xs = [x - (hi - (DW - 85 * sc)) for x in xs]
            if lo < 85 * sc:
                xs = [x + (85 * sc - lo) for x in xs]
            for k_, lb in enumerate(labs):
                if t > 0.2 + 0.6 * k_:
                    o.append(text(xs[k_], max(gy - 470 * sc, 100 * sc + 20) + 95 * sc, lb, int(17 * sc), INK))

    elif name == "mushstone":
        p = point()
        for j, dx in enumerate((230, 380)):
            xx = F(dx)
            if xx < DW - 60 * sc:
                pre.append(_mushstone(xx, gy, sc * (0.9 if j else 1.1), seed + 2 + j))

    elif name in ("thinkspiral", "whisper", "threecards"):
        if name == "thinkspiral":
            p = stand(4, 10)
            reach(p, 1, 20, -330, lean=4)
            face(eyes="open", mouth="o", brow=14, gaze=(2, -3))
            o.append(_spiral(hx, hy - 120 * sc, sc * 1.4, seed + 2, t))
            o.append(_visions(hx, hy - 120 * sc, sc * 0.6, seed + 3, t, n=5, R=140))
        elif name == "whisper":
            p = stand(10, 6)
            reach(p, 1, 30, -300, lean=10)
            face(eyes="squint", mouth="smile", brow=-10, gaze=(3, 0))
            o.append(_speech(W(90, -360)[0], gy - 380 * sc, sc * 0.8, seed + 2, "..."))
            o.append(_mushroom(F(260), gy, sc * 0.9, seed + 3, kind="psilo"))
            o.append(_speech(F(260), gy - 150 * sc, sc * 0.6, seed + 4, "?"))
        else:
            p = stand(0, 4)
            reach(p, 1, 70, -250, lean=0)
            reach(p, -1, -70, -250, lean=0)
            face(eyes="open", mouth="o", brow=10)
            icons((lambda x, y, s: _skull(x, y, s * 0.9, 3), lambda x, y, s: _ic_fire(x, y, s), lambda x, y, s: _spirit(x, y, s * 0.8, 4, t)), t0=0.2, dt=0.5, x0=160,
                  step=170)

    elif name == "phonefake":
        p = stand(6, 16)
        sw = math.sin(t * 6)
        reach(p, 1, 40, -250, lean=6)
        reach(p, -1, 30, -246 + 6 * sw, lean=6)
        face(eyes="squint", mouth="flat", brow=-10, gaze=(2, 4))
        bx, by = W(40, -256)
        o.append(_ic_phone(bx, by, sc * 0.9))
        cx2, cy2 = card_xy(330, -340, 120)
        o.append(_phonepost(cx2, cy2, sc, seed + 2, t))
        if t > 1.2:
            o.append(_tag(cx2, cy2, sc * 1.2, seed + 3, "FAKE", col="#ffd6d6"))

    # ============================================================ beer and civilization
    elif name in ("beervsbread", "farmforbeer", "feastgroup"):
        if name == "beervsbread":
            p = stand(0, 4)
            sw = math.sin(t * 2)
            reach(p, 1, 80, -250 + 20 * sw, lean=0)
            reach(p, -1, -80, -250 - 20 * sw, lean=0)
            face(eyes="open", mouth="o", brow=14)
            bx1, by1 = W(84, -270 + 20 * sw)
            bx2, by2 = W(-84, -270 - 20 * sw)
            o.append(_stonebowl(bx1, by1, sc, seed + 2))
            o.append(blob(circle_pts(bx2, by2, 40 * sc, 12, ry=24 * sc), seed + 3, "#d9a05a", 0.5, outline=INK, w=2.5 * sc))
            o.append(text(cx, gy - 420 * sc, "?", int(70 * sc), RED))
        elif name == "farmforbeer":
            p = stand(20, 16)
            reach(p, 1, 110, -140 + 20 * math.sin(t * 6), lean=20)
            face(eyes="squint", mouth="grin", brow=-6, gaze=(3, 3))
            hx2, hy2 = W(110, -140)
            o.append(ink([(hx2, hy2 - 40 * sc), (hx2 + sx * 30 * sc, hy2 + 40 * sc)], 6 * sc, seed + 2, amp=0.1, color=WOOD_D))
            bx, by = _onscreen_xy(W(-120, -480)[0], gy - 480 * sc, 80 * sc, DW, DH)
            o.append(_bubble(bx, by, 80 * sc, W(-20, -340), seed + 3, _c(bx, by, 80 * sc, "#fffdf6", 1.0) + _stonebowl(bx, by + 20 * sc, sc, seed + 4)))
        else:
            p = stand(-4, -6)
            reach(p, 1, 40, -360, lean=-4)
            face(eyes="closed", mouth="grin", brow=-8)
            bx, by = W(44, -370)
            o.append(_stonebowl(bx, by, sc * 0.8, seed + 2))
            for j, dx in enumerate((-260, -170, 200, 290)):
                xx = cx + sx * dx * sc
                if 30 * sc < xx < DW - 30 * sc:
                    pre.append((_man_icon if j % 2 else _woman_icon)(xx, gy - 84 * sc, sc * 2.4))
                    o.append(_stonebowl(xx + 20 * sc, gy - 210 * sc, sc * 0.4, seed + 10 + j))
            o.append(_hearts(cx, gy - 460 * sc, sc * 0.8, seed + 3, t, 3))

    elif name in ("beerpay", "poppyquestion"):
        p = stand(0, 6)
        reach(p, 1, 80, -250, lean=0)
        face(eyes="open", mouth="smile" if name == "beerpay" else "flat", brow=-2 if name == "beerpay" else 12)
        if name == "beerpay":
            jx, jy = W(84, -250)
            o.append(_pot(jx, jy + 40 * sc, sc * 0.7, seed + 2, col="#c9783e", fill=BEER))
            o.append(ink([(jx, jy - 20 * sc), (jx + sx * 50 * sc, jy - 90 * sc)], 3 * sc, seed + 3, amp=0.1, color="#c9a24a"))
            bx, by = card_xy(350, -360, 100)
            o.append(_card(bx, by, 100, sc, seed + 4, _woman_icon(bx, by + 10 * sc, sc * 2.0) + _pot(bx + 50 * sc, by + 60 * sc, sc * 0.4, seed + 5, fill=BEER)))
            o.append(_tag(bx, by + 140 * sc, sc * 0.9, seed + 6, "NINKASI"))
        else:
            bx, by = card_xy(350, -360, 110)
            o.append(_card(bx, by, 110, sc, seed + 2, _poppy(bx, by + 70 * sc, sc * 0.9, seed + 3, t, h=110)))
            o.append(_tag(bx, by + 150 * sc, sc * 0.9, seed + 4, "JOY PLANT?"))
            if t > 1.2:
                o.append(text(bx + 100 * sc, by - 90 * sc, "?", int(60 * sc), RED))

    elif name in ("bluelotus", "lotuswine"):
        p = stand(-4, 0)
        reach(p, 1, 60, -280, lean=-4)
        face(eyes="closed", mouth="smile", brow=-6)
        lx, ly = W(64, -290)
        o.append(_lotus(lx, ly, sc * 1.1, seed + 2, t))
        if name == "bluelotus":
            for j in range(4):
                xx = F(250 + 90 * j)
                if xx < DW - 50 * sc:
                    pre.append(_lotus(xx, gy - 380 * sc + (j % 2) * 40 * sc, sc * 0.8, seed + 3 + j, t))
        else:
            reach(p, -1, 50, -200, lean=-4)
            wx, wy = W(54, -200)
            o.append(_cup(wx, wy, sc * 0.7, seed + 4, fill="#8a2a3a"))
            o.append(_lotus(wx, wy - 40 * sc, sc * 0.5, seed + 5, t))
            o.append(_spiral(hx, hy - 100 * sc, sc * 0.8, seed + 6, t, col=LILY))

    elif name in ("shhh", "procession", "kykeondrink", "secretcut", "lightburst", "bustpair", "kykeonrecipe"):
        if name == "shhh":
            p = stand(6, 4)
            reach(p, 1, 10, -300, lean=6)
            face(eyes="squint", mouth="flat", brow=-6)
            o.append(text(W(80, -380)[0], gy - 400 * sc, "SHHH", int(40 * sc), INK))
        elif name == "procession":
            ph = t * 5
            p = pose(ll=20 * math.sin(ph), rl=-20 * math.sin(ph), lean=4, head=-2)
            reach(p, 1, 40, -380, lean=4)
            face(eyes="open", mouth="smile", brow=-2)
            A["dx"] = sx * (40 * t - 100) * sc
            tx, ty = W(44, -390)
            o.append(ink([(tx + A["dx"], ty + 40 * sc), (tx + A["dx"], ty - 20 * sc)], 8 * sc, seed + 2, amp=0.1, color=WOOD_D))
            o.append(_ic_fire(tx + A["dx"], ty - 40 * sc, sc * 0.7))
            for j in range(4):
                xx = cx + A["dx"] - sx * (110 + 90 * j) * sc
                if 30 * sc < xx < DW - 30 * sc:
                    hop = 4 * abs(math.sin(ph + j)) * sc
                    pre.append((_man_icon if j % 2 else _woman_icon)(xx, gy - 84 * sc - hop, sc * 2.3).replace("#9a7150", "#f6f1e6").replace("#e9a0b4", "#f6f1e6"))
        elif name == "kykeondrink":
            p = stand(-6, -10)
            reach(p, 1, 20, -300, lean=-6)
            reach(p, -1, 30, -296, lean=-6)
            face(eyes="closed", mouth="flat", brow=4)
            bx, by = W(26, -290)
            o.append(_cup(bx, by, sc * 0.8, seed + 2, tilt=-sx * 20))
            if t > 1.5:
                o.append(_spiral(hx, hy - 100 * sc, sc, seed + 3, t))
        elif name == "secretcut":
            p = stand(0, 4)
            reach(p, 1, 10, -300, lean=0)
            face(eyes="wide", mouth="flat", brow=20)
            bx, by = card_xy(330, -360, 110)
            inner = _speech(bx - 30 * sc, by - 10 * sc, sc * 0.9, seed + 3, "...") + _skull(bx + 50 * sc, by + 40 * sc, sc * 0.7, seed + 4)
            o.append(_card(bx, by, 110, sc, seed + 2, inner))
            o.append(_X((bx - 80 * sc, by - 80 * sc), (bx + 80 * sc, by + 80 * sc), sc * 0.8, seed + 5))
        elif name == "lightburst":
            p = pose(la=150, le=20, ra=150, re=20, ll=6, rl=-6, lean=-8, head=-14)
            face(eyes="closed", mouth="smile", brow=-8)
            for j in range(12):
                a = j * math.pi / 6 + t * 0.4
                o.append(ink([(hx + math.cos(a) * 80 * sc, hy + math.sin(a) * 80 * sc), (hx + math.cos(a) * 260 * sc, hy + math.sin(a) * 260 * sc)], 10 * sc, seed + j,
                             amp=0.1, color="#ffe9a8", opacity=0.7))
            o.append(_glow(hx, hy, 220 * sc, 0.4, "#fff3c4"))
            o.append('<g opacity="0.6">' + _skull(F(300), gy - 380 * sc, sc * 0.6, seed + 20) + '</g>')
            o.append(_X((F(300) - 50 * sc, gy - 430 * sc), (F(300) + 50 * sc, gy - 330 * sc), sc * 0.6, seed + 21))
        elif name == "bustpair":
            p = point()
            for j, (lb, dx) in enumerate((("PLATO", 220), ("CICERO", 380))):
                xx = F(dx)
                if xx < DW - 60 * sc:
                    pre.append(rect(xx - 40 * sc, gy - 160 * sc, xx + 40 * sc, gy, seed + 2 + j, "#e9e6df", INK, 3 * sc, 0.3))
                    pre.append(_c(xx, gy - 220 * sc, 46 * sc, "#e9e6df", 1.0, INK, 3 * sc))
                    if j == 0:
                        pre.append(blob(circle_pts(xx, gy - 186 * sc, 30 * sc, 10, ry=24 * sc), seed + 4, "#d9d4ca", 0.4, outline=INK, w=2 * sc))
                    o.append(text(xx, gy - 70 * sc, lb, int(20 * sc), INK))
        else:  # kykeonrecipe
            p = stand(4, 10)
            reach(p, 1, 70, -200, lean=4)
            face(eyes="open", mouth="o", brow=8)
            bx, by = W(74, -200)
            o.append(_cup(bx, by, sc * 0.8, seed + 2))
            def _ic_barley(x, y, s):
                return _ergotgrain(x, y, s * 0.6, 3).replace(ERGOT, "#e9c46a")
            def _ic_mint(x, y, s):
                return _leafbig(x, y, s * 0.8, 4, col="#6fcf7a")
            def _ic_drop(x, y, s):
                return blob([(x, y - 30 * s), (x + 20 * s, y + 4 * s), (x, y + 24 * s), (x - 20 * s, y + 4 * s)], 5, SEA, 0.3, outline=INK, w=2 * s)
            icons((_ic_barley, _ic_drop, _ic_mint), t0=0.2, dt=0.5, x0=280, step=150)

    # ============================================================ the stoned ape
    elif name in ("followherd", "dungmush", "mushroomhold", "mushroomeat", "mushroomvision", "dungsurprise"):
        if name == "followherd":
            ph = t * 5
            p = pose(ll=20 * math.sin(ph), rl=-20 * math.sin(ph), lean=14, head=0)
            reach(p, 1, 60, -260, lean=14)
            face(eyes="open", mouth="flat", brow=-4)
            A["dx"] = sx * (30 * t - 80) * sc
            pre.append(_herd(F(240) + A["dx"], gy, sc * 0.8, seed + 2, t, n=3, f=sx))
        elif name in ("dungmush", "dungsurprise"):
            p = stand(24, 26)
            reach(p, 1, 90, -120, lean=24)
            face(eyes="open" if name == "dungmush" else "wide", mouth="o" if name == "dungmush" else "wavy", brow=8 if name == "dungmush" else 24, gaze=(3, 4))
            dx_ = F(220)
            pre.append(_dung(dx_, gy, sc * 1.4, seed + 2))
            pre.append(_mushroom(dx_ - 20 * sc, gy - 40 * sc, sc * 0.7, seed + 3, kind="psilo"))
            pre.append(_mushroom(dx_ + 20 * sc, gy - 46 * sc, sc * 0.6, seed + 4, kind="psilo"))
            o.append(_stinklines(dx_, gy - 100 * sc, sc * 0.6, seed + 5, t, n=2))
            if name == "dungsurprise":
                bx, by = card_xy(380, -420, 90)
                o.append(_card(bx, by, 90, sc, seed + 6, _brainpic(bx, by, sc * 0.9, seed + 7, glow=1.0, t=t)))
                o.append(_arrow((dx_, gy - 160 * sc), (bx - 60 * sc, by + 60 * sc), 4 * sc, seed + 8))
        elif name == "mushroomhold":
            p = stand(-6, -4)
            reach(p, 1, 60, -300, lean=-6)
            face(eyes="open", mouth="smile", brow=-2)
            mx, my = W(64, -300)
            o.append(_mushroom(mx, my + 40 * sc, sc * 1.0, seed + 2, kind="psilo"))
            o.append(_spark(mx + 40 * sc, my - 30 * sc, sc * 0.7, seed + 3, t))
        elif name == "mushroomeat":
            p = stand(0, 6)
            reach(p, 1, 20, -290 + 10 * math.sin(t * 6), lean=0)
            face(eyes="closed", mouth="o" if (t % 0.6) < 0.3 else "flat", brow=0)
            mx, my = W(24, -296)
            o.append(_mushroom(mx, my + 30 * sc, sc * 0.6, seed + 2, kind="psilo"))
            for j in range(min(6, int(t / 0.6) + 1)):
                o.append(_c(F(-200 + 40 * j), gy - 10 * sc, 8 * sc, PSILO, 1.0, INK, 1.4 * sc))
        else:  # mushroomvision
            p = stand(-6, -12)
            reach(p, 1, 100, -320, lean=-6)
            face(eyes="wide", mouth="grin", brow=10)
            o.append(_visions(hx, hy - 90 * sc, sc * 0.9, seed + 2, t, n=6, R=150))
            if t > 1.5:
                o.append(_speech(W(80, -400)[0], gy - 430 * sc, sc * 0.8, seed + 3, "!"))
                o.append(_hearts(F(300), gy - 300 * sc, sc * 0.7, seed + 4, t, 2))

    else:
        A["face"] = dict(eyes="open", mouth="smile", brow=0)

    if p is not None:
        A["pose"] = mix_pose(base, p, k)
    return _finish(A, pre, o)
