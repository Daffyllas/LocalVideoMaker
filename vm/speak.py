"""What the voice actually hears.

The script stays readable and the speech engine gets a version it can say.
`1848` on the page, "eighteen forty-eight" in the ear. `18%`, "eighteen per
cent". `Dr.` stays "Doctor" instead of becoming a full stop in the middle of a
sentence, which is the one that quietly wrecks a whole line's rhythm.

Everything here is arithmetic and lookup - no model, no network, nothing to
install. It runs in microseconds and it is the difference between a script you
can read and a script you can hear.

One thing to know about the cache: clips are stored against the text that made
them, and that text is now the SPOKEN version. So a line with no numbers in it
keeps every clip it already had, and only lines that actually change get
re-spoken. Fixing a pronunciation costs one line, not a whole render.
"""

import re

ONES = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven',
        'eight', 'nine', 'ten', 'eleven', 'twelve', 'thirteen', 'fourteen',
        'fifteen', 'sixteen', 'seventeen', 'eighteen', 'nineteen']
TENS = ['', '', 'twenty', 'thirty', 'forty', 'fifty', 'sixty', 'seventy',
        'eighty', 'ninety']


def _under_thousand(n):
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ('' if n % 10 == 0 else ' ' + ONES[n % 10])
    rest = n % 100
    return ONES[n // 100] + ' hundred' + (' and ' + _under_thousand(rest) if rest else '')


def number(n):
    """A whole number, said the way a person says it."""
    n = int(n)
    if n < 0:
        return 'minus ' + number(-n)
    if n < 1000:
        return _under_thousand(n)
    for size, word in ((1_000_000_000, 'billion'), (1_000_000, 'million'),
                       (1000, 'thousand')):
        if n >= size:
            head = number(n // size) + ' ' + word
            rest = n % size
            if not rest:
                return head
            # "two thousand and six", not "two thousand six"
            joiner = ' and ' if rest < 100 else ' '
            return head + joiner + number(rest)
    return str(n)


def year(n):
    """Years are not numbers. 1848 is eighteen forty-eight, not one thousand
    eight hundred and forty-eight, and 2010 is twenty ten."""
    n = int(n)
    if not 1100 <= n <= 2099:
        return number(n)
    hi, lo = n // 100, n % 100
    if lo == 0:
        return number(hi) + ' hundred'
    if lo < 10:                       # 1908 -> nineteen oh eight
        return number(hi) + ' oh ' + ONES[lo]
    return number(hi) + ' ' + _under_thousand(lo)


def decimal(s):
    """3.5 -> three point five. Digits after the point are said one at a time,
    because that is what everybody does."""
    whole, _, frac = s.partition('.')
    out = number(whole or 0)
    if frac:
        out += ' point ' + ' '.join(ONES[int(c)] for c in frac if c.isdigit())
    return out


def ordinal(n, suffix):
    words = {1: 'first', 2: 'second', 3: 'third', 5: 'fifth', 8: 'eighth',
             9: 'ninth', 12: 'twelfth'}
    n = int(n)
    if n in words:
        return words[n]
    # 21st is "twenty first", not "twenty oneth": the last word takes the
    # ordinal and the rest stays as it was
    base = number(n)
    parts = base.split(' ')
    last = parts[-1]
    tail = last
    try:
        lastn = [k for k, w in enumerate(ONES) if w == last]
        if lastn and lastn[0] in words:
            tail = words[lastn[0]]
        elif last.endswith('y'):
            tail = last[:-1] + 'ieth'
        else:
            tail = last + 'th'
    except Exception:
        tail = last + 'th'
    return ' '.join(parts[:-1] + [tail])


# Written short, said long. Every one of these is a real thing that has come
# out of a text-to-speech engine sounding wrong.
# Split in two, because of the full stop. A title is written WITH one and the
# dot has to go, or the voice hears the end of a sentence in the middle of one.
# A unit is written without, so its dot - if there is one - is the sentence's
# and must survive. Getting this the wrong way round eats the pause at the end
# of every line that happens to end in a unit.
TITLES = {'Dr': 'Doctor', 'Mr': 'Mister', 'Mrs': 'Missus', 'Ms': 'Miz',
          'Prof': 'Professor', 'St': 'Saint'}
UNITS = {'vs': 'versus', 'etc': 'et cetera', 'approx': 'approximately',
         'kg': 'kilograms', 'km': 'kilometres', 'cm': 'centimetres',
         'mm': 'millimetres', 'lb': 'pounds', 'lbs': 'pounds', 'ft': 'feet',
         'hrs': 'hours', 'hr': 'hour', 'min': 'minutes', 'sec': 'seconds',
         'kcal': 'calories', 'mg': 'milligrams'}
ABBREV = dict(TITLES, **UNITS)

# Written in front, said behind. "£40" is forty pounds, never pounds forty.
CURRENCY = {'£': 'pounds', '$': 'dollars', '€': 'euros'}

SYMBOL = {
    '%': ' per cent ', '&': ' and ', '+': ' plus ', '=': ' equals ',
    '°': ' degrees ', '×': ' times ', '–': ' to ', '—': ' - ',
}

# What a check should warn about even though it cannot fix it: a word this
# engine is known to get wrong, that only a pronunciation entry will solve.
SAY_AS = {           # {'Murchison': 'MUR chih sun'} - grows as you find them
    # the ones this channel has already tripped over
    'Denisovans': 'Denisso vans', 'Denisovan': 'Denisso van', 'Denisova': 'Denissova',
    'Neanderthals': 'Nee ander tals', 'Neanderthal': 'Nee ander tal',
    'Shanidar': 'Shah nee dar', 'Levallois': 'Le val wah', 'Paabo': 'Pah bo',
    'Svante': 'Svan teh', 'Eurasia': 'Yoo ray zha',
}


def load_say_as(root=None):
    """`pronounce.txt` in the project: one `word = how it is said` per line."""
    import os
    root = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(root, 'pronounce.txt')
    try:
        for ln in open(p, encoding='utf-8-sig'):
            ln = ln.strip()
            if not ln or ln.startswith('#') or '=' not in ln:
                continue
            w, how = ln.split('=', 1)
            if w.strip():
                SAY_AS[w.strip()] = how.strip()
    except OSError:
        pass


load_say_as()


def _num_token(m):
    s = m.group(0)
    # a range or a score: 50/50, 2-3
    if '/' in s:
        a, _, b = s.partition('/')
        return number(a) + ' ' + number(b)
    if '.' in s:
        return decimal(s)
    n = int(s)
    # a bare four-digit number in a sentence is nearly always a year
    if 1100 <= n <= 2099 and len(s) == 4:
        return year(n)
    return number(n)


# 1900s, 90s - a decade, not a number with a letter stuck on it
_DECADE = re.compile(r'\b(\d{2,4})s\b')
_ORD = re.compile(r'\b(\d+)(st|nd|rd|th)\b', re.I)
_NUM = re.compile(r'\b\d+(?:[./]\d+)?\b')
_TITLE = re.compile(r'\b(' + '|'.join(sorted(TITLES, key=len, reverse=True))
                    + r')\.?(?=\s)')
_UNIT = re.compile(r'\b(' + '|'.join(sorted(UNITS, key=len, reverse=True))
                   + r')\b')
_MONEY = re.compile(r'([' + ''.join(CURRENCY) + r'])\s?(\d+(?:\.\d+)?)')
_INITIALS = re.compile(r'\b([A-Z]\.){2,}')


def spoken(text, extra=None):
    """The line as the voice should hear it.

    Order matters: ordinals before plain numbers, or `1st` becomes `one st`.
    Symbols after numbers, so `18%` has already become `eighteen` by the time
    the per-cent arrives.
    """
    s = str(text or '')
    for word, how in (extra or SAY_AS).items():
        s = re.sub(r'\b' + re.escape(word) + r'\b', how, s)
    s = _INITIALS.sub(lambda m: ' '.join(m.group(0).replace('.', '')) + ' ', s)
    # 1,600 and 2,300,000,000 are one number each: the commas are grouping,
    # not pauses, and they used to split the number into pieces
    s = re.sub(r'([' + ''.join(CURRENCY) + r'])\s?(\d{1,3}(?:,\d{3})+)(?!\d)',
               lambda m: number(int(m.group(2).replace(',', ''))) + ' ' + CURRENCY[m.group(1)], s)
    s = re.sub(r'(?<![\d.])(\d{1,3}(?:,\d{3})+)(?!\d)', lambda m: number(int(m.group(1).replace(',', ''))), s)
    # km/h, m/s: a rate, said "an hour" / "a second", never a slash
    s = re.sub(r'\b(km|kilometres|kilometers)\s*/\s*h\b', 'kilometres an hour', s)
    s = re.sub(r'\b(mph|miles\s*/\s*h)\b', 'miles an hour', s)
    s = re.sub(r'\bm\s*/\s*s\b', 'metres a second', s)
    s = _MONEY.sub(lambda m: m.group(2) + ' ' + CURRENCY[m.group(1)], s)
    s = _TITLE.sub(lambda m: TITLES[m.group(1)], s)
    s = _UNIT.sub(lambda m: UNITS[m.group(1)], s)
    s = _ORD.sub(lambda m: ordinal(m.group(1), m.group(2)), s)
    def _dec(m):
        w = year(m.group(1)) if len(m.group(1)) == 4 else number(m.group(1))
        return (w[:-1] + 'ies') if w.endswith('y') else (w + 's')
    s = _DECADE.sub(_dec, s)
    s = _NUM.sub(_num_token, s)
    for sym, word in SYMBOL.items():
        s = s.replace(sym, word)
    # a hyphen inside a word is a join, not a pause
    s = re.sub(r'(?<=[a-zA-Z])-(?=[a-zA-Z])', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    # expanding a symbol leaves a space in front of whatever followed it, and
    # a space before a full stop turns into a pause the writer never wrote
    s = re.sub(r'\s+([,.!?;:])', r'\1', s)
    return s.strip()


# Anything matching one of these is worth telling the writer about, because a
# reader will not notice it and the voice absolutely will.
RISKY = [
    (re.compile(r'\b\d{4}\b'), "a four-digit number - spoken as a year"),
    (re.compile(r'\b\d+\.\d+'), "a decimal - spoken digit by digit after the point"),
    (re.compile(r'\d+\s*[%°]'), "a symbol - spoken as a word"),
    (re.compile(r'\b\d+\s*/\s*\d+'), "a slash - spoken as two numbers"),
    (re.compile(r'\b[A-Z]{2,}\b'), "capitals - spoken as a word, not as letters"),
    (re.compile(r'\([^)]*\)'), "a bracket - the voice reads straight through it"),
    (re.compile(r';'), "a semicolon - the voice does not pause for one"),
    (re.compile(r'\S+@\S+|https?://|www\.'), "an address - unsayable"),
]


def risks(text):
    """What in this line will not come out of the voice the way it looks."""
    out = []
    s = str(text or '')
    for rx, why in RISKY:
        m = rx.search(s)
        if m:
            out.append((m.group(0).strip(), why))
    return out
