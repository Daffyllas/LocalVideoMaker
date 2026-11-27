# -*- coding: utf-8 -*-
"""The Inkline icon set: small pictures popped into a shot.

Every icon is `fn(x, y, s, seed) -> svg`, centred on (x, y) and fitting a
box 2s wide and 2s tall. The look: one confident ink outline with a little
hand wobble, one flat fill, nothing that would not read at 150 px.
"""
import math
from inkline import ink, blob, rect, circle_pts, taper, INK, INK_SOFT, PAPER_LIGHT, RED, ACCENTS
from inkline_art import icon, YELLOW, GREEN, BLUE, PINK, PURPLE

BROWN, GOLD, STEEL, DARK, TAN = "#c9a978", "#c9a227", "#c9c2b2", "#3b3a44", "#e9e4d8"


def _P(x, y, s, pts):
    """Unit-box points (-1..1) to the icon's box."""
    return [(x + px * s, y + py * s) for px, py in pts]


def _dot(x, y, r, color=INK):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, r, color)


# ============================================================== batch 1
@icon("airflow")
def i_airflow(x, y, s, seed):
    o = []
    for k, (yy, ln) in enumerate(((-0.5, 0.9), (0.0, 1.3), (0.5, 0.8))):
        x0 = x - ln * s * 0.6
        pts = [(x0, y + yy * s), (x0 + ln * s * 0.45, y + (yy - 0.12) * s), (x0 + ln * s * 0.9, y + (yy + 0.1) * s), (x0 + ln * s * 1.2, y + (yy - 0.04) * s)]
        o.append(ink(pts, s * 0.08, seed + k, amp=s * 0.01, color=BLUE))
        ex, ey = pts[-1]
        o.append(blob(circle_pts(ex + s * 0.06, ey - s * 0.13, s * 0.14, 12), seed + 5 + k, BLUE, s * 0.01))
        o.append(blob(circle_pts(ex + s * 0.06, ey - s * 0.13, s * 0.06, 10), seed + 9 + k, PAPER_LIGHT, s * 0.005))
    return "\n".join(o)


@icon("axe")
def i_axe(x, y, s, seed):
    d, n = (0.574, -0.819), (0.819, 0.574)
    R = lambda u, v: (x + (u * d[0] + v * n[0]) * s, y + (u * d[1] + v * n[1]) * s)
    o = [ink([R(-1.15, -0.1), R(0.45, -0.1)], s * 0.22, seed, amp=s * 0.01, sharp=True),
         ink([R(-1.13, -0.1), R(0.43, -0.1)], s * 0.1, seed, amp=s * 0.005, color=BROWN, sharp=True)]
    head = [R(0.0, -0.22), R(0.5, -0.22), R(0.52, -0.05), R(0.7, 0.2), R(0.8, 0.5), R(0.25, 0.6), R(-0.3, 0.5), R(-0.2, 0.2), R(-0.02, -0.05)]
    o.append(blob(head, seed + 1, STEEL, s * 0.01, outline=INK, w=s * 0.075, sharp=True))
    o.append(ink([R(0.65, 0.42), R(0.25, 0.5), R(-0.15, 0.42)], s * 0.05, seed + 2, amp=s * 0.006, color=PAPER_LIGHT))
    return "\n".join(o)


@icon("bang")
def i_bang(x, y, s, seed):
    o = [blob(_P(x, y, s, [(0, -0.95), (0.85, -0.5), (0.85, 0.5), (0, 0.95), (-0.85, 0.5), (-0.85, -0.5)]), seed, YELLOW, s * 0.012, outline=INK, w=s * 0.08, sharp=True)]
    o.append(blob(_P(x, y, s, [(-0.16, -0.6), (0.16, -0.6), (0.09, 0.22), (-0.09, 0.22)]), seed + 1, INK, s * 0.008, sharp=True))
    o.append(_dot(x, y + s * 0.5, s * 0.14))
    return "\n".join(o)


@icon("barbell")
def i_barbell(x, y, s, seed):
    o = [ink([(x - s * 0.95, y), (x + s * 0.95, y)], s * 0.1, seed, amp=s * 0.008, sharp=True)]
    for sd in (-1, 1):
        o.append(rect(x + sd * s * 0.72 - s * 0.1, y - s * 0.55, x + sd * s * 0.72 + s * 0.1, y + s * 0.55, seed + 1, DARK, INK, s * 0.07, s * 0.01))
        o.append(rect(x + sd * s * 0.5 - s * 0.08, y - s * 0.4, x + sd * s * 0.5 + s * 0.08, y + s * 0.4, seed + 2, DARK, INK, s * 0.07, s * 0.01))
    return "\n".join(o)


@icon("battery")
def i_battery(x, y, s, seed):
    o = [rect(x - s * 0.85, y - s * 0.45, x + s * 0.65, y + s * 0.45, seed, PAPER_LIGHT, INK, s * 0.08, s * 0.012),
         rect(x + s * 0.65, y - s * 0.2, x + s * 0.85, y + s * 0.2, seed + 1, INK, INK, s * 0.05, s * 0.01),
         rect(x - s * 0.74, y - s * 0.32, x - s * 0.45, y + s * 0.32, seed + 2, RED, None, 0, s * 0.01)]
    return "\n".join(o)


@icon("bell")
def i_bell(x, y, s, seed):
    body = _P(x, y, s, [(-0.05, -0.85), (0.05, -0.85), (0.4, -0.65), (0.5, -0.2), (0.55, 0.3), (0.85, 0.55), (-0.85, 0.55), (-0.55, 0.3), (-0.5, -0.2), (-0.4, -0.65)])
    o = [blob(body, seed, YELLOW, s * 0.012, outline=INK, w=s * 0.08)]
    o.append(blob(circle_pts(x, y + s * 0.72, s * 0.2, 12, ry=s * 0.15), seed + 1, INK, s * 0.01))
    return "\n".join(o)


@icon("bicep")
def i_bicep(x, y, s, seed):
    arm = _P(x, y, s, [(-0.8, -0.5), (-0.3, -0.5), (-0.3, 0.05), (-0.05, -0.35), (0.3, -0.55), (0.65, -0.35), (0.9, 0.1), (0.9, 0.7), (0.6, 0.85), (-0.5, 0.85), (-0.85, 0.6)])
    o = [blob(arm, seed, PINK, s * 0.015, outline=INK, w=s * 0.08)]
    o.append(blob(circle_pts(x - s * 0.55, y - s * 0.62, s * 0.3, 14, ry=s * 0.27), seed + 1, PINK, s * 0.01, outline=INK, w=s * 0.075))
    o.append(ink(_P(x, y, s, [(-0.75, -0.55), (-0.5, -0.5), (-0.35, -0.62)]), s * 0.05, seed + 2, amp=s * 0.006))
    o.append(ink(_P(x, y, s, [(-0.05, 0.1), (0.3, -0.15), (0.6, 0.0)]), s * 0.055, seed + 3, amp=s * 0.008))
    return "\n".join(o)


@icon("book")
def i_book(x, y, s, seed):
    o = [rect(x - s * 0.7, y - s * 0.85, x + s * 0.7, y + s * 0.75, seed, BLUE, INK, s * 0.08, s * 0.012),
         rect(x - s * 0.7, y - s * 0.85, x - s * 0.45, y + s * 0.75, seed + 1, DARK, INK, s * 0.06, s * 0.01),
         ink([(x - s * 0.55, y + s * 0.75), (x - s * 0.55, y + s * 0.92), (x + s * 0.7, y + s * 0.92)], s * 0.07, seed + 2, amp=s * 0.008, sharp=True)]
    o.append(blob(_P(x, y, s, [(0.0, -0.45), (0.25, -0.45), (0.25, -0.05), (0.125, -0.15), (0.0, -0.05)]), seed + 3, YELLOW, s * 0.01, sharp=True))
    return "\n".join(o)


@icon("brainicon")
def i_brain(x, y, s, seed):
    pts = _P(x, y, s, [(-0.9, 0.05), (-0.75, -0.55), (-0.3, -0.85), (0.2, -0.75), (0.65, -0.65), (0.92, -0.2), (0.75, 0.35), (0.25, 0.6), (-0.4, 0.5), (-0.85, 0.4)])
    o = [blob(pts, seed, PINK, s * 0.02, outline=INK, w=s * 0.08)]
    o.append(ink(_P(x, y, s, [(0.0, -0.75), (-0.08, -0.2), (0.05, 0.25), (0.0, 0.55)]), s * 0.065, seed + 1, amp=s * 0.01))
    o.append(ink(_P(x, y, s, [(-0.7, -0.15), (-0.45, -0.35), (-0.25, -0.15)]), s * 0.055, seed + 2, amp=s * 0.008))
    o.append(ink(_P(x, y, s, [(0.25, -0.35), (0.45, -0.5), (0.65, -0.3)]), s * 0.055, seed + 3, amp=s * 0.008))
    o.append(ink(_P(x, y, s, [(-0.6, 0.2), (-0.4, 0.05), (-0.2, 0.25)]), s * 0.055, seed + 4, amp=s * 0.008))
    o.append(ink(_P(x, y, s, [(0.3, 0.1), (0.5, -0.05), (0.7, 0.15)]), s * 0.055, seed + 5, amp=s * 0.008))
    return "\n".join(o)


@icon("bread")
def i_bread(x, y, s, seed):
    loaf = _P(x, y, s, [(-0.9, 0.3), (-0.85, -0.2), (-0.5, -0.5), (0.5, -0.5), (0.85, -0.2), (0.9, 0.3), (0.7, 0.55), (-0.7, 0.55)])
    o = [blob(loaf, seed, BROWN, s * 0.015, outline=INK, w=s * 0.08)]
    for k in range(3):
        xx = x - s * 0.4 + k * s * 0.4
        o.append(ink([(xx - s * 0.12, y - s * 0.3), (xx + s * 0.12, y - s * 0.02)], s * 0.06, seed + 1 + k, amp=s * 0.008))
    return "\n".join(o)


@icon("bulb")
def i_bulb(x, y, s, seed):
    o = [blob(circle_pts(x, y - s * 0.25, s * 0.6, 20), seed, YELLOW, s * 0.015, outline=INK, w=s * 0.08)]
    o.append(rect(x - s * 0.25, y + s * 0.25, x + s * 0.25, y + s * 0.65, seed + 1, YELLOW, INK, s * 0.07, s * 0.01))
    o.append(rect(x - s * 0.25, y + s * 0.65, x + s * 0.25, y + s * 0.85, seed + 2, STEEL, INK, s * 0.07, s * 0.01))
    o.append(ink([(x - s * 0.2, y + s * 0.45), (x + s * 0.2, y + s * 0.45)], s * 0.05, seed + 3, amp=s * 0.005, sharp=True))
    for k, a in enumerate((-2.6, -1.57, -0.55)):
        o.append(ink([(x + math.cos(a) * s * 0.75, y - s * 0.25 + math.sin(a) * s * 0.75), (x + math.cos(a) * s * 0.95, y - s * 0.25 + math.sin(a) * s * 0.95)], s * 0.06, seed + 4 + k, amp=s * 0.006))
    return "\n".join(o)


@icon("burger")
def i_burger(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.9, -0.2), (-0.7, -0.7), (0.0, -0.9), (0.7, -0.7), (0.9, -0.2)]), seed, BROWN, s * 0.015, outline=INK, w=s * 0.08),
         blob(_P(x, y, s, [(-0.95, -0.2), (0.95, -0.2), (0.85, 0.05), (0.5, -0.05), (0.15, 0.1), (-0.3, -0.05), (-0.75, 0.08)]), seed + 1, GREEN, s * 0.012, outline=INK, w=s * 0.07),
         rect(x - s * 0.85, y - s * 0.02, x + s * 0.85, y + s * 0.3, seed + 2, "#7a4a32", INK, s * 0.07, s * 0.012),
         rect(x - s * 0.9, y + s * 0.3, x + s * 0.9, y + s * 0.5, seed + 3, YELLOW, INK, s * 0.07, s * 0.01),
         blob(_P(x, y, s, [(-0.9, 0.5), (0.9, 0.5), (0.85, 0.8), (-0.85, 0.8)]), seed + 4, BROWN, s * 0.012, outline=INK, w=s * 0.07)]
    return "\n".join(o)


@icon("car")
def i_car(x, y, s, seed):
    body = _P(x, y, s, [(-0.95, 0.35), (-0.95, -0.05), (-0.6, -0.15), (-0.35, -0.6), (0.35, -0.6), (0.65, -0.15), (0.95, -0.05), (0.95, 0.35)])
    o = [blob(body, seed, RED, s * 0.012, outline=INK, w=s * 0.08, sharp=True)]
    o.append(blob(_P(x, y, s, [(-0.3, -0.5), (0.3, -0.5), (0.5, -0.15), (-0.5, -0.15)]), seed + 1, "#cfe6f2", s * 0.01, outline=INK, w=s * 0.06, sharp=True))
    for sd in (-1, 1):
        o.append(blob(circle_pts(x + sd * s * 0.55, y + s * 0.42, s * 0.28, 14), seed + 2 + sd, INK, s * 0.01))
        o.append(blob(circle_pts(x + sd * s * 0.55, y + s * 0.42, s * 0.11, 10), seed + 4 + sd, STEEL, s * 0.005))
    return "\n".join(o)


@icon("cat")
def i_cat(x, y, s, seed):
    head = _P(x, y, s, [(-0.85, -0.85), (-0.35, -0.5), (0.35, -0.5), (0.85, -0.85), (0.9, 0.05), (0.6, 0.55), (0.0, 0.75), (-0.6, 0.55), (-0.9, 0.05)])
    o = [blob(head, seed, DARK, s * 0.015, outline=INK, w=s * 0.08)]
    for sd in (-1, 1):
        o.append(blob(circle_pts(x + sd * s * 0.35, y - s * 0.05, s * 0.14, 10, ry=s * 0.18), seed + 2, YELLOW, s * 0.005))
        o.append(blob(circle_pts(x + sd * s * 0.35, y - s * 0.05, s * 0.04, 8, ry=s * 0.13), seed + 3, INK, s * 0.003))
        o.append(ink([(x + sd * s * 0.4, y + s * 0.32), (x + sd * s * 0.95, y + s * 0.22)], s * 0.045, seed + 4 + sd, amp=s * 0.005, color=PAPER_LIGHT))
        o.append(ink([(x + sd * s * 0.4, y + s * 0.42), (x + sd * s * 0.9, y + s * 0.5)], s * 0.045, seed + 6 + sd, amp=s * 0.005, color=PAPER_LIGHT))
    o.append(blob(_P(x, y, s, [(-0.1, 0.25), (0.1, 0.25), (0.0, 0.36)]), seed + 8, PINK, s * 0.003))
    return "\n".join(o)


@icon("chalice")
def i_chalice(x, y, s, seed):
    cup = _P(x, y, s, [(-0.8, -0.85), (0.8, -0.85), (0.7, -0.35), (0.35, -0.05), (0.0, 0.0), (-0.35, -0.05), (-0.7, -0.35)])
    o = [blob(cup, seed, GOLD, s * 0.012, outline=INK, w=s * 0.08)]
    o.append(ink([(x, y), (x, y + s * 0.6)], s * 0.14, seed + 1, amp=s * 0.005, sharp=True))
    o.append(ink([(x, y), (x, y + s * 0.6)], s * 0.06, seed + 1, amp=s * 0.005, sharp=True, color=GOLD))
    o.append(blob(_P(x, y, s, [(-0.55, 0.85), (-0.45, 0.6), (0.45, 0.6), (0.55, 0.85)]), seed + 2, GOLD, s * 0.01, outline=INK, w=s * 0.07, sharp=True))
    o.append(ink([(x - s * 0.55, y - s * 0.7), (x + s * 0.55, y - s * 0.7)], s * 0.05, seed + 3, amp=s * 0.005, color=RED))
    return "\n".join(o)


@icon("clock")
def i_clock(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.9, 24), seed, PAPER_LIGHT, s * 0.015, outline=INK, w=s * 0.08)]
    for k in range(4):
        a = math.radians(k * 90)
        o.append(_dot(x + math.cos(a) * s * 0.72, y + math.sin(a) * s * 0.72, s * 0.06))
    o.append(taper((x, y), (x, y - s * 0.55), s * 0.11, s * 0.05, seed + 1))
    o.append(taper((x, y), (x + s * 0.4, y + s * 0.25), s * 0.11, s * 0.05, seed + 2, RED))
    o.append(_dot(x, y, s * 0.08))
    return "\n".join(o)


# ============================================================== batch 2
@icon("coin")
def i_coin(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.9, 24), seed, GOLD, s * 0.015, outline=INK, w=s * 0.08),
         ink(circle_pts(x, y, s * 0.68, 20), s * 0.05, seed + 1, closed=True, amp=s * 0.01, color=INK_SOFT)]
    o.append(ink(_P(x, y, s, [(0.25, -0.35), (-0.2, -0.4), (-0.25, -0.05), (0.2, 0.05), (0.15, 0.38), (-0.3, 0.32)]), s * 0.09, seed + 2, amp=s * 0.008))
    o.append(ink([(x, y - s * 0.5), (x, y + s * 0.5)], s * 0.06, seed + 3, amp=s * 0.005))
    return "\n".join(o)


@icon("commenticon")
def i_comment(x, y, s, seed):
    pts = _P(x, y, s, [(-0.9, -0.75), (0.9, -0.75), (0.9, 0.35), (0.0, 0.35), (-0.5, 0.85), (-0.45, 0.35), (-0.9, 0.35)])
    o = [blob(pts, seed, PAPER_LIGHT, s * 0.012, outline=INK, w=s * 0.08, sharp=True)]
    for k in range(3):
        o.append(_dot(x - s * 0.4 + k * s * 0.4, y - s * 0.2, s * 0.1))
    return "\n".join(o)


@icon("cross")
def i_cross(x, y, s, seed):
    o = [ink([(x - s * 0.7, y - s * 0.7), (x + s * 0.7, y + s * 0.7)], s * 0.26, seed, amp=s * 0.01, sharp=True, color=INK),
         ink([(x + s * 0.7, y - s * 0.7), (x - s * 0.7, y + s * 0.7)], s * 0.26, seed + 1, amp=s * 0.01, sharp=True, color=INK),
         ink([(x - s * 0.66, y - s * 0.66), (x + s * 0.66, y + s * 0.66)], s * 0.13, seed, amp=s * 0.006, sharp=True, color=RED),
         ink([(x + s * 0.66, y - s * 0.66), (x - s * 0.66, y + s * 0.66)], s * 0.13, seed + 1, amp=s * 0.006, sharp=True, color=RED)]
    return "\n".join(o)


@icon("crown")
def i_crown(x, y, s, seed):
    pts = _P(x, y, s, [(-0.9, -0.55), (-0.45, -0.05), (0.0, -0.8), (0.45, -0.05), (0.9, -0.55), (0.75, 0.6), (-0.75, 0.6)])
    o = [blob(pts, seed, GOLD, s * 0.012, outline=INK, w=s * 0.08, sharp=True)]
    o.append(ink([(x - s * 0.75, y + s * 0.3), (x + s * 0.75, y + s * 0.3)], s * 0.06, seed + 1, amp=s * 0.006, sharp=True))
    for k, (dx, dy) in enumerate(((-0.9, -0.6), (0.0, -0.85), (0.9, -0.6))):
        o.append(_dot(x + dx * s, y + dy * s, s * 0.1, RED))
    o.append(_dot(x, y + s * 0.02, s * 0.12, RED))
    return "\n".join(o)


@icon("dna")
def i_dna(x, y, s, seed):
    o = []
    n = 5
    ys = [y - s * 0.85 + k * s * 1.7 / (n - 1) for k in range(n)]
    for k in range(n - 1):
        o.append(ink([(x + (-1) ** k * s * 0.5, ys[k]), (x + (-1) ** (k + 1) * s * 0.5, ys[k + 1])], s * 0.09, seed + k, amp=s * 0.01, color=BLUE))
        o.append(ink([(x + (-1) ** (k + 1) * s * 0.5, ys[k]), (x + (-1) ** k * s * 0.5, ys[k + 1])], s * 0.09, seed + 10 + k, amp=s * 0.01, color=BLUE))
    for k in range(n - 1):
        yy = (ys[k] + ys[k + 1]) / 2
        o.append(ink([(x - s * 0.2, yy), (x + s * 0.2, yy)], s * 0.07, seed + 20 + k, amp=s * 0.005, color=RED, sharp=True))
    for k in range(n):
        o.append(_dot(x + (-1) ** k * s * 0.5, ys[k], s * 0.09))
        o.append(_dot(x - (-1) ** k * s * 0.5, ys[k], s * 0.09))
    return "\n".join(o)


@icon("door")
def i_door(x, y, s, seed):
    o = [rect(x - s * 0.75, y - s * 0.9, x + s * 0.75, y + s * 0.9, seed, DARK, INK, s * 0.08, s * 0.012)]
    o.append(blob(_P(x, y, s, [(-0.6, -0.78), (0.35, -0.55), (0.35, 0.95), (-0.6, 0.9)]), seed + 1, BROWN, s * 0.01, outline=INK, w=s * 0.07, sharp=True))
    o.append(_dot(x + s * 0.2, y + s * 0.15, s * 0.07))
    return "\n".join(o)


def _arrow(x, y, s, seed, up, color):
    d = -1 if up else 1
    pts = _P(x, y, s, [(0.0, 0.9 * d), (0.85, 0.05 * d), (0.35, 0.05 * d), (0.35, -0.85 * d), (-0.35, -0.85 * d), (-0.35, 0.05 * d), (-0.85, 0.05 * d)])
    return blob(pts, seed, color, s * 0.012, outline=INK, w=s * 0.08, sharp=True)


@icon("up")
def i_up(x, y, s, seed):
    return _arrow(x, y, s, seed, True, GREEN)


@icon("down")
def i_down(x, y, s, seed):
    return _arrow(x, y, s, seed, False, RED)


@icon("dumbbell")
def i_dumbbell(x, y, s, seed):
    o = [ink([(x - s * 0.5, y), (x + s * 0.5, y)], s * 0.14, seed, amp=s * 0.008, sharp=True)]
    for sd in (-1, 1):
        o.append(rect(x + sd * s * 0.62 - s * 0.16, y - s * 0.45, x + sd * s * 0.62 + s * 0.16, y + s * 0.45, seed + 1, DARK, INK, s * 0.07, s * 0.012))
        o.append(rect(x + sd * s * 0.88 - s * 0.08, y - s * 0.28, x + sd * s * 0.88 + s * 0.08, y + s * 0.28, seed + 2, DARK, INK, s * 0.06, s * 0.01))
    return "\n".join(o)


@icon("egg")
def i_egg(x, y, s, seed):
    pts = [(x + math.cos(a) * s * 0.62 * (1 - 0.18 * math.sin(a)), y + math.sin(a) * s * 0.85) for a in [2 * math.pi * k / 20 for k in range(20)]]
    return blob(pts, seed, PAPER_LIGHT, s * 0.012, outline=INK, w=s * 0.08) + \
        ink([(x - s * 0.25, y - s * 0.3), (x - s * 0.3, y + s * 0.1)], s * 0.05, seed + 1, amp=s * 0.006, color=STEEL)


@icon("eye")
def i_eye(x, y, s, seed):
    pts = _P(x, y, s, [(-0.95, 0.0), (-0.5, -0.5), (0.0, -0.62), (0.5, -0.5), (0.95, 0.0), (0.5, 0.5), (0.0, 0.62), (-0.5, 0.5)])
    o = [blob(pts, seed, PAPER_LIGHT, s * 0.012, outline=INK, w=s * 0.08)]
    o.append(blob(circle_pts(x, y, s * 0.36, 16), seed + 1, BLUE, s * 0.01, outline=INK, w=s * 0.06))
    o.append(_dot(x, y, s * 0.17))
    o.append(_dot(x + s * 0.12, y - s * 0.14, s * 0.06, PAPER_LIGHT))
    return "\n".join(o)


@icon("family")
def i_family(x, y, s, seed):
    o = [ink([(x, y - s * 0.85), (x, y - s * 0.35)], s * 0.07, seed, amp=s * 0.006, sharp=True),
         ink([(x - s * 0.65, y - s * 0.35), (x + s * 0.65, y - s * 0.35)], s * 0.07, seed + 1, amp=s * 0.006, sharp=True)]
    for k, dx in enumerate((-0.65, 0.0, 0.65)):
        o.append(ink([(x + dx * s, y - s * 0.35), (x + dx * s, y + s * 0.4)], s * 0.07, seed + 2 + k, amp=s * 0.006, sharp=True))
        o.append(blob(circle_pts(x + dx * s, y + s * 0.6, s * 0.26, 14), seed + 5 + k, GREEN if k == 1 else STEEL, s * 0.01, outline=INK, w=s * 0.07))
    o.append(blob(circle_pts(x, y - s * 0.85, s * 0.2, 12), seed + 9, STEEL, s * 0.008, outline=INK, w=s * 0.07))
    return "\n".join(o)


@icon("flame")
def i_flame(x, y, s, seed):
    outer = _P(x, y, s, [(0.05, -0.95), (0.45, -0.45), (0.65, 0.0), (0.7, 0.45), (0.4, 0.85), (-0.3, 0.9), (-0.7, 0.5), (-0.65, -0.05), (-0.3, -0.3), (-0.2, 0.1), (0.05, -0.4)])
    o = [blob(outer, seed, RED, s * 0.02, outline=INK, w=s * 0.08)]
    o.append(blob(_P(x, y, s, [(0.05, -0.05), (0.35, 0.35), (0.25, 0.7), (-0.15, 0.75), (-0.35, 0.45), (-0.15, 0.2)]), seed + 1, YELLOW, s * 0.015))
    return "\n".join(o)


@icon("follower")
def i_follower(x, y, s, seed):
    o = [blob(circle_pts(x - s * 0.2, y - s * 0.45, s * 0.35, 16), seed, PINK, s * 0.012, outline=INK, w=s * 0.08),
         blob(_P(x, y, s, [(-0.85, 0.85), (-0.8, 0.3), (-0.5, 0.0), (0.1, 0.0), (0.4, 0.3), (0.45, 0.85)]), seed + 1, BLUE, s * 0.012, outline=INK, w=s * 0.08)]
    o.append(ink([(x + s * 0.65, y - s * 0.7), (x + s * 0.65, y - s * 0.1)], s * 0.2, seed + 2, amp=s * 0.006, sharp=True))
    o.append(ink([(x + s * 0.35, y - s * 0.4), (x + s * 0.95, y - s * 0.4)], s * 0.2, seed + 3, amp=s * 0.006, sharp=True))
    o.append(ink([(x + s * 0.65, y - s * 0.7), (x + s * 0.65, y - s * 0.1)], s * 0.1, seed + 2, amp=s * 0.004, sharp=True, color=GREEN))
    o.append(ink([(x + s * 0.35, y - s * 0.4), (x + s * 0.95, y - s * 0.4)], s * 0.1, seed + 3, amp=s * 0.004, sharp=True, color=GREEN))
    return "\n".join(o)


@icon("foot")
def i_foot(x, y, s, seed):
    sole = _P(x, y, s, [(-0.35, -0.55), (0.05, -0.75), (0.4, -0.55), (0.5, -0.05), (0.35, 0.35), (0.3, 0.9), (-0.25, 0.9), (-0.45, 0.4), (-0.5, -0.1)])
    o = [blob(sole, seed, PINK, s * 0.015, outline=INK, w=s * 0.08)]
    for k, (dx, dy, r) in enumerate(((-0.55, -0.85, 0.2), (-0.15, -1.0, 0.13), (0.15, -1.02, 0.11), (0.42, -0.95, 0.1), (0.65, -0.82, 0.09))):
        o.append(blob(circle_pts(x + dx * s, y + dy * s * 0.9, r * s, 10), seed + 1 + k, PINK, s * 0.006, outline=INK, w=s * 0.065))
    return "\n".join(o)


@icon("hand")
def i_hand(x, y, s, seed):
    palm = _P(x, y, s, [(-0.55, 0.15), (-0.55, -0.35), (0.5, -0.35), (0.5, 0.3), (0.25, 0.9), (-0.3, 0.9), (-0.9, 0.2), (-0.85, -0.05)])
    o = [blob(palm, seed, PINK, s * 0.015, outline=INK, w=s * 0.08)]
    for k, (dx, top) in enumerate(((-0.42, -0.75), (-0.15, -0.95), (0.12, -0.92), (0.38, -0.7))):
        o.append(ink([(x + dx * s, y - s * 0.25), (x + dx * s, y + top * s)], s * 0.22, seed + 1 + k, amp=s * 0.006, sharp=True))
        o.append(ink([(x + dx * s, y - s * 0.2), (x + dx * s, y + top * s + s * 0.04)], s * 0.12, seed + 1 + k, amp=s * 0.004, sharp=True, color=PINK))
    o.append(ink(_P(x, y, s, [(-0.42, -0.3), (-0.42, 0.05)]), s * 0.1, seed + 9, amp=0.0, sharp=True, color=PINK))
    return "\n".join(o)


@icon("heart")
def i_heart(x, y, s, seed):
    pts = _P(x, y, s, [(0.0, 0.9), (-0.7, 0.3), (-0.9, -0.2), (-0.7, -0.65), (-0.35, -0.75), (0.0, -0.45), (0.35, -0.75), (0.7, -0.65), (0.9, -0.2), (0.7, 0.3)])
    o = [blob(pts, seed, RED, s * 0.015, outline=INK, w=s * 0.08)]
    o.append(ink(_P(x, y, s, [(-0.65, -0.2), (-0.55, -0.5), (-0.35, -0.55)]), s * 0.06, seed + 1, amp=s * 0.006, color=PAPER_LIGHT))
    return "\n".join(o)


# ============================================================== batch 3
@icon("hourglass")
def i_hourglass(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.65, -0.75), (0.65, -0.75), (0.12, 0.0), (0.65, 0.75), (-0.65, 0.75), (-0.12, 0.0)]), seed, PAPER_LIGHT, s * 0.012, outline=INK, w=s * 0.08, sharp=True),
         blob(_P(x, y, s, [(-0.4, -0.45), (0.4, -0.45), (0.06, -0.05), (-0.06, -0.05)]), seed + 1, YELLOW, s * 0.008, sharp=True),
         blob(_P(x, y, s, [(-0.5, 0.65), (0.5, 0.65), (0.3, 0.4), (-0.3, 0.4)]), seed + 2, YELLOW, s * 0.008, sharp=True),
         ink([(x, y), (x, y + s * 0.45)], s * 0.05, seed + 3, amp=s * 0.004, color=YELLOW),
         rect(x - s * 0.85, y - s * 0.95, x + s * 0.85, y - s * 0.72, seed + 4, BROWN, INK, s * 0.07, s * 0.01),
         rect(x - s * 0.85, y + s * 0.72, x + s * 0.85, y + s * 0.95, seed + 5, BROWN, INK, s * 0.07, s * 0.01)]
    return "\n".join(o)


@icon("key")
def i_key(x, y, s, seed):
    o = [blob(circle_pts(x - s * 0.5, y - s * 0.35, s * 0.42, 16), seed, GOLD, s * 0.012, outline=INK, w=s * 0.08),
         blob(circle_pts(x - s * 0.5, y - s * 0.35, s * 0.15, 10), seed + 1, PAPER_LIGHT, s * 0.006, outline=INK, w=s * 0.06),
         ink([(x - s * 0.15, y - s * 0.05), (x + s * 0.9, y + s * 0.9)], s * 0.28, seed + 2, amp=s * 0.006, sharp=True),
         ink([(x - s * 0.15, y - s * 0.05), (x + s * 0.88, y + s * 0.88)], s * 0.14, seed + 2, amp=s * 0.004, sharp=True, color=GOLD)]
    for k, f in enumerate((0.62, 0.85)):
        px, py = x - s * 0.15 + (s * 1.05) * f, y - s * 0.05 + (s * 0.95) * f
        o.append(ink([(px, py), (px + s * 0.25, py - s * 0.25)], s * 0.22, seed + 3 + k, amp=s * 0.005, sharp=True))
        o.append(ink([(px, py), (px + s * 0.22, py - s * 0.22)], s * 0.1, seed + 3 + k, amp=s * 0.003, sharp=True, color=GOLD))
    return "\n".join(o)


@icon("like")
def i_like(x, y, s, seed):
    pts = _P(x, y, s, [(0.0, 0.85), (-0.7, 0.25), (-0.9, -0.25), (-0.7, -0.65), (-0.35, -0.75), (0.0, -0.45), (0.35, -0.75), (0.7, -0.65), (0.9, -0.25), (0.7, 0.25)])
    o = [blob(pts, seed, PINK, s * 0.015, outline=INK, w=s * 0.08)]
    o.append(blob(circle_pts(x - s * 0.5, y - s * 0.32, s * 0.12, 10), seed + 1, PAPER_LIGHT, s * 0.004))
    return "\n".join(o)


@icon("map")
def i_map(x, y, s, seed):
    o = [rect(x - s * 0.95, y - s * 0.75, x + s * 0.95, y + s * 0.75, seed, "#cfe6f2", INK, s * 0.08, s * 0.012),
         blob(_P(x, y, s, [(-0.95, -0.75), (-0.2, -0.75), (-0.05, -0.45), (-0.35, -0.1), (-0.55, 0.2), (-0.95, 0.35)]), seed + 1, GREEN, s * 0.015, outline=INK, w=s * 0.07),
         blob(_P(x, y, s, [(0.95, -0.2), (0.95, 0.75), (0.0, 0.75), (0.1, 0.45), (0.45, 0.2), (0.55, -0.15)]), seed + 2, GREEN, s * 0.015, outline=INK, w=s * 0.07),
         ink([(x - s * 0.55, y + s * 0.55), (x - s * 0.35, y + s * 0.45)], s * 0.06, seed + 3, amp=s * 0.005, color=INK_SOFT),
         ink([(x + s * 0.45, y - s * 0.5), (x + s * 0.65, y - s * 0.6)], s * 0.06, seed + 4, amp=s * 0.005, color=INK_SOFT)]
    return "\n".join(o)


@icon("mask")
def i_mask(x, y, s, seed):
    o = [blob(circle_pts(x - s * 0.3, y - s * 0.2, s * 0.5, 18), seed, BROWN, s * 0.015, outline=INK, w=s * 0.08)]
    o.append(blob(_P(x, y, s, [(-0.05, -0.4), (0.3, -0.25), (0.95, 0.75), (0.8, 0.9), (0.15, 0.4), (-0.4, 0.22)]), seed + 1, BROWN, s * 0.012, outline=INK, w=s * 0.08, sharp=True))
    o.append(blob(circle_pts(x - s * 0.42, y - s * 0.28, s * 0.22, 14), seed + 2, INK, s * 0.006))
    o.append(blob(circle_pts(x - s * 0.42, y - s * 0.28, s * 0.1, 10), seed + 3, "#8fb5c9", s * 0.004))
    o.append(rect(x - s * 0.7, y - s * 1.0, x + s * 0.1, y - s * 0.72, seed + 5, DARK, INK, s * 0.06, s * 0.01))
    o.append(rect(x - s * 1.0, y - s * 0.78, x + s * 0.4, y - s * 0.64, seed + 4, DARK, INK, s * 0.06, s * 0.01))
    return "\n".join(o)


@icon("money")
def i_money(x, y, s, seed):
    o = [rect(x - s * 0.8, y - s * 0.4, x + s * 1.0, y + s * 0.6, seed, GREEN, INK, s * 0.075, s * 0.012),
         rect(x - s * 1.0, y - s * 0.6, x + s * 0.8, y + s * 0.4, seed + 1, GREEN, INK, s * 0.08, s * 0.012),
         blob(circle_pts(x - s * 0.1, y - s * 0.1, s * 0.3, 14, ry=s * 0.36), seed + 2, YELLOW, s * 0.008, outline=INK, w=s * 0.06),
         ink([(x - s * 0.1, y - s * 0.3), (x - s * 0.1, y + s * 0.1)], s * 0.06, seed + 3, amp=s * 0.005)]
    return "\n".join(o)


@icon("noose")
def i_noose(x, y, s, seed):
    o = [ink([(x, y - s * 0.95), (x, y - s * 0.2)], s * 0.18, seed, amp=s * 0.008), ink([(x, y - s * 0.93), (x, y - s * 0.22)], s * 0.08, seed, amp=s * 0.006, color=BROWN)]
    for k in range(4):
        o.append(rect(x - s * 0.2, y - s * 0.45 + k * s * 0.13, x + s * 0.2, y - s * 0.35 + k * s * 0.13, seed + 1 + k, BROWN, INK, s * 0.055, s * 0.008))
    loop = circle_pts(x, y + s * 0.45, s * 0.45, 20, ry=s * 0.5)
    o.append(ink(loop, s * 0.18, seed + 6, closed=True, amp=s * 0.01))
    o.append(ink(loop, s * 0.08, seed + 6, closed=True, amp=s * 0.01, color=BROWN))
    return "\n".join(o)


@icon("nose")
def i_nose(x, y, s, seed):
    pts = _P(x, y, s, [(-0.35, -0.95), (-0.1, -0.4), (0.3, 0.1), (0.6, 0.45), (0.45, 0.75), (0.05, 0.8), (-0.25, 0.65), (-0.3, 0.45), (-0.45, 0.25)])
    o = [blob(_P(x, y, s, [(-0.35, -0.9), (-0.1, -0.4), (0.3, 0.1), (0.6, 0.45), (0.45, 0.75), (0.05, 0.8), (-0.25, 0.65), (-0.45, 0.25), (-0.5, -0.4)]), seed + 1, PINK, s * 0.012),
         ink(pts, s * 0.08, seed, amp=s * 0.012)]
    o.append(blob(circle_pts(x + s * 0.08, y + s * 0.62, s * 0.12, 10, ry=s * 0.08), seed + 2, INK, s * 0.004))
    o.append(ink(_P(x, y, s, [(-0.05, 0.35), (0.35, 0.55), (0.4, 0.65)]), s * 0.05, seed + 3, amp=s * 0.005, color=RED))
    return "\n".join(o)


@icon("parcel")
def i_parcel(x, y, s, seed):
    o = [rect(x - s * 0.85, y - s * 0.55, x + s * 0.85, y + s * 0.85, seed, BROWN, INK, s * 0.08, s * 0.012),
         rect(x - s * 0.95, y - s * 0.9, x + s * 0.95, y - s * 0.55, seed + 1, BROWN, INK, s * 0.075, s * 0.012),
         ink([(x, y - s * 0.9), (x, y + s * 0.85)], s * 0.06, seed + 2, amp=s * 0.005, sharp=True),
         ink([(x - s * 0.85, y + s * 0.15), (x + s * 0.85, y + s * 0.15)], s * 0.06, seed + 3, amp=s * 0.005, sharp=True)]
    return "\n".join(o)


@icon("phoneicon")
def i_phone(x, y, s, seed):
    o = [rect(x - s * 0.5, y - s * 0.95, x + s * 0.5, y + s * 0.95, seed, DARK, INK, s * 0.08, s * 0.012),
         rect(x - s * 0.4, y - s * 0.75, x + s * 0.4, y + s * 0.65, seed + 1, "#cfe6f2", None, 0, s * 0.008),
         _dot(x, y + s * 0.82, s * 0.07, STEEL), ink([(x - s * 0.15, y - s * 0.86), (x + s * 0.15, y - s * 0.86)], s * 0.04, seed + 2, amp=0, color=STEEL, sharp=True)]
    return "\n".join(o)


@icon("pill")
def i_pill(x, y, s, seed):
    a = math.radians(-35)
    c, sn = math.cos(a), math.sin(a)
    pts = [(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in
           [(-0.95, 0.0), (-0.85, -0.3), (-0.6, -0.4), (0.6, -0.4), (0.85, -0.3), (0.95, 0.0), (0.85, 0.3), (0.6, 0.4), (-0.6, 0.4), (-0.85, 0.3)]]
    o = [blob(pts, seed, RED, s * 0.012, outline=INK, w=s * 0.08)]
    half = [(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in [(0.0, -0.36), (0.6, -0.36), (0.85, -0.25), (0.92, 0.0), (0.85, 0.25), (0.6, 0.36), (0.0, 0.36)]]
    o.append(blob(half, seed + 1, PAPER_LIGHT, s * 0.01))
    o.append(ink([(x + 0.03 * sn * s, y - 0.03 * c * s), (x - 0.03 * sn * s, y + 0.03 * c * s)], s * 0.06, seed + 2, amp=0, sharp=True))
    o.append(ink([(x - (0.4 * sn) * s, y + (0.4 * c) * s - s * 0.0), (x + (0.4 * sn) * s, y - (0.4 * c) * s)], s * 0.065, seed + 3, amp=0, sharp=True))
    return "\n".join(o)


@icon("pin")
def i_pin(x, y, s, seed):
    pts = _P(x, y, s, [(0.0, 0.95), (-0.35, 0.3), (-0.62, -0.1), (-0.62, -0.5), (-0.35, -0.85), (0.0, -0.95), (0.35, -0.85), (0.62, -0.5), (0.62, -0.1), (0.35, 0.3)])
    o = [blob(pts, seed, RED, s * 0.015, outline=INK, w=s * 0.08)]
    o.append(blob(circle_pts(x, y - s * 0.4, s * 0.25, 14), seed + 1, PAPER_LIGHT, s * 0.006, outline=INK, w=s * 0.06))
    return "\n".join(o)


@icon("plate")
def i_plate(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.92, 24), seed, DARK, s * 0.015, outline=INK, w=s * 0.08),
         ink(circle_pts(x, y, s * 0.62, 20), s * 0.06, seed + 1, closed=True, amp=s * 0.008, color=INK_SOFT),
         blob(circle_pts(x, y, s * 0.2, 12), seed + 2, PAPER_LIGHT, s * 0.006, outline=INK, w=s * 0.07)]
    return "\n".join(o)


@icon("play")
def i_play(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.92, 24), seed, RED, s * 0.015, outline=INK, w=s * 0.08),
         blob(_P(x, y, s, [(-0.3, -0.5), (0.5, 0.0), (-0.3, 0.5)]), seed + 1, PAPER_LIGHT, s * 0.01, outline=INK, w=s * 0.06, sharp=True)]
    return "\n".join(o)


@icon("question")
def i_question(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.92, 24), seed, BLUE, s * 0.015, outline=INK, w=s * 0.08)]
    hook = _P(x, y, s, [(-0.35, -0.3), (-0.15, -0.55), (0.2, -0.55), (0.35, -0.3), (0.2, -0.05), (0.0, 0.1), (0.0, 0.3)])
    o.append(ink(hook, s * 0.2, seed + 1, amp=s * 0.008))
    o.append(ink(hook, s * 0.1, seed + 1, amp=s * 0.008, color=PAPER_LIGHT))
    o.append(_dot(x, y + s * 0.6, s * 0.15))
    o.append(_dot(x, y + s * 0.6, s * 0.09, PAPER_LIGHT))
    return "\n".join(o)


@icon("quill")
def i_quill(x, y, s, seed):
    fe = _P(x, y, s, [(-0.55, 0.45), (-0.35, -0.2), (0.0, -0.7), (0.5, -0.95), (0.9, -0.85), (0.7, -0.4), (0.3, 0.05), (-0.15, 0.3), (-0.4, 0.5)])
    o = [blob(fe, seed, "#cfe6f2", s * 0.015, outline=INK, w=s * 0.075)]
    o.append(ink(_P(x, y, s, [(0.75, -0.75), (0.2, -0.2), (-0.35, 0.4), (-0.8, 0.95)]), s * 0.07, seed + 1, amp=s * 0.008))
    o.append(blob(_P(x, y, s, [(-0.95, 0.75), (-0.5, 0.75), (-0.2, 0.85), (-0.5, 0.95), (-0.95, 0.95)]), seed + 2, INK, s * 0.006))
    return "\n".join(o)


# ============================================================== batch 4
@icon("rat")
def i_rat(x, y, s, seed):
    body = _P(x, y, s, [(-0.95, 0.2), (-0.6, -0.35), (0.0, -0.55), (0.55, -0.4), (0.8, 0.0), (0.7, 0.4), (0.2, 0.55), (-0.5, 0.55)])
    o = [ink(_P(x, y, s, [(0.7, 0.35), (0.95, 0.6), (0.7, 0.85), (0.3, 0.75)]), s * 0.07, seed + 1, amp=s * 0.01)]
    o.append(blob(circle_pts(x - s * 0.15, y - s * 0.5, s * 0.22, 12), seed + 2, PINK, s * 0.008, outline=INK, w=s * 0.07))
    o.append(blob(body, seed, STEEL, s * 0.015, outline=INK, w=s * 0.08))
    o.append(_dot(x - s * 0.6, y - s * 0.1, s * 0.07))
    o.append(_dot(x - s * 0.97, y + s * 0.2, s * 0.08, PINK))
    o.append(ink([(x - s * 0.85, y + s * 0.3), (x - s * 0.45, y + s * 0.15)], s * 0.05, seed + 3, amp=s * 0.005, sharp=True))
    return "\n".join(o)


@icon("scale")
def i_scale(x, y, s, seed):
    o = [rect(x - s * 0.9, y - s * 0.6, x + s * 0.9, y + s * 0.7, seed, PAPER_LIGHT, INK, s * 0.08, s * 0.012),
         rect(x - s * 0.9, y + s * 0.7, x + s * 0.9, y + s * 0.85, seed + 1, DARK, INK, s * 0.06, s * 0.01),
         blob(_P(x, y, s, [(-0.55, -0.55), (-0.5, -0.85), (-0.25, -1.0), (0.25, -1.0), (0.5, -0.85), (0.55, -0.55)]), seed + 2, "#cfe6f2", s * 0.01, outline=INK, w=s * 0.07),
         ink([(x, y - s * 0.6), (x + s * 0.22, y - s * 0.95)], s * 0.06, seed + 3, amp=s * 0.005, sharp=True, color=RED)]
    o.append(_dot(x, y - s * 0.6, s * 0.07))
    return "\n".join(o)


@icon("scroll")
def i_scroll(x, y, s, seed):
    o = [rect(x - s * 0.7, y - s * 0.85, x + s * 0.7, y + s * 0.45, seed, TAN, INK, s * 0.075, s * 0.012),
         blob(circle_pts(x, y - s * 0.85, s * 0.72, 16, ry=s * 0.15), seed + 1, TAN, s * 0.006, outline=INK, w=s * 0.07),
         ink([(x - s * 0.45, y - s * 0.5), (x + s * 0.45, y - s * 0.5)], s * 0.06, seed + 2, amp=s * 0.006, color=INK_SOFT),
         ink([(x - s * 0.45, y - s * 0.25), (x + s * 0.4, y - s * 0.25)], s * 0.06, seed + 3, amp=s * 0.006, color=INK_SOFT),
         ink([(x - s * 0.45, y), (x + s * 0.2, y)], s * 0.06, seed + 4, amp=s * 0.006, color=INK_SOFT),
         ink([(x + s * 0.3, y + s * 0.35), (x + s * 0.25, y + s * 0.9)], s * 0.07, seed + 5, amp=s * 0.008, color=RED),
         blob(circle_pts(x + s * 0.35, y + s * 0.4, s * 0.25, 12), seed + 6, RED, s * 0.008, outline=INK, w=s * 0.07)]
    return "\n".join(o)


@icon("shaker")
def i_shaker(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.5, -0.5), (0.5, -0.5), (0.6, 0.8), (0.45, 0.95), (-0.45, 0.95), (-0.6, 0.8)]), seed, "#cfe6f2", s * 0.012, outline=INK, w=s * 0.08, sharp=True),
         blob(_P(x, y, s, [(-0.55, 0.15), (0.55, 0.15), (0.6, 0.8), (0.45, 0.92), (-0.45, 0.92), (-0.6, 0.8)]), seed + 1, PINK, s * 0.01, sharp=True),
         rect(x - s * 0.6, y - s * 0.7, x + s * 0.6, y - s * 0.45, seed + 2, DARK, INK, s * 0.07, s * 0.01),
         rect(x - s * 0.25, y - s * 0.95, x + s * 0.25, y - s * 0.7, seed + 3, DARK, INK, s * 0.07, s * 0.01),
         ink([(x - s * 0.35, y + s * 0.25), (x - s * 0.35, y + s * 0.75)], s * 0.05, seed + 4, amp=s * 0.005, color=PAPER_LIGHT, sharp=True)]
    return "\n".join(o)


@icon("share")
def i_share(x, y, s, seed):
    o = [blob(_P(x, y, s, [(0.1, -0.85), (0.95, -0.15), (0.1, 0.5)]), seed, BLUE, s * 0.01, outline=INK, w=s * 0.08, sharp=True)]
    o.append(ink(_P(x, y, s, [(0.3, -0.15), (-0.4, -0.15), (-0.8, 0.2), (-0.9, 0.85)]), s * 0.22, seed + 1, amp=s * 0.01))
    o.append(ink(_P(x, y, s, [(0.3, -0.15), (-0.4, -0.15), (-0.8, 0.2), (-0.9, 0.85)]), s * 0.1, seed + 1, amp=s * 0.01, color=BLUE))
    o.append(blob(_P(x, y, s, [(0.1, -0.85), (0.95, -0.15), (0.1, 0.5)]), seed, BLUE, s * 0.01, outline=INK, w=s * 0.08, sharp=True))
    return "\n".join(o)


@icon("shield")
def i_shield(x, y, s, seed):
    pts = _P(x, y, s, [(-0.85, -0.75), (0.0, -0.95), (0.85, -0.75), (0.8, 0.1), (0.45, 0.65), (0.0, 0.95), (-0.45, 0.65), (-0.8, 0.1)])
    o = [blob(pts, seed, BLUE, s * 0.015, outline=INK, w=s * 0.08)]
    o.append(ink([(x, y - s * 0.75), (x, y + s * 0.7)], s * 0.2, seed + 1, amp=s * 0.006, sharp=True, color=YELLOW))
    o.append(ink([(x - s * 0.55, y - s * 0.3), (x + s * 0.55, y - s * 0.3)], s * 0.2, seed + 2, amp=s * 0.006, sharp=True, color=YELLOW))
    return "\n".join(o)


@icon("skull")
def i_skull(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.85, -0.2), (-0.7, -0.75), (0.0, -0.95), (0.7, -0.75), (0.85, -0.2), (0.6, 0.35), (-0.6, 0.35)]), seed, PAPER_LIGHT, s * 0.015, outline=INK, w=s * 0.08),
         rect(x - s * 0.4, y + s * 0.3, x + s * 0.4, y + s * 0.75, seed + 1, PAPER_LIGHT, INK, s * 0.07, s * 0.012)]
    for sd in (-1, 1):
        o.append(blob(circle_pts(x + sd * s * 0.35, y - s * 0.25, s * 0.22, 12), seed + 2 + sd, INK, s * 0.006))
    o.append(blob(_P(x, y, s, [(-0.1, 0.2), (0.1, 0.2), (0.0, 0.0)]), seed + 5, INK, s * 0.004))
    for k in range(3):
        o.append(ink([(x - s * 0.2 + k * s * 0.2, y + s * 0.42), (x - s * 0.2 + k * s * 0.2, y + s * 0.7)], s * 0.05, seed + 6 + k, amp=s * 0.004, sharp=True))
    return "\n".join(o)


@icon("steak")
def i_steak(x, y, s, seed):
    cut = _P(x, y, s, [(-0.9, -0.1), (-0.6, -0.6), (0.0, -0.7), (0.55, -0.5), (0.9, 0.0), (0.7, 0.55), (0.1, 0.7), (-0.4, 0.5), (-0.7, 0.55), (-0.95, 0.3)])
    o = [blob(cut, seed, "#c85a7a", s * 0.02, outline=INK, w=s * 0.08)]
    o.append(blob(_P(x, y, s, [(-0.65, -0.05), (-0.4, -0.4), (0.05, -0.45), (0.45, -0.3), (0.65, 0.05), (0.5, 0.35), (0.05, 0.45), (-0.4, 0.3), (-0.65, 0.3)]), seed + 1, RED, s * 0.015))
    o.append(blob(_P(x, y, s, [(-0.35, -0.15), (-0.2, -0.32), (0.0, -0.3), (-0.15, -0.1)]), seed + 2, PAPER_LIGHT, s * 0.005))
    o.append(ink(_P(x, y, s, [(-0.95, 0.3), (-0.6, 0.55), (-0.1, 0.72), (0.5, 0.6)]), s * 0.05, seed + 3, amp=s * 0.006, color=PAPER_LIGHT))
    return "\n".join(o)


@icon("stopwatch")
def i_stopwatch(x, y, s, seed):
    o = [rect(x - s * 0.18, y - s * 1.0, x + s * 0.18, y - s * 0.8, seed + 1, DARK, INK, s * 0.06, s * 0.01),
         ink([(x + s * 0.45, y - s * 0.85), (x + s * 0.65, y - s * 0.65)], s * 0.15, seed + 2, amp=s * 0.005, sharp=True),
         blob(circle_pts(x, y + s * 0.1, s * 0.8, 24), seed, PAPER_LIGHT, s * 0.015, outline=INK, w=s * 0.08)]
    for k in range(4):
        a = math.radians(k * 90)
        o.append(_dot(x + math.cos(a) * s * 0.62, y + s * 0.1 + math.sin(a) * s * 0.62, s * 0.055))
    o.append(taper((x, y + s * 0.1), (x + s * 0.35, y - s * 0.3), s * 0.1, s * 0.05, seed + 3, RED))
    o.append(_dot(x, y + s * 0.1, s * 0.08))
    return "\n".join(o)


@icon("sword")
def i_sword(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.16, -0.35), (0.16, -0.35), (0.14, 0.6), (0.0, 0.98), (-0.14, 0.6)]), seed, STEEL, s * 0.01, outline=INK, w=s * 0.075, sharp=True),
         ink([(x, y - s * 0.3), (x, y + s * 0.55)], s * 0.05, seed + 1, amp=s * 0.005, color=INK_SOFT, sharp=True),
         rect(x - s * 0.7, y - s * 0.5, x + s * 0.7, y - s * 0.3, seed + 2, GOLD, INK, s * 0.07, s * 0.01),
         rect(x - s * 0.13, y - s * 0.95, x + s * 0.13, y - s * 0.5, seed + 3, BROWN, INK, s * 0.07, s * 0.01),
         blob(circle_pts(x, y - s * 0.95, s * 0.16, 12), seed + 4, GOLD, s * 0.006, outline=INK, w=s * 0.065)]
    return "\n".join(o)


@icon("syringe")
def i_syringe(x, y, s, seed):
    a = math.radians(-45)
    c, sn = math.cos(a), math.sin(a)
    R = lambda px, py: (x + (px * c - py * sn) * s, y + (px * sn + py * c) * s)
    o = [ink([R(0.35, 0), R(1.0, 0)], s * 0.06, seed, amp=s * 0.004, sharp=True),
         blob([R(-0.55, -0.2), R(0.4, -0.2), R(0.4, 0.2), R(-0.55, 0.2)], seed + 1, "#cfe6f2", s * 0.01, outline=INK, w=s * 0.075, sharp=True),
         blob([R(-0.2, -0.17), R(0.37, -0.17), R(0.37, 0.17), R(-0.2, 0.17)], seed + 2, BLUE, s * 0.006, sharp=True),
         ink([R(-0.55, -0.35), R(-0.55, 0.35)], s * 0.09, seed + 3, amp=s * 0.004, sharp=True),
         ink([R(-1.0, 0), R(-0.55, 0)], s * 0.09, seed + 4, amp=s * 0.004, sharp=True),
         ink([R(-1.0, -0.25), R(-1.0, 0.25)], s * 0.09, seed + 5, amp=s * 0.004, sharp=True),
         ink([R(0.42, -0.3), R(0.42, 0.3)], s * 0.07, seed + 6, amp=s * 0.004, sharp=True)]
    return "\n".join(o)


@icon("tape")
def i_tape(x, y, s, seed):
    o = [blob(circle_pts(x, y - s * 0.15, s * 0.7, 22), seed, YELLOW, s * 0.015, outline=INK, w=s * 0.08),
         blob(circle_pts(x, y - s * 0.15, s * 0.18, 12), seed + 1, PAPER_LIGHT, s * 0.006, outline=INK, w=s * 0.06),
         rect(x - s * 0.2, y + s * 0.4, x + s * 0.95, y + s * 0.75, seed + 2, PAPER_LIGHT, INK, s * 0.07, s * 0.01)]
    for k in range(4):
        xx = x + s * 0.05 + k * s * 0.22
        o.append(ink([(xx, y + s * 0.42), (xx, y + s * (0.62 if k % 2 else 0.53))], s * 0.05, seed + 3 + k, amp=s * 0.003, sharp=True))
    return "\n".join(o)


@icon("tick")
def i_tick(x, y, s, seed):
    pts = _P(x, y, s, [(-0.85, 0.05), (-0.3, 0.6), (0.9, -0.65)])
    return ink(pts, s * 0.3, seed, amp=s * 0.01, sharp=True) + ink(pts, s * 0.16, seed, amp=s * 0.006, sharp=True, color=GREEN)


@icon("views")
def i_views(x, y, s, seed):
    pts = _P(x, y, s, [(-0.95, -0.35), (-0.5, -0.8), (0.0, -0.92), (0.5, -0.8), (0.95, -0.35), (0.5, 0.1), (0.0, 0.22), (-0.5, 0.1)])
    o = [blob(pts, seed, PAPER_LIGHT, s * 0.012, outline=INK, w=s * 0.08),
         blob(circle_pts(x, y - s * 0.35, s * 0.32, 16), seed + 1, BLUE, s * 0.01, outline=INK, w=s * 0.06), _dot(x, y - s * 0.35, s * 0.14)]
    for k in range(4):
        xx = x - s * 0.45 + k * s * 0.3
        o.append(ink([(xx, y + s * 0.5), (xx, y + s * 0.9)], s * 0.08, seed + 2 + k, amp=s * 0.006, sharp=True))
    o.append(ink([(x - s * 0.62, y + s * 0.85), (x + s * 0.62, y + s * 0.55)], s * 0.08, seed + 7, amp=s * 0.006, sharp=True, color=RED))
    return "\n".join(o)


@icon("whistle")
def i_whistle(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.3, -0.45), (0.95, -0.45), (0.95, -0.05), (0.15, 0.1)]), seed, STEEL, s * 0.01, outline=INK, w=s * 0.075, sharp=True),
         blob(circle_pts(x - s * 0.35, y + s * 0.2, s * 0.6, 18), seed + 1, STEEL, s * 0.015, outline=INK, w=s * 0.08),
         blob(circle_pts(x - s * 0.35, y + s * 0.2, s * 0.16, 10), seed + 2, INK, s * 0.005),
         ink([(x - s * 0.6, y - s * 0.4), (x - s * 0.9, y - s * 0.85)], s * 0.06, seed + 3, amp=s * 0.005, color=RED),
         ink([(x + s * 0.55, y - s * 0.5), (x + s * 0.55, y - s * 0.65)], s * 0.1, seed + 4, amp=0, sharp=True)]
    o.append(blob(_P(x, y, s, [(-0.3, -0.45), (0.95, -0.45), (0.95, -0.05), (0.15, 0.1)]), seed, STEEL, s * 0.01, outline=INK, w=s * 0.075, sharp=True))
    return "\n".join(o)


@icon("wifi")
def i_wifi(x, y, s, seed):
    o = []
    for k, r in enumerate((0.95, 0.65, 0.35)):
        arc = [(x + math.cos(a) * s * r, y + s * 0.6 + math.sin(a) * s * r) for a in [math.radians(-135 + 90 * j / 10) for j in range(11)]]
        o.append(ink(arc, s * 0.13, seed + k, amp=s * 0.008, color=BLUE if k else INK_SOFT))
    o.append(_dot(x, y + s * 0.6, s * 0.16))
    return "\n".join(o)


# ============================================================== batch 3: the world
# Things the narrator names in a "what if" - drawn so a staged insert has a
# picture for the planet, the sea, the wind and the trees that leave.
@icon("moonicon", "moon")
def i_moon(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.85, 22), seed, TAN, s * 0.015, outline=INK, w=s * 0.08)]
    for k, (dx, dy, r) in enumerate(((-0.3, -0.25, 0.18), (0.25, 0.1, 0.24), (-0.1, 0.45, 0.12), (0.4, -0.45, 0.1))):
        o.append(blob(circle_pts(x + dx * s, y + dy * s, r * s, 12), seed + 1 + k, "#d9d2c0", s * 0.008, outline=INK_SOFT, w=s * 0.035))
    return "\n".join(o)


@icon("planeticon", "planet", "earthicon")
def i_planet(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.85, 24), seed, BLUE, s * 0.015, outline=INK, w=s * 0.08),
         blob(_P(x, y, s, [(-0.55, -0.35), (-0.2, -0.6), (0.1, -0.3), (-0.05, 0.05), (-0.4, 0.1)]), seed + 1, GREEN, s * 0.01),
         blob(_P(x, y, s, [(0.25, 0.1), (0.6, 0.0), (0.65, 0.4), (0.35, 0.55), (0.15, 0.35)]), seed + 2, GREEN, s * 0.01),
         ink([(x - s * 0.5, y - s * 0.62), (x - s * 0.2, y - s * 0.72)], s * 0.05, seed + 3, amp=s * 0.004, color=PAPER_LIGHT, opacity=0.7)]
    return "\n".join(o)


@icon("sunicon", "sun")
def i_sun(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.5, 20), seed, YELLOW, s * 0.015, outline=INK, w=s * 0.08)]
    for k in range(10):
        a = k * math.pi / 5
        o.append(ink([(x + math.cos(a) * s * 0.66, y + math.sin(a) * s * 0.66), (x + math.cos(a) * s * 0.95, y + math.sin(a) * s * 0.95)],
                     s * 0.08, seed + 1 + k, amp=s * 0.006, sharp=True))
    return "\n".join(o)


@icon("treeicon", "tree")
def i_tree(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.12, 0.95), (0.12, 0.95), (0.08, 0.1), (-0.08, 0.1)]), seed, BROWN, s * 0.01, outline=INK, w=s * 0.06, sharp=True),
         blob(_P(x, y, s, [(0.0, -0.95), (0.45, -0.35), (0.25, -0.35), (0.6, 0.1), (0.35, 0.1), (0.7, 0.45), (-0.7, 0.45), (-0.35, 0.1), (-0.6, 0.1), (-0.25, -0.35), (-0.45, -0.35)]),
              seed + 1, GREEN, s * 0.015, outline=INK, w=s * 0.07, sharp=True)]
    return "\n".join(o)


@icon("wavesicon", "waves", "sea")
def i_waves(x, y, s, seed):
    o = []
    for k, yy in enumerate((-0.45, 0.0, 0.45)):
        pts = [(x - s * 0.9 + j * s * 0.3, y + yy * s + (s * 0.16 if j % 2 else -s * 0.16)) for j in range(7)]
        o.append(ink(pts, s * 0.12, seed + k, amp=s * 0.01, color=BLUE))
    o.append(blob(_P(x, y, s, [(-0.9, 0.6), (0.9, 0.6), (0.9, 0.95), (-0.9, 0.95)]), seed + 5, BLUE, s * 0.01, opacity=0.35))
    return "\n".join(o)


@icon("windicon", "wind")
def i_wind(x, y, s, seed):
    o = []
    for k, (yy, ln) in enumerate(((-0.55, 1.4), (-0.05, 1.7), (0.45, 1.1))):
        x0 = x - ln * s * 0.5
        pts = [(x0, y + yy * s), (x0 + ln * s * 0.5, y + (yy - 0.1) * s), (x0 + ln * s * 0.85, y + (yy + 0.05) * s), (x0 + ln * s, y + (yy - 0.2) * s)]
        o.append(ink(pts, s * 0.1, seed + k, amp=s * 0.01, color=INK_SOFT))
    for k in range(3):
        lx, ly = x + s * (0.2 + k * 0.25), y + s * (0.75 - k * 0.5)
        o.append(blob([(lx - s * 0.12, ly), (lx, ly - s * 0.16), (lx + s * 0.14, ly + s * 0.02), (lx, ly + s * 0.14)], seed + 6 + k, GREEN, s * 0.005, outline=INK, w=s * 0.04))
    return "\n".join(o)


@icon("jeticon", "jet", "plane")
def i_jet(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.95, 0.05), (-0.6, -0.15), (0.55, -0.2), (0.95, 0.0), (0.55, 0.2), (-0.6, 0.15)]), seed, STEEL, s * 0.012, outline=INK, w=s * 0.07, sharp=True),
         blob(_P(x, y, s, [(-0.1, -0.15), (0.3, -0.15), (0.05, -0.75), (-0.25, -0.75)]), seed + 1, STEEL, s * 0.01, outline=INK, w=s * 0.06, sharp=True),
         blob(_P(x, y, s, [(-0.1, 0.15), (0.3, 0.15), (0.05, 0.75), (-0.25, 0.75)]), seed + 2, STEEL, s * 0.01, outline=INK, w=s * 0.06, sharp=True),
         blob(_P(x, y, s, [(-0.95, 0.05), (-0.75, -0.1), (-0.6, -0.55), (-0.75, -0.55)]), seed + 3, RED, s * 0.01, outline=INK, w=s * 0.05, sharp=True)]
    for k in range(3):
        o.append(ink([(x + s * (0.95 + 0.05 * k), y - s * 0.25 + k * s * 0.25), (x + s * (1.3 + 0.1 * k), y - s * 0.25 + k * s * 0.25)], s * 0.05, seed + 5 + k, amp=s * 0.004, color=INK_SOFT, sharp=True))
    return "\n".join(o)


# ============================================================== batch 4: the ice age
# What a video about the people before us keeps naming: tracks, smoke,
# bones, teeth, the animal that gets away, the tool, the tree of us.
@icon("footprints", "footprint", "tracks")
def i_footprints(x, y, s, seed):
    o = []
    for k, (dx, dy, rot) in enumerate(((-0.45, 0.4, -12), (0.15, -0.1, -12), (-0.2, -0.6, -12))):
        fx, fy = x + dx * s, y + dy * s
        o.append('<g transform="rotate(%d %.1f %.1f)">' % (rot, fx, fy))
        o.append(blob(circle_pts(fx, fy, s * 0.17, 12, ry=s * 0.3), seed + k, "#8a7a62", s * 0.012, outline=INK, w=s * 0.05))
        for j in range(4):
            o.append(blob(circle_pts(fx - s * 0.13 + j * s * 0.09, fy - s * 0.4 + (s * 0.03 if j in (0, 3) else 0), s * 0.045, 8), seed + 10 + k * 4 + j, "#8a7a62", s * 0.004, outline=INK, w=s * 0.03))
        o.append('</g>')
    return "\n".join(o)


@icon("smoke", "smokeicon")
def i_smoke(x, y, s, seed):
    o = []
    for k in range(5):
        ph = k / 5.0
        o.append(blob(circle_pts(x + math.sin(ph * 5) * s * 0.28, y + s * 0.85 - ph * s * 1.6, s * (0.12 + 0.2 * ph), 12), seed + k, "#c9c2b2", s * 0.012, outline=INK_SOFT, w=s * 0.03, opacity=0.9 - 0.12 * k))
    o.append(blob([(x - s * 0.3, y + s * 0.95), (x + s * 0.3, y + s * 0.95), (x + s * 0.12, y + s * 0.7), (x - s * 0.12, y + s * 0.7)], seed + 8, "#3b3a44", s * 0.01))
    return "\n".join(o)


@icon("bone", "bones", "fossil")
def i_bone(x, y, s, seed):
    o = ['<g transform="rotate(-30 %.1f %.1f)">' % (x, y),
         ink([(x - s * 0.55, y), (x + s * 0.55, y)], s * 0.26, seed, amp=s * 0.006, color="#f3eee2", sharp=True),
         ink([(x - s * 0.55, y), (x + s * 0.55, y)], s * 0.26, seed, amp=s * 0.006, color=INK, sharp=True, opacity=0.0)]
    for side in (-1, 1):
        for dy in (-0.16, 0.16):
            o.append(blob(circle_pts(x + side * s * 0.6, y + dy * s, s * 0.18, 10), seed + 1, "#f3eee2", s * 0.01, outline=INK, w=s * 0.06))
    o.append(blob([(x - s * 0.55, y - s * 0.13), (x + s * 0.55, y - s * 0.13), (x + s * 0.55, y + s * 0.13), (x - s * 0.55, y + s * 0.13)], seed + 5, "#f3eee2", s * 0.01, outline=INK, w=s * 0.06, sharp=True))
    o.append(ink([(x - s * 0.5, y - s * 0.13), (x + s * 0.5, y - s * 0.13)], s * 0.06, seed + 6, amp=s * 0.004, sharp=True))
    o.append(ink([(x - s * 0.5, y + s * 0.13), (x + s * 0.5, y + s * 0.13)], s * 0.06, seed + 7, amp=s * 0.004, sharp=True))
    o.append('</g>')
    return "\n".join(o)


@icon("tooth", "teeth", "molar")
def i_tooth(x, y, s, seed):
    pts = _P(x, y, s, [(-0.6, -0.2), (-0.45, -0.75), (-0.1, -0.85), (0.1, -0.85), (0.45, -0.75), (0.6, -0.2), (0.45, 0.85), (0.25, 0.3), (0.0, 0.85), (-0.25, 0.3), (-0.45, 0.85)])
    return blob(pts, seed, "#f6f2e8", s * 0.015, outline=INK, w=s * 0.08) + ink([(x - s * 0.3, y - s * 0.35), (x, y - s * 0.2), (x + s * 0.3, y - s * 0.35)], s * 0.05, seed + 1, amp=s * 0.004, color=INK_SOFT)


@icon("deer", "animal", "prey", "stag")
def i_deer(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.55, -0.1), (0.35, -0.15), (0.5, 0.1), (0.4, 0.35), (-0.5, 0.3)]), seed, BROWN, s * 0.012, outline=INK, w=s * 0.07),
         blob(_P(x, y, s, [(0.3, -0.15), (0.55, -0.55), (0.75, -0.5), (0.7, -0.2), (0.55, 0.0)]), seed + 1, BROWN, s * 0.01, outline=INK, w=s * 0.06)]
    for k, lx in enumerate((-0.4, -0.15, 0.15, 0.35)):
        o.append(ink([(x + lx * s, y + s * 0.3), (x + (lx + 0.04) * s, y + s * 0.9)], s * 0.07, seed + 2 + k, amp=s * 0.004, sharp=True))
    o.append(taper((x + s * 0.62, y - s * 0.55), (x + s * 0.5, y - s * 0.95), s * 0.05, s * 0.015, seed + 8, color=INK))
    o.append(taper((x + s * 0.62, y - s * 0.55), (x + s * 0.85, y - s * 0.9), s * 0.05, s * 0.015, seed + 9, color=INK))
    o.append(_dot(x + s * 0.66, y - s * 0.42, s * 0.04))
    return "\n".join(o)


@icon("shell", "seashell")
def i_shell(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.85, 0.35), (-0.6, -0.5), (0.0, -0.85), (0.6, -0.5), (0.85, 0.35), (0.0, 0.7)]), seed, "#f1dcc0", s * 0.015, outline=INK, w=s * 0.08)]
    for k in range(5):
        a = -2.6 + k * 0.55
        o.append(ink([(x, y + s * 0.65), (x + math.cos(a) * s * 0.75, y + s * 0.3 + math.sin(a) * s * 0.9)], s * 0.045, seed + 1 + k, amp=s * 0.004, color=INK_SOFT))
    return "\n".join(o)


@icon("snowflake", "snow", "ice", "cold")
def i_snowflake(x, y, s, seed):
    o = []
    for k in range(3):
        a = k * math.pi / 3
        dx, dy = math.cos(a) * s * 0.85, math.sin(a) * s * 0.85
        o.append(ink([(x - dx, y - dy), (x + dx, y + dy)], s * 0.08, seed + k, amp=s * 0.004, color=BLUE, sharp=True))
        for sgn in (-1, 1):
            for f in (0.45, 0.75):
                px, py = x + sgn * dx * f, y + sgn * dy * f
                for b in (0.6, -0.6):
                    o.append(ink([(px, py), (px + math.cos(a + b * sgn) * s * 0.2 * sgn, py + math.sin(a + b * sgn) * s * 0.2 * sgn)], s * 0.06, seed + 10 + k, amp=s * 0.003, color=BLUE, sharp=True))
    return "\n".join(o)


@icon("mountain", "mountains", "peak")
def i_mountain(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.95, 0.8), (-0.3, -0.5), (0.1, 0.1), (0.4, -0.8), (0.95, 0.8)]), seed, "#a8a4a0", s * 0.015, outline=INK, w=s * 0.08, sharp=True),
         blob(_P(x, y, s, [(0.4, -0.8), (0.52, -0.55), (0.42, -0.5), (0.3, -0.58)]), seed + 1, PAPER_LIGHT, s * 0.008),
         blob(_P(x, y, s, [(-0.3, -0.5), (-0.2, -0.3), (-0.3, -0.26), (-0.4, -0.32)]), seed + 2, PAPER_LIGHT, s * 0.008)]
    return "\n".join(o)


@icon("ladder")
def i_ladder(x, y, s, seed):
    o = [ink([(x - s * 0.35, y + s * 0.95), (x - s * 0.35, y - s * 0.95)], s * 0.09, seed, amp=s * 0.005, color=BROWN, sharp=True),
         ink([(x + s * 0.35, y + s * 0.95), (x + s * 0.35, y - s * 0.95)], s * 0.09, seed + 1, amp=s * 0.005, color=BROWN, sharp=True)]
    for k in range(5):
        yy = y - s * 0.75 + k * s * 0.38
        o.append(ink([(x - s * 0.35, yy), (x + s * 0.35, yy)], s * 0.08, seed + 2 + k, amp=s * 0.004, color=BROWN, sharp=True))
    return "\n".join(o)


@icon("bush", "branches", "familybush")
def i_bush(x, y, s, seed):
    """Not a ladder: a bush, most of whose branches stop."""
    o = [taper((x, y + s * 0.95), (x, y + s * 0.1), s * 0.14, s * 0.08, seed, color=BROWN)]
    arms = [((0, 0.1), (-0.55, -0.45)), ((0, 0.1), (0.5, -0.4)), ((-0.55, -0.45), (-0.8, -0.85)), ((-0.55, -0.45), (-0.3, -0.9)),
            ((0.5, -0.4), (0.25, -0.85)), ((0.5, -0.4), (0.85, -0.75)), ((0, 0.1), (0.05, -0.6))]
    for k, (a, b) in enumerate(arms):
        o.append(taper((x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s), s * 0.08, s * 0.03, seed + 1 + k, color=BROWN))
    for k, (bx, by) in enumerate(((-0.8, -0.85), (-0.3, -0.9), (0.25, -0.85), (0.85, -0.75))):
        o.append(ink([(x + (bx - 0.07) * s, y + (by - 0.07) * s), (x + (bx + 0.07) * s, y + (by + 0.07) * s)], s * 0.05, seed + 20 + k, amp=s * 0.003, color=RED, sharp=True))
        o.append(ink([(x + (bx + 0.07) * s, y + (by - 0.07) * s), (x + (bx - 0.07) * s, y + (by + 0.07) * s)], s * 0.05, seed + 30 + k, amp=s * 0.003, color=RED, sharp=True))
    o.append(blob(circle_pts(x + s * 0.05, y - s * 0.68, s * 0.12, 10), seed + 40, GREEN, s * 0.005, outline=INK, w=s * 0.04))
    return "\n".join(o)


@icon("drawer", "drawers", "collection")
def i_drawer(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.9, -0.85), (0.9, -0.85), (0.9, 0.85), (-0.9, 0.85)]), seed, "#d9c7a6", s * 0.01, outline=INK, w=s * 0.08, sharp=True)]
    for k in range(3):
        yy = y - s * 0.55 + k * s * 0.55
        o.append(ink([(x - s * 0.9, yy + s * 0.28), (x + s * 0.9, yy + s * 0.28)], s * 0.05, seed + 1 + k, amp=s * 0.004, color=INK_SOFT, sharp=True))
        o.append(ink([(x - s * 0.18, yy), (x + s * 0.18, yy)], s * 0.08, seed + 5 + k, amp=s * 0.003, sharp=True))
    o.append(blob(_P(x, y, s, [(-0.8, -0.3), (1.2, -0.3), (1.2, 0.2), (-0.8, 0.2)]), seed + 9, "#e9e4d8", s * 0.008, outline=INK, w=s * 0.06, sharp=True))
    o.append(blob(circle_pts(x + s * 0.7, y - s * 0.05, s * 0.16, 10, ry=s * 0.1), seed + 10, "#f3eee2", s * 0.006, outline=INK, w=s * 0.04))
    return "\n".join(o)


@icon("spearicon", "spears", "spear")
def i_spear(x, y, s, seed):
    o = [ink([(x - s * 0.7, y + s * 0.8), (x + s * 0.55, y - s * 0.55)], s * 0.09, seed, amp=s * 0.006, color=BROWN, sharp=True),
         blob([(x + s * 0.45, y - s * 0.45), (x + s * 0.95, y - s * 0.95), (x + s * 0.7, y - s * 0.4)], seed + 1, "#b9b2a3", s * 0.008, outline=INK, w=s * 0.06, sharp=True)]
    for k in range(3):
        o.append(ink([(x + s * (0.4 + k * 0.06), y - s * (0.34 + k * 0.06)), (x + s * (0.5 + k * 0.06), y - s * (0.5 + k * 0.06))], s * 0.04, seed + 2 + k, amp=s * 0.003, color=INK_SOFT))
    return "\n".join(o)


@icon("flakeicon", "stonetool", "blade")
def i_flake(x, y, s, seed):
    pts = _P(x, y, s, [(-0.1, -0.95), (0.5, -0.5), (0.55, 0.3), (0.15, 0.95), (-0.35, 0.6), (-0.55, -0.2)])
    o = [blob(pts, seed, "#b9b2a3", s * 0.015, outline=INK, w=s * 0.08, sharp=True)]
    for k, (a, b) in enumerate((((-0.1, -0.95), (0.05, 0.4)), ((-0.55, -0.2), (0.05, 0.4)), ((0.5, -0.5), (0.05, 0.4)), ((0.55, 0.3), (0.05, 0.4)))):
        o.append(ink([(x + a[0] * s, y + a[1] * s), (x + b[0] * s, y + b[1] * s)], s * 0.04, seed + 1 + k, amp=s * 0.004, color=INK_SOFT))
    return "\n".join(o)


@icon("cell", "cells")
def i_cell(x, y, s, seed):
    o = [blob(circle_pts(x, y, s * 0.9, 20), seed, "#e8efd8", s * 0.03, outline=INK, w=s * 0.07),
         blob(circle_pts(x - s * 0.1, y + s * 0.05, s * 0.32, 14), seed + 1, "#c9a8d8", s * 0.015, outline=INK, w=s * 0.05)]
    for k in range(5):
        a = k * 1.25
        o.append(_dot(x + math.cos(a) * s * 0.6, y + math.sin(a) * s * 0.6, s * 0.06, INK_SOFT))
    return "\n".join(o)


@icon("percent", "percentage")
def i_percent(x, y, s, seed):
    o = [ink([(x + s * 0.5, y - s * 0.7), (x - s * 0.5, y + s * 0.7)], s * 0.12, seed, amp=s * 0.005, color=RED, sharp=True),
         blob(circle_pts(x - s * 0.45, y - s * 0.45, s * 0.28, 12), seed + 1, PAPER_LIGHT, s * 0.01, outline=RED, w=s * 0.1),
         blob(circle_pts(x + s * 0.45, y + s * 0.45, s * 0.28, 12), seed + 2, PAPER_LIGHT, s * 0.01, outline=RED, w=s * 0.1)]
    return "\n".join(o)


# the frozen world's objects live in their own file
try:
    import inkline_icons_winter  # noqa: F401,E402
except ImportError:
    pass


# ---- the pleasure pack: flute, beer, dice, board games, cave art...
try:
    import inkline_icons_pleasure  # noqa: F401,E402
except ImportError:
    pass
