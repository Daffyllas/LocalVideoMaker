"""Pop-up objects stay still: no swing-in from the side of the frame and no bobbing.
They just pop up in place (a quick grow) and stay put. Idempotent."""
import sys, os
p = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", "vm", "style_sketch", "horizontal.py")
s = open(p, encoding="utf-8").read()
MARK = "# ---- still objects patch"
if MARK in s:
    print("already patched:", p); sys.exit()
a = """    fly = 1.0 - min(1.0, t / 0.26) ** 0.7
    if side == 'top':
        y -= OH * 0.55 * fly
    else:
        x += (OW * 0.42 * fly) * (1 if side == 'right' else -1)
    # a slow bob afterwards, so it does not sit there like a sticker
    y += math.sin(t * 6.28 * 0.8 + rnd.uniform(0, 6.28)) * OH * 0.012
    fn(d, x, y, r, chart_col(2))"""
b = """    # no swing-in from the edge and no bobbing: it pops up where it lands and
    # stays perfectly still (people found the sliding distracting)
    fn(d, x, y, r, chart_col(2))"""
if a not in s:
    raise SystemExit("could not find the spot in " + p)
s = s.replace(a, b) + "\n" + MARK + "\n"
open(p, "w", encoding="utf-8").write(s)
print("patched:", p)
