# -*- coding: utf-8 -*-
"""The sequences of an asteroid-hits-the-ocean episode, drawn so they
HAPPEN while the line is spoken. Same contract as the other diagram files:
fn(D, t, label, rng) -> svg, t 0..1 across the beat.

sizes     the rock beside a person and a tower: [diagram sizes] LABEL | 20 | 300 (metres)
impact    cross-section: the rock hits, the cavity opens down to the seabed
column    the cavity collapses, the water meets in the middle and climbs
decay     wave height against distance: earthquake wave vs impact wave
shoal     a modest deep-water wave standing up as the seabed rises
coastmap  the world's coasts lit, 40% of people in the band
ports     a web of ports; one side goes dark and the web unravels
vapour    what went up: steam, dust, rock - warming vs shading
neos      the 25,000 as dots, the found third lit
dart      the fridge-sized craft hitting the rock, the orbit shrinking
verdict   the 2016 size bands: cushion / real / global
"""
import math
import random
from inkline_art import diagram, draw_on, YELLOW, GREEN, BLUE
from inkline import (ink, blob, rect, circle_pts, taper, text, label, INK, INK_SOFT, PAPER_LIGHT, SHADOW, RED, ease)
from inkline_diagrams import _cap, _dot, _mix, _clip, _partial

SEA, DEEP, SEABED, ROCK, STEAM, SKY, LAND = "#4a90c0", "#2f4f6f", "#8a7a5a", "#5a5560", "#fffdf6", "#cfe6f2", "#d9d0b0"


def _person(D, x, gy, h, seed, col=INK):
    """A small stick figure of height h, feet at gy."""
    o = [_dot(x, gy - h * 0.86, h * 0.12, col),
         ink([(x, gy - h * 0.74), (x, gy - h * 0.34)], max(2, h * 0.06), seed, amp=0.3, color=col),
         ink([(x - h * 0.2, gy - h * 0.5), (x + h * 0.2, gy - h * 0.5)], max(2, h * 0.05), seed + 1, amp=0.3, color=col),
         ink([(x - h * 0.16, gy), (x, gy - h * 0.34), (x + h * 0.16, gy)], max(2, h * 0.05), seed + 2, amp=0.3, color=col)]
    return "".join(o)


def _rock(x, y, r, seed, col=ROCK):
    rr = random.Random(seed)
    pts = [(x + math.cos(a) * r * rr.uniform(0.8, 1.05), y + math.sin(a) * r * rr.uniform(0.8, 1.05)) for a in [k * math.tau / 12 for k in range(12)]]
    return blob(pts, seed, col, 1.6, outline=INK, w=4)


# ================================================================ sizes
@diagram("sizes", "howbig")
def d_sizes(D, t, lab, rng):
    """A person, a 20 m rock, a 300 m rock, a 300 m tower, to scale."""
    U, s = min(D.DW, D.DH), D.seed
    a, b_ = (float(rng[0]), float(rng[1])) if rng else (20.0, 300.0)
    o = [_cap(D, lab or "HOW BIG", k=draw_on(t, 0.0, 0.3))]
    gy = D.Y(0.84)
    scale = (D.Y(0.84) - D.Y(0.22)) / max(b_, 1.0)      # px per metre
    o.append(ink([(D.X(0.06), gy), (D.X(0.94), gy)], 4, s + 1, amp=0.8))
    # the person (1.8 m) - drawn bigger than scale would allow so it reads, with a note
    ph = max(scale * 1.8, U * 0.05)
    o.append(_person(D, D.X(0.12), gy, ph, s + 2))
    o.append(text(D.X(0.12), gy + U * .05, "YOU", int(U * .032), INK))
    k1 = draw_on(t, 0.15, 0.3)
    r1 = max(scale * a / 2, U * 0.02)
    if k1 > 0:
        o.append(_rock(D.X(0.3), gy - r1 * k1, r1 * k1, s + 3))
        o.append(text(D.X(0.3), gy + U * .05, "%d M" % a, int(U * .032), INK))
    k2 = draw_on(t, 0.4, 0.35)
    r2 = scale * b_ / 2
    if k2 > 0:
        o.append(_rock(D.X(0.6), gy - r2 * k2, r2 * k2, s + 4))
        o.append(text(D.X(0.6), gy + U * .05, "%d M" % b_, int(U * .032), RED))
    k3 = draw_on(t, 0.65, 0.3)
    if k3 > 0:
        th = scale * b_ * k3
        tx = D.X(0.86)
        o.append(rect(tx - U * .04, gy - th, tx + U * .04, gy, s + 5, "#cfd3d8", INK, 3))
        for j in range(int(th / (U * 0.03))):
            yy = gy - (j + 1) * U * 0.03 + U * .008
            o.append(ink([(tx - U * .03, yy), (tx + U * .03, yy)], 1.5, s + 10 + j, amp=0.2, color=INK_SOFT, opacity=0.5))
        o.append(text(tx, gy + U * .05, "A SKYSCRAPER", int(U * .032), INK))
    return "\n".join(o)


# ================================================================ impact
def _section(D, s, o):
    """Sky, sea, seabed in cross-section."""
    x0, x1 = D.X(0.04), D.X(0.96)
    sy, by, bot = D.Y(0.42), D.Y(0.78), D.Y(0.9)
    o.append(rect(x0, D.Y(0.18), x1, sy, s + 1, SKY, INK, 3))
    o.append(rect(x0, sy, x1, by, s + 2, SEA, INK, 3))
    o.append(blob([(x0, by), (x1, by), (x1, bot), (x0, bot)], s + 3, SEABED, 2.0, outline=INK, w=3))
    return x0, x1, sy, by


@diagram("impact", "cavity", "holeintheocean")
def d_impact(D, t, lab, rng):
    """The rock comes in from the top right; on contact the sea opens into
    a steam-walled cavity down to the seabed."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE HOLE IN THE OCEAN", k=draw_on(t, 0.0, 0.3))]
    x0, x1, sy, by = _section(D, s, o)
    cx = (x0 + x1) / 2
    hit = 0.35
    if t < hit:
        u = t / hit
        rx, ry = D.X(0.88) + (cx - D.X(0.88)) * u, D.Y(0.14) + (sy - D.Y(0.14)) * u
        r = U * 0.04
        for j in range(5):
            f = j / 5.0
            o.append(_dot(rx + (D.X(0.88) - cx) * 0.12 * f * 4, ry - (sy - D.Y(0.14)) * 0.12 * f * 4, r * (1 - f * 0.8), "#f0a040" if j % 2 else "#e0563f"))
        o.append(_rock(rx, ry, r, s + 10))
    else:
        u = ease(_clip((t - hit) / 0.45))
        W_ = U * (0.08 + 0.34 * u)
        depth = (by - sy) * min(1.0, u * 1.2)
        cav = [(cx - W_, sy), (cx - W_ * 0.7, sy + depth * 0.6), (cx - W_ * 0.3, sy + depth), (cx + W_ * 0.3, sy + depth), (cx + W_ * 0.7, sy + depth * 0.6), (cx + W_, sy)]
        o.append(blob(cav, s + 20, SKY, 2.0, outline=INK, w=4))
        for j in range(6):
            a = -0.2 - j * 0.5
            ex = cx + math.cos(a) * W_ * (1.1 + 0.4 * u)
            ey = sy + math.sin(a) * depth * 0.9
            o.append(blob(circle_pts(ex, ey, U * 0.03 * (1 + u), 10), s + 30 + j, STEAM, 1.6, opacity=0.85))
        # the lip of water thrown up either side
        for sd in (-1, 1):
            o.append(blob([(cx + sd * W_, sy), (cx + sd * W_ * 1.3, sy - U * 0.16 * u), (cx + sd * W_ * 1.5, sy)], s + 40 + sd, SEA, 1.4, outline=INK, w=3))
        if u > 0.9:
            o.append(text(cx, sy + depth * 0.5, "STEAM", int(U * .04), INK_SOFT))
            o.append(text(D.X(0.5), D.Y(0.95), "SEVERAL KILOMETRES WIDE. DOWN TO THE SEABED.", int(U * .04), RED))
    return "\n".join(o)


@diagram("column", "rebound", "watercolumn")
def d_column(D, t, lab, rng):
    """The cavity collapses inward, the water meets, and climbs."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE OCEAN FILLS THE HOLE", k=draw_on(t, 0.0, 0.3))]
    x0, x1, sy, by = _section(D, s, o)
    cx = (x0 + x1) / 2
    close = ease(_clip(t / 0.4))
    rise = ease(_clip((t - 0.35) / 0.4))
    fall = ease(_clip((t - 0.8) / 0.2))
    W_ = U * 0.4 * (1 - close) + U * 0.06
    depth = (by - sy) * (1 - close * 0.9)
    cav = [(cx - W_, sy), (cx - W_ * 0.6, sy + depth * 0.7), (cx, sy + depth), (cx + W_ * 0.6, sy + depth * 0.7), (cx + W_, sy)]
    o.append(blob(cav, s + 20, SKY, 2.0, outline=INK, w=4))
    # arrows: the water rushing in
    if close < 0.95:
        for sd in (-1, 1):
            ax = cx + sd * (W_ + U * 0.12)
            o.append(taper((ax + sd * U * 0.1, sy + U * 0.12), (ax, sy + U * 0.12), U * .03, U * .006, s + 50 + sd, "#fffdf6"))
    # the column
    if rise > 0:
        H_ = (sy - D.Y(0.05)) * rise * (1 - 0.7 * fall)
        cw = U * 0.06 * (1 + 1.5 * fall)
        o.append(blob([(cx - cw, sy), (cx - cw * 0.7, sy - H_ * 0.7), (cx - cw * 0.5, sy - H_), (cx + cw * 0.5, sy - H_), (cx + cw * 0.7, sy - H_ * 0.7), (cx + cw, sy)], s + 60, "#cfe6f2", 2.0, outline=INK, w=4))
        o.append(blob(circle_pts(cx, sy - H_, cw * 1.2, 12, ry=cw * 0.6), s + 61, STEAM, 1.6, outline=INK, w=3))
        for j in range(3):
            rr = U * (0.08 + j * 0.08) + U * 0.3 * rise
            o.append(ink([(cx - rr, sy), (cx - rr * 0.6, sy - U * 0.03), (cx - rr * 0.3, sy)], 3, s + 70 + j, amp=0.5, color="#fffdf6", opacity=0.8))
            o.append(ink([(cx + rr * 0.3, sy), (cx + rr * 0.6, sy - U * 0.03), (cx + rr, sy)], 3, s + 80 + j, amp=0.5, color="#fffdf6", opacity=0.8))
    if rise > 0.5:
        o.append(text(D.X(0.5), D.Y(0.95), "KILOMETRES INTO THE SKY. THEN IT FALLS.", int(U * .04), RED))
    return "\n".join(o)


# ================================================================ waves
@diagram("decay", "waveheight", "impactwave")
def d_decay(D, t, lab, rng):
    """Height against distance: the earthquake wave barely drops; the
    impact wave falls off fast."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "HOW THE WAVE SHRINKS", k=draw_on(t, 0.0, 0.3))]
    x0, x1, y0, y1 = D.X(0.12), D.X(0.92), D.Y(0.24), D.Y(0.8)
    o.append(ink([(x0, y1), (x1, y1)], 4, s + 1, amp=0.6, sharp=True))
    o.append(ink([(x0, y1), (x0, y0)], 4, s + 2, amp=0.6, sharp=True))
    o.append(text(x1, y1 + U * .05, "DISTANCE  1,000 KM", int(U * .032), INK, "end"))
    o.append(text(x0 - U * .02, y0, "HEIGHT", int(U * .032), INK, "end"))
    k = draw_on(t, 0.15, 0.6)
    n = 40
    quake = [(x0 + (x1 - x0) * i / n, y1 - (y1 - y0) * 0.55 * (1 - 0.12 * i / n)) for i in range(n + 1)]
    imp = [(x0 + (x1 - x0) * i / n, y1 - (y1 - y0) * 0.95 / (1 + 12.0 * i / n)) for i in range(n + 1)]
    pq = _partial(quake, k)
    pi = _partial(imp, k)
    if len(pq) > 1:
        o.append(ink(pq, max(5, U * .01), s + 10, amp=0.4, color=BLUE))
    if len(pi) > 1:
        o.append(ink(pi, max(5, U * .01), s + 11, amp=0.4, color=RED))
    if k > 0.99:
        o.append(text(x1 - U * .02, quake[-1][1] - U * .03, "EARTHQUAKE: LONG WAVE, KEEPS ITS HEIGHT", int(U * .03), BLUE, "end"))
        o.append(text(x1 - U * .02, imp[-1][1] - U * .03, "IMPACT: SHORT WAVES, BURN OUT", int(U * .03), RED, "end"))
        o.append(_dot(imp[-1][0], imp[-1][1], U * .012, RED))
        o.append(text(D.X(0.5), D.Y(0.95), "A FEW METRES BY THE TIME IT REACHES YOU", int(U * .04), INK))
    return "\n".join(o)


@diagram("shoal", "shallows", "shoaling")
def d_shoal(D, t, lab, rng):
    """The seabed rising toward the beach; a low wave travelling in and
    standing up as the water gets shallow."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE SHALLOWS", k=draw_on(t, 0.0, 0.3))]
    x0, x1 = D.X(0.04), D.X(0.96)
    sy, bot = D.Y(0.5), D.Y(0.9)
    o.append(rect(x0, D.Y(0.18), x1, sy, s + 1, SKY, INK, 3))
    bed = [(x0, D.Y(0.86)), (D.X(0.4), D.Y(0.84)), (D.X(0.7), D.Y(0.7)), (D.X(0.9), D.Y(0.5)), (x1, D.Y(0.44))]
    o.append(blob([(x0, sy), (x1, sy), (x1, bot), (x0, bot)], s + 2, SEA, 2.0))
    o.append(blob(bed + [(x1, bot), (x0, bot)], s + 3, SEABED, 2.0, outline=INK, w=3))
    u = ease(_clip(t / 0.9))
    wx = x0 + (D.X(0.86) - x0) * u
    h = U * (0.03 + 0.28 * u * u)
    w = U * (0.18 - 0.1 * u)
    o.append(blob([(wx - w, sy), (wx - w * 0.5, sy - h * 0.6), (wx - w * 0.1, sy - h), (wx + w * 0.25, sy - h * 0.9), (wx + w * 0.3, sy - h * 0.5), (wx + w * 0.2, sy)], s + 10, SEA, 1.8, outline=INK, w=4))
    o.append(blob([(wx - w * 0.2, sy - h), (wx + w * 0.25, sy - h * 0.9), (wx + w * 0.34, sy - h * 0.6), (wx + w * 0.05, sy - h * 0.75)], s + 11, STEAM, 1.2, opacity=0.9))
    o.append(_person(D, D.X(0.93), D.Y(0.44), U * 0.09, s + 20))
    if u > 0.85:
        o.append(text(D.X(0.5), D.Y(0.95), "IT SLOWS DOWN. THE ENERGY GOES UP.", int(U * .04), RED))
    else:
        o.append(text(D.X(0.5), D.Y(0.95), "DEEP WATER: A WAVE YOU COULD STEP OVER", int(U * .04), INK))
    return "\n".join(o)


# ================================================================ people
@diagram("coastmap", "coasts", "wherewelive")
def d_coastmap(D, t, lab, rng):
    """A world of blobs; the coastal band lights up and fills with dots."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHERE WE KEEP OURSELVES", k=draw_on(t, 0.0, 0.3))]
    x0, x1, y0, y1 = D.X(0.06), D.X(0.94), D.Y(0.22), D.Y(0.84)
    o.append(rect(x0, y0, x1, y1, s, "#b6cbd9", INK, 4))
    W_, H_ = x1 - x0, y1 - y0
    lands = [[(.06, .2), (.22, .1), (.3, .3), (.24, .6), (.14, .55)], [(.34, .25), (.5, .12), (.58, .35), (.5, .55), (.4, .7)], [(.6, .14), (.85, .1), (.96, .3), (.86, .55), (.66, .5)], [(.7, .65), (.86, .62), (.9, .82), (.72, .84)]]
    lit = ease(_clip((t - 0.2) / 0.5))
    r = random.Random(s)
    for k, pts in enumerate(lands):
        P = [(x0 + W_ * px, y0 + H_ * py) for px, py in pts]
        o.append(blob(P, s + 1 + k, LAND, 2.6, outline=INK, w=3.5))
        if lit > 0:
            o.append(ink(P, max(8, U * .03) * lit, s + 10 + k, closed=True, amp=1.0, color=YELLOW, opacity=0.55))
            cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
            for j in range(int(26 * lit)):
                a = r.uniform(0, math.tau)
                px_, py_ = cx + math.cos(a) * W_ * 0.11, cy + math.sin(a) * H_ * 0.2
                o.append(_dot(px_, py_, U * .006, INK))
    if lit > 0.9:
        o.append(text(D.X(0.5), D.Y(0.93), "40% OF US LIVE WITHIN 100 KM OF A COAST", int(U * .045), RED))
    return "\n".join(o)


@diagram("ports", "supplyweb", "web")
def d_ports(D, t, lab, rng):
    """A web of ports linked by shipping lines; one side goes dark and
    the links to it snap, then the far nodes flicker."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE WEB BREAKS", k=draw_on(t, 0.0, 0.3))]
    nodes = [(.12, .35), (.2, .7), (.36, .5), (.5, .3), (.55, .72), (.7, .45), (.84, .3), (.88, .68), (.3, .28)]
    links = [(0, 2), (1, 2), (2, 3), (2, 4), (3, 5), (4, 5), (5, 6), (5, 7), (0, 8), (8, 3), (3, 4), (6, 7)]
    P = [(D.X(px), D.Y(0.2 + 0.62 * py)) for px, py in nodes]
    dead = {0, 1, 8}
    cut = ease(_clip((t - 0.35) / 0.3))
    for a, b_ in links:
        gone = (a in dead or b_ in dead) and cut > 0.5
        o.append(ink([P[a], P[b_]], 4, s + 10 + a * 10 + b_, amp=0.6, color=INK_SOFT if not gone else RED, opacity=0.4 if gone else 0.8, dash="12 10" if gone else None))
    flick = ease(_clip((t - 0.7) / 0.3))
    for i, (x, y) in enumerate(P):
        if i in dead and cut > 0:
            col = _mix("#3f8f93", RED, cut)
        elif flick > 0 and i in (2, 3, 4):
            col = _mix("#3f8f93", YELLOW, flick * (0.5 + 0.5 * math.sin(t * 40 + i)))
        else:
            col = "#3f8f93"
        o.append(_dot(x, y, U * .028, col, INK, 3))
        o.append(_dot(x, y, U * .012, PAPER_LIGHT))
    o.append(text(P[0][0], P[0][1] - U * .06, "PORTS", int(U * .032), INK))
    if flick > 0.5:
        o.append(text(D.X(0.5), D.Y(0.93), "EMPTY SHELVES A THOUSAND KILOMETRES INLAND", int(U * .042), RED))
    return "\n".join(o)


@diagram("vapour", "whatwentup", "steamup")
def d_vapour(D, t, lab, rng):
    """From the impact point: steam and dust rising into a layer that
    both traps heat and blocks the sun."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHAT WENT UP", k=draw_on(t, 0.0, 0.3))]
    x0, x1 = D.X(0.06), D.X(0.94)
    gy = D.Y(0.82)
    o.append(rect(x0, gy, x1, D.Y(0.9), s + 1, SEA, INK, 3))
    sx, sy = D.X(0.8), D.Y(0.26)
    o.append(blob(circle_pts(sx, sy, U * .06, 14), s + 2, YELLOW, 1.4))
    up = ease(_clip(t / 0.6))
    cx = D.X(0.4)
    r = random.Random(s)
    for j in range(int(18 * up) + 1):
        f = j / 18.0
        px = cx + (r.random() - 0.5) * U * (0.15 + 0.6 * f)
        py = gy - (gy - D.Y(0.3)) * f
        o.append(blob(circle_pts(px, py, U * (0.03 + 0.02 * f), 10), s + 10 + j, STEAM if j % 3 else ROCK, 1.6, outline=INK, w=2.5, opacity=0.9))
    layer = ease(_clip((t - 0.5) / 0.4))
    if layer > 0:
        o.append(blob([(x0, D.Y(0.34)), (x1, D.Y(0.32)), (x1, D.Y(0.42)), (x0, D.Y(0.44))], s + 40, "#c9c2b2", 2.0, outline=INK, w=3, opacity=0.9 * layer))
        # sun rays stopped at the layer; heat arrows trapped under it
        for j in range(4):
            rx = D.X(0.62 + j * 0.08)
            o.append(ink([(sx, sy), (rx, D.Y(0.33))], 3, s + 50 + j, amp=0.4, color=YELLOW, opacity=0.8 * layer))
        for j in range(3):
            hx = D.X(0.2 + j * 0.15)
            o.append(taper((hx, gy - U * .02), (hx, D.Y(0.46)), U * .02, U * .005, s + 60 + j, RED))
            o.append(taper((hx, D.Y(0.46)), (hx + U * .06, gy - U * .06), U * .012, U * .003, s + 70 + j, RED))
        o.append(text(D.X(0.2), D.Y(0.5), "HEAT TRAPPED", int(U * .034), RED))
        o.append(text(D.X(0.75), D.Y(0.5), "SUN BLOCKED", int(U * .034), INK))
        if layer > 0.9:
            o.append(text(D.X(0.5), D.Y(0.95), "WHICH WINS? NOBODY IS SURE.", int(U * .042), RED))
    return "\n".join(o)


# ================================================================ the odds
@diagram("neos", "asteroidcount", "found")
def d_neos(D, t, lab, rng):
    """25,000 rocks as a field of dots; the found third lights up."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE ONES WE HAVE FOUND", k=draw_on(t, 0.0, 0.3))]
    cols, rows = 30, 10
    x0, x1, y0, y1 = D.X(0.08), D.X(0.92), D.Y(0.26), D.Y(0.78)
    lit = ease(_clip((t - 0.15) / 0.6)) * 0.31
    r = random.Random(s)
    idx = list(range(cols * rows))
    r.shuffle(idx)
    found = set(idx[:int(lit * cols * rows)])
    for i in range(cols * rows):
        cx = x0 + (x1 - x0) * ((i % cols) + 0.5) / cols
        cy = y0 + (y1 - y0) * ((i // cols) + 0.5) / rows
        o.append(_dot(cx, cy, U * .011, YELLOW if i in found else "#8a8478", INK if i in found else None, 2))
    pct = int(round(lit / 0.31 * 31))
    o.append(text(D.X(0.5), D.Y(0.9), "ABOUT 25,000 ROCKS OF 140 M OR MORE.  FOUND: %d%%" % pct, int(U * .04), RED if pct >= 31 else INK))
    return "\n".join(o)


@diagram("dart", "deflect", "nudge")
def d_dart(D, t, lab, rng):
    """A small craft crossing to a rock; the hit; the orbit drawn tighter."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "DART, 2022", k=draw_on(t, 0.0, 0.3))]
    cx, cy = D.X(0.62), D.Y(0.56)
    R = U * 0.22
    o.append(_rock(cx, cy, U * 0.09, s + 1, "#8a8478"))
    o.append(text(cx, cy + U * .16, "DIDYMOS", int(U * .03), INK_SOFT))
    hit = ease(_clip(t / 0.45))
    shrink = ease(_clip((t - 0.5) / 0.4))
    ry = R * (1 - 0.18 * shrink)
    o.append(ink(circle_pts(cx, cy, R, 32, ry=ry * 0.5), 3, s + 2, closed=True, amp=0.3, color=INK_SOFT, dash="10 8"))
    ang = 0.2 + shrink * 0.3
    mx, my = cx + math.cos(ang) * R, cy + math.sin(ang) * ry * 0.5
    o.append(_rock(mx, my, U * 0.035, s + 3))
    o.append(text(mx, my - U * .06, "DIMORPHOS, 160 M", int(U * .028), INK))
    # the craft
    sx0, sy0 = D.X(0.08), D.Y(0.3)
    px, py = sx0 + (mx - sx0) * hit, sy0 + (my - sy0) * hit
    if hit < 0.99:
        o.append(rect(px - U * .02, py - U * .012, px + U * .02, py + U * .012, s + 4, PAPER_LIGHT, INK, 2.5))
        o.append(rect(px - U * .07, py - U * .006, px - U * .02, py + U * .006, s + 5, BLUE, INK, 2))
        o.append(rect(px + U * .02, py - U * .006, px + U * .07, py + U * .006, s + 6, BLUE, INK, 2))
    else:
        for j in range(8):
            a = j * math.tau / 8
            o.append(ink([(mx, my), (mx + math.cos(a) * U * .06 * (1 + shrink), my + math.sin(a) * U * .06 * (1 + shrink))], 3, s + 10 + j, amp=0.4, color=YELLOW))
    if shrink > 0.5:
        o.append(text(D.X(0.5), D.Y(0.93), "ORBIT SHORTENED BY 32 MINUTES", int(U * .045), RED))
    else:
        o.append(text(D.X(0.5), D.Y(0.93), "570 KG AT 6 KM/S", int(U * .04), INK))
    return "\n".join(o)


@diagram("verdict", "bands", "sizebands")
def d_verdict(D, t, lab, rng):
    """Three bars: below 200 m a cushion; 300 m real; 500 m and up global."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE 2016 VERDICT", k=draw_on(t, 0.0, 0.3))]
    bands = [("UNDER 200 M", "THE OCEAN IS A CUSHION", GREEN, 0.15, 0.3), ("300 M", "A REAL WAVE. FEWER DEAD THAN ON LAND.", YELLOW, 0.4, 0.62), ("500 M AND UP", "IT NO LONGER MATTERS WHERE", RED, 0.65, 1.0)]
    x0, x1 = D.X(0.1), D.X(0.9)
    for i, (nm, msg, col, at, hf) in enumerate(bands):
        k = draw_on(t, at, 0.2)
        if k <= 0:
            continue
        y = D.Y(0.3 + i * 0.2)
        o.append(rect(x0, y - U * .035, x0 + (x1 - x0) * hf * k, y + U * .035, s + 1 + i, col, INK, 4))
        o.append(text(x0, y - U * .055, nm, int(U * .034), INK, "start"))
        if k > 0.95:
            o.append(text(x0 + U * .02, y + U * .012, msg, int(U * .03), INK, "start"))
    return "\n".join(o)
