# -*- coding: utf-8 -*-
"""Voice audition: the same calm "storyteller" paragraph read by several
ElevenLabs narrator voices, so you can pick the one that sounds right.

    python tools\voice_audition.py

Writes out\voice_audition\<voice>.mp3 (one file per voice). A voice that is
already done is skipped, so running it again costs nothing. About 260
ElevenLabs characters per voice.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "vm")]
import tts  # noqa: E402

TEXT = ("Imagine it is forty thousand years ago. It is freezing, and you have not eaten properly in two days. "
        "Somewhere out in the dark, something is hungry too. So what do you do? "
        "You pick up a bird bone. And for hours, you carve tiny holes into it. "
        "Not a weapon. Not a tool. A flute.")

# (file name, name to look up in your account, fallback voice id, what it is)
VOICES = [
    ("01_Brian",       "Brian",        "nPczCjzI2devNBz1zQrb", "deep, calm American narrator"),
    ("02_Bill",        "Bill",         "pqHfZKP75CvOlQylNhV4", "older American, documentary, trustworthy"),
    ("03_George",      "George",       "JBFqnCBsd6RMkjVDRZzb", "warm British storyteller"),
    ("04_Daniel",      "Daniel",       "onwK4e9ZLuTAKqWW03F9", "British, steady, news-anchor authority"),
    ("05_Adam",        "Adam",         "pNInz6obpgDQGcFmaJgB", "deep American (classic ElevenLabs voice)"),
    ("06_Eric",        "Eric",         "cjVigY5qzO86Huf0OWal", "smooth, friendly American"),
    ("07_JohnDoe",     "John Doe",     "EiNlNiXeDU1pqqOPrYMO", "very deep American audiobook voice (library)"),
    ("08_Christopher", "Christopher",  "",                     "the voice the old pleasure video used"),
]

SETTINGS = {"stability": 0.55, "similarity_boost": 0.8, "style": 0.25, "use_speaker_boost": True, "speed": 0.95}

if not tts.eleven_key():
    print("No ElevenLabs key: put it in video_maker\\eleven_key.txt (one line).")
    sys.exit(1)

out_dir = os.path.join(ROOT, "out", "voice_audition")
os.makedirs(out_dir, exist_ok=True)
with open(os.path.join(out_dir, "what_they_say.txt"), "w", encoding="utf-8") as f:
    f.write(TEXT + "\n")

try:
    mine = tts.eleven_voices()
except SystemExit as e:
    mine = {}
    print("  (could not list your voices:", str(e).strip(), ")")

todo = [v for v in VOICES if not os.path.exists(os.path.join(out_dir, v[0] + ".mp3"))]
print("\n  Voice audition - %d voice(s) to record, about %d ElevenLabs characters.\n" % (len(todo), len(todo) * len(TEXT)))

for fname, name, fallback, what in VOICES:
    out = os.path.join(out_dir, fname + ".mp3")
    if os.path.exists(out):
        print("  %-16s already done" % fname)
        continue
    vid = mine.get(name.lower())
    if not vid:
        vid = next((v for k, v in mine.items() if k.split(" - ")[0].strip() == name.lower()), None)
    vid = vid or fallback
    if not vid:
        print("  %-16s skipped - not in your ElevenLabs account" % fname)
        continue
    body = {"text": TEXT, "model_id": "eleven_multilingual_v2", "voice_settings": SETTINGS}
    try:
        mp3 = tts._eleven_call(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", "POST", body, raw=True)
    except SystemExit as e:
        print("  %-16s FAILED - %s" % (fname, " ".join(str(e).split())[:160]))
        if "not found" in str(e).lower() or "404" in str(e):
            print("                   -> add it on elevenlabs.io (Voice Library -> Add to My Voices) and run this again")
        continue
    with open(out, "wb") as f:
        f.write(mp3)
    print("  %-16s done   (%s)" % (fname, what))

print("\n  Listen to them in:  video_maker\\out\\voice_audition\\")
print("  Then tell Claude which number sounds closest to the Stickstory narrator.\n")
