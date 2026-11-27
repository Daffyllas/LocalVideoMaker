"""Pop-up objects no longer jump from one side of the screen to the other.
The side an object sits on was re-decided on EVERY frame from where the person
was standing - and a person sways, so near the middle the object flipped
left-right-left several times a second. Now the side (and a mark's position)
is decided once, on the first frame of the shot, and kept. Idempotent."""
import sys, os
p = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", "vm", "style_sketch", "horizontal.py")
s = open(p, encoding="utf-8").read()
MARK = "# ---- icon side patch"
if MARK in s:
    print("already patched:", p); sys.exit()
pairs = [
("""    rnd = random.Random(f"{seed}{name}icon")
    if where in ('left', 'right', 'top'):
        side = where
    elif aim is not None:
        side = 'left' if aim > 0.55 else 'right'
    else:
        side = rnd.choice(('left', 'right'))
""",
"""    rnd = random.Random(f"{seed}{name}icon")
    _key = (str(seed), str(name), str(where))
    if _key in _ICON_SIDE:
        side = _ICON_SIDE[_key]               # decided on the shot's first frame: never flips
    elif where in ('left', 'right', 'top'):
        side = where
    elif aim is not None:
        side = 'left' if aim > 0.55 else 'right'
    else:
        side = rnd.choice(('left', 'right'))
    _ICON_SIDE[_key] = side
"""),
("""def draw_icon(d, name, t, where='', size=1.0, seed='pop', aim=None):""",
"""_ICON_SIDE = {}      # (seed, name, where) -> side, fixed for the whole shot
_MARK_AIM = {}


def draw_icon(d, name, t, where='', size=1.0, seed='pop', aim=None):"""),
("""    elif aim is not None:
        fx, fy = aim, 0.44
    else:
        fx, fy = 0.5 + rnd.uniform(-0.10, 0.10), 0.44""",
"""    elif aim is not None:
        fx, fy = _MARK_AIM.setdefault((str(seed), str(name)), aim), 0.44   # fixed for the shot
    else:
        fx, fy = 0.5 + rnd.uniform(-0.10, 0.10), 0.44"""),
]
for a, b in pairs:
    if a not in s:
        raise SystemExit("could not find the spot:\n" + a[:120])
    s = s.replace(a, b, 1)
open(p, "w", encoding="utf-8").write(s + "\n" + MARK + "\n")
print("patched:", p)
