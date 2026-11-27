# -*- coding: utf-8 -*-
"""Staging: what the cast and the world DO while a line is spoken.

The renderer used to have poses (a shape the body holds) and reactions (a
flinch on one word). Neither is an action. When the narrator says "you
slide, then you fly", a character who stands there holding a coffee mug is
the single biggest reason a video reads as a slideshow, and this module is
the fix: every beat gets

    b['actions']  {name: [action, cue]}   what each person on screen does,
                                          for the whole line, from the cue
                                          word (or from the start)
    b['world']    [[effect, cue, strength], ...]  what the place does

A script can write them - `[do] sam hang`, `[world] fly` - and those
win. Left alone, `direct()` reads the narration and stages it: the verbs
in the line pick an action for everyone on screen, the nouns pick an
effect for the room, and a held object is dropped the moment its owner
stops standing still. The rules are deliberately literal; a wrong guess
that moves somebody for no reason is worse than a still frame.

Only inkline draws any of this. The sketch engine ignores the keys.
"""
import re

# ------------------------------------------------------------------ actions
# name: (what it means, hands are free)
ACTIONS = {
    # the operating theatre
    'lietable':   ('flat on the operating table, eyes open, looking up', True),
    'oxymask':    ('on the table with the oxygen mask over the face', True),
    'countdown':  ('on the table, a hand up, counting back, going under', True),
    'intubated':  ('on the table, eyes taped, the breathing tube in', True),
    'liebed':     ('lying in a bed under a blanket', True),
    'blanketed':  ('on the table under a heated blanket, eyes closed', True),
    'shiverbed':  ('in the bed, shaking with cold under the blanket', True),
    'aware':      ('on the table, tube in, and the eye moving under the tape', True),
    'gripfail':   ('on the table, awake under the tape, the fingers trying to close and failing', True),
    'stillchest': ('on the table, eyes closed, the breathing stopped', True),
    'armdrop':    ('on the table, an arm held up, falling dead', True),
    'sitbed':     ('sitting up in a bed, staring at nothing', True),
    'cut':        ('over the table with the scalpel, the blade coming down', False),
    'pressbutton': ('a finger on the pump beside them: switched off', False),
    'holdcloth':  ('a folded cloth held over the face on the table (1846)', False),
    'gown':       ('sitting on the trolley pulling at a gown that will not close', True),
    'wakebed':    ('in a bed, waking, pushing up to sitting', True),
    'attend':     ('leaning over the head of the table, both hands at the face', False),
    'syringe':    ('a syringe held up, the plunger going in', False),
    'watchmonitor': ('side-on to a monitor, eyes on the trace, a hand on the chin', False),
    'talk':       ('explaining to the person beside them, hands moving, mouth going', False),
    'tapehand':   ('kneeling at somebody\'s hand, taping the line in', False),
    'pushtrolley': ('walking with both hands on the trolley rail, watching the patient', False),
    # the asteroid episode
    'gaze':       ('standing, a hand shading the eyes, looking hard at the horizon', False),
    'shrug':      ('both hands out, palms up: no idea', False),
    'pointup':    ('a straight arm up at the sky, the face following it', False),
    'grieve':     ('standing still, head down, a hand over the face', False),
    'checkphone': ('the phone up in both hands, buzzing', False),
    'sitsand':    ('sitting on the ground, legs out, leaning back on the hands, at ease', True),
    'carrykid':   ('running with the child held in both arms', True),
    'wave_at':    ('one arm up, waving at somebody far off', False),
    'tumble':   ('thrown into the air, spinning, limbs everywhere', True),
    'hang':     ('body streaming sideways, both hands on a post', True),
    'cling':    ('hugging a post, feet losing the ground', True),
    'dragged':  ('flat on the ground, pulled along, grabbing at it', True),
    'slide':    ('feet going out from under, arms windmilling', True),
    'crawl':    ('on hands and knees, moving slowly', True),
    'brace':    ('leaning hard into the wind, arm over the face', True),
    'cover':    ('crouched, arms over the head', True),
    'stumble':  ('a lurch, a step, a catch', False),
    'cower':    ('shrinking, shaking', True),
    'holdon':   ('holding on to the person next to them', True),
    'listen':   ('still, head up, a hand to the ear', False),
    'flee':     ('running away, fast', True),
    'float':    ('drifting off the ground, weightless', True),
    'sink':     ('going under, arms up', True),
    'fall':     ('a bad step, then down on the ground holding the leg', True),
    'give':     ('handing something to the person beside them', True),
    'feed':     ('one eats, the other gives (a pair)', True),
    'thrust':   ('a spear jab: lunge, brace, recover', False),
    'knap':     ('kneeling over a stone core, striking flakes off it', True),
    'throw':    ('wind up and throw what is in the hand', True),
    'limp':     ('walking on a leg that will not hold', False),
    'tend':     ('kneeling at the fire, feeding it', True),
    'track':    ('crouched over the ground, reading it', True),
    'brush':    ('bent over a find, sweeping the dirt off', True),
    'eat':      ('sitting, hand to mouth', True),
    'gather':   ('kneeling at a bush, picking', True),
    'carry':    ('walking bent under a bundle on the back', True),
    'enter':    ('walking in from the edge of the frame', False),
    'help':     ('holding up the hurt person beside them (a pair: first limps, the rest help)', True),
    'teach':    ('one strikes flakes, the others crouch and watch (a pair)', True),
    'watch':    ('crouched beside somebody, learning', True),
    'shiver':   ('arms wrapped tight, knees together, the whole body trembling, breath in the air', True),
    'breath':   ('both hands cupped to the mouth, a cloud on every breath', True),
    'touch':    ('a hand laid flat on the ice ahead, frost spreading under the palm', True),
    'scoop':    ('kneeling, both hands into the snow, lifting a handful', True),
    'pickup':   ('crouched, picking something off the ground and holding it up', True),
    'push':     ('leaning into something heavy ahead, both hands on it', True),
    'burnfurniture': ('kneeling at a fire on the floor, feeding it a broken chair', True),
    'lighttracks': ('kneeling at the rails with a torch, the fire running along them', True),
    'turnspit':  ('turning the crank of a spit, an ox roasting over the fire ahead', True),
    'printpress': ('hauling the lever of a printing press', True),
    'raiseglass': ('lifting a goblet to the light; the wine in it frozen solid', True),
    'lieice':    ('flat on a bed of ice, shivering', True),
    'shop':      ('reaching into shelves and finding them empty', True),
    'pushtruck': ('leaning into the back of a delivery truck stuck in the snow', True),
    'lead':      ('walking on with a rope back to the animal behind', True),
    'ghost':    ('the same figure at a third of the ink - there and not there', False),
    'fade':     ('the figure thins out to nothing', False),
    'drink':    ('crouched at the water, a cupped hand to the mouth', True),
    'sick':     ('hunched, a hand on the belly, shaking', True),
    'firedrill': ('crouched over a board, spinning a stick between the hands; smoke after a while', True),
    'dig':      ('crouched, scooping a hole in the ground', True),
    'fish':     ('at the water with a spear angled down, jabbing', False),
    'sew':      ('sitting with a hide across the lap, drawing the thread up', True),
    'huddle':   ('everyone sits close, shoulder to shoulder, arms wrapped round themselves', True),
    'hurtsit':  ('on the ground with one leg out and a hand on the foot', True),
    'dress':    ('kneeling at somebody\'s foot, working on it', True),
    'treat':    ('a pair: the first sits hurt with the leg out, the rest kneel and dress it', True),
    'wake':     ('flat on the ground, then up on one arm, then sitting', True),
    'off':      ('nothing - back to the pose', False),
}
ACTION_NAMES = [k for k in ACTIONS if k != 'off']
ACTION_ALIASES = {
    'table': 'lietable', 'ontable': 'lietable', 'lieflat': 'lietable', 'gurney': 'lietable',
    'mask': 'oxymask', 'oxygen': 'oxymask', 'breathein': 'oxymask',
    'count': 'countdown', 'countback': 'countdown', 'gounder': 'countdown',
    'tube': 'intubated', 'intubate': 'intubated', 'ventilated': 'intubated',
    'inbed': 'liebed', 'bed': 'liebed', 'asleep': 'liebed',
    'blanket': 'blanketed', 'warmed': 'blanketed', 'heatedblanket': 'blanketed',
    'coldbed': 'shiverbed', 'shaking': 'shiverbed',
    'awake': 'aware', 'eyeunder': 'aware', 'cantmove': 'gripfail', 'paralysed': 'gripfail', 'paralyzed': 'gripfail',
    'stopbreathing': 'stillchest', 'nobreath': 'stillchest', 'armfalls': 'armdrop', 'deadarm': 'armdrop',
    'staring': 'sitbed', 'stare': 'sitbed', 'scalpel': 'cut', 'incision': 'cut', 'pumpoff': 'pressbutton', 'switchoff': 'pressbutton',
    'ether': 'holdcloth', 'cloth': 'holdcloth', 'thegown': 'gown',
    'wakeup': 'wakebed', 'comeround': 'wakebed', 'situp': 'wakebed',
    'anaesthetist': 'attend', 'anesthetist': 'attend', 'leanover': 'attend',
    'inject': 'syringe', 'thedrug': 'syringe',
    'monitor': 'watchmonitor', 'screen': 'watchmonitor',
    'explain': 'talk', 'speak': 'talk', 'chat': 'talk', 'consent': 'talk',
    'cannula': 'tapehand', 'line': 'tapehand', 'drip': 'tapehand',
    'wheel': 'pushtrolley', 'trolley': 'pushtrolley', 'porter': 'pushtrolley',
    'lookout': 'gaze', 'scan': 'gaze', 'horizon': 'gaze', 'shade': 'gaze', 'squint': 'gaze',
    'dunno': 'shrug', 'noidea': 'shrug',
    'skypoint': 'pointup', 'pointsky': 'pointup', 'ask': 'pointup',
    'mourn': 'grieve', 'headdown': 'grieve', 'facepalm': 'grieve',
    'phonecheck': 'checkphone', 'buzz': 'checkphone',
    'sitdown': 'sitsand', 'relax': 'sitsand', 'sunbathe': 'sitsand',
    'carrychild': 'carrykid', 'runwithkid': 'carrykid', 'rescue': 'carrykid',
    'wave': 'wave_at', 'hail': 'wave_at',
    'fly': 'tumble', 'thrown': 'tumble', 'airborne': 'tumble', 'spin': 'tumble',
    'hangon': 'hang', 'holdpost': 'hang', 'stream': 'hang',
    'grab': 'cling', 'hug': 'cling', 'clutch': 'cling',
    'drag': 'dragged', 'pulled': 'dragged',
    'slip': 'slide', 'skid': 'slide',
    'crouch': 'cover', 'duck': 'cover', 'hide': 'cover', 'shelter': 'cover',
    'lean': 'brace', 'wind': 'brace', 'shield': 'brace',
    'lurch': 'stumble', 'trip': 'stumble', 'shove': 'stumble', 'shoved': 'stumble',
    'shake': 'cower', 'tremble': 'cower', 'shiver': 'cower',
    'hold': 'holdon', 'embrace': 'holdon', 'huddle': 'holdon',
    'hear': 'listen', 'quiet': 'listen', 'freeze': 'listen',
    'run': 'flee', 'escape': 'flee', 'bolt': 'flee',
    'drift': 'float', 'weightless': 'float',
    'drown': 'sink', 'under': 'sink',
    'stab': 'thrust', 'jab': 'thrust', 'lunge': 'thrust', 'hurl': 'throw', 'hobble': 'limp',
    'feed': 'tend', 'firekeep': 'tend', 'read': 'track', 'crouchlook': 'track', 'dig': 'brush', 'dust': 'brush',
    'feast': 'eat', 'chew': 'eat', 'flint': 'knap', 'strike': 'knap', 'toolmaking': 'knap',
    'pick': 'gather', 'forage': 'gather', 'berries': 'gather', 'pack': 'carry', 'migrate': 'carry',
    'arrive': 'enter', 'walkin': 'enter', 'comein': 'enter', 'support': 'help', 'carryhome': 'help',
    'show': 'teach', 'learn': 'watch', 'look': 'watch', 'vanish': 'fade', 'disappear': 'fade',
    'spirit': 'ghost', 'shadow': 'ghost', 'memory': 'ghost',
    'sip': 'drink', 'gulp': 'drink', 'vomit': 'sick', 'ill': 'sick', 'nauseous': 'sick',
    'makefire': 'firedrill', 'rubsticks': 'firedrill', 'friction': 'firedrill', 'bowdrill': 'firedrill',
    'shovel': 'dig', 'spearfish': 'fish', 'stitch': 'sew', 'mend': 'sew', 'cuddle': 'huddle', 'cluster': 'huddle',
    'bandage': 'treat', 'nurse': 'treat', 'tendwound': 'treat', 'wakeup': 'wake', 'getup': 'wake', 'situp': 'wake',
    'tremble': 'shiver', 'shake': 'shiver', 'freezing': 'shiver', 'warmhands': 'breath', 'blow': 'breath',
    'feel': 'touch', 'handon': 'touch', 'burn': 'burnfurniture', 'feedfire': 'burnfurniture', 'snowball': 'scoop', 'pick': 'pickup', 'shove': 'push',
    'none': 'off', 'stop': 'off', 'clear': 'off', 'normal': 'off',
}


def action_of(word):
    w = str(word or '').lower().strip()
    if w in ACTIONS:
        return w
    return ACTION_ALIASES.get(w)


# -------------------------------------------------------------------- world
WORLD = {
    'fly':     'everything loose leaves the frame eastward, fast',
    'return':  'everything comes back the other way',
    'wind':    'streaks and leaves across the frame',
    'tilt':    'the ground lurches and the picture shakes',
    'wave':    'a wall of water crosses the frame',
    'debris':  'rocks and splinters in the air',
    'still':   'dust hangs in the air; nothing moves',
    'dark':    'the light goes',
    'rumble':  'a slow, deep shake',
    'footprints': 'a trail of prints appears in the mud',
    'smoke':   'a thin plume rising past the ridge',
    'deer':    'an animal grazing at the far side',
    'flee':    'the animal bolts off the frame',
    'blood':   'a splatter where something bad just happened',
    'plants':  'low berry bushes along the ground',
    'eyes':    'pairs of eyes in the dark at the edges of the frame',
    'mammoth': 'a mammoth walking along the far horizon',
    'blizzard': 'driving snow across the whole frame',
    'ember':   'a glow in the tinder in front of whoever is making fire, growing into a flame',
    'snow':    'snow falling steadily, the ground going white',
    'frost':   'ice crystals creeping in from the edges of the frame',
    'blackout': 'every light goes out; the frame drops to a cold dark',
    'ash':     'grey ash drifting down and the light going brown',
    'steam':   'plumes of steam rising off the ground or the water',
    'sun':     'full sun, the frame warming up',
    'elephant': 'an elephant on the person\'s ground, walking',
    'train':   'a train nosed into a drift on the far ground',
    'ship':    'a cargo ship held in the ice behind',
    'fireball': 'a second sun crossing the sky with a trail; `fireball 2` ends in the flash on the horizon',
    'flash':   'the whole frame goes white and comes back',
    'column':  'a column of water on the horizon, rising, falling, spreading in rings; `column 2` is huge and near',
    'strike':  'the whole hit on the open sea: the rock comes down, the flash, the column climbs and falls, the rings roll out',
    'drain':   'the sea pulls back from the beach, leaving bare sand and fish',
    'tsunami': 'a rising shelf of grey water coming in from the horizon; `tsunami 2` goes through the frame',
    'off':     'nothing - the room as drawn',
}
WORLD_NAMES = [k for k in WORLD if k != 'off']
WORLD_ALIASES = {
    'east': 'fly', 'thrown': 'fly', 'leave': 'fly', 'blowaway': 'fly', 'scatter': 'fly',
    'west': 'return', 'back': 'return', 'comeback': 'return',
    'gale': 'wind', 'storm': 'wind', 'breeze': 'wind', 'blow': 'wind',
    'quake': 'tilt', 'shake': 'tilt', 'lurch': 'tilt', 'stop': 'tilt', 'jolt': 'tilt',
    'water': 'wave', 'flood': 'wave', 'ocean': 'wave', 'sea': 'wave',
    'rocks': 'debris', 'splinters': 'debris', 'rubble': 'debris',
    'silence': 'still', 'quiet': 'still', 'calm': 'still', 'freeze': 'still',
    'night': 'dark', 'black': 'dark', 'lightsout': 'dark',
    'tremor': 'rumble', 'thunder': 'rumble',
    'tracks': 'footprints', 'prints': 'footprints', 'plume': 'smoke', 'fire': 'smoke',
    'animal': 'deer', 'prey': 'deer', 'stag': 'deer', 'bolt': 'flee', 'escape': 'flee',
    'splatter': 'blood', 'gore': 'blood', 'wound': 'blood',
    'bush': 'plants', 'bushes': 'plants', 'berries': 'plants', 'forage': 'plants',
    'predators': 'eyes', 'wolves': 'eyes', 'lions': 'eyes', 'watched': 'eyes',
    'mammoths': 'mammoth', 'elephant': 'mammoth', 'snowstorm': 'blizzard', 'whiteout': 'blizzard',
    'snowing': 'snow', 'snowfall': 'snow', 'flurries': 'snow', 'flakes': 'snow',
    'ice': 'frost', 'icy': 'frost', 'frozen': 'frost', 'rime': 'frost',
    'poweroff': 'blackout', 'powercut': 'blackout', 'outage': 'blackout', 'gridfails': 'blackout',
    'soot': 'ash', 'ashfall': 'ash', 'volcano': 'ash',
    'mist': 'steam', 'fog': 'steam', 'vapour': 'steam', 'vapor': 'steam',
    'sunny': 'sun', 'summer': 'sun', 'heat': 'sun', 'warm': 'sun',
    'meteor': 'fireball', 'asteroid': 'fireball', 'secondsun': 'fireball', 'whiteout2': 'flash', 'flashbang': 'flash',
    'watercolumn': 'column', 'splash': 'column', 'impact': 'strike', 'hit': 'strike', 'thehit': 'strike', 'seapullsback': 'drain', 'drawback': 'drain', 'recede': 'drain', 'megatsunami': 'tsunami', 'tidalwave': 'tsunami',
    'spark': 'ember', 'flame': 'ember', 'glow': 'ember',
    'none': 'off', 'clear': 'off', 'normal': 'off',
}


def world_of(word):
    w = str(word or '').lower().strip()
    if w in WORLD:
        return w
    return WORLD_ALIASES.get(w)


# ------------------------------------------------------ reading the line
# A verb in the narration, the action it stages, and the world effect that
# goes with it. Order matters: the first match in the line is the one that
# fires, and later rows only add a world effect if the first had none.
# Each entry: (regex on the lowercased line, action, world, strength)
_RULES = [
    (r'\b(throws? (the|a|his|her|its) (spear|stone|rock|javelin)|threw (the|a|his|her) (spear|stone|rock))\b', 'throw', None, 1.0),
    (r'\b(thrown west|comes back for|come back for|back west|is thrown west|flung back|thrown east is thrown)\b', 'tumble', 'return', 1.0),
    (r'\b(thrown|throws|throw|hurled|launched|flung|catapult\w*)\b', 'tumble', 'fly', 1.0),
    (r'\b(you fly|then you fly|fly\b|flying|into the air|airborne)\b', 'tumble', 'fly', 1.0),
    (r'\b(slide|slides|sliding|slid|skid\w*)\b', 'slide', 'fly', 0.7),
    (r'\b(dragged|drags|pulled along|sweeps you|swept)\b', 'dragged', 'fly', 0.9),
    (r'\b(hold on|holds on|hang on|hangs on|cling\w*|grab\w*|clutch\w*)\b', 'hang', None, 0.8),
    (r'\b(nothing to hold|leaving too|keeps going east|keep going east|is leaving)\b', 'hang', 'fly', 1.0),
    (r'\b(wind|gale|gust\w*|blows?|blowing|hurricane)\b', 'brace', 'wind', 1.0),
    (r'\b(trees? (do not|don\'t) bend|they leave|leaves the ground|uprooted)\b', 'brace', 'fly', 1.0),
    (r'\b(wall of water|the ocean|tsunami|flood\w*|wave\b|waves\b|it arrives as a wall|comes back for)\b', 'cover', 'wave', 1.0),
    (r'\b(ground .{0,30}stops?|stops\. you do not|the planet starts turning|starts turning again|lurch\w*|jolt\w*)\b', 'stumble', 'tilt', 1.0),
    (r'\b(earthquake|quake|shakes?|shaking|tremor\w*|rumbl\w*)\b', 'stumble', 'rumble', 0.8),
    (r'\b(a shove|shoved|shove)\b', 'holdon', 'tilt', 0.6),
    (r'\b(silence|silent|quiet|nothing moves|not a sound|dead still)\b', 'listen', 'still', 0.6),
    (r'\b(terrifying|terror|horrif\w*|scream\w*)\b', 'cower', None, 0.6),
    (r'\b(run for|runs? away|flee\w*|escape\w*|sprint\w*)\b', 'flee', None, 0.8),
    (r'\b(weightless|floats?|floating|drifts? off)\b', 'float', None, 0.7),
    (r'\b(drown\w*|goes under|underwater|sinks?)\b', 'sink', 'wave', 0.8),
    (r'\b(crawl\w*)\b', 'crawl', None, 0.7),
    (r'\b(duck\w*|take cover|cover your|hide\b|crouch\w*)\b', 'cover', None, 0.7),
    (r'\b(dark(ness)?|lights? go(es)? out|the light goes|pitch black)\b', None, 'dark', 0.7),
    (r'\b(one bad step|bad step|trips? over|loses? (his|her|your) footing|falls? (over|down)|goes down)\b', 'fall', 'blood', 1.0),
    (r'\b(blood|bleed\w*|wound\w*|broken (leg|arm|bone|bones)|breaks? (a|his|her) (leg|arm)|fractur\w*|crushed|stabbed|gored|bitten|torn open|killed|slaughter\w*)\b', None, 'blood', 1.0),
    (r'\b(stumbl\w*)\b', 'stumble', None, 0.7),
    (r'\b(debris|rubble|splinters?|rocks? fly)\b', None, 'debris', 0.7),
    # ---- the ice age, and any story with a hunt, a fire and a find in it
    (r'\b(footprints?|tracks in the|follows? (them|the tracks)|reads? the ground)\b', 'track', 'footprints', 1.0),
    (r'\b(smoke)\b', None, 'smoke', 1.0),
    (r'\b(the animal (just )?leaves|animal gets away|it gets away|runs? off|bolts?|the deer (leaves|runs))\b', 'thrust', 'flee', 1.0),
    (r'\b(thrusting weapons?|thrusts?|stabs?|jabs?|used close)\b', 'thrust', 'deer', 1.0),
    (r'\b(the hunt|hunting|goes hunting|find enough food|out to hunt)\b', 'track', 'deer', 0.8),
    (r'\b(levallois|knapp\w*|strike the blade|strikes? (a|the) (blade|flake)|shape a core|worked in a way|stone worked|strike (a|the) blade)\b', 'knap', None, 1.0),
    (r'\b(keeps? the fire|feed\w* the fire|fire alive|tends? the fire|that job never ends)\b', 'tend', None, 1.0),
    (r'\b(brushes? the dirt|brush\w* (it|the dirt) off|dusts? off|brushes off)\b', 'brush', None, 1.0),
    (r'\b(drinks? from|drank|sips?\b|gulps?)\b', 'drink', None, 1.0),
    (r'\b(throws? up|vomit\w*|sick for|is sick|gets sick|stomach turns)\b', 'sick', None, 1.0),
    (r'\b(rub\w* (two )?sticks|fire by friction|fire drill|bow drill|makes? fire|tries for .{0,20}hours)\b', 'firedrill', None, 1.0),
    (r'\b(tiny ember|an ember|then, smoke|blow\. flame|catches\b|first flame)\b', 'firedrill', 'ember', 1.0),
    (r'\b(digs? a hole|dig next to|digs?\b|scoop\w*)\b', 'dig', None, 1.0),
    (r'\b(spears? (a |the )?fish|fish with|fishing|stick.spear)\b', 'fish', None, 1.0),
    (r'\b(sew\w*|stitch\w*|bone needles?)\b', 'sew', None, 1.0),
    (r'\b(shoulder to shoulder|huddle\w*|sleep\w* close|for the heat|for warmth)\b', 'huddle', None, 1.0),
    (r'\b(packs? it with|bandag\w*|dress\w* the (cut|wound)|moss, honey)\b', 'treat', None, 1.0),
    (r'\b(wakes? up|woke up|sits? up|comes? round)\b', 'wake', None, 1.0),
    (r'\b(eyes in the dark|everything hunts|cave lions|wolves|hyenas|predators)\b', None, 'eyes', 1.0),
    (r'\b(mammoths?)\b', None, 'mammoth', 0.8),
    (r'\b(blizzard|white.?out|driving snow|snow\w* hard)\b', 'brace', 'blizzard', 1.0),
    (r'\b(frostbite|exposed skin|coldest night|shiver\w*|minus \w+ degrees|below zero)\b', 'shiver', None, 1.0),
    (r'\b(solid ice|walk\w* (out )?on(to)? the ice|ice bridge|the lagoon froze|could walk on it)\b', 'touch', None, 1.0),
    (r'\b(picked up things|pick\w* up|underwater for centuries|off the riverbed)\b', 'pickup', None, 1.0),
    (r'\b(engines? running|car turns off|might not start|push\w* the car)\b', 'push', None, 1.0),
    (r'\b(burn\w* (their )?furniture|burn\w* (the )?chairs?|burn\w* the table)\b', 'burnfurniture', None, 1.0),
    (r'\b(snow (flurries|piled|fell)|handful of snow|snowball)\b', 'scoop', None, 0.9),
    (r'\b(snow (falls|fell|flurries)|snow\w* (on|in) |heavy snow|snowfall|buried the city|under (heavy|the) snow)\b', None, 'snow', 1.0),
    (r'\b(turns? (in)?to (solid )?ice|freez\w* (over|solid|completely)|coated in frost|covered in (ice|frost)|frost\b)\b', None, 'frost', 1.0),
    (r'\b(lose power|loses? power|power (goes|went) out|grid fails|the grid|blackout|knocked out power|no power)\b', None, 'blackout', 1.0),
    (r'\b(ash and gas|the ash|ash (it )?threw|blocked sunlight|eruption)\b', None, 'ash', 1.0),
    (r'\b(steam rising|steam off|ice fog|mist freez\w*)\b', None, 'steam', 1.0),
    (r'\b(it\'s summer|is summer|at the beach|sweating|sunny)\b', None, 'sun', 1.0),
    (r'\b(count(ing)? back(wards)? from ten|count backwards|ten, nine)\b', 'countdown', None, 1.0),
    (r'\b(the mask (goes|is) over|oxygen mask|breathe (this|the oxygen))\b', 'oxymask', None, 1.0),
    (r'\b(the tube (goes|is) (in|down)|breathing tube|a tube down your throat|tape\w* (over )?your eyes)\b', 'intubated', None, 1.0),
    (r'\b(you wake up|you come round|coming round|you open your eyes)\b', 'wakebed', None, 1.0),
    (r'\b(pushes the plunger|the syringe|into the (cannula|line|vein))\b', 'syringe', None, 0.9),
    (r'\b(second sun|fireball|brighter than the (real )?sun|streak\w* across the sky)\b', 'pointup', 'fireball', 1.0),
    (r'\b(has just hit the (earth|ocean|sea)|hits? the ocean|hit the water)\b', None, 'strike', 1.0),
    (r'\b(look at the horizon|watch\w* the sea|out to sea|scan\w* the horizon)\b', 'gaze', None, 0.9),
    (r'\b(nobody knows|you do not know|no idea|who knows)\b', 'shrug', None, 0.8),
    (r'\b(phones? (start )?buzz\w*|check\w* (your|the) phone|phone lights up)\b', 'checkphone', None, 1.0),
    (r'\b(pick up the kid|pick\w* (him|her|the child) up|carry\w* the (kid|child))\b', 'carrykid', None, 1.0),
    (r'\b(your town is not|is gone\.|are dead|did not make it)\b', 'grieve', None, 0.9),
    (r'\b(column of water|climbs kilometres|rings like a (struck )?bell)\b', None, 'column', 1.0),
    (r'\b(the sea (does something wrong|leaves|pulls back)|water pulls back|seabed is (suddenly )?bare)\b', 'gaze', 'drain', 1.0),
    (r'\b(rising shelf of (grey )?water|the wave comes in|wall of water|tsunami)\b', None, 'tsunami', 1.0),
    (r'\b(seeds, nuts|seeds and nuts|berries|roots and|forag\w*|gather\w*|cooked plants|plants you can eat)\b', 'gather', 'plants', 1.0),
    (r'\b(shared it out|share\w* (it|the food|the meat)|fed (him|her|them))\b', 'feed', None, 0.9),
    (r'\b(they ate|ate what|eat\w* )\b', 'eat', None, 0.8),
    (r'\b(on your back|carry\w* everything|everything you own|pack\w* up and (go|move)|you move, and)\b', 'carry', None, 1.0),
    (r'\b(steps? out from behind|comes? round the rock|walks? in|arrives?|come round the)\b', 'enter', None, 1.0),
    (r'\b(teach\w* (a|the) child|teaching a child|shows? (him|her|the child) how)\b', 'teach', None, 1.0),
    (r'\b(there was a last one|the last one|last of them|stopped being lit)\b', 'fade', None, 1.0),
    (r'\b(very quietly, running|still, very quietly|is alive today|some of them is|carrying them\.|not their memory)\b', 'ghost', None, 1.0),
    (r'\b(a leg that will not hold|leg that will not|cannot walk|could not hunt|could not walk|limp\w*|hobbl\w*)\b', 'limp', None, 1.0),
    (r'\b(got him home|got her home|carried (him|her) home|nursed|helps? (him|her) (up|home|walk))\b', 'help', None, 1.0),
    (r'\b(fed (him|her|them)|feeds? (him|her)|gave (him|her) food|brought (him|her) food)\b', 'feed', None, 1.0),
]
_RULES = [(re.compile(p, re.I), a, w, s) for p, a, w, s in _RULES]

# Poses the parser has that are really actions. A `[react] sam falling` is
# a tumble from the cue word on, not a scared shape held for a frame.
_POSE_ACTIONS = {
    'falling': 'tumble', 'collapse': 'dragged', 'wade': 'crawl',
    'hideface': 'cover', 'panic': 'cower',
}
# a pose in brackets that is really an action too: (strain, hurtarm) limps
_POSE_STAGES = {'hurtarm': 'limp', 'search': 'track', 'unbox': 'brush'}
# actions one person does while the others watch
SOLO_ACTIONS = {'limp', 'thrust', 'throw', 'tend', 'track', 'brush', 'crawl', 'flee', 'fall', 'knap', 'gather', 'enter', 'fade', 'ghost',
                'drink', 'sick', 'firedrill', 'dig', 'fish', 'sew', 'wake', 'shiver', 'breath', 'touch', 'scoop', 'pickup', 'push', 'burnfurniture', 'lighttracks', 'turnspit', 'printpress', 'raiseglass', 'lieice', 'shop', 'pushtruck', 'lead', 'gaze', 'shrug', 'pointup', 'grieve', 'checkphone', 'sitsand', 'carrykid', 'wave_at', 'lietable', 'oxymask', 'countdown', 'intubated', 'liebed', 'wakebed', 'syringe', 'watchmonitor', 'blanketed', 'shiverbed', 'aware', 'gripfail', 'stillchest', 'armdrop', 'sitbed', 'pressbutton', 'gown'}
# actions for two: what the first on stage does, what everyone else does
PAIR_ACTIONS = {'feed': ('eat', 'give'), 'help': ('limp', 'help'), 'teach': ('knap', 'watch'), 'treat': ('hurtsit', 'dress')}

# The word that fires an effect is where the effect starts. A rule's
# regex may match several words; the cue is the first word of the match.
_NEG = re.compile(r"\b(not|cannot|can't|never|no|nobody|without|don't|doesn't|didn't|won't)\s+(\w+\s+){0,2}$")


def _cue(line, m):
    frag = line[m.start():m.end()].split()
    return frag[0].strip('.,;:!?') if frag else None


def read_line(line):
    """(action, world, strength, cue) for one narration line, or Nones."""
    s = str(line or '')
    if not s.strip():
        return None, None, 0.0, None
    low = s.lower()
    # every rule that matches, in the order the words are SPOKEN - "you
    # slide, then you fly" slides first, whatever order the table is in
    hits = []
    for pri, (rx, a, w, k) in enumerate(_RULES):
        m = rx.search(low)
        if m and _NEG.search(low[max(0, m.start() - 24):m.start()]):
            # "he cannot make fire", "he does not fall": the line denies the
            # action, so the action is not staged
            m = None
        if m:
            hits.append((m.start(), pri, a, w, k, _cue(s, m)))
    hits.sort()
    action = world = None
    strength = 0.0
    cue = None
    chain = []
    act_at = None
    for _st, _pri, a, w, k, c in hits:
        if action is None and a:
            action, strength, cue, act_at = a, k, c, _st
        if a and len(chain) < 2 and (not chain or (_st != act_at and chain[-1][0] != a)):
            chain.append((a, c))
        if world is None and w and not (_st == act_at and a != action):
            # a second rule on the SAME word does not get to add its world
            # ("throws the spear" is a throw, not a hurricane)
            world = w
            if cue is None:
                cue = c
    read_line.chain = chain          # "you slide, then you fly": both, in order
    return action, world, strength, cue


# ---------------------------------------------------------------- inserts
# A thing the narrator names gets its own picture. Only nouns that have an
# icon drawn for them, and only when the beat is not already showing
# something - a diagram beat with an icon popping over it is clutter.
INSERT_WORDS = {
    'car': 'car', 'cars': 'car', 'bus': 'car', 'traffic': 'car',
    'phone': 'phoneicon', 'phones': 'phoneicon',
    'brain': 'brainicon', 'brains': 'brainicon',
    'heart': 'heart', 'hearts': 'heart',
    'clock': 'clock', 'hour': 'clock', 'hours': 'clock', 'minute': 'clock', 'minutes': 'clock',
    'seconds': 'stopwatch', 'second': 'stopwatch',
    'money': 'money', 'dollars': 'money', 'cash': 'money', 'coin': 'coin', 'coins': 'coin',
    'key': 'key', 'keys': 'key', 'door': 'door', 'doors': 'door',
    'skull': 'skull', 'dead': 'skull', 'death': 'skull', 'die': 'skull',
    'question': 'question', 'why': 'question',
    'book': 'book', 'books': 'book', 'map': 'map', 'sword': 'sword', 'shield': 'shield',
    'crown': 'crown', 'king': 'crown', 'queen': 'crown',
    'bulb': 'bulb', 'idea': 'bulb', 'battery': 'battery', 'batteries': 'battery',
    'fire': 'flame', 'flame': 'flame', 'flames': 'flame', 'burn': 'flame',
    'pill': 'pill', 'pills': 'pill', 'dna': 'dna', 'nose': 'nose',
    'family': 'family', 'cat': 'cat', 'rat': 'rat', 'rats': 'rat',
    'egg': 'egg', 'eggs': 'egg', 'bread': 'bread', 'burger': 'burger', 'steak': 'steak',
    'moon': 'moonicon', 'planet': 'planeticon', 'earth': 'planeticon', 'sun': 'sunicon',
    'tree': 'treeicon', 'trees': 'treeicon', 'water': 'wavesicon', 'ocean': 'wavesicon',
    'wind': 'windicon', 'air': 'windicon', 'atmosphere': 'windicon',
    'jet': 'jeticon', 'plane': 'jeticon', 'rocket': 'jeticon',
    'hourglass': 'hourglass', 'time': 'hourglass', 'years': 'hourglass', 'ago': 'hourglass',
    # the ice age
    'footprints': 'footprints', 'footprint': 'footprints', 'tracks': 'footprints',
    'smoke': 'smoke', 'bone': 'bone', 'bones': 'bone', 'fossil': 'bone', 'skeleton': 'bone', 'skeletons': 'bone',
    'tooth': 'tooth', 'teeth': 'tooth', 'deer': 'deer', 'animal': 'deer', 'animals': 'deer', 'prey': 'deer',
    'shell': 'shell', 'snow': 'snowflake', 'ice': 'snowflake', 'mountain': 'mountain', 'mountains': 'mountain',
    'ladder': 'ladder', 'bush': 'bush', 'branches': 'bush', 'drawer': 'drawer', 'drawers': 'drawer',
    'spear': 'spearicon', 'spears': 'spearicon', 'flake': 'flakeicon', 'blade': 'flakeicon', 'stone': 'flakeicon',
    'cell': 'cell', 'cells': 'cell', 'percent': 'percent', 'genome': 'dna', 'genetic': 'dna', 'ancestry': 'dna',
    'skulls': 'skull', 'hearth': 'flame', 'continent': 'map', 'africa': 'map', 'europe': 'map', 'asia': 'map', 'siberian': 'map',
}
# words the room already shows: no insert for them there
ROOM_SHOWS = {
    'shelterfire': {'fire', 'flame', 'hearth', 'flames', 'burn'},
    'cave': {'hearth', 'cave'},
    'lab': {'skull', 'drawer', 'drawers', 'bone', 'bones', 'collection'},
    'steppe': {'grass', 'mountain', 'mountains'}, 'coldsteppe': {'snow', 'ice', 'mountain', 'mountains', 'cold'},
    'nightfire': {'fire', 'flame', 'night', 'stars', 'mountain', 'mountains'}, 'bonehut': {'fire', 'flame', 'bone', 'bones', 'hide', 'hides', 'mammoth'},
    'steppedusk': {'sun'}, 'space': {'planet', 'earth', 'moon', 'sun'}, 'moon': {'moon'},
}


def insert_for(line, avoid=(), bg=None):
    """(icon, cue word) for the first insertable noun in the line."""
    words = re.findall(r"[a-z']+", str(line or '').lower())
    shown = ROOM_SHOWS.get(str(bg or ''), set())
    for w in words:
        if w in shown:
            continue
        ic = INSERT_WORDS.get(w)
        if ic and ic not in avoid:
            return ic, w
    return None, None


# ------------------------------------------------------------ numbers
# A number said out loud and not shown is the commonest miss in this genre.
# "three hundred thousand years" becomes a card saying 300,000 YEARS on
# the word that starts it.
_NUM = {'a': 1, 'an': 1, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8,
        'nine': 9, 'ten': 10, 'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
        'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20, 'thirty': 30, 'forty': 40,
        'fifty': 50, 'sixty': 60, 'seventy': 70, 'eighty': 80, 'ninety': 90}
_MULT = {'hundred': 100, 'thousand': 1000, 'million': 1000000, 'billion': 1000000000}
_UNITS = {'years': 'YEARS', 'year': 'YEARS', 'percent': '%', 'kilograms': 'KG', 'kilometres': 'KM', 'kilometers': 'KM',
          'miles': 'MILES', 'people': 'PEOPLE', 'planes': 'PLANES', 'bridges': 'BRIDGES', 'seconds': 'SECONDS',
          'minutes': 'MINUTES', 'hours': 'HOURS', 'days': 'DAYS', 'metres': 'M', 'meters': 'M', 'species': 'SPECIES'}


def number_label(line):
    """(text, cue) for the first spoken number worth a card, or (None, None)."""
    words = [_clean(w) for w in str(line or '').split()]
    raw = [w for w in str(line or '').split()]
    i = 0
    while i < len(words):
        w = words[i]
        if re.fullmatch(r'\d{4}', w) and 1000 <= int(w) <= 2100:
            # a year: "in 2010"
            return w, raw[i]
        if w in _NUM and w not in ('a', 'an') or (w in ('a', 'an') and i + 1 < len(words) and words[i + 1] in _MULT):
            j, total, cur, seen_mult = i, 0, 0, False
            while j < len(words) and (words[j] in _NUM or words[j] in _MULT or words[j] in ('and', 'to')):
                t = words[j]
                if t in _NUM:
                    if t == 'to' or (cur and words[j - 1] == 'to'):
                        pass
                    cur += _NUM[t]
                elif t in _MULT:
                    m = _MULT[t]
                    if m >= 1000:
                        total += (cur or 1) * m
                        cur = 0
                    else:
                        cur = (cur or 1) * m
                    seen_mult = True
                elif t == 'to' and j + 1 < len(words) and words[j + 1] in _NUM:
                    # "one to two percent": a range
                    lo = cur
                    hi = _NUM[words[j + 1]]
                    unit = _UNITS.get(words[j + 2]) if j + 2 < len(words) else None
                    if unit:
                        return '%d-%d%s' % (lo, hi, unit if unit == '%' else ' ' + unit), raw[i]
                    break
                j += 1
            value = total + cur
            unit = _UNITS.get(words[j]) if j < len(words) else None
            ago = ' AGO' if (j + 1 < len(words) and words[j + 1] == 'ago') else ''
            if seen_mult and value >= 100 and unit:
                # only with a unit: a bare "three hundred thousand" was making a
                # card that contradicted the next sentence ("...has managed three")
                txt = '{:,}'.format(value) + (('' if unit == '%' else ' ') + unit if unit else '') + ago
                return txt, raw[i]
            if unit == '%' and value:
                return '%d%%' % value, raw[i]
            if unit and value >= 10:
                return '%d %s' % (value, unit), raw[i]
            i = max(j, i + 1)
            continue
        i += 1
    return None, None


# ------------------------------------------------------------- cutting
EMOTIONAL = {'shock', 'sad', 'angry', 'awkward', 'confused', 'tired', 'strain', 'exhausted',
             'worried', 'panic', 'scared', 'yell', 'cry', 'love', 'laugh', 'dead', 'manic', 'happy'}


def _clean(w):
    return re.sub(r"[^a-z0-9']", '', str(w).lower())


def autocut(beats):
    """Cut the video when the script did not.

    A script that says `[shot] wide` on every line (or nothing at all) has
    not been cut; it has been left on a tripod. The channels that grow do
    not do that - a new framing every few seconds is most of what makes an
    animated explainer feel edited. So when the shots are uniform, each
    spoken beat gets one: wide to establish a new place, then mid and close
    by who is on screen and what the line is doing, never the same framing
    twice in a row, and a long line cut in two on a word in its middle.
    A script that varies its own shots is left exactly as written.
    """
    spoken = [b for b in beats if b.get('line') and b.get('chars') and b.get('bg') not in ('card', 'black')]
    if len(spoken) < 4:
        return False
    shots = [str(b.get('shot') or 'wide') for b in spoken]
    if max(shots.count(x) for x in set(shots)) < 0.85 * len(shots):
        return False
    last_bg, last_shot, run = None, None, 0
    for b in beats:
        bg = b.get('bg')
        if bg is None:
            continue
        if bg != last_bg:
            last_bg, last_shot, run = bg, None, 0
        if not (b.get('line') and b.get('chars')) or bg in ('card', 'black') or b.get('diagram') or b.get('chart'):
            continue
        chars = b['chars']
        n = len(chars)
        spk = str(b.get('speaker') or '').lower()
        who = next((c for c in chars if str(c[0]).lower() == spk), chars[0])
        mood = str(who[3]).lower() if len(who) > 3 else 'neutral'
        words = [w for w in str(b['line']).split() if w]
        explain = bg == 'explain'
        if last_shot is None:
            choice = 'mid' if (n == 1 and explain) else 'wide'
        elif n == 1:
            choice = 'close' if (mood in EMOTIONAL or len(words) <= 7) else 'mid'
            if choice == last_shot:
                choice = 'mid' if choice == 'close' else 'close'
            if run >= 3 and choice == 'mid' and not explain:
                choice, run = 'wide', -1
        elif n == 2:
            choice = 'close' if (spk not in ('narr', '') and mood in EMOTIONAL) else 'mid'
            if choice == last_shot:
                choice = 'wide' if choice == 'mid' else 'mid'
        else:
            choice = 'mid' if last_shot != 'mid' else 'wide'
        b['shot'], b['_autoshot'] = choice, True
        # a long line does not sit on one framing: cut on a word past the middle
        if len(words) >= 12 and not b.get('shots'):
            k = int(len(words) * 0.55)
            cue = next((words[j] for j in range(k, len(words)) if _clean(words[j]) and len(_clean(words[j])) > 2), None)
            second = {'wide': 'mid', 'mid': 'close', 'close': 'mid'}[choice]
            if cue:
                b['shots'] = [[choice, None], [second, cue]]
                last_shot = second
            else:
                last_shot = choice
        else:
            last_shot = choice
        run += 1
    return True


# ------------------------------------------------------------- direct()
def _line_end(line):
    s = str(line or '').strip()
    return s[-1] if s else ''


def direct(beats):
    """Fill in actions, world and inserts for every beat that has none.

    Runs once, after the parser, on the whole list - so an effect that
    started three lines ago in the same place is still going, and a person
    who was thrown in the last line is still in the air at the top of this
    one. Hand-written directives are never touched.
    """
    if not any(_pack_draws(b) for b in beats):
        autocut(beats)          # (an afterdeath-pack script frames every shot itself)
    import reader as RD
    import sets as SETS_
    world_now = []           # [effect, strength] carried across beats of a scene
    rd_cast = None           # reader.Cast for the scene: roles, hero, who 'they' was
    posture = {}             # name -> lying action held until something ends it
    override = {}            # name -> action the reader moved a carried [do] on to
    act_now = {}             # name -> action carried across beats
    last_bg = None
    last_place = None
    last_plate = None
    last_key = None
    for b in beats:
        bg = b.get('bg')
        if bg is None:
            continue
        scene_key = (bg, b.get('look'), b.get('state'))
        if bg != last_bg:
            world_now, act_now = [], {}
        place = (bg, SETS_.set_of(b.get('plate'), bg) or b.get('plate'))
        is_card0 = bg in ('card', 'black', 'anatomy') or b.get('diagram') or b.get('chart')
        if place != last_place and not is_card0:
            # a new set (the ward after the theatre): the cast starts again,
            # and the weather does not follow them in. A diagram in between
            # is not a change of place.
            rd_cast, posture, override = None, {}, {}
            act_now = {}
            if last_place is not None and (b.get('plate') or '') != (last_plate or ''):
                world_now = []
        last_plate = b.get('plate') if not is_card0 else last_plate
        last_bg = bg
        if not is_card0:
            last_place = place
        chars = b.get('chars') or []
        names = [str(c[0]).lower() for c in chars]
        line = b.get('line') or ''
        spk = str(b.get('speaker') or '').lower()
        is_card = bg in ('card', 'black') or b.get('diagram') or b.get('chart')

        # ---- explicit directives carry; otherwise read the line
        explicit_act = b.get('actions')
        explicit_world = b.get('world')
        action, world, strength, cue = read_line(line)

        # a [react] with an action pose is an action from its cue word
        react_acts = {}
        for rc in (b.get('react') or []):
            if len(rc) >= 2:
                ra = _POSE_ACTIONS.get(str(rc[1]).lower())
                if ra:
                    react_acts[str(rc[0]).lower()] = [ra, rc[3] if len(rc) > 3 and rc[3] else None]

        # ---- world
        if b.get('plate') and not names and explicit_world is None:
            # a painted picture IS the shot: the room is not on screen, so nothing
            # of the room's (blood, waves, shaking, leaves) is drawn over it
            world, world_now = None, []
        if explicit_world is not None:
            w = [list(x) for x in explicit_world]
            world_now = [[x[0], x[2] if len(x) > 2 else 1.0] for x in w if x and x[0] != 'off']
        else:
            if world == 'blood' and bg in ('lab', 'explain', 'office', 'classroom', 'library', 'studio', 'creatorstudio'):
                world = None                     # talked about, not happening here
            if world and not is_card:
                # a new effect replaces the old one in the same place; `still`
                # and `dark` sit on top of whatever was happening
                if world in ('still', 'dark'):
                    world_now = [x for x in world_now if x[0] not in ('still', 'dark')] + [[world, strength or 1.0]]
                else:
                    world_now = [[world, strength or 1.0]]
                b['world'] = [[world, cue, strength or 1.0]] + [[x[0], None, x[1]] for x in world_now if x[0] != world]
            elif world_now and not is_card:
                world_now = [x for x in world_now if x[0] not in ('blood', 'flee')]   # one-beat effects
                b['world'] = [[x[0], None, x[1] * 0.85] for x in world_now] or None
                # effects fade as lines go by unless the line feeds them
                world_now = [[x[0], x[1] * 0.85] for x in world_now if x[1] * 0.85 > 0.3]

        # ---- the reader: who does what, from the sentence itself
        rd_acts, rd_holds = {}, {}
        if line and not is_card and names:
            roles = dict(b.get('roles') or {})
            hero = next((nm for nm, r in roles.items() if r == 'you' and nm in names), None) or names[0]
            set_name = SETS_.set_of(b.get('plate'), bg)
            roles, guessed = SETS_.guess_roles(names, hero, roles, set_name)
            rd_acts, rd_holds, rd_cast = RD.read_beat(line, names, roles, hero, spk if spk in names else None, set_name, rd_cast, guessed)
            b['_roles'] = dict(rd_cast.roles) if rd_cast else roles
            b['_set'] = set_name
        if explicit_act is not None:
            act_now = {k: v[0] for k, v in explicit_act.items() if v and v[0] != 'off'}
            if b.get('_do_fresh'):
                # a [do] on this very beat: the script's word is final, and it
                # ends whatever the reader had moved people on to
                for nm in explicit_act:
                    override.pop(nm, None)
            acts = {k: list(v) for k, v in explicit_act.items() if v}
            for nm, av in override.items():
                if nm in names and nm not in rd_acts:
                    acts[nm] = [av, None]
            for nm, ch in rd_acts.items():
                if nm in explicit_act and b.get('_do_fresh'):
                    continue
                acts[nm] = list(ch)
                if nm in explicit_act:
                    override[nm] = ch[0]
            if acts:
                b['actions'] = acts
            act_now = {k: v[0] for k, v in acts.items() if v and v[0] != 'off'}
        else:
            acts = {}
            targets = names if (spk in ('narr', '') or spk not in names) else [spk]
            if not action and not is_card:
                # the pose the script wrote is one of the ones that are really actions
                for c in chars:
                    pa = _POSE_STAGES.get(str(c[2]).lower()) if len(c) > 2 else None
                    if pa:
                        acts[str(c[0]).lower()] = [pa, None]
                if acts:
                    act_now = {k: v[0] for k, v in acts.items()}
            if action and not is_card and rd_acts:
                # the reader read the sentence and knows WHO. But a wave, a
                # blast or a quake in the line beats a weak read for the hero
                # ("you say... as the wall of water arrives" is a cover, not a talk)
                big = world in ('fly', 'return', 'wave', 'tsunami', 'tilt', 'rumble', 'strike', 'debris', 'blizzard', 'wind', 'flash') and explicit_world is None
                hero0 = names[0]
                strong = action in ('tumble', 'brace', 'cover', 'stumble', 'hang', 'dragged', 'slide', 'cower', 'flee', 'sink', 'float', 'fall', 'crawl', 'holdon', 'shiver')
                if big and strong and (rd_acts.get(hero0) or [None])[0] in RD.WEAK:
                    rd_acts[hero0] = [action, cue]
                if big:
                    # and everybody the line gave nothing to reacts to it
                    for nm in names:
                        if nm not in rd_acts:
                            rd_acts[nm] = [action if action in ('tumble', 'brace', 'cover', 'stumble', 'listen', 'shiver', 'hang', 'cower') else 'cover', cue]
                action = None
            if action and not is_card:
                chain = [x for pair in read_line.chain for x in pair] or [action, cue]
                if action in SOLO_ACTIONS and spk in ('narr', ''):
                    # one person does this (the subject: the first on stage,
                    # or whoever the line names); the others keep their pose
                    named = [nm for nm in names if re.search(r'\b' + re.escape(nm) + r'\b', line, re.I)]
                    targets = named[:1] if named else names[:1]
                if action in PAIR_ACTIONS:
                    # the subject (named, or first on stage) does one half,
                    # everyone else the other: eat/give, limp/help, knap/watch
                    named = [nm for nm in names if re.search(r'\b' + re.escape(nm) + r'\b', line, re.I)]
                    subj = named[:1] if named else names[:1]
                    one, rest = PAIR_ACTIONS[action]
                    for nm in names:
                        acts[nm] = [one if nm in subj else rest, cue]
                    chain = []
                for nm in (targets if chain else []):
                    acts[nm] = list(chain)
                # the others on screen react to the same thing, a beat later
                if action not in SOLO_ACTIONS and action not in PAIR_ACTIONS:
                    for nm in names:
                        if nm not in acts:
                            acts[nm] = [action if action in ('tumble', 'brace', 'cover', 'stumble', 'listen') else 'cower', cue]
                act_now = {k: v[0] for k, v in acts.items()}
            for nm, ra in react_acts.items():
                # the script's [react] is the first action; anything the line
                # says happens after it still follows
                acts[nm] = list(ra) + list(acts.get(nm, [])[2:])
                act_now[nm] = ra[0]
            if not action and act_now and not is_card:
                # still going from the last line, without a cue
                for nm in names:
                    if nm in act_now and nm not in acts:
                        acts[nm] = [act_now[nm], None]
                # an action wears off after one carried line unless the line
                # keeps it alive
                act_now = {}
            # the reader's word beats the first-on-stage guess: it knows WHO
            for nm, ch in rd_acts.items():
                acts[nm] = list(ch)
                act_now[nm] = ch[0]
            if acts:
                b['actions'] = acts
        # ---- posture: somebody lying down stays lying until the line gets
        # them up. The surgeon cutting does not make the patient stand.
        if line and not is_card:
            acts = b.get('actions') or {}
            for nm in names:
                a = (acts.get(nm) or [None])[0]
                if a == 'liebed' and b.get('_set') in ('hospital', 'corridor'):
                    a = acts[nm][0] = 'lietable'          # "put to sleep" in a theatre is the table
                cur = posture.get(nm)
                if a and a != 'off':
                    draw, nxt = RD.posture_next(cur, a)
                    if draw != a:
                        acts[nm] = [draw, acts[nm][1] if draw != cur else None]
                    if nxt:
                        posture[nm] = nxt
                    else:
                        posture.pop(nm, None)
                elif cur:
                    acts[nm] = [cur, None]
            # role business: a nurse with nothing to do watches the monitor.
            # The speaker with nothing to do talks.
            rl = b.get('_roles') or {}
            hero = next((nm for nm, r in rl.items() if r == 'you' and nm in names), None) or (names[0] if names else None)
            for nm in names:
                if acts.get(nm) and acts[nm][0] and acts[nm][0] != 'off':
                    continue
                biz = 'talk' if nm == spk else SETS_.business(rl.get(nm) or ('you' if nm == hero else None), b.get('_set'))
                if biz and nm not in posture:
                    acts[nm] = [biz, None]
                    b['_auto_business'] = True
                    if biz in RD.LYING or biz in RD.BED:
                        posture[nm] = biz
            if acts:
                b['actions'] = acts
            # objects the line put in a hand stay there for the scene
            if rd_holds:
                hd = dict(b.get('holds') or {})
                for nm, ob in rd_holds.items():
                    hd.setdefault(nm, ob)
                b['holds'] = hd
        # ---- inserts: a named thing gets its picture, plus a whoosh
        story_still = bool(b.get('plate')) and not names      # a painted picture IS the shot: no pop-ups over its faces
        if _pack_draws(b):
            story_still = True        # an afterdeath-pack action draws its own exact pictures and numbers
        if line and not is_card and not story_still and not b.get('icon') and not b.get('social') and not b.get('title') and not b.get('list'):
            shown_by_world = {'footprints', 'smoke', 'deer', 'flee'} & {w[0] for w in (b.get('world') or [])}
            avoid = set()
            if shown_by_world:
                avoid |= {'footprints', 'smoke', 'deer'}
            if any(str(h).lower() in ('spear', 'javelin', 'lance') for h in (b.get('holds') or {}).values()):
                avoid.add('spearicon')
            if any(str((v or [''])[0]) in ('knap', 'teach', 'watch') for v in (b.get('actions') or {}).values()):
                avoid.add('flakeicon')            # the flake is coming off the core on screen already
            if any(str((v or [''])[0]) in ('firedrill', 'tend') for v in (b.get('actions') or {}).values()):
                avoid.add('flame')
            ic, at = insert_for(line, avoid=avoid, bg=bg)
            if ic:
                b['icon'], b['iconat'], b['iconquiet'] = ic, at, False
                b['_auto_icon'] = True
        if line and not is_card and not story_still and not b.get('label') and not b.get('title') and not b.get('list'):
            # (a painted picture IS the shot: no number cards over it either)
            txt, at = number_label(line)
            if txt:
                b['label'], b['labelat'], b['_auto_label'] = txt, at, True
        # ---- a question or a shout wants a face: mark it for the camera
        if line and _line_end(line) in '?!' and not is_card and chars:
            b['_punch'] = True
        last_key = scene_key
    return beats


# ---- the pleasure pack (vm/pack_pleasure.py): music, cave art, beer,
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


def _pack_draws(b):
    """True when somebody on this beat does an afterdeath-pack action (in any
    step of a chain): those draw their own icons, numbers and labels, so the
    automatic pop-ups and number cards would only double them up."""
    own = set()
    try:
        import pack_afterdeath as _PA0
        own |= set(_PA0.ACTIONS)
    except ImportError:
        pass
    try:
        import pack_pleasure as _PP0
        own |= set(getattr(_PP0, 'STORY', {}))       # the storyteller cut draws its own pictures too
    except ImportError:
        pass
    for v in (b.get('actions') or {}).values():
        for j in range(0, len(v or []), 2):
            if str(v[j]) in own:
                return True
    return False


# ---- the afterdeath pack (vm/pack_afterdeath.py): the body on a hospital
# bed, a morgue table, the ground; the skin changing colour; the scientist's
# boards. Added words never replace an existing one.
try:
    import pack_afterdeath as _PA
    for _k, _v in _PA.ACTIONS.items():
        ACTIONS.setdefault(_k, _v)
    ACTION_NAMES = [k for k in ACTIONS if k != 'off']
    SOLO_ACTIONS |= set(_PA.ACTIONS)
except ImportError:
    pass
