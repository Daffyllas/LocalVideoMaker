# -*- coding: utf-8 -*-
"""A parsed beat in, a Synfig document out.

This is the only module that knows both halves. Everything below it -
export, deform, anim, sif - deals in geometry and XML and has never heard
of a beat; everything above it deals in beats and has never heard of
Synfig. Keeping that line sharp is what lets either side be rewritten.

The actions are compiled into KEY POSES with times, and Synfig finds the
frames between them. Timing comes from the narration that was actually
spoken, not from the length of the sentence: `on_word` is resolved through
cue_seconds, which measures the rendered clip, and an action with neither
a time nor a word is an error rather than a guess.
"""
import horizontal as H
from . import sif, export, deform, anim, scenery, plan

# How an action is shaped in time. Anticipation, the move itself, and a
# settle - rather than one pose stretched flat across a whole spoken line,
# which is the thing that makes generated animation read as generated.
ANTICIPATE = 0.34        # seconds of gathering before a big move
SETTLE = 0.45            # and of arriving afterwards
BREATH_HZ = 0.26         # a resting adult, near enough
BREATH_PX = 9.0          # how far the chest travels, in render pixels
HOLD_STEP = 0.42         # how often a held pose gets a fresh key
STRIDE = 170.0           # render px per walk cycle
CYCLE = 0.80             # seconds per walk cycle


def _at(a, beat, dur):
    """When an action happens, in seconds into the beat."""
    if a.get('at') is not None:
        return max(0.0, min(float(dur), float(a['at'])))
    w = a.get('on_word')
    if w:
        t = H.cue_seconds(beat.get('id'), beat.get('line'), w, dur)
        if t and 0.0 < t < dur:
            return float(t)
    return 0.0


def _depth(box, stand):
    """How far this pose is already crouched, in render pixels."""
    hips = [p[1][0][1] for p in box[0]
            if p[0] == 'limb' and p[4] == 'pants' and len(p[1]) == 3]
    base = [p[1][0][1] for p in stand[0]
            if p[0] == 'limb' and p[4] == 'pants' and len(p[1]) == 3]
    if not hips or not base:
        return 0.0
    return max(0.0, hips[0] - base[0])


def _rig(beat, w, h):
    style = beat.get('_style') or H.THEME.get('name') or 'sketch'
    return export.Rig(style, w, h, 2, ground=float(beat.get('ground', 0.90)),
                      size=float(beat.get('figure', 2.55)))


def keys_for(beat, dur, rig):
    """The action list, as key poses at times. Raises on anything unsupported."""
    sc = dict(beat.get('synfig') or {})
    # The beat already has an identity; the plan borrows it rather than
    # carrying a second one that could disagree.
    sc.setdefault('id', str(beat.get('id', '?')))
    sc.setdefault('narration', beat.get('line') or '')
    plan.validate(sc, templates=())
    stand = rig.pose('stand')
    ground = H.RH * float(beat.get('ground', 0.90))
    target = None
    for p in sc.get('props', []):
        if p.get('name'):
            target = (H.RW * 0.5 + float(p.get('x', 0.72)) * rig.scale,
                      ground + float(p.get('y', 8.0)))
    keys, faces = [], [(0.0, 'calm')]
    cur = stand
    travel = None
    for a in sc.get('actions', []):
        kind = a['action']
        t = _at(a, beat, dur)
        if kind == 'walk':
            end = float(a.get('until', min(dur, t + 2.4)))
            n = 0
            tt = t
            while tt < end:
                keys.append((tt, deform.walk(stand, ((tt - t) / CYCLE) % 1.0,
                                             stride=STRIDE), 'linear'))
                tt += 1.0 / H.FPS
                n += 1
            cycles = (end - t) / CYCLE
            travel = (t, end, cycles * STRIDE / rig.scale)
            cur = stand
            keys.append((end, stand, 'halt'))
        elif kind in ('stop', 'idle'):
            cur = stand
            keys.append((t, cur, 'halt'))
        elif kind == 'look':
            faces.append((t, str(a.get('to', 'down'))))
            keys.append((t, cur, 'halt'))
        elif kind == 'crouch':
            deep = float(a.get('depth', 300.0))
            keys.append((max(0.0, t - ANTICIPATE),
                         deform.crouch(stand, -40, lean=-5), 'auto'))
            cur = deform.crouch(stand, deep, lean=float(a.get('lean', 18)))
            keys.append((t + SETTLE, cur, 'clamped'))
        elif kind == 'stand_up':
            cur = stand
            keys.append((t + SETTLE, cur, 'auto'))
        elif kind in ('reach', 'pickup', 'point'):
            if target is None:
                raise plan.PlanError(
                    "%s needs something to reach for, and this scene has no "
                    "props on it" % kind)
            # Lean into it before giving up. A person reaching for something
            # just past their fingertips does not stop and file a complaint,
            # they tip forward and go lower - so try that, in increasing
            # amounts, exactly as far as a body would. Only when even the
            # deepest lean leaves the hand short is it genuinely out of
            # reach, and then it is an error rather than a hand hovering in
            # the air near the thing it is supposed to be touching.
            base = cur
            got = None
            for extra, lean in ((0.0, 18.0), (40.0, 26.0), (90.0, 34.0),
                                (150.0, 42.0)):
                cand = (base if extra == 0.0 else
                        deform.crouch(stand, _depth(base, stand) + extra,
                                      lean=lean))
                out, ok = deform.reach(cand, target)
                if ok:
                    got = out
                    break
            if got is None:
                raise plan.PlanError(
                    "the hand cannot get to %r even leaning into it - it is "
                    "out of arm's reach. Bring the prop closer (its `x` is "
                    "in frame-heights from the middle) or lower it."
                    % (a.get('target') or 'the target'))
            cur = got
            keys.append((t + SETTLE * 0.6, cur, 'halt'))
        elif kind == 'react':
            faces.append((t, str(a.get('face', 'shock'))))
            keys.append((t, deform.crouch(stand, 255, lean=6)
                         if cur is not stand else stand, 'auto'))
            hold = float(a.get('hold', 1.6))
            keys.append((min(dur, t + hold), keys[-1][1], 'halt'))
        elif kind == 'turn':
            faces.append((t, 'look'))
            keys.append((t + SETTLE, cur, 'clamped'))
        else:
            raise plan.PlanError("no drawing exists for action %r" % kind)
    if not keys:
        keys = [(0.0, stand, 'halt')]
    keys.sort(key=lambda k: k[0])
    if keys[0][0] > 0.0:
        keys.insert(0, (0.0, keys[0][1], 'halt'))
    if keys[-1][0] < dur:
        keys.append((dur, keys[-1][1], 'halt'))
    return _breathe(keys, dur), faces, travel


def _breathe(keys, dur):
    """A held pose is not a frozen one.

    The first render of this made a perfectly good crouch and then sat in it
    for three and a half seconds without a pixel moving, which reads as the
    video having stopped. A body at rest is never at rest: the chest rises,
    the shoulders follow it, and the weight drifts from one foot to the
    other. So any gap longer than a step gets keys filled into it with the
    breath applied - which costs nothing, because these are the frames
    Synfig was going to interpolate flat anyway.
    """
    import math
    out = []
    for i, (t, box, ip) in enumerate(keys):
        out.append((t, _breath_at(box, t), ip))
        if i + 1 >= len(keys):
            continue
        t2, box2, _ip2 = keys[i + 1]
        if box2 is not box or t2 - t <= HOLD_STEP * 1.5:
            continue                      # a move, not a hold
        n = int((t2 - t) / HOLD_STEP)
        for k in range(1, n):
            tt = t + (t2 - t) * k / float(n)
            out.append((tt, _breath_at(box, tt), 'clamped'))
    out.sort(key=lambda k: k[0])
    return out


def _breath_at(box, t):
    """The same pose, at the point in its breath that time t falls on.

    Closed form, like everything else that moves in this app: given a time
    it knows the answer, and it would give the same answer if the frames
    were asked for backwards.
    """
    import math
    rise = math.sin(t * BREATH_HZ * 2.0 * math.pi) * BREATH_PX
    if abs(rise) < 0.05:
        return box
    parts = [list(p) for p in box[0]]
    legs, shoes, upper = deform._named(parts)
    hips = [parts[li][1][0][1] for li in legs]
    hip_y = hips[0] if hips else None
    for ui in upper:
        pts = [tuple(q) for q in parts[ui][1]]
        parts[ui][1] = [
            (x, y - rise * (1.0 if hip_y is None else
                            max(0.0, min(1.0, (hip_y - y) / 220.0))))
            for x, y in pts]
    out = list(box)
    out[0] = [tuple(p) for p in parts]
    out[2] = box[2] - rise                      # and the head rides it
    return tuple(out)


def document(beat, dur, w, h, fps, frames):
    """The whole beat as one .sif, plus the bits of the cache key that are
    about the beat rather than about the document."""
    rig = _rig(beat, w, h)
    keys, faces, travel = keys_for(beat, dur, rig)
    ground = H.RH * float(beat.get('ground', 0.90))
    sc = beat.get('synfig') or {}
    pr = None
    for p in sc.get('props', []):
        pr = (H.RW * 0.5 + float(p.get('x', 0.72)) * rig.scale,
              ground + float(p.get('y', 8.0)))

    imgs = {}
    for tag, expr, gaze in (('calm', 'neutral', None),
                            ('down', 'neutral', 'down'),
                            ('think', 'dazed', 'down'),
                            ('shock', 'shock', None),
                            ('look', 'shock', 'left')):
        lk = dict(H.look_of(None))
        if gaze:
            lk['gaze'] = gaze
        import tempfile, os
        p = os.path.join(tempfile.gettempdir(),
                         'vm_face_%s_%s_%d.png' % (H.THEME.get('name'), tag,
                                                   int(rig.size * 100)))
        if not os.path.exists(p):
            rig.head_png(p, expr=expr, look=lk)
        from PIL import Image
        with Image.open(p) as im:
            n = im.size[0]
        imgs[tag] = (p, n, 78 * rig.size * H.THEME.get('head_scale', 1.0))

    body = anim.build_body(rig, keys, 'sam')
    face = anim.build_faces(rig, keys, imgs, faces, 'sam')
    tv = None
    if travel:
        t0, t1, units = travel
        tv = [(0.0, (-units, 0.0), 'linear'), (t1, (0.0, 0.0), 'linear'),
              (max(dur, t1), (0.0, 0.0), 'linear')]
    sam = sif.group(body + face, 'sam', travel=tv)

    sets, sky = scenery.build(rig, ground, pr)
    by = sorted(sets, key=lambda s: -s[2])
    layers = [sif.solid(sky, 'sky')]
    layers += [g for nm, g, d in by if nm not in ('print', 'fg')]
    layers.append(sam)
    layers += [g for nm, g, d in by if nm in ('print', 'fg')]
    text = sif.canvas(layers, w, h, export.UNITS_H, fps, frames - 1)
    meta = dict(style=H.THEME.get('name'), beat=str(beat.get('id')),
                dur=round(float(dur), 3), ground=beat.get('ground', 0.90),
                figure=beat.get('figure', 2.55))
    return text, meta
