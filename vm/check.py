"""Everything about a script you can know before you render it.

There is no model in this file and no network call. Every check is arithmetic
over what the parser already produced, which means it runs in a few
milliseconds, works offline, and costs nothing per script - the same rule the
rest of this app lives by.

The point is the twenty-five minutes. Cloning a voice runs about seven times
slower than real time, so finding out that the first minute has a ten-second
dead patch AFTER the render is finding out too late. Everything here is aimed
at telling you before.

What it can measure honestly:

    runtime      from characters, calibrated against your own past renders
    dead air     where the picture will sit still for too long
    line length  which lines the voice will struggle with
    speech       what the voice will say that is not what you wrote
    repetition   the same room, the same framing, three times running
    budget       whether the big effects still feel big
    wiring       missing voices, missing cast, title and cover disagreeing

    craft        hedging, facts, rhythm, music, cards, the first ten seconds

That last group needs a word of defence, because it was deliberately absent
here for a long time. "Is the ending stronger than the middle" is not a
number and never will be. But the differences between the scripts of this
channel that work and the one a model wrote turned out to be countable, and
large: 48% of the model's lines hedged against 3%, 2% carried a hard fact
against 26%, it repeated four words of its own title in its opening line, and
it never changed the music once in four minutes.

So these are counts, not scores. None of them says a script is good. Each of
them says a script is not finished yet, which is a much weaker claim and a
useful one.
"""

import json
import os
import re
import statistics

try:
    import speak
except Exception:                       # pragma: no cover
    speak = None
try:
    import brief as _brief
except Exception:                       # pragma: no cover
    _brief = None
try:
    # Only for the two counts the performance report quotes back at you. Read
    # from the parser rather than typed here, so the numbers in the advice
    # cannot drift away from the numbers in the engine.
    import screenplay as _sp
except Exception:                       # pragma: no cover
    _sp = None

# Seconds of speech per character, measured on a real 4:13 render of this
# engine: 39 spoken beats, 0.0695 s/char, whole-video estimate within 0.1% and
# each beat within 0.72s on average. Recalibrated from your own renders as soon
# as there is one to read - see calibrate().
# Two numbers, not one: a rate per character AND a fixed cost per line. The
# fixed part is real - the mixer puts every clip a fraction of a second in and
# leaves a tail after it - and ignoring it overestimated a 4:13 video by 8%.
# With both, the same video predicts to within 2%.
SEC_PER_CHAR = 0.0539
SEC_PER_LINE = 1.24
CAL_FILE = 'voice_timing.json'

# The working band. Under four seconds and the cutting is frantic; over six and
# people start leaving. Both numbers come from retention research rather than
# taste, which is why they are here and the writing rules are not.
GAP_GOOD = 6.5
GAP_BAD = 9.0

# A line the voice can say in one breath. The lower bound matters more than it
# looks: a clip under about 0.7s produces no gated block in loudness analysis,
# which is what made short fragments come out 10-20 dB quiet before it was
# fixed. Ten characters is comfortably clear of that.
LINE_MIN_WORDS = 4
LINE_LONG_WORDS = 20
LINE_MAX_WORDS = 26

# Effects are punctuation. One every twenty seconds still lands; one every five
# is wallpaper and none of them mean anything.
BIG_FX = {'explosion', 'lightning', 'shake', 'fire', 'blood'}
FX_EVERY = 20.0


def calibrate(root='.'):
    """Seconds per character, learned from your own renders if possible.

    A voice is a voice: yours reads at a rate that is not mine and not the
    default. Every finished render leaves a durations.json behind, so after the
    first one this stops being an estimate from a table and starts being an
    estimate from you.
    """
    p = os.path.join(root, CAL_FILE)
    try:
        with open(p) as fh:
            d = json.load(fh)
        a, b = float(d.get('sec_per_char') or 0), float(d.get('sec_per_line') or 0)
        if 0.01 < a < 0.30 and -1.0 < b < 6.0:
            return a, b
    except Exception:
        pass
    return SEC_PER_CHAR, SEC_PER_LINE


def learn(beats, durs, root='.'):
    """Write the calibration back after a render. Cheap, and it compounds."""
    try:
        pairs = [(len(b['line']), float(durs[str(b['id'])]))
                 for b in beats if b.get('line') and str(b['id']) in durs]
        pairs = [(c, d) for c, d in pairs if d > 0.3 and c > 3]
        if len(pairs) < 8:
            return None
        # least squares through (characters, seconds). Two unknowns, one pass.
        n = len(pairs)
        sx = sum(c for c, _d in pairs)
        sy = sum(d for _c, d in pairs)
        sxx = sum(c * c for c, _d in pairs)
        sxy = sum(c * d for c, d in pairs)
        den = n * sxx - sx * sx
        if abs(den) < 1e-6:
            return None
        a = (n * sxy - sx * sy) / den
        b = (sy - a * sx) / n
        if not (0.01 < a < 0.30 and -1.0 < b < 6.0):
            return None
        with open(os.path.join(root, CAL_FILE), 'w') as fh:
            json.dump({'sec_per_char': round(a, 5),
                       'sec_per_line': round(b, 4),
                       'from_beats': n}, fh)
        return a, b
    except Exception:
        return None


def _dur(b, cal):
    """How long this beat will be on screen, before anything is rendered."""
    if b.get('dur'):
        return float(b['dur'])
    line = b.get('line')
    if line:
        a, c = cal
        return max(0.6, len(line) * a + c)
    return 1.2


def _mmss(x):
    return '%d:%02d' % (int(x) // 60, int(x) % 60)


MOOD_COUNT = len(_sp.EXPRS) if _sp else 38
POSE_COUNT = len(_sp.POSES) if _sp else 83


def performance(beats):
    """Is anybody ACTING in this, or is it eighteen lines of one face?

    The other half of dead air, and the half nothing measured until now.

    `HOLDING THE VIEWER` counts what changes on SCREEN - the room, the
    framing, the camera. It has no opinion about the person in the middle of
    it, so a script can pass it with flying colours while its character wears
    one face for three minutes.

    That is the thing that reads as machine-written. Measured on a real
    generated script: eighteen spoken lines, and the mood on every single one
    of them was `neutral` - out of the thirty-eight the engine can draw. The
    words were fine. Nobody was acting them.

    Worse, `neutral` written out loud is not neutral: it OVERRIDES the
    parser's own guess from the words. A line with no mood on it at all would
    have pulled a face by itself.

    Returns the same (level, where, what) findings as report(), so the
    renderer can print these at the end of a render too.
    """
    out = []
    add = out.append
    acting = [b for b in (beats or []) if b.get('chars')]
    if not acting:
        return out

    moods, poses, held, gazes = {}, {}, set(), set()
    moves = 0
    shots = {}
    run_mood, run_len, worst_run, worst_at = None, 0, 0, None
    for b in acting:
        for c in b['chars']:
            moods[c[3]] = moods.get(c[3], 0) + 1
            poses[c[2]] = poses.get(c[2], 0) + 1
        held.update((b.get('holds') or {}).values())
        gazes.update((b.get('gazes') or {}).values())
        if b.get('move'):
            moves += 1
        sh = b.get('shot') or 'wide'
        shots[sh] = shots.get(sh, 0) + 1
        m = b['chars'][0][3]
        if m == run_mood:
            run_len += 1
        else:
            run_mood, run_len = m, 1
        if run_len > worst_run:
            worst_run, worst_at = run_len, b.get('_line', '?')

    n = len(acting)
    top_mood, top_n = max(moods.items(), key=lambda kv: kv[1])
    add(('note', '', '%d moods, %d poses across %d shots with somebody in '
                     'them' % (len(moods), len(poses), n)))

    # one face for the whole video
    if n >= 6 and len(moods) == 1:
        add(('stop', 'line %s' % worst_at,
             'every one of the %d lines is (%s). The engine draws %d faces. '
             'One face for a whole video is the single loudest tell that '
             'nobody directed it' % (n, top_mood, MOOD_COUNT)))
    elif n >= 8 and top_n / float(n) > 0.7:
        add(('look', '', '%d%% of the shots are (%s). Two or three moods '
                         'carry a whole video; one does not'
             % (round(100.0 * top_n / n), top_mood)))
    if 'neutral' in moods and moods['neutral'] >= max(4, n * 0.4):
        add(('look', '', "(neutral) on %d lines. It is not a blank - it "
                         "OVERRIDES the mood the parser would have guessed "
                         "from the words. Leaving it off does more than "
                         "writing it" % moods['neutral']))
    # the same face several lines running
    if worst_run >= 5 and len(moods) > 1:
        add(('look', 'line %s' % worst_at,
             '%d lines running on the same face. A reaction that never '
             'changes stops being a reaction' % worst_run))

    # standing still
    if n >= 6 and len(poses) <= 2:
        add(('look', '', 'only %d pose%s in the whole video. There are %d of '
                         'them and they are what a silent beat is made of'
             % (len(poses), '' if len(poses) == 1 else 's', POSE_COUNT)))
    # the camera
    if n >= 8 and moves == 0:
        add(('look', '', 'not one [move] in %d shots. A move is the cheapest '
                         'thing in the format and the only one that fixes '
                         'dead air without rewriting a line' % n))
    if n >= 8 and len(shots) == 1:
        add(('look', '', 'every shot is [shot] %s. Cutting between wide, mid '
                         'and close is most of what editing IS'
             % list(shots)[0]))
    return out


def report(beats, meta, root='.'):
    """Everything worth knowing, as a list of findings.

    Each finding is (level, where, what). Level is 'stop', 'look' or 'note':
    stop means the render will fail or the video is wrong, look means it will
    work and be worse for it, note is information.
    """
    k = calibrate(root)          # (per character, per line)
    # Your brief, if you have written one, decides what "too long" and "too
    # slow" mean. Without one these fall back to the general defaults - which
    # are fine, they are just not yours.
    bf = _brief.load(root) if _brief else None
    gap_good, gap_bad = _brief.gap_band(bf) if bf else (GAP_GOOD, GAP_BAD)
    w_lo, w_hi = _brief.words_per_beat(bf) if bf else (LINE_MIN_WORDS,
                                                       LINE_LONG_WORDS)
    out = []
    add = out.append

    # ---- timing ------------------------------------------------------
    t = 0.0
    at = []
    for b in beats:
        at.append(t)
        t += _dur(b, k)
    spoken_words = sum(len(b['line'].split()) for b in beats if b.get('line'))
    add(('note', '', 'about %s long, %d beats, %d spoken words'
         % (_mmss(t), len(beats), spoken_words)))
    if bf and bf.get('topic'):
        want = _brief.seconds(bf)
        off = (t - want) / float(want or 1)
        if abs(off) > 0.15:
            add(('look' if abs(off) < 0.35 else 'stop', '',
                 'you asked for %s and this is %s - %+d%%. %s'
                 % (bf.get('minutes'), _mmss(t), round(off * 100),
                    'Cut a section, not a word here and there.' if off > 0
                    else 'There is room for another act.')))
        else:
            add(('note', '', 'within %d%% of the %s you asked for'
                 % (round(abs(off) * 100), bf.get('minutes'))))
    if t < 60:
        add(('look', '', 'under a minute. Short videos are held to a higher '
                         'retention bar than long ones'))
    elif t > 720:
        add(('look', '', 'over twelve minutes. Retention falls with length; '
                         'be sure every one of those minutes is earning it'))

    # ---- dead air ----------------------------------------------------
    marks, prev = [], None
    for i, b in enumerate(beats):
        moved = (prev is None
                 or b.get('bg') != prev.get('bg')
                 or b.get('shot') != prev.get('shot')
                 or b.get('crowd') != prev.get('crowd')
                 or any(b.get(x) for x in
                        ('chart', 'icon', 'fx', 'trans', 'mark', 'move',
                         'title', 'list', 'note', 'endcard', 'diagram')))
        if moved:
            marks.append(at[i])
        prev = b
    gaps = [(marks[i], marks[i + 1] - marks[i]) for i in range(len(marks) - 1)]
    if marks:
        gaps.append((marks[-1], t - marks[-1]))
    gaps = [g for g in gaps if g[1] > 0]
    if gaps:
        med = statistics.median(g[1] for g in gaps)
        add(('note', '', 'something changes on screen every %.1fs on average '
                         '(you asked for under %.1fs)' % (med, gap_good)))
        for start, g in sorted(gaps, key=lambda g: -g[1]):
            if g < gap_good:
                break
            lvl = 'look' if g < gap_bad else 'stop'
            why = ' - and it is inside the first minute, where most of an ' \
                  'audience leaves' if start < 60 else ''
            add((lvl, _mmss(start),
                 'nothing changes for %.1fs%s. A [move] push or pan fixes it '
                 'without touching a word' % (g, why)))

    # ---- the performance ---------------------------------------------
    # Lives in performance() below so the renderer can print the same
    # findings at the end of a render without importing the whole report.
    out.extend(performance(beats))

    # ---- the lines themselves ----------------------------------------
    seen_open = {}
    for i, b in enumerate(beats):
        line = b.get('line')
        if not line:
            continue
        where = 'line %s' % b.get('_line', '?')
        words = line.split()
        n = len(words)
        if n > LINE_MAX_WORDS:
            add(('stop', where, '%d words. Over about %d the voice loses the '
                                'shape of the sentence: "%s..."'
                 % (n, LINE_MAX_WORDS, ' '.join(words[:7]))))
        elif n > w_hi:
            add(('look', where, '%d words. You asked for %d-%d - splitting it '
                                'gives the picture another moment to change'
                 % (n, w_lo, w_hi)))
        elif n < LINE_MIN_WORDS and len(line) < 14:
            add(('look', where, 'only %d words. Very short clips are the ones '
                                'that come out quiet' % n))
        if line.count('.') + line.count('?') + line.count('!') > 1 and n > 12:
            add(('note', where, 'two sentences in one beat. One idea per beat '
                                'gives the engine two pictures instead of one'))
        # the same opening three times running is a rhythm the ear notices
        head = ' '.join(w.lower().strip('.,') for w in words[:2])
        if head:
            prevs = seen_open.get(head, [])
            prevs.append(where)
            seen_open[head] = prevs

    for head, wheres in seen_open.items():
        if len(wheres) >= 3:
            add(('look', wheres[0], '%d lines start "%s..." - vary the opening'
                 % (len(wheres), head)))

    # ---- what the voice will actually say -----------------------------
    if speak is not None:
        for b in beats:
            line = b.get('line')
            if not line:
                continue
            for bit, why in speak.risks(line):
                said = speak.spoken(bit)
                fixed = said.lower() != bit.lower()
                add(('note' if fixed else 'look', 'line %s' % b.get('_line', '?'),
                     '%r: %s%s' % (bit, why,
                                   ' - it will be said "%s"' % said if fixed
                                   else '. Nothing can fix that but rewording')))

    # ---- repetition ---------------------------------------------------
    runs, cur = [], None
    for i, b in enumerate(beats):
        key = (b.get('bg'), b.get('shot'))
        if cur and cur[0] == key:
            cur[2] = i
        else:
            cur = [key, i, i]
            runs.append(cur)
    for key, i0, i1 in runs:
        span = (at[i1] + _dur(beats[i1], k)) - at[i0]
        if i1 - i0 >= 2 and span > 8 and key[0] not in (None, 'card', 'black'):
            add(('look', _mmss(at[i0]),
                 '%d beats in a row in the same place at the same distance '
                 '(%.0fs). Change the shot, or move the camera'
                 % (i1 - i0 + 1, span)))

    # ---- effect budget -------------------------------------------------
    bigs = [at[i] for i, b in enumerate(beats) if b.get('fx') in BIG_FX]
    for a, b2 in zip(bigs, bigs[1:]):
        if b2 - a < FX_EVERY:
            add(('look', _mmss(b2),
                 'a second big effect only %.0fs after the last one. They stop '
                 'meaning anything if they are not rare' % (b2 - a)))
    if t > 60 and len(bigs) > max(2, t / 45):
        add(('look', '', '%d big effects in %s. When every reveal has an '
                         'explosion, none of them is a reveal'
             % (len(bigs), _mmss(t))))

    # ---- narration repeating the card ---------------------------------
    for i, b in enumerate(beats):
        card = b.get('title') or b.get('list') or ([b['note']] if b.get('note') else None)
        if not card:
            continue
        words = set(re.findall(r'[a-z]{4,}', ' '.join(map(str, card)).lower()))
        nxt = beats[i + 1] if i + 1 < len(beats) else None
        for cand in (b, nxt):
            if not cand or not cand.get('line'):
                continue
            said = set(re.findall(r'[a-z]{4,}', cand['line'].lower()))
            if words and len(words & said) >= max(3, len(words) * 0.7):
                add(('look', 'line %s' % cand.get('_line', '?'),
                     'the narration repeats the card almost word for word. '
                     'Let the card carry it and say something else'))
                break

    # ---- overstating the case ------------------------------------------
    if bf and str(bf.get('certainty')) == 'strict' and _brief:
        for b in beats:
            line = (b.get('line') or '').lower()
            if not line:
                continue
            for w in _brief.OVERSTATED:
                if w in line:
                    add(('look', 'line %s' % b.get('_line', '?'),
                         'you set fact certainty to strict, and this line says '
                         '%r. Either the evidence really is that strong and you '
                         'should name it, or soften the claim' % w))
                    break

    # ---- craft ---------------------------------------------------------
    # Counts, not scores. See the module docstring for where each threshold
    # came from - all five are gaps measured between real scripts of this
    # channel, not numbers anybody picked because they sounded reasonable.
    said = [b for b in beats if b.get('line')]
    if _brief and len(said) >= 8:
        n = float(len(said))
        hedge_rx = re.compile(r'\b(%s)\b' % '|'.join(
            w.replace(' ', r'\s+') for w in _brief.HEDGES), re.I)
        hedged = [b for b in said if hedge_rx.search(b['line'])]
        if len(hedged) / n > _brief.HEDGE_MAX:
            worst = hedge_rx.search(hedged[0]['line']).group(0)
            add(('look', '', '%d of %d lines hedge - would, could, might, may, '
                             'probably. Over about %d%% and the script has '
                             'stopped claiming anything. First one is %r on '
                             'line %s'
                 % (len(hedged), len(said), round(_brief.HEDGE_MAX * 100),
                    worst, hedged[0].get('_line', '?'))))
        # A fact is a digit, a proper noun that is not the first word, or a
        # year. Deliberately generous: the check is for scripts with none.
        fact_rx = re.compile(r'\d|\s[A-Z][a-z]{2,}')
        facts = [b for b in said if fact_rx.search(b['line'])]
        if len(facts) / n < _brief.FACT_MIN:
            add(('look', '', 'only %d of %d lines carry a number, a name, a '
                             'place or a date. Under about %d%% and the script '
                             'is about the subject in general rather than '
                             'about anything in particular'
                 % (len(facts), len(said), round(_brief.FACT_MIN * 100))))
        wl = [len(b['line'].split()) for b in said]
        short = [w for w in wl if w < _brief.SHORT_WORDS]
        if len(short) / n < _brief.SHORT_MIN:
            add(('look', '', 'only %d of %d lines are under %d words (average '
                             '%.1f). A short line after a long one is the '
                             'cheapest emphasis there is, and with none of '
                             'them the whole script reads at one pitch'
                 % (len(short), len(said), _brief.SHORT_WORDS,
                    statistics.mean(wl))))
        # The opening. Both model-written scripts began by rewording the title.
        title_w = {w for w in re.findall(r'[a-z]{4,}',
                                         (meta.get('title') or '').lower())}
        if title_w and said:
            first = set(re.findall(r'[a-z]{4,}', said[0]['line'].lower()))
            shared = title_w & first
            if len(shared) >= 2:
                add(('look', 'line %s' % said[0].get('_line', '?'),
                     'the first line repeats %d words of the title (%s). They '
                     'read the title and clicked - this spends the best four '
                     'seconds you have on a sentence they already agreed to'
                     % (len(shared), ', '.join(sorted(shared)))))
        # The soundtrack. Free to change, and never changed by a model.
        changes = [at[i] for i, b in enumerate(beats)
                   if i and b.get('music') != beats[i - 1].get('music')]
        if t > _brief.MUSIC_EVERY * 1.5:
            if not changes:
                add(('look', '', 'one piece of music for the whole %s. Changing '
                                 'it at every act costs nothing and the viewer '
                                 'feels the turn before they can name it'
                     % _mmss(t)))
            else:
                worst_gap, worst_at = 0.0, 0.0
                for a2, b2 in zip([0.0] + changes, changes + [t]):
                    if b2 - a2 > worst_gap:
                        worst_gap, worst_at = b2 - a2, a2
                if worst_gap > _brief.MUSIC_EVERY * 1.8:
                    add(('note', _mmss(worst_at),
                         'the same music runs for %.0fs here. A [music] line at '
                         'the act change is one word' % worst_gap))
        # Cards are the frames people screenshot.
        cards = [at[i] for i, b in enumerate(beats)
                 if b.get('title') or b.get('list') or b.get('note')
                 or b.get('chart')]
        if t > 90 and len(cards) < t / (_brief.CARD_EVERY * 1.6):
            add(('note', '', 'only %d cards, charts or lists in %s. They are '
                             'the frames people screenshot and the ones that '
                             'hold a viewer who has muted you'
                 % (len(cards), _mmss(t))))

    # ---- wiring --------------------------------------------------------
    miss = meta.get('voice_missing') or []
    if miss:
        who = ', '.join(sorted({str(m[0]) if isinstance(m, (list, tuple)) else str(m)
                                for m in miss}))
        add(('stop', '', 'no recording found for: %s. The render will stop '
                         'before it starts' % who))
    staged = {str(c[0]).lower() for b in beats for c in (b.get('chars') or [])}
    cast = {k.lower() for k in (meta.get('cast') or {})}
    # The narrator's face. Without one, narration moves no mouth at all - which
    # is the right default but a surprising one to discover after a render, so
    # it is said out loud whenever there is narration to move a mouth for.
    body = (meta.get('narrator_body') or '').lower()
    narrated = sum(1 for b in beats if b.get('line') and b.get('speaker') == 'narr')
    if narrated and not body:
        add(('look', '', '%d narrated lines and no NARRATOR BODY, so no mouth '
                         'moves for any of them. Add  NARRATOR BODY: %s  to '
                         'give the narration a face'
             % (narrated, sorted(staged - {'narr'})[0] if staged - {'narr'}
                else 'sam')))
    elif body:
        seen = sum(1 for b in beats if b.get('line') and b.get('speaker') == 'narr'
                   and body in {str(c[0]).lower() for c in (b.get('chars') or [])})
        if not seen:
            add(('look', '', 'NARRATOR BODY is %r, but %s is never on screen '
                             'during a narrated line, so no mouth ever moves'
                 % (body, body)))
        elif seen < narrated * 0.35:
            add(('note', '', '%s is the narrator but is only on screen for %d '
                             'of %d narrated lines' % (body, seen, narrated)))
    for who in sorted(staged - cast):
        if who and who != 'narr':
            add(('note', '', 'no CAST line for %r, so their look is picked for '
                             'you and may change if you rename them' % who))

    title = (meta.get('title') or '').strip()
    cover = ' '.join(meta.get('cover') or []).strip()
    if title and cover:
        tw = set(re.findall(r'[a-z]{4,}', title.lower()))
        cw = set(re.findall(r'[a-z]{4,}', cover.lower()))
        if tw and cw and not (tw & cw):
            add(('stop', '', 'TITLE and COVER have no word in common:\n'
                             '      TITLE: %s\n      COVER: %s\n'
                             '    One of them is left over from another video'
                 % (title, cover)))
    if not title:
        add(('look', '', 'no TITLE line'))
    if not cover:
        add(('look', '', 'no COVER line, so the thumbnail gets a default'))
    if not any(b.get('endcard') for b in beats):
        add(('look', '', 'no [end] card. Ending on a shot with nothing after '
                         'it is the cheapest retention loss there is'))
    # a directive with nothing after it does nothing at all, silently
    if beats and beats[-1].get('trans') and not beats[-1].get('line'):
        add(('look', '', 'the script ends on a transition with no shot after '
                         'it, so that transition never happens'))

    return {'seconds': t, 'findings': out,
            'counts': {lvl: sum(1 for f in out if f[0] == lvl)
                       for lvl in ('stop', 'look', 'note')}}


def text_report(beats, meta, root='.'):
    """The same thing, as something you can print in a terminal."""
    r = report(beats, meta, root)
    ico = {'stop': '!!', 'look': ' >', 'note': '  '}
    lines = []
    for lvl, where, what in r['findings']:
        lines.append('%s %-8s %s' % (ico[lvl], where, what))
    c = r['counts']
    lines.append('')
    lines.append('%d to fix, %d to look at, %d for information'
                 % (c['stop'], c['look'], c['note']))
    return '\n'.join(lines)


def fix_prompt(text, findings, bf=None, vocabulary_md=''):
    """The findings, turned back into an instruction for whoever wrote it.

    This is the piece that makes the whole arrangement a loop instead of one
    shot. The app cannot write, but it can read a script better than the thing
    that wrote it - it knows the real runtime, where the picture sits still,
    which words the voice will mangle, and now how much the script hedges and
    how little it names. Handing that back is free, and two rounds of it beat
    any single prompt.

    Deliberately narrow: it says fix THESE things and change nothing else. A
    rewrite that improves everything also loses the parts that were working,
    and there is no way to tell afterwards which happened.
    """
    # Some findings are true and still have no business here, because no
    # rewrite can act on them: a voice that has not been recorded is a job for
    # the Voices tab, and putting it in front of a writer only invites them to
    # invent a fix for something that is not broken in the script.
    NOT_WRITING = ('no recording found', 'has not been recorded',
                   'no voice for', 'no voices for')
    usable = [f for f in findings
              if not any(w in str(f[2]) for w in NOT_WRITING)]
    stops = [f for f in usable if f[0] == 'stop']
    looks = [f for f in usable if f[0] == 'look']
    L = ["Here is a script for my video engine, and a list of specific problems",
         "with it. Fix exactly these and change nothing else.", ""]
    if bf:
        w, ln = (_brief.budget(bf) if _brief else (0, 0))
        if w:
            L += ["The target is %s - about %d spoken words in %d lines."
                  % (bf.get('minutes'), w, ln), ""]
    L += ["RULES FOR THE REWRITE",
          "  - Change only what the list below names. Every other line stays",
          "    exactly as written, including its commands.",
          "  - Use only commands that already appear in the script, or ones",
          "    from the vocabulary at the end if it is included. The parser",
          "    refuses anything it does not recognise and the render stops.",
          "  - Timestamps point at where the problem is heard, not at a line",
          "    number. Find the line by what it says.",
          "  - If fixing one thing would break another, say so in one sentence",
          "    at the very end, after the script.",
          ""]
    if stops:
        L.append("MUST FIX  (the render fails or the video is wrong)")
        for i, (_lv, where, what) in enumerate(stops, 1):
            L.append("  %d. %s%s" % (i, ('[%s] ' % where) if where else '',
                                     ' '.join(str(what).split())))
        L.append("")
    if looks:
        L.append("SHOULD FIX")
        for i, (_lv, where, what) in enumerate(looks, 1):
            L.append("  %d. %s%s" % (i, ('[%s] ' % where) if where else '',
                                     ' '.join(str(what).split())))
        L.append("")
    L += ["THE SCRIPT", "", text.rstrip(), ""]
    if vocabulary_md:
        L += ["THE COMMANDS THE PARSER ACCEPTS", "", vocabulary_md, ""]
    L += ["Return the whole corrected script and nothing else. No explanation,",
          "no markdown fences, no commentary."]
    return "\n".join(L)
