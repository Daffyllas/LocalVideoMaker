# -*- coding: utf-8 -*-
"""Objects for the pleasure pack: a bone flute, music notes, a log drum,
beer, dice made of ankle bones, Senet and the Royal Game of Ur, a clay
tablet, cave art, a censor bar, a figurine behind a sparkle, a crocodile,
sunglasses, a club, a hot spring and a sheaf of grain.

Same contract as inkline_icons: fn(x, y, s, seed) -> svg, centred at (x, y)
in a box 2s wide and 2s tall. Words: vm/pack_pleasure.py.
"""
import math
from inkline import ink, blob, rect, circle_pts, INK, PAPER_LIGHT, RED
from inkline_art import icon, YELLOW, GREEN, BLUE, PINK
from inkline_icons import _P, _dot

BONE, WOOD, WOOD_D = "#efe6cf", "#a8743f", "#7a5028"
BEER, FOAM, CLAY, CLAY_D = "#c98d32", "#f6ecd2", "#c47a4a", "#8a4a28"
OCHRE, ROCK, ROCK_D = "#c8452e", "#d9c7a4", "#b59c74"
GOLD = "#e0b64a"


def _bone_bar(x0, y0, x1, y1, s, seed):
    return (ink([(x0, y0), (x1, y1)], s * 0.2, seed, amp=s * 0.004, color=INK)
            + ink([(x0, y0), (x1, y1)], s * 0.13, seed + 1, amp=s * 0.004, color=BONE)
            + blob(circle_pts(x0, y0, s * 0.14, 10), seed + 2, BONE, s * 0.005, outline=INK, w=s * 0.04)
            + blob(circle_pts(x1, y1, s * 0.14, 10), seed + 3, BONE, s * 0.005, outline=INK, w=s * 0.04))


@icon("flute", "boneflute")
def i_flute(x, y, s, seed):
    o = [_bone_bar(x - s * 0.85, y + s * 0.35, x + s * 0.85, y - s * 0.35, s, seed)]
    for j in range(5):
        u = -0.45 + j * 0.22
        o.append(_dot(x + u * s, y - u * s * 0.41, s * 0.045))
    return "\n".join(o)


def _quaver(x, y, s, seed, col):
    return (blob(circle_pts(x, y, s * 0.16, 10, ry=s * 0.12), seed, col, s * 0.005)
            + ink([(x + s * 0.14, y), (x + s * 0.14, y - s * 0.6), (x + s * 0.36, y - s * 0.42)], s * 0.06, seed + 1, amp=s * 0.004, color=col))


@icon("notes", "melody", "song", "tune")
def i_notes(x, y, s, seed):
    return "\n".join([_quaver(x - s * 0.5, y + s * 0.35, s, seed, "#3f8f93"),
                      _quaver(x + s * 0.1, y + s * 0.1, s * 1.2, seed + 5, "#d9744f"),
                      _quaver(x + s * 0.55, y + s * 0.45, s * 0.9, seed + 9, "#6b7fc4")])


@icon("drumlog", "drums", "rhythm")
def i_drumlog(x, y, s, seed):
    o = [rect(x - s * 0.9, y - s * 0.1, x + s * 0.6, y + s * 0.55, seed, WOOD, INK, s * 0.07, s * 0.01),
         blob(circle_pts(x + s * 0.6, y + s * 0.22, s * 0.16, 12, ry=s * 0.33), seed + 1, WOOD_D, s * 0.006, outline=INK, w=s * 0.06)]
    for j in range(3):
        o.append(ink([(x - s * 0.8 + j * s * 0.4, y + s * 0.05), (x - s * 0.7 + j * s * 0.4, y + s * 0.4)], s * 0.03, seed + 4 + j, amp=s * 0.004, color=WOOD_D))
    o.append(_bone_bar(x - s * 0.5, y - s * 0.3, x + s * 0.1, y - s * 0.85, s * 0.7, seed + 10))
    o.append(_bone_bar(x + s * 0.1, y - s * 0.25, x + s * 0.7, y - s * 0.8, s * 0.7, seed + 14))
    return "\n".join(o)


def _pot(x, y, s, seed, col=CLAY):
    return blob(_P(x, y, s, [(-0.45, -0.75), (0.45, -0.75), (0.55, -0.55), (0.8, -0.1), (0.7, 0.45), (0.35, 0.8), (-0.35, 0.8), (-0.7, 0.45), (-0.8, -0.1), (-0.55, -0.55)]),
                seed, col, s * 0.01, outline=INK, w=s * 0.07)


@icon("beerpot", "beer", "booze", "brew", "ale")
def i_beerpot(x, y, s, seed):
    o = [_pot(x, y + s * 0.1, s, seed),
         ink([(x - s * 0.6, y + s * 0.2), (x + s * 0.6, y + s * 0.2)], s * 0.05, seed + 1, amp=s * 0.005, color=CLAY_D)]
    o.append(blob(_P(x, y + s * 0.1, s, [(-0.46, -0.75), (0.46, -0.75), (0.4, -0.62), (-0.4, -0.62)]), seed + 2, BEER, s * 0.005))
    for j in range(4):
        bx, by = x + (-0.3 + j * 0.2) * s, y - (0.8 + 0.18 * (j % 2)) * s
        o.append(blob(circle_pts(bx, by, s * (0.08 + 0.03 * (j % 2)), 8), seed + 5 + j, FOAM, s * 0.004, outline=INK, w=s * 0.03))
    return "\n".join(o)


@icon("beerbowl", "porridge", "beerporridge")
def i_beerbowl(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.9, -0.2), (0.9, -0.2), (0.7, 0.3), (0.3, 0.55), (-0.3, 0.55), (-0.7, 0.3)]), seed, WOOD, s * 0.01, outline=INK, w=s * 0.07),
         blob(_P(x, y, s, [(-0.84, -0.25), (0.84, -0.25), (0.7, -0.05), (-0.7, -0.05)]), seed + 1, BEER, s * 0.006)]
    for j in range(5):
        o.append(blob(circle_pts(x + (-0.6 + j * 0.3) * s, y - s * 0.22, s * 0.09, 8), seed + 3 + j, "#e8d6a8", s * 0.004, outline=INK, w=s * 0.025))
    return "\n".join(o)


@icon("jar", "pottery", "claypot", "cocktail")
def i_jar(x, y, s, seed):
    o = [_pot(x, y + s * 0.05, s * 1.05, seed, "#d9a06a")]
    for j in range(2):
        yy = y - s * 0.2 + j * s * 0.35
        pts = [(x - s * 0.7 + k * s * 0.14, yy + (s * 0.08 if k % 2 else -s * 0.08)) for k in range(11)]
        o.append(ink(pts, s * 0.05, seed + 3 + j, amp=s * 0.004, color=CLAY_D))
    return "\n".join(o)


def _ankle(x, y, s, seed, rot):
    pts = [(-0.3, -0.15), (-0.12, -0.24), (0.05, -0.15), (0.3, -0.22), (0.32, 0.18), (0.08, 0.24), (-0.1, 0.14), (-0.32, 0.2)]
    c, sn = math.cos(rot), math.sin(rot)
    q = [(x + (px * c - py * sn) * s, y + (px * sn + py * c) * s) for px, py in pts]
    return blob(q, seed, BONE, s * 0.005, outline=INK, w=s * 0.05)


@icon("knucklebone", "dice", "knucklebones", "gambling", "gamble")
def i_knuckle(x, y, s, seed):
    return "\n".join([_ankle(x - s * 0.45, y + s * 0.3, s * 1.2, seed, 0.3), _ankle(x + s * 0.4, y + s * 0.1, s * 1.2, seed + 1, -0.5),
                      _ankle(x - s * 0.05, y - s * 0.4, s * 1.1, seed + 2, 1.1)])


def _board(x, y, s, seed, cols, rows, holes=()):
    w, h = s * 0.95, s * 0.95 * rows / cols
    o = [rect(x - w, y - h, x + w, y + h, seed, "#d9b27a", INK, s * 0.07, s * 0.008)]
    cw, ch = 2 * w / cols, 2 * h / rows
    for i in range(1, cols):
        o.append(ink([(x - w + i * cw, y - h), (x - w + i * cw, y + h)], s * 0.025, seed + i, amp=s * 0.002, color=WOOD_D))
    for j in range(1, rows):
        o.append(ink([(x - w, y - h + j * ch), (x + w, y - h + j * ch)], s * 0.025, seed + 40 + j, amp=s * 0.002, color=WOOD_D))
    return o, (w, h, cw, ch)


@icon("senet", "boardgame", "gameboard")
def i_senet(x, y, s, seed):
    o, (w, h, cw, ch) = _board(x, y + s * 0.1, s, seed, 10, 3)
    for k, (i, j) in enumerate(((1, 0), (3, 0), (5, 1), (6, 2), (8, 1))):
        px_, py_ = x - w + (i + 0.5) * cw, y + s * 0.1 - h + (j + 0.5) * ch
        o.append(blob([(px_ - cw * 0.3, py_ + ch * 0.3), (px_ + cw * 0.3, py_ + ch * 0.3), (px_, py_ - ch * 0.45)], seed + 60 + k, "#3b3a44" if k % 2 else PAPER_LIGHT, s * 0.004, outline=INK, w=s * 0.03))
    return "\n".join(o)


@icon("urgame", "ur", "royalgameofur")
def i_ur(x, y, s, seed):
    o, (w, h, cw, ch) = _board(x, y, s, seed, 8, 3)
    for (i, j) in ((0, 0), (0, 2), (3, 1), (6, 0), (6, 2)):
        px_, py_ = x - w + (i + 0.5) * cw, y - h + (j + 0.5) * ch
        for k in range(8):
            a = k * math.pi / 4
            o.append(ink([(px_, py_), (px_ + math.cos(a) * cw * 0.34, py_ + math.sin(a) * ch * 0.34)], s * 0.04, seed + 70 + k, amp=s * 0.002, color=RED))
        o.append(_dot(px_, py_, s * 0.04, BLUE))
    return "\n".join(o)


@icon("claytablet", "cuneiform", "claytablets")
def i_tablet(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.6, -0.85), (0.6, -0.85), (0.68, 0.8), (-0.62, 0.85)]), seed, "#c89f6e", s * 0.02, outline=INK, w=s * 0.07)]
    for j in range(6):
        yy = y - s * 0.6 + j * s * 0.26
        for i in range(5):
            xx = x - s * 0.45 + i * s * 0.22 + (s * 0.06 if j % 2 else 0)
            o.append(blob([(xx, yy - s * 0.05), (xx + s * 0.1, yy), (xx, yy + s * 0.05)], seed + 10 * j + i, "#7a5028", s * 0.002))
    return "\n".join(o)


def _hand(x, y, s, seed, col, fill=None, w=0.05):
    pts = [(-0.35, 0.8), (-0.4, 0.1), (-0.72, -0.25), (-0.62, -0.35), (-0.32, -0.1), (-0.3, -0.75), (-0.18, -0.78), (-0.1, -0.2),
           (-0.05, -0.92), (0.08, -0.92), (0.1, -0.2), (0.2, -0.82), (0.32, -0.8), (0.26, -0.12), (0.42, -0.6), (0.54, -0.55), (0.4, 0.15), (0.35, 0.8)]
    q = _P(x, y, s, pts)
    if fill:
        return blob(q, seed, fill, s * 0.01, opacity=0.9)
    return ink(q + q[:1], s * w, seed, amp=s * 0.006, color=col)


@icon("handprint", "handstencil", "handprints", "stencil")
def i_handprint(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.95, -0.8), (0.9, -0.95), (0.95, 0.85), (-0.9, 0.95)]), seed, ROCK, s * 0.04, outline=None)]
    for j in range(40):
        a = j * 2.4
        d = 0.55 + 0.35 * ((j * 37) % 11) / 11
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.7"/>' % (x + math.cos(a) * d * s * 0.8, y + math.sin(a) * d * s * 0.9, s * 0.03, OCHRE))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.3"/>' % (x, y, s * 0.85, OCHRE))
    o.append(_hand(x, y, s * 0.95, seed + 3, OCHRE, fill=ROCK))
    return "\n".join(o)


@icon("pigpaint", "pig", "cavepig")
def i_pig(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.95, -0.85), (0.95, -0.8), (0.9, 0.9), (-0.95, 0.85)]), seed, ROCK, s * 0.04)]
    body = _P(x, y, s, [(-0.7, -0.05), (-0.4, -0.4), (0.2, -0.45), (0.55, -0.3), (0.8, -0.1), (0.85, 0.05), (0.6, 0.15), (0.4, 0.3), (-0.4, 0.3), (-0.72, 0.15)])
    o.append(blob(body, seed + 1, OCHRE, s * 0.02, opacity=0.85))
    for lx in (-0.45, -0.25, 0.25, 0.45):
        o.append(ink(_P(x, y, s, [(lx, 0.25), (lx - 0.03, 0.6)]), s * 0.07, seed + 5, amp=s * 0.005, color=OCHRE))
    for j in range(4):
        o.append(ink(_P(x, y, s, [(-0.3 + j * 0.18, -0.42), (-0.28 + j * 0.18, -0.58)]), s * 0.04, seed + 9 + j, amp=s * 0.004, color=OCHRE))
    o.append(_dot(x + s * 0.6, y - s * 0.12, s * 0.035, INK))
    return "\n".join(o)


@icon("caveart", "lascaux", "cavepainting", "horses")
def i_caveart(x, y, s, seed):
    o = [blob(_P(x, y, s, [(-0.95, -0.85), (0.95, -0.8), (0.9, 0.9), (-0.95, 0.85)]), seed, ROCK, s * 0.04)]

    def horse(hx, hy, k, col):
        pts = _P(hx, hy, s * k, [(-0.5, 0), (-0.3, -0.18), (0.25, -0.2), (0.45, -0.45), (0.62, -0.42), (0.55, -0.1), (0.45, 0.1), (-0.45, 0.12)])
        r = [blob(pts, seed + int(hx), col, s * 0.01, opacity=0.9)]
        for lx in (-0.38, -0.2, 0.2, 0.36):
            r.append(ink(_P(hx, hy, s * k, [(lx, 0.1), (lx, 0.45)]), s * 0.05 * k, seed + 3, amp=s * 0.004, color=col))
        return "".join(r)
    o.append(horse(x - s * 0.3, y - s * 0.3, 1.0, "#3b2e26"))
    o.append(horse(x + s * 0.25, y + s * 0.35, 0.9, OCHRE))
    o.append(horse(x - s * 0.45, y + s * 0.45, 0.6, "#c9a227"))
    return "\n".join(o)


@icon("censor", "censored", "censorbar")
def i_censor(x, y, s, seed):
    o = [rect(x - s * 0.95, y - s * 0.3, x + s * 0.95, y + s * 0.3, seed, "#111114", INK, s * 0.03, s * 0.004)]
    o.append(rect(x - s * 0.95, y - s * 0.3, x + s * 0.95, y + s * 0.3, seed + 1, "none", "#e0563f", s * 0.05, s * 0.004))
    return "\n".join(o)


@icon("venus", "figurine")
def i_venus(x, y, s, seed):
    o = [blob(_P(x, y, s, [(0, -0.9), (0.18, -0.75), (0.2, -0.5), (0.5, -0.25), (0.55, 0.1), (0.35, 0.45), (0.18, 0.85), (-0.18, 0.85), (-0.35, 0.45), (-0.55, 0.1), (-0.5, -0.25), (-0.2, -0.5), (-0.18, -0.75)]),
              seed, "#efe0bf", s * 0.01, outline=INK, w=s * 0.06)]
    # the sparkle that hides most of it
    for j in range(8):
        a = j * math.pi / 4
        L = s * (0.8 if j % 2 == 0 else 0.45)
        o.append(blob([(x + math.cos(a - 0.12) * s * 0.12, y + math.sin(a - 0.12) * s * 0.12), (x + math.cos(a) * L, y + math.sin(a) * L),
                       (x + math.cos(a + 0.12) * s * 0.12, y + math.sin(a + 0.12) * s * 0.12)], seed + 10 + j, "#fff6c8", s * 0.004, outline=GOLD, w=s * 0.03))
    o.append(blob(circle_pts(x, y, s * 0.3, 16), seed + 30, "#fffbe6", s * 0.004, opacity=0.95))
    return "\n".join(o)


@icon("crocodile", "croc", "dung")
def i_croc(x, y, s, seed):
    body = _P(x, y, s, [(-0.95, 0.1), (-0.6, -0.05), (-0.2, -0.2), (0.3, -0.2), (0.55, -0.12), (0.95, -0.02), (0.95, 0.12), (0.55, 0.14), (0.3, 0.3), (-0.2, 0.3), (-0.6, 0.2)])
    o = [blob(body, seed, GREEN, s * 0.01, outline=INK, w=s * 0.06)]
    for j in range(6):
        xx = x + (-0.5 + j * 0.16) * s
        o.append(blob([(xx - s * 0.05, y - s * 0.18), (xx, y - s * 0.3), (xx + s * 0.05, y - s * 0.18)], seed + 3 + j, "#3f7a4a", s * 0.003))
    o.append(ink(_P(x, y, s, [(0.55, 0.03), (0.95, 0.04)]), s * 0.03, seed + 12, amp=s * 0.003))
    o.append(blob(circle_pts(x + s * 0.5, y - s * 0.24, s * 0.08, 8), seed + 13, "#fff", s * 0.003, outline=INK, w=s * 0.03))
    o.append(_dot(x + s * 0.52, y - s * 0.24, s * 0.035))
    for lx in (-0.35, 0.2):
        o.append(ink(_P(x, y, s, [(lx, 0.28), (lx - 0.08, 0.5)]), s * 0.08, seed + 20, amp=s * 0.004, color=GREEN))
    return "\n".join(o)


@icon("sunglasses", "shades")
def i_shades(x, y, s, seed):
    o = []
    for side in (-1, 1):
        o.append(blob(circle_pts(x + side * s * 0.45, y, s * 0.38, 14, ry=s * 0.28), seed + side, "#25222a", s * 0.005, outline=INK, w=s * 0.05))
        o.append(ink([(x + side * s * 0.6, y - s * 0.12), (x + side * s * 0.45, y - s * 0.18)], s * 0.05, seed + 5 + side, amp=s * 0.002, color="#fff", opacity=0.7))
    o.append(ink([(x - s * 0.1, y - s * 0.08), (x + s * 0.1, y - s * 0.08)], s * 0.06, seed + 9, amp=s * 0.003))
    return "\n".join(o)


@icon("club", "cudgel")
def i_club(x, y, s, seed):
    pts = _P(x, y, s, [(-0.85, 0.75), (-0.7, 0.85), (0.2, -0.1), (0.55, -0.35), (0.8, -0.8), (0.45, -0.85), (0.1, -0.5), (-0.1, -0.2)])
    return blob(pts, seed, WOOD, s * 0.015, outline=INK, w=s * 0.07) + ink(_P(x, y, s, [(0.3, -0.5), (0.45, -0.6)]), s * 0.04, seed + 2, amp=s * 0.003, color=WOOD_D)


@icon("hotspring", "bath", "spa", "steam", "soak")
def i_spring(x, y, s, seed):
    o = [blob(circle_pts(x, y + s * 0.35, s * 0.95, 20, ry=s * 0.4), seed, "#9c8f7c", s * 0.01, outline=INK, w=s * 0.06),
         blob(circle_pts(x, y + s * 0.3, s * 0.8, 20, ry=s * 0.28), seed + 1, "#8fc3df", s * 0.008)]
    for j in range(3):
        xx = x + (j - 1) * s * 0.4
        o.append(ink([(xx, y), (xx + s * 0.12, y - s * 0.3), (xx - s * 0.08, y - s * 0.6), (xx + s * 0.06, y - s * 0.85)], s * 0.07, seed + 5 + j, amp=s * 0.005, color="#ffffff", opacity=0.85))
    return "\n".join(o)


@icon("grain", "sheaf", "barley")
def i_grain(x, y, s, seed):
    o = []
    for j in range(7):
        a = -0.5 + j * 0.17
        tx, ty = x + math.sin(a) * s * 0.8, y - math.cos(a) * s * 0.75
        o.append(ink([(x, y + s * 0.85), (tx, ty)], s * 0.05, seed + j, amp=s * 0.004, color="#b89a3e"))
        o.append(blob(circle_pts(tx, ty - s * 0.1, s * 0.08, 8, ry=s * 0.2), seed + 10 + j, GOLD, s * 0.004, outline=INK, w=s * 0.025))
    o.append(ink([(x - s * 0.18, y + s * 0.3), (x + s * 0.18, y + s * 0.3)], s * 0.08, seed + 30, amp=s * 0.003, color=WOOD_D))
    return "\n".join(o)
