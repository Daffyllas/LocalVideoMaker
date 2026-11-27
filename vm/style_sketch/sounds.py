"""A sound for every effect and every object, made out of nothing.

Not one sample is loaded here and nothing is downloaded. Every sound in this
file is arithmetic - noise shaped by a filter and an envelope, or a few sine
waves sliding about - which is the only way this can stay free, offline and
identical on your machine and mine. A library of wav files would be a
licensing problem, a download, and a folder to lose.

Everything is built from four ideas:

    noise      hiss. Filtered dark it is wind or rumble, filtered bright it is
               a spark or a splash
    tone       a sine at a pitch, optionally sliding - the whole vocabulary of
               UI sound is a tone that goes up or a tone that goes down
    envelope   how it starts and stops. A click has no attack and a whoosh is
               almost all attack; this is most of what tells them apart
    layers     an explosion is a bright crack, a low thump and a long tail of
               rumble happening at once, not one sound

They are deliberately short and deliberately quiet. A sound effect that makes
you notice the sound effect is a worse sound effect.
"""

import numpy as np

SR = 22050


# ------------------------------------------------------------------ pieces
def _rng(seed):
    return np.random.default_rng(abs(hash(seed)) % (2 ** 32))


def _n(dur):
    return max(2, int(dur * SR))


def env(n, a=0.005, d=0.0, s=1.0, r=0.10, curve=1.0):
    """Attack, decay, sustain, release - in seconds, except s which is a level.

    Squeezed to fit if the sound is shorter than the envelope asks for, which
    happens constantly with clicks and ticks.
    """
    ai, di, ri = int(a * SR), int(d * SR), int(r * SR)
    if ai + di + ri > n:
        k = n / float(ai + di + ri or 1)
        ai, di = int(ai * k), int(di * k)
        ri = max(0, n - ai - di)
    e = np.full(n, float(s), np.float32)
    if ai > 0:
        e[:ai] = np.linspace(0, 1, ai)
    if di > 0:
        e[ai:ai + di] = np.linspace(1, s, di)
    if ri > 0:
        e[n - ri:] = np.linspace(e[n - ri], 0, ri)
    return e ** curve


def noise(dur, lp=1, hp=0, seed='n'):
    """Hiss. `lp` averages over that many samples (darker), `hp` subtracts a
    running average (brighter). Both together make a band."""
    n = _n(dur)
    x = _rng(seed).standard_normal(n).astype(np.float32)
    if lp > 1:
        x = np.convolve(x, np.ones(lp, np.float32) / lp, 'same')
    if hp > 1:
        x = x - np.convolve(x, np.ones(hp, np.float32) / hp, 'same')
    m = float(np.abs(x).max()) or 1.0
    return x / m


def tone(f0, dur, f1=None, kind='sin'):
    """A pitch, optionally sliding from f0 to f1 over its length."""
    n = _n(dur)
    tt = np.arange(n, dtype=np.float32) / SR
    if f1 is None or abs(f1 - f0) < 1e-6:
        ph = 2 * np.pi * f0 * tt
    else:                                   # linear sweep: phase is its integral
        ph = 2 * np.pi * (f0 * tt + (f1 - f0) * tt * tt / (2 * dur))
    if kind == 'saw':
        return (2.0 * ((ph / (2 * np.pi)) % 1.0) - 1.0).astype(np.float32)
    if kind == 'square':
        return np.sign(np.sin(ph)).astype(np.float32)
    return np.sin(ph).astype(np.float32)


def mix(*parts):
    """Lay several sounds on top of each other from the same start."""
    n = max(len(p) for p in parts)
    out = np.zeros(n, np.float32)
    for p in parts:
        out[:len(p)] += p
    return out


def after(gap, sig):
    """The same sound, starting `gap` seconds later."""
    return np.concatenate([np.zeros(_n(gap), np.float32), sig])


def norm(x, peak=0.9):
    m = float(np.abs(x).max())
    return (x * (peak / m)).astype(np.float32) if m > 1e-9 else x.astype(np.float32)


# ----------------------------------------------------------------- effects
def _fire():
    # A body of low roar with crackles scattered through it. The crackles are
    # what makes it fire rather than wind - without them this is a hairdryer.
    n = _n(1.6)
    body = noise(1.6, lp=26, seed='fireb') * env(n, 0.25, 0, 1, 0.45) * 0.45
    r = _rng('firec')
    for _ in range(22):
        at = float(r.uniform(0.02, 1.45))
        c = noise(0.035, hp=3, seed=f'crk{at}') * env(_n(0.035), 0.001, 0, 1, 0.03)
        i = int(at * SR)
        body[i:i + len(c)] += c[:max(0, len(body) - i)] * float(r.uniform(0.10, 0.35))
    return norm(body, 0.55)


def _explosion():
    n = _n(1.5)
    crack = noise(0.09, hp=2, seed='crack') * env(_n(0.09), 0.0005, 0, 1, 0.08)
    thump = tone(120, 0.55, 32) * env(_n(0.55), 0.004, 0, 1, 0.5, 1.6)
    rumble = noise(1.5, lp=90, seed='rumb') * env(n, 0.02, 0, 1, 1.3) * 0.8
    return norm(mix(crack * 0.9, thump * 1.0, rumble * 0.7), 0.95)


def _blood():
    # A wet splat: a short bright burst with a low slap under it, then drips.
    splat = noise(0.13, lp=3, hp=12, seed='splat') * env(_n(0.13), 0.001, 0.02, .4, .1)
    slap = tone(180, 0.10, 70) * env(_n(0.10), 0.001, 0, 1, 0.09)
    out = mix(splat * 0.9, slap * 0.5)
    r = _rng('drip')
    for k in range(3):
        d = tone(float(r.uniform(700, 1300)), 0.05,
                 float(r.uniform(300, 500))) * env(_n(0.05), 0.001, 0, 1, 0.045)
        out = mix(out, after(0.22 + k * 0.19, d * 0.25))
    return norm(out, 0.8)


def _shake():
    # An earthquake is felt more than heard: almost all of this is under
    # 80 Hz, with a little grit on top so a phone speaker has something to
    # reproduce at all.
    n = _n(1.4)
    low = noise(1.4, lp=140, seed='quake') * env(n, 0.12, 0, 1, 0.8)
    grit = noise(1.4, lp=14, seed='grit') * env(n, 0.15, 0, 1, 0.9) * 0.16
    sub = tone(38, 1.4) * env(n, 0.10, 0, 1, 0.9) * 0.5
    return norm(mix(low, grit, sub), 0.85)


def _rain():
    n = _n(2.2)
    return norm(noise(2.2, lp=2, hp=9, seed='rain') * env(n, 0.4, 0, 1, 0.6), 0.42)


def _snow():
    # Snow makes no sound, so this is the room going quiet: a very soft wide
    # hiss that swells and falls. Silence would be the honest choice and reads
    # as a bug.
    n = _n(2.2)
    return norm(noise(2.2, lp=40, seed='snow') * env(n, 0.8, 0, 1, 1.0), 0.20)


def _lightning():
    crack = noise(0.06, hp=2, seed='ltc') * env(_n(0.06), 0.0004, 0, 1, 0.05)
    tail = noise(1.9, lp=70, seed='ltt') * env(_n(1.9), 0.05, 0, 1, 1.5)
    return norm(mix(crack * 1.0, after(0.10, tail * 0.55)), 0.9)


def _sparks():
    out = np.zeros(_n(0.9), np.float32)
    r = _rng('spark')
    for _ in range(16):
        at = float(r.uniform(0, 0.72))
        s = noise(0.03, hp=2, seed=f'sp{at}') * env(_n(0.03), 0.0005, 0, 1, 0.028)
        i = int(at * SR)
        out[i:i + len(s)] += s[:max(0, len(out) - i)] * float(r.uniform(0.3, 1.0))
    return norm(out, 0.5)


def _speedlines():
    # A whoosh is a band of noise whose centre moves. Approximated by crossing
    # a bright pass and a dark one in opposite directions, which is cheap and
    # sounds right.
    n = _n(0.55)
    e = env(n, 0.10, 0, 1, 0.4)
    bright = noise(0.55, hp=6, seed='wh1') * np.linspace(0.2, 1.0, n)
    dark = noise(0.55, lp=18, seed='wh2') * np.linspace(1.0, 0.2, n)
    return norm((bright * 0.7 + dark) * e, 0.55)


# ----------------------------------------------------------------- objects
# These are the opposite job. An effect is a thing happening in the world; an
# object arriving is a piece of PUNCTUATION, and punctuation is short, pitched
# and out of the way. Nothing here runs past a third of a second except the
# two that are literally a rhythm.
def _pluck(f, dur=0.20, to=None, amp=1.0, kind='sin'):
    n = _n(dur)
    return tone(f, dur, to, kind) * env(n, 0.004, 0, 1, dur * 0.85, 1.3) * amp


def _o_burger():                       # a soft wooden knock: something landing
    n = _n(0.16)
    return norm(mix(tone(190, 0.16, 120) * env(n, 0.002, 0, 1, 0.15, 1.5),
                    noise(0.05, lp=6, seed='bun') * env(_n(0.05), 0.001, 0, 1, .05) * .4), 0.7)


def _o_clock():                        # two ticks. A clock is never one tick
    tick = noise(0.02, hp=3, seed='tk') * env(_n(0.02), 0.0004, 0, 1, 0.018)
    return norm(mix(tick, after(0.30, tick * 0.8)), 0.55)


def _o_heart():                        # lub-dub, low and close
    a = tone(62, 0.13, 45) * env(_n(0.13), 0.006, 0, 1, 0.12, 1.4)
    b = tone(56, 0.16, 40) * env(_n(0.16), 0.006, 0, 1, 0.15, 1.4)
    return norm(mix(a, after(0.22, b * 0.8)), 0.75)


def _o_question():                     # a rise. Every language does this
    return norm(_pluck(430, 0.24, 700), 0.6)


def _o_bang():                         # two-tone alert, the international "oi"
    return norm(mix(_pluck(880, 0.13), after(0.13, _pluck(660, 0.20))), 0.7)


def _o_skull():                        # a drop into nothing
    n = _n(0.42)
    return norm(mix(tone(300, 0.42, 70) * env(n, 0.004, 0, 1, 0.40, 1.5),
                    noise(0.42, lp=60, seed='sk') * env(n, 0.02, 0, 1, .4) * .3), 0.7)


def _o_bulb():                         # the idea. A bright ding with a fifth
    return norm(mix(_pluck(1180, 0.34, amp=0.9),
                    _pluck(1770, 0.30, amp=0.45)), 0.6)


def _o_money():                        # a little till: three bright metal hits
    out = np.zeros(_n(0.42), np.float32)
    for k, f in enumerate((1500, 2100, 2600)):
        p = _pluck(f, 0.13, amp=0.7 - k * 0.15)
        i = int(k * 0.055 * SR)
        out[i:i + len(p)] += p[:max(0, len(out) - i)]
    return norm(out, 0.55)


def _o_pill():                         # a small hard rattle
    out = np.zeros(_n(0.26), np.float32)
    r = _rng('pill')
    for k in range(4):
        at = 0.02 + k * float(r.uniform(0.035, 0.06))
        s = noise(0.02, hp=2, seed=f'pl{k}') * env(_n(0.02), 0.0004, 0, 1, 0.018)
        i = int(at * SR)
        out[i:i + len(s)] += s[:max(0, len(out) - i)] * float(r.uniform(0.5, 1.0))
    return norm(out, 0.45)


def _o_up():
    return norm(_pluck(420, 0.26, 950), 0.6)


def _o_down():
    return norm(_pluck(760, 0.30, 260), 0.6)


def _o_tick():                         # yes. Two notes, up
    return norm(mix(_pluck(880, 0.11), after(0.09, _pluck(1320, 0.22))), 0.6)


def _o_cross():                        # no. A flat buzz, deliberately ugly
    n = _n(0.24)
    return norm(tone(150, 0.24, 130, 'square') * env(n, 0.003, 0, 1, 0.20), 0.45)


def _o_brainicon():                    # a soft wobble: thinking, not deciding
    n = _n(0.40)
    wob = np.sin(2 * np.pi * 6.5 * np.arange(n) / SR) * 30
    tt = np.arange(n, dtype=np.float32) / SR
    ph = 2 * np.pi * np.cumsum(520 + wob) / SR
    return norm(np.sin(ph).astype(np.float32) * env(n, 0.02, 0, 1, 0.34), 0.45)


EFFECT = {'fire': _fire, 'explosion': _explosion, 'blood': _blood,
          'shake': _shake, 'rain': _rain, 'snow': _snow,
          'lightning': _lightning, 'sparks': _sparks,
          'speedlines': _speedlines}

OBJECT = {'burger': _o_burger, 'clock': _o_clock, 'heart': _o_heart,
          'question': _o_question, 'bang': _o_bang, 'skull': _o_skull,
          'bulb': _o_bulb, 'money': _o_money, 'pill': _o_pill,
          'up': _o_up, 'down': _o_down, 'tick': _o_tick, 'cross': _o_cross,
          'brainicon': _o_brainicon}

# How loud each goes into the mix, relative to the voice. An explosion is
# allowed to be an explosion; an object arriving is not allowed to compete
# with the sentence it is illustrating.
LEVEL = {'explosion': 0.62, 'shake': 0.50, 'lightning': 0.55, 'fire': 0.34,
         'blood': 0.44, 'sparks': 0.30, 'speedlines': 0.34, 'rain': 0.22,
         'snow': 0.14}
OBJECT_LEVEL = 0.30

_cache = {}

# Everything is levelled by RMS before the numbers above are applied, and this
# matters more than it looks. Peak-normalising a click and a rumble makes them
# the same on a meter and nowhere near the same in your ears - measured on the
# first version of this file, the tick came out at 0.036 RMS and the alert at
# 0.301, an eight-to-one difference nobody asked for. Levelling here means the
# numbers above are about intent - how loud SHOULD an explosion be - instead of
# an accident of how each one happens to be built.
FX_RMS = 0.15
OB_RMS = 0.17


def _fit(x, want, ceiling=0.97):
    r = float(np.sqrt((x ** 2).mean()))
    if r < 1e-9:
        return x
    y = x * (want / r)
    m = float(np.abs(y).max())
    return (y * (ceiling / m)).astype(np.float32) if m > ceiling else y.astype(np.float32)


def effect(name):
    """The sound of one effect, or None if it has none."""
    fn = EFFECT.get(name)
    if fn is None:
        return None
    if ('fx', name) not in _cache:
        _cache[('fx', name)] = _fit(fn(), FX_RMS)
    return _cache[('fx', name)]


def obj(name):
    """The sound of one object arriving, or None."""
    fn = OBJECT.get(name)
    if fn is None:
        return None
    if ('ob', name) not in _cache:
        _cache[('ob', name)] = _fit(fn(), OB_RMS)
    return _cache[('ob', name)]


def level(name):
    return LEVEL.get(name, 0.35)


# --------------------------------------------------------------- room tone
# The gaps between spoken lines were digital silence, and digital silence is
# the sound of a file that has stopped working. Every real place has a floor
# of noise under it - air moving, a fridge, traffic two streets away - and the
# ear notices its absence long before it notices its presence.
#
# One bed per SHELL rather than per location: there are 54 places but only ten
# kinds of space, and a kitchen and a bedroom sound the same. A handful of
# rooms that really do have a voice of their own override it below.
#
# All of it is filtered noise and slow modulation, generated to whatever
# length is asked for - so there is no loop point to hear, and still no file.

def _bed_noise(n, seed, lp=1, hp=0):
    x = _rng(seed).standard_normal(n).astype(np.float32)
    if lp > 1:
        # two cheap passes beat one expensive one: a box filter twice is much
        # closer to a real low-pass than a box filter once
        k = np.ones(lp, np.float32) / lp
        x = np.convolve(np.convolve(x, k, 'same'), k, 'same')
    if hp > 1:
        x = x - np.convolve(x, np.ones(hp, np.float32) / hp, 'same')
    m = float(np.abs(x).max()) or 1.0
    return x / m


def _slow(n, seed, hz=0.11, depth=0.35):
    """A very slow swell, so a bed breathes instead of sitting there."""
    t = np.arange(n, dtype=np.float32) / SR
    r = _rng(seed)
    out = np.zeros(n, np.float32)
    for k in range(3):
        out += np.sin(2 * np.pi * hz * float(r.uniform(0.5, 1.8)) * t
                      + float(r.uniform(0, 6.3)))
    return 1.0 - depth + depth * (out / 3.0 * 0.5 + 0.5)


def _amb_room(n, sd):        # any interior: air, and a hum you stop hearing
    return (_bed_noise(n, sd + 'r', lp=90) * 0.9
            + _bed_noise(n, sd + 'r2', lp=16) * 0.10) * _slow(n, sd)


def _amb_box(n, sd):         # a lift, a bunker, an airlock: machinery, close
    t = np.arange(n, dtype=np.float32) / SR
    return (_bed_noise(n, sd + 'b', lp=120) * 0.8
            + np.sin(2 * np.pi * 62 * t).astype(np.float32) * 0.12) * _slow(n, sd)


def _amb_aisle(n, sd):       # strip lights and a distant compressor
    t = np.arange(n, dtype=np.float32) / SR
    return (_bed_noise(n, sd + 'a', lp=70) * 0.75
            + np.sin(2 * np.pi * 100 * t).astype(np.float32) * 0.09
            + _bed_noise(n, sd + 'a2', lp=4, hp=40) * 0.05) * _slow(n, sd)


def _amb_street(n, sd):      # traffic, always further away than you think
    return (_bed_noise(n, sd + 's', lp=150) * 0.95
            + _bed_noise(n, sd + 's2', lp=30) * 0.14) * _slow(n, sd, 0.07, 0.45)


def _amb_land(n, sd):        # open ground: wind, and nothing else
    return _bed_noise(n, sd + 'l', lp=55) * _slow(n, sd, 0.06, 0.55)


def _amb_water(n, sd):       # surf. The swell IS the sound
    return _bed_noise(n, sd + 'w', lp=45) * _slow(n, sd, 0.13, 0.80)


def _amb_cave(n, sd):        # deep, dead, and a very long way underground
    return _bed_noise(n, sd + 'c', lp=200) * _slow(n, sd, 0.05, 0.40)


def _amb_space(n, sd):       # not silence - a ship's hull, felt more than heard
    t = np.arange(n, dtype=np.float32) / SR
    return (np.sin(2 * np.pi * 44 * t).astype(np.float32) * 0.5
            + _bed_noise(n, sd + 'v', lp=220) * 0.7) * _slow(n, sd, 0.04, 0.3)


def _amb_hospital(n, sd):    # a ward: air, and a monitor a long way off
    out = _amb_room(n, sd) * 0.9
    beep = tone(1180, 0.09) * env(_n(0.09), 0.004, 0, 1, 0.08)
    every = int(SR * 3.4)
    for i in range(0, n - len(beep), every):
        out[i:i + len(beep)] += beep * 0.045
    return out


def _amb_restaurant(n, sd):  # a room with people in it, none of them near you
    return (_bed_noise(n, sd + 'm', lp=60) * 0.8
            * (0.6 + 0.4 * _slow(n, sd + 'm2', 0.8, 1.0))) * _slow(n, sd)


AMBIENCE = {
    'room': _amb_room, 'box': _amb_box, 'aisle': _amb_aisle,
    'street': _amb_street, 'land': _amb_land, 'water': _amb_water,
    'beach': _amb_water, 'cave': _amb_cave, 'space': _amb_space,
    'sky': _amb_land,
    # the few that really do have a voice of their own
    'hospital': _amb_hospital, 'restaurant': _amb_restaurant,
}

# How loud a bed sits under everything else. Deliberately barely there: you
# should notice it only when it stops.
AMB_RMS = 0.016
AMB_LEVEL = {'space': 0.7, 'cave': 0.8, 'land': 1.0, 'water': 1.3,
             'street': 1.2, 'aisle': 1.1, 'restaurant': 1.1}


def ambience(kind, n, seed='amb'):
    """`n` samples of the room tone for one kind of place, or None."""
    fn = AMBIENCE.get(kind)
    if fn is None or n <= 0:
        return None
    a = fn(int(n), str(seed))
    r = float(np.sqrt((a ** 2).mean()))
    if r < 1e-9:
        return None
    return (a * (AMB_RMS * AMB_LEVEL.get(kind, 1.0) / r)).astype(np.float32)


def amb_kind(bg, shell=None):
    """Which room tone a location gets: its own if it has one, else its shell's.

    Cards, black frames and diagrams return None on purpose - but the mixer
    carries the previous bed across them rather than cutting to silence, since
    a title card is a cut, not a teleport to a soundproof room.
    """
    if bg in AMBIENCE:
        return bg
    return shell if shell in AMBIENCE else None


# ------------------------------------------------------- transition sounds
# Ten transitions and every one of them was silent. Every editor alive puts a
# sound on a whip or a slide, and the reason is not decoration: a cut with a
# sound on it reads as a decision, and a cut without one reads as the file
# skipping. The two that are meant to be quiet stay quiet.
def _tr_whoosh(fast=1.0, bright=1.0):
    d = 0.42 / fast
    n = _n(d)
    e = env(n, 0.14 * d / 0.42, 0, 1, 0.30 * d / 0.42)
    hi = noise(d, hp=int(6 / bright) or 1, seed='trw1') * np.linspace(0.15, 1.0, n)
    lo = noise(d, lp=22, seed='trw2') * np.linspace(1.0, 0.15, n)
    return norm((hi * 0.8 * bright + lo) * e, 0.75)


def _tr_flash():
    return norm(mix(noise(0.05, hp=2, seed='trf') * env(_n(0.05), 0.0005, 0, 1, .045),
                    _pluck(1800, 0.20, 900, 0.5)), 0.7)


def _tr_stutter():
    out = np.zeros(_n(0.34), np.float32)
    for k in range(6):
        s = noise(0.022, lp=3, hp=14, seed=f'trs{k}') * env(_n(0.022), 0.001, 0, 1, .02)
        i = int((0.012 + k * 0.052) * SR)
        out[i:i + len(s)] += s * (1.0 - k * 0.13)
    return norm(out, 0.6)


def _tr_swell():
    n = _n(0.7)
    return norm(noise(0.7, lp=110, seed='trsw') * env(n, 0.35, 0, 1, 0.3), 0.5)


TRANSITION = {
    'wipe': lambda: _tr_whoosh(1.25, 1.1),
    'slide': lambda: _tr_whoosh(1.35, 0.9),
    'zoom': lambda: _tr_whoosh(1.5, 1.3),
    'paper': lambda: _tr_whoosh(1.1, 1.2),
    'iris': lambda: _tr_whoosh(0.9, 0.7),
    'blinds': _tr_stutter,
    'blocks': _tr_stutter,
    'flash': _tr_flash,
    'fade': _tr_swell,
    # `dissolve` and `cut` get nothing. A dissolve is the one transition whose
    # whole job is to be unnoticed, and putting a whoosh on it would undo that.
}
TRANS_LEVEL = {'flash': 0.34, 'fade': 0.20, 'blinds': 0.24, 'blocks': 0.24}
TRANS_RMS = 0.11


def transition(name):
    """The sound of one transition, or None if it is meant to be silent."""
    fn = TRANSITION.get(name)
    if fn is None:
        return None
    if ('tr', name) not in _cache:
        _cache[('tr', name)] = _fit(fn(), TRANS_RMS)
    return _cache[('tr', name)]


def trans_level(name):
    return TRANS_LEVEL.get(name, 0.30)

# ------------------------------------------------- the body and the mind
# Eleven more, for the two subjects this channel keeps coming back to. The
# rule that shaped all of them: an inner state is not an event, so most of
# these have no attack at all - they arrive by being already there. A hard
# transient would turn a feeling into a thing that just happened.
def _sweat():
    # Almost nothing. Effort you can hear is breath, not perspiration, so this
    # is a slow damp swell rather than any kind of drip.
    n = _n(1.6)
    return norm(noise(1.6, lp=26, seed='swt') * env(n, 0.55, 0, 1, 0.7), 0.22)


def _steam():
    n = _n(1.7)
    hiss = noise(1.7, lp=3, hp=12, seed='stm') * env(n, 0.30, 0, 1, 0.9)
    return norm(hiss, 0.38)


def _pump():
    # A low swell that arrives and holds, with a bright edge riding up it.
    n = _n(1.0)
    low = tone(58, 1.0, 96) * env(n, 0.22, 0, 1, 0.5)
    air = noise(1.0, lp=9, seed='pmp') * np.linspace(0.1, 1.0, n) * 0.5
    return norm(mix(low, air) * env(n, 0.18, 0, 1, 0.5), 0.62)


def _tear():
    # A rip: bright noise whose density falls away, twice.
    a = noise(0.30, hp=3, seed='tr1') * env(_n(0.30), 0.004, 0, 1, 0.26)
    b = noise(0.22, hp=4, seed='tr2') * env(_n(0.22), 0.004, 0, 1, 0.20)
    return norm(mix(a, after(0.34, b * 0.7)), 0.60)


def _pulse():
    # Lub-dub, four times, close and low. The same shape as the heart object
    # but going on long enough to sit under a whole line.
    out = np.zeros(_n(2.6), np.float32)
    at = 0.0
    for _k in range(4):
        for off, f, amp in ((0.0, 54, 1.0), (0.16, 44, 0.72)):
            h = tone(f, 0.16, f * 0.7) * env(_n(0.16), 0.006, 0, 1, 0.14) * amp
            i = int((at + off) * SR)
            out[i:i + len(h)] += h[:max(0, len(out) - i)]
        at += 0.62
    return norm(out, 0.66)


def _spiral():
    # A tone that keeps rising and never arrives. Two copies an octave apart,
    # one fading in as the other fades out, so the climb has no top - which is
    # the whole point of the picture it goes under.
    n = _n(2.4)
    out = np.zeros(n, np.float32)
    for k in range(3):
        ph = np.linspace(k / 3.0, k / 3.0 + 1.0, n) % 1.0
        f = 150.0 * (2.0 ** (ph * 2.4))
        tt = np.arange(n, dtype=np.float32) / SR
        w = np.sin(2 * np.pi * np.cumsum(f) / SR).astype(np.float32)
        # loudest in the middle of each sweep, silent at the joins
        out += w * (np.sin(ph * np.pi) ** 2).astype(np.float32)
    return norm(out * env(n, 0.35, 0, 1, 0.6), 0.42)


def _haze():
    # A drone with no edges. Two tones a hair apart, so they beat slowly
    # against each other and nothing ever settles.
    n = _n(2.6)
    a = tone(96, 2.6) * 0.6
    b = tone(96.7, 2.6) * 0.6
    air = noise(2.6, lp=50, seed='hz') * 0.5
    return norm(mix(a, b, air) * env(n, 0.9, 0, 1, 1.0), 0.30)


def _double():
    # The same short tone twice, too close together to hear as two.
    a = tone(220, 0.5, 214) * env(_n(0.5), 0.06, 0, 1, 0.4)
    b = tone(219, 0.5, 213) * env(_n(0.5), 0.06, 0, 1, 0.4)
    return norm(mix(a, after(0.045, b * 0.8)), 0.40)


def _static():
    n = _n(1.6)
    # bright and unfiltered, swelling and falling twice - the sound of not
    # being able to hear yourself
    swell = (0.5 - 0.5 * np.cos(np.linspace(0, 4 * np.pi, n))).astype(np.float32)
    return norm(noise(1.6, hp=3, seed='stc') * (0.35 + 0.65 * swell), 0.46)


def _closein():
    # Everything getting lower and nearer. A falling tone under a rising
    # rumble, with no transient anywhere in it.
    n = _n(2.2)
    fall = tone(150, 2.2, 46) * env(n, 0.5, 0, 1, 0.9)
    rum = noise(2.2, lp=90, seed='cin') * np.linspace(0.15, 1.0, n)
    return norm(mix(fall * 0.8, rum), 0.52)


def _flashback():
    # The one here that IS an event. Backwards-sounding: a swell into a hit,
    # because an intrusive memory is over before it is understood.
    n = _n(0.9)
    rise = noise(0.55, lp=6, seed='fbr') * np.linspace(0.0, 1.0, _n(0.55)) ** 2.2
    hit = noise(0.30, hp=2, seed='fbh') * env(_n(0.30), 0.001, 0, 1, 0.28)
    low = tone(70, 0.35, 40) * env(_n(0.35), 0.002, 0, 1, 0.32) * 0.8
    return norm(mix(rise * 0.7, after(0.55, hit), after(0.55, low)), 0.86)


EFFECT.update({
    'sweat': _sweat, 'steam': _steam, 'pump': _pump, 'tear': _tear,
    'pulse': _pulse, 'spiral': _spiral, 'haze': _haze, 'double': _double,
    'static': _static, 'closein': _closein, 'flashback': _flashback,
})
# How loud each sits against the narration. The inner-state ones are quiet on
# purpose: they are a colour under the voice, not a thing that happens to it.
LEVEL.update({
    'sweat': 0.30, 'steam': 0.42, 'pump': 0.55, 'tear': 0.60, 'pulse': 0.50,
    'spiral': 0.42, 'haze': 0.34, 'double': 0.40, 'static': 0.46,
    'closein': 0.50, 'flashback': 0.85,
})
