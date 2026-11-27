"""Narration helper shared by both drawing engines.

Wraps Piper so the engines don't care whether `piper` is on PATH, whether it
has to be reached as `python -m piper`, or which flag spelling the installed
version uses. Also turns Piper/ffmpeg failures into readable messages instead
of a bare CalledProcessError with the output swallowed.
"""
import numpy as np
import atexit, json, math, os, re, sys, shutil, subprocess, tempfile, threading, wave, zlib

_piper_cmd = None


def piper_base():
    """The command prefix that runs Piper, e.g. ['piper'] or [sys.executable,'-m','piper']."""
    global _piper_cmd
    if _piper_cmd is not None:
        return _piper_cmd
    exe = shutil.which("piper")
    if exe:
        _piper_cmd = [exe]
        return _piper_cmd
    probe = subprocess.run([sys.executable, "-m", "piper", "--help"],
                           capture_output=True)
    if probe.returncode == 0:
        _piper_cmd = [sys.executable, "-m", "piper"]
        return _piper_cmd
    raise SystemExit(
        "\nERROR: Piper (the text-to-speech engine) was not found.\n"
        "  Install it with:  python -m pip install piper-tts\n"
        "  If it is installed, its folder may not be on PATH -- run.bat adds it "
        "automatically, or use 'python -m piper' from the same Python you are "
        "running this script with.\n")


def check_voice(model):
    if not os.path.exists(model):
        raise SystemExit(
            f"\nERROR: voice model not found:\n  {model}\n"
            "  Run setup_voices.sh (or run.bat, which downloads them), or pass\n"
            "  --voices C:\\path\\to\\folder pointing at the .onnx files.\n")
    if not os.path.exists(model + ".json"):
        raise SystemExit(
            f"\nERROR: {model} exists but its config {os.path.basename(model)}.json "
            "is missing.\n  Re-download the voice -- the .onnx and .onnx.json must "
            "sit side by side.\n")


def synth(text, model, out_wav, speaker=None):
    """Speak `text` with `model` into `out_wav`. Raises SystemExit on failure."""
    check_voice(model)
    base = piper_base()
    attempts = [base + ["-m", model, "-f", out_wav]]
    if speaker is not None:
        attempts[0] += ["-s", str(speaker)]
    # newer piper-tts spells the flags out in full
    alt = base + ["--model", model, "--output-file", out_wav]
    if speaker is not None:
        alt += ["--speaker", str(speaker)]
    attempts.append(alt)

    last = None
    for cmd in attempts:
        r = subprocess.run(cmd, input=text.encode("utf-8"),
                           capture_output=True)
        if r.returncode == 0 and os.path.exists(out_wav) and os.path.getsize(out_wav) > 44:
            return out_wav
        last = r
    err = (last.stderr or b"").decode("utf-8", "replace").strip()
    raise SystemExit(f"\nERROR: Piper failed on this line:\n  {text!r}\n{err}\n")


def run_ffmpeg(args, what="ffmpeg"):
    r = subprocess.run(["ffmpeg"] + args, capture_output=True)
    if r.returncode != 0:
        err = (r.stderr or b"").decode("utf-8", "replace").strip()
        raise SystemExit(f"\nERROR: {what} failed.\n{err}\n")


# Silence at either end of a clip, gone before anything measures it. -45dB is
# well under speech and well over the noise floor the model leaves behind; the
# 30ms it keeps stops a soft consonant losing its beginning.
# 0.08s / -52dB, not 0.03s / -45dB. The tighter numbers were chosen to make
# the loudness measurement stable, and they did - but they also cut the quiet
# onset off the front of words, so lines began abruptly instead of easing in,
# which is one of the things that reads as machine speech. This still removes
# the dead air the model leaves; it just stops eating the word with it.
TRIM_SILENCE = (
    "silenceremove=start_periods=1:start_silence=0.08:start_threshold=-52dB"
    ":detection=peak,areverse,"
    # the END of the line: keep 150 ms and only cut what is truly silent, so
    # the fading last word is never shaved off
    "silenceremove=start_periods=1:start_silence=0.15:start_threshold=-60dB"
    ":detection=peak,areverse")


# --------------------------------------------------------------- audio dials
# Both of these are ON, and both were judged by ear rather than by meter: the
# sandbox this was built in cannot download a voice model, so every number here
# was measured on a spectrum and then confirmed - or not - by somebody actually
# listening to a render. Set either to False to hear the engine without it.
#
# Turning VOICE_VARY off restores the exact parameters and the exact cache key
# the engine used before it existed, so nothing is re-spoken to go back.

VOICE_TONE = True       # de-ess + EQ in polish(). Measured: sibilance 8.05 ->
                        # 7.59%, low-mid 20.96 -> 17.74%, presence 9.77 ->
                        # 11.67%. All the right direction on a meter, and it
                        # can still sound thin or harsh on a particular voice -
                        # a presence lift is exactly the move that does.

VOICE_VARY = True       # per-line delivery in line_params(). The idea is right
                        # - one fixed setting for every line is most of why
                        # synthetic narration sounds synthetic - but the first
                        # cut let cfg_weight fall to 0.36, below the 0.4 that
                        # Chatterbox documents as its natural floor, and pushed
                        # exaggeration to 0.77 on any line with a '!' in it.
                        # Either could be what went wrong.

VOICE_VARY_AMOUNT = 1.0

VOICE_BREATH = True     # splice real breaths, cut out of the speaker's own
                        # reference recording, in front of sentences. Nothing
                        # is synthesised - see vm/breath.py.

VOICE_LEVEL_DRIFT = 1.3  # dB. How far a line may sit off the target loudness.
                         # 0 restores the old behaviour of pinning every single
                         # clip to exactly -18 LUFS, which is consistent and is
                         # also not how anybody talks: a real reader drops at
                         # the end of a thought and comes back up on the next.  # 0 = none, 1 = the full spread described in
                         # line_params. Halved, so turning it on is a nudge
                         # rather than the swing that was shipped.



# What a correctly normalised clip actually measures. Calibrated by running 18
# clips of real narration through the two-pass loudnorm above and measuring
# what came out: voiced RMS 0.1293, standard deviation 0.0155. It is the
# yardstick for clips the meter cannot read.
NORM_RMS = 0.1293


def voiced_rms(path):
    """RMS of the parts of a clip that actually carry speech.

    Plain RMS is useless here because it counts the silence, and how much
    silence a clip has is exactly what varies. Measuring only the loud frames
    is what makes a half-second word comparable to a five-second sentence.
    """
    try:
        a, _sr = read_wav(path)
    except Exception:
        return 0.0
    if a is None or len(a) < 64:
        return 0.0
    N = max(1, int(len(a) / max(1, int(len(a) / 441))))
    N = 441                                   # 20 ms at 22.05 kHz
    f = a[:len(a) // N * N].reshape(-1, N)
    if not len(f):
        return float(np.sqrt((a ** 2).mean()))
    r = np.sqrt((f ** 2).mean(1))
    keep = r > max(r.max() * 0.10, 1e-5)
    if not keep.any():
        return float(np.sqrt((a ** 2).mean()))
    return float(np.sqrt((f[keep] ** 2).mean()))


def polish(raw, out, tempo=1.0, shift=1.0, what="narration",
           text=None, reference=None, gain_db=0.0):
    """Clean one TTS clip and put it at a predictable loudness.

    The old chain was `atempo,dynaudnorm`. dynaudnorm rides the level
    continuously, so quiet consonants get hauled up to meet loud vowels and the
    line breathes in and out - the pumping you can hear behind narration. This
    measures the clip first and then applies ONE fixed gain, which moves the
    whole line without touching its shape.

    The target is -18 LUFS rather than broadcast level: this is a stem, and the
    mixer brings the finished soundtrack up at the end. Leaving the headroom
    here is what stops the mix having to squash it later.
    """
    pre = []
    if abs(shift - 1.0) > 1e-3:
        # NOTE: this shifts the formants along with the pitch, which is what
        # makes a shifted voice sound like a chipmunk or a robot. Nothing
        # generates it any more; a second real voice sounds far better.
        pre += [f"asetrate=44100*{shift}", "aresample=44100"]
    # (the mood's level goes on AFTER loudnorm, below - anything put in
    # front of it is measured and taken straight back out)
    if abs(tempo - 1.0) > 1e-3:
        pre.append(f"atempo={tempo}")
    # Trim the silence the model leaves around the words BEFORE measuring.
    # Measured: the same speech came out up to 2.25 dB louder or quieter
    # depending only on how much silence surrounded it, because that silence
    # moves the loudness measurement. Short lines carry proportionally more of
    # it, which is why a one-word line could sit well above or below the lines
    # either side of it. Trimming also means the voice starts promptly instead
    # of a beat late.
    _natural = os.path.exists(str(raw) + ".natural")
    if not _natural:
        pre.append(TRIM_SILENCE)
    pre.append("highpass=f=70")                 # rumble, breath thumps, DC
    # Tone, before the compressor so the compressor reacts to the finished
    # shape rather than to a peak we are about to remove. Every number here was
    # measured on 48 seconds of this engine's own narration:
    #
    #   deesser  0.35 is the knee. Below it, sibilance falls and presence RISES
    #            (9.8% -> 11.7%). At 0.40 presence starts to go; by 0.45 it has
    #            collapsed to 9.1% and the spectral centroid has dropped 240 Hz
    #            - at that point it is not a de-esser, it is a low-pass, and the
    #            voice sounds like a blanket over a speaker.
    #   280 Hz   -1.8 dB clears the low-mid mud a close mic always has
    #            (20.9% -> 17.8% of energy in that band).
    #   3.6 kHz  +2.2 dB is consonant definition - the band that decides
    #            whether words sound crisp or muffled.
    #   7.5 kHz  +1.2 dB of air. The clips are 22.05 kHz, so Nyquist is
    #            11 kHz and there is no room for a shelf any higher.
    if VOICE_TONE:
        pre.append("deesser=i=0.35:m=0.5:f=0.5:s=o")
        pre.append("equalizer=f=280:t=q:w=1.0:g=-1.8")
        pre.append("equalizer=f=3600:t=q:w=1.6:g=2.2")
        pre.append("highshelf=f=7500:g=1.2")
    base = ",".join(pre)
    # The compressor now runs AFTER the level is set, not before it. Compressing
    # first meant the thing being measured had already been squashed by an
    # amount that depends on how long the clip is - which put the remaining
    # spread at 1.27 dB. Measuring clean speech and compressing afterwards
    # brings it to 0.56 dB.
    # Compressing after the level is set takes about 5.4 dB off, and putting
    # that back is what keeps the voice sitting where the mixer expects it
    # against the music. One fixed figure for every clip, so it cannot
    # reintroduce the variation this was all about: measured across five very
    # different clips the makeup moves the mean back to where the old chain
    # left it while the spread stays at 0.57 dB.
    # The makeup gain runs after loudnorm has already set a -2 dBTP ceiling, so
    # +5.4 dB can put peaks over full scale - measured at +0.44 dBTP on a real
    # narration file, which is a clip, not headroom. The limiter catches it at
    # about -1 dBTP for a fraction of a decibel of loudness.
    # Every clip used to come out at exactly the same loudness. Consistent, and
    # not how anybody speaks - a reader drops away at the end of a thought and
    # comes back up on the next one.
    #
    # The drift is a plain gain, not a different loudnorm target. Moving the
    # target does not work: loudnorm's two-pass linear mode gives up on the
    # loudness figure whenever reaching it would breach the true-peak ceiling,
    # so five clips asked for -19.7 through -17.2 all came out within 0.16 dB
    # of each other. A gain cannot be argued with, and the limiter below is
    # already there to catch what it adds.
    #
    # Derived from the words, so a line is always delivered at the same level
    # and re-rendering never changes one that was already right.
    drift = 0.0
    if text and VOICE_LEVEL_DRIFT:
        t = str(text).strip()
        h = zlib.crc32(t.encode("utf-8"))
        drift = (((h >> 7) & 255) / 127.5 - 1.0) * VOICE_LEVEL_DRIFT
        if t.endswith(('.', '...', '\u2026')):
            drift -= VOICE_LEVEL_DRIFT * 0.30      # a thought closing
        elif t.endswith(('!', '?')):
            drift += VOICE_LEVEL_DRIFT * 0.35      # a thought opening up
        drift = round(max(-2.2, min(2.2, drift)), 2)
    post = ("acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200"
            f",volume={round(5.4 + drift + float(gain_db or 0.0), 2)}dB"
            ",alimiter=limit=0.89:level=disabled")

    # Every clip used to be pinned to exactly -18 LUFS. Consistent, and not how
    # anybody speaks - a reader drops away at the end of a thought and comes
    # back up on the next one. The drift is derived from the words, so the same
    # line is always delivered at the same level and re-rendering changes
    # nothing; it is not random noise on the level.
    ln = "loudnorm=I=-18:TP=-2:LRA=11"
    if _natural:
        drift = 0.0
        post = ("acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200"
                f",volume={round(5.4 + float(gain_db or 0.0), 2)}dB"
                ",alimiter=limit=0.89:level=disabled")
        # an ElevenLabs take is already a finished recording: only a rumble
        # filter and a safety limiter - no stretch, EQ, de-esser or compressor
        run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", out, "-loglevel", "error"], what)
        return
    meas = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", raw, "-af",
         base + "," + ln + ":print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    try:
        blob = meas.stderr[meas.stderr.rindex("{"):meas.stderr.rindex("}") + 1]
        m = json.loads(blob)
        # A silent or near-silent clip measures as -inf, and handing that back
        # to loudnorm is an ffmpeg error, not a quiet file: "Value -inf for
        # parameter 'measured_I' out of range". One failed line would take the
        # whole render down. There is nothing to normalise in silence anyway.
        if float(m["input_i"]) < -70:
            raise ValueError("silent clip")
        ln += (f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
               f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
               f":offset={m['target_offset']}:linear=true")
    except (ValueError, KeyError, OverflowError):
        # THE SHORT-LINE BUG. loudnorm measures integrated loudness in 400 ms
        # gated blocks; a clip under about seven tenths of a second produces no
        # gated block at all and the meter returns -inf. Skipping normalisation
        # then left one-word lines - "Why?", "No.", "Nine days!" - sitting at
        # whatever level the model happened to produce, while every longer line
        # around them was pulled to -18. Measured in a real render: sentences
        # at -14 to -17 LU, short lines at -24 to -37. Ten to twenty-two
        # decibels down, which under music is inaudible.
        #
        # A clip the meter cannot read still has a level. Measure it directly
        # and apply a plain gain to the same place the meter would have put it.
        ln = None
        got = None
        try:
            probe = out + ".probe.wav"
            run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af",
                        base, probe, "-loglevel", "error"], what)
            got = voiced_rms(probe)
        except Exception:
            got = None
        finally:
            try:
                os.remove(probe)
            except Exception:
                pass
        if got and got > 1e-5:
            # clamped, because a wild gain on a misread clip is worse than a
            # slightly quiet one
            g = 20.0 * math.log10(NORM_RMS / got)
            ln = f"volume={round(max(-15.0, min(15.0, g)), 2)}dB"
    chain = base + ("," + ln if ln else "") + "," + post
    run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af",
                chain, out, "-loglevel", "error"], what)
    # A clip that was nothing but silence trims away to nothing. Rather than
    # hand the mixer an empty file, keep the original.
    def _frames(p):
        try:
            with wave.open(p, "rb") as fh:
                return fh.getnframes()
        except Exception:
            return 0
    if not os.path.exists(out) or _frames(out) < 1:
        run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af",
                    "highpass=f=70," + post, out, "-loglevel", "error"], what)

    # The breath goes on last, after the level is set, so that normalisation
    # cannot haul a quiet inhale up to meet the speech - which is exactly what
    # would happen if it were spliced on before loudnorm measured the clip.
    if VOICE_BREATH and text and (not reference or os.path.exists(reference)):
        try:
            import breath
            tmp = out + ".br.wav"
            # no recording (a built-in voice): breaths from the synthetic bank
            bdir = _cache_dir(reference) if reference else os.path.join(custom_dir(), "..", "kokoro", "breaths")
            if breath.add(out, tmp, reference, bdir,
                          str(text), zlib.crc32(str(text).encode("utf-8"))):
                os.replace(tmp, out)
            elif os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            # A missing breath is a cosmetic loss. It must never be the reason
            # a render dies, so anything that goes wrong in here is dropped.
            pass


def wav_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "default=nw=1:nk=1", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        raise SystemExit(
            f"\nERROR: could not read the length of {path}.\n"
            "  Is ffprobe installed and on PATH? (it ships with ffmpeg)\n")


def line_gap(text, base, spread, seed_salt=""):
    """How much air to leave around one line.

    Every pause in the video used to be the same length, which is a rhythm no
    reader has. A thought that has just closed wants longer than one running
    on. Derived from the words, so the pacing of a video never changes between
    renders of the same script.
    """
    t = str(text or "").strip()
    if not t or not spread:
        return base
    h = zlib.crc32((t + seed_salt).encode("utf-8"))
    g = base + (((h >> 11) & 255) / 127.5 - 1.0) * spread
    if t.endswith(('.', '...', '\u2026')):
        g += spread * 0.45            # a full stop is a real stop
    elif t.endswith((',', ';', ':', '-')):
        g -= spread * 0.55            # this one is still going
    elif t.endswith(('!', '?')):
        g += spread * 0.25
    return round(max(base - spread, min(base + spread * 1.5, g)), 3)


TAIL = 0.55             # seconds of air after a line, before the cut
TAIL_SPREAD = 0.20      # how far that may vary. 0 = the old fixed number.


def beat_duration(beat, spoken=None):
    """How long a beat should stay on screen.

    A beat that carries narration lasts as long as the speech, but never less
    than an explicit `dur` -- lists like the warning card need their `dur` to
    hold, otherwise seven bullet points flash past in three seconds.
    """
    floor = float(beat.get("dur", 0) or 0)
    if spoken is None:
        return floor or 2.2
    if beat.get("id") is not None and os.path.exists(os.path.join("audio", f"r_{beat['id']}.wav.natural")):
        return max(spoken, floor)
    return max(spoken + line_gap(beat.get("line"), TAIL, TAIL_SPREAD, "tail"),
               1.3, floor)


# ---------------------------------------------------------------- voice cloning
# Chatterbox (Resemble AI) is MIT for both code and weights, and bundles the
# Perth watermarker. It lives in its own environment because it pins torch and
# numpy<2, which the renderer does not want.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLONE_ENV = os.path.join(ROOT, "tools", "voice_env")
WORKER = os.path.join(ROOT, "vm", "clone_worker.py")
def custom_dir():
    """Where recorded voices live. --voices moves the whole folder."""
    return os.path.join(os.environ.get("VM_VOICES") or os.path.join(ROOT, "voices"),
                        "custom")


CUSTOM = os.path.join(ROOT, "voices", "custom")      # the usual place


def recorded_voices():
    """Every voice you have recorded, by name, in a stable order."""
    out, d = [], custom_dir()
    if os.path.isdir(d):
        for n in sorted(os.listdir(d)):
            if os.path.exists(os.path.join(d, n, "reference.wav")):
                out.append(n)
    return out


def voice_ref(name):
    """Where a recorded voice's reference clip lives."""
    return os.path.join(custom_dir(), str(name).strip().lower(), "reference.wav")


# ------------------------------------------------------------ how a line lands
# Chatterbox takes three dials, and left alone it applies exactly the same
# three to every line in the video. That is most of why synthetic narration
# sounds synthetic: it is not the timbre, it is that forty consecutive
# sentences arrive at an identical pitch, pace and intensity. No reader alive
# delivers a whole script at one setting.
#
# So each line gets its own, derived from the words themselves. Derived, not
# random: the same sentence must come out the same way every render, or the
# clip cache is worthless and re-rendering a video would change takes that were
# already fine.
#
# Ranges are the documented ones for Chatterbox:
#   exaggeration  0.25 - 2.0   emotional intensity   (natural 0.5 - 1.0)
#   cfg_weight    0.2  - 1.0   fidelity and pace     (natural 0.4 - 0.7)
#   temperature   0.05 - 5.0   sampling randomness   (natural 0.7 - 1.2)
# The jitter here is deliberately small. Big swings do not sound expressive,
# they sound like a different person reading every other line.
DELIVERY = dict(exaggeration=0.5, cfg_weight=0.5, temperature=0.8)

# cfg_weight stops at 0.4, not at the 0.2 the model will accept: 0.4 is the
# bottom of the range Chatterbox documents as NATURAL, and the first version of
# this took short lines down to 0.36 - outside it - in the name of slowing them
# down. A dial that can leave the sane range will eventually be left there.
_LIMITS = dict(exaggeration=(0.35, 1.0), cfg_weight=(0.40, 0.75),
               temperature=(0.65, 1.05))


# The mood the script put in brackets - NARRATOR (tired): ... or SAM (shock):
# - moves the three dials the way a reader would move their voice. Small on
# purpose: `tired` is quieter and slower, `shock` is louder and a touch faster,
# and nothing here takes a dial out of its natural range.
#                 exaggeration  cfg_weight  temperature
MOOD_DELIVERY = {
    'tired':     (-0.12, -0.06,  0.00), 'exhausted': (-0.16, -0.08,  0.00),
    'sad':       (-0.10, -0.06, -0.03), 'bored':     (-0.12, -0.02, -0.03),
    'sleep':     (-0.18, -0.08, -0.05), 'dazed':     (-0.06, -0.06,  0.04),
    'shock':     ( 0.22,  0.02,  0.05), 'panic':     ( 0.28,  0.04,  0.06),
    'yell':      ( 0.30,  0.03,  0.05), 'angry':     ( 0.20,  0.00,  0.03),
    'manic':     ( 0.26,  0.05,  0.08), 'scared':    ( 0.20, -0.02,  0.04),
    'strain':    ( 0.15,  0.00,  0.02), 'wired':     ( 0.18,  0.04,  0.06),
    'happy':     ( 0.10,  0.00,  0.02), 'laugh':     ( 0.16,  0.00,  0.04),
    'love':      ( 0.05, -0.03,  0.00), 'smug':      ( 0.05, -0.02,  0.00),
    'worried':   ( 0.06, -0.04,  0.00), 'awkward':   ( 0.04, -0.03,  0.02),
    'confused':  ( 0.05, -0.03,  0.02), 'sus':       ( 0.03, -0.02,  0.00),
    'focused':   ( 0.00,  0.02, -0.02), 'neutral':   ( 0.00,  0.00,  0.00),
}
# Which recorded clip to clone from, when the voice has more than one. A
# folder can hold reference.wav (the one the editor records) plus, optionally,
# reference_soft.wav and reference_intense.wav - or a clip per mood,
# reference_shock.wav. The nearest one is used; the timbre stays yours and the
# tone comes from a clip that already has it.
MOOD_FAMILY = {
    'tired': 'soft', 'exhausted': 'soft', 'sad': 'soft', 'bored': 'soft', 'sleep': 'soft',
    'dazed': 'soft', 'love': 'soft', 'worried': 'soft',
    'shock': 'intense', 'panic': 'intense', 'yell': 'intense', 'angry': 'intense',
    'manic': 'intense', 'scared': 'intense', 'strain': 'intense', 'wired': 'intense', 'laugh': 'intense',
}


def ref_for_mood(ref, mood):
    """The recording to clone from for this mood: a per-mood clip if there is one."""
    if not ref or not mood:
        return ref
    d = os.path.dirname(os.path.abspath(ref))
    m = str(mood).lower()
    for cand in (f"reference_{m}.wav", f"reference_{MOOD_FAMILY.get(m, '')}.wav"):
        if cand != "reference_.wav" and os.path.exists(os.path.join(d, cand)):
            return os.path.join(d, cand)
    return ref


def line_params(text, base=None, take=1, mood=None):
    """The delivery for one line: same words in, same delivery out.

    `take` shifts the whole thing when a line is being said again after a bad
    take - a retry with identical settings is asking the model for the same
    mistake twice. `mood` is the word the script put in brackets.
    """
    v = dict(DELIVERY)
    for k, x in (base or {}).items():
        if x is not None and k in v:
            v[k] = float(x)
    if not VOICE_VARY:
        # Off means OFF: hand back only the keys the voice itself set, so the
        # model receives exactly what it received before any of this existed.
        # Returning DELIVERY's defaults instead would pass a temperature that
        # was never passed before, and would change the cache key - which would
        # re-speak every line in the video to arrive back where it started.
        return {k: float(x) for k, x in (base or {}).items()
                if x is not None and k in DELIVERY}

    t = str(text).strip()
    seed = zlib.crc32(f"{t}|{take}".encode("utf-8"))

    def jitter(i, spread):
        # three independent draws out of one hash, each in -1..1
        return (((seed >> (i * 9)) & 511) / 255.5 - 1.0) * spread

    A = max(0.0, min(1.0, VOICE_VARY_AMOUNT))
    v['exaggeration'] += jitter(0, 0.10) * A
    v['cfg_weight'] += jitter(1, 0.07) * A
    v['temperature'] += jitter(2, 0.14) * A

    # Punctuation is the only intonation mark the writer actually has, so it
    # should do something. A question and a shout are not read flat.
    if '!' in t:
        v['exaggeration'] += 0.14 * A
    elif '?' in t:
        v['exaggeration'] += 0.07 * A
    if t.endswith('...') or t.endswith('…'):
        v['exaggeration'] -= 0.10 * A          # trailing off is not intensity
        v['cfg_weight'] -= 0.04 * A            # and it is slower

    # A word shouted in capitals is the writer asking for weight.
    words = [w.strip('.,!?"\'') for w in t.split()]
    if any(len(w) > 1 and w.isupper() for w in words):
        v['exaggeration'] += 0.12 * A

    # Short lines. "Why?" at the same pace as a full sentence is over before
    # the ear has arrived - which is the complaint that started this. A lower
    # cfg_weight makes the model take its time.
    syl = sum(syllables(w) for x in t.split() for w in spoken_as(x).split())
    if syl <= 3:
        v['cfg_weight'] -= 0.08 * A
        v['exaggeration'] += 0.05 * A
    elif syl >= 26:
        v['cfg_weight'] += 0.04 * A            # long sentences need to keep moving

    # the mood in brackets
    md = MOOD_DELIVERY.get(str(mood or '').lower())
    if md:
        v['exaggeration'] += md[0] * A
        v['cfg_weight'] += md[1] * A
        v['temperature'] += md[2] * A

    for k, (lo, hi) in _LIMITS.items():
        v[k] = round(min(hi, max(lo, v[k])), 4)
    return v


def clone_python():
    """The interpreter that can import chatterbox, or None."""
    cands = [
        os.path.join(CLONE_ENV, "Scripts", "python.exe"),   # Windows
        os.path.join(CLONE_ENV, "bin", "python"),           # macOS / Linux
    ]
    for p in cands:
        if os.path.exists(p):
            return p
    # maybe it was installed into the same Python that runs the app
    try:
        import chatterbox  # noqa: F401
        return sys.executable
    except Exception:
        return None


def clone_status():
    """Structured answer to 'can we clone voices right now?' for the UI."""
    py = clone_python()
    if not py:
        return {"ready": False, "message":
                "Voice cloning is not installed yet. Run "
                "tools\\install_voice_cloning.bat (about 2 GB, one time)."}
    ok = subprocess.run([py, "-c", "import chatterbox"], capture_output=True)
    if ok.returncode != 0:
        return {"ready": False, "message":
                "The voice environment exists but chatterbox will not import. "
                "Try deleting tools/voice_env and installing again."}
    return {"ready": True, "python": py, "message": "Voice cloning ready."}


_server = None
_server_lock = threading.Lock()


def _stop_server():
    global _server
    p, _server = _server, None
    if p and p.poll() is None:
        try:
            p.stdin.write('{"cmd":"quit"}\n')
            p.stdin.flush()
            p.wait(timeout=5)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass


atexit.register(_stop_server)


def _get_server(on_log=None):
    """A worker process with the model already loaded.

    Kept alive for the life of this process: loading costs 60-235 seconds, so
    a fresh process per request made the editor unusable.
    """
    global _server
    if _server is not None and _server.poll() is None:
        return _server
    py = clone_python()
    if not py:
        raise SystemExit("\n" + clone_status()["message"] + "\n")
    env = dict(os.environ)
    env.update(TQDM_DISABLE="1", HF_HUB_DISABLE_SYMLINKS_WARNING="1",
               HF_HUB_DISABLE_PROGRESS_BARS="1", PYTHONUNBUFFERED="1")
    _server = subprocess.Popen([py, WORKER, "--serve"], stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               text=True, encoding="utf-8", errors="replace",
                               bufsize=1, env=env)

    # drain stderr on a thread, or a full pipe buffer would deadlock the worker
    def pump():
        for line in _server.stderr:
            line = line.rstrip()
            if line:
                (on_log or (lambda m: print("     ", m, flush=True)))(line)
    threading.Thread(target=pump, daemon=True).start()
    return _server


def clone_batch(reference, jobs, device="auto", on_log=None, **kw):
    """Speak many lines in a cloned voice. jobs = [{'text':..,'out':..}, ...]"""
    results = []
    with _server_lock:
        srv = _get_server(on_log)
        n = len(jobs)
        for i, job in enumerate(jobs, 1):
            msg = dict(job)
            msg.setdefault("reference", reference)
            msg["device"] = device
            for k, v in kw.items():
                if v is not None:
                    msg.setdefault(k, v)
            try:
                srv.stdin.write(json.dumps(msg) + "\n")
                srv.stdin.flush()
                line = srv.stdout.readline()
            except (BrokenPipeError, OSError) as e:
                raise SystemExit(f"\nERROR: the voice worker stopped unexpectedly ({e}).\n")
            if not line:
                raise SystemExit("\nERROR: the voice worker stopped unexpectedly. "
                                 "Its output above may say why.\n")
            try:
                res = json.loads(line)
            except json.JSONDecodeError:
                raise SystemExit(f"\nERROR: unexpected output from the voice worker:\n{line[:500]}\n")
            if not res.get("ok"):
                raise SystemExit(f"\nERROR: voice cloning failed.\n  {res.get('error')}\n")
            results.append(res)
            if n > 1 and on_log:
                on_log(f"[clone] {i}/{n} done")
    return {"ok": True, "results": results,
            "device": results[0].get("device") if results else None}


def clone(text, reference, out_wav, **kw):
    """Speak a single line in a cloned voice (used by the editor's preview)."""
    clone_batch(reference, [{"text": text, "out": out_wav}], **kw)
    return out_wav


# ------------------------------------------------------------------ the cache
# Cloning runs at roughly 7x slower than realtime on a CPU, so a two-minute
# video costs about twelve minutes of speaking. Almost all of that is wasted:
# between two renders you usually change one line and leave forty-seven alone.
#
# So every clip is filed under a hash of the exact thing that produced it - the
# reference recording, the words, and the two dials that change delivery. Ask
# for the same line in the same voice again and it is already on disk. Change a
# comma and only that line is spoken again.
#
# The cache lives beside the voice it belongs to, so deleting a voice in the
# editor takes its clips with it and nothing is left orphaned.
CACHE_VERSION = b"v1"


def _cache_dir(ref):
    d = os.path.join(os.path.dirname(os.path.abspath(ref)), "cache")
    os.makedirs(d, exist_ok=True)
    return d


def _cache_key(ref, text, params):
    import hashlib
    h = hashlib.sha1()
    h.update(CACHE_VERSION)
    # the reference clip itself is part of the key: re-record your voice and
    # every line made with the old recording stops matching, which is right -
    # they no longer sound like you
    try:
        st = os.stat(ref)
        h.update(f"{st.st_size}:{int(st.st_mtime)}".encode())
    except OSError:
        pass
    h.update(b"\0" + " ".join(text.split()).encode("utf-8"))
    h.update(b"\0" + json.dumps(params, sort_keys=True).encode())
    return h.hexdigest()


def prune_cache(name, keep=3000):
    """Stop a voice's cache growing without limit. Oldest clips go first."""
    d = os.path.join(custom_dir(), name, "cache")
    if not os.path.isdir(d):
        return 0
    files = [os.path.join(d, f) for f in os.listdir(d) if f.endswith(".wav")]
    if len(files) <= keep:
        return 0
    files.sort(key=lambda p: os.path.getmtime(p))
    gone = 0
    for p in files[:len(files) - keep]:
        try:
            os.remove(p)
            gone += 1
        except OSError:
            pass
    return gone


# ------------------------------------------------------------- bad takes
# This kind of model writes a clip one small piece at a time, and every so
# often it loses the sentence and gets stuck - it stops saying words and holds
# one vowel, loudly, for several seconds. Measured against the speech either
# side of it, a stuck take is unmistakable:
#
#                     stuck        real speech
#   loudness varies    0.23           0.88      no syllables, just a flat tone
#   zero crossings     0.049          0.102     no consonants at all
#   pitch           138 Hz +/-25   196 Hz +/-75 monotone
#   loudness           0.231          0.152     half again as loud
#
# Nothing about that is subtle, so it does not need a model to spot it. The
# clip is checked the moment it is made, and a bad one is simply generated
# again - the model is random, so another go is nearly always fine.
# ------------------------------------------------------- how long a line takes
# Word count is a poor guess. Measured against 48 real clips from a finished
# render it was out by 0.53s on average and 1.87s at worst, because "2,920" is
# one word and six spoken ones. Counting SYLLABLES of the SPOKEN form halves
# that: 0.34s average, 0.84s worst. It matters here because a line that runs
# far longer than expected is thrown away and said again - and on a script full
# of figures, the real clips were within 5% of tripping that rule every time.
_ONES = ('zero one two three four five six seven eight nine ten eleven twelve '
         'thirteen fourteen fifteen sixteen seventeen eighteen nineteen').split()
_TENS = ('_ _ twenty thirty forty fifty sixty seventy eighty ninety').split()


def _say_number(n):
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ('' if n % 10 == 0 else ' ' + _ONES[n % 10])
    if n < 1000:
        return (_ONES[n // 100] + ' hundred'
                + ('' if n % 100 == 0 else ' and ' + _say_number(n % 100)))
    if n < 1000000:
        return (_say_number(n // 1000) + ' thousand'
                + ('' if n % 1000 == 0 else ' ' + _say_number(n % 1000)))
    return ' '.join(_ONES[int(c)] for c in str(n))


def spoken_as(word):
    """The word as it will be said - '2,920' becomes six spoken words."""
    digits = re.sub(r'[^\d]', '', word)
    if digits and re.fullmatch(r'[\d,.]+[^\w]*', word):
        try:
            return _say_number(int(digits))
        except (ValueError, IndexError):
            return word
    return word


_VOWELS = re.compile(r'[aeiouy]+')


def syllables(word):
    w = re.sub(r'[^a-z]', '', word.lower())
    if not w:
        return 1
    n = len(_VOWELS.findall(w))
    if w.endswith('e') and n > 1:
        n -= 1
    return max(1, n)


def word_weight(word):
    """Roughly how much of a line's speaking time this word takes."""
    return sum(syllables(w) for w in spoken_as(word).split()) + 0.45



TAKE_TRIES = 3

# The thresholds live here so they are easy to loosen if a good line ever gets
# thrown away. Healthy speech measured 0.88 variation and 0.102 zero-crossing;
# the stuck take measured 0.13 and 0.049. Every number below sits in that gap.
TAKE_RUN = 1.3          # seconds of sound with no gap at all in it (speech rests every ~0.9s)
TAKE_VARY_RUN = 0.45    # ... and how flat it has to be alongside that
TAKE_VARY = 0.20        # flat on its own
TAKE_VARY_ZC = 0.60
TAKE_ZC = 0.035         # no consonants
TAKE_ZC_SOFT = 0.075    # the second opinion for the two rules above


def read_wav(path):
    """(mono float32 samples, sample rate) from any WAV this app can produce.

    Python's `wave` module only understands integer PCM. The cloning model
    writes 32-bit FLOAT wavs - format code 3 - and `wave` raises "unknown
    format: 3" on those, which is exactly what made the take checker reject
    every single line of a render and regenerate all of them three times over.
    So the RIFF chunks are walked here instead.
    """
    import numpy as np
    with open(path, "rb") as fh:
        raw = fh.read()
    if len(raw) < 44 or raw[:4] != b"RIFF" or raw[8:12] != b"WAVE":
        raise ValueError("not a WAV file")
    fmt = bits = ch = sr = None
    data = None
    i = 12
    while i + 8 <= len(raw):
        cid, size = raw[i:i + 4], int.from_bytes(raw[i + 4:i + 8], "little")
        body = raw[i + 8:i + 8 + size]
        if cid == b"fmt ":
            fmt, ch, sr = (int.from_bytes(body[0:2], "little"),
                           int.from_bytes(body[2:4], "little"),
                           int.from_bytes(body[4:8], "little"))
            bits = int.from_bytes(body[14:16], "little")
            if fmt == 0xFFFE and len(body) >= 26:      # WAVE_FORMAT_EXTENSIBLE
                fmt = int.from_bytes(body[24:26], "little")
        elif cid == b"data":
            data = body
        i += 8 + size + (size & 1)                     # chunks are word-aligned
    if data is None or not fmt:
        raise ValueError("no audio in the file")
    if fmt == 3:                                       # IEEE float
        a = np.frombuffer(data, np.float32 if bits == 32 else np.float64)
        a = a.astype(np.float32)
    elif fmt == 1 and bits == 16:
        a = np.frombuffer(data, np.int16).astype(np.float32) / 32768.0
    elif fmt == 1 and bits == 32:
        a = np.frombuffer(data, np.int32).astype(np.float32) / 2147483648.0
    elif fmt == 1 and bits == 8:                       # 8-bit PCM is unsigned
        a = (np.frombuffer(data, np.uint8).astype(np.float32) - 128) / 128.0
    else:
        raise ValueError(f"format {fmt} at {bits} bits is not one I read")
    if ch and ch > 1:
        a = a[:len(a) // ch * ch].reshape(-1, ch).mean(1)
    return a.astype(np.float32), sr or 22050


def take_check(path, text):
    """Is this a usable take? Returns (ok, score, why). Higher score is better."""
    import numpy as np
    try:
        a, sr = read_wav(path)
    except Exception as e:
        # A file this cannot read is a fault in the CHECKER, not in the take,
        # and throwing a good clip away over it is far worse than keeping a bad
        # one. So an unreadable file passes, and says so once.
        return True, 0.0, f"(not checked: {e})"
    if len(a) < sr * 0.15:
        return False, -8.0, "empty"
    dur = len(a) / sr

    hop = max(1, int(sr * 0.02))
    env = np.array([np.sqrt((a[i:i + hop] ** 2).mean())
                    for i in range(0, len(a) - hop, hop)])
    if not len(env) or env.max() <= 0:
        return False, -8.0, "silent"
    thr = max(0.015, 0.15 * env.max())
    loud = env > thr
    # the longest stretch with no gap in it at all
    run = best = 0
    for v in loud:
        run = run + 1 if v else 0
        best = max(best, run)
    longest = best * 0.02
    live = env[loud]
    vary = float(live.std() / max(1e-9, live.mean())) if len(live) else 0.0
    zc = float(np.mean(np.abs(np.diff(np.sign(a))) > 0))

    # What this line should roughly take to say. Fitted against 48 real clips
    # from a finished render: by syllables of the spoken form it is out by
    # 0.34s on average against 0.53s by word count, and 0.84s at worst against
    # 1.87s. The lines it rescues are the ones carrying figures, which are
    # exactly the lines a script like this is built on.
    words = max(1, len(str(text).split()))
    syl = sum(syllables(w) for x in str(text).split() for w in spoken_as(x).split())
    want = max(0.45, syl * 0.20 + 0.69)

    # Every rule needs two signals to agree before it throws a take away. One
    # weak reading on its own is normal - a quiet line, a whispered line, a line
    # that is mostly vowels. A stuck take is quiet AND monotone AND consonant-free
    # at the same time, which ordinary speech never manages.
    why = []
    if longest > TAKE_RUN and vary < TAKE_VARY_RUN and zc < TAKE_ZC_SOFT:
        why.append(f"droning ({longest:.1f}s unbroken, variation {vary:.2f})")
    if vary < TAKE_VARY and zc < TAKE_ZC_SOFT:
        why.append(f"flat (variation {vary:.2f})")
    if zc < TAKE_ZC and vary < TAKE_VARY_ZC:
        why.append(f"no consonants (zero-crossing {zc:.3f})")
    if dur > want * 1.9:
        why.append(f"far too long ({dur:.1f}s for {words} words)")
    if dur < want * 0.32:
        why.append(f"cut short ({dur:.1f}s for {words} words)")

    # A single number, so the best of several tries can be kept.
    #
    # The length term is a PLATEAU, not a peak. Scoring by distance from the
    # expected length meant that for a one-word line the loop preferred
    # whichever take was closest to it - so a crisp "Gone." lost to a longer
    # one with a breath or an artefact on the end, and the retry actively
    # selected the damaged take. Anything in a sensible range now scores the
    # same, and only real outliers are punished. Running long is punished
    # harder than running short, because a clip that overruns is usually
    # padding and a clip that undershoots is usually just crisp.
    over = max(0.0, dur - want * 1.15)
    under = max(0.0, want * 0.65 - dur)
    score = (min(vary, 1.2) * 2.0 + min(zc, 0.16) * 6.0
             - max(0.0, longest - 1.6)
             - (over * 1.5 + under) / max(1.0, want))
    return (not why), score, "; ".join(why)


def _speak(line):
    """The line as the voice should hear it. Falls back to the raw text if the
    normaliser is missing, because a pronunciation nicety is never worth
    failing a render over."""
    try:
        import speak
        return speak.spoken(line)
    except Exception:
        return line


# ---------------------------------------------------------- beats in a line
# "Off. Like a light." is two clips with a breath between them, not one
# sentence run together. A line with more than one sentence in it, where one
# of them is short, is spoken in parts and joined with a gap - a longer gap in
# front of the short one, because the short one is the punch.
_SENT = re.compile(r'(?<=[.!?])\s+(?=[A-Z"\'(])')


def line_parts(text):
    """The sentences of a line worth speaking separately, or [text]."""
    t = str(text or '').strip()
    parts = [p.strip() for p in _SENT.split(t) if p.strip()]
    if len(parts) < 2:
        return [t]
    words = [len(p.split()) for p in parts]
    if sum(words) < 4 or (min(words) > 5 and len(parts) < 3):
        return [t]
    # a fragment of one word rides with its neighbour ("No. Not now." keeps
    # "No." on its own; "Dr. Smith" never got here because speak.py ate the dot)
    merged = [parts[0]]
    for p in parts[1:]:
        if len(merged[-1].split()) <= 1 and len(p.split()) <= 1:
            merged[-1] += ' ' + p
        else:
            merged.append(p)
    return merged if len(merged) > 1 else [t]


def part_gap(prev, nxt):
    """Seconds of air between two parts of a line."""
    n = len(str(nxt).split())
    g = 0.30
    if n <= 4:
        g = 0.46                       # a short sentence lands after a beat
    if str(prev).rstrip().endswith('?'):
        g += 0.08
    return g


def join_parts(paths, out, gaps):
    """Concatenate clips with silence between them, keeping the format."""
    import numpy as np
    import wave as _w
    audio, sr = [], None
    for k, p in enumerate(paths):
        a, r = read_wav(p)
        sr = sr or r
        if r != sr:
            # resample crudely by index; the model never does this in practice
            idx = (np.arange(int(len(a) * sr / r)) * r / sr).astype(int)
            a = a[np.minimum(idx, len(a) - 1)]
        if k:
            audio.append(np.zeros(int(sr * gaps[k - 1]), np.float32))
        audio.append(a.astype(np.float32))
    y = np.concatenate(audio) if audio else np.zeros(1, np.float32)
    y = np.clip(y, -1, 1)
    with _w.open(out, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr or 24000)
        w.writeframes((y * 32767).astype('<i2').tobytes())


def beat_mood(b):
    """The mood the voice should carry for this beat: the speaker's, or
    whoever is on screen while the narrator talks."""
    sp = str(b.get('speaker') or '').lower()
    for c in (b.get('chars') or []):
        if str(c[0]).lower() == sp and len(c) > 3:
            return str(c[3]).lower()
    chars = b.get('chars') or []
    if chars and len(chars[0]) > 3:
        return str(chars[0][3]).lower()
    return None


# ------------------------------------------------------------- built-in voices
# Kokoro-82M (Apache 2.0): a small, fast, very stable text-to-speech model with
# native American and British English voices. It does not clone and it does not
# hallucinate; it is the voice to reach for when the person at the keyboard has
# an accent the channel should not have, or before anything has been recorded.
# `pip install kokoro soundfile` (tools\install_kokoro.bat); the model (~330 MB)
# downloads on first use and is then offline.
def kokoro_python():
    """The interpreter that can import kokoro: the voice env, or this one."""
    cands = [os.path.join(CLONE_ENV, "Scripts", "python.exe"), os.path.join(CLONE_ENV, "bin", "python"), sys.executable]
    for py in cands:
        if not os.path.exists(py):
            continue
        try:
            r = subprocess.run([py, "-c", "import kokoro"], capture_output=True, timeout=120)
            if r.returncode == 0:
                return py
        except Exception:
            pass
    return None


_KOKORO_PY = [False]


def kokoro_status():
    if _KOKORO_PY[0] is False:
        _KOKORO_PY[0] = kokoro_python()
    if _KOKORO_PY[0]:
        return {"ready": True, "message": "built-in voices ready"}
    return {"ready": False,
            "message": "the built-in voices are not installed - run tools\\install_kokoro.bat once "
                       "(it adds Kokoro to the voice environment; about 400 MB)"}


def kokoro_batch(jobs, voice, on_log=None):
    """Speak a list of {text, out, speed} in one worker run (one model load)."""
    st = kokoro_status()
    if not st["ready"]:
        raise SystemExit("\nSetup problem:\n  - " + st["message"] + "\n")
    fd, jpath = tempfile.mkstemp(suffix=".json", prefix="kokoro_")
    os.close(fd)
    with open(jpath, "w", encoding="utf-8") as fh:
        json.dump({"voice": voice, "jobs": [{"text": j["text"], "out": os.path.abspath(j["out"]), "speed": j.get("speed", 1.0)} for j in jobs]}, fh)
    worker = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kokoro_worker.py")
    r = subprocess.run([_KOKORO_PY[0], worker, jpath], capture_output=True, text=True)
    try:
        os.remove(jpath)
    except OSError:
        pass
    if r.returncode != 0:
        tail = (r.stderr or r.stdout or "").strip().splitlines()[-6:]
        raise SystemExit("\nThe built-in voice failed:\n  " + "\n  ".join(tail) + "\n")
    if on_log and r.stdout.strip():
        for ln in r.stdout.strip().splitlines()[-3:]:
            on_log(ln)


# the mood, for a voice with one dial: how fast it goes
# ...and a second dial it did not have: pitch. A tired line sits a little
# lower, a shocked one a little higher, the way a voice actually moves.
# Small on purpose: past about 4% the formants go with it and it stops
# being the same person.
KOKORO_PITCH = {'tired': 0.975, 'exhausted': 0.97, 'sad': 0.975, 'bored': 0.985, 'sleep': 0.965, 'dazed': 0.98,
                'shock': 1.03, 'panic': 1.04, 'yell': 1.035, 'angry': 1.02, 'manic': 1.04, 'scared': 1.03,
                'strain': 1.015, 'wired': 1.03, 'happy': 1.015, 'laugh': 1.02, 'confused': 1.01}
KOKORO_GAIN = {'tired': -1.5, 'exhausted': -2.0, 'sad': -1.5, 'sleep': -2.5, 'shock': 1.5, 'panic': 2.0,
               'yell': 2.5, 'angry': 2.0, 'manic': 1.5, 'scared': 1.0}


def mood_shift(mood):
    """Pitch factor for a built-in voice in this mood (1.0 = as is)."""
    return KOKORO_PITCH.get(str(mood or '').lower(), 1.0)


def mood_gain(mood):
    """dB for a built-in voice in this mood (0 = as is)."""
    return KOKORO_GAIN.get(str(mood or '').lower(), 0.0)


def _wobble(text):
    """A per-line nudge to the speed, +/-1.5%, fixed by the words: forty
    sentences read at one identical rate is the other big synthetic tell."""
    import hashlib
    h = int(hashlib.sha1(" ".join(str(text).split()).encode("utf-8")).hexdigest()[:6], 16)
    return 1.0 + ((h % 1000) / 1000.0 - 0.5) * 0.03


KOKORO_SPEED = {'tired': 0.92, 'exhausted': 0.9, 'sad': 0.93, 'bored': 0.95, 'sleep': 0.88, 'dazed': 0.94,
                'shock': 1.06, 'panic': 1.1, 'yell': 1.06, 'angry': 1.05, 'manic': 1.1, 'scared': 1.04,
                'strain': 1.02, 'wired': 1.06, 'happy': 1.03, 'laugh': 1.04, 'focused': 1.0, 'neutral': 1.0}


def pregenerate_kokoro(jobs, voice, on_log=None, pace=1.0):
    """Speak every line of one built-in voice, cached like the cloned ones."""
    say = on_log or (lambda m: print("      " + m, flush=True))
    cdir = os.path.join(custom_dir(), "..", "kokoro", "cache")
    os.makedirs(cdir, exist_ok=True)
    key_ref = os.path.join(cdir, "..", "voice.txt")
    todo = []
    hits = 0
    for j in jobs:
        speed = round(KOKORO_SPEED.get(str(j.get("mood") or "").lower(), 1.0) * (1.0 + (0.02 if "!" in j["text"] else 0.0)) * float(pace or 1.0) * _wobble(j["text"]), 3)
        j["speed"] = speed
        import hashlib
        h = hashlib.sha1(("kokoro1|%s|%s|%s" % (voice, " ".join(j["text"].split()), speed)).encode("utf-8")).hexdigest()
        cached = os.path.join(cdir, h + ".wav")
        if os.path.exists(cached) and os.path.getsize(cached) > 44:
            os.makedirs(os.path.dirname(os.path.abspath(j["out"])) or ".", exist_ok=True)
            shutil.copyfile(cached, j["out"])
            os.utime(cached, None)
            hits += 1
        else:
            j["_cache"] = cached
            todo.append(j)
    if not todo:
        say(f"{voice}: {len(jobs)} lines, all already spoken")
        return
    say(f"speaking {len(todo)} line{'' if len(todo) == 1 else 's'} in the built-in voice {voice!r}"
        + (f" ({hits} reused)" if hits else "") + " ...")
    kokoro_batch(todo, voice, on_log)
    for j in todo:
        try:
            if os.path.exists(j["out"]):
                shutil.copyfile(j["out"], j["_cache"])
        except OSError:
            pass


# ---------------------------------------------------------------- ElevenLabs
# A paid voice with real acting in it. VOICE: narrator | eleven:Adam  (a voice
# from your ElevenLabs library, by name or by voice id). The key comes from
# the ELEVENLABS_API_KEY environment variable or video_maker\eleven_key.txt.
# Every line is cached under voices\eleven\cache so a re-render of a script
# costs nothing; only NEW or changed lines are charged.
ELEVEN_MODELS = {"v2": "eleven_multilingual_v2", "v3": "eleven_v3", "turbo": "eleven_turbo_v2_5", "flash": "eleven_flash_v2_5"}
# the mood of a line moves the voice settings: less stable = more expressive
ELEVEN_MOOD = {
    "neutral": (0.50, 0.80, 0.35), "happy": (0.40, 0.80, 0.55), "shock": (0.30, 0.75, 0.65), "panic": (0.25, 0.75, 0.75),
    "sad": (0.60, 0.85, 0.30), "tired": (0.65, 0.85, 0.20), "exhausted": (0.70, 0.85, 0.15), "angry": (0.30, 0.75, 0.70),
    "wired": (0.35, 0.80, 0.60), "dazed": (0.65, 0.80, 0.25), "strain": (0.40, 0.80, 0.50), "smug": (0.45, 0.80, 0.45),
    "bored": (0.70, 0.85, 0.15), "sleep": (0.75, 0.85, 0.10),
}


def eleven_key():
    k = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if k:
        return k
    for fp in (os.path.join(ROOT, "eleven_key.txt"), os.path.join(ROOT, "voices", "eleven_key.txt")):
        if os.path.exists(fp):
            k = open(fp, encoding="utf-8").read().strip().splitlines()
            k = [x.strip() for x in k if x.strip() and not x.startswith("#")]
            if k:
                return k[0]
    return ""


def _eleven_call(path, method="GET", payload=None, key=None, raw=False):
    import urllib.request
    import urllib.error
    key = key or eleven_key()
    if not key:
        raise SystemExit("\nERROR: no ElevenLabs key. Put it in video_maker\\eleven_key.txt (one line) or set ELEVENLABS_API_KEY.\n")
    req = urllib.request.Request("https://api.elevenlabs.io" + path, method=method)
    req.add_header("xi-api-key", key)
    req.add_header("accept", "audio/mpeg" if raw else "application/json")
    data = None
    if payload is not None:
        req.add_header("content-type", "application/json")
        data = json.dumps(payload).encode("utf-8")
    try:
        with urllib.request.urlopen(req, data, timeout=120) as r:
            body = r.read()
    except urllib.error.HTTPError as e:
        msg = e.read().decode("utf-8", "replace")[:600]
        raise SystemExit(f"\nERROR: ElevenLabs said {e.code} for {path}:\n{msg}\n")
    return body if raw else json.loads(body.decode("utf-8"))


_ELEVEN_VOICES = {}
# ElevenLabs default voices (usable by id from any account)
ELEVEN_DEFAULT_IDS = {
    "eric": "cjVigY5qzO86Huf0OWal", "brian": "nPczCjzI2devNBz1zQrb", "bill": "pqHfZKP75CvOlQylNhV4",
    "george": "JBFqnCBsd6RMkjVDRZzb", "daniel": "onwK4e9ZLuTAKqWW03F9", "adam": "pNInz6obpgDQGcFmaJgB",
    "john doe": "EiNlNiXeDU1pqqOPrYMO",
}


def eleven_voices():
    """{name.lower(): voice_id} for the voices in the account (library + premade)."""
    if not _ELEVEN_VOICES:
        js = _eleven_call("/v1/voices")
        for v in js.get("voices", []):
            _ELEVEN_VOICES[str(v.get("name", "")).strip().lower()] = v.get("voice_id")
            _ELEVEN_VOICES[str(v.get("voice_id", ""))] = v.get("voice_id")
    return _ELEVEN_VOICES


def eleven_resolve(spec):
    """'eleven:Adam' / 'eleven:v3:Adam' / 'eleven:<voice_id>' -> (voice_id, model_id, shown name)."""
    s_ = str(spec or "")
    if s_.lower().startswith("eleven:"):
        s_ = s_[7:]
    model = ELEVEN_MODELS["v2"]
    for tag, mid in ELEVEN_MODELS.items():
        if s_.lower().startswith(tag + ":"):
            model = mid
            s_ = s_[len(tag) + 1:]
            break
    name = s_.strip()
    voices = eleven_voices()
    vid = voices.get(name.lower()) or voices.get(name)
    if not vid:
        # "Christopher" finds "Christopher - Smooth, Deep and Engaging"
        cands = sorted({v for k, v in voices.items() if k.startswith(name.lower()) or k.split(" - ")[0].strip() == name.lower()})
        if len(cands) == 1:
            vid = cands[0]
        elif len(cands) > 1:
            raise SystemExit(f"\nERROR: several ElevenLabs voices match {name!r}; use the full name or the voice id.\n")
    if not vid:
        # ElevenLabs' own default voices answer to their id whether or not
        # they are in My Voices, so eleven:Eric works without adding Eric.
        vid = ELEVEN_DEFAULT_IDS.get(name.lower())
    if not vid and re.fullmatch(r"[A-Za-z0-9]{20}", name):
        # a voice id that is not in My Voices (a default or library voice):
        # ElevenLabs speaks it anyway, so use it as it is.
        vid = name
    if not vid:
        have = sorted(k for k in voices if not re.fullmatch(r"[A-Za-z0-9]{15,}", k))
        raise SystemExit(f"\nERROR: ElevenLabs has no voice called {name!r} in your account.\n  You have: {', '.join(have)}\n"
                         f"  Add a voice to My Voices on elevenlabs.io, or use its voice id.\n")
    return vid, model, name


def pregenerate_eleven(jobs, voice, on_log=None, pace=1.0):
    """Speak every line of one ElevenLabs voice, cached by text + settings."""
    import hashlib
    say = on_log or (lambda m: print("      " + m, flush=True))
    vid, model, shown = eleven_resolve(voice)
    if ELEVEN_CONTINUOUS and model != ELEVEN_MODELS["v3"] and jobs:
        return _eleven_chunked(jobs, vid, model, shown, pace, say)
    cdir = os.path.join(ROOT, "voices", "eleven", "cache")
    os.makedirs(cdir, exist_ok=True)
    todo, hits = [], 0
    for j in jobs:
        mood = str(j.get("mood") or "neutral").lower()
        stab, sim, style = ELEVEN_MOOD.get(mood, ELEVEN_MOOD["neutral"])
        speed = round(min(1.2, max(0.7, KOKORO_SPEED.get(mood, 1.0) * float(pace or 1.0))), 2)
        settings = {"stability": stab, "similarity_boost": sim, "style": style, "use_speaker_boost": True}
        if model != ELEVEN_MODELS["v3"]:
            settings["speed"] = speed
        else:
            settings = {"stability": 0.5 if stab > 0.4 else 0.0}       # v3 takes only creative/natural/robust
        j["_settings"] = settings
        ctx = "" if model == ELEVEN_MODELS["v3"] else "|%s|%s" % (" ".join(str(j.get("prev") or "").split()), " ".join(str(j.get("next") or "").split()))
        h = hashlib.sha1(("eleven1|%s|%s|%s|%s%s" % (vid, model, " ".join(j["text"].split()), json.dumps(settings, sort_keys=True), ctx)).encode("utf-8")).hexdigest()
        cached = os.path.join(cdir, h + ".wav")
        if os.path.exists(cached) and os.path.getsize(cached) > 44:
            os.makedirs(os.path.dirname(os.path.abspath(j["out"])) or ".", exist_ok=True)
            shutil.copyfile(cached, j["out"])
            os.utime(cached, None)
            hits += 1
        else:
            j["_cache"] = cached
            todo.append(j)
    if not todo:
        say(f"ElevenLabs {shown}: {len(jobs)} lines, all already spoken (no credits used)")
        return
    chars = sum(len(j["text"]) for j in todo)
    # ---- credit guard: never spend more than one video's worth in a render,
    # and never more than the account has left. ELEVEN_MAX_CHARS raises the cap.
    cap = int(os.environ.get("ELEVEN_MAX_CHARS", "15000"))
    if chars > cap:
        raise SystemExit(f"\nSTOPPED: this render would spend about {chars} ElevenLabs characters on {len(todo)} new lines, "
                         f"more than the {cap} cap.\n  If that is what you want, set ELEVEN_MAX_CHARS={chars} and run again.\n")
    left = None
    try:
        sub = _eleven_call("/v1/user/subscription")
        left = int(sub.get("character_limit", 0)) - int(sub.get("character_count", 0))
    except SystemExit:
        pass                                   # the key has no User access: skip the balance check
    if left is not None and chars > left:
        raise SystemExit(f"\nSTOPPED: this render needs about {chars} ElevenLabs characters but only {left} are left this month.\n")
    say(f"ElevenLabs {shown} ({model}): speaking {len(todo)} line{'' if len(todo) == 1 else 's'}, about {chars} characters of credit"
        + (f" ({hits} reused)" if hits else "") + (f", {left} left this month" if left is not None else "") + " ...")
    for n, j in enumerate(todo, 1):
        body = {"text": j["text"], "model_id": model, "voice_settings": j["_settings"]}
        if model != ELEVEN_MODELS["v3"]:
            # the lines either side: the reading flows from one line into the next
            if j.get("prev"):
                body["previous_text"] = j["prev"]
            if j.get("next"):
                body["next_text"] = j["next"]
        mp3 = _eleven_call(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", "POST", body, raw=True)
        tmp = j["_cache"] + ".mp3"
        with open(tmp, "wb") as f:
            f.write(mp3)
        run_ffmpeg(["-y", "-loglevel", "error", "-i", tmp, "-ar", "44100", "-ac", "1", j["_cache"]], "ElevenLabs mp3 -> wav")
        try:
            os.remove(tmp)
        except OSError:
            pass
        os.makedirs(os.path.dirname(os.path.abspath(j["out"])) or ".", exist_ok=True)
        shutil.copyfile(j["_cache"], j["out"])
        if n % 10 == 0 or n == len(todo):
            say(f"  {n}/{len(todo)}")


def pregenerate_clones(beats, voices, raw_for=None, on_log=None):
    """Speak every line up front, one model load for the whole render.

    The renderers walk beats one at a time, but the cloning model costs ~40s to
    load - so every line is generated in a single batch before the per-beat loop
    starts, and that loop just finds the files already there. Anything already
    in the cache never reaches the model at all.
    """
    say = on_log or (lambda m: print("      " + m, flush=True))
    raw_for = raw_for or (lambda i: os.path.join("audio", f"r_{i}.wav"))
    by_voice = {}
    compose = []             # (final out, [part outs], [gaps]) for lines said in pieces
    for b in beats:
        sp, line = b.get("speaker"), b.get("line")
        if not (sp and line):
            continue
        v = voices.get(sp) or {}
        if v.get("engine") not in ("clone", "kokoro", "eleven"):
            continue
        # What the model hears is not what the script says: 1848 becomes
        # "eighteen forty-eight" before it ever reaches the voice. See speak.py.
        # The cache key follows the SPOKEN text, so a line with no numbers in
        # it keeps every clip it already had and only the ones that really
        # change get re-generated.
        parts = line_parts(line)
        if v.get("engine") == "eleven":
            parts = [line]      # ElevenLabs reads a whole line naturally; glued takes clip each ending
        mood = beat_mood(b)
        if len(parts) == 1:
            by_voice.setdefault(sp, []).append(
                {"text": _speak(line), "out": raw_for(b["id"]), "mood": mood})
        else:
            # spoken in pieces, joined below once every piece is clean
            outs = [raw_for(b["id"]) + f".p{k}.wav" for k in range(len(parts))]
            for k, ptxt in enumerate(parts):
                by_voice.setdefault(sp, []).append(
                    {"text": _speak(ptxt), "out": outs[k], "mood": mood})
            compose.append((raw_for(b["id"]), outs,
                            [part_gap(parts[k], parts[k + 1]) for k in range(len(parts) - 1)]))

    for sp, jobs in by_voice.items():
        if (voices.get(sp) or {}).get("engine") == "eleven":
            for k, j in enumerate(jobs):
                j["prev"] = jobs[k - 1]["text"] if k else ""
                j["next"] = jobs[k + 1]["text"] if k + 1 < len(jobs) else ""
    hits = misses = 0
    for sp, jobs in list(by_voice.items()):
        v = voices[sp]
        if v.get("engine") == "kokoro":
            pregenerate_kokoro(jobs, v.get("voice") or "am_michael", on_log, pace=float(v.get("pace") or 1.0))
            by_voice.pop(sp)
            continue
        if v.get("engine") == "eleven":
            pregenerate_eleven(jobs, v.get("voice") or "", on_log, pace=float(v.get("pace") or 1.0))
            by_voice.pop(sp)
            continue
        ref = v.get("ref") or ""
        if not os.path.isabs(ref):
            ref = os.path.join(ROOT, ref)
        if not os.path.exists(ref):
            raise SystemExit(
                f"\nERROR: the voice for {sp!r} points at a recording that is missing:\n"
                f"  {ref}\n  Record it again in the editor's Voices tab.\n")
        # The voice's own settings are the STARTING POINT now, not the answer.
        # Each line moves off them a little, so a script does not arrive as
        # forty sentences read at one identical setting. See line_params.
        vbase = {k: v.get(k) for k in ("exaggeration", "cfg_weight", "temperature")
                 if v.get(k) is not None}
        cdir = _cache_dir(ref)
        todo = []
        for job in jobs:
            job["ref"] = ref_for_mood(ref, job.get("mood"))
            job.update(line_params(job["text"], vbase, mood=job.get("mood")))
            # The cache key has to include the delivery, or a line would be
            # served from a take made with different settings. Only the keys
            # actually being sent go in, so with the variation off the key is
            # the one clips were already cached under and nothing is re-spoken.
            params = {k: job[k] for k in
                      ("exaggeration", "cfg_weight", "temperature")
                      if k in job}
            cached = os.path.join(cdir, _cache_key(job["ref"], job["text"], params) + ".wav")
            if os.path.exists(cached) and os.path.getsize(cached) > 44:
                os.makedirs(os.path.dirname(os.path.abspath(job["out"])) or ".",
                            exist_ok=True)
                shutil.copyfile(cached, job["out"])
                os.utime(cached, None)      # touch, so pruning drops the unused
                hits += 1
            else:
                job["_cache"] = cached
                todo.append(job)
        misses += len(todo)
        if not todo:
            say(f"{sp}: {len(jobs)} lines, all already spoken")
            continue
        say(f"cloning {len(todo)} line{'' if len(todo) == 1 else 's'} "
            f"in the voice {sp!r}"
            + (f" ({len(jobs) - len(todo)} reused)" if len(jobs) > len(todo) else "")
            + " ...")
        # the worker is shared across voices, so the model loads once per render;
        # one batch per reference clip, since a mood may have its own
        _SEND = ("text", "out", "exaggeration", "cfg_weight", "temperature")
        for ref_i in sorted(set(j["ref"] for j in todo)):
            clone_batch(ref_i, [{k: j[k] for k in _SEND if k in j} for j in todo if j["ref"] == ref_i],
                        exaggeration=v.get("exaggeration"),
                        cfg_weight=v.get("cfg_weight"), on_log=on_log)

        # Listen back. A bad take is thrown away and said again - the model is
        # random, so a second go is nearly always clean. The best of the tries
        # is what survives, even if none of them passes outright.
        bad = []
        unchecked = []
        for j in todo:
            ok, score, why = take_check(j["out"], j["text"])
            j["_score"] = score
            if why.startswith("(not checked"):
                unchecked.append(why)
            elif not ok:
                j["_why"] = why
                bad.append(j)
        if unchecked:
            # Silence here once cost a whole render: the checker could not read
            # the model's float wavs, called every line bad, and regenerated the
            # lot three times over. If it ever cannot judge a take again, say so.
            say(f"note: {len(unchecked)} clip{'' if len(unchecked) == 1 else 's'} "
                f"could not be listened back to, so they were kept as they are "
                f"{unchecked[0]}")
        for attempt in range(2, TAKE_TRIES + 1):
            if not bad:
                break
            say(f"{len(bad)} line{'' if len(bad) == 1 else 's'} came out wrong "
                f"({bad[0]['_why']}) - saying "
                f"{'it' if len(bad) == 1 else 'them'} again (try {attempt}) ...")
            for j in bad:
                j["_tmp"] = j["out"] + f".try{attempt}.wav"
            # A retry asks for a DIFFERENT delivery. Saying it again at the
            # identical settings is asking the model to make the same mistake
            # a second time.
            for ref_i in sorted(set(j["ref"] for j in bad)):
                clone_batch(ref_i, [dict(line_params(j["text"], vbase, take=attempt, mood=j.get("mood")),
                                         text=j["text"], out=j["_tmp"]) for j in bad if j["ref"] == ref_i],
                            exaggeration=v.get("exaggeration"),
                            cfg_weight=v.get("cfg_weight"), on_log=on_log)
            still = []
            for j in bad:
                ok, score, why = take_check(j["_tmp"], j["text"])
                if score > j["_score"]:      # keep whichever take sounds better
                    j["_score"] = score
                    try:
                        shutil.copyfile(j["_tmp"], j["out"])
                    except OSError:
                        ok = False
                    j["_good"] = ok
                    j["_why"] = why
                try:
                    os.remove(j["_tmp"])
                except OSError:
                    pass
                if not j.get("_good"):
                    still.append(j)
            bad = still
        for j in bad:
            say(f"still not clean after {TAKE_TRIES} tries ({j['_why']}) - "
                f"keeping the best one: {j['text'][:48]!r}")

        rejects = {id(j) for j in bad}
        for j in todo:                       # file the good clips for next time
            if id(j) in rejects:             # never cache a take we know is bad
                continue
            try:
                if os.path.exists(j["out"]):
                    shutil.copyfile(j["out"], j["_cache"])
            except OSError:
                pass
        prune_cache(os.path.basename(os.path.dirname(os.path.abspath(ref))))

    # lines said in pieces: put them back together with their breaths
    for final, outs, gaps in compose:
        have = [p for p in outs if os.path.exists(p)]
        if len(have) != len(outs):
            continue
        try:
            join_parts(outs, final, gaps)
        except Exception as e:
            say(f"could not join the parts of a line ({e}); using the first part")
            shutil.copyfile(outs[0], final)
        for p in outs:
            try:
                os.remove(p)
            except OSError:
                pass
    if hits and misses:
        say(f"voices: {misses} spoken, {hits} reused from the cache")
    elif hits and not misses:
        say(f"voices: all {hits} lines reused from the cache")
    if by_voice:
        _stop_server()          # free ~2GB before the renderer starts drawing
    return bool(by_voice) or bool(compose)


def fresh_audio(dirname="audio"):
    """Empty the narration folder before a render.

    Rendering twice into the same folder used to leave the previous run's clips
    behind, and anything the new script does not overwrite becomes a ghost.
    """
    import glob as _g
    os.makedirs(dirname, exist_ok=True)
    for f in _g.glob(os.path.join(dirname, "v_*.wav")) + \
             _g.glob(os.path.join(dirname, "r_*.wav")) + \
             _g.glob(os.path.join(dirname, "r_*.natural")):
        try:
            os.remove(f)
        except OSError:
            pass

# ---- voice endings fix



# ============================================================ natural takes
# ElevenLabs reads a whole passage in ONE take; the take is cut into the
# script's lines at the pauses, using the character timings ElevenLabs returns.
ELEVEN_CONTINUOUS = True
ELEVEN_CHUNK_CHARS = 900        # longer takes start to drift in pace and tone
SR_OUT = 44100


def natural_flag(raw):
    return raw + ".natural"


def is_natural(raw):
    return os.path.exists(natural_flag(raw))


def _decode_to_wav(src, dst, sr=SR_OUT):
    run_ffmpeg(["-y", "-loglevel", "error", "-i", src, "-ar", str(sr), "-ac", "1", dst],
               "ElevenLabs audio -> wav")


def _chunk_jobs(jobs):
    chunks, cur, n = [], [], 0
    for j in jobs:
        t = " ".join(j["text"].split())
        if cur and n + len(t) + 1 > ELEVEN_CHUNK_CHARS:
            chunks.append(cur)
            cur, n = [], 0
        cur.append(j)
        n += len(t) + 1
    if cur:
        chunks.append(cur)
    return chunks


def _eleven_chunked(jobs, vid, model, shown, pace, say):
    import hashlib, base64
    cdir = os.path.join(ROOT, "voices", "eleven", "cache", "takes")
    os.makedirs(cdir, exist_ok=True)
    stab, sim, style = 0.5, 0.75, 0.0         # constant and calm: style > 0.2 warbles
    speed = round(min(1.2, max(0.7, float(pace or 1.0))), 2)
    settings = {"stability": stab, "similarity_boost": sim, "style": style,
                "use_speaker_boost": True, "speed": speed}
    chunks = _chunk_jobs(jobs)
    plan, todo_chars = [], 0
    for ci, ch in enumerate(chunks):
        texts = [" ".join(j["text"].split()) for j in ch]
        full = " ".join(texts)
        prev = " ".join(" ".join(j["text"].split()) for j in chunks[ci - 1][-3:]) if ci else ""
        nxt = " ".join(" ".join(j["text"].split()) for j in chunks[ci + 1][:2]) if ci + 1 < len(chunks) else ""
        key = hashlib.sha1(("take1|%s|%s|%s|%s|%s|%s" % (vid, model, full, json.dumps(settings, sort_keys=True),
                                                        prev, nxt)).encode("utf-8")).hexdigest()
        base = os.path.join(cdir, key)
        cached = os.path.exists(base + ".wav") and os.path.exists(base + ".json")
        if not cached:
            todo_chars += len(full)
        plan.append((ch, texts, full, prev, nxt, base, cached))
    new = sum(1 for p in plan if not p[6])
    if new:
        cap = int(os.environ.get("ELEVEN_MAX_CHARS", "15000"))
        if todo_chars > cap:
            raise SystemExit(f"\nSTOPPED: this render would spend about {todo_chars} ElevenLabs characters, "
                             f"more than the {cap} cap.\n  If that is what you want, set ELEVEN_MAX_CHARS={todo_chars} and run again.\n")
        left = None
        try:
            sub = _eleven_call("/v1/user/subscription")
            left = int(sub.get("character_limit", 0)) - int(sub.get("character_count", 0))
        except SystemExit:
            pass
        if left is not None and todo_chars > left:
            raise SystemExit(f"\nSTOPPED: this render needs about {todo_chars} ElevenLabs characters but only {left} are left this month.\n")
        say(f"ElevenLabs {shown} ({model}): reading {len(jobs)} lines as {len(plan)} natural takes, "
            f"about {todo_chars} characters of credit" + (f", {left} left this month" if left is not None else "") + " ...")
    else:
        say(f"ElevenLabs {shown}: {len(jobs)} lines in {len(plan)} takes, all already recorded (no credits used)")
    done = 0
    for ch, texts, full, prev, nxt, base, cached in plan:
        if not cached:
            body = {"text": full, "model_id": model, "voice_settings": settings}
            if prev:
                body["previous_text"] = prev
            if nxt:
                body["next_text"] = nxt
            r = _eleven_call(f"/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128", "POST", body)
            mp3 = base + ".mp3"
            with open(mp3, "wb") as f:
                f.write(base64.b64decode(r["audio_base64"]))
            _decode_to_wav(mp3, base + ".wav")
            try:
                os.remove(mp3)
            except OSError:
                pass
            al = r.get("alignment") or r.get("normalized_alignment") or {}
            json.dump({"text": full, "chars": al.get("characters"),
                       "start": al.get("character_start_times_seconds"),
                       "end": al.get("character_end_times_seconds")}, open(base + ".json", "w"))
            done += 1
            say(f"  take {done}/{new}")
        _cut_take(base, texts, ch)


def _cut_take(base, texts, jobs):
    """Cut one take into its lines so that the lines, played back to back, ARE
    the take. No fades and no pasted silence: the only thing a cut decides is
    when the picture changes. Extra pause is added only inside real silence."""
    a, sr = read_wav(base + ".wav")
    meta = json.load(open(base + ".json"))
    st, en = meta.get("start") or [], meta.get("end") or []
    g = NORM_RMS / max(1e-5, _take_rms(a, sr))
    a = (a * min(8.0, max(0.125, g))).astype(np.float32)
    # bend only the peaks, over the WHOLE take, so no clip edge is touched
    k_ = 0.90
    over = np.abs(a) > k_
    if over.any():
        a[over] = np.sign(a[over]) * (k_ + (1 - k_) * np.tanh((np.abs(a[over]) - k_) / (1 - k_)))
    # ---- the two ends of the take
    # ElevenLabs sometimes begins the next breath or word right at the end of
    # a take and the file stops mid-sound. Cut back to the last real silence
    # in the final 0.6 s when the file ends on something rising out of it.
    _H = max(1, int(0.005 * sr))
    _f = a[:len(a) // _H * _H].reshape(-1, _H)
    _e = 20 * np.log10(np.sqrt((_f.astype(np.float64) ** 2).mean(1)) + 1e-9)
    if len(_e) > 20 and _e[-4:].max() > -60:
        _lo = max(0, len(_e) - int(0.6 / 0.005))
        _q = [i for i in range(_lo, len(_e) - 1) if _e[i] < -62 and _e[i + 1] < -62]
        _last_txt_end = float(en[-1]) if en else 0.0
        if _q and (_q[-1] + 2) * _H / float(sr) >= _last_txt_end - 0.25:
            a = a[:(_q[-1] + 2) * _H]
    _fo = min(len(a) // 4, int(0.015 * sr))
    if _fo > 1:
        a[-_fo:] *= np.linspace(1, 0, _fo, dtype=np.float32)
    _fi = min(len(a) // 4, int(0.010 * sr))
    if _fi > 1:
        a[:_fi] *= np.linspace(0, 1, _fi, dtype=np.float32)
    total = len(a) / float(sr)
    # 5 ms loudness envelope
    H = max(1, int(0.005 * sr))
    fr = a[:len(a) // H * H].reshape(-1, H)
    env = 20 * np.log10(np.sqrt((fr.astype(np.float64) ** 2).mean(1)) + 1e-9)
    QUIET = -55.0
    spans, pos = [], 0
    for t in texts:
        spans.append((pos, pos + len(t) - 1))
        pos += len(t) + 1

    def at(arr, i):
        return float(arr[i]) if i < len(arr) else None

    cuts, extra = [0], []
    for k in range(len(texts) - 1):
        e = at(en, spans[k][1])
        s = at(st, spans[k + 1][0])
        if e is None or s is None:
            e = s = total * (spans[k][1] + 1) / float(max(1, pos))
        lo = max(cuts[-1] / sr + 0.15, e - 0.05)
        hi = min(total - 0.05, max(s, e) + 0.15)
        f0, f1 = int(lo * sr / H), int(hi * sr / H)
        seg = env[f0:f1] if f1 > f0 else env[f0:f0 + 1]
        # longest run of real silence in the gap
        best, run, bstart = (0, None), 0, 0
        for i, v in enumerate(seg):
            if v < QUIET:
                if run == 0:
                    bstart = i
                run += 1
                if run > best[0]:
                    best = (run, bstart)
            else:
                run = 0
        gap = best[0] * H / float(sr)
        if best[1] is not None and gap >= 0.04:
            # cut at the END of the silence: the breath / next word stays whole
            c = (f0 + best[1] + best[0] - 2) * H
        else:
            c = (f0 + int(np.argmin(seg))) * H if len(seg) else int(e * sr)
            gap = 0.0
        c = int(max(cuts[-1] + int(0.15 * sr), min(len(a) - 1, c)))
        cuts.append(c)
        t_ = texts[k].rstrip()
        if t_.endswith(("...", "\u2026")):
            want = SENTENCE_PAUSE * 0.8
        elif t_.endswith((".", "!", "?", '"', "\u201d")):
            want = SENTENCE_PAUSE
        else:
            want = 0.0
        extra.append(max(0.0, want - gap) if gap >= 0.04 else 0.0)
    cuts.append(len(a))
    # the last line of the take gets a sentence pause too, less whatever
    # silence the take already ends with
    _tail = 0
    for v in env[::-1]:
        if v >= QUIET:
            break
        _tail += 1
    _lt = texts[-1].rstrip() if texts else ""
    _want = TAKE_JOIN_PAUSE if _lt.endswith((".", "!", "?", '"', "\u201d")) else \
        (TAKE_JOIN_PAUSE if _lt.endswith(("...", "\u2026")) else 0.12)
    extra.append(max(0.0, _want - _tail * H / float(sr)))
    for k, j in enumerate(jobs):
        seg = a[cuts[k]:cuts[k + 1]]
        if extra[k] > 0:
            seg = np.concatenate([seg, np.zeros(int(extra[k] * sr), np.float32)])
        os.makedirs(os.path.dirname(os.path.abspath(j["out"])) or ".", exist_ok=True)
        with wave.open(j["out"], "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((np.clip(seg, -1, 1) * 32767).astype("<i2").tobytes())
        open(natural_flag(j["out"]), "w").close()


SENTENCE_PAUSE = float(os.environ.get("VM_SENTENCE_PAUSE", "0"))
TAKE_JOIN_PAUSE = float(os.environ.get("VM_TAKE_JOIN_PAUSE", "0.3"))


def _take_rms(a, sr):
    N = max(1, int(sr * 0.02))
    fr = a[:len(a) // N * N].reshape(-1, N)
    if not len(fr):
        return float(np.sqrt((a ** 2).mean()) or 1e-5)
    r = np.sqrt((fr ** 2).mean(1))
    keep = r > max(r.max() * 0.10, 1e-5)
    return float(np.sqrt((fr[keep] ** 2).mean())) if keep.any() else float(np.sqrt((a ** 2).mean()))

# ---- natural voice patch

# ---- clean voice patch

# ---- seamless voice patch

# ---- take edges patch

# ---- continuous voice patch
