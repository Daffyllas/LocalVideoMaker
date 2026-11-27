"""Wire the pleasure pack into Video Maker. Idempotent: run it again and it does nothing.
    python patch_pleasure.py <video_maker root>"""
import sys, re
from pathlib import Path
ROOT = Path(sys.argv[1])
VM, ST = ROOT / "vm", ROOT / "vm" / "style_sketch"
MARK = "# ---- the pleasure pack"


def append(path, block):
    s = path.read_text(encoding="utf-8")
    if MARK in s:
        print("  already:", path.name); return
    path.write_text(s.rstrip("\n") + "\n\n\n" + MARK + block, encoding="utf-8"); print("  patched:", path.name)


def insert_after(path, anchor, block, tag):
    s = path.read_text(encoding="utf-8")
    if tag in s:
        print("  already:", path.name, tag); return
    assert anchor in s, (path, anchor)
    s = s.replace(anchor, anchor + block, 1)
    path.write_text(s, encoding="utf-8"); print("  patched:", path.name, tag)


def insert_before(path, anchor, block, tag):
    s = path.read_text(encoding="utf-8")
    if tag in s:
        print("  already:", path.name, tag); return
    assert anchor in s, (path, anchor)
    s = s.replace(anchor, block + anchor, 1)
    path.write_text(s, encoding="utf-8"); print("  patched:", path.name, tag)


append(VM / "staging.py", """ (vm/pack_pleasure.py): music, cave art, beer,
# games, jokes, love and baths. Added words never replace an existing one.
try:
    import pack_pleasure as _PP
    for _k, _v in _PP.ACTIONS.items():
        ACTIONS.setdefault(_k, _v)
    for _k, _v in _PP.ALIASES.items():
        if _k not in ACTIONS:
            ACTION_ALIASES.setdefault(_k, _v)
    ACTION_NAMES = [k for k in ACTIONS if k != 'off']
    SOLO_ACTIONS |= set(_PP.SOLO)
except ImportError:
    pass
""")

insert_after(ST / "inkline_acting.py", '    name = str(name or "")\n', """    # the pleasure pack draws its own actions (inkline_acting_pleasure)
    import inkline_acting_pleasure as _PLA
    if name in _PLA.ACTIONS:
        return _PLA.action(name, secs, base, sc, DW, DH, gy, cx, seed, gt, dirn, sx, bg, partner_x, hearth)
""", "inkline_acting_pleasure as _PLA")

append(ST / "inkline.py", """: its sitting and lying actions keep the caption off the body
_PLEASURE_WIDE = frozenset()
try:
    import pack_pleasure as _PP
    GROUND_ACTIONS = tuple(GROUND_ACTIONS) + tuple(a for a in _PP.GROUND if a not in GROUND_ACTIONS)
    _PLEASURE_WIDE = frozenset(_PP.ACTIONS)
except ImportError:
    pass
""")
insert_before(ST / "inkline.py", '            elif str(ae[0]) in ("thrust", "throw",', """            elif str(ae[0]) in _PLEASURE_WIDE:
                act_wide = True                  # the pleasure pack: props at the feet, keep it wide
""", "str(ae[0]) in _PLEASURE_WIDE")

append(ST / "inkline_icons.py", """: flute, beer, dice, board games, cave art...
try:
    import inkline_icons_pleasure  # noqa: F401,E402
except ImportError:
    pass
""")

append(VM / "screenplay.py", """: objects and costumes (vm/pack_pleasure.py)
try:
    import pack_pleasure as _PP
    ICONS = tuple(ICONS) + tuple(n for n in _PP.ICONS if n not in ICONS)
    for _k, _v in _PP.ICONS.items():
        ICON_BLURB.setdefault(_k, _v)
        ICON_WORDS.setdefault(_k, _k)
    for _k, _v in _PP.ICON_ALIASES.items():
        ICON_WORDS.setdefault(_k, _v)
    GARB_NAMES = list(GARB_NAMES) + [n for n in _PP.GARB if n not in GARB_NAMES]
    for _k in _PP.GARB:
        GARB.setdefault(_k, _k)
    for _k, _v in _PP.GARB_ALIASES.items():
        GARB.setdefault(_k, _v)
except ImportError:
    pass
""")

append(ST / "horizontal.py", """: costumes, and stand-ins for its objects in the
# engines that do not draw them (inkline draws them properly)
try:
    import pack_pleasure as _PP
    for _k, _row in _PP.GARB.items():
        if _k not in GARB:
            _g = dict(_row)
            for _part in ("cloth", "legs", "trim"):
                if isinstance(_g.get(_part), tuple):
                    _g[_part] = _rich.fabric(_g[_part])
            GARB[_k] = _g
    GARB_NAMES = list(GARB)
    _STAND = {'flute': 'bone' if 'bone' in ICONS else 'quill', 'notes': 'bell', 'drumlog': 'bread', 'beerpot': 'chalice',
              'beerbowl': 'chalice', 'jar': 'chalice', 'knucklebone': 'coin', 'senet': 'book', 'urgame': 'book',
              'claytablet': 'scroll', 'handprint': 'hand', 'pigpaint': 'cat', 'caveart': 'cat', 'censor': 'cross',
              'venus': 'bulb', 'crocodile': 'rat', 'sunglasses': 'eye', 'club': 'axe', 'hotspring': 'flame', 'grain': 'bread'}
    for _k in _PP.ICONS:
        if _k not in ICONS:
            ICONS[_k] = ICONS.get(_STAND.get(_k, 'bang')) or ICONS['bang']
except ImportError:
    pass
""")

W = ST / "inkline_wardrobe.py"
insert_before(W, '    elif kind == "cap":\n', """    elif kind == "wig":
        # the Egyptian wig: a heavy black bob, square at the jaw, a straight fringe
        out.append(blob([(hx - (R + 12) * S, hy + 34 * S), (hx - (R + 14) * S, hy - 20 * S), (hx - (R - 4) * S, hy - (R + 8) * S),
                         (hx + (R - 4) * S, hy - (R + 8) * S), (hx + (R + 14) * S, hy - 20 * S), (hx + (R + 12) * S, hy + 34 * S),
                         (hx + (R - 6) * S, hy + 34 * S), (hx + (R - 6) * S, hy - 14 * S), (hx - (R - 6) * S, hy - 14 * S),
                         (hx - (R - 6) * S, hy + 34 * S)], seed + 100, "#1d1b22", 1.0 * S, outline=INK, w=3 * S))
        out.append(ink([(hx - (R - 4) * S, hy - 22 * S), (hx + (R - 4) * S, hy - 22 * S)], 3 * S, seed + 101, amp=0.3, color="#3a3640"))
""", 'kind == "wig"')

insert_before(W, '    if shape == "trunks":\n', """    if name == "egyptian":
        # bare chest, a white linen kilt, a gold collar
        quad(sw, hw, sy, hy, skin, w=4)
        out.append(blob(P([(hx0 - hw - 6, hy - 18), (hx0 + hw + 6, hy - 18), (hx0 + hw + 14, hy + 46), (hx0 - hw - 14, hy + 46)]),
                        seed + 9, cloth, 1.2 * S, outline=INK, w=4 * S))
        out.append(ink(P([(hx0 - 2, hy - 14), (hx0 + 10, hy + 42)]), 2.5 * S, seed + 12, amp=0.4, color=dark(cloth, 0.2)))
        out.append(ink(P([(hx0 - hw - 6, hy - 14), (hx0 + hw + 6, hy - 14)]), 5 * S, seed + 14, amp=0.5, color=trim))
        out.append(blob(P([(sx0 - sw + 2, sy + 2), (sx0 + sw - 2, sy + 2), (sx0 + sw * 0.6, sy + 22), (sx0, sy + 30), (sx0 - sw * 0.6, sy + 22)]),
                        seed + 15, trim, 1.0 * S, outline=INK, w=3 * S))
        out.append(ink(P([(sx0 - sw * 0.5, sy + 12), (sx0, sy + 19), (sx0 + sw * 0.5, sy + 12)]), 2.5 * S, seed + 16, amp=0.3, color="#3f8f93"))
        return skin
    if name == "toga":
        # a white robe with a coloured band over one shoulder
        hem = hy + 110
        out.append(blob(P([(sx0 - sw - 4, sy - 2), (sx0 + sw + 4, sy - 2), (hx0 + hw + 16, hem), (hx0 - hw - 16, hem)]), seed + 3, cloth, 1.8 * S, outline=INK, w=4.5 * S))
        out.append(ink(P([(sx0 - sw, sy), (hx0 + hw + 8, hy + 10)]), 7 * S, seed + 15, amp=0.6, color=trim))
        for k in range(3):
            out.append(ink(P([(hx0 - 14 + 14 * k, hy + 30), (hx0 - 16 + 14 * k, hem - 10)]), 2 * S, seed + 20 + k, amp=0.6, color=dark(cloth, 0.12)))
        return skin
""", 'name == "egyptian"')
print("done")
