# -*- coding: utf-8 -*-
"""The sequences of a going-under-anaesthesia episode, drawn so they
HAPPEN while the line is spoken. Same contract as the other diagram files:
fn(D, t, label, rng) -> svg, t 0..1 across the beat.

brainwaves  an EEG trace: awake (fast, small) turning into the 1 Hz slow
            wave of propofol, the awake trace fading out behind
disconnect  the brain as a web of regions talking; the links snap one by
            one until every region is an island
odds        one in N: a field of small figures, ONE of them lit red:
            [diagram odds] AWARENESS | 19600   (the number after the bar)
countdown   ten to one along a line; the numbers go grey as they are said,
            the person's outline slumps; most people never reach six
drugcurve   the drug in the blood over the minutes: the induction spike,
            the maintenance plateau, the fall at the end (emergence)
"""
import math
import random
from inkline_art import diagram, draw_on, YELLOW, GREEN, BLUE
from inkline import (ink, blob, rect, circle_pts, taper, text, label, INK, INK_SOFT, PAPER_LIGHT, SHADOW, RED, ease)
from inkline_diagrams import _cap, _dot, _mix, _clip, _partial

PINKISH = "#e9b8b0"


def _figure(D, x, gy, h, seed, col=INK):
    r = h * 0.16
    o = [blob(circle_pts(x, gy - h + r, r, 10), seed, col, 0.6),
         ink([(x, gy - h + 2 * r), (x, gy - h * 0.42)], max(2.0, h * 0.09), seed + 1, amp=0.3, color=col),
         ink([(x, gy - h * 0.42), (x - h * 0.18, gy)], max(2.0, h * 0.08), seed + 2, amp=0.3, color=col),
         ink([(x, gy - h * 0.42), (x + h * 0.18, gy)], max(2.0, h * 0.08), seed + 3, amp=0.3, color=col)]
    return "\n".join(o)


# ============================================================ brainwaves
@diagram("brainwaves", "eeg", "slowwaves")
def d_brainwaves(D, t, lab, rng):
    """An EEG trace: awake first, then the slow wave takes over."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHAT THE BRAIN IS DOING", k=draw_on(t, 0.0, 0.3))]
    x0, x1 = D.X(0.08), D.X(0.92)
    r = random.Random(s)
    # the awake trace on the upper line
    ya = D.Y(0.4)
    k1 = draw_on(t, 0.05, 0.35)
    n = 160
    pts = []
    for i in range(int(n * k1) + 1):
        f = i / n
        x = x0 + (x1 - x0) * f
        y = ya + U * 0.02 * math.sin(f * 90) + U * 0.012 * math.sin(f * 230 + 1) + U * 0.006 * r.uniform(-1, 1)
        pts.append((x, y))
    if len(pts) > 1:
        o.append(ink(pts, 3, s + 1, amp=0.2, color=INK, sharp=True))
    o.append(text(x0, ya - U * .06, "AWAKE", int(U * .034), INK, anchor="start"))
    # the anaesthetised trace on the lower line: big and slow, about one a second
    yb = D.Y(0.7)
    k2 = draw_on(t, 0.45, 0.45)
    pts = []
    for i in range(int(n * k2) + 1):
        f = i / n
        x = x0 + (x1 - x0) * f
        y = yb + U * 0.075 * math.sin(f * 6.283 * 6)
        pts.append((x, y))
    if len(pts) > 1:
        o.append(ink(pts, 5, s + 2, amp=0.3, color=RED, sharp=True))
    if k2 > 0:
        o.append(text(x0, yb - U * .12, "UNDER PROPOFOL", int(U * .034), RED, anchor="start"))
    if k2 >= 1:
        o.append(text(D.X(0.5), D.Y(0.92), "ONE SLOW WAVE A SECOND, ACROSS THE WHOLE CORTEX", int(U * .036), INK))
    return "\n".join(o)


# ============================================================ disconnect
@diagram("disconnect", "islands", "brainweb")
def d_disconnect(D, t, lab, rng):
    """Regions of the brain as nodes; the links between them snap one by one."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE CONVERSATION STOPS", k=draw_on(t, 0.0, 0.3))]
    cx, cy = D.X(0.5), D.Y(0.55)
    # a brain outline
    pts = [(cx + U * 0.36 * math.cos(a) * (1 + 0.08 * math.sin(3 * a)), cy + U * 0.26 * math.sin(a) * (1 + 0.05 * math.cos(2 * a))) for a in [i * 6.283 / 40 for i in range(40)]]
    o.append(blob(pts, s, PINKISH, 1.8, outline=INK, w=4))
    r = random.Random(s + 1)
    nodes = [(cx + U * 0.28 * math.cos(a) * r.uniform(0.5, 1.0), cy + U * 0.18 * math.sin(a) * r.uniform(0.5, 1.0)) for a in [i * 6.283 / 9 + 0.3 for i in range(9)]]
    links = [(i, j) for i in range(9) for j in range(i + 1, 9) if r.random() < 0.45]
    r.shuffle(links)
    cut = ease(_clip((t - 0.25) / 0.6))
    ncut = int(cut * len(links))
    for q, (i, j) in enumerate(links):
        (xa, ya), (xb, yb) = nodes[i], nodes[j]
        if q < ncut:
            # snapped: two stubs
            o.append(ink([(xa, ya), (xa + (xb - xa) * 0.25, ya + (yb - ya) * 0.25)], 3, s + 20 + q, amp=0.5, color=INK_SOFT, opacity=0.45))
            o.append(ink([(xb, yb), (xb + (xa - xb) * 0.25, yb + (ya - yb) * 0.25)], 3, s + 40 + q, amp=0.5, color=INK_SOFT, opacity=0.45))
        else:
            pulse = 0.5 + 0.5 * math.sin(t * 40 + q)
            o.append(ink([(xa, ya), (xb, yb)], 3.5, s + 20 + q, amp=0.4, color=BLUE, opacity=0.6 + 0.4 * pulse))
    for i, (x, y) in enumerate(nodes):
        o.append(_dot(x, y, U * .02, YELLOW if ncut < len(links) else "#8a8478", INK, 2.5))
    if cut >= 1:
        o.append(text(D.X(0.5), D.Y(0.92), "EVERY REGION STILL ALIVE. NONE OF THEM TALKING.", int(U * .036), RED))
    return "\n".join(o)


# ============================================================ odds
@diagram("odds", "oneinn", "chance")
def d_odds(D, t, lab, rng):
    """A crowd of small figures; one of them goes red. [diagram odds] LABEL | 19600
    Two numbers, [diagram odds] LABEL | 10 | 4, light up to 4 of every 10 instead."""
    U, s = min(D.DW, D.DH), D.seed
    n_ = int(float(rng[0])) if rng else 1000
    per = int(float(rng[1])) if rng and len(rng) > 1 and float(rng[1]) != float(rng[0]) else None   # one number arrives doubled
    o = [_cap(D, lab or "THE ODDS", k=draw_on(t, 0.0, 0.3))]
    cols, rows = 36, 12
    x0, x1, y0, y1 = D.X(0.06), D.X(0.94), D.Y(0.24), D.Y(0.8)
    h = (y1 - y0) / rows * 0.78
    k = draw_on(t, 0.1, 0.5)
    r = random.Random(s)
    total = cols * rows
    if per is None:
        picks = {r.randrange(total)}
    else:
        idx = list(range(total)); r.shuffle(idx)
        picks = set(idx[:int(total * per / float(max(n_, 1)))])
    shown = int(k * total)
    lit = ease(_clip((t - 0.65) / 0.25))
    for i in range(shown):
        x = x0 + (x1 - x0) * ((i % cols) + 0.5) / cols
        gy = y0 + (y1 - y0) * ((i // cols) + 1) / rows
        red = i in picks and lit > 0
        if red and per is None:
            o.append(blob(circle_pts(x, gy - h * 0.5, h * (0.9 + 0.4 * lit), 12), s + 900, "#ffd9d0", 1.0, opacity=0.8 * lit))
        o.append(_figure(D, x, gy, h * (1 + (0.3 * lit if red and per is None else 0)), s + i, RED if red else "#8a8478"))
    if lit >= 1:
        if per is None:
            o.append(text(D.X(0.5), D.Y(0.92), "ONE IN %s" % "{:,}".format(n_).upper(), int(U * .05), RED))
        else:
            o.append(text(D.X(0.5), D.Y(0.92), "UP TO %d IN EVERY %d" % (per, n_), int(U * .05), RED))
    return "\n".join(o)


# ============================================================ countdown
@diagram("countdown", "tento1", "counting")
def d_countdown(D, t, lab, rng):
    """Ten to one along a line; the said numbers grey out, the figure slumps, and the count stops."""
    U, s = min(D.DW, D.DH), D.seed
    stop = int(float(rng[0])) if rng else 6
    o = [_cap(D, lab or "COUNT BACKWARDS FROM TEN", k=draw_on(t, 0.0, 0.25))]
    x0, x1, y = D.X(0.1), D.X(0.9), D.Y(0.42)
    said = int(ease(_clip((t - 0.15) / 0.7)) * (10 - stop + 1))
    for i in range(10):
        num = 10 - i
        x = x0 + (x1 - x0) * i / 9
        done = i < said
        gone = num < stop
        col = INK_SOFT if done else (SHADOW if gone else INK)
        o.append(text(x, y, str(num), int(U * (.05 if not done else .06)), col if not (done and num == stop) else RED))
        if gone and not done:
            o.append(ink([(x - U * .02, y - U * .02), (x + U * .02, y + U * .02)], 3, s + i, amp=0.4, color=RED, opacity=0.6))
    # the figure, upright to slumped
    u = ease(_clip((t - 0.2) / 0.6))
    fx, gy = D.X(0.5), D.Y(0.82)
    h = U * 0.3
    lean = u * 70
    o.append(blob(circle_pts(fx + h * 0.05 * u, gy - h + h * 0.16 + h * 0.5 * u, h * 0.16, 10), s + 50, INK, 0.6))
    o.append(ink([(fx, gy - h * 0.42), (fx + math.sin(math.radians(lean)) * h * 0.4, gy - h * 0.42 - math.cos(math.radians(lean)) * h * 0.4)], h * 0.09, s + 51, amp=0.3, color=INK))
    o.append(ink([(fx, gy - h * 0.42), (fx - h * 0.18, gy)], h * 0.08, s + 52, amp=0.3, color=INK))
    o.append(ink([(fx, gy - h * 0.42), (fx + h * 0.18, gy)], h * 0.08, s + 53, amp=0.3, color=INK))
    if said >= 10 - stop + 1:
        o.append(text(D.X(0.5), D.Y(0.94), "MOST PEOPLE NEVER GET PAST %s" % {6: "SIX", 7: "SEVEN", 5: "FIVE"}.get(stop, str(stop)), int(U * .04), RED))
    return "\n".join(o)


# ============================================================ drugcurve
@diagram("drugcurve", "druglevel", "maintenance")
def d_drugcurve(D, t, lab, rng):
    """Drug in the blood over the operation: the spike, the plateau, the fall."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE DRUG IN YOUR BLOOD", k=draw_on(t, 0.0, 0.3))]
    x0, x1, y0, y1 = D.X(0.1), D.X(0.92), D.Y(0.78), D.Y(0.3)
    o.append(ink([(x0, y1), (x0, y0), (x1, y0)], 4, s + 1, amp=0.6))
    o.append(text(x0 - U * .02, y1, "LEVEL", int(U * .028), INK_SOFT, anchor="end"))
    o.append(text(x1, y0 + U * .05, "TIME", int(U * .028), INK_SOFT, anchor="end"))
    # awake line
    thr = y0 - (y0 - y1) * 0.45
    o.append(ink([(x0, thr), (x1, thr)], 2.5, s + 2, amp=0.3, color=INK_SOFT, opacity=0.6))
    o.append(text(x0 + U * .02, thr - U * .02, "AWAKE BELOW THIS LINE", int(U * .028), INK_SOFT, anchor="start"))
    k = draw_on(t, 0.1, 0.8)
    pts = []
    n = 120
    for i in range(int(n * k) + 1):
        f = i / n
        if f < 0.08:
            lvl = (f / 0.08) ** 0.5
        elif f < 0.16:
            lvl = 1.0 - 0.25 * (f - 0.08) / 0.08
        elif f < 0.78:
            lvl = 0.75 + 0.03 * math.sin(f * 40)
        else:
            lvl = 0.75 * (1 - (f - 0.78) / 0.22) ** 1.6
        pts.append((x0 + (x1 - x0) * f, y0 - (y0 - y1) * lvl))
    if len(pts) > 1:
        o.append(ink(pts, 5, s + 3, amp=0.3, color=RED, sharp=True))
    if k > 0.2:
        o.append(text(x0 + (x1 - x0) * 0.08, y1 - U * .04, "THE PUSH", int(U * .03), RED))
    if k > 0.5:
        o.append(text(x0 + (x1 - x0) * 0.45, y0 - (y0 - y1) * 0.75 - U * .05, "TOPPED UP EVERY MINUTE", int(U * .03), INK))
    if k >= 1:
        o.append(text(x0 + (x1 - x0) * 0.88, thr + U * .06, "YOU", int(U * .034), RED))
    return "\n".join(o)


# ============================================================ aspirate
@diagram("aspirate", "fullstomach", "nilbymouth")
def d_aspirate(D, t, lab, rng):
    """A body in section, in colour: ribs, the lungs as a branching tree,
    the gullet, the stomach with last night's dinner in it (chunks, acid),
    the valve at the top. The reflexes switch OFF, the valve opens, the
    chunks climb the gullet one by one and drop into the lung, which goes
    dark where they land."""
    U, s = min(D.DW, D.DH), D.seed
    r = random.Random(s)
    o = [_cap(D, lab or "WHY YOU HAD TO FAST", k=draw_on(t, 0.0, 0.3))]
    cx, top, bot = D.X(0.5), D.Y(0.22), D.Y(0.9)
    H = bot - top
    k_body = draw_on(t, 0.0, 0.25)
    # torso, skin and a warmer inside
    o.append(blob([(cx - U * .2, top), (cx + U * .2, top), (cx + U * .22, bot), (cx - U * .22, bot)], s, "#f1c9b8", 2.4, outline=INK, w=4))
    o.append(blob([(cx - U * .17, top + H * .04), (cx + U * .17, top + H * .04), (cx + U * .19, bot - H * .04), (cx - U * .19, bot - H * .04)], s + 20, "#f7dccd", 1.2))
    # ribs: pale arcs either side
    for i in range(5):
        y = top + H * (0.14 + i * 0.09)
        for sgn in (-1, 1):
            pts = [(cx + sgn * U * (.03 + f * .16), y + H * .03 * math.sin(f * 3.1)) for f in [q / 8 for q in range(9)]]
            o.append(ink(pts, 3, s + 30 + i * 2 + (sgn > 0), amp=0.25, color="#e0b09c", opacity=0.9 * k_body))
    # lungs: two lobes, with the bronchial tree inside
    lungs = []
    for sgn in (-1, 1):
        lx = cx + sgn * U * .095
        o.append(blob(circle_pts(lx, top + H * .31, U * .075, 16, ry=H * .2), s + 1 + (sgn > 0), "#f3a9a0", 1.6, outline=INK, w=3))
        lungs.append((lx, top + H * .31))
        # branches
        bx, by = cx + sgn * U * .02, top + H * .2
        for d in range(3):
            ex, ey = bx + sgn * U * (.03 + d * .02), by + H * (.05 + d * .07)
            o.append(ink([(bx, by), (ex, ey)], 3.0 - d * 0.6, s + 40 + d + (sgn > 0) * 5, amp=0.3, color="#b8544c", opacity=0.8))
            for e in (-1, 1):
                o.append(ink([(ex, ey), (ex + sgn * U * .025, ey + e * H * .035 + H * .02)], 1.6, s + 50 + d * 2 + (e > 0), amp=0.3, color="#b8544c", opacity=0.7))
    o.append(text(cx - U * .2, top + H * .1, "LUNGS", int(U * .026), INK, anchor="start"))
    # windpipe (rings) and gullet behind it
    o.append(ink([(cx, top - U * .02), (cx, top + H * .2)], 9, s + 3, amp=0.3, color="#f7e0d8"))
    for i in range(6):
        y = top + H * (0.02 + i * 0.03)
        o.append(ink([(cx - U * .012, y), (cx + U * .012, y)], 1.6, s + 60 + i, amp=0.2, color=INK, opacity=0.7))
    o.append(ink([(cx - U * .014, top - U * .02), (cx - U * .014, top + H * .2)], 2.2, s + 4, amp=0.3, color=INK))
    o.append(ink([(cx + U * .014, top - U * .02), (cx + U * .014, top + H * .2)], 2.2, s + 5, amp=0.3, color=INK))
    gullet = [(cx + U * .04, top - U * .02), (cx + U * .045, top + H * .3), (cx + U * .03, top + H * .5), (cx - U * .03, top + H * .58)]
    o.append(ink(gullet, 10, s + 6, amp=0.3, color="#e8a99e"))
    o.append(ink(gullet, 3, s + 7, amp=0.3, color=INK, opacity=0.7))
    o.append(text(cx + U * .05, top + H * .56, "GULLET", int(U * .024), INK, anchor="start"))
    # diaphragm: a dome under the lungs
    dome = [(cx - U * .17, top + H * .56), (cx - U * .08, top + H * .5), (cx, top + H * .48), (cx + U * .08, top + H * .5), (cx + U * .17, top + H * .56)]
    o.append(ink(dome, 3.5, s + 8, amp=0.3, color="#b8544c", opacity=0.8))
    # the stomach: a bag with folds, acid at the bottom, dinner in it
    sx, sy = cx - U * .07, top + H * .7
    o.append(blob(circle_pts(sx, sy, U * .11, 16, ry=H * .14), s + 9, "#f3b8ad", 1.6, outline=INK, w=3.5))
    for i in range(4):
        y = sy - H * .08 + i * H * .045
        o.append(ink([(sx - U * .07, y), (sx - U * .02, y + H * .01), (sx + U * .04, y - H * .005)], 1.4, s + 70 + i, amp=0.4, color="#c9756a", opacity=0.6))
    empty = ease(_clip((t - 0.42) / 0.4))          # 0 full .. 1 gone
    # acid pool
    o.append(blob(circle_pts(sx, sy + H * .07, U * .08, 12, ry=H * .035), s + 10, "#d9d15a", 1.0, opacity=0.7))
    # the chunks of dinner: coloured bits that sit in the bag, then leave one at a time
    bits = []
    for i in range(9):
        a = r.uniform(0, 6.283)
        rr = r.uniform(0.2, 1.0)
        bits.append((sx + math.cos(a) * U * .065 * rr, sy + H * .02 + math.sin(a) * H * .07 * rr,
                     ["#7aa64a", "#d98a3a", "#8b5a2b", "#e6c24a", "#b04a3a"][i % 5], U * r.uniform(.012, .02)))
    # stomach end first: up the gullet, over the top, down the windpipe, into the right lung
    path = list(reversed(gullet)) + [(cx, top + H * .02), (cx, top + H * .2), (cx + U * .04, top + H * .3), (lungs[1][0], lungs[1][1] + H * .06)]
    k = ease(_clip((t - 0.42) / 0.5))
    landed = 0
    for i, (bx, by, col, br) in enumerate(bits):
        # each bit sets off a little after the one before it
        f = _clip((k - i * 0.07) / 0.45)
        if f <= 0:
            o.append(blob(circle_pts(bx, by, br, 8), s + 80 + i, col, 0.8, opacity=0.95))
            continue
        if f >= 1:
            landed += 1
            lx, ly = lungs[1]
            o.append(blob(circle_pts(lx - U * .01 + (i % 3) * U * .012, ly + H * .06 + (i % 2) * H * .03, br, 8), s + 80 + i, col, 0.8, opacity=0.9))
            continue
        # along the gullet, from the stomach up and over into the windpipe
        seg = f * (len(path) - 1)
        a, b_ = int(seg), min(int(seg) + 1, len(path) - 1)
        q = seg - a
        px = path[a][0] + (path[b_][0] - path[a][0]) * q
        py = path[a][1] + (path[b_][1] - path[a][1]) * q
        o.append(blob(circle_pts(px, py, br, 8), s + 80 + i, col, 0.8, opacity=0.95))
    if landed:
        lx, ly = lungs[1]
        o.append(blob(circle_pts(lx, ly + H * .08, U * .05 * min(1.0, landed / 6), 12, ry=H * .07 * min(1.0, landed / 6)), s + 11, "#7a3a2e", 1.2, opacity=0.35 + 0.05 * landed))
    o.append(text(sx, sy + H * .21, "LAST NIGHT'S DINNER", int(U * .026), INK))
    # the valve at the top of the stomach, and the switch
    vx, vy = gullet[-1]
    if k <= 0:
        o.append(ink([(vx - U * .02, vy), (vx + U * .02, vy)], 4, s + 12, amp=0.3, color=INK))
        o.append(text(D.X(0.8), top + H * .12, "REFLEXES: ON", int(U * .03), GREEN))
        o.append(text(D.X(0.8), top + H * .18, "the valve holds", int(U * .024), INK_SOFT))
    else:
        o.append(ink([(vx - U * .02, vy - H * .02), (vx - U * .005, vy)], 4, s + 12, amp=0.3, color=RED))
        o.append(ink([(vx + U * .02, vy - H * .02), (vx + U * .005, vy)], 4, s + 13, amp=0.3, color=RED))
        o.append(text(D.X(0.8), top + H * .12, "REFLEXES: OFF", int(U * .03), RED))
        o.append(text(D.X(0.8), top + H * .18, "the valve opens", int(U * .024), RED))
        if k > 0.35:
            o.append(text(D.X(0.8), top + H * .24, "no cough to stop it", int(U * .024), RED))
        if k > 0.85:
            o.append(text(D.X(0.5), D.Y(0.96), "INTO THE LUNGS. THAT IS WHY NOTHING SINCE MIDNIGHT.", int(U * .032), RED))
    return "\n".join(o)


# ============================================================ heatloss
@diagram("heatloss", "goingcold", "coreheat")
def d_heatloss(D, t, lab, rng):
    """A body from the front: the warm core, the vessels in the skin
    opening, the heat flowing out to the surface and off into the room,
    the core reading dropping."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "WHY YOU GET COLD", k=draw_on(t, 0.0, 0.3))]
    cx, top, bot = D.X(0.42), D.Y(0.24), D.Y(0.92)
    H = bot - top
    k = ease(_clip((t - 0.25) / 0.6))
    # body: the skin band goes from pale to flushed as the vessels open
    skin = _mix(PINKISH, "#f0a090", k)
    o.append(blob(circle_pts(cx, top + H * .09, U * .07, 14), s, skin, 1.4, outline=INK, w=4))
    o.append(blob([(cx - U * .13, top + H * .2), (cx + U * .13, top + H * .2), (cx + U * .11, bot), (cx - U * .11, bot)], s + 1, skin, 2.2, outline=INK, w=4))
    # the core: a red centre that cools
    core = _mix("#e0563f", "#f0b0a0", k)
    o.append(blob([(cx - U * .06, top + H * .28), (cx + U * .06, top + H * .28), (cx + U * .05, top + H * .8), (cx - U * .05, top + H * .8)], s + 2, core, 1.8, opacity=0.9))
    o.append(text(cx, top + H * .55, "CORE", int(U * .03), "#fffdf6"))
    # heat arrows out through the skin and into the room
    n = int(k * 10)
    r = random.Random(s + 3)
    for j in range(n):
        sgn = -1 if j % 2 else 1
        y = top + H * (0.3 + 0.5 * r.random())
        x0 = cx + sgn * U * .05
        x1 = cx + sgn * (U * .13 + U * .1 * ((t * 3 + j * 0.37) % 1.0))
        o.append(ink([(x0, y), (x1, y - U * .01)], 4, s + 10 + j, amp=0.6, color="#e0563f", opacity=0.7))
        o.append(ink([(x1 - sgn * U * .02, y - U * .025), (x1, y - U * .01), (x1 - sgn * U * .02, y + U * .005)], 3, s + 30 + j, amp=0.3, color="#e0563f", opacity=0.7))
    # the thermometer reading, dropping
    tx, ty0, ty1 = D.X(0.8), D.Y(0.3), D.Y(0.86)
    o.append(rect(tx - U * .025, ty0, tx + U * .025, ty1, s + 50, PAPER_LIGHT, INK, 3))
    lvl = 0.62 - 0.22 * k
    o.append(rect(tx - U * .015, ty1 - (ty1 - ty0) * lvl, tx + U * .015, ty1 - U * .01, s + 51, "#e0563f", "none", 0))
    o.append(text(tx, ty0 - U * .05, "%.1f°C" % (37.0 - 1.4 * k), int(U * .05), RED if k > 0.6 else INK))
    if k >= 1:
        o.append(text(D.X(0.5), D.Y(0.97), "A DEGREE OR MORE IN THE FIRST HOUR, UNLESS THEY WARM YOU", int(U * .03), RED))
    return "\n".join(o)


# ============================================================ fog
@diagram("fog", "brainfog", "delirium")
def d_fog(D, t, lab, rng):
    """A head in profile; inside it, thoughts as clear words that blur
    into grey smudges, and a calendar of days ticking past under it."""
    U, s = min(D.DW, D.DH), D.seed
    o = [_cap(D, lab or "THE FOG AFTERWARDS", k=draw_on(t, 0.0, 0.3))]
    cx, cy = D.X(0.42), D.Y(0.52)
    R = U * .24
    o.append(blob(circle_pts(cx, cy, R, 18), s, PINKISH, 2.0, outline=INK, w=4))
    o.append(blob(circle_pts(cx, cy, R * .7, 16, ry=R * .6), s + 1, "#f4c7c0", 1.6, outline=INK, w=3))
    k = ease(_clip((t - 0.25) / 0.6))
    words = ["NAME", "DATE", "WHERE", "WHY"]
    r = random.Random(s + 2)
    for j, w in enumerate(words):
        wx = cx + R * .45 * math.cos(j * 1.6 + 0.4)
        wy = cy + R * .35 * math.sin(j * 1.6 + 0.4)
        blur = _clip(k * 1.6 - j * 0.3)
        if blur < 1:
            o.append(text(wx, wy, w, int(U * .036), INK, opacity=1 - blur))
        if blur > 0:
            o.append(blob(circle_pts(wx, wy - U * .012, U * .06 * blur + U * .01, 12, ry=U * .025 * blur + U * .005), s + 10 + j, "#9a9aa0", 1.4, opacity=0.6 * blur))
    # the days going by
    x0, y = D.X(0.62), D.Y(0.86)
    nd = int(k * 7)
    for d_ in range(7):
        bx = x0 + d_ * U * .05
        o.append(rect(bx, y - U * .03, bx + U * .04, y + U * .03, s + 30 + d_, "#9a9aa0" if d_ < nd else PAPER_LIGHT, INK, 2.5))
    o.append(text(x0 + U * .17, y + U * .07, "DAYS, SOMETIMES WEEKS", int(U * .028), INK))
    if k >= 1:
        o.append(text(D.X(0.5), D.Y(0.97), "MOSTLY OLDER PATIENTS. HOW MUCH IS THE DRUGS: STILL ARGUED.", int(U * .03), RED))
    return "\n".join(o)
