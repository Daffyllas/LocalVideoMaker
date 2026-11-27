# -*- coding: utf-8 -*-
"""Acting for "Did Cavemen Have Pets?" (the storyteller cut, the funny one): the
wolf in the bushes, the leg of meat, wolves turning into dogs, Belyaev's foxes,
puppy eyes, dog jobs, the sick puppy of Bonn-Oberkassel, the hand on the puppy,
the fox that was moved with its man, cats and mice and grain, the Cyprus cat in
a boat, Egyptian cats and dogs (Bastet, shaved eyebrows, cat mummies shipped as
fertiliser, dogs called Useless, Abuwtiyuw), the Berenike pet cemetery, Peritas,
cave canem, Margarita's tombstone, Antonia's eel with earrings, Crassus crying
for his eel, Lesbia's sparrow, and the dog in a sweater.

Same contract as inkline_acting.action(). Pure functions of time and seed.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, RED, pose, mix_pose, ease, text
from inkline_acting import _base, _ramp, _clamp, reach
from inkline_acting_pleasure import (_W, _hearts, _heart, _bone, _stars, _drops, _sit, _bowl, BONE, BONE_D, WOOD, WOOD_D, WATER, GOLD)
from inkline_acting_afterdeath import _c, _e, _bubble, _arrow, _glow, _bacterium
from inkline_acting_pleasure2 import (_X, _spark, _puffs, _dirt, _magnifier, _scroll, _speech, _finish, _jar, STONE, STONE_D, PAPYRUS)
from inkline_acting_sleep import (_campfire, _tick, _snap, _moon, _bed_modern, _blanket, LEAF, LEAF_D)
from inkline_acting_injury import (_icon_card, _onscreen_xy, _skeleton_pit, _kneel, _lie, _skull)
from inkline_acting_jealous import (_meatleg, _water, _splash, _hull, _sail, _island, _crown, _laurel, _cloud, _steam,
                                    _man_icon, _woman_icon, _house_icon, _bigheart, _monster)

DOG, DOG_D = "#c9955a", "#8a5f30"
WOLF, WOLF_D = "#8d8f98", "#55575f"
FOX, FOX_D = "#e07a2e", "#9a4a12"
PUP, PUP_D = "#d9a86a", "#9a6a34"
KIT, KIT_D = "#b98d5e", "#6e4f30"
MOUSE = "#9a9aa2"
EEL, EEL_D = "#7a8a4a", "#4a5a2a"
SPARROW, SPARROW_D = "#a77b4f", "#6a4a2a"
MEAT, MEAT_D = "#c8644a", "#8a3f2a"
SNOW = "#f4f7fb"
MARBLE, MARBLE_D = "#e9e6df", "#b7b2a6"
NAVY = "#3d5a8a"


# ------------------------------------------------------------------ animals
def _canid(x, gy, s, seed, t, f=1, kind="dog", pose_="stand", wag=1.0, op=1.0, eyes="open", brow=0.0,
           floppy=None, curly=False, sweater=None, crown=False, collar=None, glow=False, mouth="shut"):
    """A dog, wolf, fox or puppy standing on the ground line gy, facing f.
    pose_: stand, run, sit, beg, lie, eat, shove."""
    col, dark = {"dog": (DOG, DOG_D), "wolf": (WOLF, WOLF_D), "fox": (FOX, FOX_D), "puppy": (PUP, PUP_D),
                 "grey": ("#b8b2a8", "#7a756c"), "black": ("#4a4448", "#2a2628"), "white": ("#f1ece2", "#b9b2a4")}.get(kind, (DOG, DOG_D))
    if floppy is None:
        floppy = kind in ("dog", "puppy", "black", "white")
    o = ['<g opacity="%.2f">' % op]
    run = pose_ == "run"
    ph = t * 9 if run else 0.0
    if pose_ in ("sit", "beg"):
        bx, by = x - f * 6 * s, gy - 70 * s
        o.append(ink([(bx - f * 30 * s, gy - 30 * s), (bx - f * 20 * s, gy - 4 * s), (bx + f * 4 * s, gy - 2 * s)], 14 * s, seed + 1, amp=0.2, color=dark))
        o.append(blob([(bx - f * 52 * s, gy - 10 * s), (bx - f * 44 * s, by - 20 * s), (bx + f * 10 * s, by - 52 * s), (bx + f * 40 * s, by - 30 * s),
                       (bx + f * 36 * s, gy - 30 * s), (bx - f * 10 * s, gy - 4 * s)], seed, col, 0.6, outline=INK, w=3 * s))
        for j, lx in enumerate((22, 36)):
            if pose_ == "beg" and j == 1:
                wave = 10 * math.sin(t * 6)
                o.append(ink([(bx + f * lx * s, by - 6 * s), (bx + f * (lx + 26) * s, by - 30 * s + wave * s)], 9 * s, seed + 2 + j, amp=0.2, color=dark))
            else:
                o.append(ink([(bx + f * lx * s, by - 4 * s), (bx + f * lx * s, gy)], 9 * s, seed + 2 + j, amp=0.2, color=dark))
        hx, hy = bx + f * 40 * s, by - 62 * s
        tb = (bx - f * 46 * s, gy - 14 * s)
        tail = [tb, (tb[0] - f * (26 + 6 * wag * math.sin(t * 14)) * s, tb[1] - 4 * s)]
    elif pose_ == "lie":
        bx, by = x, gy - 26 * s
        o.append(blob(circle_pts(bx, by, 70 * s, 16, ry=26 * s), seed, col, 0.8, outline=INK, w=3 * s))
        o.append(ink([(bx + f * 40 * s, gy - 8 * s), (bx + f * 92 * s, gy - 6 * s)], 9 * s, seed + 2, amp=0.2, color=dark))
        hx, hy = bx + f * 70 * s, by - 18 * s
        tb = (bx - f * 66 * s, by)
        tail = [tb, (tb[0] - f * 34 * s, tb[1] + 6 * s + 4 * wag * math.sin(t * 8) * s)]
    else:
        lunge = 0.0
        if pose_ == "shove":
            lunge = 12 * abs(math.sin(t * 7))
        if pose_ == "eat":
            lunge = 4 * abs(math.sin(t * 10))
        bx = x + f * lunge * s
        by = gy - 60 * s - (6 * abs(math.sin(ph)) * s if run else 0)
        for j, (lx, p0) in enumerate(((-36, 0.0), (-20, 3.1), (24, 1.6), (40, 4.7))):
            a = 0.6 * math.sin(ph + p0) if run else 0.0
            o.append(ink([(bx + f * lx * s, by + 20 * s), (bx + f * (lx + 26 * math.sin(a)) * s, gy - 2 * s)], 9 * s, seed + 2 + j, amp=0.2, color=dark))
        o.append(blob(circle_pts(bx, by, 56 * s, 16, ry=32 * s), seed, col, 0.8, outline=INK, w=3 * s))
        down = 34 if pose_ == "eat" else 0
        hx, hy = bx + f * 58 * s, by - 44 * s + down * s
        tb = (bx - f * 50 * s, by - 12 * s)
        tail = [tb, (tb[0] - f * (20 + 0.3 * 20 * wag * math.sin(t * 14)) * s, tb[1] - 28 * s + 10 * wag * math.sin(t * 14) * s)]
    # tail
    if kind == "fox":
        tx, ty = tail[1]
        o.append(blob([(tail[0][0], tail[0][1] - 8 * s), (tx - f * 10 * s, ty - 16 * s), (tx - f * 34 * s, ty + 4 * s), (tx - f * 10 * s, ty + 18 * s),
                       (tail[0][0], tail[0][1] + 8 * s)], seed + 7, col, 0.5, outline=INK, w=2.5 * s))
        o.append(_c(tx - f * 30 * s, ty + 4 * s, 9 * s, "#fffaf0", 1.0, INK, 2 * s))
    elif curly:
        tx, ty = tail[0]
        o.append(ink([(tx, ty), (tx - f * 18 * s, ty - 22 * s), (tx - f * 4 * s, ty - 34 * s), (tx + f * 8 * s, ty - 20 * s)], 7 * s, seed + 7, amp=0.2, color=dark))
    else:
        o.append(ink(tail, 7 * s, seed + 7, amp=0.3, color=dark))
    if sweater:
        if pose_ in ("sit", "beg"):
            o.append(blob(circle_pts(bx + f * 6 * s, by - 18 * s, 34 * s, 14, ry=30 * s), seed + 40, sweater, 0.4, outline=INK, w=2.5 * s))
        else:
            o.append(blob(circle_pts(bx + f * 6 * s, by, 40 * s, 14, ry=30 * s), seed + 40, sweater, 0.4, outline=INK, w=2.5 * s))
        for j in range(3):
            yy = (by - 30 * s if pose_ in ("sit", "beg") else by - 14 * s) + j * 12 * s
            o.append(ink([(bx - f * 24 * s, yy), (bx + f * 36 * s, yy)], 3 * s, seed + 41 + j, amp=0.3, color="#ffffff"))
    # head
    o.append(blob(circle_pts(hx, hy, 32 * s, 14, ry=28 * s), seed + 8, col, 0.6, outline=INK, w=3 * s))
    snout_l = 36 if kind in ("wolf", "fox") else 26
    o.append(blob([(hx + f * 12 * s, hy - 4 * s), (hx + f * (12 + snout_l) * s, hy + 4 * s), (hx + f * (12 + snout_l) * s, hy + 16 * s), (hx + f * 10 * s, hy + 20 * s)],
                  seed + 9, col if kind != "fox" else "#fffaf0", 0.4, outline=INK, w=2.5 * s))
    o.append(_c(hx + f * (12 + snout_l) * s, hy + 6 * s, 6 * s, INK))
    if mouth == "open":
        o.append(blob([(hx + f * 16 * s, hy + 20 * s), (hx + f * (8 + snout_l) * s, hy + 22 * s), (hx + f * 18 * s, hy + 34 * s)], seed + 30, "#c94a4a", 0.2, outline=INK, w=2 * s))
    elif mouth == "tongue":
        o.append(blob(circle_pts(hx + f * 22 * s, hy + 28 * s, 7 * s, 10, ry=11 * s), seed + 30, "#e86a7a", 0.2, outline=INK, w=1.6 * s))
    elif mouth == "teeth":
        o.append(ink([(hx + f * 14 * s, hy + 18 * s), (hx + f * (10 + snout_l) * s, hy + 16 * s)], 3 * s, seed + 30, amp=0.1))
        for j in range(3):
            xx = hx + f * (18 + j * 8) * s
            o.append(blob([(xx, hy + 17 * s), (xx + f * 3 * s, hy + 25 * s), (xx + f * 6 * s, hy + 17 * s)], seed + 31 + j, "#ffffff", 0.1, outline=INK, w=1.2 * s))
    if collar:
        o.append(ink([(hx - f * 26 * s, hy + 6 * s), (hx - f * 6 * s, hy + 26 * s)], 7 * s, seed + 33, amp=0.2, color=collar))
        o.append(_c(hx - f * 10 * s, hy + 30 * s, 5 * s, GOLD, 1.0, INK, 1.2 * s))
    # ears
    if floppy:
        for e in (-1, 1):
            ex = hx - f * (8 + 10 * (e > 0)) * s
            o.append(blob([(ex, hy - 22 * s), (ex - f * 20 * s, hy - 10 * s), (ex - f * 14 * s, hy + 18 * s), (ex + f * 2 * s, hy - 6 * s)], seed + 10 + e, dark, 0.3,
                          outline=INK, w=2.2 * s))
    else:
        for e, ex in enumerate((-16, 6)):
            o.append(blob([(hx + f * (ex - 10) * s, hy - 18 * s), (hx + f * (ex - 2) * s, hy - 54 * s), (hx + f * (ex + 10) * s, hy - 20 * s)], seed + 10 + e,
                          col, 0.3, outline=INK, w=2.5 * s))
            o.append(blob([(hx + f * (ex - 5) * s, hy - 22 * s), (hx + f * (ex - 2) * s, hy - 42 * s), (hx + f * (ex + 5) * s, hy - 23 * s)], seed + 12 + e,
                          "#3a2a24", 0.2))
    # eye
    ex_, ey_ = hx + f * 10 * s, hy - 8 * s
    if eyes == "closed":
        o.append(ink([(ex_ - 6 * s, ey_), (ex_, ey_ + 3 * s), (ex_ + 6 * s, ey_)], 2.5 * s, seed + 20, amp=0.1))
    elif eyes == "x":
        o.append(ink([(ex_ - 5 * s, ey_ - 5 * s), (ex_ + 5 * s, ey_ + 5 * s)], 2.5 * s, seed + 20, amp=0.1))
        o.append(ink([(ex_ - 5 * s, ey_ + 5 * s), (ex_ + 5 * s, ey_ - 5 * s)], 2.5 * s, seed + 21, amp=0.1))
    elif eyes == "big":
        o.append(_c(ex_, ey_, 10 * s, "#ffffff", 1.0, INK, 2 * s))
        o.append(_c(ex_ + f * 2 * s, ey_ + 1 * s, 6 * s, INK))
        o.append(_c(ex_ + f * 4 * s, ey_ - 2 * s, 2 * s, "#ffffff"))
    elif eyes == "glow":
        o.append(_c(ex_, ey_, 6 * s, "#ffe14a", 1.0, INK, 1.2 * s))
        o.append(_c(ex_, ey_, 16 * s, "#ffe14a", 0.25))
    elif eyes == "angry":
        o.append(_c(ex_, ey_ + 1 * s, 4.5 * s, INK))
        o.append(ink([(ex_ - 8 * s, ey_ - 10 * s), (ex_ + 7 * s, ey_ - 5 * s)], 3 * s, seed + 22, amp=0.1))
    else:
        o.append(_c(ex_, ey_, 5 * s, INK))
    if brow > 0:
        o.append(ink([(ex_ - 9 * s, ey_ - 10 * s - 6 * brow * s), (ex_ + 6 * s, ey_ - 14 * s)], 3 * s, seed + 23, amp=0.1))
    if glow:
        o.append(_c(hx, hy, 60 * s, "#ffe14a", 0.12))
    if crown:
        o.append(_crown(hx - f * 4 * s, hy - 44 * s, s * 0.7, seed + 50))
    o.append('</g>')
    return "".join(o)


def _kitty(x, gy, s, seed, t, f=1, pose_="sit", col=KIT, dark=KIT_D, eyes="open", op=1.0, stripes=True):
    """A small house cat: sit, walk, pounce, curl, hiss."""
    o = ['<g opacity="%.2f">' % op]
    if pose_ == "curl":
        o.append(blob(circle_pts(x, gy - 24 * s, 46 * s, 16, ry=24 * s), seed, col, 0.6, outline=INK, w=3 * s))
        hx, hy = x + f * 30 * s, gy - 34 * s
        o.append(ink([(x - f * 40 * s, gy - 10 * s), (x - f * 10 * s, gy - 2 * s), (x + f * 30 * s, gy - 8 * s)], 7 * s, seed + 1, amp=0.2, color=dark))
        eyes = "closed"
    elif pose_ in ("walk", "pounce"):
        ph = t * 8 if pose_ == "walk" else 0.0
        lift = 30 * abs(math.sin(t * 5)) if pose_ == "pounce" else 0.0
        by = gy - 40 * s - lift * s
        for j, (lx, p0) in enumerate(((-26, 0.0), (-14, 3.1), (18, 1.6), (30, 4.7))):
            a = 0.5 * math.sin(ph + p0)
            o.append(ink([(x + f * lx * s, by + 10 * s), (x + f * (lx + 16 * math.sin(a)) * s, gy - 2 * s - lift * s)], 7 * s, seed + 2 + j, amp=0.2, color=dark))
        o.append(blob(circle_pts(x, by, 40 * s, 14, ry=20 * s), seed, col, 0.6, outline=INK, w=3 * s))
        tw = math.sin(t * 3)
        o.append(ink([(x - f * 36 * s, by - 4 * s), (x - f * 56 * s, by - 34 * s + 6 * tw * s), (x - f * 46 * s, by - 52 * s)], 6 * s, seed + 1, amp=0.3, color=dark))
        hx, hy = x + f * 42 * s, by - 18 * s
    else:
        by = gy - 36 * s
        puff = 1.15 if pose_ == "hiss" else 1.0
        o.append(blob([(x - f * 30 * s, gy), (x - f * 34 * s, by - 10 * s), (x + f * 4 * s, by - 44 * s * puff), (x + f * 26 * s, by - 20 * s), (x + f * 26 * s, gy)],
                      seed, col, 0.5, outline=INK, w=3 * s))
        tw = math.sin(t * 2.5)
        o.append(ink([(x - f * 28 * s, gy - 6 * s), (x - f * 56 * s, gy - 14 * s), (x - f * 60 * s, gy - 44 * s + 6 * tw * s)], 6 * s, seed + 1, amp=0.3, color=dark))
        for lx in (8, 20):
            o.append(ink([(x + f * lx * s, by), (x + f * lx * s, gy)], 6 * s, seed + 3 + lx, amp=0.1, color=dark))
        hx, hy = x + f * 10 * s, by - 58 * s
    o.append(blob(circle_pts(hx, hy, 24 * s, 14, ry=21 * s), seed + 8, col, 0.4, outline=INK, w=3 * s))
    for e in (-1, 1):
        ex = hx + e * 13 * s
        o.append(blob([(ex - 8 * s, hy - 12 * s), (ex + e * 2 * s, hy - 34 * s), (ex + 8 * s, hy - 12 * s)], seed + 10 + e, col, 0.2, outline=INK, w=2.2 * s))
    if stripes:
        for j in range(3):
            o.append(ink([(hx - 8 * s + j * 8 * s, hy - 20 * s), (hx - 8 * s + j * 8 * s, hy - 12 * s)], 2.5 * s, seed + 14 + j, amp=0.1, color=dark))
    for e in (-1, 1):
        exx = hx + e * 9 * s + f * 4 * s
        if eyes == "closed":
            o.append(ink([(exx - 4 * s, hy - 2 * s), (exx, hy + 1 * s), (exx + 4 * s, hy - 2 * s)], 2 * s, seed + 18 + e, amp=0.1))
        elif eyes == "angry":
            o.append(_c(exx, hy - 1 * s, 3.5 * s, "#c9d84a", 1.0, INK, 1.2 * s))
            o.append(ink([(exx - 6 * s * e, hy - 9 * s), (exx + 5 * s * e, hy - 5 * s)], 2.2 * s, seed + 22 + e, amp=0.1))
        elif eyes == "x":
            o.append(ink([(exx - 4 * s, hy - 5 * s), (exx + 4 * s, hy + 3 * s)], 2 * s, seed + 18 + e, amp=0.1))
            o.append(ink([(exx - 4 * s, hy + 3 * s), (exx + 4 * s, hy - 5 * s)], 2 * s, seed + 20 + e, amp=0.1))
        else:
            o.append(_c(exx, hy - 1 * s, 3.5 * s, "#c9d84a", 1.0, INK, 1.2 * s))
            o.append(ink([(exx, hy - 4 * s), (exx, hy + 2 * s)], 1.5 * s, seed + 24 + e, amp=0.05))
    o.append(blob(circle_pts(hx + f * 4 * s, hy + 6 * s, 3 * s, 6), seed + 26, "#e88a9a", 0.1))
    if pose_ == "hiss":
        o.append(blob(circle_pts(hx + f * 4 * s, hy + 13 * s, 6 * s, 8, ry=4 * s), seed + 27, "#7a2a2a", 0.1, outline=INK, w=1.5 * s))
    for e in (-1, 1):
        for j in (-1, 1):
            o.append(ink([(hx + e * 8 * s, hy + 6 * s + j * 2 * s), (hx + e * 26 * s, hy + 4 * s + j * 5 * s)], 1.2 * s, seed + 28 + e + j, amp=0.1))
    o.append('</g>')
    return "".join(o)


def _mouse(x, gy, s, seed, t, f=1, run=True):
    hop = 3 * abs(math.sin(t * 14)) * s if run else 0.0
    by = gy - 12 * s - hop
    o = [ink([(x - f * 16 * s, by + 4 * s), (x - f * 30 * s, by - 2 * s), (x - f * 40 * s, by + 6 * s)], 2 * s, seed, amp=0.2, color="#c08a8a"),
         blob(circle_pts(x, by, 18 * s, 12, ry=11 * s), seed + 1, MOUSE, 0.4, outline=INK, w=2 * s),
         _c(x + f * 10 * s, by - 10 * s, 6 * s, "#e9b0b8", 1.0, INK, 1.4 * s),
         _c(x + f * 14 * s, by - 3 * s, 2 * s, INK),
         _c(x + f * 19 * s, by + 1 * s, 2 * s, "#e88a9a")]
    return "".join(o)


def _eel(x, y, s, seed, t, f=1, earrings=False, halo=False, eyes="open"):
    """A moray eel rising out of water at (x, y), head up."""
    pts = []
    for j in range(9):
        u = j / 8.0
        pts.append((x + f * 18 * math.sin(t * 3 + u * 5) * s, y - u * 130 * s))
    o = [ink(pts, 30 * s, seed, amp=0.1, color=INK), ink(pts, 24 * s, seed + 1, amp=0.1, color=EEL)]
    for j in range(5):
        px, py = pts[j + 2]
        o.append(_c(px + 4 * s, py, 3 * s, EEL_D))
    hx, hy = pts[-1]
    o.append(blob(circle_pts(hx + f * 10 * s, hy - 6 * s, 26 * s, 14, ry=18 * s), seed + 2, EEL, 0.4, outline=INK, w=3 * s))
    if eyes == "x":
        o.append(ink([(hx + f * 8 * s, hy - 16 * s), (hx + f * 16 * s, hy - 8 * s)], 2.5 * s, seed + 3, amp=0.1))
        o.append(ink([(hx + f * 8 * s, hy - 8 * s), (hx + f * 16 * s, hy - 16 * s)], 2.5 * s, seed + 4, amp=0.1))
    else:
        o.append(_c(hx + f * 12 * s, hy - 12 * s, 6 * s, "#ffffff", 1.0, INK, 1.5 * s))
        o.append(_c(hx + f * 13 * s, hy - 12 * s, 3 * s, INK))
    o.append(ink([(hx + f * 14 * s, hy + 2 * s), (hx + f * 34 * s, hy - 2 * s)], 2.5 * s, seed + 5, amp=0.1))
    if earrings:
        for d in (0, 1):
            ex = hx - f * (4 + d * 10) * s
            o.append(ink([(ex, hy - 2 * s), (ex, hy + 10 * s)], 1.5 * s, seed + 6 + d, amp=0.05, color=GOLD))
            o.append(_c(ex, hy + 16 * s, 6 * s, GOLD, 1.0, INK, 1.4 * s))
            o.append(_spark(ex + 8 * s, hy + 18 * s, s * 0.3, seed + 8 + d, t))
    if halo:
        o.append(blob(circle_pts(hx + f * 8 * s, hy - 40 * s, 22 * s, 12, ry=6 * s), seed + 9, "none", 0.1, outline=GOLD, w=3 * s))
    return "".join(o)


def _sparrow(x, y, s, seed, t, f=1, dead=False):
    if dead:
        o = [blob(circle_pts(x, y - 10 * s, 20 * s, 12, ry=10 * s), seed, SPARROW, 0.4, outline=INK, w=2 * s),
             ink([(x + f * 12 * s, y - 16 * s), (x + f * 20 * s, y - 10 * s)], 2 * s, seed + 1, amp=0.1),
             ink([(x - f * 2 * s, y - 2 * s), (x - f * 2 * s, y + 6 * s)], 2 * s, seed + 2, amp=0.1, color="#c98a3a"),
             ink([(x + f * 6 * s, y - 2 * s), (x + f * 6 * s, y + 6 * s)], 2 * s, seed + 3, amp=0.1, color="#c98a3a"),
             blob(circle_pts(x, y - 34 * s, 14 * s, 12, ry=4 * s), seed + 4, "none", 0.1, outline=GOLD, w=2 * s)]
        return "".join(o)
    hop = 4 * abs(math.sin(t * 6)) * s
    flap = math.sin(t * 18)
    o = [blob(circle_pts(x, y - 14 * s - hop, 18 * s, 12, ry=13 * s), seed, SPARROW, 0.4, outline=INK, w=2 * s),
         _c(x + f * 14 * s, y - 26 * s - hop, 10 * s, SPARROW, 1.0, INK, 2 * s),
         _c(x + f * 18 * s, y - 28 * s - hop, 2 * s, INK),
         blob([(x + f * 24 * s, y - 26 * s - hop), (x + f * 32 * s, y - 24 * s - hop), (x + f * 24 * s, y - 22 * s - hop)], seed + 1, "#e0a83a", 0.1, outline=INK, w=1 * s),
         blob([(x - f * 4 * s, y - 18 * s - hop), (x - f * 22 * s, y - 24 * s - hop - 8 * flap * s), (x - f * 16 * s, y - 10 * s - hop)], seed + 2, SPARROW_D, 0.2,
              outline=INK, w=1.5 * s),
         ink([(x - f * 16 * s, y - 12 * s - hop), (x - f * 30 * s, y - 6 * s - hop)], 4 * s, seed + 3, amp=0.1, color=SPARROW_D)]
    return "".join(o)


def _animal_skel(x, y, s, seed, f=1, kind="dog", u=1.0):
    """A small animal skeleton lying on its side in a grave, head at f."""
    g = ['<g opacity="%.2f">' % (0.25 + 0.75 * u)]
    L = {"dog": 1.0, "puppy": 0.7, "fox": 0.9, "cat": 0.65}[kind]
    hx = x + f * 60 * L * s
    g.append(blob(circle_pts(hx, y - 6 * s, 20 * L * s, 12, ry=13 * L * s), seed, BONE, 0.3, outline=INK, w=2 * s))
    g.append(blob([(hx + f * 12 * L * s, y - 12 * L * s), (hx + f * 38 * L * s, y - 4 * L * s), (hx + f * 12 * L * s, y + 2 * L * s)], seed + 1, BONE, 0.2,
                  outline=INK, w=1.8 * s))
    g.append(_c(hx + f * 4 * s, y - 10 * L * s, 4 * L * s, INK))
    g.append(ink([(hx - f * 16 * L * s, y - 2 * s), (x - f * 60 * L * s, y)], 4 * s, seed + 2, amp=0.2, color=BONE_D))
    for j in range(5):
        rx = x + f * (30 - j * 14) * L * s
        g.append(ink([(rx, y - 12 * L * s), (rx - f * 4 * s, y + 8 * L * s)], 2.5 * s, seed + 3 + j, amp=0.2, color=BONE_D))
    for lx in (20, -40):
        g.append(_bone((x + f * lx * L * s, y + 4 * s), (x + f * (lx + 12) * L * s, y + 30 * L * s), 0.3 * s, seed + 10 + lx))
    tail = 60 if kind in ("fox", "cat") else 30
    g.append(ink([(x - f * 60 * L * s, y), (x - f * (60 + tail) * L * s, y + 6 * s)], 2.5 * s, seed + 14, amp=0.3, color=BONE_D))
    g.append('</g>')
    return "".join(g)


def _pit(x, gy, s, seed, w=260):
    return blob(circle_pts(x, gy + 6 * s, w * s, 20, ry=46 * s), seed, "#9a7150", 0.6, outline=INK, w=3 * s)


def _human_skel(x, gy, s, seed, f=1, hand=None):
    """A human skeleton lying in a pit (head towards -f); hand=(hx,hy) bends the arm to rest there."""
    yy = gy - 4 * s
    o = [_skull(x - f * 190 * s, yy - 26 * s, s * 0.5, seed + 1, rot=-90 * f),
         _bone((x - f * 160 * s, yy), (x - f * 30 * s, yy), s * 1.3, seed + 2)]
    for j in range(4):
        o.append(ink([(x - f * (140 - j * 26) * s, yy - 16 * s), (x - f * (140 - j * 26) * s, yy + 14 * s)], 3 * s, seed + 3 + j, amp=0.2, color=BONE_D))
    o.append(_bone((x - f * 30 * s, yy - 8 * s), (x + f * 70 * s, yy - 14 * s), s * 1.5, seed + 9))
    o.append(_bone((x - f * 30 * s, yy + 8 * s), (x + f * 70 * s, yy + 12 * s), s * 1.5, seed + 10))
    o.append(_bone((x + f * 70 * s, yy - 14 * s), (x + f * 170 * s, yy - 16 * s), s * 1.4, seed + 11))
    o.append(_bone((x + f * 70 * s, yy + 12 * s), (x + f * 170 * s, yy + 14 * s), s * 1.4, seed + 12))
    sh = (x - f * 130 * s, yy - 6 * s)
    if hand:
        el = ((sh[0] + hand[0]) / 2, min(sh[1], hand[1]) - 24 * s)
        o.append(_bone(sh, el, s * 0.9, seed + 13))
        o.append(_bone(el, hand, s * 0.9, seed + 14))
        o.append(blob(circle_pts(hand[0], hand[1], 10 * s, 8, ry=6 * s), seed + 15, BONE, 0.3, outline=INK, w=1.5 * s))
    return "".join(o)


# ------------------------------------------------------------------ props
def _bush(x, gy, s, seed, w=1.0):
    o = []
    for j, (dx, r) in enumerate(((-70, 48), (-20, 62), (40, 54), (85, 40))):
        o.append(blob(circle_pts(x + dx * w * s, gy - r * 0.9 * s, r * s, 14), seed + j, ("#4f7f36", "#5a8c3c")[j % 2], 1.6, outline="#2f4a22", w=3 * s))
    for j in range(9):
        r = random.Random(seed + 30 + j)
        lx, ly = x + r.uniform(-100, 110) * w * s, gy - r.uniform(20, 110) * s
        o.append(blob([(lx, ly), (lx + 12 * s, ly - 8 * s), (lx + 22 * s, ly)], seed + 40 + j, "#7db556", 0.2))
    for j in range(5):
        xx = x + (-80 + j * 40) * w * s
        o.append(ink([(xx, gy - 50 * s), (xx + 10 * s, gy - 66 * s)], 2 * s, seed + 10 + j, amp=0.3, color="#3f6e2a"))
    return "".join(o)


def _shoe(x, y, s, seed, rot=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         blob([(x - 34 * s, y + 8 * s), (x - 30 * s, y - 16 * s), (x - 8 * s, y - 16 * s), (x + 4 * s, y - 4 * s), (x + 34 * s, y), (x + 34 * s, y + 10 * s)], seed,
              "#d94a3a", 0.3, outline=INK, w=2.5 * s),
         rect(x - 36 * s, y + 8 * s, x + 36 * s, y + 14 * s, seed + 1, "#f2efe8", INK, 2 * s, 0.1),
         ink([(x - 14 * s, y - 10 * s), (x - 4 * s, y - 4 * s)], 2 * s, seed + 2, amp=0.1, color="#ffffff"), '</g>']
    return "".join(o)


def _meatpile(x, gy, s, seed, n=5):
    o = []
    r = random.Random(seed)
    for j in range(n):
        xx = x + (j - n / 2) * 34 * s + r.uniform(-6, 6) * s
        yy = gy - 14 * s - (j % 2) * 26 * s - (j // 3) * 20 * s
        o.append(_meatleg(xx, yy, s * 0.8, seed + j, rot=r.uniform(-40, 40), k=0.9))
    return "".join(o)


def _snowfall(DW, DH, s, seed, t, n=26):
    o = []
    r = random.Random(seed)
    for j in range(n):
        x0 = r.uniform(0, DW)
        v = (t * 0.12 + r.random()) % 1.0
        o.append(_c(x0 + 20 * math.sin(t + j) * s, v * DH, r.uniform(3, 6) * s, SNOW, 0.9))
    return "".join(o)


def _cage(x, gy, s, seed, w=150, h=130):
    o = [rect(x - w * s, gy - h * s, x + w * s, gy, seed, "none", INK, 4 * s, 0.3),
         rect(x - w * s - 6 * s, gy - h * s - 10 * s, x + w * s + 6 * s, gy - h * s, seed + 1, WOOD, INK, 3 * s, 0.3)]
    for j in range(1, 9):
        xx = x - w * s + j * (2 * w / 9.0) * s
        o.append(ink([(xx, gy - h * s), (xx, gy)], 3 * s, seed + 2 + j, amp=0.15, color="#5a5a62"))
    return "".join(o)


def _card(x, y, R, s, seed, inner):
    return _c(x, y, R * s, "#fffdf6", 1.0, INK, 3 * s) + inner


def _calendar(x, y, s, seed, n):
    o = [rect(x - 50 * s, y - 56 * s, x + 50 * s, y + 56 * s, seed, "#fffdf6", INK, 3 * s, 0.3),
         rect(x - 50 * s, y - 56 * s, x + 50 * s, y - 30 * s, seed + 1, RED, INK, 3 * s, 0.2)]
    for j in range(min(n, 20)):
        cx_ = x - 36 * s + (j % 5) * 18 * s
        cy_ = y - 16 * s + (j // 5) * 16 * s
        o.append(ink([(cx_ - 5 * s, cy_ - 5 * s), (cx_ + 5 * s, cy_ + 5 * s)], 2.5 * s, seed + 3 + j, amp=0.1, color=RED))
    return "".join(o)


def _tombstone(x, gy, s, seed, w=90, h=170, col=MARBLE, edge=MARBLE_D):
    return (blob([(x - w * s, gy), (x - w * s, gy - (h - 40) * s), (x - w * 0.7 * s, gy - h * s), (x + w * 0.7 * s, gy - h * s), (x + w * s, gy - (h - 40) * s),
                  (x + w * s, gy)], seed, col, 0.3, outline=INK, w=3 * s)
            + ink([(x - w * 0.7 * s, gy - (h - 24) * s), (x + w * 0.7 * s, gy - (h - 24) * s)], 2 * s, seed + 1, amp=0.2, color=edge))


def _dog_relief(x, y, s, seed):
    """A little carved dog on a stone."""
    return _canid(x, y, s * 0.45, seed, 0.0, f=1, kind="grey", pose_="lie", wag=0.0, eyes="closed")


def _pearl(x, y, s, seed):
    return _c(x, y, 16 * s, "#fbf6ee", 1.0, INK, 2 * s) + _c(x - 5 * s, y - 5 * s, 5 * s, "#ffffff")


def _bastet(x, gy, s, seed):
    """A seated cat-goddess statue (black cat, gold collar) on a block."""
    o = [rect(x - 70 * s, gy - 60 * s, x + 70 * s, gy, seed, "#d9c08a", INK, 3 * s, 0.3)]
    o.append(_kitty(x, gy - 60 * s, s * 2.6, seed + 1, 0.0, f=1, col="#2e2a33", dark="#18161c", stripes=False))
    o.append(ink([(x - 14 * s, gy - 206 * s), (x + 50 * s, gy - 206 * s)], 8 * s, seed + 2, amp=0.2, color=GOLD))
    o.append(_c(x + 70 * s, gy - 300 * s, 10 * s, GOLD, 1.0, INK, 2 * s))
    return "".join(o)


def _catmummy(x, gy, s, seed):
    o = [blob([(x - 18 * s, gy), (x - 22 * s, gy - 70 * s), (x - 14 * s, gy - 100 * s), (x + 14 * s, gy - 100 * s), (x + 22 * s, gy - 70 * s), (x + 18 * s, gy)],
              seed, "#e8dcc0", 0.3, outline=INK, w=2.5 * s)]
    for e in (-1, 1):
        o.append(blob([(x + e * 4 * s, gy - 98 * s), (x + e * 14 * s, gy - 124 * s), (x + e * 18 * s, gy - 96 * s)], seed + 1 + e, "#e8dcc0", 0.2, outline=INK, w=2 * s))
    for j in range(6):
        yy = gy - 14 * s - j * 14 * s
        o.append(ink([(x - 18 * s, yy), (x + 18 * s, yy - 8 * s)], 2 * s, seed + 4 + j, amp=0.2, color="#a8916a"))
    o.append(_c(x - 6 * s, gy - 84 * s, 3 * s, INK))
    o.append(_c(x + 6 * s, gy - 84 * s, 3 * s, INK))
    return "".join(o)


def _sack(x, gy, s, seed, label=None):
    o = [blob([(x - 30 * s, gy), (x - 36 * s, gy - 50 * s), (x - 14 * s, gy - 76 * s), (x + 14 * s, gy - 76 * s), (x + 36 * s, gy - 50 * s), (x + 30 * s, gy)], seed,
              "#c9a46a", 0.6, outline=INK, w=2.5 * s),
         ink([(x - 14 * s, gy - 70 * s), (x + 14 * s, gy - 70 * s)], 3 * s, seed + 1, amp=0.2, color="#7a5a32")]
    if label:
        for e in (-1, 1):
            o.append(blob([(x + e * 4 * s, gy - 40 * s), (x + e * 12 * s, gy - 54 * s), (x + e * 16 * s, gy - 38 * s)], seed + 2 + e, "#7a5a32", 0.1))
        o.append(_c(x, gy - 32 * s, 9 * s, "#7a5a32", 1.0))
    return "".join(o)


def _ship(x, y, s, seed, t):
    """A small steamship (hull at y) loaded with sacks."""
    o = [blob([(x - 150 * s, y - 30 * s), (x + 170 * s, y - 30 * s), (x + 130 * s, y + 20 * s), (x - 130 * s, y + 20 * s)], seed, "#3a3a44", 0.3, outline=INK,
              w=3 * s, sharp=True),
         rect(x - 60 * s, y - 80 * s, x + 30 * s, y - 30 * s, seed + 1, "#f2efe8", INK, 3 * s, 0.3),
         rect(x - 30 * s, y - 140 * s, x - 6 * s, y - 80 * s, seed + 2, RED, INK, 3 * s, 0.3)]
    for j in range(3):
        v = (t * 0.6 + j / 3) % 1.0
        o.append(_c(x - 18 * s - 40 * v * s, y - 150 * s - 70 * v * s, (14 + 20 * v) * s, "#9a9aa2", 0.8 * (1 - v)))
    for j in range(4):
        o.append(_sack(x + 50 * s + (j % 2) * 40 * s, y - 30 * s - (j // 2) * 40 * s, s * 0.55, seed + 10 + j, label=True))
    return "".join(o)


def _sprout(x, gy, s, seed, g=1.0):
    o = [ink([(x, gy), (x, gy - 50 * g * s)], 4 * s, seed, amp=0.2, color="#4a8a3a")]
    for e in (-1, 1):
        o.append(blob([(x, gy - 40 * g * s), (x + e * 26 * g * s, gy - 56 * g * s), (x + e * 6 * s, gy - 30 * g * s)], seed + 1 + e, "#6fae4a", 0.2, outline=INK,
                      w=1.5 * s))
    return "".join(o)


def _city(x, gy, s, seed):
    o = []
    for j, (dx, h) in enumerate(((-90, 90), (-40, 130), (20, 100), (70, 150), (120, 80))):
        o.append(rect(x + dx * s - 24 * s, gy - h * s, x + dx * s + 24 * s, gy, seed + j, "#e9e1cf", INK, 3 * s, 0.3))
        o.append(blob([(x + dx * s - 30 * s, gy - h * s), (x + dx * s, gy - h * s - 24 * s), (x + dx * s + 30 * s, gy - h * s)], seed + 10 + j, "#c9584a", 0.2,
                      outline=INK, w=2.5 * s))
    o.append(ink([(x + 70 * s, gy - 174 * s), (x + 70 * s, gy - 260 * s)], 3 * s, seed + 20, amp=0.1))
    o.append(blob([(x + 70 * s, gy - 258 * s), (x + 150 * s, gy - 244 * s), (x + 70 * s, gy - 224 * s)], seed + 21, "#3d6bb0", 0.2, outline=INK, w=2 * s))
    o.append(_canid(x + 102 * s, gy - 228 * s, s * 0.22, seed + 22, 0.0, f=1, kind="white", pose_="sit", wag=0.0))
    return "".join(o)


def _sign(x, y, s, seed, words, w=150, h=46, col="#f6eedb", size=34):
    return (rect(x - w * s, y - h * s, x + w * s, y + h * s, seed, col, INK, 3 * s, 0.3)
            + text(x, y + 12 * s, words, int(size * s), INK))


def _tag(x, y, s, seed, words, col="#fff3c4", size=26):
    w = max(60, 9.5 * len(words) + 30)
    return (rect(x - w * s, y - 26 * s, x + w * s, y + 26 * s, seed, col, INK, 3 * s, 0.3)
            + text(x, y + 9 * s, words, int(size * s), INK))


def _razor(x, y, s, seed):
    return (rect(x - 6 * s, y, x + 6 * s, y + 40 * s, seed, WOOD, INK, 2 * s, 0.2)
            + blob([(x - 18 * s, y - 2 * s), (x + 18 * s, y - 2 * s), (x + 14 * s, y - 14 * s), (x - 14 * s, y - 14 * s)], seed + 1, "#c9ccd2", 0.2, outline=INK,
                   w=2 * s))


def _sled(x, gy, s, seed):
    return (rect(x - 80 * s, gy - 46 * s, x + 80 * s, gy - 30 * s, seed, WOOD, INK, 3 * s, 0.3)
            + ink([(x - 96 * s, gy - 30 * s), (x - 90 * s, gy - 8 * s), (x + 90 * s, gy - 8 * s), (x + 104 * s, gy - 26 * s)], 5 * s, seed + 1, amp=0.2, color=WOOD_D)
            + _meatpile(x, gy - 46 * s, s * 0.7, seed + 2, n=3))


def _poop(x, gy, s, seed):
    o = []
    for j, (w, h) in enumerate(((26, 0), (20, 14), (12, 26))):
        o.append(blob(circle_pts(x, gy - h * s - 8 * s, w * s, 12, ry=9 * s), seed + j, "#7a5230", 0.3, outline=INK, w=2 * s))
    return "".join(o)


def _thinkcard(x, y, s, seed, R, inner, src):
    return _bubble(x, y, R * s, src, seed, _c(x, y, R * s, "#fffdf6", 1.0) + inner)


def _ic_spear(x, y, s):
    return ink([(x - 40 * s, y + 30 * s), (x + 34 * s, y - 28 * s)], 6 * s, 1, amp=0.1, color=WOOD_D) + blob(
        [(x + 30 * s, y - 34 * s), (x + 48 * s, y - 44 * s), (x + 40 * s, y - 24 * s)], 2, STONE, 0.2, outline=INK, w=2 * s)


def _ic_house(x, y, s):
    return _house_icon(x, y - 6 * s, s * 1.1)


def _ic_sled(x, y, s):
    return _sled(x, y + 30 * s, s * 0.45, 3)


def _ic_pill(x, y, s):
    return ('<g transform="rotate(-35 %.1f %.1f)">' % (x, y)
            + rect(x - 30 * s, y - 13 * s, x, y + 13 * s, 4, "#e05a5a", INK, 3 * s, 0.2)
            + rect(x, y - 13 * s, x + 30 * s, y + 13 * s, 5, "#f6f1e6", INK, 3 * s, 0.2) + '</g>')


def _ic_vet(x, y, s):
    return (rect(x - 34 * s, y - 34 * s, x + 34 * s, y + 34 * s, 6, "#eef2f6", INK, 3 * s, 0.3)
            + rect(x - 7 * s, y - 22 * s, x + 7 * s, y + 22 * s, 7, RED, None, 0, 0.2)
            + rect(x - 22 * s, y - 7 * s, x + 22 * s, y + 7 * s, 8, RED, None, 0, 0.2))


def _ic_fire(x, y, s):
    return (blob([(x - 26 * s, y + 30 * s), (x - 20 * s, y - 6 * s), (x, y - 40 * s), (x + 20 * s, y - 6 * s), (x + 26 * s, y + 30 * s)], 9, "#f08a2a", 0.4,
                 outline=INK, w=2.5 * s)
            + blob([(x - 12 * s, y + 30 * s), (x, y), (x + 12 * s, y + 30 * s)], 10, "#ffd24a", 0.2))


def _dogface(x, y, s, seed, t, kind="dog", brow=0.0, wink=False):
    """A big close-up dog (or wolf) face for the explainer cards."""
    col, dark = {"dog": (DOG, DOG_D), "wolf": (WOLF, WOLF_D)}[kind]
    o = []
    if kind == "dog":
        for e in (-1, 1):
            o.append(blob([(x + e * 40 * s, y - 50 * s), (x + e * 80 * s, y - 30 * s), (x + e * 74 * s, y + 40 * s), (x + e * 46 * s, y + 10 * s)], seed + e, dark, 0.3,
                          outline=INK, w=3 * s))
    else:
        for e in (-1, 1):
            o.append(blob([(x + e * 24 * s, y - 50 * s), (x + e * 50 * s, y - 110 * s), (x + e * 66 * s, y - 34 * s)], seed + e, col, 0.3, outline=INK, w=3 * s))
    o.append(blob(circle_pts(x, y, 64 * s, 18, ry=58 * s), seed + 3, col, 0.5, outline=INK, w=3 * s))
    o.append(blob(circle_pts(x, y + 30 * s, 34 * s, 14, ry=24 * s), seed + 4, "#f3e2c6" if kind == "dog" else "#c9cbd2", 0.4, outline=INK, w=2.5 * s))
    o.append(blob(circle_pts(x, y + 16 * s, 12 * s, 10, ry=8 * s), seed + 5, INK, 0.2))
    for e in (-1, 1):
        ex, ey = x + e * 26 * s, y - 12 * s
        if wink and e > 0:
            o.append(ink([(ex - 9 * s, ey), (ex, ey + 4 * s), (ex + 9 * s, ey)], 3 * s, seed + 6, amp=0.1))
        else:
            o.append(_c(ex, ey, 13 * s if kind == "dog" else 9 * s, "#ffffff", 1.0, INK, 2 * s))
            o.append(_c(ex, ey + 2 * s, 8 * s if kind == "dog" else 5 * s, INK))
            o.append(_c(ex + 3 * s, ey - 2 * s, 2.5 * s, "#ffffff"))
        # inner brow: the puppy-eyes muscle lifts it
        lift = brow * 14
        o.append(ink([(ex - e * 2 * s, ey - 22 * s - lift * s), (ex + e * 14 * s, ey - 18 * s)], 4 * s, seed + 7 + e, amp=0.1, color=dark))
    return "".join(o)


def _fur(x0, x1, gy, s, seed):
    a, b = min(x0, x1), max(x0, x1)
    return blob([(a, gy), (a + 10 * s, gy - 22 * s), ((a + b) / 2, gy - 30 * s), (b - 10 * s, gy - 22 * s), (b, gy)], seed, "#a7825a", 0.8, outline=INK, w=3 * s)


def _monkey(x, y, s):
    return (_c(x, y, 26 * s, "#8a6a4a", 1.0, INK, 2.5 * s) + _c(x, y + 6 * s, 16 * s, "#e9c9a0", 1.0, INK, 2 * s)
            + _c(x - 26 * s, y - 4 * s, 9 * s, "#e9c9a0", 1.0, INK, 2 * s) + _c(x + 26 * s, y - 4 * s, 9 * s, "#e9c9a0", 1.0, INK, 2 * s)
            + _c(x - 6 * s, y + 2 * s, 2.5 * s, INK) + _c(x + 6 * s, y + 2 * s, 2.5 * s, INK))


def _zzz(x, y, s, seed, t):
    o = []
    for j in range(3):
        v = (t * 0.6 + j / 3) % 1.0
        o.append(text(x + 18 * v * s * 3, y - 70 * v * s, "z", int((18 + 14 * v) * s), INK, opacity=1 - v))
    return "".join(o)


def _plate_meat(x, y, s, seed):
    return blob(circle_pts(x, y, 40 * s, 14, ry=10 * s), seed, "#efe6d6", 0.3, outline=INK, w=2 * s) + _meatleg(x, y - 12 * s, s * 0.6, seed + 1, rot=-10, k=0.8)


def _basin(x, gy, s, seed, t):
    return (blob(circle_pts(x, gy - 30 * s, 110 * s, 18, ry=34 * s), seed, STONE, 0.4, outline=INK, w=3 * s)
            + blob(circle_pts(x, gy - 38 * s, 88 * s, 18, ry=22 * s), seed + 1, "#6fb3d6", 0.3, outline=INK, w=2 * s))


def _mastaba(x, gy, s, seed):
    o = [blob([(x - 130 * s, gy), (x - 110 * s, gy - 150 * s), (x + 110 * s, gy - 150 * s), (x + 130 * s, gy)], seed, "#d9c08a", 0.3, outline=INK, w=3 * s,
              sharp=True),
         rect(x - 24 * s, gy - 80 * s, x + 24 * s, gy, seed + 1, "#5a4630", INK, 3 * s, 0.2)]
    o.append(_canid(x + 70 * s, gy - 100 * s, s * 0.32, seed + 2, 0.0, f=-1, kind="black", pose_="sit", wag=0.0, floppy=False))
    return "".join(o)


def _dogcoffin(x, gy, s, seed):
    o = [rect(x - 90 * s, gy - 60 * s, x + 90 * s, gy, seed, GOLD, INK, 3 * s, 0.3),
         rect(x - 96 * s, gy - 74 * s, x + 96 * s, gy - 58 * s, seed + 1, "#c99a2a", INK, 3 * s, 0.3)]
    for j in range(4):
        o.append(ink([(x - 70 * s + j * 46 * s, gy - 50 * s), (x - 70 * s + j * 46 * s, gy - 10 * s)], 3 * s, seed + 2 + j, amp=0.1, color="#3d6bb0"))
    o.append(_canid(x + 40 * s, gy - 74 * s, s * 0.35, seed + 9, 0.0, f=1, kind="black", pose_="lie", wag=0.0, floppy=False, eyes="closed"))
    return "".join(o)


def _incense(x, gy, s, seed, t):
    o = [rect(x - 16 * s, gy - 60 * s, x + 16 * s, gy, seed, GOLD, INK, 2.5 * s, 0.2),
         blob(circle_pts(x, gy - 64 * s, 26 * s, 12, ry=8 * s), seed + 1, GOLD, 0.2, outline=INK, w=2.5 * s)]
    o.append(_puffs(x, gy - 74 * s, s * 0.8, seed + 2, t, dirn=1, col="#d9d6e2", n=3, rate=0.8, op=0.7))
    return "".join(o)


def _linen(x, gy, s, seed):
    o = []
    for j in range(3):
        o.append(rect(x - 40 * s, gy - (j + 1) * 14 * s, x + 40 * s, gy - j * 14 * s, seed + j, "#f6f1e6", INK, 2 * s, 0.2))
    return "".join(o)


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    A = _base(base)
    k = _ramp(secs)
    t = secs
    o, pre = [], []
    W = lambda px, py, dy=0.0: _W(cx, gy, sc, sx, px, py, dy)  # noqa: E731
    F = lambda dxx: cx + sx * dxx * sc  # noqa: E731
    f = -sx  # an animal standing in front of the figure faces it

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

    def card_xy(dx=320, dy=-430, R=110):
        return _onscreen_xy(F(dx), gy + dy * sc, R * sc, DW, DH)

    # ============================================================ cold open: the wolf in the bushes
    if name in ("wolfeyes", "tummyrumble", "holdmeat", "throwmeat"):
        bxx = F(360)
        if name == "wolfeyes":
            p = stand(-8, -6)
            reach(p, 1, 30, -170, lean=-8)
            reach(p, -1, -20, -168, lean=-8)
            face(eyes="wide", mouth="o", brow=22, gaze=(3, 0))
            A["dx"] = 1.5 * math.sin(t * 25) * sc
            blink = (t % 2.2) < 0.12
            pre.append(_canid(bxx, gy - 60 * sc, sc * 1.3, seed + 2, t, f=f, kind="wolf", eyes="closed" if blink else "glow"))
            pre.append(_bush(bxx, gy, sc * 1.3, seed + 3))
            o.append(_drops(W(10, -330)[0], gy - 350 * sc, sc, seed + 4, t * 2))
        elif name == "tummyrumble":
            p = stand(6, 10)
            reach(p, 1, 24, -150, lean=6)
            reach(p, -1, -20, -146, lean=6)
            face(eyes="open", mouth="wavy", brow=16, gaze=(3, 2))
            pre.append(_canid(bxx, gy - 60 * sc, sc * 1.3, seed + 2, t, f=f, kind="wolf", eyes="open", mouth="tongue"))
            pre.append(_bush(bxx, gy, sc * 1.3, seed + 3))
            for (xx, yy) in (W(0, -150), (bxx + f * 20 * sc, gy - 120 * sc)):
                for j in range(3):
                    v = (t * 2 + j / 3) % 1.0
                    o.append(ink([(xx - 30 * sc - 10 * v * sc, yy - 20 * sc + j * 18 * sc), (xx - 40 * sc - 20 * v * sc, yy - 26 * sc + j * 18 * sc)],
                                 3 * sc, seed + 10 + j, amp=0.3, color=INK, opacity=1 - v))
            o.append(_drops(bxx + f * 70 * sc, gy - 110 * sc, sc * 0.8, seed + 5, t * 2))
        elif name == "holdmeat":
            p = stand(-6, -10)
            reach(p, 1, 90, -360 + 6 * math.sin(t * 3), lean=-6)
            reach(p, -1, -24, -170, lean=-6)
            face(eyes="wide", mouth="wavy", brow=20, gaze=(2, -3))
            hx, hy = W(120, -400)
            o.append(_meatleg(hx, hy, sc * 1.1, seed + 2, rot=-sx * 30, k=1.2))
            pre.append(_bush(F(420), gy, sc * 1.1, seed + 3))
            pre.append(_canid(F(300), gy, sc * 1.1, seed + 4, t, f=f, kind="wolf", eyes="big", mouth="tongue", wag=0.5))
            o.append(_drops(W(-10, -330)[0], gy - 350 * sc, sc, seed + 5, t * 2))
        else:
            u = _clamp((t - 0.5) / 0.9, 0, 1)
            if t < 0.5:
                p = stand(-10, -6)
                reach(p, 1, -30, -340, lean=-10)
            else:
                p = stand(14, 4)
                reach(p, 1, 110, -260, lean=14)
            A["dx"] = -sx * 140 * _clamp((t - 1.6) / 1.4, 0, 1) * sc
            A["pose"] = mix_pose(base, p, k)
            face(eyes="wide", mouth="o", brow=18)
            wx = F(330)
            if u < 1:
                hx, hy = W(-30 if t < 0.5 else 110, -340 if t < 0.5 else -260)
                mx = hx + (wx - hx) * u
                my = hy + (gy - 120 * sc - hy) * u - 160 * math.sin(u * math.pi) * sc
                o.append(_meatleg(mx, my, sc, seed + 2, rot=u * 540, k=1.0))
                pre.append(_canid(wx, gy, sc * 1.1, seed + 4, t, f=f, kind="wolf", eyes="big", mouth="open"))
            else:
                pre.append(_canid(wx, gy, sc * 1.1, seed + 4, t, f=f, kind="wolf", pose_="eat", eyes="closed", wag=1.0))
                o.append(_meatleg(wx + f * 60 * sc, gy - 30 * sc, sc * 0.9, seed + 2, rot=20, k=1.0))
            pre.append(_bush(F(470), gy, sc, seed + 3))
        if name != "throwmeat":
            A["pose"] = mix_pose(base, p, k)

    # ============================================================ today: the bedroom
    elif name in ("dogonbed", "dogshoe", "petcrowd", "dogsweater", "givetreat", "dogwink"):
        if name == "dogonbed":
            p = stand(0, 4)
            reach(p, 1, 40, -150, lean=0)
            reach(p, -1, -40, -150, lean=0)
            face(eyes="open", mouth="flat", brow=-10, gaze=(3, 2))
            bx0, bx1 = F(150), F(470)
            pre.append(_bed_modern(bx0, bx1, gy, sc * 1.3, seed + 2))
            pre.append(blob(circle_pts(F(420), gy - 98 * sc, 40 * sc, 12, ry=16 * sc), seed + 3, "#ffffff", 0.3, outline=INK, w=2.5 * sc))
            o.append(_canid(F(320), gy - 92 * sc, sc * 1.1, seed + 4, t, f=sx, kind="dog", pose_="lie", eyes="closed", wag=0.3))
            o.append(_zzz(F(380), gy - 170 * sc, sc, seed + 5, t))
        elif name == "dogshoe":
            p = stand(-8, -6)
            reach(p, 1, 26, -320, lean=-8)
            reach(p, -1, -26, -320, lean=-8)
            face(eyes="wide", mouth="o", brow=24)
            dx_ = F(260)
            pre.append(_canid(dx_, gy, sc * 1.1, seed + 2, t, f=f, kind="dog", pose_="lie", eyes="closed", wag=1.0))
            shake = 10 * math.sin(t * 16)
            o.append(_shoe(dx_ + f * 86 * sc, gy - 26 * sc, sc, seed + 3, rot=shake))
            for j in range(3):
                v = (t * 1.5 + j / 3) % 1.0
                o.append(_c(dx_ + f * (110 + 40 * v) * sc, gy - (40 + 30 * math.sin(v * 3)) * sc, 4 * sc, "#d94a3a", 1 - v))
        elif name == "petcrowd":
            p = stand(-6, -8)
            reach(p, 1, 80, -300, lean=-6)
            reach(p, -1, -80, -300, lean=-6)
            face(eyes="closed", mouth="grin", brow=-8)
            spots = ((-330, "dog", "dog"), (-190, "cat", KIT), (190, "dog", "black"), (320, "cat", "#e0a05a"), (460, "dog", "white"), (-470, "cat", "#9a9aa2"))
            for j, (dx, kd, col) in enumerate(spots):
                xx = cx + dx * sc
                if 30 * sc < xx < DW - 30 * sc and t > 0.15 * j:
                    if kd == "dog":
                        pre.append(_canid(xx, gy, sc * 0.9, seed + 10 + j, t + j, f=1 if dx < 0 else -1, kind=col, pose_="sit", mouth="tongue"))
                    else:
                        pre.append(_kitty(xx, gy, sc * 0.9, seed + 10 + j, t + j, f=1 if dx < 0 else -1, col=col, dark=INK if col == "#9a9aa2" else KIT_D))
            o.append(_hearts(cx, gy - 420 * sc, sc, seed + 3, t, 3))
        elif name == "dogsweater":
            p = stand(-4, 6)
            reach(p, 1, 60, -250, lean=-4)
            reach(p, -1, 50, -256, lean=-4)
            face(eyes="closed", mouth="grin", brow=-8)
            hx, hy = W(64, -258)
            from inkline_acting_injury import _ic_phone
            o.append(_ic_phone(hx, hy, sc * 0.8))
            if (t % 1.4) < 0.15:
                o.append(_glow(hx, hy, 140 * sc, 0.6, "#ffffff"))
            dx_ = F(260)
            pre.append(_canid(dx_, gy, sc * 1.2, seed + 2, t, f=f, kind="white", pose_="sit", sweater="#d9474a", eyes="open", mouth="tongue"))
            o.append(blob([(dx_ + f * 30 * sc, gy - 196 * sc), (dx_ + f * 46 * sc, gy - 236 * sc), (dx_ + f * 62 * sc, gy - 196 * sc)], seed + 4, "#3d6bb0", 0.2,
                          outline=INK, w=2.5 * sc))
            o.append(_c(dx_ + f * 46 * sc, gy - 240 * sc, 7 * sc, "#ffffff", 1.0, INK, 2 * sc))
        elif name == "givetreat":
            p = kneel(16, 12)
            reach(p, 1, 110, -170, lean=16)
            face(eyes="closed", mouth="smile", brow=-6)
            dx_ = F(230)
            pre.append(_canid(dx_, gy, sc * 1.2, seed + 2, t, f=f, kind="dog", pose_="beg", eyes="big", brow=1.0, mouth="tongue"))
            hx, hy = W(116, -176, A["dy"])
            o.append(_bone((hx - 20 * sc, hy), (hx + 20 * sc, hy), sc * 0.7, seed + 3, col="#c98a4a"))
            o.append(_hearts(dx_, gy - 300 * sc, sc * 0.8, seed + 4, t, 2))
        else:  # dogwink
            p = stand(-4, -6)
            reach(p, 1, 20, -150, lean=-4)
            face(eyes="closed", mouth="grin", brow=-10)
            A["dy"] = -3 * abs(math.sin(t * 8)) * sc
            bx, by = card_xy(300, -300, 130)
            o.append(_card(bx, by, 130, sc, seed + 2, _dogface(bx, by + 10 * sc, sc * 1.2, seed + 3, t, brow=0.6, wink=(t % 1.6) > 0.5)))
            o.append(_spark(bx + 90 * sc, by - 80 * sc, sc, seed + 4, t))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ boards: wolf to dog, timeline, faces
    elif name in ("wolfcard", "wolfghost", "dogtimeline", "puppyeyes", "wolfface", "wolfordog", "islandnocat", "puppysick", "puppydays", "novet"):
        p = stand(0, 6)
        reach(p, 1, 110, -260 + 6 * math.sin(t * 3), lean=0)
        A["pose"] = mix_pose(base, p, k)
        face(eyes="open", mouth="o" if (t % 1.4) < 0.7 else "smile", brow=10, gaze=(3, 0))
        bx_, by_ = F(330), gy - 330 * sc
        if name in ("wolfcard", "wolfghost", "wolfordog", "islandnocat"):
            pre.append(rect(bx_ - 210 * sc, by_ - 150 * sc, bx_ + 210 * sc, by_ + 150 * sc, seed + 2, "#fffdf6", INK, 3 * sc, 0.4))
        if name == "wolfcard":
            o.append(_canid(bx_ - 110 * sc, by_ + 80 * sc, sc * 0.8, seed + 3, t, f=1, kind="wolf", wag=0.2))
            if t > 0.6:
                o.append(_arrow((bx_ - 30 * sc, by_), (bx_ + 40 * sc, by_), 5 * sc, seed + 4))
            if t > 1.0:
                o.append(_canid(bx_ + 120 * sc, by_ + 80 * sc, sc * 0.7, seed + 5, t, f=-1, kind="dog", pose_="sit", mouth="tongue"))
        elif name == "wolfghost":
            if t < 2.2:
                o.append(_canid(bx_, by_ + 90 * sc, sc * 0.9, seed + 7, t, f=1, kind="wolf", wag=0.0))
                if t > 0.9:
                    o.append(_X((bx_ - 120 * sc, by_ - 110 * sc), (bx_ + 120 * sc, by_ + 110 * sc), sc, seed + 8))
            else:
                o.append('<g opacity="0.45">' + _canid(bx_ - 100 * sc, by_ + 70 * sc, sc * 0.75, seed + 3, t, f=1, kind="wolf", wag=0.0) + '</g>')
                o.append(blob(circle_pts(bx_ - 50 * sc, by_ - 30 * sc, 30 * sc, 12, ry=8 * sc), seed + 4, "none", 0.1, outline=GOLD, w=3 * sc))
                o.append(text(bx_ - 90 * sc, by_ - 100 * sc, "GONE", int(30 * sc), "#8a8f9a"))
                o.append(_arrow((bx_ - 10 * sc, by_ + 20 * sc), (bx_ + 50 * sc, by_ + 20 * sc), 5 * sc, seed + 5))
                o.append(_canid(bx_ + 130 * sc, by_ + 80 * sc, sc * 0.65, seed + 6, t, f=-1, kind="dog", pose_="sit", mouth="tongue"))
        elif name == "dogtimeline":
            y0 = gy - 300 * sc
            x0, x1 = sorted((F(90), F(640)))
            x0, x1 = max(x0, 40.0), min(x1, DW - 40.0)
            o.append(_arrow((x0, y0), (x1, y0), 7 * sc, seed + 2))
            o.append(_canid(x0 + 70 * sc, y0 - 6 * sc, sc * 0.55, seed + 3, t, f=1, kind="wolf", wag=0.3))
            o.append(text(x0 + 80 * sc, y0 + 50 * sc, "15,000+", int(30 * sc), INK))
            o.append(text(x0 + 80 * sc, y0 + 82 * sc, "YEARS AGO", int(22 * sc), INK))
            if t > 0.8:
                o.append(_canid(x1 - 90 * sc, y0 - 6 * sc, sc * 0.5, seed + 4, t, f=-1, kind="dog", pose_="sit", mouth="tongue"))
                o.append(text(x1 - 90 * sc, y0 + 50 * sc, "TODAY", int(28 * sc), INK))
            if t > 1.4:
                o.append(text((x0 + x1) / 2, y0 - 50 * sc, "?", int(60 * sc), RED))
        elif name in ("puppyeyes", "wolfface"):
            bx, by = card_xy(320, -330, 140)
            br = 0.5 + 0.5 * math.sin(t * 3) if name == "puppyeyes" else 0.0
            o.append(_card(bx, by, 140, sc, seed + 2, _dogface(bx, by + 10 * sc, sc * 1.25, seed + 3, t, kind="dog" if name == "puppyeyes" else "wolf", brow=br)))
            ax, ay = bx - 34 * sc, by - 50 * sc - br * 16 * sc
            if name == "puppyeyes":
                o.append(_arrow((ax - 120 * sc, ay - 70 * sc), (ax - 14 * sc, ay - 6 * sc), 5 * sc, seed + 4))
            else:
                o.append(text(bx - 34 * sc, by - 64 * sc, "?", int(44 * sc), RED))
                o.append(text(bx + 30 * sc, by - 64 * sc, "?", int(44 * sc), RED))
        elif name == "wolfordog":
            for j, kd in enumerate(("wolf", "dog")):
                xx = bx_ + (-110 + 220 * j) * sc
                L = 1.25 if kd == "wolf" else 1.0
                sk = (blob([(xx - 50 * sc, by_ - 10 * sc), (xx - 30 * sc, by_ - 44 * sc), (xx + 10 * sc, by_ - 40 * sc), (xx + (10 + 60 * L) * sc, by_ - 6 * sc),
                            (xx + (10 + 60 * L) * sc, by_ + 10 * sc), (xx - 10 * sc, by_ + 26 * sc), (xx - 48 * sc, by_ + 16 * sc)], seed + 3 + j, BONE, 0.3,
                           outline=INK, w=3 * sc)
                      + _c(xx - 4 * sc, by_ - 14 * sc, 11 * sc, INK)
                      + ink([(xx + 10 * sc, by_ + 14 * sc), (xx + (6 + 56 * L) * sc, by_ + 10 * sc)], 2.5 * sc, seed + 5 + j, amp=0.1))
                for q in range(4):
                    tx_ = xx + (20 + q * 12 * L) * sc
                    sk += blob([(tx_, by_ + 10 * sc), (tx_ + 4 * sc, by_ + 22 * sc), (tx_ + 8 * sc, by_ + 10 * sc)], seed + 7 + q, "#ffffff", 0.1, outline=INK, w=1.2 * sc)
                o.append(sk)
                o.append(text(xx, by_ + 110 * sc, kd.upper(), int(28 * sc), INK))
            o.append(text(bx_, by_ + 20 * sc, "?", int(70 * sc), RED))
        elif name == "islandnocat":
            pre.append(_water(bx_ - 200 * sc, bx_ + 200 * sc, by_ + 60 * sc, sc, seed + 3, t))
            o.append(_island(bx_ - 60 * sc, by_ + 50 * sc, sc * 1.1, seed + 4))
            o.append(text(bx_ - 60 * sc, by_ - 70 * sc, "CYPRUS", int(30 * sc), INK))
            cxx = bx_ + 120 * sc
            o.append(_kitty(cxx, by_ + 30 * sc, sc * 0.8, seed + 5, t, f=-1))
            if t > 0.8:
                o.append(_X((cxx - 60 * sc, by_ - 80 * sc), (cxx + 60 * sc, by_ + 40 * sc), sc * 0.8, seed + 6))
        elif name == "puppysick":
            bx, by = card_xy(320, -330, 140)
            sh = 2 * math.sin(t * 30) * sc
            inner = _canid(bx + sh, by + 60 * sc, sc * 0.9, seed + 3, t, f=1, kind="puppy", pose_="lie", eyes="closed", wag=0.0)
            inner += _bacterium(bx + 70 * sc, by - 60 * sc, sc * 0.8, seed + 4, t=t)
            inner += _bacterium(bx - 80 * sc, by - 40 * sc, sc * 0.6, seed + 5, t=t + 1)
            o.append(_card(bx, by, 140, sc, seed + 2, inner))
            o.append(_drops(bx, by - 20 * sc, sc * 0.7, seed + 6, t * 2))
        elif name == "puppydays":
            bx, by = card_xy(300, -360, 70)
            n = int(_clamp(t / 0.25, 0, 20))
            o.append(_calendar(bx, by, sc * 1.3, seed + 2, n))
            pre.append(_fur(F(150), F(400), gy, sc, seed + 3))
            o.append(_canid(F(270), gy - 14 * sc, sc * 0.8, seed + 4, t, f=f, kind="puppy", pose_="lie", eyes="open" if t > 2 else "closed", wag=0.4 if t > 2 else 0.0))
        else:  # novet
            fns = (_ic_vet, _ic_pill, _ic_fire)
            for j, fn in enumerate(fns):
                if t > 0.2 + 0.5 * j:
                    xx = min(F(160 + 160 * j), DW - 80 * sc - (2 - j) * 160 * sc) if sx > 0 else F(160 + 160 * j)
                    o.append(_icon_card(xx, max(gy - 470 * sc, 100 * sc + 20), sc, seed + 10 * j, fn, crossed=t > 0.6 + 0.5 * j))
            o.append(_snowfall(DW, DH, sc, seed + 40, t, n=16))

    # ============================================================ the camp: wolves come for scraps
    elif name in ("wolfsneak", "wolfscrap"):
        p = sitd(6, 8)
        reach(p, 1, 60, -150, lean=6)
        face(eyes="open", mouth="flat", brow=6, gaze=(3, 1))
        if name == "wolfsneak":
            u = _clamp(t / 4.0, 0, 1)
            wx = F(560 - 220 * u)
            pre.append(_canid(wx, gy + 14 * sc, sc * 1.0, seed + 2, t, f=f, kind="wolf", pose_="run" if (t % 1.0) < 0.5 else "stand", eyes="glow", wag=0.0))
            hx, hy = W(64, -150, A["dy"])
            o.append(_bone((hx - 20 * sc, hy), (hx + 20 * sc, hy), sc * 0.6, seed + 3))
            o.append(_speech(W(20, -330, A["dy"])[0], gy - 400 * sc + A["dy"], sc * 0.7, seed + 4, "!" if t > 2.5 else "?"))
        else:
            u = _clamp((t - 0.3) / 0.8, 0, 1)
            wx = F(300)
            hx, hy = W(64, -170, A["dy"])
            if u < 1:
                mx = hx + (wx - hx) * u
                my = hy + (gy - 110 * sc - hy) * u - 100 * math.sin(u * math.pi) * sc
                o.append(_bone((mx - 20 * sc, my), (mx + 20 * sc, my), sc * 0.6, seed + 3))
                pre.append(_canid(wx, gy, sc, seed + 2, t, f=f, kind="wolf", eyes="big", mouth="open", wag=0.6))
            else:
                pre.append(_canid(wx, gy, sc, seed + 2, t, f=f, kind="wolf", pose_="eat", eyes="closed", wag=1.0))
                o.append(_bone((wx + f * 70 * sc, gy - 22 * sc), (wx + f * 100 * sc, gy - 22 * sc), sc * 0.6, seed + 3))
            v = _clamp(t / 1.5, 0, 1)
            pre.append(_canid(F(470 + 300 * v), gy - 10 * sc, sc * 0.9, seed + 5, t, f=sx, kind="wolf", pose_="run", eyes="angry", op=1 - 0.6 * v))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ the ice age winter
    elif name in ("meatpile", "meatsick", "wolffeed", "wolfpups"):
        o.append(_snowfall(DW, DH, sc, seed + 90, t))
        if name == "meatpile":
            p = stand(4, 6)
            reach(p, 1, 30, -170, lean=4)
            reach(p, -1, -30, -170, lean=4)
            face(eyes="open", mouth="wavy", brow=12, gaze=(3, 2))
            A["dx"] = 1.5 * math.sin(t * 30) * sc
            pre.append(_meatpile(F(250), gy, sc * 1.2, seed + 2, n=7))
            o.append(_puffs(W(30, -300)[0], gy - 300 * sc, sc * 0.6, seed + 3, t, dirn=sx, n=2, op=0.6))
        elif name == "meatsick":
            p = stand(14, 18)
            reach(p, 1, 26, -150, lean=14)
            reach(p, -1, 60, -220, lean=14)
            face(eyes="squint", mouth="wavy", brow=18, gaze=(2, 3))
            hx, hy = W(0, -300)
            o.append(_c(hx, hy, 44 * sc, "#7cc35a", 0.35))
            mx, my = W(64, -226)
            o.append(_meatleg(mx, my, sc * 0.8, seed + 2, rot=sx * 60, k=0.8))
            for j in range(3):
                v = (t * 1.2 + j / 3) % 1.0
                o.append(_c(hx + sx * (50 + 10 * j) * sc, hy - 40 * sc - 60 * v * sc, (6 + 6 * v) * sc, "#a9d98a", 1 - v, INK, 1.2 * sc))
        elif name == "wolffeed":
            p = stand(14, 12)
            reach(p, 1, 120, -180, lean=14)
            face(eyes="closed", mouth="smile", brow=-4)
            wx = F(250)
            pre.append(_canid(wx, gy, sc * 1.1, seed + 2, t, f=f, kind="wolf", pose_="eat", eyes="closed", wag=1.0))
            hx, hy = W(124, -186)
            o.append(_meatleg(hx + sx * 10 * sc, hy, sc * 0.8, seed + 3, rot=sx * 40, k=0.9))
            o.append(_hearts(wx, gy - 220 * sc, sc * 0.7, seed + 4, t, 2))
        else:
            p = sitd(4, 10)
            reach(p, 1, 80, -140, lean=4)
            face(eyes="closed", mouth="smile", brow=-6)
            wx = F(300)
            pre.append(_canid(wx, gy, sc * 1.1, seed + 2, t, f=f, kind="wolf", pose_="lie", eyes="closed", wag=0.5))
            for j in range(2):
                ph = t * 3 + j * 2
                px = F(170 + 70 * j) + 20 * math.sin(ph) * sc
                pre.append(_canid(px, gy - 8 * abs(math.sin(ph * 2)) * sc, sc * 0.45, seed + 5 + j, t + j, f=-f if j else f, kind="wolf", pose_="run", wag=1.0))
            o.append(_hearts(F(240), gy - 220 * sc, sc * 0.7, seed + 9, t, 2))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ wolf to dog, in a row
    elif name == "wolfmorph":
        p = stand(0, 6)
        reach(p, 1, 100, -250, lean=0)
        A["pose"] = mix_pose(base, p, k)
        face(eyes="open", mouth="o" if (t % 1.4) < 0.7 else "smile", brow=10)
        specs = ((170, "wolf", 1.15, False), (340, "grey", 0.95, True), (500, "dog", 0.8, True))
        for j, (dx, kd, sz, fl) in enumerate(specs):
            if t > 0.2 + 0.6 * j:
                xx = F(dx)
                o.append(_canid(xx, gy, sc * sz, seed + 2 + j, t, f=f, kind=kd, pose_="sit" if j else "stand", floppy=fl, mouth="tongue" if j == 2 else "shut",
                                eyes="big" if j == 2 else "open", curly=j == 2))
                if j:
                    o.append(_arrow((F(dx - 120), gy - 220 * sc), (F(dx - 60), gy - 220 * sc), 4 * sc, seed + 10 + j))
        if t > 2:
            o.append(_hearts(F(500), gy - 260 * sc, sc * 0.7, seed + 20, t, 2))

    # ============================================================ Belyaev's foxes
    elif name in ("foxbite", "foxcage", "foxpick", "foxwag", "foxfloppy", "foxhug"):
        cgx = F(330)
        if name in ("foxbite", "foxcage", "foxpick"):
            pre.append(_cage(cgx, gy, sc, seed + 2))
        if name == "foxbite":
            p = stand(-10, -4)
            reach(p, 1, 20, -300 + 10 * math.sin(t * 12), lean=-10)
            reach(p, -1, -30, -180, lean=-10)
            face(eyes="squint", mouth="o", brow=26)
            A["dx"] = -sx * 4 * abs(math.sin(t * 10)) * sc
            pre.insert(0, _canid(cgx, gy, sc, seed + 3, t, f=f, kind="fox", pose_="shove", eyes="angry", mouth="teeth", wag=0.0))
            o.append(_stars(W(30, -320)[0], gy - 360 * sc, sc * 0.8, seed + 4, t, n=3))
        elif name == "foxcage":
            p = stand(0, 8)
            reach(p, 1, 52, -236, lean=0)
            reach(p, -1, 30, -244, lean=0)
            face(eyes="open", mouth="flat", brow=8, gaze=(3, 0))
            nx, ny = W(52, -240)
            o.append(rect(nx - 16 * sc, ny - 22 * sc, nx + 16 * sc, ny + 22 * sc, seed + 1, "#fffdf6", INK, 2 * sc, 0.2))
            for j, dx in enumerate((-90, 0, 90)):
                pre.insert(0, _canid(cgx + dx * sc, gy, sc * 0.6, seed + 5 + j, t + j, f=f, kind="fox", pose_="stand" if j != 1 else "sit",
                                     eyes="angry" if j != 1 else "open", mouth="teeth" if j == 0 else "shut", wag=0.0 if j != 1 else 0.6))
        elif name == "foxpick":
            p = stand(-4, 6)
            reach(p, 1, 50, -210, lean=-4)
            reach(p, -1, 30, -216, lean=-4)
            face(eyes="closed", mouth="smile", brow=-6)
            for j, dx in enumerate((-60, 60)):
                pre.insert(0, _canid(cgx + dx * sc, gy, sc * 0.6, seed + 5 + j, t + j, f=f, kind="fox", eyes="angry", mouth="teeth" if j else "shut", wag=0.0))
            hx, hy = W(46, -170)
            o.append(_canid(hx, hy, sc * 0.55, seed + 8, t, f=sx, kind="fox", pose_="lie", eyes="closed", wag=0.8))
            o.append(_hearts(hx, hy - 120 * sc, sc * 0.7, seed + 9, t, 2))
        elif name == "foxwag":
            p = stand(-6, 10)
            reach(p, 1, 60, -300, lean=-6)
            reach(p, -1, -40, -290, lean=-6)
            face(eyes="closed", mouth="grin", brow=-8)
            hop = abs(math.sin(t * 6))
            o.append(_canid(F(150), gy - 30 * hop * sc, sc * 0.8, seed + 2, t, f=f, kind="fox", pose_="beg", eyes="big", mouth="tongue", wag=1.6))
            o.append(_hearts(F(150), gy - 220 * sc, sc * 0.6, seed + 3, t, 2))
        elif name == "foxfloppy":
            p = stand(10, 14)
            reach(p, 1, 90, -200, lean=10)
            face(eyes="wide", mouth="o", brow=14, gaze=(3, 2))
            o.append(_magnifier(W(96, -206)[0], W(96, -206)[1], sc * 0.9, seed + 2))
            pre.append(_canid(F(250), gy, sc * 0.9, seed + 3, t, f=f, kind="fox", pose_="sit", floppy=True, curly=True, eyes="big", mouth="tongue", wag=1.0))
        else:  # foxhug
            p = stand(-4, 10)
            reach(p, 1, 40, -210, lean=-4)
            reach(p, -1, 20, -216, lean=-4)
            face(eyes="closed", mouth="smile", brow=-8)
            hx, hy = W(36, -170)
            o.append(_canid(hx, hy, sc * 0.55, seed + 8, t, f=sx, kind="fox", pose_="lie", eyes="closed", wag=0.8, floppy=True))
            o.append(_tag(F(260), gy - 420 * sc, sc, seed + 9, "PET FOX"))
            o.append(_hearts(hx, hy - 120 * sc, sc * 0.7, seed + 10, t, 2))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ dogs and people, close up
    elif name in ("dogbeg", "dogstare", "dogboss", "dogplease", "dogdinner"):
        dx_ = F(220)
        if name == "dogbeg":
            p = stand(14, 22)
            give = t > 1.6
            reach(p, 1, 90 if give else 30, -170 if give else -240, lean=14)
            face(eyes="open" if not give else "closed", mouth="flat" if not give else "smile", brow=10, gaze=(3, 4))
            pre.append(_canid(dx_, gy, sc * 1.1, seed + 2, t, f=f, kind="dog", pose_="beg", eyes="big", brow=0.6 + 0.4 * math.sin(t * 4), wag=1.0 if give else 0.3))
            hx, hy = W(90 if give else 30, -176 if give else -246)
            o.append(_meatleg(hx, hy, sc * 0.7, seed + 3, rot=sx * 30, k=0.8))
            if give:
                o.append(_hearts(dx_, gy - 240 * sc, sc * 0.7, seed + 4, t, 2))
        elif name == "dogstare":
            p = kneel(20, 24)
            reach(p, 1, 60, -140, lean=20)
            face(eyes="open", mouth="smile", brow=-4, gaze=(4, 2))
            dx_ = F(190)
            pre.append(_canid(dx_, gy, sc * 1.1, seed + 2, t, f=f, kind="dog", pose_="sit", eyes="big", brow=0.4, wag=0.8))
            ey1 = W(10, -300, A["dy"])
            ey2 = (dx_ + f * 50 * sc, gy - 190 * sc)
            for j in range(5):
                u = j / 4.0
                o.append(_c(ey1[0] + (ey2[0] - ey1[0]) * u, ey1[1] + (ey2[1] - ey1[1]) * u, 3 * sc, RED, 0.6))
            if t > 2.0:
                o.append(_hearts((ey1[0] + ey2[0]) / 2, min(ey1[1], ey2[1]) - 60 * sc, sc * 0.9, seed + 3, t, 3))
                o.append(_glow((ey1[0] + ey2[0]) / 2, (ey1[1] + ey2[1]) / 2, 120 * sc * (0.6 + 0.4 * _clamp(t - 2, 0, 1)), 0.25, "#ffc8d8"))
                bx, by = _onscreen_xy(F(330), gy - 430 * sc, 60 * sc, DW, DH)
                o.append(_tag(bx, by, sc, seed + 6, "LOVE HORMONE"))
        elif name == "dogboss":
            p = kneel(26, 20)
            reach(p, 1, 110, -170 + 20 * math.sin(t * 5), lean=26)
            reach(p, -1, 80, -180, lean=26)
            face(eyes="closed", mouth="smile", brow=10)
            pre.append(_fur(F(150), F(380), gy, sc, seed + 2))
            pre.append(_canid(F(270), gy - 16 * sc, sc * 1.1, seed + 3, t, f=f, kind="dog", pose_="lie", eyes="closed", crown=True, wag=0.8))
            hx, hy = W(116, -176, A["dy"])
            o.append(_plate_meat(hx, hy, sc, seed + 4))
        elif name == "dogplease":
            p = stand(0, 6)
            reach(p, 1, 60, -300, lean=0)
            face(eyes="closed", mouth="grin", brow=-6)
            pre.append(_canid(dx_, gy, sc * 1.2, seed + 2, t, f=f, kind="dog", pose_="beg", eyes="big", brow=0.8 + 0.2 * math.sin(t * 5), mouth="tongue", wag=0.8))
            o.append(_hearts(dx_, gy - 260 * sc, sc * 0.7, seed + 3, t, 2))
        else:  # dogdinner
            p = stand(6, 12)
            reach(p, 1, 20, -300, lean=6)
            face(eyes="squint", mouth="smile", brow=-10, gaze=(3, 3))
            pre.append(_canid(dx_, gy, sc * 1.1, seed + 2, t, f=f, kind="dog", pose_="sit", eyes="big", brow=1.0))
            o.append(_drops(dx_ + f * 30 * sc, gy - 210 * sc, sc * 0.8, seed + 3, t * 2))
            bx, by = _onscreen_xy(W(-120, -470)[0], gy - 470 * sc, 80 * sc, DW, DH)
            o.append(_bubble(bx, by, 80 * sc, W(-20, -340), seed + 4, _c(bx, by, 80 * sc, "#fffdf6", 1.0) + _meatleg(bx, by, sc * 0.9, seed + 5, rot=-20, k=1.0)))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ dog jobs
    elif name in ("dogwork", "guarddog", "dogbark", "sleddog", "dogbones", "dogbush"):
        if name == "dogwork":
            ph = t * 8
            p = pose(ll=28 * math.sin(ph), rl=-28 * math.sin(ph), lean=12, head=0)
            reach(p, 1, 90, -250, lean=12)
            reach(p, -1, 50, -230, lean=12)
            face(eyes="open", mouth="o", brow=-10)
            A["dy"] = -6 * abs(math.sin(ph)) * sc
            sp = W(60, -240)
            o.append(ink([(sp[0] - sx * 90 * sc, sp[1] + 30 * sc), (sp[0] + sx * 130 * sc, sp[1] - 40 * sc)], 6 * sc, seed + 2, amp=0.1, color=WOOD_D))
            o.append(blob([(sp[0] + sx * 126 * sc, sp[1] - 46 * sc), (sp[0] + sx * 150 * sc, sp[1] - 52 * sc), (sp[0] + sx * 136 * sc, sp[1] - 30 * sc)],
                          seed + 3, STONE, 0.2, outline=INK, w=2 * sc))
            o.append(_canid(F(250), gy, sc, seed + 4, t, f=sx, kind="dog", pose_="run", mouth="open", wag=1.0, floppy=False))
            o.append(_dirt(F(-60), gy - 6 * sc, sc, seed + 5, t))
        elif name == "guarddog":
            _lie(A, base, k, sc, sx, eyes="closed", mouth="o")
            p = None
            o.append(_zzz(W(-150, -100)[0], gy - 120 * sc, sc, seed + 2, t))
            o.append(_canid(F(260), gy, sc * 1.1, seed + 3, t, f=f, kind="dog", pose_="sit", eyes="open", floppy=False, wag=0.2))
            o.append(_moon(F(420), max(gy - 520 * sc, 90 * sc), sc, seed + 4, t))
        elif name == "dogbark":
            p = stand(-10, -6)
            reach(p, 1, 80, -300, lean=-10)
            reach(p, -1, -30, -200, lean=-10)
            face(eyes="wide", mouth="o", brow=24)
            A["dy"] = -10 * abs(math.sin(min(t, 0.6) * 5)) * sc
            dx_ = F(250)
            pre.append(_canid(dx_, gy, sc * 1.1, seed + 3, t, f=sx, kind="dog", pose_="stand", eyes="angry", mouth="open" if (t % 0.5) < 0.3 else "teeth",
                              floppy=False, wag=0.0))
            if (t % 0.5) < 0.3:
                o.append(text(dx_ + sx * 140 * sc, gy - 200 * sc, "WOOF!", int(34 * sc), RED))
            hx, hy = W(84, -306)
            o.append(ink([(hx, hy + 40 * sc), (hx + sx * 20 * sc, hy - 70 * sc)], 10 * sc, seed + 4, amp=0.2, color=WOOD_D))
        elif name == "sleddog":
            ph = t * 8
            u = t * 30
            p = pose(ll=24 * math.sin(ph), rl=-24 * math.sin(ph), lean=18, head=0)
            reach(p, 1, 90, -170, lean=18)
            reach(p, -1, 70, -170, lean=18)
            face(eyes="squint", mouth="grin", brow=-6)
            o.append(_sled(F(170), gy, sc, seed + 2))
            for j, dx in enumerate((340, 470)):
                o.append(_canid(F(dx), gy, sc * 0.85, seed + 3 + j, t + j * 0.3, f=sx, kind="grey" if j else "white", pose_="run", mouth="tongue", floppy=False))
                o.append(ink([(F(250 + 130 * j), gy - 60 * sc), (F(dx - 40), gy - 70 * sc)], 2.5 * sc, seed + 8 + j, amp=0.1))
            o.append(_snowfall(DW, DH, sc, seed + 20, t, n=18))
            o.append(_puffs(F(-40), gy - 20 * sc, sc * 0.6, seed + 21, t, dirn=-sx, n=3, op=0.6))
        elif name == "dogbones":
            p = stand(0, 8)
            reach(p, 1, 90, -230, lean=0)
            face(eyes="closed", mouth="smile", brow=-6)
            dx_ = F(260)
            for j in range(4):
                pre.append(_bone((dx_ - 40 * sc + j * 20 * sc, gy - 6 * sc - (j % 2) * 10 * sc), (dx_ + 10 * sc + j * 20 * sc, gy - 14 * sc), sc * 0.5, seed + 10 + j))
            pre.append(_canid(dx_ + f * 30 * sc, gy, sc, seed + 3, t, f=f, kind="dog", pose_="eat", eyes="closed", wag=1.0))
            o.append(_tick(W(110, -300)[0], gy - 330 * sc, sc, seed + 4))
        else:  # dogbush
            p = stand(-6, -4)
            reach(p, 1, 26, -296, lean=-6)
            reach(p, -1, -10, -300, lean=-6)
            face(eyes="squint", mouth="wavy", brow=20)
            bxx = F(330)
            pre.append(_bush(bxx + sx * 40 * sc, gy, sc * 0.9, seed + 3))
            o.append(_canid(bxx - sx * 70 * sc, gy, sc, seed + 2, t, f=sx, kind="dog", pose_="eat", eyes="closed", wag=1.4))
            o.append(_bush(bxx + sx * 70 * sc, gy, sc * 0.6, seed + 4))
            for j in range(3):
                v = (t * 1.2 + j / 3) % 1.0
                xx = bxx + (j - 1) * 50 * sc
                o.append(ink([(xx, gy - 140 * sc - 60 * v * sc), (xx + 10 * sc, gy - 160 * sc - 60 * v * sc), (xx, gy - 180 * sc - 60 * v * sc)], 3 * sc, seed + 6 + j,
                             amp=0.3, color="#7a9a3a", opacity=1 - v))
        if p is not None:
            A["pose"] = mix_pose(base, p, k)

    # ============================================================ graves (the archaeologist kneels at the pit)
    elif name in ("dig_grave3", "dig_handpuppy", "dig_fox", "dig_cat", "gravetogether", "petgraves", "collars", "puppycard", "catcard"):
        brush = math.sin(t * 12)
        if name in ("puppycard", "catcard", "collars"):
            p = stand(0, 8)
            reach(p, 1, 110, -260 + 6 * math.sin(t * 3), lean=0)
            face(eyes="wide", mouth="o", brow=14, gaze=(3, -1))
        else:
            p = kneel(30, 24)
            reach(p, 1, 110 + 12 * brush, -100, lean=30)
            reach(p, -1, 80, -110, lean=30)
            face(eyes="open", mouth="o" if name != "gravetogether" else "smile", brow=10, gaze=(3, 3))
        A["pose"] = mix_pose(base, p, k)
        if name not in ("puppycard", "catcard", "collars"):
            A["dx"] = -sx * 170 * sc
        gx = F(110)
        if name in ("dig_grave3", "dig_handpuppy", "dig_fox", "dig_cat", "gravetogether"):
            pre.append(blob(circle_pts(gx, gy + 10 * sc, 250 * sc, 22, ry=74 * sc), seed + 2, "#9a7150", 0.6, outline=INK, w=3 * sc))
            if name == "dig_grave3":
                pre.append(_human_skel(gx, gy - 36 * sc, sc * 0.62, seed + 3, f=-sx))
                pre.append(_human_skel(gx + sx * 10 * sc, gy - 2 * sc, sc * 0.58, seed + 4, f=-sx))
                pre.append(_animal_skel(gx - sx * 10 * sc, gy + 40 * sc, sc * 1.0, seed + 5, f=-sx, kind="puppy"))
            elif name == "dig_handpuppy":
                px_, py_ = gx - sx * 20 * sc, gy + 40 * sc
                pre.append(_animal_skel(px_, py_, sc * 1.0, seed + 5, f=sx, kind="puppy"))
                pre.append(_human_skel(gx, gy - 24 * sc, sc * 0.62, seed + 3, f=-sx, hand=(px_ + sx * 20 * sc, py_ - 16 * sc)))
                if t > 2.5:
                    o.append(_glow(px_ + sx * 20 * sc, py_ - 16 * sc, 70 * sc, 0.35 + 0.1 * math.sin(t * 4), "#ffe9a8"))
                    o.append(_hearts(px_, gy - 90 * sc, sc * 0.8, seed + 6, t, 3))
            elif name in ("dig_fox", "gravetogether"):
                pre.append(_human_skel(gx, gy - 24 * sc, sc * 0.62, seed + 3, f=-sx))
                pre.append(_animal_skel(gx, gy + 40 * sc, sc * 1.1, seed + 5, f=-sx, kind="fox"))
                if name == "gravetogether":
                    o.append(_hearts(gx, gy - 140 * sc, sc, seed + 6, t, 3))
                    o.append(_glow(gx, gy, 230 * sc, 0.2 + 0.06 * math.sin(t * 3), "#ffe9a8"))
            else:
                pre.append(_human_skel(gx, gy - 24 * sc, sc * 0.62, seed + 3, f=-sx))
                pre.append(_animal_skel(gx + sx * 40 * sc, gy + 40 * sc, sc * 1.1, seed + 5, f=sx, kind="cat"))
                if t > 2.2:
                    o.append(_glow(gx + sx * 40 * sc, gy + 40 * sc, 90 * sc, 0.35 + 0.1 * math.sin(t * 4), "#ffe9a8"))
                    o.append('<g opacity="0.7">' + _kitty(gx + sx * 40 * sc, gy - 60 * sc, sc * 0.8, seed + 8, t, f=sx, eyes="closed") + '</g>')
            o.append(_dirt(F(-60), gy - 6 * sc, sc, seed + 7, t))
        elif name == "petgraves":
            for j, kd in enumerate(("cat", "dog", "cat")):
                xx = F(-30 + 150 * j)
                pre.append(_pit(xx, gy, sc, seed + 10 + j, w=70))
                pre.append(_animal_skel(xx, gy - 2 * sc, sc * 0.5, seed + 20 + j, f=-sx, kind=kd))
                if kd == "cat" and t > 0.6 + 0.5 * j:
                    o.append(blob(circle_pts(xx + sx * 26 * sc, gy - 10 * sc, 9 * sc, 10), seed + 30 + j, "none", 0.1, outline="#6a6a72", w=3 * sc))
            o.append(_dirt(F(150), gy - 6 * sc, sc, seed + 7, t))
        elif name == "collars":
            fns = (lambda x, y, s: _kitty(x, y + 50 * s, s * 0.8, 3, t, f=1, col="#9a9aa2", dark=INK) + blob(circle_pts(x + 8 * s, y - 2 * s, 14 * s, 10, ry=5 * s), 4, "none", 0.1, outline="#5a5a62", w=3 * s),
                   lambda x, y, s: _canid(x - 10 * s, y + 46 * s, s * 0.5, 5, t, f=1, kind="dog", pose_="sit"),
                   lambda x, y, s: _monkey(x, y, s))
            for j, fn in enumerate(fns):
                if t > 0.2 + 0.5 * j:
                    xx = min(F(160 + 160 * j), DW - 80 * sc - (2 - j) * 160 * sc) if sx > 0 else F(160 + 160 * j)
                    o.append(_icon_card(xx, max(gy - 470 * sc, 100 * sc + 20), sc, seed + 10 * j, fn))
            hx, hy = W(110, -260)
            o.append(blob(circle_pts(hx, hy, 22 * sc, 12), seed + 40, "none", 0.1, outline="#5a5a62", w=6 * sc))
        else:
            bx, by = card_xy(330, -360, 130)
            kd = "puppy" if name == "puppycard" else "cat"
            inner = (_canid(bx - 10 * sc, by + 96 * sc, sc * 0.8, seed + 3, t, f=1, kind="puppy", pose_="sit", eyes="big", mouth="tongue")
                     if kd == "puppy" else _kitty(bx, by + 96 * sc, sc * 0.95, seed + 3, t, f=1))
            inner += text(bx, by - 84 * sc, "7 MONTHS" if kd == "puppy" else "8 MONTHS", int(28 * sc), INK)
            o.append(_card(bx, by, 130, sc, seed + 2, inner))

    # ============================================================ the sick puppy, cared for
    elif name in ("puppycare", "puppynojob", "puppyhug", "puppyproud"):
        if name == "puppycare":
            p = kneel(30, 26)
            reach(p, 1, 120 + 14 * math.sin(t * 3), -110, lean=30)
            reach(p, -1, 70, -120, lean=30)
            face(eyes="open", mouth="flat", brow=14, gaze=(3, 4))
            pre.append(_fur(F(150), F(420), gy, sc, seed + 2))
            pre.append(_canid(F(290), gy - 14 * sc, sc * 0.85, seed + 3, t, f=f, kind="puppy", pose_="lie", eyes="closed", wag=0.0))
            o.append(_bowl(F(440), gy - 14 * sc, sc * 0.9, seed + 4, fill="#6fb3d6"))
            o.append(_hearts(F(290), gy - 160 * sc, sc * 0.6, seed + 5, t, 1))
        elif name == "puppynojob":
            p = stand(10, 20)
            reach(p, 1, 30, -170, lean=10)
            face(eyes="open", mouth="frown", brow=16, gaze=(3, 4))
            pre.append(_fur(F(150), F(400), gy, sc, seed + 2))
            pre.append(_canid(F(270), gy - 14 * sc, sc * 0.8, seed + 3, t, f=f, kind="puppy", pose_="lie", eyes="closed", wag=0.0))
            for j, fn in enumerate((_ic_spear, _ic_house, _ic_sled)):
                if t > 0.2 + 0.5 * j:
                    xx = min(F(160 + 160 * j), DW - 80 * sc - (2 - j) * 160 * sc) if sx > 0 else F(160 + 160 * j)
                    o.append(_icon_card(xx, max(gy - 470 * sc, 100 * sc + 20), sc, seed + 10 * j, fn, crossed=t > 0.5 + 0.5 * j))
        elif name == "puppyhug":
            p = stand(-4, 10)
            reach(p, 1, 40, -210, lean=-4)
            reach(p, -1, 20, -216, lean=-4)
            face(eyes="closed", mouth="smile", brow=-8)
            hx, hy = W(30, -168)
            o.append(_canid(hx, hy, sc * 0.6, seed + 8, t, f=sx, kind="puppy", pose_="lie", eyes="closed", wag=0.8))
            o.append(_hearts(hx, hy - 150 * sc, sc * 0.8, seed + 9, t, 3))
        else:
            p = stand(-12, -12)
            reach(p, 1, 30, -400, lean=-12)
            reach(p, -1, -10, -396, lean=-12)
            face(eyes="closed", mouth="grin", brow=-10)
            hx, hy = W(12, -400)
            o.append(_canid(hx, hy, sc * 0.6, seed + 8, t, f=sx, kind="puppy", pose_="stand", eyes="big", mouth="tongue", wag=1.0))
            o.append(_spark(hx + 80 * sc, hy - 80 * sc, sc, seed + 9, t))
            o.append(_spark(hx - 90 * sc, hy - 40 * sc, sc * 0.7, seed + 10, t + 0.5))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ carrying the man and the fox to a new grave
    elif name in ("carrybones", "carryfox"):
        ph = t * 5
        p = pose(ll=18 * math.sin(ph), rl=-18 * math.sin(ph), lean=8, head=4)
        reach(p, 1, 60, -200, lean=8)
        reach(p, -1, 40, -204, lean=8)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = sx * (60 * t - 100) * sc
        A["dy"] = -3 * abs(math.sin(ph)) * sc
        face(eyes="open", mouth="flat", brow=10)
        hx, hy = W(56, -200)
        hx += A["dx"]
        o.append(_bone((hx - 50 * sc, hy), (hx + 50 * sc, hy - 6 * sc), sc * 0.9, seed + 2))
        o.append(_bone((hx - 46 * sc, hy + 14 * sc), (hx + 48 * sc, hy + 8 * sc), sc * 0.8, seed + 3))
        o.append(_skull(hx + sx * 40 * sc, hy - 30 * sc, sc * 0.4, seed + 4))
        if name == "carryfox":
            o.append(_animal_skel(hx - sx * 10 * sc, hy - 50 * sc, sc * 1.0, seed + 5, f=sx, kind="fox"))
            o.append(_hearts(hx, hy - 130 * sc, sc * 0.6, seed + 6, t, 1))
        o.append(_dirt(cx + A["dx"] - sx * 40 * sc, gy - 4 * sc, sc * 0.6, seed + 7, t))

    # ============================================================ cats
    elif name in ("catignore", "graindump", "miceandcat", "catcatch", "catmillet", "catsteal", "catscratch", "catpurr", "catboat"):
        if name == "catignore":
            p = stand(-4, -6)
            reach(p, 1, 20, -290, lean=-4)
            reach(p, -1, 70, -260 + 20 * math.sin(t * 6), lean=-4)
            face(eyes="open", mouth="o", brow=10)
            pre.append(_kitty(F(250), gy, sc * 1.1, seed + 2, t, f=sx, eyes="closed"))
            o.append(_speech(W(60, -350)[0], gy - 420 * sc, sc * 0.7, seed + 3, "?" if (t % 1.6) > 0.8 else "!"))
            o.append(_meatleg(F(170), gy - 12 * sc, sc * 0.6, seed + 4, rot=0, k=0.8))
        elif name == "graindump":
            p = stand(10, 14)
            reach(p, 1, 110, -230, lean=10)
            reach(p, -1, 90, -250, lean=10)
            face(eyes="open", mouth="smile", brow=-2, gaze=(3, 3))
            jx = F(220)
            pre.append(_jar(jx, gy, sc * 1.3, seed + 2))
            bx, by = W(110, -250)
            o.append(blob(circle_pts(bx, by, 40 * sc, 12, ry=22 * sc), seed + 3, "#b8894a", 0.3, outline=INK, w=2.5 * sc))
            for j in range(10):
                v = (t * 1.5 + j / 10) % 1.0
                o.append(_c(bx + sx * (10 + 10 * v) * sc + (j % 3 - 1) * 4 * sc, by + 20 * sc + (gy - 130 * sc - by - 20 * sc) * v, 3.5 * sc, "#e9c46a", 1.0))
        elif name == "miceandcat":
            p = stand(-12, -10)
            reach(p, 1, 40, -330, lean=-12)
            reach(p, -1, -30, -330, lean=-12)
            face(eyes="wide", mouth="o", brow=24)
            A["dy"] = -12 * abs(math.sin(t * 9)) * sc
            jx = F(180)
            pre.append(_jar(jx, gy, sc * 1.3, seed + 2))
            for j in range(4):
                v = ((t * 0.5 + j / 4) % 1.0)
                mx = jx + sx * (40 + 360 * v) * sc
                o.append(_mouse(mx, gy, sc * 0.9, seed + 10 + j, t + j, f=sx))
            if t > 1.4:
                u = _clamp((t - 1.4) / 1.5, 0, 1)
                o.append(_kitty(F(640 - 260 * u), gy, sc * 1.1, seed + 20, t, f=f, pose_="walk" if u < 1 else "pounce", eyes="open"))
        elif name == "catcatch":
            p = stand(-6, -4)
            reach(p, 1, 60, -330, lean=-6)
            face(eyes="closed", mouth="grin", brow=-8)
            cxx = F(250)
            pre.append(_kitty(cxx, gy, sc * 1.2, seed + 2, t, f=f, eyes="closed"))
            hx, hy = cxx + f * 18 * sc, gy - 104 * sc
            o.append(_mouse(hx + f * 10 * sc, hy + 40 * sc, sc * 0.7, seed + 3, 0.0, f=f, run=False))
            o.append(_hearts(cxx, gy - 220 * sc, sc * 0.7, seed + 4, t, 2))
            o.append(_tick(W(70, -360)[0], gy - 390 * sc, sc, seed + 5))
        elif name == "catmillet":
            p = stand(0, 10)
            reach(p, 1, 90, -230, lean=0)
            face(eyes="open", mouth="o", brow=10, gaze=(3, 2))
            for j in range(4):
                xx = F(380 + 40 * j)
                pre.append(ink([(xx, gy), (xx + 6 * sc, gy - 150 * sc)], 4 * sc, seed + 10 + j, amp=0.3, color="#b8a04a"))
                pre.append(blob(circle_pts(xx + 8 * sc, gy - 170 * sc, 12 * sc, 10, ry=26 * sc), seed + 20 + j, "#e9c46a", 0.4, outline=INK, w=2 * sc))
            u = (t * 0.5) % 1.0
            o.append(_mouse(F(330), gy, sc, seed + 30, t, f=sx, run=False))
            o.append(_kitty(F(170 + 110 * min(1.0, u * 1.6)), gy, sc * 1.1, seed + 31, t, f=sx, pose_="pounce" if u > 0.4 else "walk"))
        elif name == "catsteal":
            p = stand(0, 6)
            reach(p, 1, 40, -150, lean=0)
            reach(p, -1, -40, -150, lean=0)
            face(eyes="squint", mouth="frown", brow=-18, gaze=(3, 0))
            jx = F(260)
            pre.append(_jar(jx, gy, sc * 1.3, seed + 2))
            top = gy - 125 * sc
            o.append(_bowl(jx + sx * 10 * sc, top, sc * 0.8, seed + 3, fill="#e9c46a"))
            o.append(_kitty(jx - sx * 30 * sc, top, sc * 0.9, seed + 4, t, f=sx, eyes="closed"))
        elif name == "catscratch":
            p = stand(-14, -10)
            reach(p, 1, 120, -250, lean=-14)
            reach(p, -1, 100, -260, lean=-14)
            face(eyes="squint", mouth="o", brow=24)
            hx, hy = W(126, -230)
            o.append(_kitty(hx, hy, sc * 0.8, seed + 2, t, f=-sx, pose_="hiss", eyes="angry"))
            fx, fy = W(0, -300)
            for j in range(3):
                o.append(ink([(fx - 18 * sc + j * 10 * sc, fy - 14 * sc), (fx - 6 * sc + j * 10 * sc, fy + 16 * sc)], 2.5 * sc, seed + 5 + j, amp=0.1, color=RED))
            o.append(_stars(fx, fy - 70 * sc, sc * 0.7, seed + 9, t, n=3))
        elif name == "catpurr":
            p = sitd(4, 12)
            reach(p, 1, 70, -140, lean=4)
            reach(p, -1, 50, -146, lean=4)
            face(eyes="closed", mouth="smile", brow=-8)
            lx, ly = W(70, -110, A["dy"])
            o.append(_kitty(lx, ly, sc * 0.8, seed + 2, t, f=sx, pose_="curl"))
            o.append(_zzz(lx + 30 * sc, ly - 60 * sc, sc * 0.8, seed + 3, t))
            o.append(_hearts(lx, ly - 140 * sc, sc * 0.6, seed + 4, t, 2))
        else:  # catboat
            u = _clamp(t / 3.0, 0, 1)
            p = sitd(4, 8)
            reach(p, 1, 70, -150, lean=4)
            A["dy"] = 110 * sc * k
            A["dx"] = sx * (200 * u - 160) * sc
            face(eyes="open", mouth="flat", brow=10, gaze=(3, 0))
            o.append(_water(0, DW, gy - 40 * sc, sc * 1.6, seed + 2, t))
            ix = min(max(cx + sx * 330 * sc, 160 * sc), DW - 160 * sc)
            pre.append(_island(ix, gy - 50 * sc, sc, seed + 3))
            pre.append(_sail(cx + A["dx"], gy - 10 * sc, sc * 2.0, seed + 4, f=sx))
            o.append(_hull(cx + A["dx"], gy - 10 * sc, sc * 2.0, seed + 4))
            o.append(_kitty(cx + A["dx"] + sx * 90 * sc, gy - 50 * sc, sc * 0.7, seed + 5, t, f=sx, pose_="hiss", eyes="angry"))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ Egypt
    elif name in ("bastet", "eyebrowshave", "bodyshave", "catfire", "catmummies", "petdog", "dognames", "uselessdog"):
        if name == "bastet":
            p = stand(40, 30)
            reach(p, 1, 60, -200, lean=40)
            reach(p, -1, 50, -206, lean=40)
            face(eyes="closed", mouth="smile", brow=-4)
            pre.append(_bastet(F(330), gy, sc, seed + 2))
            o.append(_spark(F(330) + 80 * sc, gy - 330 * sc, sc, seed + 3, t))
        elif name in ("eyebrowshave", "bodyshave"):
            p = stand(4, 6)
            reach(p, 1, 20, -330 + 6 * math.sin(t * 10), lean=4)
            face(eyes="closed", mouth="frown", brow=20)
            hx, hy = W(24, -330)
            if name == "bodyshave" or t > 1.6:
                o.append(_razor(hx + sx * 22 * sc, hy + (4 if name == "eyebrowshave" else -30) * sc, sc * 1.4, seed + 2))
            for j in range(4 if (name == "bodyshave" or t > 1.6) else 0):
                v = (t * 1.3 + j / 4) % 1.0
                o.append(ink([(hx - 10 * sc + j * 6 * sc, hy + 70 * v * sc), (hx - 4 * sc + j * 6 * sc, hy + 70 * v * sc + 6 * sc)], 2 * sc, seed + 3 + j, amp=0.1,
                             opacity=1 - v))
            o.append(_drops(W(0, -300)[0], gy - 290 * sc, sc * 0.6, seed + 8, t * 2))
            gx, gyy = F(300), gy - 380 * sc
            if name == "eyebrowshave":
                o.append('<g opacity="0.75">' + _kitty(gx, gyy + 80 * sc, sc * 1.3, seed + 9, t, f=f, eyes="closed") + '</g>')
            else:
                o.append('<g opacity="0.6">' + _canid(gx, gyy + 60 * sc, sc * 0.7, seed + 9, t, f=f, kind="black", pose_="sit", eyes="closed", floppy=False) + '</g>')
                bx, by = card_xy(330, -170, 80)
                bald = (_c(bx - 42 * sc, by, 10 * sc, "#c98a5a", 1.0, INK, 2.5 * sc) + _c(bx + 42 * sc, by, 10 * sc, "#c98a5a", 1.0, INK, 2.5 * sc)
                        + _c(bx, by, 44 * sc, "#c98a5a", 1.0, INK, 3 * sc) + _c(bx - 14 * sc, by - 24 * sc, 9 * sc, "#ffffff", 0.9)
                        + _c(bx - 14 * sc, by + 2 * sc, 4 * sc, INK) + _c(bx + 14 * sc, by + 2 * sc, 4 * sc, INK)
                        + ink([(bx - 12 * sc, by + 20 * sc), (bx, by + 16 * sc), (bx + 12 * sc, by + 20 * sc)], 2.5 * sc, seed + 12, amp=0.1)
                        + _razor(bx + 50 * sc, by - 60 * sc, sc, seed + 14))
                o.append(_card(bx, by, 80, sc, seed + 11, bald + _spark(bx + 40 * sc, by - 50 * sc, sc * 0.6, seed + 13, t)))
            o.append(blob(circle_pts(gx, gyy - 20 * sc, 26 * sc, 12, ry=7 * sc), seed + 10, "none", 0.1, outline=GOLD, w=3 * sc))
        elif name == "catfire":
            ph = t * 8
            p = pose(ll=26 * math.sin(ph), rl=-26 * math.sin(ph), lean=14, head=-4)
            reach(p, 1, 60, -210, lean=14)
            reach(p, -1, 40, -214, lean=14)
            face(eyes="wide", mouth="o", brow=24)
            A["dx"] = sx * (80 * _clamp(t / 3, 0, 1) - 60) * sc
            hx, hy = W(50, -170)
            o.append(_kitty(hx + A["dx"], hy, sc * 0.7, seed + 2, t, f=sx, eyes="open"))
            for j in range(3):
                fx = F(-260 + 70 * j)
                pre.append(_ic_fire(fx, gy - 60 * sc - 10 * math.sin(t * 6 + j) * sc, sc * 1.6))
            o.append(_puffs(F(-200), gy - 200 * sc, sc, seed + 5, t, dirn=sx, col="#8a8a92", n=3))
        elif name == "catmummies":
            p = stand(-4, 0)
            reach(p, 1, 110, -250, lean=-4)
            face(eyes="open", mouth="smile", brow=-2)
            for j in range(8):
                xx = F(150 + 60 * j)
                if 30 * sc < xx < DW - 30 * sc and t > 0.1 * j:
                    pre.append(_catmummy(xx, gy - (j % 2) * 30 * sc, sc * (0.9 if j % 2 else 1.0), seed + 10 + j))
        elif name == "petdog":
            p = stand(12, 16)
            reach(p, 1, 90, -170 + 8 * math.sin(t * 5), lean=12)
            face(eyes="closed", mouth="smile", brow=-6)
            pre.append(_canid(F(170), gy, sc * 1.1, seed + 2, t, f=f, kind="white" if bg != "ad_meadow_green" else "dog", pose_="sit", floppy=False,
                              collar="#d9474a", eyes="closed", mouth="tongue", wag=1.0))
            o.append(_hearts(F(170), gy - 260 * sc, sc * 0.7, seed + 3, t, 2))
        elif name == "dognames":
            p = stand(0, 4)
            reach(p, 1, 110, -320, lean=0)
            face(eyes="open", mouth="o" if (t % 1.2) < 0.6 else "smile", brow=10)
            pre.append(_canid(F(150), gy, sc * 1.0, seed + 2, t, f=f, kind="white", pose_="sit", floppy=False, collar="#3d6bb0", wag=1.0, mouth="tongue"))
            for j, nm in enumerate(("BRAVE ONE", "RELIABLE", "GOOD HERDSMAN")):
                if t > 0.3 + 0.6 * j:
                    yy = max(gy - (470 - j * 90) * sc, 60 * sc + 20 + j * 90 * sc)
                    o.append(_tag(F(380), yy, sc, seed + 10 + j, nm))
        else:  # uselessdog
            p = stand(0, 6)
            reach(p, 1, 70, -250, lean=0)
            reach(p, -1, -70, -250, lean=0)
            face(eyes="squint", mouth="smile", brow=10)
            dx_ = F(250)
            pre.append(_canid(dx_, gy, sc * 1.1, seed + 2, t, f=f, kind="white", pose_="lie", eyes="closed", floppy=False, wag=0.0))
            o.append(_zzz(dx_ + 40 * sc, gy - 100 * sc, sc, seed + 3, t))
            o.append(_tag(dx_, gy - 300 * sc, sc * 1.2, seed + 4, "USELESS", col="#ffd6d6"))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ the Nile and the cat mummies' last trip
    elif name in ("catcrime", "mummyship", "fertilizer"):
        if name == "catcrime":
            p = stand(-14, -8)
            reach(p, 1, 60, -330, lean=-14)
            reach(p, -1, -50, -330, lean=-14)
            face(eyes="wide", mouth="o", brow=26)
            A["dx"] = 2 * math.sin(t * 25) * sc
            o.append('<g opacity="0.7">' + _kitty(F(160), gy - 120 * sc - 30 * _clamp(t / 2, 0, 1) * sc, sc * 0.8, seed + 2, t, f=f, eyes="closed") + '</g>')
            o.append(blob(circle_pts(F(160), gy - 250 * sc - 30 * _clamp(t / 2, 0, 1) * sc, 22 * sc, 12, ry=6 * sc), seed + 3, "none", 0.1, outline=GOLD, w=3 * sc))
            for j in range(5):
                xx = F(-200 - 80 * j)
                if 20 * sc < xx < DW - 20 * sc:
                    hop = 8 * abs(math.sin(t * 7 + j)) * sc
                    pre.append((_man_icon if j % 2 else _woman_icon)(xx, gy - 84 * sc - hop, sc * 2.4))
                    pre.append(ink([(xx + 20 * sc, gy - 130 * sc - hop), (xx + 30 * sc, gy - 180 * sc - hop)], 6 * sc, seed + 20 + j, amp=0.2, color=INK))
            o.append(_speech(F(-300), gy - 300 * sc, sc * 0.8, seed + 30, "!"))
        elif name == "mummyship":
            p = stand(-4, -4)
            reach(p, 1, 120, -320, lean=-4)
            face(eyes="wide", mouth="o", brow=16, gaze=(3, -2))
            u = _clamp(t / 6.0, 0, 1)
            ry_ = DH * 0.655
            shx = cx + sx * (230 + 160 * u) * sc
            pre.append(_ship(shx, ry_, sc * 0.8, seed + 2, t))
            o.append(_sack(F(220), gy, sc * 1.1, seed + 3, label=True))
            o.append(_catmummy(F(320), gy, sc * 0.8, seed + 4))
        else:
            p = stand(10, 10)
            reach(p, 1, 100, -230, lean=10)
            reach(p, -1, 30, -200, lean=10)
            face(eyes="closed", mouth="smile", brow=-4)
            o.append(_sack(W(10, -60)[0], gy, sc * 0.9, seed + 2, label=True))
            hx, hy = W(104, -236)
            for j in range(8):
                v = (t * 1.1 + j / 8) % 1.0
                o.append(_c(hx + sx * (30 + 260 * v) * sc, hy + (gy - hy) * v * v, (4 + 3 * (j % 2)) * sc, "#a8916a", 1 - 0.5 * v))
            for j in range(5):
                g = _clamp((t - 0.4 * j) / 1.2, 0, 1)
                if g > 0:
                    o.append(_sprout(F(200 + 70 * j), gy, sc, seed + 10 + j, g=g))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ the king's guard dog
    elif name in ("dogfuneral", "dogtombking"):
        p = stand(4, 12)
        reach(p, 1, 110, -250, lean=4)
        face(eyes="closed", mouth="frown", brow=14)
        if name == "dogfuneral":
            pre.append(_dogcoffin(F(240), gy, sc, seed + 2))
            pre.append(_incense(F(400), gy, sc, seed + 3, t))
            pre.append(_linen(F(110), gy, sc, seed + 4))
        else:
            face(eyes="open", mouth="smile", brow=-4)
            pre.append(_mastaba(F(310), gy, sc, seed + 5))
            o.append(_spark(F(310), gy - 220 * sc, sc, seed + 6, t))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ Greece and Rome
    elif name in ("dogcity", "cavecanem", "dogtomb", "pearltomb", "silentstone", "lapdog", "eelpond", "eelcry", "sparrow", "sparrowsad"):
        if name == "dogcity":
            p = stand(-6, -4)
            reach(p, 1, 110, -320, lean=-6)
            face(eyes="open", mouth="grin", brow=-8)
            hx, hy = W(0, -340)
            o.append(_laurel(hx, hy - 10 * sc, sc * 1.1, seed + 2))
            pre.append(_city(F(360), gy - 20 * sc, sc * 0.9, seed + 3))
            pre.append(_canid(F(150), gy, sc, seed + 4, t, f=f, kind="white", pose_="sit", floppy=False, collar=GOLD, wag=1.0, mouth="tongue"))
        elif name == "cavecanem":
            p = stand(0, 2)
            reach(p, 1, 110, -300, lean=0)
            face(eyes="open", mouth="o" if (t % 1.2) < 0.6 else "flat", brow=12)
            sx_, sy_ = F(330), gy - 300 * sc
            pre.append(rect(sx_ - 170 * sc, sy_ - 130 * sc, sx_ + 170 * sc, sy_ + 130 * sc, seed + 2, "#f1e6cf", INK, 4 * sc, 0.3))
            pre.append(rect(sx_ - 156 * sc, sy_ - 116 * sc, sx_ + 156 * sc, sy_ + 116 * sc, seed + 3, "none", "#8a5a3a", 3 * sc, 0.3))
            pre.append(_canid(sx_, sy_ + 50 * sc, sc * 0.9, seed + 4, t, f=1, kind="black", pose_="shove", eyes="angry", mouth="teeth", floppy=False, wag=0.0,
                              collar=RED))
            o.append(text(sx_, sy_ + 100 * sc, "CAVE CANEM", int(30 * sc), INK))
        elif name in ("dogtomb", "pearltomb", "silentstone"):
            tx = F(240)
            pre.append(_tombstone(tx, gy, sc * 1.1, seed + 2))
            if name == "dogtomb":
                p = kneel(20, 14)
                reach(p, 1, 110 + 8 * math.sin(t * 12), -200, lean=20)
                face(eyes="open", mouth="smile", brow=6, gaze=(3, 0))
                o.append(_dog_relief(tx, gy - 100 * sc, sc * 1.1, seed + 3))
                for j in range(int(_clamp(t / 0.6, 0, 4))):
                    o.append(ink([(tx - 50 * sc, gy - (60 - j * 0) * sc - j * 0 * sc + 0 * sc - 36 * sc + j * 12 * sc), (tx + 50 * sc, gy - 96 * sc + j * 12 * sc)],
                                 2 * sc, seed + 10 + j, amp=0.4, color="#8a8478"))
            else:
                p = stand(6, 16)
                reach(p, 1, 40, -170, lean=6)
                reach(p, -1, 10, -176, lean=6)
                face(eyes="closed" if name == "pearltomb" else "open", mouth="frown", brow=18, gaze=(3, 3))
                o.append(_pearl(tx, gy - 130 * sc, sc * 1.2, seed + 3))
                o.append(text(tx, gy - 70 * sc, "MARGARITA", int(22 * sc), "#6a6458"))
                if name == "silentstone":
                    bx, by = tx + sx * 60 * sc, gy - 300 * sc
                    op = 1 - _clamp(t / 2.0, 0, 1)
                    o.append('<g opacity="%.2f">' % max(0.15, op) + _speech(bx, by, sc * 0.9, seed + 4, "!") + '</g>')
                    o.append('<g opacity="0.8">' + _canid(tx, gy - 210 * sc, sc * 0.6, seed + 5, t, f=1, kind="white", pose_="sit", eyes="closed") + '</g>')
                    o.append(_drops(W(10, -300)[0], gy - 290 * sc, sc * 0.6, seed + 6, t * 2))
                else:
                    for j in range(3):
                        o.append(_c(tx - 60 * sc + j * 60 * sc, gy - 10 * sc, 9 * sc, ("#e3667a", "#f0c14a", "#8c6bd6")[j], 1.0, INK, 1.5 * sc))
        elif name == "lapdog":
            p = stand(-4, 6)
            reach(p, 1, 40, -210, lean=-4)
            reach(p, -1, 20, -216, lean=-4)
            face(eyes="closed", mouth="smile", brow=-6)
            hx, hy = W(30, -176)
            o.append(_canid(hx, hy, sc * 0.45, seed + 2, t, f=sx, kind="white", pose_="lie", eyes="open", collar=RED, wag=1.0))
            o.append(_spark(hx + 60 * sc, hy - 70 * sc, sc * 0.6, seed + 3, t))
        elif name in ("eelpond", "eelcry"):
            bx_ = F(260)
            pre.append(_basin(bx_, gy, sc, seed + 2, t))
            if name == "eelpond":
                p = stand(14, 18)
                reach(p, 1, 80, -250, lean=14)
                reach(p, -1, 60, -256, lean=14)
                face(eyes="closed", mouth="grin", brow=-8)
                o.append(_eel(bx_, gy - 40 * sc, sc, seed + 3, t, f=f, earrings=True))
                o.append(_hearts(bx_, gy - 260 * sc, sc * 0.7, seed + 4, t, 2))
            else:
                p = stand(10, 20)
                reach(p, 1, 20, -300, lean=10)
                reach(p, -1, -10, -300, lean=10)
                face(eyes="closed", mouth="wavy", brow=26)
                A["dx"] = 1.5 * math.sin(t * 20) * sc
                o.append(_eel(bx_, gy - 40 * sc, sc * 0.9, seed + 3, 0.0, f=f, halo=True, eyes="x"))
                fx, fy = W(0, -300)
                for d in (-1, 1):
                    for j in range(2):
                        v = (t * 2 + j * 0.5) % 1.0
                        o.append(_c(fx + d * (20 + 30 * v) * sc, fy + 20 * sc + 40 * v * sc, 6 * sc, WATER, 1 - v))
                o.append(_cloud(fx, gy - 520 * sc, sc * 0.6, seed + 6, t))
        else:  # sparrow, sparrowsad
            if name == "sparrow":
                p = stand(-2, 0)
                reach(p, 1, 80, -250, lean=-2)
                reach(p, -1, 20, -190, lean=-2)
                face(eyes="open", mouth="smile", brow=-6, gaze=(3, 0))
                hx, hy = W(84, -256)
                o.append(_sparrow(hx, hy, sc * 1.1, seed + 2, t, f=-sx))
                o.append(_hearts(hx, hy - 90 * sc, sc * 0.6, seed + 3, t, 2))
            else:
                p = kneel(24, 24)
                reach(p, 1, 100, -150, lean=24)
                face(eyes="closed", mouth="wavy", brow=26)
                sx0 = F(250)
                o.append(_sparrow(sx0, gy - 6 * sc, sc * 1.2, seed + 2, t, f=f, dead=True))
                o.append(_scroll(W(100, -150, A["dy"])[0], W(100, -150, A["dy"])[1], sc * 0.7, seed + 3))
                fx, fy = W(0, -300, A["dy"])
                for d in (-1, 1):
                    v = (t * 2) % 1.0
                    o.append(_c(fx + d * (20 + 30 * v) * sc, fy + 20 * sc + 40 * v * sc, 6 * sc, WATER, 1 - v))
        A["pose"] = mix_pose(base, p, k)

    # ============================================================ family
    elif name == "petfamily":
        p = sitd(4, 10)
        reach(p, 1, 80, -130, lean=4)
        reach(p, -1, -60, -130, lean=4)
        face(eyes="closed", mouth="smile", brow=-6)
        A["pose"] = mix_pose(base, p, k)
        pre.append(_canid(F(200), gy, sc * 1.0, seed + 2, t, f=f, kind="dog", pose_="lie", eyes="closed", wag=0.6))
        pre.append(_kitty(F(-170), gy, sc * 0.9, seed + 3, t, f=sx, pose_="curl"))
        o.append(_hearts(cx, gy - 440 * sc, sc, seed + 4, t, 3))

    else:
        face(eyes="open", mouth="smile", brow=0)

    return _finish(A, pre, o)
