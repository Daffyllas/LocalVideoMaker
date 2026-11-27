# -*- coding: utf-8 -*-
"""A list of key poses at times, compiled into one animated Synfig document.

The engine's own pose blend, built earlier, refuses two poses that are not
made of the same limbs in the same order, and it is right to - a number
halfway between standing and lying on the floor is not half a person. The
same rule holds here and for the same reason, so every key in a track has
to have the same shape. What Synfig adds on top is the interpolation
itself: waypoints with real curves, overshoot where a movement should
carry, and a flat hold where a pose should settle.
"""
from . import sif


def _sig(box):
    return [(p[4], p[5], len(p[1])) for p in box[0] if p[0] == 'limb']


def check(keys):
    """Every key the same shape, or say exactly which one is not."""
    ref, ref_t = None, None
    for t, box, _i in keys:
        s = _sig(box)
        if ref is None:
            ref, ref_t = s, t
        elif s != ref:
            raise ValueError(
                "the pose at %.2fs is not built from the same limbs as the "
                "one at %.2fs (%d limbs vs %d). Synfig can only move a point "
                "that exists in every key - put a cut between them instead."
                % (t, ref_t, len(s), len(ref)))
    return ref


def build_body(rig, keys, desc="sam", interp="clamped"):
    """Everything except the face. `keys` is [(seconds, box, interp), ...]."""
    check(keys)
    ref = keys[0][1]
    parts0 = [p for p in ref[0] if p[0] == 'limb']
    import horizontal as H
    stick = str(ref[8].get('body')) == 'stick'
    layers, mitts = [], []
    for i, p in enumerate(parts0):
        tracks = []
        for n in range(len(p[1])):
            tr = []
            for t, box, ip in keys:
                q = [x for x in box[0] if x[0] == 'limb'][i]
                x, y = q[1][n]
                tr.append((t, (rig.ux(x), rig.uy(y)), ip or interp))
            tracks.append(tr)
        colr = rig.ink if stick else ref[6].get(p[4], rig.ink)
        layers.append(sif.outline_anim(tracks, rig.uw(p[2]), colr,
                                       "%s_%s_%d" % (desc, p[4], i)))
    mt = float(H.THEME.get('stick_hands') or 0.0)
    if mt and stick:
        for i, p in enumerate(parts0):
            if not (p[5] or p[4] == 'shoe'):
                continue
            tr = []
            for t, box, ip in keys:
                q = [x for x in box[0] if x[0] == 'limb'][i]
                hx2, hy2 = q[1][-1]
                tr.append((t, (rig.ux(hx2), rig.uy(hy2)), ip or interp))
            hr = p[2] * mt * (1.15 if p[4] == 'shoe' else 1.0)
            mitts.append(sif.circle_anim(tr, rig.uw(hr), rig.ink,
                                         "%s_mitt_%d" % (desc, i)))
    return layers + mitts


def build_faces(rig, keys, faces, cuts, desc="sam", interp="clamped"):
    """One import layer per face, each fading in when it is its turn.

    A face is a picture, not a shape, so it cannot be interpolated - a mouth
    halfway between calm and shocked is a smear. So they CUT, on `constant`
    waypoints, which is what a drawn character does anyway: the eyes change
    on one frame and that is the accent.
    """
    out = []
    order = [c[0] for c in cuts]
    for idx, (at, tag) in enumerate(cuts):
        png, n, rr = faces[tag]
        nxt = order[idx + 1] if idx + 1 < len(order) else None
        tl, br = [], []
        for t, box, ip in keys:
            hx, hy, hr = box[1], box[2], box[3]
            half = (n * 0.5) * (hr / rr) / rig.scale
            cx, cy = rig.ux(hx), rig.uy(hy)
            tl.append((t, (cx - half, cy + half), ip or interp))
            br.append((t, (cx + half, cy - half), ip or interp))
        fade = [(0.0, 1.0 if idx == 0 else 0.0, 'constant')]
        if idx > 0:
            fade.append((at, 1.0, 'constant'))
        if nxt is not None:
            fade.append((nxt, 0.0, 'constant'))
        out.append(sif.image_anim(png, tl, br, "%s_face_%s" % (desc, tag),
                                  fade=fade))
    return out


def build(rig, keys, head_png, head_n, head_rr, desc="sam", interp="clamped"):
    """`keys` is [(seconds, box, interp_or_None), ...]. Returns one group."""
    check(keys)
    ref = keys[0][1]
    parts0 = [p for p in ref[0] if p[0] == 'limb']
    layers, mitts = [], []

    # ---- the head, as a box that travels -------------------------------
    tl, br = [], []
    for t, box, ip in keys:
        hx, hy, rr = box[1], box[2], box[3]
        half = (head_n * 0.5) * (rr / head_rr) / rig.scale
        cx, cy = rig.ux(hx), rig.uy(hy)
        tl.append((t, (cx - half, cy + half), ip or interp))
        br.append((t, (cx + half, cy - half), ip or interp))
    head = sif.image_anim(head_png, tl, br, "%s_head" % desc)

    # ---- the mittens ----------------------------------------------------
    import horizontal as H
    mitt = float(H.THEME.get('stick_hands') or 0.0)
    stick = str(ref[8].get('body')) == 'stick'
    if mitt and stick:
        for i, p in enumerate(parts0):
            if not (p[5] or p[4] == 'shoe'):
                continue
            tr = []
            for t, box, ip in keys:
                q = [x for x in box[0] if x[0] == 'limb'][i]
                hx2, hy2 = q[1][-1]
                tr.append((t, (rig.ux(hx2), rig.uy(hy2)), ip or interp))
            hr = p[2] * mitt * (1.15 if p[4] == 'shoe' else 1.0)
            mitts.append(sif.circle_anim(tr, rig.uw(hr), rig.ink,
                                         "%s_mitt_%d" % (desc, i)))

    # ---- the limbs ------------------------------------------------------
    for i, p in enumerate(parts0):
        tracks = []
        for n in range(len(p[1])):
            tr = []
            for t, box, ip in keys:
                q = [x for x in box[0] if x[0] == 'limb'][i]
                x, y = q[1][n]
                tr.append((t, (rig.ux(x), rig.uy(y)), ip or interp))
            tracks.append(tr)
        colr = rig.ink if stick else ref[6].get(p[4], rig.ink)
        layers.append(sif.outline_anim(tracks, rig.uw(p[2]), colr,
                                       "%s_%s_%d" % (desc, p[4], i)))
    # limbs, then the mittens on their ends, then the face on top
    return sif.group(layers + mitts + [head], desc)
