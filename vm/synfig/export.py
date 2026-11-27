# -*- coding: utf-8 -*-
"""One pose out of character(), as Synfig layers.

Nothing is drawn twice. The geometry, the colours and the line weight all
come out of the renderer that draws every other frame in this app, so a
character in Synfig is the same character - same proportions, same ink,
same dials - rather than a second drawing of him that will drift.
"""
import sys, os

from . import sif
import horizontal as H
from PIL import Image, ImageDraw

UNITS_H = 7.2          # how many sif units tall the frame is


class Rig(object):
    def __init__(self, theme='doodle', w=1280, h=720, ss=2, ground=0.86,
                 size=1.10):
        H.set_theme(theme)
        H.set_format(w, h, ss)
        self.theme, self.w, self.h = theme, w, h
        self.cx, self.feet = H.RW * 0.5, H.RH * ground
        # One unit is one hundredth of the frame height, in OUTPUT pixels.
        # The renderer draws at ss times that, so a render pixel is worth
        # ss times less. Getting this wrong is not subtle - the figure comes
        # out a third too big, which is what it did the first time.
        self.scale = (float(h) / UNITS_H) * ss
        # y=0 in a sif canvas is the middle of the frame, and our ground line
        # is not in the middle of anything.
        self.ground_u = -(ground - 0.5) * UNITS_H
        self.ink = tuple(H.INK[:3])
        # How big the figure is drawn. The head PNG has to be made at the
        # same size or the face arrives a different scale from the body,
        # which is the one mistake in this file that looks like a bug in
        # the character rather than a bug in the export.
        self.size = float(size)

    # ---- coordinates ---------------------------------------------------
    def ux(self, px):
        return (px - self.cx) / self.scale

    def uy(self, py):
        return (self.feet - py) / self.scale + self.ground_u

    def uw(self, w):
        return w / self.scale

    def pose(self, name, idx=3, beat_t=0.5, look=None, s=None, seed='sam'):
        """The geometry, exactly as the renderer would have drawn it."""
        box = []
        s = self.size if s is None else s
        H.character(ImageDraw.Draw(Image.new('RGBA', (1, 1))),
                    self.cx, self.feet, s, name, 'neutral', idx, seed=seed,
                    beat_t=beat_t, look=look, _collect=box)
        if not box:
            raise ValueError("pose %r never reaches finish_head - it cannot be "
                             "exported (lie, plank and pushup draw their own "
                             "head)" % name)
        return box[0]

    def head_png(self, path, expr='neutral', look=None, seed='sam', idx=3,
                 talk=0.0, rr=None):
        """Our real head, drawn by our real head(), to a transparent PNG.

        The face is most of who somebody is, and it is drawn by two hundred
        lines of eye, brow and hair code that has no business being ported to
        a second format. So it is not ported: Synfig gets the actual pixels
        and moves them around. Identity is preserved because it IS the same
        drawing.
        """
        rr = rr or (78 * self.size * H.THEME.get('head_scale', 1.0))
        pad = rr * 2.2
        n = int(pad * 2)
        im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
        lk = look or H.look_of(None)
        H.head(ImageDraw.Draw(im), n * 0.5, n * 0.5, rr, expr, idx, seed,
               look=lk, talk=talk)
        im.save(path)
        return path, n, rr

    # ---- the body, as layers -------------------------------------------
    def body_layers(self, box, desc=""):
        parts, hx, hy, rr, hand, foot, COL, lw, lk = box
        stick = str(lk.get('body')) == 'stick'
        # Back to front, the way the renderer itself paints: the limbs, then
        # the mittens over their ends, and the head goes on last of all.
        out, mitts = [], []
        for i, p in enumerate(parts):
            if p[0] == 'limb':
                pts = [(self.ux(x), self.uy(y)) for x, y in p[1]]
                kind = p[4]
                if stick:
                    # a stick limb IS the ink. There is nothing inside it.
                    out.append(sif.outline(pts, self.uw(p[2]), self.ink,
                                           "%s%s_%d" % (desc, kind, i)))
                    # and the mitten on the end of it. The stroke rounds its
                    # own cap, but a cap is exactly the width of the limb and
                    # a mitten is wider - that difference is the whole reason
                    # a hand reads as a hand rather than as the line stopping.
                    mitt = float(H.THEME.get('stick_hands') or 0.0)
                    if mitt and (p[5] or kind == 'shoe'):
                        hr = p[2] * mitt * (1.15 if kind == 'shoe' else 1.0)
                        hx2, hy2 = p[1][-1]
                        mitts.append(sif.circle(self.ux(hx2), self.uy(hy2),
                                                self.uw(hr), self.ink,
                                                "%smitt_%d" % (desc, i)))
                else:
                    # the ink first, then the fill inside it
                    out.append(sif.outline(pts, self.uw(p[2] + lw * 0.55),
                                           self.ink,
                                           "%s%s_%d_ink" % (desc, kind, i)))
                    out.append(sif.outline(pts, self.uw(p[2]),
                                           COL.get(kind, self.ink),
                                           "%s%s_%d" % (desc, kind, i)))
            elif p[0] == 'shape':
                pts = [(self.ux(x), self.uy(y)) for x, y in p[1]]
                out.append(sif.region(pts, COL.get(p[3], self.ink),
                                      "%s%s_%d" % (desc, p[3], i)))
        return out + mitts

    def head_layer(self, box, png, n, rr_png, desc=""):
        parts, hx, hy, rr, hand, foot, COL, lw, lk = box
        half = (n * 0.5) * (rr / rr_png) / self.scale
        cx, cy = self.ux(hx), self.uy(hy)
        return sif.image(png, cx - half, cy + half, cx + half, cy - half,
                         "%shead" % desc)
