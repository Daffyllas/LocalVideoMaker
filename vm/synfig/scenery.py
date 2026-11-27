# -*- coding: utf-8 -*-
"""The place, in our palette, as layers at different depths.

Flat shapes, because our art is flat. What the layering is for is PARALLAX:
a group can be given its own slow drift, and a bush two units behind the
character moving slower than the grass in front of him is the whole of what
tells an eye that a drawing has depth in it.
"""
import math
from . import sif
import horizontal as H


def _P(key, fallback):
    v = H.P.get(key)
    return tuple(v[:3]) if v else fallback


def ring(cx, cy, rx, ry, n=24, wob=0.0, seed=0):
    import random
    r = random.Random(seed)
    return [(cx + math.cos(i / n * 2 * math.pi) * rx * (1 + r.uniform(-wob, wob)),
             cy + math.sin(i / n * 2 * math.pi) * ry * (1 + r.uniform(-wob, wob)))
            for i in range(n)]


def build(rig, ground_y, print_at=None):
    """Returns [(name, group, depth)] furthest away first."""
    ux, uy, uw = rig.ux, rig.uy, rig.uw
    ink = rig.ink
    sky = _P('sky', (198, 214, 224))
    grass = _P('grass', (198, 172, 116))
    grassdk = _P('grassdk', (162, 140, 92))
    mud = (158, 132, 98)
    mud_d = (112, 92, 66)
    bush = (74, 108, 74)
    bush_d = (56, 86, 58)

    out = []
    gy = uy(ground_y)
    # The horizon is not where the character is standing.
    #
    # It was, in the first version, and distant hills therefore rose out of
    # his shoes. A flat landscape needs three lines, not one: the horizon
    # where the far things sit, the near ground where the character stands,
    # and the band of ground between them.
    hz = gy + 1.30
    mid = gy + 0.34

    # ---- far: a low ridge, sitting ON the horizon ------------------------
    pts = []
    x = -9.0
    while x <= 9.0:
        pts.append((x, hz + 0.16 + 0.42 * math.sin(x * 0.62 + 1.1) ** 2))
        x += 0.5
    pts += [(9.0, hz - 0.5), (-9.0, hz - 0.5)]
    out.append(("ridge", sif.group([sif.region(pts, (176, 190, 186), 'ridge')],
                                   'far'), 3.0))

    # ---- the ground: from the horizon down to the bottom of the frame ----
    g = [sif.region([(-9, hz), (9, hz), (9, gy - 6), (-9, gy - 6)], grass, 'soil'),
         sif.region([(-9, hz + .02), (9, hz + .02), (9, hz - .03), (-9, hz - .03)],
                    grassdk, 'skyline')]
    out.append(("ground", sif.group(g, 'ground'), 0.0))

    # ---- mid: bushes, standing between the horizon and him ---------------
    mids = []
    for i, (bx, br) in enumerate(((-3.6, 0.30), (3.1, 0.24), (4.9, 0.19))):
        mids.append(sif.region(ring(bx, mid + br * 0.55, br, br * 0.72, 18, .10, i),
                               bush_d, 'bush%d' % i))
        mids.append(sif.region(ring(bx - br * .22, mid + br * .70, br * .70,
                                    br * .52, 18, .10, i + 9), bush, 'bushl%d' % i))
    out.append(("bushes", sif.group(mids, 'mid'), 1.6))

    # ---- the footprint, pressed into wet ground -------------------------
    if print_at is not None:
        fx, fy = ux(print_at[0]), uy(print_at[1])
        pr = [sif.region(ring(fx, fy + .03, .95, .26, 22, .07, 5), mud, 'mud')]
        pr.append(sif.region(ring(fx + .13, fy + .065, .40, .135, 20, .04, 6),
                             mud_d, 'ball'))
        pr.append(sif.region(ring(fx - .34, fy - .005, .25, .090, 16, .04, 7),
                             mud_d, 'heel'))
        for k, (ox, oz, rr) in enumerate(((.56, .155, .085), (.44, .180, .070),
                                          (.32, .186, .062), (.20, .172, .053),
                                          (.09, .150, .046))):
            pr.append(sif.region(ring(fx + ox, fy + oz, rr, rr * .72, 12, .05, k),
                                 mud_d, 'toe%d' % k))
        out.append(("print", sif.group(pr, 'print'), -0.2))

    # ---- foreground grass, close to the lens ----------------------------
    fg = []
    import random
    rr = random.Random(3)
    for i, (gx, gh) in enumerate(((-4.1, .55), (-2.6, .44), (1.9, .50),
                                  (4.2, .60), (5.6, .40))):
        for k in range(5):
            f = (k / 4.0 - 0.5)
            fg.append(sif.outline([(gx + f * gh * .5, gy - .05),
                                   (gx + f * gh * .95 + rr.uniform(-.08, .08),
                                    gy - .05 + gh * rr.uniform(.55, 1.0))],
                                  0.018, grassdk, 'g%d_%d' % (i, k)))
    out.append(("fg", sif.group(fg, 'fg'), -1.0))
    return out, sky
