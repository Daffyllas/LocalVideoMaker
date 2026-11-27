# -*- coding: utf-8 -*-
"""Sets and roles: the reusable half of staging.

A story is a place and the people in it. The place comes from the Lab as
a plate; the PEOPLE need to know who they are, because "the nurse tapes
the line in" can only be staged if somebody on stage IS the nurse.

    [role] lena nurse, mary kid, sam you       in the script, or

nothing at all, and the set guesses: a hospital plate with sam, lena and
pal on stage makes sam the patient, lena the anaesthetist, pal the nurse,
in that order, because that is what a hospital story is.

Every role has BUSINESS: what that person does when the line gives them
nothing. A nurse does not stand in the theatre; she watches the monitor.
That is the difference between a crowd and a cast.
"""
import re

# every word the narrator might use for a role -> the role's name
ROLE_WORDS = {
    'you': 'you', 'hero': 'you', 'protagonist': 'you', 'lead': 'you', 'patient': 'you', 'me': 'you',
    'nurse': 'nurse', 'nurses': 'nurse', 'sister': 'nurse', 'matron': 'nurse',
    'anaesthetist': 'anaesthetist', 'anesthetist': 'anaesthetist', 'anesthesiologist': 'anaesthetist',
    'anaesthesiologist': 'anaesthetist', 'gasman': 'anaesthetist', 'gas': 'anaesthetist',
    'surgeon': 'surgeon', 'surgeons': 'surgeon',
    'doctor': 'doctor', 'doctors': 'doctor', 'doc': 'doctor', 'medic': 'doctor', 'physician': 'doctor', 'gp': 'doctor',
    'paramedic': 'paramedic', 'paramedics': 'paramedic', 'ambulance': 'paramedic',
    'porter': 'porter', 'porters': 'porter', 'orderly': 'porter',
    'kid': 'kid', 'kids': 'kid', 'child': 'kid', 'children': 'kid', 'boy': 'kid', 'girl': 'kid',
    'son': 'kid', 'daughter': 'kid', 'toddler': 'kid', 'baby': 'kid', 'little one': 'kid',
    'mum': 'mother', 'mom': 'mother', 'mother': 'mother', 'mam': 'mother', 'ma': 'mother',
    'dentist': 'doctor', 'dad': 'father', 'father': 'father', 'pa': 'father',
    'wife': 'partner', 'husband': 'partner', 'partner': 'partner', 'girlfriend': 'partner', 'boyfriend': 'partner',
    'friend': 'friend', 'friends': 'friend', 'mate': 'friend', 'buddy': 'friend', 'pal': 'friend',
    'stranger': 'stranger', 'person': 'stranger', 'man': 'stranger', 'woman': 'stranger', 'guy': 'stranger', 'someone': 'stranger',
    'somebody': 'stranger', 'passerby': 'stranger', 'tourist': 'stranger',
    'lifeguard': 'lifeguard', 'lifeguards': 'lifeguard',
    'cop': 'police', 'cops': 'police', 'police': 'police', 'officer': 'police', 'policeman': 'police',
    'soldier': 'soldier', 'soldiers': 'soldier', 'guard': 'soldier', 'guards': 'soldier',
    'teacher': 'teacher', 'student': 'student', 'students': 'student',
    'neighbour': 'neighbour', 'neighbor': 'neighbour', 'neighbours': 'neighbour', 'neighbors': 'neighbour',
    'pilot': 'pilot', 'driver': 'driver', 'captain': 'captain', 'crew': 'crew',
    'scientist': 'scientist', 'scientists': 'scientist', 'researcher': 'scientist', 'professor': 'scientist',
    'hunter': 'hunter', 'hunters': 'hunter', 'elder': 'elder', 'chief': 'elder', 'shaman': 'elder',
    'reporter': 'reporter', 'journalist': 'reporter', 'presenter': 'reporter',
    'staff': 'staff', 'team': 'staff', 'everyone': 'all', 'everybody': 'all', 'people': 'all', 'crowd': 'all',
    'family': 'all', 'others': 'others', 'rest': 'others',
}
# roles that answer to a wider word: "the doctor" can be the anaesthetist
ROLE_FAMILY = {
    'doctor': ('doctor', 'anaesthetist', 'surgeon', 'paramedic'),
    'staff': ('nurse', 'anaesthetist', 'surgeon', 'doctor', 'porter', 'paramedic', 'crew', 'soldier', 'police', 'lifeguard'),
    'stranger': ('stranger', 'neighbour', 'friend', 'crew'),
    'kid': ('kid',),
}

# what a role does when the line gives it nothing (None = keep the pose)
ROLE_BUSINESS = {
    'nurse': 'watchmonitor', 'anaesthetist': 'attend', 'surgeon': 'cut', 'doctor': 'watchmonitor',
    'paramedic': 'attend', 'porter': 'pushtrolley',
    'kid': 'holdon', 'mother': 'holdon', 'father': 'gaze', 'partner': 'holdon',
    'lifeguard': 'gaze', 'police': 'wave_at', 'soldier': 'gaze', 'captain': 'gaze', 'pilot': 'watchmonitor',
    'scientist': 'watchmonitor', 'reporter': 'talk', 'teacher': 'talk', 'hunter': 'track', 'elder': 'talk',
    'driver': 'push', 'crew': 'carry', 'neighbour': 'gaze', 'friend': 'gaze', 'stranger': 'gaze', 'student': 'watch',
}
# business by role AND place: a doctor in a corridor talks, in theatre attends
PLACE_BUSINESS = {
    'hospital': {'nurse': 'watchmonitor', 'anaesthetist': 'attend', 'surgeon': 'cut', 'doctor': 'watchmonitor', 'porter': 'pushtrolley', 'you': 'lietable'},
    'ward': {'you': 'gown', 'nurse': 'talk', 'anaesthetist': 'talk', 'surgeon': 'talk', 'doctor': 'talk', 'porter': 'pushtrolley', 'partner': 'holdon'},
    'corridor': {'you': 'lietable', 'nurse': 'pushtrolley', 'anaesthetist': 'talk', 'surgeon': 'talk', 'doctor': 'talk', 'porter': 'pushtrolley', 'partner': 'holdon'},
    'beach': {'lifeguard': 'gaze', 'kid': 'sitsand', 'friend': 'sitsand', 'partner': 'sitsand', 'stranger': 'gaze'},
    'home': {'kid': 'checkphone', 'partner': 'checkphone', 'mother': 'talk', 'father': 'checkphone', 'friend': 'talk'},
    'street': {'stranger': 'checkphone', 'friend': 'gaze', 'police': 'wave_at', 'kid': 'holdon'},
    'wild': {'hunter': 'track', 'elder': 'tend', 'kid': 'holdon', 'friend': 'gaze', 'partner': 'gaze', 'mother': 'holdon', 'stranger': 'gaze'},
}

# a set: the words in a plate or scene name that mean it, and the roles a
# cast takes there when the script does not say (hero first, then these)
SETS = {
    'corridor': dict(words=('corridor', 'doors', 'hallway', 'lift', 'elevator', 'stairs'),
                     roles=('porter', 'nurse', 'doctor', 'partner')),
    'hospital': dict(words=('theatre', 'theater', 'surgery', 'operating', 'hospital', 'anaesthetic', 'scrub', 'icu', 'clinic', 'ether_dome', 'boston_1846', 'brain_lab'),
                     roles=('anaesthetist', 'nurse', 'surgeon', 'porter')),
    'ward':     dict(words=('ward', 'recovery', 'waiting', 'bay', 'bed', 'hospital_front', 'prep_bay', 'prep'),
                     roles=('anaesthetist', 'nurse', 'doctor', 'partner')),
    'beach':    dict(words=('beach', 'shore', 'coast', 'sea', 'pier', 'waterfront', 'harbour', 'harbor', 'promenade', 'sand', 'boardwalk', 'island'),
                     roles=('partner', 'kid', 'lifeguard', 'stranger')),
    'home':     dict(words=('living', 'kitchen', 'bedroom', 'home', 'house', 'flat', 'apartment', 'garden', 'porch', 'hall', 'bathroom', 'garage', 'basement'),
                     roles=('partner', 'kid', 'mother', 'father')),
    'street':   dict(words=('street', 'road', 'city', 'town', 'square', 'crossing', 'station', 'bus', 'car', 'highway', 'motorway', 'bridge', 'rooftop', 'mall', 'shop', 'store', 'office', 'school'),
                     roles=('friend', 'stranger', 'police', 'kid')),
    'wild':     dict(words=('steppe', 'cave', 'forest', 'wood', 'river', 'lake', 'mountain', 'valley', 'desert', 'tundra', 'ice', 'snow', 'camp', 'plain', 'ridge', 'jungle', 'field', 'hill', 'hilltop', 'high', 'lookout', 'summit', 'cliff'),
                     roles=('friend', 'hunter', 'kid', 'elder')),
}


def role_of(word):
    return ROLE_WORDS.get(str(word or '').lower().strip())


def set_of(*names):
    """The set a plate or scene name belongs to, or None."""
    for nm in names:
        s = re.sub(r'[^a-z0-9]+', ' ', str(nm or '').lower())
        toks = set(s.split())
        for set_name, d in SETS.items():
            for w in d['words']:
                if w in toks or (('_' in w or ' ' in w) and w.replace('_', ' ') in s):
                    return set_name
    return None


def guess_roles(cast, hero, roles, set_name):
    """Fill in roles nobody declared: the cast, in order, takes the set's roles.
    Returns (roles, the names whose role was guessed)."""
    out = dict(roles)
    guessed = []
    if not set_name:
        return out, guessed
    free = [r for r in SETS[set_name]['roles'] if r not in out.values()]
    for nm in cast:
        if nm == hero or nm in out:
            continue
        if free:
            out[nm] = free.pop(0)
            guessed.append(nm)
    return out, guessed


def business(role, set_name):
    if not role:
        return None
    return (PLACE_BUSINESS.get(set_name or '') or {}).get(role) or ROLE_BUSINESS.get(role)


TRADES = (
    ('nurse', 'anaesthetist', 'surgeon', 'doctor', 'porter', 'paramedic', 'dentist'),
    ('kid', 'mother', 'father', 'partner', 'friend', 'neighbour', 'stranger'),
    ('police', 'soldier', 'lifeguard', 'captain', 'pilot', 'driver', 'crew'),
    ('hunter', 'elder', 'teacher', 'scientist', 'student', 'reporter'),
)


def same_trade(a, b):
    return any(a in t and b in t for t in TRADES)


def matches(role, wanted):
    """Does somebody with `role` answer to the word `wanted`?"""
    if role == wanted:
        return True
    return role in ROLE_FAMILY.get(wanted, ())
