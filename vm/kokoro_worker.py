# -*- coding: utf-8 -*-
"""Speak a batch of lines in a built-in (Kokoro) voice. Runs in the voice
environment, one model load per render: `python kokoro_worker.py jobs.json`.

The jobs file: {"voice": "am_michael", "jobs": [{"text", "out", "speed"}, ...]}.
Every clip is written as 24 kHz mono 16-bit WAV. Nothing here is imported by
the app - it is a separate process, so a broken install cannot take the
renderer down with it.
"""
import json
import os
import sys
import wave

import numpy as np


def blend(pipe, spec):
    """A voice, or a MIX of voices: "am_onyx*0.6+am_michael*0.4" (weights
    optional, "am_onyx+am_michael" is half and half). The mix is the weighted
    mean of the voice packs, which is how Kokoro itself blends - the result
    is a voice nobody else's video has."""
    parts = [p.strip() for p in str(spec).replace(",", "+").split("+") if p.strip()]
    if len(parts) <= 1 and "*" not in str(spec):
        return spec
    import torch
    packs, weights = [], []
    for part in parts:
        name, _, w = part.partition("*")
        packs.append(pipe.load_single_voice(name.strip()))
        weights.append(float(w) if w.strip() else 1.0)
    tot = sum(weights) or 1.0
    return sum(pk * (w / tot) for pk, w in zip(packs, weights))


def main(path):
    spec = json.load(open(path, encoding="utf-8"))
    voice = spec.get("voice") or "am_michael"
    from kokoro import KPipeline
    lang = "b" if voice.strip().startswith("b") else "a"
    pipe = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M")
    voice = blend(pipe, voice)
    n = 0
    for job in spec["jobs"]:
        chunks = []
        for _gs, _ps, audio in pipe(job["text"], voice=voice, speed=float(job.get("speed") or 1.0)):
            chunks.append(np.asarray(audio, dtype=np.float32))
        y = np.concatenate(chunks) if chunks else np.zeros(2400, np.float32)
        # a breath of silence either side, so the polish step has an edge to find
        pad = np.zeros(int(24000 * 0.06), np.float32)
        y = np.clip(np.concatenate([pad, y, pad]), -1, 1)
        os.makedirs(os.path.dirname(os.path.abspath(job["out"])) or ".", exist_ok=True)
        with wave.open(job["out"], "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes((y * 32767).astype("<i2").tobytes())
        n += 1
    print("kokoro: %d line%s spoken as %s" % (n, "" if n == 1 else "s", voice))


if __name__ == "__main__":
    main(sys.argv[1])
