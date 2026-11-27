"""How one shot becomes the next.

A cut is not a transition, it is the absence of one, and it is right most of
the time - the eye stitches two shots together without being asked. What a
transition buys you is a statement that TIME PASSED, or that you have gone
somewhere else, or that the thing you were watching is over. Used on every
scene change it says none of those things and just makes the video feel slow.

Everything here works the same way: given the last frame of the shot you are
leaving and a frame of the shot you are arriving at, return what should be on
screen when you are `p` of the way through, 0 to 1. No frame is generated that
did not already exist, which is why a transition costs one extra frame of
drawing per cut rather than a second pass over the video.

They are all pure numpy on uint8 HxWx3. No filter, no blur, nothing that
scales with the length of the transition - a wipe on a 4K frame is one boolean
mask and one where().
"""

import numpy as np

# The 10, plus `cut` for "no transition", which is what everything is unless
# you say otherwise.
TRANSITIONS = ['cut', 'fade', 'dissolve', 'wipe', 'slide', 'iris',
               'blinds', 'flash', 'zoom', 'blocks', 'paper',
               # ---- the outfit change. A fashion reel is a chain of these
               # and nothing else, and the three of them work the same way:
               # something crosses the whole frame, the cut hides inside it,
               # and it uncovers a different person. No physics, no simulation
               # - the join is hidden, which is all any of them ever does.
               'handcover', 'snap', 'spin']

BLURB = {
    'cut': "no transition. The next shot is simply there. Right most of the time",
    'fade': "out to black, then in. The strongest full stop there is - use it "
            "when a section ends, not between two lines",
    'dissolve': "the old shot melts into the new one. Says time passed, gently",
    'wipe': "a hard edge sweeps across and the new shot is behind it",
    'slide': "the new shot shoves the old one off the screen. Reads as "
             "'and then', and it is quick",
    'iris': "a circle opens out of the middle. Old cartoons, and it still works",
    'blinds': "the new shot arrives in bars, like a blind being shut",
    'flash': "one white blink covers the join. Cheap, loud, and great on a "
             "punchline",
    'zoom': "the old shot rushes at you and is gone. For a hard change of "
            "subject",
    'blocks': "the picture breaks into squares that turn over one at a time",
    'paper': "the new shot slides in on a diagonal, like a sheet laid on top",
    'handcover': "a hand crosses the lens and the outfit behind it has "
                 "changed. The one every fashion reel is built out of",
    'snap': "a jump cut with a kick in it - the frame lurches and the new "
            "shot is already there. Lands on a music beat",
    'spin': "the old shot whips out sideways and the new one whips in, with "
            "a smear across the middle",
}

# Everything somebody might reasonably write for each.
WORDS = {n: n for n in TRANSITIONS}
WORDS.update({
    'none': 'cut', 'hard': 'cut', 'straight': 'cut', 'off': 'cut',
    'fadeblack': 'fade', 'black': 'fade', 'fadeout': 'fade', 'toblack': 'fade',
    'crossfade': 'dissolve', 'melt': 'dissolve', 'blend': 'dissolve',
    'mix': 'dissolve', 'soft': 'dissolve',
    'sweep': 'wipe', 'edge': 'wipe', 'wipeacross': 'wipe',
    'push': 'slide', 'shove': 'slide', 'slideover': 'slide', 'swipe': 'slide',
    'circle': 'iris', 'irisin': 'iris', 'hole': 'iris', 'eye': 'iris',
    'bars': 'blinds', 'venetian': 'blinds', 'stripes': 'blinds',
    'white': 'flash', 'blink': 'flash', 'strobe': 'flash', 'pop': 'flash',
    'rush': 'zoom', 'punch': 'zoom', 'whip': 'zoom', 'zoomout': 'zoom',
    'squares': 'blocks', 'tiles': 'blocks', 'pixels': 'blocks',
    'grid': 'blocks', 'shatter': 'blocks',
    'page': 'paper', 'sheet': 'paper', 'diagonal': 'paper', 'turn': 'paper',
    'hand': 'handcover', 'cover': 'handcover', 'palm': 'handcover',
    'handswipe': 'handcover', 'outfit': 'handcover',
    'jump': 'snap', 'snapchange': 'snap', 'clap': 'snap', 'beat': 'snap',
    'spinchange': 'spin', 'twirl': 'spin', 'turnaround': 'spin',
    'whirl': 'spin',
})

# How long one takes, in seconds. Deliberately short: the moment a transition
# is long enough to notice as an effect, it has stopped being punctuation and
# started being a thing the viewer is waiting out. `fade` is the exception,
# because a full stop is meant to be felt.
SECS = {'fade': 0.55, 'dissolve': 0.42, 'wipe': 0.30, 'slide': 0.32,
        'iris': 0.40, 'blinds': 0.34, 'flash': 0.22, 'zoom': 0.30,
        'blocks': 0.38, 'paper': 0.34}


def parse(word):
    """The real name behind whatever was written, or None."""
    return WORDS.get(str(word or '').strip().lower().replace('-', '')
                     .replace('_', '').replace(' ', ''))


def seconds(name):
    return SECS.get(name, 0.0)


def _ramp(w, h, axis, soft=0.06):
    """A 0..1 gradient across the frame, with a soft edge to hide the jaggies."""
    n = w if axis == 'x' else h
    g = np.linspace(0.0, 1.0, n, dtype=np.float32)
    return g.reshape(1, -1, 1) if axis == 'x' else g.reshape(-1, 1, 1)


def _mix(a, b, m):
    """`m` is 0 where the old frame shows and 1 where the new one does."""
    return (a.astype(np.float32) * (1.0 - m)
            + b.astype(np.float32) * m).astype(np.uint8)


def apply(old, new, name, p, seed=0):
    """What is on screen `p` of the way from `old` to `new`.

    `old` is the last frame of the shot being left, `new` is the frame of the
    shot being arrived at that would have been shown anyway. Returns uint8.
    """
    if name in (None, 'cut') or old is None or old.shape != new.shape:
        return new
    p = float(min(1.0, max(0.0, p)))
    h, w = new.shape[:2]
    soft = 0.055                     # width of the feathered edge, as a fraction

    if name == 'fade':
        # Through black, not straight across: the two shots never touch, which
        # is what makes it read as a full stop rather than a blend.
        if p < 0.5:
            k = 1.0 - p * 2.0
            return (old.astype(np.float32) * k).astype(np.uint8)
        k = (p - 0.5) * 2.0
        return (new.astype(np.float32) * k).astype(np.uint8)

    if name == 'dissolve':
        return _mix(old, new, p)

    if name == 'handcover':
        # A hand crosses the lens, and on the far side of it the clothes are
        # different. This is the single most-used cut in fashion video and it
        # is not a hand at all: it is a soft-edged shape sweeping across, dark
        # because a palm that close to a lens is out of focus and unlit.
        # Anything sharper reads as a wipe, which is a different feeling.
        cx = (p * 2.4 - 0.7) * w
        span = w * 0.85
        xs = np.arange(w, dtype=np.float32)[None, :, None]
        base = old if p < 0.5 else new
        k = np.clip(1.0 - np.abs(xs - cx) / (span * 0.5), 0.0, 1.0) ** 0.55
        dark = (base.astype(np.float32) * (1.0 - k * 0.94)
                + np.float32(28) * (k * 0.94))
        return np.clip(dark, 0, 255).astype(np.uint8)

    if name == 'snap':
        # A jump cut with a kick in it. The frame lurches, holds nothing, and
        # the new shot is already there - which is what an editor does when the
        # change is meant to land on a beat rather than to be watched.
        base = new if p > 0.30 else old
        k = 1.0 - min(1.0, abs(p - 0.30) / 0.30)
        sh = int(round(h * 0.055 * k))
        out = np.roll(base, sh, axis=0)
        if k > 0.5:
            out = np.clip(out.astype(np.float32) * (1.0 + 0.35 * k), 0,
                          255).astype(np.uint8)
        return out

    if name == 'spin':
        # The old shot whips out sideways and the new one whips in behind it,
        # with a smear across the middle. A real spin needs a rotation this
        # engine has no reason to own; a fast horizontal blur says the same
        # thing and costs one roll.
        if p < 0.5:
            k = p / 0.5
            src, sgn = old, -1.0
        else:
            k = 1.0 - (p - 0.5) / 0.5
            src, sgn = new, 1.0
        off = int(round(sgn * k * w * 0.55))
        out = np.roll(src, off, axis=1).astype(np.float32)
        if k > 0.05:
            # the smear: a few offset copies averaged in
            for d_ in (int(w * 0.02 * k), int(w * 0.05 * k)):
                if d_:
                    out = out * 0.62 + np.roll(out, d_, axis=1) * 0.38
        return np.clip(out, 0, 255).astype(np.uint8)

    if name == 'flash':
        # Up to white fast, back down slower. The join hides inside the white,
        # so this is really a cut wearing a coat.
        k = (p / 0.35) if p < 0.35 else max(0.0, (1.0 - p) / 0.65)
        base = old if p < 0.5 else new
        white = np.full_like(base, 255)
        return _mix(base, white, min(1.0, k))

    if name == 'wipe':
        g = _ramp(w, h, 'x')
        edge = p * (1.0 + soft * 2) - soft
        m = np.clip((edge - g) / soft + 0.5, 0.0, 1.0)
        return _mix(old, new, m)

    if name == 'blinds':
        rows = 12
        g = _ramp(w, h, 'y')
        band = (g * rows) % 1.0            # 0..1 inside each bar
        m = np.clip((p * (1.0 + soft * 2) - soft - band) / soft + 0.5, 0.0, 1.0)
        return _mix(old, new, m)

    if name == 'paper':
        # A diagonal edge: the same maths as a wipe, on x+y instead of x.
        gx = _ramp(w, h, 'x')
        gy = _ramp(w, h, 'y')
        g = (gx + gy) * 0.5
        edge = p * (1.0 + soft * 2) - soft
        m = np.clip((edge - g) / soft + 0.5, 0.0, 1.0)
        out = _mix(old, new, m)
        # a thin bright line along the edge, so it reads as a sheet with a
        # corner rather than as a gradient
        lip = ((m > 0.10) & (m < 0.62)).astype(np.float32)
        return _mix(out, np.full_like(out, 250), lip * 0.55)

    if name == 'iris':
        yy = (np.arange(h, dtype=np.float32)[:, None] - h * 0.5) / (h * 0.5)
        xx = (np.arange(w, dtype=np.float32)[None, :] - w * 0.5) / (w * 0.5)
        r = np.sqrt(xx * xx + yy * yy)[:, :, None]
        rmax = float(np.sqrt(2.0))
        edge = p * rmax * (1.0 + soft * 2)
        m = np.clip((edge - r) / (rmax * soft) + 0.5, 0.0, 1.0)
        return _mix(old, new, m)

    if name == 'slide':
        # The new shot pushes the old one off to the left. Both move, which is
        # what separates a push from a wipe - in a wipe the old frame is still.
        cut = int(round(w * p))
        out = np.empty_like(new)
        if cut < w:
            out[:, :w - cut] = old[:, cut:]
        if cut > 0:
            out[:, w - cut:] = new[:, :cut]
        return out

    if name == 'zoom':
        # The outgoing shot scales up past the frame and fades as it goes, so
        # the new one is uncovered from underneath rather than blended into.
        z = 1.0 + 0.85 * p
        cw, ch = max(2, int(w / z)), max(2, int(h / z))
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        crop = old[y0:y0 + ch, x0:x0 + cw]
        # nearest-neighbour blow-up: one index array, no filter, no cost
        yi = (np.arange(h) * ch // h).clip(0, ch - 1)
        xi = (np.arange(w) * cw // w).clip(0, cw - 1)
        big = crop[yi][:, xi]
        return _mix(big, new, min(1.0, p * 1.35))

    if name == 'blocks':
        # Every square gets its own moment to turn over, in an order that looks
        # scattered but is fixed - the same seed gives the same shatter, so a
        # re-render is identical.
        cols = 16
        bs = max(1, w // cols)
        gh, gw = -(-h // bs), -(-w // bs)
        rng = np.random.RandomState((int(seed) ^ 0x5bf03635) & 0x7fffffff)
        when = rng.rand(gh, gw).astype(np.float32)
        # each block takes a fifth of the transition to turn, and they are
        # spread over the other four fifths
        m = np.clip((p * 1.25 - when) / 0.25, 0.0, 1.0)
        m = np.repeat(np.repeat(m, bs, 0), bs, 1)[:h, :w, None]
        return _mix(old, new, m)

    return new
