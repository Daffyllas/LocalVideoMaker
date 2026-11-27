# -*- coding: utf-8 -*-
"""The sequences of a 'worst winter' episode, drawn so they HAPPEN while the
line is spoken: the polar vortex as a fence of wind that breaks, the cold
spreading across a map of the north, a volcano dimming the sun, the globe
turned to show the half that is fine, a thermometer dropping to a number,
the years it all happened before, and the ice jamming a river mouth.

Same contract as the others: fn(D, t, label, rng) -> svg, t 0..1 across the
beat, the layout a pure function of D.seed.
"""
import math
import random
from inkline_art import diagram, draw_on, YELLOW, GREEN, BLUE
from inkline import (ink, blob, rect, circle_pts, taper, text, label, INK, INK_SOFT, PAPER_LIGHT, SHADOW, RED, ease)
from inkline_diagrams import _cap, _dot, _mix, _clip, _partial

SEA, LAND, ICE, COLD, WARM, ASH = "#b6cbd9", "#d9d0b0", "#eef1f4", "#5b8db8", "#e8a04a", "#5a5560"


def _globe_top(D, cx, cy, R, s):
    """The Earth seen from above the North Pole: sea, a ring of land."""
    o = [blob(circle_pts(cx, cy, R, 28), s, SEA, 2.0, outline=INK, w=5)]
    r = random.Random(s)
    for k in range(6):
        a = k * math.tau / 6 + r.uniform(-0.2, 0.2)
        rr = R * r.uniform(0.62, 0.86)
        px, py = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        o.append(blob(circle_pts(px, py, R * r.uniform(0.16, 0.24), 12, ry=R * r.uniform(0.12, 0.2)), s + 1 + k, LAND, 2.4, outline=INK, w=3))
    o.append(blob(circle_pts(cx, cy, R * 0.2, 16), s + 10, ICE, 1.6, outline=INK, w=3))
    return "\n".join(o)


# ================================================================ vortex
@diagram("vortex", "polarvortex")
def d_vortex(D, t, lab, rng):
    """The globe from above the pole; a ring of wind spinning tight round
    the cold. Then it wobbles, stretches, and splits in two - and the cold
    spills out over the land."""
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.55)
    R = U * 0.36
    o = [_cap(D, lab or "THE POLAR VORTEX", k=draw_on(t, 0.0, 0.3)), _globe_top(D, cx, cy, R, s)]
    # phases: 0-0.35 tight ring; 0.35-0.6 wobble+stretch; 0.6-1 split, cold spills
    wob = ease(_clip((t - 0.3) / 0.3))
    split = ease(_clip((t - 0.62) / 0.3))
    spin = t * 22
    # the cold pool inside the fence
    if split < 0.99:
        rr = R * (0.42 + 0.1 * wob)
        pts = []
        for a in [k * math.tau / 32 for k in range(32)]:
            d = rr * (1 + 0.3 * wob * math.cos(2 * a + t * 4) + 0.12 * wob * math.cos(3 * a - t * 6))
            pts.append((cx + math.cos(a) * d, cy + math.sin(a) * d * 0.9))
        o.append(blob(pts, s + 20, COLD, 1.2, opacity=0.55 * (1 - split)))
    # the two lobes and the spill once it splits
    if split > 0:
        for sd in (-1, 1):
            lx, ly = cx + sd * R * 0.42 * split, cy + R * 0.12 * split
            lr = R * (0.3 + 0.25 * split)
            o.append(blob(circle_pts(lx, ly, lr, 16, ry=lr * 0.8), s + 30 + sd, COLD, 2.0, opacity=0.6))
            for k in range(3):
                ang = (math.pi / 2 if sd < 0 else math.pi / 2) + sd * (0.35 + k * 0.5) + (0.8 if sd < 0 else -0.8) * 0
                ang = math.pi / 2 + (k - 1) * 0.55 + sd * 0.5
                bx_, by_ = lx + math.cos(ang) * lr * 0.9, ly + math.sin(ang) * lr * 0.9
                ex, ey = lx + math.cos(ang) * lr * (0.9 + split * 0.9), ly + math.sin(ang) * lr * (0.9 + split * 0.9)
                o.append(taper((bx_, by_), (ex, ey), U * .03, U * .006, s + 40 + k + sd, COLD))
    # the fence of wind: arrows round the ring
    n = 12
    for k in range(n):
        a = k * math.tau / n + spin * 0.05
        rr = R * (0.55 + 0.2 * wob * math.cos(2 * a + t * 5))
        if split > 0:
            sd = 1 if math.cos(a) > 0 else -1
            ox = sd * R * 0.42 * split
            rr = rr * (1 - 0.45 * split)
            ax, ay = cx + ox + math.cos(a) * rr, cy + R * 0.12 * split + math.sin(a) * rr * 0.9
        else:
            ax, ay = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.9
        da = a + 1.45
        L = U * 0.065
        hx, hy = ax + math.cos(da) * L, ay + math.sin(da) * L
        o.append(ink([(ax - math.cos(da) * L, ay - math.sin(da) * L), (hx, hy)], max(6, U * .014), s + 50 + k, amp=0.5, color=INK))
        o.append(ink([(hx + math.cos(da + 2.5) * L * 0.45, hy + math.sin(da + 2.5) * L * 0.45), (hx, hy), (hx + math.cos(da - 2.5) * L * 0.45, hy + math.sin(da - 2.5) * L * 0.45)], max(5, U * .012), s + 70 + k, amp=0.4))
    word = "SPINNING TIGHT" if wob < 0.2 else ("WOBBLING" if split < 0.2 else "SPLIT IN TWO. THE COLD SPILLS SOUTH.")
    o.append(text(D.X(0.5), D.Y(0.95), word, int(U * 0.045), RED if split > 0.2 else INK))
    return "\n".join(o)


# ================================================================ warming
@diagram("stratwarm", "stratosphere", "suddenwarming")
def d_stratwarm(D, t, lab, rng):
    """A slice of the air above the pole: the ground, the troposphere, the
    stratosphere 30 km up - which suddenly glows warm, and the cold below
    it is pushed down and out."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "30 KM UP, THE AIR HEATS", k=draw_on(t, 0.0, 0.3))]
    x0, x1 = D.X(0.12), D.X(0.88)
    gy, sy0, sy1, top = D.Y(0.86), D.Y(0.6), D.Y(0.3), D.Y(0.18)
    o.append(blob([(x0, gy), (x1, gy), (x1, gy + U * .05), (x0, gy + U * .05)], s + 1, LAND, 2.0, outline=INK, w=4))
    o.append(rect(x0, sy0, x1, gy, s + 2, "#dfe6ec", INK, 3))
    warm = ease(_clip((t - 0.3) / 0.35))
    o.append(rect(x0, top, x1, sy0, s + 3, _mix("#cfe4ef", "#f0a040", warm), INK, 3))
    o.append(text(x0 + U * .02, (top + sy0) / 2, "STRATOSPHERE", int(U * .04), INK, "start"))
    o.append(text(x1 - U * .02, (top + sy0) / 2, "%d°C IN DAYS" % (30 + int(20 * warm)) if warm > 0.1 else "", int(U * .05), RED, "end"))
    o.append(text(x0 + U * .02, (sy0 + gy) / 2, "WHERE WEATHER IS", int(U * .04), INK, "start"))
    o.append(text(x1 - U * .02, sy0 - U * .02, "30 KM", int(U * .04), INK_SOFT, "end"))
    # the cold, pushed down: a blue mass sinking and spreading
    push = ease(_clip((t - 0.55) / 0.4))
    cxm = (x0 + x1) / 2
    cy = sy0 + (gy - sy0) * (0.3 + 0.35 * push)
    w = (x1 - x0) * (0.25 + 0.55 * push)
    o.append(blob([(cxm - w / 2, cy - U * .05), (cxm + w / 2, cy - U * .05), (cxm + w / 2 * 1.15, cy + U * .06), (cxm - w / 2 * 1.15, cy + U * .06)], s + 10, COLD, 2.0, opacity=0.7))
    for k in range(4):
        ax = cxm + (k - 1.5) * w * 0.3
        o.append(ink([(ax, cy - U * .03), (ax, cy + U * .05 + push * U * .04)], max(4, U * .008), s + 20 + k, amp=0.5, color=INK))
    if push > 0.5:
        o.append(text(cxm, D.Y(0.96), "THE COLD IS PUSHED DOWN AND OUT", int(U * .04), RED))
    return "\n".join(o)


# ================================================================ the map
def _north_map(D, s):
    """A rough map of the northern hemisphere: three continents in a row."""
    x0, x1, y0, y1 = D.X(0.06), D.X(0.94), D.Y(0.22), D.Y(0.86)
    o = [rect(x0, y0, x1, y1, s, SEA, INK, 4)]
    W_, H_ = x1 - x0, y1 - y0
    na = [(x0 + W_ * .04, y0 + H_ * .18), (x0 + W_ * .18, y0 + H_ * .08), (x0 + W_ * .3, y0 + H_ * .2), (x0 + W_ * .28, y0 + H_ * .5), (x0 + W_ * .2, y0 + H_ * .72), (x0 + W_ * .16, y0 + H_ * .58), (x0 + W_ * .06, y0 + H_ * .45)]
    eu = [(x0 + W_ * .36, y0 + H_ * .22), (x0 + W_ * .48, y0 + H_ * .1), (x0 + W_ * .56, y0 + H_ * .3), (x0 + W_ * .5, y0 + H_ * .5), (x0 + W_ * .44, y0 + H_ * .74), (x0 + W_ * .38, y0 + H_ * .6), (x0 + W_ * .34, y0 + H_ * .4)]
    asia = [(x0 + W_ * .56, y0 + H_ * .12), (x0 + W_ * .8, y0 + H_ * .06), (x0 + W_ * .96, y0 + H_ * .2), (x0 + W_ * .9, y0 + H_ * .5), (x0 + W_ * .78, y0 + H_ * .58), (x0 + W_ * .66, y0 + H_ * .5), (x0 + W_ * .58, y0 + H_ * .32)]
    for k, pts in enumerate((na, eu, asia)):
        o.append(blob(pts, s + 1 + k, LAND, 2.6, outline=INK, w=3.5))
    return "\n".join(o), (x0, x1, y0, y1), (na, eu, asia)


@diagram("coldmap", "spread", "worldcold")
def d_coldmap(D, t, lab, rng):
    """The north from above: the blue of the cold pouring out of the pole
    and down over North America, then Europe, then Asia, and staying."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE COLD SPILLS SOUTH", k=draw_on(t, 0.0, 0.3))]
    mp, (x0, x1, y0, y1), lands = _north_map(D, s)
    o.append(mp)
    W_, H_ = x1 - x0, y1 - y0
    o.append(blob([(x0, y0), (x1, y0), (x1, y0 + H_ * .08), (x0, y0 + H_ * .08)], s + 20, ICE, 2.0, opacity=0.9))
    names = ("NORTH AMERICA", "EUROPE", "ASIA")
    for k, (pts, at) in enumerate(zip(lands, (0.25, 0.5, 0.7))):
        kk = draw_on(t, at, 0.22)
        if kk <= 0:
            continue
        cx = sum(p[0] for p in pts) / len(pts)
        top = min(p[1] for p in pts)
        bot = max(p[1] for p in pts)
        reach = top + (bot - top) * kk
        cold = [(p[0], min(p[1], reach)) for p in pts]
        o.append(blob(cold, s + 30 + k, COLD, 2.0, opacity=0.75))
        o.append(taper((cx, y0 + H_ * .06), (cx + (k - 1) * U * .02, reach), U * .03, U * .006, s + 40 + k, COLD))
        if kk > 0.95:
            o.append(text(cx, bot + U * .05, names[k], int(U * .036), RED))
    if t > 0.9:
        o.append(text(D.X(0.5), D.Y(0.95), "ALL AT ONCE. AND IT DOESN'T LEAVE.", int(U * .045), RED))
    return "\n".join(o)


# ================================================================ Tambora
@diagram("tambora", "ashsun", "yearwithoutsummer")
def d_tambora(D, t, lab, rng):
    """A volcano on the left throwing ash up; the ash drifts across the sky
    and dims the sun; snow starts falling on green fields on the right."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "1815: TAMBORA", k=draw_on(t, 0.0, 0.3))]
    gy = D.Y(0.8)
    o.append(blob([(D.X(0.04), gy), (D.X(0.96), gy), (D.X(0.96), D.Y(0.9)), (D.X(0.04), D.Y(0.9))], s + 1, GREEN, 2.0, outline=INK, w=4))
    # the sun
    sx, sy = D.X(0.74), D.Y(0.3)
    dim = ease(_clip((t - 0.45) / 0.35))
    o.append(blob(circle_pts(sx, sy, U * .08, 16), s + 2, _mix(YELLOW, "#9a9080", dim), 1.5))
    for k in range(8):
        a = k * math.pi / 4 + 0.3
        o.append(ink([(sx + math.cos(a) * U * .1, sy + math.sin(a) * U * .1), (sx + math.cos(a) * U * .13, sy + math.sin(a) * U * .13)], 3, s + 10 + k, amp=0.6, color=YELLOW, opacity=1 - dim))
    # the volcano
    vx = D.X(0.22)
    top = D.Y(0.42)
    o.append(blob([(vx - U * .28, gy), (vx - U * .06, top), (vx + U * .06, top), (vx + U * .28, gy)], s + 20, ASH, 2.4, outline=INK, w=4, sharp=True))
    o.append(blob([(vx - U * .06, top), (vx + U * .06, top), (vx + U * .03, top + U * .03), (vx - U * .03, top + U * .03)], s + 21, RED, 1.2))
    blast = draw_on(t, 0.08, 0.3)
    for k in range(7):
        ph = k / 6.0
        if ph > blast:
            break
        cy = top - ph * U * .3
        rr = U * (.03 + .05 * ph)
        o.append(blob(circle_pts(vx + math.sin(k * 1.7) * U * .02, cy, rr, 12), s + 30 + k, ASH if k % 2 else "#7a7580", 2.0, outline=INK, w=3))
    # the ash spreading across the sky, right, over the sun
    spread = ease(_clip((t - 0.35) / 0.4))
    if spread > 0:
        y_a = top - U * .3
        for k in range(10):
            f = k / 9.0
            if f > spread:
                break
            ax = vx + f * (D.X(0.96) - vx)
            rr = U * (.05 + .03 * math.sin(k * 2.1))
            o.append(blob(circle_pts(ax, y_a + U * .02 * math.sin(k), rr, 12, ry=rr * .7), s + 50 + k, ASH, 2.0, outline=INK, w=3, opacity=0.9))
    # snow on the fields
    snow = ease(_clip((t - 0.7) / 0.3))
    if snow > 0:
        r = random.Random(s)
        for k in range(int(30 * snow)):
            fx, fy = r.uniform(0.5, 0.96), r.uniform(0.45, 0.78)
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff" stroke="%s" stroke-width="1"/>' % (D.X(fx), D.Y(fy) + (t * 40) % 20, U * .006, INK_SOFT))
        o.append(blob([(D.X(0.5), gy), (D.X(0.96), gy), (D.X(0.96), gy + U * .02), (D.X(0.5), gy + U * .02)], s + 70, ICE, 1.5, opacity=snow))
        o.append(text(D.X(0.73), D.Y(0.95), "1816: SNOW IN JUNE", int(U * .045), RED))
    return "\n".join(o)


# ================================================================ globe
@diagram("hemisphere", "southsummer", "globe")
def d_hemisphere(D, t, lab, rng):
    """The Earth side-on: the north half going white with cold while the
    south half sits in summer sun. Then the globe rolls so the south is on
    top."""
    U, s = min(D.DW, D.DH), D.seed
    cx, cy = D.X(0.5), D.Y(0.56)
    R = U * 0.34
    o = [_cap(D, lab or "THE HALF THAT IS FINE", k=draw_on(t, 0.0, 0.3))]
    roll = ease(_clip((t - 0.55) / 0.35))
    o.append('<g transform="rotate(%.1f %.1f %.1f)">' % (180 * roll, cx, cy))
    o.append(blob(circle_pts(cx, cy, R, 28), s, SEA, 2.0, outline=INK, w=5))
    r = random.Random(s)
    for k in range(7):
        px = cx + r.uniform(-R * .7, R * .7)
        py = cy + r.uniform(-R * .8, R * .8)
        if (px - cx) ** 2 + (py - cy) ** 2 > (R * .8) ** 2:
            continue
        o.append(blob(circle_pts(px, py, R * r.uniform(.14, .22), 12, ry=R * r.uniform(.1, .18)), s + 1 + k, LAND, 2.4, outline=INK, w=3))
    o.append(ink([(cx - R, cy), (cx + R, cy)], 3, s + 20, amp=0.6, dash="14 10", color=INK_SOFT))
    freeze = ease(_clip(t / 0.4))
    if freeze > 0:
        depth = R * freeze
        pts = [(cx + math.cos(a) * R, cy + math.sin(a) * R) for a in [math.pi + k * math.pi / 20 for k in range(21)]]
        pts = [(x, y) for (x, y) in pts if y <= cy - R + depth] or [(cx, cy - R)]
        pts = [(cx - math.sqrt(max(0, R * R - (cy - R + depth - cy) ** 2)), cy - R + depth)] + pts + [(cx + math.sqrt(max(0, R * R - (cy - R + depth - cy) ** 2)), cy - R + depth)]
        o.append(blob(pts, s + 30, ICE, 1.6, opacity=0.85))
    # sun on the south
    o.append(blob(circle_pts(cx + R * 1.25, cy + R * .7, U * .06, 14), s + 40, YELLOW, 1.4))
    o.append('</g>')
    top_lab = "SOUTH: SUMMER" if roll > 0.5 else "NORTH: FROZEN"
    bot_lab = "NORTH: FROZEN" if roll > 0.5 else "SOUTH: SUMMER"
    o.append(text(cx, cy - R - U * .04, top_lab, int(U * .045), COLD if roll <= 0.5 else WARM))
    o.append(text(cx, cy + R + U * .07, bot_lab, int(U * .045), WARM if roll <= 0.5 else COLD))
    return "\n".join(o)


# ================================================================ thermo
@diagram("thermo", "thermometer", "temperature")
def d_thermo(D, t, lab, rng):
    """A big thermometer: the red column dropping from the first number to
    the second, the figure counting down beside it."""
    U, s = min(D.DW, D.DH), D.seed
    a, b_ = rng if rng else (0.0, -30.0)
    val = a + (b_ - a) * ease(t)
    o = [_cap(D, lab or "HOW COLD", k=draw_on(t, 0.0, 0.3))]
    tx = D.X(0.36)
    y0, y1 = D.Y(0.2), D.Y(0.78)
    w = U * 0.05
    o.append(rect(tx - w, y0, tx + w, y1, s + 1, PAPER_LIGHT, INK, 5))
    o.append(blob(circle_pts(tx, y1 + w * 1.4, w * 2.1, 20), s + 2, RED, 1.2, outline=INK, w=5))
    lo, hi = min(a, b_, -50), max(a, b_, 10)
    span = hi - lo or 1.0
    ty = y1 - (val - lo) / span * (y1 - y0)
    o.append(blob([(tx - w * .55, y1 + w), (tx + w * .55, y1 + w), (tx + w * .55, ty), (tx - w * .55, ty)], s + 3, RED, 0.8))
    for k in range(7):
        f = k / 6.0
        yy = y1 - f * (y1 - y0)
        v = lo + f * span
        o.append(ink([(tx + w, yy), (tx + w * 1.6, yy)], 3, s + 10 + k, amp=0.4))
        o.append(text(tx + w * 1.9, yy + U * .012, "%d" % round(v), int(U * .03), INK_SOFT, "start"))
    o.append(text(D.X(0.7), D.Y(0.5), ("%d" % round(val)).replace("-", "−") + "°C", int(U * .18), RED if val < -10 else INK))
    if rng and t > 0.85:
        o.append(text(D.X(0.7), D.Y(0.66), "FROSTBITE IN MINUTES" if val <= -30 else "", int(U * .04), RED))
    return "\n".join(o)


# ================================================================ years
@diagram("timeline", "years", "ithappened")
def d_timeline(D, t, lab, rng):
    """A line of years, each one a pin that drops in as the line reaches
    it: [diagram timeline] 1683, 1709, 1816, 1888, 1963, 2012, 2021."""
    U, s = min(D.DW, D.DH), D.seed
    txt = str(lab or "")
    heading = "IT HAS ALL HAPPENED BEFORE"
    years = [w.strip() for w in txt.replace("|", ",").split(",") if w.strip()]
    if years and not years[0].replace("-", "").isdigit():
        heading = years[0]
        years = years[1:]
    if not years:
        years = ["1683", "1709", "1816", "1848", "1888", "1963", "2012", "2021"]
    o = [_cap(D, heading, k=draw_on(t, 0.0, 0.3))]
    x0, x1, y = D.X(0.08), D.X(0.92), D.Y(0.6)
    o.append(ink([(x0, y), (x1, y)], max(5, U * .01), s + 1, amp=0.8, sharp=True))
    n = len(years)
    for k, yr in enumerate(years):
        f = (k + 0.5) / n
        x = x0 + (x1 - x0) * f
        at = 0.15 + 0.75 * k / max(1, n)
        kk = draw_on(t, at, 0.12)
        if kk <= 0:
            continue
        up = (k % 2 == 0)
        py = y - U * .16 * kk if up else y + U * .16 * kk
        o.append(ink([(x, y), (x, py)], 4, s + 10 + k, amp=0.5, color=INK_SOFT))
        o.append(blob(circle_pts(x, py, U * .028, 12), s + 20 + k, RED if kk > 0.9 else COLD, 1.0, outline=INK, w=3))
        o.append(_dot(x, y, U * .012, INK))
        o.append(text(x, py + (-U * .045 if up else U * .07), yr, int(U * .045), INK))
    if t > 0.92:
        o.append(text(D.X(0.5), D.Y(0.95), "JUST NEVER ALL AT ONCE", int(U * .045), RED))
    return "\n".join(o)


# ================================================================ Niagara
@diagram("icejam", "fallsstop", "niagara1848")
def d_icejam(D, t, lab, rng):
    """The river from above: the lake at the top, the river mouth, the
    falls at the bottom. Ice blows into the mouth and packs it shut; the
    river below runs dry and the falls go quiet."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "1848: THE FALLS STOP", k=draw_on(t, 0.0, 0.3))]
    x0, x1 = D.X(0.1), D.X(0.9)
    o.append(rect(x0, D.Y(0.2), x1, D.Y(0.88), s + 1, LAND, INK, 4))
    # the lake, the river down the middle, the falls
    o.append(blob([(x0, D.Y(0.2)), (x1, D.Y(0.2)), (x1, D.Y(0.36)), (D.X(0.6), D.Y(0.4)), (D.X(0.4), D.Y(0.4)), (x0, D.Y(0.36))], s + 2, SEA, 2.0, outline=INK, w=3))
    o.append(text(D.X(0.5), D.Y(0.29), "LAKE ERIE", int(U * .04), INK))
    jam = ease(_clip((t - 0.25) / 0.35))
    dry = ease(_clip((t - 0.6) / 0.35))
    rx0, rx1 = D.X(0.44), D.X(0.56)
    # the river: blue, then draining from the top down
    riv = [(rx0, D.Y(0.4)), (rx1, D.Y(0.4)), (rx1 + U * .02, D.Y(0.78)), (rx0 - U * .02, D.Y(0.78))]
    o.append(blob(riv, s + 3, SEA, 1.6, outline=INK, w=3))
    if dry > 0:
        top = D.Y(0.4)
        bot = D.Y(0.4 + 0.38 * dry)
        o.append(blob([(rx0 + 4, top), (rx1 - 4, top), (rx1 - 4 + U * .02 * dry, bot), (rx0 + 4 - U * .02 * dry, bot)], s + 4, "#b9ad8c", 1.2))
        for k in range(int(6 * dry)):
            o.append(_dot(rx0 + 10 + (k * 37) % int(rx1 - rx0 - 16), top + 20 + (k * 53) % int(bot - top - 30 or 1), U * .008, INK_SOFT))
    # the falls at the bottom: a curtain, thinning
    fx0, fx1, fy = rx0 - U * .06, rx1 + U * .06, D.Y(0.78)
    o.append(ink([(fx0, fy), (fx1, fy)], 5, s + 5, amp=0.8, sharp=True))
    for k in range(9):
        fx = fx0 + (fx1 - fx0) * (k + 0.5) / 9
        L = U * .08 * (1 - dry)
        if L > 1:
            o.append(ink([(fx, fy), (fx + 3 * math.sin(t * 9 + k), fy + L)], max(3, U * .008), s + 10 + k, amp=0.8, color=SEA))
    o.append(text(D.X(0.5), D.Y(0.95), "THE FALLS" if dry < 0.5 else "QUIET. FOR 30 HOURS.", int(U * .045), RED if dry >= 0.5 else INK))
    # the ice, blown into the mouth
    r = random.Random(s)
    for k in range(14):
        f = k / 13.0
        if f > jam:
            break
        ix = _mix_x(x0, rx0, rx1, x1, k, f, r)
        iy = D.Y(0.34) + r.uniform(0, U * .07)
        w = U * r.uniform(.03, .06)
        o.append(blob([(ix - w, iy), (ix + w - 6, iy - 6), (ix + w, iy + 10), (ix - w + 8, iy + 12)], s + 30 + k, ICE, 1.2, outline=INK, w=3, sharp=True))
    if jam > 0.3:
        for k in range(3):
            wx = x0 + U * .04 + k * U * .05
            o.append(ink([(wx, D.Y(0.26) + k * U * .02), (wx + U * .12 * jam, D.Y(0.28) + k * U * .02)], 3, s + 50 + k, amp=0.6, color=INK_SOFT))
        o.append(text(x0 + U * .03, D.Y(0.24), "WIND", int(U * .035), INK_SOFT, "start"))
    if jam > 0.95:
        o.append(text(D.X(0.5), D.Y(0.46), "JAMMED SHUT", int(U * .04), RED))
    return "\n".join(o)


def _mix_x(x0, rx0, rx1, x1, k, f, r):
    """Ice drifting in from the lake's left side to the river mouth."""
    start = x0 + (rx0 - x0) * 0.3
    end = rx0 + (rx1 - rx0) * (0.5 + 0.4 * math.sin(k * 2.3))
    return start + (end - start) * min(1.0, f * 1.3) + r.uniform(-8, 8)


# ================================================================ the toll
@diagram("toll", "deaths", "deathtoll")
def d_toll(D, t, lab, rng):
    """How many died: a crowd of small figures, and one by one they go
    dark until the number is reached. [diagram toll] TEXAS, 2021 | 200"""
    U, s = min(D.DW, D.DH), D.seed
    n = int(rng[0]) if rng else 100
    o = [_cap(D, lab or "PEOPLE DIED", k=draw_on(t, 0.0, 0.3))]
    cols, rows = 20, 5
    x0, x1, y0, y1 = D.X(0.1), D.X(0.62), D.Y(0.28), D.Y(0.82)
    each = max(1, int(round(n / float(cols * rows))))       # people per figure
    lit = ease(_clip((t - 0.15) / 0.7)) * cols * rows
    r = random.Random(s)
    for i in range(cols * rows):
        cx = x0 + (x1 - x0) * ((i % cols) + 0.5) / cols
        cy = y0 + (y1 - y0) * ((i // cols) + 0.5) / rows
        gone = i < lit
        col = RED if gone else "#c9c2b2"
        hr = U * 0.014
        o.append(_dot(cx, cy - hr * 2.2, hr, col))
        o.append(ink([(cx, cy - hr * 1.2), (cx, cy + hr * 1.6)], max(3, U * .006), s + i, amp=0.3, color=col))
        o.append(ink([(cx - hr * 1.3, cy - hr * 0.3), (cx + hr * 1.3, cy - hr * 0.3)], max(2, U * .005), s + 200 + i, amp=0.3, color=col))
        o.append(ink([(cx - hr, cy + hr * 3.2), (cx, cy + hr * 1.6), (cx + hr, cy + hr * 3.2)], max(2, U * .005), s + 400 + i, amp=0.3, color=col))
    if rng:
        shown = int(min(n, round(lit / float(cols * rows) * n)))
        o.append(text(D.X(0.8), D.Y(0.5), "%s" % ("{:,}".format(shown) if shown < n else "{:,}+".format(n)), int(U * .16), RED))
        o.append(text(D.X(0.8), D.Y(0.62), "PEOPLE", int(U * .05), INK))
        if each > 1:
            o.append(text(D.X(0.36), D.Y(0.9), "EACH FIGURE IS %d PEOPLE" % each, int(U * .032), INK_SOFT))
    else:
        # no number given: the crowd goes red and the words carry it
        o.append(text(D.X(0.8), D.Y(0.5), "MANY", int(U * .12), RED))
        o.append(text(D.X(0.8), D.Y(0.62), "THOUSANDS", int(U * .05), INK))
    return "\n".join(o)
