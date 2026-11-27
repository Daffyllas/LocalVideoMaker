# -*- coding: utf-8 -*-
"""Ambient life: what a place does when nobody is doing anything.

Counted on a real script: of 60 beats, 15 had a `[world]` line and 45 had a
background in which not one pixel moved for the whole beat. The character
breathed and everything behind him was a photograph. That is the single
loudest reason our frames read as static next to reference footage - and in
that footage only 2 to 6 percent of the frame changes per frame. It is not
big animation back there. It is grass, snow, smoke and a bird.

So this is a property of the PLACE, not something a script asks for. A field
always has grass moving. A fire always throws embers. Snow always drifts.
Nothing has to be typed and every script already written gets it.

Everything here is closed form in `gt`, the clock that runs across beats.
Beats render out of order in separate processes, so anything that needed to
know what the last frame did could never be made to agree with itself. Given
a time, these say where every mote is, and they would give the same answer
if the frames were rendered backwards.
"""

import math
import random

LIFE = [True]                      # the master switch, for an honest A/B


def _r(seed):
    return random.Random(seed)


def _wrap(v, lo, hi):
    return lo + (v - lo) % (hi - lo)


# --------------------------------------------------------------- elements
def motes(n, gt, DW, DH, seed, y0, y1, vx, vy, r0, r1, colour, op, wob=0.0):
    """Drifting specks: dust, snow, seeds, ash. Wrapped, so they never run out."""
    rr, out = _r(seed), []
    span = DW * 1.6
    for i in range(n):
        px, py = rr.uniform(-DW * 0.3, DW * 1.3), rr.uniform(y0, y1)
        ph, sp = rr.uniform(0, 6.283), rr.uniform(0.6, 1.4)
        x = _wrap(px + gt * vx * sp, -DW * 0.3, -DW * 0.3 + span)
        y = _wrap(py + gt * vy * sp, y0, y1)
        if wob:
            x += math.sin(gt * 1.7 * sp + ph) * wob
            y += math.cos(gt * 1.1 * sp + ph) * wob * 0.5
        rad = rr.uniform(r0, r1)
        out.append('<circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" opacity="%.2f"/>'
                   % (x, y, rad, colour, op * rr.uniform(0.6, 1.0)))
    return out


def sway(n, gt, DW, gy, seed, colour, h0, h1, amp, keep_clear=None):
    """Grass and reeds: a tuft is three blades that lean together."""
    rr, out = _r(seed), []
    for i in range(n):
        x = rr.uniform(-DW * 0.05, DW * 1.05)
        if keep_clear and keep_clear[0] < x < keep_clear[1]:
            continue
        base = gy + rr.uniform(-6, 26)
        hgt = rr.uniform(h0, h1)
        ph = rr.uniform(0, 6.283)
        lean = math.sin(gt * 1.25 + ph) * amp + math.sin(gt * 3.1 + ph * 2) * amp * 0.25
        for k in (-1, 0, 1):
            bx = x + k * hgt * 0.13
            tip = bx + lean * (1.0 + k * 0.25)
            out.append('<path d="M%.1f,%.1f Q%.1f,%.1f %.1f,%.1f" stroke="%s" stroke-width="%.1f" fill="none" stroke-linecap="round" opacity="%.2f"/>'
                       % (bx, base, bx + lean * 0.45, base - hgt * 0.6, tip, base - hgt,
                          colour, max(1.4, hgt * 0.055), rr.uniform(0.45, 0.8)))
    return out


def birds(n, gt, DW, DH, seed, colour="#6a6a72"):
    """Two or three, very far away, very slow. The oldest trick there is."""
    rr, out = _r(seed), []
    for i in range(n):
        y = rr.uniform(DH * 0.10, DH * 0.30)
        sp = rr.uniform(9.0, 16.0) * (1 if rr.random() < 0.6 else -1)
        x = _wrap(rr.uniform(0, DW) + gt * sp, -DW * 0.15, DW * 1.15)
        s = rr.uniform(4.0, 7.5)
        f = math.sin(gt * 4.4 + i * 1.7) * 0.45 + 0.55      # the wing beat
        out.append('<path d="M%.1f,%.1f q%.1f,%.1f %.1f,0 M%.1f,%.1f q%.1f,%.1f %.1f,0" stroke="%s" stroke-width="1.6" fill="none" opacity="0.5"/>'
                   % (x - s * 2, y, s, -s * f, s * 2, x, y, s, -s * f, s * 2, colour))
    return out


def smoke(gt, x, y, seed, colour="#cfc7ba", n=7, rise=26.0, spread=16.0, op=0.32):
    """A wisp: puffs that rise, widen and fade. Fire, a hut, a chimney."""
    rr, out = _r(seed), []
    for i in range(n):
        ph = i / float(n)
        u = (gt * 0.22 + ph) % 1.0                 # 0 at the source, 1 gone
        yy = y - u * rise * 3.2
        xx = x + math.sin(u * 3.0 + rr.uniform(0, 3)) * spread * u + rr.uniform(-3, 3)
        rad = 5.0 + u * 22.0
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.3f"/>'
                   % (xx, yy, rad, colour, op * (1.0 - u) ** 1.4))
    return out


def shimmer(n, gt, DW, seed, y0, y1, colour="#ffffff", op=0.30):
    """Light moving on water: short dashes that slide and breathe."""
    rr, out = _r(seed), []
    for i in range(n):
        y = rr.uniform(y0, y1)
        ph = rr.uniform(0, 6.283)
        x = _wrap(rr.uniform(0, DW) + gt * rr.uniform(3, 9), -60, DW + 60)
        w = rr.uniform(16, 52) * (0.6 + 0.4 * math.sin(gt * 1.6 + ph))
        out.append('<path d="M%.1f,%.1f q%.1f,%.1f %.1f,0" stroke="%s" stroke-width="2.2" fill="none" opacity="%.2f" stroke-linecap="round"/>'
                   % (x, y, w * 0.5, -3.0, w, colour, op * (0.5 + 0.5 * math.sin(gt * 2.1 + ph))))
    return out


def streaks(n, gt, DW, DH, seed, colour="#ffffff", op=0.22):
    """Wind, drawn. Long thin dashes travelling fast across the frame."""
    rr, out = _r(seed), []
    for i in range(n):
        y = rr.uniform(0, DH * 0.92)
        sp = rr.uniform(150, 340)
        x = _wrap(rr.uniform(-DW, DW) + gt * sp, -DW * 0.4, DW * 1.4)
        ln = rr.uniform(40, 150)
        out.append('<path d="M%.1f,%.1f h%.1f" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
                   % (x, y, ln, colour, rr.uniform(1.2, 2.4), op * rr.uniform(0.5, 1.0)))
    return out


# ------------------------------------------------------------ the places
# back  drawn behind the people; front  drawn in front of them
def _steppe(gt, DW, DH, gy, s, clear):
    back = (birds(3, gt, DW, DH, s + 11)
            + sway(54, gt, DW, gy, s + 12, "#7f9460", 18, 46, 12.0, clear))
    front = motes(44, gt, DW, DH, s + 13, gy - DH * 0.34, gy + 16, 16, -6, 1.6, 4.2, "#c8b98a", 0.55, wob=12)
    return back, front


def _cold(gt, DW, DH, gy, s, clear):
    back = (streaks(16, gt, DW, DH, s + 21, "#ffffff", 0.20)
            + motes(150, gt, DW, DH, s + 22, -DH * 0.1, DH * 1.05, 40, 30, 1.8, 4.0, "#ffffff", 0.80, wob=16))
    front = motes(70, gt, DW, DH, s + 23, -DH * 0.1, DH * 1.1, 74, 52, 3.2, 7.5, "#ffffff", 0.85, wob=24)
    return back, front


def _river(gt, DW, DH, gy, s, clear):
    back = (birds(2, gt, DW, DH, s + 31)
            + shimmer(34, gt, DW, s + 32, gy - DH * 0.17, gy - DH * 0.01, op=0.42)
            + sway(40, gt, DW, gy, s + 33, "#6f8f5d", 20, 52, 13.0, clear))
    front = motes(34, gt, DW, DH, s + 34, gy - DH * 0.28, gy + 12, 13, -5, 1.5, 3.6, "#d4c894", 0.5, wob=12)
    return back, front


def _fire(gt, DW, DH, gy, s, clear):
    fx = DW * 0.5
    back = smoke(gt, fx, gy - DH * 0.06, s + 41, "#8d8578", n=8, rise=34, spread=26, op=0.22)
    front = (motes(52, gt, DW, DH, s + 42, gy - DH * 0.60, gy, 8, -38, 1.6, 4.0, "#ffbe6a", 0.9, wob=15)
             + motes(26, gt, DW, DH, s + 43, gy - DH * 0.40, gy, -9, -27, 1.3, 3.0, "#ff8a4a", 0.8, wob=12))
    return back, front


def _hut(gt, DW, DH, gy, s, clear):
    back = smoke(gt, DW * 0.5, gy - DH * 0.30, s + 51, "#b6a894", n=6, rise=20, spread=13, op=0.16)
    front = motes(46, gt, DW, DH, s + 52, DH * 0.1, gy, 7, -8, 1.5, 3.8, "#ffe0aa", 0.5, wob=13)
    return back, front


def _indoor(gt, DW, DH, gy, s, clear):
    front = motes(38, gt, DW, DH, s + 61, DH * 0.05, gy, 6, -7, 1.4, 3.4, "#ffeec9", 0.45, wob=11)
    return [], front


def _forest(gt, DW, DH, gy, s, clear):
    back = sway(46, gt, DW, gy, s + 71, "#5f7a4a", 22, 56, 11.0, clear)
    front = motes(34, gt, DW, DH, s + 72, DH * 0.05, gy + 10, 11, 20, 2.4, 5.2, "#8a7a4a", 0.55, wob=18)
    return back, front


PLACES = {
    "steppe": _steppe, "field": _steppe, "park": _steppe, "farm": _steppe,
    "village": _steppe, "campsite": _steppe, "outside": _steppe, "mountain": _steppe,
    "steppedusk": _steppe,
    "coldsteppe": _cold, "snow": _cold,
    "riverbank": _river, "creek": _river, "beach": _river,
    "nightfire": _fire, "shelterfire": _fire,
    "bonehut": _hut, "cave": _hut,
    "forest": _forest,
    "bed": _indoor, "living": _indoor, "desk": _indoor, "kitchen": _indoor, "office": _indoor,
}

FLAT = {"card", "black", "explain", "anatomy", "white", "grid", "chart"}


def of(bg, diagram=False):
    if not LIFE[0] or diagram:
        return None
    bg = str(bg or "").lower()
    if bg in FLAT:
        return None
    return PLACES.get(bg)


def build(bg, gt, DW, DH, gy, seed, diagram=False, clear=None, night=False):
    """-> (svg behind the people, svg in front of them). Both may be empty."""
    fn = of(bg, diagram)
    if fn is None:
        return "", ""
    back, front = fn(float(gt), float(DW), float(DH), float(gy), int(seed) & 0x7fffffff, clear)
    if night and fn is not _fire:
        back = back[:max(0, len(back) // 2)]          # less of everything in the dark
        front = front[:max(0, len(front) // 2)]
    return "".join(back), "".join(front)
