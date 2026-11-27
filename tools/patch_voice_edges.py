"""Clean the two ends of every ElevenLabs take.

Measured on the pleasure recordings: 4 of the 11 takes END with the start of
a breath or word that ElevenLabs began (it had been told what comes next) and
then stopped mid-sound - the file's last 20-30 ms rise from -90 dB to -37 dB
and simply stop. That becomes the end of the last sentence of the take: word,
snip. Some takes also START mid-sound.

Now: the half-started sound at the end of a take is removed back to the last
real silence, both ends get a short fade, and the last sentence of a take gets
the same pause as any other sentence. No credits: same recordings.
Needs patch_voice_seamless.py first. Safe to run twice.
"""
import os, sys, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTS = os.path.join(ROOT, "vm", "tts.py")
MARK = "# ---- take edges patch"

A_OLD = "    total = len(a) / float(sr)\n    # 5 ms loudness envelope\n"
A_NEW = '''    # ---- the two ends of the take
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
'''

B_OLD = "    cuts.append(len(a))\n    extra.append(0.0)\n"
B_NEW = '''    cuts.append(len(a))
    # the last line of the take gets a sentence pause too, less whatever
    # silence the take already ends with
    _tail = 0
    for v in env[::-1]:
        if v >= QUIET:
            break
        _tail += 1
    _lt = texts[-1].rstrip() if texts else ""
    _want = SENTENCE_PAUSE if _lt.endswith((".", "!", "?", '"', "\\u201d")) else \\
        (SENTENCE_PAUSE * 0.8 if _lt.endswith(("...", "\\u2026")) else 0.0)
    extra.append(max(0.0, _want - _tail * H / float(sr)))
'''


def main():
    s = open(TTS, encoding="utf-8").read()
    if MARK in s:
        print("already patched vm/tts.py")
        return
    if "# ---- seamless voice patch" not in s:
        raise SystemExit("run tools/patch_voice_seamless.py first")
    for old in (A_OLD, B_OLD):
        if s.count(old) != 1:
            raise SystemExit("patch_voice_edges: anchor not found in vm/tts.py")
    s = s.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW) + "\n" + MARK + "\n"
    shutil.copyfile(TTS, TTS + ".before_edges")
    open(TTS, "w", encoding="utf-8", newline="\n").write(s)
    import py_compile
    py_compile.compile(TTS, doraise=True)
    print("patched vm/tts.py\nok")


if __name__ == "__main__":
    main()
