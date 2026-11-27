"""Folded into the main renderer. Nothing imports this any more.

This file drew its own torso, legs, arms, hands and head so the interaction
board could put a hand on a named point. That made it a second Sam: no
costume, no build, no hair, no gaze, no shoes, no listening, no emotion
transition - a different character design appearing for the length of an
action and then going away again.

The only thing it could do that `character()` could not was solve an arm to
a target, so `character()` learned that instead. It now takes `reach=(x, y)`
and points the nearest arm at it with a two-bone solve, keeping both bone
lengths and keeping the elbow on the side the pose had already chosen. The
board's `_hand_offset` is converted to render pixels at the one call site in
horizontal.py, and `_sit` picks the `sit` pose.

See horizontal.py: `_ik2`, `_ik_arm`, and `_story_actor`.
"""


def _gone(*_a, **_k):
    raise RuntimeError(
        "action_rig is gone - the interaction board draws through "
        "horizontal.character(..., reach=(x, y)) now. See this file's "
        "docstring.")


elbow = draw = _gone
