"""Effects - the things that HAPPEN.

The third axis, and the one that works differently from the other two.

    light   how a place is lit      day, night, emergency, candle, smoke
    state   what happened to it     clean, flood, frozen, ruin, messy
    fx      what is happening NOW   fire, explosion, blood, shake, rain, ...

Light and state are conditions. They hold still, so they are drawn once and
cached with the background and the cost is paid a single time per location.

An effect is an event. Fire flickers, an explosion peaks and fades, an
earthquake shakes and settles, rain falls. Every one of them is a function of
where you are in the beat, so none of them can be cached and all of them run on
every frame. That is the whole reason this is a separate module rather than
three more entries in variants.py.

Two consequences worth knowing:

  * everything here has to be CHEAP. It runs 12 times a second, at output size,
    on top of work that is already being done - so these are numpy ops and flat
    polygons, never a blur of the whole frame.

  * effects are drawn AFTER the characters, because they are in front of them.
    Fire licks up over somebody's legs; an explosion covers them. They are
    drawn BEFORE the captions, because a subtitle that cannot be read through
    the fire is a broken subtitle.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

# The order a picker shows them in. `none` first, because most beats have none.
EFFECTS = ['none', 'fire', 'explosion', 'blood', 'shake',
           'rain', 'snow', 'lightning', 'sparks', 'speedlines',
           # what a body does under load
           'sweat', 'steam', 'pump', 'tear', 'pulse',
           # and what it is like from the inside
           'spiral', 'haze', 'double', 'static', 'closein', 'flashback']

# What each one is, in a few words - the editor's picker and the docs both read
# this, so an effect can never be listed anywhere without an explanation.
BLURB = {
    'none': 'nothing happening',
    'fire': 'flames along the bottom, and their light on the room',
    'explosion': 'a flash, a fireball, then smoke',
    'blood': 'a splash across the frame, then it runs',
    'shake': 'the ground moves - an earthquake, an impact',
    'rain': 'rain falling, and the grey that comes with it',
    'snow': 'snow drifting down',
    'lightning': 'a strike, and the flash that fills the room',
    'sparks': 'sparks thrown off and falling',
    'speedlines': 'lines to the centre - impact, shock, speed',
    'sweat': 'beads that swell and run - effort, heat, fear',
    'steam': 'heat coming off, rising and going pale',
    'pump': 'the swell on the last rep - a ring pushing out, twice',
    'tear': 'fibres splitting open and knitting shut again',
    'pulse': 'a heartbeat you can see, the frame beating with it',
    'spiral': 'a thought going round and getting tighter - rumination',
    'haze': 'everything soft and far away - fog, dissociation, no sleep',
    'double': 'two of everything, slightly apart - unreality',
    'static': 'noise over the picture - intrusive, overwhelming',
    'closein': 'the walls coming in - panic, dread',
    'flashback': 'a frame of white out of nowhere - an intrusive memory',
}

# Words somebody might reasonably write. Same principle as everywhere else in
# this engine: say yes far more often than "unknown".
WORDS = {
    'none': 'none', 'off': 'none', 'nothing': 'none',
    'fire': 'fire', 'flames': 'fire', 'flame': 'fire', 'burning': 'fire',
    'burn': 'fire', 'blaze': 'fire',
    'explosion': 'explosion', 'explode': 'explosion', 'boom': 'explosion',
    'blast': 'explosion', 'bomb': 'explosion', 'nuke': 'explosion',
    'blood': 'blood', 'splash': 'blood', 'gore': 'blood', 'bleed': 'blood',
    'hit': 'blood',
    'shake': 'shake', 'earthquake': 'shake', 'quake': 'shake',
    'tremor': 'shake', 'rumble': 'shake', 'impact': 'shake',
    'rain': 'rain', 'raining': 'rain', 'storm': 'rain', 'downpour': 'rain',
    'snow': 'snow', 'snowing': 'snow', 'blizzard': 'snow', 'flakes': 'snow',
    'lightning': 'lightning', 'thunder': 'lightning', 'strike': 'lightning',
    'bolt': 'lightning',
    'sparks': 'sparks', 'spark': 'sparks', 'electric': 'sparks',
    'shock': 'sparks', 'short': 'sparks',
    'speedlines': 'speedlines', 'speed': 'speedlines', 'lines': 'speedlines',
    'zoom': 'speedlines', 'shocklines': 'speedlines', 'focus': 'speedlines',
}


def parse(word):
    """Turn a written word into an effect name, or None if it is not one."""
    return WORDS.get(str(word).strip().lower())


def _rng(seed):
    import random
    return random.Random(seed)


# ------------------------------------------------------------------- placing
# Where each effect happens, as a fraction of the frame. Everything used to be
# nailed to the exact middle, and the trouble with that is not the first one -
# it is the second. Two explosions in a row in the identical spot stop reading
# as two things happening and start reading as one asset being reused.
#
# Each effect keeps its own height, because they are not the same event: a
# fireball hangs at eye level, sparks come off a little higher, a splash lands
# lower. It is the sideways position that moves.
HOME = {'explosion': 0.46, 'blood': 0.44, 'sparks': 0.40, 'speedlines': 0.44,
        'fire': 0.80, 'rain': 0.50, 'snow': 0.50, 'lightning': 0.30,
        'shake': 0.50, 'none': 0.50}

# What a script can write after the effect to put it somewhere on purpose.
SPOT_X = {'left': 0.27, 'middle': 0.50, 'centre': 0.50, 'center': 0.50,
          'mid': 0.50, 'right': 0.73}
SPOT_Y = {'high': -0.14, 'top': -0.14, 'up': -0.14, 'above': -0.14,
          'low': 0.15, 'ground': 0.15, 'down': 0.15, 'floor': 0.15}
SPOTS = dict(SPOT_X, **SPOT_Y)

# These fill the frame rather than happening at a point - weather, a room on
# fire, the camera shaking. Scattering them sideways would only take the
# weather off one edge of the picture, so they are left where they are unless
# the script asks for a side on purpose.
SPREAD = {'fire', 'rain', 'snow', 'shake', 'lightning', 'none'}


def place(name, seed, spot=None, aim=None):
    """Where this effect happens, as (x, y) fractions of the frame.

    In order of who decides: what the script wrote, then whoever is on screen,
    then a scatter off the middle that is fixed for this beat - so it is never
    in the same place twice, and always in the same place on a re-render.
    """
    r = _rng(f"{seed}place")
    words = [w for w in (spot or ()) if w in SPOTS]
    x = next((SPOT_X[w] for w in words if w in SPOT_X), None)
    y = HOME.get(name, 0.46) + next((SPOT_Y[w] for w in words if w in SPOT_Y),
                                    0.0)
    if x is None and name in SPREAD:
        return 0.5, y
    if x is None:
        # `aim` is where the person on screen is standing. An explosion that
        # goes off beside the character is an event in the scene; one in the
        # middle of the frame is a graphic laid over the top of it.
        x = (aim if aim is not None else 0.5 + r.uniform(-0.17, 0.17))
        x += r.uniform(-0.05, 0.05)
    if not any(w in SPOT_Y for w in words):
        y += r.uniform(-0.045, 0.045)
    return min(0.94, max(0.06, x)), min(0.95, max(0.05, y))


# --------------------------------------------------------------------- fire
def _fire(im, d, t, seed, W, H, blocky, cx, cy):
    """Flames along the bottom edge, and the light they throw on the room.

    The light is the half that sells it. Flames with no effect on what is
    behind them read as a sticker; a warm wash rising off the floor reads as
    something actually burning in the room.
    """
    r = _rng(seed + 'fire')
    base = H * 1.02
    n = max(7, int(W / (H * 0.10)))
    # Centred on cx, half a frame either way - so with nothing said it is the
    # whole bottom edge as before, and `[fx] fire left` really does put the
    # burning half on the left.
    x0, span = cx - W * 0.5, W
    for i in range(n):
        x = x0 + span * (i + 0.5) / n + r.uniform(-W * .02, W * .02)
        # each tongue has its own speed, so the row does not pulse as one
        ph = r.uniform(0, 6.28)
        sp = r.uniform(2.4, 4.6)
        f = 0.55 + 0.45 * math.sin(t * 6.28 * sp + ph)
        h = H * r.uniform(0.14, 0.34) * f
        w = W * r.uniform(0.030, 0.062)
        lean = math.sin(t * 6.28 * sp * 0.5 + ph) * w * 0.5
        for k, (sc, col) in enumerate(((1.0, (196, 58, 24)),
                                       (0.66, (238, 138, 30)),
                                       (0.34, (250, 218, 120)))):
            d.polygon([(x - w * sc, base),
                       (x - w * sc * 0.5, base - h * sc * 0.55),
                       (x + lean * sc, base - h * sc),
                       (x + w * sc * 0.5, base - h * sc * 0.55),
                       (x + w * sc, base)], fill=col)
    return im


def _fire_light(a, t, W, H):
    """The warm rise off the floor. Separate because it is an array op."""
    f = np.clip(np.linspace(0.0, 1.0, H) ** 2.2, 0, 1)
    f = f * (0.30 + 0.10 * math.sin(t * 6.28 * 3.1))
    warm = np.array([255.0, 150.0, 60.0])
    return a + (warm - a) * f[:, None, None] * 0.55


# ---------------------------------------------------------------- explosion
def _explosion(im, d, t, seed, W, H, blocky, cx, cy):
    """Flash, fireball, smoke - in that order, because that is the order it
    happens in. A fireball with no flash in front of it looks painted on."""
    r = _rng(seed + 'boom')
    R = min(W, H) * 0.46

    if t < 0.42:                              # the fireball, expanding
        g = (t / 0.42) ** 0.55
        rad = R * g
        for sc, col in ((1.00, (120, 40, 20)), (0.78, (210, 80, 24)),
                        (0.52, (245, 160, 40)), (0.26, (255, 240, 190))):
            rr = rad * sc
            if rr < 2:
                continue
            pts = []
            n = 26
            for i in range(n):
                aa = 2 * math.pi * i / n
                k = 1.0 + r.uniform(-0.16, 0.16)
                pts.append((cx + math.cos(aa) * rr * k,
                            cy + math.sin(aa) * rr * k * 0.86))
            d.polygon(pts, fill=col)

    if 0.06 < t < 0.75:                       # the shockwave ring
        g = (t - 0.06) / 0.69
        rr = R * (0.4 + g * 1.5)
        wd = max(2, int(H * 0.012 * (1 - g)))
        if wd > 0:
            d.ellipse([cx - rr, cy - rr * 0.8, cx + rr, cy + rr * 0.8],
                      outline=(255, 236, 200), width=wd)
    return im


def _explosion_light(a, t, W, H):
    if t > 0.30:
        return a
    f = (1.0 - t / 0.30) ** 1.6                 # the white flash, decaying
    return a + (255.0 - a) * f * 0.92


# -------------------------------------------------------------------- blood
def _blood(im, d, t, seed, W, H, blocky, cx, cy):
    """A splash that lands at once and then runs.

    It arrives on the first frame - an impact that fades IN is not an impact -
    and after that only the drips move.
    """
    r = _rng(seed + 'blood')
    DARK = (128, 16, 20)
    RED = (176, 24, 28)

    for i in range(11):                        # the splats
        aa = r.uniform(0, 6.28)
        dist = r.uniform(0.05, 0.52) * min(W, H)
        x, y = cx + math.cos(aa) * dist, cy + math.sin(aa) * dist * 0.8
        rr = min(W, H) * r.uniform(0.020, 0.075)
        pts = []
        n = 13
        for k in range(n):
            b = 2 * math.pi * k / n
            kk = 1.0 + r.uniform(-0.35, 0.45)
            pts.append((x + math.cos(b) * rr * kk, y + math.sin(b) * rr * kk))
        d.polygon(pts, fill=RED if i % 2 else DARK)

    for i in range(9):                         # the runs, which are the motion
        x = r.uniform(W * 0.05, W * 0.95)
        y0 = r.uniform(cy - H * 0.22, cy + H * 0.20)
        ln = H * r.uniform(0.05, 0.30) * min(1.0, t * 2.2)
        wd = max(2, int(W * r.uniform(0.004, 0.011)))
        d.line([(x, y0), (x + r.uniform(-W * .01, W * .01), y0 + ln)],
               fill=DARK, width=wd)
        rr = wd * 0.9
        d.ellipse([x - rr, y0 + ln - rr, x + rr, y0 + ln + rr], fill=DARK)
    return im


# -------------------------------------------------------------------- shake
def shake_offset(t, seed, W, H):
    """How far the frame is thrown this instant.

    Decaying, because the ground stops moving. A shake at constant amplitude
    for the whole beat reads as a broken camera rather than as an earthquake.
    """
    r = _rng(seed + 'shake')
    ph = r.uniform(0, 6.28)
    decay = (1.0 - t) ** 0.85
    amp = H * 0.040 * decay
    dx = math.sin(t * 6.28 * 9.3 + ph) * amp * 1.1
    dy = math.sin(t * 6.28 * 13.7 + ph * 1.7) * amp
    return int(round(dx)), int(round(dy))


def _shake_dust(im, d, t, seed, W, H, blocky, cx, cy):
    """Dust shaken loose from above - what tells you the BUILDING moved and not
    the camera."""
    r = _rng(seed + 'dust')
    for i in range(70):
        x = r.uniform(0, W)
        start = r.uniform(-0.45, 0.30)
        f = (t - start) / 0.8
        if f <= 0 or f > 1:
            continue
        y = H * (f ** 1.7) * r.uniform(0.5, 1.1)
        s = max(1.5, W * r.uniform(0.0020, 0.0060))
        g = int(150 + 70 * r.random())
        d.ellipse([x, y, x + s, y + s], fill=(g, g - 10, g - 20))
    return im


# --------------------------------------------------------------- rain / snow
def _rain(im, d, t, seed, W, H, blocky, cx, cy):
    r = _rng(seed + 'rain')
    lean = W * 0.06
    for i in range(260):
        x0 = r.uniform(-lean, W)
        ph = r.random()
        f = (ph + t * 2.6) % 1.0
        y0 = -H * 0.1 + f * H * 1.2
        ln = H * r.uniform(0.045, 0.10)
        d.line([(x0, y0), (x0 + lean * (ln / (H * 0.07)), y0 + ln)],
               fill=(198, 216, 234), width=max(1, int(W * 0.0016)))
    return im


def _rain_light(a, t, W, H):
    grey = np.array([150.0, 158.0, 168.0])
    return a + (grey - a) * 0.16


def _snow(im, d, t, seed, W, H, blocky, cx, cy):
    r = _rng(seed + 'snow')
    for i in range(160):
        ph = r.random()
        sp = r.uniform(0.55, 1.15)
        f = (ph + t * 0.75 * sp) % 1.0
        x = r.uniform(0, W) + math.sin(t * 6.28 * r.uniform(0.4, 1.1)
                                       + ph * 6.28) * W * 0.020
        y = -H * 0.05 + f * H * 1.1
        s = max(1.0, min(W, H) * r.uniform(0.004, 0.011))
        d.ellipse([x, y, x + s, y + s], fill=(248, 250, 255))
    return im


# ---------------------------------------------------------------- lightning
_FLASHES = ((0.04, 0.10), (0.16, 0.21), (0.52, 0.58))


def _lightning(im, d, t, seed, W, H, blocky, cx, cy):
    r = _rng(seed + 'bolt')
    live = any(a <= t <= b for a, b in _FLASHES)
    if not live:
        return im
    x = W * r.uniform(0.25, 0.75)
    y = 0.0
    pts = [(x, y)]
    while y < H * 0.58:
        y += H * r.uniform(0.05, 0.11)
        x += W * r.uniform(-0.055, 0.055)
        pts.append((x, y))
    d.line(pts, fill=(255, 252, 230), width=max(2, int(W * 0.005)))
    d.line(pts, fill=(200, 224, 255), width=max(1, int(W * 0.002)))
    for k in (2, 4):                              # a fork or two
        if k < len(pts) - 1:
            bx, by = pts[k]
            d.line([(bx, by), (bx + W * r.uniform(-.09, .09),
                               by + H * r.uniform(.07, .16))],
                   fill=(255, 250, 235), width=max(1, int(W * 0.0025)))
    return im


def _lightning_light(a, t, W, H):
    for s, e in _FLASHES:
        if s <= t <= e:
            f = 1.0 - (t - s) / max(1e-6, e - s)
            return a + (255.0 - a) * (f ** 1.2) * 0.82
    return a


# ------------------------------------------------------------------- sparks
def _sparks(im, d, t, seed, W, H, blocky, cx, cy):
    """Thrown out, then pulled down. Sparks that fly in straight lines are
    tracer fire; the arc is what makes them sparks."""
    r = _rng(seed + 'spark')
    for i in range(80):
        start = r.uniform(0.0, 0.55)
        f = (t - start) / 0.45
        if f <= 0 or f > 1:
            continue
        aa = r.uniform(0, 6.28)
        v = min(W, H) * r.uniform(0.25, 0.75)
        x = cx + math.cos(aa) * v * f
        y = cy + math.sin(aa) * v * f + H * 0.9 * (f ** 2) * r.uniform(.3, .7)
        s = max(1.6, W * 0.0055 * (1 - f))
        col = (255, 236, 170) if f < 0.4 else (240, 150, 50)
        d.ellipse([x, y, x + s * 2, y + s], fill=col)
    return im


# --------------------------------------------------------------- speedlines
def _speedlines(im, d, t, seed, W, H, blocky, cx, cy):
    """Radial lines to the middle. Strongest on the first frame and gone by the
    third: they are a punctuation mark, not a weather condition."""
    f = max(0.0, 1.0 - t * 3.2)
    if f <= 0.02:
        return im
    r = _rng(seed + 'speed')
    R = math.hypot(W, H)
    for i in range(64):
        aa = r.uniform(0, 6.28)
        inner = R * r.uniform(0.22, 0.46) * (1.0 + (1 - f) * 0.7)
        outer = R * 0.75
        wd = max(1, int(W * r.uniform(0.002, 0.008) * f))
        g = int(30 + 40 * r.random())
        d.line([(cx + math.cos(aa) * inner, cy + math.sin(aa) * inner),
                (cx + math.cos(aa) * outer, cy + math.sin(aa) * outer)],
               fill=(g, g, g + 6), width=wd)
    return im


# ---------------------------------------------------------------------- API
_DRAW = {'fire': _fire, 'explosion': _explosion, 'blood': _blood,
         'shake': _shake_dust, 'rain': _rain, 'snow': _snow,
         'lightning': _lightning, 'sparks': _sparks,
         'speedlines': _speedlines}
# Filled in at the bottom of the file, where the body and mind effects are
# defined. Kept as one dict so `apply` never has to know there are two families.
_LATE = ('sweat', 'steam', 'pump', 'tear', 'pulse',
         'spiral', 'haze', 'double', 'static', 'closein', 'flashback')

_LIGHT = {'fire': _fire_light, 'explosion': _explosion_light,
          'rain': _rain_light, 'lightning': _lightning_light}


def shakes(name):
    """Does this effect move the frame itself?"""
    return name == 'shake'


def apply(im, name, t, seed='fx', blocky=False, spot=None, aim=None):
    """Draw one effect over a finished frame at time t (0..1 through the beat).

    `spot` is what the script wrote after the effect - left, right, high, low.
    `aim` is where the person on screen is, as a fraction across the frame.
    Between them and the seed, no two of these land in the same place.

    Returns an image. Called once per frame, so everything in here is bounded
    by a few hundred polygons and at most one full-frame array pass.
    """
    name = (name or 'none')
    if name == 'none' or name not in _DRAW:
        return im
    W, H = im.size
    seed = f"{seed}{name}{W}"
    fx, fy = place(name, seed, spot, aim)
    cx, cy = W * fx, H * fy

    if shakes(name):
        dx, dy = shake_offset(t, seed, W, H)
        if dx or dy:
            a = np.asarray(im.convert('RGB'), np.uint8)
            a = np.roll(a, (dy, dx), axis=(0, 1))
            # the wrapped strip is the picture from the far edge, which reads
            # as a tear; hold the border pixel instead
            if dy > 0:
                a[:dy] = a[dy:dy + 1]
            elif dy < 0:
                a[dy:] = a[dy - 1:dy]
            if dx > 0:
                a[:, :dx] = a[:, dx:dx + 1]
            elif dx < 0:
                a[:, dx:] = a[:, dx - 1:dx]
            im = Image.fromarray(a)

    fn = _LIGHT.get(name)
    if fn is not None:
        a = np.asarray(im.convert('RGB'), np.float32)
        a = fn(a, t, W, H)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    d = ImageDraw.Draw(im)
    # The return value matters now. Everything here used to draw onto the image
    # through `d` and hand back the same object, so throwing the result away was
    # harmless. The effects that work on the pixels themselves - a haze, a
    # closing vignette, noise - build a NEW image, and discarding it made them
    # silently do nothing at all.
    im = _DRAW[name](im, d, t, seed, W, H, blocky, cx, cy) or im
    return im


# ===================================================================== body
# What a body does under load. These are drawn over a whole frame rather than
# at a spot, because none of them happens in one place: you do not sweat in the
# corner of the picture.

def _sweat(im, d, t, seed, W, H, blocky, cx, cy):
    """Beads that swell, run, and go. Slower than rain by a long way - a drop
    on skin is held by surface tension until it is too heavy, and rain that
    falls at rain speed reads as weather rather than as effort."""
    r = _rng(seed + 'swt')
    for i in range(22):
        start = r.uniform(0.0, 0.7)
        f = (t - start) / 0.55
        if f <= 0 or f > 1:
            continue
        # around whoever is on screen. Spread over the whole frame it was
        # indistinguishable from light rain, which is the opposite of the
        # thing being said.
        x = cx + W * r.uniform(-0.11, 0.11)
        y0 = cy + H * r.uniform(-0.30, -0.02)
        y = y0 + H * 0.30 * (f ** 1.8)
        s = max(2.0, W * 0.005) * (0.5 + 0.9 * min(1.0, f * 3))
        col = (196, 224, 240)
        d.ellipse([x - s, y - s * 1.35, x + s, y + s * 1.35], fill=col,
                  outline=(120, 160, 190), width=max(1, int(s * 0.35)))
        if f > 0.25:                       # the trail it leaves behind it
            d.line([(x, y0), (x, y - s)], fill=(176, 208, 228),
                   width=max(1, int(s * 0.5)))
    return im


def _steam(im, d, t, seed, W, H, blocky, cx, cy):
    """Heat coming off. Rising, widening, fading - the giveaway that makes it
    steam and not smoke is that it goes pale as it climbs, not dark."""
    r = _rng(seed + 'stm')
    for i in range(34):
        start = r.uniform(0.0, 0.8)
        f = (t - start) / 0.6
        if f <= 0 or f > 1:
            continue
        x = W * r.uniform(0.1, 0.9) + math.sin(f * 5 + i) * W * 0.03
        y = H * (0.92 - 0.55 * f)
        s = W * (0.012 + 0.030 * f)
        g = int(210 + 40 * f)
        d.ellipse([x - s, y - s, x + s, y + s], fill=(g, g, g - 4))
    return im


def _pump(im, d, t, seed, W, H, blocky, cx, cy):
    """The swell on the last rep: a ring pushing outward from the middle, twice,
    with the frame lifting a shade as it goes. Short - it is a punctuation mark
    for one line, not a condition."""
    a = np.asarray(im.convert('RGB'), np.uint8).astype(np.int16)
    lift = int(14 * max(0.0, math.sin(t * math.pi * 2)))
    if lift:
        np.clip(a + lift, 0, 255, out=a)
        im = Image.fromarray(a.astype(np.uint8))
        d = ImageDraw.Draw(im)
    R = math.hypot(W, H) * 0.5
    for k in (0.0, 0.5):
        f = (t - k) / 0.5
        if f <= 0 or f > 1:
            continue
        rad = R * (0.15 + 0.85 * f)
        wd = max(2, int(W * 0.010 * (1 - f)))
        if wd < 1:
            continue
        d.ellipse([cx - rad, cy - rad * 0.72, cx + rad, cy + rad * 0.72],
                  outline=(248, 176, 150), width=wd)
    return im


def _tear(im, d, t, seed, W, H, blocky, cx, cy):
    """Fibres giving way. Short diagonal splits that open and then knit shut,
    which is the shape of the whole story: the damage IS the mechanism."""
    r = _rng(seed + 'tr')
    for i in range(16):
        start = r.uniform(0.0, 0.4)
        f = (t - start) / 0.6
        if f <= 0 or f > 1:
            continue
        open_ = math.sin(min(1.0, f) * math.pi)     # opens then closes
        # on the body, for the same reason as sweat: a fibre tears inside
        # somebody, not in the sky behind them
        x = cx + W * r.uniform(-0.13, 0.13)
        y = cy + H * r.uniform(-0.26, 0.14)
        ln = W * r.uniform(0.03, 0.08)
        aa = r.uniform(-0.5, 0.5)
        dx, dy = math.cos(aa) * ln, math.sin(aa) * ln
        off = W * 0.012 * open_
        d.line([(x - dx, y - dy - off), (x + dx, y + dy - off)],
               fill=(214, 92, 86), width=max(2, int(W * 0.004)))
        d.line([(x - dx, y - dy + off), (x + dx, y + dy + off)],
               fill=(214, 92, 86), width=max(2, int(W * 0.004)))
    return im


def _pulse(im, d, t, seed, W, H, blocky, cx, cy):
    """A heartbeat you can see: the frame brightens on the beat and settles
    between them, twice a second. Cheap - one add over the array."""
    ph = (t * 5.0) % 1.0
    k = math.exp(-ph * 7.0) + 0.45 * math.exp(-((ph - 0.16) ** 2) * 260)
    a = np.asarray(im.convert('RGB'), np.uint8).astype(np.int16)
    a[..., 0] += int(26 * k)
    a[..., 1] += int(8 * k)
    np.clip(a, 0, 255, out=a)
    return Image.fromarray(a.astype(np.uint8))


# ===================================================================== mind
# What it is like from the inside. These exist because a disorder is not a
# thing you can point a camera at - the picture has to BE the experience, or
# the video is a man standing in a room while a voice describes something you
# cannot see.

def _spiral(im, d, t, seed, W, H, blocky, cx, cy):
    """A thought going round and getting tighter. Rumination drawn honestly:
    it does not go anywhere, it just narrows, and it speeds up as it does."""
    R = math.hypot(W, H) * 0.42
    turns = 3.6
    pts = []
    n = 200
    for i in range(n + 1):
        f = i / float(n)
        aa = f * turns * math.tau + t * 5.0
        rad = R * (1.0 - f * 0.92)
        pts.append((cx + math.cos(aa) * rad, cy + math.sin(aa) * rad * 0.78))
    grow = max(2, int(len(pts) * min(1.0, 0.25 + t * 0.9)))
    for i in range(1, grow):
        g = i / float(len(pts))
        d.line([pts[i - 1], pts[i]],
               fill=(int(120 + 90 * g), int(110 + 60 * g), int(160 + 60 * g)),
               width=max(1, int(W * 0.006 * (1 - g * 0.6))))
    return im


def _haze(im, d, t, seed, W, H, blocky, cx, cy):
    """Everything gone soft and far away. Depersonalisation, dissociation, the
    fog people describe after months of not sleeping. Done by mixing the frame
    with a shifted copy of itself rather than by blurring, because a real blur
    over a whole frame costs more than the rest of the renderer put together."""
    a = np.asarray(im.convert('RGB'), np.uint8).astype(np.uint16)
    k = 0.30 + 0.28 * math.sin(t * math.pi)          # breathes in and out
    off = max(2, int(W * 0.010))
    b = (np.roll(a, off, 1).astype(np.uint16) + np.roll(a, -off, 1) +
         np.roll(a, off // 2, 0) + np.roll(a, -off // 2, 0)) // 4
    out = (a * (1.0 - k) + b * k).astype(np.uint8)
    # and the colour drains a little, because nothing in that state is vivid
    g = out.mean(axis=2, keepdims=True).astype(np.uint8)
    out = (out * (1 - k * 0.5) + g * (k * 0.5)).astype(np.uint8)
    return Image.fromarray(out)

def _double(im, d, t, seed, W, H, blocky, cx, cy):
    """Two of everything, slightly apart. Not a horror effect - it is what
    people mean by "I could not tell what was real", and it belongs on the
    line where that is said and nowhere else."""
    a = np.asarray(im.convert('RGB'), np.uint8).astype(np.uint16)
    off = int(W * 0.012 * (0.4 + 0.6 * math.sin(t * math.pi)))
    if off < 1:
        return im
    b = np.roll(a, off, 1)
    out = ((a * 0.62) + (b * 0.38)).astype(np.uint8)
    return Image.fromarray(out)


def _static(im, d, t, seed, W, H, blocky, cx, cy):
    """Noise over the picture. Intrusive, overwhelming, unable to hear yourself
    think. Generated at a quarter size and scaled up, or it costs a full
    random array per frame and it is the most expensive thing in the file."""
    r = _rng(seed + 'st%d' % int(t * 60))
    sw, sh = max(8, W // 6), max(8, H // 6)
    n = np.frombuffer(bytes(r.getrandbits(8) for _ in range(sw * sh)),
                      np.uint8).reshape(sh, sw)
    grain = np.asarray(Image.fromarray(n).resize((W, H), Image.BILINEAR),
                       np.int16)
    k = 0.22 + 0.16 * math.sin(t * math.pi * 3)
    a = np.asarray(im.convert('RGB'), np.uint8).astype(np.int16)
    a += ((grain - 128)[..., None] * k).astype(np.int16)
    np.clip(a, 0, 255, out=a)
    return Image.fromarray(a.astype(np.uint8))


def _closein(im, d, t, seed, W, H, blocky, cx, cy):
    """The walls coming in. A dark ring closing from the edges - what people
    describe in a panic attack, and the reason the shot does not need to
    change for the line to land."""
    a = np.asarray(im.convert('RGB'), np.uint8).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W / 2) / (W / 2.0)
    ny = (yy - H / 2) / (H / 2.0)
    rad = np.sqrt(nx * nx + ny * ny) / 1.42
    # 0.42 at the peak, not 0.92. At the higher figure the frame went almost
    # fully black, which stops being dread closing in and becomes a fade-out.
    close = 0.16 + 0.42 * (0.5 - 0.5 * math.cos(t * math.pi * 2))
    m = np.clip(1.0 - 0.88 * np.clip((rad - (1.0 - close)) / 0.55, 0, 1) ** 1.3, 0, 1)
    a *= m[..., None]
    return Image.fromarray(a.astype(np.uint8))


def _flashback(im, d, t, seed, W, H, blocky, cx, cy):
    """One frame of white, out of nowhere, twice. An intrusive memory does not
    arrive gradually and it is not a transition - it interrupts."""
    a = None
    for hit in (0.18, 0.62):
        f = (t - hit) / 0.10
        if 0 <= f <= 1:
            k = (1.0 - f) ** 2
            a = np.asarray(im.convert('RGB'), np.uint8).astype(np.int16)
            a = a + int(190 * k)
            np.clip(a, 0, 255, out=a)
            return Image.fromarray(a.astype(np.uint8))
    return im


# The ones defined after _DRAW, registered now that they exist.
for _n in _LATE:
    _DRAW[_n] = globals()['_' + _n]

# Effects that cover the whole frame rather than landing at a spot - asking
# where a haze happens is not a question with an answer.
# sweat and tear happen ON somebody, so they keep a spot and land where the
# person is. The rest have no location worth asking about.
SPREAD.update({'steam', 'pulse', 'haze', 'double',
               'static', 'closein', 'flashback'})
HOME.update({'sweat': 0.40, 'tear': 0.42})

WORDS.update({
    'sweat': 'sweat', 'sweating': 'sweat', 'perspire': 'sweat',
    'steam': 'steam', 'heat': 'steam', 'hot': 'steam',
    'pump': 'pump', 'swell': 'pump', 'flex': 'pump',
    'tear': 'tear', 'tearing': 'tear', 'strain': 'tear', 'micro': 'tear',
    'pulse': 'pulse', 'heartbeat': 'pulse', 'throb': 'pulse',
    'beat': 'pulse', 'bpm': 'pulse',
    'spiral': 'spiral', 'rumination': 'spiral', 'ruminate': 'spiral',
    'loop': 'spiral', 'obsess': 'spiral', 'overthink': 'spiral',
    'haze': 'haze', 'fog': 'haze', 'foggy': 'haze', 'blur': 'haze',
    'dissociate': 'haze', 'dissociation': 'haze', 'numb': 'haze',
    'double': 'double', 'unreal': 'double', 'derealise': 'double',
    'split': 'double', 'seeing double': 'double',
    'static': 'static', 'noise': 'static', 'overwhelm': 'static',
    'overload': 'static', 'grain': 'static',
    'closein': 'closein', 'close in': 'closein', 'panic': 'closein',
    'walls': 'closein', 'dread': 'closein', 'tunnel': 'closein',
    'flashback': 'flashback', 'intrusive': 'flashback',
    'memory': 'flashback', 'trigger': 'flashback',
})
