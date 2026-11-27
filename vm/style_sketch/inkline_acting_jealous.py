# -*- coding: utf-8 -*-
"""Acting for "Were Ancient Humans Jealous?" (the storyteller cut, the funny
one): the little fish and the big fish, the burning chest and the green-eyed
monster, the jealous dogs, titi monkeys and the cucumber-throwing capuchin,
the crying baby, mate guarding, the !Kung insulting the meat and swapping
arrows, gossip, two fathers, Neanderthal DNA, the Lovers of Valdaro,
Hammurabi's stone, the river test, Ptahhotep, Hera, the lead curse tablets,
Augustus and Julia, Catullus, and the phone.

Same contract as inkline_acting.action(). Pure functions of time and seed.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, RED, pose, mix_pose, ease
from inkline_acting import _base, _ramp, _clamp, reach
from inkline_acting_pleasure import (_W, _hearts, _heart, _bone, _stars, _drops, _sit, _bowl, BONE, BONE_D, WOOD, WOOD_D, WATER, GOLD)
from inkline_acting_afterdeath import _c, _e, _bubble, _arrow, _glow
from inkline_acting_pleasure2 import (_X, _spark, _puffs, _dirt, _magnifier, _scroll, _speech, _finish, STONE, STONE_D, PAPYRUS)
from inkline_acting_sleep import (_campfire, _tick, _snap, _moon, LEAF, LEAF_D)
from inkline_acting_injury import (_chimp, _icon_card, _onscreen_xy, _ic_phone, _ic_book, _crutch, _skeleton_pit, _kneel, _lie)

FISH, FISH_D = "#8fb8cf", "#5a86a0"
MEAT, MEAT_D = "#c8644a", "#8a3f2a"
GREEN, GREEN_D = "#7cc35a", "#3f7a2a"
DOG, DOG_D = "#c9955a", "#8a5f30"
TOY, TOY_D = "#d9d2c8", "#9a9188"
PUMPKIN, PUMPKIN_D = "#f08a2a", "#b85a10"
TITI, TITI_D, TITI_F = "#9a7a62", "#6a4e3a", "#d9b896"
CAPU, CAPU_D, CAPU_F = "#5a4535", "#3a2a20", "#f0dcc0"
CUKE, CUKE_D = "#6fae4a", "#3f7a2a"
GRAPE = "#8a4fa8"
LEAD, LEAD_D = "#9aa0a8", "#6a7078"
SEA, SEA_D = "#6fb3d6", "#3f86b0"
SAND = "#e9d49a"
STELE, STELE_D = "#3a3a44", "#22222a"
HEART = "#e0566f"


# ------------------------------------------------------------------ props
def _fish(x, y, s, seed, rot=0.0, big=1.0, flop=0.0):
    s = s * big
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot + 8 * flop, x, y)]
    o.append(blob(circle_pts(x, y, 46 * s, 16, ry=20 * s), seed, FISH, 0.8, outline=INK, w=2.5 * s))
    o.append(blob([(x - 40 * s, y), (x - 70 * s, y - 22 * s + 6 * flop * s), (x - 70 * s, y + 22 * s - 6 * flop * s)], seed + 1, FISH_D, 0.4, outline=INK, w=2.5 * s))
    o.append(_c(x + 26 * s, y - 5 * s, 5 * s, "#ffffff", 1.0, INK, 1.5 * s))
    o.append(_c(x + 27 * s, y - 5 * s, 2.4 * s, INK))
    for j in range(3):
        o.append(ink([(x - 10 * s + j * 14 * s, y - 12 * s), (x - 4 * s + j * 14 * s, y), (x - 10 * s + j * 14 * s, y + 12 * s)], 1.6 * s, seed + 3 + j, amp=0.2, color=FISH_D))
    o.append('</g>')
    return "".join(o)


def _meatleg(x, y, s, seed, rot=0.0, k=1.0):
    s = s * k
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)]
    o.append(_bone((x - 70 * s, y), (x - 10 * s, y), s * 1.6, seed))
    o.append(blob(circle_pts(x + 30 * s, y, 56 * s, 16, ry=40 * s), seed + 1, MEAT, 0.8, outline=INK, w=3 * s))
    o.append(ink([(x + 6 * s, y - 14 * s), (x + 40 * s, y - 20 * s)], 3 * s, seed + 2, amp=0.4, color="#e89a7a"))
    o.append('</g>')
    return "".join(o)


def _bell(x, y, s, seed, t=0.0):
    sw = 18 * math.sin(t * 14)
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (sw, x, y - 50 * s)]
    o.append(blob([(x - 36 * s, y + 20 * s), (x - 30 * s, y - 20 * s), (x - 14 * s, y - 44 * s), (x + 14 * s, y - 44 * s), (x + 30 * s, y - 20 * s), (x + 36 * s, y + 20 * s)],
                  seed, GOLD, 0.4, outline=INK, w=3 * s))
    o.append(rect(x - 40 * s, y + 16 * s, x + 40 * s, y + 26 * s, seed + 1, "#d9a73a", INK, 2.5 * s, 0.2))
    o.append(_c(x, y + 32 * s, 9 * s, INK))
    o.append('</g>')
    for j in range(3):
        a = -0.6 + j * 0.6
        for d in (-1, 1):
            L0 = 56 + 8 * math.sin(t * 20 + j)
            o.append(ink([(x + d * math.cos(a) * L0 * s, y - 10 * s + math.sin(a) * L0 * s), (x + d * math.cos(a) * (L0 + 22) * s, y - 10 * s + math.sin(a) * (L0 + 22) * s)],
                         4 * s, seed + 5 + j * 2 + d, amp=0.2, color=RED))
    return "".join(o)


def _monster(x, y, s, seed, t=0.0):
    """The green-eyed monster: a little green blob with big jealous eyes."""
    b = 1 + 0.06 * math.sin(t * 6)
    o = [blob(circle_pts(x, y, 46 * s * b, 16, ry=40 * s * b), seed, GREEN, 1.6, outline=INK, w=3 * s)]
    for d in (-1, 1):
        o.append(blob([(x + d * 20 * s, y - 34 * s), (x + d * 34 * s, y - 62 * s), (x + d * 38 * s, y - 30 * s)], seed + 2 + d, GREEN_D, 0.3, outline=INK, w=2 * s))
        o.append(_c(x + d * 16 * s, y - 6 * s, 13 * s, "#ffffff", 1.0, INK, 2 * s))
        o.append(_c(x + d * 16 * s + 4 * math.sin(t * 2) * s, y - 4 * s, 6 * s, "#3a8a2a"))
        o.append(ink([(x + d * 30 * s, y - 24 * s), (x + d * 6 * s, y - 18 * s)], 3 * s, seed + 5 + d, amp=0.1))
    o.append(ink([(x - 16 * s, y + 20 * s), (x - 6 * s, y + 14 * s), (x + 6 * s, y + 20 * s), (x + 16 * s, y + 14 * s)], 3 * s, seed + 8, amp=0.2))
    return "".join(o)


def _dog(x, gy, s, seed, t, f=1, pose_="sit", toy=False, op=1.0):
    """A small cartoon dog (or the stuffed toy dog when toy=True) facing f."""
    col, dark = (TOY, TOY_D) if toy else (DOG, DOG_D)
    o = ['<g opacity="%.2f">' % op]
    lunge = 0.0
    if pose_ == "snap":
        lunge = 20 * abs(math.sin(t * 9))
    if pose_ == "sleep":
        o.append(blob(circle_pts(x, gy - 26 * s, 70 * s, 16, ry=26 * s), seed, col, 0.8, outline=INK, w=3 * s))
        hx, hy = x + f * 60 * s, gy - 30 * s
        o.append(blob(circle_pts(hx, hy, 30 * s, 14, ry=24 * s), seed + 1, col, 0.6, outline=INK, w=3 * s))
        o.append(ink([(hx + f * 2 * s, hy - 2 * s), (hx + f * 14 * s, hy - 2 * s)], 2.5 * s, seed + 2, amp=0.1))
        o.append('</g>')
        return "".join(o)
    bx = x + f * lunge * s
    o.append(blob(circle_pts(bx, gy - 60 * s, 56 * s, 16, ry=34 * s), seed, col, 0.8, outline=INK, w=3 * s))
    for j, lx in enumerate((-36, -20, 24, 40)):
        o.append(ink([(bx + f * lx * s, gy - 40 * s), (bx + f * lx * s, gy)], 9 * s, seed + 2 + j, amp=0.2, color=dark))
    wag = 20 * math.sin(t * (14 if not toy else 18))
    o.append(ink([(bx - f * 50 * s, gy - 72 * s), (bx - f * (70 + 0.3 * wag) * s, gy - 100 * s + wag * 0.5 * s)], 7 * s, seed + 7, amp=0.3, color=dark))
    hx, hy = bx + f * 58 * s, gy - 104 * s
    o.append(blob(circle_pts(hx, hy, 32 * s, 14, ry=28 * s), seed + 8, col, 0.6, outline=INK, w=3 * s))
    o.append(blob([(hx - f * 20 * s, hy - 20 * s), (hx - f * 34 * s, hy + 12 * s), (hx - f * 8 * s, hy - 4 * s)], seed + 9, dark, 0.3, outline=INK, w=2 * s))
    o.append(_c(hx + f * 28 * s, hy + 6 * s, 6 * s, INK))
    if toy:
        o.append(ink([(hx + f * 4 * s, hy - 6 * s), (hx + f * 12 * s, hy - 2 * s)], 2.5 * s, seed + 10, amp=0.1))
        o.append(ink([(hx + f * 8 * s, hy - 12 * s), (hx + f * 4 * s, hy)], 2.5 * s, seed + 11, amp=0.1))
        o.append(_c(bx, gy - 60 * s, 6 * s, "#e05050", 0.8))
    else:
        o.append(_c(hx + f * 8 * s, hy - 6 * s, 5 * s, INK))
        if pose_ in ("snap", "shove"):
            o.append(ink([(hx - f * 4 * s, hy - 18 * s), (hx + f * 14 * s, hy - 12 * s)], 3 * s, seed + 12, amp=0.1))
        if pose_ == "snap":
            o.append(blob([(hx + f * 20 * s, hy + 10 * s), (hx + f * 40 * s, hy + 20 * s), (hx + f * 20 * s, hy + 24 * s)], seed + 13, "#ffffff", 0.1, outline=INK, w=2 * s))
    o.append('</g>')
    return "".join(o)


def _pumpkin(x, gy, s, seed):
    o = [blob(circle_pts(x, gy - 40 * s, 52 * s, 16, ry=40 * s), seed, PUMPKIN, 0.8, outline=INK, w=3 * s)]
    o.append(ink([(x, gy - 80 * s), (x + 6 * s, gy - 96 * s)], 6 * s, seed + 1, amp=0.2, color=LEAF_D))
    for d in (-1, 1):
        o.append(blob([(x + d * 22 * s, gy - 54 * s), (x + d * 10 * s, gy - 40 * s), (x + d * 32 * s, gy - 40 * s)], seed + 2 + d, "#3a2a10", 0.1))
    o.append(ink([(x - 24 * s, gy - 24 * s), (x - 8 * s, gy - 16 * s), (x + 8 * s, gy - 24 * s), (x + 24 * s, gy - 16 * s)], 4 * s, seed + 5, amp=0.1, color="#3a2a10"))
    return "".join(o)


def _titi(x, y, s, seed, f=1, mood="calm"):
    """A small titi monkey sitting on a branch at height y (its seat), tail hanging down."""
    o = [ink([(x - f * 10 * s, y), (x - f * 22 * s, y + 60 * s), (x - f * 8 * s, y + 120 * s), (x - f * 16 * s, y + 150 * s)], 9 * s, seed, amp=0.5, color=TITI_D)]
    o.append(blob(circle_pts(x, y - 30 * s, 30 * s, 14, ry=36 * s), seed + 1, TITI, 1.0, outline=INK, w=2.5 * s))
    hx, hy = x + f * 6 * s, y - 78 * s
    o.append(blob(circle_pts(hx, hy, 26 * s, 14), seed + 2, TITI, 1.0, outline=INK, w=2.5 * s))
    o.append(blob(circle_pts(hx + f * 6 * s, hy + 4 * s, 15 * s, 12, ry=13 * s), seed + 3, TITI_F, 0.4, outline=INK, w=1.5 * s))
    for d in (-1, 1):
        o.append(_c(hx + f * 6 * s + d * 6 * s, hy + 1 * s, 2.6 * s, INK))
    if mood == "upset":
        o.append(ink([(hx + f * 6 * s - 10 * s, hy - 10 * s), (hx + f * 6 * s - 2 * s, hy - 6 * s)], 2 * s, seed + 4, amp=0.1))
        o.append(ink([(hx + f * 6 * s + 10 * s, hy - 10 * s), (hx + f * 6 * s + 2 * s, hy - 6 * s)], 2 * s, seed + 5, amp=0.1))
        o.append(ink([(hx + f * 6 * s - 5 * s, hy + 12 * s), (hx + f * 6 * s + 5 * s, hy + 10 * s)], 2 * s, seed + 6, amp=0.2))
    return "".join(o)


def _branch(x0, x1, y, s, seed):
    return ink([(x0, y), ((x0 + x1) / 2, y + 6 * s), (x1, y - 4 * s)], 12 * s, seed, amp=0.5, color=WOOD_D)


def _screen(x, y, w, h, s, seed, col="#1d2733"):
    return (rect(x - w / 2 * s, y - h / 2 * s, x + w / 2 * s, y + h / 2 * s, seed, col, INK, 4 * s, 0.3)
            + rect(x - 10 * s, y + h / 2 * s, x + 10 * s, y + h / 2 * s + 40 * s, seed + 1, "#5a5a66", INK, 2 * s, 0.1))


def _brainpic(x, y, s, seed, glow=1.0, t=0.0):
    o = [blob(circle_pts(x, y, 70 * s, 18, ry=52 * s), seed, "#f2b8c6", 1.4, outline="#ffffff", w=3 * s)]
    for j in range(4):
        o.append(ink([(x - 50 * s + j * 24 * s, y - 34 * s), (x - 40 * s + j * 24 * s, y), (x - 50 * s + j * 24 * s, y + 30 * s)], 2.5 * s, seed + 1 + j, amp=0.6, color="#c9707f"))
    pul = 0.6 + 0.4 * math.sin(t * 6)
    o.append(_c(x + 6 * s, y - 6 * s, 26 * s * glow, "#ffd23a", 0.35 * pul * glow))
    o.append(_c(x + 6 * s, y - 6 * s, 12 * s * glow, "#ff8a2a", 0.9 * glow))
    return "".join(o)


def _cucumber(x, y, s, seed, rot=0.0):
    return ('<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)
            + blob(circle_pts(x, y, 30 * s, 14, ry=10 * s), seed, CUKE, 0.6, outline=INK, w=2 * s)
            + _c(x - 10 * s, y - 2 * s, 2 * s, "#cfe8b0") + _c(x + 8 * s, y + 2 * s, 2 * s, "#cfe8b0") + '</g>')


def _grapes(x, y, s, seed):
    o = [ink([(x, y - 30 * s), (x + 4 * s, y - 40 * s)], 3 * s, seed, amp=0.2, color=LEAF_D)]
    for r_ in range(3):
        for c_ in range(3 - r_):
            o.append(_c(x + (c_ - (2 - r_) / 2) * 12 * s, y - 20 * s + r_ * 11 * s, 7 * s, GRAPE, 1.0, INK, 1.2 * s))
    return "".join(o)


def _doll(x, y, s, seed):
    return (blob(circle_pts(x, y + 20 * s, 18 * s, 12, ry=26 * s), seed, "#e9a0b4", 0.6, outline=INK, w=2 * s)
            + _c(x, y - 14 * s, 15 * s, "#f3d9bf", 1.0, INK, 2 * s) + _c(x - 5 * s, y - 16 * s, 2 * s, INK) + _c(x + 5 * s, y - 16 * s, 2 * s, INK))


def _baby(x, y, s, seed):
    return (blob(circle_pts(x, y + 10 * s, 26 * s, 14, ry=18 * s), seed, "#f6efe2", 0.8, outline=INK, w=2 * s)
            + _c(x + 20 * s, y - 2 * s, 14 * s, "#f3d9bf", 1.0, INK, 2 * s) + ink([(x + 16 * s, y - 2 * s), (x + 20 * s, y)], 1.5 * s, seed + 1, amp=0.1)
            + ink([(x + 24 * s, y - 2 * s), (x + 28 * s, y)], 1.5 * s, seed + 2, amp=0.1))


def _arrowstick(x, y, s, seed, rot=0.0):
    return ('<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)
            + ink([(x - 70 * s, y), (x + 60 * s, y)], 4 * s, seed, amp=0.2, color=WOOD_D)
            + blob([(x + 60 * s, y - 8 * s), (x + 80 * s, y), (x + 60 * s, y + 8 * s)], seed + 1, STONE, 0.2, outline=INK, w=2 * s, sharp=True)
            + blob([(x - 70 * s, y), (x - 84 * s, y - 10 * s), (x - 60 * s, y)], seed + 2, RED, 0.2)
            + blob([(x - 70 * s, y), (x - 84 * s, y + 10 * s), (x - 60 * s, y)], seed + 3, RED, 0.2) + '</g>')


def _crown(x, y, s, seed, col=GOLD):
    return blob([(x - 30 * s, y + 12 * s), (x - 32 * s, y - 16 * s), (x - 16 * s, y), (x, y - 22 * s), (x + 16 * s, y), (x + 32 * s, y - 16 * s), (x + 30 * s, y + 12 * s)],
                seed, col, 0.2, outline=INK, w=2.5 * s, sharp=True)


def _stele(x, gy, s, seed, carved=1.0):
    o = [blob([(x - 70 * s, gy), (x - 64 * s, gy - 360 * s), (x - 40 * s, gy - 410 * s), (x + 40 * s, gy - 410 * s), (x + 64 * s, gy - 360 * s), (x + 70 * s, gy)], seed,
              STELE, 0.4, outline=INK, w=3 * s)]
    o.append(_c(x, gy - 340 * s, 34 * s, "#4a4a56", 1.0, "#6a6a76", 2 * s))
    n = int(10 * carved)
    for j in range(n):
        yy = gy - 280 * s + j * 24 * s
        o.append(ink([(x - 50 * s, yy), (x + 50 * s, yy)], 2 * s, seed + 2 + j, amp=0.6, color="#8a8a96", dash="5,4"))
    return "".join(o)


def _water(x0, x1, y, s, seed, t=0.0):
    o = [rect(x0, y, x1, y + 70 * s, seed, SEA, None, 0, 0.4)]
    for j in range(5):
        xx = x0 + (j + 0.5) * (x1 - x0) / 5 + 10 * math.sin(t * 2 + j) * s
        o.append(ink([(xx - 20 * s, y + 20 * s), (xx, y + 14 * s), (xx + 20 * s, y + 20 * s)], 3 * s, seed + 1 + j, amp=0.3, color="#ffffff"))
    return "".join(o)


def _splash(x, y, s, seed, t=0.0):
    o = []
    for j in range(7):
        a = math.pi + j * math.pi / 6
        L = 40 + 20 * ((t * 3 + j) % 1.0)
        o.append(_c(x + math.cos(a) * L * s, y + math.sin(a) * L * s, 7 * s, "#cfe9f6", 1.0, SEA_D, 1.5 * s))
    return "".join(o)


def _leadtab(x, y, s, seed, scratch=1.0, rot=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y), rect(x - 60 * s, y - 40 * s, x + 60 * s, y + 40 * s, seed, LEAD, INK, 2.5 * s, 0.6)]
    n = int(5 * scratch)
    for j in range(n):
        yy = y - 28 * s + j * 14 * s
        o.append(ink([(x - 48 * s, yy), (x + 48 * s, yy)], 1.8 * s, seed + 1 + j, amp=0.9, color=LEAD_D, sharp=True))
    o.append('</g>')
    return "".join(o)


def _helix(x, y, s, seed, t=0.0, h=260):
    o = []
    for j in range(13):
        u = j / 12.0
        yy = y - h / 2 * s + u * h * s
        a = u * 6.283 * 1.5 + t
        x1, x2 = x + math.sin(a) * 50 * s, x - math.sin(a) * 50 * s
        o.append(ink([(x1, yy), (x2, yy)], 4 * s, seed + j, amp=0.1, color=("#e0a03a" if j % 4 == 1 else "#7fb6d8")))
        o.append(_c(x1, yy, 6 * s, "#3f6fb0"))
        o.append(_c(x2, yy, 6 * s, "#c9584a"))
    return "".join(o)


def _sail(x, y, s, seed, f=1):
    m = x - f * 46 * s
    return (ink([(m, y - 20 * s), (m, y - 130 * s)], 4 * s, seed + 1, amp=0.1, color=WOOD_D)
            + blob([(m - f * 4 * s, y - 126 * s), (m - f * 52 * s, y - 50 * s), (m - f * 4 * s, y - 44 * s)], seed + 2, "#f6efe2", 0.3, outline=INK, w=2 * s))


def _hull(x, y, s, seed):
    return blob([(x - 70 * s, y - 20 * s), (x + 70 * s, y - 20 * s), (x + 50 * s, y + 10 * s), (x - 50 * s, y + 10 * s)], seed, WOOD, 0.4, outline=INK, w=3 * s, sharp=True)


def _boat(x, y, s, seed):
    return (blob([(x - 70 * s, y - 20 * s), (x + 70 * s, y - 20 * s), (x + 50 * s, y + 10 * s), (x - 50 * s, y + 10 * s)], seed, WOOD, 0.4, outline=INK, w=3 * s, sharp=True)
            + ink([(x + 10 * s, y - 20 * s), (x + 10 * s, y - 130 * s)], 4 * s, seed + 1, amp=0.1, color=WOOD_D)
            + blob([(x + 14 * s, y - 126 * s), (x + 70 * s, y - 50 * s), (x + 14 * s, y - 44 * s)], seed + 2, "#f6efe2", 0.3, outline=INK, w=2 * s))


def _island(x, y, s, seed):
    return (blob(circle_pts(x, y, 120 * s, 16, ry=36 * s), seed, SAND, 0.8, outline=INK, w=3 * s)
            + ink([(x + 10 * s, y - 20 * s), (x + 20 * s, y - 130 * s)], 8 * s, seed + 1, amp=0.4, color=WOOD_D)
            + "".join(ink([(x + 20 * s, y - 130 * s), (x + 20 * s + math.cos(a) * 60 * s, y - 130 * s + math.sin(a) * 30 * s + 14 * s)], 6 * s, seed + 2 + j, amp=0.4,
                          color=LEAF) for j, a in enumerate((0.2, 2.9, 1.0, 2.2))))


def _laurel(x, y, s, seed):
    o = []
    for d in (-1, 1):
        for j in range(4):
            a = math.pi / 2 + d * (0.6 + j * 0.35)
            o.append(blob(circle_pts(x + math.cos(a) * 30 * s, y - 10 * s - math.sin(a) * 18 * s, 7 * s, 8, ry=4 * s), seed + j * 2 + d, LEAF, 0.2, outline=LEAF_D, w=1 * s))
    return "".join(o)


def _tiara(x, y, s, seed):
    return blob([(x - 30 * s, y), (x - 20 * s, y - 20 * s), (x - 8 * s, y - 8 * s), (x, y - 30 * s), (x + 8 * s, y - 8 * s), (x + 20 * s, y - 20 * s), (x + 30 * s, y)], seed, GOLD,
                0.2, outline=INK, w=2 * s, sharp=True)


def _bolt(x, y, s, seed):
    return blob([(x, y - 60 * s), (x + 22 * s, y - 60 * s), (x + 8 * s, y - 16 * s), (x + 26 * s, y - 16 * s), (x - 10 * s, y + 50 * s), (x + 2 * s, y + 2 * s),
                 (x - 16 * s, y + 2 * s)], seed, "#ffe14a", 0.2, outline=INK, w=2.5 * s, sharp=True)


def _bigheart(x, y, s, seed, beat=1.0, crack=False):
    k = s * beat
    o = [blob([(x, y + 40 * k), (x - 46 * k, y - 6 * k), (x - 40 * k, y - 34 * k), (x - 18 * k, y - 42 * k), (x, y - 26 * k), (x + 18 * k, y - 42 * k), (x + 40 * k, y - 34 * k),
               (x + 46 * k, y - 6 * k)], seed, HEART, 0.6, outline=INK, w=3 * s)]
    if crack:
        o.append(ink([(x, y - 26 * k), (x - 8 * k, y - 6 * k), (x + 6 * k, y + 8 * k), (x - 4 * k, y + 30 * k)], 4 * s, seed + 1, amp=0.1, color=INK, sharp=True))
    return "".join(o)


def _cloud(x, y, s, seed, t=0.0, rain=True):
    o = [blob(circle_pts(x, y, 80 * s, 16, ry=36 * s), seed, "#8a8f9a", 1.4, outline=INK, w=3 * s)]
    if rain:
        for j in range(5):
            v = (t * 1.6 + j / 5) % 1.0
            xx = x - 60 * s + j * 30 * s
            o.append(ink([(xx, y + 40 * s + 80 * v * s), (xx - 4 * s, y + 56 * s + 80 * v * s)], 3 * s, seed + 1 + j, amp=0.1, color="#5f9fc4", opacity=1 - v))
    return "".join(o)


def _steam(x, y, s, seed, t=0.0, col="#ffffff"):
    o = []
    for j in range(3):
        v = (t * 1.4 + j / 3) % 1.0
        xx = x + (j - 1) * 30 * s + 10 * math.sin(v * 8 + j) * s
        o.append(_c(xx, y - 80 * v * s, (12 + 18 * v) * s, col, 0.85 * (1 - v), INK, 1.5 * s))
    return "".join(o)


def _house_icon(x, y, s):
    return (rect(x - 30 * s, y - 6 * s, x + 30 * s, y + 34 * s, 40, "#e9c39f", INK, 3 * s, 0.3)
            + blob([(x - 38 * s, y - 6 * s), (x, y - 36 * s), (x + 38 * s, y - 6 * s)], 41, "#c9584a", 0.3, outline=INK, w=3 * s, sharp=True))


def _man_icon(x, y, s, col="#9a7150"):
    return (rect(x - 14 * s, y - 2 * s, x + 14 * s, y + 34 * s, 44, col, INK, 2.5 * s, 0.3)
            + _c(x, y - 18 * s, 14 * s, "#f3d9bf", 1.0, INK, 2.5 * s))


def _woman_icon(x, y, s):
    return (_c(x, y - 18 * s, 14 * s, "#f3d9bf", 1.0, INK, 2.5 * s)
            + blob([(x - 22 * s, y + 34 * s), (x - 10 * s, y - 2 * s), (x + 10 * s, y - 2 * s), (x + 22 * s, y + 34 * s)], 42, "#e9a0b4", 0.3, outline=INK, w=2.5 * s)
            + blob(circle_pts(x, y - 26 * s, 16 * s, 10, ry=8 * s), 43, INK, 0.3))


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    A = _base(base)
    k = _ramp(secs)
    t = secs
    o, pre = [], []
    W = lambda px, py, dy=0.0: _W(cx, gy, sc, sx, px, py, dy)  # noqa: E731
    F = lambda dxx: cx + sx * dxx * sc  # noqa: E731
    px_ = partner_x if partner_x is not None else F(260)
    pf = 1 if px_ >= cx else -1
    gap = abs(px_ - cx) / sc

    NEAR = {"fightrival": 300, "sharefish": 290, "gossip": 270, "arrowswap": 300}
    shift = 0.0
    if name in NEAR and partner_x is not None and gap > NEAR[name]:
        shift = pf * (gap - NEAR[name]) / 2 * sc
        cx = cx + shift
        px_ = px_ - shift
        gap = NEAR[name]

    def stand(lean=0, head=0):
        return pose(ll=6, rl=-6, lean=lean, head=head)

    # ============================================================ the fish and the burn
    if name in ("fishproud", "bigfish", "sharefish"):
        p = stand(-4, -6)
        if name == "bigfish":
            reach(p, 1, 30, -330, lean=-4)
            reach(p, -1, -20, -300, lean=-4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="grin", brow=-8)
            hx, hy = W(10, -360)
            o.append(_fish(hx, hy, sc, seed + 2, rot=sx * 8, big=2.6, flop=math.sin(t * 6)))
            o.append(_spark(hx + sx * 120 * sc, hy - 60 * sc, sc, seed + 3, t))
        elif name == "sharefish":
            reach(p, 1, min(120, gap / 2 + 10), -230, lean=-2)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="closed", mouth="smile", brow=-4)
            if pf == sx or True:
                mx = (cx + px_) / 2
                if cx < px_:
                    o.append(_fish(mx, gy - 236 * sc, sc, seed + 2, big=1.4))
                    o.append(_hearts(mx, gy - 330 * sc, sc * 0.8, seed + 3, t, 2))
        else:
            reach(p, 1, 80, -300 + 6 * math.sin(t * 3), lean=-4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="smile", brow=-4)
            hx, hy = W(84, -306)
            o.append(_fish(hx + sx * 20 * sc, hy, sc, seed + 2, rot=-sx * 10, big=0.8, flop=math.sin(t * 7)))

    elif name in ("jealousburn", "glare", "envyfish", "greenmonster", "heartpound", "alarmbell"):
        if name in ("jealousburn", "glare", "envyfish"):
            sh = math.sin(t * 30)
            p = stand(8, 6)
            reach(p, 1, 24, -160, lean=8)
            reach(p, -1, -24, -160, lean=8)
            if name == "glare":
                reach(p, 1, -10, -210, lean=4)
                reach(p, -1, 10, -205, lean=4)
            A["pose"] = mix_pose(base, p, k)
            A["dx"] = 2.5 * sh * sc if name == "jealousburn" else 0.0
            A["face"] = dict(eyes="squint", mouth="frown" if name != "envyfish" else "wavy", brow=-22, gaze=(3, 0), blush=True)
            hx, hy = W(4, -300)
            o.append(_c(hx, hy, 40 * sc, "#e0563f", 0.25 + 0.15 * math.sin(t * 5)))
            if name == "jealousburn":
                o.append(_steam(hx, hy - 90 * sc, sc, seed + 2, t))
                for j in range(3):
                    v = (t * 1.5 + j / 3) % 1.0
                    fx_, fy_ = W((j - 1) * 22, -175)
                    o.append(blob([(fx_ - 13 * sc, fy_), (fx_ + 5 * sc * math.sin(t * 9 + j), fy_ - (40 + 45 * v) * sc), (fx_ + 13 * sc, fy_)],
                                  seed + 5 + j, "#f08a3c" if j != 1 else "#e0563f", 0.4, outline=INK, w=2 * sc, opacity=0.9 * (1 - 0.6 * v)))
            elif name == "envyfish":
                gx_, gy_ = W(4, -300)
                o.append(_c(gx_, gy_, 46 * sc, GREEN, 0.25))
                for d in (-1, 1):
                    o.append(_c(gx_ + d * 12 * sc + sx * 6 * sc, gy_ - 6 * sc, 7 * sc, GREEN, 0.9))
                bx, by = _onscreen_xy(gx_ - sx * 150 * sc, gy_ - 200 * sc, 90 * sc, DW, DH)
                o.append(_bubble(bx, by, 90 * sc, (gx_ - sx * 20 * sc, gy_ - 50 * sc), seed + 7,
                                 _c(bx, by, 90 * sc, "#fffdf6", 1.0) + _fish(bx, by, sc, seed + 8, big=1.3, flop=math.sin(t * 6))))
        elif name == "greenmonster":
            p = stand(-2, -4)
            reach(p, 1, 40, -150, lean=-2)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="wavy", brow=-14, gaze=(2, -3))
            hx, hy = W(0, -330)
            bx, by = _onscreen_xy(hx + sx * 230 * sc, hy - 120 * sc, 110 * sc, DW, DH)
            o.append(_bubble(bx, by, 110 * sc, (hx + sx * 50 * sc, hy - 30 * sc), seed + 2, _c(bx, by, 110 * sc, "#fffdf6", 1.0) + _monster(bx, by + 10 * sc, sc * 1.4, seed + 3, t)))
        elif name == "heartpound":
            beat = 1.0 + 0.25 * abs(math.sin(t * 7))
            p = stand(6, 4)
            reach(p, 1, 40, -170, lean=6)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="wide", mouth="wavy", brow=18)
            hx, hy = W(30, -168)
            o.append(_bigheart(hx, hy, sc * 0.5, seed + 2, beat=beat))
            o.append(_drops(W(0, -330)[0], gy - 350 * sc, sc, seed + 3, t * 2))
        else:  # alarmbell
            p = stand(-4, -10)
            reach(p, 1, 30, -330, lean=-4)
            reach(p, -1, -30, -330, lean=-4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="wide", mouth="o", brow=20)
            hx, hy = W(0, -330)
            o.append(_bell(hx, hy - 150 * sc, sc * 1.3, seed + 2, t))

    elif name == "smileat":
        p = stand(-4, -4)
        reach(p, 1, 60, -300 + 20 * math.sin(t * 5), lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="smile", brow=-6, blush=True)
        A["flip"] = px_ < cx
        o.append(_hearts((cx + px_) / 2, gy - 360 * sc, sc * 0.8, seed + 2, t, 2))

    elif name == "mateguard":
        p = pose(la=90, le=0, ra=90, re=0, ll=24, rl=-24, lean=-2, head=-6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="frown", brow=-18, gaze=(3, 0))
        A["dx"] = sx * 6 * math.sin(t * 3) * sc

    elif name == "losepartner":
        p = stand(14, 24)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="frown", brow=16, gaze=(3, 2))
        u = _clamp(t / 3.0, 0, 1)
        wx = F(170 + 150 * u)
        s3 = sc * 1.4
        hop = 3 * abs(math.sin(t * 6)) * sc
        o.append(_woman_icon(wx, gy - 150 * sc - hop, s3))
        o.append(_man_icon(wx + sx * 50 * sc, gy - 150 * sc - hop, s3))
        o.append(_heart(wx + sx * 25 * sc, gy - 230 * sc, sc * 0.35, seed + 4))
        o.append(_bigheart(W(0, -420)[0], gy - 440 * sc, sc * 0.6, seed + 3, crack=u > 0.3))

    elif name == "fightrival":
        sh = math.sin(t * 16)
        p = stand(18, 4)
        reach(p, 1, min(130, gap - 70), -300 + 10 * sh, lean=18)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="grin" if (t % 1) < 0.5 else "o", brow=-24)
        A["dx"] = pf * 6 * sh * sc
        if cx < px_:
            mx = (cx + px_) / 2
            o.append(_snap(mx, gy - 330 * sc, sc * 0.9, seed + 2, t))
            o.append(_stars(mx, gy - 440 * sc, sc, seed + 3, t, n=3))

    elif name == "campsplit":
        p = stand(0, -4)
        reach(p, 1, 26, -330, lean=0)
        reach(p, -1, -26, -330, lean=0)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="o", brow=22)
        u = _clamp(t / 3.0, 0, 1)
        cr = [(cx + (12 if j % 2 else -12) * sc * (1 + j * 0.3), gy + 60 * sc - j * 40 * sc * (0.4 + u)) for j in range(6)]
        pre.append(ink(cr, 5 * sc, seed + 2, amp=0.1, color=INK, sharp=True))
        s3 = sc * 1.4
        for d in (-1, 1):
            x0 = cx + d * (150 + 170 * u) * sc
            hop = 3 * abs(math.sin(t * 6 + d)) * sc
            pre.append(_man_icon(x0, gy - 150 * sc - hop, s3))
            pre.append(_woman_icon(x0 + d * 45 * sc, gy - 150 * sc - hop, s3))
            pre.append(_man_icon(x0 + d * 90 * sc, gy - 150 * sc - hop, s3, col="#6f8a5a"))
        o.append(_bigheart(W(0, -430)[0], gy - 450 * sc, sc * 0.5, seed + 3, crack=True))

    # ============================================================ animals (the watcher is doc)
    elif name in ("dogjealous", "dogshove", "dogsnap", "dogbook", "dogpet", "dogtoy", "dogangry"):
        p = _kneel(lean=14, head=10)
        reach(p, 1, 110, -150 + 8 * math.sin(t * 4), lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        calm = name in ("dogjealous", "dogbook", "dogpet", "dogtoy", "dogangry")
        A["face"] = dict(eyes="closed" if calm else "wide", mouth="smile" if calm else "o", brow=4)
        tx_ = F(160)
        if name == "dogpet":
            pre.append(_dog(tx_ + sx * 10 * sc, gy, sc, seed + 4, t, f=-sx))
            o.append(_hearts(tx_, gy - 220 * sc, sc * 0.8, seed + 5, t, 3))
        elif name == "dogtoy":
            pre.append(_dog(tx_, gy, sc * 0.9, seed + 6, t, f=-sx, toy=True))
            if (t % 0.9) < 0.5:
                o.append(_speech(tx_ - sx * 30 * sc, gy - 210 * sc, sc * 0.8, seed + 8, "!"))
            o.append(_spark(tx_ + sx * 60 * sc, gy - 160 * sc, sc * 0.6, seed + 9, t))
        elif name == "dogbook":
            if int(t / 2) % 2 == 0:
                o.append(_icon_card(tx_, gy - 140 * sc, sc * 0.7, seed + 2, _ic_book))
            else:
                pre.append(_pumpkin(tx_, gy, sc * 0.8, seed + 3))
            pre.append(_dog(F(330), gy, sc, seed + 4, t, f=-sx, pose_="sleep"))
            o.append(_speech(F(330), gy - 120 * sc, sc * 0.7, seed + 5, "..."))
        else:
            pre.append(_dog(tx_, gy, sc * 0.9, seed + 6, t, f=-sx, toy=True))
            if name in ("dogjealous", "dogangry"):
                pre.append(_dog(F(360), gy, sc, seed + 7, t, f=-sx, pose_="sit"))
                if name == "dogjealous":
                    o.append(_speech(F(390), gy - 200 * sc, sc * 0.7, seed + 8, "!"))
                else:
                    o.append(_cloud(F(380), gy - 260 * sc, sc * 0.6, seed + 8, t))
            elif name == "dogshove":
                u = ease(_clamp(t / 0.6, 0, 1))
                o.append(_dog(F(330 - 140 * u), gy, sc, seed + 7, t, f=-sx, pose_="shove"))
            else:
                o.append(_dog(F(280), gy, sc, seed + 7, t, f=-sx, pose_="snap"))
                o.append(_snap(F(200), gy - 110 * sc, sc * 0.6, seed + 9, t))

    elif name in ("titicouple", "titiwatch", "capuchin", "cucumberthrow", "chimpchase", "chimpguard", "capuangry"):
        p = _kneel(lean=14, head=0)
        reach(p, 1, 50, -230, lean=14)
        reach(p, -1, 30, -240, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide", mouth="o" if (t % 2) < 1 else "smile", brow=14, gaze=(3, 0))
        nx, ny = W(52, -236, A["dy"])
        o.append(rect(nx - 16 * sc, ny - 22 * sc, nx + 16 * sc, ny + 22 * sc, seed + 1, "#fffdf6", INK, 2 * sc, 0.2))
        ax = F(380)
        f = -sx
        if name in ("titicouple", "titiwatch"):
            by = gy - 300 * sc
            pre.append(_branch(ax - 260 * sc, ax + 260 * sc, by, sc, seed + 2))
            if name == "titicouple":
                pre.append(_titi(ax - 40 * sc, by, sc * 1.2, seed + 3, f=1))
                pre.append(_titi(ax + 40 * sc, by, sc * 1.2, seed + 4, f=-1))
                o.append(_hearts(ax, by - 170 * sc, sc * 0.7, seed + 5, t, 2))
            else:
                pre.append(_titi(ax - f * 170 * sc, by, sc * 1.2, seed + 3, f=f, mood="upset"))
                pre.append(_titi(ax + f * 40 * sc, by, sc * 1.2, seed + 4, f=f))
                pre.append(_titi(ax + f * 130 * sc, by, sc * 1.2, seed + 6, f=-f))
                o.append(_speech(ax - f * 170 * sc, by - 170 * sc, sc * 0.7, seed + 7, "!"))
        elif name == "chimpchase":
            u = (t * 0.4) % 1.0
            ax = F(200)
            b1, _, _ = _chimp(ax + sx * (-40 + 80 * u) * sc, gy, sc * 1.1, seed + 3, t, f=sx, arm=0.9)
            b2, _, _ = _chimp(ax + sx * (110 + 90 * u) * sc, gy, sc * 0.8, seed + 4, t, f=sx, arm=0.1)
            pre.append(b2)
            pre.append(b1)
            o.append(_dirt(ax + sx * (-40 + 80 * u) * sc, gy - 6 * sc, sc, seed + 5, t))
        elif name == "chimpguard":
            ax = F(300)
            b1, _, hd1 = _chimp(ax - sx * 70 * sc, gy, sc * 1.1, seed + 3, t, f=-sx, arm=0.7)
            b2, _, hd2 = _chimp(ax + sx * 70 * sc, gy, sc * 0.85, seed + 4, t, f=-sx, arm=0.2)
            pre.append(b2)
            pre.append(b1)
            o.append(_speech(hd1[0], hd1[1] - 100 * sc, sc * 0.7, seed + 5, "!"))
        else:
            b1, h1, hd1 = _chimp(ax - 100 * sc, gy, sc * 0.8, seed + 3, t, f=1, arm=0.6, col=CAPU, dark=CAPU_D, facec=CAPU_F)
            b2, h2, hd2 = _chimp(ax + 100 * sc, gy, sc * 0.8, seed + 4, t, f=-1, arm=0.6, col=CAPU, dark=CAPU_D, facec=CAPU_F)
            pre.append(b1)
            pre.append(b2)
            gl, cu = (h1, h2) if f > 0 else (h2, h1)
            o.append(_grapes(gl[0], gl[1], sc, seed + 5))
            if name == "capuchin":
                o.append(_cucumber(cu[0], cu[1], sc, seed + 6))
            elif name == "capuangry":
                hd = hd1 if f < 0 else hd2
                o.append(_cloud(hd[0], hd[1] - 95 * sc, sc * 0.45, seed + 6, t))
                o.append(_snap(hd[0], hd[1] - 30 * sc, sc * 0.6, seed + 7, t))
            else:
                v = (t * 1.2) % 1.0
                o.append(_cucumber(cu[0] + (gl[0] - cu[0]) * 0.0 + f * 0 + (cx - cu[0]) * v * 0.6, cu[1] - 160 * math.sin(v * math.pi) * sc, sc, seed + 6, rot=v * 720))
                o.append(_speech((hd1 if f < 0 else hd2)[0], (hd1 if f < 0 else hd2)[1] - 90 * sc, sc * 0.7, seed + 7, "!"))

    elif name in ("brainscan", "brainpain", "hormonebars", "timeline", "timelineold", "dnahelix", "cluewall", "loverscard"):
        p = stand(0, 6)
        reach(p, 1, 110, -260 + 6 * math.sin(t * 3), lean=0)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 1.4) < 0.7 else "smile", brow=10, gaze=(3, 0))
        bx_, by_ = F(300), gy - 330 * sc
        if name in ("brainscan", "brainpain"):
            pre.append(_screen(bx_, by_, 260, 200, sc, seed + 2))
            o.append(_brainpic(bx_, by_, sc * 1.1, seed + 3, glow=_clamp(t / 0.8, 0.2, 1.0) if name == "brainscan" else 1.0, t=t))
            if name == "brainpain":
                o.append(_arrow((bx_ + sx * 10 * sc, by_ + 10 * sc), (bx_ - sx * 60 * sc, by_ + 50 * sc), 5 * sc, seed + 4))
                o.append(_bigheart(bx_ - sx * 90 * sc, by_ + 60 * sc, sc * 0.35, seed + 5, crack=(t % 1.2) > 0.4))
        elif name == "hormonebars":
            pre.append(rect(bx_ - 140 * sc, by_ - 150 * sc, bx_ + 140 * sc, by_ + 150 * sc, seed + 2, "#fffdf6", INK, 3 * sc, 0.4))
            for j, (col, hmax) in enumerate((("#e0563f", 220), ("#3f6fb0", 180))):
                hh = hmax * _clamp(t / 1.2, 0.15, 1.0)
                x0 = bx_ - 90 * sc + j * 110 * sc
                o.append(rect(x0, by_ + 120 * sc - hh * sc, x0 + 70 * sc, by_ + 120 * sc, seed + 3 + j, col, INK, 2.5 * sc, 0.2))
                o.append(_arrow((x0 + 35 * sc, by_ + 110 * sc - hh * sc), (x0 + 35 * sc, by_ + 70 * sc - hh * sc), 4 * sc, seed + 6 + j))
        elif name in ("timeline", "timelineold"):
            y0 = gy - 300 * sc
            x0, x1 = sorted((F(90), F(640)))
            x0, x1 = max(x0, 40.0), min(x1, DW - 40.0)
            o.append(_arrow((x0, y0), (x1, y0), 7 * sc, seed + 2))
            items = (lambda x, y: _titi(x, y + 34 * sc, sc * 0.6, seed + 4), lambda x, y: _dog(x, y + 60 * sc, sc * 0.5, seed + 3, t),
                     lambda x, y: _baby(x, y + 10 * sc, sc * 1.1, seed + 5), lambda x, y: _house_icon(x, y, sc * 1.1))
            n = len(items)
            for j, fn in enumerate(items):
                xx = x0 + (x1 - x0) * (j + 0.6) / (n + 0.4)
                if name == "timelineold" or t > 0.2 + 0.5 * j:
                    o.append(fn(xx, y0 - 60 * sc))
                if name == "timeline" and j < 3 and t > 0.45 + 0.5 * j:
                    o.append(_monster(xx, y0 - 170 * sc, sc * 0.4, seed + 9 + j, t))
            if name == "timelineold":
                mx_ = x0 + 30 * sc
                o.append(_glow(mx_, y0 - 120 * sc, 70 * sc, 0.5, "#c8f0a0"))
                o.append(_monster(mx_, y0 - 120 * sc, sc * 0.55, seed + 12, t))
                xb = x0 + (x1 - x0) * 2.6 / (n + 0.4)
                o.append(_spark(xb, y0 - 160 * sc, sc * 0.6, seed + 13, t))
        elif name == "dnahelix":
            o.append(_helix(bx_, by_, sc, seed + 2, t))
        elif name == "cluewall":
            pre.append(rect(bx_ - 160 * sc, by_ - 160 * sc, bx_ + 160 * sc, by_ + 160 * sc, seed + 2, "#c9a06a", INK, 3 * sc, 0.4))
            pts = [(bx_ - 100 * sc, by_ - 90 * sc), (bx_ + 90 * sc, by_ - 80 * sc), (bx_ - 70 * sc, by_ + 80 * sc), (bx_ + 100 * sc, by_ + 90 * sc), (bx_, by_)]
            for a, b in ((0, 4), (1, 4), (2, 4), (3, 4), (0, 1)):
                o.append(ink([pts[a], pts[b]], 2.5 * sc, seed + 3 + a, amp=0.2, color=RED))
            for j, (x, y) in enumerate(pts):
                o.append(rect(x - 34 * sc, y - 24 * sc, x + 34 * sc, y + 24 * sc, seed + 10 + j, "#fffdf6", INK, 2 * sc, 0.3))
                o.append(_c(x, y - 20 * sc, 5 * sc, RED))
            o.append(_dog(pts[0][0], pts[0][1] + 18 * sc, sc * 0.25, seed + 20, t))
            o.append(_titi(pts[1][0], pts[1][1] + 16 * sc, sc * 0.35, seed + 21))
            o.append(_baby(pts[2][0] - 10 * sc, pts[2][1], sc * 0.8, seed + 22))
            o.append(_bone((pts[3][0] - 24 * sc, pts[3][1]), (pts[3][0] + 24 * sc, pts[3][1]), sc * 1.2, seed + 23))
            o.append(_speech(pts[4][0], pts[4][1], sc * 0.6, seed + 24, "?"))
        else:  # loverscard: the Lovers of Valdaro in a glass case
            pre.append(rect(bx_ - 180 * sc, gy - 150 * sc, bx_ + 180 * sc, gy, seed + 2, "#efece6", INK, 3 * sc, 0.4))
            pre.append(_skeleton_pit(bx_, gy - 150 * sc, sc * 0.6, seed + 3))
            pre.append(_skeleton_pit(bx_ + 10 * sc, gy - 170 * sc, sc * 0.6, seed + 4).replace("#9a7150", "none"))
            o.append(rect(bx_ - 180 * sc, gy - 330 * sc, bx_ + 180 * sc, gy - 150 * sc, seed + 5, "#dff1fb", "#7f97a8", 3 * sc, 0.4).replace('fill="#dff1fb"', 'fill="#dff1fb" fill-opacity="0.25"'))
            o.append(_hearts(bx_, gy - 380 * sc, sc * 0.9, seed + 6, t, 2))

    # ============================================================ babies
    elif name in ("dollhug", "carrybaby"):
        p = stand(-4, 6)
        reach(p, 1, 30, -220, lean=-4)
        reach(p, -1, -10, -215, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="smile", brow=-4)
        hx, hy = W(16, -230)
        o.append(_doll(hx, hy, sc * 1.1, seed + 2) if name == "dollhug" else _baby(hx - sx * 20 * sc, hy, sc * 1.2, seed + 2))
        o.append(_hearts(hx, hy - 120 * sc, sc * 0.6, seed + 3, t, 1))

    elif name == "babycry":
        hop = abs(math.sin(t * 8))
        p = pose(la=160, le=20, ra=160, re=20, ll=10 * math.sin(t * 9), rl=-10 * math.sin(t * 9), lean=-6, head=-10)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -6 * hop * sc
        A["face"] = dict(eyes="closed", mouth="o", brow=24)
        hx, hy = W(0, -260, A["dy"])
        for d in (-1, 1):
            for j in range(2):
                v = (t * 2 + j * 0.5) % 1.0
                o.append(_c(hx + d * (30 + 40 * v) * sc, hy + 10 * sc + 30 * v * sc, 6 * sc, WATER, 1 - v, None))
        o.append(_speech(hx + sx * 70 * sc, hy - 80 * sc, sc * 0.8, seed + 3, "!"))

    # ============================================================ hunters
    elif name in ("bringmeat", "meatbrag", "meatsad", "crownbrag"):
        if name == "bringmeat":
            p = stand(4, 4)
            reach(p, 1, min(120, gap - 60), -230, lean=4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="smile", brow=-2)
            hx, hy = W(min(120, gap - 60), -230)
            o.append(_meatleg(hx + sx * 20 * sc, hy, sc, seed + 2, rot=-sx * 10, k=0.8))
        elif name == "meatbrag":
            p = stand(-12, -12)
            reach(p, 1, 40, -360, lean=-12)
            reach(p, -1, -30, -150, lean=-12)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="grin", brow=-10)
            hx, hy = W(40, -360)
            o.append(_meatleg(hx, hy - 20 * sc, sc, seed + 2, rot=-sx * 60, k=1.6))
            o.append(_spark(hx, hy - 160 * sc, sc, seed + 3, t))
        elif name == "meatsad":
            p = stand(14, 26)
            reach(p, 1, 60, -170, lean=14)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="frown", brow=18, gaze=(2, 3))
            hx, hy = W(60, -170)
            o.append(_meatleg(hx + sx * 20 * sc, hy + 20 * sc, sc, seed + 2, rot=sx * 70, k=1.3))
            o.append(_cloud(W(0, -480)[0], gy - 520 * sc, sc * 0.6, seed + 3, t))
        else:
            p = stand(-14, -16)
            reach(p, 1, 40, -170, lean=-14)
            reach(p, -1, -40, -170, lean=-14)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="closed", mouth="smile", brow=-14)
            hx, hy = W(0, -360)
            o.append(_crown(hx, hy - 20 * sc, sc * 1.3, seed + 2))
            o.append(_spark(hx, hy - 80 * sc, sc, seed + 3, t))

    elif name == "meatinsult":
        p = stand(-6, -4)
        reach(p, 1, min(120, gap - 60), -280, lean=-6)
        reach(p, -1, -10, -200, lean=-6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="grin", brow=-6)
        A["dy"] = -4 * abs(math.sin(t * 9)) * sc
        hx, hy = W(0, -330)
        if (t % 1.6) < 0.8:
            o.append(_speech(hx + sx * 80 * sc, hy - 60 * sc, sc * 0.9, seed + 3, "..."))
        else:
            b = _onscreen_xy(hx + sx * 160 * sc, hy - 110 * sc, 70 * sc, DW, DH)
            o.append(_c(b[0], b[1], 70 * sc, "#fffdf6", 1.0, INK, 3 * sc) + _bone((b[0] - 40 * sc, b[1]), (b[0] + 40 * sc, b[1]), sc * 1.6, seed + 4))

    elif name == "arrowswap":
        p = stand(4, 4)
        reach(p, 1, min(120, gap / 2 - 10), -240, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=-2)
        hx, hy = W(min(120, gap / 2 - 10), -240)
        o.append(_arrowstick(hx, hy - 6 * sc, sc * 0.8, seed + 2, rot=(0 if sx > 0 else 180) + 30 * math.sin(t * 2)))

    elif name == "twodads":
        b = abs(math.sin(t * 4))
        p = pose(la=150, le=20, ra=150, re=20, ll=6, rl=-6, lean=0, head=-8)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -8 * b * sc
        A["face"] = dict(eyes="closed", mouth="grin", brow=-8)
        o.append(_hearts(cx, gy - 360 * sc, sc, seed + 2, t, 3))

    elif name == "gossip":
        p = stand(10, 10)
        reach(p, 1, 30, -300, lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o" if (t % 0.8) < 0.4 else "smile", brow=-8, gaze=(3, 0))
        if cx < px_:
            mx = (cx + px_) / 2
            ic = int(t / 0.9) % 3
            yy = gy - 430 * sc - 10 * math.sin(t * 3) * sc
            o.append(_c(mx, yy, 56 * sc, "#fffdf6", 1.0, INK, 3 * sc))
            if ic == 0:
                o.append(_heart(mx, yy, sc * 0.8, seed + 3))
            elif ic == 1:
                o.append(_bigheart(mx, yy, sc * 0.6, seed + 4, crack=True))
            else:
                o.append(_speech(mx, yy, sc * 0.8, seed + 5, "!"))

    # ============================================================ written down
    elif name in ("lawstone", "forgive", "riverthrow", "lawcheat"):
        p = stand(4, 2)
        if name == "lawcheat":
            reach(p, 1, 110, -300, lean=4)
            A["face"] = dict(eyes="squint", mouth="frown", brow=-16)
            for j, fn in enumerate((_woman_icon, _man_icon, _man_icon)):
                if t > 0.2 + 0.4 * j:
                    x = F(330) + (j - 1) * 120 * sc
                    o.append(_icon_card(x, max(gy - 560 * sc, 100 * sc + 20), sc * 0.9, seed + 10 * j, fn, crossed=(j == 2 and t > 1.4)))
        elif name == "lawstone":
            ch = math.sin(t * 10)
            reach(p, 1, 110, -260 + 20 * ch, lean=4)
            A["face"] = dict(eyes="squint", mouth="flat", brow=-10)
        elif name == "forgive":
            p = pose(la=60, le=100, ra=60, re=100, ll=6, rl=-6, lean=-2, head=-4)
            A["face"] = dict(eyes="closed", mouth="smile", brow=-4)
        else:
            reach(p, 1, 110, -320, lean=4)
            A["face"] = dict(eyes="squint", mouth="frown", brow=-18)
        A["pose"] = mix_pose(base, p, k)
        pre.append(_stele(F(330), gy, sc, seed + 2, carved=_clamp(0.3 + t / 2.0, 0, 1)))
        if name == "lawstone":
            hx, hy = W(110, -260 + 20 * math.sin(t * 10))
            o.append(ink([(hx, hy), (hx + sx * 30 * sc, hy - 20 * sc)], 6 * sc, seed + 3, amp=0.1, color=STONE_D))
            if math.sin(t * 10) > 0.6:
                o.append(_spark(hx + sx * 40 * sc, hy - 20 * sc, sc * 0.5, seed + 4, t))
        elif name == "forgive":
            o.append(_hearts(W(0, -400)[0], gy - 420 * sc, sc, seed + 3, t, 2))
        elif name == "riverthrow":
            bx, by = _onscreen_xy(F(330), gy - 560 * sc, 110 * sc, DW, DH)
            cont = _c(bx, by, 110 * sc, "#bfe1f2", 1.0) + _water(bx - 110 * sc, bx + 110 * sc, by + 20 * sc, sc, seed + 5, t) + _splash(bx, by + 20 * sc, sc * 1.2, seed + 6, t)
            for d in (-1, 1):
                cont += _c(bx + d * 18 * sc, by - 10 * sc, 16 * sc, "#f3d9bf", 1.0, INK, 2 * sc)
            cont += ink([(bx - 34 * sc, by + 4 * sc), (bx + 34 * sc, by + 4 * sc)], 4 * sc, seed + 7, amp=0.3, color="#8a5f36")
            o.append(_bubble(bx, by, 110 * sc, (F(330), gy - 400 * sc), seed + 8, cont))

    elif name == "riverjump":
        u = _clamp(t / 1.4, 0, 1)
        up = math.sin(min(1.0, u * 1.6) * math.pi)
        p = pose(la=160, le=10, ra=160, re=10, ll=30, lk=-40, rl=-10, rk=-30, lean=-4, head=-8)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = (-140 * up + 240 * max(0.0, u - 0.62) / 0.38) * sc
        A["dx"] = sx * 120 * u * sc
        A["face"] = dict(eyes="wide", mouth="o", brow=20)
        o.append(_water(cx - 500 * sc, cx + 600 * sc, gy - 30 * sc, sc, seed + 2, t))
        if u > 0.62:
            o.append(_splash(cx + A["dx"], gy - 30 * sc, sc * 1.4, seed + 3, t))
        if t > 2.2:
            o.append(_c(cx + A["dx"], gy - 40 * sc, 36 * sc, "#f3d9bf", 1.0, INK, 3 * sc))
            o.append(_tick(cx + A["dx"] + 70 * sc, gy - 120 * sc, sc, seed + 4))

    elif name in ("ptahwarn", "lovepoem"):
        p = stand(0, 4)
        if name == "ptahwarn":
            wag = math.sin(t * 9)
            reach(p, 1, 50 + 10 * wag, -360, lean=0)
            A["face"] = dict(eyes="squint", mouth="flat", brow=-12)
            A["pose"] = mix_pose(base, p, k)
            for j, fn in enumerate((_house_icon, _woman_icon)):
                if t > 0.2 + 0.5 * j:
                    x = cx + sx * (230 + 200 * j) * sc
                    o.append(_icon_card(x, max(gy - 470 * sc, 100 * sc + 20), sc, seed + 10 * j, fn, crossed=(j == 1 and t > 1.0)))
        else:
            wr = math.sin(t * 8)
            reach(p, 1, 100 + 8 * wr, -220, lean=4)
            A["face"] = dict(eyes="closed" if (t % 2) > 1 else "open", mouth="smile", brow=-6, gaze=(3, 3))
            A["pose"] = mix_pose(base, p, k)
            hx, hy = W(110, -210)
            o.append(_scroll(hx + sx * 40 * sc, hy + 10 * sc, sc * 0.9, seed + 2, unroll=1.0))
            o.append(_hearts(hx + sx * 40 * sc, hy - 100 * sc, sc * 0.8, seed + 3, t, 3))

    elif name in ("heraangry",):
        p = pose(la=150, le=30, ra=60, re=110, ll=6, rl=-6, lean=4, head=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="frown", brow=-24)
        A["dx"] = 2 * math.sin(t * 20) * sc
        hx, hy = W(0, -340)
        o.append(_tiara(hx, hy - 30 * sc, sc, seed + 2))
        ax_, ay_ = W(60, -420)
        o.append(_bolt(ax_ + sx * 30 * sc, ay_ - 30 * sc, sc * 1.2, seed + 3))
        o.append(_cloud(ax_ + sx * 30 * sc, ay_ - 120 * sc, sc * 0.6, seed + 4, t, rain=False))

    elif name in ("cursetablet", "cursebury", "curselove", "cursebreak"):
        scr = math.sin(t * 12)
        p = stand(8, 16)
        if name == "cursebury":
            reach(p, 1, 110, -150, lean=12)
            A["face"] = dict(eyes="squint", mouth="grin", brow=-10, gaze=(3, 4))
        else:
            reach(p, 1, 76 + (8 * scr if name == "cursetablet" else 0), -165, lean=8)
            reach(p, -1, 66, -172, lean=8)
            A["face"] = dict(eyes="squint", mouth="grin", brow=-12, gaze=(3, 3))
        A["pose"] = mix_pose(base, p, k)
        if name == "cursebury":
            gx = F(170)
            pre.append(blob(circle_pts(gx, gy + 4 * sc, 70 * sc, 14, ry=18 * sc), seed + 4, "#9a7150", 0.6, outline=INK, w=3 * sc))
            fall = ease(_clamp((t - 0.6) / 0.8, 0, 1))
            if fall < 1:
                tx, ty = W(110, -150)
                o.append(_leadtab(tx + (gx - tx) * fall, ty + (gy - ty) * fall, sc * 0.8, seed + 2, rot=-30 * fall))
            else:
                o.append(_dirt(gx, gy - 6 * sc, sc, seed + 5, t))
        else:
            hx, hy = W(72, -170)
            o.append(_leadtab(hx, hy, sc * 0.9, seed + 2, scratch=_clamp(t / 1.5, 0.2, 1.0) if name == "cursetablet" else 1.0))
            if name == "cursetablet":
                o.append(_stars(hx, hy - 90 * sc, sc * 0.6, seed + 3, t, n=2))
            elif name == "curselove":
                o.append(_hearts(hx + sx * 60 * sc, hy - 120 * sc, sc, seed + 3, t, 3))
            else:
                bx = F(300)
                yy = max(gy - 470 * sc, 100 * sc + 20)
                sp = 40 * _clamp((t - 0.6) / 0.8, 0, 1) * sc
                o.append(_woman_icon(bx - sp - 26 * sc, yy, sc * 1.4) + _man_icon(bx + sp + 26 * sc, yy, sc * 1.4))
                o.append(_bigheart(bx, yy - 70 * sc, sc * 0.45, seed + 5, crack=t > 1.0))

    elif name in ("dig_tablet", "dig_nothing"):
        brush = math.sin(t * 12)
        p = _kneel(lean=30, head=24)
        reach(p, 1, 110 + 12 * brush, -100, lean=30)
        reach(p, -1, 80, -110, lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="grin" if name == "cursetablet" else "o", brow=-10 if name == "cursetablet" else 8, gaze=(3, 3))
        gx = F(230)
        if name == "cursetablet":
            o.append(_leadtab(gx, gy - 60 * sc, sc * 1.1, seed + 2, scratch=_clamp(t / 1.5, 0.2, 1.0)))
            if t > 1.2:
                o.append(_bigheart(gx + sx * 100 * sc, gy - 200 * sc, sc * 0.5, seed + 3, crack=(int(t) % 2 == 0)))
        else:
            pre.append(blob(circle_pts(gx + sx * 60 * sc, gy + 6 * sc, 200 * sc, 18, ry=40 * sc), seed + 4, "#9a7150", 0.6, outline=INK, w=3 * sc))
            o.append(_dirt(F(160), gy - 6 * sc, sc, seed + 5, t))
            if name == "dig_tablet":
                lift = ease(_clamp((t - 0.8) / 0.6, 0, 1))
                o.append(_leadtab(gx + sx * 60 * sc, gy - 20 * sc - 200 * lift * sc, sc, seed + 6, rot=-10))
                if lift >= 1:
                    o.append(_spark(gx + sx * 60 * sc, gy - 300 * sc, sc, seed + 7, t))
            else:
                o.append(_speech(gx + sx * 60 * sc, gy - 200 * sc, sc, seed + 8, "?"))

    # ============================================================ Rome
    elif name in ("augustlaw", "sighpalm"):
        p = stand(4, 0)
        hx, hy = W(0, -340)
        o.append(_laurel(hx, hy - 10 * sc, sc * 1.1, seed + 2))
        if name == "augustlaw":
            st = abs(math.sin(t * 4))
            reach(p, 1, 110, -230 - 50 * st, lean=4)
            A["face"] = dict(eyes="squint", mouth="flat", brow=-16)
            A["pose"] = mix_pose(base, p, k)
            tx_ = F(260)
            pre.append(rect(min(tx_ - 110 * sc, tx_ + 110 * sc), gy - 150 * sc, max(tx_ - 110 * sc, tx_ + 110 * sc), gy - 130 * sc, seed + 3, WOOD, INK, 3 * sc, 0.4))
            for xx in (tx_ - 90 * sc, tx_ + 90 * sc):
                pre.append(ink([(xx, gy - 130 * sc), (xx, gy)], 8 * sc, seed + 4, amp=0.3, color=WOOD_D))
            o.append(_scroll(tx_, gy - 170 * sc, sc, seed + 5))
            sx_, sy_ = W(110, -230 - 50 * st)
            o.append(rect(sx_ - 16 * sc, sy_ - 10 * sc, sx_ + 16 * sc, sy_ + 30 * sc, seed + 6, "#c9584a", INK, 2 * sc, 0.2))
            if st < 0.2:
                o.append(_c(tx_ + sx * 20 * sc, gy - 180 * sc, 22 * sc, "#c9584a", 0.9))
        else:
            reach(p, 1, 30, -296, lean=4)
            A["face"] = dict(eyes="closed", mouth="frown", brow=18)
            A["pose"] = mix_pose(base, p, k)
            px2, py2 = W(22, -300)
            o.append(blob(circle_pts(px2, py2, 20 * sc, 12, ry=24 * sc), seed + 4, "#f3d9bf", 0.4, outline=INK, w=2.5 * sc))
            for j in range(3):
                o.append(ink([(px2 - 10 * sc + j * 10 * sc, py2 - 20 * sc), (px2 - 12 * sc + j * 11 * sc, py2 - 40 * sc)], 7 * sc, seed + 5 + j, amp=0.1, color="#f3d9bf"))
            o.append(_steam(W(-30, -360)[0], gy - 380 * sc, sc * 0.7, seed + 9, t))

    elif name == "exileboat":
        u = _clamp(t / 3.0, 0, 1)
        p = _sit(lean=6, head=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 110 * sc * k
        A["dx"] = sx * (200 * u - 160) * sc
        A["face"] = dict(eyes="open", mouth="frown", brow=18, gaze=(-3, 1))
        o.append(_water(0, DW, gy - 40 * sc, sc * 1.6, seed + 2, t))
        ix = cx + sx * 330 * sc
        ix = min(max(ix, 160 * sc), DW - 160 * sc)
        pre.append(_island(ix, gy - 50 * sc, sc, seed + 3))
        pre.append(_sail(cx + A["dx"], gy - 10 * sc, sc * 2.0, seed + 4, f=sx))
        o.append(_hull(cx + A["dx"], gy - 10 * sc, sc * 2.0, seed + 4))
        o.append(_water(cx + A["dx"] - 120 * sc, cx + A["dx"] + 120 * sc, gy - 30 * sc, sc, seed + 5, t))

    elif name == "phonescroll":
        p = stand(10, 18)
        sw = math.sin(t * 6)
        reach(p, 1, 40, -250, lean=10)
        reach(p, -1, 30, -246 + 6 * sw, lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="flat", brow=6, gaze=(2, 4))
        hx, hy = W(40, -256)
        o.append(_glow(hx, hy - 40 * sc, 90 * sc, 0.35, "#bfe4ff") if True else "")
        o.append(_ic_phone(hx, hy, sc * 0.9))
        idx = int(t * 1.6) % 3
        bx, by = _onscreen_xy(hx + sx * 220 * sc, hy - 160 * sc, 100 * sc, DW, DH)
        cont = _c(bx, by, 100 * sc, "#fffdf6", 1.0)
        if idx == 0:
            cont += _fish(bx, by, sc, seed + 3, big=1.4)
        elif idx == 1:
            cont += _hearts(bx, by + 20 * sc, sc, seed + 4, t, 3)
        else:
            cont += _meatleg(bx, by, sc, seed + 5, k=0.9)
        o.append(_bubble(bx, by, 100 * sc, (hx, hy - 40 * sc), seed + 6, cont))

    else:
        A["face"] = dict(eyes="open", mouth="smile", brow=0)

    if shift:
        A["dx"] = A.get("dx", 0.0) + shift
    return _finish(A, pre, o)
