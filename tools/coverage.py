# -*- coding: utf-8 -*-
"""SAID vs SHOWN, beat by beat: the check for the rule that matters most.

    python tools\\coverage.py scripts\\x.txt          the report
    python tools\\coverage.py scripts\\x.txt --strict  exit 1 if anything is flagged

For every spoken beat it lists what the line SAYS (the verbs and the things
in it) and what is on SCREEN (who does what, the world, the sequence, the
pop), then flags:

  IDLE     somebody on stage is doing nothing while the line describes
           something being done
  UNSHOWN  a thing or an event in the line with no picture for it at all
           (no action, no sequence, no world effect, no pop that matches)
  CARD     a spoken line over a card or black (fine for a title or a
           deliberate beat of nothing; listed so it is a choice)

It reads the same vocabulary the engine reads (the actions' blurbs, the
narration rules, the icon words, the diagram names), so a new action is
covered the moment it exists. It is a checklist, not a judge: a flagged
beat is a beat to look at, and [ok] on a line means it is what the
narrator said, staged.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "vm"), os.path.join(ROOT, "vm", "style_sketch")]
import screenplay as S      # noqa: E402
import staging as ST        # noqa: E402

# Words that mean somebody is DOING something. If one of these is in the
# line and a person on stage has no action, that person is standing next
# to the picture.
DOING = re.compile(r"\b(walks?|runs?|picks?|carr(y|ies)|holds?|pushes|pulls?|climbs?|falls?|drops?|"
                   r"count(s|ing)?|breath(e|es|ing)|shak(e|es|ing)|shiver\w*|sits?|lies?|lying|stand\w*|"
                   r"look\w*|watch\w*|listen\w*|point\w*|reach\w*|wak(e|es|ing)|sleep\w*|eat\w*|drink\w*|"
                   r"cut\w*|tape\w*|press\w*|switch\w*|inject\w*|push\w*|wrap\w*|lean\w*|kneel\w*|"
                   r"talk\w*|says?|said|ask\w*|answer\w*|shrug\w*|cover\w*|cower\w*|hide\w*|flee\w*|"
                   r"hit\w*|throw\w*|catch\w*|grab\w*|touch\w*|feel\w*|move\w*|stop\w*|start\w*|"
                   r"goes|go|went|come\w*|arrive\w*|leave\w*|wheel\w*|roll\w*|open\w*|close\w*)\b", re.I)

# Things and events the engine can draw, and the words in a line that mean
# them. Built from what exists, so it grows with the engine.
def _thing_words():
    words = {}
    for w, icon in S.ICON_WORDS.items():
        words[w.lower()] = ("pop", icon)
    for d in S.DIAGRAMS:
        words[d.lower()] = ("diagram", d)
    for w, eff in ST.WORLD_ALIASES.items():
        words[w.lower()] = ("world", eff)
    for eff in ST.WORLD:
        words[eff.lower()] = ("world", eff)
    return words


# Words the engine has a picture for but which, in a sentence, usually are
# not asking for one: "still", "back", "drug", "time"... Flagging those
# buries the real gaps. A thing has to be a THING.
GENERIC = set("""still back drug drugs time hours hour night day days look looks watch stop stops stopped
start starts breath breathe breathes breathing cold warm hot wrong right more less eyes eye family normal
leave leaves down up over under out in on off away home work word words thing things part parts one two
three way ways line lines form point points second seconds minute minutes people person man woman men
question answer light dark dead alive gone here there again first last next end sleep asleep wake
recovery number numbers half full empty fine good bad big small long short high low old new water air
sound sounds noise fire heat ice snow wind sun rain sea cover cut cuts hand hands head face body brain
blood heart muscle tube mask table bed room floor wall door love what read wave waves finger fingers doctor doctors nurse shake like walk think feet calm sand shelf shelves ocean impact flash tsunami steam asteroid odds percent""".split())


def said(line):
    """What the line asks for: (doing?, [things])."""
    t = " " + re.sub(r"[^a-z0-9' ]+", " ", str(line).lower()) + " "
    doing = bool(DOING.search(t))
    things = []
    for w, (kind, name) in THINGS.items():
        if len(w) < 4 or w in GENERIC:
            continue
        if re.search(r"\b" + re.escape(w) + r"s?\b", t):
            things.append((w, kind, name))
    return doing, things


def shown(b):
    """What is on screen for the beat."""
    acts = {k: (v[0] if isinstance(v, (list, tuple)) else v) for k, v in (b.get("actions") or {}).items()}
    cast = [c[0] for c in (b.get("chars") or [])]
    world = [w[0] for w in (b.get("world") or []) if w and w[0] not in ("off", "still")]
    return dict(cast=cast, acts=acts, world=world, diagram=b.get("diagram"),
                pop=b.get("icon"), plate=b.get("plate"), bg=b.get("bg"))


def check(beats):
    rows = []
    for i, b in enumerate(beats):
        line = b.get("line")
        if not line:
            continue
        doing, things = said(line)
        sh = shown(b)
        flags = []
        if sh["bg"] in ("black", "card") or b.get("title"):
            flags.append("CARD")
        elif sh["diagram"]:
            pass                                  # a full-frame sequence IS the picture
        else:
            idle = [c for c in sh["cast"] if acts_off(sh["acts"].get(c))]
            if doing and idle:
                flags.append("IDLE:" + ",".join(idle))
            if not sh["cast"] and not sh["world"] and not sh["pop"]:
                flags.append("NOBODY")
        # things in the line with nothing for them
        for w, kind, name in things:
            covered = (
                (kind == "pop" and sh["pop"] == name) or
                (kind == "diagram" and sh["diagram"] == name) or
                (kind == "world" and name in sh["world"]) or
                any(name in str(a) for a in sh["acts"].values()) or
                (sh["plate"] and w in str(sh["plate"])) or
                bool(sh["diagram"])
            )
            if not covered:
                flags.append("UNSHOWN:" + w)
        rows.append((i, str(line), sh, flags))
    return rows


def acts_off(a):
    return a in (None, "", "off", "idle", "stand", "none")


def report(path, strict=False):
    txt = open(path, encoding="utf-8").read()
    beats, meta = S.parse(txt)
    rows = check(beats)
    bad = 0
    print("SAID vs SHOWN: %s  (%d spoken beats)\n" % (os.path.basename(path), len(rows)))
    for i, line, sh, flags in rows:
        who = ", ".join("%s:%s" % (c, sh["acts"].get(c) or "-") for c in sh["cast"]) or "(nobody)"
        extra = []
        if sh["diagram"]:
            extra.append("seq:" + sh["diagram"])
        if sh["world"]:
            extra.append("world:" + "+".join(sh["world"]))
        if sh["pop"]:
            extra.append("pop:" + str(sh["pop"]))
        if sh["plate"]:
            extra.append("@" + str(sh["plate"]))
        mark = "[ok]" if not flags or flags == ["CARD"] else "[!!]"
        if mark == "[!!]":
            bad += 1
        print("%s %3d  %s" % (mark, i, line[:78] + ("..." if len(line) > 78 else "")))
        print("         %s   %s" % (who, " ".join(extra)))
        if flags:
            print("         -> " + "  ".join(flags))
    print("\n%d of %d beats flagged." % (bad, len(rows)))
    if strict and bad:
        sys.exit(1)


THINGS = _thing_words()

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(1)
    report(args[0], strict="--strict" in sys.argv)
