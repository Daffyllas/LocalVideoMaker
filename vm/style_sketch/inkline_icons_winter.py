# -*- coding: utf-8 -*-
"""Icons for the things a 'worst winter' narration names in passing - a
train stuck, a ship at a frozen port, a truck that cannot move, empty
shelves, the mail that stopped, rails set on fire, a chair on the fire,
an ox roasting on the ice, a printing press, an elephant, wine frozen in
the glass, a bed of ice, an orange, a candle. Same contract as
inkline_icons: fn(x, y, s, seed) -> svg in a box 2s by 2s.
"""
import math
from inkline import ink, blob, rect, circle_pts, taper, INK, INK_SOFT, PAPER_LIGHT, RED, ACCENTS
from inkline_art import icon, YELLOW, GREEN, BLUE, PINK, PURPLE
from inkline_icons import _P, _dot, BROWN, GOLD, STEEL, DARK, TAN

ICE, SNOW, FIRE, FIRE2 = "#cfe4ef", "#fbfbf8", "#f0a040", "#e0563f"


def _flames(x, y, s, seed, n=3, h=0.6, w=0.5):
    o = []
    for k in range(n):
        fx = x + (k - (n - 1) / 2) * s * w / max(1, n - 1) * 1.6
        hh = s * h * (0.7 + 0.3 * ((k * 7) % 3) / 2)
        o.append(blob(_P(fx, y, s, [(-0.22, 0), (-0.1, -0.3 * hh / s), (0.0, -hh / s), (0.12, -0.35 * hh / s), (0.22, 0)]), seed + k, FIRE2, s * 0.02, outline=INK, w=s * 0.05))
        o.append(blob(_P(fx, y, s, [(-0.1, 0), (0.0, -0.5 * hh / s), (0.1, 0)]), seed + 10 + k, YELLOW, s * 0.01))
    return "\n".join(o)


def _snowline(x0, x1, y, s, seed):
    return blob([(x0, y), (x0 + (x1 - x0) * .3, y - s * 0.12), (x0 + (x1 - x0) * .6, y - s * 0.06), (x1, y - s * 0.1), (x1, y + s * 0.04), (x0, y + s * 0.04)], seed, SNOW, s * 0.01, outline=INK, w=s * 0.04)


@icon("locomotive", "railway", "rails", "stucktrain")
def i_locomotive(x, y, s, seed):
    """A train nosed into a drift."""
    o = [blob(_P(x, y, s, [(-0.95, 0.45), (-0.95, -0.35), (-0.5, -0.35), (-0.5, -0.65), (0.3, -0.65), (0.5, -0.35), (0.95, -0.2), (0.95, 0.45)]), seed, "#5b8db8", s * 0.012, outline=INK, w=s * 0.08, sharp=True)]
    for k in range(3):
        wx = x - s * 0.55 + k * s * 0.35
        o.append(rect(wx - s * 0.1, y - s * 0.5, wx + s * 0.1, y - s * 0.25, seed + 1 + k, "#cfe6f2", INK, s * 0.05, s * 0.01))
    for wx in (x - s * 0.6, x - s * 0.1, x + s * 0.5):
        o.append(blob(circle_pts(wx, y + s * 0.5, s * 0.2, 12), seed + 10, INK, s * 0.01))
    o.append(ink([(x - s, y + s * 0.75), (x + s, y + s * 0.75)], s * 0.06, seed + 20, amp=s * 0.004, sharp=True))
    o.append(blob(_P(x, y, s, [(0.55, 0.75), (1.05, 0.75), (1.05, -0.2), (0.85, -0.5), (0.7, 0.0)]), seed + 21, SNOW, s * 0.02, outline=INK, w=s * 0.05))
    return "\n".join(o)


@icon("ship", "port", "frozenport", "cargo")
def i_ship(x, y, s, seed):
    """A cargo ship held in ice."""
    o = [blob(_P(x, y, s, [(-0.95, 0.1), (0.95, 0.1), (0.8, 0.55), (-0.8, 0.55)]), seed, DARK, s * 0.012, outline=INK, w=s * 0.08, sharp=True),
         rect(x - s * 0.35, y - s * 0.45, x + s * 0.35, y + s * 0.1, seed + 1, PAPER_LIGHT, INK, s * 0.06, s * 0.01),
         rect(x + s * 0.1, y - s * 0.75, x + s * 0.3, y - s * 0.45, seed + 2, RED, INK, s * 0.05, s * 0.01)]
    for k in range(4):
        bx = x - s * 0.9 + k * s * 0.5
        o.append(blob(_P(bx, y + s * 0.62, s, [(-0.22, 0), (0.2, -0.05), (0.26, 0.12), (-0.18, 0.15)]), seed + 10 + k, ICE, s * 0.01, outline=INK, w=s * 0.04, sharp=True))
    return "\n".join(o)


@icon("truck", "lorry", "delivery")
def i_truck(x, y, s, seed):
    o = [rect(x - s * 0.95, y - s * 0.55, x + s * 0.25, y + s * 0.35, seed, "#e9e4d8", INK, s * 0.07, s * 0.012),
         blob(_P(x, y, s, [(0.25, 0.35), (0.25, -0.35), (0.6, -0.35), (0.95, 0.0), (0.95, 0.35)]), seed + 1, RED, s * 0.012, outline=INK, w=s * 0.07, sharp=True),
         rect(x + s * 0.32, y - s * 0.28, x + s * 0.62, y - s * 0.02, seed + 2, "#cfe6f2", INK, s * 0.05, s * 0.01)]
    for wx in (x - s * 0.6, x + s * 0.6):
        o.append(blob(circle_pts(wx, y + s * 0.45, s * 0.22, 12), seed + 3, INK, s * 0.01))
        o.append(blob(circle_pts(wx, y + s * 0.45, s * 0.08, 8), seed + 4, STEEL, s * 0.005))
    o.append(_snowline(x - s * 1.0, x + s * 0.3, y - s * 0.55, s, seed + 5))
    o.append(blob(_P(x, y, s, [(-1.0, 0.7), (1.0, 0.7), (1.0, 0.9), (-1.0, 0.9)]), seed + 6, SNOW, s * 0.01, outline=INK, w=s * 0.04))
    return "\n".join(o)


@icon("shelves", "emptyshelves", "shelf", "grocery")
def i_shelves(x, y, s, seed):
    o = [rect(x - s * 0.9, y - s * 0.9, x + s * 0.9, y + s * 0.9, seed, PAPER_LIGHT, INK, s * 0.07, s * 0.012)]
    for k in range(3):
        sy = y - s * 0.45 + k * s * 0.5
        o.append(ink([(x - s * 0.85, sy), (x + s * 0.85, sy)], s * 0.07, seed + 1 + k, amp=s * 0.004, sharp=True))
    o.append(rect(x - s * 0.75, y - s * 0.8, x - s * 0.5, y - s * 0.47, seed + 5, ACCENTS[0], INK, s * 0.04, s * 0.008))
    o.append(ink([(x - s * 0.55, y - s * 0.3), (x + s * 0.55, y + s * 0.65)], s * 0.1, seed + 6, amp=s * 0.004, color=RED, sharp=True))
    o.append(ink([(x + s * 0.55, y - s * 0.3), (x - s * 0.55, y + s * 0.65)], s * 0.1, seed + 7, amp=s * 0.004, color=RED, sharp=True))
    return "\n".join(o)


@icon("envelope", "mail", "post", "letter", "nomail")
def i_envelope(x, y, s, seed):
    o = [rect(x - s * 0.9, y - s * 0.55, x + s * 0.9, y + s * 0.55, seed, PAPER_LIGHT, INK, s * 0.07, s * 0.012),
         ink([(x - s * 0.9, y - s * 0.55), (x, y + s * 0.1), (x + s * 0.9, y - s * 0.55)], s * 0.06, seed + 1, amp=s * 0.005, sharp=True),
         blob(circle_pts(x + s * 0.55, y + s * 0.45, s * 0.42, 14), seed + 2, PAPER_LIGHT, s * 0.01, outline=RED, w=s * 0.08),
         ink([(x + s * 0.3, y + s * 0.2), (x + s * 0.8, y + s * 0.7)], s * 0.08, seed + 3, amp=s * 0.004, color=RED, sharp=True)]
    return "\n".join(o)


@icon("trackfire", "burningtracks", "railfire")
def i_trackfire(x, y, s, seed):
    o = []
    for k in range(5):
        tx = x - s * 0.8 + k * s * 0.4
        o.append(ink([(tx, y + s * 0.15), (tx, y + s * 0.75)], s * 0.09, seed + k, amp=s * 0.004, color=BROWN, sharp=True))
    o.append(ink([(x - s, y + s * 0.3), (x + s, y + s * 0.3)], s * 0.08, seed + 10, amp=s * 0.004, color=STEEL, sharp=True))
    o.append(ink([(x - s, y + s * 0.6), (x + s, y + s * 0.6)], s * 0.08, seed + 11, amp=s * 0.004, color=STEEL, sharp=True))
    o.append(_flames(x, y + s * 0.3, s, seed + 20, 4, 0.9, 0.9))
    return "\n".join(o)


@icon("chair", "furniture", "burnfurniture", "chairfire")
def i_chair(x, y, s, seed):
    """A wooden chair going into the fire."""
    o = [_flames(x, y + s * 0.85, s, seed + 20, 4, 0.7, 1.0),
         rect(x - s * 0.45, y - s * 0.9, x - s * 0.2, y + s * 0.2, seed, BROWN, INK, s * 0.06, s * 0.01),
         rect(x - s * 0.5, y + s * 0.1, x + s * 0.45, y + s * 0.3, seed + 1, BROWN, INK, s * 0.06, s * 0.01),
         ink([(x - s * 0.4, y + s * 0.3), (x - s * 0.42, y + s * 0.8)], s * 0.08, seed + 2, amp=s * 0.004, color=BROWN, sharp=True),
         ink([(x + s * 0.35, y + s * 0.3), (x + s * 0.4, y + s * 0.8)], s * 0.08, seed + 3, amp=s * 0.004, color=BROWN, sharp=True),
         ink([(x - s * 0.45, y - s * 0.6), (x - s * 0.2, y - s * 0.6)], s * 0.05, seed + 4, amp=s * 0.003, sharp=True)]
    return "\n".join(o)


@icon("ox", "roast", "spit", "oxen")
def i_ox(x, y, s, seed):
    """An ox on a spit over a fire."""
    o = [_flames(x, y + s * 0.85, s, seed + 20, 3, 0.6, 0.8),
         ink([(x - s * 0.9, y + s * 0.85), (x - s * 0.75, y - s * 0.1)], s * 0.07, seed, amp=s * 0.004, color=BROWN, sharp=True),
         ink([(x + s * 0.9, y + s * 0.85), (x + s * 0.75, y - s * 0.1)], s * 0.07, seed + 1, amp=s * 0.004, color=BROWN, sharp=True),
         ink([(x - s * 0.95, y - s * 0.1), (x + s * 0.95, y - s * 0.1)], s * 0.06, seed + 2, amp=s * 0.004, sharp=True),
         blob(_P(x, y, s, [(-0.6, -0.35), (-0.3, -0.55), (0.35, -0.55), (0.65, -0.35), (0.6, 0.2), (0.3, 0.35), (-0.3, 0.35), (-0.6, 0.15)]), seed + 3, "#b5673f", s * 0.015, outline=INK, w=s * 0.07)]
    for k, dx in enumerate((-0.4, -0.15, 0.15, 0.4)):
        o.append(ink([(x + dx * s, y + s * 0.3), (x + dx * s + s * 0.05, y + s * 0.55)], s * 0.06, seed + 4 + k, amp=s * 0.003, color="#b5673f"))
    return "\n".join(o)


@icon("press", "printingpress", "printing")
def i_press(x, y, s, seed):
    o = [rect(x - s * 0.7, y - s * 0.95, x + s * 0.7, y - s * 0.65, seed, BROWN, INK, s * 0.06, s * 0.01),
         rect(x - s * 0.2, y - s * 0.65, x + s * 0.2, y - s * 0.1, seed + 1, DARK, INK, s * 0.06, s * 0.01),
         rect(x - s * 0.6, y - s * 0.1, x + s * 0.6, y + s * 0.15, seed + 2, DARK, INK, s * 0.06, s * 0.01),
         rect(x - s * 0.9, y + s * 0.15, x + s * 0.9, y + s * 0.4, seed + 3, BROWN, INK, s * 0.06, s * 0.01),
         rect(x - s * 0.5, y + s * 0.02, x + s * 0.5, y + s * 0.15, seed + 4, PAPER_LIGHT, INK, s * 0.04, s * 0.008),
         ink([(x + s * 0.2, y - s * 0.45), (x + s * 0.8, y - s * 0.55)], s * 0.08, seed + 5, amp=s * 0.004, sharp=True)]
    for k in range(3):
        o.append(ink([(x - s * 0.35, y + s * 0.05 + k * s * 0.035), (x + s * 0.35, y + s * 0.05 + k * s * 0.035)], s * 0.02, seed + 6 + k, amp=s * 0.002, color=INK_SOFT))
    for wx in (x - s * 0.7, x + s * 0.7):
        o.append(ink([(wx, y + s * 0.4), (wx, y + s * 0.9)], s * 0.08, seed + 10, amp=s * 0.004, color=BROWN, sharp=True))
    return "\n".join(o)


@icon("elephant")
def i_elephant(x, y, s, seed):
    grey = "#8f8a94"
    o = [blob(_P(x, y, s, [(-0.7, 0.4), (-0.75, -0.3), (-0.4, -0.6), (0.3, -0.6), (0.7, -0.3), (0.7, 0.4)]), seed, grey, s * 0.02, outline=INK, w=s * 0.08),
         blob(circle_pts(x + s * 0.6, y - s * 0.25, s * 0.42, 14), seed + 1, grey, s * 0.015, outline=INK, w=s * 0.07),
         blob(circle_pts(x + s * 0.45, y - s * 0.25, s * 0.3, 12, ry=s * 0.36), seed + 2, "#7f7a86", s * 0.012, outline=INK, w=s * 0.05),
         ink([(x + s * 0.9, y - s * 0.05), (x + s * 1.0, y + s * 0.4), (x + s * 0.85, y + s * 0.8)], s * 0.16, seed + 3, amp=s * 0.006, color=grey),
         ink([(x + s * 0.9, y - s * 0.05), (x + s * 1.0, y + s * 0.4), (x + s * 0.85, y + s * 0.8)], s * 0.05, seed + 4, amp=s * 0.006),
         ink([(x + s * 0.75, y + s * 0.05), (x + s * 0.95, y + s * 0.2)], s * 0.06, seed + 5, amp=s * 0.004, color=PAPER_LIGHT)]
    for k, dx in enumerate((-0.55, -0.2, 0.15, 0.5)):
        o.append(rect(x + dx * s - s * 0.1, y + s * 0.3, x + dx * s + s * 0.1, y + s * 0.85, seed + 6 + k, grey, INK, s * 0.05, s * 0.008))
    o.append(_dot(x + s * 0.72, y - s * 0.35, s * 0.05))
    return "\n".join(o)


@icon("wine", "frozenwine", "wineglass", "goblet")
def i_wine(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.6, -0.9), (0.6, -0.9), (0.5, -0.2), (0.15, 0.15), (-0.15, 0.15), (-0.5, -0.2)]), seed, "#cfe6f2", s * 0.012, outline=INK, w=s * 0.07),
         blob(_P(x, y, s, [(-0.55, -0.55), (0.55, -0.55), (0.48, -0.2), (0.15, 0.1), (-0.15, 0.1), (-0.48, -0.2)]), seed + 1, "#8a2a4a", s * 0.01),
         ink([(x, y + s * 0.15), (x, y + s * 0.7)], s * 0.08, seed + 2, amp=s * 0.004, sharp=True),
         ink([(x - s * 0.4, y + s * 0.75), (x + s * 0.4, y + s * 0.75)], s * 0.08, seed + 3, amp=s * 0.004, sharp=True)]
    for k in range(4):
        cx = x - s * 0.3 + k * s * 0.2
        o.append(ink([(cx, y - s * 0.5), (cx + s * 0.08, y - s * 0.25)], s * 0.04, seed + 4 + k, amp=s * 0.003, color=PAPER_LIGHT, opacity=0.9))
    o.append(_snowline(x - s * 0.6, x + s * 0.6, y - s * 0.9, s, seed + 10))
    return "\n".join(o)


@icon("icebed", "bedofice", "icefurniture")
def i_icebed(x, y, s, seed):
    o = [rect(x - s * 0.95, y - s * 0.1, x + s * 0.95, y + s * 0.4, seed, ICE, INK, s * 0.07, s * 0.012),
         rect(x - s * 0.95, y - s * 0.75, x - s * 0.7, y + 0.6 * s, seed + 1, ICE, INK, s * 0.06, s * 0.01),
         rect(x + s * 0.7, y - s * 0.45, x + s * 0.95, y + 0.6 * s, seed + 2, ICE, INK, s * 0.06, s * 0.01),
         rect(x - s * 0.65, y - s * 0.35, x - s * 0.1, y - s * 0.1, seed + 3, "#e7f2f7", INK, s * 0.05, s * 0.01)]
    for k in range(3):
        o.append(ink([(x - s * 0.6 + k * s * 0.5, y + s * 0.0), (x - s * 0.4 + k * s * 0.5, y + s * 0.3)], s * 0.03, seed + 4 + k, amp=s * 0.003, color="#9fc3d6"))
    return "\n".join(o)


@icon("orange", "oranges", "citrus", "orangejuice")
def i_orange(x, y, s, seed):
    o = [blob(circle_pts(x, y + s * 0.1, s * 0.75, 18), seed, "#f0913a", s * 0.02, outline=INK, w=s * 0.08),
         blob(_P(x, y, s, [(-0.05, -0.6), (0.35, -0.95), (0.55, -0.7), (0.15, -0.55)]), seed + 1, GREEN, s * 0.012, outline=INK, w=s * 0.06),
         _dot(x - s * 0.2, y - s * 0.1, s * 0.05, "#c9701f"), _dot(x + s * 0.25, y + s * 0.3, s * 0.05, "#c9701f")]
    o.append(_snowline(x - s * 0.55, x + s * 0.55, y - s * 0.5, s, seed + 5))
    o.append(blob(_P(x, y, s, [(-0.1, 0.85), (0.1, 0.85), (0.0, 1.05)]), seed + 6, ICE, s * 0.006, outline=INK, w=s * 0.04))
    return "\n".join(o)


@icon("candle", "candlelight")
def i_candle(x, y, s, seed):
    o = [rect(x - s * 0.22, y - s * 0.2, x + s * 0.22, y + s * 0.8, seed, PAPER_LIGHT, INK, s * 0.07, s * 0.012),
         rect(x - s * 0.5, y + s * 0.75, x + s * 0.5, y + s * 0.9, seed + 1, GOLD, INK, s * 0.05, s * 0.01),
         ink([(x, y - s * 0.2), (x, y - s * 0.4)], s * 0.05, seed + 2, amp=s * 0.003, sharp=True),
         blob(_P(x, y, s, [(-0.2, -0.4), (-0.12, -0.7), (0.0, -0.95), (0.12, -0.7), (0.2, -0.4)]), seed + 3, FIRE, s * 0.015, outline=INK, w=s * 0.05),
         blob(_P(x, y, s, [(-0.08, -0.42), (0.0, -0.7), (0.08, -0.42)]), seed + 4, YELLOW, s * 0.008)]
    return "\n".join(o)


@icon("gondola", "gondolastuck")
def i_gondola(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-1.0, -0.2), (-0.8, 0.2), (0.8, 0.2), (1.0, -0.25), (0.7, 0.0), (-0.7, 0.0)]), seed, DARK, s * 0.015, outline=INK, w=s * 0.07),
         ink([(x - s * 0.95, y - s * 0.2), (x - s * 1.0, y - s * 0.5)], s * 0.06, seed + 1, amp=s * 0.004, sharp=True),
         blob(_P(x, y, s, [(-1.0, 0.3), (1.0, 0.3), (1.0, 0.6), (-1.0, 0.6)]), seed + 2, ICE, s * 0.01, outline=INK, w=s * 0.05, sharp=True)]
    for k in range(3):
        o.append(ink([(x - s * 0.6 + k * s * 0.5, y + s * 0.35), (x - s * 0.3 + k * s * 0.5, y + s * 0.55)], s * 0.03, seed + 3 + k, amp=s * 0.003, color="#9fc3d6"))
    return "\n".join(o)


@icon("thermometer", "thermo")
def i_thermometer(x, y, s, seed):
    o = [rect(x - s * 0.2, y - s * 0.95, x + s * 0.2, y + s * 0.35, seed, PAPER_LIGHT, INK, s * 0.07, s * 0.012),
         blob(circle_pts(x, y + s * 0.6, s * 0.38, 16), seed + 1, RED, s * 0.012, outline=INK, w=s * 0.07),
         rect(x - s * 0.09, y - s * 0.1, x + s * 0.09, y + s * 0.4, seed + 2, RED, None, 0, s * 0.006)]
    for k in range(5):
        o.append(ink([(x + s * 0.2, y - s * 0.8 + k * s * 0.22), (x + s * 0.38, y - s * 0.8 + k * s * 0.22)], s * 0.04, seed + 3 + k, amp=s * 0.003, sharp=True))
    return "\n".join(o)
