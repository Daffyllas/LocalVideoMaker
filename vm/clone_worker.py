#!/usr/bin/env python3
"""Voice-cloning worker. Runs INSIDE the isolated cloning environment.

This file is deliberately separate from the rest of the app: it is the only
code that imports torch and chatterbox, and it runs under a different Python
than the renderer does. Chatterbox pins torch and numpy<2, which would fight
with the main app's dependencies if they shared an environment.

It processes a whole batch in one run, because loading the model costs
30-60 seconds and a script has dozens of lines - starting a process per line
would spend an hour loading the same model over and over.

Usage:
    python clone_worker.py jobs.json

jobs.json:
    {"reference": "voices/custom/me/reference.wav",
     "device": "auto",
     "exaggeration": 0.5,
     "cfg_weight": 0.5,
     "jobs": [{"text": "Hello there.", "out": "audio/r_1.wav"}, ...]}

Writes progress to stderr as it goes and a JSON result to stdout.
"""
import json, os, sys, time

# The sampler's tqdm bar floods the console with hundreds of lines per request
# and buries anything that matters. Off before torch is even imported.
os.environ.setdefault("TQDM_DISABLE", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
import warnings
warnings.filterwarnings("ignore")

# stdout is the protocol channel: one JSON object per reply, nothing else.
# Libraries underneath us print to it uninvited - the Perth watermarker
# announces "loaded PerthNet (Implicit) at step 250,000" - and a single stray
# line corrupts the stream. So the real stdout is captured here, before any of
# them are imported, and sys.stdout is pointed at the log instead.
_OUT = sys.stdout
sys.stdout = sys.stderr


def reply(obj):
    print(json.dumps(obj), file=_OUT, flush=True)


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def load_model(device_pref="auto"):
    import torch
    from chatterbox.tts import ChatterboxTTS
    device = device_pref
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    log(f"[clone] loading model on {device} (first run downloads ~1GB) ...")
    t0 = time.time()
    model = ChatterboxTTS.from_pretrained(device)
    log(f"[clone] model ready in {time.time() - t0:.0f}s")
    return model, device


def speak(model, job, defaults):
    """One line -> one wav. Returns the result dict."""
    import torchaudio as ta
    text = (job.get("text") or "").strip()
    out = job["out"]
    if not text:
        return {"out": out, "ok": False, "error": "empty line"}
    kw = {}
    for k in ("exaggeration", "cfg_weight", "temperature"):
        v = job.get(k, defaults.get(k))
        if v is not None:
            kw[k] = float(v)
    ref = job.get("reference", defaults.get("reference"))
    if ref:
        if not os.path.exists(ref):
            return {"out": out, "ok": False, "error": f"reference not found: {ref}"}
        kw["audio_prompt_path"] = ref
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    try:
        t0 = time.time()
        wav = model.generate(text, **kw)
        ta.save(out, wav, model.sr)
        secs = wav.shape[-1] / float(model.sr)
        log(f"[clone] {time.time() - t0:.1f}s -> {secs:.1f}s of audio")
        return {"out": out, "ok": True, "seconds": round(secs, 3)}
    except Exception as e:
        log(f"[clone] FAILED: {e}")
        return {"out": out, "ok": False, "error": str(e)}


def serve():
    """Stay alive and take jobs on stdin, one JSON per line.

    Loading the model costs 60-235 seconds. Doing that per request made the
    editor's 'Try it' button take four minutes and the browser gave up waiting.
    Held open, every request after the first is just generation time.
    """
    model = None
    device = None
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            reply({"ok": False, "error": "bad request"})
            continue
        cmd = msg.get("cmd", "speak")
        if cmd == "quit":
            return 0
        if model is None:
            try:
                model, device = load_model(msg.get("device", "auto"))
            except Exception as e:
                reply({"ok": False, "error": f"could not load the model: {e}"})
                continue
        if cmd == "ping":
            reply({"ok": True, "ready": True, "device": device, "sr": model.sr})
            continue
        res = speak(model, msg, msg.get("defaults") or {})
        res["device"] = device
        reply(res)
    return 0


def main():
    if "--serve" in sys.argv:
        return serve()
    if len(sys.argv) < 2:
        reply({"ok": False, "error": "no job file given"})
        return 1
    with open(sys.argv[1], encoding="utf-8") as f:
        spec = json.load(f)

    ref = spec.get("reference")
    jobs = spec.get("jobs") or []
    if not jobs:
        reply({"ok": True, "results": []})
        return 0
    if ref and not os.path.exists(ref):
        reply({"ok": False, "error": f"reference recording not found: {ref}"})
        return 1

    try:
        import torch, torchaudio as ta
        from chatterbox.tts import ChatterboxTTS
    except Exception as e:
        reply({"ok": False, "error": f"cloning engine not importable: {e}"})
        return 1

    device = spec.get("device", "auto")
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    log(f"[clone] loading model on {device} (first run downloads ~1GB) ...")
    t0 = time.time()
    try:
        model = ChatterboxTTS.from_pretrained(device)
    except Exception as e:
        reply({"ok": False, "error": f"could not load the model: {e}"})
        return 1
    log(f"[clone] model ready in {time.time() - t0:.0f}s, {len(jobs)} lines to speak")

    kw = {}
    for k in ("exaggeration", "cfg_weight", "temperature"):
        if spec.get(k) is not None:
            kw[k] = float(spec[k])
    if ref:
        kw["audio_prompt_path"] = ref

    results = []
    t_all = time.time()
    for i, job in enumerate(jobs, 1):
        text = (job.get("text") or "").strip()
        out = job["out"]
        if not text:
            results.append({"out": out, "ok": False, "error": "empty line"})
            continue
        os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
        try:
            t0 = time.time()
            wav = model.generate(text, **kw)
            ta.save(out, wav, model.sr)
            secs = wav.shape[-1] / float(model.sr)
            results.append({"out": out, "ok": True, "seconds": round(secs, 3)})
            log(f"[clone] {i}/{len(jobs)}  {time.time() - t0:.1f}s "
                f"-> {secs:.1f}s of audio")
        except Exception as e:
            results.append({"out": out, "ok": False, "error": str(e)})
            log(f"[clone] {i}/{len(jobs)}  FAILED: {e}")

    log(f"[clone] done in {time.time() - t_all:.0f}s")
    reply({"ok": True, "device": device, "sr": model.sr, "results": results})
    return 0


if __name__ == "__main__":
    sys.exit(main())
