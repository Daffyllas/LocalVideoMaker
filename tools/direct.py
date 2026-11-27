# -*- coding: utf-8 -*-
"""The director's pass, with a local model when one is running.

    python tools\\direct.py scripts\\my_episode.txt

Reads a script, and for every narrated line that the script does not stage
itself (no [do] / [world] / [diagram] above it) asks a LOCAL language model
- Ollama on this PC, no account, no cost - what the people on stage should
be doing while the line is spoken, and what the place should do. The answer
is checked against the engine's own vocabulary (vm/staging.py, the diagram
list in vm/screenplay.py); anything the engine cannot draw is dropped. The
result is written next to the script as <name>_directed.txt, with the
directions inserted, for you to read and render.

Without Ollama the tool still works: it prints what the built-in rules stage
for every line (the same rules make_video uses), so you can see which lines
have nobody doing anything and add [do] lines by hand.

Install Ollama from https://ollama.com (free, runs offline), then once:
    ollama pull llama3.2
Any pulled model works; set DIRECTOR_MODEL to pick one.
"""
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "vm"))
sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))

import staging as STG          # noqa: E402
import screenplay as S         # noqa: E402

OLLAMA = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
MODEL = os.environ.get("DIRECTOR_MODEL", "llama3.2")

LINE_RX = re.compile(r"^\s*(NARRATOR|[A-Z][A-Z0-9_]*)\s*(\([^)]*\))?\s*:\s*(.+)$")
DIR_RX = re.compile(r"^\s*\[(\w+)")


def ollama_up():
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=2) as r:
            tags = json.loads(r.read().decode("utf-8"))
        names = [m.get("name", "") for m in tags.get("models", [])]
        return names
    except Exception:
        return None


def ask(prompt):
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "format": "json",
                       "options": {"temperature": 0.2}}).encode("utf-8")
    req = urllib.request.Request(OLLAMA + "/api/generate", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        out = json.loads(r.read().decode("utf-8"))
    try:
        return json.loads(out.get("response") or "{}")
    except ValueError:
        return {}


def vocabulary():
    acts = "\n".join("  %s: %s" % (k, v[0]) for k, v in STG.ACTIONS.items() if k != "off")
    world = "\n".join("  %s: %s" % (k, v) for k, v in STG.WORLD.items() if k != "off")
    diags = "\n".join("  %s: %s" % (k, S.DIAGRAM_BLURB.get(k, "")) for k in S.DIAGRAMS)
    return acts, world, diags


def direct_line(line, stage, scene, acts, world, diags):
    prompt = (
        "You are the director of an animated explainer. The narrator says a line; the people on stage must DO what "
        "the line describes, the place must show what the line describes. Choose ONLY from the lists.\n\n"
        "ACTIONS (one per person, or none):\n%s\n\nWORLD effects (at most one, or none):\n%s\n\n"
        "DIAGRAMS (a whole-screen sequence, only when the line explains a process or a comparison; else none):\n%s\n\n"
        "Scene: %s\nPeople on stage: %s\nLine: \"%s\"\n\n"
        "Answer as JSON: {\"actions\": {\"<name>\": \"<action>\"}, \"world\": \"<effect or none>\", "
        "\"diagram\": \"<diagram or none>\", \"why\": \"<ten words>\"}. Use only names from the stage list; "
        "leave a person out if they should keep their pose. Prefer an action over nothing when the line "
        "names something somebody does (walks, kneels, strikes, eats, falls, carries, teaches)."
        % (acts, world, diags, scene, ", ".join(stage) or "nobody", line))
    ans = ask(prompt)
    out_acts = {}
    for nm, av in (ans.get("actions") or {}).items():
        nm = str(nm).lower().strip()
        a = STG.action_of(str(av))
        if nm in stage and a and a != "off":
            out_acts[nm] = a
    w = STG.world_of(str(ans.get("world") or ""))
    d = str(ans.get("diagram") or "").lower().strip()
    d = d if d in S.DIAGRAMS else None
    return out_acts, (w if w and w != "off" else None), d, str(ans.get("why") or "")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    path = sys.argv[1]
    text = open(path, encoding="utf-8").read()
    beats, meta = S.parse(text)
    cast = list(meta.get("cast", {}).keys())
    models = ollama_up()
    lines = text.splitlines()
    out = []
    staged_by_hand = set()
    stage, scene = [], ""
    pending = []                      # directives seen since the last spoken line
    acts, world, diags = vocabulary()
    n_done = n_ai = 0
    for ln in lines:
        m = DIR_RX.match(ln)
        if m:
            kind = m.group(1).lower()
            if kind == "stage":
                stage = [w.lower() for w in re.split(r"[,\s|]+", ln.split("]", 1)[1]) if w.strip()]
            elif kind == "scene":
                scene = ln.split("]", 1)[1].strip().split()[0] if ln.split("]", 1)[1].strip() else scene
            pending.append(kind)
        sm = LINE_RX.match(ln)
        if sm and sm.group(1) == "NARRATOR" and scene not in ("card", "black"):
            said = sm.group(3).strip()
            hand = {"do", "doing", "acting", "motion", "world", "weather", "diagram"} & set(pending)
            if not hand:
                if models:
                    a, w, d, why = direct_line(said, stage or [cast[0]] if cast else stage, scene, acts, world, diags)
                    n_ai += 1
                else:
                    a0, w0, _s, _c = STG.read_line(said)
                    a = {(stage or cast)[0]: a0} if a0 and (stage or cast) else {}
                    w, d, why = w0, None, "built-in rules"
                ins = []
                if d:
                    ins.append("[diagram %s]" % d)
                for nm, av in a.items():
                    ins.append("[do] %s %s" % (nm, av))
                if w:
                    ins.append("[world] %s" % w)
                if ins:
                    out.append("# director: %s" % why)
                    out.extend(ins)
                    n_done += 1
                else:
                    out.append("# director: nothing to stage here")
            else:
                staged_by_hand.add(said[:40])
            pending = []
        out.append(ln)
    base, ext = os.path.splitext(path)
    dest = base + "_directed" + ext
    open(dest, "w", encoding="utf-8").write("\n".join(out) + "\n")
    print("%s lines staged (%s by the local model, %d already staged by the script)" % (n_done, n_ai if models else "none:", len(staged_by_hand)))
    if not models:
        print("Ollama is not running, so these are the built-in rules. For the model:")
        print("  install https://ollama.com, run `ollama pull %s`, then run this again." % MODEL)
    print("written:", dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
