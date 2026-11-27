# -*- coding: utf-8 -*-
"""The look pass: what a colourist and a lighting artist do after the drawing.

Nothing in here draws anything. It takes the picture the renderer already
made and does the four things that separate a frame that reads as a diagram
from a frame that reads as a shot:

  depth   things far away go pale, flat and low-contrast; things near the
          camera go dark and sharp. Measured off real reference: local
          contrast nearly DOUBLES from the far band to the near band, and
          the foreground carries the darkest values. Our frames had the far
          mountains at exactly the same saturation as the foreground grass,
          which is the single loudest "amateur" tell in the whole picture.

  grade   one palette per place, so a scene is cold or warm rather than a
          bag of independent colours. Snow is blue-grey with one warm
          accent; firelight is orange with cold edges.

  key     one light, in one place, that everything agrees about.

  vignette  the frame's own edges, so the eye goes where the shot is.

Depth is done in SVG, between the scenery and the cast, because that is the
only place where "behind the people" is knowable. Grade, key and vignette
are done on the finished pixels, where they belong.

Every location that is a GRAPHIC rather than a place - a diagram, a chart, a
title card - gets no look at all. Hazing an explainer panel would be exactly
wrong, and the check for it is `of()` returning None.
"""

import numpy as np
from PIL import Image

# The master switch. Off and every frame comes out of this module untouched,
# byte for byte, which is what makes the A/B honest.
LOOK = [True]
CREEP = [True]           # the camera's slow creep on a held shot, switchable on its own

_CACHE = {}
_NOW = [None]            # the look the frame being rasterised belongs to


def _hex(c):
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


# ---------------------------------------------------------------- the looks
# far      how much atmosphere sits between the camera and the horizon
# tint/k   the palette the whole frame is pulled towards, and how far
# con      contrast, applied around mid grey
# key      (x, y) of the light in the frame, its colour and its strength
# vig      how much the corners fall away
_DAY = dict(haze="#cfe2f2", far=0.62, tint="#f2ecdc", tk=0.035, con=1.09,
            key=(0.76, 0.12), kcol="#ffe9b8", kk=0.13, vig=0.20,
            ground=0.17, gcol="#2f2a22")
_IN = dict(haze="#e6dfd0", far=0.26, tint="#f6efdd", tk=0.035, con=1.06,
           key=(0.20, 0.13), kcol="#ffeccd", kk=0.12, vig=0.18,
           ground=0.13, gcol="#2e2822")
_NIGHT = dict(haze="#33405a", far=0.52, tint="#2f3b58", tk=0.12, con=1.12,
              key=(0.5, 0.60), kcol="#ffb45c", kk=0.26, vig=0.36,
              ground=0.22, gcol="#13161f")

LOOKS = {
    # --- open country, daylight
    "steppe": _DAY,
    "field": _DAY,
    "riverbank": dict(_DAY, haze="#cfe1ef", far=0.55, tint="#e9efe4", tk=0.06),
    "park": _DAY, "farm": _DAY, "beach": _DAY, "creek": _DAY,
    "village": _DAY, "campsite": _DAY, "outside": _DAY, "forest":
        dict(_DAY, haze="#cfe0d8", far=0.60, tint="#e6efdf", tk=0.07, vig=0.21),
    "mountain": dict(_DAY, far=0.68),
    # --- snow and ice: the most atmosphere of anywhere
    "coldsteppe": dict(_DAY, haze="#eef5fa", far=0.85, tint="#dde9f2", tk=0.11,
                       con=1.06, key=(0.5, 0.10), kcol="#eaf4ff", kk=0.07, vig=0.22),
    "snow": dict(_DAY, haze="#eef5fa", far=0.82, tint="#dee9f2", tk=0.10, vig=0.22),
    # --- the golden hour
    "steppedusk": dict(_DAY, haze="#f2cfae", far=0.62, tint="#f2c48e", tk=0.12, key=(0.80, 0.20), kcol="#ffbe78", kk=0.17, vig=0.26),
    # --- firelight at night
    "nightfire": _NIGHT,
    "shelterfire": dict(_NIGHT, haze="#41382f", tint="#3a3040", tk=0.13, kk=0.24),
    "bonehut": dict(_IN, haze="#6d5c46", far=0.34, tint="#7b6446", tk=0.11,
                    con=1.09, key=(0.5, 0.42), kcol="#ffcf8a", kk=0.18, vig=0.30),
    # --- interiors
    "bed": _IN, "living": _IN, "desk": _IN, "kitchen": _IN, "office": _IN,
}

# Places that are GRAPHICS, not places. These get nothing.
FLAT = {"card", "black", "explain", "anatomy", "white", "grid", "chart"}


def of(bg, night=False, diagram=False):
    """The look for this location, or None when the frame is a graphic."""
    if not LOOK[0]:
        return None
    bg = str(bg or "").lower()
    if diagram or bg in FLAT:
        return None
    base = LOOKS.get(bg)
    if base is None:
        # An unlisted place still gets depth and a vignette, just gently: an
        # unknown room is far likelier to be an interior than a glacier.
        base = _IN
    if night:
        base = dict(_NIGHT, haze=base.get("haze", _NIGHT["haze"]))
    return base


# --------------------------------------------------------------- the depth
def horizon(DW, DH, gy):
    """Where the DRAWN horizon is, which is not where the people stand.

    `gy` is the ground line - the height a character's feet sit at, near the
    bottom of the frame. The line the mountains sit on is much higher, around
    three fifths of the way down, and that is where the distance actually is.
    Putting the haze at gy hazed the grass by the character's boots and left
    the far peaks alone, which is the opposite of the point.
    """
    return min(float(gy), float(DH) * 0.60)


def haze_svg(look, DW, DH, gy):
    """Atmosphere, as two gradients between the scenery and the people.

    It has to be SVG rather than a filter on the finished frame, because a
    finished frame cannot tell a distant mountain from a character's head -
    both are simply high in the picture. Sitting here, behind the cast, the
    question never comes up: everything this covers IS the distance.

    The first version of this was a wash from the top of the frame down, and
    it was wrong: it bleached the SKY, which is the one thing up there that
    is supposed to keep its colour, and left the picture flatter than it
    found it. The far things in a side-on drawing are not the high things.
    They are the things sitting ON the horizon. So the haze is a narrow band
    centred there, and the sky above it is left alone.

    Underneath, a second gradient darkens the ground as it comes towards the
    camera. That is the other half of what the reference frames do - the
    near band carries the darkest values - and it has the useful side effect
    of putting a darker floor behind the feet, so the character separates.
    """
    if not look or look["far"] <= 0:
        return ""
    y0, span = -DH * 0.5, DH * 2.0
    o = lambda y: max(0.0, min(1.0, (y - y0) / span))
    f = float(look["far"])
    top, h, bot = o(0.0), o(horizon(DW, DH, gy)), o(DH)
    band = (h - top)

    def ramp(name, colour, stops):
        seen, out = set(), []
        for off, op in stops:
            off = round(min(1.0, max(0.0, off)), 4)
            if off in seen or op < 0:
                continue
            seen.add(off)
            out.append('<stop offset="%.4f" stop-color="%s" stop-opacity="%.3f"/>' % (off, colour, op))
        return ('<linearGradient id="%s" x1="0" y1="%.1f" x2="0" y2="%.1f" gradientUnits="userSpaceOnUse">%s</linearGradient>'
                % (name, y0, y0 + span, "".join(out)))

    # the distance: nothing in the sky, everything on the horizon line
    far = ramp("vmhaze", look["haze"], [
        (0.0, 0.0),
        (top + band * 0.55, 0.05 * f),
        (h - band * 0.18, 0.30 * f),
        (h - band * 0.03, 0.92 * f),
        (h, 1.00 * f),
        (h + (bot - h) * 0.10, 0.34 * f),
        (h + (bot - h) * 0.32, 0.04 * f),
        (1.0, 0.0)])
    # the foreground: weight, and a floor for the feet to stand on
    gk = float(look.get("ground", 0.16))
    near = ramp("vmnear", look.get("gcol", "#2a2622"), [
        (0.0, 0.0),
        (h + (bot - h) * 0.30, 0.0),
        (bot, 0.75 * gk),
        (1.0, gk)])
    rect = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#%s)"/>'
    return ('<defs>%s%s</defs>' % (far, near)
            + rect % (-DW, y0, DW * 3, span, "vmhaze")
            + rect % (-DW, y0, DW * 3, span, "vmnear"))


# ---------------------------------------------------- the grade and the key
def _masks(w, h, look):
    """The key light and the vignette, precomputed per size and per look."""
    key = (w, h, look["key"], look["kk"], look["vig"], look["kcol"])
    if key in _CACHE:
        return _CACHE[key]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    kx, ky = look["key"]
    d = np.sqrt(((xx / w - kx) * 1.0) ** 2 + ((yy / h - ky) * (h / float(w))) ** 2)
    lit = np.clip(1.0 - d / 0.95, 0, 1) ** 1.6              # soft falloff from the light
    dv = np.sqrt(((xx / w - 0.5) * 1.05) ** 2 + ((yy / h - 0.47) * 0.95) ** 2)
    vig = 1.0 - look["vig"] * np.clip((dv - 0.34) / 0.46, 0, 1) ** 1.7
    _CACHE[key] = (lit[..., None], vig[..., None])
    return _CACHE[key]


def grade(im, look=None):
    """Palette, light and edges, on the finished frame."""
    look = look if look is not None else _NOW[0]
    if not LOOK[0] or not look:
        return im
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    lit, vig = _masks(w, h, look)

    # one palette: pull the picture a little way towards the scene's colour.
    # Weighted to the MIDTONES and away from both ends, which is what a
    # colourist does and what the first version of this got wrong: weighting
    # it to the highlights put all of the tint into the sky, bleached it to
    # cream, and left the picture flatter than it started. The ink stays ink
    # and the paper stays paper; the scenery is what moves.
    tint, tk = _hex(look["tint"]), float(look["tk"])
    lum = (a @ np.array([0.299, 0.587, 0.114], np.float32))[..., None] / 255.0
    mid = 1.0 - np.abs(lum - 0.5) * 2.0
    a = a + (tint - a) * tk * (0.30 + 1.10 * mid)

    # contrast around mid grey
    c = float(look["con"])
    if c != 1.0:
        a = (a - 128.0) * c + 128.0

    # the key light, added rather than multiplied, so it reads as light
    a = a + (_hex(look["kcol"]) / 255.0) * (lit * float(look["kk"]) * 255.0) * (0.35 + 0.65 * lum)

    a = a * vig
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
