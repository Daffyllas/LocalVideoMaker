# -*- coding: utf-8 -*-
"""Your ElevenLabs voices, and a 5-second test of one.

    python tools\eleven_voices.py              list the voices in your account
    python tools\eleven_voices.py Adam         speak a test line with that voice -> out\eleven_test_Adam.wav
    python tools\eleven_voices.py v3:Adam      the same with the v3 model (more acting, no speed control)

The key: one line in video_maker\eleven_key.txt, or the ELEVENLABS_API_KEY
environment variable. In a script:   VOICE: narrator | eleven:Adam
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "vm")]
import tts  # noqa: E402

if not tts.eleven_key():
    print("No key. Create video_maker\\eleven_key.txt with your ElevenLabs API key on one line\n"
          "(elevenlabs.io -> profile -> API keys), or set ELEVENLABS_API_KEY.")
    sys.exit(1)
if len(sys.argv) < 2:
    js = tts._eleven_call("/v1/voices")
    print("Voices in your ElevenLabs account:\n")
    for v in js.get("voices", []):
        labels = v.get("labels") or {}
        print("  %-22s %s   %s" % (v.get("name"), v.get("voice_id"), ", ".join(str(x) for x in labels.values() if x)))
    sub = tts._eleven_call("/v1/user/subscription")
    print("\nCredits: %s of %s used this cycle." % (sub.get("character_count"), sub.get("character_limit")))
    print("\nIn a script:   VOICE: narrator | eleven:<name>     (or eleven:v3:<name>)")
else:
    spec = sys.argv[1]
    out = os.path.join(ROOT, "out", "eleven_test_%s.wav" % spec.replace(":", "_"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    jobs = [{"text": "It is the middle of the night, forty thousand years ago, and you are awake because of one tooth.",
             "out": out, "mood": "neutral"}]
    tts.pregenerate_eleven(jobs, spec)
    print("wrote", out)
