"""Breathing, cut out of the speaker's own recording.

A stretch of speech with no breathing in it is one of the strongest synthetic
tells there is, and this engine had none at all: the model does not generate
breaths, and the silence trimmer removes any that survive. Every line arrives
as pure phonation, one after another, from somebody who apparently never
inhales.

Nothing here synthesises anything. The breaths are lifted out of the reference
recording the voice was cloned from - the speaker's own lungs, in the speaker's
own room, at the speaker's own pitch - and put back in front of sentences. That
is why it costs nothing and why it cannot sound like a different person.

Finding them is the whole problem, because a breath and an /s/ are both quiet
noise. What separates them is colour and length:

    breath   0.12 - 0.45 s   centroid  350 - 2600 Hz   dark, soft, sustained
    /s/, /f/ under 0.15 s    centroid  4000 - 8000 Hz  bright and short

so the search is for something long, quiet, noisy AND dark. Measured on a real
48-second reference, that finds four clean breaths and no fricatives.
"""

import json
import os
import wave

import numpy as np

# What a breath looks like. Every one of these was measured rather than picked:
# the four breaths found in a real reference sat at 2-4% of speech level, 0.12
# to 0.20 s long, with a spectral centroid of 1250-1500 Hz.
MIN_LEN = 0.12          # shorter than this and it is a fricative
MAX_LEN = 0.45          # longer than this and it is room noise or a held sound
MAX_CENTROID = 2600     # Hz. An /s/ sits far above this.
MIN_CENTROID = 350      # below this it is a rumble, not air
MIN_FLAT = 0.06         # spectral flatness: noise is flat, a vowel is not
LOUD_LO = 0.008         # relative to speech level
LOUD_HI = 0.22


def _read(path):
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), "<i2")
        a = a.astype(np.float32) / 32768.0
        if w.getnchannels() == 2:
            a = a.reshape(-1, 2).mean(1)
    return a, sr


def _write(path, a, sr):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(np.clip(a * 32767, -32768, 32767).astype("<i2").tobytes())


def find(path):
    """Every breath in a recording, as a list of float arrays."""
    try:
        a, sr = _read(path)
    except Exception:
        return [], 22050
    if len(a) < sr:
        return [], sr

    N = max(1, int(sr * 0.01))                    # 10 ms frames
    fr = a[:len(a) // N * N].reshape(-1, N)
    if len(fr) < 8:
        return [], sr
    rms = np.sqrt((fr ** 2).mean(1))
    speech = float(np.quantile(rms, 0.92)) or 1e-6

    W = 512
    pad = np.pad(a, (0, W))
    f = np.fft.rfftfreq(W, 1.0 / sr)
    win = np.hanning(W)
    cent = np.zeros(len(fr), np.float32)
    flat = np.zeros(len(fr), np.float32)
    for i in range(len(fr)):
        S = np.abs(np.fft.rfft(pad[i * N:i * N + W] * win)) ** 2 + 1e-12
        cent[i] = (S * f).sum() / S.sum()
        flat[i] = np.exp(np.log(S).mean()) / S.mean()

    ok = ((rms > speech * LOUD_LO) & (rms < speech * LOUD_HI)
          & (cent > MIN_CENTROID) & (cent < MAX_CENTROID) & (flat > MIN_FLAT))

    out, i = [], 0
    lo, hi = int(MIN_LEN / 0.01), int(MAX_LEN / 0.01)
    while i < len(ok):
        if not ok[i]:
            i += 1
            continue
        j = i
        while j < len(ok) and ok[j]:
            j += 1
        if lo <= j - i <= hi:
            seg = a[i * N:j * N].copy()
            # ease both ends, or splicing it in leaves a click
            e = max(1, int(sr * 0.012))
            seg[:e] *= np.linspace(0, 1, e)
            seg[-e:] *= np.linspace(1, 0, e)
            out.append(seg)
        i = j
    return out, sr


def synth_bank(cache_dir, sr=22050, n=5):
    """Breaths for a voice that has no recording (the built-in ones): shaped
    noise, dark and soft, 0.18-0.4 s, rising then falling. Not a person's
    lungs, but at -30 dB under narration it reads as air being taken, which
    is what the ear is listening for. Made once, kept in cache_dir."""
    os.makedirs(cache_dir, exist_ok=True)
    idx = os.path.join(cache_dir, "breaths.json")
    try:
        meta = json.load(open(idx))
        if meta.get("src") == "synthetic":
            segs = [_read(os.path.join(cache_dir, f))[0] for f in meta["files"] if os.path.exists(os.path.join(cache_dir, f))]
            if segs:
                return segs, meta.get("sr", sr)
    except Exception:
        pass
    rng = np.random.RandomState(7)
    segs, names = [], []
    for k in range(n):
        dur = 0.18 + 0.22 * (k / max(n - 1, 1))
        m = int(sr * dur)
        white = rng.randn(m).astype(np.float32)
        # darken: a running average is a cheap low-pass; two passes for a soft top
        for _ in range(2):
            white = np.convolve(white, np.ones(9, np.float32) / 9.0, mode="same")
        # and take the rumble out with a short-window high-pass
        low = np.convolve(white, np.ones(120, np.float32) / 120.0, mode="same")
        seg = white - low
        t = np.linspace(0, 1, m).astype(np.float32)
        env = np.clip(np.sin(np.pi * t), 0, 1) ** (1.6 if k % 2 else 1.2)
        seg = seg * env
        seg = seg / (np.abs(seg).max() or 1.0) * 0.3
        nm = f"synth{k}.wav"
        _write(os.path.join(cache_dir, nm), seg.astype(np.float32), sr)
        segs.append(seg.astype(np.float32))
        names.append(nm)
    try:
        json.dump({"src": "synthetic", "sr": sr, "files": names}, open(idx, "w"))
    except Exception:
        pass
    return segs, sr


def bank(reference, cache_dir):
    """The speaker's breaths, found once and kept.

    Scanning a 48-second reference costs about a second of FFTs. Doing that per
    line, in a video with sixty of them, would be a minute of nothing.
    """
    if not reference:
        return synth_bank(cache_dir)
    os.makedirs(cache_dir, exist_ok=True)
    idx = os.path.join(cache_dir, "breaths.json")
    try:
        meta = json.load(open(idx))
        if meta.get("src") == os.path.abspath(reference) and \
                meta.get("mtime") == os.path.getmtime(reference):
            segs = []
            for n in meta["files"]:
                p = os.path.join(cache_dir, n)
                if os.path.exists(p):
                    segs.append(_read(p)[0])
            if segs:
                return segs, meta.get("sr", 22050)
    except Exception:
        pass

    segs, sr = find(reference)
    names = []
    for k, seg in enumerate(segs):
        n = f"breath{k}.wav"
        _write(os.path.join(cache_dir, n), seg, sr)
        names.append(n)
    try:
        json.dump({"src": os.path.abspath(reference),
                   "mtime": os.path.getmtime(reference),
                   "sr": sr, "files": names}, open(idx, "w"))
    except Exception:
        pass
    return segs, sr


def _resample(seg, factor):
    """Stretch or squeeze a breath. Changes its length AND its colour together,
    which is what a real breath does - a longer one is also a deeper one."""
    n = max(4, int(len(seg) * factor))
    return np.interp(np.linspace(0, len(seg) - 1, n),
                     np.arange(len(seg)), seg).astype(np.float32)


def wants_one(text, seed):
    """Should this line be breathed into?

    Not every line: somebody who inhales audibly before every three-word
    sentence sounds as wrong as somebody who never inhales at all. Long
    sentences need the air, short ones usually do not.
    """
    words = len(str(text).split())
    if words <= 2:
        chance = 0.12
    elif words <= 6:
        chance = 0.38
    elif words <= 14:
        chance = 0.62
    else:
        chance = 0.82
    return ((seed >> 3) & 1023) / 1024.0 < chance


def add(clip_path, out_path, reference, cache_dir, text="", seed=0):
    """Put a breath in front of a spoken line. Returns True if one went in."""
    try:
        segs, bsr = bank(reference, cache_dir)
        if not segs:
            return False
        a, sr = _read(clip_path)
        if len(a) < 8:
            return False
    except Exception:
        return False
    if not wants_one(text, seed):
        return False

    seg = segs[(seed >> 13) % len(segs)]
    if bsr != sr:
        seg = _resample(seg, sr / float(bsr))
    # a breath is never the same twice: vary length by up to a fifth
    seg = _resample(seg, 0.86 + (((seed >> 23) & 255) / 255.0) * 0.34)

    # Sit it at a believable level against THIS line rather than at whatever
    # level it happened to be recorded at - the clip has been through loudness
    # normalisation since, and the two no longer relate.
    speech = float(np.sqrt((a ** 2).mean())) or 1e-6
    cur = float(np.sqrt((seg ** 2).mean())) or 1e-6
    want = speech * (0.030 + (((seed >> 5) & 127) / 127.0) * 0.022)
    seg = seg * (want / cur)

    gap = int(sr * (0.045 + (((seed >> 17) & 63) / 63.0) * 0.055))
    out = np.concatenate([seg, np.zeros(gap, np.float32), a])
    _write(out_path, out, sr)
    return True
