"""A music bed sequenced from drum and bass hits, written in the script.

The bed the app shipped with was four sine waves and a blip on a half-second
grid. It stays out of the way, which is most of the job, but it is recognisably
a computer humming. This builds a bed out of short percussive sounds arranged
on a musical grid - which is what actually reads as "music" under narration -
and the arrangement is written in the script, in the same plain text as
everything else:

    TUNE: chase
      tempo 96
      chords Am | Am | F | G
      kick    x...x...x...x...
      snare   ....x.......x...
      hat     x.x.x.x.x.x.x.x.
      bass    x.....x.x.......
      chord   x...............
    END

    MUSIC: chase

Sixteen steps to the bar. `x` is a hit, `X` is an accent, anything else is a
rest, and spaces are ignored so you can group them however you like. Write
thirty-two steps and it is a two-bar phrase.

Two things make this worth having at all:

  * Nothing is licensed. A bed sequenced here is yours - no Content ID claim,
    no non-commercial trap, nothing to dispute. That is the one thing a
    downloaded track can never offer.
  * It fits the video exactly. It is written to the length of the timeline, so
    there is no loop seam and no fade-out over the last word.

The sounds are synthesised (see `kit`), so this needs no audio files. Drop real
one-shots into music/samples/ - kick.wav, snare.wav, hat.wav, openhat.wav,
bass.wav, chord.wav - and those are used instead, with nothing else to change.
"""
import os
import wave
import zlib

import numpy as np

STEPS = 16                      # sixteenth notes in a bar
CALM, TENSE = 'calm', 'tense'
# Eleven now, and the two that matter most are the last two. Six of these are
# a rhythm section - a rhythm section with nothing on top of it is a backing
# track, which is exactly what this used to sound like. `pad` holds underneath
# so there is body between the chord stabs, and `lead` plays an actual tune.
PARTS = ('kick', 'snare', 'clap', 'tom', 'shaker', 'hat', 'openhat',
         'bass', 'chord', 'pad', 'lead',
         # ---- the medieval four. A period sound is not a modern bed with the
         # drums turned down: it is a different set of instruments, and these
         # are the four that carry it. `drone` is the important one - a held
         # fifth under everything is what makes a tune sound like it comes
         # from before anybody agreed on what a chord was.
         'lute', 'drone', 'tabor', 'bell',
         # ---- the West Coast two. `whine` is the high, sliding, vibrato
         # synth over the top of a G-funk beat; `sub` is the long, deep bass
         # under the kick that the whole thing sits on.
         'whine', 'sub')

REST, HIT, ACCENT = 0, 1, 2

# The reference pitch of the synthesised bass and chord samples, as a note.
# Everything a tune asks for is reached by transposing from here.
SAMPLE_NOTE = 'f'
NOTES = {'c': 0, 'c#': 1, 'db': 1, 'd': 2, 'd#': 3, 'eb': 3, 'e': 4, 'fb': 4,
         'f': 5, 'f#': 6, 'gb': 6, 'g': 7, 'g#': 8, 'ab': 8, 'a': 9, 'a#': 10,
         'bb': 10, 'b': 11, 'cb': 11}
CHORDS = {'': (0, 4, 7), 'maj': (0, 4, 7), 'major': (0, 4, 7),
          'm': (0, 3, 7), 'min': (0, 3, 7), 'minor': (0, 3, 7),
          '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'min7': (0, 3, 7, 10),
          'maj7': (0, 4, 7, 11), 'm9': (0, 3, 7, 14), 'add9': (0, 4, 7, 14),
          'sus2': (0, 2, 7), 'sus4': (0, 5, 7), 'dim': (0, 3, 6),
          'aug': (0, 4, 8), '5': (0, 7), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9)}

# How loud each part sits relative to the others, before the whole bed is
# levelled to match what the app already mixed against.
GAIN = {'kick': 0.62, 'snare': 0.80, 'clap': 0.62, 'tom': 0.58,
        'shaker': 0.30, 'hat': 0.46, 'openhat': 0.34,
        'bass': 0.40, 'chord': 0.52,
        # both deliberately quiet. This plays under a voice, and a melody that
        # competes with the narration is a melody nobody thanks you for.
        'pad': 0.26, 'lead': 0.34,
        # the drone sits lowest of all: it never stops, and anything that
        # never stops has to be quieter than anything that does
        'lute': 0.34, 'drone': 0.20, 'tabor': 0.54, 'bell': 0.30,
        # the whine is the hook, so it is the loudest melody voice here, and
        # still under the narration; the sub is felt more than heard
        'whine': 0.38, 'sub': 0.46}

DEFAULT_TEMPO = 82.0            # slow enough to sit under speech
DEFAULT_CHORDS = [(0, CHORDS['add9'])]


def tune(name='tune', tempo=DEFAULT_TEMPO, chords=None, walk=None,
         melody=None, chordtext='', swing=0.5, **rows):
    """Assemble a tune. Rows are given in `x...` notation, one per part.

    `chordtext` is what the writer actually typed ("Am | F"). Chord names do
    not survive being turned into semitones and intervals, and the editor has
    to be able to show you back what you wrote, so it is carried along.
    """
    return {'name': name, 'tempo': float(tempo),
            'chords': list(chords or DEFAULT_CHORDS),
            'chordtext': chordtext,
            'walk': list(walk or [0]),
            # Where the lead goes, in semitones above the chord root. Same
            # trick as the bass walk: the grid says WHEN a note is played and
            # this says WHICH, so nobody has to know any music to get a tune.
            'melody': list(melody or [12, 16, 19, 16, 12, 19, 24, 19]),
            # Swing: how late the off-beat sixteenths land. 0.5 is straight;
            # 0.58-0.62 is the MPC feel that old-school hip-hop is built on.
            # The whole difference between a drum machine and a beat.
            'swing': float(swing or 0.5),
            'rows': {k: steps(v) for k, v in rows.items() if k in PARTS}}


def steps(row):
    """'x..X x...' -> [1,0,0,2, 1,0,0,0]. Anything not x or X is a rest."""
    if not isinstance(row, str):
        return list(row)
    return [ACCENT if c == 'X' else HIT if c == 'x' else REST
            for c in row.replace(' ', '').replace('|', '')]


# ------------------------------------------------------------- the built-in
# The bed you get without writing anything. It is two tunes rather than one,
# switched by the script's own calm/tense mood - which is why it is defined
# here as a pair and everything downstream treats a user's single tune as a
# pair whose halves happen to be identical.
#
# Calm is deliberately thin: kick on the one and the three, hats on eighths, no
# snare at all. A backbeat under a talking head is exhausting over ten minutes.
# Tense earns the snare.
BUILTIN = {
    CALM: tune('groove', 82,
               chords=[(0, (0, 7, 12, 16)), (9, (0, 7, 12, 15)),
                       (5, (0, 7, 12, 16)), (7, (0, 7, 12, 14))],
               walk=[0, 7, 0, 12],
               kick='x.......x.......',
               snare='................',
               hat='x.x.x.x.x.x.x.x.',
               openhat='..............x.',
               bass='x.......x...x...',
               chord='x...............',
               pad='x...............'),
    TENSE: tune('groove', 82,
                chords=[(0, (0, 3, 7, 10)), (0, (0, 3, 7, 10)),
                        (3, (0, 4, 7, 11)), (-2, (0, 3, 7, 10))],
                walk=[0, 0, 7, 0, 12, 0, 7, 5],
                kick='x.....x.x.......',
                snare='....x.......x...',
                hat='xxxxxxxxxxxxxxxx',
                openhat='..............x.',
                bass='x.x.x.x.x.x.x.x.',
                chord='x.......x.......',
                pad='x...............',
                lead='......x.......x.'),
}

KEY_HZ = 174.0                  # what the old sine bed was centred on


# ------------------------------------------------------------- the presets
# Nobody opens an empty step grid and writes a good drum part. Knowing what a
# hi-hat should do is a skill, and the app should not require it - so these are
# starting points, named for how they FEEL rather than what they are, each
# carrying its own tempo and chords so no music theory is needed to use one.
# Picking one drops it into the script as an ordinary TUNE block, and from
# there it is just text you can edit.
# Fifty of them. Twelve were here already and their names have not changed,
# because scripts in the wild say MUSIC: thinking and that has to keep working.
# The other thirty-eight exist because twelve was never really a choice - two
# of them fitted most videos and the rest sat unused.
#
# Each carries a family so the picker can group them, its own tempo and its own
# chords, and an arrangement across the eleven parts. None of this is music
# theory you have to know: pick one, hear it, move the squares you do not like.
PRESETS = [
    # ---------------------------------------------------------- underscore
    ('steady', 'underscore', 'plain and unhurried - the safe one', 84, 'F | F | Bb | C',
     dict(kick='x.......x.......', hat='x.x.x.x.x.x.x.x.',
          bass='x.......x...x...', chord='x...............',
          pad='x...............', lead='....x.......x...')),
    ('gentle', 'underscore', 'soft, warm, stays out of the way', 72, 'C | Am | F | G',
     dict(kick='x...............', hat='..x...x...x...x.',
          bass='x.......x.......', chord='x.......x.......',
          pad='x...............', lead='....x.......x...')),
    ('thinking', 'underscore', 'ticking along, waiting for an answer', 88, 'Am7 | Am7 | Dm7 | G',
     dict(hat='x...x...x...x...', shaker='..x...x...x...x.',
          bass='x.......x.......', chord='x...............',
          pad='x...............', lead='....x.......x..x')),
    ('quiet', 'underscore', 'almost nothing - for a long explanation', 68, 'C | C | Am | Am',
     dict(shaker='....x.......x...', bass='x...............',
          pad='x...............', lead='........x.......')),
    ('drift', 'underscore', 'floating, no floor under it', 66, 'Fmaj7 | Fmaj7 | Cmaj7 | Cmaj7',
     dict(shaker='..x...x...x...x.', bass='x.......x.......',
          pad='x...............', lead='......x.........')),
    ('patient', 'underscore', 'slow and unbothered, room to talk', 74, 'G | G | Em | C',
     dict(kick='x.......x.......', hat='....x.......x...',
          bass='x.......x.......', pad='x...............',
          lead='............x...')),
    ('warm', 'underscore', 'kind, close, a hand on the shoulder', 76, 'F | C | Dm | Bb',
     dict(kick='x...............', shaker='..x...x...x...x.',
          bass='x.......x.......', chord='x.......x.......',
          pad='x...............', lead='....x.......x...')),
    ('hollow', 'underscore', 'empty room, nobody coming', 62, 'Am | Am | Am | Am',
     dict(bass='x...............', pad='x...............',
          lead='..........x.....')),
    ('still', 'underscore', 'held, waiting, nothing moving yet', 70, 'Dm | Dm | Gm | Gm',
     dict(shaker='........x.......', bass='x...............',
          pad='x...............')),
    ('lull', 'underscore', 'the calm before you say the hard part', 64, 'Em | Em | C | C',
     dict(hat='........x.......', bass='x.......x.......',
          pad='x...............', lead='............x...')),

    # -------------------------------------------------------------- drive
    ('driving', 'drive', 'forward motion, keeps things moving', 104, 'Am | Am | F | G',
     dict(kick='x.....x.x.......', snare='....x.......x...',
          hat='x.x.x.x.x.x.x.x.', shaker='..x...x...x...x.',
          bass='x.x.x.x.x.x.x.x.', chord='x...............',
          pad='x...............', lead='..x...x...x...x.')),
    ('chase', 'drive', 'fast and relentless', 132, 'Am | Am | F | G',
     dict(kick='x...x...x...x...', snare='....X.......x...',
          hat='xxxxxxxxxxxxxxxx', shaker='..x...x...x...x.',
          bass='x.....x.x.......', chord='x...............',
          lead='x.x.x.x.x.x.x.x.')),
    ('hype', 'drive', 'busy, loud, everything at once', 124, 'Am | F | C | G',
     dict(kick='x..x..x.x..x....', snare='....x.......x...',
          clap='....x.......x...', hat='xxxxxxxxxxxxxxxx',
          openhat='..............x.', shaker='x.x.x.x.x.x.x.x.',
          bass='x.x.x.x.x.x.x.x.', chord='X.......x.......',
          lead='x...x...x...x...')),
    ('engine', 'drive', 'machinery, steady and unstoppable', 112, 'Em | Em | Em | D',
     dict(kick='x...x...x...x...', hat='xxxxxxxxxxxxxxxx',
          bass='x.x.x.x.x.x.x.x.', chord='x.......x.......',
          lead='..x...x...x...x.')),
    ('march', 'drive', 'square-shouldered, going somewhere', 96, 'Dm | Dm | Bb | C',
     dict(kick='x...x...x...x...', snare='....x.......x...',
          tom='............x.x.', hat='x.x.x.x.x.x.x.x.',
          bass='x...x...x...x...', chord='x...............',
          lead='x.......x.......')),
    ('runner', 'drive', 'light on its feet, going fast', 138, 'C | G | Am | F',
     dict(kick='x.....x.x.......', shaker='xxxxxxxxxxxxxxxx',
          hat='..x...x...x...x.', bass='x.x.x.x.x.x.x.x.',
          lead='x.x.x...x.x.x...')),
    ('pursuit', 'drive', 'somebody is behind you', 146, 'Am | Am | Gm | Am',
     dict(kick='x..x..x.x..x..x.', snare='....x.......x...',
          hat='xxxxxxxxxxxxxxxx', bass='x.x.x.x.x.x.x.x.',
          lead='x...x...x...x...')),
    ('rally', 'drive', 'building, everybody joining in', 118, 'C | F | G | C',
     dict(kick='x...x...x...x...', clap='....x.......x...',
          hat='x.x.x.x.x.x.x.x.', shaker='..x...x...x...x.',
          bass='x...x...x...x...', chord='x.......x.......',
          pad='x...............', lead='....x...x...x...')),
    ('grind', 'drive', 'heavy work, no glamour in it', 92, 'Em | Em | C | C',
     dict(kick='x.......x...x...', snare='....x.......x...',
          tom='..........x.....', hat='x.x.x.x.x.x.x.x.',
          bass='x.x.....x.x.....', chord='X...............')),
    ('sprint', 'drive', 'flat out, short of breath', 150, 'Am | C | G | Am',
     dict(kick='x...x...x...x...', snare='....x.......x...',
          clap='............x...', hat='xxxxxxxxxxxxxxxx',
          bass='x.x.x.x.x.x.x.x.', lead='x.x.x.x.x.x.x.x.')),

    # ------------------------------------------------------------ tension
    ('tense', 'tension', 'something is wrong and you know it', 92, 'Dm | Dm | Dm | C',
     dict(kick='x.......x...x...', hat='xxxxxxxxxxxxxxxx',
          bass='x...x...x...x.x.', chord='x...............',
          pad='x...............', lead='......x.......x.')),
    ('dark', 'tension', 'low and unfriendly', 70, 'Dm | Dm | Bb | A',
     dict(kick='X.......x...x...', openhat='..............x.',
          bass='x...x.......x...', chord='X...............',
          pad='x...............')),
    ('dread', 'tension', 'it has not happened yet, and it will', 60, 'Am | Am | Fm | Fm',
     dict(kick='X...............', tom='............X...',
          bass='x...............', pad='x...............')),
    ('creep', 'tension', 'something moving where it should not', 80, 'Cm | Cm | Cm | B',
     dict(shaker='x.x.x.x.x.x.x.x.', bass='x.......x.......',
          pad='x...............', lead='..........x.....')),
    ('unease', 'tension', 'nothing visible, everything wrong', 84, 'Bm | Bm | Gm | Gm',
     dict(hat='..x...x...x...x.', bass='x...x...x...x...',
          pad='x...............', lead='....x.......x...')),
    ('threat', 'tension', 'it knows where you live', 74, 'Fm | Fm | Db | C',
     dict(kick='X.......X.......', tom='..........x.x...',
          bass='x...x...x...x...', chord='X...............',
          pad='x...............')),
    ('storm', 'tension', 'weather coming in, and fast', 108, 'Dm | Dm | Am | Bb',
     dict(kick='x.....x.x.......', snare='....x.......X...',
          tom='............x.x.', hat='xxxxxxxxxxxxxxxx',
          bass='x.x.x.x.x.x.x.x.', chord='X...............')),
    ('warning', 'tension', 'the alarm before the alarm', 100, 'Em | Em | Em | Em',
     dict(kick='x.......x.......', hat='x...x...x...x...',
          bass='x...x...x...x...', lead='x...x...x...x...')),
    ('panic', 'tension', 'no time left at all', 142, 'Dm | Dm | Dm | Dm',
     dict(kick='x..x..x.x..x..x.', snare='....x...x...x...',
          hat='xxxxxxxxxxxxxxxx', bass='xxxxxxxxxxxxxxxx',
          lead='x.x.x.x.x.x.x.x.')),
    ('cold', 'tension', 'clinical, uncaring, the lab at night', 78, 'Cm | Cm | Gm | Gm',
     dict(shaker='x...x...x...x...', bass='x.......x.......',
          pad='x...............', lead='........x.......')),

    # ----------------------------------------------------------- the turn
    ('epic', 'reveal', 'big and slow, for the reveal', 76, 'Cm | Ab | Eb | Bb',
     dict(kick='X.......X.......', snare='............X...',
          tom='............x.x.', openhat='..............x.',
          bass='x.......x.......', chord='X...............',
          pad='x...............', lead='........x.......')),
    ('rise', 'reveal', 'it is getting bigger', 88, 'C | G | Am | F',
     dict(kick='x.......x.......', clap='............x...',
          hat='x.x.x.x.x.x.x.x.', bass='x.......x...x...',
          chord='x.......x.......', pad='x...............',
          lead='....x...x...x...')),
    ('monument', 'reveal', 'enormous and very old', 64, 'Dm | Bb | F | C',
     dict(kick='X.......X.......', tom='............X...',
          bass='x.......x.......', chord='X...............',
          pad='x...............', lead='............x...')),
    ('dawn', 'reveal', 'the good ending', 80, 'F | C | G | Am',
     dict(kick='x...............', shaker='..x...x...x...x.',
          bass='x.......x.......', chord='x.......x.......',
          pad='x...............', lead='....x...x...x...')),
    ('verdict', 'reveal', 'the answer, and it is final', 72, 'Am | F | C | G',
     dict(kick='X.......X.......', snare='............X...',
          bass='x.......x.......', chord='X.......x.......',
          pad='x...............', lead='........x.......')),
    ('wonder', 'reveal', 'looking up at something huge', 68, 'Cmaj7 | Cmaj7 | Fmaj7 | Fmaj7',
     dict(shaker='..x...x...x...x.', bass='x.......x.......',
          pad='x...............', lead='....x.......x..x')),

    # ------------------------------------------------------------- bright
    ('playful', 'bright', 'bouncy and a bit silly', 116, 'C | F | C | G',
     dict(kick='x...x..x..x.....', snare='....x.......x...',
          clap='....x.......x...', hat='x.xxx.xxx.xxx.xx',
          bass='x..x..x...x.x...', chord='x.......x.......',
          lead='x.x.x...x.x.x...')),
    ('bounce', 'bright', 'cheerful, keeps hopping', 124, 'G | Em | C | D',
     dict(kick='x.....x.x.....x.', clap='....x.......x...',
          hat='x.x.x.x.x.x.x.x.', bass='x..x..x...x.x...',
          lead='x...x.x.x...x.x.')),
    ('skip', 'bright', 'light and a little cheeky', 132, 'C | Am | F | G',
     dict(kick='x.....x.x.......', shaker='x.xx..x.x.xx..x.',
          bass='x..x..x...x.x...', lead='x.x...x.x.x...x.')),
    ('toybox', 'bright', 'small, wind-up, slightly odd', 128, 'C | C | G | G',
     dict(kick='x.......x.......', shaker='x.x.x.x.x.x.x.x.',
          bass='x...x...x...x...', lead='x.x.x.x.x.x.x.x.')),
    ('sunny', 'bright', 'nothing bad is happening', 108, 'F | Bb | C | F',
     dict(kick='x...............', clap='....x.......x...',
          hat='..x...x...x...x.', bass='x.......x.......',
          chord='x.......x.......', pad='x...............',
          lead='....x...x...x...')),
    ('strut', 'bright', 'pleased with itself', 100, 'E7 | E7 | A7 | E7',
     dict(kick='x.....x.x.......', snare='....x.......x...',
          hat='x.xxx.xxx.xxx.xx', bass='x.x...x.x.x...x.',
          lead='..x...x...x...x.')),

    # --------------------------------------------------------------- fact
    ('news', 'fact', 'clipped and businesslike', 100, 'Em | Em | C | D',
     dict(kick='x.......x.......', snare='....x.......x...',
          hat='x.x.x.x.x.x.x.x.', bass='x...x...x...x...',
          lead='..x...x...x...x.')),
    ('brief', 'fact', 'short sentences, no adjectives', 104, 'Am | Am | G | G',
     dict(kick='x.......x.......', shaker='x.x.x.x.x.x.x.x.',
          bass='x...x...x...x...', lead='x.......x.......')),
    ('ticker', 'fact', 'numbers going past', 112, 'Dm | Dm | C | C',
     dict(hat='xxxxxxxxxxxxxxxx', shaker='x...x...x...x...',
          bass='x.x.x.x.x.x.x.x.', lead='x...x...x...x...')),
    ('report', 'fact', 'even, sober, gets on with it', 92, 'G | G | C | D',
     dict(kick='x.......x.......', hat='..x...x...x...x.',
          bass='x.......x...x...', chord='x...............',
          pad='x...............')),
    ('clockwork', 'fact', 'a mechanism, doing its job', 96, 'Am | Am | Em | Em',
     dict(shaker='x.x.x.x.x.x.x.x.', hat='....x.......x...',
          bass='x...x...x...x...', lead='x...x...x...x...')),

    # ---------------------------------------------------------------- sad
    ('sad', 'weight', 'slow and heavy, for the bad news', 64, 'Am | Am | Dm | Em',
     dict(kick='x...............', hat='....x.......x...',
          bass='x...........x...', chord='x...............',
          pad='x...............', lead='........x.......')),
    ('loss', 'weight', 'it is already gone', 58, 'Dm | Dm | Gm | Am',
     dict(bass='x...............', chord='x...............',
          pad='x...............', lead='..........x.....')),
    ('tender', 'weight', 'gentle about something painful', 68, 'F | Dm | Bb | C',
     dict(shaker='........x.......', bass='x.......x.......',
          chord='x.......x.......', pad='x...............',
          lead='....x.......x...')),
    ('resolve', 'weight', 'sad, but standing up again', 78, 'Am | F | C | G',
     dict(kick='x.......x.......', shaker='..x...x...x...x.',
          bass='x.......x.......', chord='x.......x.......',
          pad='x...............', lead='....x...x...x...')),
    ('memory', 'weight', 'a long time ago, and clear', 70, 'Cmaj7 | Am7 | Fmaj7 | G',
     dict(shaker='..x...x...x...x.', bass='x.......x.......',
          pad='x...............', lead='....x.......x...')),

    # ----------------------------------------------------------- medieval
    # Ten, and none of them uses a kick or a hi-hat. That is deliberate and it
    # is most of the trick: a modern kit under a lute sounds like a fantasy
    # video game, and a tabor with a drone under it sounds like the period.
    # The chords lean on Dorian and Aeolian - minor with a raised sixth, no
    # leading note - because a plain major-minor cadence is three hundred
    # years too late for any of these videos.
    ('court', 'medieval', 'a lute dance in a hall - light on its feet', 104,
     'Dm | C | Dm | Dm',
     dict(tabor='x..x..x.x..x..x.', shaker='..x...x...x...x.',
          drone='x...............', lute='x.x.x..xx.x.x...',
          bass='x.......x.......')),
    ('alehouse', 'medieval', 'a tavern, and everybody has had a few', 128,
     'G | F | G | G',
     dict(tabor='x..xx..xx..xx..x', clap='....x.......x...',
          drone='x...............', lute='x.xxx.x.x.xxx.x.',
          bass='x...x...x...x...')),
    ('warmarch', 'medieval', 'an army on a road, and it is not stopping', 92,
     'Am | Am | G | Am',
     dict(tabor='x...x...x...x...', tom='........x.......',
          drone='x...............', lute='x.......x...x...',
          bass='x.......x.......')),
    ('pestilence', 'medieval', 'a bell tolling over an empty town', 54,
     'Dm | Dm | Bb | A',
     dict(bell='x...............', drone='x...............',
          pad='x...............', bass='x...............')),
    ('siegework', 'medieval', 'the ring closing, and the food running out', 76,
     'Em | Em | C | D',
     dict(tabor='x.......x...x...', tom='............x...',
          drone='x...............', bass='x.......x.......',
          lute='........x.......')),
    ('plainsong', 'medieval', 'a stone church, and voices in it', 60,
     'Am | G | Am | Am',
     dict(drone='x...............', pad='x...............',
          bell='x...............', lute='....x.......x...')),
    ('omen', 'medieval', 'something is wrong and nobody has said it yet', 70,
     'Em | Em | Am | Em',
     dict(shaker='........x.......', drone='x...............',
          lute='..x.......x.....', bass='x...............')),
    ('feast', 'medieval', 'the hall is full and the food is coming in', 116,
     'C | G | Am | F',
     dict(tabor='x..x..x.x..x..x.', clap='....x.......x...',
          shaker='..x...x...x...x.', drone='x...............',
          lute='x.x.x.xxx.x.x.x.', bass='x...x...x...x...')),
    ('sentence', 'medieval', 'a court, a bell, and no way out of it', 52,
     'Dm | Dm | Dm | Dm',
     dict(bell='x.......x.......', tom='x...............',
          drone='x...............', bass='x...............')),
    # ---------------------------------------------------------------- gym
    # Eight, and they are a CURVE rather than a set: warmup at the bottom,
    # hype at the top, and defeat off the end of it. A training video is one
    # long build and then a drop, and the music has to be able to do both -
    # eight presets that are all 'intense' can only do the middle.
    ('warmup', 'gym', 'loosening off, nothing heavy yet', 96, 'Am | Am | F | G',
     dict(kick='x.......x.......', hat='..x...x...x...x.',
          shaker='x.x.x.x.x.x.x.x.', bass='x.......x...x...',
          chord='x...............', pad='x...............')),
    ('workset', 'gym', 'the working sets - head down, no drama', 108,
     'Am | Am | Dm | Am',
     dict(kick='x...x...x...x...', snare='....x.......x...',
          hat='xxxxxxxxxxxxxxxx', bass='x.x.x.x.x.x.x.x.',
          chord='x.......x.......', lead='......x.......x.')),
    ('heavy', 'gym', 'the bar is loaded and it is not going to be pretty', 88,
     'Em | Em | C | Em',
     dict(kick='x..x..x.x..x..x.', snare='....x.......x...',
          tom='............x.x.', hat='x.x.x.x.x.x.x.x.',
          bass='x..x..x.x..x..x.', chord='x...............',
          pad='x...............')),
    ('pr', 'gym', 'the last set. Everything on the bar', 74,
     'Dm | Dm | Bb | C',
     dict(kick='x.......x.......', tom='x.......x...x...',
          bass='x...............', chord='x.......x.......',
          pad='x...............', lead='........x.......')),
    ('cardio', 'gym', 'steady, endless, feet on a belt', 148,
     'C | Am | F | G',
     dict(kick='x...x...x...x...', hat='..x...x...x...x.',
          openhat='..............x.', shaker='xxxxxxxxxxxxxxxx',
          bass='x...x...x...x...', chord='x.......x.......',
          lead='....x...x...x..x')),
    ('montage', 'gym', 'the montage. Everything at once', 128,
     'Am | F | C | G',
     dict(kick='x...x...x...x...', snare='....x.......x...',
          clap='....x.......x...', hat='xxxxxxxxxxxxxxxx',
          openhat='......x.......x.', bass='x.x.x.x.x.x.x.x.',
          chord='x...x...x...x...', pad='x...............',
          lead='x.x.x..xx.x.x.x.')),
    ('cooldown', 'gym', 'it is over and it went well', 72, 'F | C | Dm | Bb',
     dict(shaker='..x...x...x...x.', bass='x.......x.......',
          chord='x.......x.......', pad='x...............',
          lead='....x.......x...')),
    ('defeat', 'gym', 'you did not get the lift', 60, 'Am | Am | Am | Am',
     dict(bass='x...............', pad='x...............',
          lead='..........x.....')),

    ('hunt', 'medieval', 'horses, and something running', 138,
     'Am | Am | E | Am',
     dict(tabor='x.x.x.x.x.x.x.x.', tom='......x.......x.',
          drone='x...............', lute='x..x.xx.x..x.xx.',
          bass='x...x...x...x...')),

    # ---------------------------------------------------------- old school
    # Boom bap. 86-100 on the clock, the hat swung, the snare late and heavy,
    # the bass a two-note walk, a stab on the one. Written here, so nothing
    # is sampled and nothing is licensed. MUSIC: boombap is all a script says.
    ('boombap', 'oldschool', 'the plain one - kick, late snare, swung hat', 90, 'Am7 | Am7 | Dm7 | Em7',
     dict(swing=0.6, kick='x.....x...x.....', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          bass='x.....x.x.......', chord='x...............', walk=[0, 0, 7, 0, 10, 0, 7, 5],
          lead='..........x.....', melody=[12, 15, 12, 10])),
    ('brooklyn', 'oldschool', 'hard kick, rimshot feel, minor and moody', 92, 'Dm | Dm | Bb | A7',
     dict(swing=0.58, kick='x..x....x.x.....', snare='....X.......X..x', hat='x.x.x.x.x.x.xxx.',
          bass='x.......x...x...', chord='x.......x.......', pad='x...............', walk=[0, 0, 0, -2])),
    ('queensbridge', 'oldschool', 'slow, heavy, a piano stab on the one', 86, 'Em | Em | Cmaj7 | B7',
     dict(swing=0.6, kick='x.......x..x....', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          bass='x.....x.........', chord='x...............', lead='......x.....x...', walk=[0, 7, 0, 5],
          melody=[12, 15, 19, 15])),
    ('bronx', 'oldschool', 'the block party: clap on two and four, open hat', 96, 'G | G | C | D',
     dict(swing=0.56, kick='x.....x.x.......', clap='....x.......x...', hat='x.x.x.x.x.x.x.x.',
          openhat='......x.......x.', bass='x.x...x.x.x...x.', chord='x.......x.......', walk=[0, 0, 7, 7, 12, 7, 5, 0])),
    ('dusty', 'oldschool', 'crate-digger loop, thin and old, lots of air', 88, 'Fm7 | Fm7 | Bbm7 | Cm7',
     dict(swing=0.6, kick='x.......x.......', snare='....X.......X...', shaker='..x...x...x...x.',
          bass='x.......x.......', pad='x...............', lead='....x.......x...', melody=[12, 10, 12, 15])),
    ('lowend', 'oldschool', 'jazzy, the bass walks, the hat whispers', 90, 'Gm7 | C7 | Fmaj7 | Bbmaj7',
     dict(swing=0.62, kick='x.....x...x.....', snare='....x.......x...', hat='..x...x...x...x.',
          bass='x.x.x.x.x.x.x.x.', pad='x...............', walk=[0, 3, 5, 7, 5, 3, 0, -2])),
    ('cypher', 'oldschool', 'a loop for rhymes: sparse, all pocket', 92, 'Cm | Cm | Cm | Cm',
     dict(swing=0.6, kick='x.....x.x.......', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          bass='x.......x.....x.', walk=[0, 0, 3])),
    ('golden', 'oldschool', 'golden era: bright stab, shaker, tight kick', 94, 'Am | G | F | E7',
     dict(swing=0.58, kick='x..x..x.x.......', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          shaker='..x...x...x...x.', bass='x.....x.x...x...', chord='x.......x.......',
          lead='......x.......x.', melody=[12, 12, 15, 17])),
    ('trainyard', 'oldschool', 'rolling, the hats double up like wheels', 92, 'Em7 | Em7 | Am7 | Am7',
     dict(swing=0.57, kick='x.....x...x.....', snare='....X.......X...', hat='xxx.xxx.xxx.xxx.',
          bass='x.......x.x.....', pad='x...............', walk=[0, 0, 7, 0])),
    ('nightbus', 'oldschool', 'late and slow, a pad under it, half-time', 84, 'Bm | Bm | G | A',
     dict(swing=0.6, kick='x.........x.....', snare='........X.......', hat='x.x.x.x.x.x.x.x.',
          bass='x.........x.....', pad='x...............', lead='............x...', melody=[12, 10])),
    ('rooftop', 'oldschool', 'summer: major, a lead hook, hand claps', 96, 'C | Em | F | G',
     dict(swing=0.58, kick='x.....x.x.......', clap='....x.......x...', hat='x.x.x.x.x.x.x.x.',
          bass='x...x.x.x...x...', chord='x.......x.......', lead='..x...x...x.....', melody=[12, 16, 19, 16, 12, 19])),
    ('concrete', 'oldschool', 'hard and cold: kick and snare only, no hat', 88, 'Fm | Fm | Fm | Db',
     dict(swing=0.6, kick='x.....x.x.......', snare='....X.......X...',
          bass='x.......x.......', pad='x...............')),
    ('breakbeat', 'oldschool', 'the drum break: busy kick, ghost snares', 98, 'Dm7 | Dm7 | Gm7 | A7',
     dict(swing=0.56, kick='x..x..x..x..x...', snare='....X..x....X..x', hat='x.x.x.x.x.x.x.x.',
          openhat='..............x.', bass='x.....x...x.....', chord='x...............')),
    ('smoky', 'oldschool', 'a lounge sample slowed down, warm and small', 86, 'Ebmaj7 | Ebmaj7 | Abmaj7 | Bb7',
     dict(swing=0.62, kick='x.......x.......', snare='....x.......x...', shaker='x.x.x.x.x.x.x.x.',
          bass='x.......x...x...', pad='x...............', lead='........x...x...', melody=[12, 14, 16, 14])),
    ('headnod', 'oldschool', 'what it says: the nod, nothing fancy', 90, 'Am | Am | F | F',
     dict(swing=0.6, kick='x.....x.x.......', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          bass='x.......x...x...', chord='x...............')),
    ('subway', 'oldschool', 'rattling hats, a tom roll into the two', 94, 'Cm7 | Cm7 | Fm7 | G7',
     dict(swing=0.58, kick='x.....x...x.....', snare='....X.......X...', hat='x.x.xxx.x.x.xxx.',
          tom='...x...........x', bass='x.....x.x.......', chord='x...............', walk=[0, 0, 5, 0, 7])),
    ('vinyl', 'oldschool', 'soft kick, brushed snare, a lazy swing', 86, 'Gmaj7 | Gmaj7 | Cmaj7 | Am7',
     dict(swing=0.63, kick='x.......x.x.....', snare='....x.......x...', hat='..x...x...x...x.',
          bass='x.......x.......', pad='x...............', lead='......x.........', melody=[16, 14, 12])),
    ('blockparty', 'oldschool', 'loud and happy: clap, a tom like a cowbell, big bass', 100, 'F | F | Bb | C',
     dict(swing=0.55, kick='x...x...x...x...', clap='....x.......x...', tom='..x...x...x...x.',
          hat='x.x.x.x.x.x.x.x.', bass='x.x.x.x.x.x.x.x.', chord='x.......x.......', walk=[0, 0, 12, 0, 7, 0, 12, 7])),
    ('rainy', 'oldschool', 'minor, slow, a lead that keeps asking', 84, 'Am7 | Fmaj7 | Dm7 | E7',
     dict(swing=0.6, kick='x.....x.........', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          bass='x.......x.......', pad='x...............', lead='....x.....x.....', melody=[15, 12, 10, 12])),
    ('grit', 'oldschool', 'accents everywhere, tense, a little ugly', 92, 'Dm | Dm | Dm | C',
     dict(swing=0.58, kick='X.....X.x.......', snare='....X.......X...', hat='X.x.X.x.X.x.X.x.',
          bass='x.....x.x.....x.', chord='x...............', walk=[0, 0, -2, 0])),

    # ----------------------------------------------------------- west coast
    # G-funk. Slower and lazier than boom bap: 88-96 on the clock, the hat
    # swung hard, a long sub under the kick, a funk stab, and the whine on
    # top sliding into every note. Written to the FEEL of the era, with its
    # own melodies and chords; nothing here is anybody's tune.
    ('lowrider', 'westcoast', 'the slow bounce: sub, stab, whine on the two', 92, 'Gm7 | Gm7 | Cm7 | D7',
     dict(swing=0.62, kick='x.....x...x.....', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', bass='x.....x.x.......', chord='x.......x.......',
          whine='....x.......x...', melody=[19, 17, 15, 12], walk=[0, 0, 7, 0])),
    ('chronic', 'westcoast', 'heavy and smoked: minor, the whine holds long', 90, 'Fm | Fm | Db | Eb',
     dict(swing=0.6, kick='x.....x.x.......', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', bass='x...x...x...x...', pad='x...............',
          whine='x.......x.......', melody=[24, 22, 19, 17])),
    ('sunset', 'westcoast', 'major, warm, a hook that goes up', 94, 'Ab | Ab | Db | Eb',
     dict(swing=0.6, kick='x.....x.x.......', clap='....x.......x...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', bass='x.x...x.x.x...x.', chord='x.......x.......',
          whine='..x...x...x.....', melody=[12, 16, 19, 24, 19, 16])),
    ('cruise', 'westcoast', 'windows down, half-time, nothing hurried', 88, 'Dm7 | Dm7 | Gm7 | Am7',
     dict(swing=0.63, kick='x.........x.....', snare='........X.......', hat='x.x.x.x.x.x.x.x.',
          sub='x...............', bass='x.......x...x...', pad='x...............',
          whine='......x.........', melody=[19, 15, 17, 12])),
    ('gfunk', 'westcoast', 'the classic shape: funk stab on every bar, whine call and answer', 93, 'Cm | Cm | Fm | G7',
     dict(swing=0.6, kick='x.....x...x.x...', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          openhat='..............x.', sub='x.......x.......', bass='x.....x.x.....x.', chord='x...x...........',
          whine='....x.....x.....', melody=[24, 19, 22, 17], walk=[0, 0, 3, 0, 5])),
    ('longbeach', 'westcoast', 'loose, a bass that talks, the hat swung hardest', 91, 'Em7 | Em7 | Am7 | B7',
     dict(swing=0.64, kick='x.....x.x.......', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', bass='x.x.x.x.x.x.x.x.', chord='x...............',
          whine='........x.......', melody=[19, 17, 15], walk=[0, 0, 3, 5, 7, 5, 3, -2])),
    ('sixfour', 'westcoast', 'bouncing: kick on every beat, clap, big sub', 96, 'Bb | Bb | Eb | F',
     dict(swing=0.58, kick='x...x...x...x...', clap='....x.......x...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', bass='x.x...x.x.x...x.', chord='x.......x.......',
          whine='..x.......x.....', melody=[12, 14, 16, 19])),
    ('midnight', 'westcoast', 'dark and slow, a pad under the whine', 86, 'Am | Am | F | E7',
     dict(swing=0.62, kick='x.......x.x.....', snare='....X.......X...', hat='..x...x...x...x.',
          sub='x.......x.......', bass='x.......x.......', pad='x...............',
          whine='x...............', melody=[24, 22, 20, 19])),
    ('regulate', 'westcoast', 'smooth, major seventh, the whine sings', 92, 'Fmaj7 | Fmaj7 | Bbmaj7 | C7',
     dict(swing=0.6, kick='x.....x...x.....', snare='....x.......x...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', bass='x.....x.x.......', pad='x...............', chord='x.......x.......',
          whine='....x...x.......', melody=[16, 19, 21, 19, 16, 12])),
    ('backyard', 'westcoast', 'a party in the day: clap, shaker, bright stab', 95, 'G | G | C | D',
     dict(swing=0.58, kick='x.....x.x.......', clap='....x.......x...', shaker='..x...x...x...x.',
          hat='x.x.x.x.x.x.x.x.', sub='x.......x.......', bass='x.x...x.x.x...x.', chord='x.......x.......',
          whine='..x...x.........', melody=[12, 16, 19, 16])),
    ('siren', 'westcoast', 'tense: the whine a warning, the sub a threat', 90, 'Dm | Dm | Dm | Bb',
     dict(swing=0.6, kick='x.....x.x.......', snare='....X.......X...', hat='X.x.X.x.X.x.X.x.',
          sub='x.......x.......', bass='x.....x.x.......', pad='x...............',
          whine='x.......x.......', melody=[24, 23, 24, 22])),
    ('parlour', 'westcoast', 'a piano stab and a lazy sub, small room', 89, 'Ebm7 | Ebm7 | Abm7 | Bb7',
     dict(swing=0.63, kick='x.......x.x.....', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', lead='x...x...x...x...', chord='x...............',
          whine='............x...', melody=[15, 12, 10, 12])),
    ('freeway', 'westcoast', 'moving: eighths on the bass, hats rolling', 96, 'Am7 | Am7 | Dm7 | E7',
     dict(swing=0.57, kick='x.....x...x.....', snare='....X.......X...', hat='xxx.xxx.xxx.xxx.',
          sub='x.......x.......', bass='x.x.x.x.x.x.x.x.', chord='x...............',
          whine='......x.......x.', melody=[19, 17, 15, 17], walk=[0, 0, 7, 0, 5, 0, 3, 0])),
    ('hazy', 'westcoast', 'slow and thick, pad and sub, the whine far off', 84, 'Cm7 | Cm7 | Abmaj7 | Bb',
     dict(swing=0.62, kick='x.........x.....', snare='........X.......', shaker='x.x.x.x.x.x.x.x.',
          sub='x...............', bass='x.........x.....', pad='x...............',
          whine='....x...........', melody=[24, 19, 22])),
    ('clinic', 'westcoast', 'clean and clicky: tight kick, rim snare, dry', 94, 'Gm | Gm | Eb | F',
     dict(swing=0.58, kick='x..x..x.x.......', snare='....x.......x...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', bass='x.....x.x...x...', chord='x.......x.......',
          whine='..x.....x.......', melody=[19, 15, 17, 12])),
    ('anthem', 'westcoast', 'big: everything in, the whine on the one', 92, 'Bbm | Bbm | Gb | Ab',
     dict(swing=0.6, kick='x.....x.x.......', snare='....X.......X...', clap='....x.......x...',
          hat='x.x.x.x.x.x.x.x.', openhat='..............x.', sub='x.......x.......', bass='x.....x.x.....x.',
          chord='x.......x.......', pad='x...............', whine='x.......x.......', melody=[24, 22, 19, 22])),
    ('porch', 'westcoast', 'quiet evening: sub, brushed hat, the whine humming', 87, 'Dmaj7 | Dmaj7 | Gmaj7 | A7',
     dict(swing=0.63, kick='x.......x.......', snare='....x.......x...', hat='..x...x...x...x.',
          sub='x.......x.......', bass='x.......x.......', pad='x...............',
          whine='........x.......', melody=[16, 14, 12, 14])),
    ('rollin', 'westcoast', 'a shuffle: kick on the and, sub long', 90, 'Em | Em | C | D',
     dict(swing=0.62, kick='x.....x...x...x.', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.',
          sub='x.......x.......', bass='x.....x.x.....x.', chord='x...............',
          whine='....x.......x...', melody=[19, 17, 19, 22])),
    ('heat', 'westcoast', 'hot afternoon: sparse, a sub and a whine and not much else', 88, 'F#m | F#m | D | E',
     dict(swing=0.62, kick='x.....x.x.......', snare='....X.......X...',
          sub='x.......x.......', whine='..x.......x.....', melody=[24, 19, 17, 19])),
    ('lastcall', 'westcoast', 'the slow one to end on: half-time, a long whine, the pad', 84, 'Am7 | Fmaj7 | Dm7 | E7',
     dict(swing=0.63, kick='x.........x.....', snare='........X.......', hat='..x...x...x...x.',
          sub='x...............', bass='x.........x.....', pad='x...............',
          whine='x...............', melody=[24, 22, 19, 17, 15, 12])),
]



def preset(name):
    """A preset by name, as a tune. Raises KeyError if there is no such one."""
    for n, _fam, _why, tempo, chords, rows in PRESETS:
        if n == name:
            rows = dict(rows)
            extra = {k: rows.pop(k) for k in ('swing', 'walk', 'melody') if k in rows}
            return tune(n, tempo, [chord_of(c) for c in chords.split('|')],
                        chordtext=chords, **extra, **rows)
    raise KeyError(name)


def preset_list():
    """Every preset, for the editor: name, family, what it is for, tempo,
    chords and its arrangement. The family is only there so fifty-odd chips
    can be grouped into something a person can actually scan."""
    return [{'name': n, 'family': f, 'why': w, 'tempo': t, 'chords': c,
             'rows': dict(r)}
            for n, f, w, t, c, r in PRESETS]


# ------------------------------------------------------------- the sounds
def _rng(*parts):
    """Deterministic randomness. Python randomises string hashing per process,
    so crc32 is what keeps two renders of the same video identical."""
    return np.random.default_rng(zlib.crc32('|'.join(map(str, parts)).encode()))


def _fade(x, a=0.002, r=0.02, sr=22050):
    """Top and tail every one-shot. A sample that starts or stops on a nonzero
    value is a click, and a bed full of clicks is worse than no bed."""
    n = len(x)
    ai, ri = min(int(a * sr), n // 2), min(int(r * sr), n // 2)
    if ai > 0:
        x[:ai] *= np.linspace(0, 1, ai)
    if ri > 0:
        x[-ri:] *= np.linspace(1, 0, ri)
    return x


def _band(x, sr, lo=None, hi=None):
    """Brick-wall filter in the frequency domain. Fine here because it only
    ever touches one-shots a few thousand samples long."""
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1.0 / sr)
    if lo:
        f[fr < lo] = 0
    if hi:
        f[fr > hi] = 0
    return np.fft.irfft(f, len(x)).astype(np.float32)


def _decay(n, t, sr):
    return np.exp(-np.arange(n) / (t * sr)).astype(np.float32)


def kit(sr, folder=None):
    """The six sounds, as float arrays.

    Anything present in `folder` wins; the rest are synthesised, so the app
    works with an empty folder and sounds better with a full one.
    """
    out = {}
    for name in PARTS:
        p = os.path.join(folder or '', name + '.wav')
        if folder and os.path.exists(p):
            try:
                out[name] = _load(p, sr)
                continue
            except Exception:
                pass
        out[name] = _make(name, sr)
    return out


def _load(path, sr):
    w = wave.open(path, 'rb')
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    ch, fr = w.getnchannels(), w.getframerate()
    w.close()
    a /= 32768.0
    if ch == 2:
        a = a.reshape(-1, 2).mean(1)
    if fr != sr:                      # straight resample; these are one-shots
        a = np.interp(np.arange(0, len(a), fr / sr), np.arange(len(a)), a)
    peak = float(np.abs(a).max()) or 1.0
    return _fade(a.astype(np.float32) / peak, sr=sr)


def _make(name, sr):
    if name == 'kick':
        # a sine whose pitch drops from 150 Hz to 62 Hz in the first 30ms -
        # that drop IS the thump; a fixed-pitch sine just sounds like a hum.
        # It bottoms out at 62 and not lower on purpose: most of this gets
        # watched on a phone, where 40 Hz is inaudible but still eats the
        # headroom the limiter needs for the voice.
        n = int(0.26 * sr)
        i = np.arange(n)
        f = 62 + 88 * np.exp(-i / (0.028 * sr))
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * _decay(n, 0.075, sr)
        click = _rng('kick').standard_normal(int(0.004 * sr)).astype(np.float32)
        x[:len(click)] += click * 0.25
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x / peak * 0.95, r=0.05, sr=sr)

    if name in ('snare', 'hat', 'openhat'):
        spec = {'snare': (0.20, 0.085, 1400, 7000),
                'hat': (0.07, 0.022, 5500, 10500),
                'openhat': (0.30, 0.140, 5000, 10500)}[name]
        n = int(spec[0] * sr)
        x = _rng(name).standard_normal(n).astype(np.float32)
        x = _band(x, sr, spec[2], spec[3]) * _decay(n, spec[1], sr)
        if name == 'snare':           # a little body under the noise
            i = np.arange(n)
            x += np.sin(2 * np.pi * 187 * i / sr) * _decay(n, 0.055, sr) * 0.55
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x / peak * 0.9, sr=sr)

    if name == 'clap':
        # Three bursts a few milliseconds apart, then a tail. A clap is several
        # hands not quite together - one burst is a snare, not a clap.
        n = int(0.30 * sr)
        x = np.zeros(n, np.float32)
        r = _rng('clap')
        for k, at in enumerate((0.0, 0.011, 0.023)):
            i0 = int(at * sr)
            b = r.standard_normal(int(0.030 * sr)).astype(np.float32)
            b = _band(b, sr, 1100, 4200) * _decay(len(b), 0.010, sr)
            x[i0:i0 + len(b)] += b * (1.0 - 0.18 * k)
        tail = r.standard_normal(n).astype(np.float32)
        x += _band(tail, sr, 1000, 3400) * _decay(n, 0.085, sr) * 0.42
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x / peak * 0.9, sr=sr)

    if name == 'tom':
        # a drum, so a pitch that falls - but far less far than the kick, or it
        # is a kick
        n = int(0.34 * sr)
        i = np.arange(n)
        f = 132 + 74 * np.exp(-i / (0.055 * sr))
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * _decay(n, 0.13, sr)
        skin = _rng('tom').standard_normal(int(0.010 * sr)).astype(np.float32)
        x[:len(skin)] += skin * 0.30
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x.astype(np.float32) / peak * 0.9, r=0.05, sr=sr)

    if name == 'shaker':
        # brighter and shorter than a hat, and noticeably less metallic, so the
        # two can play together without turning into one blurred tick
        n = int(0.055 * sr)
        x = _rng('shaker').standard_normal(n).astype(np.float32)
        x = _band(x, sr, 6500, 11500) * _decay(n, 0.016, sr)
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x / peak * 0.8, sr=sr)

    if name == 'pad':
        # The thing that was missing. Long, soft, and slightly out of tune with
        # itself so it never sits perfectly still - a pad made of pure sines
        # sounds like a test tone.
        n = int(3.20 * sr)
        i = np.arange(n)
        x = np.zeros(n, np.float32)
        for k, semi in enumerate((0, 7, 12, 16, 19)):
            f = KEY_HZ / 2 * 2 ** (semi / 12)
            for det in (-2.2, 0.0, 2.6):
                x += np.sin(2 * np.pi * (f + det) * i / sr) * (0.26 - 0.04 * k)
        # a slow breath across the whole note
        x *= (0.82 + 0.18 * np.sin(2 * np.pi * 0.31 * i / sr)).astype(np.float32)
        env = np.minimum(1.0, np.arange(n) / (0.55 * sr)) * _decay(n, 1.9, sr)
        return _fade(_band(x * env, sr, None, 2600) * 0.42, a=0.06, r=0.45, sr=sr)

    if name == 'whine':
        # The G-funk lead: a thin, bright wave (a saw-ish sum of harmonics),
        # sliding up into the note over the first 60 ms, with a slow vibrato
        # that widens as it holds. Long, because the point of it is to sing
        # over the bar, not to be plucked.
        n = int(1.10 * sr)
        i = np.arange(n)
        t = i / sr
        glide = 2 ** (-2.0 / 12 * np.exp(-t / 0.06))          # from two semitones under
        vib = 1 + 0.012 * np.minimum(1.0, t / 0.35) * np.sin(2 * np.pi * 5.6 * t)
        f = KEY_HZ * 2 * glide * vib
        ph = 2 * np.pi * np.cumsum(f) / sr
        x = np.zeros(n, np.float32)
        for k, amp in enumerate((1.0, 0.5, 0.33, 0.25, 0.2, 0.16)):
            x += np.sin(ph * (k + 1)) * amp
        env = np.minimum(1.0, t / 0.02) * _decay(n, 0.55, sr)
        x = _band(x.astype(np.float32) * env, sr, None, 6000)
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x / peak * 0.6, a=0.004, r=0.15, sr=sr)

    if name == 'sub':
        # The bass under the bass: a near-sine an octave below the bass sample,
        # held for most of a beat, a touch of second harmonic so a phone can
        # hear where it is.
        n = int(0.70 * sr)
        i = np.arange(n)
        f = KEY_HZ / 4
        x = (np.sin(2 * np.pi * f * i / sr) + 0.22 * np.sin(4 * np.pi * f * i / sr)).astype(np.float32)
        env = np.minimum(1.0, i / (0.008 * sr)) * _decay(n, 0.32, sr)
        return _fade(_band(x * env, sr, None, 400) * 0.8, a=0.005, r=0.08, sr=sr)

    if name == 'lead':
        # A pluck: bright at the front, gone quickly, with a little body. It is
        # the only voice here meant to be HEARD as a tune rather than felt as a
        # texture, which is why it is the one with an attack.
        n = int(0.60 * sr)
        i = np.arange(n)
        x = (np.sin(2 * np.pi * KEY_HZ * i / sr)
             + 0.34 * np.sin(4 * np.pi * KEY_HZ * i / sr)
             + 0.16 * np.sin(6 * np.pi * KEY_HZ * i / sr))
        x = x.astype(np.float32) * _decay(n, 0.16, sr)
        click = _rng('lead').standard_normal(int(0.006 * sr)).astype(np.float32)
        x[:len(click)] += _band(click, sr, 2000, 7000) * 0.35
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x / peak * 0.72, a=0.002, r=0.10, sr=sr)

    if name == 'lute':
        # A plucked gut string. Brighter and shorter than the lead, with a
        # COURSE - two strings tuned very slightly apart, which is how a lute
        # was actually strung and the entire reason it shimmers rather than
        # sitting still like a synth pluck.
        n = int(0.72 * sr)
        i = np.arange(n)
        x = np.zeros(n, np.float32)
        for det in (-1.4, 1.4):
            f = KEY_HZ + det
            for k, amp in enumerate((1.0, 0.52, 0.30, 0.20, 0.12, 0.08)):
                x += (np.sin(2 * np.pi * f * (k + 1) * i / sr)
                      * amp * _decay(n, 0.30 / (1 + k * 0.55), sr))
        pluck = _rng('lute').standard_normal(int(0.005 * sr)).astype(np.float32)
        x[:len(pluck)] += _band(pluck, sr, 1500, 6500) * 0.40
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x / peak * 0.80, a=0.001, r=0.10, sr=sr)

    if name == 'drone':
        # A bagpipe or a hurdy-gurdy: root and fifth together, held, reedy.
        # Both notes are baked into the sample rather than voiced by the
        # sequencer, because a drone is one sound with a fifth inside it and
        # not two notes that happen to be playing.
        n = int(4.20 * sr)
        i = np.arange(n)
        x = np.zeros(n, np.float32)
        for semi, w in ((0, 1.0), (7, 0.62), (12, 0.30)):
            f = KEY_HZ / 2 * 2 ** (semi / 12)
            for k, amp in enumerate((1.0, 0.60, 0.42, 0.30, 0.22, 0.16, 0.12)):
                x += (np.sin(2 * np.pi * f * (k + 1) * i / sr)
                      * amp * w / (k + 1.4))
        # the wobble of a bag being squeezed. Without it this is a test tone.
        x *= (0.86 + 0.14 * np.sin(2 * np.pi * 4.7 * i / sr)
              + 0.05 * np.sin(2 * np.pi * 0.9 * i / sr)).astype(np.float32)
        env = np.minimum(1.0, np.arange(n) / (0.30 * sr)) * _decay(n, 3.4, sr)
        peak = float(np.abs(x * env).max()) or 1.0
        return _fade(_band(x * env, sr, None, 3200) / peak * 0.62,
                     a=0.05, r=0.50, sr=sr)

    if name == 'tabor':
        # A shallow one-headed drum with a snare across it. It sits between a
        # tom and a snare on purpose - that is exactly where the real thing
        # sits, and it is the only percussion this period had that anybody
        # marched to.
        n = int(0.22 * sr)
        i = np.arange(n)
        f = 172 + 90 * np.exp(-i / (0.020 * sr))
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * _decay(n, 0.055, sr)
        rattle = _rng('tabor').standard_normal(n).astype(np.float32)
        x += _band(rattle, sr, 900, 5200) * _decay(n, 0.035, sr) * 0.62
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x.astype(np.float32) / peak * 0.9, r=0.04, sr=sr)

    if name == 'bell':
        # A church bell, and the thing that makes one is that its partials are
        # NOT a harmonic series. Whole-number multiples give you a organ pipe;
        # these ratios give you bronze.
        n = int(3.60 * sr)
        i = np.arange(n)
        x = np.zeros(n, np.float32)
        for ratio, amp, dec in ((0.50, 0.55, 3.0), (1.00, 1.00, 2.2),
                                (1.19, 0.42, 1.4), (1.50, 0.36, 1.0),
                                (2.00, 0.30, 0.8), (2.51, 0.20, 0.5),
                                (3.01, 0.14, 0.35)):
            x += (np.sin(2 * np.pi * KEY_HZ * ratio * i / sr)
                  * amp * _decay(n, dec, sr))
        strike = _rng('bell').standard_normal(int(0.008 * sr)).astype(np.float32)
        x[:len(strike)] += _band(strike, sr, 1800, 8000) * 0.30
        peak = float(np.abs(x).max()) or 1.0
        return _fade(x.astype(np.float32) / peak * 0.78, a=0.001, r=0.40,
                     sr=sr)

    if name == 'bass':
        # written at the key centre; the sequencer resamples it for other notes
        n = int(0.42 * sr)
        i = np.arange(n)
        x = (np.sin(2 * np.pi * KEY_HZ / 2 * i / sr)
             + 0.30 * np.sin(4 * np.pi * KEY_HZ / 2 * i / sr))
        x = x.astype(np.float32) * _decay(n, 0.16, sr)
        return _fade(_band(x, sr, None, 900) * 0.7, a=0.004, r=0.05, sr=sr)

    # chord: a soft swell, the only sound that holds
    n = int(1.30 * sr)
    i = np.arange(n)
    x = np.zeros(n, np.float32)
    for k, semi in enumerate((0, 7, 12, 16)):
        f = KEY_HZ * 2 ** (semi / 12)
        for det in (-3.0, 3.0):       # two slightly detuned voices per note
            x += np.sin(2 * np.pi * (f + det) * i / sr) * (0.30 - 0.06 * k)
    env = np.minimum(1.0, np.arange(n) / (0.09 * sr)) * _decay(n, 0.55, sr)
    return _fade(_band(x * env, sr, None, 5200) * 0.5, a=0.01, r=0.12, sr=sr)


# ---------------------------------------------------------- the sequencer
def _pitch(sample, semitones):
    """Resample to move a sound up or down. Free, and for short notes the
    length change it causes is not something anyone hears."""
    if abs(semitones) < 0.01:
        return sample
    r = 2 ** (semitones / 12.0)
    n = int(len(sample) / r)
    if n < 8:
        return sample
    return np.interp(np.arange(n) * r, np.arange(len(sample)),
                     sample).astype(np.float32)


BASE_RMS = {}


def _level(x, target):
    """Put a pitched note back at the level its sample had."""
    r = float(np.sqrt((x ** 2).mean()))
    return x if r < 1e-9 or not target else (x * (target / r)).astype(np.float32)


def _near(semi):
    """Fold a root into the nearest octave, so the chord never leaps.

    Playing bar two's root nine semitones up rather than three down is not
    only worse voice leading, it is louder and shorter - resampling a sample
    upward shortens it - and the bed ends up lurching bar to bar. Wrapping
    into a single octave fixes the music and the level at the same time.
    """
    while semi > 6:
        semi -= 12
    while semi < -6:
        semi += 12
    return semi


def chord_of(text):
    """'Am' -> (9 semitones from the sample's note, (0, 3, 7)). Raises
    ValueError on anything it cannot read, so the caller can blame a line."""
    t = (text or '').strip().replace('maj', 'maj').lower()
    if not t:
        raise ValueError('empty chord')
    root = t[:2] if len(t) > 1 and t[1] in '#b' else t[:1]
    if root not in NOTES:
        raise ValueError(f'{text!r} does not start with a note name')
    quality = t[len(root):]
    if quality not in CHORDS:
        raise ValueError(f'{text!r}: do not know the chord type {quality!r}')
    return (NOTES[root] - NOTES[SAMPLE_NOTE], CHORDS[quality])


def bars_of(t):
    """How many bars a tune's longest row spans."""
    longest = max((len(r) for r in t['rows'].values()), default=STEPS)
    return max(1, int(np.ceil(longest / STEPS)))


def build(n, sr, tune_or_pair, tense=None, folder=None, seed='groove',
          intro=True):
    """A bed of exactly `n` samples.

    `intro` holds the drums back for the opening bar, so a video does not begin
    on a downbeat. That is right for a render and wrong for an audition: press
    Play to hear a tune and the first thing you get is a bar of it with the
    drums missing, which reads as a broken tune rather than an introduction.
    So the editor asks for intro=False and the renderer does not.

    `tense` is the app's existing mood curve - one value per sample, 0 calm to
    1 tense. It is read once per BAR, not per sample. Crossfading two drum
    patterns the way the old sine bed crossfaded two chords turns the changeover
    into mush; switching on the bar line is what a musician would do anyway.
    A tune written in a script is one tune, so it plays throughout; the
    built-in is a pair, and follows the mood.
    """
    t = tune_or_pair
    pair = t if isinstance(t, dict) and CALM in t else {CALM: t, TENSE: t}
    hits = kit(sr, folder)
    # whatever pitch a note ends up at, it plays at the level its own sample
    # sits at - so the arrangement decides what is loud, not the transposition
    BASE_RMS.update({k: float(np.sqrt((hits[k] ** 2).mean()))
                     for k in ('bass', 'chord', 'pad', 'lead', 'whine', 'sub',
                               'lute', 'drone', 'bell')})

    spb = 60.0 / pair[CALM]['tempo'] * 4         # seconds per bar
    step = spb / STEPS
    out = np.zeros(n + sr * 2, np.float32)       # room for a tail to ring out
    bars = int(np.ceil(n / sr / spb))
    walk_i = {CALM: 0, TENSE: 0}
    mel_i = {CALM: 0, TENSE: 0}

    for bar in range(bars):
        at = bar * spb
        i0 = int(at * sr)
        mood = TENSE if (tense is not None and i0 < len(tense)
                         and tense[i0] > 0.5) else CALM
        tn = pair[mood]
        nbars = bars_of(tn)
        root, chord = tn['chords'][bar % len(tn['chords'])]
        opening = intro and bar == 0
        rng = _rng(seed, bar)

        for part in PARTS:
            row = tn['rows'].get(part)
            if not row:
                continue
            if opening and part in ('kick', 'snare', 'hat', 'openhat',
                                    'tabor'):
                continue
            # a row shorter than the phrase repeats inside it
            base = (bar % nbars) * STEPS
            for s in range(STEPS):
                hit = row[(base + s) % len(row)]
                if hit == REST:
                    continue
                sig = hits[part]
                if part == 'bass':
                    walk = tn['walk']
                    semi = _near(root) + walk[walk_i[mood] % len(walk)]
                    walk_i[mood] += 1
                    sig = _level(_pitch(sig, semi), BASE_RMS['bass'])
                elif part in ('chord', 'pad'):
                    layers = [_pitch(sig, _near(root) + c - chord[0])
                              for c in chord[:3]]
                    L = max(len(x) for x in layers)
                    mixed = np.zeros(L, np.float32)
                    for x in layers:
                        mixed[:len(x)] += x / len(layers)
                    sig = _level(mixed, BASE_RMS[part])
                elif part == 'drone':
                    # root only. The fifth is already inside the sample, and
                    # letting the chord voice it would give a drone a third -
                    # which is the one interval a drone must never have.
                    sig = _level(_pitch(sig, _near(root)), BASE_RMS['drone'])
                elif part == 'bell':
                    sig = _level(_pitch(sig, _near(root)), BASE_RMS['bell'])
                elif part == 'sub':
                    # the sub sits on the root, an octave under the bass
                    sig = _level(_pitch(sig, _near(root)), BASE_RMS['sub'])
                elif part in ('lead', 'lute', 'whine'):
                    # the tune. Which note comes next is the melody line, the
                    # same way the bass reads its walk - so a row of ticks in
                    # the grid becomes a phrase rather than one note repeated.
                    mel = tn.get('melody') or [12]
                    semi = _near(root) + mel[mel_i[mood] % len(mel)]
                    mel_i[mood] += 1
                    sig = _level(_pitch(sig, semi), BASE_RMS[part])
                # never twice at exactly the same level - a machine playing
                # every hit identically is the thing that sounds like a machine
                amp = GAIN[part] * float(rng.uniform(0.86, 1.0))
                if hit == ACCENT:
                    amp *= 1.30
                if part == 'hat' and s % 4 == 2:
                    amp *= 0.62                  # the offbeats sit back
                # swing pushes every second sixteenth late: a pair of steps
                # is one straight eighth, and the second of them lands at
                # `swing` of the way through it instead of halfway
                sw = tn.get('swing', 0.5)
                late = (sw - 0.5) * 2 * step if (s % 2 == 1) else 0.0
                j = int((at + s * step + late) * sr)
                if j >= len(out):
                    break
                L = min(len(sig), len(out) - j)
                out[j:j + L] += sig[:L] * amp

    # A ceiling, and it earns its place. Every part is mixed by adding, so the
    # busiest preset with a pad and a lead on top of it peaked at 1.13 - which
    # is not "loud", it is a square wave where the transients used to be. This
    # scales rather than clips, so the arrangement keeps its shape, and it only
    # does anything at all when something has actually gone over.
    peak = float(np.abs(out).max())
    if peak > 0.97:
        out *= 0.97 / peak
    return out[:n]
