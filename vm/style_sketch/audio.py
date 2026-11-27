"""Build the soundtrack: music bed + sound effects + narration, mixed down.

What this used to do, and why it sounded bad:

  * narration was multiplied by 2.2 and the whole mix was folded through
    tanh(). That is a 6.4 dB overdrive into a saturator - measured at 71.7%
    waveform error against the same clip simply turned down. Every loud
    syllable was crushed.
  * the music played at a constant level underneath the voice, so the two
    fought each other for the same space the whole way through.
  * the pad was rebuilt from scratch for every beat, with its sine phase
    reset to zero each time, which put a discontinuity at every beat seam.
  * the finished file came out around -11.6 LUFS. Every platform normalises
    to about -14, so it was turned back down on upload and you kept the
    distortion without keeping the loudness.

What it does now: one continuous pad for the whole timeline, ducked under the
voice, a limiter that only touches peaks instead of squashing everything, and
a final pass to a broadcast loudness target.
"""
import re
import numpy as np
import tts, wave, json, os, sys, subprocess, shutil
import importlib as _il, os as _os

_SCRIPT = _il.import_module(_os.environ.get('VM_SCRIPT', '_generated_beats'))
BEATS = _SCRIPT.BEATS
TRACKS = getattr(_SCRIPT, 'MUSIC', {})      # {key: path} for your own music
TUNES = getattr(_SCRIPT, 'TUNES', {})       # {key: tune} written in the script
try:
    import groove as _g
    PRESET_NAMES = {p[0] for p in _g.PRESETS}   # the ready-made tunes
except Exception:
    PRESET_NAMES = set()
SR = 44100            # was 22050: the top of the voice was thrown away

durs = json.load(open('durations.json'))
starts = {}
acc = 0.0
mood_of = {}
cur = 'calm'
for b in BEATS:
    starts[b['id']] = acc
    acc += durs[str(b['id'])]
    cur = b.get('mood', cur)
    mood_of[b['id']] = cur
TOTAL = acc
N = max(1, int(TOTAL * SR))
t = np.arange(N) / SR

music = np.zeros(N, np.float32)
voice = np.zeros(N, np.float32)
spot = np.zeros(N, np.float32)          # sound effects


# ----------------------------------------------------------------- helpers
def envn(n, a=0.01, r=0.06):
    """Fade a sound in and out.

    A short sound cannot hold a long fade: `tick` is 50ms and was asking for a
    20ms rise and a 100ms fall, so numpy was handed a 2205-sample ramp to write
    into 1102 samples and the whole render died on it. When the two do not fit,
    they are scaled down to share the space instead - which is what a fade of
    that length means on a sound that short anyway.
    """
    e = np.ones(n)
    ai, ri = int(a * SR), int(r * SR)
    if ai + ri > n:
        total = (ai + ri) or 1
        ai = int(n * ai / total)
        ri = n - ai
    if ai > 0:
        e[:ai] = np.linspace(0, 1, ai)
    if ri > 0:
        e[-ri:] = np.linspace(1, 0, ri)
    return e


def sine(f, dur, amp):
    n = int(dur * SR)
    return (np.sin(2 * np.pi * f * np.arange(n) / SR) * amp * envn(n)).astype(np.float32)


def noise(dur, amp, lp=40):
    n = int(dur * SR)
    x = np.random.default_rng(7).standard_normal(n).astype(np.float32)
    x = np.convolve(x, np.ones(lp) / lp, 'same')
    return x * amp * envn(n, 0.02, 0.1)


def NOTE(s, base=220):
    return base * 2 ** (s / 12)


def smooth(x, seconds):
    """Moving average. Used for the mood crossfade and the ducking envelope."""
    k = max(1, int(seconds * SR))
    if k < 2:
        return x
    pad = np.concatenate([np.full(k, x[0]), x, np.full(k, x[-1])])
    c = np.cumsum(pad, dtype=np.float64)
    out = (c[k:] - c[:-k]) / k
    return out[:len(x)].astype(np.float32)


# ----------------------------------------------------------------- music
# One continuous tone bed for the whole video. The two moods are generated
# across the entire timeline and crossfaded, so no partial ever restarts its
# phase - that restart is what put a click at every beat boundary before.
def bed(chord, base):
    out = np.zeros(N, np.float32)
    for s in chord:
        out += np.sin(2 * np.pi * NOTE(s, base) * t) * 0.05
    return out.astype(np.float32)


tense = np.zeros(N, np.float32)
for b in BEATS:
    i0 = int(starts[b['id']] * SR)
    i1 = min(N, i0 + int(durs[str(b['id'])] * SR))
    if mood_of[b['id']] != 'calm':
        tense[i0:i1] = 1.0
tense = np.clip(smooth(tense, 0.75), 0, 1)          # no hard mood switches

synth = bed([0, 4, 7, 12], 174) * (1 - tense) + bed([0, 3, 7, 10], 146) * tense
synth *= 0.6 + 0.4 * np.sin(2 * np.pi * t / 11.0)   # slow breathing

# arpeggio blips on one steady grid across the whole piece, each enveloped
step = 0.5
k = 0
i = 0.0
while i < TOTAL:
    chord = [0, 3, 7, 10] if tense[min(N - 1, int(i * SR))] > 0.5 else [0, 4, 7, 12]
    base = 146 if tense[min(N - 1, int(i * SR))] > 0.5 else 174
    sg = sine(NOTE(chord[k % len(chord)] + 12, base), 0.28, 0.05)
    j = int(i * SR)
    L = min(len(sg), N - j)
    if L > 0:
        synth[j:j + L] += sg[:L]
    i += step
    k += 1

# --------------------------------------------------------- your own music
# A script can put a real track under the video instead of the synth bed, and
# swap it part way through. Everything happens on this machine from a file you
# already own, so it stays free to render.
XFADE = 1.6         # seconds between one track and the next
LOOPFADE = 2.0      # seconds where the end of a track laps over its own start
BED_RMS = float(np.sqrt((synth ** 2).mean())) or 0.02


def decode(path):
    """Any audio file -> mono float at our sample rate. Empty on failure."""
    if not shutil.which('ffmpeg'):
        sys.stderr.write("music: ffmpeg is not installed, skipping %s\n" % path)
        return np.zeros(0, np.float32)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1',
                        '-ar', str(SR), '-f', 's16le', '-'],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        sys.stderr.write("music: could not read %s\n%s\n"
                         % (path, (r.stderr or b'').decode('utf-8', 'replace')[-300:]))
        return np.zeros(0, np.float32)
    a = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0
    # Match it to the level the synth bed sat at. Everything downstream - the
    # ducking, the limiter, the loudness pass - was tuned against that level,
    # so a track that arrives at it needs no other change. It also means a
    # quiet recording and a loud one land in the same place under the voice.
    rms = float(np.sqrt((a ** 2).mean()))
    if rms > 1e-6:
        a = a * (BED_RMS / rms)
    return a.astype(np.float32)


def loop_fill(src, n):
    """n samples of `src`, lapping the end over the start so it never clicks."""
    if len(src) == 0:
        return np.zeros(n, np.float32)
    if len(src) >= n:
        return src[:n].copy()
    xf = int(min(LOOPFADE * SR, len(src) // 3))
    w = src.copy()
    if xf > 0:
        # equal power: the end and the start are different music, so a straight
        # linear fade would dip in the middle of the join
        f = np.sqrt(np.linspace(0, 1, xf, dtype=np.float32))
        w[:xf] *= f
        w[-xf:] *= f[::-1]
    hop = max(1, len(w) - xf)
    out = np.zeros(n + len(w), np.float32)
    pos = 0
    while pos < n:
        out[pos:pos + len(w)] += w
        pos += hop
    out = out[:n]
    if xf > 0:
        out[:xf] = src[:xf]          # the real start of the track, unfaded
    return out


# which track is playing over which stretch of the timeline
want = []
for b in BEATS:
    i0 = int(starts[b['id']] * SR)
    i1 = min(N, i0 + int(durs[str(b['id'])] * SR))
    key = b.get('music', 'synth')
    if want and want[-1][0] == key:
        want[-1][2] = i1
    else:
        want.append([key, i0, i1])
if want:
    want[0][1] = 0
    want[-1][2] = N

# Sequenced beds - the built-in kit and anything a TUNE block in the script
# describes - are built once across the whole timeline and then sliced, exactly
# as the synth bed is. Building each stretch separately would restart the bar
# grid at every music change, so a tune that came back later would come back
# out of time with itself.
_seq = {}


def sequenced(key):
    if key not in _seq:
        import groove, screenplay
        # a tune written in the script wins over a ready-made one of the same
        # name, exactly as the parser decided when it accepted the name
        spec = (groove.BUILTIN if key == 'groove'
                else TUNES[key] if key in TUNES else groove.preset(key))
        # your own one-shots, if you put any there; synthesised if not
        samples = os.path.join(screenplay.music_dir(), 'samples')
        a = groove.build(N, SR, spec, tense, folder=samples, seed=key)
        rms = float(np.sqrt((a ** 2).mean()))
        # same level the synth bed sat at, so the ducking, the limiter and the
        # loudness pass all behave exactly as they were tuned to
        _seq[key] = a * (BED_RMS / rms) if rms > 1e-9 else a
    return _seq[key]


loaded = {}
music = np.zeros(N, np.float32)
half = int(XFADE * SR / 2)
for n_seg, (key, i0, i1) in enumerate(want):
    if key == 'off':
        continue
    # reach a little past both ends so neighbouring tracks overlap and cross
    a0 = max(0, i0 - (half if n_seg else 0))
    a1 = min(N, i1 + (half if n_seg < len(want) - 1 else 0))
    if a1 <= a0:
        continue
    if key == 'synth':
        seg = synth[a0:a1].copy()
    elif key == 'groove' or key in TUNES or key in PRESET_NAMES:
        seg = sequenced(key)[a0:a1].copy()
    else:
        if key not in loaded:
            loaded[key] = decode(TRACKS[key]) if key in TRACKS else np.zeros(0, np.float32)
            # Say so. This used to fall through to an empty array, which
            # loop_fill turns into silence, and the render finished happily
            # with no music in it and nothing on screen to say why. A track
            # that cannot be read is a broken video, not a quiet one.
            if not len(loaded[key]):
                sys.stderr.write(
                    "\n  !! NO MUSIC: %r produced no audio.\n"
                    "     %s\n"
                    "     The video will render with silence where this track "
                    "should be.\n\n"
                    % (key,
                       ("It is not in the music folder - the render is using a "
                        "stale script module." if key not in TRACKS else
                        "The file is there but could not be decoded. ffmpeg is "
                        "what reads it: if ffmpeg is missing from your PATH, "
                        "every synthesised tune still works and every FILE is "
                        "silent, which is exactly this.")))
        seg = loop_fill(loaded[key], a1 - a0)
    fi = 2 * half if n_seg else 0                       # fade in from the last
    fo = 2 * half if n_seg < len(want) - 1 else 0       # ... and out to the next
    if fi + fo > len(seg):                              # a very short stretch
        fi = min(fi, len(seg) // 2)
        fo = min(fo, len(seg) - fi)
    if fi > 1:
        seg[:fi] *= np.sqrt(np.linspace(0, 1, fi, dtype=np.float32))
    if fo > 1:
        seg[-fo:] *= np.sqrt(np.linspace(1, 0, fo, dtype=np.float32))
    music[a0:a1] += seg


# ----------------------------------------------------------------- effects
_SFX_FILES = {}
_SFX_WARNED = set()
_SFX_BUILTIN = ('whoosh', 'boom', 'ding', 'thud', 'chime', 'tick')


def _sfx_file(key):
    """A real recording called `key` anywhere under sounds\\, levelled, or None."""
    if key in _SFX_FILES:
        return _SFX_FILES[key]
    base = os.environ.get('VM_SOUNDS') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(tts.__file__))), 'sounds')
    found = None
    if os.path.isdir(base):
        for dp, _dn, fn in os.walk(base):
            for f in sorted(fn):
                n, e = os.path.splitext(f)
                if n.lower() == key and e.lower() in ('.wav', '.mp3', '.ogg', '.flac', '.m4a'):
                    found = os.path.join(dp, f)
                    break
            if found:
                break
    a = None
    if found and shutil.which('ffmpeg'):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', found, '-ac', '1', '-ar', str(SR),
                            '-f', 's16le', '-'], capture_output=True)
        if r.returncode == 0 and r.stdout:
            a = np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0
            # level: loud parts at about the voice's own level, peaks never over 0.95
            H = max(1, int(0.02 * SR))
            fr = a[:len(a) // H * H].reshape(-1, H)
            if len(fr):
                rr = np.sqrt((fr ** 2).mean(1))
                loud = rr[rr > rr.max() * 0.25] if rr.max() > 0 else rr
                rms = float(np.sqrt((loud ** 2).mean())) if len(loud) else 0.0
                if rms > 1e-5:
                    a = a * (0.11 / rms)
            pk = float(np.max(np.abs(a))) if len(a) else 0.0
            if pk > 0.95:
                a = a * (0.95 / pk)
            fi, fo = min(len(a) // 4, int(0.004 * SR)), min(len(a) // 4, int(0.06 * SR))
            if fi > 1:
                a[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
            if fo > 1:
                a[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32)
            a = a.astype(np.float32)
    _SFX_FILES[key] = a
    return a


def sfx_list(spec):
    """'hit, heartbeat@1.5' -> [(sound, delay), ...] - only the ones that exist."""
    out = []
    for part in re.split(r'[,+]', str(spec or '')):
        part = part.strip().lower()
        if not part:
            continue
        name, _, at = part.partition('@')
        name = name.strip()
        try:
            delay = max(0.0, float(at)) if at.strip() else 0.0
        except ValueError:
            delay = 0.0
        a = _sfx_file(name)
        if a is None and name in _SFX_BUILTIN:
            a = sfx(name)
        if a is None:
            if name not in _SFX_WARNED:
                _SFX_WARNED.add(name)
                sys.stderr.write("sound: no file called %r in the sounds folder - "
                                 "run MAKE_HORROR_SOUNDS.bat (left silent)\n" % name)
            continue
        out.append((a, delay))
    return out


def sfx(key):
    if key == 'whoosh':
        return noise(0.35, 0.4, 30)
    if key == 'boom':
        return (sine(60, 0.6, 0.5) * np.exp(-np.linspace(0, 4, int(0.6 * SR)))
                + noise(0.6, 0.3, 25))
    if key == 'ding':
        return np.concatenate([sine(NOTE(7, 440), 0.1, 0.3), sine(NOTE(12, 440), 0.16, 0.3)])
    if key == 'thud':
        return sine(48, 0.5, 0.5) * np.exp(-np.linspace(0, 5, int(0.5 * SR)))
    if key == 'chime':
        return np.concatenate([sine(NOTE(0, 523), 0.12, 0.25), sine(NOTE(4, 523), 0.12, 0.25),
                               sine(NOTE(7, 523), 0.22, 0.25)])
    if key == 'tick':
        return noise(0.05, 0.35, 8)
    return sine(NOTE(0, 440), 0.08, 0.2)


def place(into, sig, t0, amp=1.0):
    i0 = int(round(t0 * SR))
    L = min(len(sig), len(into) - i0)
    if L > 0:
        into[i0:i0 + L] += sig[:L] * amp


# ------------------------------------------------------------- room tone
# The gaps between lines used to be digital silence, which is the sound of a
# file that has stopped working rather than the sound of a room. Every place
# now has a floor of noise under it, generated to length so there is no loop
# to hear. It is deliberately barely there - you should only notice it when
# it stops.
import sounds as _snd                                          # noqa: E402
_snd.SR = SR
try:
    import places as _places
    _SHELL = {k: v['shell'] for k, v in _places.PLACES.items()}
except Exception:
    _SHELL = {}

_amb_want, _amb_last = [], None
for b in BEATS:
    bg = b.get('bg')
    kind = _snd.amb_kind(bg, _SHELL.get(bg))
    # a card or a black frame keeps whatever room we were in
    if kind is None:
        kind = _amb_last
    _amb_last = kind
    i0 = int(starts[b['id']] * SR)
    i1 = min(N, i0 + int(durs[str(b['id'])] * SR))
    if _amb_want and _amb_want[-1][0] == kind:
        _amb_want[-1][2] = i1
    else:
        _amb_want.append([kind, i0, i1])
if _amb_want:
    _amb_want[0][1] = 0
    _amb_want[-1][2] = N

room = np.zeros(N, np.float32)
_half = int(XFADE * SR / 2)
for _k, (kind, i0, i1) in enumerate(_amb_want):
    if not kind or i1 <= i0:
        continue
    a0 = max(0, i0 - (_half if _k else 0))
    a1 = min(N, i1 + (_half if _k < len(_amb_want) - 1 else 0))
    seg = _snd.ambience(kind, a1 - a0, f"{kind}{_k}")
    if seg is None:
        continue
    fi = 2 * _half if _k else int(SR * 0.4)
    fo = 2 * _half if _k < len(_amb_want) - 1 else int(SR * 0.6)
    fi = min(fi, len(seg) // 2)
    fo = min(fo, len(seg) - fi)
    if fi > 1:
        seg[:fi] *= np.sqrt(np.linspace(0, 1, fi, dtype=np.float32))
    if fo > 1:
        seg[-fo:] *= np.sqrt(np.linspace(1, 0, fo, dtype=np.float32))
    room[a0:a1] += seg
music = music + room


# Every effect and every object now has a sound of its own, synthesised rather
# than sampled - see sounds.py. `SOUNDS:` at the top of the script decides
# whether they play at all; `quiet` after one of them silences just that one.
_SOUNDS = getattr(_SCRIPT, 'SOUNDS', 'on')
SOUND_FX = _SOUNDS in ('on', 'effects')
SOUND_POP = _SOUNDS in ('on', 'objects')

for b in BEATS:
    if b.get('sfx'):
        for _snd_a, _snd_at in sfx_list(b['sfx']):
            place(spot, _snd_a, starts[b['id']] + 0.02 + _snd_at, 0.7)
    if b.get('fx') and SOUND_FX and not b.get('fxquiet'):
        s = _snd.effect(b['fx'])
        if s is not None:
            place(spot, s, starts[b['id']] + 0.02, _snd.level(b['fx']))
    if b.get('world') and SOUND_FX:
        # The place reacting (staging.py): things leaving, the ground
        # lurching, the water. Only the effects that START on this beat make
        # a sound - a carried one already had its moment. The cue word's
        # time is estimated from its place in the line; the picture uses the
        # measured curve, and the two are within a syllable of each other.
        _WS = {'fly': ('speedlines', 0.9), 'return': ('speedlines', 0.9), 'wind': ('speedlines', 0.6),
               'tilt': ('shake', 1.0), 'rumble': ('shake', 0.7), 'wave': ('shake', 0.8),
               'debris': ('sparks', 0.8)}
        _words = str(b.get('line') or '').split()
        for _w in b['world']:
            _nm, _cue = (list(_w) + [None])[:2]
            if _cue is None or _nm not in _WS:
                continue
            _at = 0.0
            _pl = [re.sub(r'[^a-z0-9]', '', x.lower()) for x in _words]
            _tg = re.sub(r'[^a-z0-9]', '', str(_cue).lower())
            if _tg in _pl and len(_pl) > 1:
                _at = _pl.index(_tg) / float(len(_pl)) * max(0.0, durs[str(b['id'])] - 0.6)
            _at = min(_at, durs[str(b['id'])] * 0.55)
            _s = _snd.effect(_WS[_nm][0])
            if _s is not None:
                place(spot, _s, starts[b['id']] + _at, _snd.level(_WS[_nm][0]) * _WS[_nm][1])
    if b.get('_auto_icon') and SOUND_POP and b.get('iconat'):
        # a staged insert lands on its word; a short whoosh with it
        _words = str(b.get('line') or '').split()
        _pl = [re.sub(r'[^a-z0-9]', '', x.lower()) for x in _words]
        _tg = re.sub(r'[^a-z0-9]', '', str(b['iconat']).lower())
        _at = (_pl.index(_tg) / float(len(_pl)) * max(0.0, durs[str(b['id'])] - 0.6)) if (_tg in _pl and len(_pl) > 1) else 0.25
        place(spot, sfx('whoosh'), starts[b['id']] + _at, 0.35)
    if b.get('trans') and SOUND_FX:
        # A transition sound lands ON the join - the start of the beat being
        # arrived at - not before it. `dissolve` and `cut` return None: the
        # one job a dissolve has is to go unnoticed.
        s2 = _snd.transition(b['trans'])
        if s2 is not None:
            place(spot, s2, max(0.0, starts[b['id']] - 0.06),
                  _snd.trans_level(b['trans']))
    if b.get('icon') and SOUND_POP and not b.get('iconquiet'):
        s = _snd.obj(b['icon'])
        if s is not None:
            # An object swings in over the first quarter of its beat and lands
            # at t=0.26 (see draw_icon). The sound goes THERE, not at the start
            # of the beat - a thud before the thing has arrived is the fastest
            # way to make an animation feel wrong without anyone knowing why.
            land = starts[b['id']] + durs[str(b['id'])] * 0.26 - 0.04
            place(spot, s, max(0.0, land), _snd.OBJECT_LEVEL)
    p = f"audio/v_{b['id']}.wav"
    # A beat gets narration only if it HAS a line. Testing for the file alone
    # let a leftover clip from an earlier render hijack a silent title card
    # and play 27 seconds of the wrong script over the top of this one.
    if b.get('line') and b.get('speaker') and os.path.exists(p):
        w = wave.open(p, 'rb')
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        if w.getnchannels() == 2:
            a = a.reshape(-1, 2).mean(1)
        w.close()
        # The clips go in at their own level - no blanket multiplier. They are
        # no longer all at the SAME level either: the narration step now lets a
        # line drift a little either side of the target, quieter as a thought
        # closes and louder as one opens, which is the point.
        # The lead-in used to be 0.2 s for every line in the video. Varying
        # it is half of what makes a sequence of lines sound like somebody
        # talking rather than like clips laid on a grid; the tail, in
        # tts.beat_duration, is the other half. Always less than the shortest
        # tail, so the speech cannot be pushed past the end of its own beat.
        _lead = 0.0 if os.path.exists(f"audio/r_{b['id']}.wav.natural") else \
            tts.line_gap(b.get('line'), 0.20, 0.07, 'lead')
        if w.getframerate() != SR:         # an old clip at another rate
            a = np.interp(np.arange(0, len(a), w.getframerate() / float(SR)), np.arange(len(a)), a).astype(np.float32)
        place(voice, a, starts[b['id']] + _lead, 1.0)


# ----------------------------------------------------------------- the mix
# Duck the music under the voice instead of letting them fight. 120ms of
# look-ahead smoothing opens the hole slightly before the word arrives.
# Duck on WHETHER someone is talking, not on how loud they happen to be at
# that instant. Scaling by the amplitude ducks by the average of the syllables
# - about 3 dB - which is not enough to get out of the way. A smoothed gate
# gives the full 12 dB whenever there is speech and hands it straight back in
# the gaps. The smoothing is symmetric, so the hole opens just before the word.
talking = (np.abs(voice) > 0.008).astype(np.float32)
# hold the hole open ~0.3 s after the voice stops, so the music never swells
# up over the fading last word of a sentence, then bring it back gently
held = (smooth(talking, 0.90) > 1e-4).astype(np.float32)
gate = np.clip(smooth(held, 0.18) * 1.15, 0, 1)
# ...and open it slightly BEFORE a line starts (smooth() looks backwards)
_la = int(0.10 * SR)
if len(gate) > _la:
    gate = np.concatenate([gate[_la:], np.full(_la, gate[-1], np.float32)])
duck = 1.0 - 0.75 * gate
# Effects were ducked by the same 12 dB as the music and nearly every effect
# lands under a word, so they were barely there. They sit a little under the
# voice now and only step back 4 dB while it speaks. SFX_GAIN is the one
# knob: 1.0 is the old level.
SFX_GAIN = float(getattr(_SCRIPT, 'SFX_GAIN', 1.7))
duck_fx = 1.0 - 0.35 * gate
mix = music * 0.34 * duck + spot * duck_fx * 0.9 * SFX_GAIN + voice * 0.92


def soft_limit(x, knee=0.72):
    """Bend only the peaks. Everything below the knee is left exactly alone,
    which is the whole difference between a limiter and a squasher."""
    a = np.abs(x)
    over = a > knee
    if over.any():
        x = x.copy()
        x[over] = np.sign(x[over]) * (knee + (1 - knee) *
                                      np.tanh((a[over] - knee) / (1 - knee)))
    return x


# Drive the mix into the limiter a little before mastering. With no drive the
# limiter never engages, the crest factor stays at 16 dB, and the loudness pass
# then cannot lift the file past about -18 LUFS without breaching the peak
# ceiling - so it comes out quiet. A touch of drive trades a couple of dB of
# crest for the 3 dB of loudness that gets it to a normal narration level.
mix = soft_limit(mix.astype(np.float32) * float(os.environ.get('VM_DRIVE', 1.5)))
peak = float(np.max(np.abs(mix))) or 1.0
if peak > 0.97:
    mix *= 0.97 / peak

out = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
os.makedirs('audio', exist_ok=True)
raw = 'audio/_bed_raw.wav'
w = wave.open(raw, 'wb')
w.setnchannels(1)
w.setsampwidth(2)
w.setframerate(SR)
w.writeframes(out.tobytes())
w.close()

# Final loudness. Platforms normalise uploads to about -14 LUFS; arriving
# louder than that just means being turned down with the damage already done.
target = 'audio/bed.wav'
done = False
if shutil.which('ffmpeg'):
    # Two passes, not one. Single-pass loudnorm is a dynamic normaliser: it
    # rides the level and pumps. Measuring first and then applying a fixed
    # correction moves the whole file by one number and changes nothing else.
    meas = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af',
                           'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json',
                           '-f', 'null', '-'], capture_output=True, text=True)
    af = 'loudnorm=I=-14:TP=-1.5:LRA=11'
    try:
        blob = meas.stderr[meas.stderr.rindex('{'):meas.stderr.rindex('}') + 1]
        m = json.loads(blob)
        af += (f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
               f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
               f":offset={m['target_offset']}:linear=true")
    except (ValueError, KeyError):
        pass                       # fall back to the single pass
    r = subprocess.run(['ffmpeg', '-y', '-i', raw, '-af', af,
                        '-ar', str(SR), '-ac', '1',
                        target, '-loglevel', 'error'], capture_output=True)
    done = r.returncode == 0 and os.path.exists(target)
    if not done:
        sys.stderr.write((r.stderr or b'').decode('utf-8', 'replace')[-400:] + "\n")
if not done:                      # no ffmpeg: ship the un-normalised mix
    shutil.copyfile(raw, target)
try:
    os.remove(raw)
except OSError:
    pass
used = []
for key, _i0, _i1 in want:
    if key not in used:
        used.append(key)
print("audio %.1fs   music: %s%s"
      % (N / SR, ", ".join(used) or "off",
         "" if done else "  (loudness pass skipped)"))

# ---- voice endings fix


# ---- natural voice patch

# ---- clean voice patch

# ---- seamless voice patch

# ---- sound files patch
