"""Find and remove the thin horizontal line the picture engine sometimes leaves
straight across the middle of a picture (it finishes the picture in two halves
when the graphics card is short of memory).
    python tools\\fix_seam.py <folder or png> [...]      fixes files in place
Only touches a picture when the line is really there."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image


def seam_rows(a):
    """-> the rows of the middle line, or [] if the middle is clean."""
    g = a.astype(float).mean(axis=2) if a.ndim == 3 else a.astype(float)
    d = np.abs(np.diff(g, axis=0)).mean(axis=1)
    h = g.shape[0]
    c = h // 2
    lo, hi = max(0, c - 12), min(len(d), c + 12)
    best, at = 0.0, None
    for i in range(c - 4, c + 3):
        ring = np.concatenate([d[lo:i - 2], d[i + 3:hi]])
        s = d[i] / (np.median(ring) + 1.0)
        if s > best:
            best, at = s, i
    if at is None or best < 1.8:
        return []
    return list(range(at - 5, at + 7))          # a band either side of the jump, blended smoothly


def heal(path):
    im = Image.open(path)
    mode = im.mode
    a = np.asarray(im.convert("RGB")).copy()
    rows = seam_rows(a)
    if not rows:
        return False
    top, bot = rows[0] - 1, rows[-1] + 1
    for k, r in enumerate(rows, 1):
        t = k / (len(rows) + 1)
        w = 0.5 - 0.5 * np.cos(np.pi * min(1.0, 2 * min(t, 1 - t)))   # 0 at the band edges, 1 in the middle
        mix = a[top] * (1 - t) + a[bot] * t
        a[r] = (a[r] * (1 - w) + mix * w).astype(np.uint8)
    out = Image.fromarray(a)
    if mode != "RGB":
        out = out.convert(mode)
    out.save(path)
    return True


if __name__ == "__main__":
    n = 0
    for arg in sys.argv[1:] or ["."]:
        p = Path(arg)
        files = sorted(p.rglob("*.png")) if p.is_dir() else [p]
        for f in files:
            if heal(f):
                n += 1
                print("  fixed the middle line:", f)
    print("%d picture(s) fixed" % n)
