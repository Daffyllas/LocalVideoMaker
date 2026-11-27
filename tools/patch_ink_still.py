"""inkline look: pop-up objects, labels and titles no longer jump left-right.
Their spot was re-chosen on every frame as 'the place farthest from the faces';
a person sways, so the choice flipped back and forth. It is now chosen once
per shot and kept. Idempotent."""
import sys, os
p = os.path.join(sys.argv[1] if len(sys.argv) > 1 else ".", "vm", "style_sketch", "inkline.py")
s = open(p, encoding="utf-8").read()
MARK = "# ---- ink still patch"
if MARK in s:
    print("already patched:", p); sys.exit()
a = '''    def free_slot(cands, w, h):
        """The candidate box centre farthest from every face on screen."""
        best, score = cands[0], -1
        for cx_, cy_ in cands:
            dmin = min([math.hypot(cx_ - fx, cy_ - fy) - (w + h) / 4 for fx, fy in faces] + [9999])
            if dmin > score:
                best, score = (cx_, cy_), dmin
        return best'''
b = '''    def free_slot(cands, w, h):
        """The candidate box centre farthest from every face on screen -
        chosen on the shot's first frame and then KEPT, so it never flips
        from side to side as the person sways."""
        _k = (str(b.get("id")), tuple((round(c[0]), round(c[1])) for c in cands), round(w), round(h))
        if _k in _FREE_SLOT:
            return _FREE_SLOT[_k]
        best, score = cands[0], -1
        for cx_, cy_ in cands:
            dmin = min([math.hypot(cx_ - fx, cy_ - fy) - (w + h) / 4 for fx, fy in faces] + [9999])
            if dmin > score:
                best, score = (cx_, cy_), dmin
        _FREE_SLOT[_k] = best
        return best'''
if a not in s:
    raise SystemExit("could not find free_slot in " + p)
s = s.replace(a, b, 1)
s = s + "\n_FREE_SLOT = {}     # (shot id, candidates, size) -> the spot picked on its first frame\n" + MARK + "\n"
open(p, "w", encoding="utf-8").write(s)
print("patched:", p)
