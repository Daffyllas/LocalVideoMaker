# -*- coding: utf-8 -*-
"""Acting for 'what did ancient humans do for pleasure' - and for any video
about people enjoying themselves in the past: music, art, beer, games, jokes,
love, and a long hot soak.

Same contract as inkline_acting.action(): every function returns the dict
that module's _base() makes - the pose, where it is drawn, what the face
does, and the props drawn behind (pre) and in front of (post) the body.
Everything is a pure function of time and a seed.

Rig reminder (local units, before the character scale `sc`):
  feet at (0, 0), hip (0, -118), shoulders (+-30, -222), head centre
  (0, -282) radius 50, mouth about (6, -256). +x is the way the figure
  faces, so a world point is (cx + sx * x * sc, gy + y * sc). Sitting on
  the ground moves the whole figure down by dy (102 * sc); kneeling by 82.
"""
import math
import random

from inkline import ink, blob, rect, circle_pts, INK, PAPER_LIGHT, RED, pose, mix_pose, ease
from inkline_acting import _base, _ramp, _clamp, _streaks, _dust, reach

BONE, BONE_D = "#efe6cf", "#cbbd98"
WOOD, WOOD_D = "#a8743f", "#7a5028"
BEER, FOAM = "#c98d32", "#f6ecd2"
OCHRE = "#c8452e"
WATER, WATER_D = "#8fc3df", "#5f9fc4"
GOLD = "#e0b64a"
GREEN_STINK = "#8fbf7a"
HEART = "#e0566f"

from pack_pleasure import ACTIONS, ALIASES, SOLO, GROUND  # noqa: F401  (the words live in vm/)


# ------------------------------------------------------------------ helpers
def _W(cx, gy, sc, sx, px, py, dy=0.0):
    return (cx + sx * px * sc, gy + py * sc + dy)


def _note(x, y, s, seed, op=1.0, col=INK):
    """A quaver: a filled head and a flagged stem."""
    return (blob(circle_pts(x, y, 7 * s, 10, ry=5.5 * s), seed, col, 0.3, opacity=op)
            + ink([(x + 6 * s, y), (x + 6 * s, y - 26 * s), (x + 16 * s, y - 18 * s)], 3 * s, seed + 1, amp=0.3, color=col, opacity=op))


def _notes(x, y, sc, seed, t, n=3, spread=1.0):
    o = []
    for j in range(n):
        u = (t * 0.55 + j / n) % 1.0
        nx = x + (30 * u + 18 * math.sin(u * 6 + j)) * sc * spread
        ny = y - 150 * u * sc
        op = max(0.0, 1.0 - u) * min(1.0, u * 5)
        o.append(_note(nx, ny, sc * (0.9 + 0.3 * j % 2), seed + 10 * j, op, ("#3f8f93", "#d9744f", "#6b7fc4")[j % 3]))
    return "".join(o)


def _heart(x, y, s, seed, op=1.0, col=HEART):
    pts = []
    for k in range(24):
        a = k / 24 * 2 * math.pi
        hx = 16 * math.sin(a) ** 3
        hy = -(13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))
        pts.append((x + hx * s * 0.9, y + hy * s * 0.9))
    return blob(pts, seed, col, 0.4, outline=INK, w=2.5 * s, opacity=op)


def _hearts(x, y, sc, seed, t, n=3):
    o = []
    for j in range(n):
        u = (t * 0.45 + j / n) % 1.0
        o.append(_heart(x + (22 * math.sin(u * 5 + j * 2)) * sc, y - 120 * u * sc, sc * (0.9 + 0.3 * (j % 2)), seed + j,
                        op=max(0.0, 1 - u) * min(1.0, u * 4)))
    return "".join(o)


def _bowl(x, y, s, seed, fill=BEER, tilt=0.0):
    """A wooden bowl, rim at y, of lumpy beer."""
    t = math.radians(tilt)

    def R(px, py):
        return (x + px * math.cos(t) - py * math.sin(t), y + px * math.sin(t) + py * math.cos(t))
    body = [R(-30 * s, 0), R(30 * s, 0), R(24 * s, 16 * s), R(10 * s, 24 * s), R(-10 * s, 24 * s), R(-24 * s, 16 * s)]
    o = [blob(body, seed, WOOD, 0.8, outline=INK, w=3 * s)]
    o.append(blob([R(-27 * s, -2 * s), R(27 * s, -2 * s), R(24 * s, 5 * s), R(-24 * s, 5 * s)], seed + 1, fill, 0.6))
    for j in range(3):
        o.append(blob(circle_pts(*R((-14 + 13 * j) * s, 0), 4 * s, 7), seed + 2 + j, FOAM, 0.3))
    return "".join(o)


def _bone(p0, p1, s, seed, col=BONE):
    """A long bone between two points, knobbly at both ends."""
    o = [ink([p0, p1], 9 * s, seed, amp=0.4, color=INK), ink([p0, p1], 5.5 * s, seed + 1, amp=0.4, color=col)]
    for (bx, by) in (p0, p1):
        o.append(blob(circle_pts(bx, by, 7 * s, 9), seed + 3, col, 0.4, outline=INK, w=2.2 * s))
    return "".join(o)


def _flute(p0, p1, s, seed, holes=4):
    o = [_bone(p0, p1, s, seed)]
    for j in range(holes):
        u = 0.3 + 0.14 * j
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, 2.2 * s, INK))
    return "".join(o)


def _stars(x, y, sc, seed, t, n=4, r=46):
    o = []
    for j in range(n):
        a = t * 3.2 + j * 2 * math.pi / n
        sx_, sy_ = x + math.cos(a) * r * sc, y + math.sin(a) * r * 0.35 * sc
        pts = []
        for k in range(10):
            rr = (9 if k % 2 == 0 else 4) * sc
            aa = k * math.pi / 5 - math.pi / 2
            pts.append((sx_ + math.cos(aa) * rr, sy_ + math.sin(aa) * rr))
        o.append(blob(pts, seed + j, GOLD, 0.3, outline=INK, w=2 * sc))
    return "".join(o)


def _torch(x, y, s, seed, t):
    o = [ink([(x, y + 40 * s), (x, y - 10 * s)], 9 * s, seed, amp=0.4, color=WOOD_D),
         ink([(x - 7 * s, y - 8 * s), (x + 7 * s, y - 8 * s)], 5 * s, seed + 1, amp=0.3, color=INK)]
    f = 1.0 + 0.12 * math.sin(t * 17) + 0.08 * math.sin(t * 29)
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f0c95c" opacity="0.25"/>' % (x, y - 30 * s, 70 * s * f))
    o.append(blob([(x - 14 * s, y - 10 * s), (x - 8 * s, y - 34 * s * f), (x, y - 58 * s * f), (x + 8 * s, y - 36 * s * f), (x + 14 * s, y - 10 * s)], seed + 2, "#e0563f", 1.2, outline=INK, w=2.5 * s))
    o.append(blob([(x - 7 * s, y - 12 * s), (x, y - 38 * s * f), (x + 7 * s, y - 12 * s)], seed + 3, "#f0c95c", 0.8))
    return "".join(o)


def _drops(x, y, sc, seed, t, dirs=(-1, 1), col=WATER):
    o = []
    for j, d in enumerate(dirs):
        u = (t * 1.6 + j * 0.5) % 1.0
        o.append(blob(circle_pts(x + d * (10 + 40 * u) * sc, y - 20 * sc * math.sin(u * math.pi), 4 * sc, 8, ry=6 * sc), seed + j, col, 0.3,
                      opacity=1 - u))
    return "".join(o)


def _sit(p=None, **kw):
    """Sitting on the ground, knees up in front: the eat pose."""
    q = dict(ll=88, lk=-168, rl=80, rk=-160, lean=6)
    q.update(kw)
    return pose(**q)


# ------------------------------------------------------------------ actions
def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    import pack_pleasure as _PPK
    if name in getattr(_PPK, "STORY", {}):
        import inkline_acting_pleasure2 as _PL2
        return _PL2.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    A = _base(base)
    k = _ramp(secs)
    r = random.Random(seed)
    t = secs

    if name == "flute":
        sway = math.sin(t * 2.2)
        lean = -4 + 3 * sway
        p = pose(ll=4, rl=-4, lean=lean, head=-6 + 3 * sway)
        reach(p, 1, 92, -236, lean=lean)
        reach(p, -1, 58, -246, lean=lean)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="flat", brow=6)
        m0 = _W(cx, gy, sc, sx, 20 + lean * 1.6, -256)
        m1 = _W(cx, gy, sc, sx, 128, -226)
        A["post"] = _flute(m0, m1, sc, seed + 5) + _notes(m1[0], m1[1] - 20 * sc, sc, seed + 20, t) if k > 0.3 else ""
        A["focus"] = m0
        A["contact"] = m1

    elif name == "carve":
        ph = t * 3.0
        p = _sit(lean=18, head=22)
        reach(p, -1, 64, -138, lean=18)
        reach(p, 1, 86 + 6 * math.sin(ph * 6.28), -150 + 5 * math.sin(ph * 12.5), lean=18)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="squint", mouth="o", brow=-8, gaze=(2, 4))
        dy = A["dy"]
        b0 = _W(cx, gy, sc, sx, 34, -130, dy)
        b1 = _W(cx, gy, sc, sx, 136, -146, dy)
        fx, fy = _W(cx, gy, sc, sx, 88 + 6 * math.sin(ph * 6.28), -142, dy)
        o = [_flute(b0, b1, sc, seed + 5, holes=2 + int(min(3, t / 1.2))),
             blob([(fx - 6 * sc, fy - 16 * sc), (fx + 6 * sc, fy - 16 * sc), (fx + 2 * sc, fy + 2 * sc)], seed + 8, "#8d8a84", 0.4, outline=INK, w=2 * sc)]
        for j in range(3):
            u = (t * 2.2 + j / 3) % 1.0
            o.append(blob(circle_pts(fx + sx * (10 + 50 * u) * sc * (1 if j % 2 else -0.6), fy - (30 * math.sin(u * math.pi)) * sc, 3 * sc, 6), seed + 30 + j, BONE, 0.2, outline=INK, w=1.2 * sc, opacity=1 - u))
        A["post"] = "".join(o)
        A["focus"] = (fx, fy)

    elif name == "drum":
        ph = t * 2.6
        hl = max(0.0, math.sin(ph * 6.28))
        hr = max(0.0, math.sin(ph * 6.28 + math.pi))
        p = _sit(lean=14, head=10 - 4 * max(hl, hr))
        reach(p, 1, 104, -150 - 46 * hr, lean=14)
        reach(p, -1, 80, -150 - 46 * hl, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="squint", mouth="grin", brow=-6)
        dy = A["dy"]
        lx0 = _W(cx, gy, sc, sx, 50, 0)
        lx1 = _W(cx, gy, sc, sx, 170, 0)
        x0, x1 = min(lx0[0], lx1[0]), max(lx0[0], lx1[0])
        A["pre"] = (rect(x0, gy - 44 * sc, x1, gy - 2 * sc, seed + 3, WOOD, INK, 3.5, 1.2)
                    + blob(circle_pts(lx1[0], gy - 23 * sc, 12 * sc, 12, ry=21 * sc), seed + 4, WOOD_D, 0.5, outline=INK, w=3 * sc))
        o = []
        for side, h in ((1, hr), (-1, hl)):
            hx, hy = _W(cx, gy, sc, sx, (104 if side > 0 else 80), -150 - 46 * h, dy)
            tip = (hx + sx * 40 * sc, hy + (34 - 30 * h) * sc)
            o.append(_bone((hx, hy), tip, sc * 0.7, seed + 10 + side))
            if h < 0.08:
                o.append(_streaks(tip[0], tip[1] + 6 * sc, 3, 24 * sc, seed + 20 + side, sx, gt, 18 * sc, op=0.6))
        A["post"] = "".join(o)
        A["focus"] = (cx + sx * 110 * sc, gy - 40 * sc)

    elif name == "rattle":
        ph = t * 3.4
        sh = math.sin(ph * 6.28)
        bounce = abs(math.sin(ph * 3.14))
        p = pose(la=30, le=60, ll=10 * sh, lk=-14, rl=-10 * sh, rk=-10, lean=-4, head=-10)
        reach(p, 1, 60 + 14 * sh, -318, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -10 * sc * bounce * k
        A["face"] = dict(eyes="closed", mouth="grin", brow=4)
        hx, hy = _W(cx, gy, sc, sx, 60 + 14 * sh, -318, A["dy"])
        A["post"] = (blob(circle_pts(hx + sx * 6 * sc, hy - 26 * sc, 20 * sc, 14, ry=24 * sc), seed + 5, "#d9a441", 0.8, outline=INK, w=3 * sc)
                     + ink([(hx, hy), (hx + sx * 4 * sc, hy - 8 * sc)], 6 * sc, seed + 6, amp=0.3, color=WOOD_D)
                     + _streaks(hx - 30 * sc, hy - 30 * sc, 3, 26 * sc, seed + 7, sx, gt, 24 * sc, op=0.5))

    elif name == "party":
        ph = t * 2.2 + (seed % 7) * 0.13
        s1, s2 = math.sin(ph * 6.28), math.cos(ph * 6.28)
        p = pose(la=150 + 25 * s1, le=30 + 30 * s2, ra=150 - 25 * s1, re=30 - 30 * s2,
                 ll=30 * max(0, s1), lk=-50 * max(0, s1), rl=30 * max(0, -s1), rk=-50 * max(0, -s1),
                 lean=10 * s2, head=-12 + 8 * s1)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -18 * sc * abs(s1) * k
        A["rot"] = 6 * s2 * k
        A["face"] = dict(eyes="closed", mouth="grin", brow=6)
        A["breath"] = 2.0

    elif name == "stencil":
        u = _clamp(t / 2.4, 0, 1)
        p = pose(ll=12, lk=-8, rl=-12, rk=-4, lean=16, head=-4)
        reach(p, 1, 124, -262, lean=16)
        reach(p, -1, 36, -250, lean=16)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o", brow=-4, gaze=(3, 0))
        hx, hy = _W(cx, gy, sc, sx, 150, -272)
        o = []
        if u > 0.25:
            ww = 1.0 if u > 0.4 else (u - 0.25) / 0.15
            for j in range(26):
                a = r.uniform(0, 6.28)
                d = r.uniform(34, 70) * sc
                o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (hx + math.cos(a) * d, hy + math.sin(a) * d * 1.1, r.uniform(2, 5) * sc, OCHRE, 0.75 * ww))
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (hx, hy, 62 * sc, OCHRE, 0.28 * ww))
        # the cheeks puffed: a spray cone from the mouth to the hand
        mx, my = _W(cx, gy, sc, sx, 48, -258)
        if 0.15 < u < 0.95:
            for j in range(8):
                v = (t * 2.5 + j / 8) % 1.0
                o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (mx + (hx - mx) * v + r.uniform(-8, 8) * sc, my + (hy - my) * v + r.uniform(-8, 8) * sc, 3 * sc, OCHRE, 0.8 * (1 - v)))
        A["post"] = "".join(o)
        A["focus"] = (hx, hy)

    elif name == "proud":
        p = pose(ll=8, rl=-8, lean=-8, head=-6)
        reach(p, 1, 40, -130, lean=-8)
        reach(p, -1, -40, -130, lean=-8)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="smile", brow=-4, gaze=(3, -1))
        A["breath"] = 1.6

    elif name == "torchup":
        p = pose(la=10, le=20, ll=4, rl=-4, lean=-8, head=-22)
        reach(p, 1, 46, -330, lean=-8)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="o", brow=10, gaze=(1, -4))
        hx, hy = _W(cx, gy, sc, sx, 46, -330)
        A["post"] = _torch(hx, hy, sc, seed + 5, t)
        A["focus"] = (hx, hy - 60 * sc)

    elif name == "stir":
        ph = t * 1.2
        p = pose(la=60, le=30, ll=100, lk=-118, rl=90, rk=-100, lean=30, head=26)
        reach(p, 1, 116 + 16 * math.cos(ph * 6.28), -132 + 8 * math.sin(ph * 6.28), lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="wavy", brow=12, gaze=(3, 4))
        dy = A["dy"]
        hc = _W(cx, gy, sc, sx, 150, 0)
        A["pre"] = (blob(circle_pts(hc[0], gy - 6 * sc, 62 * sc, 18, ry=14 * sc), seed + 3, "#8f8676", 0.8, outline=INK, w=3 * sc)
                    + blob(circle_pts(hc[0], gy - 8 * sc, 50 * sc, 16, ry=9 * sc), seed + 4, "#c9b27a", 0.8))
        hx, hy = _W(cx, gy, sc, sx, 116 + 16 * math.cos(ph * 6.28), -132 + 8 * math.sin(ph * 6.28), dy)
        o = [ink([(hx, hy), (hc[0] + sx * 10 * sc * math.cos(ph * 6.28), gy - 10 * sc)], 5 * sc, seed + 6, amp=0.3, color=WOOD_D)]
        for j in range(4):
            v = (t * 0.8 + j / 4) % 1.0
            o.append(blob(circle_pts(hc[0] + (j - 1.5) * 18 * sc, gy - (12 + 70 * v) * sc, (3 + 4 * v) * sc, 8), seed + 10 + j, PAPER_LIGHT, 0.3, outline=INK, w=1.5 * sc, opacity=1 - v))
        A["post"] = "".join(o)
        A["focus"] = (hc[0], gy - 20 * sc)

    elif name == "sipbowl":
        u = _clamp(t / 1.0, 0, 1)
        p = pose(ll=4, rl=-4, lean=-2, head=-6 * u)
        reach(p, 1, 44, -238, lean=-2)
        reach(p, -1, 62 if t > 1.2 else 20, -210 if t > 1.2 else -140, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        sour = t > 0.9
        A["face"] = dict(eyes="squint" if sour else "open", mouth="wavy" if sour else "flat", brow=16 if sour else 0)
        bx, by = _W(cx, gy, sc, sx, 50, -246)
        o = [_bowl(bx, by, sc * 0.9, seed + 5, tilt=-sx * 25 * u)]
        if t > 1.2:
            tx, ty = _W(cx, gy, sc, sx, 62, -210)
            o.append(blob(circle_pts(tx, ty, 10 * sc, 10), seed + 7, "#f6e6d2", 0.4, outline=INK, w=2.5 * sc))
            o.append(blob([(tx - 4 * sc, ty - 8 * sc), (tx + 4 * sc, ty - 8 * sc), (tx + 4 * sc, ty - 28 * sc), (tx - 4 * sc, ty - 28 * sc)], seed + 8, "#f6e6d2", 0.3, outline=INK, w=2.5 * sc))
        if sour:
            hx, hy = _W(cx, gy, sc, sx, 0, -290)
            o.append(_drops(hx, hy, sc, seed + 20, t))
        A["post"] = "".join(o)
        A["focus"] = (bx, by)

    elif name == "toast":
        u = ease(_clamp(t / 0.8, 0, 1))
        p = pose(la=20, le=30, ll=4, rl=-4, lean=-4, head=-8 * u)
        reach(p, 1, 40 + 10 * u, -230 - 100 * u, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed" if u > 0.8 else "open", mouth="grin", brow=6)
        bx, by = _W(cx, gy, sc, sx, 40 + 10 * u, -238 - 100 * u)
        o = [_bowl(bx, by, sc, seed + 5)]
        if u > 0.9:
            for j in range(3):
                v = (t * 1.3 + j / 3) % 1.0
                o.append(blob(circle_pts(bx + (j - 1) * 14 * sc, by - (6 + 26 * v) * sc, 4 * sc, 7), seed + 9 + j, FOAM, 0.3, outline=INK, w=1.2 * sc, opacity=1 - v))
        A["post"] = "".join(o)
        A["focus"] = (bx, by)

    elif name == "passout":
        p = pose(la=150, le=20, ra=40, re=30, ll=20, rl=-14, lk=-10, rk=-6, lean=0, head=-8)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = -90 * sx * ease(_clamp(t / 0.7, 0, 1))
        A["pivot"] = "hip"
        A["dy"] = 48 * sc * ease(_clamp(t / 0.7, 0, 1))
        A["free"] = True
        A["face"] = dict(eyes="x", mouth="grin", brow=8)
        hx, hy = _W(cx, gy, sc, sx, -150, -60)
        pot = _W(cx, gy, sc, sx, 150, -22)
        A["pre"] = (blob(circle_pts(pot[0], pot[1], 34 * sc, 14, ry=24 * sc), seed + 4, "#b8653c", 0.8, outline=INK, w=3 * sc)
                    + blob(circle_pts(pot[0] - sx * 36 * sc, pot[1] + 6 * sc, 10 * sc, 10, ry=16 * sc), seed + 5, "#7a3f22", 0.5, outline=INK, w=2.5 * sc)
                    + blob(circle_pts(pot[0] - sx * 70 * sc, gy - 4 * sc, 44 * sc, 14, ry=7 * sc), seed + 6, BEER, 0.6, opacity=0.85))
        if t > 0.7:
            A["post"] = _stars(hx, hy - 6 * sc, sc, seed + 20, t)

    elif name == "harvest":
        ph = t * 1.1
        swing = math.sin(ph * 6.28)
        p = pose(ll=24, lk=-20, rl=-16, rk=-6, lean=34, head=24)
        reach(p, 1, 110 + 30 * swing, -120 - 20 * swing, lean=34)
        reach(p, -1, 90, -150, lean=34)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="flat", brow=-6, gaze=(3, 3))
        o = []
        for j in range(7):
            wx = cx + sx * (70 + 26 * j) * sc
            top = gy - (150 + 10 * math.sin(j * 1.7)) * sc
            o.append(ink([(wx, gy), (wx + 4 * sc, top)], 3 * sc, seed + 30 + j, amp=0.5, color="#b89a3e"))
            o.append(blob(circle_pts(wx + 4 * sc, top - 10 * sc, 6 * sc, 8, ry=16 * sc), seed + 40 + j, "#e0b64a", 0.5, outline=INK, w=1.8 * sc))
        A["pre"] = "".join(o)
        hx, hy = _W(cx, gy, sc, sx, 110 + 30 * swing, -120 - 20 * swing)
        blade = [(hx, hy)] + [(hx + sx * (30 * math.sin(a)) * sc, hy - (30 - 30 * math.cos(a)) * sc) for a in (0.6, 1.2, 1.8, 2.4)]
        A["post"] = ink([(hx, hy), (hx - sx * 6 * sc, hy + 22 * sc)], 6 * sc, seed + 5, amp=0.3, color=WOOD_D) + ink(blade, 5 * sc, seed + 6, amp=0.3, color="#8d8a84")

    elif name == "boardgame":
        ph = (t * 0.6 + (seed % 5) * 0.2) % 1.0
        mv = math.sin(_clamp((ph - 0.6) / 0.4, 0, 1) * math.pi)
        p = _sit(lean=20, head=20)
        reach(p, 1, 96 + 30 * mv, -140 - 30 * mv, lean=20)
        reach(p, -1, 60, -120, lean=20)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        if partner_x is not None:
            A["flip"] = partner_x < cx
        ssx = (-1 if A["flip"] else 1) if A["flip"] is not None else sx
        A["face"] = dict(eyes="squint", mouth="flat", brow=-8, gaze=(2, 4))
        if partner_x is None or cx < partner_x:
            # the one on the left draws the board between them
            mid = (cx + partner_x) / 2 if partner_x is not None else cx + ssx * 160 * sc
            half = min(170 * sc, abs((partner_x or mid) - cx) * 0.55) if partner_x is not None else 150 * sc
            o = [rect(mid - half, gy - 30 * sc, mid + half, gy - 4 * sc, seed + 3, "#d9b27a", INK, 3.5, 1.0)]
            for j in range(10):
                sx0 = mid - half + (j + 0.5) * 2 * half / 10
                o.append(ink([(sx0 - half / 10 + 3, gy - 18 * sc), (sx0 + half / 10 - 3, gy - 18 * sc)], 1.5 * sc, seed + 10 + j, amp=0.2, color=WOOD_D))
                if j % 3 == 0:
                    o.append(blob([(sx0 - 6 * sc, gy - 30 * sc), (sx0 + 6 * sc, gy - 30 * sc), (sx0, gy - 50 * sc)], seed + 30 + j, "#f3eee2" if j % 2 else "#3b3a44", 0.3, outline=INK, w=2 * sc))
            A["pre"] = "".join(o)
        hx, hy = _W(cx, gy, sc, ssx, 96 + 30 * mv, -140 - 30 * mv, A["dy"])
        if mv > 0.05:
            A["post"] = blob([(hx - 6 * sc, hy + 4 * sc), (hx + 6 * sc, hy + 4 * sc), (hx, hy - 16 * sc)], seed + 50, "#3b3a44" if cx < (partner_x or 1e9) else "#f3eee2", 0.3, outline=INK, w=2 * sc)

    elif name == "dice":
        ph = t % 2.2
        throw = _clamp(ph / 0.45, 0, 1)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=24, head=18)
        reach(p, 1, 60 + 70 * ease(throw), -170 + 70 * ease(throw), lean=24)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide" if ph > 0.5 else "squint", mouth="o" if ph > 0.5 else "flat", brow=6, gaze=(3, 4))
        o = []
        if ph > 0.4:
            v = ease(_clamp((ph - 0.4) / 1.0, 0, 1))
            for j in range(4):
                bx = cx + sx * (140 + 150 * v + 26 * j * v) * sc
                by = gy - (10 + 60 * math.sin(v * math.pi) * (1 - v) * (1 + 0.3 * j)) * sc
                rot = v * 400 * (1 + 0.3 * j)
                o.append('<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (rot, bx, by, blob(
                    [(bx - 12 * sc, by - 6 * sc), (bx - 4 * sc, by - 10 * sc), (bx + 4 * sc, by - 6 * sc), (bx + 12 * sc, by - 9 * sc), (bx + 12 * sc, by + 7 * sc),
                     (bx + 4 * sc, by + 9 * sc), (bx - 4 * sc, by + 5 * sc), (bx - 12 * sc, by + 8 * sc)], seed + 20 + j, BONE, 0.3, outline=INK, w=2 * sc)))
            if v < 0.6:
                o.append(_streaks(cx + sx * 150 * sc, gy - 30 * sc, 3, 50 * sc, seed + 40, sx, gt, 20 * sc, op=0.5))
        A["post"] = "".join(o)
        A["focus"] = (cx + sx * 200 * sc, gy - 20 * sc)

    elif name == "ragequit":
        u = _clamp(t / 0.6, 0, 1)
        p = pose(la=40 + 120 * ease(u), le=20, ra=40 + 120 * ease(u), re=20, ll=16, lk=-10, rl=-16, lean=-10 * u, head=-10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o", brow=-18)
        bt = max(0.0, t - 0.3)
        bx = cx + sx * (90 + 60 * bt) * sc
        by = gy - (40 + 420 * bt - 300 * bt * bt) * sc
        rot = sx * bt * 320
        board = rect(bx - 90 * sc, by - 14 * sc, bx + 90 * sc, by + 14 * sc, seed + 5, "#d9b27a", INK, 3.5, 1.0)
        o = ['<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (rot, bx, by, board)]
        for j in range(8):
            a = r.uniform(-2.6, -0.5)
            spd = r.uniform(160, 380)
            px_ = bx + math.cos(a) * spd * bt * sc * (1 if j % 2 else -1)
            py_ = by + math.sin(a) * spd * bt * sc + 260 * bt * bt * sc
            o.append(blob([(px_ - 6 * sc, py_), (px_ + 6 * sc, py_), (px_, py_ - 16 * sc)], seed + 20 + j, "#3b3a44" if j % 2 else "#f3eee2", 0.3, outline=INK, w=2 * sc))
        if bt < 0.4:
            o.append(_streaks(bx, by + 20 * sc, 4, 60 * sc, seed + 40, sx, gt, 40 * sc, op=0.5))
        A["post"] = "".join(o)
        A["free"] = True

    elif name == "joke":
        big = math.sin(t * 1.6)
        p = pose(ll=8, rl=-8, lean=-4, head=-4)
        reach(p, -1, 38, -246, lean=-4)
        p["ra"], p["re"] = 140 + 25 * big, 20 + 20 * big
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="grin", brow=10, gaze=(4, 0))
        tx, ty = _W(cx, gy, sc, sx, 40, -250)
        A["post"] = (rect(tx - 14 * sc, ty - 40 * sc, tx + 14 * sc, ty + 4 * sc, seed + 5, "#c89f6e", INK, 3, 1.0)
                     + "".join(ink([(tx - 8 * sc, ty - 32 * sc + j * 8 * sc), (tx + 8 * sc, ty - 30 * sc + j * 8 * sc)], 1.6 * sc, seed + 10 + j, amp=0.2, color=WOOD_D) for j in range(4)))

    elif name == "bellylaugh":
        sh = math.sin(t * 18)
        p = pose(ll=10, lk=-14, rl=-10, rk=-8, lean=30 + 4 * sh, head=10)
        reach(p, 1, 40, -150, lean=30)
        reach(p, -1, 30, -140, lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 2 * sh * k
        A["face"] = dict(eyes="closed", mouth="grin", brow=12)
        A["breath"] = 2.5
        hx, hy = _W(cx, gy, sc, sx, 30 * 1.6 + 6, -286)
        A["post"] = _drops(hx, hy, sc, seed + 5, t * 1.4)

    elif name == "shywave":
        w = math.sin(t * 7)
        p = pose(la=8, le=90, ll=6, lk=-8, rl=-2, lean=-4, head=12)
        reach(p, 1, 46 + 8 * w, -270, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed" if int(t * 1.2) % 3 == 1 else "open", mouth="smile", brow=10, blush=True)
        hx, hy = _W(cx, gy, sc, sx, 0, -282)
        A["post"] = ('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#e2708c" opacity="0.5"/>' % (hx + sx * 26 * sc, hy + 16 * sc, 10 * sc)
                     + _hearts(hx + sx * 60 * sc, hy - 60 * sc, sc, seed + 20, t, 2))

    elif name == "kiss":
        u = ease(_clamp(t / 1.2, 0, 1))
        p = pose(ll=6, rl=-6, lean=14 * u, head=16 * u)
        reach(p, 1, 60, -200, lean=14 * u)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="o" if u > 0.8 else "smile", brow=8, blush=True)
        if partner_x is not None:
            gap = partner_x - cx
            want = math.copysign(min(abs(gap), 110 * sc), gap)
            A["dx"] = (gap - want) * 0.5 * u
            A["flip"] = gap < 0
            if cx < partner_x and u > 0.6:
                mx = (cx + partner_x) / 2
                A["post"] = _hearts(mx, gy - 330 * sc, sc, seed + 20, t, 3)

    elif name == "mixbowl":
        ph = t * 1.4
        p = pose(ll=6, rl=-6, lean=-10, head=-16)
        reach(p, -1, 56, -170, lean=-10)
        reach(p, 1, 10, -262, lean=-10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="wavy", brow=16)
        bx, by = _W(cx, gy, sc, sx, 64, -176)
        o = [_bowl(bx, by, sc, seed + 5, fill="#6b4a2a")]
        for j in range(3):
            v = (t * 0.7 + j / 3) % 1.0
            xx = bx + (j - 1) * 16 * sc
            o.append(ink([(xx, by - 8 * sc - 90 * v * sc), (xx + 8 * sc, by - 22 * sc - 90 * v * sc), (xx - 4 * sc, by - 38 * sc - 90 * v * sc)], 3 * sc, seed + 10 + j, amp=0.4, color=GREEN_STINK, opacity=1 - v))
        A["post"] = "".join(o)
        A["focus"] = (bx, by)

    elif name in ("soak", "chill"):
        bob = math.sin(t * 1.3)
        p = pose(la=160, le=150, ra=160, re=150, ll=70, lk=-40, rl=60, rk=-30, lean=-16, head=-8)
        if name == "chill":
            p = pose(la=150, le=150, ra=40, re=100, ll=70, lk=-40, rl=60, rk=-30, lean=-16, head=-8)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = (150 + 4 * bob) * sc * k
        A["shadow"] = False
        A["face"] = dict(eyes="closed", mouth="smile", brow=6)
        wy = gy - 70 * sc + 3 * sc * bob
        o = [blob([(cx - 230 * sc, wy), (cx + 230 * sc, wy), (cx + 230 * sc, gy + 60 * sc), (cx - 230 * sc, gy + 60 * sc)], seed + 3, WATER, 1.2, opacity=0.82)]
        for j in range(5):
            xx = cx - 180 * sc + j * 90 * sc
            o.append(ink([(xx - 24 * sc, wy + 3 * sc), (xx, wy - 2 * sc), (xx + 24 * sc, wy + 3 * sc)], 2.5 * sc, seed + 10 + j, amp=0.4, color=WATER_D))
        for j in range(4):
            v = (t * 0.35 + j / 4) % 1.0
            xx = cx + (j - 1.5) * 70 * sc + 16 * math.sin(v * 6 + j) * sc
            o.append(ink([(xx, wy - 10 * sc - 140 * v * sc), (xx + 12 * sc, wy - 40 * sc - 140 * v * sc), (xx - 6 * sc, wy - 70 * sc - 140 * v * sc)], 5 * sc, seed + 20 + j, amp=0.8, color="#ffffff", opacity=0.6 * (1 - v)))
        if name == "chill":
            hx, hy = _W(cx, gy, sc, sx, -16 * 1.6, -282, A["dy"])
            for side in (-1, 1):
                o.append(blob(circle_pts(hx + side * 17 * sc, hy - 4 * sc, 15 * sc, 12, ry=10 * sc), seed + 40 + side, "#25222a", 0.4))
            o.append(ink([(hx - 4 * sc, hy - 6 * sc), (hx + 4 * sc, hy - 6 * sc)], 3 * sc, seed + 43, amp=0.2))
            cxp, cyp = _W(cx, gy, sc, sx, 70, -212, A["dy"])
            o.append(rect(cxp - 12 * sc, cyp - 30 * sc, cxp + 12 * sc, cyp, seed + 44, "#b8653c", INK, 2.5, 0.8))
        A["post"] = "".join(o)
        A["focus"] = (cx, wy - 80 * sc)

    elif name == "smash":
        ph = t % 1.4
        up = _clamp(ph / 0.7, 0, 1)
        down = _clamp((ph - 0.7) / 0.2, 0, 1)
        arm = 60 + 120 * ease(up) - 150 * ease(down)
        p = pose(ll=20, lk=-14, rl=-20, rk=-6, lean=-6 + 30 * down, head=-6 + 16 * down)
        p["ra"], p["re"] = arm, 20
        p["la"], p["le"] = arm - 10, 30
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="o", brow=-16)
        a = math.radians(arm)
        hx = cx + sx * (30 + math.sin(a) * 116) * sc
        hy = gy + (-222 + math.cos(a) * 116) * sc
        tip = (hx + sx * math.sin(a) * 90 * sc, hy + math.cos(a) * 90 * sc)
        o = [ink([(hx, hy), tip], 16 * sc, seed + 5, amp=0.6, color=INK), ink([(hx, hy), tip], 11 * sc, seed + 6, amp=0.6, color=WOOD)]
        if 0.85 < ph < 1.2:
            ix, iy = cx + sx * 190 * sc, gy - 200 * sc
            for j in range(9):
                aa = j * 0.7
                o.append(ink([(ix, iy), (ix + math.cos(aa) * 60 * sc, iy + math.sin(aa) * 60 * sc)], 5 * sc, seed + 20 + j, amp=0.3, color="#f0c95c"))
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#e0563f" opacity="0.5"/>' % (ix, iy, 40 * sc))
        A["post"] = "".join(o)

    elif name == "patpockets":
        ph = t * 3.0
        s1 = math.sin(ph * 6.28)
        p = pose(ll=4, rl=-4, lean=10, head=22)
        reach(p, 1, 34, -128 - 14 * max(0, s1), lean=10)
        reach(p, -1, -34, -128 - 14 * max(0, -s1), lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="o", brow=14, gaze=(0, 4))
        hx, hy = _W(cx, gy, sc, sx, 0, -380)
        q = ink([(hx - 14 * sc, hy - 20 * sc), (hx - 8 * sc, hy - 34 * sc), (hx + 8 * sc, hy - 34 * sc), (hx + 14 * sc, hy - 22 * sc), (hx, hy - 6 * sc), (hx, hy + 6 * sc)], 6 * sc, seed + 5, amp=0.6)
        A["post"] = q + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (hx, hy + 20 * sc, 4 * sc, INK)

    return A
