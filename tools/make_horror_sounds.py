"""Make the horror sound-effect library with ElevenLabs, ONCE.

Reads sounds\\horror\\list.txt (name | description), and for every name that
has no file yet in sounds\\horror\\ asks ElevenLabs for that sound and saves it
as <name>.mp3. Files that already exist are never made again.

Credits: it makes ONE sound first, reads what ElevenLabs charged for it, tells
you what the rest will cost and how many credits you have left, and only goes
on when you type Y. Nothing is spent before your first Y.
"""
import os
import sys
import json
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "vm"))
import tts                                     # noqa: E402  (for the key)

FOLDER = os.path.join(ROOT, "sounds", "horror")
LIST = os.path.join(FOLDER, "list.txt")
EXTS = (".mp3", ".wav", ".ogg", ".flac", ".m4a")


def read_list():
    out = []
    for raw in open(LIST, encoding="utf-8"):
        line = raw.strip()
        if not line or line.startswith("#") or "|" not in line:
            continue
        name, text = [x.strip() for x in line.split("|", 1)]
        if name and text:
            out.append((name.lower(), text))
    return out


def have(name):
    return any(os.path.exists(os.path.join(FOLDER, name + e)) for e in EXTS)


def call(path, payload=None):
    key = tts.eleven_key()
    if not key:
        raise SystemExit("\nERROR: no ElevenLabs key. Put it in video_maker\\eleven_key.txt\n")
    req = urllib.request.Request("https://api.elevenlabs.io" + path,
                                 method="POST" if payload is not None else "GET")
    req.add_header("xi-api-key", key)
    data = None
    if payload is not None:
        req.add_header("content-type", "application/json")
        req.add_header("accept", "audio/mpeg")
        data = json.dumps(payload).encode("utf-8")
    try:
        with urllib.request.urlopen(req, data, timeout=180) as r:
            return r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"\nERROR: ElevenLabs said {e.code}:\n{e.read().decode('utf-8', 'replace')[:600]}\n")


def credits_left():
    try:
        body, _ = call("/v1/user/subscription")
        s = json.loads(body.decode("utf-8"))
        return int(s.get("character_limit", 0)) - int(s.get("character_count", 0))
    except SystemExit:
        return None


def make(name, text):
    body, head = call("/v1/sound-generation?output_format=mp3_44100_128",
                      {"text": text, "model_id": "eleven_text_to_sound_v2",
                       "prompt_influence": 0.5})
    if len(body) < 1000:
        raise SystemExit(f"\nERROR: ElevenLabs sent back no sound for {name}.\n")
    with open(os.path.join(FOLDER, name + ".mp3"), "wb") as f:
        f.write(body)
    cost = None
    for k, v in head.items():
        if k.lower() == "character-cost":
            try:
                cost = int(float(v))
            except ValueError:
                pass
    return cost


def yes(question):
    try:
        return input(question).strip().lower() in ("y", "yes")
    except EOFError:
        return False


def main():
    items = read_list()
    todo = [(n, t) for n, t in items if not have(n)]
    print(f"\n  Horror sound library: {len(items)} sounds, {len(items) - len(todo)} already made.")
    if not todo:
        print("  Nothing to make. Everything is in sounds\\horror\\\n")
        return
    left = credits_left()
    print(f"  To make: {len(todo)}   " + (f"ElevenLabs credits left this month: {left}" if left is not None else ""))
    print("  Each sound costs roughly 100 to 200 credits. I make ONE first and tell you the real price.\n")
    if not yes(f"  Make the first one ({todo[0][0]})? Type Y and press Enter: "):
        print("  Stopped. Nothing was spent.\n")
        return
    before = left
    cost = make(*todo[0])
    after = credits_left()
    if cost is None and before is not None and after is not None:
        cost = before - after
    print(f"  made {todo[0][0]}" + (f"  - it cost {cost} credits" if cost is not None else ""))
    rest = todo[1:]
    if not rest:
        print("\n  Done.\n")
        return
    if cost is not None:
        est = cost * len(rest)
        print(f"\n  The other {len(rest)} will cost about {est} credits." +
              (f"  You have {after} left." if after is not None else ""))
        if after is not None and est > after:
            print("  That is more than you have left. Stopped; run it again next month or delete some lines from list.txt.\n")
            return
    if not yes(f"  Make the other {len(rest)}? Type Y and press Enter: "):
        print("  Stopped. The one made so far is kept.\n")
        return
    for i, (n, t) in enumerate(rest, 1):
        c = make(n, t)
        print(f"  {i}/{len(rest)}  {n}" + (f"  ({c} credits)" if c is not None else ""))
    print("\n  Done. All sounds are in sounds\\horror\\\n")


if __name__ == "__main__":
    main()
