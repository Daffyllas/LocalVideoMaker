# -*- coding: utf-8 -*-
"""The five sequences of the ice-age episode, as diagrams that BUILD while the
line is spoken: two bodies measured against each other, a Levallois core
being shaped and struck, a broken bone knitting, a scattered population
being cut into islands by the climate, two lines of people merging, a
ladder crossed out for a bush, and how far things travelled.

Same contract as inkline_art: fn(D, t, label, rng) -> svg, t running 0..1
across the beat. D.beat is the beat being drawn (for the cast) when the
renderer sets it; the layout is a pure function of D.seed, so it holds
still from frame to frame like a room does.
"""
import math
import random
from inkline_art import diagram, Canvas, draw_on, ICONS, YELLOW, GREEN, BLUE, PINK, PURPLE
from inkline import (ink, blob, rect, circle_pts, taper, text, label, INK, INK_SOFT, PAPER_LIGHT, SHADOW, RED, ACCENTS, ease, overshoot)
from inkline_diagrams import _cap, _dot, _mix, _clip, _partial

STONE, STONE_D, LAND, ICE, FOREST, OPEN, SEA, BONE = "#b9b2a3", "#8f877a", "#d9d0b0", "#eef1f4", "#6f9a5c", "#cdbf8f", "#b6cbd9", "#efe6d2"
NEA, SAP = "#c85a3a", "#3f6fa8"


def _names(D, lab, n=2):
    """The cast names a diagram is about: from its label, else the beat's stage."""
    import horizontal as H
    words = [w.lower() for w in str(lab or "").replace("|", " ").split()]
    cast = [w for w in words if w in (H.CAST or {})]
    if len(cast) < n:
        b = getattr(D, "beat", None) or {}
        cast += [str(c[0]).lower() for c in (b.get("chars") or []) if str(c[0]).lower() not in cast]
    return cast[:n]


def _figure(name, x, gy, sc, seed, pose="stand", face="neutral", flip=False):
    import inkline as I
    c = I.character_for(name)
    svg, _ = c.draw(x, gy, sc, I.POSES[pose], I.FACES.get(face, I.FACES["neutral"]), 0, 0, 0, seed, flip)
    return svg, c


def _measure(x0, x1, y, txt, size, seed, col=RED, k=1.0):
    """A dimension line with ticks and a word on it, drawing on with k."""
    if k <= 0:
        return ""
    xm = x0 + (x1 - x0) * k
    o = [ink([(x0, y), (xm, y)], 3, seed, amp=0.4, color=col, sharp=True),
         ink([(x0, y - 10), (x0, y + 10)], 3, seed + 1, amp=0.3, color=col, sharp=True)]
    if k >= 0.99:
        o.append(ink([(x1, y - 10), (x1, y + 10)], 3, seed + 2, amp=0.3, color=col, sharp=True))
        o.append(text((x0 + x1) / 2, y - 12, txt, size, col))
    return "\n".join(o)


# ================================================================ 1. the encounter
@diagram("compare", "sidebyside")
def d_compare(D, t, lab, rng):
    """Two of the cast side by side, feet on one line, with the differences
    measured as the line names them: height, width, chest, limbs."""
    U, s = min(D.DW, D.DH), D.seed
    names = _names(D, lab, 2)
    o = [_cap(D, "SIDE BY SIDE", k=draw_on(t, 0.0, 0.3))]
    gy = D.Y(0.8)
    sc = (D.DH / 720.0) * 1.25
    o.append(ink([(D.X(0.1), gy + 4), (D.X(0.9), gy + 4)], 4, s + 1, amp=0.8))
    xs = [D.X(0.36), D.X(0.64)] if not D.P else [D.X(0.3), D.X(0.7)]
    tops = []
    for i, nm in enumerate(names):
        svg, c = _figure(nm, xs[i], gy, sc, s + 10 + i, flip=i == 1)
        o.append(svg)
        tops.append(gy - 300 * sc * getattr(c, "k", 1.0))
    if len(tops) < 2:
        return "\n".join(o)
    hi, lo = min(tops), max(tops)
    # height: dotted lines from each head, the gap measured
    k1 = draw_on(t, 0.12, 0.3)
    if k1 > 0:
        for i, ty in enumerate(tops):
            o.append(ink([(xs[i] - 90 * sc, ty), (D.X(0.5), ty)], 2.5, s + 20 + i, amp=0.3, color=INK_SOFT, dash="8 8", opacity=k1))
        o.append(_measure(D.X(0.5), D.X(0.5), hi, "", 1, s + 22, k=0))
        if lo - hi > 8:
            o.append(ink([(D.X(0.5), hi), (D.X(0.5), hi + (lo - hi) * k1)], 3, s + 23, amp=0.4, color=RED, sharp=True))
            if k1 >= 0.99:
                o.append(text(D.X(0.5), hi - 10, "SHORTER", int(U * 0.05), RED))
    # width: a bracket across the wider pair of shoulders
    k2 = draw_on(t, 0.38, 0.3)
    if k2 > 0:
        i = 1 if tops[1] >= tops[0] else 0            # the shorter one is the wide one
        w = 92 * sc
        o.append(_measure(xs[i] - w, xs[i] + w, tops[i] - 40 * sc, "WIDER", int(U * 0.045), s + 30, k=k2))
    # chest: a deeper barrel, drawn as a side arc on the body
    k3 = draw_on(t, 0.6, 0.3)
    if k3 > 0:
        i = 1 if tops[1] >= tops[0] else 0
        cy = gy - 190 * sc
        o.append(ink([(xs[i] - 70 * sc, cy - 40 * sc), (xs[i] - 92 * sc, cy), (xs[i] - 70 * sc, cy + 50 * sc)], 4, s + 40, amp=0.6, color=RED, opacity=k3))
        if k3 >= 0.99:
            o.append(text(xs[i] - 118 * sc, cy, "DEEPER", int(U * 0.04), RED, anchor="end"))
    # limbs: a short bracket beside the forearm
    k4 = draw_on(t, 0.8, 0.2)
    if k4 > 0:
        i = 1 if tops[1] >= tops[0] else 0
        o.append(_measure(xs[i] + 60 * sc, xs[i] + 60 * sc, gy - 118 * sc, "", 1, s + 50, k=0))
        y0, y1 = gy - 118 * sc, gy
        o.append(ink([(xs[i] + 70 * sc, y0), (xs[i] + 70 * sc, y0 + (y1 - y0) * k4)], 3, s + 51, amp=0.4, color=RED, sharp=True))
        if k4 >= 0.99:
            o.append(text(xs[i] + 80 * sc, (y0 + y1) / 2, "SHORTER LIMBS", int(U * 0.038), RED, anchor="start"))
    return "\n".join(o)


# ================================================================ 2. the stone tool
def _core(x, y, r, seed, facets, k):
    """A stone core: a rough nodule that becomes a domed, faceted tortoise shape."""
    rr = random.Random(seed)
    pts = []
    for i in range(14):
        a = i / 14.0 * 2 * math.pi
        rough = 1 + rr.uniform(-0.18, 0.18) * (1 - k)
        squash = 1 - 0.35 * k * max(0.0, math.sin(a))      # flat underside comes in with k
        pts.append((x + math.cos(a) * r * rough, y + math.sin(a) * r * rough * squash * (0.75 if k > 0.5 else 0.85)))
    o = [blob(pts, seed, STONE, 1.6, outline=INK, w=4)]
    for j in range(int(facets)):
        a0 = -2.9 + j * 0.62
        o.append(ink([(x + math.cos(a0) * r * 0.95, y + math.sin(a0) * r * 0.7), (x + math.cos(a0 + 0.3) * r * 0.35, y + math.sin(a0 + 0.3) * r * 0.25)],
                     2.5, seed + 10 + j, amp=0.4, color=STONE_D, sharp=True))
    return "\n".join(o)


def _hammer(x, y, r, seed):
    return blob(circle_pts(x, y, r, 10, ry=r * 0.8), seed, "#6d6a66", 1.4, outline=INK, w=4)


def _blade(x, y, L, seed, dotted=False, k=1.0, rot=0.0):
    pts = [(x, y - L * 0.5), (x + L * 0.22, y - L * 0.1), (x + L * 0.16, y + L * 0.5), (x - L * 0.16, y + L * 0.5), (x - L * 0.22, y - L * 0.1)]
    if dotted:
        seg = _partial(pts + [pts[0]], k)
        return ink(seg, 3, seed, amp=0.3, color=RED, dash="7 7", sharp=True) if len(seg) > 1 else ""
    sv = blob(pts, seed, "#d7d0c2", 1.0, outline=INK, w=4)
    sv += ink([(x, y - L * 0.42), (x, y + L * 0.42)], 2.5, seed + 1, amp=0.3, color=STONE_D)
    return '<g transform="rotate(%.1f %.1f %.1f)">%s</g>' % (rot, x, y, sv)


@diagram("levallois", "knapping", "stonetool")
def d_levallois(D, t, lab, rng):
    """Shape the core first, see the blade before it exists, then one strike."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE LEVALLOIS METHOD", k=draw_on(t, 0.0, 0.3))]
    cx, cy = (D.X(0.3), D.Y(0.52)) if not D.P else (D.X(0.5), D.Y(0.4))
    r = U * 0.22
    shaping = _clip((t - 0.1) / 0.4)                    # 0.1..0.5: the edge is worked
    facets = int(7 * shaping)
    o.append(_core(cx, cy, r, s, facets, shaping))
    # the hammer stone comes down at each strike, and a flake leaves
    strike_ph = (t - 0.1) / 0.4 * 7 if 0.1 <= t < 0.5 else -1
    if strike_ph >= 0:
        ph = strike_ph % 1.0
        j = int(strike_ph)
        a0 = -2.9 + j * 0.62
        hx, hy = cx + math.cos(a0) * r * 1.15, cy + math.sin(a0) * r * 0.85
        lift = (1 - abs(math.sin(ph * math.pi))) * U * 0.09
        o.append(_hammer(hx, hy - U * 0.03 - lift, U * 0.05, s + 30))
        if ph > 0.45:
            u = (ph - 0.45) / 0.55
            fx, fy = hx + math.cos(a0) * u * U * 0.16, hy + math.sin(a0) * u * U * 0.16 + u * u * U * 0.08
            o.append(blob(circle_pts(fx, fy, U * 0.02 * (1 - 0.4 * u), 7, ry=U * 0.012), s + 40 + j, STONE_D, 0.5, outline=INK, w=2, opacity=1 - u))
    # the blade you already planned: dotted on the core, then real
    plan = draw_on(t, 0.52, 0.2)
    if plan > 0 and t < 0.86:
        o.append(_blade(cx + r * 0.1, cy - r * 0.05, r * 1.1, s + 50, dotted=True, k=plan))
    # the last strike at the platform, and the blade slides free
    if t >= 0.78:
        u = _clip((t - 0.78) / 0.08)
        hx, hy = cx + r * 0.1, cy - r * 0.95
        o.append(_hammer(hx, hy - U * 0.08 * (1 - u), U * 0.05, s + 31))
    if t >= 0.86:
        u = ease(_clip((t - 0.86) / 0.14))
        o.append(_blade(cx + r * 0.1 + u * U * 0.36, cy - r * 0.05 - u * U * 0.05, r * 1.1, s + 51, rot=-18 * u))
        o.append(text(cx + U * 0.5, cy + U * 0.3, "ONE STRIKE", int(U * 0.05), RED))
    # the three steps, lit as they happen
    steps = [("1  SHAPE THE CORE", 0.1), ("2  SEE THE BLADE BEFORE IT EXISTS", 0.52), ("3  STRIKE IT", 0.78)]
    for i, (txt, at) in enumerate(steps):
        on = t >= at
        o.append(text(D.X(0.1) if D.P else D.X(0.6), D.Y(0.7 + i * 0.07) if D.P else D.Y(0.3 + i * 0.1), txt, int(U * 0.042), RED if on else INK_SOFT, anchor="start", opacity=0.9 if on else 0.5))
    return "\n".join(o)


# ================================================================ 3. the injury
@diagram("healing", "healedbone", "callus")
def d_healing(D, t, lab, rng):
    """A long bone with a break, knitting over the weeks into a thick ridge
    that stays. You cannot heal one while starving."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "BONE RECORDS IT", k=draw_on(t, 0.0, 0.3))]
    cx, cy = D.X(0.5), D.Y(0.5)
    L, w = D.DW * 0.62, U * 0.09
    x0, x1 = cx - L / 2, cx + L / 2
    heal = _clip((t - 0.25) / 0.6)
    bx = cx + L * 0.08
    # the shaft in two halves: the far half dropped and turned at the break,
    # coming back into line as it knits
    off = w * 0.5 * (1 - ease(heal))
    ang = -6 * (1 - ease(heal))
    o.append(blob([(x0 + w, cy - w * 0.5), (bx + w * 0.05, cy - w * 0.5), (bx - w * 0.1, cy + w * 0.5), (x0 + w, cy + w * 0.5)], s, BONE, 1.4, outline=INK, w=4))
    o.append(blob(circle_pts(x0 + w * 0.6, cy - w * 0.45, w * 0.55, 10), s + 1, BONE, 1.2, outline=INK, w=4))
    o.append(blob(circle_pts(x0 + w * 0.6, cy + w * 0.45, w * 0.55, 10), s + 2, BONE, 1.2, outline=INK, w=4))
    right = [blob([(bx + w * 0.12, cy - w * 0.5), (x1 - w, cy - w * 0.5), (x1 - w, cy + w * 0.5), (bx - w * 0.02, cy + w * 0.5)], s + 3, BONE, 1.4, outline=INK, w=4),
             blob(circle_pts(x1 - w * 0.6, cy - w * 0.45, w * 0.55, 10), s + 4, BONE, 1.2, outline=INK, w=4),
             blob(circle_pts(x1 - w * 0.6, cy + w * 0.45, w * 0.55, 10), s + 5, BONE, 1.2, outline=INK, w=4)]
    o.append('<g transform="translate(0 %.1f) rotate(%.1f %.1f %.1f)">%s</g>' % (off, ang, bx, cy, "\n".join(right)))
    # the break: a jagged crack, closing as it heals
    crack = [(bx - w * 0.12, cy - w * 0.52), (bx + w * 0.1, cy - w * 0.2), (bx - w * 0.14, cy + w * 0.05), (bx + w * 0.08, cy + w * 0.3), (bx - w * 0.05, cy + w * 0.52)]
    o.append(ink(crack, 3.5 * (1 - 0.8 * heal), s + 5, amp=0.3, color=RED if heal < 0.9 else STONE_D, sharp=True, opacity=1 - 0.5 * heal))
    if t < 0.3:
        # the moment it happens: a splatter and a flash of red
        u = _clip(t / 0.12)
        rr = random.Random(s + 6)
        for k in range(18):
            a = rr.uniform(-math.pi, math.pi)
            d = rr.uniform(w * 0.6, w * 2.4) * u
            o.append(_dot(bx + math.cos(a) * d, cy + math.sin(a) * d * 0.8, rr.uniform(3, 8) * (1 - 0.5 * u), RED))
    # the callus: a ridge that swells around the break and never quite goes
    if heal > 0:
        rw = w * (0.35 + 0.35 * heal)
        o.append(blob(circle_pts(bx, cy, rw * 1.6, 14, ry=w * 0.5 + rw * 0.55), s + 7, _mix("#f3d9c8", BONE, heal * 0.7), 1.6, outline=INK, w=4))
        o.append(ink([(bx - rw * 1.4, cy - w * 0.5 - rw * 0.4), (bx, cy - w * 0.5 - rw * 0.7), (bx + rw * 1.4, cy - w * 0.5 - rw * 0.4)], 3, s + 8, amp=0.5, color=INK_SOFT))
    # the weeks, ticking
    wk = 1 + int(11 * heal)
    o.append(text(cx, cy + w * 1.6, "WEEK %d" % wk, int(U * 0.06), RED if heal < 1 else GREEN))
    if heal >= 1:
        o.append(text(cx, cy + w * 2.3, "HEALED. THE RIDGE STAYS.", int(U * 0.045), INK))
    elif t > 0.45:
        o.append(text(cx, cy + w * 2.3, "SOMEBODY BROUGHT FOOD, EVERY DAY", int(U * 0.042), INK_SOFT))
    else:
        o.append(text(cx, cy + w * 2.3, "A BREAK. MILES FROM THE FIRE.", int(U * 0.042), INK_SOFT))
    return "\n".join(o)


# ================================================================ 4. islands
def _group(x, y, n, col, seed, sz, gone=0.0):
    rr = random.Random(seed)
    o = []
    for k in range(n):
        a, d = rr.uniform(0, 6.28), rr.uniform(0, sz)
        op = 1.0 if k < n * (1 - gone) else 0.12
        o.append(_dot(x + math.cos(a) * d, y + math.sin(a) * d * 0.6, sz * 0.16, col if op > 0.5 else INK_SOFT, INK, 1.5))
        if op <= 0.5:
            o[-1] = o[-1].replace('fill="%s"' % INK_SOFT, 'fill="%s" opacity="0.3"' % INK_SOFT)
    return "\n".join(o)


@diagram("valleys", "islands", "scattered")
def d_valleys(D, t, lab, rng):
    """A continent of small groups in valleys. The forests go, the animals
    move, the ice comes down, and the groups turn into islands that cannot
    reach each other."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "SMALL AND SCATTERED", k=draw_on(t, 0.0, 0.3))]
    rr = random.Random(s)
    # the land
    W, Hh = D.DW * 0.8, D.DH * 0.56
    lx, ly = D.X(0.1), D.Y(0.24)
    land = [(lx + W * f, ly + Hh * (0.06 + 0.06 * math.sin(f * 9 + 1))) for f in (0, 0.15, 0.3, 0.5, 0.7, 0.85, 1.0)]
    land += [(lx + W * (1 - f), ly + Hh * (0.94 + 0.05 * math.sin(f * 7))) for f in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    o.append(blob(land, s + 1, LAND, 2.0, outline=INK, w=4))
    # ridges
    for k in range(4):
        y = ly + Hh * (0.25 + k * 0.2)
        pts = [(lx + W * (0.08 + f * 0.84), y + Hh * 0.03 * math.sin(f * 11 + k)) for f in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        o.append(ink(pts, 3, s + 10 + k, amp=0.5, color=STONE_D))
        for j in range(5):
            px = lx + W * (0.12 + j * 0.19 + 0.04 * (k % 2))
            o.append(ink([(px - U * 0.02, y), (px, y - U * 0.035), (px + U * 0.02, y)], 2.5, s + 20 + k * 5 + j, amp=0.3, color=INK_SOFT, sharp=True))
    swing = _clip((t - 0.15) / 0.45)              # the climate swings
    # forests, fading to open ground
    for k in range(7):
        fx, fy = lx + W * rr.uniform(0.08, 0.92), ly + Hh * rr.uniform(0.15, 0.85)
        o.append(blob(circle_pts(fx, fy, U * 0.05, 9, ry=U * 0.03), s + 40 + k, _mix(FOREST, OPEN, swing), 1.2, outline=INK, w=2, opacity=0.9))
    # the animals move north as it opens up
    for k in range(4):
        ax = lx + W * (0.2 + k * 0.2)
        ay = ly + Hh * (0.72 - 0.3 * ease(swing))
        o.append(ICONS["deer"](ax, ay, U * 0.05, s + 60 + k) if "deer" in ICONS else "")
    # the ice, coming down from the top
    icek = _clip((t - 0.35) / 0.45)
    if icek > 0:
        top = ly - 10
        iy = top + Hh * 0.42 * ease(icek)
        pts = [(lx - 20, top), (lx + W + 20, top)] + [(lx + W * (1 - f) + 20, iy + Hh * 0.03 * math.sin(f * 13)) for f in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        o.append(blob(pts, s + 70, ICE, 1.6, outline=INK, w=3, opacity=0.92))
    # the groups: a few dots each; lines between them while they can still meet
    gpos = [(0.18, 0.7), (0.36, 0.45), (0.55, 0.8), (0.7, 0.35), (0.86, 0.65), (0.5, 0.25)]
    pts = [(lx + W * a, ly + Hh * b) for a, b in gpos]
    cut = _clip((t - 0.45) / 0.35)
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]) < W * 0.3:
                o.append(ink([pts[i], pts[j]], 2.5, s + 80 + i * 7 + j, amp=0.3, color=INK_SOFT, dash="6 7", opacity=max(0.0, 0.7 - cut)))
    gone_k = _clip((t - 0.6) / 0.35)
    for i, (px, py) in enumerate(pts):
        gone = gone_k if i in (1, 3, 5) else gone_k * 0.4
        o.append(_group(px, py, 6, NEA, s + 90 + i, U * 0.045, gone))
    # the words
    if gone_k > 0.5:
        o.append(text(D.X(0.5), D.Y(0.175), "A BAD DECADE IN ONE VALLEY STAYS IN THAT VALLEY", int(U * 0.04), RED))
    elif swing > 0.5:
        o.append(text(D.X(0.5), D.Y(0.175), "FORESTS OPEN, THE ANIMALS MOVE", int(U * 0.04), RED))
    elif t > 0.1:
        o.append(text(D.X(0.5), D.Y(0.175), "LOW TENS OF THOUSANDS, ACROSS A CONTINENT", int(U * 0.04), INK_SOFT))
    return "\n".join(o)


# ================================================================ 5. the merging
def _person(x, y, r, col, seed, half=None):
    o = [_dot(x, y, r, col, INK, 2)]
    if half:
        # the other line, in the same body: a half-circle of the other colour
        o.append('<path d="M %.1f %.1f A %.1f %.1f 0 0 1 %.1f %.1f Z" fill="%s" opacity="0.9"/>' % (x, y - r, r, r, x, y + r, half))
    return "\n".join(o)


@diagram("mixing", "absorption", "merging")
def d_mixing(D, t, lab, rng):
    """Generation by generation: a small line meets a larger one, and stops
    existing separately without anybody dying."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "ABSORBED, NOT KILLED", k=draw_on(t, 0.0, 0.3))]
    rows = 6
    y0, y1 = D.Y(0.24), D.Y(0.76)
    r = U * 0.016
    shown = t * (rows + 0.6)
    for g in range(rows):
        k = _clip(shown - g)
        if k <= 0:
            break
        y = y0 + (y1 - y0) * g / (rows - 1)
        f = g / (rows - 1.0)
        n_nea = max(0, int(round(6 * (1 - f) ** 1.3)))
        n_mix = int(round(5 * math.sin(f * math.pi))) if g > 0 else 0
        n_sap = 12
        gap = D.DW * (0.16 * (1 - f) + 0.015)
        left = D.X(0.5) - gap - (n_nea + n_mix) * r * 2.6
        xs = []
        for i in range(n_nea):
            xs.append((left + i * r * 2.6, NEA, None))
        for i in range(n_mix):
            xs.append((left + (n_nea + i) * r * 2.6, SAP, NEA))
        for i in range(n_sap):
            xs.append((D.X(0.5) + gap + i * r * 2.6, SAP, NEA if (g == rows - 1 and i % 4 == 1) else None))
        for i, (x, col, half) in enumerate(xs):
            ki = _clip(k * len(xs) - i)
            if ki > 0:
                o.append('<g opacity="%.2f">%s</g>' % (ki, _person(x, y, r, col, s + g * 40 + i, half)))
        o.append(text(D.X(0.04), y + r * 0.5, "GEN %d" % (g + 1) if g < rows - 1 else "TODAY", int(U * 0.035), INK_SOFT, anchor="start"))
    if shown > rows:
        o.append(text(D.X(0.5), D.Y(0.17), "ONE TO TWO PERCENT, IN EVERY CELL", int(U * 0.045), RED))
    elif t > 0.15:
        o.append(text(D.X(0.5), D.Y(0.17), "A SMALL LINE MEETS A LARGE ONE", int(U * 0.04), INK_SOFT))
    return "\n".join(o)


# ================================================================ the bush, not the ladder
@diagram("bush", "familybush", "notaladder")
def d_bush(D, t, lab, rng):
    """A ladder with us on top, crossed out; a bush where most branches stop
    and one keeps going."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "NOT A LADDER. A BUSH.", k=draw_on(t, 0.0, 0.3))]
    # the ladder, left
    lx, ly0, ly1 = D.X(0.24), D.Y(0.78), D.Y(0.26)
    k = draw_on(t, 0.05, 0.25)
    for dx in (-U * 0.07, U * 0.07):
        o.append(ink([(lx + dx, ly0), (lx + dx, ly0 + (ly1 - ly0) * k)], 5, s + 1, amp=0.6, color="#8a6a48"))
    for i in range(5):
        y = ly0 + (ly1 - ly0) * (0.12 + i * 0.19)
        if (y - ly0) / (ly1 - ly0) <= k:
            o.append(ink([(lx - U * 0.07, y), (lx + U * 0.07, y)], 4, s + 2 + i, amp=0.5, color="#8a6a48"))
            o.append(_dot(lx, y - U * 0.03, U * 0.018 + i * U * 0.003, INK_SOFT if i < 4 else SAP, INK, 2))
    if t > 0.3:
        u = ease(_clip((t - 0.3) / 0.15))
        o.append(ink(_partial([(lx - U * 0.12, ly0 + U * 0.02), (lx + U * 0.12, ly1 - U * 0.02)], u), 7, s + 10, amp=0.5, color=RED, sharp=True))
        o.append(ink(_partial([(lx + U * 0.12, ly0 + U * 0.02), (lx - U * 0.12, ly1 - U * 0.02)], u), 7, s + 11, amp=0.5, color=RED, sharp=True))
    # the bush, right: branches drawn on from the root, most ending in a stub
    bx, by = D.X(0.68), D.Y(0.8)
    grow = draw_on(t, 0.42, 0.45)
    branches = [
        ((bx, by), (bx - U * 0.02, by - U * 0.16), (bx - U * 0.01, by - U * 0.3), 0.0, 0.3, None, True),
        ((bx - U * 0.015, by - U * 0.14), (bx - U * 0.12, by - U * 0.24), (bx - U * 0.2, by - U * 0.3), 0.15, 0.5, "FLORES", False),
        ((bx - U * 0.01, by - U * 0.3), (bx - U * 0.06, by - U * 0.42), (bx - U * 0.1, by - U * 0.5), 0.35, 0.7, "NEANDERTHALS", False),
        ((bx - U * 0.01, by - U * 0.3), (bx + U * 0.07, by - U * 0.4), (bx + U * 0.12, by - U * 0.46), 0.35, 0.7, "DENISOVANS", False),
        ((bx - U * 0.01, by - U * 0.3), (bx + U * 0.01, by - U * 0.45), (bx + U * 0.0, by - U * 0.62), 0.4, 1.0, "US", True),
        ((bx - U * 0.015, by - U * 0.1), (bx + U * 0.1, by - U * 0.16), (bx + U * 0.17, by - U * 0.2), 0.1, 0.4, None, False),
    ]
    for p0, p1, p2, at, till, name, alive in branches:
        kk = _clip((grow - at) / (till - at)) if grow > at else 0.0
        if kk <= 0:
            continue
        seg = _partial([p0, p1, p2], kk)
        o.append(ink(seg, 6 if alive else 4.5, s + 20 + int(at * 100), amp=0.7, color="#5b7a42" if alive else "#8a6a48"))
        if kk >= 0.99:
            if alive and name:
                o.append(_dot(p2[0], p2[1] - U * 0.02, U * 0.03, SAP, INK, 2.5))
                o.append(text(p2[0], p2[1] - U * 0.07, name, int(U * 0.045), SAP))
            elif not alive:
                o.append(ink([(p2[0] - U * 0.02, p2[1] - U * 0.015), (p2[0] + U * 0.02, p2[1] + U * 0.015)], 4, s + 30, amp=0.3, color=RED, sharp=True))
                if name:
                    o.append(text(p2[0], p2[1] - U * 0.04, name, int(U * 0.032), INK_SOFT))
    if grow >= 1:
        o.append(text(D.X(0.5), D.Y(0.17), "MOST OF THE BRANCHES STOP", int(U * 0.042), RED))
    return "\n".join(o)


# ================================================================ 6. range
@diagram("range", "network", "howfar")
def d_range(D, t, lab, rng):
    """Two home sites. From one, things came from a day's walk. From the
    other, shell from a far coast and stone from over the mountain."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "HOW FAR THINGS TRAVELLED", k=draw_on(t, 0.0, 0.3))]
    W, Hh = D.DW * 0.84, D.DH * 0.6
    lx, ly = D.X(0.08), D.Y(0.2)
    # coast bottom-left, mountains top-right
    o.append(blob([(lx - 20, ly + Hh * 0.55), (lx + W * 0.25, ly + Hh * 0.7), (lx + W * 0.35, ly + Hh), (lx - 20, ly + Hh + 20)], s + 1, SEA, 2.0, outline=INK, w=3.5))
    for k in range(3):
        o.append(ink([(lx + W * 0.02 + k * 30, ly + Hh * (0.72 + k * 0.08)), (lx + W * 0.12 + k * 30, ly + Hh * (0.7 + k * 0.08))], 2.5, s + 5 + k, amp=0.5, color=PAPER_LIGHT, opacity=0.8))
    for k in range(4):
        mx, my = lx + W * (0.62 + k * 0.1), ly + Hh * (0.2 + 0.06 * (k % 2))
        o.append(blob([(mx - U * 0.06, my + U * 0.05), (mx, my - U * 0.07), (mx + U * 0.06, my + U * 0.05)], s + 10 + k, STONE, 1.6, outline=INK, w=3.5, sharp=True))
    # the two homes
    nx, ny = lx + W * 0.45, ly + Hh * 0.6
    sx_, sy_ = lx + W * 0.5, ly + Hh * 0.35
    for (hx, hy, col, name) in ((nx, ny, NEA, "THEIR SITES"), (sx_, sy_, SAP, "OUR SITES")):
        o.append(_dot(hx, hy, U * 0.022, col, INK, 2.5))
        o.append(text(hx, hy + U * 0.06, name, int(U * 0.035), col))
    # short lines from the Neanderthal site
    k1 = draw_on(t, 0.15, 0.3)
    rr = random.Random(s + 20)
    for k in range(4):
        a = rr.uniform(0, 6.28)
        d = W * 0.07
        seg = _partial([(nx, ny), (nx + math.cos(a) * d, ny + math.sin(a) * d * 0.7)], k1)
        if len(seg) > 1:
            o.append(ink(seg, 3.5, s + 30 + k, amp=0.4, color=NEA, sharp=True))
    if k1 >= 1:
        o.append(text(nx + W * 0.1, ny - U * 0.02, "A DAY'S WALK", int(U * 0.035), NEA, anchor="start"))
    # long lines from ours: to the coast, over the mountains; the shell and the stone travel back
    k2 = draw_on(t, 0.45, 0.45)
    coast = [(sx_, sy_), (lx + W * 0.3, ly + Hh * 0.5), (lx + W * 0.1, ly + Hh * 0.78)]
    mount = [(sx_, sy_), (lx + W * 0.7, ly + Hh * 0.28), (lx + W * 0.93, ly + Hh * 0.15)]
    for path in (coast, mount):
        seg = _partial(path, k2)
        if len(seg) > 1:
            o.append(ink(seg, 3.5, s + 40, amp=0.4, color=SAP, dash="9 8", sharp=True))
    if k2 > 0.6:
        u = ease(_clip((k2 - 0.6) / 0.4))
        # the shell comes back from the coast, the stone from the mountain
        pc = _partial(list(reversed(coast)), u)[-1]
        pm = _partial(list(reversed(mount)), u)[-1]
        if "shell" in ICONS:
            o.append(ICONS["shell"](pc[0], pc[1], U * 0.045, s + 50))
        if "flakeicon" in ICONS:
            o.append(ICONS["flakeicon"](pm[0], pm[1], U * 0.045, s + 51))
    if k2 >= 1:
        o.append(text(D.X(0.5), D.Y(0.17), "HUNDREDS OF MILES. WHEN YOUR VALLEY FAILS, YOU KNOW SOMEBODY.", int(U * 0.038), SAP))
    return "\n".join(o)
