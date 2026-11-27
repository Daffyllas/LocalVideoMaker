"""Real sound files for [sfx], and several sounds per line.

  [sfx] phone_ring            plays sounds\\...\\phone_ring.mp3 (or .wav) with the line
  [sfx] hit, heartbeat        two at once
  [sfx] hit@2.5               2.5 seconds after the line starts

A name is looked up in the sounds\\ folder first (any subfolder), then among
the built-in synthesised ones (boom, whoosh, ding, thud, chime, tick). A name
that is neither is left silent with a warning - it used to become a beep.
Files are levelled to sit strongly with the voice and never clip.
Safe to run twice.
"""
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIX = os.path.join(ROOT, "vm", "style_sketch", "audio.py")
MARK = "# ---- sound files patch"

OLD_DEF = "def sfx(key):\n    if key == 'whoosh':\n"
NEW_DEF = '''_SFX_FILES = {}
_SFX_WARNED = set()
_SFX_BUILTIN = ('whoosh', 'boom', 'ding', 'thud', 'chime', 'tick')


def _sfx_file(key):
    """A real recording called `key` anywhere under sounds\\\\, levelled, or None."""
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
                                 "run MAKE_HORROR_SOUNDS.bat (left silent)\\n" % name)
            continue
        out.append((a, delay))
    return out


def sfx(key):
    if key == 'whoosh':
'''

OLD_USE = ("    if b.get('sfx'):\n"
           "        place(spot, sfx(b['sfx']), starts[b['id']] + 0.02, 0.7)\n")
NEW_USE = ("    if b.get('sfx'):\n"
           "        for _snd_a, _snd_at in sfx_list(b['sfx']):\n"
           "            place(spot, _snd_a, starts[b['id']] + 0.02 + _snd_at, 0.7)\n")


def main():
    s = open(MIX, encoding="utf-8").read()
    if MARK in s:
        print("already patched audio.py")
        return
    for old in (OLD_DEF, OLD_USE):
        if s.count(old) != 1:
            raise SystemExit("patch_sound_files: anchor not found in audio.py")
    s = s.replace(OLD_DEF, NEW_DEF).replace(OLD_USE, NEW_USE) + "\n" + MARK + "\n"
    shutil.copyfile(MIX, MIX + ".before_sound_files")
    open(MIX, "w", encoding="utf-8", newline="\n").write(s)
    import py_compile
    py_compile.compile(MIX, doraise=True)
    print("patched audio.py\nok")


if __name__ == "__main__":
    main()
