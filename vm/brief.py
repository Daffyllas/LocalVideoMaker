"""The nineteen decisions that come before a word is written.

This is the input side of writing a video, and it does two jobs at once.

**It becomes a prompt.** No model runs in this app - that is the rule, and it
stays the rule. What this does instead is turn your answers into a single block
of text you paste into whatever AI you already have open, together with the
live vocabulary the parser really accepts. The AI writes; the app checks. That
split is deliberate: writing is the part a model is good at, and validating is
the part it is bad at.

**It becomes a set of targets.** Half of these answers are numbers, and numbers
can be checked. Say three minutes and the checker tells you when you are at
four. Say fast pacing and it holds you to a tighter band between visual
changes. Say strict on facts and it starts looking for the words people reach
for when they are overstating a case. The other half - tone, humour, narrator
personality - only a person can judge, and this file does not pretend
otherwise.

Nothing here calls out anywhere.
"""

import json
import os

FILE = 'brief.json'

# Each field: key, label, kind, options or range, default, why it matters.
# `kind` is 'text', 'pick' or 'scale'. Anything with a scale is 1-5.
FIELDS = [
    ('topic', 'Topic', 'text', None, '',
     'the core subject, in your own words'),
    ('kind', 'Video type', 'pick',
     ['explainer', 'what if', 'story', 'ranking', 'quiz', 'myth-busting'],
     'explainer', 'decides the shape of the story'),
    ('minutes', 'Target length', 'pick',
     ['0:45', '1:30', '3:00', '5:00', '8:00', '12:00'], '3:00',
     'the checker measures your script against this'),
    ('platform', 'Platform', 'pick',
     ['YouTube', 'Shorts / TikTok', 'both'], 'YouTube',
     'changes the pacing the checker expects'),
    ('audience', 'Audience', 'pick',
     ['anyone', 'curious beginner', 'already interested', 'expert'],
     'curious beginner', 'how much you can assume'),
    ('tone', 'Tone', 'text', None, 'curious, slightly dark',
     'the feel of the narration'),
    ('hook', 'Hook style', 'pick',
     ['a shocking fact', 'a question', 'a scene in progress',
      'a number', 'a contradiction'], 'a shocking fact',
     'how the first ten seconds work'),
    ('structure', 'Structure', 'pick',
     ['mystery, evidence, reveal', 'problem, attempts, solution',
      'claim, test, verdict', 'countdown', 'chronological',
      'question, wrong answer, right answer'],
     'mystery, evidence, reveal', 'how it progresses'),
    ('narrator', 'Narrator', 'text', None, 'intelligent, conversational',
     'kept the same across videos so the channel has a voice'),
    ('density', 'Information density', 'scale', None, 3,
     'how many ideas per minute before it overloads'),
    ('humour', 'Humour', 'scale', None, 1,
     'stops jokes arriving where you did not want them'),
    ('drama', 'Drama', 'scale', None, 3,
     'how much the language is allowed to lean'),
    ('depth', 'Technical depth', 'scale', None, 2,
     'how much terminology is allowed'),
    ('pace', 'Pacing', 'pick', ['calm', 'steady', 'fast'], 'fast',
     'sets the band the checker holds you to'),
    ('cast', 'People', 'text', None, 'narrator + sam',
     'who can speak. Every one of them needs a recorded voice'),
    ('visual', 'Visual density', 'pick', ['low', 'medium', 'high'], 'high',
     'how often something must change on screen'),
    ('certainty', 'Fact certainty', 'pick',
     ['strict', 'normal', 'relaxed'], 'strict',
     'strict means every claim is hedged to what the evidence supports'),
    ('ending', 'Ending', 'pick',
     ['a takeaway that lands', 'an open question', 'a warning',
      'a quiet image'], 'a takeaway that lands', 'what the last ten seconds do'),
    ('cta', 'Call to action', 'pick',
     ['none', 'subscribe', 'a question for the comments'],
     'a question for the comments', 'what the end card asks for'),
]

DEFAULTS = {k: d for k, _l, _t, _o, d, _w in FIELDS}
# Not one of the nineteen, because it is not a decision about the video - it is
# which of your finished scripts the prompt should carry as a worked example.
# Stored with them all the same, so the choice survives a restart.
DEFAULTS['example'] = ''


# What the numbers actually mean to the checker. This is the whole reason the
# brief is worth storing rather than just pasting: these become the thresholds
# a script is measured against, instead of one set of defaults for everybody.
# The band a picture may sit still for, in seconds: (start warning, call it
# broken). Tuned so that "fast + high" lands on the 3-6s band the retention
# research actually recommends - an earlier version multiplied down to 2.2s
# and produced thirty-four errors on a perfectly good script, which is how a
# checker teaches people to ignore it.
PACE_GAP = {'calm': (5.5, 9.5), 'steady': (4.5, 8.0), 'fast': (3.5, 7.0)}
VISUAL_GAP = {'low': 1.25, 'medium': 1.0, 'high': 0.85}     # nudges the above
DEPTH_TERMS = {1: 0, 2: 1, 3: 2, 4: 3, 5: 5}               # new terms per minute

# ------------------------------------------------------------------ craft
# Everything below was measured, not chosen. Three scripts for this channel
# went through the same ruler: two written by hand that work, and one a model
# wrote from the old version of this prompt. The differences were not subtle
# and they were not matters of taste.
#
#                        model    hand-written
#   lines that hedge      48%       3% / 8%
#   lines with a fact      2%      26% / 18%
#   title words in line 1   4        0 /  0
#   music changes           1        7 /  7
#   length vs target      +36%      on / on
#
# So these are the numbers the prompt now asks for and the checker now
# measures. They are floors and ceilings, not scores: none of them says a
# script is good, all of them say a script is not finished yet.

# What people write when they are not willing to claim anything. One or two is
# care; every line is a script with no assertions left in it.
HEDGES = ['would', 'could', 'might', 'may', 'probably', 'possibly', 'perhaps',
          'somewhat', 'relatively', 'fairly', 'quite', 'rather', 'seems',
          'appears', 'tends to', 'generally', 'typically', 'usually',
          'arguably', 'to some extent', 'more or less']
HEDGE_MAX = 0.18          # share of spoken lines allowed to contain one
FACT_MIN = 0.18           # share that must carry a number, name, place or date
MUSIC_EVERY = 55.0        # seconds before the soundtrack should change
CARD_EVERY = 45.0         # seconds before another card, chart or list
# Rhythm, and it took two attempts to measure honestly. Standard deviation of
# line length does NOT separate these scripts - 1.16 for the model against 1.31
# and 1.49 - because the format already pins every line between seven and
# fourteen words. What separates them is the SHORT line: the model wrote one
# line under nine words in forty-two, the hand-written scripts wrote four in
# thirty-five and five in thirty-eight. The punch line is the tell, not the
# spread.
SHORT_WORDS = 9           # a line this short is a beat of emphasis
SHORT_MIN = 0.08          # share of lines that should be one

# How the engine's own timing model turns a target length into something a
# writer can hold in their head. "3:00" is not an instruction anyone can
# follow, which is why both model-written scripts overshot by a third.
# "386 words in 32 lines" is the same fact, and it is followable.
SEC_PER_CHAR = 0.0539
SEC_PER_LINE = 1.24
CHARS_PER_WORD = 6.74      # measured across ~1000 words of this channel's own


def budget(b, avg_words=12.0):
    """(spoken words, lines) for the target length."""
    per_line = SEC_PER_CHAR * CHARS_PER_WORD * avg_words + SEC_PER_LINE
    lines = max(3, int(round(seconds(b) / per_line)))
    return int(round(lines * avg_words)), lines


def load(root='.'):
    """The saved brief, with anything missing filled in."""
    out = dict(DEFAULTS)
    try:
        with open(os.path.join(root, FILE), encoding='utf-8') as fh:
            got = json.load(fh)
        for k in out:
            if k in got:
                out[k] = got[k]
    except Exception:
        pass
    return out


def save(data, root='.'):
    keep = {k: data.get(k, DEFAULTS[k]) for k in DEFAULTS}
    with open(os.path.join(root, FILE), 'w', encoding='utf-8') as fh:
        json.dump(keep, fh, indent=2)
    return keep


def seconds(b):
    """The target length in seconds."""
    v = str(b.get('minutes') or '3:00')
    try:
        m, _, s = v.partition(':')
        return int(m) * 60 + int(s or 0)
    except Exception:
        return 180


def gap_band(b):
    """How long the picture may sit still, given the pacing and visual density.

    Returns (good_up_to, bad_beyond) in seconds.
    """
    lo, hi = PACE_GAP.get(b.get('pace'), PACE_GAP['steady'])
    m = VISUAL_GAP.get(b.get('visual'), 1.0)
    if str(b.get('platform', '')).lower().startswith('shorts'):
        m *= 0.75                   # a short holds nobody through a still frame
    return round(lo * m, 1), round(hi * m, 1)


def words_per_beat(b):
    """The band a spoken line should sit in, from the information density."""
    d = int(b.get('density') or 3)
    return {1: (5, 14), 2: (6, 16), 3: (7, 18), 4: (8, 20), 5: (9, 24)}.get(d, (7, 18))


# Words people reach for when they are stating more than they can support.
# Strict mode flags them; relaxed mode does not.
OVERSTATED = ['always', 'never', 'proves', 'proof that', 'definitely',
              'certainly', 'no doubt', 'everyone knows', 'science says',
              'the truth is', 'without exception', 'impossible', 'guaranteed',
              'undeniable', 'fact is']


def prompt(b, vocabulary_md, examples=''):
    """The whole brief as one block you can paste into any AI.

    Deliberately a compiler brief rather than a request: it says what to
    produce, what the hard limits are, and hands over the real vocabulary. The
    parser refuses anything it does not recognise, so the vocabulary is not a
    style guide - it is the language, and it is generated from the parser
    itself so it can never be out of date.
    """
    lo, hi = gap_band(b)
    wlo, whi = words_per_beat(b)
    secs = seconds(b)
    L = []
    A = L.append
    A("Write a script for my animated video engine. Read all of this first.")
    A("")
    A("THE VIDEO")
    A("  Topic            %s" % (b.get('topic') or '(not set)'))
    A("  Type             %s" % b.get('kind'))
    A("  Target length    %s  (about %d seconds of finished video)"
      % (b.get('minutes'), secs))
    A("  Platform         %s" % b.get('platform'))
    A("  Audience         %s" % b.get('audience'))
    A("  Tone             %s" % b.get('tone'))
    A("  Narrator         %s" % b.get('narrator'))
    A("  Open with        %s" % b.get('hook'))
    A("  Structure        %s" % b.get('structure'))
    A("  End with         %s" % b.get('ending'))
    A("  Call to action   %s" % b.get('cta'))
    A("  People           %s" % b.get('cast'))
    A("")
    A("DIALS  (1 is none, 5 is a lot)")
    A("  Information density  %s" % b.get('density'))
    A("  Humour               %s" % b.get('humour'))
    A("  Drama                %s" % b.get('drama'))
    _t = DEPTH_TERMS.get(int(b.get('depth') or 2), 1)
    A("  Technical depth      %s   - %s%s, %s"
      % (b.get('depth'),
         'no unfamiliar terms at all' if not _t else
         ('at most one unfamiliar term' if _t == 1 else
          'at most %d unfamiliar terms' % _t),
         '' if not _t else ' a minute',
         'explain each one the moment it appears' if _t else
         'say it in plain words instead'))
    A("")
    A("HOW LONG IT IS")
    _w, _l = budget(b)
    A("  Write about %d spoken words, in about %d lines." % (_w, _l))
    A("  That IS %s in this engine - the voice runs %.4f seconds per character"
      % (b.get('minutes'), SEC_PER_CHAR))
    A("  plus %.2f seconds per line. Count the words as you go. Aiming at"
      % SEC_PER_LINE)
    A("  \"%s\" instead of at a word count is how a script comes back a third"
      % b.get('minutes'))
    A("  too long, and cutting a finished script hurts more than writing a")
    A("  shorter one.")
    A("")
    A("HOW TO WRITE IT")
    A("  1. Work out the story FIRST - the promise, the open question, the")
    A("     acts, the payoff, the honest limitation. Do not think about")
    A("     commands until that is settled.")
    A("  2. Then write the narration. One job per line: establish, ask,")
    A("     explain, counter, reveal, pay off, or qualify. Never three at once.")
    A("  3. Then find the strongest sentence you have written. If it is in the")
    A("     last act, you have buried it. Do not move it - the hook is the")
    A("     QUESTION that sentence answers, and that sentence stays where it")
    A("     is as the payoff.")
    A("  4. Only then tag it with the commands below.")
    A("")
    A("THE FIRST TEN SECONDS")
    A("  - Say the threat. Withhold the reason. The opening makes a promise")
    A("    the viewer needs resolved; it never contains the resolution.")
    A("  - Do not repeat the title. They read it and clicked. Opening with the")
    A("    title reworded spends the best four seconds you have on a sentence")
    A("    the viewer already agreed to.")
    A("  - Do not open by reassuring. \"You would not really notice\" is a")
    A("    refund. If the honest answer is that little happens, frame that as")
    A("    the menace, not as the comfort.")
    A("  - Never open with: in this video, have you ever wondered, let's dive")
    A("    in, imagine a world, picture this, what would happen if.")
    A("  - Open on the biggest picture the subject has. If the premise is in")
    A("    the sky, the first shot is the sky, not a person in a living room.")
    A("")
    A("WHAT SEPARATES A GOOD SCRIPT FROM A LEGAL ONE")
    A("  Each of these is measured on the finished script, and each one is a")
    A("  real, counted difference between this channel's scripts that work and")
    A("  the ones that do not.")
    A("  - FACTS: at least one line in %d carries a number, a name, a place or"
      % max(2, int(round(1.0 / FACT_MIN))))
    A("    a date. Not \"scientists found\" but \"Claverie and Abergel, sixteen")
    A("    metres under a Siberian lake\". A script with no proper nouns in it")
    A("    is a script about nothing in particular.")
    A("  - HEDGES: fewer than one line in %d contains would, could, might, may,"
      % max(2, int(round(1.0 / HEDGE_MAX))))
    A("    probably, generally, typically, seems, appears. Hedge the claims")
    A("    that need it and state the rest. A script that hedges every line")
    A("    has made no claims at all.")
    A("  - RHYTHM: at least one line in %d is under %d words. A short line"
      % (max(2, int(round(1.0 / SHORT_MIN))), SHORT_WORDS))
    A("    after a long one is the cheapest emphasis there is, and it is the")
    A("    single thing that most separates a script that reads aloud well")
    A("    from one that reads as a monotone. \"It found something to eat")
    A("    within hours.\" Seven words, and it lands.")
    A("  - MUSIC: change [music] at least every %d seconds. It is free, the"
      % int(MUSIC_EVERY))
    A("    viewer feels the act change before they can name it, and a single")
    A("    track under a whole video is the sound of nothing happening.")
    A("  - CARDS: a [title], [list], [chart] or [note] roughly every %d"
      % int(CARD_EVERY))
    A("    seconds. They are the frames people screenshot.")
    A("  - HONESTY: somewhere in the last third, say plainly what is not")
    A("    known, and who disputes it. It costs one line and it is the")
    A("    difference between a channel people trust and one they do not.")
    A("")
    A("HARD LIMITS  (the app rejects or the video suffers)")
    A("  - %d to %d words per spoken line. Never past 26." % (wlo, whi))
    A("  - one sentence per line. Two sentences is two lines.")
    A("  - something must change on screen at least every %.1fs, and never" % lo)
    A("    less often than every %.1fs." % hi)
    A("  - never two lines running in the same place at the same shot size.")
    A("  - one big effect (explosion, lightning, shake, fire, blood) per")
    A("    twenty seconds at most. They stop meaning anything otherwise.")
    A("  - a card and the line next to it must not say the same words.")
    A("  - write numbers as digits; the engine says them properly.")
    A("  - every speaking name needs a VOICE line, every visible one a CAST line.")
    A("  - TITLE and COVER must describe the same video.")
    A("  - finish with an [end] card.")
    if str(b.get('certainty')) == 'strict':
        A("  - FACTS: say what the evidence supports and no more. Name the")
        A("    study or the source in the narration where it matters. Avoid")
        A("    always, never, proves, definitely, science says. If something")
        A("    is disputed or speculative, the script must say so out loud.")
    A("")
    A("USE ONLY THESE COMMANDS. The parser refuses anything else rather than")
    A("guessing, so an invented scene name or mood will stop the render.")
    A("")
    A(vocabulary_md)
    if examples:
        A("")
        A("A FINISHED SCRIPT OF MINE THAT WORKS. Copy its SHAPE and nothing")
        A("else - how the hook withholds, how often the music and the cards")
        A("turn over, how a fact is named rather than gestured at, how the")
        A("honest limitation is said out loud near the end, and how the line")
        A("lengths move around. Do not reuse its subject, its facts or its")
        A("phrasing:")
        A("")
        A(examples)
    A("")
    A("Return the finished script and nothing else. No explanation, no")
    A("markdown fences, no commentary.")
    return "\n".join(L)
