"""'sketch' style - stick-figure bodies, oversized hand-drawn faces.

A different art direction from `studio`: instead of cel-shaded volumes, this is
flat saturated colour with heavy black linework, black stick-figure bodies, and
big expressive heads carrying all the character.

Two things make it read as hand-drawn rather than computed:

  * every outline is jittered by a *seeded* RNG, so lines wobble like ink but
    do not shimmer between frames (the seed is derived from the shape, not the
    frame number)
  * shapes are drawn as wobbled polygons with a separate stroked outline pass,
    rather than as perfect primitives

Backgrounds are horizontal bands (sky / treeline / water / ground) plus
scattered props, which is also what makes a native 9:16 render cheap here: a
band layout adapts to any aspect ratio, so nothing has to be re-composed.

The pose and mood vocabulary matches the `studio` style, so the same script
renders in either.
"""
import numpy as np, os, re, sys, json, math, random, zlib
from PIL import Image, ImageDraw
import fonts as _fonts
import tts
import pixel as _px
import variants as _var
import effects as _fx
import places as _pl
import transitions as _tr
import rich_art as _rich
import director as _dir

OW, OH = 1280, 720           # output
SS = 2                       # supersampling
RW, RH = OW * SS, OH * SS
FPS = 24                     # see FRAME_BASE below
# Everything timed in FRAMES rather than seconds was written when this was 12,
# so it is all scaled by how far the real rate has moved from that. Blinks,
# the talking head-wobble and the loading spinners would otherwise run at
# double speed the moment the frame rate changed - which is exactly the kind
# of bug that looks like a style.
FRAME_BASE = 12.0


def fscale():
    """How many real frames there now are per frame of the original timing."""
    return FPS / FRAME_BASE
LEAD = 0.20          # matches the mixer's lead-in (see audio.py)
# the speaker names that mean 'a voice with no body on screen'
# Every face that keeps the bloodshot eye. Ten more than there were, and the
# eye is deliberately identical across all of them - what changes is how far
# the lid comes down, how far the two pupils disagree, and the mouth. Losing
# the red would lose the entire point of the set.
STONED_FACES = ('stoned', 'drunk',
                'baked', 'blazed', 'zonked', 'giggly', 'munchies', 'couch',
                'paranoid', 'blissed', 'glazed', 'wasted')
# how heavy the lid sits, and how far the pupils wander apart
STONED_LID = {'stoned': 1.00, 'drunk': 0.86, 'baked': 1.18, 'blazed': 1.42,
              'zonked': 1.30, 'giggly': 1.05, 'munchies': 0.78, 'couch': 1.34,
              'paranoid': 0.30, 'blissed': 1.16, 'glazed': 0.94, 'wasted': 1.22}
STONED_SQUINT = {'stoned': 0.30, 'drunk': 0.16, 'baked': 0.34, 'blazed': 0.20,
                 'zonked': 0.44, 'giggly': 0.26, 'munchies': 0.38,
                 'couch': 0.18, 'paranoid': 0.52, 'blissed': 0.10,
                 'glazed': 0.06, 'wasted': 0.62}

NARR_SPEAKERS = ('narr', 'narrator', 'narration', 'voiceover', 'vo')
PORTRAIT = False
# Character height as a fraction of frame height. This came down from 0.60 /
# 0.50 in two steps when the locations stopped being a wall and a floor:
# against a detailed background a figure at 60% of frame height covers the
# place it is standing in, and the whole point of building the place is to see
# it. The camera still pushes in for close shots, so a face that matters is
# still delivered big - this only sets how a person sits in a wide.
CHAR_FRAC = 0.44
GROUNDY = 0.90


class _Cache(dict):
    """A dict that forgets its oldest entry once it is full.

    Backgrounds are cached because drawing one costs far more than reusing it,
    and with five locations an unbounded dict was free. With fifty locations
    and ten variants each it is not: one supersampled 16:9 frame is about
    11 MB, so a script that visits thirty different places would hold a third
    of a gigabyte of pictures it has already finished with.

    A cap of a couple of dozen keeps every background in a normal scene alive -
    beats revisit the same handful of places constantly - while putting a
    ceiling on the worst case.
    """

    def __init__(self, cap=24):
        super().__init__()
        self.cap = cap

    def __setitem__(self, k, v):
        if k in self:
            super().__delitem__(k)
        super().__setitem__(k, v)
        while len(self) > self.cap:
            super().__delitem__(next(iter(self)))

    def __getitem__(self, k):
        v = super().__getitem__(k)          # touch: most recently used goes last
        super().__delitem__(k)
        super().__setitem__(k, v)
        return v


def set_format(w, h, ss=2):
    """Reconfigure for a different output size (used for the native 9:16 pass)."""
    global OW, OH, SS, RW, RH, PORTRAIT, CHAR_FRAC, GROUNDY
    global _bg_cache, _fg_cache, _bg_deco_cache, _vig, _vig_i
    OW, OH, SS = w, h, ss
    if THEME.get("engine") == "pixel":
        # paint at the real grid; the frame is scaled up afterwards with no
        # interpolation. Supersampling here would be antialiasing, which is
        # the one thing pixel art must not have.
        SS = THEME["scale"]
        RW, RH = w // SS, h // SS
    else:
        RW, RH = w * ss, h * ss
    PORTRAIT = h > w
    CHAR_FRAC = 0.38 if PORTRAIT else 0.44
    GROUNDY = 0.82 if PORTRAIT else 0.90
    _bg_cache = _Cache(20)
    _fg_cache = _Cache(8)
    _bg_deco_cache = _Cache(24)
    _vig = _vig_i = None


def font(sz, bold=True):
    return _fonts.get(int(sz * (OW / 1280.0) * (1.35 if PORTRAIT else 1.0)),
                      'bold' if bold else 'regular')


# ----------------------------------------------------------------- palette
INK = (24, 22, 26)
P = dict(
    grass=(176, 196, 56), grass2=(156, 178, 48), grassdk=(96, 122, 52),
    water=(150, 208, 232), sky=(176, 214, 236),
    bark=(112, 80, 58), leaf=(96, 132, 56),
    face=(250, 250, 246),
    wall=(226, 214, 190), wall2=(206, 192, 166),
    floor=(196, 166, 132), floor2=(172, 142, 110),
    nightsky=(46, 54, 92), nightwall=(70, 78, 112), nightfloor=(58, 62, 92),
    wood=(150, 108, 68), cloth=(196, 96, 88), cloth2=(84, 148, 168),
    white=(250, 250, 246), paper=(238, 236, 228),
    red=(216, 78, 70), yellow=(246, 200, 72), green=(112, 176, 96),
    blue=(96, 150, 216), purple=(158, 118, 198),
    brain=(238, 176, 182),
)
HAIRS = [(96, 66, 44), (58, 46, 40), (140, 110, 70), (168, 168, 172), (120, 82, 52)]

_P0 = dict(P)                      # the untouched sketch palette, to restore from


# --------------------------------------------------------------- card text
# How big the letters are on a CARD, as a multiplier. Cards are the one place
# in this engine where the text IS the picture - a title, a list, an end card -
# and every one of them used to be a hard-coded number, so a line one word too
# long ran off the side of the frame and no script could do anything about it.
#
# A list rather than a bare number because it is set per beat and read from
# half a dozen drawing functions that have no way of being passed it.
CARD_TEXT = [1.0]


def cfont(sz, bold=True):
    """A font for card text, scaled by whatever the beat asked for."""
    return font(max(9, int(round(sz * CARD_TEXT[0]))), bold)


def _blend(a, b, f):
    """Mix two palette colours. Used where a scene needs a tone the palette
    does not name - a night field is not any of grass, grassdk or nightfloor."""
    return tuple(int(x + (y - x) * f) for x, y in zip(a, b))


# ----------------------------------------------------------------- art styles
# A style is not a second drawing program. Every picture in here is already made
# of four questions - how much does a line wobble, how thick is it, is a limb a
# black stick or a filled tube, is an eye a cartoon eyeball or a dot - and a
# style is just a different set of answers. So a new look costs one dict, not
# one thousand lines, and every scene, pose, prop and diagram we already have
# gets it for free.
#
# Keep the names here in step with screenplay.STYLES, which is what the parser,
# the docs and the editor's picker all read from.
THEMES = {
    "sketch": dict(
        name="sketch", label="Sketchbook",
        ink=(24, 22, 26),
        wobble=1.0,          # how hand-drawn the line is
        weight=1.0,          # outline thickness multiplier
        limbs="stick",       # stick = black line | tube = filled and outlined
        eyes="cartoon",      # cartoon = eyeball + lid | dot = solid dot
        nose=True, cheeks=False, cheeklines=True, brows="always", grass="ink",
        decor=None,
        palette={},
        hairs=list(HAIRS),
        # This style's default face is white and stays white - that is the
        # look. But a dial that exists has to work, so the tones are here for
        # anyone who asks for one; skin_auto pins the default to the first.
        skins=[(250, 250, 246), (240, 224, 204), (224, 196, 168),
               (198, 158, 124), (158, 116, 86)],
        skin_auto=0,
        shirts=[(24, 22, 26)],
        pants=[(24, 22, 26)],
    ),
    "pastel": dict(
        name="pastel", label="Pastel",
        ink=(48, 42, 46),
        wobble=0.16,
        weight=1.55,
        limbs="tube",
        eyes="dot",
        nose=False, cheeks=True, cheeklines=False, brows="strong", grass="colour",
        decor="squiggle",
        palette=dict(
            grass=(188, 202, 160), grass2=(168, 186, 142), grassdk=(128, 148, 108),
            water=(170, 206, 202), sky=(214, 228, 226),
            bark=(150, 118, 96), leaf=(140, 168, 124),
            wall=(240, 230, 214), wall2=(226, 214, 196),
            floor=(208, 182, 154), floor2=(190, 162, 132),
            nightsky=(74, 84, 110), nightwall=(96, 104, 128), nightfloor=(80, 86, 110),
            wood=(190, 152, 112), cloth=(214, 146, 138), cloth2=(146, 178, 186),
            white=(250, 246, 238), paper=(247, 242, 232),
            red=(210, 124, 112), yellow=(232, 196, 132), green=(150, 180, 138),
            blue=(148, 178, 204), purple=(178, 158, 196),
            brain=(232, 186, 186), face=(244, 214, 190),
        ),
        skin_auto=None,            # pastel varies the tone by name
        hairs=[(86, 66, 52), (48, 42, 44), (176, 142, 96), (154, 150, 152), (150, 96, 72)],
        skins=[(250, 228, 212), (238, 204, 170), (216, 172, 138),
               (184, 130, 98), (146, 100, 74)],
        # no colour in here may sit near a skin tone, or somebody eventually
        # renders looking undressed
        shirts=[(214, 146, 138), (150, 178, 146), (228, 190, 120),
                (150, 180, 206), (186, 166, 200), (118, 164, 164),
                # deeper tones, so the mid skin tones still have a wardrobe:
                # a shirt has to be far from the skin, and pale-on-tan is not
                (96, 140, 160), (132, 120, 168), (108, 156, 128), (200, 96, 92)],
        pants=[(108, 116, 134), (142, 128, 112), (94, 112, 112), (152, 122, 122)],
    ),
}
_PIXEL_PALETTE = dict(
    grass=(122, 160, 106), grass2=(104, 140, 92), grassdk=(84, 116, 76),
    water=(110, 160, 180), sky=(150, 190, 210),
    bark=(120, 90, 66), leaf=(96, 140, 92),
    wall=(228, 214, 194), wall2=(210, 196, 176),
    floor=(190, 158, 124), floor2=(170, 140, 108),
    nightsky=(52, 60, 88), nightwall=(72, 80, 108), nightfloor=(58, 64, 88),
    wood=(176, 132, 88), cloth=(198, 118, 110), cloth2=(120, 160, 176),
    white=(246, 244, 236), paper=(238, 232, 218),
    red=(196, 92, 88), yellow=(226, 186, 104), green=(122, 170, 110),
    blue=(120, 156, 200), purple=(160, 132, 186),
    brain=(220, 160, 164), face=(240, 200, 168),
)
_PIXEL_LOOK = dict(
    ink=(26, 24, 30), wobble=0.0, weight=1.0,
    limbs="tube", eyes="dot", nose=False, cheeks=True, cheeklines=False,
    brows="strong", grass="colour", decor=None,
    palette=_PIXEL_PALETTE,
    hairs=[(90, 60, 44), (46, 42, 46), (176, 146, 96), (156, 152, 154), (150, 92, 66)],
    skins=[(248, 220, 196), (240, 200, 168), (214, 166, 130),
           (180, 126, 92), (140, 96, 70)],
    skin_auto=None,
    shirts=[(198, 118, 110), (128, 168, 124), (226, 186, 104), (120, 156, 200),
            (168, 140, 190), (104, 160, 160), (88, 128, 152), (196, 96, 92)],
    pants=[(96, 110, 132), (128, 116, 100), (86, 104, 104), (140, 112, 112)],
)
# Painted at the grid size and blown up by a whole number. `scale` is the only
# difference between these two: 4 gives a 320x180 canvas and a detailed
# sprite, 20 gives 64x36 and a chunky one. Both divide 1280x720 AND 1080x1920
# exactly, which is what makes a clean vertical cut possible at all.
THEMES["pixel"] = dict(_PIXEL_LOOK, name="pixel", label="Pixel",
                       engine="pixel", scale=4)
# Both styles use the shared pose/prop renderer; only proportions and marks change.
# `minimal`, `toon` and `blob` are no longer styles a script can ask for
# (inkline replaced them). Their dicts stay because doodle is built from
# minimal's and the parser refuses the names, so nothing can select them.
THEMES["minimal"] = dict(THEMES["sketch"], name="minimal", label="Minimal Stick",
    wobble=0.22, weight=0.66, nose=False, cheeklines=False, brows="strong",
    eyes="minimal", look_defaults=dict(hair="bald", head="round"),
    palette=dict(THEMES["pastel"]["palette"],
        paper=(255,250,240), white=(255,250,240), wall=(255,250,240),
        wall2=(245,240,230), floor=(238,231,217), floor2=(229,222,208),
        sky=(250,248,239), grass=(227,232,218), grass2=(211,220,204),
        grassdk=(171,184,163), leaf=(184,200,175), water=(207,221,220)),
    skins=[(255,250,240), (240,224,204), (224,196,168),
           (198,158,124), (158,116,86)])
THEMES["chibi"] = dict(THEMES["pastel"], name="chibi", label="Chibi",
    wobble=0.06, weight=1.0, eyes="chibi", body_scale=0.67, head_scale=1.95, height_scale=0.62,
    look_defaults=dict(head="round"), decor=None,
    palette=dict(THEMES["pastel"]["palette"], paper=(251,231,240),
                 wall=(249,229,239), wall2=(235,214,233),
                 floor=(220,201,220), floor2=(204,183,207),
                 cloth=(170,151,202), cloth2=(139,188,190)))
# --------------------------------------------------------------------- toon
# The style this channel was actually trying to be. `sketch` draws a fully
# rendered head on four black lines, and the mismatch is what makes a frame
# look unfinished - the face is finished and the body is a diagram of one.
#
# Everything below the neck already existed: `pastel` fills its limbs and
# puts a shirt on. What it does not have is the register - its line is almost
# ruled and its colour is deliberately washed out, which is a different and
# quieter kind of video. So this is pastel's body with a bold drawn outline
# and colour turned back up, plus the five details a clothed figure needs and
# a stick figure never did.
#
# Those five are dials with safe defaults, read through THEME.get, so every
# other style is untouched by all of it.
THEMES["toon"] = dict(THEMES["pastel"], name="toon", label="Cartoon",
    ink=(22, 20, 24),
    wobble=0.30,            # a drawn line, not a ruled one
    weight=1.70,            # the heavy outline the whole look sits on
    eyes="dot", nose=False, cheeks=False, cheeklines=False,
    brows="always", decor=None,
    neck=True,              # a head that is attached to the body
    neck_lift=0.34,         # and lifted far enough to have room to be
    hands="mitt",           # a hand pointing the way the arm points
    shoes="drawn",          # a shoe, not a dark lump on the end of a leg
    collar=True,            # where the shirt stops and the person starts
    hand_ink=0.50,          # a hand over a face, drawn with a lighter line
    hand_shade=0.30,        # and a shade darker, so it reads as in front
    shade=0.13,             # how far the underside goes down toward the ink
    palette=dict(THEMES["pastel"]["palette"],
        paper=(252, 248, 240), white=(255, 253, 248),
        wall=(246, 234, 214), wall2=(232, 216, 192),
        floor=(206, 168, 128), floor2=(186, 148, 108),
        sky=(168, 214, 236), grass=(150, 194, 116), grass2=(126, 174, 98),
        grassdk=(96, 142, 74), leaf=(110, 162, 96), bark=(140, 100, 72),
        water=(110, 180, 200), wood=(196, 148, 100),
        cloth=(226, 110, 102), cloth2=(112, 168, 186),
        red=(226, 82, 76), yellow=(244, 196, 88), green=(122, 182, 104),
        blue=(110, 164, 214), purple=(172, 138, 200),
        face=(248, 212, 184)),
    hairs=[(70, 50, 40), (34, 30, 32), (186, 146, 88), (150, 146, 150),
           (158, 88, 62)],
    skins=[(252, 224, 200), (240, 200, 166), (214, 166, 128),
           (176, 122, 88), (134, 90, 66)],
    # Nothing in here may sit near a skin tone, or somebody eventually
    # renders looking undressed.
    shirts=[(228, 96, 88), (86, 166, 148), (240, 186, 78), (92, 142, 204),
            (168, 122, 200), (232, 132, 72), (72, 158, 108), (206, 92, 140)],
    pants=[(64, 80, 108), (108, 92, 76), (72, 96, 96), (128, 72, 76),
           (52, 58, 72)])
# --------------------------------------------------------------------- blob
# The other thing the reference videos are. `toon` is a person drawn as a
# person: shoulders, a neck, clothes that are a different colour from the
# arms. This is a person drawn as one rounded shape - no neck, no join
# anywhere, limbs that come out of the body like noodles and end in mittens,
# and the whole figure in a single colour with a heavy line round it.
#
# It is a different design, not a different renderer. Every number below is
# already a dial something else reads; what makes the look is which numbers
# and how far.
THEMES["blob"] = dict(THEMES["toon"], name="blob", label="Blob",
    # Warm dark brown, not black. Pure black outlines are what makes a flat
    # drawing look like clip art, and every one of these shows are drawn in
    # a brown or a deep plum for that reason.
    ink=(54, 41, 46),
    wobble=0.08,            # an inked line, near enough to clean
    weight=2.05,            # and a very heavy one - this is the whole look
    # Brows only when there is something to raise them about. A blank round
    # face is the joke in this style, and a face wearing eyebrows at rest is
    # not blank.
    brows="strong",
    neck=False, neck_lift=0.0, collar=False,
    limb_scale=1.18,        # noodles, but not sausages
    shade=0.055,            # barely - a flat figure with one soft underside
    hand_ink=0.42, hand_shade=0.16,
    # Short and round, but not small: height_scale takes the legs away
    # and body_scale has to put the size back, or the figure shrinks to a
    # dot in a wide shot.
    body_scale=1.34, head_scale=1.48, height_scale=0.50,
    arm_out=30.0,           # so a mitten clears the belly and can be seen
    clothes="skin",         # the character is one shape in one colour
    look_defaults=dict(body="round", head="round", hair="bald"),
    skin_auto=0,
    skins=[(252, 251, 247), (240, 214, 190), (216, 176, 142),
           (176, 128, 96), (128, 88, 68)],
    shirts=[(226, 84, 78), (86, 158, 148), (238, 188, 84), (96, 140, 200),
            (164, 120, 196), (120, 124, 132), (72, 156, 108)],
    pants=[(84, 92, 112), (108, 92, 76), (72, 96, 96), (60, 64, 78)])
# ------------------------------------------------------------------ doodle
# The explainer-channel construction: a perfect circle head with no neck,
# two dot eyes, thin brows that carry the whole expression, one curved
# mouth line, thin uniform black stick limbs, rounded black mitten hands
# and feet, flat solid fills and nothing else.
#
# Which is `minimal` with four changes, because `minimal` was already most
# of the way there: the eyes become solid dots, the brows come back at
# rest (they are the expression in this style, so hiding them at neutral
# hides the acting), the limbs get mittens on the ends, and the face stops
# being white - a channel that tells stories about people needs skin
# tones, and this one has no other place to put them.
#
# The palette is the storyboard's own: muted ochre grass, a slate-blue
# ridge, a pale gray-blue sky, and a warm cream for the explanatory
# backgrounds.
THEMES["doodle"] = dict(THEMES["minimal"], name="doodle", label="Doodle",
    ink=(26, 24, 26),
    wobble=0.05,            # uniform, thin, clean - never sketchy
    weight=0.92,
    eyes="dot", nose=False, cheeks=False, cheeklines=False, brows="always",
    stick_hands=1.35,       # the mittens
    look_defaults=dict(head="round"),
    skin_auto=None,         # the face is a person's, so it varies by name
    palette=dict(THEMES["pastel"]["palette"],
        paper=(250, 244, 232), white=(252, 248, 240),
        wall=(248, 242, 230), wall2=(236, 228, 212),
        floor=(150, 120, 92), floor2=(132, 104, 78),
        sky=(198, 214, 224), nightsky=(104, 92, 118),
        nightwall=(112, 104, 122), nightfloor=(92, 82, 96),
        grass=(198, 172, 116), grass2=(182, 156, 102),
        grassdk=(152, 128, 82),
        bark=(92, 70, 54), leaf=(74, 104, 72),
        water=(138, 176, 196), wood=(150, 116, 84),
        cloth=(140, 96, 70), cloth2=(130, 120, 108),
        red=(186, 92, 68), yellow=(222, 178, 92), green=(96, 138, 92),
        blue=(110, 150, 180), purple=(150, 128, 160),
        face=(236, 206, 178), brain=(214, 168, 168)),
    hairs=[(70, 52, 40), (40, 34, 32), (120, 92, 66), (150, 146, 150),
           (92, 72, 56)],
    skins=[(236, 206, 178), (216, 176, 142), (188, 140, 104),
           (150, 104, 76), (110, 78, 58)],
    # Hide colours, because this is what the people in it are wearing.
    shirts=[(110, 82, 62), (118, 118, 84), (176, 142, 88), (150, 96, 68),
            (128, 116, 100), (170, 106, 80), (92, 130, 132)],
    pants=[(96, 80, 64), (110, 92, 72), (84, 76, 66)])
_rich.direct_themes(THEMES, _P0)
# Inkline: the vector engine (inkline.py). The theme is the sketch look's
# dials so that anything reading THEME - captions, swatches, the format - gets
# sane answers; `engine` is what routes drawing to the SVG rasteriser.
THEMES["inkline"] = dict(THEMES["sketch"], name="inkline", label="Inkline",
                         engine="svg")
THEME = dict(THEMES["sketch"])
P.update(THEME["palette"])


def set_theme(name):
    """Switch the whole engine to another look. Safe to call between renders."""
    global THEME, INK, _bg_cache, _fg_cache, _bg_deco_cache, _vig, _vig_i
    name = (name or "sketch").strip().lower()
    if name not in THEMES:
        raise SystemExit(f"\nERROR: unknown art style {name!r}. "
                         f"Try one of: {', '.join(THEMES)}\n")
    THEME = dict(THEMES[name])
    INK = THEME["ink"]
    _pixel = THEME.get("engine") == "pixel"
    P.clear()
    P.update(_P0)
    P.update(THEME["palette"])
    HAIRS[:] = THEME["hairs"]
    _bg_cache = _Cache(20)
    _fg_cache = _Cache(8)
    _bg_deco_cache = _Cache(24)
    _vig = _vig_i = None
    # The grid changes with the style, and it has to change BACK too. Switching
    # to a pixel style set the canvas to 320x180; switching away left it there,
    # so a pastel preview drawn after a pixel swatch rendered at grid size and
    # came out soft. Re-apply the format in both directions.
    if OW and OH:
        set_format(OW, OH, THEME["scale"] if _pixel else 2)
    return name


def _pick(seed, options):
    """Same character, same colours, every frame and every render."""
    return options[_rng(str(seed) + "col").randrange(len(options))]


def _apart(a, b, by=25):
    """Far enough apart to read as two things.

    This started at 95, which is much stricter than the eye needs: every shape
    here carries a dark outline, so a rose shirt against pale skin is plainly a
    shirt at a distance of 26. The case that actually looked wrong was a shirt
    within a few points of the skin - clay 206,158,124 against skin 204,156,126
    - and 25 rules that out while leaving the palette alone. Being stricter
    than necessary here is not free: it made the shirt depend on the skin."""
    return math.dist(a, b) >= by


def char_colours(seed, skin=None, shirt=None):
    """Skin, shirt and trousers for one character, stable across every frame.

    `skin` is an index chosen in the script; without one it comes from the name.

    The shirt steps along the list until it is clearly not the colour of the
    skin. Pick at random and sooner or later somebody comes out looking
    undressed, which is exactly the kind of thing a generator has to rule out
    rather than hope about."""
    tones = THEME["skins"]
    auto = THEME.get("skin_auto")
    if skin is not None:                       # the script asked for one
        skin = tones[int(skin) % len(tones)]
    elif auto is not None:                     # this style has a fixed default
        skin = tones[int(auto) % len(tones)]
    else:                                      # otherwise vary it by name
        skin = _pick(str(seed) + "sk", tones)
    # Pick from the WHOLE list, so the shirt depends on the name and nothing
    # else. Choosing from a skin-filtered list made the filter's length part of
    # the answer, so changing somebody's skin tone silently changed their
    # clothes as well. Only a genuine clash falls through to the alternative,
    # and that draws from the acceptable set with its own seed - walking to the
    # "next" acceptable colour funnels every rejection into the same successor
    # and dresses a whole cast in one shirt.
    tops = THEME["shirts"]
    if shirt is not None:                 # asked for by name in the script
        shirt = tops[int(shirt) % len(tops)]
    elif THEME.get("clothes") == "skin":
        # A style where the character IS one shape in one colour. Picking a
        # shirt that contrasts with the skin is exactly the wrong answer
        # here - the whole design is that there is nothing to contrast with.
        # A script that names a shirt still gets the shirt.
        return dict(skin=skin, shirt=skin, pants=skin)
    else:
        shirt = tops[_rng(str(seed) + "shcol").randrange(len(tops))]
        if not _apart(shirt, skin):
            ok = [c for c in tops if _apart(c, skin)] or list(tops)
            shirt = ok[_rng(str(seed) + "shalt").randrange(len(ok))]
    return dict(skin=skin, shirt=shirt,
                pants=_pick(str(seed) + "pt", THEME["pants"]))


# ----------------------------------------------------------------- hand-drawn
def _rng(seed):
    # crc32, not hash(): Python randomises string hashing per process, so hash()
    # would hand a character a different shirt in the preview than in the final
    # render, and a different one again tomorrow.
    return random.Random(zlib.crc32(str(seed).encode('utf-8')))


def jpts(pts, seed, amp, steps=3):
    """Subdivide and jitter a polyline so it reads as an inked stroke."""
    amp *= THEME["wobble"]
    r = _rng(seed)
    out = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        for k in range(steps):
            f = k / steps
            out.append((x0 + (x1 - x0) * f + r.uniform(-amp, amp),
                        y0 + (y1 - y0) * f + r.uniform(-amp, amp)))
    out.append(pts[-1])
    return out


def stroke(d, pts, w, seed, amp=None, fill=None, close=False):
    # `fill` defaults to the ink of whatever style is loaded, which is why it is
    # resolved here and not in the signature: a default argument would be frozen
    # to the sketch ink at import time and no style switch could ever move it.
    fill = INK if fill is None else fill
    amp = amp if amp is not None else w * 0.22
    w = w * THEME["weight"]
    p = jpts(list(pts) + ([pts[0]] if close else []), seed, amp)
    d.line(p, fill=fill, width=max(1, int(w)), joint='curve')
    # round the caps so limbs don't end in hard rectangles
    r = max(1, int(w / 2))
    for (x, y) in (p[0], p[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def wob_ellipse(cx, cy, rx, ry, seed, amp=0.022, n=54):
    amp *= THEME["wobble"]
    r = _rng(seed)
    return [(cx + math.cos(2 * math.pi * i / n) * rx * (1 + r.uniform(-amp, amp)),
             cy + math.sin(2 * math.pi * i / n) * ry * (1 + r.uniform(-amp, amp)))
            for i in range(n)]


def blob(d, pts, fill, w, seed, ink=None):
    d.polygon(pts, fill=fill)
    if w:
        stroke(d, pts, w, str(seed) + 'o', fill=INK if ink is None else ink, close=True)


def inset(pts, px):
    """Shrink a polygon toward its own centre by roughly `px`. Used to lay a
    colour fill inside an ink silhouette without redrawing the shape."""
    n = len(pts)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    rad = sum(math.hypot(p[0] - cx, p[1] - cy) for p in pts) / n
    f = max(0.05, 1.0 - px / max(1.0, rad))
    return [(cx + (x - cx) * f, cy + (y - cy) * f) for (x, y) in pts]


def wedge(d, x0, y0, x1, y1, fill, w, seed, ink=None):
    """A wobbled rounded-ish quad - the workhorse for props and furniture."""
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    blob(d, jpts(pts + [pts[0]], seed, (x1 - x0) * 0.012 + 2, 4)[:-1], fill, w, seed, ink)


# ----------------------------------------------------------------- character
# A person is not a drawing, it is a set of dials. Adding an option to one dial
# multiplies the number of possible people, where adding a whole new character
# would only ever add one. This is the difference between a library you have to
# keep drawing and a generator you build once.
LOOK = dict(
    body="stick",      # stick | skirt | round | child
    height=1.0,        # 0.80 short .. 1.12 tall
    head="oval",       # oval | round | square | long
    hair="short",      # short | long | bob | bun | ponytail | curly | bald
    haircol=0,         # index into HAIRS
    skin=None,         # index into the style's skins; None = pick from the name
    shirt=None,        # index into the style's shirts; None = pick from the name
    beard=False, moustache=False, hat=False, glasses=False,
    garb=None,         # a costume - see GARB below. None = ordinary clothes
    build="normal",    # skinny | slim | normal | fit | buff | huge
    held=None,         # an object in the hand - see HELD below. None = nothing
    gaze=None,         # where the eyes go - see GAZE below. None = straight on
    # ---- the small things somebody wears rather than carries. A fit check is
    # mostly these: the watch, the chain, the cap, the shoes. They are what a
    # viewer looks at after the outfit, and until now the engine had a boolean
    # for `hat` and a boolean for `glasses` and nothing else.
    wrist=None,        # watch | smartwatch | bracelet | band
    neck=None,         # chain | pendant | cord
    shoes=None,        # low | chunky | high | runner | boot | loafer | slide
)

# ------------------------------------------------------------------- costumes
# A costume is a dial like everything else, not a new character. Each one is
# three things: a garment silhouette, a headpiece, and the colours the limbs
# are painted in - so a monk's arms are brown wool, not a T-shirt, without any
# of the pose code having to know a monk exists.
#
# The period is worn, not spoken. A viewer knows who somebody is from their
# outline before a word is said, which is why this is worth more to a medieval
# video than any amount of scenery: a hooded figure in a stone room IS the
# story, and it costs one word in the script.
#
#   body  robe | gown | tunic | plate | mail | apron | rags | shawl
#   head  crown | helm | hood | wimple | mitre | jester | coif | beak
#         | cap | kerchief | pointy | exemask | None
GARB = {
    # ---- the gym. Four of these are just clothes and that is the point: a
    # video about training needs to tell a lifter from a runner from the man
    # who wandered in on day one still wearing jeans, and it has about a
    # second to do it.
    'lifter':      dict(body='vest',  head=None,      bare=True,
                        cloth=(52, 54, 66),
                        legs=(40, 42, 52),   trim=(196, 84, 60)),
    'gymbro':      dict(body='vest',  head='cap',     bare=True,
                        cloth=(238, 236, 230),
                        legs=(56, 58, 70),   trim=(70, 130, 180)),
    'runner':      dict(body='singlet', head=None,    bare=True,
                        cloth=(224, 92, 72),
                        legs=(46, 48, 58),   trim=(238, 236, 230)),
    'coach':       dict(body='tracksuit', head='cap', cloth=(46, 62, 96),
                        legs=(46, 62, 96),   trim=(228, 196, 76)),
    'boxer':       dict(body='trunks', head=None,     bare=True,
                        cloth=(150, 40, 52),
                        legs=(150, 40, 52),  trim=(228, 196, 76)),
    'yoga':        dict(body='leggings', head=None,   cloth=(88, 116, 148),
                        legs=(52, 58, 76),   trim=(180, 200, 216)),
    'newbie':      dict(body='hoodie', head=None,     cloth=(122, 126, 138),
                        legs=(74, 92, 126),  trim=(96, 100, 112)),

    'knight':      dict(body='plate', head='helm',    cloth=(158, 162, 172),
                        legs=(128, 132, 144), trim=(206, 210, 218)),
    'soldier':     dict(body='mail',  head='helm',    cloth=(138, 142, 152),
                        legs=(112, 106, 96),  trim=(190, 194, 202)),
    'king':        dict(body='robe',  head='crown',   cloth=(132, 44, 62),
                        trim=(226, 182, 72)),
    'queen':       dict(body='gown',  head='crown',   cloth=(96, 48, 118),
                        trim=(226, 182, 72)),
    'monk':        dict(body='robe',  head='hood',    cloth=(104, 76, 50),
                        trim=(196, 176, 132)),
    'nun':         dict(body='robe',  head='wimple',  cloth=(46, 44, 54),
                        trim=(238, 236, 230)),
    'bishop':      dict(body='robe',  head='mitre',   cloth=(230, 226, 214),
                        trim=(226, 182, 72)),
    'peasant':     dict(body='tunic', head=None,      cloth=(140, 110, 74),
                        legs=(112, 98, 78),   trim=(96, 74, 48)),
    'jester':      dict(body='tunic', head='jester',  cloth=(178, 54, 62),
                        legs=(56, 96, 74),    trim=(226, 182, 72)),
    'archer':      dict(body='tunic', head='hood',    cloth=(74, 98, 60),
                        legs=(104, 90, 66),   trim=(150, 122, 74)),
    'plague':      dict(body='robe',  head='beak',    cloth=(44, 42, 52),
                        trim=(128, 96, 74)),
    'blacksmith':  dict(body='apron', head=None,      cloth=(122, 96, 68),
                        legs=(96, 84, 68),    trim=(78, 56, 40)),
    'merchant':    dict(body='robe',  head='cap',     cloth=(56, 78, 122),
                        trim=(226, 182, 72)),
    'outlaw':      dict(body='rags',  head='hood',    cloth=(94, 100, 78),
                        legs=(86, 76, 62),    trim=(64, 68, 52)),
    'squire':      dict(body='tunic', head='coif',    cloth=(70, 96, 132),
                        legs=(96, 88, 74),    trim=(198, 202, 210)),
    'judge':       dict(body='robe',  head='cap',     cloth=(38, 36, 44),
                        trim=(150, 40, 44)),
    'executioner': dict(body='tunic', head='exemask', cloth=(38, 36, 44),
                        legs=(52, 48, 56),    trim=(120, 30, 34)),
    # ---- the two witches, and the difference between them is the video.
    # `witch` is what a woman accused of witchcraft actually looked like: a
    # neighbour in a shawl and a headscarf. `hag` is what everybody pictures.
    # Having both means the script can put them side by side, which is the
    # only honest way to tell this story.
    'witch':       dict(body='shawl', head='kerchief', cloth=(86, 84, 92),
                        legs=(74, 68, 76),   trim=(126, 118, 122)),
    'hag':         dict(body='robe',  head='pointy',   cloth=(40, 38, 50),
                        trim=(72, 60, 84)),

    # ---- the wardrobe ----------------------------------------------------
    # Forty outfits over nine shapes. Several of these are the same silhouette
    # in different colours and that is deliberate, not a shortcut: a suit is a
    # suit at ninety pixels tall, and pretending otherwise would mean drawing
    # nine near-identical shapes so that four of them could differ by a
    # pinstripe nobody will ever see on a phone.
    #
    # Where two entries DO share a shape they are pulled as far apart as the
    # palette allows, because colour is the only channel left.

    # jackets
    'varsity':     dict(body='jacket', head=None, cloth=(122, 40, 48),
                        legs=(66, 84, 116),  trim=(238, 236, 230)),
    'bomber':      dict(body='jacket', head=None, cloth=(104, 116, 90),
                        legs=(62, 64, 72),   trim=(238, 236, 230)),
    'biker':       dict(body='jacket', head=None, cloth=(38, 36, 42),
                        legs=(126, 134, 148), trim=(228, 228, 224)),
    'leatherjacket': dict(body='jacket', head=None, cloth=(96, 62, 40),
                        legs=(70, 70, 78),   trim=(232, 228, 216)),
    'technical':   dict(body='jacket', head=None, cloth=(46, 48, 54),
                        legs=(46, 48, 54),   trim=(178, 206, 72)),
    'denimjacket': dict(body='jacket', head=None, cloth=(64, 86, 126),
                        legs=(74, 98, 140),  trim=(238, 236, 230)),
    'shearling':   dict(body='jacket', head=None, cloth=(92, 60, 40),
                        legs=(48, 46, 52),   trim=(232, 224, 202)),
    'stagejacket': dict(body='jacket', head=None, cloth=(196, 200, 208),
                        legs=(42, 40, 46),   trim=(238, 238, 236)),
    'fringe':      dict(body='jacket', head=None, cloth=(196, 150, 96),
                        legs=(70, 88, 122),  trim=(224, 206, 172)),
    'racing':      dict(body='jacket', head=None, cloth=(238, 236, 230),
                        legs=(40, 38, 44),   trim=(176, 44, 52)),
    'quilted':     dict(body='jacket', head=None, cloth=(88, 100, 68),
                        legs=(104, 78, 50),  trim=(216, 118, 52)),

    # suits
    'relaxedsuit': dict(body='suit', head=None, cloth=(74, 76, 84),
                        legs=(74, 76, 84),   trim=(238, 236, 230)),
    'velvetsuit':  dict(body='suit', head=None, cloth=(112, 34, 48),
                        legs=(36, 34, 40),   trim=(40, 38, 46)),
    'creamsuit':   dict(body='suit', head=None, cloth=(226, 218, 196),
                        legs=(226, 218, 196), trim=(240, 238, 232)),
    'emeraldsuit': dict(body='suit', head=None, cloth=(30, 78, 62),
                        legs=(36, 34, 40),   trim=(240, 238, 232)),
    'goldbuttons': dict(body='suit', head=None, cloth=(38, 50, 82),
                        legs=(226, 218, 196), trim=(226, 182, 72)),
    'pinstripe':   dict(body='suit', head=None, cloth=(52, 52, 58),
                        legs=(52, 52, 58),   trim=(150, 40, 52)),
    'ascot':       dict(body='suit', head=None, cloth=(84, 60, 44),
                        legs=(226, 218, 196), trim=(200, 108, 56)),
    'tailcoat':    dict(body='suit', head=None, cloth=(36, 42, 70),
                        legs=(30, 28, 34),   trim=(240, 238, 232)),
    'cubansuit':   dict(body='openshirt', head=None, cloth=(198, 186, 150),
                        legs=(198, 186, 150), trim=(228, 222, 202)),

    # coats
    'trench':      dict(body='coat', head=None, cloth=(190, 154, 106),
                        legs=(48, 46, 52),   trim=(212, 180, 132)),
    'overcoat':    dict(body='coat', head=None, cloth=(158, 122, 82),
                        legs=(96, 74, 52),   trim=(224, 216, 196)),
    'capecoat':    dict(body='coat', head=None, cloth=(94, 38, 58),
                        legs=(36, 34, 40),   trim=(58, 26, 40)),
    'longcardigan': dict(body='coat', head=None, cloth=(66, 66, 72),
                        legs=(44, 42, 48),   trim=(232, 228, 216)),

    # knitwear
    'cricketknit': dict(body='jumper', head=None, cloth=(232, 226, 206),
                        legs=(44, 50, 76),   trim=(38, 52, 88)),
    'graphicknit': dict(body='jumper', head=None, cloth=(96, 56, 156),
                        legs=(72, 74, 82),   trim=(226, 106, 44)),
    'rugby':       dict(body='jumper', head=None, cloth=(46, 52, 88),
                        legs=(206, 196, 166), trim=(122, 38, 48)),

    # bulk
    'puffer':      dict(body='puffer', head=None, cloth=(40, 84, 178),
                        legs=(66, 68, 76),   trim=(226, 228, 232)),
    'anorak':      dict(body='puffer', head=None, cloth=(38, 52, 96),
                        legs=(74, 76, 84),   trim=(226, 118, 44)),

    # open shirts
    'campshirt':   dict(body='openshirt', head=None, cloth=(48, 108, 108),
                        legs=(226, 218, 196), trim=(232, 228, 212)),
    'satinshirt':  dict(body='openshirt', head=None, cloth=(108, 38, 62),
                        legs=(38, 36, 42),   trim=(150, 66, 90)),
    'crochet':     dict(body='openshirt', head=None, cloth=(228, 220, 194),
                        legs=(140, 60, 44),  trim=(238, 234, 220)),

    # layered over
    'waistcoat':   dict(body='overvest', head=None, cloth=(84, 96, 62),
                        legs=(226, 218, 196), trim=(238, 236, 226)),
    'utilityvest': dict(body='overvest', head=None, cloth=(88, 98, 70),
                        legs=(44, 42, 48),   trim=(238, 236, 230)),

    # wrapped
    'wrapjacket':  dict(body='wrap', head=None, cloth=(52, 68, 106),
                        legs=(226, 220, 200), trim=(196, 202, 216)),
    'kiltlayer':   dict(body='wrap', head=None, cloth=(38, 36, 42),
                        legs=(88, 90, 98),   trim=(228, 226, 220)),

    # one of a kind
    'sailorsuit':  dict(body='sailor', head=None, cloth=(38, 46, 82),
                        legs=(38, 46, 82),   trim=(238, 236, 230)),

    # already had the shape, only ever needed the colours
    'hoodieblue':  dict(body='hoodie', head=None, cloth=(38, 76, 190),
                        legs=(70, 72, 80),   trim=(226, 230, 238)),
    'tracksuit':   dict(body='tracksuit', head=None, cloth=(32, 68, 54),
                        legs=(32, 68, 54),   trim=(232, 230, 220)),

    # ---- the ice age. Drawn properly in inkline (inkline_wardrobe); here
    # they borrow the nearest medieval silhouette so the sketch engine can
    # still show them.
    'hides':       dict(body='tunic', head=None, cloth=(150, 112, 70),
                        legs=(120, 92, 60),  trim=(88, 62, 40)),
    'furs':        dict(body='robe',  head='hood', cloth=(108, 82, 54),
                        trim=(196, 176, 140)),
    'loincloth':   dict(body='trunks', head=None, bare=True, cloth=(140, 104, 64),
                        legs=(140, 104, 64), trim=(88, 62, 40)),
    'gatherer':    dict(body='tunic', head=None, cloth=(172, 132, 84),
                        legs=(140, 104, 64), trim=(226, 214, 186)),
    'shaman':      dict(body='robe',  head=None, cloth=(96, 74, 52),
                        trim=(236, 230, 214)),
}
for _garment in GARB.values():
    for _part in ("cloth", "legs", "trim"):
        if isinstance(_garment.get(_part), tuple):
            _garment[_part] = _rich.fabric(_garment[_part])
GARB_NAMES = list(GARB)

# the tones, lightest first. The sketch style has one white face by design, so
# there the dial does nothing; in pastel it picks one of five.
SKINS = ["pale", "olive", "tan", "bronze", "dark"]
# the order HAIRS is in, so a name can be turned into a swatch
HAIRCOL_NAMES = ["brown", "black", "blond", "grey", "ginger"]
SHIRT_NAMES = ["rose", "sage", "mustard", "blue", "lilac",
               "teal", "steel", "violet", "forest", "brick"]

BODIES = ["stick", "skirt", "round", "child"]

# ---------------------------------------------------------------------- build
# How much muscle is on somebody. This is a SEPARATE dial from `body`, and it
# has to be: `round` is fat and this is muscle, and a channel about training
# needs to show the same person at both ends of it without turning them into
# somebody else.
#
# Four numbers, and only one of them is really doing the work. The V-TAPER -
# shoulders wide, waist narrow - is the entire silhouette of a trained body,
# and it is what the eye reads from across a room before it can see an arm at
# all. Thickening the limbs without narrowing the waist just draws a bigger
# person; narrowing the waist without widening the shoulders draws a smaller
# one. The ratio between the two is the whole picture.
#
#   sho    shoulder half-width
#   waist  hip half-width - below 1.0 is the taper
#   limb   how thick a leg is drawn
#   arm    how thick an arm is drawn (arms carry more of the read than legs)
BUILD = {
    'skinny': dict(sho=0.78, waist=0.94, limb=0.66, arm=0.62, cap=0.0),
    'slim':   dict(sho=0.90, waist=0.97, limb=0.84, arm=0.82, cap=0.0),
    'normal': dict(sho=1.00, waist=1.00, limb=1.00, arm=1.00, cap=0.0),
    'fit':    dict(sho=1.12, waist=0.93, limb=1.12, arm=1.20, cap=0.35),
    'buff':   dict(sho=1.32, waist=0.86, limb=1.28, arm=1.48, cap=0.72),
    'huge':   dict(sho=1.58, waist=0.80, limb=1.46, arm=1.82, cap=1.00),
}
BUILDS = list(BUILD)

# --------------------------------------------------------------- held objects
# A phone is not a pose. It is a THING, and the same thing has to survive
# standing up, sitting down, running for a bus and lying on the floor.
#
# The alternative was twenty near-identical poses - stand-with-phone,
# sit-with-phone, run-with-phone - each one a separate drawing that would drift
# away from the other nineteen the first time an arm changed. So the object is
# a dial, like a costume, and every pose publishes ONE number: where the hand
# that carries things ended up. The object is drawn there, whatever pose put it
# there and whatever style is drawing it.
#
# That number is HAND below. A pose that never sets it gets the object at the
# end of its right arm, which is where a hand is.
#
# Each drawing is fn(d, x, y, s, lw, seed, face) where (x, y) is the middle of
# the hand, `s` the character scale, and `face` is +1 when the object is turned
# towards the viewer and -1 when it is turned away - a phone showing its screen
# and a phone showing its back are different pictures and the joke is often
# which one you can see.
HELD_NAMES = ('phone', 'cup', 'keys', 'bag', 'camera', 'mic', 'laptop',
              'clothes', 'brush', 'bottle', 'snack', 'remote')

# ------------------------------------------------------------------- the gaze
# Where the eyes go. Seven directions, and they are worth having because half
# of what makes a shot read as a person rather than an illustration is that
# they are looking at SOMETHING. A character looking down at a phone in their
# own hand is a picture; the same character staring past it is a mannequin.
#
# The numbers are the pupil's offset inside the eye, in eye-radii, plus how far
# the whole head turns after it. Small on purpose: an eye that travels its own
# width has already left the socket.
GAZE = {
    'ahead':  (0.00, 0.00, 0.00),
    'camera': (0.00, 0.00, 0.00),
    'down':   (0.00, 0.62, 0.00),
    'phone':  (0.10, 0.72, 0.02),
    'up':     (0.00, -0.55, 0.00),
    'left':   (-0.78, 0.06, -0.05),
    'right':  (0.78, 0.06, 0.05),
    'away':   (0.86, -0.30, 0.07),
}
GAZE_NAMES = ('camera', 'phone', 'down', 'up', 'left', 'right', 'away')

HEADS = ["oval", "round", "square", "long"]
HAIRSTYLES = ["short", "long", "bob", "bun", "ponytail", "curly", "bald"]


def look_from_cast(entry, haircol=0, beard=None, hat=None):
    """Turn a CAST entry from the parser into a full look.

    Scripts written before the dials existed wrote `hair` as a colour index;
    the dials call that `haircol` and use `hair` for the style. Both shapes are
    accepted, so an old script still renders the same way it always did.
    """
    src = dict(entry or {})
    h = src.get('hair')
    if isinstance(h, (int, float)) and not isinstance(h, bool):
        src['haircol'] = int(h)
        src.pop('hair')
    src.setdefault('haircol', haircol)
    if beard is not None:
        src.setdefault('beard', beard)
    if hat is not None:
        src.setdefault('hat', hat)
    return look_of({k: v for k, v in src.items() if k in LOOK})


def look_of(src=None, **kw):
    """Build a full look from a partial one, filling the rest with defaults."""
    out = dict(LOOK)
    out.update(THEME.get("look_defaults", {}))
    if src:
        out.update({k: v for k, v in src.items() if v is not None})
    out.update({k: v for k, v in kw.items() if v is not None})
    return out


def _head_outline(hx, hy, r, shape, seed):
    if shape == "round":
        return wob_ellipse(hx, hy, r * 0.95, r * 0.95, seed)
    if shape == "long":
        return wob_ellipse(hx, hy, r * 0.74, r * 1.10, seed)
    if shape == "square":
        w, h = r * 0.86, r * 1.0
        pts = [(hx - w, hy - h * 0.72), (hx - w * 0.72, hy - h),
               (hx + w * 0.72, hy - h), (hx + w, hy - h * 0.72),
               (hx + w, hy + h * 0.60), (hx + w * 0.62, hy + h),
               (hx - w * 0.62, hy + h), (hx - w, hy + h * 0.60)]
        return jpts(pts + [pts[0]], seed + "sq", r * 0.03, 3)[:-1]
    return wob_ellipse(hx, hy, r * 0.86, r, seed)


def _hair(d, hx, hy, r, style, hc, lw, seed):
    """Hair is the single strongest signal of who a character is, so it gets
    the most options. Everything is anchored to the head radius."""
    if style == "bald":
        return
    if style == "long":
        pts = [(hx - r * 0.94, hy - r * 0.20), (hx - r * 1.02, hy + r * 1.30),
               (hx - r * 0.62, hy + r * 1.42), (hx - r * 0.56, hy + r * 0.30),
               (hx - r * 0.50, hy - r * 0.60), (hx + r * 0.50, hy - r * 0.60),
               (hx + r * 0.56, hy + r * 0.30), (hx + r * 0.62, hy + r * 1.42),
               (hx + r * 1.02, hy + r * 1.30), (hx + r * 0.94, hy - r * 0.20),
               (hx + r * 0.40, hy - r * 1.16), (hx - r * 0.42, hy - r * 1.14)]
        blob(d, jpts(pts + [pts[0]], seed + "hl", r * 0.035, 3)[:-1], hc, lw, seed + "hl")
        return
    if style == "bob":
        pts = [(hx - r * 0.98, hy - r * 0.18), (hx - r * 1.00, hy + r * 0.56),
               (hx - r * 0.54, hy + r * 0.62), (hx - r * 0.52, hy - r * 0.40),
               (hx + r * 0.52, hy - r * 0.40), (hx + r * 0.54, hy + r * 0.62),
               (hx + r * 1.00, hy + r * 0.56), (hx + r * 0.98, hy - r * 0.18),
               (hx + r * 0.40, hy - r * 1.16), (hx - r * 0.42, hy - r * 1.14)]
        blob(d, jpts(pts + [pts[0]], seed + "hb", r * 0.035, 3)[:-1], hc, lw, seed + "hb")
        return
    if style == "curly":
        for i, (dx, dy, rr_) in enumerate([
                (-0.72, -0.52, 0.34), (-0.30, -0.86, 0.36), (0.16, -0.92, 0.35),
                (0.62, -0.62, 0.33), (0.86, -0.16, 0.28), (-0.92, -0.10, 0.28)]):
            blob(d, wob_ellipse(hx + r * dx, hy + r * dy, r * rr_, r * rr_,
                                f"{seed}c{i}", 0.06), hc, lw * 0.8, f"{seed}c{i}")
        return

    # short is the base dome; bun and ponytail add to it
    pts = [(hx - r * 0.90, hy - r * 0.30), (hx - r * 0.96, hy - r * 0.86),
           (hx - r * 0.40, hy - r * 1.16), (hx + r * 0.44, hy - r * 1.14),
           (hx + r * 0.94, hy - r * 0.80), (hx + r * 0.88, hy - r * 0.24),
           (hx + r * 0.60, hy - r * 0.66), (hx - r * 0.58, hy - r * 0.68)]
    if style == "bun":
        blob(d, wob_ellipse(hx, hy - r * 1.34, r * 0.34, r * 0.32, seed + "bun"),
             hc, lw, seed + "bun")
    if style == "ponytail":
        tail = [(hx + r * 0.70, hy - r * 0.70), (hx + r * 1.16, hy - r * 0.30),
                (hx + r * 1.10, hy + r * 0.70), (hx + r * 0.78, hy + r * 0.52),
                (hx + r * 0.82, hy - r * 0.20)]
        blob(d, jpts(tail + [tail[0]], seed + "pt", r * 0.03, 3)[:-1], hc, lw, seed + "pt")
    blob(d, jpts(pts + [pts[0]], f"{seed}hr", r * 0.035, 3)[:-1], hc, lw, f"{seed}hr")


# ------------------------------------------------------- costumes: the drawing
# Two functions, because a costume is worn in two places: the head has already
# been drawn by the time the headpiece goes on, and the body has to go on over
# the limbs and under the head. Everything here is anchored to the head radius
# or to the character scale, so a costume survives every body type, every
# height and both art engines.

def _arcband(hx, hy, r, inner, outer, a0=185, a1=-5, n=16):
    """A crescent of cloth that follows the top of the head.

    A hood cannot be one filled shape: fill the whole thing and it covers the
    face that has already been drawn. So it is a BAND - out along the outside,
    back along the inside - which leaves the face showing through the middle
    without anybody having to cut a hole in a polygon.
    """
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((hx + math.cos(a) * r * outer, hy - math.sin(a) * r * outer))
    for i in range(n, -1, -1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((hx + math.cos(a) * r * inner, hy - math.sin(a) * r * inner))
    return pts


def _garb_head(d, name, hx, hy, r, lw, seed):
    """The headpiece, drawn on top of a finished face."""
    g = GARB.get(name)
    if not g:
        return
    kind = g.get('head')
    if not kind:
        return
    cloth, trim = g['cloth'], g.get('trim', P['white'])

    if kind == 'crown':
        pts = [(hx - r * .92, hy - r * .84), (hx - r * .92, hy - r * 1.16),
               (hx - r * .52, hy - r * .92), (hx - r * .18, hy - r * 1.42),
               (hx + r * .18, hy - r * .92), (hx + r * .52, hy - r * 1.42),
               (hx + r * .92, hy - r * 1.08), (hx + r * .92, hy - r * .84)]
        blob(d, jpts(pts + [pts[0]], seed + 'cr', r * .02, 3)[:-1], trim, lw,
             seed + 'cr')
        for f in (-0.50, 0.0, 0.50):
            blob(d, wob_ellipse(hx + r * f, hy - r * .96, r * .10, r * .10,
                                seed + f'cj{f}'), (198, 62, 66), lw * .6,
                 seed + f'cj{f}')
        return

    if kind == 'helm':
        # a rounded steel cap with a nose bar. The bar is the whole period -
        # a smooth dome on its own reads as a swimming hat.
        blob(d, _arcband(hx, hy, r, 0.86, 1.18, 190, -10), cloth, lw,
             seed + 'hm')
        blob(d, wob_ellipse(hx, hy - r * .78, r * .96, r * .46, seed + 'hmt'),
             cloth, lw, seed + 'hmt')
        wedge(d, hx - r * .10, hy - r * .92, hx + r * .10, hy + r * .12,
              trim, lw * .8, seed + 'hmn')
        return

    if kind in ('hood', 'coif', 'kerchief', 'wimple', 'exemask'):
        out = {'hood': 1.30, 'coif': 1.10, 'kerchief': 1.14,
               'wimple': 1.24, 'exemask': 1.30}[kind]
        inn = {'hood': 0.94, 'coif': 0.92, 'kerchief': 0.96,
               'wimple': 0.90, 'exemask': 0.94}[kind]
        col = trim if kind == 'wimple' else cloth
        blob(d, _arcband(hx, hy, r, inn, out, 196, -16), col, lw, seed + 'hd')
        if kind in ('hood', 'exemask'):          # the shoulders of the cowl
            for sg in (-1, 1):
                pts = [(hx + sg * r * .92, hy - r * .10),
                       (hx + sg * r * out, hy - r * .16),
                       (hx + sg * r * (out + .12), hy + r * 1.10),
                       (hx + sg * r * .40, hy + r * 1.16),
                       (hx + sg * r * .50, hy + r * .70)]
                blob(d, jpts(pts + [pts[0]], f'{seed}hs{sg}', r * .03, 3)[:-1],
                     cloth, lw, f'{seed}hs{sg}')
        if kind == 'exemask':
            # the whole face goes under it. Two eye holes and nothing else,
            # which is the point of the thing.
            blob(d, wob_ellipse(hx, hy + r * .10, r * .90, r * .94,
                                seed + 'em'), cloth, lw, seed + 'em')
            for sg in (-1, 1):
                blob(d, wob_ellipse(hx + sg * r * .34, hy - r * .06,
                                    r * .20, r * .13, f'{seed}eh{sg}'),
                     (18, 16, 22), lw * .5, f'{seed}eh{sg}')
        if kind == 'wimple':                     # the dark veil over the white
            blob(d, _arcband(hx, hy, r, 1.16, 1.42, 200, -20), cloth, lw,
                 seed + 'wv')
        if kind == 'coif':
            stroke(d, [(hx - r * .82, hy + r * .30), (hx, hy + r * 1.06),
                       (hx + r * .82, hy + r * .30)], lw * .8, seed + 'cf',
                   fill=trim)
        if kind == 'kerchief':                   # tied at the back
            blob(d, wob_ellipse(hx - r * 1.10, hy - r * .30, r * .22, r * .18,
                                seed + 'kk'), cloth, lw * .8, seed + 'kk')
        return

    if kind == 'mitre':
        pts = [(hx - r * .78, hy - r * .92), (hx + r * .78, hy - r * .92),
               (hx + r * .34, hy - r * 2.06), (hx, hy - r * 2.24),
               (hx - r * .34, hy - r * 2.06)]
        blob(d, jpts(pts + [pts[0]], seed + 'mi', r * .02, 3)[:-1], cloth, lw,
             seed + 'mi')
        wedge(d, hx - r * .08, hy - r * 2.10, hx + r * .08, hy - r * .96,
              trim, lw * .7, seed + 'mib')
        wedge(d, hx - r * .80, hy - r * 1.06, hx + r * .80, hy - r * .88,
              trim, lw * .8, seed + 'mir')
        return

    if kind == 'jester':
        for sg, dx, dy in ((-1, -1.42, -1.02), (0, 0.0, -1.86), (1, 1.42, -1.02)):
            pts = [(hx - r * .10, hy - r * 1.00), (hx + r * .10, hy - r * 1.00),
                   (hx + r * dx * .62, hy + r * dy * .70),
                   (hx + r * dx, hy + r * dy)]
            stroke(d, pts, lw * 3.4, f'{seed}jp{sg}',
                   fill=cloth if sg else trim)
            blob(d, wob_ellipse(hx + r * dx, hy + r * dy, r * .16, r * .16,
                                f'{seed}jb{sg}'), trim if sg else cloth,
                 lw * .7, f'{seed}jb{sg}')
        wedge(d, hx - r * .96, hy - r * 1.12, hx + r * .96, hy - r * .82,
              cloth, lw, seed + 'jbd')
        return

    if kind == 'cap':
        blob(d, wob_ellipse(hx, hy - r * .96, r * .92, r * .30, seed + 'cp'),
             cloth, lw, seed + 'cp')
        blob(d, wob_ellipse(hx, hy - r * 1.14, r * .66, r * .26, seed + 'cp2'),
             cloth, lw, seed + 'cp2')
        return

    if kind == 'pointy':
        wedge(d, hx - r * 1.46, hy - r * 1.08, hx + r * 1.46, hy - r * .86,
              cloth, lw, seed + 'pb')             # the brim
        pts = [(hx - r * .74, hy - r * 1.00), (hx + r * .74, hy - r * 1.00),
               (hx + r * .30, hy - r * 2.10), (hx - r * .06, hy - r * 2.52),
               (hx - r * .30, hy - r * 2.06)]
        blob(d, jpts(pts + [pts[0]], seed + 'pc', r * .04, 3)[:-1], cloth, lw,
             seed + 'pc')
        wedge(d, hx - r * .78, hy - r * 1.24, hx + r * .78, hy - r * 1.04,
              trim, lw * .8, seed + 'pbd')
        return

    if kind == 'beak':
        # the plague doctor, over the whole face
        blob(d, _arcband(hx, hy, r, 0.92, 1.30, 196, -16), cloth, lw,
             seed + 'bk0')
        blob(d, wob_ellipse(hx, hy + r * .04, r * .92, r * .96, seed + 'bkf'),
             trim, lw, seed + 'bkf')
        for sg in (-1, 1):
            blob(d, wob_ellipse(hx + sg * r * .38, hy - r * .18, r * .26,
                                r * .22, f'{seed}bg{sg}'), (226, 234, 210),
                 lw * .8, f'{seed}bg{sg}')
            blob(d, wob_ellipse(hx + sg * r * .38, hy - r * .18, r * .10,
                                r * .09, f'{seed}bp{sg}'), INK, 0,
                 f'{seed}bp{sg}')
        pts = [(hx - r * .30, hy + r * .20), (hx + r * .30, hy + r * .20),
               (hx + r * .30, hy + r * .70), (hx + r * .08, hy + r * 1.36),
               (hx - r * .10, hy + r * 1.32), (hx - r * .30, hy + r * .72)]
        blob(d, jpts(pts + [pts[0]], seed + 'bk', r * .02, 3)[:-1],
             _blend(trim, P['white'], 0.16), lw, seed + 'bk')
        wedge(d, hx - r * 1.24, hy - r * 1.10, hx + r * 1.24, hy - r * .86,
              cloth, lw, seed + 'bkh')            # the flat hat
        wedge(d, hx - r * .52, hy - r * 1.52, hx + r * .52, hy - r * 1.02,
              cloth, lw, seed + 'bkc')
        return


def _garb_body(d, name, cx, sho, hip, feet, s, lw, seed, sit=False):
    """The garment, drawn over the limbs and under the head."""
    g = GARB.get(name)
    if not g:
        return
    kind = g.get('body')
    cloth, trim = g['cloth'], g.get('trim', P['white'])
    sw = 46 * s                                  # shoulder half-width
    top = sho - 8 * s
    hem = feet + 2 * s if not sit else hip + 110 * s

    def gown(hemw, bottom, col, tag):
        pts = [(cx - sw, top), (cx + sw, top), (cx + hemw, bottom),
               (cx - hemw, bottom)]
        blob(d, jpts(pts + [pts[0]], seed + tag, 4 * s, 3)[:-1], col, lw,
             seed + tag)

    def belt(y, half=52, col=None):
        """A band right across the garment, with a buckle.

        It has to run the FULL width of the cloth. A short bar floating in the
        middle of a robe, with the monk's rope-end hanging off it, came out
        looking like a large number seven printed on everybody's stomach.
        """
        wedge(d, cx - half * s, y - 7 * s, cx + half * s, y + 7 * s,
              col or trim, lw * .6, seed + 'blt')
        wedge(d, cx - 10 * s, y - 10 * s, cx + 10 * s, y + 10 * s,
              _blend(col or trim, INK, 0.30), lw * .5, seed + 'bkl')

    if kind in ('robe', 'gown'):
        gown(84 * s if kind == 'robe' else 106 * s, hem, cloth, 'rb')
        if kind == 'robe':
            # a rope girdle: a thin cord right round, knotted at the left with
            # a short end hanging. Thin, because a wide band on a floor-length
            # robe reads as a cummerbund
            y = hip - 6 * s
            stroke(d, [(cx - 60 * s, y), (cx + 60 * s, y - 3 * s)], lw * .9,
                   seed + 'rope', fill=trim)
            blob(d, wob_ellipse(cx - 34 * s, y, 8 * s, 8 * s, seed + 'knot'),
                 trim, 0, seed + 'knot')
            stroke(d, [(cx - 34 * s, y + 4 * s), (cx - 40 * s, y + 46 * s)],
                   lw * .7, seed + 'ropee', fill=trim)
        else:
            for sg in (-1, 1):                   # a laced bodice
                stroke(d, [(cx + sg * 22 * s, top + 6 * s),
                           (cx, hip - 10 * s)], lw * .8, seed + f'lc{sg}',
                       fill=trim)
        return

    if kind == 'tunic':
        gown(62 * s, feet - 96 * s if not sit else hip + 40 * s, cloth, 'tn')
        belt(hip - 4 * s, half=50)
        return

    if kind == 'rags':
        # the same tunic with a torn hem. Six notches, not a straight line -
        # poverty is drawn with an edge, not with a colour.
        bot = feet - 104 * s
        pts = [(cx - sw, top), (cx + sw, top)]
        for i in range(7):
            f = 1.0 - i / 6.0
            pts.append((cx + 62 * s * (f * 2 - 1),
                        bot + (18 * s if i % 2 else -14 * s)))
        blob(d, jpts(pts + [pts[0]], seed + 'rg', 5 * s, 3)[:-1], cloth, lw,
             seed + 'rg')
        stroke(d, [(cx - 34 * s, hip - 8 * s), (cx + 38 * s, hip + 4 * s)],
               lw * .9, seed + 'rgb', fill=trim)
        return

    if kind == 'shawl':
        gown(88 * s, hem, cloth, 'sw')
        pts = [(cx - sw - 10 * s, top - 4 * s), (cx + sw + 10 * s, top - 4 * s),
               (cx + 20 * s, hip - 30 * s), (cx, hip + 6 * s),
               (cx - 20 * s, hip - 30 * s)]
        blob(d, jpts(pts + [pts[0]], seed + 'shl', 4 * s, 3)[:-1], trim, lw,
             seed + 'shl')
        return

    if kind == 'apron':
        gown(62 * s, feet - 96 * s if not sit else hip + 40 * s, cloth, 'ap')
        pts = [(cx - 26 * s, top + 4 * s), (cx + 26 * s, top + 4 * s),
               (cx + 44 * s, feet - 70 * s), (cx - 44 * s, feet - 70 * s)]
        blob(d, jpts(pts + [pts[0]], seed + 'apf', 4 * s, 3)[:-1], trim, lw,
             seed + 'apf')
        return

    if kind == 'vest':
        # A cut-off vest: a narrow strap over each shoulder and a deep armhole.
        # The armhole is the whole garment - a vest with sleeves is a T-shirt,
        # and a T-shirt on a lifter is a man who does not want to be looked at.
        pts = [(cx - 26 * s, top), (cx + 26 * s, top),
               (cx + 40 * s, hip - 30 * s), (cx + 34 * s, hip + 6 * s),
               (cx - 34 * s, hip + 6 * s), (cx - 40 * s, hip - 30 * s)]
        blob(d, jpts(pts + [pts[0]], seed + 'vs', 3 * s, 3)[:-1], cloth, lw,
             seed + 'vs')
        stroke(d, [(cx - 22 * s, top + 2 * s), (cx, top + 26 * s),
                   (cx + 22 * s, top + 2 * s)], lw * 0.8, seed + 'vsn',
               fill=_blend(cloth, INK, 0.30))
        return

    if kind == 'singlet':
        gown(50 * s, hip + 40 * s, cloth, 'sg')
        for sg in (-1, 1):                   # the racer back straps
            stroke(d, [(cx + sg * 24 * s, top), (cx + sg * 8 * s, hip - 40 * s)],
                   lw * 0.9, f'{seed}sgs{sg}', fill=trim)
        wedge(d, cx - 44 * s, hip + 24 * s, cx + 44 * s, hip + 40 * s, trim,
              lw * 0.6, seed + 'sgh')
        return

    if kind == 'trunks':
        # shorts only, waistband high, and nothing above it
        pts = [(cx - 46 * s, hip - 30 * s), (cx + 46 * s, hip - 30 * s),
               (cx + 52 * s, hip + 56 * s), (cx - 52 * s, hip + 56 * s)]
        blob(d, jpts(pts + [pts[0]], seed + 'tk', 3 * s, 3)[:-1], cloth, lw,
             seed + 'tk')
        wedge(d, cx - 48 * s, hip - 34 * s, cx + 48 * s, hip - 12 * s, trim,
              lw * 0.7, seed + 'tkb')
        return

    if kind == 'leggings':
        gown(46 * s, hip + 30 * s, trim, 'yg')
        pts = [(cx - 36 * s, hip - 20 * s), (cx + 36 * s, hip - 20 * s),
               (cx + 40 * s, feet - 20 * s), (cx - 40 * s, feet - 20 * s)]
        blob(d, jpts(pts + [pts[0]], seed + 'lg', 3 * s, 3)[:-1], cloth, lw,
             seed + 'lg')
        for sg in (-1, 1):                   # the seam down each leg
            stroke(d, [(cx + sg * 16 * s, hip - 10 * s),
                       (cx + sg * 20 * s, feet - 30 * s)], lw * 0.5,
                   f'{seed}lgs{sg}', fill=_blend(cloth, P['white'], 0.30))
        return

    if kind == 'tracksuit':
        # TWO pieces. One shape from the shoulders to the floor is a dress,
        # which is what the first version of this came out as.
        gown(52 * s, hip + 20 * s, cloth, 'ts')
        pts = [(cx - 44 * s, hip + 4 * s), (cx + 44 * s, hip + 4 * s),
               (cx + 50 * s, feet - 24 * s), (cx - 50 * s, feet - 24 * s)]
        blob(d, jpts(pts + [pts[0]], seed + 'tsp', 3 * s, 3)[:-1],
             _blend(cloth, INK, 0.16), lw, seed + 'tsp')
        for sg in (-1, 1):                   # the stripe down the side
            stroke(d, [(cx + sg * 46 * s, top + 10 * s),
                       (cx + sg * 48 * s, feet - 30 * s)], lw * 0.9,
                   f'{seed}tss{sg}', fill=trim)
        stroke(d, [(cx - 20 * s, top + 4 * s), (cx, top + 30 * s),
                   (cx + 20 * s, top + 4 * s)], lw * 0.9, seed + 'tsz',
               fill=trim)
        return

    if kind == 'hoodie':
        # baggy, hood down, and jeans under it. Day one.
        pts = [(cx - sw - 8 * s, top), (cx + sw + 8 * s, top),
               (cx + 58 * s, hip + 34 * s), (cx - 58 * s, hip + 34 * s)]
        blob(d, jpts(pts + [pts[0]], seed + 'hd', 4 * s, 3)[:-1], cloth, lw,
             seed + 'hd')
        blob(d, wob_ellipse(cx, top + 2 * s, 40 * s, 20 * s, seed + 'hdh'),
             _blend(cloth, INK, 0.18), lw * 0.8, seed + 'hdh')
        for sg in (-1, 1):                   # the drawstrings
            stroke(d, [(cx + sg * 10 * s, top + 12 * s),
                       (cx + sg * 14 * s, top + 54 * s)], lw * 0.6,
                   f'{seed}hds{sg}', fill=trim)
        wedge(d, cx - 34 * s, hip + 4 * s, cx + 34 * s, hip + 26 * s,
              _blend(cloth, INK, 0.22), lw * 0.6, seed + 'hdp')
        return

    # ---- modern dress ---------------------------------------------------
    # Nine shapes carrying forty outfits between them, because the difference
    # between a bomber and a racing jacket is two colours and a stripe, not
    # two drawings. What has to differ is the SILHOUETTE - where the hem
    # falls, how wide the shoulder sits, whether the front is open, what the
    # collar does. At phone size that is all anybody gets.

    if kind == 'jacket':
        # Hem at the hip, ribbed bands top and bottom, open down the middle
        # with a shirt showing. That band at the hem is the whole tell: it is
        # what makes a bomber a bomber and not a shirt.
        bot = hip + 30 * s
        pts = [(cx - sw - 6 * s, top), (cx + sw + 6 * s, top),
               (cx + 52 * s, bot), (cx - 52 * s, bot)]
        blob(d, jpts(pts + [pts[0]], seed + 'jk', 4 * s, 3)[:-1], cloth, lw,
             seed + 'jk')
        wedge(d, cx - 16 * s, top + 6 * s, cx + 16 * s, bot - 10 * s,
              trim, lw * .6, seed + 'jkt')          # what is under it
        for sg in (-1, 1):                          # the two front panels
            blob(d, [(cx + sg * 14 * s, top), (cx + sg * (sw + 6 * s), top),
                     (cx + sg * 52 * s, bot), (cx + sg * 18 * s, bot)],
                 cloth, lw * .9, f'{seed}jkf{sg}')
        wedge(d, cx - 52 * s, bot - 12 * s, cx + 52 * s, bot,
              _blend(cloth, INK, 0.24), lw * .6, seed + 'jkh')   # the rib
        wedge(d, cx - 30 * s, top - 4 * s, cx + 30 * s, top + 10 * s,
              _blend(cloth, INK, 0.24), lw * .6, seed + 'jkc')   # the collar
        return

    if kind == 'suit':
        # Longer than a jacket, closed, with lapels and a shirt in the notch.
        # Everything formal in the set is this shape in another colour.
        bot = hip + 62 * s
        pts = [(cx - sw - 2 * s, top), (cx + sw + 2 * s, top),
               (cx + 48 * s, bot), (cx - 48 * s, bot)]
        blob(d, jpts(pts + [pts[0]], seed + 'st', 3 * s, 3)[:-1], cloth, lw,
             seed + 'st')
        blob(d, [(cx - 20 * s, top), (cx + 20 * s, top),
                 (cx + 8 * s, hip + 6 * s), (cx - 8 * s, hip + 6 * s)],
             trim, lw * .7, seed + 'sts')           # the shirt
        for sg in (-1, 1):                          # the lapels
            blob(d, [(cx + sg * 6 * s, top), (cx + sg * 30 * s, top),
                     (cx + sg * 12 * s, hip - 6 * s)],
                 _blend(cloth, INK, 0.22), lw * .7, f'{seed}stl{sg}')
        stroke(d, [(cx, hip + 4 * s), (cx, bot - 6 * s)], lw * .6,
               seed + 'stz', fill=_blend(cloth, INK, 0.30))
        return

    if kind == 'coat':
        # Past the knee and hanging open. Length IS the garment - a coat that
        # stops at the hip is a jacket, whatever it is made of.
        bot = feet - 46 * s
        pts = [(cx - sw - 4 * s, top), (cx + sw + 4 * s, top),
               (cx + 62 * s, bot), (cx - 62 * s, bot)]
        blob(d, jpts(pts + [pts[0]], seed + 'ct', 5 * s, 4)[:-1], cloth, lw,
             seed + 'ct')
        wedge(d, cx - 18 * s, top + 4 * s, cx + 18 * s, bot - 6 * s,
              _blend(cloth, INK, 0.42), lw * .6, seed + 'ctu')
        for sg in (-1, 1):
            blob(d, [(cx + sg * 16 * s, top), (cx + sg * (sw + 4 * s), top),
                     (cx + sg * 62 * s, bot), (cx + sg * 20 * s, bot)],
                 cloth, lw * .9, f'{seed}ctf{sg}')
            blob(d, [(cx + sg * 8 * s, top), (cx + sg * 34 * s, top),
                     (cx + sg * 16 * s, hip - 20 * s)],
                 _blend(cloth, INK, 0.20), lw * .7, f'{seed}ctl{sg}')
        belt(hip + 8 * s, 54, _blend(cloth, INK, 0.36))
        return

    if kind == 'jumper':
        # No opening anywhere. A knit is a single closed shape with a neck
        # cut out of it, and that is the only thing separating it from a
        # jacket at this size.
        bot = hip + 26 * s
        pts = [(cx - sw - 2 * s, top), (cx + sw + 2 * s, top),
               (cx + 50 * s, bot), (cx - 50 * s, bot)]
        blob(d, jpts(pts + [pts[0]], seed + 'jm', 4 * s, 3)[:-1], cloth, lw,
             seed + 'jm')
        blob(d, [(cx - 22 * s, top - 2 * s), (cx + 22 * s, top - 2 * s),
                 (cx, top + 34 * s)], trim, lw * .7, seed + 'jmv')
        wedge(d, cx - 50 * s, bot - 10 * s, cx + 50 * s, bot,
              _blend(cloth, INK, 0.20), lw * .5, seed + 'jmh')
        return

    if kind == 'puffer':
        # Wider than the shoulders on purpose, and banded. Bulk is the point
        # and bulk is the only thing that survives being 90 pixels tall.
        bot = hip + 34 * s
        pts = [(cx - sw - 20 * s, top - 2 * s), (cx + sw + 20 * s, top - 2 * s),
               (cx + 64 * s, bot), (cx - 64 * s, bot)]
        blob(d, jpts(pts + [pts[0]], seed + 'pf', 6 * s, 4)[:-1], cloth, lw,
             seed + 'pf')
        for k in range(4):                          # the quilting
            y = top + 14 * s + k * ((bot - top) / 5.0)
            stroke(d, [(cx - (60 + k) * s, y), (cx + (60 + k) * s, y)],
                   lw * .6, f'{seed}pfq{k}', fill=_blend(cloth, INK, 0.26))
        wedge(d, cx - 26 * s, top - 12 * s, cx + 26 * s, top + 8 * s,
              _blend(cloth, INK, 0.18), lw * .6, seed + 'pfc')
        stroke(d, [(cx, top + 6 * s), (cx, bot - 4 * s)], lw * .5,
               seed + 'pfz', fill=trim)
        return

    if kind == 'openshirt':
        # Two narrow panels and a lot of shirt between them. Short sleeves,
        # so the arms stay bare below the shoulder - that gap is what makes
        # it read as summer rather than as a thin jacket.
        bot = hip + 22 * s
        wedge(d, cx - 22 * s, top, cx + 22 * s, bot, trim, lw * .7,
              seed + 'ost')
        for sg in (-1, 1):
            blob(d, [(cx + sg * 18 * s, top - 2 * s),
                     (cx + sg * (sw + 4 * s), top - 2 * s),
                     (cx + sg * 46 * s, bot), (cx + sg * 20 * s, bot)],
                 cloth, lw, f'{seed}osf{sg}')
            blob(d, [(cx + sg * 4 * s, top - 4 * s),
                     (cx + sg * 30 * s, top - 6 * s),
                     (cx + sg * 20 * s, top + 24 * s)],
                 _blend(cloth, INK, 0.16), lw * .7, f'{seed}osc{sg}')
        return

    if kind == 'overvest':
        # Sleeveless. Narrower than the shoulder so the arm shows on both
        # sides, which is the entire difference between a vest and a jacket.
        bot = hip + 28 * s
        wedge(d, cx - 24 * s, top, cx + 24 * s, bot - 4 * s, trim, lw * .7,
              seed + 'ovs')
        for sg in (-1, 1):
            blob(d, [(cx + sg * 12 * s, top - 2 * s),
                     (cx + sg * 38 * s, top + 2 * s),
                     (cx + sg * 42 * s, bot), (cx + sg * 14 * s, bot)],
                 cloth, lw, f'{seed}ovf{sg}')
            for k in range(2):                      # the pockets
                y = hip - 22 * s + k * 30 * s
                wedge(d, cx + sg * 18 * s, y, cx + sg * 38 * s, y + 20 * s,
                      _blend(cloth, INK, 0.22), lw * .5, f'{seed}ovp{sg}{k}')
        return

    if kind == 'wrap':
        # Crossed over and tied. The V runs much lower than a jacket's and
        # the two edges are not parallel - that asymmetry is the whole read.
        bot = hip + 46 * s
        pts = [(cx - sw - 2 * s, top), (cx + sw + 2 * s, top),
               (cx + 50 * s, bot), (cx - 50 * s, bot)]
        blob(d, jpts(pts + [pts[0]], seed + 'wr', 4 * s, 3)[:-1], cloth, lw,
             seed + 'wr')
        blob(d, [(cx - 26 * s, top - 2 * s), (cx + 26 * s, top - 2 * s),
                 (cx + 10 * s, hip + 10 * s), (cx - 4 * s, hip + 10 * s)],
             _blend(cloth, INK, 0.30), lw * .7, seed + 'wrv')
        blob(d, [(cx - 26 * s, top), (cx + 4 * s, hip + 12 * s),
                 (cx + 44 * s, hip + 4 * s), (cx - 20 * s, top - 2 * s)],
             cloth, lw * .8, seed + 'wrp')
        belt(hip + 16 * s, 44, trim)
        for sg in (-1, 1):                          # the two hanging ties
            stroke(d, [(cx + sg * 8 * s, hip + 22 * s),
                       (cx + sg * 14 * s, hip + 54 * s)], lw * .7,
                   f'{seed}wrt{sg}', fill=trim)
        return

    if kind == 'sailor':
        # An ordinary top with an enormous square collar over it. The collar
        # is the costume; without it this is a jumper.
        bot = hip + 30 * s
        pts = [(cx - sw - 2 * s, top), (cx + sw + 2 * s, top),
               (cx + 50 * s, bot), (cx - 50 * s, bot)]
        blob(d, jpts(pts + [pts[0]], seed + 'sl', 4 * s, 3)[:-1], cloth, lw,
             seed + 'sl')
        blob(d, [(cx - 46 * s, top - 4 * s), (cx + 46 * s, top - 4 * s),
                 (cx + 38 * s, top + 40 * s), (cx, top + 16 * s),
                 (cx - 38 * s, top + 40 * s)], trim, lw * .8, seed + 'slc')
        for k in range(2):
            stroke(d, [(cx - (44 - k * 5) * s, top + (8 + k * 7) * s),
                       (cx, top + (26 + k * 7) * s),
                       (cx + (44 - k * 5) * s, top + (8 + k * 7) * s)],
                   lw * .5, f'{seed}sls{k}', fill=_blend(trim, INK, 0.44))
        blob(d, [(cx - 12 * s, top + 18 * s), (cx + 12 * s, top + 18 * s),
                 (cx, top + 40 * s)], _blend(cloth, INK, 0.30), lw * .6,
             seed + 'slk')
        return

    if kind in ('plate', 'mail'):
        # the cuirass: shoulders wider than the waist, which is the one line
        # that separates armour from a jumper
        pts = [(cx - sw - 6 * s, top), (cx + sw + 6 * s, top),
               (cx + 34 * s, hip + 4 * s), (cx - 34 * s, hip + 4 * s)]
        blob(d, jpts(pts + [pts[0]], seed + 'cu', 3 * s, 3)[:-1], cloth, lw,
             seed + 'cu')
        if kind == 'plate':
            for sg in (-1, 1):                   # pauldrons
                blob(d, wob_ellipse(cx + sg * (sw + 4 * s), top + 10 * s,
                                    26 * s, 20 * s, f'{seed}pa{sg}'),
                     trim, lw, f'{seed}pa{sg}')
            for k in range(2):                   # the tassets over the hip
                y = hip + (4 + k * 18) * s
                wedge(d, cx - (38 + k * 5) * s, y, cx + (38 + k * 5) * s,
                      y + 16 * s, cloth, lw * .7, f'{seed}ts{k}')
                stroke(d, [(cx - (38 + k * 5) * s, y + 15 * s),
                           (cx + (38 + k * 5) * s, y + 15 * s)], lw * .5,
                       f'{seed}tse{k}', fill=_blend(cloth, INK, 0.34))
            stroke(d, [(cx, top + 12 * s), (cx, hip - 4 * s)], lw * .7,
                   seed + 'cuk', fill=_blend(cloth, INK, 0.28))
        else:
            r2 = _rng(seed + 'mail')             # the rings, as a texture
            for i in range(26):
                x = cx + r2.uniform(-40 * s, 40 * s)
                y = top + r2.uniform(10 * s, (hip - top) - 4 * s)
                stroke(d, [(x, y), (x + 6 * s, y)], lw * .35, f'{seed}ml{i}',
                       fill=_blend(cloth, INK, 0.30))
            wedge(d, cx - 38 * s, hip - 2 * s, cx + 38 * s, hip + 12 * s,
                  trim, lw * .7, seed + 'mlh')
        return


def mouth_arc(cx, cy, w, depth, n=9):
    """A curve, not a caret. Three points with a corner in the middle draws a
    sharp '^' - which is why the sad face read as a pinch rather than a frown.
    A parabola through nine points is the difference between an expression and
    a punctuation mark."""
    return [(cx - w + 2 * w * i / (n - 1),
             cy + depth * (1 - (2 * i / (n - 1) - 1) ** 2))
            for i in range(n)]


def _brows_plain(expr):
    """Whether this mood has brows at all in the styles that only draw them
    when there is something to say."""
    return not (expr in ('shock', 'panic', 'wired', 'love')
                or expr in ('tired', 'dazed', 'sad')
                or expr in ('smug', 'evil', 'sus', 'disgust', 'yell', 'bored',
                            'focused', 'awkward', 'embarrassed')
                or expr in STONED_FACES
                or expr in ('angry', 'strain', 'yell', 'laugh', 'cry',
                            'confused', 'disgust'))


def _brow_pair(expr, sgn, by, r, dots):
    """One brow, as the two heights of its ends. Inner end first.

    This used to be a chain of elifs inside the drawing loop, which meant a
    brow could only ever be at the angle of exactly one expression - and an
    expression that can only be itself cannot arrive, it can only appear.
    """
    wide = expr in ('shock', 'panic', 'wired', 'love')
    droop = expr in ('tired', 'dazed', 'sad')
    if wide:
        a, b = by - r * 0.03, by - r * 0.08
    elif droop:
        # without an eyelid to read, brows sloping inward look like anger,
        # so the flat-cartoon face tips them the other way for a sad one
        a, b = ((by + r * 0.10, by - r * 0.02) if dots
                else (by - r * 0.02, by + r * 0.10))
    elif expr in ('angry', 'strain', 'yell', 'evil'):
        a, b = by + r * 0.02, by + r * 0.16
    elif expr in ('smug', 'sus'):
        a, b = by - r * 0.04, by - r * 0.02           # level, and lifted
    elif expr in ('laugh', 'cry'):
        a, b = by - r * 0.06, by + r * 0.04
    elif expr == 'disgust':
        a, b = by + r * 0.06, by - r * 0.02
    elif expr == 'bored':
        a, b = by + r * 0.09, by + r * 0.09           # flat, low, unmoved
    elif expr == 'focused':
        # Low and angled IN. `bored` is the same lid with level brows, and
        # that one difference is the whole distance between somebody who has
        # stopped caring and somebody who has stopped blinking.
        a, b = by + r * 0.02, by + r * 0.14
    elif expr == 'awkward':
        a, b = by - r * 0.10, by - r * 0.04           # both up, and held there
    elif expr == 'embarrassed':
        a, b = by - r * 0.06, by + r * 0.08
    elif expr in STONED_FACES:
        a, b = by + r * 0.12, by + r * 0.15           # low, level, and heavy
    else:
        a, b = by, by + r * 0.02
    y0, y1 = (a, b) if sgn < 0 else (b, a)
    if expr == 'confused':
        # ONE brow up. Two brows doing the same thing is a mood; two brows
        # disagreeing is a joke, and it is the whole face here.
        y0, y1 = ((by - r * 0.16, by - r * 0.12) if sgn < 0
                  else (by + r * 0.06, by + r * 0.12))
    elif expr in ('smug', 'sus') and sgn > 0:
        # the raised one. A single lifted brow is the whole difference
        # between "I doubt that" and "I am furious".
        y0, y1 = by - r * 0.13, by - r * 0.10
    return y0, y1


def head(d, hx, hy, r, expr, idx, seed, hair_i=0, beard=None, hat=None,
         look=None, talk=0.0, prev_expr=None, mix=0.0, rim=None, hairlag=0.0):
    """Oversized white face doing all the acting, in heavy black line.

    `prev_expr` and `mix` are the mood this face is arriving FROM and how much
    of it is left, 1 down to 0. Everything below reads them in one of three
    ways: the brows average the two, the mouth holds the old one until the
    change is mostly over, and the eyes are covered by a blink while they
    swap - because the eyes are the one part that cannot do either.
    """
    # A face is not arriving from the mood it is already in. Enforced HERE
    # rather than only in the caller, because the caller is not the only way
    # in - the editor preview, the cover and the checker all draw heads - and
    # a rule that lives in one of four callers is not a rule.
    if not prev_expr or prev_expr == expr:
        mix = 0.0
    # The mouth changes LATE. A face that changes all at once is a slide, and
    # the order is not arbitrary - brows lead, mouth follows, every time, and
    # a mouth that leads reads as a bad dub.
    mexpr = prev_expr if (mix > 0.52 and prev_expr) else expr
    lk = look_of(look, haircol=hair_i if look is None else None,
                 beard=beard if look is None else None,
                 hat=hat if look is None else None)
    lw = max(3, r * (0.048 if THEME["name"] == "chibi" else 0.075) * tone()['line'])
    hc = HAIRS[int(lk["haircol"]) % len(HAIRS)]
    skin = char_colours(seed, lk.get("skin"), lk.get("shirt"))["skin"]
    dots = THEME["eyes"] == "dot"

    # Where they are LOOKING. Half of what separates a person from an
    # illustration of one is that they are looking at something in particular,
    # and a character holding a phone while staring straight down the lens is
    # the single most mannequin-ish frame this engine can produce.
    #
    # It is the pupils and almost nothing else. The head shifts by a few
    # percent of its own radius, which is enough to read as a turn and small
    # enough that the neck it does not have never shows.
    _gdx, _gdy, _ghd = GAZE.get(str(lk.get("gaze") or 'ahead'), GAZE['ahead'])
    hx = hx + _ghd * r * 1.6

    # The head's own rim, before anything about the head is drawn. A body
    # with a lit edge under a head without one is worse than neither, because
    # the eye reads the join as a mistake rather than as a light.
    if rim:
        _rk, _rc = rim
        blob(d, _head_outline(hx + RIM_DX * r * 0.055 * _rk,
                              hy + RIM_DY * r * 0.055 * _rk,
                              r * (1.0 + 0.035 * _rk), lk["head"], seed),
             _rc, 0, seed)

    # hair that sits behind the head goes down first
    _hlg = hairlag * HAIR_LAG.get(str(lk["hair"]), 0.4)
    if lk["hair"] in ("long", "bob", "curly"):
        _hair(d, hx + _hlg, hy, r, lk["hair"], hc, lw, seed)

    blob(d, _head_outline(hx, hy, r, lk["head"], seed), skin, lw, seed)

    # Blinking used to be `idx % 36`, and idx is the GLOBAL frame counter - so
    # every character on screen blinked on the same frame, every three seconds,
    # for exactly one frame, forever. Faces do not do that. Each one gets its
    # own rhythm off its own name, and a blink lasts two frames because one
    # frame at twelve a second is a flicker rather than a blink.
    bph = int((zlib.crc32(str(seed).encode()) % 41) * fscale())
    bper = int((31 + (zlib.crc32(('b' + str(seed)).encode()) % 17)) * fscale())
    blink = ((idx + bph) % max(2, bper)) < max(2, int(2 * fscale()))
    # And a blink ON the change. This is not decoration: the eyes are the one
    # part of an expression that cannot be mixed or delayed - `wide` and
    # `narrow` are different drawings, not different numbers - so the snap is
    # simply hidden behind a closed lid, which is exactly what a real face
    # does and the reason nobody ever notices it happening.
    # Two frames wide, not one. A single frame at twelve a second is a
    # flicker rather than a blink - the same reason the idle blink is two
    # frames long - and a flicker does not cover anything.
    if 0.12 < mix < 0.88:
        blink = True

    squeeze = expr in ('laugh', 'cry')          # eyes screwed shut, curving UP
    shut = expr in ('shut', 'strain', 'exhausted') or (blink and not squeeze)
    wide = expr in ('shock', 'panic', 'wired', 'love')
    droop = expr in ('tired', 'dazed', 'sad')
    narrow = expr in ('smug', 'evil', 'sus', 'disgust', 'yell', 'bored',
                      'awkward', 'focused')
    # Every one of these gets the bloodshot eye. They are the same red eye with
    # a different mouth and a different amount of lid - which is the whole
    # point, because the eyes ARE the joke and changing them would lose it.
    stoned = expr in STONED_FACES

    ex = r * 0.36
    ey = hy - r * 0.10
    es = r * (0.26 if THEME["eyes"] == "chibi" else 0.20)

    for sgn in (-1, 1):
        cx = hx + sgn * ex
        if squeeze:
            # the upside-down U that means a face is enjoying itself. It is the
            # single most readable comedy eye there is.
            stroke(d, [(cx - es, ey + es * 0.30), (cx, ey - es * 0.36),
                       (cx + es, ey + es * 0.30)], lw * 1.15, f"{seed}sq{sgn}")
            if expr == 'cry':
                # two fat tears, launched sideways
                for k in (0, 1):
                    tx = cx + sgn * es * (0.9 + k * 0.5)
                    ty = ey + es * (0.9 + k * 0.8)
                    blob(d, wob_ellipse(tx, ty, es * 0.30, es * 0.42,
                                        f"{seed}t{sgn}{k}"),
                         (150, 205, 240), lw * 0.7, f"{seed}t{sgn}{k}")
            continue
        if stoned:
            # Heavy lids most of the way down, a bloodshot white, and a pupil
            # that is not looking at the same thing as the other one. The
            # droop is what sells it - wide red eyes read as fury, not as
            # somebody who has completely lost the thread.
            rx, ry = es * 1.16, es * 0.80
            # The white is not white. That is the whole effect, so it has to be
            # properly pink rather than a tint nobody can see at video size.
            blob(d, wob_ellipse(cx, ey, rx, ry, f"{seed}st{sgn}"),
                 (250, 176, 172), lw, f"{seed}st{sgn}")
            rr = _rng(f"{seed}vein{sgn}")
            for k in range(5):               # the red threads across it
                ax = cx + rr.uniform(-rx * .85, rx * .85)
                stroke(d, [(ax, ey - ry * .55), (ax + rr.uniform(-rx * .35, rx * .35),
                                                 ey + ry * .75)],
                       lw * 0.45, f"{seed}v{sgn}{k}", fill=(198, 52, 50))
            # the two pupils disagree about where to look, and by how much is
            # most of what separates one of these faces from the next
            off = sgn * es * STONED_SQUINT.get(expr, 0.30) + _gdx * es * 0.7
            pr = es * 0.32
            _gy = _gdy * es * 0.44
            d.ellipse([cx + off - pr, ey + _gy - pr * 0.88,
                       cx + off + pr, ey + _gy + pr * 0.88], fill=INK)
            # The lid, heavy - and it must stop high enough to leave the red on
            # show. That is the whole set: drop it further and you get somebody
            # asleep, lift it and you get somebody furious.
            hv = STONED_LID.get(expr, 1.0)
            lo = ey - ry * (0.46 - 0.20 * (hv - 1.0))
            lo2 = ey - ry * (0.30 - 0.20 * (hv - 1.0))
            blob(d, [(cx - rx * 1.12, ey - ry * 1.9), (cx + rx * 1.12, ey - ry * 1.9),
                     (cx + rx * 1.06, lo), (cx - rx * 1.06, lo2)],
                 skin, lw, f"{seed}lid{sgn}")
            if expr in ('paranoid', 'wasted'):
                # bags. Somebody who has not slept and is not relaxed about it.
                # A sagging curve, not a bar - a short thick straight line under
                # an eye reads as a grey block at video size, which is worse
                # than no bag at all.
                stroke(d, [(cx - rx * 0.86, ey + ry * 0.96),
                           (cx - rx * 0.24, ey + ry * 1.36),
                           (cx + rx * 0.50, ey + ry * 1.26),
                           (cx + rx * 0.86, ey + ry * 0.94)], lw * 0.42,
                       f"{seed}bag{sgn}",
                       fill=tuple(int(c * 0.62) for c in skin))
            continue
        if expr == 'dead':
            for a, b in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
                stroke(d, [(cx + a[0] * es, ey + a[1] * es),
                           (cx + b[0] * es, ey + b[1] * es)],
                       lw * 1.2, f"{seed}x{sgn}{a[0]}{a[1]}")
            continue
        if expr == 'love':
            hr = es * 1.15
            pts = []
            for i in range(24):
                th = 2 * math.pi * i / 24
                px = 16 * math.sin(th) ** 3
                py = -(13 * math.cos(th) - 5 * math.cos(2 * th)
                       - 2 * math.cos(3 * th) - math.cos(4 * th))
                pts.append((cx + px * hr / 17.0, ey + py * hr / 15.0))
            blob(d, pts, (214, 66, 84), lw * 0.8, f"{seed}hv{sgn}")
            continue
        if narrow:
            # a lid pulled most of the way down. Smug, evil and suspicious are
            # all the same eye - what separates them is the mouth and the brow.
            look = sgn * es * (0.34 if expr == 'sus' else 0.0) + _gdx * es * 0.7
            if expr == 'awkward':
                # BOTH pupils hard to the same side. Eyes that disagree are
                # `sus`; eyes that agree about not meeting yours are the whole
                # of being caught out.
                look = es * 0.62
            elif expr in ('bored', 'focused'):
                look = 0.0
            blob(d, wob_ellipse(cx, ey, es * 1.02, es * 0.44, f"{seed}n{sgn}"),
                 P['white'], lw, f"{seed}n{sgn}")
            pr = es * 0.32
            d.ellipse([cx + look - pr, ey - pr * 0.9,
                       cx + look + pr, ey + pr * 0.9], fill=INK)
            stroke(d, [(cx - es * 1.06, ey - es * 0.34),
                       (cx + es * 1.06, ey - es * 0.30)], lw * 1.2,
                   f"{seed}nl{sgn}")
            continue
        if shut:
            stroke(d, [(cx - es, ey), (cx, ey + es * 0.34), (cx + es, ey)],
                   lw, f"{seed}sh{sgn}")
            if expr == 'exhausted':
                stroke(d, [(cx - es * 0.8, ey + es * 0.75),
                           (cx + es * 0.8, ey + es * 0.75)], lw * 0.7,
                       f"{seed}bag{sgn}",
                       fill=tuple(int(c * 0.82) for c in skin))
            continue
        if expr == 'dazed':
            ey = ey + (es * 0.22 if sgn > 0 else -es * 0.12)
        if THEME["eyes"] == "chibi":
            # Large glossy eyes still follow gaze, blink, and the special moods above.
            rx = es * (1.08 if wide else 0.90)
            ry = es * (1.38 if wide else (0.83 if droop else 1.16))
            px = cx + _gdx * es * 0.24
            py = ey + _gdy * es * 0.20
            blob(d, wob_ellipse(px, py, rx, ry, f"{seed}ce{sgn}"),
                 INK, lw * 0.5, f"{seed}ce{sgn}")
            d.ellipse((px-rx*.64, py-ry*.72, px-rx*.03, py-ry*.10), fill=P['white'])
            d.ellipse((px+rx*.20, py+ry*.29, px+rx*.55, py+ry*.59), fill=P['white'])
            continue
        if THEME["eyes"] == "minimal":
            rx, ry = es * 0.78, es * (1.05 if wide else 0.87)
            blob(d, wob_ellipse(cx, ey, rx, ry, f"{seed}me{sgn}"),
                 P['white'], lw * 0.65, f"{seed}me{sgn}")
            px, py = cx + _gdx * rx * .40, ey + _gdy * ry * .35
            pr = rx * .36
            d.ellipse((px-pr, py-pr, px+pr, py+pr), fill=INK)
            continue
        if dots:
            # a flat cartoon eye is one solid mark - no white, no lid, no pupil
            pr = es * (0.70 if wide else 0.50)
            pry = pr * (0.62 if droop else 1.0)
            # A dot eye has no white for a pupil to travel across, so the
            # only thing that reads is the dot moving against the FACE - which
            # means it has to move a good deal further than it would inside an
            # eye that has an outline to stay in.
            _dx, _dy = _gdx * es * 0.95, _gdy * es * 0.72
            d.ellipse([cx + _dx - pr, ey + _dy - pry,
                       cx + _dx + pr, ey + _dy + pry], fill=INK)
            continue
        rx = es * (1.16 if wide else 1.02)
        ry = es * (1.30 if wide else (0.72 if droop else 0.94))
        blob(d, wob_ellipse(cx, ey, rx, ry, f"{seed}e{sgn}"), P['white'], lw, f"{seed}e{sgn}")
        lid = ey - ry * (0.10 if droop else 0.42)
        stroke(d, [(cx - rx * 1.04, ey - ry * 0.55), (cx, lid), (cx + rx * 1.04, ey - ry * 0.55)],
               lw * 1.25, f"{seed}l{sgn}")
        py = ey + ry * (0.30 if droop else 0.06) + _gdy * ry * 0.50
        px_ = cx + _gdx * rx * 0.46
        pr = rx * 0.36
        d.ellipse([px_ - pr, py - pr, px_ + pr, py + pr], fill=INK)

    if THEME["cheeks"] or expr == 'embarrassed':
        # Embarrassment gets the blush in EVERY style, not only the ones that
        # normally paint cheeks - it is the whole expression. In `sketch`,
        # where there is no colour on a face at all, it is drawn as hatching
        # instead, because a pink patch on a pen drawing is not that style.
        rose = tuple(int(a * 0.66 + b * 0.34) for a, b in zip(skin, (226, 132, 124)))
        hot = expr == 'embarrassed'
        if hot:
            rose = tuple(int(a * 0.35 + b * 0.65) for a, b in zip(skin, (228, 106, 104)))
        for sgn in (-1, 1):
            bx_ = hx + sgn * ex * 1.30
            if hot and not THEME["cheeks"]:
                for k in range(3):
                    yy = ey + es * (1.55 + k * 0.30)
                    stroke(d, [(bx_ - es * 0.70, yy), (bx_ + es * 0.70, yy - es * 0.16)],
                           lw * 0.55, f"{seed}bl{sgn}{k}", fill=(196, 86, 84))
                continue
            d.ellipse([bx_ - es * (0.94 if hot else 0.72), ey + es * 1.55,
                       bx_ + es * (0.94 if hot else 0.72),
                       ey + es * (2.44 if hot else 2.20)], fill=rose)

    by = hy - r * 0.44
    bw = es * 1.5
    plain = _brows_plain(expr)
    for sgn in (-1, 1):
        if THEME["brows"] == "strong" and plain:
            break                      # a calm face in this style has no brows
        cx = hx + sgn * ex
        y0, y1 = _brow_pair(expr, sgn, by, r, dots)
        if mix > 0.0 and prev_expr:
            # The brows MIX. Everything else about an expression is a
            # different shape - a smile and a grimace share no lines - but a
            # brow is two heights, and two heights average. They are also
            # the half of the face that moves first and reads furthest, so
            # blending the one part that can be blended buys most of what a
            # real transition is worth.
            _p0, _p1 = _brow_pair(prev_expr, sgn, by, r, dots)
            y0 = _p0 + (y0 - _p0) * (1.0 - mix)
            y1 = _p1 + (y1 - _p1) * (1.0 - mix)
        pts = [(cx - bw, y0), (cx, (y0 + y1) / 2 - r * 0.04), (cx + bw, y1)]
        blob(d, jpts(pts + [(cx + bw, y1 + r * 0.09), (cx, (y0 + y1) / 2 + r * 0.05),
                            (cx - bw, y0 + r * 0.09)], f"{seed}b{sgn}", r * 0.012, 3),
             INK, 0, f"{seed}b{sgn}")

    if THEME["nose"]:
        stroke(d, [(hx - r * 0.05, hy + r * 0.02), (hx - r * 0.13, hy + r * 0.24),
                   (hx + r * 0.05, hy + r * 0.27)], lw, f"{seed}n")

    my = hy + r * 0.52
    mw = r * 0.26

    if lk["beard"]:
        # a blond beard on pale skin is an invisible beard, so a facial hair
        # colour that lands near the skin tone gets darkened to show up
        bc = hc if _apart(hc, skin, 60) else tuple(int(c * 0.62) for c in hc)
        pts = [(hx - r * 0.72, hy + r * 0.18), (hx - r * 0.76, hy + r * 0.60),
               (hx - r * 0.30, hy + r * 0.98), (hx + r * 0.30, hy + r * 0.98),
               (hx + r * 0.76, hy + r * 0.60), (hx + r * 0.72, hy + r * 0.18),
               (hx + r * 0.46, hy + r * 0.54), (hx - r * 0.46, hy + r * 0.54)]
        blob(d, jpts(pts + [pts[0]], f"{seed}bd", r * 0.03, 3)[:-1], bc, lw, f"{seed}bd")
    if lk["beard"] or lk["moustache"]:
        stroke(d, [(hx - mw * 1.3, my - r * 0.20), (hx, my - r * 0.12),
                   (hx + mw * 1.3, my - r * 0.20)], lw * 1.1, f"{seed}ms")

    # -------------------------------------------------- the stoned mouths
    # Same red eye on all of them. The mouth is what tells them apart, and it
    # has to do all the work, so none of these is subtle.
    if mexpr == 'baked':
        # a slack half-grin, one side lower than the other
        stroke(d, [(hx - mw * 1.00, my + r * 0.02), (hx, my + r * 0.14),
                   (hx + mw * 1.00, my - r * 0.04)], lw * 1.15, f"{seed}m")

    elif mexpr == 'blazed':
        # hanging open, and not on purpose
        blob(d, wob_ellipse(hx, my + r * 0.12, mw * 0.70, r * 0.26, f"{seed}m"),
             (118, 54, 58), lw, f"{seed}m")

    elif mexpr == 'zonked':
        # wide open, gone. The lights are off.
        blob(d, wob_ellipse(hx, my + r * 0.16, mw * 0.92, r * 0.34, f"{seed}m"),
             (112, 50, 54), lw, f"{seed}m")
        blob(d, wob_ellipse(hx, my + r * 0.34, mw * 0.44, r * 0.11, f"{seed}mg"),
             (206, 108, 116), 0, f"{seed}mg")

    elif mexpr == 'giggly':
        # laughing, with the teeth showing, on red eyes
        blob(d, wob_ellipse(hx, my + r * 0.10, mw * 1.12, r * 0.28, f"{seed}m"),
             (120, 58, 60), lw, f"{seed}m")
        blob(d, wob_ellipse(hx, my - r * 0.02, mw * 0.96, r * 0.07, f"{seed}mt"),
             P['white'], 0, f"{seed}mt")

    elif mexpr == 'munchies':
        # tongue out over the lip. Hungry, and very pleased about it.
        blob(d, wob_ellipse(hx, my + r * 0.04, mw * 0.94, r * 0.18, f"{seed}m"),
             (118, 54, 58), lw, f"{seed}m")
        blob(d, wob_ellipse(hx + mw * 0.12, my + r * 0.26, mw * 0.46, r * 0.20,
                            f"{seed}tg"), (216, 118, 126), lw, f"{seed}tg")

    elif mexpr == 'couch':
        # nothing. A flat line and a jaw that has given up.
        stroke(d, [(hx - mw * 0.88, my + r * 0.10), (hx + mw * 0.88, my + r * 0.12)],
               lw * 1.1, f"{seed}m")

    elif mexpr == 'paranoid':
        # a tight wobble, and the only one here with the eyes barely lidded
        stroke(d, [(hx - mw * 0.72, my + r * 0.06), (hx - mw * 0.24, my - r * 0.02),
                   (hx + mw * 0.24, my + r * 0.10), (hx + mw * 0.72, my + r * 0.00)],
               lw, f"{seed}m")
        d.ellipse([hx + r * 0.58, hy - r * 0.34, hx + r * 0.70, hy - r * 0.12],
                  fill=(176, 214, 240), outline=INK, width=3)

    elif mexpr == 'blissed':
        # a wide, calm, closed-mouth smile. Completely content. It has to be
        # noticeably wider than the neutral mouth or it reads as neutral.
        stroke(d, mouth_arc(hx, my - r * 0.06, mw * 1.44, r * 0.30), lw * 1.2,
               f"{seed}m")
        for sg in (-1, 1):                    # the corners tuck up
            stroke(d, [(hx + sg * mw * 0.72, my + r * 0.04),
                       (hx + sg * mw * 0.86, my - r * 0.08)], lw * 0.9,
                   f"{seed}mc{sg}")

    elif mexpr == 'glazed':
        # a small oval, slightly off-centre. Nobody is home.
        blob(d, wob_ellipse(hx + mw * 0.12, my + r * 0.10, mw * 0.34, r * 0.15,
                            f"{seed}m"), (120, 58, 60), lw, f"{seed}m")

    elif mexpr == 'wasted':
        # open, crooked, and drooping to one side
        blob(d, [(hx - mw * 0.92, my - r * 0.02), (hx + mw * 0.86, my + r * 0.08),
                 (hx + mw * 0.62, my + r * 0.32), (hx - mw * 0.74, my + r * 0.24)],
             (116, 52, 56), lw, f"{seed}m")

    elif mexpr == 'laugh':
        # wide open, tipped back, with a tongue. The tongue is what makes it a
        # laugh instead of a scream.
        blob(d, wob_ellipse(hx, my + r * 0.10, mw * 1.15, r * 0.30, f"{seed}m"),
             (120, 58, 60), lw, f"{seed}m")
        blob(d, wob_ellipse(hx, my - r * 0.02, mw * 0.98, r * 0.07, f"{seed}mt"),
             P['white'], 0, f"{seed}mt")
        blob(d, wob_ellipse(hx, my + r * 0.30, mw * 0.52, r * 0.12, f"{seed}mg"),
             (206, 108, 116), 0, f"{seed}mg")

    elif mexpr == 'yell':
        # bigger than laugh, squarer, and no tongue - a shout is all throat
        blob(d, wob_ellipse(hx, my + r * 0.14, mw * 1.05, r * 0.38, f"{seed}m"),
             (110, 48, 52), lw, f"{seed}m")
        blob(d, wob_ellipse(hx, my - r * 0.06, mw * 0.92, r * 0.08, f"{seed}mt"),
             P['white'], 0, f"{seed}mt")

    elif mexpr == 'cry':
        stroke(d, mouth_arc(hx, my + r * 0.16, mw * 1.1, -r * 0.22), lw,
               f"{seed}m")

    elif mexpr == 'smug':
        # a smirk is not a small smile - it is a smile that only happens on
        # one side of the face, and that asymmetry is the entire joke
        stroke(d, [(hx - mw * 0.85, my + r * 0.06), (hx, my + r * 0.04),
                   (hx + mw * 0.95, my - r * 0.10)], lw * 1.1, f"{seed}m")

    elif mexpr == 'evil':
        blob(d, [(hx - mw * 1.15, my - r * 0.06), (hx + mw * 1.15, my - r * 0.06),
                 (hx + mw * 0.72, my + r * 0.26), (hx - mw * 0.72, my + r * 0.26)],
             (120, 58, 60), lw, f"{seed}m")
        n = 5
        for i in range(n):                       # a row of teeth
            x0 = hx - mw * 1.05 + (2.10 * mw) * i / n
            blob(d, [(x0, my - r * 0.05), (x0 + 2.10 * mw / n, my - r * 0.05),
                     (x0 + 1.05 * mw / n, my + r * 0.10)],
                 P['white'], 0, f"{seed}tooth{i}")

    elif mexpr == 'confused':
        stroke(d, [(hx - mw * 0.8, my + r * 0.04), (hx - mw * 0.25, my - r * 0.04),
                   (hx + mw * 0.25, my + r * 0.06), (hx + mw * 0.8, my - r * 0.02)],
               lw, f"{seed}m")

    elif mexpr == 'disgust':
        stroke(d, [(hx - mw * 0.9, my - r * 0.02), (hx - mw * 0.2, my + r * 0.08),
                   (hx + mw * 0.5, my - r * 0.04), (hx + mw * 0.9, my + r * 0.02)],
               lw, f"{seed}m")
        blob(d, wob_ellipse(hx + mw * 0.35, my + r * 0.16, mw * 0.34, r * 0.13,
                            f"{seed}tg"), (206, 108, 116), lw * 0.8, f"{seed}tg")

    elif mexpr == 'dead':
        stroke(d, [(hx - mw * 0.8, my + r * 0.02), (hx + mw * 0.8, my + r * 0.02)],
               lw, f"{seed}m")
        blob(d, wob_ellipse(hx + mw * 0.45, my + r * 0.16, mw * 0.30, r * 0.16,
                            f"{seed}tg"), (206, 108, 116), lw * 0.8, f"{seed}tg")

    elif mexpr == 'love':
        stroke(d, mouth_arc(hx, my - r * 0.02, mw * 0.9, r * 0.16), lw, f"{seed}m")

    elif mexpr == 'sus':
        stroke(d, [(hx - mw * 0.7, my + r * 0.02), (hx + mw * 0.7, my - r * 0.01)],
               lw * 1.1, f"{seed}m")

    elif mexpr == 'bored':
        # dead level and slightly too long. `tired` droops, which is a face
        # that would rather be asleep; this one has simply stopped caring.
        stroke(d, [(hx - mw * 1.05, my + r * 0.04), (hx + mw * 1.05, my + r * 0.04)],
               lw * 1.05, f"{seed}m")

    elif mexpr == 'focused':
        # small, tight and slightly off centre. A mouth doing as little as
        # possible, because everything this face has is going into the eyes.
        stroke(d, [(hx - mw * 0.52, my + r * 0.02), (hx + mw * 0.46, my)],
               lw * 1.15, f"{seed}m")

    elif mexpr == 'awkward':
        # The grimace: a wide flat mouth with the teeth showing right across
        # it. Nothing else on this face is doing anything, which is the point -
        # somebody trying very hard to look normal.
        blob(d, jpts([(hx - mw * 1.20, my - r * 0.06), (hx + mw * 1.20, my - r * 0.06),
                      (hx + mw * 1.14, my + r * 0.12), (hx - mw * 1.14, my + r * 0.12),
                      (hx - mw * 1.20, my - r * 0.06)], f"{seed}m", mw * 0.05, 3)[:-1],
             P['white'], lw, f"{seed}m")
        for k in range(4):
            tx_ = hx - mw * 0.72 + k * mw * 0.48
            stroke(d, [(tx_, my - r * 0.05), (tx_, my + r * 0.11)], lw * 0.42,
                   f"{seed}mt{k}")

    elif mexpr == 'embarrassed':
        # a small, tight, apologetic smile, pushed off to one side
        stroke(d, mouth_arc(hx + mw * 0.22, my + r * 0.02, mw * 0.56, r * 0.10),
               lw, f"{seed}m")

    elif mexpr == 'stoned':
        # a loose, lopsided, slightly-too-pleased grin
        stroke(d, [(hx - mw * 0.9, my + r * 0.02), (hx - mw * 0.2, my + r * 0.12),
                   (hx + mw * 0.6, my + r * 0.06), (hx + mw * 0.95, my - r * 0.05)],
               lw * 1.1, f"{seed}m")

    elif mexpr == 'drunk':
        stroke(d, [(hx - mw * 0.85, my + r * 0.06), (hx - mw * 0.1, my - r * 0.02),
                   (hx + mw * 0.5, my + r * 0.10), (hx + mw * 0.9, my + r * 0.01)],
               lw, f"{seed}m")
        # one bead of sweat, the same one panic gets
        blob(d, wob_ellipse(hx + r * 0.70, hy - r * 0.34, r * 0.08, r * 0.12,
                            f"{seed}dsw"), (168, 210, 236), lw * 0.7, f"{seed}dsw")

    elif mexpr == 'happy':
        stroke(d, mouth_arc(hx, my - r * 0.05, mw, r * 0.20), lw, f"{seed}m")
    elif mexpr in ('shock', 'panic'):
        # panic is shock that has been going on too long: a longer mouth, and
        # one bead of sweat. They used to be the same drawing exactly.
        tall = mw * (1.05 if mexpr == 'panic' else 0.80)
        blob(d, wob_ellipse(hx, my + r * 0.06, mw * 0.58, tall, f"{seed}m"),
             (120, 58, 60), lw, f"{seed}m")
        if mexpr == 'panic':
            blob(d, wob_ellipse(hx + r * 0.74, hy - r * 0.30, r * 0.09, r * 0.13,
                                f"{seed}sw"), (168, 210, 236), lw * 0.7, f"{seed}sw")
    elif mexpr == 'wired':
        # an open grin with a band of teeth, instead of the white box with
        # three dots in it that looked like a sticking plaster
        blob(d, wob_ellipse(hx, my + r * 0.05, mw * 1.05, r * 0.15, f"{seed}m"),
             (120, 58, 60), lw, f"{seed}m")
        blob(d, wob_ellipse(hx, my - r * 0.01, mw * 0.90, r * 0.05, f"{seed}mt"),
             P['white'], 0, f"{seed}mt")
    elif mexpr in ('sad', 'dazed'):
        stroke(d, mouth_arc(hx, my + r * 0.10, mw, -r * 0.16), lw, f"{seed}m")
        if mexpr == 'dazed':                     # not unhappy, just not present
            stroke(d, mouth_arc(hx + mw * 0.3, my + r * 0.10, mw * 0.5, r * 0.07),
                   lw * 0.9, f"{seed}m2")
    elif mexpr == 'exhausted':
        stroke(d, mouth_arc(hx, my + r * 0.08, mw * 0.8, -r * 0.10), lw, f"{seed}m")
    elif mexpr == 'tired':                        # weary, not unhappy
        stroke(d, [(hx - mw * 0.9, my), (hx + mw * 0.5, my + r * 0.02),
                   (hx + mw * 0.9, my + r * 0.07)], lw, f"{seed}m")
    else:
        stroke(d, [(hx - mw * 0.9, my), (hx, my + r * 0.03), (hx + mw * 0.9, my)],
               lw, f"{seed}m")

    # ---- the mouth moving, over whatever the expression just drew ----------
    # Not for the faces that are ALREADY a wide open mouth - laugh, yell, a
    # shocked gasp. Opening those further does nothing and closing them fights
    # the expression.
    if talk > 0.04 and expr not in ('laugh', 'yell', 'shock', 'panic',
                                'wired', 'dead'):
        op = r * 0.44 * talk
        blob(d, wob_ellipse(hx, my + r * 0.06 + op * 0.35, mw * (0.70 + 0.42 * talk),
                            op, f"{seed}talk"), (120, 58, 60), lw, f"{seed}talk")
        if talk > 0.45:                      # a glimpse of teeth on the vowels
            blob(d, wob_ellipse(hx, my + r * 0.06 - op * 0.42,
                                mw * (0.50 + 0.24 * talk), op * 0.26,
                                f"{seed}talkt"), P['white'], 0, f"{seed}talkt")

    if THEME["cheeklines"]:
        for sgn in (-1, 1):
            stroke(d, [(hx + sgn * r * 0.30, hy + r * 0.34),
                       (hx + sgn * r * 0.44, hy + r * 0.50),
                       (hx + sgn * r * 0.40, hy + r * 0.64)],
                   lw * 0.7, f"{seed}c{sgn}")

    # hair that sits on top of the head goes down last
    if lk["hair"] not in ("long", "bob", "curly"):
        _hair(d, hx + _hlg, hy, r, lk["hair"], hc, lw, seed)

    # Glasses and hats used to be booleans. They are NAMED now - and `True`
    # still means exactly what it always meant, because every script written
    # before this line existed says `CAST: bob | glasses` and has to keep
    # drawing the same pair of round frames it always drew.
    _gl = lk["glasses"]
    if _gl:
        if _gl == 'shades':
            # sunglasses: two filled lenses and a bridge. Filled is the whole
            # difference - an outline the same shape is a pair of reading
            # glasses, and the joke of putting sunglasses on is that the eyes
            # go away.
            for sgn in (-1, 1):
                cx = hx + sgn * ex
                blob(d, wob_ellipse(cx, ey, es * 1.42, es * 1.16,
                                    f"{seed}sg{sgn}", 0.02),
                     (38, 38, 48), lw * 0.9, f"{seed}sg{sgn}")
            stroke(d, [(hx - ex + es * 1.3, ey - es * 0.16),
                       (hx + ex - es * 1.3, ey - es * 0.16)], lw * 1.1,
                   f"{seed}sgb")
        else:
            for sgn in (-1, 1):
                cx = hx + sgn * ex
                stroke(d, wob_ellipse(cx, ey, es * 1.36, es * 1.20, f"{seed}g{sgn}", 0.02)
                       + [(cx + es * 1.36, ey)], lw * 0.9, f"{seed}g{sgn}")
            stroke(d, [(hx - ex + es * 1.3, ey), (hx + ex - es * 1.3, ey)], lw * 0.9, f"{seed}gb")

    _ht = lk["hat"]
    if _ht:
        if _ht == 'beanie':
            # a knitted hat sits ON the skull and comes down over the ears -
            # no brim at all, which is the entire silhouette difference
            blob(d, jpts([(hx - r * 0.94, hy - r * 0.30), (hx - r * 0.90, hy - r * 1.02),
                          (hx - r * 0.40, hy - r * 1.30), (hx + r * 0.40, hy - r * 1.30),
                          (hx + r * 0.90, hy - r * 1.02), (hx + r * 0.94, hy - r * 0.30),
                          (hx - r * 0.94, hy - r * 0.30)], f"{seed}bn", r * 0.03, 3)[:-1],
                 hc, lw, f"{seed}bn")
            wedge(d, hx - r * 0.96, hy - r * 0.48, hx + r * 0.96, hy - r * 0.24,
                  _blend(hc, INK, 0.22), lw, f"{seed}bnb")
        elif _ht == 'cap':
            # a baseball cap: a low crown and a peak that sticks out to ONE
            # side. The peak is the read - a symmetrical brim is a sun hat.
            blob(d, jpts([(hx - r * 0.92, hy - r * 0.72), (hx - r * 0.80, hy - r * 1.22),
                          (hx + r * 0.62, hy - r * 1.24), (hx + r * 0.92, hy - r * 0.74),
                          (hx - r * 0.92, hy - r * 0.72)], f"{seed}cp", r * 0.03, 3)[:-1],
                 hc, lw, f"{seed}cp")
            blob(d, jpts([(hx - r * 0.30, hy - r * 0.86), (hx - r * 1.46, hy - r * 0.78),
                          (hx - r * 1.44, hy - r * 0.58), (hx - r * 0.30, hy - r * 0.62),
                          (hx - r * 0.30, hy - r * 0.86)], f"{seed}cpp", r * 0.03, 3)[:-1],
                 _blend(hc, INK, 0.16), lw, f"{seed}cpp")
        else:
            wedge(d, hx - r * 0.62, hy - r * 1.34, hx + r * 0.62, hy - r * 0.92, hc, lw, f"{seed}h2")
            wedge(d, hx - r * 1.04, hy - r * 1.00, hx + r * 1.04, hy - r * 0.80, hc, lw, f"{seed}h1")

    # The costume's headpiece goes on last, over the finished face. Some of
    # them (the plague beak, the executioner's hood) cover it entirely, and
    # that is deliberate: a face nobody can see is the whole point of both.
    if lk.get("garb"):
        _garb_head(d, lk["garb"], hx, hy, r, lw, str(seed))


def _bar(d, cx, y, s, lw, seed, half=150, plate=30):
    """A loaded barbell, seen end-on. Used by squat, deadlift and press.

    The plates are what make it a barbell rather than a stick: a bare bar in a
    drawing this simple reads as a pole, and a pole is what somebody sweeps
    with.
    """
    steel = _blend(P['white'], INK, 0.34)
    stroke(d, [(cx - half * s, y), (cx + half * s, y)], lw * 0.9,
           seed + 'bar', fill=steel)
    for sg in (-1, 1):
        for k, f in enumerate((0.66, 0.80)):
            px = cx + sg * half * f * s
            pr = plate * s * (1.0 - k * 0.26)
            blob(d, wob_ellipse(px, y, pr * 0.34, pr, f'{seed}pl{sg}{k}'),
                 (48, 46, 54), lw * 0.5, f'{seed}pl{sg}{k}')
        stroke(d, [(cx + sg * half * 0.94 * s, y - 12 * s),
                   (cx + sg * half * 0.94 * s, y + 12 * s)], lw * 0.7,
               f'{seed}col{sg}', fill=steel)


def _horse(d, cx, feet, s, lw, seed):
    """A horse in profile, facing right, for somebody to sit on.

    Proportion is the whole job here and the first go got it wrong: a round
    barrel on short legs reads as a pig. A horse is roughly twice as long as
    it is deep, its legs are as long as its body is deep, and its neck leaves
    the shoulder at about forty-five degrees. Everything else is detail, and
    it is drawn flat on purpose - a horse with more detail on it than the
    rider pulls the eye off the person doing the talking.
    """
    hide, dark = (146, 106, 68), (92, 66, 42)
    back = feet - 200 * s                      # the line the rider sits on
    belly = feet - 92 * s
    x0, x1 = cx - 120 * s, cx + 112 * s
    # legs first, so the barrel covers where they join. Front pair forward,
    # back pair angled - a horse standing with four vertical posts is a table.
    for fx, fwd in ((-96, 0), (-70, 0), (66, 1), (94, 1)):
        knee = belly + (feet - belly) * 0.52
        toe = fx + (14 if fwd else -12)
        stroke(d, [(cx + fx * s, belly - 8 * s),
                   (cx + (fx + (6 if fwd else -8)) * s, knee),
                   (cx + toe * s, feet - 6 * s)],
               lw * 1.6, f'{seed}lg{fx}', fill=hide)
        blob(d, wob_ellipse(cx + toe * s, feet - 4 * s, 12 * s, 8 * s,
                            f'{seed}hf{fx}'), dark, lw * .5, f'{seed}hf{fx}')
    # the barrel: long and shallow, with the chest deeper than the hindquarters
    body = [(x0, back + 34 * s), (x0 + 24 * s, back + 4 * s),
            (cx - 20 * s, back), (cx + 40 * s, back + 6 * s),
            (x1, back + 30 * s), (x1 - 6 * s, belly - 10 * s),
            (cx + 20 * s, belly + 6 * s), (cx - 50 * s, belly + 2 * s),
            (x0 + 10 * s, belly - 18 * s)]
    blob(d, jpts(body + [body[0]], seed + 'br', 4 * s, 3)[:-1], hide, lw,
         seed + 'br')
    stroke(d, [(x0 - 4 * s, back + 30 * s), (x0 - 44 * s, back + 96 * s),
               (x0 - 30 * s, belly + 30 * s)], lw * 2.4, seed + 'tl',
           fill=dark)                          # the tail
    # neck and head, one path, leaving the shoulder at forty-five degrees
    # Wide at the shoulder, narrowing to the poll. A neck of even thickness
    # is a stick, and a horse with a stick for a neck reads as a dog.
    neck = [(cx + 44 * s, back + 30 * s), (cx + 92 * s, back - 54 * s),
            (cx + 138 * s, back - 112 * s), (cx + 180 * s, back - 104 * s),
            (cx + 166 * s, back - 56 * s), (cx + 128 * s, back - 10 * s),
            (cx + 112 * s, back + 44 * s)]
    blob(d, jpts(neck + [neck[0]], seed + 'nk', 3 * s, 3)[:-1], hide, lw,
         seed + 'nk')
    head = [(cx + 148 * s, back - 108 * s), (cx + 186 * s, back - 112 * s),
            (cx + 214 * s, back - 82 * s), (cx + 206 * s, back - 66 * s),
            (cx + 172 * s, back - 72 * s), (cx + 146 * s, back - 88 * s)]
    blob(d, jpts(head + [head[0]], seed + 'hd', 2 * s, 3)[:-1], hide, lw,
         seed + 'hd')
    for k, ex in enumerate((150, 166)):        # ears
        blob(d, [(cx + ex * s, back - 108 * s),
                 (cx + (ex + 5) * s, back - 132 * s),
                 (cx + (ex + 14) * s, back - 106 * s)], dark, lw * .6,
             f'{seed}er{k}')
    blob(d, wob_ellipse(cx + 178 * s, back - 92 * s, 6 * s, 5 * s, seed + 'ey'),
         INK, 0, seed + 'ey')
    blob(d, wob_ellipse(cx + 206 * s, back - 78 * s, 5 * s, 4 * s, seed + 'ns'),
         dark, 0, seed + 'ns')
    stroke(d, [(cx + 150 * s, back - 104 * s), (cx + 112 * s, back - 52 * s),
               (cx + 70 * s, back + 8 * s)], lw * 2.2, seed + 'mn', fill=dark)
    wedge(d, cx - 40 * s, back - 8 * s, cx + 46 * s, back + 26 * s,
          (98, 62, 44), lw * .8, seed + 'sd')  # the saddle
    stroke(d, [(cx + 40 * s, back + 8 * s), (cx + 132 * s, back - 62 * s)],
           lw * .7, seed + 'rn', fill=(72, 52, 38))          # the reins


# ------------------------------------------------------- the things they hold
# Every one of these is drawn around a hand, not around a place in the frame.
# They are deliberately BIG - a phone drawn to scale against a head this size
# is four pixels of grey at 9:16 and might as well not be there. It is the same
# rule the plank pose is built on: a picture you can read beats a correct one.

def _hd_phone(d, x, y, s, lw, seed, face=1):
    """A phone, and the object the whole pack turns on.

    Screen out or screen away is the difference between 'they are looking at
    something' and 'we are looking at what they see', and half the shots in a
    creator video are one or the other."""
    w, h = 32 * s, 58 * s
    # The BACK of a phone is drawn mid-grey, not the near-black a phone really
    # is. In `sketch` every limb is solid ink, so a dark object held against
    # the body merged straight into the arm and read as a bib. Contrast beats
    # accuracy: it has to be a different value from whatever it is held in
    # front of, in all three styles.
    body = (140, 142, 152) if face <= 0 else (36, 34, 42)
    blob(d, jpts([(x - w, y - h), (x + w, y - h), (x + w, y + h),
                  (x - w, y + h), (x - w, y - h)], seed + 'ph', w * 0.05, 3)[:-1],
         body, lw * 0.7, seed + 'ph')
    if face > 0:
        # the lit screen. A pale panel inset all round - the black border IS
        # the phone, and without it a bright rectangle reads as a card
        gl = (206, 226, 240)
        d.rectangle([x - w * 0.76, y - h * 0.82, x + w * 0.76, y + h * 0.80],
                    fill=gl)
        for i in range(3):                    # a hint of something on it
            yy = y - h * 0.46 + i * h * 0.40
            d.rectangle([x - w * 0.52, yy, x + w * (0.10 + 0.42 * (i % 2)),
                         yy + h * 0.11], fill=(126, 150, 172))
    else:
        # the back: a camera bump, top left. One square with two dots in it,
        # which is the whole of what a phone's back looks like from six feet
        d.rounded_rectangle([x - w * 0.70, y - h * 0.78, x - w * 0.04,
                             y - h * 0.32], w * 0.20, fill=(46, 44, 52))
        for k in (0, 1):
            d.ellipse([x - w * 0.58 + k * w * 0.30, y - h * 0.68 + k * w * 0.18,
                       x - w * 0.30 + k * w * 0.30, y - h * 0.68 + w * 0.44
                       + k * w * 0.18], fill=(96, 132, 156))


def _hd_cup(d, x, y, s, lw, seed, face=1):
    w, h = 24 * s, 30 * s
    blob(d, jpts([(x - w * 0.86, y - h), (x + w * 0.86, y - h),
                  (x + w * 0.62, y + h), (x - w * 0.62, y + h),
                  (x - w * 0.86, y - h)], seed + 'cu', w * 0.05, 3)[:-1],
         P['white'], lw * 0.7, seed + 'cu')
    stroke(d, [(x - w * 0.9, y - h * 0.62), (x + w * 0.9, y - h * 0.62)],
           lw * 0.9, seed + 'cul', fill=(196, 90, 62))
    stroke(d, [(x + w * 0.8, y - h * 0.3), (x + w * 1.5, y - h * 0.1),
               (x + w * 0.7, y + h * 0.4)], lw * 0.7, seed + 'cuh')


def _hd_keys(d, x, y, s, lw, seed, face=1):
    """A RING with keys hanging off it. The ring is what makes it keys - three
    key shapes on their own read as arrows, which is a lesson the axe icon
    already taught this file the long way round."""
    rr = 13 * s
    stroke(d, wob_ellipse(x, y - rr, rr, rr, seed + 'kr'), lw * 0.85,
           seed + 'kr', fill=(150, 150, 158), close=True)
    for k, (ang, ln) in enumerate(((-0.42, 40), (0.05, 50), (0.48, 36))):
        ex_, ey_ = x + math.sin(ang) * ln * s, y + math.cos(ang) * ln * s
        stroke(d, [(x, y), (ex_, ey_)], lw * 1.0, f"{seed}kk{k}",
               fill=(178, 172, 140) if k % 2 else (162, 166, 176))
        # the bit, at the far end - two teeth, on one side only
        for t in (0.72, 0.88):
            px, py = x + (ex_ - x) * t, y + (ey_ - y) * t
            stroke(d, [(px, py), (px + math.cos(ang) * 9 * s,
                                  py - math.sin(ang) * 9 * s)],
                   lw * 0.8, f"{seed}kt{k}{t}", fill=(178, 172, 140))


def _hd_bag(d, x, y, s, lw, seed, face=1):
    w, h = 34 * s, 30 * s
    stroke(d, [(x - w * 0.5, y - h * 0.4), (x, y - h * 1.5),
               (x + w * 0.5, y - h * 0.4)], lw * 0.8, seed + 'bgh')
    blob(d, jpts([(x - w, y - h * 0.4), (x + w, y - h * 0.4),
                  (x + w * 0.86, y + h * 1.3), (x - w * 0.86, y + h * 1.3),
                  (x - w, y - h * 0.4)], seed + 'bg', w * 0.04, 3)[:-1],
         (150, 108, 78), lw * 0.7, seed + 'bg')


def _hd_camera(d, x, y, s, lw, seed, face=1):
    w, h = 36 * s, 24 * s
    blob(d, jpts([(x - w, y - h), (x + w, y - h), (x + w, y + h),
                  (x - w, y + h), (x - w, y - h)], seed + 'cm', w * 0.04, 3)[:-1],
         (44, 42, 50), lw * 0.7, seed + 'cm')
    d.rectangle([x - w * 0.34, y - h * 1.34, x + w * 0.18, y - h], fill=(44, 42, 50))
    blob(d, wob_ellipse(x + w * 0.10, y, h * 0.72, h * 0.72, seed + 'cl'),
         (28, 30, 40), lw * 0.7, seed + 'cl')
    d.ellipse([x + w * 0.10 - h * 0.30, y - h * 0.30,
               x + w * 0.10 + h * 0.30, y + h * 0.30], fill=(120, 158, 186))


def _hd_mic(d, x, y, s, lw, seed, face=1):
    h = 46 * s
    stroke(d, [(x, y + h * 0.5), (x, y - h * 0.3)], lw * 1.5, seed + 'mch',
           fill=(46, 44, 52))
    blob(d, wob_ellipse(x, y - h * 0.62, 15 * s, 20 * s, seed + 'mcb'),
         (150, 152, 160), lw * 0.8, seed + 'mcb')
    for k in range(3):
        stroke(d, [(x - 12 * s, y - h * 0.86 + k * 9 * s),
                   (x + 12 * s, y - h * 0.86 + k * 9 * s)], lw * 0.45,
               f"{seed}mg{k}", fill=(96, 98, 108))


def _hd_laptop(d, x, y, s, lw, seed, face=1):
    w = 46 * s
    blob(d, jpts([(x - w, y + 4 * s), (x + w, y + 4 * s), (x + w * 1.1, y + 14 * s),
                  (x - w * 1.1, y + 14 * s), (x - w, y + 4 * s)], seed + 'lb',
                 w * 0.03, 3)[:-1], (168, 170, 178), lw * 0.7, seed + 'lb')
    blob(d, jpts([(x - w * 0.94, y - 52 * s), (x + w * 0.94, y - 52 * s),
                  (x + w, y + 2 * s), (x - w, y + 2 * s),
                  (x - w * 0.94, y - 52 * s)], seed + 'ls', w * 0.03, 3)[:-1],
         (58, 58, 68), lw * 0.7, seed + 'ls')
    d.rectangle([x - w * 0.80, y - 46 * s, x + w * 0.80, y - 4 * s],
                fill=(158, 190, 210))


def _hd_clothes(d, x, y, s, lw, seed, face=1):
    """An armful of clothes: a heap with sleeves coming out of it. Anything
    tidier reads as a folded towel, and the joke is that it is not tidy."""
    w = 40 * s
    for k, (dx_, dy_, col) in enumerate(((-8, 4, (198, 128, 140)),
                                         (10, -6, (120, 150, 190)),
                                         (0, -20, (216, 196, 132)))):
        blob(d, wob_ellipse(x + dx_ * s, y + dy_ * s, w * (0.95 - k * 0.10),
                            20 * s, f"{seed}cl{k}", 0.09),
             col, lw * 0.6, f"{seed}cl{k}")
    stroke(d, [(x - w * 0.9, y - 6 * s), (x - w * 1.4, y + 26 * s)],
           lw * 1.6, seed + 'clsl', fill=(120, 150, 190))


def _hd_brush(d, x, y, s, lw, seed, face=1):
    stroke(d, [(x, y + 16 * s), (x, y - 34 * s)], lw * 1.1, seed + 'brh',
           fill=(180, 140, 96))
    blob(d, wob_ellipse(x, y - 42 * s, 11 * s, 15 * s, seed + 'brb'),
         (60, 58, 66), lw * 0.6, seed + 'brb')


def _hd_bottle(d, x, y, s, lw, seed, face=1):
    w, h = 15 * s, 34 * s
    blob(d, jpts([(x - w, y - h * 0.5), (x + w, y - h * 0.5), (x + w, y + h),
                  (x - w, y + h), (x - w, y - h * 0.5)], seed + 'bo',
                 w * 0.06, 3)[:-1], (176, 206, 226), lw * 0.7, seed + 'bo')
    d.rectangle([x - w * 0.5, y - h * 0.96, x + w * 0.5, y - h * 0.46],
                fill=(70, 130, 160))


def _hd_snack(d, x, y, s, lw, seed, face=1):
    w, h = 20 * s, 28 * s
    blob(d, jpts([(x - w, y - h), (x + w, y - h), (x + w * 0.8, y + h),
                  (x - w * 0.8, y + h), (x - w, y - h)], seed + 'sn',
                 w * 0.06, 3)[:-1], (206, 128, 72), lw * 0.7, seed + 'sn')
    stroke(d, [(x - w * 0.9, y - h * 0.2), (x + w * 0.9, y - h * 0.2)],
           lw * 0.5, seed + 'snl', fill=(240, 226, 200))


def _hd_remote(d, x, y, s, lw, seed, face=1):
    w, h = 11 * s, 34 * s
    blob(d, jpts([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h),
                  (x - w, y - h)], seed + 'rm', w * 0.08, 3)[:-1],
         (48, 46, 54), lw * 0.7, seed + 'rm')
    for k in range(3):
        d.ellipse([x - w * 0.4, y - h * 0.6 + k * h * 0.4,
                   x + w * 0.4, y - h * 0.6 + k * h * 0.4 + w * 0.8],
                  fill=(190, 80, 70) if not k else (150, 152, 160))


def _hand_over(d, x, y, rr, seed, skin, lw, w=0.38, up=0.56):
    """A hand seen from the back, big enough to cover a face.

    Three goes at this. The first two drew ellipses over the eyes and both read
    as GOGGLES - correctly, because two round shapes the size of eyes, sitting
    where the eyes are, is what goggles look like. A shape drawn inside a face
    outline is read as part of the face.

    The third drew four separate fingers and a separate palm, and at video size
    five outlined shapes touching each other collapsed into a picket fence.
    That is the same lesson the limbs in character() are built on: a body drawn
    piece by piece prints a seam at every join, and the seams are what give a
    generated drawing away.

    So it is ONE polygon - one fill, one outline - whose top edge happens to
    have four bumps in it. Two things make it read as a hand rather than a
    mitten: it covers most of the face rather than just the eyes, and its
    fingers stop on the pale forehead rather than in the hair, and they are
    SHALLOW. A head is about fifty pixels across in a wide shot; four fingers
    standing a third of a head tall in that space came out as a dark fringe
    under a dark fringe. What survives at that size is a gently scalloped top
    edge - enough to say hand, not enough to become texture. Silhouette over
    detail, the same rule the whole engine is built on.
    """
    # How heavy the line round it is. A style with a bold outline draws
    # this shape with the same bold outline, and at face size that is a
    # black bar with a sliver of skin in it - the hand disappears and the
    # line is all that is left. So the outline here is a dial.
    lw = lw * float(THEME.get("hand_ink") or 1.0)
    pw = rr * w
    fw = pw * 2.0 / 4.0
    knuckle = y - rr * (up - 0.15)
    # the thumb first, so the palm covers where it joins on
    blob(d, jpts([(x - pw * 0.80, y + rr * 0.44), (x - pw * 1.46, y + rr * 0.16),
                  (x - pw * 1.30, y - rr * 0.10), (x - pw * 0.70, y + rr * 0.16),
                  (x - pw * 0.80, y + rr * 0.44)], seed + 'tb', pw * 0.10, 3)[:-1],
         skin, lw * 0.95, seed + 'tb')
    pts = [(x - pw * 1.02, y + rr * 0.62), (x + pw * 1.02, y + rr * 0.62),
           (x + pw * 1.04, knuckle)]
    for k in (3, 2, 1, 0):
        cxk = x - pw + (k + 0.5) * fw
        tip = y - rr * (up - abs(k - 1.5) * 0.055)
        pts += [(cxk + fw * 0.46, knuckle), (cxk + fw * 0.34, tip),
                (cxk - fw * 0.34, tip), (cxk - fw * 0.46, knuckle)]
    pts += [(x - pw * 1.04, knuckle), (x - pw * 1.02, y + rr * 0.62)]
    # barely wobbled. At video size a jittered fingertip is a smudge, and four
    # smudges in a row are the picket fence again by another route.
    blob(d, jpts(pts, seed + 'hn', pw * 0.025, 2)[:-1], skin, lw * 1.05,
         seed + 'hn')


# --------------------------------------------------------------- footwear
# A fit check is the outfit, then the watch, then the SHOES - in that order,
# and until now the engine drew one shoe for everybody.
#
# These are silhouettes, not products. A sneaker at 9:16 is about fifteen
# pixels long, so what separates one from another is its outline and nothing
# else: how tall the ankle is, how thick the sole is, how far the toe runs.
# Seven shapes is what that size can actually hold, and no real design is
# copied into any of them.
SHOE = {
    # sole: how thick the slab under it is. ankle: how far it climbs the leg.
    # toe: how far it runs forward. snub: how square the front is.
    # The numbers are pushed well past life - at 9:16 a shoe is fifteen pixels
    # long and a realistic difference between a trainer and a boot is nothing
    # at all. Exaggeration is the only thing that survives the resize.
    'low':     dict(sole=0.26, ankle=0.00, toe=1.00, snub=0.84),
    'chunky':  dict(sole=0.78, ankle=0.16, toe=1.10, snub=1.00),
    'high':    dict(sole=0.30, ankle=1.05, toe=0.96, snub=0.90),
    'runner':  dict(sole=0.42, ankle=0.00, toe=1.30, snub=0.52),
    'boot':    dict(sole=0.44, ankle=1.45, toe=0.88, snub=0.86),
    'loafer':  dict(sole=0.14, ankle=0.00, toe=0.98, snub=0.62),
    'slide':   dict(sole=0.30, ankle=0.00, toe=0.74, snub=1.06),
}
SHOE_NAMES = tuple(SHOE)


def _shoe(d, pts, style, s, lw, seed, col):
    """One shoe, drawn over the foot the pose already put there.

    `pts` is the heel-to-toe segment every pose draws for a foot, so this needs
    no pose to know it exists - which is the same trick the held objects use,
    and the reason seven shoe shapes cost nothing per pose.

    Built in SCREEN space, not along the foot. The first version measured
    everything perpendicular to the foot segment, and because a standing foot
    in this art points outward and slightly down, the ankle collar of a boot
    came out as a spike going sideways. A sole is under a shoe and a collar is
    above it, in the frame, whichever way the toe is turned.
    """
    k = SHOE.get(style)
    if not k or len(pts) < 2:
        return
    xs = [q[0] for q in pts]
    x0, x1 = min(xs), max(xs)
    base = max(q[1] for q in pts)
    heel_at_left = pts[-1][0] >= pts[0][0]
    up = 30 * s
    ln = max(20 * s, (x1 - x0)) * k['toe'] * 1.30
    hx0 = x0 - 6 * s if heel_at_left else x1 + 6 * s
    sgn = 1 if heel_at_left else -1
    toe = hx0 + sgn * ln
    sole = up * k['sole']
    ank = up * k['ankle']
    # the upper: heel, over the instep, down to a toe rounded off by `snub`
    body = [(hx0, base),
            (hx0, base - up * 0.86),
            (hx0 + sgn * ln * 0.34, base - up * 0.92),
            (hx0 + sgn * ln * 0.72, base - up * 0.60),
            (toe, base - up * 0.34 * k['snub']),
            (toe, base)]
    blob(d, jpts(body + [body[0]], seed + 'sh', up * 0.045, 3)[:-1], col,
         lw * 0.85, seed + 'sh')
    if ank > up * 0.12:
        # the collar, climbing the leg. This is the whole of what makes a boot
        # a boot and a high top a high top.
        blob(d, jpts([(hx0, base - up * 0.30),
                      (hx0 + sgn * ln * 0.44, base - up * 0.30),
                      (hx0 + sgn * ln * 0.40, base - up * 0.70 - ank),
                      (hx0 + sgn * ln * 0.02, base - up * 0.76 - ank),
                      (hx0, base - up * 0.30)], seed + 'sha', up * 0.04, 3)[:-1],
             col, lw * 0.85, seed + 'sha')
        for i in range(3):
            yy = base - up * 0.66 - ank * (0.22 + i * 0.30)
            stroke(d, [(hx0 + sgn * ln * 0.06, yy),
                       (hx0 + sgn * ln * 0.36, yy - up * 0.06)],
                   lw * 0.40, f"{seed}shl{i}", fill=_blend(col, P['white'], 0.72))
    if sole > up * 0.08:
        # the slab underneath. On a chunky trainer this IS the shoe.
        pale = _blend(col, P['white'], 0.58)
        d.polygon([(hx0 - sgn * 2 * s, base + 1),
                   (toe + sgn * 2 * s, base + 1),
                   (toe + sgn * 2 * s, base - sole),
                   (hx0 - sgn * 2 * s, base - sole)], fill=pale)
        stroke(d, [(hx0, base - sole), (toe, base - sole)], lw * 0.45,
               seed + 'shs')
        stroke(d, [(hx0 - sgn * 2 * s, base), (toe + sgn * 2 * s, base)],
               lw * 0.45, seed + 'shb')
    if style == 'slide':
        # one strap, and nothing behind it. An open back is the read.
        stroke(d, [(hx0 + sgn * ln * 0.30, base - up * 0.20),
                   (hx0 + sgn * ln * 0.52, base - up * 0.86)],
               lw * 2.2, seed + 'shst', fill=_blend(col, INK, 0.28))


def _watch(d, pts, style, s, lw, seed):
    """On the wrist, just back from the hand. Small, and it has to be: a watch
    the size of a fist is a handcuff."""
    if len(pts) < 2:
        return
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    f = 0.74                               # back along the forearm from the hand
    wx, wy = ax + (bx - ax) * f, ay + (by - ay) * f
    rr = 13 * s
    band = (52, 50, 58) if style != 'bracelet' else (206, 176, 96)
    face = {'watch': (232, 232, 236), 'smartwatch': (150, 196, 226),
            'bracelet': (222, 196, 120), 'band': (86, 130, 170)}.get(style,
                                                                    (232, 232, 236))
    blob(d, wob_ellipse(wx, wy, rr * 0.92, rr * 0.92, seed + 'wb'), band,
         lw * 0.7, seed + 'wb')
    if style != 'bracelet':
        blob(d, wob_ellipse(wx, wy, rr * 0.56, rr * 0.56, seed + 'wf'), face,
             lw * 0.5, seed + 'wf')


def _chain(d, hx, hy, r, style, lw, seed):
    """Round the neck, under the chin. A V rather than a circle: a closed loop
    at this size is a collar, and a collar is a different garment."""
    col = {'chain': (226, 196, 108), 'pendant': (226, 196, 108),
           'cord': (86, 74, 62)}.get(style, (226, 196, 108))
    y0 = hy + r * 0.86
    pts = [(hx - r * 0.52, y0), (hx - r * 0.30, y0 + r * 0.30),
           (hx, y0 + r * 0.42), (hx + r * 0.30, y0 + r * 0.30),
           (hx + r * 0.52, y0)]
    stroke(d, pts, lw * 0.85, seed + 'ch', fill=col)
    if style == 'pendant':
        blob(d, wob_ellipse(hx, y0 + r * 0.54, r * 0.11, r * 0.13, seed + 'chp'),
             col, lw * 0.5, seed + 'chp')

def _hd_controller(d, x, y, s, lw, seed, face=1):
    """A gamepad. Two grips and a body - the grips are the read, because a
    plain rounded rectangle at this size is a phone."""
    w, h = 30 * s, 15 * s
    body = (56, 54, 64)
    blob(d, jpts([(x - w, y - h), (x + w, y - h), (x + w * 1.10, y + h * 0.4),
                  (x + w * 0.62, y + h * 1.9), (x + w * 0.30, y + h * 1.3),
                  (x - w * 0.30, y + h * 1.3), (x - w * 0.62, y + h * 1.9),
                  (x - w * 1.10, y + h * 0.4), (x - w, y - h)],
                 seed + 'ct', w * 0.05, 3)[:-1], body, lw * 0.7, seed + 'ct')
    d.ellipse([x - w * 0.72, y - h * 0.6, x - w * 0.30, y + h * 0.5],
              fill=(150, 152, 162))
    for k in (0, 1):
        d.ellipse([x + w * (0.30 + k * 0.34), y - h * (0.5 - k * 0.6),
                   x + w * (0.54 + k * 0.34), y + h * (0.1 + k * 0.6)],
                  fill=(196, 92, 88) if k else (120, 170, 214))


def _hd_headset(d, x, y, s, lw, seed, face=1):
    r = 15 * s
    stroke(d, mouth_arc(x, y - r * 1.4, r * 1.5, -r * 0.8), lw * 1.6,
           seed + 'hsb', fill=(56, 54, 64))
    for sg in (-1, 1):
        blob(d, wob_ellipse(x + sg * r * 1.5, y - r * 0.2, r * 0.5, r * 0.8,
                            f"{seed}hsc{sg}"), (56, 54, 64), lw * 0.7,
             f"{seed}hsc{sg}")


def _hd_keyfob(d, x, y, s, lw, seed, face=1):
    w, h = 12 * s, 18 * s
    blob(d, jpts([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h),
                  (x - w, y - h)], seed + 'kf', w * 0.10, 3)[:-1],
         (44, 42, 52), lw * 0.7, seed + 'kf')
    for k in (0, 1):
        d.ellipse([x - w * 0.44, y - h * (0.5 - k * 0.7),
                   x + w * 0.44, y - h * (0.1 - k * 0.7)],
                  fill=(196, 92, 88) if k else (150, 152, 162))
    stroke(d, [(x, y - h), (x, y - h * 1.7)], lw * 1.2, seed + 'kfr',
           fill=(150, 150, 158))


def _hd_shoebox(d, x, y, s, lw, seed, face=1):
    w, h = 40 * s, 20 * s
    blob(d, jpts([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h),
                  (x - w, y - h)], seed + 'sb', w * 0.03, 3)[:-1],
         (216, 196, 160), lw * 0.7, seed + 'sb')
    d.rectangle([x - w, y - h * 1.5, x + w, y - h * 0.6], fill=(196, 172, 132),
                outline=INK, width=max(2, int(lw * 0.7)))
    d.rectangle([x - w * 0.34, y - h * 0.3, x + w * 0.34, y + h * 0.5],
                fill=(238, 232, 220))


def _hd_shoe(d, x, y, s, lw, seed, face=1):
    """One shoe, held up. The held version is bigger and turned than the one on
    a foot, because the whole reason to hold a shoe is that somebody is looking
    at it."""
    w = 34 * s
    blob(d, jpts([(x - w, y + 10 * s), (x - w * 0.94, y - 10 * s),
                  (x - w * 0.30, y - 16 * s), (x + w * 0.42, y - 4 * s),
                  (x + w, y + 6 * s), (x + w, y + 14 * s),
                  (x - w, y + 14 * s), (x - w, y + 10 * s)],
                 seed + 'sh', w * 0.04, 3)[:-1], (240, 238, 232), lw * 0.8,
         seed + 'sh')
    d.polygon([(x - w, y + 10 * s), (x + w, y + 8 * s), (x + w, y + 16 * s),
               (x - w, y + 17 * s)], fill=(180, 182, 190))
    for k in range(3):
        stroke(d, [(x - w * (0.44 - k * 0.20), y - 8 * s),
                   (x - w * (0.20 - k * 0.20), y - 2 * s)], lw * 0.45,
               f"{seed}shl{k}")


def _hd_tablet(d, x, y, s, lw, seed, face=1):
    w, h = 34 * s, 46 * s
    blob(d, jpts([(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h),
                  (x - w, y - h)], seed + 'tb', w * 0.04, 3)[:-1],
         (52, 50, 60), lw * 0.7, seed + 'tb')
    d.rectangle([x - w * 0.84, y - h * 0.86, x + w * 0.84, y + h * 0.86],
                fill=(200, 222, 238) if face > 0 else (86, 84, 96))


def _hd_spear(d, x, y, s, lw, seed, face=1):
    """A wooden shaft with a knapped point lashed to it.

    Held UPRIGHT with the point up, because that is how a spear is carried
    when it is not being used and this channel needs it to read as a tool
    somebody owns rather than as a weapon aimed at anybody. A pose that
    lowers the hand lowers the spear with it.
    """
    # Tall. A spear that does not clear the head reads as a stick, and the
    # whole point of it in this genre is the silhouette: a figure with a
    # vertical line beside it is a person who hunts.
    h = 196 * s
    wood = (146, 112, 78)
    stroke(d, [(x - 3 * s, y + h * 0.46), (x + 3 * s, y - h * 0.44)],
           lw * 1.3, seed + 'spsh', fill=wood)
    # the point: a leaf shape, not a triangle. A triangle on a stick is an
    # arrow symbol; the leaf is what a struck flake actually looks like.
    tipx, tipy = x + 3.6 * s, y - h * 0.52
    blob(d, jpts([(tipx, tipy - 12 * s), (tipx + 6 * s, tipy + 2 * s),
                  (tipx, tipy + 15 * s), (tipx - 6 * s, tipy + 2 * s)],
                 seed + 'sptp', s * 0.9, 3)[:-1],
         (150, 148, 142), lw * 0.7, seed + 'sptp')
    # the lashing, which is the detail that says somebody made this
    for k in range(2):
        stroke(d, [(x + 2.6 * s - 5 * s, y - h * 0.36 + k * 7 * s),
                   (x + 2.6 * s + 5 * s, y - h * 0.39 + k * 7 * s)],
               lw * 0.55, "%ssl%d" % (seed, k), fill=(92, 72, 54))


def _hd_flake(d, x, y, s, lw, seed, face=1):
    """One struck stone flake, held between finger and thumb."""
    blob(d, jpts([(x - 11 * s, y + 2 * s), (x + 2 * s, y - 13 * s),
                  (x + 12 * s, y + 4 * s), (x - 2 * s, y + 12 * s)],
                 seed + 'flk', s * 1.1, 3)[:-1],
         (152, 150, 144), lw * 0.7, seed + 'flk')
    stroke(d, [(x - 6 * s, y - 2 * s), (x + 6 * s, y + 3 * s)], lw * 0.45,
           seed + 'flkr', fill=(118, 116, 112))


HELD = {'phone': _hd_phone, 'cup': _hd_cup, 'keys': _hd_keys, 'bag': _hd_bag,
        'spear': _hd_spear, 'flake': _hd_flake,
        'camera': _hd_camera, 'mic': _hd_mic, 'laptop': _hd_laptop,
        'clothes': _hd_clothes, 'brush': _hd_brush, 'bottle': _hd_bottle,
        'snack': _hd_snack, 'remote': _hd_remote,
        'controller': _hd_controller, 'headset': _hd_headset,
        'keyfob': _hd_keyfob, 'shoebox': _hd_shoebox, 'shoe': _hd_shoe,
        'tablet': _hd_tablet}


def _backhead(d, hx, hy, r, lk, lw, seed):
    """The back of somebody's head.

    A fit check is three shots - front, side, back - and the engine could only
    ever draw a face. This is the one that costs nothing to add and changes the
    most: a figure with no face on it reads instantly as turned away, and the
    turn is the whole point of the shot.

    It is the head outline filled with HAIR rather than skin, plus one ear on
    each side and a hairline at the neck. Nothing else survives at this size,
    and nothing else is needed.
    """
    hc = HAIRS[int(lk["haircol"]) % len(HAIRS)]
    skin = char_colours(seed, lk.get("skin"), lk.get("shirt"))["skin"]
    if lk["hair"] == "bald":
        blob(d, _head_outline(hx, hy, r, lk["head"], seed), skin, lw, seed)
    else:
        blob(d, _head_outline(hx, hy, r, lk["head"], seed), hc, lw, seed)
        # long hair falls further down the back than it does at the sides
        if lk["hair"] in ("long", "bob", "ponytail", "curly"):
            blob(d, jpts([(hx - r * 0.88, hy - r * 0.20),
                          (hx - r * 0.94, hy + r * 1.30),
                          (hx + r * 0.94, hy + r * 1.30),
                          (hx + r * 0.88, hy - r * 0.20),
                          (hx - r * 0.88, hy - r * 0.20)], seed + 'bh',
                         r * 0.04, 3)[:-1], hc, lw, seed + 'bh')
    for sgn in (-1, 1):
        blob(d, wob_ellipse(hx + sgn * r * 0.88, hy + r * 0.06, r * 0.13,
                            r * 0.20, f"{seed}ear{sgn}"), skin, lw * 0.8,
             f"{seed}ear{sgn}")
    if lk["hair"] != "bald":
        stroke(d, mouth_arc(hx, hy + r * 0.66, r * 0.60, -r * 0.16), lw * 0.7,
               seed + 'nape')
    if lk.get("hat"):
        _ht = lk["hat"]
        if _ht == 'cap':
            # a cap from behind is the crown and the strap gap
            blob(d, jpts([(hx - r * 0.92, hy - r * 0.72), (hx - r * 0.80, hy - r * 1.22),
                          (hx + r * 0.80, hy - r * 1.22), (hx + r * 0.92, hy - r * 0.72),
                          (hx - r * 0.92, hy - r * 0.72)], seed + 'bcp',
                         r * 0.03, 3)[:-1], hc, lw, seed + 'bcp')
            wedge(d, hx - r * 0.24, hy - r * 0.90, hx + r * 0.24, hy - r * 0.70,
                  _blend(hc, INK, 0.30), lw * 0.7, seed + 'bcs')
        elif _ht == 'beanie':
            blob(d, jpts([(hx - r * 0.94, hy - r * 0.30), (hx - r * 0.90, hy - r * 1.02),
                          (hx + r * 0.90, hy - r * 1.02), (hx + r * 0.94, hy - r * 0.30),
                          (hx - r * 0.94, hy - r * 0.30)], seed + 'bbn',
                         r * 0.03, 3)[:-1], hc, lw, seed + 'bbn')


# ------------------------------------------------------------------ reach
# Where an elbow has to be for a hand to land on a point.
#
# Two bones of fixed length, a shoulder and a target: the elbow is on the
# intersection of two circles, and there are always exactly two answers,
# mirrored across the shoulder-to-target line. Which one is right is not a
# maths question - both are - so the pose decides, by keeping the elbow on
# the side it was already on. That is the only reason this can be dropped
# into ninety-one hand-written arms without any of them being told about it.
REACH_SLACK = 0.985       # never fully locked; a straight arm reads as broken


def _ik2(sx, sy, ex, ey, tx, ty, l1, l2):
    """Elbow and hand, for an arm from (sx,sy) trying to reach (tx,ty)."""
    dx, dy = tx - sx, ty - sy
    d = math.hypot(dx, dy)
    if d < 1e-6:
        dx, dy, d = 0.0, 1.0, 1.0        # straight down, arbitrarily
    # An arm has two limits, not one. It cannot reach past its own length,
    # and a two-bone arm whose bones are unequal cannot fold nearer than the
    # difference between them either - the first version only knew about the
    # far one, so a target close to the shoulder came back with a forearm
    # five pixels long instead of ninety.
    far = (l1 + l2) * REACH_SLACK
    near = abs(l1 - l2) * 1.02
    ok = near <= d <= far
    if not ok:
        # Move the HAND to the nearest place it can actually be, along the
        # same line, and say so - a caller that wants the body to lean or
        # step needs to know it happened.
        d = max(near, min(far, d))
        tx, ty = sx + dx / math.hypot(dx, dy) * d, sy + dy / math.hypot(dx, dy) * d
        dx, dy = tx - sx, ty - sy
    ux, uy = dx / d, dy / d
    a = (d * d + l1 * l1 - l2 * l2) / (2.0 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    px, py = sx + ux * a, sy + uy * a
    nx, ny = -uy, ux
    # Both answers, and then the one the pose already chose.
    c1 = (px + nx * h, py + ny * h)
    c2 = (px - nx * h, py - ny * h)
    side = (ex - sx) * nx + (ey - sy) * ny
    return (c1 if side >= 0 else c2), (tx, ty), ok


def _ik_arm(parts, target, hand_slot=None):
    """Point the arm nearest `target` at it. Returns whether it got there.

    Nearest rather than named, for the same reason the reach-for-a-prop code
    picks that way: poses do not label their arms and should not have to
    start. The one already closest to the thing is the one a person would
    use.
    """
    best, bd = None, None
    for p in parts:
        if p[0] == "limb" and p[5] and len(p[1]) > 1:
            q = p[1][-1]
            d2 = (q[0] - target[0]) ** 2 + (q[1] - target[1]) ** 2
            if bd is None or d2 < bd:
                best, bd = p, d2
    if best is None:
        return False
    pts = best[1]
    sx, sy = pts[0]
    if len(pts) >= 3:
        ex, ey = pts[-2]
        l1 = math.hypot(ex - sx, ey - sy)
        l2 = math.hypot(pts[-1][0] - ex, pts[-1][1] - ey)
    else:
        # A two-point arm has no elbow written down. Split it in half and
        # bend it away from the body, which is the way an elbow goes.
        tot = math.hypot(pts[-1][0] - sx, pts[-1][1] - sy)
        l1 = l2 = max(1.0, tot * 0.5)
        ex, ey = (sx + pts[-1][0]) * 0.5, (sy + pts[-1][1]) * 0.5 + l1 * 0.3
    el, hd, ok = _ik2(sx, sy, ex, ey, target[0], target[1], l1, l2)
    pts[:] = [(sx, sy), el, hd]
    if hand_slot is not None and hand_slot[0] is not None:
        hand_slot[0] = (hd[0], hd[1], hand_slot[0][2], hand_slot[0][3])
    return ok


# --------------------------------------------------------- clothed body
# Everything here reads a THEME dial through .get with a default that means
# "off", so a style that has not asked for any of it draws exactly what it
# drew before.
SHADE_DX, SHADE_DY = -0.40, -0.52   # where the light is, in limb widths


def _along(pts):
    """The direction a limb is pointing at its far end, and the normal to it.

    Every one of these drawings has to work on an arm that could be going
    any way at all, so none of them may assume up. The pose already put the
    hand somewhere; this is how the hand finds out which way it is facing.
    """
    hx, hy = pts[-1]
    px, py = pts[-2] if len(pts) > 1 else (hx, hy + 1.0)
    dx, dy = hx - px, hy - py
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    return hx, hy, ux, uy, -uy, ux


def _oval(cx_, cy_, ux, uy, vx, vy, a, b, n=26):
    """An ellipse lying along a direction rather than along the screen."""
    out = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        ca, sa = math.cos(t) * a, math.sin(t) * b
        out.append((cx_ + ux * ca + vx * sa, cy_ + uy * ca + vy * sa))
    return out


def _hand_mitt(d, pts, w, sd, col, dark, ink_w, toward, ox, oy):
    """A hand that points the way the arm points, with a thumb on it.

    A circle on the end of a sleeve is a full stop, and at any size where
    the hand matters the eye reads it as one. Two things fix that: the shape
    is longer along the arm than across it, so it has a direction, and the
    thumb sits on the side facing the body, which is the side a thumb is on.
    """
    hx, hy, ux, uy, vx, vy = _along(pts)
    # which side the body is on, so the thumb goes in rather than out
    sg = 1.0 if (vx * (toward - hx)) >= 0 else -1.0
    a, b = w * 2.00, w * 1.62
    palm = _oval(hx + ux * w * 0.28, hy + uy * w * 0.28, ux, uy, vx, vy, a, b)
    th = _oval(hx - ux * w * 0.55 + vx * sg * w * 1.30,
               hy - uy * w * 0.55 + vy * sg * w * 1.30,
               ux, uy, vx, vy, w * 1.05, w * 0.74, 16)
    for ring, tag in ((th, 'tb'), (palm, 'pl')):
        if dark is not col:
            blob(d, ring, dark, ink_w, sd + tag)
            d.polygon([(q[0] - ox, q[1] - oy) for q in ring], fill=col)
        else:
            blob(d, ring, col, ink_w, sd + tag)


def _shoe_sole(d, pts, w, sd, col):
    """The dark strip a shoe stands on.

    One stroke, and it is the whole difference between a shoe and a dark
    lump: a lump has no bottom, and the bottom is the part that says this
    thing is resting on a floor.
    """
    hx, hy, ux, uy, vx, vy = _along(pts)
    # Down the screen, not down the limb - a sole is flat whatever angle the
    # leg came in at, because the floor is flat.
    x0, y0 = pts[-2] if len(pts) > 1 else (hx - w, hy)
    stroke(d, [(min(x0, hx) - w * 0.25, max(y0, hy) + w * 0.80),
               (max(x0, hx) + w * 0.85, max(y0, hy) + w * 0.80)],
           w * 0.66, sd + 'sl', amp=w * 0.10, fill=col)


def _shirt_collar(d, pts, lw, sd, col):
    """Where the shirt stops and the person starts.

    Drawn off the polygon's own top edge rather than from the pose, because
    every pose builds its torso differently and none of them knows it is
    wearing anything.
    """
    # Off the bounding box, not off two of the polygon's own points. A torso
    # is built differently by every pose and some of them have three corners
    # near the top; picking "the two highest" then put the collar down one
    # side of the chest like a crease.
    xs = [q[0] for q in pts]
    ys = [q[1] for q in pts]
    wid = max(xs) - min(xs)
    if wid < lw * 2.0:
        return
    mx = (max(xs) + min(xs)) * 0.5
    stroke(d, mouth_arc(mx, min(ys) + lw * 0.55, wid * 0.44, wid * 0.15),
           lw * 0.60, sd + 'cl', fill=col)


# ------------------------------------------------------- pose transitions
# A person changing what they are doing.
#
# Ninety-one poses, and until now every one of them arrived on a frame
# boundary: at 1.99 seconds somebody is standing and at 2.00 they are
# kneeling, with nothing in between. On a cut that is fine - it is the
# grammar, and the eye reads the new shot rather than the change. Inside a
# shot it is the single most obvious thing wrong with this engine, because
# it is the one thing no real body does.
#
# Nothing here draws. Every pose in this file ends by handing `finish_head`
# a list of limbs, and a limb is a list of points - so a pose caught just
# before it is drawn is a bag of numbers, and two bags of numbers with the
# same shape have a midpoint. That is the whole idea: run the pose the body
# is LEAVING a second time with the drawing switched off, and walk the
# points from there to here.
#
# Closed form, because it has to be: beats render out of order in separate
# processes and nothing can carry a frame's state into the next one. Given
# a time, this knows where every limb is, and it would give the same answer
# if the frames were rendered backwards.
POSE_BLEND = [False]      # off; a script turns it on with MOVEMENT: on
POSE_T = 0.26             # seconds a change of pose takes
POSE_OVER = 0.90          # and how far past it the limbs carry on


def _pose_k(since):
    """How much of the pose being LEFT is still showing, 1 down to 0.

    Not a straight ease. A body leaves a pose faster than it settles into
    the next one - the letting go is quick and the arriving is slow - and a
    symmetrical curve reads as a machine sliding between two states.

    And it goes slightly NEGATIVE near the end, which is not a mistake: a
    negative here means past the destination rather than short of it, so the
    hand arrives a few percent beyond where it was going and comes back.
    That is follow-through, it is most of what separates a drawn movement
    from a slider being dragged, and it costs one term.
    """
    if since is None or since <= 0.0:
        return 1.0
    if since >= POSE_T:
        return 0.0
    u = since / POSE_T
    return (1.0 - u) ** 1.8 - POSE_OVER * (u ** 3) * (1.0 - u)


def _mix_pts(a, b, k):
    return [(q[0] + (p[0] - q[0]) * k, q[1] + (p[1] - q[1]) * k)
            for p, q in zip(a, b)]


def _mix_parts(a, b, k):
    """Two poses' geometry, `k` of the way back towards the first.

    None when the two are not the same shape, and then the cut stands. That
    is not a failure to paper over: standing and lying on the floor are not
    made of the same limbs in the same order, and a number halfway between
    them is not half a person, it is a mess. Better a clean cut than a
    confident wrong picture - the same rule the director works to.

    The seeds come from `b` throughout, so the hand-drawn wobble on a limb
    belongs to the pose being arrived at and holds still while the limb
    moves. Crossfading the jitter as well makes the ink crawl, which reads
    as bad video rather than as a drawing.
    """
    if a is None or b is None or len(a) != len(b):
        return None
    out = []
    for pa, pb in zip(a, b):
        tag = pa[0]
        if tag != pb[0]:
            return None
        if tag == 'prop':
            out.append(pb)          # drawn by its own function; nothing to mix
            continue
        if tag == 'limb':
            if (pa[4] != pb[4] or pa[5] != pb[5]
                    or len(pa[1]) != len(pb[1])):
                return None
            out.append(('limb', _mix_pts(pa[1], pb[1], k),
                        pb[2] + (pa[2] - pb[2]) * k, pb[3], pb[4], pb[5]))
        elif tag == 'shape':
            if pa[3] != pb[3] or len(pa[1]) != len(pb[1]):
                return None
            out.append(('shape', _mix_pts(pa[1], pb[1], k), pb[2], pb[3]))
        else:
            return None
    return out


def character(d, cx, feet, s, pose, expr, idx, seed='sam', hair_i=0,
              beard=None, hat=None, look=None, talk=0.0, beat_t=None,
              listen=None, prev_expr=None, rim=None, reaching=False,
              carry=None, reach=None, blend=None, _collect=None):
    """Big head, small body. `s` scales, `feet` is the ground line.

    The limbs are collected first and drawn in two passes - every outline, then
    every fill - rather than finished one at a time. Drawing a limb complete
    would print its outline straight across the joint where the next limb
    overlaps it, and a person made of visible seams is the thing that gives a
    generated character away."""
    lk = look_of(look, haircol=hair_i if look is None else None,
                 beard=beard if look is None else None,
                 hat=hat if look is None else None)
    body = lk["body"]
    # a child is shorter with a proportionally bigger head - the classic cue
    # A child is a smaller person, not a squashed one. Shortening only the body
    # left the head at adult size, which sitting down turned into a balloon on
    # a bib. Scaling the whole figure keeps every proportion sane in every
    # pose, and the head gets a small boost on top - big head, small everything
    # is the cue that reads as 'child' at any size.
    if body == "child":
        s = s * 0.74
    s *= THEME.get("body_scale", 1.0)
    hgt = float(lk["height"]) * THEME.get("height_scale", 1.0)
    hs = (1.0 if body != "child" else 1.10) * THEME.get("head_scale", 1.0)

    lw = max(3, 11 * s * tone()['line'])
    # How much muscle. Applied inside L() rather than at each of the forty-odd
    # limb calls, so every pose in this function - standing, sitting, on the
    # floor, kneeling, on a horse - gets it without any of them knowing the
    # dial exists.
    bd = BUILD.get(str(lk.get("build") or "normal"), BUILD["normal"])
    SHO_W = 44 * s * bd['sho']         # shoulder half-width
    HIP_W = 33 * s * bd['waist']       # and the waist under it
    r = 78 * s * hs
    hip = feet - 150 * s * hgt
    sho = feet - 262 * s * hgt
    # ---- the body's own clock ------------------------------------------
    # `idx` is a global frame counter, so this is wall time and two beats in a
    # row continue the same breath instead of restarting it. A breath that
    # resets on every cut is worse than no breath at all.
    _tt = idx / float(FPS)
    _ph = _mphase(seed)
    _amp = MOTION[0] * tone()['idle']
    _br = math.sin((_tt * BREATH_HZ + _ph) * 2.0 * math.pi)
    _wt = math.sin((_tt * WEIGHT_HZ + _ph * 1.7) * 2.0 * math.pi)
    # the arms are told where the torso was a moment ago, not where it is
    _wt_lag = math.sin(((_tt - ARM_LAG) * WEIGHT_HZ + _ph * 1.7) * 2.0 *
                       math.pi)
    _st = _settle(beat_t)
    # Where this pose is in its own movement. None for the poses that hold
    # still, which is most of them and rightly so.
    act = _act_phase(pose, idx, beat_t, seed)

    # ---- performances that happen in the face ---------------------------
    # They do not draw a body of their own. They bend the gaze, the
    # expression and where the head sits, then hand over to `stand` - which
    # is how a real reaction shot works too: the body does almost nothing.
    _carry = carry
    _hoff = [0.0, 0.0]
    _bounce = 0.0
    # `lookup` is an arm pose that would be a lie without this. A hand over
    # the eyes and a face pointed straight down the lens is somebody
    # saluting; the gaze is what makes it searching.
    if pose == 'lookup' and lk.get('gaze') in (None, '', 'ahead'):
        lk = dict(lk, gaze='up')
    # Where this face is between the mood it had and the mood it has. Only
    # ever set when the shot did not cut - see the caller. Across a cut a
    # snap is not a fault, it is the grammar.
    _mix = _emote_mix(beat_t) if (prev_expr and prev_expr != expr) else 0.0
    if pose in FACE_ACTS:
        _p = act if act is not None else 1.0
        if pose == 'doubletake':
            # away, hold, snap, widen. The HOLD is the joke - without the
            # pause before the snap it is a man turning his head.
            _s0, _k = _stage(_p, 0.30, 0.16, 0.10, 0.44)
            if _s0 == 0:
                lk = dict(lk, gaze='away')
                _hoff[0] = 26 * s * (_k * _k * (3 - 2 * _k))
            elif _s0 == 1:
                lk = dict(lk, gaze='away')
                _hoff[0] = 26 * s
            elif _s0 == 2:
                lk = dict(lk, gaze='camera')
                _hoff[0] = 26 * s * (1.0 - _k)          # fast, no easing
            else:
                lk = dict(lk, gaze='camera')
                expr = 'shock'
                # the head overshoots the snap and rings, briefly
                _hoff[0] = -7 * s * math.sin(_k * math.pi * 3.0) * (1 - _k)
        elif pose == 'eyeroll':
            # up, across, down, back. Rolling the eyes without moving the
            # head reads as looking at something on the ceiling.
            _s0, _k = _stage(_p, 0.26, 0.30, 0.24, 0.20)
            _g = ('up', 'right', 'down', 'camera')[_s0]
            lk = dict(lk, gaze=_g)
            _hoff[1] = -8 * s * (1.0 if _s0 in (0, 1) else (1.0 - _k))
            _hoff[0] = 10 * s * (1.0 if _s0 == 1 else 0.0)
            if _s0 == 3:
                expr = 'bored'
        elif pose == 'fakelaugh':
            # Laugh, stop, nothing. The comedy is entirely in how fast the
            # third stage arrives - the laugh has to be big and the blank has
            # to be instant, with no easing between them at all. Easing that
            # cut would be the one thing that kills it.
            _s0, _k = _stage(_p, 0.55, 0.06, 0.39)
            if _s0 == 0:
                expr = 'laugh'
                _bounce = -abs(math.sin(_k * math.pi * 9.0)) * 13 * s
                _hoff[1] = _bounce * 0.7
                _amp *= 1.5
            elif _s0 == 1:
                expr = 'laugh'
            else:
                expr = 'neutral'
                lk = dict(lk, gaze='camera')
                _amp *= 0.10                 # and he stops moving entirely
        else:                                            # jawdrop
            # The body FREEZES. That is the whole effect: everything stops
            # except the one thing that moves, so the motion engine is told
            # to stand down for the duration.
            _s0, _k = _stage(_p, 0.14, 0.18, 0.68)
            _amp *= 0.12
            if _s0 == 0:
                pass
            elif _s0 == 1:
                expr = 'shock'
                _hoff[1] = 5 * s * _k
            else:
                expr = 'shock'
                _hoff[1] = 5 * s - 2 * s * _k
        pose = 'stand'

    # ---- the other half of the conversation -----------------------------
    # Only for somebody who is standing and listening. A pose that is already
    # a performance - a double take, a collapse, a run - is doing something
    # more specific than listening and must not have a nod laid over it.
    if listen is not None and LISTEN[0] and pose not in FACE_ACTS \
            and act is None:
        _lside, _lener = listen
        # The eyes first, because they are the cheap half and the loud half.
        #
        # Only when the script has not already said where this person is
        # looking. `[look] sam camera` is not a default that happens to say
        # 'camera' - it is a director saying this one is addressing the
        # audience, which is the entire grammar of a creator video, and
        # turning that head to face a co-star would break every script on
        # the channel. An unset gaze is the only one that gets inferred.
        if _lside and lk.get('gaze') in (None, '', 'ahead'):
            lk = dict(lk, gaze=('right' if _lside > 0 else 'left'))
        if _lener is not None:
            # The lean. Constant for the beat, so it reads as attention
            # rather than as a move - a head that leans in and back out
            # again is a person losing interest.
            _hoff[0] += LEAN_PX * s * _lside * min(1.0, _lener * 1.4)
            # And the nod, gated on there being something to nod at. The
            # gate is an amplitude, not a switch, so a nod that starts just
            # as the line ends fades out instead of stopping dead.
            _nu, _dbl = _listen_nods(seed, beat_t)
            if _nu > 0.0 and _lener > 0.05:
                _nd = _nod_curve(_nu)
                if _dbl:
                    # Some people nod twice. It is the cheapest way there is
                    # to stop every listener in a video looking like the
                    # same listener, and it costs one line.
                    _nd = max(_nd,
                              _nod_curve(min(1.0, _nu * 2.0 - 0.55)) * 0.72)
                _hoff[1] += NOD_PX * s * _nd * _lener

    sway = (_wt * WEIGHT_PX + _st * SETTLE_PX) * s * _amp
    sway_lag = (_wt_lag * WEIGHT_PX + _st * SETTLE_PX * 0.55) * s * _amp
    # Breath moves the shoulders, and because every arm hangs off `sho` the
    # arms come with them for nothing. The settle dips the shoulders on the
    # way in - weight landing.
    sho -= (_br * BREATH_RISE - _st * SETTLE_PX * 0.42) * s * _amp
    sho += _bounce
    slump = 20 * s if pose in ('slump', 'rub', 'collapse') else 0
    sho += slump

    tube = THEME["limbs"] == "tube"
    cols = char_colours(seed, lk.get("skin"), lk.get("shirt"))
    COL = dict(pants=cols["pants"], shirt=cols["shirt"], skin=cols["skin"],
               shoe=(62, 58, 66))
    # A costume repaints the limbs before anything is drawn. Doing it here
    # rather than in the garment means a monk's ARMS are brown wool too - the
    # alternative is a robe with a stranger's sleeves coming out of it.
    _gb = GARB.get(lk.get("garb") or "")
    if _gb:
        COL["shirt"] = _gb["cloth"]
        COL["pants"] = _gb.get("legs", _gb["cloth"])
        if _gb.get("bare"):
            # A vest means BARE ARMS. Painting them the colour of the vest is
            # the difference between somebody in a singlet and somebody in a
            # long-sleeved top with a bib on - and on this channel the arms
            # are half the reason the shot exists.
            COL["shirt"] = cols["skin"]
        if _gb.get("body") in ("robe", "gown", "shawl"):
            COL["shoe"] = _gb["cloth"]           # a floor-length robe has no
    parts = []                                   # shoes to speak of
    # ---- the pose being left --------------------------------------------
    # Run again, with the drawing switched off, to find out where the body
    # was. Twice the work on the six frames of a change and nothing at all
    # on every other frame, which is the right way round.
    #
    # The arguments go back in exactly as they arrived - `look`, not `lk` -
    # so the old pose does its own face and gaze fixups rather than
    # inheriting the new pose's. Only `pose` is swapped, and `blend` is
    # dropped, which is what stops this recursing further than once.
    _leaving = None
    if (_collect is None and blend is not None and POSE_BLEND[0]
            and blend[0] and blend[0] != pose
            # Negative is the overshoot, so it is `not zero` rather than
            # `more than zero`. Zero is the destination pose exactly, and
            # there is nothing to work out.
            and 1e-4 < abs(float(blend[1])) <= 1.0):
        _bx = []
        # Onto a one-pixel canvas, not onto the frame.
        #
        # `finish_head` is the last thing a pose does but it is not the only
        # thing: a handful of them - the ones holding a cup, wearing a chain,
        # leaning on something - put ink down as they go. Grepping for that
        # once, and promising to keep grepping every time somebody writes a
        # new pose, is not a guarantee, it is a habit. Handing the run a bin
        # to draw into is a guarantee, and it costs one pixel.
        _bin = ImageDraw.Draw(Image.new('RGBA', (1, 1), (0, 0, 0, 0)), 'RGBA')
        try:
            character(_bin, cx, feet, s, blend[0], expr, idx, seed=seed,
                      hair_i=hair_i, beard=beard, hat=hat, look=look,
                      talk=talk, beat_t=beat_t, listen=listen,
                      prev_expr=prev_expr, rim=rim, reaching=reaching,
                      carry=carry, reach=reach, _collect=_bx)
        except Exception:
            _bx = []
        if _bx:
            _leaving = (_bx[0], float(blend[1]))

    def L(pts, w, sd, kind="pants", hand=False):
        pts = list(pts)
        if kind == "shoe":
            # Recorded here rather than at the forty-odd places a foot is
            # drawn. Same trick the held objects use: the pose publishes where
            # a thing ended up and knows nothing about what goes on it.
            FOOT.append(list(pts))
        # Arms carry more of the read than legs do - an arm is the thing a
        # viewer looks at to decide how strong somebody is - so the two get
        # separate multipliers rather than one 'muscle' number.
        w = w * (bd['arm'] if kind == "shirt" else
                 bd['limb'] if kind in ("pants", "skin") else 1.0)
        # And how fat a limb is in this style at all. Build is about one
        # person being stronger than another; this is about a whole look
        # being drawn with noodles rather than with bones. Not on a shoe:
        # a shoe is a shoe whatever the arms are doing, and scaling it with
        # them stood the figure on two boulders.
        if kind in ("shirt", "pants", "skin"):
            w = w * float(THEME.get("limb_scale") or 1.0)
        if tube and hand and len(pts) > 1:
            # a drawn arm leaves the shoulder; only a stick figure can afford to
            # have both arms sprouting from the centre of the chest
            sgn = 1 if pts[1][0] >= pts[0][0] else -1
            pts[0] = (pts[0][0] + sgn * 34 * s * bd['sho'], pts[0][1] - 4 * s)
            # And out, away from the body. A round body swallows an arm that
            # hangs against it - the hand disappears inside the belly and the
            # figure ends in nothing. Pushing the whole arm out is what keeps
            # a mitten showing against the background, which is the only
            # place a hand can be read from.
            _ao = float(THEME.get("arm_out") or 0.0)
            if _ao:
                pts[:] = [(q[0] + sgn * _ao * s, q[1]) for q in pts]
        parts.append(("limb", pts, w, sd, kind, hand))

    def SH(pts, sd, kind="shirt"):
        parts.append(("shape", list(pts), sd, kind))

    def PROP(fn):
        parts.append(("prop", fn))

    # Where the carrying hand ended up. Every pose that wants to hold something
    # writes one number here and knows nothing else about what it is holding -
    # which is the whole reason a phone survives standing, sitting, running and
    # lying on the floor without twenty poses being written for it.
    HAND = [None]
    FOOT = []
    _held_fn = HELD.get(str(lk.get("held") or "").lower())
    _shoe_st = str(lk.get("shoes") or "").lower() or None
    _wrist_st = str(lk.get("wrist") or "").lower() or None
    _neck_st = str(lk.get("neck") or "").lower() or None

    def HOLD(x_, y_, face=1, mag=1.0):
        HAND[0] = (x_, y_, face, mag)

    def flush():
        ow = lw * 0.55                      # how much ink shows around a fill
        # ---- bringing it up ------------------------------------------
        # Done HERE, on the finished geometry, rather than in each of the
        # forty-odd poses. The pose has already said where the carrying hand
        # ended up; this moves that hand and the thing in it, together, from
        # somewhere lower and further back. A pose that never learns the
        # object exists is the same reason a phone survives standing,
        # sitting, running and lying on the floor.
        if reach is not None:
            # A hand on a named point. Everything the interaction board used
            # a second renderer for is this one line - the board knows where
            # the cup's handle is, and now the normal figure can put a hand
            # on it without being redrawn as somebody else.
            _ik_arm(parts, reach, HAND)
            HOLD(reach[0], reach[1])
        _rc0 = _reach(beat_t) if reaching else 0.0
        if _rc0 > 0.002 and HAND[0] is not None:
            _hgx, _hgy = HAND[0][0], HAND[0][1]
            _dx = -REACH_BACK * s * _rc0
            _dy = REACH_DOWN * s * _rc0
            # which hand. The one the pose put the object in, found by being
            # nearest to it - poses do not label their arms and should not
            # have to start.
            _best, _bd = None, None
            for p in parts:
                if p[0] == "limb" and p[5] and len(p[1]) > 1:
                    _q = p[1][-1]
                    _d2 = (_q[0] - _hgx) ** 2 + (_q[1] - _hgy) ** 2
                    if _bd is None or _d2 < _bd:
                        _best, _bd = p, _d2
            if _best is not None:
                _pts = _best[1]
                _pts[-1] = (_pts[-1][0] + _dx, _pts[-1][1] + _dy)
                if len(_pts) > 2:
                    # the elbow follows about half as far, so the arm BENDS
                    # on the way up instead of telescoping
                    _pts[-2] = (_pts[-2][0] + _dx * 0.42,
                                _pts[-2][1] + _dy * 0.42)
            HAND[0] = (_hgx + _dx, _hgy + _dy, HAND[0][2], HAND[0][3])
        if rim:
            # Pass ZERO. The same geometry as pass one, fatter and moved
            # toward the light, so what survives being drawn over is a bright
            # edge down one side - which is what a rim light actually is. It
            # costs one more stroke per limb and only happens in the rooms
            # that need it.
            _rk, _rc = rim
            # Fatness and offset are separate numbers, and BOTH are measured
            # off the limb being lit. Tying them to each other gave a rim as
            # wide as the limb, which is not a rim but the figure inverted;
            # tying them to the pen gave a sliver on a drawn arm and a white
            # stripe down a stick one. An edge light is a fraction of an edge.
            for p in parts:
                if p[0] == "limb":
                    _, pts, w, sd, kind, hand = p
                    _w = (w * 2.0 + ow * 2) if tube else w
                    _ox = RIM_DX * _w * RIM_OFF * _rk
                    _oy = RIM_DY * _w * RIM_OFF * _rk
                    stroke(d, [(q[0] + _ox, q[1] + _oy) for q in pts],
                           _w * (1.0 + RIM_W * _rk), sd, amp=w * 0.22,
                           fill=_rc)
                elif p[0] == "shape":
                    _, pts, sd, kind = p
                    _ox = RIM_DX * lw * 1.5 * _rk
                    _oy = RIM_DY * lw * 1.5 * _rk
                    blob(d, [(q[0] + _ox, q[1] + _oy) for q in pts],
                         _rc, 0, sd)
        _mitt_end = float(THEME.get("stick_hands") or 0.0)
        for p in parts:                     # pass one: the whole silhouette
            if p[0] == "limb":
                _, pts, w, sd, kind, hand = p
                L_w = (w * 2.0 + ow * 2) if tube else w
                stroke(d, pts, L_w, sd, amp=w * 0.22)
                if _mitt_end and not tube and (hand or kind == "shoe"):
                    # A rounded mitten on the end of a black stick limb.
                    # The stroke already rounds its own cap, but a cap is
                    # exactly the width of the limb, and a mitten is wider -
                    # that difference is the whole reason a hand reads as a
                    # hand rather than as the line simply stopping.
                    _hx, _hy = pts[-1]
                    _hr = L_w * _mitt_end * (1.15 if kind == "shoe" else 1.0)
                    d.ellipse([_hx - _hr, _hy - _hr, _hx + _hr, _hy + _hr],
                              fill=INK)
            elif p[0] == "shape":
                _, pts, sd, kind = p
                blob(d, pts, INK, 0, sd)
        if tube:
            # The shade is one trick used twice: fill the shape dark, then
            # fill it again in the light colour moved a little toward the
            # light. What is left showing along the far edge is the shadow.
            # It stays inside the ink because the move is capped at the ink
            # margin, which is the only reason this is safe on 91 poses
            # nobody is going to check by hand.
            _sh = float(THEME.get("shade") or 0.0)
            _mitt = THEME.get("hands") == "mitt"
            _sole = THEME.get("shoes") == "drawn"
            _collar = bool(THEME.get("collar"))
            _dk = ({k: _blend(c, INK, _sh) for k, c in COL.items()}
                   if _sh > 0.002 else COL)
            for p in parts:                 # pass two: colour, inside the ink
                if p[0] == "limb":
                    _, pts, w, sd, kind, hand = p
                    # The ink under this limb is `ow` fatter on each
                    # side than the colour going over it, and the outline is
                    # drawn at the style's weight while `ow` is not - so the
                    # colour can move by about ow*weight before it starts
                    # eating the line. That is the whole budget.
                    _mv = ow * THEME["weight"] * 0.85
                    _ox = min(w * -SHADE_DX, _mv)
                    _oy = min(w * -SHADE_DY, _mv)
                    if _dk is not COL:
                        stroke(d, pts, w * 2.0, sd, amp=w * 0.22,
                               fill=_dk[kind])
                        stroke(d, [(q[0] - _ox, q[1] - _oy) for q in pts],
                               w * 2.0, sd, amp=w * 0.22, fill=COL[kind])
                    else:
                        stroke(d, pts, w * 2.0, sd, amp=w * 0.22,
                               fill=COL[kind])
                    if _sole and kind == "shoe":
                        _shoe_sole(d, pts, w, sd,
                                   _blend(COL["shoe"], INK, 0.45))
                    if hand:
                        if _mitt:
                            _hand_mitt(d, pts, w, sd, COL["skin"],
                                       _dk["skin"], lw * 0.42, cx, _ox, _oy)
                        else:
                            hx_, hy_ = pts[-1]
                            hr = w * 1.75
                            blob(d, wob_ellipse(hx_, hy_, hr, hr, sd + 'hd'),
                                 COL["skin"], lw * 0.42, sd + 'hd')
                elif p[0] == "shape":
                    _, pts, sd, kind = p
                    if _dk is not COL:
                        # A torso has no ink margin to spend - its outline IS
                        # its own polygon - so the light side is shrunk as
                        # well as moved. The band left showing is the shade,
                        # thicker at the bottom, which is where the light is
                        # not.
                        _bx = [q[0] for q in pts]
                        _by = [q[1] for q in pts]
                        _bd = max(lw * 0.85, min(max(_bx) - min(_bx),
                                                 max(_by) - min(_by)) * 0.075)
                        d.polygon(inset(pts, ow), fill=_dk[kind])
                        d.polygon([(q[0] - _bd * 0.55, q[1] - _bd * 0.85)
                                   for q in inset(pts, ow + _bd * 0.60)],
                                  fill=COL[kind])
                    else:
                        d.polygon(inset(pts, ow), fill=COL[kind])
                    if _collar and kind == "shirt":
                        _shirt_collar(d, pts, lw, sd,
                                      _blend(COL[kind], INK, 0.28))
        for p in parts:                     # props sit on top of the person
            if p[0] == "prop":
                p[1]()
        # and the held object last of all, on top of the costume - a phone
        # behind a sleeve is a phone nobody can see
        if _shoe_st in SHOE:
            for _i, _fp in enumerate(FOOT):
                _shoe(d, _fp, _shoe_st, s, lw, f"{seed}sh{_i}", COL["shoe"])
        if _wrist_st:
            # The RIGHT wrist - the furthest one across the frame. Every pose
            # that raises a hand raises that one, which is why `watchshow`
            # needs no special case and neither does anything else.
            _hands = [p[1] for p in parts
                      if p[0] == "limb" and p[5] and len(p[1]) > 1]
            if _hands:
                _watch(d, max(_hands, key=lambda q: q[-1][0]), _wrist_st,
                       s, lw, str(seed) + 'wr')
        if _carry is not None and HAND[0] is None:
            # A pose that never said where its carrying hand went still has
            # to put the object somewhere. At their side is the honest
            # answer - the same fallback held objects already use, applied
            # here too so [carry] works on all 91 poses and not the 22 that
            # happen to publish a hand.
            HOLD(cx + 88 * s, sho + 126 * s)
        if _carry is not None and HAND[0] is not None:
            # A prop riding in the hand. The pose has already published
            # where its carrying hand ended up - that is how held objects
            # have always worked - so a prop only has to be told to follow
            # it, and the script gets to say WHEN somebody is holding
            # something rather than it being true forever.
            _carry[0] = (HAND[0][0], HAND[0][1], s)
        if _held_fn and HAND[0] is not None:
            _hx, _hy, _fc, _mg = HAND[0]
            _held_fn(d, _hx, _hy, s * _mg, lw * _mg, str(seed) + 'held', _fc)

    # Things that go over the FACE. Everything else this function draws is
    # underneath the head, which is right for a body and wrong for a hand over
    # the eyes - the one gesture where the whole joke is that you cannot see
    # them.
    over = []

    def OVER(fn):
        over.append(fn)

    # The three poses that turn away from the camera. Everything else in this
    # function draws a face, and for a fit check the back and the side of an
    # outfit are half of what the video is for.
    # Only `backpose` loses the face. `shoulderpose` is the frame that shows
    # an outfit AND a face at once - somebody turned away with their head
    # round - and drawing that one faceless makes it the same picture twice.
    BACK = pose == 'backpose'

    def finish_head(hx, hy, rr_=None):
        # The head's final position is worked out BEFORE the body is drawn
        # now, because the neck has to know where both ends are and has to
        # go underneath everything - a neck drawn last is a neck over the
        # shirt, which is a scarf.
        hx = hx - sway * HEAD_COUNTER + _hoff[0]
        hy = hy - (_br * BREATH_RISE * 0.5) * s * _amp + _hoff[1]
        if talk > 0.04:
            hy = hy + r * 0.045 * talk
            hx = hx + r * 0.018 * math.sin(idx * 0.9 / fscale()) * talk
        # A neck needs somewhere to be. Every pose puts the head about
        # 0.72 head-radii above the shoulder, so the jaw overlaps the
        # collarbone and there is no gap to draw one in. Rather than edit
        # ninety-one call sites, the style lifts the head.
        #
        # Only when the head is actually ON the shoulders, though. A dozen
        # of those poses lie down, bend over or push the head out to one
        # side, and there the lift does not open a gap - it detaches the
        # head from the body. The pose does not say which kind it is and
        # should not have to; where the head ended up says it.
        _upright = (sho - hy) > r * 0.45 and abs(hx - cx) < r * 0.95
        if _upright:
            hy -= r * float(THEME.get("neck_lift") or 0.0)
        if _upright and tube and THEME.get("neck"):
            _rr = rr_ or r
            # Straight into `parts` rather than through L(): L() moves an
            # arm out to the shoulder and scales it by the build, and a neck
            # is neither an arm nor a thing that gets wider with muscle.
            parts.insert(0, ("limb",
                             [(hx, hy + _rr * 0.34), (cx, sho + 12 * s)],
                             _rr * 0.25, str(seed) + 'nk', "skin", False))
        # ---- the seam between collecting and drawing --------------------
        # Everything above works out WHERE the body is; everything below
        # puts ink on it. So this is the one line in the file where a pose
        # exists as numbers and has not yet been committed to, which makes
        # it the only place a second pose can be asked about.
        if _collect is not None:
            _collect.append((list(parts), hx, hy, rr_ or r,
                             None if HAND[0] is None else tuple(HAND[0]),
                             [list(_f) for _f in FOOT],
                             # what each kind of limb is painted, and the line
                             # weight. A pose is not geometry alone, and an
                             # exporter that had to work these out again would
                             # be a second opinion about our own colours.
                             dict(COL), lw, dict(lk)))
            return
        if _leaving is not None:
            _old, _k = _leaving
            _mixed = _mix_parts(_old[0], parts, _k)
            if _mixed is not None:
                parts[:] = _mixed
                hx += (_old[1] - hx) * _k
                hy += (_old[2] - hy) * _k
                rr_ = (rr_ or r) + (_old[3] - (rr_ or r)) * _k
                # The hand goes with it, so a held object travels with the
                # arm rather than teleporting to the new grip. Only the
                # position: which way the thing faces is a fact about the
                # pose, and halfway between left and right is edge-on.
                if HAND[0] is not None and _old[4] is not None:
                    HAND[0] = (HAND[0][0] + (_old[4][0] - HAND[0][0]) * _k,
                               HAND[0][1] + (_old[4][1] - HAND[0][1]) * _k,
                               HAND[0][2], HAND[0][3])
                # A costume shoe is drawn onto a foot the pose published, so
                # it needs telling too or the boots stay behind the legs.
                if len(_old[5]) == len(FOOT):
                    for _i, _fp in enumerate(FOOT):
                        if len(_old[5][_i]) == len(_fp):
                            FOOT[_i] = _mix_pts(_old[5][_i], _fp, _k)
        flush()
        # The head moves as the voice does. A mouth on a head this size is a
        # handful of pixels in a wide shot - measured at 2.4% of the frame,
        # which is real but easy to miss. The silhouette shifting is visible at
        # any scale, so the talking is carried by BOTH: the mouth for close
        # shots, the head for everything else.
        #
        # Deliberately small. Anything bigger than a few percent of the head
        # radius stops looking like speech and starts looking like a woodpecker.
        # Weight shift, finished. The head goes the OTHER way to the hips,
        # which is how a person stays balanced and is the single detail that
        # turns a sway into a shift of weight.
        if _neck_st and not BACK:
            # under the chin, before the head, so the jaw sits over it
            _chain(d, hx, hy, rr_ or r, _neck_st, lw, str(seed) + 'nk')
        if BACK:
            _backhead(d, hx, hy, rr_ or r, lk, lw, str(seed))
        else:
            # How far the head has travelled since the hair last knew about
            # it. The arms are already told where the torso WAS rather than
            # where it is; this is the same idea for the only other part of
            # this character with any length to it.
            _hl = (sway - sway_lag) * HEAD_COUNTER * HAIR_LAG_PX
            head(d, hx, hy, rr_ or r, expr, idx, seed, look=lk, talk=talk,
                 prev_expr=prev_expr, mix=_mix, rim=rim, hairlag=_hl)
        for fn in over:
            fn(hx, hy, rr_ or r)

    # Lying down and collapsing. These used to be a head and two straight
    # lines, which at tube thickness came out as a head next to a sausage: no
    # arms, no knees, and the body dial ignored entirely. A body on the floor
    # is still a body - it needs a torso, two bent legs and an arm thrown out.
    ln = float(lk["height"])

    def _floor(hx, hy, expr_, drop=0.0):
        gy = feet - 8 * s                      # the ground the body rests on
        shy = gy - 38 * s                      # shoulder height off the floor
        shx = cx - 34 * s                      # shoulder, just right of the head
        hipx = cx + (104 * s) * ln
        hipy = gy - 30 * s + drop * s
        # far leg first, so the near one overlaps it
        for i, (kx, ky, fx, fy) in enumerate([
                (168, 64, 232, 20), (186, 26, 248, 4)]):
            L([(hipx, hipy), (cx + kx * s * ln, gy - ky * s),
               (cx + fx * s * ln, gy - fy * s)], lw, f"{seed}fl{i}",
              "skin" if body == "skirt" else "pants")
            L([(cx + fx * s * ln, gy - fy * s),
               (cx + (fx + 26) * s * ln, gy - (fy - 6) * s)], lw * 0.9,
              f"{seed}ft{i}", "shoe")
        if body == "round":
            SH(wob_ellipse((shx + hipx) / 2, (shy + hipy) / 2 + 6 * s,
                           (hipx - shx) / 2 + 22 * s, 40 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - 6 * s, shy - 26 * s), (hipx - 10 * s, hipy - 24 * s),
                (hipx, hipy + 22 * s), (shx - 2 * s, shy + 24 * s)], seed + 'tor')
        else:
            # a filled slab is not what a stick figure's body is - the sketch
            # style says torso with one line, lying down included
            L([(shx, shy), (hipx, hipy)], lw * 1.15, seed + 'tor', "shirt")
        if body == "skirt":
            # it has to flare past the torso outline, or in a style where
            # everything is one colour the skirt is a shape nobody can see
            SH([(hipx - 30 * s, hipy - 30 * s), (hipx + 30 * s, hipy - 26 * s),
                (hipx + 62 * s, hipy + 34 * s), (hipx - 26 * s, hipy + 32 * s)],
               seed + 'sklie', "shirt")
        # one arm across the body, one flung out along the floor
        if _held_fn:
            # On your back with a phone above your FACE. This is the single
            # most-lived shot on the internet, and the first version put the
            # phone above the middle of the body - which is above the hips,
            # because the head of a lying figure is at the far end. A held
            # object floating over somebody's stomach is not being held.
            L([(shx + 8 * s, shy + 2 * s), (cx - 70 * s, shy - 56 * s),
               (hx + 26 * s, shy - 128 * s)], lw, seed + 'fa1', "shirt", hand=True)
            HOLD(hx + 16 * s, shy - 168 * s, -1)
        else:
            L([(shx + 8 * s, shy + 2 * s), (cx + 44 * s, gy - 14 * s),
               (cx + 96 * s, gy - 2 * s)], lw, seed + 'fa1', "shirt", hand=True)
        L([(shx + 4 * s, shy - 4 * s), (cx - 52 * s, gy - 30 * s),
           (cx - 108 * s, gy - 4 * s)], lw, seed + 'fa2', "shirt", hand=True)
        flush()
        head(d, hx, hy, r * 0.92, expr_, idx, seed, look=lk, talk=talk)

    if pose == 'lie':
        _floor(cx - 118 * s, feet - 54 * s, expr)
        return

    if pose == 'collapse':
        # A one-shot, and the only pose in the engine that ENDS somewhere
        # different from where it starts.
        #
        # The last frame is left exactly as it was, deliberately: HEAD_HEIGHT
        # and HEAD_SIDE both carry constants for `collapse`, so a different
        # resting place would move the camera in every script that already
        # uses the word. What is new is the two thirds of a second before it.
        p = act if act is not None else 1.0
        if p >= 0.62 or act is None:
            _floor(cx - 114 * s, feet - 50 * s, 'shut', drop=6.0)
            return
        # The buckle. Ease OUT, not in - a collapse starts slow, because a
        # body gives way before it falls. Starting fast is what being pushed
        # looks like, which is a different story.
        e = p / 0.62
        e = e * e * (3.0 - 2.0 * e)
        hip = feet - (150 - 112 * e) * s * hgt
        shx = cx - 40 * s * e
        shy = feet - (262 - 178 * e) * s * hgt
        leg = "skin" if body == "skirt" else "pants"
        for sg, k in ((-1, 1), (1, 2)):
            L([(cx, hip),
               (cx + sg * (16 + 54 * e) * s, feet - (74 - 56 * e) * s),
               (cx + sg * (10 + 70 * e) * s, feet - 4 * s)], lw,
              f"{seed}cp{k}", leg)
            L([(cx + sg * (10 + 70 * e) * s, feet - 4 * s),
               (cx + sg * (10 + 70 * e) * s - 34 * s, feet + 2 * s)],
              lw * 0.9, f"{seed}cpf{k}", "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hip + shy) / 2, 62 * s,
                           abs(hip - shy) / 2 + 16 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - SHO_W, shy - 4 * s), (shx + SHO_W, shy - 4 * s),
                (cx + HIP_W, hip - 6 * s), (cx - HIP_W, hip - 6 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (shx, shy)], lw * 1.15, seed + 'tor', "shirt")
        # the arms go out to break the fall, which is what stops the middle
        # of this reading as somebody sitting down
        for sg, k in ((-1, 1), (1, 2)):
            L([(shx, shy + 16 * s),
               (shx + sg * (44 + 30 * e) * s, shy + 58 * s),
               (shx + sg * (52 + 54 * e) * s, feet - (44 - 40 * e) * s)],
              lw, f"{seed}cpa{k}", "shirt", hand=True)
        finish_head(shx + 10 * s * e, shy - r * (0.92 - 0.20 * e))
        return

    if pose in ('sit', 'sitbed'):
        hip = feet
        # a seated shoulder is a bit over half the standing height, not the
        # 112 this used to use - at that number the head outgrew the body, and
        # on a child, whose head is bigger to begin with, it was a balloon
        sho = feet - 132 * s * hgt + slump
        leg = "skin" if body == "skirt" else "pants"
        L([(cx, hip), (cx + 96 * s, hip + 6 * s)], lw, seed + 'th', leg)
        L([(cx + 96 * s, hip + 6 * s), (cx + 104 * s, hip + 112 * s)], lw, seed + 'sh', leg)
        L([(cx + 104 * s, hip + 112 * s), (cx + 148 * s, hip + 116 * s)], lw, seed + 'ft', "shoe")
        # body type has to survive sitting down. It used to be handled only in
        # the standing branch, so a heavy character stood up heavy and sat down
        # thin - which is a strange thing for a body to do.
        if body == "skirt":
            SH([(cx - 32 * s, hip - 30 * s), (cx + 30 * s, hip - 26 * s),
                (cx + 82 * s, hip + 16 * s), (cx + 74 * s, hip + 40 * s),
                (cx - 28 * s, hip + 32 * s)], seed + 'sksit', "shirt")
        if body == "round":
            SH(wob_ellipse(cx + sway * 0.5, (hip + sho) / 2 + 8 * s, 66 * s,
                           (hip - sho) / 2 + 20 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(cx + sway - SHO_W * 1.05, sho - 4 * s), (cx + sway + SHO_W * 1.05, sho - 4 * s),
                (cx + HIP_W * 1.09, hip - 6 * s), (cx - HIP_W * 0.97, hip - 6 * s)], seed + 'tor')
        else:
            L([(cx, hip), (cx + sway, sho)], lw * 1.15, seed + 'tor', "shirt")
        aw = 1.0 if body != "round" else 1.22
        if _held_fn:
            # sitting, forearms up - the lap is where a seated hand rests and
            # also where nothing can be seen
            L([(cx + sway, sho + 16 * s),
               (cx + 56 * s * aw + (sway_lag - sway) * 0.8, sho + 62 * s),
               (cx + 48 * s * aw, sho + 6 * s)], lw, seed + 'a1', "shirt", hand=True)
            HOLD(cx + 54 * s * aw, sho - 16 * s)
        else:
            L([(cx + sway, sho + 16 * s),
               (cx + 70 * s * aw + (sway_lag - sway) * 1.0, sho + 64 * s)], lw, seed + 'a1',
              "shirt", hand=True)
        L([(cx + sway, sho + 16 * s),
           (cx - 62 * s * aw + (sway_lag - sway) * 1.0, sho + 70 * s)], lw, seed + 'a2',
          "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx + sway * 0.5, sho, hip,
                                    feet, s, lw, str(seed) + 'g', sit=True))
        finish_head(cx + sway, sho - r * 0.94)
        return

    # ---- the gym poses -----------------------------------------------------
    # Five of these move the legs and so are branches of their own. The three
    # horizontal ones matter more than they look: a training video spends half
    # its time on the floor, and a figure that can only ever be upright has to
    # cut away every time somebody does a press-up.
    if pose in ('plank', 'pushup'):
        # Face down, body a straight line from heels to head. The STRAIGHT
        # LINE is the whole pose - a plank with a sagging back is a different
        # exercise and a joke about one.
        # The figure has to be LONG. At the first set of numbers the head was
        # half the length of the whole body and it read as a head with a stick
        # coming out of it - a person lying down is about five heads long, and
        # anything shorter is a cartoon of a tadpole.
        # A real plank is nearly flat, and drawn to scale in a style with a
        # head this size it comes out as a face with a wire through it. So the
        # body is lifted far higher off the floor than it would really be -
        # enough that the arms are limbs rather than a gap. Correct proportion
        # loses to a picture you can read, every time.
        gy = feet - 6 * s
        up = 205 * s if pose == 'pushup' else 165 * s
        if act is not None:
            if pose == 'pushup':
                # Down on the way in, up on the way out. Slow at the bottom,
                # which is where a press-up actually hurts.
                up *= 0.72 + 0.28 * math.cos(act * 2.0 * math.pi)
            else:
                # A plank HOLDS. Animating it like a press-up would be a man
                # doing press-ups, which is the other pose. What a plank does
                # is shake: a slow sag with a tremor riding on it, and the
                # tremor is the whole difference between holding a position
                # and being a photograph of one.
                up *= (0.985 - 0.025 * act
                       + 0.006 * math.sin(act * 2.0 * math.pi * 11.0))
        hx = cx - 210 * s * ln
        shy = gy - up
        hipx, hipy = cx + 60 * s * ln, gy - up * 0.90
        ftx = cx + 250 * s * ln
        leg = "skin" if body == "skirt" else "pants"
        L([(hipx, hipy), (ftx, gy - 14 * s)], lw, seed + 'pl1', leg)
        L([(ftx, gy - 14 * s), (ftx + 42 * s, gy + 2 * s)], lw * 0.9,
          seed + 'plf', "shoe")
        L([(hipx, hipy + 10 * s), (ftx - 22 * s, gy - 8 * s)], lw,
          seed + 'pl2', leg)
        if body == "round":
            SH(wob_ellipse((hx + hipx) / 2 + 30 * s, (shy + hipy) / 2 + 14 * s,
                           (hipx - hx) / 2, 34 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(hx + 42 * s, shy - 26 * s), (hipx, hipy - 28 * s),
                (hipx, hipy + 24 * s), (hx + 46 * s, shy + 26 * s)],
               seed + 'tor')
        else:
            L([(hx + 46 * s, shy), (hipx, hipy)], lw * 1.20, seed + 'tor',
              "shirt")
        # the arms straight down to the floor - on the hands, or on the elbows
        for sg, k in ((-1, 1), (1, 2)):
            if pose == 'pushup':
                L([(hx + 74 * s, shy + 8 * s),
                   (hx + 62 * s + sg * 10 * s, gy - 4 * s)], lw,
                  f"{seed}pa{k}", "shirt", hand=True)
            else:
                L([(hx + 74 * s, shy + 8 * s), (hx + 52 * s, gy - 30 * s),
                   (hx + 4 * s, gy - 4 * s)], lw, f"{seed}pa{k}", "shirt",
                  hand=True)
        flush()
        head(d, hx, shy - r * 0.28, r * 0.84, expr, idx, seed, look=lk,
             talk=talk)
        return

    if pose == 'squat':
        # Deep. A shallow squat and a stand are the same drawing, so this one
        # goes all the way down: thighs past parallel, knees out over the toes.
        # Down and up. The knees travel out as the hip drops, because a
        # squat where the knees stay put is a man sitting on nothing.
        _dep = 0.5 - 0.5 * math.cos(act * 2.0 * math.pi) if act is not None \
            else 1.0
        hip = feet - (96 + 74 * (1.0 - _dep)) * s * hgt
        sho = feet - (214 + 74 * (1.0 - _dep)) * s * hgt + slump
        leg = "skin" if body == "skirt" else "pants"
        for sg, k in ((-1, 1), (1, 2)):
            L([(cx + sg * 14 * s, hip),
               (cx + sg * (56 + 36 * _dep) * s, hip + 10 * s),
               (cx + sg * 66 * s, feet)], lw, f"{seed}sq{k}", leg)
            L([(cx + sg * 66 * s, feet),
               (cx + sg * 104 * s, feet + 2 * s)], lw * 0.9, f"{seed}sf{k}",
              "shoe")
        if body == "round":
            SH(wob_ellipse(cx, (hip + sho) / 2 + 8 * s, 68 * s,
                           (hip - sho) / 2 + 18 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(cx - SHO_W, sho - 4 * s), (cx + SHO_W, sho - 4 * s),
                (cx + HIP_W, hip - 6 * s), (cx - HIP_W, hip - 6 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (cx, sho)], lw * 1.15, seed + 'tor', "shirt")
        for sg, k in ((-1, 1), (1, 2)):        # hands up on the bar
            L([(cx, sho + 14 * s), (cx + sg * 78 * s, sho + 6 * s),
               (cx + sg * 96 * s, sho - 22 * s)], lw, f"{seed}sa{k}",
              "shirt", hand=True)
        PROP(lambda: _bar(d, cx, sho - 26 * s, s, lw, str(seed) + 'sb'))
        finish_head(cx, sho - r * 0.92)
        return

    if pose == 'deadlift':
        # Hinged at the hip, back flat, bar at the shins. The flat back is the
        # point of the drawing and the reason it is not the same as a squat.
        #
        # Animated, the thing that matters is that the BAR moves. A lift where
        # the body straightens and the weight stays on the floor is a man
        # standing up next to a barbell.
        _dl = (0.5 - 0.5 * math.cos(act * 2.0 * math.pi)) if act is not None \
            else 0.0
        hip = feet - (128 + 30 * _dl) * s * hgt
        shx, shy = cx + (74 - 64 * _dl) * s, hip - (46 + 72 * _dl) * s
        leg = "skin" if body == "skirt" else "pants"
        for sg, k in ((-1, 1), (1, 2)):
            L([(cx, hip), (cx + sg * 34 * s - 18 * s, feet - 66 * s * hgt),
               (cx + sg * 30 * s - 24 * s, feet)], lw, f"{seed}dl{k}", leg)
            L([(cx + sg * 30 * s - 24 * s, feet),
               (cx + sg * 30 * s - 62 * s, feet + 2 * s)], lw * 0.9,
              f"{seed}df{k}", "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hip + shy) / 2, 62 * s, 40 * s,
                           seed + 'belly', 0.03), seed + 'belly')
        elif tube:
            SH([(cx - 20 * s, hip - 24 * s), (shx - 4 * s, shy - 32 * s),
                (shx + 22 * s, shy + 10 * s), (cx + 22 * s, hip + 18 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (shx, shy)], lw * 1.15, seed + 'tor', "shirt")
        # The arms never bend on a deadlift - they are rope. So the bar
        # height IS the hand height, and both come up with the hips.
        _bary = feet - (56 + 126 * _dl) * s
        for sg, k in ((-1, 1), (1, 2)):
            L([(shx, shy + 12 * s), (shx + sg * 6 * s, _bary)], lw,
              f"{seed}da{k}", "shirt", hand=True)
        PROP(lambda: _bar(d, shx, _bary + 6 * s, s, lw, str(seed) + 'db'))
        finish_head(shx + 34 * s, shy - r * 0.56, r * 0.94)
        return

    if pose == 'run':
        # Four things make this a run rather than a fast walk, and the speed
        # it is played at is not one of them:
        #
        #   FLIGHT   moments with both feet off the ground - see _lift_run
        #   LEAN     the shoulders well ahead of the hips. A vertical runner
        #            is jogging on the spot
        #   KNEE     the swing leg folds and comes UP, it does not reach out.
        #            Reaching out in front is what a walk does
        #   ARMS     bent and driving, not swinging straight
        ph1, ph2 = act, (act + 0.5) % 1.0
        # Highest when the legs pass each other, which is exactly when neither
        # foot is down. The old version peaked on the footfalls - backwards.
        air = min(_lift_run(ph1), _lift_run(ph2))
        hip = feet - 158 * s * hgt - air * 26 * s
        # lean: the shoulders lead the hips by most of a head
        shx, shy = cx + 30 * s, feet - 262 * s * hgt - air * 26 * s
        leg = "skin" if body == "skirt" else "pants"
        for k, ph in ((1, ph1), (2, ph2)):
            kn, ft = _leg_stride(cx, hip, feet, s, ph, 104 * s, 96 * s,
                                 _lift_run)
            # The swing knee drives forward and up rather than the foot
            # reaching. The foot trails under it, which is why a runner's
            # shin is nearly vertical at the top of the stride.
            sw = max(0.0, _swing(ph))
            kn = (kn[0] + 30 * s * sw, kn[1] - 40 * s * sw)
            ft = (ft[0] - 8 * s * sw, ft[1])
            L([(cx, hip), kn, ft], lw, seed + 'rl%d' % k, leg)
            L([ft, (ft[0] + 34 * s, ft[1] + 8 * s - 16 * s * sw)], lw * 0.9,
              seed + 'rf%d' % k, "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hip + shy) / 2, 60 * s,
                           (hip - shy) / 2 + 16 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - SHO_W, shy - 4 * s), (shx + SHO_W, shy - 4 * s),
                (cx + HIP_W, hip - 8 * s), (cx - HIP_W, hip - 8 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (shx, shy)], lw * 1.15, seed + 'tor', "shirt")
        # Arms opposite the legs, always. Same-side arm and leg swinging
        # together is what a toy soldier does, and an audience spots it long
        # before it can say why.
        # Bent at the elbow and driving front to back. A straight arm
        # swinging from the shoulder is a walk; a runner's forearm barely
        # changes angle, the whole bent unit pumps.
        for k, ph in ((1, ph2), (2, ph1)):
            sw = _swing(ph)
            # Hung low and swung wide. On this character the head is most of
            # the silhouette, so an arm tucked up near the shoulder is drawn
            # under the chin and disappears - both of them landed on the same
            # three pixels and read as one stick. The elbow has to get clear
            # of the head before any of this is visible at all.
            # LONG, and swinging like a pendulum. A textbook runner's arm is
            # bent at ninety degrees, and on this character that arm is forty
            # pixels of line tucked under a head twice its size - it vanished
            # every way it was drawn. The head is most of this silhouette, so
            # the arm has to leave the body to be an arm at all. Same lesson
            # as the hands over the face: at this scale a shape drawn inside
            # the outline is not read as a separate thing.
            ox, oy = shx - 6 * s, shy + 18 * s
            elx, ely = ox + sw * 44 * s, oy + 54 * s
            L([(ox, oy), (elx, ely),
               (elx + sw * 46 * s, ely + (26 - 18 * abs(sw)) * s)],
              lw, seed + 'ra%d' % k, "shirt", hand=True)
        # and the head goes out over the lead foot, not up over the hips
        finish_head(shx + 14 * s, shy - r * 0.88)
        return

    # ---- the medieval poses ------------------------------------------------
    # Three of these change what the LEGS do, which is why they are branches of
    # their own rather than arm variations. Kneeling and bowing are the two
    # postures the period runs on - most of what happens in a hall, a church or
    # a court is somebody putting themselves lower than somebody else - and a
    # body that only ever stands upright cannot say any of it.
    if pose == 'kneel':
        # On one knee. The reading depends on two right angles: the back thigh
        # dropping to a knee that touches the floor with the shin flat behind
        # it, and the front thigh HORIZONTAL with the shin straight down. Get
        # either of them wrong and the whole thing comes out as a lunge, which
        # is what the first version of this did.
        hip = feet - 96 * s * hgt
        sho = feet - 210 * s * hgt + slump
        leg = "skin" if body == "skirt" else "pants"
        # BOTH knees down, sitting back on the heels. A one-knee kneel is the
        # more heroic pose and it is the wrong one here: at this scale a
        # raised knee and a planted foot read as a lunge, every time. Two
        # knees on the floor with the shins folded back under is unmistakable
        # from any distance, which is the only test that matters.
        for k, (dx, dy) in enumerate(((6, 0), (-10, -10))):
            kx, ky = cx + (44 + dx) * s, feet - (6 - dy) * s
            L([(cx + dx * s, hip), (kx, ky)], lw, f"{seed}kt{k}", leg)
            L([(kx, ky), (cx + (dx - 70) * s, feet - 2 * s)], lw,
              f"{seed}ks{k}", leg)
            L([(cx + (dx - 70) * s, feet - 2 * s),
               (cx + (dx - 96) * s, feet - 26 * s)], lw * 0.9,
              f"{seed}kf{k}", "shoe")
        if body == "round":
            SH(wob_ellipse(cx, (hip + sho) / 2 + 8 * s, 70 * s,
                           (hip - sho) / 2 + 18 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(cx - 44 * s, sho - 4 * s), (cx + 44 * s, sho - 4 * s),
                (cx + 33 * s, hip - 6 * s), (cx - 33 * s, hip - 6 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (cx, sho)], lw * 1.15, seed + 'tor', "shirt")
        # head bowed, hands on the raised knee - the shape of somebody being
        # sentenced, knighted, or asking for something
        L([(cx, sho + 16 * s), (cx + 54 * s, sho + 66 * s),
           (cx + 46 * s, hip - 6 * s)], lw, seed + 'ka1', "shirt", hand=True)
        L([(cx, sho + 16 * s), (cx - 50 * s, sho + 70 * s),
           (cx - 32 * s, hip - 4 * s)], lw, seed + 'ka2', "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx, sho, hip,
                                    feet - 30 * s, s, lw, str(seed) + 'g'))
        finish_head(cx + 10 * s, sho - r * 0.90)
        return

    if pose == 'bow':
        # bent at the waist. The head goes FORWARD as well as down - a figure
        # that only drops its head is nodding, not bowing.
        hipy = feet - 150 * s * hgt
        shx, shy = cx + 66 * s, hipy - 62 * s
        leg = "skin" if body == "skirt" else "pants"
        for sg, k in ((-1, 1), (1, 2)):
            L([(cx, hipy), (cx + sg * 26 * s, feet - 74 * s * hgt),
               (cx + sg * 34 * s, feet)], lw, f"{seed}bl{k}", leg)
            L([(cx + sg * 34 * s, feet), (cx + sg * 34 * s - 34 * s, feet + 2 * s)],
              lw * 0.9, f"{seed}bf{k}", "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hipy + shy) / 2, 66 * s, 42 * s,
                           seed + 'belly', 0.03), seed + 'belly')
        elif tube:
            SH([(cx - 24 * s, hipy - 26 * s), (shx - 6 * s, shy - 40 * s),
                (shx + 26 * s, shy + 8 * s), (cx + 24 * s, hipy + 20 * s)],
               seed + 'tor')
        else:
            L([(cx, hipy), (shx, shy)], lw * 1.15, seed + 'tor', "shirt")
        # one arm sweeping across the body, one held out behind
        L([(shx, shy + 14 * s), (shx + 14 * s, shy + 74 * s),
           (shx - 30 * s, shy + 104 * s)], lw, seed + 'ba1', "shirt", hand=True)
        L([(shx - 12 * s, shy + 6 * s), (cx - 26 * s, hipy - 52 * s),
           (cx - 74 * s, hipy - 96 * s)], lw, seed + 'ba2', "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx + 26 * s, shy + 8 * s,
                                    hipy, feet, s, lw, str(seed) + 'g'))
        finish_head(shx + 22 * s, shy - r * 0.62, r * 0.94)
        return

    if pose == 'ride':
        _horse(d, cx, feet, s, lw, str(seed) + 'h')
        hip = feet - 208 * s
        sho = hip - 112 * s * hgt + slump
        leg = "skin" if body == "skirt" else "pants"
        L([(cx + 6 * s, hip), (cx + 62 * s, hip + 34 * s)], lw, seed + 'rl1',
          leg)
        L([(cx + 62 * s, hip + 34 * s), (cx + 52 * s, hip + 110 * s)], lw,
          seed + 'rl2', leg)
        L([(cx + 52 * s, hip + 110 * s), (cx + 92 * s, hip + 114 * s)],
          lw * 0.9, seed + 'rf', "shoe")
        if body == "round":
            SH(wob_ellipse(cx, (hip + sho) / 2, 66 * s, (hip - sho) / 2 + 16 * s,
                           seed + 'belly', 0.03), seed + 'belly')
        elif tube:
            SH([(cx - 42 * s, sho - 4 * s), (cx + 42 * s, sho - 4 * s),
                (cx + 32 * s, hip), (cx - 32 * s, hip)], seed + 'tor')
        else:
            L([(cx, hip), (cx, sho)], lw * 1.15, seed + 'tor', "shirt")
        # both hands forward on the reins
        for sg, k in ((-1, 1), (1, 2)):
            L([(cx, sho + 16 * s), (cx + 52 * s, sho + 52 * s),
               (cx + 92 * s, sho + (40 + sg * 14) * s)], lw, f"{seed}ra{k}",
              "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx, sho, hip,
                                    hip + 120 * s, s, lw, str(seed) + 'g',
                                    sit=True))
        finish_head(cx, sho - r * 0.94)
        return

    # ---- the fit check ------------------------------------------------------
    # Front, side, back, shoes, watch. A male fashion creator's whole output is
    # those five shots in some order, and until now the engine could draw one
    # of them. Three of the five change the LEGS, which is why they are
    # branches rather than arm variations.
    if pose in ('turntoside', 'sidepose'):
        # In profile. The read is that the SILHOUETTE narrows - shoulders and
        # hips collapse to almost nothing and both arms end up on one side of
        # the body. A figure that turns only its head is a figure looking at
        # something.
        hip = feet - 150 * s * hgt
        sho = feet - 262 * s * hgt + slump
        leg = "skin" if body == "skirt" else "pants"
        L([(cx, hip), (cx + 12 * s, feet - 76 * s * hgt), (cx + 6 * s, feet)],
          lw, seed + 'tl1', leg)
        L([(cx + 6 * s, feet), (cx + 58 * s, feet + 2 * s)], lw, seed + 'tf1', "shoe")
        L([(cx, hip), (cx - 16 * s, feet - 74 * s * hgt), (cx - 26 * s, feet)],
          lw, seed + 'tl2', leg)
        L([(cx - 26 * s, feet), (cx + 22 * s, feet + 2 * s)], lw, seed + 'tf2', "shoe")
        if body == "round":
            SH(wob_ellipse(cx, (hip + sho) / 2 + 8 * s, 52 * s,
                           (hip - sho) / 2 + 18 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            _n = SHO_W * 0.46
            SH([(cx - _n, sho - 6 * s), (cx + _n, sho - 6 * s),
                (cx + HIP_W * 0.50, hip - 12 * s), (cx - HIP_W * 0.50, hip - 12 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (cx, sho)], lw * 1.15, seed + 'tor', "shirt")
        # both arms on the near side, one slightly behind the other
        for k, off in ((1, 8), (2, -10)):
            L([(cx + off * s, sho + 16 * s), (cx + (26 + off) * s, sho + 70 * s),
               (cx + (18 + off) * s, sho + 130 * s)], lw, f"{seed}ta{k}",
              "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx, sho, hip, feet, s, lw,
                                    str(seed) + 'g'))
        finish_head(cx + 14 * s, sho - r * 0.94)
        return

    if pose in ('backpose', 'shoulderpose'):
        # From behind. The head is drawn without a face - see _backhead - and
        # on `shoulderpose` it is turned back over the shoulder, which is the
        # one frame that shows an outfit and a face at the same time.
        hip = feet - 150 * s * hgt
        sho = feet - 262 * s * hgt + slump
        leg = "skin" if body == "skirt" else "pants"
        for sgn in (-1, 1):
            L([(cx, hip), (cx + sgn * 40 * s, feet - 76 * s * hgt),
               (cx + sgn * 52 * s, feet)], lw, f"{seed}kl{sgn}", leg)
            L([(cx + sgn * 52 * s, feet), (cx + sgn * 78 * s, feet + 2 * s)],
              lw, f"{seed}kf{sgn}", "shoe")
        if body == "round":
            SH(wob_ellipse(cx, (hip + sho) / 2 + 10 * s, 78 * s,
                           (hip - sho) / 2 + 20 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(cx - SHO_W * 1.04, sho - 6 * s), (cx + SHO_W * 1.04, sho - 6 * s),
                (cx + HIP_W, hip - 12 * s), (cx - HIP_W, hip - 12 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (cx, sho)], lw * 1.15, seed + 'tor', "shirt")
        for sgn in (-1, 1):
            L([(cx, sho + 14 * s), (cx + sgn * 72 * s, sho + 58 * s),
               (cx + sgn * 82 * s, sho + 126 * s)], lw, f"{seed}ka{sgn}",
              "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx, sho, hip, feet, s, lw,
                                    str(seed) + 'g'))
        finish_head(cx + (52 * s if pose == 'shoulderpose' else 0),
                    sho - r * 0.94)
        return

    if pose == 'leanwall':
        # Leaning on something off to one side, ankles crossed. The crossed
        # ankles do most of the work: nobody stands like that unless they are
        # resting on something, so the wall does not have to be drawn.
        hip = feet - 148 * s * hgt
        sho = feet - 258 * s * hgt + slump
        shx = cx + 34 * s
        leg = "skin" if body == "skirt" else "pants"
        L([(cx, hip), (cx - 40 * s, feet - 60 * s * hgt), (cx - 62 * s, feet)],
          lw, seed + 'wl1', leg)
        L([(cx - 62 * s, feet), (cx - 100 * s, feet + 2 * s)], lw, seed + 'wf1', "shoe")
        L([(cx, hip), (cx - 20 * s, feet - 60 * s * hgt), (cx - 34 * s, feet)],
          lw, seed + 'wl2', leg)
        L([(cx - 34 * s, feet), (cx - 84 * s, feet - 12 * s)], lw, seed + 'wf2', "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hip + sho) / 2 + 8 * s, 74 * s,
                           (hip - sho) / 2 + 18 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - SHO_W, sho - 6 * s), (shx + SHO_W, sho - 6 * s),
                (cx + HIP_W, hip - 12 * s), (cx - HIP_W, hip - 12 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (shx, sho)], lw * 1.15, seed + 'tor', "shirt")
        # the shoulder that is against the wall, and one hand in a pocket
        L([(shx, sho + 16 * s), (shx + 54 * s, sho + 30 * s),
           (shx + 46 * s, sho + 96 * s)], lw, seed + 'wa1', "shirt", hand=True)
        L([(shx, sho + 16 * s), (shx - 58 * s, sho + 62 * s),
           (shx - 22 * s, sho + 104 * s)], lw, seed + 'wa2', "shirt")
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], shx, sho, hip, feet, s, lw,
                                    str(seed) + 'g'))
        finish_head(shx + 8 * s, sho - r * 0.94)
        return

    if pose in ('sitforward', 'manspread'):
        # Seated. `sitforward` is elbows on knees, leaning in - the one you use
        # when somebody is talking to camera about something. `manspread` is the
        # opposite: back, open, taking up the whole bench.
        wide = pose == 'manspread'
        hip = feet
        sho = feet - (126 if wide else 140) * s * hgt + slump
        leg = "skin" if body == "skirt" else "pants"
        for sgn in (-1, 1):
            kx = cx + sgn * (74 if wide else 34) * s + 40 * s
            L([(cx, hip), (kx, hip + 8 * s)], lw, f"{seed}ml{sgn}", leg)
            L([(kx, hip + 8 * s), (kx + sgn * 18 * s, hip + 112 * s)], lw,
              f"{seed}ms{sgn}", leg)
            L([(kx + sgn * 18 * s, hip + 112 * s),
               (kx + sgn * 18 * s + 40 * s, hip + 116 * s)], lw * 0.9,
              f"{seed}mf{sgn}", "shoe")
        if body == "round":
            SH(wob_ellipse(cx + sway * 0.5, (hip + sho) / 2 + 8 * s, 66 * s,
                           (hip - sho) / 2 + 20 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(cx + sway - SHO_W * 1.05, sho - 4 * s),
                (cx + sway + SHO_W * 1.05, sho - 4 * s),
                (cx + HIP_W * 1.09, hip - 6 * s), (cx - HIP_W * 0.97, hip - 6 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (cx + sway, sho)], lw * 1.15, seed + 'tor', "shirt")
        if wide:
            for sgn in (-1, 1):
                L([(cx + sway, sho + 16 * s), (cx + sgn * 86 * s, sho + 40 * s),
                   (cx + sgn * 96 * s, sho + 96 * s)], lw, f"{seed}ma{sgn}",
                  "shirt", hand=True)
            HOLD(cx + 108 * s, sho + 78 * s)
        else:
            for sgn in (-1, 1):
                L([(cx + sway, sho + 16 * s), (cx + sgn * 56 * s, sho + 62 * s),
                   (cx + 54 * s + sgn * 22 * s, sho + 92 * s)], lw,
                  f"{seed}ma{sgn}", "shirt", hand=True)
            HOLD(cx + 66 * s, sho + 68 * s)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx + sway * 0.5, sho, hip,
                                    feet, s, lw, str(seed) + 'g', sit=True))
        finish_head(cx + sway + (10 * s if not wide else 0), sho - r * 0.94)
        return

    if pose in ('shoeflex', 'checkshoes'):
        # One foot forward, up on the heel, and the head down looking at it.
        # The whole shot is the shoe, so the foot has to be the thing furthest
        # from the body and nothing may overlap it.
        hip = feet - 146 * s * hgt
        shx, shy = cx - 24 * s, feet - 250 * s * hgt
        leg = "skin" if body == "skirt" else "pants"
        L([(cx, hip), (cx - 44 * s, feet - 74 * s * hgt), (cx - 56 * s, feet)],
          lw, seed + 'xl1', leg)
        L([(cx - 56 * s, feet), (cx - 96 * s, feet + 2 * s)], lw, seed + 'xf1', "shoe")
        # the front one, heel down, toe up
        L([(cx, hip), (cx + 74 * s, feet - 46 * s * hgt), (cx + 118 * s, feet - 4 * s)],
          lw, seed + 'xl2', leg)
        L([(cx + 118 * s, feet - 4 * s), (cx + 168 * s, feet - 26 * s)], lw,
          seed + 'xf2', "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hip + shy) / 2 + 6 * s, 72 * s,
                           (hip - shy) / 2 + 18 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - SHO_W, shy - 4 * s), (shx + SHO_W, shy - 4 * s),
                (cx + HIP_W, hip - 12 * s), (cx - HIP_W, hip - 12 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (shx, shy)], lw * 1.15, seed + 'tor', "shirt")
        L([(shx, shy + 16 * s), (shx + 66 * s, shy + 54 * s),
           (shx + 96 * s, shy + 104 * s)], lw, seed + 'xa1', "shirt", hand=True)
        L([(shx, shy + 16 * s), (shx - 66 * s, shy + 58 * s),
           (shx - 78 * s, shy + 124 * s)], lw, seed + 'xa2', "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], shx, shy, hip, feet, s, lw,
                                    str(seed) + 'g'))
        finish_head(shx + 4 * s, shy - r * 0.86)
        return

    # ---- the creator poses that move the LEGS --------------------------------
    # Five of them, and they earn their branches: a video whose whole subject is
    # a person being a person in a room lives or dies on whether you can tell
    # panicking from sneaking from hunting for something with the sound off.
    # Everything else in this pack is an arm change, which is the point.
    if pose == 'rush':
        # Running, but not the gym run. That one is athletic - level, efficient,
        # arms driving. This one is somebody who is LATE: the lean is further
        # forward than any runner would allow, both arms are up and behind, and
        # the speed lines do the rest. Read side by side they are two different
        # states of mind, which is the only reason to have both.
        hip = feet - 152 * s * hgt
        shx, shy = cx + 52 * s, feet - 258 * s * hgt
        leg = "skin" if body == "skirt" else "pants"
        # Same stride as the run, wound tighter and with no flight phase -
        # somebody late is not running well, they are scurrying.
        for k, ph in ((1, act), (2, (act + 0.5) % 1.0)):
            kn, ft = _leg_stride(cx, hip, feet, s, ph, 128 * s, 62 * s)
            L([(cx, hip), kn, ft], lw, seed + 'ul%d' % k, leg)
            L([ft, (ft[0] + 40 * s, ft[1] + 6 * s)], lw * 0.9,
              seed + 'uf%d' % k, "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hip + shy) / 2, 60 * s,
                           (hip - shy) / 2 + 16 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - SHO_W, shy - 4 * s), (shx + SHO_W, shy - 4 * s),
                (cx + HIP_W, hip - 8 * s), (cx - HIP_W, hip - 8 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (shx, shy)], lw * 1.15, seed + 'tor', "shirt")
        # both arms thrown back and up - the flail
        L([(shx, shy + 16 * s), (shx - 46 * s, shy - 6 * s),
           (shx - 96 * s, shy - 48 * s)], lw, seed + 'ua1', "shirt", hand=True)
        L([(shx, shy + 16 * s), (shx + 52 * s, shy + 26 * s),
           (shx + 96 * s, shy - 18 * s)], lw, seed + 'ua2', "shirt", hand=True)
        HOLD(shx + 108 * s, shy - 40 * s)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], (cx + shx) / 2, shy, hip,
                                    feet, s, lw, str(seed) + 'g'))
        # the speed lines. Behind the figure, going the other way
        def _speed():
            for k in range(4):
                yy = shy + 30 * s + k * 42 * s
                stroke(d, [(cx - 130 * s - k * 14 * s, yy),
                           (cx - 216 * s - k * 26 * s, yy - 6 * s)],
                       lw * 0.55, f"{seed}sp{k}")
        PROP(_speed)
        finish_head(shx + 30 * s, shy - r * 0.90)
        return

    if pose == 'sneak':
        # Low, long and forward. The read is the CROUCH plus the heels off the
        # floor: an upright figure leaning is somebody looking at something,
        # and a crouched one on its toes is somebody who does not want to be
        # heard. Both feet are pointing the same way for the same reason.
        hip = feet - 120 * s * hgt
        shx, shy = cx + 54 * s, feet - 222 * s * hgt
        leg = "skin" if body == "skirt" else "pants"
        # Both knees bent and BOTH heels off the floor. The first version put
        # the feet in front of the knees and it read as somebody falling over
        # forwards - a crouch needs the knee ahead of the ankle, not behind it,
        # and the toe-down foot is what turns a squat into a tiptoe.
        # One foot creeps forward, then the other. Slow, and the body barely
        # rises - a sneak that bobs is a man skipping quietly.
        _cr = math.sin(act * 2.0 * math.pi) if act is not None else 0.0
        hip -= abs(_cr) * 5 * s
        for k, (kx, fx) in enumerate(((92, 62), (16, -22))):
            _o = _cr * (26 if k == 0 else -26) * s
            _up = max(0.0, _cr * (1 if k == 0 else -1)) * 16 * s
            L([(cx, hip), (cx + kx * s + _o * 0.5, feet - 62 * s),
               (cx + fx * s + _o, feet - 8 * s - _up)],
              lw, f"{seed}nl{k}", leg)
            L([(cx + fx * s + _o, feet - 8 * s - _up),
               (cx + (fx + 44) * s + _o, feet + 2 * s - _up)],
              lw * 0.9, f"{seed}nf{k}", "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hip + shy) / 2, 62 * s,
                           (hip - shy) / 2 + 16 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - SHO_W * 0.94, shy - 6 * s), (shx + SHO_W * 0.94, shy + 6 * s),
                (cx + HIP_W, hip - 6 * s), (cx - HIP_W, hip - 14 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (shx, shy)], lw * 1.15, seed + 'tor', "shirt")
        # elbows high, hands out in front - the cartoon tiptoe
        for sg, k in ((1, 1), (-1, 2)):
            L([(shx, shy + 18 * s), (shx + 30 * s, shy - 16 * s),
               (shx + (86 + sg * 18) * s, shy + (14 + sg * 18) * s)], lw,
              f"{seed}na{k}", "shirt", hand=True)
        HOLD(shx + 108 * s, shy + 34 * s)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], (cx + shx) / 2, shy, hip,
                                    feet, s, lw, str(seed) + 'g'))
        finish_head(shx + 40 * s, shy - r * 0.84)
        return

    if pose == 'wade':
        # Shin deep and pushing. Three things make it read as water rather
        # than as a short person: the legs stop at a flat line instead of at
        # feet, the whole body leans into the step, and the arms come out for
        # balance the way they do on a stony bottom.
        #
        # The waterline is drawn HERE rather than by the place, because the
        # place is a bitmap painted before anybody was standing in it and has
        # no idea where this person's shins are.
        _wl = feet - 46 * s * hgt            # where the surface cuts the legs
        hipy = feet - 150 * s * hgt
        _ln = 8 * s                          # the forward lean
        leg = "skin" if body == "skirt" else "pants"
        for sg, k in ((-1, 1), (1, 2)):
            # Front leg reaching, back leg trailing - a stride, stopped at
            # the surface. `act` walks it if the pose is given a cycle.
            _ph = math.sin((act or 0.0) * 2.0 * math.pi) * (1 if sg > 0 else -1)
            L([(cx, hipy), (cx + sg * 26 * s + _ph * 14 * s,
                            (hipy + _wl) / 2.0),
               (cx + sg * 34 * s + _ph * 22 * s, _wl + 6 * s)],
              lw, f"{seed}wl{k}", leg)
        if tube:
            SH([(cx - 26 * s, hipy + 14 * s), (cx + _ln - 24 * s, sho),
                (cx + _ln + 24 * s, sho), (cx + 26 * s, hipy + 14 * s)],
               seed + 'wtor')
        else:
            L([(cx, hipy), (cx + _ln, sho)], lw * 1.15, seed + 'wtor', "shirt")
        # Arms out and DOWN for balance, and long. The first pass had them
        # short and level with the shoulders, which put both hands beside the
        # head where a head this size swallows them - and made a woman
        # steadying herself on a stony bottom look like she was shrugging.
        # Wide and low is also simply what a person does in moving water.
        for sg, k in ((1, 1), (-1, 2)):
            L([(cx + _ln, sho + 14 * s),
               (cx + _ln + sg * 88 * s, sho + 74 * s),
               (cx + _ln + sg * 128 * s, sho + 132 * s)], lw,
              f"{seed}wa{k}", "shirt", hand=True)
        if body == "skirt":
            # She is in the dress she boarded in. Drawn here because the
            # standing body draws its own and this pose does not use it -
            # and because what she was wearing is a fact of the story.
            SH([(cx + _ln - 34 * s, hipy - 34 * s),
                (cx + _ln + 34 * s, hipy - 34 * s),
                (cx + 56 * s, hipy + 30 * s), (cx - 52 * s, hipy + 30 * s)],
               seed + 'wsk', "shirt")
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx + _ln, sho, hipy,
                                    _wl, s, lw, str(seed) + 'g'))

        def _water():
            # The surface, and the two arcs pushing off her shins. The arcs
            # are the whole trick: a flat line is a floor, a flat line with
            # a wake in it is a current.
            _wc = _blend(P['water'], P['white'], 0.30)
            stroke(d, [(cx - 150 * s, _wl), (cx + 150 * s, _wl + 3 * s)],
                   lw * 1.1, seed + 'wls', fill=_wc)
            for k2, sg in ((0, -1), (1, 1)):
                stroke(d, mouth_arc(cx + sg * 30 * s, _wl + 2 * s,
                                    38 * s, -9 * s),
                       lw * 0.8, f"{seed}wk{k2}", fill=_wc)
        PROP(_water)
        finish_head(cx + _ln, sho - r * 0.72)
        return

    if pose == 'falling':
        # Still strapped into the seat, three kilometres up.
        #
        # Everything is built around ONE readable silhouette, because this
        # shot is two seconds long and at phone size: a seat, tipped back,
        # with a person in it and nothing under either of them. Anything that
        # does not serve that outline has been left out.
        #
        # The seat is drawn by the pose, not held as a prop. Every other
        # thing in this engine that a person is attached to is attached below
        # them; this one has rotated, and a held prop follows a hand while
        # this has to follow the spine.
        hipy = feet - 120 * s * hgt
        _sy = hipy - 116 * s * hgt          # the shoulders, tipped back
        _bx = cx - 34 * s                   # ... and back
        leg = "skin" if body == "skirt" else "pants"

        def _seat():
            _sc = _blend(P['cloth'], INK, 0.34)
            # the seat back, behind her, running up past her shoulders
            blob(d, jpts([(_bx - 46 * s, _sy - 30 * s),
                          (_bx + 26 * s, _sy - 46 * s),
                          (cx + 34 * s, hipy + 10 * s),
                          (cx - 40 * s, hipy + 22 * s)],
                         seed + 'sbk', 5 * s, 3)[:-1], _sc, lw, seed + 'sbk')
            # the base, under her, sticking out forward
            blob(d, jpts([(cx - 38 * s, hipy + 8 * s),
                          (cx + 96 * s, hipy - 10 * s),
                          (cx + 104 * s, hipy + 30 * s),
                          (cx - 32 * s, hipy + 46 * s)],
                         seed + 'sbs', 5 * s, 3)[:-1],
                 _blend(_sc, INK, 0.20), lw, seed + 'sbs')
            # The belt across her lap. Small, and the reason she is alive.
            stroke(d, [(cx - 30 * s, hipy + 6 * s),
                       (cx + 24 * s, hipy - 6 * s),
                       (cx + 74 * s, hipy + 2 * s)], lw * 1.6,
                   seed + 'blt', fill=_blend(P['bark'], INK, 0.30))

        # Legs hanging off the front of the seat, knees bent, feet down. She
        # is SITTING - that is what makes this a seat falling rather than a
        # person diving, and it is the whole difference between this shot and
        # a skydiver.
        for sg, k in ((-1, 1), (1, 2)):
            L([(cx + 62 * s, hipy + 18 * s + sg * 8 * s),
               (cx + 116 * s + sg * 12 * s, hipy + 52 * s),
               (cx + 96 * s + sg * 20 * s, hipy + 128 * s)],
              lw, f"{seed}fl{k}", leg)
        if tube:
            SH([(cx - 30 * s, hipy + 10 * s), (_bx - 24 * s, _sy),
                (_bx + 24 * s, _sy), (cx + 30 * s, hipy + 10 * s)],
               seed + 'ftor')
        else:
            L([(cx, hipy + 8 * s), (_bx, _sy)], lw * 1.15,
              seed + 'ftor', "shirt")
        # Arms thrown up and back by the air rather than held out by her -
        # and wide, so they clear the head instead of vanishing behind it.
        for sg, k in ((1, 1), (-1, 2)):
            L([(_bx, _sy + 12 * s),
               (_bx - 76 * s, _sy - 20 * s + sg * 22 * s),
               (_bx - 118 * s, _sy - 78 * s + sg * 34 * s)], lw,
              f"{seed}fa{k}", "shirt", hand=True)
        parts.append(("prop", _seat))
        finish_head(_bx - 4 * s, _sy - r * 0.66)
        return

    if pose == 'search':
        # Bent over, both arms down, rummaging. The motion arcs are not
        # decoration: a bent figure with its hands still is somebody who has
        # dropped something and given up, and the whole shot is meant to say
        # they are still looking.
        hipy = feet - 138 * s * hgt
        shx, shy = cx + 74 * s, hipy - 54 * s
        leg = "skin" if body == "skirt" else "pants"
        for sg, k in ((-1, 1), (1, 2)):
            L([(cx, hipy), (cx + sg * 30 * s, feet - 70 * s * hgt),
               (cx + sg * 40 * s, feet)], lw, f"{seed}el{k}", leg)
            L([(cx + sg * 40 * s, feet), (cx + sg * 40 * s - 36 * s, feet + 2 * s)],
              lw * 0.9, f"{seed}ef{k}", "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hipy + shy) / 2, 66 * s, 42 * s,
                           seed + 'belly', 0.03), seed + 'belly')
        elif tube:
            SH([(cx - 26 * s, hipy - 26 * s), (shx - 4 * s, shy - 42 * s),
                (shx + 28 * s, shy + 10 * s), (cx + 26 * s, hipy + 20 * s)],
               seed + 'tor')
        else:
            L([(cx, hipy), (shx, shy)], lw * 1.15, seed + 'tor', "shirt")
        for sg, k in ((1, 1), (-1, 2)):
            L([(shx, shy + 16 * s), (shx + (30 + sg * 20) * s, shy + 78 * s),
               (shx + (10 + sg * 46) * s, shy + 128 * s)], lw,
              f"{seed}ea{k}", "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx + 28 * s, shy + 8 * s,
                                    hipy, feet, s, lw, str(seed) + 'g'))

        def _rummage():
            for k, sg in ((0, 1), (1, -1)):
                ax = shx + (16 + sg * 40) * s
                ay_ = shy + 150 * s
                stroke(d, mouth_arc(ax, ay_, 34 * s, -sg * 14 * s),
                       lw * 0.5, f"{seed}rm{k}")
        PROP(_rummage)
        finish_head(shx + 24 * s, shy - r * 0.60, r * 0.94)
        return

    if pose in ('dance', 'dancing'):
        # Weight hard on one leg, hip out, one arm up. A symmetrical figure is
        # never dancing - it is doing exercises - so nothing here is mirrored.
        # On a beat, and the beat is in the KNEES. A dance animated in the
        # arms alone is somebody conducting; the bounce has to come up
        # through the floor.
        _bt = math.sin(act * 2.0 * math.pi) if act is not None else 0.0
        _bo = abs(_bt) * 14 * s
        hip = feet - 152 * s * hgt + _bo
        shx = cx - 22 * s + _bt * 16 * s
        sho = feet - 262 * s * hgt + _bo * 0.7
        leg = "skin" if body == "skirt" else "pants"
        L([(cx + 18 * s, hip), (cx + (52 + 18 * _bt) * s, feet - 78 * s * hgt),
           (cx + 48 * s, feet)], lw, seed + 'cl1', leg)
        L([(cx + 48 * s, feet), (cx + 88 * s, feet + 2 * s)], lw, seed + 'cf1', "shoe")
        L([(cx + 18 * s, hip), (cx - 72 * s, feet - 92 * s * hgt),
           (cx - 46 * s, feet - 24 * s)], lw, seed + 'cl2', leg)
        L([(cx - 46 * s, feet - 24 * s), (cx - 86 * s, feet - 16 * s)],
          lw, seed + 'cf2', "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2 + 8 * s, (hip + sho) / 2 + 6 * s,
                           72 * s, (hip - sho) / 2 + 18 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - SHO_W, sho - 2 * s), (shx + SHO_W, sho - 10 * s),
                (cx + HIP_W + 18 * s, hip - 12 * s), (cx + 18 * s - HIP_W, hip - 12 * s)],
               seed + 'tor')
        else:
            L([(cx + 18 * s, hip), (shx, sho)], lw * 1.15, seed + 'tor', "shirt")
        # One arm STRAIGHT UP over the head. Offset legs on their own read as
        # walking - which is what the first version of this was, a person
        # walking oddly. The raised arm is the only part of the pose a viewer
        # actually needs, and it has to clear the head, which is wider than the
        # shoulders.
        L([(shx, sho + 16 * s), (shx + 96 * s, sho - 30 * s),
           (shx + 128 * s, sho - 150 * s)], lw, seed + 'ca1', "shirt", hand=True)
        L([(shx, sho + 16 * s), (shx - 78 * s, sho + 34 * s),
           (shx - 30 * s, sho + 86 * s)], lw, seed + 'ca2', "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], shx + 8 * s, sho, hip,
                                    feet, s, lw, str(seed) + 'g'))
        finish_head(shx + 6 * s, sho - r * 0.94)
        return

    if pose == 'peek':
        # Leaning out from behind an edge. This started life as an arm change
        # and read as somebody pointing, because a figure standing straight up
        # is not hiding from anything. The LEAN is the pose: feet planted
        # together on one side, the whole body bent out over them, a hand up
        # where the edge would be. Nothing has to be drawn for the edge itself
        # - the shape of the body says there is one.
        hip = feet - 150 * s * hgt
        shx = cx - 62 * s
        sho = feet - 256 * s * hgt
        leg = "skin" if body == "skirt" else "pants"
        for sg, k in ((-1, 1), (1, 2)):
            L([(cx, hip), (cx + (26 + sg * 22) * s, feet - 74 * s * hgt),
               (cx + (34 + sg * 30) * s, feet)], lw, f"{seed}wl{k}", leg)
            L([(cx + (34 + sg * 30) * s, feet),
               (cx + (34 + sg * 30) * s - 38 * s, feet + 2 * s)], lw * 0.9,
              f"{seed}wf{k}", "shoe")
        if body == "round":
            SH(wob_ellipse((cx + shx) / 2, (hip + sho) / 2 + 6 * s, 66 * s,
                           (hip - sho) / 2 + 18 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(shx - SHO_W * 0.92, sho + 4 * s), (shx + SHO_W * 0.92, sho - 12 * s),
                (cx + HIP_W, hip - 10 * s), (cx - HIP_W, hip - 4 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (shx, sho)], lw * 1.15, seed + 'tor', "shirt")
        # the hand up on the edge, on the side they are leaning past
        L([(shx, sho + 18 * s), (shx - 26 * s, sho - 40 * s),
           (shx - 44 * s, sho - 116 * s)], lw, seed + 'wa1', "shirt", hand=True)
        L([(shx, sho + 18 * s), (shx + 30 * s, sho + 76 * s),
           (shx + 76 * s, sho + 118 * s)], lw, seed + 'wa2', "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], (cx + shx) / 2, sho, hip,
                                    feet, s, lw, str(seed) + 'g'))
        finish_head(shx - 14 * s, sho - r * 0.92)
        return

    if pose in ('dress', 'dressing'):
        # One leg up, hopping, hands at the raised knee. Everybody has done
        # this and nobody has ever looked good doing it, which is the joke.
        hip = feet - 150 * s * hgt
        sho = feet - 262 * s * hgt
        leg = "skin" if body == "skirt" else "pants"
        L([(cx, hip), (cx - 34 * s, feet - 74 * s * hgt), (cx - 44 * s, feet)],
          lw, seed + 'gl1', leg)
        L([(cx - 44 * s, feet), (cx - 82 * s, feet + 2 * s)], lw, seed + 'gf1', "shoe")
        # the raised one: thigh forward and up, shin hanging
        kx, ky = cx + 108 * s, hip - 26 * s
        L([(cx, hip), (kx, ky)], lw, seed + 'gl2', leg)
        L([(kx, ky), (kx + 18 * s, ky + 88 * s)], lw, seed + 'gl3', leg)
        L([(kx + 18 * s, ky + 88 * s), (kx + 56 * s, ky + 96 * s)], lw * 0.9,
          seed + 'gf2', "shoe")
        if body == "round":
            SH(wob_ellipse(cx, (hip + sho) / 2 + 10 * s, 78 * s,
                           (hip - sho) / 2 + 20 * s, seed + 'belly', 0.03),
               seed + 'belly')
        elif tube:
            SH([(cx - SHO_W, sho - 6 * s), (cx + SHO_W, sho - 6 * s),
                (cx + HIP_W, hip - 12 * s), (cx - HIP_W, hip - 12 * s)],
               seed + 'tor')
        else:
            L([(cx, hip), (cx, sho)], lw * 1.15, seed + 'tor', "shirt")
        for sg, k in ((1, 1), (-1, 2)):
            L([(cx, sho + 16 * s), (cx + (52 + sg * 14) * s, sho + 70 * s),
               (kx - 6 * s, ky - 10 * s + sg * 16 * s)], lw, f"{seed}ga{k}",
              "shirt", hand=True)
        if _gb:
            PROP(lambda: _garb_body(d, lk["garb"], cx, sho, hip, feet, s, lw,
                                    str(seed) + 'g'))
        finish_head(cx + 8 * s, sho - r * 0.94)
        return

    # ---- standing family: the silhouette below the hip is what reads as body type
    if body == "skirt":
        hem = feet - 54 * s * hgt
        pts = [(cx - 16 * s, hip - 8 * s), (cx + 16 * s, hip - 8 * s),
               (cx + 74 * s, hem), (cx - 74 * s, hem)]
        skirt = jpts(pts + [pts[0]], seed + 'sk', 3 * s, 3)[:-1]
        L([(cx - 30 * s, hem), (cx - 34 * s, feet)], lw, seed + 'lg1', "skin")
        L([(cx + 30 * s, hem), (cx + 34 * s, feet)], lw, seed + 'lg2', "skin")
        L([(cx - 34 * s, feet), (cx - 66 * s, feet + 2 * s)], lw, seed + 'ft1', "shoe")
        L([(cx + 34 * s, feet), (cx + 66 * s, feet + 2 * s)], lw, seed + 'ft2', "shoe")
        SH(skirt, seed + 'sk', "shirt")
    else:
        spread = 1.0 if body != "round" else 1.25
        L([(cx, hip), (cx - 44 * s * spread, feet - 76 * s * hgt),
           (cx - 58 * s * spread, feet)], lw, seed + 'lg1')
        L([(cx, hip), (cx + 46 * s * spread, feet - 74 * s * hgt),
           (cx + 62 * s * spread, feet)], lw, seed + 'lg2')
        L([(cx - 58 * s * spread, feet), (cx - 92 * s * spread, feet + 2 * s)],
          lw, seed + 'ft1', "shoe")
        L([(cx + 62 * s * spread, feet), (cx + 96 * s * spread, feet + 2 * s)],
          lw, seed + 'ft2', "shoe")

    if body == "round":
        SH(wob_ellipse(cx + sway * 0.5, (hip + sho) / 2 + 10 * s, 78 * s,
                       (hip - sho) / 2 + 20 * s, seed + 'belly', 0.03), seed + 'belly')
    elif tube:
        # a filled shirt, wider at the shoulders than the hips
        # A trained torso is not a wider trapezoid. It has a SHAPE: the top
        # corners sit high and proud where the deltoids are, the sides run in
        # hard below them, and the waist is the narrowest point. Drawing it as
        # the silhouette rather than sticking circles on the shoulders is the
        # difference between a bodybuilder and a man wearing epaulettes.
        _tsw, _thw = SHO_W, HIP_W
        _cap = bd['cap']
        SH([(cx + sway - _tsw, sho + 10 * s * _cap),
            (cx + sway - _tsw * (1.0 - 0.10 * _cap), sho - 10 * s * _cap - 6 * s),
            (cx + sway - _tsw * 0.62 * _cap, sho - 16 * s * _cap - 6 * s),
            (cx + sway + _tsw * 0.62 * _cap, sho - 16 * s * _cap - 6 * s),
            (cx + sway + _tsw * (1.0 - 0.10 * _cap), sho - 10 * s * _cap - 6 * s),
            (cx + sway + _tsw, sho + 10 * s * _cap),
            (cx + _thw, hip - 12 * s), (cx - _thw, hip - 12 * s)],
           seed + 'tor')
    elif bd['cap'] > 0.01:
        # `sketch` draws a body as one vertical stroke, which has no width and
        # therefore cannot be muscular however thick the arms get. So a trained
        # figure gets a real silhouette here - a filled V, the same way this
        # style already draws a belly and a skirt. It is solid black because
        # that IS the style: shapes in sketch are ink, and a white one reads as
        # a hole cut in the drawing.
        _c = bd['cap']
        SH([(cx + sway - SHO_W, sho + 12 * s * _c),
            (cx + sway - SHO_W * 0.95, sho - 12 * s * _c - 6 * s),
            (cx + sway, sho - 18 * s * _c - 8 * s),
            (cx + sway + SHO_W * 0.95, sho - 12 * s * _c - 6 * s),
            (cx + sway + SHO_W, sho + 12 * s * _c),
            (cx + HIP_W, hip - 8 * s), (cx - HIP_W, hip - 8 * s)],
           seed + 'tor')
    else:
        L([(cx, hip), (cx + sway, sho)], lw * 1.15, seed + 'tor', "shirt")

    # ---- muscle, on top of the torso ------------------------------------
    # Only from `fit` upward, and that is the point: the jump from `normal` to
    # `fit` is where a shape appears that was not there before, which is the
    # whole before-and-after a training video is made of.
    #
    # In the styles that draw filled bodies this is two deltoid caps and a pec
    # line. In `sketch`, where a body is a single vertical stroke and has no
    # width at all, it also draws the V of the torso itself - a stick figure
    # cannot be a bodybuilder, and no amount of thickening the arms fixes that.
    if bd['cap'] > 0.30:
        def _muscle():
            # The pec line: ONE shallow curve under the collar. Two separate
            # blobs read as a bra and a straight bar reads as a strap, so it is
            # a single arc, and on a filled body it is a shade of the shirt
            # rather than ink - a black line across a coloured chest reads as
            # something printed on the shirt.
            cap = bd['cap']
            top = sho - 6 * s
            py = top + 40 * s
            col = (_blend(COL["shirt"], INK, 0.42) if tube
                   else _blend(P['white'], INK, 0.10))
            stroke(d, mouth_arc(cx + sway, py, SHO_W * 0.60, 11 * s * cap),
                   lw * 0.62, seed + 'bpec', fill=col)
            if cap > 0.85:                   # and the split down the middle
                stroke(d, [(cx + sway, top + 14 * s), (cx + sway, py + 2 * s)],
                       lw * 0.52, seed + 'bpc', fill=col)
        PROP(_muscle)

    if _gb:
        PROP(lambda: _garb_body(d, lk["garb"], cx + sway * 0.5, sho, hip,
                                feet, s, lw, str(seed) + 'g'))

    sx = cx + sway
    ay = sho + 14 * s
    ext = 1.0 if body != "round" else 1.18
    # A pose whose whole subject is a phone brings its own phone. Writing
    # `[hold] phone` on every one of them would be a tax on the most common
    # thing in the pack, and forgetting it would draw somebody staring at their
    # empty hands - which is a bug that looks exactly like a feature not built.
    if not _held_fn and pose in ('phone', 'texting', 'scroll', 'selfie',
                                 'film', 'showphone', 'shockphone'):
        _held_fn = HELD['phone']
    if pose == 'hurtarm':
        # One arm held tight against the body, the other supporting it under
        # the elbow. This is what a broken collarbone looks like from across
        # a clearing, and it is entirely in the SILHOUETTE - the shoulder
        # drops, the elbow pins to the ribs, and the whole outline goes
        # narrow and asymmetric on one side.
        #
        # Which is why it is a pose and not a mood. A face can say pain; only
        # a body can say injury, and at phone size the face is eleven pixels.
        L([(sx, ay - 10 * s), (sx + 30 * s * ext, ay + 54 * s),
           (sx - 16 * s * ext, ay + 92 * s)], lw, seed + 'ar1', "shirt",
          hand=True)
        L([(sx, ay + 6 * s), (sx - 62 * s * ext, ay + 60 * s),
           (sx - 4 * s * ext, ay + 74 * s)], lw, seed + 'ar2', "shirt",
          hand=True)
    elif pose == 'lookup':
        # Head back, one hand flat above the eyes. Shading the eyes is what
        # separates looking up from falling over backwards, and it is also
        # the gesture that says the thing being looked for is BRIGHT - which
        # is the entire content of the shot where the aircraft goes over.
        # OUT to the side, not up. The head on this character is 78 units
        # across and an arm raised in front of it simply disappears - the
        # same thing that made the run read as a walk. The hand has to clear
        # the skull before it can be seen shading anything.
        L([(sx, ay), (sx + 96 * s * ext, ay - 54 * s),
           (sx + 104 * s * ext, ay - 128 * s)], lw, seed + 'ar1', "shirt",
          hand=True)
        L([(sx, ay), (sx - 52 * s * ext, ay + 58 * s),
           (sx - 66 * s * ext, ay + 120 * s)], lw, seed + 'ar2', "shirt",
          hand=True)
    elif pose == 'point':
        L([(sx, ay), (sx + 88 * s * ext, ay - 26 * s), (sx + 168 * s * ext, ay - 52 * s)],
          lw, seed + 'ar1', "shirt", hand=True)
        L([(sx, ay), (sx - 64 * s * ext, ay + 66 * s), (sx - 76 * s * ext, ay + 128 * s)],
          lw, seed + 'ar2', "shirt", hand=True)
    elif pose in ('panic', 'wired'):
        # Flailing, and the two arms are deliberately OUT of step. Two arms
        # waving in perfect time is a man signalling an aircraft; panic is
        # not co-ordinated.
        _f1 = math.sin(act * 2.0 * math.pi) if act is not None else 0.0
        _f2 = math.sin(act * 2.0 * math.pi * 1.37 + 1.1) if act is not None \
            else 0.0
        L([(sx, ay), (sx - 78 * s * ext, ay - 42 * s),
           (sx - (96 + 22 * _f1) * s * ext, ay - (128 + 26 * _f1) * s)],
          lw, seed + 'ar1', "shirt", hand=True)
        L([(sx, ay), (sx + 78 * s * ext, ay - 42 * s),
           (sx + (96 + 22 * _f2) * s * ext, ay - (128 + 26 * _f2) * s)],
          lw, seed + 'ar2', "shirt", hand=True)
    elif pose == 'rub':
        L([(sx, ay), (sx + 70 * s * ext, ay - 30 * s), (sx + 34 * s, ay - 104 * s)],
          lw, seed + 'ar1', "shirt", hand=True)
        L([(sx, ay), (sx - 66 * s * ext, ay + 62 * s), (sx - 78 * s * ext, ay + 124 * s)],
          lw, seed + 'ar2', "shirt", hand=True)
    elif pose == 'armsout':
        # Both arms straight out to the sides, pressing. The forearms angle up
        # a little because that is what a person does against a door frame -
        # dead horizontal reads as a scarecrow.
        # Drawn with a real bend at the elbow and rising to the hands. Flat
        # horizontal arms at this line weight merged into one bar across the
        # chest - it read as a plank, not as somebody pressing outwards.
        L([(sx, ay), (sx - 84 * s * ext, ay + 40 * s),
           (sx - 150 * s * ext, ay - 30 * s)], lw, seed + 'ar1', "shirt", hand=True)
        L([(sx, ay), (sx + 84 * s * ext, ay + 40 * s),
           (sx + 150 * s * ext, ay - 30 * s)], lw, seed + 'ar2', "shirt", hand=True)
    elif pose == 'flex':
        # The double biceps. Elbows out and level with the shoulders, forearms
        # straight up, fists nearly touching the ears. The SQUARE the two arms
        # make is the pose - drop the elbows and it is somebody stretching.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 124 * s * ext, ay - 22 * s),
               (sx + sg * 96 * s * ext, ay - 132 * s)], lw * 0.92,
              f"{seed}fx{k}", "shirt", hand=True)
        # The peak only where bodies are FILLED. In `sketch` an arm is already
        # a solid black stroke and a black lump on top of it just makes the
        # arm fatter in one place, which reads as a swelling, not a bicep.
        if tube and bd['cap'] > 0.30:
            def _peak():
                for sg in (-1, 1):
                    blob(d, wob_ellipse(sx + sg * 108 * s * ext, ay - 40 * s,
                                        26 * s * bd['arm'],
                                        20 * s * bd['arm'],
                                        f"{seed}pk{sg}"),
                         COL["shirt"], lw * 0.5, f"{seed}pk{sg}")
            PROP(_peak)
    elif pose == 'curl':
        # Both forearms up, elbows pinned at the ribs, a dumbbell in each fist.
        # Elbow at the rib, forearm swung out and up. Tucking the fist back
        # in against the shoulder hid both the forearm and the weight behind
        # the body, which is a curl nobody can see.
        # Up slowly, down slowly, and the elbow never moves - that pinned
        # elbow is the only thing separating a curl from a shrug with weights
        # in it.
        _cu = (0.5 - 0.5 * math.cos(act * 2.0 * math.pi)) if act is not None \
            else 1.0
        _cy = ay + (52 - 116 * _cu) * s
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 62 * s * ext, ay + 62 * s),
               (sx + sg * (104 - 18 * _cu) * s * ext, _cy)], lw,
              f"{seed}cl{k}", "shirt")

        def _bells():
            for sg in (-1, 1):
                bx, byy = sx + sg * (108 - 18 * _cu) * s * ext, _cy - 6 * s
                stroke(d, [(bx - 26 * s, byy), (bx + 26 * s, byy)], lw * 1.0,
                       f"{seed}dbb{sg}", fill=_blend(P['white'], INK, 0.34))
                for f in (-1, 1):
                    blob(d, wob_ellipse(bx + f * 30 * s, byy, 11 * s, 24 * s,
                                        f"{seed}dbp{sg}{f}"), (48, 46, 54),
                         lw * 0.5, f"{seed}dbp{sg}{f}")
        PROP(_bells)
    elif pose == 'press':
        # Locked out overhead. The arms go STRAIGHT up, not out - a press with
        # bent arms is somebody carrying a tray.
        # From the shoulders to locked out. Fast up, slower down, because
        # that is the way the weight actually moves and a symmetrical press
        # reads as a machine.
        _pu = (0.5 - 0.5 * math.cos(act * 2.0 * math.pi)) if act is not None \
            else 1.0
        _ph_ = ay - (70 + 98 * _pu) * s
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * (72 - 10 * _pu) * s * ext, ay - 60 * s),
               (sx + sg * 46 * s * ext, _ph_)], lw,
              f"{seed}pr{k}", "shirt", hand=True)
        PROP(lambda: _bar(d, sx, _ph_ - 10 * s, s, lw, str(seed) + 'pb',
                          half=132, plate=26))
    elif pose == 'stretch':
        # One arm hauled across the chest by the other. The most recognisable
        # stretch there is, and the only one that reads without a mat.
        # The straight arm goes right across the body and out the far side,
        # and the other hand catches it above the elbow. Both of those are
        # needed: an arm that stops at the middle reads as a salute.
        # A stretch is held, then pulled a little further, then let go.
        # Three seconds of nothing moving is a photograph of a stretch.
        _sp = (0.5 - 0.5 * math.cos(act * 2.0 * math.pi)) if act is not None \
            else 1.0
        L([(sx + 30 * s * ext, ay - 6 * s), (sx - (34 + 14 * _sp) * s, ay + 4 * s),
           (sx - (106 + 20 * _sp) * s * ext, ay + 10 * s)], lw, seed + 'st1',
          "shirt", hand=True)
        L([(sx - 24 * s * ext, ay + 8 * s), (sx - 66 * s * ext, ay + 58 * s),
           (sx - 84 * s * ext, ay + 14 * s)], lw, seed + 'st2', "shirt",
          hand=True)
    elif pose == 'pray':
        # palms together in front of the chest, elbows out. The hands have to
        # MEET on the centre line or it reads as somebody warming them.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 66 * s * ext, ay + 56 * s),
               (sx + sg * 6 * s, ay + 10 * s)], lw, f"{seed}pr{k}", "shirt")
        PROP(lambda: blob(d, wob_ellipse(sx, ay + 6 * s, 18 * s, 30 * s,
                                         seed + 'hands'), COL["skin"],
                          lw * 0.6, seed + 'hands'))
    elif pose == 'sword':
        # one arm straight up with a blade in it, the other braced out low.
        L([(sx, ay), (sx + 58 * s * ext, ay - 44 * s),
           (sx + 88 * s * ext, ay - 132 * s)], lw, seed + 'sw1', "shirt",
          hand=True)
        L([(sx, ay), (sx - 74 * s * ext, ay + 40 * s),
           (sx - 110 * s * ext, ay + 96 * s)], lw, seed + 'sw2', "shirt",
          hand=True)

        def _blade():
            bx = sx + 88 * s * ext
            by = ay - 138 * s
            steel = _blend(P['white'], INK, 0.30)
            blob(d, [(bx - 9 * s, by), (bx + 9 * s, by),
                     (bx + 7 * s, by - 150 * s), (bx, by - 172 * s),
                     (bx - 7 * s, by - 150 * s)], steel, lw * 0.7,
                 seed + 'blade')
            wedge(d, bx - 32 * s, by - 4 * s, bx + 32 * s, by + 9 * s,
                  (176, 138, 62), lw * 0.6, seed + 'guard')
            wedge(d, bx - 6 * s, by + 8 * s, bx + 6 * s, by + 34 * s,
                  (176, 138, 62), lw * 0.5, seed + 'grip')
        PROP(_blade)
    elif pose == 'chained':
        # both arms hanging forward, wrists together. The chain between them
        # is the pose - the arms on their own are just somebody standing.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 62 * s * ext, ay + 52 * s),
               (sx + sg * 30 * s, ay + 120 * s)], lw, f"{seed}ch{k}", "shirt",
              hand=True)

        def _irons():
            iron = _blend(P['white'], INK, 0.58)
            for sg in (-1, 1):
                wedge(d, sx + sg * 30 * s - 26 * s, ay + 108 * s,
                      sx + sg * 30 * s + 26 * s, ay + 136 * s, iron,
                      lw * 0.8, f"{seed}cf{sg}")
            for k in range(6):                  # the links, sagging between
                t = k / 5.0
                lx = sx - 30 * s + 60 * s * t
                ly = ay + 140 * s + 40 * s * math.sin(t * math.pi)
                blob(d, wob_ellipse(lx, ly, 11 * s, 13 * s, f"{seed}lk{k}"),
                     iron, lw * 0.5, f"{seed}lk{k}")
        PROP(_irons)
    elif pose == 'carry':
        # both arms out level, holding something with weight in it
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 44 * s * ext, ay + 52 * s),
               (sx + 88 * s, ay + (34 + sg * 26) * s)], lw, f"{seed}cy{k}",
              "shirt", hand=True)
        PROP(lambda: wedge(d, sx + 74 * s, ay - 6 * s, sx + 192 * s,
                           ay + 96 * s, P['wood'], lw * 1.0, seed + 'load'))
    elif pose == 'coffee':
        L([(sx, ay), (sx + 74 * s * ext, ay + 30 * s), (sx + 116 * s * ext, ay - 10 * s)],
          lw, seed + 'ar1', "shirt")
        PROP(lambda: wedge(d, sx + 100 * s * ext, ay - 46 * s, sx + 154 * s * ext,
                           ay - 2 * s, P['white'], lw * 0.8, seed + 'mug'))
        L([(sx, ay), (sx - 66 * s * ext, ay + 64 * s), (sx - 78 * s * ext, ay + 126 * s)],
          lw, seed + 'ar2', "shirt", hand=True)
    # ---- the creator poses that only move the ARMS ---------------------------
    # This is where the pack pays for itself. Twenty states of mind, one leg
    # rig, and each one is four or five points - because what separates
    # checking your phone from filming yourself with it is entirely the arms.
    # ---- male body language, arms only --------------------------------------
    # The brief for these was "the character should be capable of simply
    # standing and looking good", and that is harder than it sounds: every
    # pose in this engine before them was doing something. Half of this set is
    # deliberately almost nothing - a hand in a pocket, arms folded, a wrist
    # turned over. Fashion content is made of those.
    elif pose == 'gaming':
        # Both hands together in front, elbows in, leaning forward at the
        # screen. The controller goes between the hands.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 66 * s * ext, ay + 52 * s),
               (sx + sg * 16 * s, ay + 46 * s)], lw, f"{seed}gm{k}",
              "shirt", hand=True)
        if not _held_fn:
            _held_fn = HELD['controller']
        HOLD(sx, ay + 40 * s)
    elif pose == 'rage':
        # Arms up and out, controller still in one hand. The joke is always
        # that they have not actually let go of it.
        L([(sx, ay), (sx - 96 * s * ext, ay - 30 * s), (sx - 128 * s * ext, ay - 118 * s)],
          lw, seed + 'rg1', "shirt", hand=True)
        L([(sx, ay), (sx + 96 * s * ext, ay - 26 * s), (sx + 136 * s * ext, ay - 104 * s)],
          lw, seed + 'rg2', "shirt", hand=True)
        HOLD(sx + 152 * s * ext, ay - 128 * s)
    elif pose == 'victory':
        # One fist pulled down and IN. Arms up in a V is `celebrate` and means
        # something happened to you; this one means you did it.
        L([(sx, ay), (sx + 92 * s * ext, ay - 46 * s), (sx + 44 * s, ay + 14 * s)],
          lw, seed + 'vc1', "shirt", hand=True)
        L([(sx, ay), (sx - 74 * s * ext, ay + 26 * s), (sx - 40 * s, ay + 78 * s)],
          lw, seed + 'vc2', "shirt", hand=True)
    elif pose == 'headseton':
        # Both hands at the ears settling a headset. The cups are drawn by the
        # held object, over the head, so it lands after the face.
        hy_ = sho - r * 0.94
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 100 * s * ext, ay - 22 * s),
               (sx + sg * 74 * s, hy_ + r * 0.16)], lw, f"{seed}ho{k}", "shirt")
        # NOT a held object. A headset going on is worn, and the first
        # version set both - so one was drawn over the head at the right size
        # and a second one appeared in the hand, which is a man holding a
        # spare. The scale also has to come off the HEAD radius: _hd_headset
        # builds itself from 15*s, so passing the radius straight in made a
        # pair of cups the size of the skull.
        def _hs(hx_, hy2_, rr_):
            _hd_headset(d, hx_, hy2_ - rr_ * 0.10, rr_ / 21.0, lw,
                        str(seed) + 'hs')
        OVER(_hs)
    elif pose == 'unbox':
        # Bent slightly, both hands down and apart over something on a table,
        # lid coming off. The gap between the hands is what says a box.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 78 * s * ext, ay + 44 * s),
               (sx + sg * 54 * s, ay + 96 * s)], lw, f"{seed}ub{k}",
              "shirt", hand=True)
        if not _held_fn:
            _held_fn = HELD['shoebox']
        HOLD(sx, ay + 104 * s)
    elif pose == 'drive':
        # Both hands up and apart on a wheel. The wheel is drawn as a prop
        # because a driver with nothing between their hands is a man shrugging.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 70 * s * ext, ay + 30 * s),
               (sx + sg * 52 * s, ay - 16 * s)], lw, f"{seed}dv{k}",
              "shirt", hand=True)
        PROP(lambda: (stroke(d, wob_ellipse(sx, ay + 4 * s, 88 * s, 62 * s,
                                            seed + 'whl'), lw * 2.6,
                             seed + 'whl', fill=(52, 50, 60), close=True),
                      stroke(d, [(sx - 46 * s, ay + 4 * s), (sx + 46 * s, ay + 4 * s)],
                             lw * 1.8, seed + 'whs', fill=(52, 50, 60))))
    elif pose == 'startcar':
        # One hand forward and low, turning something. The other stays on the
        # wheel, which is what stops it reading as pointing at the floor.
        L([(sx, ay), (sx + 84 * s * ext, ay + 26 * s), (sx + 128 * s * ext, ay + 6 * s)],
          lw, seed + 'sc1', "shirt", hand=True)
        L([(sx, ay), (sx - 70 * s * ext, ay + 30 * s), (sx - 52 * s, ay - 16 * s)],
          lw, seed + 'sc2', "shirt", hand=True)
        HOLD(sx + 140 * s * ext, ay + 2 * s)
    elif pose == 'leanoncar':
        # An elbow resting on something at hip height, off to one side, with
        # the weight on the far leg. Same trick as leanwall: the thing being
        # leant on does not have to be in the frame.
        L([(sx, ay), (sx + 88 * s * ext, ay + 58 * s), (sx + 150 * s * ext, ay + 46 * s)],
          lw, seed + 'lc1', "shirt", hand=True)
        L([(sx, ay), (sx - 74 * s * ext, ay + 50 * s), (sx - 42 * s, ay + 104 * s)],
          lw, seed + 'lc2', "shirt")
    elif pose == 'fitfront':
        # Planted, chin up, arms open a few degrees. Not a gesture - a stance.
        L([(sx, ay), (sx - 76 * s * ext, ay + 54 * s), (sx - 96 * s * ext, ay + 122 * s)],
          lw, seed + 'q1', "shirt", hand=True)
        L([(sx, ay), (sx + 76 * s * ext, ay + 54 * s), (sx + 96 * s * ext, ay + 122 * s)],
          lw, seed + 'q2', "shirt", hand=True)
    elif pose == 'handsinpockets':
        # Both hands gone. The forearms angle IN and stop at the hip, and the
        # hands are simply not drawn - a hand in a pocket is a hand you cannot
        # see, and drawing one at the hip reads as holding your own trousers.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 74 * s * ext, ay + 50 * s),
               (sx + sg * 40 * s, ay + 104 * s)], lw, f"{seed}pk{k}", "shirt")
    elif pose == 'onehandpocket':
        L([(sx, ay), (sx - 74 * s * ext, ay + 50 * s), (sx - 40 * s, ay + 104 * s)],
          lw, seed + 'op1', "shirt")
        L([(sx, ay), (sx + 72 * s * ext, ay + 56 * s), (sx + 86 * s * ext, ay + 124 * s)],
          lw, seed + 'op2', "shirt", hand=True)
        HOLD(sx + 92 * s * ext, ay + 116 * s)
    elif pose == 'armscrossed':
        # Folded. The two forearms have to CROSS - two arms laid flat one above
        # the other is somebody holding a tray.
        L([(sx, ay), (sx - 78 * s * ext, ay + 30 * s), (sx + 44 * s, ay + 74 * s)],
          lw, seed + 'ac1', "shirt", hand=True)
        L([(sx, ay), (sx + 78 * s * ext, ay + 34 * s), (sx - 48 * s, ay + 58 * s)],
          lw, seed + 'ac2', "shirt", hand=True)
    elif pose == 'adjust':
        # Both hands at the collar. Covers straightening a jacket, fixing a
        # collar and pulling a hoodie about - one gesture, because at this size
        # they are one gesture.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 92 * s * ext, ay + 10 * s),
               (sx + sg * 34 * s, ay - 44 * s)], lw, f"{seed}aj{k}",
              "shirt", hand=True)
    elif pose == 'adjustcuffs':
        # Both hands at one wrist, held low and in front. The classic thing to
        # do with your hands when a camera is pointed at you.
        L([(sx, ay), (sx - 68 * s * ext, ay + 46 * s), (sx + 6 * s, ay + 86 * s)],
          lw, seed + 'cu1', "shirt", hand=True)
        L([(sx, ay), (sx + 74 * s * ext, ay + 40 * s), (sx + 22 * s, ay + 80 * s)],
          lw, seed + 'cu2', "shirt", hand=True)
    elif pose == 'watchshow':
        # The wrist turned over towards the camera, the other hand pointing at
        # it. The watch itself is drawn by the wrist dial on whichever hand
        # ends up furthest across - which is this one.
        L([(sx, ay), (sx + 86 * s * ext, ay + 8 * s), (sx + 44 * s, ay - 62 * s)],
          lw, seed + 'ws1', "shirt", hand=True)
        L([(sx, ay), (sx - 70 * s * ext, ay + 34 * s), (sx + 8 * s, ay - 30 * s)],
          lw, seed + 'ws2', "shirt", hand=True)
    elif pose == 'checkwatch':
        # Looking at it rather than showing it. Wrist up to the face, elbow in,
        # and the difference from `watchshow` is entirely which way it faces.
        L([(sx, ay), (sx + 62 * s * ext, ay + 40 * s), (sx - 10 * s, ay - 24 * s)],
          lw, seed + 'cw1', "shirt", hand=True)
        L([(sx, ay), (sx - 70 * s * ext, ay + 56 * s), (sx - 84 * s * ext, ay + 122 * s)],
          lw, seed + 'cw2', "shirt", hand=True)
    elif pose in ('chinrub', 'beardrub'):
        L([(sx, ay), (sx + 78 * s * ext, ay + 6 * s), (sx + 16 * s, sho - r * 0.34)],
          lw, seed + 'cr1', "shirt", hand=True)
        L([(sx, ay), (sx - 68 * s * ext, ay + 58 * s), (sx - 80 * s * ext, ay + 124 * s)],
          lw, seed + 'cr2', "shirt", hand=True)
    elif pose == 'fistbump':
        # One arm straight out, level, fist closed. Two characters both doing
        # it, facing each other, IS the bump - which is why it is one pose and
        # not a two-body special case.
        L([(sx, ay), (sx + 84 * s * ext, ay + 6 * s), (sx + 156 * s * ext, ay - 4 * s)],
          lw, seed + 'fb1', "shirt", hand=True)
        L([(sx, ay), (sx - 68 * s * ext, ay + 58 * s), (sx - 80 * s * ext, ay + 124 * s)],
          lw, seed + 'fb2', "shirt", hand=True)
    elif pose == 'brohug':
        # One arm high and round, one low and in. Asymmetry is the whole thing:
        # two arms doing the same is `celebrate`, and two arms low is a shrug.
        L([(sx, ay), (sx + 94 * s * ext, ay - 30 * s), (sx + 150 * s * ext, ay + 18 * s)],
          lw, seed + 'bh1', "shirt", hand=True)
        L([(sx, ay), (sx + 56 * s * ext, ay + 66 * s), (sx + 128 * s * ext, ay + 76 * s)],
          lw, seed + 'bh2', "shirt", hand=True)
    elif pose == 'doublebicep':
        # Both arms up, elbows OUT and level with the shoulders, fists turned
        # in. The elbows are the pose - raise the fists without them and it is
        # somebody being arrested.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 132 * s * ext, ay - 24 * s),
               (sx + sg * 96 * s * ext, ay - 118 * s)], lw, f"{seed}db{k}",
              "shirt", hand=True)
    elif pose == 'chestpose':
        # Arms down and pushed away from the body, elbows locked. It is what
        # somebody does to make their back look wider, and it works here for
        # the same reason: it opens the gap between arm and torso.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 96 * s * ext, ay + 46 * s),
               (sx + sg * 118 * s * ext, ay + 116 * s)], lw, f"{seed}cp{k}",
              "shirt", hand=True)
    elif pose == 'sunglasseson':
        # One hand at the temple, putting them on or taking them off. Which of
        # the two it is comes from the `glasses` dial on the beat, not here.
        L([(sx, ay), (sx + 96 * s * ext, ay - 16 * s), (sx + 52 * s, sho - r * 0.98)],
          lw, seed + 'sg1', "shirt", hand=True)
        L([(sx, ay), (sx - 70 * s * ext, ay + 56 * s), (sx - 84 * s * ext, ay + 122 * s)],
          lw, seed + 'sg2', "shirt", hand=True)
    elif pose == 'lookdownatfit':
        # Head down, arms held slightly away, looking at your own clothes. The
        # gesture everybody makes when somebody says nice shirt.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 84 * s * ext, ay + 52 * s),
               (sx + sg * 70 * s * ext, ay + 112 * s)], lw, f"{seed}ld{k}",
              "shirt", hand=True)
    elif pose == 'phone':
        # The default: one hand up at chest height, screen turned away from us,
        # head down. Everything else in the phone family is this with the arm
        # somewhere else.
        L([(sx, ay), (sx + 58 * s * ext, ay + 62 * s), (sx + 42 * s * ext, ay - 2 * s)],
          lw, seed + 'pa1', "shirt", hand=True)
        L([(sx, ay), (sx - 68 * s * ext, ay + 58 * s), (sx - 80 * s * ext, ay + 124 * s)],
          lw, seed + 'pa2', "shirt", hand=True)
        HOLD(sx + 50 * s * ext, ay - 32 * s, -1)
    elif pose == 'texting':
        # Both hands on it, elbows tucked in. The two forearms coming together
        # at a point is the shape - one hand on a phone is looking at it, two
        # is doing something to it.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 62 * s * ext, ay + 56 * s),
               (sx + sg * 14 * s, ay + 6 * s)], lw, f"{seed}ta{k}",
              "shirt", hand=True)
        HOLD(sx, ay - 20 * s, -1)
    elif pose == 'scroll':
        # One hand holding, the other thumb coming down onto it, plus the flick
        # marks. Without the marks this is indistinguishable from `phone`, and
        # scrolling is a thing you can SEE somebody doing.
        L([(sx, ay), (sx + 56 * s * ext, ay + 62 * s), (sx + 40 * s * ext, ay + 2 * s)],
          lw, seed + 'la1', "shirt", hand=True)
        L([(sx, ay), (sx - 56 * s * ext, ay + 48 * s), (sx + 8 * s * ext, ay - 4 * s)],
          lw, seed + 'la2', "shirt", hand=True)
        HOLD(sx + 48 * s * ext, ay - 28 * s, -1)

        def _flick():
            for k in range(3):
                yy = ay - 74 * s + k * 22 * s
                stroke(d, [(sx + 96 * s, yy), (sx + 132 * s, yy - 8 * s)],
                       lw * 0.5, f"{seed}fk{k}")
        PROP(_flick)
    elif pose == 'selfie':
        # The arm goes UP and OUT and the head follows it. A selfie taken with
        # the arm at chest height is just somebody holding a phone; the whole
        # tell is the extended arm and the tilt of the face towards it.
        L([(sx, ay), (sx + 92 * s * ext, ay - 30 * s),
           (sx + 158 * s * ext, ay - 116 * s)], lw, seed + 'sfa', "shirt", hand=True)
        L([(sx, ay), (sx - 62 * s * ext, ay + 62 * s), (sx - 22 * s * ext, ay + 96 * s)],
          lw, seed + 'sfb', "shirt", hand=True)
        HOLD(sx + 176 * s * ext, ay - 146 * s, -1)
    elif pose == 'film':
        # Held out at arm's length, level, steadied with the second hand. The
        # LEVEL is what says filming rather than reading - a phone at eye line
        # held away from the body is a camera.
        L([(sx, ay), (sx + 82 * s * ext, ay - 6 * s), (sx + 136 * s * ext, ay - 54 * s)],
          lw, seed + 'fma', "shirt", hand=True)
        L([(sx, ay), (sx + 46 * s * ext, ay + 52 * s), (sx + 112 * s * ext, ay - 20 * s)],
          lw, seed + 'fmb', "shirt", hand=True)
        HOLD(sx + 150 * s * ext, ay - 76 * s, -1)
    elif pose == 'showphone':
        # Turned round and pushed at the viewer, screen out and BIG. This is
        # the "look at this" frame, and the phone has to be big enough to read
        # whatever is on it, which is more than an arm's length allows.
        L([(sx, ay), (sx + 74 * s * ext, ay + 44 * s), (sx + 132 * s * ext, ay + 10 * s)],
          lw, seed + 'spa', "shirt", hand=True)
        L([(sx, ay), (sx - 66 * s * ext, ay + 60 * s), (sx - 78 * s * ext, ay + 124 * s)],
          lw, seed + 'spb', "shirt", hand=True)
        HOLD(sx + 158 * s * ext, ay - 6 * s, 1, 1.55)
    elif pose == 'shockphone':
        # Pulled in close with both hands and the elbows out. Somebody who has
        # just read something holds the phone CLOSER, not further away.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 88 * s * ext, ay + 46 * s),
               (sx + sg * 26 * s, ay + 26 * s)], lw, f"{seed}ka{k}",
              "shirt", hand=True)
        # Chest height, not chin. The head here is nearly twice the width of
        # the shoulders, so anything raised to the face is behind it.
        HOLD(sx, ay + 6 * s, -1)
    elif pose in ('hideface', 'facepalm'):
        # Both hands over the face, or one. Drawn as a PROP so it lands on top
        # of the head that finish_head is about to draw - a hand over a face
        # has to be over the FACE, and every other limb in this function is
        # underneath it.
        hy_ = sho - r * 0.94
        if pose == 'facepalm':
            # Two speeds, and that is the whole gag. The hand SLAPS on - a
            # tenth of a second, no easing - and then the head sinks into it
            # over more than a second. One fast thing followed by one slow
            # thing reads as resignation; both at the same speed reads as
            # somebody scratching their forehead.
            _fp = act if act is not None else 1.0
            _s1, _k1 = _stage(_fp, 0.09, 0.91)
            _land = _k1 if _s1 == 0 else 1.0
            _sink = 0.0 if _s1 == 0 else _k1 * _k1 * (3.0 - 2.0 * _k1)
            _hoff[1] = 16 * s * _sink
            L([(sx, ay),
               (sx + (76 - 16 * _land) * s * ext, ay - 36 * s),
               (sx + 22 * s, hy_ + r * 0.22 - (1.0 - _land) * 90 * s
                + 16 * s * _sink)],
              lw, seed + 'fp1', "shirt")
            L([(sx, ay), (sx - 68 * s * ext, ay + 58 * s), (sx - 80 * s * ext, ay + 124 * s)],
              lw, seed + 'fp2', "shirt", hand=True)
            hands = ((0.02, 0.06, 0.64, 0.30),)
        else:
            for sg, k in ((-1, 1), (1, 2)):
                L([(sx, ay), (sx + sg * 86 * s * ext, ay - 24 * s),
                   (sx + sg * 40 * s, hy_ + r * 0.34)], lw, f"{seed}hf{k}",
                  "shirt")
            hands = ((-0.28, 0.10, 0.46, 0.30), (0.28, 0.10, 0.46, 0.30))

        def _palms(hx_, hy2_, rr_, _h=hands):
            # A shade darker than the face. Painted in exactly the skin
            # colour of the head behind it, a hand leaves nothing but its own
            # outline - which at video size is a rectangle drawn on somebody's
            # forehead. The hand in front is always the darker of the two;
            # that is true of real hands and it is what makes this read.
            skin_ = (_blend(COL["skin"],
                            INK, float(THEME.get("hand_shade") or 0.17))
                     if tube else P['white'])
            for i, (fx, fy, wd, up) in enumerate(_h):
                _hand_over(d, hx_ + fx * rr_, hy2_ + fy * rr_, rr_,
                           f"{seed}hd{i}", skin_, lw, w=wd, up=up)
        OVER(_palms)
    elif pose == 'cringe':
        # Shoulders up, both hands half-raised, palms out. The near-shrug that
        # means "please stop". The hands stay LOW - up by the ears is surrender,
        # and this is embarrassment.
        #
        # Folding INWARD is what makes it embarrassment rather than a shrug,
        # so the arms come in as the shoulders go up, and then it holds. A
        # cringe that keeps moving is a man being electrocuted.
        _cg = act if act is not None else 1.0
        _cg = _cg * _cg * (3.0 - 2.0 * _cg)
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay),
               (sx + sg * (88 - 14 * _cg) * s * ext, ay + (26 - 10 * _cg) * s),
               (sx + sg * (128 - 26 * _cg) * s * ext,
                ay - (92 + 14 * _cg) * s)], lw, f"{seed}cg{k}",
              "shirt", hand=True)
    elif pose == 'celebrate':
        # Both arms straight up in a V. The single most readable happy body
        # there is, and it works at any size, in any style, from behind.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 98 * s * ext, ay - 54 * s),
               (sx + sg * 156 * s * ext, ay - 172 * s)], lw, f"{seed}cb{k}",
              "shirt", hand=True)
    elif pose == 'shrug':
        # Forearms out low and open, elbows pinned to the ribs. Arms flung wide
        # is a different gesture entirely - that one is exasperation.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 52 * s * ext, ay + 58 * s),
               (sx + sg * 104 * s * ext, ay + 26 * s)], lw, f"{seed}sg{k}",
              "shirt", hand=True)
    elif pose == 'freeze':
        # Arms locked dead straight against the sides. Doing nothing is a pose,
        # and it only reads if it is stiffer than a person could stand by
        # accident - the give in the default arms is what makes them look alive.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 46 * s * ext, ay + 30 * s),
               (sx + sg * 46 * s * ext, ay + 134 * s)], lw, f"{seed}fz{k}",
              "shirt", hand=True)
    elif pose == 'typing':
        # Both hands forward and together over a keyboard. The keyboard is the
        # read: two arms held out in front of an empty room is sleepwalking.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 92 * s * ext, ay + 44 * s),
               (sx + (46 + sg * 40) * s, ay + 92 * s)], lw, f"{seed}ty{k}",
              "shirt", hand=True)
        # The elbows have to clear the torso. Its silhouette is 44s of
        # half-width and anything bent inside that is an arm nobody can see -
        # the first version came out as a person wearing a keyboard for a belt.
        PROP(lambda: (wedge(d, sx - 46 * s, ay + 104 * s, sx + 142 * s,
                            ay + 134 * s, (58, 58, 68), lw * 0.7, seed + 'kb'),
                      [stroke(d, [(sx - 32 * s + i * 26 * s, ay + 112 * s),
                                  (sx - 32 * s + i * 26 * s, ay + 126 * s)],
                              lw * 0.40, f"{seed}kk{i}", fill=(160, 162, 170))
                       for i in range(7)]))
    elif pose == 'posing':
        # Hand on the hip, other arm up behind the head. Studied, and meant to
        # be - this is the body language of somebody who knows the camera is on.
        L([(sx, ay), (sx - 78 * s * ext, ay + 44 * s), (sx - 30 * s * ext, ay + 88 * s)],
          lw, seed + 'ps1', "shirt", hand=True)
        L([(sx, ay), (sx + 110 * s * ext, ay - 24 * s), (sx + 88 * s, ay - 106 * s)],
          lw, seed + 'ps2', "shirt", hand=True)
    elif pose == 'makeup':
        # One hand up at the cheek with something small in it. The other stays
        # down, because both hands at the face is `hideface`.
        L([(sx, ay), (sx + 104 * s * ext, ay + 4 * s), (sx + 78 * s, ay - 70 * s)],
          lw, seed + 'mk1', "shirt", hand=True)
        L([(sx, ay), (sx - 68 * s * ext, ay + 58 * s), (sx - 80 * s * ext, ay + 124 * s)],
          lw, seed + 'mk2', "shirt", hand=True)
        if not _held_fn:
            _held_fn = HELD['brush']
        HOLD(sx + 84 * s, ay - 84 * s)
    elif pose == 'hair':
        # Both hands up in it. Elbows wide, which is the difference between
        # doing your hair and holding your head.
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 96 * s * ext, ay - 44 * s),
               (sx + sg * 44 * s, sho - r * 1.30)], lw, f"{seed}hr{k}",
              "shirt", hand=True)
    elif pose == 'headphones':
        # Hands at the ears, cups over them. The cups do the work: hands beside
        # a head with nothing in them is somebody with a headache.
        hy_ = sho - r * 0.94
        for sg, k in ((-1, 1), (1, 2)):
            L([(sx, ay), (sx + sg * 104 * s * ext, ay - 20 * s),
               (sx + sg * 78 * s, hy_ + r * 0.14)], lw, f"{seed}hp{k}", "shirt")
        def _cans(hx_, hy2_, rr_):
            # The cups sit OUTSIDE the head outline. Inside it they are two
            # dark shapes on dark hair, which is nothing at all; crossing the
            # edge is what makes them read as something worn over the top.
            stroke(d, mouth_arc(hx_, hy2_ - rr_ * 0.96, rr_ * 1.02, -rr_ * 0.26),
                   lw * 1.6, seed + 'hb', fill=(64, 62, 74))
            for sg in (-1, 1):
                blob(d, wob_ellipse(hx_ + sg * rr_ * 0.98, hy2_ - rr_ * 0.06,
                                    rr_ * 0.26, rr_ * 0.40, f"{seed}hc{sg}"),
                     (64, 62, 74), lw * 0.9, f"{seed}hc{sg}")
        OVER(_cans)
    elif pose == 'mirror':
        # Leaning in towards something just off to one side, one hand out flat
        # against it. What they are looking at is not in the shot; the reach is.
        L([(sx, ay), (sx + 88 * s * ext, ay - 6 * s), (sx + 148 * s * ext, ay - 42 * s)],
          lw, seed + 'mr1', "shirt", hand=True)
        L([(sx, ay), (sx - 58 * s * ext, ay + 64 * s), (sx - 34 * s * ext, ay + 118 * s)],
          lw, seed + 'mr2', "shirt", hand=True)
        # and the mirror itself, because a figure reaching out towards nothing
        # is the `point` pose with worse posture
        PROP(lambda: (blob(d, wob_ellipse(sx + 200 * s * ext, ay - 44 * s,
                                          42 * s, 100 * s, seed + 'mrf'),
                           (206, 220, 226), lw * 1.2, seed + 'mrf'),
                      stroke(d, [(sx + 180 * s * ext, ay - 100 * s),
                                 (sx + 212 * s * ext, ay + 6 * s)],
                             lw * 0.6, seed + 'mrg', fill=(242, 249, 251))))
    elif _held_fn:
        # Standing, with something in the hand. The carrying arm comes UP and
        # forward - an object at the end of an arm hanging by the hip sits
        # behind the leg at 9:16 and reads as nothing at all. This is why there
        # is no `stand_holding_phone` pose: the arm changes, the pose does not.
        L([(sx, ay), (sx + 62 * s * ext, ay + 58 * s), (sx + 52 * s * ext, ay - 4 * s)],
          lw, seed + 'ar1', "shirt", hand=True)
        L([(sx, ay), (sx - 70 * s * ext, ay + 56 * s), (sx - 84 * s * ext, ay + 126 * s)],
          lw, seed + 'ar2', "shirt", hand=True)
        HOLD(sx + 62 * s * ext, ay - 32 * s)
    else:
        L([(sx, ay), (sx - 70 * s * ext, ay + 56 * s), (sx - 84 * s * ext, ay + 126 * s)],
          lw, seed + 'ar1', "shirt", hand=True)
        L([(sx, ay), (sx + 70 * s * ext, ay + 56 * s), (sx + 84 * s * ext, ay + 126 * s)],
          lw, seed + 'ar2', "shirt", hand=True)

    # A pose that set its own arms and never said where the carrying hand went
    # still has to put the object SOMEWHERE, or `[hold] phone` would silently
    # do nothing on half the poses. At their side is the honest answer.
    if _held_fn and HAND[0] is None:
        HOLD(sx + 88 * s * ext, ay + 116 * s)

    finish_head(sx, sho - r * 0.94)


# ----------------------------------------------------------------- scenery
def tuft(d, x, y, h, seed, col=None):
    r = _rng(seed)
    col = col or P['grassdk']
    for i in range(r.randint(4, 6)):
        f = (i / 5.0 - 0.5)
        stroke(d, [(x + f * h * 0.5, y),
                   (x + f * h * 0.9 + r.uniform(-h * .1, h * .1), y - h * r.uniform(.55, 1.0))],
               max(2, h * 0.07), f"{seed}{i}", amp=h * 0.02,
               fill=None if THEME["grass"] == "ink" else col)


def tree(d, x, ytop, ybot, w, seed):
    blob(d, jpts([(x - w / 2, ybot), (x - w * 0.36, ytop), (x + w * 0.36, ytop),
                  (x + w / 2, ybot), (x - w / 2, ybot)], seed, w * 0.05, 3)[:-1],
         P['bark'], max(3, w * 0.10), seed)


def band(a, y0, y1, col):
    a[max(0, int(y0)):max(0, int(y1)), :] = col


# ----------------------------------------------------------------- backgrounds
_bg_cache = _Cache(20)


def _uh():
    """Vertical unit for prop sizing. In portrait the frame is much taller than
    it is wide, so sizing props off RH would stretch every object; sizing them
    off a 16:9-shaped unit keeps a chair looking like a chair in both formats."""
    return RH if not PORTRAIT else RW * 0.5625


_bg_deco_cache = _Cache(24)


def _decorate(im, kind, night):
    """The loose marks a person doodles into empty background: a dash, a dot, a
    little arc. Flat colour with nothing in it reads as unfinished, and this is
    the cheapest thing that fixes it."""
    d = ImageDraw.Draw(im)
    # measure the picture, do not ask the module what size it thinks it is -
    # the editor can be drawing a swatch on another thread and have moved the
    # format out from under us between the copy and this line
    w, h = im.size
    r = _rng(f"deco{kind}{w}{h}")
    lo = (255, 255, 255) if night else (0, 0, 0)
    u = (h if w > h else w * 0.5625) * 0.018
    for i in range(46):
        x, y = r.uniform(0, w), r.uniform(0, h)
        base = im.getpixel((min(w - 1, int(x)), min(h - 1, int(y))))
        col = tuple(int(a * 0.86 + b * 0.14) for a, b in zip(base, lo))
        w = max(2, u * 0.34)
        k = r.random()
        if k < 0.34:
            d.ellipse([x - u * .28, y - u * .28, x + u * .28, y + u * .28], fill=col)
        elif k < 0.67:
            stroke(d, [(x - u, y + u * .3), (x, y - u * .35), (x + u, y + u * .3)],
                   w, f"dq{i}", fill=col)
        else:
            stroke(d, [(x - u, y), (x + u, y - u * .2)], w, f"dl{i}", fill=col)


_grain = None


def grain(shape):
    """A fixed sheet of paper grain, the size of the output frame.

    Flat colour with nothing in it is the single loudest "a computer drew this"
    signal there is, and one tiling noise layer over the finished frame is the
    cheapest thing that answers it. Generated once and reused: it must not
    shimmer between frames, which is what per-frame noise would do, and it must
    not cost anything per frame either.
    """
    global _grain
    if _grain is None or _grain.shape[:2] != shape[:2]:
        r = np.random.default_rng(7)
        h, w = shape[:2]
        # coarse noise, smoothed up: per-pixel white noise reads as video
        # sensor noise, not as paper
        small = r.normal(0, 1.0, (max(2, h // 3), max(2, w // 3))).astype(np.float32)
        g = np.asarray(Image.fromarray(
            ((small - small.min()) / (np.ptp(small) + 1e-9) * 255).astype(np.uint8)
        ).resize((w, h), Image.BILINEAR), np.float32) / 255.0
        _grain = ((g - g.mean()) * 2.0)[..., None]
    return _grain


GRAIN = 0.0            # levels out of 255. 0 is clean, above 8 is dirt.
                       # This is the original grain, from long before the
                       # look pass. It kept its name; the look pass's one
                       # is FILM_GRAIN and they are no longer the same
                       # switch by accident.


# ------------------------------------------------------------------- punch
# One grade over every finished frame, in every style. This is the difference
# between art that looks like default colours and art that looks like somebody
# chose them - and doing it here rather than by retuning a hundred palette
# entries means one number changes the whole film.
#
# Three things happen, in this order, and each is doing a different job:
#
#   SAT       pulls colours away from grey. Weighted by how coloured a pixel
#             already is, so a red bus gets redder and the paper does NOT go
#             yellow - a flat saturation multiply tints every neutral in the
#             frame and is why "more saturation" usually looks worse.
#   CONTRAST  an S-curve about mid grey, not a linear stretch. Darks deepen,
#             lights lift, and the mid-tones - where the faces are - barely
#             move. A linear stretch would crush both ends instead.
#   SPLIT     shadows a touch cooler, highlights a touch warmer. It is the
#             smallest number here and it does the most: it is most of what
#             separates a graded picture from an ungraded one.
PUNCH = True
PUNCH_SAT = 1.16       # 1.0 = off. Past about 1.7 the sand goes acid.
PUNCH_CONTRAST = 0.22  # strength of the S-curve, 0 = off
PUNCH_SPLIT = 0.018    # how far shadows go cool and highlights warm
PUNCH_LIFT = 1.02      # a whisker of brightness back, contrast eats a little

_SC = None             # the S-curve, built once as a 256-entry lookup


def _scurve():
    global _SC
    if _SC is None:
        x = np.arange(256, dtype=np.float32) / 255.0
        # x + k*x*(1-x)*(2x-1): zero at 0, 0.5 and 1, so nothing clips and the
        # midpoint does not drift. Push is strongest a quarter of the way in.
        y = x + PUNCH_CONTRAST * x * (1.0 - x) * (2.0 * x - 1.0)
        y = np.clip(y * PUNCH_LIFT, 0, 1)
        _SC = (y * 255.0).astype(np.uint8)
    return _SC


def punch(a):
    """Saturation, contrast and a split tone, over a finished uint8 frame."""
    if not PUNCH:
        return a
    # Written per channel rather than with axis=2 reductions on purpose.
    # `np.abs(d).max(2)` on a 720p frame measured 42.7 ms - a reduction along
    # the last axis walks memory in the worst possible order. The same answer
    # from three np.maximum calls on the channel views is 4 ms, and this runs
    # on every single frame of every render, so it is worth the extra lines.
    f = a.astype(np.float32)
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    lum = R * 0.2126 + G * 0.7152 + B * 0.0722

    if PUNCH_SAT != 1.0:
        dR, dG, dB = R - lum, G - lum, B - lum
        chroma = np.maximum(np.maximum(np.abs(dR), np.abs(dG)), np.abs(dB))
        # Vibrance, not saturation. The muted colours - the beige wall, the
        # brown floor, the grey road, everything this art is mostly made of -
        # get the full lift; something already vivid gets much less, so a red
        # bus does not go neon while the room it drives past stays flat. That
        # is the difference between a picture with punch and one that has had
        # the saturation slider dragged.
        k = 1.0 + (PUNCH_SAT - 1.0) * (1.0 - 0.55 * np.clip(chroma * (1 / 70.0),
                                                            0, 1))
        # ...but hold the two ends. White paper must stay paper and the ink
        # must stay ink; tinting either is the fastest way to make a frame
        # look like a bad filter rather than a graded picture.
        k = 1.0 + (k - 1.0) * np.clip(np.minimum(lum, 255.0 - lum) * (1 / 22.0),
                                      0.0, 1.0)
        R = lum + dR * k
        G = lum + dG * k
        B = lum + dB * k

    if PUNCH_SPLIT:
        # Warm the light end, cool the dark end. Green is left alone, so the
        # picture never drifts magenta. Uses the luma we already have.
        t = (lum * (1 / 255.0) - 0.5) * (PUNCH_SPLIT * 510.0)
        R = R + t
        B = B - t

    out = np.empty(a.shape, np.uint8)
    out[..., 0] = np.clip(R, 0, 255)
    out[..., 1] = np.clip(G, 0, 255)
    out[..., 2] = np.clip(B, 0, 255)
    if PUNCH_CONTRAST:
        out = _scurve()[out]
    return out


def contact_shadow(target, cx, gy, w, dark=0.28, blocky=False):
    """A soft dark ellipse where something meets the ground.

    The cheapest trick in illustration, and the one this engine was missing.
    Without it every character and every prop is a cut-out laid on top of a
    picture - nothing tells the eye they are standing ON anything. One squashed
    ellipse under the feet is the whole of the fix.

    `target` is a PIL RGB image, or a numpy array for the pixel engine. The
    falloff is computed rather than drawn as nested ellipses: nested ellipses
    put the dark part in a tiny spot in the middle and the result measured as a
    0.6% smudge nobody could see.
    """
    if w < 3:
        return
    h = max(3.0, w * 0.22)
    x0, y0 = int(cx - w * 0.5), int(gy - h * 0.5)
    x1, y1 = int(cx + w * 0.5), int(gy + h * 0.5)
    arr = target if blocky else None
    W, H = (target.shape[1], target.shape[0]) if blocky else target.size
    ax0, ay0 = max(0, x0), max(0, y0)
    ax1, ay1 = min(W, x1), min(H, y1)
    if ax1 - ax0 < 2 or ay1 - ay0 < 2:
        return

    yy, xx = np.mgrid[ay0:ay1, ax0:ax1]
    nx = (xx - cx) / (w * 0.5)
    ny = (yy - gy) / (h * 0.5)
    dist = np.sqrt(nx * nx + ny * ny)
    a = np.clip(1.0 - dist, 0.0, 1.0) ** 1.5 * dark
    if blocky:                       # steps, not a ramp, or it is not pixel art
        a = np.round(a * 3) / 3
    a = a[..., None]

    if blocky:
        reg = arr[ay0:ay1, ax0:ax1].astype(np.float32)
        arr[ay0:ay1, ax0:ax1] = np.clip(reg * (1.0 - a), 0, 255).astype(np.uint8)
    else:
        reg = np.asarray(target.crop((ax0, ay0, ax1, ay1)), np.float32)
        target.paste(Image.fromarray(
            np.clip(reg * (1.0 - a), 0, 255).astype(np.uint8)), (ax0, ay0))


def ground_at(g, zoom):
    """Where the floor of a scene ends up once the camera has stood back.

    The same transform the drawing uses (Pen.gy in places.py), so a character
    and a chair are standing on the same line at any distance.
    """
    return 0.5 + (float(g) - 0.5) * float(zoom)


def _zoom_out(im, z):
    """Stand back from a scene that was painted rather than built.

    The picture is scaled to `z` and centred, and the gap around it is filled
    by repeating the edge rows and columns. On a banded scene that is exactly
    right - more sky above, more floor below - which is what these are.
    """
    W, H = im.size
    sw, sh = max(2, int(round(W * z))), max(2, int(round(H * z)))
    smooth = Image.NEAREST if THEME.get("engine") == "pixel" else Image.LANCZOS
    a = np.asarray(im.convert('RGB').resize((sw, sh), smooth), np.uint8)
    x0, y0 = (W - sw) // 2, (H - sh) // 2
    out = np.empty((H, W, 3), np.uint8)
    out[y0:y0 + sh, x0:x0 + sw] = a
    out[y0:y0 + sh, :x0] = a[:, :1]                  # left edge, held
    out[y0:y0 + sh, x0 + sw:] = a[:, -1:]            # right edge, held
    out[:y0] = out[y0:y0 + 1]                        # whole top row, held up
    out[y0 + sh:] = out[y0 + sh - 1:y0 + sh]         # and the bottom, down
    return Image.fromarray(out)


CROWD_MAX = 60
# How much of the crowd survives at each camera distance. See render_beat.
CROWD_FADE = {'far': 1.0, 'wide': 1.0, 'mid': 0.60, 'close': 0.32}


def crowd_into(im, kind, n, gy, seed='crowd', soft=1.0):
    """Fill a place with people who are only ever scenery.

    A crowd is not a cast. Nobody in here speaks, changes expression, blinks or
    is ever referred to - which is exactly why it can be drawn ONCE, straight
    into the background, and cached with it. Forty extra people then cost the
    same per frame as none, and the real cast walks about in front of them.

    They are placed by DEPTH rather than by position: each one gets a distance,
    and that distance sets how small it is, how high up the floor it stands and
    how much of the wall's colour has washed into it. Drawn furthest first, so
    the near ones overlap the far ones and the group reads as a crowd instead
    of a row.
    """
    n = max(0, min(int(n), CROWD_MAX))
    if n <= 0:
        return im
    r = random.Random(f"{seed}{kind}{n}{RW}")
    base_s = RH * CHAR_FRAC / 400.0
    people = []
    for i in range(n):
        # bunched toward the back: a crowd is mostly the people behind
        depth = r.random() ** 0.62
        people.append((depth, r.uniform(0.02, 0.98), r.random()))
    people.sort(key=lambda p: -p[0])           # furthest first

    # Drawn in four bands from back to front, and each band is faded into the
    # picture rather than stamped onto it. That fade is the whole illusion:
    # distance drains contrast long before it drains anything else, so the back
    # of the crowd goes soft, the front stays sharp, and the eye reads depth
    # instead of a wall of identical people. Four composites for any size of
    # crowd, because everything a band did not touch blends with itself.
    BANDS = 4
    out = im.copy()
    for bi in range(BANDS):
        lot, hit = bi / BANDS, (bi + 1) / BANDS
        here = [p for p in people if lot <= (1.0 - p[0]) < hit or
                (bi == BANDS - 1 and (1.0 - p[0]) >= hit)]
        if not here:
            continue
        layer = out.copy()
        d = ImageDraw.Draw(layer)
        for depth, x, roll in here:
            k = 0.78 - depth * 0.28            # near 0.78 .. far 0.50
            feet = (0.5 + (gy - 0.5) * k) * RH
            look = look_of(dict(
                body=('skirt' if roll < 0.34 else 'round' if roll < 0.46
                      else 'child' if roll < 0.54 else 'stick'),
                hair=('long' if roll < 0.30 else 'bald' if roll < 0.38
                      else 'curly' if roll < 0.52 else 'short'),
                haircol=int(roll * 977) % len(HAIRS),
                skin=int(roll * 613) % len(SKINS)))
            character(d, RW * x, feet, base_s * k * 0.72, 'stand', 'neutral',
                      int(roll * 1000), seed=f"c{depth:.4f}", look=look)
        # the furthest band is barely there; the nearest is solid
        a = 0.42 + 0.58 * ((bi + 1) / BANDS) ** 0.8
        out = Image.blend(out, layer, a * soft)
    return out


def bg_image(kind, tint=None, night=False, light='day', state='clean',
             zoom=1.0, crowd=0, crowdsoft=1.0):
    """Draw the scene, then let the style add its own marks on top.

    `zoom` under 1 is the camera standing further back: the place itself is
    drawn smaller and the frame shows more of it. See Pen.z in places.py.

    `light` and `state` are the scene variant - see vm/style_sketch/variants.py.
    They are applied to the finished picture rather than inside the drawing
    code for each room, so a variant works on every location we have and on
    every location added later without touching this function again.
    """
    # emergency and candlelight are dark rooms first, so they borrow the night
    # palette underneath before their own wash goes on top
    night = bool(night) or _var.dark_base(light)
    key = (kind, tint, night, light, state, RW, RH, THEME["name"], zoom,
           int(crowd or 0), round(float(crowdsoft), 2))
    if key in _bg_deco_cache:
        return _bg_deco_cache[key]

    if kind in _pl.PLACES:
        # A parts-built location: shell plus props, from one recipe, in
        # whichever engine is loaded. See vm/style_sketch/places.py.
        im = _pl.draw(kind, RW, RH, P, INK,
                      blocky=THEME.get("engine") == "pixel",
                      portrait=PORTRAIT, night=night, seed=f"{kind}{RW}",
                      zoom=zoom)
    elif zoom < 0.999:
        # The handful of scenes that are still painted rather than built out
        # of parts cannot be zoomed from the inside. Shrink the picture and
        # push its edge pixels outwards instead: these scenes are horizontal
        # bands - sky over ground, wall over floor - so repeating the top and
        # bottom rows genuinely extends them rather than smearing them.
        im = _zoom_out(bg_image(kind, tint, night, light, 'clean'), zoom)
    elif THEME.get("engine") == "pixel":
        im = Image.fromarray(_px.scene(kind, RW, RH, P, INK, night, tint))
    elif not THEME.get("decor") or kind in ('black', 'card', 'plain'):
        im = _bg_plain(kind, tint, night)
    else:
        im = _bg_plain(kind, tint, night).copy()
        _decorate(im, kind, night)

    # Only the MARKS go on here - ice, rubble, cracks, the waterline. The
    # colour wash is a separate pass over the finished frame (see finish), so
    # that the light of a room falls on the people standing in it as well.
    # The crowd goes on before the variant marks, so the flood water covers
    # their feet and the ice forms in front of them rather than behind.
    if crowd and kind not in ('card', 'plain', 'black'):
        im = crowd_into(im, kind, crowd,
                        ground_at(GROUND.get(kind, GROUNDY), zoom),
                        seed=f"{kind}{RW}", soft=crowdsoft)
    if _var.has_marks(state) and kind not in ('card', 'plain'):
        # the waterline and the rubble sit on the floor, and the floor has
        # moved if the camera stood back
        im = _var.apply(im, kind, light, state,
                        ground_at(GROUND.get(kind, GROUNDY), zoom),
                        blocky=THEME.get("engine") == "pixel",
                        seed=f"{kind}{RW}")
    _bg_deco_cache[key] = im
    return im


def _bg_plain(kind, tint=None, night=False):
    key = (kind, tint, night, RW, RH)
    if key in _bg_cache:
        return _bg_cache[key]

    if kind == 'black':
        base = Image.new('RGB', (RW, RH), (14, 14, 18))
        _bg_cache[key] = base
        return base

    a = np.zeros((RH, RW, 3), np.uint8)

    if kind in ('card', 'plain'):
        t1 = np.array(tint or (86, 128, 170), float)
        for y in range(RH):
            f = (y / RH) ** 1.2
            a[y, :] = (t1 * (1 - f * 0.55))
        base = Image.fromarray(a)
        d = ImageDraw.Draw(base)
        r = _rng('cardspecks')
        for i in range(90):
            x, y = r.uniform(0, RW), r.uniform(0, RH)
            d.ellipse([x, y, x + RW * .004, y + RW * .004], fill=(255, 255, 255, 40))
        _bg_cache[key] = base
        return base

    if kind == 'anatomy':
        a[:, :] = (238, 234, 220)
        base = Image.fromarray(a)
        _bg_cache[key] = base
        return base

    # ---------------- outdoor: sky / treeline / water / grass ----------------
    if kind in ('field', 'outside', 'forest'):
        UH = _uh()
        hz = int(RH * (0.46 if not PORTRAIT else 0.34))
        wl = int(hz + UH * 0.06)
        # Outdoors had no night at all: the bands were drawn from the daylight
        # palette whatever `night` said, so [scene field night] came out in
        # full sun. It was hidden for as long as nobody wrote it.
        if night:
            gr = _blend(P['grassdk'], P['nightfloor'], 0.45)
            gr2 = _blend(P['grassdk'], P['nightfloor'], 0.66)
            wt = P['nightsky']
        else:
            gr, gr2, wt = P['grass'], P['grass2'], P['water']
        band(a, 0, hz, gr)
        band(a, hz, wl, wt)
        band(a, wl, RH, gr2)
        base = Image.fromarray(a)
        d = ImageDraw.Draw(base)
        r = _rng('field' + str(RW))
        for i in range(5):
            x = RW * (0.06 + i * 0.21) + r.uniform(-RW * .03, RW * .03)
            tree(d, x, -UH * 0.02, hz * 0.94, RW * 0.035, f"tree{i}")
        tc = _blend(P['grassdk'], P['nightfloor'], 0.30) if night else None
        for i in range(14):
            x = r.uniform(0, RW)
            y = r.uniform(UH * 0.06, hz * 0.94)
            tuft(d, x, y, UH * 0.075, f"tg{i}", col=tc)
        for i in range(18):
            x = r.uniform(0, RW)
            y = r.uniform(wl + UH * 0.03, RH * 0.99)
            tuft(d, x, y, UH * 0.085, f"bg{i}", col=tc)
        sb = wl + UH * .30
        blob(d, jpts([(0, sb), (RW * .5, sb - UH * .02), (RW, sb + UH * .01),
                      (RW, sb + UH * .09), (0, sb + UH * .11), (0, sb)],
                     'shadowband', RW * .004, 4)[:-1], gr, 0, 'sb')
        _bg_cache[key] = base
        return base

    # ---------------- interiors ----------------
    # Furniture is anchored to the character's ground line, not to the frame,
    # so a desk stays at hip height whether the frame is 16:9 or 9:16.
    UH = _uh()
    gy = RH * GROUND.get(kind, GROUNDY)
    cs = RH * CHAR_FRAC / 400.0            # character scale at this format
    hz = int(gy - UH * 0.30)
    band(a, 0, hz, P['nightwall'] if night else P['wall'])
    band(a, hz, RH, P['nightfloor'] if night else P['floor'])
    base = Image.fromarray(a)
    d = ImageDraw.Draw(base)
    stroke(d, [(0, hz), (RW, hz)], max(3, RW * 0.003), 'hzline')
    lwm = max(3, RW * 0.0035)

    if kind == 'bed':
        _window(d, RW * .66, hz - UH * .34, RW * .95, hz - UH * .04, night, lwm, 'win')
        top = gy                              # the character sits on this surface
        wedge(d, RW * .01, top + UH * .10, RW * .56, top + UH * .30, P['wood'], lwm, 'bedbase')
        wedge(d, RW * .01, top - UH * .02, RW * .56, top + UH * .12,
              P['cloth2'] if night else P['white'], lwm, 'mattress')
        wedge(d, RW * .03, top - UH * .12, RW * .17, top - UH * .01, P['white'], lwm, 'pillow')
        wedge(d, RW * -.02, top - UH * .26, RW * .05, top + UH * .30, P['wood'], lwm, 'headboard')
        wedge(d, RW * .60, top + UH * .02, RW * .74, top + UH * .30, P['wood'], lwm, 'stand')

    elif kind == 'desk':
        _window(d, RW * .04, hz - UH * .34, RW * .27, hz - UH * .06, night, lwm, 'win')
        hip = gy - 150 * cs                   # desk meets the character at the hip
        wedge(d, RW * .36, hip - UH * .40, RW * .57, hip - UH * .10, P['paper'], lwm, 'poster')
        blob(d, jpts([(RW * .39, hip - UH * .13), (RW * .46, hip - UH * .31),
                      (RW * .54, hip - UH * .13), (RW * .39, hip - UH * .13)],
                     'postermtn', RW * .004, 3)[:-1], P['purple'], lwm * .8, 'postermtn')

    else:  # living
        _window(d, RW * .04, hz - UH * .34, RW * .25, hz - UH * .06, night, lwm, 'win')
        wedge(d, RW * .42, hz - UH * .32, RW * .60, hz - UH * .10, P['wood'], lwm, 'frame')
        wedge(d, RW * .435, hz - UH * .305, RW * .585, hz - UH * .115, P['paper'], lwm * .7, 'framein')
        blob(d, jpts([(RW * .445, hz - UH * .12), (RW * .50, hz - UH * .25),
                      (RW * .555, hz - UH * .12), (RW * .445, hz - UH * .12)],
                     'pic', RW * .004, 3)[:-1], P['green'], lwm * .8, 'pic')
        blob(d, wob_ellipse(RW * .465, hz - UH * .265, RW * .014, RW * .014, 'sun'),
             P['yellow'], lwm * .7, 'sun')
        bot = gy                              # couch sits on the character's floor
        wedge(d, RW * .02, bot - UH * .30, RW * .40, bot - UH * .14, P['cloth'], lwm, 'couchback')
        wedge(d, RW * .02, bot - UH * .18, RW * .40, bot, P['cloth'], lwm, 'couch')
        for i in range(2):
            x0 = RW * (.05 + i * .16)
            wedge(d, x0, bot - UH * .17, x0 + RW * .14, bot - UH * .07, P['cloth'],
                  lwm * .7, f'cush{i}')

    _bg_cache[key] = base
    return base


def _window(d, x0, y0, x1, y1, night, lwm, seed):
    wedge(d, x0, y0, x1, y1, P['nightsky'] if night else P['sky'], lwm, seed)
    stroke(d, [((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], lwm, seed + 'v')
    stroke(d, [(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], lwm, seed + 'h')
    if night:
        blob(d, wob_ellipse(x0 + (x1 - x0) * .72, y0 + (y1 - y0) * .28,
                            (x1 - x0) * .11, (x1 - x0) * .11, seed + 'moon'),
             (244, 242, 220), lwm * .7, seed + 'moon')


_fg_cache = _Cache(8)


def has_fg(kind, state='clean'):
    """Does anything at all belong in front of the character here?

    Compositing a fully transparent layer over every frame of every beat is a
    full-frame RGBA blend that changes nothing, so it is worth asking first.
    """
    return kind == 'desk' or state == 'flood'


def fg_image(kind, night, state='clean'):
    """Props that belong in front of the character (the desk he sits behind).

    Standing water lives here too, and has to: painted only on the background,
    a flood puts everyone on top of the sea. The surface needs to cross their
    shins, which means drawing it after they are on screen.
    """
    key = (kind, night, state, RW, RH)
    if key in _fg_cache:
        return _fg_cache[key]
    lay = Image.new('RGBA', (RW, RH), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    UH = _uh()
    lwm = max(3, RW * 0.0035)
    if kind == 'desk':
        gy = RH * GROUND.get('desk', GROUNDY)
        cs = RH * CHAR_FRAC / 400.0
        hip = gy - 150 * cs
        wedge(d, RW * .14, hip - UH * .22, RW * .36, hip, (60, 62, 74), lwm, 'laptop')
        wedge(d, RW * .04, hip, RW * .96, hip + UH * .055, P['wood'], lwm, 'desktop')
        wedge(d, RW * .10, hip + UH * .055, RW * .15, RH * .99, P['wood'], lwm, 'leg1')
        wedge(d, RW * .85, hip + UH * .055, RW * .90, RH * .99, P['wood'], lwm, 'leg2')
        wedge(d, RW * .60, hip - UH * .07, RW * .66, hip, P['white'], lwm, 'mug')
    water = _var.foreground((RW, RH), kind, state=state,
                            ground=GROUND.get(kind, GROUNDY), seed=f"{kind}{RW}")
    if water is not None:
        lay = Image.alpha_composite(lay, water)
    _fg_cache[key] = lay
    return lay


# ----------------------------------------------------------------- diagrams
# ------------------------------------------------------------- chart colours
# Diagrams and cards are not rooms. A room wants a muted wall you can stand a
# character in front of; a chart wants to be read across a phone screen in a
# second. These are deliberately loud, and deliberately ordered - the first two
# are the pair a comparison uses, so "before and after" is always the same two
# colours in every video.
CHART = [
    (240, 92, 76),      # red      - the bad number, the after
    (72, 178, 214),     # blue     - the good number, the before
    (250, 196, 62),     # yellow   - the highlight
    (126, 200, 122),    # green
    (186, 132, 224),    # purple
    (250, 146, 70),     # orange
    (94, 208, 190),     # teal
    (238, 130, 170),    # pink
]
CARD_INK = (250, 249, 244)
# The card colours a chart and an object are previewed on. These are the first
# and fourth of the parser's TINTS - copied rather than imported, because the
# renderer must not depend on the parser.
SWATCH_TINT = (52, 60, 104)
SWATCH_TINT2 = (86, 54, 54)
CARD_BG = (26, 24, 32)


def chart_col(i):
    return CHART[int(i) % len(CHART)]


def diagram(d, kind, t, idx, label=None, rng=None):
    cx, cy = RW // 2, int(RH * 0.46)
    U = RH
    if kind == 'brain':
        hx = cx - RW * 0.09
        BR = U * 0.26
        blob(d, wob_ellipse(hx, cy, BR * 1.10, BR * 0.84, 'brainmass'),
             P['brain'], max(4, U * .008), 'brainmass')
        for row in range(4):
            yy = cy - BR * 0.52 + row * BR * 0.35
            span = BR * 0.92 * math.sqrt(max(0.08, 1 - ((yy - cy) / (BR * 0.84)) ** 2))
            xx = hx - span
            while xx < hx + span - BR * 0.26:
                stroke(d, [(xx, yy), (xx + BR * .13, yy - BR * .13), (xx + BR * .26, yy)],
                       max(3, U * .006), f"g{row}{int(xx)}")
                xx += BR * 0.28
        stroke(d, [(hx, cy - BR * .80), (hx + BR * .16, cy + BR * .70)],
               max(4, U * .007), 'sulcus')
        blob(d, wob_ellipse(hx - BR * .72, cy + BR * .66, BR * .32, BR * .24, 'cereb'),
             P['brain'], max(4, U * .007), 'cereb')
        alive = max(0.0, 1.0 - t)
        for i in range(14):
            if i / 14.0 > alive:
                continue
            ang = i * 0.85 + idx * 0.2 / fscale()
            px = hx + math.cos(ang) * BR * 0.72
            py = cy + math.sin(ang * 1.4) * BR * 0.5
            rad = U * .006 + U * .008 * abs(math.sin(idx * .36 / fscale() + i))
            d.ellipse([px - rad, py - rad, px + rad, py + rad], fill=P['blue'])
        d.text((cx + RW * .14, cy - U * .18), "YOUR BRAIN", font=cfont(64), fill=INK)

    elif kind == 'clockface':
        R = U * 0.28
        blob(d, wob_ellipse(cx, cy, R, R, 'clock'), P['white'], max(5, U * .010), 'clock')
        for k in range(12):
            aa = math.radians(k * 30)
            x = cx + math.cos(aa) * R * .82
            y = cy + math.sin(aa) * R * .82
            rr_ = U * .008
            d.ellipse([x - rr_, y - rr_, x + rr_, y + rr_], fill=INK)
        ang = -90 + t * 360 * 3
        stroke(d, [(cx, cy), (cx + math.cos(math.radians(ang)) * R * .58,
                              cy + math.sin(math.radians(ang)) * R * .58)],
               max(6, U * .011), 'hh')
        stroke(d, [(cx, cy), (cx + math.cos(math.radians(ang * 12)) * R * .78,
                              cy + math.sin(math.radians(ang * 12)) * R * .78)],
               max(4, U * .008), 'mh', fill=P['red'])

    elif kind == 'meter':
        bx0, bx1 = cx - RW * .30, cx + RW * .30
        by = cy
        h = U * .045
        wedge(d, bx0, by - h, bx1, by + h, (54, 56, 66), max(4, U * .008), 'mtr')
        # rng = (start, end) from the script. With none given the meter drains
        # 100 to 5, which is the right story for WILLPOWER and the wrong one for
        # anything that climbs.
        a, b_ = rng if rng else (100.0, 5.0)
        val = a + (b_ - a) * t
        # the bar can only be full; the number keeps going, so 200% reads as a
        # full bar and the figure that says why
        frac = max(0.0, min(1.0, val / 100.0))
        col = P['green'] if val <= 60 else (P['yellow'] if val <= 110 else P['red'])
        if not rng:                       # the old draining meter kept its colours
            col = P['green'] if frac > .6 else (P['yellow'] if frac > .3 else P['red'])
        if frac > 0.001:
            wedge(d, bx0 + h * .2, by - h * .7, bx0 + (bx1 - bx0) * frac, by + h * .7,
                  col, 0, 'mtrfill')
        cap = (label or "WILLPOWER").upper()
        d.text((bx0, by - h - U * .085), cap, font=cfont(62), fill=INK)
        pct = f"{val:.0f}%" if abs(val - round(val)) < .05 else f"{val:.1f}%"
        pw = d.textlength(pct, font=cfont(54))
        d.text((bx1 - pw, by - h - U * .080), pct, font=cfont(54), fill=P['red'])

    elif kind in MED_DIAGRAMS:
        _med_diagram(d, kind, t, idx, label, rng, cx, cy, U)

    elif kind in GYM_DIAGRAMS:
        _gym_diagram(d, kind, t, idx, label, rng, cx, cy, U)

    elif kind in NOSE_DIAGRAMS:
        _nose_diagram(d, kind, t, idx, label, rng, cx, cy, U)

    else:
        _body_diagram(d, kind, t, idx, label, rng, cx, cy, U)


# ----------------------------------------------------------------- the nose
# Three pictures for one fact almost nobody knows about their own body: you are
# not breathing through both nostrils. One is doing most of the work, they swap
# over every few hours, and you have never once noticed.
NOSE_DIAGRAMS = ('nasalcycle', 'turbinate', 'nosetest')


def _nose_diagram(d, kind, t, idx, label, rng, cx, cy, U):
    lw = max(4, U * .008)
    SAFE = 0.735                      # the caption bar starts at 0.782

    def cap(txt, y=0.06, col=None, sz=58):
        f = cfont(sz)
        w = d.textlength(str(txt), font=f)
        d.text((RW / 2 - w / 2, RH * y), str(txt), font=f, fill=col or INK)

    def mid(txt, x, y, sz=36, col=None):
        f = cfont(int(sz))
        w = d.textlength(str(txt), font=f)
        d.text((x - w / 2, y - sz * 0.6), str(txt), font=f, fill=col or INK)

    FLESH = (236, 186, 178)
    SWELL = (206, 116, 116)

    # ---------------------------------------------------------- nasalcycle
    if kind == 'nasalcycle':
        # The two passages, seen from the front, with the swelling crossing
        # from one to the other over the length of the line. The SWAP is the
        # whole thing, so it happens on screen rather than being described -
        # and it happens slowly, because it takes hours in real life and a
        # snap would read as a switch being flicked.
        cap(label or "ONE SIDE IS DOING THE WORK")
        sw = _ease(max(0.0, min(1.0, (t - 0.25) / 0.5)))    # 0 = left open
        for i, sg in enumerate((-1, 1)):
            x = cx + sg * RW * 0.17
            top, bot = RH * 0.215, RH * 0.475
            # the passage
            wedge(d, x - RW * .075, top, x + RW * .075, bot, (250, 244, 238),
                  lw, f'np{i}')
            # the erectile tissue, swelling in from the outer wall
            fill = (1.0 - sw) if sg > 0 else sw
            wd = RW * .132 * (0.14 + 0.80 * fill)
            xs = x - sg * RW * .075
            blob(d, [(xs, top + U * .01),
                     (xs + sg * wd, top + U * .06),
                     (xs + sg * wd * 1.06, (top + bot) / 2),
                     (xs + sg * wd, bot - U * .06),
                     (xs, bot - U * .01)],
                 _blend(FLESH, SWELL, fill), lw * .8, f'nt{i}')
            open_ = 1.0 - fill
            _air(d, x + sg * RW * .01, bot + U * .015, U * .085, open_,
                 f'nc{i}', dx=0.0, dy=1.0, n=3)
            mid("LEFT" if sg < 0 else "RIGHT", x, RH * 0.165, 34)
            mid("OPEN" if open_ > 0.5 else "BLOCKED", x, RH * 0.585, 32,
                (74, 132, 96) if open_ > 0.5 else (180, 80, 76))
        # the day strip: the same swap, six times, so it reads as a rhythm
        y = RH * 0.685
        x0, x1 = RW * 0.14, RW * 0.86
        n = 6
        for k in range(n):
            xa = x0 + (x1 - x0) * k / n
            xb = x0 + (x1 - x0) * (k + 1) / n
            on = (k % 2 == 0)
            wedge(d, xa, y - U * .038, xb - RW * .004, y,
                  (128, 168, 196) if on else (226, 176, 172), lw * .5,
                  f'nd{k}')
            mid("L" if on else "R", (xa + xb) / 2, y - U * .019, 26,
                P['white'])
        mid("ABOUT EVERY FOUR HOURS, ALL DAY", cx, RH * SAFE, 30,
            (74, 70, 78))
        return

    # ------------------------------------------------------------ turbinate
    if kind == 'turbinate':
        # A cross-section, because the mechanism is invisible from outside and
        # the answer to 'why would it do that' is a piece of tissue nobody
        # knows they have.
        cap(label or "IT SWELLS ON PURPOSE")
        top, bot = RH * 0.245, RH * 0.625
        # A head around it, because two trapezoids on their own read as a
        # crate. The cross-section only means anything once you can see it is
        # inside somebody's face.
        blob(d, wob_ellipse(cx, (top + bot) / 2, RW * .40,
                            (bot - top) / 2 + U * .075, 'thead'),
             (246, 214, 190), lw, 'thead')
        # the septum, down the middle
        wedge(d, cx - RW * .012, top, cx + RW * .012, bot, (238, 228, 216),
              lw, 'sept')
        for i, sg in enumerate((-1, 1)):
            ox = cx + sg * RW * .015
            wall = cx + sg * RW * .30
            blob(d, [(ox, top), (wall, top + U * .04),
                     (wall + sg * RW * .02, (top + bot) / 2),
                     (wall, bot - U * .04), (ox, bot)],
                 (250, 244, 238), lw, f'cav{i}')
            # three turbinate shelves down the outer wall - the real shape,
            # and the reason a nose is not a tube
            fill = (1.0 - _ease(t)) if sg > 0 else _ease(t)
            for k in range(3):
                sy = top + (bot - top) * (0.22 + k * 0.26)
                reach = RW * .21 * (0.30 + 0.74 * fill) * (1.0 - k * 0.12)
                blob(d, [(wall, sy - U * .05), (wall - sg * reach, sy - U * .03),
                         (wall - sg * reach * 1.04, sy + U * .03),
                         (wall, sy + U * .06)],
                     _blend(FLESH, SWELL, fill), lw * .8, f'tb{i}{k}')
            _air(d, ox + sg * RW * .10, top + U * .02, U * .16,
                 1.0 - fill, f'tf{i}', dx=0.0, dy=1.0, n=2)
        mid("SEPTUM", cx, RH * 0.215, 28, (120, 116, 122))
        if t > 0.55:
            mid("blood fills it, and the gap closes", cx, RH * SAFE, 32,
                (74, 70, 78))
        return

    # ------------------------------------------------------------- nosetest
    if kind == 'nosetest':
        # The one card in this pack that must NOT move.
        #
        # Same rule as the blind-spot card: the reveal belongs to the viewer's
        # own body, and if the picture animates it is the video doing the
        # trick instead of them. So this holds perfectly still for its whole
        # length, and the only thing that changes on screen is nothing.
        cap(label or "DO IT NOW", y=0.075, sz=66)
        mid("Cover one nostril.", cx, RH * 0.245, 42)
        mid("Breathe. Then swap.", cx, RH * 0.325, 42)
        # Two short lines rather than one long one. In the 9x16 cut a
        # fifty-character line runs off both edges, and this card is the one
        # the whole video hangs on.
        for i, (sg, name) in enumerate(((-1, "LEFT"), (1, "RIGHT"))):
            x = cx + sg * RW * 0.21
            _ic_nose(d, x, RH * 0.50, U * 0.13, None)
            if sg < 0:
                # A finger pressed across it. The first version was a plain
                # beige bar and read as a censor strip - what makes a finger
                # is the rounded end and the nail on it.
                fy = RH * 0.50 + U * .03
                stroke(d, [(x + U * .30, fy + U * .05), (x + U * .10, fy)],
                       U * .052, 'fng', fill=(238, 200, 168))
                blob(d, wob_ellipse(x + U * .10, fy, U * .034, U * .030,
                                    'fngt'), (238, 200, 168), lw * .7, 'fngt')
                blob(d, wob_ellipse(x + U * .115, fy - U * .006, U * .018,
                                    U * .015, 'fngn'), (250, 230, 214),
                     lw * .4, 'fngn')
            else:
                _air(d, x + U * .10, RH * 0.50 + U * .03, U * .26, 1.0,
                     'ntair', dx=1.0, dy=0.10, n=3)
            mid(name, x, RH * 0.625, 36)
        mid("One of them is easier.", cx, RH * (SAFE - 0.045), 34,
            (74, 70, 78))
        mid("That is the side doing the work.", cx, RH * SAFE, 34,
            (74, 70, 78))
        return


# ------------------------------------------------------------- the gym
# Six pictures a training video argues with. Every one of them draws itself
# while the line is spoken over it, and every one is making a CLAIM rather
# than showing a fact - a plateau you watch flatten is an argument, and a
# flat line already drawn is a graph.
GYM_DIAGRAMS = ('strength', 'calories', 'protein', 'zones', 'recovery',
                'sets')


def _gym_diagram(d, kind, t, idx, label, rng, cx, cy, U):
    lw = max(4, U * .008)
    SAFE = 0.735                      # nothing readable below this - see above

    def cap(txt, y=0.06, col=None, sz=58):
        f = cfont(sz)
        w = d.textlength(str(txt), font=f)
        d.text((RW / 2 - w / 2, RH * y), str(txt), font=f, fill=col or INK)

    def mid(txt, x, y, sz=36, col=None):
        f = cfont(int(sz))
        w = d.textlength(str(txt), font=f)
        d.text((x - w / 2, y - sz * 0.6), str(txt), font=f, fill=col or INK)

    # ------------------------------------------------------------ strength
    if kind == 'strength':
        # The curve AND the plateau in one picture, because they are one
        # argument: the reason the early weeks feel like magic is the same
        # reason the later ones feel like nothing.
        cap(label or "WHY IT STOPS WORKING")
        x0, x1 = RW * 0.10, RW * 0.92
        y0, y1 = RH * 0.665, RH * 0.24
        stroke(d, [(x0, y0), (x1, y0)], lw * .8, 'sxa', fill=(150, 146, 140))
        stroke(d, [(x0, y0), (x0, y1)], lw * .8, 'sya', fill=(150, 146, 140))
        n = 40
        pts = []
        for k in range(int(n * t) + 1):
            f = k / float(n)
            # steep, then a knee, then almost nothing. 1 - e^-x, squashed.
            v = 1.0 - math.exp(-3.4 * f)
            pts.append((x0 + (x1 - x0) * f, y0 - (y0 - y1) * v * 0.92))
        if len(pts) > 1:
            stroke(d, pts, lw * 1.8, 'scv', fill=(196, 74, 62))
        if t > 0.30:
            mid("NEWBIE GAINS", x0 + (x1 - x0) * 0.20, y0 - (y0 - y1) * 0.20,
                34, (72, 68, 76))
        if t > 0.72:
            kx = x0 + (x1 - x0) * 0.52
            stroke(d, [(kx, y1), (kx, y0)], lw * .6, 'skn',
                   fill=(170, 166, 160))
            # below the curve, not on it - the label was printing through the
            # one line the whole picture is about
            mid("THE PLATEAU", x0 + (x1 - x0) * 0.77, y0 - (y0 - y1) * 0.40,
                38, (196, 74, 62))
            mid("same work, nothing back",
                x0 + (x1 - x0) * 0.77, y0 - (y0 - y1) * 0.40 + U * .046, 26,
                (72, 68, 76))
        mid("WEEKS", (x0 + x1) / 2, y0 + U * .062, 30, (120, 116, 112))
        return

    # ------------------------------------------------------------ calories
    if kind == 'calories':
        # Two columns and the GAP between them. The gap is the whole subject,
        # so it is drawn as a thing rather than left as empty space.
        cap(label or "IN AND OUT")
        a, b_ = rng if rng else (2600.0, 2100.0)
        base = RH * 0.70
        top = RH * 0.26
        hi = max(a, b_) or 1.0
        for i, (name, val, col) in enumerate((("IN", a, (214, 132, 60)),
                                              ("OUT", b_, (96, 156, 116)))):
            f = max(0.0, min(1.0, t * 2.2 - i * 0.5))
            x = RW * (0.26 + i * 0.34)
            h = (base - top) * (val / hi) * _ease(f)
            wedge(d, x - RW * .095, base - h, x + RW * .095, base, col, lw,
                  f'cal{i}')
            if f > 0.6:
                mid(name, x, base - U * .048, 40, P['white'])
                mid(f"{val:,.0f}", x, base - h - U * .038, 42, col)
        if t > 0.86 and a != b_:
            gap = abs(a - b_)
            word = "surplus" if a > b_ else "deficit"
            mid(f"{gap:,.0f} a day {word}", cx, RH * 0.165, 40, (196, 74, 62))
        return

    # ------------------------------------------------------------- protein
    if kind == 'protein':
        # A day's worth, built out of actual food rather than a number. The
        # point of the picture is how much of it that turns out to be.
        cap(label or "WHAT A DAY LOOKS LIKE")
        items = [("4 eggs", 24), ("chicken breast", 31), ("greek yoghurt", 17),
                 ("a shake", 25), ("beef mince", 26), ("tin of tuna", 27)]
        target = 150
        base = RH * 0.60
        x0, x1 = RW * 0.10, RW * 0.92
        total = 0
        for i, (name, g) in enumerate(items):
            f = max(0.0, min(1.0, t * (len(items) + 0.6) - i))
            if f <= 0:
                continue
            fx0 = x0 + (x1 - x0) * total / float(target)
            total += g
            fx1 = x0 + (x1 - x0) * total / float(target)
            fx1 = fx0 + (fx1 - fx0) * _ease(f)
            wedge(d, fx0, base - U * .13, fx1, base, chart_col(i), lw * .8,
                  f'pr{i}')
            if f > 0.7:
                mid(f"{g}g", (fx0 + fx1) / 2, base - U * .052, 30, P['white'])
                mid(name, (fx0 + fx1) / 2,
                    base - U * (.20 + .06 * (i % 2)), 25, (72, 68, 76))
        stroke(d, [(x1, base - U * .19), (x1, base + U * .02)], lw * 1.2,
               'ptg', fill=(196, 74, 62))
        mid(f"{target}g", x1 - U * .05, base - U * .225, 36, (196, 74, 62))
        return

    # --------------------------------------------------------------- zones
    if kind == 'zones':
        # Five bands and a needle climbing through them. The labels matter
        # more than the numbers - almost nobody knows what zone two is for.
        cap(label or "WHERE YOUR HEART IS")
        bands = [("EASY", "you could hold a conversation", (128, 176, 208)),
                 ("STEADY", "most of the work lives here", (120, 176, 128)),
                 ("TEMPO", "comfortably hard", (222, 190, 84)),
                 ("HARD", "minutes, not hours", (222, 138, 72)),
                 ("MAX", "seconds", (204, 74, 66))]
        x0, x1 = RW * 0.08, RW * 0.52
        base = RH * SAFE
        bh = (base - RH * 0.19) / len(bands)
        for i, (name, why, col) in enumerate(bands):
            y = base - (i + 1) * bh
            wedge(d, x0, y, x1, y + bh - U * .006, col, lw * .8, f'zn{i}')
            mid(name, x0 + RW * .075, y + bh * 0.5, 32, P['white'])
            mid(why, x1 + RW * .21, y + bh * 0.5, 26, (72, 68, 76))
        lvl = max(0.0, min(1.0, t))
        ny = base - (base - RH * 0.19) * _ease(lvl)
        stroke(d, [(x0 - RW * .035, ny), (x1 + RW * .02, ny)], lw * 1.6, 'znn',
               fill=INK)
        blob(d, wob_ellipse(x0 - RW * .045, ny, U * .026, U * .026, 'znh'),
             (204, 74, 66), lw, 'znh')
        return

    # ------------------------------------------------------------ recovery
    if kind == 'recovery':
        # The point nobody believes: the session is where you get WORSE. The
        # line has to dip below where it started before it comes back, or the
        # picture is saying the opposite of what the words are.
        cap(label or "YOU GROW AFTERWARDS")
        x0, x1 = RW * 0.10, RW * 0.92
        mid_y = RH * 0.50
        stroke(d, [(x0, mid_y), (x1, mid_y)], lw * .6, 'rvb',
               fill=(180, 176, 170))
        n = 44
        pts = []
        for k in range(int(n * t) + 1):
            f = k / float(n)
            if f < 0.14:
                v = 0.0
            elif f < 0.30:                    # the session: straight down
                v = -(f - 0.14) / 0.16
            else:                             # sleep, and the rebound past it
                u = (f - 0.30) / 0.70
                v = -1.0 + 1.36 * (1 - math.exp(-3.2 * u))
            pts.append((x0 + (x1 - x0) * f, mid_y - v * U * .20))
        if len(pts) > 1:
            stroke(d, pts, lw * 1.8, 'rvc', fill=(196, 74, 62))
        for f, name, sub in ((0.22, "THE SESSION", "damage"),
                             (0.52, "SLEEP", "repair"),
                             (0.88, "STRONGER", "than before")):
            if t < f - 0.04:
                continue
            x = x0 + (x1 - x0) * f
            stroke(d, [(x, RH * 0.30), (x, RH * 0.66)], lw * .4, f'rvm{f}',
                   fill=(190, 186, 180))
            mid(name, x, RH * 0.245, 32)
            mid(sub, x, RH * 0.245 + U * .040, 25, (110, 106, 112))
        mid("48 HOURS", (x0 + x1) / 2, RH * SAFE, 32, (120, 116, 112))
        return

    # --------------------------------------------------------------- sets
    if kind == 'sets':
        # Reps as squares, filling in one at a time. A number would say the
        # same thing; a grid that fills makes the viewer count with it.
        cap(label or "THREE SETS OF TEN")
        rows_, cols_ = 3, 10
        bw = RW * 0.062
        bh = U * 0.085
        gx = cx - (cols_ * bw + (cols_ - 1) * RW * .012) / 2
        gy = RH * 0.30
        done = int(rows_ * cols_ * min(1.0, t * 1.05))
        for rw_ in range(rows_):
            for cl in range(cols_):
                i = rw_ * cols_ + cl
                x = gx + cl * (bw + RW * .012)
                y = gy + rw_ * (bh + U * .038)
                on = i < done
                wedge(d, x, y, x + bw, y + bh,
                      chart_col(rw_) if on else P['white'], lw * .7,
                      f'st{i}')
            mid(f"SET {rw_ + 1}", gx - RW * .075,
                gy + rw_ * (bh + U * .038) + bh * 0.5, 30, (72, 68, 76))
        if t > 0.94:
            mid("thirty hard reps, and not one easy one", cx, RH * SAFE, 32,
                (72, 68, 76))
        return


# ------------------------------------------------------- the middle ages
# Seven pictures a medieval story cannot be told without. Same contract as
# everything else here: `t` is how far through the line the voice is, so each
# of these BUILDS while somebody talks over it rather than sitting there
# finished. That is the whole reason these are diagrams and not [pop] icons -
# a still pyramid of society explains nothing, and a pyramid that stacks up
# one tier at a time while the narration names them is a lesson.
MED_DIAGRAMS = ('feudal', 'plague', 'castle', 'siegeplan', 'traderoute',
                'yearwheel', 'ordeal')


def _med_diagram(d, kind, t, idx, label, rng, cx, cy, U):
    lw = max(4, U * .008)
    STONE = (188, 178, 150)
    # The caption bar sits across the bottom of the frame, so nothing here
    # that has to be READ may go below this line. The number is measured, not
    # guessed: a TWO-line caption's box starts at 0.782 of the height (see
    # caption() - font 31, line height 41, 6% margin), and a 40px label centred
    # on 0.735 stops just above it. Learned the hard way twice, because a
    # one-line caption clears 0.80 and a two-line one does not.
    SAFE = 0.735

    def cap(txt, y=0.07, col=None, sz=60):
        f = cfont(sz)
        w = d.textlength(str(txt), font=f)
        d.text((RW / 2 - w / 2, RH * y), str(txt), font=f, fill=col or INK)

    def mid(txt, x, y, sz=40, col=None):
        f = cfont(int(sz))
        w = d.textlength(str(txt), font=f)
        d.text((x - w / 2, y - sz * 0.6), str(txt), font=f, fill=col or INK)

    # ------------------------------------------------------------- feudal
    if kind == 'feudal':
        # Four tiers, stacking from the BOTTOM up. Building it downward from
        # the king would be the wrong argument: the point of the picture is
        # that the whole thing stands on the people at the bottom, and you
        # only feel that if they go down first and everything else is piled
        # on top of them.
        cap(label or "WHO OWED WHAT TO WHOM")
        tiers = [("PEASANTS", "9 in every 10", (118, 152, 92)),
                 ("KNIGHTS", "fight for the lord", (86, 116, 158)),
                 ("LORDS", "hold the land", (128, 92, 150)),
                 ("THE KING", "owns all of it", (176, 62, 60))]
        base_y = RH * SAFE
        th = RH * 0.140
        for i, (name, sub, col) in enumerate(tiers):
            f = max(0.0, min(1.0, t * 4.4 - i))   # each tier in its own beat
            if f <= 0:
                continue
            y1 = base_y - i * th
            y0 = y1 - th * 0.90 * _ease(f)
            half = RW * (0.40 - i * 0.088)
            blob(d, jpts([(cx - half, y1), (cx + half, y1),
                          (cx + half * 0.80, y0), (cx - half * 0.80, y0),
                          (cx - half, y1)], f'fd{i}', RW * .004, 3)[:-1],
                 col, lw, f'fd{i}')
            if f > 0.72:
                cy_ = (y0 + y1) / 2
                mid(name, cx, cy_ - U * .014, 44, P['white'])
                mid(sub, cx, cy_ + U * .030, 26, P['white'])
        return

    # -------------------------------------------------------------- plague
    if kind == 'plague':
        # A coast, some ports, and the thing moving between them. The ORDER
        # matters more than the map: it went port to port because it went by
        # ship, and dots turning red at random would say the opposite of what
        # actually happened.
        # Land along the top, open sea below it, and every port ON the coast.
        # The first version put the towns inland, which drew a plague walking
        # across a country when the whole point is that it came off ships.
        wedge(d, 0, 0, RW, RH, (186, 208, 222), 0, 'sea')
        coast = [(0, RH * .44), (RW * .16, RH * .38), (RW * .30, RH * .52),
                 (RW * .46, RH * .44), (RW * .62, RH * .58), (RW * .78, RH * .48),
                 (RW, RH * .56)]
        land = [(0, 0), (RW, 0), (RW, RH * .56)] + coast[::-1] + [(0, RH * .44)]
        blob(d, jpts(land + [land[0]], 'pgl', RW * .005, 3)[:-1],
             (208, 202, 172), lw, 'pgl')
        cap(label or "HOW FAST IT MOVED", col=(150, 40, 44))
        ports = [(0.06, 0.452, "1347"), (0.24, 0.478, "1348"),
                 (0.45, 0.452, "1348"), (0.66, 0.588, "1349"),
                 (0.93, 0.548, "1350")]
        for i in range(len(ports) - 1):           # the sea lanes between them
            f = max(0.0, min(1.0, t * (len(ports) - 0.2) - i))
            if f <= 0:
                continue
            x0, y0 = RW * ports[i][0], RH * ports[i][1]
            x1, y1 = RW * ports[i + 1][0], RH * ports[i + 1][1]
            pts = [(x0 + (x1 - x0) * k / 12.0,
                    y0 + (y1 - y0) * k / 12.0
                    + math.sin(k / 12.0 * math.pi) * U * .11)
                   for k in range(int(12 * f) + 1)]
            if len(pts) > 1:
                stroke(d, pts, lw * 1.2, f'pgr{i}', fill=(150, 40, 44))
        for i, (fx, fy, yr) in enumerate(ports):
            f = max(0.0, min(1.0, t * (len(ports) - 0.2) - i + 1.0))
            if f <= 0:
                continue
            x, y = RW * fx, RH * fy
            rr = U * (.016 + .030 * _ease(min(1.0, f)))
            d.ellipse([x - rr, y - rr, x + rr, y + rr],
                      fill=(196, 66, 62), outline=INK, width=int(lw))
            if f > 0.5:
                mid(yr, x, y - rr - U * .026, 34)
        return

    # -------------------------------------------------------------- castle
    if kind == 'castle':
        # A cross-section, cut through. The moat and the mound are why a
        # castle worked at all, and both are invisible in any picture taken
        # from outside it - which is the argument for cutting it open.
        gy = RH * 0.82
        wedge(d, 0, gy, RW, RH, (150, 132, 96), lw, 'gnd')
        blob(d, [(RW * .06, gy), (RW * .14, RH * .97), (RW * .28, RH * .97),
                 (RW * .36, gy)], (110, 150, 176), lw, 'moat')
        mot = [(RW * .34, gy), (RW * .46, RH * .56), (RW * .80, RH * .56),
               (RW * .94, gy)]
        blob(d, jpts(mot + [mot[0]], 'mot', RW * .005, 3)[:-1],
             (166, 148, 108), lw, 'mot')
        f3 = max(0.0, min(1.0, t * 4.4 - 2))
        if f3 > 0:                                # the keep, rising
            kh = RH * .21 * _ease(f3)
            wedge(d, RW * .54, RH * .56 - kh, RW * .72, RH * .56, STONE, lw,
                  'keep')
            for k in range(4):
                x0 = RW * .54 + RW * .18 * k / 4.0
                wedge(d, x0, RH * .56 - kh - U * .032, x0 + RW * .024,
                      RH * .56 - kh, (208, 198, 168), lw * .7, f'km{k}')
        f4 = max(0.0, min(1.0, t * 4.4 - 3))
        if f4 > 0:
            wedge(d, RW * .84, gy - RH * .18 * _ease(f4), RW * .93, gy,
                  STONE, lw, 'wall')
        cap(label or "WHY IT DID NOT FALL")
        # The labels are placed OFF the thing they name, with the sub-line
        # short enough to fit: a caption that runs off the edge of the frame
        # is worse than no caption, and one printed across the drawing hides
        # the drawing it is explaining.
        for i, (fx, fy, name, sub) in enumerate((
                (0.17, 0.30, "MOAT", "no digging under water"),
                (0.40, 0.42, "MOUND", "they attack uphill"),
                (0.63, 0.215, "KEEP", "the last room standing"),
                (0.885, 0.44, "WALL", "one gate, watched"))):
            if max(0.0, min(1.0, t * 4.4 - i)) < 0.55:
                continue
            mid(name, RW * fx, RH * fy, 38)
            mid(sub, RW * fx, RH * fy + U * .042, 24, (72, 68, 76))
            stroke(d, [(RW * fx, RH * fy + U * .060),
                       (RW * fx, RH * (fy + 0.14))], lw * .5, f'cl{i}',
                   fill=(120, 114, 110))
        return

    # ----------------------------------------------------------- siegeplan
    if kind == 'siegeplan':
        # From above. A siege is not an assault, it is a RING - and a ring is
        # the one thing a side-on picture cannot show.
        cap(label or "NOBODY CLIMBED THE WALLS")
        R = U * 0.235
        cy = cy - U * 0.06            # room under it for the closing line
        for k in range(3):
            rr = R * (0.34 + k * 0.11)
            d.ellipse([cx - rr, cy - rr * .86, cx + rr, cy + rr * .86],
                      outline=(160, 150, 130), width=int(lw * .8))
        wedge(d, cx - R * .26, cy - R * .24, cx + R * .26, cy + R * .24,
              STONE, lw, 'kp')
        n = 10
        for i in range(n):
            f = max(0.0, min(1.0, t * 1.6 - i / float(n)))
            if f <= 0:
                continue
            a = math.radians(-90 + i * 360.0 / n)
            rr = R * (1.34 - 0.28 * _ease(f))     # they close in
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.86
            blob(d, wob_ellipse(x, y, U * .022, U * .022, f'sg{i}'),
                 (176, 62, 60) if i % 3 == 0 else (96, 92, 100), lw * .7,
                 f'sg{i}')
        if t > 0.55:
            mid("THEY WAIT", cx, RH * (SAFE - 0.048), 44, (176, 62, 60))
            mid("the food runs out before the walls do",
                cx, RH * SAFE, 28, (72, 68, 76))
        return

    # ---------------------------------------------------------- traderoute
    if kind == 'traderoute':
        cap(label or "WHAT CAME UP THE ROAD")
        stops = [("SILK", 0.10), ("SPICE", 0.32), ("SILVER", 0.54),
                 ("WOOL", 0.76), ("HOME", 0.94)]
        y = RH * 0.58
        path = [(RW * (0.08 + 0.88 * k / 30.0),
                 y + math.sin(k / 30.0 * math.pi * 2.2) * U * .10)
                for k in range(31)]
        stroke(d, path, lw * .9, 'trbg', fill=(198, 192, 176))
        upto = max(2, int(31 * t))
        stroke(d, path[:upto], lw * 1.8, 'tr', fill=(176, 128, 52))
        for name, fx in stops:
            k = max(0, min(30, int((fx - 0.08) / 0.88 * 30)))
            px, py = path[k]
            done = upto > k
            blob(d, wob_ellipse(px, py, U * .022, U * .022, 'st' + name),
                 (226, 182, 72) if done else P['white'], lw, 'st' + name)
            mid(name, px, py - U * .056, 32,
                INK if done else (156, 152, 146))
        return

    # ----------------------------------------------------------- yearwheel
    if kind == 'yearwheel':
        # The farming year as a dial, because that is what it was: the same
        # circle every year, and everything else in the period happened in
        # the gaps between these four jobs.
        # The title goes right to the top and the dial sits a little high,
        # because unlike every other diagram here this one's labels stick out
        # on ALL four sides - so it is squeezed from above and below at once.
        cap(label or "THE YEAR EVERYBODY WORKED", y=0.025)
        R = U * 0.235
        cy = cy - U * 0.045
        for i, (name, col) in enumerate((("PLOUGH", (146, 118, 82)),
                                         ("SOW", (128, 168, 96)),
                                         ("HARVEST", (222, 186, 78)),
                                         ("SLAUGHTER", (176, 82, 74)))):
            a0 = -90 + i * 90
            d.pieslice([cx - R, cy - R, cx + R, cy + R], a0, a0 + 90,
                       fill=col, outline=INK, width=int(lw))
            a = math.radians(a0 + 45)
            mid(name, cx + math.cos(a) * R * 1.26,
                cy + math.sin(a) * R * 1.26, 34)
        ang = math.radians(-90 + 360 * t)
        stroke(d, [(cx, cy), (cx + math.cos(ang) * R * .88,
                              cy + math.sin(ang) * R * .88)],
               lw * 1.8, 'yh')
        blob(d, wob_ellipse(cx, cy, U * .030, U * .030, 'yhub'), P['white'],
             lw, 'yhub')
        return

    # -------------------------------------------------------------- ordeal
    if kind == 'ordeal':
        # The swimming test, drawn as the trap it was. Both outcomes are on
        # screen at once and both of them end badly - which is the only
        # honest way to draw it, and far more damning than either half alone.
        wedge(d, 0, RH * 0.43, RW, RH * 0.69, (140, 176, 198), lw, 'wat')
        for k in range(4):
            yy = RH * (0.50 + k * 0.048)
            stroke(d, [(0, yy), (RW, yy)], lw * .4, f'wv{k}',
                   fill=(170, 200, 216))
        cap(label or "THE SWIMMING TEST", col=(150, 40, 44))
        for sg, (fx, name, verdict, col) in enumerate((
                (0.27, "SHE FLOATS", "GUILTY - she burns", (176, 62, 60)),
                (0.73, "SHE SINKS", "INNOCENT - she drowns", (56, 74, 122)))):
            f = max(0.0, min(1.0, t * 2.3 - sg))
            if f <= 0:
                continue
            x = RW * fx
            top = RH * (0.365 if sg == 0 else 0.365 + 0.095 * _ease(f))
            blob(d, wob_ellipse(x, top + U * .06, U * .050, U * .060,
                                f'od{sg}'), P['white'], lw, f'od{sg}')
            stroke(d, [(x, top + U * .11), (x, top + U * .22)], lw * 2.0,
                   f'odb{sg}')
            for a in (-1, 1):
                stroke(d, [(x, top + U * .145),
                           (x + a * U * .080, top + U * .205)], lw * 1.5,
                       f'oda{sg}{a}')
            if f > 0.4:
                mid(name, x, RH * 0.255, 44)
                mid(verdict, x, RH * 0.255 + U * .058, 30, col)
        if t > 0.86:
            mid("THERE WAS NO THIRD ANSWER", cx, RH * SAFE, 40, (150, 40, 44))
        return


# ------------------------------------------------------------- the body
# Six pictures of what is happening inside somebody. They are here rather than
# as [pop] icons because each one has to CHANGE over the length of the line -
# a fibre that tears and comes back thicker, a heart rate that climbs, a
# stomach that empties. A still icon of a muscle explains nothing; a muscle
# that visibly repairs itself is the whole point being made.
#
# Every one takes the same (t, label, rng) the other diagrams take, so nothing
# new had to be learned to use them: `t` is how far through the line the voice
# is, the label is the caption, and the two numbers are where the thing starts
# and where it ends.
# name -> (x across the figure, y down it, size). The y numbers are fractions
# of the WHOLE figure and have to agree with how it is drawn below: head 0.00
# to 0.16, torso 0.18 to 0.52, arms 0.19 to 0.60, legs 0.50 to 0.99. Getting
# that wrong is silent - the dot lands somewhere plausible-looking and labels
# the wrong part of a person, which is worse than not drawing it.
BODY_PARTS = {
    'head': (0.50, 0.075, 0.9), 'brain': (0.50, 0.060, 0.8),
    'face': (0.50, 0.095, 0.7), 'neck': (0.50, 0.170, 0.5),
    'shoulder': (0.26, 0.205, 0.8), 'shoulders': (0.50, 0.200, 1.6),
    'chest': (0.50, 0.275, 1.4), 'heart': (0.44, 0.270, 0.8),
    'lungs': (0.50, 0.265, 1.3), 'arm': (0.19, 0.380, 0.9),
    'arms': (0.50, 0.380, 2.0), 'bicep': (0.21, 0.320, 0.7),
    'elbow': (0.17, 0.430, 0.5), 'hand': (0.14, 0.570, 0.5),
    'back': (0.50, 0.300, 1.4), 'spine': (0.50, 0.330, 0.9),
    'shoulderblade': (0.58, 0.250, 0.7),
    'liver': (0.57, 0.375, 0.8), 'kidney': (0.57, 0.415, 0.6),
    'stomach': (0.50, 0.385, 1.0), 'gut': (0.50, 0.445, 1.1),
    'core': (0.50, 0.430, 1.2), 'abs': (0.50, 0.430, 1.2),
    'hip': (0.50, 0.510, 1.1), 'hips': (0.50, 0.510, 1.1),
    'leg': (0.38, 0.720, 1.0), 'legs': (0.50, 0.720, 1.8),
    'quad': (0.38, 0.630, 0.9), 'hamstring': (0.62, 0.630, 0.9),
    'knee': (0.38, 0.765, 0.5), 'calf': (0.38, 0.865, 0.7),
    'ankle': (0.38, 0.950, 0.4), 'foot': (0.38, 0.980, 0.5),
}


def _body_diagram(d, kind, t, idx, label, rng, cx, cy, U):
    a, b_ = rng if rng else (None, None)

    def _val(lo, hi):
        """Where the number is now, given the two the script wrote."""
        if a is None:
            return None
        return a + (b_ - a) * t

    def _cap(txt, col=None):
        d.text((RW * 0.06, RH * 0.09), str(txt).upper(), font=cfont(62),
               fill=col or INK)

    def _num(txt):
        f = cfont(58)
        w = d.textlength(txt, font=f)
        d.text((RW * 0.94 - w, RH * 0.09), txt, font=f, fill=P['red'])

    # -------------------------------------------------- blindspot
    if kind == 'blindspot':
        # The one picture in this whole engine that must NOT animate.
        #
        # The dot vanishing is the viewer's own blind spot doing it. If the
        # video fades the dot out, the trick is not a trick - it is a video
        # fading a dot out, and every viewer who was about to be amazed
        # instead feels lied to. So this holds perfectly still for its whole
        # length and the illusion belongs to them.
        #
        # Sizes are the ones the test actually needs: a big separation, high
        # contrast, and a plain ground with nothing else on it to look at.
        d.rectangle([0, 0, RW, RH], fill=P['paper'])
        cxx = RW * 0.30
        dxx = RW * 0.70
        arm = U * 0.085
        w = max(9, U * 0.020)
        d.line([(cxx - arm, cy), (cxx + arm, cy)], fill=INK, width=int(w))
        d.line([(cxx, cy - arm), (cxx, cy + arm)], fill=INK, width=int(w))
        rr = U * 0.062
        d.ellipse([dxx - rr, cy - rr, dxx + rr, cy + rr], fill=INK)
        cap = str(label or 'CLOSE YOUR LEFT EYE').upper()
        octext(d, RW // 2, int(RH * 0.13), cap, cfont(58), INK, 0)
        octext(d, RW // 2, int(RH * 0.78),
               'STARE AT THE CROSS. MOVE CLOSER.', cfont(42),
               _blend(INK, P['paper'], 0.45), 0)

    # -------------------------------------------------- muscle
    elif kind == 'muscle':
        # The one picture every training video needs and none of them draw
        # honestly: training does not "build" a fibre, it damages one, and the
        # repair overshoots. So the animation is three acts in one line -
        # intact, torn, thicker than before - and the viewer watches the point
        # being made instead of hearing it asserted.
        _cap(label or 'MUSCLE FIBRE')
        n = 7
        x0, x1 = RW * 0.14, RW * 0.86
        span = U * 0.30
        tear = max(0.0, min(1.0, (t - 0.30) / 0.22))     # damage arrives
        heal = max(0.0, min(1.0, (t - 0.58) / 0.34))     # and is repaired over
        grow = 1.0 + 0.55 * heal                          # thicker than it was
        for i in range(n):
            y = cy - span * 0.5 + span * (i / float(n - 1))
            w = max(5, U * 0.016) * (1.0 if tear < 1 else grow)
            # each fibre tears in a different place, or the whole bundle
            # snaps in a line and it reads as a cut rather than as damage
            gap = 0.30 + 0.42 * ((i * 7 % 5) / 4.0)
            broken = tear > 0.05 and heal < 0.95
            if not broken:
                stroke(d, [(x0, y), (x1, y)], w, 'fib%d' % i,
                       fill=_blend(P['red'], P['white'], 0.35 - 0.25 * heal))
            else:
                g = (x1 - x0) * 0.035 * tear * (1 - heal)
                mx = x0 + (x1 - x0) * gap
                stroke(d, [(x0, y), (mx - g, y + g * 0.5)], w, 'fa%d' % i,
                       fill=_blend(P['red'], P['white'], 0.35))
                stroke(d, [(mx + g, y - g * 0.5), (x1, y)], w, 'fb%d' % i,
                       fill=_blend(P['red'], P['white'], 0.35))
                r = w * 0.9
                d.ellipse([mx - r, y - r, mx + r, y + r], fill=P['red'])
        # what the picture is doing, said in three words under it
        stage = ('INTACT' if tear < 0.05 else
                 ('TORN' if heal < 0.5 else 'REPAIRED THICKER'))
        octext(d, cx, int(cy + span * 0.75), stage, cfont(56),
               P['red'] if heal < 0.5 else P['green'], 5)
        v = _val(0, 0)
        if v is not None:
            _num('%.0f%%' % v)

    # -------------------------------------------------- heartbeat
    elif kind == 'heartbeat':
        # A trace that draws itself across the frame, with the gap between
        # beats closing as the rate climbs. The number alone would do the job
        # in a sentence; the tightening is what makes it felt.
        _cap(label or 'HEART RATE')
        x0, x1 = RW * 0.08, RW * 0.92
        mid = cy
        amp = U * 0.16
        lo, hi = (a, b_) if a is not None else (62.0, 165.0)
        # graph paper, so it reads as a monitor and not as a squiggle
        for gx in range(12):
            x = x0 + (x1 - x0) * gx / 11.0
            d.line([(x, mid - amp * 1.5), (x, mid + amp * 1.5)],
                   fill=_blend(P['white'], INK, 0.10), width=2)
        for gy in (-1, 0, 1):
            d.line([(x0, mid + amp * gy), (x1, mid + amp * gy)],
                   fill=_blend(P['white'], INK, 0.10), width=2)
        pts = []
        x = x0
        beat = 0
        while x < x1:
            # beats per minute here decides how much room this beat gets
            f = (x - x0) / float(x1 - x0)
            bpm = lo + (hi - lo) * f
            w = (x1 - x0) * (52.0 / max(30.0, bpm)) * 0.30
            s = amp
            pts += [(x, mid), (x + w * .18, mid),
                    (x + w * .26, mid + s * .18),      # P
                    (x + w * .34, mid),
                    (x + w * .40, mid + s * .22),      # Q
                    (x + w * .46, mid - s * 1.00),     # R
                    (x + w * .52, mid + s * .46),      # S
                    (x + w * .62, mid),
                    (x + w * .76, mid - s * .26),      # T
                    (x + w * .90, mid), (x + w, mid)]
            x += w
            beat += 1
        # only as much of it as the voice has reached
        keep = max(2, int(len(pts) * min(1.0, t * 1.05)))
        stroke(d, pts[:keep], max(5, U * .009), 'ecg', fill=P['red'], amp=0.6)
        now = lo + (hi - lo) * t
        _num('%.0f BPM' % now)

    # -------------------------------------------------- body map
    elif kind == 'body':
        # Front view with one part lit. The label IS the part, so
        # `[diagram body] knee` is the whole instruction.
        want = re.sub(r'[^a-z]', '', str(label or 'chest').lower())
        part = BODY_PARTS.get(want)
        bx, by = cx, RH * 0.10
        H = RH * 0.80
        W = H * 0.30
        def _px(fx, fy):
            return bx + (fx - 0.5) * W * 2.0, by + fy * H
        skin = _blend(P['face'], P['wall'], 0.30)
        # head, torso, arms, legs - a shape, not a person, so nothing about it
        # says which body this is
        hr = W * 0.30
        blob(d, wob_ellipse(bx, by + H * 0.075, hr, hr * 1.12, 'bh'),
             skin, max(4, U * .007), 'bh')
        blob(d, [(bx - W * .52, by + H * .18), (bx + W * .52, by + H * .18),
                 (bx + W * .44, by + H * .52), (bx - W * .44, by + H * .52)],
             skin, max(4, U * .007), 'btor')
        for sgn in (-1, 1):
            blob(d, [(bx + sgn * W * .50, by + H * .19),
                     (bx + sgn * W * .78, by + H * .24),
                     (bx + sgn * W * .70, by + H * .60),
                     (bx + sgn * W * .46, by + H * .55)],
                 skin, max(4, U * .007), 'barm%d' % sgn)
            blob(d, [(bx + sgn * W * .06, by + H * .50),
                     (bx + sgn * W * .42, by + H * .50),
                     (bx + sgn * W * .34, by + H * .99),
                     (bx + sgn * W * .10, by + H * .99)],
                 skin, max(4, U * .007), 'bleg%d' % sgn)
        if part:
            fx, fy, size = part
            px, py = _px(fx, fy)
            r = W * 0.26 * size
            # a pulse rather than a static dot: the eye finds a thing that
            # moves in about a third of the time it finds a thing that is red
            puls = 1.0 + 0.12 * math.sin(t * math.pi * 6 + idx * 0.4 / fscale())
            for k in (2.0, 1.45, 1.0):
                col = _blend(P['red'], P['white'], 0.72 - 0.36 * (2.0 - k))
                d.ellipse([px - r * k * puls, py - r * .62 * k * puls,
                           px + r * k * puls, py + r * .62 * k * puls],
                          fill=col if k > 1.0 else P['red'])
            # leader line out to the caption, so the word and the place are
            # joined instead of being two things to match up
            lx = bx + W * 1.30
            stroke(d, [(px + r * .8, py), (lx - U * .02, py)],
                   max(3, U * .005), 'blead', fill=INK)
            d.text((lx, py - U * .045), want.upper(), font=cfont(64), fill=INK)
        _cap(label if not part else '')

    # -------------------------------------------------- lungs
    elif kind == 'lungs':
        _cap(label or 'BREATHING')
        # one full breath every ~0.34 of the line, so any length of line shows
        # several and none of them is cut off half way
        br = 0.5 - 0.5 * math.cos(t * math.pi * 6)
        scale = 0.86 + 0.24 * br
        ty = cy - U * 0.30
        stroke(d, [(cx, ty), (cx, ty + U * 0.16)], max(7, U * .013), 'trach',
               fill=_blend(P['red'], P['white'], 0.5))
        for sgn in (-1, 1):
            stroke(d, [(cx, ty + U * .16), (cx + sgn * U * .10, ty + U * .22)],
                   max(6, U * .011), 'br%d' % sgn,
                   fill=_blend(P['red'], P['white'], 0.5))
            w = U * 0.17 * scale
            h = U * 0.26 * scale
            pts = [(cx + sgn * U * .045, ty + U * .20),
                   (cx + sgn * (U * .045 + w), ty + U * .26),
                   (cx + sgn * (U * .045 + w * 1.05), ty + U * .20 + h),
                   (cx + sgn * (U * .045 + w * .35), ty + U * .24 + h * 1.12),
                   (cx + sgn * U * .045, ty + U * .20 + h * .70)]
            blob(d, pts, _blend(P['red'], P['white'], 0.62 - 0.22 * br),
                 max(4, U * .008), 'lung%d' % sgn)
        # air going in, and the same air leaving
        for i in range(9):
            ph = (t * 3.0 + i / 9.0) % 1.0
            yy = ty - U * .10 + ph * U * .22
            xx = cx + math.sin(i * 2.1) * U * .11
            r = U * .009 * (1 - ph)
            if r > 0.5:
                d.ellipse([xx - r, yy - r, xx + r, yy + r],
                          fill=P['blue'] if br > 0.5 else _blend(P['blue'], P['white'], .5))
        # Which way the breath is going is the DIRECTION of travel, not how
        # full the lungs are. Reading it off the size labelled a shrinking
        # lung "IN", which is the one thing the picture obviously contradicts.
        rising = math.sin(t * math.pi * 6) > 0
        octext(d, cx, int(cy + U * 0.34), 'IN' if rising else 'OUT',
               cfont(54), P['blue'], 5)

    # -------------------------------------------------- gut
    elif kind == 'gut':
        _cap(label or 'DIGESTION')
        # mouth, pipe, stomach, coil. A dot of food travels the whole way as
        # the line is spoken, which is the only honest way to show that this
        # takes hours rather than seconds.
        top = cy - U * .40
        st = (cx - U * .05, cy - U * .13)
        # gullet down into the stomach
        path = [(cx, top), (cx, st[1] - U * .10)]
        # the stomach itself, entered at the top and left at the bottom right,
        # which is the way round it actually is
        for k in range(9):
            aa = math.radians(-80 + k * (300 / 8.0))
            path.append((st[0] + math.cos(aa) * U * .105,
                         st[1] + math.sin(aa) * U * .085))
        # and the coil. Rounded turns, because square ones read as a circuit
        # diagram - each end is a half circle rather than a corner.
        w0, h0 = U * .24, U * .085
        y = cy + U * .06
        path.append((cx - w0, y))
        for i in range(4):
            yy = y + i * h0
            left = i % 2 == 1
            path.append((cx + (-w0 if left else w0), yy))
            for k in range(7):                        # the turn at the end
                aa = math.radians((90 if left else -90) + k * (180 / 6.0)
                                  * (1 if left else 1))
                path.append((cx + (-w0 if left else w0)
                             + math.cos(aa) * h0 * .5 * (-1 if left else 1),
                             yy + h0 * .5 + math.sin(aa) * h0 * .5))
        blob(d, wob_ellipse(st[0], st[1], U * .135, U * .115, 'stom'),
             _blend(P['red'], P['white'], 0.55), max(4, U * .008), 'stom')
        stroke(d, path, max(10, U * .019), 'gutpipe',
               fill=_blend(P['red'], P['wood'], 0.30))
        stroke(d, path, max(4, U * .008), 'gutin', fill=P['paper'], amp=0.3)
        # where the food has got to
        seg = max(1, len(path) - 1)
        f = min(0.999, max(0.0, t)) * seg
        i0 = int(f)
        fr = f - i0
        px = path[i0][0] + (path[i0 + 1][0] - path[i0][0]) * fr
        py = path[i0][1] + (path[i0 + 1][1] - path[i0][1]) * fr
        r = U * .022
        d.ellipse([px - r, py - r, px + r, py + r], fill=P['yellow'],
                  outline=INK, width=max(3, int(U * .005)))

    # -------------------------------------------------- bone
    elif kind == 'bone':
        _cap(label or 'BONE DENSITY')
        # A cross-section. The outer wall barely changes and the lattice
        # inside is what goes, which is exactly why the loss is invisible
        # until something breaks.
        lo, hi = (a, b_) if a is not None else (100.0, 62.0)
        val = lo + (hi - lo) * t
        dens = max(0.05, min(1.0, val / 100.0))
        R = U * 0.30
        blob(d, wob_ellipse(cx, cy, R, R * 0.96, 'bout'),
             _blend(P['white'], P['wall'], 0.35), max(6, U * .011), 'bout')
        blob(d, wob_ellipse(cx, cy, R * 0.80, R * 0.76, 'bin'),
             _blend(P['paper'], P['wall'], 0.15), max(4, U * .007), 'bin')
        # the lattice: struts drop out as the number falls, they do not thin
        rnd = random.Random(4242)
        struts = []
        for _i in range(64):
            a1 = rnd.random() * math.tau
            r1 = rnd.random() ** 0.6 * R * 0.72
            a2 = a1 + (rnd.random() - 0.5) * 1.9
            r2 = rnd.random() ** 0.6 * R * 0.72
            struts.append(((math.cos(a1) * r1, math.sin(a1) * r1 * .95),
                           (math.cos(a2) * r2, math.sin(a2) * r2 * .95),
                           rnd.random()))
        for (p1, p2, keep) in struts:
            if keep > dens:
                continue
            stroke(d, [(cx + p1[0], cy + p1[1]), (cx + p2[0], cy + p2[1])],
                   max(2, U * .0045), 'st%d' % int(keep * 9999),
                   fill=_blend(P['wall2'], INK, 0.35))
        _num('%.0f%%' % val)
        octext(d, cx, int(cy + R * 1.20),
               'DENSE' if dens > 0.8 else ('THINNING' if dens > 0.5 else 'FRAGILE'),
               cfont(52), P['green'] if dens > 0.8 else
               (P['yellow'] if dens > 0.5 else P['red']), 5)


# ----------------------------------------------------------------- grade
_vig = None
_vig_i = None


def vignette():
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:OH, 0:OW]
        nx = (xx - OW / 2) / (OW / 2)
        ny = (yy - OH / 2) / (OH / 2)
        rad = np.sqrt(nx ** 2 + ny ** 2) / 1.42
        _vig = np.clip(1.0 - 0.20 * rad ** 2.6, 0, 1)[..., None]
    return _vig


def _vig_fixed():
    """The vignette as 8-bit fixed point, so the grade is integer maths.

    Converting a whole frame to float32 and back costs twice what the integer
    path costs, to arrive within one level out of 255 of the same picture.
    255 * 256 = 65280, so a uint16 holds the product with room to spare.
    """
    global _vig_i
    if _vig_i is None:
        _vig_i = np.rint(vignette() * 256.0).astype(np.uint16)
    return _vig_i


def finish(im, light='day', state='clean', seed='f'):
    """Vignette, and the variant's colour pass.

    The grade runs HERE rather than on the background because by this point the
    characters are in the picture. A candle that lights the room but not the
    person standing in it reads as a mistake, and that is exactly what the
    first version looked like.
    """
    a = np.asarray(im, np.uint8).astype(np.uint16)
    a = ((a * _vig_fixed()) >> 8).astype(np.uint8)
    # The punch goes on BEFORE the variant grade, not after. A flooded room at
    # night has already been pushed somewhere on purpose; punching it again
    # afterwards would fight that decision and drag every variant back toward
    # the same look. Punch the picture, then let the scene say what it is.
    a = punch(a)
    if _var.has_grade(light, state):
        a = _var.grade(a, light, state, THEME.get("engine") == "pixel", seed)
    if GRAIN and THEME.get("engine") != "pixel":
        # last, so the grain sits on the finished picture rather than being
        # graded and vignetted along with it. Pixel art is exempt: the whole
        # style is exact blocks, and noise is the opposite of that.
        a = np.clip(a.astype(np.float32) + grain(a.shape) * GRAIN,
                    0, 255).astype(np.uint8)
    return a


def downsample(img):
    """Shrink a supersampled frame to output size.

    At an exact integer reduction a box filter IS the antialiasing - it is
    literally the average of the pixels that became one, which is the whole
    point of drawing big and shrinking. LANCZOS costs three times as much and
    spends it on an edge sharpening nobody asked for. Measured on a frame of
    this art: 20ms against 63ms, mean difference 0.41 levels out of 255.
    """
    if img.size == (OW, OH):
        return img
    # BOX is area-averaging at ANY ratio, not only whole-number ones - it is
    # the correct filter for shrinking and the cheap one. The camera crops make
    # non-integer ratios normal now, and they do not deserve LANCZOS.
    if img.width >= OW and img.height >= OH:
        return img.resize((OW, OH), Image.BOX)
    return img.resize((OW, OH), Image.LANCZOS)


# ------------------------------------------------------------------ camera
# Everything is drawn at SS times the output size, so a crop of the big frame
# is a real zoom - same pixels, no softening - as long as it stays inside that
# factor. The frame stops being one fixed wide shot for the whole video.
SHOT_ZOOM = {"far": 1.0, "wide": 1.0, "mid": 1.30, "close": 1.80, "fit": 1.0, "detail": 1.6}
# `fit` is worked out rather than fixed. The others are "how much closer than
# the room" - this one is "the person fills the frame, top to bottom", which
# depends on how tall the person is in it. A fashion video is the one place
# where the shoes and the face have to be in the same shot.
FIT_FILL = 0.86
# `wide` already shows the whole painting, so there is nothing left to crop
# outwards - the only way to stand further back is to draw the people smaller
# and let the room win. Half height reads as roughly twice the distance.
# The SAME number is handed to the scene painter, so the room, the furniture
# and the people all move back together. Shrinking only the people is what
# makes a character look like a child instead of a person across the room.
SHOT_SCALE = {"far": 0.55}
CAM_PUSH = 0.05          # a held shot drifts in slightly over its own length
# roughly where a pose puts the head, as a fraction of standing height
HEAD_HEIGHT = {"stand": 1.0, "point": 1.0, "rub": 1.0, "panic": 1.0,
               "wired": 1.0, "coffee": 1.0, "slump": 0.88,
               "sit": 0.66, "sitbed": 0.62, "lie": 0.22, "collapse": 0.26,
               # the creator poses that put the head somewhere else. Without
               # these a close-up on somebody crouched over hunting for their
               # keys is a close-up of the wall above them.
               "search": 0.62, "sneak": 0.80, "dance": 0.96, "dress": 0.98,
               "rush": 0.92, "peek": 0.94, "typing": 0.98,
               "sitforward": 0.62, "manspread": 0.58, "leanwall": 0.96,
               "shoeflex": 0.92}
# lying down, the head is not above the middle of the body - it is at one end
HEAD_SIDE = {"lie": -0.40, "collapse": -0.26}


# ------------------------------------------------------------------- moves
# A held shot is the thing that loses people. Measured on a real 4:13 render:
# fifteen stretches over six seconds where nothing on screen changed at all,
# the worst of them ten seconds, and one of them at 0:29 - inside the window
# where most of an audience leaves. A move fixes every one of those without a
# word of the script changing.
#
# Each entry is (extra zoom over the beat, pan across, pan up/down). The pan
# numbers are fractions of the VISIBLE frame, so they mean the same thing in
# the phone cut as in the wide one.
MOVES = {
    'still': (0.000, 0.00, 0.00),   # nothing at all - for a card, or a joke
    'drift': (0.060, 0.00, 0.00),   # a slow zoom - no sideways slide
    'push': (0.190, 0.00, 0.00),    # in. Lands on the line.
    'pull': (-0.150, 0.00, 0.00),   # out. Shows you where you actually are.
    'left': (0.020, -0.17, 0.00),   # the frame travels left
    'right': (0.020, 0.17, 0.00),
    'up': (0.020, 0.00, -0.14),
    'down': (0.020, 0.00, 0.14),
    'sweep': (0.030, 0.24, 0.00),   # a long pan, for an establishing shot
    # The odd one out. Not a travel - a punch. The frame jumps in hard on the
    # first frame and settles back over a fifth of a second, which is what an
    # editor does to a line that lands. Handled separately below because its
    # zoom runs backwards: strongest at t=0, gone by the end.
    'hit': (0.000, 0.00, 0.00),
}
HIT_Z = 0.16          # how far the punch goes in
HIT_T = 0.20          # and how long it takes to settle
# A pan needs somewhere to pan TO, and a wide shot already fills the frame -
# so it is zoomed in a little first to make room. Which is exactly how this is
# done with a still photograph, and why the technique is named after a man who
# only ever had still photographs.
MOVE_ROOM = 1.14
# How far the cast lags the background during a move. This is the parallax:
# two planes travelling at different speeds is the whole of what tells an eye
# that a flat picture has depth in it.
PARALLAX = 0.0     # was 0.30: the cast slid sideways against the picture


def move_of(b):
    """The move written on this beat, or None."""
    m = b.get('move')
    return MOVES.get(m) if m else None


def move_offset(b, t):
    """How far the cast slides against the background this frame, in render px."""
    mv = move_of(b)
    if not mv or THEME.get("engine") == "pixel":
        return 0.0, 0.0
    _dz, px, py = mv
    e = _ease(t)
    k = tone()['move']
    return -px * RW * PARALLAX * e * k, -py * RH * PARALLAX * e * k


# ------------------------------------------------------------------ motion
# Everything below is about the BODY, and it exists because the engine could
# move a camera beautifully and could not move a person at all.
#
# What was here before was one line:
#
#     sway = math.sin(idx * 0.32) * 3.0 * s
#
# which is a 1.6-second cycle about two pixels wide. It was real, and it was
# invisible, and a figure that holds one shape for four seconds while the
# camera slides over it reads as a cut-out being dragged across a background.
#
# Three things make a drawn figure look alive, and none of them is a bigger
# wobble:
#
#   BREATH     the chest and shoulders rise and fall, slowly, always
#   WEIGHT     the hips drift from one foot to the other and the head leans
#              the OTHER way to stay over the body. A sway where the head and
#              the hips go the same way is a boat, not a person.
#   LAG        the arms arrive after the torso does. Follow-through is most
#              of what separates animation from a puppet on a stick.
#
# And one more for the cuts: a pose does not begin, it ARRIVES - overshoot
# slightly and settle. Frames 0 to 4 of a beat are where the life is.
BREATH_HZ = 0.24          # cycles a second. Resting adult, near enough
BREATH_RISE = 6.4         # how far the shoulders travel, in body units
WEIGHT_HZ = 0.11          # the slow one. Shifting weight is not a metronome
WEIGHT_PX = 6.0           # and it is three times what the old sway managed
HEAD_COUNTER = 0.45       # how much the head leans back against the hips
ARM_LAG = 0.16
# How much of the head's recent travel the hair has not caught up with yet.
# Long hair trails more than short hair for the obvious reason, and a shaved
# head trails nothing at all.
HAIR_LAG = {'long': 1.00, 'bob': 0.72, 'ponytail': 0.86, 'curly': 0.55,
            'bun': 0.30, 'short': 0.26, 'bald': 0.0}
HAIR_LAG_PX = 1.35       # and how strongly, overall            # seconds the arms trail the torso by
SETTLE_T = 0.30           # seconds a pose takes to stop moving
SETTLE_PX = 19.0          # how far it overshoots on the way in
MOTION = [1.0]            # a global scale, so a script can ask for calm


# ---------------------------------------------------------------- actions
# A pose that MOVES is a pose whose joints are functions of a phase. Nothing
# about the engine had to change for this: every pose already recomputes
# every joint on every frame, and the frame counter was already in scope.
# They simply used constants. `84 * s` becoming `84 * s * sin(phase)` is the
# whole mechanism.
#
# Two kinds, and they are not interchangeable:
#
#   CYCLES    loop for as long as the beat lasts. A run is a run whether you
#             watch it for one second or six.
#   ONE-SHOTS play once and hold the last frame. A collapse that loops is a
#             man falling over repeatedly, which is a different video.
#
# Cycles run on WALL time so a stride carries across a cut instead of
# restarting mid-step. One-shots run on BEAT time because their whole meaning
# is "this happens now".
ACT_CYCLE = {
    'run': 0.58, 'rush': 0.50, 'sneak': 1.40, 'dance': 1.05,
    'pushup': 1.50, 'squat': 2.10, 'deadlift': 2.30, 'curl': 1.60,
    'press': 1.90, 'stretch': 3.20, 'plank': 3.60, 'panic': 0.66,
}
ACT_ONESHOT = {
    'collapse': 1.10,
    'doubletake': 1.15, 'eyeroll': 1.25, 'jawdrop': 1.05,
    'fakelaugh': 1.60,
    # The two that already had a drawing and needed a clock: a facepalm is
    # not a hand on a face, it is a hand ARRIVING on a face and the head
    # giving up afterwards.
    'facepalm': 1.80, 'cringe': 0.90,
}


def _act_phase(pose, idx, beat_t, seed=''):
    """Where this pose is in its movement, 0..1. None if it does not move."""
    secs = ACT_CYCLE.get(pose)
    if secs:
        return ((idx / float(FPS)) / secs + _mphase(seed) * 0.37) % 1.0
    secs = ACT_ONESHOT.get(pose)
    if secs:
        if beat_t is None:
            return 1.0
        return min(1.0, max(0.0, beat_t / secs))
    return None


def _stage(t, *lens):
    """Which beat of a performance we are in, and how far through it.

    A cycle needs one number. A PERFORMANCE needs a running order: look away,
    hold, snap back, widen. Four things in sequence with their own lengths,
    and the hold is as important as the snap - a double take without the
    pause before it is just a man turning his head.

    Lengths are relative, so they can be written as whatever reads clearly
    and the total does not have to be 1.
    """
    total = float(sum(lens)) or 1.0
    x = min(0.999999, max(0.0, t)) * total
    for i, ln in enumerate(lens):
        if x < ln:
            return i, (x / ln if ln else 1.0)
        x -= ln
    return len(lens) - 1, 1.0


# Performances that happen in the head rather than the limbs. These are the
# ones this character is BEST at: the head is most of the silhouette, which
# fights every arm movement and helps every glance.
FACE_ACTS = ('doubletake', 'eyeroll', 'jawdrop', 'fakelaugh')


def _swing(a):
    """A limb through one cycle: -1 back, +1 forward."""
    return math.sin(a * 2.0 * math.pi)


def _lift(a):
    """How far off the ground, 0..1. A foot only rises on the swing half -
    a foot that floats through the planted half is a moonwalk."""
    return max(0.0, math.sin(a * 2.0 * math.pi))


def _lift_run(a):
    """Like _lift, but the foot leaves the ground EARLY and lands LATE.

    This is the difference between a walk and a run and there is no other.
    In a walk one foot is always down; the plain _lift curve is up for
    exactly half the cycle, so with two legs half a cycle apart there is
    always a planted foot and the result is a brisk walk no matter how fast
    it is played. Widening the window past half means there are moments with
    both feet off the ground - a flight phase - and the eye reads running
    instantly, even at twelve frames a second.
    """
    return max(0.0, math.sin(a * 2.0 * math.pi) + 0.30) / 1.30


def _leg_stride(cx, hip, feet, s, a, reach, high, lift=None):
    """Knee and foot for one leg at phase `a`. Shared by everything that
    travels on its legs, so a run and a creep differ by two numbers rather
    than by two drawings."""
    fx = _swing(a) * reach
    fy = (lift or _lift)(a) * high
    return ((cx + fx * 0.55, hip + (feet - hip) * 0.48 - fy * 0.62),
            (cx + fx, feet - fy))


def _mphase(seed):
    """A per-character offset, so two people on screen never breathe together.

    Same reasoning as the blink rhythm: synchronised idle motion is worse
    than none, because an audience reads it as one puppet with two heads.
    """
    h = 0
    for ch in str(seed):
        h = (h * 131 + ord(ch)) & 0xFFFF
    return (h % 1000) / 1000.0


# ------------------------------------------------------------ listening
# A conversation is two performances, and this engine has only ever rendered
# one of them. The speaker's mouth moves, their head moves with the voice,
# their captions come up - and the other person stands there like a coat
# stand, breathing. That single fact is most of what makes a two-hander look
# animated rather than alive: audiences do not watch the mouth, they watch
# the face being talked AT.
#
# Three things, and no more. A listener who does too much steals the shot.
#   the eyes go to whoever is talking
#   the head leans a little their way
#   and it nods, on its own rhythm, while there is something to nod at
LISTEN = [True]
NOD_MIN = 1.9             # seconds between nods, at the fastest
NOD_MAX = 3.9             # and at the slowest. A beat is three or four
                          # seconds long, so this is the range that puts
                          # about one nod in a shot - two occasionally,
                          # none occasionally, which is what watching a
                          # person listen actually looks like.
NOD_DUR = 0.66            # how long one takes
NOD_PX = 13.0             # and how far the head travels doing it
LEAN_PX = 9.0             # toward the speaker, for the whole beat


# ------------------------------------------------------------- rim light
# This art is a black outline around a pale fill, which works on every
# background it was designed for and fails completely on a dark one: the
# outline is the same colour as the room, so the figure stops having an edge
# and becomes a floating face with a smudge under it. Mercury's night side is
# the worst case and a cave is not far behind.
#
# The fix is the one a photographer would use - a light behind the subject,
# catching the edge. Here that is the whole silhouette redrawn once, offset a
# few pixels toward the light and in a colour taken FROM the room, underneath
# everything else. Not an outline or a glow: those read as a sticker, because
# an even border is the one thing a real light never makes.
RIM = [True]
RIM_DARK = 104.0          # a room darker than this cannot hold an outline
RIM_FLOOR = 34.0          # and below this the rim is doing all the work
# Both as a fraction of the limb being lit, never of the pen. A stick
# figure's arm and a drawn body's arm are wildly different widths and the
# light has to be a sliver on both.
RIM_W = 0.22              # how much fatter than the limb
RIM_OFF = 0.30            # and how far it moves, which is a different thing
RIM_DX, RIM_DY = -0.42, -0.92       # where the light is standing
RIM_LIFT = 0.72           # how far toward white the room's colour is pushed


def rim_for(img, sx, sy, sw):
    """Whether this person needs a rim, and what colour it should be.

    Measured off the ROOM, not looked up per scene, because the thing that
    matters is how dark the wall behind this particular person is - and that
    is a property of the shot, not of the place. The same cave is bright at
    the mouth and black at the back, and a table lamp rescues a night
    interior entirely.

    The colour comes from the room too, pushed most of the way to white. A
    rim IS the ambient light, so a red planet gives a warm edge and a blue
    night a cold one - a fixed white would be the give-away.
    """
    if not RIM[0]:
        return None
    x0 = max(0, int(sx - sw)); x1 = min(img.width, int(sx + sw))
    y0 = max(0, int(sy)); y1 = min(img.height, int(sy + max(2.0, sw * 0.9)))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    patch = np.asarray(img.crop((x0, y0, x1, y1)), np.uint8)
    if patch.ndim != 3:
        return None
    # Every fourth pixel each way. This is a frame drawn at twice the output
    # size, so the full patch behind one person is a quarter of a million
    # pixels and averaging it for a yes/no answer cost more than drawing the
    # rim did - 20ms a frame, measured, in rooms that never light one. A
    # sixteenth of them gives the same average to a fraction of a level.
    mean = patch[::4, ::4].reshape(-1, patch.shape[2])[:, :3].mean(axis=0)
    lum = float(0.299 * mean[0] + 0.587 * mean[1] + 0.114 * mean[2])
    if lum >= RIM_DARK:
        return None
    k = min(1.0, (RIM_DARK - lum) / max(1.0, RIM_DARK - RIM_FLOOR))
    # toward white, but keeping the room's hue - and never fully white, which
    # is where a rim stops being light and starts being a sticker
    # Lifted by how dark it is, not to a fixed brightness. A rim as bright
    # in a dim room as on the night side of a planet is a sticker: the light
    # is supposed to be coming from the room it is in.
    _lift = RIM_LIFT * (0.55 + 0.45 * k)
    col = tuple(int(min(246.0, c + (238.0 - c) * _lift)) for c in mean[:3])
    return (k, col)


# --------------------------------------------------------------- reaching
# A held object appeared in a closed hand, fully formed, on the first frame of
# the beat that mentioned it. Nothing else in the picture does that - the body
# settles, the mood arrives, the camera drifts - and a cup that simply exists
# is the one thing on screen that was never anywhere else.
#
# What it does NOT do is walk across the room to a table. There is no table:
# scenes are painted bitmaps and the props in them are part of the wall. What
# it does is the thing a person on camera actually does, which is bring the
# object UP into the shot - out of a pocket, off a desk below frame, from down
# by their side - so the hand arrives with it instead of the object arriving
# in the hand.
REACH_T = 0.44            # how long it takes to bring something up
REACH_DOWN = 152.0        # how far below the hold the hand starts
REACH_BACK = 34.0         # and how far behind


def _reach(beat_t):
    """How far the hand still has to come. 1 at the top of the beat, 0 once
    it has arrived.

    Squared, not smoothed at both ends: an arm bringing something up is
    fastest at the start and slowest at the finish, because it is being
    stopped on purpose. A symmetrical ease would read as the object being
    carried by the frame rather than by the person.
    """
    if beat_t is None or beat_t <= 0.0:
        return 1.0
    if beat_t >= REACH_T:
        return 0.0
    return (1.0 - beat_t / REACH_T) ** 2.1


# ------------------------------------------------------------------- tone
# Four numbers, and what each one is for:
#
#   idle    how much the body moves when it is doing nothing. Comedy wants a
#           figure that is always slightly alive. A survivor on day nine is
#           not; stillness is the performance.
#   move    how far the camera travels on a push or a drift. The move itself
#           stays - a frame that never moves is dead - but it goes from a
#           shove to a drift you notice afterwards.
#   line    how heavy the ink is. A thick outline is a cartoon convention and
#           it is doing a lot of the comedy on its own.
#   wash    how far the colour is pulled toward grey, and how much the
#           contrast comes down. Not a filter over the top: the same grade
#           path the rooms already use.
TONES = {
    'normal': dict(idle=1.00, move=1.00, line=1.00, wash=0.00, con=1.00),
    'doc':    dict(idle=0.42, move=0.55, line=0.86, wash=0.34, con=0.94),
}
TONE = ['normal']


def tone():
    return TONES.get(TONE[0], TONES['normal'])


def tone_grade(a):
    """Pull the colour toward grey. Last, over everything, including text.

    Over the captions deliberately, and for the same reason the grain is:
    a grade that stops at the edge of the text draws a rectangle around the
    text. A subtitle in a muted film is muted too.
    """
    t = tone()
    if not t['wash'] and t['con'] == 1.0:
        return a
    f = a.astype(np.float32)
    grey = (f[:, :, 0] * 0.299 + f[:, :, 1] * 0.587 +
            f[:, :, 2] * 0.114)[:, :, None]
    f = f + (grey - f) * t['wash']
    f = (f - 128.0) * t['con'] + 128.0
    return np.clip(f, 0, 255).astype(np.uint8)


EMOTE_T = 0.28            # how long a face takes to change its mind


def _emote_mix(beat_t):
    """How much of the OLD mood is still on the face. 1 down to 0.

    A quarter of a second, which is about what a face takes. Shorter and it
    is a cut with extra steps; longer and the performance goes soft - the
    thing being animated here is the ARRIVAL of an expression, not a slow
    dissolve between two of them.
    """
    if beat_t is None or beat_t <= 0.0:
        return 1.0
    if beat_t >= EMOTE_T:
        return 0.0
    k = beat_t / EMOTE_T
    return 1.0 - (k * k * (3.0 - 2.0 * k))


def _listen_nods(seed, beat_t):
    """Where this listener is in their own nod cycle. 0 = not nodding.

    The period comes off the name, like the breath and the blink, for the
    same reason: two people nodding on the same frame is not two people
    agreeing, it is one puppet with two heads. The offset is separate from
    the period so two characters who happen to land on a similar rhythm
    still do not start together.
    """
    h = zlib.crc32(('nod' + str(seed)).encode())
    per = NOD_MIN + (h % 977) / 977.0 * (NOD_MAX - NOD_MIN)
    off = ((h >> 11) % 613) / 613.0 * per
    ph = ((float(beat_t or 0.0) + off) % per) / per
    win = NOD_DUR / per
    if ph > win:
        return 0.0, bool(h & 4)
    return min(1.0, ph / win), bool(h & 4)


def _nod_curve(u):
    """Down fast, back up slow. Never the other way round.

    A nod that rises first is a flinch, and a nod that returns as fast as it
    fell is a machine - the weight of a head is entirely in how much longer
    it takes to come back up than it took to drop.
    """
    if u <= 0.0:
        return 0.0
    if u < 0.34:
        k = u / 0.34
        return k * k * (3.0 - 2.0 * k)
    k = (u - 0.34) / 0.66
    return max(0.0, 1.0 - k) ** 1.7


def _settle(t):
    """An overshoot that dies. 1 at the top of the beat, nothing by SETTLE_T.

    A decaying cosine rather than an ease: an ease arrives and stops, which
    is what a machine does. This goes slightly too far and comes back, which
    is what a body does.
    """
    if t is None or t <= 0.0 or t >= SETTLE_T:
        return 0.0
    k = t / SETTLE_T
    return (1.0 - k) ** 2 * math.cos(k * math.pi * 2.2)


def _ease(t):
    """Slow in, slow out. A camera that starts and stops at full speed is the
    single most obvious tell that nobody moved it by hand."""
    t = min(1.0, max(0.0, t))
    return t * t * (3.0 - 2.0 * t)


# ---------------------------------------------------------------- the look
# Three passes over the FINISHED frame. None of them can break a pose or a
# place, because none of them knows what a pose or a place is - which is why
# they are safe to put in front of everything else and why every video
# already made improves by being re-rendered.
#
# What they are actually for: this engine draws a mathematically perfect
# picture. Every line lands exactly where the arithmetic said, the same
# colour arrives at the same pixel every time, and nothing has ever touched
# it. That perfection is itself the tell. A camera has never been that still,
# a lens has never been that even, and film has never been that clean.
LOOK_ON = [True]

# 1. HANDHELD. Not a shake - a drift. Two slow waves at frequencies that do
#    not divide into each other, so the pattern never repeats and the eye
#    never finds the loop. Three pixels at 1080 wide, which is under a third
#    of one percent and is not consciously visible at all. It is not meant to
#    be seen; it is meant to stop the frame being still.
HAND_PX = 3.4
HAND_PAD = 7          # room to drift in, on a shot the camera was not cropping

# 2. GRADE. A room has a colour and every shot in it should carry that
#    colour. Values are (warm, cool, lift, contrast): warm pushes red up and
#    blue down, lift raises the blacks, contrast pulls away from mid grey.
#    The planets are the strongest because they are the least like Earth.
SCENE_GRADE = {
    'venus':    (0.16, -0.10, 0.05, 1.04),
    'mercury':  (-0.04, 0.06, -0.03, 1.14),
    'marsbare': (0.12, -0.06, 0.03, 1.02),
    'mars':     (0.10, -0.05, 0.02, 1.02),
    'moon':     (-0.03, 0.05, -0.02, 1.10),
    'space':    (-0.04, 0.07, -0.02, 1.08),
    'station':  (-0.05, 0.07, 0.02, 1.05),
    'gamingroom': (-0.07, 0.10, 0.03, 1.06),
    'creatorstudio': (0.05, 0.02, 0.04, 0.98),
    'driveway': (0.04, 0.02, 0.01, 1.03),
    'carinterior': (-0.03, 0.04, 0.02, 1.04),
    'closet':   (0.05, 0.00, 0.03, 1.00),
    'vanity':   (0.07, -0.02, 0.04, 0.99),
    'gym': (-0.02, 0.04, 0.00, 1.05),
    'weightroom': (-0.03, 0.05, -0.01, 1.07),
    'cave': (-0.02, 0.05, -0.03, 1.09),
    'forest': (-0.04, 0.02, 0.01, 1.03),
    'desert': (0.12, -0.07, 0.04, 1.02),
    'snow': (-0.04, 0.06, 0.04, 1.02),
    'underwater': (-0.10, 0.12, 0.00, 1.04),
}

# 3. GRAIN and vignette. The grain is generated at half size and doubled up,
#    because real grain clumps - a per-pixel random field looks like digital
#    noise, which is the opposite of what this is for. Six fields, cycled, so
#    it never sits still and never costs anything to make.
# Named apart from the GRAIN in finish(), which is a DIFFERENT grain that
# has been in this engine since long before the look pass. Two module
# globals with the same name meant the second silently replaced the
# first, so every frame got grain twice - once here and once there - and
# the old one had its strength changed by an edit that never mentioned
# it. That is the whole of what 'distortion' turned out to be.
FILM_GRAIN = 0.0      # 0 is clean. 3 is a texture. 7 is noise.
VIGNETTE = 0.0        # darkened corners. Off: this art is flat on purpose.
_grain_cache = {}
_vig_cache = {}


def _grain_fields(w, h):
    key = (w, h)
    if key not in _grain_cache:
        r = np.random.RandomState(20260911)
        # ROUNDING UP. Half of 405 is 202, doubled is 404, and a 404-row
        # field cannot be laid over a 405-row frame - it raised a broadcast
        # error and took every frame of that size with it. Nothing in the
        # video cuts is an odd size, so this went unnoticed until the editor
        # asked for a 720x405 preview and got a broken picture instead of a
        # shot. Rounding up always covers; the slice takes the frame back
        # down to exactly its own size.
        hw, hh = max(1, (w + 1) // 2), max(1, (h + 1) // 2)
        out = []
        for _ in range(6):
            n = r.normal(0.0, 1.0, (hh, hw)).astype(np.float32)
            n = np.repeat(np.repeat(n, 2, axis=0), 2, axis=1)[:h, :w]
            assert n.shape == (h, w), n.shape
            out.append(n)
        _grain_cache[key] = out
    return _grain_cache[key]


def _vignette(w, h):
    key = (w, h)
    if key not in _vig_cache:
        yy = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
        rr = np.sqrt(xx * xx + yy * yy) / 1.4142
        _vig_cache[key] = (1.0 - VIGNETTE * np.clip(rr, 0, 1) ** 2.2)[:, :, None]
    return _vig_cache[key]


def handheld(idx):
    """How far the camera has drifted this frame, in render pixels."""
    if not LOOK_ON[0]:
        return 0.0, 0.0
    tt = idx / float(FPS)
    dx = (math.sin(tt * 1.37) * 0.62 + math.sin(tt * 0.41 + 1.9) * 0.38)
    dy = (math.sin(tt * 1.09 + 0.7) * 0.58 + math.sin(tt * 0.33 + 3.1) * 0.42)
    k = HAND_PX * (RW / 1080.0)
    return dx * k, dy * k


def scene_grade(a, bg):
    """Give the room its colour. Runs before the captions, so a subtitle
    stays white in a red room - same reasoning as the variant grade."""
    g = SCENE_GRADE.get(str(bg or ''))
    if not g or not LOOK_ON[0]:
        return a
    warm, cool, lift, con = g
    f = a.astype(np.float32)
    f[:, :, 0] *= (1.0 + warm)
    f[:, :, 2] *= (1.0 + cool)
    f = (f - 128.0) * con + 128.0
    f += lift * 255.0
    return np.clip(f, 0, 255).astype(np.uint8)


def film(a, idx):
    """Grain and a vignette, last of everything.

    Over the captions as well, deliberately. Grain that stops at the edge of
    the text draws a rectangle around the text, which is worse than no grain
    at all.
    """
    if not LOOK_ON[0]:
        return a
    h, w = a.shape[0], a.shape[1]
    f = a.astype(np.float32) * _vignette(w, h)
    # Held for two frames, not one. Grain is the worst thing you can hand a
    # video encoder: a fresh random field every frame defeats motion
    # prediction completely, and h.264 ends up storing every frame whole.
    # Measured on sixty frames at 1080x1920: 443KB with the look off, 5297KB
    # with new grain every frame, 3946KB holding it two. At twelve frames a
    # second it still changes six times a second, which reads as moving.
    #
    # It is still expensive and there is no version of this that is not.
    # Flat vector art compresses to almost nothing; grain moves it to the
    # bitrate of ordinary video. That is the actual trade and GRAIN is the
    # dial for it.
    if FILM_GRAIN:
        f += _grain_fields(w, h)[int(idx // (2 * fscale())) % 6][:, :, None] \
             * FILM_GRAIN
    return np.clip(f, 0, 255).astype(np.uint8)


# ------------------------------------------------------------ scene props
# A prop is one of the drawings in places.PROPS, put down at a spot in the
# room and allowed to move. Fields, and what each is for:
#
#   x, y    where it is, in percent of the frame. y is where it STANDS, so
#           an object keeps its feet on the floor when it changes size.
#   size    how tall, in percent of frame height.
#   rot     degrees. The one that turns a stop into a crash.
#   fade    0..1, for arriving and leaving.
PROP_FIELDS = ('x', 'y', 'size', 'rot', 'fade')
# Where things stand in depth. The cast occupies the middle, which is what
# lets a prop be put between two people rather than only in front of or
# behind all of them.
Z_BACK_ROW = 44.0        # the staggered back row of a group
Z_FRONT_ROW = 56.0       # and the front row
Z_DEFAULT = 35.0         # a prop nobody gave a depth: furniture, behind
Z_FRONT = 75.0           # what the word 'front' means
_PROP_PAL = [None]


def _prop_palette():
    """places wants a fuller palette than the renderer's own."""
    if _PROP_PAL[0] is None or _PROP_PAL[0][0] is not THEME:
        _PROP_PAL[0] = (THEME, _pl.palette(P, INK))
    return _PROP_PAL[0][1]


# ---------------------------------------------------------- how it moves
# Each returns progress 0..1 for input 0..1, and is allowed to leave that
# range in the middle - going past 1 is overshoot, going below 0 is
# anticipation. Every one lands EXACTLY on 1 at the end, because the final
# state of a prop carries into the next shot and "nearly there" would drift.
def _m_glide(u):
    """Slow in, slow out. What everything used to do, kept as a default."""
    return u * u * (3.0 - 2.0 * u)


def _m_spring(u):
    """Set off, arrive, go slightly too far, come back.

    A plain decaying cosine was the obvious thing and was wrong: it starts
    at MAXIMUM velocity, so a prop sitting still appeared to teleport on the
    first frame. Measured 6 to 36 percent of frame in two frames. A thing
    that is going to overshoot still has to accelerate first.

    So: a third of the time accelerating, then a damped oscillation about
    the target. Written as a closed form rather than integrated, because
    beats render out of order across processes and an integrator would need
    the frame before it.
    """
    if u < 0.34:
        k = u / 0.34
        return 0.62 * k * k
    k = (u - 0.34) / 0.66
    return 1.0 - 0.38 * math.exp(-2.2 * k) * math.cos(5.0 * k)


def _m_drive(u):
    """Nearly constant speed, with the ends taken off. For pass-throughs -
    a bus crossing frame is not easing into anything."""
    return u * 0.78 + (u * u * (3.0 - 2.0 * u)) * 0.22


def _m_hit(u):
    """Pull back, snap across, stop dead, ring.

    The anticipation is 18% of the time and 6% of the distance BACKWARDS,
    which is about the smallest pull-back that still reads at 24fps.
    """
    if u < 0.18:
        k = u / 0.18
        return -0.06 * (k * k * (3.0 - 2.0 * k))
    k = (u - 0.18) / 0.82
    base = -0.06 + 1.06 * (1.0 - (1.0 - k) ** 3)
    return base + math.exp(-9.0 * k) * math.sin(k * 34.0) * 0.045 * (1 - k)


def _m_toss(u):
    """Out and down, like something thrown. The arc is added separately;
    this is only the along-the-path part."""
    return u ** 0.72


MOTIONS = {'glide': _m_glide, 'spring': _m_spring, 'drive': _m_drive,
           'hit': _m_hit, 'toss': _m_toss}
# How much each style bulges away from a straight line, as a fraction of the
# distance travelled. Nothing alive or thrown goes in a straight line.
MOTION_ARC = {'glide': 0.0, 'spring': 0.0, 'drive': 0.0,
              'hit': 0.0, 'toss': 0.42}
# Both of these are keyed to how far a thing travels in ONE FRAME, as a
# fraction of the frame. Calibrated against a real move: a car crossing 56%
# of frame in 1.1 seconds covers about 2% of frame per frame at 24fps, and
# that is fast enough to want both.
SQUASH = 2.6             # stretch along the path, per frame-fraction of speed
SQUASH_AT = 0.004        # below this it is just noise
SMEAR_AT = 0.010         # and this is where repeats start to help
SMEAR_COPIES = 3
SMEAR_BACK = 0.72        # how far back down the path the copies trail


def _anim_k(an, now, d, beat):
    """This animation's eased progress, and its raw 0..1 clock."""
    f0 = an.get('at')
    if isinstance(f0, str):
        f0 = cue_seconds(beat.get('id'), beat.get('line'), f0, d)
    f0 = float(f0 or 0.0)
    span = float(an.get('over') or 0.0) or max(0.35, d * 0.30)
    if now <= f0:
        return 0.0, 0.0
    if now >= f0 + span:
        return 1.0, 1.0
    u = (now - f0) / span
    return MOTIONS.get(an.get('how') or 'glide', _m_glide)(u), u


def prop_state(pr, t, dur, beat):
    """Where this prop is, right now, and how fast it is going.

    `vx`/`vy` are not decoration - they drive the squash and the smear, so
    that a thing looks fast because it IS fast rather than because a script
    remembered to say so.
    """
    d = float(dur or 0.0)
    now = float(t) * d

    def at(now_):
        st = dict(x=float(pr.get('x', 50)), y=float(pr.get('y', 90)),
                  size=float(pr.get('size', 20)), rot=0.0, fade=1.0)
        for an in (pr.get('anims') or []):
            k, u = _anim_k(an, now_, d, beat)
            fld = an['field']
            src = st[fld]
            st[fld] = src + (float(an['to']) - src) * k
            # The arc. Applied across the direction of travel, so a thing
            # moving sideways rises and falls, and a thing already moving
            # vertically is left alone.
            arc = MOTION_ARC.get(an.get('how') or 'glide', 0.0)
            if arc and fld == 'x' and 0.0 < u < 1.0:
                st['y'] -= abs(float(an['to']) - src) * arc * \
                    math.sin(u * math.pi) * 0.42
        return st

    st = at(now)
    dt = 1.0 / float(FPS)
    prev = at(max(0.0, now - dt))
    st['vx'] = (st['x'] - prev['x']) / dt if d else 0.0
    st['vy'] = (st['y'] - prev['y']) / dt if d else 0.0
    return st


def _shot_subject(b, t, dur):
    """The prop this shot is framed on, if the script named one.

    `[shots] wide | close on car` means two different things depending on
    whether `car` is a word in the line or a prop in the room, and a prop
    wins - if you have put a car in the scene and asked for a close on the
    car, you meant the car.
    """
    nm, _lt, si = shot_at(b, t, dur)
    plan = shot_plan(b, dur)
    sl = b.get('shots')
    if not sl or si >= len(sl):
        return None
    want = sl[si][1]
    if not want:
        return None
    return prop_here(b, want, t, dur)


# ------------------------------------------------------------- ambience
# kind: how many, how big (fraction of frame), how fast (frames per second
# across the frame), and how strongly it shows.
AMBIENCE = {
    'mote':   (14, 0.0035, 0.018, 0.30),   # dust, indoors, in the light
    'cloud':  (3,  0.090,  0.012, 0.22),   # slow, high, barely there
    'leaf':   (7,  0.010,  0.055, 0.42),   # falls and sways
    'bubble': (14, 0.009,  0.090, 0.62),   # rises, wobbles
    'ember':  (9,  0.005,  0.070, 0.55),   # rises, fades out
    'snow':   (26, 0.006,  0.075, 0.55),
    'rain':   (34, 0.003,  0.520, 0.35),
}
# Which places get what. Deliberately sparse: most rooms get dust and
# nothing else, because most rooms are just rooms.
AMBIENT_FOR = {
    'sky': ('cloud',), 'street': ('cloud',), 'field': ('cloud',),
    'beach': ('cloud',), 'mountain': ('cloud',), 'campsite': ('cloud',),
    'jungle': ('leaf', 'mote'), 'creek': ('leaf',), 'canopy': ('cloud',),
    'forest': ('leaf',), 'water': ('bubble',), 'cave': ('mote',),
    'room': ('mote',), 'box': ('mote',), 'aisle': ('mote',),
    'hall': ('ember', 'mote'), 'stone': ('mote',),
}
AMBIENT_ON = [True]
_amb_cache = {}


def ambient_kinds(bg):
    """What moves in this place. Resolved through the place recipe, so a
    scene and every alias of it agree without a second table."""
    key = str(bg or '')
    if key in _amb_cache:
        return _amb_cache[key]
    shell = key
    try:
        if key in _pl.PLACES:
            shell = _pl.PLACES[key].get('shell') or key
    except Exception:
        pass
    # Anywhere not named gets dust. Dust in the air is true of every room
    # and most outdoors, and a place with NOTHING moving in it is the thing
    # this whole pass exists to stop - the interiors were the worst of it,
    # and they are most of the scenes.
    out = AMBIENT_FOR.get(key) or AMBIENT_FOR.get(shell) or ('mote',)
    _amb_cache[key] = out
    return out


def draw_ambient(img, bg, idx):
    """Environmental motion, over the painted room and under everything else.

    Positions come from a hash of the index rather than from stored state,
    for the same reason every curve here is a closed form: beats render out
    of order in separate processes, and there is no previous frame to carry
    anything in.
    """
    if not AMBIENT_ON[0] or THEME.get("engine") == "pixel":
        return
    kinds = ambient_kinds(bg)
    if not kinds:
        return
    tt = idx / float(FPS)
    d = ImageDraw.Draw(img, 'RGBA')
    for kind in kinds:
        n, sz, spd, alpha = AMBIENCE[kind]
        # A bubble drawn in the water colour is invisible in water, which is
        # where bubbles are. It wants to be brighter than what it is in.
        col = P['white'] if kind in ('mote', 'cloud', 'snow', 'bubble') else (
            P['yellow'] if kind == 'ember' else P['leaf'])
        a = int(255 * alpha)
        for i in range(n):
            h = ((i * 2654435761) ^ 0x9E3779B9) & 0xFFFFFF
            fx = ((h & 0xFFF) / 4095.0)
            fy = (((h >> 12) & 0xFFF) / 4095.0)
            wob = 0.6 + ((h >> 5) & 7) / 10.0
            r = max(1.0, RH * sz * (0.6 + ((h >> 9) & 7) / 7.0))
            if kind in ('bubble', 'ember'):
                y = (fy - tt * spd * wob) % 1.0
                x = fx + math.sin(tt * 1.6 * wob + i) * 0.012
                if kind == 'ember':
                    a2 = int(a * max(0.0, y) ** 0.8)
                else:
                    a2 = a
            elif kind in ('leaf', 'snow', 'rain'):
                y = (fy + tt * spd * wob) % 1.0
                x = fx + math.sin(tt * (0.8 if kind != 'rain' else 0.0)
                                  * wob + i) * 0.03
                a2 = a
            else:                                   # cloud, mote: drift across
                x = (fx + tt * spd * wob) % 1.12 - 0.06
                y = fy * (0.42 if kind == 'cloud' else 1.0) + \
                    math.sin(tt * 0.5 * wob + i) * 0.010
                a2 = a
            px, py = x * RW, y * RH
            if kind == 'cloud':
                d.ellipse([px - r * 1.9, py - r * 0.5,
                           px + r * 1.9, py + r * 0.5], fill=col + (a2,))
                d.ellipse([px - r * 0.9, py - r * 0.85,
                           px + r * 0.9, py + r * 0.45], fill=col + (a2,))
            elif kind == 'rain':
                d.line([px, py, px - r * 1.2, py + r * 14], fill=col + (a2,),
                       width=max(1, int(r)))
            else:
                d.ellipse([px - r, py - r, px + r, py + r], fill=col + (a2,))


# ------------------------------------------------------------------ events
# The director's timeline, drawn onto the finished frame.
#
# Onto the FINISHED frame, after the grade and before the captions, for the
# same reason the effects are: a label is a thing the editor put on top of
# the picture, not a thing in the room, and grading it with the room makes
# it look like it was always there - which is the one thing a label must
# never look like.
DIRECTOR = [False]          # off; a script turns it on with DIRECTOR: on
DEBUG_TIMELINE = [False]    # and the overlay is separate again


def _ev_ease(u):
    """In fast, out slow, with a small overshoot. A label that arrives at
    constant speed reads as a slide rather than as a pop."""
    if u < 0.24:
        k = u / 0.24
        return (k * k * (3.0 - 2.0 * k)) * 1.08
    return 1.08 - 0.08 * ((u - 0.24) / 0.76)


def _ev_alpha(u):
    """Full for most of the event, gone at both ends."""
    if u < 0.12:
        return u / 0.12
    if u > 0.86:
        return max(0.0, (1.0 - u) / 0.14)
    return 1.0


def _ev_text_pop(im, e, u, subj):
    """A word or a number, arriving. The genre's one piece of typography."""
    d = ImageDraw.Draw(im, 'RGBA')
    txt = _no_tofu(str(e.get('text') or '').strip())
    if not txt:
        return
    a = _ev_alpha(u)
    if a <= 0.02:
        return
    sc = 0.72 + 0.28 * _ev_ease(min(1.0, u / 0.45))
    fs = max(14, int(OH * 0.072 * sc))
    f = cfont(fs)
    w = f.getlength(txt)
    cx = OW * 0.5
    cy = OH * (0.20 if str(e.get('where')) == 'upper' else 0.30)
    pad = fs * 0.34
    # A slab behind it, because this style has no drop shadow and a word
    # over a busy valley is a word nobody reads.
    d.rounded_rectangle([cx - w / 2 - pad, cy - pad * 0.7,
                         cx + w / 2 + pad, cy + fs + pad * 0.5],
                        radius=int(pad * 0.5),
                        fill=INK[:3] + (int(216 * a),))
    d.text((cx, cy), txt, font=f, anchor="ma",
           fill=P['white'][:3] + (int(255 * a),))


def _ev_circle(im, e, u, subj):
    """A hand-drawn ring round whatever the shot is about, drawn ON.

    Not a clean ellipse - it is scribbled round in one and a bit turns,
    over-running where it started, because that is what somebody circling
    something on paper actually does and this style is meant to look like
    somebody did it.
    """
    d = ImageDraw.Draw(im, 'RGBA')
    a = _ev_alpha(u)
    if a <= 0.02:
        return
    cx, cy = subj
    rx, ry = OW * 0.115, OH * 0.155
    turns = 1.18
    n = 74
    k = max(2, int(n * min(1.0, u / 0.55)))       # drawn on over time
    r = _rng('ev%d' % int(cx))
    pts = []
    for i in range(k):
        th = -1.6 + (i / float(n - 1)) * turns * 2.0 * math.pi
        w = 1.0 + r.uniform(-0.035, 0.035)
        pts.append((cx + math.cos(th) * rx * w,
                    cy + math.sin(th) * ry * w))
    if len(pts) > 1:
        d.line(pts, fill=P['red'][:3] + (int(228 * a),),
               width=max(3, int(OH * 0.008)), joint='curve')


def _ev_marker(im, e, u, subj):
    """A short underline with a kick on the end. The cheapest emphasis
    there is, and the one that survives being small."""
    d = ImageDraw.Draw(im, 'RGBA')
    a = _ev_alpha(u)
    if a <= 0.02:
        return
    cx, cy = subj
    w = OW * 0.16 * min(1.0, u / 0.4)
    y = cy + OH * 0.14
    d.line([(cx - w, y), (cx + w, y + OH * 0.004)],
           fill=P['red'][:3] + (int(230 * a),),
           width=max(3, int(OH * 0.009)))


EVENT_DRAW = {
    'text_pop': _ev_text_pop,
    'label': _ev_text_pop,
    'circle_highlight': _ev_circle,
    'prop_highlight': _ev_marker,
}


def draw_events(im, beat, t, dur, events=None):
    """Everything the director scheduled for this instant.

    `t` is beat-local seconds, not a fraction, because an event list is
    written in seconds and converting at every lookup is how a timeline
    quietly drifts.
    """
    if not DIRECTOR[0]:
        return
    evs = events if events is not None else beat.get('_events') or []
    if not evs:
        return
    subj = (OW * 0.5, OH * 0.42)
    for e in _dir.active(evs, t):
        fn = EVENT_DRAW.get(str(e.get('type')))
        if fn is None:
            continue                      # in the vocabulary, not yet drawn
        try:
            fn(im, e, _dir.progress(e, t), subj)
        except Exception:
            continue


def draw_timeline(im, beat, t, dur, events=None):
    """The debug overlay: what is on screen and why.

    Deliberately ugly and deliberately in the corner. It exists to be read
    while something is wrong, not to be looked at.
    """
    if not DEBUG_TIMELINE[0]:
        return
    evs = events if events is not None else beat.get('_events') or []
    d = ImageDraw.Draw(im, 'RGBA')
    fs = max(10, int(OH * 0.022))
    f = cfont(fs, bold=False)
    live = _dir.active(evs, t)
    lines = ["SCENE %s  %s" % (beat.get('id'), beat.get('bg')),
             "TIME  %.2f / %.2f   L%d" % (t, dur, _dir.level(beat)),
             "ACTIVE %d of %d" % (len(live), len(evs))]
    for e in live[:6]:
        lines.append("  %.2f-%.2f %s %s" % (
            e.get('start', 0), e.get('end', 0), e.get('type'),
            e.get('text') or e.get('which') or e.get('asset') or ''))
    for c in (beat.get('chars') or [])[:4]:
        lines.append("  %s %s/%s" % (c[0], c[2], c[3]))
    h = fs * 1.35 * len(lines) + fs
    d.rectangle([0, 0, OW * 0.42, h], fill=(0, 0, 0, 170))
    for i, ln in enumerate(lines):
        d.text((fs * 0.5, fs * 0.5 + i * fs * 1.35), ln[:64], font=f,
               fill=(120, 255, 160, 255))
    # the bar, so you can see where in the beat you are
    y = h - fs * 0.4
    d.rectangle([0, y, OW * 0.42, y + 3], fill=(60, 90, 70, 200))
    d.rectangle([0, y, OW * 0.42 * min(1.0, t / max(0.01, dur)), y + 3],
                fill=(120, 255, 160, 255))
    for e in evs:
        x = OW * 0.42 * min(1.0, float(e.get('start', 0)) / max(0.01, dur))
        d.rectangle([x - 1, y - 4, x + 1, y + 6], fill=(255, 210, 90, 230))


# ------------------------------------------------------------- inserts
# A HELD object drawn at s=1 stands about this tall, so a script can ask for
# a size in percent of frame like every other prop and get it.
HELD_UNIT = 78.0


# A screen is wider than it is tall unless a script says otherwise. The
# first version of this was a phone standing on its end, which is a correct
# drawing of a phone and a bad shot: at any height worth reading it is
# taller than everything else in the frame, so it cannot share one.
SCREEN_ASPECT = {'wide': 1.62, 'phone': 0.50}
SCREEN_MAX_W = 0.60       # of the frame, whatever the script asked for
SCREEN_MAX_H = 0.78       # and the same in the other direction, for a phone


def _ins_screen(d, cx, by, h, seed, lines=(), playing=False, shape='wide'):
    """A screen with words on it. The shot the reference videos live on.

    Two rules do most of the work here, and the first version broke both.

    The frame is the same thickness all the way round. It was worked out
    from the object's HEIGHT and then used on all four sides, so on a tall
    phone the sides came out four times heavier than the top and the thing
    read as a slab with a slot in it.

    And the picture fills the screen. It was split into a dark video band
    with a white card of text under it, which is two rectangles stacked, not
    a screen. A title over the bottom of the picture is what a player
    actually looks like, and it keeps the object reading as one shape.
    """
    asp = SCREEN_ASPECT.get(str(shape), SCREEN_ASPECT['wide'])
    w = h * asp
    # The only prop with a ceiling on it, because it is the only one whose
    # natural size is "as large as it will go". Past that it stops being an
    # insert and becomes the frame, and a size in the script quietly means
    # nothing. Shrink both together so the shape survives.
    k = min(1.0, (RW * SCREEN_MAX_W) / w, (RH * SCREEN_MAX_H) / h)
    if k < 1.0:
        w, h = w * k, h * k
    wide = asp > 1.0
    foot = h * 0.17 if wide else 0.0
    bot = by - foot
    top = bot - (h - foot)
    bh = bot - top
    # Slate rather than near-black. The outline is black, and a black frame
    # under a black line has no shape at all - it was reading as one dark
    # mass with a hole in it.
    body = _blend(INK, P['white'], 0.26)
    lw = max(2, min(w, bh) * 0.032)
    # Even, and off the SMALLER side - which is the whole fix.
    bez = min(w, bh) * (0.062 if wide else 0.055)
    chin = bez * (1.0 if wide else 2.4)

    if wide:
        # A monitor stands on something. Without it the screen floats, and a
        # floating rectangle is a graphic rather than an object in a room.
        nb = w * 0.052
        blob(d, jpts([(cx - nb, bot - bh * 0.02), (cx + nb, bot - bh * 0.02),
                      (cx + nb * 1.5, by - foot * 0.30),
                      (cx - nb * 1.5, by - foot * 0.30)],
                     seed + 'scn', lw * 0.3, 2)[:-1],
             _blend(body, INK, 0.30), lw, seed + 'scn')
        fw = w * 0.21
        blob(d, jpts([(cx - fw * 0.78, by - foot * 0.34),
                      (cx + fw * 0.78, by - foot * 0.34),
                      (cx + fw, by), (cx - fw, by)],
                     seed + 'scf', lw * 0.3, 2)[:-1],
             _blend(body, INK, 0.12), lw, seed + 'scf')

    blob(d, jpts([(cx - w / 2, top), (cx + w / 2, top),
                  (cx + w / 2, bot), (cx - w / 2, bot)],
                 seed + 'scb', lw * 0.35, 3)[:-1], body, lw * 1.3,
         seed + 'scb')
    ix0, iy0 = cx - w * 0.5 + bez, top + bez
    ix1, iy1 = cx + w * 0.5 - bez, bot - chin
    iw, ih = ix1 - ix0, iy1 - iy0
    if iw < 4 or ih < 4:
        return
    if not wide:
        # the one detail that says phone rather than small monitor
        d.rounded_rectangle([cx - w * 0.15, iy1 + chin * 0.36,
                             cx + w * 0.15, iy1 + chin * 0.60],
                            radius=max(1, chin * 0.12),
                            fill=_blend(body, P['white'], 0.40))

    pad = min(iw, ih) * 0.065
    _ls = [_no_tofu(str(x)) for x in list(lines)[:6] if str(x).strip()]

    if playing:
        # The picture fills the screen, the title sits over the bottom of it
        # on a scrim, and the bar under that has got somewhere. Three things
        # that together say "a video, part way through" - which is the only
        # thing this shot is ever for.
        d.rectangle([ix0, iy0, ix1, iy1], fill=_blend(INK, P['white'], 0.13))
        pw = min(iw, ih) * 0.26
        pcy = iy0 + ih * 0.44
        d.polygon([(cx - pw * 0.40, pcy - pw * 0.58),
                   (cx - pw * 0.40, pcy + pw * 0.58),
                   (cx + pw * 0.68, pcy)], fill=P['white'])
        sc = iy1 - ih * (0.40 if _ls else 0.16)
        d.rectangle([ix0, sc, ix1, iy1], fill=_blend(INK, P['white'], 0.05))
        byy = iy1 - ih * 0.085
        bhh = max(1.0, ih * 0.035)
        d.rectangle([ix0 + pad, byy, ix1 - pad, byy + bhh],
                    fill=_blend(P['white'], INK, 0.58))
        d.rectangle([ix0 + pad, byy, ix0 + pad + (iw - pad * 2) * 0.38,
                     byy + bhh], fill=P['red'])
        _screen_text(d, _ls, cx, sc + pad * 0.7, iw - pad * 2,
                     byy - sc - pad * 1.2, P['white'])
    else:
        d.rectangle([ix0, iy0, ix1, iy1], fill=P['white'])
        _screen_text(d, _ls, cx, iy0 + pad, iw - pad * 2, ih - pad * 2, INK)


def _screen_text(d, lines, cx, ty, mw, mh, col):
    """Set a block of lines to fit a box, all at one size.

    One size for the block and not per line: shrinking the long line on its
    own gives a screen with three type sizes on it, which reads as a mistake
    rather than as a design.
    """
    if not lines or mw < 4 or mh < 4:
        return
    fs = max(7, int(mh / (len(lines) * 1.38)))
    f = cfont(fs)
    while fs > 7 and max(f.getlength(x) for x in lines) > mw:
        fs -= 1
        f = cfont(fs)
    y = ty + max(0.0, (mh - len(lines) * fs * 1.38) * 0.5)
    for i, ln in enumerate(lines):
        d.text((cx, y + i * fs * 1.38), ln, font=f, fill=col, anchor="ma")

# A hand, as four numbers per finger. Where it sits across the hand, how
# far up the tip goes, how thick it is, and how far the web beside it rises.
#
# These are measured proportions rather than invented ones: the middle
# finger is the longest, the index and ring are close and not equal, the
# little finger starts lower down the palm as well as ending sooner. Get
# those four lengths wrong and the drawing reads as a glove.
_FINGERS = ((-0.355, 1.045, 0.105),
            (-0.115, 1.120, 0.110),
            (0.125, 1.055, 0.103),
            (0.332, 0.905, 0.092))
_WEBS = (0.600, 0.720, 0.752, 0.728, 0.582)
# A finger has to be several times the width of the line that draws it. The
# first pass had a finger about three line-widths across, and the two sides
# of the outline met in the middle: eight black sticks instead of a hand.
HAND_LW = 0.026


def _ins_hand(d, cx, by, h, seed, face=1):
    """A hand, coming up from the bottom of frame.

    One outline, traced once - forearm, thumb, four fingers, back down the
    other side - rather than a palm with five separate marks laid on top of
    it. That is the whole difference. A hand is read by its edge, and five
    shapes that overlap have four edges too many; at insert size the eye
    finds them all and none of them is a hand.
    """
    # A fixed mid tone rather than one picked from the seed. A hand on its
    # own belongs to nobody in particular, and a seed that happened to land
    # on the palest skin drew a white glove.
    sk = char_colours(seed, 2, None)['skin']
    lw = max(2, h * HAND_LW)
    w = h * 0.58
    f = -1.0 if float(face or 1) < 0 else 1.0

    def _p(fx, fy):
        return (cx + w * fx * f, by - h * fy)

    # the forearm coming into frame, and the thumb swung out beside it
    pts = [_p(-0.285, -0.02), _p(-0.320, 0.150), _p(-0.395, 0.255),
           _p(-0.545, 0.320), _p(-0.715, 0.435), _p(-0.795, 0.530),
           _p(-0.775, 0.595), _p(-0.700, 0.610), _p(-0.600, 0.550),
           _p(-0.470, 0.455), _p(-0.425, 0.520)]
    for i, (fx, tip, hw) in enumerate(_FINGERS):
        # A relaxed hand fans very slightly. Very slightly: any more and the
        # gaps between the fingers start reading as the subject.
        lean = fx * 0.085
        pts += [_p(fx - hw, _WEBS[i]),
                _p(fx - hw * 0.94 + lean, tip - hw * 1.15),
                _p(fx - hw * 0.62 + lean, tip - hw * 0.25),
                _p(fx + lean, tip),
                _p(fx + hw * 0.62 + lean, tip - hw * 0.25),
                _p(fx + hw * 0.94 + lean, tip - hw * 1.15),
                _p(fx + hw, _WEBS[i + 1])]
    pts += [_p(0.400, 0.480), _p(0.405, 0.300), _p(0.355, 0.150),
            _p(0.320, -0.02)]
    blob(d, jpts(pts, seed + 'hnd', h * 0.009, 2)[:-1], sk, lw, seed + 'hnd')

    # Creases, in skin shaded down rather than in ink. Ink here would draw
    # the joints as hard as the outline and the hand would come apart into
    # segments again - the outline has to stay the strongest line in it.
    # One crease per finger, not two. Two is anatomically right and reads
    # as an old hand: at insert size every extra line inside a shape is
    # competing with the shape.
    cr = _blend(sk, INK, 0.24)
    cw = lw * 0.55
    for i, (fx, tip, hw) in enumerate(_FINGERS):
        lean = fx * 0.085
        base = (_WEBS[i] + _WEBS[i + 1]) * 0.5
        y = base + (tip - base) * 0.56
        lx = lean * 0.56
        stroke(d, [_p(fx - hw * 0.62 + lx, y), _p(fx + hw * 0.62 + lx,
                                                  y - 0.006)],
               cw, '%s%d' % (seed + 'cr', i), fill=cr)
    # the knuckle line, and the two creases across the palm under it
    stroke(d, [_p(-0.360, 0.555), _p(-0.090, 0.600), _p(0.150, 0.585),
               _p(0.360, 0.530)], cw, seed + 'knk', fill=cr)
    stroke(d, [_p(-0.340, 0.400), _p(-0.030, 0.440), _p(0.260, 0.395)],
           cw, seed + 'plm1', fill=cr)
    # and the base of the thumb, which is the one crease that changes the
    # silhouette's reading: without it the thumb is a fifth finger
    stroke(d, [_p(-0.430, 0.500), _p(-0.520, 0.390), _p(-0.560, 0.330)],
           cw, seed + 'thb', fill=cr)


def prop_here(beat, name, t, dur):
    """Where a named prop is right now, in 1280-space x and render y.

    The one function everything else in this file asks. A character looking
    at something, a camera framing something and a hand holding something
    are three uses of the same question.
    """
    for pr in (beat.get('props') or []):
        if str(pr.get('id')) == str(name):
            st = prop_state(pr, t, dur, beat)
            return (st['x'] * 12.8, RH * st['y'] / 100.0, st)
    return None


def draw_props(img, beat, t, dur, front=False, hands=None,
               lo=None, hi=None):
    """Draw the scene's movable objects onto the frame.

    Each one goes onto its own transparent tile and is pasted, which is what
    buys rotation and fading for nothing - and is also the only honest way to
    rotate a drawing made of wobbled outlines, since rotating the whole frame
    would soften every line in it.
    """
    carried = {str(k).lower(): v for k, v in
               (beat.get('carry') or {}).items()}
    held = set(carried.values())
    props = []
    for p in (beat.get('props') or []):
        pid = str(p.get('id'))
        # Anything in a hand is in front of the person holding it, whatever
        # depth it was given - otherwise they are holding it behind their
        # own back.
        z = Z_FRONT + 1.0 if pid in held else float(p.get('z', Z_DEFAULT))
        if lo is not None and not (lo <= z < hi):
            continue
        props.append((z, p))
    if not props:
        return
    # Near things over far things. Two props at the same depth still fall
    # back to the order they were written, which is the only answer left
    # and at least a predictable one.
    props.sort(key=lambda zp: zp[0])
    props = [p for _z, p in props]
    pal = _prop_palette()
    for pr in props:
        kind = str(pr.get('kind') or '')
        fn = _pl.PROPS.get(kind)
        if fn is None and kind not in HELD and kind not in ('screen', 'hand'):
            continue
        st = prop_state(pr, t, dur, beat)
        if st['fade'] <= 0.01:
            continue
        h = max(4.0, RH * st['size'] / 100.0)
        # A generous tile: some of these are much wider than they are tall,
        # and a clipped car is worse than no car.
        tw, th = int(h * 5.0), int(h * 3.2)
        if tw < 2 or th < 2:
            continue
        tile = Image.new('RGBA', (tw, th), (0, 0, 0, 0))
        _sd = str(pr.get('id', 'p'))
        try:
            if kind == 'screen':
                _ins_screen(ImageDraw.Draw(tile), tw * 0.5, th * 0.92, h, _sd,
                            pr.get('lines') or (), bool(pr.get('playing')),
                            str(pr.get('shape') or 'wide'))
            elif kind == 'hand':
                _ins_hand(ImageDraw.Draw(tile), tw * 0.5, th * 0.92, h, _sd)
            elif fn is None:
                # One of the eighteen things a character can hold, drawn at
                # whatever size the script asked for instead of at fist size.
                HELD[kind](ImageDraw.Draw(tile), tw * 0.5, th * 0.92,
                           h / HELD_UNIT, max(2, h * 0.055), _sd)
            else:
                fn(_pl.Pen.onto(tile, pal, INK, seed=_sd, unit=RH),
                   tw * 0.5, th * 0.92, h)
        except Exception:
            continue

        # ---- squash and stretch ------------------------------------
        # A fast thing is longer along its path and thinner across it, and
        # keeps roughly the volume it had. This is the principle that makes
        # weight read - without it a heavy object and a light one move
        # identically and only their drawings differ.
        sp = math.hypot(st.get('vx', 0.0), st.get('vy', 0.0)) / \
            (100.0 * float(FPS))
        if sp > SQUASH_AT:
            k = min(0.55, (sp - SQUASH_AT) * SQUASH)
            horiz = abs(st.get('vx', 0.0)) >= abs(st.get('vy', 0.0))
            sx = (1.0 + k) if horiz else (1.0 - k * 0.6)
            sy = (1.0 - k * 0.6) if horiz else (1.0 + k)
            nw, nh = max(2, int(tw * sx)), max(2, int(th * sy))
            tile = tile.resize((nw, nh), Image.BILINEAR)
            tw, th = nw, nh

        if abs(st['rot']) > 0.01:
            tile = tile.rotate(st['rot'], resample=Image.BICUBIC,
                               center=(tw * 0.5, th * 0.92))
        if st['fade'] < 0.999:
            al = tile.split()[3].point(lambda v: int(v * max(0.0, st['fade'])))
            tile.putalpha(al)
        cx = _x(st['x'] * 12.8)
        by = RH * st['y'] / 100.0
        # A carried prop ignores its own x and y entirely and goes where the
        # hand is. Its size still comes from the script, so a script can
        # hand somebody a crate or a cup and have both look right.
        _who = next((w for w, pid in carried.items()
                     if str(pid) == str(pr.get('id'))), None)
        if _who and hands and hands.get(_who) and hands[_who][0]:
            _hx, _hy, _hs = hands[_who][0]
            cx, by = _hx, _hy + th * 0.30

        # ---- the smear ---------------------------------------------
        # 2D animation does not blur a fast drawing, it REPEATS it down its
        # own path. Nearly free here: the prop is already a tile being
        # pasted, so it just gets pasted more than once, fainter each time.
        if sp > SMEAR_AT:
            back_x = -st.get('vx', 0.0) / float(FPS) * (RW / 100.0)
            back_y = -st.get('vy', 0.0) / float(FPS) * (RH / 100.0)
            for c in range(SMEAR_COPIES, 0, -1):
                f = c / float(SMEAR_COPIES)
                gh = tile.split()[3].point(
                    lambda v, _f=f: int(v * 0.30 * (1.0 - _f * 0.7)))
                ghost = tile.copy()
                ghost.putalpha(gh)
                img.paste(ghost,
                          (int(cx - tw * 0.5 + back_x * f * SMEAR_BACK),
                           int(by - th * 0.92 + back_y * f * SMEAR_BACK)),
                          ghost)
        img.paste(tile, (int(cx - tw * 0.5), int(by - th * 0.92)), tile)


def shot_plan(b, dur):
    """The shots this beat is cut into, as (name, start, end) in seconds.

    One entry for an ordinary beat, which is every beat ever written before
    this existed - so the whole pass is inert unless a script asks for it.
    """
    sl = b.get('shots')
    base = str(b.get('shot') or 'wide')
    d = float(dur or 0.0)
    if not sl or d <= 0:
        return [(base, 0.0, max(d, 1e6))]
    key = (b.get('id'), tuple(tuple(x) for x in sl), round(d, 3))
    if key in _SHOTPLAN:
        return _SHOTPLAN[key]
    n = len(sl)
    # Where each cut lands. A shot with a word attached goes when that word is
    # spoken; the rest divide what is left of the line evenly. Evenly is not a
    # guess - with no word given there is nothing better than equal thirds,
    # and equal thirds of a spoken line is already a cut every second or two.
    marks = [None] * n
    for i, (nm, word) in enumerate(sl):
        if word:
            at = cue_seconds(b.get('id'), b.get('line'), word, d)
            if at > 0.0:
                marks[i] = max(0.0, min(d - 0.12, at))
    marks[0] = 0.0
    # fill the gaps between known marks by spreading them out
    i = 0
    while i < n:
        if marks[i] is None:
            j = i
            while j < n and marks[j] is None:
                j += 1
            lo = marks[i - 1] if i > 0 else 0.0
            hi = marks[j] if j < n else d
            span = max(0.0, hi - lo)
            for k in range(i, j):
                marks[k] = lo + span * (k - i + 1) / float(j - i + 1)
            i = j
        else:
            i += 1
    # never let a cut run backwards, and never leave a shot too short to read
    out = []
    for i, (nm, _w) in enumerate(sl):
        st = marks[i]
        if i and st < out[-1][1] + MIN_SHOT:
            st = out[-1][1] + MIN_SHOT
        en = d if i == n - 1 else max(st + MIN_SHOT, marks[i + 1] or d)
        out.append((nm, st, en))
    out = [(nm, st, en) for nm, st, en in out if st < d - 1e-6]
    if not out:
        out = [(base, 0.0, d)]
    out[-1] = (out[-1][0], out[-1][1], d)
    _SHOTPLAN[key] = out
    return out


def shot_at(b, t, dur=None):
    """Which shot is on screen right now, and how far into it we are.

    Returns (name, local_t 0..1, index). `local_t` is what makes a cut a cut:
    the camera push, the body settle and the handheld drift all restart from
    it, so the second shot arrives as a new frame rather than as the first
    one continuing.
    """
    plan = shot_plan(b, dur if dur is not None else b.get('_dur'))
    if len(plan) == 1:
        return plan[0][0], float(t), 0
    d = float(dur or b.get('_dur') or 0.0)
    now = float(t) * d
    for i, (nm, st, en) in enumerate(plan):
        if now < en or i == len(plan) - 1:
            span = max(1e-6, en - st)
            return nm, max(0.0, min(1.0, (now - st) / span)), i
    return plan[-1][0], 1.0, len(plan) - 1


MIN_SHOT = 0.55          # nobody can read a shot shorter than this
_SHOTPLAN = {}


def cam_box(b, t, chars, gy, char_h, dur=None):
    """The crop this beat is seen through, in render space. None = whole frame.

    `t` is rewritten to the time within the CURRENT shot before anything else
    reads it, so the push, the drift and the settle all restart at a cut. A
    camera that carries on gliding across a cut is the one thing that makes a
    cut look like a mistake.
    """
    # Keep the beat-relative clock before it is rewritten. Everything below
    # wants time within the CURRENT SHOT, but a prop's position is a fact
    # about the beat - asking where the car is at "0.3 of the way through
    # shot two" puts the camera where the car was a second ago.
    _beat_t = float(t)
    shot, t, _si = shot_at(b, t, dur)
    shot = str(shot or "wide")
    z = SHOT_ZOOM.get(shot, 1.0)
    mv = move_of(b)
    # No movement in pixel art. A pixel frame can only be cropped to sizes the
    # output divides exactly, so a smooth move would snap between them and read
    # as the picture jolting rather than travelling.
    if THEME.get("engine") == "pixel":
        mv = None
    if b.get('move') == 'hit' and mv is not None:
        # in hard, then settle - the opposite shape to every other move
        if z <= 1.001:
            z = MOVE_ROOM
        z *= 1.0 + HIT_Z * max(0.0, 1.0 - t / HIT_T) ** 1.6
    elif mv is not None:
        dz, mx, my = mv
        if z <= 1.001 and (dz or mx or my):
            z = MOVE_ROOM               # room to move in
        z *= 1.0 + dz * _ease(t)
    elif b.get("push", shot != "wide") and THEME.get("engine") != "pixel":
        z *= 1.0 + CAM_PUSH * t
    # What this shot is ABOUT. Without this every close-up is a close-up of
    # somebody's face, whether or not the face is the subject - which is
    # exactly why this engine had no insert shots, and why the reference
    # videos cut to a hand, a sign or a screen four times as often.
    _subj = _shot_subject(b, _beat_t, dur)
    if _subj is not None:
        _sx, _sy, _sst = _subj
        z = min(max(z, SHOT_ZOOM.get(shot, 1.0)), SS)
        if z <= 1.001:
            return None
        w, h = RW / z, RH / z
        cx, cy = _x(_sx), _sy
        x0 = min(max(0.0, cx - w / 2.0), RW - w)
        y0 = min(max(0.0, cy - h * 0.58), RH - h)
        return (int(x0), int(y0), int(x0 + w), int(y0 + h))
    if z <= 1.001 or not chars:
        return None
    z = min(z, SS)                       # past the supersample it would go soft
    w, h = RW / z, RH / z
    # across: on whoever is talking; with nobody talking, the middle of them all
    xs = [_x(c[1]) for c in chars]
    sp = b.get("speaker")
    cx = next((_x(c[1]) for c in chars if str(c[0]) == sp), sum(xs) / len(xs))
    # A TWO-SHOT has to contain both of them. Centring on the speaker and
    # cropping to the zoom is right for one person and cuts the other one in
    # half - which is what a mid shot of a pair actually did: the listener
    # ended up sliced down the frame edge.
    #
    # So the zoom gives way until everyone fits, and then the centre is pulled
    # most of the way back toward the middle of the group. Not all the way:
    # the speaker still gets the emphasis, which is the difference between a
    # composition and a group photograph.
    if len(chars) > 1 and shot != "close":
        need = (max(xs) - min(xs)) + char_h * 0.95
        if need > w and need > 1:
            z = max(1.0, min(z, RW / need))
            if z <= 1.001:
                return None
            w, h = RW / z, RH / z
        cx = cx * 0.42 + ((max(xs) + min(xs)) / 2.0) * 0.58
    # Up and down: a close-up looks at the face, a mid shot at the whole body.
    # The close number is deliberately just under 1 - the heads in this art are
    # far bigger than a real one, so aiming at the middle of the nominal figure
    # height puts the crop through the top of the hat. And a face is only up
    # there when the body is standing: aim at the same height on somebody lying
    # down and the close-up is of an empty wall.
    pose = next((c[2] for c in chars if str(c[0]) == sp), chars[0][2])
    if shot == "fit":
        # the crop is whatever makes the figure FIT_FILL of the height
        z = max(1.0, min(SS, RH * FIT_FILL / max(1.0, char_h * 1.18)))
        w, h = RW / z, RH / z
        if z <= 1.001:
            return None
    aim = (0.98 * HEAD_HEIGHT.get(pose, 1.0)) if shot == "close" else 0.42
    if shot == "fit":
        aim = 0.52 * HEAD_HEIGHT.get(pose, 1.0)
    if shot == "close":
        cx += char_h * HEAD_SIDE.get(pose, 0.0)
    cy = RH * gy - char_h * aim
    # camoff shifts the crop sideways, so the subject sits off-centre and
    # leaves room for something else - which is how a thumbnail gets a face on
    # one side and the words on the other
    cx -= w * float(b.get("camoff", 0.0))
    if mv is not None:
        # The travel itself. Centred on the middle of the move rather than
        # started from the framing, so a pan arrives where the shot was aimed
        # instead of drifting away from it - half before, half after.
        _dz, mx, my = mv
        cx += w * mx * (_ease(t) - 0.5)
        cy += h * my * (_ease(t) - 0.5)
    left = min(max(cx - w / 2, 0), max(0, RW - w))
    top = min(max(cy - h / 2, 0), max(0, RH - h))
    return (int(left), int(top), int(left + w), int(top + h))


def _pixel_snap(box):
    """Round a crop to one the output divides exactly, keeping its centre."""
    l, t, r, bt = box
    want = max(1, r - l)
    ks = [k for k in range(SS, SS * 8 + 1) if OW % k == 0 and OH % k == 0]
    if not ks:
        return (0, 0, RW, RH)
    k = min(ks, key=lambda k: abs(OW // k - want))
    cw, ch = OW // k, OH // k
    if cw > RW or ch > RH:
        return (0, 0, RW, RH)
    cx, cy = (l + r) / 2, (t + bt) / 2
    nl = int(min(max(cx - cw / 2, 0), RW - cw))
    nt = int(min(max(cy - ch / 2, 0), RH - ch))
    return (nl, nt, nl + cw, nt + ch)


# ----------------------------------------------------------------- overlays
def wrap(d, txt, f, mw):
    out, cur = [], ""
    for w in txt.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= mw:
            cur = t
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def octext(d, cx, y, txt, f, fill, ow=6, oc=INK):
    b = d.textbbox((0, 0), txt, font=f)
    d.text((cx - (b[2] - b[0]) // 2 - b[0], y), txt, font=f, fill=fill,
           stroke_width=ow, stroke_fill=oc)


# --------------------------------------------------------- caption assets
# Captions are normally painted onto the finished frame and that is the end
# of them. This draws the same caption onto a TRANSPARENT frame instead, so
# it can be laid over the footage in another editor, restyled, or dropped.
#
# It is deliberately NOT collected during the render. Frames are drawn in
# worker processes, and anything a worker collects dies with it - so the
# export is its own pass in the parent instead. That is also much cheaper:
# no background, no character, no camera. Just the text.
def cue_seconds(beat_id, line, word, dur):
    """When `word` is spoken, in seconds into the beat.

    The hard half of this was already built and sitting in voiced_curve(): a
    cumulative "how much speaking has happened by now", measured off the
    rendered clip. Wall time would put a cue on the wrong word the moment the
    voice paused at a comma. This cannot, because a pause consumes no words.

    Weights are syllables rather than letters, for the same reason the
    captions use them: "2,920" is five characters and takes most of a second.
    """
    ws = [w for w in str(line or '').split() if w]
    if not ws:
        return 0.0
    w = str(word).strip().lower()
    i = None
    plain = [re.sub(r"[^a-z0-9]", "", x.lower()) for x in ws]
    tgt = re.sub(r"[^a-z0-9]", "", w)
    # The literal word wins over the word NUMBER, always. `[cue] 465` in a
    # line containing 465 means that number - which is what anybody writing
    # it meant - and only falls back to "the 465th word" when the line does
    # not contain it, where it would otherwise have meant nothing at all.
    for j, x in enumerate(plain):
        if x == tgt:
            i = j
            break
    if i is None and w.isdigit() and int(w) >= 1 and int(w) <= len(ws):
        i = int(w) - 1
    if i is None:
        for j, x in enumerate(plain):
            if tgt and (x.startswith(tgt) or tgt in x):
                i = j
                break
    if i is None:
        return 0.0
    wt = [max(0.35, float(word_weight(x))) for x in ws]
    f = sum(wt[:i]) / (sum(wt) or 1.0)
    vc = voiced_curve(beat_id)
    if not vc:
        return f * float(dur or 0.0)       # no clip to read: even spacing
    ts, cum = vc
    for k in range(len(cum)):
        if cum[k] >= f:
            return float(ts[k])
    return float(ts[-1])


def caption_layer(line, t, dur, beat_id=None, mode='pop', speaker='sam'):
    """One caption, alone, on transparent."""
    lay = Image.new("RGBA", (OW, OH), (0, 0, 0, 0))
    if mode == 'pop':
        pop_caption(lay, line, t, dur, beat_id)
    else:
        caption(lay, line)
    return lay


def caption(im, line):
    d = ImageDraw.Draw(im, 'RGBA')
    f = font(31)
    lines = wrap(d, line, f, OW - int(OW * .18))[:2]
    lh = int(f.size * 1.34)
    h = len(lines) * lh + int(lh * .8)
    y0, y1 = OH - h - int(OH * .06), OH - int(OH * .06)
    if CAPTION_TOP[0]:
        y0, y1 = int(OH * .05), int(OH * .05) + h        # somebody is on the ground: keep the bar off them
    d.rounded_rectangle([int(OW * .05), y0, OW - int(OW * .05), y1],
                        int(OW * .016), fill=(22, 20, 26, 234), outline=INK, width=3)
    for i, ln in enumerate(lines):
        b = d.textbbox((0, 0), ln, font=f)
        d.text(((OW - (b[2] - b[0])) // 2 - b[0], y0 + int(lh * .4) + i * lh),
               ln, font=f, fill=(250, 248, 242))


# The soundtrack places every voice clip 0.2s into its beat (audio.py). Text
# appears a little after that, never before it.
CAPTION_LEAD = 0.28

POP_ON = (255, 206, 74)          # the word being said
POP_OFF = (252, 251, 247)        # the rest of the group


CAP_MAX = 3          # words on screen at once

# ---------------------------------------------------------------- word timing
# How long does a word take to say? The old answer was "as long as it is wide",
# which is wrong in a way that matters enormously here: "2,920" is five
# characters and takes 78% of the time to say "That's 2,920 hours." The
# highlight raced past the number in a third of the time and then sat on
# "hours." while the voice was still saying two thousand nine hundred and
# twenty. Every big figure in a script did it.
#
# Two corrections. Read a number the way it is actually spoken before counting
# it, and count SYLLABLES rather than letters. And then, instead of spreading
# those weights evenly across the clock, spread them across the part of the
# clip that actually contains sound - which the render has already produced and
# can simply be measured.
# One definition of this, in tts.py, because the narration step needs exactly
# the same answer when it decides whether a take ran too long.
from tts import spoken_as, syllables, word_weight        # noqa: E402
# The voiced shape of one clip, worked out once and kept - pop_caption is
# called for every frame of a beat and must not re-read a wav each time.
_VOICED = {}
_MOUTH = {}


def voiced_curve(beat_id):
    """A cumulative "how much speaking has happened by now" curve for a clip.

    Using this as the clock instead of wall time is what makes the highlight
    follow the voice: a pause the model takes at a comma consumes no words,
    and a long-spoken number holds its word for as long as it is being said.
    Returns (times, cumulative fraction) or None when there is no clip to read.
    """
    if beat_id in _VOICED:
        return _VOICED[beat_id]
    out = None
    try:
        import numpy as np
        for name in ('audio/v_%s.wav' % beat_id, 'audio/r_%s.wav' % beat_id):
            if not os.path.exists(name):
                continue
            a, sr = _read_any_wav(name)
            if len(a) < sr * 0.1:
                continue
            hop = max(1, int(sr * 0.01))
            env = np.array([np.abs(a[i:i + hop]).max()
                            for i in range(0, len(a) - hop, hop)])
            if not len(env) or env.max() <= 0:
                continue
            # anything under a fortieth of the loudest moment is a gap, not
            # speech, so it advances the clock without advancing the words
            live = (env > env.max() * 0.025).astype(np.float64)
            if live.sum() < 3:
                continue
            cum = np.cumsum(live)
            cum /= cum[-1]
            out = (np.arange(len(cum)) * hop / sr, cum)
            # The same envelope, kept raw. It is already computed and it is
            # exactly a "how open is the mouth right now" signal - so the
            # expensive half of lip sync was already being done for the
            # captions and thrown away.
            lvl = env / (np.quantile(env, 0.92) or 1.0)
            _MOUTH[beat_id] = (np.arange(len(lvl)) * hop / sr,
                               np.clip(lvl, 0.0, 1.0) ** 0.75)
            break
    except Exception:
        out = None
    _VOICED[beat_id] = out
    return out



def speech_energy(beat_id, secs, dur):
    """How much speaking is going on right now - read by everyone who is NOT
    doing it. 0..1.

    Deliberately NOT the lip-sync envelope. That signal is per-syllable, and
    a listener nodding once per syllable is a pigeon. This is the same
    envelope smoothed over a third of a second, which is roughly the window
    a person actually reacts on: not the word, the fact that words are
    happening.

    With no clip to read - a silent cut, or a render before the voices are
    made - it falls back to "talking for the length of the beat", with the
    ends ramped so nobody is caught mid-nod on a hard cut. A listener who
    only works once the audio exists would be no use at all while the video
    is being written, which is when it is watched most.
    """
    if not LISTEN[0]:
        return 0.0
    if beat_id not in _MOUTH:
        voiced_curve(beat_id)
    if _MOUTH.get(beat_id):
        lvl = sum(mouth_open(beat_id, secs + k * 0.08)
                  for k in (-2, -1, 0, 1, 2)) / 5.0
        return max(0.0, min(1.0, lvl * 1.7))
    d = float(dur or 0.0)
    if d <= 0.0 or secs < 0.0 or secs > d:
        return 0.0
    return max(0.0, min(1.0, secs / 0.30, (d - secs) / 0.40))


def mouth_open(beat_id, secs):
    """How far open the mouth is, `secs` into a spoken clip. 0..1.

    A character who talks for four seconds with their mouth frozen in one
    shape is the loudest cheap-animation signal there is, and this engine had
    exactly that: the mouth came from the mood and then never moved again.

    The signal is the voice itself, so it cannot drift out of sync with what is
    being said - and it costs nothing, because the envelope was already being
    measured for the captions.
    """
    if beat_id not in _MOUTH:
        voiced_curve(beat_id)               # fills _MOUTH as a side effect
    m = _MOUTH.get(beat_id)
    if not m:
        return 0.0
    ts, lv = m
    if secs <= ts[0]:
        return float(lv[0])
    if secs >= ts[-1]:
        return 0.0                          # shut when the line is over
    import numpy as np
    return float(np.interp(secs, ts, lv))


def _read_any_wav(path):
    """Mono float + rate, for PCM and float wavs alike."""
    import numpy as np
    with open(path, 'rb') as fh:
        raw = fh.read()
    fmt = bits = ch = sr = None
    data = None
    i = 12
    while i + 8 <= len(raw):
        cid = raw[i:i + 4]
        size = int.from_bytes(raw[i + 4:i + 8], 'little')
        body = raw[i + 8:i + 8 + size]
        if cid == b'fmt ':
            fmt = int.from_bytes(body[0:2], 'little')
            ch = int.from_bytes(body[2:4], 'little')
            sr = int.from_bytes(body[4:8], 'little')
            bits = int.from_bytes(body[14:16], 'little')
            if fmt == 0xFFFE and len(body) >= 26:
                fmt = int.from_bytes(body[24:26], 'little')
        elif cid == b'data':
            data = body
        i += 8 + size + (size & 1)
    if data is None:
        raise ValueError('no audio')
    if fmt == 3:
        a = np.frombuffer(data, np.float32 if bits == 32 else np.float64)
    elif bits == 16:
        a = np.frombuffer(data, np.int16).astype(np.float32) / 32768.0
    elif bits == 32:
        a = np.frombuffer(data, np.int32).astype(np.float32) / 2147483648.0
    else:
        raise ValueError('format %s/%s' % (fmt, bits))
    a = a.astype(np.float32)
    if ch and ch > 1:
        a = a[:len(a) // ch * ch].reshape(-1, ch).mean(1)
    return a, sr or 22050


def cap_groups(words, width_of, maxw):
    """Split a spoken line into the chunks that appear on screen together.

    The old rule was "three words, then break", which is easy to write and
    reads badly, because language does not come in threes. It produced
    "Eight hours every" / "day." and "Before you even" / "get out of" /
    "bed, you open" - a lone full stop on screen, and a chunk straddling a
    comma. Two rules fix nearly all of it:

      * break where the sentence already breaks. A word ending in a comma or
        a full stop is the end of a chunk, because that is where a reader
        pauses anyway.
      * never leave one word stranded. Four words become 2+2, not 3+1; seven
        become 2+2+3, not 3+3+1. The count is the same, the reading is not.
    """
    if not words:
        return []
    # 1. cut where the writing already pauses
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if w[-1] in ',.!?;:—' and len(cur) >= 1:
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    # A chunk of one word is a fragment. Give it back to the chunk before it,
    # or failing that to the one after - "useful," on its own reads as a
    # mistake either way, and the previous chunk is sometimes already full.
    tidy = []
    for c in chunks:
        if tidy and len(c) == 1 and len(tidy[-1]) + 1 <= CAP_MAX \
                and width_of(tidy[-1] + c) <= maxw:
            tidy[-1] = tidy[-1] + c
        else:
            tidy.append(c)
    merged, i = [], 0
    while i < len(tidy):
        c = tidy[i]
        if (len(c) == 1 and i + 1 < len(tidy)
                and len(tidy[i + 1]) + 1 <= CAP_MAX
                and width_of(c + tidy[i + 1]) <= maxw):
            merged.append(c + tidy[i + 1])
            i += 2
        else:
            merged.append(c)
            i += 1
    tidy = merged
    # 2. share each chunk out evenly, so no group is left with a single word
    out = []
    for c in tidy:
        n = len(c)
        k = max(1, -(-n // CAP_MAX))            # how many groups it needs
        sizes = [n // k] * k
        for i in range(n % k):                  # the extra words go at the end,
            sizes[k - 1 - i] += 1               # so a chunk builds to its pause
        i = 0
        for s in sizes:
            g = c[i:i + s]
            # a group too wide to draw is split again, whatever the word count
            while len(g) > 1 and width_of(g) > maxw:
                out.append(g[:-1] if len(g) > 2 else g[:1])
                g = g[len(out[-1]):]
            out.append(g)
            i += s
    return [g for g in out if g]


# A renderer sets this per beat when the cast is down on the ground (kneeling,
# fallen, eating, tracking): the caption goes to the top of the frame so the
# body and what it is doing stay in view.
CAPTION_TOP = [False]


def pop_caption(im, line, t, dur, beat_id=None):
    """Big centred captions that light up a word at a time.

    There is no forced aligner here and there does not need to be one. The clip
    is exactly as long as the line takes to say, and inside one line the time a
    word takes is close enough to proportional to its length - long words get
    more of the bar, short ones less. Across a five-word group the drift is
    smaller than a frame, and nobody is checking it against a stopwatch; they
    are reading with the sound off.
    """
    words = line.split()
    if not words:
        return
    d = ImageDraw.Draw(im, 'RGBA')
    big, small = font(62), font(54)
    maxw = OW - int(OW * 0.12)

    groups = cap_groups(words, lambda ws: d.textlength(' '.join(ws), font=big),
                        maxw)

    # a word's share of the line, and where we are in it
    weight = [word_weight(w) for w in words]
    total = sum(weight) or 1.0
    curve = voiced_curve(beat_id) if beat_id is not None else None
    if curve is not None:
        # the clip's own speaking clock: 0.2s into the beat is where it starts
        ts, cum = curve
        import numpy as np
        tt = float(np.interp(max(0.0, t * dur - 0.2), ts, cum))
    else:
        # no clip to measure - fall back to the flat estimate
        lead, tail = 0.20 / max(dur, 0.2), 0.35 / max(dur, 0.2)
        tt = min(max((t - lead) / max(1e-3, 1.0 - lead - tail), 0.0), 1.0)
    mark, acc, live = tt * total, 0.0, len(words) - 1
    for i, wq in enumerate(weight):
        if acc + wq >= mark:
            live = i
            break
        acc += wq

    # which group that word is in
    seen = 0
    for g in groups:
        if seen + len(g) > live:
            break
        seen += len(g)
    else:
        g, seen = groups[-1], len(words) - len(groups[-1])

    fonts = [big if seen + i == live else small for i in range(len(g))]
    gap = d.textlength(' ', font=small)
    widths = [d.textlength(w, font=fonts[i]) for i, w in enumerate(g)]
    x = (OW - (sum(widths) + gap * (len(g) - 1))) / 2
    y = OH * (0.74 if not PORTRAIT else 0.76)
    if CAPTION_TOP[0]:
        y = OH * (0.07 if not PORTRAIT else 0.12)      # somebody is on the ground: keep the words off them
    for i, w in enumerate(g):
        on = (seen + i == live)
        f = fonts[i]
        # the stroke is what makes this readable over a bright wall or a dark
        # night sky without putting a box behind it
        d.text((x, y - (f.size - small.size) * 0.5), w, font=f,
               fill=POP_ON if on else POP_OFF,
               stroke_width=max(3, int(OW * 0.0045)), stroke_fill=(18, 16, 20))
        x += widths[i] + gap


def bubble(im, line, x):
    d = ImageDraw.Draw(im, 'RGBA')
    f = font(31)
    mw = int(OW * .40) if not PORTRAIT else int(OW * .70)
    lines = wrap(d, line, f, mw)[:3]
    lh = int(f.size * 1.34)
    w = min(OW - int(OW * .1), max(int(OW * .2),
            int(max(d.textlength(l, font=f) for l in lines)) + int(OW * .05)))
    h = len(lines) * lh + int(lh * .8)
    bx = min(max(int(x - w // 2), int(OW * .04)), OW - w - int(OW * .04))
    by = int(OH * .07)
    d.rounded_rectangle([bx, by, bx + w, by + h], int(OW * .016),
                        fill=(252, 251, 246, 246), outline=INK, width=4)
    d.polygon([(x - int(OW * .015), by + h - 2), (x + int(OW * .015), by + h - 2),
               (x - int(OW * .004), by + h + int(OH * .04))], fill=(252, 251, 246, 246))
    for i, ln in enumerate(lines):
        d.text((bx + int(OW * .02), by + int(lh * .4) + i * lh), ln, font=f, fill=INK)


CHART_FN = {}          # filled at the bottom of this file


# ------------------------------------------------------------------ social UI
# The phone's own furniture: a notification sliding in, a message, a comment,
# a counter. It is drawn on the FINISHED frame, above everything, because that
# is what it is - an interface laid over the world, not an object in it.
#
# Deliberately nobody's app. No real logo, no real colour scheme, no cloned
# layout: a dark rounded card, a square where an icon goes, a bold line and a
# quiet one. That shape is what a viewer reads as "a phone just did something",
# and it belongs to no company.
#
# Everything sits in the TOP half. The caption bar starts at 0.782 of the
# height and a two-line subtitle reaches up from there, so anything lower would
# be read through the words - which is the one thing this must never do.
SOCIAL_NAMES = ('notification', 'message', 'comment', 'counter')

SOCIAL_BLURB = {
    'notification': "a banner sliding in from the top - the interruption",
    'message': "somebody texted. A sender and what they said",
    'comment': "one comment, with a username and optionally its likes",
    'counter': "one enormous number - views, likes, followers",
}

SOCIAL_EXAMPLE = {
    'notification': "[notification] DRIVER | Arriving in 2 min",
    'message': "[message] MUM | are you coming or not",
    'comment': "[comment] user_2481 | why does he walk like that | 4.2K",
    'counter': "[counter] VIEWS | 2.8M",
}

# The bundled fonts are DejaVu, which has no emoji in it. An emoji that reaches
# the renderer therefore prints as a hollow box - the .notdef glyph - and a
# comment with three of them in it comes out looking like a font failure, which
# is exactly what it is. They are dropped instead: a comment reading one word
# short is invisible, a row of boxes is not.
_TOFU = (
    (0x1F000, 0x1FAFF),      # emoji proper
    (0x2600, 0x27BF),        # dingbats, misc symbols
    (0x2190, 0x21FF),        # arrows - DejaVu has some, not all
    (0xFE00, 0xFE0F),        # variation selectors
    (0x200B, 0x200F),        # zero-width joiners and marks
    (0xE000, 0xF8FF),        # private use
)


def _no_tofu(txt):
    out = []
    for ch in str(txt or ''):
        o = ord(ch)
        if o > 0x7F and any(a <= o <= b for a, b in _TOFU):
            continue
        out.append(ch)
    return ' '.join(''.join(out).split())


def _social_box(w_frac=0.86):
    """How wide a card may be, in both cuts.

    A fraction of the width alone gives a banner that runs almost wall to wall
    in 16:9 and looks like a system dialogue; a fraction of the height alone
    gives a stamp in 9:16. Whichever is smaller is right in both."""
    return int(min(OW * w_frac, OH * 0.95))


def _slide(t, secs=0.16):
    """In from the top, and settled well before anybody reads it."""
    return min(1.0, max(0.0, t / max(0.01, secs)))


def _card(d, x0, y0, x1, y1, accent, rad=None, fill=(26, 24, 30, 242)):
    rad = int((x1 - x0) * 0.055) if rad is None else rad
    d.rounded_rectangle([x0, y0, x1, y1], rad, fill=fill,
                        outline=accent, width=max(2, int(OW * 0.004)))


def _fit(d, txt, want, maxw, bold=True, floor=0.40):
    """A font that makes `txt` fit `maxw`, instead of cutting `txt` to fit.

    These cards used to slice the string at a fixed character count - the
    counter chopped at nine, which is exactly `1,240,000` and exactly wrong
    for a word. It rendered `UNCONFIRMED` as `UNCONFIRM` and said nothing.
    A silent truncation is worse than an error: the frame looks deliberate.

    So the type gives way, not the text. Below `floor` of the asked-for size
    it stops shrinking and lets the string overhang, because six-point text
    on a phone is not a rescue either.
    """
    want = max(9, int(want))
    f = cfont(want, bold)
    if not txt:
        return f
    # Both sides of this comparison have to be in the SAME units. cfont()
    # scales whatever it is handed, so f.size is not `want` and the first
    # version of this loop stopped early against a floor it could not reach.
    lo = max(9, int(want * floor))
    while want > lo and d.textlength(txt, font=f) > maxw:
        want -= 1
        f = cfont(want, bold)
    return f


# Where the caption bar starts. A card has to finish above it or the two
# stack up and neither reads.
CAP_TOP = 0.782


def _social_y(preferred, h, close):
    """Where a card sits, given how tight the shot is.

    A close shot exists to put the face big and high in the frame - see the
    camera code, which aims at 0.98 of the head height on `close` and 0.42
    otherwise. The cards were pinned to the top of the frame regardless, so
    every card on every close shot landed on his face. It was not the card
    being wrong or the shot being wrong; it was that nothing told the card
    where the head had gone.

    On a close shot the card drops to the band under the chin, above the
    caption bar. Everywhere else it stays where it always was, because on a
    wide or a mid the top of the frame is empty and that is the right place
    for a notification.
    """
    if not close:
        return preferred
    low = int(OH * CAP_TOP) - h - int(OH * 0.02)
    return max(int(OH * 0.06), low)


def social_notification(d, s, t, close=False):
    """The banner. This is the one the whole pack is really for: the shot
    where nothing happens except the phone deciding something has."""
    w = _social_box()
    h = int(w * 0.20)
    x0 = (OW - w) // 2
    top = _social_y(int(OH * 0.085), h, close)
    # It slides in from whichever edge it is nearest, so a card that has
    # dropped under the chin does not fly down through the character's face
    # to get there.
    k = _slide(t)
    if close:
        y0 = int(OH + (top - OH) * k)         # up from below
    else:
        y0 = int(-h + (top + h) * k)          # down from above
    _card(d, x0, y0, x0 + w, y0 + h, (250, 208, 96))
    # the app square. A rounded box with nothing in it, which is what every
    # app icon looks like from across a room
    ic = int(h * 0.56)
    iy = y0 + (h - ic) // 2
    d.rounded_rectangle([x0 + int(h * 0.22), iy, x0 + int(h * 0.22) + ic, iy + ic],
                        int(ic * 0.28), fill=(250, 208, 96))
    tx = x0 + int(h * 0.22) + ic + int(h * 0.24)
    tw = x0 + w - tx - int(h * 0.22)
    ft = cfont(int(h * 0.30), True)
    fb = cfont(int(h * 0.27), False)
    who = _no_tofu(s.get('a'))
    d.text((tx, y0 + int(h * 0.20)), who,
           font=_fit(d, who, int(h * 0.30), tw, True), fill=(250, 208, 96))
    line = wrap(d, _no_tofu(s.get('b')), fb, tw)
    for i, ln in enumerate(line[:1]):
        d.text((tx, y0 + int(h * 0.55)), ln, font=fb, fill=(236, 236, 234))


def social_message(d, s, t, close=False):
    """A text, in a bubble, with who sent it above. Bubble on the LEFT,
    because a message from somebody else is the only kind worth a shot."""
    w = _social_box(0.80)
    x0 = (OW - w) // 2
    fn = cfont(28, True)
    fb = cfont(34, False)
    body = wrap(d, _no_tofu(s.get('b')), fb, int(w * 0.80))[:3]
    lh = int(fb.size * 1.34)
    h = len(body) * lh + int(lh * 0.9)
    # the name sits ABOVE the bubble, so the block starts higher than the
    # card does and that is what has to clear the face
    y0 = _social_y(int(OH * 0.20), h + int(fn.size * 1.5), close) \
        + int(fn.size * 1.5)
    who = _no_tofu(s.get('a')).upper()
    d.text((x0 + int(w * 0.03), y0 - int(fn.size * 1.5)), who,
           font=_fit(d, who, 28, int(w * 0.90), True), fill=(190, 190, 196))
    bw = int(w * 0.86)
    _card(d, x0, y0, x0 + bw, y0 + h, (150, 200, 236), rad=int(h * 0.34))
    # the tail, bottom left - the one mark that turns a box into somebody
    # speaking
    d.polygon([(x0 + int(bw * 0.08), y0 + h - 2),
               (x0 + int(bw * 0.20), y0 + h - 2),
               (x0 + int(bw * 0.06), y0 + h + int(h * 0.26))],
              fill=(26, 24, 30))
    for i, ln in enumerate(body):
        d.text((x0 + int(w * 0.07), y0 + int(lh * 0.42) + i * lh), ln,
               font=fb, fill=(240, 240, 238))
    # and it arrives - the whole card lifts the last few pixels into place
    return


def social_comment(d, s, t, close=False):
    """One comment: a round avatar with an initial in it, a handle, the text,
    and its likes if it has any. The avatar is what makes it read as a comment
    rather than a subtitle in a box."""
    w = _social_box(0.86)
    x0 = (OW - w) // 2
    fu = cfont(26, True)
    fb = cfont(31, False)
    av = int(w * 0.13)
    tx = x0 + av + int(w * 0.06)
    tw = x0 + w - tx - int(w * 0.05)
    body = wrap(d, _no_tofu(s.get('b')), fb, tw)[:3]
    lh = int(fb.size * 1.28)
    likes = _no_tofu(s.get('c'))
    # the likes get a ROW, not a corner. Tucked into the bottom right of a
    # two-line comment they printed straight through the second line.
    h = max(av + int(w * 0.06), len(body) * lh + int(w * 0.13)
            + (int(w * 0.07) if likes else 0))
    y0 = _social_y(int(OH * 0.14), h, close)
    _card(d, x0, y0, x0 + w, y0 + h, (168, 172, 182))
    name = _no_tofu(s.get('a')) or 'someone'
    # the avatar colour comes off the handle, so the same person is the same
    # colour every time they turn up in a script
    r_ = _rng('av' + name)
    col = (r_.randint(90, 200), r_.randint(90, 200), r_.randint(90, 200))
    ay_ = y0 + int(w * 0.045)
    d.ellipse([x0 + int(w * 0.04), ay_, x0 + int(w * 0.04) + av, ay_ + av],
              fill=col)
    fi = cfont(int(av * 0.52), True)
    ib = d.textbbox((0, 0), name[0].upper(), font=fi)
    d.text((x0 + int(w * 0.04) + av // 2 - (ib[2] - ib[0]) // 2 - ib[0],
            ay_ + av // 2 - (ib[3] - ib[1]) // 2 - ib[1]),
           name[0].upper(), font=fi, fill=(28, 26, 32))
    d.text((tx, y0 + int(w * 0.045)), name, font=fu, fill=(168, 172, 182))
    for i, ln in enumerate(body):
        d.text((tx, y0 + int(w * 0.045) + int(fu.size * 1.5) + i * lh), ln,
               font=fb, fill=(238, 238, 236))
    if likes:
        fl = cfont(24, True)
        hx = tx + int(w * 0.02)
        hy = y0 + h - int(w * 0.055)
        _heart(d, hx, hy, int(w * 0.026), (226, 96, 108))
        d.text((hx + int(w * 0.035), hy - fl.size * 0.62), likes, font=fl,
               fill=(200, 200, 204))


def _heart(d, x, y, s_, col):
    pts = []
    for i in range(26):
        th = 2 * math.pi * i / 26
        px = 16 * math.sin(th) ** 3
        py = -(13 * math.cos(th) - 5 * math.cos(2 * th)
               - 2 * math.cos(3 * th) - math.cos(4 * th))
        pts.append((x + px * s_ / 15.0, y + py * s_ / 14.0))
    d.polygon(pts, fill=col)


def social_counter(d, s, t, close=False):
    """One enormous number. The most screenshot-able frame a creator video has,
    and the reason the [chart stat] card exists too - this is that card's
    smaller, faster cousin, sitting over a live shot instead of replacing it."""
    # The box is narrow because the card was built for one enormous number.
    # A long value gets a wider box FIRST - widening costs nothing and
    # shrinking costs legibility.
    w = _social_box(0.70)
    _probe = _no_tofu(s.get('b')) or '0'
    if len(_probe) > 9:
        w = _social_box(0.88)
    x0 = (OW - w) // 2
    # Sized off BOTH dimensions. Off the width alone this came out as a number
    # two thirds of a 16:9 frame tall, sitting on the character's head.
    val = _no_tofu(s.get('b')) or '0'
    lab = _no_tofu(s.get('a')).upper()
    # Sized to the string, not the string sized to the box. `1,240,000` and
    # `STILL UNCONFIRMED` both belong here and only one of them is nine
    # characters long.
    inner = int(w * 0.88)
    fv = _fit(d, val, int(min(w * 0.24, OH * 0.15)), inner, True)
    fl = _fit(d, lab, int(min(w * 0.075, OH * 0.05)), inner, True)
    # it lands rather than appears - a number that is simply there was always
    # there, and the point of a counter is that it just changed
    k = min(1.0, t / 0.20)
    sc = 1.0 + 0.16 * (1.0 - k) ** 2
    h = int((fv.size * 1.15 + fl.size * 1.7) * sc)
    y0 = _social_y(int(OH * 0.17), h, close)
    _card(d, x0, y0, x0 + w, y0 + h, (250, 208, 96))
    octext(d, OW // 2, y0 + int(h * 0.06), val, fv, (250, 208, 96), 0)
    octext(d, OW // 2, y0 + int(h * 0.06) + int(fv.size * 1.12), lab, fl,
           (206, 206, 210), 0)


SOCIAL_FN = {'notification': social_notification, 'message': social_message,
             'comment': social_comment, 'counter': social_counter}


def draw_social(d, s, t, close=False):
    fn = SOCIAL_FN.get(str(s.get('kind') or ''))
    if fn:
        fn(d, s, t, close)

def overlay(im, b, t, idx, aim=None, dur=None):
    """Everything drawn on top of the finished picture.

    `aim` is where the person on screen is, as a fraction across the frame,
    so an object can land on the side they are not standing on.
    """
    d = ImageDraw.Draw(im, 'RGBA')
    if b.get('chart'):
        # Charts are drawn on the FINISHED frame, at output size, because they
        # carry numbers and labels - text drawn at render size and shrunk comes
        # out as mush.
        fn = CHART_FN.get(b['chart'])
        if fn:
            fn(d, t, [tuple(x) for x in b.get('chartitems', [])],
               b.get('charttitle'))
    if b.get('mark'):
        draw_mark(d, b['mark'], t, b.get('markat') or '',
                  float(b.get('marksize', 1.0)),
                  seed=str(b.get('id', 'mark')), aim=aim)
    if b.get('icon'):
        draw_icon(d, b['icon'], t, b.get('iconat') or '',
                  float(b.get('iconsize', 1.0)),
                  seed=str(b.get('id', 'pop')), aim=aim)
    if b.get('title'):
        octext(d, OW // 2, int(OH * .30), b['title'][0], cfont(72), P['yellow'])
        if len(b['title']) > 1:
            octext(d, OW // 2, int(OH * .47), b['title'][1], cfont(40), (240, 240, 236), 4)
    if b.get('daycard') is not None:
        octext(d, OW // 2, int(OH * .34), f"DAY {b['daycard']}", cfont(112), P['yellow'], 7)
    if b.get('label'):
        # A label rides on a spoken beat rather than a card of its own, so it
        # carries its own size. Without that, making a banner bigger would
        # drag the chart heading underneath it up too.
        _lw = CARD_TEXT[0]
        CARD_TEXT[0] = float(b.get('labeltext') or _lw)
        f = cfont(36)
        tw = d.textlength(b['label'], font=f)
        pad = int(OW * .026)
        d.rounded_rectangle([OW // 2 - tw // 2 - pad, int(OH * .045),
                             OW // 2 + tw // 2 + pad, int(OH * .045) + int(f.size * 1.7)],
                            int(OW * .012), fill=(22, 20, 26, 235), outline=P['yellow'], width=3)
        octext(d, OW // 2, int(OH * .045) + int(f.size * .32), b['label'], f, P['yellow'], 0)
        CARD_TEXT[0] = _lw
    if b.get('list'):
        head_txt = b.get('listtitle', '')
        col = b.get('listcol', P['yellow'])
        m = int(OW * .07)
        d.rounded_rectangle([m, int(OH * .09), OW - m, OH - int(OH * .09)],
                            int(OW * .02), fill=(24, 22, 28, 240), outline=col, width=5)
        f = cfont(29)
        lh = int(f.size * 1.9)
        n = len(b['list'])
        top = (OH - n * lh) // 2 + (int(OH * .03) if head_txt else 0)
        if head_txt:
            octext(d, OW // 2, int(OH * .125), head_txt, cfont(40), col, 0)
        for i, ln in enumerate(b['list']):
            yy = top + i * lh
            sl = int(min(0, -OW * .35 + t * OW * 1.2 + i * OW * .07))
            bx = m + int(OW * .06) + sl
            d.ellipse([bx - int(OW * .012), yy + f.size * .3,
                       bx + int(OW * .004), yy + f.size * .3 + int(OW * .016)], fill=col)
            d.text((bx + int(OW * .022), yy), ln, font=f, fill=(240, 240, 238))
    if b.get('note'):
        f = cfont(25)
        lines = wrap(d, b['note'], f, OW - int(OW * .2))[:4]
        lh = int(f.size * 1.4)
        h = len(lines) * lh + int(lh * .8)
        d.rounded_rectangle([int(OW * .08), OH // 2 - h // 2, OW - int(OW * .08), OH // 2 + h // 2],
                            int(OW * .014), fill=(26, 24, 30, 238), outline=(200, 200, 196), width=3)
        for i, ln in enumerate(lines):
            b2 = d.textbbox((0, 0), ln, font=f)
            d.text(((OW - (b2[2] - b2[0])) // 2 - b2[0],
                    OH // 2 - h // 2 + int(lh * .4) + i * lh), ln, font=f, fill=(238, 238, 236))
    if b.get('endcard'):
        octext(d, OW // 2, int(OH * .36), b['endcard'][0], cfont(62), (250, 244, 226), 6)
        if len(b['endcard']) > 1 and b['endcard'][1]:
            for i, ln in enumerate(wrap(d, b['endcard'][1], cfont(30), OW - int(OW * .16))[:2]):
                octext(d, OW // 2, int(OH * .53) + i * int(OH * .06), ln, cfont(30),
                       (216, 220, 226), 4)
    # ---- cues ----------------------------------------------------------
    # The same drawing code an ordinary [pop] or [label] uses. The only
    # difference is the clock it is handed: an icon cued at 1.4s gets a t of
    # its own that starts when the word does, so it animates from its
    # beginning instead of arriving halfway through its own pop.
    for _c in (b.get('cues') or []):
        _at = cue_seconds(b.get('id'), b.get('line'), _c[0], dur or 0.0)
        _now = t * (dur or 0.0)
        if _now < _at:
            continue
        if _c[1] == 'pop':
            draw_icon(d, _c[2], min(1.0, (_now - _at) / 0.9), '', 1.0,
                      seed=str(b.get('id', 'cue')) + str(_c[2]), aim=aim)
        elif _c[1] == 'label':
            _lwc = CARD_TEXT[0]
            _f = cfont(36)
            _twc = d.textlength(_c[2], font=_f)
            _pd = int(OW * .026)
            d.rounded_rectangle(
                [OW // 2 - _twc // 2 - _pd, int(OH * .045),
                 OW // 2 + _twc // 2 + _pd,
                 int(OH * .045) + int(_f.size * 1.7)],
                int(OW * .012), fill=(22, 20, 26, 235),
                outline=P['yellow'], width=3)
            octext(d, OW // 2, int(OH * .045) + int(_f.size * .32), _c[2],
                   _f, P['yellow'], 0)
            CARD_TEXT[0] = _lwc
    if b.get('social'):
        # Last of everything. The phone's furniture sits over the world, over
        # the cards, over the charts - it is the one layer that is not part of
        # the picture. Only the subtitles come after it, and they are kept
        # clear of it by where it is allowed to sit rather than by z-order.
        # and it is told how tight the shot is, which is the one thing
        # it needed to know all along and never got.
        draw_social(d, b['social'], t,
                    str(shot_at(b, t, dur)[0] or '') == 'close')


def _pixel_swatch(kind, name, S, base, seed):
    """The picker, painted by the pixel painter rather than the drawn one."""
    lk = dict(base)
    if kind == "body":
        lk["body"] = {"heavy": "round"}.get(name, name if name in BODIES else "stick")
        if name == "skirt":
            lk["hair"] = "long"
    elif kind == "hairstyle":
        lk["hair"] = name
    elif kind == "skin":
        lk["skin"] = SKINS.index(name) if name in SKINS else 0
    elif kind == "haircol":
        lk["haircol"] = (HAIRCOL_NAMES.index(name) if name in HAIRCOL_NAMES else 0)
        if lk.get("hair") == "bald":
            lk["hair"] = "short"
    elif kind == "shirt":
        lk["shirt"] = SHIRT_NAMES.index(name) if name in SHIRT_NAMES else 0
    elif kind == "extra":
        lk[name] = True
    g = 44                                   # a small grid, then blown up
    a = np.zeros((g, g, 3), np.uint8)
    a[:, :] = P['paper']
    cols = dict(char_colours(seed, lk.get("skin"), lk.get("shirt")),
                hair=HAIRS[int(lk['haircol']) % len(HAIRS)],
                shoe=(48, 44, 52), white=P['white'], mouth=(140, 70, 70))
    if kind in ("mood", "extra", "haircol"):
        _px.head(a, g // 2 - 11, 8, 22, 24,
                 name if kind == "mood" else "happy",
                 lk, cols['skin'], cols['hair'], INK, cols)
    else:
        pose = name if kind == "pose" else "stand"
        feet, hgt = (g - 3, 34)
        if pose in ("sit", "sitbed"):
            feet, hgt = (g - 12, 30)
        elif pose in ("lie", "collapse"):
            feet, hgt = (g - 8, 26)
        _px.person(a, g // 2 - (6 if pose in ("lie", "collapse") else 0),
                   feet, hgt, pose, "happy", lk, cols, INK)
    return Image.fromarray(a).resize((S, S), Image.NEAREST)


def _punched(im):
    """The picker has to show what the render will actually look like.

    Swatches are drawn straight from bg_image and never go through finish(),
    so without this the Look tab would be showing you the ungraded colours of
    a video that no longer exists.
    """
    return Image.fromarray(punch(np.asarray(im.convert('RGB'), np.uint8)))


def swatch(kind, name, px=132, look=None, seed="swatch"):
    """A small picture of one mood, pose or scene, for the editor's picker.

    Moods and poses are pictures, not words - asking someone to know that the
    face they want is called 'dazed' is the actual usability problem. This lets
    the editor show the twelve faces and let you point at one.
    """
    S = px * 2
    if THEME.get("engine") == "svg" and kind in ("mood", "pose", "scene", "style"):
        import inkline
        return inkline.swatch(kind, name, px)
    if kind == "fx":
        # Each effect is shown at the moment it is ABOUT, not at a fixed time.
        # An explosion at t=0.9 is smoke, and speedlines at t=0.5 are gone -
        # a picker showing those teaches you the wrong thing about both.
        peak = {'fire': 0.35, 'explosion': 0.22, 'blood': 0.55, 'shake': 0.10,
                'rain': 0.40, 'snow': 0.50, 'lightning': 0.18, 'sparks': 0.45,
                'speedlines': 0.05, 'none': 0.5}
        base = bg_image('street').resize((S, int(S * 9 / 16)),
                                         Image.NEAREST
                                         if THEME.get("engine") == "pixel"
                                         else Image.LANCZOS)
        if name and name != 'none':
            # centred for the picker, because a swatch showing an explosion
            # off to one side would look like the effect is broken
            base = _fx.apply(base.convert('RGB'), name, peak.get(name, 0.35),
                             'swatch', THEME.get("engine") == "pixel",
                             spot=('middle',))
        return _punched(base)

    if kind == "mark":
        # Shown finished rather than mid-draw: the picker is answering "what
        # shape is it", and the arriving is something you see in the video.
        base = bg_image('kitchen').resize((S, int(S * 9 / 16)),
                                          Image.NEAREST
                                          if THEME.get("engine") == "pixel"
                                          else Image.LANCZOS)
        base = _punched(base).convert('RGB')
        keep = (OW, OH)
        try:
            globals()['OW'], globals()['OH'] = base.size
            d = ImageDraw.Draw(base, 'RGBA')
            draw_mark(d, name, 1.0, 'middle', 1.0, seed='swatch', aim=0.5)
        finally:
            globals()['OW'], globals()['OH'] = keep
        return base

    if kind == "move":
        # A move is time, and a swatch is not. So it shows the two ends of the
        # travel side by side with the near one solid and the far one ghosted -
        # which is at least an honest picture of "this shot goes that way".
        keep_m = name
        base = bg_image('street')
        smooth = (Image.NEAREST if THEME.get("engine") == "pixel"
                  else Image.LANCZOS)
        big = base.resize((S, int(S * 9 / 16)), smooth).convert('RGB')
        dz, mx, my = MOVES.get(keep_m, (0, 0, 0))
        W2, H2 = big.size
        z0, z1 = 1.0, 1.0 + dz
        out = big.copy()
        d = ImageDraw.Draw(out, 'RGBA')
        for k, (zz, off, col) in enumerate((
                (z0, -0.5, (255, 255, 255, 70)),
                (z1, 0.5, (255, 210, 60, 230)))):
            w2, h2 = W2 / max(zz, 0.4) * 0.62, H2 / max(zz, 0.4) * 0.62
            cx2 = W2 * 0.5 + W2 * mx * off
            cy2 = H2 * 0.5 + H2 * my * off
            d.rectangle([cx2 - w2 / 2, cy2 - h2 / 2, cx2 + w2 / 2, cy2 + h2 / 2],
                        outline=col, width=max(2, S // 90))
        return _punched(out)

    if kind == "crowd":
        # Shown in a room rather than on its own, because the whole question a
        # crowd swatch has to answer is "how full does that make the place".
        try:
            n = int(str(name).split()[0])
        except (ValueError, IndexError):
            n = 0
        smooth = (Image.NEAREST if THEME.get("engine") == "pixel"
                  else Image.LANCZOS)
        return _punched(
            bg_image('hospital', None, False, 'day', 'clean', 1.0, n)
            .resize((S, int(S * 9 / 16)), smooth))

    if kind == "trans":
        # Two obviously different rooms, caught halfway through. A transition
        # previewed between two similar pictures shows you nothing, and one
        # previewed at the start or the end shows you a picture with no
        # transition in it at all.
        smooth = (Image.NEAREST if THEME.get("engine") == "pixel"
                  else Image.LANCZOS)
        wh = (S, int(S * 9 / 16))
        a = np.asarray(bg_image('kitchen').resize(wh, smooth).convert('RGB'),
                       np.uint8)
        b2 = np.asarray(bg_image('beach').resize(wh, smooth).convert('RGB'),
                        np.uint8)
        if not name or name == 'none':
            name = 'cut'
        # `cut` has no midpoint to show, so it shows the shot you land on -
        # which is the honest picture of what a cut does.
        # A few are shown off their midpoint: the middle of a fade is black and
        # the middle of a flash is white, and neither is a picture of anything.
        at = {'flash': 0.76, 'fade': 0.28, 'zoom': 0.45}.get(name, 0.5)
        return _punched(Image.fromarray(_tr.apply(a, b2, name, at, 7)))

    if kind == "chart":
        # Drawn with real numbers rather than placeholder ones. A picker
        # showing 1, 2, 3 tells you the shape but not what it is FOR; showing
        # 2100 against 2600 shows you the argument the shape is good at.
        demo = {
            'bars': ("Calories a day", [("Real food", 2100), ("Processed", 2600)]),
            'pie': ("What is in it", [("Sugar", 40), ("Water", 35), ("Food", 25)]),
            'line': ("Week by week", [("1", 82), ("2", 84), ("3", 87), ("4", 91)]),
            'scale': ("Same salt", [("Home cooked", 1.2), ("Ready meal", 3.8)]),
            'stat': ("Every single day", [("Extra calories", 500)]),
            'steps': ("How it gets in", [("Grown", 0), ("Made", 1), ("Sold", 2)]),
        }
        title, items = demo.get(name, ("", []))
        fn = CHART_FN.get(name)
        if not fn:
            return Image.new("RGB", (S, int(S * OH / OW)), P['paper'])
        base = _bg_plain('card', SWATCH_TINT).resize((OW, OH), Image.LANCZOS)
        d = ImageDraw.Draw(base, 'RGBA')
        fn(d, 1.0, items, title)      # t=1: every chart finished drawing itself
        return base.resize((S, int(S * OH / OW)), Image.LANCZOS)

    if kind == "pop":
        # The object alone, big, on the card colour - because that is the one
        # thing you are choosing. Where it sits in the shot is a separate word.
        fn = ICONS.get(name)
        img = _bg_plain('card', SWATCH_TINT2).resize((S, S), Image.LANCZOS)
        if fn:
            d = ImageDraw.Draw(img, 'RGBA')
            fn(d, S * 0.5, S * 0.5, S * 0.30, chart_col(2))
        return img

    if kind == "scene":
        toks = name.lower().split()
        light, state, rest = _var.parse(toks[1:]) if len(toks) > 1 \
            else ('day', 'clean', [])
        base = bg_image(toks[0], None, light == 'night', light, state)
        if _var.has_grade(light, state):    # a still wants the colour too
            base = Image.fromarray(_var.grade(
                np.asarray(base.convert('RGB'), np.uint8), light, state,
                THEME.get("engine") == "pixel", toks[0]))
        # a pixel scene shrunk with a smooth filter is a blurry mess, which is
        # the one thing the whole style exists to avoid
        smooth = (Image.NEAREST if THEME.get("engine") == "pixel"
                  else Image.LANCZOS)
        return _punched(base.resize((S, int(S * 9 / 16)), smooth))

    if THEME.get("engine") == "pixel" and kind != "style":
        return _pixel_swatch(kind, name, S, look_of(look), str(seed or "swatch"))

    if kind == "style":
        # two people, so the picker shows the line, the colour and the faces
        keep = THEME["name"]
        try:
            set_theme(name)
            # two different skin tones, so the picker shows what the palette
            # does as well as what the line does
            looks = [("ava", dict(body="skirt", hair="long", haircol=2, skin=0)),
                     ("max", dict(body="stick", hair="short", haircol=0, skin=3))]
            if THEME.get("engine") == "pixel":
                # A pixel style has to be previewed by the pixel painter. This
                # branch used to draw the vector characters in the pixel
                # palette, so the picture advertising pixel art was not pixel
                # art - the one image in the app that has to be honest.
                g = 62                    # room to stand them apart properly
                a = np.zeros((g, g, 3), np.uint8)
                a[:, :] = P['paper']
                for i, (sd, lk) in enumerate(looks):
                    lk = look_of(lk)
                    cols = dict(char_colours(sd, lk.get("skin"), lk.get("shirt")),
                                hair=HAIRS[int(lk['haircol']) % len(HAIRS)],
                                shoe=(48, 44, 52), white=P['white'], mouth=(140, 70, 70))
                    _px.person(a, g * (0.27 + i * 0.46), g - 4, 44, "stand",
                               "happy" if i == 0 else "neutral", lk, cols, INK)
                return Image.fromarray(a).resize((S, S), Image.NEAREST)
            img = Image.new("RGB", (S, S), P['paper'])
            d = ImageDraw.Draw(img)
            character(d, S * 0.33, S * 0.94, S * 0.60 / 400.0, "neutral", "happy", 3,
                      seed="ava", look=look_of(looks[0][1]))
            character(d, S * 0.71, S * 0.94, S * 0.66 / 400.0, "neutral", "neutral", 3,
                      seed="max", look=look_of(looks[1][1]))
            return img
        finally:
            set_theme(keep)

    base = look_of(look)          # who the picker is currently dressing
    # drawn with the real character's name, so the colours the engine derives
    # from it - skin, shirt, trousers - are the ones in the actual shot
    seed = str(seed or "swatch")

    if kind == "haircol":
        img = Image.new("RGB", (S, S), P['paper'])
        d = ImageDraw.Draw(img)
        lk = dict(base)
        lk["haircol"] = (HAIRCOL_NAMES.index(name) if name in HAIRCOL_NAMES else 0)
        if lk.get("hair") == "bald":
            lk["hair"] = "short"          # a bald head shows no hair colour
        head(d, S * 0.5, S * 0.56, S * 0.30, "happy", 3, seed, look=lk)
        return img

    if kind in ("skin", "shirt"):
        img = Image.new("RGB", (S, S), P['paper'])
        d = ImageDraw.Draw(img)
        lk = dict(base)
        if kind == "skin":
            lk["skin"] = SKINS.index(name) if name in SKINS else 0
            head(d, S * 0.5, S * 0.56, S * 0.30, "happy", 3, seed, look=lk)
        else:
            lk["shirt"] = (SHIRT_NAMES.index(name) if name in SHIRT_NAMES else 0)
            character(d, S * 0.5, S * 0.94, S * 0.62 / 400.0, "neutral", "happy",
                      3, seed=seed, look=lk)
        return img

    if kind == "build":
        # The whole person, standing. Muscle is a SILHOUETTE and a swatch of a
        # torso alone would not show the one thing that matters - how wide the
        # shoulders are against the waist.
        img = Image.new("RGB", (S, S), P['paper'])
        d = ImageDraw.Draw(img)
        lk = dict(base)
        lk["build"] = name if name in BUILD else "normal"
        character(d, S * 0.5, S * 0.94, S * 0.66 / 400.0, "stand", "neutral", 3,
                  seed=seed, look=lk)
        return img

    if kind == "garb":
        # A costume swatch is a whole person: the point of the dial is the
        # SILHOUETTE, and a headpiece on its own tells you almost nothing
        # about what a monk or a knight is going to look like on screen.
        img = Image.new("RGB", (S, S), P['paper'])
        d = ImageDraw.Draw(img)
        lk = dict(base)
        lk["garb"] = name if name in GARB else None
        if name in ("queen", "nun", "witch"):
            lk["body"] = "skirt"          # so the swatch is not all one shape
        character(d, S * 0.5, S * 0.94, S * 0.66 / 400.0, "stand", "neutral", 3,
                  seed=seed, look=lk)
        return img

    if kind == "held":
        # Shown in a HAND, not on its own. An object floating in a square is a
        # picture of an object; the dial is about somebody holding one, and
        # the whole reason it exists is that the pose does not have to change.
        img = Image.new("RGB", (S, S), P['paper'])
        d = ImageDraw.Draw(img)
        lk = dict(base)
        lk["held"] = name if name in HELD else None
        character(d, S * 0.42, S * 0.94, S * 0.66 / 400.0, "stand", "neutral", 3,
                  seed=seed, look=lk)
        return img

    if kind == "gaze":
        # A head, big, because this dial moves the pupils a few pixels and
        # nothing else. At whole-body size it would be a picker of eight
        # identical people.
        img = Image.new("RGB", (S, S), P['paper'])
        d = ImageDraw.Draw(img)
        lk = dict(base)
        lk["gaze"] = name if name in GAZE else None
        head(d, S * 0.5, S * 0.54, S * 0.40, "neutral", 3, seed, look=lk)
        return img

    if kind in ("body", "hairstyle", "extra"):
        img = Image.new("RGB", (S, S), P['paper'])
        d = ImageDraw.Draw(img)
        lk = dict(base)
        if kind == "body":
            lk["body"] = {"heavy": "round"}.get(name, name if name in BODIES else "stick")
            if name == "tall":
                lk.update(body="stick", height=1.12)
            elif name == "small":
                lk.update(body="stick", height=0.86)
            if name in ("skirt", "stick", "heavy", "round", "child"):
                lk["hair"] = "long" if lk["body"] == "skirt" else base["hair"]
        elif kind == "hairstyle":
            lk["hair"] = name
        else:
            lk[name] = True
        # extras live on the face, so those swatches are a head and no body
        if kind == "extra" and name in ("glasses", "beard", "moustache", "hat"):
            head(d, S * 0.5, S * 0.56, S * 0.30, "neutral", 3, seed, look=lk)
            return img
        character(d, S * 0.5, S * 0.94, S * 0.62 / 400.0, "neutral", "happy", 3,
                  seed=seed, look=lk)
        return img

    img = Image.new("RGB", (S, S), P['paper'])
    d = ImageDraw.Draw(img)
    if kind == "mood":
        head(d, S * 0.5, S * 0.56, S * 0.30, name, 3, seed, look=base)
    else:
        # sitting and lying poses extend sideways and downward from the anchor,
        # so they need their own framing or the swatch crops them in half
        cx, feet, sc = S * 0.5, S * 0.93, 0.78
        if name in ("sit", "sitbed"):
            cx, feet, sc = S * 0.30, S * 0.50, 0.62
        elif name in ("collapse", "lie"):
            cx, feet, sc = S * 0.40, S * 0.72, 0.62
        elif name in ("rush", "sneak", "run", "dance"):
            # these travel sideways from the anchor, so they need the room a
            # centred figure does not
            cx, feet, sc = S * 0.38, S * 0.90, 0.64
        elif name in ("celebrate", "hair", "selfie"):
            cx, feet, sc = S * 0.44, S * 0.96, 0.62   # and these reach upward
        character(d, cx, feet, S * sc / 400.0, name, "neutral", 3,
                  seed=seed, look=base)
    return img


# ----------------------------------------------------------------- render
import importlib as _il

set_theme(os.environ.get('VM_THEME', 'sketch'))

BEATS, VOICES, CAST = [], {}, {}
# Which character is the narrator. None means the narration has no face, and
# no mouth moves for it - see the lip-sync block for why that is the default.
NARRATOR_BODY = None
# 'on' = everything, 'off' = no narrator bar, 'none' = no dialogue text at all
CAPTIONS = os.environ.get('VM_CAPTIONS', 'on').lower()


def use(beats, voices=None, captions=None, cast=None, narrator_body=None,
        tone=None, director=None, debug=None, movement=None):
    """Point the renderer at a script at runtime (used by the editor)."""
    global BEATS, VOICES, CAPTIONS, CAST, NARRATOR_BODY
    BEATS = beats
    # On every call including as None, for the same reason tone and the
    # narrator body are: the editor keeps one process across scripts, and a
    # script that does not ask for the director must not inherit it from the
    # last one that did.
    DIRECTOR[0] = bool(director)
    DEBUG_TIMELINE[0] = bool(debug)
    POSE_BLEND[0] = bool(movement)
    # Passed on every call including as None, for the same reason the
    # narrator body is: the editor reuses one process across scripts, and a
    # comedy script opened after a documentary one must come back to normal
    # rather than inherit the last script's mood.
    TONE[0] = str(tone or 'normal').lower()
    if TONE[0] not in TONES:
        TONE[0] = 'normal'
    if voices is not None:
        VOICES = voices
    if cast is not None:
        CAST = cast
    # Passed on every call, including as None - "this script names nobody" is
    # a real answer and has to be able to clear the last script's answer.
    NARRATOR_BODY = (str(narrator_body).lower() if narrator_body else None)
    if captions is not None:
        CAPTIONS = os.environ.get('VM_CAPTIONS', captions).lower()


def load_script(name=None):
    """Pick up the beats the command line wrote out. Safe to call twice.

    This used to be a bare try/except at import, which meant it got exactly
    one attempt: if anything had imported this module before VM_SCRIPT was
    set, the attempt failed silently and there was no second one. Making it
    a function is the whole fix - whoever sets the variable can now say so.
    """
    global BEATS
    name = name or os.environ.get('VM_SCRIPT')
    if not name:
        return False
    try:
        _S = _il.import_module(name)
    except ImportError:                # the editor supplies beats via use()
        return False
    use(_S.BEATS, getattr(_S, 'VOICES', {}),
        getattr(_S, 'CAPTIONS', 'on'), getattr(_S, 'CAST', {}),
        getattr(_S, 'NARRATOR_BODY', None), getattr(_S, 'TONE', 'normal'),
        getattr(_S, 'DIRECTOR', False), getattr(_S, 'DEBUG', False),
        getattr(_S, 'MOVEMENT', False))
    return True


load_script()

GROUND = dict(bed=0.66, desk=0.93, living=0.90, field=0.88, outside=0.88,
              forest=0.88, card=0.90, black=0.90, anatomy=0.90)
# Parts-built locations carry their own floor line in the recipe. Reading it
# from there rather than repeating it here is what stops a room where the
# furniture sits on one line and the people on another.
GROUND.update({n: _pl.ground_of(n) for n in _pl.PLACES})


# How far from centre the portrait cut lets a character stand. It used to be
# a flat 0.20, which is right for ONE person and wrong for two: the parser
# stages a pair 600 apart in 1280-space, which came out 47% of the frame
# apart in 16:9 and 19% in 9:16. They overlapped into one silhouette with two
# heads, and every two-hander ever rendered vertically had it.
#
# A pair needs room; a crowd needs to stay in frame. So it is per-beat now,
# set from how many people are standing there.
XSPREAD = [0.20]


def x_spread_for(n):
    if n <= 1:
        return 0.20
    if n == 2:
        return 0.38          # a two-shot: clear air between them
    if n == 3:
        return 0.32
    return 0.27              # a crowd is allowed to overlap, and should


def _x(x):
    """Beat x coords are written in 1280-space; pull toward centre in portrait."""
    if PORTRAIT:
        return RW * (0.5 + (x - 640) / 640.0 * XSPREAD[0])
    return RW * (x / 1280.0)


def _set_render_size(w, h):
    """Point the drawing helpers at a different canvas for a moment, and hand
    back what they were using so it can be put straight back."""
    global RW, RH
    was = (RW, RH)
    RW, RH = int(w), int(h)
    return was


def beat_frames(t0, dur):
    """How many frames a beat gets, taken from the clock and not from itself.

    `int(dur * FPS)` throws away up to a whole frame per beat and the loss
    ACCUMULATES. Measured on a 55-beat script: the picture was 0.3s ahead of
    its own soundtrack by beat ten, 1.3s by beat forty and 1.8s - 21 frames -
    by the end. That is exactly why a video looks fine at the start and badly
    out of step after the middle. Taking each boundary from the running total
    instead holds the whole video inside half a frame, however long it runs.
    """
    return max(1, int(round((t0 + dur) * FPS)) - int(round(t0 * FPS)))


def _held_of(beat, nm):
    """What this person has in their hand on this beat, or nothing.

    The beat wins when it says anything at all, including saying `none` -
    `[hold] none` is an instruction, not a gap - and the cast line is what
    is left when the beat is silent.
    """
    k = str(nm).lower()
    hs = beat.get('holds') or {}
    if k in hs:
        return str(hs[k]).lower() if hs[k] else None
    c = CAST.get(k) or {}
    return str(c.get('held')).lower() if c.get('held') else None


def _prev_beat(b):
    """The shot before this one, for a transition to arrive from."""
    want = b.get('id')
    for i, x in enumerate(BEATS):
        if x is b or (want is not None and x.get('id') == want):
            return BEATS[i - 1] if i > 0 else None
    return None


def render_beat(b, dur, gi, t0=None, _at=None):
    # Card text is scaled for the whole BEAT, not just its overlay: a chart
    # heading and a diagram label are card text too, and both are drawn well
    # before overlay() is reached. Put back afterwards rather than left set,
    # because the same module draws the next beat and a size that leaks is a
    # bug nobody would ever find.
    _card_was = CARD_TEXT[0]
    CARD_TEXT[0] = float(b.get('cardtext') or _card_was)
    try:
        if THEME.get("engine") == "svg":
            import inkline
            return inkline.render_beat(b, dur, gi, t0, _at)
        return _render_beat(b, dur, gi, t0, _at)
    finally:
        CARD_TEXT[0] = _card_was


def _render_beat(b, dur, gi, t0=None, _at=None):
    # t0 is where this beat starts on the soundtrack. Without it, the old
    # per-beat count is used - which is what a one-frame editor preview wants,
    # and what any caller that does not know its place in the timeline gets.
    #
    # _at asks for ONE frame at a named point in the beat, and is how a
    # transition gets hold of the last frame of the shot it is leaving without
    # drawing that whole shot a second time.
    nf = 1 if _at is not None else (
        beat_frames(t0, dur) if t0 is not None else max(1, int(dur * FPS)))
    out = []
    speaker, line = b.get('speaker'), b.get('line')
    night = bool(b.get('night'))
    light = b.get('look') or ('night' if night else 'day')
    state = b.get('state') or 'clean'
    # How far back the camera is. It reaches the scene painter as well as the
    # characters, so a `far` shot is a bigger room rather than smaller people.
    # The FIRST shot of the plan, not the current one. `far` decides how the
    # background BITMAP is painted, and that bitmap is cached once for the
    # whole beat - a cut inside a beat re-crops the same painting, it cannot
    # repaint it. That is why `far` and `fit` are refused inside a shot list
    # by the parser: they are the two that change the painting rather than
    # the crop, and silently ignoring them would be worse than saying so.
    far = SHOT_SCALE.get(shot_plan(b, dur)[0][0] or 'wide', 1.0)
    # The crowd is baked into the background, so the camera magnifies it along
    # with everything else - and a shot that pushes in 1.8x turns twenty
    # background people into twenty giants with their heads out of frame. So
    # the further the camera pushes, the further the crowd drops back. It is
    # what a longer lens does to a background, and it is the difference between
    # a room with people in it and a wall of faces.
    base = bg_image(b['bg'], b.get('tint'), night, light, state, far,
                    b.get('crowd', 0),
                    CROWD_FADE.get(shot_plan(b, dur)[0][0] or 'wide', 1.0))
    for k in range(nf):
        # Where this frame truly falls inside the beat. Spreading 0..1 across
        # the frame count instead made every beat's captions and animation run
        # to a slightly wrong clock as well.
        t = _at if _at is not None else (
            min(1.0, (k / FPS) / dur) if (t0 is not None and dur > 0)
            else k / max(1, nf - 1))
        idx = gi + k
        img = base.copy()
        # The room breathing. Over the painted bitmap, under everything the
        # scene puts in front of it.
        if not b.get('diagram') and b['bg'] not in ('card', 'black'):
            draw_ambient(img, b['bg'], idx)
        d = ImageDraw.Draw(img)
        pixel_first = THEME.get("engine") == "pixel"
        if b.get('diagram') and not pixel_first:
            diagram(d, b['diagram'], t, idx, b.get('diagramlabel'),
                    b.get('meter'))
        chars = b.get('chars', [])
        n = len(chars)
        fit = 1.0 if n <= 2 else (0.80 if n <= 4 else 0.66)   # a crowd has to fit
        base_s = (RH * CHAR_FRAC / 400.0) * b.get('scale', 1.0) * fit * far
        char_px = RH * CHAR_FRAC * b.get('scale', 1.0) * fit * far  # pixel styles
        gy = ground_at(b.get('ground', GROUND.get(b['bg'], GROUNDY)), far)
        # The parallax. The cast travels slightly against the room during a
        # camera move, which is the only cue a flat picture has for depth.
        pdx, pdy = move_offset(b, t)
        # odd indices sit slightly further back, and are drawn first so the
        # front row overlaps them - that staggering is what stops a line of
        # characters looking like a police lineup
        # nochars draws the frame with nobody in it, but keeps them in `chars`
        # so the camera lands in exactly the same place. The cover renders the
        # shot twice - once with, once without - and subtracts the two to cut
        # the character out. That only works if the two frames line up.
        if b.get('nochars'):
            order = []
        else:
            order = ([i for i in range(n) if i % 2]
                     + [i for i in range(n) if not i % 2])
        pixel_style = THEME.get("engine") == "pixel"
        XSPREAD[0] = x_spread_for(len(chars))
        # Behind the people: furniture, vehicles, anything they stand in
        # front of. Drawn after the room and before the cast so the cast
        # overlaps it, which is the whole of depth in a flat picture.
        if not pixel_style:
            # Everything behind the back row of the cast.
            draw_props(img, b, t, dur, lo=-1e9, hi=Z_BACK_ROW)
            d = ImageDraw.Draw(img)
        # Where we are inside the current shot, in seconds. One beat can now
        # be several shots, and everything that is supposed to happen "at the
        # top" - the settle, the mood arriving - happens at the top of a SHOT.
        # Where each carrying hand ended up this frame. Characters fill it
        # in as they draw; the props that ride in a hand read it afterwards.
        _hands = {}
        _sn, _shot_t, _si = shot_at(b, t, dur)
        _plan = shot_plan(b, dur)
        _shot_len = max(0.2, _plan[_si][2] - _plan[_si][1]) if dur else 0.0
        # What everybody's face was doing a moment ago, so the new mood can
        # ARRIVE rather than appear.
        #
        # The gate is the scene and an explicit transition, and deliberately
        # NOT the shot size. Gating on the shot was the obvious thing and it
        # was wrong: this parser varies the framing between beats on purpose,
        # so almost no two beats in a row share a size and the whole pass
        # would have done nothing in a real script. What actually matters is
        # whether the audience is still watching the same moment - and a
        # push in from mid to close is the same moment. A cut to somewhere
        # else is not, and across one of those a face is allowed to simply
        # be different, because that is what a cut is for.
        #
        # It is also the rule the BODY already follows: the settle overshoot
        # runs at the top of every beat in a scene, cut or no cut. A face
        # that arrived differently from the body it is on would be worse
        # than one that did not arrive at all.
        _was = {}
        _had = {}
        _pb = _prev_beat(b)
        if _pb is not None and not b.get('trans') \
                and _pb.get('bg') == b.get('bg'):
            _was = {str(c[0]): c[3] for c in (_pb.get('chars') or [])}
            # and what was in their hands. Same gate as the face, for the
            # same reason: across a cut an object is allowed to have got
            # there while we were looking somewhere else.
            _had = {str(c[0]): _held_of(_pb, c[0])
                    for c in (_pb.get('chars') or [])}
        # Who is talking, where they are standing, and how much talking is
        # actually happening this frame. Worked out once for the beat rather
        # than once per character, because it is the same answer every time
        # and reading the voice envelope is the expensive half.
        _sp_x, _sp_e = None, 0.0
        if b.get('line') and not b.get('nochars'):
            _spk = str(b.get('speaker') or '')
            if _spk in NARR_SPEAKERS:
                _spk = NARRATOR_BODY or ''
            if _spk:
                _sp_x = next((c[1] for c in chars if str(c[0]) == _spk), None)
            if _sp_x is not None:
                _sp_e = speech_energy(b['id'], max(0.0, t * dur - LEAD), dur)
        arr = np.asarray(img).copy() if pixel_style else None
        _mid_done = [False]

        def _mid_props():
            # Props that live BETWEEN the two rows of cast - a table with
            # somebody behind it and somebody in front of it. This is the
            # pass that did not exist, and its absence is why a prop could
            # only ever be behind everybody or in front of everybody.
            if _mid_done[0] or pixel_style:
                return
            _mid_done[0] = True
            draw_props(img, b, t, dur, lo=Z_BACK_ROW, hi=Z_FRONT_ROW)

        for i in order:
            nm, x, pose, expr = chars[i]
            back = (i % 2) and n > 1
            if not back:
                _mid_props()
                d = ImageDraw.Draw(img)
            # the shadow first, so the figure is drawn on top of its own
            sx = _x(x)
            sgy = RH * (gy - (0.045 if back else 0))
            sw = (char_px if pixel_style else base_s * 400) * \
                (0.90 if back else 1.0) * 0.46
            if pixel_style:
                contact_shadow(arr, sx, sgy, sw, 0.26, blocky=True)
            else:
                contact_shadow(img, sx, sgy, sw, 0.32)
                d = ImageDraw.Draw(img)
            # How dark is the wall behind THIS person, right now. Read from
            # the frame rather than from the scene name, because the same
            # room is bright in one corner and black in another, and because
            # a rule per place would need writing again for every place
            # anybody adds.
            _rim = None if pixel_style else rim_for(
                img, sx, sgy - (base_s * 400) * 1.05, (base_s * 400) * 0.42)
            look = look_from_cast(
                CAST.get(str(nm).lower()),
                haircol=zlib.crc32(str(nm).lower().encode()) % len(HAIRS),
                beard=b.get('beard'), hat=b.get('hat'))
            # A build set on the BEAT beats the one on the cast line. This is
            # the whole reason [build] exists: CAST describes somebody for the
            # length of a video, and the one thing a training video is about
            # is a person who does not stay the same shape.
            _bo = (b.get('builds') or {}).get(str(nm).lower())
            if _bo:
                look = dict(look, build=_bo)
            # Same rule for what is in their hand and where they are looking.
            # Both are things a person changes twenty times in a two-minute
            # video, so the beat has to be able to beat the CAST line.
            _ho = (b.get('holds') or {}).get(str(nm).lower())
            if _ho:
                look = dict(look, held=_ho)
            _go = (b.get('gazes') or {}).get(str(nm).lower())
            if _go:
                look = dict(look, gaze=_go)
            # and what they are wearing. Same rule again: CAST dresses somebody
            # for a whole video, and a video that is ABOUT the clothes needs to
            # change them without changing who is wearing them.
            _wo = (b.get('garbs') or {}).get(str(nm).lower())
            if _wo:
                look = dict(look, garb=_wo)
            # Who is actually mouthing this line?
            #
            # A named speaker is easy: the character with that name, nobody
            # else. Narration is the hard one, because the narrator is a voice
            # and a voice has no face.
            #
            # This used to guess - during narration the one person on screen
            # got the mouth, and a group got nothing. It guessed wrong
            # constantly. The narration wore whichever face happened to be
            # standing alone, so the same voice came out of Sam in one shot and
            # a stranger in the next, and went silent the moment a second
            # person walked on. That reads as broken lip sync because it IS
            # broken lip sync.
            #
            # Now the script says so: `NARRATOR BODY: sam` and Sam mouths the
            # narration whenever Sam is on screen, however many people are up
            # there with him. Without that line nobody mouths narration at all,
            # which is honest - an unattached voice has no mouth to move.
            #
            # It starts from the moment the clip starts, not the beat - the
            # mixer puts every clip a fraction of a second in, so t=0 is silence.
            talk = 0.0
            listen = None
            prev_expr = _was.get(str(nm))
            # WATCHING. A person in a room where something is happening
            # looks at the thing that is happening - and this is nearly
            # free, because the listening pass already knows how to point a
            # head at a moving target. It does it for whoever is speaking.
            # A prop is just another target, and it outranks the speaker,
            # because when a car is coming at you, you are not looking at
            # the person talking about it.
            # A reaction replaces the pose and the mood from its moment
            # on. It goes BEFORE the watch, because a person mid-flinch is
            # not tracking anything - and before the expression blend, so
            # the new mood arrives rather than appears.
            #
            # Several [react] lines on one person is a TRACK: a list of
            # poses with times against them. It always was - they stack and
            # each one overwrites the last - which is why nothing new had to
            # be invented in the script language to get a character who does
            # three things in one beat. What was missing was the moving.
            _swap, _since = None, None
            for _r in (b.get('react') or []):
                if str(_r[0]) != str(nm).lower():
                    continue
                _rw = _r[3]
                _rat = (cue_seconds(b.get('id'), b.get('line'), _rw, dur)
                        if isinstance(_rw, str) else float(_rw or 0.0))
                if dur and t * dur >= _rat:
                    if expr != _r[2]:
                        prev_expr = expr
                    if _r[1] != pose:
                        _swap = pose
                    pose, expr = _r[1], _r[2]
                    _since = t * dur - _rat
            # The new pose keeps its own clock. Without this a performance
            # that fires two seconds into a beat is handed a clock that says
            # two seconds and plays its last frame first - a jawdrop that has
            # already finished dropping, which is the bug nobody saw because
            # a pose that cuts in looks wrong anyway. Re-basing fixes that
            # AND hands `_settle` the moment of the change, so the body
            # overshoots and comes back the way it does on any other arrival.
            _rebase, _posemix = None, None
            if POSE_BLEND[0] and _since is not None:
                _rebase = _since
                if _swap:
                    _posemix = (_swap, _pose_k(_since))
            _watch = (b.get('watch') or {}).get(str(nm).lower())
            if _watch:
                _wp = prop_here(b, _watch, t, dur)
                if _wp is not None:
                    listen = (1 if _wp[0] > x else (-1 if _wp[0] < x else 0),
                              None)
            # New in the hand this beat, and this person was on screen
            # without it a moment ago: bring it up rather than switch it on.
            _now_held = _held_of(b, nm)
            _reaching = bool(_now_held) and str(nm) in _had \
                and _had.get(str(nm)) != _now_held
            if b.get('line'):
                sp = str(b.get('speaker') or '')
                if sp in NARR_SPEAKERS:
                    mine = bool(NARRATOR_BODY) and str(nm) == NARRATOR_BODY
                else:
                    mine = str(nm) == sp
                if mine:
                    talk = mouth_open(b['id'], max(0.0, t * dur - LEAD))
                    # Turn to whoever is being spoken to. A listener who
                    # turns while the speaker keeps addressing the far wall
                    # is WORSE than neither of them moving, because now one
                    # of them is visibly being ignored - and that only
                    # showed up on a rendered frame, never in the code.
                    #
                    # Only in a two-hander. With three people on stage there
                    # is no way to know which of them is being addressed,
                    # and guessing would put the wrong face in the wrong
                    # direction half the time. No energy is passed: the
                    # speaker is already moving with the voice and does not
                    # nod at themselves.
                    if len(chars) == 2:
                        _ox = next((c[1] for c in chars
                                    if str(c[0]) != str(nm)), None)
                        if _ox is not None and _ox != x:
                            listen = (1 if _ox > x else -1, None)
                elif _sp_x is not None:
                    # Everybody else on the stage. Which SIDE the voice is
                    # coming from is all a listener needs: the eyes go that
                    # way, and so does the head.
                    #
                    # Set for the WHOLE beat, not only while there is sound.
                    # Attention is not something a person switches off at a
                    # comma - gating the gaze on the energy made the head
                    # flick to the speaker as the line started and flick
                    # away as it ended, twice a beat, which is a tic. Only
                    # the nod and the lean are gated; where somebody is
                    # looking holds.
                    listen = (1 if _sp_x > x else (-1 if _sp_x < x else 0),
                              _sp_e)
            if pixel_style:
                cols = dict(char_colours(str(nm), look.get('skin'), look.get('shirt')),
                            hair=HAIRS[int(look['haircol']) % len(HAIRS)],
                            shoe=(48, 44, 52), white=P['white'], mouth=(140, 70, 70))
                _px.person(arr, _x(x) + pdx, RH * (gy - (0.045 if back else 0)) + pdy,
                           char_px * (0.90 if back else 1.0), pose, expr, look,
                           cols, INK, small=RH < 60)
            else:
                character(d, _x(x) + pdx, RH * (gy - (0.045 if back else 0)) + pdy,
                          base_s * (0.90 if back else 1.0), pose, expr, idx,
                          seed=str(nm), look=look, talk=talk, listen=listen,
                          prev_expr=prev_expr, rim=_rim,
                          reaching=_reaching,
                          carry=_hands.setdefault(str(nm).lower(), [None]),
                          # seconds into THIS beat, which is what the settle
                          # runs on. The breath runs on wall time instead.
                          # Seconds into the CURRENT SHOT, not the beat.
                          # The settle - the little weight-landing overshoot
                          # at the top of a beat - is what makes a body
                          # arrive. Running it once per beat while the camera
                          # cut three times left two of those three shots
                          # opening on somebody already still.
                          # and when a reaction has fired, the clock starts
                          # again from the reaction rather than from the cut
                          blend=_posemix,
                          beat_t=(_rebase if _rebase is not None
                                  else ((_shot_t * _shot_len) if dur
                                        else None)))
        # A staging with nothing in the front row at all still has to get
        # its middle props drawn.
        _mid_props()
        d = ImageDraw.Draw(img)

        # And everything in front of the cast, plus whatever is in a hand.
        if not pixel_style:
            draw_props(img, b, t, dur, hands=_hands,
                       lo=Z_FRONT_ROW, hi=1e9)
            d = ImageDraw.Draw(img)

        # The camera. Cards, diagrams and empty frames are composed as whole
        # pictures and are left alone; only shots with people in them are
        # framed. Nothing else in this function knows the camera exists.
        box = None
        if not b.get('diagram') and b['bg'] not in ('card', 'black'):
            box = cam_box(b, t, chars, gy,
                          RH * CHAR_FRAC * b.get('scale', 1.0) * fit * far,
                          dur)
            # The drift. A shot the camera was not cropping gets a few pixels
            # of margin so there is somewhere to drift TO - without it the
            # frame would have to be resampled to move, which costs a blur
            # and a lot of time for three pixels.
            if LOOK_ON[0] and chars:
                _hx, _hy = handheld(idx)
                if box is None:
                    box = (HAND_PAD, HAND_PAD, RW - HAND_PAD, RH - HAND_PAD)
                _mx = int(round(_hx))
                _my = int(round(_hy))
                _mx = max(-box[0], min(RW - box[2], _mx))
                _my = max(-box[1], min(RH - box[3], _my))
                box = (box[0] + _mx, box[1] + _my,
                       box[2] + _mx, box[3] + _my)

        if pixel_style:
            # The pixel branch never reaches finish(), so the variant's two
            # after-the-characters pieces have to be done here: the water that
            # crosses their shins, and the colour grade. Both run at grid
            # resolution, before the scale-up, so they stay blocky.
            if has_fg(b['bg'], state) and not b.get('nofg'):
                fg = fg_image(b['bg'], night, state)
                arr = np.asarray(Image.alpha_composite(
                    Image.fromarray(arr).convert('RGBA'), fg).convert('RGB'),
                    np.uint8).copy()
            if _var.has_grade(light, state):
                arr = _var.grade(arr, light, state, True, b['bg'])
            if box:
                # A pixel frame has to keep whole pixels, so the crop is snapped
                # to one the output divides exactly - otherwise the blocks come
                # out different sizes across the frame and the style falls apart.
                box = _pixel_snap(box)
                arr = arr[box[1]:box[3], box[0]:box[2]]
            # whole-number scale-up, nearest neighbour: every art pixel becomes
            # an exact block. Any smoothing here would undo the whole style.
            im = Image.fromarray(arr).resize((OW, OH), Image.NEAREST)
            if b.get('diagram'):
                # Diagrams carry labels and numbers. Drawn on the 320x180 grid
                # they came out as full-size type on a postage stamp, then blown
                # up into unreadable overlapping letters. They are drawn on the
                # finished frame instead, like the captions.
                _rw, _rh = _set_render_size(OW, OH)
                try:
                    diagram(ImageDraw.Draw(im), b['diagram'], t, idx,
                            b.get('diagramlabel'), b.get('meter'))
                finally:
                    _set_render_size(_rw, _rh)
        else:
            if has_fg(b['bg'], state) and not b.get('nofg'):
                img = Image.alpha_composite(
                    img.convert('RGBA'),
                    fg_image(b['bg'], night, state)).convert('RGB')
            if box:
                img = img.crop(box)
            im = downsample(img)
            # the grade goes on here, with the characters in the picture but
            # before the captions - a subtitle should stay white in a red room
            im = Image.fromarray(scene_grade(finish(im, light, state,
                                                    b['bg']), b['bg']))
        if b.get('visual'):
            import visual_story as _story
            def _story_actor(draw, name, x, feet, radius, obj, progress):
                # The visual board owns placement, and the regular character
                # renderer owns the art, clothing and performance - INCLUDING
                # when the board is driving an interaction.
                #
                # There used to be a second renderer here for that case, with
                # its own torso, legs, arms and hands. It was a different
                # person: no costume, no build, no hair, no gaze, no shoes,
                # and none of the body work. The only thing it could do that
                # this one could not was put a hand on a named point, and
                # this one can do that now.
                lk = look_from_cast(CAST.get(name))
                _pose = obj.get('pose', 'stand')
                _reach = None
                if obj.get('rig'):
                    # The board thinks in radii from the actor's centre; the
                    # renderer thinks in pixels from the ground. One line of
                    # arithmetic is the whole bridge.
                    _off = obj.get('_hand_offset')
                    if _off:
                        _reach = (x + _off[0] * radius,
                                  (feet - radius) + _off[1] * radius)
                    if float(obj.get('_sit') or 0.0) > 0.5:
                        _pose = 'sit'
                character(draw, x, feet, radius * 2 / 420,
                          _pose, obj.get('mood', 'neutral'),
                          idx, seed=name, look=lk, beat_t=progress * dur,
                          reach=_reach)
            im = _story.draw(b['visual'], (OW, OH), t, dur, lambda px: _fonts.get(int(px), 'bold'), P, ICONS,
                             _story_actor,
                             lambda word: cue_seconds(b.get('id'), b.get('line'), word, dur))
        # Effects go on the FINISHED frame: in front of the characters, because
        # fire licks over somebody's legs and an explosion covers them - but
        # before the captions below, because a subtitle nobody can read through
        # the fire is a broken subtitle.
        # Where the person on screen is, as a fraction across the FINISHED
        # frame - which means through the camera crop, or a close-up would
        # send everything to the wrong side. An explosion goes off next to
        # them; an object lands on the side they are not standing on.
        aim = None
        if chars:
            sp = str(b.get('speaker') or '')
            ax = next((c[1] for c in chars if str(c[0]) == sp),
                      sum(c[1] for c in chars) / len(chars))
            if box:
                aim = (_x(ax) - box[0]) / max(1, box[2] - box[0])
            else:
                aim = _x(ax) / max(1, RW)
        if b.get('fx'):
            im = _fx.apply(im, b['fx'], t, f"{b['id']}",
                           THEME.get("engine") == "pixel",
                           spot=b.get('fxat'), aim=aim)
        overlay(im, b, t, idx, aim, dur)
        # The director's timeline. Here, after the grade and the effects and
        # before the captions, because a label is a thing an editor put ON
        # the picture rather than a thing in the room - grading it with the
        # room makes it look like it was always there, which is the one
        # thing a label must never look like. And under the captions,
        # because the subtitle is the last word on the frame.
        if DIRECTOR[0]:
            _evs = b.get('_events')
            if _evs is None:
                _evs = _dir.plan(b, dur, lambda w: cue_seconds(
                    b.get('id'), b.get('line'), w, dur))
                b['_events'] = _evs
            draw_events(im, b, t * dur, dur, _evs)
        cap = b.get('captions', CAPTIONS)
        # Words on screen before the words in the ear read as a spoiler - you
        # finish reading the line and then wait for it to be said. The mixer
        # puts every clip 0.2s into its beat, so the text waits for that and a
        # breath more, and arrives just behind the voice instead of ahead of it.
        spoken_yet = (t * dur) >= CAPTION_LEAD
        if speaker and line and not spoken_yet:
            pass
        elif speaker and line and cap == 'pop':
            # one style for everybody: no narrator bar, no speech bubbles, just
            # the words as they are said
            pop_caption(im, line, t, dur, b.get('id'))
        elif speaker and line and cap != 'none':
            if speaker == 'narr':
                if cap == 'on':
                    caption(im, line)
            else:
                sx = next((c[1] for c in b.get('chars', []) if str(c[0]) == speaker), None)
                if sx is None:
                    bx = OW // 2
                elif box:
                    # the speaker moved when the camera did - a bubble pointing
                    # at where they used to be points at nobody
                    bx = int((_x(sx) - box[0]) * OW / max(1, box[2] - box[0]))
                    bx = max(0, min(OW, bx))
                else:
                    bx = int(_x(sx) * OW / RW)
                bubble(im, line, bx)
        # The debug overlay, last of all and over everything including the
        # captions. It is not part of the picture - it is a thing you read
        # while the picture is wrong - so it must never be graded, blended
        # or covered.
        if DEBUG_TIMELINE[0]:
            draw_timeline(im, b, t * dur, dur, b.get('_events'))
        a = film(tone_grade(np.array(im)), idx).astype(np.int16)
        if b.get('shake') and k < nf * 0.6:
            r = random.Random(idx)
            a = np.roll(a, (r.randint(-7, 7), r.randint(-7, 7)), axis=(0, 1))
        out.append(np.clip(a, 0, 255).astype(np.uint8))

    # The transition, last of all. It belongs to the shot being ARRIVED at -
    # written on this beat, drawn over the front of it - because that is the
    # only place a parallel renderer can put it: a worker holds one beat and
    # can reach backwards for the frame it needs, but it can never reach
    # forwards into a beat somebody else is drawing.
    tr = b.get('trans')
    if tr and tr != 'cut' and _at is None and out:
        prev = _prev_beat(b)
        if prev is not None:
            tn = min(len(out), max(1, int(round(_tr.seconds(tr) * FPS))))
            # One extra frame of drawing per transition, and only one: the last
            # frame of the shot we are leaving. Its duration is not known here,
            # so the current beat's stands in - it moves the outgoing captions
            # by a few hundredths of a second, inside a blend that is already
            # half gone.
            pf = render_beat(prev, dur, max(0, gi - 1), None, _at=1.0)[0]
            sd = zlib.crc32(str(b.get('id', '')).encode())
            for k in range(tn):
                out[k] = _tr.apply(pf, out[k], tr, (k + 1) / float(tn), sd)
    return out


def gen_tts():
    tts.fresh_audio('audio')
    tts.pregenerate_clones(BEATS, VOICES)
    durs = {}
    for b in BEATS:
        i = b['id']
        if b.get('speaker') and b.get('line'):
            if b['speaker'] not in VOICES:
                raise SystemExit(f"\nERROR: beat {i} uses speaker {b['speaker']!r}, "
                                 f"not in VOICES ({', '.join(VOICES) or 'empty'}).\n")
            v = VOICES[b['speaker']]
            outw, raw = f"audio/v_{i}.wav", f"audio/r_{i}.wav"
            if not os.path.exists(raw):
                # every line is spoken up front by pregenerate_clones, so a
                # missing file here means that step was skipped or failed
                raise SystemExit(
                    f"\nERROR: nothing was recorded for beat {i} "
                    f"({b['speaker']}: {b['line'][:40]!r}).\n"
                    "  The voice step did not run - see the messages above.\n")
            # the line and the voice's own recording go in too: one drives
            # the level drift, the other is where the breaths come from
            _ref = v.get('ref') or ''
            if _ref and not os.path.isabs(_ref):
                _ref = os.path.join(tts.ROOT, _ref)
            _shift, _gain = v.get('shift', 1.0), 0.0
            if v.get('engine') == 'kokoro':
                # a built-in voice has one dial (speed); the mood adds two
                # more here: a little pitch and a little level
                _m = tts.beat_mood(b)
                _shift = _shift * tts.mood_shift(_m)
                _gain = tts.mood_gain(_m)
            tts.polish(raw, outw, v.get('tempo', 1.0), _shift,
                       f"narration for beat {i}", text=b.get('line'),
                       reference=_ref, gain_db=_gain)
            durs[str(i)] = tts.beat_duration(b, tts.wav_duration(outw))
        else:
            durs[str(i)] = tts.beat_duration(b)
    json.dump(durs, open('durations.json', 'w'))
    print("      tts", len(durs), "lines, total", round(sum(durs.values()), 1), "s")


def _fresh(dirname):
    import glob
    os.makedirs(dirname, exist_ok=True)
    for f in glob.glob(os.path.join(dirname, 'f*.png')):
        os.remove(f)


def main_render(dirname='frames'):
    durs = json.load(open('durations.json'))
    _fresh(dirname)
    fi = 0
    tt = 0.0
    for b in BEATS:
        dur = durs[str(b['id'])]
        gi = int(round(tt * FPS))
        for arr in render_beat(b, dur, gi, tt):
            Image.fromarray(arr).save(f"{dirname}/f{fi:05d}.png")
            fi += 1
        tt += dur
    print(f"      {dirname}", fi)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'tts':
        gen_tts()
    else:
        main_render()


# ===================================================================== charts
# The engine had three diagrams - a brain, a clock and a bar - which is enough
# for a story and nowhere near enough for an explainer. These are the shapes a
# channel that explains things actually needs, and they all take their numbers
# from the script rather than being pictures of nothing.
#
# Every one of them is drawn at OW x OH on the finished frame, not at render
# size, because they carry text and text drawn at 2x and shrunk is mush.

def _chart_title(d, txt, col=None):
    if not txt:
        return
    octext(d, OW // 2, int(OH * 0.07), str(txt).upper(), cfont(46),
           col or P['yellow'], 5)


def _grow(t, i=0, n=1):
    """How far along this element's own entrance is. Staggered, so a chart
    assembles itself instead of appearing all at once - which is the whole
    difference between a slide and a beat of video."""
    start = 0.06 + (i / max(1, n)) * 0.30
    return max(0.0, min(1.0, (t - start) / 0.34))


def chart_bars(d, t, items, title=None):
    """Bars, biggest thing first. The workhorse: any two numbers you want a
    viewer to compare belong here rather than in a sentence."""
    _chart_title(d, title)
    if not items:
        return
    n = len(items)
    top, bot = int(OH * 0.20), int(OH * 0.84)
    hi = max(abs(v) for _, v in items) or 1.0
    slot = (OW * 0.78) / n
    x0 = OW * 0.11
    f = cfont(30)
    fv = cfont(38)
    for i, (name, val) in enumerate(items):
        g = _grow(t, i, n)
        cx = x0 + slot * (i + 0.5)
        bw = slot * 0.52
        h = (bot - top) * (abs(val) / hi) * g
        col = chart_col(i)
        d.rounded_rectangle([cx - bw / 2, bot - h, cx + bw / 2, bot],
                            int(OW * 0.008), fill=col, outline=INK, width=4)
        if g > 0.55:
            txt = f"{val:g}"
            octext(d, int(cx), int(bot - h - fv.size * 1.25), txt, fv, col, 5)
        w2 = d.textlength(str(name), font=f)
        d.text((cx - w2 / 2, bot + int(OH * 0.02)), str(name), font=f,
               fill=CARD_INK)
    d.line([(x0 - OW * 0.02, bot), (x0 + OW * 0.80, bot)], fill=CARD_INK, width=5)


def chart_pie(d, t, items, title=None):
    """A ring, not a solid circle - the hole is where the headline number goes,
    and a headline number is the only reason to show a proportion at all."""
    _chart_title(d, title)
    if not items:
        return
    tot = sum(abs(v) for _, v in items) or 1.0
    cx, cy = OW * 0.36, OH * 0.54
    R = min(OW, OH) * 0.26
    ang = -90.0
    sweep_all = min(1.0, t / 0.55)
    for i, (name, val) in enumerate(items):
        span = 360.0 * (abs(val) / tot)
        a0, a1 = ang, ang + span * sweep_all
        if a1 - a0 > 0.4:
            d.pieslice([cx - R, cy - R, cx + R, cy + R], a0, a1,
                       fill=chart_col(i), outline=INK, width=4)
        ang += span
    d.ellipse([cx - R * 0.52, cy - R * 0.52, cx + R * 0.52, cy + R * 0.52],
              fill=CARD_BG, outline=INK, width=4)
    big = items[0]
    octext(d, int(cx), int(cy - cfont(52).size * 0.62),
           f"{abs(big[1]) / tot * 100:.0f}%", cfont(52), chart_col(0), 5)
    # the key, down the right hand side
    fy = cfont(30)
    ky = OH * 0.30
    for i, (name, val) in enumerate(items):
        if _grow(t, i, len(items)) <= 0.1:
            continue
        d.rounded_rectangle([OW * 0.66, ky, OW * 0.66 + OW * 0.028,
                             ky + OW * 0.028], 6, fill=chart_col(i),
                            outline=INK, width=3)
        d.text((OW * 0.71, ky - 4), str(name), font=fy, fill=CARD_INK)
        ky += OH * 0.10


def chart_line(d, t, items, title=None):
    """A trend. Draws itself left to right as the beat runs, which is the only
    honest way to animate a line: the shape arrives in the order it happened."""
    _chart_title(d, title)
    pts = [v for _, v in items]
    if len(pts) < 2:
        return
    lo, hi = min(pts), max(pts)
    rng = (hi - lo) or 1.0
    l, r = OW * 0.12, OW * 0.90
    top, bot = OH * 0.22, OH * 0.80
    d.line([(l, bot), (r, bot)], fill=CARD_INK, width=4)
    d.line([(l, top), (l, bot)], fill=CARD_INK, width=4)
    xy = [(l + (r - l) * i / (len(pts) - 1),
           bot - (bot - top) * ((v - lo) / rng)) for i, v in enumerate(pts)]
    grow = max(0.0, min(1.0, (t - 0.08) / 0.60))
    keep = 1 + int((len(xy) - 1) * grow)
    seg = xy[:keep]
    if grow > 0 and keep < len(xy):
        a, b_ = xy[keep - 1], xy[keep]
        f = (grow * (len(xy) - 1)) % 1.0
        seg = seg + [(a[0] + (b_[0] - a[0]) * f, a[1] + (b_[1] - a[1]) * f)]
    if len(seg) > 1:
        d.line(seg, fill=chart_col(0), width=9, joint='curve')
    for i, (px, py) in enumerate(seg):
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=chart_col(0),
                  outline=INK, width=3)
    f = cfont(26)
    for i, (name, _v) in enumerate(items):
        if i >= len(seg):
            break
        w2 = d.textlength(str(name), font=f)
        d.text((xy[i][0] - w2 / 2, bot + int(OH * 0.03)), str(name), font=f,
               fill=CARD_INK)
    if grow > 0.95:
        # pulled in from the right edge, or the last value is half off screen
        lx = min(xy[-1][0], OW - OW * 0.07)
        octext(d, int(lx), int(xy[-1][1] - OH * 0.10), f"{pts[-1]:g}",
               cfont(40), chart_col(0), 5)


def chart_scale(d, t, items, title=None):
    """Two things weighed against each other. A balance beam says 'these are
    not equal' faster than two bars do, because the tilt IS the argument."""
    _chart_title(d, title)
    if len(items) < 2:
        return
    (na, va), (nb, vb) = items[0], items[1]
    tot = (abs(va) + abs(vb)) or 1.0
    tilt = (abs(va) - abs(vb)) / tot
    tilt *= min(1.0, t / 0.45)
    cx, cy = OW * 0.5, OH * 0.46
    arm = OW * 0.30
    dy = arm * 0.34 * tilt
    d.polygon([(cx - OW * 0.035, OH * 0.80), (cx + OW * 0.035, OH * 0.80),
               (cx, cy + OH * 0.03)], fill=(120, 118, 126), outline=INK)
    d.line([(cx - arm, cy - dy), (cx + arm, cy + dy)], fill=CARD_INK, width=10)
    for sgn, nm, val, i in ((-1, na, va, 0), (1, nb, vb, 1)):
        px = cx + sgn * arm
        py = cy + sgn * dy
        r_ = OW * 0.075
        d.line([(px, py), (px, py + OH * 0.07)], fill=CARD_INK, width=5)
        d.ellipse([px - r_, py + OH * 0.07 - r_ * 0.42,
                   px + r_, py + OH * 0.07 + r_ * 0.42],
                  fill=chart_col(i), outline=INK, width=4)
        octext(d, int(px), int(py + OH * 0.07 - cfont(40).size * 0.48),
               f"{val:g}", cfont(40), CARD_BG, 0)
        f = cfont(30)
        w2 = d.textlength(str(nm), font=f)
        d.text((px - w2 / 2, py + OH * 0.15), str(nm), font=f, fill=CARD_INK)


def chart_stat(d, t, items, title=None):
    """One enormous number. The most under-used shape in explainer video and
    the most screenshot-able frame you can cut."""
    _chart_title(d, title)
    if not items:
        return
    name, val = items[0]
    g = min(1.0, t / 0.30)
    sz = int(150 * (0.72 + 0.28 * g))
    octext(d, OW // 2, int(OH * 0.30), f"{val:g}", cfont(sz), chart_col(2), 9)
    octext(d, OW // 2, int(OH * 0.62), str(name).upper(), cfont(44), CARD_INK, 5)
    w2 = OW * 0.30 * g
    d.rounded_rectangle([OW / 2 - w2, OH * 0.575, OW / 2 + w2, OH * 0.575 + 8],
                        4, fill=chart_col(2))


def chart_steps(d, t, items, title=None):
    """A → B → C. Three or four boxes and the arrows between them: process,
    causation, a chain of consequences."""
    _chart_title(d, title)
    n = len(items)
    if not n:
        return
    bw = min(OW * 0.24, (OW * 0.86) / n - OW * 0.03)
    bh = OH * 0.24
    gap = (OW * 0.86 - bw * n) / max(1, n - 1) if n > 1 else 0
    x = OW * 0.07
    cy = OH * 0.48
    f = cfont(30)
    for i, (name, _v) in enumerate(items):
        g = _grow(t, i, n)
        if g <= 0.02:
            x += bw + gap
            continue
        hh = bh * g
        d.rounded_rectangle([x, cy - hh / 2, x + bw, cy + hh / 2],
                            int(OW * 0.012), fill=chart_col(i), outline=INK,
                            width=5)
        if g > 0.6:
            for j, ln in enumerate(wrap(d, str(name), f, bw - OW * 0.03)[:3]):
                w2 = d.textlength(ln, font=f)
                d.text((x + bw / 2 - w2 / 2,
                        cy - f.size * 1.5 + j * f.size * 1.3), ln, font=f,
                       fill=CARD_BG)
        if i < n - 1 and g > 0.85:
            ax = x + bw + gap * 0.5
            d.polygon([(ax - gap * 0.22, cy - OH * 0.03),
                       (ax + gap * 0.28, cy),
                       (ax - gap * 0.22, cy + OH * 0.03)], fill=CARD_INK)
        x += bw + gap


CHART_FN.update({'bars': chart_bars, 'pie': chart_pie, 'line': chart_line,
                 'scale': chart_scale, 'stat': chart_stat, 'steps': chart_steps})


# ==================================================================== objects
# Things that appear next to a character to carry a point: a burger when the
# line is about food, a clock when it is about time, a question mark when
# somebody does not know.
#
# They are icons, not scenery. The props in places.py furnish a room and sit
# still; these arrive on a beat, pop, and are there to be looked at - which is
# why they are drawn big, in flat chart colour, on the finished frame.

def _pop(t):
    """The overshoot every good pop-in has: past full size, then settle."""
    if t <= 0:
        return 0.0
    g = min(1.0, t / 0.22)
    return (1 - (1 - g) ** 3) * (1.0 + 0.16 * math.sin(min(1.0, t / 0.34) * math.pi))


def _ic_burger(d, cx, cy, r, col):
    d.rounded_rectangle([cx - r, cy - r * 0.78, cx + r, cy - r * 0.16],
                        int(r * 0.5), fill=(226, 160, 84), outline=INK, width=5)
    d.rounded_rectangle([cx - r, cy - r * 0.20, cx + r, cy + r * 0.06], 6,
                        fill=(126, 190, 108), outline=INK, width=5)
    d.rounded_rectangle([cx - r * 0.94, cy + r * 0.02, cx + r * 0.94, cy + r * 0.34],
                        8, fill=(140, 84, 58), outline=INK, width=5)
    d.rounded_rectangle([cx - r, cy + r * 0.30, cx + r, cy + r * 0.74],
                        int(r * 0.3), fill=(214, 150, 78), outline=INK, width=5)


def _ic_clock(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=P['white'], outline=INK, width=6)
    for k in range(12):
        a = math.radians(k * 30)
        d.ellipse([cx + math.cos(a) * r * .78 - r * .05, cy + math.sin(a) * r * .78 - r * .05,
                   cx + math.cos(a) * r * .78 + r * .05, cy + math.sin(a) * r * .78 + r * .05],
                  fill=INK)
    d.line([(cx, cy), (cx, cy - r * 0.52)], fill=INK, width=8)
    d.line([(cx, cy), (cx + r * 0.62, cy + r * 0.16)], fill=col, width=7)


def _ic_heart(d, cx, cy, r, col):
    pts = []
    for i in range(36):
        th = 2 * math.pi * i / 36
        x = 16 * math.sin(th) ** 3
        y = -(13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th)
              - math.cos(4 * th))
        pts.append((cx + x * r / 17.0, cy + y * r / 15.0))
    d.polygon(pts, fill=(232, 74, 92), outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=5)


def _ic_question(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=INK, width=6)
    f = font(int(r * 1.5))
    octext(d, int(cx), int(cy - r * 0.72), "?", f, CARD_BG, 0)


def _ic_bang(d, cx, cy, r, col):
    d.polygon([(cx, cy - r), (cx + r * 0.92, cy + r * 0.72),
               (cx - r * 0.92, cy + r * 0.72)], fill=(250, 196, 62), outline=INK)
    d.line([(cx, cy - r), (cx + r * .92, cy + r * .72), (cx - r * .92, cy + r * .72),
            (cx, cy - r)], fill=INK, width=6)
    d.rounded_rectangle([cx - r * .10, cy - r * .34, cx + r * .10, cy + r * .26],
                        5, fill=INK)
    d.ellipse([cx - r * .12, cy + r * .38, cx + r * .12, cy + r * .60], fill=INK)


def _ic_skull(d, cx, cy, r, col):
    d.rounded_rectangle([cx - r * .78, cy - r * .86, cx + r * .78, cy + r * .34],
                        int(r * .45), fill=P['white'], outline=INK, width=6)
    d.rounded_rectangle([cx - r * .42, cy + r * .28, cx + r * .42, cy + r * .82],
                        int(r * .18), fill=P['white'], outline=INK, width=6)
    for sgn in (-1, 1):
        d.ellipse([cx + sgn * r * .36 - r * .26, cy - r * .46,
                   cx + sgn * r * .36 + r * .26, cy + r * .06], fill=INK)
    d.polygon([(cx, cy + r * .02), (cx + r * .13, cy + r * .26),
               (cx - r * .13, cy + r * .26)], fill=INK)


def _ic_bulb(d, cx, cy, r, col):
    d.ellipse([cx - r * .70, cy - r * .92, cx + r * .70, cy + r * .34],
              fill=(250, 214, 96), outline=INK, width=6)
    d.rounded_rectangle([cx - r * .34, cy + r * .22, cx + r * .34, cy + r * .74],
                        6, fill=(170, 168, 176), outline=INK, width=5)
    for k in range(3):
        yy = cy + r * (.34 + k * .16)
        d.line([(cx - r * .34, yy), (cx + r * .34, yy)], fill=INK, width=4)
    for a in (-140, -90, -40, 0, 40):
        ar = math.radians(a)
        d.line([(cx + math.cos(ar) * r * 1.02, cy + math.sin(ar) * r * 1.02 - r * .2),
                (cx + math.cos(ar) * r * 1.42, cy + math.sin(ar) * r * 1.42 - r * .2)],
               fill=(250, 214, 96), width=7)


def _ic_money(d, cx, cy, r, col):
    for k, off in enumerate((r * .22, 0.0, -r * .22)):
        d.rounded_rectangle([cx - r, cy + off - r * .40, cx + r, cy + off + r * .34],
                            10, fill=(120, 190, 128), outline=INK, width=5)
    f = font(int(r * 0.9))
    octext(d, int(cx), int(cy - r * .58), "$", f, (26, 78, 44), 0)


def _ic_pill(d, cx, cy, r, col):
    d.rounded_rectangle([cx - r, cy - r * .42, cx + r, cy + r * .42],
                        int(r * .42), fill=P['white'], outline=INK, width=6)
    d.rounded_rectangle([cx - r, cy - r * .42, cx, cy + r * .42],
                        int(r * .42), fill=(240, 92, 76), outline=INK, width=6)


def _ic_up(d, cx, cy, r, col):
    d.polygon([(cx, cy - r), (cx + r * .82, cy - r * .06), (cx + r * .34, cy - r * .06),
               (cx + r * .34, cy + r * .86), (cx - r * .34, cy + r * .86),
               (cx - r * .34, cy - r * .06), (cx - r * .82, cy - r * .06)],
              fill=(240, 92, 76), outline=INK)


def _ic_down(d, cx, cy, r, col):
    d.polygon([(cx, cy + r), (cx + r * .82, cy + r * .06), (cx + r * .34, cy + r * .06),
               (cx + r * .34, cy - r * .86), (cx - r * .34, cy - r * .86),
               (cx - r * .34, cy + r * .06), (cx - r * .82, cy + r * .06)],
              fill=(126, 200, 122), outline=INK)


def _ic_tick(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(126, 200, 122),
              outline=INK, width=6)
    d.line([(cx - r * .42, cy), (cx - r * .10, cy + r * .38), (cx + r * .46, cy - r * .34)],
           fill=P['white'], width=13, joint='curve')


def _ic_cross(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 92, 76),
              outline=INK, width=6)
    for a, b_ in (((-1, -1), (1, 1)), ((-1, 1), (1, -1))):
        d.line([(cx + a[0] * r * .44, cy + a[1] * r * .44),
                (cx + b_[0] * r * .44, cy + b_[1] * r * .44)],
               fill=P['white'], width=13)


def _ic_brainicon(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r * .82, cx + r, cy + r * .82], fill=(240, 168, 178),
              outline=INK, width=6)
    for row in range(3):
        yy = cy - r * .38 + row * r * .40
        xx = cx - r * .72
        while xx < cx + r * .52:
            d.arc([xx, yy - r * .18, xx + r * .40, yy + r * .18], 180, 360,
                  fill=INK, width=5)
            xx += r * .40
    d.line([(cx, cy - r * .78), (cx + r * .08, cy + r * .74)], fill=INK, width=5)


def _ic_eye(d, cx, cy, r, col):
    """An eye. Two arcs and an iris - the almond shape does all the work, so
    the lids are drawn as one closed path rather than as two lines."""
    pts = []
    for i in range(19):                       # upper lid, left to right
        f = i / 18.0
        pts.append((cx - r + 2 * r * f, cy - math.sin(f * math.pi) * r * 0.62))
    for i in range(19):                       # and the lower one, back again
        f = 1.0 - i / 18.0
        pts.append((cx - r + 2 * r * f, cy + math.sin(f * math.pi) * r * 0.62))
    d.polygon(pts, fill=P['white'], outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=6, joint='curve')
    d.ellipse([cx - r * .34, cy - r * .34, cx + r * .34, cy + r * .34],
              fill=col, outline=INK, width=5)
    d.ellipse([cx - r * .13, cy - r * .13, cx + r * .13, cy + r * .13], fill=INK)
    d.ellipse([cx - r * .04, cy - r * .22, cx + r * .12, cy - r * .06],
              fill=P['white'])


def _ic_hand(d, cx, cy, r, col):
    """A hand, palm out. Four fingers and a thumb off to one side - anything
    less and it reads as a glove or a leaf."""
    d.rounded_rectangle([cx - r * .62, cy - r * .10, cx + r * .62, cy + r * .78],
                        int(r * .28), fill=col, outline=INK, width=5)
    for k, h in enumerate((0.78, 0.96, 0.90, 0.70)):
        x = cx - r * .48 + k * r * .32
        d.rounded_rectangle([x - r * .13, cy - r * h, x + r * .13, cy + r * .12],
                            int(r * .13), fill=col, outline=INK, width=5)
    d.rounded_rectangle([cx - r * .96, cy + r * .10, cx - r * .52, cy + r * .40],
                        int(r * .14), fill=col, outline=INK, width=5)


def _ic_foot(d, cx, cy, r, col):
    """A shoe, in profile.

    Two goes at an anatomical footprint both read as a light bulb - a ball, a
    heel and five toes is a shape with no silhouette at icon size. A shoe has
    one, so that is what this is: flat sole, raised heel, a toe that points.
    """
    sole = [(cx - r * .82, cy + r * .30), (cx + r * .78, cy + r * .30),
            (cx + r * .86, cy + r * .54), (cx - r * .82, cy + r * .54)]
    upper = [(cx - r * .82, cy + r * .32), (cx - r * .76, cy - r * .46),
             (cx - r * .30, cy - r * .52), (cx + r * .10, cy - r * .10),
             (cx + r * .62, cy + r * .06), (cx + r * .80, cy + r * .32)]
    d.polygon(upper, fill=col)
    d.line(upper, fill=INK, width=6, joint='curve')
    d.polygon(sole, fill=_blend(col, INK, 0.45))
    d.line(sole + [sole[0]], fill=INK, width=5, joint='curve')
    # the heel block, so the profile has a back to it
    d.rectangle([cx - r * .82, cy + r * .30, cx - r * .52, cy + r * .78],
                fill=_blend(col, INK, 0.45), outline=INK, width=5)
    # laces
    for k in range(3):
        y = cy - r * .34 + k * r * .20
        d.line([(cx - r * .62, y), (cx - r * .22, y - r * .06)],
               fill=INK, width=4)


def _ic_door(d, cx, cy, r, col):
    """A doorway, open. The dark gap is the point - a closed door is a
    rectangle and says nothing."""
    d.rectangle([cx - r * .86, cy - r * .96, cx + r * .86, cy + r * .96],
                fill=_blend(col, P['white'], 0.55), outline=INK, width=7)
    d.rectangle([cx - r * .58, cy - r * .70, cx + r * .58, cy + r * .96],
                fill=(38, 34, 44), outline=INK, width=6)
    d.ellipse([cx + r * .30, cy + r * .06, cx + r * .46, cy + r * .22],
              fill=P['yellow'], outline=INK, width=3)


# ------------------------------------------------------------ medieval icons
# The pop-objects a medieval story reaches for. Every one of these is a
# SILHOUETTE first - a sword is a cross with a long arm, a crown is a row of
# points, a noose is a loop on a line. At the size these appear over somebody's
# shoulder that is all a viewer gets, and any of them that needs its detail to
# be recognised is the wrong drawing.

def _ic_sword(d, cx, cy, r, col):
    """Point down, which is how a sword is drawn on a grave and on a shield -
    point up reads as a raised weapon and reads as violence rather than as a
    knight, an oath or a war."""
    steel = _blend(P['white'], INK, 0.30)
    d.polygon([(cx - r * .16, cy - r * .74), (cx + r * .16, cy - r * .74),
               (cx + r * .13, cy + r * .58), (cx, cy + r * .96),
               (cx - r * .13, cy + r * .58)], fill=steel, outline=INK, width=6)
    d.line([(cx, cy - r * .70), (cx, cy + r * .60)], fill=_blend(steel, INK, .3),
           width=4)
    d.rectangle([cx - r * .66, cy - r * .86, cx + r * .66, cy - r * .68],
                fill=(176, 138, 62), outline=INK, width=6)      # the crossguard
    d.rectangle([cx - r * .10, cy - r * 1.06, cx + r * .10, cy - r * .84],
                fill=(176, 138, 62), outline=INK, width=5)      # the grip
    d.ellipse([cx - r * .18, cy - r * 1.24, cx + r * .18, cy - r * .96],
              fill=(210, 172, 76), outline=INK, width=5)        # the pommel


def _ic_shield(d, cx, cy, r, col):
    """A heater shield: flat top, straight sides, a point at the bottom. The
    device on it is a plain cross, which is legible at any size."""
    pts = [(cx - r * .84, cy - r * .82), (cx + r * .84, cy - r * .82),
           (cx + r * .80, cy + r * .12)]
    for k in range(1, 8):                       # the curve into the point
        t = k / 7.0
        pts.append((cx + r * .80 * (1 - t) ** 0.8, cy + r * (.12 + .90 * t)))
    for k in range(7, 0, -1):
        t = k / 7.0
        pts.append((cx - r * .80 * (1 - t) ** 0.8, cy + r * (.12 + .90 * t)))
    pts.append((cx - r * .80, cy + r * .12))
    d.polygon(pts, fill=col, outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=7, joint='curve')
    d.rectangle([cx - r * .14, cy - r * .74, cx + r * .14, cy + r * .60],
                fill=P['white'], outline=INK, width=4)
    d.rectangle([cx - r * .62, cy - r * .34, cx + r * .62, cy - r * .06],
                fill=P['white'], outline=INK, width=4)


def _ic_crown(d, cx, cy, r, col):
    gold, dk = (232, 190, 72), (168, 126, 40)
    pts = [(cx - r * .92, cy + r * .52), (cx - r * .92, cy - r * .30),
           (cx - r * .52, cy + r * .10), (cx - r * .18, cy - r * .62),
           (cx + r * .18, cy + r * .10), (cx + r * .52, cy - r * .62),
           (cx + r * .92, cy - r * .06), (cx + r * .92, cy + r * .52)]
    d.polygon(pts, fill=gold, outline=INK)
    d.line(pts + [pts[0]], fill=INK, width=7, joint='curve')
    d.rectangle([cx - r * .92, cy + r * .22, cx + r * .92, cy + r * .52],
                fill=dk, outline=INK, width=6)
    for f in (-0.52, 0.0, 0.52):                # jewels in the band
        d.ellipse([cx + r * f - r * .12, cy + r * .26,
                   cx + r * f + r * .12, cy + r * .48],
                  fill=(214, 74, 78), outline=INK, width=4)


def _ic_scroll(d, cx, cy, r, col):
    """A charter with a seal. The seal is what makes it a document with power
    behind it rather than a piece of paper."""
    d.rectangle([cx - r * .62, cy - r * .78, cx + r * .62, cy + r * .70],
                fill=P['paper'], outline=INK, width=6)
    for f in (-0.86, 0.86):                     # the rolled ends
        d.rounded_rectangle([cx - r * .74, cy + r * f - r * .16,
                             cx + r * .74, cy + r * f + r * .16],
                            int(r * .16), fill=_blend(P['paper'], INK, 0.16),
                            outline=INK, width=6)
    for k in range(4):
        y = cy - r * .48 + k * r * .30
        d.line([(cx - r * .42, y), (cx + r * (.40 if k < 3 else .04), y)],
               fill=_blend(P['paper'], INK, 0.55), width=5)
    d.ellipse([cx + r * .30, cy + r * .42, cx + r * .74, cy + r * .86],
              fill=(196, 62, 62), outline=INK, width=5)


def _ic_coin(d, cx, cy, r, col):
    gold, dk = (232, 190, 72), (168, 126, 40)
    for k, off in enumerate((r * .30, r * .10)):
        d.ellipse([cx - r * .82, cy + off - r * .70, cx + r * .82, cy + off + r * .18],
                  fill=dk, outline=INK, width=5)
    d.ellipse([cx - r * .82, cy - r * .84, cx + r * .82, cy + r * .04],
              fill=gold, outline=INK, width=6)
    d.ellipse([cx - r * .46, cy - r * .66, cx + r * .46, cy - r * .14],
              outline=dk, width=5)              # a head, as a ring
    d.line([(cx - r * .20, cy - r * .40), (cx + r * .20, cy - r * .40)],
           fill=dk, width=5)


def _ic_flame(d, cx, cy, r, col):
    """Fire as one object. The burning, the beacon, the forge, the stake."""
    for f, c in ((1.0, (214, 74, 60)), (0.70, (240, 150, 52)),
                 (0.40, (250, 214, 96))):
        d.polygon([(cx - r * .78 * f, cy + r * .84),
                   (cx - r * .60 * f, cy - r * .14 * f),
                   (cx - r * .12 * f, cy + r * .18 * f),
                   (cx + r * .06 * f, cy - r * .96 * f),
                   (cx + r * .58 * f, cy - r * .10 * f),
                   (cx + r * .78 * f, cy + r * .84)],
                  fill=c, outline=INK if f == 1.0 else None,
                  width=6 if f == 1.0 else 0)


def _ic_noose(d, cx, cy, r, col):
    """A rope, a loop and the coils above it. The coils are the detail that
    stops it reading as a balloon on a string."""
    rope = (226, 200, 148)
    d.line([(cx, cy - r * 1.0), (cx, cy - r * .30)], fill=rope, width=11)
    d.line([(cx, cy - r * 1.0), (cx, cy - r * .30)], fill=INK, width=13)
    d.line([(cx, cy - r * 1.0), (cx, cy - r * .30)], fill=rope, width=8)
    for k in range(4):                          # the hangman's coils
        y = cy - r * .30 + k * r * .13
        d.line([(cx - r * .16, y), (cx + r * .16, y)], fill=INK, width=9)
        d.line([(cx - r * .13, y), (cx + r * .13, y)], fill=rope, width=5)
    d.ellipse([cx - r * .46, cy + r * .18, cx + r * .46, cy + r * .98],
              outline=INK, width=13)
    d.ellipse([cx - r * .46, cy + r * .18, cx + r * .46, cy + r * .98],
              outline=rope, width=8)


def _ic_mask(d, cx, cy, r, col):
    """The plague doctor's beak. The single most recognisable object of the
    period, and the one everybody gets wrong by a couple of centuries - which
    is a fact worth putting on screen rather than avoiding."""
    leather = (128, 96, 74)
    # the hat: a tall crown and a wide flat brim, drawn first and sat ON TOP
    # of the head rather than overlapping the goggles, which was what turned
    # the first version into a black box with a wedge under it
    d.rectangle([cx - r * .46, cy - r * 1.24, cx + r * .46, cy - r * .84],
                fill=(38, 34, 44), outline=INK, width=6)
    d.rectangle([cx - r * .96, cy - r * .90, cx + r * .96, cy - r * .70],
                fill=(38, 34, 44), outline=INK, width=6)
    # the mask itself: a rounded head in pale leather
    d.ellipse([cx - r * .70, cy - r * .76, cx + r * .70, cy + r * .44],
              fill=leather, outline=INK, width=6)
    for sgn in (-1, 1):                         # the round glass eyes
        d.ellipse([cx + sgn * r * .34 - r * .24, cy - r * .48,
                   cx + sgn * r * .34 + r * .24, cy],
                  fill=(226, 234, 210), outline=INK, width=6)
        d.ellipse([cx + sgn * r * .34 - r * .09, cy - r * .32,
                   cx + sgn * r * .34 + r * .09, cy - r * .14], fill=INK)
    # the beak. Long, curved and coming FORWARD off the face - it is the whole
    # object, so it gets a third of the height to itself.
    d.polygon([(cx - r * .30, cy + r * .04), (cx + r * .30, cy + r * .04),
               (cx + r * .34, cy + r * .44), (cx + r * .10, cy + r * 1.10),
               (cx - r * .10, cy + r * 1.06), (cx - r * .30, cy + r * .46)],
              fill=_blend(leather, P['white'], 0.18), outline=INK, width=6)
    d.line([(cx, cy + r * .16), (cx + r * .02, cy + r * 1.02)],
           fill=_blend(leather, INK, 0.40), width=4)
    for sgn in (-1, 1):                         # the breathing holes
        d.ellipse([cx + sgn * r * .14 - r * .05, cy + r * .58,
                   cx + sgn * r * .14 + r * .05, cy + r * .70], fill=INK)


def _ic_rat(d, cx, cy, r, col):
    """In profile, facing left, with the tail curling out behind.

    Two earlier goes built the whole animal out of one path and got a lump.
    A rat is four separate simple shapes with a clear ORDER: tail, then a
    wedge of a snout, then the body dropped on top of the join, then the ear.
    Three things do all the reading - the pointed snout, the round ear, and a
    bare tail as long as the animal. The body underneath can be an egg.
    """
    body = _blend(P['white'], INK, 0.50)
    tail = (216, 172, 172)
    tp = [(cx + r * .44, cy + r * .30), (cx + r * .96, cy + r * .06),
          (cx + r * 1.14, cy + r * .56), (cx + r * .82, cy + r * .92)]
    d.line(tp, fill=INK, width=10, joint='curve')
    d.line(tp, fill=tail, width=6, joint='curve')
    for f in (-0.34, 0.22):                     # legs, short and under it
        d.line([(cx + r * f, cy + r * .46), (cx + r * (f - .08), cy + r * .84)],
               fill=INK, width=8)
        d.line([(cx + r * f, cy + r * .46), (cx + r * (f - .08), cy + r * .82)],
               fill=body, width=4)
    # the snout: a wedge running out to a point, drawn before the body so the
    # body covers where it joins the shoulder
    d.polygon([(cx - r * .18, cy - r * .12), (cx - r * 1.10, cy + r * .30),
               (cx - r * .16, cy + r * .60)], fill=body, outline=INK, width=6)
    d.ellipse([cx - r * .62, cy - r * .28, cx + r * .68, cy + r * .68],
              fill=body, outline=INK, width=6)
    d.ellipse([cx - r * .48, cy - r * .66, cx - r * .04, cy - r * .22],
              fill=body, outline=INK, width=6)                  # the ear
    d.ellipse([cx - r * .38, cy - r * .58, cx - r * .14, cy - r * .32],
              fill=(214, 168, 168))
    d.ellipse([cx - r * 1.14, cy + r * .20, cx - r * .96, cy + r * .38],
              fill=INK)                                         # the nose
    d.ellipse([cx - r * .56, cy + r * .06, cx - r * .40, cy + r * .22],
              fill=INK)                                         # the eye
    for k in (-1, 0, 1):                                        # whiskers
        d.line([(cx - r * 1.00, cy + r * .32),
                (cx - r * 1.42, cy + r * (.32 + k * .28))], fill=INK, width=3)


def _ic_cat(d, cx, cy, r, col):
    """A black cat, sitting, seen from the front.

    The familiar - the single accusation that turned an ordinary neighbour
    into a witch. Front-on rather than in profile because the EYES are what
    make it read, and a profile cat only gets to show one of them.
    """
    dark = (44, 40, 50)
    d.ellipse([cx - r * .70, cy - r * .18, cx + r * .70, cy + r * .98],
              fill=dark, outline=INK, width=6)                  # the body
    d.line([(cx + r * .58, cy + r * .86), (cx + r * .98, cy + r * .58),
            (cx + r * .86, cy + r * .12)], fill=INK, width=13, joint='curve')
    d.line([(cx + r * .58, cy + r * .86), (cx + r * .98, cy + r * .58),
            (cx + r * .86, cy + r * .12)], fill=dark, width=8, joint='curve')
    for sgn in (-1, 1):                                         # the ears
        d.polygon([(cx + sgn * r * .22, cy - r * .58),
                   (cx + sgn * r * .58, cy - r * 1.02),
                   (cx + sgn * r * .62, cy - r * .42)],
                  fill=dark, outline=INK, width=5)
    d.ellipse([cx - r * .62, cy - r * .74, cx + r * .62, cy + r * .10],
              fill=dark, outline=INK, width=6)                  # the head
    for sgn in (-1, 1):                                         # the eyes
        d.ellipse([cx + sgn * r * .26 - r * .17, cy - r * .48,
                   cx + sgn * r * .26 + r * .17, cy - r * .10],
                  fill=(238, 206, 74), outline=INK, width=4)
        d.ellipse([cx + sgn * r * .26 - r * .05, cy - r * .46,
                   cx + sgn * r * .26 + r * .05, cy - r * .12], fill=INK)
    d.polygon([(cx - r * .09, cy - r * .06), (cx + r * .09, cy - r * .06),
               (cx, cy + r * .04)], fill=(214, 168, 168))       # the nose
    for sgn in (-1, 1):
        for k in (-1, 1):
            d.line([(cx + sgn * r * .12, cy - r * .01),
                    (cx + sgn * r * .86, cy + r * (.02 + k * .16))],
                   fill=P['white'], width=3)


def _air(d, x, y, size, strength, seed, dx=1.0, dy=0.0, n=4, col=None):
    """Air leaving a nostril, travelling along (dx, dy).

    `strength` from 0 to 1 is the whole language of this pack: a side that is
    open gets streams that reach right across the frame, a side that is blocked
    gets a stub that dies almost at once. Drawing the blocked side as NOTHING
    was the obvious first idea and it is wrong - an empty space reads as 'not
    drawn yet', where a short wisp reads as trying and failing.

    (dx, dy) is a real direction and is normalised here. The first version
    applied the length to x only, so every downward stream came out as a tick
    two pixels long - which is a nasty bug to spot, because it looks exactly
    like a stream that is meant to be short.
    """
    if strength <= 0.02:
        return
    mag = math.hypot(dx, dy) or 1.0
    ux, uy = dx / mag, dy / mag
    px, py = -uy, ux                       # across the flow
    c = col or (150, 186, 210)
    rr = _rng(seed)
    for i in range(n):
        ln = size * (0.42 + 1.60 * strength) * (0.74 + 0.40 * rr.random())
        spread = (i - (n - 1) / 2.0) * size * 0.22
        pts = []
        for k in range(7):
            t2 = k / 6.0
            off = spread * (0.40 + 0.75 * t2) + math.sin(t2 * 3.0 + i) * size * 0.06 * t2
            pts.append((x + ux * ln * t2 + px * off,
                        y + uy * ln * t2 + py * off))
        stroke(d, pts, max(2.0, size * 0.060 * (0.55 + strength * 0.8)),
               f'{seed}a{i}', fill=c)


def _ic_nose(d, cx, cy, r, col):
    """A nose in profile, and the fourth attempt at one.

    The first three were drawn FRONT ON and every one read as a shard, an
    arrow or a leaf. That was never a drawing problem, it was the wrong view:
    face on, a nose is a bump with two holes under it and has no silhouette at
    all, and a shape with no silhouette cannot survive being small.

    Three things fixed it. Profile, so there IS a silhouette. Cropped at the
    top lip, because a whole profile put a mouth in that came out as zigzag
    teeth and fought the nose for attention. And a line weight that scales with
    the icon - the version before this one was drawn at a fixed eight pixels,
    which is a reasonable outline at full size and a solid black smear at
    thumbnail size.
    """
    # `col` is ignored for the skin on purpose. The pop system hands icons a
    # chart colour, and a nose in chart-yellow is a nose nobody recognises.
    skin = (238, 200, 168)
    lw = max(3.0, r * 0.085)
    x, y = cx - r * .12, cy
    front = [
        (x + r * .02, y - r * .92),             # the brow
        (x + r * .10, y - r * .70),
        (x - r * .02, y - r * .50),             # the dip at the bridge
        (x + r * .14, y - r * .26),             # onto the ramp
        (x + r * .40, y + r * .04),
        (x + r * .64, y + r * .30),             # the tip
        (x + r * .66, y + r * .46),
        (x + r * .48, y + r * .56),             # under the tip
        (x + r * .14, y + r * .54),             # the base, tucked back
        (x + r * .04, y + r * .74),             # the philtrum
        (x + r * .14, y + r * .90),             # and the top lip, then stop
    ]
    back = [(x - r * .62, y + r * .96), (x - r * .62, y - r * .96)]
    d.polygon(front + back, fill=skin)
    # only the FRONT edge is inked. Outlining the back as well closes it into a
    # blob and loses the one line that carries the whole icon.
    d.line(front, fill=INK, width=int(lw), joint='curve')
    # the nostril: a comma, well inside the meat of the nose. Touching the
    # outline it merged into it, and a round hole would read as a bullet wound.
    d.polygon([(x + r * .22, y + r * .26), (x + r * .44, y + r * .30),
               (x + r * .40, y + r * .42), (x + r * .18, y + r * .38)],
              fill=INK)


def _ic_airflow(d, cx, cy, r, col):
    """The nose, with air coming out of one side and not the other.

    The whole video in one object. It is deliberately lopsided: a symmetrical
    version would be a picture of breathing, and the thing being explained is
    that breathing is NOT symmetrical.
    """
    _ic_nose(d, cx - r * .30, cy, r * .82, None)
    x = cx + r * .30
    _air(d, x, cy + r * .14, r * .82, 1.0, 'icfa', dx=1.0, dy=0.10, n=4)
    _air(d, x, cy + r * .56, r * .82, 0.12, 'icfb', dx=1.0, dy=0.18, n=2,
         col=(196, 190, 186))


def _ic_book(d, cx, cy, r, col):
    """A closed book with clasps. The bible, the ledger, the law - in this
    period all three are the same object and it is always the same shape."""
    d.rectangle([cx - r * .74, cy - r * .82, cx + r * .74, cy + r * .82],
                fill=(150, 54, 52), outline=INK, width=6)
    d.rectangle([cx - r * .74, cy - r * .82, cx - r * .48, cy + r * .82],
                fill=(112, 38, 40), outline=INK, width=5)       # the spine
    d.rectangle([cx + r * .58, cy - r * .74, cx + r * .78, cy + r * .74],
                fill=P['paper'], outline=INK, width=4)          # the pages
    for f in (-0.40, 0.40):
        d.rectangle([cx + r * .44, cy + r * f - r * .10,
                     cx + r * .90, cy + r * f + r * .10],
                    fill=(210, 172, 76), outline=INK, width=4)  # the clasps
    d.rectangle([cx - r * .10, cy - r * .48, cx + r * .10, cy + r * .18],
                fill=(210, 172, 76), outline=INK, width=4)
    d.rectangle([cx - r * .30, cy - r * .30, cx + r * .30, cy - r * .10],
                fill=(210, 172, 76), outline=INK, width=4)


def _ic_key(d, cx, cy, r, col):
    iron = _blend(P['white'], INK, 0.58)
    d.ellipse([cx - r * .84, cy - r * .50, cx - r * .10, cy + r * .24],
              fill=None, outline=INK, width=14)
    d.ellipse([cx - r * .84, cy - r * .50, cx - r * .10, cy + r * .24],
              fill=None, outline=iron, width=9)
    d.line([(cx - r * .22, cy - r * .12), (cx + r * .88, cy - r * .12)],
           fill=INK, width=15)
    d.line([(cx - r * .22, cy - r * .12), (cx + r * .88, cy - r * .12)],
           fill=iron, width=10)
    for f in (0.46, 0.70):                      # the wards
        d.line([(cx + r * f, cy - r * .10), (cx + r * f, cy + r * .46)],
               fill=INK, width=13)
        d.line([(cx + r * f, cy - r * .10), (cx + r * f, cy + r * .42)],
               fill=iron, width=8)


def _ic_axe(d, cx, cy, r, col):
    """A battle axe: a fan of steel on a long haft.

    Five goes at this, and every failure was the same shape - a broadly even
    slab that read as a flag on a pole. What finally works is a FAN: the head
    comes to a near-point where it meets the haft and opens out to a cutting
    edge more than twice as tall. The apex is the whole icon. Anything with
    two long parallel edges is a board, however the outer edge is curved.
    """
    steel = _blend(P['white'], INK, 0.28)
    d.line([(cx - r * .34, cy - r * .96), (cx - r * .10, cy + r * 1.06)],
           fill=INK, width=19)
    d.line([(cx - r * .34, cy - r * .96), (cx - r * .10, cy + r * 1.06)],
           fill=(150, 104, 58), width=13)
    apex = (cx - r * .20, cy - r * .30)
    horn_t = (cx + r * .46, cy - r * 1.02)
    horn_b = (cx + r * .54, cy + r * .44)
    pts = [apex, horn_t]
    for k in range(1, 8):                        # the cutting edge, bowed out
        t = k / 8.0
        ex = horn_t[0] + (horn_b[0] - horn_t[0]) * t
        ey = horn_t[1] + (horn_b[1] - horn_t[1]) * t
        pts.append((ex + r * .34 * math.sin(t * math.pi), ey))
    pts.append(horn_b)
    d.polygon(pts, fill=steel, outline=INK, width=6)
    d.line(pts[1:], fill=P['white'], width=8, joint='curve')
    d.rectangle([cx - r * .40, cy - r * .46, cx - r * .02, cy - r * .12],
                fill=_blend(steel, INK, 0.22), outline=INK, width=5)


def _ic_chalice(d, cx, cy, r, col):
    gold, dk = (232, 190, 72), (168, 126, 40)
    d.polygon([(cx - r * .58, cy - r * .70), (cx + r * .58, cy - r * .70),
               (cx + r * .28, cy + r * .12), (cx - r * .28, cy + r * .12)],
              fill=gold, outline=INK, width=6)
    d.ellipse([cx - r * .58, cy - r * .84, cx + r * .58, cy - r * .56],
              fill=(150, 40, 54), outline=INK, width=5)         # the wine
    d.rectangle([cx - r * .11, cy + r * .06, cx + r * .11, cy + r * .54],
                fill=dk, outline=INK, width=5)
    d.ellipse([cx - r * .16, cy + r * .20, cx + r * .16, cy + r * .40],
              fill=gold, outline=INK, width=4)
    d.polygon([(cx - r * .56, cy + r * .88), (cx + r * .56, cy + r * .88),
               (cx + r * .30, cy + r * .48), (cx - r * .30, cy + r * .48)],
              fill=gold, outline=INK, width=6)


def _ic_hourglass(d, cx, cy, r, col):
    wood = (150, 104, 58)
    for f in (-0.94, 0.94):
        d.rectangle([cx - r * .78, cy + r * f - r * .12,
                     cx + r * .78, cy + r * f + r * .12],
                    fill=wood, outline=INK, width=6)
    d.polygon([(cx - r * .58, cy - r * .82), (cx + r * .58, cy - r * .82),
               (cx + r * .06, cy), (cx + r * .58, cy + r * .82),
               (cx - r * .58, cy + r * .82), (cx - r * .06, cy)],
              fill=(226, 234, 238), outline=INK, width=6)
    d.polygon([(cx - r * .44, cy - r * .70), (cx + r * .44, cy - r * .70),
               (cx + r * .04, cy - r * .12), (cx - r * .04, cy - r * .12)],
              fill=(226, 190, 118))             # the sand still to fall
    d.polygon([(cx - r * .40, cy + r * .74), (cx + r * .40, cy + r * .74),
               (cx + r * .16, cy + r * .40), (cx - r * .16, cy + r * .40)],
              fill=(226, 190, 118))
    d.line([(cx, cy - r * .06), (cx, cy + r * .44)], fill=(226, 190, 118),
           width=4)


def _ic_quill(d, cx, cy, r, col):
    """A feather and an inkpot. Writing something down - a charter, a
    confession, a name on a list."""
    # A feather needs BARBS on both sides of the shaft. One long thin wedge is
    # a knife, which is what the first attempt looked like.
    tipx, tipy = cx + r * .84, cy - r * 1.00
    nibx, niby = cx - r * .44, cy + r * .64
    for sgn in (-1, 1):
        pts = [(tipx, tipy)]
        for k in range(1, 7):
            t = k / 6.0
            bx = tipx + (nibx - tipx) * t
            by = tipy + (niby - tipy) * t
            wdt = r * .40 * math.sin(t * math.pi) ** 0.7
            pts.append((bx + sgn * wdt * 0.55, by + sgn * wdt * 0.72))
        pts.append((nibx, niby))
        d.polygon(pts, fill=P['white'], outline=INK, width=5)
    d.line([(tipx, tipy), (nibx, niby)], fill=INK, width=5)
    for k in range(1, 6):                       # the vanes
        t = k / 6.0
        bx = tipx + (nibx - tipx) * t
        by = tipy + (niby - tipy) * t
        wdt = r * .34 * math.sin(t * math.pi) ** 0.7
        d.line([(bx - wdt * .55, by - wdt * .72), (bx + wdt * .55, by + wdt * .72)],
               fill=_blend(P['white'], INK, 0.30), width=3)
    d.polygon([(nibx + r * .10, niby - r * .10), (nibx - r * .18, niby + r * .18),
               (nibx + r * .02, niby + r * .02)], fill=INK)
    d.polygon([(cx - r * .86, cy + r * .96), (cx - r * .18, cy + r * .96),
               (cx - r * .26, cy + r * .34), (cx - r * .78, cy + r * .34)],
              fill=(42, 46, 74), outline=INK, width=6)          # the inkpot
    d.ellipse([cx - r * .82, cy + r * .24, cx - r * .22, cy + r * .46],
              fill=(28, 30, 52), outline=INK, width=5)


def _ic_bread(d, cx, cy, r, col):
    """A loaf. Bread is the whole economy of the period - what a wage buys,
    what a bad harvest takes away, what a famine is measured in."""
    crust = (198, 148, 82)
    d.rounded_rectangle([cx - r * .92, cy - r * .52, cx + r * .92, cy + r * .62],
                        int(r * .44), fill=crust, outline=INK, width=6)
    for f in (-0.46, 0.0, 0.46):                # the slashes across the top
        d.line([(cx + r * f - r * .16, cy - r * .34),
                (cx + r * f + r * .10, cy - r * .04)],
               fill=_blend(crust, INK, 0.34), width=8)
    d.line([(cx - r * .82, cy + r * .34), (cx + r * .82, cy + r * .34)],
           fill=_blend(crust, INK, 0.22), width=5)


# ----------------------------------------------------------------- gym icons
# What a training video points at. Two of these do most of the work: `bicep`,
# because it is the thing the whole subject is about, and `scale`, because it
# is the number people actually care about and the one the video is usually
# arguing with.

def _ic_dumbbell(d, cx, cy, r, col):
    steel = _blend(P['white'], INK, 0.30)
    d.rounded_rectangle([cx - r * .34, cy - r * .16, cx + r * .34, cy + r * .16],
                        int(r * .10), fill=steel, outline=INK, width=6)
    for sg in (-1, 1):
        d.rounded_rectangle([cx + sg * r * .60 - r * .20, cy - r * .58,
                             cx + sg * r * .60 + r * .20, cy + r * .58],
                            int(r * .14), fill=(52, 50, 60), outline=INK,
                            width=6)
        d.rounded_rectangle([cx + sg * r * .90 - r * .14, cy - r * .40,
                             cx + sg * r * .90 + r * .14, cy + r * .40],
                            int(r * .12), fill=(52, 50, 60), outline=INK,
                            width=6)


def _ic_barbell(d, cx, cy, r, col):
    steel = _blend(P['white'], INK, 0.30)
    d.rounded_rectangle([cx - r * 1.02, cy - r * .09, cx + r * 1.02, cy + r * .09],
                        int(r * .08), fill=steel, outline=INK, width=6)
    for sg in (-1, 1):
        for k, f in enumerate((0.56, 0.76)):
            hh = r * (.70 - k * .20)
            d.rounded_rectangle([cx + sg * r * f - r * .13, cy - hh,
                                 cx + sg * r * f + r * .13, cy + hh],
                                int(r * .10), fill=(52, 50, 60), outline=INK,
                                width=6)


def _ic_plate(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(52, 50, 60),
              outline=INK, width=7)
    d.ellipse([cx - r * .30, cy - r * .30, cx + r * .30, cy + r * .30],
              fill=_blend(P['white'], INK, 0.32), outline=INK, width=6)
    f = font(int(r * 0.52))
    octext(d, int(cx), int(cy - r * .74), "20", f, P['white'], 0)


def _ic_bicep(d, cx, cy, r, col):
    """A flexed arm, drawn as ONE outline.

    The first attempt built it out of three fat lines and a blob and came out
    as abstract shapes: at icon size a limb assembled from parts reads as
    parts. This is a single silhouette - upper arm across the bottom, forearm
    up the right, fist on top - with the BULGE cut into the top edge of the
    upper arm. That bulge is the entire icon; everything else is the frame it
    hangs on.
    """
    skin = (232, 194, 160)
    pts = [(cx - r * .96, cy + r * .70)]                  # bottom left
    pts += [(cx + r * .34, cy + r * .78), (cx + r * .58, cy + r * .60)]
    pts += [(cx + r * .62, cy - r * .18)]                 # up the forearm
    for k in range(7):                                    # round the fist
        a = math.radians(-10 + k * 30)
        pts.append((cx + r * .30 + math.cos(a) * r * .34,
                    cy - r * .40 - math.sin(a) * r * .38))
    pts += [(cx + r * .04, cy - r * .28)]                 # down the inner side
    for k in range(7):                                    # over the bicep
        t = k / 6.0
        pts.append((cx + r * (.10 - 1.02 * t),
                    cy + r * (.14 - .58 * math.sin(t * math.pi) ** 0.85)))
    pts.append((cx - r * .96, cy + r * .18))
    d.polygon(pts, fill=skin)
    d.line(pts + [pts[0]], fill=INK, width=7, joint='curve')
    # the crease under the bicep, which is what stops the bulge reading as fat
    d.arc([cx - r * .56, cy - r * .18, cx + r * .12, cy + r * .44],
          200, 345, fill=INK, width=6)
    # the sleeve, so the arm belongs to somebody
    d.polygon([(cx - r * .98, cy + r * .16), (cx - r * .62, cy + r * .08),
               (cx - r * .58, cy + r * .76), (cx - r * .96, cy + r * .72)],
              fill=col or (86, 142, 196), outline=INK, width=6)


def _ic_shaker(d, cx, cy, r, col):
    """A protein shaker: a tub with a lid and a spout."""
    body = col or (86, 142, 196)
    d.polygon([(cx - r * .52, cy - r * .50), (cx + r * .52, cy - r * .50),
               (cx + r * .44, cy + r * .90), (cx - r * .44, cy + r * .90)],
              fill=body, outline=INK, width=6)
    d.rectangle([cx - r * .58, cy - r * .78, cx + r * .58, cy - r * .46],
                fill=_blend(body, INK, 0.32), outline=INK, width=6)
    d.rectangle([cx + r * .10, cy - r * 1.02, cx + r * .40, cy - r * .74],
                fill=_blend(body, INK, 0.32), outline=INK, width=5)
    for k in range(3):                      # the measuring marks
        y = cy - r * .10 + k * r * .26
        d.line([(cx + r * .16, y), (cx + r * .38, y)], fill=P['white'], width=5)


def _ic_scale(d, cx, cy, r, col):
    """Bathroom scales, seen from above with the dial reading. The dial is the
    icon - a plain square is a floor tile."""
    d.rounded_rectangle([cx - r, cy - r * .70, cx + r, cy + r * .70],
                        int(r * .16), fill=_blend(P['white'], INK, 0.10),
                        outline=INK, width=7)
    d.ellipse([cx - r * .52, cy - r * .48, cx + r * .52, cy + r * .56],
              fill=P['white'], outline=INK, width=6)
    for k in range(9):                      # the ticks round the dial
        a = math.radians(150 + k * 30)
        d.line([(cx + math.cos(a) * r * .42, cy + r * .04 + math.sin(a) * r * .42),
                (cx + math.cos(a) * r * .32, cy + r * .04 + math.sin(a) * r * .32)],
               fill=INK, width=4)
    a = math.radians(226)
    d.line([(cx, cy + r * .04),
            (cx + math.cos(a) * r * .38, cy + r * .04 + math.sin(a) * r * .38)],
           fill=(214, 68, 64), width=7)


def _ic_stopwatch(d, cx, cy, r, col):
    steel = _blend(P['white'], INK, 0.34)
    d.rectangle([cx - r * .13, cy - r * 1.04, cx + r * .13, cy - r * .80],
                fill=steel, outline=INK, width=5)
    d.ellipse([cx - r * .82, cy - r * .82, cx + r * .82, cy + r * .82],
              fill=steel, outline=INK, width=7)
    d.ellipse([cx - r * .66, cy - r * .66, cx + r * .66, cy + r * .66],
              fill=P['white'], outline=INK, width=5)
    for k in range(12):
        a = math.radians(k * 30)
        d.line([(cx + math.cos(a) * r * .56, cy + math.sin(a) * r * .56),
                (cx + math.cos(a) * r * .44, cy + math.sin(a) * r * .44)],
               fill=INK, width=4)
    d.line([(cx, cy), (cx + r * .34, cy - r * .34)], fill=INK, width=7)
    d.line([(cx, cy), (cx + r * .12, cy + r * .52)], fill=(214, 68, 64),
           width=5)


def _ic_tape(d, cx, cy, r, col):
    """A tape measure: a STRIP with graduations, not a loop.

    Drawn as a ring first, it read as a magnifying glass every time. What says
    'tape measure' is a straight length of tape with marks along one edge and
    a metal hook on the end - which is also the thing somebody actually holds
    against themselves.
    """
    body = col or (238, 200, 92)
    ang = math.radians(-16)
    ca, sa = math.cos(ang), math.sin(ang)

    def P_(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)

    quad = [P_(-r * 1.02, -r * .26), P_(r * .84, -r * .26),
            P_(r * .84, r * .26), P_(-r * 1.02, r * .26)]
    d.polygon(quad, fill=body)
    d.line(quad + [quad[0]], fill=INK, width=7, joint='curve')
    for k in range(9):                       # the graduations
        u = -r * .90 + k * r * .21
        long_ = (k % 2 == 0)
        d.line([P_(u, r * .26), P_(u, r * (.26 - (.30 if long_ else .18)))],
               fill=INK, width=4)
    f = font(int(r * 0.34))
    lbl = "32"
    b = d.textbbox((0, 0), lbl, font=f)
    tx, ty = P_(-r * .30, -r * .02)
    d.text((tx - (b[2] - b[0]) / 2, ty - (b[3] - b[1]) / 2 - b[1]), lbl,
           font=f, fill=INK)
    # the hook on the end
    hook = [P_(r * .84, -r * .30), P_(r * 1.08, -r * .30),
            P_(r * 1.08, r * .30), P_(r * .84, r * .30)]
    d.polygon(hook, fill=_blend(P['white'], INK, 0.30), outline=INK, width=6)
    d.line([P_(r * 1.08, -r * .30), P_(r * 1.08, -r * .62)], fill=INK, width=8)


def _ic_egg(d, cx, cy, r, col):
    """An egg: narrow at the top, wide low down. A symmetrical oval is a
    pebble, and the seven-sided version this replaced was a crystal."""
    pts = []
    for k in range(31):
        t = k / 30.0
        a = t * 2 * math.pi - math.pi / 2          # start at the pointed end
        wide = 0.56 + 0.20 * (1 - math.cos(a)) / 2.0
        pts.append((cx + math.sin(a) * r * wide,
                    cy - math.cos(a) * r * 0.94))
    d.polygon(pts, fill=(250, 246, 232))
    d.line(pts + [pts[0]], fill=INK, width=7, joint='curve')
    d.ellipse([cx - r * .32, cy - r * .52, cx - r * .04, cy - r * .18],
              fill=(255, 253, 246))


def _ic_steak(d, cx, cy, r, col):
    meat = (168, 62, 62)
    pts = [(cx - r * .92, cy - r * .18), (cx - r * .52, cy - r * .74),
           (cx + r * .28, cy - r * .82), (cx + r * .90, cy - r * .30),
           (cx + r * .78, cy + r * .52), (cx + r * .04, cy + r * .86),
           (cx - r * .68, cy + r * .58)]
    d.polygon(pts, fill=meat)
    d.line(pts + [pts[0]], fill=INK, width=7, joint='curve')
    d.polygon([(cx + r * .28, cy - r * .82), (cx + r * .90, cy - r * .30),
               (cx + r * .78, cy + r * .52), (cx + r * .56, cy + r * .16),
               (cx + r * .50, cy - r * .48)],
              fill=(240, 232, 216), outline=INK, width=5)    # the fat
    for k in range(3):                      # the grill marks
        d.line([(cx - r * (.52 - k * .22), cy + r * .34),
                (cx - r * (.16 - k * .22), cy - r * .40)],
               fill=_blend(meat, INK, 0.45), width=6)


def _ic_syringe(d, cx, cy, r, col):
    """What half the comments are going to be about anyway."""
    steel = _blend(P['white'], INK, 0.24)
    d.line([(cx - r * .86, cy + r * .86), (cx + r * .86, cy - r * .86)],
           fill=INK, width=int(r * .40))
    d.line([(cx - r * .70, cy + r * .70), (cx + r * .40, cy - r * .40)],
           fill=steel, width=int(r * .26))
    d.line([(cx - r * .66, cy + r * .66), (cx + r * .10, cy - r * .10)],
           fill=(214, 226, 236), width=int(r * .18))
    d.line([(cx - r * .96, cy + r * .96), (cx - r * .60, cy + r * .60)],
           fill=INK, width=6)
    for k in range(2):                      # the finger flange
        a = -1 if k == 0 else 1
        d.line([(cx + r * (.30 + a * .18), cy - r * (.66 - a * .18)),
                (cx + r * (.66 + a * .18), cy - r * (.30 - a * .18))],
               fill=INK, width=8)


def _ic_whistle(d, cx, cy, r, col):
    body = col or (196, 84, 60)
    d.rounded_rectangle([cx - r * .84, cy - r * .34, cx + r * .30, cy + r * .46],
                        int(r * .26), fill=body, outline=INK, width=7)
    d.polygon([(cx + r * .20, cy - r * .22), (cx + r * .92, cy - r * .06),
               (cx + r * .92, cy + r * .22), (cx + r * .20, cy + r * .36)],
              fill=body, outline=INK, width=6)
    d.ellipse([cx - r * .52, cy - r * .18, cx - r * .18, cy + r * .16],
              fill=_blend(body, INK, 0.45), outline=INK, width=4)
    d.arc([cx - r * .74, cy - r * .96, cx - r * .10, cy - r * .28],
          200, 20, fill=INK, width=6)


# ---- the internet --------------------------------------------------------
# Half of these are counters and buttons rather than objects, which is what a
# video about being online is made of. They follow the same rule as everything
# else here: one silhouette each, readable at the size of a thumbnail, and no
# real company's mark anywhere in them.

def _ic_phoneicon(d, cx, cy, r, col):
    w, h = r * 0.56, r * 0.98
    d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], r * 0.20,
                        fill=(40, 38, 46), outline=INK, width=6)
    d.rounded_rectangle([cx - w * 0.78, cy - h * 0.80, cx + w * 0.78, cy + h * 0.72],
                        r * 0.10, fill=(196, 220, 236))
    d.rounded_rectangle([cx - w * 0.26, cy - h * 0.94, cx + w * 0.26, cy - h * 0.84],
                        r * 0.05, fill=(40, 38, 46))


def _ic_like(d, cx, cy, r, col):
    pts = []
    for i in range(30):
        th = 2 * math.pi * i / 30
        px = 16 * math.sin(th) ** 3
        py = -(13 * math.cos(th) - 5 * math.cos(2 * th)
               - 2 * math.cos(3 * th) - math.cos(4 * th))
        pts.append((cx + px * r / 15.0, cy + py * r / 14.0))
    d.polygon(pts, fill=(228, 82, 96))
    d.line(pts + [pts[0]], fill=INK, width=6, joint='curve')


def _ic_commenticon(d, cx, cy, r, col):
    """A speech bubble with a TAIL. Without the tail it is a rounded box."""
    d.rounded_rectangle([cx - r * 0.94, cy - r * 0.78, cx + r * 0.94, cy + r * 0.40],
                        r * 0.28, fill=(244, 244, 240), outline=INK, width=6)
    d.polygon([(cx - r * 0.44, cy + r * 0.30), (cx - r * 0.06, cy + r * 0.30),
               (cx - r * 0.52, cy + r * 0.96)], fill=(244, 244, 240))
    d.line([(cx - r * 0.44, cy + r * 0.34), (cx - r * 0.52, cy + r * 0.96),
            (cx - r * 0.06, cy + r * 0.32)], fill=INK, width=6, joint='curve')
    for k in range(3):
        d.ellipse([cx - r * 0.52 + k * r * 0.46, cy - r * 0.30,
                   cx - r * 0.34 + k * r * 0.46, cy - r * 0.10], fill=(120, 122, 132))


def _ic_share(d, cx, cy, r, col):
    """An arrow LEAVING. It points up and out of its own corner, which is the
    only thing that separates sending something on from just an arrow."""
    # a shallow curve that LEAVES the frame, with a fat solid head on it. A
    # straight line with a hollow head is just an arrow, and an arrow already
    # means up or down in this set.
    d.line([(cx - r * 0.92, cy + r * 0.80), (cx - r * 0.30, cy + r * 0.10),
            (cx + r * 0.30, cy - r * 0.22)], fill=(96, 170, 216), width=15,
           joint='curve')
    d.polygon([(cx + r * 0.98, cy - r * 0.40), (cx + r * 0.18, cy - r * 0.62),
               (cx + r * 0.40, cy + r * 0.18)], fill=(96, 170, 216),
              outline=INK, width=6)


def _ic_views(d, cx, cy, r, col):
    """An eye with a bar under it. The bar is what turns seeing into a count -
    the plain `eye` icon already exists and means looking."""
    d.polygon([(cx - r * 0.98, cy - r * 0.10)] +
              [(cx - r * 0.98 + r * 1.96 * (i / 12.0),
                cy - r * 0.10 - math.sin(math.pi * i / 12.0) * r * 0.52)
               for i in range(13)] +
              [(cx - r * 0.98 + r * 1.96 * (1 - i / 12.0),
                cy - r * 0.10 + math.sin(math.pi * i / 12.0) * r * 0.46)
               for i in range(13)],
              fill=(246, 246, 242), outline=INK, width=6)
    d.ellipse([cx - r * 0.30, cy - r * 0.40, cx + r * 0.30, cy + r * 0.20],
              fill=(60, 90, 120), outline=INK, width=5)
    for k, wf in enumerate((0.86, 0.58, 0.30)):
        d.rounded_rectangle([cx - r * wf, cy + r * (0.46 + k * 0.22),
                             cx + r * wf, cy + r * (0.60 + k * 0.22)],
                            r * 0.06, fill=(120, 170, 210))


def _ic_follower(d, cx, cy, r, col):
    d.ellipse([cx - r * 0.62, cy - r * 0.86, cx - r * 0.02, cy - r * 0.26],
              fill=(238, 200, 168), outline=INK, width=6)
    d.polygon([(cx - r * 0.92, cy + r * 0.86), (cx - r * 0.86, cy + r * 0.06),
               (cx - r * 0.32, cy - r * 0.22), (cx + r * 0.24, cy + r * 0.06),
               (cx + r * 0.28, cy + r * 0.86)],
              fill=(122, 170, 200), outline=INK, width=6)
    for a, b in (((0.58, 0.62), (0.58, -0.14)), ((0.20, 0.24), (0.96, 0.24))):
        d.line([(cx + r * a[0], cy + r * a[1] - r * 0.48),
                (cx + r * b[0], cy + r * b[1] - r * 0.48)],
               fill=(96, 190, 128), width=13)


def _ic_wifi(d, cx, cy, r, col):
    for k, f in enumerate((1.00, 0.68, 0.36)):
        box = [cx - r * f, cy - r * f + r * 0.36, cx + r * f, cy + r * f + r * 0.36]
        d.arc(box, 210, 330, fill=(90, 150, 200), width=max(5, int(r * 0.20)))
    d.ellipse([cx - r * 0.16, cy + r * 0.44, cx + r * 0.16, cy + r * 0.76],
              fill=(90, 150, 200), outline=INK, width=4)


def _ic_battery(d, cx, cy, r, col):
    w, h = r * 0.94, r * 0.52
    d.rounded_rectangle([cx - w, cy - h, cx + w, cy + h], r * 0.12,
                        fill=(246, 246, 242), outline=INK, width=6)
    d.rounded_rectangle([cx + w, cy - h * 0.42, cx + w + r * 0.16, cy + h * 0.42],
                        r * 0.05, fill=INK)
    # nearly empty, because it always is
    d.rounded_rectangle([cx - w * 0.86, cy - h * 0.64, cx - w * 0.46, cy + h * 0.64],
                        r * 0.06, fill=(226, 88, 76))


def _ic_bell(d, cx, cy, r, col):
    d.polygon([(cx - r * 0.78, cy + r * 0.42), (cx - r * 0.56, cy - r * 0.20),
               (cx - r * 0.30, cy - r * 0.72), (cx + r * 0.30, cy - r * 0.72),
               (cx + r * 0.56, cy - r * 0.20), (cx + r * 0.78, cy + r * 0.42)],
              fill=(250, 208, 96), outline=INK, width=6)
    d.rounded_rectangle([cx - r * 0.92, cy + r * 0.36, cx + r * 0.92, cy + r * 0.56],
                        r * 0.08, fill=(250, 208, 96), outline=INK, width=5)
    d.ellipse([cx - r * 0.20, cy + r * 0.56, cx + r * 0.20, cy + r * 0.92],
              fill=(250, 208, 96), outline=INK, width=5)
    d.ellipse([cx - r * 0.16, cy - r * 0.94, cx + r * 0.16, cy - r * 0.66],
              fill=(250, 208, 96), outline=INK, width=5)


def _ic_play(d, cx, cy, r, col):
    # Charcoal, not red. A red rounded rectangle with a white triangle in it
    # is somebody's logo, and nothing in this pack borrows one.
    d.rounded_rectangle([cx - r * 0.98, cy - r * 0.72, cx + r * 0.98, cy + r * 0.72],
                        r * 0.26, fill=(46, 44, 54), outline=INK, width=6)
    d.polygon([(cx - r * 0.22, cy - r * 0.36), (cx + r * 0.34, cy),
               (cx - r * 0.22, cy + r * 0.36)], fill=(250, 250, 246),
              outline=INK, width=4)


def _ic_pin(d, cx, cy, r, col):
    d.polygon([(cx, cy + r * 0.98), (cx - r * 0.62, cy - r * 0.10),
               (cx + r * 0.62, cy - r * 0.10)], fill=(226, 88, 76))
    d.ellipse([cx - r * 0.62, cy - r * 0.86, cx + r * 0.62, cy + r * 0.24],
              fill=(226, 88, 76), outline=INK, width=6)
    d.line([(cx - r * 0.54, cy + r * 0.10), (cx, cy + r * 0.98),
            (cx + r * 0.54, cy + r * 0.10)], fill=INK, width=6, joint='curve')
    d.ellipse([cx - r * 0.24, cy - r * 0.54, cx + r * 0.24, cy - r * 0.06],
              fill=(250, 250, 246), outline=INK, width=5)


def _ic_parcel(d, cx, cy, r, col):
    d.rounded_rectangle([cx - r * 0.88, cy - r * 0.62, cx + r * 0.88, cy + r * 0.80],
                        r * 0.08, fill=(198, 158, 110), outline=INK, width=6)
    d.line([(cx, cy - r * 0.62), (cx, cy + r * 0.80)], fill=(150, 116, 78), width=11)
    d.rounded_rectangle([cx - r * 0.52, cy - r * 0.34, cx + r * 0.06, cy + r * 0.10],
                        r * 0.04, fill=(246, 246, 240), outline=INK, width=4)


def _ic_car(d, cx, cy, r, col):
    d.polygon([(cx - r * 0.62, cy - r * 0.16), (cx - r * 0.34, cy - r * 0.68),
               (cx + r * 0.28, cy - r * 0.68), (cx + r * 0.60, cy - r * 0.16)],
              fill=(150, 196, 220), outline=INK, width=5)
    d.rounded_rectangle([cx - r * 0.98, cy - r * 0.20, cx + r * 0.98, cy + r * 0.36],
                        r * 0.16, fill=(90, 150, 200), outline=INK, width=6)
    for e in (-0.52, 0.52):
        d.ellipse([cx + r * e - r * 0.26, cy + r * 0.20,
                   cx + r * e + r * 0.26, cy + r * 0.72],
                  fill=(48, 46, 54), outline=INK, width=5)

def _ic_dna(d, cx, cy, r, col):
    """A ladder with a twist in it. The one picture genetics always gets.

    Two sine rails and rungs between them - not a helix drawn in
    perspective, which at icon size is a scribble. The rungs alternate
    colour because the whole point of it in this story is that some of the
    rungs came from somebody else.
    """
    n = 11
    lw = max(3, r * 0.13)
    a = [(cx + math.sin(i / (n - 1.0) * 2.2 * math.pi) * r * 0.52,
          cy - r + i / (n - 1.0) * 2.0 * r) for i in range(n)]
    b = [(cx - math.sin(i / (n - 1.0) * 2.2 * math.pi) * r * 0.52,
          cy - r + i / (n - 1.0) * 2.0 * r) for i in range(n)]
    for i in range(n):
        d.line([a[i], b[i]], width=int(max(2, lw * 0.7)),
               fill=(P['blue'] if i % 3 else P['red']))
    d.line(a, fill=INK, width=int(lw), joint='curve')
    d.line(b, fill=INK, width=int(lw), joint='curve')


def _ic_family(d, cx, cy, r, col):
    """A branching line that ends in circles, some of them filled.

    Lineages, not a ladder of progress - so the branches are uneven, they
    do not all reach the bottom, and only one of the endpoints is the
    colour that means "still here".
    """
    lw = max(3, r * 0.12)
    top = (cx, cy + r * 0.86)
    mid = [(cx - r * 0.46, cy + r * 0.10), (cx + r * 0.42, cy + r * 0.06)]
    for m in mid:
        d.line([top, m], fill=INK, width=int(lw), joint='curve')
    ends = [(cx - r * 0.82, cy - r * 0.52, 0), (cx - r * 0.24, cy - r * 0.18, 0),
            (cx + r * 0.16, cy - r * 0.56, 0), (cx + r * 0.76, cy - r * 0.84, 1)]
    for i, (ex, ey, live) in enumerate(ends):
        d.line([mid[0 if i < 2 else 1], (ex, ey)], fill=INK, width=int(lw),
               joint='curve')
        rr = r * 0.17
        d.ellipse([ex - rr, ey - rr, ex + rr, ey + rr],
                  fill=(P['red'] if live else P['white']), outline=INK,
                  width=int(max(2, lw * 0.8)))


def _ic_map(d, cx, cy, r, col):
    """Two landmasses and the water between them. Schematic, unlabelled.

    Deliberately NOT a real coastline. This icon has to say "somewhere on
    Earth, and the two places are apart" and nothing else; anything more
    accurate invites a viewer to check it, and the script is not making a
    claim about borders.
    """
    d.rounded_rectangle([cx - r, cy - r * 0.78, cx + r, cy + r * 0.78],
                        int(r * 0.12), fill=P['blue'], outline=INK, width=6)
    land = P['yellow']
    d.polygon([(cx - r * 0.78, cy + r * 0.56), (cx - r * 0.24, cy + r * 0.62),
               (cx - r * 0.06, cy + r * 0.04), (cx - r * 0.36, cy - r * 0.42),
               (cx - r * 0.82, cy - r * 0.20)], fill=land, outline=INK, width=5)
    d.polygon([(cx + r * 0.02, cy - r * 0.10), (cx + r * 0.50, cy - r * 0.58),
               (cx + r * 0.88, cy - r * 0.30), (cx + r * 0.74, cy + r * 0.30),
               (cx + r * 0.22, cy + r * 0.36)], fill=land, outline=INK, width=5)


ICONS = {
    'dna': _ic_dna, 'family': _ic_family, 'map': _ic_map,
    'burger': _ic_burger, 'clock': _ic_clock, 'heart': _ic_heart,
    'question': _ic_question, 'bang': _ic_bang, 'skull': _ic_skull,
    'bulb': _ic_bulb, 'money': _ic_money, 'pill': _ic_pill,
    'up': _ic_up, 'down': _ic_down, 'tick': _ic_tick, 'cross': _ic_cross,
    'brainicon': _ic_brainicon,
    # the body, for videos that ask the viewer to do something with theirs
    'eye': _ic_eye, 'hand': _ic_hand, 'foot': _ic_foot, 'door': _ic_door,
    # the middle ages
    'sword': _ic_sword, 'shield': _ic_shield, 'crown': _ic_crown,
    'scroll': _ic_scroll, 'coin': _ic_coin, 'flame': _ic_flame,
    'noose': _ic_noose, 'mask': _ic_mask, 'rat': _ic_rat, 'book': _ic_book,
    'key': _ic_key, 'axe': _ic_axe, 'chalice': _ic_chalice, 'cat': _ic_cat,
    'hourglass': _ic_hourglass, 'quill': _ic_quill, 'bread': _ic_bread,
    # the gym
    'dumbbell': _ic_dumbbell, 'barbell': _ic_barbell, 'plate': _ic_plate,
    'bicep': _ic_bicep, 'shaker': _ic_shaker, 'scale': _ic_scale,
    'stopwatch': _ic_stopwatch, 'tape': _ic_tape, 'egg': _ic_egg,
    'nose': _ic_nose, 'airflow': _ic_airflow,
    'steak': _ic_steak, 'syringe': _ic_syringe, 'whistle': _ic_whistle,
    # the internet
    'phoneicon': _ic_phoneicon, 'like': _ic_like,
    'commenticon': _ic_commenticon, 'share': _ic_share, 'views': _ic_views,
    'follower': _ic_follower, 'wifi': _ic_wifi, 'battery': _ic_battery,
    'bell': _ic_bell, 'play': _ic_play, 'pin': _ic_pin, 'parcel': _ic_parcel,
    'car': _ic_car,
}
# The frozen world's objects are drawn properly by inkline (inkline_icons_winter);
# the other engines stand in the nearest thing they have, so a [pop] the
# parser accepts never draws nothing.
ICONS.update({
    'snowflake': ICONS['bang'], 'sunicon': ICONS['bulb'], 'jeticon': ICONS['parcel'],
    'locomotive': ICONS['car'], 'ship': ICONS['car'], 'truck': ICONS['car'],
    'shelves': ICONS['cross'], 'envelope': ICONS['cross'], 'trackfire': ICONS['flame'],
    'chair': ICONS['flame'], 'ox': ICONS['steak'], 'press': ICONS['book'],
    'elephant': ICONS['cat'], 'wine': ICONS['chalice'], 'icebed': ICONS['door'],
    'orange': ICONS['egg'], 'candle': ICONS['flame'], 'gondola': ICONS['car'],
    'thermometer': ICONS['syringe'],
})


# ---------------------------------------------------------------- markers
# Somebody drawing on the picture while they talk. It is the oldest attention
# device there is - a teacher circling a word on a board - and it costs one
# stroke. It also happens to be the only overlay in this engine that looks
# like it belongs to hand-drawn art rather than sitting on top of it.
#
# The trick that makes it work is that it ARRIVES. A circle that is simply
# there is a graphic; a circle that gets drawn round something in front of you
# is a person pointing. So every one of these is a path, and only the first
# `p` of it is on screen.
MARKS = ('circle', 'arrow', 'cross', 'underline', 'box', 'tick', 'scribble')
MARK_INK = (214, 52, 44)          # a red pen, not the black the art is drawn in
MARK_HI = (250, 206, 60)          # highlighter yellow, for underline only


def _wob(pts, amp, seed):
    """Push a path about a bit, so it reads as drawn rather than plotted."""
    r = random.Random(seed)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]


def _draw_p(d, pts, p, col, w):
    """The first `p` of a path, so it appears to be being drawn."""
    if p <= 0 or len(pts) < 2:
        return
    n = max(2, int(round(len(pts) * min(1.0, p))))
    d.line(pts[:n], fill=col, width=int(max(2, w)), joint='curve')


def draw_mark(d, name, t, where='', size=1.0, seed='mark', aim=None):
    """Draw one annotation over the finished frame."""
    if name not in MARKS:
        return
    # drawn over the first third of the beat, then it stays
    p = min(1.0, max(0.0, t / 0.34))
    p = p * p * (3.0 - 2.0 * p)                 # ease, like a real hand
    if p <= 0.01:
        return
    rnd = random.Random(f"{seed}{name}")
    if where in ('left', 'right', 'top'):
        fx = {'left': 0.26, 'right': 0.74, 'top': 0.50}[where]
        fy = 0.28 if where == 'top' else 0.46
    elif aim is not None:
        fx, fy = _MARK_AIM.setdefault((str(seed), str(name)), aim), 0.44   # fixed for the shot
    else:
        fx, fy = 0.5 + rnd.uniform(-0.10, 0.10), 0.44
    cx, cy = OW * fx, OH * fy
    R = OH * 0.20 * size
    w = max(4, OH * 0.011)

    if name == 'circle':
        # Overshot on purpose - nobody stops a circle exactly where they
        # started it, and the little extra lap is most of why it reads as a
        # hand rather than a shape tool.
        pts = []
        for i in range(64):
            a = (i / 63.0) * 6.9 - 1.2
            pts.append((cx + math.cos(a) * R * 1.20, cy + math.sin(a) * R * 0.92))
        _draw_p(d, _wob(pts, R * 0.035, seed), p, MARK_INK, w)

    elif name == 'box':
        x0, y0, x1, y1 = cx - R * 1.25, cy - R * 0.85, cx + R * 1.25, cy + R * 0.85
        pts = ([(x0 + (x1 - x0) * i / 12.0, y0) for i in range(13)]
               + [(x1, y0 + (y1 - y0) * i / 9.0) for i in range(10)]
               + [(x1 - (x1 - x0) * i / 12.0, y1) for i in range(13)]
               + [(x0, y1 - (y1 - y0) * i / 9.0) for i in range(11)])
        _draw_p(d, _wob(pts, R * 0.03, seed), p, MARK_INK, w)

    elif name == 'underline':
        # A highlighter, not a pen: a fat soft band under the words, drawn
        # left to right at the speed somebody would actually drag it.
        x0, x1 = cx - R * 1.5, cx + R * 1.5
        yy = cy + R * 0.72
        n = int(2 + 30 * p)
        pts = [(x0 + (x1 - x0) * i / 31.0, yy) for i in range(n)]
        if len(pts) > 1:
            d.line(_wob(pts, R * 0.02, seed), fill=MARK_HI,
                   width=int(max(6, OH * 0.030)), joint='curve')

    elif name == 'cross':
        a = [(cx - R, cy - R * 0.8), (cx + R, cy + R * 0.8)]
        b = [(cx + R, cy - R * 0.8), (cx - R, cy + R * 0.8)]
        seg = lambda q: [(q[0][0] + (q[1][0] - q[0][0]) * i / 11.0,
                          q[0][1] + (q[1][1] - q[0][1]) * i / 11.0)
                         for i in range(12)]
        # two strokes, one after the other - a cross is never drawn at once
        _draw_p(d, _wob(seg(a), R * 0.04, seed), min(1.0, p * 2.0), MARK_INK, w)
        if p > 0.5:
            _draw_p(d, _wob(seg(b), R * 0.04, seed + 'b'),
                    (p - 0.5) * 2.0, MARK_INK, w)

    elif name == 'tick':
        q = [(cx - R * 0.8, cy), (cx - R * 0.2, cy + R * 0.62),
             (cx + R * 0.9, cy - R * 0.75)]
        pts = []
        for i in range(len(q) - 1):
            for k in range(10):
                pts.append((q[i][0] + (q[i + 1][0] - q[i][0]) * k / 9.0,
                            q[i][1] + (q[i + 1][1] - q[i][1]) * k / 9.0))
        _draw_p(d, _wob(pts, R * 0.03, seed), p, MARK_INK, w)

    elif name == 'arrow':
        # comes in from the edge nearest nothing, and points at the subject
        from_left = fx > 0.5
        sx = OW * (0.06 if from_left else 0.94)
        sy = cy - R * 1.5
        ex, ey = cx + (R * 1.0 if not from_left else -R * 1.0), cy - R * 0.2
        pts = []
        for i in range(26):
            k = i / 25.0
            # a shallow curve, because nobody draws a straight arrow
            px = sx + (ex - sx) * k
            py = sy + (ey - sy) * k - math.sin(k * math.pi) * R * 0.35
            pts.append((px, py))
        _draw_p(d, _wob(pts, R * 0.02, seed), p, MARK_INK, w)
        if p > 0.88:                     # the head, last, in one flick
            ang = math.atan2(ey - pts[-4][1], ex - pts[-4][0])
            for s2 in (2.5, -2.5):
                d.line([(ex, ey),
                        (ex - math.cos(ang + s2) * R * 0.34,
                         ey - math.sin(ang + s2) * R * 0.34)],
                       fill=MARK_INK, width=int(max(3, w)))

    elif name == 'scribble':
        # crossing something out. Angry, fast, and back and forth.
        pts = []
        for i in range(46):
            k = i / 45.0
            pts.append((cx - R * 1.3 + R * 2.6 * k,
                        cy + math.sin(k * 22.0) * R * 0.5))
        _draw_p(d, _wob(pts, R * 0.03, seed), p, MARK_INK, max(2, w * 0.8))


_ICON_SIDE = {}      # (seed, name, where) -> side, fixed for the whole shot
_MARK_AIM = {}


def draw_icon(d, name, t, where='', size=1.0, seed='pop', aim=None):
    """Pop an object into the shot.

    Two things were wrong with the first version of this and both were the
    same mistake - the object was always in exactly the same place, doing
    exactly the same thing.

    So: with no side written, it takes whichever side of the frame the person
    is NOT on, and lands a little differently every beat. And it arrives from
    off the edge rather than growing out of nothing at the spot it lands -
    something appearing where there was nothing reads as a graphic being
    switched on, while something swinging in reads as an object.
    """
    fn = ICONS.get(name)
    if not fn:
        return
    g = _pop(t)
    if g <= 0.01:
        return
    r = OH * 0.14 * size * g

    rnd = random.Random(f"{seed}{name}icon")
    _key = (str(seed), str(name), str(where))
    if _key in _ICON_SIDE:
        side = _ICON_SIDE[_key]               # decided on the shot's first frame: never flips
    elif where in ('left', 'right', 'top'):
        side = where
    elif aim is not None:
        side = 'left' if aim > 0.55 else 'right'
    else:
        side = rnd.choice(('left', 'right'))
    _ICON_SIDE[_key] = side

    if side == 'top':
        x, y = OW * (0.50 + rnd.uniform(-0.11, 0.11)), OH * 0.28
    else:
        home = 0.79 if side == 'right' else 0.21
        x = OW * (home + rnd.uniform(-0.07, 0.07))
        y = OH * (0.42 + rnd.uniform(-0.09, 0.09))

    # The entrance. It comes in from the nearest edge over the same window the
    # overshoot uses, so the two are one movement rather than two.
    # no swing-in from the edge and no bobbing: it pops up where it lands and
    # stays perfectly still (people found the sliding distracting)
    fn(d, x, y, r, chart_col(2))


# ---- the pleasure pack: costumes, and stand-ins for its objects in the
# engines that do not draw them (inkline draws them properly)
try:
    import pack_pleasure as _PP
    for _k, _row in _PP.GARB.items():
        if _k not in GARB:
            _g = dict(_row)
            for _part in ("cloth", "legs", "trim"):
                if isinstance(_g.get(_part), tuple):
                    _g[_part] = _rich.fabric(_g[_part])
            GARB[_k] = _g
    GARB_NAMES = list(GARB)
    _STAND = {'flute': 'bone' if 'bone' in ICONS else 'quill', 'notes': 'bell', 'drumlog': 'bread', 'beerpot': 'chalice',
              'beerbowl': 'chalice', 'jar': 'chalice', 'knucklebone': 'coin', 'senet': 'book', 'urgame': 'book',
              'claytablet': 'scroll', 'handprint': 'hand', 'pigpaint': 'cat', 'caveart': 'cat', 'censor': 'cross',
              'venus': 'bulb', 'crocodile': 'rat', 'sunglasses': 'eye', 'club': 'axe', 'hotspring': 'flame', 'grain': 'bread'}
    for _k in _PP.ICONS:
        if _k not in ICONS:
            ICONS[_k] = ICONS.get(_STAND.get(_k, 'bang')) or ICONS['bang']
except ImportError:
    pass


# ---- natural voice patch

# ---- still objects patch

# ---- icon side patch
