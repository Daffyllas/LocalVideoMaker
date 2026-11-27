# -*- coding: utf-8 -*-
"""Ask the reader what it would stage for a sentence, without a script.

    python tools\\say.py "The nurse tapes the line in while you stare at the ceiling."
    python tools\\say.py "The surgeon cuts." sam,pal,lena  pal=surgeon,lena=nurse  hospital
    python tools\\say.py --verbs            every verb the reader knows, by action
    python tools\\say.py --roles            every role word and the set defaults

Arguments after the sentence: who is on stage (comma list, first is
"you"), roles (name=role, comma list), and the set (hospital, ward,
corridor, beach, home, street, wild). All optional.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "vm"), os.path.join(ROOT, "vm", "style_sketch")]
import reader as R      # noqa: E402
import sets as T        # noqa: E402
import staging as ST    # noqa: E402


def verbs():
    by = {}
    for rx, a in R.VERBS:
        pat = rx.pattern
        pat = pat[len(r"(?<![a-z])(?:"):-len(r")(?![a-z])")]
        by.setdefault(a, []).append(pat)
    for a in sorted(by):
        print("%-13s %s" % (a, ST.ACTIONS.get(a, ('?',))[0]))
        for pat in by[a]:
            print("              " + pat[:150] + ("..." if len(pat) > 150 else ""))
        print()


def roles():
    inv = {}
    for w, r in T.ROLE_WORDS.items():
        inv.setdefault(r, []).append(w)
    for r in sorted(inv):
        biz = T.ROLE_BUSINESS.get(r)
        print("%-13s %-14s %s" % (r, ("idle: " + biz) if biz else "", ", ".join(sorted(inv[r]))))
    print("\nSETS (a plate name with one of these words is that set; the cast takes these roles in order):")
    for k, d in T.SETS.items():
        print("  %-9s roles %-45s words: %s" % (k, ", ".join(d['roles']), ", ".join(d['words'])))


def main():
    args = sys.argv[1:]
    if not args or args[0] in ('-h', '--help'):
        print(__doc__)
        return
    if args[0] == '--verbs':
        return verbs()
    if args[0] == '--roles':
        return roles()
    line = args[0]
    names = [n.strip().lower() for n in (args[1] if len(args) > 1 else 'sam,pal').split(',') if n.strip()]
    roles_ = {}
    if len(args) > 2 and args[2]:
        for kv in args[2].split(','):
            if '=' in kv:
                k, v = kv.split('=', 1)
                roles_[k.strip().lower()] = T.role_of(v) or v.strip().lower()
    set_name = args[3].strip().lower() if len(args) > 3 else None
    hero = next((nm for nm, r in roles_.items() if r == 'you'), names[0])
    roles_, guessed = T.guess_roles(names, hero, roles_, set_name)
    acts, holds, cast = R.read_beat(line, names, roles_, hero, None, set_name, None, guessed)
    print("line:   " + line)
    print("stage:  " + ", ".join(names) + "   (you = %s)" % hero)
    print("roles:  " + (", ".join("%s=%s" % kv for kv in cast.roles.items()) or "-") + ("   set: %s" % set_name if set_name else ""))
    print("clauses:")
    for cl in R.clauses(line, names):
        print("   %-60s %s" % (cl[:60], " ".join("%s@%d" % (a, p) for p, a, c in R.verbs_in(cl)) or "-"))
    print("staged:")
    for nm in names:
        a = acts.get(nm)
        biz = None if a else T.business(cast.roles.get(nm) or ('you' if nm == hero else None), set_name)
        print("   %-6s %s%s" % (nm, (" then ".join("%s (on '%s')" % (a[i], a[i + 1]) for i in range(0, len(a), 2)) if a else "-"),
                                ("   [idle -> %s, the role's business]" % biz) if biz else ""))
    if holds:
        print("holds:  " + ", ".join("%s:%s" % kv for kv in holds.items()))
    a, w, k, c = ST.read_line(line)
    if w:
        print("world:  %s (%.1f) on '%s'" % (w, k, c))


if __name__ == '__main__':
    main()
