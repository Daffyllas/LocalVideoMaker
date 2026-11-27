"""Fix: sentence endings of the ElevenLabs narration sounding cut off.
Three causes, three fixes (idempotent - safe to run twice):
 1. tts.py  - an ElevenLabs line with several sentences was spoken as separate
    takes glued together, so every sentence inside a line ended like a final
    one, clipped. ElevenLabs now gets the whole line in one go, plus the lines
    before and after it (previous_text / next_text) so each ending leads into
    the next line the way a reader would.
 2. tts.py  - the trim after each clip kept only 80 ms of the fading end of the
    last word. It now keeps 150 ms and only cuts what is truly silent.
 3. audio.py - the music came back up almost the instant a line stopped, right
    over the fading last word. It now waits ~0.3 s after the voice ends and
    comes back gently, and ducks slightly BEFORE a line starts."""
import sys, os
root = sys.argv[1] if len(sys.argv) > 1 else "."
MARK = "# ---- voice endings fix"

def patch(path, pairs):
    s = open(path, encoding="utf-8").read()
    if MARK in s:
        print("already patched:", path); return
    for old, new in pairs:
        if old not in s:
            raise SystemExit("could not find the spot in %s:\n%s" % (path, old[:120]))
        s = s.replace(old, new, 1)
    s += "\n" + MARK + "\n"
    open(path, "w", encoding="utf-8").write(s)
    print("patched:", path)

tts = os.path.join(root, "vm", "tts.py")
patch(tts, [
 # 2. gentler trailing trim
 ('''TRIM_SILENCE = (
    "silenceremove=start_periods=1:start_silence=0.08:start_threshold=-52dB"
    ":detection=peak,areverse,"
    "silenceremove=start_periods=1:start_silence=0.08:start_threshold=-52dB"
    ":detection=peak,areverse")''',
  '''TRIM_SILENCE = (
    "silenceremove=start_periods=1:start_silence=0.08:start_threshold=-52dB"
    ":detection=peak,areverse,"
    # the END of the line: keep 150 ms and only cut what is truly silent, so
    # the fading last word is never shaved off
    "silenceremove=start_periods=1:start_silence=0.15:start_threshold=-60dB"
    ":detection=peak,areverse")'''),
 # 1a. ElevenLabs: never split a line into separately spoken sentences
 ('''        parts = line_parts(line)
        mood = beat_mood(b)''',
  '''        parts = line_parts(line)
        if v.get("engine") == "eleven":
            parts = [line]      # ElevenLabs reads a whole line naturally; glued takes clip each ending
        mood = beat_mood(b)'''),
 # 1b. give each ElevenLabs job the neighbouring lines
 ('''    hits = misses = 0
    for sp, jobs in list(by_voice.items()):''',
  '''    for sp, jobs in by_voice.items():
        if (voices.get(sp) or {}).get("engine") == "eleven":
            for k, j in enumerate(jobs):
                j["prev"] = jobs[k - 1]["text"] if k else ""
                j["next"] = jobs[k + 1]["text"] if k + 1 < len(jobs) else ""
    hits = misses = 0
    for sp, jobs in list(by_voice.items()):'''),
 # 1c. cache key + request carry the context
 ('''        h = hashlib.sha1(("eleven1|%s|%s|%s|%s" % (vid, model, " ".join(j["text"].split()), json.dumps(settings, sort_keys=True))).encode("utf-8")).hexdigest()''',
  '''        ctx = "" if model == ELEVEN_MODELS["v3"] else "|%s|%s" % (" ".join(str(j.get("prev") or "").split()), " ".join(str(j.get("next") or "").split()))
        h = hashlib.sha1(("eleven1|%s|%s|%s|%s%s" % (vid, model, " ".join(j["text"].split()), json.dumps(settings, sort_keys=True), ctx)).encode("utf-8")).hexdigest()'''),
 ('''        mp3 = _eleven_call(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", "POST",
                           {"text": j["text"], "model_id": model, "voice_settings": j["_settings"]}, raw=True)''',
  '''        body = {"text": j["text"], "model_id": model, "voice_settings": j["_settings"]}
        if model != ELEVEN_MODELS["v3"]:
            # the lines either side: the reading flows from one line into the next
            if j.get("prev"):
                body["previous_text"] = j["prev"]
            if j.get("next"):
                body["next_text"] = j["next"]
        mp3 = _eleven_call(f"/v1/text-to-speech/{vid}?output_format=mp3_44100_128", "POST", body, raw=True)'''),
])

aud = os.path.join(root, "vm", "style_sketch", "audio.py")
patch(aud, [
 ('''talking = (np.abs(voice) > 0.015).astype(np.float32)
gate = np.clip(smooth(talking, 0.16) * 1.6, 0, 1)''',
  '''talking = (np.abs(voice) > 0.008).astype(np.float32)
# hold the hole open ~0.3 s after the voice stops, so the music never swells
# up over the fading last word of a sentence, then bring it back gently
held = (smooth(talking, 0.30) > 1e-4).astype(np.float32)
gate = np.clip(smooth(held, 0.18) * 1.15, 0, 1)
# ...and open it slightly BEFORE a line starts (smooth() looks backwards)
_la = int(0.10 * SR)
if len(gate) > _la:
    gate = np.concatenate([gate[_la:], np.full(_la, gate[-1], np.float32)])'''),
])
