# -*- coding: utf-8 -*-
"""Does THIS machine's Synfig render the documents this app writes?

Separate from check_synfig.bat, which only asks whether the binary exists
and reports a version. This asks the question that actually matters: the
.sif format was verified against 1.5.1 and yours may be something else, so
build a real document - a real pose, out of the real renderer - render it,
and look at what came back.

Run:  python tools/test_synfig_render.py
"""
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'vm'),
                os.path.join(ROOT, 'vm', 'style_sketch')]

FAILS = []


def ok(cond, what, detail=""):
    print("  %-52s %s" % (what, "ok" if cond else "FAILED"))
    if detail and not cond:
        print("      " + str(detail).replace("\n", "\n      ")[:500])
    if not cond:
        FAILS.append(what)


def main():
    print("\nSynfig round trip, on this machine")
    print("-" * 62)
    from synfig import adapter
    st = adapter.check()
    ok(st['ok'], "synfig is there and runs", st.get('message'))
    if not st['ok']:
        return 1
    print("      %s  (%s)" % (st['version'], st['exe']))

    import horizontal as H
    from synfig import sif, export, deform, anim

    # ---- the simplest possible document ------------------------------
    doc = sif.canvas([sif.solid((255, 255, 255), 'bg'),
                      sif.circle(0.0, 0.0, 0.7, (200, 60, 50), 'blob'),
                      sif.outline([(-1.0, -0.8), (0.0, -0.2), (1.0, -0.8)],
                                  0.08, (26, 24, 26), 'line')],
                     320, 180, 4.0, 24.0, 5)
    try:
        f, _hit = adapter.render(doc, 320, 180, 24.0, 6, cache=False)
        ok(len(f) == 6, "a plain document renders the right frame count",
           "got %d" % len(f))
        from PIL import Image
        with Image.open(f[0]) as im:
            ok(im.size == (320, 180), "and at the size asked for", im.size)
            px = im.convert('RGB').getpixel((160, 90))
            ok(abs(px[0] - 200) < 40 and px[1] < 110,
               "and the colours are ours", px)
    except Exception as e:
        ok(False, "a plain document renders", e)
        return 1

    # ---- a real character, out of the real renderer -------------------
    for style in ('doodle', 'sketch', 'pastel'):
        try:
            H.set_theme(style)
            H.set_format(640, 360, 2)
            rig = export.Rig(style, 640, 360, 2, ground=0.90, size=2.55)
            stand = rig.pose('stand')
            crouch = deform.crouch(stand, 300, lean=18)
            png, n, rr = rig.head_png(
                os.path.join(ROOT, '.cache', 'face_%s.png' % style))
            keys = [(0.0, stand, 'halt'), (0.5, crouch, 'clamped'),
                    (1.0, crouch, 'halt')]
            body = anim.build_body(rig, keys, 'sam')
            face = anim.build_faces(rig, keys, {'calm': (png, n, rr)},
                                    [(0.0, 'calm')], 'sam')
            grp = sif.group(body + face, 'sam')
            d = sif.canvas([sif.solid((198, 214, 224), 'sky'), grp],
                           640, 360, export.UNITS_H, 24.0, 11)
            t0 = time.time()
            fr, _h = adapter.render(d, 640, 360, 24.0, 12, cache=False)
            dt = time.time() - t0
            import numpy as np
            from PIL import Image
            a = np.asarray(Image.open(fr[0]).convert('L'))
            b = np.asarray(Image.open(fr[-1]).convert('L'))
            ink0 = int((a < 90).sum())
            moved = int(np.abs(a.astype(int) - b.astype(int)).mean() > 1.0)
            ok(len(fr) == 12 and ink0 > 300 and moved,
               "%-8s character renders and MOVES (%.1fs)" % (style, dt),
               "frames=%d ink=%d moved=%s" % (len(fr), ink0, bool(moved)))
        except Exception as e:
            ok(False, "%-8s character renders" % style, e)

    # ---- the cache ----------------------------------------------------
    try:
        t0 = time.time(); adapter.render(doc, 320, 180, 24.0, 6); c1 = time.time()-t0
        t0 = time.time(); _f, hit = adapter.render(doc, 320, 180, 24.0, 6); c2 = time.time()-t0
        ok(hit and c2 < c1, "the cache is used on an identical render",
           "%.2fs then %.2fs, cached=%s" % (c1, c2, hit))
        doc2 = doc.replace("0.700000", "0.500000")
        _f2, hit2 = adapter.render(doc2, 320, 180, 24.0, 6)
        ok(not hit2, "and not used when the document changes")
    except Exception as e:
        ok(False, "the cache behaves", e)

    print("-" * 62)
    if FAILS:
        print("%d FAILED:" % len(FAILS))
        for f in FAILS:
            print("   -", f)
        print("\nThe .sif format this app writes does not fully agree with")
        print("Synfig %s. Send me this output." % st['version'])
        return 1
    print("All good. Synfig %s renders everything this app writes."
          % st['version'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
