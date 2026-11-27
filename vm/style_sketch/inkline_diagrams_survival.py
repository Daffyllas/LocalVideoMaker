# -*- coding: utf-8 -*-
"""Survival sequences: a riverbank filter in cross-section, fire by
friction, a deadfall trap, and what the body burns in the cold. Same
contract as the other diagrams: fn(D, t, label, rng) -> svg, t 0..1
across the beat, the layout fixed by D.seed.
"""
import math
import random
from inkline_art import diagram, draw_on, ICONS
from inkline import (ink, blob, rect, circle_pts, taper, text, INK, INK_SOFT, PAPER_LIGHT, RED, ease)
from inkline_diagrams import _cap, _dot, _mix, _clip, _partial

WATER, MURK, SAND, SOIL, GRASS, WOOD, STONE = "#8cb0c6", "#8a9a7a", "#e2cfa0", "#8d6a44", "#9bb87a", "#8a6a4a", "#b9b2a3"


# ================================================================ water
@diagram("riverfilter", "seepwell", "sandfilter")
def d_riverfilter(D, t, lab, rng):
    """A cut through the bank: the murky river on the left, a hole dug a
    step back from it, water seeping through the sand and rising clear."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "LET THE SAND DO THE WORK", k=draw_on(t, 0.0, 0.3))]
    gy = D.Y(0.5)
    bot = D.Y(0.86)
    rx = D.X(0.42)                     # where the bank starts
    # the ground in section: soil, with a band of sand under it
    o.append(blob([(rx - U * 0.04, gy), (D.X(0.94), gy), (D.X(0.94), bot), (rx - U * 0.04, bot)], s + 1, SOIL, 2.0, outline=INK, w=4))
    o.append(blob([(rx, gy + U * 0.06), (D.X(0.94), gy + U * 0.05), (D.X(0.94), bot - U * 0.04), (rx, bot - U * 0.03)], s + 2, SAND, 2.0, outline=INK, w=3))
    rr = random.Random(s)
    for k in range(40):
        o.append(_dot(rr.uniform(rx + 10, D.X(0.93)), rr.uniform(gy + U * 0.07, bot - U * 0.05), 2.2, "#c9b482"))
    # grass on top
    for k in range(9):
        x = rx + (D.X(0.94) - rx) * k / 9 + U * 0.02
        o.append(ink([(x, gy), (x + 4, gy - U * 0.03)], 3, s + 10 + k, amp=0.4, color=GRASS, sharp=True))
    # the river: murky, with the things in it
    o.append(blob([(D.X(0.06), gy + U * 0.02), (rx - U * 0.04, gy), (rx - U * 0.02, bot), (D.X(0.06), bot)], s + 3, MURK, 2.4, outline=INK, w=4))
    for k in range(14):
        x, y = rr.uniform(D.X(0.08), rx - U * 0.06), rr.uniform(gy + U * 0.05, bot - U * 0.04)
        o.append(ink([(x, y), (x + 8 * math.sin(k), y + 6)], 3, s + 30 + k, amp=0.3, color="#5b6b4a", opacity=0.8))
    o.append(text(D.X(0.24), gy - U * 0.05, "THE RIVER", int(U * 0.04), INK_SOFT))
    o.append(text(D.X(0.24), gy + U * 0.09, "parasites, animal waste", int(U * 0.034), RED))
    # the hole, dug over the first part of the line
    dig = draw_on(t, 0.15, 0.3)
    hx, hw = D.X(0.72), U * 0.09
    depth = (bot - U * 0.06 - gy) * dig
    if dig > 0:
        o.append(blob([(hx - hw, gy), (hx + hw, gy), (hx + hw * 0.8, gy + depth), (hx - hw * 0.8, gy + depth)], s + 4, "#6e5a44", 1.4, outline=INK, w=3.5))
        # the pile beside it
        o.append(blob(circle_pts(hx + hw * 1.8, gy - U * 0.01, hw * 0.8 * dig, 10, ry=U * 0.02 * dig), s + 5, SOIL, 1.4, outline=INK, w=3))
    # water seeps through the sand and rises, clear
    seep = draw_on(t, 0.45, 0.4)
    if seep > 0:
        for k in range(6):
            y = gy + U * 0.08 + k * U * 0.045
            x0 = rx + U * 0.02
            x1 = x0 + (hx - hw - x0) * min(1.0, seep * 1.4)
            o.append(ink([(x0, y), (x1, y + 4 * math.sin(k))], 2.5, s + 50 + k, amp=0.4, color=WATER, dash="6 6", opacity=0.8))
        lvl = gy + depth - (depth * 0.6) * seep
        o.append(blob([(hx - hw * 0.8, lvl), (hx + hw * 0.8, lvl), (hx + hw * 0.8, gy + depth), (hx - hw * 0.8, gy + depth)], s + 6, WATER, 1.0, opacity=0.95))
        if seep >= 1:
            o.append(text(hx, gy - U * 0.05, "CLEAR", int(U * 0.045), "#3f6fa8"))
            o.append(text(hx, gy - U * 0.1, "a step back from the bank", int(U * 0.032), INK_SOFT))
    # then boil it - if you had fire
    if t > 0.85:
        o.append(text(D.X(0.5), D.Y(0.17), "THEN BOIL IT. IF YOU HAD FIRE.", int(U * 0.042), RED))
    return "\n".join(o)


# ================================================================ fire
@diagram("firemaking", "frictionfire", "handdrill")
def d_firemaking(D, t, lab, rng):
    """Tinder, board, drill; hands spinning; dust, smoke, a coal; into the
    nest; blow; flame. Each step lit as it happens."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "FIRE BY FRICTION", k=draw_on(t, 0.0, 0.3))]
    cx, cy = D.X(0.36), D.Y(0.62)
    # the board and the drill
    o.append(blob([(cx - U * 0.22, cy), (cx + U * 0.22, cy), (cx + U * 0.22, cy + U * 0.05), (cx - U * 0.22, cy + U * 0.05)], s + 1, WOOD, 1.6, outline=INK, w=4))
    o.append(_dot(cx, cy + U * 0.005, U * 0.03, "#5a4632", INK, 2))
    spin = math.sin(t * 60) if 0.12 < t < 0.7 else 0.0
    o.append(ink([(cx, cy), (cx + spin * U * 0.01, cy - U * 0.3)], U * 0.02, s + 2, amp=0.5, color="#6b5238", sharp=True))
    # the hands, up and down the drill
    if 0.12 < t < 0.7:
        hy = cy - U * 0.28 + (0.5 + 0.5 * math.sin(t * 20)) * U * 0.16
        for dx in (-1, 1):
            o.append(blob(circle_pts(cx + dx * U * 0.035, hy, U * 0.03, 10, ry=U * 0.04), s + 3, "#f4d8c0", 1.2, outline=INK, w=3))
        o.append(ink([(cx - U * 0.05, hy - U * 0.01), (cx + U * 0.05, hy + U * 0.01)], 4, s + 4, amp=0.3, color=INK, opacity=0.6))
    # the tinder nest beside it
    nx, ny = D.X(0.7), D.Y(0.64)
    rr = random.Random(s)
    nest = [blob(circle_pts(nx, ny, U * 0.1, 14, ry=U * 0.05), s + 5, "#c9a86a", 2.0, outline=INK, w=3.5)]
    for k in range(18):
        a = rr.uniform(0, 6.28)
        d = rr.uniform(0.02, 0.09) * U
        nest.append(ink([(nx + math.cos(a) * d, ny + math.sin(a) * d * 0.5), (nx + math.cos(a + 0.6) * d * 1.1, ny + math.sin(a + 0.6) * d * 0.55)], 2, s + 20 + k, amp=0.5, color="#9a7a48"))
    o.extend(nest)
    # dust, then smoke, then the coal
    if t > 0.3:
        u = _clip((t - 0.3) / 0.3)
        for j in range(5):
            pp = ((t * 6 + j * 0.2) % 1.0)
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#c9c2b2" opacity="%.2f"/>' % (cx + 10 * math.sin(pp * 7 + j), cy - U * 0.02 - pp * U * 0.2 * u, (2 + 10 * pp) * (U / 720.0), 0.5 * u * (1 - pp)))
    if t > 0.5:
        u = _clip((t - 0.5) / 0.15)
        o.append(_dot(cx + U * 0.035, cy - U * 0.005, U * 0.012 * u, "#e0563f"))
    # the coal goes into the nest, and the blowing, and the flame
    if t > 0.7:
        u = _clip((t - 0.7) / 0.12)
        px = cx + U * 0.035 + (nx - cx - U * 0.035) * ease(u)
        py = cy - U * 0.005 - math.sin(u * math.pi) * U * 0.12
        o.append(_dot(px, py, U * 0.012, "#e0563f"))
    if t > 0.82:
        u = _clip((t - 0.82) / 0.1)
        # air lines from the left: blowing
        for j in range(3):
            y = ny - U * 0.02 + j * U * 0.02
            o.append(ink([(nx - U * 0.2, y), (nx - U * 0.11, y + 3 * math.sin(j + t * 30))], 3, s + 40 + j, amp=0.5, color="#7fb2d8", opacity=0.6))
    if t > 0.9:
        fl = _clip((t - 0.9) / 0.1)
        flick = 1 + 0.15 * math.sin(t * 90)
        o.append(blob([(nx - U * 0.05, ny), (nx + U * 0.05, ny), (nx + U * 0.025, ny - U * 0.16 * fl * flick), (nx, ny - U * 0.08 * fl), (nx - U * 0.02, ny - U * 0.2 * fl * flick)], s + 50, "#e0563f", 2.0))
        o.append(blob([(nx - U * 0.025, ny), (nx + U * 0.025, ny), (nx, ny - U * 0.1 * fl * flick)], s + 51, "#f0c95c", 1.5))
    steps = [("DRY TINDER: NEST FLUFF, BARK, FAT WOOD", 0.05), ("SPIN. FOR HOURS.", 0.12), ("DUST, THEN SMOKE, THEN A COAL", 0.3), ("INTO THE NEST. BLOW.", 0.7), ("FLAME", 0.9)]
    for i, (txt, at) in enumerate(steps):
        on = t >= at
        o.append(text(D.X(0.06), D.Y(0.2 + i * 0.06), txt, int(U * 0.036), RED if on else INK_SOFT, anchor="start", opacity=0.9 if on else 0.45))
    return "\n".join(o)


# ================================================================ the trap
@diagram("deadfall", "trap", "snare")
def d_deadfall(D, t, lab, rng):
    """A flat rock propped on a stick with bait under it; the animal comes,
    nudges the stick, the rock drops."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "LET THE TRAP HUNT", k=draw_on(t, 0.0, 0.3))]
    gy = D.Y(0.78)
    o.append(ink([(D.X(0.06), gy), (D.X(0.94), gy)], 4, s + 1, amp=0.8))
    px = D.X(0.5)
    drop = _clip((t - 0.72) / 0.1)               # the rock comes down
    ang = 32 * (1 - ease(drop))                  # propped angle
    L = U * 0.4
    # the rock: a thick slab, hinged at its far edge on the ground
    hx = px + L * 0.5
    a = math.radians(ang)
    th = U * 0.09
    pts = [(hx, gy), (hx - L * math.cos(a), gy - L * math.sin(a)), (hx - L * math.cos(a) + th * math.sin(a), gy - L * math.sin(a) - th * math.cos(a)),
           (hx + th * math.sin(a) + U * 0.02, gy - th * math.cos(a))]
    o.append(blob(pts, s + 2, STONE, 2.0, outline=INK, w=4))
    # the prop stick and the bait
    sx_ = px - L * 0.42
    if drop < 0.3:
        top = gy - (L * 0.92) * math.sin(a)
        o.append(ink([(sx_ + U * 0.03 * drop * 6, gy), (sx_, top)], 5, s + 3, amp=0.5, color="#6b5238", sharp=True))
        o.append(_dot(sx_ + U * 0.03, gy - U * 0.02, U * 0.012, "#b3262e"))
    # the animal: walks in from the left, sniffs, is under it
    come = _clip((t - 0.35) / 0.35)
    ax = D.X(0.1) + (sx_ - U * 0.02 - D.X(0.1)) * ease(come)
    if come > 0 and drop < 0.6:
        sz = U * 0.07
        bob = 3 * math.sin(t * 40) * (1 if come < 1 else 0)
        o.append(blob(circle_pts(ax, gy - sz * 0.5 + bob, sz * 0.7, 12, ry=sz * 0.42), s + 10, "#a08868", 1.4, outline=INK, w=3))
        o.append(blob(circle_pts(ax + sz * 0.6, gy - sz * 0.75 + bob, sz * 0.32, 10, ry=sz * 0.26), s + 11, "#a08868", 1.2, outline=INK, w=3))
        o.append(ink([(ax + sz * 0.7, gy - sz * 0.95 + bob), (ax + sz * 0.85, gy - sz * 1.3 + bob)], 3, s + 12, amp=0.3, sharp=True))
        o.append(ink([(ax + sz * 0.5, gy - sz * 0.95 + bob), (ax + sz * 0.55, gy - sz * 1.3 + bob)], 3, s + 13, amp=0.3, sharp=True))
        o.append(_dot(ax + sz * 0.8, gy - sz * 0.8 + bob, 2.5, INK))
        for k in range(2):
            o.append(ink([(ax - sz * 0.3 + k * sz * 0.6, gy - sz * 0.2), (ax - sz * 0.3 + k * sz * 0.6, gy)], 3, s + 14 + k, amp=0.3, sharp=True))
    if drop >= 0.6:
        o.append(_dot(px - L * 0.1, gy - U * 0.01, U * 0.03, "#a08868"))
        o.append(text(px, gy - U * 0.12, "DONE, WHILE YOU SLEPT", int(U * 0.045), RED))
    if drop > 0 and drop < 1:
        o.append(text(px, D.Y(0.3), "THUD", int(U * 0.08), RED))
    steps = [("A FLAT ROCK, PROPPED ON A STICK", 0.05), ("BAIT UNDER IT", 0.2), ("WALK AWAY", 0.3), ("IT COMES. IT NUDGES THE STICK.", 0.5)]
    for i, (txt, at) in enumerate(steps):
        on = t >= at
        o.append(text(D.X(0.06), D.Y(0.2 + i * 0.06), txt, int(U * 0.036), RED if on else INK_SOFT, anchor="start", opacity=0.9 if on else 0.45))
    return "\n".join(o)


# ================================================================ the cold
@diagram("burn", "calorieburn", "coldburn")
def d_burn(D, t, lab, rng):
    """What the body burns per hour: resting, shivering, walking in snow -
    and the fat store draining against it."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHAT THE COLD COSTS", k=draw_on(t, 0.0, 0.3))]
    # [diagram burn] HEADING | shivering | walking  - the two numbers are
    # yours; without them the bars are shown WITHOUT figures, as proportions
    nums = rng if isinstance(rng, (tuple, list)) else None
    shiv = float(nums[0]) if nums else 400.0
    walk = float(nums[1]) if nums and len(nums) > 1 else shiv * 2
    show_nums = bool(nums)
    bars = [("RESTING", shiv * 0.18, INK_SOFT, 0.1), ("SHIVERING", shiv, "#e0563f", 0.35), ("WALKING IN SNOW", walk, "#b3262e", 0.6)]
    top = max(v for _n, v, _c, _a in bars)
    x0, base = D.X(0.1), D.Y(0.72)
    Hmax = D.DH * 0.36
    for i, (nm, v, col, at) in enumerate(bars):
        k = draw_on(t, at, 0.2)
        x = x0 + i * D.DW * 0.19
        w = D.DW * 0.12
        h = Hmax * v / top * k
        if k > 0:
            o.append(blob([(x, base), (x + w, base), (x + w, base - h), (x, base - h)], s + 1 + i, col, 1.6, outline=INK, w=4))
            if k >= 0.99 and show_nums:
                o.append(text(x + w / 2, base - h - U * 0.03, "%d / HOUR" % v, int(U * 0.04), col))
            elif k >= 0.99 and i > 0:
                o.append(text(x + w / 2, base - h - U * 0.03, "MORE" if i == 1 else "MUCH MORE", int(U * 0.04), col))
        o.append(text(x + w / 2, base + U * 0.05, nm, int(U * 0.032), INK))
    o.append(ink([(x0 - U * 0.02, base), (D.X(0.7), base)], 4, s + 9, amp=0.8))
    # the fat store, draining
    fx, fw = D.X(0.78), D.DW * 0.12
    drain = ease(_clip((t - 0.2) / 0.7))
    o.append(rect(fx, base - Hmax, fx + fw, base, s + 20, PAPER_LIGHT, INK, 4))
    lvl = Hmax * (0.55 - 0.5 * drain)
    o.append(blob([(fx + 4, base), (fx + fw - 4, base), (fx + fw - 4, base - lvl), (fx + 4, base - lvl)], s + 21, "#f0c95c", 1.0))
    o.append(text(fx + fw / 2, base + U * 0.05, "JAKE'S FAT", int(U * 0.032), INK))
    if drain > 0.8:
        o.append(text(fx + fw / 2, base - Hmax - U * 0.03, "NOT MUCH", int(U * 0.04), RED))
    if t > 0.8:
        o.append(text(D.X(0.5), D.Y(0.17), "KEEPING WARM COSTS ENERGY. SO DOES FINDING FOOD.", int(U * 0.036), RED))
    return "\n".join(o)
