# -*- coding: utf-8 -*-
"""The frozen world (batch 4): the places a 'worst winter' episode names,
every one of them a real landmark under ice, drawn in the Inkline look.

Same contract as inkline_rooms.py: fn(R, t, left) -> svg, registered with
@room("name"). All of these are outdoors in the cold: a grey-blue sky, a
white ground the cast stands on, and the one thing that says WHERE - the
frozen curtain of the falls, the stalls on the river, the ring of arches.

Rooms: frozenfalls, frostfair, chicago, darkstreet, orangegrove, drifts,
timessquare, venice, colosseum, paris, snowdunes, redsquare, icepalace,
oymyakon, tokyo, volcano, harbour, departures.
"""
import math
import random
from inkline import (room, ink, blob, rect, circle_pts, taper, INK, INK_SOFT, PAPER, PAPER_LIGHT, SHADOW, RED, ACCENTS)
from inkline_rooms_1 import _sun, _ground, _floor_f, _side, _l

SNOW, SNOW_D, ICE, ICE_D, SKY, SKY_N = "#fbfbf8", "#dfe6ec", "#cfe4ef", "#9fc3d6", "#dfe3e8", "#3b4557"
STONE, BRICK, DARK, WOOD, BULB = "#d5cfc0", "#b8705a", "#2b2a33", "#c9a978", "#f0c95c"


def _sky(R, col=None):
    """The cold sky down to the ground line (drawn first)."""
    return rect(0, 0, R.DW, R.DH, R.seed + 1, col or (SKY_N if R.night else SKY), "none", 0)


def _gy(R):
    return 0.62


def _flakes(R, t, n=16, drift=0):
    """Light snow falling, steady across beats."""
    r = random.Random(R.seed + 7)
    o = []
    for k in range(n):
        x = R.X(r.random())
        y = (r.random() * R.DH + t * 45 + k * 31) % R.DH
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.85"/>' % (x, y, 3 + 2 * (k % 3), "#ffffff" if R.night else "#b7c3cc"))
    return "\n".join(o)


def _icicles(R, x0, x1, y, seed, n=7, L=26):
    r = random.Random(seed)
    o = []
    for k in range(n):
        x = _l(x0, x1, (k + 0.5) / n) + r.uniform(-6, 6)
        ln = L * r.uniform(0.5, 1.3)
        o.append(blob([(x - 7, y), (x + 7, y), (x + 1, y + ln)], seed + k, ICE, 0.8, outline=INK, w=2.5))
    return "\n".join(o)


def _snowcap(R, x0, x1, y, seed, h=14):
    """A ridge of snow lying on top of something."""
    r = random.Random(seed)
    pts = [(x0 - 6, y)]
    n = max(3, int((x1 - x0) / 60))
    for k in range(n + 1):
        pts.append((_l(x0, x1, k / n), y - h * r.uniform(0.5, 1.0)))
    pts += [(x1 + 6, y), (x1, y + 4), (x0, y + 4)]
    return blob(pts, seed, SNOW, 1.6, outline=INK, w=3)


def _slabs(R, y0, y1, seed, n=9, col=ICE, t=0.0, vx=0.0):
    """Broken ice floating on a band of water."""
    r = random.Random(seed)
    o = []
    for k in range(n):
        w = r.uniform(50, 130)
        x = R.X(r.random())
        y = _l(y0, y1, r.random())
        o.append(blob([(x - w / 2, y), (x + w / 2 - 10, y - 4), (x + w / 2, y + 12), (x - w / 2 + 12, y + 14)], seed + k, col, 1.4, outline=INK, w=3, sharp=True))
    return "\n".join(o)


def _windows(R, x0, y0, x1, y1, seed, lit_p=0.0, step=(40, 44), col=None):
    r = random.Random(seed)
    o = []
    for wy in range(int(y0 + 24), int(y1 - 26), step[1]):
        for wx in range(int(x0 + 16), int(x1 - 26), step[0]):
            lit = r.random() < lit_p
            o.append(rect(wx, wy, wx + 18, wy + 22, seed + wx + wy, BULB if lit else (col or ("#3b4557" if R.night else "#d9e6ea")), INK, 2.2, 0.7))
    return "\n".join(o)


def _person_scale(R):
    return R.DH / 720.0


# ============================================================ the falls
@room("frozenfalls", "niagara", "falls")
def frozenfalls(R, t, left):
    """Niagara in the deep cold: the cliff, the curtain of water frozen
    into ribs of ice, mounds of frozen mist at the foot, slabs in the river."""
    s, W = R.seed, R.DW
    gy = _gy(R)
    y = R.Y(gy)
    o = [_sky(R)]
    # the far rim and the crest line the water used to pour over
    top = R.Y(0.2)
    cx0, cx1 = (R.X(0.3), R.X(1.02)) if left else (R.X(-0.02), R.X(0.7))
    o.append(blob([(cx0, top), (cx1, top - 10), (cx1, y + 30), (cx0, y + 30)], s + 2, STONE if not R.night else "#6d7684", 2.4, outline=INK, w=4, sharp=True))
    o.append(_snowcap(R, cx0, cx1, top, s + 3, 18))
    rim0, rim1 = ((cx0 - 40, cx0 + 30) if left else (cx1 - 30, cx1 + 40))
    o.append(blob([(rim0, top - 40), (rim1, top - 30), (rim1, y + 30), (rim0, y + 30)], s + 4, "#6a6670" if not R.night else "#3b4250", 2.0, outline=INK, w=4, sharp=True))
    # the frozen curtain: vertical ribs of ice, blue at the bottom
    r = random.Random(s)
    n = 11
    for k in range(n):
        x = _l(cx0 + 20, cx1 - 20, (k + 0.5) / n)
        w = (cx1 - cx0) / n * r.uniform(0.7, 1.0)
        col = ICE if k % 2 else "#e7f2f7"
        o.append(blob([(x - w / 2, top + 4), (x + w / 2, top + 4), (x + w / 2 - 6, y - 10 + r.uniform(-8, 18)), (x - w / 2 + 8, y - 4)], s + 10 + k, col, 2.0, outline=INK, w=3))
        o.append(ink([(x - w * 0.2, top + 30), (x - w * 0.15, y - 40)], 2.5, s + 30 + k, amp=0.9, color=ICE_D, opacity=0.8))
    # mounds of frozen mist at the foot
    for k, (fx, rr) in enumerate(((0.25, 110), (0.5, 150), (0.75, 120))):
        mx = _l(cx0, cx1, fx)
        o.append(blob(circle_pts(mx, y + 12, rr, 14, ry=rr * 0.5), s + 50 + k, SNOW, 2.6, outline=INK, w=4))
    o.append(_ground(R, gy, SNOW if not R.night else "#aeb4bf"))
    # the river below: dark water with slabs, then the near bank
    o.append(blob([(-20, R.Y(0.7)), (W + 20, R.Y(0.68)), (W + 20, R.Y(0.8)), (-20, R.Y(0.82))], s + 60, "#4a5f75" if R.night else "#7ea3ba", 2.0))
    o.append(_slabs(R, R.Y(0.7), R.Y(0.79), s + 61, 8))
    o.append(_ground(R, 0.82, SNOW if not R.night else "#aeb4bf"))
    o.append(_flakes(R, t, 10))
    return "\n".join(o)


# ============================================================ the Thames
@room("frostfair", "thames", "frozenriver")
def frostfair(R, t, left):
    """The Thames frozen solid: the old bridge across the back, tents and
    stalls set up on the ice, flags, a fire in a brazier."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    by = R.Y(0.44)
    # the bridge: a long deck on stone arches
    o.append(rect(-20, by - 18, W + 20, by + 10, s + 2, STONE, INK, 4))
    n = 6
    for k in range(n):
        ax = _l(0, W, (k + 0.5) / n)
        aw = W / n * 0.5
        o.append(blob([(ax - aw, R.Y(0.62)), (ax - aw, by + 10), (ax - aw * 0.6, by - 10 + 34), (ax, by - 10 + 26), (ax + aw * 0.6, by - 10 + 34), (ax + aw, by + 10), (ax + aw, R.Y(0.62))], s + 10 + k, "#c3bcae", 2.0, outline=INK, w=3.5, sharp=True))
    o.append(_snowcap(R, -10, W + 10, by - 18, s + 20, 12))
    # buildings along the bank behind the bridge
    r = random.Random(s)
    x = -30
    while x < W + 40:
        w = r.uniform(70, 130)
        h = r.uniform(70, 150)
        o.append(rect(x, by - 18 - h, x + w, by - 18, s + int(x), "#e9e4d8" if not R.night else "#4b5262", INK, 3.5))
        o.append(blob([(x - 4, by - 18 - h), (x + w / 2, by - 18 - h - 40), (x + w + 4, by - 18 - h)], s + int(x) + 1, SNOW, 1.4, outline=INK, w=3))
        x += w + r.uniform(4, 16)
    # the ice
    o.append(_ground(R, 0.62, ICE if not R.night else "#8fa5b3"))
    for k in range(6):
        cy = R.Y(r.uniform(0.66, 0.95))
        cx = R.X(r.random())
        o.append(ink([(cx, cy), (cx + r.uniform(40, 120), cy + r.uniform(-8, 8))], 2.5, s + 40 + k, amp=0.6, color=ICE_D, opacity=0.7))
    # tents on the ice, away from the cast
    tx0, tx1 = _side(R, left, 0.42)
    for k, fx in enumerate((0.15, 0.55, 0.9)):
        tx = R.X(_l(tx0, tx1, fx))
        ty = R.Y(0.86 - 0.05 * (k % 2))
        col = ACCENTS[(k * 3) % len(ACCENTS)]
        o.append(blob([(tx - 70, ty), (tx + 70, ty), (tx + 4, ty - 130)], s + 50 + k, col, 2.2, outline=INK, w=4))
        o.append(blob([(tx - 12, ty), (tx + 12, ty), (tx + 2, ty - 60)], s + 60 + k, DARK, 1.0))
        o.append(ink([(tx + 4, ty - 130), (tx + 4, ty - 160)], 3, s + 70 + k, amp=0.5))
        o.append(blob([(tx + 4, ty - 160), (tx + 40, ty - 150), (tx + 4, ty - 140)], s + 80 + k, RED, 1.0))
    # a brazier on the ice between the tents: the fire anyone can tend
    bx, by = R.X(_l(tx0, tx1, 0.35)), R.Y(0.9)
    R.hearth = (bx, by)
    o.append(blob(circle_pts(bx, by - 26, 34, 12, ry=16), s + 90, "#3b3a44", 1.4, outline=INK, w=3.5))
    for k2, dx in enumerate((-22, 22)):
        o.append(ink([(bx + dx, by - 20), (bx + dx * 1.2, by)], 5, s + 91 + k2, amp=0.4, color="#3b3a44", sharp=True))
    for k2 in range(3):
        hgt = 46 + 16 * math.sin(t * 8 + k2)
        fx2 = bx + (k2 - 1) * 14
        o.append(blob([(fx2 - 12, by - 30), (fx2 - 5, by - 30 - hgt * 0.45), (fx2, by - 30 - hgt), (fx2 + 6, by - 30 - hgt * 0.4), (fx2 + 12, by - 30)], s + 94 + k2, "#e0563f", 1.2, outline=INK, w=2.5))
        o.append(blob([(fx2 - 5, by - 30), (fx2, by - 30 - hgt * 0.5), (fx2 + 5, by - 30)], s + 97 + k2, "#f0c95c", 0.8))
    return "\n".join(o)


# ============================================================ Chicago
@room("chicago", "skyline", "lakefront")
def chicago(R, t, left):
    """A tall skyline behind a frozen lake, steam rising off the water."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    base = R.Y(0.5)
    r = random.Random(s)
    x = -20
    towers = []
    while x < W + 40:
        w = r.uniform(60, 120)
        h = r.uniform(R.DH * 0.15, R.DH * 0.42)
        towers.append((x, w, h))
        o.append(rect(x, base - h, x + w, base, s + int(x), "#cfd3d8" if not R.night else "#2f3542", INK, 4))
        o.append(_windows(R, x, base - h, x + w, base, s + int(x) + 3, 0.35 if R.night else 0.08, (26, 30)))
        o.append(_snowcap(R, x, x + w, base - h, s + int(x) + 5, 10))
        x += w + r.uniform(6, 20)
    # steam off the lake
    for k in range(7):
        sx = R.X(r.random())
        ph = (t * 0.25 + k * 0.17) % 1.0
        sy = R.Y(0.6) - ph * R.DH * 0.22
        rr = 24 + 30 * ph
        o.append(blob(circle_pts(sx, sy, rr, 12, ry=rr * 0.6), s + 60 + k, "#fffdf6", 2.0, opacity=0.75 * (1 - ph)))
    # the lake, frozen at the edge, and the snowy shore the cast stands on
    o.append(blob([(-20, R.Y(0.5)), (W + 20, R.Y(0.5)), (W + 20, R.Y(0.66)), (-20, R.Y(0.66))], s + 70, "#7ea3ba" if not R.night else "#3b4f63", 2.0))
    o.append(_slabs(R, R.Y(0.53), R.Y(0.64), s + 71, 10))
    o.append(_ground(R, 0.66, SNOW if not R.night else "#aeb4bf"))
    o.append(_flakes(R, t, 12))
    return "\n".join(o)


# ============================================================ Texas
@room("darkstreet", "texas", "blackout", "powerlines")
def darkstreet(R, t, left):
    """A suburban street with the power out: dark houses, poles with
    ice-laden lines sagging, snow on the lawns, one candle in a window."""
    s, W = R.seed, R.DW
    o = [_sky(R, "#2b2f3d")]
    r = random.Random(s)
    for k in range(30):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f3eee2" opacity="%.2f"/>' % (R.X(r.random()), R.Y(r.uniform(0.02, 0.4)), r.uniform(1, 2.2), 0.5 + 0.4 * math.sin(t * 2 + k)))
    gy = 0.62
    y = R.Y(gy)
    # houses along the back
    hx0, hx1 = _side(R, left, 0.55)
    for k in range(3):
        hx = R.X(_l(hx0, hx1, (k + 0.5) / 3))
        hw, hh = W * 0.15, R.DH * 0.2
        o.append(rect(hx - hw / 2, y - hh, hx + hw / 2, y, s + 10 + k, "#3a3f4c", INK, 4))
        o.append(blob([(hx - hw / 2 - 12, y - hh), (hx, y - hh - 60), (hx + hw / 2 + 12, y - hh)], s + 20 + k, "#4b5262", 2.0, outline=INK, w=4, sharp=True))
        o.append(_snowcap(R, hx - hw / 2 - 8, hx + hw / 2 + 8, y - hh - 4, s + 30 + k, 14))
        for j, wx in enumerate((hx - hw * 0.28, hx + hw * 0.28)):
            lit = (k == 1 and j == 0)
            o.append(rect(wx - 16, y - hh * 0.72, wx + 16, y - hh * 0.36, s + 40 + k * 2 + j, "#e8a850" if lit else "#22252d", INK, 3))
            if lit:
                o.append('<circle cx="%.1f" cy="%.1f" r="%.0f" fill="#f0a040" opacity="%.2f"/>' % (wx, y - hh * 0.54, 40, 0.18 + 0.04 * math.sin(t * 7)))
    # poles and sagging iced lines
    px = [R.X(0.12), R.X(0.5), R.X(0.88)]
    for k, x in enumerate(px):
        o.append(ink([(x, y + 10), (x + 2, R.Y(0.14))], 8, s + 50 + k, amp=0.8, color="#5a4a3a", sharp=True))
        o.append(ink([(x - 40, R.Y(0.17)), (x + 40, R.Y(0.17))], 6, s + 55 + k, amp=0.5, color="#5a4a3a", sharp=True))
        o.append(_icicles(R, x - 36, x + 36, R.Y(0.175), s + 60 + k, 5, 18))
    for k in range(2):
        xa, xb = px[k], px[k + 1]
        for dy in (0, 14):
            mid = ((xa + xb) / 2, R.Y(0.17) + dy + 70)
            o.append(ink([(xa - 30, R.Y(0.17) + dy), mid, (xb + 30, R.Y(0.17) + dy)], 4, s + 70 + k, amp=0.4))
            o.append(ink([(xa - 30, R.Y(0.17) + dy), mid, (xb + 30, R.Y(0.17) + dy)], 9, s + 80 + k, amp=0.4, color=ICE, opacity=0.55))
    o.append(_ground(R, gy, "#aeb4bf"))
    o.append(ink([(-10, R.Y(0.8)), (W + 10, R.Y(0.79))], 4, s + 91, amp=1.2, sharp=True, dash="40 26", color=INK_SOFT))
    return "\n".join(o)


# ============================================================ Florida
@room("orangegrove", "grove", "florida", "orchard")
def orangegrove(R, t, left):
    """Rows of orange trees under frost: white grass, fruit hanging with
    ice on it, a low sun."""
    s, W = R.seed, R.DW
    o = [_sky(R, "#e6e9ea" if not R.night else SKY_N), _sun(R, 0.8, 0.2)]
    gy = 0.62
    y = R.Y(gy)
    o.append(_ground(R, gy, "#e9efe6" if not R.night else "#8c9a8c"))
    r = random.Random(s)
    for k in range(7):
        fx = 0.06 + k * 0.15
        if (left and fx > 0.62) or (not left and fx < 0.38):
            depth = 0.0
        else:
            depth = 1.0
        tx = R.X(fx)
        ty = y + 10 + depth * 30
        h = 130 + depth * 50
        o.append(taper((tx, ty + 20), (tx + 2, ty - h * 0.4), 18, 9, s + 10 + k, "#7a5a3a"))
        for j, (dx, rr) in enumerate(((0, 60), (-44, 46), (46, 48), (0, 40))):
            o.append(blob(circle_pts(tx + dx * (h / 160), ty - h * 0.55 - (30 if j == 3 else 0), rr * (h / 160), 14, ry=rr * 0.85 * (h / 160)), s + 20 + k * 4 + j, "#4f8a4a" if not R.night else "#2f4a3a", 2.0, outline=INK, w=3.5))
        for j in range(6):
            ox = tx + r.uniform(-50, 50) * (h / 160)
            oy = ty - h * 0.55 + r.uniform(-40, 40) * (h / 160)
            o.append(blob(circle_pts(ox, oy, 9 * (h / 160), 10), s + 60 + k * 6 + j, "#f0913a", 0.8, outline=INK, w=2.5))
            o.append(blob([(ox - 4, oy + 7), (ox + 4, oy + 7), (ox, oy + 18)], s + 90 + k * 6 + j, ICE, 0.6, outline=INK, w=2))
        o.append(_snowcap(R, tx - 60 * (h / 160), tx + 60 * (h / 160), ty - h * 0.55 - 40 * (h / 160), s + 120 + k, 10))
    # frost on the grass
    for k in range(20):
        gx, gy2 = R.X(r.random()), R.Y(r.uniform(gy + 0.05, 0.95))
        o.append(ink([(gx - 8, gy2), (gx - 3, gy2 - 12)], 2.5, s + 200 + k, amp=0.5, color="#ffffff", opacity=0.9))
    return "\n".join(o)


# ============================================================ New York 1888
@room("drifts", "blizzard1888", "buried", "snowdrifts")
def drifts(R, t, left):
    """A street of brownstones buried: drifts up to the second-floor windows,
    a leaning telegraph pole with the wires down, no way through."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    y = R.Y(0.62)
    r = random.Random(s)
    x = -30
    while x < W + 40:
        w = r.uniform(120, 200)
        h = R.DH * r.uniform(0.42, 0.55)
        o.append(rect(x, y - h, x + w, y + 60, s + int(x), BRICK if not R.night else "#6a4a44", INK, 4))
        o.append(_windows(R, x, y - h, x + w, y - h * 0.15, s + int(x) + 3, 0.15, (48, 60), "#d9e6ea"))
        o.append(_snowcap(R, x - 6, x + w + 6, y - h, s + int(x) + 5, 16))
        x += w + r.uniform(4, 12)
    # the drifts: a mound of snow, up to the second-floor windows
    pts = [(-20, y + 80)]
    for k in range(9):
        fx = k / 8
        pts.append((R.X(fx), y - R.DH * (0.12 + 0.16 * abs(math.sin(fx * 5.1 + s % 7)))))
    pts += [(W + 20, y + 80), (W + 20, R.DH + 10), (-20, R.DH + 10)]
    o.append(blob(pts, s + 60, SNOW if not R.night else "#aeb4bf", 3.0, outline=INK, w=4))
    o.append(_ground(R, 0.885, SNOW if not R.night else "#aeb4bf", line=False))
    # a leaning pole with the wires down
    px = R.X(0.12 if left else 0.88)
    o.append(ink([(px, R.Y(0.88)), (px + (30 if left else -30), R.Y(0.34))], 9, s + 70, amp=0.8, color="#5a4a3a", sharp=True))
    o.append(ink([(px - 40 + (26 if left else -26), R.Y(0.36)), (px + 40 + (26 if left else -26), R.Y(0.36))], 6, s + 71, amp=0.5, color="#5a4a3a", sharp=True))
    for k in range(3):
        o.append(ink([(px + (20 if left else -20), R.Y(0.36) + k * 6), (px + (200 if left else -200), R.Y(0.6) + k * 30), (px + (330 if left else -330), R.Y(0.86))], 3.5, s + 80 + k, amp=0.8))
    o.append(_flakes(R, t, 22, 30))
    return "\n".join(o)


# ============================================================ Times Square
@room("timessquare", "emptysquare", "citysquare")
def timessquare(R, t, left):
    """Tall buildings hung with dark screens, a wide street empty under
    snow, a traffic light blinking at nobody."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    base = R.Y(0.62)
    r = random.Random(s)
    for side, (x0, x1) in enumerate(((R.X(-0.02), R.X(0.36)), (R.X(0.64), R.X(1.02)))):
        h = R.DH * 0.6
        o.append(rect(x0, base - h, x1, base, s + 2 + side, "#c9ccd2" if not R.night else "#2f3542", INK, 4))
        for k in range(3):
            sy0 = base - h + 30 + k * h * 0.28
            o.append(rect(x0 + 20, sy0, x1 - 20, sy0 + h * 0.2, s + 10 + side * 3 + k, "#1d1f26", INK, 3.5))
            o.append(ink([(x0 + 30, sy0 + h * 0.06), (x1 - 40, sy0 + h * 0.07)], 3, s + 20 + side * 3 + k, amp=0.6, color="#3a3f4c", opacity=0.7))
        o.append(_snowcap(R, x0, x1, base - h, s + 30 + side, 14))
    # the far end of the street
    o.append(rect(R.X(0.36), base - R.DH * 0.3, R.X(0.64), base, s + 40, "#d9dce2" if not R.night else "#3b4250", INK, 3.5))
    o.append(_windows(R, R.X(0.36), base - R.DH * 0.3, R.X(0.64), base, s + 41, 0.05, (34, 36)))
    o.append(_ground(R, 0.62, SNOW if not R.night else "#aeb4bf"))
    o.append(ink([(-10, R.Y(0.8)), (W + 10, R.Y(0.79))], 4, s + 91, amp=1.2, sharp=True, dash="40 26", color=INK_SOFT))
    # a traffic light at the side, blinking amber
    lx = R.X(0.9 if left else 0.1)
    o.append(ink([(lx, R.Y(0.88)), (lx, R.Y(0.42))], 7, s + 50, amp=0.6, color=DARK, sharp=True))
    o.append(rect(lx - 18, R.Y(0.3), lx + 18, R.Y(0.44), s + 51, DARK, INK, 3.5))
    on = (t % 1.2) < 0.6
    o.append('<circle cx="%.1f" cy="%.1f" r="9" fill="%s"/>' % (lx, R.Y(0.37), "#f0a040" if on else "#4a4a50"))
    o.append(_flakes(R, t, 14))
    return "\n".join(o)


# ============================================================ Venice
@room("venice", "canal", "lagoon")
def venice(R, t, left):
    """A canal frozen over between tall pastel houses, a stepped bridge
    across it, a gondola stuck in the ice."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    y = R.Y(0.62)
    r = random.Random(s)
    cols = ["#e6b98a", "#d99a8a", "#e9d7a8", "#c9a5a0", "#dbc4a0"]
    x = -20
    k = 0
    while x < W + 40:
        w = r.uniform(90, 150)
        h = R.DH * r.uniform(0.35, 0.5)
        o.append(rect(x, y - h, x + w, y - 10, s + int(x), cols[k % len(cols)] if not R.night else "#5a4e58", INK, 4))
        for wy in range(int(y - h + 30), int(y - 60), 56):
            for wx in range(int(x + 16), int(x + w - 30), 44):
                o.append(blob([(wx, wy + 30), (wx, wy + 8), (wx + 10, wy), (wx + 20, wy + 8), (wx + 20, wy + 30)], s + wx + wy, "#3b4557", 0.8, outline=INK, w=2.2, sharp=True))
        o.append(_snowcap(R, x - 4, x + w + 4, y - h, s + int(x) + 5, 12))
        x += w + 4
        k += 1
    # the ice
    o.append(_ground(R, 0.62, ICE if not R.night else "#8fa5b3"))
    # the bridge, stepping up over the canal
    bx = R.X(0.5)
    by = y + 26
    o.append(blob([(bx - 230, by), (bx - 130, by - 90), (bx + 130, by - 90), (bx + 230, by)], s + 60, STONE, 2.0, outline=INK, w=4, sharp=True))
    o.append(blob([(bx - 100, by), (bx - 70, by - 50), (bx + 70, by - 50), (bx + 100, by)], s + 61, ICE if not R.night else "#3b4f63", 2.0, outline=INK, w=3.5, sharp=True))
    o.append(ink([(bx - 210, by - 24), (bx - 130, by - 112), (bx + 130, by - 112), (bx + 210, by - 24)], 4, s + 62, amp=0.6, sharp=True))
    for k in range(-4, 5):
        o.append(ink([(bx - 130 + k * 65 * 0 + k * 32, by - 90 - (22 if abs(k) < 3 else 12) * 0), (bx - 130 + k * 32 * 0 + k * 32, by - 90 + 0)], 2.5, s + 63 + k, amp=0.4, color=INK_SOFT, opacity=0.5))
    o.append(_snowcap(R, bx - 120, bx + 120, by - 112, s + 64, 8))
    for k in range(7):
        cy = R.Y(r.uniform(0.66, 0.95))
        cx = R.X(r.random())
        o.append(ink([(cx, cy), (cx + r.uniform(50, 140), cy + r.uniform(-10, 10))], 2.5, s + 70 + k, amp=0.6, color=ICE_D, opacity=0.7))
    # the gondola, stuck
    gx = R.X(_l(*_side(R, left, 0.3), 0.5))
    gy2 = R.Y(0.8)
    o.append(blob([(gx - 150, gy2 - 30), (gx - 120, gy2), (gx + 120, gy2), (gx + 150, gy2 - 36), (gx + 100, gy2 - 12), (gx - 100, gy2 - 12)], s + 80, DARK, 1.6, outline=INK, w=4))
    o.append(ink([(gx - 140, gy2 - 30), (gx - 150, gy2 - 58)], 5, s + 81, amp=0.5))
    o.append(blob([(gx - 130, gy2 - 6), (gx + 130, gy2 - 6), (gx + 150, gy2 + 8), (gx - 150, gy2 + 8)], s + 82, ICE, 1.2, outline=INK, w=3, sharp=True))
    return "\n".join(o)


# ============================================================ Rome
@room("colosseum", "rome", "arena")
def colosseum(R, t, left):
    """The ring of arches, two tiers, with snow lying on every ledge and the
    broken end of the wall against the sky."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    y = R.Y(0.62)
    x0, x1 = R.X(-0.05), R.X(1.05)
    top = R.Y(0.14)
    col = "#d9c9a8" if not R.night else "#6a5f50"
    # the broken wall: taller on one side
    o.append(blob([(x0, y), (x0, top + 30), (R.X(0.35), top), (R.X(0.62), top + 60), (R.X(0.8), top + 140), (x1, top + 170), (x1, y)], s + 2, col, 2.6, outline=INK, w=5, sharp=True))
    # tiers of arches
    tiers = [(top + 40, R.Y(0.34)), (R.Y(0.36), R.Y(0.5)), (R.Y(0.52), y - 4)]
    n = 9
    for ti, (ty0, ty1) in enumerate(tiers):
        for k in range(n):
            ax = _l(x0 + 30, x1 - 30, (k + 0.5) / n)
            lim = top + 30 + (ax - x0) / (x1 - x0) * 150
            if ty0 < lim - 10:
                continue
            aw = (x1 - x0) / n * 0.28
            o.append(blob([(ax - aw, ty1), (ax - aw, ty0 + aw * 0.9), (ax - aw * 0.55, ty0 + 8), (ax, ty0), (ax + aw * 0.55, ty0 + 8), (ax + aw, ty0 + aw * 0.9), (ax + aw, ty1)], s + 10 + ti * n + k, "#5a5560" if not R.night else "#2b2a33", 1.6, outline=INK, w=3, sharp=True))
        o.append(_snowcap(R, x0, x1, ty0 - 4, s + 40 + ti, 12))
    o.append(_ground(R, 0.62, SNOW if not R.night else "#aeb4bf"))
    o.append(_flakes(R, t, 14))
    return "\n".join(o)


# ============================================================ Paris
@room("paris", "seine", "eiffel")
def paris(R, t, left):
    """An iron tower rimed with frost over a river full of ice, a stone
    bridge with the blocks piling against its piers."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    y = R.Y(0.5)
    tx = R.X(0.76 if left else 0.24)
    top = R.Y(0.04)
    tw = R.DW * 0.19
    col = "#5a5560" if not R.night else "#2b2a33"
    # far buildings across the river
    r = random.Random(s)
    x = -20
    while x < W + 40:
        w = r.uniform(80, 140)
        h = R.DH * r.uniform(0.08, 0.16)
        o.append(rect(x, y - h, x + w, y, s + int(x), "#e3dccb" if not R.night else "#4b5262", INK, 3.5))
        o.append(_snowcap(R, x, x + w, y - h, s + int(x) + 1, 8))
        x += w + 4
    # the tower: two curving legs, two decks, a lattice of thin ink
    legL = [(tx - tw, y), (tx - tw * 0.72, R.Y(0.36)), (tx - tw * 0.3, R.Y(0.2)), (tx - tw * 0.07, top)]
    legR = [(tx + tw, y), (tx + tw * 0.72, R.Y(0.36)), (tx + tw * 0.3, R.Y(0.2)), (tx + tw * 0.07, top)]
    o.append(blob(legL + legR[::-1], s + 2, "none", 1.0, outline=col, w=8))
    o.append(blob([(tx - tw, y), (tx - tw * 0.55, y - 50), (tx, y - 80), (tx + tw * 0.55, y - 50), (tx + tw, y)], s + 8, "none", 1.0, outline=col, w=6))
    for k in range(16):
        f = (k + 0.5) / 16
        ww = tw * (1 - f) ** 0.8 * 0.98
        yy = _l(y, top, f)
        o.append(ink([(tx - ww, yy), (tx + ww, yy)], 2.5, s + 20 + k, amp=0.4, color=col, opacity=0.8))
        if k % 2:
            o.append(ink([(tx - ww, yy), (tx + ww * 0.7, yy - (y - top) / 16)], 1.8, s + 40 + k, amp=0.3, color=col, opacity=0.6))
            o.append(ink([(tx + ww, yy), (tx - ww * 0.7, yy - (y - top) / 16)], 1.8, s + 60 + k, amp=0.3, color=col, opacity=0.6))
    for k, fy in enumerate((0.36, 0.2)):
        ww = tw * (0.78 if k == 0 else 0.36)
        o.append(rect(tx - ww, R.Y(fy) - 12, tx + ww, R.Y(fy) + 8, s + 4 + k, col, INK, 3))
        o.append(_snowcap(R, tx - ww, tx + ww, R.Y(fy) - 12, s + 6 + k, 12))
    o.append(ink([(tx, top), (tx, top - 30)], 4, s + 9, amp=0.4, color=col))
    # the river with ice, the bridge, the near quay
    o.append(blob([(-20, y), (W + 20, y), (W + 20, R.Y(0.72)), (-20, R.Y(0.72))], s + 70, "#7ea3ba" if not R.night else "#3b4f63", 2.0))
    o.append(_slabs(R, R.Y(0.53), R.Y(0.7), s + 71, 16))
    bx = R.X(0.3 if left else 0.7)
    by = R.Y(0.6)
    for k in range(-1, 2):
        px = bx + k * 150
        o.append(rect(px - 22, by - 30, px + 22, R.Y(0.7), s + 80 + k, STONE, INK, 3.5))
        # ice blocks piling against the pier
        for j in range(3):
            o.append(blob([(px - 60 + j * 14, by + 10 + j * 18), (px - 20, by + 4 + j * 18), (px - 16, by + 22 + j * 18), (px - 56 + j * 14, by + 28 + j * 18)], s + 90 + k * 3 + j, ICE, 1.2, outline=INK, w=3, sharp=True))
    o.append(rect(bx - 250, by - 46, bx + 250, by - 26, s + 72, STONE, INK, 3.5))
    for k in range(-1, 2):
        px = bx + k * 150
        o.append(ink([(px - 60, by - 26), (px - 40, by - 8), (px, by), (px + 40, by - 8), (px + 60, by - 26)], 4, s + 100 + k, amp=0.6, sharp=True))
    o.append(_snowcap(R, bx - 250, bx + 250, by - 46, s + 73, 10))
    o.append(_ground(R, 0.72, SNOW if not R.night else "#aeb4bf"))
    return "\n".join(o)


# ============================================================ the Sahara
@room("snowdunes", "sahara", "desertsnow", "ainsefra")
def snowdunes(R, t, left):
    """Orange dunes with snow lying along every ridge and in the hollows,
    one palm, a low sun."""
    s, W = R.seed, R.DW
    o = [_sky(R, "#dbe3ea" if not R.night else SKY_N), _sun(R, 0.76, 0.2)]
    r = random.Random(s)
    for k, (fy, col, amp) in enumerate(((0.5, "#e4a85a", 60), (0.58, "#d9903f", 50), (0.66, "#c97a2f", 40))):
        y = R.Y(fy)
        pts = [(-20, y + 60)]
        for j in range(7):
            pts.append((R.X(j / 6), y - amp * (0.3 + 0.7 * abs(math.sin(j * 1.7 + k * 2 + s % 5)))))
        pts += [(W + 20, y + 60)]
        o.append(blob(pts + [(W + 20, R.DH + 10), (-20, R.DH + 10)], s + 10 + k, col if not R.night else "#7a5a3a", 2.6, outline=INK, w=4))
        # snow lying along the crest, thicker in the hollows
        ridge = pts[1:8]
        under = [(x, yy + 18 + 14 * abs(math.sin(x * 0.01 + k))) for (x, yy) in ridge][::-1]
        o.append(blob(ridge + under, s + 30 + k, SNOW, 1.6, outline=INK, w=3))
    o.append(_ground(R, 0.72, "#e0a45c" if not R.night else "#7a5a3a", line=False))
    gpts = [(-20, R.Y(0.72))] + [(R.X(j / 6), R.Y(0.72) + 10 * math.sin(j * 1.3 + s)) for j in range(7)] + [(W + 20, R.Y(0.72))]
    o.append(blob(gpts + [(W + 20, R.Y(0.8)), (-20, R.Y(0.8))], s + 60, SNOW, 2.0, outline=INK, w=3))
    for k in range(5):
        px, py = R.X(r.random()), R.Y(r.uniform(0.84, 0.96))
        o.append(blob([(px - 70, py), (px + 60, py - 4), (px + 80, py + 10), (px - 50, py + 12)], s + 61 + k, SNOW, 1.8, outline=INK, w=3))
    # a palm
    px = R.X(0.9 if left else 0.1)
    base = R.Y(0.86)
    o.append(taper((px - 10, base), (px + 14, base - 240), 24, 10, s + 80, "#8a6a4a"))
    for k, a in enumerate((-2.9, -2.4, -1.6, -0.9, -0.3)):
        L = 110 + 20 * (k % 2)
        o.append(taper((px + 14, base - 240), (px + 14 + math.cos(a) * L, base - 240 + math.sin(a) * L * 0.55 + 30), 22, 4, s + 81 + k, "#4c9a5a" if not R.night else "#2f4a3a"))
    o.append(_snowcap(R, px - 40, px + 70, base - 250, s + 90, 10))
    o.append(_flakes(R, t, 10))
    return "\n".join(o)


# ============================================================ Moscow
@room("redsquare", "moscow", "kremlin")
def redsquare(R, t, left):
    """A red wall with a tower, onion domes behind it, deep snow in the
    square."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    y = R.Y(0.62)
    wall_top = R.Y(0.42)
    o.append(rect(-20, wall_top, W + 20, y, s + 2, "#b8433a" if not R.night else "#6a2a28", INK, 4))
    for k in range(int(W / 70) + 2):
        o.append(rect(k * 70 - 10, wall_top - 18, k * 70 + 30, wall_top, s + 10 + k, "#b8433a" if not R.night else "#6a2a28", INK, 3))
    o.append(_snowcap(R, -20, W + 20, wall_top - 18, s + 30, 12))
    # the tower
    tx = R.X(0.22 if left else 0.78)
    o.append(rect(tx - 50, R.Y(0.16), tx + 50, y, s + 40, "#b8433a" if not R.night else "#6a2a28", INK, 4))
    o.append(blob([(tx - 56, R.Y(0.16)), (tx + 56, R.Y(0.16)), (tx, R.Y(0.04))], s + 41, "#3f8f93" if not R.night else "#2f4a4a", 2.0, outline=INK, w=4, sharp=True))
    o.append(blob(circle_pts(tx, R.Y(0.2), 22, 12), s + 42, "#fffdf6", 1.0, outline=INK, w=3))
    o.append(ink([(tx, R.Y(0.2)), (tx + 10, R.Y(0.16))], 3, s + 43, amp=0.4))
    # onion domes behind the wall
    r = random.Random(s)
    dx0, dx1 = _side(R, left, 0.5)
    for k in range(4):
        dx = R.X(_l(dx0, dx1, (k + 0.5) / 4))
        h = R.DH * r.uniform(0.08, 0.16)
        rr = 26 + 10 * (k % 2)
        col = ACCENTS[(k * 2 + 1) % len(ACCENTS)]
        o.append(rect(dx - rr * 0.8, wall_top - h, dx + rr * 0.8, wall_top, s + 50 + k, "#e9e4d8" if not R.night else "#5a5560", INK, 3.5))
        o.append(blob([(dx - rr, wall_top - h), (dx - rr, wall_top - h - rr), (dx - rr * 0.4, wall_top - h - rr * 1.7), (dx, wall_top - h - rr * 2.4), (dx + rr * 0.4, wall_top - h - rr * 1.7), (dx + rr, wall_top - h - rr), (dx + rr, wall_top - h)], s + 60 + k, col, 1.6, outline=INK, w=3.5))
        o.append(ink([(dx, wall_top - h - rr * 2.4), (dx, wall_top - h - rr * 2.9)], 3, s + 70 + k, amp=0.4))
        o.append(_snowcap(R, dx - rr * 0.6, dx + rr * 0.6, wall_top - h - rr * 1.7, s + 80 + k, 8))
    o.append(_ground(R, 0.62, SNOW if not R.night else "#aeb4bf"))
    o.append(_flakes(R, t, 18, 30))
    return "\n".join(o)


# ============================================================ St Petersburg
@room("icepalace", "palaceofice")
def icepalace(R, t, left):
    """A palace built of blocks of ice, blue and see-through, columns at the
    door, lanterns lit inside it, at night."""
    s, W = R.seed, R.DW
    o = [_sky(R, "#2b2f3d")]
    r = random.Random(s)
    for k in range(30):
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f3eee2" opacity="%.2f"/>' % (R.X(r.random()), R.Y(r.uniform(0.02, 0.3)), r.uniform(1, 2.2), 0.5 + 0.4 * math.sin(t * 2 + k)))
    y = R.Y(0.62)
    x0, x1 = R.X(0.08), R.X(0.92)
    top = R.Y(0.28)
    o.append(rect(x0, top, x1, y, s + 2, "#8fbdd6", INK, 4.5))
    # the blocks
    for row, wy in enumerate(range(int(top), int(y), 34)):
        off = 30 if row % 2 else 0
        for wx in range(int(x0) - off, int(x1), 60):
            o.append(rect(max(x0, wx), wy, min(x1, wx + 60), min(y, wy + 34), s + wx + wy, "none", INK_SOFT, 1.6, 0.6))
    # columns and the door
    cx = R.X(0.5)
    for dx in (-140, 140):
        o.append(rect(cx + dx - 18, top - 30, cx + dx + 18, y, s + 20 + dx, "#bfe0ef", INK, 3.5))
    o.append(blob([(cx - 60, y), (cx - 60, top + 60), (cx, top + 10), (cx + 60, top + 60), (cx + 60, y)], s + 30, "#1d2a3a", 1.4, outline=INK, w=3.5, sharp=True))
    # the roof and a snow line
    o.append(blob([(x0 - 20, top), (cx, R.Y(0.1)), (x1 + 20, top)], s + 40, "#a9d0e4", 2.0, outline=INK, w=4, sharp=True))
    o.append(_snowcap(R, x0 - 20, x1 + 20, top - 2, s + 41, 10))
    # lanterns glowing through the ice
    for k, fx in enumerate((0.22, 0.36, 0.64, 0.78)):
        lx = R.X(fx)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.0f" fill="#f0c95c" opacity="%.2f"/>' % (lx, R.Y(0.46), 46, 0.22 + 0.05 * math.sin(t * 5 + k)))
        o.append(rect(lx - 12, R.Y(0.44), lx + 12, R.Y(0.5), s + 50 + k, "#f0c95c", INK, 3))
    o.append(_ground(R, 0.62, "#aeb4bf"))
    return "\n".join(o)


# ============================================================ Siberia
@room("oymyakon", "siberia", "frozenvillage")
def oymyakon(R, t, left):
    """Low wooden houses with smoke standing straight up, ice fog hanging
    over the ground, a car running with its exhaust freezing."""
    s, W = R.seed, R.DW
    o = [_sky(R, "#e7ebf0" if not R.night else SKY_N)]
    if not R.night:
        o.append(blob(circle_pts(R.X(0.78), R.Y(0.3), 34, 16), s + 42, "#f6e2b0", 1.2, opacity=0.7))
    y = R.Y(0.62)
    r = random.Random(s)
    hx0, hx1 = _side(R, left, 0.6)
    for k in range(3):
        hx = R.X(_l(hx0, hx1, (k + 0.5) / 3))
        hw, hh = W * 0.14, R.DH * 0.16
        o.append(rect(hx - hw / 2, y - hh, hx + hw / 2, y, s + 10 + k, "#8a6a4a" if not R.night else "#4a3a2a", INK, 4))
        for j in range(4):
            o.append(ink([(hx - hw / 2, y - hh + j * hh / 4 + 10), (hx + hw / 2, y - hh + j * hh / 4 + 10)], 2, s + 20 + k * 4 + j, amp=0.4, color=INK_SOFT, opacity=0.6))
        o.append(blob([(hx - hw / 2 - 14, y - hh), (hx, y - hh - 50), (hx + hw / 2 + 14, y - hh)], s + 30 + k, "#6b5238", 2.0, outline=INK, w=4, sharp=True))
        o.append(_snowcap(R, hx - hw / 2 - 10, hx + hw / 2 + 10, y - hh - 6, s + 40 + k, 18))
        o.append(rect(hx - 14, y - hh * 0.65, hx + 14, y - hh * 0.3, s + 50 + k, "#e8a850", INK, 3))
        # chimney and smoke going straight up (no wind in that cold)
        chx = hx + hw * 0.3
        o.append(rect(chx - 10, y - hh - 60, chx + 10, y - hh - 20, s + 60 + k, "#5a5560", INK, 3))
        for j in range(4):
            ph = (t * 0.3 + j * 0.25 + k * 0.1) % 1.0
            o.append(blob(circle_pts(chx, y - hh - 70 - ph * 110, 10 + 16 * ph, 10), s + 70 + k * 4 + j, "#fffdf6", 1.4, opacity=0.8 * (1 - ph)))
    o.append(_ground(R, 0.62, SNOW if not R.night else "#aeb4bf"))
    # ice fog: a pale band lying on the ground
    o.append('<rect x="0" y="%.1f" width="%d" height="%.1f" fill="#ffffff" opacity="0.35"/>' % (R.Y(0.6), W, R.DH * 0.12))
    # the car, engine running, exhaust freezing in the air
    cx = R.X(0.14 if left else 0.86)
    o.append(R.car(0.14 if left else 0.86, 0.885))
    ex = cx + (-180 if not left else 180)
    for j in range(3):
        ph = (t * 0.6 + j * 0.33) % 1.0
        o.append(blob(circle_pts(ex + (-30 if not left else 30) * ph, R.Y(0.87) - 10 - ph * 30, 8 + 10 * ph, 8), s + 90 + j, "#fffdf6", 1.2, opacity=0.8 * (1 - ph)))
    return "\n".join(o)


# ============================================================ Tokyo
@room("tokyo", "shibuya", "japan")
def tokyo(R, t, left):
    """A narrow street of tall signs and lanterns, snow deep on the road,
    a train stopped at the far end."""
    s, W = R.seed, R.DW
    o = [_sky(R)]
    base = R.Y(0.62)
    r = random.Random(s)
    for side, (x0, x1) in enumerate(((R.X(-0.02), R.X(0.34)), (R.X(0.66), R.X(1.02)))):
        h = R.DH * 0.58
        o.append(rect(x0, base - h, x1, base, s + 2 + side, "#d9dce2" if not R.night else "#2f3542", INK, 4))
        o.append(_windows(R, x0, base - h, x1, base, s + 5 + side, 0.3 if R.night else 0.05, (44, 44)))
        inner = x1 - 30 if side == 0 else x0 + 30
        for k in range(3):
            sy0 = base - h + 40 + k * h * 0.27
            col = ACCENTS[(k + side * 3) % len(ACCENTS)]
            sx0, sx1 = (inner - 44, inner + 24) if side == 0 else (inner - 24, inner + 44)
            o.append(rect(sx0, sy0, sx1, sy0 + h * 0.18, s + 10 + side * 3 + k, col, INK, 3.5))
            o.append(_snowcap(R, sx0, sx1, sy0, s + 20 + side * 3 + k, 8))
        o.append(_snowcap(R, x0, x1, base - h, s + 30 + side, 12))
    # lanterns on a line across the street
    o.append(ink([(R.X(0.3), R.Y(0.2)), (R.X(0.5), R.Y(0.24)), (R.X(0.7), R.Y(0.2))], 3, s + 40, amp=0.5))
    for k, fx in enumerate((0.38, 0.5, 0.62)):
        lx, ly = R.X(fx), R.Y(0.21 + 0.02 * (k == 1))
        o.append(blob(circle_pts(lx, ly + 30, 18, 12, ry=26), s + 50 + k, "#e0563f", 1.2, outline=INK, w=3))
    # the train at the far end, stopped
    tx0, tx1 = R.X(0.34), R.X(0.66)
    o.append(rect(tx0, base - R.DH * 0.2, tx1, base, s + 60, "#e9e4d8" if not R.night else "#4b5262", INK, 4))
    o.append(rect(tx0 + 16, base - R.DH * 0.16, tx1 - 16, base - R.DH * 0.08, s + 61, "#3b4557", INK, 3))
    o.append(rect(tx0, base - R.DH * 0.07, tx1, base - R.DH * 0.04, s + 62, "#4c9a5a", INK, 2.5))
    o.append(_snowcap(R, tx0, tx1, base - R.DH * 0.2, s + 63, 14))
    o.append(_ground(R, 0.62, SNOW if not R.night else "#aeb4bf"))
    o.append(_flakes(R, t, 22, 26))
    return "\n".join(o)


# ============================================================ Tambora
@room("volcano", "tambora", "eruption")
def volcano(R, t, left):
    """A mountain blowing its top: a column of ash going up and spreading
    across the sky, glowing at the vent, ash drifting down."""
    s, W = R.seed, R.DW
    o = [_sky(R, "#8a8080")]
    y = R.Y(0.62)
    vx = R.X(0.72 if left else 0.28)
    top = R.Y(0.3)
    o.append(blob([(vx - W * 0.3, y + 10), (vx - W * 0.16, R.Y(0.5)), (vx - 50, top), (vx + 50, top), (vx + W * 0.16, R.Y(0.5)), (vx + W * 0.3, y + 10)], s + 2, "#5a5560", 2.6, outline=INK, w=5, sharp=True))
    o.append(blob([(vx - W * 0.16, R.Y(0.5)), (vx - 50, top), (vx + 50, top), (vx + W * 0.16, R.Y(0.5)), (vx + W * 0.08, R.Y(0.52)), (vx, R.Y(0.46)), (vx - W * 0.08, R.Y(0.52))], s + 3, "#8a3a2a", 1.6, opacity=0.6))
    o.append(blob([(vx - 60, top), (vx - 30, top - 8), (vx + 30, top - 8), (vx + 60, top)], s + 3, "#e0563f", 1.4, outline=INK, w=3))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.0f" fill="#f0a040" opacity="%.2f"/>' % (vx, top, 90, 0.25 + 0.06 * math.sin(t * 8)))
    # the column, then the spreading cloud
    r = random.Random(s)
    for k in range(9):
        ph = k / 8.0
        cy = top - ph * R.DH * 0.26
        rr = 40 + ph * 30
        o.append(blob(circle_pts(vx, cy, rr, 12, ry=rr * 0.8), s + 10 + k, "#4a4550" if k % 2 else "#6a6570", 2.0, outline=INK, w=3))
    cy = top - R.DH * 0.27
    for k in range(12):
        f = (k + 0.5) / 12
        cx = _l(vx - W * 0.6, vx + W * 0.6, f)
        rr = 50 + 40 * (1 - abs(f - 0.5) * 2)
        o.append(blob(circle_pts(cx, cy - rr * 0.3, rr, 12, ry=rr * 0.7), s + 30 + k, "#4a4550" if k % 2 else "#6a6570", 2.0, outline=INK, w=3))
    for k in range(4):
        o.append(taper((vx + r.uniform(-20, 20), top), (vx + r.uniform(-260, 260), top + r.uniform(60, 220)), 8, 2, s + 50 + k, "#e0563f"))
    o.append(_ground(R, 0.62, "#8a8478"))
    for k in range(24):
        x = R.X(r.random())
        yy = (r.random() * R.DH + t * 30 + k * 29) % R.DH
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#3a3540" opacity="0.7"/>' % (x, yy, 2 + 2 * (k % 3)))
    return "\n".join(o)


# ============================================================ Sydney
@room("harbour", "sydney", "harbor")
def harbour(R, t, left):
    """Blue water, a steel arch bridge across the back, a white sail-roofed
    hall on the point, full sun."""
    s, W = R.seed, R.DW
    o = [_sky(R, "#8fc7ea"), _sun(R, 0.2 if left else 0.8, 0.16)]
    y = R.Y(0.5)
    # the arch bridge
    bx = R.X(0.5)
    aw, ah = W * 0.46, R.DH * 0.22
    o.append(ink([(bx - aw, y), (bx - aw * 0.6, y - ah * 0.8), (bx, y - ah), (bx + aw * 0.6, y - ah * 0.8), (bx + aw, y)], 9, s + 2, amp=0.6, color="#5a5560", sharp=True))
    o.append(ink([(bx - aw * 1.05, y - 20), (bx + aw * 1.05, y - 20)], 7, s + 3, amp=0.5, color="#5a5560", sharp=True))
    for k in range(9):
        f = (k + 0.5) / 9
        x = _l(bx - aw, bx + aw, f)
        top = y - ah * (1 - (2 * f - 1) ** 2) * 0.98
        o.append(ink([(x, top), (x, y - 20)], 3, s + 10 + k, amp=0.4, color="#5a5560"))
    for dx in (-aw - 20, aw + 20):
        o.append(rect(bx + dx - 22, y - 70, bx + dx + 22, y, s + 20 + int(dx), STONE, INK, 3.5))
    # the sails on the point
    px = R.X(0.8 if left else 0.2)
    for k, (dx, h) in enumerate(((-110, 100), (-40, 140), (40, 120), (110, 90))):
        o.append(blob([(px + dx - 60, y), (px + dx - 50, y - h * 0.55), (px + dx - 10, y - h), (px + dx + 40, y - h * 0.5), (px + dx + 60, y)], s + 30 + k, "#fffdf6", 1.2, outline=INK, w=4))
    o.append(rect(px - 150, y, px + 120, y + 14, s + 34, STONE, INK, 3))
    # water and the near quay
    o.append(blob([(-20, y + 14), (W + 20, y + 14), (W + 20, R.Y(0.72)), (-20, R.Y(0.72))], s + 40, "#4a90c0", 2.0))
    for k in range(8):
        wx = R.X((k + 0.5) / 8)
        o.append(ink([(wx - 30, R.Y(0.58 + 0.04 * (k % 3))), (wx + 30, R.Y(0.58 + 0.04 * (k % 3)) - 3)], 3, s + 50 + k, amp=0.8, color="#fffdf6", opacity=0.7))
    o.append(_ground(R, 0.72, "#e9e4d8"))
    return "\n".join(o)


# ============================================================ the board
@room("departures", "cancelled", "flightboard")
def departures(R, t, left):
    """An airport hall with the departure board: every line red."""
    s, W = R.seed, R.DW
    P, fy = R.P, _floor_f(R)
    o = [rect(R.X(0.02), R.Y(0.06), R.X(0.98), R.Y(0.5), s + 1, "#cfd8dc" if not R.night else "#3b4557", INK, 5)]
    bx0, bx1 = _side(R, left, 0.58)
    bx0, bx1 = R.X(bx0), R.X(bx1)
    by0, by1 = R.Y(0.1), R.Y(0.46)
    o.append(rect(bx0, by0, bx1, by1, s + 2, DARK, INK, 5))
    n = 6
    for k in range(n):
        ry = _l(by0 + 24, by1 - 20, k / (n - 1.0))
        o.append(ink([(bx0 + 24, ry), (bx0 + (bx1 - bx0) * 0.42, ry)], 5, s + 10 + k, amp=0.5, color="#e9e4d8", sharp=True))
        o.append(ink([(bx0 + (bx1 - bx0) * 0.48, ry), (bx0 + (bx1 - bx0) * 0.6, ry)], 5, s + 20 + k, amp=0.5, color="#e9e4d8", sharp=True))
        flick = 0.65 + 0.35 * (math.sin(t * 6 + k * 1.3) > -0.4)
        o.append(rect(bx0 + (bx1 - bx0) * 0.66, ry - 10, bx1 - 24, ry + 10, s + 30 + k, RED, INK, 2.5))
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="20" fill="%s" opacity="%.2f"/>' % (bx0 + (bx1 - bx0) * 0.66, ry - 10, (bx1 - 24) - (bx0 + (bx1 - bx0) * 0.66), DARK, 1 - flick))
    R.board = (bx0, by0, bx1, by1)
    o.append(R.floor(fy))
    # a row of seats under the board, empty
    sy = R.Y(fy)
    o.append(ink([(bx0 + 10, sy - 62), (bx1 - 10, sy - 64)], 7, s + 40, amp=0.8, sharp=True))
    for k in range(3):
        cx = _l(bx0 + 50, bx1 - 50, k / 2.0)
        o.append(rect(cx - 36, sy - 118, cx + 36, sy - 62, s + 41 + k, "#3b4557", INK, 4))
        o.append(rect(cx - 40, sy - 68, cx + 40, sy - 48, s + 45 + k, "#3b4557", INK, 4))
    o.append(ink([(bx0 + 30, sy - 48), (bx0 + 30, sy)], 6, s + 50, sharp=True))
    o.append(ink([(bx1 - 30, sy - 48), (bx1 - 30, sy)], 6, s + 51, sharp=True))
    return "\n".join(o)
