"""Locations, built out of parts instead of drawn one at a time.

The engine used to hold five hand-drawn rooms, each one a page of hand-placed
coordinates inside a long if/elif, written twice - once for the sketch engine
and once for pixel art. That is a fine way to get five locations and a hopeless
way to get fifty: every new place costs two pages, and nothing you draw for one
place is ever reusable in another.

So a place is not a drawing here. It is a recipe:

    'kitchen': place('room', props=[
        ('cabinets', 0.20, GY, 0.30), ('counter', 0.50, GY, 0.34),
        ('fridge',   0.86, GY, 0.42), ('stove',   0.66, GY, 0.26)])

Three tiers, and they do different jobs:

  SHELLS  the structure of a kind of space, and the expensive part. A room is
          a wall and a floor; an aisle is parallel lines running away from you;
          a street is buildings both sides. This is what makes somewhere feel
          like a *place*, and it is why props alone are not enough - fifty
          locations built only out of furniture all read as the same room with
          different things in it.

  PROPS   objects, drawn once and placed anywhere at any size. Cheap, and the
          reason the fiftieth location costs almost nothing: it is made of
          things that already exist.

  PLACES  the recipes. A dozen lines of data, no drawing code.

Everything is drawn through `Pen`, which has two backends: wobbled ink for the
sketch and pastel styles, hard blocks for pixel art. So a prop is written once
and both engines get it - which is the other half of why fifty is affordable.

Scene variants (night, flood, frozen, ruin, smoke...) are applied on top of the
finished picture by variants.py and need no cooperation from anything in here.
"""

import math

import numpy as np
from PIL import Image, ImageDraw

import pixel as _px
import rich_art as _rich

# The floor line most interiors put their furniture on, as a fraction of the
# frame height. Props are placed against it rather than against the bottom of
# the frame, so they stand on the same ground the characters stand on.
GY = 0.90


# --------------------------------------------------------------------- colour
def mix(a, b, f):
    return tuple(int(x + (y - x) * f) for x, y in zip(a, b))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def palette(P, ink):
    """Extra colours every prop can rely on, derived from the style's own
    palette so that a new art style gets them all for free and no third copy of
    the colour scheme has to be maintained."""
    w, k = P['white'], ink
    return dict(
        P,
        metal=mix(mix(w, k, 0.42), P['blue'], .09),
        metal2=mix(mix(w, k, 0.56), P['nightsky'], .10),
        steel=mix(mix(w, k, 0.30), P['sky'], .12),
        glass=mix(P['sky'], w, 0.25), dark=mix(w, k, 0.78),
        concrete=mix(w, k, 0.34), rust=mix(P['red'], k, 0.42),
        tile=mix(w, P['sky'], 0.28), chrome=mix(w, k, 0.18),
        plastic=mix(P['white'], P['blue'], 0.30),
        road=mix(w, k, 0.66), kerb=mix(w, k, 0.40),
        brick=mix(P['red'], P['wood'], 0.55),
        neon=P['yellow'], screen=mix(P['blue'], k, 0.55),
        sand=mix(P['yellow'], w, 0.40), snow=mix(w, P['sky'], 0.10),
        space=(12, 12, 24), star=(250, 250, 236),
        rock=mix(P['bark'], k, 0.30), foliage=P['leaf'],
        # ---- the medieval set. Derived the same way as everything above, so
        # a new art style gets a castle for free. Stone is deliberately warm
        # rather than grey: cold grey stone under a cold grey sky is a picture
        # of a car park, and the period reads as mud, timber and firelight.
        stone=mix(mix(w, k, 0.28), P['yellow'], 0.12),
        stone2=mix(mix(w, k, 0.42), P['yellow'], 0.10),
        mortar=mix(w, k, 0.50),
        thatch=mix(P['yellow'], P['bark'], 0.52),
        timber=mix(P['bark'], k, 0.24),
        gold=mix(P['yellow'], P['red'], 0.20),
        iron=mix(w, k, 0.60),
        flame=mix(P['yellow'], P['red'], 0.40),
        ember=mix(P['red'], P['yellow'], 0.26),
        mud=mix(P['bark'], P['grassdk'], 0.36),
    )


# ------------------------------------------------------------------- the pen
class Pen:
    """One drawing surface, two art engines behind it.

    Coordinates arrive as fractions - x across the width, y down the height -
    and sizes arrive in `u`, a unit tied to a 16:9-shaped height. That is what
    keeps a chair looking like a chair in the phone cut: sizing off the real
    height would stretch every object when the frame gets tall.

    Nothing above this class knows which engine is running, and nothing below
    it knows what a kitchen is.
    """

    def __init__(self, w, h, P, ink, blocky=False, portrait=False, seed='',
                 zoom=1.0):
        self.w, self.h, self.P, self.ink = w, h, P, ink
        self.blocky = blocky
        self.u = h if not portrait else w * 0.5625
        self.seed = seed
        # How far back the camera is standing. 1.0 is the normal shot; below
        # that every FEATURE of the place - the horizon, the furniture, the
        # buildings - is drawn smaller and nearer the middle of the frame,
        # while the things that FILL the frame (the sky band, the floor, the
        # wall) go on filling it. That is the whole difference between
        # standing further back and shrinking a picture: this way the room
        # gets bigger rather than the photograph getting smaller.
        #
        # Anchored at the middle of the frame, because that is where the eye
        # line is. Anchoring on the floor would pin the floor and squash the
        # room down onto it, which reads as a doll's house.
        self.z = float(zoom)
        self._n = 0
        _bind()
        if blocky:
            self.a = np.zeros((h, w, 3), np.uint8)
            self.im = self.d = None
        else:
            self.im = Image.new('RGB', (w, h), P['white'])
            self.d = ImageDraw.Draw(self.im)
            self.a = None

    @classmethod
    def onto(cls, im, P, ink, seed='', unit=None):
        """A pen aimed at an EXISTING image, for objects drawn live.

        The normal constructor makes its own canvas because it is painting a
        room. This one adopts the frame that is already being drawn, so a
        prop can be put down in front of the room rather than into it - and
        then moved, which the room cannot be.
        """
        _bind()
        p = cls.__new__(cls)
        p.w, p.h = im.size
        p.P, p.ink = P, ink
        p.blocky = False
        p.u = float(unit if unit is not None else p.h)
        p.seed = seed
        p.z = 1.0
        p._n = 0
        p.im = im
        p.d = ImageDraw.Draw(im)
        p.a = None
        return p

    # -- coordinates ------------------------------------------------------
    def X(self, f):
        return (0.5 + (f - 0.5) * self.z) * self.w

    def Y(self, f):
        return (0.5 + (f - 0.5) * self.z) * self.h

    def U(self, f):
        return f * self.u * self.z

    def gy(self, f):
        """Where the ground of this place ends up once the camera has moved.

        The renderer stands its characters on this, so their feet and the
        furniture's feet are on the same floor at any distance.
        """
        return 0.5 + (float(f) - 0.5) * self.z

    def _s(self, tag):
        self._n += 1
        return f"{self.seed}{tag}{self._n}"

    def lw(self):
        return max(1.0, self.w * 0.0035)

    # -- primitives -------------------------------------------------------
    def fill(self, col):
        if self.blocky:
            self.a[:, :] = col
        else:
            self.d.rectangle([0, 0, self.w, self.h], fill=col)
            _rich.surface(self.im, (0, 0, self.w, self.h), col)

    def band(self, y0, y1, col):
        """A horizontal stripe across the whole frame, in pixels."""
        y0, y1 = int(max(0, y0)), int(min(self.h, y1))
        if y1 <= y0:
            return
        if self.blocky:
            self.a[y0:y1, :] = col
        else:
            self.d.rectangle([0, y0, self.w, y1], fill=col)
            if y1-y0 > self.h * .10:
                _rich.surface(self.im, (0, y0, self.w, y1), col)

    def box(self, x0, y0, x1, y1, col, line=True, tag='b'):
        """The workhorse. Pixels in, a rectangle out - wobbled or hard."""
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        if self.blocky:
            x0, y0 = int(round(x0)), int(round(y0))
            w, h = max(1, int(round(x1 - x0))), max(1, int(round(y1 - y0)))
            if line and w > 2 and h > 2:
                _px.outline_rect(self.a, x0, y0, w, h, col, self.ink)
            else:
                _px.rect(self.a, x0, y0, w, h, col)
        elif min(x1 - x0, y1 - y0) < self.w * 0.032:
            # Below about this size the hand-drawn jitter is bigger than the
            # shape it is jittering, and a window turns into a scribble. Small
            # details are drawn flat; the wobble is for things you can see.
            self.d.rectangle([x0, y0, x1, y1], fill=col)
        else:
            _H.wedge(self.d, x0, y0, x1, y1, col,
                     self.lw() if line else 0, self._s(tag))
            # Inset highlights and shade retain the silhouette and ink edge.
            # Restrict to substantial outlined surfaces, not windows or marks.
            if line and min(x1-x0, y1-y0) > self.w * .04:
                pad = max(2, self.lw() * 1.6)
                width = max(1, round(self.lw() * .55))
                self.d.line([(x0+pad,y1-pad),(x0+pad,y0+pad),(x1-pad,y0+pad)],
                            fill=mix(col,self.P['white'],.20),width=width)
                self.d.line([(x1-pad,y0+pad),(x1-pad,y1-pad),(x0+pad,y1-pad)],
                            fill=mix(col,self.P['nightsky'],.16),width=width)

    def poly(self, pts, col, line=True, tag='p'):
        if self.blocky:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            # a polygon has no meaning on a grid this coarse below a few
            # pixels; draw it, then let the outline pass square it off
            self.d_poly_blocky(pts, col, line)
            return xs, ys
        _H.blob(self.d, _H.jpts(list(pts) + [pts[0]], self._s(tag),
                                self.w * 0.004, 3)[:-1],
                col, self.lw() if line else 0, self._s(tag))

    def d_poly_blocky(self, pts, col, line):
        """Scanline-fill a polygon straight into the pixel array."""
        ys = [p[1] for p in pts]
        y0, y1 = int(max(0, min(ys))), int(min(self.h, max(ys) + 1))
        n = len(pts)
        for y in range(y0, y1):
            xs = []
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if (ay <= y < by) or (by <= y < ay):
                    xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                _px.rect(self.a, int(xs[i]), y,
                         max(1, int(xs[i + 1] - xs[i])), 1, col)

    def disc(self, cx, cy, rx, ry, col, line=True, tag='d'):
        if self.blocky:
            _px.disc(self.a, int(cx), int(cy), max(1, int((rx + ry) / 2)), col)
        else:
            _H.blob(self.d, _H.wob_ellipse(cx, cy, rx, ry, self._s(tag)),
                    col, self.lw() if line else 0, self._s(tag))

    def stroke(self, pts, w=None, col=None, tag='s'):
        w = w if w is not None else self.lw()
        col = col if col is not None else self.ink
        if self.blocky:
            for i in range(len(pts) - 1):
                self._pxline(pts[i], pts[i + 1], col, max(1, int(round(w))))
        else:
            _H.stroke(self.d, pts, w, self._s(tag), fill=col)

    def _pxline(self, a, b, col, w):
        (x0, y0), (x1, y1) = a, b
        n = max(1, int(max(abs(x1 - x0), abs(y1 - y0))))
        for i in range(n + 1):
            f = i / n
            _px.rect(self.a, int(x0 + (x1 - x0) * f), int(y0 + (y1 - y0) * f),
                     w, w, col)

    def result(self):
        return Image.fromarray(self.a) if self.blocky else self.im


# horizontal is imported lazily: it imports this module for the shell list, and
# a plain top-level import here would be a cycle.
_H = None


def _bind():
    global _H
    if _H is None:
        import horizontal as _h
        _H = _h
    return _H


# --------------------------------------------------------------------- shells
# The structure of a kind of space. Few, and deliberately so: these are the
# expensive drawings, and everything else is furniture placed against them.
# Each returns the y fraction the floor sits at, so props know where to stand.

def shell_room(pen, sky, night):
    """Four walls seen flat on. The default interior: wall above, floor below."""
    hz = pen.Y(GY) - pen.U(0.30)
    pen.band(0, hz, pen.P['nightwall'] if night else pen.P['wall'])
    pen.band(hz, pen.h, pen.P['nightfloor'] if night else pen.P['floor'])
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw())
    return GY


def shell_box(pen, sky, night):
    """A tight space with no horizon - a lift, an airlock, a cockpit.

    What sells it is that the walls converge slightly and the ceiling is in
    shot. You are inside something small, not standing in front of a wall.
    """
    P = pen.P
    wall = P['nightwall'] if night else P['wall']
    pen.fill(shade(wall, 0.82))
    fl = pen.Y(GY)
    ce = pen.U(0.16)
    inset = pen.w * 0.10
    pen.poly([(0, 0), (pen.w, 0), (pen.w - inset, ce), (inset, ce)],
             shade(wall, 0.62), tag='ceil')          # ceiling
    pen.poly([(inset, ce), (pen.w - inset, ce), (pen.w, fl), (0, fl)],
             wall, tag='back')                        # back wall
    pen.band(fl, pen.h, shade(P['nightfloor'] if night else P['floor'], 0.94))
    pen.stroke([(0, fl), (pen.w, fl)], pen.lw())
    # the two side walls, as slivers, so the box has depth at the edges
    pen.poly([(0, 0), (inset, ce), (0, fl)], shade(wall, 0.70), tag='lw')
    pen.poly([(pen.w, 0), (pen.w - inset, ce), (pen.w, fl)],
             shade(wall, 0.70), tag='rw')
    return GY


def shell_aisle(pen, sky, night):
    """Parallel lines running away from the camera.

    A supermarket, a corridor, a train, a tunnel. One-point perspective with
    the vanishing point a little above the floor - the single cheapest way to
    make a flat engine feel like it has depth.
    """
    P = pen.P
    wall = P['nightwall'] if night else P['wall']
    floor = P['nightfloor'] if night else P['floor']
    # The vanishing point sits just above the floor line, not up in the middle
    # of the frame: put it high and the ceiling opens into a huge dark wedge
    # that swallows the shot and leaves nowhere to stand a character.
    vx, vy = pen.w * 0.5, pen.Y(GY) - pen.U(0.30)
    # In the phone cut the frame is far taller than a 16:9 unit, so a
    # vanishing point measured DOWN from the ground line in units lands almost
    # on the floor - and the ceiling wedge above it opens out until it covers
    # most of the picture as two pale slabs. This is the long-standing hallway
    # bug. Landscape is untouched, deliberately: the number is right there and
    # every existing wide render depends on it.
    tall = pen.h > pen.w
    if tall:
        vy = min(vy, pen.h * 0.56)
    fw, fh = pen.w * 0.11, pen.U(0.26)
    ceil = pen.U(0.10)                      # the ceiling only owns the top tenth
    if tall:
        # and the far end has to be WIDER in the phone cut, for the same
        # reason: a narrow opening in a very tall frame turns the two side
        # walls into enormous pale slabs and the corridor stops reading as a
        # corridor at all. A bigger hole and a deeper ceiling band put the
        # wedges back to the shallow angle the wide cut has always had.
        fw, fh = pen.w * 0.26, pen.U(0.40)
        ceil = pen.h * 0.16
    ftop, fbot = vy - fh * 0.55, vy + fh * 0.45

    pen.fill(wall)
    pen.poly([(0, 0), (pen.w, 0), (pen.w, ceil), (0, ceil)],
             shade(wall, 0.74), line=False, tag='cl0')
    pen.poly([(0, ceil), (vx - fw, ftop), (vx + fw, ftop), (pen.w, ceil)],
             shade(wall, 0.84), line=False, tag='cl')
    pen.poly([(0, pen.h), (vx - fw, fbot), (vx + fw, fbot), (pen.w, pen.h)],
             floor, line=False, tag='fl')
    pen.box(vx - fw, ftop, vx + fw, fbot, shade(wall, 0.92), tag='far')

    # the receding lines. Floor seams read as depth; a matching pair up in the
    # ceiling doubles the effect for the price of two more strokes.
    for f in (0.0, 0.22, 0.78, 1.0):
        pen.stroke([(pen.w * f, pen.h), (vx + (f - 0.5) * fw * 2, fbot)],
                   pen.lw() * 0.7, col=shade(floor, 0.70))
        pen.stroke([(pen.w * f, ceil), (vx + (f - 0.5) * fw * 2, ftop)],
                   pen.lw() * 0.6, col=shade(wall, 0.66))
    pen.stroke([(0, ceil), (pen.w, ceil)], pen.lw() * 0.7, col=shade(wall, 0.6))
    return GY


def shell_land(pen, sky, night):
    """Open ground under an open sky. Everything outdoors and flat."""
    P = pen.P
    hz = pen.Y(0.52 if pen.h <= pen.w else 0.40)
    pen.band(0, hz, P['nightsky'] if night else (sky or P['sky']))
    pen.band(hz, pen.h, P['grassdk'] if night else P['grass'])
    pen.band(hz, hz + pen.U(0.02), P['grass2'])
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw() * 0.8,
               col=shade(P['grassdk'], 0.9))
    return 0.88


def shell_street(pen, sky, night):
    """Buildings down both sides, road up the middle, sky in the gap.

    The blocks are deliberately plain: a street reads from its silhouette and
    its window lights, and detailing every facade at this scale turns to noise.
    """
    P = pen.P
    hz = pen.Y(0.50)
    pen.band(0, hz, P['nightsky'] if night else (sky or P['sky']))
    pen.band(hz, pen.h, P['road'])
    r = _rng(pen.seed + 'street')
    # Blocks down each side with the middle third left open. Tiling buildings
    # right across the frame closes the street off and reads as a wall; the gap
    # is what makes it a street you could walk down.
    for side in (-1, 1):
        edge = pen.w * (0.34 if side < 0 else 0.66)
        x = edge
        for i in range(4):
            bw = pen.w * r.uniform(0.11, 0.20)
            bh = pen.U(r.uniform(0.34, 0.66))
            xa = x - bw if side < 0 else x
            xb = xa + bw
            x = xa if side < 0 else xb
            col = shade(P['brick'] if i % 2 else P['concrete'],
                        0.86 if night else 1.0)
            pen.box(xa, hz - bh, xb, hz + pen.U(0.03), col, tag=f'bl{side}{i}')
            rows = max(1, int(bh / pen.U(0.11)))
            for wy in range(rows):
                for wx in range(3):
                    px = xa + bw * (0.16 + wx * 0.28)
                    py = hz - bh + pen.U(0.055) + wy * pen.U(0.11)
                    if py + pen.U(0.05) > hz - pen.U(0.02):
                        continue
                    lit = night and r.random() < 0.45
                    pen.box(px, py, px + bw * 0.17, py + pen.U(0.05),
                            P['yellow'] if lit else P['glass'],
                            line=False, tag='win')
    pen.band(hz, hz + pen.U(0.02), P['kerb'])
    # Centre line. Drawn as flat blocks, not wobbled boxes: at this size the
    # hand-drawn jitter is bigger than the dash and turns it into a scribble.
    for i in range(8):
        f = (i + 0.5) / 8.0
        y = hz + (pen.h - hz) * f ** 1.7
        ln = pen.w * (0.008 + 0.022 * f)
        th = max(1.0, pen.U(0.004 + 0.012 * f))
        if pen.blocky:
            _px.rect(pen.a, int(pen.w * .5 - ln), int(y),
                     max(1, int(ln * 2)), max(1, int(th)), P['yellow'])
        else:
            pen.d.rectangle([pen.w * .5 - ln, y, pen.w * .5 + ln, y + th],
                            fill=P['yellow'])
    return 0.90


def shell_cave(pen, sky, night):
    """Rock closing in from above. Irregular, because nothing underground is
    straight - and that irregularity is the entire read."""
    P = pen.P
    # Rock, not shadow. The first cut filled the frame with near-black and the
    # characters had nothing to stand against; a cave should be dim, not unlit.
    deep = mix(P['rock'], P['nightsky'], 0.30)
    r = _rng(pen.seed + 'cave')
    pen.fill(shade(deep, 0.78))
    # A lit far wall, so there is something behind the character rather than a
    # void. Its top edge is broken up - a clean trapezoid back there reads as a
    # painted flat, which is the opposite of what a cave should feel like.
    wall = [(pen.w * .06, pen.Y(GY))]
    x = pen.w * .06
    while x < pen.w * .94:
        x += pen.w * r.uniform(0.08, 0.17)
        wall.append((min(x, pen.w * .94), pen.Y(r.uniform(0.22, 0.40))))
    wall.append((pen.w * .94, pen.Y(GY)))
    pen.poly(wall, shade(deep, 0.96), line=False, tag='backwall')
    for i in range(9):                       # boulders against the far wall
        bx = r.uniform(pen.w * .05, pen.w * .95)
        br = pen.U(r.uniform(0.02, 0.055))
        pen.disc(bx, pen.Y(GY) - br * 0.3, br, br * 0.8,
                 shade(P['rock'], r.uniform(0.72, 1.0)), tag=f'bo{i}')
    pts = [(pen.w, pen.U(0.02))]
    x = pen.w
    while x > 0:
        x -= pen.w * r.uniform(0.06, 0.14)
        pts.append((x, pen.U(r.uniform(0.03, 0.19))))
    pts.append((0, pen.U(0.02)))
    pen.poly([(0, 0), (pen.w, 0)] + pts, shade(P['rock'], 0.80), tag='ceil')
    fl = pen.Y(GY)
    gp = [(0, pen.h), (0, fl)]
    x = 0.0
    while x < pen.w:
        x += pen.w * r.uniform(0.07, 0.16)
        gp.append((x, fl + pen.U(r.uniform(-0.03, 0.02))))
    gp += [(pen.w, fl), (pen.w, pen.h)]
    pen.poly(gp, P['rock'], tag='floor')
    for i in range(6):                       # stalactites
        x = r.uniform(0, pen.w)
        ln = pen.U(r.uniform(0.05, 0.16))
        wd = pen.w * r.uniform(0.008, 0.020)
        y = pen.U(0.04)
        pen.poly([(x - wd, y), (x + wd, y), (x, y + ln)],
                 shade(P['rock'], 0.64), tag=f'stal{i}')
    return GY


def shell_space(pen, sky, night):
    """Stars, and nothing else. The ground, if there is any, is a prop."""
    P = pen.P
    pen.fill(P['space'])
    r = _rng(pen.seed + 'stars')
    n = int(pen.w * pen.h / (760 if not pen.blocky else 220))
    for i in range(n):
        x, y = r.uniform(0, pen.w), r.uniform(0, pen.h)
        b = r.random()
        s = max(1, pen.w * (0.0012 if b < 0.8 else 0.0026))
        col = shade(P['star'], 0.55 + 0.45 * b)
        if pen.blocky:
            _px.rect(pen.a, int(x), int(y), int(s), int(s), col)
        else:
            pen.d.ellipse([x, y, x + s, y + s], fill=col)
    # one faint band of milky way, so the field is not evenly random
    for i in range(int(n * 0.5)):
        x = r.uniform(0, pen.w)
        y = pen.h * 0.30 + (x / pen.w) * pen.h * 0.22 + r.gauss(0, pen.h * .07)
        sz = max(1, pen.w * 0.0014)
        col = shade(P['star'], 0.30 + 0.30 * r.random())
        if pen.blocky:
            _px.rect(pen.a, int(x), int(y), int(sz), int(sz), col)
        else:
            pen.d.ellipse([x, y, x + sz, y + sz], fill=col)
    return 0.99


def shell_sky(pen, sky, night):
    """Seen from high up: a lot of air, a far horizon, cloud below the eye."""
    P = pen.P
    hz = pen.Y(0.66)
    top = P['nightsky'] if night else (sky or P['sky'])
    for i in range(24):                       # a graded sky, banded
        y0 = pen.h * 0.0 + (hz / 24) * i
        pen.band(y0, y0 + hz / 24 + 1, mix(shade(top, 0.72), top, i / 23.0))
    pen.band(hz, pen.h, mix(top, P['white'], 0.30))
    r = _rng(pen.seed + 'cloud')
    for i in range(7):
        x = r.uniform(0, pen.w)
        y = hz + pen.U(r.uniform(0.02, 0.26))
        rx = pen.w * r.uniform(0.08, 0.22)
        pen.disc(x, y, rx, rx * 0.22, P['white'], line=False, tag=f'cl{i}')
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw() * 0.8, col=shade(top, 0.7))
    return 0.97


def shell_water(pen, sky, night):
    """Below the surface. Light coming down from above, ground far below."""
    P = pen.P
    deep = mix(P['water'], (10, 30, 48), 0.55)
    for i in range(20):
        y0 = pen.h * i / 20.0
        pen.band(y0, y0 + pen.h / 20 + 1, mix(P['water'], deep, i / 19.0))
    r = _rng(pen.seed + 'caust')
    # Light shafts, drawn faint and fading out before the floor. The first cut
    # ran them at full strength all the way down and they read as pillars.
    lay = Image.new('RGB', (pen.w, pen.h), (0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for i in range(9):
        x = r.uniform(-pen.w * .1, pen.w)
        wd = pen.w * r.uniform(0.012, 0.032)
        ld.polygon([(x, 0), (x + wd, 0), (x + wd * 2.4, pen.Y(0.62)),
                    (x + wd * 1.1, pen.Y(0.62))], fill=(255, 255, 255))
    m = np.asarray(lay.convert('L'), np.float32) / 255.0
    m *= np.clip(1.0 - np.linspace(0, 1, pen.h) ** 0.8, 0, 1)[:, None]
    m *= 0.30 if not pen.blocky else 0.24
    if pen.blocky:
        m = np.round(m * 3) / 3
        base = pen.a.astype(np.float32)
        pen.a[:] = np.clip(base + (np.array(P['white'], np.float32) - base)
                           * m[..., None], 0, 255).astype(np.uint8)
    else:
        base = np.asarray(pen.im, np.float32)
        pen.im = Image.fromarray(np.clip(
            base + (np.array(P['white'], np.float32) - base) * m[..., None],
            0, 255).astype(np.uint8))
        pen.d = ImageDraw.Draw(pen.im)
    pen.band(pen.Y(GY), pen.h, mix(P['sand'], deep, 0.45))
    return GY


def _jungle_greens(P, night):
    """The four greens a rainforest is made of, darkest first.

    Taken as a family off one hue rather than picked separately, so the
    canopy, the far trees, the near leaves and the floor read as one place
    lit by one source instead of four things that happen to be green.
    """
    deep = mix(P['leaf'], (14, 26, 18), 0.62)
    mid = mix(P['leaf'], (18, 34, 22), 0.34)
    near = mix(P['leaf'], P['grassdk'], 0.35)
    floor = mix(P['bark'], (20, 30, 20), 0.42)
    if night:
        deep = mix(deep, (8, 12, 26), 0.62)
        mid = mix(mid, (10, 16, 32), 0.58)
        near = mix(near, (12, 18, 34), 0.50)
        floor = mix(floor, (10, 14, 30), 0.55)
    return deep, mid, near, floor


def shell_jungle(pen, sky, night):
    """Inside it. Closed overhead, closed a few metres away on every side.

    Built back to front in four planes - canopy, far trunks, near trunks,
    floor - because depth in a flat drawing is entirely a matter of things
    overlapping and losing contrast as they go back. Each plane is blended
    further toward the canopy colour than the one in front of it, which is
    the cheapest and most convincing haze there is.

    The middle of the frame is left comparatively open on purpose. This is a
    place somebody stands in, and the trunk that lands across a character's
    face is worth more care than the whole rest of the drawing.
    """
    deep, mid, near, floor = _jungle_greens(pen.P, night)
    r = _rng(pen.seed + 'jungle')
    gy = 0.88
    pen.fill(mid)
    # 2. the floor, and the leaf litter on it
    pen.band(pen.Y(gy), pen.h, floor)
    for i in range(22):
        x = r.uniform(0, pen.w)
        y = pen.Y(gy) + (pen.h - pen.Y(gy)) * r.uniform(0.02, 0.96)
        w_ = pen.U(r.uniform(0.012, 0.030))
        pen.disc(x, y, w_, w_ * 0.34,
                 shade(floor, r.uniform(0.82, 1.18)), line=False,
                 tag='lit%d' % i)
    # 3. far trunks. Evenly spaced and evenly wide was the mistake: it came
    #    out as wallpaper - a set of vertical stripes rather than a place
    #    with depth. They are now clustered, leaned, and drawn at three
    #    distances, each further one blended harder into the haze.
    for i in range(15):
        f = r.random()                       # how far back this one stands
        x = pen.w * r.uniform(-0.02, 1.02)
        wd = pen.U(0.007 + 0.016 * (1.0 - f))
        lean = r.uniform(-1, 1) * pen.U(0.035) * f
        col = mix(mix(pen.P['bark'], deep, 0.42 + 0.44 * f), mid, 0.18 * f)
        top = pen.Y(0.06) * r.uniform(0.2, 1.0)
        bot = pen.Y(gy) - pen.U(0.02) * r.uniform(0.2, 2.4)
        pen.poly([(x - wd + lean, top), (x + wd + lean, top),
                  (x + wd, bot), (x - wd, bot)],
                 col, line=False, tag='ftr%d' % i)
    # 4. the near trunks. Three, big, out of frame at the top, and placed off
    #    to the sides - one of them a buttress, which is the single detail
    #    that says rainforest rather than wood.
    for k, (fx, wd, butt) in enumerate(((0.10, 0.055, True),
                                        (0.93, 0.048, False),
                                        (0.66, 0.030, False))):
        x = pen.X(fx)
        w_ = pen.U(wd)
        bark = mix(pen.P['bark'], deep, 0.28)
        pen.box(x - w_, -pen.U(0.05), x + w_, pen.Y(gy) + pen.U(0.01),
                bark, tag='ntr%d' % k)
        # a lit edge down one side, so a trunk is round rather than a plank
        pen.box(x - w_, -pen.U(0.05), x - w_ * 0.52, pen.Y(gy),
                shade(bark, 1.22), line=False, tag='ntrl%d' % k)
        if butt:
            # Buttress roots. A rainforest giant stands on fins, not on a
            # stump, because the soil is too thin to root into.
            for sgn in (-1, 1):
                pen.poly([(x + sgn * w_ * 0.9, pen.Y(gy) - pen.U(0.22)),
                          (x + sgn * w_ * 3.1, pen.Y(gy) + pen.U(0.01)),
                          (x + sgn * w_ * 0.9, pen.Y(gy) + pen.U(0.01))],
                         bark, tag='but%d' % sgn)
    # 4b. the roof, drawn HERE - after the trunks, before the vines. It went
    #     in first originally, which put every trunk in front of it, and a
    #     canopy you can see the trees passing through is not a canopy. Going
    #     over them is what makes it a lid: the trunks vanish into it, which
    #     is exactly what happens when you stand in one and look up.
    lid = pen.Y(0.26)
    pen.band(0, lid * 0.70, deep)
    for i in range(11):
        cx = pen.w * (-0.06 + i * 0.115) + r.uniform(-1, 1) * pen.U(0.03)
        pen.disc(cx, lid * 0.66 + r.uniform(-1, 1) * pen.U(0.045),
                 pen.U(r.uniform(0.12, 0.19)), pen.U(r.uniform(0.06, 0.11)),
                 deep, line=False, tag='cnp%d' % i)
    # a second, lighter layer of leaves hanging below the lid, so the roof
    # has a thickness rather than an edge
    for i in range(9):
        cx = pen.w * r.uniform(-0.05, 1.05)
        pen.disc(cx, lid * r.uniform(0.72, 1.05),
                 pen.U(r.uniform(0.05, 0.11)), pen.U(r.uniform(0.025, 0.055)),
                 mix(deep, near, 0.30), line=False, tag='cnq%d' % i)
    # 4c. one shaft of light coming through a gap. A rainforest floor is not
    #     evenly dim - it is dark with occasional columns, and the column is
    #     what tells you there is a roof a long way overhead.
    if not night:
        sx = pen.X(0.42)
        pen.poly([(sx - pen.U(0.03), lid * 0.9),
                  (sx + pen.U(0.03), lid * 0.9),
                  (sx + pen.U(0.13), pen.Y(gy)),
                  (sx - pen.U(0.10), pen.Y(gy))],
                 mix(mid, pen.P['white'], 0.13), line=False, tag='shaft')
    # 5. vines. Drawn last and over everything, because a creeper hangs in
    #    FRONT of the tree it is strangling, and a few of them crossing the
    #    frame is what stops the picture being a diagram of a forest.
    for i in range(7):
        x = r.uniform(0, pen.w)
        ln = pen.Y(gy) * r.uniform(0.35, 0.92)
        pts = [(x, 0)]
        for j in range(1, 6):
            pts.append((x + r.uniform(-1, 1) * pen.U(0.035),
                        ln * j / 5.0))
        pen.stroke(pts, pen.lw() * r.uniform(0.7, 1.5),
                   col=mix(pen.P['bark'], deep, 0.45), tag='vine%d' % i)
    # 6. undergrowth across the bottom, in front of the feet. The character
    #    stands at gy and this comes UP over that line deliberately - being
    #    knee deep in it is most of what the place is.
    for i in range(24):
        x = r.uniform(-pen.w * 0.05, pen.w * 1.05)
        y = pen.Y(gy) + pen.U(r.uniform(-0.01, 0.06))
        # Knee deep, not ankle deep. The first pass drew a lawn, and being
        # waist high in it is most of why walking out of one takes eleven
        # days rather than two.
        h_ = pen.U(r.uniform(0.09, 0.010 + 0.19))
        for b in range(3):
            aa = -0.9 + b * 0.9
            pen.stroke([(x, y), (x + h_ * aa * 0.5, y - h_ * 0.75),
                        (x + h_ * aa, y - h_ * 0.95)],
                       pen.lw() * 1.3, col=shade(near, r.uniform(0.8, 1.2)),
                       tag='ug%d%d' % (i, b))
    return gy


def shell_creek(pen, sky, night):
    """A shallow watercourse with the forest closing over it.

    The thing the existing `riverbank` cannot do: the water is at GROUND
    LEVEL, across the middle of the frame, so somebody can be standing in it
    rather than beside it. That is the entire difference between a shot of a
    river and a shot of somebody wading down one.

    A creek in a forest is also the only place light reaches the floor, so
    this is the bright one - which matters more than it sounds, because after
    several shots under a closed canopy the eye reads the opening itself as
    relief.
    """
    deep, mid, near, floor = _jungle_greens(pen.P, night)
    r = _rng(pen.seed + 'creek')
    gy = 0.90
    pen.fill(mid)
    # the slot of sky the creek cuts through the canopy
    slot = mix(pen.P['sky'], pen.P['white'], 0.30) if not night else \
        mix(pen.P['nightsky'], (0, 0, 0), 0.25)
    pen.band(0, pen.Y(0.16), slot)
    for i in range(8):
        cx = pen.w * (-0.05 + i * 0.15)
        pen.disc(cx, pen.Y(0.17), pen.U(r.uniform(0.10, 0.16)),
                 pen.U(r.uniform(0.05, 0.09)), deep, line=False,
                 tag='ccn%d' % i)
    # the banks, coming in from both sides and meeting the water
    # At night the water goes almost all the way to the sky it is
    # reflecting. Blending it only part way left a brightly lit creek
    # under a dark sky, which is the one combination that cannot happen:
    # water has no colour of its own, it only has the sky's.
    wet = mix(pen.P['water'], mid, 0.34) if not night else \
        mix(mix(pen.P['water'], pen.P['nightsky'], 0.72), mid, 0.30)
    pen.band(pen.Y(0.30), pen.Y(gy), mix(near, mid, 0.35))
    # The water itself. Narrow at the top and wide at the bottom - that
    # perspective is what makes it a channel running away from the camera
    # instead of a blue rectangle.
    top, bot = pen.Y(0.44), pen.h
    pen.poly([(pen.X(0.40), top), (pen.X(0.60), top),
              (pen.X(1.28), bot), (pen.X(-0.28), bot)],
             wet, line=False, tag='wat')
    # stones, biggest and darkest nearest
    for i in range(18):
        f = r.uniform(0.0, 1.0)
        y = top + (bot - top) * (f ** 0.75)
        spread = 0.10 + 0.68 * ((y - top) / max(1.0, bot - top))
        x = pen.X(0.5 + r.uniform(-1, 1) * spread)
        rr = pen.U(0.006 + 0.030 * ((y - top) / max(1.0, bot - top)))
        pen.disc(x, y, rr, rr * 0.62,
                 shade(mix(pen.P['bark'], pen.P['white'], 0.30),
                       r.uniform(0.76, 1.14)),
                 line=False, tag='stn%d' % i)
    # the light on the water, drawn as broken horizontals rather than a sheen
    for i in range(10):
        y = top + (bot - top) * r.uniform(0.05, 0.98)
        wd = pen.w * r.uniform(0.03, 0.13) * (0.3 + (y - top) / (bot - top))
        x = pen.X(0.5 + r.uniform(-0.5, 0.5) *
                  (0.2 + 0.7 * ((y - top) / max(1.0, bot - top))))
        pen.stroke([(x - wd, y), (x + wd, y)], pen.lw() * 1.1,
                   col=mix(wet, pen.P['white'] if not night
                           else pen.P['nightsky'],
                           0.45 if not night else 0.30),
                   tag='rip%d' % i)
    # trunks either side, and a few leaning in over the gap
    for k, fx in enumerate((0.04, 0.15, 0.85, 0.97)):
        wd = pen.U(0.020 + 0.018 * (k % 2))
        x = pen.X(fx)
        pen.box(x - wd, -pen.U(0.04), x + wd, pen.Y(0.86),
                mix(pen.P['bark'], deep, 0.34), tag='ctr%d' % k)
    for i in range(9):
        x = r.uniform(0, pen.w)
        y = pen.Y(0.32) + r.uniform(-1, 1) * pen.U(0.06)
        h_ = pen.U(r.uniform(0.05, 0.10))
        pen.disc(x, y, h_, h_ * 0.42, shade(near, r.uniform(0.85, 1.1)),
                 line=False, tag='cfn%d' % i)
    return gy


def shell_cabin(pen, sky, night):
    """Inside an airliner, looking down the aisle.

    Built rather than borrowed. The first version stood the seats in the
    `aisle` shell, which is a supermarket - straight walls, flat ceiling, a
    wall at the end - and the result read as a corridor with furniture in it.
    A cabin is none of those things. It is a TUBE: the walls curve in
    overhead and meet, the windows sit in that curve rather than on a flat
    wall, and the bins hang off it. That curve is the entire silhouette and
    nothing else in the picture matters half as much.
    """
    P = pen.P
    r = _rng(pen.seed + 'cabin')
    gy = 0.90
    wall = mix(P['wall'], P['white'], 0.30) if not night else \
        mix(P['nightwall'], (0, 0, 0), 0.25)
    roof = shade(wall, 0.90)
    pen.fill(wall)
    # the roof of the tube, as a shallow arch across the top
    pen.poly([(0, 0), (pen.w, 0), (pen.w, pen.Y(0.10)),
              (pen.w * 0.72, pen.Y(0.20)), (pen.w * 0.28, pen.Y(0.20)),
              (0, pen.Y(0.10))], roof, line=False, tag='roof')
    # The vanishing point, a long way down. Perspective is doing all the work
    # here: two lines converging is what makes a box into a fuselage.
    vx, vy = pen.X(0.5), pen.Y(0.46)
    for sgn in (-1, 1):
        # the side wall, curving in as it goes back
        pen.poly([(pen.X(0.5 + sgn * 0.62), pen.h),
                  (pen.X(0.5 + sgn * 0.62), pen.Y(0.04)),
                  (vx + sgn * pen.w * 0.10, vy - pen.U(0.06)),
                  (vx + sgn * pen.w * 0.10, vy + pen.U(0.10))],
                 shade(wall, 0.94 if sgn < 0 else 1.04), line=False,
                 tag='sw%d' % sgn)
        # overhead bins: a long slab running back, tapering to the vanishing
        # point. Their underside is the darkest thing up there.
        pen.poly([(pen.X(0.5 + sgn * 0.66), pen.Y(0.08)),
                  (pen.X(0.5 + sgn * 0.66), pen.Y(0.24)),
                  (vx + sgn * pen.w * 0.11, vy - pen.U(0.02)),
                  (vx + sgn * pen.w * 0.11, vy - pen.U(0.09))],
                 shade(wall, 0.86), tag='bin%d' % sgn)
        # windows, shrinking and converging - five of them, and the shrinking
        # is what sells the length of the aircraft
        for i in range(5):
            f = i / 5.0
            cx = pen.X(0.5 + sgn * (0.60 - 0.48 * f))
            cy = vy + (pen.Y(0.40) - vy) * (1.0 - f) + pen.U(0.02)
            ww = pen.U(0.055 * (1.0 - 0.72 * f))
            pen.box(cx - ww, cy - ww * 1.25, cx + ww, cy + ww * 1.25,
                    mix(P['sky'], P['white'], 0.45) if not night
                    else mix(P['nightsky'], (0, 0, 0), 0.35),
                    tag='win%d%d' % (sgn, i))
    # the floor and the aisle carpet running to the vanishing point
    pen.band(pen.Y(gy) - pen.U(0.02), pen.h, shade(wall, 0.80))
    pen.poly([(pen.X(0.30), pen.h), (pen.X(0.70), pen.h),
              (vx + pen.w * 0.03, vy + pen.U(0.10)),
              (vx - pen.w * 0.03, vy + pen.U(0.10))],
             shade(mix(wall, P['cloth2'], 0.30), 0.86), line=False,
             tag='aisle')
    # Rows of seat backs receding. Drawn far to near so the near ones overlap
    # the far ones, which is the only reason a row of anything reads as deep.
    for i in range(7):
        f = 1.0 - i / 7.0
        # Where the floor is at THIS depth. Seats drawn at a fraction of the
        # frame floated: a seat six rows back is not lower down the picture,
        # it is nearer the vanishing point, and its feet have to be on the
        # floor that is also converging there.
        cy = vy + (pen.Y(gy) - vy) * (0.10 + 0.90 * (f ** 1.6))
        sc = 0.10 + 0.72 * (f ** 1.6)
        # One BANK per side, not loose seats. An airliner row is three seats
        # bolted together into a single block with two seams in it, and
        # drawing them as separate boxes with air between them was most of
        # why the first version read as scattered furniture.
        for sgn in (-1, 1):
            inner = pen.X(0.5 + sgn * (0.055 + 0.085 * sc))
            outer = pen.X(0.5 + sgn * (0.055 + 0.56 * sc))
            # Tall enough to be a seat BACK. At the first height they
            # read as shelves, which is what a row of low rectangles is.
            sh = pen.U(0.150 * sc + 0.022)
            body = shade(P['cloth'], 0.70 + 0.14 * f)
            pen.box(inner, cy - sh, outer, cy, body, tag='st')
            # the headrest band along the top, and the seams between seats
            pen.box(inner, cy - sh, outer, cy - sh * 0.74,
                    shade(P['cloth'], 0.52), line=False, tag='stt')
            for k in (1, 2):
                sx = inner + (outer - inner) * k / 3.0
                pen.stroke([(sx, cy - sh * 0.96), (sx, cy - sh * 0.06)],
                           pen.lw() * 0.8, col=shade(P['cloth'], 0.50),
                           tag='sts%d' % k)
    return gy


def shell_canopy(pen, sky, night):
    """From above. The shot where the search plane cannot see her.

    Nothing but treetops, to every edge, with no gap and no scale. It is the
    one picture in this story that has to be BORING - a forest from the air
    is featureless, and that featurelessness is the reason eleven days
    happened. A dramatic version of this shot would argue against the line
    it is under.
    """
    deep, mid, near, floor = _jungle_greens(pen.P, night)
    r = _rng(pen.seed + 'canopy')
    pen.fill(mix(deep, mid, 0.45))
    # crowns, drawn far to near, each one a cluster of discs so no two are
    # the same shape and none of them is a circle
    n = 150
    for i in range(n):
        f = i / float(n - 1)
        y = pen.h * (0.02 + 0.98 * (f ** 0.85))
        x = r.uniform(-pen.w * 0.06, pen.w * 1.06)
        rr = pen.U(0.020 + 0.075 * f)
        base = mix(mix(deep, near, f), mid, 0.30)
        col = shade(base, r.uniform(0.80, 1.20))
        # Each crown gets its own shadow first, thrown down and to one side.
        # Without it this was green blobs on green - a texture swatch, not a
        # forest. A tree from the air is a ball of leaves with a dark hole
        # beside it where the next tree's light does not reach, and that hole
        # is the only thing in the picture carrying the third dimension.
        pen.disc(x + rr * 0.34, y + rr * 0.30, rr * 1.02, rr * 0.74,
                 shade(base, 0.52), line=False, tag='crs%d' % i)
        for b in range(3):
            pen.disc(x + r.uniform(-1, 1) * rr * 0.55,
                     y + r.uniform(-1, 1) * rr * 0.40,
                     rr * r.uniform(0.55, 1.0), rr * r.uniform(0.45, 0.82),
                     col, line=False, tag='cr%d%d' % (i, b))
        # and a highlight on the side the sun is on, small and only on some
        if r.random() < 0.55:
            pen.disc(x - rr * 0.30, y - rr * 0.28, rr * 0.42, rr * 0.30,
                     shade(col, 1.26), line=False, tag='crh%d' % i)
    # a thin haze from the top down - air, seen through, at a kilometre
    # A thin haze at the top - air, seen through, at a kilometre. Two solid
    # bands was the first attempt and it drew a grey stripe across the top of
    # the frame, which reads as a fault rather than as distance. It has to
    # FADE, so it is a run of bands each blended a little less than the last.
    haze = mix(mid, pen.P['white'], 0.55) if not night else \
        mix(mid, pen.P['nightsky'], 0.60)
    n2 = 14
    for i in range(n2):
        f = 1.0 - i / float(n2)
        y0 = pen.h * i / (n2 * 2.4)
        if pen.blocky:
            band = pen.a[int(y0):int(y0 + pen.h / (n2 * 2.4)) + 1, :]
        else:
            band = None
        col = mix(mix(deep, near, 0.2), haze, 0.40 * f * f)
        pen.band(y0, y0 + pen.h / (n2 * 2.4) + 1, col)
    return 0.98


def shell_flat(pen, sky, night):
    """Nothing at all, and a line to stand on.

    The explanatory background: one warm field and one ground line, so a
    diagram or a pair of figures has somewhere to be without a room round
    them implying a place the script never went to.
    """
    P = pen.P
    gy = 0.86
    pen.fill(P['nightwall'] if night else P['paper'])
    pen.stroke([(0, pen.Y(gy)), (pen.w, pen.Y(gy))], pen.lw() * 0.9,
               col=shade(P['grassdk'] if not night else P['nightfloor'], 0.95))
    return gy


SHELLS = {
    'flat': shell_flat,
    'room': shell_room, 'box': shell_box, 'aisle': shell_aisle,
    'land': shell_land, 'street': shell_street, 'cave': shell_cave,
    'space': shell_space, 'sky': shell_sky, 'water': shell_water,
    'jungle': shell_jungle, 'creek': shell_creek, 'canopy': shell_canopy,
    'cabin': shell_cabin,
}


def _rng(seed):
    import random
    return random.Random(seed)


def shell_beach(pen, sky, night):
    """Sand, a curved shoreline and sea in the corner.

    The curve is the whole point. Everything else in this engine is horizontal
    bands, and horizontal bands read as a backdrop; one sweeping edge across
    the frame reads as a place you could walk into. It costs one polygon.
    """
    P = pen.P
    hz = pen.Y(0.42)
    top = P['nightsky'] if night else (sky or mix(P['yellow'], P['white'], 0.30))
    for i in range(18):                       # graded sky, banded not smooth
        y0 = hz * i / 18.0
        pen.band(y0, y0 + hz / 18 + 1, mix(shade(top, 0.90), top, i / 17.0))
    pen.band(hz, pen.h, P['sand'])

    # the sea, as a curve sweeping in from one side
    sea = mix(P['water'], (10, 70, 110), 0.45 if not night else 0.70)
    pts = [(pen.w, hz)]
    for i in range(13):
        f = i / 12.0
        x = pen.w * (1.02 - 0.44 * f ** 1.7)
        y = hz + (pen.h - hz) * f
        pts.append((x, y))
    pts += [(pen.w, pen.h)]
    pen.poly(pts, sea, line=False, tag='sea')

    foam = [(x - pen.w * 0.012, y) for (x, y) in pts[1:-1]]
    pen.stroke(foam, pen.lw() * 2.4, col=P['white'])
    pen.stroke([(x - pen.w * 0.020, y) for (x, y) in pts[1:-1]],
               pen.lw() * 1.0, col=shade(P['white'], 0.94))

    # ripple marks in the water and scuff marks in the sand: the texture that
    # stops a big flat area reading as unfinished
    r = _rng(pen.seed + 'beach')
    for i in range(22):
        f = r.uniform(0.05, 0.98)
        y = hz + (pen.h - hz) * f
        edge = pen.w * (1.02 - 0.44 * f ** 1.7)
        x = r.uniform(edge + pen.w * 0.02, pen.w)
        ln = pen.w * r.uniform(0.015, 0.05)
        pen.stroke([(x, y), (x + ln, y)], pen.lw() * 0.8,
                   col=mix(sea, P['white'], 0.30))
    for i in range(26):
        f = r.uniform(0.02, 0.99)
        y = hz + (pen.h - hz) * f
        edge = pen.w * (1.02 - 0.44 * f ** 1.7)
        x = r.uniform(0, max(pen.w * 0.02, edge - pen.w * 0.06))
        ln = pen.w * r.uniform(0.006, 0.020)
        pen.stroke([(x, y), (x + ln, y - ln * 0.2)], pen.lw() * 0.7,
                   col=shade(P['sand'], 0.88))
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw() * 0.9, col=shade(P['sand'], 0.86))
    return 0.86


SHELLS['beach'] = shell_beach


# ------------------------------------------------------------ medieval shells
# Two, and both of them are stone. A castle, a dungeon, a church and a great
# hall are all the same material and all the same problem: a flat wall colour
# reads as a modern room with the lights off. What makes stone read as stone is
# the COURSES - staggered blocks, drawn as seams rather than as outlined boxes,
# because an outlined box is a brick sitting on a wall and a seam is a wall
# made of bricks.

def _courses(pen, y0, y1, col, rows=9, seed='co'):
    """Staggered block seams over a filled band. The one drawing that turns a
    coloured rectangle into masonry."""
    if y1 <= y0:
        return
    r = _rng(f'{seed}{int(y0)}{int(y1)}{pen.w}')
    seam = shade(col, 0.82)
    step = (y1 - y0) / rows
    lw = max(1.0, pen.lw() * 0.45)
    for i in range(rows + 1):
        y = y0 + i * step
        pen.stroke([(0, y), (pen.w, y)], lw, col=seam)
        if i >= rows:
            break
        # every other course is offset by half a block, which is the whole
        # difference between masonry and a sheet of graph paper
        x = -pen.w * (0.5 if i % 2 else 0.0) * 0.24
        while x < pen.w:
            x += pen.w * 0.24 * r.uniform(0.86, 1.14)
            if x < pen.w:
                pen.stroke([(x, y), (x, y + step)], lw, col=seam)


def _gothic(cx, base, aw, ah, n=9):
    """The outline of a pointed arch, as a closed path.

    A first attempt drew it as a curve whose x fell off as a power of the
    height, and it came out as a tombstone: rounded at the top, which is the
    one shape a Gothic arch is not. This is the real construction - two circle
    arcs struck from centres INSIDE the span, meeting at a point. The straight
    jambs below the springline and the sharp meeting above it are the entire
    reason the shape says 'church' and a semicircle says 'tunnel'.
    """
    c = 0.60                                   # how far in the centres sit
    R = aw * (1.0 + c)
    full = math.sqrt(R * R - (aw * c) ** 2)    # the rise the arcs want
    spring = ah - full
    if spring < ah * 0.12:                     # a wide arch: squash the curve
        spring = ah * 0.12                     # rather than lose the jambs
    rise = ah - spring
    k = rise / full
    sy = base - spring
    th1 = math.acos(-c / (1.0 + c))
    pts = [(cx - aw, base), (cx - aw, sy)]
    for i in range(1, n + 1):                  # left arc, up to the point
        th = math.pi + (th1 - math.pi) * i / n
        pts.append((cx + aw * c + R * math.cos(th), sy - R * math.sin(th) * k))
    for i in range(n - 1, -1, -1):             # and its mirror, back down
        th = math.pi + (th1 - math.pi) * i / n
        pts.append((cx - aw * c - R * math.cos(th), sy - R * math.sin(th) * k))
    pts.append((cx + aw, base))
    return pts


def shell_stone(pen, sky, night):
    """A stone room. Dungeons, cellars, keeps, guardrooms - anywhere the walls
    are the thing you notice."""
    P = pen.P
    wall = mix(P['stone'], P['nightwall'], 0.55) if night else P['stone']
    floor = shade(mix(P['stone2'], P['nightfloor'], 0.55) if night
                  else P['stone2'], 0.96)
    hz = pen.Y(GY) - pen.U(0.30)
    pen.band(0, hz, wall)
    pen.band(hz, pen.h, floor)
    _courses(pen, 0, hz, wall, rows=7, seed='stw')
    # flagstones: wider than the wall courses and only lightly drawn, so the
    # floor stays somewhere to stand rather than another thing to look at
    r = _rng(f'flag{pen.w}')
    for i in range(4):
        y = hz + (pen.h - hz) * (i + 0.6) / 4
        pen.stroke([(0, y), (pen.w, y)], pen.lw() * 0.4, col=shade(floor, 0.88))
        x = -pen.w * (0.5 if i % 2 else 0.0) * 0.34
        while x < pen.w:
            x += pen.w * 0.34 * r.uniform(0.9, 1.1)
            if x < pen.w:
                pen.stroke([(x, y), (x, y + (pen.h - hz) / 4)],
                           pen.lw() * 0.4, col=shade(floor, 0.88))
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw())
    return GY


def shell_hall(pen, sky, night):
    """A tall vaulted stone hall. Great halls, throne rooms, churches.

    The pointed arches are the period, and they are the only shape here that
    a room shell cannot fake: a Gothic arch is two curves meeting at a point,
    and nothing rounded or rectangular reads the same way. They run across the
    back wall rather than receding, because a vanishing point puts the throne
    in the middle of the frame and the middle of the frame is where the
    characters stand.
    """
    P = pen.P
    wall = mix(P['stone'], P['nightwall'], 0.58) if night else P['stone']
    floor = shade(mix(P['stone2'], P['nightfloor'], 0.58) if night
                  else P['stone2'], 0.94)
    hz = pen.Y(GY) - pen.U(0.26)
    pen.band(0, hz, wall)
    pen.band(hz, pen.h, floor)
    _courses(pen, pen.U(0.30), hz, wall, rows=5, seed='hlw')

    # the arcade. Three pointed arches, the middle one taller, all of them
    # darker than the wall so they read as depth rather than as decoration.
    # Dark, and properly dark: an arcade a shade or two off the wall reads as
    # three slabs leaning against it. These are openings into somewhere else,
    # and the eye only accepts that if it cannot see into them.
    dark = shade(wall, 0.46 if not night else 0.36)
    top = pen.U(0.06)
    for i, f in enumerate((0.16, 0.50, 0.84)):
        aw = pen.U(0.115) * (1.30 if i == 1 else 1.0)
        ah = (hz - top) * (0.94 if i == 1 else 0.76)
        ax, ab = pen.X(f), hz
        pts = _gothic(ax, ab, aw, ah)
        # a pale surround first, one line wider than the opening, so the arch
        # has a moulding round it rather than being a hole punched in a wall
        pen.poly(_gothic(ax, ab, aw * 1.16, ah * 1.07), shade(wall, 1.10),
                 tag=f'archr{i}')
        pen.poly(pts, dark, tag=f'arch{i}')

    # the ribs of the vault, springing from between the arches
    for f in (0.33, 0.67):
        pen.stroke([(pen.X(f), hz), (pen.X(f), top)], pen.lw() * 1.2,
                   col=shade(wall, 0.84))
    pen.stroke([(0, top), (pen.w, top)], pen.lw() * 0.8, col=shade(wall, 0.80))
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw())
    return GY


SHELLS['stone'] = shell_stone
SHELLS['hall'] = shell_hall

# ------------------------------------------------------------------- planets
# Three surfaces that have to be told apart in about a second, at phone size,
# in every art style. That is the whole design problem, and it is not solved
# by drawing more rocks.
#
# The existing `space` shell is stars-on-black with the ground supplied as a
# prop, which is why `moon` and `mars` look like each other today. So each
# planet here owns its sky, its ground and its light, and each is given ONE
# thing the other two cannot have:
#
#   venus     - no stars at all, and a horizon you can barely find
#   mercury   - a sun far too big, and a hard line where the daylight stops
#   marsbare  - a warm sky and a sun far too small
#
# Silhouette over detail: at 9:16 the character fills the middle, so every
# feature here lives in the outer thirds or below the knee.


def shell_venus(pen, sky, night):
    """The surface. That you cannot see far is the point.

    No stars - the cloud deck is opaque, so the sky is a lid, not a window.
    Everything beyond a short way off is washed into that lid, which is the
    one honest way to draw ninety-two atmospheres of hot haze.
    """
    P = pen.P
    lid = mix(mix(P['yellow'], P['red'], 0.42), P['bark'], 0.28)
    if night:
        lid = shade(lid, 0.72)              # the night side is barely cooler
    hz = pen.Y(0.56 if pen.h <= pen.w else 0.46)
    # The sky as stacked bands, darkest at the top. A gradient rather than a
    # flat colour, because a plain orange rectangle reads as a title card.
    n = 14
    for i in range(n):
        f = i / float(n - 1)
        pen.band(hz * i / n, hz * (i + 1) / n, shade(lid, 0.62 + 0.46 * f))
    ground = mix(shade(lid, 0.46), P['white'], 0.06)
    pen.band(hz, pen.h, ground)
    # Two ridges, each blended most of the way into the sky. They are here to
    # be ALMOST invisible - that is what low visibility looks like drawn.
    r = _rng(pen.seed + 'venus')
    for k, (cx, wd, ht, fade) in enumerate(
            ((0.16, 0.34, 0.10, 0.80), (0.86, 0.40, 0.13, 0.66))):
        col = mix(shade(ground, 0.86), shade(lid, 1.06), fade)
        base = hz + pen.U(0.004)
        top = hz - pen.U(ht)
        pts = [(pen.w * (cx - wd / 2.0), base)]
        for j in range(7):
            t = j / 6.0
            pts.append((pen.w * (cx - wd / 2.0 + wd * t),
                        base - (base - top) * (0.35 + 0.65 *
                                               (1 - abs(2 * t - 1)))
                        + r.uniform(-1, 1) * pen.U(0.008)))
        pts.append((pen.w * (cx + wd / 2.0), base))
        pen.poly(pts, col, line=False, tag='vrdg%d' % k)
    # A flat cracked plain. Volcanic rock lies in slabs, not boulders, and the
    # horizontal marks also stop the ground reading as empty paper.
    for i in range(9):
        y = hz + pen.U(0.02) + (pen.h - hz) * (i / 9.0) ** 1.6
        x0 = pen.w * r.uniform(-0.05, 0.55)
        pen.stroke([(x0, y), (x0 + pen.w * r.uniform(0.16, 0.46),
                              y + pen.U(r.uniform(-0.006, 0.006)))],
                   pen.lw() * 0.7, col=shade(ground, 0.84), tag='vcrk%d' % i)
    # The haze itself, drawn last so it lies over the ridges and the plain.
    for i in range(4):
        y = hz - pen.U(0.10) + pen.U(0.05) * i
        pen.band(y, y + pen.U(0.022), mix(lid, ground, 0.30 + 0.16 * i))
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw() * 0.6,
               col=mix(ground, lid, 0.55))
    return 0.92


def shell_mercury(pen, sky, night):
    """Airless rock, a sun far too big, and the edge of the daylight.

    The tell against the moon is scale and contrast. The sun is drawn about
    three times the size anyone expects and sits clear of the horizon, and
    with no air to scatter its light the shadow side goes to nearly black
    with no soft edge anywhere - including the line between them, which is
    the same line the script is talking about when it says 430 and -180.
    """
    P = pen.P
    pen.fill(P['space'])
    r = _rng(pen.seed + 'mercury')
    # A thinner star field than deep space - the sun washes most of it out.
    for i in range(int(pen.w * pen.h / (1500 if not pen.blocky else 420))):
        x, y = r.uniform(0, pen.w), r.uniform(0, pen.h * 0.72)
        sz = max(1, pen.w * 0.0011)
        pen.disc(x, y, sz, sz, shade(P['star'], 0.35 + 0.45 * r.random()),
                 line=False, tag='mst%d' % i)
    hz = pen.Y(0.58 if pen.h <= pen.w else 0.48)
    rock = mix(mix(P['white'], pen.ink, 0.46), P['yellow'], 0.06)
    dark = mix(P['space'], rock, 0.14)      # the night side, near enough black
    sun_x = pen.w * (0.80 if not night else 0.20)
    if not night:
        # Far too big, on purpose, and sitting well clear of the horizon so
        # the ground cannot eat half of it. One pale halo, not a set of
        # rings: concentric rings read as a target, not as glare.
        rr = pen.U(0.20)
        cy = hz - pen.U(0.40)
        # No corona, and that is not a shortcut. Glow is air scattering light,
        # and there is no air here - so a ring around this sun would be a
        # drawing of the one thing the planet does not have. It also came out
        # as a dark olive donut every way it was tried, because any ring
        # dimmer than the disc but brighter than space reads as a burnt rim.
        # A bare disc, far too big, on flat black. That is the whole tell.
        pen.disc(sun_x, cy, rr, rr, mix(P['white'], P['yellow'], 0.24),
                 line=False, tag='msun')
    pen.band(hz, pen.h, dark if night else rock)
    if not night:
        # The terminator, all the way across the ground: lit on the sun's
        # side, nothing on the other, and a hard edge because there is no air
        # to make a soft one. Wide enough to read as a boundary rather than
        # as a chipped corner.
        tx_top, tx_bot = pen.w * 0.46, pen.w * 0.04
        pen.poly([(0, hz), (tx_top, hz), (tx_bot, pen.h), (0, pen.h)],
                 dark, line=False, tag='mterm')
        pen.stroke([(tx_top, hz), (tx_bot, pen.h)], pen.lw() * 1.1,
                   col=shade(rock, 1.25), tag='mtl')

    def crater(cx, cy, cw, lit):
        """A dish, not a plate: dark floor, bright rim on the sunward side."""
        x, y = pen.w * cx, pen.Y(cy)
        if y <= hz + pen.U(0.01):
            return
        rx, ry = pen.U(cw), pen.U(cw) * 0.34
        base = rock if lit else dark
        pen.disc(x, y, rx, ry, shade(base, 0.74), line=False, tag='mcr')
        pen.disc(x, y + ry * 0.30, rx * 0.90, ry * 0.66, shade(base, 0.56),
                 line=False, tag='mcf')
        if lit:
            pen.stroke([(x - rx * 0.92, y - ry * 0.10),
                        (x - rx * 0.30, y - ry * 0.86),
                        (x + rx * 0.40, y - ry * 0.80),
                        (x + rx * 0.94, y - ry * 0.06)],
                       pen.lw() * 0.9, col=shade(base, 1.16), tag='mrim')

    d = -1 if sun_x > pen.w * 0.5 else 1
    for cx, cy, cw in ((0.72, 0.955, 0.13), (0.90, 0.99, 0.10),
                       (0.60, 0.915, 0.07), (0.24, 0.97, 0.09)):
        crater(cx, cy, cw, night or cx > 0.34)
    # Two rocks with shadows stretched away from the sun. Short enough to
    # stay rocks: at five times the width they stop reading as shadows and
    # start reading as handles.
    for i, (cx, cy, cw) in enumerate(((0.66, 0.90, 0.045),
                                      (0.86, 0.935, 0.055))):
        x, y = pen.w * cx, pen.Y(cy)
        if y <= hz + pen.U(0.01):
            continue
        rr = pen.U(cw)
        pen.poly([(x, y + rr * 0.30), (x + d * rr * 3.0, y + rr * 0.34),
                  (x + d * rr * 3.0, y + rr * 0.62), (x, y + rr * 0.66)],
                 shade(rock, 0.34), line=False, tag='msh%d' % i)
        pen.poly([(x - rr, y + rr * 0.4), (x - rr * 0.55, y - rr * 0.6),
                  (x + rr * 0.45, y - rr * 0.75), (x + rr, y + rr * 0.35)],
                 shade(rock, 1.02), tag='mrk%d' % i)
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw() * 0.9, col=shade(rock, 0.55))
    return 0.92


def shell_marsbare(pen, sky, night):
    """Mars with nothing built on it.

    The existing `mars` is a colony - dome, rover, solar panel - which is the
    right picture for a base and the wrong one for standing on a rock. This is
    the same planet with the furniture taken away, left as its OWN place so
    that no script saying `mars` today changes by a pixel.

    Its tell is the sun: from here it is about two thirds the width it is at
    home, hanging in a warm sky rather than a blue one.
    """
    P = pen.P
    warm = mix(mix(P['yellow'], P['red'], 0.30), P['white'], 0.34)
    if night:
        warm = mix(shade(warm, 0.34), P['space'], 0.55)
    hz = pen.Y(0.58 if pen.h <= pen.w else 0.47)
    n = 12
    for i in range(n):                      # pale at the horizon, deeper up
        f = i / float(n - 1)
        pen.band(hz * i / n, hz * (i + 1) / n, shade(warm, 0.80 + 0.30 * f))
    if night:
        r0 = _rng(pen.seed + 'marsnight')
        for i in range(int(pen.w * pen.h / 1900)):
            x, y = r0.uniform(0, pen.w), r0.uniform(0, hz)
            s = max(1, pen.w * 0.0011)
            pen.disc(x, y, s, s, shade(P['star'], 0.5), line=False,
                     tag='bst%d' % i)
    else:
        # Deliberately small. A big sun here would read as Earth.
        rr = pen.U(0.055)
        pen.disc(pen.w * 0.80, hz - pen.U(0.30), rr * 1.9, rr * 1.9,
                 mix(warm, P['white'], 0.16), line=False, tag='bhalo')
        pen.disc(pen.w * 0.80, hz - pen.U(0.30), rr, rr,
                 mix(P['white'], P['yellow'], 0.22), line=False, tag='bsun')
    dust = mix(mix(P['red'], P['bark'], 0.44), P['white'], 0.10)
    if night:
        dust = shade(dust, 0.44)
    pen.band(hz, pen.h, dust)
    r = _rng(pen.seed + 'marsbare')
    # A far rim, low and washed toward the sky, in the outer thirds only.
    for k, (cx, wd, ht) in enumerate(((0.14, 0.42, 0.075), (0.88, 0.36, 0.06))):
        base = hz + pen.U(0.002)
        top = hz - pen.U(ht)
        pts = [(pen.w * (cx - wd / 2.0), base)]
        for j in range(9):
            t = j / 8.0
            pts.append((pen.w * (cx - wd / 2.0 + wd * t),
                        base - (base - top) * (1 - abs(2 * t - 1)) ** 0.8
                        + r.uniform(-1, 1) * pen.U(0.006)))
        pts.append((pen.w * (cx + wd / 2.0), base))
        pen.poly(pts, mix(shade(dust, 0.82), warm, 0.42), line=False,
                 tag='brim%d' % k)
    # Ripples in the dust, then loose rocks at the edges of the frame.
    for i in range(7):
        y = hz + pen.U(0.03) + (pen.h - hz) * (i / 7.0) ** 1.5
        pen.stroke([(pen.w * r.uniform(-0.1, 0.5), y),
                    (pen.w * r.uniform(0.5, 1.1), y + pen.U(0.004))],
                   pen.lw() * 0.6, col=shade(dust, 0.88), tag='brp%d' % i)
    for i, (cx, cy, cw) in enumerate(((0.10, 0.90, 0.055), (0.93, 0.95, 0.07),
                                      (0.26, 0.985, 0.045),
                                      (0.75, 0.93, 0.038))):
        x, y = pen.w * cx, pen.Y(cy)
        if y <= hz:
            continue
        rr = pen.U(cw)
        pen.poly([(x - rr, y + rr * 0.5), (x - rr * 0.6, y - rr * 0.55),
                  (x + rr * 0.5, y - rr * 0.7), (x + rr, y + rr * 0.45)],
                 shade(dust, 0.90 if night else 0.74), tag='brk%d' % i)
    pen.stroke([(0, hz), (pen.w, hz)], pen.lw() * 0.7, col=shade(dust, 0.78))
    return 0.92


SHELLS['venus'] = shell_venus
SHELLS['mercury'] = shell_mercury
SHELLS['marsbare'] = shell_marsbare


# ---------------------------------------------------------------------- props
# Every prop is drawn once, here, and gets both art engines for free because it
# only ever talks to the Pen.
#
# The contract is the same for all of them:
#
#   fn(pen, cx, by, h, col)
#     cx  centre of the object, in pixels
#     by  the bottom of it, in pixels - props stand on a line, they do not
#         float at a y coordinate, which is what keeps them on the same floor
#         the characters walk on
#     h   its height in pixels, already scaled off the 16:9 unit so that a
#         chair is chair-shaped in the phone cut too
#     col an optional override, so one prop can be three different colours in
#         three different rooms without becoming three props
#
# Width is derived from h inside each prop. That is deliberate: a recipe says
# how tall something is and the prop decides how wide it should be, so nothing
# can be placed at the wrong proportions from a recipe.

def _p(pen, key, col=None):
    return col if col is not None else pen.P[key]


def pr_table(pen, cx, by, h, col=None):
    c = _p(pen, 'wood', col)
    w = h * 1.9
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.78, c, tag='ttop')
    for f in (-0.40, 0.40):
        pen.box(cx + w * f, by - h * 0.80, cx + w * f + h * 0.14, by, c, tag='tleg')


def pr_chair(pen, cx, by, h, col=None):
    c = _p(pen, 'wood', col)
    w = h * 0.62
    pen.box(cx - w / 2, by - h, cx - w * 0.30, by, c, tag='cback')
    pen.box(cx - w / 2, by - h * 0.52, cx + w / 2, by - h * 0.40, c, tag='cseat')
    for f in (-0.44, 0.34):
        pen.box(cx + w * f, by - h * 0.44, cx + w * f + h * 0.10, by, c, tag='cleg')


def pr_stool(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 0.80
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.80, c, tag='stop')
    pen.box(cx - h * 0.07, by - h * 0.82, cx + h * 0.07, by, c, tag='spost')
    pen.box(cx - w * 0.42, by - h * 0.06, cx + w * 0.42, by, c, tag='sfoot')


def pr_counter(pen, cx, by, h, col=None):
    """A worktop with a cupboard under it - kitchens, shops, receptions."""
    c = _p(pen, 'wood', col)
    w = h * 2.6
    pen.box(cx - w / 2, by - h * 0.86, cx + w / 2, by, shade(c, 0.90), tag='cbody')
    pen.box(cx - w / 2 - h * 0.04, by - h, cx + w / 2 + h * 0.04, by - h * 0.84,
            pen.P['concrete'], tag='ctop')
    # Cupboard doors as seams, not as outlined boxes inset from the body: an
    # outlined inset box reads as a hole cut through the unit, not as a door.
    for f in (-0.34, -0.06, 0.22):
        x = cx + w * f
        pen.stroke([(x, by - h * 0.78), (x, by - h * 0.06)], pen.lw() * 0.6,
                   col=shade(c, 0.72))
        pen.box(x + w * 0.10, by - h * 0.50, x + w * 0.16, by - h * 0.46,
                pen.P['metal'], line=False, tag='chand')


def pr_cabinets(pen, cx, by, h, col=None):
    """Wall units. `by` is their BOTTOM edge, so they hang rather than stand."""
    c = _p(pen, 'wood', col)
    w = h * 2.4
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='cab')
    for i in range(3):
        x = cx - w / 2 + w * (i + 0.5) / 3
        pen.box(x - w * 0.14, by - h * 0.92, x + w * 0.14, by - h * 0.08,
                shade(c, 0.88), tag='cabd')


def pr_shelf(pen, cx, by, h, col=None):
    """A low unit with things on it. Shops, labs, living rooms."""
    c = _p(pen, 'wood', col)
    w = h * 1.5
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='sh')
    r = _rng(f'shelf{int(cx)}{int(h)}')
    cols = [pen.P['red'], pen.P['blue'], pen.P['green'], pen.P['yellow'],
            pen.P['purple'], pen.P['white']]
    for row in range(3):
        yy = by - h * (0.28 + row * 0.30)
        pen.box(cx - w / 2, yy, cx + w / 2, yy + h * 0.045,
                shade(c, 0.80), tag='shsh')
        x = cx - w * 0.44
        while x < cx + w * 0.40:
            bw = w * r.uniform(0.07, 0.14)
            bh = h * r.uniform(0.10, 0.20)
            pen.box(x, yy - bh, x + bw, yy, r.choice(cols), tag='shit')
            x += bw + w * 0.02


def pr_shelving(pen, cx, by, h, col=None):
    """Tall supermarket / warehouse racking, packed with stock."""
    c = _p(pen, 'metal', col)
    w = h * 0.86
    pen.box(cx - w / 2, by - h, cx + w / 2, by, shade(c, 0.92), tag='rk')
    r = _rng(f'rack{int(cx)}{int(h)}')
    cols = [pen.P['red'], pen.P['blue'], pen.P['green'], pen.P['yellow'],
            pen.P['purple'], pen.P['cloth'], pen.P['white']]
    for row in range(4):
        yy = by - h * (0.16 + row * 0.24)
        pen.box(cx - w / 2, yy, cx + w / 2, yy + h * 0.03, c, tag='rksh')
        x = cx - w * 0.46
        while x < cx + w * 0.42:
            bw = w * r.uniform(0.13, 0.24)
            pen.box(x, yy - h * r.uniform(0.09, 0.18), x + bw, yy,
                    r.choice(cols), line=False, tag='rkit')
            x += bw + w * 0.015


def pr_fridge(pen, cx, by, h, col=None):
    c = _p(pen, 'chrome', col)
    w = h * 0.52
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='fr')
    pen.stroke([(cx - w / 2, by - h * 0.64), (cx + w / 2, by - h * 0.64)],
               pen.lw() * 0.8)
    for yy in (0.78, 0.42):
        pen.box(cx + w * 0.28, by - h * yy, cx + w * 0.36, by - h * (yy - 0.16),
                pen.P['metal2'], line=False, tag='frh')


def pr_stove(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 1.05
    pen.box(cx - w / 2, by - h * 0.94, cx + w / 2, by, c, tag='sv')
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.88, shade(c, 0.78), tag='svt')
    for f in (-0.24, 0.24):
        pen.disc(cx + w * f, by - h * 0.93, w * 0.13, w * 0.06,
                 pen.P['dark'], line=False, tag='ring')
    pen.box(cx - w * 0.36, by - h * 0.66, cx + w * 0.36, by - h * 0.20,
            pen.P['dark'], tag='oven')


def pr_sink(pen, cx, by, h, col=None):
    c = _p(pen, 'white', col)
    w = h * 1.1
    pen.box(cx - w / 2, by - h * 0.36, cx + w / 2, by - h * 0.06, c, tag='sink')
    pen.box(cx - h * 0.05, by - h * 0.72, cx + h * 0.05, by - h * 0.34,
            pen.P['chrome'], tag='tap')
    pen.box(cx - h * 0.05, by - h * 0.74, cx + h * 0.30, by - h * 0.66,
            pen.P['chrome'], tag='tap2')
    pen.box(cx - w * 0.30, by - h * 0.06, cx + w * 0.30, by,
            shade(c, 0.86), tag='ped')


def pr_mirror(pen, cx, by, h, col=None):
    w = h * 0.86
    pen.box(cx - w / 2, by - h, cx + w / 2, by, pen.P['glass'], tag='mir')
    pen.stroke([(cx - w * 0.30, by - h * 0.86), (cx - w * 0.08, by - h * 0.40)],
               pen.lw(), col=pen.P['white'])


def pr_toilet(pen, cx, by, h, col=None):
    c = _p(pen, 'white', col)
    w = h * 0.66
    pen.box(cx - w * 0.44, by - h, cx + w * 0.44, by - h * 0.52, c, tag='cist')
    pen.disc(cx, by - h * 0.20, w * 0.44, h * 0.24, c, tag='bowl')
    pen.box(cx - w * 0.22, by - h * 0.12, cx + w * 0.22, by, shade(c, 0.90),
            tag='tbase')


def pr_bed(pen, cx, by, h, col=None):
    c = _p(pen, 'cloth2', col)
    w = h * 2.3
    pen.box(cx - w / 2, by - h * 0.34, cx + w / 2, by, pen.P['wood'], tag='bfr')
    pen.box(cx - w / 2, by - h * 0.60, cx + w / 2, by - h * 0.30, c, tag='bdv')
    pen.box(cx - w * 0.46, by - h * 0.74, cx - w * 0.18, by - h * 0.54,
            pen.P['white'], tag='pil')
    pen.box(cx - w / 2 - h * 0.06, by - h, cx - w / 2 + h * 0.06, by,
            pen.P['wood'], tag='hb')


def pr_bunk(pen, cx, by, h, col=None):
    """Two beds stacked. Each tier is a solid block rather than a pair of
    rails - thin rails at this size read as scaffolding, not as a bed."""
    c = _p(pen, 'metal', col)
    w = h * 1.9
    for f in (0.04, 0.52):
        yy = by - h * f
        pen.box(cx - w / 2, yy - h * 0.30, cx + w / 2, yy - h * 0.12,
                shade(c, 0.90), tag='bkf')           # the frame
        pen.box(cx - w / 2, yy - h * 0.34, cx + w / 2, yy - h * 0.22,
                pen.P['cloth2'], tag='bkm')          # mattress
        pen.box(cx - w * 0.46, yy - h * 0.40, cx - w * 0.24, yy - h * 0.28,
                pen.P['white'], tag='bkp')           # pillow
    for f in (-0.50, 0.46):                          # corner posts, last
        pen.box(cx + w * f, by - h, cx + w * f + h * 0.09, by, c, tag='bkpo')


def pr_sofa(pen, cx, by, h, col=None):
    c = _p(pen, 'cloth', col)
    w = h * 2.2
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.44, c, tag='sbk')
    pen.box(cx - w / 2, by - h * 0.52, cx + w / 2, by, c, tag='sst')
    for f in (-0.46, 0.34):
        pen.box(cx + w * f, by - h * 0.62, cx + w * f + w * 0.12, by,
                shade(c, 0.88), tag='sarm')


def pr_wardrobe(pen, cx, by, h, col=None):
    c = _p(pen, 'wood', col)
    w = h * 0.62
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='wd')
    pen.stroke([(cx, by - h * 0.96), (cx, by - h * 0.04)], pen.lw() * 0.8)


def pr_bench(pen, cx, by, h, col=None):
    c = _p(pen, 'wood', col)
    w = h * 2.6
    pen.box(cx - w / 2, by - h * 0.52, cx + w / 2, by - h * 0.38, c, tag='bs')
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.86, c, tag='bb')
    for f in (-0.42, 0.36):
        pen.box(cx + w * f, by - h * 0.44, cx + w * f + h * 0.10, by,
                pen.P['metal'], tag='bl')


def pr_desks(pen, cx, by, h, col=None):
    """A row of school desks, seen from the front."""
    c = _p(pen, 'wood', col)
    w = h * 3.2
    for i in range(3):
        x = cx - w / 2 + w * (i + 0.5) / 3
        pen.box(x - w * 0.13, by - h * 0.62, x + w * 0.13, by - h * 0.50,
                c, tag='dk')
        for f in (-0.11, 0.07):
            pen.box(x + w * f, by - h * 0.52, x + w * f + h * 0.08, by,
                    pen.P['metal'], tag='dkl')
        pen.box(x - w * 0.05, by - h, x + w * 0.05, by - h * 0.60,
                shade(c, 0.82), tag='dkc')


def pr_locker(pen, cx, by, h, col=None):
    c = _p(pen, 'blue', col)
    w = h * 0.90
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='lk')
    for i in range(3):
        x = cx - w / 2 + w * (i + 0.5) / 3
        pen.box(x - w * 0.14, by - h * 0.95, x + w * 0.14, by - h * 0.05,
                shade(c, 0.90), tag='lkd')
        pen.box(x + w * 0.08, by - h * 0.60, x + w * 0.11, by - h * 0.52,
                pen.P['metal'], line=False, tag='lkh')


def pr_monitor(pen, cx, by, h, col=None):
    c = _p(pen, 'screen', col)
    w = h * 1.30
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.24, pen.P['dark'], tag='mo')
    pen.box(cx - w * 0.44, by - h * 0.92, cx + w * 0.44, by - h * 0.32, c,
            line=False, tag='mos')
    pen.box(cx - h * 0.10, by - h * 0.26, cx + h * 0.10, by - h * 0.06,
            pen.P['dark'], tag='most')
    pen.box(cx - w * 0.20, by - h * 0.08, cx + w * 0.20, by, pen.P['dark'],
            tag='mob')


def pr_tv(pen, cx, by, h, col=None):
    c = _p(pen, 'screen', col)
    w = h * 1.72
    pen.box(cx - w / 2, by - h, cx + w / 2, by, pen.P['dark'], tag='tv')
    pen.box(cx - w * 0.46, by - h * 0.92, cx + w * 0.46, by - h * 0.10, c,
            line=False, tag='tvs')


def pr_console(pen, cx, by, h, col=None):
    """An angled desk of dials and screens - control rooms, labs, cockpits."""
    c = _p(pen, 'metal', col)
    w = h * 2.2
    pen.poly([(cx - w / 2, by), (cx - w / 2, by - h * 0.52),
              (cx + w / 2, by - h * 0.72), (cx + w / 2, by)], c, tag='con')
    r = _rng(f'con{int(cx)}{int(h)}')
    for i in range(7):
        f = -0.42 + i * 0.14
        x = cx + w * f
        yy = by - h * (0.44 + (f + 0.42) * 0.24)
        if r.random() < 0.5:
            pen.box(x, yy - h * 0.12, x + w * 0.09, yy, pen.P['screen'],
                    line=False, tag='cscr')
        else:
            pen.disc(x + w * 0.04, yy - h * 0.05,
                     w * 0.028, w * 0.028,
                     r.choice([pen.P['red'], pen.P['green'], pen.P['yellow']]),
                     line=False, tag='cdial')


def pr_screenwall(pen, cx, by, h, col=None):
    """A bank of screens on the wall. `by` is the bottom of the bank."""
    w = h * 2.4
    pen.box(cx - w / 2, by - h, cx + w / 2, by, pen.P['dark'], tag='sw')
    r = _rng(f'sw{int(cx)}{int(h)}')
    for row in range(2):
        for i in range(4):
            x = cx - w / 2 + w * (i + 0.5) / 4
            yy = by - h * (0.94 - row * 0.46)
            pen.box(x - w * 0.10, yy, x + w * 0.10, yy + h * 0.38,
                    shade(pen.P['screen'], r.uniform(0.7, 1.3)),
                    line=False, tag='swp')


def pr_rack(pen, cx, by, h, col=None):
    """A server cabinet: a black box full of little lights."""
    c = _p(pen, 'dark', col)
    w = h * 0.56
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='rc')
    r = _rng(f'rc{int(cx)}{int(h)}')
    for i in range(11):
        yy = by - h * (0.06 + i * 0.084)
        pen.box(cx - w * 0.36, yy - h * 0.045, cx + w * 0.36, yy,
                shade(c, 1.5), line=False, tag='rcu')
        if r.random() < 0.7:
            pen.box(cx + w * 0.20, yy - h * 0.035, cx + w * 0.28, yy - h * 0.01,
                    r.choice([pen.P['green'], pen.P['red'], pen.P['yellow']]),
                    line=False, tag='rcl')


def pr_lamp(pen, cx, by, h, col=None):
    c = _p(pen, 'yellow', col)
    w = h * 0.62
    pen.box(cx - h * 0.05, by - h * 0.70, cx + h * 0.05, by, pen.P['metal'],
            tag='lst')
    pen.poly([(cx - w / 2, by - h * 0.66), (cx + w / 2, by - h * 0.66),
              (cx + w * 0.30, by - h), (cx - w * 0.30, by - h)], c, tag='lsh')
    pen.box(cx - w * 0.30, by - h * 0.05, cx + w * 0.30, by, pen.P['metal'],
            tag='lba')


def pr_ceilinglight(pen, cx, by, h, col=None):
    """Hangs DOWN from `by`, which is its top - the only prop that does."""
    c = _p(pen, 'white', col)
    w = h * 2.4
    pen.box(cx - h * 0.03, by, cx + h * 0.03, by + h * 0.42, pen.P['metal'],
            tag='clw')
    pen.box(cx - w / 2, by + h * 0.40, cx + w / 2, by + h, c, tag='clb')


def pr_door(pen, cx, by, h, col=None):
    c = _p(pen, 'wood', col)
    w = h * 0.46
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='dr')
    pen.disc(cx + w * 0.32, by - h * 0.50, h * 0.035, h * 0.035,
             pen.P['metal'], line=False, tag='drk')


def pr_steeldoor(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 0.70
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='sd')
    pen.disc(cx, by - h * 0.52, h * 0.13, h * 0.13, shade(c, 0.82), tag='sdw')
    for f in (-0.36, 0.36):
        pen.box(cx + w * f, by - h * 0.92, cx + w * f + w * 0.08, by - h * 0.08,
                shade(c, 0.88), line=False, tag='sdb')


def pr_window(pen, cx, by, h, col=None):
    c = _p(pen, 'glass', col)
    w = h * 1.5
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='wn')
    pen.stroke([(cx, by - h), (cx, by)], pen.lw() * 0.9)
    pen.stroke([(cx - w / 2, by - h * 0.5), (cx + w / 2, by - h * 0.5)],
               pen.lw() * 0.9)


def pr_pillar(pen, cx, by, h, col=None):
    c = _p(pen, 'concrete', col)
    w = h * 0.20
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='pl')
    for yy in (h, h * 0.06):
        pen.box(cx - w * 0.72, by - yy, cx + w * 0.72, by - yy + h * 0.06,
                shade(c, 0.90), tag='plc')


def pr_pipes(pen, cx, by, h, col=None):
    """Runs of pipe along a wall. Bunkers, power stations, basements."""
    c = _p(pen, 'metal', col)
    w = h * 3.0
    r = _rng(f'pp{int(cx)}{int(h)}')
    for i in range(3):
        yy = by - h * (0.28 + i * 0.30)
        cc = shade(c, [1.0, 0.86, 1.12][i])
        pen.box(cx - w / 2, yy, cx + w / 2, yy + h * 0.10, cc, tag='pp')
        for k in range(4):
            x = cx - w / 2 + w * (k + 0.5) / 4 + r.uniform(-w * .03, w * .03)
            pen.box(x - w * 0.018, yy - h * 0.015, x + w * 0.018,
                    yy + h * 0.115, shade(cc, 0.84), line=False, tag='ppc')


def pr_vent(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 1.4
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='vt')
    for i in range(4):
        yy = by - h * (0.14 + i * 0.22)
        pen.box(cx - w * 0.40, yy, cx + w * 0.40, yy + h * 0.08,
                shade(c, 0.76), line=False, tag='vtl')


def pr_stairs(pen, cx, by, h, col=None):
    c = _p(pen, 'concrete', col)
    w = h * 1.6
    n = 6
    for i in range(n):
        pen.box(cx - w / 2, by - h * (i + 1) / n,
                cx - w / 2 + w * (n - i) / n, by - h * i / n,
                shade(c, 1.0 - i * 0.03), tag='str')


def pr_railing(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 3.4
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.86, c, tag='rl')
    for i in range(7):
        x = cx - w / 2 + w * (i + 0.5) / 7
        pen.box(x - h * 0.03, by - h * 0.88, x + h * 0.03, by, c,
                line=False, tag='rlp')


def pr_curtain(pen, cx, by, h, col=None):
    c = _p(pen, 'cloth', col)
    w = h * 0.44
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='cu')
    for i in range(3):
        x = cx - w * 0.3 + w * 0.3 * i
        pen.stroke([(x, by - h * 0.94), (x, by - h * 0.06)], pen.lw() * 0.7,
                   col=shade(c, 0.82))


def pr_board(pen, cx, by, h, col=None):
    """A blackboard, whiteboard or departures board. `by` is its bottom."""
    c = _p(pen, 'green', col)
    w = h * 2.6
    pen.box(cx - w / 2, by - h, cx + w / 2, by, shade(c, 0.55), tag='bd')
    pen.box(cx - w * 0.46, by - h * 0.92, cx + w * 0.46, by - h * 0.08, c,
            line=False, tag='bdi')
    r = _rng(f'bd{int(cx)}{int(h)}')
    for i in range(4):
        yy = by - h * (0.76 - i * 0.18)
        pen.box(cx - w * 0.40, yy, cx - w * 0.40 + w * r.uniform(0.25, 0.76),
                yy + h * 0.05, shade(c, 2.6), line=False, tag='bdw')


def pr_sign(pen, cx, by, h, col=None):
    c = _p(pen, 'red', col)
    w = h * 1.5
    pen.box(cx - h * 0.05, by - h * 0.62, cx + h * 0.05, by, pen.P['metal'],
            tag='sgp')
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.58, c, tag='sgb')
    pen.box(cx - w * 0.36, by - h * 0.88, cx + w * 0.36, by - h * 0.72,
            pen.P['white'], line=False, tag='sgt')


def pr_vending(pen, cx, by, h, col=None):
    c = _p(pen, 'red', col)
    w = h * 0.56
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='vn')
    pen.box(cx - w * 0.38, by - h * 0.92, cx + w * 0.10, by - h * 0.26,
            pen.P['glass'], tag='vng')
    r = _rng(f'vn{int(cx)}{int(h)}')
    for row in range(4):
        for i in range(3):
            pen.box(cx - w * 0.34 + w * 0.15 * i, by - h * (0.88 - row * 0.16),
                    cx - w * 0.34 + w * 0.15 * i + w * 0.11,
                    by - h * (0.80 - row * 0.16),
                    r.choice([pen.P['blue'], pen.P['yellow'], pen.P['green']]),
                    line=False, tag='vni')


def pr_drip(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    pen.box(cx - h * 0.03, by - h, cx + h * 0.03, by, c, tag='dp')
    pen.box(cx - h * 0.14, by - h, cx + h * 0.14, by - h * 0.96, c, tag='dpt')
    pen.box(cx + h * 0.02, by - h * 0.94, cx + h * 0.16, by - h * 0.70,
            pen.P['white'], tag='dpb')
    pen.box(cx - h * 0.18, by - h * 0.05, cx + h * 0.18, by, c,
            line=False, tag='dpf')


def pr_crate(pen, cx, by, h, col=None):
    c = _p(pen, 'wood', col)
    w = h * 1.05
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='cr')
    pen.stroke([(cx - w / 2, by - h), (cx + w / 2, by)], pen.lw() * 0.8,
               col=shade(c, 0.74))
    pen.stroke([(cx + w / 2, by - h), (cx - w / 2, by)], pen.lw() * 0.8,
               col=shade(c, 0.74))


def pr_barrel(pen, cx, by, h, col=None):
    c = _p(pen, 'rust', col)
    w = h * 0.68
    pen.box(cx - w / 2, by - h * 0.94, cx + w / 2, by, c, tag='br')
    pen.disc(cx, by - h * 0.94, w * 0.5, h * 0.10, shade(c, 1.12), tag='brt')
    for f in (0.30, 0.62):
        pen.box(cx - w / 2, by - h * f, cx + w / 2, by - h * (f - 0.07),
                shade(c, 0.82), line=False, tag='brb')


def pr_bin(pen, cx, by, h, col=None):
    c = _p(pen, 'green', col)
    w = h * 0.74
    pen.poly([(cx - w / 2, by - h * 0.88), (cx + w / 2, by - h * 0.88),
              (cx + w * 0.40, by), (cx - w * 0.40, by)], c, tag='bn')
    pen.box(cx - w * 0.56, by - h, cx + w * 0.56, by - h * 0.86,
            shade(c, 0.84), tag='bnl')


def pr_car(pen, cx, by, h, col=None):
    c = _p(pen, 'blue', col)
    w = h * 2.6
    pen.box(cx - w / 2, by - h * 0.58, cx + w / 2, by - h * 0.18, c, tag='ca')
    pen.poly([(cx - w * 0.28, by - h * 0.56), (cx + w * 0.22, by - h * 0.56),
              (cx + w * 0.12, by - h), (cx - w * 0.18, by - h)],
             shade(c, 0.88), tag='cac')
    pen.box(cx - w * 0.24, by - h * 0.92, cx + w * 0.16, by - h * 0.60,
            pen.P['glass'], line=False, tag='caw')
    for f in (-0.30, 0.30):
        pen.disc(cx + w * f, by - h * 0.16, h * 0.17, h * 0.17,
                 pen.P['dark'], tag='cawh')


def pr_streetlight(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    pen.box(cx - h * 0.018, by - h, cx + h * 0.018, by, c, tag='sl')
    pen.box(cx - h * 0.02, by - h, cx + h * 0.20, by - h * 0.96, c, tag='sla')
    pen.disc(cx + h * 0.20, by - h * 0.94, h * 0.06, h * 0.035,
             pen.P['yellow'], tag='slh')


def pr_cone(pen, cx, by, h, col=None):
    c = _p(pen, 'orange', col) if 'orange' in pen.P else _p(pen, 'red', col)
    w = h * 0.70
    pen.poly([(cx - w / 2, by), (cx + w / 2, by), (cx + w * 0.10, by - h),
              (cx - w * 0.10, by - h)], c, tag='co')
    pen.box(cx - w * 0.22, by - h * 0.62, cx + w * 0.22, by - h * 0.44,
            pen.P['white'], line=False, tag='cob')


def pr_fence(pen, cx, by, h, col=None):
    c = _p(pen, 'wood', col)
    w = h * 4.0
    for i in range(9):
        x = cx - w / 2 + w * (i + 0.5) / 9
        pen.box(x - w * 0.02, by - h, x + w * 0.02, by, c, line=False, tag='fp')
    for f in (0.32, 0.76):
        pen.box(cx - w / 2, by - h * f, cx + w / 2, by - h * (f - 0.10), c,
                line=False, tag='fr')


def pr_bush(pen, cx, by, h, col=None):
    c = _p(pen, 'foliage', col)
    w = h * 1.5
    for i, (f, g) in enumerate(((-0.28, 0.72), (0.0, 1.0), (0.30, 0.66))):
        pen.disc(cx + w * f, by - h * g * 0.5, w * 0.30 * g, h * 0.52 * g,
                 shade(c, 0.86 + 0.14 * g), tag=f'bu{i}')


def pr_rock(pen, cx, by, h, col=None):
    c = _p(pen, 'rock', col)
    w = h * 1.5
    pen.poly([(cx - w / 2, by), (cx - w * 0.32, by - h * 0.72),
              (cx + w * 0.06, by - h), (cx + w * 0.38, by - h * 0.58),
              (cx + w / 2, by)], c, tag='rk')


def pr_cactus(pen, cx, by, h, col=None):
    c = _p(pen, 'green', col)
    w = h * 0.80
    pen.box(cx - w * 0.14, by - h, cx + w * 0.14, by, c, tag='ct')
    pen.box(cx - w * 0.46, by - h * 0.66, cx - w * 0.10, by - h * 0.52, c,
            tag='ctl')
    pen.box(cx - w * 0.46, by - h * 0.66, cx - w * 0.32, by - h * 0.30, c,
            tag='ctl2')
    pen.box(cx + w * 0.10, by - h * 0.82, cx + w * 0.44, by - h * 0.68, c,
            tag='ctr')
    pen.box(cx + w * 0.30, by - h * 0.82, cx + w * 0.44, by - h * 0.44, c,
            tag='ctr2')


def pr_tent(pen, cx, by, h, col=None):
    c = _p(pen, 'orange', col) if 'orange' in pen.P else _p(pen, 'red', col)
    w = h * 1.9
    pen.poly([(cx - w / 2, by), (cx, by - h), (cx + w / 2, by)], c, tag='te')
    pen.poly([(cx - w * 0.14, by), (cx, by - h * 0.62), (cx + w * 0.14, by)],
             pen.P['dark'], tag='ted')


def pr_pump(pen, cx, by, h, col=None):
    c = _p(pen, 'red', col)
    w = h * 0.58
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='pu')
    pen.box(cx - w * 0.34, by - h * 0.92, cx + w * 0.34, by - h * 0.62,
            pen.P['dark'], tag='pus')
    pen.box(cx + w * 0.40, by - h * 0.56, cx + w * 0.62, by - h * 0.48,
            pen.P['dark'], line=False, tag='puh')


def pr_swing(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 1.7
    pen.stroke([(cx - w / 2, by), (cx - w * 0.16, by - h)], pen.lw() * 1.6, col=c)
    pen.stroke([(cx + w / 2, by), (cx + w * 0.16, by - h)], pen.lw() * 1.6, col=c)
    pen.box(cx - w * 0.20, by - h, cx + w * 0.20, by - h * 0.94, c, tag='swb')
    for f in (-0.10, 0.10):
        pen.stroke([(cx + w * f, by - h * 0.96), (cx + w * f, by - h * 0.40)],
                   pen.lw(), col=c)
    pen.box(cx - w * 0.14, by - h * 0.42, cx + w * 0.14, by - h * 0.36,
            pen.P['wood'], tag='sws')


def pr_slide(pen, cx, by, h, col=None):
    c = _p(pen, 'yellow', col)
    w = h * 1.9
    pen.poly([(cx - w / 2, by), (cx + w * 0.10, by - h),
              (cx + w * 0.30, by - h), (cx - w * 0.24, by)], c, tag='sd')
    pen.box(cx + w * 0.10, by - h, cx + w * 0.44, by - h * 0.92, c, tag='sdt')
    for f in (0.14, 0.40):
        pen.box(cx + w * f, by - h * 0.94, cx + w * f + h * 0.04, by,
                pen.P['metal'], line=False, tag='sdl')


def pr_haybale(pen, cx, by, h, col=None):
    c = _p(pen, 'yellow', col)
    w = h * 1.25
    pen.disc(cx, by - h * 0.5, w * 0.5, h * 0.5, c, tag='hb')
    # the spiral, as arcs on top of the same colour. A darker disc in the
    # middle turned the bale into a doughnut.
    for f in (0.66, 0.38):
        pen.stroke([(cx - w * 0.5 * f, by - h * 0.5),
                    (cx - w * 0.24 * f, by - h * (0.5 + 0.44 * f)),
                    (cx + w * 0.24 * f, by - h * (0.5 + 0.44 * f)),
                    (cx + w * 0.5 * f, by - h * 0.5)],
                   pen.lw() * 0.7, col=shade(c, 0.84))


def pr_silo(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 0.44
    pen.box(cx - w / 2, by - h * 0.82, cx + w / 2, by, c, tag='si')
    pen.poly([(cx - w / 2, by - h * 0.80), (cx + w / 2, by - h * 0.80),
              (cx, by - h)], shade(c, 0.84), tag='sit')
    for i in range(4):
        pen.stroke([(cx - w / 2, by - h * (0.14 + i * 0.17)),
                    (cx + w / 2, by - h * (0.14 + i * 0.17))],
                   pen.lw() * 0.6, col=shade(c, 0.82))


def pr_pylon(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 0.70
    pen.stroke([(cx - w / 2, by), (cx - w * 0.10, by - h)], pen.lw() * 1.3, col=c)
    pen.stroke([(cx + w / 2, by), (cx + w * 0.10, by - h)], pen.lw() * 1.3, col=c)
    for f in (0.32, 0.62, 0.88):
        hw = w * (0.5 - 0.4 * f) + w * 0.10
        pen.stroke([(cx - hw, by - h * f), (cx + hw, by - h * f)],
                   pen.lw() * 0.9, col=c)
    pen.stroke([(cx - w * 0.62, by - h * 0.92), (cx + w * 0.62, by - h * 0.92)],
               pen.lw() * 0.9, col=c)


def pr_turbine(pen, cx, by, h, col=None):
    """A generator hall machine - big, round, industrial."""
    c = _p(pen, 'metal', col)
    w = h * 1.5
    pen.box(cx - w / 2, by - h * 0.34, cx + w / 2, by, shade(c, 0.80), tag='tu')
    pen.disc(cx, by - h * 0.60, w * 0.42, h * 0.42, c, tag='tud')
    pen.disc(cx, by - h * 0.60, w * 0.16, h * 0.16, shade(c, 0.70), tag='tuh')
    pen.box(cx - w * 0.06, by - h, cx + w * 0.06, by - h * 0.86,
            pen.P['rust'], tag='tup')


def pr_planet(pen, cx, by, h, col=None):
    """`by` is the CENTRE for this one - a planet does not stand on anything."""
    c = _p(pen, 'blue', col)
    pen.disc(cx, by, h * 0.5, h * 0.5, c, line=False, tag='pl')
    r = _rng(f'pln{int(cx)}{int(h)}')
    for i in range(5):
        a = r.uniform(0, 6.28)
        d = r.uniform(0, h * 0.30)
        pen.disc(cx + math.cos(a) * d, by + math.sin(a) * d,
                 h * r.uniform(0.05, 0.14), h * r.uniform(0.04, 0.10),
                 shade(c, r.uniform(0.72, 1.20)), line=False, tag='plm')


def pr_crater(pen, cx, by, h, col=None):
    c = _p(pen, 'rock', col)
    w = h * 3.0
    pen.disc(cx, by, w * 0.5, h * 0.5, shade(c, 0.86), line=False, tag='cr')
    pen.disc(cx, by, w * 0.36, h * 0.34, shade(c, 0.68), line=False, tag='cri')


def pr_solarpanel(pen, cx, by, h, col=None):
    c = _p(pen, 'screen', col)
    w = h * 2.0
    pen.box(cx - h * 0.04, by - h * 0.44, cx + h * 0.04, by, pen.P['metal'],
            tag='sp')
    pen.poly([(cx - w / 2, by - h * 0.52), (cx + w / 2, by - h),
              (cx + w / 2, by - h * 0.90), (cx - w / 2, by - h * 0.42)],
             c, tag='spp')


def pr_dome(pen, cx, by, h, col=None):
    c = _p(pen, 'glass', col)
    w = h * 2.4
    pen.disc(cx, by, w * 0.5, h, c, line=False, tag='dm')
    pen.box(cx - w / 2, by, cx + w / 2, by + h * 0.10, pen.P['metal'], tag='dmb')
    pen.stroke([(cx, by - h), (cx, by)], pen.lw() * 0.8, col=shade(c, 0.80))


def pr_rover(pen, cx, by, h, col=None):
    c = _p(pen, 'white', col)
    w = h * 2.2
    pen.box(cx - w * 0.40, by - h * 0.72, cx + w * 0.40, by - h * 0.28, c,
            tag='rv')
    pen.box(cx - w * 0.16, by - h, cx + w * 0.20, by - h * 0.70,
            pen.P['glass'], tag='rvc')
    for f in (-0.34, 0.0, 0.34):
        pen.disc(cx + w * f, by - h * 0.20, h * 0.22, h * 0.22, pen.P['dark'],
                 tag='rvw')


def pr_seatrow(pen, cx, by, h, col=None):
    """A row of seats seen from behind - cinema, plane, waiting area."""
    c = _p(pen, 'cloth', col)
    w = h * 3.4
    for i in range(5):
        x = cx - w / 2 + w * (i + 0.5) / 5
        pen.box(x - w * 0.085, by - h, x + w * 0.085, by, c, tag='sr')
        pen.box(x - w * 0.085, by - h, x + w * 0.085, by - h * 0.86,
                shade(c, 0.84), line=False, tag='srt')


def pr_screen(pen, cx, by, h, col=None):
    """A cinema screen. Big, bright, and it is the wall."""
    c = _p(pen, 'white', col)
    w = h * 2.4
    pen.box(cx - w / 2 - h * 0.06, by - h - h * 0.06, cx + w / 2 + h * 0.06,
            by, pen.P['dark'], tag='scf')
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.04, c, tag='sc')


# ---- making content ------------------------------------------------------
# Four rooms' worth of furniture, and the brief for it was to add as little as
# possible: a bedroom is a bedroom whoever is filming in it, and the existing
# desk, sofa, bed and wardrobe do most of this pack's work already. What was
# genuinely missing is the kit - a light, a stand, a laptop - a mirror with
# bulbs round it, somewhere clothes live, and the inside of a car.

def pr_ringlight(pen, cx, by, h, col=None):
    """The single most recognisable object a creator owns. It is a RING - the
    hole is the whole prop, and an earlier solid disc read as a road sign."""
    c = _p(pen, 'metal', col)
    r = h * 0.30
    cy = by - h * 0.70
    pen.stroke([(cx, by), (cx, cy + r * 0.6)], h * 0.045, shade(c, 0.80))
    pen.stroke([(cx - h * 0.16, by), (cx + h * 0.16, by)], h * 0.035, shade(c, 0.80))
    pen.disc(cx, cy, r, r, pen.P['yellow'], tag='rgo')
    # the hole. It has to be the colour of whatever is behind it or it is not
    # a hole - the first version filled it with a named colour and the whole
    # prop read as a road sign.
    pen.disc(cx, cy, r * 0.60, r * 0.60, shade(pen.P['wall'], 1.0), tag='rgi')


def pr_tripod(pen, cx, by, h, col=None):
    """Three legs and a phone on top. The splayed legs are the read - a single
    post with something on it is a lamp."""
    c = _p(pen, 'metal', col)
    top = by - h * 0.72
    for f in (-0.26, 0.0, 0.26):
        pen.stroke([(cx, top), (cx + h * f, by)], h * 0.032, shade(c, 0.78))
    pen.stroke([(cx, top), (cx, top - h * 0.10)], h * 0.030, shade(c, 0.78))
    pen.box(cx - h * 0.055, top - h * 0.28, cx + h * 0.055, top - h * 0.08,
            shade(c, 0.42), tag='tpp')
    pen.box(cx - h * 0.038, top - h * 0.26, cx + h * 0.038, top - h * 0.10,
            pen.P['sky'], tag='tps')


def pr_softbox(pen, cx, by, h, col=None):
    c = _p(pen, 'white', col)
    top = by - h * 0.62
    pen.stroke([(cx, by), (cx, top)], h * 0.030, pen.P['metal'])
    pen.stroke([(cx - h * 0.14, by), (cx + h * 0.14, by)], h * 0.030, pen.P['metal'])
    pen.box(cx - h * 0.24, top - h * 0.38, cx + h * 0.24, top, c, tag='sbx')


def pr_backdrop(pen, cx, by, h, col=None):
    """A roll of paper hung behind whoever is being filmed. Flat and plain on
    purpose - it exists so the character has something to stand against."""
    c = _p(pen, 'cloth2', col)
    w = h * 0.86
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.02, c, tag='bkd')
    pen.stroke([(cx - w / 2, by - h), (cx + w / 2, by - h)], h * 0.035,
               shade(c, 0.70))


def pr_laptop(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 1.30
    pen.box(cx - w / 2, by - h * 0.16, cx + w / 2, by, shade(c, 0.86), tag='lpb')
    pen.box(cx - w * 0.44, by - h, cx + w * 0.44, by - h * 0.14,
            shade(c, 0.56), tag='lps')
    pen.box(cx - w * 0.37, by - h * 0.92, cx + w * 0.37, by - h * 0.22,
            pen.P['sky'], tag='lpg')


def pr_bulbmirror(pen, cx, by, h, col=None):
    """A mirror with bulbs round it. Hung on a wall, so it gets no shadow.
    The bulbs are the whole difference between this and the plain `mirror` -
    without them it is a window."""
    c = _p(pen, 'sky', col)
    w = h * 0.94
    pen.box(cx - w / 2, by - h, cx + w / 2, by, shade(pen.P['wood'], 0.90),
            tag='bmf')
    pen.box(cx - w * 0.36, by - h * 0.86, cx + w * 0.36, by - h * 0.14, c,
            tag='bmg')
    n = 5
    for i in range(n):
        f = (i + 0.5) / n
        for sx in (cx - w * 0.44, cx + w * 0.44):
            pen.disc(sx, by - h * (0.90 - 0.80 * f), h * 0.045, h * 0.045,
                     pen.P['yellow'], tag='bmb')


def pr_rail(pen, cx, by, h, col=None):
    """A clothes rail. Hangers over a bar, and the shoulders of the clothes
    have to be VISIBLE - a bar with rectangles under it reads as a curtain."""
    c = _p(pen, 'metal', col)
    w = h * 1.5
    bar = by - h * 0.86
    pen.stroke([(cx - w / 2, bar), (cx + w / 2, bar)], h * 0.035, shade(c, 0.72))
    for e in (-1, 1):
        pen.stroke([(cx + e * w * 0.46, bar), (cx + e * w * 0.46, by)],
                   h * 0.032, shade(c, 0.72))
    cols = ['cloth', 'cloth2', 'yellow', 'green', 'blue']
    n = 6
    for i in range(n):
        x = cx - w * 0.38 + w * 0.76 * i / (n - 1)
        cc = pen.P.get(cols[i % len(cols)], pen.P['cloth'])
        pen.stroke([(x, bar), (x, bar + h * 0.06)], h * 0.018, shade(c, 0.60))
        pen.poly([(x - h * 0.10, bar + h * 0.07), (x + h * 0.10, bar + h * 0.07),
                  (x + h * 0.14, bar + h * 0.52), (x - h * 0.14, bar + h * 0.52)],
                 cc, tag='rlc')


def pr_clothespile(pen, cx, by, h, col=None):
    """A heap on the floor. Three overlapping lumps in three colours, because
    one lump in one colour is a beanbag."""
    cols = ['cloth', 'cloth2', 'yellow']
    for i, (dx, dy, f) in enumerate(((-0.30, 0.00, 1.00), (0.26, -0.06, 0.86),
                                     (0.00, -0.30, 0.72))):
        pen.disc(cx + h * dx, by + h * dy - h * 0.22 * f, h * 0.52 * f,
                 h * 0.30 * f, pen.P.get(cols[i], pen.P['cloth']), tag='cpl')


def pr_shoes(pen, cx, by, h, col=None):
    c = _p(pen, 'ink', col) if 'ink' in pen.P else _p(pen, 'metal', col)
    for e in (-1, 1):
        pen.poly([(cx + e * h * 0.10 - h * 0.34, by),
                  (cx + e * h * 0.10 + h * 0.34, by),
                  (cx + e * h * 0.10 + h * 0.24, by - h * 0.44),
                  (cx + e * h * 0.10 - h * 0.20, by - h * 0.40)],
                 shade(c, 0.86), tag='sho')


def pr_parcels(pen, cx, by, h, col=None):
    c = _p(pen, 'wood', col)
    pen.box(cx - h * 0.44, by - h * 0.62, cx + h * 0.38, by, c, tag='pc1')
    pen.stroke([(cx - h * 0.03, by - h * 0.62), (cx - h * 0.03, by)],
               h * 0.05, shade(c, 0.74))
    pen.box(cx - h * 0.18, by - h, cx + h * 0.44, by - h * 0.58,
            shade(c, 0.90), tag='pc2')


def pr_windscreen(pen, cx, by, h, col=None):
    """Bright glass in a thick dark frame with a mirror hanging off the top.

    The first carinterior was two seats and a dashboard and it read as a room
    with chairs in it. A car is not its furniture - it is the WINDOW, because
    that is the only shape in the world with those proportions and a mirror
    hanging in the middle of it."""
    c = _p(pen, 'sky', col)
    w = h * 2.5
    pen.box(cx - w / 2, by - h, cx + w / 2, by, shade(pen.P['metal'], 0.34),
            tag='wsf')
    pen.box(cx - w * 0.45, by - h * 0.88, cx + w * 0.45, by - h * 0.12, c,
            tag='wsg')
    # the road, so the glass has something in it
    pen.box(cx - w * 0.45, by - h * 0.34, cx + w * 0.45, by - h * 0.12,
            shade(pen.P['floor'], 0.86), tag='wsr')
    for i in range(3):
        x = cx - w * 0.20 + i * w * 0.20
        pen.stroke([(x, by - h * 0.30), (x + w * 0.06, by - h * 0.16)],
                   h * 0.035, pen.P['white'])
    # the rear-view mirror, hanging where nothing else ever hangs
    pen.stroke([(cx, by - h), (cx, by - h * 0.86)], h * 0.05,
               shade(pen.P['metal'], 0.34))
    pen.box(cx - w * 0.10, by - h * 0.90, cx + w * 0.10, by - h * 0.78,
            shade(pen.P['metal'], 0.46), tag='wsm')


def pr_carseat(pen, cx, by, h, col=None):
    """A seat seen from behind and slightly to one side - which is how anybody
    filming from the passenger side sees it."""
    c = _p(pen, 'cloth2', col)
    w = h * 0.70
    pen.box(cx - w / 2, by - h * 0.34, cx + w / 2, by, shade(c, 0.88), tag='csb')
    pen.poly([(cx - w * 0.44, by - h * 0.30), (cx + w * 0.44, by - h * 0.30),
              (cx + w * 0.38, by - h), (cx - w * 0.38, by - h)], c, tag='csk')
    pen.box(cx - w * 0.17, by - h * 1.16, cx + w * 0.17, by - h * 0.96,
            shade(c, 0.80), tag='csh')


def pr_dash(pen, cx, by, h, col=None):
    """The top of a dashboard with a wheel behind it. `by` is where the dash
    sits, so the wheel comes up out of it and the shot is from a seat."""
    c = _p(pen, 'metal', col)
    w = h * 2.6
    pen.box(cx - w / 2, by - h * 0.30, cx + w / 2, by + h * 0.6,
            shade(c, 0.46), tag='dsh')
    pen.disc(cx - w * 0.22, by - h * 0.34, h * 0.40, h * 0.24,
             shade(c, 0.34), tag='whl')
    pen.disc(cx - w * 0.22, by - h * 0.34, h * 0.22, h * 0.12,
             shade(c, 0.52), tag='whi')
    pen.box(cx + w * 0.10, by - h * 0.24, cx + w * 0.32, by - h * 0.04,
            pen.P['sky'], tag='dsc')

# ---- gaming, tech and cars -----------------------------------------------
# Three rooms a male creator lives in. The rule is the same as everywhere else
# in this file: the character is the subject, so each of these is four or five
# objects that say where we are and then get out of the way.

def pr_gamingchair(pen, cx, by, h, col=None):
    """The racing-seat kind. The high wings either side of the headrest are the
    whole read - a chair with a flat back is an office chair."""
    c = _p(pen, 'cloth2', col)
    w = h * 0.62
    pen.box(cx - w * 0.42, by - h * 0.18, cx + w * 0.42, by - h * 0.08,
            shade(c, 0.80), tag='gcs')
    pen.stroke([(cx, by - h * 0.14), (cx, by)], h * 0.05, pen.P['metal'])
    for f in (-0.34, 0.0, 0.34):
        pen.stroke([(cx, by), (cx + w * f, by + h * 0.02)], h * 0.035,
                   pen.P['metal'])
    pen.poly([(cx - w * 0.40, by - h * 0.18), (cx + w * 0.40, by - h * 0.18),
              (cx + w * 0.34, by - h * 0.92), (cx - w * 0.34, by - h * 0.92)],
             c, tag='gcb')
    for e in (-1, 1):                       # the wings
        pen.poly([(cx + e * w * 0.34, by - h * 0.30),
                  (cx + e * w * 0.52, by - h * 0.34),
                  (cx + e * w * 0.46, by - h * 0.88),
                  (cx + e * w * 0.32, by - h * 0.84)],
                 shade(c, 0.86), tag='gcw')
    pen.box(cx - w * 0.20, by - h, cx + w * 0.20, by - h * 0.86,
            shade(c, 0.74), tag='gch')


def pr_monitor(pen, cx, by, h, col=None):
    """A wide screen on a stand, lit. `monitor` already exists as the small
    desk one - this is the big one somebody games at."""
    c = _p(pen, 'sky', col)
    w = h * 1.60
    pen.stroke([(cx, by), (cx, by - h * 0.26)], h * 0.06, pen.P['metal'])
    pen.box(cx - w * 0.18, by - h * 0.05, cx + w * 0.18, by, pen.P['metal'],
            tag='mns')
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.24, shade(c, 0.30),
            tag='mnf')
    pen.box(cx - w * 0.46, by - h * 0.94, cx + w * 0.46, by - h * 0.30, c,
            tag='mng')


def pr_console(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    pen.box(cx - h * 0.66, by - h * 0.34, cx + h * 0.66, by, shade(c, 0.42),
            tag='cns')
    pen.stroke([(cx - h * 0.50, by - h * 0.16), (cx + h * 0.50, by - h * 0.16)],
               h * 0.05, pen.P['sky'])


def pr_deskrig(pen, cx, by, h, col=None):
    """A desk with a keyboard and a mouse on it, seen head on."""
    c = _p(pen, 'wood', col)
    w = h * 2.4
    pen.box(cx - w / 2, by - h * 0.10, cx + w / 2, by, c, tag='drt')
    for e in (-1, 1):
        pen.box(cx + e * w * 0.44, by, cx + e * w * 0.44 + h * 0.10, by + h * 0.9,
                shade(c, 0.86), tag='drl')
    pen.box(cx - w * 0.26, by - h * 0.20, cx + w * 0.20, by - h * 0.10,
            shade(pen.P['metal'], 0.50), tag='drk')
    pen.disc(cx + w * 0.32, by - h * 0.14, h * 0.09, h * 0.06,
             shade(pen.P['metal'], 0.66), tag='drm')


def pr_ledstrip(pen, cx, by, h, col=None):
    """A run of coloured light along a wall. It is the one thing that makes a
    room read as a gaming room rather than a spare bedroom with a desk in it."""
    w = h * 3.0
    cols = [(226, 88, 96), (150, 110, 220), (90, 170, 226), (110, 200, 140)]
    n = 8
    for i in range(n):
        x = cx - w / 2 + w * i / n
        pen.box(x, by - h * 0.18, x + w / n * 0.92, by,
                cols[i % len(cols)], line=False, tag='led')


def pr_cardoor(pen, cx, by, h, col=None):
    """A car seen from the side, low and long. Generic on purpose: a silhouette
    with four wheels and a greenhouse reads as a car and belongs to nobody."""
    c = _p(pen, 'blue', col)
    w = h * 3.1
    pen.poly([(cx - w / 2, by - h * 0.22), (cx - w * 0.40, by - h * 0.56),
              (cx - w * 0.14, by - h * 0.62), (cx + w * 0.10, by - h * 0.90),
              (cx + w * 0.30, by - h * 0.90), (cx + w * 0.44, by - h * 0.56),
              (cx + w / 2, by - h * 0.22)], c, tag='cdb')
    pen.box(cx - w / 2, by - h * 0.30, cx + w / 2, by - h * 0.06, c, tag='cdl')
    pen.poly([(cx + w * 0.10, by - h * 0.86), (cx + w * 0.29, by - h * 0.86),
              (cx + w * 0.40, by - h * 0.58), (cx + w * 0.12, by - h * 0.58)],
             pen.P['sky'], tag='cdw')
    pen.poly([(cx - w * 0.12, by - h * 0.62), (cx + w * 0.06, by - h * 0.62),
              (cx + w * 0.08, by - h * 0.58), (cx - w * 0.34, by - h * 0.56)],
             pen.P['sky'], tag='cdw2')
    for e in (-0.30, 0.32):
        pen.disc(cx + w * e, by - h * 0.06, h * 0.20, h * 0.20,
                 shade(pen.P['metal'], 0.30), tag='cdt')
        pen.disc(cx + w * e, by - h * 0.06, h * 0.09, h * 0.09,
                 shade(pen.P['metal'], 0.80), tag='cdr')


def pr_garagedoor(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 1.5
    pen.box(cx - w / 2, by - h, cx + w / 2, by, shade(c, 0.88), tag='ggd')
    for i in range(4):
        yy = by - h * (0.18 + i * 0.21)
        pen.stroke([(cx - w * 0.46, yy), (cx + w * 0.46, yy)], h * 0.03,
                   shade(c, 0.66))


def pr_fuelpump(pen, cx, by, h, col=None):
    c = _p(pen, 'red', col) if 'red' in pen.P else _p(pen, 'cloth', col)
    pen.box(cx - h * 0.24, by - h, cx + h * 0.24, by, c, tag='fpb')
    pen.box(cx - h * 0.16, by - h * 0.88, cx + h * 0.16, by - h * 0.60,
            pen.P['sky'], tag='fps')
    pen.stroke([(cx + h * 0.24, by - h * 0.50), (cx + h * 0.46, by - h * 0.36),
                (cx + h * 0.40, by - h * 0.10)], h * 0.06, shade(c, 0.62))

PROPS = {n[3:]: f for n, f in list(globals().items()) if n.startswith('pr_')}


def pr_promenade(pen, cx, by, h, col=None):
    """The raised walk a seafront row stands on. Structural, not decorative:
    without it the buildings float in the middle of the sand."""
    c = _p(pen, 'concrete', col)
    w = pen.w * 1.3
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='pm')
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.72, shade(c, 1.10),
            line=False, tag='pmt')
    n = 14
    for i in range(n):
        x = cx - w / 2 + w * (i + 0.5) / n
        pen.box(x - h * 0.05, by - h * 0.70, x + h * 0.05, by - h * 0.12,
                shade(c, 0.86), line=False, tag='pmr')


PROPS['promenade'] = pr_promenade


# ------------------------------------------------------------ landmark props
# Ordinary props are furniture: they fill a room but they do not identify it.
# A landmark is the thing you recognise the place BY - the wheel on the pier,
# the water tower over the farm, the arch over the entrance. One of them does
# more for a location than ten pieces of furniture, because it goes in the
# midground where the silhouette lives.

def pr_ferriswheel(pen, cx, by, h, col=None):
    c = _p(pen, 'red', col)
    R = h * 0.44
    cy = by - h * 0.56
    spokes = 16
    for i in range(spokes):                    # legs first, behind the wheel
        pass
    pen.stroke([(cx - h * 0.20, by), (cx, cy)], pen.lw() * 1.5, col=pen.P['metal'])
    pen.stroke([(cx + h * 0.20, by), (cx, cy)], pen.lw() * 1.5, col=pen.P['metal'])
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        pen.stroke([(cx, cy), (cx + math.cos(a) * R, cy + math.sin(a) * R)],
                   pen.lw() * 0.8, col=shade(c, 0.86))
    # the rim, as a ring of short chords so it reads as built, not printed
    prev = None
    for i in range(spokes + 1):
        a = 2 * math.pi * i / spokes
        p = (cx + math.cos(a) * R, cy + math.sin(a) * R)
        if prev:
            pen.stroke([prev, p], pen.lw() * 1.2, col=c)
        prev = p
    for i in range(spokes):                    # cars hanging off the rim
        a = 2 * math.pi * i / spokes
        x, y = cx + math.cos(a) * R, cy + math.sin(a) * R
        pen.disc(x, y + h * 0.045, h * 0.035, h * 0.030,
                 shade(c, 1.10), tag=f'fwc{i}')
    pen.disc(cx, cy, h * 0.055, h * 0.055, pen.P['yellow'], tag='fwh')


def pr_pier(pen, cx, by, h, col=None):
    """A deck on pilings running away to one side. The diagonal is the point:
    a horizontal band reads as a wall, a receding one reads as distance."""
    c = _p(pen, 'wood', col)
    w = h * 6.0
    top, bot = by - h * 0.30, by
    pen.poly([(cx - w / 2, top - h * 0.16), (cx + w / 2, top),
              (cx + w / 2, bot), (cx - w / 2, bot - h * 0.14)],
             c, tag='pier')
    pen.poly([(cx - w / 2, top - h * 0.16), (cx + w / 2, top),
              (cx + w / 2, top + h * 0.07), (cx - w / 2, top - h * 0.09)],
             shade(c, 1.12), line=False, tag='pierd')
    n = 11
    for i in range(n):
        f = i / (n - 1.0)
        x = cx - w / 2 + w * f
        y = bot - h * 0.14 + h * 0.14 * f
        pen.box(x - h * 0.030, y, x + h * 0.030, y + h * (0.34 - 0.10 * f),
                shade(c, 0.80), line=False, tag='pierp')


def pr_palm(pen, cx, by, h, col=None):
    c = _p(pen, 'foliage', col)
    lean = h * 0.10
    pen.stroke([(cx, by), (cx + lean * 0.4, by - h * 0.5),
                (cx + lean, by - h)], pen.lw() * 1.7, col=pen.P['bark'])
    tx, ty = cx + lean, by - h
    # Each frond is a drooping leaf: out from the crown, then down. The first
    # cut drew them as straight spikes and it read as a thistle, not a palm.
    for i, a in enumerate((-3.05, -2.45, -1.90, -1.30, -0.70, -0.10)):
        ln = h * (0.34 if i % 2 else 0.40)
        mx, my = tx + math.cos(a) * ln * 0.60, ty + math.sin(a) * ln * 0.34
        ex, ey = tx + math.cos(a) * ln, ty + math.sin(a) * ln * 0.30 + ln * 0.34
        pen.poly([(tx, ty - ln * 0.03),
                  (mx, my - ln * 0.15), (ex, ey),
                  (mx, my + ln * 0.11), (tx, ty + ln * 0.05)],
                 shade(c, 0.84 + 0.14 * (i % 2)), tag=f'pf{i}')


def pr_umbrella(pen, cx, by, h, col=None):
    c = _p(pen, 'red', col)
    w = h * 1.5
    pen.stroke([(cx, by), (cx, by - h)], pen.lw() * 1.2, col=pen.P['metal'])
    n = 6
    for i in range(n):
        x0 = cx - w / 2 + w * i / n
        x1 = cx - w / 2 + w * (i + 1) / n
        pen.poly([(cx, by - h), (x0, by - h * 0.68), (x1, by - h * 0.68)],
                 c if i % 2 else pen.P['white'], tag=f'um{i}')


def pr_building(pen, cx, by, h, col=None):
    """A facade with a sign band over the door - a shop, a diner, a unit in a
    row. The sign is what stops six of these reading as one long wall."""
    c = _p(pen, 'concrete', col)
    w = h * 1.15
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='bg')
    pen.box(cx - w / 2 - h * 0.04, by - h, cx + w / 2 + h * 0.04, by - h * 0.88,
            shade(c, 0.82), tag='bgr')
    r = _rng(f'bld{int(cx)}{int(h)}')
    pen.box(cx - w * 0.34, by - h * 0.80, cx + w * 0.34, by - h * 0.62,
            r.choice([pen.P['red'], pen.P['yellow'], pen.P['blue'],
                      pen.P['green']]), tag='bgs')
    for i in range(2):
        x = cx - w * 0.28 + w * 0.36 * i
        pen.box(x, by - h * 0.52, x + w * 0.20, by - h * 0.28,
                pen.P['glass'], tag='bgw')
    pen.box(cx - w * 0.10, by - h * 0.30, cx + w * 0.10, by,
            shade(c, 0.70), tag='bgd')


def pr_watertower(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 0.66
    for f in (-0.30, 0.30):
        pen.stroke([(cx + w * f * 1.6, by), (cx + w * f * 0.7, by - h * 0.58)],
                   pen.lw() * 1.3, col=c)
    pen.stroke([(cx - w * 0.42, by - h * 0.30), (cx + w * 0.42, by - h * 0.30)],
               pen.lw() * 0.9, col=c)
    pen.box(cx - w / 2, by - h * 0.90, cx + w / 2, by - h * 0.56,
            shade(c, 1.06), tag='wt')
    pen.poly([(cx - w / 2, by - h * 0.88), (cx + w / 2, by - h * 0.88),
              (cx, by - h)], shade(c, 0.86), tag='wtt')


def pr_arch(pen, cx, by, h, col=None):
    c = _p(pen, 'brick', col)
    w = h * 1.9
    for f in (-0.5, 0.5):
        pen.box(cx + w * f - h * 0.09, by - h * 0.86, cx + w * f + h * 0.09,
                by, c, tag='ar')
    pen.box(cx - w / 2 - h * 0.12, by - h, cx + w / 2 + h * 0.12, by - h * 0.82,
            shade(c, 1.08), tag='art')


def pr_hills(pen, cx, by, h, col=None):
    """Far hills. Flat, pale and overlapping - pure background, no detail."""
    c = _p(pen, 'grassdk', col)
    w = pen.w * 1.2
    r = _rng(f'hl{int(h)}')
    for layer in (0, 1):
        pts = [(cx - w / 2, by)]
        x = cx - w / 2
        hh = h * (0.62 if layer else 1.0)
        while x < cx + w / 2:
            x += w * r.uniform(0.10, 0.22)
            pts.append((x, by - hh * r.uniform(0.45, 1.0)))
        pts.append((cx + w / 2, by))
        pen.poly(pts, mix(shade(c, 0.86 + 0.22 * layer), pen.P['sky'],
                          0.42 - 0.22 * layer), line=False, tag=f'hl{layer}')


PROPS.update({n[3:]: f for n, f in list(globals().items())
              if n.startswith('pr_') and n[3:] not in PROPS})


def pr_deck(pen, cx, by, h, col=None):
    """A flat roof: the surface, its parapet, and the drop beyond it. Without
    this a rooftop scene stands the characters on the sky."""
    c = _p(pen, 'concrete', col)
    pen.box(-pen.w, by, pen.w * 2, pen.h + h, c, line=False, tag='dk')
    pen.box(-pen.w, by - h * 0.10, pen.w * 2, by + h * 0.06,
            shade(c, 1.10), line=False, tag='dkt')
    pen.stroke([(0, by - h * 0.10), (pen.w, by - h * 0.10)], pen.lw())
    r = _rng(f'deck{int(h)}')
    for i in range(6):                      # seams, so it is not a flat slab
        y = by + (pen.h - by) * (i + 0.5) / 6
        pen.stroke([(0, y), (pen.w, y)], pen.lw() * 0.5, col=shade(c, 0.90))


def pr_tiles(pen, cx, by, h, col=None):
    """A tiled wall behind a sink. `by` is the bottom of the tiling."""
    c = _p(pen, 'tile', col)
    w = pen.w * 1.2
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, line=False, tag='tl')
    n = 12
    for i in range(n + 1):
        x = cx - w / 2 + w * i / n
        pen.stroke([(x, by - h), (x, by)], pen.lw() * 0.4, col=shade(c, 0.88))
    for i in range(4):
        y = by - h * i / 4
        pen.stroke([(cx - w / 2, y), (cx + w / 2, y)], pen.lw() * 0.4,
                   col=shade(c, 0.88))
    pen.stroke([(cx - w / 2, by - h), (cx + w / 2, by - h)], pen.lw() * 0.8)


PROPS['deck'] = pr_deck
PROPS['tiles'] = pr_tiles


# -------------------------------------------------------------- medieval props
# The same contract as everything above: fn(pen, cx, by, h, col). These are the
# furniture of a period that had almost none - which is the useful thing about
# it. A hall is a fire, a table and a banner. A village is three roofs and a
# well. You do not need forty objects to build the middle ages, you need eight
# that are unmistakable, and the rest is firelight.

def _fire(pen, cx, by, h, seed='fi'):
    """Flames. Used by the hearth, the brazier, the campfire and the forge.

    Drawn as overlapping tongues from dark to bright, biggest first. One flat
    orange triangle is a traffic cone; three of them in three colours is fire.
    """
    P = pen.P
    r = _rng(f'{seed}{int(cx)}{int(h)}')
    for i, (f, col) in enumerate(((1.00, P['red']), (0.72, P['flame']),
                                  (0.42, P['yellow']))):
        w = h * 0.62 * f
        pen.poly([(cx - w, by),
                  (cx - w * 0.30, by - h * f * r.uniform(0.55, 0.75)),
                  (cx + w * r.uniform(-0.14, 0.14), by - h * f),
                  (cx + w * 0.34, by - h * f * r.uniform(0.50, 0.72)),
                  (cx + w, by)], col, line=(i == 0), tag=f'fl{i}')


def pr_hearth(pen, cx, by, h, col=None):
    """A great open fireplace. The single most useful object in the set - it
    is the light source, the kitchen and the reason anybody is in the room."""
    c = _p(pen, 'stone', col)
    w = h * 1.5
    pen.box(cx - w / 2, by - h, cx + w / 2, by, shade(c, 0.96), tag='he')
    # the opening, with a flat lintel over it
    pen.box(cx - w * 0.32, by - h * 0.66, cx + w * 0.32, by, pen.P['dark'],
            tag='heo')
    pen.box(cx - w * 0.42, by - h * 0.76, cx + w * 0.42, by - h * 0.62,
            shade(c, 0.86), tag='hel')
    for i in range(3):                       # courses on the chimney breast
        y = by - h * (0.82 + i * 0.06)
        pen.stroke([(cx - w / 2, y), (cx + w / 2, y)], pen.lw() * 0.5,
                   col=shade(c, 0.84))
    pen.box(cx - w * 0.26, by - h * 0.10, cx + w * 0.26, by,
            pen.P['timber'], tag='helog')
    _fire(pen, cx, by - h * 0.06, h * 0.44, 'hearth')


def pr_brazier(pen, cx, by, h, col=None):
    """A fire basket on three legs. What lights a dungeon or a camp."""
    c = _p(pen, 'iron', col)
    w = h * 0.66
    for f in (-0.34, 0.0, 0.34):
        pen.stroke([(cx + w * f, by), (cx + w * f * 0.34, by - h * 0.62)],
                   pen.lw() * 1.4, col=c)
    pen.poly([(cx - w * 0.5, by - h * 0.80), (cx + w * 0.5, by - h * 0.80),
              (cx + w * 0.32, by - h * 0.56), (cx - w * 0.32, by - h * 0.56)],
             c, tag='bz')
    _fire(pen, cx, by - h * 0.78, h * 0.42, 'braz')


def pr_campfire(pen, cx, by, h, col=None):
    c = _p(pen, 'timber', col)
    w = h * 1.5
    for f, g in ((-0.42, 0.16), (0.40, -0.14)):
        pen.poly([(cx + w * f, by), (cx + w * (f + 0.5), by + h * 0.06),
                  (cx + w * (f + 0.5 + g * 0.2), by - h * 0.16),
                  (cx + w * (f + g * 0.2), by - h * 0.20)], c, tag='cflog')
    _fire(pen, cx, by - h * 0.10, h, 'camp')
    # the ring of stones, so it reads as a fire somebody built
    for k in range(6):
        x = cx - w * 0.6 + w * 1.2 * k / 5.0
        pen.disc(x, by + h * 0.04, w * 0.09, h * 0.07, pen.P['stone2'],
                 tag='cfst')


def pr_banner(pen, cx, by, h, col=None):
    """A hanging cloth with a device on it. `by` is its BOTTOM, so it hangs.

    Hung in pairs down a hall it does more to say 'castle' than the walls do,
    and it is the only object in here that gets to be a strong colour.
    """
    c = _p(pen, 'red', col)
    w = h * 0.42
    pen.box(cx - w * 0.62, by - h - h * 0.06, cx + w * 0.62, by - h,
            pen.P['timber'], tag='bnr')          # the rail
    # the cloth, with a swallow-tail cut into the bottom
    pen.poly([(cx - w / 2, by - h), (cx + w / 2, by - h),
              (cx + w / 2, by - h * 0.10), (cx, by - h * 0.26),
              (cx - w / 2, by - h * 0.10)], c, tag='bnc')
    # the device: a plain cross, which is period-correct and legible at any size
    pen.box(cx - w * 0.09, by - h * 0.86, cx + w * 0.09, by - h * 0.34,
            pen.P['gold'], line=False, tag='bnd')
    pen.box(cx - w * 0.30, by - h * 0.68, cx + w * 0.30, by - h * 0.52,
            pen.P['gold'], line=False, tag='bnd2')


def pr_throne(pen, cx, by, h, col=None):
    """A tall stone seat. Everything about it is vertical - the height IS the
    argument, which is why the back runs off well above head height."""
    c = _p(pen, 'stone', col)
    w = h * 0.72
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.30, c, tag='th')
    for f in (-1, 1):                             # finials
        pen.poly([(cx + f * w * 0.5, by - h), (cx + f * w * 0.5, by - h * 1.10),
                  (cx + f * w * 0.34, by - h * 1.02)], shade(c, 1.08),
                 tag='thf')
    pen.box(cx - w * 0.60, by - h * 0.42, cx + w * 0.60, by - h * 0.30,
            shade(c, 1.06), tag='ths')            # the seat
    pen.box(cx - w * 0.54, by - h * 0.30, cx + w * 0.54, by, shade(c, 0.90),
            tag='thb')                            # the block under it
    pen.box(cx - w * 0.30, by - h * 0.92, cx + w * 0.30, by - h * 0.46,
            pen.P['red'], tag='thc')              # a cushion of cloth
    pen.box(cx - w * 0.07, by - h * 0.86, cx + w * 0.07, by - h * 0.62,
            pen.P['gold'], line=False, tag='thg')


def pr_longtable(pen, cx, by, h, col=None):
    """A trestle table laid for a feast. Bowls and cups on it, benches beside
    it - a bare board reads as a workbench."""
    c = _p(pen, 'timber', col)
    w = h * 3.4
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.80, c, tag='lt')
    for f in (-0.38, 0.38):
        pen.poly([(cx + w * f - h * 0.20, by), (cx + w * f + h * 0.20, by),
                  (cx + w * f + h * 0.06, by - h * 0.80),
                  (cx + w * f - h * 0.06, by - h * 0.80)], shade(c, 0.88),
                 tag='ltl')
    r = _rng(f'lt{int(cx)}{int(h)}')
    x = cx - w * 0.42
    while x < cx + w * 0.40:
        if r.random() < 0.5:
            pen.disc(x, by - h * 1.02, h * 0.16, h * 0.10, pen.P['wood'],
                     tag='ltb')
        else:
            pen.box(x - h * 0.09, by - h * 1.14, x + h * 0.09, by - h,
                    pen.P['metal'], tag='ltc')
        x += w * r.uniform(0.10, 0.16)


def pr_bench(pen, cx, by, h, col=None):       # noqa: F811 - medieval override
    """A plank on two legs. Overrides the park bench: in a hall, a tavern or a
    church, a bench has no back, and the backed version read as a bus stop."""
    c = _p(pen, 'timber', col)
    w = h * 2.2
    pen.box(cx - w / 2, by - h, cx + w / 2, by - h * 0.72, c, tag='bnh')
    for f in (-0.40, 0.40):
        pen.box(cx + w * f - h * 0.10, by - h * 0.74, cx + w * f + h * 0.10, by,
                shade(c, 0.86), tag='bnl')


def pr_anvil(pen, cx, by, h, col=None):
    c = _p(pen, 'iron', col)
    w = h * 1.5
    pen.box(cx - w * 0.22, by - h * 0.52, cx + w * 0.22, by,
            pen.P['timber'], tag='avs')          # the stump
    pen.poly([(cx - w * 0.44, by - h * 0.88), (cx + w * 0.30, by - h * 0.88),
              (cx + w * 0.56, by - h * 0.78), (cx + w * 0.28, by - h * 0.70),
              (cx + w * 0.22, by - h * 0.56), (cx - w * 0.26, by - h * 0.56),
              (cx - w * 0.32, by - h * 0.70)], c, tag='av')
    pen.box(cx - w * 0.22, by - h * 0.58, cx + w * 0.20, by - h * 0.50,
            shade(c, 0.86), tag='avf')


def pr_forge(pen, cx, by, h, col=None):
    """A stone hearth with a hood and a bellows. The blacksmith's whole shop."""
    c = _p(pen, 'stone', col)
    w = h * 1.4
    pen.box(cx - w / 2, by - h * 0.56, cx + w / 2, by, shade(c, 0.94), tag='fg')
    pen.poly([(cx - w * 0.56, by - h * 0.62), (cx + w * 0.56, by - h * 0.62),
              (cx + w * 0.24, by - h), (cx - w * 0.24, by - h)],
             shade(c, 0.80), tag='fgh')          # the hood
    pen.box(cx - w * 0.34, by - h * 0.62, cx + w * 0.34, by - h * 0.48,
            pen.P['ember'], line=False, tag='fgc')
    _fire(pen, cx, by - h * 0.54, h * 0.26, 'forge')
    # the bellows, off to one side
    pen.poly([(cx + w * 0.46, by - h * 0.44), (cx + w * 0.86, by - h * 0.52),
              (cx + w * 0.86, by - h * 0.20), (cx + w * 0.46, by - h * 0.30)],
             pen.P['timber'], tag='fgb')


def pr_cauldron(pen, cx, by, h, col=None):
    c = _p(pen, 'iron', col)
    w = h * 1.3
    for f in (-0.30, 0.30):                       # the tripod
        pen.stroke([(cx + w * f, by), (cx, by - h * 0.96)], pen.lw() * 1.2,
                   col=shade(c, 0.80))
    _fire(pen, cx, by, h * 0.34, 'cau')
    pen.disc(cx, by - h * 0.52, w * 0.5, h * 0.30, c, tag='ca')
    pen.box(cx - w * 0.52, by - h * 0.76, cx + w * 0.52, by - h * 0.66,
            shade(c, 1.08), tag='car')            # the rim
    pen.stroke([(cx - w * 0.46, by - h * 0.72), (cx, by - h * 0.94),
                (cx + w * 0.46, by - h * 0.72)], pen.lw(), col=shade(c, 0.80))


def pr_stall(pen, cx, by, h, col=None):
    """A market stall: a striped awning over a loaded board. The stripes are
    what make three of them read as a market rather than as three sheds."""
    c = _p(pen, 'timber', col)
    w = h * 1.9
    for f in (-0.46, 0.46):
        pen.box(cx + w * f, by - h, cx + w * f + h * 0.08, by, c, tag='slp')
    pen.box(cx - w / 2, by - h * 0.44, cx + w / 2, by - h * 0.30,
            shade(c, 0.90), tag='slb')            # the board
    n = 6
    for i in range(n):
        x0 = cx - w * 0.56 + w * 1.12 * i / n
        pen.box(x0, by - h * 1.06, x0 + w * 1.12 / n, by - h * 0.86,
                pen.P['red'] if i % 2 else pen.P['white'], line=False,
                tag='sla')
    pen.stroke([(cx - w * 0.56, by - h * 0.86), (cx + w * 0.56, by - h * 0.86)],
               pen.lw() * 0.8)
    r = _rng(f'stall{int(cx)}')
    for i in range(5):                            # the goods
        x = cx - w * 0.40 + w * 0.20 * i
        pen.disc(x, by - h * 0.50, w * 0.07, h * 0.06,
                 r.choice([pen.P['red'], pen.P['yellow'], pen.P['green'],
                           pen.P['wood']]), tag='slg')


def pr_cart(pen, cx, by, h, col=None):
    c = _p(pen, 'timber', col)
    w = h * 2.1
    pen.box(cx - w / 2, by - h * 0.86, cx + w / 2, by - h * 0.34, c, tag='ct')
    for i in range(4):
        x = cx - w * 0.40 + w * 0.26 * i
        pen.stroke([(x, by - h * 0.84), (x, by - h * 0.36)], pen.lw() * 0.6,
                   col=shade(c, 0.82))
    pen.stroke([(cx + w * 0.48, by - h * 0.70), (cx + w * 0.94, by - h * 0.52)],
               pen.lw() * 1.6, col=shade(c, 0.90))   # the shafts
    for f in (-0.24, 0.26):
        pen.disc(cx + w * f, by - h * 0.20, h * 0.24, h * 0.24,
                 shade(c, 0.84), tag='ctw')
        pen.disc(cx + w * f, by - h * 0.20, h * 0.06, h * 0.06,
                 pen.P['iron'], tag='cth')
        for k in range(4):                        # spokes
            a = k * math.pi / 4 + 0.4
            pen.stroke([(cx + w * f - math.cos(a) * h * 0.22,
                         by - h * 0.20 - math.sin(a) * h * 0.22),
                        (cx + w * f + math.cos(a) * h * 0.22,
                         by - h * 0.20 + math.sin(a) * h * 0.22)],
                       pen.lw() * 0.5, col=shade(c, 0.70))


def pr_well(pen, cx, by, h, col=None):
    c = _p(pen, 'stone', col)
    w = h * 1.0
    pen.box(cx - w / 2, by - h * 0.42, cx + w / 2, by, shade(c, 0.96), tag='we')
    _c = shade(c, 0.80)
    for i in range(3):
        y = by - h * (0.08 + i * 0.14)
        pen.stroke([(cx - w / 2, y), (cx + w / 2, y)], pen.lw() * 0.5, col=_c)
    pen.disc(cx, by - h * 0.44, w * 0.5, h * 0.08, pen.P['dark'], tag='weh')
    for f in (-0.42, 0.42):                       # the posts
        pen.box(cx + w * f, by - h * 0.92, cx + w * f + h * 0.09, by - h * 0.40,
                pen.P['timber'], tag='wep')
    pen.poly([(cx - w * 0.62, by - h * 0.90), (cx + w * 0.62, by - h * 0.90),
              (cx, by - h * 1.18)], pen.P['thatch'], tag='wer')
    pen.box(cx - h * 0.10, by - h * 0.86, cx + h * 0.10, by - h * 0.60,
            pen.P['timber'], tag='web')           # the bucket, on its rope
    pen.stroke([(cx, by - h * 0.88), (cx, by - h * 0.84)], pen.lw() * 0.6)


def pr_cottage(pen, cx, by, h, col=None):
    """A thatched, timber-framed house. Three of these are a village."""
    c = _p(pen, 'white', col)
    w = h * 1.45
    pen.box(cx - w / 2, by - h * 0.66, cx + w / 2, by, shade(c, 0.98), tag='co')
    # the frame: uprights and a brace, which is the whole look of the period
    tb = pen.P['timber']
    for f in (-0.5, -0.16, 0.18, 0.5):
        pen.box(cx + w * f - h * 0.035, by - h * 0.66, cx + w * f + h * 0.035,
                by, tb, line=False, tag='cof')
    pen.box(cx - w / 2, by - h * 0.40, cx + w / 2, by - h * 0.34, tb,
            line=False, tag='cob')
    pen.poly([(cx - w * 0.60, by - h * 0.62), (cx + w * 0.60, by - h * 0.62),
              (cx + w * 0.28, by - h * 1.02), (cx - w * 0.28, by - h * 1.02)],
             pen.P['thatch'], tag='cor')
    r = _rng(f'cot{int(cx)}')
    for i in range(7):                            # the thatch, as strokes
        f = -0.55 + 1.10 * i / 6.0
        pen.stroke([(cx + w * f, by - h * 0.63),
                    (cx + w * f * 0.48, by - h * 1.00)], pen.lw() * 0.45,
                   col=shade(pen.P['thatch'], 0.84))
    pen.box(cx - w * 0.10, by - h * 0.42, cx + w * 0.10, by, shade(tb, 0.82),
            tag='cod')                            # the door
    pen.box(cx + w * 0.26, by - h * 0.54, cx + w * 0.40, by - h * 0.40,
            pen.P['dark'], tag='cow')             # a shuttered window
    if r.random() < 0.7:
        pen.box(cx + w * 0.22, by - h * 1.16, cx + w * 0.32, by - h * 0.86,
                shade(c, 0.86), tag='coc')        # a chimney


def pr_tower(pen, cx, by, h, col=None):
    """A round castle tower with a crenellated top and arrow slits."""
    c = _p(pen, 'stone', col)
    w = h * 0.46
    pen.box(cx - w / 2, by - h * 0.88, cx + w / 2, by, c, tag='tw')
    _courses(pen, by - h * 0.88, by, c, rows=6, seed=f'tw{int(cx)}')
    pen.box(cx - w * 0.58, by - h * 0.96, cx + w * 0.58, by - h * 0.84,
            shade(c, 1.06), tag='twb')            # the corbel
    n = 5
    for i in range(n):                            # the merlons
        x0 = cx - w * 0.58 + w * 1.16 * i / n
        pen.box(x0, by - h * 1.06, x0 + w * 1.16 / (n * 1.9), by - h * 0.94,
                shade(c, 1.06), tag='twm')
    for i in range(2):                            # arrow slits
        y = by - h * (0.34 + i * 0.26)
        pen.box(cx - w * 0.06, y - h * 0.12, cx + w * 0.06, y,
                pen.P['dark'], line=False, tag='tws')


def pr_battlement(pen, cx, by, h, col=None):
    """A run of castle wall with a walkway on top. Wide - it is meant to leave
    the frame at both ends, because a wall you can see the end of is a fence."""
    c = _p(pen, 'stone', col)
    w = h * 3.2
    pen.box(cx - w / 2, by - h * 0.82, cx + w / 2, by, c, tag='bt')
    _courses(pen, by - h * 0.82, by, c, rows=6, seed=f'bt{int(cx)}')
    pen.box(cx - w / 2, by - h * 0.90, cx + w / 2, by - h * 0.78,
            shade(c, 1.06), tag='btw')
    n = 9
    for i in range(n):
        x0 = cx - w / 2 + w * i / n
        pen.box(x0, by - h, x0 + w / (n * 1.85), by - h * 0.88,
                shade(c, 1.06), tag='btm')


def pr_gate(pen, cx, by, h, col=None):
    """A gatehouse arch with the portcullis down. The grid is the point."""
    c = _p(pen, 'stone', col)
    w = h * 1.25
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='ga')
    _courses(pen, by - h, by, c, rows=8, seed=f'ga{int(cx)}')
    aw, ah = w * 0.30, h * 0.74
    pen.poly(_gothic(cx, by, aw, ah), pen.P['dark'], tag='gaa')
    ir = pen.P['iron']
    for i in range(5):
        x = cx - aw * 0.82 + aw * 1.64 * i / 4.0
        pen.stroke([(x, by - ah * 0.94), (x, by)], pen.lw() * 1.1, col=ir)
    for i in range(4):
        y = by - ah * (0.14 + i * 0.22)
        pen.stroke([(cx - aw * 0.86, y), (cx + aw * 0.86, y)], pen.lw() * 1.1,
                   col=ir)


def pr_bars(pen, cx, by, h, col=None):
    """An iron grille. A cell, a window in a cell door, the way out you can
    see through and not get to."""
    c = _p(pen, 'iron', col)
    w = h * 0.72
    pen.box(cx - w / 2, by - h, cx + w / 2, by, pen.P['dark'], tag='br')
    for i in range(5):
        x = cx - w * 0.42 + w * 0.84 * i / 4.0
        pen.stroke([(x, by - h * 0.96), (x, by)], pen.lw() * 1.3, col=c)
    for f in (0.30, 0.70):
        pen.stroke([(cx - w * 0.46, by - h * f), (cx + w * 0.46, by - h * f)],
                   pen.lw() * 1.3, col=c)


def pr_shackles(pen, cx, by, h, col=None):
    """Chains on a wall. `by` is where the cuffs hang, not the floor."""
    c = _p(pen, 'iron', col)
    for f in (-0.5, 0.5):
        x = cx + h * f
        pen.box(x - h * 0.06, by - h, x + h * 0.06, by - h * 0.92,
                pen.P['stone2'], tag='shp')       # the ring plate
        n = 5
        for i in range(n):                        # the chain, as links
            y = by - h * (0.92 - 0.82 * (i + 1) / n)
            pen.disc(x + h * 0.03 * (1 if i % 2 else -1), y, h * 0.05,
                     h * 0.07, c, tag='shl')
        pen.disc(x, by - h * 0.06, h * 0.11, h * 0.09, c, tag='shc')


def pr_straw(pen, cx, by, h, col=None):
    """A pile of straw. A bed, in most of the buildings in this set."""
    c = _p(pen, 'thatch', col)
    w = h * 3.0
    pen.poly([(cx - w / 2, by), (cx - w * 0.34, by - h * 0.86),
              (cx + w * 0.10, by - h), (cx + w * 0.42, by - h * 0.70),
              (cx + w / 2, by)], c, tag='sw')
    r = _rng(f'straw{int(cx)}')
    for i in range(14):
        x = cx + w * r.uniform(-0.44, 0.44)
        y = by - h * r.uniform(0.05, 0.80)
        pen.stroke([(x, y), (x + w * r.uniform(0.02, 0.09),
                             y - h * r.uniform(0.02, 0.14))],
                   pen.lw() * 0.4, col=shade(c, 0.80))


def pr_altar(pen, cx, by, h, col=None):
    c = _p(pen, 'stone', col)
    w = h * 1.9
    pen.box(cx - w * 0.34, by - h * 0.74, cx + w * 0.34, by, shade(c, 0.94),
            tag='al')
    pen.box(cx - w / 2, by - h * 0.86, cx + w / 2, by - h * 0.70,
            shade(c, 1.06), tag='alt')
    pen.box(cx - w * 0.30, by - h * 0.70, cx + w * 0.30, by - h * 0.52,
            pen.P['red'], tag='alc')              # the cloth
    for f in (-0.34, 0.34):                       # candles
        x = cx + w * f
        pen.box(x - h * 0.04, by - h * 1.16, x + h * 0.04, by - h * 0.86,
                pen.P['white'], tag='alcd')
        pen.poly([(x - h * 0.05, by - h * 1.16), (x, by - h * 1.30),
                  (x + h * 0.05, by - h * 1.16)], pen.P['yellow'],
                 line=False, tag='alfl')
    pen.box(cx - h * 0.05, by - h * 1.30, cx + h * 0.05, by - h * 0.86,
            pen.P['gold'], tag='alx')             # a cross behind it
    pen.box(cx - h * 0.20, by - h * 1.18, cx + h * 0.20, by - h * 1.08,
            pen.P['gold'], tag='alx2')


def pr_lectern(pen, cx, by, h, col=None):
    """A sloped stand with an open book. The scriptorium, the pulpit, the
    university - anywhere in this period that somebody is reading."""
    c = _p(pen, 'timber', col)
    w = h * 0.86
    pen.box(cx - h * 0.07, by - h * 0.78, cx + h * 0.07, by, c, tag='lep')
    pen.box(cx - w * 0.34, by - h * 0.06, cx + w * 0.34, by, shade(c, 0.86),
            tag='lef')
    pen.poly([(cx - w / 2, by - h * 0.74), (cx + w / 2, by - h * 0.86),
              (cx + w / 2, by - h * 0.74), (cx - w / 2, by - h * 0.62)],
             shade(c, 0.94), tag='les')
    pen.poly([(cx - w * 0.46, by - h * 0.80), (cx + w * 0.02, by - h * 0.88),
              (cx + w * 0.02, by - h * 0.78), (cx - w * 0.46, by - h * 0.70)],
             pen.P['paper'], tag='leb')
    pen.poly([(cx + w * 0.02, by - h * 0.88), (cx + w * 0.48, by - h * 0.94),
              (cx + w * 0.48, by - h * 0.84), (cx + w * 0.02, by - h * 0.78)],
             pen.P['paper'], tag='leb2')


def pr_stainedglass(pen, cx, by, h, col=None):
    """A tall pointed window in coloured glass. Hangs on a wall - `by` is its
    bottom edge. The one thing in the period that was allowed to be bright."""
    c = _p(pen, 'stone', col)
    w = h * 0.46
    pts = _gothic(cx, by, w / 2, h)
    pen.poly(_gothic(cx, by, w * 0.62, h * 1.06), shade(c, 1.10), tag='sgf')
    pen.poly(pts, shade(c, 0.60), tag='sg')
    # the glass itself, as panes filling the opening. Bright, and the only
    # thing in a stone building allowed to be - which is exactly what it was
    # for: colour, indoors, before anybody had any.
    r = _rng(f'sg{int(cx)}{int(h)}')
    cols = [pen.P['red'], pen.P['blue'], pen.P['gold'], pen.P['green'],
            pen.P['purple']]
    rows = 5
    for i in range(rows):
        f = i / float(rows)                   # narrower as it climbs into the
        span = w * 0.42 * (1.0 - 0.62 * max(0.0, f - 0.42) / 0.58)   # point
        for j in (-1, 1):
            x0 = cx + (0.04 if j > 0 else -span) * 1.0
            x1 = cx + (span if j > 0 else -0.04)
            y0 = by - h * (0.06 + i * 0.17)
            pen.box(x0, y0 - h * 0.14, x1, y0, r.choice(cols), line=False,
                    tag='sgp')
    pen.stroke([(cx, by), (cx, by - h * 0.88)], pen.lw() * 0.8,
               col=shade(c, 0.70))            # the mullion
    pen.stroke(pts + [pts[0]], pen.lw() * 0.9)


def pr_torchbracket(pen, cx, by, h, col=None):
    """A lit torch on a wall. `by` is the bracket, and the flame is above it."""
    c = _p(pen, 'iron', col)
    pen.box(cx - h * 0.06, by - h * 0.30, cx + h * 0.06, by, c, tag='tb')
    pen.stroke([(cx, by), (cx + h * 0.22, by + h * 0.20)], pen.lw() * 1.4,
               col=c)
    pen.box(cx - h * 0.05, by - h * 0.42, cx + h * 0.05, by - h * 0.24,
            pen.P['timber'], tag='tbs')
    _fire(pen, cx, by - h * 0.36, h * 0.52, f'tor{int(cx)}')


def pr_chandelier(pen, cx, by, h, col=None):
    """An iron ring of candles on a chain. Hangs - `by` is the ring."""
    c = _p(pen, 'iron', col)
    w = h * 1.7
    pen.stroke([(cx, by - h * 1.4), (cx, by)], pen.lw() * 1.1, col=c)
    pen.box(cx - w / 2, by - h * 0.10, cx + w / 2, by, c, tag='ch')
    for i in range(5):
        x = cx - w * 0.40 + w * 0.80 * i / 4.0
        pen.box(x - h * 0.05, by - h * 0.44, x + h * 0.05, by - h * 0.06,
                pen.P['white'], tag='chc')
        pen.poly([(x - h * 0.06, by - h * 0.44), (x, by - h * 0.62),
                  (x + h * 0.06, by - h * 0.44)], pen.P['yellow'],
                 line=False, tag='chf')


def pr_gallows(pen, cx, by, h, col=None):
    c = _p(pen, 'timber', col)
    w = h * 0.90
    pen.box(cx - w * 0.5, by - h, cx - w * 0.34, by, c, tag='gl')
    pen.box(cx - w * 0.5, by - h, cx + w * 0.5, by - h * 0.88, c, tag='glb')
    pen.stroke([(cx - w * 0.44, by - h * 0.88), (cx - w * 0.14, by - h * 0.62)],
               pen.lw() * 1.4, col=shade(c, 0.86))
    pen.stroke([(cx + w * 0.30, by - h * 0.86), (cx + w * 0.30, by - h * 0.48)],
               pen.lw() * 1.1, col=pen.P['paper'])
    pen.disc(cx + w * 0.30, by - h * 0.42, h * 0.07, h * 0.07,
             pen.P['white'], tag='gln')
    pen.box(cx - w * 0.10, by - h * 0.14, cx + w * 0.34, by, shade(c, 0.80),
            tag='glp')                            # the platform


def pr_stocks(pen, cx, by, h, col=None):
    c = _p(pen, 'timber', col)
    w = h * 1.3
    for f in (-0.5, 0.5):
        pen.box(cx + w * f - h * 0.07, by - h, cx + w * f + h * 0.07, by, c,
                tag='stp')
    pen.box(cx - w * 0.5, by - h * 0.80, cx + w * 0.5, by - h * 0.58,
            shade(c, 0.92), tag='stb')
    for f in (-0.24, 0.0, 0.24):
        pen.disc(cx + w * f, by - h * 0.69, h * 0.10, h * 0.10,
                 pen.P['dark'], tag='sth')


def pr_catapult(pen, cx, by, h, col=None):
    """A trebuchet: a great counterweighted beam on an A-frame. The diagonal
    is the whole silhouette, so it is drawn long and steep."""
    c = _p(pen, 'timber', col)
    w = h * 1.5
    for f in (-0.34, 0.34):                       # the A-frame
        pen.stroke([(cx + w * f, by), (cx, by - h * 0.72)], pen.lw() * 2.2,
                   col=c)
    pen.box(cx - w * 0.5, by - h * 0.10, cx + w * 0.5, by, shade(c, 0.86),
            tag='cpb')
    pen.stroke([(cx - w * 0.66, by - h * 0.24), (cx + w * 0.52, by - h)],
               pen.lw() * 2.4, col=shade(c, 1.06))   # the beam
    pen.box(cx - w * 0.80, by - h * 0.34, cx - w * 0.54, by - h * 0.06,
            pen.P['stone2'], tag='cpw')           # the counterweight
    pen.stroke([(cx + w * 0.52, by - h), (cx + w * 0.74, by - h * 0.62)],
               pen.lw() * 0.7, col=pen.P['paper'])   # the sling
    for f in (-0.30, 0.32):
        pen.disc(cx + w * f, by - h * 0.02, h * 0.12, h * 0.12,
                 shade(c, 0.80), tag='cpwh')


def pr_ladder(pen, cx, by, h, col=None):
    """A siege ladder, leaning. Leaning is the point - a vertical ladder is a
    tool and a leaning one is an attack."""
    c = _p(pen, 'timber', col)
    lean = h * 0.34
    for f in (-0.10, 0.10):
        pen.stroke([(cx + h * f, by), (cx + h * f + lean, by - h)],
                   pen.lw() * 1.6, col=c)
    for i in range(7):
        t = (i + 0.5) / 7.0
        pen.stroke([(cx - h * 0.10 + lean * t, by - h * t),
                    (cx + h * 0.10 + lean * t, by - h * t)],
                   pen.lw() * 1.1, col=shade(c, 0.88))


def pr_palisade(pen, cx, by, h, col=None):
    """A row of sharpened stakes. A camp, a motte, a village that expects
    trouble."""
    c = _p(pen, 'timber', col)
    w = h * 2.6
    # Six fat stakes, not eleven thin ones. At the size a palisade is actually
    # placed the thin version was narrower than its own outline, and eleven
    # outlines side by side came out as a black scribble on the grass.
    n = 6
    r = _rng(f'pal{int(cx)}')
    sw = w / (n * 2.1)
    for i in range(n):
        x = cx - w / 2 + w * (i + 0.5) / n
        hh = h * r.uniform(0.88, 1.0)
        pen.poly([(x - sw, by), (x + sw, by),
                  (x + sw, by - hh * 0.82), (x, by - hh),
                  (x - sw, by - hh * 0.82)], c, line=False, tag='pl')
        pen.stroke([(x - sw, by), (x - sw, by - hh * 0.82), (x, by - hh),
                    (x + sw, by - hh * 0.82), (x + sw, by)],
                   pen.lw() * 0.8, col=shade(c, 0.62))
    pen.box(cx - w / 2, by - h * 0.46, cx + w / 2, by - h * 0.38,
            shade(c, 0.80), line=False, tag='plr')


def pr_pavilion(pen, cx, by, h, col=None):
    """A knight's round tent with a pennant. The camp version of a banner."""
    c = _p(pen, 'white', col)
    w = h * 1.7
    pen.poly([(cx - w / 2, by), (cx - w * 0.30, by - h * 0.80),
              (cx, by - h * 0.94), (cx + w * 0.30, by - h * 0.80),
              (cx + w / 2, by)], shade(c, 0.98), tag='pv')
    for f in (-0.30, 0.0, 0.30):                  # the seams
        pen.stroke([(cx + w * f * 1.6, by), (cx + w * f * 0.16, by - h * 0.90)],
                   pen.lw() * 0.6, col=shade(c, 0.84))
    for i in range(4):                            # a striped valance
        x0 = cx - w * 0.34 + w * 0.68 * i / 4.0
        pen.box(x0, by - h * 0.84, x0 + w * 0.17, by - h * 0.72,
                pen.P['red'] if i % 2 else shade(c, 0.92), line=False,
                tag='pvv')
    pen.poly([(cx - w * 0.16, by), (cx - w * 0.06, by - h * 0.44),
              (cx + w * 0.06, by - h * 0.44), (cx + w * 0.16, by)],
             pen.P['dark'], tag='pvd')            # the door flap
    pen.stroke([(cx, by - h * 0.94), (cx, by - h * 1.22)], pen.lw() * 1.1)
    pen.poly([(cx, by - h * 1.22), (cx + w * 0.30, by - h * 1.14),
              (cx, by - h * 1.06)], pen.P['red'], tag='pvp')


def pr_weaponrack(pen, cx, by, h, col=None):
    """Spears in a rack. The cheapest way to say a room belongs to soldiers."""
    c = _p(pen, 'timber', col)
    w = h * 1.0
    pen.box(cx - w / 2, by - h * 0.30, cx + w / 2, by - h * 0.22, c, tag='wr')
    pen.box(cx - w / 2, by - h * 0.06, cx + w / 2, by, c, tag='wr2')
    r = _rng(f'wrk{int(cx)}')
    for i in range(5):
        x = cx - w * 0.38 + w * 0.76 * i / 4.0
        tilt = w * r.uniform(-0.04, 0.04)
        pen.stroke([(x, by), (x + tilt, by - h * 0.92)], pen.lw() * 1.1,
                   col=shade(c, 0.86))
        pen.poly([(x + tilt - h * 0.05, by - h * 0.90),
                  (x + tilt, by - h * 1.02),
                  (x + tilt + h * 0.05, by - h * 0.90)], pen.P['iron'],
                 tag='wrt')


def pr_castle(pen, cx, by, h, col=None):
    """A castle on the skyline. Far scenery, not architecture - a keep, two
    towers and a curtain wall, and no detail below the silhouette."""
    c = _p(pen, 'stone', col)
    w = h * 2.4
    far = mix(shade(c, 0.92), pen.P['sky'], 0.30)
    pen.box(cx - w / 2, by - h * 0.46, cx + w / 2, by, far, line=False,
            tag='cs')
    for i in range(9):
        x0 = cx - w / 2 + w * i / 9.0
        pen.box(x0, by - h * 0.54, x0 + w / 18.0, by - h * 0.44, far,
                line=False, tag='csm')
    for f, hh in ((-0.34, 0.86), (0.36, 0.74), (0.02, 1.0)):
        tw = w * 0.15
        pen.box(cx + w * f - tw / 2, by - h * hh, cx + w * f + tw / 2, by, far,
                line=False, tag='cst')
        for i in range(3):
            x0 = cx + w * f - tw / 2 + tw * i / 3.0
            pen.box(x0, by - h * (hh + 0.07), x0 + tw / 6.0, by - h * hh, far,
                    line=False, tag='cstm')
    pen.stroke([(cx - w / 2, by - h * 0.46), (cx + w / 2, by - h * 0.46)],
               pen.lw() * 0.5, col=shade(far, 0.90))


def pr_church(pen, cx, by, h, col=None):
    """A parish church: nave, tower, one pointed window. Village skyline."""
    c = _p(pen, 'stone', col)
    w = h * 1.5
    pen.box(cx - w * 0.5, by - h * 0.52, cx + w * 0.20, by, shade(c, 0.98),
            tag='cn')
    pen.poly([(cx - w * 0.56, by - h * 0.50), (cx + w * 0.26, by - h * 0.50),
              (cx + w * 0.14, by - h * 0.72), (cx - w * 0.44, by - h * 0.72)],
             pen.P['stone2'], tag='cnr')
    pen.box(cx + w * 0.22, by - h * 0.86, cx + w * 0.50, by, c, tag='ct2')
    for i in range(3):
        x0 = cx + w * 0.22 + w * 0.28 * i / 3.0
        pen.box(x0, by - h * 0.94, x0 + w * 0.28 / 6.0, by - h * 0.84,
                shade(c, 1.06), tag='ctm')
    pen.box(cx + w * 0.34, by - h * 1.22, cx + w * 0.38, by - h * 0.94,
            pen.P['gold'], line=False, tag='ccr')
    pen.box(cx + w * 0.28, by - h * 1.14, cx + w * 0.44, by - h * 1.10,
            pen.P['gold'], line=False, tag='ccr2')
    pen.box(cx - w * 0.24, by - h * 0.40, cx - w * 0.08, by - h * 0.12,
            pen.P['dark'], tag='cnw')


def pr_windmill(pen, cx, by, h, col=None):
    c = _p(pen, 'timber', col)
    w = h * 0.66
    pen.poly([(cx - w / 2, by), (cx + w / 2, by), (cx + w * 0.26, by - h * 0.70),
              (cx - w * 0.26, by - h * 0.70)], shade(c, 0.96), tag='wm')
    pen.poly([(cx - w * 0.34, by - h * 0.68), (cx + w * 0.34, by - h * 0.68),
              (cx, by - h * 0.86)], pen.P['thatch'], tag='wmc')
    for k in range(4):                            # the sails
        a = k * math.pi / 2 + 0.5
        pen.stroke([(cx, by - h * 0.74),
                    (cx + math.cos(a) * h * 0.52, by - h * 0.74
                     + math.sin(a) * h * 0.52)], pen.lw() * 1.8,
                   col=shade(c, 0.84))
    pen.box(cx - w * 0.10, by - h * 0.26, cx + w * 0.10, by, shade(c, 0.78),
            tag='wmd')


def pr_grave(pen, cx, by, h, col=None):
    """A mound and a wooden cross. One of these is a grave; five is a plague."""
    c = _p(pen, 'mud', col)
    w = h * 1.6
    pen.poly([(cx - w / 2, by), (cx - w * 0.28, by - h * 0.26),
              (cx + w * 0.28, by - h * 0.26), (cx + w / 2, by)], c, tag='gv')
    tb = pen.P['timber']
    pen.box(cx - h * 0.06, by - h, cx + h * 0.06, by - h * 0.20, tb, tag='gvc')
    pen.box(cx - h * 0.26, by - h * 0.84, cx + h * 0.26, by - h * 0.72, tb,
            tag='gvc2')


# ---------------------------------------------------------- the witch trial
# A trial for witchcraft was a legal process, not a fairy tale, and the props
# are the giveaway: a stake in a market square, a ducking stool on the river, a
# stool in a room where somebody is being watched for three days. Drawing it as
# broomsticks and black cats would be the wrong video - but the pointed hat is
# what a viewer arrives expecting, so it is here too, as a thing to knock down.

def pr_stake(pen, cx, by, h, col=None):
    """A post in a heap of bundled faggots. Unlit - the burning is an effect,
    and a prop that is already on fire cannot be the thing that happens next."""
    c = _p(pen, 'timber', col)
    w = h * 1.2
    pen.box(cx - h * 0.075, by - h, cx + h * 0.075, by, shade(c, 1.06),
            tag='sk')
    r = _rng(f'stake{int(cx)}')
    # The faggots are a HEAP, not a picket fence. Drawn as one pale mound with
    # log ends showing, because nine separate outlined bundles merged into a
    # dark brown lump and the post disappeared into it.
    pen.poly([(cx - w * 0.56, by), (cx - w * 0.42, by - h * 0.34),
              (cx, by - h * 0.40), (cx + w * 0.42, by - h * 0.32),
              (cx + w * 0.56, by)], mix(c, pen.P['thatch'], 0.35), tag='skh')
    for i in range(7):
        f = -0.44 + 0.88 * i / 6.0
        x = cx + w * f
        y = by - h * r.uniform(0.06, 0.26)
        pen.disc(x, y, w * 0.055, h * 0.05, shade(c, 0.86), tag='skb')
    # the rope round the post, at the height a person's hands would be
    for y in (0.52, 0.62):
        pen.stroke([(cx - h * 0.13, by - h * y), (cx + h * 0.13, by - h * y)],
                   pen.lw() * 1.2, col=pen.P['paper'])
    # the rope round the post, at the height a person's hands would be
    for y in (0.52, 0.62):
        pen.stroke([(cx - h * 0.13, by - h * y), (cx + h * 0.13, by - h * y)],
                   pen.lw() * 1.2, col=pen.P['paper'])


def pr_pond(pen, cx, by, h, col=None):
    """Still water on the ground, seen from the bank. Wide and flat - `h` is
    how deep it runs into the frame, not how tall it is."""
    c = _p(pen, 'water', col)
    w = h * 5.0
    pen.disc(cx, by - h * 0.5, w * 0.5, h * 0.5, c, tag='pd')
    r = _rng(f'pond{int(cx)}')
    for i in range(5):                        # ripples, flat and pale
        y = by - h * (0.15 + i * 0.16)
        x0 = cx + w * r.uniform(-0.30, 0.10)
        pen.stroke([(x0, y), (x0 + w * r.uniform(0.08, 0.22), y)],
                   pen.lw() * 0.6, col=mix(c, pen.P['white'], 0.40))


def pr_duckingstool(pen, cx, by, h, col=None):
    """A chair on the end of a long beam over the water. The swimming test:
    float and you are guilty, sink and you are innocent and drowned."""
    c = _p(pen, 'timber', col)
    w = h * 2.2
    pen.box(cx - h * 0.10, by - h * 0.62, cx + h * 0.10, by, shade(c, 0.88),
            tag='dsp')                            # the pivot post
    pen.stroke([(cx - w * 0.42, by - h * 0.28), (cx + w * 0.50, by - h * 0.92)],
               pen.lw() * 2.2, col=c)             # the beam
    # the chair on the low end, seat and back
    pen.box(cx - w * 0.52, by - h * 0.34, cx - w * 0.30, by - h * 0.24,
            shade(c, 0.94), tag='dss')
    pen.box(cx - w * 0.52, by - h * 0.60, cx - w * 0.46, by - h * 0.28,
            shade(c, 0.94), tag='dsb')
    pen.stroke([(cx + w * 0.50, by - h * 0.92), (cx + w * 0.50, by - h * 0.50)],
               pen.lw() * 0.8, col=pen.P['paper'])   # the rope they haul on


def pr_broom(pen, cx, by, h, col=None):
    """A besom, leaning. A household object first and a joke second, which is
    the point of putting it in the corner of an ordinary cottage."""
    c = _p(pen, 'timber', col)
    lean = h * 0.22
    pen.stroke([(cx, by), (cx + lean, by - h)], pen.lw() * 1.5, col=c)
    r = _rng(f'brm{int(cx)}')
    for i in range(9):
        f = -0.5 + i / 8.0
        pen.stroke([(cx + lean * 0.10, by - h * 0.30),
                    (cx + h * 0.24 * f, by + h * r.uniform(-0.02, 0.02))],
                   pen.lw() * 0.6, col=pen.P['thatch'])
    for y in (0.28, 0.34):
        pen.stroke([(cx + lean * 0.12 - h * 0.07, by - h * y),
                    (cx + lean * 0.12 + h * 0.07, by - h * y)],
                   pen.lw() * 0.9, col=shade(c, 0.76))


def pr_cat(pen, cx, by, h, col=None):
    """A cat, sitting, in profile. Two triangles and a tail - the silhouette
    is unmistakable and nothing else in the set has that shape."""
    c = _p(pen, 'dark', col)
    w = h * 0.9
    pen.poly([(cx - w * 0.34, by), (cx + w * 0.30, by),
              (cx + w * 0.24, by - h * 0.56), (cx - w * 0.24, by - h * 0.50)],
             c, tag='ct')                          # the body
    pen.disc(cx - w * 0.10, by - h * 0.72, w * 0.24, h * 0.20, c, tag='cth')
    for f in (-0.28, 0.10):                        # the ears
        pen.poly([(cx + w * f, by - h * 0.82), (cx + w * (f + 0.08), by - h),
                  (cx + w * (f + 0.18), by - h * 0.80)], c, tag='cte')
    pen.stroke([(cx + w * 0.28, by - h * 0.10), (cx + w * 0.52, by - h * 0.40),
                (cx + w * 0.42, by - h * 0.72)], pen.lw() * 1.6, col=c)
    for f in (-0.20, 0.02):                        # the eyes, which is why the
        pen.disc(cx + w * f, by - h * 0.74, w * 0.05, h * 0.04,
                 pen.P['yellow'], line=False, tag='ctey')   # cat reads at all


def pr_herbs(pen, cx, by, h, col=None):
    """Bunches of drying herbs hung from a beam. `by` is the beam.

    The cunning-woman's cottage: the actual thing most of the accused were
    doing, and the actual reason a neighbour could point at them.
    """
    c = _p(pen, 'timber', col)
    w = h * 2.0
    pen.box(cx - w / 2, by - h * 0.10, cx + w / 2, by, c, tag='hbm')
    r = _rng(f'hb{int(cx)}')
    for i in range(6):
        x = cx - w * 0.40 + w * 0.80 * i / 5.0
        ln = h * r.uniform(0.42, 0.72)
        pen.stroke([(x, by), (x, by + ln * 0.28)], pen.lw() * 0.7,
                   col=pen.P['paper'])
        col2 = mix(pen.P['leaf'], pen.P['bark'], r.uniform(0.1, 0.5))
        pen.poly([(x, by + ln * 0.26), (x - w * 0.06, by + ln * 0.70),
                  (x, by + ln), (x + w * 0.06, by + ln * 0.70)], col2,
                 tag='hbb')


def pr_scales(pen, cx, by, h, col=None):
    """A great balance. Weighed against the parish bible: lighter and you are
    a witch. The one test anybody could actually pass."""
    c = _p(pen, 'iron', col)
    w = h * 1.5
    pen.box(cx - h * 0.07, by - h * 0.86, cx + h * 0.07, by, shade(c, 0.92),
            tag='scp')
    pen.box(cx - w * 0.26, by - h * 0.06, cx + w * 0.26, by, shade(c, 0.84),
            tag='scf')
    pen.stroke([(cx - w * 0.5, by - h * 0.80), (cx + w * 0.5, by - h * 0.92)],
               pen.lw() * 1.4, col=c)             # the beam, tilted
    for f, dy in ((-0.5, 0.80), (0.5, 0.92)):
        x = cx + w * f
        pen.stroke([(x, by - h * dy), (x, by - h * (dy - 0.24))],
                   pen.lw() * 0.6, col=c)
        pen.poly([(x - w * 0.16, by - h * (dy - 0.24)),
                  (x + w * 0.16, by - h * (dy - 0.24)),
                  (x + w * 0.10, by - h * (dy - 0.34)),
                  (x - w * 0.10, by - h * (dy - 0.34))], shade(c, 1.10),
                 tag='scpn')


PROPS.update({n[3:]: f for n, f in list(globals().items())
              if n.startswith('pr_') and n[3:] in (
                  'stake', 'duckingstool', 'broom', 'cat', 'herbs', 'scales',
                  'pond',
                  'hearth', 'brazier', 'campfire', 'banner', 'throne',
                  'longtable', 'bench', 'anvil', 'forge', 'cauldron', 'stall',
                  'cart', 'well', 'cottage', 'tower', 'battlement', 'gate',
                  'bars', 'shackles', 'straw', 'altar', 'lectern',
                  'stainedglass', 'torchbracket', 'chandelier', 'gallows',
                  'stocks', 'catapult', 'ladder', 'palisade', 'pavilion',
                  'weaponrack', 'castle', 'church', 'windmill', 'grave')})


# ------------------------------------------------------------------ gym kit
# A gym is not a room with mirrors in it. It is a room full of IRON, and the
# thing that makes one read at a glance is the plates: big black discs, stacked
# and hanging, at knee height everywhere you look. Everything else here is a
# frame to hang them on.

def _plate(pen, cx, cy, r_, col=None, hole=True):
    """One weight plate, seen edge-on. The unit of this whole set."""
    c = col or pen.P['dark']
    pen.disc(cx, cy, r_, r_, c, tag='pl')
    if hole and r_ > pen.w * 0.008:
        pen.disc(cx, cy, r_ * 0.22, r_ * 0.22, pen.P['metal'], tag='plh')


def pr_barbell(pen, cx, by, h, col=None):
    """A loaded bar on the floor. `h` is the height of the plates, and the bar
    runs well past them - a bar the width of its plates is a dumbbell."""
    c = _p(pen, 'metal', col)
    w = h * 3.4
    pen.box(cx - w / 2, by - h * 0.52, cx + w / 2, by - h * 0.44, c, tag='bb')
    for sg in (-1, 1):
        for k, f in enumerate((0.30, 0.38, 0.45)):
            _plate(pen, cx + sg * w * f, by - h * 0.48, h * (0.50 - k * 0.08))
        pen.box(cx + sg * w * 0.47, by - h * 0.54, cx + sg * w * 0.50,
                by - h * 0.42, pen.P['metal2'], tag='bbc')


def pr_dumbbell(pen, cx, by, h, col=None):
    c = _p(pen, 'metal', col)
    w = h * 1.7
    pen.box(cx - w * 0.28, by - h * 0.58, cx + w * 0.28, by - h * 0.44, c,
            tag='db')
    for sg in (-1, 1):
        _plate(pen, cx + sg * w * 0.36, by - h * 0.50, h * 0.50, hole=False)
        _plate(pen, cx + sg * w * 0.46, by - h * 0.50, h * 0.42, hole=False)


def pr_dumbbells(pen, cx, by, h, col=None):
    """The rack: a sloped stand with a row of them, small to large.

    Six dumbbells, drawn one at a time with a gap between each. The first go
    let them touch and it came out as a single grey caterpillar - at this size
    the GAPS are what say there are six objects here rather than one.
    """
    c = _p(pen, 'metal', col)
    w = h * 3.0
    pen.poly([(cx - w / 2, by), (cx + w / 2, by), (cx + w / 2, by - h * 0.34),
              (cx - w / 2, by - h * 0.54)], shade(c, 0.86), tag='dr')
    pen.box(cx - w / 2, by - h * 0.62, cx + w / 2, by - h * 0.46,
            shade(c, 0.94), tag='drt')
    n = 5
    for i in range(n):
        x = cx - w * 0.36 + w * 0.72 * i / (n - 1.0)
        rr = h * (0.10 + 0.055 * i / (n - 1.0))
        y = by - h * 0.62 - rr * 0.55
        pen.box(x - rr * 0.55, y - rr * 0.22, x + rr * 0.55, y + rr * 0.22,
                shade(c, 1.10), line=False, tag='drb')
        for sg in (-1, 1):
            _plate(pen, x + sg * rr * 0.78, y, rr, hole=False)


def pr_plates(pen, cx, by, h, col=None):
    """A plate tree: discs hanging on pegs, biggest at the bottom."""
    c = _p(pen, 'metal', col)
    pen.box(cx - h * 0.07, by - h, cx + h * 0.07, by, c, tag='pt')
    pen.box(cx - h * 0.40, by - h * 0.07, cx + h * 0.40, by, shade(c, 0.84),
            tag='ptb')
    # Biggest at the bottom, and spaced so the discs do not touch. Six large
    # overlapping circles came out as one black mass with no plates in it.
    for k, (y, rr) in enumerate(((0.22, 0.20), (0.50, 0.16), (0.76, 0.12))):
        for sg in (-1, 1):
            _plate(pen, cx + sg * h * (rr + 0.09), by - h * y, h * rr)


def pr_squatrack(pen, cx, by, h, col=None):
    """A squat rack. Two uprights, a crossbar and a loaded bar on the hooks.

    Deliberately NOT called `rack`: that name already belongs to the shelving
    in the basement and the lab, and stealing it would redecorate two rooms
    nobody asked about.
    """
    c = _p(pen, 'metal', col)
    w = h * 1.15
    for sg in (-1, 1):
        pen.box(cx + sg * w * 0.5 - h * 0.055, by - h,
                cx + sg * w * 0.5 + h * 0.055, by, c, tag='rku')
        pen.box(cx + sg * w * 0.5 - h * 0.22, by - h * 0.05,
                cx + sg * w * 0.5 + h * 0.22, by, shade(c, 0.84), tag='rkf')
        for k in range(5):                    # the hole pattern up the post
            pen.disc(cx + sg * w * 0.5, by - h * (0.30 + k * 0.14),
                     h * 0.020, h * 0.020, pen.P['dark'], line=False,
                     tag='rkh')
    pen.box(cx - w * 0.56, by - h, cx + w * 0.56, by - h * 0.92,
            shade(c, 0.92), tag='rkt')
    # the bar on the hooks, loaded
    pen.box(cx - w * 0.86, by - h * 0.70, cx + w * 0.86, by - h * 0.65,
            pen.P['metal2'], tag='rkb')
    for sg in (-1, 1):
        for k, f in enumerate((0.64, 0.73)):
            _plate(pen, cx + sg * w * f, by - h * 0.675,
                   h * (0.135 - k * 0.028))


def pr_benchpress(pen, cx, by, h, col=None):
    """A flat bench under a bar. The bench alone is furniture; the bar over it
    is the exercise."""
    c = _p(pen, 'metal', col)
    w = h * 2.4
    pen.box(cx - w * 0.34, by - h * 0.42, cx + w * 0.34, by - h * 0.30,
            pen.P['cloth'], tag='bp')
    for f in (-0.28, 0.28):
        pen.box(cx + w * f - h * 0.05, by - h * 0.32, cx + w * f + h * 0.05,
                by, c, tag='bpl')
    for sg in (-1, 1):                        # the uprights
        pen.box(cx + sg * w * 0.42 - h * 0.04, by - h * 0.90,
                cx + sg * w * 0.42 + h * 0.04, by, c, tag='bpu')
    pen.box(cx - w * 0.62, by - h * 0.92, cx + w * 0.62, by - h * 0.87,
            pen.P['metal2'], tag='bpb')
    for sg in (-1, 1):
        _plate(pen, cx + sg * w * 0.54, by - h * 0.895, h * 0.15)


def pr_gymbench(pen, cx, by, h, col=None):
    """A flat padded bench. The plain `bench` is a plank with no back on it -
    right for a hall or a church, wrong for a room with weights in it."""
    c = _p(pen, 'metal', col)
    w = h * 2.6
    pen.box(cx - w * 0.40, by - h, cx + w * 0.40, by - h * 0.70,
            pen.P['cloth'], tag='gb')
    pen.box(cx - w * 0.40, by - h * 0.72, cx + w * 0.40, by - h * 0.62,
            shade(c, 0.86), tag='gbf')
    for f in (-0.32, 0.32):
        pen.box(cx + w * f - h * 0.07, by - h * 0.64, cx + w * f + h * 0.07,
                by, c, tag='gbl')
        pen.box(cx + w * f - h * 0.22, by - h * 0.06, cx + w * f + h * 0.22,
                by, shade(c, 0.80), tag='gbfo')


def pr_kettlebell(pen, cx, by, h, col=None):
    c = _p(pen, 'dark', col)
    w = h * 0.86
    pen.stroke([(cx - w * 0.28, by - h * 0.52), (cx - w * 0.22, by - h * 0.92),
                (cx + w * 0.22, by - h * 0.92), (cx + w * 0.28, by - h * 0.52)],
               pen.lw() * 2.2, col=shade(c, 1.30))
    pen.disc(cx, by - h * 0.34, w * 0.5, h * 0.36, c, tag='kb')
    pen.box(cx - w * 0.30, by - h * 0.02, cx + w * 0.30, by, shade(c, 0.80),
            line=False, tag='kbf')


def pr_treadmill(pen, cx, by, h, col=None):
    """From the side. The console on its post is the tall bit and the deck is
    the long bit, and it is the L of those two together that reads - a deck on
    its own is a ramp and a console on its own is a lectern."""
    c = _p(pen, 'dark', col)
    w = h * 1.7
    # the deck: a long low slab on two feet
    pen.box(cx - w * 0.50, by - h * 0.20, cx + w * 0.34, by - h * 0.10,
            shade(c, 1.15), tag='tmd')
    pen.box(cx - w * 0.48, by - h * 0.16, cx + w * 0.30, by - h * 0.12,
            shade(c, 0.62), line=False, tag='tmb')     # the belt
    for f in (-0.44, 0.26):
        pen.box(cx + w * f, by - h * 0.10, cx + w * f + h * 0.08, by,
                shade(c, 0.90), tag='tmf')
    # the upright, the console and the rails
    pen.box(cx + w * 0.30, by - h * 0.86, cx + w * 0.40, by - h * 0.14, c,
            tag='tmp')
    pen.box(cx + w * 0.16, by - h, cx + w * 0.56, by - h * 0.80,
            pen.P['screen'], tag='tms')
    pen.stroke([(cx + w * 0.34, by - h * 0.76), (cx - w * 0.10, by - h * 0.70)],
               pen.lw() * 1.8, col=shade(c, 1.30))
    pen.stroke([(cx - w * 0.10, by - h * 0.70), (cx - w * 0.10, by - h * 0.52)],
               pen.lw() * 1.4, col=shade(c, 1.30))


def pr_bike(pen, cx, by, h, col=None):
    c = _p(pen, 'dark', col)
    w = h * 1.5
    for f, rr in ((-0.30, 0.24), (0.30, 0.20)):
        pen.disc(cx + w * f, by - h * rr, h * rr, h * rr, shade(c, 1.20),
                 tag='bkw')
        pen.disc(cx + w * f, by - h * rr, h * rr * 0.30, h * rr * 0.30, c,
                 tag='bkh')
    pen.stroke([(cx - w * 0.30, by - h * 0.24), (cx + w * 0.04, by - h * 0.70),
                (cx + w * 0.30, by - h * 0.20)], pen.lw() * 2.0, col=c)
    pen.stroke([(cx + w * 0.04, by - h * 0.70), (cx + w * 0.30, by - h * 0.86)],
               pen.lw() * 2.0, col=c)
    pen.box(cx - w * 0.16, by - h * 0.78, cx + w * 0.12, by - h * 0.70,
            shade(c, 0.90), tag='bks')        # the saddle
    pen.box(cx + w * 0.22, by - h, cx + w * 0.52, by - h * 0.84,
            pen.P['screen'], tag='bkc')       # the console


def pr_rower(pen, cx, by, h, col=None):
    c = _p(pen, 'dark', col)
    w = h * 3.0
    pen.box(cx - w * 0.44, by - h * 0.30, cx + w * 0.42, by - h * 0.24,
            shade(c, 1.20), tag='rw')         # the rail
    pen.box(cx - w * 0.10, by - h * 0.40, cx + w * 0.10, by - h * 0.28, c,
            tag='rws')                        # the seat
    pen.disc(cx - w * 0.46, by - h * 0.44, h * 0.34, h * 0.34, shade(c, 1.05),
             tag='rwf')                       # the flywheel
    pen.stroke([(cx - w * 0.46, by - h * 0.44), (cx + w * 0.06, by - h * 0.36)],
               pen.lw() * 0.7, col=shade(c, 1.6))
    pen.box(cx + w * 0.38, by - h * 0.30, cx + w * 0.50, by, c, tag='rwl')
    pen.box(cx - w * 0.50, by - h * 0.10, cx - w * 0.34, by, c, tag='rwl2')


def pr_cable(pen, cx, by, h, col=None):
    """A cable stack: a frame, a pin-loaded weight column and a handle."""
    c = _p(pen, 'metal', col)
    w = h * 0.80
    for sg in (-1, 1):
        pen.box(cx + sg * w * 0.5 - h * 0.045, by - h,
                cx + sg * w * 0.5 + h * 0.045, by, c, tag='cbu')
    pen.box(cx - w * 0.56, by - h, cx + w * 0.56, by - h * 0.93,
            shade(c, 0.92), tag='cbt')
    pen.box(cx - w * 0.30, by - h * 0.62, cx + w * 0.30, by, shade(c, 0.70),
            tag='cbs')                        # the stack
    for k in range(7):                        # the plates in it
        y = by - h * (0.06 + k * 0.078)
        pen.stroke([(cx - w * 0.28, y), (cx + w * 0.28, y)], pen.lw() * 0.6,
                   col=shade(c, 1.30))
    pen.stroke([(cx, by - h * 0.93), (cx, by - h * 0.66)], pen.lw() * 0.7,
               col=pen.P['dark'])
    pen.stroke([(cx + w * 0.5, by - h * 0.93), (cx + w * 0.5, by - h * 0.40)],
               pen.lw() * 0.7, col=pen.P['dark'])
    pen.box(cx + w * 0.40, by - h * 0.42, cx + w * 0.60, by - h * 0.36,
            pen.P['dark'], tag='cbh')         # the handle


def pr_pullup(pen, cx, by, h, col=None):
    """A rig: two posts and a bar to hang from."""
    c = _p(pen, 'metal', col)
    w = h * 1.30
    for sg in (-1, 1):
        pen.box(cx + sg * w * 0.5 - h * 0.05, by - h,
                cx + sg * w * 0.5 + h * 0.05, by, c, tag='pu')
        pen.box(cx + sg * w * 0.5 - h * 0.20, by - h * 0.05,
                cx + sg * w * 0.5 + h * 0.20, by, shade(c, 0.84), tag='puf')
    pen.box(cx - w * 0.56, by - h, cx + w * 0.56, by - h * 0.94,
            pen.P['metal2'], tag='put')
    for f in (-0.22, 0.22):                   # the knurled grips
        pen.box(cx + w * f - h * 0.10, by - h * 1.01, cx + w * f + h * 0.10,
                by - h * 0.93, shade(c, 0.78), line=False, tag='pug')


def pr_punchbag(pen, cx, by, h, col=None):
    """A heavy bag on a chain. Narrower at the top than the bottom, and
    rounded off underneath - a straight-sided box reads as a pillar."""
    c = _p(pen, 'dark', col)
    w = h * 0.42
    pen.stroke([(cx, by - h * 1.34), (cx, by - h * 0.98)], pen.lw() * 1.4,
               col=pen.P['metal'])
    pen.box(cx - w * 0.30, by - h * 1.02, cx + w * 0.30, by - h * 0.92,
            pen.P['metal'], tag='pbc')
    pts = [(cx - w * 0.40, by - h * 0.94), (cx + w * 0.40, by - h * 0.94),
           (cx + w * 0.50, by - h * 0.70)]
    for k in range(1, 6):                     # the rounded bottom
        t = k / 5.0
        pts.append((cx + w * 0.50 * math.cos(t * math.pi / 2),
                    by - h * 0.14 * (1 - t) - h * 0.02))
    for k in range(5, 0, -1):
        t = k / 5.0
        pts.append((cx - w * 0.50 * math.cos(t * math.pi / 2),
                    by - h * 0.14 * (1 - t) - h * 0.02))
    pts.append((cx - w * 0.50, by - h * 0.70))
    pen.poly(pts, shade(c, 1.08), tag='pb')
    for f in (0.30, 0.66):                    # the seams
        pen.stroke([(cx - w * 0.46, by - h * f), (cx + w * 0.46, by - h * f)],
                   pen.lw() * 0.6, col=shade(c, 0.68))


def pr_lanes(pen, cx, by, h, col=None):
    """Running-track lanes, in perspective. `by` is the near edge.

    A track with no lane lines on it is a field, and a field is what the first
    version of this location drew.
    """
    c = _p(pen, 'red', col)
    far = mix(c, pen.P['grass'], 0.30)
    pen.poly([(-pen.w, by), (pen.w * 2, by),
              (pen.w * 2, by - h), (-pen.w, by - h)],
             mix(c, pen.P['white'], 0.18), line=False, tag='lnb')
    n = 5
    for i in range(n + 1):
        y = by - h * i / n
        pen.stroke([(-pen.w, y), (pen.w * 2, y)], pen.lw() * 0.7,
                   col=pen.P['white'])
    # the stagger marks, so it reads as a track and not as decking
    r = _rng(f'lane{int(h)}')
    for i in range(n):
        y = by - h * (i + 0.5) / n
        x = pen.w * (0.10 + 0.16 * i) + r.uniform(-pen.w * .02, pen.w * .02)
        pen.stroke([(x, y - h / (n * 2.6)), (x, y + h / (n * 2.6))],
                   pen.lw() * 0.7, col=pen.P['white'])
    pen.stroke([(-pen.w, by - h), (pen.w * 2, by - h)], pen.lw() * 0.9,
               col=far)


def pr_mat(pen, cx, by, h, col=None):
    """A mat on the floor.

    Drawn as a trapezoid, near edge wider than the far one. A flat rectangle
    is a bar standing on its side however thin you make it - the taper is the
    only thing that says this object is lying down.
    """
    c = _p(pen, 'blue', col)
    w = h * 7.0
    pen.poly([(cx - w / 2, by), (cx + w / 2, by),
              (cx + w * 0.36, by - h), (cx - w * 0.36, by - h)],
             c, tag='mt')
    pen.poly([(cx - w * 0.36, by - h), (cx + w * 0.36, by - h),
              (cx + w * 0.34, by - h * 1.24), (cx - w * 0.34, by - h * 1.24)],
             shade(c, 1.12), tag='mtt')       # the top face, in the light
    pen.stroke([(cx - w * 0.34, by - h * 1.24), (cx + w * 0.34, by - h * 1.24)],
               pen.lw() * 0.6, col=shade(c, 0.84))


def pr_fountain(pen, cx, by, h, col=None):
    c = _p(pen, 'chrome', col)
    w = h * 0.52
    pen.box(cx - w / 2, by - h * 0.86, cx + w / 2, by, shade(c, 0.92),
            tag='fn')
    pen.box(cx - w * 0.62, by - h, cx + w * 0.62, by - h * 0.82, c, tag='fnt')
    pen.disc(cx, by - h * 0.86, w * 0.34, h * 0.05, pen.P['glass'], tag='fnb')
    pen.stroke([(cx - w * 0.20, by - h * 0.92), (cx, by - h * 1.02),
                (cx + w * 0.10, by - h * 0.90)], pen.lw() * 0.8,
               col=pen.P['glass'])


def pr_weighin(pen, cx, by, h, col=None):
    """Bathroom scales. `scales` is already the balance in the courtroom, and
    the two could not look less alike."""
    c = _p(pen, 'white', col)
    w = h * 2.6
    pen.box(cx - w / 2, by - h, cx + w / 2, by, shade(c, 0.96), tag='sc')
    pen.box(cx - w * 0.22, by - h * 0.78, cx + w * 0.22, by - h * 0.42,
            pen.P['screen'], tag='scd')


def pr_roller(pen, cx, by, h, col=None):
    c = _p(pen, 'plastic', col)
    w = h * 2.8
    pen.box(cx - w / 2, by - h, cx + w / 2, by, c, tag='fr')
    pen.disc(cx - w / 2, by - h * 0.5, h * 0.5, h * 0.5, shade(c, 0.88),
             tag='fre')
    pen.disc(cx + w / 2, by - h * 0.5, h * 0.5, h * 0.5, shade(c, 0.88),
             tag='fre2')


def pr_medball(pen, cx, by, h, col=None):
    c = _p(pen, 'red', col)
    pen.disc(cx, by - h * 0.5, h * 0.5, h * 0.5, c, tag='mb')
    pen.stroke([(cx - h * 0.5, by - h * 0.5), (cx + h * 0.5, by - h * 0.5)],
               pen.lw() * 0.6, col=shade(c, 0.76))


def pr_whiteboard(pen, cx, by, h, col=None):
    """Hangs on a wall - `by` is its bottom. The scrawl on it is the workout."""
    c = _p(pen, 'white', col)
    w = h * 1.7
    pen.box(cx - w / 2, by - h, cx + w / 2, by, shade(c, 0.99), tag='wb')
    r = _rng(f'wbd{int(cx)}')
    for i in range(5):
        y = by - h * (0.16 + i * 0.17)
        pen.stroke([(cx - w * 0.38, y),
                    (cx - w * 0.38 + w * r.uniform(0.30, 0.70), y)],
                   pen.lw() * 0.6,
                   col=r.choice([pen.P['blue'], pen.P['red'], pen.P['dark']]))


def pr_chalk(pen, cx, by, h, col=None):
    c = _p(pen, 'dark', col)
    w = h * 1.1
    pen.poly([(cx - w * 0.5, by), (cx + w * 0.5, by), (cx + w * 0.38, by - h),
              (cx - w * 0.38, by - h)], shade(c, 1.10), tag='ck')
    pen.disc(cx, by - h, w * 0.38, h * 0.16, pen.P['white'], tag='ckc')


PROPS.update({n[3:]: f for n, f in list(globals().items())
              if n.startswith('pr_') and n[3:] in (
                  'barbell', 'dumbbell', 'dumbbells', 'plates',
                  'benchpress', 'kettlebell', 'treadmill', 'bike', 'rower',
                  'cable', 'pullup', 'punchbag', 'mat', 'fountain', 'weighin',
                  'roller', 'medball', 'whiteboard', 'chalk', 'squatrack',
                  'gymbench', 'lanes')})


# -------------------------------------------------------------------- places
# The payoff. A location is a shell plus a list of props, and that is all - no
# drawing code below this line. Adding the fifty-first costs four lines.
#
#   ('fridge', 0.86, 0.90, 0.42)
#     name    which prop
#     0.86    centre, as a fraction of the width
#     0.90    the line it stands on, as a fraction of the height
#     0.42    how tall it is, in 16:9 height units
#
# Two rules worth keeping to when writing one:
#   * leave the middle of the frame open at head height. That is where the
#     characters go, and a tall prop at x=0.5 puts a fridge through somebody.
#   * put the big shapes at the edges and let them run off frame. A prop that
#     fits entirely inside the picture reads as an object; one that is cut off
#     reads as a room that continues.

def place(shell, props=(), ground=None, sky=None, fg=()):
    return dict(shell=shell, props=list(props), ground=ground, sky=sky,
                fg=list(fg))


# Props that do not stand on the floor, and so must not be given a contact
# shadow: things hung on a wall, things in the sky, and things that ARE the
# floor. A shadow under a picture frame is worse than no shadow at all.
NO_SHADOW = {
    'cabinets', 'mirror', 'window', 'board', 'screenwall', 'tiles', 'pipes',
    'ceilinglight', 'vent', 'sign', 'hills', 'deck', 'promenade', 'planet',
    'crater', 'screen', 'curtain', 'pier', 'streetlight', 'pylon',
    'watertower', 'railing', 'swing', 'palm', 'monitor', 'tv',
    # medieval: hung on a wall, hung from a beam, or standing on the skyline
    'banner', 'chandelier', 'stainedglass', 'torchbracket', 'shackles',
    'herbs', 'castle', 'battlement', 'tower', 'pond',
    # gym: hung on a wall, hung from a beam, or lying flat on the floor
    'whiteboard', 'mat', 'lanes',
    # making content: on a wall, hung from a rail, or the car around you
    'bulbmirror', 'backdrop', 'dash', 'windscreen',
    # gaming and cars: stuck to a wall, or standing on a driveway
    'ledstrip', 'garagedoor',
    # the Amazon: a stilt house's shadow is under its legs, not under its
    # floor, and a fern has no shadow worth drawing at this size
    'stilthouse', 'fern',
    # snow is the ground, and a shadow under the ground is a hole in it
    'snowpatch',
}

# How far off a thing reads, 0 = right here, 1 = on the horizon. Distance
# drains colour and contrast out of everything - it is the strongest depth cue
# there is, and it costs one blend toward the sky.
FAR = {'hills': 0.55, 'building': 0.28, 'ferriswheel': 0.22, 'silo': 0.20,
       'castle': 0.42, 'church': 0.26, 'windmill': 0.30, 'battlement': 0.18,
       'tower': 0.18}


# ------------------------------------------------------- the Amazon props
# Three things somebody walking out of a rainforest can actually find, and
# each one is a plot point rather than scenery: the canoe is the first
# evidence that a person has ever been here, the hut is where she stopped
# walking, and the station is where the story ends.


def pr_canoe(pen, cx, by, h, col=None):
    """A dugout, pulled up on a bank. Seen from the side, slightly end-on.

    Deliberately battered. A clean boat reads as a boat SHOWROOM; this one
    has to read as a working canoe that somebody left, because the whole
    weight of the moment is that it belongs to a person who is not here.
    """
    c = _p(pen, 'wood', col)
    w = h * 4.2
    hull = shade(c, 0.86)
    # the hull: a long shallow crescent, one end lifted
    pen.poly([(cx - w * 0.50, by - h * 0.30),
              (cx - w * 0.34, by - h * 0.06),
              (cx + w * 0.36, by - h * 0.02),
              (cx + w * 0.50, by - h * 0.38),
              (cx + w * 0.44, by - h * 0.52),
              (cx - w * 0.44, by - h * 0.46)], hull, tag='cnu')
    # the inside, a darker crescent inset along the top - this is what makes
    # it hollow rather than a log
    pen.poly([(cx - w * 0.40, by - h * 0.42),
              (cx + w * 0.40, by - h * 0.34),
              (cx + w * 0.33, by - h * 0.14),
              (cx - w * 0.30, by - h * 0.18)],
             shade(c, 0.56), line=False, tag='cni')
    # a thwart across it, and a paddle lying over the side
    pen.stroke([(cx - w * 0.06, by - h * 0.40),
                (cx + w * 0.02, by - h * 0.22)], pen.lw() * 1.6,
               col=shade(c, 0.70), tag='cnt')
    pen.stroke([(cx + w * 0.16, by - h * 0.52),
                (cx + w * 0.46, by - h * 0.10)], pen.lw() * 1.4,
               col=shade(c, 1.10), tag='cnp')
    pen.poly([(cx + w * 0.44, by - h * 0.18), (cx + w * 0.52, by - h * 0.12),
              (cx + w * 0.48, by + h * 0.02), (cx + w * 0.40, by - h * 0.04)],
             shade(c, 1.10), line=False, tag='cnb')


def pr_thatchhut(pen, cx, by, h, col=None):
    """A palm-thatch shelter on four poles. Open at the front.

    Open on purpose: a hut with a door is a house, and a house has somebody
    in it. This one has to be visibly EMPTY from outside, because the line
    over it is that she found evidence of people and no people.
    """
    c = _p(pen, 'bark', col)
    w = h * 1.9
    leg = shade(c, 0.78)
    for fx in (-0.46, -0.30, 0.30, 0.46):
        pen.box(cx + w * fx - w * 0.022, by - h * 0.52,
                cx + w * fx + w * 0.022, by, leg, line=False, tag='hl')
    # the platform it stands on, off the wet ground
    pen.box(cx - w * 0.52, by - h * 0.60, cx + w * 0.52, by - h * 0.50,
            shade(c, 0.92), tag='hp')
    # the dark of the inside, behind the posts
    pen.box(cx - w * 0.42, by - h * 0.96, cx + w * 0.42, by - h * 0.56,
            shade(mix(c, (10, 14, 12), 0.60), 1.0), line=False, tag='hin')
    # thatch: layered strokes, not a triangle. A roof drawn as one shape
    # reads as a tent, and the layering IS the material.
    top = by - h * 1.34
    eave = by - h * 0.88
    th = mix(pen.P['yellow'], c, 0.62)
    pen.poly([(cx, top), (cx + w * 0.62, eave), (cx - w * 0.62, eave)],
             th, tag='hth')
    r = _rng(pen.seed + 'thatch')
    for i in range(9):
        f = 0.12 + i * 0.098
        y = top + (eave - top) * f
        hw = w * 0.62 * f
        pen.stroke([(cx - hw, y), (cx + hw, y + pen.U(0.002))],
                   pen.lw() * r.uniform(0.6, 1.1),
                   col=shade(th, r.uniform(0.74, 0.94)), tag='hthl%d' % i)


def pr_stilthouse(pen, cx, by, h, col=None):
    """A research station: a wooden building up on stilts, with a rail.

    On stilts because everything in that forest is, and because it is the
    one silhouette that says 'built by people who meant to stay' - which is
    the difference between the hut she found and the place she went back to.
    """
    c = _p(pen, 'wood', col)
    w = h * 1.7
    floor_y = by - h * 0.46
    for fx in (-0.42, -0.14, 0.14, 0.42):
        pen.box(cx + w * fx - w * 0.028, floor_y,
                cx + w * fx + w * 0.028, by, shade(c, 0.74),
                line=False, tag='sl')
    pen.box(cx - w * 0.52, floor_y - h * 0.06, cx + w * 0.52, floor_y,
            shade(c, 0.90), tag='sf')
    # the walls, with two windows lit - somebody works here
    pen.box(cx - w * 0.46, floor_y - h * 0.62, cx + w * 0.46,
            floor_y - h * 0.04, c, tag='sw')
    for fx in (-0.24, 0.22):
        pen.box(cx + w * fx - w * 0.10, floor_y - h * 0.50,
                cx + w * fx + w * 0.10, floor_y - h * 0.28,
                mix(pen.P['yellow'], pen.P['white'], 0.42), tag='swn')
    # a low-pitched tin roof with an overhang, which is what keeps the rain
    # off the walls and is the thing you actually notice about these
    pen.poly([(cx - w * 0.60, floor_y - h * 0.60),
              (cx + w * 0.60, floor_y - h * 0.60),
              (cx + w * 0.44, floor_y - h * 0.86),
              (cx - w * 0.44, floor_y - h * 0.86)],
             shade(c, 0.62), tag='sr')
    # the veranda rail, and the steps up to it
    pen.stroke([(cx - w * 0.52, floor_y - h * 0.20),
                (cx + w * 0.52, floor_y - h * 0.20)], pen.lw() * 1.3,
               col=shade(c, 0.80), tag='srail')
    for i in range(4):
        y = by - h * 0.10 * i
        pen.box(cx + w * 0.50, y - h * 0.03, cx + w * (0.72 - i * 0.05), y,
                shade(c, 0.84), line=False, tag='sst%d' % i)


def pr_fern(pen, cx, by, h, col=None):
    """One frond of undergrowth. Placed, unlike the shell's scatter."""
    c = _p(pen, 'leaf', col)
    r = _rng(pen.seed + 'fern%d' % int(cx))
    for b in range(5):
        a = -1.1 + b * 0.55
        pen.stroke([(cx, by), (cx + h * a * 0.45, by - h * 0.70),
                    (cx + h * a * 0.95, by - h * 0.88)],
                   pen.lw() * 1.5,
                   col=shade(c, r.uniform(0.78, 1.18)), tag='frn%d' % b)


PROPS.update({n[3:]: f for n, f in list(globals().items())
              if n.startswith('pr_') and n[3:] in
              ('canoe', 'thatchhut', 'stilthouse', 'fern')})

# --------------------------------------------------------- Pleistocene
# Five things a story set a hundred thousand years ago keeps needing and
# nothing in here could draw.


def pr_hearth(pen, cx, by, h, col=None):
    """A ring of stones with a fire in it. The centre of every shelter shot.

    The ring is drawn as five separate stones rather than as a circle
    because a circle of stone reads as a wall; the gaps are what say
    somebody put these here one at a time.
    """
    c = _p(pen, 'grassdk', col)
    w = h * 2.4
    r = _rng(pen.seed + 'hearth')
    for i in range(5):
        f = -0.42 + i * 0.21
        sw = w * r.uniform(0.11, 0.15)
        pen.disc(cx + w * f, by - h * 0.06, sw, sw * 0.62,
                 shade(c, r.uniform(0.82, 1.14)), tag='hs%d' % i)
    # the fire: three flat flame shapes, no glow. The style forbids a glow
    # and the style is right - a glow is the one thing that cannot be done
    # with flat fills without turning into a smudge.
    for i, (fx, fh, colr) in enumerate(((-0.10, 0.78, 'red'),
                                        (0.06, 1.00, 'yellow'),
                                        (0.20, 0.62, 'red'))):
        pen.poly([(cx + w * fx - h * 0.16, by - h * 0.14),
                  (cx + w * fx + h * 0.16, by - h * 0.14),
                  (cx + w * fx + h * 0.04, by - h * (0.14 + fh))],
                 pen.P[colr], tag='hf%d' % i)


def pr_hidepile(pen, cx, by, h, col=None):
    """Two folded hides. What a shelter has instead of furniture."""
    c = _p(pen, 'bark', col)
    w = h * 1.9
    pen.poly([(cx - w * 0.46, by), (cx + w * 0.46, by),
              (cx + w * 0.40, by - h * 0.54), (cx - w * 0.40, by - h * 0.54)],
             shade(c, 0.88), tag='hp1')
    pen.poly([(cx - w * 0.36, by - h * 0.50), (cx + w * 0.34, by - h * 0.50),
              (cx + w * 0.28, by - h * 0.94), (cx - w * 0.30, by - h * 0.94)],
             shade(c, 1.10), tag='hp2')
    pen.stroke([(cx - w * 0.30, by - h * 0.72), (cx + w * 0.28, by - h * 0.70)],
               pen.lw() * 0.8, col=shade(c, 0.70), tag='hpf')


def pr_deer(pen, cx, by, h, col=None):
    """One deer, side on. Body, head, four stick legs, two antler lines.

    Deliberately small and plain. A deer in this genre is a thing seen at
    distance across a valley - the shot is about the distance, and a deer
    drawn with any detail at all pulls the eye off it.
    """
    c = _p(pen, 'bark', col)
    w = h * 1.5
    lw = pen.lw() * 1.1
    for fx in (-0.30, -0.16, 0.16, 0.30):
        pen.stroke([(cx + w * fx, by - h * 0.48), (cx + w * fx * 1.12, by)],
                   lw, col=c, tag='dl')
    pen.disc(cx, by - h * 0.62, w * 0.40, h * 0.20, c, tag='db')
    pen.stroke([(cx + w * 0.34, by - h * 0.66),
                (cx + w * 0.54, by - h * 0.92)], lw * 1.6, col=c, tag='dn')
    pen.disc(cx + w * 0.56, by - h * 0.95, w * 0.12, h * 0.09, c, tag='dh')
    for sg in (-1, 1):
        pen.stroke([(cx + w * 0.54, by - h * 1.00),
                    (cx + w * (0.54 + sg * 0.10), by - h * 1.22)],
                   lw * 0.8, col=shade(c, 1.15), tag='da%d' % sg)


def pr_baretree(pen, cx, by, h, col=None):
    """A leafless tree. Cold, and nothing else in frame has to say so."""
    c = _p(pen, 'bark', col)
    r = _rng(pen.seed + 'bt%d' % int(cx))
    lw = pen.lw() * 1.4
    pen.stroke([(cx, by), (cx + h * 0.04, by - h * 0.62)], lw * 1.8, col=c,
               tag='btt')
    for i in range(5):
        a = -1.25 + i * 0.58 + r.uniform(-0.12, 0.12)
        y0 = by - h * (0.50 + i * 0.09)
        pen.stroke([(cx + h * 0.04, y0),
                    (cx + h * 0.04 + math.sin(a) * h * 0.34,
                     y0 - math.cos(a) * h * 0.34)],
                   lw * r.uniform(0.7, 1.1), col=shade(c, 1.08),
                   tag='btb%d' % i)


def pr_snowpatch(pen, cx, by, h, col=None):
    """Off-white ground cover. Snow, as three flat shapes and no more."""
    c = _p(pen, 'white', col)
    w = h * 4.0
    r = _rng(pen.seed + 'sn%d' % int(cx))
    for i in range(3):
        f = -0.28 + i * 0.28
        pen.disc(cx + w * f, by - h * r.uniform(0.0, 0.10),
                 w * r.uniform(0.18, 0.30), h * r.uniform(0.22, 0.34),
                 shade(c, r.uniform(0.96, 1.0)), line=False, tag='sp%d' % i)


PROPS.update({n[3:]: f for n, f in list(globals().items())
              if n.startswith('pr_') and n[3:] in
              ('hearth', 'hidepile', 'deer', 'baretree', 'snowpatch')})

G = 0.90            # the usual interior floor
PLACES = {

    # ---- kitchens, bathrooms, the rooms of a house ----------------------
    'kitchen': place('room', [
        ('cabinets', 0.16, 0.44, 0.20), ('cabinets', 0.84, 0.44, 0.20),
        ('counter', 0.15, G, 0.30), ('stove', 0.40, G, 0.26),
        ('fridge', 0.88, G, 0.52), ('sink', 0.72, G - 0.10, 0.22)]),
    'bathroom': place('room', [
        ('tiles', 0.50, 0.62, 0.34),
        ('mirror', 0.18, 0.44, 0.26), ('sink', 0.18, G, 0.34),
        ('toilet', 0.84, G, 0.38), ('door', 0.62, G, 0.50),
        ('bin', 0.72, G, 0.12), ('cabinets', 0.86, 0.40, 0.16)]),
    'hallway': place('aisle', [
        ('door', 0.14, G, 0.44), ('door', 0.86, G, 0.44),
        ('lamp', 0.08, G, 0.30)]),
    'attic': place('room', [
        ('crate', 0.10, G, 0.24), ('crate', 0.22, G, 0.18),
        ('crate', 0.16, G - 0.12, 0.14), ('barrel', 0.32, G, 0.18),
        ('crate', 0.88, G, 0.24), ('wardrobe', 0.74, G, 0.50),
        ('lamp', 0.40, G, 0.28), ('shelf', 0.60, G, 0.26)]),
    'basement': place('room', [
        ('pipes', 0.50, 0.22, 0.16), ('vent', 0.16, 0.36, 0.14),
        ('shelf', 0.12, G, 0.38), ('rack', 0.30, G, 0.40),
        ('barrel', 0.86, G, 0.28), ('barrel', 0.76, G, 0.24),
        ('crate', 0.64, G, 0.18), ('lamp', 0.44, 0.28, 0.12)]),
    'garage': place('room', [
        ('car', 0.72, G, 0.34), ('shelf', 0.12, G, 0.34),
        ('crate', 0.30, G, 0.16), ('barrel', 0.40, G, 0.20)]),

    # ---- places you go ---------------------------------------------------
    'supermarket': place('aisle', [
        ('shelving', 0.10, G, 0.62), ('shelving', 0.22, G, 0.54),
        ('shelving', 0.90, G, 0.62), ('shelving', 0.78, G, 0.54),
        ('sign', 0.50, 0.30, 0.14)]),
    'shop': place('room', [
        ('counter', 0.74, G, 0.30), ('shelving', 0.14, G, 0.50),
        ('shelving', 0.26, G, 0.50), ('vending', 0.90, G, 0.40)]),
    'restaurant': place('room', [
        ('board', 0.80, 0.40, 0.22), ('cabinets', 0.20, 0.40, 0.18),
        ('counter', 0.80, G, 0.36), ('stool', 0.62, G, 0.28),
        ('stool', 0.71, G, 0.28), ('table', 0.14, G, 0.22),
        ('chair', 0.28, G, 0.28), ('lamp', 0.44, 0.26, 0.12)]),
    'classroom': place('room', [
        ('board', 0.50, 0.46, 0.26), ('desks', 0.22, G, 0.24),
        ('desks', 0.80, G, 0.24), ('window', 0.94, 0.40, 0.22)]),
    'office': place('room', [
        ('monitor', 0.16, G - 0.12, 0.18), ('table', 0.16, G, 0.24),
        ('monitor', 0.84, G - 0.12, 0.18), ('table', 0.84, G, 0.24),
        ('window', 0.50, 0.36, 0.20), ('bin', 0.62, G, 0.12)]),
    'hospital': place('room', [
        ('bed', 0.26, G, 0.28), ('drip', 0.46, G, 0.42),
        ('monitor', 0.78, G - 0.22, 0.16), ('door', 0.90, G, 0.44),
        ('window', 0.60, 0.38, 0.20)]),
    'hotel': place('room', [
        ('bed', 0.24, G, 0.28), ('lamp', 0.44, G - 0.16, 0.16),
        ('curtain', 0.86, 0.30, 0.52), ('tv', 0.66, G - 0.24, 0.16)]),
    'cinema': place('room', [
        ('screen', 0.50, 0.66, 0.42),
        ('seatrow', 0.20, 1.06, 0.26), ('seatrow', 0.80, 1.06, 0.26),
        ('seatrow', 0.50, 1.16, 0.30)], ground=0.80),
    'airport': place('room', [
        ('window', 0.20, 0.40, 0.26), ('window', 0.80, 0.40, 0.26),
        ('seatrow', 0.22, G, 0.22), ('seatrow', 0.80, G, 0.22),
        ('board', 0.50, 0.34, 0.16)]),
    'elevator': place('box', [
        ('railing', 0.50, G - 0.14, 0.06),
        ('monitor', 0.88, G - 0.30, 0.10),
        ('door', 0.14, G, 0.46), ('door', 0.86, G, 0.46),
        ('ceilinglight', 0.50, 0.06, 0.06)]),
    # `gym` used to be two mirrors, a plank bench, lockers and a vending
    # machine - a changing room with the weights left out. There was not a
    # single barbell anywhere in the engine.
    'gym': place('room', [
        ('mirror', 0.50, 0.42, 0.30),
        ('squatrack', 0.20, G, 0.44), ('plates', 0.36, G, 0.22),
        ('dumbbells', 0.84, G, 0.18), ('gymbench', 0.62, G, 0.14),
        ('kettlebell', 0.72, G, 0.10)]),
    'library': place('room', [
        ('shelving', 0.10, G, 0.60), ('shelving', 0.90, G, 0.60),
        ('table', 0.50, G, 0.20), ('chair', 0.34, G, 0.24)]),

    # ---- getting about ---------------------------------------------------
    'bus': place('aisle', [
        ('seatrow', 0.14, G, 0.26), ('seatrow', 0.86, G, 0.26),
        ('window', 0.10, 0.42, 0.20), ('window', 0.90, 0.42, 0.20),
        ('railing', 0.50, 0.30, 0.10)]),
    'train': place('aisle', [
        ('seatrow', 0.12, G, 0.28), ('seatrow', 0.88, G, 0.28),
        ('window', 0.08, 0.40, 0.24), ('window', 0.92, 0.40, 0.24)]),
    'subway': place('aisle', [
        ('pillar', 0.14, G, 0.62), ('pillar', 0.86, G, 0.62),
        ('bench', 0.30, G, 0.18), ('sign', 0.50, 0.34, 0.12)]),
    'corridor': place('aisle', [
        ('door', 0.12, G, 0.42), ('door', 0.88, G, 0.42),
        ('vent', 0.50, 0.26, 0.10)]),
    'school': place('aisle', [
        ('locker', 0.10, G, 0.50), ('locker', 0.20, G, 0.50),
        ('locker', 0.90, G, 0.50), ('locker', 0.80, G, 0.50)]),
    'warehouse': place('aisle', [
        ('shelving', 0.08, G, 0.72), ('shelving', 0.92, G, 0.72),
        ('crate', 0.26, G, 0.16), ('barrel', 0.74, G, 0.20),
        ('girder', 0.50, 0.16, 0.06) if False else ('pipes', 0.50, 0.20, 0.10)]),
    'parking': place('street', [
        ('car', 0.14, 0.94, 0.24), ('car', 0.86, 0.94, 0.24),
        ('streetlight', 0.30, 0.92, 0.60), ('cone', 0.62, 0.96, 0.10)],
        ground=0.94),

    # ---- outside ---------------------------------------------------------
    'street': place('street', [
        ('streetlight', 0.16, 0.92, 0.62), ('car', 0.84, 0.96, 0.22),
        ('bin', 0.30, 0.94, 0.14)], ground=0.92),
    'suburb': place('street', [
        ('fence', 0.20, 0.92, 0.16), ('fence', 0.80, 0.92, 0.16),
        ('bush', 0.12, 0.93, 0.14), ('bush', 0.88, 0.93, 0.14)],
        ground=0.92),
    'park': place('land', [
        ('bench', 0.20, 0.88, 0.18), ('bush', 0.86, 0.89, 0.16),
        ('bush', 0.06, 0.89, 0.14), ('bin', 0.34, 0.89, 0.12)]),
    'playground': place('land', [
        ('slide', 0.80, 0.88, 0.30), ('swing', 0.16, 0.88, 0.34),
        ('bench', 0.44, 0.88, 0.14)]),
    'beach': place('beach', [
        ('promenade', 0.50, 0.56, 0.07),
        ('building', 0.14, 0.50, 0.26), ('building', 0.28, 0.495, 0.30),
        ('ferriswheel', 0.85, 0.50, 0.42), ('pier', 0.80, 0.68, 0.15),
        ('palm', 0.05, 0.56, 0.40), ('umbrella', 0.30, 0.82, 0.14)],
        ground=0.86),
    'desert': place('land', [
        ('cactus', 0.12, 0.88, 0.32), ('cactus', 0.90, 0.88, 0.24),
        ('rock', 0.30, 0.89, 0.10), ('hills', 0.5, 0.54, 0.10)]),
    'snow': place('street', [
        ('streetlight', 0.18, 0.92, 0.58), ('bush', 0.86, 0.93, 0.14)],
        ground=0.92),
    'farm': place('land', [
        ('hills', 0.5, 0.52, 0.10),
        ('silo', 0.90, 0.88, 0.54), ('watertower', 0.10, 0.88, 0.46),
        ('fence', 0.50, 0.885, 0.14),
        ('haybale', 0.26, 0.90, 0.16), ('haybale', 0.76, 0.90, 0.13)]),
    'mountain': place('land', [
        ('hills', 0.5, 0.56, 0.30), ('rock', 0.10, 0.90, 0.22),
        ('rock', 0.90, 0.90, 0.18), ('rock', 0.26, 0.89, 0.10),
        ('bush', 0.74, 0.89, 0.12)]),
    'highway': place('street', [
        ('sign', 0.14, 0.90, 0.30), ('car', 0.86, 0.95, 0.20),
        ('cone', 0.34, 0.95, 0.08)], ground=0.93),
    'construction': place('street', [
        ('pylon', 0.14, 0.92, 0.56), ('cone', 0.30, 0.94, 0.10),
        ('cone', 0.38, 0.94, 0.10), ('barrel', 0.86, 0.93, 0.20),
        ('crate', 0.74, 0.93, 0.14)], ground=0.92),
    'garage_forecourt': place('street', [
        ('pump', 0.16, 0.93, 0.28), ('pump', 0.28, 0.93, 0.28),
        ('sign', 0.86, 0.90, 0.30)], ground=0.93),
    'rooftop': place('sky', [
        ('deck', 0.50, 0.80, 0.06),
        ('railing', 0.50, 0.79, 0.12),
        ('vent', 0.10, 0.94, 0.18), ('vent', 0.90, 0.94, 0.15),
        ('pipes', 0.50, 0.86, 0.06)], ground=0.94),
    'riverbank': place('land', [
        ('bush', 0.10, 0.89, 0.16), ('bush', 0.90, 0.89, 0.14),
        ('rock', 0.28, 0.89, 0.09)]),
    'campsite': place('land', [
        ('tent', 0.16, 0.88, 0.22), ('tent', 0.86, 0.88, 0.18),
        ('rock', 0.42, 0.89, 0.07)]),

    # ---- the Pleistocene --------------------------------------------
    # Open valley: one ridge, ochre grass, two angular rocks and a sparse
    # tree group. The middle is left EMPTY on purpose - every shot in this
    # story is somebody crossing it, and scenery in the centre of frame
    # would be standing where they have to walk.
    'steppe': place('land', [
        ('hills', 0.50, 0.56, 0.26), ('rock', 0.13, 0.90, 0.13),
        ('rock', 0.82, 0.90, 0.10), ('bush', 0.94, 0.89, 0.15),
        ('bush', 0.05, 0.89, 0.12)]),
    # The same valley with the light gone. Dusk is a sky colour here and
    # nothing else: a story about hard days needs the day to end, and it
    # should not cost a second set of props to say so.
    'steppedusk': place('land', [
        ('hills', 0.50, 0.56, 0.26), ('rock', 0.13, 0.90, 0.13),
        ('rock', 0.82, 0.90, 0.10), ('bush', 0.94, 0.89, 0.15)],
        sky=(158, 134, 156)),
    'coldsteppe': place('land', [
        ('hills', 0.50, 0.56, 0.26),
        ('baretree', 0.12, 0.89, 0.26), ('baretree', 0.24, 0.89, 0.20),
        ('baretree', 0.88, 0.89, 0.23),
        ('snowpatch', 0.40, 0.92, 0.05), ('snowpatch', 0.72, 0.94, 0.06)],
        sky=(206, 220, 230)),
    # The rock shelter, lived in: a hearth with a fire in it and the hides
    # somebody sleeps on. `cave` is the same hole in the rock with nobody
    # in it, and both are needed - the empty one is the last shot.
    # Open ground at night with a fire ring: the only light there is.
    'nightfire': place('land', [
        ('hills', 0.50, 0.56, 0.26), ('hearth', 0.62, 0.93, 0.15),
        ('rock', 0.12, 0.90, 0.12)], sky=(43, 47, 61)),
    # A hut of mammoth bones and hides, from inside: the hearth, the hides.
    'bonehut': place('cave', [
        ('hearth', 0.62, 0.93, 0.15), ('hidepile', 0.19, 0.92, 0.13)]),
    'shelterfire': place('cave', [
        ('hearth', 0.50, 0.93, 0.15), ('hidepile', 0.19, 0.92, 0.13),
        ('rock', 0.88, 0.92, 0.13)]),
    # Nothing at all, for the shots that are a diagram or a comparison.
    'explain': place('flat', [], ground=0.86),

    # ---- what if ---------------------------------------------------------
    'bunker': place('box', [
        ('pipes', 0.50, 0.26, 0.12), ('steeldoor', 0.86, G, 0.44),
        ('bunk', 0.16, G, 0.34), ('crate', 0.36, G, 0.14)]),
    'shelter': place('room', [
        ('pipes', 0.50, 0.20, 0.12),
        ('bunk', 0.14, G, 0.48), ('bunk', 0.88, G, 0.48),
        ('crate', 0.34, G, 0.18), ('crate', 0.66, G, 0.16),
        ('barrel', 0.44, G, 0.20), ('lamp', 0.28, 0.30, 0.14)]),
    'lab': place('room', [
        ('counter', 0.16, G, 0.30), ('counter', 0.84, G, 0.30),
        ('monitor', 0.84, G - 0.14, 0.16), ('rack', 0.50, G, 0.44),
        ('vent', 0.32, 0.32, 0.10)]),
    'controlroom': place('room', [
        ('screenwall', 0.50, 0.44, 0.26), ('console', 0.20, G, 0.24),
        ('console', 0.80, G, 0.24), ('rack', 0.94, G, 0.42)]),
    'powerstation': place('room', [
        ('turbine', 0.18, G, 0.40), ('turbine', 0.82, G, 0.40),
        ('pipes', 0.50, 0.28, 0.14), ('console', 0.50, G, 0.18)]),
    'server': place('aisle', [
        ('rack', 0.10, G, 0.62), ('rack', 0.20, G, 0.62),
        ('rack', 0.90, G, 0.62), ('rack', 0.80, G, 0.62)]),
    'mine': place('cave', [
        ('crate', 0.14, G, 0.14), ('barrel', 0.88, G, 0.18),
        ('pylon', 0.30, G, 0.30)]),
    'cave': place('cave', [
        ('rock', 0.12, G, 0.16), ('rock', 0.88, G, 0.14)]),
    'underwater': place('water', [
        ('rock', 0.14, G, 0.16), ('rock', 0.86, G, 0.13),
        ('crate', 0.30, G, 0.12)]),

    # ---- off the planet --------------------------------------------------
    'space': place('space', [('planet', 0.82, 0.30, 0.40)], ground=0.99),
    'station': place('box', [
        ('console', 0.18, G, 0.24), ('screenwall', 0.50, 0.40, 0.22),
        ('steeldoor', 0.86, G, 0.44)]),
    'moon': place('space', [
        ('crater', 0.20, 0.94, 0.08), ('crater', 0.80, 0.96, 0.06),
        ('planet', 0.84, 0.24, 0.26), ('rover', 0.16, 0.93, 0.16)],
        ground=0.93),
    'mars': place('space', [
        ('dome', 0.82, 0.92, 0.22), ('solarpanel', 0.16, 0.93, 0.20),
        ('crater', 0.44, 0.95, 0.07), ('rover', 0.30, 0.93, 0.14)],
        ground=0.93),
    'sky': place('sky', [], ground=0.97),

    # Three worlds you are standing ON, with nothing built on them. Each is a
    # bare shell and no props at all - the shells draw their own ground, and a
    # dome or a rover would contradict every script that puts somebody out
    # there without a suit.
    'venus': place('venus', [], ground=0.92),
    'mercury': place('mercury', [], ground=0.92),
    'marsbare': place('marsbare', [], ground=0.92),

    # ---- the Amazon --------------------------------------------------
    # `forest` already exists and is not this. It is five thin trunks on
    # bright spring grass - a temperate wood, drawn to be cheerful, and
    # right for what it was built for. A rainforest is the opposite picture
    # in every way that matters: the light comes from above and almost none
    # of it arrives, the trunks go up out of frame, and you can see about
    # four metres. You cannot get there by adding leaves to a bright wood.
    'rainforest': place('jungle', [
        ('fern', 0.09, 0.88, 0.12), ('fern', 0.90, 0.88, 0.14),
        ('bush', 0.24, 0.88, 0.13), ('rock', 0.78, 0.88, 0.08)],
        ground=0.88),
    # The same place with nothing in it at all, for the wide shot of one
    # small figure and no help - a prop in that frame would give her
    # something to be near, which is the opposite of the point.
    'deepforest': place('jungle', [], ground=0.88),
    'creek': place('creek', [
        ('fern', 0.06, 0.86, 0.11), ('fern', 0.95, 0.86, 0.12)],
        ground=0.90),
    # The view from a search plane. No props, ever: scale is what is missing
    # from this shot and anything recognisable would supply it.
    'canopy': place('canopy', [], ground=0.98),
    'rivershack': place('creek', [
        ('thatchhut', 0.74, 0.86, 0.30), ('canoe', 0.24, 0.90, 0.09),
        ('fern', 0.05, 0.86, 0.10)], ground=0.90),
    'station': place('jungle', [
        ('stilthouse', 0.70, 0.88, 0.34), ('fern', 0.10, 0.88, 0.12),
        ('bush', 0.28, 0.88, 0.12)], ground=0.88),
    # Inside the aircraft, before. Seats from behind and a window, which is
    # all a cabin is from row nineteen.
    # The shell draws its own seats, windows and bins, because all three
    # have to converge on the same vanishing point and a prop placed at a
    # fraction of the frame cannot know where that is.
    'cabin': place('cabin', [], ground=0.90),

    # ---- the middle ages -------------------------------------------------
    # Fifteen locations for about a page of data, which is the whole argument
    # for building places out of parts. The rule about leaving the middle of
    # the frame open matters more here than anywhere else in the file: a hall
    # is a room where somebody is standing in front of everybody, so the
    # furniture goes to the edges and the fire goes behind them.
    'greathall': place('hall', [
        ('banner', 0.16, 0.44, 0.34), ('banner', 0.84, 0.44, 0.34),
        ('hearth', 0.50, G, 0.44),
        ('longtable', 0.16, G, 0.16), ('bench', 0.16, G, 0.10),
        ('longtable', 0.86, G, 0.16), ('bench', 0.86, G, 0.10),
        ('chandelier', 0.50, 0.12, 0.08),
        ('torchbracket', 0.32, 0.42, 0.12), ('torchbracket', 0.68, 0.42, 0.12)]),
    'throneroom': place('hall', [
        ('banner', 0.30, 0.40, 0.36), ('banner', 0.70, 0.40, 0.36),
        ('throne', 0.50, G, 0.46),
        ('brazier', 0.16, G, 0.26), ('brazier', 0.84, G, 0.26),
        ('chandelier', 0.22, 0.14, 0.07), ('chandelier', 0.78, 0.14, 0.07)]),
    'tavern': place('stone', [
        ('hearth', 0.86, G, 0.40),
        ('barrel', 0.10, G, 0.24), ('barrel', 0.20, G, 0.20),
        ('longtable', 0.30, G, 0.14), ('bench', 0.30, G, 0.09),
        ('stool', 0.62, G, 0.16),
        ('chandelier', 0.46, 0.16, 0.07),
        ('torchbracket', 0.14, 0.40, 0.11), ('herbs', 0.62, 0.22, 0.10)]),
    'cottage': place('room', [
        ('hearth', 0.14, G, 0.38), ('cauldron', 0.30, G, 0.18),
        ('straw', 0.88, G, 0.10), ('herbs', 0.52, 0.24, 0.09),
        ('broom', 0.72, G, 0.26), ('table', 0.66, G, 0.16),
        ('stool', 0.80, G, 0.14), ('cat', 0.40, G, 0.10)]),
    'castle': place('land', [
        ('castle', 0.50, 0.66, 0.40),
        ('palisade', 0.10, 0.90, 0.12), ('grave', 0.88, 0.91, 0.08)],
        ground=0.90),
    'siege': place('land', [
        ('battlement', 0.66, 0.78, 0.24), ('tower', 0.90, 0.78, 0.34),
        ('catapult', 0.20, 0.92, 0.26), ('ladder', 0.50, 0.90, 0.26),
        ('palisade', 0.06, 0.93, 0.12), ('campfire', 0.36, 0.94, 0.08)],
        ground=0.92),
    'dungeon': place('stone', [
        ('bars', 0.86, G, 0.46), ('shackles', 0.16, 0.52, 0.20),
        ('straw', 0.30, G, 0.09), ('brazier', 0.66, G, 0.24),
        ('torchbracket', 0.44, 0.36, 0.11)]),
    'forge': place('stone', [
        ('forge', 0.84, G, 0.36), ('anvil', 0.20, G, 0.18),
        ('weaponrack', 0.60, G, 0.28), ('barrel', 0.06, G, 0.20),
        ('torchbracket', 0.38, 0.34, 0.10)]),
    'village': place('land', [
        ('cottage', 0.12, 0.90, 0.26), ('cottage', 0.86, 0.90, 0.22),
        ('church', 0.62, 0.86, 0.24), ('windmill', 0.34, 0.84, 0.20),
        ('well', 0.50, 0.92, 0.14), ('cart', 0.24, 0.93, 0.10)],
        ground=0.92),
    'marketsquare': place('land', [
        ('stall', 0.12, 0.91, 0.22), ('stall', 0.86, 0.91, 0.22),
        ('stall', 0.30, 0.88, 0.17),
        ('cart', 0.68, 0.92, 0.12), ('well', 0.50, 0.90, 0.12),
        ('cottage', 0.96, 0.86, 0.20)], ground=0.92),
    'square': place('land', [
        ('stake', 0.50, 0.92, 0.30), ('stocks', 0.14, 0.92, 0.16),
        ('gallows', 0.88, 0.91, 0.28),
        ('cottage', 0.30, 0.86, 0.18), ('church', 0.70, 0.85, 0.22)],
        ground=0.92),
    'monastery': place('hall', [
        ('stainedglass', 0.16, 0.52, 0.36), ('stainedglass', 0.84, 0.52, 0.36),
        ('altar', 0.50, G, 0.22), ('lectern', 0.26, G, 0.26),
        ('bench', 0.20, G, 0.10), ('bench', 0.80, G, 0.10),
        ('chandelier', 0.50, 0.14, 0.07)]),
    'courtroom': place('hall', [
        ('banner', 0.50, 0.36, 0.30),
        ('lectern', 0.72, G, 0.28), ('bench', 0.14, G, 0.11),
        ('bench', 0.88, G, 0.11), ('scales', 0.28, G, 0.22),
        ('torchbracket', 0.36, 0.40, 0.10)]),
    'warcamp': place('land', [
        ('pavilion', 0.16, 0.90, 0.26), ('pavilion', 0.84, 0.90, 0.22),
        ('campfire', 0.50, 0.92, 0.10), ('banner', 0.34, 0.62, 0.22),
        ('weaponrack', 0.68, 0.91, 0.16), ('cart', 0.06, 0.92, 0.11)],
        ground=0.92),
    # ---- the gym ---------------------------------------------------------
    # Eight rooms, and what separates them is not the furniture, it is what
    # kind of work happens in each. A weight room is iron at knee height, a
    # cardio floor is machines in a row facing the same way, a studio is an
    # empty floor. Fill any of them with the same kit and you have drawn the
    # same room three times.
    'weightroom': place('room', [
        ('mirror', 0.50, 0.42, 0.30),
        ('squatrack', 0.12, G, 0.50), ('squatrack', 0.88, G, 0.50),
        ('plates', 0.28, G, 0.22), ('plates', 0.72, G, 0.22),
        ('barbell', 0.50, G, 0.09), ('chalk', 0.40, G, 0.08)]),
    'cardio': place('room', [
        ('treadmill', 0.14, G, 0.40), ('treadmill', 0.36, G, 0.40),
        ('bike', 0.88, G, 0.30), ('rower', 0.66, G, 0.16),
        ('fountain', 0.50, G, 0.26), ('window', 0.72, 0.38, 0.20)]),
    'studio': place('room', [
        ('mirror', 0.22, 0.42, 0.34), ('mirror', 0.50, 0.42, 0.34),
        ('mirror', 0.78, 0.42, 0.34),
        ('mat', 0.18, G, 0.05), ('mat', 0.82, G, 0.05),
        ('medball', 0.92, G, 0.11), ('medball', 0.86, G, 0.08),
        ('roller', 0.08, G, 0.06), ('kettlebell', 0.30, G, 0.10),
        ('whiteboard', 0.66, 0.36, 0.14)]),
    'changingroom': place('room', [
        ('locker', 0.88, G, 0.54), ('locker', 0.78, G, 0.54),
        ('locker', 0.12, G, 0.54), ('bench', 0.50, G, 0.12),
        ('weighin', 0.30, G, 0.06), ('bin', 0.66, G, 0.12)]),
    'homegym': place('room', [
        ('squatrack', 0.80, G, 0.46), ('gymbench', 0.60, G, 0.16),
        ('plates', 0.92, G, 0.22), ('dumbbell', 0.34, G, 0.10),
        ('mat', 0.30, G, 0.04), ('shelf', 0.10, G, 0.30),
        ('whiteboard', 0.16, 0.40, 0.18)]),
    'boxgym': place('room', [
        ('punchbag', 0.16, G, 0.60), ('punchbag', 0.30, G, 0.54),
        ('pullup', 0.84, G, 0.52), ('mat', 0.56, G, 0.04),
        ('medball', 0.68, G, 0.12), ('whiteboard', 0.50, 0.38, 0.18)]),
    'track': place('land', [
        ('hills', 0.50, 0.56, 0.16),
        ('fence', 0.10, 0.72, 0.10), ('fence', 0.90, 0.72, 0.10),
        ('lanes', 0.50, 1.02, 0.22),
        ('cone', 0.24, 0.92, 0.06), ('cone', 0.76, 0.94, 0.06)],
        ground=0.90),
    # ---- making content ------------------------------------------------
    'creatorstudio': place('room', [
        ('backdrop', 0.52, G, 0.74),
        ('ringlight', 0.24, G, 0.70), ('softbox', 0.86, G, 0.58),
        ('tripod', 0.38, G, 0.62),
        ('table', 0.76, G, 0.26), ('laptop', 0.76, G - 0.10, 0.14),
        ('shelf', 0.09, 0.40, 0.22)]),
    'vanity': place('room', [
        ('bulbmirror', 0.32, 0.50, 0.34),
        ('table', 0.32, G, 0.26), ('chair', 0.44, G, 0.28),
        ('rail', 0.82, G, 0.44),
        ('clothespile', 0.60, G, 0.13)]),
    'closet': place('room', [
        ('rail', 0.24, G, 0.58), ('rail', 0.70, G, 0.58),
        ('wardrobe', 0.94, G, 0.66),
        ('shoes', 0.46, G, 0.10), ('clothespile', 0.58, G, 0.15),
        ('parcels', 0.06, G, 0.20)]),
    'gamingroom': place('room', [
        ('ledstrip', 0.50, 0.40, 0.10),
        ('deskrig', 0.66, G, 0.22), ('monitor', 0.66, G - 0.13, 0.26),
        ('gamingchair', 0.30, G, 0.52),
        ('console', 0.06, G, 0.18), ('shelf', 0.94, 0.38, 0.20)]),
    'driveway': place('land', [
        ('garagedoor', 0.16, 0.90, 0.40),
        ('cardoor', 0.74, 0.92, 0.34),
        ('bin', 0.03, 0.92, 0.12)]),

    'carinterior': place('box', [
        ('windscreen', 0.50, 0.52, 0.30),
        ('carseat', 0.13, G, 0.42), ('carseat', 0.87, G, 0.42),
        ('dash', 0.50, 0.70, 0.14)]),

    'calisthenics': place('land', [
        ('pullup', 0.16, 0.90, 0.40), ('pullup', 0.84, 0.90, 0.34),
        ('bench', 0.50, 0.92, 0.11), ('bush', 0.06, 0.91, 0.14),
        ('tree', 0.94, 0.90, 0.30) if False else ('bush', 0.94, 0.91, 0.16)],
        ground=0.92),

    'duckingpond': place('land', [
        ('pond', 0.56, 0.99, 0.12),
        ('duckingstool', 0.62, 0.90, 0.26),
        ('bush', 0.10, 0.90, 0.14), ('rock', 0.24, 0.91, 0.08),
        ('church', 0.86, 0.85, 0.18)], ground=0.90),
}


def ground_of(name):
    p = PLACES.get(name)
    if not p:
        return GY
    return p.get('ground') or GY


def draw(name, w, h, P, ink, blocky=False, portrait=False, night=False,
         seed=None, zoom=1.0):
    """Build one location: shell, then props, in the order they are listed.

    Later props are drawn over earlier ones, so a recipe reads back to front -
    what is furthest away goes first. That is the only ordering rule.
    """
    rec = PLACES[name]
    pal = palette(P, ink)
    # Local terrain colours must not leak into the next location's palette.
    if name == 'desert':
        pal.update(grass=pal['sand'], grass2=mix(pal['sand'], pal['wood'], .20),
                   grassdk=mix(pal['sand'], pal['bark'], .48))
    elif name == 'snow':
        pal.update(road=pal['snow'], kerb=mix(pal['snow'], pal['sky'], .20),
                   grass=pal['snow'], grass2=mix(pal['snow'], pal['sky'], .18))
    pen = Pen(w, h, pal, ink, blocky=blocky, portrait=portrait,
              seed=seed or name, zoom=zoom)
    gy = SHELLS[rec['shell']](pen, rec.get('sky'), night)
    gy = rec.get('ground') or gy
    def put(item):
        pname, x, base, size = item[:4]
        col = item[4] if len(item) > 4 else None
        fn = PROPS.get(pname)
        if fn is None:                      # a recipe naming a prop we removed
            return
        if pname not in NO_SHADOW:
            # where it meets the floor. Width is taken from the prop's height
            # because a recipe says how tall a thing is and the prop decides
            # how wide - so this is an estimate, and a slightly wrong shadow
            # still grounds an object that would otherwise float.
            shadow(pen, pen.X(x), pen.Y(base), pen.U(size) * 1.5)
        fn(pen, pen.X(x), pen.Y(base), pen.U(size),
           pal[col] if isinstance(col, str) else col)

    # Distant things first, then the haze, THEN everything near. Hazing at the
    # end instead washed out whatever else happened to share that band of the
    # frame - on the beach it faded the palm tree in the foreground because the
    # palm is the same height as the buildings half a mile behind it.
    far = [it for it in rec['props'] if it[0] in FAR]
    for item in far:
        put(item)
    if far and not blocky:
        im = haze(pen.im, pen, rec, far)
        pen.im = im
        pen.d = ImageDraw.Draw(pen.im)
    for item in rec['props']:
        if item not in far:
            put(item)
    return pen.result()


def shadow(pen, cx, by, w, dark=0.22):
    """The pool of shade where a prop meets the ground."""
    if w < 3:
        return
    h = max(2.0, w * 0.16)
    x0, y0 = int(cx - w * .5), int(by - h * .5)
    x1, y1 = int(cx + w * .5), int(by + h * .5)
    W, H = (pen.w, pen.h)
    ax0, ay0, ax1, ay1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if ax1 - ax0 < 2 or ay1 - ay0 < 2:
        return
    yy, xx = np.mgrid[ay0:ay1, ax0:ax1]
    d = np.sqrt(((xx - cx) / (w * .5)) ** 2 + ((yy - by) / (h * .5)) ** 2)
    a = np.clip(1.0 - d, 0, 1) ** 1.4 * dark
    if pen.blocky:
        a = np.round(a * 3) / 3
        reg = pen.a[ay0:ay1, ax0:ax1].astype(np.float32)
        pen.a[ay0:ay1, ax0:ax1] = np.clip(
            reg * (1 - a[..., None]), 0, 255).astype(np.uint8)
    else:
        reg = np.asarray(pen.im.crop((ax0, ay0, ax1, ay1)), np.float32)
        pen.im.paste(Image.fromarray(np.clip(
            reg * (1 - a[..., None]), 0, 255).astype(np.uint8)), (ax0, ay0))
        pen.d = ImageDraw.Draw(pen.im)


def haze(im, pen, rec, far):
    """Atmospheric perspective: distance drains colour toward the sky.

    Applied per band of the frame rather than per object, because the far props
    are the ones sitting up near the horizon and a band is far cheaper than
    masking each shape. Crude, and still the single biggest depth cue available.
    """
    top = min(pen.Y(it[2]) - pen.U(it[3]) for it in far)
    bot = max(pen.Y(it[2]) for it in far)
    if bot <= top:
        return im
    amt = max(FAR[it[0]] for it in far)
    a = np.asarray(im.convert('RGB'), np.float32)
    sky = a[max(0, int(top) - 4):max(2, int(top) - 1)].reshape(-1, 3).mean(0)
    h = a.shape[0]
    f = np.zeros(h, np.float32)
    lo, hi = int(max(0, top)), int(min(h, bot))
    if hi > lo:
        # strongest at the horizon, gone by the time it reaches the near ground
        f[lo:hi] = np.linspace(amt, 0.0, hi - lo) ** 1.3
    a = a + (sky.reshape(1, 1, 3) - a) * f[:, None, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


NAMES = sorted(PLACES)
