# -*- coding: utf-8 -*-
"""Acting for "How Did Ancient Humans Sleep?" (the storyteller cut): every
sentence acted out - the sun going down with no walls around you, the bed in
the branches and the fall out of it, sleeping by the fire, the grass beds on
their ash, the bug-spray leaves, burning the old bed, the night watch, the
sleep tracker, the cold clock, the fur pile, the mammoth-bone hut, the stone
pillow, the Egyptian headrest, the fishing net over the bed, the tower, the
dream book, and the phone glowing in a modern bedroom.

Same contract as inkline_acting.action(). Pure functions of time and seed.
Something moves on every one of them all the time.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, PAPER_LIGHT, RED, pose, mix_pose, ease
from inkline_acting import _base, _ramp, _clamp, _dust, reach
from inkline_acting_pleasure import (_W, _heart, _hearts, _bone, _stars, _torch, _drops, _sit,
                                     BONE, WOOD, WOOD_D, OCHRE, WATER, WATER_D, GOLD)
from inkline_acting_afterdeath import _c, _e, _bubble, _arrow, _glow, _stink, _thermo, _clockface
from inkline_acting_pleasure2 import (_X, _spark, _zzz, _puffs, _snowfall, _eye_pair, _spear, _dirt, _horse, _bison,
                                      _magnifier, _scroll, _skeleton, _speech, _onscreen, _dark, _water_band, _phone,
                                      _finish, STONE, STONE_D, PAPYRUS)

GRASS, GRASS_D = "#dcc66a", "#a58c3a"
LEAF, LEAF_D = "#74b45e", "#3f7a3a"
ASH, ASH_D = "#b3afa8", "#86827b"
FUR, FUR_D = "#9a6a44", "#5e3b24"
BARK, BARK_D = "#7a5538", "#523621"
CANOPY, CANOPY_D = "#4f8f4a", "#2f5f30"
MUD, MUD_D = "#c9a173", "#9a7650"
SKY_NIGHT = "#1b2347"
MOON = "#f6f0d6"
SCREEN = "#9fd3ff"
SUN = "#f4b13c"
CROC, CROC_D = "#6f9a4a", "#476a2e"
CHIMP, CHIMP_F = "#4a3426", "#c9a27e"
BUG = "#2b2420"
NET = "#e9e2cf"
EYE_GLOW = "#f4d34c"


# ------------------------------------------------------------------ helpers
def _campfire(x, gy, s, seed, t, k=1.0, lit=1.0):
    """Two crossed logs, a ring of stones, a flickering flame, sparks going up."""
    f = 1 + 0.14 * math.sin(t * 13 + seed) + 0.09 * math.sin(t * 23)
    o = []
    if lit > 0:
        o.append(_c(x, gy - 50 * s * k, 190 * s * k * f, "#f0b54c", 0.13 * lit))
        o.append(_c(x, gy - 40 * s * k, 110 * s * k * f, "#f6c95c", 0.16 * lit))
    for j in range(5):
        sx_ = x + (j - 2) * 22 * s * k
        o.append(blob(circle_pts(sx_, gy - 4 * s, 13 * s * k, 10, ry=9 * s * k), seed + j, STONE, 0.4, outline=INK, w=2 * s))
    o.append(ink([(x - 46 * s * k, gy - 4 * s), (x + 40 * s * k, gy - 22 * s * k)], 13 * s * k, seed + 7, amp=0.3, color=INK))
    o.append(ink([(x - 46 * s * k, gy - 4 * s), (x + 40 * s * k, gy - 22 * s * k)], 9 * s * k, seed + 8, amp=0.3, color=WOOD_D))
    o.append(ink([(x + 46 * s * k, gy - 4 * s), (x - 40 * s * k, gy - 22 * s * k)], 13 * s * k, seed + 9, amp=0.3, color=INK))
    o.append(ink([(x + 46 * s * k, gy - 4 * s), (x - 40 * s * k, gy - 22 * s * k)], 9 * s * k, seed + 10, amp=0.3, color=WOOD))
    if lit > 0:
        h = 90 * s * k * f * lit
        o.append(blob([(x - 34 * s * k, gy - 16 * s * k), (x - 22 * s * k, gy - 16 * s * k - h * 0.6), (x - 6 * s * k, gy - 16 * s * k - h * 0.45),
                       (x + 2 * s * k, gy - 16 * s * k - h), (x + 14 * s * k, gy - 16 * s * k - h * 0.5), (x + 26 * s * k, gy - 16 * s * k - h * 0.7),
                       (x + 34 * s * k, gy - 16 * s * k)], seed + 11 + int(t * 8) % 3, "#e0563f", 1.0, outline=INK, w=2.5 * s))
        o.append(blob([(x - 18 * s * k, gy - 18 * s * k), (x - 6 * s * k, gy - 18 * s * k - h * 0.45), (x + 4 * s * k, gy - 18 * s * k - h * 0.6),
                       (x + 18 * s * k, gy - 18 * s * k)], seed + 15, "#f6c95c", 0.6))
        for j in range(4):
            u = (t * 0.9 + j / 4) % 1.0
            o.append(_c(x + (14 * math.sin(t * 3 + j * 2) + (j - 1.5) * 10) * s * k, gy - (40 + 200 * u) * s * k, 3.2 * s * k, "#ffcf5a", 1 - u))
    return "".join(o)


def _grassbed(x0, x1, gy, s, seed, h=26, col=GRASS, edge=GRASS_D, grow=1.0, dirty=0.0):
    """A low heap of grass laid on the floor between x0 and x1."""
    if grow <= 0.02:
        return ""
    a, b = min(x0, x1), max(x0, x1)
    m = (a + b) / 2
    w = (b - a) / 2 * (0.3 + 0.7 * grow)
    hh = h * s * grow
    o = [blob([(m - w, gy + 4 * s), (m - w * 0.9, gy - hh * 0.8), (m - w * 0.4, gy - hh), (m + w * 0.4, gy - hh * 1.05), (m + w * 0.9, gy - hh * 0.8),
               (m + w, gy + 4 * s)], seed, col if dirty < 0.5 else "#b9a56a", 0.6, outline=INK, w=2.5 * s)]
    r = random.Random(seed)
    n = int(12 * grow) + 2
    for j in range(n):
        xx = m - w * 0.95 + 2 * w * 0.95 * j / max(1, n - 1)
        top = gy - hh * (0.7 + 0.3 * r.random())
        o.append(ink([(xx - 10 * s, gy - 2 * s), (xx + r.uniform(-14, 14) * s, top - 10 * s)], 2.5 * s, seed + 10 + j, amp=0.4, color=edge))
    for j in range(int(6 * dirty)):
        o.append(_c(m + r.uniform(-w, w) * 0.8, gy - hh * r.uniform(0.2, 0.8), 5 * s, "#6b5a3a", 0.8))
    return "".join(o)


def _leaves(x0, x1, y, s, seed, n=9, col=LEAF, edge=LEAF_D, op=1.0):
    r = random.Random(seed)
    o = []
    for j in range(n):
        lx = x0 + (x1 - x0) * (j + 0.5) / n + r.uniform(-8, 8) * s
        ly = y - r.uniform(0, 14) * s
        o.append(_e(lx, ly, 18 * s, 8 * s, col, op, edge, 1.8 * s, rot=r.uniform(-40, 40)))
    return "".join(o)


def _fur(x0, x1, top, gy, s, seed, col=FUR, edge=FUR_D, op=1.0):
    """A shaggy fur blanket over a sleeper, from top down to the ground."""
    a, b = min(x0, x1), max(x0, x1)
    o = [blob([(a, gy + 2 * s), (a + 14 * s, top + 10 * s), (a + (b - a) * 0.35, top - 6 * s), (a + (b - a) * 0.7, top + 2 * s), (b - 10 * s, top + 14 * s),
               (b, gy + 2 * s)], seed, col, 0.8, outline=INK, w=3 * s, opacity=op)]
    r = random.Random(seed)
    for j in range(9):
        xx = a + (b - a) * (j + 0.5) / 9
        o.append(ink([(xx, top + 18 * s), (xx + r.uniform(-6, 6) * s, top + 34 * s)], 2.5 * s, seed + 5 + j, amp=0.3, color=edge, opacity=op))
    for j in range(7):
        xx = a + (b - a) * (j + 0.5) / 7
        o.append(ink([(xx - 4 * s, gy), (xx, gy - 12 * s), (xx + 4 * s, gy)], 2 * s, seed + 20 + j, amp=0.3, color=edge, opacity=op))
    return "".join(o)


def _tree(x, gy, s, seed, by, side=1, bx0=None, bx1=None, t=0.0):
    """A trunk at x and one thick branch at height by (screen y) reaching to `side`."""
    bx0 = x if bx0 is None else bx0
    bx1 = x + side * 360 * s if bx1 is None else bx1
    o = [blob([(x - 30 * s, gy + 4 * s), (x - 22 * s, by - 160 * s), (x + 22 * s, by - 160 * s), (x + 34 * s, gy + 4 * s)], seed, BARK, 0.8, outline=INK, w=4 * s)]
    o.append(ink([(x - 6 * s, gy - 40 * s), (x - 2 * s, by)], 2.5 * s, seed + 1, amp=1.0, color=BARK_D))
    o.append(blob([(bx0, by - 12 * s), (bx1, by - 6 * s), (bx1, by + 8 * s), (bx0, by + 18 * s)], seed + 2, BARK, 0.6, outline=INK, w=4 * s))
    sw = 6 * math.sin(t * 0.9) * s
    for j, (dx, dy, rr) in enumerate(((-120, -230, 120), (60, -260, 140), (200, -200, 110), (-20, -330, 120))):
        o.append(blob(circle_pts(x + side * dx * s + sw, by + dy * s, rr * s, 16, ry=rr * 0.75 * s), seed + 5 + j, CANOPY, 1.2, outline=INK, w=3 * s))
    return "".join(o)


def _canopy_front(x, by, s, seed, side, t):
    """A few leaves hanging in front of the branch (drawn over the sleeper)."""
    sw = 4 * math.sin(t * 1.3)
    o = []
    for j, dx in enumerate((-60, 120, 260)):
        o.append(_e(x + side * dx * s + sw * s, by - 150 * s + j * 12 * s, 26 * s, 12 * s, LEAF, 0.95, INK, 2 * s, rot=20 * j))
    return "".join(o)


def _chimp(x, y, s, seed, t, f=1, bend=0.0):
    """A cartoon chimp sitting at (x, y) (its seat), facing f, one arm bending a branch."""
    o = [blob(circle_pts(x, y - 50 * s, 46 * s, 16, ry=52 * s), seed, CHIMP, 0.6, outline=INK, w=3 * s)]
    hx, hy = x + f * 18 * s, y - 120 * s
    o.append(_c(hx - f * 34 * s, hy - 4 * s, 12 * s, CHIMP_F, 1.0, INK, 2.5 * s))
    o.append(_c(hx, hy, 34 * s, CHIMP, 1.0, INK, 3 * s))
    o.append(blob(circle_pts(hx + f * 10 * s, hy + 6 * s, 24 * s, 14, ry=20 * s), seed + 1, CHIMP_F, 0.4, outline=INK, w=2 * s))
    o.append(_c(hx + f * 6 * s, hy - 4 * s, 3.5 * s, INK))
    o.append(_c(hx + f * 20 * s, hy - 4 * s, 3.5 * s, INK))
    o.append(ink([(hx + f * 4 * s, hy + 16 * s), (hx + f * 22 * s, hy + 14 * s)], 2.5 * s, seed + 2, amp=0.2))
    a = math.radians(-30 + 80 * bend)
    sh = (x + f * 30 * s, y - 80 * s)
    hd = (sh[0] + f * math.cos(a) * 90 * s, sh[1] - math.sin(a) * 90 * s)
    o.append(ink([sh, hd], 14 * s, seed + 3, amp=0.3, color=INK))
    o.append(ink([sh, hd], 10 * s, seed + 4, amp=0.3, color=CHIMP))
    o.append(ink([(x - f * 30 * s, y - 70 * s), (x - f * 10 * s, y - 6 * s)], 12 * s, seed + 5, amp=0.3, color=CHIMP))
    return "".join(o)


def _nest(x, y, s, seed, grow=1.0):
    """A springy platform of bent branches lined with leaves (top at y)."""
    w = 120 * s * (0.3 + 0.7 * grow)
    o = [blob([(x - w, y - 6 * s), (x + w, y - 6 * s), (x + w * 0.8, y + 26 * s), (x - w * 0.8, y + 26 * s)], seed, "#8a6a3a", 0.8, outline=INK, w=3 * s)]
    for j in range(5):
        o.append(ink([(x - w + j * w / 2.5, y + 22 * s), (x - w * 0.8 + j * w / 2.5 + 40 * s, y - 2 * s)], 3 * s, seed + 2 + j, amp=0.5, color=BARK_D))
    o.append(_leaves(x - w, x + w, y - 4 * s, s, seed + 10, n=int(3 + 6 * grow)))
    return "".join(o)


def _moon(x, y, s, seed, t):
    return (_c(x, y, 70 * s, MOON, 0.18) + blob(circle_pts(x, y, 38 * s, 18), seed, MOON, 0.4, outline=INK, w=2.5 * s)
            + _c(x - 10 * s, y - 8 * s, 7 * s, "#ddd4b4", 0.9) + _c(x + 12 * s, y + 10 * s, 5 * s, "#ddd4b4", 0.9))


def _sun_low(x, gy, s, seed, rise):
    """A big sun on the horizon line gy: rise 0 = hidden, 1 = sitting fully on it."""
    if rise <= 0.01:
        return ""
    R = 80 * s
    yy = gy + R - 2 * R * rise
    cid = "slclip%d" % (abs(int(seed * 13 + x)) % 10 ** 7)
    return ('<clipPath id="%s"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f"/></clipPath>' % (cid, x - R * 2, yy - R * 2, R * 4, gy - (yy - R * 2))
            + '<g clip-path="url(#%s)">%s%s</g>' % (cid, _c(x, yy, R * 1.6, SUN, 0.25), blob(circle_pts(x, yy, R, 22), seed, SUN, 0.4, outline=INK, w=3 * s)))


def _mosquito(x, y, s, seed, t):
    w = 0.5 + 0.5 * math.sin(t * 70 + seed)
    return (_e(x - 6 * s, y - 8 * s, 10 * s, 4 * s * (0.4 + w), "#e6f2fb", 0.8, INK, 1 * s, rot=-30)
            + _e(x + 6 * s, y - 8 * s, 10 * s, 4 * s * (0.4 + w), "#e6f2fb", 0.8, INK, 1 * s, rot=30)
            + _e(x, y, 4 * s, 9 * s, BUG, 1.0, rot=70)
            + ink([(x + 6 * s, y - 2 * s), (x + 20 * s, y + 4 * s)], 1.4 * s, seed, amp=0.1, color=BUG)
            + ink([(x - 3 * s, y + 4 * s), (x - 10 * s, y + 14 * s)], 1.2 * s, seed + 1, amp=0.2, color=BUG)
            + ink([(x + 2 * s, y + 4 * s), (x + 4 * s, y + 16 * s)], 1.2 * s, seed + 2, amp=0.2, color=BUG))


def _swarm(x, y, s, seed, t, n=5, R=60, push=None):
    """Mosquitoes buzzing round (x, y); push=(px, py, r) keeps them outside that circle."""
    r = random.Random(seed)
    o = []
    for j in range(n):
        a = t * r.uniform(2, 4) * (1 if j % 2 else -1) + j * 2.1
        rx = x + math.cos(a) * R * s * r.uniform(0.6, 1.2) + 10 * math.sin(t * 9 + j) * s
        ry = y + math.sin(a * 1.3) * R * 0.6 * s + 8 * math.cos(t * 11 + j) * s
        if push:
            px, py, pr = push
            d = math.hypot(rx - px, ry - py)
            if d < pr:
                k = pr / max(d, 1)
                rx, ry = px + (rx - px) * k, py + (ry - py) * k
        o.append(_mosquito(rx, ry, s, seed + j, t))
    return "".join(o)


def _ant(x, y, s, seed, t):
    lg = 3 * math.sin(t * 20 + seed) * s
    return (_c(x - 8 * s, y, 4.5 * s, BUG) + _c(x, y - 1 * s, 3.5 * s, BUG) + _c(x + 7 * s, y - 2 * s, 4 * s, BUG)
            + ink([(x - 4 * s + lg, y + 6 * s), (x - 2 * s, y), (x + 2 * s - lg, y + 6 * s)], 1.3 * s, seed, amp=0.1, color=BUG))


def _wristband(x, y, s, seed, t):
    p = 0.5 + 0.5 * math.sin(t * 4)
    return (rect(x - 12 * s, y - 9 * s, x + 12 * s, y + 9 * s, seed, "#2d2d36", INK, 2 * s, 0.2)
            + _c(x, y, 5 * s, "#6fe3a0", 0.6 + 0.4 * p) + _c(x, y, 14 * s * (1 + p), "#6fe3a0", 0.18))


def _sleepchart(x, y, s, seed, t, w=230, h=120):
    """A little screen with a sleep graph drawing itself (no numbers)."""
    o = [rect(x - w / 2 * s, y - h / 2 * s, x + w / 2 * s, y + h / 2 * s, seed, "#fdfbf4", INK, 3 * s, 0.5)]
    for j in range(3):
        yy = y + (-30 + 30 * j) * s
        o.append(ink([(x - w / 2 * s + 12 * s, yy), (x + w / 2 * s - 12 * s, yy)], 1.4 * s, seed + 1 + j, amp=0.1, color="#d8d2c2"))
    u = _clamp(t / 1.6, 0, 1)
    lv = (0, 1, 2, 2, 1, 0, 1, 2, 1, 0, -1, 0, 1, 2, 1, 0)
    n = max(2, int(len(lv) * u))
    pts = []
    for j in range(n):
        xx = x - w / 2 * s + 14 * s + (w - 28) * s * j / (len(lv) - 1)
        pts.append((xx, y + (-30 + 30 * lv[j]) * s))
    o.append(ink(pts, 4 * s, seed + 5, amp=0.1, color="#4a63b8", sharp=True))
    o.append(_c(pts[-1][0], pts[-1][1], 5 * s, RED))
    return "".join(o)


def _hut(x, gy, s, seed, build=1.0, cut=False):
    """A mammoth-bone hut: jaw bones stacked like bricks, tusks for the roof, a skin over it.
    build 0..1 grows it; cut=True draws it as a cutaway (just the back wall + front arch)."""
    o = []
    W_, H_ = 300 * s, 260 * s
    if build > 0.0 and not cut:
        n = int(1 + 9 * _clamp(build / 0.45, 0, 1))
        for j in range(n):
            row, col = divmod(j, 5)
            bx = x - W_ * 0.8 + (col + 0.5 * (row % 2)) * W_ * 0.34
            by = gy - 30 * s - row * 52 * s
            o.append(blob([(bx - 46 * s, by + 22 * s), (bx - 40 * s, by - 18 * s), (bx + 40 * s, by - 24 * s), (bx + 48 * s, by + 22 * s), (bx, by + 8 * s)],
                          seed + j, BONE, 0.6, outline=INK, w=2.5 * s))
    tb = _clamp((build - 0.4) / 0.3, 0, 1)
    if tb > 0 and not cut:
        for j, d in enumerate((-1, 1)):
            pts = [(x + d * W_ * 0.9, gy - 80 * s), (x + d * W_ * 0.75, gy - 80 * s - H_ * 0.8 * tb), (x + d * W_ * 0.2, gy - 80 * s - H_ * 1.05 * tb), (x, gy - 80 * s - H_ * 1.1 * tb)]
            o.append(ink(pts, 22 * s, seed + 30 + j, amp=0.3, color=INK))
            o.append(ink(pts, 16 * s, seed + 32 + j, amp=0.3, color="#f3ead2"))
    sk = _clamp((build - 0.7) / 0.3, 0, 1)
    if sk > 0 or cut:
        op = 1.0 if cut else sk
        body = [(x - W_ * 1.05, gy + 4 * s), (x - W_ * 0.95, gy - 120 * s), (x - W_ * 0.6, gy - 280 * s), (x, gy - 330 * s), (x + W_ * 0.6, gy - 280 * s),
                (x + W_ * 0.95, gy - 120 * s), (x + W_ * 1.05, gy + 4 * s)]
        o.append(blob(body, seed + 40, "#b88a5c" if not cut else "#8f6a46", 0.8, outline=INK, w=4 * s, opacity=op))
        for j in range(5):
            xx = x + (j - 2) * W_ * 0.38
            o.append(ink([(xx, gy - 300 * s + abs(j - 2) * 50 * s), (xx + 10 * s, gy - 20 * s)], 2.5 * s, seed + 45 + j, amp=0.6, color="#7a5a3a", opacity=op))
        if cut:
            o.append(blob([(x - W_ * 0.85, gy + 4 * s), (x - W_ * 0.8, gy - 110 * s), (x - W_ * 0.5, gy - 240 * s), (x, gy - 280 * s), (x + W_ * 0.5, gy - 240 * s),
                           (x + W_ * 0.8, gy - 110 * s), (x + W_ * 0.85, gy + 4 * s)], seed + 50, "#5a4130", 0.8))
            for j, d in enumerate((-1, 1)):
                pts = [(x + d * W_ * 0.95, gy - 10 * s), (x + d * W_ * 0.85, gy - 160 * s), (x + d * W_ * 0.45, gy - 280 * s), (x, gy - 320 * s)]
                o.append(ink(pts, 22 * s, seed + 52 + j, amp=0.3, color=INK))
                o.append(ink(pts, 16 * s, seed + 54 + j, amp=0.3, color="#f3ead2"))
            for j in range(6):
                bx = x + (j - 2.5) * W_ * 0.36
                o.append(blob([(bx - 40 * s, gy + 4 * s), (bx - 34 * s, gy - 34 * s), (bx + 34 * s, gy - 38 * s), (bx + 40 * s, gy + 4 * s)], seed + 60 + j, BONE, 0.6,
                              outline=INK, w=2.5 * s))
    return "".join(o)


def _bed_modern(x0, x1, gy, s, seed):
    a, b = min(x0, x1), max(x0, x1)
    o = [rect(a, gy - 70 * s, b, gy - 40 * s, seed, "#f2efe8", INK, 3 * s, 0.4),
         rect(a - 8 * s, gy - 42 * s, b + 8 * s, gy - 14 * s, seed + 1, "#8a6a4a", INK, 3 * s, 0.4)]
    for xx in (a, b):
        o.append(ink([(xx, gy - 14 * s), (xx, gy)], 8 * s, seed + 2, amp=0.2, color="#6a4a32"))
    return "".join(o)


def _blanket(x0, x1, top, gy, s, seed, col="#7d95c9"):
    a, b = min(x0, x1), max(x0, x1)
    return blob([(a, gy), (a + 6 * s, top + 8 * s), (a + (b - a) * 0.5, top - 6 * s), (b - 8 * s, top + 4 * s), (b + 10 * s, gy + 10 * s)], seed, col, 0.6,
                outline=INK, w=3 * s)


def _stoneblock(x, y, s, seed):
    o = [rect(x - 38 * s, y - 34 * s, x + 38 * s, y, seed, STONE, INK, 3 * s, 0.6)]
    o.append(ink([(x - 30 * s, y - 34 * s), (x - 20 * s, y - 42 * s), (x + 20 * s, y - 42 * s), (x + 30 * s, y - 34 * s)], 3 * s, seed + 1, amp=0.3, color=STONE_D))
    return "".join(o)


def _headrest(x, y, s, seed):
    """An Egyptian headrest standing on y: a base, a pillar, a curved neck cradle."""
    o = [rect(x - 46 * s, y - 12 * s, x + 46 * s, y, seed, "#c79a5c", INK, 3 * s, 0.4),
         rect(x - 12 * s, y - 60 * s, x + 12 * s, y - 12 * s, seed + 1, "#c79a5c", INK, 3 * s, 0.4)]
    o.append(blob([(x - 56 * s, y - 92 * s), (x - 40 * s, y - 66 * s), (x, y - 58 * s), (x + 40 * s, y - 66 * s), (x + 56 * s, y - 92 * s), (x + 44 * s, y - 92 * s),
                   (x + 30 * s, y - 74 * s), (x, y - 70 * s), (x - 30 * s, y - 74 * s), (x - 44 * s, y - 92 * s)], seed + 2, "#d9ad6a", 0.3, outline=INK, w=3 * s))
    o.append(ink([(x - 20 * s, y - 40 * s), (x + 20 * s, y - 40 * s)], 2.5 * s, seed + 3, amp=0.2, color=GOLD))
    return "".join(o)


def _net_dome(x0, x1, top, gy, s, seed, t):
    a, b = min(x0, x1), max(x0, x1)
    m = (a + b) / 2
    sway = 4 * math.sin(t * 1.5) * s
    out = [(a, gy), (a + 20 * s, top + 60 * s), (m + sway, top), (b - 20 * s, top + 60 * s), (b, gy)]
    o = [blob(out, seed, NET, 0.6, outline=INK, w=3 * s, opacity=0.25)]
    o.append(ink(out, 3 * s, seed + 1, amp=0.4, color="#cfc6ae"))
    for j in range(1, 8):
        u = j / 8
        xx = a + (b - a) * u
        yy = top + 60 * s * (abs(u - 0.5) * 2) ** 1.6 + sway * 0.2
        o.append(ink([(xx, gy), (xx + (m - xx) * 0.08, yy)], 1.6 * s, seed + 2 + j, amp=0.3, color="#cfc6ae"))
    for j in range(1, 5):
        v = j / 5
        yy = top + (gy - top) * v
        w = (b - a) / 2 * (0.75 + 0.25 * v)
        o.append(ink([(m - w, yy + 6 * s), (m, yy - 6 * s), (m + w, yy + 6 * s)], 1.6 * s, seed + 12 + j, amp=0.3, color="#cfc6ae"))
    return "".join(o)


def _tower(x, gy, s, seed, h):
    o = [blob([(x - 110 * s, gy + 4 * s), (x - 92 * s, gy - h), (x + 92 * s, gy - h), (x + 110 * s, gy + 4 * s)], seed, MUD, 0.8, outline=INK, w=4 * s)]
    for j in range(6):
        yy = gy - h * (j + 0.5) / 6
        o.append(ink([(x - 100 * s, yy), (x + 100 * s, yy + 3 * s)], 2 * s, seed + 1 + j, amp=0.4, color=MUD_D))
    o.append(rect(x - 112 * s, gy - h - 14 * s, x + 112 * s, gy - h + 4 * s, seed + 10, "#b88f60", INK, 3 * s, 0.4))
    for j in range(5):
        o.append(rect(x - 120 * s + j * 2, gy - h * 0.15 - j * h * 0.17, x - 100 * s + j * 2, gy - h * 0.15 - j * h * 0.17 + 10 * s, seed + 20 + j, WOOD, INK, 2 * s, 0.2))
    return "".join(o)


def _croc(x, y, s, seed, t, f=1):
    jaw = 0.5 + 0.5 * math.sin(t * 5)
    o = [blob([(x - f * 90 * s, y), (x - f * 60 * s, y - 22 * s), (x + f * 20 * s, y - 26 * s), (x + f * 60 * s, y - 16 * s), (x + f * 110 * s, y - 12 * s),
               (x + f * 112 * s, y - 2 * s), (x + f * 60 * s, y + 4 * s), (x - f * 40 * s, y + 12 * s)], seed, CROC, 0.6, outline=INK, w=2.5 * s)]
    o.append(blob([(x + f * 50 * s, y + 4 * s), (x + f * 108 * s, y + (4 + 16 * jaw) * s), (x + f * 106 * s, y + (12 + 16 * jaw) * s), (x + f * 50 * s, y + 14 * s)],
                  seed + 1, CROC, 0.4, outline=INK, w=2 * s))
    for j in range(4):
        tx = x + f * (64 + 12 * j) * s
        o.append(blob([(tx - 3 * s, y + 2 * s), (tx + 3 * s, y + 2 * s), (tx, y + 10 * s)], seed + 3 + j, "#ffffff", 0.1, outline=INK, w=1 * s))
    o.append(_c(x + f * 40 * s, y - 24 * s, 6 * s, "#fffde0", 1.0, INK, 1.5 * s))
    o.append(_c(x + f * 42 * s, y - 24 * s, 2.5 * s, INK))
    for j in range(5):
        o.append(blob([(x + f * (-70 + 22 * j) * s, y - 18 * s), (x + f * (-62 + 22 * j) * s, y - 32 * s), (x + f * (-54 + 22 * j) * s, y - 20 * s)], seed + 10 + j, CROC_D, 0.2))
    for j, lx in enumerate((-50, 30)):
        o.append(ink([(x + f * lx * s, y + 8 * s), (x + f * (lx + 8 * math.sin(t * 6 + j)) * s, y + 26 * s)], 7 * s, seed + 20 + j, amp=0.2, color=CROC_D))
    return "".join(o)


def _tick(x, y, s, seed, col="#3f9a4a"):
    return ink([(x - 18 * s, y), (x - 4 * s, y + 16 * s), (x + 24 * s, y - 20 * s)], 9 * s, seed, amp=0.3, color=col)


def _snap(x, y, s, seed, t):
    """A jagged 'crack!' burst."""
    pts = []
    for k in range(16):
        rr = (46 if k % 2 == 0 else 20) * s * (1 + 0.08 * math.sin(t * 30))
        a = k * math.pi / 8
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr))
    return blob(pts, seed, "#fff27a", 0.5, outline=INK, w=3 * s, sharp=True) + _c(x, y, 8 * s, RED)


def _twig(x, y, s, seed, broken=0.0):
    if broken < 0.5:
        return ink([(x - 50 * s, y), (x + 50 * s, y - 4 * s)], 7 * s, seed, amp=0.3, color=WOOD_D)
    return (ink([(x - 54 * s, y + 2 * s), (x - 4 * s, y - 10 * s)], 7 * s, seed, amp=0.3, color=WOOD_D)
            + ink([(x + 4 * s, y - 10 * s), (x + 54 * s, y + 2 * s)], 7 * s, seed + 1, amp=0.3, color=WOOD_D))


def _bear(x, y, s, seed):
    o = [blob(circle_pts(x, y, 70 * s, 16, ry=38 * s), seed, "#6b4a32", 0.6, outline=INK, w=2.5 * s),
         _c(x + 64 * s, y - 14 * s, 26 * s, "#6b4a32", 1.0, INK, 2.5 * s),
         _c(x + 56 * s, y - 38 * s, 9 * s, "#6b4a32", 1.0, INK, 2 * s),
         _c(x + 84 * s, y - 8 * s, 8 * s, "#c9a27e", 1.0, INK, 1.5 * s),
         ink([(x + 62 * s, y - 16 * s), (x + 72 * s, y - 16 * s)], 2.5 * s, seed + 1, amp=0.1)]
    return "".join(o)


def _wall_icon(x, y, s, seed):
    o = [rect(x - 50 * s, y - 36 * s, x + 50 * s, y + 36 * s, seed, "#d9b38a", INK, 3 * s, 0.4)]
    for j in range(3):
        yy = y - 12 * s + j * 24 * s - 12 * s
        o.append(ink([(x - 50 * s, yy + 12 * s), (x + 50 * s, yy + 12 * s)], 2 * s, seed + 1 + j, amp=0.2))
        off = 25 * s if j % 2 else 0
        for k in range(2):
            xx = x - 25 * s + off + k * 50 * s
            if abs(xx - x) < 49 * s:
                o.append(ink([(xx, yy - 12 * s), (xx, yy + 12 * s)], 2 * s, seed + 5 + j * 2 + k, amp=0.2))
    return "".join(o)


def _door_icon(x, y, s, seed):
    return (rect(x - 30 * s, y - 50 * s, x + 30 * s, y + 46 * s, seed, "#a7743f", INK, 3 * s, 0.4)
            + _c(x + 18 * s, y, 5 * s, GOLD, 1.0, INK, 1.5 * s))


def _lock_icon(x, y, s, seed):
    return (ink([(x - 20 * s, y - 6 * s), (x - 20 * s, y - 30 * s), (x, y - 44 * s), (x + 20 * s, y - 30 * s), (x + 20 * s, y - 6 * s)], 7 * s, seed, amp=0.2, color="#8d8a84")
            + rect(x - 32 * s, y - 8 * s, x + 32 * s, y + 40 * s, seed + 1, GOLD, INK, 3 * s, 0.3)
            + _c(x, y + 14 * s, 6 * s, INK))


SKINS = ("#f3d9bf", "#e9c39f", "#d9a77c", "#f6dfc8")
HAIRS = ("#2a2320", "#5a3a22", "#2a2320", "#8a8a8a")


def _sleeper_head(x, y, s, seed, j=0, r=34):
    """A sleeping face poking out of the furs: closed eyes, a tuft of hair."""
    rr = r * s
    o = [_c(x, y, rr, SKINS[j % 4], 1.0, INK, 3 * s)]
    o.append(blob([(x - rr * 0.95, y - rr * 0.2), (x - rr * 0.7, y - rr * 1.05), (x, y - rr * 1.25), (x + rr * 0.7, y - rr * 1.05), (x + rr * 0.95, y - rr * 0.2),
                   (x + rr * 0.5, y - rr * 0.6), (x - rr * 0.5, y - rr * 0.6)], seed, HAIRS[j % 4], 0.6, outline=INK, w=2 * s))
    for d in (-1, 1):
        o.append(ink([(x + d * rr * 0.45 - 6 * s, y + 2 * s), (x + d * rr * 0.45, y + 6 * s), (x + d * rr * 0.45 + 6 * s, y + 2 * s)], 2.2 * s, seed + d, amp=0.1))
    o.append(_c(x, y + rr * 0.45, 4 * s, INK, 0.8))
    return "".join(o)


def _cat(x, gy, s, seed, t, f=1, kind="lion", walk=True, op=1.0):
    """A big cat (or a hyena) walking along the ground line gy, facing f."""
    col, dark = {"lion": ("#c9984a", "#8a6228"), "leopard": ("#e2b75a", "#3a2a1a"), "hyena": ("#a59a86", "#4a4236")}[kind]
    ph = t * 6 if walk else 0.0
    o = []
    by = gy - 70 * s
    for j, (lx, p0) in enumerate(((-60, 0.0), (-40, 3.1), (50, 1.6), (70, 4.7))):
        a = 0.45 * math.sin(ph + p0)
        o.append(ink([(x + f * lx * s, by + 10 * s), (x + f * (lx + 30 * math.sin(a)) * s, gy - 2 * s)], 12 * s, seed + j, amp=0.2, color=INK))
        o.append(ink([(x + f * lx * s, by + 10 * s), (x + f * (lx + 30 * math.sin(a)) * s, gy - 2 * s)], 8 * s, seed + 10 + j, amp=0.2, color=col))
    back = 0.0 if kind != "hyena" else 14
    o.append(blob([(x - f * 90 * s, by + back * s), (x - f * 60 * s, by - 30 * s), (x + f * 40 * s, by - 34 * s - back * s), (x + f * 90 * s, by - 20 * s),
                   (x + f * 92 * s, by + 18 * s), (x - f * 80 * s, by + 24 * s)], seed + 20, col, 0.6, outline=INK, w=3 * s))
    if kind == "leopard" or kind == "hyena":
        r = random.Random(seed)
        for j in range(9):
            o.append(_c(x + f * r.uniform(-70, 70) * s, by + r.uniform(-24, 14) * s, 5 * s, dark, 0.8))
    tw = math.sin(t * 3)
    o.append(ink([(x - f * 88 * s, by - 6 * s), (x - f * 130 * s, by - 30 * s + 10 * tw * s), (x - f * 150 * s, by - 10 * s + 10 * tw * s)], 6 * s, seed + 30, amp=0.3, color=col))
    hx, hy = x + f * 110 * s, by - 40 * s
    if kind == "lion":
        o.append(blob(circle_pts(hx - f * 10 * s, hy, 52 * s, 16), seed + 31, "#7a4a1e", 1.6, outline=INK, w=3 * s))
    for e in (-1, 1):
        o.append(_c(hx + e * 18 * s - f * 6 * s, hy - 30 * s, 10 * s, col, 1.0, INK, 2 * s))
    o.append(blob(circle_pts(hx, hy, 32 * s, 14, ry=28 * s), seed + 32, col, 0.5, outline=INK, w=3 * s))
    o.append(blob(circle_pts(hx + f * 26 * s, hy + 10 * s, 18 * s, 12, ry=13 * s), seed + 33, col, 0.4, outline=INK, w=2.5 * s))
    o.append(_c(hx + f * 40 * s, hy + 4 * s, 4 * s, INK))
    o.append(_c(hx + f * 8 * s, hy - 8 * s, 6 * s, EYE_GLOW, 1.0, INK, 1.2 * s))
    o.append(_c(hx + f * 8 * s, hy - 8 * s, 16 * s, EYE_GLOW, 0.25))
    return '<g opacity="%.2f">%s</g>' % (op, "".join(o))


def _lying(A, base, k, sc, sx, u=1.0, lift=0.0, legs=None, arms=None, eyes="closed", mouth="o"):
    """Lay the figure down on its back along -sx (head at local x -164), body `lift` rig units above the ground."""
    q = dict(la=170, le=40, ra=170, re=40, ll=10, rl=-6, lk=-20, rk=-10, lean=0, head=0)
    if legs:
        q.update(legs)
    if arms:
        q.update(arms)
    A["pose"] = mix_pose(base, pose(**q), k)
    A["rot"] = -90 * sx * u
    A["pivot"] = "hip"
    A["dy"] = (96 - lift) * sc * u
    A["free"] = True
    A["face"] = dict(eyes=eyes, mouth=mouth, brow=0)
    A["breath"] = 2.5
    return A


def _head_at(cx, gy, sc, sx, lift=0.0):
    """Where a lying figure's head is."""
    return cx - sx * 164 * sc, gy - (22 + lift) * sc


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    A = _base(base)
    k = _ramp(secs)
    t = secs
    o, pre = [], []
    W = lambda px, py, dy=0.0: _W(cx, gy, sc, sx, px, py, dy)  # noqa: E731

    # ============================================================ cold open
    if name == "nightfall":
        # the sun sinks behind the horizon, the light drains, he hugs himself and looks round
        u = _clamp(t / 2.6, 0, 1)
        look = math.sin(t * 2.2)
        p = pose(ll=4, rl=-4, lean=4, head=-4 + 10 * u)
        reach(p, 1, -20, -200, lean=4)
        reach(p, -1, 30, -210, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["flip"] = look < 0 if u > 0.5 else None
        A["face"] = dict(eyes="wide" if u > 0.5 else "open", mouth="flat" if u < 0.5 else "o", brow=10 + 8 * u, gaze=(3 * look, -1))
        hz = gy - 210 * sc
        pre.append(_sun_low(cx + sx * 400 * sc, hz, sc * 1.8, seed + 3, 1 - u))
        pre.append(_dark(DW, DH, 0.05 + 0.5 * u))
        if u > 0.6:
            o.append(_moon(cx - sx * 380 * sc, gy - 520 * sc, sc, seed + 5, t))

    elif name == "nowalls":
        # palms out, looking left and right: a wall, a door, a lock pop up - each crossed out
        sw = math.sin(t * 2.6)
        p = pose(la=70, le=40, ra=70, re=40, ll=6, rl=-6, lean=-2, head=8 * sw)
        A["pose"] = mix_pose(base, p, k)
        A["flip"] = sw < -0.2 if t > 0.4 else None
        A["face"] = dict(eyes="wide", mouth="o", brow=14, gaze=(3 * sw, -1))
        items = ((_wall_icon, -300, -420, 0.15), (_door_icon, 0, -500, 0.75), (_lock_icon, 300, -420, 1.3))
        for j, (fn, ox, oy, t0) in enumerate(items):
            if t > t0:
                a = ease(_clamp((t - t0) / 0.25, 0, 1))
                x, y = cx + ox * sc, gy + oy * sc
                o.append('<g opacity="%.2f">%s</g>' % (a, fn(x, y, sc * 1.2 * a, seed + 10 * j)))
                if t > t0 + 0.3:
                    o.append(_X((x - 60 * sc, y - 60 * sc), (x + 60 * sc, y + 60 * sc), sc, seed + 40 + j))

    elif name == "yawnsleep":
        # a huge yawn and stretch, then down onto the bare ground, eyes in the dark beyond
        if t < 1.2:
            y_ = math.sin(_clamp(t / 1.2, 0, 1) * math.pi)
            p = pose(la=150 * y_ + 6, le=20, ra=150 * y_ + 6, re=20, ll=4, rl=-4, lean=-6 * y_, head=-14 * y_)
            A["pose"] = mix_pose(base, p, k)
            A["face"] = dict(eyes="closed" if y_ > 0.4 else "squint", mouth="o", brow=6)
            if y_ > 0.3:
                hx, hy = W(30, -280)
                o.append(_puffs(hx, hy, sc, seed + 2, t, dirn=sx, col="#eef2ff", n=2))
        else:
            u = ease(_clamp((t - 1.2) / 0.5, 0, 1))
            _lying(A, base, 1.0, sc, sx, u=u)
            hx, hy = _head_at(cx, gy, sc, sx)
            if u > 0.8:
                o.append(_zzz(hx, hy - 50 * sc, sc * 1.3, seed + 3, t))
        pre.append(_dark(DW, DH, 0.35))
        for j, (ox, oy) in enumerate(((520, -200), (-560, -260), (700, -330))):
            if t > 0.5 + 0.4 * j:
                ex, ey = _onscreen(cx + sx * ox * sc, gy + oy * sc, 60 * sc, DW, DH)
                o.append(_eye_pair(ex, ey, sc * 1.1, seed + 20 + j, t, blink_ph=0.3 * j, look=-sx))

    elif name == "curlshiver":
        # curled on the bare ground, knees up, shaking, breath steaming
        sh = math.sin(t * 36)
        _lying(A, base, k, sc, sx, legs=dict(ll=70, lk=-110, rl=60, rk=-100), arms=dict(la=40, le=140, ra=40, re=140), eyes="squint", mouth="wavy")
        A["dx"] = 3 * sh * sc
        hx, hy = _head_at(cx, gy, sc, sx)
        o.append(_puffs(hx + sx * 10 * sc, hy - 20 * sc, sc, seed + 4, t, dirn=-sx, col="#eef2ff"))
        for j in range(3):
            xx = cx + sx * (-60 + 70 * j) * sc
            o.append(ink([(xx - 10 * sc, gy - 110 * sc), (xx, gy - 124 * sc + 4 * sh * sc), (xx + 10 * sc, gy - 110 * sc)], 3 * sc, seed + 10 + j, amp=0.3, color="#6aa0d8"))
        o.append(_dust(cx, gy, sc, seed + 20, gt, n=3))

    elif name in ("phonebed", "lockedbed"):
        # in a modern bed at night, wide awake, the phone's blue light on the face
        _lying(A, base, k, sc, sx, lift=56, arms=dict(la=10, le=150, ra=60, re=110), eyes="open", mouth="flat")
        A["shadow"] = False
        A["face"] = dict(eyes="open", mouth="flat", brow=-8, gaze=(2, -3))
        hx, hy = _head_at(cx, gy, sc, sx, lift=56)
        pre.append(_dark(DW, DH, 0.5))
        pre.append(_bed_modern(cx - sx * 250 * sc, cx + sx * 200 * sc, gy, sc, seed + 2))
        pre.append(blob(circle_pts(hx - sx * 10 * sc, gy - 90 * sc, 56 * sc, 14, ry=22 * sc), seed + 3, "#ffffff", 0.4, outline=INK, w=2.5 * sc))
        o.append(_blanket(cx - sx * 110 * sc, cx + sx * 200 * sc, gy - 108 * sc, gy - 40 * sc, sc, seed + 4))
        px, py = hx + sx * 40 * sc, hy - 100 * sc
        fl = 0.85 + 0.15 * math.sin(t * 7)
        o.append(blob([(px, py), (hx - 30 * sc, hy - 20 * sc), (hx + 40 * sc, hy + 10 * sc)], seed + 5, SCREEN, 0.3, opacity=0.35 * fl))
        o.append(_c(px, py, 80 * sc * fl, SCREEN, 0.25))
        o.append('<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (sx * 150, px, py, _phone(px, py, sc, seed + 6)))
        o.append(_clockface(cx + sx * 420 * sc, gy - 420 * sc, 46 * sc, seed + 7, hours=2.0 + 0.2 * t))
        if name == "lockedbed":
            dx_ = cx + sx * 380 * sc
            pre.append(rect(dx_ - 70 * sc, gy - 330 * sc, dx_ + 70 * sc, gy, seed + 8, "#8a6040", INK, 4 * sc, 0.4))
            pre.append(_c(dx_ - sx * 44 * sc, gy - 160 * sc, 7 * sc, GOLD, 1.0, INK, 1.5 * sc))
            o.append(_lock_icon(dx_ - sx * 44 * sc, gy - 210 * sc, sc * 0.8, seed + 9))
            o.append(_c(dx_ - sx * 44 * sc, gy - 200 * sc, 40 * sc * (1 + 0.1 * math.sin(t * 4)), GOLD, 0.25))

    # ============================================================ trees
    elif name in ("treedoze", "treeroll"):
        Hb = 250
        side = -sx
        tx = cx + sx * 150 * sc
        by = gy - Hb * sc
        pre.append(_tree(tx, gy, sc, seed + 2, by, side=side, bx0=tx, bx1=cx - sx * 300 * sc, t=t))
        if name == "treedoze":
            peek = (t % 2.2) > 1.6
            _lying(A, base, k, sc, sx, lift=Hb + 14, arms=dict(la=170, le=40, ra=20, re=10), eyes="open" if peek else "closed")
            A["shadow"] = False
            hx, hy = _head_at(cx, gy, sc, sx, lift=Hb + 14)
            if peek:
                A["face"] = dict(eyes="open", mouth="flat", brow=12, gaze=(-3, 2))
                o.append(_speech(hx - sx * 30 * sc, hy - 110 * sc, sc * 0.8, seed + 5, "!"))
            else:
                o.append(_zzz(hx, hy - 40 * sc, sc, seed + 4, t))
            o.append(_canopy_front(cx, by, sc, seed + 6, -sx, t))
            ex, ey = _onscreen(cx - sx * 520 * sc, gy - 60 * sc, 60 * sc, DW, DH)
            o.append(_eye_pair(ex, ey, sc, seed + 8, t, look=sx))
        else:
            f = ease(_clamp((t - 0.5) / 0.55, 0, 1))
            lift = (Hb + 14) * (1 - f)
            _lying(A, base, 1.0, sc, sx, lift=lift, eyes="closed" if f < 0.05 else "wide", mouth="o")
            A["rot"] = -90 * sx - sx * 160 * f if f < 1 else -90 * sx
            A["shadow"] = f >= 1
            hx, hy = _head_at(cx, gy, sc, sx, lift=lift)
            if f <= 0.0:
                o.append(_zzz(hx, hy - 40 * sc, sc, seed + 4, t))
            elif f < 1:
                o.append('<g>%s</g>' % ink([(cx, gy - (Hb + 40) * sc), (cx + 6 * sc, gy - (lift + 120) * sc)], 3 * sc, seed + 9, amp=0.5, color="#9a9488", dash="8,10"))
            else:
                o.append(_dust(cx, gy, sc * 1.3, seed + 10, gt, n=6))
                o.append(_stars(hx, hy - 60 * sc, sc, seed + 11, t))
            o.append(_canopy_front(cx, by, sc, seed + 6, -sx, t))

    elif name == "chimpnest":
        # in the tree a chimp bends branches into a leafy platform; he points up at it
        Hb = 260
        tx = cx + sx * 320 * sc
        by = gy - Hb * sc
        pre.append(_tree(tx, gy, sc, seed + 2, by, side=sx, bx0=tx, bx1=tx + sx * 300 * sc, t=t))
        u = _clamp(t / 1.8, 0, 1)
        bend = 0.5 + 0.5 * math.sin(t * 5)
        nx = tx + sx * 160 * sc
        pre.append(_nest(nx, by - 16 * sc, sc, seed + 3, grow=u))
        o.append(_chimp(nx + sx * 20 * sc, by - 20 * sc, sc * 1.05, seed + 4, t, f=-sx, bend=bend))
        for j in range(3):
            v = (t * 1.2 + j / 3) % 1.0
            o.append(_e(nx + sx * (-40 + 60 * j) * sc, by - (40 + 120 * v) * sc + 200 * v * v * sc, 14 * sc, 6 * sc, LEAF, 1 - v, INK, 1.5 * sc, rot=t * 200 + j * 50))
        p = pose(ll=4, rl=-4, lean=-6, head=-18)
        reach(p, 1, 80, -360, lean=-6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="o", brow=10, gaze=(3, -3))

    # ============================================================ fire
    elif name in ("firesleep", "dreamsleep", "coldsleep", "bedsleep", "cosleep", "furpile", "hutsleep", "trackersleep", "crocdream"):
        lift = 18
        fire = name in ("firesleep",)
        if name in ("bedsleep", "cosleep", "trackersleep", "furpile", "hutsleep"):
            lift = 24
        if name == "hutsleep":
            pre.append(_hut(cx + sx * 40 * sc, gy, sc * 1.25, seed + 30, cut=True))
            pre.append(_campfire(cx + sx * 220 * sc, gy, sc * 0.6, seed + 31, t))
        if name in ("bedsleep", "cosleep", "trackersleep"):
            pre.append(_grassbed(cx - sx * 240 * sc, cx + sx * 170 * sc, gy, sc, seed + 2))
        if name in ("furpile", "hutsleep"):
            pre.append(_grassbed(cx - sx * 240 * sc, cx + sx * 170 * sc, gy, sc, seed + 2, col="#b98d62", edge=FUR_D))
        eyes = "closed"
        _lying(A, base, k, sc, sx, lift=lift, eyes=eyes)
        hx, hy = _head_at(cx, gy, sc, sx, lift=lift)
        if name in ("furpile", "hutsleep"):
            o.append(_fur(cx - sx * 110 * sc, cx + sx * 200 * sc, gy - 96 * sc, gy, sc, seed + 4))
        if name == "cosleep":
            o.append(_fur(cx - sx * 100 * sc, cx + sx * 140 * sc, gy - 84 * sc, gy, sc, seed + 4, op=0.95))
            o.append(_sleeper_head(hx + sx * 64 * sc, gy - (lift + 66) * sc + 2 * math.sin(t * 2.5) * sc, sc, seed + 50, j=1, r=24))
            o.append(_hearts(hx + sx * 30 * sc, hy - 90 * sc, sc * 0.8, seed + 5, t, 2))
        if name in ("furpile", "hutsleep"):
            # the rest of the family under the same fur: faces poking out, breathing
            for j, (lx, ly) in enumerate(((-20, -84), (60, -98), (130, -80))[:3 if name == "furpile" else 2]):
                o.append(_sleeper_head(cx + sx * lx * sc, gy + (ly - lift) * sc + 2 * math.sin(t * 2 + j) * sc, sc, seed + 60 + 5 * j, j=j + 1, r=30 - 4 * (j == 2)))
                o.append(_zzz(cx + sx * lx * sc, gy + (ly - lift - 40) * sc, sc * 0.7, seed + 70 + j, t + j * 0.4))
        if fire:
            pre.append(_campfire(cx + sx * 250 * sc, gy, sc, seed + 6, t))
            # smoke drifting off, mosquitoes fleeing from it, eyes keeping out of the light
            o.append(_stink(cx + sx * 250 * sc, gy - 120 * sc, sc, seed + 7, t, n=3, far=0.6, col="#c9c4bc"))
            fl = (t * 0.5) % 1.0
            o.append(_swarm(cx + sx * (330 + 260 * fl) * sc, gy - 250 * sc - 80 * fl * sc, sc, seed + 8, t, n=3, R=40))
            for j, ox in enumerate((-640, 700)):
                ex, ey = _onscreen(cx + sx * ox * sc, gy - 150 * sc, 60 * sc, DW, DH)
                back = _clamp(t / 1.5, 0, 1)
                o.append('<g opacity="%.2f">%s</g>' % (1 - 0.5 * back, _eye_pair(ex - sx * (1 if ox > 0 else -1) * 0 * sc, ey, sc * (1 - 0.3 * back), seed + 9 + j, t, look=sx)))
        if name == "dreamsleep" or name == "crocdream":
            bx, by_ = _onscreen(hx + sx * 60 * sc, hy - 260 * sc, 150 * sc, DW, DH)
            if name == "dreamsleep":
                inner = (_c(bx, by_, 200 * sc, "#e8f0d8") + _horse(bx - 40 * sc + 30 * math.sin(t * 2) * sc, by_ + 10 * sc, sc * 0.9, seed + 20, t)
                         + _bison(bx + 70 * sc, by_ + 30 * sc, sc * 0.6, seed + 21, t))
            else:
                bite = (t * 2) % 1.0
                inner = (_c(bx, by_, 200 * sc, "#eaf2e0") + _croc(bx - 30 * sc, by_ + 40 * sc, sc * 0.75, seed + 22, t)
                         + _tick(bx + 70 * sc, by_ - 50 * sc, sc * 1.1, seed + 23) * (1 if t > 0.8 else 0)
                         + ink([(bx - 40 * sc, by_ - 60 * sc), (bx - 10 * sc, by_ - 30 * sc - 10 * bite * sc)], 8 * sc, seed + 24, amp=0.2, color="#b5563b"))
            o.append(_bubble(bx, by_, 140 * sc, (hx, hy - 50 * sc), seed + 25, inner))
            # rapid eyes under the lids
            o.append(ink([(hx - 8 * sc + 4 * math.sin(t * 25) * sc, hy - 6 * sc), (hx + 8 * sc + 4 * math.sin(t * 25) * sc, hy - 6 * sc)], 2 * sc, seed + 26, amp=0.1))
        else:
            o.append(_zzz(hx, hy - 50 * sc, sc * 1.2, seed + 3, t))
        if name == "coldsleep":
            th = _thermo(cx + sx * 330 * sc, gy, 220 * sc, sc, seed + 12, fill=0.75 - 0.5 * _clamp(t / 1.8, 0, 1), col="#5a8fd8")
            o.append(th)
            o.append(_moon(cx - sx * 360 * sc, gy - 500 * sc, sc, seed + 13, t))
            o.append(_puffs(hx, hy - 20 * sc, sc, seed + 14, t, dirn=-sx, col="#eef2ff", n=2))
        if name == "trackersleep":
            wx, wy = cx - sx * 200 * sc, gy - (lift + 30) * sc
            o.append(_wristband(wx, wy, sc * 1.2, seed + 16, t))
            gx_, gy_ = _onscreen(cx + sx * 80 * sc, gy - 330 * sc, 130 * sc, DW, DH)
            o.append(_sleepchart(gx_, gy_, sc * 1.05, seed + 17, t))
            o.append(ink([(wx, wy - 14 * sc), (gx_ - sx * 60 * sc, gy_ + 64 * sc)], 2 * sc, seed + 18, amp=0.5, color="#6fe3a0", dash="6,8"))
        if name == "furpile" and ("snow" in str(bg) or "frozen" in str(bg)):
            o.append(_snowfall(cx, gy, sc, seed + 40, t, n=10))
            o.append(_puffs(hx, hy - 20 * sc, sc, seed + 41, t, dirn=-sx, col="#eef2ff", n=2))
        if name == "hutsleep":
            o.append(_snowfall(cx, gy, sc, seed + 42, t, n=8, w=700))

    elif name == "stokefire":
        # crouched at the fire, feeding a stick in; the flames jump up
        ph = (t % 1.6) / 1.6
        push = math.sin(ph * math.pi)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=26, head=16)
        reach(p, 1, 110 + 50 * push, -110 + 20 * push, lean=26)
        reach(p, -1, 60, -140, lean=26)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=4, gaze=(3, 3))
        fx = cx + sx * 260 * sc
        flare = 1.0 + 0.6 * max(0.0, math.sin((ph - 0.4) * math.pi * 2)) * (ph > 0.4)
        pre.append(_campfire(fx, gy, sc * flare, seed + 2, t))
        hx, hy = W(110 + 50 * push, -110 + 20 * push, A["dy"])
        o.append(ink([(hx - sx * 60 * sc, hy - 10 * sc), (hx + sx * 90 * sc, hy + 30 * sc)], 9 * sc, seed + 3, amp=0.3, color=WOOD_D))
        o.append(_spark(fx, gy - 120 * sc, sc * flare, seed + 4, t, col="#ffcf5a"))
        o.append(_moon(cx - sx * 380 * sc, gy - 520 * sc, sc, seed + 5, t))

    elif name == "watchfire":
        # sitting up by the fire with a spear, head turning, eyes in the dark backing off
        look = math.sin(t * 1.8)
        p = _sit(lean=-2, head=6)
        reach(p, 1, 70, -260, lean=-2)
        reach(p, -1, 40, -180, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["flip"] = look < -0.3 if t > 0.5 else None
        A["face"] = dict(eyes="wide", mouth="flat", brow=-10, gaze=(3 * look, 0))
        pre.append(_campfire(cx + sx * 220 * sc, gy, sc, seed + 2, t))
        hx, hy = W(70, -260, A["dy"])
        o.append(_spear((hx - sx * 10 * sc, hy + 140 * sc), (hx + sx * 6 * sc, hy - 120 * sc), sc, seed + 3))
        for j, ox in enumerate((-620, 680)):
            back = _clamp((t - 0.4 * j) / 1.4, 0, 1)
            ex, ey = _onscreen(cx + ox * sc + (1 if ox > 0 else -1) * 140 * back * sc, gy - 170 * sc, 60 * sc, DW, DH)
            o.append('<g opacity="%.2f">%s</g>' % (1 - 0.7 * back, _eye_pair(ex, ey, sc, seed + 10 + j, t, look=-1 if ox > 0 else 1)))

    elif name == "latefire":
        # sitting late by the fire, poking it, laughing, the moon high
        poke = math.sin(t * 3)
        p = _sit(lean=6, head=-4 + 4 * math.sin(t * 5))
        reach(p, 1, 120 + 20 * poke, -140 + 14 * poke, lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="closed" if (t % 1.4) < 0.5 else "open", mouth="grin", brow=6)
        fx = cx + sx * 240 * sc
        pre.append(_campfire(fx, gy, sc * 0.9, seed + 2, t))
        hx, hy = W(120 + 20 * poke, -140 + 14 * poke, A["dy"])
        o.append(ink([(hx - sx * 30 * sc, hy - 10 * sc), (fx, gy - 30 * sc)], 6 * sc, seed + 3, amp=0.3, color=WOOD_D))
        o.append(_moon(cx - sx * 330 * sc, gy - 520 * sc, sc, seed + 5, t))
        o.append(_spark(fx, gy - 80 * sc, sc * 0.8, seed + 6, t, col="#ffcf5a"))

    elif name == "wakeearly":
        # sitting up in the grey before dawn, stretching, a thin sun rising; others still asleep
        st = ease(_clamp(t / 0.7, 0, 1))
        y_ = 0.5 + 0.5 * math.sin(t * 2.4)
        p = _sit(lean=-4, head=-8)
        p.update(la=100 + 60 * y_, le=30, ra=100 + 60 * y_, re=30)
        A["pose"] = mix_pose(base, p, k * st)
        A["dy"] = 102 * sc * st
        A["face"] = dict(eyes="squint", mouth="o" if y_ > 0.6 else "smile", brow=4)
        pre.append(_grassbed(cx - sx * 240 * sc, cx + sx * 170 * sc, gy, sc, seed + 2))
        pre.append(_dark(DW, DH, 0.35 * (1 - _clamp(t / 2.5, 0, 1))))
        pre.append(_sun_low(cx + sx * 520 * sc, gy - 220 * sc, sc, seed + 3, _clamp(t / 2.5, 0, 1) * 0.7))
        o.append(_clockface(cx - sx * 360 * sc, gy - 470 * sc, 42 * sc, seed + 4, hours=5.0 + 0.1 * t))
        hx, hy = W(20, -300, A["dy"])
        if y_ > 0.6:
            o.append(_puffs(hx + sx * 30 * sc, hy, sc, seed + 5, t, dirn=sx, col="#eef2ff", n=2))

    # ============================================================ beds
    elif name in ("grassbed", "leafbed"):
        # kneeling, laying armfuls onto a bed that grows; leaves keep the mosquitoes off
        ph = (t % 1.1) / 1.1
        reach_out = math.sin(ph * math.pi)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=26 + 10 * reach_out, head=18)
        reach(p, 1, 80 + 80 * reach_out, -150 + 60 * reach_out, lean=26)
        reach(p, -1, 60 + 70 * reach_out, -160 + 60 * reach_out, lean=26)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="open", mouth="smile", brow=4, gaze=(3, 3))
        g = _clamp(0.3 + t / 1.8, 0, 1)
        bx0, bx1 = cx + sx * 90 * sc, cx + sx * 470 * sc
        pre.append(_grassbed(bx0, bx1, gy, sc, seed + 2, grow=g))
        hx, hy = W(80 + 80 * reach_out, -150 + 60 * reach_out, A["dy"])
        if name == "grassbed":
            for j in range(4):
                o.append(ink([(hx - 30 * sc, hy - 6 * sc + j * 5 * sc), (hx + 40 * sc, hy - 16 * sc + j * 6 * sc)], 3 * sc, seed + 5 + j, amp=0.6, color=GRASS_D))
            for j in range(3):
                v = (t * 1.6 + j / 3) % 1.0
                o.append(ink([(hx + sx * 30 * v * sc, hy + 60 * v * sc), (hx + sx * (30 * v + 20) * sc, hy + 60 * v * sc - 12 * sc)], 2.5 * sc, seed + 10 + j, amp=0.4,
                             color=GRASS_D, opacity=1 - v))
        else:
            pre.append(_leaves(bx0 + 20 * sx * sc, bx1 - 20 * sx * sc, gy - 22 * sc * g, sc, seed + 6, n=int(3 + 8 * g)))
            for j in range(3):
                v = (t * 1.3 + j / 3) % 1.0
                o.append(_e(hx + sx * (20 + 40 * j) * sc, hy + 120 * v * sc, 16 * sc, 7 * sc, LEAF, 1 - v * 0.6, INK, 1.5 * sc, rot=t * 300 + 60 * j))
            # green fumes rise, mosquitoes bounce back
            mx = (bx0 + bx1) / 2
            o.append(_stink(mx, gy - 40 * sc, sc, seed + 20, t, n=3, col="#8fbf5a"))
            o.append(_swarm(mx, gy - 260 * sc, sc, seed + 21, t, n=4, R=110, push=(mx, gy - 120 * sc, 150 * sc)))
            if t > 0.6:
                o.append(_X((mx + 110 * sc, gy - 330 * sc), (mx + 170 * sc, gy - 270 * sc), sc * 0.6, seed + 22))

    elif name in ("dig_bed", "dig_ash"):
        brush = math.sin(t * 14)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=30, head=24)
        reach(p, 1, 110 + 16 * brush, -100, lean=30)
        reach(p, -1, 70, -130, lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide" if t > 1.0 else "squint", mouth="o" if t > 1.0 else "flat", brow=10, gaze=(3, 3))
        gx = cx + sx * 280 * sc
        u = ease(_clamp(t / 1.2, 0, 1))
        pre.append(blob(circle_pts(gx, gy + 6 * sc, 220 * sc, 18, ry=40 * sc), seed + 2, "#9a7150", 0.6, outline=INK, w=3 * sc))
        if name == "dig_bed":
            pre.append('<g opacity="%.2f">%s</g>' % (u, rect(gx - 170 * sc, gy + 6 * sc, gx + 170 * sc, gy + 26 * sc, seed + 3, ASH, INK, 2 * sc, 0.6)))
            pre.append('<g opacity="%.2f">%s</g>' % (u, _grassbed(gx - 170 * sc, gx + 170 * sc, gy + 8 * sc, sc, seed + 4, h=16, col="#cdb36a")))
        else:
            pre.append('<g opacity="%.2f">%s</g>' % (u, blob(circle_pts(gx, gy + 4 * sc, 150 * sc, 14, ry=24 * sc), seed + 3, "#5a5450", 0.6)))
            for j in range(3):
                bx = gx + (j - 1) * 80 * sc
                o.append('<g opacity="%.2f">%s</g>' % (u, _bone((bx - 30 * sc, gy - 2 * sc + 10 * j * sc), (bx + 30 * sc, gy - 10 * sc), sc * 0.7, seed + 5 + j, col="#2a2522")))
            o.append(_puffs(gx, gy - 20 * sc, sc, seed + 9, t, dirn=sx, col=ASH, n=3, rate=0.8))
        o.append(_dirt(cx + sx * 150 * sc, gy - 6 * sc, sc, seed + 10, t))
        if t > 1.0:
            o.append(_magnifier(gx - sx * 60 * sc, gy - 90 * sc, sc * 1.2, seed + 11))
            o.append(_spark(gx, gy - 30 * sc, sc * 1.3, seed + 12, t))

    elif name == "ashlayer":
        # a cutaway: grey ash under the grass; ants march up to it and turn back
        ph = math.sin(t * 6)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=26, head=20)
        reach(p, 1, 130, -130 + 10 * ph, lean=26)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="open", mouth="smile", brow=4, gaze=(3, 3))
        bx0, bx1 = cx + sx * 130 * sc, cx + sx * 480 * sc
        a_, b_ = min(bx0, bx1), max(bx0, bx1)
        pre.append(rect(a_, gy - 30 * sc, b_, gy + 6 * sc, seed + 2, ASH, INK, 2.5 * sc, 0.6))
        for j in range(10):
            pre.append(_c(a_ + (b_ - a_) * (j + 0.5) / 10, gy - 12 * sc + 6 * math.sin(j * 1.7) * sc, 3 * sc, ASH_D))
        pre.append(_grassbed(a_ + 10 * sc, b_ - 10 * sc, gy - 30 * sc, sc, seed + 3, h=30))
        hx, hy = W(130, -130 + 10 * ph, A["dy"])
        o.append(_puffs(hx, hy + 20 * sc, sc * 0.8, seed + 4, t, dirn=sx, col=ASH, n=3, rate=1.6, op=0.9))
        # ants
        edge = b_ if sx > 0 else a_
        out = 1 if sx > 0 else -1
        for j in range(4):
            v = (t * 0.45 + j / 4) % 1.0
            d = 220 * (1 - 2 * abs(v - 0.5))
            ax = edge + out * (20 + d) * sc
            o.append(_ant(ax, gy - 4 * sc, sc * 1.2, seed + 10 + j, t))
            if abs(v - 0.5) < 0.12:
                o.append(_speech(ax, gy - 70 * sc, sc * 0.5, seed + 20 + j, "?"))

    elif name == "burnbed":
        # touching a torch to the old dirty bed: it flares, bugs scatter, it falls to ash
        p = pose(ll=8, rl=-8, lean=10, head=12)
        reach(p, 1, 110, -150, lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="smile" if t > 0.8 else "flat", brow=-4, gaze=(3, 3))
        bx0, bx1 = cx + sx * 140 * sc, cx + sx * 480 * sc
        burn = _clamp((t - 0.4) / 1.4, 0, 1)
        if burn < 0.85:
            pre.append(_grassbed(bx0, bx1, gy, sc, seed + 2, dirty=1.0, grow=1 - 0.6 * burn))
        else:
            pre.append(blob(circle_pts((bx0 + bx1) / 2, gy - 4 * sc, 150 * sc, 14, ry=14 * sc), seed + 3, ASH, 0.5, outline=INK, w=2 * sc))
        hx, hy = W(110, -150)
        o.append(_torch(hx, hy, sc, seed + 4, t))
        mx = (bx0 + bx1) / 2
        if 0.05 < burn < 0.95:
            fl = math.sin(burn * math.pi)
            for j in range(3):
                o.append(_campfire(mx + (j - 1) * 100 * sc, gy + 20 * sc, sc * (0.6 + 0.4 * fl), seed + 10 + j, t + j))
            for j in range(4):
                v = (t * 1.5 + j / 4) % 1.0
                o.append(_ant(mx + (j - 1.5) * 60 * sc + sx * 260 * v * sc, gy - 4 * sc, sc * 1.1, seed + 20 + j, t))
        else:
            o.append(_stink(mx, gy - 30 * sc, sc, seed + 30, t, n=3, col="#8fbf5a"))
        if burn >= 1:
            o.append(_puffs(mx, gy - 30 * sc, sc, seed + 31, t, dirn=sx, col=ASH))

    # ============================================================ evidence
    elif name == "sleepfinds":
        # on a long table, one by one: a grass bed, a heap of ash, a ring of hearth stones, a little hut
        idx = min(4, int(t / 0.5) + 1)
        p = pose(ll=6, rl=-6, lean=4, head=6)
        px_ = (60, 160, 260, 360)[min(3, idx - 1)]
        reach(p, 1, min(px_, 150), -200, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 0.5) < 0.25 else "smile", brow=8, gaze=(3, 2))
        top = gy - 120 * sc
        x0 = cx + sx * 120 * sc
        pre.append(rect(min(x0, x0 + sx * 560 * sc), top, max(x0, x0 + sx * 560 * sc), top + 22 * sc, seed + 2, WOOD, INK, 3 * sc, 0.4))
        for xx in (x0 + sx * 30 * sc, x0 + sx * 530 * sc):
            pre.append(ink([(xx, top + 20 * sc), (xx, gy)], 9 * sc, seed + 3, amp=0.3, color=WOOD_D))
        for j in range(idx):
            ix = x0 + sx * (70 + 140 * j) * sc
            pop = ease(_clamp((t - 0.5 * j) / 0.2, 0, 1))
            s2 = sc * (0.6 + 0.4 * pop)
            if j == 0:
                o.append(_grassbed(ix - 55 * s2, ix + 55 * s2, top, s2, seed + 10, h=24))
            elif j == 1:
                o.append(blob(circle_pts(ix, top - 14 * s2, 50 * s2, 14, ry=22 * s2), seed + 11, ASH, 0.6, outline=INK, w=2.5 * s2))
            elif j == 2:
                o.append(_campfire(ix, top, s2 * 0.6, seed + 12, t, lit=0.0))
            else:
                o.append(blob([(ix - 50 * s2, top), (ix, top - 70 * s2), (ix + 50 * s2, top)], seed + 13, GRASS, 0.6, outline=INK, w=3 * s2))
                o.append(blob([(ix - 12 * s2, top), (ix, top - 26 * s2), (ix + 12 * s2, top)], seed + 14, "#4a3a2a", 0.3))
            if pop < 1:
                o.append(_spark(ix, top - 40 * sc, sc * pop, seed + 20 + j, t))

    elif name == "lucybones":
        # kneeling at a small skeleton, the magnifier on its hand; a bubble: curved fingers round a branch
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=30, head=24)
        reach(p, 1, 140, -120 + 6 * math.sin(t * 4), lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide", mouth="o", brow=12, gaze=(3, 3))
        gx = cx + sx * 330 * sc
        pre.append(blob(circle_pts(gx, gy + 10 * sc, 220 * sc, 18, ry=44 * sc), seed + 2, "#9a7150", 0.6, outline=INK, w=3 * sc))
        pre.append(_skeleton(gx + sx * 70 * sc, gy - 6 * sc, sc * 0.85, seed + 3, f=-sx, hug=0.6))
        hx, hy = W(140, -120, A["dy"])
        o.append(_magnifier(hx + sx * 30 * sc, hy - 20 * sc, sc * 1.1, seed + 4, rot=-30 * sx))
        if t > 0.5:
            a = ease(_clamp((t - 0.5) / 0.3, 0, 1))
            bx, by_ = _onscreen(gx, gy - 330 * sc, 140 * sc, DW, DH)
            grip = 0.5 + 0.5 * math.sin(t * 3)
            inner = [_c(bx, by_, 200 * sc, "#e8f0d8"),
                     blob([(bx - 160 * sc, by_ - 10 * sc), (bx + 160 * sc, by_ - 18 * sc), (bx + 160 * sc, by_ + 14 * sc), (bx - 160 * sc, by_ + 22 * sc)], seed + 5, BARK, 0.5,
                          outline=INK, w=3 * sc)]
            for j in range(4):
                fx = bx - 60 * sc + j * 36 * sc
                inner.append(ink([(fx, by_ - 70 * sc), (fx + 8 * sc, by_ - 30 * sc), (fx + 4 * sc, by_ - 6 * sc), (fx - 12 * sc * grip, by_ + 20 * sc)], 9 * sc, seed + 6 + j,
                                 amp=0.2, color=BONE))
            o.append('<g opacity="%.2f">%s</g>' % (a, _bubble(bx, by_, 130 * sc * a + 1, (hx, hy), seed + 12, "".join(inner))))

    # ============================================================ ice age
    elif name in ("buildhut", "buildtusks", "buildskins"):
        # heaving a mammoth jaw bone up onto the wall; tusks arch over, then the skins go on
        ph = (t % 1.2) / 1.2
        lift = math.sin(ph * math.pi)
        p = pose(ll=20, lk=-20, rl=-14, rk=-6, lean=14 - 18 * lift, head=-6 * lift)
        reach(p, 1, 70 + 40 * lift, -170 - 160 * lift, lean=14 - 18 * lift)
        reach(p, -1, 50 + 40 * lift, -170 - 150 * lift, lean=14 - 18 * lift)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="wavy" if lift > 0.4 else "flat", brow=-10)
        b0 = {"buildhut": 0.1, "buildtusks": 0.42, "buildskins": 0.68}[name]
        bld = _clamp(b0 + t / 6.0, 0, {"buildhut": 0.42, "buildtusks": 0.7, "buildskins": 1.0}[name])
        hx_ = cx + sx * 330 * sc
        pre.append(_hut(hx_, gy, sc * 0.9, seed + 2, build=bld))
        hx, hy = W(70 + 40 * lift, -170 - 160 * lift)
        if name == "buildhut":
            o.append(blob([(hx - 46 * sc, hy + 12 * sc), (hx - 40 * sc, hy - 22 * sc), (hx + 40 * sc, hy - 26 * sc), (hx + 48 * sc, hy + 12 * sc), (hx, hy)], seed + 3, BONE, 0.6,
                          outline=INK, w=2.5 * sc))
        elif name == "buildtusks":
            tk = [(hx - sx * 90 * sc, hy + 40 * sc), (hx - sx * 20 * sc, hy - 30 * sc), (hx + sx * 70 * sc, hy - 40 * sc), (hx + sx * 130 * sc, hy)]
            o.append(ink(tk, 20 * sc, seed + 3, amp=0.3, color=INK))
            o.append(ink(tk, 14 * sc, seed + 4, amp=0.3, color="#f3ead2"))
        else:
            o.append(blob([(hx - 70 * sc, hy + 50 * sc), (hx - 50 * sc, hy - 20 * sc), (hx + 60 * sc, hy - 26 * sc), (hx + 80 * sc, hy + 60 * sc), (hx, hy + 80 * sc)], seed + 3,
                          "#b88a5c", 0.8, outline=INK, w=3 * sc))
        if lift > 0.5:
            hx2, hy2 = W(10, -300)
            o.append(_drops(hx2, hy2, sc, seed + 4, t))
        o.append(_snowfall(cx, gy, sc, seed + 5, t, n=8))

    elif name == "hibernate":
        # curled up deep in the cave, snow outside, moons and suns racing past; a bubble: a sleeping bear
        _lying(A, base, k, sc, sx, lift=14, legs=dict(ll=70, lk=-110, rl=60, rk=-100), arms=dict(la=40, le=140, ra=40, re=140))
        hx, hy = _head_at(cx, gy, sc, sx, lift=14)
        o.append(_fur(cx - sx * 100 * sc, cx + sx * 140 * sc, gy - 80 * sc, gy, sc, seed + 2))
        o.append(_zzz(hx, hy - 50 * sc, sc * 1.4, seed + 3, t * 0.6))
        o.append(_snowfall(cx, gy, sc, seed + 4, t, n=14))
        for j in range(3):
            v = (t * 0.5 + j / 3) % 1.0
            mx = cx - sx * 600 * sc + sx * 1200 * v * sc
            my = gy - 480 * sc - 120 * math.sin(v * math.pi) * sc
            if j % 2:
                o.append(_c(mx, my, 30 * sc, SUN, 0.95, INK, 2 * sc))
            else:
                o.append(_moon(mx, my, sc * 0.8, seed + 10 + j, t))
        if t > 0.6:
            bx, by_ = _onscreen(hx + sx * 220 * sc, hy - 250 * sc, 120 * sc, DW, DH)
            inner = _c(bx, by_, 200 * sc, "#e8eef6") + _bear(bx - 20 * sc, by_ + 30 * sc, sc * 0.8, seed + 20) + _zzz(bx + 40 * sc, by_ - 20 * sc, sc * 0.6, seed + 21, t)
            o.append(_bubble(bx, by_, 115 * sc, (hx, hy - 40 * sc), seed + 22, inner))
            o.append(_speech(bx + sx * 140 * sc, by_ - 90 * sc, sc * 0.8, seed + 23, "?"))

    # ============================================================ pillows
    elif name == "stonepillow":
        # head up on a carved stone; a beetle tries to crawl up to the ear and slides back
        _lying(A, base, k, sc, sx, lift=40)
        hx, hy = _head_at(cx, gy, sc, sx, lift=40)
        pre.append(_stoneblock(hx, gy, sc * 1.3, seed + 2))
        pre.append(_grassbed(cx - sx * 120 * sc, cx + sx * 180 * sc, gy, sc, seed + 3, h=18))
        o.append(_zzz(hx, hy - 50 * sc, sc * 1.2, seed + 4, t))
        v = (t * 0.5) % 1.0
        up = math.sin(v * math.pi)
        bx = hx - sx * (120 - 50 * up) * sc
        o.append(_ant(bx, gy - 4 * sc - 40 * up * sc * (1 if up > 0.5 else 0), sc * 1.5, seed + 5, t))
        if up > 0.8:
            o.append(_X((bx - 20 * sc, gy - 90 * sc), (bx + 20 * sc, gy - 50 * sc), sc * 0.5, seed + 6))

    elif name == "headrest":
        _lying(A, base, k, sc, sx, lift=60)
        hx, hy = _head_at(cx, gy, sc, sx, lift=60)
        A["shadow"] = False
        pre.append(rect(min(cx - sx * 140 * sc, cx + sx * 200 * sc), gy - 50 * sc, max(cx - sx * 140 * sc, cx + sx * 200 * sc), gy - 30 * sc, seed + 2, "#e9e2cf", INK,
                        2.5 * sc, 0.4))
        pre.append(_headrest(hx + sx * 30 * sc, gy, sc * 1.05, seed + 3))
        o.append(_zzz(hx, hy - 50 * sc, sc * 1.2, seed + 4, t))
        o.append(_spark(hx + sx * 30 * sc, gy - 80 * sc, sc * 0.7, seed + 5, t))

    elif name == "castnet":
        # swinging a fishing net out over the water; it opens, lands, a fish jumps
        ph = (t % 1.8) / 1.8
        thr = ease(_clamp(ph / 0.35, 0, 1))
        p = pose(ll=24, lk=-20, rl=-20, rk=-6, lean=10 - 16 * thr, head=-4)
        p["ra"], p["re"] = 40 + 120 * thr, 20
        p["la"], p["le"] = 30 + 90 * thr, 30
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o", brow=-6)
        wy = gy - 6 * sc
        x0w = cx + sx * 220 * sc
        x1w = DW + 40 if sx > 0 else -40
        pre.append(blob([(x0w, wy), (x1w, wy), (x1w, gy + 90 * sc), (x0w + sx * 60 * sc, gy + 90 * sc)], seed + 2, WATER, 0.6, outline=INK, w=3 * sc))
        for j in range(4):
            xx = x0w + sx * (90 + 120 * j + 30 * math.sin(t * 1.3 + j)) * sc
            pre.append(ink([(xx - 26 * sc, wy + 22 * sc), (xx, wy + 16 * sc), (xx + 26 * sc, wy + 22 * sc)], 2.5 * sc, seed + 3 + j, amp=0.4, color=WATER_D))
        v = _clamp((ph - 0.3) / 0.4, 0, 1)
        nx = cx + sx * (140 + 360 * v) * sc
        ny = gy - 320 * sc + 340 * v * v * sc
        R = (40 + 90 * v) * sc
        o.append(_net_dome(nx - R, nx + R, ny - R * 0.6, ny + R * 0.4, sc * 0.7, seed + 3, t))
        hx, hy = W(60, -320)
        o.append(ink([(hx, hy), (nx, ny - R * 0.6)], 2 * sc, seed + 4, amp=0.5, color="#b9ad90"))
        if ph > 0.7:
            fv = (ph - 0.7) / 0.3
            fx = nx + sx * 60 * sc
            fy = wy - 80 * math.sin(fv * math.pi) * sc
            o.append(_e(fx, fy, 28 * sc, 11 * sc, "#8fb3c9", 1.0, INK, 2 * sc, rot=-40 * sx + 80 * sx * fv))
            o.append(_drops(fx, wy, sc, seed + 5, t * 2))

    elif name == "netsleep":
        # asleep under the net; mosquitoes hammer on it and bounce off
        _lying(A, base, k, sc, sx, lift=24)
        hx, hy = _head_at(cx, gy, sc, sx, lift=24)
        pre.append(_grassbed(cx - sx * 240 * sc, cx + sx * 170 * sc, gy, sc, seed + 2, col="#d7c79a"))
        o.append(_net_dome(cx - sx * 290 * sc, cx + sx * 230 * sc, gy - 230 * sc, gy, sc, seed + 3, t))
        o.append(_zzz(hx, hy - 50 * sc, sc * 1.1, seed + 4, t))
        mx = cx - sx * 30 * sc
        o.append(_swarm(mx, gy - 200 * sc, sc * 1.2, seed + 5, t, n=6, R=230, push=(mx, gy - 40 * sc, 270 * sc)))
        if (t % 1.0) < 0.5:
            o.append(_X((mx + 250 * sc, gy - 330 * sc), (mx + 300 * sc, gy - 280 * sc), sc * 0.5, seed + 6))
        o.append(_moon(cx + sx * 420 * sc, gy - 500 * sc, sc, seed + 7, t))

    elif name == "towersleep":
        Ht = 300
        tx = cx + sx * 40 * sc
        pre.append(_tower(tx, gy, sc, seed + 2, Ht * sc))
        _lying(A, base, k, sc, sx, lift=Ht + 4)
        A["shadow"] = False
        hx, hy = _head_at(cx, gy, sc, sx, lift=Ht + 4)
        o.append(_zzz(hx, hy - 50 * sc, sc * 1.1, seed + 3, t))
        o.append(_swarm(tx - sx * 260 * sc, gy - 110 * sc, sc * 1.2, seed + 4, t, n=7, R=120))
        o.append(_moon(cx - sx * 420 * sc, gy - 520 * sc, sc, seed + 5, t))
        o.append(_arrow((tx + sx * 220 * sc, gy - 60 * sc), (tx + sx * 220 * sc, gy - (Ht - 20) * sc), 6 * sc, seed + 6, col="#4a63b8"))

    elif name == "dreambook":
        # reading the dream scroll: dream pictures pop up beside it, each stamped good or bad
        p = pose(ll=6, rl=-6, lean=4, head=12)
        reach(p, 1, 70, -280, lean=4)
        reach(p, -1, 10, -270, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o", brow=6, gaze=(3, 2))
        hx, hy = W(80, -300)
        o.append(_scroll(hx, hy, sc * 1.05, seed + 3, unroll=ease(_clamp(t / 0.6, 0, 1))))
        idx = int(t / 0.8) % 3
        u = (t % 0.8) / 0.8
        bx, by_ = _onscreen(cx + sx * 330 * sc, gy - 400 * sc, 110 * sc, DW, DH)
        if idx == 0:
            inner = _c(bx, by_, 200 * sc, "#eef4e6") + _croc(bx - 10 * sc, by_ + 20 * sc, sc * 0.6, seed + 4, t)
            good = True
        elif idx == 1:
            inner = _c(bx, by_, 200 * sc, "#f6ecec") + _bone((bx - 60 * sc, by_ + 20 * sc), (bx + 60 * sc, by_ - 10 * sc), sc * 0.9, seed + 5)
            good = False
        else:
            inner = _c(bx, by_, 200 * sc, "#eef4e6") + _heart(bx, by_, sc * 1.4, seed + 6)
            good = True
        o.append(_bubble(bx, by_, 100 * sc, (hx + sx * 40 * sc, hy), seed + 7 + idx, inner))
        if u > 0.35:
            sx2, sy2 = bx + 80 * sc, by_ - 80 * sc
            o.append(_tick(sx2, sy2, sc * 1.4, seed + 8) if good else _X((sx2 - 26 * sc, sy2 - 26 * sc), (sx2 + 26 * sc, sy2 + 26 * sc), sc, seed + 9))

    elif name == "midwake":
        # sitting up in bed in the middle of the night with a little lamp, chatting, a moon outside
        st = ease(_clamp(t / 0.5, 0, 1))
        p = _sit(lean=-2, head=4 * math.sin(t * 3))
        reach(p, 1, 80, -200, lean=-2)
        p.update(la=40 + 30 * (0.5 + 0.5 * math.sin(t * 4)), le=90)
        A["pose"] = mix_pose(base, p, k * st)
        A["dy"] = 102 * sc * st
        A["face"] = dict(eyes="open", mouth="o" if (t % 0.6) < 0.3 else "smile", brow=6)
        pre.append(_grassbed(cx - sx * 240 * sc, cx + sx * 170 * sc, gy, sc, seed + 2))
        pre.append(_dark(DW, DH, 0.35))
        hx, hy = W(80, -200, A["dy"])
        o.append(_c(hx, hy - 20 * sc, 120 * sc, "#f6c95c", 0.18))
        o.append(_torch(hx, hy - 10 * sc, sc * 0.6, seed + 3, t))
        o.append(_moon(cx - sx * 380 * sc, gy - 520 * sc, sc, seed + 4, t))
        o.append(_clockface(cx + sx * 420 * sc, gy - 470 * sc, 40 * sc, seed + 5, hours=1.0 + 0.3 * t))
        if t > 0.6:
            o.append(_speech(cx + sx * 140 * sc, gy - 400 * sc, sc, seed + 6, "..." if (t % 1.2) < 0.6 else "!"))

    elif name == "bitten":
        # mosquitoes land on the arms and back right through the clothes; slapping, scratching, red bumps
        ph = t * 3.2
        sl = abs(math.sin(ph))
        p = pose(ll=6, rl=-6, lean=8, head=10)
        reach(p, 1, -26, -200 + 40 * math.sin(ph * 0.5), lean=8)
        reach(p, -1, 30 + 20 * sl, -150 - 40 * sl, lean=8)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 3 * math.sin(t * 20) * sc
        A["face"] = dict(eyes="squint", mouth="wavy", brow=16)
        o.append(_swarm(cx, gy - 220 * sc, sc * 1.1, seed + 2, t, n=6, R=110))
        r = random.Random(seed)
        for j in range(6):
            if t > 0.3 + 0.25 * j:
                bx, by_ = W(r.uniform(-30, 30), r.uniform(-240, -140))
                o.append(_c(bx, by_, 7 * sc, "#e0563f", 0.85, INK, 1.2 * sc))
        if (t % 0.8) < 0.15:
            hx, hy = W(30, -190)
            o.append(_spark(hx, hy, sc * 0.7, seed + 9, t, col=RED))

    elif name == "bigcats":
        # crouched low and frozen while a lion, a leopard and a hyena prowl past in the dark
        sh = math.sin(t * 30)
        p = pose(la=150, le=110, ra=150, re=110, ll=28, lk=-46, rl=-20, rk=-40, lean=-6, head=12)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 2.5 * sh * sc
        A["dy"] = 26 * sc * k
        A["face"] = dict(eyes="wide", mouth="o", brow=18, gaze=(3 * math.sin(t * 1.5), 0))
        pre.append(_dark(DW, DH, 0.45))
        for j, (kind, x0, sp, f) in enumerate((("lion", -900, 140, 1), ("leopard", 950, 120, -1), ("hyena", -1300, 170, 1))):
            xx = cx + (x0 + f * sp * t) * sc
            pre.append(_cat(xx, gy - (60 + 40 * j) * sc, sc * (0.9 - 0.15 * j), seed + 10 * j, t + j, f=f, kind=kind, op=0.92 - 0.1 * j))

    elif name == "lionprowl":
        # asleep on the grass bed while a lion pads past behind, sniffing
        _lying(A, base, k, sc, sx, lift=24)
        hx, hy = _head_at(cx, gy, sc, sx, lift=24)
        pre.append(_dark(DW, DH, 0.35))
        xx = cx - sx * (700 - 230 * t) * sc
        pre.append(_cat(xx, gy - 70 * sc, sc * 1.1, seed + 5, t, f=sx, kind="lion"))
        pre.append(_grassbed(cx - sx * 240 * sc, cx + sx * 170 * sc, gy, sc, seed + 2))
        o.append(_zzz(hx, hy - 50 * sc, sc * 1.2, seed + 3, t))

    elif name == "climbdown":
        # climbing down the trunk to the ground, then walking off towards the fire
        Hb = 250
        tx = cx + sx * 40 * sc
        by = gy - Hb * sc
        pre.append(_tree(tx + sx * 60 * sc, gy, sc, seed + 2, by, side=sx, bx0=tx + sx * 60 * sc, bx1=tx + sx * 360 * sc, t=t))
        u = ease(_clamp(t / 1.4, 0, 1))
        cl = math.sin(t * 9)
        if u < 1:
            p = pose(la=150 + 10 * cl, le=30, ra=150 - 10 * cl, re=30, ll=30 + 20 * cl, lk=-50, rl=30 - 20 * cl, rk=-50, lean=0, head=10)
            A["pose"] = mix_pose(base, p, k)
            A["dy"] = -Hb * sc * (1 - u)
            A["shadow"] = u > 0.9
            A["face"] = dict(eyes="open", mouth="flat", brow=6, gaze=(0, 3))
        else:
            A["walk"] = (t * 1.6) % 1.0
            A["pose"] = mix_pose(base, pose(lean=-2, head=-4), 1.0)
            A["dx"] = -sx * _clamp((t - 1.4) * 120, 0, 260) * sc
            A["flip"] = sx > 0
            A["face"] = dict(eyes="open", mouth="smile", brow=4)
        o.append(_campfire(cx - sx * 420 * sc, gy, sc * 0.9, seed + 4, t))

    elif name == "dirtybed":
        # an old flattened bed, flies and stink rising; holding the nose, a water bowl crossed out
        p = pose(ll=6, rl=-6, lean=-10, head=-6)
        reach(p, 1, 30, -262, lean=-10)
        reach(p, -1, 60, -150 + 20 * math.sin(t * 5), lean=-10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="wavy", brow=18)
        bx0, bx1 = cx + sx * 140 * sc, cx + sx * 480 * sc
        mx = (bx0 + bx1) / 2
        pre.append(_grassbed(bx0, bx1, gy, sc, seed + 2, h=14, dirty=1.0))
        o.append(_stink(mx, gy - 30 * sc, sc, seed + 3, t, n=3))
        o.append(_swarm(mx, gy - 120 * sc, sc, seed + 4, t, n=4, R=70))
        if t > 0.6:
            wx, wy = cx - sx * 260 * sc, gy - 400 * sc
            o.append(blob([(wx - 60 * sc, wy), (wx + 60 * sc, wy), (wx + 44 * sc, wy + 40 * sc), (wx - 44 * sc, wy + 40 * sc)], seed + 5, WOOD, 0.4, outline=INK, w=3 * sc))
            o.append(_e(wx, wy, 58 * sc, 10 * sc, WATER, 1.0, INK, 2 * sc))
            o.append(_drops(wx, wy - 20 * sc, sc, seed + 6, t))
            o.append(_X((wx - 70 * sc, wy - 60 * sc), (wx + 70 * sc, wy + 60 * sc), sc, seed + 7))

    elif name == "campboard":
        # pointing at a board: a sketch of a little bush camp - dome huts round a fire, people asleep
        p = pose(ll=6, rl=-6, lean=2, head=4)
        reach(p, 1, 150, -280 + 20 * math.sin(t * 2.5), lean=2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="o" if (t % 0.7) < 0.35 else "smile", brow=8)
        bx = cx + sx * 380 * sc
        x0, x1 = bx - 200 * sc, bx + 200 * sc
        y0, y1 = gy - 480 * sc, gy - 200 * sc
        pre.append(rect(x0, y0, x1, y1, seed + 2, "#fdfbf4", INK, 4 * sc, 0.5))
        pre.append(ink([(bx - 130 * sc, y1), (bx - 150 * sc, gy)], 7 * sc, seed + 3, amp=0.3, color=WOOD_D))
        pre.append(ink([(bx + 130 * sc, y1), (bx + 150 * sc, gy)], 7 * sc, seed + 4, amp=0.3, color=WOOD_D))
        gl = y1 - 40 * sc
        pre.append(ink([(x0 + 20 * sc, gl), (x1 - 20 * sc, gl)], 3 * sc, seed + 5, amp=0.4, color="#8a7a5a"))
        for j, hxx in enumerate((-120, 0, 120)):
            pre.append(blob([(bx + (hxx - 50) * sc, gl), (bx + (hxx - 40) * sc, gl - 50 * sc), (bx + hxx * sc, gl - 70 * sc), (bx + (hxx + 40) * sc, gl - 50 * sc),
                             (bx + (hxx + 50) * sc, gl)], seed + 6 + j, GRASS, 0.6, outline=INK, w=2.5 * sc))
        pre.append(_campfire(bx - 60 * sc, gl + 6 * sc, sc * 0.35, seed + 10, t))
        for j in range(3):
            pre.append(_zzz(bx + (j - 1) * 120 * sc, gl - 80 * sc, sc * 0.5, seed + 11 + j, t + j * 0.3))
        pre.append(_moon(bx + 150 * sc, y0 + 50 * sc, sc * 0.6, seed + 15, t))

    elif name == "aloneeyes":
        # a small child curled alone on the bare ground, glowing eyes creeping closer
        sh = math.sin(t * 30)
        _lying(A, base, k, sc, sx, legs=dict(ll=70, lk=-110, rl=60, rk=-100), arms=dict(la=40, le=140, ra=40, re=140), eyes="closed", mouth="wavy")
        A["dx"] = 2 * sh * sc
        pre.append(_dark(DW, DH, 0.5))
        u = ease(_clamp(t / 2.5, 0, 1))
        for j, (ox, oy) in enumerate(((620, -150), (-640, -230), (820, -300))):
            if t > 0.3 * j:
                ex, ey = _onscreen(cx + sx * (ox - (ox / abs(ox)) * 260 * u) * sc, gy + oy * sc, 60 * sc, DW, DH)
                o.append(_eye_pair(ex, ey, sc * (1.0 + 0.4 * u), seed + 20 + j, t, blink_ph=0.3 * j, look=-1 if ox > 0 else 1))
        if t > 1.0:
            o.append(_X((cx - 60 * sc, gy - 260 * sc), (cx + 60 * sc, gy - 140 * sc), sc * 0.8, seed + 30))

    elif name == "monkeysleep":
        # a chimp fast asleep in its nest while the clock spins round and round; he stands under it, yawning
        Hb = 240
        tx = cx + sx * 470 * sc
        by = gy - Hb * sc
        pre.append(_tree(tx, gy, sc, seed + 2, by, side=-sx, bx0=tx, bx1=tx - sx * 300 * sc, t=t))
        nx = tx - sx * 170 * sc
        pre.append(_nest(nx, by - 16 * sc, sc, seed + 3, grow=1.0))
        o.append(_chimp(nx, by - 20 * sc, sc * 1.05, seed + 4, t, f=-sx, bend=-0.5))
        o.append(_zzz(nx, by - 170 * sc, sc * 1.2, seed + 5, t))
        ckx, cky = _onscreen(tx + sx * 150 * sc, by - 60 * sc, 60 * sc, DW, DH)
        o.append(_clockface(ckx, cky, 52 * sc, seed + 6, hours=0.0, spin=t * 3.0))
        y_ = 0.5 + 0.5 * math.sin(t * 2)
        p = pose(ll=4, rl=-4, lean=-4, head=-10)
        reach(p, 1, 30, -300 + 10 * y_, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o" if y_ > 0.5 else "flat", brow=6, gaze=(3, -3))

    elif name == "noisewake":
        # asleep, then CRACK - a twig snaps in the dark and he jolts up, wide-eyed, heart pounding
        crack = 0.7
        if t < crack:
            _lying(A, base, k, sc, sx, lift=18)
            hx, hy = _head_at(cx, gy, sc, sx, lift=18)
            o.append(_zzz(hx, hy - 50 * sc, sc, seed + 2, t))
        else:
            u = ease(_clamp((t - crack) / 0.18, 0, 1))
            sh = math.sin(t * 40) * (1 - _clamp((t - crack) / 1.5, 0, 1))
            p = _sit(lean=-12, head=-6)
            p.update(la=100, le=120, ra=100, re=120)
            A["pose"] = mix_pose(base, p, u)
            A["dy"] = 102 * sc
            A["dx"] = 4 * sh * sc
            look = math.sin((t - crack) * 3)
            A["flip"] = look < 0 if t > crack + 0.6 else None
            A["face"] = dict(eyes="wide", mouth="o", brow=20, gaze=(3 * look, -1))
            hx, hy = W(30, -170, A["dy"])
            beat = 1 + 0.25 * abs(math.sin(t * 9))
            o.append(_heart(hx, hy, sc * 0.9 * beat, seed + 3))
        modern = str(bg).split()[0] in ("living", "bedroom", "bed", "hotel", "flat", "apartment") if bg else False
        if modern:
            pre.append(_bed_modern(cx - sx * 250 * sc, cx + sx * 200 * sc, gy, sc, seed + 4))
            A["dy"] = (A["dy"] or 0) - (40 * sc if t < crack else 50 * sc)
            A["shadow"] = False
        else:
            pre.append(_grassbed(cx - sx * 240 * sc, cx + sx * 170 * sc, gy, sc, seed + 4))
        pre.append(_dark(DW, DH, 0.45))
        tx_ = cx + sx * 480 * sc
        if not modern:
            o.append(_twig(tx_, gy - 10 * sc, sc, seed + 5, broken=1.0 if t > crack else 0.0))
        if crack < t < crack + 0.6:
            o.append(_snap(tx_, gy - 60 * sc, sc * 1.4, seed + 6, t))
        if t > crack + 0.3:
            ex, ey = _onscreen(tx_ + sx * 160 * sc, gy - 200 * sc, 60 * sc, DW, DH)
            o.append(_eye_pair(ex, ey, sc, seed + 7, t, look=-sx))

    return _finish(A, pre, o)
