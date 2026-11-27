"""Pixel-art painter: sprites placed pixel by pixel, never drawn-and-shrunk.

This is a second painter for the same engine, not a second engine. It shares
the script, the beats, the timing, the captions, the audio and both output
formats with the drawn styles - all it replaces is what a person and a room
look like.

Two things make it pixel art rather than a pixelated picture:

  * everything is painted at the real grid size (320x180, or 64x36 for the
    chunky style) and scaled up by a whole number with no interpolation. The
    drawn styles supersample and downsample, which is an antialiasing machine;
    here that would be the enemy.
  * colour is indexed. Skin, hair, shirt and trousers are palette slots, so
    the character dials recolour a sprite by swapping four entries.

The painter takes a character height in pixels and works down from it, so the
same code paints a 100px person for the fine grid and a 20px person for the
chunky one - dropping detail by rule as the space runs out, rather than having
two sets of hand-drawn sprites to keep in step.
"""
import numpy as np


# --------------------------------------------------------------- primitives
def rect(a, x, y, w, h, col):
    """Fill a block. Everything here is integers - no half pixels exist."""
    H, W = a.shape[:2]
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(W, int(x + w)), min(H, int(y + h))
    if x1 > x0 and y1 > y0:
        a[y0:y1, x0:x1] = col


def outline_rect(a, x, y, w, h, fill, ink):
    rect(a, x, y, w, h, ink)
    rect(a, x + 1, y + 1, w - 2, h - 2, fill)


def hline(a, x, y, w, col):
    rect(a, x, y, w, 1, col)


def vline(a, x, y, h, col):
    rect(a, x, y, 1, h, col)


def disc(a, cx, cy, r, col):
    """A pixel circle. Small radii are special-cased because the naive
    equation gives lumpy, asymmetric blobs below about four pixels."""
    r = int(round(r))
    if r <= 0:
        return
    if r == 1:
        rect(a, cx, cy, 1, 1, col)
        rect(a, cx - 1, cy, 1, 1, col)
        rect(a, cx + 1, cy, 1, 1, col)
        rect(a, cx, cy - 1, 1, 1, col)
        rect(a, cx, cy + 1, 1, 1, col)
        return
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r
    a[m] = col


def _inset(i, h, r):
    if i < r:
        return r - i
    if i >= h - r:
        return r - (h - 1 - i)
    return 0


def blob(a, x, y, w, h, fill, ink, r=None):
    """A filled shape with a one-pixel outline and stepped corners.

    The corners are what separate pixel art from a screenshot of rectangles.
    They are stepped in by drawing each row at its own width rather than by
    knocking pixels out afterwards, so the sprite carries no assumption about
    what is behind it and can be pasted anywhere.
    """
    x, y, w, h = int(x), int(y), max(1, int(w)), max(1, int(h))
    if r is None:                       # corners scale with the shape
        m = min(w, h)
        r = 0 if m < 6 else (1 if m < 12 else max(2, int(round(m * 0.16))))
    if ink is None:
        # On a 20px figure a one-pixel outline is five percent of the body, and
        # the corner insets eat what is left - the sprite comes out as a black
        # blob. Below a certain size the silhouette has to carry the shape.
        for i in range(h):
            d = _inset(i, h, r)
            if w - 2 * d > 0:
                rect(a, x + d, y + i, w - 2 * d, 1, fill)
        return
    for i in range(h):
        d = _inset(i, h, r)
        if w - 2 * d <= 0:
            continue
        rect(a, x + d, y + i, w - 2 * d, 1, ink)
    for i in range(1, h - 1):
        d = _inset(i, h, r)
        if w - 2 * d - 2 > 0:
            rect(a, x + d + 1, y + i, w - 2 * d - 2, 1, fill)


# --------------------------------------------------------------- the person
# ---- the creator poses, on a grid this coarse ---------------------------
# A figure here is about forty pixels tall and an arm is three of them wide, so
# twenty-five separate arm rigs is not something this painter can express - and
# faking them would produce twenty-five drawings that all look like the same
# person standing still, which is worse than admitting the grid is what it is.
#
# What it CAN say is: is something in the hand, are the arms up, are they out,
# is a hand over the face, and is the body bent. Every creator pose is sorted
# into one of those five, so a pixel render of a creator script still cuts
# between visibly different pictures - and the phone, which is the one object
# the whole pack turns on, is always there.
PX_UP = ('panic', 'wired', 'celebrate', 'hair')
PX_HELD = ('phone', 'texting', 'scroll', 'selfie', 'film', 'showphone',
           'shockphone', 'typing', 'makeup', 'mirror', 'vogue', 'headphones')
PX_FACE = ('facepalm', 'hideface')
PX_OUT = ('shrug', 'cringe', 'armsout', 'freeze')
PX_BEND = ('search', 'sneak', 'dress', 'peek', 'rush', 'dance', 'bow', 'stretch')
# what a held object looks like when it is four pixels tall: a dark block with
# a lighter one inside it. That is a phone, a laptop and a book all at once,
# and at this size it is also all any of them can be
PX_HELD_COL = {'phone': ((44, 42, 52), (196, 220, 236)),
               'laptop': ((60, 60, 70), (176, 206, 226)),
               'camera': ((44, 42, 50), (120, 158, 186)),
               'cup': ((246, 246, 242), (196, 90, 62)),
               'bottle': ((176, 206, 226), (70, 130, 160)),
               'keys': ((178, 172, 140), (150, 150, 158)),
               'bag': ((150, 108, 78), (120, 86, 62)),
               'mic': ((150, 152, 160), (46, 44, 52)),
               'clothes': ((198, 128, 140), (120, 150, 190)),
               'brush': ((180, 140, 96), (60, 58, 66)),
               'snack': ((206, 128, 72), (240, 226, 200)),
               'remote': ((48, 46, 54), (190, 80, 70))}


def person(a, cx, feet, height, pose, expr, look, cols, ink, small=False):
    """Paint one character.

    `height` is the whole figure in grid pixels; every part is a fraction of
    it, rounded. `cols` carries the four palette slots. `small` is set for the
    chunky grid, where there is no room for brows, glasses frames or hair
    styles and the painter has to say less rather than say it badly.
    """
    H = max(6, int(round(height)))
    skin, hair, shirt, pants = cols['skin'], cols['hair'], cols['shirt'], cols['pants']
    shoe = cols.get('shoe', ink)

    bink = None if small else ink          # see blob(): outlines cost pixels
    body = look.get('body', 'stick')
    heavy = body == 'round'
    dress = body == 'skirt'

    hh = max(3, int(round(H * 0.44)))            # head is the star of the style
    hw = max(3, int(round(hh * 1.02)))
    bh = H - hh                                   # everything below the chin
    sw = max(3, int(round(H * (0.46 if heavy else 0.38))))
    if dress:
        sw = max(3, int(round(H * 0.34)))
    legh = max(2, int(round(bh * 0.42)))
    torsoh = bh - legh
    cx, feet = int(round(cx)), int(round(feet))

    lying = pose in ('lie', 'collapse')
    if lying:
        _lying(a, cx, feet, H, hh, hw, skin, hair, shirt, pants, shoe, ink,
               expr, look, heavy, small)
        return

    sitting = pose in ('sit', 'sitbed')
    if sitting:
        torsoh = max(2, int(round(bh * 0.62)))
        legh = 0

    top = feet - H
    if pose in PX_BEND:
        # Bent. On this grid a lean is the head and shoulders moving down and
        # forward by a few pixels and nothing else - which is not much, but it
        # is the difference between five poses that cut and five that do not.
        top += max(1, int(round(H * 0.09)))
        cx += max(1, int(round(H * 0.07)))
        torsoh = max(2, torsoh - max(1, int(round(H * 0.05))))
    if pose in ('slump', 'rub'):
        # shoulders down, head forward. Without this, 'slump' drew a person
        # standing perfectly upright, which is the opposite of the word.
        top += max(1, int(round(H * 0.05)))
        torsoh = max(2, torsoh - max(1, int(round(H * 0.04))))
    hx = cx - hw // 2
    hy = top
    sy = top + hh                                 # shoulder line
    ly = sy + torsoh                              # hip line

    # ---- legs -----------------------------------------------------------
    lw = max(1, int(round(H * 0.09)))
    if sitting:
        # thigh forward, shin down: an L, which is all a seated leg needs
        th = max(1, int(round(H * 0.10)))
        rect(a, cx - lw, ly, int(round(H * 0.26)), th, pants)
        rect(a, cx + int(round(H * 0.16)), ly, th, int(round(H * 0.22)), pants)
        rect(a, cx + int(round(H * 0.16)), ly + int(round(H * 0.22)),
             th + 1, max(1, int(round(H * 0.06))), shoe)
    elif dress:
        hem = ly + max(1, int(round(H * 0.10)))
        for i, sgn in ((0, -1), (1, 1)):
            rect(a, cx + sgn * int(round(H * 0.09)) - (lw if sgn < 0 else 0),
                 hem, lw, feet - hem, skin)
            rect(a, cx + sgn * int(round(H * 0.09)) - (lw if sgn < 0 else 0),
                 feet - max(1, int(round(H * 0.05))), lw + 1,
                 max(1, int(round(H * 0.05))), shoe)
    else:
        spread = int(round(H * (0.14 if heavy else 0.10)))
        for sgn in (-1, 1):
            x = cx + sgn * spread - (lw if sgn < 0 else 0)
            rect(a, x, ly, lw, feet - ly, pants)
            rect(a, x - (1 if sgn < 0 else 0), feet - max(1, int(round(H * 0.05))),
                 lw + 1, max(1, int(round(H * 0.05))), shoe)

    # ---- torso ----------------------------------------------------------
    if dress:
        # a dress: shoulders in, hem out, so the silhouette says it on its own
        hem_w = int(round(H * 0.34))
        for i in range(torsoh + max(1, int(round(H * 0.10)))):
            f = i / max(1, torsoh + int(round(H * 0.10)) - 1)
            w = int(round(sw + (hem_w - sw) * f))
            rect(a, cx - w // 2, sy + i, w, 1, shirt)
            if not small:
                rect(a, cx - w // 2, sy + i, 1, 1, ink)
                rect(a, cx - w // 2 + w - 1, sy + i, 1, 1, ink)
        hline(a, cx - sw // 2, sy, sw, ink)
    elif heavy:
        bw = int(round(sw * 1.12))
        blob(a, cx - bw // 2, sy, bw, torsoh + 1, shirt, bink)
    else:
        blob(a, cx - sw // 2, sy, sw, torsoh + 1, shirt, bink)

    # ---- arms -----------------------------------------------------------
    aw = max(1, int(round(H * 0.075)))
    ax = sw // 2 + (1 if H > 40 else 0)
    up = pose in PX_UP
    point = pose == 'point'
    coffee = pose == 'coffee'
    rub = pose == 'rub'
    # a phone pose brings its own phone, exactly as it does in the drawn styles
    held = look.get('held') or ('phone' if pose in (
        'phone', 'texting', 'scroll', 'selfie', 'film', 'showphone',
        'shockphone') else None)
    carry = (pose in PX_HELD) or (held and pose not in PX_UP + PX_FACE)
    out = pose in PX_OUT
    face = pose in PX_FACE
    arm_len = max(2, int(round(torsoh * 0.86)))
    hd = max(1, int(round(H * 0.05)))              # the hand
    for sgn in (-1, 1):
        wide_out = ax + (int(round(H * 0.10)) if up else 0)
        bx = cx + sgn * wide_out - (aw if sgn < 0 else 0)
        if up:
            blob(a, bx, sy - arm_len + 2, aw, arm_len, shirt, bink, r=0)
            blob(a, bx, sy - arm_len - hd + 2, aw, hd + 1, skin, bink, r=0)
        elif point and sgn > 0:
            blob(a, bx, sy + 2, arm_len, aw, shirt, bink, r=0)
            blob(a, bx + arm_len - 1, sy + 2, hd + 1, aw, skin, bink, r=0)
        elif rub and sgn > 0:
            # hand up to the face: the elbow is what makes it read as rubbing
            # your eyes rather than waving
            blob(a, bx, sy + 1, aw, max(2, arm_len // 2), shirt, bink, r=0)
            blob(a, bx - int(H * 0.04), sy - int(H * 0.10), aw,
                 max(2, int(H * 0.14)), shirt, bink, r=0)
            blob(a, bx - int(H * 0.05), sy - int(H * 0.13), hd + 1, hd + 1,
                 skin, bink, r=0)
        elif coffee and sgn > 0:
            blob(a, bx, sy + 3, int(arm_len * 0.7), aw, shirt, bink, r=0)
            blob(a, bx + int(arm_len * 0.7) - 1, sy + 1, max(3, aw + 2),
                 max(3, aw + 2), cols.get('white', (250, 250, 246)), ink, r=0)
        elif out:
            # both forearms out sideways. Reads as a shrug, a recoil or
            # somebody standing far too still, which is the three it covers
            blob(a, bx + (0 if sgn > 0 else -arm_len + aw), sy + 3,
                 arm_len, aw, shirt, bink, r=0)
            blob(a, bx + (arm_len - 1 if sgn > 0 else -arm_len + 1), sy + 3,
                 hd + 1, aw, skin, bink, r=0)
        elif face and sgn > 0:
            # a hand over the face. The one gesture where the whole joke is
            # that you cannot see them, so it is drawn OVER the head below
            blob(a, bx - int(H * 0.02), sy + 1, aw, max(2, arm_len // 2),
                 shirt, bink, r=0)
        elif carry and sgn > 0:
            # the carrying arm comes up in front of the chest, and whatever is
            # in it is drawn at the end of it
            fl = max(2, int(round(arm_len * 0.62)))
            blob(a, bx, sy + 2, aw, fl, shirt, bink, r=0)
            blob(a, bx - int(round(H * 0.10)), sy + fl, aw + int(round(H * 0.10)),
                 aw, shirt, bink, r=0)
        else:
            blob(a, bx, sy + 1, aw, arm_len, shirt, bink, r=0)
            blob(a, bx, sy + arm_len, aw, hd + 1, skin, bink, r=0)

    if carry and held:
        ow, ip = PX_HELD_COL.get(held, PX_HELD_COL['phone'])
        pw = max(2, int(round(H * 0.11)))
        ph = max(3, int(round(H * 0.17)))
        px = cx + ax - int(round(H * 0.02))
        py = sy + max(2, int(round(torsoh * 0.36)))
        blob(a, px, py, pw, ph, ow, bink, r=0)
        if pw > 2 and ph > 3:
            rect(a, px + 1, py + 1, pw - 2, ph - 2, ip)

    head(a, hx, hy, hw, hh, expr, look, skin, hair, ink, cols, small)
    if face:
        # over the head, after it, for the same reason the drawn styles draw
        # it last: a hand covering a face has to cover the face
        fw = max(3, int(round(hw * 0.62)))
        fh2 = max(3, int(round(hh * 0.56)))
        blob(a, hx + (hw - fw) // 2, hy + int(round(hh * 0.34)), fw, fh2,
             skin, ink, r=0)


def _lying(a, cx, feet, H, hh, hw, skin, hair, shirt, pants, shoe, ink,
           expr, look, heavy, small):
    """On the floor. A lying person is as long as a standing one is tall."""
    gy = feet - max(2, int(round(H * 0.05)))
    th = max(3, int(round(H * (0.30 if heavy else 0.22))))     # torso thickness
    x0 = cx - int(round(H * 0.42))
    hx = x0
    hy = gy - th - hh + max(1, int(round(H * 0.04)))
    tx = x0 + hw - 1
    tw = int(round(H * 0.34))
    blob(a, tx, gy - th, tw, th, shirt, ink)
    lw = max(2, int(round(H * 0.09)))
    # thigh out, shin bent up: a straight line reads as a plank, not a leg
    rect(a, tx + tw - 1, gy - lw - 1, int(round(H * 0.24)), lw, pants)
    rect(a, tx + tw - 1, gy - lw - 1, int(round(H * 0.24)), 1, ink)
    rect(a, tx + tw + int(round(H * 0.20)), gy - int(round(H * 0.16)),
         lw, int(round(H * 0.16)), pants)
    rect(a, tx + tw + int(round(H * 0.20)) - 1, gy - int(round(H * 0.17)),
         lw + 2, max(1, int(round(H * 0.05))), shoe)
    # one arm along the ground in front of the body
    aw = max(1, int(round(H * 0.07)))
    rect(a, tx + 2, gy - aw, int(round(H * 0.18)), aw, shirt)
    blob(a, tx + int(round(H * 0.18)), gy - aw, max(2, int(round(H * 0.05))), aw,
         skin, ink, r=0)
    head(a, hx, hy, hw, hh, 'shut' if expr == 'shut' else expr,
         look, skin, hair, ink, {'skin': skin}, small)


# --------------------------------------------------------------- the face
SIMPLE = {'tired': 'sad', 'exhausted': 'sad', 'dazed': 'sad', 'strain': 'angry',
          'panic': 'shock', 'wired': 'shock'}


def head(a, x, y, w, h, expr, look, skin, hair, ink, cols, small=False):
    """The face does the acting, so it gets the pixels."""
    if small:
        expr = SIMPLE.get(expr, expr)
    blob(a, x, y, w, h, skin, ink)

    style = look.get('hair', 'short')
    hh = max(1, int(round(h * 0.26)))
    if style != 'bald':
        for i in range(hh + 1):
            d = _inset(i, h, max(2, int(round(h * 0.16))))
            rect(a, x + d + (1 if i else 0), y + i,
                 w - 2 * d - (2 if i else 0), 1, hair)
        # a notch on one side turns a helmet into hair
        rect(a, x + int(w * 0.30), y + hh - max(1, hh // 3),
             max(1, int(w * 0.16)), max(1, hh // 3), skin)
        if style in ('long', 'bob'):
            side = max(1, int(round(w * 0.14)))
            down = int(round(h * (0.92 if style == 'long' else 0.55)))
            rect(a, x, y + 1, side, down, hair)
            rect(a, x + w - side, y + 1, side, down, hair)
        if style == 'bun':
            disc(a, x + w // 2, y - max(1, h // 10), max(1, int(round(h * 0.12))), hair)
        if style == 'ponytail':
            rect(a, x + w - 1, y + 1, max(1, int(round(w * 0.12))),
                 int(round(h * 0.55)), hair)
        if style == 'curly':
            for i in range(3):
                disc(a, x + 2 + i * max(1, (w - 4) // 2), y + 1,
                     max(1, int(round(h * 0.11))), hair)

    ey = y + int(round(h * 0.46))
    ex = max(1, int(round(w * 0.22)))
    es = max(1, int(round(h * 0.12)))
    big = h >= 18                                # room for shaped features

    # The drawn styles treat tired/exhausted/dazed/sad as one face, and
    # shock/panic as another. At this size a couple of pixels can separate
    # them, so they do - a mood in the picker that draws someone else's face
    # is a mood that lies.
    shut = expr in ('shut', 'exhausted')
    wide = expr in ('shock', 'panic', 'wired')
    droop = expr in ('sad', 'tired', 'exhausted', 'dazed')
    cross = expr in ('angry', 'strain')

    for sgn in (-1, 1):
        exx = x + w // 2 + sgn * ex - (es if sgn < 0 else 0)
        if shut:
            rect(a, exx - 1, ey + es // 2, es + 2, 1, ink)
            if expr == 'exhausted' and big:       # bags under the eyes
                rect(a, exx - 1, ey + es // 2 + 2, es + 2, 1,
                     tuple(int(c * 0.86) for c in skin))
        elif expr == 'dazed':
            # heavy lids and a sideways drift - unfocused, not damaged. One eye
            # nudged out of line just read as a drawing mistake.
            rect(a, exx + (1 if sgn > 0 else -1), ey + 1, es, max(1, es - 1), ink)
        elif wide:
            # A white eyeball with a pupil came out googly at this size and
            # broke the dot-eye language every other face uses. Surprise reads
            # better as the same eye, taller.
            rect(a, exx, ey - 1, es, es + 2, ink)
        elif droop:
            rect(a, exx, ey + 1, es, max(1, es - 1), ink)
            if big:
                rect(a, exx - 1, ey, es + 2, 1, ink)          # heavy lid
        else:
            rect(a, exx, ey, es, es, ink)

    if expr != 'neutral' and (big or cross or droop):
        by = ey - max(1, es) - (1 if big else 0)
        for sgn in (-1, 1):
            exx = x + w // 2 + sgn * ex - (es if sgn < 0 else 0)
            if cross:                       # inner ends down
                dy = 1 if sgn < 0 else 0
                rect(a, exx - 1, by + (0 if sgn < 0 else 1), es + 2, 1, ink)
                rect(a, exx + (es if sgn < 0 else -1), by + dy, 1, 1, ink)
            elif droop:                     # outer ends down
                rect(a, exx - 1, by, es + 2, 1, ink)
                rect(a, exx + (0 if sgn < 0 else es), by + 1, 1, 1, ink)
            elif wide:                      # lifted straight
                rect(a, exx - 1, by - 1, es + 2, 1, ink)

    my = y + int(round(h * 0.70))
    mw = max(2, int(round(w * 0.34)))
    mx = x + w // 2 - mw // 2
    th = 2 if big else 1                    # a one-pixel smile is invisible
    if expr == 'happy':
        rect(a, mx, my, mw, th, ink)
        rect(a, mx - 1, my - 1, 1, th, ink)
        rect(a, mx + mw, my - 1, 1, th, ink)
        if big:
            rect(a, mx + 1, my + th, mw - 2, 1, ink)
    elif expr in ('shock', 'panic'):
        ow_ = max(2, mw // 2 + 1)
        tall = max(3, int(round(h * (0.22 if expr == 'panic' else 0.16))))
        blob(a, x + w // 2 - ow_ // 2, my - 1, ow_, tall,
             cols.get('mouth', (140, 70, 70)), ink, r=0)
        if expr == 'panic' and big:                # one bead of sweat
            rect(a, x + w - max(2, w // 8), y + int(h * 0.30),
                 max(1, w // 12), max(2, h // 10), (170, 210, 235))
    elif expr == 'wired':
        # a jagged line rather than a box of teeth: fewer pixels, reads manic
        step = max(1, mw // 4)
        for k in range(0, mw, step):
            rect(a, mx + k, my + (0 if (k // step) % 2 else th), step, th, ink)
    elif expr == 'dazed':
        half = max(1, mw // 2)                     # a wavy mouth, not a sad one
        rect(a, mx, my, half, th, ink)
        rect(a, mx + half, my + th, mw - half, th, ink)
    elif expr in ('sad', 'exhausted'):
        rect(a, mx, my, mw, th, ink)
        rect(a, mx - 1, my + th, 1, th, ink)
        rect(a, mx + mw, my + th, 1, th, ink)
    elif expr == 'tired':
        # weary, not unhappy: a flat mouth under heavy lids. Giving it the
        # frown made it identical to 'sad', which is a different feeling.
        rect(a, mx, my, mw, th, ink)
        rect(a, mx + mw - max(1, mw // 3), my + th, max(1, mw // 3), 1, ink)
    elif cross:
        if expr == 'strain' and big:               # clenched, pulled wide
            rect(a, mx - 1, my, mw + 2, th, ink)
            rect(a, mx - 1, my - 1, 1, 1, ink)
            rect(a, mx + mw + 1, my - 1, 1, 1, ink)
        else:
            rect(a, mx, my, mw, th, ink)
            rect(a, mx + mw - 1, my + th, 1, 1, ink)
    else:
        rect(a, mx, my, mw, th, ink)

    if h >= 12:
        rose = tuple(int(s * 0.72 + c * 0.28) for s, c in zip(skin, (226, 132, 124)))
        for sgn in (-1, 1):
            rect(a, x + w // 2 + sgn * (ex + es) - (1 if sgn < 0 else 0),
                 my - max(1, h // 12), max(1, w // 8), 1, rose)

    if look.get('beard') and h >= 10:
        rect(a, x + 1, my - 1, w - 2, max(1, int(round(h * 0.18))), hair)
        rect(a, mx, my, mw, 1, ink)
    if look.get('moustache') and h >= 10:
        rect(a, mx - 1, my - 1, mw + 2, 1, hair)
    if look.get('glasses') and h >= 10:
        # A lens has to be a RING. This used to draw a filled rectangle in skin
        # colour over each eye, so putting glasses on somebody deleted their
        # eyes - and the lenses were barely larger than the eye itself.
        gw = es + 5
        gh = es + 4
        for sgn in (-1, 1):
            gx = x + w // 2 + sgn * ex - (es if sgn < 0 else 0) - 2
            gy = ey - 2
            hline(a, gx, gy, gw, ink)
            hline(a, gx, gy + gh - 1, gw, ink)
            vline(a, gx, gy, gh, ink)
            vline(a, gx + gw - 1, gy, gh, ink)
            # temple arm out to the side of the head
            arm_x = gx + gw if sgn > 0 else max(x, gx - 2)
            rect(a, arm_x, gy + 1, 2, 1, ink)
        bridge_l = x + w // 2 - ex + es + 2
        rect(a, bridge_l, ey, max(1, (x + w // 2 + ex - 2) - bridge_l), 1, ink)
    if look.get('hat'):
        rect(a, x, y - max(1, int(round(h * 0.10))), w, max(1, int(round(h * 0.10))), hair)
        rect(a, x - 1, y - 1, w + 2, 1, hair)


# --------------------------------------------------------------- the world
def scene(kind, w, h, P, ink, night=False, tint=None):
    """Paint a room or a landscape as flat bands and blocks.

    Deliberately few elements: at this size, detail turns to noise. What sells
    a pixel scene is a clean horizon, one or two silhouettes, and colour.
    """
    a = np.zeros((h, w, 3), np.uint8)
    U = h / 100.0                                  # one percent of the height

    def px(f):
        return max(1, int(round(f * U)))

    if kind == 'black':
        a[:, :] = (14, 14, 18)
        return a
    if kind in ('card', 'plain'):
        base = np.array(tint or (86, 128, 170), float)
        for band in range(6):                      # banded, not smooth: no dithering
            y0, y1 = int(h * band / 6), int(h * (band + 1) / 6)
            a[y0:y1, :] = base * (1 - band * 0.09)
        return a
    if kind == 'anatomy':
        a[:, :] = P['paper']
        return a

    if kind in ('field', 'outside', 'forest'):
        sky = P['nightsky'] if night else P['sky']
        hz = int(h * 0.46)
        a[:hz, :] = sky
        a[hz:, :] = P['grassdk'] if night else P['grass']
        rect(a, 0, hz, w, px(3), P['grass2'] if not night else P['nightfloor'])
        r = np.random.default_rng(4)
        n = 3 if kind != 'forest' else 5
        base = int(h * 0.86)                # where the characters' feet land
        for i in range(n):
            x = int(w * (0.08 + i * (0.84 / max(1, n - 1))))
            tw = px(5)
            rect(a, x, int(h * 0.18), tw, base - int(h * 0.18), P['bark'])
            rect(a, x, int(h * 0.18), 1, base - int(h * 0.18), ink)
            for j, (sw_, sy_) in enumerate([(px(26), 0.06), (px(20), 0.13),
                                            (px(13), 0.20)]):
                rect(a, x + tw // 2 - sw_ // 2, int(h * sy_), sw_, px(8), P['leaf'])
        for i in range(int(w / 10)):
            x = int(r.integers(0, w)); y = int(r.integers(hz + px(4), h - px(2)))
            rect(a, x, y, px(2), px(2), P['grassdk'])
        return a

    # ---- interiors: wall, floor, and one or two pieces of furniture
    wall = P['nightwall'] if night else P['wall']
    floor = P['nightfloor'] if night else P['floor']
    hz = int(h * 0.62)
    a[:hz, :] = wall
    a[hz:, :] = floor
    rect(a, 0, hz, w, 1, ink)

    if kind == 'desk':  # noqa: E501
        rect(a, int(w * 0.10), int(h * 0.22), int(w * 0.20), int(h * 0.22),
             P['nightsky'] if night else P['sky'])
        outline_rect(a, int(w * 0.10), int(h * 0.22), int(w * 0.20), int(h * 0.22),
                     P['nightsky'] if night else P['sky'], ink)
        outline_rect(a, int(w * 0.34), int(h * 0.40), int(w * 0.18), int(h * 0.16),
                     (60, 64, 78), ink)                       # monitor
        outline_rect(a, 0, int(h * 0.86), w, int(h * 0.07), P['wood'], ink)   # desk
    elif kind == 'bed':
        outline_rect(a, 0, int(h * 0.64), int(w * 0.62), int(h * 0.30),
                     P['cloth2'], ink)                         # bed
        rect(a, 0, int(h * 0.78), int(w * 0.62), int(h * 0.16), P['wood'])
        rect(a, 0, int(h * 0.78), int(w * 0.62), 1, ink)
        outline_rect(a, int(w * 0.02), int(h * 0.58), int(w * 0.18), int(h * 0.08),
                     P['white'], ink)                          # pillow
        outline_rect(a, int(w * 0.66), int(h * 0.20), int(w * 0.22), int(h * 0.18),
                     P['nightsky'] if night else P['sky'], ink)
    else:                                                      # living room
        outline_rect(a, int(w * 0.04), int(h * 0.18), int(w * 0.20), int(h * 0.22),
                     P['nightsky'] if night else P['sky'], ink)
        outline_rect(a, int(w * 0.40), int(h * 0.20), int(w * 0.18), int(h * 0.16),
                     P['white'], ink)                          # picture
        outline_rect(a, 0, int(h * 0.62), int(w * 0.44), int(h * 0.34),
                     P['cloth'], ink)                          # sofa
        rect(a, 0, int(h * 0.76), int(w * 0.44), 1, ink)       # seat line
        outline_rect(a, int(w * 0.06), int(h * 0.78), int(w * 0.14), int(h * 0.10),
                     P['cloth'], ink)                          # cushion
    return a
