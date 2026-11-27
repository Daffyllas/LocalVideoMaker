"""Play the ElevenLabs narration exactly as it was recorded.

Inside a take, nothing is inserted any more: no extra pause between
sentences, so a breath can never be split and the reader's own timing is kept
(his sentence gaps measured 0.07 - 0.47 s, median 0.27 s). The lines played
back to back are the recording, sample for sample.

Only where one take ends and the next begins does a short pause (0.3 s, less
whatever silence is already there) go in, because those are two recordings.
No credits: same recordings. Needs patch_voice_seamless and patch_voice_edges.
Safe to run twice.
"""
import os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TTS = os.path.join(ROOT, "vm", "tts.py")
MARK = "# ---- continuous voice patch"

SWAPS = [
    ('SENTENCE_PAUSE = float(os.environ.get("VM_SENTENCE_PAUSE", "0.6"))',
     'SENTENCE_PAUSE = float(os.environ.get("VM_SENTENCE_PAUSE", "0"))\n'
     'TAKE_JOIN_PAUSE = float(os.environ.get("VM_TAKE_JOIN_PAUSE", "0.3"))'),
    ('    _want = SENTENCE_PAUSE if _lt.endswith(',
     '    _want = TAKE_JOIN_PAUSE if _lt.endswith('),
    ('        (SENTENCE_PAUSE * 0.8 if _lt.endswith(("...", "\\u2026")) else 0.0)',
     '        (TAKE_JOIN_PAUSE if _lt.endswith(("...", "\\u2026")) else 0.12)'),
]


def main():
    s = open(TTS, encoding="utf-8").read()
    if MARK in s:
        print("already patched vm/tts.py")
        return
    if "# ---- take edges patch" not in s:
        raise SystemExit("run patch_voice_seamless.py and patch_voice_edges.py first")
    for old, new in SWAPS:
        if s.count(old) != 1:
            raise SystemExit("patch_voice_continuous: anchor not found: " + old[:50])
        s = s.replace(old, new)
    shutil.copyfile(TTS, TTS + ".before_continuous")
    open(TTS, "w", encoding="utf-8", newline="\n").write(s + "\n" + MARK + "\n")
    import py_compile
    py_compile.compile(TTS, doraise=True)
    print("patched vm/tts.py\nok")


if __name__ == "__main__":
    main()
