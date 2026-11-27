# -*- coding: utf-8 -*-
"""Acting for "How Did Cavemen Survive Injuries Without Doctors?" (the
storyteller cut, the funny one): every sentence acted out - the slip and the
crack, the chimps with their insects, Rakus the orangutan and his leaf bandage,
washing and pressing a cut, yarrow, the bitter Neanderthal plants, Otzi's
fungus, ant stitches, honey and the Egyptian fresh-meat cure, spider webs and
moss, the splint and the six boring weeks, the rodeo Neanderthals, infection,
Shanidar, the Liang Tebo amputation, obsidian and the holes in skulls.

Same contract as inkline_acting.action(). Pure functions of time and seed.
Cartoon, not gory: a cut is a red line, a broken bone is a white bone with a
crack, and nobody bleeds more than a few drops.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, RED, pose, mix_pose, ease
from inkline_acting import _base, _ramp, _clamp, reach
from inkline_acting_pleasure import (_W, _hearts, _bone, _stars, _drops, _sit, _bowl, BONE, BONE_D, WOOD, WOOD_D, WATER, GOLD)
from inkline_acting_afterdeath import _c, _e, _bubble, _arrow, _glow, _clockface
from inkline_acting_pleasure2 import (_X, _spark, _puffs, _dirt, _magnifier, _scroll, _speech, _finish, STONE, STONE_D, PAPYRUS)
from inkline_acting_sleep import (_campfire, _swarm, _tick, _snap, _lying, _moon, LEAF, LEAF_D)
from inkline_acting_toilet import (_leaf_big, _pot, _pebble)

BLOOD = "#d8463a"
CUT = "#c8323a"
SICK, SICK_D = "#9fd06a", "#5e8f3a"
HONEY, HONEY_D = "#f2b632", "#c4861a"
MEAT, MEAT_D = "#e88a8a", "#b85a5e"
LINEN, LINEN_D = "#f4efe2", "#cfc6ae"
MOSS, MOSS_D = "#6f9a3e", "#476a26"
CHIMP, CHIMP_D, CHIMP_F = "#4a3c34", "#2e2520", "#c9a98a"
ORANG, ORANG_D, ORANG_F = "#c8632a", "#8a3f18", "#5c3b2a"
FUNGUS, FUNGUS_D = "#c9a679", "#8a6a44"
OBSID = "#2a2733"
STEEL, STEEL_D = "#d7dde2", "#8d979f"
BISON, BISON_D = "#7a5232", "#4e3220"
ANT = "#2a2024"
YARROW = "#fbf8ee"
HIDE, HIDE_D = "#b98a5a", "#8a5f36"


# ------------------------------------------------------------------ props
def _cut(x, y, s, seed, L=60, rot=-20, healed=0.0, drops=True, t=0.0):
    """A cartoon cut: a short red line with two little drops (healed -> a pale scar)."""
    a = math.radians(rot)
    dx, dy = math.cos(a) * L / 2 * s, math.sin(a) * L / 2 * s
    col = BLOOD if healed < 0.5 else "#e9b4a8"
    o = [ink([(x - dx, y - dy), (x, y + 2 * s), (x + dx, y + dy)], (7 - 4 * healed) * s, seed, amp=0.3, color=col)]
    if drops and healed < 0.3:
        for j in range(2):
            u = (t * 0.8 + j * 0.5) % 1.0
            o.append(blob(circle_pts(x + (j - 0.5) * 18 * s, y + 10 * s + 30 * u * s, 4 * s, 8, ry=6 * s), seed + j, BLOOD, 0.2, opacity=1 - u))
    return "".join(o)


def _bonepic(x, y, s, seed, crack=0.0, healed=0.0, cut=False, rot=0.0, L=150):
    """A long white bone. crack: a red zigzag; healed: a fat lump of new bone round the middle; cut: the far end sliced clean."""
    a = math.radians(rot)
    ux, uy = math.cos(a), math.sin(a)
    h = L / 2 * s
    p0 = (x - ux * h, y - uy * h)
    p1 = (x + ux * h * (0.55 if cut else 1.0), y + uy * h * (0.55 if cut else 1.0))
    o = []
    if cut:
        o.append(ink([p0, p1], 22 * s, seed, amp=0.3, color=INK))
        o.append(ink([p0, p1], 15 * s, seed + 1, amp=0.3, color=BONE))
        o.append(blob(circle_pts(p0[0], p0[1], 20 * s, 10), seed + 2, BONE, 0.4, outline=INK, w=3 * s))
        nx, ny = -uy, ux
        o.append(ink([(p1[0] + nx * 13 * s, p1[1] + ny * 13 * s), (p1[0] - nx * 13 * s, p1[1] - ny * 13 * s)], 4 * s, seed + 3, amp=0.1, color=INK))
        o.append(blob(circle_pts(p1[0], p1[1], 13 * s, 12), seed + 4, "#f6eedb", 0.2, outline=BONE_D, w=2 * s))
        return "".join(o)
    o.append(_bone(p0, p1, s * 2.4, seed))
    if healed > 0:
        o.append(blob(circle_pts(x, y, 26 * s * healed, 14, ry=17 * s * healed), seed + 5, "#f3e6c2", 0.6, outline=INK, w=3 * s))
    if crack > 0:
        nx, ny = -uy, ux
        pts = []
        for j in range(5):
            u = -1 + j / 2.0
            pts.append((x + nx * u * 12 * s + ux * (6 if j % 2 else -6) * s * crack, y + ny * u * 12 * s + uy * (6 if j % 2 else -6) * s * crack))
        o.append(ink(pts, 4 * s, seed + 6, amp=0.1, color=CUT if healed < 0.6 else "#d9c39a", sharp=True))
    return "".join(o)


def _icon_card(x, y, s, seed, fn, crossed=False, op=1.0):
    o = ['<g opacity="%.2f">' % op, _c(x, y, 70 * s, "#fffdf6", 1.0, INK, 3 * s), fn(x, y, s), '</g>']
    if crossed:
        o.append(_X((x - 55 * s, y - 55 * s), (x + 55 * s, y + 55 * s), s, seed))
    return "".join(o)


def _ic_hospital(x, y, s):
    return (rect(x - 40 * s, y - 34 * s, x + 40 * s, y + 40 * s, 1, "#eef2f6", INK, 3 * s, 0.3)
            + rect(x - 8 * s, y - 24 * s, x + 8 * s, y + 18 * s, 2, RED, None, 0, 0.2)
            + rect(x - 22 * s, y - 11 * s, x + 22 * s, y + 5 * s, 3, RED, None, 0, 0.2))


def _ic_pill(x, y, s):
    return ('<g transform="rotate(-35 %.1f %.1f)">' % (x, y)
            + rect(x - 36 * s, y - 15 * s, x, y + 15 * s, 4, "#f4f4f4", INK, 3 * s, 0.2)
            + rect(x, y - 15 * s, x + 36 * s, y + 15 * s, 5, "#e66f5c", INK, 3 * s, 0.2) + '</g>')


def _ic_doctor(x, y, s):
    return (_c(x, y - 16 * s, 18 * s, "#f3d9bf", 1.0, INK, 2.5 * s)
            + blob([(x - 30 * s, y + 40 * s), (x - 24 * s, y + 6 * s), (x + 24 * s, y + 6 * s), (x + 30 * s, y + 40 * s)], 6, "#ffffff", 0.3, outline=INK, w=2.5 * s)
            + ink([(x - 10 * s, y + 8 * s), (x - 12 * s, y + 26 * s), (x, y + 32 * s), (x + 12 * s, y + 26 * s), (x + 10 * s, y + 8 * s)], 2.5 * s, 7, amp=0.2, color="#6a7a8a"))


def _ic_needle(x, y, s):
    return (ink([(x - 34 * s, y + 30 * s), (x + 30 * s, y - 30 * s)], 4 * s, 8, amp=0.1, color=STEEL_D)
            + ink([(x + 26 * s, y - 26 * s), (x + 10 * s, y - 40 * s), (x - 10 * s, y - 20 * s), (x - 20 * s, y + 10 * s)], 2 * s, 9, amp=0.4, color="#3f6fb0"))


def _ic_cast(x, y, s):
    return ('<g transform="rotate(-20 %.1f %.1f)">' % (x, y)
            + rect(x - 18 * s, y - 40 * s, x + 18 * s, y + 40 * s, 10, "#ffffff", INK, 3 * s, 0.4)
            + ink([(x - 18 * s, y - 10 * s), (x + 18 * s, y - 4 * s)], 2 * s, 11, amp=0.2, color="#c9c9c9")
            + ink([(x - 18 * s, y + 14 * s), (x + 18 * s, y + 20 * s)], 2 * s, 12, amp=0.2, color="#c9c9c9") + '</g>')


def _ic_germ(x, y, s):
    o = [blob(circle_pts(x, y, 30 * s, 14), 13, SICK, 1.6, outline=INK, w=3 * s)]
    for j in range(7):
        a = j * 0.9
        o.append(ink([(x + math.cos(a) * 30 * s, y + math.sin(a) * 30 * s), (x + math.cos(a) * 44 * s, y + math.sin(a) * 44 * s)], 3 * s, 14 + j, amp=0.2, color=SICK_D))
    o.append(_c(x - 9 * s, y - 4 * s, 5 * s, INK))
    o.append(_c(x + 9 * s, y - 4 * s, 5 * s, INK))
    o.append(ink([(x - 10 * s, y + 12 * s), (x, y + 6 * s), (x + 10 * s, y + 12 * s)], 3 * s, 21, amp=0.2))
    return "".join(o)


def _ic_phone(x, y, s):
    return (rect(x - 22 * s, y - 40 * s, x + 22 * s, y + 40 * s, 30, "#3b3a44", INK, 3 * s, 0.3)
            + rect(x - 17 * s, y - 32 * s, x + 17 * s, y + 28 * s, 31, "#9fd2ee", INK, 1.5 * s, 0.2))


def _ic_book(x, y, s):
    return (blob([(x - 40 * s, y - 30 * s), (x, y - 20 * s), (x + 40 * s, y - 30 * s), (x + 40 * s, y + 30 * s), (x, y + 40 * s), (x - 40 * s, y + 30 * s)], 32, "#fffdf6",
                 0.3, outline=INK, w=3 * s, sharp=True)
            + ink([(x, y - 20 * s), (x, y + 40 * s)], 3 * s, 33, amp=0.1) + rect(x - 44 * s, y + 30 * s, x + 44 * s, y + 38 * s, 34, "#c9584a", INK, 2 * s, 0.1))


def _ic_school(x, y, s):
    return (rect(x - 40 * s, y - 10 * s, x + 40 * s, y + 40 * s, 35, "#e9c39f", INK, 3 * s, 0.3)
            + blob([(x - 48 * s, y - 10 * s), (x, y - 44 * s), (x + 48 * s, y - 10 * s)], 36, "#c9584a", 0.3, outline=INK, w=3 * s, sharp=True)
            + rect(x - 10 * s, y + 14 * s, x + 10 * s, y + 40 * s, 37, "#8a5f36", INK, 2 * s, 0.1))


def _ic_ear(x, y, s):
    return (blob(circle_pts(x, y, 26 * s, 14, ry=38 * s), 38, "#f3d9bf", 0.6, outline=INK, w=3 * s)
            + ink([(x - 6 * s, y - 20 * s), (x + 10 * s, y - 10 * s), (x - 2 * s, y + 6 * s)], 3 * s, 39, amp=0.3))


def _icon_row(o, cx, gy, sc, seed, t, fns, crossed=None, t0=0.15, gap=0.6):
    for j, fn in enumerate(fns):
        tj = t0 + gap * j
        if t > tj:
            a = ease(_clamp((t - tj) / 0.25, 0, 1))
            x = cx + (j - (len(fns) - 1) / 2.0) * 230 * sc
            y = max(gy - 470 * sc, 100 * sc + 20)
            o.append(_icon_card(x, y, sc * 1.1 * max(a, 0.05), seed + 10 * j, fn, crossed=(t > tj + 0.3) if crossed is None else crossed[j] and t > tj + 0.3, op=a))


def _ic_bandage(x, y, s):
    return ('<g transform="rotate(30 %.1f %.1f)">' % (x, y)
            + rect(x - 40 * s, y - 14 * s, x + 40 * s, y + 14 * s, 22, "#f2c9a0", INK, 3 * s, 0.3)
            + rect(x - 12 * s, y - 14 * s, x + 12 * s, y + 14 * s, 23, "#f8e7d2", INK, 2 * s, 0.2) + '</g>')


def _chimp(x, gy, s, seed, t, f=1, arm=0.0, col=CHIMP, dark=CHIMP_D, facec=CHIMP_F, sitting=True, wound=False, leaf=False):
    """A sitting ape facing f. arm 0..1 lifts the near hand to its own face/arm."""
    o = []
    by = gy - 90 * s
    o.append(blob(circle_pts(x, by, 62 * s, 16, ry=80 * s), seed, col, 1.0, outline=INK, w=3 * s))
    for d in (-1, 1):
        o.append(blob(circle_pts(x + d * 40 * s, gy - 18 * s, 40 * s, 12, ry=20 * s), seed + 3 + d, col, 0.6, outline=INK, w=3 * s))
    hx, hy = x + f * 30 * s, by - 112 * s
    o.append(blob(circle_pts(hx, hy, 48 * s, 16, ry=44 * s), seed + 1, col, 0.8, outline=INK, w=3 * s))
    o.append(blob(circle_pts(hx + f * 16 * s, hy + 6 * s, 30 * s, 14, ry=28 * s), seed + 2, facec, 0.5, outline=INK, w=2 * s))
    o.append(_c(hx + f * 8 * s, hy - 4 * s, 4.5 * s, INK))
    o.append(_c(hx + f * 26 * s, hy - 4 * s, 4.5 * s, INK))
    o.append(ink([(hx + f * 8 * s, hy + 18 * s), (hx + f * 26 * s, hy + 18 * s)], 2.5 * s, seed + 5, amp=0.3))
    if wound:
        o.append(_cut(hx + f * 2 * s, hy + 14 * s, s * 0.7, seed + 6, L=40, rot=70, drops=False))
    if leaf:
        o.append(blob(circle_pts(hx + f * 4 * s, hy + 14 * s, 18 * s, 10, ry=14 * s), seed + 7, LEAF, 1.2, outline=LEAF_D, w=2 * s))
    # arms
    sx0, sy0 = x + f * 40 * s, by - 50 * s
    tx = sx0 + f * (60 - 50 * arm) * s
    ty = sy0 + (60 - 150 * arm) * s
    ex, ey = (sx0 + tx) / 2 + f * 30 * s, (sy0 + ty) / 2 + 10 * s
    o.append(ink([(sx0, sy0), (ex, ey), (tx, ty)], 18 * s, seed + 8, amp=0.4, color=INK))
    o.append(ink([(sx0, sy0), (ex, ey), (tx, ty)], 12 * s, seed + 9, amp=0.4, color=col))
    o.append(_c(tx, ty, 10 * s, facec, 1.0, INK, 2 * s))
    bx = x - f * 40 * s
    o.append(ink([(bx, by - 50 * s), (bx - f * 20 * s, by + 10 * s), (bx - f * 4 * s, gy - 34 * s)], 16 * s, seed + 10, amp=0.4, color=INK))
    o.append(ink([(bx, by - 50 * s), (bx - f * 20 * s, by + 10 * s), (bx - f * 4 * s, gy - 34 * s)], 10 * s, seed + 11, amp=0.4, color=col))
    return "".join(o), (tx, ty), (hx, hy)


def _insect(x, y, s, seed, op=1.0):
    return ('<g opacity="%.2f">' % op + _e(x, y, 9 * s, 6 * s, "#6a8a3a", 1.0, INK, 1.5 * s)
            + ink([(x - 6 * s, y - 4 * s), (x - 14 * s, y - 12 * s)], 1.5 * s, seed, amp=0.2)
            + ink([(x + 6 * s, y - 4 * s), (x + 14 * s, y - 12 * s)], 1.5 * s, seed + 1, amp=0.2) + '</g>')


def _ant_big(x, y, s, seed, rot=0.0, body=True, bite=0.0):
    """A big ant seen from above; its jaws open (bite 0) or clamped (bite 1)."""
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)]
    o.append(_e(x, y, 13 * s, 11 * s, ANT))
    jo = (1 - bite) * 10
    for d in (-1, 1):
        o.append(ink([(x + 8 * s, y + d * 6 * s), (x + 24 * s, y + d * (10 + jo) * s), (x + 30 * s, y + d * (2 + jo * 0.4) * s)], 4 * s, seed + d, amp=0.1, color=ANT))
    if body:
        o.append(_e(x - 22 * s, y, 10 * s, 7 * s, ANT))
        o.append(_e(x - 48 * s, y, 20 * s, 14 * s, ANT))
        for j in range(3):
            for d in (-1, 1):
                o.append(ink([(x - 22 * s + (j - 1) * 8 * s, y), (x - 26 * s + (j - 1) * 12 * s, y + d * 26 * s)], 2.5 * s, seed + 10 + j * 2 + d, amp=0.2, color=ANT))
        o.append(ink([(x + 6 * s, y - 8 * s), (x + 20 * s, y - 26 * s)], 2 * s, seed + 30, amp=0.3, color=ANT))
        o.append(ink([(x + 6 * s, y + 8 * s), (x + 20 * s, y + 26 * s)], 2 * s, seed + 31, amp=0.3, color=ANT))
    o.append('</g>')
    return "".join(o)


def _yarrow(x, gy, s, seed, h=170):
    o = [ink([(x, gy), (x + 4 * s, gy - h * 0.5 * s), (x, gy - h * s)], 4 * s, seed, amp=0.4, color=LEAF_D)]
    for j in range(3):
        yy = gy - (40 + 40 * j) * s
        for d in (-1, 1):
            o.append(ink([(x, yy), (x + d * 30 * s, yy - 14 * s)], 3 * s, seed + j * 2 + d, amp=0.6, color=LEAF))
    r = random.Random(seed)
    for j in range(9):
        o.append(_c(x + r.uniform(-28, 28) * s, gy - h * s - r.uniform(-6, 14) * s, 8 * s, YARROW, 1.0, INK, 1.5 * s))
    return "".join(o)


def _tooth(x, y, s, seed, plaque=True):
    o = [blob([(x - 30 * s, y - 40 * s), (x + 30 * s, y - 40 * s), (x + 34 * s, y), (x + 18 * s, y + 10 * s), (x + 14 * s, y + 60 * s), (x + 4 * s, y + 20 * s),
               (x - 4 * s, y + 20 * s), (x - 14 * s, y + 60 * s), (x - 18 * s, y + 10 * s), (x - 34 * s, y)], seed, "#fbf7ea", 0.6, outline=INK, w=3 * s)]
    if plaque:
        o.append(blob([(x - 30 * s, y - 8 * s), (x + 32 * s, y - 6 * s), (x + 20 * s, y + 12 * s), (x - 20 * s, y + 12 * s)], seed + 1, "#d9c27a", 0.8, outline=None))
        r = random.Random(seed)
        for j in range(6):
            o.append(_c(x + r.uniform(-24, 24) * s, y + r.uniform(-4, 8) * s, 3 * s, (LEAF, YARROW, "#e9c94a")[j % 3], 1.0, INK, 0.8 * s))
    return "".join(o)


def _fungus(x, y, s, seed, rot=0.0):
    return ('<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)
            + blob([(x - 30 * s, y), (x - 24 * s, y - 20 * s), (x, y - 26 * s), (x + 24 * s, y - 20 * s), (x + 30 * s, y), (x, y + 6 * s)], seed, FUNGUS, 0.6,
                   outline=INK, w=2.5 * s)
            + ink([(x - 22 * s, y - 8 * s), (x + 22 * s, y - 8 * s)], 2 * s, seed + 1, amp=0.4, color=FUNGUS_D) + '</g>')


def _honeypot(x, y, s, seed, t=0.0, bees=True):
    o = [_pot(x, y, s * 0.9, seed, col="#d9a061", fill=HONEY)]
    d = (t * 0.7) % 1.0
    o.append(blob(circle_pts(x + 30 * s, y - 70 * s + 40 * d * s, 6 * s, 8, ry=9 * s), seed + 1, HONEY, 0.2, outline=HONEY_D, w=1.5 * s))
    if bees:
        for j in range(2):
            a = t * 3 + j * 3
            bx, by = x + math.cos(a) * 70 * s, y - 120 * s + math.sin(a * 1.4) * 30 * s
            o.append(_e(bx, by, 10 * s, 7 * s, "#f2c94c", 1.0, INK, 1.5 * s))
            o.append(ink([(bx - 3 * s, by - 7 * s), (bx - 3 * s, by + 7 * s)], 2.5 * s, seed + 3 + j, amp=0.1))
            o.append(_e(bx + 2 * s, by - 10 * s, 6 * s, 4 * s, "#ffffff", 0.8, INK, 1 * s))
    return "".join(o)


def _meat(x, y, s, seed, rot=0.0):
    return ('<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)
            + blob(circle_pts(x, y, 34 * s, 14, ry=20 * s), seed, MEAT, 1.2, outline=INK, w=2.5 * s)
            + ink([(x - 18 * s, y - 4 * s), (x + 14 * s, y + 4 * s)], 3 * s, seed + 1, amp=0.6, color="#fff1ea") + '</g>')


def _strip(x, y, s, seed, rot=0.0, L=70, honey=True):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y), rect(x - L / 2 * s, y - 9 * s, x + L / 2 * s, y + 9 * s, seed, LINEN, INK, 2 * s, 0.3)]
    if honey:
        for j in range(4):
            o.append(_c(x + (j - 1.5) * 14 * s, y, 3.5 * s, HONEY, 0.9))
    o.append('</g>')
    return "".join(o)


def _web(x, y, s, seed, R=70, spider=True, t=0.0, angry=False):
    o = []
    for j in range(8):
        a = j * math.pi / 4
        o.append(ink([(x, y), (x + math.cos(a) * R * s, y + math.sin(a) * R * s)], 1.6 * s, seed + j, amp=0.2, color="#9a9aa6"))
    for rr in (0.3, 0.55, 0.8):
        pts = [(x + math.cos(j * math.pi / 4) * R * rr * s, y + math.sin(j * math.pi / 4) * R * rr * s) for j in range(8)]
        o.append(ink(pts, 1.3 * s, seed + 20 + int(rr * 10), closed=True, amp=0.2, color="#9a9aa6"))
    if spider:
        sy_ = y - R * s - 40 * s + 10 * math.sin(t * 3) * s
        o.append(ink([(x, y - R * s - 80 * s), (x, sy_)], 1.2 * s, seed + 40, amp=0.1, color="#6a6a76"))
        o.append(_c(x, sy_, 12 * s, ANT))
        for j in range(4):
            for d in (-1, 1):
                o.append(ink([(x, sy_), (x + d * 16 * s, sy_ - 8 * s + j * 6 * s), (x + d * 22 * s, sy_ + j * 6 * s)], 1.6 * s, seed + 50 + j * 2 + d, amp=0.2, color=ANT))
        ey = sy_ - 2 * s
        if angry:
            o.append(ink([(x - 8 * s, ey - 6 * s), (x - 2 * s, ey - 2 * s)], 2 * s, seed + 60, amp=0.1, color="#ffffff"))
            o.append(ink([(x + 8 * s, ey - 6 * s), (x + 2 * s, ey - 2 * s)], 2 * s, seed + 61, amp=0.1, color="#ffffff"))
        o.append(_c(x - 4 * s, ey, 2.2 * s, "#ffffff"))
        o.append(_c(x + 4 * s, ey, 2.2 * s, "#ffffff"))
    return "".join(o)


def _moss(x, y, s, seed, w=60):
    r = random.Random(seed)
    o = [blob(circle_pts(x, y, w * s, 16, ry=w * 0.45 * s), seed, MOSS, 1.6, outline=INK, w=2.5 * s)]
    for j in range(10):
        o.append(_c(x + r.uniform(-w, w) * 0.8 * s, y + r.uniform(-w, w) * 0.3 * s, 5 * s, "#8fbf55", 1.0))
    return "".join(o)


def _sticks(x0, y0, x1, y1, s, seed, wraps=3):
    """A splint: two straight sticks along a limb, tied with hide strips."""
    a = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(a), math.cos(a)
    o = []
    for d in (-1, 1):
        o.append(ink([(x0 + nx * d * 16 * s, y0 + ny * d * 16 * s), (x1 + nx * d * 16 * s, y1 + ny * d * 16 * s)], 9 * s, seed + d, amp=0.3, color=INK))
        o.append(ink([(x0 + nx * d * 16 * s, y0 + ny * d * 16 * s), (x1 + nx * d * 16 * s, y1 + ny * d * 16 * s)], 5.5 * s, seed + 2 + d, amp=0.3, color=WOOD))
    for j in range(wraps):
        u = (j + 0.5) / wraps
        mx, my = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        o.append(ink([(mx + nx * 22 * s, my + ny * 22 * s), (mx - nx * 22 * s, my - ny * 22 * s)], 7 * s, seed + 10 + j, amp=0.2, color=HIDE_D))
    return "".join(o)


def _crutch(x, gy, s, seed, top=-260):
    return (ink([(x, gy), (x, gy + top * s)], 8 * s, seed, amp=0.3, color=INK) + ink([(x, gy), (x, gy + top * s)], 5 * s, seed + 1, amp=0.3, color=WOOD)
            + ink([(x - 24 * s, gy + top * s), (x + 24 * s, gy + top * s)], 9 * s, seed + 2, amp=0.2, color=WOOD_D))


def _skull(x, y, s, seed, hole=0.0, healed=0.0, rot=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         blob(circle_pts(x, y - 10 * s, 50 * s, 18, ry=46 * s), seed, BONE, 0.5, outline=INK, w=3 * s),
         blob([(x - 30 * s, y + 20 * s), (x + 30 * s, y + 20 * s), (x + 24 * s, y + 52 * s), (x - 24 * s, y + 52 * s)], seed + 1, BONE, 0.4, outline=INK, w=3 * s),
         _e(x - 18 * s, y + 6 * s, 12 * s, 14 * s, INK), _e(x + 18 * s, y + 6 * s, 12 * s, 14 * s, INK),
         blob([(x, y + 22 * s), (x - 6 * s, y + 32 * s), (x + 6 * s, y + 32 * s)], seed + 2, INK, 0.1)]
    for j in range(5):
        o.append(ink([(x - 20 * s + j * 10 * s, y + 40 * s), (x - 20 * s + j * 10 * s, y + 50 * s)], 1.6 * s, seed + 3 + j, amp=0.1))
    if hole > 0:
        hx, hy = x + 10 * s, y - 34 * s
        o.append(_e(hx, hy, 14 * s * hole, 11 * s * hole, "#3a2f2a", 1.0, INK, 2 * s))
        if healed > 0:
            o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="none" stroke="%s" stroke-width="%.1f" opacity="%.2f"/>'
                     % (hx, hy, 18 * s * hole, 15 * s * hole, "#f8f0d8", 5 * s, healed))
    o.append('</g>')
    return "".join(o)


def _blade(x, y, s, seed, rot=0.0, kind="obsidian"):
    col, edge = (OBSID, "#6a6a80") if kind == "obsidian" else (STEEL, STEEL_D)
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)]
    if kind == "obsidian":
        o.append(blob([(x - 40 * s, y + 6 * s), (x - 20 * s, y - 14 * s), (x + 30 * s, y - 10 * s), (x + 56 * s, y), (x + 20 * s, y + 12 * s)], seed, col, 0.5,
                      outline=INK, w=2.5 * s, sharp=True))
        o.append(ink([(x - 20 * s, y - 6 * s), (x + 30 * s, y - 4 * s)], 2.5 * s, seed + 1, amp=0.1, color="#a8a8c8"))
    else:
        o.append(rect(x - 50 * s, y - 5 * s, x + 6 * s, y + 5 * s, seed, STEEL_D, INK, 2 * s, 0.1))
        o.append(blob([(x + 6 * s, y - 6 * s), (x + 50 * s, y - 2 * s), (x + 56 * s, y + 4 * s), (x + 6 * s, y + 6 * s)], seed + 1, STEEL, 0.2, outline=INK, w=2 * s,
                      sharp=True))
    o.append('</g>')
    return "".join(o)


def _bison(x, gy, s, seed, t, f=1, charge=1.0):
    bob = 6 * math.sin(t * 14) * s * charge
    o = []
    by = gy - 120 * s + bob
    for j, lx in enumerate((-70, -40, 50, 80)):
        ph = t * 14 + j * 1.6
        o.append(ink([(x + f * lx * s, by + 30 * s), (x + f * (lx + 12 * math.sin(ph) * charge) * s, gy)], 12 * s, seed + j, amp=0.3, color=BISON_D))
    o.append(blob(circle_pts(x, by, 110 * s, 18, ry=62 * s), seed + 5, BISON, 1.4, outline=INK, w=3 * s))
    o.append(blob(circle_pts(x + f * 50 * s, by - 34 * s, 70 * s, 14, ry=56 * s), seed + 6, BISON_D, 1.6, outline=INK, w=3 * s))
    hx, hy = x + f * 120 * s, by + 4 * s
    o.append(blob(circle_pts(hx, hy, 40 * s, 14, ry=34 * s), seed + 7, BISON_D, 0.8, outline=INK, w=3 * s))
    o.append(ink([(hx - f * 10 * s, hy - 28 * s), (hx + f * 6 * s, hy - 58 * s), (hx + f * 26 * s, hy - 62 * s)], 7 * s, seed + 8, amp=0.2, color="#efe6cf"))
    o.append(_c(hx + f * 14 * s, hy - 6 * s, 5 * s, "#ffffff"))
    o.append(_c(hx + f * 15 * s, hy - 6 * s, 2.5 * s, INK))
    for j in range(2):
        v = (t * 2 + j * 0.5) % 1.0
        o.append(_c(hx + f * 46 * s, hy + 6 * s - 10 * j * s, (8 + 10 * v) * s, "#ffffff", 0.7 * (1 - v)))
    return "".join(o)


def _skeleton_pit(x, gy, s, seed, missing_foot=False, splint=False, t=0.0, u=1.0):
    """Bones lying in a dug pit seen from the side (head at left)."""
    o = [blob(circle_pts(x, gy + 6 * s, 260 * s, 20, ry=46 * s), seed, "#9a7150", 0.6, outline=INK, w=3 * s)]
    g = '<g opacity="%.2f">' % (0.25 + 0.75 * u)
    yy = gy - 4 * s
    g += _skull(x - 190 * s, yy - 26 * s, s * 0.5, seed + 1, rot=-90)
    g += _bone((x - 160 * s, yy), (x - 30 * s, yy), s * 1.3, seed + 2)
    for j in range(4):
        g += ink([(x - 140 * s + j * 26 * s, yy - 16 * s), (x - 140 * s + j * 26 * s, yy + 14 * s)], 3 * s, seed + 3 + j, amp=0.2, color=BONE_D)
    g += _bone((x - 30 * s, yy - 8 * s), (x + 70 * s, yy - 14 * s), s * 1.5, seed + 9)
    g += _bone((x - 30 * s, yy + 8 * s), (x + 70 * s, yy + 12 * s), s * 1.5, seed + 10)
    g += _bone((x + 70 * s, yy - 14 * s), (x + 170 * s, yy - 16 * s), s * 1.4, seed + 11)
    if missing_foot:
        g += _bone((x + 70 * s, yy + 12 * s), (x + 110 * s, yy + 13 * s), s * 1.4, seed + 12)
        g += _c(x + 116 * s, yy + 13 * s, 10 * s, "#f6eedb", 1.0, BONE_D, 2 * s)
    else:
        g += _bone((x + 70 * s, yy + 12 * s), (x + 170 * s, yy + 14 * s), s * 1.4, seed + 12)
    g += blob(circle_pts(x + 190 * s, yy - 16 * s, 14 * s, 10, ry=9 * s), seed + 13, BONE, 0.4, outline=INK, w=2 * s)
    if not missing_foot:
        g += blob(circle_pts(x + 190 * s, yy + 14 * s, 14 * s, 10, ry=9 * s), seed + 14, BONE, 0.4, outline=INK, w=2 * s)
    if splint:
        g += _sticks(x - 120 * s, yy - 50 * s, x - 40 * s, yy - 50 * s, s * 0.8, seed + 20)
    g += '</g>'
    o.append(g)
    return "".join(o)


def _card(x, y, s, seed, content, R=95):
    return _c(x, y, R * s, "#fffdf6", 1.0, INK, 3 * s) + content


# ------------------------------------------------------------------ poses
def _lie(A, base, k, sc, sx, legs=None, arms=None, eyes="closed", mouth="o", lift=0.0):
    return _lying(A, base, k, sc, sx, lift=lift, legs=legs, arms=arms, eyes=eyes, mouth=mouth)


def _kneel(lean=30, head=24):
    return pose(ll=100, lk=-118, rl=90, rk=-100, lean=lean, head=head)


def _leg_xy(cx, gy, sc, sx):
    """Where the shin of a figure lying by _lie() roughly is (start, end) in world space."""
    return (cx + sx * 60 * sc, gy - 18 * sc), (cx + sx * 150 * sc, gy - 14 * sc)


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    A = _base(base)
    k = _ramp(secs)
    t = secs
    o, pre = [], []
    W = lambda px, py, dy=0.0: _W(cx, gy, sc, sx, px, py, dy)  # noqa: E731
    F = lambda dxx: cx + sx * dxx * sc  # noqa: E731   x in front of the figure
    px_ = partner_x if partner_x is not None else F(260)
    pf = 1 if px_ >= cx else -1          # which side the partner is on
    # stand where the job is: at the lying partner's feet, or beside a standing one
    NEAR = {"pullleg": 260, "splint": 250, "drawsplint": 250, "bringfood": 240, "stayside": 220,
            "carefeed": 170, "carekid": 160, "rawmeat": 170, "honeyplaster": 170, "helpwalk": 230}
    shift = 0.0
    if name in NEAR and partner_x is not None:
        shift = (px_ - pf * NEAR[name] * sc) - cx
        cx = cx + shift

    def pain_drops(dy=0.0, rate=1.5):
        hx, hy = W(0, -330, dy)
        o.append(_drops(hx, hy, sc, seed + 90, t * rate))

    # ============================================================ the accident
    if name == "slipfall":
        u = ease(_clamp((t - 0.55) / 0.35, 0, 1))
        pre.append(blob(circle_pts(cx + sx * 10 * sc, gy + 4 * sc, 110 * sc, 16, ry=26 * sc), seed + 2, STONE, 0.8, outline=INK, w=3 * sc))
        pre.append(ink([(cx - 60 * sc, gy - 10 * sc), (cx - 10 * sc, gy - 16 * sc)], 4 * sc, seed + 3, amp=0.3, color="#cfe6f5"))
        if u < 0.02:
            wob = math.sin(t * 18)
            p = pose(la=140 + 20 * wob, le=20, ra=130 - 20 * wob, re=30, ll=-30, lk=-10, rl=40, rk=-20, lean=-16 + 6 * wob, head=-10)
            A["pose"] = mix_pose(base, p, k)
            A["dx"] = sx * 10 * wob * sc
            A["face"] = dict(eyes="wide", mouth="o", brow=20)
            o.append(_drops(cx, gy - 20 * sc, sc, seed + 4, t * 2, col="#cfe6f5"))
        else:
            _lying(A, base, 1.0, sc, sx, u=u, legs=dict(ll=40, lk=-10, rl=-10, rk=-60), arms=dict(la=150, le=20, ra=120, re=30), eyes="wide", mouth="o")
            if t > 0.95:
                (lx, ly), _ = _leg_xy(cx, gy, sc, sx)
                o.append(_snap(lx + sx * 20 * sc, ly - 30 * sc, sc * 1.4, seed + 5, t))
                o.append(_stars(cx - sx * 170 * sc, gy - 120 * sc, sc * 0.8, seed + 6, t, n=3))

    elif name in ("legcrack", "nodoctor", "nostitch"):
        p = _sit(lean=14, head=10)
        reach(p, 1, 96, -150, lean=14)
        reach(p, -1, 80, -140, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["dx"] = 2 * math.sin(t * 22) * sc
        A["face"] = dict(eyes="squint", mouth="wavy", brow=22)
        pain_drops(A["dy"])
        kx, ky = W(100, -150, A["dy"])
        if name == "legcrack":
            for j in range(4):
                a_ = j * 1.6 + t * 5
                o.append(ink([(kx + math.cos(a_) * 26 * sc, ky + math.sin(a_) * 26 * sc), (kx + math.cos(a_) * 48 * sc, ky + math.sin(a_) * 48 * sc)],
                             4 * sc, seed + j, amp=0.3, color=RED))
            bx, by = _onscreen_xy(kx + sx * 200 * sc, ky - 230 * sc, 110 * sc, DW, DH)
            o.append(_bubble(bx, by, 110 * sc, (kx, ky - 20 * sc), seed + 7,
                             _bonepic(bx, by, sc * 1.1, seed + 8, crack=1.0, rot=-15)))
        else:
            icons = ((_ic_hospital, _ic_doctor, _ic_pill) if name == "nodoctor" else (_ic_needle, _ic_cast, _ic_germ))
            for j, fn in enumerate(icons):
                t0 = 0.15 + 0.6 * j
                if t > t0:
                    a = ease(_clamp((t - t0) / 0.25, 0, 1))
                    x = cx + (j - 1) * 230 * sc
                    y = max(gy - 470 * sc, 100 * sc + 20)
                    o.append(_icon_card(x, y, sc * 1.1 * max(a, 0.05), seed + 10 * j, fn, crossed=(t > t0 + 0.3 and not (name == "nostitch" and j == 2)), op=a))
                    if name == "nostitch" and j == 2 and t > t0 + 0.3:
                        o.append(_speech(x + 70 * sc, y - 70 * sc, sc * 0.8, seed + 40, "?"))

    elif name == "crawlhome":
        ph = t * 3.2
        hop = abs(math.sin(ph))
        p = pose(ll=8 * math.sin(ph), lk=-8, rl=-24, rk=-100, lean=14 + 6 * hop, head=10)
        reach(p, 1, 50, -190, lean=14)
        reach(p, -1, -20, -150, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -10 * hop * sc
        A["dx"] = sx * (28 * t - 50) * sc
        A["face"] = dict(eyes="squint", mouth="wavy", brow=18)
        bxx = cx + A["dx"] + sx * 56 * sc
        o.append(ink([(bxx, gy), (bxx - sx * 4 * sc, gy - 200 * sc)], 8 * sc, seed + 7, amp=0.5, color=WOOD_D))
        o.append(ink([(bxx - sx * 4 * sc, gy - 200 * sc), (bxx + sx * 20 * sc, gy - 236 * sc)], 5 * sc, seed + 8, amp=0.5, color=WOOD_D))
        dk = _clamp(t / 3.0, 0, 1)
        pre.append('<rect x="0" y="0" width="%d" height="%d" fill="#1d2440" opacity="%.2f"/>' % (DW, DH, 0.12 + 0.3 * dk))
        pre.append(_moon(cx - sx * 360 * sc, gy - 560 * sc + 60 * (1 - dk) * sc, sc, seed + 2, t))
        pain_drops(A["dy"], 1.2)

    elif name == "lyleg":
        _lie(A, base, k, sc, sx, legs=dict(ll=20, lk=-40, rl=-4, rk=-6), arms=dict(la=60, le=60, ra=150, re=30), eyes="squint", mouth="wavy")
        A["dx"] = 1.5 * math.sin(t * 20) * sc
        (lx, ly), (ex, ey) = _leg_xy(cx, gy, sc, sx)
        mx = (lx + ex) / 2
        o.append(_cut(mx, ly - 6 * sc, sc * 0.6, seed + 2, L=30, rot=80, drops=False).replace(BLOOD, "#b5a08a"))
        for j in range(3):
            a_ = j * 2.1 + t * 4
            o.append(ink([(mx + math.cos(a_) * 30 * sc, ly - 20 * sc + math.sin(a_) * 30 * sc), (mx + math.cos(a_) * 50 * sc, ly - 20 * sc + math.sin(a_) * 50 * sc)],
                         4 * sc, seed + 3 + j, amp=0.3, color=RED))
        bx, by = _onscreen_xy(mx + sx * 60 * sc, gy - 330 * sc, 100 * sc, DW, DH)
        o.append(_bubble(bx, by, 100 * sc, (mx, ly - 30 * sc), seed + 7, _bonepic(bx, by, sc, seed + 8, crack=1.0, rot=10)))
        hx, hy = cx - sx * 170 * sc, gy - 70 * sc
        o.append(_drops(hx, hy, sc, seed + 9, t * 1.3))

    elif name in ("lyscream", "lysplint", "waitheal", "bored", "fever"):
        if name == "lyscream":
            _lie(A, base, k, sc, sx, legs=dict(ll=20, lk=-30, rl=-4, rk=-6), arms=dict(la=170, le=10, ra=170, re=10), eyes="squint", mouth="o")
            A["dx"] = 3 * math.sin(t * 30) * sc
            hx, hy = cx - sx * 170 * sc, gy - 80 * sc
            for j in range(5):
                a_ = -math.pi / 2 + (j - 2) * 0.4
                L0, L1 = 60 + 8 * math.sin(t * 20 + j), 110 + 10 * math.sin(t * 17 + j)
                o.append(ink([(hx + math.cos(a_) * L0 * sc, hy + math.sin(a_) * L0 * sc), (hx + math.cos(a_) * L1 * sc, hy + math.sin(a_) * L1 * sc)], 5 * sc, seed + j,
                             amp=0.3, color=RED))
            o.append(_stars(hx, hy - 150 * sc, sc, seed + 8, t, n=4))
        else:
            mood = {"lysplint": ("closed", "smile"), "waitheal": ("open", "flat"), "bored": ("open", "flat"), "fever": ("squint", "wavy")}[name]
            arms = dict(la=170, le=40, ra=170, re=40) if name != "bored" else dict(la=150, le=60, ra=60, re=90)
            _lie(A, base, k, sc, sx, legs=dict(ll=6, lk=-4, rl=-4, rk=-4), arms=arms, eyes=mood[0], mouth=mood[1])
            (lx, ly), (ex, ey) = _leg_xy(cx, gy, sc, sx)
            if name != "fever":
                o.append(_sticks(lx - sx * 10 * sc, ly - 12 * sc, ex + sx * 6 * sc, ey - 12 * sc, sc, seed + 2))
            hx, hy = cx - sx * 170 * sc, gy - 90 * sc
            if name == "lysplint":
                o.append(_hearts(hx, hy - 60 * sc, sc * 0.7, seed + 3, t, 1))
            elif name == "waitheal":
                # days and nights racing past, and tally marks piling up on the wall
                ph = (t * 0.7) % 1.0
                ax, ay = cx + (ph - 0.5) * 900 * sc, gy - 400 * sc - math.sin(ph * math.pi) * 120 * sc
                day = int(t * 0.7) % 2 == 0
                if day:
                    o.append(_c(ax, ay, 40 * sc, "#f5c54a", 1.0, INK, 3 * sc))
                else:
                    o.append(_moon(ax, ay, sc * 0.8, seed + 4, t))
                n = min(14, int(t * 3) + 1)
                for j in range(n):
                    tx_ = cx - 300 * sc + (j % 5) * 20 * sc + (j // 5) * 130 * sc
                    o.append(ink([(tx_, gy - 330 * sc), (tx_, gy - 270 * sc)], 5 * sc, seed + 10 + j, amp=0.4, color=INK))
                    if j % 5 == 4:
                        o.append(ink([(tx_ - 90 * sc, gy - 280 * sc), (tx_ + 10 * sc, gy - 320 * sc)], 5 * sc, seed + 40 + j, amp=0.4, color=INK))
            elif name == "bored":
                o.append(_speech(hx + sx * 40 * sc, hy - 110 * sc, sc * 0.9, seed + 5, "..."))
                _icon_row(o, cx, gy, sc, seed + 60, t, (_ic_phone, _ic_book), t0=0.1, gap=0.5)
                o.append(_swarm(hx - sx * 20 * sc, hy - 240 * sc, sc, seed + 6, t, n=1, R=60))
            else:
                A["dx"] = 1.5 * math.sin(t * 25) * sc
                A["face"]["blush"] = True
                o.append(_drops(hx, hy, sc, seed + 7, t * 2))
                for j in range(3):
                    v = (t * 0.9 + j / 3) % 1.0
                    o.append(ink([(hx + (j - 1) * 30 * sc, hy - 60 * sc - 80 * v * sc), (hx + (j - 1) * 30 * sc + 10 * sc, hy - 80 * sc - 80 * v * sc),
                                  (hx + (j - 1) * 30 * sc, hy - 100 * sc - 80 * v * sc)], 4 * sc, seed + 20 + j, amp=0.4, color=RED, opacity=1 - v))
                for j in range(2):
                    a_ = t * 1.5 + j * 3.1
                    o.append(_ic_germ(cx + math.cos(a_) * 180 * sc, gy - 260 * sc + math.sin(a_) * 60 * sc, sc * 0.6))

    # ============================================================ the doctors
    elif name in ("healedbone", "cutbone", "openfracture", "skullhole", "toothlook", "aspirin"):
        p = pose(ll=6, rl=-6, lean=-2, head=4)
        reach(p, 1, 96, -300 + 8 * math.sin(t * 2), lean=-2)
        reach(p, -1, 70, -230, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open" if t < 1.0 else "wide", mouth="o" if t > 1.0 else "smile", brow=8, gaze=(3, -1))
        hx, hy = W(110, -330)
        if name == "healedbone":
            o.append(_bonepic(hx, hy - 30 * sc, sc * 1.2, seed + 2, crack=1.0, healed=_clamp(t / 1.2, 0.3, 1.0), rot=-60 * sx))
            o.append(_magnifier(hx + sx * 40 * sc, hy + 60 * sc, sc, seed + 3))
            if t > 1.2:
                o.append(_spark(hx, hy - 40 * sc, sc, seed + 4, t))
        elif name == "toothlook":
            o.append(_tooth(hx, hy - 20 * sc, sc * 0.9, seed + 2, plaque=True))
            o.append(_magnifier(hx + sx * 40 * sc, hy + 70 * sc, sc, seed + 3))
        elif name == "aspirin":
            o.append(rect(hx - 10 * sc, hy - 70 * sc, hx + 10 * sc, hy + 6 * sc, seed + 2, "#9a7450", INK, 2 * sc, 0.4))
            bx_ = hx + sx * 200 * sc
            o.append(_arrow((hx + sx * 40 * sc, hy - 30 * sc), (bx_ - sx * 70 * sc, hy - 30 * sc), 6 * sc, seed + 3))
            o.append(_icon_card(bx_, hy - 30 * sc, sc * 0.9, seed + 4, _ic_pill))
            A["face"] = dict(eyes="open", mouth="smile", brow=6)
        elif name == "cutbone":
            o.append(_bonepic(hx, hy - 30 * sc, sc * 1.3, seed + 2, cut=True, rot=-70 * sx))
            if t > 0.8:
                bx, by = _onscreen_xy(hx + sx * 230 * sc, hy - 120 * sc, 100 * sc, DW, DH)
                o.append(_bubble(bx, by, 100 * sc, (hx, hy - 70 * sc), seed + 5,
                                 _c(bx, by, 50 * sc, "#f6eedb", 1.0, BONE_D, 4 * sc) + _c(bx, by, 26 * sc, BONE, 1.0, BONE_D, 2 * sc)))
                o.append(_tick(bx + 60 * sc, by - 70 * sc, sc, seed + 6))
        elif name == "openfracture":
            xx, yy = F(260), gy - 330 * sc
            pre.append(rect(xx - 110 * sc, yy - 140 * sc, xx + 110 * sc, yy + 140 * sc, seed + 2, "#1d2733", INK, 4 * sc, 0.3))
            o.append(_bone((xx - 10 * sc, yy - 110 * sc), (xx - 4 * sc, yy - 10 * sc), sc * 2.0, seed + 3, col="#dfe9f2"))
            o.append(_bone((xx + 16 * sc, yy + 6 * sc), (xx + 30 * sc, yy + 110 * sc), sc * 2.0, seed + 4, col="#dfe9f2"))
            o.append(ink([(xx - 30 * sc, yy - 6 * sc), (xx + 40 * sc, yy + 4 * sc)], 4 * sc, seed + 5, amp=0.3, color=RED))
            if t > 0.8:
                o.append(_X((xx - 90 * sc, yy - 120 * sc), (xx + 90 * sc, yy + 120 * sc), sc * 1.4, seed + 6))
            A["face"] = dict(eyes="open", mouth="frown", brow=16)
        else:
            u = _clamp(t / 1.6, 0, 1)
            o.append(_skull(hx, hy - 20 * sc, sc * 1.2, seed + 2, hole=1.0, healed=u, rot=sx * 8 * math.sin(t)))
            o.append(_magnifier(hx - sx * 30 * sc, hy + 70 * sc, sc, seed + 3))
            if u >= 1:
                o.append(_spark(hx + 12 * sc, hy - 70 * sc, sc * 0.8, seed + 4, t))

    elif name in ("binocs",):
        p = pose(ll=6, rl=-6, lean=-4, head=-4)
        reach(p, 1, 26, -300, lean=-4)
        reach(p, -1, -2, -300, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o", brow=10)
        bx, by = W(30, -312)
        for d in (-12, 12):
            o.append(_c(bx + d * sc, by, 13 * sc, "#3b3a44", 1.0, INK, 2.5 * sc))
            o.append(_c(bx + d * sc + sx * 8 * sc, by, 7 * sc, "#9fc6de", 1.0))
        for j in range(3):
            ph = math.sin(t * 3 + j)
            o.append(_leaf_big(F(320 + 60 * j), gy - (360 + 50 * j) * sc + 8 * ph * sc, sc * 0.6, seed + 5 + j, rot=30 * ph))

    elif name in ("chimpcatch", "chimpbug", "chimphelp", "apeleaf", "apechew", "aperub", "apecover", "apehealed"):
        # the watcher crouches at the edge and takes notes; the ape(s) do the medicine
        p = _kneel(lean=14, head=0)
        reach(p, 1, 50, -230, lean=14)
        reach(p, -1, 30, -240, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide", mouth="o" if (t % 2) < 1 else "smile", brow=14, gaze=(3, 0))
        nx, ny = W(52, -236, A["dy"])
        o.append(rect(nx - 16 * sc, ny - 22 * sc, nx + 16 * sc, ny + 22 * sc, seed + 1, "#fffdf6", INK, 2 * sc, 0.2))
        o.append(ink([(nx - 8 * sc, ny + 6 * sc), (nx + 8 * sc + 2 * math.sin(t * 9) * sc, ny + 4 * sc)], 2 * sc, seed + 2, amp=0.4))
        ax = F(380)
        f = -sx
        if name in ("chimpcatch", "chimpbug", "chimphelp"):
            if name == "chimpcatch":
                arm = 1.5 + 0.15 * math.sin(t * 5)
                body, hand, head = _chimp(ax, gy, sc * 1.1, seed + 3, t, f=f, arm=arm)
                pre.append(body)
                for j in range(4):
                    a_ = t * 4 + j * 1.6
                    o.append(_insect(hand[0] + math.cos(a_) * 40 * sc, hand[1] - 30 * sc + math.sin(a_) * 24 * sc, sc * 1.2, seed + 6 + j))
            elif name == "chimpbug":
                arm = 0.5 + 0.5 * math.sin(t * 2.4)
                body, hand, head = _chimp(ax, gy, sc * 1.1, seed + 3, t, f=f, arm=arm)
                pre.append(body)
                o.append(_cut(ax + f * 20 * sc, gy - 150 * sc, sc * 0.8, seed + 4, L=40, rot=60, drops=False))
                o.append(_insect(hand[0], hand[1] - 8 * sc, sc * 1.4, seed + 5))
                for j in range(3):
                    a_ = t * 4 + j * 2
                    o.append(_insect(ax + f * 200 * sc + math.cos(a_) * 50 * sc, gy - 360 * sc + math.sin(a_) * 30 * sc, sc, seed + 6 + j))
            else:
                body, hand, head = _chimp(ax - f * 70 * sc, gy, sc * 1.0, seed + 3, t, f=-f, arm=0.1)
                pre.append(body)
                o.append(_cut(ax - f * 70 * sc - f * 20 * sc, gy - 140 * sc, sc * 0.8, seed + 4, L=40, rot=60, drops=False))
                arm = 0.35 + 0.15 * math.sin(t * 3)
                body2, hand2, head2 = _chimp(ax + f * 120 * sc, gy, sc * 1.0, seed + 30, t, f=f, arm=arm)
                pre.append(body2)
                o.append(_insect(hand2[0], hand2[1] - 6 * sc, sc * 1.3, seed + 5))
                o.append(_hearts(ax + f * 30 * sc, gy - 380 * sc, sc * 0.7, seed + 6, t, 2))
        else:
            chew = name == "apechew"
            arm = (0.9 + 0.1 * math.sin(t * 8)) if chew else (0.95 if name in ("apecover", "aperub") else 0.2)
            body, hand, head = _chimp(ax, gy, sc * 1.25, seed + 3, t, f=f, arm=arm, col=ORANG, dark=ORANG_D, facec="#c69a72",
                                      wound=(name in ("apeleaf", "apechew", "aperub")), leaf=(name == "apecover"))
            pre.append(body)
            if name == "apeleaf":
                o.append(ink([(hand[0], hand[1]), (hand[0] + f * 10 * sc, hand[1] - 120 * sc)], 4 * sc, seed + 6, amp=0.4, color=LEAF_D))
                for j in range(4):
                    o.append(_leaf_big(hand[0] + f * (10 + 14 * (j % 2)) * sc, hand[1] - (40 + 26 * j) * sc, sc * 0.4, seed + 7 + j, rot=f * (40 if j % 2 else -40)))
                if t > 0.8:
                    o.append(_speech(head[0] + f * 70 * sc, head[1] - 90 * sc, sc * 0.8, seed + 12, "!"))
            elif chew:
                o.append(blob(circle_pts(hand[0], hand[1], 14 * sc, 10), seed + 6, LEAF, 1.2, outline=LEAF_D, w=2 * sc))
                o.append(_drops(head[0] + f * 20 * sc, head[1] + 20 * sc, sc, seed + 7, t * 2, col=SICK))
            elif name == "aperub":
                o.append(blob(circle_pts(head[0] + f * 4 * sc, head[1] + 14 * sc, 22 * sc, 10, ry=16 * sc), seed + 6, SICK, 1.0, outline=None, opacity=0.6))
                o.append(_drops(head[0] + f * 4 * sc, head[1] + 30 * sc, sc, seed + 7, t * 2, col=SICK))
            elif name == "apehealed":
                o.append(_spark(head[0], head[1] - 70 * sc, sc, seed + 8, t))
                o.append(_hearts(head[0] - f * 60 * sc, head[1] - 60 * sc, sc * 0.6, seed + 9, t, 2))
            if name == "apehealed":
                A["face"] = dict(eyes="closed", mouth="smile", brow=-4)

    elif name in ("calculus", "mouldpeek", "bonemend", "medhoney", "mossbox", "scalpel"):
        p = pose(ll=6, rl=-6, lean=4, head=8)
        reach(p, 1, 110, -250 + 6 * math.sin(t * 2), lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if t > 0.9 else "smile", brow=10, gaze=(3, 0))
        tx_ = F(300)
        if name in ("calculus", "mouldpeek", "bonemend"):
            pre.append(rect(min(tx_ - 120 * sc, tx_ + 120 * sc), gy - 150 * sc, max(tx_ - 120 * sc, tx_ + 120 * sc), gy - 128 * sc, seed + 2, WOOD, INK, 3 * sc, 0.4))
            for xx in (tx_ - 100 * sc, tx_ + 100 * sc):
                pre.append(ink([(xx, gy - 128 * sc), (xx, gy)], 8 * sc, seed + 3, amp=0.3, color=WOOD_D))
        if name == "calculus":
            o.append(_tooth(tx_, gy - 220 * sc, sc * 0.9, seed + 4))
            o.append(_magnifier(F(150), gy - 270 * sc, sc * 1.2, seed + 5))
            if t > 0.7:
                bx, by = _onscreen_xy(tx_, gy - 470 * sc, 110 * sc, DW, DH)
                cont = (_c(bx, by, 110 * sc, "#e9d79a", 1.0) + _yarrow(bx - 40 * sc, by + 70 * sc, sc * 0.7, seed + 6, h=150)
                        + blob(circle_pts(bx + 50 * sc, by + 10 * sc, 20 * sc, 12), seed + 7, "#ffffff", 1.0, outline=INK, w=2 * sc)
                        + _c(bx + 50 * sc, by + 10 * sc, 8 * sc, "#f2c94c"))
                o.append(_bubble(bx, by, 110 * sc, (tx_, gy - 230 * sc), seed + 8, cont))
        elif name == "mouldpeek":
            o.append(_magnifier(F(150), gy - 270 * sc, sc * 1.2, seed + 5))
            o.append(_tooth(tx_, gy - 220 * sc, sc * 0.9, seed + 4, plaque=False))
            if t > 0.6:
                bx, by = _onscreen_xy(tx_, gy - 470 * sc, 110 * sc, DW, DH)
                r = random.Random(seed)
                cont = _c(bx, by, 110 * sc, "#f3f0e2", 1.0)
                for j in range(14):
                    xx_, yy_ = bx + r.uniform(-70, 70) * sc, by + r.uniform(-60, 60) * sc
                    cont += ink([(xx_, yy_ + 20 * sc), (xx_, yy_)], 3 * sc, seed + 20 + j, amp=0.4, color="#5f9a7a") + _c(xx_, yy_, 9 * sc, "#4f8fa0", 1.0)
                o.append(_bubble(bx, by, 110 * sc, (tx_, gy - 230 * sc), seed + 8, cont))
        elif name == "bonemend":
            u = _clamp(t / 2.4, 0, 1)
            pre.append(rect(tx_ - 140 * sc, gy - 470 * sc, tx_ + 140 * sc, gy - 170 * sc, seed + 9, "#fffdf6", INK, 3 * sc, 0.4))
            o.append(_bonepic(tx_, gy - 320 * sc, sc * 1.3, seed + 10, crack=1.0, healed=u, rot=0))
            if u >= 1:
                o.append(_tick(tx_ + 110 * sc, gy - 430 * sc, sc, seed + 11))
            for j in range(3):
                v = (t * 1.2 + j / 3) % 1.0
                o.append(_c(tx_ + (j - 1) * 20 * sc, gy - 320 * sc - 40 * v * sc, 4 * sc, "#f3e6c2", 1 - v, INK, 1 * sc))
        elif name == "medhoney":
            hx, hy = W(110, -260)
            o.append(rect(hx - 26 * sc, hy - 50 * sc, hx + 26 * sc, hy + 30 * sc, seed + 4, "#f6d27a", INK, 3 * sc, 0.3))
            o.append(rect(hx - 28 * sc, hy - 62 * sc, hx + 28 * sc, hy - 50 * sc, seed + 5, "#ffffff", INK, 2.5 * sc, 0.2))
            for j in range(3):
                o.append(_c(hx + (j - 1) * 14 * sc, hy - 10 * sc, 6 * sc, HONEY_D, 1.0))
            o.append(_spark(hx, hy - 90 * sc, sc * 0.8, seed + 6, t))
        elif name == "mossbox":
            bx_ = F(280)
            pre.append(rect(bx_ - 110 * sc, gy - 150 * sc, bx_ + 110 * sc, gy, seed + 4, "#b58a5a", INK, 3 * sc, 0.4))
            for j in range(5):
                pre.append(_moss(bx_ - 80 * sc + j * 40 * sc, gy - 150 * sc, sc * 0.5, seed + 5 + j, w=40))
            hx, hy = W(110, -260)
            o.append(_moss(hx, hy, sc * 0.6, seed + 20, w=50))
            o.append(rect(hx - 34 * sc, hy - 8 * sc, hx + 34 * sc, hy + 8 * sc, seed + 21, "#ffffff", INK, 1.5 * sc, 0.2).replace('fill="#ffffff"', 'fill="#ffffff" fill-opacity="0.4"'))
        else:  # scalpel: an obsidian blade in a modern surgeon's hand, mask on
            hx, hy = W(110, -260)
            o.append(_blade(hx + sx * 20 * sc, hy - 10 * sc, sc * 1.2, seed + 4, rot=-20 * sx))
            fx_, fy_ = W(8, -282)
            o.append(rect(fx_ - 26 * sc, fy_ - 6 * sc, fx_ + 26 * sc, fy_ + 22 * sc, seed + 5, "#bfe0e6", INK, 2 * sc, 0.2))
            o.append(_spark(hx + sx * 60 * sc, hy - 30 * sc, sc * 0.8, seed + 6, t, col="#cfd8ff"))

    # ============================================================ cuts and plants
    elif name in ("cutarm", "pressarm", "pressleaf", "antbite", "antpinch", "antline", "spiderweb", "spiderangry", "infected"):
        p = pose(ll=6, rl=-6, lean=4, head=14)
        reach(p, -1, 76, -200, lean=4)                # the hurt arm held out
        if name in ("cutarm", "infected", "antline", "spiderangry"):
            reach(p, 1, 40, -250, lean=4)
        else:
            reach(p, 1, 80, -214 + 4 * math.sin(t * 6), lean=4)
        A["pose"] = mix_pose(base, p, k)
        ax_, ay_ = W(64, -200)                         # the cut, on the forearm
        _cut0 = _cut
        _cut_big = lambda x, y, s, sd, **kw: _cut0(x, y, s * 1.35, sd, **kw)  # noqa: E731
        if name == "cutarm":
            A["face"] = dict(eyes="wide" if t < 1.0 else "squint", mouth="o" if t < 1.0 else "wavy", brow=20)
            o.append(_cut_big(ax_, ay_, sc, seed + 2, L=50, rot=10, t=t))
            pre.append(blob([(F(160), gy), (F(190), gy - 40 * sc), (F(230), gy - 30 * sc), (F(250), gy)], seed + 3, STONE, 0.4, outline=INK, w=3 * sc, sharp=True))
            if t > 0.4:
                o.append(_speech(W(0, -400)[0] + sx * 60 * sc, gy - 420 * sc, sc * 0.9, seed + 4, "!"))
        elif name == "pressarm":
            A["face"] = dict(eyes="squint", mouth="flat", brow=16)
            o.append(_cut(ax_, ay_, sc, seed + 2, L=50, rot=10, t=t, drops=t < 1.2))
            o.append(_c(ax_, ay_ - 4 * sc, 16 * sc, "#f3d9bf", 1.0, INK, 2.5 * sc))
            for j in range(3):
                a_ = j * 2.1 + t * 3
                o.append(ink([(ax_ + math.cos(a_) * 26 * sc, ay_ + math.sin(a_) * 26 * sc), (ax_ + math.cos(a_) * 38 * sc, ay_ + math.sin(a_) * 38 * sc)], 3 * sc, seed + 5 + j,
                             amp=0.2, color=INK))
        elif name == "pressleaf":
            A["face"] = dict(eyes="closed", mouth="smile", brow=-4)
            o.append(_leaf_big(ax_, ay_ - 4 * sc, sc * 0.9, seed + 2, rot=sx * 80))
            o.append(_c(ax_ + sx * 8 * sc, ay_ - 10 * sc, 14 * sc, "#f3d9bf", 1.0, INK, 2.5 * sc))
            if t > 0.8:
                o.append(_tick(ax_, ay_ - 110 * sc, sc, seed + 3))
        elif name == "antbite":
            bite = ease(_clamp((t - 1.0) / 0.3, 0, 1))
            A["face"] = dict(eyes="squint" if bite > 0.5 else "wide", mouth="wavy" if bite > 0.5 else "o", brow=18)
            o.append(_cut(ax_, ay_, sc, seed + 2, L=50, rot=10, t=t, drops=bite < 0.5))
            hx, hy = W(80, -214 + 4 * math.sin(t * 6))
            o.append(_ant_big(ax_ - sx * 4 * sc, ay_ - 4 * sc - 40 * (1 - bite) * sc, sc * 1.1, seed + 3, rot=(90 if sx > 0 else -90) + 90, bite=bite))
            if bite > 0.5:
                o.append(_snap(ax_ + sx * 30 * sc, ay_ - 50 * sc, sc * 0.5, seed + 4, t))
        elif name == "antpinch":
            v = ease(_clamp((t - 0.4) / 0.6, 0, 1))
            A["face"] = dict(eyes="squint", mouth="wavy", brow=16)
            o.append(_ant_big(ax_ - sx * 4 * sc, ay_ - 4 * sc, sc * 1.1, seed + 3, rot=180, body=False, bite=1.0))
            bx, by = ax_ + sx * (40 + 160 * v) * sc, ay_ - (10 + 120 * v) * sc
            o.append('<g transform="rotate(%.1f %.1f %.1f)">' % (v * 300 * sx, bx, by)
                     + _e(bx, by, 10 * sc, 7 * sc, ANT) + _e(bx + 26 * sc, by, 20 * sc, 14 * sc, ANT) + '</g>')
            if v > 0.3:
                o.append(_stars(bx, by - 40 * sc, sc * 0.6, seed + 4, t, n=2))
        elif name == "antline":
            A["face"] = dict(eyes="open", mouth="smile", brow=6, gaze=(2, 2))
            for j in range(5):
                xx, yy = ax_ + (j - 2) * 12 * sc, ay_ + (j - 2) * 2 * sc
                o.append(_ant_big(xx, yy, sc * 0.45, seed + 3 + j, rot=-90, body=False, bite=1.0))
            bx, by = _onscreen_xy(ax_ + sx * 180 * sc, ay_ - 220 * sc, 100 * sc, DW, DH)
            cont = _c(bx, by, 100 * sc, "#f3d9bf", 1.0) + ink([(bx - 70 * sc, by + 6 * sc), (bx + 70 * sc, by - 6 * sc)], 5 * sc, seed + 10, amp=0.3, color="#e9b4a8")
            for j in range(4):
                cont += _ant_big(bx + (j - 1.5) * 38 * sc, by + (1.5 - j) * 3 * sc, sc * 0.9, seed + 20 + j, rot=-90, body=False, bite=1.0)
            o.append(_bubble(bx, by, 100 * sc, (ax_, ay_ - 10 * sc), seed + 30, cont))
        elif name in ("spiderweb", "spiderangry"):
            wx, wy = F(230), gy - 420 * sc
            pre.append(ink([(wx - 140 * sc, wy - 100 * sc), (wx + 120 * sc, wy - 110 * sc)], 10 * sc, seed + 2, amp=0.4, color=WOOD_D))
            o.append(_web(wx, wy, sc, seed + 3, R=70, t=t, angry=(name == "spiderangry")))
            if name == "spiderweb":
                A["face"] = dict(eyes="open", mouth="o", brow=10)
                o.append(_cut(ax_, ay_, sc, seed + 4, L=50, rot=10, t=t, drops=False))
                hx, hy = W(80, -214)
                o.append(blob(circle_pts(ax_ + sx * 6 * sc, ay_ - 8 * sc, 24 * sc, 10, ry=14 * sc), seed + 5, "#e9e9f0", 1.0, outline="#9a9aa6", w=1.5 * sc))
            else:
                A["face"] = dict(eyes="open", mouth="wavy", brow=14, gaze=(3, -3))
                o.append(blob(circle_pts(ax_ + sx * 6 * sc, ay_ - 8 * sc, 24 * sc, 10, ry=14 * sc), seed + 5, "#e9e9f0", 1.0, outline="#9a9aa6", w=1.5 * sc))
                o.append(_speech(wx + 60 * sc, wy - 160 * sc, sc * 0.7, seed + 6, "!"))
                o.append(_speech(W(0, -400)[0] - sx * 40 * sc, gy - 440 * sc, sc * 0.8, seed + 7, "..."))
        else:  # infected
            u = _clamp(t / 1.6, 0, 1)
            A["face"] = dict(eyes="wide", mouth="wavy", brow=20)
            o.append(_c(ax_, ay_, (24 + 14 * u) * sc, "#e46a5a", 0.35 + 0.3 * u))
            o.append(_cut(ax_, ay_, sc, seed + 2, L=50, rot=10, drops=False).replace(BLOOD, "#9a5a2a"))
            for j in range(3):
                v = (t * 0.8 + j / 3) % 1.0
                o.append(ink([(ax_ + (j - 1) * 14 * sc, ay_ - 30 * sc - 50 * v * sc), (ax_ + (j - 1) * 14 * sc + 8 * sc, ay_ - 46 * sc - 50 * v * sc)], 3 * sc, seed + 4 + j,
                             amp=0.5, color=SICK, opacity=1 - v))
            if t > 0.8:
                o.append(_ic_germ(ax_ + sx * 70 * sc, ay_ - 110 * sc, sc * 0.7))
            pain_drops()

    elif name in ("washwound", "mosspack", "honeypot"):
        p = _kneel(lean=24, head=10)
        reach(p, -1, 80, -150, lean=24)
        reach(p, 1, 96 + 10 * math.sin(t * 5), -170, lean=24)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        ax_, ay_ = W(76, -150, A["dy"])
        A["face"] = dict(eyes="squint" if name == "washwound" else "open", mouth="flat" if name == "washwound" else "smile", brow=10, gaze=(3, 2))
        if name == "washwound":
            pre.append(blob(circle_pts(F(240), gy + 8 * sc, 200 * sc, 18, ry=30 * sc), seed + 2, WATER, 0.6, outline=INK, w=3 * sc))
            o.append(_cut(ax_, ay_, sc, seed + 3, L=44, rot=10, drops=False))
            o.append(_drops(ax_ + sx * 10 * sc, ay_ - 10 * sc, sc, seed + 4, t * 3, col=WATER))
            o.append(_drops(F(240), gy - 10 * sc, sc, seed + 5, t * 2, col=WATER))
        elif name == "mosspack":
            pre.append(_moss(F(230), gy - 10 * sc, sc * 0.8, seed + 2))
            o.append(_moss(ax_ + sx * 10 * sc, ay_ - 6 * sc, sc * 0.45, seed + 3, w=50))
            if (t % 1.4) > 0.7:
                o.append(_drops(ax_, ay_ + 14 * sc, sc, seed + 4, t * 3, col=WATER))
        else:
            pot_x = F(230)
            pre.append(_honeypot(pot_x, gy, sc, seed + 2, t))
            o.append(_cut(ax_, ay_, sc, seed + 3, L=44, rot=10, drops=False))
            o.append(blob(circle_pts(ax_, ay_ - 4 * sc, 26 * sc, 10, ry=12 * sc), seed + 4, HONEY, 1.0, outline=HONEY_D, w=1.5 * sc).replace('fill="%s"' % HONEY, 'fill="%s" fill-opacity="0.75"' % HONEY))

    elif name in ("yarrowpick", "yarrowhero", "yarrowshow"):
        if name == "yarrowpick":
            bend = 0.5 + 0.5 * math.sin(t * 1.6)
            p = pose(ll=20, lk=-30, rl=-10, rk=-20, lean=10 + 40 * bend, head=10 + 20 * bend)
            reach(p, 1, 100, -60 - 200 * (1 - bend), lean=10 + 40 * bend)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="smile", brow=4, gaze=(3, 3))
            for j in range(4):
                pre.append(_yarrow(F(140 + 70 * j), gy, sc * (0.8 + 0.1 * (j % 2)), seed + 2 + j))
            hx, hy = W(100, -60 - 200 * (1 - bend))
            o.append(_yarrow(hx, hy + 30 * sc, sc * 0.5, seed + 10, h=120))
        else:
            p = pose(ll=6, rl=-6, lean=-6, head=-8)
            reach(p, 1, 40, -380, lean=-6)
            reach(p, -1, -50, -140, lean=-6)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="closed", mouth="grin", brow=-4)
            hx, hy = W(40, -380)
            o.append(_yarrow(hx, hy + 40 * sc, sc * 0.6, seed + 2, h=130))
            if name == "yarrowshow":
                o.append(_spark(hx, hy - 60 * sc, sc * 0.8, seed + 9, t))
                return _finish(A, pre, o)
            bx, by = _onscreen_xy(hx + sx * 230 * sc, hy - 40 * sc, 110 * sc, DW, DH)
            helm = (blob([(bx - 50 * sc, by + 40 * sc), (bx - 54 * sc, by - 10 * sc), (bx - 30 * sc, by - 50 * sc), (bx + 30 * sc, by - 50 * sc), (bx + 54 * sc, by - 10 * sc),
                          (bx + 50 * sc, by + 40 * sc), (bx + 20 * sc, by + 40 * sc), (bx + 20 * sc, by), (bx - 20 * sc, by), (bx - 20 * sc, by + 40 * sc)], seed + 3, GOLD, 0.4,
                         outline=INK, w=3 * sc)
                    + blob([(bx - 40 * sc, by - 46 * sc), (bx, by - 96 * sc), (bx + 46 * sc, by - 50 * sc)], seed + 4, RED, 0.8, outline=INK, w=2.5 * sc))
            o.append(_bubble(bx, by, 110 * sc, (hx + sx * 30 * sc, hy - 40 * sc), seed + 5, _c(bx, by, 110 * sc, "#bfe1f2", 1.0) + helm))

    elif name in ("bitterchew", "jawache", "chewbark"):
        ch = math.sin(t * 12)
        p = pose(ll=6, rl=-6, lean=4, head=8)
        reach(p, 1, 30, -282 + 4 * ch, lean=4)
        A["pose"] = mix_pose(base, p, k)
        hx, hy = W(30, -282)
        if name == "bitterchew":
            A["face"] = dict(eyes="squint", mouth="wavy", brow=22)
            A["dx"] = 2 * math.sin(t * 30) * sc if (t % 1.5) > 0.9 else 0.0
            o.append(_yarrow(hx, hy + 30 * sc, sc * 0.45, seed + 2, h=110))
            for j in range(3):
                v = (t * 1.2 + j / 3) % 1.0
                fx_, fy_ = W(-10 + 30 * j, -360 - 60 * v)
                o.append(ink([(fx_, fy_), (fx_ + 8 * sc, fy_ - 10 * sc), (fx_, fy_ - 20 * sc)], 4 * sc, seed + 3 + j, amp=0.3, color=SICK_D, opacity=1 - v))
        elif name == "jawache":
            reach(p, 1, 22, -270, lean=4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="frown", brow=20)
            cx_, cy_ = W(18, -276)
            o.append(_c(cx_, cy_, (34 + 4 * math.sin(t * 6)) * sc, "#e88a8a", 0.7, INK, 2 * sc))
            for j in range(3):
                a_ = -0.8 + j * 0.6
                L0 = 34 + 6 * math.sin(t * 8)
                o.append(ink([(cx_ + sx * math.cos(a_) * L0 * sc, cy_ + math.sin(a_) * L0 * sc), (cx_ + sx * math.cos(a_) * (L0 + 18) * sc, cy_ + math.sin(a_) * (L0 + 18) * sc)],
                             4 * sc, seed + 5 + j, amp=0.2, color=RED))
        else:
            A["face"] = dict(eyes="closed" if t > 1.0 else "open", mouth="smile" if t > 1.0 else "flat", brow=4)
            o.append(rect(hx - 10 * sc, hy - 40 * sc, hx + 10 * sc, hy + 6 * sc, seed + 2, "#9a7450", INK, 2 * sc, 0.4))
            if t > 1.0:
                o.append(_spark(W(0, -380)[0], gy - 400 * sc, sc * 0.7, seed + 3, t))

    elif name in ("icewave", "fungus", "fungusgerm", "tattoos"):
        o.append(_snow_fall(cx, gy, sc, seed + 1, t))
        if name == "icewave":
            wv = math.sin(t * 6)
            p = pose(ll=6, rl=-6, lean=0, head=-4)
            reach(p, 1, 70 + 20 * wv, -380, lean=0)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="smile", brow=0)
            fx_, fy_ = W(20, -275)
            o.append(_puffs(fx_, fy_, sc, seed + 2, t, dirn=sx, col="#eef2ff"))
        elif name in ("fungus", "fungusgerm"):
            p = pose(ll=6, rl=-6, lean=-4, head=-2)
            reach(p, 1, 96, -300, lean=-4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="smile", brow=2, gaze=(3, -2))
            hx, hy = W(96, -300)
            o.append(ink([(hx, hy), (hx + sx * 6 * sc, hy + 90 * sc)], 3 * sc, seed + 2, amp=0.4, color=HIDE_D))
            o.append(_fungus(hx + sx * 4 * sc, hy + 40 * sc, sc, seed + 3, rot=10))
            o.append(_fungus(hx + sx * 6 * sc, hy + 90 * sc, sc * 0.9, seed + 4, rot=-10))
            if name == "fungusgerm":
                o.append(_icon_card(hx + sx * 170 * sc, hy - 40 * sc, sc * 0.7, seed + 5, _ic_germ, crossed=t > 0.4))
                o.append(_spark(hx, hy + 60 * sc, sc * 0.8, seed + 6, t))
        else:
            p = pose(ll=6, rl=-6, lean=10, head=16)
            reach(p, 1, 40, -90, lean=10)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="flat", brow=12, gaze=(2, 4))
            for j, (px1, py1) in enumerate(((20, -70), (-20, -60), (6, -150), (-10, -160))):
                xx, yy = W(px1, py1)
                for m in range(3):
                    o.append(ink([(xx - 12 * sc + m * 11 * sc, yy - 10 * sc), (xx - 12 * sc + m * 11 * sc, yy + 10 * sc)], 4 * sc, seed + 10 + j * 3 + m, amp=0.1, color="#2c4a6a"))
            kx, ky = W(20, -70)
            for j in range(3):
                a_ = j * 2 + t * 4
                o.append(ink([(kx + math.cos(a_) * 26 * sc, ky + math.sin(a_) * 26 * sc), (kx + math.cos(a_) * 40 * sc, ky + math.sin(a_) * 40 * sc)], 3 * sc, seed + 30 + j,
                             amp=0.2, color=RED))

    # ============================================================ Egypt
    elif name in ("rawmeat", "honeyplaster", "egyptsplint"):
        p = pose(ll=6, rl=-6, lean=6, head=6)
        if name == "egyptsplint":
            reach(p, 1, 100, -230, lean=6)
            reach(p, -1, 80, -240 + 6 * math.sin(t * 6), lean=6)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="smile", brow=4, gaze=(3, 1))
            hx, hy = W(100, -232)
            o.append(_sticks(hx - sx * 60 * sc, hy, hx + sx * 60 * sc, hy, sc * 0.8, seed + 2, wraps=3).replace(HIDE_D, LINEN_D))
            for j in range(3):
                v = (t * 1.5 + j / 3) % 1.0
                o.append(_strip(hx + sx * (-40 + 40 * j) * sc, hy + 26 * sc * math.sin(v * 6.28), sc * 0.6, seed + 4 + j, rot=80, L=50, honey=False))
        else:
            gap = abs(px_ - cx) / sc
            reach(p, 1, min(130, gap - 50), -300 + 4 * math.sin(t * 3), lean=6)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="o" if name == "rawmeat" else "smile", brow=6)
            tx_, ty_ = px_ - pf * 6 * sc, gy - 318 * sc
            if name == "rawmeat":
                u = ease(_clamp(t / 0.8, 0, 1))
                hx, hy = W(min(130, gap - 50), -300)
                o.append(_meat(hx + (tx_ - hx) * u * 0.4, hy + (ty_ - hy) * u * 0.4, sc * 0.9, seed + 2, rot=-20))
                if t > 1.0:
                    o.append(_speech(px_ + pf * 90 * sc, gy - 470 * sc, sc * 0.8, seed + 3, "?"))
            else:
                n = min(3, int(t / 0.5) + 1)
                for j in range(n):
                    o.append(_strip(tx_, ty_ - 8 * sc + (j - 1) * 14 * sc, sc * 0.55, seed + 4 + j, rot=(-30 + 30 * j), L=56))

    elif name in ("hurthead", "plasterproud"):
        p = pose(ll=6, rl=-6, lean=-4, head=-4)
        if name == "hurthead":
            reach(p, -1, 20, -330, lean=-4)
            A["face"] = dict(eyes="squint", mouth="wavy", brow=18)
        else:
            reach(p, 1, 70, -330, lean=-4)
            A["face"] = dict(eyes="closed", mouth="grin", brow=-4)
        A["pose"] = mix_pose(base, p, k)
        fx_, fy_ = W(6, -318)
        if name == "hurthead":
            o.append(_cut(fx_, fy_, sc * 0.6, seed + 2, L=40, rot=0, drops=False))
        else:
            for j in range(3):
                o.append(_strip(fx_, fy_ - 8 * sc + (j - 1) * 14 * sc, sc * 0.55, seed + 4 + j, rot=(-30 + 30 * j), L=56))
            o.append(_spark(fx_ + sx * 70 * sc, fy_ - 80 * sc, sc * 0.7, seed + 8, t))
            tx_, ty_ = W(70, -330)
            o.append(ink([(tx_, ty_ + 10 * sc), (tx_, ty_ - 18 * sc)], 7 * sc, seed + 9, amp=0.2))

    # ============================================================ splints and care
    elif name in ("pullleg", "splint", "bringfood", "carefeed", "carekid", "stayside", "drawsplint"):
        gap = abs(px_ - cx) / sc
        if name == "carekid":
            p = _kneel(lean=8, head=0)
            reach(p, 1, min(120, gap - 40), -170, lean=8)
            A["dy"] = 82 * sc * k
            A["face"] = dict(eyes="closed", mouth="smile", brow=-4)
            o.append(_hearts((cx + px_) / 2, gy - 420 * sc, sc * 0.8, seed + 2, t, 2))
        elif name == "stayside":
            p = _sit(lean=6, head=12)
            reach(p, 1, min(130, gap - 30), -120, lean=6)
            A["dy"] = 102 * sc * k
            A["face"] = dict(eyes="closed" if (t % 3) > 1.5 else "open", mouth="smile", brow=4, gaze=(3, 3))
            o.append(_hearts((cx + px_) / 2, gy - 300 * sc, sc * 0.7, seed + 2, t, 1))
        elif name == "pullleg":
            pull = 0.5 + 0.5 * math.sin(t * 5)
            p = pose(ll=40, lk=-70, rl=-30, rk=-40, lean=-30 - 10 * pull, head=-10)
            reach(p, 1, gap - 150, -60, lean=-30 - 10 * pull)
            reach(p, -1, gap - 160, -66, lean=-30 - 10 * pull)
            A["dy"] = 30 * sc * k
            A["dx"] = -sx * 10 * pull * sc
            A["face"] = dict(eyes="squint", mouth="grin", brow=16)
            hx, hy = W(0, -330, A["dy"])
            o.append(_drops(hx, hy, sc, seed + 2, t * 2))
            for j in range(3):
                yy = gy - (100 + 30 * j) * sc
                o.append(ink([(px_ - pf * 170 * sc, yy - 40 * sc), (px_ - pf * (200 + 20 * pull) * sc, yy - 40 * sc)], 3 * sc, seed + 3 + j, amp=0.4, color=INK))
        elif name == "splint":
            tie = math.sin(t * 7)
            p = _kneel(lean=34, head=26)
            reach(p, 1, min(130, gap - 40), -110 + 10 * tie, lean=34)
            reach(p, -1, min(110, gap - 50), -100 - 10 * tie, lean=34)
            A["dy"] = 82 * sc * k
            A["face"] = dict(eyes="squint", mouth="flat", brow=8, gaze=(3, 3))
            hx, hy = W(min(130, gap - 40), -110 + 10 * tie, A["dy"])
            o.append(ink([(hx, hy), (hx + 10 * sc, hy - 30 * sc), (hx - 10 * sc, hy - 50 * sc)], 4 * sc, seed + 2, amp=0.6, color=HIDE_D))
        elif name == "drawsplint":
            sc_ = math.sin(t * 9)
            p = _kneel(lean=30, head=20)
            reach(p, 1, min(130, gap - 40) + 10 * sc_, -110, lean=30)
            A["dy"] = 82 * sc * k
            A["face"] = dict(eyes="squint", mouth="grin", brow=-6, gaze=(3, 3))
            r = random.Random(seed)
            n = min(6, int(t * 2.5) + 1)
            for j in range(n):
                xx = px_ - pf * (80 + 14 * j) * sc
                o.append(ink([(xx, gy - 40 * sc), (xx + 6 * sc, gy - 52 * sc), (xx + 12 * sc, gy - 38 * sc)], 2.5 * sc, seed + 10 + j, amp=0.6,
                             color=("#3b6fb0", RED, "#3f9a4a")[j % 3]))
            if t > 1.0:
                o.append(_c(px_ - pf * 120 * sc, gy - 44 * sc, 10 * sc, "#f5c54a", 1.0, INK, 1.5 * sc))
        else:  # bringfood / carefeed
            p = _kneel(lean=10, head=4)
            reach(p, 1, min(120, gap - 50), -240 if name == "carefeed" else -170, lean=10)
            A["dy"] = 82 * sc * k
            A["face"] = dict(eyes="open", mouth="smile", brow=-2, gaze=(3, 0))
            hx, hy = W(min(120, gap - 50), -240 if name == "carefeed" else -170, A["dy"])
            o.append(_bowl(hx, hy + 10 * sc, sc * 0.8, seed + 2, fill="#c98a4a"))
            o.append(_puffs(hx, hy - 20 * sc, sc * 0.7, seed + 3, t, col="#ffffff"))
        A["pose"] = mix_pose(base, p, k)

    elif name in ("firststep", "headwrap"):
        if name == "firststep":
            wob = math.sin(t * 7)
            u = ease(_clamp((t - 0.8) / 0.6, 0, 1))
            p = pose(la=120 + 20 * wob, le=20, ra=100 - 20 * wob, re=30, ll=-20 * u, lk=-10, rl=20 * u, rk=-6, lean=8 * wob, head=-6)
            A["pose"] = mix_pose(base, p, k)
            A["dx"] = sx * 30 * u * sc
            A["face"] = dict(eyes="wide" if u < 1 else "closed", mouth="o" if u < 1 else "grin", brow=12 if u < 1 else -4)
            lx, ly = W(10, -20)
            o.append(_sticks(lx, gy - 110 * sc, lx, gy - 20 * sc, sc * 0.8, seed + 2, wraps=2))
            if u >= 1:
                o.append(_stars(W(0, -400)[0], gy - 420 * sc, sc, seed + 3, t, n=3))
        else:
            p = pose(ll=6, rl=-6, lean=-4, head=-6)
            reach(p, 1, 60, -360, lean=-4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="grin", brow=-2)
            hx, hy = W(0, -320)
            o.append(blob(circle_pts(hx, hy - 6 * sc, 46 * sc, 16, ry=20 * sc), seed + 2, LINEN, 0.6, outline=INK, w=2.5 * sc))
            o.append(_c(hx + sx * 30 * sc, hy - 14 * sc, 6 * sc, "#e9b4a8", 0.9))
            tx_, ty_ = W(60, -360)
            o.append(ink([(tx_, ty_ + 10 * sc), (tx_, ty_ - 18 * sc)], 7 * sc, seed + 3, amp=0.2))
            o.append(_stars(hx, hy - 110 * sc, sc * 0.7, seed + 4, t, n=3))

    elif name in ("kidhold", "kidcrutch", "helpwalk", "limpstick"):
        if name == "kidhold":
            b = abs(math.sin(t * 4))
            p = pose(ll=6, rl=-6, lean=-2, head=-6)
            gap = abs(px_ - cx) / sc
            reach(p, 1, min(80, gap - 40), -170, lean=-2)
            A["pose"] = mix_pose(base, p, k)
            A["dy"] = -6 * b * sc
            A["face"] = dict(eyes="closed" if (t % 2) > 1 else "open", mouth="grin", brow=-6)
        elif name == "kidcrutch":
            ph = t * 4
            p = pose(ll=10 * math.sin(ph), lk=-10, rl=-20, rk=-110, lean=6, head=-4)
            reach(p, 1, 40, -180, lean=6)
            A["pose"] = mix_pose(base, p, k)
            A["dy"] = -8 * abs(math.sin(ph)) * sc
            A["dx"] = sx * (30 * t - 50) * sc
            A["face"] = dict(eyes="open", mouth="smile", brow=-4)
            cx2 = cx + A["dx"] + sx * 46 * sc
            o.append(_crutch(cx2, gy, sc, seed + 2, top=-190))
            kx, ky = W(-12, -60, A["dy"])
            o.append(blob(circle_pts(kx + A["dx"], ky, 16 * sc, 10, ry=22 * sc), seed + 3, LEAF, 0.6, outline=INK, w=2 * sc))
        elif name == "helpwalk":
            gap = abs(px_ - cx) / sc
            p = pose(ll=14 * math.sin(t * 4), rl=-14 * math.sin(t * 4), lean=0, head=0)
            reach(p, 1, min(110, gap - 40), -200, lean=0)
            A["pose"] = mix_pose(base, p, k)
            A["dx"] = sx * (30 * t - 50) * sc
            A["face"] = dict(eyes="open", mouth="smile", brow=-4, gaze=(3, 2))
        else:  # limpstick: blind eye, a dead arm in a sling, a stick, a limp
            ph = t * 2.6
            lim = abs(math.sin(ph))
            p = pose(ra=8, re=60, ll=12 * math.sin(ph), lk=-10, rl=-12 * math.sin(ph), rk=-6, lean=8 + 6 * lim, head=8)
            reach(p, -1, 60, -100, lean=8)
            A["pose"] = mix_pose(base, p, k)
            A["dy"] = 10 * lim * sc
            A["dx"] = sx * (24 * t - 40) * sc
            A["face"] = dict(eyes="squint", mouth="flat", brow=10)
            sx2 = cx + A["dx"] + sx * 64 * sc
            o.append(ink([(sx2, gy), (sx2 - sx * 6 * sc, gy - 210 * sc)], 7 * sc, seed + 2, amp=0.4, color=WOOD_D))
            ex_, ey_ = W(14, -306, A["dy"])
            o.append(_c(ex_ + A["dx"], ey_, 12 * sc, "#7a5a8a", 0.55))
            shx, shy = W(-10, -200, A["dy"])
            o.append(ink([(shx + A["dx"] - 20 * sc, shy - 40 * sc), (shx + A["dx"], shy + 20 * sc), (shx + A["dx"] + 30 * sc, shy - 30 * sc)], 9 * sc, seed + 3,
                         amp=0.3, color=LINEN_D))
            if t < 2.0:
                ix, iy = cx + A["dx"] - sx * 170 * sc, gy - 460 * sc
                o.append(_icon_card(ix, iy, sc * 0.8, seed + 40, _ic_ear))
                o.append(_speech(ix + 70 * sc, iy - 70 * sc, sc * 0.7, seed + 41, "?"))

    elif name == "nobooks":
        p = pose(ll=6, rl=-6, lean=-2, head=-4)
        reach(p, 1, 14, -340, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed" if t > 1.6 else "open", mouth="smile", brow=-2)
        _icon_row(o, cx, gy, sc, seed + 2, t, (_ic_book, _ic_school), t0=0.1, gap=0.6)
        if t > 1.4:
            hx, hy = W(0, -400)
            o.append(_spark(hx, hy - 20 * sc, sc, seed + 9, t))

    elif name == "eyehurt":
        p = pose(ll=6, rl=-6, lean=-6, head=-6)
        reach(p, 1, 26, -312, lean=-6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="frown", brow=18)
        A["dx"] = -sx * 14 * sc * ease(_clamp(t / 0.3, 0, 1))
        ex_, ey_ = W(14, -306)
        o.append(_c(ex_ + A["dx"], ey_, 16 * sc, "#7a5a8a", 0.55))
        o.append(_stars(ex_ + A["dx"], ey_ - 110 * sc, sc * 0.8, seed + 2, t, n=3))
        if t < 0.5:
            o.append(_snap(ex_ - sx * 60 * sc, ey_, sc * 0.8, seed + 3, t))

    elif name in ("herbteach", "herbroot"):
        p = pose(ll=6, rl=-6, lean=-2, head=2)
        idx = 2 if name == "herbroot" else (0 if t < 1.8 else 1)
        reach(p, 1, 90, -320, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t * 3) % 1 < 0.5 else "smile", brow=6)
        hx, hy = W(90, -320)
        if idx == 0:
            o.append(_leaf_big(hx, hy - 20 * sc, sc * 0.8, seed + 2, rot=sx * 20))
        elif idx == 1:
            o.append(rect(hx - 12 * sc, hy - 60 * sc, hx + 12 * sc, hy + 4 * sc, seed + 3, "#9a7450", INK, 2 * sc, 0.4))
        else:
            o.append(ink([(hx, hy), (hx + 10 * sc, hy - 40 * sc), (hx - 6 * sc, hy - 80 * sc)], 9 * sc, seed + 4, amp=0.6, color="#c9a06a"))
            o.append(ink([(hx + 6 * sc, hy - 40 * sc), (hx + 30 * sc, hy - 60 * sc)], 4 * sc, seed + 5, amp=0.6, color="#c9a06a"))
        mx_, my_ = hx + sx * 90 * sc, hy - 90 * sc
        if idx < 2:
            o.append(_tick(mx_, my_, sc, seed + 6))
        else:
            o.append(_X((mx_ - 26 * sc, my_ - 26 * sc), (mx_ + 26 * sc, my_ + 26 * sc), sc * 0.8, seed + 7))

    elif name in ("dig_legskel", "dig_splint"):
        brush = math.sin(t * 14)
        p = _kneel(lean=30, head=24)
        reach(p, 1, 110 + 14 * brush, -100, lean=30)
        reach(p, -1, 70, -130, lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide" if t > 0.9 else "squint", mouth="o" if t > 0.9 else "flat", brow=10, gaze=(3, 3))
        gx = F(330)
        u = ease(_clamp(t / 1.0, 0, 1))
        pre.append(_skeleton_pit(gx, gy, sc * 0.9, seed + 2, missing_foot=(name == "dig_legskel"), splint=False, u=u) if sx > 0 else
                   '<g transform="translate(%.1f 0) scale(-1 1)">%s</g>' % (2 * gx, _skeleton_pit(gx, gy, sc * 0.9, seed + 2, missing_foot=(name == "dig_legskel"), u=u)))
        o.append(_dirt(F(170), gy - 6 * sc, sc, seed + 3, t))
        if name == "dig_legskel" and t > 1.0:
            ex_ = gx + sx * 110 * sc * 0.9
            o.append(_magnifier(ex_, gy - 90 * sc, sc, seed + 4))
        if name == "dig_splint":
            lift = ease(_clamp((t - 0.9) / 0.5, 0, 1))
            sx0 = gx - sx * 60 * sc
            o.append(_sticks(sx0 - 50 * sc, gy - 20 * sc - 150 * lift * sc, sx0 + 50 * sc, gy - 20 * sc - 150 * lift * sc, sc * 0.8, seed + 5).replace(HIDE_D, LINEN_D))
            if lift >= 1:
                o.append(_spark(sx0, gy - 220 * sc, sc, seed + 6, t))

    elif name in ("rodeo", "spearclose"):
        bx_ = F(300)
        if name == "rodeo":
            ph = (t * 0.8) % 1.0
            up = math.sin(ph * math.pi)
            p = pose(la=160, le=20, ra=140, re=40, ll=60, lk=-60, rl=-40, rk=-30, lean=-20, head=-20)
            A["pose"] = mix_pose(base, p, k)
            A["dy"] = -300 * up * sc
            A["dx"] = sx * 60 * up * sc
            A["rot"] = -sx * 360 * ph
            A["pivot"] = "hip"
            A["free"] = True
            A["face"] = dict(eyes="wide", mouth="o", brow=20)
            pre.append(_bison(bx_ - sx * 60 * sc, gy, sc * 0.9, seed + 2, t, f=-sx))
            o.append(_stars(cx + A["dx"], gy - 520 * sc + A["dy"], sc, seed + 3, t, n=4))
        else:
            th = 0.5 + 0.5 * math.sin(t * 4)
            p = pose(ll=40, lk=-30, rl=-30, rk=-10, lean=20 + 10 * th, head=10)
            reach(p, 1, 110 + 40 * th, -200, lean=20)
            reach(p, -1, 60 + 40 * th, -210, lean=20)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="grin", brow=20)
            hx, hy = W(110 + 40 * th, -200)
            o.append(ink([(hx - sx * 120 * sc, hy + 10 * sc), (hx + sx * 120 * sc, hy - 10 * sc)], 7 * sc, seed + 4, amp=0.2, color=WOOD_D))
            o.append(blob([(hx + sx * 120 * sc, hy - 18 * sc), (hx + sx * 160 * sc, hy - 12 * sc), (hx + sx * 120 * sc, hy - 2 * sc)], seed + 5, STONE, 0.2, outline=INK,
                          w=2 * sc, sharp=True))
            pre.append(_bison(F(330), gy, sc * 0.9, seed + 2, t * 0.5, f=-sx, charge=0.4))
            o.append(_speech(F(330), gy - 330 * sc, sc * 0.9, seed + 6, "!"))

    elif name == "sadfire":
        p = _sit(lean=20, head=30)
        reach(p, 1, 60, -140, lean=20)
        reach(p, -1, 50, -150, lean=20)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="closed", mouth="frown", brow=16)
        pre.append(_campfire(F(220), gy, sc * 0.7, seed + 2, t, lit=0.5))
        for j in range(3):
            v = (t * 0.4 + j / 3) % 1.0
            o.append(_c(F(220) + 20 * math.sin(v * 6 + j) * sc, gy - 120 * sc - 200 * v * sc, (10 + 20 * v) * sc, "#8a8a8a", 0.4 * (1 - v)))

    elif name == "tourniquet":
        p = pose(ll=6, rl=-6, lean=0, head=6)
        reach(p, 1, 110, -260 + 6 * math.sin(t * 3), lean=0)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 1.4) < 0.7 else "flat", brow=10, gaze=(3, 0))
        bx_, by_ = F(300), gy - 300 * sc
        pre.append(rect(bx_ - 110 * sc, by_ - 170 * sc, bx_ + 110 * sc, by_ + 170 * sc, seed + 2, "#fffdf6", INK, 3 * sc, 0.4))
        leg = [(bx_ - 30 * sc, by_ - 150 * sc), (bx_ + 30 * sc, by_ - 150 * sc), (bx_ + 24 * sc, by_ + 110 * sc), (bx_ + 60 * sc, by_ + 140 * sc),
               (bx_ - 24 * sc, by_ + 140 * sc), (bx_ - 24 * sc, by_ - 0 * sc)]
        o.append(blob(leg, seed + 3, "#f3d9bf", 0.6, outline=INK, w=2.5 * sc))
        o.append(ink([(bx_ - 4 * sc, by_ - 150 * sc), (bx_ + 6 * sc, by_ - 40 * sc), (bx_ - 2 * sc, by_ + 60 * sc), (bx_ + 4 * sc, by_ + 130 * sc)], 4 * sc, seed + 4, amp=0.6,
                     color=RED))
        o.append(ink([(bx_ + 10 * sc, by_ - 140 * sc), (bx_ + 14 * sc, by_ - 20 * sc), (bx_ + 10 * sc, by_ + 120 * sc)], 3 * sc, seed + 5, amp=0.6, color="#4a6fb0"))
        if t > 1.0:
            o.append(ink([(bx_ - 40 * sc, by_ - 80 * sc), (bx_ + 40 * sc, by_ - 90 * sc)], 9 * sc, seed + 6, amp=0.2, color=HIDE_D))

    elif name == "obsidian":
        p = pose(ll=6, rl=-6, lean=-4, head=-4)
        reach(p, 1, 80, -340, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o", brow=10, gaze=(3, -3))
        hx, hy = W(80, -340)
        o.append(_blade(hx + sx * 20 * sc, hy - 10 * sc, sc * 1.3, seed + 2, rot=-30 * sx))
        o.append(_spark(hx + sx * 60 * sc, hy - 40 * sc, sc * 0.8, seed + 3, t, col="#cfd8ff"))
        if t > 0.9:
            bx, by = _onscreen_xy(hx + sx * 260 * sc, hy - 20 * sc, 110 * sc, DW, DH)
            cont = (_c(bx, by, 110 * sc, "#fffdf6", 1.0) + _blade(bx - 10 * sc, by - 40 * sc, sc * 0.9, seed + 4, kind="obsidian")
                    + _blade(bx - 10 * sc, by + 40 * sc, sc * 0.9, seed + 5, kind="steel")
                    + ink([(bx + 66 * sc, by - 26 * sc), (bx + 82 * sc, by - 10 * sc)], 4 * sc, seed + 6, amp=0.1) )
            o.append(_bubble(bx, by, 110 * sc, (hx + sx * 40 * sc, hy - 20 * sc), seed + 7, cont))

    elif name == "medsrow":
        p = pose(ll=6, rl=-6, lean=-2, head=-4)
        reach(p, 1, 100, -300, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o", brow=8, gaze=(3, -2))
        items = (lambda x, y, s: _leaf_big(x, y, s * 0.8, seed + 2),
                 lambda x, y, s: _honeypot(x, y + 40 * s, s * 0.7, seed + 3, t, bees=False),
                 lambda x, y, s: _ant_big(x + 10 * s, y, s * 0.9, seed + 4))
        for j, fn in enumerate(items):
            t0 = 0.2 + 0.7 * j
            if t > t0:
                a = ease(_clamp((t - t0) / 0.25, 0, 1))
                x = cx + (j - 1) * 230 * sc
                o.append(_icon_card(x, max(gy - 470 * sc, 100 * sc + 20), sc * 1.1 * max(a, 0.05), seed + 10 * j, fn, crossed=t > t0 + 0.4, op=a))

    elif name in ("crookedbone", "clockspin"):
        p = pose(ll=6, rl=-6, lean=0, head=6)
        reach(p, 1, 110, -260 + 6 * math.sin(t * 2), lean=0)
        A["pose"] = mix_pose(base, p, k)
        tx_ = F(300)
        if name == "crookedbone":
            A["face"] = dict(eyes="open", mouth="frown", brow=14, gaze=(3, 0))
            pre.append(rect(tx_ - 140 * sc, gy - 470 * sc, tx_ + 140 * sc, gy - 170 * sc, seed + 2, "#fffdf6", INK, 3 * sc, 0.4))
            yy = gy - 320 * sc
            o.append(_bone((tx_ - 100 * sc, yy - 30 * sc), (tx_ - 4 * sc, yy), sc * 2.4, seed + 3))
            o.append(_bone((tx_ + 4 * sc, yy), (tx_ + 100 * sc, yy - 50 * sc), sc * 2.4, seed + 4))
            o.append(blob(circle_pts(tx_, yy, 26 * sc, 14, ry=17 * sc), seed + 5, "#f3e6c2", 0.6, outline=INK, w=3 * sc))
            if t > 0.8:
                o.append(_X((tx_ - 110 * sc, yy - 120 * sc), (tx_ + 110 * sc, yy + 100 * sc), sc * 1.3, seed + 6))
        else:
            A["face"] = dict(eyes="wide", mouth="o", brow=16, gaze=(3, -2))
            o.append(_clockface(tx_, gy - 360 * sc, 110 * sc, seed + 2, t=t, spin=t * 3.0))
            for j in range(3):
                a_ = t * 3 + j * 2.1
                o.append(_arrow((tx_ + math.cos(a_) * 150 * sc, gy - 360 * sc + math.sin(a_) * 150 * sc),
                                (tx_ + math.cos(a_ - 0.5) * 150 * sc, gy - 360 * sc + math.sin(a_ - 0.5) * 150 * sc), 5 * sc, seed + 5 + j))

    elif name == "deadarm":
        p = pose(ra=6, re=4, ll=6, rl=-6, lean=6, head=22)
        reach(p, -1, 30, -150, lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="frown", brow=14, gaze=(1, 4))
        ex_, ey_ = W(14, -306)
        o.append(_c(ex_, ey_, 16 * sc, "#7a5a8a", 0.6))
        shx, shy = W(26, -150)
        o.append(ink([(shx - 30 * sc, shy - 80 * sc), (shx, shy + 14 * sc), (shx + 30 * sc, shy - 80 * sc)], 10 * sc, seed + 3, amp=0.3, color=LINEN_D))
        hx, hy = W(0, -330)
        if (t % 2) > 1:
            o.append(_speech(hx + sx * 90 * sc, hy - 60 * sc, sc * 0.8, seed + 4, "..."))

    elif name == "yearspass":
        p = pose(ll=6, rl=-6, lean=8, head=8)
        reach(p, 1, 60, -190, lean=8)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=4)
        sx2 = cx + sx * 64 * sc
        o.append(ink([(sx2, gy), (sx2 - sx * 6 * sc, gy - 210 * sc)], 7 * sc, seed + 2, amp=0.4, color=WOOD_D))
        ex_, ey_ = W(14, -306)
        o.append(_c(ex_, ey_, 12 * sc, "#7a5a8a", 0.5))
        ph = (t * 0.9) % 1.0
        ax, ay = cx + (ph - 0.5) * 900 * sc, gy - 400 * sc - math.sin(ph * math.pi) * 120 * sc
        if int(t * 0.9) % 2 == 0:
            o.append(_c(ax, ay, 40 * sc, "#f5c54a", 1.0, INK, 3 * sc))
        else:
            o.append(_moon(ax, ay, sc * 0.8, seed + 4, t))
        season = int(t * 1.2) % 2
        r = random.Random(seed + int(t * 6))
        for j in range(8):
            xx, yy = cx + r.uniform(-400, 400) * sc, gy - r.uniform(50, 450) * sc
            o.append(_c(xx, yy, 6 * sc, "#ffffff" if season else "#d98a3a", 0.9))

    elif name == "knapblade":
        hit = abs(math.sin(t * 6))
        p = _sit(lean=18, head=20)
        reach(p, 1, 80, -170 - 50 * hit, lean=18)
        reach(p, -1, 70, -130, lean=18)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=6, gaze=(3, 3))
        cx_, cy_ = W(70, -130, A["dy"])
        o.append(blob(circle_pts(cx_, cy_, 30 * sc, 10, ry=20 * sc), seed + 2, OBSID, 0.6, outline=INK, w=2.5 * sc))
        hx, hy = W(80, -170 - 50 * hit, A["dy"])
        o.append(blob(circle_pts(hx, hy, 20 * sc, 10), seed + 3, STONE, 0.6, outline=INK, w=2.5 * sc))
        if hit < 0.25:
            o.append(_snap(cx_, cy_ - 20 * sc, sc * 0.6, seed + 4, t))
        for j in range(4):
            v = (t * 1.6 + j / 4) % 1.0
            o.append(blob(circle_pts(cx_ + sx * (20 + 120 * v) * sc + (j - 2) * 20 * sc, cy_ - 60 * math.sin(v * 3.14) * sc + 80 * v * sc, 7 * sc, 6), seed + 5 + j,
                          OBSID, 0.3, outline=INK, w=1 * sc))

    else:
        A["face"] = dict(eyes="open", mouth="smile", brow=0)

    if shift:
        A["dx"] = A.get("dx", 0.0) + shift
    return _finish(A, pre, o)


def _onscreen_xy(x, y, R, DW, DH):
    return (min(max(x, R + 30), DW - R - 30), min(max(y, R + 30), DH - R - 30))


def _snow_fall(cx, gy, s, seed, t, n=14):
    from inkline_acting_pleasure2 import _snowfall
    return _snowfall(cx, gy, s, seed, t, n=n)
