# -*- coding: utf-8 -*-
"""Actions our pose library does not contain, built from the geometry it does.

Ninety-one poses, and none of them is a crouch that can move. `kneel` and
`squat` exist but they are different limb lists - a different number of
limbs in a different order - so nothing can travel between them and a
standing figure. That is the gap: our limbs are a flat list recomputed every
frame with no skeleton, so "the same body, lower" is not a thing that can be
asked for.

It is a thing that can be COMPUTED, though, because the list is not
arbitrary: a leg is hip, knee, ankle, and that is a two-bone chain whether
anybody wrote down that it was one. So this drops the hip, leaves the
ankles where they are, and solves the knees - which is a crouch with the
feet planted, in our own art, from our own numbers.
"""
import math
import horizontal as H

HIP, KNEE, ANKLE = 0, 1, 2


def _len(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def _named(parts):
    """Which part is which, by shape rather than by index.

    Deliberately not a table of "limb 4 is the torso". The eight styles do
    not agree on what a body is made of: `doodle` draws the torso as a limb,
    `pastel` draws it as a filled shape, `toon` adds a neck, and a table
    would have been right for the style it was written against and quietly
    wrong for the other seven. So: legs are the three-point trouser chains,
    feet are the shoes, and EVERYTHING ELSE is upper body and travels with
    the hip - which needs no list and cannot go out of date.
    """
    legs, shoes, upper = [], [], []
    for i, p in enumerate(parts):
        if p[0] == 'limb':
            kind, pts = p[4], p[1]
            if kind == 'shoe':
                shoes.append(i)
            elif kind == 'pants' and len(pts) == 3:
                legs.append(i)
            else:
                upper.append(i)
        elif p[0] == 'shape':
            upper.append(i)
    return legs, shoes, upper


def crouch(box, drop, splay=1.0, lean=0.0):
    """The same body, `drop` render-pixels lower, with the feet where they were.

    `drop` is how far the hip travels. `splay` pushes the knees out as they
    bend, which is what a real crouch does and what stops the legs reading
    as a pair of scissors. `lean` tips the torso forward over the knees,
    because a person who crouches straight-backed falls over.
    """
    parts = [list(p) for p in box[0]]
    hx, hy, rr, hand, foot, COL, lw, lk = box[1], box[2], box[3], box[4], \
        box[5], box[6], box[7], box[8]
    legs, shoes, upper = _named(parts)
    if len(legs) != 2:
        raise ValueError(
            "a crouch needs two three-point legs and this pose has %d - it is "
            "not a standing figure, so there is nothing to bend" % len(legs))

    hip = parts[legs[0]][1][HIP]
    new_hip = (hip[0], hip[1] + drop)

    ankles = {}
    for n, li in enumerate(legs):
        pts = [tuple(q) for q in parts[li][1]]
        thigh = _len(pts[HIP], pts[KNEE])
        shin = _len(pts[KNEE], pts[ANKLE])
        ankle = pts[ANKLE]
        # out to the side the knee already points, so the solver keeps the
        # leg bending the way a knee bends
        side = 1.0 if pts[KNEE][0] >= pts[HIP][0] else -1.0
        hint = (pts[KNEE][0] + side * 60.0 * splay, pts[KNEE][1])
        knee, _t, _ok = H._ik2(new_hip[0], new_hip[1], hint[0], hint[1],
                               ankle[0], ankle[1], thigh, shin)
        parts[li][1] = [new_hip, knee, ankle]
        ankles[li] = ankle
    # a planted foot does not move, so `shoes` is deliberately untouched

    # everything above the hip travels with it, and tips forward
    def tip(p):
        x, y = p
        up = max(0.0, hip[1] - y)          # how far above the hip it started
        return (x + lean * up * 0.01, y + drop)

    for ui in upper:
        idx = 1 if parts[ui][0] == 'limb' else 1
        parts[ui][idx] = [tip(tuple(q)) for q in parts[ui][idx]]
    nhx, nhy = tip((hx, hy))
    nhand = None if hand is None else (tip((hand[0], hand[1])) + tuple(hand[2:]))
    if nhand is not None:
        nhand = (nhand[0], nhand[1], hand[2], hand[3])
    return ([tuple(p) for p in parts], nhx, nhy, rr, nhand, foot, COL, lw, lk)


def reach(box, target, which='right'):
    """Put a hand on a point, and let the elbow work out where it goes.

    Same two-bone chain as the leg, and the same solver the renderer already
    uses for [act] reach. A hand that ends up near the thing it is reaching
    for is the difference between a character touching a footprint and a
    character gesturing at the floor.
    """
    parts = [list(p) for p in box[0]]
    legs, shoes, upper = _named(parts)
    arms = [i for i in upper
            if parts[i][0] == 'limb' and parts[i][5] and len(parts[i][1]) == 3]
    if not arms:
        raise ValueError("this pose has no three-point arm to reach with")
    arms.sort(key=lambda i: parts[i][1][-1][0])
    ai = arms[-1] if which == 'right' else arms[0]
    pts = [tuple(q) for q in parts[ai][1]]
    upper = _len(pts[0], pts[1])
    fore = _len(pts[1], pts[2])
    elbow, tgt, ok = H._ik2(pts[0][0], pts[0][1], pts[1][0], pts[1][1],
                            target[0], target[1], upper, fore)
    parts[ai][1] = [pts[0], elbow, tgt]
    out = list(box)
    out[0] = [tuple(p) for p in parts]
    out[4] = (tgt[0], tgt[1], 1, 1.0)
    return tuple(out), ok


def walk(box, phase, stride=150.0, lift=42.0, bob=14.0, swing=0.55):
    """One frame of a walk, in body-local coordinates, with no foot sliding.

    Foot sliding is not a stylistic problem, it is an arithmetic one: the
    body travels at some speed, and a foot that is on the ground has to
    travel backwards through the body's frame at exactly that speed or it
    scrapes. So the cycle is written in terms of where the foot IS rather
    than what angle the leg is at, and the knee is solved afterwards.

    `phase` is 0..1 through one full cycle - two steps. `stride` is how far
    apart the feet get, in render pixels, and it has to match the distance
    the character actually travels per cycle or the scraping comes straight
    back.
    """
    import math
    parts = [list(p) for p in box[0]]
    legs, shoes, upper = _named(parts)
    if len(legs) != 2:
        raise ValueError("a walk needs two three-point legs")

    hip = tuple(parts[legs[0]][1][HIP])
    ground = max(parts[li][1][ANKLE][1] for li in legs)
    # Which shoe belongs to which ankle, worked out BEFORE anything moves.
    # Matching them inside the loop looked fine and was wrong: by the second
    # leg the first shoe had already been moved, so it either matched nothing
    # or matched its neighbour, and both feet ended up on the same spot.
    shoe_of = {}
    for li in legs:
        ank = tuple(parts[li][1][ANKLE])
        for si in shoes:
            if si in shoe_of.values():
                continue
            sp = tuple(parts[si][1][0])
            if abs(sp[0] - ank[0]) < 2.0 and abs(sp[1] - ank[1]) < 2.0:
                shoe_of[li] = si
                break
    shoe_vec = {li: (tuple(parts[si][1][1])[0] - tuple(parts[si][1][0])[0],
                     tuple(parts[si][1][1])[1] - tuple(parts[si][1][0])[1])
                for li, si in shoe_of.items()}
    # up on the passing foot, down on the contacts. Twice a cycle.
    dy = -bob * abs(math.sin(phase * 2.0 * math.pi))
    new_hip = (hip[0], hip[1] + dy)

    for n, li in enumerate(legs):
        pts = [tuple(q) for q in parts[li][1]]
        thigh = _len(pts[HIP], pts[KNEE])
        shin = _len(pts[KNEE], pts[ANKLE])
        ph = (phase + 0.5 * n) % 1.0
        # Each leg swings about ITS OWN stance, not about the hip. Measuring
        # from the hip put the near leg's foot where the far leg's should be
        # and the two crossed over on the first frame - a walk drawn by
        # somebody who had never seen one. A person's feet stay on their own
        # sides of the body the whole way through a stride.
        rest = pts[ANKLE][0]
        if ph < 0.5:                       # stance: planted, sliding back
            u = ph / 0.5
            fx = rest + stride * (0.5 - u)
            fy = ground
        else:                              # swing: lifted, coming forward
            u = (ph - 0.5) / 0.5
            e = u * u * (3.0 - 2.0 * u)    # ease, so it lands rather than stops
            fx = rest + stride * (-0.5 + e)
            fy = ground - lift * math.sin(math.pi * u)
        side = 1.0 if fx >= new_hip[0] else -1.0
        hint = (new_hip[0] + side * 40.0, (new_hip[1] + fy) * 0.5)
        knee, tgt, _ok = _ik2(new_hip[0], new_hip[1], hint[0], hint[1],
                              fx, fy, thigh, shin)
        parts[li][1] = [new_hip, knee, tgt]
        # the foot goes with the ankle, keeping its own length and angle
        si = shoe_of.get(li)
        if si is not None:
            ox, oy = shoe_vec[li]
            parts[si][1] = [tgt, (tgt[0] + ox, tgt[1] + oy)]

    # the body rides the hip, and the arms swing against the legs
    for ui in upper:
        pts = [tuple(q) for q in parts[ui][1]]
        is_arm = (parts[ui][0] == 'limb' and parts[ui][5] and len(pts) == 3)
        if is_arm:
            # which arm, and therefore which leg it opposes
            right = pts[-1][0] >= hip[0]
            a = math.sin(phase * 2.0 * math.pi + (0.0 if right else math.pi))
            sh = (pts[0][0], pts[0][1] + dy)
            up_l = _len(pts[0], pts[1])
            fo_l = _len(pts[1], pts[2])
            hx = pts[2][0] + a * stride * swing * 0.45
            hy = pts[2][1] + dy + abs(a) * 6.0
            side = 1.0 if pts[1][0] >= pts[0][0] else -1.0
            hint = (pts[1][0] + side * 20.0, pts[1][1] + dy)
            el, tg, _o = _ik2(sh[0], sh[1], hint[0], hint[1], hx, hy,
                              up_l, fo_l)
            parts[ui][1] = [sh, el, tg]
        else:
            parts[ui][1] = [(q[0], q[1] + dy) for q in pts]

    out = list(box)
    out[0] = [tuple(p) for p in parts]
    out[2] = box[2] + dy                    # the head rides too
    return tuple(out)


from horizontal import _ik2                 # noqa: E402  (used above)
