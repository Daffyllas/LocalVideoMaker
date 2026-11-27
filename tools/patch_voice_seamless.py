"""Seamless ElevenLabs narration.

Measured on the pleasure render: the old cutter split each take at the middle
of the gap the alignment reported. ElevenLabs often runs sentences together
("Music? Booze? Board games?" has no silence at all between the words), so
that middle point landed INSIDE the next word or its in-breath. The clip then
ended on half a "B", got 0.45 s of digital silence pasted after it, and the
next clip started on the other half. That is the "cut at the end of the
sentence".

Now:
  * the take is cut into lines WITHOUT fades and WITHOUT added silence, so the
    clips laid end to end are the original recording, sample for sample;
  * beats last exactly as long as their clip, so the clips abut;
  * extra pause after a sentence is only ever inserted inside real silence
    (below -55 dB for at least 40 ms); a breath stays attached to the line it
    belongs to, and run-on words are never split;
  * the per-clip ffmpeg filters (highpass, limiter) are gone - they restart at
    every clip and put a tick at each join;
  * the music stays down through a normal sentence pause instead of swelling
    up after every line.

Re-running a render re-uses the recordings already saved: no credits.
Safe to run twice.
"""
import os, re, sys, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTS = os.path.join(ROOT, "vm", "tts.py")
MIX = os.path.join(ROOT, "vm", "style_sketch", "audio.py")
MARK = "# ---- seamless voice patch"

NEW_CUT = '''def _cut_take(base, texts, jobs):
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
        if t_.endswith(("...", "\\u2026")):
            want = SENTENCE_PAUSE * 0.8
        elif t_.endswith((".", "!", "?", '"', "\\u201d")):
            want = SENTENCE_PAUSE
        else:
            want = 0.0
        extra.append(max(0.0, want - gap) if gap >= 0.04 else 0.0)
    cuts.append(len(a))
    extra.append(0.0)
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


SENTENCE_PAUSE = float(os.environ.get("VM_SENTENCE_PAUSE", "0.6"))


'''


def die(msg):
    raise SystemExit("patch_voice_seamless: " + msg)


def patch_tts(s):
    if MARK in s:
        return s, False
    i = s.find("def _cut_take(base, texts, jobs):")
    j = s.find("def _take_rms(a, sr):")
    if i < 0 or j < 0 or j < i:
        die("could not find _cut_take in vm/tts.py")
    s = s[:i] + NEW_CUT + s[j:]
    # polish: an ElevenLabs line is copied as it is - no filter restarts per clip
    old = ('        run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af",\n'
           '                    "highpass=f=60,alimiter=limit=0.89:level=disabled", out, "-loglevel", "error"], what)\n')
    if old not in s:
        die("could not find the natural branch of polish()")
    s = s.replace(old, '        run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", out, "-loglevel", "error"], what)\n')
    old = "        return max(spoken + 0.04, 1.0, floor)\n"
    if old not in s:
        die("could not find the natural branch of beat_duration()")
    s = s.replace(old, "        return max(spoken, floor)\n")
    return s + "\n" + MARK + "\n", True


def patch_mix(s):
    if MARK in s:
        return s, False
    old = "held = (smooth(talking, 0.30) > 1e-4).astype(np.float32)"
    if old not in s:
        die("could not find the duck hold in audio.py")
    s = s.replace(old, "held = (smooth(talking, 0.90) > 1e-4).astype(np.float32)")
    old = "def place(into, sig, t0, amp=1.0):\n    i0 = int(t0 * SR)\n"
    if old not in s:
        die("could not find place() in audio.py")
    s = s.replace(old, "def place(into, sig, t0, amp=1.0):\n    i0 = int(round(t0 * SR))\n")
    return s + "\n" + MARK + "\n", True


def main():
    for path, fn in ((TTS, patch_tts), (MIX, patch_mix)):
        src = open(path, encoding="utf-8").read()
        new, changed = fn(src)
        if changed:
            shutil.copyfile(path, path + ".before_seamless")
            open(path, "w", encoding="utf-8", newline="\n").write(new)
            print("patched", os.path.relpath(path, ROOT))
        else:
            print("already patched", os.path.relpath(path, ROOT))
    sys.path.insert(0, os.path.join(ROOT, "vm"))
    import py_compile
    py_compile.compile(TTS, doraise=True)
    py_compile.compile(MIX, doraise=True)
    print("ok")


if __name__ == "__main__":
    main()
