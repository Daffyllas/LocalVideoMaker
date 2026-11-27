# -*- coding: utf-8 -*-
"""Builds scripts/jealous.txt and plates/jealous_copy.txt - "Were Ancient Humans Jealous?"
(Hypothesis.Animated, storyteller voice, funny, one sentence per beat).
No new pictures are painted: every background is an existing cartoon plate
(pleasure / afterdeath videos), copied into plates\\jealous by MAKE_JEALOUS_VIDEO.bat.

    python tools/build_jealous.py <out_root>
"""
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

HEAD = """TITLE: Were Ancient Humans Jealous?
PLATES: jealous
COVER: WERE CAVEMEN | JEALOUS? | (the answer is older than us)
FORMAT: 16x9
STYLE: inkline
CAMERA: off
COLOUR: vivid
CAPTIONS: off
MUSIC: playful
SOUNDS: on
VOICE: narrator | eleven:Eric
PACE: 0.95
CAST: grug | stick | short | black | pale | loincloth
CAST: una | skirt | long | black | pale | gatherer
CAST: bo | stick | curly | brown | pale | hides | beard
CAST: kid | child | short | black | tan | loincloth
CAST: doc | stick | short | brown | pale | labcoat | glasses
CAST: indy | stick | short | brown | tan | explorer
CAST: rich | stick | short | black | olive | king | beard
CAST: ea | stick | short | black | olive | sumerian | beard
CAST: ra | stick | short | black | bronze | egyptian
CAST: nikos | stick | curly | black | olive | toga | beard
CAST: kalli | skirt | bun | black | olive | toga
CAST: vesp | stick | short | grey | pale | toga
CAST: julia | skirt | bun | brown | pale | toga
CAST: cat | stick | curly | brown | pale | toga
CAST: nea | stick | short | black | pale | hides | beard | height:0.9
CAST: zana | skirt | long | brown | pale | gatherer
# "Were Ancient Humans Jealous?" - storyteller cut, same voice and mood as sleep /
# toilet / injury: calm, second person, short sentences, no contractions, dry humour,
# a yes/no question in the hook answered at the end, a reality check, a mid-video
# subscribe. ONE SENTENCE PER BEAT.
# Facts (checked): dogs - Harris & Prouvost, PLOS ONE 2014: 36 dogs, owners played with a
# stuffed animated dog, a jack-o'-lantern and a pop-up book; about a third tried to get
# between owner and toy dog, about a quarter snapped at it; titi monkeys - Maninger, Bales
# et al., Frontiers in Ecology and Evolution 2017: males watching their partner with a
# stranger male, more activity in the cingulate cortex (social pain) and lateral septum,
# testosterone and cortisol up; capuchins - Brosnan & de Waal, Nature 2003: cucumber vs
# grapes, the cheated monkey refused or threw the cucumber; infants show jealousy-like
# reactions by about six months (Hart & Carrington 2002); !Kung "insulting the meat"
# (R. B. Lee, "Eating Christmas in the Kalahari", 1969); !Kung meat belongs to the
# owner of the arrow and hunters lend arrows; partible paternity in lowland South America,
# Bari children with secondary fathers more likely to survive (Beckerman et al. 1998);
# Hammurabi laws 129 and 132 (adultery: both bound and thrown in the water unless the
# husband pardons; a wife only accused jumps into the river); Ptahhotep's maxims warn men
# visiting a house to keep away from the women; ancient Greek binding spells on lead
# tablets (katadesmoi), some to win a lover or split a couple; Hera's jealousy in myth;
# Augustus' Lex Julia de adulteriis (18 BC) and the exile of his daughter Julia to
# Pandateria (2 BC).
"""

PLATE_SOURCES = {
    "pl_cave_fire": "pleasure", "pl_cave_slab": "pleasure", "pl_campfire": "pleasure", "pl_dig": "pleasure",
    "pl_lab": "pleasure", "pl_museum": "pleasure", "pl_egypt_hall": "pleasure", "pl_sulawesi": "pleasure",
    "pl_mesopotamia": "pleasure", "pl_sumer_stage": "pleasure", "pl_roman_bath": "pleasure", "pl_cave_sunset": "pleasure",
    "pl_wheat": "pleasure", "pl_raqefet": "pleasure",
    "ad_forest_floor": "afterdeath", "ad_meadow_green": "afterdeath", "ad_hospital_room": "afterdeath",
    "ad_meadow_night": "afterdeath", "ad_lab": "afterdeath",
}

beats = []


def B(line, dos=(), stage=None, scene=None, plate=None, shot="wide", extra=()):
    o = []
    if scene:
        o.append("[scene %s]" % scene)
    if plate:
        o.append("[plate %s]" % plate)
    if stage:
        o.append("[stage] %s" % stage)
    o.append("[world] off")
    o.extend(extra)
    for d in dos:
        o.append("[do] %s" % d)
    o.append("[shot] %s" % shot)
    o.append("[move] still")
    o.append("NARRATOR (neutral): %s" % line)
    beats.append("\n".join(o))


def C(title):
    beats.append("# ============================================ " + title)


# ------------------------------------------------------------ cold open
C("cold open")
B("Imagine you are a caveman, and today you caught a fish.", ["grug fishproud"], "grug", "field", "ad_meadow_green", "wide")
B("A nice one. You carry it home, very proud.", ["grug fishproud proud@proud"], shot="wide")
B("Then another caveman walks in. With a much bigger fish.", ["grug fishproud", "bo bigfish"], "grug, bo", "field", "ad_meadow_green", "wide")
B("And your partner smiles at him.", ["una smileat", "bo bigfish"], "una, bo", "field", "ad_meadow_green", "wide")
B("Suddenly, something burns inside your chest.", ["grug jealousburn"], "grug", "field", "ad_meadow_green", "mid")
B("Your face goes hot. Your fists close. You stare at that fish like it insulted your family.", ["grug jealousburn glare@stare"], shot="wide")
B("That feeling has a name. Jealousy.", ["grug greenmonster"], shot="mid", extra=["[cue] Jealousy | label JEALOUSY"])
B("Your heart beats faster. Your stomach drops. Your brain treats it like a danger.", ["grug heartpound"], shot="wide")
B("Jealousy is the fear of losing what you have.", ["una shrug", "grug mateguard"], "una, grug", "field", "ad_meadow_green", "wide")
B("Envy is wanting what someone else has. Like that fish.", ["grug envyfish", "bo bigfish"], "grug, bo", "field", "ad_meadow_green", "wide")
B("But here is the question.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid")
B("Did cavemen really feel it? Or did we invent jealousy later, with houses, money and marriage?", ["grug shrug"], shot="wide", extra=["[pop question above]"])
beats.append("[title] WERE ANCIENT HUMANS | JEALOUS?")
B("But first, a quick yes or no in the comments.", ["grug pointup readcomments@comments"], "grug", "cave", "pl_cave_slab", "mid")
B("Were ancient humans jealous, just like us?", ["grug jealousburn"], shot="wide", extra=["[pop question above]"])
B("Hold on to that answer. I am asking again at the end.", ["grug pointup proud@end"], shot="mid")

# ------------------------------------------------------------ animals
C("animals")
B("Let us start somewhere surprising. With your dog.", ["doc dogpet"], "doc", "living", "ad_hospital_room", "wide", ["[label] ANIMALS"])
B("In twenty fourteen, scientists asked dog owners to ignore their dogs, and play with a toy dog instead.", ["doc dogjealous"], shot="wide")
B("A toy dog that barked and wagged its tail.", ["doc dogtoy"], shot="mid")
B("The real dogs did not like it at all.", ["doc dogangry"], shot="wide")
B("About a third tried to push in between their owner and the toy.", ["doc dogshove"], shot="mid")
B("About a quarter of them snapped at it.", ["doc dogsnap"], shot="wide")
B("When the owners played with a pumpkin lantern or a book instead, the dogs barely cared.", ["doc dogbook"], shot="wide")
B("So the dogs were not bored. They were jealous.", ["doc dogsnap gasp@jealous"], shot="wide")
B("Then there are titi monkeys, small monkeys that stay with one partner for life.", ["doc titicouple"], "doc", "forest", "pl_sulawesi", "wide")
B("Scientists let a male watch his partner sit next to a stranger.", ["doc titiwatch"], shot="wide")
B("Then they scanned his brain.", ["doc brainscan"], "doc", "lab", "pl_lab", "wide")
B("The part that lit up is the same part linked to social pain in humans.", ["doc brainpain"], shot="mid")
B("His stress hormone went up. So did his testosterone.", ["doc hormonebars"], shot="wide")
B("And there is envy too, which is jealousy's little cousin.", ["doc greenmonster"], "doc", "lab", "pl_lab", "wide")
B("Two capuchin monkeys did the same task. One got a cucumber. The other got a grape.", ["doc capuchin"], shot="wide")
B("The one with the cucumber looked at the grape, and threw his cucumber right back.", ["doc cucumberthrow"], shot="wide")
B("Same work. Worse pay. He was furious.", ["doc capuangry"], shot="mid")
B("And human babies? By about six months old, many get upset when their mother cuddles a doll.", ["una dollhug", "kid babycry"], "una, kid", "living", "ad_hospital_room", "wide")
B("Nobody teaches them that.", ["kid babycry"], "kid", "living", "ad_hospital_room", "mid")
B("And every parent knows what happens when a second baby arrives.", ["una carrybaby", "kid jealousburn"], "una, kid", "living", "ad_hospital_room", "wide")
B("Suddenly the big brother wants to be carried again too.", ["kid babycry"], "kid", "living", "ad_hospital_room", "wide")
B("Why does that matter?", ["doc shrug"], "doc", "lab", "pl_lab", "mid", ["[pop question above]"])
B("Because if dogs, monkeys and babies feel it, jealousy is much older than the first city.", ["doc timeline"], shot="wide")
B("It is probably older than humans.", ["doc timelineold"], shot="mid")

# ------------------------------------------------------------ why
C("why jealousy exists")
B("So why would nature give us such an uncomfortable feeling?", ["grug jealousburn"], "grug", "field", "ad_meadow_green", "wide", ["[label] WHY?"])
B("Think about life in a small band of hunters and gatherers.", ["grug sitwatch", "una sitwatch", "bo sitwatch", "zana sitwatch"], "grug, una, bo, zana", "field", "pl_campfire", "wide")
B("Raising a child took years. And it took two people, often more.", ["una carrybaby", "grug bringmeat"], "una, grug", "field", "pl_campfire", "wide")
B("Losing your partner could mean losing food, protection, and help with the children.", ["grug losepartner"], "grug", "field", "ad_meadow_green", "wide")
B("So jealousy works like an alarm.", ["grug alarmbell"], shot="mid", extra=["[cue] alarm | label AN ALARM"])
B("Ring, ring. Someone might take what you need.", ["grug alarmbell", "bo smileat"], "grug, bo", "field", "ad_meadow_green", "wide")
B("And the alarm makes you do something about it.", ["una shrug", "grug mateguard", "bo bigfish"], "una, grug, bo", "field", "ad_meadow_green", "wide")
B("Stay closer. Guard more. Look sharper.", ["una shrug", "grug mateguard glare@sharper", "bo bigfish"], shot="wide")
B("Chimpanzees do the same. A big male will chase other males away from a female he wants.", ["doc chimpchase"], "doc", "forest", "ad_forest_floor", "wide")
B("Scientists call it mate guarding. It is not romantic. But it works.", ["doc chimpguard"], shot="mid", extra=["[cue] guarding | label MATE GUARDING"])
B("Most hunter-gatherer marriages were one man and one woman.", ["grug proud", "una proud"], "grug, una", "field", "pl_campfire", "wide")
B("Some men had two wives.", ["una jealousburn", "grug proud", "zana jealousburn"], "una, grug, zana", "field", "ad_meadow_green", "wide")
B("Ask anyone in those families. It did not always go smoothly.", ["una glare", "grug gasp", "zana glare"], shot="wide")

# ------------------------------------------------------------ hunter-gatherers
C("hunter-gatherers")
B("But cavemen did not leave diaries.", ["indy shrug"], "indy", "cave", "pl_dig", "wide", ["[label] HUNTER-GATHERERS"])
B("So scientists study the hunter-gatherers who still live today, to see how people may have lived for most of history.", ["indy binocs shrug@history"], "indy", "field", "pl_cave_sunset", "wide")
B("Among the Kung people of the Kalahari Desert, a lot of arguments started the same way.", ["grug fightrival", "bo fightrival"], "grug, bo", "field", "pl_cave_sunset", "wide")
B("Over love affairs.", ["una kiss", "bo kiss"], "una, bo", "field", "pl_cave_sunset", "wide")
B("Some of those fights became truly dangerous.", ["grug smash", "bo gasp"], "grug, bo", "field", "pl_cave_sunset", "wide")
B("So these groups had clever tricks to keep jealousy and envy from tearing the camp apart.", ["una proud pointup@tricks"], "una", "field", "pl_cave_sunset", "wide")
B("Trick number one. Insult the meat.", ["bo meatbrag"], "bo", "field", "pl_cave_sunset", "wide", ["[label] INSULT THE MEAT"])
B("When a hunter brought home a big animal, nobody said thank you.", ["bo bringmeat", "grug shrug"], "bo, grug", "field", "pl_cave_sunset", "wide")
B("They said, is that all? It is just a bag of bones.", ["grug meatinsult", "bo meatsad"], "grug, bo", "field", "pl_cave_sunset", "wide")
B("A Kung man once explained why.", ["grug politeargue"], "grug", "field", "pl_cave_sunset", "mid")
B("If a young hunter gets too proud, he starts to think he is a chief. And then he might hurt someone.", ["bo crownbrag smash@hurt"], "bo", "field", "pl_cave_sunset", "wide")
B("So they cooled his heart with jokes.", ["grug meatinsult", "bo meatsad"], "grug, bo", "field", "pl_cave_sunset", "wide")
B("Trick number two. Swap arrows.", ["grug arrowswap", "bo arrowswap"], "grug, bo", "field", "pl_cave_sunset", "wide", ["[label] SWAP ARROWS"])
B("The meat belonged to the person who owned the arrow, not the one who shot it.", ["grug proud", "bo bringmeat"], shot="wide")
B("So hunters lent each other arrows, and the credit got shared around.", ["grug handshake", "bo handshake"], shot="wide")
B("Nobody could brag. Nobody had to be jealous.", ["grug bellylaugh", "bo bellylaugh"], shot="wide")
B("Trick number three. Gossip.", ["una gossip", "zana gossip"], "una, zana", "field", "pl_campfire", "wide", ["[label] GOSSIP"])
B("In a camp of thirty people, if someone cheated, everyone knew by sunset.", ["una gossip", "zana gossip"], shot="wide")
B("Gossip was the newspaper, the police and the courtroom, all at once.", ["una gossip", "zana gossip pointlaugh@courtroom"], shot="wide")
B("And in parts of the Amazon, some peoples had an even stranger idea.", ["indy binocs"], "indy", "forest", "pl_sulawesi", "wide")
B("They believed a baby could have more than one father.", ["kid twodads", "grug proud", "bo proud"], "grug, kid, bo", "forest", "pl_sulawesi", "wide", ["[cue] father | label MORE THAN ONE FATHER"])
B("So both men helped to feed and protect the child.", ["kid twodads", "grug bringmeat", "bo bringmeat"], shot="wide")
B("Among the Bari people, children with a second father were more likely to survive.", ["kid kidhold", "grug proud", "bo proud"], shot="wide")
B("Jealousy did not disappear. But rivals became helpers.", ["grug handshake", "bo handshake"], "grug, bo", "forest", "pl_sulawesi", "wide")
B("And here is a fun one.", ["grug gasp"], "grug", "cave", "pl_cave_slab", "mid")
B("Most people alive today carry a little bit of Neanderthal DNA.", ["doc dnahelix"], "doc", "lab", "pl_lab", "wide", ["[cue] Neanderthal | label NEANDERTHAL DNA"])
B("That means, long ago, humans and Neanderthals had children together.", ["una shywave", "nea shywave"], "una, nea", "field", "ad_meadow_green", "wide")
B("Now picture the faces of everyone else in the tribe.", ["grug jealousburn", "bo gasp"], "grug, bo", "field", "ad_meadow_green", "wide")
B("Somebody, somewhere, was definitely jealous.", ["grug greenmonster"], "grug", "field", "ad_meadow_green", "mid")
B("And we know Stone Age people loved deeply, because of how they buried each other.", ["grug kiss", "una kiss"], "grug, una", "field", "ad_meadow_green", "wide")
B("In Italy, archaeologists found two skeletons about six thousand years old, buried in a hug.", ["indy brushskel"], "indy", "cave", "pl_dig", "wide", extra=["[cue] Italy | label ~6,000 YEARS OLD"])
B("They are called the Lovers of Valdaro.", ["doc loverscard"], "doc", "library", "pl_museum", "wide")
B("Where there is love like that, there is usually someone afraid to lose it.", ["grug kiss alarmbell@afraid", "una kiss"], "grug, una", "field", "pl_cave_sunset", "wide")

# ------------------------------------------------------------ reality check + subscribe
C("reality check + subscribe")
B("Now, a reality check.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid", ["[label] REALITY CHECK"])
B("Feelings do not turn into fossils.", ["indy dig_nothing"], "indy", "cave", "pl_dig", "wide")
B("We cannot dig up a jealous thought from forty thousand years ago.", ["indy dig_nothing shrug@thought"], shot="wide")
B("Living hunter-gatherers are not cavemen either. They are modern people, with their own long history.", ["indy binocs shrug@modern"], "indy", "field", "pl_cave_sunset", "wide")
B("So all of this is a careful guess, built from many clues.", ["doc cluewall"], "doc", "lab", "pl_lab", "wide")
B("By the way, if you are enjoying this, hit like and subscribe.", ["grug pointup wincheer@subscribe"], "grug", "cave", "pl_cave_slab", "mid")
B("Do not make the other channels jealous. Actually, do.", ["grug jealousburn bellylaugh@Actually"], shot="wide")

# ------------------------------------------------------------ the first written jealousy
C("written down")
B("The moment people started writing, jealousy showed up almost right away.", ["ea readtablet"], "ea", "library", "pl_mesopotamia", "wide", ["[label] WRITTEN IN STONE"])
B("About three thousand seven hundred years ago, King Hammurabi of Babylon carved his laws into stone.", ["rich lawstone"], "rich", "library", "pl_sumer_stage", "wide", ["[cue] Hammurabi | label HAMMURABI"])
B("And some of them were about cheating.", ["rich lawcheat"], shot="wide")
B("If a married woman was caught with another man, both could be tied up and thrown into the water.", ["rich lawstone riverthrow@thrown"], shot="wide")
B("Unless the husband forgave her. Then the king could forgive the other man too.", ["rich forgive"], shot="wide")
B("And if a wife was only accused, without proof?", ["una gasp"], "una", "field", "ad_meadow_green", "mid", ["[pop question above]"])
B("She could be asked to jump into the river. If she survived, she was innocent.", ["una riverjump"], "una", "field", "ad_meadow_green", "wide")
B("Jealousy, written into the law.", ["rich lawstone"], "rich", "library", "pl_sumer_stage", "mid")
B("In ancient Egypt, a wise man named Ptahhotep wrote advice for young men.", ["ra papyrus"], "ra", "library", "pl_egypt_hall", "wide", ["[cue] Ptahhotep | label PTAHHOTEP"])
B("If you visit a friend's house, he said, stay away from the women there.", ["ra ptahwarn"], shot="wide")
B("Many men have been ruined that way.", ["ra losepartner"], shot="wide")
B("The Egyptians also wrote love poems, more than three thousand years old.", ["ra lovepoem"], shot="wide")
B("And some of them sound a lot like a jealous text message.", ["ra lovepoem jealousburn@jealous"], shot="wide")

# ------------------------------------------------------------ greece and rome
C("greece and rome")
B("The ancient Greeks put jealousy right at the top. In their gods.", ["kalli heraangry"], "kalli", "field", "ad_meadow_green", "wide", ["[label] GREECE"])
B("Hera, queen of the gods, was famous for her jealousy, because her husband Zeus kept falling in love with other women.", ["kalli heraangry", "nikos shywave"], "kalli, nikos", "field", "ad_meadow_green", "wide")
B("In the myths, she punished his lovers again and again.", ["kalli heraangry"], "kalli", "field", "ad_meadow_green", "mid")
B("Real Greeks did something sneakier.", ["kalli shrug"], shot="mid")
B("They scratched spells onto thin sheets of lead, and buried them.", ["kalli cursetablet cursebury@buried"], shot="wide")
B("Some spells were to make someone fall in love with them.", ["kalli curselove"], shot="mid")
B("Others were to break up a couple they were jealous of.", ["kalli cursebreak"], shot="wide")
B("The Greeks even had a word for this feeling. Zelos.", ["kalli greenmonster"], "kalli", "field", "ad_meadow_green", "mid", ["[cue] Zelos | label ZELOS"])
B("From that one word, we get both zeal and jealous.", ["kalli greenmonster pointup@zeal"], shot="wide", extra=["[cue] zeal | label ZEAL + JEALOUS"])
B("Archaeologists have found hundreds of these curse tablets.", ["indy dig_tablet"], "indy", "cave", "pl_dig", "wide")
B("And the Romans? Emperor Augustus made cheating a crime.", ["vesp augustlaw"], "vesp", "tavern", "pl_roman_bath", "wide", ["[label] ROME"])
B("Then his own daughter, Julia, was accused of breaking that law.", ["julia gasp"], "julia", "tavern", "pl_roman_bath", "wide")
B("He did not forgive her. He sent her away to a tiny island.", ["julia exileboat"], "julia", "field", "ad_meadow_green", "wide")
B("Even an emperor could not control jealousy. Not even in his own family.", ["vesp sighpalm"], "vesp", "tavern", "pl_roman_bath", "wide")
B("A Roman poet named Catullus fell in love with a woman he called Lesbia.", ["cat lovepoem"], "cat", "tavern", "pl_roman_bath", "wide")
B("She had other lovers. So he wrote poems about it.", ["cat lovepoem jealousburn@lovers"], shot="wide")
B("His most famous one is only two lines long. I hate her, and I love her, and it is tearing me apart.", ["cat jealousburn heartpound@tearing"], shot="wide")

# ------------------------------------------------------------ the answer
C("the answer")
B("So now, go back to the beginning.", ["grug pointup"], "grug", "field", "ad_meadow_green", "wide")
B("You, a caveman, holding your little fish.", ["grug fishproud"], shot="mid")
B("Your partner smiling at the man with the bigger fish.", ["una smileat", "bo bigfish"], "una, bo", "field", "ad_meadow_green", "wide")
B("Were ancient humans jealous?", ["grug jealousburn"], "grug", "field", "ad_meadow_green", "wide", ["[pop question above]"])
B("Almost certainly, yes.", ["grug wincheer"], shot="mid")
B("Dogs feel it. Monkeys feel it. Babies feel it. Our ancestors felt it too.", ["grug greenmonster"], shot="wide")
B("What changed over time was not the feeling. It was the rules around it.", ["rich lawstone"], "rich", "library", "pl_sumer_stage", "wide")
B("Jealousy can protect love.", ["grug mateguard", "una proud"], "grug, una", "field", "pl_campfire", "wide")
B("But it can also burn the whole camp down.", ["grug campsplit"], "grug", "field", "ad_meadow_green", "wide")
B("And today, we have found a whole new way to feel it.", ["grug phonescroll"], "grug", "cave", "pl_cave_slab", "wide")
B("We scroll through photos of other people's perfect lives, and their perfect fish.", ["grug phonescroll jealousburn@fish"], shot="wide")
B("Our brains are still the brains of hunters, sitting around one small fire.", ["grug sitwatch", "una sitwatch"], "grug, una", "field", "pl_campfire", "wide")
B("Hunters used jokes and swapped arrows. Kings used laws. Greeks used curses.", ["grug meatinsult", "bo meatsad"], "grug, bo", "field", "pl_cave_sunset", "wide")
B("And the best trick of all is still the oldest one.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid")
B("Share the fish.", ["grug sharefish", "bo sharefish"], "grug, bo", "field", "pl_campfire", "wide")
B("So answer me again. Yes or no. Were ancient humans jealous, just like us?", ["grug jealousburn"], "grug", "cave", "pl_cave_slab", "wide", ["[pop question above]"])
B("Tell me in the comments. I read every one.", ["grug readcomments"], shot="mid")
B("And if this made you smile, like the video and subscribe.", ["grug pointup wincheer@subscribe"], shot="wide")
B("Next time you feel that burning in your chest, remember.", ["grug jealousburn"], "grug", "field", "ad_meadow_green", "wide")
B("It is not a bug. It is a very, very old alarm.", ["grug alarmbell"], shot="mid")
beats.append("[music off]\n[plate pl_cave_slab]\n[end] WERE ANCIENT HUMANS JEALOUS? | Yes or no - tell me in the comments.")

script = HEAD + "\n".join(beats) + "\n"
os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "jealous.txt"), "w", encoding="utf-8").write(script)
used = sorted(set(re.findall(r"\[plate (\w+)\]", script)))
open(os.path.join(OUT, "plates", "jealous_copy.txt"), "w").write("\n".join("%s %s" % (PLATE_SOURCES[u], u) for u in used) + "\n")
lines = re.findall(r"^NARRATOR[^:]*:\s*(.*)$", script, re.M)
words = sum(len(x.split()) for x in lines)
print("beats", len(lines), "words", words, "chars", sum(len(x) for x in lines), "minutes ~%.1f" % (words / 158.0))
print("plates", used, "unknown", [u for u in used if u not in PLATE_SOURCES])
