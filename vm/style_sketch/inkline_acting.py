# -*- coding: utf-8 -*-
"""Acting for the Inkline rig: sustained actions, and a world that reacts.

A pose is a shape. A `[react]` is a flinch on one word. Neither is what a
character does while the narrator says "you slide, then you fly", and the
gap between the words and the picture was the biggest thing wrong with
the first renders. This module fills it:

  action(name, secs, ...)   what the body does at `secs` into the action:
                            the pose to draw, where to draw it (offset,
                            rotation, pivot), whether the hands are free,
                            and any extra ink (a post to hang from, motion
                            streaks, dust).
  drop(...)                 the object that was in the hand, flying off.
  world_back / world_front  the place reacting: things leaving east, wind,
                            a wall of water, dust hanging in the air.
  world_transform           the lurch and the shake of the whole picture.

Everything is a pure function of time and a seed, because beats render out
of order in separate processes. Names and vocabulary: vm/staging.py.
"""
import math
import random

from inkline import (ink, blob, rect, circle_pts, taper, text, INK, INK_SOFT, PAPER_LIGHT, RED,
                     POSES, pose, mix_pose, ease, overshoot, lerp)

BLUE, GREEN, BROWN, FOAM = "#7fb2d8", "#8fbf7a", "#b08a5c", "#f4f6f8"


def _l(a, b, t):
    return a + (b - a) * t


def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _ramp(secs, k=0.35):
    """0..1 with a little overshoot, over the first `k` seconds."""
    return overshoot(_clamp(secs / k, 0.0, 1.0)) if k > 0 else 1.0


# ================================================================== actions
# Each returns a dict:
#   pose      the pose to draw (already mixed from `base` over the ramp)
#   dx, dy    offset of the feet from the mark, design px
#   rot       rotation in degrees, about `pivot`
#   pivot     'feet' | 'hip' | 'hands' - the point the body turns around
#   free      hands are empty (the held object is dropped)
#   shadow    draw the ground shadow
#   walk      a walk phase, or None
#   run       run weight for the walk cycle
#   pre/post  extra svg drawn behind / in front of the body
#   face      overrides for the face dict (eyes, brow, mouth, gaze)
#   flip      True/False to force facing, or None
#   breath    scale for the breathing (0 = frozen)
def _base(base):
    return dict(pose=dict(base), dx=0.0, dy=0.0, rot=0.0, pivot="feet", free=False, shadow=True,
                walk=None, run=0.0, pre="", post="", face={}, flip=None, breath=1.0, alpha=1.0)


def _streaks(x, y, n, length, seed, dirn, gt, spread=90, color=INK_SOFT, w=3.5, op=0.45):
    """Motion lines trailing a thing moving in `dirn`."""
    r = random.Random(seed)
    o = []
    for k in range(n):
        yy = y + r.uniform(-spread, spread)
        ln = length * r.uniform(0.5, 1.0)
        ph = (gt * 9 + k * 1.7) % 1.0
        x0 = x - dirn * (ln * 0.3 + ph * 60)
        o.append(ink([(x0, yy), (x0 - dirn * ln, yy + r.uniform(-4, 4))], w, seed + k, amp=0.6, color=color, opacity=op, sharp=True))
    return "\n".join(o)


def _post(x, gy, sc, seed, bend=0.0, kind="post"):
    """Something to hold on to: a lamppost in town, a tree trunk outside."""
    o = []
    top = gy - 360 * sc
    if kind == "tree":
        o.append(ink([(x, gy), (x + 6 * sc, gy - 150 * sc), (x + bend * 40 * sc, top)], 16 * sc, seed, amp=1.4, color=BROWN))
        o.append(ink([(x, gy), (x + 6 * sc, gy - 150 * sc), (x + bend * 40 * sc, top)], 5 * sc, seed + 1, amp=1.2))
        for k in range(3):
            a = -1.2 + k * 0.9
            o.append(taper((x + 4 * sc, gy - 200 * sc - k * 50 * sc), (x + math.cos(a) * 90 * sc + bend * 60 * sc, gy - 250 * sc - k * 50 * sc + math.sin(a) * 40 * sc),
                           9 * sc, 2 * sc, seed + 2 + k, color=BROWN))
    else:
        o.append(ink([(x - 30 * sc, gy), (x + 30 * sc, gy)], 8 * sc, seed, amp=0.8, sharp=True))
        o.append(ink([(x, gy - 4 * sc), (x + bend * 10 * sc, gy - 200 * sc), (x + bend * 26 * sc, top)], 11 * sc, seed + 1, amp=1.0, sharp=True, color="#3b3a44"))
        o.append(ink([(x + bend * 26 * sc, top), (x + bend * 26 * sc + 60 * sc, top - 26 * sc)], 8 * sc, seed + 2, amp=0.8, sharp=True, color="#3b3a44"))
        o.append(blob(circle_pts(x + bend * 26 * sc + 66 * sc, top - 22 * sc, 18 * sc, 12, ry=13 * sc), seed + 3, "#f6e39a", 1.0, outline=INK, w=4 * sc))
    return "\n".join(o)


def _dust(x, y, sc, seed, gt, n=6, color="#c9bfa8"):
    r = random.Random(seed)
    o = []
    for k in range(n):
        ph = (gt * 2.2 + k * 0.37) % 1.0
        px = x + r.uniform(-70, 70) * sc - ph * 90 * sc
        py = y - ph * 60 * sc + r.uniform(-10, 10) * sc
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (px, py, (5 + 6 * ph) * sc, color, 0.5 * (1 - ph)))
    return "\n".join(o)


def reach(p, side, tx, ty, lean=0.0, bw=1.0):
    """Set the arm on `side` (-1 left, 1 right) so the hand lands on the
    local point (tx, ty) - the rig's own units, x = the figure's right, y
    down, feet at (0, 0). Two-bone IK on the rig's 60 + 56 arm. The pose is
    changed in place; returns the pose."""
    root = (lean * 0.9 + side * 30 * bw, -222.0)
    dx, dy = tx - root[0], ty - root[1]
    L1, L2 = 60.0, 56.0
    d = max(1.0, min(math.hypot(dx, dy), L1 + L2 - 0.5))
    base_a = math.degrees(math.atan2(dx, dy))
    cos_t = _clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1)
    bend = 180.0 - math.degrees(math.acos(cos_t))
    cos_p = _clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)
    phi = math.degrees(math.acos(cos_p))
    best = None
    for a1, a2 in ((base_a - phi, bend), (base_a + phi, -bend)):
        la, le = side * a1, -side * a2
        # elbow position, to prefer the natural one (elbow out and down)
        ex = root[0] + math.sin(math.radians(a1)) * L1
        ey = root[1] + math.cos(math.radians(a1)) * L1
        # the natural arm: elbow bent forward, out from the body, and BELOW the
        # shoulder - a raised elbow reads as a chicken wing
        score = (0 if le >= 0 else 100) + (0 if side * (ex - root[0]) >= -10 else 50) + (0 if ey >= root[1] - 12 else 80)
        if best is None or score < best[0]:
            best = (score, la, le)
    if side < 0:
        p["la"], p["le"] = best[1], best[2]
    else:
        p["ra"], p["re"] = best[1], best[2]
    return p


def action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn=1, sx=1, bg="", partner_x=None, hearth=None):
    """The body at `secs` seconds into action `name`. See the module doc."""
    A = _base(base)
    k = _ramp(secs)
    r = random.Random(seed)
    name = str(name or "")
    # the pleasure pack draws its own actions (inkline_acting_pleasure)
    import inkline_acting_pleasure as _PLA
    if name in _PLA.ACTIONS:
        return _PLA.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    # the afterdeath pack (inkline_acting_afterdeath)
    try:
        import inkline_acting_afterdeath as _ADA
        if name in _ADA.ACTIONS:
            return _ADA.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
    except ImportError:
        pass

    if name == "tumble":
        p = pose(la=125 + 30 * math.sin(secs * 7), le=35, ra=140 + 25 * math.sin(secs * 6 + 1), re=30,
                 ll=35 + 15 * math.sin(secs * 8), lk=-30, rl=-30 + 12 * math.sin(secs * 9), rk=25, lean=8, head=-10)
        A["pose"] = mix_pose(base, p, k)
        rise = DH * 0.24 * ease(min(1.0, secs / 0.55))
        A["dy"] = -rise + 16 * math.sin(secs * 3.1)
        A["dx"] = dirn * _clamp(DW * 0.11 * secs, 0, DW * 0.22) * k
        A["rot"] = k * (dirn * (secs * 150.0) % 360)
        A["pivot"], A["free"], A["shadow"] = "hip", True, False
        A["face"] = dict(eyes="wide", mouth="o", brow=10)
        A["post"] = _streaks(cx + A["dx"], gy - 200 * sc - rise, 5, 140 * sc, seed + 7, dirn, gt, 110 * sc)
        if secs < 0.5:
            A["pre"] = _dust(cx, gy, sc, seed + 9, gt)

    elif name == "hang":
        p = pose(la=175, le=0, ra=175, re=0, ll=25 * math.sin(secs * 6), lk=-20, rl=-25 * math.sin(secs * 6 + 0.4), rk=-15, lean=0, head=-6)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = k * dirn * (-84 + 6 * math.sin(secs * 4.2))
        A["pivot"], A["free"], A["shadow"] = "hands", True, False
        A["face"] = dict(eyes="wide", mouth="o", brow=12)
        A["flip"] = dirn < 0
        bend = 0.15 * k * dirn * (1 + 0.2 * math.sin(secs * 4.2))
        A["pre"] = _post(cx, gy, sc, seed + 3, bend, "tree" if _outdoors(bg) else "post")
        A["post"] = _streaks(cx + dirn * 120 * sc, gy - 330 * sc, 4, 160 * sc, seed + 8, dirn, gt, 40 * sc)

    elif name == "cling":
        p = pose(la=85, le=70, ra=95, re=75, ll=30, lk=-40, rl=-15 * math.sin(secs * 5), rk=-20, lean=10, head=-4)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = k * dirn * (-38 + 4 * math.sin(secs * 5))
        A["pivot"], A["free"], A["shadow"] = "hands", True, False
        A["face"] = dict(eyes="squint", mouth="frown", brow=-10)
        A["flip"] = dirn < 0
        A["pre"] = _post(cx + dirn * 34 * sc, gy, sc, seed + 3, 0.1 * dirn * k, "tree" if _outdoors(bg) else "post")

    elif name == "dragged":
        p = pose(la=165, le=10, ra=160 + 15 * math.sin(secs * 7), re=20, ll=20 * math.sin(secs * 8), lk=-25, rl=-20 * math.sin(secs * 8), rk=-25, lean=0, head=-12)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = k * dirn * (-78 + 3 * math.sin(secs * 6))
        A["pivot"], A["free"] = "feet", True
        A["dx"] = dirn * _clamp(DW * 0.06 * secs, 0, DW * 0.2) + dirn * 60 * sc * k
        A["dy"] = -72 * sc * k
        A["face"] = dict(eyes="squint", mouth="o", brow=-6)
        A["flip"] = dirn < 0
        A["pre"] = _dust(cx + A["dx"] - dirn * 40 * sc, gy, sc, seed + 9, gt, 8)
        A["post"] = _streaks(cx + A["dx"] - dirn * 100 * sc, gy - 40 * sc, 3, 120 * sc, seed + 8, dirn, gt, 25 * sc)

    elif name == "slide":
        p = pose(la=90 + 80 * math.sin(secs * 9), le=20, ra=90 + 80 * math.sin(secs * 9 + 2.1), re=20, ll=38, lk=-10, rl=14, rk=-6, lean=-14, head=-6)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = k * dirn * -24
        A["free"] = True
        A["dx"] = dirn * _clamp(DW * 0.05 * secs, 0, DW * 0.22) * k
        A["face"] = dict(eyes="wide", mouth="o", brow=10)
        A["flip"] = dirn < 0
        A["pre"] = _dust(cx + A["dx"], gy, sc, seed + 9, gt, 7)

    elif name == "crawl":
        # the body pitched forward over the hands, knees under the hips,
        # moving away from the trouble one hand at a time
        ph = secs * 1.5
        p = pose(la=-95 - 18 * math.sin(ph * 6.28), le=-10, ra=95 - 18 * math.sin(ph * 6.28), re=10,
                 ll=45 + 10 * math.sin(ph * 6.28), lk=-95, rl=25 - 10 * math.sin(ph * 6.28), rk=-95, lean=6, head=-30)
        A["pose"] = mix_pose(base, p, k)
        A["flip"] = dirn > 0               # everyone crawls away from the trouble
        A["rot"] = k * (-48 if A["flip"] else 48)
        A["pivot"] = "hip"
        A["dy"] = (-10 * sc + 3 * sc * math.sin(ph * 12.56)) * k
        A["dx"] = -dirn * _clamp(DW * 0.01 * secs, 0, DW * 0.06)
        A["free"] = True
        A["face"] = dict(eyes="squint", mouth="frown", brow=-8, gaze=(0, -3))

    elif name == "brace":
        # leaning into the wind, the forearm across the face, elbow down
        p = pose(ra=-25, re=25, ll=26, lk=-8, rl=-26, rk=-4, lean=-16, head=12)
        reach(p, -1, 30 + 3 * math.sin(secs * 11), -262, lean=-16)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = k * dirn * (-20 + 2.5 * math.sin(secs * 11))
        A["free"] = True
        A["dx"] = dirn * 3 * math.sin(secs * 17) * k
        A["face"] = dict(eyes="squint", mouth="frown", brow=-14)
        A["flip"] = dirn < 0
        A["post"] = _streaks(cx - dirn * 60 * sc, gy - 200 * sc, 6, 220 * sc, seed + 8, dirn, gt, 150 * sc, op=0.3)

    elif name == "cover":
        p = pose(la=150, le=-80, ra=150, re=-80, ll=70, lk=-160, rl=70, rk=-160, lean=12, head=28)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["dx"] = 1.8 * math.sin(secs * 22) * k
        A["free"] = True
        A["face"] = dict(eyes="closed", mouth="frown", brow=14)

    elif name == "stumble":
        d = math.exp(-secs * 0.9)
        p = pose(la=60 + 40 * math.sin(secs * 5), le=30, ra=60 - 40 * math.sin(secs * 5 + 1), re=30, ll=8, rl=-6, lean=10 * math.sin(secs * 4.5) * d * 3, head=6)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = k * 14 * math.sin(secs * 4.5) * d
        A["dx"] = dirn * 30 * sc * math.sin(secs * 2.2) * d * k
        if secs < 1.1:
            A["walk"] = (secs * 2.6) % 1.0
        A["face"] = dict(eyes="wide", mouth="o", brow=8)

    elif name == "cower":
        # shrinking: knees bent, shoulders up, both hands over the head
        p = pose(la=150, le=-80, ra=150, re=-80, ll=24, lk=-40, rl=-20, rk=-36, lean=10, head=22)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 14 * sc * k
        A["dx"] = 2.2 * math.sin(secs * 26) * k
        A["free"] = True
        A["face"] = dict(eyes="wide", mouth="wavy", brow=14)

    elif name == "holdon":
        p = pose(la=30, le=30, ra=68, re=-38, ll=6, rl=6, lean=14, head=6)
        A["pose"] = mix_pose(base, p, k)
        A["free"] = True
        A["dx"] = 2 * math.sin(secs * 19) * k
        if partner_x is not None:
            # move toward each other until an arm's length apart
            gap = partner_x - cx
            want = math.copysign(min(abs(gap), 200 * sc), gap)
            A["dx"] += (gap - want) * 0.5 * k
            A["flip"] = gap < 0
        A["face"] = dict(eyes="closed", mouth="frown", brow=12)

    elif name == "listen":
        # a hand cupped to the ear: the elbow stays DOWN, the forearm folds up
        p = pose(la=8, le=10, ll=2, rl=2, lean=-3, head=-14)
        reach(p, 1, 44, -262, lean=-3)
        A["pose"] = mix_pose(base, p, k)
        A["breath"] = 0.15
        A["face"] = dict(eyes="open", mouth="flat", brow=6, gaze=(0, -3))

    elif name == "flee":
        A["walk"] = (secs * 2.8) % 1.0
        A["run"] = 1.0
        A["pose"] = dict(POSES["run"])
        A["pose"]["run"] = 1.0
        A["dx"] = -dirn * _clamp(DW * 0.09 * secs, 0, DW * 0.28)
        A["free"] = True
        A["flip"] = dirn > 0
        A["face"] = dict(eyes="wide", mouth="o", brow=8)
        A["post"] = _dust(cx + A["dx"] + dirn * 40 * sc, gy, sc, seed + 9, gt, 5)

    elif name == "float":
        p = pose(la=60, le=30, ra=55, re=35, ll=15, lk=-20, rl=-10, rk=-12, lean=4, head=-6)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = (-90 * sc - 24 * sc * math.sin(secs * 1.5)) * k
        A["rot"] = 10 * math.sin(secs * 1.1) * k
        A["pivot"], A["free"], A["shadow"] = "hip", True, False
        A["face"] = dict(eyes="wide", mouth="o", brow=4)

    elif name == "sink":
        p = pose(la=172, le=4, ra=170, re=6, ll=10, rl=-10, lean=0, head=-16)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = _clamp(70 * sc * secs, 0, 210 * sc) * k
        A["free"], A["shadow"] = True, False
        A["face"] = dict(eyes="closed", mouth="o", brow=10)

    elif name == "thrust":
        # a spear jab: lunge forward, back arm braced, then recover
        ph = _clamp(secs / 0.9, 0, 1)
        lunge = math.sin(ph * math.pi)
        p = pose(la=-30 - 60 * lunge, le=20, ra=95 + 30 * lunge, re=10, ll=35 * lunge, lk=-30 * lunge, rl=-25 * lunge, rk=0, lean=8 + 18 * lunge, head=4)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = (-1 if sx < 0 else 1) * 70 * sc * lunge * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-12)
        A["prop_rot"] = -78 * sx * (0.3 + 0.7 * lunge)
        if 0.25 < ph < 0.6:
            A["post"] = _streaks(cx + A["dx"] + sx * 120 * sc, gy - 210 * sc, 3, 90 * sc, seed + 8, -sx, gt, 20 * sc, op=0.35)

    elif name == "throw":
        # wind up, then the arm comes over and the thing in the hand leaves
        ph = _clamp(secs / 1.0, 0, 1)
        arm = -120 + 250 * ease(ph)
        p = pose(la=25, le=20, ra=arm, re=10, ll=20 * ph, lk=-10 * ph, rl=-20 * ph, rk=0, lean=-10 + 26 * ph, head=-4)
        A["pose"] = mix_pose(base, p, k)
        A["free"] = ph > 0.55                  # the spear leaves the hand at the top of the arc
        A["prop_rot"] = -60 * sx
        A["face"] = dict(eyes="squint", mouth="o", brow=-8)

    elif name == "limp":
        # walking on a leg that will not hold weight: a hitch every stride
        ph = (secs * 1.3) % 1.0
        hitch = max(0.0, math.sin(ph * 2 * math.pi))
        p = pose(la=40, le=60, ra=10, re=95, ll=18 * math.sin(ph * 6.28), lk=-10, rl=30 - 30 * hitch, rk=-40 * hitch, lean=10 + 8 * hitch, head=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 6 * sc * hitch
        A["dx"] = -dirn * _clamp(28 * sc * secs, 0, DW * 0.12)
        A["flip"] = dirn > 0
        A["face"] = dict(eyes="squint", mouth="frown", brow=8)

    elif name == "tend":
        # kneeling at the fire, one hand feeding it
        ph = secs * 1.1
        p = pose(la=55 + 25 * math.sin(ph * 6.28), le=30, ra=15, re=40, ll=100, lk=-118, rl=90, rk=-100, lean=22, head=18)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k                  # kneeling: the hips come down to the ground
        if hearth is not None:
            # kneel beside the fire, facing it
            side = -1 if hearth[0] < cx else 1
            A["flip"] = side < 0
            A["dx"] = (hearth[0] - side * 120 * sc - cx) * k
        A["face"] = dict(eyes="open", mouth="flat", brow=2, gaze=(2, 3))

    elif name == "track":
        # crouched over the ground, reading it: head down, a hand near the prints
        ph = secs * 0.9
        p = pose(la=70, le=10, ra=30 + 10 * math.sin(ph * 6.28), re=60, ll=100, lk=-118, rl=90, rk=-100, lean=30, head=32)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-6, gaze=(2, 3))

    elif name == "brush":
        # bent over the bench, sweeping dust off something small
        ph = secs * 2.4
        p = pose(la=60 + 12 * math.sin(ph * 6.28), le=45, ra=75 - 12 * math.sin(ph * 6.28), re=40, ll=2, rl=2, lean=20, head=26)
        A["pose"] = mix_pose(base, p, k)
        A["hold_name"] = "flake"
        A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(0, 3))

    elif name == "eat":
        ph = secs * 0.8
        up = max(0.0, math.sin(ph * 6.28))
        p = pose(la=20, le=40, ra=60 + 70 * up, re=110 + 30 * up, ll=88, lk=-168, rl=80, rk=-160, lean=6, head=8 - 6 * up)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k                 # on the ground, like the sit pose
        A["face"] = dict(eyes="squint", mouth="smile" if up < 0.5 else "o", brow=-2)

    elif name == "fall":
        # one bad step: a lurch, then down on the ground, a hand to the leg
        ph = _clamp(secs / 0.7, 0, 1)
        if ph < 1:
            p = pose(la=60 + 60 * ph, le=20, ra=-20 - 40 * ph, re=30, ll=30 * ph, lk=-40 * ph, rl=-20 * ph, rk=0, lean=14 + 30 * ph, head=10)
            A["pose"] = mix_pose(base, p, k)
            A["rot"] = 40 * ease(ph) * sx
            A["dy"] = -10 * sc * ph
        else:
            hurt = 0.4 + 0.6 * _clamp((secs - 0.7) / 0.5, 0, 1)
            p = pose(la=120, le=-40, ra=40 + 30 * hurt, re=-70 * hurt, ll=60, lk=-110, rl=15, rk=-20, lean=10, head=20)
            A["pose"] = mix_pose(base, p, 1.0)
            A["rot"] = 40 * sx + 40 * sx * hurt       # on the ground, propped on one arm
            A["pivot"] = "hip"
            A["dy"] = -10 * sc + (118 - 40) * sc * hurt
            A["shadow"] = True
        A["free"] = True
        A["face"] = dict(eyes="squint", mouth="o", brow=14)
        if 0.3 < secs < 1.0:
            A["pre"] = _dust(cx + sx * 40 * sc, gy, sc, seed + 9, gt, 6)

    elif name == "knap":
        # crouched; the core held low in the left hand, the hammer stone in
        # the right coming down on it; on each blow a flake leaps off the
        # point where they meet
        ph = (secs * 1.4) % 1.0
        strike = 1.0 - _clamp(ph / 0.18, 0, 1) if ph < 0.18 else _clamp((ph - 0.18) / 0.82, 0, 1)
        raise_ = 1.0 - strike
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=26, head=28)
        core_l = (42.0, -82.0 - 56.0)                          # the core, held in front at knee height
        reach(p, -1, core_l[0] - 6, core_l[1] + 4, lean=26)
        reach(p, 1, core_l[0] + 10, core_l[1] - 16 - 64 * raise_, lean=26)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["hold_name"] = "stone"
        A["hold_left"] = "flake"
        A["face"] = dict(eyes="squint", mouth="flat", brow=-8, gaze=(1, 3))
        fx_, fy_ = cx + sx * core_l[0] * sc, gy + (core_l[1] + 82) * sc
        A["focus"] = (fx_, fy_)
        A["contact"] = (fx_, fy_ - 10 * sc)
        if ph < 0.25:
            u = ph / 0.25
            A["post"] = (blob([(fx_ + sx * (20 + 90 * u) * sc, fy_ - 60 * u * sc), (fx_ + sx * (34 + 90 * u) * sc, fy_ - (72 * u + 8) * sc),
                               (fx_ + sx * (28 + 90 * u) * sc, fy_ - (58 * u + 16) * sc)], seed + 5, "#b9b2a3", 0.6, outline=INK, w=2.5)
                         + "".join(ink([(fx_ + sx * 10 * sc * (1 + j), fy_ - 6 * sc), (fx_ + sx * (26 + 10 * j) * sc * (1 + u), fy_ - (14 + 8 * j) * sc * (1 + u))],
                                       2.5, seed + 10 + j, amp=0.3, color="#c9a227", opacity=1 - u, sharp=True) for j in range(3)))

    elif name == "give":
        # handing something to the person beside them: face them, arm out
        p = pose(la=15, le=20, ra=80, re=-10, ll=6, rl=6, lean=10, head=6)
        A["pose"] = mix_pose(base, p, k)
        if partner_x is not None:
            gap = partner_x - cx
            A["flip"] = gap < 0
            want = math.copysign(min(abs(gap), 210 * sc), gap)
            A["dx"] = (gap - want) * 0.5 * k
        A["hold_name"] = "snack"
        A["face"] = dict(eyes="open", mouth="smile", brow=-2)

    elif name == "gather":
        # kneeling at a low bush, one hand picking, the other holding the find
        ph = secs * 0.9
        rch = max(0.0, math.sin(ph * 6.28))
        p = pose(la=60 + 40 * rch, le=20 + 30 * rch, ra=25, re=95, ll=100, lk=-118, rl=90, rk=-100, lean=24 + 8 * rch, head=26)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["hold_left"] = "snack"
        A["face"] = dict(eyes="open", mouth="smile", brow=-2, gaze=(2, 3))
        A["pre"] = _bush(cx + sx * 150 * sc, gy, sc, seed + 21)

    elif name == "carry":
        # everything you own on your back: bent under a bundle, slow steps
        p = pose(la=30, le=70, ra=40, re=80, ll=14, rl=-10, lean=26, head=14)
        A["pose"] = mix_pose(base, p, k)
        A["walk"] = (secs * 1.1) % 1.0
        A["dx"] = -dirn * _clamp(30 * sc * secs, 0, DW * 0.12)
        A["flip"] = dirn > 0
        A["face"] = dict(eyes="squint", mouth="frown", brow=6)
        bx = cx + A["dx"] + (1 if A["flip"] else -1) * 44 * sc
        A["pre"] = _bundle(bx, gy - 236 * sc, sc, seed + 22)      # behind the body: it is on the back

    elif name == "enter":
        # walking in from the edge of the frame to where they stand
        u = ease(_clamp(secs / 1.6, 0, 1))
        far = -sx * (DW * 0.55)
        A["dx"] = far * (1 - u)
        A["walk"] = (secs * 1.6) % 1.0 if u < 1 else None
        A["flip"] = sx < 0
        A["shadow"] = True
        if u < 1:
            p = pose(la=35, le=40, ra=-25, re=30, ll=10, rl=-10, lean=6, head=2)
            A["pose"] = mix_pose(base, p, k * (1 - u))
        else:
            A["pose"] = dict(base)

    elif name == "help":
        # holding up the person beside them: an arm across, matching their limp
        ph = (secs * 1.3) % 1.0
        hitch = max(0.0, math.sin(ph * 2 * math.pi))
        p = pose(la=20, le=40, ra=95, re=-20, ll=18 * math.sin(ph * 6.28), lk=-10, rl=6, rk=0, lean=8, head=8)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 4 * sc * hitch
        A["dx"] = -dirn * _clamp(28 * sc * secs, 0, DW * 0.12)
        if partner_x is not None:
            gap = partner_x - cx
            want = math.copysign(min(abs(gap), 120 * sc), gap)
            A["dx"] += (gap - want) * 0.6 * k
        A["flip"] = dirn > 0
        A["free"] = True
        A["face"] = dict(eyes="open", mouth="flat", brow=6)

    elif name == "watch":
        # crouched beside somebody working, chin on a hand, learning
        p = pose(la=70, le=10, ra=110, re=140, ll=100, lk=-118, rl=90, rk=-100, lean=12, head=10)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        if partner_x is not None:
            gap = partner_x - cx
            A["flip"] = gap < 0
            want = math.copysign(min(abs(gap), 170 * sc), gap)
            A["dx"] = (gap - want) * 0.5 * k
        A["face"] = dict(eyes="wide", mouth="smile", brow=2, gaze=(3, 2))

    elif name == "drink":
        # crouched at the water's edge, a cupped hand going down and up to the mouth
        ph = secs * 0.9
        up = max(0.0, math.sin(ph * 6.28))
        p = pose(la=60, le=20, ra=40 + 90 * up, re=40 + 80 * up, ll=100, lk=-118, rl=90, rk=-100, lean=26 - 10 * up, head=22 - 12 * up)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="o" if up > 0.5 else "flat", brow=-2, gaze=(2, 3))
        if up > 0.6:
            A["post"] = "".join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.8"/>'
                                % (cx + sx * (70 - 20 * j) * sc, gy - 190 * sc + j * 14 * sc, 3 * sc, BLUE) for j in range(3))

    elif name == "sick":
        # hunched, a hand on the belly, the other over the mouth, a shake
        p = pose(la=40, le=95, ra=110, re=120, ll=14, lk=-14, rl=-6, lean=24, head=24)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 2.5 * math.sin(secs * 21) * k
        A["dy"] = 14 * sc * k
        A["face"] = dict(eyes="closed", mouth="wavy", brow=16)
        A["breath"] = 2.0
        if 0.4 < (secs % 1.6) < 0.9:
            A["post"] = "".join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#8fbf7a" opacity="%.2f"/>'
                                % (cx + sx * (50 + 30 * j) * sc, gy - 250 * sc + 20 * j * sc, (5 - j) * sc, 0.7 - 0.2 * j) for j in range(3))

    elif name == "firedrill":
        # crouched over a board; BOTH hands on the drill (the arms are solved
        # so the hands land on it), the hands running down the stick and
        # back up; smoke and, with [world] ember, the coal at the point where
        # the drill meets the board
        ph = (secs * 1.6) % 1.0
        down = 0.5 - 0.5 * math.cos(ph * 2 * math.pi)        # 0 top .. 1 bottom of the stroke
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=32, head=30)
        bx_l, by_l = 48.0, -82.0                               # board contact, local (the body is 82 lower)
        top_l = by_l - 150.0
        hy = by_l - 20 - (1 - down) * 70                       # the hands slide down the stick
        reach(p, -1, bx_l - 2, hy - 22, lean=32)
        reach(p, 1, bx_l + 2, hy, lean=32)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="frown", brow=-12, gaze=(2, 4))
        bx, by = cx + sx * bx_l * sc, gy - 4 * sc
        board = ink([(bx - 30 * sc, by), (bx + sx * 110 * sc, by)], 11 * sc, seed + 31, amp=0.5, color="#8a6a4a", sharp=True)
        board += '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#4a3626"/>' % (bx, by - 4 * sc, 9 * sc, 4 * sc)
        stick = ink([(bx, by - 4 * sc), (bx + sx * 3 * sc * math.sin(secs * 40), gy + (top_l + 82) * sc)], 7 * sc, seed + 32, amp=0.4, color="#6b5238", sharp=True)
        A["pre"] = board
        A["focus"] = (bx, gy - 60 * sc)
        A["contact"] = (bx, by - 4 * sc)
        sm = ""
        if secs > 1.2:
            u = _clamp((secs - 1.2) / 3.0, 0, 1)
            for j_ in range(4):
                pp = ((gt * 0.5 + j_ * 0.25) % 1.0)
                sm += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#c9c2b2" opacity="%.2f"/>' % (
                    bx + 8 * math.sin(pp * 6 + j_) * sc, by - 8 * sc - pp * 70 * sc * u, (2 + 9 * pp) * sc, 0.5 * u * (1 - pp))
        # the stick goes in FRONT of the body, and the hands are drawn again
        # on top of it, gripping - so the grip is what the viewer sees
        A["after"] = lambda hands, skin, stick=stick, sm=sm, sc=sc, seed=seed: stick + sm + hands_on(hands, skin, sc, seed)

    elif name == "dig":
        # crouched, a hand scooping down into a hole and flinging the dirt back
        ph = (secs * 1.4) % 1.0
        down = math.sin(ph * math.pi)
        p = pose(la=60, le=30, ll=100, lk=-118, rl=90, rk=-100, lean=22 + 14 * down, head=28)
        # the right hand goes down into the hole and comes back up to the pile
        reach(p, 1, 84 - 30 * (1 - down), -82 - 4 - 70 * (1 - down), lean=22 + 14 * down)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-6, gaze=(2, 3))
        hx = cx + sx * 80 * sc
        A["pre"] = blob(circle_pts(hx, gy - 2 * sc, 44 * sc, 12, ry=14 * sc), seed + 33, "#6e5a44", 1.4, outline=INK, w=3)
        A["pre"] += blob(circle_pts(hx + sx * 60 * sc, gy - 8 * sc, 30 * sc, 10, ry=16 * sc), seed + 34, "#a08868", 1.4, outline=INK, w=3)
        if 0.5 < ph < 0.9:
            A["post"] = _dust(hx + sx * 30 * sc, gy - 30 * sc, sc, seed + 35, gt, 4, "#a08868")

    elif name == "fish":
        # standing at the edge, the spear angled down at the water, a jab now and then
        ph = (secs * 0.7) % 1.0
        jab = max(0.0, math.sin(ph * math.pi * 2)) if ph < 0.5 else 0.0
        p = pose(la=-40 - 30 * jab, le=20, ra=30 + 20 * jab, re=40, ll=22 * jab, lk=-16 * jab, rl=-10, lean=14 + 16 * jab, head=26)
        A["pose"] = mix_pose(base, p, k)
        A["hold_name"] = "spear"
        A["prop_rot"] = -sx * (120 + 20 * jab)
        A["face"] = dict(eyes="squint", mouth="flat", brow=-8, gaze=(2, 4))
        A["focus"] = (cx + sx * 150 * sc, gy - 30 * sc)
        # the fish, just under the surface ahead, darting off when the spear comes down
        away = _clamp((jab - 0.5) / 0.5, 0, 1) if jab > 0.5 else 0.0
        water_y = DH * 0.72 if any(w in str(bg) for w in ("river", "creek", "lake", "beach")) else gy - 22 * sc
        fxx, fyy = cx + sx * (190 + 120 * away) * sc, water_y + 8 * sc * math.sin(secs * 5)
        A["focus"] = (cx + sx * 150 * sc, water_y)
        A["post"] = (blob([(fxx - 22 * sc, fyy), (fxx + 4 * sc, fyy - 8 * sc), (fxx + 22 * sc, fyy), (fxx + 4 * sc, fyy + 8 * sc)], seed + 41, "#7fa8b8", 0.6, outline=INK, w=2.5)
                     + blob([(fxx - 22 * sc, fyy), (fxx - 34 * sc, fyy - 9 * sc), (fxx - 34 * sc, fyy + 9 * sc)], seed + 42, "#7fa8b8", 0.4, outline=INK, w=2.5))
        if jab > 0.7:
            A["post"] += "".join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.7"/>'
                                % (cx + sx * (150 + 20 * j) * sc, gy - 20 * sc - (10 + 8 * j) * sc, 4 * sc, BLUE) for j in range(4))

    elif name == "sew":
        # sitting on the ground, a hide across the lap, one arm drawing the thread up
        ph = (secs * 1.1) % 1.0
        pull = math.sin(ph * math.pi)
        p = pose(la=50, le=80, ra=50 + 90 * pull, re=60 - 30 * pull, ll=88, lk=-168, rl=80, rk=-160, lean=12, head=22)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(1, 3))
        A["post"] = blob([(cx - 60 * sc, gy - 120 * sc), (cx + sx * 90 * sc, gy - 128 * sc), (cx + sx * 100 * sc, gy - 80 * sc), (cx - 50 * sc, gy - 70 * sc)],
                         seed + 36, "#a98a63", 1.6, outline=INK, w=3.5)
        A["post"] += ink([(cx + sx * 40 * sc, gy - 118 * sc), (cx + sx * (60 + 40 * pull) * sc, gy - (150 + 110 * pull) * sc)], 2 * sc, seed + 37, amp=0.3, color=INK_SOFT)

    elif name == "huddle":
        # everyone sits close, shoulder to shoulder, arms wrapped round themselves
        p = pose(la=90, le=120, ra=90, re=120, ll=88, lk=-168, rl=80, rk=-160, lean=8, head=14)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        A["dx"] = 1.5 * math.sin(secs * 18) * k
        if partner_x is not None:
            gap = partner_x - cx
            want = math.copysign(min(abs(gap), 150 * sc), gap)
            A["dx"] += (gap - want) * 0.5 * k
        A["face"] = dict(eyes="closed", mouth="flat", brow=6)
        A["breath"] = 1.6

    elif name == "hurtsit":
        # on the ground, one leg straight out toward whoever is helping, a
        # hand back on the ground, the face turned to the foot
        p = pose(la=-60, le=-10, ra=70, re=20, ll=88, lk=-168, rl=96, rk=-8, lean=10, head=26)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 102 * sc * k
        if partner_x is not None:
            A["flip"] = partner_x < cx                          # the leg points at the helper
        A["face"] = dict(eyes="squint", mouth="frown", brow=12, gaze=(3, 4))
        A["focus"] = (cx + sx * 90 * sc, gy - 8 * sc)

    elif name == "dress":
        # kneeling at the hurt person's foot, both hands on it, looking at it
        ph = secs * 1.3
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=38, head=34)
        foot_l = (58.0, -82.0 - 6.0)                            # the foot, on the ground in front
        reach(p, -1, foot_l[0] - 8 + 4 * math.sin(ph * 6.28), foot_l[1] - 6, lean=38)
        reach(p, 1, foot_l[0] + 6, foot_l[1] - 14 + 4 * math.cos(ph * 6.28), lean=38)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        if partner_x is not None:
            gap = partner_x - cx
            A["flip"] = gap < 0
            want = math.copysign(min(abs(gap), 132 * sc), gap)
            A["dx"] = (gap - want) * 0.7 * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(3, 5))
        fx_, fy_ = cx + A["dx"] + sx * foot_l[0] * sc, gy - 10 * sc
        A["focus"] = (fx_, fy_)
        # a pad of moss on the foot once the hands have been there a moment
        if secs > 0.8:
            A["post"] = blob(circle_pts(fx_, fy_ - 6 * sc, 16 * sc, 10, ry=9 * sc), seed + 38, "#7a9a5a", 0.8, outline=INK, w=2.5)

    elif name == "wake":
        # flat on the ground, then up on one arm, then sitting, rubbing the head
        u = ease(_clamp(secs / 1.8, 0, 1))
        p = pose(la=120 - 60 * u, le=-40 + 100 * u, ra=40, re=-70 + 40 * u, ll=60 + 28 * u, lk=-110 - 58 * u, rl=15 + 65 * u, rk=-20 - 140 * u, lean=10, head=20 - 10 * u)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = 80 * sx * (1 - u)
        A["pivot"] = "hip"
        A["dy"] = 78 * sc * (1 - u) + 102 * sc * u
        A["free"] = u < 0.6
        A["face"] = dict(eyes="squint" if u < 0.7 else "wide", mouth="o", brow=8)

    elif name == "ghost":
        # there, and not there: the same figure at a third of the ink
        A["pose"] = dict(base)
        A["alpha"] = 0.34
        A["shadow"] = False
        A["breath"] = 0.5

    # ---- the cold. Every one of these puts the body in touch with the
    # place: the hands on the ice, the breath in the air, the snow picked up.
    elif name == "shiver":
        # arms wrapped tight, knees together, the whole body trembling
        tr = math.sin(secs * 23) * k
        p = pose(ll=4, lk=-2, rl=-4, rk=-2, lean=6 + 1.5 * tr, head=10)
        # each hand grips the opposite upper arm: hugging himself
        reach(p, 1, -34, -212, lean=6)
        reach(p, -1, 34, -206, lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["dx"] = 2.2 * tr
        A["rot"] = 1.2 * tr
        A["face"] = dict(eyes="squint", mouth="frown", brow=10)
        A["post"] = _breath(cx + sx * 26 * sc, gy - 250 * sc, sc, seed + 44, gt, sx)

    elif name == "breath":
        # both hands cupped to the mouth, a cloud of breath on every out-breath
        p = pose(ll=2, rl=2, lean=2, head=6)
        reach(p, 1, 14, -262, lean=2)
        reach(p, -1, -14 + 8, -262, lean=2)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="closed", mouth="o", brow=4)
        A["post"] = _breath(cx + sx * 20 * sc, gy - 258 * sc, sc, seed + 45, gt, sx, big=True)
        A["focus"] = (cx + sx * 30 * sc, gy - 258 * sc)

    elif name == "touch":
        # a hand laid flat on the ice ahead; frost crystals under the palm
        tx, ty = 96 + 4 * math.sin(secs * 2), -210
        p = pose(la=20, le=10, ll=6, rl=-4, lean=8, head=4)
        reach(p, 1, tx, ty, lean=8)
        A["pose"] = mix_pose(base, p, k)
        hx, hy = cx + sx * tx * sc, gy + ty * sc
        A["contact"] = (hx, hy)
        A["focus"] = (hx, hy)
        A["face"] = dict(eyes="wide", mouth="o", brow=4, gaze=(3, 0))
        r2 = random.Random(seed + 46)
        # the ice itself: a standing block in front of him, the hand flat on its face
        bx0, bx1 = hx - 6 * sc, hx + 150 * sc if sx > 0 else hx - 150 * sc
        x_lo, x_hi = min(bx0, bx1), max(bx0, bx1)
        A["pre"] = blob([(x_lo, gy), (x_hi, gy), (x_hi + 6 * sc, hy - 70 * sc), (x_lo + 10 * sc, hy - 50 * sc)], seed + 56, "#cfe4ef", 1.2, outline=INK, w=4, sharp=True)
        A["pre"] += ink([(x_lo + 30 * sc, hy - 30 * sc), (x_lo + 70 * sc, gy - 60 * sc)], 2.5 * sc, seed + 57, amp=0.6, color="#9fc3d6", opacity=0.8)
        A["pre"] += ink([(x_lo + 80 * sc, hy - 44 * sc), (x_lo + 110 * sc, gy - 30 * sc)], 2.5 * sc, seed + 58, amp=0.6, color="#9fc3d6", opacity=0.8)
        o = []
        for j in range(8):
            a = r2.uniform(0, math.tau)
            L = (18 + 26 * ease(_clamp(secs / 1.2, 0, 1))) * sc
            o.append(ink([(hx, hy), (hx + math.cos(a) * L, hy + math.sin(a) * L)], 2 * sc, seed + 47 + j, amp=0.4, color="#ffffff", opacity=0.9, sharp=True))
        A["post"] = "".join(o)

    elif name == "scoop":
        # kneeling, both hands into the snow, lifting a double handful and letting it fall
        ph = (secs * 0.8) % 1.0
        up = math.sin(ph * math.pi)
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=24 - 10 * up, head=22 - 8 * up)
        reach(p, 1, 70 - 20 * up, -70 - 140 * up, lean=24 - 10 * up)
        reach(p, -1, 50 - 20 * up, -70 - 140 * up, lean=24 - 10 * up)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="open", mouth="smile" if up > 0.5 else "flat", brow=0, gaze=(2, 3))
        hx = cx + sx * 60 * sc
        A["pre"] = blob(circle_pts(hx, gy - 6 * sc, 60 * sc, 12, ry=18 * sc), seed + 48, "#fbfbf8", 1.6, outline=INK, w=3)
        hy = gy - (70 + 140 * up) * sc
        A["post"] = blob(circle_pts(hx, hy - 8 * sc, 22 * sc, 10, ry=12 * sc), seed + 49, "#ffffff", 1.0, outline=INK, w=2.5)
        if up > 0.6:
            A["post"] += "".join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff" stroke="%s" stroke-width="1"/>' % (hx + (j - 2) * 12 * sc, hy + (j % 3) * 14 * sc + 10 * sc, 3.5 * sc, INK_SOFT) for j in range(5))
        A["contact"] = (hx, hy)

    elif name == "pickup":
        # crouched on the dry riverbed, picking something up and holding it to the light
        ph = _clamp(secs / 1.6, 0, 1)
        up = ease(ph)
        p = pose(la=60, le=30, ll=100, lk=-118, rl=90, rk=-100, lean=26 - 16 * up, head=24 - 30 * up)
        reach(p, 1, 80 - 30 * up, -60 - 190 * up, lean=26 - 16 * up)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="wide", mouth="o" if up > 0.7 else "flat", brow=4, gaze=(2, 3 - 5 * up))
        ox, oy = cx + sx * (80 - 30 * up) * sc, gy - (60 + 190 * up) * sc
        A["contact"] = (ox, oy)
        A["focus"] = (ox, oy)
        A["pre"] = "".join(blob(circle_pts(cx + sx * (30 + j * 40) * sc, gy - 4 * sc, 14 * sc, 8, ry=6 * sc), seed + 50 + j, "#b9ad8c", 1.0, outline=INK, w=2.5) for j in range(3))
        A["post"] = (blob([(ox - 10 * sc, oy - 6 * sc), (ox + 10 * sc, oy - 6 * sc), (ox + 8 * sc, oy + 26 * sc), (ox - 8 * sc, oy + 26 * sc)], seed + 53, "#5f8f6a", 0.8, outline=INK, w=2.5)
                     + rect(ox - 5 * sc, oy - 16 * sc, ox + 5 * sc, oy - 6 * sc, seed + 54, "#5f8f6a", INK, 2))

    elif name == "push":
        # leaning into something heavy ahead, both hands on it, feet dug in
        ph = math.sin(secs * 4)
        p = pose(ll=-30, lk=-10, rl=36, rk=-30, lean=38 + 2 * ph, head=-4)
        reach(p, 1, 118, -118, lean=38)
        reach(p, -1, 106, -126, lean=38)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="frown", brow=-14)
        A["contact"] = (cx + sx * 66 * sc, gy - 112 * sc)
        # the thing being pushed: a stalled car, snow on its roof, right at the hands
        kx = cx + sx * 62 * sc
        car = [(kx, gy), (kx, gy - 96 * sc), (kx + sx * 50 * sc, gy - 104 * sc), (kx + sx * 90 * sc, gy - 170 * sc), (kx + sx * 230 * sc, gy - 170 * sc), (kx + sx * 280 * sc, gy - 104 * sc), (kx + sx * 340 * sc, gy - 96 * sc), (kx + sx * 340 * sc, gy)]
        A["pre"] = blob(car, seed + 58, "#5b8db8", 1.8, outline=INK, w=5, sharp=True)
        A["pre"] += blob([(kx + sx * 100 * sc, gy - 104 * sc), (kx + sx * 110 * sc, gy - 156 * sc), (kx + sx * 220 * sc, gy - 156 * sc), (kx + sx * 260 * sc, gy - 104 * sc)], seed + 59, "#cfe6f2", 1.2, outline=INK, w=4, sharp=True)
        A["pre"] += blob([(kx + sx * 84 * sc, gy - 170 * sc), (kx + sx * 236 * sc, gy - 170 * sc), (kx + sx * 226 * sc, gy - 188 * sc), (kx + sx * 160 * sc, gy - 196 * sc), (kx + sx * 94 * sc, gy - 186 * sc)], seed + 60, "#fbfbf8", 1.4, outline=INK, w=3)
        for wx in (kx + sx * 70 * sc, kx + sx * 275 * sc):
            A["pre"] += blob(circle_pts(wx, gy - 4 * sc, 28 * sc, 16), seed + 61, INK, 1.0) + blob(circle_pts(wx, gy - 4 * sc, 12 * sc, 12), seed + 62, "#e9e4d8", 0.6)
        A["post"] = _streaks(cx - sx * 40 * sc, gy - 150 * sc, 4, 60 * sc, seed + 55, sx, gt, 60 * sc, op=0.35)

    elif name == "burnfurniture":
        # kneeling at a fire on the floor, feeding it a broken chair leg
        ph = (secs * 0.7) % 1.0
        fwd = math.sin(ph * math.pi)
        p = pose(la=50, le=30, ll=100, lk=-118, rl=90, rk=-100, lean=16 + 10 * fwd, head=18)
        reach(p, 1, 40 + 60 * fwd, -180 + 90 * fwd, lean=16 + 10 * fwd)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(3, 3))
        fx = cx + sx * 120 * sc
        A["focus"] = (fx, gy - 30 * sc)
        A["contact"] = (cx + sx * (40 + 60 * fwd) * sc, gy - (180 - 90 * fwd) * sc)
        o = []
        # the fire, and the chair already half in it
        for j in range(3):
            hgt = (70 + 20 * math.sin(gt * 9 + j)) * sc
            bx = fx + (j - 1) * 28 * sc
            o.append(blob([(bx - 18 * sc, gy), (bx - 8 * sc, gy - hgt * 0.4), (bx, gy - hgt), (bx + 10 * sc, gy - hgt * 0.45), (bx + 18 * sc, gy)], seed + 70 + j, "#e0563f", 1.4, outline=INK, w=3))
            o.append(blob([(bx - 8 * sc, gy), (bx, gy - hgt * 0.5), (bx + 8 * sc, gy)], seed + 80 + j, "#f0c95c", 0.8))
        o.append(ink([(fx - 50 * sc, gy - 14 * sc), (fx + 40 * sc, gy - 4 * sc)], 8 * sc, seed + 90, amp=0.6, color="#6b5238"))
        o.append(ink([(fx + 10 * sc, gy - 40 * sc), (fx + 50 * sc, gy - 2 * sc)], 8 * sc, seed + 91, amp=0.6, color="#6b5238"))
        A["pre"] = "".join(o)
        # the leg in the hand
        hx, hy = A["contact"]
        A["post"] = ink([(hx - sx * 10 * sc, hy - 30 * sc), (hx + sx * 24 * sc, hy + 26 * sc)], 9 * sc, seed + 92, amp=0.5, color="#8a6a4a")
        A["post"] += _smoke_col(fx, gy - 90 * sc, sc, seed + 93, gt) if "_smoke_col" in globals() else ""

    # ---- events, acted: the body does the thing, and the thing is drawn
    # where the hands are, in the place - not popped in as an icon.
    elif name == "lighttracks":
        # kneeling at the rails with a torch, the fire running along them
        u = ease(_clamp(secs / 1.4, 0, 1))
        p = pose(la=60, le=30, ll=100, lk=-118, rl=90, rk=-100, lean=24, head=26)
        reach(p, 1, 90, -120 + 40 * u, lean=24)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-6, gaze=(3, 3))
        hx, hy = cx + sx * 90 * sc, gy - (120 - 40 * u) * sc
        A["contact"] = (hx, hy)
        A["focus"] = (cx + sx * 160 * sc, gy - 20 * sc)
        o = []
        # two rails and their sleepers, running off ahead
        for j in range(7):
            tx = cx + sx * (60 + j * 60) * sc
            o.append(ink([(tx, gy - 4 * sc), (tx + sx * 10 * sc, gy - 44 * sc)], 9 * sc, seed + 60 + j, amp=0.4, color="#6b5238", sharp=True))
        for ry in (-6, -40):
            o.append(ink([(cx + sx * 50 * sc, gy + ry * sc), (cx + sx * 460 * sc, gy + (ry - 6) * sc)], 7 * sc, seed + 70 + ry, amp=0.3, color="#9a9aa4", sharp=True))
        A["pre"] = "".join(o)
        # the torch in the hand, and the flames spreading down the rails
        o = [ink([(hx - sx * 6 * sc, hy - 40 * sc), (hx + sx * 14 * sc, hy + 26 * sc)], 9 * sc, seed + 80, amp=0.4, color="#6b5238")]
        o.append(blob([(hx + sx * 10 * sc, hy + 30 * sc), (hx + sx * 24 * sc, hy + 10 * sc), (hx + sx * 30 * sc + 3 * sc * math.sin(gt * 9), hy - 10 * sc), (hx + sx * 36 * sc, hy + 14 * sc), (hx + sx * 40 * sc, hy + 34 * sc)], seed + 81, "#e0563f", 1.2, outline=INK, w=3))
        spread = ease(_clamp((secs - 1.2) / 2.0, 0, 1))
        for j in range(int(9 * spread)):
            fx = cx + sx * (110 + j * 40) * sc
            hgt = (30 + 22 * math.sin(gt * 8 + j)) * sc
            o.append(blob([(fx - 14 * sc, gy - 20 * sc), (fx - 5 * sc, gy - 20 * sc - hgt * 0.5), (fx, gy - 20 * sc - hgt), (fx + 6 * sc, gy - 20 * sc - hgt * 0.45), (fx + 14 * sc, gy - 20 * sc)], seed + 90 + j, "#e0563f", 1.2, outline=INK, w=2.5))
            o.append(blob([(fx - 6 * sc, gy - 20 * sc), (fx, gy - 20 * sc - hgt * 0.5), (fx + 6 * sc, gy - 20 * sc)], seed + 110 + j, "#f0c95c", 0.8))
        A["post"] = "".join(o)

    elif name == "turnspit":
        # standing side-on to a spit, both hands on the crank, turning it; the ox over the fire ahead
        ph = secs * 1.6
        p = pose(ll=8, rl=-8, lean=10, head=6)
        reach(p, 1, 70 + 18 * math.cos(ph), -196 + 18 * math.sin(ph), lean=10)
        reach(p, -1, 62 + 18 * math.cos(ph), -200 + 18 * math.sin(ph), lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="smile", brow=0, gaze=(3, 1))
        A["contact"] = (cx + sx * 70 * sc, gy - 196 * sc)
        ox_x = cx + sx * 250 * sc
        o = []
        # the frame, the fire, the ox on the bar
        for dx in (-110, 110):
            o.append(ink([(ox_x + sx * dx * sc, gy), (ox_x + sx * dx * 0.85 * sc, gy - 200 * sc)], 9 * sc, seed + 60 + dx, amp=0.4, color="#6b5238", sharp=True))
        for j in range(3):
            hgt = (60 + 24 * math.sin(gt * 8 + j)) * sc
            bx = ox_x + (j - 1) * 30 * sc
            o.append(blob([(bx - 18 * sc, gy), (bx - 7 * sc, gy - hgt * 0.4), (bx, gy - hgt), (bx + 9 * sc, gy - hgt * 0.45), (bx + 18 * sc, gy)], seed + 70 + j, "#e0563f", 1.4, outline=INK, w=3))
            o.append(blob([(bx - 7 * sc, gy), (bx, gy - hgt * 0.5), (bx + 7 * sc, gy)], seed + 80 + j, "#f0c95c", 0.8))
        o.append(ink([(cx + sx * 70 * sc, gy - 196 * sc), (ox_x + sx * 120 * sc, gy - 200 * sc)], 6 * sc, seed + 90, amp=0.3, sharp=True))
        o.append(blob([(ox_x - 90 * sc, gy - 190 * sc), (ox_x - 60 * sc, gy - 250 * sc), (ox_x + 60 * sc, gy - 250 * sc), (ox_x + 95 * sc, gy - 190 * sc), (ox_x + 70 * sc, gy - 120 * sc), (ox_x - 70 * sc, gy - 120 * sc)], seed + 91, "#b5673f", 1.6, outline=INK, w=4))
        for j, dx in enumerate((-50, -18, 18, 50)):
            o.append(ink([(ox_x + dx * sc, gy - 125 * sc), (ox_x + dx * sc + 6 * sc, gy - 90 * sc)], 7 * sc, seed + 100 + j, amp=0.3, color="#b5673f"))
        # the crank in the hands
        o.append(ink([(cx + sx * 70 * sc, gy - 196 * sc), (cx + sx * (70 + 18 * math.cos(ph)) * sc, gy - (196 - 18 * math.sin(ph)) * sc)], 6 * sc, seed + 110, amp=0.3, sharp=True))
        A["pre"] = "".join(o)
        A["focus"] = (ox_x, gy - 180 * sc)

    elif name == "printpress":
        # standing at the press, hauling the lever down; a sheet comes out
        ph = (secs * 0.9) % 1.0
        down = math.sin(ph * math.pi)
        p = pose(la=20, le=20, ll=10, rl=-14, lean=8 + 10 * down, head=10)
        reach(p, 1, 96, -276 + 90 * down, lean=8 + 10 * down)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(3, 2))
        A["contact"] = (cx + sx * 96 * sc, gy - (276 - 90 * down) * sc)
        px = cx + sx * 200 * sc
        o = [rect(px - 90 * sc, gy - 40 * sc, px + 90 * sc, gy, seed + 60, "#8a6a4a", INK, 4),
             rect(px - 70 * sc, gy - 300 * sc, px + 70 * sc, gy - 260 * sc, seed + 61, "#8a6a4a", INK, 4),
             rect(px - 70 * sc, gy - 260 * sc, px - 54 * sc, gy - 40 * sc, seed + 62, "#8a6a4a", INK, 3.5),
             rect(px + 54 * sc, gy - 260 * sc, px + 70 * sc, gy - 40 * sc, seed + 63, "#8a6a4a", INK, 3.5),
             rect(px - 30 * sc, gy - 260 * sc, px + 30 * sc, gy - (150 - 60 * down) * sc, seed + 64, "#3b3a44", INK, 3.5),
             rect(px - 60 * sc, gy - 90 * sc, px + 60 * sc, gy - 60 * sc, seed + 65, "#3b3a44", INK, 3.5),
             rect(px - 46 * sc, gy - 96 * sc, px + 46 * sc, gy - 88 * sc, seed + 66, PAPER_LIGHT, INK, 2)]
        # the lever from the press to the hand
        o.append(ink([(px - 30 * sc, gy - (170 - 60 * down) * sc), (cx + sx * 96 * sc, gy - (276 - 90 * down) * sc)], 7 * sc, seed + 67, amp=0.3, sharp=True))
        A["pre"] = "".join(o)
        A["focus"] = (px, gy - 120 * sc)

    elif name == "raiseglass":
        # a goblet lifted to the light, and the wine in it frozen solid
        u = ease(_clamp(secs / 1.4, 0, 1))
        p = pose(la=20, le=30, ll=6, rl=-6, lean=-4, head=-8 * u)
        reach(p, 1, 40 + 10 * u, -200 - 90 * u, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide" if u > 0.7 else "open", mouth="o" if u > 0.7 else "flat", brow=6, gaze=(2, -2 * u))
        hx, hy = cx + sx * (40 + 10 * u) * sc, gy - (200 + 90 * u) * sc
        A["contact"] = (hx, hy)
        A["focus"] = (hx, hy - 30 * sc)
        o = [ink([(hx, hy), (hx, hy - 34 * sc)], 5 * sc, seed + 60, amp=0.3, sharp=True),
             blob([(hx - 24 * sc, hy - 80 * sc), (hx + 24 * sc, hy - 80 * sc), (hx + 20 * sc, hy - 48 * sc), (hx + 6 * sc, hy - 34 * sc), (hx - 6 * sc, hy - 34 * sc), (hx - 20 * sc, hy - 48 * sc)], seed + 61, "#cfe6f2", 1.0, outline=INK, w=3),
             blob([(hx - 22 * sc, hy - 66 * sc), (hx + 22 * sc, hy - 66 * sc), (hx + 19 * sc, hy - 48 * sc), (hx + 6 * sc, hy - 36 * sc), (hx - 6 * sc, hy - 36 * sc), (hx - 19 * sc, hy - 48 * sc)], seed + 62, "#8a2a4a", 0.8)]
        if u > 0.6:
            for j in range(3):
                o.append(ink([(hx - 12 * sc + j * 10 * sc, hy - 62 * sc), (hx - 8 * sc + j * 10 * sc, hy - 44 * sc)], 2.5 * sc, seed + 63 + j, amp=0.3, color="#ffffff", opacity=0.9))
            o.append(blob([(hx - 26 * sc, hy - 82 * sc), (hx + 26 * sc, hy - 82 * sc), (hx + 22 * sc, hy - 74 * sc), (hx - 22 * sc, hy - 74 * sc)], seed + 70, "#fbfbf8", 0.8, outline=INK, w=2))
        A["post"] = "".join(o)

    elif name == "lieice":
        # flat on a bed of ice, arms folded on the chest, shivering
        tr = math.sin(secs * 21) * k
        p = pose(la=100, le=120, ra=100, re=120, ll=6, rl=-6, lean=0, head=0)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = 90 * sx
        A["pivot"] = "hip"
        A["dy"] = (78 - 30) * sc * k
        A["dx"] = 1.5 * tr
        A["free"] = True
        A["face"] = dict(eyes="squint", mouth="frown", brow=10)
        bx = cx + sx * 40 * sc
        A["pre"] = (rect(bx - 190 * sc, gy - 56 * sc, bx + 190 * sc, gy - 10 * sc, seed + 60, "#cfe4ef", INK, 4)
                    + rect(bx - 200 * sc, gy - 130 * sc, bx - 176 * sc, gy, seed + 61, "#cfe4ef", INK, 3.5)
                    + rect(bx + 176 * sc, gy - 100 * sc, bx + 200 * sc, gy, seed + 62, "#cfe4ef", INK, 3.5)
                    + rect(bx - 176 * sc, gy - 74 * sc, bx - 110 * sc, gy - 56 * sc, seed + 63, "#e7f2f7", INK, 3))
        A["contact"] = (bx, gy - 60 * sc)

    elif name == "shop":
        # reaching into the shelves ahead and finding them empty
        ph = (secs * 0.8) % 1.0
        up = math.sin(ph * math.pi)
        p = pose(la=20, le=20, ll=6, rl=-6, lean=6, head=-6)
        reach(p, 1, 90, -230 - 40 * up, lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="frown", brow=8, gaze=(3, -2))
        sx0 = cx + sx * 120 * sc
        o = [rect(min(sx0, sx0 + sx * 300 * sc), gy - 330 * sc, max(sx0, sx0 + sx * 300 * sc), gy, seed + 60, PAPER_LIGHT, INK, 4)]
        for j in range(4):
            sy = gy - 70 * sc - j * 78 * sc
            o.append(ink([(sx0, sy), (sx0 + sx * 300 * sc, sy)], 5 * sc, seed + 61 + j, amp=0.4, sharp=True))
        o.append(rect(sx0 + sx * 20 * sc, gy - 300 * sc, sx0 + sx * 50 * sc, gy - 250 * sc, seed + 70, "#3f8f93", INK, 3))
        A["pre"] = "".join(o)
        A["contact"] = (cx + sx * 90 * sc, gy - (230 + 40 * up) * sc)
        A["focus"] = (sx0 + sx * 120 * sc, gy - 190 * sc)

    elif name == "pushtruck":
        # leaning into the back of a delivery truck that is going nowhere
        ph = math.sin(secs * 4)
        p = pose(ll=-30, lk=-10, rl=36, rk=-30, lean=38 + 2 * ph, head=-4)
        reach(p, 1, 118, -128, lean=38)
        reach(p, -1, 106, -136, lean=38)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="squint", mouth="frown", brow=-14)
        kx = cx + sx * 62 * sc
        A["contact"] = (cx + sx * 66 * sc, gy - 128 * sc)
        o = [rect(min(kx, kx + sx * 300 * sc), gy - 220 * sc, max(kx, kx + sx * 300 * sc), gy - 40 * sc, seed + 60, "#e9e4d8", INK, 5),
             blob([(kx + sx * 300 * sc, gy - 40 * sc), (kx + sx * 300 * sc, gy - 170 * sc), (kx + sx * 360 * sc, gy - 170 * sc), (kx + sx * 400 * sc, gy - 110 * sc), (kx + sx * 400 * sc, gy - 40 * sc)], seed + 61, "#e0563f", 1.6, outline=INK, w=5, sharp=True),
             rect(min(kx + sx * 312 * sc, kx + sx * 362 * sc), gy - 160 * sc, max(kx + sx * 312 * sc, kx + sx * 362 * sc), gy - 116 * sc, seed + 62, "#cfe6f2", INK, 3.5)]
        for wx in (kx + sx * 90 * sc, kx + sx * 340 * sc):
            o.append(blob(circle_pts(wx, gy - 14 * sc, 34 * sc, 16), seed + 63, INK, 1.0) + blob(circle_pts(wx, gy - 14 * sc, 14 * sc, 12), seed + 64, "#e9e4d8", 0.6))
        o.append(blob([(kx - 10 * sc, gy - 220 * sc), (kx + sx * 310 * sc, gy - 220 * sc), (kx + sx * 300 * sc, gy - 238 * sc), (kx + sx * 150 * sc, gy - 246 * sc), (kx, gy - 236 * sc)], seed + 65, "#fbfbf8", 1.4, outline=INK, w=3))
        o.append(blob(circle_pts(kx + sx * 90 * sc, gy - 4 * sc, 70 * sc, 12, ry=22 * sc), seed + 66, "#fbfbf8", 1.6, outline=INK, w=3))
        A["pre"] = "".join(o)
        A["post"] = _streaks(cx - sx * 40 * sc, gy - 150 * sc, 4, 60 * sc, seed + 55, sx, gt, 60 * sc, op=0.35)

    elif name == "lead":
        # walking on, one arm back on the rope, the animal behind on the end of it
        p = pose(la=30, le=20, ll=14, rl=-10, lean=8, head=2)
        reach(p, -1, -70, -200, lean=8)
        A["pose"] = mix_pose(base, p, k)
        A["walk"] = (secs * 1.0) % 1.0
        A["dx"] = dirn * _clamp(22 * sc * secs, 0, DW * 0.1)
        A["flip"] = dirn < 0
        A["face"] = dict(eyes="open", mouth="smile", brow=0)
        hx, hy = cx + A["dx"] - dirn * 70 * sc, gy - 200 * sc
        A["post"] = ink([(hx, hy), (hx - dirn * 120 * sc, hy + 40 * sc), (hx - dirn * 230 * sc, hy + 30 * sc)], 4 * sc, seed + 60, amp=0.5, color="#8a6a4a")

    elif name == "fade":
        # the last one: the figure thins out to nothing over four seconds
        A["pose"] = dict(base)
        A["alpha"] = 1.0 - ease(_clamp(secs / 4.0, 0, 1)) * 0.96
        A["shadow"] = A["alpha"] > 0.5
        A["breath"] = A["alpha"]

    # ------------------------------------------------ the asteroid episode
    elif name == "gaze":
        # standing, a hand flat over the eyes, looking hard at the horizon
        p = pose(la=8, le=10, ll=4, rl=-4, lean=-4, head=-8)
        reach(p, 1, 40 + 2 * math.sin(secs * 2), -318, lean=-4)
        A["pose"] = mix_pose(base, p, k)
        A["breath"] = 0.25
        A["flip"] = sx < 0
        A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(4, -2))

    elif name == "shrug":
        # both hands out, palms up, head to one side: no idea
        p = pose(la=84, le=96, ra=84, re=96, ll=4, rl=4, lean=-2, head=12)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = -6 * sc * k * max(0.0, math.sin(secs * 3.0))
        A["face"] = dict(eyes="open", mouth="wavy", brow=10, gaze=(0, -3))

    elif name == "pointup":
        # a straight arm up at the sky, the face following it
        p = pose(la=8, le=10, ra=148, re=-6, ll=4, rl=-2, lean=-8, head=-24)
        A["pose"] = mix_pose(base, p, k)
        A["breath"] = 0.2
        A["face"] = dict(eyes="wide", mouth="o", brow=10, gaze=(2, -6))

    elif name == "grieve":
        # standing still, head down, a hand over the face
        p = pose(la=10, le=8, ll=2, rl=2, lean=10, head=30)
        reach(p, 1, 24, -268, lean=10)
        A["pose"] = mix_pose(base, p, k)
        A["breath"] = 0.35
        A["dx"] = 1.2 * math.sin(secs * 9) * k
        A["face"] = dict(eyes="closed", mouth="frown", brow=16)

    elif name == "checkphone":
        # the phone held up in both hands, the face lit by it
        p = pose(la=22, le=122, ra=26, re=126, ll=2, rl=2, lean=6, head=18)
        A["pose"] = mix_pose(base, p, k)
        A["breath"] = 0.2
        A["face"] = dict(eyes="open", mouth="flat", brow=8, gaze=(0, 6))
        px, py = cx + sx * 8 * sc, gy - 214 * sc
        A["post"] = (rect(px - 16 * sc, py - 30 * sc, px + 16 * sc, py + 30 * sc, seed + 70, INK, INK, 3, 1.0)
                     + rect(px - 12 * sc, py - 25 * sc, px + 12 * sc, py + 22 * sc, seed + 71, "#cfe6f2", "none", 0))
        if int(secs * 6) % 2 == 0:
            A["post"] += ink([(px + 22 * sc, py - 40 * sc), (px + 34 * sc, py - 52 * sc)], 3 * sc, seed + 72, amp=0.4, color=INK_SOFT) \
                + ink([(px - 22 * sc, py - 40 * sc), (px - 34 * sc, py - 52 * sc)], 3 * sc, seed + 73, amp=0.4, color=INK_SOFT)

    elif name == "sitsand":
        # sitting on the ground, legs out, leaning back on both hands, at ease
        p = pose(la=-40, le=-10, ra=-40, re=-10, ll=82, lk=-20, rl=78, rk=-24, lean=-18, head=-4)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 112 * sc * k
        A["breath"] = 0.3
        A["face"] = dict(eyes="open", mouth="smile", brow=0, gaze=(4, -2))

    elif name == "carrykid":
        # running with the child in both arms, held against the chest
        A["walk"] = (secs * 2.6) % 1.0
        A["run"] = 1.0
        p = dict(POSES["run"])
        reach(p, 1, 64, -196, lean=22)
        reach(p, -1, 58, -176, lean=22)
        p["run"] = 1.0
        A["pose"] = p
        A["dx"] = -dirn * _clamp(DW * 0.05 * secs, 0, DW * 0.1)
        A["free"] = True
        A["flip"] = dirn > 0
        A["face"] = dict(eyes="wide", mouth="o", brow=10)
        f = -1 if A["flip"] else 1
        kx, ky = cx + A["dx"] + f * 62 * sc, gy - 206 * sc
        bob = 6 * sc * math.sin(secs * 16)
        o = [blob(circle_pts(kx, ky + 20 * sc + bob, 30 * sc, 12, ry=40 * sc), seed + 80, "#2f8f7a", 1.4, outline=INK, w=4),
             ink([(kx - 10 * sc, ky + 56 * sc + bob), (kx - 14 * sc, ky + 96 * sc + bob)], 5 * sc, seed + 81, amp=0.4, color=INK),
             ink([(kx + 12 * sc, ky + 56 * sc + bob), (kx + 20 * sc, ky + 92 * sc + bob)], 5 * sc, seed + 82, amp=0.4, color=INK),
             blob(circle_pts(kx + f * 4 * sc, ky - 26 * sc + bob, 30 * sc, 14), seed + 83, "#e8b98a", 1.2, outline=INK, w=4),
             ink([(kx + f * 12 * sc, ky - 30 * sc + bob), (kx + f * 20 * sc, ky - 30 * sc + bob)], 3 * sc, seed + 84, amp=0.3, color=INK)]
        A["post"] = "".join(o) + _dust(cx + A["dx"] + dirn * 40 * sc, gy, sc, seed + 9, gt, 5)

    elif name == "wave_at":
        # one arm up, waving at somebody far off
        p = pose(la=8, le=10, ra=150 + 12 * math.sin(secs * 9), re=-10, ll=4, rl=-2, lean=-4, head=-10)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="wide", mouth="o", brow=8)

    # ------------------------------------------------ the operating theatre
    elif name in ("lietable", "oxymask", "countdown", "intubated", "liebed", "wakebed", "blanketed", "shiverbed", "aware", "stillchest", "armdrop", "sitbed", "gripfail"):
        # flat on a table (or a bed), drawn like lieice: the body rotated
        # onto its back, the table drawn behind it. Variants: a mask over
        # the face, a hand raised counting and dropping, the tube and the
        # tape over the eyes, waking and sitting up.
        bed = name in ("liebed", "wakebed", "shiverbed", "sitbed")
        u_wake = ease(_clamp((secs - 0.6) / 1.6, 0, 1)) if name == "wakebed" else (1.0 if name == "sitbed" else 0.0)
        drowsy = ease(_clamp((secs - 0.8) / 2.6, 0, 1)) if name == "countdown" else 0.0
        arm_up = (1 - drowsy) if name == "countdown" else (1.0 - ease(_clamp((secs - 1.0) / 0.35, 0, 1)) if name == "armdrop" else 0.0)
        p = pose(la=8 + 150 * arm_up, le=10 - 40 * arm_up, ra=8, re=10, ll=4, rl=-4, lean=0, head=0)
        if name in ("wakebed", "sitbed"):
            p = pose(la=-40 * u_wake, le=-10 * u_wake, ra=20 + 60 * u_wake, re=100 * u_wake, ll=4 + 76 * u_wake, lk=-20 * u_wake, rl=-4 + 74 * u_wake, rk=-24 * u_wake, lean=-10 * u_wake, head=16 * u_wake)
        A["pose"] = mix_pose(base, p, k)
        A["rot"] = 90 * sx * (1 - u_wake)
        A["pivot"] = "hip"
        A["dy"] = (78 - 30) * sc * k * (1 - u_wake) + 112 * sc * u_wake
        A["free"] = True
        if name == "shiverbed":
            A["dx"] = 2.0 * math.sin(secs * 24) * k
        if name in ("stillchest", "aware", "gripfail"):
            A["breath"] = 0.0
        if name in ("intubated", "blanketed", "stillchest", "armdrop"):
            A["face"] = dict(eyes="closed", mouth="o", brow=0)
        elif name in ("aware", "gripfail"):
            A["face"] = dict(eyes="wide", mouth="flat", brow=12, gaze=(4 * math.sin(secs * 3), 2))
        elif name == "sitbed":
            A["face"] = dict(eyes="open", mouth="flat", brow=4, gaze=(0, 0))
        elif name == "shiverbed":
            A["face"] = dict(eyes="squint", mouth="wavy", brow=10)
        elif name == "countdown":
            A["face"] = dict(eyes="closed" if drowsy > 0.85 else ("squint" if drowsy > 0.45 else "open"), mouth="flat" if drowsy > 0.5 else "o", brow=2)
        elif name == "wakebed":
            A["face"] = dict(eyes="squint" if u_wake < 0.7 else "open", mouth="wavy", brow=8)
        else:
            A["face"] = dict(eyes="open", mouth="flat", brow=4, gaze=(0, -4))
        bx = cx + sx * 40 * sc
        top = gy - 56 * sc
        col = "#e9e4d8" if bed else "#c9ced6"
        o = [rect(bx - 200 * sc, top, bx + 200 * sc, gy - 14 * sc, seed + 60, col, INK, 4)]
        if bed:
            o.append(rect(bx - 210 * sc, gy - 150 * sc, bx - 190 * sc, gy, seed + 61, "#8a6a44", INK, 3.5))
            o.append(rect(bx + 190 * sc, gy - 110 * sc, bx + 210 * sc, gy, seed + 62, "#8a6a44", INK, 3.5))
            o.append(blob([(bx - 190 * sc, top + 2 * sc), (bx + 60 * sc, top + 2 * sc), (bx + 80 * sc, gy - 24 * sc), (bx - 190 * sc, gy - 24 * sc)], seed + 63, "#cfe6f2", 1.6, outline=INK, w=3))
        else:
            o.append(rect(bx - 40 * sc, gy - 14 * sc, bx + 40 * sc, gy, seed + 61, "#8f939c", INK, 3.5))
            o.append(rect(bx - 90 * sc, gy - 4 * sc, bx + 90 * sc, gy + 6 * sc, seed + 62, "#8f939c", INK, 3))
            o.append(blob([(bx - 190 * sc, top + 2 * sc), (bx + 100 * sc, top + 2 * sc), (bx + 110 * sc, gy - 24 * sc), (bx - 190 * sc, gy - 24 * sc)], seed + 63, "#bfe0d8", 1.6, outline=INK, w=3))
        # the pillow end: the head is at +sx
        o.append(rect(bx + sx * 120 * sc - 40 * sc, top - 10 * sc, bx + sx * 120 * sc + 40 * sc, top + 4 * sc, seed + 64, "#fbfbf8", INK, 3))
        A["pre"] = "".join(o)
        A["contact"] = (bx, top)
        hx, hy = cx + sx * 150 * sc, gy - 90 * sc          # where the face ends up when lying
        if name in ("blanketed", "shiverbed"):
            # a blanket over the body from the chest down (warm orange on the table, blue in bed)
            bcol = "#e8a050" if name == "blanketed" else "#7fb2d8"
            A["post"] = blob([(bx - 190 * sc, top - 40 * sc), (bx + sx * 60 * sc, top - 46 * sc), (bx + sx * 70 * sc, top + 2 * sc), (bx - 190 * sc, top + 2 * sc)], seed + 66, bcol, 2.0, outline=INK, w=3.5)
            A["post"] = A["post"].replace("(%.1f" % (bx - 190 * sc), "(%.1f" % (bx - 190 * sc))
        if name == "blanketed":
            A["post"] += ink([(bx - 120 * sc, top - 60 * sc), (bx - 110 * sc, top - 84 * sc)], 3 * sc, seed + 67, amp=0.8, color="#e0563f", opacity=0.6) \
                + ink([(bx - 40 * sc, top - 60 * sc), (bx - 30 * sc, top - 84 * sc)], 3 * sc, seed + 68, amp=0.8, color="#e0563f", opacity=0.6)
        if name == "oxymask":
            A["post"] = (blob(circle_pts(hx + sx * 8 * sc, hy + 6 * sc, 26 * sc, 12, ry=20 * sc), seed + 70, "#dfeef6", 1.2, outline=INK, w=3.5, opacity=0.85)
                         + ink([(hx + sx * 30 * sc, hy + 10 * sc), (hx + sx * 90 * sc, hy + 40 * sc), (hx + sx * 140 * sc, hy + 30 * sc)], 5 * sc, seed + 71, amp=0.4, color="#dfeef6")
                         + ink([(hx + sx * 30 * sc, hy + 10 * sc), (hx + sx * 90 * sc, hy + 40 * sc), (hx + sx * 140 * sc, hy + 30 * sc)], 2 * sc, seed + 72, amp=0.4, color=INK, opacity=0.5))
        elif name in ("aware", "gripfail"):
            # the tape over the eyes, half see-through, the pupil sliding under it; the tube in
            A["post"] = (ink([(hx + sx * 6 * sc, hy + 14 * sc), (hx + sx * 60 * sc, hy + 30 * sc), (hx + sx * 130 * sc, hy + 26 * sc)], 7 * sc, seed + 73, amp=0.3, color="#fbfbf8")
                         + rect(hx - 22 * sc, hy - 16 * sc, hx + 22 * sc, hy - 4 * sc, seed + 75, "#f4e9c8", INK, 2, 0.55))
            if name == "gripfail":
                # the hand at the side trying to close: fingers curling a little and giving up
                gx, gy2 = cx - sx * 60 * sc, gy - 40 * sc
                cl = 0.5 + 0.5 * math.sin(secs * 5)
                for j in range(3):
                    A["post"] += ink([(gx + j * 6 * sc, gy2), (gx + j * 6 * sc + 8 * sc * cl, gy2 - 10 * sc * cl)], 3 * sc, seed + 76 + j, amp=0.3, color=INK)
        elif name == "intubated":
            A["post"] = (ink([(hx + sx * 6 * sc, hy + 14 * sc), (hx + sx * 60 * sc, hy + 30 * sc), (hx + sx * 130 * sc, hy + 26 * sc)], 7 * sc, seed + 73, amp=0.3, color="#fbfbf8")
                         + ink([(hx + sx * 6 * sc, hy + 14 * sc), (hx + sx * 60 * sc, hy + 30 * sc), (hx + sx * 130 * sc, hy + 26 * sc)], 2.5 * sc, seed + 74, amp=0.3, color=INK, opacity=0.6)
                         + rect(hx - 22 * sc, hy - 16 * sc, hx + 22 * sc, hy - 4 * sc, seed + 75, "#f4e9c8", INK, 2, 0.9))

    elif name == "attend":
        # standing at the head of the table, leaning over it, both hands down at
        # the patient's face (the mask, the tube, the eyelids)
        ph = math.sin(secs * 2.2)
        p = pose(ll=8, rl=-8, lean=26 + 2 * ph, head=20)
        reach(p, 1, 96 + 4 * ph, -110, lean=26)
        reach(p, -1, 70, -118 + 4 * ph, lean=26)
        A["pose"] = mix_pose(base, p, k)
        A["breath"] = 0.3
        if partner_x is not None:
            gap = partner_x - cx
            A["flip"] = gap < 0
            want = math.copysign(min(abs(gap), 250 * sc), gap)
            A["dx"] = (gap - want) * 0.7 * k
        A["face"] = dict(eyes="open", mouth="flat", brow=-2, gaze=(3, 6))

    elif name == "syringe":
        # a syringe held up, the plunger going in with the thumb
        ph = ease(_clamp((secs - 0.4) / 1.6, 0, 1))
        p = pose(la=8, le=10, ll=4, rl=-4, lean=4, head=6)
        reach(p, 1, 70, -250, lean=4)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="flat", brow=0, gaze=(4, 2))
        hx, hy = cx + sx * 70 * sc, gy - 250 * sc
        L = 70 * sc
        A["post"] = (rect(min(hx, hx + sx * L), hy - 9 * sc, max(hx, hx + sx * L), hy + 9 * sc, seed + 80, "#fbfbf8", INK, 3)
                     + rect(min(hx, hx + sx * L * (1 - ph)), hy - 6 * sc, max(hx, hx + sx * L * (1 - ph)), hy + 6 * sc, seed + 81, "#fbfbf8", "none", 0)
                     + ink([(hx + sx * L, hy), (hx + sx * (L + 30) * sc / sc, hy)], 3 * sc, seed + 82, amp=0.2, color=INK)
                     + ink([(hx - sx * L * ph * 0.9, hy), (hx - sx * (L * ph * 0.9 + 26 * sc), hy)], 5 * sc, seed + 83, amp=0.2, color=INK))

    elif name == "watchmonitor":
        # standing side-on, eyes on a screen at head height, a hand on the chin
        p = pose(la=8, le=10, ll=4, rl=-4, lean=-2, head=-6)
        reach(p, 1, 20, -284, lean=-2)
        A["pose"] = mix_pose(base, p, k)
        A["breath"] = 0.3
        A["face"] = dict(eyes="open", mouth="flat", brow=2, gaze=(5, -3))
        mx, my = cx + sx * 150 * sc, gy - 300 * sc
        tr = [(mx - 60 * sc + j * 6 * sc, my + 10 * sc * math.sin(j * 1.1 + secs * 6) * (1 if j % 7 else 3)) for j in range(21)]
        A["post"] = (rect(mx - 70 * sc, my - 45 * sc, mx + 70 * sc, my + 45 * sc, seed + 90, INK, INK, 3)
                     + ink(tr, 3 * sc, seed + 91, amp=0.2, color="#7fe0a0", sharp=True)
                     + rect(mx - 6 * sc, my + 45 * sc, mx + 6 * sc, gy, seed + 92, "#8f939c", INK, 2.5))

    elif name == "talk":
        # explaining: one hand out and turning over, the other moving a little, the mouth going
        ph = secs * 2.4
        p = pose(la=40 + 8 * math.sin(ph * 1.3), le=70, ra=52 + 14 * math.sin(ph), re=60 + 20 * math.sin(ph + 1), ll=2, rl=2, lean=2, head=2 + 3 * math.sin(ph * 0.7))
        A["pose"] = mix_pose(base, p, k)
        A["breath"] = 0.3
        if partner_x is not None:
            A["flip"] = partner_x < cx
        A["face"] = dict(eyes="open", mouth="o" if int(secs * 5) % 2 == 0 else "smile", brow=2)

    elif name == "tapehand":
        # kneeling beside somebody sitting, both hands at the back of their hand, taping the line in
        ph = secs * 1.6
        p = pose(ll=100, lk=-118, rl=90, rk=-100, lean=30, head=30)
        reach(p, -1, 70 + 4 * math.sin(ph * 6.28), -120, lean=30)
        reach(p, 1, 84, -112 + 4 * math.cos(ph * 6.28), lean=30)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 82 * sc * k
        if partner_x is not None:
            gap = partner_x - cx
            A["flip"] = gap < 0
            want = math.copysign(min(abs(gap), 150 * sc), gap)
            A["dx"] = (gap - want) * 0.7 * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-2, gaze=(3, 5))
        hx, hy = cx + A["dx"] + sx * 80 * sc, gy - 118 * sc
        A["post"] = (ink([(hx - 14 * sc, hy - 8 * sc), (hx + 14 * sc, hy + 8 * sc)], 5 * sc, seed + 84, amp=0.3, color="#f4e9c8")
                     + ink([(hx, hy), (hx + sx * 60 * sc, hy - 30 * sc), (hx + sx * 110 * sc, hy - 90 * sc)], 3 * sc, seed + 85, amp=0.3, color=INK_SOFT))

    elif name == "pushtrolley":
        # walking, both hands out ahead on the trolley rail, watching the person on it
        p = pose(ll=14, rl=-10, lean=14, head=12)
        reach(p, 1, 100, -160, lean=14)
        reach(p, -1, 92, -168, lean=14)
        A["pose"] = mix_pose(base, p, k)
        A["walk"] = (secs * 1.2) % 1.0
        if partner_x is not None:
            gap = partner_x - cx
            A["flip"] = gap < 0
            want = math.copysign(min(abs(gap), 250 * sc), gap)
            A["dx"] = (gap - want) * 0.7 * k
        A["face"] = dict(eyes="open", mouth="flat", brow=0, gaze=(4, 3))

    elif name == "cut":
        # over the table with the scalpel, the blade coming down to the body
        ph = ease(_clamp((secs - 0.5) / 1.2, 0, 1))
        p = pose(ll=8, rl=-8, lean=24, head=22)
        reach(p, 1, 92, -150 + 40 * ph, lean=24)
        reach(p, -1, 60, -130, lean=24)
        A["pose"] = mix_pose(base, p, k)
        if partner_x is not None:
            gap = partner_x - cx
            A["flip"] = gap < 0
            want = math.copysign(min(abs(gap), 200 * sc), gap)
            A["dx"] = (gap - want) * 0.7 * k
        A["face"] = dict(eyes="squint", mouth="flat", brow=-4, gaze=(3, 6))
        hx, hy = cx + A["dx"] + sx * 92 * sc, gy - 150 * sc + 40 * sc * ph
        A["post"] = (ink([(hx, hy), (hx + sx * 10 * sc, hy + 34 * sc)], 5 * sc, seed + 86, amp=0.2, color=INK)
                     + ink([(hx + sx * 10 * sc, hy + 34 * sc), (hx + sx * 16 * sc, hy + 52 * sc)], 3 * sc, seed + 87, amp=0.2, color="#cfd3d8"))

    elif name == "pressbutton":
        # a finger on a box at chest height beside them: the pump switched off
        ph = ease(_clamp((secs - 0.6) / 0.5, 0, 1))
        p = pose(la=8, le=10, ll=4, rl=-4, lean=6, head=8)
        reach(p, 1, 90 - 8 * ph, -200, lean=6)
        A["pose"] = mix_pose(base, p, k)
        A["face"] = dict(eyes="open", mouth="flat", brow=0, gaze=(5, 2))
        bx, by = cx + sx * 130 * sc, gy - 200 * sc
        A["post"] = (rect(bx - 30 * sc, by - 60 * sc, bx + 30 * sc, by + 60 * sc, seed + 88, "#e9e4d8", INK, 3)
                     + rect(bx - 22 * sc, by - 50 * sc, bx + 22 * sc, by - 20 * sc, seed + 89, "#7fe0a0" if ph < 1 else "#8f939c", INK, 2)
                     + blob(circle_pts(bx - sx * 12 * sc, by + 6 * sc, 8 * sc, 10), seed + 90, "#e0563f" if ph < 1 else "#8f939c", 0.6, outline=INK, w=2)
                     + rect(bx - 6 * sc, by + 60 * sc, bx + 6 * sc, gy, seed + 91, "#8f939c", INK, 2.5))

    elif name == "holdcloth":
        # 1846: a folded cloth held down over the face on the table
        p = pose(ll=8, rl=-8, lean=22, head=18)
        reach(p, 1, 96, -120, lean=22)
        reach(p, -1, 76, -126, lean=22)
        A["pose"] = mix_pose(base, p, k)
        if partner_x is not None:
            gap = partner_x - cx
            A["flip"] = gap < 0
            want = math.copysign(min(abs(gap), 250 * sc), gap)
            A["dx"] = (gap - want) * 0.7 * k
        A["face"] = dict(eyes="open", mouth="flat", brow=0, gaze=(3, 6))
        hx, hy = cx + A["dx"] + sx * 86 * sc, gy - 118 * sc
        A["post"] = blob([(hx - 30 * sc, hy - 6 * sc), (hx + 30 * sc, hy - 10 * sc), (hx + 34 * sc, hy + 14 * sc), (hx - 26 * sc, hy + 16 * sc)], seed + 92, "#fbfbf8", 1.2, outline=INK, w=3)

    elif name == "gown":
        # sitting on the trolley, one arm round the back pulling at the gown that will not close
        ph = math.sin(secs * 2.6)
        p = pose(la=-30, le=-40 + 10 * ph, ra=30, re=60, ll=82, lk=-20, rl=78, rk=-24, lean=-6, head=18)
        A["pose"] = mix_pose(base, p, k)
        A["dy"] = 112 * sc * k
        A["face"] = dict(eyes="squint", mouth="wavy", brow=8, gaze=(-3, 4))

    else:
        return None
    return A


def _breath(x, y, sc, seed, gt, sx, big=False):
    """A cloud of breath, puffing out and thinning, in front of the mouth."""
    ph = (gt * 0.7) % 1.0
    if ph > 0.75:
        return ""
    o = []
    r = random.Random(seed)
    for j in range(4 if not big else 6):
        px = x + sx * (10 + ph * 70 + j * 9) * sc
        py = y - ph * 20 * sc + r.uniform(-8, 8) * sc
        rr = (5 + 12 * ph + 2 * j) * sc * (1.3 if big else 1.0)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff" opacity="%.2f"/>' % (px, py, rr, 0.75 * (1 - ph)))
    return "".join(o)


def hands_on(hands, skin, sc, seed):
    """The two hands drawn again, over whatever they are holding."""
    o = []
    for side, (hx, hy) in (hands or {}).items():
        o.append(blob(circle_pts(hx, hy, 11 * sc, 10, ry=9 * sc), seed + 60 + side, skin, 0.6 * sc, outline=INK, w=3.5 * sc))
    return "".join(o)


def _bush(x, gy, sc, seed):
    """A low berry bush, for a gatherer to pick from."""
    r = random.Random(seed)
    o = [blob(circle_pts(x, gy - 34 * sc, 62 * sc, 14, ry=40 * sc), seed, "#7a9a5a", 2.0, outline=INK, w=3.5)]
    for k in range(7):
        bx, by = x + r.uniform(-44, 44) * sc, gy - r.uniform(14, 58) * sc
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#b3262e" stroke="%s" stroke-width="1.5"/>' % (bx, by, 5 * sc, INK))
    return "\n".join(o)


def _bundle(x, y, sc, seed):
    """A rolled hide bundle on somebody's back."""
    o = [blob(circle_pts(x, y, 46 * sc, 12, ry=34 * sc), seed, "#8d6a44", 2.0, outline=INK, w=4)]
    o.append(ink([(x - 30 * sc, y - 8 * sc), (x + 30 * sc, y + 6 * sc)], 3 * sc, seed + 1, amp=0.6, color="#4a3a2a"))
    o.append(ink([(x - 8 * sc, y - 34 * sc), (x - 2 * sc, y + 34 * sc)], 3 * sc, seed + 2, amp=0.6, color="#4a3a2a"))
    return "\n".join(o)


def _outdoors(bg):
    bg = str(bg or "")
    return any(w in bg for w in ("field", "beach", "forest", "park", "steppe", "garden", "hill", "mountain", "farm", "camp", "jungle", "river", "lake", "cave", "desert", "yard", "trail", "woods"))


def transform_head(cx, gy, sc, A, sx):
    """Where the head ends up after the action's offset and rotation."""
    hx, hy = cx, gy - 282 * sc
    piv = _pivot_xy(cx, gy, sc, A, sx)
    a = math.radians(A["rot"])
    dx, dy = hx - piv[0], hy - piv[1]
    rx = piv[0] + dx * math.cos(a) - dy * math.sin(a)
    ry = piv[1] + dx * math.sin(a) + dy * math.cos(a)
    return (rx + A["dx"], ry + A["dy"])


def _pivot_xy(cx, gy, sc, A, sx):
    if A["pivot"] == "hip":
        return (cx, gy - 118 * sc)
    if A["pivot"] == "hands":
        return (cx, gy - 338 * sc)
    return (cx, gy)


def wrap(svg, cx, gy, sc, A, sx):
    """The body svg, moved and turned as the action says."""
    px, py = _pivot_xy(cx, gy, sc, A, sx)
    op = '' if A.get("alpha", 1.0) >= 0.999 else ' opacity="%.2f"' % max(0.0, A["alpha"])
    if A.get("scale"):
        # swelling or shrinking about the pivot, after the turn (so a body
        # lying down gets thicker, not longer)
        ks = A["scale"]
        kx, ky = (ks, ks) if isinstance(ks, (int, float)) else ks
        return '<g transform="translate(%.1f %.1f) translate(%.1f %.1f) scale(%.3f %.3f) translate(%.1f %.1f) rotate(%.2f %.1f %.1f)"%s>%s</g>' % (
            A["dx"], A["dy"], px, py, kx, ky, -px, -py, A["rot"], px, py, op, svg)
    return '<g transform="translate(%.1f %.1f) rotate(%.2f %.1f %.1f)"%s>%s</g>' % (A["dx"], A["dy"], A["rot"], px, py, op, svg)


def drop(fn, hx, hy, secs, sc, seed, sx, dirn=1):
    """The object that was in the hand, leaving it. Gone after 0.8 s."""
    if fn is None or secs > 0.8:
        return ""
    u = secs / 0.8
    x = hx + dirn * 320 * sc * u
    y = hy - 160 * sc * u + 520 * sc * u * u
    return '<g transform="rotate(%.1f %.1f %.1f)" opacity="%.2f">%s</g>' % (dirn * 420 * u, x, y, 1 - u * 0.6, fn(x, y, 0.9 * sc, seed, sx))


# ==================================================================== world
# Small things that leave when the world does. Each draws at (x, y) with
# size s, y being the bottom.
def _w_tree(x, y, s, seed, rot):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y - s * 0.5),
         ink([(x, y), (x + s * 0.05, y - s * 0.55)], s * 0.12, seed, amp=1.0, color=BROWN),
         blob(circle_pts(x + s * 0.05, y - s * 0.8, s * 0.36, 14, ry=s * 0.42), seed + 1, GREEN, 1.6, outline=INK, w=3.5),
         '</g>']
    return "\n".join(o)


def _w_rock(x, y, s, seed, rot):
    return '<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (rot, x, y - s * 0.2, blob(circle_pts(x, y - s * 0.2, s * 0.28, 9, ry=s * 0.2), seed, "#b9b2a3", 1.8, outline=INK, w=3.5))


def _w_box(x, y, s, seed, rot):
    return '<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (rot, x, y - s * 0.22, rect(x - s * 0.22, y - s * 0.44, x + s * 0.22, y, seed, "#d9c28f", INK, 3.5))


def _w_chair(x, y, s, seed, rot):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y - s * 0.3),
         ink([(x - s * 0.2, y), (x - s * 0.2, y - s * 0.3), (x + s * 0.2, y - s * 0.3), (x + s * 0.2, y)], 4, seed, amp=0.8, sharp=True),
         ink([(x - s * 0.2, y - s * 0.3), (x - s * 0.22, y - s * 0.62)], 4, seed + 1, amp=0.8, sharp=True),
         '</g>']
    return "\n".join(o)


def _w_leaf(x, y, s, seed, rot):
    return '<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (rot, x, y, blob([(x - s * 0.1, y), (x, y - s * 0.12), (x + s * 0.12, y + 0.01 * s), (x, y + s * 0.1)], seed, GREEN, 0.4, outline=INK, w=2))


def _w_sign(x, y, s, seed, rot):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y - s * 0.4),
         ink([(x, y), (x, y - s * 0.7)], 5, seed, amp=0.6, sharp=True, color="#3b3a44"),
         rect(x - s * 0.22, y - s * 0.95, x + s * 0.22, y - s * 0.65, seed + 1, "#e8d9a8", INK, 3.5),
         '</g>']
    return "\n".join(o)


def _w_car(x, y, s, seed, rot):
    o = ['<g transform="rotate(%.1f %.1f %.1f)">' % (rot, x, y - s * 0.25),
         blob([(x - s * 0.5, y - s * 0.12), (x - s * 0.36, y - s * 0.34), (x - s * 0.1, y - s * 0.44), (x + s * 0.2, y - s * 0.44), (x + s * 0.4, y - s * 0.3), (x + s * 0.5, y - s * 0.12), (x + s * 0.5, y), (x - s * 0.5, y)],
              seed, RED, 1.6, outline=INK, w=4, sharp=True),
         blob(circle_pts(x - s * 0.28, y, s * 0.1, 10), seed + 1, INK, 0.6), blob(circle_pts(x + s * 0.28, y, s * 0.1, 10), seed + 2, INK, 0.6),
         '</g>']
    return "\n".join(o)


_THINGS = [_w_tree, _w_rock, _w_box, _w_chair, _w_leaf, _w_sign, _w_car, _w_leaf, _w_rock]


def _things(DW, DH, gy, gt, seed, dirn, s, n, front, speed, size, alpha):
    r = random.Random(seed)
    o = []
    for k in range(n):
        fn = _THINGS[r.randrange(len(_THINGS))]
        sz = size * r.uniform(0.7, 1.3)
        v = speed * r.uniform(0.6, 1.4)
        x0 = r.uniform(0, DW + 700)
        x = (x0 + dirn * v * gt) % (DW + 700) - 350
        lift = r.uniform(0.0, 1.0)
        y = gy - (40 + 260 * lift) * (DH / 720.0) * (0.6 + 0.4 * s) + 18 * math.sin(gt * 3 + k)
        rot = dirn * (gt * r.uniform(60, 240) + k * 40) % 360 if lift > 0.25 else dirn * 12 * math.sin(gt * 4 + k)
        o.append('<g opacity="%.2f">%s%s</g>' % (alpha, fn(x, y, sz, seed + k * 13, rot), _streaks(x, y - sz * 0.35, 2, sz * 0.8, seed + k * 7, dirn, gt, sz * 0.25, op=0.3)))
    return "\n".join(o)


def _wind_lines(DW, DH, gt, seed, dirn, s, n=14, op=0.28):
    r = random.Random(seed)
    o = []
    for k in range(n):
        y = r.uniform(DH * 0.08, DH * 0.85)
        ln = r.uniform(120, 360) * (0.6 + 0.6 * s)
        v = r.uniform(900, 1800) * s
        x = ((r.uniform(0, DW + ln) + dirn * v * gt) % (DW + 2 * ln)) - ln
        o.append(ink([(x, y), (x + ln, y + r.uniform(-6, 6))], 3.5, seed + k, amp=0.5, color=INK_SOFT, opacity=op, sharp=True))
        if k % 3 == 0:
            o.append(_w_leaf(x + ln * 0.5, y - 10, 60, seed + 50 + k, (gt * 300 + k * 30) % 360))
    return "\n".join(o)


def _wave(DW, DH, gy, tb, s, seed, gt, dirn):
    """A wall of water crossing the frame from the west (or the east)."""
    u = ease(_clamp(tb / 2.2, 0, 1))
    h = DH * 0.62 * s
    front = -DW * 0.35 + (DW * 1.55) * u if dirn > 0 else DW * 1.35 - (DW * 1.55) * u
    o = []
    # the body of the water: a big blob with a curling lip
    if dirn > 0:
        pts = [(front - DW * 2, gy + 60), (front - DW * 2, gy - h * 0.3), (front - 300, gy - h * 0.45), (front - 120, gy - h),
               (front + 40, gy - h * 1.05), (front + 90, gy - h * 0.85), (front + 20, gy - h * 0.7), (front + 60, gy - h * 0.4), (front + 30, gy + 60)]
    else:
        pts = [(front + DW * 2, gy + 60), (front + DW * 2, gy - h * 0.3), (front + 300, gy - h * 0.45), (front + 120, gy - h),
               (front - 40, gy - h * 1.05), (front - 90, gy - h * 0.85), (front - 20, gy - h * 0.7), (front - 60, gy - h * 0.4), (front - 30, gy + 60)]
    o.append(blob(pts, seed, BLUE, 3.0, outline=INK, w=5, opacity=0.86))
    # foam and spray along the lip
    r = random.Random(seed + 1)
    for k in range(18):
        fx = front + dirn * r.uniform(-140, 110) + 30 * math.sin(gt * 6 + k)
        fy = gy - h * r.uniform(0.55, 1.15) - 20 * abs(math.sin(gt * 5 + k * 0.8))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.8"/>' % (fx, fy, r.uniform(6, 22), FOAM))
    for k in range(10):
        fx = front + dirn * r.uniform(40, 320)
        fy = gy - r.uniform(20, h * 1.2) - 60 * ((gt * 2 + k * 0.3) % 1.0)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.6"/>' % (fx, fy, r.uniform(3, 8), BLUE))
    return "\n".join(o)


def _dust_motes(DW, DH, gt, seed, s, n=28):
    r = random.Random(seed)
    o = []
    for k in range(n):
        x = r.uniform(0, DW) + 14 * math.sin(gt * 0.4 + k)
        y = r.uniform(0, DH) + 10 * math.cos(gt * 0.3 + k * 0.7)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, r.uniform(1.5, 3.5), INK_SOFT, 0.35 * s))
    return "\n".join(o)


def _debris(DW, DH, gy, gt, seed, dirn, s):
    r = random.Random(seed)
    o = []
    for k in range(16):
        v = r.uniform(500, 1300) * s
        x = (r.uniform(0, DW + 200) + dirn * v * gt) % (DW + 200) - 100
        y = gy - r.uniform(40, DH * 0.7) + 25 * math.sin(gt * 4 + k)
        o.append(_w_rock(x, y, r.uniform(30, 70), seed + k, (gt * 200 + k * 50) % 360))
    return "\n".join(o)


def _dirn(effects):
    return -1 if any(e[0] == "return" for e in effects) else 1


def _footprints(DW, DH, gy, seed, s, tb, near=None):
    """A trail of prints in the mud, appearing one by one, leading away
    from whoever found them."""
    r = random.Random(seed)
    o = []
    n = 7
    x0, d = (DW * 0.14, 1) if near is None else (near[0] + near[1] * 70, near[1])
    for k in range(n):
        if tb < k * 0.22:
            break
        x = x0 + d * k * DW * 0.075 + r.uniform(-8, 8)
        y = gy - 26 + (k % 2) * 22 + r.uniform(-4, 4)
        ph = _clamp((tb - k * 0.22) / 0.25, 0, 1)
        o.append('<g opacity="%.2f" transform="rotate(-25 %.1f %.1f)">' % (0.85 * ph, x, y))
        o.append(blob(circle_pts(x, y, 11, 10, ry=18), seed + k, "#8f7c62", 0.8, outline=INK, w=2.5))
        for j in range(4):
            o.append(blob(circle_pts(x - 9 + j * 6, y - 24 + (2 if j in (0, 3) else 0), 3, 8), seed + 10 + k * 4 + j, "#8f7c62", 0.3, outline=INK, w=1.6))
        o.append('</g>')
    return "\n".join(o)


def _smoke(DW, DH, gy, seed, s, gt, x=None):
    """A thin grey plume rising past the ridge, from somebody's fire."""
    x = DW * 0.8 if x is None else x
    base = gy - DH * 0.26
    o = []
    for k in range(9):
        ph = ((gt * 0.35 + k * 0.111) % 1.0)
        yy = base - ph * DH * 0.42
        xx = x + 26 * math.sin(ph * 5.5 + k) + ph * 30
        rr = 6 + 22 * ph
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#c9c2b2" opacity="%.2f"/>' % (xx, yy, rr, 0.55 * s * (1 - ph)))
    return "\n".join(o)


def _deer(DW, DH, gy, seed, s, gt, tb, flee=False, dirn=1, near=None):
    """An animal ahead of the hunter: grazing, or bolting off the frame."""
    sz = 120 * (DH / 720.0)
    x0 = DW * 0.8 if dirn > 0 else DW * 0.2
    if near is not None:
        x0 = near[0] + near[1] * DW * 0.22
    y = gy - 60
    if flee:
        u = _clamp(tb / 1.6, 0, 1)
        x = x0 + dirn * (DW * 0.5) * ease(u)
        bob = 26 * abs(math.sin(u * 22))
        run = 1.0
    else:
        x, bob, run = x0 + 6 * math.sin(gt * 0.7), 0.0, 0.0
        u = 0.0
    if x < -sz or x > DW + sz:
        return ""
    o = ['<g transform="translate(0 %.1f)">' % (-bob)]
    o.append(blob([(x - sz * 0.5, y - sz * 0.1), (x + sz * 0.35, y - sz * 0.15), (x + sz * 0.5, y + sz * 0.1), (x + sz * 0.4, y + sz * 0.35), (x - sz * 0.5, y + sz * 0.3)], seed, "#b08a5c", 1.6, outline=INK, w=4))
    o.append(blob([(x + sz * 0.3, y - sz * 0.15), (x + sz * 0.55, y - sz * 0.55), (x + sz * 0.75, y - sz * 0.5), (x + sz * 0.7, y - sz * 0.2), (x + sz * 0.55, y)], seed + 1, "#b08a5c", 1.2, outline=INK, w=3.5))
    for k, lx in enumerate((-0.4, -0.15, 0.15, 0.35)):
        kick = 30 * math.sin(gt * 20 + k * 1.6) * run
        o.append(ink([(x + lx * sz, y + sz * 0.3), (x + (lx + 0.04) * sz + kick, y + sz * 0.9)], 5, seed + 2 + k, amp=0.5, sharp=True))
    o.append(taper((x + sz * 0.62, y - sz * 0.55), (x + sz * 0.5, y - sz * 0.95), 6, 2, seed + 8, color=INK))
    o.append(taper((x + sz * 0.62, y - sz * 0.55), (x + sz * 0.85, y - sz * 0.9), 6, 2, seed + 9, color=INK))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + sz * 0.66, y - sz * 0.42, 4, INK))
    if flee:
        o.append(_streaks(x - dirn * sz * 0.5, y + sz * 0.2, 4, sz * 0.7, seed + 20, dirn, gt, sz * 0.25, op=0.35))
        o.append(_dust(x - dirn * sz * 0.4, y + sz * 0.9, 1.0, seed + 30, gt, 5))
    o.append('</g>')
    if dirn < 0:
        # mirror for an animal on the left facing right
        return '<g transform="translate(%.1f 0) scale(-1 1)">%s</g>' % (2 * x, "\n".join(o))
    return "\n".join(o)


def _blood(DW, DH, gy, seed, s, tb, near=None):
    """A splatter: drops fan out from where it happened and stay."""
    r = random.Random(seed)
    x0 = near[0] if near else DW * 0.5
    o = []
    u = _clamp(tb / 0.35, 0, 1)
    for k in range(int(14 * s) + 6):
        a = r.uniform(-math.pi, 0)
        dist = r.uniform(20, 150) * u
        x = x0 + math.cos(a) * dist * 1.4
        y = gy - 40 + math.sin(a) * dist * 0.5 + 40 * u
        rr = r.uniform(3, 11) * (0.6 + 0.4 * u)
        o.append(blob(circle_pts(x, y, rr, 8, ry=rr * r.uniform(0.5, 1.0)), seed + k, "#b3262e", 0.9, opacity=0.9))
        if k % 3 == 0:
            o.append(ink([(x, y), (x + r.uniform(-14, 14), y + r.uniform(4, 16))], 2.5, seed + 40 + k, amp=0.4, color="#b3262e", opacity=0.8))
    o.append(blob(circle_pts(x0 + (near[1] if near else 1) * 30, gy - 4, 46 * (0.5 + 0.5 * u), 12, ry=12), seed + 90, "#b3262e", 1.6, opacity=0.85))
    return "\n".join(o)


def _eyes(DW, DH, gy, seed, s, gt):
    """Pairs of eyes in the dark at the edges of the frame, blinking."""
    r = random.Random(seed)
    o = []
    n = int(3 + 4 * s)
    k_ = DH / 720.0
    for k in range(n):
        left = k % 2 == 0
        x = (r.uniform(0.03, 0.2) if left else r.uniform(0.8, 0.97)) * DW
        y = gy - r.uniform(40, 200) * k_
        blink = 0.0 if ((gt * 0.7 + k * 0.37) % 3.0) < 0.12 else 1.0
        col = r.choice(("#f2d54a", "#e8f07a", "#f0a040"))
        gap = 16 * k_
        # a patch of dark behind them, so they read in daylight too
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#1c1b22" opacity="%.2f"/>' % (x, y, 46 * k_, 26 * k_, 0.75 * s))
        for dx in (-gap, gap):
            o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="%.2f"/>' % (x + dx, y, 8 * k_, 5.5 * k_ * blink, col, 0.95 * s))
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#1c1b22" opacity="%.2f"/>' % (x + dx, y, 2.2 * k_ * blink, 0.9 * s))
    return "\n".join(o)


def _mammoth(DW, DH, gy, seed, s, gt, near=None):
    """A mammoth on the far ground, big, shaggy, swaying as it walks."""
    k_ = DH / 720.0
    big = s > 1.2                                          # [world] mammoth 2: the reveal, on Jake's ground
    sz = (130 if not big else 150 * min(s, 2.5)) * k_
    d = -1 if (near and near[1] < 0) else 1              # it is ahead of the person
    x = (DW * (0.86 if big else 0.82) if d > 0 else DW * (0.14 if big else 0.18)) + 8 * math.sin(gt * 0.8)
    if big and near and len(near) > 2 and near[2] in ("close", "mid", "detail"):
        # a close shot: the animal is right behind the person, filling the frame
        x = near[0] + d * 300 * k_ + 8 * math.sin(gt * 0.8)
    y = gy - (0 if big else 30) * k_
    s = min(s, 1.0)
    o = ['<g opacity="%.2f" transform="translate(%.1f 0) scale(%d 1) translate(%.1f 0)">' % (0.9 * s, x, -d, -x)]
    fur, dark = "#6a4e3a", "#4a3628"
    # legs first (behind the belly), the pairs swinging against each other
    sw = 8 * k_ * math.sin(gt * 2.4)
    for i_, lx in enumerate((-0.5, -0.28, 0.2, 0.42)):
        o.append(ink([(x + lx * sz, y - sz * 0.3), (x + lx * sz + (sw if i_ % 2 else -sw), y + 2)], 18 * k_, seed + 4 + i_, amp=0.4, color=dark, sharp=True))
    # body: a high shoulder hump sloping to the rump, a shaggy hem
    body = [(x - sz * 0.72, y - sz * 0.2), (x - sz * 0.66, y - sz * 0.7), (x - sz * 0.35, y - sz * 1.02), (x + sz * 0.05, y - sz * 1.12),
            (x + sz * 0.38, y - sz * 1.0), (x + sz * 0.52, y - sz * 0.72), (x + sz * 0.56, y - sz * 0.25)]
    hem = [(x + sz * 0.6 - i_ * sz * 0.12, y - sz * 0.25 + (10 if i_ % 2 else 0) * k_) for i_ in range(12)]
    o.append(blob(body + hem, seed, fur, 2.0, outline=INK, w=4))
    for i_ in range(6):
        hx0 = x - sz * 0.5 + i_ * sz * 0.2
        o.append(ink([(hx0, y - sz * 0.75), (hx0 - sz * 0.03, y - sz * 0.45)], 3 * k_, seed + 20 + i_, amp=0.8, color=dark, opacity=0.6))
    # head: a dome in front of the shoulder, the trunk hanging and curling forward, the tusks
    hx, hy = x + sz * 0.7, y - sz * 0.98                     # the dome sits high, in front of the hump
    o.append(blob(circle_pts(hx, hy, sz * 0.27, 14, ry=sz * 0.3), seed + 1, fur, 1.6, outline=INK, w=4))
    # the trunk: thick at the face, hanging and curling forward at the tip
    o.append(ink([(hx + sz * 0.18, hy + sz * 0.15), (hx + sz * 0.34, hy + sz * 0.55), (hx + sz * 0.3, hy + sz * 0.95 + 6 * k_ * math.sin(gt * 2)), (hx + sz * 0.48, hy + sz * 1.1)], 16 * k_, seed + 2, amp=0.6, color=fur))
    o.append(ink([(hx + sz * 0.18, hy + sz * 0.15), (hx + sz * 0.34, hy + sz * 0.55), (hx + sz * 0.3, hy + sz * 0.95 + 6 * k_ * math.sin(gt * 2)), (hx + sz * 0.48, hy + sz * 1.1)], 4 * k_, seed + 12, amp=0.6, color=INK, opacity=0.35))
    # the tusks: long, curving out and up, ivory with an ink edge
    for sgn in (1, -1):
        pts = [(hx + sz * 0.12, hy + sz * 0.22), (hx + sz * 0.55, hy + sz * 0.42 + sgn * 6 * k_), (hx + sz * 0.9, hy + sz * 0.3), (hx + sz * 1.0, hy - sz * 0.05)]
        o.append(ink(pts, 13 * k_, seed + 3, amp=0.4, color=INK, sharp=True))
        o.append(ink(pts, 9 * k_, seed + 3, amp=0.4, color="#efe6d2", sharp=True))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (hx + sz * 0.1, hy - sz * 0.06, 5 * k_, INK))
    # the ear, a flap on the dome
    o.append(blob(circle_pts(hx - sz * 0.1, hy - sz * 0.02, sz * 0.09, 10, ry=sz * 0.13), seed + 13, dark, 1.0, outline=INK, w=3))
    o.append('</g>')
    return "\n".join(o)


def _elephant(DW, DH, gy, seed, s, gt, near=None):
    """The mammoth's frame, grey and smooth: an elephant on the person's ground."""
    svg = _mammoth(DW, DH, gy, seed, max(s, 1.5), gt, near)
    return svg.replace("#6a4e3a", "#8f8a94").replace("#4a3628", "#6f6a76")


def _train(DW, DH, gy, seed, s, gt, near=None):
    """A train nosed into a drift on the far ground, snow up its side."""
    k_ = DH / 720.0
    d = -1 if (near and near[1] < 0) else 1
    x = DW * (0.78 if d > 0 else 0.22)
    y = gy - 20 * k_
    L, H_ = 420 * k_ * min(s, 1.5), 120 * k_ * min(s, 1.5)
    o = [rect(x - L / 2, y - H_, x + L / 2, y, seed, "#5b8db8", INK, 5)]
    for j in range(6):
        wx = x - L / 2 + 30 * k_ + j * L / 6.5
        o.append(rect(wx, y - H_ * 0.8, wx + L / 12, y - H_ * 0.45, seed + 1 + j, "#cfe6f2", INK, 3))
    for j in range(4):
        o.append(blob(circle_pts(x - L / 2 + 50 * k_ + j * L / 3.3, y + 4, 22 * k_, 12), seed + 10 + j, INK, 1.0))
    o.append(blob([(x + d * L / 2 - d * 20 * k_, y + 10), (x + d * L / 2 + d * 90 * k_, y + 10), (x + d * L / 2 + d * 60 * k_, y - H_ * 1.1), (x + d * L / 2 - d * 60 * k_, y - H_ * 0.6)], seed + 20, "#fbfbf8", 2.0, outline=INK, w=4))
    o.append(blob([(x - L / 2, y - H_), (x + L / 2, y - H_), (x + L / 2 - 10, y - H_ - 22 * k_), (x, y - H_ - 30 * k_), (x - L / 2 + 10, y - H_ - 20 * k_)], seed + 21, "#fbfbf8", 1.6, outline=INK, w=3))
    return "\n".join(o)


def _ship(DW, DH, gy, seed, s, gt, near=None):
    """A cargo ship held in the ice of the water band behind the person."""
    k_ = DH / 720.0
    d = -1 if (near and near[1] < 0) else 1
    x = DW * (0.72 if d > 0 else 0.28)
    y = DH * 0.62
    L = 360 * k_ * min(s, 1.5)
    o = [blob([(x - L / 2, y - 40 * k_), (x + L / 2, y - 40 * k_), (x + L / 2 - 40 * k_, y + 10 * k_), (x - L / 2 + 30 * k_, y + 10 * k_)], seed, "#2b2a33", 1.6, outline=INK, w=4, sharp=True),
         rect(x - L * 0.15, y - 110 * k_, x + L * 0.15, y - 40 * k_, seed + 1, PAPER_LIGHT, INK, 3.5),
         rect(x + L * 0.02, y - 150 * k_, x + L * 0.1, y - 110 * k_, seed + 2, "#e0563f", INK, 3)]
    for j in range(7):
        bx = x - L / 2 - 60 * k_ + j * (L + 120 * k_) / 6
        o.append(blob([(bx - 36 * k_, y + 8 * k_), (bx + 30 * k_, y + 2 * k_), (bx + 40 * k_, y + 22 * k_), (bx - 30 * k_, y + 26 * k_)], seed + 10 + j, "#cfe4ef", 1.2, outline=INK, w=3, sharp=True))
    return "\n".join(o)


# ---- the asteroid ------------------------------------------------------
def _fireball(DW, DH, gy, seed, s, tb, near=None):
    """A second sun crossing the sky: a glowing head with a long trail,
    left to right over the first two seconds, then the flash on the horizon."""
    k_ = DH / 720.0
    u = _clamp(tb / 2.2, 0, 1)
    big = s >= 1.8
    x = DW * (-0.1 + 1.1 * u)
    y = DH * (0.08 + 0.3 * u) if not big else DH * (0.05 + 0.45 * u)
    r = (26 if not big else 44) * k_
    o = ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff3c4" opacity="0.35"/>' % (x, y, r * 4)]
    for j in range(6):
        f = j / 6.0
        tx = x - DW * 0.35 * f * (0.6 + 0.4 * u)
        ty = y - DH * 0.1 * f * (0.6 + 0.4 * u)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (tx, ty, r * (1.2 - f), "#f0a040" if j % 2 else "#e0563f", 0.8 * (1 - f)))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fffdf6" stroke="%s" stroke-width="3"/>' % (x, y, r, "#f0c95c"))
    if u >= 1.0 and big:
        # the impact flash on the horizon, then the column rising
        fl = _clamp((tb - 2.2) / 0.4, 0, 1)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fffdf6" opacity="%.2f"/>' % (DW * 0.98, DH * 0.55, 220 * k_ * fl, 0.9 * (1 - _clamp((tb - 2.6) / 1.5, 0, 1))))
    return "\n".join(o)


def _strike(DW, DH, gy, seed, s, gt, tb, near=None):
    """The whole hit, on the open sea, in order: the rock comes down out of
    the top of the frame and lands on the horizon (0-1.6 s), the flash
    (1.6-2.2 s), a huge white column climbs (2-5 s), then it falls and the
    rings roll out (5 s on). `[world] strike` on an ocean shot."""
    k_ = DH / 720.0
    hy = DH * 0.55
    cx = DW * 0.5
    o = []
    # 1. the rock coming down
    u = _clamp(tb / 1.6, 0, 1)
    if u < 1.0:
        x0, y0 = DW * 1.05, -DH * 0.15
        x, y = _l(x0, cx, u * u), _l(y0, hy, u * u)
        r = 40 * k_ * (0.6 + 0.6 * u)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff3c4" opacity="0.4"/>' % (x, y, r * 3.5))
        for j in range(8):
            f = (j + 1) / 8.0
            tx, ty = _l(x, x0, f * 0.5), _l(y, y0, f * 0.5)
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (tx, ty, r * (1.3 - f), "#f0a040" if j % 2 else "#e0563f", 0.85 * (1 - f)))
        o.append(blob(circle_pts(x, y, r, 12), seed, "#4a4453", 1.6, outline="#f0c95c", w=5))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fffdf6" opacity="0.7"/>' % (x - r * 0.3, y - r * 0.3, r * 0.5))
    # 2. the flash on the horizon
    fl = _clamp((tb - 1.5) / 0.3, 0, 1) * (1 - _clamp((tb - 2.0) / 0.9, 0, 1))
    if fl > 0:
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fffdf6" opacity="%.2f"/>' % (cx, hy, 420 * k_ * fl, 0.95 * fl))
    # 3. the column, up then down, spreading as it falls
    up = ease(_clamp((tb - 1.8) / 3.0, 0, 1))
    fall = ease(_clamp((tb - 5.0) / 2.5, 0, 1))
    H_ = DH * 0.8 * up * (1 - 0.75 * fall)
    W_ = 110 * k_ * (1 + 1.4 * fall) * (0.4 + 0.6 * up)
    if H_ > 2:
        wob = 8 * k_ * math.sin(gt * 3)
        pts = [(cx - W_, hy), (cx - W_ * 0.85, hy - H_ * 0.5), (cx - W_ * 0.6 + wob, hy - H_), (cx + W_ * 0.6 + wob, hy - H_), (cx + W_ * 0.85, hy - H_ * 0.5), (cx + W_, hy)]
        o.append(blob(pts, seed + 1, "#dfeef6", 2.6, outline=INK, w=4))
        o.append(blob([(cx - W_ * 0.5, hy - H_ * 0.6), (cx - W_ * 0.2, hy - H_), (cx + W_ * 0.2, hy - H_), (cx + W_ * 0.4, hy - H_ * 0.6), (cx, hy - H_ * 0.2)], seed + 2, "#fffdf6", 2.2, opacity=0.9))
        # the head of the column boiling out into steam
        r_ = random.Random(seed + 3)
        for j in range(7):
            ang = r_.uniform(0, 6.28)
            rr = W_ * (0.25 + 0.35 * r_.random()) * (0.5 + 0.5 * up)
            o.append(blob(circle_pts(cx + math.cos(ang) * W_ * 0.7 + wob, hy - H_ + math.sin(ang) * 20 * k_ - 10 * k_, rr, 10), seed + 10 + j, "#fffdf6", 1.8, outline=INK, w=3, opacity=0.9))
        # spray falling off the sides
        for j in range(6):
            sx_ = cx + (-1 if j % 2 else 1) * W_ * (1.0 + 0.4 * j / 6)
            sy = hy - H_ * (0.9 - 0.12 * j) + ((gt * 260) % (H_ * 0.5))
            o.append(ink([(sx_, sy), (sx_ + (-1 if j % 2 else 1) * 8 * k_, sy + 40 * k_)], 4 * k_, seed + 20 + j, amp=0.4, color="#fffdf6", opacity=0.8))
    # 4. the rings, rolling out from the base
    if tb > 2.2:
        for j in range(4):
            rr = (tb - 2.2) * 150 * k_ - j * 110 * k_
            if rr > 10:
                o.append(ink(circle_pts(cx, hy + 8 * k_, rr, 28, ry=rr * 0.2), 5 * k_, seed + 30 + j, closed=True, amp=0.5, color="#fffdf6", opacity=0.85))
                o.append(ink(circle_pts(cx, hy + 8 * k_ + 6 * k_, rr, 28, ry=rr * 0.2), 3 * k_, seed + 40 + j, closed=True, amp=0.5, color=INK, opacity=0.35))
    return "\n".join(o)


def _flash(DW, DH, tb, s):
    """The whole frame goes white and comes back, in a beat."""
    a = (1 - ease(_clamp(tb / 1.4, 0, 1))) * _clamp(s, 0, 1)
    return '<rect x="%d" y="%d" width="%d" height="%d" fill="#fffdf6" opacity="%.2f"/>' % (-DW, -DH, DW * 3, DH * 3, 0.95 * a)


def _column(DW, DH, gy, seed, s, gt, tb, near=None):
    """The water column on the horizon: rising over three seconds, then
    falling and spreading into rings. `column 2` is the near view, huge."""
    k_ = DH / 720.0
    big = s >= 1.8
    if big:
        # the near view is the strike's own column, already up
        return _strike(DW, DH, gy, seed, s, gt, tb + 2.6, near)
    hy = DH * 0.55
    cx = DW * (0.78 if not big else 0.5)
    up = ease(_clamp(tb / 3.0, 0, 1))
    fall = ease(_clamp((tb - 3.4) / 2.0, 0, 1))
    H_ = (DH * 0.42 if not big else DH * 0.95) * up * (1 - 0.6 * fall)
    W_ = (60 if not big else 220) * k_ * (1 + 0.8 * fall)
    o = []
    if H_ > 2:
        pts = [(cx - W_, hy), (cx - W_ * 0.8, hy - H_ * 0.6), (cx - W_ * 0.5 + 6 * k_ * math.sin(gt * 3), hy - H_), (cx + W_ * 0.5, hy - H_), (cx + W_ * 0.8, hy - H_ * 0.6), (cx + W_, hy)]
        o.append(blob(pts, seed, "#cfe6f2", 2.4, outline=INK, w=4))
        o.append(blob([(cx - W_ * 0.5, hy - H_), (cx + W_ * 0.5, hy - H_), (cx + W_ * 0.7, hy - H_ - 30 * k_), (cx, hy - H_ - 50 * k_ * (1 + fall)), (cx - W_ * 0.7, hy - H_ - 30 * k_)], seed + 1, "#fffdf6", 2.0, outline=INK, w=3))
    # rings spreading out from the base once it falls
    for j in range(3):
        rr = (W_ * 1.5 + j * 80 * k_) + tb * 90 * k_
        if fall > 0 or tb > 2.5:
            o.append(ink(circle_pts(cx, hy + 6 * k_, rr, 24, ry=rr * 0.18), 4 * k_, seed + 10 + j, closed=True, amp=0.5, color="#fffdf6", opacity=0.7 * (1 - j * 0.25)))
    return "\n".join(o)


def _drain(DW, DH, gy, seed, s, tb, near=None):
    """The sea pulls back: the water band recedes to the horizon over the
    beat, leaving wet sand, weed and a few flapping fish."""
    k_ = DH / 720.0
    u = ease(_clamp(tb / 3.5, 0, 1))
    sea_top = DH * (0.68 - 0.18 * u)
    o = [blob([(-20, sea_top), (DW + 20, sea_top), (DW + 20, DH * 0.72), (-20, DH * 0.72)], seed, "#c9b990", 1.6, opacity=0.95),
         blob([(-20, sea_top - 8 * k_), (DW + 20, sea_top - 8 * k_), (DW + 20, sea_top + 10 * k_), (-20, sea_top + 10 * k_)], seed + 1, "#fffdf6", 1.4, opacity=0.8)]
    r = random.Random(seed)
    for j in range(int(10 * u) + 1):
        fx, fy = r.uniform(0.05, 0.95) * DW, r.uniform(sea_top + 12 * k_, DH * 0.71)
        flip = 6 * k_ * math.sin(tb * 9 + j)
        o.append(blob([(fx - 14 * k_, fy), (fx + 4 * k_, fy - 5 * k_ + flip), (fx + 14 * k_, fy), (fx + 4 * k_, fy + 5 * k_)], seed + 20 + j, "#7fa8b8", 0.6, outline=INK, w=2))
        o.append(blob([(fx - 14 * k_, fy), (fx - 22 * k_, fy - 6 * k_), (fx - 22 * k_, fy + 6 * k_)], seed + 40 + j, "#7fa8b8", 0.4, outline=INK, w=2))
    for j in range(5):
        wx = r.uniform(0.05, 0.95) * DW
        o.append(ink([(wx, DH * 0.7), (wx + 20 * k_, sea_top + 30 * k_ + 20 * k_ * j / 5)], 3 * k_, seed + 60 + j, amp=0.8, color="#5a7a4a", opacity=0.7))
    return "\n".join(o)


def _tsunami(DW, DH, gy, seed, s, gt, tb, near=None):
    """A rising shelf of grey water coming in from the horizon and across
    the frame over the beat. `tsunami 2` goes right through the frame."""
    k_ = DH / 720.0
    big = s >= 1.8
    u = ease(_clamp(tb / 4.0, 0, 1))
    hy = DH * 0.55
    top = hy - (DH * (0.22 if not big else 0.5)) * u
    front = DH * (0.6 + (0.38 if big else 0.16) * u)
    crest = [(-40, top + 20 * k_ * math.sin(gt * 2))]
    for j in range(1, 8):
        crest.append((DW * j / 7, top + 14 * k_ * math.sin(j * 1.7 + gt * 2.5)))
    crest.append((DW + 40, top))
    o = [blob(crest + [(DW + 40, front), (-40, front)], seed, "#6f8798", 2.6, outline=INK, w=5)]
    o.append(blob([(x, y + 6 * k_) for (x, y) in crest] + [(DW + 40, top + 40 * k_), (-40, top + 40 * k_)], seed + 1, "#fffdf6", 2.0, opacity=0.85))
    r = random.Random(seed)
    for j in range(8):
        bx = r.uniform(0, DW)
        by = _l(top + 30 * k_, front - 10 * k_, r.random())
        o.append(blob([(bx - 30 * k_, by), (bx + 26 * k_, by - 6 * k_), (bx + 34 * k_, by + 10 * k_), (bx - 24 * k_, by + 12 * k_)], seed + 10 + j, "#5b4a3a" if j % 2 else "#e9e4d8", 1.2, outline=INK, w=2.5, sharp=True))
    return "\n".join(o)


def _blizzard(DW, DH, gt, seed, s, dirn):
    r = random.Random(seed)
    o = ['<rect x="%d" y="%d" width="%d" height="%d" fill="#dfe6ec" opacity="%.2f"/>' % (-DW, -DH, DW * 3, DH * 3, 0.3 * s)]
    for k in range(int(70 * s) + 20):
        v = r.uniform(700, 1300)
        x = (r.uniform(0, DW + 300) - dirn * v * gt) % (DW + 300) - 150
        y = (r.uniform(0, DH) + gt * 80 * r.uniform(0.5, 1.5)) % DH
        ln = r.uniform(40, 120)
        col = "#ffffff" if k % 3 else "#9fb0bd"
        o.append(ink([(x, y), (x + dirn * ln, y + ln * 0.18)], r.uniform(2.5, 5), seed + k, amp=0.3, color=col, opacity=0.85, sharp=True))
        if k % 4 == 0:
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff" stroke="#9fb0bd" stroke-width="1"/>' % (x, y, r.uniform(3, 7)))
    return "\n".join(o)


def _ember(DW, DH, gy, seed, s, gt, near=None):
    """The glow in the tinder, growing into a flame, in front of whoever is making it."""
    x = (near[0] + near[1] * 60 * (DH / 720.0)) if near else DW * 0.5
    y = gy - 8 * (DH / 720.0)
    u = _clamp(gt % 100 / 100.0, 0, 1)   # placeholder, overridden by tb below
    return x, y


def ember_svg(x, y, tb, gt, seed, sc_, s=1.0):
    """The coal, then the flame, at (x, y): the point where the drill meets
    the board when somebody is making fire, else in front of the first person."""
    u = _clamp(tb / 3.0, 0, 1)
    o = ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f0a040" opacity="%.2f"/>' % (x, y, (6 + 30 * u) * sc_, 0.35 * s),
         '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#e0563f" opacity="%.2f"/>' % (x, y, (3 + 5 * u) * sc_, 0.9 * s)]
    if u > 0.5:
        fl = (u - 0.5) * 2
        flick = 1 + 0.15 * math.sin(gt * 9)
        o.append(blob([(x - 16 * sc_, y), (x + 16 * sc_, y), (x + 8 * sc_, y - 50 * fl * flick * sc_), (x, y - 22 * fl * sc_), (x - 6 * sc_, y - 62 * fl * flick * sc_)], seed + 17, "#e0563f", 2.0))
        o.append(blob([(x - 8 * sc_, y), (x + 8 * sc_, y), (x, y - 30 * fl * flick * sc_)], seed + 18, "#f0c95c", 1.5))
    for j in range(4):
        pp = ((gt * 0.45 + j * 0.25) % 1.0)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#c9c2b2" opacity="%.2f"/>' % (x + 12 * math.sin(pp * 6 + j) * sc_, y - 20 * sc_ - pp * 120 * sc_, (3 + 12 * pp) * sc_, 0.5 * (1 - pp)))
    return "\n".join(o)


def world_back(effects, DW, DH, gy, gt, seed, near=None, skip=()):
    """Behind the cast: the far things leaving, the wind, the motes.
    `near` = (x, facing) of the first person on screen, for things placed
    in front of them (the animal, the prints)."""
    o = []
    dirn = _dirn(effects)
    for name, s, tb in effects:
        if name in skip:
            continue
        if name == "footprints":
            o.append(_footprints(DW, DH, gy, seed + 9, s, tb, near))
        elif name == "smoke":
            o.append(_smoke(DW, DH, gy, seed + 10, s, gt))
        elif name == "deer":
            d = near[1] if near else 1
            o.append(_deer(DW, DH, gy, seed + 11, s, gt, tb, False, d, near))
        elif name == "flee":
            d = near[1] if near else 1
            o.append(_deer(DW, DH, gy, seed + 11, s, gt, tb, True, d, near))
        elif name == "blood":
            o.append(_blood(DW, DH, gy, seed + 12, s, tb, near))
        elif name == "eyes":
            o.append(_eyes(DW, DH, gy, seed + 14, s, gt))
        elif name == "mammoth":
            o.append(_mammoth(DW, DH, gy, seed + 15, s, gt, near))
        elif name == "elephant":
            o.append(_elephant(DW, DH, gy, seed + 15, s, gt, near))
        elif name == "train":
            o.append(_train(DW, DH, gy, seed + 17, s, gt, near))
        elif name == "ship":
            o.append(_ship(DW, DH, gy, seed + 18, s, gt, near))
        elif name == "fireball":
            o.append(_fireball(DW, DH, gy, seed + 19, s, tb, near))
        elif name == "column":
            o.append(_column(DW, DH, gy, seed + 20, s, gt, tb, near))
        elif name == "strike":
            o.append(_strike(DW, DH, gy, seed + 23, s, gt, tb, near))
        elif name == "drain":
            o.append(_drain(DW, DH, gy, seed + 21, s, tb, near))
        elif name == "tsunami":
            o.append(_tsunami(DW, DH, gy, seed + 22, s, gt, tb, near))
        elif name == "ember":
            x, y = _ember(DW, DH, gy, seed + 16, s, gt, near)
            o.append(ember_svg(x, y, tb, gt, seed + 16, DH / 720.0, s))
        elif name == "steam":
            o.append(_steam(DW, DH, gy, gt, seed + 24, s))
        elif name == "plants":
            r = random.Random(seed + 13)
            for k in range(3):
                o.append(_bush(r.uniform(0.08, 0.92) * DW, gy + r.uniform(-4, 30), 0.7 + 0.3 * r.random(), seed + 13 + k))
        if name in ("fly", "return"):
            o.append(_things(DW, DH, gy, gt, seed + 1, dirn, s, 7, False, 700 * s, 120 * (DH / 720.0), 0.75))
            o.append(_wind_lines(DW, DH, gt, seed + 2, dirn, s, 10, 0.22))
        elif name == "wind":
            o.append(_wind_lines(DW, DH, gt, seed + 2, dirn, s, 16, 0.3))
        elif name == "still":
            o.append(_dust_motes(DW, DH, gt, seed + 3, s))
        elif name == "debris":
            o.append(_debris(DW, DH, gy, gt, seed + 4, dirn, s * 0.7))
    return "\n".join(o)


def _snowfall(DW, DH, gt, seed, s, n=80):
    """Snow coming down steadily - slower and softer than the blizzard."""
    r = random.Random(seed)
    o = []
    for k in range(int(n * min(2.0, s)) + 10):
        x = r.uniform(0, DW)
        y = (r.uniform(0, DH) + gt * r.uniform(40, 90)) % DH
        rr = r.uniform(4, 9) * (DH / 720.0)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff" stroke="#8fa3b0" stroke-width="1.5" opacity="0.92"/>' % (x, y, rr))
    return "\n".join(o)


def _frost(DW, DH, tb, seed, s):
    """Ice crystals growing in from the corners of the frame."""
    r = random.Random(seed)
    k = ease(_clamp(tb / 1.2, 0, 1)) * _clamp(s, 0, 1.5)
    if k <= 0:
        return ""
    o = []
    for cx, cy, sx, sy in ((0, 0, 1, 1), (DW, 0, -1, 1), (0, DH, 1, -1), (DW, DH, -1, -1)):
        reach = min(DW, DH) * 0.42 * k
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#dfe9f0" opacity="%.2f"/>' % (cx, cy, reach * 1.1, 0.45 * k))
        for j in range(14):
            a = r.uniform(0.05, 1.5)
            L = reach * r.uniform(0.5, 1.0)
            ex, ey = cx + sx * math.cos(a) * L, cy + sy * math.sin(a) * L
            o.append(ink([(cx + sx * 4, cy + sy * 4), (ex, ey)], r.uniform(2, 4), seed + j, amp=0.5, color="#ffffff", opacity=0.9, sharp=True))
            for m in range(3):
                f = (m + 1) / 4.0
                bx, by = cx + sx * math.cos(a) * L * f, cy + sy * math.sin(a) * L * f
                bl = L * 0.18 * (1 - f)
                o.append(ink([(bx, by), (bx + sx * math.cos(a + 0.9) * bl, by + sy * math.sin(a + 0.9) * bl)], 2, seed + 40 + j * 3 + m, amp=0.3, color="#ffffff", opacity=0.85, sharp=True))
                o.append(ink([(bx, by), (bx + sx * math.cos(a - 0.9) * bl, by + sy * math.sin(a - 0.9) * bl)], 2, seed + 80 + j * 3 + m, amp=0.3, color="#ffffff", opacity=0.85, sharp=True))
    return "\n".join(o)


def _ashfall(DW, DH, gt, seed, s, n=50):
    r = random.Random(seed)
    o = ['<rect x="%d" y="%d" width="%d" height="%d" fill="#5a4a3a" opacity="%.2f"/>' % (-DW, -DH, DW * 3, DH * 3, 0.22 * _clamp(s, 0, 1.5))]
    for k in range(int(n * min(2.0, s)) + 10):
        x = r.uniform(0, DW)
        y = (r.uniform(0, DH) + gt * r.uniform(25, 60)) % DH
        rr = r.uniform(2, 5) * (DH / 720.0)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#3a3540" opacity="0.7"/>' % (x, y, rr))
    return "\n".join(o)


def _steam(DW, DH, gy, gt, seed, s, n=8):
    r = random.Random(seed)
    o = []
    for k in range(int(n * min(2.0, s)) + 2):
        sx = r.uniform(0.05, 0.95) * DW
        ph = (gt * 0.22 + k * 0.13) % 1.0
        sy = gy - 10 - ph * DH * 0.35
        rr = (18 + 40 * ph) * (DH / 720.0)
        o.append(blob(circle_pts(sx, sy, rr, 12, ry=rr * 0.6), seed + k, "#fffdf6", 2.0, opacity=0.7 * (1 - ph)))
    return "\n".join(o)


def world_front(effects, DW, DH, gy, gt, seed):
    """In front of the cast: the near things, the water, the dark."""
    o = []
    dirn = _dirn(effects)
    for name, s, tb in effects:
        if name in ("fly", "return"):
            o.append(_things(DW, DH, gy, gt, seed + 5, dirn, s, 2, True, 1500 * s, 150 * (DH / 720.0), 0.9))
            o.append(_wind_lines(DW, DH, gt, seed + 6, dirn, s, 6, 0.35))
        elif name == "wind":
            o.append(_wind_lines(DW, DH, gt, seed + 6, dirn, s, 6, 0.35))
        elif name == "wave":
            o.append(_wave(DW, DH, gy, tb, s, seed + 7, gt, dirn))
        elif name == "debris":
            o.append(_debris(DW, DH, gy, gt, seed + 8, dirn, s))
        elif name == "blizzard":
            o.append(_blizzard(DW, DH, gt, seed + 9, s, dirn))
        elif name == "dark":
            o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#1c1b22" opacity="%.2f"/>' % (-DW, -DH, DW * 3, DH * 3, 0.55 * _clamp(s, 0, 1) * ease(_clamp(tb / 0.8, 0, 1))))
        elif name == "blackout":
            # the lights die: a cold dark drops over everything, in a beat
            o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#151a26" opacity="%.2f"/>' % (-DW, -DH, DW * 3, DH * 3, 0.62 * _clamp(s, 0, 1.2) * ease(_clamp((tb - 0.3) / 0.5, 0, 1))))
        elif name == "snow":
            o.append(_snowfall(DW, DH, gt, seed + 21, s))
        elif name == "frost":
            o.append(_frost(DW, DH, tb, seed + 22, s))
        elif name == "ash":
            o.append(_ashfall(DW, DH, gt, seed + 23, s))
        elif name == "sun":
            o.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#ffd27a" opacity="%.2f"/>' % (-DW, -DH, DW * 3, DH * 3, 0.12 * _clamp(s, 0, 1.5)))
        elif name == "flash":
            o.append(_flash(DW, DH, tb, s))
    return "\n".join(o)


def world_transform(effects, DW, DH, gt):
    """(rot, dx, dy) for the whole picture: the lurch and the shake."""
    rot = dx = dy = 0.0
    for name, s, tb in effects:
        if name == "tilt":
            d = math.exp(-tb * 1.6)
            rot += 5.5 * s * math.sin(tb * 9) * d
            dx += 14 * s * math.sin(gt * 31) * d
            dy += 9 * s * math.sin(gt * 23 + 1) * d
        elif name == "rumble":
            rot += 1.2 * s * math.sin(gt * 9)
            dx += 5 * s * math.sin(gt * 21)
            dy += 3 * s * math.sin(gt * 17)
        elif name in ("fly", "return"):
            dx += 2.5 * s * math.sin(gt * 27)
            dy += 1.5 * s * math.sin(gt * 19)
    return rot, dx, dy
