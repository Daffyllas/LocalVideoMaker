"""Scene variants - the same place, in a different state.

The engine draws five locations. On its own that is five pictures. But a story
is usually one world changing, not five unrelated rooms, so what earns its
keep is being able to say "the same living room, but flooded" or "the same
office, but on emergency power". Ten of those over five locations is fifty
scenes, for far less than the price of fifty drawings - and every location we
add later gets all of them for free.

A variant never reaches into the drawing code for a room, which is why adding
one cannot break a location that already works, and why a location added next
month needs no work here. It arrives in two passes, and the split matters:

  apply()   MARKS, onto the background before anybody is drawn on it. Ice
            crust, rubble, cracks, litter, ripples, the waterline. These are
            geometry: they belong to the room and must sit behind the cast.

  grade()   COLOUR, onto the finished frame with the characters already in it.
            The red of a power cut, the pool of a candle, the blue of a freeze,
            the haze of smoke.

Colour has to be the second pass. The first cut washed only the background and
left everybody standing at full daylight brightness in a room lit by one
candle - they read as pasted on rather than as being in the room. Light falls
on people too, so the grade has to happen after they are on screen.

There are two independent axes, because they are independent in life:

  light   how the place is lit    day, night, emergency, candle, smoke
  state   what happened to it     clean, flood, frozen, ruin, messy

So `[scene living night flood]` is the flooded living room after dark, and it
costs nothing extra over either one alone.

`night` is the exception that proves the design: it is not an overlay at all.
The palette already has nightwall / nightfloor / nightsky, and the rooms
already draw a moon in the window when asked, so night stays where it is and
this module leaves it alone. emergency and candle borrow that same night base,
because a room lit by one red lamp is a dark room first.
"""

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

# ------------------------------------------------------------- vocabulary
# Order matters: it is the order a picker shows them in, and the first entry
# of each axis is the default - the state of a place nobody has done anything
# to yet.
LIGHTS = ['day', 'night', 'emergency', 'candle', 'smoke']
STATES = ['clean', 'flood', 'frozen', 'ruin', 'messy']

# Words somebody might reasonably write, pointed at the thing we can draw.
# Same principle as the scene aliases: the parser should say yes far more
# often than it says "unknown".
LIGHT_WORDS = {
    'day': 'day', 'daytime': 'day', 'normal': 'day', 'light': 'day',
    'night': 'night', 'evening': 'night', 'midnight': 'night',
    # 'dark' is deliberately absent: it already means the black scene, and a
    # word that means two things is worse than a word that means one.
    'emergency': 'emergency', 'alarm': 'emergency', 'red': 'emergency',
    'siren': 'emergency', 'blackout': 'emergency', 'power': 'emergency',
    'candle': 'candle', 'candlelit': 'candle', 'lamp': 'candle',
    'laptop': 'candle', 'torch': 'candle', 'fire': 'candle', 'warm': 'candle',
    'smoke': 'smoke', 'smoky': 'smoke', 'smokey': 'smoke', 'haze': 'smoke',
    'hazy': 'smoke', 'dust': 'smoke', 'dusty': 'smoke', 'fog': 'smoke',
    'foggy': 'smoke', 'ash': 'smoke',
}
STATE_WORDS = {
    'clean': 'clean', 'tidy': 'clean', 'fine': 'clean',
    'flood': 'flood', 'flooded': 'flood', 'water': 'flood',
    'underwater': 'flood', 'sunk': 'flood', 'sunken': 'flood', 'wet': 'flood',
    'frozen': 'frozen', 'freeze': 'frozen', 'ice': 'frozen', 'icy': 'frozen',
    'snow': 'frozen', 'snowy': 'frozen', 'cold': 'frozen',
    'ruin': 'ruin', 'ruined': 'ruin', 'destroyed': 'ruin', 'wrecked': 'ruin',
    'broken': 'ruin', 'abandoned': 'ruin', 'derelict': 'ruin',
    'collapsed': 'ruin', 'rubble': 'ruin',
    'messy': 'messy', 'mess': 'messy', 'dirty': 'messy', 'untidy': 'messy',
    'cluttered': 'messy', 'trashed': 'messy',
}

# What each one is, in a few words. The editor's picker and the docs both read
# this, so a variant can never be listed somewhere without an explanation.
BLURB = {
    'day': 'normal daylight',
    'night': 'after dark',
    'emergency': 'red emergency lighting, mains down',
    'candle': 'one warm light - a candle, a lamp, a laptop',
    'smoke': 'smoke, dust or fog in the air',
    'clean': 'the place as it normally is',
    'flood': 'standing water',
    'frozen': 'ice and cold',
    'ruin': 'cracked, dark and full of rubble',
    'messy': 'lived in - things left on the floor',
}

# Which variants want to be drawn on the night palette before the overlay goes
# on. A room lit by one red lamp is a dark room first; putting a red wash over
# a bright daylight wall reads as a colour filter, not as a power cut.
_DARK_BASE = ('night', 'emergency', 'candle')

# Places with sky above them rather than a ceiling. Some marks - icicles, most
# obviously - need a ceiling to hang from.
#
# This used to be a hand-written list of nine names, from when the engine had
# five locations. It was never updated when it got fifty-nine, so seventeen
# genuinely outdoor places - every park, street, beach, rooftop and planet
# surface - were being treated as rooms and grew icicles in the open sky.
#
# It is derived from the shell now. A location built on land, a street, a
# beach, the sky, space or water is outdoors by construction, so a location
# added next year is classified correctly without anybody remembering to come
# back here.
_OPEN_SHELLS = ('land', 'street', 'beach', 'sky', 'space', 'water')

# the five hand-drawn locations that predate places.py and have no shell
OUTDOORS = ('field', 'outside', 'forest')


def outdoors(kind):
    """Is there sky above this place rather than a ceiling?"""
    if kind in OUTDOORS:
        return True
    try:
        import places as _pl
        rec = _pl.PLACES.get(kind)
        return bool(rec) and rec['shell'] in _OPEN_SHELLS
    except Exception:
        return False


def dark_base(light):
    """Should the room underneath be drawn with the night palette?"""
    return light in _DARK_BASE


def parse(tokens):
    """Pull a light and a state out of the words in a [scene] directive.

    Returns (light, state, leftovers). Leftovers are the words that mean
    neither - the caller decides whether they are a location name or a typo,
    because this module has no idea what locations exist.
    """
    light, state, rest = 'day', 'clean', []
    for t in tokens:
        t = t.lower()
        if t in LIGHT_WORDS:
            light = LIGHT_WORDS[t]
        elif t in STATE_WORDS:
            state = STATE_WORDS[t]
        else:
            rest.append(t)
    return light, state, rest


def words():
    """Every word this module accepts, for error messages and did-you-mean."""
    return sorted(set(LIGHT_WORDS) | set(STATE_WORDS))


def has_marks(state):
    """True when this state puts anything on the background."""
    return state in ('flood', 'frozen', 'ruin', 'messy')


def has_grade(light, state):
    """True when the finished frame needs a colour pass over it."""
    return light not in ('day', 'night') or state in ('frozen', 'ruin', 'flood')


def is_plain(light, state):
    """True when there is nothing to do at all, either pass."""
    return not has_marks(state) and not has_grade(light, state)


# ------------------------------------------------------------------ helpers
def _rng(seed):
    import random
    return random.Random(seed)


def _ramp(h, w, top, bottom, power=1.0, blocky=0):
    """A vertical 0..1 ramp as an (h, w, 1) array."""
    f = (np.linspace(0.0, 1.0, h) ** power)
    f = top + (bottom - top) * f
    if blocky:
        f = np.round(f * blocky) / blocky
    return np.repeat(f[:, None], w, axis=1)[..., None]


def _radial(h, w, cx, cy, r, blocky=0):
    """A 1-at-the-centre, 0-at-the-edge radial falloff as (h, w, 1)."""
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx - cx * w) / (r * w)
    ny = (yy - cy * h) / (r * w)          # w on both, so the pool stays round
    d = np.sqrt(nx * nx + ny * ny)
    f = np.clip(1.0 - d, 0.0, 1.0) ** 1.6
    if blocky:
        f = np.round(f * blocky) / blocky
    return f[..., None]


def _mix(a, col, amt):
    """Blend an image array toward a flat colour by a per-pixel amount."""
    c = np.array(col, np.float32).reshape(1, 1, 3)
    return a * (1.0 - amt) + c * amt


def _desat(a, amt):
    g = (a * np.array([0.299, 0.587, 0.114], np.float32)).sum(2, keepdims=True)
    return a * (1.0 - amt) + g * amt


# ------------------------------------------------------------------- lights
def _light_emergency(a, blocky):
    """Mains down, one red lamp running off a battery.

    Darken hard first. The read is not "everything is red", it is "almost
    nothing is lit, and what is lit is red" - so the wash is strongest near the
    top, where the lamp would be, and the floor stays nearly black.
    """
    h, w = a.shape[:2]
    a = _desat(a, 0.62) * 0.40
    glow = _ramp(h, w, 1.0, 0.22, power=1.5, blocky=blocky)
    a = a + np.array([186.0, 52.0, 44.0]) * glow * 0.34
    a = a + np.array([255.0, 120.0, 90.0]) * _radial(
        h, w, 0.5, -0.06, 0.62, blocky) * 0.30
    return a


def _light_candle(a, blocky):
    """One warm source, low and slightly off-centre. Everything else falls away."""
    h, w = a.shape[:2]
    a = _desat(a, 0.30) * 0.30
    pool = _radial(h, w, 0.44, 0.60, 0.52, blocky)
    a = a + np.array([255.0, 186.0, 104.0]) * pool * 0.86
    a = _mix(a, (58, 40, 30), (1.0 - pool) * 0.22)
    return a


def _light_smoke(a, blocky):
    """Air you can see. Thickest high, because that is where smoke goes."""
    h, w = a.shape[:2]
    # Strong enough to read at a glance. The first cut sat at around a third
    # and a smoky forest was indistinguishable from a clear one.
    amt = _ramp(h, w, 0.78, 0.34, power=0.8, blocky=blocky)
    a = _desat(a, 0.62)
    a = _mix(a, (172, 168, 166), amt)
    return a * 0.94


_LIGHT_FN = {'emergency': _light_emergency, 'candle': _light_candle,
             'smoke': _light_smoke}


# ------------------------------------------------------------------- states
def _state_frozen(a, blocky):
    """Cold, over everything - a person in a frozen room is cold too."""
    h, w = a.shape[:2]
    a = _desat(a, 0.44)
    a = _mix(a, (206, 230, 244), 0.28)
    a = a * 1.04
    # frost creeping in from the corners
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx - w / 2) / (w / 2)
    ny = (yy - h / 2) / (h / 2)
    rad = np.sqrt(nx * nx + ny * ny) / 1.42
    f = np.clip((rad - 0.55) / 0.45, 0, 1) ** 1.8
    if blocky:
        f = np.round(f * blocky) / blocky
    return _mix(a, (244, 250, 254), f[..., None] * 0.55)


def _state_ruin(a, blocky):
    a = _desat(a, 0.40) * 0.76
    return _mix(a, (74, 66, 58), 0.14)


def _state_flood_grade(a, blocky):
    """A wet room is a dim green one. Gentle: the strong tint lives on the
    background, under the water, where it belongs."""
    a = _desat(a, 0.16)
    return _mix(a, (60, 110, 124), 0.10)


_STATE_GRADE = {'frozen': _state_frozen, 'ruin': _state_ruin,
                'flood': _state_flood_grade}


def _state_flood_wash(a, wl, blocky):
    """Everything under the waterline goes green-blue and loses its light."""
    h, w = a.shape[:2]
    if wl >= h - 1:
        return a
    depth = np.zeros((h, 1), np.float32)
    d = np.linspace(0.0, 1.0, h - wl)
    depth[wl:, 0] = d
    if blocky:
        depth = np.round(depth * blocky) / blocky
    amt = np.repeat(depth, w, axis=1)[..., None]
    below = (amt > 0).astype(np.float32)
    a = _desat(a, below[..., 0][..., None] * 0.35)
    a = _mix(a, (52, 104, 118), below * 0.34 + amt * 0.30)
    return a * (1.0 - below * 0.10)


# ---------------------------------------------------------------- marks
def _crack(d, x, y, length, angle, w, seed, col):
    """One branching crack. Straight-ish, because cracks do not wander."""
    r = _rng(seed)
    pts = [(x, y)]
    cx, cy, ang = x, y, angle
    n = max(3, int(length / max(2.0, w * 4)))
    for i in range(n):
        ang += r.uniform(-0.45, 0.45)
        step = length / n
        cx += math.cos(ang) * step
        cy += math.sin(ang) * step
        pts.append((cx, cy))
    d.line(pts, fill=col, width=max(1, int(w)))
    # one fork, off the middle, half as long
    if n > 3 and length > w * 12:
        k = n // 2
        bx, by = pts[k]
        ba = angle + r.choice([-1, 1]) * r.uniform(0.5, 1.1)
        d.line([(bx, by),
                (bx + math.cos(ba) * length * 0.42,
                 by + math.sin(ba) * length * 0.42)],
               fill=col, width=max(1, int(w * 0.7)))


def _rubble(d, w, h, gy, n, seed, dark, blocky):
    """Chunks on the floor. Angular, sitting on the ground line, not floating."""
    r = _rng(seed)
    u = h * 0.012
    for i in range(n):
        x = r.uniform(w * 0.02, w * 0.98)
        y = r.uniform(gy - h * 0.005, h * 0.995)
        s = u * r.uniform(0.6, 2.1)
        k = r.random()
        col = tuple(int(c * r.uniform(0.72, 1.05)) for c in dark)
        if blocky:
            x, y, s = round(x), round(y), max(1, round(s))
            d.rectangle([x, y, x + s * (2 if k < .4 else 1), y + s], fill=col)
        elif k < 0.45:
            d.polygon([(x, y), (x + s * 1.8, y - s * 0.5), (x + s * 2.2, y + s * .6),
                       (x + s * 0.4, y + s * 0.8)], fill=col)
        else:
            d.polygon([(x, y), (x + s * 1.1, y - s * 0.9), (x + s * 1.9, y + s * .3)],
                      fill=col)


def _litter(d, w, h, gy, n, seed, blocky):
    """Messy, not destroyed: soft objects left where they fell."""
    r = _rng(seed)
    u = h * 0.014
    cols = [(196, 96, 88), (96, 150, 216), (246, 200, 72), (238, 236, 228),
            (112, 176, 96), (158, 118, 198)]
    for i in range(n):
        x = r.uniform(w * 0.02, w * 0.97)
        y = r.uniform(gy + h * 0.005, h * 0.99)
        s = u * r.uniform(0.7, 1.6)
        col = r.choice(cols)
        col = tuple(int(c * 0.86) for c in col)
        if blocky:
            x, y, s = round(x), round(y), max(1, round(s))
            d.rectangle([x, y, x + s * 2, y + s], fill=col)
        elif r.random() < 0.5:
            d.ellipse([x, y, x + s * 2.0, y + s * 1.1], fill=col)
        else:
            d.polygon([(x, y), (x + s * 2.0, y - s * 0.3),
                       (x + s * 1.7, y + s * 0.9), (x - s * 0.2, y + s * .8)],
                      fill=col)


def _ice(d, w, h, gy, seed, blocky, indoors=True):
    """Crust along the ground line, and - indoors - icicles off the ceiling.

    Outdoors there is no ceiling, and hanging them off the top of the frame put
    icicles in the open sky above a forest.
    """
    r = _rng(seed)
    u = h * 0.018
    pts = [(0, gy + u * 0.4)]
    x = 0.0
    while x < w:
        x += u * r.uniform(1.2, 3.0)
        pts.append((x, gy + u * r.uniform(-0.5, 0.5)))
    pts += [(w, h), (0, h)]
    d.polygon(pts, fill=(228, 244, 250))
    if not indoors:
        return
    for i in range(int(w / (u * 5)) + 1):
        x = r.uniform(0, w)
        ln = u * r.uniform(1.4, 4.2)
        wd = u * r.uniform(0.3, 0.7)
        d.polygon([(x - wd, 0), (x + wd, 0), (x, ln)], fill=(232, 246, 252))


def _ripples(d, w, wl, h, seed, blocky):
    r = _rng(seed)
    for i in range(int(h / (h * 0.035))):
        y = r.uniform(wl, h * 0.995)
        f = (y - wl) / max(1.0, h - wl)
        x0 = r.uniform(0, w * 0.8)
        ln = w * r.uniform(0.04, 0.20) * (0.5 + f)
        wd = max(1, int(h * 0.004 * (0.6 + f)))
        col = (int(150 + 60 * f), int(198 + 40 * f), int(214 + 34 * f))
        d.line([(x0, y), (x0 + ln, y)], fill=col, width=wd)


# --------------------------------------------------------------------- apply
def apply(im, kind, light='day', state='clean', ground=0.90,
          blocky=False, seed='v'):
    """Pass one: the MARKS this state leaves on the room.

    Ice on the floor, rubble against the wall, cracks up the plaster, litter,
    the waterline and its ripples. Geometry only - all the colour is pass two,
    because colour has to fall on the characters as well and they are not on
    screen yet.

    `ground` is where the character's feet land, as a fraction of the height.
    The water, the rubble and the ice all key off it, so they sit on the same
    floor the character stands on rather than on a guess about where it is.
    """
    if not has_marks(state):
        return im

    w, h = im.size
    gy = h * ground
    wl = int(gy - h * 0.045)               # waterline: about shin height
    q = 5 if blocky else 0

    if state == 'flood':
        # the one colour that must live down here: everything under the
        # surface is tinted BY POSITION, which a whole-frame grade cannot do
        a = np.asarray(im.convert('RGB'), np.float32)
        a = _state_flood_wash(a, wl, q)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    else:
        im = im.copy()

    d = ImageDraw.Draw(im)
    if state == 'ruin':
        dark = (58, 52, 48)
        r = _rng(seed + 'cracks')
        # Cracks need a wall to run up. Outdoors there is only sky up there,
        # and they came out as scratches hanging in the air over a field.
        if not outdoors(kind):
            for i in range(5):
                _crack(d, r.uniform(0, w), r.uniform(0, gy * 0.7),
                       h * r.uniform(0.10, 0.34), r.uniform(-2.4, -0.7),
                       max(1, h * 0.0035), f'{seed}ck{i}', dark)
        _rubble(d, w, h, gy, 26, seed + 'rub', dark, blocky)
    elif state == 'messy':
        _litter(d, w, h, gy, 20, seed + 'lit', blocky)
    elif state == 'frozen':
        _ice(d, w, h, gy, seed + 'ice', blocky,
             indoors=not outdoors(kind))
    elif state == 'flood':
        _ripples(d, w, wl, h, seed + 'rip', blocky)
        d.line([(0, wl), (w, wl)], fill=(196, 232, 244),
               width=max(1, int(h * 0.004)))
    return im


def grade(a, light='day', state='clean', blocky=False, seed='v'):
    """Pass two: the COLOUR, over the finished frame, characters included.

    Takes and returns a uint8 HxWx3 array, because this runs once per frame and
    a round trip through PIL per frame is not free.
    """
    if not has_grade(light, state):
        return a

    # Three steps, not five: a quantised radial is a set of rings, and the
    # fewer of them there are the more the result reads as a deliberate
    # pixel-art gradient rather than as banding.
    q = 3 if blocky else 0
    f = a.astype(np.float32)

    # what happened to the place, then how it is lit now - the order the world
    # applies them in
    if state in _STATE_GRADE:
        f = _STATE_GRADE[state](f, q)
    if light in _LIGHT_FN:
        f = _LIGHT_FN[light](f, q)

    out = np.clip(f, 0, 255).astype(np.uint8)

    if light == 'smoke':
        # a couple of soft banks, so the haze is not a flat sheet
        h, w = a.shape[:2]
        lay = Image.new('L', (w, h), 0)
        ld = ImageDraw.Draw(lay)
        r = _rng(seed + 'smk')
        for i in range(7):
            x = r.uniform(-w * .1, w * 1.1)
            y = r.uniform(0, h * 0.85)
            rx = w * r.uniform(0.10, 0.30)
            ry = rx * r.uniform(0.22, 0.42)
            ld.ellipse([x - rx, y - ry, x + rx, y + ry], fill=r.randint(30, 70))
        if not blocky:
            lay = lay.filter(ImageFilter.GaussianBlur(max(2, w * 0.012)))
        out = np.asarray(Image.composite(
            Image.new('RGB', (w, h), (188, 184, 182)),
            Image.fromarray(out), lay), np.uint8)
    return out


def preview(im, kind, light='day', state='clean', ground=0.90,
            blocky=False, seed='v'):
    """Both passes at once, for a still: an editor swatch, a cover, a docs
    picture. The renderer must not use this - it would light the room and then
    draw unlit people on top of it."""
    im = apply(im, kind, light, state, ground, blocky, seed)
    if not has_grade(light, state):
        return im
    return Image.fromarray(
        grade(np.asarray(im.convert('RGB'), np.uint8), light, state,
              blocky, seed))


def foreground(size, kind, light='day', state='clean', ground=0.90, seed='v'):
    """The part of the variant that belongs IN FRONT of the character.

    Water is the reason this exists. If the flood is only painted on the
    background then everyone stands on top of the sea, which looks like a
    mistake rather than a flood - the surface has to cross their shins. This
    returns an RGBA layer to composite after the characters, or None.
    """
    if state != 'flood':
        return None
    w, h = size
    gy = h * ground
    wl = int(gy - h * 0.045)
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    # a shallow translucent sheet from the waterline down: enough to read as
    # water over the legs, not enough to hide them
    d.rectangle([0, wl, w, h], fill=(70, 132, 150, 92))
    r = _rng(seed + 'fgrip')
    for i in range(14):
        y = r.uniform(wl + h * 0.004, h * 0.99)
        x0 = r.uniform(0, w * 0.85)
        ln = w * r.uniform(0.05, 0.18)
        d.line([(x0, y), (x0 + ln, y)], fill=(198, 234, 246, 150),
               width=max(1, int(h * 0.004)))
    d.line([(0, wl), (w, wl)], fill=(206, 238, 248, 190),
           width=max(1, int(h * 0.005)))
    return lay
