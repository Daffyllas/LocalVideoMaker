"""Turn a plain-text script into BEATS.

The point of this module: writing a video should mean writing dialogue, not
hand-authoring fifty Python dicts. A script looks like this:

    TITLE: What If You Never Slept?
    COVER: WHAT IF | YOU NEVER | SLEPT?!

    [scene bedroom night]
    NARRATOR: It is three in the morning, and Sam is still awake.
    SAM (tired): I'll just push through it.

    [title] WHAT IF YOU | NEVER SLEPT?

    [scene desk night]
    [label] HOUR 24
    NARRATOR: After a full day awake, reaction time falls off a cliff.

    [list] WHAT SLIPS | Reaction time | Working memory | Emotional control
    [end] LISTEN TO YOUR BODY. | Subscribe for more.

Everything is optional except the dialogue lines. Anything unrecognised is
reported with its line number rather than silently ignored.
"""
import difflib, os, re, sys, zlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'style_sketch'))
import variants as _var          # noqa: E402  (path set above)
import places as _pl             # noqa: E402
import effects as _fx            # noqa: E402
import transitions as _tr        # noqa: E402

# ---------------------------------------------------------------- vocabulary
# What TONE: accepts. Two, deliberately: a dial with five settings is a
# dial nobody moves, and the only real question is whether the video is
# a joke or not.
TONE_NAMES = ('normal', 'doc', 'documentary', 'serious')
TONE_CANON = {'documentary': 'doc', 'serious': 'doc'}

# What [prop] can put in a room: every object the place builder already
# knows how to draw. Taken from that list rather than written out again, so
# anything anybody adds to the furniture is immediately something that can
# also move.
def _prop_kinds():
    try:
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                        'style_sketch'))
        import places as _pl
        return set(_pl.PROPS)
    except Exception:
        return set()


def _insert_kinds():
    # The eighteen things a character can hold are each a finished drawing
    # that has only ever been seen at fist size. As props they can be the
    # whole shot - which is what an insert IS, and why this engine had none.
    try:
        import sys, os
        sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                        'style_sketch'))
        import horizontal as _h
        return set(_h.HELD) | {'screen', 'hand'}
    except Exception:
        return {'screen', 'hand'}


# Worked out on FIRST USE, never at import.
#
# This used to be computed here, at module level, and that one line broke
# every command-line render in the app. make_video imports screenplay to
# parse the script, which happens BEFORE it sets VM_SCRIPT; screenplay
# imported horizontal to read its held objects; and horizontal reads
# VM_SCRIPT exactly once, at ITS import, to load the beats. So horizontal
# came in early, found no script, quietly kept an empty beat list, and the
# later `import horizontal` in make_video was a cache hit that re-ran
# nothing. Result: 105 beats parsed, zero beats rendered, an empty
# durations.json, and a KeyError in audio.py a stage later - about as far
# from the cause as it is possible to land.
#
# Nothing here needs horizontal until a script actually names a prop.
_PROP_KINDS = []


def prop_kinds():
    if not _PROP_KINDS:
        _PROP_KINDS.append(_prop_kinds() | _insert_kinds())
    return _PROP_KINDS[0]


def __getattr__(name):
    # So `screenplay.PROP_KINDS` still works for anything outside this file
    # - the verifier reads it - without the import happening at load.
    if name == 'PROP_KINDS':
        return prop_kinds()
    raise AttributeError(name)
PROP_FIELDS = ('x', 'y', 'size', 'rot', 'fade')
# How a thing moves, as opposed to where it ends up. Five, because
# these are the distinct EVENTS - arriving somewhere, crossing a
# frame, hitting something, being thrown - and a dial with twenty
# settings is a dial nobody moves.
MOTION_STYLES = ('glide', 'spring', 'drive', 'hit', 'toss')

POSES = ['stand', 'point', 'rub', 'slump', 'coffee', 'panic', 'wired',
         'sit', 'sitbed', 'lie', 'collapse', 'armsout',
         # ---- survival. Four postures a story set outdoors needs and a
         # story set in a bedroom never did. `hurtarm` and `lookup` are arm
         # changes on a standing body; `wade` and `falling` move the legs,
         # and `falling` brings its own seat because there is nothing else
         # in this engine a person is strapped to.
         'wade', 'falling', 'hurtarm', 'lookup',
         # ---- the medieval set. Three of these change what the legs do, and
         # they are the postures the period runs on: most of what happens in a
         # hall, a church or a court is somebody putting themselves lower than
         # somebody else.
         'kneel', 'bow', 'pray', 'sword', 'chained', 'carry', 'ride',
         # ---- the gym. Five of these move the legs; `flex` is the one a
         # training video actually ends on.
         'squat', 'deadlift', 'press', 'curl', 'flex', 'plank', 'pushup',
         'run', 'stretch',
         # ---- the creator set. Seven of these move the legs; the rest are
         # arm changes, because what separates checking your phone from
         # filming yourself with it is entirely the arms. The phone itself is
         # not a pose at all - see HOLDS below.
         'phone', 'texting', 'scroll', 'selfie', 'film', 'showphone',
         'shockphone', 'hideface', 'facepalm', 'cringe', 'celebrate', 'shrug',
         'freeze', 'typing', 'vogue', 'makeup', 'hair', 'headphones', 'mirror',
         'peek', 'rush', 'sneak', 'search', 'dance', 'dress',
         # ---- male body language. Half of this set is deliberately almost
         # nothing - a hand in a pocket, arms folded, a wrist turned over -
         # because fashion content is made of those and every pose in the
         # engine before them was busy doing something.
         'fitfront', 'turntoside', 'backpose', 'shoulderpose', 'shoeflex',
         'watchshow', 'checkwatch', 'handsinpockets', 'onehandpocket',
         'armscrossed', 'adjust', 'adjustcuffs', 'chinrub', 'fistbump',
         'brohug', 'doublebicep', 'chestpose', 'sunglasseson',
         'lookdownatfit', 'leanwall', 'sitforward', 'manspread',
         # ---- gaming, tech and cars. Three rooms a male creator lives in.
         'gaming', 'rage', 'victory', 'headseton', 'unbox', 'drive',
         'startcar', 'leanoncar',
         # Performances rather than positions: these play out over a
         # second or so and then hold. They live in the FACE, which is
         # the one place this character's huge head is an advantage.
         'doubletake', 'eyeroll', 'jawdrop', 'fakelaugh']
# The chart shapes an explainer actually needs. `meter`, `brain` and
# `clockface` stay where they are as [diagram] - those are pictures of a thing,
# these are pictures of NUMBERS.
CHARTS = ('bars', 'pie', 'line', 'scale', 'stat', 'steps')

# What each shape is FOR. The picker, the docs and the error messages all read
# these, so the words under a button cannot drift from the thing it draws.
CHART_BLURB = {
    'bars': "bars side by side - the workhorse for comparing two numbers",
    'pie': "a ring, with the biggest share as a percentage in the hole",
    'line': "a trend, drawing itself left to right",
    'scale': "a balance beam - the tilt is the argument",
    'stat': "one enormous number. The most screenshot-able frame you can cut",
    'steps': "A to B to C, with arrows between",
}

# An example for each, so a button can drop in a line that already WORKS. A
# chart with no numbers after it draws nothing, and a picker that hands you an
# empty one has taught you nothing about how to fill it.
CHART_EXAMPLE = {
    'bars': "[chart bars] Calories a day | Real food 2100 | Processed 2600",
    'pie': "[chart pie] What is in it | Sugar 40 | Water 35 | Food 25",
    'line': "[chart line] Weight, week by week | 1 82 | 2 84 | 3 87 | 4 91",
    'scale': "[chart scale] Same salt | Home cooked 1.2 | Ready meal 3.8",
    'stat': "[chart stat] Every single day | Extra calories 500",
    'steps': "[chart steps] How it gets in | Grown | Processed | Sold | You",
}

# Objects that pop into a shot to carry a point. Not scenery - these arrive on
# a beat and are meant to be looked at.
ICONS = ('dna', 'family', 'map',
         'burger', 'clock', 'heart', 'question', 'bang', 'skull', 'bulb',
         'money', 'pill', 'up', 'down', 'tick', 'cross', 'brainicon',
         # the body, for a video that asks the viewer to do something with theirs
         'eye', 'hand', 'foot', 'door',
         # the middle ages
         'sword', 'shield', 'crown', 'scroll', 'coin', 'flame', 'noose',
         'mask', 'rat', 'book', 'key', 'axe', 'chalice', 'hourglass',
         'quill', 'bread', 'cat',
         # the gym
         'dumbbell', 'barbell', 'plate', 'bicep', 'shaker', 'scale',
         'stopwatch', 'tape', 'egg', 'steak', 'syringe', 'whistle',
         # the nose. `nose` took four goes - the first three were drawn front
         # on, which is a view a nose has no silhouette in.
         'nose', 'airflow',
         # the internet. Half of these are counters and buttons rather than
         # things, which is what a video about being online is made of.
         'phoneicon', 'like', 'commenticon', 'share', 'views', 'follower',
         'wifi', 'battery', 'bell', 'play', 'pin', 'parcel', 'car',
         # the frozen world: the things a winter narration names in passing
         'snowflake', 'sunicon', 'jeticon', 'locomotive', 'ship', 'truck',
         'shelves', 'envelope', 'trackfire', 'chair', 'ox', 'press',
         'elephant', 'wine', 'icebed', 'orange', 'candle', 'gondola',
         'thermometer')
ICON_BLURB = {
    'dna': "a ladder with a twist in it - ancestry, inheritance, genetics",
    'family': "branching lineages ending in circles, only one of them alive",
    'map': "two landmasses and the water between them, schematic and unlabelled",
    'burger': "food, a meal, the junk you are talking about",
    'clock': "time passing, how long it took, being late",
    'heart': "health, a pulse, caring about something",
    'question': "the thing nobody knows yet",
    'bang': "warning. Danger. Look at this bit",
    'skull': "poison, death, the worst case",
    'bulb': "the idea. The answer landing",
    'money': "what it costs",
    'pill': "medicine, a dose, a drug",
    'up': "it went up",
    'down': "it went down",
    'tick': "yes, this one is fine",
    'cross': "no, this one is not",
    'brainicon': "what it does to your head",
    'eye': "seeing, looking, what the eye does and does not",
    'hand': "do this with your hand. Touching, holding, pushing",
    'foot': "do this with your foot. Standing, walking, moving",
    'door': "a doorway, open. Going through, or standing in one",
    'sword': "war, an oath, a knight. Held point down, the way it is on a tomb",
    'shield': "defence, a house, whose side somebody is on",
    'crown': "the king. Power, and who has it",
    'scroll': "a charter, a law, an order with a seal on it",
    'coin': "money in the period - a wage, a tax, a bribe",
    'flame': "fire. The burning, the beacon, the forge, the stake",
    'noose': "hanging. The sentence, and what it actually meant",
    'mask': "the plague doctor's beak. Plague, quarantine, the wrong century",
    'rat': "plague, filth, what was really carrying it",
    'book': "the bible, the ledger, the law - all one object here",
    'key': "a lock, a cell, being let out or shut in",
    'axe': "the block. Execution, and the other kind of war",
    'chalice': "the church. Communion, an oath sworn on it",
    'hourglass': "time running out. The trial, the siege, the deadline",
    'quill': "writing it down - a charter, a confession, a name on a list",
    'bread': "the whole economy. What a wage buys, what a famine takes",
    'cat': ("the familiar - the one accusation that turned a neighbour into "
            "a witch"),
    'dumbbell': "a weight. Lifting, training, the work itself",
    'barbell': "the big lifts - squat, bench, deadlift",
    'plate': "how much is on the bar. A number people care about",
    'bicep': "the arm, flexed. What the whole subject is actually about",
    'shaker': "protein, supplements, what people drink after",
    'scale': "bodyweight, and the number the video is usually arguing with",
    'stopwatch': "how long. Rest, tempo, a time to beat",
    'tape': "measuring yourself - the number that beats the scale",
    'egg': "protein from food. Cheap, and the one everybody knows",
    'steak': "meat, calories, eating enough",
    'syringe': "steroids. The thing half the comments are about anyway",
    'whistle': "a coach, a trainer, somebody telling you what to do",
    'phoneicon': "a phone. The object itself, popped into a shot",
    'like': "a heart. Liked it, loved it, how many people did",
    'commenticon': "a speech bubble. What people said underneath",
    'share': "an arrow leaving. Sending it on, reposting it",
    'views': "an eye with a count under it. How many people saw",
    'follower': "a person with a plus. Somebody new",
    'wifi': "signal. Or the lack of it, which is usually the joke",
    'battery': "how much is left. Nearly always not much",
    'bell': "notifications. The thing that will not leave you alone",
    'play': "a play triangle. A video, about to start or not loading",
    'pin': "a map pin. Where somebody is, or says they are",
    'parcel': "a delivery. It is here, or it is not",
    'car': "a car, side on. The lift that is outside",
    'nose': "a nose, in profile. Smell, breathing, the airway",
    'airflow': ("the nose with air out of ONE side and not the other - the "
                "whole nasal cycle in a single object"),
}
ICON_BLURB.update({
    'snowflake': "snow, ice, cold",
    'sunicon': "the sun, heat, summer",
    'jeticon': "a plane - flights, travel, the airport",
    'locomotive': "a train nosed into a snowdrift - trains stopped, trapped",
    'ship': "a cargo ship held in the ice - ports frozen, shipping stopped",
    'truck': "a delivery truck in the snow - deliveries that cannot move",
    'shelves': "empty shelves, crossed out - the shops running out",
    'envelope': "a letter with a red cross - the mail that stopped",
    'trackfire': "rails on fire - tracks set alight to keep them from cracking",
    'chair': "a chair going onto the fire - burning the furniture to stay warm",
    'ox': "an ox on a spit over a fire - the roast on the ice",
    'press': "a printing press",
    'elephant': "an elephant",
    'wine': "a glass of wine, frozen",
    'icebed': "a bed made of ice",
    'orange': "an orange with frost on it - the crop",
    'candle': "a candle - the only light",
    'gondola': "a gondola stuck in the ice",
    'thermometer': "a thermometer",
})
ICON_WORDS = {n: n for n in ICONS}
ICON_WORDS.update({
    # the frozen world
    'snow': 'snowflake', 'ice': 'snowflake', 'frost': 'snowflake', 'cold': 'snowflake',
    'sun': 'sunicon', 'summer': 'sunicon', 'heat': 'sunicon',
    'plane': 'jeticon', 'flights': 'jeticon', 'flight': 'jeticon', 'airport': 'jeticon',
    'railway': 'locomotive', 'rails': 'locomotive', 'trains': 'locomotive', 'stucktrain': 'locomotive',
    'ships': 'ship', 'port': 'ship', 'ports': 'ship', 'cargo': 'ship',
    'trucks': 'truck', 'lorry': 'truck', 'delivery': 'truck',
    'shelf': 'shelves', 'grocery': 'shelves', 'groceries': 'shelves', 'emptyshelves': 'shelves',
    'mail': 'envelope', 'post': 'envelope', 'letter': 'envelope', 'nomail': 'envelope',
    'burningtracks': 'trackfire', 'railfire': 'trackfire',
    'furniture': 'chair', 'burnfurniture': 'chair', 'chairfire': 'chair',
    'oxen': 'ox', 'roast': 'ox', 'spit': 'ox',
    'printingpress': 'press', 'printing': 'press',
    'frozenwine': 'wine', 'wineglass': 'wine', 'goblet': 'wine',
    'bedofice': 'icebed', 'icefurniture': 'icebed',
    'oranges': 'orange', 'citrus': 'orange', 'orangejuice': 'orange',
    'candlelight': 'candle',
    'gondolastuck': 'gondola',
    'thermo': 'thermometer',
    'food': 'burger', 'meal': 'burger', 'eat': 'burger', 'junk': 'burger',
    'time': 'clock', 'hours': 'clock', 'wait': 'clock', 'late': 'clock',
    'love': 'heart', 'health': 'heart', 'pulse': 'heart',
    'what': 'question', 'huh': 'question', 'why': 'question', 'unknown': 'question',
    'warning': 'bang', 'alert': 'bang', 'danger': 'bang', 'careful': 'bang',
    'death': 'skull', 'dead': 'skull', 'poison': 'skull', 'toxic': 'skull',
    'idea': 'bulb', 'light': 'bulb', 'answer': 'bulb', 'think': 'bulb',
    'cash': 'money', 'cost': 'money', 'price': 'money', 'dollar': 'money',
    'drug': 'pill', 'medicine': 'pill', 'dose': 'pill',
    'rise': 'up', 'more': 'up', 'increase': 'up', 'higher': 'up',
    'fall': 'down', 'less': 'down', 'decrease': 'down', 'lower': 'down',
    'yes': 'tick', 'good': 'tick', 'correct': 'tick', 'right2': 'tick',
    'no': 'cross', 'bad': 'cross', 'wrong': 'cross', 'stop': 'cross',
    'brain': 'brainicon', 'mind': 'brainicon', 'head': 'brainicon',
    'see': 'eye', 'look': 'eye', 'watch': 'eye', 'vision': 'eye',
    'sight': 'eye', 'blind': 'eye', 'stare': 'eye',
    'finger': 'hand', 'fingers': 'hand', 'touch': 'hand', 'palm': 'hand',
    'push': 'hand', 'hold': 'hand',
    'feet': 'foot', 'leg': 'foot', 'step': 'foot', 'walk': 'foot',
    'doorway': 'door', 'frame': 'door', 'exit': 'door', 'doorframe': 'door',
    # the middle ages
    'blade': 'sword', 'war': 'sword', 'knight': 'sword', 'weapon': 'sword',
    'defend': 'shield', 'guard': 'shield', 'arms': 'shield',
    'king': 'crown', 'queen': 'crown', 'royal': 'crown', 'throne': 'crown',
    'charter': 'scroll', 'law': 'scroll', 'order': 'scroll', 'decree': 'scroll',
    'gold': 'coin', 'wage': 'coin', 'tax': 'coin', 'coins': 'coin',
    'fire': 'flame', 'burn': 'flame', 'burning': 'flame', 'stake': 'flame',
    'torch': 'flame',
    'hang': 'noose', 'hanging': 'noose', 'rope': 'noose', 'gallows': 'noose',
    'plague': 'mask', 'doctor': 'mask', 'beak': 'mask', 'quarantine': 'mask',
    'rats': 'rat', 'vermin': 'rat', 'filth': 'rat',
    'bible': 'book', 'ledger': 'book', 'records': 'book', 'read': 'book',
    'lock': 'key', 'cell': 'key', 'prison': 'key', 'unlock': 'key',
    'execution': 'axe', 'behead': 'axe', 'block': 'axe', 'chop': 'axe',
    'cup': 'chalice', 'church': 'chalice', 'communion': 'chalice',
    'oath': 'chalice',
    'sand': 'hourglass', 'timer': 'hourglass', 'running out': 'hourglass',
    'pen': 'quill', 'feather': 'quill', 'write': 'quill', 'sign': 'quill',
    'confession': 'quill',
    'loaf': 'bread', 'famine': 'bread', 'harvest': 'bread', 'wheat': 'bread',
    'familiar': 'cat', 'kitten': 'cat', 'witchcraft': 'cat', 'omen': 'cat',
    # the gym
    'weight': 'dumbbell', 'weights': 'dumbbell', 'train': 'dumbbell',
    'lifting': 'dumbbell', 'gym': 'dumbbell',
    'bar': 'barbell', 'squat': 'barbell', 'deadlift': 'barbell',
    'plates': 'plate', 'kilo': 'plate', 'kilos': 'plate',
    'muscle': 'bicep', 'arm': 'bicep', 'gains': 'bicep', 'strong': 'bicep',
    'flex': 'bicep',
    'protein': 'shaker', 'shake': 'shaker', 'supplement': 'shaker',
    'weigh': 'scale', 'bodyweight': 'scale', 'scales': 'scale',
    'kg': 'scale',
    'timer': 'stopwatch', 'rest': 'stopwatch', 'seconds': 'stopwatch',
    'measure': 'tape', 'waist': 'tape', 'inches': 'tape',
    'eggs': 'egg', 'breakfast': 'egg',
    'meat': 'steak', 'calories': 'steak', 'eating': 'steak',
    'steroids': 'syringe', 'juice': 'syringe', 'peds': 'syringe',
    'needle': 'syringe',
    'coach': 'whistle', 'trainer': 'whistle', 'referee': 'whistle',
    # the nose
    'nostril': 'nose', 'smell': 'nose', 'sniff': 'nose', 'face2': 'nose',
    'profile': 'nose',
    'air': 'airflow', 'breath': 'airflow', 'breathe': 'airflow',
    'breathing': 'airflow', 'nostrils': 'airflow', 'flow': 'airflow',
})

EXPRS = ['neutral', 'happy', 'tired', 'exhausted', 'shock', 'dazed', 'wired',
         'sad', 'strain', 'angry', 'shut', 'panic',
         # the comedy set. The first twelve are feelings; these are faces, and
         # they are what a joke actually needs - a smirk, a scream, an eye roll
         # that says the character does not believe a word of it.
         'laugh', 'cry', 'smug', 'confused', 'evil', 'love', 'dead', 'yell',
         'disgust', 'sus', 'stoned', 'drunk',
         # ---- the stoned set. All of these keep the bloodshot eye; what
         # changes is the lid, the mouth and how far apart the pupils have
         # wandered. The red eye is the joke, so nothing here loses it.
         'baked', 'blazed', 'zonked', 'giggly', 'munchies', 'couch',
         'paranoid', 'blissed', 'glazed', 'wasted',
         # ---- the creator set, and only three of it. The spec asked for
         # awkward, embarrassed, cringe, bored, sideeye, proud and excited;
         # four of those already existed under other names - sideeye IS sus,
         # proud IS smug, excited IS happy, and a cringing face IS strain - so
         # they became aliases instead. Adding a second word for a face that
         # already exists is how a vocabulary rots.
         'bored', 'awkward', 'embarrassed',
         # and one for the male pack. `hyped` is `wired`, `confident` is
         # `smug`, `disappointed` is `sad` and trying not to laugh is the
         # `awkward` grimace - all four became aliases. This one had nothing:
         # locked on, not blinking, and nothing else on the face moving.
         'focused']

SCENES = {
    'bedroom': 'bed', 'bed': 'bed', 'night': 'bed',
    'desk': 'desk', 'office': 'desk', 'computer': 'desk',
    'living': 'living', 'room': 'living', 'home': 'living', 'lounge': 'living',
    'black': 'black', 'dark': 'black',
    'card': 'card', 'colour': 'card', 'color': 'card',
    'field': 'field', 'outside': 'field', 'outdoors': 'field', 'forest': 'forest',
    'woods': 'forest', 'river': 'field', 'battlefield': 'field',
    # more words for the same handful of rooms, so the parser stops saying no
    'lounge': 'living', 'sofa': 'living', 'couch': 'living',
    'flat': 'living', 'house': 'living', 'garden': 'field',
    'work': 'desk', 'study': 'desk', 'laptop': 'desk',
    'bedroom2': 'bed', 'asleep': 'bed',
}

# ---------------------------------------------------------- built locations
# The parts-built places (vm/style_sketch/places.py). Every one of them is a
# recipe - a shell plus a list of props - not a drawing, which is why there can
# be fifty of them. They are added here rather than written out by hand so the
# parser cannot fall out of step with what the renderer can actually draw.
#
# Several of these names used to be aliases that quietly gave you something
# else: [scene kitchen] drew a living room, [scene beach] drew a field. They
# draw the real thing now.
for _n in _pl.NAMES:
    SCENES[_n] = _n

# Other words for the same place. The parser should say yes far more often
# than it says "unknown" - somebody writing [scene loo] means the bathroom.
SCENES.update({
    'toilet': 'bathroom', 'loo': 'bathroom', 'washroom': 'bathroom',
    'bath': 'bathroom', 'shower': 'bathroom',
    'cooking': 'kitchen', 'fridge': 'kitchen',
    'shop': 'shop', 'store': 'shop', 'market': 'supermarket',
    'groceries': 'supermarket', 'aisle': 'supermarket',
    'cafe': 'restaurant', 'diner': 'restaurant', 'canteen': 'restaurant',
    'takeaway': 'restaurant', 'bar': 'restaurant',
    'class': 'classroom', 'lesson': 'classroom', 'lecture': 'classroom',
    'cubicle': 'office', 'work2': 'office', 'meeting': 'office',
    'ward': 'hospital', 'clinic': 'hospital', 'doctor': 'hospital',
    'motel': 'hotel', 'room2': 'hotel',
    'movies': 'cinema', 'theatre': 'cinema', 'film': 'cinema',
    'terminal': 'airport', 'departures': 'airport', 'gate': 'airport',
    'lift': 'elevator',
    'books': 'library', 'reading': 'library',
    'coach': 'bus', 'tube': 'subway', 'metro': 'subway', 'platform': 'subway',
    'passage': 'corridor', 'landing': 'corridor',
    'lockers': 'school', 'hall': 'school',
    'depot': 'warehouse', 'storage': 'warehouse', 'stockroom': 'warehouse',
    'carpark': 'parking', 'lot': 'parking',
    'road': 'street', 'city': 'street', 'town': 'street', 'downtown': 'street',
    'neighbourhood': 'suburb', 'neighborhood': 'suburb', 'houses': 'suburb',
    'sand': 'beach', 'seaside': 'beach', 'shore': 'beach', 'pier': 'beach',
    'dunes': 'desert', 'sahara': 'desert', 'wasteland': 'desert',
    'winter': 'snow', 'blizzard': 'snow',
    'countryside': 'farm', 'barn': 'farm', 'field2': 'farm',
    'hills': 'mountain', 'peak': 'mountain', 'cliff': 'mountain',
    'motorway': 'highway', 'freeway': 'highway',
    'site': 'construction', 'building_site': 'construction', 'roadworks': 'construction',
    'petrol': 'garage_forecourt', 'gas': 'garage_forecourt',
    'fuel': 'garage_forecourt', 'station2': 'garage_forecourt',
    'roof': 'rooftop', 'ledge': 'rooftop',
    'river': 'riverbank', 'lake': 'riverbank', 'stream': 'riverbank',
    'camp': 'campsite', 'tent': 'campsite',
    'vault': 'bunker', 'silo2': 'bunker',
    'refuge': 'shelter', 'safehouse': 'shelter',
    'laboratory': 'lab', 'research': 'lab', 'science': 'lab',
    'control': 'controlroom', 'command': 'controlroom', 'mission': 'controlroom',
    'reactor': 'powerstation', 'plant': 'powerstation', 'generator': 'powerstation',
    'datacentre': 'server', 'datacenter': 'server', 'servers': 'server',
    'tunnel': 'mine', 'shaft': 'mine',
    'cavern': 'cave', 'underground': 'cave',
    # ---- the Pleistocene ------------------------------------------------
    # `forest` and `mountain` already exist and are not these. A steppe is
    # open ground with one ridge and nothing in the middle of it, which is
    # the shot every one of these stories is built on: a person crossing a
    # space that has nobody else in it.
    'steppe': 'steppe', 'valley': 'steppe', 'grassland': 'steppe',
    'plain': 'steppe', 'tundra': 'coldsteppe',
    'steppedusk': 'steppedusk', 'valleydusk': 'steppedusk',
    'coldsteppe': 'coldsteppe', 'coldvalley': 'coldsteppe',
    'icevalley': 'coldsteppe',
    'nightfire': 'nightfire', 'campfire': 'nightfire', 'firecircle': 'nightfire',
    'bonehut': 'bonehut', 'mammothhut': 'bonehut', 'bonehouse': 'bonehut',
    # ---- the frozen world. Real landmarks under ice, for a 'worst winter'
    # episode: each one is the picture that says WHERE, drawn cold.
    'frozenfalls': 'frozenfalls', 'niagara': 'frozenfalls', 'falls': 'frozenfalls',
    'waterfall': 'frozenfalls',
    'frostfair': 'frostfair', 'thames': 'frostfair', 'frozenriver': 'frostfair',
    'london': 'frostfair',
    'chicago': 'chicago', 'skyline': 'chicago', 'lakefront': 'chicago',
    'darkstreet': 'darkstreet', 'texas': 'darkstreet', 'blackout': 'darkstreet',
    'powerlines': 'darkstreet',
    'orangegrove': 'orangegrove', 'grove': 'orangegrove', 'florida': 'orangegrove',
    'orchard': 'orangegrove',
    'drifts': 'drifts', 'blizzard1888': 'drifts', 'buried': 'drifts',
    'snowdrifts': 'drifts', 'newyork': 'drifts',
    'timessquare': 'timessquare', 'emptysquare': 'timessquare',
    'citysquare': 'timessquare',
    'venice': 'venice', 'canal': 'venice', 'lagoon': 'venice',
    'colosseum': 'colosseum', 'rome': 'colosseum', 'arena': 'colosseum',
    'paris': 'paris', 'seine': 'paris', 'eiffel': 'paris',
    'snowdunes': 'snowdunes', 'sahara': 'snowdunes', 'desertsnow': 'snowdunes',
    'ainsefra': 'snowdunes',
    'redsquare': 'redsquare', 'moscow': 'redsquare', 'kremlin': 'redsquare',
    'icepalace': 'icepalace', 'palaceofice': 'icepalace',
    'oymyakon': 'oymyakon', 'siberia': 'oymyakon', 'frozenvillage': 'oymyakon',
    'tokyo': 'tokyo', 'shibuya': 'tokyo', 'japan': 'tokyo',
    'volcano': 'volcano', 'tambora': 'volcano', 'eruption': 'volcano',
    'harbour': 'harbour', 'sydney': 'harbour', 'harbor': 'harbour',
    'departures': 'departures', 'cancelled': 'departures', 'flightboard': 'departures',
    # ---- the coast, for an asteroid-in-the-ocean episode
    'openocean': 'openocean', 'ocean': 'openocean', 'opensea': 'openocean', 'atsea': 'openocean',
    'hilltop': 'hilltop', 'ridge': 'hilltop', 'highground': 'hilltop', 'lookout': 'hilltop',
    'waterfront': 'waterfront', 'promenade': 'waterfront', 'seafront': 'waterfront', 'esplanade': 'waterfront',
    'port': 'port', 'harbourport': 'port', 'docks': 'port', 'containerport': 'port',
    'shelterfire': 'shelterfire', 'rockshelter': 'shelterfire',
    'hearthcave': 'shelterfire', 'camphearth': 'shelterfire',
    'explain': 'explain', 'plain_bg': 'explain', 'blank': 'explain',
    'board_bg': 'explain', 'diagrambg': 'explain',
    'sea': 'underwater', 'ocean': 'underwater', 'sunken': 'underwater',
    'orbit': 'space', 'stars': 'space', 'galaxy': 'space', 'void': 'space',
    'spacestation': 'station', 'iss': 'station', 'airlock': 'station',
    'lunar': 'moon', 'martian': 'mars', 'colony': 'mars',
    # The three surfaces you stand ON, with nothing built on them. `mars` is
    # still the colony it has always been, so no existing script moves.
    'venus': 'venus', 'venussurface': 'venus',
    'mercury': 'mercury', 'mercurysurface': 'mercury',
    'marsbare': 'marsbare', 'marssurface': 'marsbare',
    'redplanet': 'marsbare', 'baremars': 'marsbare',

    # The Amazon. `forest` and `woods` already exist and are a temperate
    # wood on bright grass - correct for what they were built for and wrong
    # for this, so these are their own places rather than a night variant of
    # those. `jungle` was the obvious word and was missing entirely.
    'rainforest': 'rainforest', 'jungle': 'rainforest',
    'amazon': 'rainforest', 'undergrowth': 'rainforest',
    'deepforest': 'deepforest', 'deepjungle': 'deepforest',
    # Not 'nowhere', which reads better and is the word the checker uses as
    # its example of a word that does not exist - claiming it would have
    # quietly disabled the test that every unknown word is refused.
    'lostforest': 'deepforest',
    'creek': 'creek', 'stream2': 'creek', 'shallows': 'creek',
    'wading': 'creek', 'watercourse': 'creek',
    'canopy': 'canopy', 'treetops': 'canopy', 'fromabove': 'canopy',
    'rivershack': 'rivershack', 'boat': 'rivershack',
    'hunterhut': 'rivershack', 'riverhut': 'rivershack',
    'station': 'station', 'researchstation': 'station',
    'fieldstation': 'station', 'panguana': 'station',
    'cabin': 'cabin', 'aircraft': 'cabin', 'airliner': 'cabin',
    'plane': 'cabin', 'planeseat': 'cabin',
    'clouds': 'sky', 'air': 'sky', 'above': 'sky',
    'workshop': 'garage', 'car': 'garage',
    'cellar': 'basement', 'loft': 'attic',
    'corridor2': 'hallway', 'passageway': 'hallway',
})

# ---- the middle ages. These are added AFTER the block above on purpose: a
# couple of them ('hall', 'camp') are words that block already spends on
# something modern, and the medieval meaning is the one somebody writing a
# medieval script means. The old scene is still there under its own name.
SCENES.update({
    'greathall': 'greathall', 'hall': 'greathall', 'feast': 'greathall',
    'keep': 'greathall', 'banquet': 'greathall',
    'throneroom': 'throneroom', 'court': 'throneroom', 'audience': 'throneroom',
    'tavern': 'tavern', 'inn': 'tavern', 'alehouse': 'tavern',
    'cottage': 'cottage', 'hovel': 'cottage', 'hut': 'cottage',
    'castle': 'castle', 'fortress': 'castle', 'stronghold': 'castle',
    'siege': 'siege', 'walls': 'siege', 'rampart': 'siege',
    'battlement': 'siege', 'attack': 'siege',
    'dungeon': 'dungeon', 'gaol': 'dungeon', 'jail': 'dungeon',
    'oubliette': 'dungeon',
    'forge': 'forge', 'smithy': 'forge', 'blacksmith': 'forge',
    'village': 'village', 'hamlet': 'village', 'manor': 'village',
    'marketsquare': 'marketsquare', 'fair': 'marketsquare',
    'stalls': 'marketsquare', 'bazaar': 'marketsquare',
    'square': 'square', 'pyre': 'square', 'execution': 'square',
    'scaffold': 'square',
    'monastery': 'monastery', 'abbey': 'monastery', 'cathedral': 'monastery',
    'chapel': 'monastery', 'priory': 'monastery', 'cloister': 'monastery',
    'courtroom': 'courtroom', 'trial': 'courtroom', 'tribunal': 'courtroom',
    'inquisition': 'courtroom', 'assize': 'courtroom',
    'warcamp': 'warcamp', 'encampment': 'warcamp', 'army': 'warcamp',
    'duckingpond': 'duckingpond', 'ducking': 'duckingpond',
    'swimming': 'duckingpond', 'ordeal': 'duckingpond',
    # 'battlefield' used to draw an empty green field, which is a picture of
    # nothing. On this channel it means the walls.
    'battlefield': 'siege',
})

# ---- the gym. Same rule as the medieval block: added last, so where a word
# is spent on something else the training meaning wins. `gym` itself is not a
# new place - it is the old one, rebuilt with weights in it.
SCENES.update({
    'weightroom': 'weightroom', 'weights': 'weightroom',
    'freeweights': 'weightroom', 'ironroom': 'weightroom',
    'cardio': 'cardio', 'treadmill': 'cardio', 'machines': 'cardio',
    'studio': 'studio', 'yoga': 'studio', 'pilates': 'studio',
    'class': 'studio',
    'changingroom': 'changingroom', 'locker': 'changingroom',
    'lockerroom': 'changingroom', 'changing': 'changingroom',
    'homegym': 'homegym', 'garagegym': 'homegym', 'basementgym': 'homegym',
    'boxgym': 'boxgym', 'boxing': 'boxgym', 'ring': 'boxgym',
    'crossfit': 'boxgym',
    'track': 'track', 'running': 'track', 'athletics': 'track',
    'lane': 'track',
    'calisthenics': 'calisthenics', 'bars': 'calisthenics',
    'outdoorgym': 'calisthenics', 'streetworkout': 'calisthenics',
})

# ---- the creator rooms. Four, and only four: the brief was to reuse what is
# already here first, and a bedroom is a bedroom whoever is filming in it. What
# was actually missing was a room set up to film IN, a place to get ready, a
# place clothes live, and the inside of a car.
SCENES.update({
    'gamingroom': 'gamingroom', 'gaming_room': 'gamingroom',
    'gamingsetup': 'gamingroom', 'battlestation': 'gamingroom',
    'driveway': 'driveway', 'carexterior': 'driveway',
    'outsidecar': 'driveway',
    'creatorstudio': 'creatorstudio', 'setup': 'creatorstudio',
    'ringlight': 'creatorstudio', 'filmingroom': 'creatorstudio',
    'contentroom': 'creatorstudio',
    'vanity': 'vanity', 'dresser': 'vanity', 'makeupdesk': 'vanity',
    'gettingready': 'vanity',
    'closet': 'closet', 'wardrobe': 'closet', 'walkin': 'closet',
    'clothes': 'closet',
    'carinterior': 'carinterior', 'incar': 'carinterior',
    'driving': 'carinterior', 'passenger': 'carinterior',
    'backseat': 'carinterior',
})

# ------------------------------------------------------------- the social UI
# The phone's own furniture: a notification sliding in, a message, a comment,
# a counter. It is one of the few things in this format that is not a picture
# of the world but an interface laid over it, which is why it is drawn last of
# everything and lives in the top half where no subtitle can reach it.
#
# Deliberately nobody's app. No real logo, no cloned layout, no trademarked
# colour: a dark rounded card, a square where an icon goes, a bold line and a
# quiet one. That shape is what a viewer reads as "a phone just did something"
# and it belongs to no company. The renderer holds the drawings
# (horizontal.SOCIAL_FN); this is only the vocabulary.
SOCIALS = ('notification', 'message', 'comment', 'counter')
SOCIAL_KINDS = {'notification': 'notification', 'notif': 'notification',
                'banner': 'notification', 'alert': 'notification',
                'message': 'message', 'text': 'message', 'dm': 'message',
                'msg': 'message',
                'comment': 'comment', 'reply': 'comment',
                'counter': 'counter', 'count': 'counter', 'views': 'counter',
                'stat': 'counter'}
SOCIAL_BLURB = {
    'notification': "a banner sliding in from the top - the interruption",
    'message': "somebody texted. A sender, and what they said",
    'comment': "one comment: a username, the comment, and its likes",
    'counter': "one enormous number - views, likes, followers",
}
SOCIAL_SHAPE = {
    'notification': "who it is from, then what it says.",
    'message': "who sent it, then what it says.",
    'comment': "a username, the comment, and optionally how many likes.",
    'counter': "what is being counted, then the number.",
}
SOCIAL_EXAMPLE = {
    'notification': "[notification] DRIVER | Arriving in 2 min",
    'message': "[message] MUM | are you coming or not",
    'comment': "[comment] user_2481 | why does he walk like that | 4.2K",
    'counter': "[counter] VIEWS | 2.8M",
}

# ------------------------------------------------------- the creator pack
# What the editor's CREATOR tab is built out of. Listed here rather than in
# editor.html for the same reason everything else is: a second copy of a
# vocabulary drifts away from the first one, and the one that drifts is always
# the one nobody regenerates.
CREATOR_POSES = ['phone', 'texting', 'scroll', 'selfie', 'film', 'showphone',
                 'shockphone', 'typing', 'vogue', 'makeup', 'hair',
                 'headphones', 'mirror', 'dance', 'dress',
                 'facepalm', 'hideface', 'cringe', 'celebrate', 'shrug',
                 'freeze', 'peek', 'sneak', 'search', 'rush']
# The fit check and the body language that goes round it. Kept as its own
# group because the editor shows it as one: these are the shots a fashion
# video is cut from, and they are not the same job as reacting to a phone.
GEAR_POSES = ['gaming', 'rage', 'victory', 'headseton', 'unbox', 'drive',
              'startcar', 'leanoncar']
FIT_POSES = ['fitfront', 'turntoside', 'backpose', 'shoulderpose', 'shoeflex',
             'watchshow', 'checkwatch', 'handsinpockets', 'onehandpocket',
             'armscrossed', 'adjust', 'adjustcuffs', 'chinrub', 'fistbump',
             'brohug', 'doublebicep', 'chestpose', 'sunglasseson',
             'lookdownatfit', 'leanwall', 'sitforward', 'manspread']
CREATOR_SCENES = ['creatorstudio', 'vanity', 'closet', 'carinterior',
                  'gamingroom', 'driveway']
CREATOR_OBJECTS = ['phoneicon', 'like', 'commenticon', 'share', 'views',
                   'follower', 'wifi', 'battery', 'bell', 'play', 'pin',
                   'parcel', 'car']
POSE_BLURB = {
    'phone': "one hand up, screen turned away from us, head down",
    'texting': "both hands on it, elbows in",
    'scroll': "one hand holds, one thumb flicks - with the flick marks",
    'selfie': "the arm goes up and out, and the face follows it",
    'film': "held out at arm's length and LEVEL, steadied with the other hand",
    'showphone': "turned round and pushed at you, screen out and big",
    'shockphone': "pulled in close with both hands - they have just read it",
    'typing': "both hands forward over a keyboard",
    'vogue': "hand on hip, other arm up behind the head. For the camera",
    'makeup': "one hand up at the cheek with something small in it",
    'hair': "both hands up in it, elbows wide",
    'headphones': "hands at the ears, cups over them",
    'mirror': "leaning in towards something just off to one side",
    'dance': "weight on one leg, one arm straight up",
    'dress': "one leg up, hopping, hands at the raised knee",
    'facepalm': "one hand across the eyes",
    'hideface': "both hands over the whole face",
    'cringe': "shoulders up, hands half-raised beside the face",
    'celebrate': "both arms up in a wide V",
    'shrug': "forearms out low and open, elbows in",
    'freeze': "arms locked dead straight. Doing nothing, on purpose",
    'peek': "leaning right out from behind an edge",
    'sneak': "crouched, on the toes, hands out in front",
    'search': "bent over, both arms down, rummaging",
    'rush': "running late - the lean, the flail and the speed lines",
    'fitfront': 'planted, chin up, arms open a few degrees. A stance, not a gesture',
    'turntoside': 'in profile - the silhouette narrows and both arms go to one side',
    'backpose': 'from behind, no face. Half of what a fit check is for',
    'shoulderpose': 'from behind with the head turned back. Outfit and face at once',
    'shoeflex': 'one foot forward on the heel, head down. The shoe is the shot',
    'watchshow': 'the wrist turned over at the camera, the other hand pointing',
    'checkwatch': 'looking at it rather than showing it',
    'handsinpockets': 'both hands gone. The most male thing a body can do',
    'onehandpocket': 'one in, one free - and the free one can hold something',
    'armscrossed': 'folded, and they properly cross',
    'adjust': 'both hands at the collar. Covers every straightening gesture',
    'adjustcuffs': 'both hands at one wrist, low. What to do with your hands',
    'chinrub': 'hand at the chin, or the beard',
    'fistbump': 'one arm straight out. Two characters doing it IS the bump',
    'brohug': 'one arm high and round, one low and in',
    'doublebicep': 'both arms up, elbows OUT and level. The elbows are the pose',
    'chestpose': 'arms down and pushed away, elbows locked. Makes the back wide',
    'sunglasseson': 'one hand at the temple. Putting them on, or taking them off',
    'lookdownatfit': 'head down, looking at your own clothes',
    'leanwall': 'leaning on something off-frame, ankles crossed',
    'sitforward': 'seated, elbows on knees, leaning in',
    'manspread': 'seated, open, taking up the whole bench',
    'gaming': 'both hands together in front, leaning at the screen',
    'rage': 'arms up and out - and still holding the controller',
    'victory': 'one fist pulled down and IN. You did it, rather than it happened',
    'headseton': 'both hands at the ears settling a headset',
    'unbox': 'bent over something, both hands down and apart',
    'drive': 'both hands on a wheel, and the wheel is drawn',
    'startcar': 'one hand forward, turning something',
    'leanoncar': 'an elbow on something at hip height, weight on the far leg',
    'doubletake': 'looks away, holds it, then snaps back with wide eyes',
    'eyeroll': 'the eyes roll up and across and the head goes with them',
    'jawdrop': 'the jaw drops and everything else stops moving',
    'fakelaugh': 'laughs with the shoulders, then goes blank instantly',
}

NARRATOR_NAMES = {'narrator', 'narr', 'n', 'vo', 'voiceover'}

# ---------------------------------------------------------------- the cover
# The thumbnail decides whether anybody presses play, so it is worth being able
# to move every piece of it. The layout lives on one line of the script - the
# Cover tab writes it, and you can still edit it by hand.
#
#   COVER: GRAVITY | DOUBLES | FOR 1 HOUR.
#   COVER LAYOUT: shot:4 | face:panic | t1:6,8,20,#ffd23f | t2:6,40,9,#ffffff
#
# t1/t2/t3 are the three lines of text: x, y, size, colour. x and y are percent
# of the frame from its top-left, size is percent of the frame height. Percent
# rather than pixels, so one layout works for both the wide and the tall cut.
COVER_COLOURS = {'yellow': '#ffd23f', 'white': '#fbfbf7', 'red': '#e8493f',
                 'black': '#16141a', 'blue': '#7ac0ea', 'green': '#79c98a',
                 'orange': '#f08a3c', 'pink': '#f08ab4'}
# size is a percentage of the frame WIDTH - see draw_text in cover.py for why
COVER_DEFAULT = [dict(x=5.0, y=7.0, size=9.6, colour='#ffd23f'),
                 dict(x=5.0, y=31.0, size=4.8, colour='#fbfbf7'),
                 dict(x=5.0, y=44.0, size=7.3, colour='#e8493f')]


COVER_FX = ('none', 'blur', 'dark', 'grey', 'burst', 'wash')


def cover_layout(text=None):
    """Where every piece of the thumbnail sits. Missing pieces get defaults."""
    out = {'shot': None, 'face': None, 'pose': None, 'scene': None,
           'bg': None, 'texts': [dict(t) for t in COVER_DEFAULT],
           # the effects. All off by default: a thumbnail that shouts is only
           # better than one that does not if you chose the shouting.
           'glow': None, 'glowsize': 1.4, 'cut': False, 'bgfx': None,
           'punch': 1.0, 'vignette': 0.0, 'shadow': False,
           # where your own picture sits behind the words. A centre crop is
           # wrong about half the time - the thing worth showing is rarely in
           # the middle of the photograph - so the crop can be moved and
           # tightened, and the numbers live in the script like everything else.
           'bgx': 0.5, 'bgy': 0.5, 'bgzoom': 1.0}
    for tok in [x.strip() for x in (text or '').split('|')]:
        if not tok or ':' not in tok:
            continue
        k, v = (x.strip() for x in tok.split(':', 1))
        k = k.lower()
        if k == 'shot':
            try:
                out['shot'] = max(1, int(v))
            except ValueError:
                pass
        elif k in ('face', 'pose', 'scene', 'bg'):
            out[k] = v or None
        elif k == 'glow':
            v = v.lower()
            out['glow'] = None if v in ('', 'off', 'none') else \
                COVER_COLOURS.get(v, v)
        elif k == 'bgfx':
            v = v.lower()
            out['bgfx'] = v if (v in COVER_FX and v != 'none') or \
                v.startswith('flat') or v.startswith('#') else None
        elif k in ('cut', 'shadow'):
            out[k] = v.lower() not in ('', 'off', 'no', 'false', '0')
        elif k in ('bgx', 'bgy'):
            try:
                out[k] = min(1.0, max(0.0, float(v)))
            except ValueError:
                pass
        elif k == 'bgzoom':
            try:
                out[k] = min(4.0, max(1.0, float(v)))
            except ValueError:
                pass
        elif k in ('punch', 'vignette', 'glowsize'):
            try:
                out[k] = float(v)
            except ValueError:
                pass
        elif k in ('t1', 't2', 't3'):
            i = int(k[1]) - 1
            bits = [b.strip() for b in v.split(',')]
            for j, key in enumerate(('x', 'y', 'size')):
                if j < len(bits):
                    try:
                        out['texts'][i][key] = float(bits[j])
                    except ValueError:
                        pass
            if len(bits) > 3 and bits[3]:
                c = bits[3].lower()
                out['texts'][i]['colour'] = COVER_COLOURS.get(c, c)
            if len(bits) > 4:                      # a solid block behind it
                c = bits[4].strip().lower()
                out['texts'][i]['band'] = (None if c in ('', 'none', 'off')
                                           else COVER_COLOURS.get(c, c))
            if len(bits) > 5:                      # and a bit of a tilt
                try:
                    out['texts'][i]['tilt'] = float(bits[5])
                except ValueError:
                    pass
    return out


def cover_line(lay):
    """The other direction: a layout back into the line the editor writes."""
    bits = []
    if lay.get('shot'):
        bits.append(f"shot:{int(lay['shot'])}")
    for k in ('face', 'pose', 'scene', 'bg'):
        if lay.get(k):
            bits.append(f"{k}:{lay[k]}")
    for k, off in (('glow', None), ('bgfx', None)):
        if lay.get(k):
            bits.append(f"{k}:{lay[k]}")
    for k, off in (('cut', False), ('shadow', False)):
        if lay.get(k):
            bits.append(f"{k}:on")
    if abs(float(lay.get('punch', 1.0)) - 1.0) > 0.01:
        bits.append(f"punch:{float(lay['punch']):g}")
    if float(lay.get('vignette', 0) or 0) > 0.01:
        bits.append(f"vignette:{float(lay['vignette']):g}")
    if abs(float(lay.get('glowsize', 1.4)) - 1.4) > 0.01:
        bits.append(f"glowsize:{float(lay['glowsize']):g}")
    for i, t in enumerate(lay.get('texts') or [], 1):
        v = f"t{i}:{t['x']:g},{t['y']:g},{t['size']:g},{t['colour']}"
        if t.get('band') or t.get('tilt'):
            v += ',' + (t.get('band') or 'none')
        if t.get('tilt'):
            v += f",{float(t['tilt']):g}"
        bits.append(v)
    return ' | '.join(bits)

# ---------------------------------------------------------------- the camera
# How close the frame sits to whoever is on screen. Left alone, the app picks
# per shot: wide when the location changes, close when a face changes or a line
# lands hard, mid the rest of the time. Ten minutes of one unchanging wide shot
# is the fastest way to lose somebody, and it is not a thing anyone should have
# to remember to fix.
# `far` stands twice as far back as `wide`. It is never chosen automatically -
# the app picks between wide, mid and close on its own, and standing right back
# is a decision about the shot, not a default anybody should be handed.
# What a [cue] is allowed to fire. Deliberately short: these are the three
# things that already know how to start at a moment and play out from there.
# A camera move is not on the list because a move is a property of the whole
# beat, and half a push is not a thing.
CUE_KINDS = ('pop', 'label', 'fx')
SHOTS = {'far': 'far', 'verywide': 'far', 'wideshot': 'far', 'away': 'far',
         'distant': 'far', 'back': 'far', 'tiny': 'far', 'establishing': 'far',
         'wide': 'wide', 'full': 'wide', 'room': 'wide', 'out': 'wide',
         'mid': 'mid', 'medium': 'mid', 'half': 'mid', 'body': 'mid',
         'close': 'close', 'closeup': 'close', 'close-up': 'close',
         'face': 'close', 'tight': 'close', 'in': 'close',
         # Head to toe and nothing else. `wide` shows the room, `mid` cuts the
         # legs off at the knee, and neither of those is any use for a video
         # about a pair of shoes.
         'fit': 'fit', 'fullbody': 'fit', 'headtotoe': 'fit', 'outfit': 'fit',
         'whole': 'fit',
         # The mechanism, not the face: a close crop on the point where the
         # tool meets the work - the drill on the board, the hammer on the
         # core, the hands on the wound. Falls back to a mid shot when
         # nobody on screen is doing anything with their hands.
         'detail': 'detail', 'hands': 'detail', 'insert': 'detail', 'macro': 'detail'}
# faces worth pushing in on
STRONG_EXPR = {'shock', 'panic', 'wired', 'angry', 'sad', 'exhausted', 'strain'}

# How dialogue appears on screen.
#   on   - narrator bar along the bottom, speech bubbles for characters
#   pop  - one big centred caption for everybody, lighting up word by word,
#          which is what short-form video looks like now
#   off  - bubbles only
#   none - no text at all
CAPTION_MODES = {'on': 'on', 'bar': 'on', 'subtitles': 'on',
                 'pop': 'pop', 'words': 'pop', 'karaoke': 'pop', 'big': 'pop',
                 'off': 'off', 'none': 'none', 'no': 'none'}

# Words people actually type. Every one of these used to be an error, which is
# a wall in the first five minutes of using the app for no reason - the feeling
# already exists, it just had a different name.
EXPR_ALIASES = {
    # 'confused' is its own face now - one brow up, one down. 'thinking' and
    # 'lost' keep the old vacant stare, because they are not the same thing.
    'thinking': 'dazed', 'lost': 'dazed', 'blank': 'dazed', 'vacant': 'dazed',
    'laughing': 'laugh', 'lol': 'laugh', 'giggle': 'laugh', 'cackle': 'laugh',
    'crying': 'cry', 'sob': 'cry', 'sobbing': 'cry', 'tears': 'cry',
    'weeping': 'cry', 'bawling': 'cry',
    'smirk': 'smug', 'smirking': 'smug', 'cocky': 'smug', 'proud': 'smug',
    'pleased_with_self': 'smug', 'sly': 'smug',
    'puzzled': 'confused', 'baffled': 'confused', 'huh': 'confused',
    'what': 'confused', 'unsure': 'confused',
    'evil': 'evil', 'villain': 'evil', 'sinister': 'evil', 'devious': 'evil',
    'scheming': 'evil', 'grin': 'evil',
    'inlove': 'love', 'hearts': 'love', 'smitten': 'love', 'adoring': 'love',
    'crush': 'love',
    'ded': 'dead', 'deceased': 'dead', 'gone': 'dead', 'ko': 'dead',
    'knockedout': 'dead', 'xeyes': 'dead',
    'yelling': 'yell', 'shout': 'yell', 'shouting': 'yell', 'scream': 'yell',
    'screaming': 'yell', 'rage': 'yell',
    'disgusted': 'disgust', 'gross': 'disgust', 'yuck': 'disgust',
    'eww': 'disgust', 'sick': 'disgust', 'revolted': 'disgust',
    'suspicious': 'sus', 'sideeye': 'sus', 'side_eye': 'sus', 'doubt': 'sus',
    'doubtful': 'sus', 'skeptical': 'sus', 'sceptical': 'sus',
    'high': 'stoned', 'baked': 'stoned', 'blazed': 'stoned', 'zonked': 'stoned',
    'redeyes': 'stoned', 'red_eyes': 'stoned', 'wasted': 'stoned',
    'stoner': 'stoned', 'chill': 'stoned',
    'drunk': 'drunk', 'tipsy': 'drunk', 'hammered': 'drunk', 'wobbly': 'drunk',
    'hungover': 'drunk', 'dizzy': 'drunk',
    'worried': 'sad', 'upset': 'sad', 'unhappy': 'sad', 'down': 'sad',
    'annoyed': 'angry', 'furious': 'angry', 'mad': 'angry', 'cross': 'angry',
    'nervous': 'panic', 'scared': 'panic', 'afraid': 'panic', 'terrified': 'panic',
    'surprised': 'shock', 'stunned': 'shock', 'amazed': 'shock',
    'sleepy': 'tired', 'yawning': 'tired', 'weary': 'tired',
    'wrecked': 'exhausted', 'drained': 'exhausted', 'done': 'exhausted',
    'smiling': 'happy', 'glad': 'happy', 'pleased': 'happy', 'excited': 'happy',
    'calm': 'neutral', 'normal': 'neutral', 'straight': 'neutral',
    'asleep': 'shut', 'sleeping': 'shut', 'eyesshut': 'shut',
    'stressed': 'strain', 'trying': 'strain', 'effort': 'strain',
    'buzzing': 'wired', 'manic': 'wired', 'caffeinated': 'wired',
    # the creator set
    'boring': 'bored', 'unimpressed': 'bored', 'overit': 'bored',
    'deadpan': 'bored', 'meh': 'bored',
    'grimace': 'awkward', 'caught': 'awkward', 'yikes': 'awkward',
    'oops': 'awkward', 'awks': 'awkward',
    'blushing': 'embarrassed', 'blush': 'embarrassed', 'shy': 'embarrassed',
    'ashamed': 'embarrassed', 'flustered': 'embarrassed',
    'wince': 'strain', 'cringeface': 'strain',
    # the male creator set. Four of the six the brief asked for already
    # existed under other names, so they are aliases rather than new faces.
    'lockedin': 'focused', 'concentrating': 'focused', 'dialedin': 'focused',
    'locked': 'focused', 'serious': 'focused',
    'hyped': 'wired', 'amped': 'wired', 'buzzing_': 'wired',
    'confident': 'smug', 'cocky_': 'smug',
    'disappointed': 'sad', 'gutted': 'sad', 'deflated': 'sad',
    'tryingnottolaugh': 'awkward', 'holdingitin': 'awkward',
    # the stoned set
    'high': 'baked', 'toasted': 'baked', 'cooked': 'baked',
    'lit': 'blazed', 'gone': 'blazed', 'faded': 'blazed',
    'wrecked': 'zonked', 'fried': 'zonked', 'melted': 'zonked',
    'giggles': 'giggly', 'giggling': 'giggly', 'cackling': 'giggly',
    'snacks': 'munchies', 'peckish': 'munchies', 'craving': 'munchies',
    'sofa': 'couch', 'couchlock': 'couch', 'slumped2': 'couch',
    'twitchy': 'paranoid', 'jumpy': 'paranoid', 'anxious': 'paranoid',
    'blissful': 'blissed', 'content': 'blissed', 'serene': 'blissed',
    'vacant': 'glazed', 'blank': 'glazed', 'spaced': 'glazed',
    'hammered': 'wasted', 'smashed': 'wasted', 'trashed': 'wasted',
}
POSE_ALIASES = {
    'standing': 'stand', 'idle': 'stand', 'normal': 'stand',
    'pointing': 'point', 'showing': 'point',
    'sitting': 'sit', 'seated': 'sit', 'inbed': 'sitbed', 'bed': 'sitbed',
    'lying': 'lie', 'laying': 'lie', 'down': 'lie', 'asleep': 'lie',
    'slumped': 'slump', 'tired': 'slump', 'drooping': 'slump',
    'rubbing': 'rub', 'rubeyes': 'rub',
    'drinking': 'coffee', 'mug': 'coffee', 'cup': 'coffee',
    'panicking': 'panic', 'flailing': 'panic', 'armsup': 'panic',
    'pressing': 'armsout', 'doorway': 'armsout', 'pushout': 'armsout',
    'armsside': 'armsout', 'spread': 'armsout',
    'collapsed': 'collapse', 'fallen': 'collapse', 'floor': 'collapse',
    # the medieval poses
    'kneeling': 'kneel', 'knees': 'kneel', 'begging': 'kneel',
    'bowing': 'bow', 'bowed': 'bow', 'curtsy': 'bow', 'grovel': 'bow',
    'praying': 'pray', 'prayer': 'pray', 'hands': 'pray', 'pleading': 'pray',
    'raise': 'sword', 'swordup': 'sword', 'blade': 'sword', 'salute': 'sword',
    'chains': 'chained', 'shackled': 'chained', 'irons': 'chained',
    'bound': 'chained', 'arrested': 'chained', 'prisoner': 'chained',
    'carrying': 'carry', 'lifting': 'carry', 'hauling': 'carry',
    'load': 'carry', 'riding': 'ride', 'horse': 'ride', 'horseback': 'ride',
    'mounted': 'ride',
    # the gym
    'squatting': 'squat', 'squats': 'squat', 'legday': 'squat',
    'deadlifting': 'deadlift', 'lift': 'deadlift', 'lifting': 'deadlift',
    'pull': 'deadlift', 'pressing': 'press', 'overhead': 'press',
    'benching': 'press', 'lockout': 'press',
    'curling': 'curl', 'curls': 'curl', 'biceps': 'curl', 'dumbbells': 'curl',
    'flexing': 'flex', 'pose': 'flex', 'posing': 'flex', 'gains': 'flex',
    'planking': 'plank', 'core': 'plank', 'abs': 'plank',
    'pressup': 'pushup', 'pressups': 'pushup', 'pushups': 'pushup',
    'running': 'run', 'jog': 'run', 'jogging': 'run', 'sprint': 'run',
    'cardio': 'run',
    'stretching': 'stretch', 'warmup': 'stretch', 'cooldown': 'stretch',
    'mobility': 'stretch',
    # ---- the creator set.
    # `posing` and `pose` are deliberately NOT here. They have meant the
    # bodybuilder's flex since the gym pack shipped, and quietly changing what
    # a word means in scripts that already exist is the worst thing a
    # vocabulary can do. The camera version is `vogue`.
    'onphone': 'phone', 'checkphone': 'phone', 'readingphone': 'phone',
    'phoneup': 'phone', 'checking': 'phone',
    'text': 'texting', 'texted': 'texting', 'replying': 'texting',
    'typingphone': 'texting',
    'scrolling': 'scroll', 'swipe': 'scroll', 'swiping': 'scroll',
    'feed': 'scroll', 'doomscroll': 'scroll', 'browsing': 'scroll',
    'selfies': 'selfie', 'frontcamera': 'selfie', 'selfiestick': 'selfie',
    'filming': 'film', 'recording': 'film', 'vlog': 'film', 'vlogging': 'film',
    'videocall': 'film', 'facetime': 'film', 'shooting': 'film',
    'showscreen': 'showphone', 'phoneout': 'showphone',
    'lookatthis': 'showphone', 'screenout': 'showphone',
    'phoneshock': 'shockphone', 'readit': 'shockphone',
    'shockedphone': 'shockphone',
    'hidingface': 'hideface', 'covereyes': 'hideface', 'cantlook': 'hideface',
    'hands_over_face': 'hideface',
    'palm': 'facepalm', 'ugh': 'facepalm', 'facepalming': 'facepalm',
    'cringing': 'cringe', 'eek': 'cringe', 'recoil': 'cringe',
    'celebrating': 'celebrate', 'cheer': 'celebrate', 'yay': 'celebrate',
    'armsupwin': 'celebrate', 'winning': 'celebrate',
    'shrugging': 'shrug', 'dunno': 'shrug', 'whatever': 'shrug',
    'frozen': 'freeze', 'stiff': 'freeze', 'stockstill': 'freeze',
    'type': 'typing', 'editing': 'typing', 'edit': 'typing',
    'keyboard': 'typing', 'atlaptop': 'typing',
    'modelpose': 'vogue', 'camerapose': 'vogue', 'strike': 'vogue',
    'hipout': 'vogue', 'forcamera': 'vogue',
    'makingup': 'makeup', 'doingmakeup': 'makeup', 'lipstick': 'makeup',
    'doinghair': 'hair', 'fixhair': 'hair', 'hairup': 'hair',
    'listening': 'headphones', 'earphones': 'headphones',
    'cans': 'headphones', 'headset': 'headphones',
    'atmirror': 'mirror', 'checkingmirror': 'mirror', 'reflection': 'mirror',
    'peeking': 'peek', 'peer': 'peek', 'hiding': 'peek', 'spying': 'peek',
    'roundthecorner': 'peek',
    'rushing': 'rush', 'late': 'rush', 'hurry': 'rush', 'hurrying': 'rush',
    'legging': 'rush',
    'sneaking': 'sneak', 'tiptoe': 'sneak', 'creeping': 'sneak',
    'quietly': 'sneak',
    'searching': 'search', 'rummage': 'search', 'rummaging': 'search',
    'hunting': 'search', 'wheresmy': 'search',
    'dancing': 'dance', 'moves': 'dance', 'trend': 'dance', 'busting': 'dance',
    'dressing': 'dress', 'gettingdressed': 'dress', 'pullingon': 'dress',
    'gettingready': 'dress',
    # ---- the fit check. Front, side, back, shoes, watch: a male fashion
    # creator's whole output is those five shots in some order.
    'front': 'fitfront', 'fitcheck': 'fitfront', 'standing_tall': 'fitfront',
    'confident': 'fitfront',
    'fitside': 'turntoside', 'sidepose': 'turntoside', 'side': 'turntoside',
    'profile': 'turntoside', 'turn': 'turntoside',
    'fitback': 'backpose', 'behind': 'backpose', 'fromback': 'backpose',
    'overshoulder': 'shoulderpose', 'lookback': 'shoulderpose',
    'shoeshow': 'shoeflex', 'checkshoes': 'shoeflex', 'shoes': 'shoeflex',
    'kicks': 'shoeflex',
    'showwatch': 'watchshow', 'adjustwatch': 'watchshow',
    'putwatchon': 'watchshow', 'wristup': 'watchshow',
    'time': 'checkwatch', 'whattime': 'checkwatch', 'late_check': 'checkwatch',
    'pockets': 'handsinpockets', 'bothpockets': 'handsinpockets',
    'onepocket': 'onehandpocket', 'handinpocket': 'onehandpocket',
    'folded': 'armscrossed', 'armsfolded': 'armscrossed',
    'crossed': 'armscrossed',
    'adjustshirt': 'adjust', 'adjustjacket': 'adjust', 'fixcollar': 'adjust',
    'fixhoodie': 'adjust', 'straightenoutfit': 'adjust', 'collar': 'adjust',
    'rollupsleeves': 'adjustcuffs', 'sleeves': 'adjustcuffs',
    'cuffs': 'adjustcuffs',
    'beardrub': 'chinrub', 'stroke': 'chinrub', 'thinking_pose': 'chinrub',
    'dap': 'fistbump', 'handshake': 'fistbump', 'bump': 'fistbump',
    'hug': 'brohug', 'embrace': 'brohug',
    'biceps_pose': 'doublebicep', 'bothbiceps': 'doublebicep',
    'lats': 'chestpose', 'wide': 'chestpose', 'physique': 'chestpose',
    'sunglassesoff': 'sunglasseson', 'shadeson': 'sunglasseson',
    'checkfit': 'lookdownatfit', 'lookdown': 'lookdownatfit',
    'lean': 'leanwall', 'leaning': 'leanwall', 'wall': 'leanwall',
    'elbowsonknees': 'sitforward', 'leanin': 'sitforward',
    'relaxed': 'manspread', 'sitback': 'manspread', 'sprawl': 'manspread',
    # ---- gaming, tech and cars
    'playing': 'gaming', 'gamer': 'gaming', 'console': 'gaming',
    'throwcontroller': 'rage', 'raging': 'rage', 'tilt': 'rage',
    'clutch': 'victory', 'won': 'victory', 'ranked': 'victory',
    'headphoneson': 'headseton',
    'unboxing': 'unbox', 'peel': 'unbox', 'unboxshoes': 'unbox',
    'driving': 'drive', 'steeringwheel': 'drive', 'wheel': 'drive',
    'ignition': 'startcar', 'unlockcar': 'startcar', 'shiftgear': 'startcar',
    'oncar': 'leanoncar', 'againstcar': 'leanoncar',
    'double': 'doubletake', 'snapback': 'doubletake',
    'rolleyes': 'eyeroll',
    'gasp': 'jawdrop', 'stunned': 'jawdrop',
    'politelaugh': 'fakelaugh', 'forcedlaugh': 'fakelaugh',
}


def expr_of(word):
    w = word.lower().strip()
    return w if w in EXPRS else EXPR_ALIASES.get(w)


def pose_of(word):
    w = word.lower().strip()
    return w if w in POSES else POSE_ALIASES.get(w)


def did_you_mean(word, options):
    """'don't know X' is not help. 'did you mean Y' is."""
    near = difflib.get_close_matches(str(word).lower(), list(options), 1, 0.6)
    return f" Did you mean {near[0]!r}?" if near else ""

# ---------------------------------------------------------------- CAST dials
# A person is a set of dials, not a drawing. These are the words that turn
# them; the drawing that results lives in style_sketch/horizontal.LOOK.
# Hair colour names map onto the renderer's HAIRS palette.
HAIRCOLS = {'brown': 0, 'black': 1, 'blond': 2, 'blonde': 2, 'fair': 2,
            'grey': 3, 'gray': 3, 'white': 3, 'ginger': 4, 'red': 4, 'auburn': 4}
BODIES = {'stick': 'stick', 'normal': 'stick', 'thin': 'stick',
          'skirt': 'skirt', 'dress': 'skirt',
          'heavy': 'round', 'round': 'round', 'big': 'round', 'wide': 'round',
          'child': 'child', 'kid': 'child'}
HAIRSTYLES = {'short': 'short', 'long': 'long', 'bob': 'bob', 'bun': 'bun',
              'ponytail': 'ponytail', 'tail': 'ponytail',
              'curly': 'curly', 'afro': 'curly', 'bald': 'bald'}
HEADS = {'oval': 'oval', 'round': 'round', 'square': 'square', 'long': 'long'}
# skin tones, lightest first. These words avoid the hair colours on purpose -
# bare 'brown' and 'white' already mean hair, so the skin words are their own
SKINS = {'pale': 0, 'olive': 1, 'tan': 2, 'bronze': 3, 'dark': 4,
         'light': 0, 'medium': 2, 'brown': 3, 'black': 4}
SKIN_WORDS = {'pale': 0, 'olive': 1, 'tan': 2, 'bronze': 3, 'dark': 4}
# shirt colours, in the order the renderer holds them. None of these words is
# also a hair colour, so all of them can be written bare.
SHIRTS = {'rose': 0, 'sage': 1, 'mustard': 2, 'blue': 3, 'lilac': 4,
          'teal': 5, 'steel': 6, 'violet': 7, 'forest': 8, 'brick': 9}
HEIGHTS = {'tall': 1.12, 'small': 0.86, 'short': 0.86, 'normal': 1.0}
# bare words that set height; 'short' is deliberately not one of them, because
# nine times out of ten somebody typing it means short hair
HEIGHT_WORDS = {'tall': 1.12, 'small': 0.86}
# ---------------------------------------------------------------- costumes
# A costume is one word in CAST and it changes everything a character wears
# and the shape of their silhouette. The renderer holds the drawings; this is
# only the vocabulary, and it is built from the renderer's own list so the two
# cannot drift apart.
# The renderer holds the drawings (horizontal.GARB); this is the vocabulary.
# It is written out rather than imported because screenplay.py deliberately
# does not import the renderer - that would drag the whole TTS stack in behind
# it just to parse a script. The two lists are checked against each other by
# the vocabulary dump, which is the thing that would notice them drifting.
GARB_NAMES = ['lifter', 'gymbro', 'runner', 'coach', 'boxer', 'yoga',
              'newbie',
              'knight', 'soldier', 'king', 'queen', 'monk', 'nun', 'bishop',
              'peasant', 'jester', 'archer', 'plague', 'blacksmith',
              'merchant', 'outlaw', 'squire', 'judge', 'executioner',
              'witch', 'hag',
              # the wardrobe. Nine shapes, forty outfits - see GARB in the
              # renderer for why several of these share a silhouette.
              'varsity', 'bomber', 'biker', 'leatherjacket', 'technical',
              'denimjacket', 'shearling', 'stagejacket', 'fringe', 'racing',
              'quilted',
              'relaxedsuit', 'velvetsuit', 'creamsuit', 'emeraldsuit',
              'goldbuttons', 'pinstripe', 'ascot', 'tailcoat', 'cubansuit',
              'trench', 'overcoat', 'capecoat', 'longcardigan',
              'cricketknit', 'graphicknit', 'rugby',
              'puffer', 'anorak',
              'campshirt', 'satinshirt', 'crochet',
              'waistcoat', 'utilityvest',
              'wrapjacket', 'kiltlayer', 'sailorsuit',
              'hoodieblue', 'tracksuit',
              # the ice age: what people wore before there was cloth
              'hides', 'furs', 'loincloth', 'gatherer', 'shaman']
GARB = {n: n for n in GARB_NAMES}
GARB.update({
    'armour': 'knight', 'armor': 'knight', 'plate': 'knight',
    'guard': 'soldier', 'manatarms': 'soldier', 'mail': 'soldier',
    'chainmail': 'soldier', 'watchman': 'soldier',
    'lord': 'king', 'emperor': 'king', 'prince': 'king',
    'lady': 'queen', 'princess': 'queen', 'noblewoman': 'queen',
    'friar': 'monk', 'brother': 'monk', 'abbot': 'monk',
    'sister': 'nun', 'nunnery': 'nun',
    'priest': 'bishop', 'cardinal': 'bishop', 'pope': 'bishop',
    'villager': 'peasant', 'serf': 'peasant', 'farmer': 'peasant',
    'commoner': 'peasant', 'poor': 'peasant',
    'fool': 'jester', 'clown': 'jester',
    'hunter': 'archer', 'bowman': 'archer', 'ranger': 'archer',
    'plaguedoctor': 'plague', 'beak': 'plague', 'doctor': 'plague',
    'smith': 'blacksmith', 'apron': 'blacksmith',
    'trader': 'merchant', 'seller': 'merchant', 'burgher': 'merchant',
    'bandit': 'outlaw', 'thief': 'outlaw', 'beggar': 'outlaw',
    'rags': 'outlaw',
    'page': 'squire', 'apprentice': 'squire',
    'magistrate': 'judge', 'inquisitor': 'judge', 'jury': 'judge',
    'hangman': 'executioner', 'headsman': 'executioner',
    'accused': 'witch', 'cunning': 'witch', 'herbwoman': 'witch',
    'midwife': 'witch', 'widow': 'witch',
    'sorceress': 'hag', 'crone': 'hag', 'pointyhat': 'hag',
    'storybook': 'hag',
    # the wardrobe. Bare words go LAST everywhere in this file so that no
    # existing CAST line changes meaning; the same rule applies here.
    'letterman': 'varsity', 'college': 'varsity',
    'flight': 'bomber', 'ma1': 'bomber',
    'motorcycle': 'biker', 'moto': 'biker',
    'leather': 'leatherjacket', 'aviator': 'leatherjacket',
    'techwear': 'technical', 'gorpcore': 'technical',
    'denim': 'denimjacket', 'jean': 'denimjacket',
    'sheepskin': 'shearling', 'flightjacket': 'shearling',
    'metallic': 'stagejacket', 'silver': 'stagejacket',
    'western': 'fringe', 'cowboy': 'fringe',
    'motorsport': 'racing', 'pitcrew': 'racing',
    'liner': 'quilted',
    'suit': 'relaxedsuit', 'business': 'relaxedsuit',
    'velvet': 'velvetsuit', 'dinnerjacket': 'velvetsuit',
    'cream': 'creamsuit', 'linen': 'creamsuit',
    'emerald': 'emeraldsuit', 'tuxedo': 'emeraldsuit',
    'blazer': 'goldbuttons', 'navyblazer': 'goldbuttons',
    'chalkstripe': 'pinstripe', 'gangster': 'pinstripe',
    'cravat': 'ascot', 'edwardian': 'ascot',
    'whitetie': 'tailcoat', 'tails': 'tailcoat',
    'guayabera': 'cubansuit', 'havana': 'cubansuit',
    'trenchcoat': 'trench', 'detective': 'trench',
    'longcoat': 'overcoat', 'topcoat': 'overcoat',
    'cape': 'capecoat', 'cloak': 'capecoat',
    'cardigan': 'longcardigan', 'duster': 'longcardigan',
    'cableknit': 'cricketknit', 'tennis': 'cricketknit',
    'colourblock': 'graphicknit', 'colorblock': 'graphicknit',
    'rugbyshirt': 'rugby', 'stripedpolo': 'rugby',
    'downjacket': 'puffer', 'winter': 'puffer',
    'windbreaker': 'anorak', 'cagoule': 'anorak',
    'hawaiian': 'campshirt', 'holiday': 'campshirt',
    'satin': 'satinshirt', 'disco': 'satinshirt',
    'knitshirt': 'crochet', 'openweave': 'crochet',
    'vestcoat': 'waistcoat', 'gilet': 'waistcoat',
    'tacticalvest': 'utilityvest', 'fishing': 'utilityvest',
    'kimono': 'wrapjacket', 'noragi': 'wrapjacket',
    'kilt': 'kiltlayer',
    'sailor': 'sailorsuit', 'navy': 'sailorsuit',
    'bluehoodie': 'hoodieblue',
    'trackies': 'tracksuit', 'shellsuit': 'tracksuit',
    # the gym
    'vest': 'lifter', 'powerlifter': 'lifter', 'strongman': 'lifter',
    'belt': 'lifter',
    'bro': 'gymbro', 'gymrat': 'gymbro', 'tanktop': 'gymbro',
    'jogger': 'runner', 'sprinter': 'runner', 'marathon': 'runner',
    'trainer': 'coach', 'pt': 'coach',
    'fighter': 'boxer', 'boxing': 'boxer', 'mma': 'boxer',
    'pilates': 'yoga', 'leggings': 'yoga', 'studio': 'yoga',
    'beginner': 'newbie', 'hoodie': 'newbie', 'dayone': 'newbie',
    'firstday': 'newbie',
    # the ice age
    'hide': 'hides', 'skins': 'hides', 'caveman': 'hides', 'prehistoric': 'hides',
    'huntergatherer': 'hides', 'hunter_gatherer': 'hides', 'stoneage': 'hides',
    'fur': 'furs', 'furcloak': 'furs', 'neanderthal': 'furs', 'iceage': 'furs',
    'mammoth': 'furs',
    'wrap': 'loincloth', 'bare': 'loincloth',
    'forager': 'gatherer', 'gatherers': 'gatherer', 'hidedress': 'gatherer',
    'medicine': 'shaman', 'elder': 'shaman', 'healer': 'shaman', 'antlers': 'shaman',
})

# ------------------------------------------------------------------- build
# How much muscle is on somebody, which is a different question from how big
# they are: `heavy` is fat and this is muscle, and a channel about training
# needs the same person at both ends of it. The renderer holds the drawing
# (horizontal.BUILD); this is only the vocabulary.
BUILDS = {'skinny': 'skinny', 'scrawny': 'skinny', 'lanky': 'skinny',
          'bones': 'skinny', 'twig': 'skinny',
          'slim': 'slim', 'lean': 'slim', 'trim': 'slim',
          'normal': 'normal', 'average': 'normal', 'untrained': 'normal',
          'fit': 'fit', 'toned': 'fit', 'athletic': 'fit', 'trained': 'fit',
          'buff': 'buff', 'muscular': 'buff', 'jacked': 'buff',
          'ripped': 'buff', 'swole': 'buff', 'shredded': 'buff',
          'huge': 'huge', 'bodybuilder': 'huge', 'massive': 'huge',
          'hench': 'huge', 'monster': 'huge', 'beefy': 'huge'}
BUILD_NAMES = ['skinny', 'slim', 'normal', 'fit', 'buff', 'huge']
# The bare words that are SAFE to write on their own. 'normal' is deliberately
# not one of them: it already means a stick body, and quietly changing what a
# word means in old scripts is the worst thing a vocabulary can do. Write
# build:normal for that.
BUILD_WORDS = {k: v for k, v in BUILDS.items()
               if k not in ('normal', 'average', 'trim')}

# ------------------------------------------------------------ held objects
# A phone is not a pose. It is a THING, and the same thing has to survive
# standing, sitting, running for a bus and lying on the floor - so it is a dial
# like a costume, and every pose publishes where its carrying hand ended up.
# That is the difference between thirteen objects and two hundred and sixty
# near-identical poses. The renderer holds the drawings (horizontal.HELD); this
# is only the vocabulary.
HOLDS = {'controller': 'controller', 'gamepad': 'controller',
         'joypad': 'controller',
         'headset': 'headset', 'gamingheadset': 'headset',
         'keyfob': 'keyfob', 'fob': 'keyfob', 'carkey': 'keyfob',
         'carkeys': 'keyfob',
         'shoebox': 'shoebox', 'box': 'shoebox', 'package': 'shoebox',
         'shoe': 'shoe', 'sneakerheld': 'shoe',
         'tablet': 'tablet', 'ipad': 'tablet',
         'phone': 'phone', 'mobile': 'phone', 'cell': 'phone',
         'cup': 'cup', 'coffee': 'cup', 'mug': 'cup', 'tea': 'cup',
         'keys': 'keys', 'key': 'keys', 'carkeys': 'keys',
         'bag': 'bag', 'handbag': 'bag', 'rucksack': 'bag', 'backpack': 'bag',
         'camera': 'camera', 'dslr': 'camera', 'cam': 'camera',
         'mic': 'mic', 'microphone': 'mic', 'micro': 'mic',
         'laptop': 'laptop', 'macbook': 'laptop', 'notebook': 'laptop',
         'clothes': 'clothes', 'washing': 'clothes', 'laundry': 'clothes',
         'brush': 'brush', 'makeupbrush': 'brush', 'mascara': 'brush',
         'bottle': 'bottle', 'water': 'bottle', 'drink': 'bottle',
         'snack': 'snack', 'food': 'snack', 'crisps': 'snack',
         'remote': 'remote', 'controller': 'remote', 'clicker': 'remote',
         'spear': 'spear', 'lance': 'spear', 'javelin': 'spear',
         'flake': 'flake', 'stone': 'flake', 'blade': 'flake',
         'scraper': 'flake'}
HOLD_NAMES = ['phone', 'cup', 'keys', 'bag', 'camera', 'mic', 'laptop',
              'clothes', 'brush', 'bottle', 'snack', 'remote',
              'controller', 'headset', 'keyfob', 'shoebox', 'shoe', 'tablet',
              'spear', 'flake']
HOLD_BLURB = {
    'phone': "the one the whole pack turns on. Screen towards them, back to us",
    'cup': "coffee, tea, the thing somebody is holding while they talk",
    'keys': "a ring with keys on it - the object of every rushing-out joke",
    'bag': "a bag with a strap. Leaving, arriving, carrying too much",
    'camera': "a proper camera, for a shot about making something",
    'mic': "a handheld microphone",
    'laptop': "carried open, screen out",
    'clothes': "an armful of them, not folded. The getting-ready shot",
    'brush': "something small held up to the face",
    'bottle': "water. The gym and the desk both run on it",
    'snack': "food in one hand",
    'remote': "the television, or whatever they are pointing it at",
    'controller': "a gamepad. Two grips and a body - the grips are the read",
    'headset': "over the ears, with a band. Drawn over the head, not beside it",
    'keyfob': "a car key. Two buttons and a ring",
    'shoebox': "a box with the lid coming off. The unboxing shot",
    'shoe': "one shoe, held up and turned. Bigger than the one on a foot",
    'tablet': "a big lit screen, held in two hands",
    'spear': "a wooden shaft with a knapped point lashed on, carried upright",
    'flake': "one struck stone flake, held between finger and thumb",
}

# ------------------------------------------------------------------- gaze
# Where the eyes go. Half of what makes a shot read as a person rather than an
# illustration is that they are looking at something in particular, and it
# costs one word.
GAZES = {'camera': 'camera', 'lens': 'camera', 'us': 'camera',
         'viewer': 'camera', 'atus': 'camera',
         'phone': 'phone', 'screen': 'phone', 'atphone': 'phone',
         'down': 'down', 'floor': 'down', 'ground': 'down', 'feet': 'down',
         'up': 'up', 'ceiling': 'up', 'sky': 'up',
         'left': 'left', 'right': 'right',
         'away': 'away', 'off': 'away', 'elsewhere': 'away',
         'anywhereelse': 'away'}
GAZE_NAMES = ['camera', 'phone', 'down', 'up', 'left', 'right', 'away']

# ------------------------------------------------------------- worn things
# A fit check is the outfit, then the watch, then the shoes - in that order.
# The engine had a boolean for `hat` and a boolean for `glasses` and nothing
# else, which is enough for a character and nowhere near enough for somebody
# whose videos are ABOUT what he is wearing.
#
# `hat` and `glasses` are named now and still accept the old bare words. That
# matters more than it looks: every script written before this line says
# `CAST: bob | hat`, and `cap` has meant that same hat since the first one.
# So bare `cap` still draws what it always drew, and the new baseball cap is
# `hat:cap` - a word already spent is a word you cannot have back.
SHOES = {'low': 'low', 'sneaker': 'low', 'sneakers': 'low', 'trainer': 'low',
         'trainers': 'low', 'plimsoll': 'low',
         'chunky': 'chunky', 'dad': 'chunky', 'bulky': 'chunky',
         'high': 'high', 'hightop': 'high', 'hitop': 'high', 'basketball': 'high',
         'runner': 'runner', 'runners': 'runner', 'running': 'runner',
         'boot': 'boot', 'boots': 'boot', 'chelsea': 'boot',
         'loafer': 'loafer', 'loafers': 'loafer', 'smart': 'loafer',
         'dress': 'loafer',
         'slide': 'slide', 'slides': 'slide', 'sliders': 'slide',
         'sandal': 'slide', 'flipflop': 'slide'}
SHOE_NAMES = ['low', 'chunky', 'high', 'runner', 'boot', 'loafer', 'slide']
SHOE_BLURB = {
    'low': "a plain low trainer. The one that goes with everything",
    'chunky': "a thick slab of sole. The loudest shoe in the set",
    'high': "over the ankle, laced. A high top",
    'runner': "long, light, a visible sole. Built to be moved in",
    'boot': "up the leg and laced. Winter, and every outfit that is trying",
    'loafer': "flat, sleek, no laces. The one that says dinner",
    'slide': "one strap and an open back. Nobody is going far in these",
}
WRISTS = {'watch': 'watch', 'wristwatch': 'watch', 'analog': 'watch',
          'smartwatch': 'smartwatch', 'smart': 'smartwatch',
          'fitness': 'smartwatch', 'tracker': 'smartwatch',
          'bracelet': 'bracelet', 'beads': 'bracelet', 'bangle': 'bracelet',
          'band': 'band', 'wristband': 'band', 'sweatband': 'band'}
WRIST_NAMES = ['watch', 'smartwatch', 'bracelet', 'band']
WRIST_BLURB = {
    'watch': "a real watch face. The one accessory a fit check always shows",
    'smartwatch': "a square lit screen on the wrist",
    'bracelet': "gold, no face. Jewellery rather than a clock",
    'band': "a plain fabric band - the gym one",
}
NECKS = {'chain': 'chain', 'necklace': 'chain', 'gold': 'chain',
         'silver': 'chain',
         'pendant': 'pendant', 'medallion': 'pendant', 'locket': 'pendant',
         'cord': 'cord', 'string': 'cord', 'leather': 'cord'}
NECK_NAMES = ['chain', 'pendant', 'cord']
NECK_BLURB = {
    'chain': "a plain chain, sitting under the collar",
    'pendant': "a chain with something hanging off it",
    'cord': "a dark cord rather than metal",
}
HATS = {'cap': 'cap', 'baseball': 'cap', 'snapback': 'cap', 'peak': 'cap',
        'beanie': 'beanie', 'knit': 'beanie', 'woolly': 'beanie',
        'hat': True, 'brim': True, 'trilby': True}
HAT_NAMES = ['cap', 'beanie', 'hat']
GLASSES = {'shades': 'shades', 'sunglasses': 'shades', 'sunnies': 'shades',
           'dark': 'shades',
           'glasses': True, 'specs': True, 'spectacles': True, 'clear': True}
GLASS_NAMES = ['shades', 'glasses']
# the bare words that are SAFE to write on their own - every one of them is a
# word this format has never used for anything else
WORN_WORDS = {}
for _t, _v in SHOES.items():
    if _t not in ('smart', 'dress', 'basketball', 'high', 'low', 'running'):
        WORN_WORDS[_t] = ('shoes', _v)
for _t, _v in WRISTS.items():
    if _t not in ('smart', 'band', 'analog', 'fitness'):
        WORN_WORDS[_t] = ('wrist', _v)
for _t, _v in NECKS.items():
    if _t not in ('gold', 'silver', 'leather', 'string'):
        WORN_WORDS[_t] = ('neck', _v)
WORN_WORDS['beanie'] = ('hat', 'beanie')
WORN_WORDS['snapback'] = ('hat', 'cap')
WORN_WORDS['shades'] = ('glasses', 'shades')
WORN_WORDS['sunglasses'] = ('glasses', 'shades')
WORN_WORDS['sunnies'] = ('glasses', 'shades')

CAST_FLAGS = {'beard': 'beard', 'bearded': 'beard',
              'moustache': 'moustache', 'mustache': 'moustache',
              'hat': 'hat', 'cap': 'hat',
              'glasses': 'glasses', 'specs': 'glasses'}
# key:value form, for the cases a bare word would be ambiguous
CAST_KEYS = {'body': BODIES, 'hair': HAIRSTYLES, 'head': HEADS, 'skin': SKINS,
             'shirt': SHIRTS, 'top': SHIRTS,
             'haircol': HAIRCOLS, 'colour': HAIRCOLS, 'color': HAIRCOLS,
             'height': HEIGHTS,
             'garb': GARB, 'wear': GARB, 'costume': GARB,
             'build': BUILDS, 'muscle': BUILDS, 'shape': BUILDS,
             'hold': HOLDS, 'holding': HOLDS, 'carry': HOLDS,
             'gaze': GAZES, 'looking': GAZES, 'eyes': GAZES,
             'shoes': SHOES, 'shoe': SHOES, 'feet': SHOES,
             'wrist': WRISTS, 'watch': WRISTS,
             'neck': NECKS, 'chain': NECKS,
             'hat': HATS, 'cap': HATS,
             'glasses': GLASSES, 'eyewear': GLASSES}


def cast_look(name):
    """The default look for a character nobody has described."""
    return dict(body='stick', height=1.0, head='oval', hair='short',
                haircol=hair_index(name), skin=None, shirt=None, beard=False,
                moustache=False, hat=False, glasses=False, garb=None,
                build='normal', held=None, gaze=None,
                shoes=None, wrist=None, neck=None)


# the words the picker offers: one per dial position, no aliases
# tall/small are deliberately NOT offered here. Sitting them in the body row
# next to stick/skirt/heavy/child reads as 'pick one of six bodies', when they
# are a different dial entirely - the words still work in a script, they just
# do not pretend to be body types in the picker.
CAST_PICK = {"body": ["stick", "skirt", "heavy", "child"],
             "hair": ["short", "long", "bob", "bun", "ponytail", "curly", "bald"],
             "extras": ["glasses", "beard", "moustache", "hat"],
             "skin": ["pale", "olive", "tan", "bronze", "dark"],
             "shirt": ["rose", "sage", "mustard", "blue", "lilac",
                       "teal", "steel", "violet", "forest", "brick"],
             "haircol": ["brown", "black", "blond", "grey", "ginger"],
             "garb": list(GARB_NAMES),
             "build": list(BUILD_NAMES),
             "held": list(HOLD_NAMES),
             "gaze": list(GAZE_NAMES),
             "shoes": list(SHOE_NAMES),
             "wrist": list(WRIST_NAMES),
             "neck": list(NECK_NAMES)}


def cast_apply(look, tokens, where=""):
    """Fold CAST words into a look. Shared by the parser and the editor's
    picker, so a word can never mean one thing in the script and another in
    the pictures - there is only one table and one set of rules."""
    look = dict(look)
    for tok in tokens:
        t = str(tok).strip().lower()
        if not t:
            continue
        if ':' in t:                              # explicit key:value
            k, _, v = t.partition(':')
            k, v = k.strip(), v.strip()
            if k not in CAST_KEYS:
                raise ScriptError(
                    f"{where}don't know the setting {k!r}. "
                    f"Settings: {', '.join(sorted(CAST_KEYS))}")
            table = CAST_KEYS[k]
            key_out = {'colour': 'haircol', 'color': 'haircol',
                       'top': 'shirt',
                       # the word somebody types and the dial it turns are
                       # not the same thing, and there are three ways to ask
                       # for each of these two
                       'hold': 'held', 'holding': 'held', 'carry': 'held',
                       'looking': 'gaze', 'eyes': 'gaze',
                       'shoe': 'shoes', 'feet': 'shoes',
                       'watch': 'wrist', 'chain': 'neck',
                       'cap': 'hat', 'eyewear': 'glasses'}.get(k, k)
            if v in table:
                look[key_out] = table[v]
            elif k == 'height':
                # clamping a silly number would quietly draw something the
                # script did not ask for
                try:
                    hv = float(v)
                except ValueError:
                    hv = None
                if hv is None or not 0.7 <= hv <= 1.25:
                    raise ScriptError(
                        f"{where}height takes {', '.join(sorted(HEIGHTS))} "
                        f"or a number from 0.7 to 1.25, not {v!r}")
                look['height'] = hv
            else:
                raise ScriptError(
                    f"{where}{k} takes {', '.join(sorted(set(table)))}, "
                    f"not {v!r}")
            continue
        # bare words, most-likely meaning first
        if t in CAST_FLAGS:
            look[CAST_FLAGS[t]] = True
        elif t in GARB:
            # before the colour tables on purpose: 'plague' and 'judge' are
            # not colours, and a costume is a much bigger statement than a
            # shirt, so if a word could be either it means the costume
            look['garb'] = GARB[t]
        elif t in HAIRCOLS:
            look['haircol'] = HAIRCOLS[t]
        elif t in HAIRSTYLES:
            look['hair'] = HAIRSTYLES[t]
        elif t in BODIES:
            look['body'] = BODIES[t]
        elif t in BUILD_WORDS:
            # after BODIES on purpose - 'thin' and 'normal' already mean a
            # stick body and have meant it since the first script
            look['build'] = BUILD_WORDS[t]
        elif t in HEIGHT_WORDS:
            look['height'] = HEIGHT_WORDS[t]
        elif t in SKIN_WORDS:
            look['skin'] = SKIN_WORDS[t]
        elif t in SHIRTS:
            look['shirt'] = SHIRTS[t]
        elif t in WORN_WORDS:
            # last of all on purpose. Every word here is one this format has
            # never used before, and putting them after the colour tables
            # means no existing CAST line can change meaning.
            _k, _v = WORN_WORDS[t]
            look[_k] = _v
        else:
            w = cast_words()
            allw = (list(BODIES) + list(HAIRSTYLES) + list(HAIRCOLS)
                    + list(SKIN_WORDS) + list(SHIRTS) + list(CAST_FLAGS)
                    + list(HEIGHT_WORDS) + list(GARB) + list(BUILD_WORDS)
                    + list(WORN_WORDS))
            raise ScriptError(
                f"{where}don't recognise {tok!r} in CAST."
                f"{did_you_mean(tok, allw)}\n"
                f"  body:    {', '.join(w['body'])}\n"
                f"  hair:    {', '.join(w['hair'])}\n"
                f"  colour:  {', '.join(w['haircol'])}\n"
                f"  height:  {', '.join(w['height'])}\n"
                f"  skin:    {', '.join(w['skin'])}\n"
                f"  shirt:   {', '.join(w['shirt'])}\n"
                f"  extras:  {', '.join(w['extras'])}\n"
                f"  costume: {', '.join(w['garb'])}\n"
                f"  build:   {', '.join(w['build'])}\n"
                f"  also head:oval|round|square|long, height:0.9, body:round")
    return look


def look_from_words(words, name="sam"):
    """A full look from a list of CAST words, for previews. Bad words are
    ignored here rather than raised - a picture is not a script."""
    look = cast_look(name)
    for w in words:
        try:
            look = cast_apply(look, [w])
        except ScriptError:
            pass
    return look


def cast_words():
    """Every word CAST accepts, grouped, for the docs and the error message."""
    return {"body": sorted(set(BODIES)), "hair": sorted(set(HAIRSTYLES)),
            "haircol": sorted(set(HAIRCOLS)), "head": sorted(set(HEADS)),
            "height": sorted(HEIGHT_WORDS), "skin": list(SKIN_WORDS),
            "shirt": list(SHIRTS),
            "extras": sorted(set(CAST_FLAGS)),
            "garb": list(GARB_NAMES),
            "build": list(BUILD_NAMES)}
MAX_ON_STAGE = 8
# How many extra people a place can hold behind the cast. They are scenery -
# no lines, no moods, drawn once into the background - so the ceiling is about
# what you can still read as separate people rather than about speed.
MAX_CROWD = 60
# The four the picker offers. Any number up to MAX_CROWD works; these are the
# ones worth having a button for.
CROWD_SIZES = [(0, "empty - just the cast"),
               (8, "a handful. A waiting room, a small class"),
               (20, "a proper group. A ward, a meeting, a bus queue"),
               (40, "busy. A street, a supermarket, a crowd you are lost in")]

# words in a line that nudge the character's expression when none was given
MOOD_HINTS = [
    (('exhaust', 'wrecked', 'burnt out', 'collapse'), 'exhausted'),
    (('tired', 'sleep', 'yawn', 'drowsy', 'groggy'), 'tired'),
    (('panic', 'scared', 'terrified', 'freak'), 'panic'),
    (('confus', 'what?', 'huh', "don't understand"), 'dazed'),
    (('great', 'happy', 'love', 'awesome', 'perfect'), 'happy'),
    (('wrong', 'bad', 'sorry', 'sad', 'awful'), 'sad'),
    (('wait', 'no!', 'stop', 'seriously'), 'shock'),
]

TINTS = [(52, 60, 104), (74, 54, 92), (44, 70, 82), (86, 54, 54), (48, 70, 60)]


def hair_index(name, n=5):
    """A default hair colour for a name. crc32 rather than hash() because
    Python randomises string hashing per process - with hash(), the same
    character would come out with different hair on every run."""
    return zlib.crc32(str(name).lower().encode('utf-8')) % n


class ScriptError(Exception):
    pass


class _Cont:
    """Stands in for a dialogue match on a line that had no speaker name."""

    def __init__(self, who, said):
        self._g = (None, who, None, None, said)

    def group(self, i):
        return self._g[i]


# Canonical scene names, in the order a picker should show them. SCENES also
# holds aliases; these are the ones worth putting in front of someone.
# Grouped the way somebody looks for a place, not alphabetically: you know
# whether you want a room in a house or somewhere off the planet long before
# you know the word for it.
SCENE_GROUPS = [
    ("In a house", ["living", "kitchen", "bathroom", "bed", "desk",
                    "hallway", "attic", "basement", "garage"]),
    ("Places you go", ["supermarket", "shop", "restaurant", "classroom",
                       "office", "hospital", "hotel", "cinema", "airport",
                       "library", "gym", "elevator"]),
    ("Getting about", ["street", "suburb", "bus", "train", "subway",
                       "corridor", "school", "warehouse", "parking",
                       "highway"]),
    ("Outside", ["field", "forest", "park", "playground", "beach", "desert",
                 "snow", "farm", "mountain", "riverbank", "campsite",
                 "rooftop", "construction", "garage_forecourt"]),
    ("What if", ["bunker", "shelter", "lab", "controlroom", "powerstation",
                 "server", "mine", "cave", "underwater"]),
    ("Off the planet", ["space", "station", "moon", "mars", "sky",
                        "venus", "mercury", "marsbare"]),
    ("The gym", ["gym", "weightroom", "cardio", "studio", "changingroom",
                 "homegym", "boxgym", "track", "calisthenics"]),
    ("Making content", ["creatorstudio", "vanity", "closet", "carinterior",
                        "gamingroom", "driveway",
                        "bed", "living", "street", "elevator"]),
    ("The middle ages", ["greathall", "throneroom", "tavern", "cottage",
                         "castle", "siege", "dungeon", "forge", "village",
                         "marketsquare", "square", "monastery", "courtroom",
                         "warcamp", "duckingpond"]),
]
SCENE_SWATCHES = [n for _, names in SCENE_GROUPS for n in names]
# The same rooms in a different state. Shown after the locations in the picker,
# because what someone wants is nearly always "that room, but wrong" - and it
# is far easier to point at a flooded living room than to know the word for it.
VARIANT_SWATCHES = ["living flood", "living ruin", "living messy",
                    "desk emergency", "bed candle", "field frozen",
                    "forest smoke"]
# A diagram is a picture that CHANGES over the length of the line it sits on.
# That is the whole distinction between one of these and a [pop] icon: an icon
# of a muscle explains nothing, a muscle that visibly tears and comes back
# thicker is the point being made. Anything that just needs to appear belongs
# in the object list instead.
DIAGRAMS = ["brain", "clockface", "meter",
            "muscle", "heartbeat", "body", "lungs", "gut", "bone",
            "blindspot",
            # the middle ages. Every one of these BUILDS while the line is
            # spoken over it - a pyramid that stacks a tier at a time, a
            # plague that sails from port to port - which is the whole reason
            # they are diagrams and not [pop] icons.
            "feudal", "plague", "castle", "siegeplan", "traderoute",
            "yearwheel", "ordeal",
            # the gym. Every one of these is making an ARGUMENT rather than
            # showing a fact, which is why they are worth a whole shot.
            "strength", "calories", "protein", "zones", "recovery", "sets",
            # the nose
            "nasalcycle", "turbinate", "nosetest",
            # the ice age. Every one of these is a SEQUENCE the narration
            # describes - a core being shaped, a bone knitting - drawn so it
            # happens while the line is spoken, with the cast where the
            # picture needs them.
            "compare", "levallois", "healing", "valleys", "mixing", "bush", "range",
            # survival: the sequences a stone-age episode explains
            "riverfilter", "firemaking", "deadfall", "burn",
            # the frozen world: the mechanism (a fence of wind breaking), the
            # spread, the volcano, the globe, the number, the years, the jam
            "vortex", "stratwarm", "coldmap", "tambora", "hemisphere",
            "thermo", "timeline", "icejam", "toll",
            # the asteroid. The sizes against a person, the hole punched in
            # the sea and the water falling back, the column, the wave dying
            # with distance, the shallows lifting it, where people live, the
            # ports web, what went up, how many rocks are found, the nudge,
            # the verdict by size
            "sizes", "impact", "column", "decay", "shoal", "coastmap",
            "ports", "vapour", "neos", "dart", "verdict",
            # going under: the brain's rhythm slowing, the regions cut off
            # from each other, one in N, the count from ten, the drug level
            "brainwaves", "disconnect", "odds", "countdown", "drugcurve",
            "aspirate", "heatloss", "fog"]
DIAGRAM_BLURB = {
    'brain': "a brain, with the lights going out across it",
    'clockface': "a clock running fast",
    'meter': "a labelled bar that fills or drains between two numbers",
    'muscle': "a fibre bundle: intact, torn, then repaired thicker than before",
    'heartbeat': "a heart trace drawing itself, beats tightening as the rate climbs",
    'body': "a figure with one part lit up - the label IS the part",
    'lungs': "lungs filling and emptying, with the air going in and out",
    'gut': "mouth to stomach to intestine, with food travelling the whole way",
    'bone': "a cross-section whose inner lattice thins as the number falls",
    'blindspot': ("a cross and a dot for the blind-spot test - deliberately "
                  "the one picture here that never moves"),
    'feudal': ("the pyramid of society, stacking from the peasants up - who "
               "owed what to whom, and who it all stood on"),
    'plague': ("a coast and its ports, with the Black Death sailing from one "
               "to the next, year by year"),
    'castle': ("a castle cut open: moat, mound, keep, wall - the two things "
               "that made it work are the two you cannot see from outside"),
    'siegeplan': ("a siege from above - the ring closing, and nobody going "
                  "anywhere near the walls"),
    'traderoute': ("the road east, lighting up stop by stop - silk, spice, "
                   "silver, wool"),
    'yearwheel': ("the farming year as a dial: plough, sow, harvest, "
                  "slaughter, and round again"),
    'ordeal': ("the swimming test, with both verdicts on screen at once - "
               "float and she burns, sink and she drowns"),
    'strength': ("the strength curve drawing itself, steep at first and then "
                 "flat - newbie gains and the plateau in one picture"),
    'calories': ("in against out, as two columns, with the gap between them "
                 "named. Takes two numbers"),
    'protein': ("a day's protein built out of real food, block by block, up "
                "to the target"),
    'zones': ("the five heart-rate zones, with a needle climbing through "
              "them and what each one is actually for"),
    'recovery': ("the line that goes DOWN during the session and comes back "
                 "higher - the point nobody believes"),
    'sets': "three sets of ten, filling in one rep at a time",
    'nasalcycle': ("both nostrils side by side, one swollen shut, swapping "
                   "over as the line is spoken - plus the same swap six times "
                   "across a day"),
    'turbinate': ("a cross-section inside the face: the tissue filling with "
                  "blood and closing the gap. The answer to 'but why would it "
                  "do that'"),
    'nosetest': ("block one nostril and breathe - the second picture in this "
                 "engine that deliberately never moves, because the reveal "
                 "belongs to the viewer's own body and not to the video"),
    'compare': ("two of the cast side by side on one ground line, in their own "
                "costumes, with the differences measured as the line names "
                "them: shorter, wider, deeper chest, shorter limbs. Label = "
                "the two names, like [diagram compare] sam nea"),
    'levallois': ("a stone core being shaped blow by blow, flakes leaving; the "
                  "blade you planned drawn dotted on it before it exists; then "
                  "one strike and it slides free"),
    'healing': ("a long bone breaking (a splatter), then knitting week by week "
                "into a thick ridge that stays - the proof somebody fed him"),
    'valleys': ("a continent of small groups in valleys: the forests open, the "
                "animals move north, the ice comes down, the paths between "
                "groups vanish and the groups go out one by one"),
    'mixing': ("generation by generation, a small line of people meeting a "
               "larger one and stopping existing separately without anybody "
               "dying - down to the flecks of it in everybody today"),
    'bush': ("a ladder with us on top, crossed out; then a bush growing, most "
             "branches stopping at a stub (Flores, Neanderthals, Denisovans) "
             "and one carrying on"),
    'range': ("two home sites on a map: a day's walk from one; from the other, "
              "a shell coming back from a far coast and stone from over the "
              "mountain"),
    'riverfilter': ("the bank in cross-section: the murky river, a hole dug a "
                    "step back, water seeping through the sand and rising clear"),
    'firemaking': ("fire by friction: tinder, board and drill, the hands "
                   "spinning, dust then smoke then a coal, into the nest, "
                   "blow, flame - each step lit as it happens"),
    'deadfall': ("a flat rock propped on a stick with bait under it; the "
                 "animal walks in, nudges the stick, the rock drops"),
    'burn': ("what the cold costs per hour - resting, shivering, walking in "
             "snow - as bars, beside a fat store draining"),
    'vortex': ("the Earth from above the pole: a ring of wind spinning tight "
               "round the cold, then wobbling, stretching, and splitting in "
               "two - and the cold spilling out"),
    'stratwarm': ("a slice of the air above the pole: the stratosphere 30 km "
                  "up glowing warm in days, the cold under it pushed down "
                  "and out"),
    'coldmap': ("the north from above: the blue pouring down over North "
                "America, then Europe, then Asia - and staying"),
    'tambora': ("a volcano throwing ash up; the ash drifting across the sky "
                "and dimming the sun; snow starting to fall on green fields"),
    'hemisphere': ("the Earth side-on: the north half going white, the south "
                   "half in the sun; then the globe rolls so the south is on "
                   "top"),
    'thermo': ("a big thermometer, the column dropping from the first number "
               "to the second, the figure counting down beside it: "
               "[diagram thermo] CHICAGO | 0 | -30"),
    'timeline': ("a line of years, each one dropping in as a pin: "
                 "[diagram timeline] 1683, 1709, 1816, 1888, 1963"),
    'icejam': ("the river from above: ice blown into the mouth at the lake "
               "until it packs shut, the river below running dry, the falls "
               "going quiet"),
    'toll': ("how many died: a crowd of small figures going red one by one "
             "until the number is reached: [diagram toll] TEXAS, 2021 | 200"),
    'sizes': ("rocks drawn next to a person, a house, a city block, growing "
              "to the two sizes you give in metres: [diagram sizes] HOW BIG | 20 | 300"),
    'impact': "the sea in section: the rock hits, punches a hole to the seabed",
    'column': "the hole in the sea collapses, the water rebounds as a column and falls",
    'decay': "the impact wave running out from the centre and dying with distance",
    'shoal': "a wave meeting the shallows: slower, taller, breaking on the shore",
    'coastmap': "a world map, the coasts lighting up where people live",
    'ports': "a web of ports and the lines between them, going dark one by one",
    'vapour': "what went up: the plume, the water and salt spreading in the sky",
    'neos': "the near-Earth asteroids as dots, the ones found lighting up",
    'dart': "a small craft hitting a small moon, the orbit shortening",
    'verdict': "the size bands: below 200 m, around 300 m, above 500 m, each judged",
    'brainwaves': "an EEG trace: the awake scribble, then the one-a-second slow wave of propofol",
    'disconnect': "the brain as a web of regions; the links snap one by one until each is an island",
    'odds': ("a crowd of small figures and ONE goes red: [diagram odds] AWARENESS | 19600"),
    'countdown': "ten to one along a line, the said numbers greying out, the figure slumping: [diagram countdown] LABEL | 6",
    'drugcurve': "the drug in the blood over the operation: the push, the plateau, the fall at the end",
    'aspirate': "a body in section: the full stomach, the reflexes off, the contents climbing into the lungs",
    'heatloss': "a body from the front: the warm core, the skin flushing, the heat flowing out, the reading dropping",
    'fog': "a head in profile: the clear thoughts blurring to smudges, the days ticking past",
}
# Which of them take numbers after the label. The rest would have nothing to
# do with them, and silently ignoring a number somebody wrote is worse than
# saying so.
# --------------------------------------------------------------- card text
# How big the letters are on a card. Every card size used to be a hard-coded
# number in the renderer, so a title that was one word too long ran off the
# side of the frame and there was nothing a script could do about it.
#
# Written as a word rather than a number on purpose: `[title 84]` invites
# somebody to tune a size per card until the video has nine different title
# sizes in it, and five steps is enough for anything.
CARD_TEXT = {'tiny': 0.66, 'small': 0.83, 'normal': 1.0, 'big': 1.22,
             'huge': 1.5,
             'smaller': 0.83, 'bigger': 1.22, 'default': 1.0,
             'xs': 0.66, 'sm': 0.83, 'md': 1.0, 'lg': 1.22, 'xl': 1.5,
             'massive': 1.5}
CARD_TEXT_NAMES = ['tiny', 'small', 'normal', 'big', 'huge']

DIAGRAM_NUMBERS = ('burn', 'meter', 'muscle', 'heartbeat', 'bone', 'thermo', 'toll', 'sizes', 'odds', 'countdown',
                   # calories is the whole argument of a diet video and it is
                   # useless without the two numbers - in, and out
                   'calories')
# The parts `[diagram body]` can light up. Listed here rather than imported
# from the renderer so the docs, the editor and the error message all read the
# same list, and a style that cannot draw one still knows the word.
BODY_PART_NAMES = (
    'head', 'brain', 'face', 'neck', 'shoulder', 'shoulders', 'chest',
    'heart', 'lungs', 'arm', 'arms', 'bicep', 'elbow', 'hand', 'back',
    'spine', 'shoulderblade', 'liver', 'kidney', 'stomach', 'gut', 'core',
    'abs', 'hip', 'hips', 'leg', 'legs', 'quad', 'hamstring', 'knee',
    'calf', 'ankle', 'foot')

# The art styles the engine can draw in. The drawing parameters for each one
# live in vm/style_sketch/horizontal.THEMES; these are the names, kept here
# because this file is the single place the parser, the docs and the editor's
# picker all read the vocabulary from.
# Styles that used to exist. Named so a script that still asks for one gets
# a sentence instead of a shrug.
REMOVED_STYLES = ("minimal", "toon", "blob", "doodle")
STYLES = [
    ("sketch", "hand-drawn ink, white faces, black stick bodies"),
    ("pastel", "flat cartoon, thick outlines, soft colour, dot eyes"),
    ("pixel", "pixel art, painted on a 320x180 grid and blown up 4x"),
    ("chibi", "oversized round heads, short bodies, glossy eyes and pastel colour"),
    ("inkline", "ink and paper - hand-drawn line that boils, one accent colour, a face rig driven by the voice"),
]
# Which cuts to produce. Rendering a cut you are not going to post is the most
# expensive way to waste time in this program - the vertical pass is a second
# full render, at more pixels than the wide one.
FORMATS = [
    ("both", "a wide cut and a phone cut (default)"),
    ("16x9", "wide only - YouTube, desktop"),
    ("9x16", "phone only - Shorts, Reels, TikTok"),
]
FORMAT_ALIASES = {
    "16x9": "16x9", "16:9": "16x9", "16/9": "16x9", "wide": "16x9",
    "landscape": "16x9", "horizontal": "16x9", "youtube": "16x9",
    "desktop": "16x9", "tv": "16x9",
    "9x16": "9x16", "9:16": "9x16", "9/16": "9x16", "tall": "9x16",
    "vertical": "9x16", "portrait": "9x16", "phone": "9x16",
    "tiktok": "9x16", "shorts": "9x16", "reels": "9x16", "story": "9x16",
    "both": "both", "all": "both", "everything": "both",
}

DIRECTIVES = [
    ("[action] pick | person | parcel", "perform a continuous interaction; its result persists"),
    ("[act] sam point focused", "direct a named actor independently of narration"),
    ("[visual compare] A AND B", "start an explanatory visual scene"),
    ("[item] a | First item | box | 100 | teal", "add a named object to the visual scene"),
    ("[animate] a | value | 20 | 0 | 100", "animate an object property; its final state persists"),
    ("[place] a | 25 | 50 | 13", "position an object in percentages"),
    ("[state] a | New label | circle", "change an object's label or symbol"),
    ("[connect] a | b | leads to", "connect two objects"),
    ("[attach] child | parent | 0 | 0", "keep a child object moving with its parent"),
    ("[perform] actor_item | sit | shock", "set acting on a visual-board character"),
    ("[visual off]", "return to the ordinary scene"),
    ("[scene living]", "change location"),
    ("[fx] explosion", "something happening, on this shot only: fire, explosion, "
     "blood, shake, rain, snow, lightning, sparks, speedlines. Unlike a scene it "
     "does not carry on to the next line. Add left, right, middle, high or low "
     "to say where - left alone it happens beside whoever is on screen, in a "
     "different spot every time"),
    ("[scene living flood]", "the same place in a different state: how it is "
     "lit (night, emergency, candle, smoke) and what happened to it "
     "(flood, frozen, ruin, messy). They combine: [scene desk night flood]"),
    ("[stage] sam, bob", "put several people on screen"),
    ("[crowd] 20", "fill the place behind the cast with people who are only "
     "scenery - no names, no lines, drawn once and cached, so forty of them "
     "cost the same per frame as none. Holds until the location changes"),
    ("[title] BIG | small", "full-screen title card"),
    ("[title big] BIG | small", "how big the LETTERS are on a card: tiny, "
     "small, normal, big, huge. Works on [title] [card] [list] [note] [end] "
     "and [label]. CARD TEXT: big at the top sets the default for the whole "
     "script, including chart and diagram headings"),
    ("[label] HOUR 24", "banner over the next line"),
    ("[diagram meter] LABEL | 100 | 20", "cut to a diagram: brain, clockface, "
     "meter. The two numbers are where the bar starts and ends"),
    ("[list] HEAD | one | two", "bulleted card"),
    ("[note] small print", "small centred box"),
    ("[end] GOODBYE | small", "end card"),
    ("[mark] circle", "somebody draws on the picture: circle, arrow, cross, "
     "underline, box, tick, scribble. It gets drawn on over the first third "
     "of the line, the way a hand would. One shot only"),
    ("[move] push", "how the camera travels across the next line: still, "
     "drift, push, pull, left, right, up, down, sweep. Never chosen for you - "
     "a camera that wanders on its own is worse than one that never moves"),
    ("[synfig] crouch 2.8 | reach footprint",
     "an ANIMATED scene, rendered by Synfig from our own character rather "
     "than drawn frame by frame. Actions with times or word cues: idle, "
     "look, walk, stop, turn, point, crouch, stand_up, reach, pickup, "
     "react. Needs Synfig - the render stops and says so if it is missing"),
    ("[shot] close", "how close the camera sits for the next line: "
     "far, wide, mid, close. Wide, mid and close are chosen for you if you "
     "never write one; far never is - it stands twice as far back as wide, so "
     "the room wins and the people are small in it"),
    ("[trans] dissolve", "how the next shot arrives: fade, dissolve, wipe, "
     "slide, iris, blinds, flash, zoom, blocks, paper. Like [fx] it is one "
     "join only. `TRANSITION: dissolve` at the top does every change of place "
     "for you"),
    ("[wear] knight", "change what somebody is wearing part way through: "
     "any of the costumes a CAST line takes. [wear] sam king for one of them; "
     "[wear] off puts them back in their own clothes. CAST dresses somebody "
     "for a whole video - this is for the video that is ABOUT the clothes"),
    ("[do] sam hang", "what they DO for the whole line - tumble, hang, cling, "
                      "dragged, slide, crawl, brace, cover, stumble, cower, "
                      "holdon, listen, flee, float, sink; off to stop (inkline)"),
    ("[world] fly", "what the place does - fly, return, wind, tilt, wave, "
                    "debris, still, dark, rumble; off to stop (inkline)"),
    ("[hold] phone", "put something in their hand and leave it there: "
     "phone, cup, keys, bag, camera, mic, laptop, clothes, brush, bottle, "
     "snack, remote. It survives standing, sitting, running and lying down, "
     "because it is a dial rather than a pose. [hold] sam phone for one of "
     "them; [hold] none for empty hands"),
    ("[look] phone", "where the eyes go: camera, phone, down, up, left, "
     "right, away. The one word that stops somebody holding a phone while "
     "staring down the lens"),
    ("[notification] DRIVER | Arriving in 2 min", "a banner slides in from the "
     "top and STAYS UP over the reaction, until the scene changes or you "
     "write [notification] off"),
    ("[message] FRIEND | I'm outside", "a text, in a bubble, with who sent it"),
    ("[comment] user123 | why does he walk like that | 4.2K",
     "one comment: a handle, what they said, and optionally its likes"),
    ("[counter] VIEWS | 2.8M", "one enormous number over the shot"),
    ("[pause] 1.5", "a beat of silence - the picture holds "
     "([pause black] cuts to black)"),
    ("[sfx] boom", "sound on the next line"),
    ("[music calm]", "change the music from here on: a file name from your "
     "music folder, synth for the built-in bed, or off for silence"),
    ("[captions pop]", "how dialogue appears: on, pop, off, none"),
    ("[mood] stoned", "put a face on everyone on screen without anybody "
     "having to speak - the one thing a spoken (mood) cannot do. "
     "[mood] agnes stoned names one of them, [mood] agnes stoned, tom "
     "happy names several. It holds until you change it"),
    ("[build] buff", "change how much muscle somebody has, mid-video. "
     "CAST sets a shape for the whole script; this changes it from here on, "
     "which is the entire before-and-after. [build] dan buff names one"),
    ("[hide]", "take the character off screen"),
    ("[show]", "bring them back"),
]


def vocabulary():
    """Everything the parser accepts. The picker, the docs and the error
    messages all read from here, so they can never disagree with each other."""
    canon = {}
    for alias, real in SCENES.items():
        canon.setdefault(real, []).append(alias)
    return {
        "moods": list(EXPRS),
        "poses": list(POSES),
        "scenes": list(SCENE_SWATCHES),
        "scene_groups": [[t, list(n)] for t, n in SCENE_GROUPS],
        "variants": list(VARIANT_SWATCHES),
        "lights": [[k, _var.BLURB[k]] for k in _var.LIGHTS],
        "states": [[k, _var.BLURB[k]] for k in _var.STATES],
        "variant_aliases": sorted(set(_var.LIGHT_WORDS) | set(_var.STATE_WORDS)),
        "effects": [[k, _fx.BLURB[k]] for k in _fx.EFFECTS],
        "effect_aliases": sorted(_fx.WORDS),
        "transitions": [[k, _tr.BLURB[k]] for k in _tr.TRANSITIONS],
        "transition_aliases": sorted(_tr.WORDS),
        "crowds": [[str(n), why] for n, why in CROWD_SIZES],
        "moves": [[k, w] for k, w in MOVE_BLURB.items()],
        "move_aliases": sorted(MOVES),
        "marks": [[k, w] for k, w in MARK_BLURB.items()],
        "mark_aliases": sorted(MARK_WORDS),
        "sound_modes": [
            ["on", "effects and objects both make a noise (the default)"],
            ["effects", "only [fx] does - objects arrive silently"],
            ["objects", "only [pop] does"],
            ["off", "neither"]],
        "scene_aliases": {k: sorted(v) for k, v in canon.items()},
        "charts": [[k, CHART_BLURB[k], CHART_EXAMPLE[k]] for k in CHARTS],
        "objects": [[k, ICON_BLURB[k]] for k in ICONS],
        "object_aliases": sorted(ICON_WORDS),
        "diagrams": list(DIAGRAMS),
        "diagram_blurb": dict(DIAGRAM_BLURB),
        "styles": [list(x) for x in STYLES],
        "formats": [list(x) for x in FORMATS],
        "format_aliases": dict(FORMAT_ALIASES),
        "directives": [list(d) for d in DIRECTIVES],
        "hair": sorted(set(HAIRCOLS)),
        "cast": cast_words(),
        "cast_pick": {k: list(v) for k, v in CAST_PICK.items()},
        # ---- the creator pack. The editor's CREATOR tab is built from these
        "shoes": [[k, SHOE_BLURB[k]] for k in SHOE_NAMES],
        "wrist": [[k, WRIST_BLURB[k]] for k in WRIST_NAMES],
        "neck": [[k, NECK_BLURB[k]] for k in NECK_NAMES],
        "worn_aliases": sorted(set(SHOES) | set(WRISTS) | set(NECKS)
                               | set(HATS) | set(GLASSES)),
        "holds": [[k, HOLD_BLURB[k]] for k in HOLD_NAMES],
        "hold_aliases": sorted(HOLDS),
        "gazes": list(GAZE_NAMES),
        "gaze_aliases": sorted(GAZES),
        "socials": [[k, SOCIAL_BLURB[k], SOCIAL_EXAMPLE[k]] for k in SOCIALS],
        "social_aliases": sorted(SOCIAL_KINDS),
        "creator_poses": [[k, POSE_BLURB[k]] for k in CREATOR_POSES],
        "fit_poses": [[k, POSE_BLURB[k]] for k in FIT_POSES],
        "gear_poses": [[k, POSE_BLURB[k]] for k in GEAR_POSES],
        "creator_scenes": list(CREATOR_SCENES),
        "creator_objects": list(CREATOR_OBJECTS),
    }


def to_markdown():
    """Generate VOCABULARY.md from the lists above, so it cannot go stale."""
    v = vocabulary()
    L = ["# Vocabulary",
         "",
         "*Generated from the code — every word here is one the parser really",
         "accepts. Regenerated each time the editor starts.*",
         "",
         "## Art style", "",
         "One line at the top of the script picks how the whole video is drawn.",
         "Leave it out and you get `sketch`.", "",
         "| Write this | You get |", "|---|---|"]
    L += [f"| `STYLE: {n}` | {why} |" for n, why in v["styles"]]
    L += ["",
          "## Which cuts to render", "",
          "The phone cut is a second, separate render, and a bigger one than the",
          "wide cut - so it costs more, not less. Only make what you will post.",
          "", "| Write this | You get |", "|---|---|"]
    L += [f"| `FORMAT: {n}` | {why} |" for n, why in v["formats"]]
    L += ["",
          "*Also accepted: `wide`, `landscape`, `youtube` for 16x9, and `phone`,*",
          "*`vertical`, `tiktok`, `shorts`, `reels` for 9x16.*",
          "",
          "## Moods", "",
          "Put one in brackets after a name: `SAM (tired): I need coffee.`", ""]
    L += ["- `" + m + "`" for m in v["moods"]]
    L += ["", "## Poses", "",
          "Same brackets, and you can combine one of each:",
          "`SAM (tired, slump): ...`", ""]
    L += ["- `" + p + "`" for p in v["poses"]]
    L += ["", "*`panic` and `wired` are both a mood and a pose. A bare "
          "`(panic)` is read as the mood — write `(pose:panic)` for the pose.*"]
    L += ["", "*`pose` and `posing` have meant the bodybuilder's flex since the "
          "gym pack, so the one where somebody strikes a pose for the camera is "
          "`vogue`.*"]

    L += ["", "## In their hand", "",
          "A phone is not a pose. It is a **thing**, and the same thing has to",
          "survive standing, sitting, running for a bus and lying on the floor —",
          "so it is a dial, and every pose publishes where its carrying hand",
          "ended up. That is the difference between twelve objects and two",
          "hundred and sixty nearly identical poses.", "",
          "```",
          "[hold] phone            everyone on screen, from here on",
          "[hold] sam phone        just that one",
          "[hold] sam phone, jo cup",
          "[hold] none             hands empty again",
          "```", "",
          "It can also go on a `CAST` line — `CAST: mia | skirt | hold:phone` —",
          "when somebody is never without one.", "",
          "| Object | What it is for |", "|---|---|"]
    L += [f"| `{k}` | {w} |" for k, w in v["holds"]]

    L += ["", "## Where they look", "",
          "Half of what makes a shot read as a person rather than an",
          "illustration is that they are looking at **something**. A character",
          "holding a phone while staring down the lens is a mannequin, and this",
          "is the one word that fixes it.", "",
          "```",
          "[look] phone            everyone on screen",
          "[look] sam camera       just that one",
          "[look] ahead            straight on again",
          "```", "",
          "Directions: " + ", ".join("`" + g + "`" for g in v["gazes"]) + ".", ""]

    L += ["", "## The phone's own furniture", "",
          "A notification, a message, a comment, a counter. It is drawn over",
          "everything else, because it is an interface laid over the world",
          "rather than an object in it, and it sits in the top half where no",
          "subtitle can reach it.", "",
          "Each one goes up on **a beat of its own** — the interruption is the",
          "shot — and then **stays up** over the reaction that follows, until",
          "the location changes or you write it off:", "",
          "```", "[notification] off", "```", ""]
    L += ["| Write | What appears |", "|---|---|"]
    for k, why, ex in v["socials"]:
        L.append(f"| `{ex}` | {why} |")
    L += ["", "*Deliberately nobody's app: a dark rounded card, a square where",
          "an icon goes, a bold line and a quiet one. No real logo, no cloned",
          "layout, no trademarked colour.*", "",
          "*The bundled fonts have no emoji in them, so an emoji in one of",
          "these is dropped rather than printed as a hollow box.*"]
    L += ["", "## Locations", "",
          f"`[scene kitchen]`. There are {len(v['scenes'])} of them, and they are",
          "built out of shells and props rather than drawn one at a time — which",
          "is why there can be this many. A location holds until you change it.",
          ""]
    seen = set()
    for title, names in v["scene_groups"]:
        L += [f"**{title}** — " + ", ".join("`" + n + "`" for n in names), ""]
        seen.update(names)
    L += ["Other words that reach the same places:", "",
          "| Location | Also written as |", "|---|---|"]
    for real, aliases in sorted(v["scene_aliases"].items()):
        others = [a for a in aliases if a != real and a != "night"]
        if others:
            L.append(f"| `{real}` | {', '.join('`'+a+'`' for a in others)} |")

    L += ["", "## Crowds", "",
          "`[crowd] 20` fills the place behind your cast with people who are",
          "only ever scenery — no names, no lines, no moods. They are drawn",
          "**once** into the background and kept, so forty of them cost the",
          "same per frame as none at all.",
          "",
          "| Write this | You get |", "|---|---|"]
    L += [f"| `[crowd] {n}` | {why} |" for n, why in v["crowds"]]
    L += ["| `[crowd] off` | empty it again |",
          "",
          f"Up to {MAX_CROWD}. They stand at different distances, and the ones",
          "at the back fade toward the colour of the wall — which is what makes",
          "it read as a crowd rather than a row.",
          "",
          "**A crowd belongs to a place.** Changing the location empties it, so",
          "the ward full of volunteers does not follow you into your kitchen.",
          "Write `[crowd]` *after* the `[scene]` line — the same rule `[hide]`",
          "has."]
    L += ["", "## Variants — the same place, in a different state", "",
          "Write them after the location. Two independent axes, so they combine:",
          "`[scene living night flood]` is the flooded living room after dark.",
          "Every location has all of them.", "",
          "**How it is lit**", "", "| Word | You get |", "|---|---|"]
    L += [f"| `{k}` | {why} |" for k, why in v["lights"]]
    L += ["", "**What happened to it**", "", "| Word | You get |", "|---|---|"]
    L += [f"| `{k}` | {why} |" for k, why in v["states"]]
    L += ["",
          f"*{len(v['variant_aliases'])} spellings are accepted — `flooded`, "
          "`underwater`, `icy`, `snowy`, `destroyed`, `abandoned`, `blackout`, "
          "`lamp`, `foggy` all land somewhere sensible.*",
          "",
          "## Effects — the things that happen", "",
          "`[fx] explosion`, on its own line, before the shot it belongs to.",
          "",
          "Unlike a location or a variant, an effect lasts for **one beat only**",
          "and does not carry on to the next line — fire that stays lit for the",
          "rest of the video because it was written once is not what anybody",
          "means. Write it again to keep it going.",
          "",
          "| Write this | You get |", "|---|---|"]
    L += [f"| `[fx] {k}` | {why} |" for k, why in v["effects"] if k != "none"]
    L += ["",
          f"*{len(v['effect_aliases'])} spellings are accepted — `earthquake`, "
          "`boom`, `flames`, `thunder`, `splash`, `storm`, `blizzard` and the "
          "rest all reach one of the above. `[fx] none` cancels a pending one.*",
          "",
          "Effects are drawn in front of the characters and behind the captions,",
          "so fire licks over somebody\'s legs but a subtitle stays readable.",
          "",
          "**Where it happens.** Left alone, an effect goes off beside whoever",
          "is on screen, and in a slightly different spot every time — two",
          "explosions in the identical place stop reading as two things",
          "happening. To place one on purpose, add a word after it:", "",
          "```",
          "[fx] explosion left",
          "[fx] sparks right high",
          "[fx] fire left",
          "```", "",
          "*`left`, `right`, `middle`, `high`, `low`. Weather and a room on fire",
          "fill the frame, so they only move if you name a side.*",
          "",
          "## Sound", "",
          "Every effect and every object has a **sound of its own**, and none of",
          "them is a file: they are worked out from scratch every render, which",
          "is why there is no samples folder and nothing to download. Click one",
          "in the Look tab to hear it.",
          "",
          "One line at the top decides which of them you want:", "",
          "| Write this | You get |", "|---|---|"]
    L += [f"| `SOUNDS: {k}` | {why} |" for k, why in v["sound_modes"]]
    L += ["",
          "**Room tone.** Every location also carries an ambience under it —",
          "air and a hum indoors, traffic on a street, surf on a beach, a",
          "monitor in a ward. Generated to length, so there is no loop to hear",
          "and still no file. It is deliberately barely there: you should only",
          "notice it when it stops. A card keeps whatever room you were in.",
          "",
          "**Transitions** make a noise too — a whoosh on a wipe, slide, zoom,",
          "iris or paper, a stutter on blinds and blocks, a crack on a flash",
          "and a swell on a fade. `dissolve` and `cut` stay silent, because the",
          "one job a dissolve has is to go unnoticed.",
          "",
          "And one of them can be silenced on its own with `quiet`:", "",
          "```",
          "[pop clock quiet]",
          "[fx] explosion quiet",
          "```", "",
          "## Camera moves", "",
          "A held shot is what loses people. Measured on a real 4:13 render:",
          "eleven stretches over six seconds where nothing on screen changed,",
          "the worst of them ten seconds, and one at 0:29 — inside the window",
          "where most of an audience leaves. `[move]` fixes those without a",
          "word of the script changing.",
          "",
          "`[move] push` on its own line, before the shot it belongs to. Like",
          "`[shot]` it is one line only, and the app never picks one for you —",
          "a camera that wanders on its own is worse than one that never moves.",
          "", "| Write this | You get |", "|---|---|"]
    L += [f"| `[move] {k}` | {why} |" for k, why in v["moves"]]
    L += ["",
          "The cast travels slightly against the room during a move. Two planes",
          "at different speeds is the whole of what tells an eye that a flat",
          "picture has depth in it — and it is why a pan here looks like a",
          "camera rather than a slide.",
          "",
          "*Pixel art never moves: a pixel frame can only be cropped to sizes",
          "the output divides exactly, so a smooth move would snap between them",
          "and read as jolting.*",
          "",
          "## Marks — drawing on the picture", "",
          "`[mark] circle` and somebody circles whatever is on screen, in red",
          "pen, over the first third of the line. It is the oldest attention",
          "device there is and it costs one stroke.",
          "", "| Write this | You get |", "|---|---|"]
    L += [f"| `[mark] {k}` | {why} |" for k, why in v["marks"]]
    L += ["",
          "Add `left`, `right` or `above` to place one; left alone it lands on",
          "whoever is on screen.",
          "",
          "## Transitions — how one shot becomes the next", "",
          "One line at the top does the whole video:", "",
          "```",
          "TRANSITION: dissolve",
          "```", "",
          "That joins every **change of place** — a new room, a card, a change",
          "of light — and leaves two lines in the same room as a straight cut,",
          "because there is no join there worth dressing.",
          "",
          "For one shot on its own, `[trans] flash` on its own line, before the",
          "shot it belongs to. Like `[fx]` it is one join only, and it beats the",
          "`TRANSITION:` line.",
          "",
          "| Write this | You get |", "|---|---|"]
    L += [f"| `[trans] {k}` | {why} |" for k, why in v["transitions"]]
    L += ["",
          f"*{len(v['transition_aliases'])} spellings are accepted — `crossfade`,"
          " `push`, `circle`, `whip`, `shatter`, `page` and the rest all reach",
          "one of the above.*",
          "",
          "A word of warning worth more than the feature: a transition on every",
          "single cut is the fastest way to make a video feel slow. They are",
          "punctuation. Most cuts are commas and want nothing at all.",
          "",
          "## Charts", "",
          "`[chart bars] Calories a day | Real food 2100 | Processed 2600`",
          "",
          "Title first, then each value as a label with its number on the end.",
          "Up to eight. Each chart is its own card, and it draws itself as the",
          "beat runs rather than appearing all at once.",
          "",
          "The number may carry a unit — `18%`, `£40`, `23.4°`, `48,500`. The",
          "chart draws the bare figure and moves the unit into the label, so",
          "`Tilt toward one side 18%` reads as **TILT TOWARD ONE SIDE (%)** "
          "over a big **18**.",
          "", "| Write this | You get |", "|---|---|"]
    L += [f"| `[chart {k}]` | {why} |" for k, why, _ex in v["charts"]]
    L += ["",
          "`steps` is the exception: it draws no value, so it takes plain",
          "labels with no numbers after them.",
          "", "One of each, ready to paste:", "", "```"]
    L += [ex for _k, _why, ex in v["charts"]]
    L += ["```", "",
          "## Objects", "",
          "`[pop burger]` puts an object in the next shot. Like `[fx]` it lasts",
          "**one beat** - an object that stays up all video is a sticker, not a",
          "point.",
          "",
          "It swings in from the edge of the frame and lands on whichever side",
          "the person is *not* standing on, in a slightly different spot each",
          "time. Add `left`, `right` or `above` to place it yourself.",
          "", "| Object | Reach for it when | Also written as |", "|---|---|---|"]
    for _real, _why in v["objects"]:
        _alts = sorted(a for a, r in ICON_WORDS.items() if r == _real and a != _real)
        L.append("| `" + _real + "` | " + _why + " | "
                 + (", ".join("`" + a + "`" for a in _alts) or "—") + " |")
    L += ["",
          "## Diagrams", "",
          "A diagram is a picture that **changes** over the line it sits on -",
          "that is the whole difference between one of these and an object. An",
          "icon of a muscle explains nothing; a muscle that visibly tears and",
          "comes back thicker IS the point being made. Each one takes the",
          "whole frame, like a card.", "",
          "| Write this | You get |", "|---|---|"]
    L += ["| `[diagram " + d + "]` | " + v["diagram_blurb"].get(d, "") + " |"
          for d in v["diagrams"]]
    L += ["",
          "`meter`, `muscle`, `heartbeat` and `bone` take a label and two",
          "numbers - where the thing starts and where it ends:", "",
          "```",
          "[diagram muscle] MUSCLE FIBRE | 100 | 155",
          "[diagram heartbeat] UNDER LOAD | 62 | 178",
          "[diagram bone] BONE DENSITY | 100 | 58",
          "```", "",
          "`body` is different: its label IS the part to light up, so",
          "`[diagram body] knee` is the whole instruction. It knows " +
          str(len(BODY_PART_NAMES)) + " parts —",
          ", ".join("`" + n + "`" for n in BODY_PART_NAMES) + "."]
    L += ["", "## Directions", "", "| Write this | It does |", "|---|---|"]
    for d, why in v["directives"]:
        L.append(f"| `{d}` | {why} |")
    c = v["cast"]
    L += ["", "## Character looks", "",
          "One line per person, anywhere in the script. Words in any order, and",
          "a second `CAST` line for the same person adds to the first.", "",
          "```",
          "CAST: mia | skirt | long | blond | glasses",
          "CAST: gus | heavy | bald | beard | tall | bronze",
          "CAST: pip | child | curly | ginger | pale",
          "```", "",
          "| Dial | Words |", "|---|---|",
          "| body | " + ", ".join("`"+x+"`" for x in c["body"]) + " |",
          "| hair | " + ", ".join("`"+x+"`" for x in c["hair"]) + " |",
          "| hair colour | " + ", ".join("`"+x+"`" for x in c["haircol"]) + " |",
          "| skin | " + ", ".join("`"+x+"`" for x in CAST_PICK["skin"]) + " |",
          "| shirt | " + ", ".join("`"+x+"`" for x in CAST_PICK["shirt"]) + " |",
          "| extras | " + ", ".join("`"+x+"`" for x in c["extras"]) + " |",
          "",
          "Two words mean two things, so they have a rule: bare `short` and",
          "`long` are **hair**, and bare `round` is a **body**. For the other",
          "meaning, name the dial: `head:round`, `head:long`, `height:short`.",
          "",
          "Skin works in both styles. Shirt colour only means something in "
          "`pastel` - `sketch` draws bodies as black line, so there is nothing "
          "to colour.",
          "",
          "`CAST` is for people you can see, so `CAST: narrator` is refused — "
          "the narrator is a voice. Give that voice a face instead:",
          "",
          "```",
          "NARRATOR BODY: sam",
          "```",
          "",
          "From then on **sam** mouths every narrator line whenever sam is on "
          "screen, however many other people are up there — and **nobody else "
          "ever does**. A narrator's `(mood)` becomes sam's mood too.",
          "",
          "Leave the line out and narration moves no mouth at all. That is "
          "deliberate: the engine used to hand the narration to whoever "
          "happened to be standing alone, so the same voice came out of a "
          "different face in every scene and out of nobody the moment a second "
          "person walked on. A voice with no face is better than the wrong "
          "face.",
          "",
          "`NARRATED BY:` is the same line if you prefer it.",
          "",
          "Height is `height:` — `tall`, `small`, or a number from 0.7 to 1.25. "
          "Head shape is `head:` only — " + ", ".join("`"+x+"`" for x in c["head"]) +
          " — and `height:` also takes a number from 0.7 to 1.25.", ""]
    return "\n".join(L)


def _split(rest):
    return [p.strip() for p in re.split(r'\s*\|\s*', rest.strip()) if p.strip()]


# ---------------------------------------------------------------- voices
# There are no built-in voices. Every part is spoken in a voice recorded in the
# editor's Voices tab, which is the whole point: the video sounds like the
# people who made it, nothing is licensed from anyone, and no audio leaves the
# machine. What is left is deciding WHICH recorded voice plays WHICH part.
NARR_NAMES = ('narrator', 'narr', 'narration', 'voiceover', 'vo')


def _voice_key(name):
    """The speaker a VOICE: line is talking about.

    Internally the narrator is 'narr', but nobody writes that - they write
    VOICE: NARRATOR, which used to land in the map under a key no speaker had,
    so the line was silently ignored and the narrator was reported as having no
    voice while pointing straight at one.
    """
    k = (name or '').strip().lower()
    return 'narr' if k in NARRATOR_NAMES else k


def recorded_voices():
    """Names of the voices recorded on this machine. Never raises."""
    try:
        import tts
        return tts.recorded_voices()
    except Exception:
        return []


# ------------------------------------------------------------------ music
# The soundtrack is one of: a tune written in the script, the built-in kit
# ('groove'), the old tone bed ('synth'), silence, or a file you dropped in the
# music folder. Everything except a file is generated here, and a file stays on
# your machine - so none of it costs anything to render, which is the point.
MUSIC_EXT = ('.mp3', '.wav', '.m4a', '.mp4', '.ogg', '.oga', '.opus',
             '.flac', '.aac', '.wma', '.aiff', '.aif')
MUSIC_BUILTIN = {'synth': 'synth', 'tone': 'synth', 'tones': 'synth',
                 'groove': 'groove', 'built-in': 'groove', 'builtin': 'groove',
                 'kit': 'groove', 'drums': 'groove', 'on': 'groove',
                 'off': 'off', 'none': 'off', 'no': 'off',
                 'silent': 'off', 'silence': 'off', 'quiet': 'off'}

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def music_dir():
    """Where your own music lives. VM_MUSIC overrides it for a one-off render."""
    return os.environ.get('VM_MUSIC') or os.path.join(_ROOT, 'music')


def music_key(name):
    """'Lo-Fi Beat 2.mp3' and 'lofi beat 2' are the same track."""
    return re.sub(r'[^a-z0-9]+', '', (name or '').lower())


def music_tracks():
    """{key: full path} for every audio file in the music folder. Never raises."""
    out = {}
    try:
        d = music_dir()
        for f in sorted(os.listdir(d)):
            stem, ext = os.path.splitext(f)
            if ext.lower() in MUSIC_EXT and not f.startswith('.'):
                out.setdefault(music_key(stem), os.path.join(d, f))
    except OSError:
        pass
    return out


def music_names():
    """The track names as written on disk, for the editor and error messages."""
    try:
        return sorted(os.path.splitext(f)[0] for f in os.listdir(music_dir())
                      if os.path.splitext(f)[1].lower() in MUSIC_EXT
                      and not f.startswith('.'))
    except OSError:
        return []


def music_choice(name, where='', tunes=None):
    """Turn what was written into 'synth', 'groove', 'off', a tune name or a
    track key. Raises if it is none of those."""
    raw = (name or '').strip()
    k = music_key(raw)
    if not k:
        return 'synth'
    if raw.strip().lower() in MUSIC_BUILTIN:
        return MUSIC_BUILTIN[raw.strip().lower()]
    if k in MUSIC_BUILTIN:
        return MUSIC_BUILTIN[k]
    # a tune you wrote wins over a preset of the same name, so naming a tune
    # 'tense' quietly replaces the stock one rather than colliding with it
    if tunes and k in tunes:
        return k
    if k in music_presets():
        return k
    have = music_tracks()
    if k in have:
        return k
    names = music_names()
    where = (where + ': ') if where else ''
    choices = []
    if tunes:
        choices.append("tunes in this script: " + ', '.join(sorted(tunes)))
    choices.append("ready-made: " + ', '.join(music_presets()))
    if names:
        choices.append("in your music folder: " + ', '.join(names))
    choices.append("or 'groove' for the built-in kit, 'synth' for the old tone "
                   "bed, 'off' for silence")
    raise ScriptError(f"{where}there is no music called {raw!r}.\n  "
                      + "\n  ".join(choices))


def tempo_of(key, tunes=None):
    """Beats per minute of whatever is playing, for timing a silent beat.

    The old tone bed and a file you supplied have no tempo we can know, so
    they fall back to a walking pace that at least looks deliberate.
    """
    try:
        import groove
        if tunes and key in tunes:
            return float(tunes[key]['tempo'])
        if key == 'groove':
            return float(groove.BUILTIN[groove.CALM]['tempo'])
        for pr in groove.PRESETS:
            # by position rather than by unpacking a fixed width: a preset grew
            # a `family` field and this silently fell into the except below,
            # handing every [bars] beat the 90bpm fallback instead of the
            # tempo of the tune actually playing under it.
            if pr[0] == key:
                return float(pr[3])
    except Exception:
        pass
    return 90.0


def music_presets():
    """The ready-made tunes, usable by name without writing anything."""
    try:
        import groove
        return [p[0] for p in groove.PRESETS]
    except Exception:
        return []


# ------------------------------------------------------------- TUNE blocks
# A tune is written in the script, in the same plain text as everything else:
#
#     TUNE: chase
#       tempo 96
#       chords Am | Am | F | G
#       kick    x...x...x...x...
#       snare   ....x.......x...
#     END
#
# They are pulled out before the main parse so that a MUSIC: line can name a
# tune written further down the file - which is where people naturally put
# them, under the script rather than above it.
TUNE_SETTINGS = ('tempo', 'chords', 'swing')


def _tune_error(lineno, msg):
    return ScriptError(f"line {lineno}: {msg}")


def extract_tunes(text):
    """-> (tunes, text with the blocks blanked out).

    The blocks are replaced by empty lines rather than removed, so every line
    number in every later error message still points at the right line.
    """
    import groove
    lines = text.splitlines()
    out = list(lines)
    tunes = {}
    i = 0
    while i < len(lines):
        m = re.match(r'^\s*TUNE\s*:\s*(.*)$', lines[i], re.I)
        if not m:
            i += 1
            continue
        start = i
        name = m.group(1).strip()
        if not name:
            raise _tune_error(i + 1, "TUNE: needs a name, like  TUNE: chase")
        key = music_key(name)
        if not key:
            raise _tune_error(i + 1, f"{name!r} is not a usable tune name - "
                                     f"use letters and numbers")
        if key in MUSIC_BUILTIN:
            raise _tune_error(i + 1, f"{name!r} is a reserved word - it already "
                                     f"means something to MUSIC:. Pick another "
                                     f"name.")
        if key in tunes:
            raise _tune_error(i + 1, f"there are two tunes called {name!r}")
        rows, tempo, chords, chordtext, swing = {}, groove.DEFAULT_TEMPO, None, '', 0.5
        out[i] = ''
        i += 1
        closed = False
        while i < len(lines):
            out[i], body = '', lines[i].strip()
            i += 1
            if not body or body.startswith('#') or body.startswith('//'):
                continue
            if re.match(r'^END(\s+TUNE)?$', body, re.I):
                closed = True
                break
            # A missing END swallows the rest of the script, and the error you
            # get then is about whatever line happened to follow - which sends
            # you looking in the wrong place entirely. Anything that is clearly
            # script rather than a tune row means the END is what is missing.
            def _unclosed():
                return _tune_error(
                    start + 1,
                    f"TUNE: {name} is never closed - the script carries on at "
                    f"line {i}. Add END on a line of its own after the last row.")
            bm = re.match(r'^([a-zA-Z]+)\s*:?\s*(.*)$', body)
            if not bm:
                if body.startswith('['):
                    raise _unclosed()
                raise _tune_error(i, f"cannot read {body!r} inside TUNE: {name}")
            word, rest = bm.group(1).lower(), bm.group(2).strip()
            if (word not in groove.PARTS and word not in TUNE_SETTINGS
                    and re.match(r'^[a-zA-Z]+\s*(\([^)]*\))?\s*:', body)):
                raise _unclosed()
            if word == 'tempo':
                try:
                    tempo = float(rest)
                except ValueError:
                    raise _tune_error(i, f"tempo wants a number, not {rest!r}")
                if not 40 <= tempo <= 200:
                    raise _tune_error(i, f"tempo {tempo:g} is outside 40-200")
            elif word == 'swing':
                try:
                    swing = float(rest)
                except ValueError:
                    raise _tune_error(i, f"swing wants a number, not {rest!r}")
                if not 0.5 <= swing <= 0.75:
                    raise _tune_error(i, f"swing {swing:g} is outside 0.5-0.75 (0.5 straight, 0.6 hip-hop)")
            elif word == 'chords':
                chordtext, chords = rest, []
                for c in _split(rest):
                    try:
                        chords.append(groove.chord_of(c))
                    except ValueError as e:
                        raise _tune_error(i, str(e))
                if not chords:
                    raise _tune_error(i, "chords needs at least one chord, "
                                         "like  chords Am | F")
            elif word in groove.PARTS:
                if not rest:
                    raise _tune_error(i, f"{word} has no steps after it")
                bad = set(rest.replace(' ', '').replace('|', '')) - set('xX.-_')
                if bad:
                    raise _tune_error(
                        i, f"{word}: {''.join(sorted(bad))!r} is not a step. "
                           f"Use x for a hit, X for an accent, . for a rest.")
                rows[word] = rest
            else:
                known = list(groove.PARTS) + list(TUNE_SETTINGS)
                raise _tune_error(
                    i, f"{word!r} is not something a tune has."
                       f"{did_you_mean(word, known)}\n"
                       f"  A tune line is one of: {', '.join(known)}")
        if not closed:
            raise _tune_error(start + 1,
                              f"TUNE: {name} is never closed - add END on a "
                              f"line of its own after the last row")
        if not rows:
            raise _tune_error(start + 1,
                              f"TUNE: {name} has no parts in it. Add a row "
                              f"like\n    kick  x...x...x...x...")
        tunes[key] = groove.tune(name, tempo, chords,
                                 chordtext=chordtext, swing=swing, **rows)
    return tunes, "\n".join(out)


# The built-in voices (Kokoro-82M, Apache 2.0). Two letters say what they
# are: a = American, b = British; f = female, m = male.
def kokoro_blend_ok(spec):
    """True for one built-in voice, or a mix of them: a+b, a*0.6+b*0.4, a,b."""
    parts = [p.strip() for p in str(spec or '').replace(',', '+').split('+') if p.strip()]
    if not parts:
        return False
    for part in parts:
        name, _, w = part.partition('*')
        if name.strip() not in KOKORO_VOICES:
            return False
        if w.strip():
            try:
                float(w)
            except ValueError:
                return False
    return True


KOKORO_VOICES = ['af_heart', 'af_bella', 'af_sarah', 'af_nicole', 'af_sky', 'af_nova', 'af_alloy',
                 'af_aoede', 'af_jessica', 'af_kore', 'af_river',
                 'am_michael', 'am_adam', 'am_fenrir', 'am_liam', 'am_eric', 'am_echo', 'am_onyx',
                 'am_puck', 'am_santa',
                 'bf_emma', 'bf_isabella', 'bf_alice', 'bf_lily',
                 'bm_george', 'bm_lewis', 'bm_daniel', 'bm_fable']
KOKORO_BLURB = {'af_heart': 'American woman, warm, the best of the set', 'af_bella': 'American woman, bright',
                'af_sarah': 'American woman, even', 'af_nicole': 'American woman, soft, close to the mic',
                'am_michael': 'American man, steady narrator', 'am_adam': 'American man, deeper',
                'am_fenrir': 'American man, energetic', 'am_liam': 'American man, young',
                'am_eric': 'American man, plain', 'am_onyx': 'American man, deep and slow',
                'bm_george': 'British man, documentary', 'bf_emma': 'British woman, calm'}


def resolve_voices(speakers, overrides, available=None):
    """Decide who speaks each part.

    In order: an explicit VOICE: line wins; then a recorded voice with the same
    name as the character (record 'sam' and SAM just works); then, for the
    narrator only, a voice called narrator. Anything left over is a problem the
    writer has to fix, and it is named rather than papered over.
    """
    have = list(recorded_voices() if available is None else available)
    low = {v.lower(): v for v in have}
    ov = {_voice_key(k): v for k, v in (overrides or {}).items()}
    vmap, missing = {}, []
    for sp in speakers:
        want = (ov.get(sp) or '').strip().lower()
        if want.startswith('clone:'):            # the old spelling still works
            want = want.split(':', 1)[1].strip()
        if want.startswith('eleven:'):
            # an ElevenLabs voice from the person's account: eleven:Adam,
            # eleven:v3:Adam, or eleven:<voice id>. Checked when it speaks.
            vmap[sp] = 'eleven:' + want[7:].strip()
            continue
        if want.startswith('kokoro:') or kokoro_blend_ok(want):
            # a built-in voice: nothing to record, nothing to clone. Free,
            # Apache-licensed, and it speaks American (or British) English
            # whatever accent the person at the keyboard has. A MIX of two
            # or three ("am_onyx*0.6+am_michael*0.4") is a voice of your own.
            kv = want.split(':', 1)[1].strip() if ':' in want else want
            if not kokoro_blend_ok(kv):
                missing.append((sp, want))
            else:
                vmap[sp] = 'kokoro:' + kv
            continue
        if want:
            if want in low:
                vmap[sp] = low[want]
            else:
                missing.append((sp, want))
            continue
        if sp.lower() in low:
            vmap[sp] = low[sp.lower()]
            continue
        if sp == 'narr':
            hit = next((low[n] for n in NARR_NAMES if n in low), None)
            if hit:
                vmap[sp] = hit
                continue
        missing.append((sp, None))
    return vmap, missing


def voice_problem(meta):
    """One readable sentence about who has no voice, and how to fix it."""
    have = meta.get('voice_have') or []
    who = meta.get('voice_missing') or []
    show = lambda sp: 'NARRATOR' if sp == 'narr' else sp.upper()
    named = [f"{show(sp)} asks for the voice {want!r}, which has not been recorded"
             for sp, want in who if want]
    plain = [show(sp) for sp, want in who if not want]
    bits = list(named)
    if plain:
        bits.append(("no voice for " if len(plain) == 1 else "no voices for ")
                    + ", ".join(plain))
    msg = "; ".join(bits) + ". "
    if have:
        # suggest a voice that is not already playing somebody else
        taken = set((meta.get('voice_map') or {}).values())
        spare = next((v for v in have if v not in taken), have[0])
        msg += ("Record one with that name in the Voices tab, or point at one you "
                "already have with a line like  VOICE: " +
                (plain[0].lower() if plain else who[0][0]) + " | " + spare +
                "   (you have: " + ", ".join(have) + ").")
    else:
        msg += ("You have not recorded any voices yet - open the Voices tab and "
                "record one. Name it after a character and it is used "
                "automatically; name it 'narrator' for the narration.")
    msg += (" Or use a built-in American voice, no recording needed:  VOICE: narrator | am_michael"
            "   (also af_heart, af_bella, am_adam, am_fenrir, bm_george ...)")
    return msg


# What an animated (Synfig) scene can be asked to do. Short on purpose: a
# word is only in here once there is a drawing that does it correctly, and an
# action nobody has built is refused rather than quietly swapped for one that
# exists. A character who shrugs because the engine had no word for what the
# script asked is worse than an error, because nobody finds out.
_SYNFIG_ACTIONS = ('idle', 'look', 'walk', 'stop', 'turn', 'point', 'crouch',
                   'stand_up', 'reach', 'pickup', 'react')

CAMERA_MODES = {'auto': 'auto', 'on': 'auto', 'yes': 'auto',
                'off': 'manual', 'manual': 'manual', 'fixed': 'manual',
                'none': 'manual', 'no': 'manual',
                # One framing for the whole video. Not the same thing as
                # `off`: off means the app picks nothing and a [shot] line
                # still works, this means there is only one distance and
                # nothing can ask for another. A channel whose look is a
                # single locked frame wants the second one, and wants it at
                # the top of the script rather than written out a hundred
                # times down it.
                'wide': 'wide', 'locked': 'wide', 'lock': 'wide',
                'still': 'wide', 'onewide': 'wide', 'flat': 'wide'}

# What a move becomes when the camera is locked wide. A lock is about the
# FRAMING, not about stillness - a frame that never moves at all is a
# photograph with a voice over it, which is the thing the lock is meant to
# be protecting the video from. So the travels survive and only the three
# that change how much of the room you can see are stood down: a push and a
# pull are the composition changing, and a hit is a push that happens too
# fast to read as anything else.
CAMERA_CALM = {'push': 'drift', 'pull': 'drift', 'hit': 'drift'}

# Which of the two automatic sounds you want. Objects are the ones people
# change their mind about - an object arriving with a noise is punchy the
# first six times and a tic by the twentieth - so silencing just those is one
# word at the top rather than a hunt through every [pop] line in the script.
# How the camera travels across a beat. Written like [shot] and, like it,
# applying to the ONE line after it - a move belongs to a shot, not to a
# scene. The engine picks a distance for you but never a move: a camera that
# wanders on its own is worse than one that never moves at all.
# Somebody drawing on the picture while they talk. Like [pop] it belongs to
# the ONE shot after it, and like [pop] it lands beside whoever is on screen
# unless you say otherwise.
MARKS = ('circle', 'arrow', 'cross', 'underline', 'box', 'tick', 'scribble')
MARK_WORDS = {n: n for n in MARKS}
MARK_WORDS.update({
    'ring': 'circle', 'round': 'circle', 'loop': 'circle', 'highlight': 'circle',
    'point': 'arrow', 'pointat': 'arrow', 'this': 'arrow',
    'x': 'cross', 'no': 'cross', 'wrong': 'cross',
    'line': 'underline', 'under': 'underline', 'marker': 'underline',
    'square': 'box', 'rect': 'box', 'frame': 'box',
    'check': 'tick', 'yes': 'tick', 'right': 'tick',
    'crossout': 'scribble', 'scratch': 'scribble', 'delete': 'scribble',
})

MOVE_BLURB = {
    'push': "in, slowly, landing on the line. The workhorse",
    'pull': "out. Shows you where you actually are",
    'left': "the frame travels left",
    'right': "the frame travels right",
    'up': "tilts up",
    'down': "tilts down",
    'sweep': "a long pan across. For an establishing shot",
    'drift': "barely moves. Just enough that it is not a photograph",
    'still': "nothing at all. For a card, or a joke that needs stillness",
    'hit': "a punch in on the first frame that settles back. For a line that "
           "lands",
}

MARK_BLURB = {
    'circle': "a ring round it, overshot the way a hand does",
    'arrow': "an arrow comes in from the edge and points at it",
    'cross': "two strokes through it. No",
    'underline': "a highlighter dragged under it",
    'box': "a box round it",
    'tick': "a tick. Yes",
    'scribble': "crossed out, angrily",
}

MOVES = {'still': 'still', 'hold': 'still', 'lock': 'still', 'none': 'still',
         'drift': 'drift', 'slow': 'drift',
         'push': 'push', 'in': 'push', 'zoom': 'push', 'closer': 'push',
         'pull': 'pull', 'out': 'pull', 'back': 'pull', 'reveal': 'pull',
         'left': 'left', 'panleft': 'left',
         'right': 'right', 'panright': 'right',
         'up': 'up', 'tilt': 'up', 'tiltup': 'up',
         'down': 'down', 'tiltdown': 'down',
         'sweep': 'sweep', 'pan': 'sweep', 'across': 'sweep',
         'hit': 'hit', 'punch': 'hit', 'impact': 'hit', 'snap': 'hit',
         'bang': 'hit'}

PACES = {'slow': 0.9, 'normal': 1.0, 'fast': 1.1, 'faster': 1.2, 'quick': 1.1, 'brisk': 1.15}
SOUND_MODES = {'on': 'on', 'yes': 'on', 'all': 'on', 'both': 'on',
               'off': 'off', 'no': 'off', 'none': 'off', 'silent': 'off',
               'quiet': 'off', 'mute': 'off',
               'effects': 'effects', 'fx': 'effects', 'effectsonly': 'effects',
               'objects': 'objects', 'pops': 'objects', 'objectsonly': 'objects'}


def frame_shots(beats, mode='auto'):
    """Decide how close the camera sits for every shot that has people in it.

    The rules are the ones an editor uses without thinking: open a new place
    wide so it reads, come in close when a face changes or a line lands, sit at
    mid the rest of the time, and never cut two close-ups together. A `[shot]`
    line overrides any of it.
    """
    prev_bg, prev_expr, last, since_close = None, {}, 'wide', 9
    if mode == 'wide':
        # CAMERA: wide - there is one distance and that is the end of it.
        #
        # An explicit [shot] is overruled here, which is the one place in this
        # parser where a written line loses. That is the point of the header:
        # a script that has been through six drafts has close-ups scattered
        # through it, and asking somebody to find and delete all of them is
        # asking them to do by hand the thing they just typed one line to
        # avoid. [shots] - several framings inside one line - goes for the
        # same reason, and more obviously: it is a cut, and a locked camera
        # does not cut.
        for b in beats:
            if b.get('shots'):
                b.pop('shots', None)
            if (b.get('chars') and not b.get('diagram')
                    and b.get('bg') not in ('card', 'black')):
                b['shot'] = 'wide'
            elif b.get('shot'):
                b['shot'] = 'wide'
            _m = b.get('move')
            if _m in CAMERA_CALM:
                b['move'] = CAMERA_CALM[_m]
        return beats
    for b in beats:
        if mode == 'manual':
            # CAMERA: off - the app chooses nothing. A shot is wide unless a
            # [shot] line says otherwise, and adding one changes that shot and
            # no other.
            if (b.get('chars') and not b.get('diagram')
                    and b.get('bg') not in ('card', 'black')):
                b.setdefault('shot', 'wide')
            continue
        chars = b.get('chars') or []
        if not chars or b.get('diagram') or b.get('bg') in ('card', 'black'):
            prev_bg = b.get('bg')
            continue
        if not b.get('line') and b.get('dur'):
            # A pause holds the shot it is in - unless the script asked for a
            # different one. This used to overwrite an explicit [shot] without
            # a word, which mattered the moment scripts started being written
            # with no dialogue in them at all: a silent beat is a SHOT, and the
            # only thing that can frame it is the line above it.
            b['shot'] = b.get('shot') or last
            # and it BECOMES the shot we are in. Without this line `last` only
            # ever moved on a spoken beat, so in a script with no dialogue at
            # all - which is most of a creator video - every silent beat fell
            # back to the opening `wide` however many [shot] lines were
            # written above it.
            last = b['shot']
            since_close += 1                 # but it does separate two close-ups
            continue
        if not b.get('shot'):
            new_place = b['bg'] != prev_bg
            moved = any(c[0] in prev_expr and prev_expr[c[0]] != c[3] for c in chars)
            strong = any(c[3] in STRONG_EXPR for c in chars)
            words = len((b.get('line') or '').split())
            if new_place or len(chars) > 2:
                b['shot'] = 'wide'           # let people see where they are
            elif (moved or words <= 7) and strong and since_close >= 2:
                b['shot'] = 'close'
            else:
                b['shot'] = 'mid'
        last = b['shot']
        since_close = 0 if last == 'close' else since_close + 1
        prev_bg = b['bg']
        for c in chars:
            prev_expr[c[0]] = c[3]
    return beats


def parse(text, default_character='SAM'):
    """Parse script text -> (beats, meta). Raises ScriptError with a line number."""
    beats = []
    meta = {'title': None, 'cover': None, 'coverlayout': None,
            'voices': {}, 'captions': None, 'camera': None, 'music': None,
            'style': None, 'format': None, 'transition': None, 'tone': None,
            'sounds': None, 'narrator_body': None, 'pace': 1.0, 'colour': 'paper',
            'director': None, 'movement': None, 'debug': None}
    # tunes come out first, so a MUSIC: line can name one written further down
    import visual_story as _story
    text, visual_events = _story.extract(text, ScriptError)
    tunes, text = extract_tunes(text)
    meta['tunes'] = tunes
    meta['visual_warnings'] = []
    scene = 'living'
    night = False
    look, state = 'day', 'clean'
    diagram = None
    diagram_label = None
    diagram_range = None
    tint_i = 0
    pending_label = None
    pending_cues = []
    # What everybody is holding, and where everybody is looking. Same shape as
    # `builds`: a dict of the ones that differ, plus a default that new
    # arrivals inherit, so one line at the top of a script dresses the whole
    # thing.
    holds, gazes, wears = {}, {}, {}
    default_hold, default_gaze, default_wear = [None], [None], [None]
    # What everybody is DOING, and what the place is doing - see staging.py.
    # Both hold until changed or until the scene changes; a person thrown
    # into the air on one line is still in the air on the next.
    actions, world_fx = {}, {}
    default_action = [None]
    # once a script has written [do] or [world] in a place, the guessing in
    # staging.py stands down there - an empty table then means "nothing"
    do_explicit, world_explicit = [False], [False]
    do_fresh = [False]          # a [do] was written since the last beat
    roles = {}                  # name -> role, from [role]; lasts the whole script
    plate_cur = [None]          # [plate name]: a painted picture behind the cast, until the next scene
    # The phone's furniture, which STAYS UP. A notification that vanished the
    # moment the next line started would need writing again on every beat of
    # the reaction it is supposed to be causing - and the reaction is the shot.
    # It is cleared by [scene] and by writing `off`, and by nothing else.
    social = None
    pending_label_size = None
    pending_shot = None
    pending_props = []
    pending_watch = {}
    pending_carry = {}
    pending_react = []
    pending_synfig = None
    pending_shots = None
    pending_sfx = None
    pending_fx = None
    pending_icon = None
    pending_move = None
    pending_mark = None
    crowd = 0
    trans_marks = []                   # (index of the beat it joins on to, name)
    speakers = []                      # discovery order, for voice assignment
    last_speaker = [None]              # for lines that carry on without a name
    pose = 'stand'
    expr = 'neutral'
    onscreen = True
    nid = [0]
    stage = []                         # who is on screen, left to right
    scene_pose = ['stand']             # default pose for the current location
    poses = {}                         # per-character pose / mood
    exprs = {}
    # What a face defaults to for somebody nobody has said anything about.
    # `[mood] stoned` with no name in front of it sets this as well as the
    # people currently on stage, because "everyone in this video" has to keep
    # meaning that when the fourth character walks on in scene nine.
    default_expr = ['neutral']
    builds = {}                        # per-character build, set by [build]
    default_build = [None]
    card_text = [1.0]                  # CARD TEXT: at the top of the script

    def _csz(kind_):
        """The size word out of this directive's brackets, or the script's
        default. Raises rather than ignoring a word nobody knows - a size that
        silently does nothing is the worst kind of setting."""
        mult, left = card_size(arg, lineno, kind_)
        if left:
            raise ScriptError(
                f"line {lineno}: [{kind_} {left}] - {left!r} is not a text "
                f"size.{did_you_mean(left, CARD_TEXT_NAMES)}\n"
                f"  Sizes: {', '.join(CARD_TEXT_NAMES)}")
        return mult if mult is not None else card_text[0]
    meta['cast'] = {}

    def new_id():
        nid[0] += 10
        return nid[0]

    def chars_for():
        if not onscreen or scene in ('card', 'black', 'anatomy'):
            return []
        names = stage or [default_character.lower()]
        n = len(names)
        if n == 1:
            xs = [_default_x(scene)]
        else:
            # spread them across frame; a big group deliberately overlaps
            span = min(950.0, 300.0 * n)     # inset so the end pair don't clip
            xs = [640 + (i - (n - 1) / 2.0) * (span / (n - 1)) for i in range(n)]
        return [(nm, xs[i], poses.get(nm, scene_pose[0]),
                 exprs.get(nm, default_expr[0]))
                for i, nm in enumerate(names)]

    def _dial_for(table, dflt):
        if not table and not dflt[0]:
            return None
        names = stage or [default_character.lower()]
        out = {nm: table.get(nm, dflt[0]) for nm in names
               if table.get(nm, dflt[0])}
        return out or None

    def holds_for():
        return _dial_for(holds, default_hold)

    def gazes_for():
        return _dial_for(gazes, default_gaze)

    def actions_for():
        d = _dial_for(actions, default_action)
        if d:
            return {k: (list(v) if isinstance(v, list) else [v, None]) for k, v in d.items()}
        return {} if do_explicit[0] else None

    def world_for():
        w = [[k, None, v] for k, v in world_fx.items()]
        return w if (w or world_explicit[0]) else None

    def wears_for():
        return _dial_for(wears, default_wear)

    def builds_for():
        """Only the ones that differ, so a script with no [build] in it adds
        nothing at all to any beat."""
        if not builds and not default_build[0]:
            return None
        names = stage or [default_character.lower()]
        out = {nm: builds.get(nm, default_build[0]) for nm in names
               if builds.get(nm, default_build[0])}
        return out or None

    def join(nm):
        if nm != 'narr' and nm not in stage and onscreen:
            if len(stage) < MAX_ON_STAGE:
                stage.append(nm)

    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#') or line.startswith('//'):
            continue

        # ---- directives -------------------------------------------------
        m = re.match(r'^\[([a-zA-Z]+)([^\]]*)\]\s*(.*)$', line)
        if m:
            kind = m.group(1).lower()
            arg = m.group(2).strip()
            rest = m.group(3).strip()

            if kind == 'scene':
                # A new room is empty. Props persist across a CUT - a new
                # angle must not make the furniture vanish - but they must
                # not follow anybody out of the building, which is what they
                # did on the first script that changed location: a bin and a
                # traffic cone turned up in an office three scenes later.
                pending_props = []
                pending_watch = {}
                pending_carry = {}
                actions.clear()
                default_action[0] = None
                world_fx.clear()
                do_explicit[0] = world_explicit[0] = False
                plate_cur[0] = None
                toks = [t.lower() for t in (arg or rest).split()]
                # A mug picked up in the living room does not come to the
                # beach. [hold] lasts for the conversation it was written in;
                # a new LOCATION (not a lighting or state variant) empties
                # the hands, and the next [hold] line fills them again.
                _loc0 = [t for t in toks if t in SCENES and t not in _var.LIGHT_WORDS]
                if _loc0 and SCENES[_loc0[0]] != scene:
                    holds.clear()
                    default_hold[0] = None
                if not toks:
                    raise ScriptError(f"line {lineno}: [scene] needs a name, "
                                      f"e.g. [scene bedroom night]")
                # A location word, plus any number of variant words. The
                # variants are a separate vocabulary (how it is lit, what
                # happened to it) and are checked first, so a word is only
                # reported as an unknown scene once we know it is not one.
                # 'night' is in SCENES for historical reasons - it used to be
                # a third name for the bedroom. It is a variant word now, so a
                # word that is both is read as the variant: [scene desk night]
                # has to mean the desk after dark, not two locations.
                loc = [t for t in toks if t in SCENES and t not in _var.LIGHT_WORDS]
                named = loc
                look, state, extra = _var.parse([t for t in toks if t not in loc])
                if named:
                    scene = SCENES[named[0]]
                elif look != 'day' or state != 'clean':
                    pass                       # variant only: keep the room
                else:
                    bad = extra[0] if extra else toks[0]
                    # Fifty-nine location names on one line is a wall of text
                    # in front of somebody who has just made a typo. The
                    # suggestion is what they actually need; the rest is a
                    # pointer to where the full list lives.
                    raise ScriptError(
                        f"line {lineno}: unknown scene {bad!r}."
                        f"{did_you_mean(bad, sorted(set(SCENES) | set(_var.words())))}\n"
                        f"  {len(SCENE_SWATCHES)} locations - the full list is in "
                        f"VOCABULARY.md, or point at one in the editor's Look tab.\n"
                        f"  Variants:  {', '.join(_var.LIGHTS + _var.STATES[1:])}")
                if extra:
                    bad = extra[0]
                    raise ScriptError(
                        f"line {lineno}: {bad!r} is not a location or a variant."
                        f"{did_you_mean(bad, sorted(set(SCENES) | set(_var.words())))}")
                night = look == 'night'
                diagram = None
                diagram_label = None
                pose = 'sitbed' if scene == 'bed' else 'stand'
                scene_pose[0] = pose
                poses.clear()
                # A new location is a new shot, and by default there are people
                # in it - so a [scene] change brings the cast back. Which means
                # ORDER MATTERS: [hide] before [scene] is silently undone, and
                # [hide] has to come after the scene line to have any effect.
                onscreen = True
                # The phone's furniture belongs to the shot it went up in.
                # Carrying a notification into the next room is the same bug
                # as carrying the crowd, and it looks worse - a banner that
                # will not go away reads as a rendering fault, not a joke.
                social = None
                # A crowd belongs to a PLACE. Letting it hold across a scene
                # change would march the ward full of volunteers into your
                # kitchen, quietly, and you would only find out on the render.
                # Same rule as [hide]: write [crowd] AFTER the [scene] line.
                crowd = 0

            elif kind == 'diagram':
                toks = (arg + ' ' + rest).split()
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [diagram] needs a name - "
                        f"one of: {', '.join(DIAGRAMS)}")
                name = toks[0].lower()
                if name not in DIAGRAMS:
                    raise ScriptError(
                        f"line {lineno}: unknown diagram {name!r}."
                        f"{did_you_mean(name, DIAGRAMS)}\n"
                        f"  Diagrams: {', '.join(DIAGRAMS)}")
                diagram = name
                # [diagram meter] GRAVITY | 100 | 200 - a label, then where the
                # bar starts and where it ends. Without numbers the meter drains
                # 100 to 5, which is right for WILLPOWER and wrong for anything
                # that is supposed to climb.
                rest_txt = ' '.join(toks[1:])
                parts = [x.strip() for x in rest_txt.split('|')]
                diagram_label = parts[0] or None
                # `body` is the one whose label is not a caption but an
                # instruction. A typo there used to draw a figure with nothing
                # lit on it and no complaint, which looks like the feature is
                # broken rather than like the word is wrong.
                if name == 'body':
                    _w = re.sub(r'[^a-z]', '', (diagram_label or '').lower())
                    if _w not in BODY_PART_NAMES:
                        raise ScriptError(
                            f"line {lineno}: [diagram body] takes the part to "
                            f"light up, not a caption."
                            f"{did_you_mean(_w, list(BODY_PART_NAMES))}\n"
                            f"  Parts: {', '.join(BODY_PART_NAMES)}")
                diagram_range = None
                nums = []
                for x in parts[1:]:
                    x = x.rstrip('%').strip()
                    try:
                        nums.append(float(x))
                    except ValueError:
                        raise ScriptError(
                            f"line {lineno}: [diagram {name}] takes numbers "
                            f"after the label, like\n"
                            f"  [diagram meter] GRAVITY | 100 | 200")
                if nums:
                    if name not in DIAGRAM_NUMBERS:
                        raise ScriptError(
                            f"line {lineno}: [diagram {name}] does not take "
                            f"numbers.\n  The ones that do: "
                            f"{', '.join(DIAGRAM_NUMBERS)}")
                    diagram_range = (nums[0], nums[1] if len(nums) > 1 else nums[0])
                scene = 'anatomy'

            elif kind in ('title', 'card'):
                parts = _split(rest)
                if not parts:
                    raise ScriptError(f"line {lineno}: [{kind}] needs some text")
                beats.append(dict(id=new_id(), bg='card', tint=TINTS[tint_i % len(TINTS)],
                                  title=parts[:2], dur=3.0, chars=[], sfx='boom',
                                  cardtext=_csz(kind), _line=lineno))
                tint_i += 1

            elif kind == 'cue':
                # Everything else in this format happens at the top of a beat.
                # A cue happens on a WORD:
                #
                #   [cue] pressure | pop bang
                #   [cue] 430 | label FOUR HUNDRED AND THIRTY
                #
                # The word is matched in the line that follows. The renderer
                # decides WHEN that word is spoken by reading the voice
                # envelope - the same curve the captions already follow - so
                # the cue lands on the word even when the take pauses first.
                _cp = [x.strip() for x in (rest or arg or '').split('|')]
                if len(_cp) < 2 or not _cp[0] or not _cp[1]:
                    raise ScriptError(
                        f"line {lineno}: [cue] needs a word, then what to "
                        f"do on it: [cue] pressure | pop bang")
                _ck = _cp[1].split(None, 1)
                _k2 = _ck[0].lower()
                _ca = (_ck[1] if len(_ck) > 1 else '').strip()
                if _k2 not in CUE_KINDS:
                    raise ScriptError(
                        f"line {lineno}: [cue] can fire "
                        f"{', '.join(CUE_KINDS)}, not {_k2!r}."
                        f"{did_you_mean(_k2, list(CUE_KINDS))}")
                if _k2 == 'pop':
                    if _ca.lower() not in ICON_WORDS:
                        raise ScriptError(
                            f"line {lineno}: [cue] pop doesn't know {_ca!r}."
                            f"{did_you_mean(_ca.lower(), list(ICON_WORDS))}")
                    _ca = ICON_WORDS[_ca.lower()]
                elif _k2 == 'fx':
                    if _ca.lower() not in _fx.WORDS:
                        raise ScriptError(
                            f"line {lineno}: [cue] fx doesn't know {_ca!r}."
                            f"{did_you_mean(_ca.lower(), list(_fx.WORDS))}")
                    _ca = _fx.WORDS[_ca.lower()]
                elif not _ca:
                    raise ScriptError(
                        f"line {lineno}: [cue] label needs some text")
                pending_cues.append([_cp[0], _k2, _ca])

            elif kind == 'label':
                _lsz = _csz(kind)
                pending_label = rest or arg
                pending_label_size = _lsz

            elif kind == 'shot':
                w = (arg or rest or '').strip().lower()
                s = SHOTS.get(w)
                if not s:
                    raise ScriptError(
                        f"line {lineno}: [shot] takes "
                        f"{', '.join(sorted(set(SHOTS.values())))}, not {w!r}."
                        f"{did_you_mean(w, list(SHOTS))}")
                pending_shot = s

            elif kind == 'shots':
                # Several shots inside ONE line of narration.
                #
                #   [shots] close | wide | close
                #   [shots] close | wide on absorbed | close on mum
                #
                # The line keeps going while the camera moves to whatever the
                # line is now about. That is the whole difference between this
                # and writing three beats: three beats are three sentences,
                # and a sentence is three or four seconds - which is why
                # everything this engine made cut every nine.
                #
                # `on WORD` puts the cut on that word rather than on a share
                # of the clock. The renderer finds the word in the voice
                # itself, so it lands even when the take pauses first.
                _sp = [x.strip() for x in (rest or arg or '').split('|')]
                _sp = [x for x in _sp if x]
                if len(_sp) < 2:
                    raise ScriptError(
                        f"line {lineno}: [shots] needs at least two shots:\n"
                        f"  [shots] close | wide | close\n"
                        f"  [shots] close | wide on absorbed")
                _shots = []
                for _one in _sp:
                    _word = None
                    _m = re.match(r'^(.*?)\s+on\s+(\S+)$', _one, re.I)
                    if _m:
                        _one, _word = _m.group(1).strip(), _m.group(2).strip()
                    _w = _one.lower()
                    _s2 = SHOTS.get(_w)
                    if not _s2:
                        raise ScriptError(
                            f"line {lineno}: [shots] does not know {_one!r}."
                            f"{did_you_mean(_w, list(SHOTS))}")
                    if _s2 in ('far', 'fit'):
                        raise ScriptError(
                            f"line {lineno}: [shots] cannot use {_s2!r} - it "
                            f"changes how the room is PAINTED, and a beat "
                            f"paints its room once.\n  Use wide, mid or close "
                            f"inside [shots]; put {_s2} on its own beat.")
                    _shots.append([_s2, _word])
                pending_shots = _shots

            elif kind == 'prop':
                # Put one of the drawn objects into the room, where it can be
                # moved. These are the same 162 drawings the rooms are
                # furnished with - the difference is only that a prop is
                # drawn live on top of the room instead of painted into it,
                # because the room is a cached bitmap and anything inside it
                # is frozen by construction.
                #
                #   [prop] car | car | 14 | 92 | 26
                #   [prop] wall | fence | 86 | 92 | 34 | front
                #
                #   id | what | x% | y% | size% | optional 'front'
                _pp = [x.strip() for x in (rest or arg or '').split('|')]
                _pp = [x for x in _pp if x != '']
                if len(_pp) < 2:
                    raise ScriptError(
                        f"line {lineno}: [prop] needs a name and an object:\n"
                        f"  [prop] car | car | 14 | 92 | 26\n"
                        f"  Objects: {', '.join(sorted(prop_kinds())[:14])} ...")
                _pid = _pp[0].lower()
                if not re.fullmatch(r'[a-z][a-z0-9_]*', _pid):
                    raise ScriptError(
                        f"line {lineno}: a prop name is a lowercase word, "
                        f"not {_pp[0]!r}")
                _pk = _pp[1].lower()
                if _pk not in prop_kinds():
                    raise ScriptError(
                        f"line {lineno}: no object called {_pp[1]!r}."
                        f"{did_you_mean(_pk, sorted(prop_kinds()))}")
                _pd = dict(id=_pid, kind=_pk, x=50.0, y=90.0, size=20.0,
                           z=35.0, front=False, anims=[])
                for _f, _v in zip(('x', 'y', 'size'), _pp[2:5]):
                    try:
                        _pd[_f] = float(_v)
                    except ValueError:
                        raise ScriptError(
                            f"line {lineno}: [prop] {_f} is a percentage, "
                            f"not {_v!r}")
                if len(_pp) > 5:
                    # Depth. A number puts it anywhere; the two words are
                    # kept because they read better and are what most
                    # scripts actually want.
                    _dw = _pp[5].lower()
                    if _dw == 'front':
                        _pd['z'] = 75.0
                    elif _dw == 'behind':
                        _pd['z'] = 35.0
                    else:
                        try:
                            _pd['z'] = float(_dw)
                        except ValueError:
                            raise ScriptError(
                                f"line {lineno}: the last part of [prop] is "
                                f"a depth - 'behind', 'front', or a number "
                                f"from 0 to 100 where the cast is about 50 "
                                f"- not {_pp[5]!r}")
                        if not 0.0 <= _pd['z'] <= 100.0:
                            raise ScriptError(
                                f"line {lineno}: [prop] depth runs 0 to 100, "
                                f"not {_pd['z']:g}")
                    _pd['front'] = _pd['z'] >= 56.0
                pending_props = [p for p in pending_props if p['id'] != _pid]
                pending_props.append(_pd)

            elif kind == 'watch':
                # Who is looking at what.
                #
                #   [watch] sam car
                #   [watch] sam off
                #
                # A person in a room where something is happening looks at
                # the thing that is happening. It outranks looking at
                # whoever is speaking, because when a car is coming at you
                # you are not watching the person narrating it.
                _wt = (rest or arg or '').split()
                if len(_wt) != 2:
                    raise ScriptError(
                        f"line {lineno}: [watch] needs a person and a thing:\n"
                        f"  [watch] sam car\n  [watch] sam off")
                _who, _what = _wt[0].lower(), _wt[1].lower()
                if _what in ('off', 'none', 'away'):
                    pending_watch.pop(_who, None)
                else:
                    if not any(p['id'] == _what for p in pending_props):
                        raise ScriptError(
                            f"line {lineno}: nothing called {_wt[1]!r} is in "
                            f"this scene - put it there with [prop] first.")
                    pending_watch[_who] = _what

            elif kind == 'screen':
                # What is ON a screen. The reference videos cut to a phone
                # several times a minute, and this engine could not draw one
                # with anything readable on it.
                #
                #   [screen] ph | PART 7 OF 7 | 41:02 | play
                #   [screen] ph | 3 MISSED CALLS | phone
                #
                # `play` turns the top into a video with a play triangle,
                # which is most of what that shot ever is.
                _sc = [x.strip() for x in (rest or arg or '').split('|')]
                _sc = [x for x in _sc if x != '']
                if len(_sc) < 2:
                    raise ScriptError(
                        f"line {lineno}: [screen] needs a prop and a line:\n"
                        f"  [screen] ph | PART 7 OF 7 | 41:02 | play")
                _sid = _sc[0].lower()
                _target = next((p for p in pending_props
                                if p['id'] == _sid), None)
                if _target is None:
                    raise ScriptError(
                        f"line {lineno}: nothing called {_sc[0]!r} is in this "
                        f"scene - put it there with [prop] first.")
                # Trailing words that are settings rather than content.
                # A screen is a landscape screen unless the script says the
                # word `phone`, because the tall one cannot share a frame
                # with a person at any size worth reading.
                _tail = _sc[1:]
                _play, _shape = False, 'wide'
                while _tail:
                    _k = _tail[-1].lower()
                    if _k in ('play', 'playing', 'video'):
                        _play, _tail = True, _tail[:-1]
                    elif _k in ('phone', 'portrait', 'tall'):
                        _shape, _tail = 'phone', _tail[:-1]
                    elif _k in ('wide', 'monitor', 'landscape', 'tv'):
                        _shape, _tail = 'wide', _tail[:-1]
                    else:
                        break
                _lines = _tail
                if len(_lines) > 6:
                    raise ScriptError(
                        f"line {lineno}: [screen] holds six lines at most - "
                        f"more than that and none of them can be read.")
                _target['lines'] = _lines
                _target['playing'] = _play
                _target['shape'] = _shape

            elif kind == 'synfig':
                # An animated scene, rendered by Synfig instead of drawn
                # frame by frame. Written as actions with times or word cues:
                #
                #   [synfig] walk 0 until 2.4 | crouch on down | reach print
                #
                # Deliberately the same grammar as [react] - somebody, doing
                # something, at a moment - because that is the only grammar
                # this format has ever needed and a second one would be a
                # second thing to learn for no gain.
                _acts, _props = [], []
                for _piece in rest.split('|'):
                    _b = _piece.split()
                    if not _b:
                        continue
                    _act = _b[0].lower()
                    _one = {'action': _act}
                    _i = 1
                    while _i < len(_b):
                        _w = _b[_i].lower()
                        if _w == 'on' and _i + 1 < len(_b):
                            _one['on_word'] = _b[_i + 1]
                            _i += 2
                        elif _w == 'until' and _i + 1 < len(_b):
                            _one['until'] = float(_b[_i + 1])
                            _i += 2
                        elif _w in ('hold', 'depth', 'lean') and _i + 1 < len(_b):
                            _one[_w] = float(_b[_i + 1])
                            _i += 2
                        elif _w in ('to', 'face') and _i + 1 < len(_b):
                            _one['to' if _w == 'to' else 'face'] = _b[_i + 1]
                            _i += 2
                        else:
                            try:
                                _one['at'] = float(_w)
                            except ValueError:
                                _one['target'] = _b[_i]
                                if _b[_i] not in [p['name'] for p in _props]:
                                    # Within a crouched arm's reach by
                                    # default. Further than this and the
                                    # hand cannot arrive on it, which the
                                    # builder refuses rather than fudges.
                                    _props.append({'name': _b[_i], 'x': 0.72})
                            _i += 1
                    if 'at' not in _one and 'on_word' not in _one:
                        _one['at'] = 0.0
                    _acts.append(_one)
                if not _acts:
                    raise ScriptError(
                        f"line {lineno}: [synfig] needs at least one action.\n"
                        f"  [synfig] walk 0 until 2.4 | crouch 2.8 | "
                        f"reach footprint on bigger\n"
                        f"  Actions: {', '.join(sorted(_SYNFIG_ACTIONS))}")
                for _one in _acts:
                    if _one['action'] not in _SYNFIG_ACTIONS:
                        raise ScriptError(
                            f"line {lineno}: [synfig] has no action "
                            f"{_one['action']!r}.\n"
                            f"  Supported: {', '.join(sorted(_SYNFIG_ACTIONS))}"
                            f"{did_you_mean(_one['action'], list(_SYNFIG_ACTIONS))}")
                pending_synfig = dict(camera='wide', move='still',
                                      characters=[{'name': 'sam',
                                                   'view': 'front'}],
                                      props=_props, actions=_acts)
            elif kind == 'react':
                # Change what somebody is doing, partway through a line.
                #
                #   [react] sam jawdrop shock on hits
                #   [react] sam collapse dead 1.4
                #
                # Pose and mood are otherwise facts about a whole beat,
                # which meant a person could watch a car hit a wall without
                # ever responding to it.
                _rt = (rest or arg or '').replace('|', ' ').split()
                if len(_rt) < 3:
                    raise ScriptError(
                        f"line {lineno}: [react] needs a person, a pose, a "
                        f"mood and when:\n"
                        f"  [react] sam jawdrop shock on hits\n"
                        f"  [react] sam collapse dead 1.4")
                _rwho, _rpose, _rmood = (_rt[0].lower(), _rt[1].lower(),
                                         _rt[2].lower())
                if _rpose not in POSES and _rpose not in POSE_ALIASES:
                    raise ScriptError(
                        f"line {lineno}: [react] does not know the pose "
                        f"{_rt[1]!r}.{did_you_mean(_rpose, POSES)}")
                _rpose = _rpose if _rpose in POSES else POSE_ALIASES[_rpose]
                if _rmood not in EXPRS and _rmood not in EXPR_ALIASES:
                    raise ScriptError(
                        f"line {lineno}: [react] does not know the mood "
                        f"{_rt[2]!r}.{did_you_mean(_rmood, EXPRS)}")
                _rmood = _rmood if _rmood in EXPRS else EXPR_ALIASES[_rmood]
                _rest = ' '.join(_rt[3:]).strip()
                _rm = re.match(r'^on\s+(\S+)$', _rest, re.I)
                if _rm:
                    _rwhen = _rm.group(1)
                elif _rest:
                    try:
                        _rwhen = float(_rest)
                    except ValueError:
                        raise ScriptError(
                            f"line {lineno}: [react] ends with 'on WORD' or "
                            f"a number of seconds, not {_rest!r}")
                else:
                    _rwhen = 0.0
                pending_react.append([_rwho, _rpose, _rmood, _rwhen])

            elif kind == 'carry':
                # Who is holding what. The prop rides in whichever hand the
                # pose publishes, so it survives a change of pose - the same
                # reason a phone survives standing, sitting and running.
                #
                #   [carry] sam crate
                #   [carry] sam down
                _ct = (rest or arg or '').split()
                if len(_ct) != 2:
                    raise ScriptError(
                        f"line {lineno}: [carry] needs a person and a thing:\n"
                        f"  [carry] sam crate\n  [carry] sam down")
                _who, _what = _ct[0].lower(), _ct[1].lower()
                if _what in ('down', 'off', 'none', 'drop'):
                    pending_carry.pop(_who, None)
                else:
                    if not any(p['id'] == _what for p in pending_props):
                        raise ScriptError(
                            f"line {lineno}: nothing called {_ct[1]!r} is in "
                            f"this scene - put it there with [prop] first.")
                    pending_carry[_who] = _what

            elif kind == 'anim':
                # Move something already in the room.
                #
                #   [anim] car | x | 72 | on crashed
                #   [anim] car | rot | -22 | on crashed | 0.35
                #
                #   id | field | target | optional 'on WORD' | optional seconds
                _ap = [x.strip() for x in (rest or arg or '').split('|')]
                _ap = [x for x in _ap if x != '']
                if len(_ap) < 3:
                    raise ScriptError(
                        f"line {lineno}: [anim] needs a prop, a field and a "
                        f"target:\n  [anim] car | x | 72 | on crashed\n"
                        f"  Fields: {', '.join(PROP_FIELDS)}")
                _aid, _af = _ap[0].lower(), _ap[1].lower()
                if not any(p['id'] == _aid for p in pending_props):
                    raise ScriptError(
                        f"line {lineno}: nothing called {_ap[0]!r} is in this "
                        f"scene yet - put it there with [prop] first.")
                if _af not in PROP_FIELDS:
                    raise ScriptError(
                        f"line {lineno}: [anim] cannot change {_ap[1]!r}."
                        f"{did_you_mean(_af, list(PROP_FIELDS))}")
                try:
                    _at = float(_ap[2])
                except ValueError:
                    raise ScriptError(
                        f"line {lineno}: [anim] target is a number, not "
                        f"{_ap[2]!r}")
                _when, _over, _how = 0.0, None, 'glide'
                for _extra in _ap[3:]:
                    _m = re.match(r'^on\s+(\S+)$', _extra, re.I)
                    if _m:
                        _when = _m.group(1)
                    elif _extra.lower() in MOTION_STYLES:
                        # HOW it moves, not where it ends up. The default is
                        # the old slow-in-slow-out, so nothing already
                        # written changes; the others are arrival, constant
                        # speed, impact, and thrown.
                        _how = _extra.lower()
                    else:
                        try:
                            _over = float(_extra)
                        except ValueError:
                            raise ScriptError(
                                f"line {lineno}: [anim] takes 'on WORD', a "
                                f"number of seconds, or one of "
                                f"{', '.join(MOTION_STYLES)} - not "
                                f"{_extra!r}."
                                f"{did_you_mean(_extra.lower(), list(MOTION_STYLES))}")
                for _p in pending_props:
                    if _p['id'] == _aid:
                        _p['anims'].append(
                            dict(field=_af, to=_at, at=_when, over=_over,
                                 how=_how))

            elif kind == 'list':
                parts = _split(rest)
                if len(parts) < 2:
                    raise ScriptError(
                        f"line {lineno}: [list] needs a heading and at least one item, "
                        f"e.g. [list] WHAT SLIPS | Reaction time | Memory")
                items = parts[1:][:7]
                # over a painted plate the list sits on the picture, washed
                # (like a diagram does); otherwise on the black card
                beats.append(dict(id=new_id(), bg=(scene if plate_cur[0] else 'black'), chars=[],
                                  plate=plate_cur[0],
                                  listtitle=parts[0], list=items,
                                  listcol=(240, 150, 110), _line=lineno,
                                  cardtext=_csz(kind),
                                  dur=max(4.0, 1.1 * len(items) + 1.6)))

            elif kind == 'note':
                if not rest:
                    raise ScriptError(f"line {lineno}: [note] needs some text")
                beats.append(dict(id=new_id(), bg='card', tint=(40, 40, 52),
                                  note=rest, dur=4.0, chars=[],
                                  cardtext=_csz(kind), _line=lineno))

            elif kind == 'end':
                parts = _split(rest)
                if not parts:
                    raise ScriptError(f"line {lineno}: [end] needs some text")
                beats.append(dict(id=new_id(), bg='card', tint=(44, 60, 96),
                                  endcard=parts[:2], dur=3.2, chars=[], sfx='ding',
                                  cardtext=_csz(kind), _line=lineno))

            elif kind == 'pause':
                # A beat of silence HOLDS THE PICTURE. This used to cut to
                # black, which is a different thing entirely - a hard cut to
                # black reads as a scene break or a broken file, and a script
                # with five thoughtful pauses in it came out looking like the
                # video kept dropping out. Write [pause black] when you
                # actually want the cut.
                # the seconds and the word can arrive in either half, so both
                # [pause black] 1.0 and [pause] black 1.0 mean the same thing
                whole = ((arg or '') + ' ' + (rest or '')).lower()
                dark = 'black' in whole
                digits = re.sub(r'[^0-9.]', '', whole)
                # `black` is a word this directive knows, so it is not a guess
                # and must not be treated as one. Checking `whole` instead of
                # what is left after `black` meant plain `[pause black]` - the
                # spelling the documentation gives - was refused, which stopped
                # scripts that had rendered perfectly well for weeks.
                unknown = whole.replace('black', '').strip()
                if unknown and not digits:
                    # "[pause] soon" used to become a 1.0 second pause without
                    # a word said about it. Every other unknown word in this
                    # parser is an error; this one was silently guessing.
                    raise ScriptError(
                        f"line {lineno}: [pause] wants a number of seconds, "
                        f"not {unknown!r} - write [pause] 1.5")
                try:
                    secs = float(digits or 1.0)
                except ValueError:
                    raise ScriptError(f"line {lineno}: [pause] needs a number of seconds")
                if dark:
                    beats.append(dict(id=new_id(), bg='black', chars=[], dur=secs,
                                      _line=lineno))
                else:
                    b = dict(id=new_id(), bg=scene, chars=chars_for(),
                             builds=builds_for(), holds=holds_for(), actions=actions_for(), world=world_for(), plate=plate_cur[0],
                             gazes=gazes_for(), garbs=wears_for(),
                             dur=secs, _line=lineno)
                    if social:
                        b['social'] = dict(social)
                    if pending_label:
                        b['label'] = pending_label
                        if pending_label_size:
                            b['labeltext'] = pending_label_size
                        pending_label = pending_label_size = None
                    if pending_fx:
                        b['fx'], b['fxat'], b['fxquiet'] = pending_fx
                        pending_fx = None
                    if look != 'day':
                        b['look'] = look
                    if state != 'clean':
                        b['state'] = state
                    if crowd:
                        b['crowd'] = crowd
                    if night:
                        b['night'] = True
                        if scene == 'desk':
                            b['glow'] = [(0.30, 0.55, 0.26, (150, 200, 240), 60)]
                        elif scene == 'bed':
                            b['glow'] = [(0.84, 0.20, 0.34, (150, 170, 230), 62)]
                    if scene == 'card':
                        b['tint'] = TINTS[tint_i % len(TINTS)]
                    if diagram:
                        b['diagram'] = diagram
                        if diagram_label:
                            b['diagramlabel'] = diagram_label
                    if pending_shot:
                        b['shot'] = pending_shot
                        pending_shot = None
                    if pending_react:
                        # Reactions belong to the beat they were written before,
                        # and to that beat only - a flinch does not persist.
                        b['react'] = [list(r) for r in pending_react]
                        pending_react = []
                    if pending_synfig:
                        b['synfig'] = pending_synfig
                        pending_synfig = None
                    if pending_watch:
                        b['watch'] = dict(pending_watch)
                    if pending_carry:
                        b['carry'] = dict(pending_carry)
                    if pending_props:
                        # Props survive until something replaces them, the way a
                        # room does - a cut to a new angle must not empty the
                        # room, which is most of what continuity is.
                        b['props'] = [dict(p, anims=list(p['anims']))
                                      for p in pending_props]
                        for _p in pending_props:
                            _p['anims'] = []
                    if pending_shots:
                        # The first of the list is also the beat's plain `shot`, so
                        # everything that has only ever known about one - the
                        # background paint, the checker, the editor preview - goes on
                        # working without knowing this exists.
                        b['shots'] = [list(x) for x in pending_shots]
                        b['shot'] = pending_shots[0][0]
                        pending_shots = None
                    if pending_move:
                        b['move'] = pending_move
                        pending_move = None
                    beats.append(b)

            elif kind == 'sfx':
                pending_sfx = (rest or arg).strip().lower() or 'whoosh'

            elif kind in ('pop', 'object', 'icon'):
                # [pop burger] / [pop clock left] / [pop bang top]
                # An object that appears beside the character for ONE beat, the
                # same way [fx] does - a burger that stays on screen for the
                # rest of the video is a sticker, not a point.
                toks = (rest or arg).strip().lower().split()
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [pop] needs an object, like [pop burger]\n"
                        f"  Objects: {', '.join(ICONS)}")
                nm = ICON_WORDS.get(toks[0])
                if not nm:
                    raise ScriptError(
                        f"line {lineno}: unknown object {toks[0]!r}."
                        f"{did_you_mean(toks[0], sorted(ICON_WORDS))}\n"
                        f"  Objects: {', '.join(ICONS)}")
                # No side written means the renderer picks one - whichever
                # side of the frame the person is not standing on, and a
                # slightly different landing every beat. Defaulting to 'right'
                # here is what put every object in the video in one spot.
                at = ''
                hush = False
                for w in toks[1:]:
                    if w in ('left', 'right', 'top', 'above', 'over'):
                        at = 'top' if w in ('above', 'over') else w
                    elif w in ('quiet', 'silent', 'mute', 'nosound'):
                        hush = True
                    else:
                        raise ScriptError(
                            f"line {lineno}: [pop] takes a side after the object "
                            f"- left, right or above - and `quiet` to land it "
                            f"without a sound. Not {w!r}")
                pending_icon = (nm, at, hush)

            elif kind in ('chart', 'graph'):
                # [chart bars] Calories a day | Real food 2100 | Processed 2600
                # The kind comes first, then a title, then "label number" pairs.
                # Numbers on the end of each label so a writer never has to
                # remember which side of a separator the value goes on.
                toks = (arg or '').strip().lower().split()
                kindname = toks[0] if toks else ''
                if kindname not in CHARTS:
                    raise ScriptError(
                        f"line {lineno}: unknown chart {kindname or '(none)'!r}."
                        f"{did_you_mean(kindname, sorted(CHARTS))}\n"
                        f"  Charts: {', '.join(sorted(CHARTS))}")
                parts = [x.strip() for x in rest.split('|') if x.strip()]
                if not parts:
                    raise ScriptError(
                        f"line {lineno}: [chart {kindname}] needs a title and "
                        f"some values, like\n"
                        f"  [chart bars] Calories a day | Real 2100 | Boxed 2600")
                ctitle, items = parts[0], []
                for pr in parts[1:]:
                    # The number may carry a unit - `18%`, `£40`, `23.4°`,
                    # `48,500` - because those are the numbers people actually
                    # want on a chart, and refusing them sent perfectly good
                    # scripts back with an error about a full stop. The charts
                    # draw a bare figure, so the unit moves into the label
                    # where it still reads: "TILT TOWARD ONE SIDE (%)  18".
                    m2 = re.match(
                        r'^(.*?)[\s:=]+([£$€]?)\s*(-?[0-9][0-9,]*(?:\.[0-9]+)?)'
                        r'\s*(%|°|[a-zA-Z]{1,3})?$', pr)
                    if not m2:
                        # `steps` is the one shape that draws no value - it is
                        # A to B to C, and there is no number in that. Asking
                        # for one anyway would be the app inventing paperwork.
                        if kindname == 'steps':
                            items.append([pr, float(len(items))])
                            continue
                        raise ScriptError(
                            f"line {lineno}: {pr!r} needs a number on the end, "
                            f"like 'Real food 2100'")
                    _lab = m2.group(1).strip()
                    _unit = (m2.group(2) or '') + (m2.group(4) or '')
                    if _unit:
                        _lab = '%s (%s)' % (_lab, _unit)
                    items.append([_lab, float(m2.group(3).replace(',', ''))])
                if not items:
                    raise ScriptError(
                        f"line {lineno}: [chart {kindname}] needs at least one "
                        f"value after the title")
                if len(items) > 8:
                    raise ScriptError(
                        f"line {lineno}: {len(items)} values - eight is the most "
                        f"that fits on screen")
                beats.append(dict(id=new_id(), bg='card',
                                  tint=TINTS[tint_i % len(TINTS)],
                                  chart=kindname, charttitle=ctitle,
                                  chartitems=items, chars=[], _line=lineno))
                tint_i += 1

            elif kind in ('fx', 'effect'):
                # An effect belongs to ONE beat, unlike a scene, which holds
                # until it is changed. Fire that stays lit for the rest of the
                # video because somebody wrote it once is not what anybody
                # means; write it again on the next line to keep it going.
                toks = (rest or arg).strip().lower().split()
                word = toks[0] if toks else ''
                got = _fx.parse(word)
                if not got:
                    raise ScriptError(
                        f"line {lineno}: unknown effect {word or '(none)'!r}."
                        f"{did_you_mean(word, sorted(_fx.WORDS))}\n"
                        f"  Effects: {', '.join(_fx.EFFECTS[1:])}")
                # An effect can be told where to happen. Left alone it lands
                # next to whoever is on screen, in a spot that is different
                # every time - see effects.place().
                where, hush = [], False
                for w in toks[1:]:
                    if w in _fx.SPOTS:
                        where.append(w)
                    elif w in ('quiet', 'silent', 'mute', 'nosound'):
                        hush = True
                    else:
                        raise ScriptError(
                            f"line {lineno}: [fx] takes a place after the "
                            f"effect - left, right, middle, high or low - and "
                            f"`quiet` to draw it without a sound. Not {w!r}")
                pending_fx = None if got == 'none' else (got, tuple(where), hush)

            elif kind in ('crowd', 'extras', 'people'):
                word = (rest or arg).strip().lower()
                if word in ('off', 'none', 'no', 'empty', 'clear', ''):
                    crowd = 0
                else:
                    try:
                        crowd = int(word)
                    except ValueError:
                        raise ScriptError(
                            f"line {lineno}: [crowd] takes a number of people, "
                            f"or `off`. Not {word!r}\n"
                            f"  [crowd] 20   fills the place behind the cast\n"
                            f"  [crowd] off  empties it again")
                    if not 0 <= crowd <= MAX_CROWD:
                        raise ScriptError(
                            f"line {lineno}: [crowd] {crowd} - between 0 and "
                            f"{MAX_CROWD}. Past that they are drawing on top "
                            f"of each other and you cannot tell.")
                # It holds until the location changes, because a crowd is part
                # of the place rather than part of the shot.

            elif kind in ('mark', 'draw', 'annotate'):
                toks = (rest or arg).strip().lower().split()
                nm = MARK_WORDS.get(toks[0] if toks else '')
                if not nm:
                    raise ScriptError(
                        f"line {lineno}: unknown mark "
                        f"{(toks[0] if toks else '(none)')!r}."
                        f"{did_you_mean(toks[0] if toks else '', sorted(MARK_WORDS))}\n"
                        f"  Marks: {', '.join(MARKS)}")
                at = ''
                for w in toks[1:]:
                    if w in ('left', 'right', 'top', 'above', 'over'):
                        at = 'top' if w in ('above', 'over') else w
                    else:
                        raise ScriptError(
                            f"line {lineno}: [mark] takes a side after the "
                            f"shape - left, right or above - not {w!r}")
                pending_mark = (nm, at)

            elif kind in ('move', 'cam', 'camera'):
                word = (rest or arg).strip().lower().replace(' ', '')
                got = MOVES.get(word)
                if not got:
                    raise ScriptError(
                        f"line {lineno}: unknown camera move {word or '(none)'!r}."
                        f"{did_you_mean(word, sorted(MOVES))}\n"
                        f"  Moves: {', '.join(sorted(set(MOVES.values())))}")
                pending_move = got

            elif kind in ('trans', 'transition'):
                # Like [fx], this belongs to the ONE shot after it: a
                # transition is a join, and there is only one join here.
                word = (rest or arg).strip().lower()
                got = _tr.parse(word)
                if not got:
                    raise ScriptError(
                        f"line {lineno}: unknown transition {word!r}."
                        f"{did_you_mean(word, sorted(_tr.WORDS))}\n"
                        f"  Transitions: {', '.join(_tr.TRANSITIONS)}")
                # Beats are built in a dozen different places in this loop, so
                # rather than another `pending_` that every one of them has to
                # remember, note WHICH beat this join belongs to - the next one
                # to be appended - and hand it out at the end.
                trans_marks.append((len(beats), got))

            elif kind == 'captions':
                val = CAPTION_MODES.get((rest or arg).strip().lower())
                if not val:
                    raise ScriptError(
                        f"line {lineno}: [captions] takes on, pop, off or none "
                        f"(pop = big word-by-word captions, off = drop the "
                        f"narrator bar but keep speech bubbles, none = no "
                        f"dialogue text at all)")
                beats.append(dict(id=new_id(), _captions=val))

            elif kind in ('bars', 'bar'):
                # Held in MUSIC, not seconds. The tune's tempo is known, so a
                # cut on a bar line lands on the beat instead of near it -
                # which is the whole difference between a music video and
                # pictures on a timer.
                txt = (rest or arg).strip()
                try:
                    n = float(txt or 1)
                except ValueError:
                    raise ScriptError(f"line {lineno}: [bars] wants a number "
                                      f"of bars, not {txt!r}")
                if not 0.25 <= n <= 64:
                    raise ScriptError(f"line {lineno}: [bars] {n:g} is outside "
                                      f"a quarter of a bar to 64 bars")
                # It carries every dial a spoken beat does. [bars] predates
                # the costume, the held object and the gaze, and a music-only
                # video - which is the one kind of video this directive exists
                # for - was the one place they all silently stopped working.
                b = dict(id=new_id(), bg=scene, chars=chars_for(),
                         builds=builds_for(), holds=holds_for(), actions=actions_for(), world=world_for(), plate=plate_cur[0],
                         gazes=gazes_for(), garbs=wears_for(),
                         _silent=True, _bars=n, _line=lineno)
                if social:
                    b['social'] = dict(social)
                if pending_shot:
                    b['shot'] = pending_shot
                    pending_shot = None
                if pending_react:
                    # Reactions belong to the beat they were written before,
                    # and to that beat only - a flinch does not persist.
                    b['react'] = [list(r) for r in pending_react]
                    pending_react = []
                if pending_watch:
                    b['watch'] = dict(pending_watch)
                if pending_carry:
                    b['carry'] = dict(pending_carry)
                if pending_props:
                    # Props survive until something replaces them, the way a
                    # room does - a cut to a new angle must not empty the
                    # room, which is most of what continuity is.
                    b['props'] = [dict(p, anims=list(p['anims']))
                                  for p in pending_props]
                    for _p in pending_props:
                        _p['anims'] = []
                if pending_shots:
                    # The first of the list is also the beat's plain `shot`, so
                    # everything that has only ever known about one - the
                    # background paint, the checker, the editor preview - goes on
                    # working without knowing this exists.
                    b['shots'] = [list(x) for x in pending_shots]
                    b['shot'] = pending_shots[0][0]
                    pending_shots = None
                if pending_move:
                    b['move'] = pending_move
                    pending_move = None
                # A silent shot takes a [label] exactly like a spoken line
                # does. Without this a video with no dialogue has no way to
                # caption itself at all, which is most of the point of one.
                if pending_label:
                    b['label'] = pending_label
                    if pending_label_size:
                        b['labeltext'] = pending_label_size
                    pending_label = pending_label_size = None
                if pending_fx:
                    b['fx'], b['fxat'], b['fxquiet'] = pending_fx
                    pending_fx = None
                if pending_icon:
                    b['icon'], b['iconat'], b['iconquiet'] = pending_icon
                    pending_icon = None
                if look != 'day':
                    b['look'] = look
                if state != 'clean':
                    b['state'] = state
                if crowd:
                    b['crowd'] = crowd
                if night:
                    b['night'] = True
                beats.append(b)

            elif kind == 'music':
                beats.append(dict(id=new_id(),
                                  _music=music_choice((rest or arg),
                                                      f"line {lineno}", tunes)))

            elif kind == 'act':
                bits = (rest or arg).lower().replace(',', ' ').split()
                if len(bits) not in (2, 3):
                    raise ScriptError(f"line {lineno}: [act] needs character pose optional-mood")
                nm, pv = bits[:2]
                if nm not in (stage or [default_character.lower()]):
                    raise ScriptError(f"line {lineno}: [act] {nm!r} is not on stage")
                pp = pose_of(pv)
                if not pp:
                    raise ScriptError(f"line {lineno}: unknown action pose {pv!r}")
                poses[nm] = pp
                if len(bits) == 3:
                    ee = expr_of(bits[2])
                    if not ee:
                        raise ScriptError(f"line {lineno}: unknown action mood {bits[2]!r}")
                    exprs[nm] = ee

            elif kind in ('stage', 'cast', 'group'):
                # A pipe too, because every other list in this format uses one
                # (CAST, COVER, [list]) and writing `[stage] sam | mia` is the
                # obvious thing to do. Without it the pipe parsed as a person:
                # you got a third character called "|" standing between them.
                names = [n.strip().lower()
                         for n in re.split(r'[,\s|]+', (rest or arg))
                         if n.strip()]
                if len(names) > MAX_ON_STAGE:
                    raise ScriptError(
                        f"line {lineno}: {len(names)} characters on stage - "
                        f"{MAX_ON_STAGE} is the most that fits")
                stage[:] = names
                onscreen = True

            elif kind in ('build', 'builds', 'shape', 'muscle'):
                # The same shape as [mood], and for the same reason: CAST
                # describes somebody for a whole video, and the one thing a
                # training video is ABOUT is a person who does not stay the
                # same shape. Without this the before and the after have to be
                # two different characters, which is not the story.
                #
                #   [build] buff               everyone on stage, from here on
                #   [build] dan buff           one of them
                #   [build] dan buff, rob huge
                toks = [t for t in re.split(r'[,\s|]+', (rest or arg))
                        if t.strip()]
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [build] needs a build.\n"
                        f"  [build] buff          everyone on screen\n"
                        f"  [build] dan buff      just that one\n"
                        f"  Builds: {', '.join(BUILD_NAMES)}")
                who = None
                for tok in toks:
                    t = tok.lower().strip()
                    bv = BUILDS.get(t)
                    if bv:
                        if who:
                            builds[who] = bv
                        else:
                            default_build[0] = bv
                            for nm in (stage or [default_character.lower()]):
                                builds[nm] = bv
                        who = None
                    elif t in meta['cast'] or t in speakers or t in stage:
                        who = t
                    else:
                        raise ScriptError(
                            f"line {lineno}: [build] does not know {tok!r} - "
                            f"it is not a build and nobody in this script is "
                            f"called that."
                            f"{did_you_mean(t, list(BUILDS) + list(meta['cast']))}"
                            f"\n  Builds: {', '.join(BUILD_NAMES)}")
                if who:
                    raise ScriptError(
                        f"line {lineno}: [build] names {who!r} but does not "
                        f"say what shape. Write  [build] {who} buff")

            elif kind in ('mood', 'moods', 'face', 'faces'):
                # The one thing (mood) on a line could never do: put a face on
                # somebody who is not speaking.
                #
                # A mood on a NARRATOR line goes to the narrator's body and
                # nowhere else, and a mood on a character's line goes to that
                # character - which is right, and which leaves no way at all to
                # say "everybody in this shot looks like this". In a video where
                # the whole cast is meant to share a face that is not a small
                # gap, it is the whole job.
                #
                #   [mood] stoned              everyone on stage, right now
                #   [mood] agnes stoned        one of them
                #   [mood] agnes stoned, tom happy
                #
                # It holds until it is changed, the same way a spoken (mood)
                # does, so one line at the top of a script dresses the whole
                # thing.
                toks = [t for t in re.split(r'[,\s|]+', (rest or arg))
                        if t.strip()]
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [mood] needs a mood.\n"
                        f"  [mood] stoned            everyone on screen\n"
                        f"  [mood] agnes stoned      just that one\n"
                        f"  Moods: {', '.join(EXPRS)}")
                who = None
                for tok in toks:
                    t = tok.lower().strip()
                    e = expr_of(t)
                    if e:
                        # A mood with nobody named in front of it goes to
                        # everyone who is up there AND becomes the default for
                        # anybody who walks on later. Setting only the people
                        # currently on stage would mean [mood] stoned wore off
                        # every time the cast changed, which is not what
                        # anybody typing it means.
                        if who:
                            exprs[who] = e
                        else:
                            default_expr[0] = e
                            for nm in (stage or [default_character.lower()]):
                                exprs[nm] = e
                        who = None
                    elif t in meta['cast'] or t in speakers or t in stage:
                        who = t
                    else:
                        raise ScriptError(
                            f"line {lineno}: [mood] does not know {tok!r} - it "
                            f"is not a mood and nobody in this script is called "
                            f"that.{did_you_mean(t, list(EXPRS) + list(EXPR_ALIASES) + list(meta['cast']))}"
                            f"\n  Moods: {', '.join(EXPRS)}")
                if who:
                    raise ScriptError(
                        f"line {lineno}: [mood] names {who!r} but does not say "
                        f"what face to put on them. Write  [mood] {who} stoned")

            elif kind in ('wear', 'garb', 'costume', 'outfit', 'fit'):
                # CAST dresses somebody for a whole video. This changes what
                # they are wearing part way through it, which is the same
                # reason [build] exists - and a video whose entire subject is
                # three outfits on one person cannot be written without it.
                #
                #   [wear] knight            everyone on stage, from here on
                #   [wear] sam knight        one of them
                #   [wear] sam king, jo monk
                #   [wear] off               their own clothes again
                toks = [t for t in re.split(r'[,\s|]+', (rest or arg))
                        if t.strip()]
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [wear] needs a costume.\n"
                        f"  [wear] knight         everyone on screen\n"
                        f"  [wear] sam knight     just that one\n"
                        f"  [wear] off            their own clothes again\n"
                        f"  Costumes: {', '.join(GARB_NAMES)}")
                who = None
                for tok in toks:
                    t = tok.lower().strip()
                    if t in ('off', 'none', 'own', 'normal', 'plain'):
                        if who:
                            wears[who] = None
                        else:
                            default_wear[0] = None
                            wears.clear()
                        who = None
                        continue
                    gv = GARB.get(t)
                    if gv:
                        if who:
                            wears[who] = gv
                        else:
                            default_wear[0] = gv
                            for nm in (stage or [default_character.lower()]):
                                wears[nm] = gv
                        who = None
                    elif t in meta['cast'] or t in speakers or t in stage:
                        who = t
                    else:
                        raise ScriptError(
                            f"line {lineno}: [wear] does not know {tok!r} - it "
                            f"is not a costume and nobody in this script is "
                            f"called that."
                            f"{did_you_mean(t, list(GARB) + list(meta['cast']))}"
                            f"\n  Costumes: {', '.join(GARB_NAMES)}")
                if who:
                    raise ScriptError(
                        f"line {lineno}: [wear] names {who!r} but does not say "
                        f"what to put on them. Write  [wear] {who} knight")

            elif kind in ('hold', 'holding', 'carrying'):
                # A phone is not a pose - see HOLDS. This is the directive that
                # says who has one, and it holds until it is changed, so a
                # character does not put their phone down between two lines of
                # the same conversation.
                #
                #   [hold] phone            everyone on stage, from here on
                #   [hold] sam phone        one of them
                #   [hold] sam phone, jo cup
                #   [hold] none             hands empty again
                toks = [t for t in re.split(r'[,\s|]+', (rest or arg))
                        if t.strip()]
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [hold] needs something to hold.\n"
                        f"  [hold] phone          everyone on screen\n"
                        f"  [hold] sam phone      just that one\n"
                        f"  [hold] none           hands empty\n"
                        f"  Objects: {', '.join(HOLD_NAMES)}")
                who = None
                for tok in toks:
                    t = tok.lower().strip()
                    if t in ('none', 'off', 'nothing', 'empty'):
                        if who:
                            holds[who] = None
                        else:
                            default_hold[0] = None
                            holds.clear()
                        who = None
                        continue
                    hv = HOLDS.get(t)
                    if hv:
                        if who:
                            holds[who] = hv
                        else:
                            default_hold[0] = hv
                            for nm in (stage or [default_character.lower()]):
                                holds[nm] = hv
                        who = None
                    elif t in meta['cast'] or t in speakers or t in stage:
                        who = t
                    else:
                        raise ScriptError(
                            f"line {lineno}: [hold] does not know {tok!r} - it "
                            f"is not an object and nobody in this script is "
                            f"called that."
                            f"{did_you_mean(t, list(HOLDS) + list(meta['cast']))}"
                            f"\n  Objects: {', '.join(HOLD_NAMES)}")
                if who:
                    raise ScriptError(
                        f"line {lineno}: [hold] names {who!r} but does not say "
                        f"what to put in their hand. Write  [hold] {who} phone")

            elif kind in ('do', 'doing', 'acting', 'motion'):
                # What somebody DOES for the whole line, as opposed to a pose
                # (a shape) or a [react] (a flinch on one word). Holds until
                # changed or the scene changes. See staging.py for the list;
                # a script that never writes this gets it staged from the
                # narration anyway.
                #
                #   [do] hang            everyone on stage
                #   [do] sam tumble      one of them
                #   [do] off             back to their poses
                # ([action] belongs to the interaction board - see
                # visual_story - and [act] sets a pose, so this is [do].)
                import staging as _stg
                do_explicit[0] = True
                do_fresh[0] = True
                toks = [t for t in re.split(r'[,\s|]+', (rest or arg))
                        if t.strip()]
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [do] needs an action.\n"
                        f"  [do] hang          everyone on screen\n"
                        f"  [do] sam tumble    just that one\n"
                        f"  [do] off           back to their poses\n"
                        f"  Actions: {', '.join(_stg.ACTION_NAMES)}")
                who = None
                last_to = []          # who the last action went to, for a chain
                for tok in toks:
                    t = tok.lower().strip()
                    if '@' in t:
                        # a chain: the next action starts ON a word of the line
                        #   [do] sam bed_pale bed_purple@purple
                        _an, _cw = t.split('@', 1)
                        _av2 = _stg.action_of(_an)
                        if not _av2 or not _cw or not last_to:
                            raise ScriptError(
                                f"line {lineno}: [do] chain {tok!r} needs an "
                                f"action before it and a word after the @:\n"
                                f"  [do] sam bed_pale bed_purple@purple")
                        for _nm in last_to:
                            _cur = actions.get(_nm)
                            _ch = list(_cur) if isinstance(_cur, list) else [_cur, None]
                            actions[_nm] = _ch + [_av2, _cw]
                        continue
                    av = _stg.action_of(t)
                    if av == 'off':
                        if who:
                            actions[who] = None
                        else:
                            default_action[0] = None
                            actions.clear()
                        who = None
                        continue
                    if av:
                        if who:
                            actions[who] = av
                            last_to = [who]
                        else:
                            default_action[0] = av
                            last_to = list(stage or [default_character.lower()])
                            for nm in last_to:
                                actions[nm] = av
                        who = None
                    elif t in meta['cast'] or t in speakers or t in stage:
                        who = t
                    else:
                        raise ScriptError(
                            f"line {lineno}: [do] does not know {tok!r} - "
                            f"it is not an action and nobody in this script "
                            f"is called that."
                            f"{did_you_mean(t, _stg.ACTION_NAMES + list(meta['cast']))}"
                            f"\n  Actions: {', '.join(_stg.ACTION_NAMES)}")
                if who:
                    raise ScriptError(
                        f"line {lineno}: [do] names {who!r} but does not "
                        f"say what they do. Write  [do] {who} hang")

            elif kind in ('role', 'roles', 'cast_as'):
                # Who is who, so the narration can be staged by role:
                #   [role] lena nurse, mary kid, sam you
                # "the nurse tapes the line in" then finds lena. `you` (or
                # hero, patient) is the person the narrator means by "you";
                # without it, that is the first on stage. A role lasts the
                # whole script. [role] off forgets them all.
                import sets as _sets
                toks = [t for t in re.split(r'[,\s|]+', (rest or arg)) if t.strip()]
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [role] needs names and roles.\n"
                        f"  [role] lena nurse, mary kid, sam you\n"
                        f"  Roles: {', '.join(sorted(set(_sets.ROLE_WORDS.values())))}")
                if len(toks) == 1 and toks[0].lower() in ('off', 'none', 'clear'):
                    roles.clear()
                else:
                    if len(toks) % 2:
                        raise ScriptError(
                            f"line {lineno}: [role] wants pairs - a name, then a role: "
                            f"[role] lena nurse, mary kid")
                    for nm, rw in zip(toks[::2], toks[1::2]):
                        nm = nm.lower()
                        r = _sets.role_of(rw) or rw.lower()
                        if nm not in meta['cast'] and nm not in speakers and nm not in stage:
                            raise ScriptError(
                                f"line {lineno}: [role] names {nm!r} but nobody in this "
                                f"script is called that.{did_you_mean(nm, list(meta['cast']))}")
                        roles[nm] = r

            elif kind in ('world', 'weather'):
                # What the PLACE does: things fly east, the wind, a wall of
                # water, the ground lurching. Holds until the scene changes
                # or `off`. A number after the word is its strength.
                #
                #   [world] fly              everything loose leaves, fast
                #   [world] wind 0.5         a lighter version
                #   [world] fly, dark        two at once
                #   [world] off
                import staging as _stg
                world_explicit[0] = True
                toks = [t for t in re.split(r'[,\s|]+', (rest or arg))
                        if t.strip()]
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [world] needs an effect.\n"
                        f"  Effects: {', '.join(_stg.WORLD_NAMES)}")
                last = None
                for tok in toks:
                    t = tok.lower().strip()
                    if last and re.fullmatch(r'[0-9.]+', t):
                        world_fx[last] = max(0.1, min(3.0, float(t)))
                        continue
                    wv = _stg.world_of(t)
                    if wv == 'off':
                        world_fx.clear()
                        last = None
                        continue
                    if not wv:
                        raise ScriptError(
                            f"line {lineno}: [world] does not know {tok!r}."
                            f"{did_you_mean(t, _stg.WORLD_NAMES)}\n"
                            f"  Effects: {', '.join(_stg.WORLD_NAMES)}")
                    world_fx[wv] = 1.0
                    last = wv

            elif kind in ('look', 'gaze', 'looking'):
                # Where the eyes go. The smallest directive in the format and
                # one of the most useful: a character holding a phone while
                # staring down the lens is a mannequin, and this is the one
                # word that fixes it.
                #
                #   [look] phone            everyone on stage
                #   [look] sam camera       one of them
                #   [look] off              straight ahead again
                toks = [t for t in re.split(r'[,\s|]+', (rest or arg))
                        if t.strip()]
                if not toks:
                    raise ScriptError(
                        f"line {lineno}: [look] needs a direction.\n"
                        f"  [look] phone          everyone on screen\n"
                        f"  [look] sam camera     just that one\n"
                        f"  Directions: {', '.join(GAZE_NAMES)}")
                who = None
                for tok in toks:
                    t = tok.lower().strip()
                    # 'off' means away in this directive and nothing else could
                    # sensibly be meant by it, so it is handled before the
                    # table rather than as a clear
                    if t in ('ahead', 'front', 'nowhere', 'clear'):
                        if who:
                            gazes[who] = None
                        else:
                            default_gaze[0] = None
                            gazes.clear()
                        who = None
                        continue
                    gv = GAZES.get(t)
                    if gv:
                        if who:
                            gazes[who] = gv
                        else:
                            default_gaze[0] = gv
                            for nm in (stage or [default_character.lower()]):
                                gazes[nm] = gv
                        who = None
                    elif t in meta['cast'] or t in speakers or t in stage:
                        who = t
                    else:
                        raise ScriptError(
                            f"line {lineno}: [look] does not know {tok!r} - it "
                            f"is not a direction and nobody in this script is "
                            f"called that."
                            f"{did_you_mean(t, list(GAZES) + list(meta['cast']))}"
                            f"\n  Directions: {', '.join(GAZE_NAMES)}")
                if who:
                    raise ScriptError(
                        f"line {lineno}: [look] names {who!r} but does not say "
                        f"where. Write  [look] {who} phone")

            elif kind in SOCIAL_KINDS:
                # The phone's own furniture. It goes up on a beat of its own -
                # the interruption IS the shot - and then STAYS up over the
                # reaction, until the scene changes or somebody writes `off`.
                sk = SOCIAL_KINDS[kind]
                whole = ((arg or '') + ' ' + (rest or '')).strip()
                if whole.lower() in ('off', 'none', 'clear', 'gone'):
                    social = None
                    continue
                parts = _split(rest) or ([arg] if arg else [])
                if not parts or not parts[0]:
                    raise ScriptError(
                        f"line {lineno}: [{kind}] needs "
                        f"{SOCIAL_SHAPE[sk]}\n  {SOCIAL_EXAMPLE[sk]}\n"
                        f"  Write  [{kind}] off  to take it down again.")
                social = dict(kind=sk, a=parts[0][:60],
                              b=(parts[1] if len(parts) > 1 else '')[:200],
                              c=(parts[2] if len(parts) > 2 else '')[:12])
                # and its own beat, so the thing arriving is a moment rather
                # than something that was already there when we cut
                b = dict(id=new_id(), bg=scene, chars=chars_for(),
                         builds=builds_for(), holds=holds_for(), actions=actions_for(), world=world_for(), plate=plate_cur[0],
                         gazes=gazes_for(), garbs=wears_for(),
                         social=dict(social),
                         _silent=True, _line=lineno)
                # A [shot] written above this line belongs to it. Without
                # these two the framing was silently dropped on exactly the
                # beats a creator script frames most carefully - the one the
                # notification lands on, and the pause after it.
                if pending_shot:
                    b['shot'] = pending_shot
                    pending_shot = None
                if pending_react:
                    # Reactions belong to the beat they were written before,
                    # and to that beat only - a flinch does not persist.
                    b['react'] = [list(r) for r in pending_react]
                    pending_react = []
                if pending_watch:
                    b['watch'] = dict(pending_watch)
                if pending_carry:
                    b['carry'] = dict(pending_carry)
                if pending_props:
                    # Props survive until something replaces them, the way a
                    # room does - a cut to a new angle must not empty the
                    # room, which is most of what continuity is.
                    b['props'] = [dict(p, anims=list(p['anims']))
                                  for p in pending_props]
                    for _p in pending_props:
                        _p['anims'] = []
                if pending_shots:
                    # The first of the list is also the beat's plain `shot`, so
                    # everything that has only ever known about one - the
                    # background paint, the checker, the editor preview - goes on
                    # working without knowing this exists.
                    b['shots'] = [list(x) for x in pending_shots]
                    b['shot'] = pending_shots[0][0]
                    pending_shots = None
                if pending_move:
                    b['move'] = pending_move
                    pending_move = None
                if look != 'day':
                    b['look'] = look
                if state != 'clean':
                    b['state'] = state
                if night:
                    b['night'] = True
                if crowd:
                    b['crowd'] = crowd
                beats.append(b)

            elif kind in ('plate', 'backdrop', 'painting'):
                # A painted picture behind the cast - made in AI Cartoon Lab
                # (or any image) and saved as plates\<name>.png. The people,
                # their actions, the world effects, captions and pops are
                # drawn on top of it exactly as on a drawn room. Holds until
                # the next [scene] or [plate off]. Write the [scene] first:
                # it still gives the shot its ground line and its mood.
                nm = (rest or arg).strip().lower()
                if not nm:
                    raise ScriptError(f"line {lineno}: [plate] needs a name, like [plate niagara] for plates\\niagara.png")
                if nm in ('off', 'none', 'clear'):
                    plate_cur[0] = None
                else:
                    nm = re.sub(r'\.(png|jpg|jpeg|webp)$', '', nm)
                    if not re.fullmatch(r'[a-z0-9_\-]+', nm):
                        raise ScriptError(f"line {lineno}: a plate name is letters, digits, - and _ only: {nm!r}")
                    plate_cur[0] = nm

            elif kind in ('hide', 'offscreen'):
                onscreen = False

            elif kind in ('show', 'onscreen'):
                onscreen = True

            else:
                known = ["scene", "diagram", "title", "card", "label", "list",
                         "note", "end", "pause", "sfx", "fx", "pop", "chart", "music",
                         "bars", "captions", "stage", "shot", "hide", "show",
                         "mood", "build", "hold", "look", "wear", "trans",
                         "move", "crowd", "mark", "do", "world", "plate", "role",
                         "notification", "message", "comment", "counter"]
                raise ScriptError(
                    f"line {lineno}: unknown directive [{kind}]."
                    f"{did_you_mean(kind, known)}\n"
                    f"  Known directives: {', '.join(known)}")
            continue

        # ---- metadata ---------------------------------------------------
        mm = re.match(
            r'^(TITLE|COVER LAYOUT|COVER|VOICE|CAPTIONS|CAST|STYLE|FORMAT'
            r'|CAMERA|MUSIC|TRANSITIONS?|SOUNDS?|TONE|PACE|SPEED|COLOU?R|LOOK'
            # Two words, and it has to be, because `NARRATOR:` on its own is
            # a line of narration - the most common line in the whole format.
            r'|NARRATOR\s+BODY|NARRATED\s+BY|CARD\s+TEXT'
            r'|DIRECTOR|MOVEMENT|DEBUG|PLATES)\s*:\s*(.*)$',
            line, re.I)
        if mm:
            key = re.sub(r'\s+', ' ', mm.group(1).upper())
            val = mm.group(2).strip()
            if key == 'CARD TEXT':
                # The default size for every card in the script, and for the
                # headings on charts and diagrams too. A card can still say
                # its own - [title small] beats this.
                w = val.strip().lower()
                if w not in CARD_TEXT:
                    raise ScriptError(
                        f"line {lineno}: CARD TEXT takes "
                        f"{', '.join(CARD_TEXT_NAMES)}, not {val!r}."
                        f"{did_you_mean(w, CARD_TEXT_NAMES)}")
                card_text[0] = CARD_TEXT[w]
                meta['cardtext'] = card_text[0]
                continue
            if key in ('NARRATOR BODY', 'NARRATED BY'):
                # Which character the narrator is. Before this line existed the
                # engine guessed - whoever happened to be alone on screen
                # mouthed the narration, so the same voice came out of a
                # different face every time the staging changed, and out of
                # nobody at all as soon as two people were up there.
                v = val.strip().lower()
                if v in NARRATOR_NAMES:
                    raise ScriptError(
                        f"line {lineno}: NARRATOR BODY names one of your "
                        f"characters, not the narrator.\n"
                        f"  NARRATOR BODY: {default_character.lower()}")
                if not v or not re.fullmatch(r'[a-z][a-z0-9_-]*', v):
                    raise ScriptError(
                        f"line {lineno}: NARRATOR BODY takes one character "
                        f"name, e.g.\n"
                        f"  NARRATOR BODY: {default_character.lower()}\n"
                        f"  That character mouths every narrator line whenever "
                        f"they are on screen; nobody else ever does.")
                meta['narrator_body'] = v
            elif key == 'CAST':
                bits = _split(val)
                if not bits:
                    raise ScriptError(
                        f"line {lineno}: CAST needs a name, e.g.\n"
                        f"  CAST: mia | skirt | long | blond | glasses")
                nm = bits[0].lower()
                if nm in NARRATOR_NAMES:
                    # the narrator is a voice, not a body. Someone else is on
                    # screen while they talk, and describing the narrator
                    # produces a line that can never change a single pixel.
                    raise ScriptError(
                        f"line {lineno}: the narrator is a voice, not somebody "
                        f"on screen.\n"
                        f"  Give the voice a face instead - describe a real "
                        f"character and say that character is the narrator:\n"
                        f"    CAST: {default_character.lower()} | "
                        f"{' | '.join(b.strip() for b in bits[1:]) or 'heavy | long'}\n"
                        f"    NARRATOR BODY: {default_character.lower()}\n"
                        f"  Then {default_character.lower()} mouths every "
                        f"narrator line whenever they are on screen, and "
                        f"nobody else ever does.")
                # `look` in this function is the LIGHTING - day, night,
                # candle - and it is read much further down as
                # `if look != 'day': b['look'] = look`. Reusing the name here
                # for a character's appearance overwrote it with a dict, and
                # from that line on every beat carried a dict where the
                # renderer expected a word. It surfaced as `unhashable type:
                # dict` deep inside the background cache, about as far from
                # the cause as it is possible to get.
                _clook = cast_apply(
                    meta['cast'].get(nm) or cast_look(nm), bits[1:],
                    where=f"line {lineno}: ")
                meta['cast'][nm] = _clook
            elif key == 'STYLE':
                v = val.strip().lower()
                if v in REMOVED_STYLES:
                    raise ScriptError(
                        f"line {lineno}: the {v!r} style was retired - its scripts render with "
                        f"`STYLE: inkline` now (ink on paper, drawn as vectors).")
                if v not in [n for n, _ in STYLES]:
                    raise ScriptError(
                        f"line {lineno}: STYLE takes "
                        f"{' or '.join(n for n, _ in STYLES)}, not {val!r}")
                meta['style'] = v
            elif key == 'TONE':
                # How seriously the picture takes itself. `normal` is the
                # look this channel was built for; `doc` holds the body
                # still, slows the camera, thins the line and pulls the
                # colour toward grey. Nothing else changes - same poses, same
                # places, same renderer - and a script that never writes this
                # line is untouched by all of it.
                v = val.strip().lower()
                if v not in TONE_NAMES:
                    raise ScriptError(
                        f"line {lineno}: TONE takes "
                        f"{' or '.join(TONE_NAMES)}, not {val!r}."
                        f"{did_you_mean(v, list(TONE_NAMES))}")
                meta['tone'] = v
            elif key == 'FORMAT':
                v = FORMAT_ALIASES.get(val.strip().lower().replace(' ', ''))
                if not v:
                    raise ScriptError(
                        f"line {lineno}: FORMAT takes "
                        f"{', '.join(n for n, _ in FORMATS)} "
                        f"(or wide / phone / vertical), not {val!r}")
                meta['format'] = v
            elif key == 'CAMERA':
                v = CAMERA_MODES.get(val.strip().lower())
                if not v:
                    raise ScriptError(
                        f"line {lineno}: CAMERA takes auto, off or wide.\n"
                        f"  auto  the app picks wide, mid or close per shot\n"
                        f"  off   every shot stays wide unless a [shot] line "
                        f"says otherwise\n"
                        f"  wide  every shot is wide and nothing can change "
                        f"it. [move] still works")
                meta['camera'] = v

            elif key in ('COLOUR', 'COLOR', 'LOOK'):
                # COLOUR: vivid - a sky, greener ground, brighter fills and a
                # saturation lift on the inkline look. `paper` is the muted
                # default.
                w = val.strip().lower()
                if w not in ('vivid', 'paper', 'muted', 'default'):
                    raise ScriptError(f"line {lineno}: COLOUR takes vivid or paper")
                meta['colour'] = 'vivid' if w == 'vivid' else 'paper'

            elif key in ('PACE', 'SPEED'):
                # PACE: 1.1  - or fast / faster / slow / normal. How quickly
                # the voices talk, on top of each line's own mood. 1.0 is the
                # voice as recorded; 1.1 is the difference between a reader
                # and a presenter; past 1.25 the words start to run together.
                w = val.strip().lower()
                v = PACES.get(w)
                if v is None:
                    try:
                        v = float(w.rstrip('x'))
                    except ValueError:
                        raise ScriptError(
                            f"line {lineno}: PACE takes a number like 1.1, or "
                            f"{', '.join(PACES)}")
                if not 0.7 <= v <= 1.4:
                    raise ScriptError(f"line {lineno}: PACE {v} is outside 0.7 - 1.4")
                meta['pace'] = v

            elif key.startswith('SOUND'):
                v = SOUND_MODES.get(val.strip().lower())
                if not v:
                    raise ScriptError(
                        f"line {lineno}: SOUNDS takes on, off, effects or "
                        f"objects\n"
                        f"  on      = effects and objects both make a noise "
                        f"(the default)\n"
                        f"  effects = only [fx] does; objects arrive silently\n"
                        f"  objects = only [pop] does\n"
                        f"  off     = neither")
                meta['sounds'] = v

            elif key.startswith('TRANSITION'):
                # One word here and every change of location gets it, which is
                # what somebody means by "put transitions in my video". A
                # [trans] line still overrides it for one shot.
                v = _tr.parse(val)
                if not v:
                    raise ScriptError(
                        f"line {lineno}: unknown transition {val!r}."
                        f"{did_you_mean(val.strip().lower(), sorted(_tr.WORDS))}\n"
                        f"  Transitions: {', '.join(_tr.TRANSITIONS)}")
                meta['transition'] = v

            elif key == 'CAPTIONS':
                v = CAPTION_MODES.get(val.strip().lower())
                if not v:
                    raise ScriptError(
                        f"line {lineno}: CAPTIONS takes on, pop, off or none")
                meta['captions'] = v

            elif key == 'PLATES':
                # PLATES: toothache_3d   -> the pictures come from plates\toothache_3d\
                # (the same script, painted in another look)
                sub = re.sub(r'[^A-Za-z0-9_\-]+', '', val.strip())
                meta['plates'] = sub
                os.environ['VM_PLATE_SUB'] = sub

            elif key == 'MUSIC':
                meta['music'] = music_choice(val, f"line {lineno}", tunes)

            elif key == 'DIRECTOR':
                # The visual director: off unless a script asks for it, so
                # every existing script renders exactly what it rendered
                # before. `DIRECTOR: on` and every beat gets a timeline
                # built from what its narration is doing.
                w = val.strip().lower()
                if w not in ('on', 'off', 'yes', 'no', 'true', 'false'):
                    raise ScriptError(
                        f"line {lineno}: DIRECTOR is on or off, not {val!r}")
                meta['director'] = w in ('on', 'yes', 'true')
            elif key == 'MOVEMENT':
                # Whether a character MOVES between poses or cuts between
                # them. Off unless a script asks, for the usual reason: a
                # cut and a move are different pictures on six frames of
                # every reaction, and every video already made would change.
                #
                # On, a beat's [react] lines stop being a list of
                # replacements and become a list of keyframes: the body
                # travels to each one, and each new pose starts its own
                # performance from the moment it was called for rather than
                # inheriting a clock that has already run out.
                w = val.strip().lower()
                if w not in ('on', 'off', 'yes', 'no', 'true', 'false'):
                    raise ScriptError(
                        f"line {lineno}: MOVEMENT is on or off, not {val!r}\n"
                        f"  on   characters move between poses\n"
                        f"  off  they cut, which is what they have always done")
                meta['movement'] = w in ('on', 'yes', 'true')
            elif key == 'DEBUG':
                # The timeline overlay. Separate from DIRECTOR on purpose -
                # you want to see what the events ARE at least as often as
                # you want to see them drawn.
                w = val.strip().lower()
                if w not in ('on', 'off', 'yes', 'no', 'true', 'false'):
                    raise ScriptError(
                        f"line {lineno}: DEBUG is on or off, not {val!r}")
                meta['debug'] = w in ('on', 'yes', 'true')
            elif key == 'TITLE':
                meta['title'] = val
            elif key == 'COVER LAYOUT':
                meta['coverlayout'] = val.strip()

            elif key == 'COVER':
                meta['cover'] = _split(val)
            else:
                bits = _split(val)
                if len(bits) >= 2:
                    meta['voices'][bits[0].lower()] = bits[1]
            continue

        # ---- dialogue ---------------------------------------------------
        # `(.*)` not `(.+)`: a name, a mood, a colon and NOTHING is a person
        # on screen saying nothing. It is what everybody tries first when they
        # want a silent shot, and refusing it sent people to typing a full stop
        # as the line - which the model then spends nine seconds saying.
        dm = re.match(r'^([A-Za-z][A-Za-z0-9 _\'-]{0,28})\s*(\(([^)]*)\))?\s*:\s*(.*)$', line)
        if not dm and last_speaker[0] and not line.startswith('['):
            # No name on the front: the same person is still talking. Retyping
            # the speaker on every line is the most common thing anyone does
            # in this format, and it is pure friction.
            dm = re.match(r'^()()()(.+)$', line)
            dm = _Cont(last_speaker[0], line.strip())
        if not dm:
            hint = ""
            if line.startswith('['):
                kind = re.sub(r'[^a-z].*$', '', line[1:].lower())
                hint = did_you_mean(kind, [d[0].strip('[]').split()[0]
                                           for d in DIRECTIVES])
            raise ScriptError(
                f"line {lineno}: don't know what this is:\n    {raw.rstrip()}\n"
                f"  Dialogue looks like   NARRATOR: some words\n"
                f"  Directives look like  [scene bedroom]{hint}")

        who = dm.group(1).strip()
        direction = (dm.group(3) or '').strip()
        said = dm.group(4).strip()
        last_speaker[0] = who

        key = who.lower()
        is_narr = key in NARRATOR_NAMES
        speaker = 'narr' if is_narr else key
        # Somebody who only ever appears silently is not a SPEAKER, and asking
        # you to record a voice for a character who never says anything would
        # refuse a perfectly good music video. They still walk on screen.
        if said.strip() and speaker not in speakers:
            speakers.append(speaker)
        join(speaker)

        # Acting and speaking are independent. A lone visible subject can
        # follow narration directions without acquiring the narrator's voice.
        acting_targets = _solo(stage, default_character, meta['narrator_body'])
        mood_targets = None
        if is_narr and direction and not acting_targets:
            visible = [c[0] for c in chars_for()]
            if len(visible) == 1:
                acting_targets = visible
            elif visible:
                # Several people up there and the narrator gives a direction.
                # The one the line NAMES acts it; failing that the first name
                # in [stage] - the subject of the scene - takes the pose, and
                # the mood goes to everyone, because a room reacts together.
                # (It used to go to nobody, with a warning on every line.)
                named = [nm for nm in visible if re.search(r'\b' + re.escape(nm) + r'\b', said, re.I)]
                acting_targets = named[:1] if named else visible[:1]
                mood_targets = visible if not named else named[:1]
        if direction:
            for tok in re.split(r'[,\s]+', direction):
                t = tok.lower().strip()
                if not t:
                    continue
                if t.startswith('pose:'):
                    t2 = pose_of(t[5:])
                    if not t2:
                        raise ScriptError(
                            f"line {lineno}: unknown pose {t[5:]!r}."
                            f"{did_you_mean(t[5:], list(POSES) + list(POSE_ALIASES))}"
                            f"\n  Poses: {', '.join(POSES)}")
                    pose = t2
                    for nm in ([speaker] if not is_narr else acting_targets):
                        poses[nm] = t2
                # A bare word is a MOOD. `panic` and `wired` are both a mood and
                # a pose, and this used to hand them to the pose branch - so
                # (panic) silently set the pose and left the face on whatever it
                # was three lines ago. The documented rule, and the one people
                # expect, is the other way round: bare is the mood, `pose:panic`
                # is the pose.
                elif expr_of(t):
                    expr = expr_of(t)
                    for nm in ([speaker] if not is_narr else (mood_targets or acting_targets)):
                        exprs[nm] = expr
                elif pose_of(t):
                    pose = pose_of(t)
                    # a family sits down together; a slump is one person's
                    group = mood_targets if (mood_targets and pose in ('sit', 'sitbed', 'sitforward', 'stand', 'watchshow')) else None
                    for nm in ([speaker] if not is_narr else (group or acting_targets)):
                        poses[nm] = pose
                else:
                    raise ScriptError(
                        f"line {lineno}: don't recognise ({t})."
                        f"{did_you_mean(t, list(EXPRS) + list(POSES) + list(EXPR_ALIASES) + list(POSE_ALIASES))}"
                        f"\n  Moods: {', '.join(EXPRS)}"
                        f"\n  Poses: {', '.join(POSES)}")
        elif not is_narr and said.strip():
            low = said.lower()
            for words, e in MOOD_HINTS:
                if any(w in low for w in words):
                    expr = e
                    exprs[speaker] = e
                    break

        # Nothing said: the mood and the pose are the whole point of the beat,
        # so it carries no speaker and no line and the narration step passes
        # straight over it. Its length comes from the music, set once the whole
        # script is read and the tune is known.
        if not said.strip():
            b = dict(id=new_id(), bg=scene, chars=chars_for(),
                     builds=builds_for(), holds=holds_for(), actions=actions_for(), world=world_for(), plate=plate_cur[0],
                     gazes=gazes_for(), garbs=wears_for(),
                     _silent=True, _line=lineno)
        else:
            b = dict(id=new_id(), bg=scene, speaker=speaker, line=said,
                     chars=chars_for(), builds=builds_for(),
                     holds=holds_for(), actions=actions_for(), world=world_for(), plate=plate_cur[0], gazes=gazes_for(),
                     garbs=wears_for(), _line=lineno)
        if social:
            b['social'] = dict(social)
        if roles:
            b['roles'] = dict(roles)
        if do_fresh[0]:
            b['_do_fresh'] = True
            do_fresh[0] = False
        if look != 'day':
            b['look'] = look
        if state != 'clean':
            b['state'] = state
        if crowd:
            b['crowd'] = crowd
        if night:
            b['night'] = True
            if scene == 'desk':
                b['glow'] = [(0.30, 0.55, 0.26, (150, 200, 240), 60)]
            elif scene == 'bed':
                b['glow'] = [(0.84, 0.20, 0.34, (150, 170, 230), 62)]
        if scene == 'card':
            b['tint'] = TINTS[tint_i % len(TINTS)]
        if diagram:
            b['diagram'] = diagram
            if diagram_label:
                b['diagramlabel'] = diagram_label
            if diagram_range:
                b['meter'] = diagram_range
        # Cues land on the SPOKEN beat and nowhere else - a cue needs a line
        # to find its word in, so there is one place for this and this is it.
        if pending_cues:
            b['cues'] = [list(c) for c in pending_cues]
            pending_cues = []
        if pending_label:
            b['label'] = pending_label
            if pending_label_size:
                b['labeltext'] = pending_label_size
            pending_label = pending_label_size = None
        if pending_shot:
            b['shot'] = pending_shot
            pending_shot = None
        if pending_react:
            # Reactions belong to the beat they were written before,
            # and to that beat only - a flinch does not persist.
            b['react'] = [list(r) for r in pending_react]
            pending_react = []
        if pending_synfig:
            b['synfig'] = pending_synfig
            pending_synfig = None
        if pending_watch:
            b['watch'] = dict(pending_watch)
        if pending_carry:
            b['carry'] = dict(pending_carry)
        if pending_props:
            # Props survive until something replaces them, the way a
            # room does - a cut to a new angle must not empty the
            # room, which is most of what continuity is.
            b['props'] = [dict(p, anims=list(p['anims']))
                          for p in pending_props]
            for _p in pending_props:
                _p['anims'] = []
        if pending_shots:
            # The first of the list is also the beat's plain `shot`, so
            # everything that has only ever known about one - the
            # background paint, the checker, the editor preview - goes on
            # working without knowing this exists.
            b['shots'] = [list(x) for x in pending_shots]
            b['shot'] = pending_shots[0][0]
            pending_shots = None
        if pending_move:
            b['move'] = pending_move
            pending_move = None
        if pending_mark:
            b['mark'], b['markat'] = pending_mark
            pending_mark = None
        if pending_sfx:
            b['sfx'] = pending_sfx
            pending_sfx = None
        if pending_fx:
            b['fx'], b['fxat'], b['fxquiet'] = pending_fx
            pending_fx = None
        if pending_icon:
            b['icon'], b['iconat'], b['iconquiet'] = pending_icon
            pending_icon = None
        beats.append(b)

    if not beats:
        raise ScriptError("the script is empty - add at least one line like\n"
                          "  NARRATOR: Hello there.")

    # ---- staging --------------------------------------------------------
    # What everybody does while the line is spoken, read off the narration
    # for every beat the script did not direct by hand. Inkline only: the
    # other engines have no actions to draw and would trip on the inserts.
    if meta.get('style') == 'inkline':
        import staging as _stg
        _stg.direct(beats)

    # ---- transitions ----------------------------------------------------
    # A TRANSITION: line means "every time we go somewhere else, join it like
    # this". It fires on a change of place - a different room, a card, a
    # different light or state - and never between two lines in the same room,
    # because there is no join there to dress.
    _dflt = meta.get('transition')
    if _dflt and _dflt != 'cut':
        _was = None
        for _i, _b in enumerate(beats):
            if _b.get('bg') is None:            # a settings beat, not a shot
                continue
            _now = (_b.get('bg'), _b.get('look'), _b.get('state'),
                    _b.get('tint'))
            if _was is not None and _now != _was:
                _b.setdefault('trans', _dflt)
            _was = _now
    # A written [trans] beats the default, and beats it even when the default
    # already put one there - so it goes on last.
    for _i, _name in trans_marks:
        if 0 <= _i < len(beats):
            beats[_i]['trans'] = _name
    # Nothing to arrive from on the first shot of the video.
    if beats:
        beats[0].pop('trans', None)
    # A video with nothing spoken in it is a real thing to want - characters
    # moving to music. It is only a mistake when there is no music either,
    # because then there is nothing at all on the soundtrack.
    if not any(b.get('line') for b in beats):
        if (meta.get('music') or 'synth') == 'off':
            raise ScriptError(
                "this script has nothing spoken and no music, so the video "
                "would be silent.\n  Either give somebody a line, or put "
                "MUSIC: and a tune name at the top.")
    # fold the [captions] and [music] control markers into the beats after them
    cur_cap = meta['captions']
    cur_mus = meta.get('music') or 'synth'
    real = []
    for b in beats:
        if '_captions' in b:
            cur_cap = b['_captions']
            continue
        if '_music' in b:
            cur_mus = b['_music']
            continue
        if cur_cap:
            b['captions'] = cur_cap
        b['music'] = cur_mus
        real.append(b)
    beats = real
    if not beats:
        raise ScriptError("the script has no shots in it - add a line like\n"
                          "  NARRATOR: Hello there.")
    # How long is a bar? Only knowable once the whole script is read, because
    # the tune can be named anywhere in it - and it can change part way, so
    # each silent beat is measured against whatever is playing under IT.
    for b in beats:
        if not b.pop('_silent', False):
            continue
        tempo = tempo_of(b.get('music') or meta.get('music') or 'synth',
                         meta.get('tunes') or {})
        bar = 60.0 / tempo * 4
        b['dur'] = round(bar * b.pop('_bars', 1.0), 3)
    meta['speakers'] = speakers
    # A narrator body that names nobody is worth stopping for. It is a silent
    # failure otherwise: the line parses, the render runs, and every mouth in
    # the video stays shut for four minutes because the name had a typo in it.
    _nb = meta.get('narrator_body')
    if _nb:
        _known = set(meta.get('cast') or {}) | {s for s in speakers if s != 'narr'}
        for _b in beats:
            for _c in (_b.get('chars') or []):
                _known.add(str(_c[0]))
        if _nb not in _known:
            raise ScriptError(
                "NARRATOR BODY: %r - there is no such character.\n"
                "  Characters in this script: %s\n"
                "  Name one of them, or describe a new one with a CAST line "
                "and put them on screen with [stage]."
                % (_nb, ', '.join(sorted(_known)) or '(none)'))
    # CARD TEXT: is a default for the whole script, so it has to reach the
    # beats that never name a size - a chart heading, a diagram label, a plain
    # [title]. Stamped here rather than passed to the renderer separately,
    # because a beat that carries its own answer survives being handed around.
    if card_text[0] != 1.0:
        for _b in beats:
            _b.setdefault('cardtext', card_text[0])
            if _b.get('cardtext') is None:
                _b['cardtext'] = card_text[0]
    _story.compile_beats(beats, visual_events, ScriptError, meta['cast'], ICONS, POSES, EXPRS)
    frame_shots(beats, meta.get('camera') or 'auto')
    # Work out who speaks each part now, so the editor can warn while you write
    # instead of the render failing later. Missing voices are reported, not
    # raised: a script you have not recorded for yet is still worth previewing.
    meta['voice_have'] = recorded_voices()
    meta['voice_map'], meta['voice_missing'] = resolve_voices(
        speakers, meta['voices'], meta['voice_have'])
    return beats, meta


def _solo(stage, default_character, body=None):
    """Who a narrator's stage direction applies to.

    The narrator is a voice, and a voice needs a face before a mood means
    anything. `NARRATOR BODY: sam` gives it one: from then on a narrator's
    (mood) is Sam's mood, and only when Sam is actually up there.

    Without that line it applies to nobody. The old rule - whoever happens to
    be alone on screen - meant the narration wore a different face in every
    scene and no face at all the moment a second person walked on, which is
    exactly the thing that reads as broken lip sync.
    """
    if not body:
        return []
    on = stage or [default_character.lower()]
    return [body] if body in on else []


def card_size(word, lineno, kind):
    """Read the size word out of a card directive, if there is one.

    Returns (multiplier or None, leftover words). Anything the size table does
    not know is handed back rather than rejected, because several directives
    take real arguments in the same slot - [diagram meter], [chart bars] - and
    only the caller knows which.
    """
    w = (word or '').strip().lower()
    if not w:
        return None, ''
    bits = w.split()
    if bits and bits[0] in CARD_TEXT:
        return CARD_TEXT[bits[0]], ' '.join(bits[1:])
    if bits and bits[-1] in CARD_TEXT:
        return CARD_TEXT[bits[-1]], ' '.join(bits[:-1])
    return None, w


def _default_x(scene):
    return {'bed': 520, 'desk': 760, 'living': 820}.get(scene, 640)


# ---------------------------------------------------------------- codegen
def to_module(text, path, default_character='SAM'):
    """Parse `text` and write an importable beats module to `path`."""
    beats, meta = parse(text, default_character)

    # Every part is spoken in a voice you recorded. If a speaker has nobody to
    # speak for them we stop here rather than 12 minutes into a render.
    if meta.get('voice_missing'):
        raise ScriptError(voice_problem(meta))

    lines = ["# GENERATED from your script - edit the .txt and re-run, not this file.",
             "VOICES = {"]
    pace = float(meta.get('pace') or 1.0)
    for sp in meta['speakers']:
        vname = meta['voice_map'][sp]
        tempo = 1.04 if sp == 'narr' else 1.0
        if vname.startswith('kokoro:'):
            # a built-in voice takes the pace in the model, which keeps the
            # consonants clean; the small tempo is the same polish every
            # voice gets
            lines.append(f"    {sp!r}: dict(engine='kokoro', voice={vname[7:]!r}, ref='', "
                         f"name={vname!r}, tempo={tempo}, pace={pace}),")
            continue
        if vname.startswith('eleven:'):
            lines.append(f"    {sp!r}: dict(engine='eleven', voice={vname[7:]!r}, ref='', "
                         f"name={vname!r}, tempo={tempo}, pace={pace}),")
            continue
        ref = f"voices/custom/{vname}/reference.wav"
        lines.append(f"    {sp!r}: dict(engine='clone', ref={ref!r}, "
                     f"name={vname!r}, tempo={round(tempo * pace, 3)}),")
    lines.append("}")
    lines.append("")
    lines.append(f"CAPTIONS = {(meta['captions'] or 'on')!r}")
    lines.append(f"COLOUR = {(meta.get('colour') or 'paper')!r}")
    # the soundtrack step reads the files by full path, so it never has to know
    # where the music folder is or how a name was spelled
    lines.append(f"MUSIC = {music_tracks()!r}")
    lines.append(f"TUNES = {meta.get('tunes') or {}!r}")
    lines.append(f"STYLE = {(meta['style'] or 'sketch')!r}")
    _tn = meta.get('tone') or 'normal'
    lines.append(f"TONE = {TONE_CANON.get(_tn, _tn)!r}")
    lines.append(f"FORMAT = {(meta['format'] or 'both')!r}")
    lines.append(f"SOUNDS = {(meta['sounds'] or 'on')!r}")
    lines.append(f"NARRATOR_BODY = {meta.get('narrator_body')!r}")
    lines.append(f"DIRECTOR = {bool(meta.get('director'))!r}")
    lines.append(f"MOVEMENT = {bool(meta.get('movement'))!r}")
    lines.append(f"DEBUG = {bool(meta.get('debug'))!r}")
    lines.append("")
    cast = dict(meta.get('cast') or {})
    for sp in meta['speakers']:
        if sp != 'narr':
            cast.setdefault(sp, cast_look(sp))
    lines.append(f"CAST = {cast!r}")
    lines.append("")
    lines.append("BEATS = [")
    for b in beats:
        # _line is editor bookkeeping, not something the renderer needs
        lines.append("    " + repr({k: v for k, v in b.items() if k != '_line'}) + ",")
    lines.append("]")
    lines.append("")

    cover = meta['cover'] or []
    while len(cover) < 3:
        cover.append(["WHAT IF", "YOU TRIED", "THIS?"][len(cover)])
    lines.append(f"COVER = dict(big={cover[0]!r}, mid={cover[1]!r}, punch={cover[2]!r},")
    lines.append(f"             badge_top='', badge_bottom='', "
                 f"tag={(meta['title'] or '')[:22]!r})")
    lines.append(f"COVER_LAYOUT = {cover_layout(meta.get('coverlayout'))!r}")

    with open(path, 'w', encoding='utf-8') as fh:
        fh.write("\n".join(lines))
    return beats, meta


# ---- the pleasure pack: objects and costumes (vm/pack_pleasure.py)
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
