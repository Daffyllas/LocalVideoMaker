# -*- coding: utf-8 -*-
"""The domain diagrams (nose, gym, middle ages, body) redrawn in the Inkline look.

Same contract as inkline_art: fn(D, t, label, rng) -> svg. The MEANING of each
one (labels, numbers, parts, what moves over t) is the Pillow version in
horizontal.py; only the drawing language is different: a few confident ink
shapes with flat fills, one or two accents, hand-lettered text.
"""
import math
import random
from inkline_art import diagram, Canvas, draw_on, _num, YELLOW, GREEN, BLUE, PINK, PURPLE
from inkline import (ink, blob, rect, circle_pts, taper, text, label, INK, INK_SOFT, PAPER_LIGHT, SHADOW, RED, ACCENTS, ease, overshoot)

FLESH, SWELL, SKIN, STONE, SEA, LAND, WATER = "#ecbab2", "#ce7474", "#f4d8c0", "#bcb296", "#bad0de", "#d0caac", "#8cb0c6"
DIM = "#8c8890"


def _mix(a, b, f):
    f = max(0.0, min(1.0, f))
    A = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    B = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(int(A[i] + (B[i] - A[i]) * f) for i in range(3))


def _clip(v):
    return max(0.0, min(1.0, v))


def _cap(D, txt, y=0.09, col=INK, k=1.0):
    """The heading across the top, hand-lettered with a red underline that draws on."""
    U = min(D.DW, D.DH)
    return label(D.X(0.5), D.Y(y), str(txt).upper(), int(U * 0.068), D.seed + 40, col, draw=k)


def _dot(x, y, r, col, outline=None, w=3):
    if outline:
        return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (x, y, r, col, outline, w)
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, r, col)


def _air(x, y, L, k, seed, dx=0.0, dy=1.0, n=3, w=4):
    """A few wavy air lines from (x, y) along (dx, dy); k is how much air (opacity)."""
    if k <= 0.02:
        return ""
    o = []
    nx, ny = -dy, dx
    for i in range(n):
        off = (i - (n - 1) / 2.0) * L * 0.28
        pts = []
        for j in range(7):
            f = j / 6.0
            wig = math.sin(f * math.pi * 2.5 + i) * L * 0.07
            pts.append((x + nx * (off + wig) + dx * L * f, y + ny * (off + wig) + dy * L * f))
        o.append(ink(pts, w, seed + i, amp=0.6, color=BLUE, opacity=0.25 + 0.75 * k))
    return "\n".join(o)


def _partial(pts, k):
    """The first k (0..1) of a polyline, by point count, with a moving last point."""
    if k <= 0 or len(pts) < 2:
        return []
    f = k * (len(pts) - 1)
    i = int(f)
    if i >= len(pts) - 1:
        return list(pts)
    fr = f - i
    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
    return list(pts[:i + 1]) + [(x0 + (x1 - x0) * fr, y0 + (y1 - y0) * fr)]


# ================================================================ the nose
@diagram("nasalcycle")
def d_nasalcycle(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.42)
    o = [_cap(D, lab or "ONE SIDE IS DOING THE WORK", k=draw_on(t, 0.0, 0.4))]
    sw = ease(_clip((t - 0.25) / 0.5))                # 0 = left open
    gap, pw, ph = U * 0.22, U * 0.11, U * 0.19
    for i, sg in enumerate((-1, 1)):
        x = cx + sg * gap
        top, bot = cy - ph, cy + ph * 0.6
        o.append(rect(x - pw, top, x + pw, bot, s + i, PAPER_LIGHT, INK, 5, 1.2))
        fill = (1.0 - sw) if sg > 0 else sw
        wd = pw * 1.8 * (0.14 + 0.80 * fill)
        xs = x - sg * pw
        o.append(blob([(xs, top + U * .01), (xs + sg * wd, top + U * .06), (xs + sg * wd * 1.06, (top + bot) / 2),
                       (xs + sg * wd, bot - U * .06), (xs, bot - U * .01)], s + 10 + i, _mix(FLESH, SWELL, fill), 1.6, outline=INK, w=4))
        open_ = 1.0 - fill
        o.append(_air(x + sg * U * .01, bot + U * .02, U * .085, open_, s + 20 + i, n=3))
        o.append(text(x, top - U * .025, "LEFT" if sg < 0 else "RIGHT", int(U * 0.045), INK))
        o.append(text(x, bot + U * .15, "OPEN" if open_ > 0.5 else "BLOCKED", int(U * 0.042), GREEN if open_ > 0.5 else RED))
    # the day strip: the same swap, six times, so it reads as a rhythm
    y = cy + ph * 0.6 + U * .24
    x0, x1 = D.X(0.14), D.X(0.86)
    for k in range(6):
        xa, xb = x0 + (x1 - x0) * k / 6, x0 + (x1 - x0) * (k + 1) / 6
        on = k % 2 == 0
        o.append(rect(xa, y - U * .038, xb - U * .006, y, s + 30 + k, BLUE if on else FLESH, INK, 3, 1.0))
        o.append(text((xa + xb) / 2, y - U * .008, "L" if on else "R", int(U * 0.032), PAPER_LIGHT))
    o.append(text(cx, y + U * .06, "ABOUT EVERY FOUR HOURS, ALL DAY", int(U * 0.036), INK_SOFT))
    return "\n".join(o)


@diagram("turbinate")
def d_turbinate(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.47)
    o = [_cap(D, lab or "IT SWELLS ON PURPOSE", k=draw_on(t, 0.0, 0.4))]
    top, bot = cy - U * 0.2, cy + U * 0.2
    hw = min(D.DW * 0.4, U * 0.4)
    o.append(blob(circle_pts(cx, cy, hw, 26, ry=U * 0.27), s, SKIN, 3.0, outline=INK, w=5))
    o.append(rect(cx - U * .012, top, cx + U * .012, bot, s + 1, "#eee4d8", INK, 3.5, 1.0))
    for i, sg in enumerate((-1, 1)):
        ox = cx + sg * U * .02
        wall = cx + sg * hw * 0.74
        o.append(blob([(ox, top), (wall, top + U * .04), (wall + sg * U * .02, cy), (wall, bot - U * .04), (ox, bot)],
                      s + 2 + i, PAPER_LIGHT, 1.4, outline=INK, w=4))
        fill = (1.0 - ease(t)) if sg > 0 else ease(t)
        for k in range(3):
            sy = top + (bot - top) * (0.22 + k * 0.26)
            reach = (wall - ox) * sg * 0.72 * (0.30 + 0.74 * fill) * (1.0 - k * 0.12)
            o.append(blob([(wall, sy - U * .05), (wall - sg * reach, sy - U * .03), (wall - sg * reach * 1.04, sy + U * .03), (wall, sy + U * .06)],
                          s + 10 + i * 3 + k, _mix(FLESH, SWELL, fill), 1.4, outline=INK, w=3.5))
        o.append(_air(ox + sg * U * .10, top + U * .03, U * .16, 1.0 - fill, s + 20 + i, n=2))
    o.append(text(cx, top - U * .03, "SEPTUM", int(U * 0.036), INK_SOFT))
    if t > 0.55:
        o.append(text(cx, cy + U * 0.34, "blood fills it, and the gap closes", int(U * 0.04), INK_SOFT))
    return "\n".join(o)


@diagram("nosetest")
def d_nosetest(D, t, lab, rng):
    # Must NOT move: the reveal belongs to the viewer's own body.
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.5)
    o = [_cap(D, lab or "DO IT NOW", y=0.1)]
    o.append(text(cx, D.Y(0.1) + U * .08, "Cover one nostril.", int(U * 0.05), INK))
    o.append(text(cx, D.Y(0.1) + U * .14, "Breathe. Then swap.", int(U * 0.05), INK))
    gap = min(D.DW * 0.21, U * 0.24)
    for sg, name in ((-1, "LEFT"), (1, "RIGHT")):
        x = cx + sg * gap
        r = U * 0.11
        # a nose from the front: a soft wedge with two nostrils
        o.append(blob([(x, cy - r), (x + r * .45, cy + r * .2), (x + r * .7, cy + r * .75), (x + r * .25, cy + r), (x, cy + r * .8),
                       (x - r * .25, cy + r), (x - r * .7, cy + r * .75), (x - r * .45, cy + r * .2)], s + sg, SKIN, 1.8, outline=INK, w=5))
        for a in (-1, 1):
            o.append(blob(circle_pts(x + a * r * .38, cy + r * .68, r * .16, 10, ry=r * .1), s + 5 + a, INK, 0.6))
        if sg < 0:
            fy = cy + r * .5
            o.append(taper((x + r * 2.4, fy + r * .5), (x + r * .6, fy), U * .06, U * .052, s + 7, "#eec8a8"))
            o.append(blob(circle_pts(x + r * .6, fy, U * .034, 14, ry=U * .03), s + 8, "#eec8a8", 1.0, outline=INK, w=3))
            o.append(blob(circle_pts(x + r * .75, fy - U * .006, U * .018, 10, ry=U * .015), s + 9, "#fae6d6", 0.6, outline=INK, w=2))
        else:
            o.append(_air(x + r * .9, cy + r * .3, U * .22, 1.0, s + 11, dx=1.0, dy=0.1, n=3))
        o.append(text(x, cy + r * 1.55, name, int(U * 0.045), INK))
    o.append(text(cx, cy + U * .28, "One of them is easier.", int(U * 0.042), INK_SOFT))
    o.append(text(cx, cy + U * .33, "That is the side doing the work.", int(U * 0.042), INK_SOFT))
    return "\n".join(o)


# ================================================================= the gym
@diagram("strength")
def d_strength(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHY IT STOPS WORKING", k=draw_on(t, 0.0, 0.4))]
    x0, x1 = D.X(0.1), D.X(0.92)
    y0 = D.Y(0.5) + U * 0.2
    y1 = y0 - U * 0.38
    o.append(ink([(x0, y0), (x1, y0)], 4, s + 1, color=DIM, sharp=True))
    o.append(ink([(x0, y0), (x0, y1)], 4, s + 2, color=DIM, sharp=True))
    pts = [(x0 + (x1 - x0) * k / 40.0, y0 - (y0 - y1) * (1.0 - math.exp(-3.4 * k / 40.0)) * 0.92) for k in range(41)]
    seg = _partial(pts, t)
    if len(seg) > 1:
        o.append(ink(seg, 7, s + 3, amp=0.8, color=RED))
    if t > 0.30:
        o.append(text(x0 + (x1 - x0) * 0.2, y0 - (y0 - y1) * 0.2, "NEWBIE GAINS", int(U * 0.045), INK))
    if t > 0.72:
        kx = x0 + (x1 - x0) * 0.52
        o.append(ink([(kx, y1), (kx, y0)], 3, s + 4, color=DIM, dash="10 8", sharp=True))
        o.append(text(x0 + (x1 - x0) * 0.77, y0 - (y0 - y1) * 0.4, "THE PLATEAU", int(U * 0.05), RED))
        o.append(text(x0 + (x1 - x0) * 0.77, y0 - (y0 - y1) * 0.4 + U * .046, "same work, nothing back", int(U * 0.034), INK_SOFT))
    o.append(text((x0 + x1) / 2, y0 + U * .06, "WEEKS", int(U * 0.038), INK_SOFT))
    return "\n".join(o)


@diagram("calories")
def d_calories(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "IN AND OUT", k=draw_on(t, 0.0, 0.4))]
    a, b_ = rng if rng else (2600.0, 2100.0)
    base = D.Y(0.5) + U * 0.22
    top = base - U * 0.42
    hi = max(a, b_) or 1.0
    bw = min(D.X(0.095), U * 0.13)
    for i, (name, val, col) in enumerate((("IN", a, ACCENTS[1]), ("OUT", b_, GREEN))):
        f = ease(_clip(t * 2.2 - i * 0.5))
        x = D.X(0.5) + (i - 0.5) * min(D.X(0.34), U * 0.4)
        h = (base - top) * (val / hi) * f
        if h > 2:
            o.append(rect(x - bw, base - h, x + bw, base, s + i, col, INK, 5, 1.4))
        if f > 0.6:
            o.append(text(x, base - U * .04, name, int(U * 0.05), PAPER_LIGHT))
            o.append(text(x, base - h - U * .03, "{:,.0f}".format(val), int(U * 0.052), col))
    o.append(ink([(D.X(0.12), base), (D.X(0.88), base)], 5, s + 5, sharp=True))
    if t > 0.86 and a != b_:
        word = "surplus" if a > b_ else "deficit"
        o.append(text(D.X(0.5), D.Y(0.09) + U * .09, "{:,.0f} a day {}".format(abs(a - b_), word), int(U * 0.05), RED))
    return "\n".join(o)


@diagram("protein")
def d_protein(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHAT A DAY LOOKS LIKE", k=draw_on(t, 0.0, 0.4))]
    items = [("4 eggs", 24), ("chicken breast", 31), ("greek yoghurt", 17), ("a shake", 25), ("beef mince", 26), ("tin of tuna", 27)]
    target = 150
    base = D.Y(0.5) + U * 0.1
    x0, x1 = D.X(0.08), D.X(0.92)
    total = 0
    bh = U * 0.12
    for i, (name, g) in enumerate(items):
        f = _clip(t * (len(items) + 0.6) - i)
        fx0 = x0 + (x1 - x0) * total / float(target)
        total += g
        fx1 = x0 + (x1 - x0) * total / float(target)
        if f <= 0:
            continue
        fx1 = fx0 + (fx1 - fx0) * ease(f)
        o.append(rect(fx0, base - bh, fx1, base, s + i, ACCENTS[i % len(ACCENTS)], INK, 4, 1.2))
        if f > 0.7:
            o.append(text((fx0 + fx1) / 2, base - bh * 0.4, "%dg" % g, int(U * 0.036), PAPER_LIGHT))
            o.append(text((fx0 + fx1) / 2, base - bh - U * (.03 + .05 * (i % 2)), name, int(U * 0.03 if D.P else U * 0.033), INK_SOFT))
    o.append(ink([(x1, base - bh - U * .03), (x1, base + U * .05)], 5, s + 20, color=RED, sharp=True))
    o.append(text(x1, base + U * .1, "%dg" % target, int(U * 0.045), RED))
    if t > 0.9:
        o.append(text(D.X(0.5) - U * .1, base + U * .1, "%dg so far" % total if total < target else "%dg. that is the day" % total, int(U * 0.04), INK_SOFT))
    return "\n".join(o)


@diagram("zones")
def d_zones(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHERE YOUR HEART IS", k=draw_on(t, 0.0, 0.4))]
    bands = [("EASY", "you could hold a conversation", BLUE), ("STEADY", "most of the work lives here", GREEN),
             ("TEMPO", "comfortably hard", YELLOW), ("HARD", "minutes, not hours", ACCENTS[1]), ("MAX", "seconds", RED)]
    x0, x1 = D.X(0.1), D.X(0.5 if not D.P else 0.56)
    base = D.Y(0.5) + U * 0.3
    bh = U * 0.1
    for i, (name, why, col) in enumerate(bands):
        y = base - (i + 1) * bh
        o.append(rect(x0, y, x1, y + bh - U * .008, s + i, col, INK, 4, 1.2))
        o.append(text((x0 + x1) / 2, y + bh * 0.62, name, int(U * 0.042), PAPER_LIGHT))
        if not D.P:
            o.append(text(x1 + U * .04, y + bh * 0.6, why, int(U * 0.034), INK_SOFT, "start"))
        else:
            o.append(text(x1 + U * .03, y + bh * 0.6, why.split(",")[0] if len(why) > 18 else why, int(U * 0.028), INK_SOFT, "start"))
    ny = base - (base - (base - 5 * bh)) * ease(_clip(t))
    o.append(ink([(x0 - U * .03, ny), (x1 + U * .02, ny)], 6, s + 10, sharp=True))
    o.append(_dot(x0 - U * .045, ny, U * .024, RED, INK, 3.5))
    return "\n".join(o)


@diagram("recovery")
def d_recovery(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "YOU GROW AFTERWARDS", k=draw_on(t, 0.0, 0.4))]
    x0, x1 = D.X(0.1), D.X(0.92)
    my = D.Y(0.5) + U * 0.04
    o.append(ink([(x0, my), (x1, my)], 3, s + 1, color=DIM, dash="10 8", sharp=True))
    pts = []
    for k in range(45):
        f = k / 44.0
        if f < 0.14:
            v = 0.0
        elif f < 0.30:
            v = -(f - 0.14) / 0.16
        else:
            v = -1.0 + 1.36 * (1 - math.exp(-3.2 * (f - 0.30) / 0.70))
        pts.append((x0 + (x1 - x0) * f, my - v * U * .17))
    seg = _partial(pts, t)
    if len(seg) > 1:
        o.append(ink(seg, 7, s + 2, amp=0.8, color=RED))
    for f, name, sub in ((0.22, "THE SESSION", "damage"), (0.52, "SLEEP", "repair"), (0.88, "STRONGER", "than before")):
        if t < f - 0.04:
            continue
        x = x0 + (x1 - x0) * f
        o.append(ink([(x, my - U * .2), (x, my + U * .2)], 2.5, s + 5 + int(f * 10), color=DIM, sharp=True))
        o.append(text(x, my - U * .26, name, int(U * 0.04 if not D.P else U * 0.034), INK))
        o.append(text(x, my - U * .22, sub, int(U * 0.03), INK_SOFT))
    o.append(text((x0 + x1) / 2, my + U * .27, "48 HOURS", int(U * 0.04), INK_SOFT))
    return "\n".join(o)


@diagram("sets")
def d_sets(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx = D.X(0.5)
    o = [_cap(D, lab or "THREE SETS OF TEN", k=draw_on(t, 0.0, 0.4))]
    rows_, cols_ = 3, 10
    pitch = min(D.DW * 0.074, U * 0.078)
    bw, bh = pitch * 0.82, U * 0.085
    gx = cx - (cols_ * pitch - (pitch - bw)) / 2 + (U * 0.04 if D.P else U * 0.05)
    gy = D.Y(0.5) - U * 0.12
    done = int(rows_ * cols_ * min(1.0, t * 1.05))
    for r_ in range(rows_):
        for c in range(cols_):
            i = r_ * cols_ + c
            x, y = gx + c * pitch, gy + r_ * (bh + U * .038)
            o.append(rect(x, y, x + bw, y + bh, s + i, ACCENTS[r_] if i < done else PAPER_LIGHT, INK, 3.5, 1.0))
        o.append(text(gx - U * .03, gy + r_ * (bh + U * .038) + bh * 0.62, "SET %d" % (r_ + 1), int(U * 0.036), INK_SOFT, "end"))
    if t > 0.94:
        o.append(text(cx, gy + 3 * (bh + U * .038) + U * .06, "thirty hard reps, and not one easy one", int(U * 0.04), INK_SOFT))
    return "\n".join(o)


# ========================================================= the middle ages
@diagram("feudal")
def d_feudal(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx = D.X(0.5)
    o = [_cap(D, lab or "WHO OWED WHAT TO WHOM", k=draw_on(t, 0.0, 0.4))]
    tiers = [("PEASANTS", "9 in every 10", GREEN), ("KNIGHTS", "fight for the lord", BLUE), ("LORDS", "hold the land", PURPLE), ("THE KING", "owns all of it", RED)]
    base_y = D.Y(0.5) + U * 0.3
    th = U * 0.135
    wide = min(D.DW * 0.4, U * 0.44)
    for i, (name, sub, col) in enumerate(tiers):
        f = _clip(t * 4.4 - i)
        if f <= 0:
            continue
        y1 = base_y - i * th
        y0 = y1 - th * 0.9 * ease(f)
        half = wide * (1 - i * 0.22)
        o.append(blob([(cx - half, y1), (cx + half, y1), (cx + half * 0.8, y0), (cx - half * 0.8, y0)], s + i, col, 1.4, outline=INK, w=5, sharp=True))
        if f > 0.72:
            cy_ = (y0 + y1) / 2
            o.append(text(cx, cy_ - U * .002, name, int(U * 0.048), PAPER_LIGHT))
            o.append(text(cx, cy_ + U * .04, sub, int(U * 0.03), PAPER_LIGHT))
    return "\n".join(o)


@diagram("plague")
def d_plague(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    W, H = D.DW, D.DH
    o = [rect(-20, -20, W + 20, H + 20, s, SEA, None, 0, 0)]
    coast = [(-20, H * .44), (W * .16, H * .38), (W * .30, H * .52), (W * .46, H * .44), (W * .62, H * .58), (W * .78, H * .48), (W + 20, H * .56)]
    o.append(blob([(-20, -20), (W + 20, -20)] + coast[::-1], s + 1, LAND, 2.0, outline=INK, w=5))
    o.append(_cap(D, lab or "HOW FAST IT MOVED", col="#96282c", k=draw_on(t, 0.0, 0.4)))
    ports = [(0.06, 0.452, "1347"), (0.24, 0.478, "1348"), (0.45, 0.452, "1348"), (0.66, 0.588, "1349"), (0.93, 0.548, "1350")]
    if D.P:
        ports = [(0.1 + (fx - 0.06) * 0.9, fy, yr) for fx, fy, yr in ports]
    for i in range(len(ports) - 1):
        f = _clip(t * (len(ports) - 0.2) - i)
        if f <= 0:
            continue
        (x0, y0), (x1, y1) = (W * ports[i][0], H * ports[i][1]), (W * ports[i + 1][0], H * ports[i + 1][1])
        pts = [(x0 + (x1 - x0) * k / 12.0, y0 + (y1 - y0) * k / 12.0 + math.sin(k / 12.0 * math.pi) * U * .11) for k in range(13)]
        seg = _partial(pts, f)
        if len(seg) > 1:
            o.append(ink(seg, 5, s + 10 + i, amp=0.8, color="#96282c", dash="14 9"))
    for i, (fx, fy, yr) in enumerate(ports):
        f = _clip(t * (len(ports) - 0.2) - i + 1.0)
        if f <= 0:
            continue
        x, y = W * fx, H * fy
        rr = U * (.014 + .03 * ease(f))
        o.append(blob(circle_pts(x, y, rr, 12), s + 20 + i, RED, 0.8, outline=INK, w=4))
        if f > 0.5:
            o.append(text(x, y - rr - U * .02, yr, int(U * 0.042), INK))
    return "\n".join(o)


@diagram("castle")
def d_castle(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    W, H = D.DW, D.DH
    gy = H * 0.82 if not D.P else H * 0.72
    ty = gy - U * 0.3                                 # the top of the mound
    o = [rect(-20, gy, W + 20, H + 20, s, "#968460", INK, 5, 1.5)]
    o.append(blob([(W * .06, gy), (W * .14, gy + U * .1), (W * .28, gy + U * .1), (W * .36, gy)], s + 1, WATER, 1.5, outline=INK, w=4))
    o.append(blob([(W * .34, gy), (W * .46, ty), (W * .80, ty), (W * .94, gy)], s + 2, "#a6946c", 2.0, outline=INK, w=5, sharp=True))
    f3 = _clip(t * 4.4 - 2)
    if f3 > 0:
        kh = U * .24 * ease(f3)
        o.append(rect(W * .54, ty - kh, W * .72, ty, s + 3, STONE, INK, 5, 1.2))
        for k in range(4):
            x0 = W * .54 + W * .18 * k / 4.0
            o.append(rect(x0, ty - kh - U * .032, x0 + W * .024, ty - kh, s + 4 + k, "#d0c6a8", INK, 3, 1.0))
    f4 = _clip(t * 4.4 - 3)
    if f4 > 0:
        o.append(rect(W * .84, gy - U * .25 * ease(f4), W * .93, gy, s + 8, STONE, INK, 5, 1.2))
    o.append(_cap(D, lab or "WHY IT DID NOT FALL", k=draw_on(t, 0.0, 0.4)))
    for i, (fx, fy, name, sub) in enumerate(((0.17, gy - U * .55, "MOAT", "no digging under water"), (0.40, gy - U * .42, "MOUND", "they attack uphill"),
                                             (0.63, gy - U * .64, "KEEP", "the last room standing"), (0.885, gy - U * .42, "WALL", "one gate, watched"))):
        if _clip(t * 4.4 - i) < 0.55:
            continue
        x = W * fx
        o.append(text(x, fy, name, int(U * 0.048), INK))
        o.append(text(x, fy + U * .04, sub, int(U * 0.028 if D.P else U * 0.03), INK_SOFT))
        o.append(ink([(x, fy + U * .06), (x, fy + U * (.15 if i != 2 else .09))], 2.5, s + 10 + i, color=DIM, sharp=True))
    return "\n".join(o)


@diagram("siegeplan")
def d_siegeplan(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.5) - U * 0.02
    R = U * 0.235
    o = [_cap(D, lab or "NOBODY CLIMBED THE WALLS", k=draw_on(t, 0.0, 0.4))]
    for k in range(3):
        rr = R * (0.34 + k * 0.11)
        o.append(ink(circle_pts(cx, cy, rr, 24, ry=rr * .86), 3, s + k, closed=True, amp=1.0, color="#a09682"))
    o.append(rect(cx - R * .26, cy - R * .24, cx + R * .26, cy + R * .24, s + 5, STONE, INK, 5, 1.2))
    for i in range(10):
        f = _clip(t * 1.6 - i / 10.0)
        if f <= 0:
            continue
        a = math.radians(-90 + i * 36.0)
        rr = R * (1.34 - 0.28 * ease(f))
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.86
        o.append(blob(circle_pts(x, y, U * .022, 10), s + 10 + i, RED if i % 3 == 0 else "#605c64", 0.8, outline=INK, w=3))
    if t > 0.55:
        o.append(text(cx, cy + R * 1.5 + U * .02, "THEY WAIT", int(U * 0.055), RED))
        o.append(text(cx, cy + R * 1.5 + U * .07, "the food runs out before the walls do", int(U * 0.034), INK_SOFT))
    return "\n".join(o)


@diagram("traderoute")
def d_traderoute(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHAT CAME UP THE ROAD", k=draw_on(t, 0.0, 0.4))]
    stops = [("SILK", 0.10), ("SPICE", 0.32), ("SILVER", 0.54), ("WOOL", 0.76), ("HOME", 0.94)]
    y = D.Y(0.5) + U * 0.06
    path = [(D.X(0.08 + 0.88 * k / 30.0), y + math.sin(k / 30.0 * math.pi * 2.2) * U * .1) for k in range(31)]
    o.append(ink(path, 4, s + 1, amp=0.6, color="#c6c0b0", dash="12 10"))
    upto = max(2, int(31 * t))
    o.append(ink(path[:upto], 7, s + 2, amp=0.6, color="#b08034"))
    for j, (name, fx) in enumerate(stops):
        k = max(0, min(30, int((fx - 0.08) / 0.88 * 30)))
        px, py = path[k]
        done = upto > k
        o.append(blob(circle_pts(px, py, U * .022, 12), s + 10 + j, YELLOW if done else PAPER_LIGHT, 0.8, outline=INK, w=4))
        o.append(text(px, py - U * .05 - (U * .04 if D.P and j % 2 else 0), name, int(U * 0.04), INK if done else DIM))
    return "\n".join(o)


@diagram("yearwheel")
def d_yearwheel(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.5) + U * 0.03
    R = U * 0.22
    o = [_cap(D, lab or "THE YEAR EVERYBODY WORKED", y=0.08, k=draw_on(t, 0.0, 0.4))]
    for i, (name, col) in enumerate((("PLOUGH", "#927652"), ("SOW", GREEN), ("HARVEST", YELLOW), ("SLAUGHTER", "#b0524a"))):
        a0 = math.radians(-90 + i * 90)
        pts = [(cx, cy)] + [(cx + math.cos(a0 + math.pi / 2 * j / 10) * R, cy + math.sin(a0 + math.pi / 2 * j / 10) * R) for j in range(11)]
        o.append(blob(pts, s + i, col, 1.0, outline=INK, w=5, sharp=True))
        a = a0 + math.pi / 4
        o.append(text(cx + math.cos(a) * R * 1.3, cy + math.sin(a) * R * 1.3 + U * .012, name, int(U * 0.042), INK))
    ang = math.radians(-90 + 360 * t)
    o.append(taper((cx, cy), (cx + math.cos(ang) * R * .88, cy + math.sin(ang) * R * .88), U * .02, U * .008, s + 8))
    o.append(blob(circle_pts(cx, cy, U * .03, 12), s + 9, PAPER_LIGHT, 0.8, outline=INK, w=4))
    return "\n".join(o)


@diagram("ordeal")
def d_ordeal(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    W = D.DW
    wy = D.Y(0.5)
    o = [rect(-20, wy, W + 20, wy + U * .26, s, WATER, INK, 4, 1.5)]
    for k in range(4):
        yy = wy + U * (.06 + k * .05)
        o.append(ink([(-20, yy), (W + 20, yy)], 2.5, s + 1 + k, amp=2.0, color="#aac8d8"))
    o.append(_cap(D, lab or "THE SWIMMING TEST", col="#96282c", k=draw_on(t, 0.0, 0.4)))
    for sg, (fx, name, verdict, col) in enumerate(((0.27, "SHE FLOATS", "GUILTY - she burns", RED), (0.73, "SHE SINKS", "INNOCENT - she drowns", "#384a7a"))):
        f = _clip(t * 2.3 - sg)
        if f <= 0:
            continue
        x = W * fx
        top = wy - U * .07 + (U * .1 * ease(f) if sg else 0)
        o.append(blob(circle_pts(x, top + U * .06, U * .05, 14, ry=U * .06), s + 10 + sg, PAPER_LIGHT, 1.2, outline=INK, w=4))
        o.append(ink([(x, top + U * .11), (x, top + U * .22)], 7, s + 12 + sg, amp=0.6))
        for a in (-1, 1):
            o.append(ink([(x, top + U * .145), (x + a * U * .08, top + U * .205)], 5, s + 14 + sg + a, amp=0.6))
        if f > 0.4:
            o.append(text(x, wy - U * .22, name, int(U * 0.05 if not D.P else U * 0.042), INK))
            o.append(text(x, wy - U * .17, verdict, int(U * 0.034 if not D.P else U * 0.028), col))
    if t > 0.86:
        o.append(text(D.X(0.5), wy + U * .34, "THERE WAS NO THIRD ANSWER", int(U * 0.05), "#96282c"))
    return "\n".join(o)


# =============================================================== the body
BODY_PARTS = {
    'head': (0.50, 0.075, 0.9), 'brain': (0.50, 0.060, 0.8), 'face': (0.50, 0.095, 0.7), 'neck': (0.50, 0.170, 0.5),
    'shoulder': (0.26, 0.205, 0.8), 'shoulders': (0.50, 0.200, 1.6), 'chest': (0.50, 0.275, 1.4), 'heart': (0.44, 0.270, 0.8),
    'lungs': (0.50, 0.265, 1.3), 'arm': (0.19, 0.380, 0.9), 'arms': (0.50, 0.380, 2.0), 'bicep': (0.21, 0.320, 0.7),
    'elbow': (0.17, 0.430, 0.5), 'hand': (0.14, 0.570, 0.5), 'back': (0.50, 0.300, 1.4), 'spine': (0.50, 0.330, 0.9),
    'shoulderblade': (0.58, 0.250, 0.7), 'liver': (0.57, 0.375, 0.8), 'kidney': (0.57, 0.415, 0.6), 'stomach': (0.50, 0.385, 1.0),
    'gut': (0.50, 0.445, 1.1), 'core': (0.50, 0.430, 1.2), 'abs': (0.50, 0.430, 1.2), 'hip': (0.50, 0.510, 1.1), 'hips': (0.50, 0.510, 1.1),
    'leg': (0.38, 0.720, 1.0), 'legs': (0.50, 0.720, 1.8), 'quad': (0.38, 0.630, 0.9), 'hamstring': (0.62, 0.630, 0.9),
    'knee': (0.38, 0.765, 0.5), 'calf': (0.38, 0.865, 0.7), 'ankle': (0.38, 0.950, 0.4), 'foot': (0.38, 0.980, 0.5),
}


def _bcap(D, txt, col=INK):
    U = min(D.DW, D.DH)
    return text(D.X(0.06), D.Y(0.09) + U * .03, str(txt).upper(), int(U * 0.068), col, "start")


def _bnum(D, txt):
    U = min(D.DW, D.DH)
    return text(D.X(0.94), D.Y(0.09) + U * .03, txt, int(U * 0.064), RED, "end")


@diagram("blindspot")
def d_blindspot(D, t, lab, rng):
    # Must NOT animate: the dot vanishing is the viewer's own blind spot.
    U = min(D.DW, D.DH)
    cy = D.Y(0.5)
    cxx, dxx = D.X(0.3), D.X(0.7)
    arm, w = U * 0.085, max(9, U * 0.02)
    o = [rect(-20, -20, D.DW + 20, D.DH + 20, D.seed, PAPER_LIGHT, None, 0, 0)]
    o.append(ink([(cxx - arm, cy), (cxx + arm, cy)], w, 0, amp=0.0, sharp=True))
    o.append(ink([(cxx, cy - arm), (cxx, cy + arm)], w, 0, amp=0.0, sharp=True))
    o.append(_dot(dxx, cy, U * 0.062, INK))
    o.append(text(D.X(0.5), D.Y(0.13) + U * .03, str(lab or "CLOSE YOUR LEFT EYE").upper(), int(U * 0.06), INK))
    o.append(text(D.X(0.5), D.Y(0.78), "STARE AT THE CROSS. MOVE CLOSER.", int(U * 0.042), INK_SOFT))
    return "\n".join(o)


@diagram("muscle")
def d_muscle(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.5)
    o = [_bcap(D, lab or "MUSCLE FIBRE")]
    n = 7
    x0, x1 = D.X(0.14), D.X(0.86)
    span = U * 0.3
    tear = _clip((t - 0.30) / 0.22)
    heal = _clip((t - 0.58) / 0.34)
    grow = 1.0 + 0.55 * heal
    for i in range(n):
        y = cy - span * 0.5 + span * i / (n - 1.0)
        w = max(5, U * 0.016) * (1.0 if tear < 1 else grow)
        col = _mix(RED, PAPER_LIGHT, 0.35 - 0.25 * heal)
        gap = 0.30 + 0.42 * ((i * 7 % 5) / 4.0)
        if not (tear > 0.05 and heal < 0.95):
            o.append(ink([(x0, y), ((x0 + x1) / 2, y), (x1, y)], w, s + i, amp=1.6, color=col))
        else:
            g = (x1 - x0) * 0.035 * tear * (1 - heal)
            mx = x0 + (x1 - x0) * gap
            o.append(ink([(x0, y), (mx - g, y + g * 0.5)], w, s + i, amp=1.2, color=col))
            o.append(ink([(mx + g, y - g * 0.5), (x1, y)], w, s + 10 + i, amp=1.2, color=col))
            o.append(_dot(mx, y, w * 0.9, RED))
    stage = "INTACT" if tear < 0.05 else ("TORN" if heal < 0.5 else "REPAIRED THICKER")
    o.append(label(cx, cy + span * 0.75 + U * .04, stage, int(U * 0.06), s + 30, RED if heal < 0.5 else GREEN))
    if rng:
        o.append(_bnum(D, "%.0f%%" % (rng[0] + (rng[1] - rng[0]) * t)))
    return "\n".join(o)


@diagram("heartbeat")
def d_heartbeat(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    o = [_bcap(D, lab or "HEART RATE")]
    x0, x1 = D.X(0.08), D.X(0.92)
    mid, amp = D.Y(0.5), U * 0.16
    lo, hi = rng if rng else (62.0, 165.0)
    for g in range(12):
        x = x0 + (x1 - x0) * g / 11.0
        o.append(ink([(x, mid - amp * 1.5), (x, mid + amp * 1.5)], 2, s + g, amp=0.3, color=SHADOW, sharp=True))
    for g in (-1, 0, 1):
        o.append(ink([(x0, mid + amp * g), (x1, mid + amp * g)], 2, s + 20 + g, amp=0.3, color=SHADOW, sharp=True))
    pts, x = [], x0
    while x < x1:
        bpm = lo + (hi - lo) * (x - x0) / float(x1 - x0)
        w = (x1 - x0) * (52.0 / max(30.0, bpm)) * 0.30
        pts += [(x, mid), (x + w * .18, mid), (x + w * .26, mid + amp * .18), (x + w * .34, mid), (x + w * .40, mid + amp * .22),
                (x + w * .46, mid - amp), (x + w * .52, mid + amp * .46), (x + w * .62, mid), (x + w * .76, mid - amp * .26), (x + w * .90, mid), (x + w, mid)]
        x += w
    keep = max(2, int(len(pts) * min(1.0, t * 1.05)))
    o.append(ink(pts[:keep], max(5, U * .009), s + 30, amp=0.4, color=RED, sharp=True))
    o.append(_bnum(D, "%.0f BPM" % (lo + (hi - lo) * t)))
    return "\n".join(o)


@diagram("body")
def d_body(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    want = "".join(ch for ch in str(lab or "chest").lower() if ch.isalpha())
    part = BODY_PARTS.get(want)
    bx, by = D.X(0.5) - (U * 0.1 if not D.P else U * 0.14), D.Y(0.5) - U * 0.4 + (U * 0.02 if D.P else 0)
    H = U * 0.8
    W = H * 0.3
    o = [blob(circle_pts(bx, by + H * .075, W * .3, 16, ry=W * .34), s, SKIN, 1.6, outline=INK, w=4)]
    o.append(blob([(bx - W * .52, by + H * .18), (bx + W * .52, by + H * .18), (bx + W * .44, by + H * .52), (bx - W * .44, by + H * .52)], s + 1, SKIN, 1.8, outline=INK, w=4))
    for sg in (-1, 1):
        o.append(blob([(bx + sg * W * .5, by + H * .19), (bx + sg * W * .78, by + H * .24), (bx + sg * W * .7, by + H * .6), (bx + sg * W * .46, by + H * .55)], s + 2 + sg, SKIN, 1.8, outline=INK, w=4))
        o.append(blob([(bx + sg * W * .06, by + H * .5), (bx + sg * W * .42, by + H * .5), (bx + sg * W * .34, by + H * .99), (bx + sg * W * .1, by + H * .99)], s + 5 + sg, SKIN, 1.8, outline=INK, w=4))
    if part:
        fx, fy, size = part
        px, py = bx + (fx - 0.5) * W * 2.0, by + fy * H
        r = W * 0.26 * size
        puls = 1.0 + 0.12 * math.sin(t * math.pi * 6)
        for k, op in ((2.0, 0.28), (1.45, 0.5), (1.0, 1.0)):
            o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="%.2f"/>' % (px, py, r * k * puls, r * .62 * k * puls, RED, op))
        lx = bx + W * 1.3
        o.append(ink([(px + r * .8, py), (lx - U * .02, py)], 3, s + 9, amp=0.5, sharp=True))
        o.append(text(lx, py + U * .02, want.upper(), int(U * 0.064), INK, "start"))
    else:
        o.append(_bcap(D, lab or ""))
    return "\n".join(o)


@diagram("lungs")
def d_lungs(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.5)
    o = [_bcap(D, lab or "BREATHING")]
    br = 0.5 - 0.5 * math.cos(t * math.pi * 6)
    sc = 0.86 + 0.24 * br
    ty = cy - U * 0.3
    pipe = _mix(RED, PAPER_LIGHT, 0.5)
    o.append(ink([(cx, ty), (cx, ty + U * .16)], max(7, U * .013), s + 1, amp=0.5, color=pipe))
    for sg in (-1, 1):
        o.append(ink([(cx, ty + U * .16), (cx + sg * U * .1, ty + U * .22)], max(6, U * .011), s + 2 + sg, amp=0.5, color=pipe))
        w, h = U * .17 * sc, U * .26 * sc
        pts = [(cx + sg * U * .045, ty + U * .2), (cx + sg * (U * .045 + w), ty + U * .26), (cx + sg * (U * .045 + w * 1.05), ty + U * .2 + h),
               (cx + sg * (U * .045 + w * .35), ty + U * .24 + h * 1.12), (cx + sg * U * .045, ty + U * .2 + h * .7)]
        o.append(blob(pts, s + 5 + sg, _mix(RED, PAPER_LIGHT, 0.62 - 0.22 * br), 2.0, outline=INK, w=4))
    for i in range(9):
        ph = (t * 3.0 + i / 9.0) % 1.0
        r = U * .009 * (1 - ph)
        if r > 0.5:
            o.append(_dot(cx + math.sin(i * 2.1) * U * .11, ty - U * .1 + ph * U * .22, r, BLUE if br > 0.5 else _mix(BLUE, PAPER_LIGHT, .5)))
    rising = math.sin(t * math.pi * 6) > 0
    o.append(label(cx, cy + U * .36, "IN" if rising else "OUT", int(U * 0.06), s + 20, BLUE, ucolor=BLUE))
    return "\n".join(o)


@diagram("gut")
def d_gut(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.5) + U * 0.02
    o = [_bcap(D, lab or "DIGESTION")]
    top = cy - U * .4
    st = (cx - U * .05, cy - U * .13)
    path = [(cx, top), (cx, st[1] - U * .1)]
    for k in range(9):
        aa = math.radians(-80 + k * 37.5)
        path.append((st[0] + math.cos(aa) * U * .105, st[1] + math.sin(aa) * U * .085))
    w0, h0 = U * .24, U * .085
    y = cy + U * .06
    path.append((cx - w0, y))
    for i in range(4):
        yy, sg = y + i * h0, (-1 if i % 2 else 1)
        path.append((cx + sg * w0, yy))
        for k in (range(1, 6) if i < 3 else ()):
            aa = math.radians(-90 + k * 30)
            path.append((cx + sg * (w0 + math.cos(aa) * h0 * .5), yy + h0 * .5 + math.sin(aa) * h0 * .5))
    o.append(blob(circle_pts(st[0], st[1], U * .135, 18, ry=U * .115), s, _mix(RED, PAPER_LIGHT, 0.55), 2.0, outline=INK, w=4))
    o.append(ink(path, max(10, U * .019), s + 1, amp=0.4, color=_mix(RED, "#c8a070", 0.3)))
    o.append(ink(path, max(4, U * .008), s + 1, amp=0.4, color=PAPER_LIGHT))
    seg = _partial(path, min(0.999, max(0.0, t)))
    px, py = seg[-1] if seg else path[0]
    o.append(_dot(px, py, U * .022, YELLOW, INK, max(3, U * .005)))
    return "\n".join(o)


@diagram("bone")
def d_bone(D, t, lab, rng):
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.5) + U * 0.02
    o = [_bcap(D, lab or "BONE DENSITY")]
    lo, hi = rng if rng else (100.0, 62.0)
    val = lo + (hi - lo) * t
    dens = max(0.05, min(1.0, val / 100.0))
    R = U * 0.27
    o.append(blob(circle_pts(cx, cy, R, 22, ry=R * .96), s, "#e6dcc8", 2.4, outline=INK, w=6))
    o.append(blob(circle_pts(cx, cy, R * .8, 20, ry=R * .76), s + 1, PAPER_LIGHT, 2.0, outline=INK, w=3.5))
    rnd = random.Random(4242)
    for i in range(64):
        a1, r1 = rnd.random() * math.tau, rnd.random() ** 0.6 * R * 0.72
        a2, r2 = a1 + (rnd.random() - 0.5) * 1.9, rnd.random() ** 0.6 * R * 0.72
        keep = rnd.random()
        if keep > dens:
            continue
        o.append(ink([(cx + math.cos(a1) * r1, cy + math.sin(a1) * r1 * .95), (cx + math.cos(a2) * r2, cy + math.sin(a2) * r2 * .95)],
                     max(2, U * .0045), s + 10 + i, amp=0.5, color="#8a8478", sharp=True))
    o.append(_bnum(D, "%.0f%%" % val))
    stage = "DENSE" if dens > 0.8 else ("THINNING" if dens > 0.5 else "FRAGILE")
    o.append(label(cx, cy + R * 1.2 + U * .04, stage, int(U * 0.056), s + 80, GREEN if dens > 0.8 else (YELLOW if dens > 0.5 else RED)))
    return "\n".join(o)


# the ice-age sequences (encounter, stone tool, healing, islands, merging, bush, range)
try:
    import inkline_diagrams_ice  # noqa: F401,E402
except ImportError:
    pass
try:
    import inkline_diagrams_survival  # noqa: F401,E402
except ImportError:
    pass
try:
    import inkline_diagrams_winter  # noqa: F401,E402
except ImportError:
    pass
# the asteroid: the sizes, the hole in the sea, the column, the wave dying,
# the shallows, the coasts, the ports, what went up, the count, the nudge
try:
    import inkline_diagrams_asteroid  # noqa: F401,E402
except ImportError:
    pass
# going under: the brain's rhythm, the links snapping, one in N, the count, the drug
try:
    import inkline_diagrams_anesthesia  # noqa: F401,E402
except ImportError:
    pass
