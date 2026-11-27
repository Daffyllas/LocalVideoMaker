#!/usr/bin/env python3
"""
Tiny video-maker: turn a plain-text script into an animated video, narrated in
a voice you recorded yourself.

Usage:
  python make_video.py --style pastel --script scripts/wardrobe.txt --out out/wardrobe

Outputs (in --out): video_16x9.mp4, video_9x16.mp4, cover_16x9.png, cover_9x16.png
"""
import argparse, io, os, sys, runpy, subprocess, importlib, shutil, time
import textwrap


def hms(secs):
    """A duration a person can read at a glance."""
    secs = int(round(secs))
    if secs < 60:
        return f"{secs}s"
    if secs < 3600:
        return f"{secs // 60}m {secs % 60:02d}s"
    return f"{secs // 3600}h {(secs % 3600) // 60:02d}m {secs % 60:02d}s"

ROOT = os.path.dirname(os.path.abspath(__file__))
# The renderer owns the real frame rate (horizontal.FPS) and every live path
# passes it explicitly. This only backs the unused encode() helper - it used to
# say 10 while the renderer drew 12, which would have made anything using it
# run a fifth slow.
FPS = 12

# style name -> art theme. There is ONE renderer. A style is that renderer
# answering different questions about line, colour and faces, which is why a
# whole new look costs one line here.
#
# There were three other renderers once - style_toon, style_pixel, style_studio.
# They each had their own copy of the audio mixer, their own frame loop, and
# they only accepted hand-written Python beat files. Every fix had to be made
# four times, and usually wasn't. They are gone.
ART = {
    "sketch": "sketch",
    "pastel": "pastel",
    "pixel":  "pixel",
    "chibi": "chibi",
    "inkline": "inkline",
}
STYLE_DIR = os.path.join(ROOT, "vm", "style_sketch")


# ---------------------------------------------------------------- environment
def add_bundled_tools_to_path():
    """Put ./tools/ffmpeg/bin on PATH so a locally downloaded ffmpeg is found even
    when make_video.py is run directly instead of through run.bat."""
    for sub in (os.path.join("tools", "ffmpeg", "bin"),
                os.path.join("tools", "ffmpeg")):
        p = os.path.join(ROOT, sub)
        if os.path.isdir(p):
            os.environ["PATH"] = p + os.pathsep + os.environ.get("PATH", "")
    # pip --user installs (where piper.exe usually lands) are often off PATH
    try:
        import sysconfig
        cands = []
        for key in (os.name + "_user", None):
            try:
                cands.append(sysconfig.get_path("scripts", key) if key
                             else sysconfig.get_path("scripts"))
            except (KeyError, ValueError):
                pass
        for d in cands:
            if d and os.path.isdir(d) and d not in os.environ.get("PATH", ""):
                os.environ["PATH"] += os.pathsep + d
    except Exception:
        pass


def preflight(voices_dir, needs_voice=True):
    """Fail early, with an explanation, instead of halfway through a render.

    `needs_voice` is False for a script with nothing spoken in it - a music
    video, a title sequence, characters dancing. Demanding a recorded voice
    for a video that will never speak is asking for a thing that cannot be
    used, and it refused perfectly valid scripts.
    """
    problems = []
    print("[0/4] checking environment")

    for exe, hint in (("ffmpeg", "install ffmpeg and add it to PATH, or let run.bat download it"),
                      ("ffprobe", "ffprobe ships with ffmpeg - install the full build")):
        if not shutil.which(exe):
            problems.append(f"  - {exe} not found ({hint})")

    import fonts
    if not fonts.check():
        problems.append("  - no usable TrueType font found (expected one in assets/fonts/)")

    # Voices are recorded, not downloaded. Both halves have to be there: the
    # engine that speaks, and at least one recording of somebody to speak as.
    import tts
    if not needs_voice:
        print("      voices     -> not needed (nothing is spoken)")
    elif needs_voice == "kokoro":
        st = tts.kokoro_status()
        if not st.get("ready"):
            problems.append("  - " + st.get("message", "built-in voices are not ready"))
        else:
            print("      voices     -> built-in (Kokoro) ready")
    else:
        st = tts.clone_status()
        if not st.get("ready"):
            problems.append("  - " + st.get("message", "voice cloning is not ready"))
        else:
            print("      cloning    -> ready")
        have = tts.recorded_voices()
        if not have:
            problems.append("  - no voices recorded yet (open edit.bat, Voices tab, "
                            "and record one - about 30 seconds of reading)")
        else:
            print(f"      voices     -> {len(have)} recorded ({', '.join(have)})")

    if problems:
        print("\nSetup problems found:\n" + "\n".join(problems) + "\n", file=sys.stderr)
        sys.exit(1)


def preflight_synfig(beats):
    """Only if the script actually asks for an animated scene.

    Checked here rather than when the beat comes up, because finding out at
    minute four of a ten-minute render that the renderer is missing is the
    same as not checking at all. If it is missing we stop - we do not export
    a video with a hole where a scene should be and let somebody find it on
    the way to publishing.
    """
    want = [b for b in (beats or []) if b.get('synfig')]
    if not want:
        return
    from synfig import adapter
    st = adapter.check()
    if not st.get('ok'):
        print("\n%d scene%s in this script are animated with Synfig, and "
              "Synfig is not available.\n" % (len(want),
                                              "" if len(want) == 1 else "s"),
              file=sys.stderr)
        print(st.get('message', ''), file=sys.stderr)
        print("\n  Nothing has been rendered. Remove the [synfig] lines to "
              "render this script\n  the usual way, or install Synfig and "
              "run it again.\n", file=sys.stderr)
        sys.exit(1)
    print("      synfig     -> %s (%s), %d animated scene%s"
          % (st['version'], st['exe'], len(want),
             "" if len(want) == 1 else "s"))


# ------------------------------------------------------- drawing, in parallel
# Frames used to be drawn one after another on a single core and written to
# disk as PNG files, which ffmpeg then read back. Two things were wrong with
# that. Drawing a frame is pure arithmetic and every other core sat idle while
# one worked. And a ten-minute video is seven thousand files and well over a
# gigabyte written and re-read, for pictures whose only purpose is to be handed
# straight to the encoder.
#
# Now the beats are dealt out to a pool of processes and the finished frames go
# down a pipe into ffmpeg in order. No files, and the drawing scales with the
# machine.
LOOK = [True]            # the look pass, as the parent sees it


def _init_worker(theme, w, h, ss, look=True):
    """Each worker gets its own copy of the renderer, set to the same look.

    `look` has to come through here rather than being set in the parent: a
    worker is a fresh process with a fresh import, so a flag flipped in the
    parent is invisible to it. The caption export hit the same wall from the
    other direction.
    """
    import horizontal
    horizontal.set_theme(theme)          # set_theme re-applies the format, so
    horizontal.set_format(w, h, ss)      # the size is set after it, not before
    horizontal.LOOK_ON[0] = bool(look)


def _draw_beat(task):
    """One beat -> its frames, already PNG-encoded.

    Encoding here rather than in the parent is deliberate: it is the second
    most expensive thing per frame, and doing it in the worker means it is
    parallel too. Level 1 compression - these live for a few milliseconds
    inside a pipe, so spending time to make them smaller is spending it twice.

    A beat marked `synfig` comes from Synfig instead, and this is the ONLY
    place in the pipeline that knows the difference. Everything downstream -
    the captions, the soundtrack, the encoder, the covers - is handed the
    same list of frames it has always been handed, which is why an animated
    beat costs no change anywhere else.
    """
    from PIL import Image
    import horizontal
    i, dur, gi, t0 = task
    b = horizontal.BEATS[i]
    out = []
    if b.get('synfig'):
        for arr in _synfig_beat(b, dur, gi, t0):
            buf = io.BytesIO()
            Image.fromarray(arr).save(buf, "PNG", compress_level=1)
            out.append(buf.getvalue())
        return out
    for arr in horizontal.render_beat(b, dur, gi, t0):
        buf = io.BytesIO()
        Image.fromarray(arr).save(buf, "PNG", compress_level=1)
        out.append(buf.getvalue())
    return out


def _synfig_beat(b, dur, gi, t0):
    """A beat drawn by Synfig, with our own captions laid back over it.

    The captions are ours on purpose. `horizontal.caption_layer` already
    draws every caption this app has ever drawn, and a second caption system
    that almost matched would be a worse outcome than no animated scenes at
    all.
    """
    import numpy as np
    from PIL import Image
    import horizontal as H
    from synfig import adapter, build
    n = max(1, int(round(dur * H.FPS)))
    text, meta = build.document(b, dur, H.OW, H.OH, H.FPS, n)
    frames, _hit = adapter.render(text, H.OW, H.OH, H.FPS, n, extra=meta)
    line, sp = b.get('line'), b.get('speaker')
    cap = b.get('captions', H.CAPTIONS)
    for k, p in enumerate(frames):
        im = Image.open(p).convert('RGBA')
        if line and sp and cap != 'none':
            t = min(1.0, (k / float(H.FPS)) / dur) if dur else 1.0
            if t * dur >= H.CAPTION_LEAD:
                im = Image.alpha_composite(
                    im, H.caption_layer(line, t, dur, b.get('id'),
                                        'pop' if cap == 'pop' else 'line', sp))
        yield np.asarray(im.convert('RGB'))


def render_encode(theme, w, h, ss, durs, audio, out_mp4, fps, jobs):
    """Draw every frame and encode straight to a file. Returns the frame count."""
    import horizontal
    horizontal.LOOK_ON[0] = bool(LOOK[0])
    # Frame boundaries come from the running soundtrack time, so the rounding
    # of one beat can never be inherited by the next. Counting each beat on its
    # own put the picture 1.8s ahead of the sound by the end of a 55-beat film.
    tasks, t = [], 0.0
    for i, b in enumerate(horizontal.BEATS):
        d = durs[str(b["id"])]
        gi = int(round(t * fps))
        tasks.append((i, d, gi, t))
        t += d

    cmd = ["ffmpeg", "-y", "-f", "image2pipe", "-framerate", str(fps), "-i", "-"]
    if audio and os.path.exists(audio):
        cmd += ["-i", audio, "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
            "-preset", "veryfast", "-movflags", "+faststart",
            out_mp4, "-loglevel", "error"]

    def run(parallel):
        n = 0
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            if parallel:
                from concurrent.futures import ProcessPoolExecutor
                with ProcessPoolExecutor(max_workers=jobs,
                                         initializer=_init_worker,
                                         initargs=(theme, w, h, ss,
                                                   LOOK[0])) as ex:
                    # map keeps the order, which is the whole game: frame 900
                    # must reach the encoder after frame 899, however the work
                    # was shared out
                    for pngs in ex.map(_draw_beat, tasks, chunksize=1):
                        for png in pngs:
                            proc.stdin.write(png)
                            n += 1
            else:
                _init_worker(theme, w, h, ss)
                for task in tasks:
                    for png in _draw_beat(task):
                        proc.stdin.write(png)
                        n += 1
        except BrokenPipeError:
            pass
        except Exception:
            proc.kill()
            proc.wait()
            raise
        finally:
            try:
                proc.stdin.close()
            except (OSError, ValueError):
                pass
        err = proc.stderr.read().decode("utf-8", "replace").strip()
        if proc.wait() != 0:
            raise SystemExit(f"\nERROR: encoding {out_mp4} failed.\n{err}\n")
        return n

    if jobs <= 1:
        return run(False)
    try:
        return run(True)
    except SystemExit:
        raise
    except Exception as e:
        # A process pool is the one thing here that can fail for reasons
        # nothing to do with this app - a frozen build, a locked-down machine,
        # an antivirus objecting to spawning children. Better to draw it slowly
        # than not at all, so start again on one core and say so.
        print(f"      (could not use several cores: {type(e).__name__}: {e})")
        print("      drawing on one core instead ...")
        try:
            os.remove(out_mp4)
        except OSError:
            pass
        return run(False)


# ---------------------------------------------------------------- encoding
def sh(cmd, what):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        err = (r.stderr or b"").decode("utf-8", "replace").strip()
        raise SystemExit(f"\nERROR: {what} failed.\n{err}\n")


def encode(frames_glob, audio, out, fps=None):
    sh(["ffmpeg", "-y", "-framerate", str(fps or FPS), "-i", frames_glob, "-i", audio,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "24", "-preset", "veryfast",
        "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
        out, "-loglevel", "error"], f"encoding {out}")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--style", default=None,
                    choices=list(ART),
                    help="art style (default: whatever the script's STYLE: line "
                         "says, or sketch)")
    ap.add_argument("--format", choices=["16x9", "9x16", "both"], default=None,
                    help="which cuts to render (default: the script's FORMAT: "
                         "line, or both)")
    ap.add_argument("--captions", choices=["on", "off", "none"],
                    help="override the script: off drops the narrator bar, "
                         "none drops all dialogue text")
    ap.add_argument("--script", required=True,
                    help="a plain-text script (.txt) or a beats .py file")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--voices", default=os.path.join(ROOT, "voices"),
                    help="folder holding custom/<name>/reference.wav recordings")
    ap.add_argument("--music", default=os.path.join(ROOT, "music"),
                    help="folder holding your own music files")
    ap.add_argument("--no-cover", action="store_true")
    ap.add_argument("--wide", choices=["1080", "720"], default="1080",
                    help="size of the 16:9 video: 1080 (1920x1080, default) or 720 (1280x720, faster)")
    ap.add_argument("--no-look", action="store_true",
                    help="turn off the look pass - the handheld drift, the "
                         "scene grade and the grain. For comparing, mostly")
    ap.add_argument("--caption-assets", action="store_true",
                    help="also write every caption out as its own "
                         "transparent PNG, with a timing manifest, so the "
                         "captions can be laid over the footage elsewhere")
    ap.add_argument("--jobs", type=int, default=None,
                    help="how many cores to draw on (default: all of them)")
    a = ap.parse_args()

    add_bundled_tools_to_path()
    if a.captions:
        os.environ["VM_CAPTIONS"] = a.captions

    script_path = os.path.abspath(a.script)
    if not os.path.exists(script_path):
        raise SystemExit(f"\nERROR: script not found: {script_path}\n")
    script_dir = os.path.dirname(script_path)
    script_mod = os.path.splitext(os.path.basename(script_path))[0]
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    voices_dir = os.path.abspath(a.voices)
    # set before the script is parsed: working out who speaks each part means
    # looking in here for recorded voices
    os.environ["VM_VOICES"] = voices_dir
    os.environ["VM_MUSIC"] = os.path.abspath(a.music)

    sys.path.insert(0, os.path.join(ROOT, "vm"))
    beats, spoken, meta = None, 1, {}  # a beats .py file: assume something is spoken
    if os.path.splitext(script_path)[1].lower() in (".txt", ".md", ".script"):
        import screenplay
        gen = os.path.join(out, "_generated_beats.py")
        try:
            beats, meta = screenplay.to_module(
                open(script_path, encoding="utf-8-sig").read(), gen)
        except screenplay.ScriptError as e:
            raise SystemExit(f"\nProblem in {os.path.basename(script_path)}:\n  {e}\n")
        for warning in meta.get("visual_warnings", []):
            print("      Visual direction: " + warning)
        spoken = sum(1 for b in beats if b.get("line"))
        print(f"      script     -> {len(beats)} beats, {spoken} spoken lines"
              f" ({', '.join(meta['speakers'])})")
        script_dir, script_mod = out, "_generated_beats"
        # the script chooses; the command line is the override, not the default
        if not a.style and meta.get("style"):
            a.style = meta["style"]
        if not a.format and meta.get("format"):
            a.format = meta["format"]

    a.style = a.style or "sketch"
    a.format = a.format or "both"
    if a.style == "inkline":
        sys.path.insert(0, STYLE_DIR)
        import inkline as _ink
        ok, why = _ink.check()
        if not ok:
            raise SystemExit("\nSetup problem:\n  - " + why + "\n")
    # Before anything renders - the workers read this when they start.
    LOOK[0] = not a.no_look
    wide = a.format in ("16x9", "both")
    tall = a.format in ("9x16", "both")
    theme = ART[a.style]
    style_dir = STYLE_DIR
    os.environ["VM_THEME"] = theme
    print(f"      style      -> {a.style}")
    print(f"      format     -> {a.format}"
          + ("" if a.format == "both" else "  (skipping the other cut)"))

    _vm = (meta.get("voice_map") if beats is not None else None) or {}
    _all_builtin = bool(_vm) and all(str(v).startswith("kokoro:") for v in _vm.values())
    preflight(voices_dir, needs_voice=("kokoro" if _all_builtin else spoken > 0))
    if _vm and not _all_builtin and any(str(v).startswith("kokoro:") for v in _vm.values()):
        _st = __import__("tts").kokoro_status()
        if not _st.get("ready"):
            raise SystemExit("\nSetup problem:\n  - " + _st["message"] + "\n")
    preflight_synfig(beats)

    os.environ["VM_SCRIPT"] = script_mod
    os.environ["VM_COLOUR"] = str((meta or {}).get("colour") or "paper")   # COLOUR: vivid, read by inkline at import
    for p in (script_dir, style_dir):
        sys.path.insert(0, p)

    os.chdir(out)

    usermod = importlib.import_module(script_mod)
    COVER = getattr(usermod, "COVER",
                    {"big": "WATCH THIS", "mid": "YOU WONT BELIEVE", "punch": "WHAT HAPPENS"})

    # Where the time actually went. A render is minutes long and almost all of
    # it is one stage - knowing WHICH is the difference between "this is slow"
    # and "the voices are slow, and the second render will be quick".
    times = {}
    t_all = time.time()

    def stage(name):
        times[name] = time.time()
        return times[name]

    import horizontal
    # Explicitly, and after VM_SCRIPT is set. horizontal loads the beats at
    # import, and anything that imported it earlier - the parser used to -
    # would have used up that one attempt before there was a script to find.
    horizontal.load_script()
    horizontal.set_theme(theme)
    if not horizontal.BEATS:
        raise SystemExit(
            "\nERROR: the renderer got no beats.\n"
            "  The script parsed, but nothing reached horizontal.BEATS - so "
            "there is nothing to\n  time, nothing to speak and nothing to "
            "draw. This is a bug in the app, not in\n  your script.\n")
    print("[1/4] narration ...")
    stage("voices")
    horizontal.gen_tts()
    times["voices"] = time.time() - times["voices"]
    # Audio comes before the pictures now. It only ever needed the timings,
    # which the narration step already wrote, and having the finished
    # soundtrack in hand lets the frames go straight into a video file with
    # the sound already on it - one pass instead of two.
    print("[2/4] audio (music + sfx + voices) ...")
    stage("audio")
    runpy.run_path(os.path.join(style_dir, "audio.py"), run_name="__main__")
    times["audio"] = time.time() - times["audio"]

    import json as _json
    durs = _json.load(open("durations.json"))
    jobs = max(1, min(a.jobs or (os.cpu_count() or 2), 16))
    _anim = sum(1 for b in horizontal.BEATS if b.get('synfig'))
    if _anim:
        print(f"[3/4] preparing {_anim} animated scene"
              f"{'' if _anim == 1 else 's'}, then drawing and encoding "
              f"on {jobs} core{'' if jobs == 1 else 's'} ...")
    else:
        print(f"[3/4] drawing and encoding on {jobs} core{'' if jobs == 1 else 's'} ...")
    stage("frames")
    if wide:
        # 1920x1080 by default (YouTube shows 1080p and gives it a better
        # bitrate); --wide 720 brings back the old, faster 1280x720 cut
        ww, wh = (1920, 1080) if str(a.wide) == "1080" else (1280, 720)
        n = render_encode(theme, ww, wh, 2, durs, "audio/bed.wav",
                          "video_16x9.mp4", horizontal.FPS, jobs)
        print(f"      16:9  {ww}x{wh}")
        print(f"      16:9  {n} frames")
    if tall:
        # not a crop of the wide cut - a second full render, composed for the
        # taller frame, and at more pixels than the wide one
        n = render_encode(theme, 1080, 1920, 2, durs, "audio/bed.wav",
                          "video_9x16.mp4", horizontal.FPS, jobs)
        print(f"      9:16  {n} frames")
    times["frames"] = time.time() - times["frames"]
    print("[4/4] cover ...")
    stage("cover")

    horizontal.set_format(1280, 720, 2)
    if not a.no_cover:
        import cover
        cover.make_covers(COVER, out, wide, tall,
                          beats=getattr(usermod, "BEATS", None),
                          cast=getattr(usermod, "CAST", {}), style=theme,
                          layout=getattr(usermod, "COVER_LAYOUT", None))
    times["cover"] = time.time() - times["cover"]

    total = time.time() - t_all
    print(f"\nDONE in {hms(total)}. In {out}")
    for k in ("voices", "audio", "frames", "cover"):
        if times.get(k, 0) >= 0.05:
            share = 100 * times[k] / total if total else 0
            print(f"  {k:<9} {hms(times[k]):>9}   {share:4.0f}%")
    missing = []
    expected = ([("video_16x9.mp4", "cover_16x9.png")] if wide else []) + \
               ([("video_9x16.mp4", "cover_9x16.png")] if tall else [])
    for vid, cov in expected:
        for f in (vid, cov):
            p = os.path.join(out, f)
            if os.path.exists(p):
                print("  -", f, f"({os.path.getsize(p)//1024} KB)")
            elif not (a.no_cover and f.startswith("cover")):
                missing.append(f)
    if missing:
        print("  ! missing:", ", ".join(missing))
    if a.caption_assets:
        write_caption_assets(out, getattr(usermod, "BEATS", None), durs,
                             ART.get(a.style, "sketch"),
                             *( (1080, 1920) if tall else (1920, 1080) ))
    retention_report(getattr(usermod, "BEATS", None), durs)
    performance_report(getattr(usermod, "BEATS", None))
    # Teach the checker how fast this voice actually reads, so the next script
    # is estimated from you rather than from a default. Costs nothing and gets
    # better with every render.
    try:
        sys.path.insert(0, os.path.join(ROOT, "vm"))
        import check as _check
        _check.learn(getattr(usermod, "BEATS", None) or [], durs, ROOT)
    except Exception:
        pass


def write_caption_assets(out, beats, durs, theme, w, h):
    """Every caption as its own transparent PNG, plus a timing manifest.

    Its own pass, in this process, rather than something collected during the
    render: frames are drawn in worker processes and anything they collect
    dies with them. The pass is cheap anyway - no background, no character,
    no camera, just text on nothing.

    One file per caption STATE, not per frame. A word-by-word caption changes
    every few frames and a file for every twelfth of a second is a folder
    nobody can use, so consecutive frames that came out identical become one
    asset with a longer life and captions.json carries the timing.
    """
    if not beats:
        return
    try:
        sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))
        import horizontal as H
        import json as _json
    except Exception:
        return
    H.set_theme(theme)
    H.set_format(w, h)
    folder = os.path.join(out, "captions")
    os.makedirs(folder, exist_ok=True)
    man, prev, n, clock = [], None, 0, 0.0
    try:
        for b in beats:
            d = float(durs.get(str(b["id"]), 0.0))
            line, sp = b.get("line"), b.get("speaker")
            cap = b.get("captions", H.CAPTIONS)
            if line and sp and cap != "none":
                mode = "pop" if cap == "pop" else "line"
                nf = max(1, int(round(d * H.FPS)))
                for k in range(nf):
                    t = min(1.0, (k / float(H.FPS)) / d) if d else 1.0
                    if t * d < H.CAPTION_LEAD:
                        continue
                    img = H.caption_layer(line, t, d, b.get("id"), mode, sp)
                    if not img.getbbox():
                        continue
                    raw = img.tobytes()
                    at = round(clock + k / float(H.FPS), 3)
                    if raw == prev:
                        if man:
                            man[-1]["end"] = at
                        continue
                    prev = raw
                    n += 1
                    name = "cap_%04d.png" % n
                    img.save(os.path.join(folder, name))
                    man.append(dict(file=name, beat=str(b.get("id")),
                                    start=at, end=at, text=line))
            clock += d
        if man:
            with io.open(os.path.join(folder, "captions.json"), "w",
                         encoding="utf-8") as fh:
                fh.write(_json.dumps(man, indent=2, ensure_ascii=False))
        print("\nCAPTIONS AS ASSETS")
        print("  %d transparent PNGs in %s"
              % (n, os.path.join(out, "captions")))
        print("  full frame size, so they sit over the footage at 0,0 with")
        print("  nothing to line up. captions.json carries start and end.")
    except Exception as e:
        print("\n  ! caption assets: %s" % e)


def retention_report(beats, durs):
    """Where the picture sits still for too long.

    Not a style opinion - it is the one thing about a video you can measure
    before anybody watches it. Roughly half an audience leaves in the first
    minute, and the reliable cause is a shot that stops changing while the
    narration carries on. Four to six seconds is the working band; anything
    past eight is a hole.
    """
    if not beats or not durs:
        return
    try:
        t, marks, prev = 0.0, [], None
        for b in beats:
            d = float(durs.get(str(b["id"]), 0.0))
            # An animated scene is never still - that is what it is for -
            # so it counts as a change for its whole length rather than as
            # one change at the top. Without this the report flagged the
            # most animated beat in the script as the one where nothing
            # happens, which is the opposite of true and the kind of wrong
            # number that teaches people to ignore the report.
            moved = (prev is None
                     or b.get("synfig")
                     or b.get("bg") != prev.get("bg")
                     or b.get("shot") != prev.get("shot")
                     or b.get("crowd") != prev.get("crowd")
                     or any(b.get(k) for k in ("chart", "icon", "fx", "trans",
                                               "mark", "move", "title", "list",
                                               "note", "endcard", "diagram")))
            if moved:
                marks.append(t)
            if b.get("synfig"):
                # mark its end too, so the stretch after it is measured from
                # where it stopped moving rather than from where it started
                marks.append(t + d)
            prev = b
            t += d
        if not marks:
            return
        gaps = [(marks[i], marks[i + 1] - marks[i]) for i in range(len(marks) - 1)]
        gaps.append((marks[-1], t - marks[-1]))
        gaps = [g for g in gaps if g[1] > 0]
        if not gaps:
            return
        mm = lambda x: "%d:%02d" % (int(x) // 60, int(x) % 60)
        med = sorted(g[1] for g in gaps)[len(gaps) // 2]
        bad = sorted((g for g in gaps if g[1] >= 6.5), key=lambda g: -g[1])
        print("\nHOLDING THE VIEWER")
        print("  something changes on screen every %.1fs on average"
              " (4-6s is the band you want)" % med)
        if not bad:
            print("  no stretch over 6.5s. Nothing to fix.")
            return
        print("  %d stretch%s where nothing changes for over 6.5s:"
              % (len(bad), "" if len(bad) == 1 else "es"))
        for at, g in bad[:6]:
            note = "  <- inside the first minute, where most people leave" \
                   if at < 60 else ""
            print("     %5.1fs from %s%s" % (g, mm(at), note))
        if len(bad) > 6:
            print("     ... and %d more" % (len(bad) - 6))
        print("  a [move] push or pan on those lines fixes them without"
              " touching the script")
    except Exception:
        pass          # a report is never worth failing a finished render over


def performance_report(beats):
    """The other half of the same question, about the person on screen.

    HOLDING THE VIEWER above measures what changes in the PICTURE. This one
    measures whether anybody is acting inside it: how many of the engine's
    moods and poses a script actually spends, and whether the camera ever
    moves. A video can pass the first report and still be one face for three
    minutes, which is the loudest tell that nobody directed it.

    The counting lives in vm/check.py so the editor's Check tab and this
    render log can never disagree about what is wrong with a script.
    """
    if not beats:
        return
    try:
        sys.path.insert(0, os.path.join(ROOT, "vm"))
        import check as _check
        found = _check.performance(beats)
        if not found:
            return
        print("\nTHE PERFORMANCE")
        notes = [w for lvl, _wh, w in found if lvl == 'note']
        rest = [f for f in found if f[0] != 'note']
        for w in notes:
            print("  " + w)
        if not rest:
            print("  nothing flat. Nothing to fix.")
            return
        for lvl, wh, w in rest:
            head = "  %s %s" % ("!" if lvl == 'stop' else "-",
                                (wh + ": ") if wh else "")
            print(textwrap.fill(w, 76, initial_indent=head,
                                subsequent_indent="      "))
    except Exception:
        pass          # a report is never worth failing a finished render over


if __name__ == "__main__":
    main()
