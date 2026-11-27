# -*- coding: utf-8 -*-
"""The visual director: a narration line in, a timed list of events out.

Everything that draws in this engine already answers one question - what
does this beat look like at time t - and it has to, because beats render
out of order in separate processes and nothing can carry state between
them. A timeline fits that exactly: an event list is a pure function of
the beat, and asking it what is happening at 3.4 seconds is a filter.

So this module holds no state, draws nothing, and knows nothing about
pixels. It reads a parsed beat and returns a list of dicts. Whether any
of them is drawn is somebody else's problem, which is the only reason
this can be switched off and leave every existing script byte-identical.

The director is deliberately conservative. A beat that already carries
hand-written events keeps them and gets nothing added; a beat with none
gets a plan built from what the narration is doing. Guessing wrong and
moving something for no reason is worse than leaving it still - that is
the failure mode of every generated video, and the brief says so.
"""
import re

# --------------------------------------------------------------- vocabulary
# What an event can be. Grouped by what has to execute it, because that is
# the only distinction that matters downstream: some of these change a
# character, some change a prop, some draw over the finished frame, and
# some change the camera.
CHARACTER_EVENTS = (
    'character_enter', 'character_exit', 'character_move', 'character_pose',
    'character_turn', 'character_react', 'character_point', 'character_kneel',
    'character_sit', 'character_fall', 'character_reveal',
)
PROP_EVENTS = (
    'prop_enter', 'prop_move', 'prop_highlight', 'prop_remove',
)
OBJECT_EVENTS = (
    'object_spawn', 'object_duplicate', 'object_fade', 'object_scale',
    'object_rotate', 'object_connect',
)
GRAPHIC_EVENTS = (
    'text_pop', 'label', 'arrow', 'line_draw', 'circle_highlight',
    'map_marker', 'timeline', 'counter', 'diagram_build', 'diagram_remove',
)
WORLD_EVENTS = (
    'particle_start', 'particle_stop', 'background_change',
    'foreground_move', 'parallax', 'camera_drift',
)
EVENT_TYPES = (CHARACTER_EVENTS + PROP_EVENTS + OBJECT_EVENTS
               + GRAPHIC_EVENTS + WORLD_EVENTS)

# How long a beat may sit unchanged before it reads as a still picture with
# a voice over it. Measured off the reference videos rather than chosen: the
# two the channel is aimed at cut every 2.0 and 2.7 seconds.
QUIET_MAX = 2.6
# And the floor. Two events closer together than this are one event as far
# as a viewer is concerned, and stacking them just makes the frame noisy.
MIN_GAP = 0.45


# --------------------------------------------------------------- complexity
# Not every line deserves a diagram. A beat that is carrying the argument
# gets built up; a beat that is a breath between two of them gets left
# alone, and the contrast between them is most of what makes the busy ones
# land. A video where everything is level four is a video with no level
# four in it.
LEVEL_SIMPLE = 1        # the character and the weather, and nothing else
LEVEL_PROP = 2          # one object or one label arrives
LEVEL_SEQUENCE = 3      # several events, or a diagram assembling
LEVEL_EXPLAIN = 4       # the idea is drawn rather than illustrated

# Words that mean the line is doing work rather than passing time. Numbers
# and names are the strongest signal there is - the house style for this
# genre is claim, named source, precise number - so a line carrying one is
# a line worth drawing.
_NUMBER = re.compile(r'\b\d[\d,\.]*\b|\b(?:one|two|three|four|five|six|seven'
                     r'|eight|nine|ten|hundred|thousand|million|percent)\b',
                     re.I)
_CONTRAST = re.compile(r'\b(?:but|however|instead|rather than|not\b.*\bit'
                       r'|whereas|while|except|although)\b', re.I)
_LIST = re.compile(r'\b(?:one|two|three|four|five)\.\s', re.I)
_QUESTION = re.compile(r'\?\s*$')


def level(beat):
    """How much this beat should be built up. 1 to 4.

    Read off the sentence rather than off a dial in the script, because the
    writer already said what matters by writing it - a line with a number
    and a name in it is doing different work from "so what happened next",
    and asking them to also tag it would be asking twice.
    """
    line = str(beat.get('line') or '')
    if not line.strip():
        return LEVEL_SIMPLE
    words = len(line.split())
    score = 0
    if _NUMBER.search(line):
        score += 2
    if _LIST.match(line.strip()):
        score += 2            # "Three. Small populations lose variation."
    if _CONTRAST.search(line):
        score += 1
    if _QUESTION.search(line):
        score += 1
    if words >= 22:
        score += 1
    if words <= 7:
        score -= 1            # a short line is a beat, and beats are quiet
    if beat.get('icon') or beat.get('diagram'):
        score += 2
    return max(LEVEL_SIMPLE, min(LEVEL_EXPLAIN, 1 + score))


# ------------------------------------------------------------------ the plan
def _at(events, start, end, kind, **rest):
    ev = dict(start=round(float(start), 3), end=round(float(end), 3),
              type=kind)
    ev.update(rest)
    events.append(ev)
    return ev


def _spread(dur, n):
    """`n` moments across a beat, none of them on top of the narration's
    first breath and none of them stacked.

    Starting at zero puts an event under the first syllable, where the
    viewer is still reading the cut. Ending at `dur` puts one under the
    last, where they are already leaving.
    """
    if n <= 0:
        return []
    lo, hi = min(0.55, dur * 0.18), max(0.6, dur * 0.88)
    if n == 1:
        return [lo + (hi - lo) * 0.42]
    step = (hi - lo) / float(n - 1)
    if step < MIN_GAP:
        n = max(1, int((hi - lo) / MIN_GAP) + 1)
        step = (hi - lo) / float(max(1, n - 1))
    return [lo + step * i for i in range(n)]


def plan(beat, dur, cue=None):
    """The timed events for one beat.

    `cue(word)` gives the second at which a word is spoken, measured off the
    rendered narration. When it is available the director hangs events on
    words rather than on arithmetic, which is the whole difference between
    a thing appearing when it is mentioned and a thing appearing near when
    it is mentioned.
    """
    if beat.get('events'):
        return list(beat['events'])       # hand-written wins, always
    line = str(beat.get('line') or '')
    if not line.strip():
        return []
    dur = max(0.4, float(dur or 0.0))
    lv = level(beat)
    ev = []

    # ---- always: the room is alive ----------------------------------
    # Not a decision the director makes per beat. Ambience is a property of
    # the place and it loops; saying so here is what lets the executor turn
    # it off for a card or a diagram without every script having to.
    if beat.get('bg') not in ('card', 'black') and not beat.get('diagram'):
        _at(ev, 0.0, dur, 'particle_start', scope='scene')

    if lv <= LEVEL_SIMPLE:
        return ev

    # ---- the numbers in the line ------------------------------------
    # A number said out loud and not shown is the single most common miss
    # in this genre. Hang it on the word.
    # Adjacent number words are ONE number. "a hundred thousand years ago"
    # is not two facts, and popping HUNDRED and then THOUSAND a second
    # later is the kind of thing that reads as a machine counting words.
    _raw = [(m.start(), m.end(), m.group(0)) for m in _NUMBER.finditer(line)]
    nums, _prev = [], None
    for st, en, tx in _raw:
        if _prev is not None and st - _prev[1] <= 2:
            _prev = (_prev[0], en, line[_prev[0]:en])
            nums[-1] = _prev[2]
        else:
            _prev = (st, en, tx)
            nums.append(tx)
    nums = [n.strip() for n in nums][:2]
    slots = _spread(dur, min(3, lv))
    used = []
    for i, n in enumerate(nums):
        t = None
        if cue:
            try:
                t = float(cue(n))
            except Exception:
                t = None
        if t is None or t <= 0.05 or t >= dur - 0.2:
            t = slots[min(i, len(slots) - 1)]
        if any(abs(t - u) < MIN_GAP for u in used):
            continue
        used.append(t)
        _at(ev, t, min(dur, t + 1.1), 'text_pop', text=n.upper(),
            where='upper')

    if lv <= LEVEL_PROP:
        return ev

    # ---- the beat needs to move more than once ----------------------
    # The rule from the brief, applied as a rule rather than as a vibe: no
    # stretch longer than QUIET_MAX with nothing happening in it.
    marks = sorted(used) or []
    edges = [0.0] + marks + [dur]
    for a, b in zip(edges, edges[1:]):
        if b - a <= QUIET_MAX:
            continue
        n = int((b - a) // QUIET_MAX)
        for k in range(1, n + 1):
            t = a + (b - a) * k / float(n + 1)
            if any(abs(t - u) < MIN_GAP for u in used):
                continue
            used.append(t)
            # What happens is chosen by what is in the beat, in order of
            # how little it can go wrong: move something that is already
            # there before introducing something that is not.
            if beat.get('props'):
                _at(ev, t, min(dur, t + 0.9), 'prop_highlight',
                    which=str((beat['props'][0] or {}).get('id') or ''))
            elif len(beat.get('chars') or []) > 1:
                _at(ev, t, min(dur, t + 0.7), 'character_react',
                    who=None, strength=0.6)
            else:
                _at(ev, t, min(dur, t + 0.8), 'circle_highlight',
                    target='subject')

    if lv <= LEVEL_SEQUENCE:
        return sorted(ev, key=lambda e: e['start'])

    # ---- level four: draw the idea ----------------------------------
    # Only where an icon is already on the beat. Inventing a metaphor from
    # a sentence is the part of this that can be confidently wrong, and a
    # confidently wrong picture is worse than no picture.
    if beat.get('icon'):
        t0 = min(0.7, dur * 0.2)
        _at(ev, t0, min(dur, t0 + 0.8), 'object_spawn',
            asset=str(beat['icon']), count=1)
        if dur - t0 > 2.2:
            _at(ev, t0 + 1.4, min(dur, t0 + 2.4), 'object_duplicate',
                asset=str(beat['icon']), count=4, spread='horizontal')
        if dur - t0 > 3.4:
            _at(ev, t0 + 2.6, dur, 'object_fade', percentage=45)
    return sorted(ev, key=lambda e: e['start'])


def active(events, t):
    """The events happening at time t, in the order they started."""
    return [e for e in (events or [])
            if float(e.get('start', 0)) <= t <= float(e.get('end', 0))]


def progress(event, t):
    """How far through an event we are, 0 to 1."""
    a, b = float(event.get('start', 0)), float(event.get('end', 0))
    if b <= a:
        return 1.0
    return max(0.0, min(1.0, (t - a) / (b - a)))
