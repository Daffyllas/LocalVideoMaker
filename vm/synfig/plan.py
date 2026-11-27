# -*- coding: utf-8 -*-
"""A scene plan: what a beat contains, checked before anything renders.

The point of validating up front is that a Synfig render is expensive and
a mistake found at frame 200 has already cost the frames before it. Every
name in a plan - character, prop, template, action - is checked against
what actually exists, and an unsupported request is REPORTED rather than
quietly swapped for something that does exist. A character who shrugs
because the engine had no word for what the script asked is worse than an
error message, because nobody finds out.

The shape is deliberately plain data. It has to survive being written by
hand today and by something cleverer later, and neither of those should
need this module to change.
"""
import json

# What the action library can actually do, today, demonstrated.
ACTIONS = {
    'idle':    "stands, breathing. The default",
    'look':    "the gaze moves, the body does not",
    'walk':    "a walk cycle whose planted foot does not slide",
    'stop':    "the travel ends on a settle rather than a stop",
    'turn':    "turns toward something",
    'point':   "points at a named target",
    'crouch':  "hip drops, knees solve, feet stay where they were",
    'stand_up': "the reverse of crouch, with the same planted feet",
    'reach':   "a hand travels to a named target and arrives on it",
    'pickup':  "reach, then the object follows the hand",
    'react':   "a readable surprise, and a hold after it",
}

# Which of those are real movement and which only change the face. Worth
# being explicit: a face-only action on a beat that needed a body is the
# most common way a scene comes out looking flat.
FACE_ONLY = ('look', 'react')

VIEWS = ('front',)          # honestly: one. A turned view is not drawn yet.
CAMERAS = ('wide',)         # and the camera is locked, as the brief asks
MOVES = ('still', 'drift', 'pan_left', 'pan_right', 'push_small')


class PlanError(ValueError):
    """Something in the plan does not exist. Says what, and what does."""


def _one_of(what, value, allowed, where):
    if value in allowed:
        return value
    near = [a for a in allowed if str(value)[:3] in a] or sorted(allowed)
    raise PlanError(
        "%s: %s %r is not supported.\n  Supported: %s%s"
        % (where, what, value, ", ".join(sorted(allowed)),
           ("\n  Did you mean %r?" % near[0]) if near else ""))


def validate(scene, characters=(), props=(), templates=()):
    """Check one scene. Returns it, or raises with a usable message."""
    where = "scene %s" % scene.get('id', '?')
    if not scene.get('id'):
        raise PlanError("every scene needs an id")
    if not isinstance(scene.get('narration', ''), str):
        raise PlanError("%s: narration must be text" % where)
    tpl = scene.get('template', 'sam_front')
    if templates and tpl not in templates:
        raise PlanError("%s: template %r is not in the library.\n"
                        "  Have: %s" % (where, tpl, ", ".join(sorted(templates))))
    _one_of("camera", scene.get('camera', 'wide'), CAMERAS, where)
    _one_of("move", scene.get('move', 'still'), MOVES, where)

    for c in scene.get('characters', []):
        if characters and c.get('name') not in characters:
            raise PlanError("%s: character %r is not in the cast.\n  Cast: %s"
                            % (where, c.get('name'), ", ".join(sorted(characters))))
        _one_of("view", c.get('view', 'front'), VIEWS, where)
    known_props = {p.get('name') for p in scene.get('props', [])}
    for p in scene.get('props', []):
        if props and p.get('name') not in props:
            raise PlanError("%s: prop %r is not in the library.\n  Have: %s"
                            % (where, p.get('name'), ", ".join(sorted(props))))

    who = {c.get('name') for c in scene.get('characters', [])}
    last = -1.0
    for i, a in enumerate(scene.get('actions', [])):
        aw = "%s, action %d" % (where, i + 1)
        _one_of("action", a.get('action'), ACTIONS, aw)
        if a.get('who') and who and a['who'] not in who:
            raise PlanError("%s: %r is not on this scene (%s)"
                            % (aw, a['who'], ", ".join(sorted(who)) or "nobody"))
        tgt = a.get('target')
        if tgt and known_props and tgt not in known_props and tgt not in who:
            raise PlanError(
                "%s: target %r is neither a prop on this scene nor somebody "
                "on it.\n  On this scene: %s"
                % (aw, tgt, ", ".join(sorted(known_props | who)) or "nothing"))
        at = a.get('at')
        if at is not None:
            at = float(at)
            if at < 0:
                raise PlanError("%s: starts at %.2fs" % (aw, at))
            if at < last:
                raise PlanError("%s: starts at %.2fs, before the one before it "
                                "(%.2fs). Actions are in order."
                                % (aw, at, last))
            last = at
        elif a.get('on_word'):
            pass                     # resolved against the narration later
        else:
            raise PlanError("%s: needs either `at` in seconds or `on_word`"
                            % aw)
    return scene


def validate_all(plan, characters=(), props=(), templates=()):
    scenes = plan.get('scenes') if isinstance(plan, dict) else plan
    if not scenes:
        raise PlanError("a plan with no scenes in it")
    seen = set()
    for s in scenes:
        if s.get('id') in seen:
            raise PlanError("two scenes share the id %r" % s.get('id'))
        seen.add(s.get('id'))
        validate(s, characters, props, templates)
    return scenes


def load(path, **kw):
    with open(path, encoding='utf-8') as fh:
        return validate_all(json.load(fh), **kw)
