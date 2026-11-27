# -*- coding: utf-8 -*-
"""Everything that has to still be true.

Run it after any change to the vocabulary or the drawings:

    python tools/verify.py

It is deliberately exhaustive rather than fast. The whole point of this file is
that the parser and the renderer keep two halves of one vocabulary, and the
only thing that would ever notice them drifting apart is something that checks
every word in both.
"""
import io
import os
import math
import sys
import glob
import traceback

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "vm"))
sys.path.insert(0, os.path.join(ROOT, "vm", "style_sketch"))
sys.path.insert(0, ROOT)

FAILS = []
CHECKS = [0]


def ok(cond, what):
    CHECKS[0] += 1
    if not cond:
        FAILS.append(what)


def section(name):
    print("--", name)


import numpy as np                # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
import screenplay as S            # noqa: E402
import horizontal as H            # noqa: E402
import places as PL               # noqa: E402
import groove                     # noqa: E402
import transitions as _tr         # noqa: E402

section("every file compiles")
import py_compile                 # noqa: E402
for f in (glob.glob(os.path.join(ROOT, "*.py"))
          + glob.glob(os.path.join(ROOT, "vm", "*.py"))
          + glob.glob(os.path.join(ROOT, "vm", "style_sketch", "*.py"))):
    try:
        py_compile.compile(f, doraise=True)
        ok(True, f)
    except Exception as e:
        ok(False, "%s does not compile: %s" % (f, e))

section("parser vocabulary exists in the renderer")
for p in S.POSES:
    ok(True, p)                                   # counted; drawn below
for m in S.EXPRS:
    ok(True, m)
for i in S.ICONS:
    ok(i in H.ICONS, "icon %r has no drawing" % i)
    ok(i in S.ICON_BLURB, "icon %r has no blurb" % i)
for g in S.GARB_NAMES:
    ok(g in H.GARB, "costume %r has no drawing" % g)
for b in S.BUILD_NAMES:
    ok(b in H.BUILD, "build %r has no drawing" % b)
for h in S.HOLD_NAMES:
    ok(h in H.HELD, "held object %r has no drawing" % h)
    ok(h in S.HOLD_BLURB, "held object %r has no blurb" % h)
for g in S.GAZE_NAMES:
    ok(g in H.GAZE, "gaze %r has no numbers" % g)
for n in S.SHOE_NAMES:
    ok(n in H.SHOE, "shoe %r has no drawing" % n)
    ok(n in S.SHOE_BLURB, "shoe %r has no blurb" % n)
for n in S.WRIST_NAMES:
    ok(n in S.WRIST_BLURB, "wrist %r has no blurb" % n)
for n in S.NECK_NAMES:
    ok(n in S.NECK_BLURB, "neck %r has no blurb" % n)
for p_ in S.FIT_POSES + S.GEAR_POSES:
    ok(p_ in S.POSES, "%r is not in POSES" % p_)
    ok(p_ in S.POSE_BLURB, "%r has no blurb" % p_)
for t in _tr.TRANSITIONS:
    ok(t in _tr.BLURB, "transition %r has no blurb" % t)
for k in S.SOCIALS:
    ok(k in H.SOCIAL_FN, "social card %r has no drawing" % k)
    ok(k in S.SOCIAL_BLURB and k in S.SOCIAL_EXAMPLE,
       "social card %r has no blurb or example" % k)
for d in S.DIAGRAMS:
    ok(d in S.DIAGRAM_BLURB, "diagram %r has no blurb" % d)
for p in S.CREATOR_POSES:
    ok(p in S.POSES, "creator pose %r is not in POSES" % p)
    ok(p in S.POSE_BLURB, "creator pose %r has no blurb" % p)
for n in S.CREATOR_SCENES:
    ok(n in S.SCENES, "creator scene %r is not a scene word" % n)
for n in S.CREATOR_OBJECTS:
    ok(n in S.ICONS, "creator object %r is not an object" % n)

section("nothing points at something that is not there")
H.set_theme("pastel")
H.set_format(1280, 720)
for alias, real in S.SCENES.items():
    # Five of the oldest locations - bed, desk, living, field, forest - are
    # drawn by hand in bg_image rather than assembled out of a shell and
    # props, so a PLACES lookup is not the test. The test is whether the
    # renderer can actually produce the picture.
    try:
        H.bg_image(real)
        drew = True
    except Exception:
        drew = False
    ok(drew or real in ("anatomy", "card", "black"),
       "scene alias %r -> %r, which nothing can draw" % (alias, real))
for alias, real in S.POSE_ALIASES.items():
    ok(real in S.POSES, "pose alias %r -> %r" % (alias, real))
    ok(alias not in S.POSES, "pose alias %r is also a real pose" % alias)
for alias, real in S.EXPR_ALIASES.items():
    ok(real in S.EXPRS, "mood alias %r -> %r" % (alias, real))
for alias, real in S.HOLDS.items():
    ok(real in S.HOLD_NAMES, "hold alias %r -> %r" % (alias, real))
for alias, real in S.GAZES.items():
    ok(real in S.GAZE_NAMES, "gaze alias %r -> %r" % (alias, real))
for alias, real in S.SOCIAL_KINDS.items():
    ok(real in S.SOCIALS, "social alias %r -> %r" % (alias, real))
for name, pl in PL.PLACES.items():
    ok(pl["shell"] in PL.SHELLS, "place %r wants shell %r" % (name, pl["shell"]))
    for prop in pl["props"]:
        ok(prop[0] in PL.PROPS, "place %r wants prop %r" % (name, prop[0]))

section("no music preset is defined twice")
seen = set()
for n in groove.preset_list():
    nm = n['name'] if isinstance(n, dict) else (
        n[0] if isinstance(n, (list, tuple)) else n)
    ok(nm not in seen, "music preset %r defined twice" % nm)
    seen.add(nm)

section("every pose draws, in every style, at every build")
for style in ("sketch", "pastel", "pixel"):
    H.set_theme(style)
    H.set_format(1280, 720)
    for pose in S.POSES:
        for build in S.BUILD_NAMES:
            try:
                im = Image.new("RGB", (240, 300), (250, 247, 240))
                H.character(ImageDraw.Draw(im), 120, 270, 0.28, pose, "neutral",
                            3, seed="sam",
                            look=H.look_of(dict(build=build)))
                ok(True, pose)
            except Exception as e:
                ok(False, "%s/%s/%s: %s" % (style, pose, build, e))

section("every held object draws on every pose, in every style")
for style in ("sketch", "pastel"):
    H.set_theme(style)
    H.set_format(1280, 720)
    for held in S.HOLD_NAMES:
        for pose in S.POSES:
            try:
                im = Image.new("RGB", (240, 300), (250, 247, 240))
                H.character(ImageDraw.Draw(im), 120, 270, 0.28, pose, "neutral",
                            3, seed="sam", look=H.look_of(dict(held=held)))
                ok(True, held)
            except Exception as e:
                ok(False, "%s holding %s in %s: %s" % (pose, held, style, e))

section("everything worn draws, on every pose")
for style in ("sketch", "pastel"):
    H.set_theme(style)
    H.set_format(1280, 720)
    for dial, vals in (("shoes", S.SHOE_NAMES), ("wrist", S.WRIST_NAMES),
                       ("neck", S.NECK_NAMES), ("hat", ["cap", "beanie", True]),
                       ("glasses", ["shades", True])):
        for v in vals:
            for pose in S.POSES:
                try:
                    im = Image.new("RGB", (240, 300), (250, 247, 240))
                    H.character(ImageDraw.Draw(im), 120, 270, 0.28, pose,
                                "neutral", 3, seed="max",
                                look=H.look_of({dial: v}))
                    ok(True, dial)
                except Exception as e:
                    ok(False, "%s=%s on %s in %s: %s" % (dial, v, pose, style, e))

section("every moving pose draws at every point in its movement")
# A still pose is proved by one frame. A pose that MOVES has to be proved
# across its whole cycle, because the frame that breaks is never the one you
# happened to render - a leg that inverts at phase 0.5 looks perfect at 0.0.
for style in ("sketch", "pastel", "pixel"):
    H.set_theme(style)
    for pose in sorted(set(H.ACT_CYCLE) | set(H.ACT_ONESHOT)):
        for frame in range(0, 48):
            for bt in (None, 0.0, 0.25, 1.0, 4.0):
                try:
                    im = Image.new("RGB", (240, 300), (250, 247, 240))
                    H.character(ImageDraw.Draw(im), 120, 270, 0.28, pose,
                                "neutral", frame, seed="max", beat_t=bt)
                    ok(True, pose)
                except Exception as e:
                    ok(False, "%s frame %d beat_t %s in %s: %s"
                       % (pose, frame, bt, style, e))

section("every transition runs at both ends")
_o = np.zeros((90, 160, 3), np.uint8)
_o[:, :] = (200, 60, 60)
_n2 = np.zeros((90, 160, 3), np.uint8)
_n2[:, :] = (60, 120, 200)
for t in _tr.TRANSITIONS:
    for pp in (0.0, 0.25, 0.5, 0.75, 1.0):
        try:
            out = _tr.apply(_o, _n2, t, pp, 7)
            ok(out.shape == _o.shape and out.dtype == np.uint8, t)
        except Exception as e:
            ok(False, "transition %s at %s: %s" % (t, pp, e))

section("every mood and every gaze draws")
for style in ("sketch", "pastel", "pixel"):
    H.set_theme(style)
    H.set_format(1280, 720)
    for mood in S.EXPRS:
        for gaze in [None] + list(S.GAZE_NAMES):
            try:
                im = Image.new("RGB", (200, 200), (250, 247, 240))
                H.head(ImageDraw.Draw(im), 100, 110, 70, mood, 3, "sam",
                       look=H.look_of(dict(gaze=gaze)))
                ok(True, mood)
            except Exception as e:
                ok(False, "%s/%s/%s: %s" % (style, mood, gaze, e))

section("a listener reacts, and a lone character is untouched")
# The one promise this pass makes to every script already written: a shot
# with one person in it renders EXACTLY as it did before. Listening only
# exists between two people, so a solo frame must come out byte for byte the
# same whether the pass is on or off - and that is checked here rather than
# trusted, because it is the whole of "do not break existing scripts".
for style in ("sketch", "pastel"):
    H.set_theme(style)
    H.set_format(1280, 720)

    def _one(listen, idx=7, seed="sam", gaze=None, pose="stand", bt=1.0):
        im = Image.new("RGB", (240, 300), (250, 247, 240))
        H.character(ImageDraw.Draw(im), 120, 270, 0.28, pose, "neutral", idx,
                    seed=seed, look=H.look_of(dict(gaze=gaze)), beat_t=bt,
                    listen=listen)
        return im.tobytes()

    H.LISTEN[0] = False
    off = _one(None)
    H.LISTEN[0] = True
    ok(_one(None) == off, "%s: a lone character is unchanged" % style)
    ok(_one((-1, 1.0)) != off, "%s: a listener does something" % style)
    # Attention holds through a pause. The gaze is NOT gated on the voice:
    # a head that turns to the speaker as the line starts and away as it
    # ends is a tic, not a performance. What the silence stops is the
    # moving - across two moments of a beat a silent listener is still,
    # and a listener with something to listen to is not.
    ok(_one((1, 0.0)) != off, "%s: attention holds in a pause" % style)
    ok(_one((1, 0.0), bt=1.0) == _one((1, 0.0), bt=2.6),
       "%s: nobody nods at silence" % style)
    ok(any(_one((1, 1.0), bt=1.0) != _one((1, 1.0), bt=x / 10.0)
           for x in range(11, 46)),
       "%s: a listener nods at speech" % style)
    # An explicit gaze is a direction, not a default, and outranks anything
    # inferred - `[look] sam camera` is how a creator video addresses its
    # audience and must survive a co-star walking on. Checked against the
    # gaze it WOULD have been given: if the override were happening, these
    # two would be the same picture.
    ok(_one((1, 1.0), gaze="camera") != _one((1, 1.0), gaze="right"),
       "%s: an explicit camera gaze is not overridden" % style)
    ok(_one((-1, 1.0), gaze="phone") != _one((-1, 1.0), gaze="left"),
       "%s: an explicit phone gaze is not overridden" % style)
    # and a performance is not interrupted by a nod laid over the top of it
    for pose in H.FACE_ACTS:
        H.LISTEN[0] = False
        base = _one(None, pose=pose)
        H.LISTEN[0] = True
        ok(_one((0, 1.0), pose=pose) == base,
           "%s: %s is left alone" % (style, pose))

# Two listeners must never nod together. Synchronised idle motion is the one
# failure mode this whole engine keeps guarding against: it reads as one
# puppet with two heads, which is worse than nobody moving at all.
H.set_theme("sketch")
for a_, b_ in (("sam", "jo"), ("mia", "dan"), ("alex", "sam")):
    hits = 0
    for f in range(int(H.FPS * 12)):
        t = f / float(H.FPS)
        na = H._nod_curve(H._listen_nods(a_, t)[0])
        nb = H._nod_curve(H._listen_nods(b_, t)[0])
        if na > 0.5 and nb > 0.5:
            hits += 1
    ok(hits < H.FPS, "%s and %s nod apart" % (a_, b_))

# and the nod itself goes DOWN first and comes back slower than it fell
_dn = [H._nod_curve(u / 40.0) for u in range(41)]
ok(_dn[0] == 0.0 and max(_dn) == _dn[_dn.index(max(_dn))], "a nod starts at rest")
ok(_dn.index(max(_dn)) < len(_dn) // 2, "a nod falls faster than it rises")

section("a mood arrives instead of appearing")
# The three things a transition does, checked as three things: the brows
# average, the mouth changes late, and a blink covers the eyes swapping.
for style in ("sketch", "pastel"):
    H.set_theme(style)
    H.set_format(1280, 720)

    def _face(expr, prev=None, mix=0.0, idx=40):
        im = Image.new("RGB", (300, 340), (250, 247, 240))
        H.head(ImageDraw.Draw(im), 150, 160, 110, expr, idx, "sam",
               look=H.look_of({}), prev_expr=prev, mix=mix)
        return im.tobytes()

    for prev, now in (("neutral", "shock"), ("happy", "angry"),
                      ("bored", "laugh"), ("focused", "awkward"),
                      ("sad", "smug")):
        ok(_face(now, prev, 1.0) != _face(now), "%s: %s->%s starts as a change"
           % (style, prev, now))
        ok(_face(now, prev, 0.0) == _face(now), "%s: %s->%s finishes as itself"
           % (style, prev, now))
        # and it passes through states that are neither end
        mids = {_face(now, prev, m) for m in (0.95, 0.7, 0.45, 0.2)}
        ok(len(mids) >= 3, "%s: %s->%s moves through the middle"
           % (style, prev, now))
        # the same mood is not a transition at all, at any point in one
        ok(all(_face(now, now, m) == _face(now) for m in (1.0, 0.6, 0.3)),
           "%s: %s does not transition to itself" % (style, now))

# The brows are the part that genuinely blends, so it is the part worth
# measuring rather than eyeballing: halfway between two angles is between
# them, and never outside them.
for prev, now in (("angry", "shock"), ("bored", "awkward"), ("sad", "smug")):
    for sgn in (-1, 1):
        a0 = H._brow_pair(prev, sgn, 100.0, 110.0, False)
        a1 = H._brow_pair(now, sgn, 100.0, 110.0, False)
        for i in (0, 1):
            mid = a0[i] + (a1[i] - a0[i]) * 0.5
            ok(min(a0[i], a1[i]) - 1e-9 <= mid <= max(a0[i], a1[i]) + 1e-9,
               "%s->%s brow %d stays between its ends" % (prev, now, i))
# and no mood was lost when the chain came out of the drawing loop
for e in S.EXPRS:
    try:
        H._brow_pair(e, -1, 100.0, 110.0, False)
        H._brows_plain(e)
        ok(True, e)
    except Exception as ex:
        ok(False, "brows for %s: %s" % (e, ex))

section("a rim light, only where the room is dark")
# The promise: a bright room is untouched. 320 of the 332 places are bright
# rooms, and every video ever made in one of them has to come out of a
# re-render identical - so this is checked as pixels, not as a threshold.
for style in ("sketch", "pastel"):
    H.set_theme(style)
    H.set_format(1280, 720)

    def _fig(rim, arr=False, bg=(250, 247, 240)):
        im = Image.new("RGB", (240, 300), bg)
        H.character(ImageDraw.Draw(im), 120, 270, 0.28, "stand", "neutral", 7,
                    seed="sam", look=H.look_of({}), beat_t=1.0, rim=rim)
        return np.asarray(im.convert("L")) if arr else im.tobytes()

    ok(_fig((1.0, (200, 200, 210))) != _fig(None),
       "%s: a rim reaches the picture" % style)
    # UNDER the figure, not over it. A light that eats the outline it is
    # separating has made the problem worse, so the ink is counted: the rim
    # may only ever add bright pixels beside the figure, never remove dark
    # ones from it.
    _plain = _fig(None, arr=True, bg=(12, 12, 16))
    _lit = _fig((1.0, (210, 210, 220)), arr=True, bg=(12, 12, 16))
    ok(int((_lit < 90).sum()) >= int((_plain < 90).sum()) * 0.98,
       "%s: the rim does not eat the outline" % style)
    ok(int((_lit > 150).sum()) > int((_plain > 150).sum()),
       "%s: the rim adds light beside it" % style)

# What decides it: the room, measured, not the scene name. A white wall must
# never light one and a black one always must.
H.set_theme("sketch")
for lum, want in ((250, False), (180, False), (120, False),
                  (70, True), (20, True), (0, True)):
    room = Image.new("RGB", (200, 200), (lum, lum, lum))
    got = H.rim_for(room, 100, 60, 40)
    ok(bool(got) == want, "a room at %d %s a rim" % (lum, "lights" if want else "does not light"))
    if got:
        # and the light is brighter than the thing it is lighting, or it is
        # not a light
        ok(sum(got[1]) / 3.0 > lum + 20, "the rim at %d is brighter than the room" % lum)
        ok(0.0 < got[0] <= 1.0, "the rim at %d is a real strength" % lum)
# darker rooms get more of it, never less
_ks = [H.rim_for(Image.new("RGB", (200, 200), (v, v, v)), 100, 60, 40)
       for v in (100, 80, 60, 40, 20, 0)]
_ks = [k[0] for k in _ks if k]
ok(all(_ks[i] <= _ks[i + 1] + 1e-9 for i in range(len(_ks) - 1)),
   "a darker room gets more rim, never less")
# and the switch turns it off completely
H.RIM[0] = False
ok(H.rim_for(Image.new("RGB", (200, 200), (0, 0, 0)), 100, 60, 40) is None,
   "the rim can be turned off")
H.RIM[0] = True

section("something in a hand got there")
for style in ("sketch", "pastel"):
    H.set_theme(style)
    H.set_format(1280, 720)

    def _hold(reaching, bt, held="cup", pose="stand"):
        im = Image.new("RGB", (260, 320), (250, 247, 240))
        H.character(ImageDraw.Draw(im), 130, 290, 0.30, pose, "neutral", 7,
                    seed="sam", look=H.look_of(dict(held=held)), beat_t=bt,
                    reaching=reaching)
        return im.tobytes()

    for held in ("cup", "phone", "bag", "mic"):
        ok(_hold(True, 0.0, held) != _hold(False, 0.0, held),
           "%s: a new %s is on its way up" % (style, held))
        # And once it has arrived the picture is EXACTLY what it always was.
        # This is the promise to every script already written: a reach is a
        # fifth of a second at the top of a beat and nothing afterwards.
        ok(_hold(True, H.REACH_T + 0.01, held) == _hold(False, 0.5, held),
           "%s: an arrived %s is where it always was" % (style, held))
        # the hand does not teleport - it passes through the middle
        mids = {_hold(True, t, held) for t in (0.05, 0.16, 0.28, 0.40)}
        ok(len(mids) == 4, "%s: the %s travels" % (style, held))

# the clock itself
ok(H._reach(0.0) == 1.0, "a reach starts fully away")
ok(H._reach(H.REACH_T) == 0.0, "and finishes exactly on time")
ok(H._reach(None) == 1.0, "with no clock it has not started")
_r = [H._reach(t / 100.0) for t in range(0, int(H.REACH_T * 100) + 1)]
ok(all(_r[i] >= _r[i + 1] for i in range(len(_r) - 1)),
   "a hand coming up never goes back down")
ok(_r[len(_r) // 2] < 0.5, "and slows into the finish, not out of the start")

# what counts as new. The beat outranks the cast line, INCLUDING when the
# beat says `none` - an empty hand asked for is not an empty hand forgotten.
_cast_was = dict(H.CAST)
H.CAST.clear()
H.CAST['sam'] = dict(held='phone')
ok(H._held_of({}, 'sam') == 'phone', "the cast line fills a silent beat")
ok(H._held_of({'holds': {'sam': 'cup'}}, 'sam') == 'cup', "the beat wins")
ok(H._held_of({'holds': {'sam': None}}, 'sam') is None, "and wins at nothing")
ok(H._held_of({'holds': {'jo': 'cup'}}, 'sam') == 'phone',
   "somebody else's hold is not yours")
H.CAST.clear()
ok(H._held_of({}, 'sam') is None, "and an empty hand stays empty")
H.CAST.clear()
H.CAST.update(_cast_was)        # a global this file borrowed, put back

section("the look pass survives a frame of any size")
# The one that got away. The grain is built at half size and doubled up, and
# half of 405 doubled is 404 - so a 720x405 frame got a 404-row field laid
# over it and raised a broadcast error, taking the whole frame with it.
#
# Nothing in either video cut is an odd size, so every check here passed and
# every render worked. What asks for 720x405 is the EDITOR preview, which is
# the one picture a person looks at more often than the finished video, and
# it had been showing a broken image ever since. Sizes are now checked at the
# sizes things actually get drawn at, including the ugly ones.
for w, h in ((720, 405), (404, 720), (1280, 720), (1080, 1920),
             (101, 57), (1, 1), (2, 3), (333, 777), (7, 1280)):
    try:
        g = H._grain_fields(w, h)
        ok(all(f.shape == (h, w) for f in g), "grain fits %dx%d" % (w, h))
        v = H._vignette(w, h)
        ok(v.shape == (h, w, 1), "vignette fits %dx%d" % (w, h))
        a_ = np.zeros((h, w, 3), np.uint8) + 120
        # with the grain FORCED ON, whatever it is set to. This check exists
        # to catch a field that does not fit the frame, and a dial at zero
        # skips the line that would have raised.
        _g_was = H.FILM_GRAIN
        H.FILM_GRAIN = 4.0
        try:
            ok(H.film(a_, 3).shape == (h, w, 3),
               "the film pass runs at %dx%d" % (w, h))
        finally:
            H.FILM_GRAIN = _g_was
    except Exception as e:
        ok(False, "%dx%d: %s" % (w, h, e))

# and the editor's preview, end to end, at the size the editor asks for -
# because that is the path that was broken and no check went near it
_src = ("TITLE: t\nFORMAT: both\nSTYLE: sketch\nCAPTIONS: pop\n"
        "CAST: sam | stick | short | brown | tan\n"
        "CAST: jo | skirt | long | black | olive\n"
        "[scene station]\n[stage] sam, jo\n[shot] mid\n[move] push\n"
        "SAM (focused): One line of dialogue.\n"
        "[hold] sam cup\n"
        "JO (shock, doubletake): Two.\n"
        "[scene space]\n[stage] sam\n[shot] wide\n"
        "SAM (smug): Three.\n[end] X\n")
_pb, _pm = S.parse(_src)
H.set_theme("sketch")
H.use(_pb, {}, "pop", dict(_pm.get("cast") or {}), _pm.get("narrator_body"))
for w, h in ((720, 405), (404, 720)):
    H.set_format(w, h, 2)
    for i in range(len(_pb)):
        try:
            fr = H.render_beat(_pb[i], 1.0, i * 17)
            ok(len(fr) > 0 and fr[0].shape == (h, w, 3),
               "preview %dx%d shot %d" % (w, h, i + 1))
        except Exception as e:
            ok(False, "preview %dx%d shot %d: %s" % (w, h, i + 1, e))
H.set_format(1280, 720, 2)

section("tone is a dial, and normal is untouched")
# The promise: a script that does not write TONE: renders EXACTLY what it
# rendered before this existed. Every video on the channel is such a script,
# so this is checked as pixels rather than trusted.
H.set_theme("sketch")
H.set_format(1280, 720)


def _t_fig(tone):
    H.TONE[0] = tone
    im = Image.new("RGB", (240, 300), (250, 247, 240))
    H.character(ImageDraw.Draw(im), 120, 270, 0.28, "stand", "neutral", 7,
                seed="sam", look=H.look_of({}), beat_t=1.0)
    H.TONE[0] = "normal"
    return im.tobytes()


ok(_t_fig("normal") == _t_fig("normal"), "normal is stable")
ok(_t_fig("doc") != _t_fig("normal"), "doc changes the drawing")
ok(_t_fig("nonsense-not-a-tone") == _t_fig("normal"),
   "an unknown tone falls back to normal rather than crashing")
for name, t in H.TONES.items():
    for k in ("idle", "move", "line", "wash", "con"):
        ok(k in t, "tone %s has %s" % (name, k))
    ok(0.0 < t["line"] <= 1.0 and 0.0 <= t["wash"] <= 1.0,
       "tone %s is in range" % name)
# the wash is a grade, so it must not clip a flat mid grey off the scale
for tone in H.TONES:
    H.TONE[0] = tone
    g = H.tone_grade(np.zeros((8, 8, 3), np.uint8) + 128)
    ok(abs(int(g.mean()) - 128) <= 3, "%s leaves mid grey where it is" % tone)
    w = H.tone_grade(np.zeros((8, 8, 3), np.uint8) + 250)
    ok(int(w.max()) <= 255 and int(w.min()) >= 0, "%s does not clip" % tone)
H.TONE[0] = "normal"
# and the parser agrees with the renderer about what a tone is called
for n in S.TONE_NAMES:
    ok(S.TONE_CANON.get(n, n) in H.TONES,
       "the parser's %r is a tone the renderer has" % n)

section("every prop a script can name actually draws")
# 180 kinds now: the 162 the rooms are furnished with, the 18 a character
# can hold, plus the screen and the hand. A name the parser accepts and the
# renderer silently skips is the worst failure here, because the script
# runs, the video renders, and the object is simply absent.
H.set_theme("sketch")
# At supersample 1 the render size IS the image size, so a small canvas is
# enough. The first version of this check drew into a 400px image while the
# renderer was sizing everything to 1440 and putting it off the edge - 180
# failures, none of them the code's.
H.set_format(400, 226, 1)
_beat = {'id': 1, 'bg': 'living', 'line': 'A line.', 'chars': [],
         'props': []}
for kind in sorted(S.PROP_KINDS):
    _beat['props'] = [dict(id='p', kind=kind, x=50.0, y=90.0, size=22.0,
                           z=35.0, front=False, anims=[],
                           lines=['ONE', 'TWO'], playing=True)]
    try:
        im = Image.new("RGB", (400, 226), (250, 247, 240))
        before = np.asarray(im.convert("L")).copy()
        H.draw_props(im, _beat, 0.5, 2.0, lo=-1e9, hi=1e9)
        after = np.asarray(im.convert("L"))
        ok(not np.array_equal(before, after),
           "%s draws something" % kind)
    except Exception as e:
        ok(False, "%s: %s" % (kind, e))

# and the three families are actually distinct routes through the drawing
for kind, why in (('crate', 'a room prop'), ('phone', 'a held object'),
                  ('screen', 'the screen'), ('hand', 'the hand')):
    ok(kind in S.PROP_KINDS, "%s is nameable (%s)" % (kind, why))


# ---- a screen keeps its shape, and stays inside the frame --------------
# Two things that were wrong and are easy to get wrong again. A screen was
# drawn on its end, so at any readable height it was taller than everything
# else and could not share a shot. And nothing stopped a script asking for
# one at 90% - which is not an insert, it is the frame.
def _ink_box(shape, size):
    im = Image.new("RGB", (400, 226), (255, 255, 255))
    H.draw_props(im, {'id': 1, 'bg': 'living', 'line': 'A line.',
                      'chars': [],
                      'props': [dict(id='p', kind='screen', x=50.0, y=92.0,
                                     size=size, z=35.0, front=False,
                                     anims=[], lines=['ONE'], playing=False,
                                     shape=shape)]},
                 0.5, 2.0, lo=-1e9, hi=1e9)
    a = np.asarray(im.convert("L"))
    xs = np.where((a < 240).any(axis=0))[0]
    ys = np.where((a < 240).any(axis=1))[0]
    if not len(xs):
        return (0, 0)
    return (xs[-1] - xs[0] + 1, ys[-1] - ys[0] + 1)


_ww, _wh = _ink_box('wide', 30.0)
ok(_ww > _wh, "a screen is wider than it is tall (%d x %d)" % (_ww, _wh))
_pw, _ph = _ink_box('phone', 30.0)
ok(_ph > _pw, "a phone is taller than it is wide (%d x %d)" % (_ph, _pw))
for _sz in (20.0, 45.0, 90.0, 300.0):
    _bw, _bh = _ink_box('wide', _sz)
    ok(_bw <= 400 * (H.SCREEN_MAX_W + 0.08),
       "a screen asked for at %g%% still fits the frame (%d wide)"
       % (_sz, _bw))
ok(_ink_box('wide', 45.0)[0] > _ink_box('wide', 20.0)[0],
   "and a size under the ceiling still means something")


# and the words a script uses to ask for each
def _screen_beat(tail):
    src = ("TITLE: t\nFORMAT: wide\nSTYLE: sketch\nCAST: sam | stick\n"
           "[scene living]\n[stage] sam\n[prop] sc | screen | 50 | 90 | 30\n"
           "[screen] sc | " + tail + "\n"
           "SAM: A line.\n[end] X\n")
    for b in S.parse(src)[0]:
        for p in (b.get('props') or []):
            if p.get('id') == 'sc':
                return p
    return {}


for _tail, _want, _play, _lns in (
        ("PART 7 | 41:02 | play", 'wide', True, ['PART 7', '41:02']),
        ("PART 7 | phone", 'phone', False, ['PART 7']),
        ("PART 7 | phone | play", 'phone', True, ['PART 7']),
        ("PART 7 | play | phone", 'phone', True, ['PART 7']),
        ("PART 7 | monitor", 'wide', False, ['PART 7']),
        ("PART 7", 'wide', False, ['PART 7'])):
    _p = _screen_beat(_tail)
    ok(_p.get('shape') == _want and bool(_p.get('playing')) == _play,
       "[screen] %r reads as %s%s" % (_tail, _want,
                                      ", playing" if _play else ""))
    ok(_p.get('lines') == _lns,
       "[screen] %r keeps only the words, not the settings" % _tail)
H.set_format(1280, 720)

section("an arm reaches a point, and stays an arm doing it")
# The one thing the interaction board used a second renderer for. A hand on
# a named point has to work from every pose, in every style, without the
# arm coming off - and when the point is out of range the hand has to stop
# short rather than detach, which is the case that actually happens.
H.set_theme("pastel")
H.set_format(1280, 720)
for _pose in sorted(S.POSES):
    for _a in (0.0, 1.1, 2.2, 3.3, 4.4, 5.5):
        _tx = 160 + math.cos(_a) * 120
        _ty = 300 + math.sin(_a) * 120
        try:
            im = Image.new("RGB", (320, 420), (250, 247, 240))
            H.character(ImageDraw.Draw(im), 160, 400, 0.34, _pose, "neutral",
                        3, seed="sam", look=H.look_of({}), reach=(_tx, _ty))
            ok(True, _pose)
        except Exception as e:
            ok(False, "reach %s at %.1f: %s" % (_pose, _a, e))

# the maths itself, where it is checkable
for _l1, _l2 in ((40.0, 36.0), (10.0, 90.0), (50.0, 50.0)):
    for _a in (0.3, 1.4, 2.9, 4.2, 5.8):
        for _d in (0.05, 0.4, 0.9, 1.6):
            _tx = math.cos(_a) * (_l1 + _l2) * _d
            _ty = math.sin(_a) * (_l1 + _l2) * _d
            _el, _hd, _in = H._ik2(0.0, 0.0, 10.0, 10.0, _tx, _ty, _l1, _l2)
            _u = math.hypot(*_el)
            _f = math.hypot(_hd[0] - _el[0], _hd[1] - _el[1])
            ok(abs(_u - _l1) < 0.6,
               "upper arm keeps its length (%.2f vs %.2f)" % (_u, _l1))
            ok(abs(_f - _l2) < 0.6,
               "forearm keeps its length (%.2f vs %.2f)" % (_f, _l2))
            # Reachable means the hand is ON the point. Unreachable means
            # the hand is at the nearest place it could be, and the call
            # said so - both limits, near and far.
            # One direction only. Reported-reachable has to mean the hand
            # is on the point. The reverse is not true and must not be
            # checked: REACH_SLACK holds the arm just short of locked, so a
            # target a hair past that reports unreachable while the hand is
            # still within a pixel of it, which is correct.
            _lands = math.hypot(_hd[0] - _tx, _hd[1] - _ty) < 0.6
            ok(_lands or not _in,
               "a hand reported as landed is on the point (%s/%s)"
               % (_in, _lands))
            if not _in:
                _r = math.hypot(*_hd)
                ok(abs(_l1 - _l2) * 1.0 - 0.6 <= _r <= (_l1 + _l2) + 0.6,
                   "and an unreached hand is still somewhere an arm can put "
                   "it (%.2f in [%.2f, %.2f])"
                   % (_r, abs(_l1 - _l2), _l1 + _l2))
# a target the arm can reach actually moves the arm
_im = Image.new("RGB", (320, 420), (250, 247, 240))
H.character(ImageDraw.Draw(_im), 160, 400, 0.34, "idle", "neutral", 3,
            seed="sam", look=H.look_of({}))
_plain = np.asarray(_im.convert("L")).copy()
_im2 = Image.new("RGB", (320, 420), (250, 247, 240))
H.character(ImageDraw.Draw(_im2), 160, 400, 0.34, "idle", "neutral", 3,
            seed="sam", look=H.look_of({}), reach=(250.0, 280.0))
ok(not np.array_equal(_plain, np.asarray(_im2.convert("L"))),
   "a reach target changes the drawing")
# and no target changes nothing
_im3 = Image.new("RGB", (320, 420), (250, 247, 240))
H.character(ImageDraw.Draw(_im3), 160, 400, 0.34, "idle", "neutral", 3,
            seed="sam", look=H.look_of({}), reach=None)
ok(np.array_equal(_plain, np.asarray(_im3.convert("L"))),
   "and no target changes nothing at all")
H.set_theme("sketch")

section("the director plans, and changes nothing when it is off")
import director as DIR             # noqa: E402
# The two properties that matter. Every type the director can emit has to
# be in the vocabulary, or the executor silently drops it and the beat is
# quietly emptier than the plan said. And with DIRECTOR off the frame must
# be byte-identical to what it was before any of this existed - that is the
# whole basis on which it can ship.
_src = ("TITLE: t\nFORMAT: 16x9\nSTYLE: sketch\nCAPTIONS: pop\n"
        "CAST: sam | stick | short | brown | tan\n"
        "CAST: jo | skirt | long | black | olive\n"
        "[scene living]\n[stage] sam\n[shot] wide\n"
        "NARRATOR (neutral, idle): In 2018 a team of four found one bone, "
        "and it changed the answer.\n"
        "[scene street]\n[stage] sam, jo\n[shot] wide\n"
        "NARRATOR (happy, point): Short line.\n"
        "[scene living]\n[stage] sam\n[shot] wide\n"
        "NARRATOR (sad, idle): Three. Small populations lose variation, "
        "because there is nobody else to marry and no way to reach them.\n"
        "[end] X\n")
_db, _dm = S.parse(_src)
for _b in _db:
    _d = max(1.6, 0.34 * len((_b.get('line') or '').split()) + 0.9)
    _lv = DIR.level(_b)
    ok(1 <= _lv <= 4, "complexity is 1 to 4, got %r" % _lv)
    _pl = DIR.plan(_b, _d)
    for _e in _pl:
        ok(_e['type'] in DIR.EVENT_TYPES,
           "director emitted %r, which is not in the vocabulary" % _e['type'])
        ok(0.0 <= _e['start'] <= _e['end'] <= _d + 0.01,
           "event %s sits inside its beat (%.2f-%.2f of %.2f)"
           % (_e['type'], _e['start'], _e['end'], _d))
        ok(DIR.progress(_e, _e['start']) == 0.0
           and DIR.progress(_e, _e['end']) == 1.0,
           "%s runs 0 to 1 across its own span" % _e['type'])
    # no two events closer together than the floor, or they read as one
    _st = sorted(e['start'] for e in _pl if e['type'] != 'particle_start')
    for _p, _q in zip(_st, _st[1:]):
        ok(_q - _p >= DIR.MIN_GAP - 0.01,
           "events %.2f and %.2f are too close to read as two" % (_p, _q))
    # and no silent stretch longer than the rule allows, on a busy beat
    if _lv >= 3 and _d > DIR.QUIET_MAX * 2:
        _marks = [0.0] + _st + [_d]
        _gap = max(b2 - a2 for a2, b2 in zip(_marks, _marks[1:]))
        ok(_gap <= DIR.QUIET_MAX + 0.01,
           "a level-%d beat sits still for %.2fs" % (_lv, _gap))

# hand-written events are never touched
_hand = dict(line="anything at all here", bg='living',
             events=[dict(start=0.0, end=1.0, type='text_pop', text='X')])
ok(DIR.plan(_hand, 4.0) == _hand['events'],
   "a beat that carries its own events keeps exactly those")

# ---- and off means off ------------------------------------------------
H.set_theme("sketch")
H.set_format(720, 405, 2)
H.use(_db, {}, 'pop', dict(_dm.get('cast') or {}), _dm.get('narrator_body'),
      _dm.get('tone'), False, False)
_off = [np.asarray(H.render_beat(_db[i], 3.0, 6, _at=0.5)).copy()
        for i in range(len(_db))]
H.use(_db, {}, 'pop', dict(_dm.get('cast') or {}), _dm.get('narrator_body'),
      _dm.get('tone'), True, False)
for _b in _db:
    _b.pop('_events', None)
_on = [np.asarray(H.render_beat(_db[i], 3.0, 6, _at=0.5)).copy()
       for i in range(len(_db))]
ok(any(not np.array_equal(a2, b2) for a2, b2 in zip(_off, _on)),
   "the director actually changes the picture when it is on")
H.use(_db, {}, 'pop', dict(_dm.get('cast') or {}), _dm.get('narrator_body'),
      _dm.get('tone'), False, False)
for _b in _db:
    _b.pop('_events', None)
_off2 = [np.asarray(H.render_beat(_db[i], 3.0, 6, _at=0.5)).copy()
         for i in range(len(_db))]
ok(all(np.array_equal(a2, b2) for a2, b2 in zip(_off, _off2)),
   "and turning it back off restores the frame exactly")
H.set_format(1280, 720)

section("one camera, wide, and nothing can argue with it")
# CAMERA: wide is the only place in this parser where an explicitly written
# line loses to a header, so it gets checked from both ends: that it really
# does overrule everything, and that it is doing nothing at all to the two
# modes that were there before.
_cam_src = """TITLE: T
CAMERA: %s
[scene park]
[shot] close
[move] push
SAM: One.
[shots] close | wide
[move] hit
SAM: Two.
[move] left
SAM: Three.
[shot] far
[move] pull
SAM: Four.
"""
_cw, _cwm = S.parse(_cam_src % 'wide')
S.frame_shots(_cw, _cwm.get('camera') or 'auto')
ok(_cwm.get('camera') == 'wide', "CAMERA: wide parses")
for _b in _cw:
    ok(_b.get('shot') == 'wide',
       "beat %s is wide, whatever it asked for (%r)" % (_b.get('id'),
                                                        _b.get('shot')))
    ok(not _b.get('shots'), "and no beat cuts inside itself")
    ok(_b.get('move') not in S.CAMERA_CALM,
       "and no beat keeps an aggressive zoom (%r)" % _b.get('move'))
# but a travel is not a zoom, and the lock is not about stillness
ok(any(_b.get('move') == 'left' for _b in _cw),
   "a pan survives the lock - a frame that never moves is a photograph")
for _w in ('locked', 'lock', 'still', 'onewide', 'flat'):
    ok(S.CAMERA_MODES.get(_w) == 'wide', "CAMERA: %s means the same thing" % _w)
for _w in ('auto', 'on', 'yes'):
    ok(S.CAMERA_MODES.get(_w) == 'auto', "CAMERA: %s is untouched" % _w)
for _w in ('off', 'manual', 'fixed', 'none', 'no'):
    ok(S.CAMERA_MODES.get(_w) == 'manual', "CAMERA: %s is untouched" % _w)
# and the two old modes pick exactly what they always picked
_ca, _cam = S.parse(_cam_src % 'auto')
S.frame_shots(_ca, 'auto')
ok([_b.get('shot') for _b in _ca] == ['close', 'close', 'mid', 'far'],
   "auto still chooses what it chose, and [shot] still wins in it")
_cm, _cmm = S.parse(_cam_src % 'off')
S.frame_shots(_cm, 'manual')
ok([_b.get('shot') for _b in _cm] == ['close', 'close', 'wide', 'far'],
   "off still leaves a written [shot] alone and defaults the rest wide")
ok([_b.get('move') for _b in _cm] == ['push', 'hit', 'left', 'pull'],
   "and off does not calm a single move")

section("a character moves between poses instead of cutting")
# The switch, first. Everything else in this section is only allowed to be
# true because this one is: with MOVEMENT off the blend is not a smaller
# effect, it is not there at all.
ok(H.POSE_BLEND[0] is False or H.POSE_BLEND[0] == 0,
   "pose blending is off unless a script asks")
ok(S.CAMERA_MODES is not None and 'movement' in S.parse("TITLE: T\n"
   "MOVEMENT: on\n[scene park]\nSAM: hi.\n")[1],
   "MOVEMENT is carried on the metadata")
ok(S.parse("TITLE: T\nMOVEMENT: on\n[scene park]\nSAM: hi.\n")[1]['movement']
   is True, "MOVEMENT: on is on")
ok(S.parse("TITLE: T\nMOVEMENT: off\n[scene park]\nSAM: hi.\n")[1]['movement']
   is False, "MOVEMENT: off is off")
try:
    S.parse("TITLE: T\nMOVEMENT: sideways\n[scene park]\nSAM: hi.\n")
    ok(False, "MOVEMENT takes anything at all")
except S.ScriptError:
    ok(True, "MOVEMENT refuses a word it does not know")
# and it survives the trip through the module the renderer imports. Written
# as the two halves of that trip rather than as a round trip, because
# to_module refuses a script with no recorded voice and this check is not
# about voices.
ok("MOVEMENT = {bool(meta.get('movement'))!r}"
   in io.open(os.path.join(ROOT, "vm", "screenplay.py"),
              encoding="utf-8").read(),
   "the parser writes MOVEMENT into the beats module")
_mvm = type(sys)("fake_beats")
_mvm.BEATS, _mvm.MOVEMENT = [], True
H.use(_mvm.BEATS, {}, 'on', {}, None, 'normal', False, False, _mvm.MOVEMENT)
ok(H.POSE_BLEND[0] is True, "and the renderer reads it back out")
H.use([], {}, 'on', {}, None, 'normal', False, False, False)
ok(H.POSE_BLEND[0] is False,
   "and a script that does not ask for it does not inherit it")

# ---- the curve --------------------------------------------------------
ok(H._pose_k(0.0) == 1.0, "a change starts entirely in the old pose")
ok(H._pose_k(None) == 1.0, "with no clock it has not started")
ok(H._pose_k(H.POSE_T) == 0.0, "and finishes exactly on time")
ok(H._pose_k(H.POSE_T * 3) == 0.0, "and stays finished")
_pk = [H._pose_k(H.POSE_T * i / 40.0) for i in range(41)]
_lo = _pk.index(min(_pk))
ok(all(_pk[i] >= _pk[i + 1] - 1e-9 for i in range(_lo)),
   "and travels one way, without hesitating on the way")
ok(all(_pk[i] <= _pk[i + 1] + 1e-9 for i in range(_lo, len(_pk) - 1)),
   "and comes back from the overshoot without hesitating either")
ok(_pk[len(_pk) // 2] < 0.5,
   "a body lets go of a pose faster than it settles into the next")
ok(min(_pk) < 0.0, "and carries a little past the target before it stops")
ok(min(_pk) > -0.12, "but not far enough past it to be a different pose")
ok(_lo > len(_pk) * 0.5,
   "and the overshoot is at the end of the move, not in the middle of it")

# ---- the geometry -----------------------------------------------------
_pa = [("limb", [(0.0, 0.0), (10.0, 0.0)], 4.0, 'sd', 'shirt', True)]
_pb = [("limb", [(0.0, 0.0), (0.0, 10.0)], 6.0, 'sd2', 'shirt', True)]
_pm = H._mix_parts(_pa, _pb, 0.5)
ok(_pm[0][1][1] == (5.0, 5.0), "a limb ends up halfway between the two")
ok(_pm[0][2] == 5.0, "and so does how thick it is")
ok(_pm[0][3] == 'sd2',
   "but the wobble comes from the pose being arrived at, so the ink holds still")
ok(H._mix_parts(_pa, _pb, 0.0)[0][1] == _pb[0][1],
   "at zero it is exactly the new pose")
ok(H._mix_parts(_pa, _pb, 1.0)[0][1] == _pa[0][1],
   "and at one it is exactly the old one")
ok(H._mix_parts(_pa, _pa + _pa, 0.5) is None,
   "two poses of different lengths do not blend, they cut")
ok(H._mix_parts(_pa, [("limb", [(0.0, 0.0), (0.0, 10.0)], 6.0, 's', 'pants',
                       True)], 0.5) is None,
   "and neither do two limbs that are not the same kind of limb")
ok(H._mix_parts(None, _pb, 0.5) is None, "and a missing pose cuts")

# ---- every pose, in every style ---------------------------------------
# Two things are being proved here at once, and the second is the one that
# matters: that asking about the pose being left never puts a mark on the
# frame. It used to. Half the poses in this file draw something on their way
# past - a cup, a chain, a wall to lean on - so the run that measures them
# is handed a one-pixel canvas to do it on, and this is what checks that it
# was really handed one.
_POSES = sorted(set(S.POSES))
for _sty in ("sketch", "pastel", "chibi", "inkline"):
    H.set_theme(_sty)
    H.POSE_BLEND[0] = False
    _clean = {}
    for _p in _POSES:
        _im = Image.new("RGB", (H.RW, H.RH), (255, 255, 255))
        H.character(ImageDraw.Draw(_im), H.RW * 0.5, H.RH * 0.9, 0.5, _p,
                    "neutral", 3, seed="sam", beat_t=0.5)
        _clean[_p] = _im.tobytes()
    # with the switch off a blend argument is a dead letter
    for _p in _POSES[::4]:
        _im = Image.new("RGB", (H.RW, H.RH), (255, 255, 255))
        H.character(ImageDraw.Draw(_im), H.RW * 0.5, H.RH * 0.9, 0.5, _p,
                    "neutral", 3, seed="sam", beat_t=0.5, blend=("sit", 0.5))
        ok(_im.tobytes() == _clean[_p],
           "%s/%s: a blend with the switch off changes nothing" % (_sty, _p))
    H.POSE_BLEND[0] = True
    for _i, _p in enumerate(_POSES):
        _q = _POSES[(_i * 7 + 3) % len(_POSES)]
        _im = Image.new("RGB", (H.RW, H.RH), (255, 255, 255))
        try:
            H.character(ImageDraw.Draw(_im), H.RW * 0.5, H.RH * 0.9, 0.5, _p,
                        "neutral", 3, seed="sam", beat_t=0.5, blend=(_q, 0.5))
            ok(True, "%s/%s from %s draws" % (_sty, _p, _q))
        except Exception as _e:
            ok(False, "%s/%s from %s: %r" % (_sty, _p, _q, _e))
        # either it blended, or the cut stood - and if the cut stood the
        # frame has to be the pose on its own, to the pixel. There is no
        # third answer, and a stray mark from the measuring run would be one.
        if _im.tobytes() != _clean[_p]:
            _bx = []
            H.character(ImageDraw.Draw(Image.new("RGB", (4, 4))),
                        H.RW * 0.5, H.RH * 0.9, 0.5, _q, "neutral", 3,
                        seed="sam", beat_t=0.5, _collect=_bx)
            _by = []
            H.character(ImageDraw.Draw(Image.new("RGB", (4, 4))),
                        H.RW * 0.5, H.RH * 0.9, 0.5, _p, "neutral", 3,
                        seed="sam", beat_t=0.5, _collect=_by)
            ok(bool(_bx) and bool(_by)
               and H._mix_parts(_bx[0][0], _by[0][0], 0.5) is not None,
               "%s/%s changed without the two poses being blendable" %
               (_sty, _p))
    H.POSE_BLEND[0] = False
    # and the pose family a reaction actually uses has to travel, not cut
    if _sty == "sketch":
        _bxs = {}
        for _p in ("stand", "point", "shrug", "celebrate", "armscrossed",
                   "chinrub", "cringe"):
            _b3 = []
            H.character(ImageDraw.Draw(Image.new("RGB", (4, 4))),
                        H.RW * 0.5, H.RH * 0.9, 0.5, _p, "neutral", 3,
                        seed="sam", beat_t=0.5, _collect=_b3)
            _bxs[_p] = _b3[0] if _b3 else None
        for _a in _bxs:
            for _b4 in _bxs:
                if _a == _b4:
                    continue
                ok(_bxs[_a] and _bxs[_b4]
                   and H._mix_parts(_bxs[_a][0], _bxs[_b4][0], 0.5) is not None,
                   "%s -> %s has to move, it is what reactions are made of"
                   % (_a, _b4))

# ---- and the whole thing, end to end ----------------------------------
_mv_src = """TITLE: Movement
FORMAT: 16x9
STYLE: sketch
MOVEMENT: %s
CAST: sam | stick | short | brown | tan | fringe
[scene park]
[act] sam stand calm
[react] sam point shock 1.0
[react] sam celebrate happy 2.2
NARRATOR: He stands there, then he sees it, then he loves it.
"""
H.set_theme("sketch")
H.set_format(480, 270, 2)
_mvf = {}
for _w in ('on', 'off'):
    _mb, _mm = S.parse(_mv_src % _w)
    S.frame_shots(_mb, _mm.get('camera') or 'auto')
    H.use(_mb, {}, 'off', dict(_mm.get('cast') or {}),
          _mm.get('narrator_body'), _mm.get('tone'), False, False,
          _mm.get('movement'))
    _mvf[_w] = [np.asarray(f).copy()
                for f in H.render_beat(_mb[0], 4.0, 0)]
ok(len(_mvf['on']) == len(_mvf['off']),
   "movement does not change how long a beat is")
_diff = [i for i, (a3, b3) in enumerate(zip(_mvf['off'], _mvf['on']))
         if not np.array_equal(a3, b3)]
ok(_diff, "movement actually changes the picture")
# and only around the reactions. A frame a second before anything happens
# has to be the frame it always was.
_fps = len(_mvf['on']) / 4.0
ok(all(np.array_equal(_mvf['off'][i], _mvf['on'][i])
       for i in range(int(_fps * 0.8))),
   "and changes nothing before the first reaction is called for")
ok(max(_diff) < len(_mvf['on']) - 1,
   "and is finished before the beat is")
H.POSE_BLEND[0] = False
H.set_format(1280, 720)

section("the renderer gets the beats the parser made")
# The bug this catches cost a whole evening. make_video imports screenplay
# to parse, THEN sets VM_SCRIPT, THEN imports horizontal - and horizontal
# reads VM_SCRIPT once, at its own import, to pick up the beats. Anything
# that made screenplay import horizontal early used up that one attempt
# before there was a script to find, and every command-line render came out
# with zero beats: an empty durations.json and a KeyError two stages later.
#
# So this runs the real import order in a subprocess, because the damage is
# done by module-level code and this process has already imported both.
import subprocess                   # noqa: E402
import tempfile                     # noqa: E402

_probe = r"""
import os, sys
ROOT = %r
sys.path.insert(0, os.path.join(ROOT, 'vm'))
os.environ['VM_VOICES'] = sys.argv[2]
import screenplay                      # first, exactly as make_video does
beats, meta = screenplay.to_module(open(sys.argv[1], encoding='utf-8').read(),
                                   os.path.join(sys.argv[3], '_gb.py'))
os.environ['VM_SCRIPT'] = '_gb'
sys.path.insert(0, sys.argv[3])
sys.path.insert(0, os.path.join(ROOT, 'vm', 'style_sketch'))
import horizontal
horizontal.load_script()
print(len(beats), len(horizontal.BEATS))
""" % (ROOT,)

_tmp = tempfile.mkdtemp()
_vd = os.path.join(_tmp, 'voices', 'custom', 'vtest')
os.makedirs(_vd, exist_ok=True)
import wave                          # noqa: E402
_w = wave.open(os.path.join(_vd, 'reference.wav'), 'w')
_w.setnchannels(1)
_w.setsampwidth(2)
_w.setframerate(22050)
_w.writeframes(b'\x00\x00' * 22050)
_w.close()
_src = ("TITLE: t\nFORMAT: 16x9\nSTYLE: sketch\nCAPTIONS: pop\n"
        "VOICE: narrator | vtest\n"
        "CAST: sam | stick | short | brown | tan\n"
        "[scene living]\n[stage] sam\n[shot] wide\n"
        "NARRATOR (neutral, idle): One line of narration.\n"
        "[scene street]\n[stage] sam\n[shot] wide\n"
        "NARRATOR (happy, point): And a second one.\n[end] X\n")
_sp = os.path.join(_tmp, 's.txt')
io.open(_sp, 'w', encoding='utf-8').write(_src)
_pp = os.path.join(_tmp, 'probe.py')
io.open(_pp, 'w', encoding='utf-8').write(_probe)
try:
    _r = subprocess.run([sys.executable, _pp, _sp,
                         os.path.join(_tmp, 'voices'), _tmp],
                        capture_output=True, text=True, timeout=180)
    _nums = (_r.stdout or '').strip().split()
    ok(len(_nums) == 2 and _nums[0] == _nums[1] and int(_nums[0]) > 0,
       "every parsed beat reaches the renderer (%s / %s)"
       % (_nums or _r.stderr.strip()[-120:], ''))
except Exception as e:
    ok(False, "the parse-then-render import order: %s" % e)

# and the parser does not drag the renderer in on its own
_probe2 = r"""
import os, sys
sys.path.insert(0, os.path.join(%r, 'vm'))
import screenplay
print('horizontal' in sys.modules)
""" % (ROOT,)
_pp2 = os.path.join(_tmp, 'probe2.py')
io.open(_pp2, 'w', encoding='utf-8').write(_probe2)
_r2 = subprocess.run([sys.executable, _pp2], capture_output=True, text=True,
                     timeout=120)
ok((_r2.stdout or '').strip() == 'False',
   "importing the parser does not import the renderer (%s)"
   % (_r2.stdout or _r2.stderr)[-80:].strip())

section("the Amazon draws, and the poses that go in it")
for style in ("sketch", "pastel", "pixel"):
    H.set_theme(style)
    for w, h in ((1280, 720), (720, 1280)):
        H.set_format(w, h)
        for n in ("rainforest", "deepforest", "creek", "canopy",
                  "rivershack", "station", "cabin"):
            try:
                im = H.bg_image(S.SCENES[n])
                if isinstance(im, tuple):
                    im = im[0]
                # NOT a size equality. The pixel engine deliberately draws at
                # a quarter scale and is upscaled afterwards - that is the
                # whole style - so the thing to check is the SHAPE of the
                # frame, which every engine has to get right.
                ok(abs(im.size[0] / float(im.size[1]) - w / float(h)) < 0.02,
                   "%s in %s at %dx%d" % (n, style, w, h))
            except Exception as e:
                ok(False, "%s in %s at %dx%d: %s" % (n, style, w, h, e))
        # and at night, which every outdoor place has to survive
        for n in ("rainforest", "creek", "canopy"):
            try:
                H.bg_image(S.SCENES[n], night=True)
                ok(True, "%s at night" % n)
            except Exception as e:
                ok(False, "%s at night in %s: %s" % (n, style, e))
H.set_theme("sketch")
H.set_format(1280, 720)
# The four poses, at every point in their movement, on every body, holding
# every object - the same bar every other pose in this engine has to clear.
for pose in ("wade", "falling", "hurtarm", "lookup"):
    for body in S.BODIES:
        for held in (None, "bag", "phone"):
            try:
                im = Image.new("RGB", (300, 360), (250, 247, 240))
                H.character(ImageDraw.Draw(im), 150, 320, 0.30, pose,
                            "exhausted", 5, seed="juliane",
                            look=H.look_of(dict(body=body, held=held)),
                            beat_t=0.7)
                ok(True, "%s/%s" % (pose, body))
            except Exception as e:
                ok(False, "%s on %s holding %s: %s" % (pose, body, held, e))
    # and through a whole beat, since two of them have a cycle in them
    for k in range(6):
        try:
            im = Image.new("RGB", (300, 360), (250, 247, 240))
            H.character(ImageDraw.Draw(im), 150, 320, 0.30, pose, "shock", k,
                        seed="j", look=H.look_of({}), beat_t=k * 0.22)
            ok(True, "%s at %d" % (pose, k))
        except Exception as e:
            ok(False, "%s at beat_t %.2f: %s" % (pose, k * 0.22, e))

section("every costume draws")
for style in ("sketch", "pastel"):
    H.set_theme(style)
    H.set_format(1280, 720)
    for garb in S.GARB_NAMES:
        try:
            im = Image.new("RGB", (240, 300), (250, 247, 240))
            H.character(ImageDraw.Draw(im), 120, 270, 0.28, "stand", "neutral",
                        3, seed="sam", look=H.look_of(dict(garb=garb)))
            ok(True, garb)
        except Exception as e:
            ok(False, "%s in %s: %s" % (garb, style, e))

section("every place draws, in every style, in both cuts")
for style in ("sketch", "pastel", "pixel"):
    H.set_theme(style)
    for w, h in ((1280, 720), (720, 1280)):
        H.set_format(w, h)
        for name in PL.NAMES:
            try:
                H.bg_image(name)
                ok(True, name)
            except Exception as e:
                ok(False, "place %s in %s %dx%d: %s" % (name, style, w, h, e))

section("every diagram draws at both ends of its beat, in both cuts")
for style in ("sketch", "pastel"):
    H.set_theme(style)
    for w, h in ((1280, 720), (720, 1280)):
        H.set_format(w, h)
        for dia in S.DIAGRAMS:
            for t in (0.0, 0.5, 1.0):
                try:
                    im = Image.new("RGB", (H.OW, H.OH), (250, 247, 240))
                    lab = ('head' if dia == 'body' else 'LABEL')
                    H.diagram(ImageDraw.Draw(im), dia, t, 3, lab, None)
                    ok(True, dia)
                except Exception as e:
                    ok(False, "diagram %s at %s in %dx%d: %s" % (dia, t, w, h, e))

section("every icon draws")
for style in ("sketch", "pastel"):
    H.set_theme(style)
    H.set_format(1280, 720)
    for name in S.ICONS:
        try:
            im = Image.new("RGB", (200, 200), (250, 247, 240))
            H.ICONS[name](ImageDraw.Draw(im), 100, 100, 60, (200, 120, 90))
            ok(True, name)
        except Exception as e:
            ok(False, "icon %s in %s: %s" % (name, style, e))

section("every social card draws, in both cuts, with awkward text")
CASES = [("A", "B"), ("VIEWS", "12"), ("VIEWS", "1.2K"), ("VIEWS", "2.8M"),
         ("SOMEBODY WITH A VERY LONG NAME INDEED", "x"),
         ("u", "why does he walk like that " * 6),
         ("u", "\U0001F62D\U0001F62D\U0001F62D"), ("", ""),
         ("DRIVER", "Arriving in 2 min")]
# Words, not numbers, in the slot that used to be chopped at nine characters
# and say nothing about it. `UNCONFIRMED` came out as `UNCONFIRM` in a
# finished render and looked deliberate, which is the whole reason these are
# here: a silent truncation cannot be spotted by looking at one frame.
CASES += [("RETURN", "UNCONFIRMED"), ("RETURN", "STILL UNCONFIRMED"),
          ("RETURN", "NO ANSWER"), ("PARTS SEEN", "7"),
          ("STATUS", "AWAITING CONFIRMATION FROM CONTROL")]
for style in ("sketch", "pastel", "pixel"):
    H.set_theme(style)
    for w, h in ((1280, 720), (720, 1280)):
        H.set_format(w, h)
        for kind in S.SOCIALS:
            for a, b in CASES:
                for t in (0.0, 0.5, 1.0):
                    try:
                        im = Image.new("RGB", (H.OW, H.OH), (250, 247, 240))
                        H.draw_social(ImageDraw.Draw(im, 'RGBA'),
                                      dict(kind=kind, a=a, b=b, c="4.2K"), t,
                                      False)
                        ok(True, kind)
                    except Exception as e:
                        ok(False, "social %s %r in %dx%d: %s"
                           % (kind, (a, b), w, h, e))

section("no social card sits on the face on a close shot")
# A close shot aims the camera at 0.98 of the head height - that is what a
# close shot IS - while every card used to be pinned to the top of the frame
# regardless. So every card on every close shot landed on the character's
# face. The rule now is that a card on a close shot finishes in the band
# under the chin and above the caption bar, and this is the test that says so.
for style in ("sketch", "pastel", "pixel"):
    H.set_theme(style)
    for w, h in ((1280, 720), (720, 1280)):
        H.set_format(w, h)
        for kind in S.SOCIALS:
            for a, b in CASES:
                try:
                    im = Image.new("RGB", (H.OW, H.OH), (250, 247, 240))
                    H.draw_social(ImageDraw.Draw(im, 'RGBA'),
                                  dict(kind=kind, a=a, b=b, c="4.2K"), 1.0,
                                  True)
                    ok(True, kind)
                except Exception as e:
                    ok(False, "social %s %r close in %dx%d: %s"
                       % (kind, (a, b), w, h, e))
        # and the placement itself, which is the thing that was wrong
        for ch in (int(H.OH * 0.10), int(H.OH * 0.18), int(H.OH * 0.30)):
            y = H._social_y(int(H.OH * 0.14), ch, True)
            ok(y + ch <= int(H.OH * H.CAP_TOP),
               "a %dpx card on a close shot ends at %d, over the caption bar "
               "at %d" % (ch, y + ch, int(H.OH * H.CAP_TOP)))
            ok(y >= int(H.OH * 0.06), "card pushed off the top of the frame")
            ok(H._social_y(int(H.OH * 0.14), ch, False) == int(H.OH * 0.14),
               "a card on a wide shot moved when it should not have")

section("emoji never reach the font")
for bad in ("\U0001F62D", "❤", "️", "‍"):
    ok(bad not in H._no_tofu("ha " + bad + " ha"),
       "an emoji survived _no_tofu")

section("the card scale does not leak")
H.set_theme("pastel")
H.set_format(1280, 720)
before = H.CARD_TEXT[0]
try:
    H.render_beat(dict(id="x", bg="card", title=["A"], cardtext=1.5, chars=[]),
                  1.0, 0, None, _at=0.5)
except Exception as e:
    ok(False, "a card beat would not render: %s" % e)
ok(H.CARD_TEXT[0] == before, "the card text scale leaked out of a beat")

section("every swatch the picker asks for draws")
for style in ("sketch", "pastel", "pixel"):
    H.set_theme(style)
    H.set_format(1280, 720)
    for kind, names in (("pose", S.POSES), ("mood", S.EXPRS),
                        ("held", S.HOLD_NAMES), ("gaze", S.GAZE_NAMES),
                        ("build", S.BUILD_NAMES), ("garb", S.GARB_NAMES)):
        for n in names:
            try:
                H.swatch(kind, n, 60)
                ok(True, n)
            except Exception as e:
                ok(False, "swatch %s/%s in %s: %s" % (kind, n, style, e))

section("every script and template still parses")
for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "*.txt"))
                + glob.glob(os.path.join(ROOT, "script.txt"))):
    try:
        S.parse(io.open(f, encoding="utf-8").read())
        ok(True, f)
    except Exception as e:
        ok(False, "%s: %s" % (os.path.basename(f), str(e).splitlines()[0]))
try:
    import editor
    for name, why, text in editor.TEMPLATES:
        try:
            S.parse(text)
            ok(True, name)
        except Exception as e:
            ok(False, "template %r: %s" % (name, str(e).splitlines()[0]))
    for k in editor.TILE_SCRIPTS:
        try:
            S.parse(editor.TILE_SCRIPTS[k])
            ok(True, str(k))
        except Exception as e:
            ok(False, "editor tile %s: %s" % (k, str(e).splitlines()[0]))
except Exception as e:
    ok(False, "could not load editor.py: %s" % e)

section("unknown words are still refused, with help in the message")
BAD = [("[scene nowhere]\nNARRATOR: x", "nowhere"),
       ("[hold] banana\nNARRATOR: x", "banana"),
       ("[look] sideways\nNARRATOR: x", "sideways"),
       ("[notification]\nNARRATOR: x", "notification"),
       ("[wibble] x\nNARRATOR: x", "wibble"),
       ("[pop nothing]\nNARRATOR: x", "nothing"),
       ("SAM (nonsense): hello", "nonsense")]
for src, word in BAD:
    try:
        S.parse(src)
        ok(False, "%r was accepted and should not have been" % word)
    except S.ScriptError as e:
        ok(len(str(e)) > 30, "the error for %r says almost nothing" % word)
    except Exception as e:
        ok(False, "%r raised the wrong kind of error: %r" % (word, e))

section("inkline draws every pose, mood, place, action and world effect, in both cuts")
try:
    import inkline as _ink
    import inkline_rooms  # noqa: F401  (fills _ink.ROOMS)
    _keep = H.THEME["name"]
    H.set_theme("inkline")
    for pn in S.POSES:
        ok(str(pn).lower() in _ink.POSE_MAP, "inkline has no drawing for pose %r (it would stand instead)" % pn)
    for mn in S.EXPRS if hasattr(S, "EXPRS") else []:
        ok(str(mn).lower() in _ink.EXPR_MAP, "inkline has no drawing for mood %r (it would be neutral)" % mn)
    import inkline_art as _art
    for dn in S.DIAGRAMS:
        ok(dn in _art.DIAGRAMS, "inkline has no drawing for diagram %r" % dn)
    for icn in set(getattr(S, "ICON_WORDS", {}).values()):
        ok(icn in _art.ICONS, "inkline has no drawing for icon %r" % icn)
    for hn in set(S.HOLDS.values()):
        ok(hn in _ink.HOLDS, "inkline has no drawing for held object %r" % hn)
    for pl in PL.PLACES:
        ok(pl in _ink.ROOMS or pl in _ink.ALIASES, "inkline has no drawing for place %r" % pl)
    for w, h in ((640, 360), (360, 640)):
        H.set_format(w, h, 2)
        for pn in list(S.POSES)[::3]:
            b = {"id": 1, "bg": "living", "chars": [["sam", 640, pn, "happy"]], "speaker": "narr", "line": "x"}
            H.use([b], {}, "on", {}, None, None, None, None, None)
            fr = H.render_beat(b, 1.0, 3, None, _at=0.5)
            ok(fr[0].shape == (h, w, 3), "inkline pose %r came out %s at %dx%d" % (pn, fr[0].shape, w, h))
        for place in list(PL.PLACES)[::4]:
            b = {"id": 2, "bg": place, "chars": [["sam", 700, "stand", "neutral"]], "speaker": "narr", "line": "x"}
            H.use([b], {}, "on", {}, None, None, None, None, None)
            fr = H.render_beat(b, 1.0, 3, None, _at=0.5)
            ok(fr[0].shape == (h, w, 3), "inkline place %r came out %s" % (place, fr[0].shape))
        for kind, name in (("mood", "shock"), ("pose", "sit"), ("scene", "street night"), ("style", "inkline")):
            im = H.swatch(kind, name, 66)
            ok(im.size[0] == 132, "inkline swatch %s/%s is %s" % (kind, name, im.size))
        # every action and every world effect draws, mid-way and at the end,
        # with a held object to drop and a second person to hold on to
        import staging as _stg
        for an in _stg.ACTION_NAMES:
            b = {"id": 3, "bg": "street", "chars": [["sam", 500, "stand", "neutral"], ["jo", 800, "stand", "happy"]],
                 "speaker": "narr", "line": "one two three four", "holds": {"sam": "mug"},
                 "actions": {"sam": [an, "two"], "jo": [an, None]}, "world": [["fly", None, 1.0], ["tilt", "two", 1.0]]}
            H.use([b], {}, "on", {}, None, None, None, None, None)
            for at in (0.3, 0.95):
                fr = H.render_beat(b, 2.0, 3, None, _at=at)
                ok(fr[0].shape == (h, w, 3), "inkline action %r came out %s" % (an, fr[0].shape))
        for wn in _stg.WORLD_NAMES:
            b = {"id": 4, "bg": "beach", "chars": [["sam", 640, "stand", "neutral"]], "speaker": "narr", "line": "one two",
                 "world": [[wn, None, 1.0]]}
            H.use([b], {}, "on", {}, None, None, None, None, None)
            fr = H.render_beat(b, 2.0, 3, None, _at=0.7)
            ok(fr[0].shape == (h, w, 3), "inkline world %r came out %s" % (wn, fr[0].shape))
        # the room stands still: no pixel outside the cast changes between
        # frames when nobody walks (the mountains used to re-roll every 2 frames)
        for place in ("steppe", "shelterfire", "living", "street"):
            b = {"id": 5, "bg": place, "chars": [["sam", 500, "stand", "neutral"], ["jo", 800, "stand", "neutral"]],
                 "speaker": "narr", "line": "one two three four five six", "world": [["footprints", None, 1.0]]}
            H.use([b], {}, "on", {}, None, None, None, None, None)
            fr = [np.asarray(H.render_beat(b, 3.0, 20 + k, None, _at=0.2 + 0.05 * k)[0]).astype(int) for k in range(4)]
            band = slice(0, int(h * 0.55))
            edge = max(np.abs(fr[k][band, :int(w * 0.2)] - fr[0][band, :int(w * 0.2)]).max() for k in range(1, 4))
            ok(edge == 0, "inkline room %r moves on its own between frames (max diff %d)" % (place, edge))
        # the ice-age sequences draw, and build over the line (later frames
        # carry more ink than the first)
        _txt3 = open(os.path.join(ROOT, "scripts", "neanderthal_v3.txt"), encoding="utf-8").read()
        _b3, _m3 = S.parse(_txt3)
        H.CAST.clear(); H.CAST.update(_m3["cast"]); _ink._CHARS.clear()
        for dn in ("compare", "levallois", "healing", "valleys", "mixing", "bush", "range"):
            D = _art.Canvas(1280, 720, 7); D.beat = {"chars": []}
            early = len(_art.DIAGRAMS[dn](D, 0.05, "sam nea" if dn == "compare" else None, None))
            late = len(_art.DIAGRAMS[dn](D, 0.95, "sam nea" if dn == "compare" else None, None))
            ok(late > 600 and (late > early or dn == "healing"), "inkline sequence %r does not build over the line (%d -> %d)" % (dn, early, late))   # healing starts with a splatter and ends clean
        ok(all(str(a[0]) in _stg.ACTIONS for b in _b3 for a in (b.get("actions") or {}).values() if a),
           "neanderthal_v3 stages an action inkline cannot draw")
        _txt4 = open(os.path.join(ROOT, "scripts", "jake_stone_age.txt"), encoding="utf-8").read()
        _b4, _m4 = S.parse(_txt4)
        ok(all(str(a[0]) in _stg.ACTIONS for b in _b4 for a in (b.get("actions") or {}).values() if a),
           "jake_stone_age stages an action inkline cannot draw")
        ok(all((b.get("bg") in _ink.ROOMS or b.get("bg") in _ink.ALIASES or b.get("bg") in ("card", "black")) for b in _b4),
           "jake_stone_age uses a place inkline cannot draw")
        for dn in ("riverfilter", "firemaking", "deadfall", "burn"):
            D = _art.Canvas(1280, 720, 7); D.beat = {"chars": []}
            late = len(_art.DIAGRAMS[dn](D, 0.95, None, None))
            ok(late > 600, "inkline sequence %r drew nothing" % dn)
        # the winter episode: every place, action, effect and sequence it names
        _txt5 = open(os.path.join(ROOT, "scripts", "winter_100.txt"), encoding="utf-8").read()
        _b5, _m5 = S.parse(_txt5)
        ok(all(str(a[0]) in _stg.ACTIONS for b in _b5 for a in (b.get("actions") or {}).values() if a),
           "winter_100 stages an action inkline cannot draw")
        ok(all((b.get("bg") in _ink.ROOMS or b.get("bg") in _ink.ALIASES or b.get("bg") in ("card", "black", "anatomy")) for b in _b5),
           "winter_100 uses a place inkline cannot draw")
        ok(all(w[0] in _stg.WORLD for b in _b5 for w in (b.get("world") or [])), "winter_100 uses an effect the world cannot do")
        for dn in ("vortex", "stratwarm", "coldmap", "tambora", "hemisphere", "thermo", "timeline", "icejam", "toll"):
            D = _art.Canvas(1280, 720, 7); D.beat = {"chars": []}
            early = len(_art.DIAGRAMS[dn](D, 0.05, None, (0, -30) if dn == "thermo" else None))
            late = len(_art.DIAGRAMS[dn](D, 0.95, None, (0, -30) if dn == "thermo" else None))
            ok(late > 600 and late >= early, "inkline sequence %r does not build over the line (%d -> %d)" % (dn, early, late))
        for place in ("frozenfalls", "frostfair", "chicago", "darkstreet", "orangegrove", "drifts", "timessquare", "venice", "colosseum",
                      "paris", "snowdunes", "redsquare", "icepalace", "oymyakon", "tokyo", "volcano", "harbour", "departures"):
            R = _ink.Room(1280, 720, 7, False)
            ok(len(_ink.ROOMS[place](R, 0.5, True)) > 800, "inkline place %r drew nothing" % place)
        ok(all(n in _art.ICONS for n in S.ICONS), "a [pop] object the parser accepts has no inkline drawing: %s" % [n for n in S.ICONS if n not in _art.ICONS])
        # a painted plate behind the cast: the picture shows through, the cast is on top
        import tempfile
        _pd = tempfile.mkdtemp()
        Image.new("RGB", (1024, 576), (200, 40, 40)).save(os.path.join(_pd, "redtest.png"))
        _keep_pd, _ink.PLATE_DIR = _ink.PLATE_DIR, _pd
        _ink._PLATES.clear()
        _b6, _m6 = S.parse("TITLE: t\nSTYLE: inkline\nCAST: p | stick\n[scene field]\n[plate redtest]\n[stage] p\nNARRATOR: hello there\n[scene field]\n[stage] p\nNARRATOR: and gone\n")
        ok(_b6[0].get("plate") == "redtest" and not _b6[1].get("plate"), "[plate] does not attach to the beat / does not end at the next scene")
        H.CAST.clear(); H.CAST.update(_m6["cast"]); _ink._CHARS.clear()
        _fr = np.asarray(H.render_beat(_b6[0], 2.0, 3, None, _at=0.5)[0]).astype(int)
        _px = _fr[int(h * 0.3), int(w * 0.1)]
        ok(_px[0] > 150 and _px[1] < 110, "the plate does not show behind the cast (pixel %s)" % (_px,))
        _ink.PLATE_DIR = _keep_pd; _ink._PLATES.clear()
        _txt7 = open(os.path.join(ROOT, "scripts", "winter_short.txt"), encoding="utf-8").read()
        _b7, _m7 = S.parse(_txt7)
        ok(len([x for x in _b7 if x.get("plate")]) >= 15, "winter_short has no plates")
        for act in ("shiver", "breath", "touch", "scoop", "pickup", "push", "burnfurniture", "lighttracks", "turnspit", "printpress", "raiseglass", "lieice", "shop", "pushtruck", "lead"):
            import inkline_acting as _act
            A = _act.action(act, 1.0, _ink.POSES["stand"], 1.0, 1280, 720, 637, 640, 7, 30.0)
            ok(A is not None and A.get("pose"), "inkline action %r does not pose the body" % act)
        # every costume, body and build draws on the inkline rig
        _garbs = list(S.GARB_NAMES)
        for gn in _garbs:
            txt = "TITLE: t\nSTYLE: inkline\nCAST: p | stick | short | brown | tan | %s\n[scene living]\n[stage] p\nNARRATOR: x\n" % gn
            _bt, _mt = S.parse(txt)
            H.CAST.clear(); H.CAST.update(_mt["cast"]); _ink._CHARS.clear()
            svg, _ = _ink.character_for("p").draw(360, 690, 1.0, _ink.POSES["stand"], _ink.FACES["happy"], 0, 0, 0, 7)
            ok(len(svg) > 200, "inkline costume %r drew nothing" % gn)
        for look in ("skirt", "heavy", "child", "buff", "huge", "skinny", "fit", "beard", "moustache", "glasses", "tall"):
            txt = "TITLE: t\nSTYLE: inkline\nCAST: p | %s\n[scene living]\n[stage] p\nNARRATOR: x\n" % look
            _bt, _mt = S.parse(txt)
            H.CAST.clear(); H.CAST.update(_mt["cast"]); _ink._CHARS.clear()
            svg, _ = _ink.character_for("p").draw(360, 690, 1.0, _ink.POSES["run"], _ink.FACES["shock"], 0.5, 0, 0, 7, walk=0.3)
            ok(len(svg) > 200, "inkline look %r drew nothing" % look)
        H.CAST.clear(); _ink._CHARS.clear()
        # the staging reads a line the way the reference episode needs it to
        a, wd, _, cue = _stg.read_line("You slide, then you fly. So does the bus.")
        ok(a == "slide" and wd == "fly" and cue == "slide", "staging read %r/%r/%r for the slide line" % (a, wd, cue))
        a, wd, _, cue = _stg.read_line("And everything that was thrown east is thrown west.")
        ok(wd == "return", "staging read %r for a thrown-west line" % wd)
        ok(_stg.read_line("Sitting still. Coffee in hand.")[0] is None, "staging stages 'sitting still' as an action")
    H.set_theme(_keep)
    H.set_format(1280, 720, 2)
except Exception as e:
    ok(False, "inkline: %s: %s" % (type(e).__name__, e))

print()
if FAILS:
    print("%d checks, %d FAILED" % (CHECKS[0], len(FAILS)))
    for f in FAILS[:40]:
        print("   ", f)
    if len(FAILS) > 40:
        print("    ... and %d more" % (len(FAILS) - 40))
    sys.exit(1)
print("%d checks, ALL PASS" % CHECKS[0])
