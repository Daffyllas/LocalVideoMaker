# -*- coding: utf-8 -*-
"""Diagrams, charts, social cards and icons in the Inkline look.

Registries, filled by decorator:
  DIAGRAMS[kind](D, t, label, rng) -> svg   a whole picture; t is 0..1 through the beat
  ICONS[name](x, y, s, seed) -> svg         centred at (x, y), fitting a box 2s wide and 2s tall
  CHARTS[kind](D, t, items, title) -> svg   items are (label, value) pairs
  SOCIAL[kind](D, t, s, close) -> svg       s has a/b/c strings; close = a close-up shot

D is a Canvas: D.DW, D.DH, D.seed, D.night, plus D.X(f)/D.Y(f) for fractions.
Text goes through inkline.text (drawn by the rasteriser on top), everything
else is the same ink/blob/rect/taper primitives the rooms use.
"""
import math
import random
from inkline import (ink, blob, rect, circle_pts, taper, text, label, INK, INK_SOFT, PAPER, PAPER_LIGHT, SHADOW, RED, ACCENTS, ease, overshoot)

DIAGRAMS, ICONS, CHARTS, SOCIAL = {}, {}, {}, {}
YELLOW, GREEN, BLUE, PINK, PURPLE = "#f0c95c", "#4c9a5a", "#5b8db8", "#e8a3b5", "#8a5fb0"


class Canvas:
    def __init__(self, DW, DH, seed, night=False):
        self.DW, self.DH, self.seed, self.night = DW, DH, seed, night
        self.P = DH > DW

    def X(self, f):
        return self.DW * f

    def Y(self, f):
        return self.DH * f


def diagram(*names):
    def deco(fn):
        for n in names:
            DIAGRAMS[n] = fn
        return fn
    return deco


def icon(*names):
    def deco(fn):
        for n in names:
            ICONS[n] = fn
        return fn
    return deco


def chart(*names):
    def deco(fn):
        for n in names:
            CHARTS[n] = fn
        return fn
    return deco


def social(*names):
    def deco(fn):
        for n in names:
            SOCIAL[n] = fn
        return fn
    return deco


def _num(v):
    try:
        f = float(v)
        return str(int(f)) if abs(f - round(f)) < 1e-6 else ("%.1f" % f)
    except (TypeError, ValueError):
        return str(v)


def draw_on(t, at, over=0.5):
    """0..1 progress of something that starts drawing itself at `at`."""
    return ease(min(1.0, max(0.0, (t - at) / over)))


# ============================================================== core diagrams
@diagram("brain")
def d_brain(D, t, lab, rng):
    cx, cy = D.X(0.42 if not D.P else 0.5), D.Y(0.46 if not D.P else 0.4)
    U = min(D.DW, D.DH)
    R = U * 0.28
    s = D.seed
    o = [blob(circle_pts(cx, cy, R * 1.1, 24, ry=R * 0.84), s, PINK, 3.0, outline=INK, w=6)]
    o.append(blob(circle_pts(cx - R * 0.72, cy + R * 0.66, R * 0.32, 14, ry=R * 0.24), s + 1, PINK, 1.6, outline=INK, w=5))
    o.append(ink([(cx, cy - R * 0.8), (cx + R * 0.05, cy - R * 0.2), (cx + R * 0.16, cy + R * 0.7)], 5, s + 2, amp=1.2))
    for row in range(4):
        yy = cy - R * 0.52 + row * R * 0.35
        span = R * 0.92 * math.sqrt(max(0.08, 1 - ((yy - cy) / (R * 0.84)) ** 2))
        xx = cx - span
        while xx < cx + span - R * 0.26:
            o.append(ink([(xx, yy), (xx + R * 0.13, yy - R * 0.13), (xx + R * 0.26, yy)], 4, s + 10 + row + int(xx), amp=0.7))
            xx += R * 0.28
    # sparks: the thinking, which fades as the beat goes on
    alive = max(0.0, 1.0 - t)
    for i in range(14):
        if i / 14.0 > alive:
            continue
        ang = i * 0.85 + t * 6
        px, py = cx + math.cos(ang) * R * 0.72, cy + math.sin(ang * 1.4) * R * 0.5
        rad = U * 0.006 + U * 0.008 * abs(math.sin(t * 9 + i))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (px, py, rad, BLUE))
    o.append(label(D.X(0.78) if not D.P else cx, cy - R * 0.5 if not D.P else cy + R * 1.4, (lab or "YOUR BRAIN").upper(), int(U * 0.075), s + 30, draw=draw_on(t, 0.1)))
    return "\n".join(o)


@diagram("clockface")
def d_clock(D, t, lab, rng):
    cx, cy = D.X(0.5), D.Y(0.46)
    U = min(D.DW, D.DH)
    R = U * 0.3
    s = D.seed
    o = [blob(circle_pts(cx, cy, R, 28), s, PAPER_LIGHT, 2.4, outline=INK, w=6)]
    for k in range(12):
        aa = math.radians(k * 30)
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx + math.cos(aa) * R * 0.82, cy + math.sin(aa) * R * 0.82, U * 0.008, INK))
    ang = math.radians(-90 + t * 360 * 3)
    o.append(taper((cx, cy), (cx + math.cos(ang) * R * 0.55, cy + math.sin(ang) * R * 0.55), U * 0.014, U * 0.006, s + 1))
    ang2 = math.radians((-90 + t * 360 * 3) * 12)
    o.append(taper((cx, cy), (cx + math.cos(ang2) * R * 0.78, cy + math.sin(ang2) * R * 0.78), U * 0.01, U * 0.004, s + 2, RED))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, cy, U * 0.012, INK))
    if lab:
        o.append(label(cx, cy + R * 1.35, lab.upper(), int(U * 0.07), s + 3))
    return "\n".join(o)


@diagram("meter")
def d_meter(D, t, lab, rng):
    U = min(D.DW, D.DH)
    x0, x1 = D.X(0.15), D.X(0.85)
    y = D.Y(0.5)
    h = U * 0.05
    s = D.seed
    a, b_ = rng if rng else (100.0, 5.0)
    val = a + (b_ - a) * t
    frac = max(0.0, min(1.0, val / 100.0))
    if rng:
        col = GREEN if val <= 60 else (YELLOW if val <= 110 else RED)
    else:
        col = GREEN if frac > 0.6 else (YELLOW if frac > 0.3 else RED)
    o = [rect(x0, y - h, x1, y + h, s, "#3b3a44", INK, 5, 1.2)]
    if frac > 0.001:
        o.append(rect(x0 + h * 0.2, y - h * 0.7, x0 + (x1 - x0) * frac, y + h * 0.7, s + 1, col, None, 0, 1.0))
    o.append(text(x0, y - h - U * 0.05, (lab or "WILLPOWER").upper(), int(U * 0.08), INK, "start"))
    pct = "%.0f%%" % val if abs(val - round(val)) < 0.05 else "%.1f%%" % val
    o.append(text(x1, y - h - U * 0.05, pct, int(U * 0.07), RED, "end"))
    return "\n".join(o)


# ============================================================== charts
def _chart_frame(D, title):
    U = min(D.DW, D.DH)
    o = []
    if title:
        o.append(label(D.X(0.5), D.Y(0.14), title, int(U * 0.075), D.seed + 40))
    return o


@chart("bars")
def c_bars(D, t, items, title):
    U = min(D.DW, D.DH)
    o = _chart_frame(D, title)
    n = max(1, len(items))
    mx = max([abs(float(v)) for _, v in items] + [1.0])
    x0, x1 = D.X(0.14), D.X(0.86)
    base = D.Y(0.78)
    top = D.Y(0.24)
    slot = (x1 - x0) / n
    o.append(ink([(x0, base), (x1, base)], 5, D.seed + 1, sharp=True))
    for i, (lab, v) in enumerate(items):
        k = draw_on(t, 0.15 + i * 0.12, 0.45)
        bx = x0 + slot * (i + 0.5)
        w = slot * 0.55
        hgt = (base - top) * (abs(float(v)) / mx) * k
        if hgt > 2:
            o.append(rect(bx - w / 2, base - hgt, bx + w / 2, base, D.seed + 5 + i, ACCENTS[i % len(ACCENTS)], INK, 5, 1.4))
        o.append(text(bx, base + U * 0.06, str(lab), int(U * 0.045), INK))
        if k >= 1:
            o.append(text(bx, base - hgt - U * 0.02, _num(v), int(U * 0.05), INK_SOFT))
    return "\n".join(o)


@chart("pie")
def c_pie(D, t, items, title):
    U = min(D.DW, D.DH)
    o = _chart_frame(D, title)
    cx, cy, R = D.X(0.35 if not D.P else 0.5), D.Y(0.52), U * 0.26
    tot = sum(abs(float(v)) for _, v in items) or 1.0
    ang = -math.pi / 2
    k = draw_on(t, 0.1, 0.9)
    for i, (lab, v) in enumerate(items):
        sweep = 2 * math.pi * abs(float(v)) / tot * k
        pts = [(cx, cy)] + [(cx + math.cos(ang + sweep * j / 24) * R, cy + math.sin(ang + sweep * j / 24) * R) for j in range(25)]
        o.append(blob(pts, D.seed + i, ACCENTS[i % len(ACCENTS)], 1.2, outline=INK, w=5))
        lx = D.X(0.68) if not D.P else D.X(0.2)
        ly = D.Y(0.32) + i * U * 0.075 if not D.P else D.Y(0.8) + i * U * 0.07
        o.append(rect(lx, ly - U * 0.02, lx + U * 0.04, ly + U * 0.02, D.seed + 20 + i, ACCENTS[i % len(ACCENTS)], INK, 3, 0.8))
        o.append(text(lx + U * 0.06, ly + U * 0.015, "%s  %d%%" % (lab, round(100 * abs(float(v)) / tot)), int(U * 0.045), INK, "start"))
        ang += sweep
    return "\n".join(o)


@chart("line")
def c_line(D, t, items, title):
    U = min(D.DW, D.DH)
    o = _chart_frame(D, title)
    x0, x1, base, top = D.X(0.14), D.X(0.86), D.Y(0.78), D.Y(0.26)
    o.append(ink([(x0, base), (x1, base)], 5, D.seed + 1, sharp=True))
    o.append(ink([(x0, base), (x0, top)], 5, D.seed + 2, sharp=True))
    vals = [float(v) for _, v in items] or [0.0]
    lo, hi = min(vals), max(vals)
    pad = (hi - lo) * 0.3 or 1.0
    lo, hi = lo - pad, hi + pad
    n = len(vals)
    pts = [(x0 + (x1 - x0) * (i + 0.5) / n, base - (base - top) * (v - lo) / (hi - lo)) for i, v in enumerate(vals)]
    k = draw_on(t, 0.1, 1.0)
    L = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1)) or 1
    o.append(ink(pts, 6, D.seed + 3, amp=1.0, color=RED, dash="%.0f %.0f" % (L * k, 99999)))
    for i, (lab, v) in enumerate(items):
        if k * L >= sum(math.hypot(pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]) for j in range(i)):
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="3"/>' % (pts[i][0], pts[i][1], U * 0.012, PAPER_LIGHT, INK))
        o.append(text(pts[i][0], base + U * 0.06, str(lab), int(U * 0.045), INK))
    return "\n".join(o)


@chart("scale")
def c_scale(D, t, items, title):
    U = min(D.DW, D.DH)
    o = _chart_frame(D, title)
    cx, cy = D.X(0.5), D.Y(0.5)
    a = abs(float(items[0][1])) if items else 1.0
    b = abs(float(items[1][1])) if len(items) > 1 else 1.0
    tilt = (b - a) / max(a + b, 1e-6) * 12 * draw_on(t, 0.2, 0.8)
    arm = U * 0.32
    ang = math.radians(tilt)
    lx, ly = cx - math.cos(ang) * arm, cy - math.sin(ang) * arm
    rx, ry = cx + math.cos(ang) * arm, cy + math.sin(ang) * arm
    o.append(ink([(cx, cy), (cx, D.Y(0.8))], 7, D.seed + 1, sharp=True))
    o.append(ink([(cx - U * 0.1, D.Y(0.8)), (cx + U * 0.1, D.Y(0.8))], 7, D.seed + 2, sharp=True))
    o.append(ink([(lx, ly), (rx, ry)], 6, D.seed + 3, sharp=True))
    for (px, py), (lab, v), col in zip(((lx, ly), (rx, ry)), items[:2], (ACCENTS[0], ACCENTS[1])):
        o.append(ink([(px, py), (px - U * 0.07, py + U * 0.1)], 3, D.seed + 4, sharp=True))
        o.append(ink([(px, py), (px + U * 0.07, py + U * 0.1)], 3, D.seed + 5, sharp=True))
        o.append(blob([(px - U * 0.09, py + U * 0.1), (px + U * 0.09, py + U * 0.1), (px + U * 0.07, py + U * 0.14), (px - U * 0.07, py + U * 0.14)], D.seed + 6, col, 1.2, outline=INK, w=4, sharp=True))
        o.append(text(px, py + U * 0.21, "%s  %s" % (lab, v), int(U * 0.045), INK))
    return "\n".join(o)


@chart("stat")
def c_stat(D, t, items, title):
    U = min(D.DW, D.DH)
    o = _chart_frame(D, title)
    n = max(1, len(items))
    for i, (lab, v) in enumerate(items):
        cx = D.X((i + 0.5) / n) if not D.P else D.X(0.5)
        cy = D.Y(0.5) if not D.P else D.Y(0.3 + 0.2 * i)
        k = overshoot(draw_on(t, 0.15 + i * 0.2, 0.4))
        if k <= 0:
            continue
        o.append(text(cx, cy, _num(v), int(U * 0.16 * k), RED))
        o.append(text(cx, cy + U * 0.08, str(lab), int(U * 0.05), INK))
    return "\n".join(o)


@chart("steps")
def c_steps(D, t, items, title):
    U = min(D.DW, D.DH)
    o = _chart_frame(D, title)
    n = max(1, len(items))
    for i, (lab, v) in enumerate(items):
        k = draw_on(t, 0.1 + i * 0.25, 0.3)
        if k <= 0:
            continue
        y = D.Y(0.28) + i * U * 0.11
        x = D.X(0.2)
        o.append(blob(circle_pts(x, y, U * 0.035, 14), D.seed + i, ACCENTS[i % len(ACCENTS)], 1.0, outline=INK, w=4))
        o.append(text(x, y + U * 0.013, str(i + 1), int(U * 0.04), PAPER_LIGHT))
        o.append(text(x + U * 0.07, y + U * 0.015, str(lab) + ("  " + str(v) if str(v) not in ("", "0", "0.0", "None") else ""), int(U * 0.05), INK, "start", opacity=k))
        if i < n - 1:
            o.append(ink([(x, y + U * 0.04), (x, y + U * 0.075)], 3, D.seed + 20 + i, amp=0.5, color=INK_SOFT))
    return "\n".join(o)


# ============================================================== social cards
def _slide(t):
    return overshoot(min(1.0, t / 0.35), 1.2)


@social("notification")
def s_notification(D, t, s, close):
    U = min(D.DW, D.DH)
    w = D.DW * (0.6 if not D.P else 0.86)
    h = U * 0.14
    x0 = (D.DW - w) / 2
    top = D.Y(0.08) if not close else D.Y(0.7)
    k = _slide(t)
    y0 = (-h + (top + h) * k) if not close else (D.DH + (top - D.DH) * k)
    o = [rect(x0 + 6, y0 + 8, x0 + w + 6, y0 + h + 8, D.seed + 1, SHADOW, None, 0),
         rect(x0, y0, x0 + w, y0 + h, D.seed, "#fffdf6", INK, 4.5)]
    ic = h * 0.56
    o.append(rect(x0 + h * 0.22, y0 + (h - ic) / 2, x0 + h * 0.22 + ic, y0 + (h - ic) / 2 + ic, D.seed + 2, YELLOW, INK, 3.5, 0.8))
    tx = x0 + h * 0.22 + ic + h * 0.24
    o.append(text(tx, y0 + h * 0.42, str(s.get("a") or ""), int(h * 0.3), INK, "start"))
    o.append(text(tx, y0 + h * 0.8, str(s.get("b") or ""), int(h * 0.27), INK_SOFT, "start"))
    return "\n".join(o)


@social("message")
def s_message(D, t, s, close):
    U = min(D.DW, D.DH)
    w = D.DW * (0.5 if not D.P else 0.8)
    x0 = D.X(0.08) if not D.P else D.X(0.1)
    y0 = D.Y(0.12) if not close else D.Y(0.66)
    k = _slide(t)
    h = U * 0.16
    o = [text(x0 + 10, y0 - 8, str(s.get("a") or ""), int(U * 0.04), INK_SOFT, "start")]
    o.append('<g transform="translate(%.1f %.1f) scale(%.3f) translate(%.1f %.1f)">' % (x0, y0 + h / 2, k, -x0, -y0 - h / 2))
    pts = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0 + 30, y0 + h), (x0 + 10, y0 + h + 18), (x0 + 14, y0 + h), (x0, y0 + h)]
    o.append(blob([(px + 5, py + 7) for px, py in pts], D.seed + 1, SHADOW, 1.2, sharp=True))
    o.append(blob(pts, D.seed, "#e6f0d9", 1.2, outline=INK, w=4, sharp=True))
    o.append("</g>")
    o.append(text(x0 + 24, y0 + h * 0.6, str(s.get("b") or ""), int(U * 0.05), INK, "start", opacity=k))
    return "\n".join(o)


@social("comment")
def s_comment(D, t, s, close):
    U = min(D.DW, D.DH)
    w = D.DW * (0.56 if not D.P else 0.84)
    x0 = (D.DW - w) / 2
    h = U * 0.17
    y0 = D.Y(0.1) if not close else D.Y(0.68)
    k = _slide(t)
    o = ['<g transform="translate(%.1f %.1f) scale(%.3f) translate(%.1f %.1f)">' % (x0 + w / 2, y0 + h / 2, k, -x0 - w / 2, -y0 - h / 2)]
    o.append(rect(x0 + 6, y0 + 8, x0 + w + 6, y0 + h + 8, D.seed + 1, SHADOW, None, 0))
    o.append(rect(x0, y0, x0 + w, y0 + h, D.seed, "#fffdf6", INK, 4.5))
    o.append(blob(circle_pts(x0 + h * 0.4, y0 + h * 0.4, h * 0.22, 14), D.seed + 2, ACCENTS[2], 0.8, outline=INK, w=3))
    o.append("</g>")
    o.append(text(x0 + h * 0.75, y0 + h * 0.42, str(s.get("a") or ""), int(h * 0.26), INK, "start", opacity=k))
    o.append(text(x0 + h * 0.75, y0 + h * 0.78, str(s.get("b") or ""), int(h * 0.24), INK_SOFT, "start", opacity=k))
    if s.get("c"):
        o.append(text(x0 + w - h * 0.3, y0 + h * 0.78, "♥ " + str(s.get("c")), int(h * 0.22), RED, "end", opacity=k))
    return "\n".join(o)


@social("counter")
def s_counter(D, t, s, close):
    U = min(D.DW, D.DH)
    cx = D.X(0.78) if not D.P else D.X(0.5)
    cy = D.Y(0.22) if not close else D.Y(0.7)
    k = overshoot(draw_on(t, 0.05, 0.4))
    w, h = U * 0.34, U * 0.2
    o = ['<g transform="translate(%.1f %.1f) scale(%.3f) translate(%.1f %.1f)">' % (cx, cy, k, -cx, -cy)]
    o.append(rect(cx - w / 2 + 6, cy - h / 2 + 8, cx + w / 2 + 6, cy + h / 2 + 8, D.seed + 1, SHADOW, None, 0))
    o.append(rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, D.seed, "#fffdf6", INK, 4.5))
    o.append("</g>")
    o.append(text(cx, cy - h * 0.15, str(s.get("a") or ""), int(h * 0.22), INK_SOFT, opacity=k))
    o.append(text(cx, cy + h * 0.32, str(s.get("b") or ""), int(h * 0.5), RED, opacity=k))
    if s.get("c"):
        o.append(text(cx, cy + h * 0.48 + 4, str(s.get("c")), int(h * 0.16), INK_SOFT, opacity=k))
    return "\n".join(o)


# the rest of the icons and the domain diagrams live in their own files
try:
    import inkline_icons  # noqa: F401
except ImportError:
    pass
try:
    import inkline_diagrams  # noqa: F401
except ImportError:
    pass
