# -*- coding: utf-8 -*-
"""Acting for 'what happens to your body after you die' - and for any video
where the body itself is the story: a raised hospital bed with a heart
monitor, a morgue table, the open ground, a cutaway of the soil; the skin
changing colour (pale, purple, cold, green, marbled); zoom bubbles into the
body (cells, the gut, bacteria, enzymes); and the scientist's boards that
act out every analogy the narrator uses (ropes and hands, the glass of mud,
the acid in a drawer, the house that powers down room by room).

Same contract as inkline_acting.action(). Everything is a pure function of
time and a seed. Kept non-graphic on purpose: nothing is ever shown open,
bleeding or rotting - colour, icons, bubbles and cartoon creatures only.

Lying geometry: the body turns 90 degrees about the hip, so for a figure
facing +sx the head lands at (cx + sx*164*sc, hip_y) and the feet at
(cx - sx*118*sc, hip_y). A point h units up the standing body is at
x = cx + sx*(h - 118)*sc on the lying one.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, PAPER_LIGHT, RED, pose, mix_pose, ease, text
from inkline_acting import _base, _clamp, _streaks, reach

from pack_afterdeath import ACTIONS  # noqa: F401  (the words live in vm/)

# ------------------------------------------------------------------ colours
SKIN = {
    "pale": "#ece7de",
    "purple": "#a27fc8",
    "cool": "#a9b2dc",
    "green": "#a8c47f",
    "marble": "#9c84bd",
    "grey": "#cfcac2",
}
LIVOR = "#5f3f8f"
STEEL, STEEL_D = "#c9d0d8", "#8f98a3"
SHEET, SHEET_D = "#dcebf4", "#a9c6d8"
WOOD, WOOD_D = "#a8743f", "#7a5028"
SOIL, SOIL_D, SOIL_L = "#7a5536", "#5b3d25", "#9a7150"
GRASS, GRASS_D, GRASS_V = "#9dbd6a", "#6f9447", "#4fc24a"
BACT, BACT_D = "#7cc46a", "#4d9a3f"
GUT, GUT_D = "#f0a3a0", "#c9706d"
LIVER = "#9b3b35"
MAGGOT = "#f4ecd2"
FLY = "#3b4a5c"
BLUE = "#5b8fd1"
GOLD = "#f0c14a"
GLOW = "#ffe27a"
BOARD = "#fffdf6"
PAPER = "#f3eee2"


def _ic(name, x, y, s, seed):
    """An icon from the shared set (clock, heart, dna, eye, bone, skull...)."""
    from inkline_art import ICONS
    import inkline_icons  # noqa: F401  (fills ICONS)
    fn = ICONS.get(name)
    return fn(x, y, s, seed) if fn else ""


def _c(x, y, r, fill, op=1.0, stroke=None, w=0):
    st = ' stroke="%s" stroke-width="%.1f"' % (stroke, w) if stroke else ""
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"%s/>' % (x, y, max(0.1, r), fill, op, st)


def _e(x, y, rx, ry, fill, op=1.0, stroke=None, w=0, rot=0.0):
    st = ' stroke="%s" stroke-width="%.1f"' % (stroke, w) if stroke else ""
    tr = ' transform="rotate(%.1f %.1f %.1f)"' % (rot, x, y) if rot else ""
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="%.2f"%s%s/>' % (x, y, max(0.1, rx), max(0.1, ry), fill, op, st, tr)


def _mixc(a, b, t):
    t = _clamp(t, 0.0, 1.0)
    a, b = a.lstrip("#"), b.lstrip("#")
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))


def _ramp_in(secs, t0=0.0, dur=1.2):
    return ease(_clamp((secs - t0) / dur, 0.0, 1.0))


def _txt(x, y, s, size, color=INK, anchor="middle"):
    return text(x, y, s, size, color, anchor)


# ------------------------------------------------------------ little things
def _padlock(x, y, s, seed, open_=0.0, col=GOLD):
    """A padlock, body centred on (x, y). open_ 0..1 lifts the shackle."""
    lift = 10 * s * open_
    o = [ink([(x - 9 * s, y - 6 * s), (x - 9 * s, y - 20 * s - lift), (x, y - 27 * s - lift), (x + 9 * s, y - 20 * s - lift), (x + 9 * s, y - 6 * s - lift * 1.6)],
             4 * s, seed, amp=0.3, color=INK),
         rect(x - 14 * s, y - 8 * s, x + 14 * s, y + 14 * s, seed + 1, col, INK, 3 * s, 0.6),
         _c(x, y + 2 * s, 3.2 * s, INK)]
    return "".join(o)


def _bacterium(x, y, s, seed, t=0.0, col=BACT, mouth=True, rot=0.0):
    """A cartoon rod bacterium with little legs (cilia) and a munching mouth."""
    r = random.Random(seed)
    ph = t * 7 + r.uniform(0, 6)
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)]
    for j in range(6):
        a = -0.9 + j * 0.36
        lx = x - 16 * s + j * 6.5 * s
        o.append(ink([(lx, y + 9 * s), (lx + 3 * s * math.sin(ph + j), y + 15 * s)], 1.6 * s, seed + j, amp=0.2, color=INK))
    o.append(blob(circle_pts(x, y, 20 * s, 14, ry=11 * s), seed, col, 0.5, outline=INK, w=2.4 * s))
    o.append(_c(x + 7 * s, y - 3 * s, 2.2 * s, INK))
    o.append(_c(x + 13 * s, y - 3 * s, 2.2 * s, INK))
    if mouth:
        m = 0.5 + 0.5 * math.sin(ph * 1.7)
        o.append(_e(x + 11 * s, y + 4 * s, 4 * s, (1 + 3 * m) * s, INK))
    o.append('</g>')
    return "".join(o)


def _fly(x, y, s, seed, t=0.0):
    """A cartoon blowfly: dark body, glassy buzzing wings, red eyes."""
    w = 0.6 + 0.4 * math.sin(t * 60 + seed)
    return (_e(x - 4 * s, y - 8 * s, 9 * s, 5 * s * w, "#dfefff", 0.8, INK, 1.2 * s, rot=-30)
            + _e(x + 4 * s, y - 8 * s, 9 * s, 5 * s * w, "#dfefff", 0.8, INK, 1.2 * s, rot=30)
            + _e(x, y, 9 * s, 6.5 * s, FLY, 1.0, INK, 1.5 * s)
            + _c(x + 8 * s, y - 2 * s, 3.4 * s, "#c8453a", 1.0, INK, 1 * s))


def _flies(cx, cy, rx, ry, n, sc, seed, t, arrive=1.0):
    """n flies buzzing in loops around (cx, cy); arrive<1 has them still flying in from the right."""
    o = []
    for j in range(n):
        r = random.Random(seed + j)
        a = t * r.uniform(2.0, 3.4) + r.uniform(0, 6.28)
        fx = cx + math.cos(a) * rx * r.uniform(0.4, 1.0)
        fy = cy + math.sin(a * 1.3) * ry * r.uniform(0.4, 1.0)
        u = _clamp(arrive * 1.6 - j / max(1, n) * 0.6, 0, 1)
        fx = fx + (1 - ease(u)) * 900 * sc
        fy = fy - (1 - ease(u)) * 300 * sc
        o.append(_fly(fx, fy, 1.1 * sc, seed + j, t))
        if u < 1:
            o.append(ink([(fx + 14 * sc, fy), (fx + 60 * sc, fy - 16 * sc)], 2 * sc, seed + 40 + j, amp=0.4, color=INK, opacity=0.35, dash="%.0f %.0f" % (6 * sc, 6 * sc)))
    return "".join(o)


def _maggot(x, y, s, seed, t=0.0, rot=0.0):
    """A cute cream grub: five segments, a wiggle, two dot eyes."""
    ph = t * 6 + seed
    pts = [(x + (k - 2) * 7 * s, y + 3 * s * math.sin(ph + k)) for k in range(5)]
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y)]
    for k, (px, py) in enumerate(pts):
        o.append(_c(px, py, (6.5 - abs(k - 2) * 0.8) * s, MAGGOT, 1.0, INK, 1.6 * s))
    o.append(_c(pts[-1][0] + 1.5 * s, pts[-1][1] - 1.5 * s, 1.3 * s, INK))
    o.append('</g>')
    return "".join(o)


def _egg(x, y, s, seed):
    return _e(x, y, 4 * s, 2.4 * s, "#fbf7ea", 1.0, INK, 1 * s, rot=random.Random(seed).uniform(-40, 40))


def _zebrafish(x, y, s, seed, dead=True):
    o = [blob([(x - 34 * s, y), (x - 10 * s, y - 13 * s), (x + 22 * s, y - 9 * s), (x + 34 * s, y), (x + 22 * s, y + 9 * s), (x - 10 * s, y + 12 * s)], seed, "#f3e2a8", 0.6, outline=INK, w=2.5 * s),
         blob([(x + 30 * s, y), (x + 46 * s, y - 12 * s), (x + 44 * s, y + 12 * s)], seed + 1, "#f3e2a8", 0.4, outline=INK, w=2.5 * s)]
    for k in range(3):
        yy = y - 6 * s + k * 6 * s
        o.append(ink([(x - 24 * s, yy), (x + 26 * s, yy)], 2.6 * s, seed + 3 + k, amp=0.4, color="#3f63b8"))
    if dead:
        o.append(ink([(x - 26 * s, y - 6 * s), (x - 18 * s, y + 2 * s)], 2 * s, seed + 8, amp=0.2, color=INK))
        o.append(ink([(x - 26 * s, y + 2 * s), (x - 18 * s, y - 6 * s)], 2 * s, seed + 9, amp=0.2, color=INK))
    else:
        o.append(_c(x - 22 * s, y - 2 * s, 2.6 * s, INK))
    return "".join(o)


def _mouse(x, y, s, seed, dead=True):
    """A lab mouse lying on its side, x eyes."""
    o = [blob(circle_pts(x, y, 30 * s, 14, ry=17 * s), seed, "#e8e4de", 0.6, outline=INK, w=2.5 * s),
         blob(circle_pts(x - 24 * s, y - 12 * s, 9 * s, 10), seed + 1, "#f2c3c8", 0.4, outline=INK, w=2 * s),
         ink([(x + 28 * s, y + 4 * s), (x + 50 * s, y + 10 * s), (x + 62 * s, y)], 2.4 * s, seed + 2, amp=0.4, color="#d9a3aa"),
         _c(x - 33 * s, y + 2 * s, 2.5 * s, "#e07a8a")]
    ex, ey = x - 20 * s, y - 2 * s
    if dead:
        o.append(ink([(ex - 4 * s, ey - 4 * s), (ex + 4 * s, ey + 4 * s)], 2 * s, seed + 3, amp=0.2))
        o.append(ink([(ex - 4 * s, ey + 4 * s), (ex + 4 * s, ey - 4 * s)], 2 * s, seed + 4, amp=0.2))
    else:
        o.append(_c(ex, ey, 2.4 * s, INK))
    return "".join(o)


def _switch(x, y, s, seed, on=1.0):
    """A wall light switch; on 0..1 flips the toggle up and lights it."""
    o = [rect(x - 16 * s, y - 24 * s, x + 16 * s, y + 24 * s, seed, "#fbfbf8", INK, 2.6 * s, 0.5),
         rect(x - 7 * s, y - 14 * s, x + 7 * s, y + 14 * s, seed + 1, "#d9d4c8", INK, 2 * s, 0.3)]
    ty = y + (8 - 16 * on) * s
    o.append(rect(x - 6 * s, ty - 6 * s, x + 6 * s, ty + 6 * s, seed + 2, GLOW if on > 0.5 else "#8f8a80", INK, 2 * s, 0.3))
    if on > 0.5:
        o.append(_c(x, y, 34 * s, GLOW, 0.25))
    return "".join(o)


def _dna(x, y, s, seed, lit=0.0):
    o = []
    if lit > 0:
        o.append(_c(x, y, 46 * s, GLOW, 0.45 * lit))
    o.append(_ic("dna", x, y, 34 * s, seed))
    return "".join(o)


def _heart(x, y, s, seed, beat=True, t=0.0, dead=False):
    k = 1.0 + (0.12 * max(0.0, math.sin(t * 7.5)) if beat else 0.0)
    if dead:
        return ('<g opacity="0.55">%s</g>' % _ic("heart", x, y, 34 * s * k, seed)
                + ink([(x - 40 * s, y + 4 * s), (x + 40 * s, y + 4 * s)], 4 * s, seed + 3, amp=0.2, color=INK))
    return _ic("heart", x, y, 34 * s * k, seed)


def _clockface(x, y, r, seed, hours=None, t=0.0, spin=0.0, col="#fffdf6"):
    """A plain clock (no digits). hours sets the hand; spin sweeps it."""
    o = [blob(circle_pts(x, y, r, 22), seed, col, 0.5, outline=INK, w=0.09 * r)]
    for k in range(12):
        a = k * math.pi / 6
        o.append(_c(x + math.sin(a) * r * 0.8, y - math.cos(a) * r * 0.8, 0.05 * r, INK))
    h = (hours if hours is not None else 3.0) + spin
    ah = h / 12 * 2 * math.pi
    am = (h % 1.0) * 2 * math.pi + t * spin * 0.0
    o.append(ink([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], 0.09 * r, seed + 1, amp=0.2, color=INK))
    o.append(ink([(x, y), (x + math.sin(am) * r * 0.72, y - math.cos(am) * r * 0.72)], 0.06 * r, seed + 2, amp=0.2, color=RED))
    o.append(_c(x, y, 0.07 * r, INK))
    return "".join(o)


def _tag(x, y, s, s_text, seed, col="#fff3c4", size=None):
    """A little label card with hand text on it (drawn by code, so spelled right)."""
    size = size or 26 * s
    w = max(60 * s, size * 0.62 * len(s_text) + 24 * s)
    return rect(x - w / 2, y - size * 0.85, x + w / 2, y + size * 0.55, seed, col, INK, 2.6 * s, 0.6) + _txt(x, y + size * 0.3, s_text, size)


def _thermo(x, y, h, s, seed, fill=0.6, col=RED, marks=None):
    """A thermometer standing on (x, y) - h tall - filled `fill` of the way."""
    o = [rect(x - 12 * s, y - h, x + 12 * s, y - 20 * s, seed, "#fbfbf8", INK, 3 * s, 0.4),
         blob(circle_pts(x, y - 12 * s, 20 * s, 14), seed + 1, col, 0.4, outline=INK, w=3 * s)]
    top = y - 20 * s - (h - 30 * s) * _clamp(fill, 0, 1)
    o.append(rect(x - 6 * s, top, x + 6 * s, y - 16 * s, seed + 2, col, "none", 0, 0.2))
    for k in range(6):
        yy = y - 30 * s - (h - 50 * s) * k / 5
        o.append(ink([(x + 12 * s, yy), (x + 20 * s, yy)], 2 * s, seed + 5 + k, amp=0.2))
    return "".join(o)


def _bubble(x, y, R, src, seed, content, fill="#fffdf6"):
    """A zoom bubble at (x, y) radius R, pointing at `src`, content clipped inside."""
    cid = "adclip%d" % (abs(int(seed * 7 + x * 3 + y)) % 10 ** 7)
    sx_, sy_ = src
    a = math.atan2(sy_ - y, sx_ - x)
    p1 = (x + math.cos(a + 0.35) * R, y + math.sin(a + 0.35) * R)
    p2 = (x + math.cos(a - 0.35) * R, y + math.sin(a - 0.35) * R)
    o = [blob([p1, (sx_, sy_), p2], seed + 1, fill, 0.4, outline=INK, w=0.035 * R, sharp=True),
         blob(circle_pts(x, y, R, 30), seed, fill, 0.6, outline=INK, w=0.045 * R),
         '<clipPath id="%s"><circle cx="%.1f" cy="%.1f" r="%.1f"/></clipPath>' % (cid, x, y, R * 0.96),
         '<g clip-path="url(#%s)">%s</g>' % (cid, content),
         _c(sx_, sy_, 0.05 * R, INK)]
    return "".join(o)


def _cell(x, y, R, seed, t=0.0, acid=0.0, burst=0.0, melt=0.0, selfeat=0.0, sacs=True):
    """One cell: a membrane, a nucleus, enzyme sacs (green bubbles).
    acid tints it sour green; burst pops the sacs; melt wobbles and shrinks it;
    selfeat puts a munching bite on its own edge."""
    r = random.Random(seed)
    Rm = R * (1 - 0.45 * melt)
    wob = 0.04 * R + 0.12 * R * melt
    pts = [(x + math.cos(k / 28 * 6.283) * (Rm + wob * math.sin(k * 1.7 + t * 4)), y + math.sin(k / 28 * 6.283) * (Rm * 0.86 + wob * math.cos(k * 1.3 + t * 3)))
           for k in range(28)]
    body = _mixc("#f6d9c6", "#c9e27a", acid)
    o = [blob(pts, seed, body, 0.4, outline=INK, w=0.04 * R, opacity=1 - 0.6 * melt)]
    if selfeat > 0:
        # a mouth on its own rim, taking bites out of itself
        m = 0.5 + 0.5 * math.sin(t * 8)
        mx, my = x + Rm * 0.62, y - Rm * 0.4
        o.append(blob([(mx - 0.22 * R, my - 0.18 * R * m), (mx + 0.28 * R, my - 0.02 * R), (mx - 0.22 * R, my + 0.18 * R * m)], seed + 9, INK, 0.3, sharp=True))
        for k in range(3):
            u = (t * 0.9 + k / 3) % 1
            o.append(_c(mx + (0.3 + 0.5 * u) * R, my - 0.2 * R * u + k * 0.05 * R, 0.04 * R * (1 - u), body, 1 - u, INK, 0.01 * R))
    o.append(blob(circle_pts(x - 0.12 * R, y + 0.05 * R, 0.28 * R * (1 - 0.3 * melt), 16), seed + 1, "#a27fc8", 0.4, outline=INK, w=0.03 * R, opacity=1 - 0.7 * melt))
    if sacs:
        for k in range(6):
            a = k / 6 * 6.283 + 0.4
            sx_ = x + math.cos(a) * 0.58 * R * (1 - 0.3 * melt)
            sy_ = y + math.sin(a) * 0.5 * R * (1 - 0.3 * melt)
            b = _clamp(burst * 1.6 - k * 0.12, 0, 1)
            if b < 0.5:
                o.append(_c(sx_, sy_, 0.1 * R, "#6fcf6a", 1.0, INK, 0.02 * R))
            else:
                # popped: a splash of green spreading
                o.append(_c(sx_, sy_, (0.1 + 0.25 * (b - 0.5)) * R, "#6fcf6a", 0.55 * (1.2 - b)))
                for q in range(4):
                    aa = q * 1.57 + a
                    o.append(ink([(sx_ + math.cos(aa) * 0.1 * R, sy_ + math.sin(aa) * 0.1 * R), (sx_ + math.cos(aa) * 0.2 * R, sy_ + math.sin(aa) * 0.2 * R)], 0.02 * R, seed + 20 + q, amp=0.2, color=INK, opacity=0.6))
    return "".join(o)


def _gut(x, y, s, seed, fence=0.0, down=0.0, breach=0.0, t=0.0, n=12, spread=0.0):
    """The gut as a pink coiled tube, bacteria inside; a picket fence round it
    (fence 0..1 built), falling (down 0..1); breach sends bacteria chewing out."""
    o = []
    path = []
    rows = 3
    for rrow in range(rows):
        yy = y + (rrow - 1) * 44 * s
        d = 1 if rrow % 2 == 0 else -1
        for k in range(9):
            path.append((x - d * 64 * s + d * 128 * s * k / 8, yy))
        if rrow < rows - 1:
            for k in range(1, 6):
                a = -math.pi / 2 + math.pi * k / 6
                path.append((x + d * 64 * s + d * math.cos(a) * 22 * s, yy + 22 * s + math.sin(a) * 22 * s))
    o.append(ink(path, 34 * s, seed, amp=0.4, color=GUT_D))
    o.append(ink(path, 26 * s, seed + 1, amp=0.4, color=GUT))
    r = random.Random(seed)
    for j in range(n):
        u = (j + 0.5) / n
        k = min(len(path) - 1, int(u * (len(path) - 1)))
        bx, by = path[k]
        if breach > 0:
            ang = r.uniform(0, 6.28)
            d = ease(_clamp(breach * 1.4 - r.uniform(0, 0.4), 0, 1)) * (90 + spread) * s
            bx, by = bx + math.cos(ang) * d, by + math.sin(ang) * d * 0.8
        o.append(_bacterium(bx, by, 0.6 * s, seed + 10 + j, t, rot=r.uniform(-30, 30)))
    if fence > 0:
        # white pickets in a ring; the guards (white cells) on it
        m = 14
        for k in range(m):
            a = k / m * 6.283
            px, py = x + math.cos(a) * 92 * s, y + math.sin(a) * 78 * s
            fall = ease(_clamp(down * 1.5 - k * 0.03, 0, 1))
            if fence * m < k:
                continue
            ang = math.degrees(a) if fall > 0 else 0
            h = 34 * s
            tip = (px + math.cos(a) * h * fall, py - h * (1 - fall) + math.sin(a) * h * fall)
            o.append(ink([(px, py), tip], 7 * s, seed + 60 + k, amp=0.3, color=INK))
            o.append(ink([(px, py), tip], 4 * s, seed + 80 + k, amp=0.3, color="#fbfbf8"))
        if down < 0.3:
            for k in range(3):
                a = k / 3 * 6.283 + 0.5
                gx, gy_ = x + math.cos(a) * 110 * s, y + math.sin(a) * 92 * s
                o.append(_c(gx, gy_, 13 * s, "#f5f5ff", 1.0, INK, 2 * s) + _c(gx - 4 * s, gy_ - 2 * s, 1.8 * s, INK) + _c(gx + 4 * s, gy_ - 2 * s, 1.8 * s, INK)
                         + rect(gx + 10 * s, gy_ - 10 * s, gx + 20 * s, gy_ + 6 * s, seed + 90 + k, "#9fb8e0", INK, 1.6 * s, 0.3))
    return "".join(o)


def _liver_shape(x, y, s, seed, col=LIVER, op=1.0):
    return blob([(x - 44 * s, y - 10 * s), (x - 10 * s, y - 24 * s), (x + 40 * s, y - 20 * s), (x + 46 * s, y - 4 * s), (x + 10 * s, y + 16 * s), (x - 30 * s, y + 12 * s)], seed, col, 0.6, outline=INK, w=2.4 * s, opacity=op)


def _brain_shape(x, y, s, seed, col="#e8a3b5", op=1.0):
    o = [blob(circle_pts(x, y, 30 * s, 18, ry=24 * s), seed, col, 0.6, outline=INK, w=2.4 * s, opacity=op)]
    for k in range(3):
        o.append(ink([(x - 20 * s, y - 10 * s + k * 9 * s), (x - 6 * s, y - 14 * s + k * 9 * s), (x + 8 * s, y - 8 * s + k * 9 * s), (x + 20 * s, y - 12 * s + k * 9 * s)], 1.8 * s, seed + 2 + k, amp=0.5, color=INK, opacity=0.6 * op))
    return "".join(o)


def _glow(x, y, r, op=0.5, col=GLOW):
    return _c(x, y, r, col, op * 0.5) + _c(x, y, r * 0.6, col, op * 0.6)


def _arrow(p0, p1, w, seed, col=RED):
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    h = w * 3.2
    a1 = (p1[0] - math.cos(ang - 0.5) * h, p1[1] - math.sin(ang - 0.5) * h)
    a2 = (p1[0] - math.cos(ang + 0.5) * h, p1[1] - math.sin(ang + 0.5) * h)
    return ink([p0, p1], w, seed, amp=0.4, color=col) + blob([a1, p1, a2], seed + 1, col, 0.3, sharp=True)


def _soundwaves(p0, p1, sc, seed, t, n=3, col=BLUE):
    """Arcs travelling from p0 (a mouth) to p1 (an ear)."""
    o = []
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    for j in range(n):
        u = (t * 0.8 + j / n) % 1.0
        cx_, cy_ = p0[0] + math.cos(ang) * L * u, p0[1] + math.sin(ang) * L * u
        r = (14 + 22 * u) * sc
        pts = [(cx_ + math.cos(ang + a) * r, cy_ + math.sin(ang + a) * r) for a in (-0.9, -0.45, 0, 0.45, 0.9)]
        o.append(ink(pts, 4 * sc, seed + j, amp=0.3, color=col, opacity=0.9 * (1 - u * 0.5)))
    return "".join(o)


def _stink(x, y, sc, seed, t, n=3, far=0.0, col="#8fbf5a"):
    """Wavy stink lines rising; far>0 drifts them sideways a long way."""
    o = []
    for j in range(n):
        u = (t * 0.45 + j / n) % 1.0
        x0 = x + (j - (n - 1) / 2) * 34 * sc + far * u * 900 * sc
        y0 = y - u * (140 + 60 * far) * sc
        pts = [(x0 + 10 * sc * math.sin(k * 1.4 + t * 3 + j), y0 - k * 16 * sc) for k in range(6)]
        o.append(ink(pts, 5 * sc, seed + j, amp=0.3, color=col, opacity=0.85 * (1 - u)))
    return "".join(o)


def _snail(x, y, s, seed, t=0.0):
    x = x + t * 6 * s
    return (blob(circle_pts(x, y - 16 * s, 17 * s, 14), seed, "#d9a45a", 0.5, outline=INK, w=2.4 * s)
            + ink([(x - 6 * s, y - 16 * s), (x, y - 22 * s), (x + 6 * s, y - 16 * s), (x, y - 10 * s)], 2 * s, seed + 1, amp=0.3)
            + blob([(x - 24 * s, y), (x + 30 * s, y), (x + 36 * s, y - 10 * s), (x + 26 * s, y - 16 * s), (x + 14 * s, y - 6 * s), (x - 20 * s, y - 4 * s)], seed + 2, "#c9d9a0", 0.4, outline=INK, w=2.2 * s)
            + ink([(x + 30 * s, y - 12 * s), (x + 36 * s, y - 28 * s)], 1.8 * s, seed + 3, amp=0.2) + _c(x + 36 * s, y - 29 * s, 2.4 * s, INK))


def _sprout(x, y, s, seed, grow=1.0, col=GRASS_V, flower=None):
    h = 36 * s * grow
    o = [ink([(x, y), (x + 2 * s, y - h)], 3 * s, seed, amp=0.3, color=GRASS_D)]
    if grow > 0.3:
        o.append(blob([(x + 2 * s, y - h * 0.6), (x + 16 * s * grow, y - h * 0.8), (x + 4 * s, y - h * 0.5)], seed + 1, col, 0.3, outline=INK, w=1.4 * s))
        o.append(blob([(x, y - h * 0.4), (x - 14 * s * grow, y - h * 0.55), (x - 2 * s, y - h * 0.3)], seed + 2, col, 0.3, outline=INK, w=1.4 * s))
    if flower and grow > 0.7:
        for k in range(5):
            a = k * 1.2566
            o.append(_c(x + 2 * s + math.cos(a) * 6 * s, y - h + math.sin(a) * 6 * s, 4.5 * s, flower, 1.0, INK, 1 * s))
        o.append(_c(x + 2 * s, y - h, 3.5 * s, GOLD))
    return "".join(o)


def _grass_row(x0, x1, y, sc, seed, col=GRASS, h=18, n=None):
    r = random.Random(seed)
    n = n or max(4, int(abs(x1 - x0) / (16 * sc)))
    o = []
    for j in range(n):
        x = x0 + (x1 - x0) * (j + r.uniform(0, 0.8)) / n
        hh = h * r.uniform(0.6, 1.2) * sc
        o.append(ink([(x - 4 * sc, y), (x + r.uniform(-4, 4) * sc, y - hh), (x + 4 * sc, y)], 2.4 * sc, seed + j, amp=0.3, color=col))
    return "".join(o)


def _calendar(x, y, s, seed, label, sub=None, col="#fffdf6"):
    """A tear-off calendar page with a word/number on it (code text, spelled right)."""
    o = [rect(x - 46 * s, y - 50 * s, x + 46 * s, y + 46 * s, seed, col, INK, 3 * s, 0.6),
         rect(x - 46 * s, y - 50 * s, x + 46 * s, y - 26 * s, seed + 1, RED, INK, 3 * s, 0.4)]
    for k in (-24, 0, 24):
        o.append(_c(x + k * s, y - 50 * s, 4 * s, INK))
    o.append(_txt(x, y + 18 * s, label, 38 * s))
    if sub:
        o.append(_txt(x, y - 32 * s, sub, 15 * s, "#ffffff"))
    return "".join(o)


# ================================================================ the body
LIVE_SKIN = "#d9b48c"          # tan: what the hero's skin was, to fade from


class _G:
    """Where everything is, for one lying body this frame."""
    def __init__(self, cx, gy, sc, sx, top, lift=18.0, DW=1920, DH=1080):
        self.cx, self.gy, self.sc, self.sx, self.top = cx, gy, sc, sx, top
        self.hip = top - lift * sc
        self.DW, self.DH = DW, DH

    def at(self, h, off=0.0):
        """A point h units up the (standing) body, off units below its centre line."""
        return (self.cx + self.sx * (h - 118) * self.sc, self.hip + off * self.sc)

    @property
    def head(self):
        return self.at(282)

    def x(self, h):
        return self.cx + self.sx * (h - 118) * self.sc


def _lie(A, base, sc, gy, cx, sx, top, lift=18.0, DW=1920, DH=1080, arms=0.0):
    """Flat on the back, on a surface whose top is at `top`."""
    p = pose(la=6 + arms, le=8, ra=6 + arms, re=8, ll=3, rl=-3, lean=0, head=0)
    A["pose"] = mix_pose(base, p, 1.0)
    A["rot"] = 90 * sx
    A["pivot"] = "hip"
    A["free"] = True
    A["shadow"] = False
    A["breath"] = 0.0
    g = _G(cx, gy, sc, sx, top, lift, DW, DH)
    A["dy"] = g.hip - (gy - 118 * sc)
    A["face"] = dict(eyes="closed", mouth="flat", brow=0, gaze=(0, 0))
    A["focus"] = g.head
    A["contact"] = (cx, top)
    return g


def _monitor(x, gy, sc, seed, t, mode="flat", spike=0.0, top=None):
    """A heart/brain monitor on a wall arm above the bed head. mode: flat, beat, eeg."""
    top = top if top is not None else gy - 470 * sc
    o = [ink([(x, top - 90 * sc), (x, top - 10 * sc)], 6 * sc, seed, amp=0.2, color=STEEL_D),
         rect(x - 80 * sc, top - 10 * sc, x + 80 * sc, top + 80 * sc, seed + 2, "#2b3440", INK, 4 * sc, 0.6)]
    pts = []
    for k in range(33):
        u = k / 32
        px = x - 68 * sc + 136 * sc * u
        y0 = top + 36 * sc
        if mode == "beat":
            ph = (u * 2 - t * 0.9) % 1.0
            dy_ = -26 * sc if 0.45 < ph < 0.5 else (14 * sc if 0.5 <= ph < 0.55 else 0)
        elif mode == "eeg":
            amp = 6 + 20 * spike
            dy_ = amp * sc * math.sin(u * 40 + t * 9) * (0.6 + 0.4 * math.sin(u * 7 + t))
        else:
            dy_ = 0.0
        pts.append((px, y0 + dy_))
    col = "#6fe07a" if mode != "eeg" else "#7fd0ff"
    o.append(ink(pts, 3.5 * sc, seed + 3, amp=0.15, color=col, sharp=True))
    return "".join(o), (x, top + 36 * sc)


def _bed(g, seed, t, blanket=True, monitor="flat", spike=0.0):
    """A raised hospital bed: frame, wheels, head and foot rails, mattress,
    pillow; the monitor beside the head end. Returns (pre, post, monitor_pt)."""
    sc, sx, T, gy = g.sc, g.sx, g.top, g.gy
    xf, xh = g.x(-60), g.x(350)
    x0, x1 = min(xf, xh), max(xf, xh)
    pre = []
    # legs and wheels
    for xx in (x0 + 24 * sc, x1 - 24 * sc):
        pre.append(ink([(xx, T + 34 * sc), (xx, gy - 16 * sc)], 8 * sc, seed + 1, amp=0.2, color=STEEL_D))
        pre.append(_c(xx, gy - 9 * sc, 9 * sc, INK))
    pre.append(ink([(x0 + 24 * sc, gy - 60 * sc), (x1 - 24 * sc, gy - 60 * sc)], 6 * sc, seed + 2, amp=0.2, color=STEEL_D))
    # head board and foot board
    hb = xh
    pre.append(rect(min(hb, hb + sx * 18 * sc), T - 120 * sc, max(hb, hb + sx * 18 * sc), T + 40 * sc, seed + 3, STEEL, INK, 3.5 * sc, 0.4))
    fb = xf
    pre.append(rect(min(fb, fb - sx * 18 * sc), T - 60 * sc, max(fb, fb - sx * 18 * sc), T + 40 * sc, seed + 4, STEEL, INK, 3.5 * sc, 0.4))
    # frame and mattress
    pre.append(rect(x0, T + 20 * sc, x1, T + 40 * sc, seed + 5, STEEL, INK, 3.5 * sc, 0.4))
    pre.append(rect(x0 + 6 * sc, T - 2 * sc, x1 - 6 * sc, T + 24 * sc, seed + 6, "#f4f7f9", INK, 3.5 * sc, 0.6))
    # side rail behind the body
    pre.append(ink([(x0 + 60 * sc, T - 44 * sc), (x1 - 90 * sc, T - 44 * sc)], 5 * sc, seed + 7, amp=0.2, color=STEEL_D))
    for xx in (x0 + 70 * sc, x1 - 100 * sc):
        pre.append(ink([(xx, T - 44 * sc), (xx, T)], 4 * sc, seed + 8, amp=0.2, color=STEEL_D))
    # pillow under the head
    hx, hy = g.head
    pre.append(blob(circle_pts(hx + sx * 6 * sc, T - 10 * sc, 58 * sc, 16, ry=16 * sc), seed + 9, "#ffffff", 0.6, outline=INK, w=3 * sc))
    mon, mpt = "", None
    if monitor:
        mon, mpt = _monitor(xf - sx * 130 * sc, gy, sc, seed + 20, t, monitor, spike)
    pre.insert(0, mon)
    post = []
    if blanket:
        a, b = g.x(-40), g.x(128)
        post.append(blob([(a, T + 6 * sc), (a, g.hip - 40 * sc), ((a + b) / 2, g.hip - 46 * sc), (b, g.hip - 42 * sc), (b + sx * 8 * sc, T + 6 * sc)],
                         seed + 30, SHEET, 1.2, outline=INK, w=3.5 * sc))
        post.append(rect(min(b - sx * 16 * sc, b + sx * 10 * sc), g.hip - 44 * sc, max(b - sx * 16 * sc, b + sx * 10 * sc), T + 6 * sc, seed + 31, "#ffffff", INK, 3 * sc, 0.5))
    return "".join(pre), "".join(post), mpt


def _table(g, seed, t, sheet=True, tag=True):
    """A steel morgue table on a pedestal, a sheet over the legs, a toe tag."""
    sc, sx, T, gy = g.sc, g.sx, g.top, g.gy
    xf, xh = g.x(-50), g.x(330)
    x0, x1 = min(xf, xh), max(xf, xh)
    xm = (x0 + x1) / 2
    pre = [rect(xm - 30 * sc, T + 16 * sc, xm + 30 * sc, gy - 10 * sc, seed + 1, STEEL_D, INK, 3.5 * sc, 0.3),
           rect(xm - 90 * sc, gy - 14 * sc, xm + 90 * sc, gy, seed + 2, STEEL_D, INK, 3.5 * sc, 0.3),
           rect(x0, T, x1, T + 18 * sc, seed + 3, STEEL, INK, 3.5 * sc, 0.3),
           ink([(x0 + 10 * sc, T + 4 * sc), (x1 - 10 * sc, T + 4 * sc)], 2 * sc, seed + 4, amp=0.2, color="#ffffff", opacity=0.8)]
    hx, hy = g.head
    pre.append(rect(hx - 26 * sc, T - 16 * sc, hx + 26 * sc, T + 2 * sc, seed + 5, "#7e8794", INK, 3 * sc, 0.4))
    post = []
    if sheet:
        a, b = g.x(-34), g.x(112)
        post.append(blob([(a, T + 4 * sc), (a, g.hip - 36 * sc), ((a + b) / 2, g.hip - 42 * sc), (b, g.hip - 38 * sc), (b + sx * 6 * sc, T + 4 * sc)],
                         seed + 30, "#f7f7f2", 1.2, outline=INK, w=3.5 * sc))
    if tag:
        fx, fy = g.x(-34), g.hip
        tx, ty = fx - sx * 30 * sc, fy + 40 * sc
        post.append(ink([(fx, fy), (tx, ty - 14 * sc)], 1.6 * sc, seed + 40, amp=0.3))
        post.append(rect(tx - 16 * sc, ty - 14 * sc, tx + 16 * sc, ty + 10 * sc, seed + 41, "#f3dd9a", INK, 2.2 * sc, 0.4))
    return "".join(pre), "".join(post)


def _ground_bits(g, seed, dry=0.0):
    """Grass tufts round a body lying in a field, so it sits IN the grass."""
    col = _mixc(GRASS_D, "#b59a5a", dry)
    return _grass_row(g.x(-30), g.x(320), g.gy + 18 * g.sc, g.sc, seed, col, h=13)


def _soilband(DW, DH, S, sc, seed, patch=None, patch_col=GRASS_V, dull=GRASS, flowers=0.0, wither=0.0):
    """A cutaway of the ground: surface at y=S, soil down to the bottom of the
    frame. patch=(x0, x1) is the stretch of grass above the body."""
    o = [rect(-20, S, DW + 20, DH + 40, seed, SOIL, INK, 4, 0.8)]
    r = random.Random(seed)
    for j in range(60):
        o.append(_c(r.uniform(0, DW), r.uniform(S + 20, DH), r.uniform(3, 9) * sc, SOIL_D if j % 2 else SOIL_L, 0.7))
    o.append(rect(-20, S - 6 * sc, DW + 20, S + 12 * sc, seed + 1, dull, INK, 3, 0.6))
    o.append(_grass_row(0, DW, S - 4 * sc, sc, seed + 2, GRASS_D, h=16, n=int(DW / (22 * sc))))
    if patch:
        a, b = patch
        pc = _mixc(patch_col, "#b08a4a", wither)
        o.append(rect(a, S - 8 * sc, b, S + 12 * sc, seed + 3, pc, INK, 3, 0.6))
        o.append(_grass_row(a, b, S - 6 * sc, sc, seed + 4, _mixc("#2f9a2a", "#8a6a3a", wither), h=30 * (1 - 0.5 * wither), n=int(abs(b - a) / (9 * sc))))
        if flowers > 0:
            rr = random.Random(seed + 5)
            for j in range(int(8 * flowers)):
                fx = a + (b - a) * rr.uniform(0.05, 0.95)
                o.append(_sprout(fx, S - 4 * sc, sc * 1.2, seed + 50 + j, min(1.0, flowers * 1.3), flower=rr.choice(("#ff6f91", "#ffd23f", "#7fb2ff", "#ffffff"))))
    return "".join(o)


# =============================================================== actions
BED_TOP = 150          # mattress top above the floor
TABLE_TOP = 140        # morgue table top
SOIL_RAISE = 190       # the cutaway's surface, above the characters' ground


def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    A = _base(base)
    t = secs
    if name.startswith("bed_"):
        _bed_action(A, name[4:], t, base, sc, DW, DH, gy, cx, seed, sx)
    elif name.startswith("tbl_"):
        _table_action(A, name[4:], t, base, sc, DW, DH, gy, cx, seed, sx)
    elif name.startswith("gnd_") or name == "snow_still":
        _ground_action(A, name[4:] if name.startswith("gnd_") else "snow", t, base, sc, DW, DH, gy, cx, seed, sx)
    elif name.startswith("soil_"):
        _soil_action(A, name[5:], t, base, sc, DW, DH, gy, cx, seed, sx)
    elif name.startswith("you_"):
        _you_action(A, name[4:], t, base, sc, DW, DH, gy, cx, seed, sx)
    else:
        _staff_action(A, name, t, base, sc, DW, DH, gy, cx, seed, sx, partner_x)
    return A


# ---------------------------------------------------------------- in bed
def _bed_action(A, v, t, base, sc, DW, DH, gy, cx, seed, sx):
    g = _lie(A, base, sc, gy, cx, sx, gy - BED_TOP * sc, DW=DW, DH=DH)
    mon = "flat"
    spike = 0.0
    if v in ("eeg", "eegspike"):
        mon = "eeg"
        spike = _ramp_in(t, 0.8, 0.6) * (0.7 + 0.3 * math.sin(t * 5)) if v == "eegspike" else 0.0
    pre, post, mpt = _bed(g, seed, t, blanket=True, monitor=mon, spike=spike)
    hx, hy = g.head
    o = []          # drawn over the body, before the blanket
    top = []        # drawn over everything
    skin = None
    # ---- the skin: what colour is the body now
    if v == "pale":
        skin = _mixc(LIVE_SKIN, SKIN["pale"], _ramp_in(t, 0.2, 2.2))
    elif v in ("gravity", "pool"):
        skin = SKIN["pale"]
    elif v == "purple":
        skin = _mixc(SKIN["pale"], SKIN["purple"], _ramp_in(t, 0.3, 1.8))
    elif v == "cool":
        skin = _mixc(SKIN["purple"], SKIN["cool"], _ramp_in(t, 0.2, 3.0))
    if skin:
        A["skin"] = skin

    if v == "dead":
        pass
    elif v == "heart":
        # the heart above the chest: one last weak beat, then still, and a stamp of the time
        u = _ramp_in(t, 0.0, 0.9)
        hx2, hy2 = g.at(200, -150)
        top.append(_heart(hx2, hy2, sc * 1.6, seed + 50, beat=t < 0.9, t=t, dead=t >= 0.9))
        top.append(_tag(hx2 + sx * 190 * sc, hy2, sc, "11 SECONDS AGO", seed + 51, size=26 * sc))
        top.append(_txt(hx2, hy2 + 70 * sc, "STOPPED", 24 * sc, RED))
    elif v == "inside":
        # an x-ray view: organs and cells inside still busy, glowing, going about their work
        for j, (h, off, r) in enumerate(((200, -4, 30), (160, 8, 26), (250, 0, 22), (282, -6, 30), (130, 4, 22))):
            px, py = g.at(h, off)
            pul = 0.5 + 0.5 * math.sin(t * 5 + j)
            o.append(_glow(px, py, (r * 1.6 + 10 * pul) * sc, 0.65))
            for q in range(3):
                a = t * 3 + q * 2.1 + j
                o.append(_c(px + math.cos(a) * r * 0.6 * sc, py + math.sin(a) * r * 0.4 * sc, 3.5 * sc, "#f07a4a", 0.9))
    elif v == "genes":
        # DNA over the body, and one by one their switches flip ON
        for j in range(3):
            px, _ = g.at(20 + j * 130)
            py = g.hip - 250 * sc
            on = _ramp_in(t, 0.5 + j * 0.7, 0.25)
            top.append(_dna(px, py, sc * 1.6, seed + 60 + j, lit=on))
            top.append(_switch(px, py + 100 * sc, sc * 1.2, seed + 70 + j, on))
            top.append(_txt(px, py + 160 * sc, "ON" if on > 0.5 else "OFF", 24 * sc, "#3aa56a" if on > 0.5 else INK))
    elif v == "bacteria":
        bx, by = g.at(150, -6)
        c = _gut(0, 0, 1, seed + 80, breach=_ramp_in(t, 0.4, 2.5), t=t, n=10)
        R = 150 * sc
        cx2, cy2 = bx - sx * 60 * sc, g.hip - 260 * sc
        top.append(_bubble(cx2, cy2, R, (bx, by), seed + 81, '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (cx2, cy2, R / 150, c)))
    elif v == "blood":
        # red vessels along the body, the blood in them sliding - and stopping
        v_ = max(0.0, 1.0 - t / 1.4)
        pos = t * 1.2 if t < 1.4 else 1.4 * 1.2 - 0.3
        for j, off in enumerate((-18, 0, 18)):
            pts = [g.at(h, off + 4 * math.sin(h * 0.05 + j)) for h in range(30, 300, 15)]
            o.append(ink(pts, 3 * sc, seed + 90 + j, amp=0.3, color="#d23a3a", opacity=0.85))
            for q in range(6):
                u = ((q / 6) + pos * 0.5 + j * 0.1) % 1.0
                px, py = g.at(30 + 270 * u, off + 4 * math.sin((30 + 270 * u) * 0.05 + j))
                o.append(_c(px, py, 5 * sc, "#8b1414"))
        hx2, hy2 = g.at(200, -150)
        top.append(_heart(hx2, hy2, sc * 1.4, seed + 50, beat=False, dead=True))
        if v_ <= 0:
            top.append(_ic("cross", hx2 + sx * 120 * sc, hy2, 26 * sc, seed + 52))
    elif v == "spark":
        # a faint light still flickering in the head
        f = 0.5 + 0.5 * math.sin(t * 6) * math.sin(t * 2.3)
        top.append(_glow(hx, hy, 70 * sc * (0.8 + 0.3 * f), 0.55 + 0.35 * f))
        top.append(_ic("bulb", hx, hy - 110 * sc, 30 * sc * (0.9 + 0.2 * f), seed + 102))
    elif v in ("eeg", "eegspike"):
        # electrodes on the head, wires to the monitor
        for j in range(4):
            a = -1.2 + j * 0.8
            ex, ey = hx + math.cos(a) * 44 * sc * sx, hy + math.sin(a) * 44 * sc
            o.append(_c(ex, ey, 6 * sc, "#e0563f", 1.0, INK, 2 * sc))
            if mpt:
                o.append(ink([(ex, ey), ((ex + mpt[0]) / 2, ey - 60 * sc), (mpt[0] - sx * 70 * sc, mpt[1] + 40 * sc)], 2 * sc, seed + 100 + j, amp=0.5, color="#5a5a66", opacity=0.8))
        if v == "eegspike":
            o.append(_glow(hx, hy, 50 * sc, 0.6 * spike))
        else:
            top.append(_tag(g.x(0), g.hip - 330 * sc, sc, "CANADA, 2020", seed + 105, size=32 * sc))
            top.append(_tag(g.x(0), g.hip - 260 * sc, sc, "NO RESPONSE", seed + 106, col="#ffffff", size=24 * sc))
    elif v == "senses":
        # sight, smell, taste, touch go out one by one; hearing stays lit last
        icons = (("eye", None), ("nose", None), ("tongue", None), ("hand", None), ("ear", None))
        for j, (nm, _) in enumerate(icons):
            px, _ = g.at(-40 + j * 95)
            py = g.hip - 220 * sc
            off_ = _ramp_in(t, 0.5 + j * 0.55, 0.3) if nm != "ear" else 0.0
            if nm == "ear":
                top.append(_glow(px, py, 70 * sc, 0.6 + 0.2 * math.sin(t * 5)))
                top.append(_ear(px, py, sc * 1.9, seed + 110))
            elif nm == "tongue":
                top.append('<g opacity="%.2f">%s</g>' % (1 - 0.8 * off_, _tongue(px, py, sc * 1.8, seed + 111)))
            else:
                top.append('<g opacity="%.2f">%s</g>' % (1 - 0.8 * off_, _ic(nm, px, py, 40 * sc, seed + 112 + j)))
            if off_ > 0.5:
                top.append(_ic("cross", px, py, 30 * sc, seed + 120 + j))
            top.append(_txt(px, py + 80 * sc, ("SIGHT", "SMELL", "TASTE", "TOUCH", "HEARING")[j], 20 * sc, RED if nm == "ear" else INK))
    elif v == "hear":
        # the ear is lit: a voice is reaching it
        pul = 0.5 + 0.5 * math.sin(t * 5)
        o.append(_glow(hx + sx * 6 * sc, hy - 4 * sc, (40 + 10 * pul) * sc, 0.55))
        top.append(_ear(hx - sx * 10 * sc, hy - 70 * sc, sc * 0.9, seed + 110))
    elif v == "brain":
        # the hungry brain: a glowing brain eating, a fifth of the pie, an empty store
        bx, by = hx + sx * 10 * sc, g.hip - 200 * sc
        top.append(_brain_shape(bx, by, sc * 2.0, seed + 130))
        m = 0.5 + 0.5 * math.sin(t * 9)
        top.append(blob([(bx - 12 * sc, by + 36 * sc), (bx + 12 * sc, by + 36 * sc), (bx, by + (40 + 10 * m) * sc)], seed + 131, INK, 0.2, sharp=True))
        top.append(ink([(hx, hy - 30 * sc), (bx, by + 44 * sc)], 3 * sc, seed + 132, amp=0.4, color=INK, opacity=0.5, dash="%.0f %.0f" % (6 * sc, 6 * sc)))
        # the pie: a fifth of all your energy
        px, py = g.at(40, -210)
        pr = 58 * sc
        u = _ramp_in(t, 0.8, 0.8)
        top.append(blob(circle_pts(px, py, pr, 24), seed + 133, "#fbf7ea", 0.4, outline=INK, w=3 * sc))
        a0, a1 = -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.2 * u
        wedge = [(px, py)] + [(px + math.cos(a0 + (a1 - a0) * k / 10) * pr, py + math.sin(a0 + (a1 - a0) * k / 10) * pr) for k in range(11)]
        if u > 0.02:
            top.append(blob(wedge, seed + 134, "#e0563f", 0.2, outline=INK, w=2.5 * sc, sharp=True))
        top.append(_txt(px, py + pr + 34 * sc, "1/5", 30 * sc))
        # no reserves: an empty tank
        if t > 2.2:
            tx_ = px + sx * 170 * sc
            top.append(rect(tx_ - 30 * sc, py - 50 * sc, tx_ + 30 * sc, py + 50 * sc, seed + 135, "#fbfbf8", INK, 3 * sc, 0.4))
            top.append(rect(tx_ - 24 * sc, py + 38 * sc, tx_ + 24 * sc, py + 44 * sc, seed + 136, "#e0563f", "none", 0, 0.2))
            top.append(_txt(tx_, py + 90 * sc, "EMPTY", 24 * sc, RED))
    elif v == "braindie":
        # five minutes on the stopwatch; the brain's cells going dark one by one
        bx, by = hx + sx * 10 * sc, g.hip - 200 * sc
        u = _clamp(t / 3.0, 0, 1)
        top.append(_brain_shape(bx, by, sc * 2.0, seed + 130, col=_mixc("#e8a3b5", "#9a9398", u)))
        r = random.Random(seed + 140)
        for j in range(10):
            ax, ay = bx + r.uniform(-44, 44) * sc, by + r.uniform(-34, 34) * sc
            dead = u > (j + 1) / 11
            top.append(_c(ax, ay, 6 * sc, "#5a5560" if dead else "#ffd23f", 1.0, INK, 1.5 * sc))
        sx_, sy_ = g.at(40, -210)
        top.append(_ic("stopwatch", sx_, sy_, 56 * sc, seed + 141))
        a = u * 2 * math.pi * 5 / 60 * 12   # five minutes of a sweep
        top.append(ink([(sx_, sy_ + 8 * sc), (sx_ + math.sin(a) * 34 * sc, sy_ + 8 * sc - math.cos(a) * 34 * sc)], 3.5 * sc, seed + 142, amp=0.2, color=RED))
        top.append(_txt(sx_, sy_ + 90 * sc, "5 MIN", 30 * sc))
    elif v == "slow":
        # the brain has gone dark, the rest of the body is still lit; a snail on the rail
        bx, by = hx + sx * 10 * sc, g.hip - 200 * sc
        top.append(_brain_shape(bx, by, sc * 1.6, seed + 130, col="#9a9398"))
        for j, h in enumerate((40, 110, 170, 220)):
            px, py = g.at(h, 0)
            o.append(_glow(px, py, 34 * sc, 0.4 + 0.15 * math.sin(t * 2 + j)))
        rx_ = g.x(30)
        top.append(_snail(rx_, g.top - 44 * sc, sc * 1.1, seed + 150, t))
    elif v == "pale":
        # the tiny vessels near the skin draining away
        fade = 1 - _ramp_in(t, 0.2, 2.2)
        r = random.Random(seed + 160)
        for j in range(12):
            h = r.uniform(40, 300)
            px, py = g.at(h, r.uniform(-30, 20))
            drop = (1 - fade) * 30 * sc
            o.append(ink([(px - 8 * sc, py + drop), (px, py - 4 * sc + drop), (px + 8 * sc, py + 2 * sc + drop)], 2.4 * sc, seed + 161 + j, amp=0.5, color="#e0453f", opacity=0.9 * fade))
    elif v == "gravity":
        # heavy arrows pulling down; the red settling to the underside
        for j in range(4):
            px, _ = g.at(40 + j * 80)
            u = (t * 0.8 + j * 0.25) % 1.0
            top.append(_arrow((px, g.hip - 200 * sc + u * 30 * sc), (px, g.hip - 90 * sc + u * 30 * sc), 7 * sc, seed + 170 + j))
        r = random.Random(seed + 180)
        for j in range(16):
            h = r.uniform(30, 300)
            u = _clamp(t / 2.4 + r.uniform(-0.2, 0.2), 0, 1)
            px, py = g.at(h, -24 + 52 * ease(u))
            o.append(_c(px, py, 4 * sc, "#b8323a", 0.9))
    elif v == "pool":
        u = _ramp_in(t, 0.2, 3.0)
        o.append(_livor(g, seed, u * 0.85))
    elif v == "purple":
        u = _ramp_in(t, 0.3, 1.8)
        o.append(_livor(g, seed, u))
    elif v == "cool":
        o.append(_livor(g, seed, 1.0))
        u = _ramp_in(t, 0.3, 3.2)
        tx_ = g.x(60)
        base_y = g.top - 60 * sc
        top.append(_thermo(tx_, base_y, 200 * sc, sc * 1.1, seed + 190, fill=0.85 - 0.45 * u, col=_mixc(RED, BLUE, u)))
        deg = 37 - (37 - 21) * u
        top.append(_tag(tx_, base_y - 240 * sc, sc, "%d°" % round(deg), seed + 191, col=_mixc("#ffd9c9", "#d6e6ff", u), size=34 * sc))
        # the room: a thermometer on the wall at 21
        rx_ = g.x(250) + sx * 250 * sc
        top.append(_thermo(rx_, g.hip - 70 * sc, 160 * sc, sc * 0.9, seed + 192, fill=0.4, col=BLUE))
        top.append(_tag(rx_, g.hip - 260 * sc, sc, "ROOM 21°", seed + 193, size=24 * sc))
        r = random.Random(seed + 194)
        for j in range(6):
            px, py = g.at(r.uniform(40, 300), r.uniform(-40, -10))
            tw = 0.5 + 0.5 * math.sin(t * 4 + j)
            if u > 0.3:
                top.append(_ic("snowflake", px, py - 20 * sc, 9 * sc * tw, seed + 195 + j))
    A["pre"] = pre
    A["post"] = "".join(o) + post + "".join(top)
    return A


def _livor(g, seed, u):
    """Purple pooled along the underside: everywhere the body touches the bed."""
    if u <= 0:
        return ""
    sc = g.sc
    o = []
    for (h0, h1, w) in ((150, 300, 20), (60, 150, 16)):
        a, b = g.at(h0, 26), g.at(h1, 26)
        o.append(_e((a[0] + b[0]) / 2, a[1], abs(b[0] - a[0]) / 2, w * sc, LIVOR, 0.75 * u))
    hx, hy = g.head
    o.append(_e(hx, hy + 30 * sc, 40 * sc, 14 * sc, LIVOR, 0.75 * u))
    return "".join(o)


def _ear(x, y, s, seed):
    return (blob([(x - 12 * s, y - 24 * s), (x + 10 * s, y - 28 * s), (x + 20 * s, y - 8 * s), (x + 10 * s, y + 12 * s), (x + 2 * s, y + 26 * s), (x - 10 * s, y + 20 * s), (x - 6 * s, y + 4 * s), (x - 16 * s, y - 8 * s)],
                 seed, "#f2b99a", 0.5, outline=INK, w=2.6 * s)
            + ink([(x - 4 * s, y - 14 * s), (x + 8 * s, y - 14 * s), (x + 8 * s, y + 2 * s), (x, y + 8 * s)], 2 * s, seed + 1, amp=0.3))


def _tongue(x, y, s, seed):
    return (blob([(x - 22 * s, y - 10 * s), (x + 22 * s, y - 10 * s), (x + 18 * s, y + 14 * s), (x, y + 26 * s), (x - 18 * s, y + 14 * s)], seed, "#ef7f8f", 0.5, outline=INK, w=2.6 * s)
            + ink([(x, y - 8 * s), (x, y + 12 * s)], 2 * s, seed + 1, amp=0.2, color="#b8465a"))


def _hl(g, ox, oy):
    """A point on the lying head, given in the standing head's own frame
    (ox right, oy down, from the head centre, in rig units)."""
    hx, hy = g.head
    return (hx - oy * g.sx * g.sc, hy + ox * g.sx * g.sc)


def _backofhead(g, seed, hair="#5a3b22"):
    """Face down: the back of the head covers the face."""
    hx, hy = g.head
    sc = g.sc
    o = [blob(circle_pts(hx, hy, 49 * sc, 24), seed, hair, 0.8, outline=INK, w=4 * sc)]
    for k in range(5):
        a = -0.9 + k * 0.45
        o.append(ink([(hx + g.sx * 20 * sc, hy + a * 30 * sc), (hx + g.sx * 44 * sc, hy + a * 40 * sc)], 2.2 * sc, seed + k, amp=0.4, color="#3a2616"))
    return "".join(o)


def _bubble_on(g, h, off, seed, content_fn, R=150, side=-1, lift=260):
    """A zoom bubble above the body, pointing at a point h up it; content_fn(x, y, s) draws the inside."""
    sc = g.sc
    bx, by = g.at(h, off)
    R = R * sc
    cx2 = bx + side * g.sx * 70 * sc
    cy2 = g.hip - lift * sc
    cx2 = max(R + 10, min(g.DW - R - 10, cx2))
    cy2 = max(R + 10, cy2)
    return _bubble(cx2, cy2, R, (bx, by), seed, content_fn(cx2, cy2, R / 150))


def _cloud(x, y, s, seed, col="#c9d98a", op=0.9):
    o = []
    for k, (dx, dy, r) in enumerate(((-40, 6, 30), (-12, -14, 36), (22, -6, 32), (46, 10, 24), (4, 16, 30))):
        o.append(blob(circle_pts(x + dx * s, y + dy * s, r * s, 14), seed + k, col, 0.6, outline=INK, w=2.5 * s, opacity=op))
    for k, (dx, dy, r) in enumerate(((-40, 6, 27), (-12, -14, 33), (22, -6, 29), (46, 10, 21), (4, 16, 27))):
        o.append(_c(x + dx * s, y + dy * s, r * s, col, op))
    return "".join(o)


# ------------------------------------------------------------ morgue table
def _table_action(A, v, t, base, sc, DW, DH, gy, cx, seed, sx):
    g = _lie(A, base, sc, gy, cx, sx, gy - TABLE_TOP * sc, DW=DW, DH=DH)
    pre, post = _table(g, seed, t)
    hx, hy = g.head
    o, top = [], []
    A["skin"] = SKIN["purple"]
    livor = 1.0
    if v in ("alive", "heal", "selfeat", "dissolve", "organs", "liver", "brain", "passengers", "outnumber", "fence", "fencedown", "spread", "liverbact", "allorgans", "youeat"):
        A["skin"] = _mixc(SKIN["purple"], SKIN["grey"], 0.35)
    if v == "eyejaw":
        u = _ramp_in(t, 0.3, 0.5)
        ex, ey = _hl(g, 0, -8)
        jx, jy = _hl(g, 0, 30)
        top.append(_e(ex, ey, 22 * sc, 40 * sc, "none", 1.0, RED, 4 * sc * u))
        if t > 1.2:
            top.append(_e(jx, jy, 16 * sc, 34 * sc, "none", 1.0, RED, 4 * sc * _ramp_in(t, 1.2, 0.5)))
        for k in range(3):
            a = t * 20 + k
            top.append(ink([(ex + g.sx * 30 * sc, ey - 30 * sc + k * 30 * sc), (ex + g.sx * (42 + 3 * math.sin(a)) * sc, ey - 34 * sc + k * 30 * sc)], 2.5 * sc, seed + 70 + k, amp=0.2, color=RED, opacity=u))
        A["focus"] = g.head
    elif v in ("lock", "rigid"):
        spots = [(_hl(g, 0, 34), 0.3), (g.at(160, -44), 0.9), (g.at(60, -40), 1.4), (g.at(220, -44), 1.9), (g.at(110, -40), 2.3)]
        for j, ((px, py), t0) in enumerate(spots):
            if v == "rigid" or t > t0:
                k = 1.0 if v == "rigid" else ease(_clamp((t - t0) / 0.25, 0, 1))
                top.append(_padlock(px, py - 26 * sc, sc * (1.5 + 0.4 * (1 - k)), seed + 80 + j, open_=0.0))
                if v == "lock" and t - t0 < 0.3:
                    top.append(_streaks(px, py - 20 * sc, 2, 20 * sc, seed + 90 + j, 1, t, 12 * sc, op=0.6))
        if v == "rigid":
            # stiff as a board: a straight ruler line along it, and the twelve hour clock
            a, b = g.at(-10, -52), g.at(300, -52)
            top.append(ink([a, b], 3 * sc, seed + 95, amp=0.05, color=INK, opacity=0.5, dash="%.0f %.0f" % (10 * sc, 8 * sc)))
            cxk, cyk = g.at(120, -230)
            top.append(_clockface(cxk, cyk, 56 * sc, seed + 96, hours=12.0))
            top.append(_txt(cxk, cyk + 90 * sc, "12 HOURS", 30 * sc))
    elif v == "fixed":
        # the purple is set: a padlock on it
        px, py = g.at(190, 26)
        top.append(_padlock(px, py + 30 * sc, sc * 1.1, seed + 81))
    elif v == "prone":
        # found face down, but the purple is on the back (which faces up now): moved
        livor = 0.0
        A["skin"] = SKIN["pale"]
        o.append(_backofhead(g, seed + 100))
        for (h0, h1, w) in ((150, 300, 18), (40, 150, 14)):
            a, b = g.at(h0, -34), g.at(h1, -34)
            o.append(_e((a[0] + b[0]) / 2, a[1], abs(b[0] - a[0]) / 2, w * sc, LIVOR, 0.8))
        u = _ramp_in(t, 1.2, 0.8)
        if u > 0:
            # the curved arrow: somebody turned you over
            c0 = g.at(80, -150)
            c1 = g.at(250, -150)
            mid = ((c0[0] + c1[0]) / 2, c0[1] - 70 * sc)
            pts = [c0, mid, c1]
            top.append(ink(pts, 6 * sc, seed + 102, amp=0.2, color=RED, dash="%.0f %.0f" % (200 * sc * u, 9999)))
            if u > 0.95:
                top.append(_arrow(mid, c1, 6 * sc, seed + 103))
                top.append(_ic("question", mid[0], mid[1] - 60 * sc, 34 * sc, seed + 104))
    elif v == "relax":
        u = _ramp_in(t, 0.4, 1.4)
        spots = [_hl(g, 0, 34), g.at(160, -44), g.at(60, -40), g.at(220, -44)]
        for j, (px, py) in enumerate(spots):
            fall = _clamp(u * 1.6 - j * 0.15, 0, 1)
            top.append(_padlock(px + j * 6 * sc * fall, py - 26 * sc + fall * 60 * sc, sc * 1.5, seed + 80 + j, open_=min(1.0, fall * 3)))
        bx_, by_ = g.at(130, -230)
        top.append(_ic("battery", bx_, by_, 44 * sc, seed + 110))
        if t > 1.6:
            top.append(_ic("cross", bx_, by_, 30 * sc, seed + 111))
    elif v == "alive":
        r = random.Random(seed + 120)
        for j in range(7):
            px, py = g.at(r.uniform(40, 300), r.uniform(-20, 14))
            on = _ramp_in(t, 0.3 + j * 0.3, 0.2)
            pul = 0.6 + 0.4 * math.sin(t * 6 + j)
            if on > 0:
                o.append(_glow(px, py, 26 * sc * pul * on, 0.8))
                top.append(_c(px, py - 40 * sc - 10 * sc * pul, 3 * sc, GLOW, on))
    elif v == "heal":
        # a small cut on the forearm zipping shut by itself
        ax, ay = g.at(135, 38)
        u = _ramp_in(t, 0.3, 3.0)
        L = 70 * sc
        o.append(ink([(ax - L / 2, ay), (ax + L / 2, ay)], 4 * sc, seed + 130, amp=0.2, color="#c8453a"))
        n = 6
        for k in range(n):
            if k / n < u:
                xx = ax - L / 2 + L * (k + 0.5) / n
                o.append(ink([(xx - 4 * sc, ay - 7 * sc), (xx + 4 * sc, ay + 7 * sc)], 2.2 * sc, seed + 131 + k, amp=0.1, color=INK))
        o.append(_glow(ax, ay, 30 * sc, 0.5 + 0.2 * math.sin(t * 6)))
        top.append(_dna(ax, ay - 110 * sc, sc * 1.1, seed + 140, lit=1.0))
        top.append(ink([(ax, ay - 70 * sc), (ax, ay - 20 * sc)], 2 * sc, seed + 141, amp=0.2, dash="%.0f %.0f" % (5 * sc, 5 * sc)))
        cxk, cyk = g.at(0, -200)
        top.append(_clockface(cxk, cyk, 46 * sc, seed + 142, hours=12.0))
        top.append(_txt(cxk, cyk + 76 * sc, "12+ HOURS", 26 * sc))
    elif v in ("selfeat", "dissolve"):
        if v == "selfeat":
            fn = lambda x, y, s_: _cell(x, y, 110 * s_, seed + 150, t, selfeat=1.0)
        else:
            acid = _ramp_in(t, 0.2, 1.0)
            burst = _ramp_in(t, 1.3, 1.2)
            melt = _ramp_in(t, 2.4, 1.6)
            fn = lambda x, y, s_: _cell(x, y, 110 * s_, seed + 150, t, acid=acid, burst=burst, melt=melt)
        top.append(_bubble_on(g, 170, 0, seed + 151, fn))
    elif v in ("organs", "liver", "brain"):
        lx, ly = g.at(165, 6)
        bxx, byy = g.head
        lit_l = (1.0 if v == "brain" else _ramp_in(t, 0.3, 0.6)) if v in ("liver", "brain") else 0.0
        lit_b = _ramp_in(t, 0.3, 0.6) if v == "brain" else 0.0
        wob = 0.08 * math.sin(t * 5)
        o.append(_glow(lx, ly, 60 * sc, 0.5 * lit_l))
        o.append('<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (90 * g.sx, lx, ly, _liver_shape(lx, ly, sc * (0.9 + wob * lit_l), seed + 160, op=0.35 + 0.65 * max(lit_l, 0.3))))
        o.append(_glow(bxx, byy, 60 * sc, 0.5 * lit_b))
        o.append('<g opacity="%.2f">%s</g>' % (0.25 + 0.7 * lit_b, _brain_shape(bxx, byy, sc * 1.25, seed + 161)))
        # enzyme sacs and water drops gathering where they are most
        r = random.Random(seed + 162)
        for j in range(10):
            tx_, ty_ = (lx, ly) if j % 2 == 0 else (bxx, byy)
            u = _clamp(t / 1.6 - j * 0.05, 0, 1)
            sx0, sy0 = g.at(r.uniform(0, 300), r.uniform(-120, -60))
            px, py = sx0 + (tx_ - sx0) * ease(u), sy0 + (ty_ + r.uniform(-20, 20) * sc - sy0) * ease(u)
            if j % 3 == 0:
                top.append(blob([(px, py - 9 * sc), (px + 6 * sc, py + 2 * sc), (px, py + 7 * sc), (px - 6 * sc, py + 2 * sc)], seed + 170 + j, "#7fc4f0", 0.3, outline=INK, w=1.6 * sc))
            else:
                top.append(_c(px, py, 6 * sc, "#6fcf6a", 1.0, INK, 1.4 * sc))
        if lit_l > 0.5:
            top.append(_tag(lx, g.hip - 150 * sc, sc, "LIVER", seed + 180, size=26 * sc))
        if lit_b > 0.5:
            top.append(_tag(bxx, g.hip - 150 * sc, sc, "BRAIN", seed + 181, size=26 * sc))
    elif v in ("passengers", "outnumber"):
        r = random.Random(seed + 190)
        for j in range(26):
            u = (t * 0.12 + j / 26) % 1.0
            h = -20 + 330 * u
            px, py = g.at(h, r.uniform(-50, -36))
            top.append(_bacterium(px, py, 0.5 * sc, seed + 200 + j, t, rot=0))
        if v == "passengers":
            top.append(_tag(g.at(140)[0], g.hip - 210 * sc, sc, "38 TRILLION", seed + 230, size=40 * sc))
        else:
            # the balance: bacteria heavier than your own cells
            bxc, byc = g.at(140, -250)
            tilt = 12 * _ramp_in(t, 0.5, 0.8)
            a = math.radians(tilt)
            L = 150 * sc
            p1 = (bxc - math.cos(a) * L, byc + math.sin(a) * L * g.sx * (1 if g.sx > 0 else -1))
            p1 = (bxc - math.cos(a) * L, byc + math.sin(a) * L)
            p2 = (bxc + math.cos(a) * L, byc - math.sin(a) * L)
            top.append(ink([(bxc, byc), (bxc, byc + 120 * sc)], 5 * sc, seed + 231, amp=0.2))
            top.append(ink([p1, p2], 6 * sc, seed + 232, amp=0.2))
            for (px, py), lab, kind in ((p1, "BACTERIA", "b"), (p2, "YOUR CELLS", "c")):
                top.append(ink([(px - 50 * sc, py + 50 * sc), (px, py), (px + 50 * sc, py + 50 * sc)], 2.5 * sc, seed + 233, amp=0.2))
                top.append(_e(px, py + 54 * sc, 56 * sc, 10 * sc, "#e9e4d8", 1.0, INK, 2.5 * sc))
                for q in range(5):
                    qx = px - 32 * sc + q * 16 * sc
                    if kind == "b":
                        top.append(_bacterium(qx, py + 38 * sc - (q % 2) * 12 * sc, 0.45 * sc, seed + 240 + q, t, mouth=False))
                    else:
                        top.append(_c(qx, py + 40 * sc - (q % 2) * 10 * sc, 9 * sc, "#f6d9c6", 1.0, INK, 1.6 * sc))
                top.append(_txt(px, py + 100 * sc, lab, 22 * sc))
    elif v in ("fence", "fencedown"):
        dn = _ramp_in(t, 0.2, 0.8) if v == "fencedown" else 0.0
        fn = lambda x, y, s_: '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (x, y, s_ * 0.95, _gut(0, 0, 1, seed + 250, fence=1.0, down=dn, t=t, n=10))
        top.append(_bubble_on(g, 150, 0, seed + 251, fn))
    elif v == "spread":
        r = random.Random(seed + 260)
        gx0, gy0 = g.at(140, 0)
        o.append(_e(gx0, gy0, 50 * sc, 26 * sc, GUT, 0.8, INK, 2 * sc))
        u = _clamp(t / 3.0, 0, 1)
        for j in range(14):
            h = 140 + (r.uniform(-150, 160)) * ease(_clamp(u * 1.3 - j * 0.02, 0, 1))
            px, py = g.at(h, r.uniform(-30, 20))
            o.append(_bacterium(px, py, 0.45 * sc, seed + 270 + j, t, rot=r.uniform(-30, 30)))
    elif v == "liverbact":
        lx, ly = g.at(165, 4)
        o.append(_glow(lx, ly, 60 * sc, 0.4))
        o.append('<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (90 * g.sx, lx, ly, _liver_shape(lx, ly, sc * 1.0, seed + 160)))
        r = random.Random(seed + 280)
        u = _clamp(t / 2.0, 0, 1)
        gx0, gy0 = g.at(140, 0)
        for j in range(8):
            k = ease(_clamp(u * 1.4 - j * 0.06, 0, 1))
            tx_, ty_ = lx + r.uniform(-24, 24) * sc, ly + r.uniform(-30, 30) * sc
            top.append(_bacterium(gx0 + (tx_ - gx0) * k, gy0 + (ty_ - gy0) * k, 0.42 * sc, seed + 290 + j, t))
        cxk, cyk = g.at(40, -200)
        top.append(_clockface(cxk, cyk, 46 * sc, seed + 300, hours=8.0))
        top.append(_txt(cxk, cyk + 76 * sc, "20 HOURS", 28 * sc))
        top.append(_tag(lx, g.hip - 150 * sc, sc, "LIVER", seed + 301, size=26 * sc))
    elif v == "allorgans":
        organs = ((282, "brain"), (215, "heart"), (190, "lungs"), (165, "liver"), (135, "kidney"))
        for j, (h, nm) in enumerate(organs):
            px, py = g.at(h, -2)
            x2, y2 = px, g.hip - 170 * sc - (j % 2) * 70 * sc
            top.append(ink([(px, py), (x2, y2 + 30 * sc)], 2 * sc, seed + 310 + j, amp=0.3, opacity=0.5))
            if nm == "brain":
                top.append(_brain_shape(x2, y2, sc * 0.9, seed + 320))
            elif nm == "heart":
                top.append(_ic("heart", x2, y2, 26 * sc, seed + 321))
            elif nm == "liver":
                top.append(_liver_shape(x2, y2, sc * 0.6, seed + 322))
            elif nm == "lungs":
                top.append(blob(circle_pts(x2 - 12 * sc, y2, 12 * sc, 12, ry=22 * sc), seed + 323, "#f2a0a8", 0.4, outline=INK, w=2 * sc)
                           + blob(circle_pts(x2 + 12 * sc, y2, 12 * sc, 12, ry=22 * sc), seed + 324, "#f2a0a8", 0.4, outline=INK, w=2 * sc))
            else:
                top.append(blob(circle_pts(x2, y2, 14 * sc, 12, ry=20 * sc), seed + 325, "#b9544a", 0.4, outline=INK, w=2 * sc))
            on = _ramp_in(t, 0.3 + j * 0.4, 0.3)
            if on > 0:
                for q in range(3):
                    top.append(_c(x2 + (q - 1) * 12 * sc, y2 + (q % 2) * 10 * sc, 4.5 * sc * on, BACT, 1.0, INK, 1 * sc))
                top.append(_ic("tick", x2 + 30 * sc, y2 - 26 * sc, 14 * sc * on, seed + 330 + j))
        cxk, cyk = g.at(-20, -200)
        top.append(_clockface(cxk, cyk, 44 * sc, seed + 340, hours=10.0))
        top.append(_txt(cxk, cyk + 74 * sc, "58 HOURS", 28 * sc))
    elif v == "youeat":
        # a tiny look-alike (same spiky brown hair, same skin) eating you with a fork
        px, py = g.at(150, -58)
        m = 0.5 + 0.5 * math.sin(t * 9)
        s2 = sc * 0.9
        top.append(_bacterium(px - 40 * sc, py + 6 * sc, 0.5 * sc, seed + 350, t))
        top.append(ink([(px, py + 20 * s2), (px, py + 44 * s2)], 8 * s2, seed + 351, amp=0.2, color="#3f8f93"))
        top.append(blob(circle_pts(px, py, 22 * s2, 16), seed + 352, LIVE_SKIN, 0.4, outline=INK, w=2.6 * s2))
        for k in range(5):
            top.append(ink([(px - 14 * s2 + k * 7 * s2, py - 18 * s2), (px - 18 * s2 + k * 9 * s2, py - 32 * s2)], 3 * s2, seed + 353 + k, amp=0.2, color="#5a3b22"))
        top.append(_c(px - 7 * s2, py - 3 * s2, 2.4 * s2, INK) + _c(px + 7 * s2, py - 3 * s2, 2.4 * s2, INK))
        top.append(_e(px, py + 9 * s2, 7 * s2, (2 + 6 * m) * s2, INK))
        fx = px + 30 * s2
        top.append(ink([(fx, py + 30 * s2), (fx, py - 10 * s2)], 3 * s2, seed + 360, amp=0.2, color="#9aa0a8"))
        for k in range(3):
            top.append(ink([(fx - 5 * s2 + k * 5 * s2, py - 10 * s2), (fx - 5 * s2 + k * 5 * s2, py - 22 * s2)], 2 * s2, seed + 361 + k, amp=0.1, color="#9aa0a8"))
        for k in range(3):
            u = (t * 1.2 + k / 3) % 1
            top.append(_c(px + (10 + 30 * u) * s2 * (1 if k % 2 else -1), py + 20 * s2 - 30 * s2 * math.sin(u * 3.14), 3 * s2, SKIN["purple"], 1 - u))
        top.append(_arrow((px + 60 * sc, py - 90 * sc), (px + 14 * sc, py - 36 * sc), 4 * sc, seed + 370, col=INK))
        top.append(_txt(px + 80 * sc, py - 100 * sc, "YOU", 30 * sc, RED))
    if livor > 0:
        o.insert(0, _livor(g, seed, livor))
    A["pre"] = pre
    A["post"] = "".join(o) + post + "".join(top)
    return A


# ------------------------------------------------------------ outdoors
def _veins(g, seed, op=0.8):
    """Marbled veins over the head and the arms (a pattern like marble)."""
    sc = g.sc
    hx, hy = g.head
    r = random.Random(seed)
    o = []
    cid = "advein%d" % (abs(int(seed * 13 + hx)) % 10 ** 7)
    lines = []
    for k in range(6):
        y0 = hy + r.uniform(-40, 40) * sc
        pts = [(hx - 50 * sc + j * 20 * sc, y0 + r.uniform(-12, 12) * sc) for j in range(6)]
        lines.append(ink(pts, 2.4 * sc, seed + k, amp=0.8, color="#3f6a3a", opacity=op))
    o.append('<clipPath id="%s"><circle cx="%.1f" cy="%.1f" r="%.1f"/></clipPath><g clip-path="url(#%s)">%s</g>' % (cid, hx, hy, 46 * sc, cid, "".join(lines)))
    for k in range(5):
        h = r.uniform(40, 240)
        a, b = g.at(h, r.uniform(-30, 30)), g.at(h + 25, r.uniform(-30, 30))
        o.append(ink([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 6 * sc), b], 2.2 * sc, seed + 20 + k, amp=0.8, color="#3f6a3a", opacity=op * 0.8))
    return "".join(o)


GASES = (("METHANE", "#c9d98a"), ("HYDROGEN SULFIDE", "#e6d77a"), ("PUTRESCINE", "#b9d27a"), ("CADAVERINE", "#a9c98a"))


def _ground_action(A, v, t, base, sc, DW, DH, gy, cx, seed, sx):
    snow = v == "snow"
    g = _lie(A, base, sc, gy, cx, sx, gy + 2 * sc, lift=24, DW=DW, DH=DH)
    hx, hy = g.head
    o, top = [], []
    pre = []
    swollen = v in ("swell", "green", "marble", "smell", "flies", "flytime", "eggs", "hatch", "maggots", "gasout")
    sw = 1.0
    skin = _mixc(SKIN["purple"], SKIN["grey"], 0.25)
    if v == "swell":
        sw = 1.0 + 0.4 * _ramp_in(t, 0.2, 2.4)
    elif swollen:
        sw = 1.4
    if v == "gasout":
        sw = 1.4 - 0.35 * _ramp_in(t, 0.3, 2.0)
    if v == "collapse":
        sw = 1.4 - 0.5 * _ramp_in(t, 0.3, 2.4)
    if v in ("soak", "calendar"):
        sw = 0.9
    if v == "green":
        skin = _mixc(skin, SKIN["green"], _ramp_in(t, 0.2, 1.4))
    elif v in ("marble", "smell", "flies", "flytime", "eggs", "hatch", "maggots", "gasout"):
        skin = SKIN["marble"]
    elif v in ("collapse", "soak", "calendar"):
        skin = _mixc(SKIN["marble"], "#8d7d70", _ramp_in(t, 0.2, 2.0) if v == "collapse" else 1.0)
    elif snow:
        skin = SKIN["pale"]
    A["skin"] = skin
    if sw != 1.0:
        A["scale"] = (1.0 + (sw - 1) * 0.15, sw)
    if v == "gone":
        A["alpha"] = 0.22
        A["skin"] = "#b9ad9e"
    if v == "marble":
        u = _ramp_in(t, 0.2, 1.2)
        A["skin"] = _mixc(SKIN["green"], SKIN["marble"], u)
        o.append(_veins(g, seed + 10, op=0.85 * u))
    elif v in ("smell", "flies", "flytime", "eggs", "hatch", "maggots"):
        o.append(_veins(g, seed + 10, op=0.85))
    # the ground round the body
    if snow:
        o.append(_grass_row(g.x(-30), g.x(320), g.gy + 4 * sc, sc, seed, "#ffffff", h=10))
    else:
        o.append(_ground_bits(g, seed, dry=0.3 if v in ("hot", "gone") else 0.0))
    # ---- what the line is about
    if v == "hot":
        sx_, sy_ = DW * 0.8, DH * 0.2
        pul = 1 + 0.06 * math.sin(t * 4)
        top.append(_c(sx_, sy_, 150 * sc * pul, "#ffd23f", 0.25) + _ic("sunicon", sx_, sy_, 90 * sc * pul, seed + 20))
        for k in range(5):
            x0 = g.x(-20 + k * 70)
            pts = [(x0 + 8 * sc * math.sin(j * 1.3 + t * 5 + k), g.hip - 60 * sc - j * 22 * sc) for j in range(6)]
            top.append(ink(pts, 3 * sc, seed + 30 + k, amp=0.3, color="#f0a040", opacity=0.6))
        top.append(_thermo(g.x(330) + sx * 60 * sc, g.gy - 20 * sc, 190 * sc, sc, seed + 40, fill=0.9))
    elif v == "feast":
        def fn(x, y, s_):
            c = _gut(0, 0, 1, seed + 50, t=t, n=14)
            b = []
            for k in range(6):
                u = (t * 0.5 + k / 6) % 1.0
                b.append(_c(x + (k - 2.5) * 34 * s_, y + 80 * s_ - u * 170 * s_, (7 + 6 * u) * s_, "#e8f3c0", 0.9 * (1 - u * 0.6), INK, 1.6 * s_))
            return '<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (x, y, s_ * 0.95, c) + "".join(b)
        top.append(_bubble_on(g, 150, 0, seed + 51, fn, lift=230))
    elif v in ("methane", "h2s", "putrescine", "cadaverine"):
        n = ("methane", "h2s", "putrescine", "cadaverine").index(v) + 1
        for j in range(n):
            nm, col = GASES[j]
            u = _ramp_in(t, 0.0 if j == n - 1 else -5, 0.8)
            bx_ = g.x((-40, 250, -40, 250)[j])
            by_ = g.hip - (190 + 60 * u + (j // 2) * 170) * sc
            s2 = sc * (1.35 if len(nm) < 11 else 1.75)
            top.append(_cloud(bx_, by_, s2, seed + 60 + j, col, 0.95))
            top.append(_txt(bx_, by_ + 8 * sc, nm, 20 * sc if len(nm) > 10 else 24 * sc))
            src = g.at(((-40, 250, -40, 250)[j] + 118) * 0.6 + 40, -10)
            for k in range(3):
                q = (t * 0.7 + k / 3) % 1
                top.append(_c(src[0] + (bx_ - src[0]) * q, src[1] + (by_ + 40 * sc - src[1]) * q, 5 * sc, col, 1 - q, INK, 1 * sc))
    elif v == "swell":
        for k in range(3):
            px, py = g.at(60 + k * 90, -50)
            top.append(_arrow((px, py), (px, py - 34 * sc - 10 * sc * math.sin(t * 5)), 4 * sc, seed + 70 + k, col=INK))
    elif v == "smell":
        for k in range(3):
            px, py = g.at(40 + k * 110, -60)
            top.append(_stink(px, py, sc, seed + 80 + k * 5, t, n=2, far=1.0))
    elif v in ("flies", "flytime"):
        arrive = _clamp(t / 1.8, 0, 1) if v == "flies" else 1.0
        cx0, cy0 = g.at(150, -90)
        top.append(_flies(cx0, cy0, 170 * sc, 70 * sc, 9, sc, seed + 90, t, arrive))
        if v == "flytime":
            px, py = g.at(-80, -230)
            top.append(_ic("stopwatch", px, py, 56 * sc, seed + 100))
            a = _clamp(t / 3, 0, 1) * 1.2
            top.append(ink([(px, py + 8 * sc), (px + math.sin(a) * 34 * sc, py + 8 * sc - math.cos(a) * 34 * sc)], 3.5 * sc, seed + 101, amp=0.2, color=RED))
            top.append(_txt(px, py + 92 * sc, "MINUTES", 28 * sc))
    elif v in ("eggs", "hatch", "maggots"):
        def fn(x, y, s_):
            b = [rect(x - 160 * s_, y + 40 * s_, x + 160 * s_, y + 160 * s_, seed + 110, SKIN["marble"], "none", 0, 0.3)]
            r = random.Random(seed + 111)
            if v == "eggs":
                n = int(60 * _clamp(t / 3.0, 0.05, 1))
                for k in range(n):
                    b.append(_egg(x - 20 * s_ + r.uniform(-40, 40) * s_, y + 34 * s_ + r.uniform(-14, 10) * s_ - (k / 60) * 20 * s_, 2.4 * s_, seed + 120 + k))
                b.append(_fly(x + 40 * s_, y + 10 * s_, 3.2 * s_, seed + 112, t))
                b.append(_txt(x, y - 70 * s_, "%d EGGS" % int(250 * _clamp(t / 3.0, 0.05, 1)), 40 * s_))
            elif v == "hatch":
                u = _clamp(t / 2.5, 0, 1)
                for k in range(18):
                    ex, ey = x - 90 * s_ + (k % 6) * 36 * s_, y + 10 * s_ + (k // 6) * 30 * s_
                    if k / 18 < u:
                        b.append(_maggot(ex, ey, 1.6 * s_, seed + 130 + k, t, rot=r.uniform(-30, 30)))
                    else:
                        b.append(_egg(ex, ey, 3.2 * s_, seed + 150 + k))
                b.append(_clockface(x + 100 * s_, y - 80 * s_, 34 * s_, seed + 160, hours=12.0))
                b.append(_txt(x - 30 * s_, y - 70 * s_, "1 DAY", 36 * s_))
            else:
                b.append(_c(x, y + 20 * s_, 110 * s_, "#ff7a3a", 0.25 + 0.08 * math.sin(t * 4)))
                for k in range(30):
                    b.append(_maggot(x + r.uniform(-100, 100) * s_, y + r.uniform(-20, 70) * s_, 1.3 * s_, seed + 170 + k, t, rot=r.uniform(-50, 50)))
                b.append(_thermo(x - 118 * s_, y + 40 * s_, 110 * s_, 0.9 * s_, seed + 210, fill=0.35, col=BLUE))
                b.append(_txt(x - 118 * s_, y + 70 * s_, "AIR", 22 * s_))
                b.append(_thermo(x + 118 * s_, y + 40 * s_, 110 * s_, 0.9 * s_, seed + 211, fill=0.9, col=RED))
                b.append(_txt(x + 30 * s_, y - 90 * s_, "+10°", 44 * s_, RED))
            return "".join(b)
        top.append(_bubble_on(g, 120, -20, seed + 220, fn, R=170, lift=250))
    elif v == "gasout":
        for k in range(3):
            px, py = g.at(60 + k * 100, -60)
            u = (t * 0.6 + k / 3) % 1
            top.append(_cloud(px, py - u * 200 * sc, sc * (0.5 + 0.5 * u), seed + 230 + k, "#c9d98a", 0.8 * (1 - u)))
            top.append(_streaks(px, py - 20 * sc, 2, 30 * sc, seed + 240 + k, 1, t, 10 * sc, op=0.5))
    elif v == "soak":
        u = _ramp_in(t, 0.4, 3.0)
        pre.append(_e(g.at(140)[0], g.gy + 14 * sc, (120 + 150 * u) * sc, (10 + 24 * u) * sc, "#4b3322", 0.75))
        for k in range(6):
            q = (t * 0.7 + k / 6) % 1
            px = g.at(20 + k * 50)[0]
            top.append(blob([(px, g.gy + (4 + 30 * q) * sc), (px + 5 * sc, g.gy + (14 + 30 * q) * sc), (px, g.gy + (20 + 30 * q) * sc), (px - 5 * sc, g.gy + (14 + 30 * q) * sc)], seed + 250 + k, "#6b4a33", 0.2, opacity=1 - q))
    elif v == "calendar":
        pre.append(_e(g.at(140)[0], g.gy + 14 * sc, 270 * sc, 34 * sc, "#4b3322", 0.6))
        px, py = g.at(-40, -250)
        day = 1 + int(15 * _clamp(t / 3.0, 0, 1))
        top.append(_calendar(px, py, sc * 1.3, seed + 260, "%d" % day, "DAY"))
        tx_ = g.x(330) + sx * 50 * sc
        top.append(_thermo(tx_, g.gy - 20 * sc, 200 * sc, sc, seed + 261, fill=0.7))
        top.append(_tag(tx_, g.gy - 250 * sc, sc, "25°", seed + 262, size=34 * sc))
    elif v == "gone":
        sx_, sy_ = DW * 0.8, DH * 0.2
        top.append(_c(sx_, sy_, 150 * sc, "#ffd23f", 0.25) + _ic("sunicon", sx_, sy_, 90 * sc, seed + 20))
        cx0, cy0 = g.at(150, -60)
        top.append(_flies(cx0, cy0, 150 * sc, 50 * sc, 3, sc, seed + 90, t, 1.0))
        o.append(ink([g.at(-10, 0), g.at(300, 0)], 2 * sc, seed + 270, amp=1.2, color=INK, opacity=0.25, dash="%.0f %.0f" % (8 * sc, 8 * sc)))
    elif snow:
        r = random.Random(seed + 280)
        for k in range(28):
            u = (t * 0.25 + r.random()) % 1.0
            top.append(_c(r.uniform(0, DW) + 20 * sc * math.sin(t + k), u * DH, r.uniform(3, 6) * sc, "#ffffff", 0.9))
        for k in range(4):
            px, py = g.at(20 + k * 80, -36)
            o.append(_e(px, py, 30 * sc, 8 * sc, "#ffffff", 0.95, INK, 1.5 * sc))
        wk = 1 + int(3 * _clamp(t / 3.0, 0, 1))
        px, py = g.at(-60, -240)
        top.append(_calendar(px, py, sc * 1.3, seed + 290, "%d" % wk, "WEEK"))
        top.append(_ic("snowflake", g.at(300, -240)[0], g.at(300, -240)[1], 40 * sc, seed + 291))
    A["pre"] = "".join(pre)
    A["post"] = "".join(o) + "".join(top)
    return A


# ------------------------------------------------------------ the soil
ELEMENTS = (("N", "NITROGEN 32 g/kg", "#5b8fd1"), ("P", "PHOSPHORUS", "#e08a3a"), ("K", "POTASSIUM", "#9b6fd0"), ("Mg", "MAGNESIUM", "#3aa56a"))


def _soil_action(A, v, t, base, sc, DW, DH, gy, cx, seed, sx):
    S = gy - SOIL_RAISE * sc                   # the surface in the cutaway
    A["dx"] = DW * 0.5 - cx                    # the cutaway is centred on the body
    cx = DW * 0.5
    buried = v in ("hook", "coffin")
    if buried:
        g = _lie(A, base, sc, gy, cx, sx, S + 150 * sc, lift=18, DW=DW, DH=DH)
    else:
        g = _lie(A, base, sc, gy, cx, sx, S + 2 * sc, lift=22, DW=DW, DH=DH)
    patch = (g.x(-60), g.x(340))
    patch = (min(patch), max(patch))
    wither = _ramp_in(t, 0.3, 1.6) if v == "kill" else 0.0
    flowers = 0.0
    if v == "hook":
        flowers = 1.0
    elif v == "feed":
        flowers = _ramp_in(t, 0.2, 1.8)
    pc = GRASS_V if v in ("hook", "feed") else GRASS
    if v == "kill":
        pc = GRASS_V
    pre = [_soilband(DW, DH, S, sc, seed, patch=patch, patch_col=pc, flowers=flowers, wither=wither)]
    o, top = [], []
    if v == "hook":
        A["skin"] = SKIN["grey"]
        top.append(_calendar(DW * 0.84, S - 150 * sc, sc * 1.4, seed + 10, "30", "DAY"))
        for k in range(4):
            x0 = patch[0] + (patch[1] - patch[0]) * (k + 0.5) / 4
            top.append(_glow(x0, S - 20 * sc, 40 * sc, 0.25 + 0.1 * math.sin(t * 3 + k)))
    elif v == "coffin":
        # the coffin round the body, lid off in the cutaway; looking like yourself
        x0, x1 = g.x(-40), g.x(330)
        x0, x1 = min(x0, x1), max(x0, x1)
        pre.append(rect(x0, g.hip - 56 * sc, x1, g.top + 26 * sc, seed + 20, WOOD_D, INK, 4 * sc, 0.6))
        pre.append(rect(x0 + 12 * sc, g.hip - 44 * sc, x1 - 12 * sc, g.top + 14 * sc, seed + 21, "#e9d7c0", INK, 2.5 * sc, 0.4))
        pre.append(rect(x0 - 10 * sc, g.hip - 76 * sc, x1 + 10 * sc, g.hip - 58 * sc, seed + 22, WOOD, INK, 3.5 * sc, 0.4))
        # the headstone and flowers up top
        hs = DW * 0.16
        pre.append(blob([(hs - 50 * sc, S), (hs - 50 * sc, S - 120 * sc), (hs, S - 150 * sc), (hs + 50 * sc, S - 120 * sc), (hs + 50 * sc, S)], seed + 23, "#b8b8b0", 0.6, outline=INK, w=4 * sc))
        fx = (x0 + x1) / 2
        for k in range(5):
            pre.append(_sprout(fx - 30 * sc + k * 15 * sc, S - 2 * sc, sc * 1.3, seed + 30 + k, 1.0, flower=("#ff6f91", "#ffd23f", "#ffffff")[k % 3]))
        # embalmed: a little bottle with a cross beside
        bx_, by_ = x1 + 70 * sc, g.hip - 30 * sc
        top.append(rect(bx_ - 16 * sc, by_ - 30 * sc, bx_ + 16 * sc, by_ + 30 * sc, seed + 40, "#bfe3f7", INK, 3 * sc, 0.4))
        top.append(rect(bx_ - 8 * sc, by_ - 44 * sc, bx_ + 8 * sc, by_ - 30 * sc, seed + 41, "#8f98a3", INK, 2.5 * sc, 0.3))
        top.append(_txt(bx_, by_ + 60 * sc, "EMBALMED", 20 * sc))
        A["face"] = dict(eyes="closed", mouth="flat", brow=0)
    else:
        # the body is mostly gone: only its outline on the surface
        A["alpha"] = 0.18
        A["skin"] = "#b9ad9e"
        o.append(ink([g.at(-10, 0), g.at(300, 0)], 2 * sc, seed + 50, amp=1.2, color=INK, opacity=0.25, dash="%.0f %.0f" % (8 * sc, 8 * sc)))
        r = random.Random(seed + 60)
        if v == "under":
            for k in range(18):
                q = (t * 0.45 + k / 18) % 1.0
                px = g.at(r.uniform(0, 300))[0]
                top.append(_c(px, S + 10 * sc + q * (DH - S) * 0.9, 12 * sc, GLOW, 0.95 * (1 - q * 0.7), INK, 2 * sc))
            for k in range(3):
                x0 = g.at(40 + k * 100)[0]
                top.append(_arrow((x0, S + 30 * sc), (x0, S + 150 * sc), 6 * sc, seed + 61 + k, col="#e0a03a"))
        elif v in ("n", "p", "k", "mg"):
            n = ("n", "p", "k", "mg").index(v) + 1
            for j in range(n):
                sym, lab, col = ELEMENTS[j]
                for k in range(4):
                    q = (t * 0.35 + k / 4 + j * 0.13) % 1.0
                    px = patch[0] + (patch[1] - patch[0]) * (0.15 + 0.23 * j) + 20 * sc * math.sin(k * 2.1)
                    py = S + 10 * sc + q * (DH - S) * 0.85
                    top.append(_c(px, py, 16 * sc, col, 0.95 * (1 - q * 0.4), INK, 2 * sc))
                    top.append(_txt(px, py + 6 * sc, sym, 18 * sc, "#ffffff"))
                lx = DW * (0.06 if j % 2 == 0 else 0.30) + (DW * 0.62 if j >= 2 else 0)
                ly = S - 240 * sc + (j % 2) * 0
                top.append(_tag(DW * 0.18 + j * DW * 0.215, S - 250 * sc, sc, lab, seed + 70 + j, col="#fffdf6", size=24 * sc))
        elif v in ("kill", "feed"):
            # the soil under the body flooded dark; roots below the patch
            pre.append(_e((patch[0] + patch[1]) / 2, S + 60 * sc, (patch[1] - patch[0]) * 0.55, 60 * sc, "#3f2a1c", 0.7))
            if v == "feed":
                gr = _ramp_in(t, 0.2, 1.8)
                for k in range(8):
                    x0 = patch[0] + (patch[1] - patch[0]) * (k + 0.5) / 8
                    top.append(ink([(x0, S), (x0 + 10 * sc * math.sin(k), S + 40 * sc * gr), (x0 - 6 * sc, S + 80 * sc * gr)], 2.4 * sc, seed + 80 + k, amp=0.5, color="#e9d7a0"))
                top.append(_arrow(((patch[0] + patch[1]) / 2, S + 90 * sc), ((patch[0] + patch[1]) / 2, S + 20 * sc), 6 * sc, seed + 90, col=GRASS_V))
            else:
                top.append(_ic("cross", (patch[0] + patch[1]) / 2, S - 110 * sc, 34 * sc * wither, seed + 91))
    A["pre"] = "".join(pre)
    A["post"] = "".join(o) + "".join(top)
    return A


# ------------------------------------------------------------ you, standing
def _dots_in_body(cx, gy, sc, sx, n, seed):
    """n points spread through a standing figure's silhouette."""
    r = random.Random(seed)
    pts = []
    for k in range(n):
        z = r.random()
        if z < 0.25:
            a, d = r.uniform(0, 6.28), 46 * math.sqrt(r.random())
            pts.append((cx + math.cos(a) * d * sc, gy - 282 * sc + math.sin(a) * d * sc))
        elif z < 0.7:
            pts.append((cx + r.uniform(-34, 34) * sc, gy - r.uniform(118, 226) * sc))
        elif z < 0.85:
            side = r.choice((-1, 1))
            pts.append((cx + side * r.uniform(34, 50) * sc, gy - r.uniform(120, 220) * sc))
        else:
            side = r.choice((-1, 1))
            pts.append((cx + side * r.uniform(6, 24) * sc, gy - r.uniform(4, 116) * sc))
    return pts


def _you_action(A, v, t, base, sc, DW, DH, gy, cx, seed, sx):
    p = pose(la=10, le=12, ra=10, re=12, ll=3, rl=-3, lean=0, head=0)
    A["pose"] = mix_pose(base, p, 1.0)
    A["breath"] = 0.5
    A["face"] = dict(eyes="open", mouth="flat", brow=2, gaze=(0, 0))
    pts = _dots_in_body(cx, gy, sc, sx, 90, seed)
    o = []
    if v == "onething":
        u = _ramp_in(t, 0.8, 1.4)
        A["alpha"] = 1.0 - 0.6 * u
        for j, (px, py) in enumerate(pts):
            if j / len(pts) < u:
                o.append(_c(px, py, 5 * sc, "#f07a6a" if j % 3 else BACT, 1.0, INK, 1 * sc))
        if u > 0.9:
            o.append(_ic("question", cx + 150 * sc, gy - 380 * sc, 34 * sc, seed + 5))
    elif v == "trillions":
        A["alpha"] = 0.35
        for j, (px, py) in enumerate(pts):
            j2 = pts[(j + 1) % len(pts)]
            if math.hypot(j2[0] - px, j2[1] - py) < 60 * sc:
                o.append(ink([(px, py), j2], 1.5 * sc, seed + j, amp=0.2, color=INK, opacity=0.35))
        for j, (px, py) in enumerate(pts):
            wig = 1.5 * sc * math.sin(t * 5 + j)
            if j % 3:
                o.append(_c(px + wig, py, 6 * sc, "#f07a6a", 1.0, INK, 1 * sc))
            else:
                o.append(_bacterium(px + wig, py, 0.3 * sc, seed + j, t, mouth=False))
        yrs = 10 + int(70 * _clamp(t / 3.5, 0, 1))
        o.append(_tag(cx + 220 * sc, gy - 420 * sc, sc, "%d YEARS" % yrs, seed + 7, size=34 * sc))
        o.append(_tag(cx - 230 * sc, gy - 300 * sc, sc, "CELLS", seed + 8, col="#ffd9d0", size=26 * sc))
        o.append(_tag(cx - 230 * sc, gy - 230 * sc, sc, "BACTERIA", seed + 9, col="#d9f2c9", size=26 * sc))
    elif v == "letgo":
        u = _ramp_in(t, 0.5, 2.5)
        A["alpha"] = 0.35 * (1 - u)
        r = random.Random(seed + 3)
        for j, (px, py) in enumerate(pts):
            a = r.uniform(0, 6.28)
            d = u * r.uniform(80, 420) * sc
            if j % 3:
                o.append(_c(px + math.cos(a) * d, py + math.sin(a) * d * 0.6, 6 * sc, "#f07a6a", 1 - 0.5 * u, INK, 1 * sc))
            else:
                o.append(_bacterium(px + math.cos(a) * d, py + math.sin(a) * d * 0.6, 0.3 * sc, seed + j, t, mouth=False))
    else:
        # you_soil / you_insects / you_grass / you_air: where the dots of you end up
        A["alpha"] = 0.0
        A["shadow"] = False
        stages = ("soil", "insects", "grass", "air")
        n = stages.index(v) + 1
        spots = [(cx - 330 * sc, gy + 30 * sc), (cx - 110 * sc, gy - 30 * sc), (cx + 110 * sc, gy - 40 * sc), (cx + 330 * sc, gy - 470 * sc)]
        # the targets themselves
        o.append(_e(spots[0][0], spots[0][1], 120 * sc, 30 * sc, SOIL, 0.9, INK, 3 * sc))
        if n >= 2:
            bx_, by_ = spots[1]
            o.append(_e(bx_, by_, 34 * sc, 22 * sc, "#3b4a5c", 1.0, INK, 2.5 * sc) + _c(bx_ + 32 * sc, by_ - 4 * sc, 12 * sc, "#3b4a5c", 1.0, INK, 2 * sc)
                     + "".join(ink([(bx_ - 20 * sc + k * 20 * sc, by_ + 16 * sc), (bx_ - 28 * sc + k * 20 * sc, by_ + 32 * sc)], 2.5 * sc, seed + 40 + k, amp=0.2) for k in range(3)))
        if n >= 3:
            for k in range(7):
                o.append(_sprout(spots[2][0] - 60 * sc + k * 20 * sc, gy, sc * 1.6, seed + 50 + k, 1.0))
        if n >= 4:
            o.append(_cloud(spots[3][0], spots[3][1], sc * 1.6, seed + 60, "#ffffff", 0.95))
        labs = ("SOIL", "INSECTS", "GRASS", "AIR")
        for j in range(n):
            lx, ly = spots[j]
            o.append(_tag(lx, ly - (70 if j != 3 else 90) * sc - (80 * sc if j in (1, 2) else 0), sc, labs[j], seed + 70 + j, size=28 * sc))
        r = random.Random(seed + 5)
        for j in range(40):
            tgt = spots[j % n]
            q = (t * 0.4 + r.random()) % 1.0
            sx0, sy0 = cx + r.uniform(-40, 40) * sc, gy - r.uniform(40, 300) * sc
            px = sx0 + (tgt[0] - sx0) * q + r.uniform(-20, 20) * sc
            py = sy0 + (tgt[1] - sy0) * q
            o.append(_c(px, py, 5 * sc, "#f07a6a" if j % 3 else BACT, 1 - q * 0.7, INK, 1 * sc))
    A["post"] = "".join(o)
    return A


# ================================================================ staff
def _place(A, cx, sc, DW, x_to):
    """Walk (instantly) to x_to; returns where the feet are now."""
    x_to = max(90 * sc, min(DW - 90 * sc, x_to))
    A["dx"] = x_to - cx
    return x_to


def _near(A, cx, sc, DW, partner_x, gap=330):
    """Stand beside the body lying at partner_x (on the side we are on), facing it."""
    if partner_x is None:
        return _place(A, cx, sc, DW, cx), 1
    side = 1 if cx >= partner_x else -1
    X = _place(A, cx, sc, DW, partner_x + side * gap * sc)
    f = -1 if partner_x < X else 1
    A["flip"] = f < 0
    return X, f


def _board_spot(A, cx, sc, DW, DH, gy):
    """Stand on the right, facing a board on the left. Returns (X, f, board box, unit)."""
    X = _place(A, cx, sc, DW, DW * 0.8)
    A["flip"] = True
    x0, x1 = DW * 0.06, DW * 0.64
    y0, y1 = DH * 0.08, gy - 70 * sc
    return X, -1, (x0, y0, x1, y1), (x1 - x0) / 1000.0


def _board(box, u, seed, title=None):
    x0, y0, x1, y1 = box
    o = [ink([(x0 + 80 * u, y1), (x0 + 60 * u, y1 + 70 * u * 1.0 + 60)], 8 * u, seed, amp=0.3, color=WOOD_D),
         ink([(x1 - 80 * u, y1), (x1 - 60 * u, y1 + 70 * u * 1.0 + 60)], 8 * u, seed + 1, amp=0.3, color=WOOD_D),
         rect(x0 - 8 * u, y0 - 8 * u, x1 + 8 * u, y1 + 8 * u, seed + 2, WOOD, INK, 4 * u, 0.5),
         rect(x0, y0, x1, y1, seed + 3, BOARD, INK, 3 * u, 0.5)]
    if title:
        o.append(_txt((x0 + x1) / 2, y0 + 62 * u, title, 46 * u))
        o.append(ink([((x0 + x1) / 2 - len(title) * 12 * u, y0 + 76 * u), ((x0 + x1) / 2 + len(title) * 12 * u, y0 + 76 * u)], 4 * u, seed + 4, amp=0.6, color=RED))
    return "".join(o)


def _point_pose(A, base, t, lean=0.0, high=True):
    ph = math.sin(t * 1.6)
    p = pose(la=8, le=10, ll=3, rl=-3, lean=lean, head=-4 if high else 4)
    reach(p, 1, 128, (-300 if high else -250) + 10 * ph, lean=lean)
    A["pose"] = mix_pose(base, p, 1.0)
    A["face"] = dict(eyes="open", mouth="o" if (t % 1.4) < 0.7 else "flat", brow=4, gaze=(-3, -2))


def _head_xy(X, gy, sc, f, lean=0.0):
    a = math.radians(lean)
    return (X + f * math.sin(a) * 164 * sc, gy - (118 + math.cos(a) * 164) * sc)


def _hand_xy(X, gy, sc, f, lx, ly):
    return (X + f * lx * sc, gy + ly * sc)


def _clipboard(x, y, s, seed, ticks=0, write=0.0, t=0.0):
    o = [rect(x - 34 * s, y - 44 * s, x + 34 * s, y + 44 * s, seed, WOOD, INK, 3 * s, 0.4),
         rect(x - 28 * s, y - 36 * s, x + 28 * s, y + 38 * s, seed + 1, "#ffffff", INK, 2 * s, 0.3),
         rect(x - 12 * s, y - 50 * s, x + 12 * s, y - 40 * s, seed + 2, STEEL_D, INK, 2 * s, 0.3)]
    for k in range(5):
        yy = y - 22 * s + k * 13 * s
        o.append(ink([(x - 20 * s, yy), (x + (8 if k < ticks else 18) * s, yy)], 2 * s, seed + 3 + k, amp=0.3, color="#8a8a96"))
        if k < ticks:
            o.append(ink([(x + 12 * s, yy), (x + 16 * s, yy + 4 * s), (x + 24 * s, yy - 6 * s)], 2.6 * s, seed + 10 + k, amp=0.1, color="#3aa56a"))
    if write > 0:
        px = x - 16 * s + 30 * s * ((t * 1.3) % 1.0)
        o.append(ink([(px, y + 10 * s), (px + 18 * s, y - 20 * s)], 3.5 * s, seed + 20, amp=0.1, color="#3f63b8"))
    return "".join(o)


def _hand_row(x0, x1, y, u, seed, t, grip=1.0, sparks=0.0, shake=0.0, loose=0.0):
    """Tiny hands along a rope: grip 1 = closed fists pulling, 0 = open."""
    o = []
    n = 7
    for k in range(n):
        x = x0 + (x1 - x0) * (k + 0.5) / n
        pull = 6 * u * math.sin(t * 5 + k) * grip
        jit = shake * 3 * u * math.sin(t * 40 + k * 3)
        hx, hy = x + pull + jit, y + 26 * u + loose * 40 * u
        o.append(ink([(hx, hy + 30 * u), (hx, hy + 6 * u)], 7 * u, seed + k, amp=0.2, color="#d9b48c"))
        if grip > 0.5:
            o.append(blob(circle_pts(hx, hy - 4 * u, 11 * u, 10), seed + 20 + k, "#e9c29a", 0.4, outline=INK, w=2.2 * u))
        else:
            for q in range(4):
                a = -2.4 + q * 0.5
                o.append(ink([(hx, hy), (hx + math.cos(a) * 18 * u, hy + math.sin(a) * 18 * u)], 4 * u, seed + 30 + k * 4 + q, amp=0.2, color="#e9c29a"))
            o.append(blob(circle_pts(hx, hy + 2 * u, 9 * u, 10), seed + 60 + k, "#e9c29a", 0.4, outline=INK, w=2 * u))
        if sparks > 0:
            ph = (t * 1.2 + k / n) % 1.0
            if ph < 0.5:
                o.append(blob([(hx - 6 * u, hy - 40 * u), (hx + 4 * u, hy - 40 * u), (hx - 2 * u, hy - 26 * u), (hx + 8 * u, hy - 26 * u), (hx - 8 * u, hy - 6 * u), (hx - 2 * u, hy - 22 * u), (hx - 10 * u, hy - 22 * u)],
                              seed + 80 + k, GOLD, 0.2, outline=INK, w=1.6 * u, sharp=True))
        if shake > 0:
            o.append(ink([(hx - 16 * u, hy - 14 * u), (hx - 22 * u, hy - 20 * u)], 2 * u, seed + 90 + k, amp=0.1, color=RED))
            o.append(ink([(hx + 16 * u, hy - 14 * u), (hx + 22 * u, hy - 20 * u)], 2 * u, seed + 95 + k, amp=0.1, color=RED))
    return "".join(o)


def _battery(x, y, u, seed, level):
    col = "#3aa56a" if level > 0.5 else ("#e0a03a" if level > 0.2 else RED)
    return (rect(x - 50 * u, y - 26 * u, x + 50 * u, y + 26 * u, seed, "#fbfbf8", INK, 3.5 * u, 0.4)
            + rect(x + 50 * u, y - 10 * u, x + 60 * u, y + 10 * u, seed + 1, INK, INK, 2 * u, 0.2)
            + (rect(x - 44 * u, y - 20 * u, x - 44 * u + 88 * u * _clamp(level, 0.02, 1), y + 20 * u, seed + 2, col, "none", 0, 0.2)))


def _staff_action(A, v, t, base, sc, DW, DH, gy, cx, seed, sx, partner_x):
    o, pre = [], []
    k1 = 1.0
    if v in ("writetime", "tickorgans"):
        X, f = _near(A, cx, sc, DW, partner_x, gap=470)
        p = pose(la=8, le=10, ll=3, rl=-3, lean=4, head=-10 if v == "writetime" else 8)
        reach(p, 1, 60, -210)
        reach(p, -1, 40, -190)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="open", mouth="flat", brow=0, gaze=(2, -4) if v == "writetime" else (3, 5))
        hx, hy = _hand_xy(X, gy, sc, f, 55, -205)
        ticks = 1 + int(_clamp(t / 0.8, 0, 4)) if v == "tickorgans" else 0
        o.append(_clipboard(hx, hy, sc * 1.1, seed + 1, ticks=ticks, write=1.0, t=t))
        if v == "writetime":
            ck = (X + f * 70 * sc, gy - 470 * sc)
            o.append(_clockface(ck[0], ck[1], 50 * sc, seed + 2, hours=3.3))
            o.append(ink([(ck[0] - f * 40 * sc, ck[1] + 60 * sc), _head_xy(X, gy, sc, f)], 2 * sc, seed + 3, amp=0.2, opacity=0.35, dash="%.0f %.0f" % (5 * sc, 7 * sc)))
    elif v in ("mourn", "mournfar"):
        X, f = _near(A, cx, sc, DW, partner_x, gap=360 if v == "mourn" else 560)
        p = pose(la=20, le=70, ra=20, re=70, ll=3, rl=-3, lean=8, head=18)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="closed", mouth="wavy", brow=10)
        hx, hy = _head_xy(X, gy, sc, f, 8)
        u = (t * 0.7) % 1
        o.append(blob([(hx + f * 14 * sc, hy + (6 + 40 * u) * sc), (hx + f * 18 * sc, hy + (14 + 40 * u) * sc), (hx + f * 10 * sc, hy + (14 + 40 * u) * sc)], seed + 5, "#7fc4f0", 0.2, opacity=1 - u))
    elif v in ("whisper", "bedtalk"):
        if v == "whisper":
            X, f = _near(A, cx, sc, DW, partner_x, gap=390)
            lean = 34
            p = pose(la=8, le=10, ll=6, rl=-8, lean=lean, head=16)
            reach(p, 1, 60, -262, lean=lean)
            A["pose"] = mix_pose(base, p, 1.0)
            hx, hy = _head_xy(X, gy, sc, f, lean)
        else:
            X, f = _near(A, cx, sc, DW, partner_x, gap=320)
            lean = 12
            p = pose(la=8, le=10, ll=88, lk=-92, rl=84, rk=-88, lean=lean, head=6)
            reach(p, 1, 150, -60, lean=lean)
            A["pose"] = mix_pose(base, p, 1.0)
            A["dy"] = 58 * sc
            A["shadow"] = False
            cxh = X - f * 10 * sc
            pre.append(rect(cxh - 46 * sc, gy - 66 * sc, cxh + 46 * sc, gy - 52 * sc, seed + 7, WOOD, INK, 3 * sc, 0.4)
                       + ink([(cxh - f * 44 * sc, gy - 60 * sc), (cxh - f * 48 * sc, gy - 190 * sc)], 7 * sc, seed + 8, amp=0.2, color=WOOD_D)
                       + ink([(cxh - 40 * sc, gy - 52 * sc), (cxh - 40 * sc, gy)], 6 * sc, seed + 9, amp=0.2, color=WOOD_D)
                       + ink([(cxh + 40 * sc, gy - 52 * sc), (cxh + 40 * sc, gy)], 6 * sc, seed + 10, amp=0.2, color=WOOD_D))
            hx, hy = _head_xy(X, gy, sc, f, lean)
            hy += 58 * sc
        A["face"] = dict(eyes="open" if v == "bedtalk" else "closed", mouth="o" if (t % 0.9) < 0.45 else "flat", brow=8, gaze=(3, 4))
        if partner_x is not None:
            ear = (partner_x + (164 * sc if f < 0 else -164 * sc) * (-1 if f < 0 else 1) * (1 if f < 0 else 1), gy - (BED_TOP + 18) * sc)
            ear = (partner_x + 164 * sc * (1 if partner_x < X else -1), gy - (BED_TOP + 30) * sc)
            o.append(_soundwaves((hx + f * 44 * sc, hy + 26 * sc), ear, sc, seed + 11, t, n=3))
    elif v == "pressskin":
        X, f = _near(A, cx, sc, DW, partner_x, gap=380)
        lean = 42
        target = (partner_x + 132 * sc * (1 if partner_x is not None and partner_x < X else -1) if partner_x is not None else X - 150 * sc, gy - (TABLE_TOP + 64) * sc)
        lx = (target[0] - X) * f / sc
        ly = (target[1] - gy) / sc
        dip = 6 * max(0.0, math.sin(t * 2.5))
        p = pose(la=8, le=10, ll=10, rl=-10, lean=lean, head=26)
        reach(p, 1, lx, ly + dip, lean=lean)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="open", mouth="flat", brow=-4, gaze=(4, 6))
        tx_, ty_ = target
        o.append(_e(tx_, ty_ + 22 * sc, 22 * sc, 12 * sc, LIVOR, 0.9))
        if t > 1.2:
            o.append(_e(tx_, ty_ + 22 * sc, 34 * sc, 22 * sc, "none", 1.0, "#3aa56a", 3 * sc))
            o.append(_padlock(tx_ + f * 90 * sc, ty_ - 90 * sc, sc * 1.5, seed + 12))
            o.append(_txt(tx_ + f * 90 * sc, ty_ - 150 * sc, "STAYS PURPLE", 26 * sc, LIVOR))
    elif v == "magnify":
        X, f = _near(A, cx, sc, DW, partner_x, gap=360)
        lean = 30
        p = pose(la=8, le=10, ll=8, rl=-8, lean=lean, head=18)
        reach(p, 1, 110, -210, lean=lean)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="wide" if t > 1.4 else "squint", mouth="o" if t > 1.4 else "flat", brow=10 if t > 1.4 else -6, gaze=(4, 5))
        mx, my = _hand_xy(X, gy, sc, f, 150, -222)
        o.append(ink([_hand_xy(X, gy, sc, f, 110, -210), (mx, my)], 7 * sc, seed + 13, amp=0.2, color=WOOD_D))
        o.append(_c(mx + f * 30 * sc, my, 34 * sc, "#dff2ff", 0.6, INK, 5 * sc))
        hx, hy = _head_xy(X, gy, sc, f, lean)
        if t > 1.4:
            o.append(_txt(hx + f * 60 * sc, hy - 80 * sc, "!", 70 * sc, RED))
    elif v == "mudglass":
        if partner_x is not None:
            X, f = _near(A, cx, sc, DW, partner_x, gap=440)
        else:
            X, f = _place(A, cx, sc, DW, cx), 1
        p = pose(la=8, le=10, ll=3, rl=-3, lean=0, head=4)
        reach(p, 1, 90, -250)
        reach(p, -1, 70, -190)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="open", mouth="o" if (t % 1.2) < 0.6 else "flat", brow=4, gaze=(4, 2))
        gx0, gyt = X + f * 110 * sc, gy - 300 * sc
        H = 170 * sc
        W = 70 * sc
        u = _clamp(t / 3.2, 0, 1)
        o.append(rect(gx0 - W / 2, gyt, gx0 + W / 2, gyt + H, seed + 15, "#dff2ff", INK, 3.5 * sc, 0.3))
        o.append(rect(gx0 - W / 2 + 4 * sc, gyt + 20 * sc, gx0 + W / 2 - 4 * sc, gyt + H - 4 * sc, seed + 16, _mixc("#b39a74", "#bfe3f7", u), "none", 0, 0.2))
        o.append(rect(gx0 - W / 2 + 4 * sc, gyt + H - 4 * sc - 40 * sc * u, gx0 + W / 2 - 4 * sc, gyt + H - 4 * sc, seed + 17, "#6b4a33", "none", 0, 0.2))
        r = random.Random(seed + 18)
        for k in range(14):
            q = _clamp(u * 1.4 - r.uniform(0, 0.4), 0, 1)
            yy = gyt + 30 * sc + (H - 60 * sc) * (r.random() * (1 - q) + q)
            o.append(_c(gx0 + r.uniform(-28, 28) * sc, yy, 3.5 * sc, "#6b4a33", 0.9))
        o.append(_arrow((gx0 + f * 70 * sc, gyt + 40 * sc), (gx0 + f * 70 * sc, gyt + H - 20 * sc), 4 * sc, seed + 19, col=INK))
    elif v in ("microscope", "microshock"):
        X = _place(A, cx, sc, DW, DW * 0.62)
        f = -1
        A["flip"] = True
        bx_ = X - 230 * sc
        top_ = gy - 170 * sc
        pre.append(rect(bx_ - 200 * sc, top_, bx_ + 170 * sc, top_ + 20 * sc, seed + 20, "#e9e4d8", INK, 3.5 * sc, 0.4)
                   + ink([(bx_ - 180 * sc, top_ + 20 * sc), (bx_ - 180 * sc, gy)], 8 * sc, seed + 21, amp=0.2, color=STEEL_D)
                   + ink([(bx_ + 150 * sc, top_ + 20 * sc), (bx_ + 150 * sc, gy)], 8 * sc, seed + 22, amp=0.2, color=STEEL_D))
        # microscope
        mx_ = bx_ + 90 * sc
        pre.append(rect(mx_ - 34 * sc, top_ - 14 * sc, mx_ + 34 * sc, top_, seed + 23, "#5a6470", INK, 3 * sc, 0.3)
                   + ink([(mx_ + 18 * sc, top_ - 14 * sc), (mx_ + 18 * sc, top_ - 100 * sc), (mx_ - 6 * sc, top_ - 150 * sc)], 12 * sc, seed + 24, amp=0.2, color="#5a6470")
                   + ink([(mx_ - 6 * sc, top_ - 150 * sc), (mx_ - 20 * sc, top_ - 60 * sc)], 16 * sc, seed + 25, amp=0.2, color="#e9ecef")
                   + ink([(mx_ - 6 * sc, top_ - 150 * sc), (mx_ + 8 * sc, top_ - 176 * sc)], 10 * sc, seed + 26, amp=0.2, color=INK))
        # the tray: a mouse and a zebrafish, both dead
        pre.append(rect(bx_ - 180 * sc, top_ - 16 * sc, bx_ + 10 * sc, top_, seed + 27, "#dfe7ee", INK, 2.5 * sc, 0.3))
        pre.append(_mouse(bx_ - 130 * sc, top_ - 30 * sc, sc * 0.9, seed + 28))
        pre.append(_zebrafish(bx_ - 40 * sc, top_ - 26 * sc, sc * 0.9, seed + 29))
        o.append(_dna(bx_ - 90 * sc, top_ - 160 * sc, sc * 1.2, seed + 30, lit=0.6 + 0.4 * math.sin(t * 3)))
        if v == "microscope":
            lean = 30
            p = pose(la=8, le=10, ll=6, rl=-6, lean=lean, head=20)
            reach(p, 1, 200, -250, lean=lean)
            reach(p, -1, 180, -200, lean=lean)
            A["pose"] = mix_pose(base, p, 1.0)
            A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(5, 4))
            o.append(_tag(DW * 0.28, DH * 0.12, sc, "UNIVERSITY OF WASHINGTON", seed + 31, size=30 * sc))
            o.append(_tag(DW * 0.28, DH * 0.12 + 60 * sc, sc, "2016", seed + 32, col="#ffffff", size=30 * sc))
        else:
            jump = _ramp_in(t, 0.0, 0.25)
            p = pose(la=150, le=40, ra=140, re=40, ll=-10, lk=-30, rl=14, rk=-10, lean=-16, head=-10)
            A["pose"] = mix_pose(base, p, jump)
            A["dx"] += 70 * sc * jump
            A["dy"] = -30 * sc * math.sin(math.pi * _clamp(t / 0.5, 0, 1))
            A["face"] = dict(eyes="wide", mouth="o", brow=16, gaze=(-4, 0))
            hx, hy = _head_xy(X + 70 * sc * jump, gy, sc, f, -16)
            o.append(_txt(hx + 40 * sc, hy - 90 * sc, "!", 80 * sc, RED))
            o.append(_streaks(hx, hy, 3, 30 * sc, seed + 33, 1, t, 40 * sc, op=0.6))
    elif v == "cooler":
        X, f = _near(A, cx, sc, DW, partner_x, gap=460)
        p = pose(la=8, le=10, ll=3, rl=-3, lean=2, head=6)
        reach(p, 1, 80, -170)
        reach(p, -1, 60, -170)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="open", mouth="flat", brow=2, gaze=(-3, 2))
        bx_, by_ = X + f * 70 * sc, gy - 150 * sc
        o.append(rect(bx_ - 70 * sc, by_ - 50 * sc, bx_ + 70 * sc, by_ + 50 * sc, seed + 40, "#fbfbf8", INK, 4 * sc, 0.4))
        o.append(rect(bx_ - 76 * sc, by_ - 64 * sc, bx_ + 76 * sc, by_ - 46 * sc, seed + 41, "#5b8fd1", INK, 3 * sc, 0.3))
        o.append(rect(bx_ - 8 * sc, by_ - 30 * sc, bx_ + 8 * sc, by_ + 30 * sc, seed + 42, RED, "none", 0, 0.1) + rect(bx_ - 30 * sc, by_ - 8 * sc, bx_ + 30 * sc, by_ + 8 * sc, seed + 43, RED, "none", 0, 0.1))
        src = (partner_x if partner_x is not None else X - f * 400 * sc, gy - (BED_TOP + 40) * sc)
        for j, nm in enumerate(("eye", "skin", "bone")):
            q = _clamp((t - 0.3 - j * 0.9) / 0.8, 0, 1)
            if q <= 0:
                continue
            px = src[0] + (bx_ - src[0]) * ease(q)
            py = src[1] - 140 * sc * math.sin(math.pi * q) + (by_ - 70 * sc - src[1]) * ease(q)
            if q >= 1:
                px, py = bx_ - 60 * sc + j * 60 * sc, by_ - 250 * sc
            if nm == "skin":
                ic = rect(px - 24 * sc, py - 18 * sc, px + 24 * sc, py + 18 * sc, seed + 44, LIVE_SKIN, INK, 3 * sc, 0.8)
            else:
                ic = _ic(nm, px, py, 24 * sc, seed + 45 + j)
            o.append(ic)
            if q >= 1:
                o.append(_txt(px, py + 46 * sc, ("CORNEA", "SKIN", "BONE")[j], 18 * sc))
        if t > 2.8:
            o.append(_tag(bx_, by_ - 340 * sc, sc, "UP TO 24 HOURS", seed + 48, size=28 * sc))
    elif v in ("acid",):
        X = _place(A, cx, sc, DW, DW * 0.56)
        f = -1
        A["flip"] = True
        dx_, dy_ = X - 250 * sc, gy
        u_in = _ramp_in(t, 1.4, 0.8)
        u_shut = _ramp_in(t, 2.3, 0.5)
        ext = 90 * sc * (1 - u_shut)
        pre.append(rect(dx_ - 90 * sc, dy_ - 260 * sc, dx_ + 90 * sc, dy_, seed + 50, "#c9a978", INK, 4 * sc, 0.5)
                   + rect(dx_ - 70 * sc, dy_ - 110 * sc, dx_ + 70 * sc, dy_ - 30 * sc, seed + 51, "#d9bc8a", INK, 3 * sc, 0.4))
        # the open drawer
        o.append(rect(dx_ - 80 * sc + ext, dy_ - 230 * sc, dx_ + 80 * sc + ext, dy_ - 150 * sc, seed + 52, "#e2c898", INK, 3.5 * sc, 0.4))
        o.append(ink([(dx_ - 20 * sc + ext, dy_ - 190 * sc), (dx_ + 20 * sc + ext, dy_ - 190 * sc)], 5 * sc, seed + 53, amp=0.2))
        # the bottle: held up, then into the drawer
        hx0, hy0 = X + f * 90 * sc, gy - 300 * sc
        bx1, by1 = dx_ + ext, dy_ - 230 * sc
        bx_ = hx0 + (bx1 - hx0) * u_in
        by_ = hy0 + (by1 - hy0) * u_in
        if u_shut < 0.5:
            o.append(rect(bx_ - 18 * sc, by_ - 40 * sc, bx_ + 18 * sc, by_ + 30 * sc, seed + 54, "#8fe06a", INK, 3 * sc, 0.4)
                     + rect(bx_ - 8 * sc, by_ - 56 * sc, bx_ + 8 * sc, by_ - 40 * sc, seed + 55, "#5a6470", INK, 2.5 * sc, 0.3))
            for k in range(3):
                q = (t * 1.1 + k / 3) % 1
                o.append(_c(bx_ + (k - 1) * 8 * sc, by_ - 40 * sc - q * 30 * sc, 4 * sc, "#8fe06a", 1 - q, INK, 1 * sc))
            if u_in < 0.1:
                o.append(_txt(bx_, by_ + 60 * sc, "ACID", 26 * sc, "#3a8a2a"))
        if u_shut > 0.9:
            o.append(_padlock(dx_ + 50 * sc, dy_ - 190 * sc, sc * 1.2, seed + 56))
        lean = 20 * u_in * (1 - u_shut)
        p = pose(la=8, le=10, ll=4, rl=-4, lean=lean, head=6)
        if u_in < 0.05:
            reach(p, 1, 90, -300, lean=lean)
        else:
            reach(p, 1, (X - bx_) / sc if f < 0 else (bx_ - X) / sc, (by_ - gy) / sc + 20, lean=lean)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="open", mouth="flat", brow=4, gaze=(-3, 2))
        # the cell with its little sacs, up in the corner
        cxl, cyl = DW * 0.16, DH * 0.26
        o.append(_cell(cxl, cyl, 90 * sc, seed + 57, t))
        o.append(_tag(cxl, cyl + 130 * sc, sc, "ENZYME SACS", seed + 58, size=24 * sc))
    elif v in ("smellfar", "unaware"):
        X = _place(A, cx, sc, DW, DW * 0.86)
        A["flip"] = v == "smellfar"
        if v == "smellfar":
            u = _ramp_in(t, 1.2, 0.3)
            p = pose(la=8, le=10, ll=3, rl=-3, lean=-8 * u, head=-12 + 8 * u)
            if u > 0:
                reach(p, 1, 34, -258)
            A["pose"] = mix_pose(base, p, 1.0)
            A["face"] = dict(eyes="squint" if u > 0.5 else "open", mouth="wavy" if u > 0.5 else "o", brow=12 * u, gaze=(-4, 0))
        else:
            p = pose(la=8, le=10, ll=3, rl=-3, lean=0, head=-6)
            A["pose"] = mix_pose(base, p, 1.0)
            A["face"] = dict(eyes="closed", mouth="o", brow=4)
            hx, hy = _head_xy(X, gy, sc, 1)
            for k in range(2):
                q = (t * 0.6 + k / 2) % 1
                o.append(_ic("notes", hx + (60 + 40 * q) * sc, hy - (20 + 80 * q) * sc, 16 * sc, seed + 60 + k) if "notes" in _names() else "")
    elif v == "funeral":
        X = _place(A, cx, sc, DW, cx)
        u = _ramp_in(t, 1.4, 0.4)
        p = pose(la=20, le=70, ra=20, re=70, ll=3, rl=-3, lean=6, head=16 - 20 * u)
        if u > 0:
            reach(p, 1, 30, -256)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="closed" if u < 0.5 else "open", mouth="flat", brow=8)
        hx, hy = _head_xy(X, gy, sc, 1)
        o.append("".join(_sprout(X + 40 * sc + k * 10 * sc, gy - 160 * sc, sc * 1.1, seed + 70 + k, 1.0, flower=("#ffffff", "#ff6f91")[k % 2]) for k in range(3)))
        if u > 0.5:
            o.append(_txt(hx + 90 * sc, hy - 40 * sc, "shh...", 34 * sc))
    elif v == "gravevisit":
        X = _place(A, cx, sc, DW, DW * 0.2)
        A["dy"] = -SOIL_RAISE * sc
        A["shadow"] = False
        p = pose(la=20, le=70, ra=20, re=70, ll=3, rl=-3, lean=10, head=18)
        A["pose"] = mix_pose(base, p, 1.0)
        A["face"] = dict(eyes="closed", mouth="flat", brow=8)
        A["flip"] = False
    else:
        _board_action(A, v, t, base, sc, DW, DH, gy, cx, seed, o, pre)
    A["pre"] = "".join(pre)
    A["post"] = "".join(o)
    return A


def _names():
    from inkline_art import ICONS
    import inkline_icons  # noqa: F401
    return ICONS


def _house(x, y, u, seed, dark):
    """A cutaway house of four rooms, each with an organ in it; dark[i] 0..1 lights off."""
    o = [blob([(x - 230 * u, y - 250 * u), (x, y - 400 * u), (x + 230 * u, y - 250 * u)], seed, "#c8453a", 0.5, outline=INK, w=4 * u),
         rect(x - 220 * u, y - 250 * u, x + 220 * u, y + 150 * u, seed + 1, "#e9e4d8", INK, 4 * u, 0.5)]
    rooms = [(x - 110 * u, y - 150 * u), (x + 110 * u, y - 150 * u), (x - 110 * u, y + 50 * u), (x + 110 * u, y + 50 * u)]
    for i, (rx, ry) in enumerate(rooms):
        d = dark[i]
        o.append(rect(rx - 100 * u, ry - 90 * u, rx + 100 * u, ry + 90 * u, seed + 2 + i, _mixc("#ffe98a", "#3a3d4a", d), INK, 3 * u, 0.4))
        if i == 0:
            o.append(_brain_shape(rx, ry, u * 1.6, seed + 10, col=_mixc("#e8a3b5", "#6a6470", d)))
        elif i == 1:
            o.append('<g opacity="%.2f">%s</g>' % (1 - 0.6 * d, _ic("heart", rx, ry, 44 * u, seed + 11)))
        elif i == 2:
            o.append('<g opacity="%.2f">%s</g>' % (1 - 0.6 * d, blob(circle_pts(rx - 22 * u, ry, 20 * u, 12, ry=38 * u), seed + 12, "#f2a0a8", 0.4, outline=INK, w=3 * u)
                                                    + blob(circle_pts(rx + 22 * u, ry, 20 * u, 12, ry=38 * u), seed + 13, "#f2a0a8", 0.4, outline=INK, w=3 * u)))
        else:
            o.append('<g opacity="%.2f">%s</g>' % (1 - 0.6 * d, _liver_shape(rx, ry, u * 1.4, seed + 14)))
        if d < 0.5:
            o.append(_c(rx, ry - 70 * u, 10 * u, "#fff6c0", 1.0, INK, 2 * u))
    return "".join(o)


def _board_action(A, v, t, base, sc, DW, DH, gy, cx, seed, o, pre):
    X, f, box, u = _board_spot(A, cx, sc, DW, DH, gy)
    x0, y0, x1, y1 = box
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    _point_pose(A, base, t)
    titles = {"ropes_pull": "A MUSCLE FIBRE", "ropes_letgo": "IN LIFE", "ropes_stuck": "AFTER DEATH", "ropes_break": "A DAY OR TWO LATER",
              "backwards": "RIGOR MORTIS", "trucks": "EVERY CELL: NO OXYGEN", "genecount": "MICE", "genefish": "GENES SWITCHED ON",
              "genestress": "GENES THAT WOKE UP", "geneinfl": "GENES THAT WOKE UP", "geneembryo": "GENES THAT WOKE UP",
              "lightsoff": None, "threefingers": "3 THINGS EVERYONE GETS WRONG", "myth_nail": "MYTH 1", "myth_shrink": "MYTH 1",
              "myth_21g": "MYTH 2", "myth_1907": "MYTH 2", "myth_scatter": "MYTH 2", "myth_stages": "MYTH 3: YOU DIE IN STAGES",
              "maggotclock": "THE MAGGOT CLOCK", "accelerator": "HEAT IS THE ACCELERATOR", "wherechoice": "WHERE ARE YOU?",
              "choose": "WHICH ONE WOULD YOU CHOOSE?", "casper1": "CASPER'S LAW", "casper2": "CASPER'S LAW", "casper8": "CASPER'S LAW", "island": None}
    if v not in ("lightsoff", "island"):
        pre.append(_board(box, u, seed + 1, titles.get(v)))
    if v.startswith("ropes_"):
        # a pink muscle band with two ropes and rows of tiny hands
        band_y0, band_y1 = my - 110 * u, my + 180 * u
        pre.append(rect(x0 + 40 * u, band_y0, x1 - 40 * u, band_y1, seed + 3, "#f6c3c0", INK, 3 * u, 0.6))
        broke = _ramp_in(t, 0.4, 2.0) if v == "ropes_break" else 0.0
        level = 1.0
        if v == "ropes_stuck":
            level = 1.0 - _ramp_in(t, 0.2, 1.6)
        for row, ry in enumerate((my - 40 * u, my + 90 * u)):
            if broke > 0:
                segs = 6
                for k in range(segs):
                    a_ = x0 + 60 * u + (x1 - x0 - 120 * u) * k / segs
                    b_ = a_ + (x1 - x0 - 120 * u) / segs - 24 * u * broke
                    dy_ = broke * (30 + 20 * (k % 3)) * u
                    o.append(ink([(a_, ry + dy_), (b_, ry + dy_ * 1.2)], 9 * u, seed + 10 + row * 10 + k, amp=0.6, color="#c9a060"))
                    for q in range(3):
                        o.append(ink([(b_, ry + dy_ * 1.2), (b_ + (6 + 4 * q) * u, ry + dy_ * 1.2 + (q - 1) * 6 * u)], 2 * u, seed + 40 + k * 3 + q, amp=0.3, color="#a07a40"))
                o.append(_hand_row(x0 + 80 * u, x1 - 80 * u, ry, u, seed + 60 + row * 10, t, grip=0.0, loose=broke))
            else:
                o.append(ink([(x0 + 60 * u, ry), (x1 - 60 * u, ry)], 9 * u, seed + 10 + row, amp=0.4, color="#c9a060"))
                if v == "ropes_pull":
                    o.append(_hand_row(x0 + 80 * u, x1 - 80 * u, ry, u, seed + 60 + row * 10, t, grip=1.0))
                elif v == "ropes_letgo":
                    open_ = 1.0 if (t * 0.9 + row * 0.5) % 1.0 < 0.5 else 0.0
                    o.append(_hand_row(x0 + 80 * u, x1 - 80 * u, ry, u, seed + 60 + row * 10, t, grip=1 - open_, sparks=1.0))
                else:
                    o.append(_hand_row(x0 + 80 * u, x1 - 80 * u, ry, u, seed + 60 + row * 10, t, grip=1.0, shake=1.0 if level < 0.15 else 0.0))
        if v in ("ropes_letgo", "ropes_stuck"):
            o.append(_battery(x1 - 110 * u, y0 + 150 * u, u * 1.4, seed + 90, level if v == "ropes_stuck" else 0.8 - 0.2 * math.sin(t * 3)))
            if v == "ropes_letgo":
                o.append(_txt(x0 + 200 * u, y0 + 160 * u, "LETTING GO COSTS ENERGY", 30 * u, "#b8860b"))
            elif level < 0.1:
                o.append(_txt(x0 + 180 * u, y0 + 160 * u, "STUCK", 44 * u, RED))
        if v == "ropes_break":
            o.append(_txt(x0 + 220 * u, y0 + 160 * u, "THE MUSCLE FALLS APART", 30 * u, RED))
    elif v == "backwards":
        o.append(_ic("bicep", x0 + 260 * u, my + 40 * u, 110 * u, seed + 3))
        o.append(_padlock(x0 + 260 * u, my + 200 * u, u * 2.4, seed + 4))
        # a big U-turn arrow
        q = _ramp_in(t, 0.5, 1.0)
        cxa, cya = x1 - 280 * u, my + 40 * u
        pts = [(cxa + 150 * u, cya + 150 * u), (cxa + 150 * u, cya - 40 * u)] + [(cxa + math.cos(a) * 150 * u, cya - 40 * u - math.sin(a) * 150 * u) for a in [k * math.pi / 10 for k in range(11)]] + [(cxa - 150 * u, cya + 110 * u)]
        n = max(2, int(len(pts) * q))
        o.append(ink(pts[:n], 18 * u, seed + 5, amp=0.3, color=RED))
        if q > 0.95:
            o.append(_arrow((cxa - 150 * u, cya + 60 * u), (cxa - 150 * u, cya + 160 * u), 18 * u, seed + 6))
            o.append(_txt(cxa, cya + 30 * u, "BACKWARDS", 40 * u, RED))
    elif v == "trucks":
        road = y1 - 100 * u
        o.append(rect(x0 + 10 * u, road - 20 * u, x1 - 10 * u, road + 40 * u, seed + 3, "#8f939c", INK, 3 * u, 0.3))
        for k in range(5):
            hx_ = x0 + 110 * u + k * 190 * u
            o.append(rect(hx_ - 70 * u, road - 200 * u, hx_ + 70 * u, road - 30 * u, seed + 10 + k, "#f6d9c6", INK, 3 * u, 0.5))
            o.append(blob([(hx_ - 82 * u, road - 196 * u), (hx_, road - 270 * u), (hx_ + 82 * u, road - 196 * u)], seed + 20 + k, "#c8453a", 0.4, outline=INK, w=3 * u))
            o.append(_ic("cell", hx_, road - 115 * u, 44 * u, seed + 30 + k))
        stop = t > 1.6
        for k in range(4):
            tx_ = x0 + (40 + ((t if not stop else 1.6) * 160 + k * 250) % 900) * u
            o.append(rect(tx_, road - 60 * u, tx_ + 110 * u, road + 10 * u, seed + 40 + k, "#fbfbf8", INK, 3 * u, 0.4)
                     + rect(tx_ + 110 * u, road - 40 * u, tx_ + 150 * u, road + 10 * u, seed + 50 + k, "#5b8fd1", INK, 3 * u, 0.4)
                     + _c(tx_ + 26 * u, road + 14 * u, 14 * u, INK) + _c(tx_ + 120 * u, road + 14 * u, 14 * u, INK))
            o.append(_txt(tx_ + 55 * u, road - 14 * u, "O2", 30 * u, "#3f63b8"))
            if stop:
                o.append(_c(tx_ + 80 * u, road - 110 * u, 26 * u, RED, 1.0, INK, 3 * u) + _txt(tx_ + 80 * u, road - 100 * u, "STOP", 16 * u, "#ffffff"))
                o.append(ink([(tx_ - 10 * u, road + 20 * u), (tx_ - 60 * u, road + 20 * u)], 3 * u, seed + 60 + k, amp=0.3, dash="%.0f %.0f" % (8 * u, 6 * u)))
    elif v in ("genecount", "genefish"):
        # the mouse and its counter
        o.append(_mouse(x0 + 230 * u, my + 60 * u, u * 2.2, seed + 3))
        n = int(515 * _clamp(t / 2.2, 0, 1)) if v == "genecount" else 515
        o.append(_txt(x0 + 230 * u, my - 70 * u, "%d" % n, 70 * u, "#3aa56a"))
        o.append(_txt(x0 + 230 * u, my + 180 * u, "MICE: 48 HOURS", 26 * u))
        for k in range(6):
            on = n > (k + 1) * 80
            o.append(_switch(x0 + 90 * u + k * 56 * u, my + 250 * u, u * 1.1, seed + 10 + k, 1.0 if on else 0.0))
        if v == "genefish":
            fx0 = x0 + 560 * u
            o.append(_zebrafish(fx0 + 160 * u, y0 + 150 * u, u * 1.8, seed + 20))
            ax0, ay0 = fx0, y1 - 80 * u
            o.append(ink([(ax0, ay0 - 260 * u), (ax0, ay0), (ax0 + 380 * u, ay0)], 4 * u, seed + 21, amp=0.2))
            q = _clamp(t / 3.0, 0, 1)
            pts = [(ax0 + 380 * u * (k / 20), ay0 - 30 * u - 210 * u * (k / 20) ** 0.8) for k in range(int(20 * q) + 1)]
            if len(pts) > 1:
                o.append(ink(pts, 6 * u, seed + 22, amp=0.2, color="#3f63b8"))
            for d in range(4):
                o.append(_txt(ax0 + 95 * u * (d + 1) - 20 * u, ay0 + 36 * u, "DAY %d" % (d + 1), 20 * u))
            o.append(_txt(fx0 + 300 * u, y0 + 240 * u, "548", 54 * u, "#3f63b8"))
    elif v in ("genestress", "geneinfl", "geneembryo"):
        n = ("genestress", "geneinfl", "geneembryo").index(v) + 1
        slots = [x0 + 180 * u, mx, x1 - 180 * u]
        cy_ = my + 30 * u
        for j in range(n):
            q = _ramp_in(t, 0.0 if j == n - 1 else -5, 0.4)
            sxj = slots[j]
            s2 = u * (0.6 + 0.4 * q)
            if j == 0:
                o.append(blob(circle_pts(sxj, cy_, 70 * s2, 20), seed + 3, "#ffd23f", 0.5, outline=INK, w=3 * u)
                         + _c(sxj - 22 * s2, cy_ - 10 * s2, 7 * s2, INK) + _c(sxj + 22 * s2, cy_ - 10 * s2, 7 * s2, INK)
                         + ink([(sxj - 24 * s2, cy_ + 30 * s2), (sxj - 8 * s2, cy_ + 22 * s2), (sxj + 8 * s2, cy_ + 32 * s2), (sxj + 24 * s2, cy_ + 22 * s2)], 4 * u, seed + 4, amp=0.2)
                         + blob([(sxj + 60 * s2, cy_ - 60 * s2), (sxj + 70 * s2, cy_ - 34 * s2), (sxj + 54 * s2, cy_ - 36 * s2)], seed + 5, "#7fc4f0", 0.2)
                         + blob([(sxj - 40 * s2, cy_ - 150 * s2), (sxj - 10 * s2, cy_ - 150 * s2), (sxj - 26 * s2, cy_ - 110 * s2), (sxj - 4 * s2, cy_ - 110 * s2), (sxj - 44 * s2, cy_ - 70 * s2), (sxj - 30 * s2, cy_ - 104 * s2), (sxj - 50 * s2, cy_ - 104 * s2)], seed + 6, GOLD, 0.2, outline=INK, w=2 * u, sharp=True))
                o.append(_txt(sxj, cy_ + 150 * u, "STRESS", 34 * u))
            elif j == 1:
                o.append(_ic("flame", sxj, cy_ - 10 * u, 70 * s2, seed + 7))
                o.append(_c(sxj, cy_, 90 * s2, "#ff5a3a", 0.18))
                o.append(_txt(sxj, cy_ + 150 * u, "INFLAMMATION", 34 * u))
            else:
                o.append(blob(circle_pts(sxj, cy_, 80 * s2, 22), seed + 8, "#fbd3d8", 0.5, outline=INK, w=3 * u))
                o.append(blob(circle_pts(sxj + 10 * s2, cy_ - 22 * s2, 26 * s2, 16), seed + 9, "#f2c3a8", 0.4, outline=INK, w=2.5 * u))
                o.append(blob([(sxj - 10 * s2, cy_), (sxj + 36 * s2, cy_ + 4 * s2), (sxj + 30 * s2, cy_ + 40 * s2), (sxj - 20 * s2, cy_ + 44 * s2), (sxj - 34 * s2, cy_ + 16 * s2)], seed + 10, "#f2c3a8", 0.5, outline=INK, w=2.5 * u))
                o.append(_c(sxj + 2 * s2, cy_ - 26 * s2, 3 * s2, INK))
                o.append(_txt(sxj, cy_ + 150 * u, "BEFORE BIRTH", 34 * u))
    elif v == "lightsoff":
        hxh, hyh = x0 + 330 * u, my + 60 * u
        dark = [_ramp_in(t, 0.5 + k * 0.6, 0.3) for k in range(4)]
        pre.append(_house(hxh, hyh, u * 1.1, seed + 3, dark))
        o.append(_switch(hxh + 330 * u, hyh - 60 * u, u * 1.6, seed + 4, 1.0 - dark[-1]))
        o.append(_txt(hxh, y0 + 20 * u, "ONE ROOM AT A TIME", 40 * u))
    elif v == "threefingers":
        for j in range(3):
            q = _ramp_in(t, 0.3 + j * 0.4, 0.3)
            if q > 0:
                cxj = x0 + 180 * u + j * 320 * u
                o.append(rect(cxj - 110 * u * q, my - 120 * u, cxj + 110 * u * q, my + 160 * u, seed + 3 + j, "#fff3c4", INK, 3.5 * u, 0.5))
                o.append(_txt(cxj, my + 70 * u, "%d" % (j + 1), 120 * u, RED))
        p = pose(la=8, le=10, ll=3, rl=-3, lean=0, head=-4)
        reach(p, 1, 60, -330)
        A["pose"] = mix_pose(base, p, 1.0)
        hx, hy = _hand_xy(X, gy, sc, f, 60, -340)
        for k in range(3):
            o.append(ink([(hx + (k - 1) * 8 * sc, hy), (hx + (k - 1) * 10 * sc, hy - 30 * sc)], 5 * sc, seed + 10 + k, amp=0.1, color=LIVE_SKIN))
    elif v in ("myth_nail", "myth_shrink"):
        # a big fingertip and its nail
        fx0, fy0 = x0 + 150 * u, my + 60 * u
        shrink = _ramp_in(t, 0.4, 2.0) if v == "myth_shrink" else 0.0
        o.append(rect(fx0, fy0 - 70 * u, fx0 + 520 * u, fy0 + 70 * u, seed + 3, "#f2c9a0", INK, 4 * u, 0.4))
        nail_x = fx0 + 330 * u - 90 * u * shrink
        o.append(rect(nail_x, fy0 - 62 * u, fx0 + 560 * u, fy0 - 4 * u, seed + 4, "#fbe6ea", INK, 3.5 * u, 0.4))
        o.append(ink([(nail_x, fy0 - 62 * u), (nail_x - 10 * u, fy0), (nail_x, fy0 + 70 * u)], 3 * u, seed + 5, amp=0.6, color="#c98a6a"))
        if v == "myth_nail":
            o.append(_arrow((fx0 + 400 * u, fy0 - 130 * u), (fx0 + 640 * u, fy0 - 130 * u), 10 * u, seed + 6, col="#3aa56a"))
            o.append(_txt(fx0 + 520 * u, fy0 - 170 * u, "GROWING?", 36 * u))
            if t > 0.9:
                o.append(_ic("cross", fx0 + 520 * u, fy0 - 130 * u, 90 * u, seed + 7))
            o.append(_txt(mx, y1 - 60 * u, "HAIR AND NAILS DON'T GROW", 34 * u, RED))
        else:
            o.append(_arrow((fx0 + 330 * u, fy0 + 120 * u), (fx0 + 330 * u - 90 * u, fy0 + 120 * u), 8 * u, seed + 8, col=RED))
            o.append(_txt(fx0 + 290 * u, fy0 + 180 * u, "SKIN DRIES AND SHRINKS", 32 * u))
            o.append(_txt(mx, y1 - 50 * u, "SO THE NAIL LOOKS LONGER", 32 * u, RED))
    elif v in ("myth_21g", "myth_1907", "myth_scatter"):
        sx0, sy0 = x0 + 250 * u, y1 - 120 * u
        o.append(rect(sx0 - 170 * u, sy0 - 20 * u, sx0 + 170 * u, sy0 + 40 * u, seed + 3, "#c9c2b2", INK, 3.5 * u, 0.4))
        o.append(rect(sx0 - 150 * u, sy0 - 70 * u, sx0 + 150 * u, sy0 - 40 * u, seed + 4, "#fbfbf8", INK, 3 * u, 0.4))
        o.append(ink([(sx0 - 150 * u, sy0 - 40 * u), (sx0 - 150 * u, sy0 - 20 * u)], 5 * u, seed + 5) + ink([(sx0 + 150 * u, sy0 - 40 * u), (sx0 + 150 * u, sy0 - 20 * u)], 5 * u, seed + 6))
        if v == "myth_21g":
            q = (t * 0.4) % 1
            gx_, gy_ = sx0, sy0 - 120 * u - q * 150 * u
            o.append('<g opacity="%.2f">' % (1 - q * 0.6) + blob([(gx_ - 40 * u, gy_ + 50 * u), (gx_ - 40 * u, gy_), (gx_, gy_ - 40 * u), (gx_ + 40 * u, gy_), (gx_ + 40 * u, gy_ + 50 * u), (gx_ + 20 * u, gy_ + 36 * u), (gx_, gy_ + 52 * u), (gx_ - 20 * u, gy_ + 36 * u)], seed + 7, "#ffffff", 0.5, outline=INK, w=3 * u)
                     + _c(gx_ - 12 * u, gy_, 5 * u, INK) + _c(gx_ + 12 * u, gy_, 5 * u, INK) + '</g>')
            o.append(_txt(mx + 170 * u, my, "21 g", 110 * u, RED))
            o.append(_txt(mx + 170 * u, my + 80 * u, "THE SOUL?", 36 * u))
            if t > 1.8:
                o.append(_ic("cross", mx + 170 * u, my - 30 * u, 150 * u, seed + 8))
        else:
            o.append(_txt(mx + 200 * u, y0 + 170 * u, "ONE DOCTOR, 1907", 44 * u))
            if v == "myth_1907":
                for k in range(6):
                    q = _ramp_in(t, 0.8 + k * 0.25, 0.2)
                    if q > 0:
                        bxk = x0 + 470 * u + (k % 3) * 150 * u
                        byk = my + 60 * u + (k // 3) * 120 * u
                        o.append(rect(bxk - 55 * u, byk - 16 * u, bxk + 55 * u, byk + 10 * u, seed + 10 + k, "#fbfbf8", INK, 2.5 * u, 0.3)
                                 + _c(bxk + 40 * u, byk - 26 * u, 13 * u, "#f2c9a0", 1.0, INK, 2 * u))
                o.append(_txt(x0 + 620 * u, my + 290 * u, "6 PATIENTS", 36 * u))
            else:
                ax0, ay0 = x0 + 460 * u, y1 - 90 * u
                o.append(ink([(ax0, ay0 - 330 * u), (ax0, ay0), (ax0 + 420 * u, ay0)], 4 * u, seed + 20, amp=0.2))
                r = random.Random(seed + 21)
                for k in range(6):
                    q = _ramp_in(t, 0.05 + k * 0.1, 0.15)
                    if q > 0:
                        o.append(_c(ax0 + 60 * u + k * 64 * u, ay0 - r.uniform(30, 300) * u, 14 * u * q, "#e0563f", 1.0, INK, 2 * u))
                o.append(_txt(ax0 + 210 * u, ay0 + 44 * u, "ALL OVER THE PLACE", 28 * u, RED))
    elif v == "myth_stages":
        steps = (("brain", "MINUTES"), ("heart", "HOURS"), ("skin", "A DAY"), ("bone", "DAYS"))
        for j, (nm, lab) in enumerate(steps):
            sxj = x0 + 130 * u + j * 240 * u
            syj = y0 + 220 * u + j * 90 * u
            d = _ramp_in(t, 0.4 + j * 0.7, 0.3)
            o.append(rect(sxj - 100 * u, syj + 60 * u, sxj + 140 * u, y1 - 20 * u, seed + 3 + j, _mixc("#fff3c4", "#8a8594", d), INK, 3 * u, 0.4))
            if nm == "brain":
                ic = _brain_shape(sxj + 20 * u, syj, u * 1.3, seed + 10)
            elif nm == "skin":
                ic = rect(sxj - 20 * u, syj - 30 * u, sxj + 60 * u, syj + 30 * u, seed + 11, LIVE_SKIN, INK, 3 * u, 0.6)
            else:
                ic = _ic(nm, sxj + 20 * u, syj, 44 * u, seed + 12 + j)
            o.append('<g opacity="%.2f">%s</g>' % (1 - 0.6 * d, ic))
            o.append(_txt(sxj + 20 * u, syj + 110 * u, lab, 28 * u))
    elif v == "maggotclock":
        # maggots lined up against a ruler: bigger = more days
        rx0, ry0 = x0 + 60 * u, y1 - 90 * u
        o.append(rect(rx0, ry0, x1 - 60 * u, ry0 + 40 * u, seed + 3, "#f3dd9a", INK, 3 * u, 0.3))
        for k in range(20):
            xx = rx0 + k * (x1 - x0 - 120 * u) / 20
            o.append(ink([(xx, ry0), (xx, ry0 + (18 if k % 5 == 0 else 10) * u)], 2 * u, seed + 10 + k, amp=0.1))
        for d in range(4):
            q = _ramp_in(t, 0.3 + d * 0.5, 0.3)
            if q > 0:
                xx = x0 + 170 * u + d * 230 * u
                o.append(_maggot(xx, ry0 - 50 * u, u * (1.4 + 1.3 * d) * q, seed + 40 + d, t))
                o.append(_txt(xx, my - 60 * u, "DAY %d" % (d + 1), 34 * u))
        o.append(_clockface(x1 - 90 * u, y0 + 150 * u, 60 * u, seed + 50, hours=2.0 + t))
    elif v == "accelerator":
        tx_, ty_ = x0 + 170 * u, y1 - 60 * u
        q = _clamp(t / 3.0, 0, 1)
        step = min(3, int(q * 4))
        o.append(_thermo(tx_, ty_, 440 * u, u * 1.6, seed + 3, fill=0.2 + 0.25 * step))
        o.append(_txt(tx_ + 110 * u, ty_ - 160 * u, "%d°" % (5 + 10 * step), 60 * u, RED))
        gxc, gyc = x0 + 640 * u, my + 110 * u
        R = 200 * u
        o.append(blob([(gxc + math.cos(math.pi + k * math.pi / 16) * R, gyc + math.sin(math.pi + k * math.pi / 16) * R) for k in range(17)] + [(gxc, gyc)], seed + 4, "#fbfbf8", 0.4, outline=INK, w=4 * u))
        ang = math.pi + math.pi * (0.1 + 0.27 * step)
        o.append(ink([(gxc, gyc), (gxc + math.cos(ang) * R * 0.85, gyc + math.sin(ang) * R * 0.85)], 8 * u, seed + 5, amp=0.1, color=RED))
        o.append(_c(gxc, gyc, 14 * u, INK))
        o.append(_txt(gxc, gyc - 60 * u, "x%d" % (2 ** step), 70 * u, RED))
        o.append(_txt(gxc, gyc + 60 * u, "SPEED", 30 * u))
        o.append(_txt(mx, y1 - 20 * u, "+10° = DOUBLE", 34 * u))
    elif v == "wherechoice":
        signs = (("OPEN AIR", "sunicon"), ("WATER", "wavesicon"), ("GROUND", None))
        for j, (lab, ic) in enumerate(signs):
            cxj = x0 + 180 * u + j * 320 * u
            o.append(ink([(cxj, my + 40 * u), (cxj, y1 - 10 * u)], 10 * u, seed + 3 + j, amp=0.2, color=WOOD_D))
            o.append(rect(cxj - 130 * u, my - 20 * u, cxj + 130 * u, my + 50 * u, seed + 6 + j, "#fff3c4", INK, 3 * u, 0.4))
            o.append(_txt(cxj, my + 26 * u, lab, 32 * u))
            if ic:
                o.append(_ic(ic, cxj, my - 110 * u, 60 * u, seed + 9 + j))
            else:
                o.append(rect(cxj - 70 * u, my - 150 * u, cxj + 70 * u, my - 70 * u, seed + 12, SOIL, INK, 3 * u, 0.4))
    elif v in ("casper1", "casper2", "casper8"):
        n = ("casper1", "casper2", "casper8").index(v) + 1
        cols = (("OPEN AIR", "1 WEEK", 1, "sunicon"), ("WATER", "2 WEEKS", 2, "wavesicon"), ("GROUND", "8 WEEKS", 8, None))
        base_y = y1 - 90 * u
        for j in range(n):
            lab, wk, val, ic = cols[j]
            q = _ramp_in(t, 0.0 if j == n - 1 else -5, 0.6)
            cxj = x0 + 180 * u + j * 320 * u
            h = (30 + 27 * val) * u * q
            o.append(rect(cxj - 70 * u, base_y - h, cxj + 70 * u, base_y, seed + 3 + j, ("#ffd23f", "#6fb1d6", SOIL)[j], INK, 3.5 * u, 0.4))
            o.append(_txt(cxj, base_y - h - 20 * u, wk, 38 * u))
            o.append(_txt(cxj, base_y + 50 * u, lab, 30 * u))
            if ic:
                o.append(_ic(ic, cxj, y0 + 170 * u, 44 * u, seed + 8 + j))
            else:
                o.append(rect(cxj - 50 * u, y0 + 140 * u, cxj + 50 * u, y0 + 200 * u, seed + 11, SOIL, INK, 3 * u, 0.4))
            if j > 0:
                o.append(_txt(cxj - 160 * u, base_y - 120 * u, "=", 60 * u))
    elif v == "choose":
        opts = (("BURIAL", "grave"), ("CREMATION", "flame"), ("A TREE", "treeicon"))
        for j, (lab, ic) in enumerate(opts):
            q = _ramp_in(t, 0.2 + j * 0.5, 0.3)
            cxj = x0 + 180 * u + j * 320 * u
            o.append(rect(cxj - 130 * u, my - 170 * u, cxj + 130 * u, my + 170 * u, seed + 3 + j, "#fff3c4" if q > 0.5 else "#f3eee2", INK, 3.5 * u, 0.5))
            if ic == "grave":
                o.append(blob([(cxj - 60 * u, my + 60 * u), (cxj - 60 * u, my - 50 * u), (cxj, my - 90 * u), (cxj + 60 * u, my - 50 * u), (cxj + 60 * u, my + 60 * u)], seed + 7, "#b8b8b0", 0.5, outline=INK, w=3.5 * u)
                         + rect(cxj - 100 * u, my + 60 * u, cxj + 100 * u, my + 90 * u, seed + 8, SOIL, INK, 3 * u, 0.4))
            else:
                o.append('<g opacity="%.2f">%s</g>' % (0.3 + 0.7 * q, _ic(ic, cxj, my - 10 * u, 80 * u, seed + 9 + j)))
            o.append(_txt(cxj, my + 140 * u, lab, 36 * u))
        o.append(_ic("commenticon", x1 - 80 * u, y0 + 90 * u, 50 * u, seed + 20) if "commenticon" in _names() else "")
    elif v == "island":
        # the green island on the ground to the left
        px0, px1 = DW * 0.1, DW * 0.58
        cyy = gy + 10 * sc
        pre.append(_e((px0 + px1) / 2, cyy, (px1 - px0) / 2, 40 * sc, "#4fc24a", 0.95, INK, 3 * sc))
        pre.append(_grass_row(px0 + 30 * sc, px1 - 30 * sc, cyy - 10 * sc, sc, seed + 3, "#2f9a2a", h=40))
        r = random.Random(seed + 4)
        for k in range(10):
            pre.append(_sprout(px0 + (px1 - px0) * r.uniform(0.1, 0.9), cyy - r.uniform(0, 20) * sc, sc * 1.4, seed + 10 + k, 1.0, flower=r.choice(("#ff6f91", "#ffd23f", "#7fb2ff", "#ffffff"))))
        o.append(_tag((px0 + px1) / 2, DH * 0.1, sc, "CADAVER DECOMPOSITION ISLAND", seed + 21, size=34 * sc))
        yr = 1 + int(4 * _clamp(t / 4.0, 0, 1))
        o.append(_calendar(px0 + 60 * sc, DH * 0.25, sc * 1.3, seed + 20, "%d" % yr, "YEARS" if yr > 1 else "YEAR"))
        _point_pose(A, base, t, high=False)
