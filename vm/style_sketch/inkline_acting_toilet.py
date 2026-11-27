# -*- coding: utf-8 -*-
"""Acting for "How Did Ancient Humans Go to the Toilet?" (the storyteller cut,
the funny one): every sentence acted out - the caveman who needs to go, the
bush, the leaf, the snow, the oldest fossil poop, the first mud-brick toilet,
the toilet demon Shulak, the Indus drains, the limestone seat, the Roman
latrine bench with its chatting, its sponge on a stick and its flames, the
urine laundry and the coin that does not stink, the Greek pebbles, the Chinese
pig toilet and the giant paper sheets, the castle garderobe, the gong farmer,
the Ajax, the corn cob and the roll you hug at the end.

Same contract as inkline_acting.action(). Pure functions of time and seed.
Cartoon, not gross: the poop is a little brown swirl with flies.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, PAPER_LIGHT, RED, pose, mix_pose, ease
from inkline_acting import _base, _ramp, _clamp, _dust, reach
from inkline_acting_pleasure import (_W, _heart, _hearts, _bone, _stars, _torch, _drops, _sit, _bowl, _notes,
                                     BONE, WOOD, WOOD_D, WATER, WATER_D, GOLD)
from inkline_acting_afterdeath import _c, _e, _bubble, _arrow, _glow, _stink, _clockface
from inkline_acting_pleasure2 import (_X, _spark, _zzz, _puffs, _snowfall, _eye_pair, _dirt, _magnifier, _scroll,
                                      _speech, _onscreen, _dark, _coins, _jar, _finish, STONE, STONE_D, MARBLE, PAPYRUS)
from inkline_acting_sleep import (_campfire, _cat, _swarm, _moon, _leaves, _tick, _door_icon, _lock_icon, _wall_icon,
                                  _sun_low, LEAF, LEAF_D, GRASS, GRASS_D, CHIMP)

POO, POO_D = "#8a5a2b", "#5e3a19"
LIME, LIME_D = "#e8e0c8", "#bdb294"
BRICK, BRICK_D = "#c98a5a", "#9a6038"
PINK, PINK_D = "#f2a7b8", "#c9707f"
PEE, PEE_D = "#f1d64a", "#c9a920"
CLAY, CLAY_D = "#c9783e", "#94532a"
SICK = "#9fd06a"
DEMON, DEMON_D = "#5c8f3a", "#2f5a1f"
CORN, CORN_D = "#f4cf3e", "#c99a1a"
PAPER, PAPER_D = "#fbf8ef", "#d8d0bc"
NEWS = "#e4e2dc"
CASTLE, CASTLE_D = "#a8a39a", "#77726a"
MOAT = "#6f9a86"


# ------------------------------------------------------------------ helpers
def _poop(x, y, s, seed, t=0.0, flies=True, steam=True, k=1.0):
    """A cartoon poop swirl sitting on y (child-friendly), with flies and stink lines."""
    s = s * k
    o = [_e(x, y - 2 * s, 40 * s, 10 * s, "#000000", 0.18)]
    for j, (w, h, dy) in enumerate(((40, 15, 10), (31, 13, 28), (21, 11, 44))):
        o.append(blob(circle_pts(x, y - dy * s, w * s, 16, ry=h * s), seed + j, POO, 0.4, outline=INK, w=2.5 * s))
    o.append(blob([(x - 8 * s, y - 50 * s), (x + 4 * s, y - 70 * s), (x + 8 * s, y - 50 * s)], seed + 4, POO, 0.2, outline=INK, w=2.5 * s))
    o.append(ink([(x - 20 * s, y - 14 * s), (x - 6 * s, y - 20 * s)], 2.5 * s, seed + 5, amp=0.2, color="#c9905a"))
    if steam:
        o.append(_stink(x, y - 60 * s, s, seed + 6, t, n=3, col="#8fbf5a"))
    if flies:
        o.append(_swarm(x, y - 90 * s, s * 0.8, seed + 7, t, n=3, R=60))
    return "".join(o)


def _bush(x, gy, s, seed, shake=0.0, front=True):
    o = []
    for j, (dx, dy, r) in enumerate(((-90, -70, 80), (0, -110, 95), (90, -70, 80), (-40, -40, 70), (50, -40, 70))):
        o.append(blob(circle_pts(x + dx * s + shake * math.sin(j * 2.1) * 6 * s, gy + dy * s, r * s, 16, ry=r * 0.8 * s), seed + j,
                      "#5e9c4a" if j % 2 else "#6fae5a", 1.0, outline=INK, w=3 * s))
    for j in range(5):
        o.append(_c(x + (j - 2) * 45 * s, gy - 70 * s - (j % 2) * 40 * s, 6 * s, "#d24a4a", 0.9))
    return "".join(o)


def _leaf_big(x, y, s, seed, rot=0.0, col=LEAF, edge=LEAF_D):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)]
    o.append(blob([(x, y + 50 * s), (x - 34 * s, y + 6 * s), (x - 24 * s, y - 40 * s), (x, y - 62 * s), (x + 24 * s, y - 40 * s), (x + 34 * s, y + 6 * s)],
                  seed, col, 0.5, outline=INK, w=3 * s))
    o.append(ink([(x, y + 50 * s), (x, y - 56 * s)], 2.5 * s, seed + 1, amp=0.2, color=edge))
    for j in range(3):
        yy = y + 20 * s - j * 22 * s
        o.append(ink([(x, yy), (x - 18 * s, yy - 14 * s)], 2 * s, seed + 2 + j, amp=0.2, color=edge))
        o.append(ink([(x, yy), (x + 18 * s, yy - 14 * s)], 2 * s, seed + 6 + j, amp=0.2, color=edge))
    o.append('</g>')
    return "".join(o)


def _roll(x, y, s, seed, rot=0.0):
    """A toilet paper roll (side view, a little sheet hanging)."""
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         rect(x - 34 * s, y - 30 * s, x + 34 * s, y + 30 * s, seed, PAPER, INK, 3 * s, 0.3),
         blob(circle_pts(x - 34 * s, y, 12 * s, 12, ry=30 * s), seed + 1, "#ffffff", 0.2, outline=INK, w=3 * s),
         blob(circle_pts(x - 34 * s, y, 5 * s, 10, ry=12 * s), seed + 2, "#c9b48a", 0.2, outline=INK, w=2 * s),
         rect(x + 6 * s, y + 30 * s, x + 34 * s, y + 70 * s, seed + 3, PAPER, INK, 2.5 * s, 0.3)]
    for j in range(3):
        o.append(ink([(x + 10 * s, y + 40 * s + j * 10 * s), (x + 30 * s, y + 40 * s + j * 10 * s)], 1.5 * s, seed + 4 + j, amp=0.1, color=PAPER_D, dash="3,4"))
    o.append('</g>')
    return "".join(o)


def _toilet_icon(x, y, s, seed):
    """A small modern toilet (for icons)."""
    return (rect(x + 6 * s, y - 50 * s, x + 40 * s, y - 6 * s, seed, "#ffffff", INK, 3 * s, 0.3)
            + blob([(x - 40 * s, y - 10 * s), (x + 10 * s, y - 10 * s), (x + 4 * s, y + 20 * s), (x - 10 * s, y + 40 * s), (x - 30 * s, y + 40 * s), (x - 36 * s, y + 18 * s)],
                   seed + 1, "#ffffff", 0.4, outline=INK, w=3 * s))


def _toilet_modern(x, gy, s, seed, f=1):
    """A modern white toilet standing on gy, the tank behind (at -f)."""
    o = [rect(x - f * 70 * s - 26 * s, gy - 190 * s, x - f * 70 * s + 26 * s, gy - 90 * s, seed, "#ffffff", INK, 4 * s, 0.3),
         blob([(x - f * 60 * s, gy - 95 * s), (x + f * 60 * s, gy - 95 * s), (x + f * 50 * s, gy - 60 * s), (x + f * 20 * s, gy - 40 * s),
               (x + f * 18 * s, gy), (x - f * 30 * s, gy), (x - f * 34 * s, gy - 40 * s), (x - f * 60 * s, gy - 60 * s)], seed + 1, "#ffffff", 0.4,
              outline=INK, w=4 * s),
         ink([(x - f * 62 * s, gy - 98 * s), (x + f * 62 * s, gy - 98 * s)], 9 * s, seed + 2, amp=0.2, color="#dfe6ee"),
         _c(x - f * 70 * s + f * 14 * s, gy - 176 * s, 6 * s, "#c9ccd2", 1.0, INK, 1.5 * s)]
    return "".join(o)


def _seat_block(x, gy, s, seed, col=LIME, edge=LIME_D, h=80, w=90, keyhole=True):
    """A block seat (stone / mud brick) on gy, top at gy-h, hole on top."""
    o = [rect(x - w * s, gy - h * s, x + w * s, gy, seed, col, INK, 3.5 * s, 0.5)]
    if col == BRICK:
        for r_ in range(int(h / 26)):
            yy = gy - (r_ + 1) * 26 * s
            o.append(ink([(x - w * s, yy), (x + w * s, yy)], 2 * s, seed + 1 + r_, amp=0.3, color=BRICK_D))
            for k_ in range(3):
                xx = x - w * s + (k_ + 0.5 * (r_ % 2) + 0.5) * (2 * w / 3) * s
                o.append(ink([(xx, yy), (xx, yy + 26 * s)], 2 * s, seed + 10 + r_ * 3 + k_, amp=0.2, color=BRICK_D))
    o.append(_e(x, gy - h * s, w * 0.95 * s, 12 * s, col, 1.0, INK, 3 * s))
    if keyhole:
        o.append(_e(x, gy - h * s, 24 * s, 8 * s, "#2a2320", 1.0))
        o.append(blob([(x - 8 * s, gy - h * s), (x + 8 * s, gy - h * s), (x + 4 * s, gy - h * s + 9 * s), (x - 4 * s, gy - h * s + 9 * s)], seed + 20, "#2a2320", 0.1))
    return "".join(o)


def _latrine_bench(x0, x1, top, gy, s, seed, holes=(), water=True, t=0.0):
    a, b = min(x0, x1), max(x0, x1)
    o = [rect(a, top, b, top + 26 * s, seed, MARBLE, INK, 3.5 * s, 0.4),
         rect(a + 10 * s, top + 26 * s, b - 10 * s, gy, seed + 1, "#d8d2c6", INK, 3 * s, 0.4)]
    for hx in holes:
        o.append(_e(hx, top + 4 * s, 26 * s, 7 * s, "#2a2320", 1.0))
        o.append(rect(hx - 14 * s, top + 26 * s, hx + 14 * s, top + 70 * s, seed + 7, "#2a2320", "none", 0, 0.2))
    if water:
        o.append(rect(a - 10 * s, gy - 4 * s, b + 10 * s, gy + 14 * s, seed + 3, WATER, INK, 2.5 * s, 0.3))
        for j in range(int((b - a) / (60 * s)) + 1):
            xx = a + ((j * 60 + t * 50) % max(1, (b - a) / s)) * s
            o.append(ink([(xx, gy + 4 * s), (xx + 16 * s, gy + 2 * s)], 2 * s, seed + 10 + j, amp=0.2, color="#ffffff", opacity=0.8))
    return "".join(o)


def _latrine_front(x0, x1, top, gy, s, seed, holes=(), t=0.0):
    """The Roman latrine bench seen from the front of the room: a marble slab, a front panel with a
    keyhole slot under every seat, a channel of running water at the feet. Drawn IN FRONT of the sitters."""
    a, b = min(x0, x1), max(x0, x1)
    o = [rect(a, top + 10 * s, b, gy + 64 * s, seed, "#ddd6c8", INK, 3.5 * s, 0.4),
         rect(a - 10 * s, top - 6 * s, b + 10 * s, top + 14 * s, seed + 1, MARBLE, INK, 3.5 * s, 0.4)]
    for hx in holes:
        if a + 20 * s < hx < b - 20 * s:
            o.append(rect(hx - 13 * s, top + 14 * s, hx + 13 * s, top + 58 * s, seed + 2, "#2a2320", "none", 0, 0.2))
            o.append(_e(hx, top + 58 * s, 13 * s, 10 * s, "#2a2320", 1.0))
    o.append(rect(a - 20 * s, gy + 50 * s, b + 20 * s, gy + 74 * s, seed + 3, WATER, INK, 2.5 * s, 0.3))
    n = int((b - a) / (70 * s)) + 1
    for j in range(n):
        xx = a + ((j * 70 + t * 60) % max(1.0, (b - a) / s)) * s
        o.append(ink([(xx, gy + 60 * s), (xx + 18 * s, gy + 58 * s)], 2 * s, seed + 10 + j, amp=0.2, color="#ffffff", opacity=0.8))
    return "".join(o)


def _sponge_stick(p0, p1, s, seed, wet=0.0):
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    o = [ink([p0, p1], 7 * s, seed, amp=0.3, color=WOOD_D)]
    sx_, sy_ = p1[0] + math.cos(ang) * 18 * s, p1[1] + math.sin(ang) * 18 * s
    o.append(blob(circle_pts(sx_, sy_, 26 * s, 14, ry=20 * s), seed + 1, "#e9cf6a" if wet < 0.5 else "#bfa64a", 1.4, outline=INK, w=2.5 * s))
    r = random.Random(seed)
    for j in range(6):
        o.append(_c(sx_ + r.uniform(-16, 16) * s, sy_ + r.uniform(-12, 12) * s, 3 * s, "#a8902e", 0.9))
    if wet > 0:
        o.append(_drops(sx_, sy_ + 20 * s, s, seed + 9, wet * 4))
    return "".join(o)


def _pot(x, y, s, seed, col=CLAY, fill=None, h=80, w=46):
    """A clay pot standing with its foot at y; optional liquid colour showing at the mouth."""
    o = [blob([(x - w * 0.45 * s, y), (x - w * s, y - h * 0.45 * s), (x - w * 0.8 * s, y - h * 0.9 * s), (x - w * 0.55 * s, y - h * s),
               (x + w * 0.55 * s, y - h * s), (x + w * 0.8 * s, y - h * 0.9 * s), (x + w * s, y - h * 0.45 * s), (x + w * 0.45 * s, y)],
              seed, col, 0.6, outline=INK, w=3 * s)]
    o.append(_e(x, y - h * s, w * 0.58 * s, 8 * s, fill or "#3a2a1e", 1.0, INK, 2.5 * s))
    o.append(ink([(x - w * 0.7 * s, y - h * 0.5 * s), (x + w * 0.7 * s, y - h * 0.5 * s)], 2.5 * s, seed + 1, amp=0.4, color=CLAY_D))
    return "".join(o)


def _pig(x, y, s, seed, t, f=1, chew=True):
    """A pink cartoon pig standing on y, facing f."""
    bob = 2 * math.sin(t * 8) * s if chew else 0
    o = [blob(circle_pts(x, y - 50 * s, 66 * s, 18, ry=40 * s), seed, PINK, 0.6, outline=INK, w=3 * s)]
    for j, lx in enumerate((-40, -16, 22, 44)):
        o.append(ink([(x + f * lx * s, y - 18 * s), (x + f * lx * s, y)], 9 * s, seed + 1 + j, amp=0.2, color=PINK_D))
    hx, hy = x + f * 62 * s, y - 60 * s + bob
    o.append(blob(circle_pts(hx, hy, 34 * s, 14, ry=30 * s), seed + 6, PINK, 0.4, outline=INK, w=3 * s))
    o.append(blob(circle_pts(hx + f * 26 * s, hy + 6 * s, 14 * s, 12, ry=11 * s), seed + 7, "#f7c3cf", 0.3, outline=INK, w=2.5 * s))
    o.append(_c(hx + f * 22 * s, hy + 6 * s, 2.5 * s, INK))
    o.append(_c(hx + f * 31 * s, hy + 6 * s, 2.5 * s, INK))
    o.append(_c(hx + f * 4 * s, hy - 8 * s, 4 * s, INK))
    o.append(blob([(hx - f * 10 * s, hy - 24 * s), (hx - f * 2 * s, hy - 44 * s), (hx + f * 8 * s, hy - 24 * s)], seed + 8, PINK_D, 0.2, outline=INK, w=2 * s))
    o.append(ink([(x - f * 64 * s, y - 56 * s), (x - f * 80 * s, y - 64 * s), (x - f * 74 * s, y - 74 * s), (x - f * 84 * s, y - 80 * s)], 3 * s, seed + 9, amp=0.2, color=PINK_D))
    return "".join(o)


def _sheet(x, y, w, h, s, seed, col=PAPER, rot=0.0, lines=False, perfume=False, t=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         blob([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2 + 3 * s), (x + w / 2 - 2 * s, y + h / 2), (x - w / 2 + 3 * s, y + h / 2 - 2 * s)], seed, col, 0.3,
              outline=INK, w=2.5 * s, sharp=True)]
    if lines:
        r = random.Random(seed)
        for j in range(int(h / (14 * s)) - 1):
            yy = y - h / 2 + (j + 1) * 14 * s
            o.append(ink([(x - w / 2 + 10 * s, yy), (x - w / 2 + 10 * s + r.uniform(0.4, 0.9) * (w - 20 * s), yy)], 2 * s, seed + j, amp=0.2, color="#8a8578"))
    o.append('</g>')
    if perfume:
        for j in range(3):
            v = (t * 0.6 + j / 3) % 1.0
            xx = x + (j - 1) * 30 * s + 10 * math.sin(v * 6 + j) * s
            o.append(ink([(xx, y - h / 2 - 10 * s - 100 * v * s), (xx + 10 * s, y - h / 2 - 30 * s - 100 * v * s)], 3 * s, seed + 30 + j, amp=0.6,
                         color=PINK_D, opacity=1 - v))
            o.append(_heart(xx, y - h / 2 - 40 * s - 100 * v * s, s * 0.35, seed + 40 + j, op=1 - v))
    return "".join(o)


def _corn(x, y, s, seed, rot=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         blob(circle_pts(x, y, 20 * s, 14, ry=56 * s), seed, CORN, 0.4, outline=INK, w=3 * s)]
    for r_ in range(7):
        for c_ in range(3):
            o.append(_c(x + (c_ - 1) * 10 * s, y - 42 * s + r_ * 14 * s, 4 * s, CORN_D, 0.9))
    o.append(blob([(x - 18 * s, y + 40 * s), (x - 30 * s, y + 80 * s), (x - 4 * s, y + 52 * s)], seed + 1, LEAF, 0.3, outline=INK, w=2 * s))
    o.append(blob([(x + 18 * s, y + 40 * s), (x + 30 * s, y + 82 * s), (x + 4 * s, y + 52 * s)], seed + 2, LEAF, 0.3, outline=INK, w=2 * s))
    o.append('</g>')
    return "".join(o)


def _demon(x, y, s, seed, t, rise=1.0):
    """The toilet demon Shulak: a green horned head rising out of the hole at (x, y)."""
    if rise <= 0.02:
        return ""
    hy = y - 70 * s * rise
    cid = "dmclip%d" % (abs(int(seed * 7 + x)) % 10 ** 7)
    body = [blob(circle_pts(x, hy, 52 * s, 16, ry=46 * s), seed, DEMON, 0.6, outline=INK, w=3 * s)]
    for d in (-1, 1):
        body.append(blob([(x + d * 30 * s, hy - 30 * s), (x + d * 50 * s, hy - 80 * s), (x + d * 46 * s, hy - 26 * s)], seed + 2 + d, "#e8dcc0", 0.2, outline=INK, w=2.5 * s))
    body.append(_eye_pair(x, hy - 6 * s, s * 0.55, seed + 5, t, look=0))
    grin = [(x - 26 * s, hy + 18 * s), (x - 10 * s, hy + 28 * s), (x + 10 * s, hy + 28 * s), (x + 26 * s, hy + 18 * s)]
    body.append(ink(grin, 3.5 * s, seed + 6, amp=0.2))
    for j in range(3):
        tx = x - 14 * s + j * 14 * s
        body.append(blob([(tx - 4 * s, hy + 24 * s), (tx + 4 * s, hy + 24 * s), (tx, hy + 32 * s)], seed + 7 + j, "#ffffff", 0.1, outline=INK, w=1 * s))
    for j in range(2):
        hx_ = x + (j * 2 - 1) * 70 * s
        body.append(ink([(hx_, y), (hx_ + (j * 2 - 1) * 10 * s, hy + 20 * s), (hx_ + (j * 2 - 1) * 4 * s, hy - 4 * s)], 7 * s, seed + 12 + j, amp=0.3, color=DEMON_D))
    return ('<clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath>' % (cid, x - 200 * s, y - 300 * s, 400 * s, 300 * s)
            + '<g clip-path="url(#%s)">%s</g>' % (cid, "".join(body)))


def _flames(x, y, s, seed, t, k=1.0):
    f = 1 + 0.18 * math.sin(t * 15 + seed) + 0.1 * math.sin(t * 27)
    h = 110 * s * k * f
    return (_c(x, y - h * 0.5, 120 * s * k, "#f6b04a", 0.22)
            + blob([(x - 50 * s * k, y), (x - 34 * s * k, y - h * 0.6), (x - 14 * s * k, y - h * 0.4), (x, y - h), (x + 16 * s * k, y - h * 0.5),
                    (x + 36 * s * k, y - h * 0.7), (x + 50 * s * k, y)], seed + int(t * 9) % 3, "#e0563f", 1.0, outline=INK, w=2.5 * s)
            + blob([(x - 24 * s * k, y), (x - 6 * s * k, y - h * 0.55), (x + 6 * s * k, y - h * 0.65), (x + 24 * s * k, y)], seed + 5, "#f6c95c", 0.6))


def _worm(x, y, s, seed, t, col="#f0a0a8"):
    pts = [(x + j * 10 * s, y + 8 * math.sin(t * 6 + j * 0.9 + seed) * s) for j in range(7)]
    return ink(pts, 9 * s, seed, amp=0.1, color=INK) + ink(pts, 6 * s, seed + 1, amp=0.1, color=col) + _c(pts[-1][0], pts[-1][1] - 1 * s, 1.5 * s, INK)


def _shard(x, y, s, seed, rot=0.0, face=False):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y),
         blob([(x - 30 * s, y - 20 * s), (x + 10 * s, y - 28 * s), (x + 34 * s, y - 4 * s), (x + 20 * s, y + 26 * s), (x - 24 * s, y + 22 * s)], seed, CLAY, 0.3,
              outline=INK, w=2.5 * s)]
    if face:
        o.append(_c(x - 4 * s, y - 2 * s, 14 * s, "#f3e2c6", 1.0, INK, 1.5 * s))
        o.append(ink([(x - 12 * s, y - 8 * s), (x - 4 * s, y - 5 * s)], 2 * s, seed + 1, amp=0.1))
        o.append(ink([(x + 4 * s, y - 8 * s), (x - 2 * s, y - 5 * s)], 2 * s, seed + 2, amp=0.1))
        o.append(ink([(x - 10 * s, y + 6 * s), (x - 4 * s, y + 3 * s), (x + 2 * s, y + 6 * s)], 2 * s, seed + 3, amp=0.1))
        o.append(_X((x - 20 * s, y - 18 * s), (x + 14 * s, y + 14 * s), s * 0.35, seed + 4))
    o.append('</g>')
    return "".join(o)


def _pebble(x, y, s, seed, col="#b7b0a2"):
    return blob(circle_pts(x, y, 14 * s, 12, ry=10 * s), seed, col, 0.4, outline=INK, w=2 * s)


def _tub(x, gy, s, seed, liquid=PEE, t=0.0):
    o = [blob([(x - 110 * s, gy - 90 * s), (x + 110 * s, gy - 90 * s), (x + 96 * s, gy), (x - 96 * s, gy)], seed, WOOD, 0.4, outline=INK, w=3.5 * s)]
    for j in range(3):
        yy = gy - 22 * s - j * 26 * s
        o.append(ink([(x - 104 * s + j * 4 * s, yy), (x + 104 * s - j * 4 * s, yy)], 4 * s, seed + 1 + j, amp=0.3, color=WOOD_D))
    o.append(_e(x, gy - 90 * s, 108 * s, 14 * s, liquid, 1.0, INK, 2.5 * s))
    for j in range(3):
        u = (t * 1.5 + j / 3) % 1.0
        o.append(_c(x + (j - 1) * 50 * s, gy - 96 * s - 30 * math.sin(u * math.pi) * s, 6 * s, liquid, 1 - u, INK, 1 * s))
    return "".join(o)


def _ring_pit(x, gy, s, seed, depth=230):
    """A cutaway pit under the ground: stacked perforated clay rings."""
    o = [rect(x - 80 * s, gy, x + 80 * s, gy + depth * s, seed, "#6b4a32", INK, 3 * s, 0.4)]
    n = int(depth / 46)
    for j in range(n):
        yy = gy + 6 * s + j * 46 * s
        o.append(rect(x - 64 * s, yy, x + 64 * s, yy + 40 * s, seed + 1 + j, "#d39a64", INK, 2.5 * s, 0.3))
        for k_ in range(4):
            o.append(_c(x - 42 * s + k_ * 28 * s, yy + 20 * s, 4 * s, "#6b4a32"))
    return "".join(o)


def _castle_wall(x, gy, s, seed, f=1, chute=True):
    """A castle wall on the far side (f) with a garderobe box sticking out and a moat at its foot."""
    wx = x
    o = [rect(wx, gy - 560 * s, wx + f * 600 * s, gy, seed, CASTLE, INK, 4 * s, 0.6)]
    for r_ in range(11):
        yy = gy - (r_ + 1) * 50 * s
        o.append(ink([(wx, yy), (wx + f * 600 * s, yy)], 2 * s, seed + 1 + r_, amp=0.4, color=CASTLE_D))
    for j in range(5):
        o.append(rect(wx + f * (j * 130) * s, gy - 610 * s, wx + f * (j * 130 + 70) * s, gy - 560 * s, seed + 20 + j, CASTLE, INK, 3 * s, 0.4))
    if chute:
        bx = wx + f * 20 * s
        o.append(rect(bx - f * 110 * s, gy - 420 * s, bx, gy - 300 * s, seed + 30, "#bdb7ac", INK, 4 * s, 0.5))
        o.append(blob([(bx - f * 110 * s, gy - 300 * s), (bx, gy - 300 * s), (bx - f * 30 * s, gy - 270 * s), (bx - f * 80 * s, gy - 270 * s)], seed + 31,
                      "#bdb7ac", 0.3, outline=INK, w=3 * s))
        o.append(_e(bx - f * 55 * s, gy - 270 * s, 18 * s, 6 * s, "#2a2320", 1.0))
    return "".join(o)


def _moat(x0, x1, gy, s, seed, t):
    a, b = min(x0, x1), max(x0, x1)
    o = [rect(a, gy - 30 * s, b, gy + 20 * s, seed, MOAT, INK, 3 * s, 0.4)]
    for j in range(int((b - a) / (80 * s)) + 1):
        xx = a + j * 80 * s + 20 * math.sin(t + j) * s
        o.append(ink([(xx, gy - 14 * s), (xx + 24 * s, gy - 18 * s)], 2.5 * s, seed + 1 + j, amp=0.3, color="#4d7563"))
    return "".join(o)


def _sit_bench(A, base, k, sc, lean=-4, head=-6, dy=50):
    p = pose(ll=82, lk=-84, rl=78, rk=-80, lean=lean, head=head)
    return p


def _urge_pose(t):
    hop = abs(math.sin(t * 9))
    p = pose(ll=-14, lk=-30 - 30 * hop, rl=14, rk=-10, lean=14, head=10 + 6 * math.sin(t * 5))
    return p, hop


def _icon_X(o, x, y, s, seed):
    o.append(_X((x - 60 * s, y - 60 * s), (x + 60 * s, y + 60 * s), s, seed))


def _waterjug(x, y, s, seed, tilt=0.0):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (tilt, x, y)]
    o.append(_pot(x, y + 40 * s, s * 0.6, seed, col="#7fa0c0", fill=WATER))
    o.append('</g>')
    return "".join(o)


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    A = _base(base)
    k = _ramp(secs)
    t = secs
    o, pre = [], []
    W = lambda px, py, dy=0.0: _W(cx, gy, sc, sx, px, py, dy)  # noqa: E731
    F = lambda dxx: cx + sx * dxx * sc  # noqa: E731   x in front of the figure

    def sitting(lean=-4, head=-6, face=None, top=80):
        p = pose(ll=82, lk=-84, rl=78, rk=-80, lean=lean, head=head)
        A["dy"] = (top - 30) * sc * k
        return p

    # ============================================================ need to go
    if name in ("urge", "queue"):
        ph = t + (seed % 7) * 0.3
        p, hop = _urge_pose(ph)
        reach(p, 1, 26, -150, lean=14)
        reach(p, -1, -6, -146, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -8 * hop * sc
        A["dx"] = 3 * math.sin(t * 23) * sc
        A["face"] = dict(eyes="wide", mouth="wavy", brow=18, gaze=(3 * math.sin(t * 3), 0))
        hx, hy = W(0, -320, A["dy"])
        o.append(_drops(hx, hy, sc, seed + 2, t * 1.3))
        bx, by = W(46, -150)
        g = 0.5 + 0.5 * math.sin(t * 6)
        o.append(ink([(bx + sx * 16 * sc, by - 6 * sc), (bx + sx * 30 * sc, by - 16 * sc), (bx + sx * 42 * sc, by - 2 * sc), (bx + sx * 56 * sc, by - 14 * sc)],
                     4 * sc, seed + 3, amp=0.6, color=RED, opacity=0.3 + 0.7 * g))
        if name == "urge" and (t % 2.0) > 1.0:
            o.append(_speech(hx + sx * 90 * sc, hy - 40 * sc, sc * 0.9, seed + 4, "!"))

    elif name == "notp":
        p, hop = _urge_pose(t)
        p.update(la=70, le=40, ra=70, re=40)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -6 * hop * sc
        A["face"] = dict(eyes="wide", mouth="o", brow=16, gaze=(3 * math.sin(t * 2.5), -1))
        items = ((_toilet_icon, -320, -420, 0.15), (_door_icon, 0, -500, 0.75), (_roll, 320, -420, 1.3))
        for j, (fn, ox, oy, t0) in enumerate(items):
            if t > t0:
                a = ease(_clamp((t - t0) / 0.25, 0, 1))
                x, y = cx + ox * sc, gy + oy * sc
                o.append('<g opacity="%.2f">%s</g>' % (a, fn(x, y, sc * 1.1 * a, seed + 10 * j)))
                if t > t0 + 0.3:
                    _icon_X(o, x, y, sc, seed + 40 + j)

    elif name == "leafwipe":
        p = pose(ll=6, rl=-6, lean=-2, head=8)
        reach(p, 1, 60, -270 + 10 * math.sin(t * 2), lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="wavy", brow=14, gaze=(3, -1))
        hx, hy = W(64, -290)
        o.append(_leaf_big(hx, hy - 20 * sc, sc * 1.3, seed + 2, rot=sx * (20 + 25 * math.sin(t * 2.2))))
        if t > 0.9:
            o.append(_speech(hx + sx * 110 * sc, hy - 110 * sc, sc * 0.9, seed + 3, "?"))

    elif name == "yuck":
        p = pose(ll=6, rl=-6, lean=-14, head=-12)
        reach(p, 1, 30, -262, lean=-14)
        reach(p, -1, 70, -200 + 20 * math.sin(t * 8), lean=-14)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = -sx * 12 * sc * ease(_clamp(t / 0.4, 0, 1))
        A["face"] = dict(eyes="squint", mouth="wavy", brow=20)
        o.append(_stink(F(140), gy - 160 * sc, sc * 1.2, seed + 2, t, n=3, col="#8fbf5a"))
        o.append(_swarm(F(160), gy - 260 * sc, sc, seed + 3, t, n=3, R=60))

    elif name == "gasp":
        p = pose(ll=6, rl=-6, lean=-6, head=-8)
        reach(p, 1, 22, -270, lean=-6)
        reach(p, -1, -22, -270, lean=-6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="o", brow=20)
        hx, hy = W(0, -330)
        o.append(_speech(hx + sx * 80 * sc, hy - 50 * sc, sc, seed + 2, "!"))

    # ============================================================ outdoors
    elif name in ("bushgo", "squat"):
        if name == "bushgo":
            u = ease(_clamp(t / 0.6, 0, 1))
            p = pose(ll=100, lk=-150, rl=95, rk=-145, lean=16, head=-4)
            A["pose"] = mix_pose(base, p, u)
            A["dy"] = 34 * sc * u
            relief = t > 0.9
            A["face"] = dict(eyes="closed" if relief else "wide", mouth="smile" if relief else "flat", brow=4 if relief else 14)
            shake = 1.0 if 0.5 < t < 1.2 else 0.2
            o.append(_bush(cx, gy, sc * 1.05, seed + 2, shake=shake * math.sin(t * 30)))
            if relief:
                hx, hy = W(0, -320, A["dy"])
                o.append(_stars(hx, hy - 30 * sc, sc * 0.8, seed + 3, t, n=3))
            for j in range(3):
                v = (t * 0.8 + j / 3) % 1.0
                o.append(_e(cx + (j - 1) * 80 * sc + 30 * math.sin(v * 6 + j) * sc, gy - 200 * sc + 200 * v * sc, 12 * sc, 6 * sc, LEAF, 1 - v, INK, 1.2 * sc,
                            rot=t * 200 + 60 * j))
        else:
            p = pose(ll=100, lk=-150, rl=95, rk=-145, lean=18, head=4)
            reach(p, 1, 60, -80, lean=18)
            reach(p, -1, 40, -70, lean=18)
            A["pose"] = mix_pose(base, p, k)
            A["dy"] = 74 * sc * k
            A["dx"] = 2 * math.sin(t * 25) * sc
            A["face"] = dict(eyes="closed", mouth="flat", brow=-12)
            hx, hy = W(0, -320, A["dy"])
            o.append(_drops(hx, hy, sc, seed + 2, t * 1.5))
            o.append(_bush(F(160), gy, sc * 0.8, seed + 3, shake=0.0))

    elif name == "fliespile":
        p = pose(ll=6, rl=-6, lean=-10, head=-8)
        reach(p, 1, 30, -262, lean=-10)
        reach(p, -1, 90 + 20 * math.sin(t * 9), -230, lean=-10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="wavy", brow=18)
        pre.append(_poop(F(220), gy, sc * 1.2, seed + 2, t))
        o.append(_swarm(F(160), gy - 230 * sc, sc * 1.1, seed + 3, t, n=5, R=70))

    elif name == "sniffcat":
        sh = math.sin(t * 28)
        p = pose(la=150, le=110, ra=150, re=110, ll=28, lk=-46, rl=-20, rk=-40, lean=-6, head=10)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 2.5 * sh * sc
        A["dy"] = 26 * sc * k
        A["face"] = dict(eyes="wide", mouth="o", brow=18, gaze=(3, 1))
        px_ = F(300)
        pre.append(_poop(px_, gy, sc, seed + 2, t, flies=True))
        cx_cat = cx + sx * (760 - 160 * ease(_clamp(t / 1.5, 0, 1))) * sc
        pre.append(_cat(cx_cat, gy - 10 * sc, sc * 1.05, seed + 3, t, f=-sx, kind="hyena"))
        for j in range(3):
            v = (t * 1.5 + j / 3) % 1.0
            o.append(ink([(cx_cat - sx * (150 + 30 * v) * sc, gy - 90 * sc - 10 * j * sc), (cx_cat - sx * (180 + 30 * v) * sc, gy - 96 * sc - 10 * j * sc)],
                         3 * sc, seed + 10 + j, amp=0.3, color=INK, opacity=1 - v))

    elif name == "wipeoptions":
        idx = min(4, int(t / 0.55) + 1)
        p = pose(ll=6, rl=-6, lean=-2, head=-6)
        reach(p, 1, 80, -300, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if idx < 4 else "wavy", brow=8 + 4 * idx, gaze=(3, -2))
        for j in range(idx):
            x = cx + (j - 1.5) * 150 * sc
            y = gy - 470 * sc
            pop = ease(_clamp((t - 0.55 * j) / 0.2, 0, 1))
            s2 = sc * (0.5 + 0.6 * pop)
            o.append(_c(x, y, 70 * s2, "#fffdf6", 1.0, INK, 3 * s2))
            if j == 0:
                o.append(_leaf_big(x, y, s2 * 0.8, seed + 20))
            elif j == 1:
                for g_ in range(6):
                    o.append(ink([(x - 20 * s2 + g_ * 8 * s2, y + 40 * s2), (x - 30 * s2 + g_ * 12 * s2, y - 40 * s2)], 3 * s2, seed + 30 + g_, amp=0.5, color=GRASS_D))
            elif j == 2:
                o.append(blob(circle_pts(x, y + 6 * s2, 44 * s2, 14, ry=28 * s2), seed + 40, "#7aa04a", 1.6, outline=INK, w=2.5 * s2))
            else:
                o.append(_pebble(x, y, s2 * 2.4, seed + 50))
            if pop >= 1:
                o.append(_tick(x + 50 * s2, y - 50 * s2, s2 * 0.8, seed + 60 + j) if j < 3 else _speech(x + 60 * s2, y - 60 * s2, s2 * 0.7, seed + 70, "?"))

    elif name == "snowwipe":
        sh = math.sin(t * 40)
        p = pose(ll=8, lk=-10, rl=-8, rk=-8, lean=10, head=12)
        reach(p, 1, 60, -230, lean=10)
        reach(p, -1, 20, -210, lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 3 * sh * sc
        A["face"] = dict(eyes="wide", mouth="wavy", brow=18)
        hx, hy = W(64, -236)
        o.append(blob(circle_pts(hx, hy, 30 * sc, 14), seed + 2, "#ffffff", 0.8, outline="#7fa6c9", w=2.5 * sc))
        o.append(_snowfall(cx, gy, sc, seed + 3, t, n=14))
        mx, my = W(30, -270)
        o.append(_puffs(mx, my, sc, seed + 4, t, dirn=sx, col="#eef2ff"))
        for j in range(3):
            xx = cx + sx * (-60 + 60 * j) * sc
            o.append(ink([(xx - 10 * sc, gy - 380 * sc), (xx, gy - 394 * sc + 4 * sh * sc), (xx + 10 * sc, gy - 380 * sc)], 3 * sc, seed + 10 + j, amp=0.3, color="#6aa0d8"))

    elif name == "waterwash":
        p = pose(ll=100, lk=-150, rl=95, rk=-145, lean=20, head=10)
        tilt = 0.5 + 0.5 * math.sin(t * 2.5)
        reach(p, 1, 90, -170 + 20 * tilt, lean=20)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 74 * sc * k
        A["face"] = dict(eyes="open", mouth="smile", brow=4)
        hx, hy = W(90, -170 + 20 * tilt, A["dy"])
        o.append(_waterjug(hx, hy - 30 * sc, sc, seed + 2, tilt=sx * 60 * tilt))
        if tilt > 0.5:
            o.append(_drops(hx + sx * 30 * sc, hy + 10 * sc, sc, seed + 3, t * 3))
        o.append(_bush(F(-180), gy, sc * 0.7, seed + 4))

    elif name == "itchyleaf":
        hop = abs(math.sin(t * 8))
        p = pose(ll=-10, lk=-40 - 30 * hop, rl=10, rk=-10, lean=10, head=14)
        reach(p, -1, -40, -130 + 10 * math.sin(t * 20), lean=10)
        reach(p, 1, 60, -260, lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -14 * hop * sc
        A["face"] = dict(eyes="wide", mouth="wavy", brow=20)
        bx, by = W(-50, -130, A["dy"])
        for j in range(4):
            a_ = j * 1.2 + t * 6
            o.append(ink([(bx + math.cos(a_) * 20 * sc, by + math.sin(a_) * 20 * sc), (bx + math.cos(a_) * 44 * sc, by + math.sin(a_) * 44 * sc)], 4 * sc, seed + j,
                         amp=0.3, color=RED))
        o.append(_leaf_big(F(160), gy - 40 * sc, sc, seed + 6, rot=70, col="#c9584a", edge="#8a3226"))
        hx, hy = W(0, -330, A["dy"])
        o.append(_drops(hx, hy, sc, seed + 8, t * 1.5))

    # ============================================================ fossil poop
    elif name in ("dig_poop", "dig_seat", "dig_woodseat"):
        brush = math.sin(t * 14)
        lift = ease(_clamp((t - 1.0) / 0.5, 0, 1)) if name != "dig_seat" else 0.0
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=30 - 34 * lift, head=24 - 30 * lift)
        if lift < 0.5:
            reach(p, 1, 110 + 14 * brush, -100, lean=30)
        else:
            reach(p, 1, 62, -300, lean=-4)
        reach(p, -1, 70, -130, lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide" if t > 0.9 else "squint", mouth="o" if t > 0.9 else "flat", brow=10, gaze=(3, 3) if lift < 0.3 else (2, -3))
        gx = F(260)
        u = ease(_clamp(t / 1.0, 0, 1))
        pre.append(blob(circle_pts(gx, gy + 6 * sc, 200 * sc, 18, ry=40 * sc), seed + 2, "#9a7150", 0.6, outline=INK, w=3 * sc))
        if lift < 0.5:
            o.append(_dirt(F(150), gy - 6 * sc, sc, seed + 3, t))
        hx, hy = W(62, -300, A["dy"])
        fx = gx + (hx - gx) * lift
        fy = gy - 10 * sc + (hy - gy) * lift
        if name == "dig_poop":
            o.append('<g opacity="%.2f">%s</g>' % (0.3 + 0.7 * u, _poop(fx, fy + 40 * sc * lift, sc * 0.9, seed + 4, t, flies=False, steam=False)
                                                   .replace(POO, "#8a7a62").replace(POO_D, "#5e5242")))
        elif name == "dig_seat":
            pre.append('<g opacity="%.2f">%s</g>' % (u, _seat_block(gx, gy + 10 * sc, sc * 0.9, seed + 4, h=60 * u + 10)))
            if t > 1.0:
                o.append(_magnifier(gx - sx * 40 * sc, gy - 120 * sc, sc * 1.1, seed + 5))
        else:
            o.append(rect(fx - 70 * sc, fy - 14 * sc, fx + 70 * sc, fy + 14 * sc, seed + 4, "#a8794a", INK, 3 * sc, 0.4))
            o.append(_e(fx, fy, 30 * sc, 9 * sc, "#3a2a1e", 1.0))
        if t > 1.1:
            o.append(_spark(fx, fy - 30 * sc, sc * 1.3, seed + 9, t))

    elif name == "grindpoop":
        g = math.sin(t * 9)
        p = pose(ll=6, rl=-6, lean=14, head=18)
        reach(p, 1, 110 + 14 * g, -170, lean=14)
        reach(p, -1, 90, -150, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(3, 3))
        tx = F(130)
        pre.append(rect(min(tx, F(380)), gy - 140 * sc, max(tx, F(380)), gy - 120 * sc, seed + 2, WOOD, INK, 3 * sc, 0.4))
        for xx in (F(150), F(360)):
            pre.append(ink([(xx, gy - 120 * sc), (xx, gy)], 8 * sc, seed + 3, amp=0.3, color=WOOD_D))
        mx = F(110)
        o.append(blob([(mx - 40 * sc, gy - 200 * sc), (mx + 40 * sc, gy - 200 * sc), (mx + 28 * sc, gy - 142 * sc), (mx - 28 * sc, gy - 142 * sc)], seed + 4,
                      STONE, 0.4, outline=INK, w=3 * sc))
        hx, hy = W(110 + 14 * g, -170)
        o.append(ink([(hx, hy - 30 * sc), (mx + 6 * g * sc, gy - 196 * sc)], 10 * sc, seed + 5, amp=0.2, color=STONE_D))
        o.append(_puffs(mx, gy - 210 * sc, sc * 0.9, seed + 6, t, dirn=sx, col="#a07a52", rate=1.8))
        o.append(_poop(F(300), gy - 140 * sc, sc * 0.5, seed + 7, t, flies=False, steam=False).replace(POO, "#8a7a62"))

    elif name == "eatberries":
        ph = t * 2.4
        bite = max(0.0, math.sin(ph * 3.14))
        p = _sit(lean=6, head=6 - 8 * bite)
        reach(p, 1, 44, -250 + 10 * bite, lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="closed" if bite > 0.5 else "open", mouth="smile", brow=4)
        hx, hy = W(50, -250 + 10 * bite, A["dy"])
        for j in range(4):
            o.append(_c(hx + (j % 2) * 10 * sc, hy - (j // 2) * 10 * sc, 7 * sc, "#6b3a8e", 1.0, INK, 1.5 * sc))
        bx = F(160)
        o.append(_bowl(bx, gy - 40 * sc, sc, seed + 3, fill="#6b3a8e"))

    elif name == "poopcase":
        p = pose(ll=6, rl=-6, lean=-2, head=4)
        reach(p, 1, 120, -220 + 10 * math.sin(t * 2), lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 1.2) < 0.6 else "smile", brow=6, gaze=(3, 0))
        vx = F(260)
        pre.append(rect(vx - 50 * sc, gy - 160 * sc, vx + 50 * sc, gy, seed + 2, MARBLE, INK, 3 * sc, 0.5))
        pre.append(rect(vx - 60 * sc, gy - 172 * sc, vx + 60 * sc, gy - 160 * sc, seed + 3, MARBLE, INK, 3 * sc, 0.4))
        o.append(_poop(vx, gy - 172 * sc, sc * 1.0, seed + 4, t, flies=False, steam=False).replace(POO, "#8a7a62").replace(POO_D, "#5e5242"))
        o.append(rect(vx - 64 * sc, gy - 332 * sc, vx + 64 * sc, gy - 172 * sc, seed + 5, "#dff1fb", "#7f97a8", 3 * sc, 0.4).replace('fill="#dff1fb"', 'fill="#dff1fb" fill-opacity="0.3"'))
        o.append(rect(vx - 34 * sc, gy - 120 * sc, vx + 34 * sc, gy - 96 * sc, seed + 6, GOLD, INK, 2 * sc, 0.2))
        o.append(_spark(vx + 50 * sc, gy - 330 * sc, sc * 0.9, seed + 7, t))

    # ============================================================ first toilets
    elif name in ("firsttoilet", "pitrings"):
        p = pose(ll=6, rl=-6, lean=-2, head=6 if name == "firsttoilet" else 16)
        reach(p, 1, 120, -200 if name == "firsttoilet" else -120, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=6, gaze=(3, 2))
        sxx = F(230)
        if name == "pitrings":
            pre.append(_ring_pit(sxx, gy, sc, seed + 2, depth=(DH - gy) / sc + 20))
        pre.append(_seat_block(sxx, gy, sc, seed + 3, col=BRICK, edge=BRICK_D, h=78, w=80))
        o.append(_spark(sxx, gy - 150 * sc, sc, seed + 4, t))

    elif name in ("toiletdemon", "sicktoilet"):
        sxx = F(250)
        pre.append(_seat_block(sxx, gy, sc, seed + 2, col=BRICK if "sumer" in str(bg) or True else LIME, h=78, w=80))
        if name == "toiletdemon":
            rise = ease(_clamp((t - 0.4) / 0.5, 0, 1))
            jump = rise
            p = pose(la=120 * jump + 6, le=60, ra=120 * jump + 6, re=60, ll=6, rl=-6, lean=-14 * jump, head=-10 * jump)
            A["pose"] = mix_pose(base, p, k)
            A["dx"] = -sx * 60 * sc * jump
            A["dy"] = -26 * sc * math.sin(_clamp((t - 0.4) / 0.4, 0, 1) * math.pi)
            A["face"] = dict(eyes="wide", mouth="o", brow=22) if jump > 0.2 else dict(eyes="open", mouth="flat", brow=0, gaze=(3, 3))
            o.append(_demon(sxx, gy - 78 * sc, sc * 1.1, seed + 3, t, rise=rise))
            if jump > 0.5:
                hx, hy = W(0, -330)
                o.append(_speech(hx + A["dx"] - sx * 60 * sc, hy - 40 * sc, sc, seed + 4, "!"))
        else:
            p = pose(ll=10, lk=-10, rl=-8, rk=-6, lean=24, head=26)
            reach(p, 1, 30, -150, lean=24)
            reach(p, -1, 0, -140, lean=24)
            A["pose"] = mix_pose(base, p, k)
            A["dx"] = 2 * math.sin(t * 20) * sc
            A["face"] = dict(eyes="squint", mouth="wavy", brow=16)
            hx, hy = W(10, -320)
            for j in range(3):
                a_ = t * 3 + j * 2.1
                o.append(_c(hx + math.cos(a_) * 40 * sc, hy - 30 * sc + math.sin(a_) * 14 * sc, 9 * sc, SICK, 0.9, INK, 1.5 * sc))
            o.append(_demon(sxx, gy - 78 * sc, sc * 0.7, seed + 3, t, rise=0.55))
            o.append(_notes(sxx + 40 * sc, gy - 200 * sc, sc * 0.7, seed + 5, t, n=2))

    elif name == "drainflush":
        tilt = 0.5 + 0.5 * math.sin(t * 2.2)
        p = pose(ll=6, rl=-6, lean=10, head=14)
        reach(p, 1, 110, -200 + 30 * tilt, lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=4, gaze=(3, 3))
        sxx = F(200)
        dxx = F(560)
        a_, b_ = min(sxx, dxx), max(sxx, dxx)
        py_ = gy + 70 * sc
        py_ = gy - 14 * sc
        pre.append(rect(a_, py_ - 16 * sc, b_, py_ + 16 * sc, seed + 4, "#c98a5a", INK, 3 * sc, 0.3))
        pre.append(rect(a_ + 6 * sc, py_ - 8 * sc, b_ - 6 * sc, py_ + 6 * sc, seed + 3, "#5a7a8a", "none", 0, 0.2))
        pre.append(rect(dxx - 46 * sc, gy - 30 * sc, dxx + 46 * sc, gy + 10 * sc, seed + 5, "#9a6038", INK, 3 * sc, 0.4))
        lid = 30 * sc * max(0.0, math.sin(t * 2.0))
        o.append(rect(dxx - 52 * sc, gy - 44 * sc - lid, dxx + 52 * sc, gy - 30 * sc - lid, seed + 6, STONE, INK, 3 * sc, 0.4))
        pre.append(_seat_block(sxx, gy, sc, seed + 7, col=BRICK, h=70, w=70))
        for j in range(4):
            v = (t * 0.8 + j / 4) % 1.0
            xx = sxx + (dxx - sxx) * v
            o.append(_c(xx, py_, 8 * sc, WATER, 1.0, INK, 1.2 * sc))
        hx, hy = W(110, -200 + 30 * tilt)
        o.append(_waterjug(hx, hy - 40 * sc, sc * 0.9, seed + 8, tilt=sx * 70 * tilt))
        if tilt > 0.5:
            o.append(_drops(sxx, gy - 90 * sc, sc, seed + 9, t * 3))

    # ============================================================ rich seats
    elif name in ("throne", "airfresh", "egyptseat", "sandpot"):
        p = sitting(lean=-6, head=-8)
        reach(p, 1, 50, -150, lean=-6)
        reach(p, -1, 30, -150, lean=-6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed" if name == "airfresh" else "open", mouth="smile", brow=6)
        if name == "sandpot":
            pre.append(rect(cx - 100 * sc, gy - 80 * sc, cx - 60 * sc, gy, seed + 2, LIME, INK, 3 * sc, 0.4))
            pre.append(rect(cx + 60 * sc, gy - 80 * sc, cx + 100 * sc, gy, seed + 3, LIME, INK, 3 * sc, 0.4))
            pre.append(_pot(cx, gy, sc * 0.9, seed + 4, fill="#e6cf8a", h=66))
            pre.append(rect(cx - 104 * sc, gy - 92 * sc, cx + 104 * sc, gy - 78 * sc, seed + 5, LIME, INK, 3 * sc, 0.4))
            o.append(_arrow((F(260), gy - 160 * sc), (cx + sx * 40 * sc, gy - 40 * sc), 6 * sc, seed + 6))
        else:
            o.append(_seat_block(cx, gy + 60 * sc, sc, seed + 2, col=LIME, h=140, w=95, keyhole=False))
        if name == "throne":
            hx, hy = W(0, -400, A["dy"])
            o.append(_spark(hx, hy, sc, seed + 7, t, col=GOLD))
        if name == "airfresh":
            for j, ox in enumerate((-260, -170, 170, 260)):
                bx = cx + ox * sc
                o.append(_bowl(bx, gy - 30 * sc, sc * 0.7, seed + 10 + j, fill="#d9a0c8"))
                for m in range(2):
                    v = (t * 0.5 + m / 2 + j * 0.2) % 1.0
                    o.append(ink([(bx, gy - 40 * sc - 120 * v * sc), (bx + 14 * sc * math.sin(v * 6), gy - 70 * sc - 120 * v * sc)], 3 * sc, seed + 20 + j * 2 + m,
                                 amp=0.6, color=PINK_D, opacity=1 - v))
            o.append(_swarm(cx, gy - 330 * sc, sc, seed + 30, t, n=4, R=200, push=(cx, gy - 200 * sc, 230 * sc)))

    elif name == "carrypot":
        A["walk"] = (t * 1.6) % 1.0
        p = pose(lean=-6, head=-8)
        reach(p, 1, 110, -170, lean=-6)
        reach(p, -1, 30, -262, lean=-6)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = sx * _clamp(DW * 0.05 * t, 0, DW * 0.18)
        A["flip"] = sx < 0
        A["face"] = dict(eyes="squint", mouth="wavy", brow=18)
        X = cx + A["dx"]
        px_, py_ = X + sx * 130 * sc, gy - 150 * sc
        o.append(_pot(px_, py_ + 60 * sc, sc * 0.8, seed + 2, fill="#e6cf8a"))
        o.append(_stink(px_, py_ - 40 * sc, sc, seed + 3, t, n=3, col="#8fbf5a"))
        o.append(_swarm(px_, py_ - 80 * sc, sc * 0.8, seed + 4, t, n=3, R=50))

    # ============================================================ rome
    elif name in ("latrine", "latrinechat", "latrinewait", "spongerinse", "latrinefire", "latrineshy"):
        top = 80
        fire = name == "latrinefire"
        up = ease(_clamp((t - 0.6) / 0.3, 0, 1)) if fire else 0.0
        if up < 0.5:
            p = sitting(lean=-4, head=-6)
            swing = math.sin(t * 3 + seed)
            p["lk"] = -84 + 10 * swing
        else:
            p = pose(la=40, le=120, ra=40, re=120, ll=-6, lk=-30, rl=20, rk=-10, lean=10, head=-10)
            reach(p, -1, -40, -130, lean=10)
            reach(p, 1, -30, -140, lean=10)
            A["dy"] = -50 * sc * math.sin(_clamp((t - 0.6) / 0.6, 0, 1) * math.pi)
            A["dx"] = sx * 40 * sc * up
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=4)
        o.append(_latrine_front(cx - 330 * sc, cx + 330 * sc, gy - top * sc, gy, sc, 4242, holes=(cx, cx - 300 * sc, cx + 300 * sc), t=t))
        hx, hy = W(0, -330, A["dy"])
        if name == "latrineshy":
            wave = math.sin(t * 9)
            reach(p, 1, 40 + 16 * wave, -300, lean=-4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="smile", brow=10, blush=True, gaze=(3, 0))
            o.append(_hearts(hx + sx * 40 * sc, hy - 40 * sc, sc * 0.7, seed + 14, t, 2))
        if name == "latrinechat":
            turn = math.sin(t * 1.5 + seed)
            A["flip"] = turn < 0
            A["face"] = dict(eyes="open", mouth="o" if (t * 3 + seed) % 1 < 0.5 else "smile", brow=8, gaze=(3 * turn, 0))
            if ((t + seed * 0.37) % 1.6) < 0.9:
                o.append(_speech(hx + sx * 60 * sc, hy - 60 * sc, sc * 0.8, seed + 5, ("...", "!", "?")[seed % 3]))
        elif name == "latrinewait":
            look = math.sin(t * 1.2)
            A["flip"] = look < 0
            A["face"] = dict(eyes="open", mouth="smile", brow=14, gaze=(3 * look, 0))
            o.append(_clockface(hx - sx * 200 * sc, hy - 120 * sc, 44 * sc, seed + 6, hours=12, spin=t * 4))
            bx, by = hx + sx * 130 * sc, hy - 70 * sc
            o.append(_c(bx, by, 52 * sc, "#fffdf6", 1.0, INK, 3 * sc))
            o.append(_bowl(bx, by + 6 * sc, sc * 0.6, seed + 7, fill="#b5563b"))
            o.append(blob([(bx - 10 * sc, by + 48 * sc), (hx + sx * 40 * sc, hy - 10 * sc), (bx + 10 * sc, by + 50 * sc)], seed + 8, "#fffdf6", 0.2, outline=INK, w=2 * sc))
        elif name == "spongerinse":
            dip = 0.5 + 0.5 * math.sin(t * 4)
            reach(p, 1, 110, -40 + 20 * dip, lean=-4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="flat", brow=6, gaze=(3, 3))
            hx2, hy2 = W(110, -40 + 20 * dip, A["dy"])
            o.append(_sponge_stick((hx2 - sx * 20 * sc, hy2 - 40 * sc), (hx2 + sx * 30 * sc, gy - 10 * sc + 6 * dip * sc), sc, seed + 9, wet=1.0))
            o.append(_drops(F(160), gy - 10 * sc, sc, seed + 10, t * 3))
        if fire:
            if t > 0.45:
                o.append(_flames(cx, gy - top * sc, sc, seed + 11, t, k=0.6 + 0.6 * up))
            if up > 0.4:
                A["face"] = dict(eyes="wide", mouth="o", brow=22)
                o.append(_speech(hx, hy - 70 * sc, sc, seed + 12, "!"))
                o.append(_puffs(cx, gy - 160 * sc, sc, seed + 13, t, dirn=sx, col="#9a9a9a"))

    elif name in ("spongestick", "spongepass", "spongehorror"):
        if name == "spongehorror":
            p = pose(la=120, le=60, ra=120, re=60, ll=6, rl=-6, lean=-16, head=-12)
            A["pose"] = mix_pose(base, p, k)
            A["dx"] = -sx * 30 * sc * ease(_clamp(t / 0.4, 0, 1))
            A["face"] = dict(eyes="wide", mouth="wavy", brow=22)
            hx, hy = W(0, -330)
            o.append(_speech(hx + sx * 70 * sc, hy - 50 * sc, sc, seed + 2, "!"))
            o.append(_drops(hx, hy, sc, seed + 3, t * 1.5))
        else:
            f = sx
            if name == "spongepass" and partner_x is not None:
                f = 1 if partner_x > cx else -1
                A["flip"] = f < 0
            p = pose(ll=6, rl=-6, lean=4, head=4)
            reach(p, 1, 110 if name == "spongepass" else 60, -230 if name == "spongepass" else -290, lean=4)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="open", mouth="grin" if name == "spongepass" else "o", brow=6, gaze=(3, -1))
            hx = cx + f * (110 if name == "spongepass" else 60) * sc
            hy = gy + (-230 if name == "spongepass" else -290) * sc
            o.append(_sponge_stick((hx - f * 10 * sc, hy + 50 * sc), (hx + f * 40 * sc, hy - 70 * sc), sc * 1.2, seed + 4, wet=1.0))
            if name == "spongestick":
                o.append(_spark(hx + f * 60 * sc, hy - 120 * sc, sc * 0.8, seed + 5, t))

    elif name in ("chamberpot", "potday"):
        p = pose(ll=6, rl=-6, lean=4, head=6)
        reach(p, 1, 60, -190, lean=4)
        reach(p, -1, 40, -200, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o" if (t % 2) < 0.6 else "flat", brow=0)
        hx, hy = W(60, -190)
        o.append(_pot(hx, hy + 50 * sc, sc * 0.75, seed + 2, col="#b98a5c"))
        if name == "chamberpot":
            pre.append(_dark(DW, DH, 0.3))
            o.append(_moon(cx - sx * 380 * sc, gy - 520 * sc, sc, seed + 3, t))

    elif name == "windowpour":
        H_ = 260
        f = sx
        if partner_x is not None:
            f = 1 if partner_x > cx else -1
            A["flip"] = f < 0
        p = pose(ll=6, rl=-6, lean=16, head=10)
        tip = 0.5 + 0.5 * math.sin(t * 2)
        reach(p, 1, 100, -230, lean=16)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -H_ * sc
        A["shadow"] = False
        A["face"] = dict(eyes="closed", mouth="flat", brow=0)
        wx0, wx1 = cx - 140 * sc, cx + 140 * sc
        pre.append(rect(min(wx0, wx1) - 60 * sc, gy - (H_ + 380) * sc, max(wx0, wx1) + 60 * sc, gy, seed + 2, "#d9b38a", INK, 4 * sc, 0.5))
        pre.append(rect(wx0, gy - (H_ + 330) * sc, wx1, gy - H_ * sc, seed + 3, "#3a2e2a", INK, 4 * sc, 0.4))
        o.append(rect(wx0 - 20 * sc, gy - H_ * sc, wx1 + 20 * sc, gy - (H_ - 24) * sc, seed + 4, "#b98a5c", INK, 3 * sc, 0.4))
        hx = cx + f * 100 * sc
        hy = gy - (230 + H_) * sc
        o.append('<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (f * (60 + 50 * tip), hx, hy, _pot(hx, hy + 40 * sc, sc * 0.7, seed + 5, col="#b98a5c")))
        if tip > 0.4:
            for j in range(6):
                v = (t * 2 + j / 6) % 1.0
                o.append(_c(hx + f * (50 + 120 * v) * sc, hy + (20 + (H_ + 200) * v * v) * sc, 7 * sc, "#c9b05a", 1.0, INK, 1 * sc))

    elif name == "splashed":
        p = pose(la=150, le=40, ra=40, re=130, ll=6, rl=-6, lean=4, head=-12)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 2 * math.sin(t * 20) * sc
        A["face"] = dict(eyes="wide" if t < 1 else "squint", mouth="o" if t < 1 else "frown", brow=-18)
        hx, hy = W(0, -340)
        for j in range(5):
            v = (t * 2 + j / 5) % 1.0
            o.append(_c(hx + (j - 2) * 22 * sc, hy - 120 * sc + 120 * v * sc, 7 * sc, "#c9b05a", 1 - v * 0.5, INK, 1 * sc))
        o.append(_drops(hx, hy + 10 * sc, sc, seed + 2, t * 2, col="#c9b05a"))
        if t > 0.8:
            o.append(_speech(hx + sx * 80 * sc, hy - 60 * sc, sc, seed + 3, "!"))

    elif name == "angrylaw":
        p = pose(ll=6, rl=-6, lean=6, head=-6)
        reach(p, 1, 70, -270, lean=6)
        reach(p, -1, -10, -360, lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 2 * math.sin(t * 14) * sc
        A["face"] = dict(eyes="squint", mouth="frown", brow=-20)
        hx, hy = W(80, -290)
        o.append(_scroll(hx, hy, sc, seed + 2, unroll=ease(_clamp(t / 0.6, 0, 1))))
        bx, by = hx, hy + 70 * sc
        o.append(ink([(bx - 30 * sc, by), (bx + 30 * sc, by)], 3 * sc, seed + 3, amp=0.1, color="#6b4a2a"))
        o.append(ink([(bx, by - 20 * sc), (bx, by + 30 * sc)], 3 * sc, seed + 4, amp=0.1, color="#6b4a2a"))
        for d in (-1, 1):
            o.append(blob(circle_pts(bx + d * 30 * sc, by + 14 * sc, 12 * sc, 10, ry=5 * sc), seed + 5 + d, "#c99a4a", 0.2, outline="#6b4a2a", w=1.5 * sc))

    elif name == "graffiti":
        p = pose(ll=6, rl=-6, lean=8, head=6)
        wr = math.sin(t * 10)
        reach(p, 1, 110 + 10 * wr, -250 + 8 * math.cos(t * 10), lean=8)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="grin", brow=4, gaze=(3, -1))
        wx = F(260)
        pre.append(rect(min(wx - 120 * sc, wx + 120 * sc), gy - 420 * sc, max(wx - 120 * sc, wx + 120 * sc), gy - 120 * sc, seed + 2, "#efe6d2", INK, 3 * sc, 0.6))
        n = int(_clamp(t / 0.3, 1, 8))
        r = random.Random(seed)
        for j in range(n):
            x0 = wx - 100 * sc + r.uniform(0, 160) * sc
            y0 = gy - 400 * sc + r.uniform(0, 240) * sc
            kind = j % 4
            if kind == 0:
                o.append(_c(x0, y0, 14 * sc, "none", 1.0, "#6b4a2a", 2.5 * sc))
                o.append(ink([(x0 - 6 * sc, y0 + 4 * sc), (x0, y0 + 8 * sc), (x0 + 6 * sc, y0 + 4 * sc)], 2 * sc, seed + j, amp=0.1, color="#6b4a2a"))
            elif kind == 1:
                o.append(_heart(x0, y0, sc * 0.35, seed + j, col="#a8423a"))
            else:
                o.append(ink([(x0 + i * 10 * sc, y0 + 6 * math.sin(i * 1.7 + j) * sc) for i in range(6)], 2.5 * sc, seed + j, amp=0.2, color="#6b4a2a"))
        hx, hy = W(110 + 10 * wr, -250)
        o.append(ink([(hx, hy), (hx + sx * 30 * sc, hy - 20 * sc)], 4 * sc, seed + 30, amp=0.1, color=INK))

    elif name == "sewerpeek":
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=24, head=14)
        reach(p, 1, 110, -200, lean=24)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide", mouth="o", brow=12, gaze=(3, 1))
        ax = F(420)
        pre.append(blob([(ax - 200 * sc, gy), (ax - 200 * sc, gy - 200 * sc), (ax - 140 * sc, gy - 300 * sc), (ax, gy - 330 * sc), (ax + 140 * sc, gy - 300 * sc),
                         (ax + 200 * sc, gy - 200 * sc), (ax + 200 * sc, gy)], seed + 2, STONE, 0.6, outline=INK, w=4 * sc))
        pre.append(blob([(ax - 150 * sc, gy), (ax - 150 * sc, gy - 170 * sc), (ax - 100 * sc, gy - 240 * sc), (ax, gy - 262 * sc), (ax + 100 * sc, gy - 240 * sc),
                         (ax + 150 * sc, gy - 170 * sc), (ax + 150 * sc, gy)], seed + 3, "#2a2422", 0.6))
        pre.append(rect(ax - 150 * sc, gy - 50 * sc, ax + 150 * sc, gy, seed + 4, "#6b7a5a", "none", 0, 0.3))
        for j in range(3):
            v = (t * 0.6 + j / 3) % 1.0
            o.append(ink([(ax - 140 * sc + 280 * v * sc, gy - 30 * sc), (ax - 120 * sc + 280 * v * sc, gy - 34 * sc)], 3 * sc, seed + 5 + j, amp=0.2, color="#9ab07a"))
        o.append(_eye_pair(ax + 40 * sc, gy - 140 * sc, sc * 0.4, seed + 9, t))
        hx, hy = W(110, -200, A["dy"])
        o.append(_torch(hx, hy - 20 * sc, sc * 0.8, seed + 10, t))

    elif name == "fortunawall":
        p = pose(la=40, le=150, ra=40, re=150, ll=6, rl=-6, lean=14 * (0.5 + 0.5 * math.sin(t * 2)), head=16)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="flat", brow=8)
        fx = F(300)
        pre.append(rect(fx - 110 * sc, gy - 460 * sc, fx + 110 * sc, gy - 140 * sc, seed + 2, "#e8c9a0", INK, 4 * sc, 0.5))
        pre.append(rect(fx - 96 * sc, gy - 446 * sc, fx + 96 * sc, gy - 154 * sc, seed + 3, "#c9604a", "none", 0, 0.4))
        pre.append(blob([(fx - 40 * sc, gy - 170 * sc), (fx - 30 * sc, gy - 330 * sc), (fx + 30 * sc, gy - 330 * sc), (fx + 40 * sc, gy - 170 * sc)], seed + 4, "#f3e2c6",
                        0.5, outline=INK, w=2.5 * sc))
        pre.append(_c(fx, gy - 366 * sc, 30 * sc, "#f3d9bf", 1.0, INK, 2.5 * sc))
        pre.append(ink([(fx - 30 * sc, gy - 380 * sc), (fx + 30 * sc, gy - 380 * sc)], 5 * sc, seed + 5, amp=0.2, color=GOLD))
        pre.append(_c(fx + 60 * sc, gy - 250 * sc, 26 * sc, "none", 1.0, GOLD, 5 * sc))
        for j in range(6):
            a_ = j * math.pi / 3 + t
            pre.append(ink([(fx + 60 * sc, gy - 250 * sc), (fx + 60 * sc + math.cos(a_) * 24 * sc, gy - 250 * sc + math.sin(a_) * 24 * sc)], 3 * sc, seed + 6 + j,
                           amp=0.1, color=GOLD))
        o.append(_spark(fx, gy - 480 * sc, sc, seed + 20, t))

    elif name in ("urinepot", "urinewash"):
        if name == "urinepot":
            p = pose(ll=6, rl=-6, lean=-8, head=-6)
            reach(p, 1, 30, -262, lean=-8)
            reach(p, -1, 110, -220, lean=-8)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="wavy", brow=16)
            px_ = F(240)
            pre.append(_pot(px_, gy, sc * 1.4, seed + 2, col=CLAY, fill=PEE))
            o.append(_stink(px_, gy - 140 * sc, sc, seed + 3, t, n=3, col="#d9c94a"))
        else:
            st = math.sin(t * 7)
            p = pose(ll=20 * st, lk=-40 * max(0, st), rl=-20 * st, rk=-40 * max(0, -st), lean=6, head=-6)
            reach(p, 1, 30, -262, lean=6)
            A["pose"] = mix_pose(base, p, k)
            A["dy"] = -10 * abs(st) * sc
            A["face"] = dict(eyes="squint", mouth="wavy", brow=16)
            o.append(_tub(cx, gy, sc * 1.2, seed + 2, t=t))
            o.append(blob([(cx - 60 * sc, gy - 104 * sc), (cx + 50 * sc, gy - 112 * sc), (cx + 70 * sc, gy - 96 * sc), (cx - 40 * sc, gy - 94 * sc)], seed + 3,
                          "#f5f2e8", 0.6, outline=INK, w=2 * sc))
            o.append(_stink(cx, gy - 180 * sc, sc, seed + 4, t, n=3, col="#d9c94a"))

    elif name in ("urinetax", "smellcoin", "sniffcoin"):
        f = sx
        if partner_x is not None:
            f = 1 if partner_x > cx else -1
            A["flip"] = f < 0
        if name == "urinetax":
            p = pose(ll=6, rl=-6, lean=0, head=4)
            reach(p, 1, 90, -200, lean=0)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="grin", brow=-6)
            px_ = F(300)
            pre.append(_pot(px_, gy, sc * 1.2, seed + 2, fill=PEE))
            hx, hy = W(90, -200)
            o.append(blob(circle_pts(hx, hy + 30 * sc, 36 * sc, 14, ry=40 * sc), seed + 3, "#a07a4a", 0.6, outline=INK, w=3 * sc))
            for j in range(3):
                v = (t * 1.2 + j / 3) % 1.0
                xx = px_ + (hx - px_) * v
                yy = gy - 120 * sc + (hy - (gy - 120 * sc)) * v - 120 * math.sin(v * math.pi) * sc
                o.append(_c(xx, yy, 10 * sc, GOLD, 1.0, INK, 2 * sc))
        elif name == "smellcoin":
            p = pose(ll=6, rl=-6, lean=6, head=4)
            reach(p, 1, 120, -280, lean=6)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="grin", brow=-4)
            hx = cx + f * 128 * sc
            hy = gy - 290 * sc
            o.append(_c(hx, hy, 14 * sc, GOLD, 1.0, INK, 2.5 * sc))
            o.append(_spark(hx, hy, sc * 0.6, seed + 4, t))
        else:
            sn = 0.5 + 0.5 * math.sin(t * 6)
            p = pose(ll=6, rl=-6, lean=14 + 6 * sn, head=10)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="closed" if t < 1.2 else "open", mouth="o" if t < 1.2 else "flat", brow=12)
            hx, hy = W(40, -290)
            for j in range(2):
                v = (t * 2 + j / 2) % 1.0
                o.append(ink([(hx + f * (40 - 30 * v) * sc, hy - 6 * sc - 10 * j * sc), (hx + f * (60 - 30 * v) * sc, hy - 10 * sc - 10 * j * sc)], 3 * sc, seed + 5 + j,
                             amp=0.2, color=INK, opacity=1 - v))
            if t > 1.2:
                o.append(_speech(hx + f * 40 * sc, hy - 100 * sc, sc * 0.8, seed + 7, "?"))

    elif name == "worms":
        p = pose(ll=6, rl=-6, lean=8, head=12)
        reach(p, 1, 90, -260, lean=8)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="wavy", brow=16, gaze=(3, 0))
        hx, hy = W(90, -260)
        o.append(_magnifier(hx + sx * 30 * sc, hy - 20 * sc, sc * 1.1, seed + 2, rot=-30 * sx))
        bx, by = _onscreen(F(330), gy - 330 * sc, 130 * sc, DW, DH)
        inner = _c(bx, by, 200 * sc, "#f6efe2") + "".join(_worm(bx - 70 * sc + (j % 2) * 40 * sc, by - 40 * sc + j * 26 * sc, sc * 1.2, seed + 10 + j, t) for j in range(4))
        o.append(_bubble(bx, by, 120 * sc, (hx + sx * 30 * sc, hy - 20 * sc), seed + 3, inner))

    elif name == "fertilize":
        A["walk"] = (t * 1.4) % 1.0
        sw = math.sin(t * 4)
        p = pose(lean=4, head=6)
        reach(p, 1, 80 + 30 * sw, -150 - 20 * sw, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = sx * _clamp(DW * 0.04 * t, 0, DW * 0.15)
        A["flip"] = sx < 0
        A["face"] = dict(eyes="open", mouth="smile", brow=4)
        X = cx + A["dx"]
        bx, by = X + sx * (80 + 30 * sw) * sc, gy - 150 * sc
        o.append(_pot(bx, by + 50 * sc, sc * 0.6, seed + 2, col=WOOD, fill=POO))
        for j in range(4):
            v = (t * 1.2 + j / 4) % 1.0
            o.append(_c(bx + sx * 160 * v * sc, by + (140 * v * v) * sc - 40 * math.sin(v * math.pi) * sc, 7 * sc, POO, 1.0, INK, 1 * sc))
        for j in range(5):
            gx_ = X - sx * (100 + 90 * j) * sc
            hgt = _clamp(t * 0.8 - j * 0.15, 0, 1)
            if hgt > 0:
                o.append(ink([(gx_, gy), (gx_, gy - 60 * hgt * sc)], 4 * sc, seed + 10 + j, amp=0.2, color=LEAF_D))
                o.append(_e(gx_ + 10 * sc, gy - 50 * hgt * sc, 12 * hgt * sc, 6 * hgt * sc, LEAF, 1.0, INK, 1 * sc, rot=-30))

    # ============================================================ greece
    elif name == "pickpebbles":
        pick = math.sin(t * 4)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=34, head=24)
        reach(p, 1, 110 + 20 * pick, -60 - 40 * max(0, pick), lean=34)
        reach(p, -1, 60, -160, lean=34)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="open", mouth="smile", brow=4, gaze=(3, 3))
        r = random.Random(seed)
        for j in range(7):
            pre.append(_pebble(F(80 + r.uniform(0, 260)), gy - r.uniform(0, 10) * sc, sc * r.uniform(0.8, 1.3), seed + j))
        hx, hy = W(60, -160, A["dy"])
        n = min(3, int(t / 0.6) + 1)
        for j in range(n):
            o.append(_pebble(hx + (j - 1) * 16 * sc, hy - 6 * sc - (j % 2) * 8 * sc, sc * 0.9, seed + 20 + j))

    elif name == "threestones":
        n = min(3, int(t / 0.5) + 1)
        p = pose(ll=6, rl=-6, lean=-4, head=-4)
        reach(p, 1, 80, -320, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint" if n < 3 else "open", mouth="smile" if n == 3 else "flat", brow=4)
        hx, hy = W(80, -330)
        for j in range(n):
            o.append(_pebble(hx + (j - 1) * 30 * sc, hy - 30 * sc, sc * 1.3, seed + 2 + j))
            o.append(_c(hx + (j - 1) * 30 * sc, hy - 80 * sc, 12 * sc, "#fffdf6", 1.0, INK, 2 * sc))
            o.append(ink([(hx + (j - 1) * 30 * sc - 2 * sc, hy - 86 * sc), (hx + (j - 1) * 30 * sc, hy - 74 * sc)], 3 * sc, seed + 10 + j, amp=0.1))
        if n == 3:
            o.append(_tick(hx + sx * 100 * sc, hy - 40 * sc, sc, seed + 20))

    elif name == "enemyshard":
        p = pose(ll=6, rl=-6, lean=2, head=6)
        reach(p, 1, 80, -290, lean=2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="grin", brow=-14)
        hx, hy = W(84, -300)
        o.append(_shard(hx, hy - 20 * sc, sc * 1.8, seed + 2, rot=sx * 10 * math.sin(t * 2), face=True))
        o.append(_spark(hx + sx * 70 * sc, hy - 80 * sc, sc * 0.6, seed + 3, t, col=RED))

    # ============================================================ china
    elif name == "pigtoilet":
        H_ = 170
        p = sitting(lean=-4, head=-6)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = (50 - H_) * sc
        A["shadow"] = False
        A["face"] = dict(eyes="closed", mouth="smile", brow=4)
        top = gy - (H_ + 80) * sc
        pre.append(rect(cx - 150 * sc, top - 300 * sc, cx + 150 * sc, top + 20 * sc, seed + 2, "#c9a46a", INK, 4 * sc, 0.6))
        pre.append(blob([(cx - 190 * sc, top - 300 * sc), (cx, top - 400 * sc), (cx + 190 * sc, top - 300 * sc)], seed + 3, "#8a6a3a", 0.5, outline=INK, w=4 * sc))
        for xx in (cx - 130 * sc, cx + 130 * sc):
            pre.append(ink([(xx, top + 20 * sc), (xx, gy)], 12 * sc, seed + 4, amp=0.3, color=WOOD_D))
        o.append(rect(cx - 150 * sc, top - 20 * sc, cx + 150 * sc, top + 20 * sc, seed + 5, "#b8925a", INK, 4 * sc, 0.5))
        fx0, fx1 = cx - 260 * sc, cx + 260 * sc
        o.append(_pig(cx + sx * 40 * sc, gy, sc * 1.1, seed + 6, t, f=-sx))
        for j in range(7):
            xx = fx0 + j * (fx1 - fx0) / 6
            o.append(ink([(xx, gy), (xx, gy - 90 * sc)], 6 * sc, seed + 10 + j, amp=0.3, color=WOOD))
        o.append(ink([(fx0, gy - 70 * sc), (fx1, gy - 70 * sc)], 5 * sc, seed + 20, amp=0.4, color=WOOD))
        v = (t * 0.7) % 1.0
        if v < 0.5:
            o.append(_c(cx, top + 30 * sc + (gy - top - 120 * sc) * (v / 0.5) ** 2, 9 * sc, POO, 1.0, INK, 1.5 * sc))
        o.append(_hearts(cx + sx * 100 * sc, gy - 170 * sc, sc * 0.6, seed + 21, t, 2))

    elif name == "cycle":
        p = pose(ll=6, rl=-6, lean=0, head=4)
        reach(p, 1, 120, -250 + 20 * math.sin(t * 3), lean=0)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=8)
        ccx, ccy = F(380), gy - 300 * sc
        R_ = 170 * sc
        icons = []
        for j in range(4):
            a_ = -math.pi / 2 + j * math.pi / 2
            ix, iy = ccx + math.cos(a_) * R_, ccy + math.sin(a_) * R_ * 0.8
            icons.append((ix, iy))
            o.append(_c(ix, iy, 52 * sc, "#fffdf6", 1.0, INK, 3 * sc))
        (x0, y0), (x1, y1), (x2, y2), (x3, y3) = icons
        o.append(_pig(x0, y0 + 30 * sc, sc * 0.45, seed + 2, t))
        for g_ in range(5):
            o.append(ink([(x1 - 20 * sc + g_ * 10 * sc, y1 + 30 * sc), (x1 - 20 * sc + g_ * 10 * sc, y1 - 30 * sc)], 3 * sc, seed + 3 + g_, amp=0.3, color=GOLD))
        o.append(_bowl(x2, y2 + 4 * sc, sc * 0.6, seed + 9, fill="#e8e0c8"))
        o.append(_c(x3, y3 - 14 * sc, 14 * sc, "#f3e2c6", 1.0, INK, 2.5 * sc))
        o.append(ink([(x3, y3), (x3, y3 + 30 * sc)], 3 * sc, seed + 10, amp=0.1))
        for j in range(4):
            a0 = -math.pi / 2 + j * math.pi / 2 + 0.45
            a1 = a0 + math.pi / 2 - 0.9
            pts = [(ccx + math.cos(a0 + (a1 - a0) * i / 8) * R_, ccy + math.sin(a0 + (a1 - a0) * i / 8) * R_ * 0.8) for i in range(9)]
            o.append(ink(pts, 5 * sc, seed + 20 + j, amp=0.2, color=RED))
            o.append(_arrow(pts[-2], pts[-1], 5 * sc, seed + 30 + j))
        o.append('<g transform="rotate(%.1f %.1f %.1f)"></g>' % (t * 40, ccx, ccy))

    elif name == "hygienestick":
        p = pose(ll=6, rl=-6, lean=4, head=8)
        reach(p, 1, 70, -290 + 8 * math.sin(t * 2), lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o", brow=10, gaze=(3, -1))
        hx, hy = W(70, -290)
        o.append(ink([(hx - sx * 10 * sc, hy + 40 * sc), (hx + sx * 30 * sc, hy - 90 * sc)], 7 * sc, seed + 2, amp=0.2, color="#c9a46a"))
        o.append(blob(circle_pts(hx + sx * 24 * sc, hy - 66 * sc, 16 * sc, 12, ry=30 * sc), seed + 3, "#e8dcc0", 0.5, outline=INK, w=2.5 * sc))
        o.append(_spark(hx + sx * 60 * sc, hy - 120 * sc, sc * 0.6, seed + 4, t))

    elif name in ("papersheet", "scholarpaper", "papermountain", "bigsheet", "perfumesheet"):
        if name == "bigsheet":
            p = pose(la=150, le=20, ra=150, re=20, ll=6, rl=-6, lean=-4, head=-6)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="wide", mouth="o", brow=12)
            pre.append(_sheet(cx, gy - 300 * sc, 300 * sc, 420 * sc, sc, seed + 2, rot=3 * math.sin(t * 2)))
        elif name == "papermountain":
            p = pose(ll=6, rl=-6, lean=-8, head=-16)
            reach(p, 1, 80, -360, lean=-8)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="wide", mouth="o", brow=14, gaze=(3, -3))
            mx = F(330)
            n = int(_clamp(t / 0.12, 3, 26))
            for j in range(n):
                yy = gy - 10 * sc - j * 16 * sc
                pre.append(_sheet(mx + 6 * math.sin(j * 1.3) * sc, yy, 260 * sc, 22 * sc, sc, seed + j))
        else:
            p = pose(ll=6, rl=-6, lean=0, head=4)
            reach(p, 1, 110, -250, lean=0)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="closed" if name == "perfumesheet" else "open", mouth="smile", brow=6)
            hx, hy = W(170, -290)
            if name == "scholarpaper":
                if t < 1.1:
                    o.append(_scroll(hx, hy - 40 * sc, sc, seed + 2, unroll=ease(_clamp(t / 0.5, 0, 1))))
                    A["face"] = dict(eyes="squint", mouth="frown", brow=-12)
                    if t > 0.5:
                        o.append(_X((hx - 60 * sc, hy - 50 * sc), (hx + 60 * sc, hy + 110 * sc), sc * 0.8, seed + 3))
                else:
                    o.append(_sheet(hx, hy, 110 * sc, 140 * sc, sc, seed + 4, rot=-6))
                    o.append(_tick(hx + sx * 90 * sc, hy - 80 * sc, sc, seed + 5))
            else:
                o.append(_sheet(hx, hy, 120 * sc, 150 * sc, sc, seed + 6, col="#fde8ef" if name == "perfumesheet" else PAPER, rot=-6,
                                perfume=name == "perfumesheet", t=t))
                if name == "papersheet":
                    o.append(_spark(hx + sx * 70 * sc, hy - 100 * sc, sc * 0.8, seed + 7, t))

    # ============================================================ middle ages
    elif name in ("garderobe", "moatno", "clothesmoths"):
        wx = F(220)
        if name == "garderobe":
            p = pose(ll=6, rl=-6, lean=-8, head=-20)
            reach(p, 1, 80, -360, lean=-8)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="wide", mouth="o", brow=12, gaze=(3, -3))
            pre.append(_castle_wall(wx, gy - 40 * sc, sc, seed + 2, f=sx))
            pre.append(_moat(wx - sx * 200 * sc, wx + sx * 620 * sc, gy + 10 * sc, sc, seed + 3, t))
            v = (t * 0.8) % 1.0
            cxh = wx + sx * 20 * sc - sx * 55 * sc
            if v < 0.6:
                o.append(_c(cxh, gy - 300 * sc + 280 * (v / 0.6) ** 2 * sc, 10 * sc, POO, 1.0, INK, 1.5 * sc))
            else:
                o.append(_drops(cxh, gy - 20 * sc, sc * 1.3, seed + 4, (v - 0.6) * 5, col=MOAT))
        elif name == "moatno":
            wag = math.sin(t * 10)
            p = pose(ll=6, rl=-6, lean=-2, head=8 * math.sin(t * 6))
            reach(p, 1, 60 + 16 * wag, -300, lean=-2)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="frown", brow=-14)
            o.append(_moat(cx - 700 * sc, cx + 700 * sc, gy + 40 * sc, sc * 1.3, seed + 3, t))
            o.append(_poop(F(300), gy + 10 * sc, sc * 0.6, seed + 4, t, flies=True, steam=True))
            o.append(_X((F(240), gy - 80 * sc), (F(360), gy + 20 * sc), sc * 0.6, seed + 5))
        else:
            p = pose(ll=6, rl=-6, lean=0, head=4)
            reach(p, 1, 120, -300, lean=0)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="squint", mouth="smile", brow=-4)
            rx0, rx1 = F(160), F(460)
            o.append(ink([(rx0, gy - 380 * sc), (rx1, gy - 380 * sc)], 7 * sc, seed + 2, amp=0.2, color=WOOD_D))
            for j, col in enumerate(("#8a4a5a", "#4a6a8a", "#7a8a4a")):
                xx = rx0 + (rx1 - rx0) * (j + 0.5) / 3
                o.append(blob([(xx - 40 * sc, gy - 370 * sc), (xx + 40 * sc, gy - 370 * sc), (xx + 50 * sc, gy - 230 * sc), (xx - 50 * sc, gy - 230 * sc)], seed + 3 + j,
                              col, 0.5, outline=INK, w=3 * sc))
            o.append(_stink((rx0 + rx1) / 2, gy - 220 * sc, sc, seed + 10, t, n=3))
            for j in range(4):
                v = (t * 0.7 + j / 4) % 1.0
                mx = (rx0 + rx1) / 2 + sx * (100 + 500 * v) * sc
                my = gy - 300 * sc - 80 * v * sc + 20 * math.sin(t * 9 + j) * sc
                w_ = 0.6 + 0.4 * math.sin(t * 30 + j)
                o.append(_e(mx - 8 * sc, my, 10 * sc, 7 * sc * w_, "#d8ccb0", 1.0 - v, INK, 1 * sc))
                o.append(_e(mx + 8 * sc, my, 10 * sc, 7 * sc * w_, "#d8ccb0", 1.0 - v, INK, 1 * sc))

    elif name == "gongfarmer":
        dig = math.sin(t * 4)
        p = pose(ll=20, lk=-30, rl=-14, rk=-6, lean=20 + 10 * dig, head=14)
        reach(p, 1, 110, -120 - 50 * dig, lean=20)
        reach(p, -1, 80, -160 - 40 * dig, lean=20)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="wavy", brow=16)
        pre.append(_dark(DW, DH, 0.35))
        px_ = F(250)
        pre.append(blob(circle_pts(px_, gy + 4 * sc, 150 * sc, 16, ry=26 * sc), seed + 2, POO_D, 0.6, outline=INK, w=3 * sc))
        hx, hy = W(110, -120 - 50 * dig)
        o.append(ink([(hx - sx * 80 * sc, hy - 60 * sc), (hx + sx * 40 * sc, hy + 50 * sc)], 7 * sc, seed + 3, amp=0.2, color=WOOD_D))
        o.append(blob([(hx + sx * 30 * sc, hy + 40 * sc), (hx + sx * 70 * sc, hy + 40 * sc), (hx + sx * 64 * sc, hy + 76 * sc), (hx + sx * 36 * sc, hy + 76 * sc)],
                      seed + 4, "#8d8a84", 0.3, outline=INK, w=2 * sc))
        o.append(_pot(F(-120), gy, sc * 0.8, seed + 5, col=WOOD, fill=POO))
        o.append(_stink(px_, gy - 60 * sc, sc * 1.2, seed + 6, t, n=3))
        o.append(_moon(cx - sx * 380 * sc, gy - 520 * sc, sc, seed + 7, t))
        o.append(_torch(F(-250), gy - 120 * sc, sc * 0.8, seed + 8, t))

    elif name == "flushqueen":
        pull = ease(_clamp((t - 0.4) / 0.3, 0, 1)) * (1 - ease(_clamp((t - 1.0) / 0.3, 0, 1)))
        p = pose(ll=6, rl=-6, lean=-4, head=-10)
        reach(p, 1, 100, -340 + 30 * pull, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="grin", brow=6, gaze=(3, -2))
        tx = F(230)
        pre.append(rect(tx - 60 * sc, gy - 470 * sc, tx + 60 * sc, gy - 400 * sc, seed + 2, WOOD, INK, 3 * sc, 0.4))
        pre.append(ink([(tx, gy - 400 * sc), (tx, gy - 140 * sc)], 6 * sc, seed + 3, amp=0.2, color="#8d8a84"))
        pre.append(_seat_block(tx, gy, sc, seed + 4, col=WOOD, h=100, w=70))
        hx, hy = W(100, -340 + 30 * pull)
        o.append(ink([(tx + 40 * sc, gy - 400 * sc), (hx, hy)], 3 * sc, seed + 5, amp=0.2, color="#8d8a84"))
        if pull > 0.3:
            for j in range(5):
                a_ = t * 8 + j * 1.2
                o.append(_c(tx + math.cos(a_) * 30 * sc, gy - 100 * sc + math.sin(a_) * 8 * sc, 6 * sc, WATER, 1.0, INK, 1 * sc))
        cx_, cy_ = tx, gy - 540 * sc
        o.append(blob([(cx_ - 40 * sc, cy_ + 20 * sc), (cx_ - 44 * sc, cy_ - 20 * sc), (cx_ - 20 * sc, cy_), (cx_, cy_ - 30 * sc), (cx_ + 20 * sc, cy_),
                       (cx_ + 44 * sc, cy_ - 20 * sc), (cx_ + 40 * sc, cy_ + 20 * sc)], seed + 6, GOLD, 0.3, outline=INK, w=3 * sc))
        o.append(_spark(cx_, cy_, sc, seed + 7, t))

    # ============================================================ modern
    elif name in ("tpbox", "newspaperwipe", "corncob", "hugroll"):
        p = pose(ll=6, rl=-6, lean=0, head=4)
        if name == "hugroll":
            reach(p, 1, 30, -200, lean=0)
            reach(p, -1, 20, -200, lean=0)
        else:
            reach(p, 1, 110, -250 + 8 * math.sin(t * 2), lean=0)
        A["pose"] = mix_pose(base, p, k)
        hx, hy = W(150, -270)
        if name == "tpbox":
            A["face"] = dict(eyes="open", mouth="smile", brow=6)
            o.append(rect(hx - 50 * sc, hy - 70 * sc, hx + 50 * sc, hy + 30 * sc, seed + 2, "#e8dcc0", INK, 3 * sc, 0.4))
            o.append(rect(hx - 40 * sc, hy - 40 * sc, hx + 40 * sc, hy - 10 * sc, seed + 3, "#c9604a", INK, 2 * sc, 0.2))
            o.append(_spark(hx + sx * 70 * sc, hy - 90 * sc, sc * 0.7, seed + 4, t))
        elif name == "newspaperwipe":
            A["face"] = dict(eyes="squint", mouth="wavy", brow=14)
            o.append(_sheet(hx, hy - 20 * sc, 140 * sc, 170 * sc, sc, seed + 5, col=NEWS, rot=-8, lines=True))
            if t > 0.8:
                o.append(_speech(hx + sx * 120 * sc, hy - 120 * sc, sc * 0.8, seed + 6, "?"))
        elif name == "corncob":
            A["face"] = dict(eyes="wide", mouth="o", brow=22)
            A["dx"] = 2 * math.sin(t * 25) * sc
            o.append(_corn(hx, hy - 30 * sc, sc * 1.3, seed + 7, rot=sx * 20 * math.sin(t * 2)))
            o.append(_drops(hx - sx * 70 * sc, hy - 60 * sc, sc, seed + 8, t * 1.5))
            if t > 0.5:
                o.append(_speech(hx + sx * 110 * sc, hy - 130 * sc, sc, seed + 9, "!"))
        else:
            A["face"] = dict(eyes="closed", mouth="smile", brow=4, blush=True)
            rx, ry = W(30, -200)
            o.append(_roll(rx, ry, sc * 1.6, seed + 10, rot=-10 * sx))
            o.append(_hearts(rx, ry - 120 * sc, sc, seed + 11, t, 3))

    elif name == "moderntoilet":
        p = sitting(lean=-8, head=-10, top=95)
        reach(p, 1, 50, -160, lean=-8)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="smile", brow=4)
        pre.append(_toilet_modern(cx, gy, sc * 1.05, seed + 2, f=sx))
        o.append(_roll(F(170), gy - 230 * sc, sc * 0.8, seed + 3))
        hx, hy = W(0, -400, A["dy"])
        o.append(_spark(hx, hy, sc, seed + 4, t, col=GOLD))

    return _finish(A, pre, o)
