"""Natural narration + steady pictures (idempotent - safe to run twice).

VOICE ("it cuts out after every sentence", "sounds bad")
 1. ElevenLabs used to be asked for every line on its own, so every line was a
    separate recording that started fresh and stopped dead, and the engine then
    put its own silence between them. Now the narrator reads a whole passage
    (up to ~900 characters) in ONE take, the way a person reads, and the take is
    cut into lines at the natural pauses using ElevenLabs' own word timings.
    Nothing is trimmed and no extra gaps are added: the pauses you hear are the
    narrator's own.
 2. The voice was squeezed down to 22 kHz (the top of the sound - the crisp
    's', 't', breath - was thrown away). Everything now runs at 44.1 kHz.
 3. Each line was loudness-matched on its own, so levels jumped between lines
    of the same sentence. A passage is now levelled once, as a whole.

PICTURES ("things move left and right for no reason")
 4. The slow 'drift' move slid the background sideways, and the characters
    and objects slid at a different speed on top of it (parallax). Drift is now
    a pure slow zoom and nothing slides against the background.
 5. The characters' idle hip sway was 15 px - now a subtle 6 px.
"""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else "."
MARK = "# ---- natural voice patch"


def patch(path, pairs, append=""):
    s = open(path, encoding="utf-8").read()
    if MARK in s:
        print("already patched:", path)
        return
    for old, new in pairs:
        if old not in s:
            raise SystemExit("could not find the spot in %s:\n%s" % (path, old[:160]))
        s = s.replace(old, new)
    s += "\n" + append + "\n" + MARK + "\n"
    open(path, "w", encoding="utf-8").write(s)
    print("patched:", path)


CHUNKED = r'''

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
    stab, sim, style = ELEVEN_MOOD["neutral"]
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
    """Cut one take into its lines at the middle of the pause between them."""
    a, sr = read_wav(base + ".wav")
    meta = json.load(open(base + ".json"))
    st, en = meta.get("start") or [], meta.get("end") or []
    # one gain for the whole take: -18 LUFS-ish, measured on the voiced parts
    g = NORM_RMS / max(1e-5, _take_rms(a, sr))
    a = np.clip(a * min(8.0, max(0.125, g)), -1, 1)
    # where each line's characters sit in the joined text
    spans, pos = [], 0
    for t in texts:
        spans.append((pos, pos + len(t) - 1))
        pos += len(t) + 1
    total = len(a) / float(sr)

    def t_start(i):
        return float(st[i]) if i < len(st) else None

    def t_end(i):
        return float(en[i]) if i < len(en) else None
    cuts = [0.0]
    for k in range(len(texts) - 1):
        e = t_end(spans[k][1])
        s = t_start(spans[k + 1][0])
        if e is None or s is None:
            cuts.append(total * (spans[k][1] + 1) / float(max(1, pos)))
            continue
        c = (e + s) / 2.0
        c = max(c, min(s - 0.02, e + 0.06))       # never inside the last sound
        cuts.append(max(cuts[-1] + 0.05, min(total, c)))
    cuts.append(total)
    f = int(0.004 * sr)
    for k, j in enumerate(jobs):
        i0, i1 = int(cuts[k] * sr), int(cuts[k + 1] * sr)
        seg = a[i0:i1].copy()
        if len(seg) > 2 * f:
            seg[:f] *= np.linspace(0, 1, f)
            seg[-f:] *= np.linspace(1, 0, f)
        os.makedirs(os.path.dirname(os.path.abspath(j["out"])) or ".", exist_ok=True)
        with wave.open(j["out"], "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((np.clip(seg, -1, 1) * 32767).astype("<i2").tobytes())
        open(natural_flag(j["out"]), "w").close()


def _take_rms(a, sr):
    N = max(1, int(sr * 0.02))
    fr = a[:len(a) // N * N].reshape(-1, N)
    if not len(fr):
        return float(np.sqrt((a ** 2).mean()) or 1e-5)
    r = np.sqrt((fr ** 2).mean(1))
    keep = r > max(r.max() * 0.10, 1e-5)
    return float(np.sqrt((fr[keep] ** 2).mean())) if keep.any() else float(np.sqrt((a ** 2).mean()))
'''

tts = os.path.join(root, "vm", "tts.py")
patch(tts, [
    # 44.1 kHz everywhere in the voice chain
    ('pre += [f"asetrate=22050*{shift}", "aresample=22050"]',
     'pre += [f"asetrate=44100*{shift}", "aresample=44100"]'),
    ('run_ffmpeg(["-y", "-i", raw, "-ar", "22050", "-ac", "1", "-af",', 'run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af",'),
    ('run_ffmpeg(["-y", "-loglevel", "error", "-i", tmp, "-ar", "24000", "-ac", "1", j["_cache"]], "ElevenLabs mp3 -> wav")',
     'run_ffmpeg(["-y", "-loglevel", "error", "-i", tmp, "-ar", "44100", "-ac", "1", j["_cache"]], "ElevenLabs mp3 -> wav")'),
    # a natural take: no trimming, no per-line loudness, no spliced breaths
    ('''    pre.append(TRIM_SILENCE)
    pre.append("highpass=f=70")''',
     '''    _natural = os.path.exists(str(raw) + ".natural")
    if not _natural:
        pre.append(TRIM_SILENCE)
    pre.append("highpass=f=70")'''),
    ('''    ln = "loudnorm=I=-18:TP=-2:LRA=11"
    meas = subprocess.run(''',
     '''    ln = "loudnorm=I=-18:TP=-2:LRA=11"
    if _natural:
        drift = 0.0
        post = ("acompressor=threshold=-20dB:ratio=2.5:attack=10:release=200"
                f",volume={round(5.4 + float(gain_db or 0.0), 2)}dB"
                ",alimiter=limit=0.89:level=disabled")
        run_ffmpeg(["-y", "-i", raw, "-ar", "44100", "-ac", "1", "-af",
                    base + "," + post, out, "-loglevel", "error"], what)
        return
    meas = subprocess.run('''),
    # the gap after a natural line is the narrator's own pause
    ('''    floor = float(beat.get("dur", 0) or 0)
    if spoken is None:
        return floor or 2.2''',
     '''    floor = float(beat.get("dur", 0) or 0)
    if spoken is None:
        return floor or 2.2
    if beat.get("id") is not None and os.path.exists(os.path.join("audio", f"r_{beat['id']}.wav.natural")):
        return max(spoken + 0.04, 1.0, floor)'''),
    # ElevenLabs: whole passages in one take
    ('''    say = on_log or (lambda m: print("      " + m, flush=True))
    vid, model, shown = eleven_resolve(voice)
    cdir = os.path.join(ROOT, "voices", "eleven", "cache")''',
     '''    say = on_log or (lambda m: print("      " + m, flush=True))
    vid, model, shown = eleven_resolve(voice)
    if ELEVEN_CONTINUOUS and model != ELEVEN_MODELS["v3"] and jobs:
        return _eleven_chunked(jobs, vid, model, shown, pace, say)
    cdir = os.path.join(ROOT, "voices", "eleven", "cache")'''),
    # stale markers go with the stale clips
    ('''    for f in _g.glob(os.path.join(dirname, "v_*.wav")) + \\
             _g.glob(os.path.join(dirname, "r_*.wav")):''',
     '''    for f in _g.glob(os.path.join(dirname, "v_*.wav")) + \\
             _g.glob(os.path.join(dirname, "r_*.wav")) + \\
             _g.glob(os.path.join(dirname, "r_*.natural")):'''),
], append=CHUNKED)

aud = os.path.join(root, "vm", "style_sketch", "audio.py")
patch(aud, [
    ("SR = 22050", "SR = 44100            # was 22050: the top of the voice was thrown away"),
    ("import sounds as _snd                                          # noqa: E402",
     "import sounds as _snd                                          # noqa: E402\n_snd.SR = SR"),
    ('''        place(voice, a, starts[b['id']] + tts.line_gap(b.get('line'), 0.20,
                                                       0.07, 'lead'), 1.0)''',
     '''        _lead = 0.0 if os.path.exists(f"audio/r_{b['id']}.wav.natural") else \\
            tts.line_gap(b.get('line'), 0.20, 0.07, 'lead')
        if w.getframerate() != SR:         # an old clip at another rate
            a = np.interp(np.arange(0, len(a), w.getframerate() / float(SR)), np.arange(len(a)), a).astype(np.float32)
        place(voice, a, starts[b['id']] + _lead, 1.0)'''),
])

hz = os.path.join(root, "vm", "style_sketch", "horizontal.py")
patch(hz, [
    ("    'drift': (0.045, 0.02, 0.00),   # the old default, now with a name",
     "    'drift': (0.060, 0.00, 0.00),   # a slow zoom - no sideways slide"),
    ("PARALLAX = 0.30", "PARALLAX = 0.0     # was 0.30: the cast slid sideways against the picture"),
    ("WEIGHT_PX = 15.0", "WEIGHT_PX = 6.0"),
])
