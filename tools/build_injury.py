# -*- coding: utf-8 -*-
"""Builds scripts/injury.txt and plates/injury_copy.txt - "How Did Cavemen Survive Injuries Without Doctors?"
(Hypothesis.Animated, storyteller voice, funny, one sentence per beat).
No new pictures are painted: every background is an existing cartoon plate
(pleasure / afterdeath videos), copied into plates\\injury by MAKE_INJURY_VIDEO.bat.

    python tools/build_injury.py <out_root>
"""
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

HEAD = """TITLE: How Did Cavemen Survive Injuries Without Doctors?
PLATES: injury
COVER: NO DOCTORS. | NO STITCHES. | how did cavemen survive?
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
CAST: nea | stick | short | black | pale | hides | beard | height:0.9
CAST: kid | child | short | black | tan | loincloth
CAST: oetzi | stick | short | brown | pale | hides | beard
CAST: ra | stick | short | black | bronze | egyptian
CAST: kha | stick | short | black | bronze | egyptian
CAST: doc | stick | short | brown | pale | labcoat | glasses
CAST: indy | stick | short | brown | tan | explorer
# "How Did Cavemen Survive Injuries Without Doctors?" - storyteller cut, same voice and
# mood as sleep / toilet: calm, second person, short sentences, no contractions,
# dry humour, a yes/no question in the hook answered at the end, a reality check,
# a mid-video subscribe. ONE SENTENCE PER BEAT. Cartoon, not gory: a cut is a red
# line, a broken bone is a white bone with a crack in a bubble.
# Facts (checked): chimpanzees in Loango, Gabon, put insects on their own and each
# other's wounds (Mascaro et al., Current Biology 2022); the orangutan Rakus,
# Suaq Balimbing, Sumatra, chewed Akar Kuning (Fibraurea tinctoria) leaves, put the
# juice on a face wound and covered it with the leaves, closed in five days
# (Laumer et al., Scientific Reports 2024); yarrow and chamomile in El Sidron
# Neanderthal dental calculus, bitter, little food value (Hardy et al. 2012);
# Achillea named after Achilles; Oetzi (~5,300 yrs) carried birch polypore on a
# leather strip; ant-jaw sutures recorded in India ~3,000 yrs ago and in Greece,
# Algeria and South America into the 1800s-1900s, no proof for the Stone Age
# (Gudger, JAMA 1925, via LITFL); Edwin Smith papyrus: fresh meat on the first day,
# then grease and honey every day; linen strips with honey and flour; linen and
# wood splints from 5th Dynasty tombs, ~4,500 yrs (Med J Aust 2014); medical-grade
# honey today; Neanderthal injuries like rodeo riders, head and neck (Berger &
# Trinkaus 1995); Shanidar 1, Iraq: blow to the left side of the face, likely
# blind in one eye, withered right arm, probably hard of hearing, a limp, lived
# for years; "Tina", Cova Negra, Spain, Neanderthal child with Down syndrome, at
# least six (Science Advances 2024); Liang Tebo, East Kalimantan, Borneo: lower
# left leg amputated, at least 31,000 yrs ago, a child, survived 6-9 more years,
# clean cut, no infection (Maloney et al., Nature 2022); obsidian edges sharper
# than steel scalpels, still used by some surgeons; trepanation 7,000+ yrs, many
# skulls show healing.
"""

PLATE_SOURCES = {
    "pl_cave_fire": "pleasure", "pl_cave_slab": "pleasure", "pl_campfire": "pleasure", "pl_dig": "pleasure",
    "pl_lab": "pleasure", "pl_museum": "pleasure", "pl_egypt_healer": "pleasure", "pl_sulawesi": "pleasure",
    "pl_raqefet": "pleasure", "pl_cave_hands": "pleasure", "pl_cave_sunset": "pleasure",
    "ad_forest_floor": "afterdeath", "ad_meadow_green": "afterdeath", "ad_hospital_room": "afterdeath",
    "ad_winter_field": "afterdeath", "ad_lab": "afterdeath", "ad_meadow_night": "afterdeath",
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
B("Imagine you are a caveman, and you slip on a wet rock.", ["grug slipfall"], "grug", "forest", "ad_forest_floor", "wide")
B("Crack. Your leg is broken.", ["grug legcrack"], shot="wide")
B("You are far from the cave, and it is getting dark.", ["grug crawlhome"], shot="wide")
B("The nearest hospital is about twenty thousand years away.", ["grug nodoctor"], shot="wide")
B("Nobody can stitch you up, and nobody has even heard of germs.", ["grug nostitch"], shot="wide")
B("So how did anyone survive?", ["grug legcrack"], shot="mid", extra=["[pop question above]"])
B("Because they did survive. Ancient skeletons are full of bones that broke, and healed.", ["doc healedbone"], "doc", "lab", "pl_lab", "wide")
beats.append("[title] HOW DID CAVEMEN | SURVIVE INJURIES?")
B("But first, give me a quick yes or no in the comments.", ["grug pointup readcomments@comments"], "grug", "cave", "pl_cave_slab", "mid")
B("Would you survive a broken leg, twenty thousand years ago?", ["grug lyleg"], "grug", "cave", "pl_cave_fire", "wide", ["[pop question above]"])
B("Hold on to that answer. I am asking again at the end.", ["grug pointup proud@end"], "grug", "cave", "pl_cave_slab", "mid")

# ------------------------------------------------------------ animals first
C("animals first")
B("Let us start with a surprise. Humans were not the first doctors.", ["doc binocs"], "doc", "forest", "ad_forest_floor", "wide", ["[label] THE FIRST DOCTORS"])
B("In Gabon, scientists watched wild chimpanzees catch insects.", ["doc chimpcatch"], shot="wide")
B("And press them onto their own wounds.", ["doc chimpbug"], shot="mid")
B("Sometimes, they even did it for another chimp.", ["doc chimphelp"], shot="wide")
B("Nobody is sure why it helps. Maybe the insects calm the pain. Maybe they fight germs.", ["doc chimphelp shrug@sure"], shot="wide")
B("Then, in twenty twenty-four, in Sumatra, an orangutan named Rakus did something even stranger.", ["doc binocs apeleaf@Rakus"], "doc", "forest", "pl_sulawesi", "wide", ["[cue] Rakus | label RAKUS"])
B("He had a nasty wound on his face.", ["doc apeleaf"], shot="mid")
B("So he chewed the leaves of a healing plant.", ["doc apechew"], shot="wide")
B("And rubbed the juice into the wound.", ["doc aperub"], shot="mid")
B("Then he covered it with the chewed leaves, like a bandage.", ["doc apecover"], shot="wide")
B("Five days later, the wound had closed.", ["doc apehealed"], shot="wide", extra=["[cue] Five | label 5 DAYS"])
B("Why does that matter?", ["doc shrug"], shot="mid", extra=["[pop question above]"])
B("Because if apes can do it, our ancestors almost certainly could too.", ["grug pressleaf"], "grug", "forest", "ad_forest_floor", "wide")

# ------------------------------------------------------------ cuts
C("cuts")
B("So, you cut your arm on a sharp stone. What now?", ["grug cutarm"], "grug", "forest", "ad_forest_floor", "wide", ["[label] CUTS"])
B("First, water. Washing a wound is the oldest trick there is.", ["grug washwound"], shot="wide")
B("Then pressure. You press on it until the bleeding slows down.", ["grug pressarm"], shot="mid")
B("And then, plants.", ["grug yarrowpick"], "grug", "field", "ad_meadow_green", "wide")
B("One of them is yarrow, a little white flower people have used to stop bleeding for thousands of years.", ["grug yarrowpick yarrowshow@flower"], shot="mid", extra=["[cue] yarrow | label YARROW"])
B("Its Latin name comes from Achilles, the Greek hero who was said to treat his soldiers with it.", ["grug yarrowshow yarrowhero@Achilles"], shot="wide")
B("And here is the amazing part.", ["nea gasp"], "nea", "cave", "pl_cave_slab", "mid")
B("In a cave in Spain called El Sidron, scientists studied the teeth of Neanderthals.", ["doc toothlook"], "doc", "lab", "pl_lab", "wide", ["[cue] Sidron | label EL SIDRON"])
B("Stuck in the old plaque on their teeth, they found yarrow and chamomile.", ["doc calculus"], shot="mid")
B("Both taste horribly bitter, and neither is good food.", ["nea bitterchew"], "nea", "cave", "pl_cave_slab", "wide")
B("So why would anyone eat them?", ["nea shrug"], shot="mid", extra=["[pop question above]"])
B("Maybe, as medicine.", ["nea bitterchew proud@medicine"], shot="wide")
B("And one Neanderthal from that same cave had a painful abscess in his jaw.", ["nea jawache"], shot="wide")
B("On his teeth, scientists found traces of poplar bark.", ["nea chewbark"], shot="wide")
B("Poplar contains salicylic acid, the natural painkiller that aspirin was later based on.", ["doc aspirin"], "doc", "lab", "pl_lab", "wide", ["[cue] aspirin | label NATURAL ASPIRIN"])
B("They also found a mould that makes penicillin.", ["doc mouldpeek"], shot="mid")
B("Did he know what he was doing?", ["nea chewbark"], "nea", "cave", "pl_cave_slab", "mid", ["[pop question above]"])
B("Nobody can say for sure. But it is hard not to wonder.", ["nea shrug"], shot="wide")
B("Much later, about five thousand three hundred years ago, a man died high in the Alps.", ["oetzi yearspass trudge@man"], "oetzi", "snow", "ad_winter_field", "wide")
B("We call him Otzi, the Iceman.", ["oetzi icewave"], shot="mid", extra=["[cue] Otzi | label OTZI THE ICEMAN"])
B("On a strip of leather, he carried pieces of birch fungus.", ["oetzi fungus"], shot="wide")
B("A fungus that can fight germs. A first aid kit, on a string.", ["oetzi fungusgerm"], shot="mid")
B("He also had more than sixty tattoos, many on the spots where his joints hurt. Maybe an early treatment for pain.", ["oetzi tattoos shrug@Maybe"], shot="wide")

# ------------------------------------------------------------ stitches
C("stitches")
B("But what about a deep cut? How do you close it without stitches?", ["grug cutarm"], "grug", "forest", "ad_forest_floor", "wide", ["[pop question above]"])
B("Here is one answer, and it is not for the faint hearted.", ["grug gasp"], shot="mid")
B("Ants.", ["grug antbite"], shot="mid")
B("You hold a big ant over the cut, and let it bite both sides together.", ["grug pressarm antbite@bite"], shot="wide")
B("Then you twist off its body. The head stays, jaws locked shut.", ["grug antpinch"], shot="wide")
B("One ant, one stitch.", ["grug antline"], shot="mid")
B("To be fair, we cannot prove that cavemen did this.", ["grug shrug"], shot="mid")
B("But people in India wrote about ant stitches about three thousand years ago.", ["indy papyrus"], "indy", "library", "pl_museum", "wide", ["[cue] thousand | label ~3,000 YEARS AGO"])
B("And in some parts of the world, people still used them barely a hundred years ago.", ["grug antline proud@hundred"], "grug", "forest", "ad_forest_floor", "wide")
B("Other people used something sweeter. Honey.", ["una honeypot"], "una", "field", "ad_meadow_green", "wide")
B("Honey kills germs and keeps a wound clean and moist.", ["una honeypot proud@moist"], shot="mid")
B("Hospitals still use special medical honey today.", ["doc medhoney"], "doc", "living", "ad_hospital_room", "wide")
B("And the ancient Egyptians wrote it all down.", ["ra papyrus"], "ra", "library", "pl_egypt_healer", "wide")
B("Their surgery scroll is more than three and a half thousand years old.", ["ra papyrus clockspin@thousand"], shot="mid")
B("For a gaping wound, it says: on the first day, put fresh meat on it.", ["ra rawmeat", "kha hurthead"], "ra, kha", "library", "pl_egypt_healer", "wide")
B("Then grease and honey, every day, until he recovers.", ["ra honeypot", "kha hurthead"], shot="wide")
B("To pull a cut closed, they used strips of linen with honey and flour.", ["ra honeyplaster", "kha hurthead"], shot="wide")
B("The first sticky plaster.", ["kha plasterproud"], "kha", "library", "pl_egypt_healer", "mid")
B("And if the bleeding would not stop?", ["grug cutarm"], "grug", "forest", "ad_forest_floor", "wide", ["[pop question above]"])
B("Some people reached for something you would never expect. Spider webs.", ["grug shrug spiderweb@Spider"], shot="wide")
B("Ancient Greeks and Romans pressed cobwebs onto cuts to help stop the bleeding.", ["grug spiderweb"], shot="mid")
B("Nobody asked the spider.", ["grug spiderangry"], shot="wide")
B("Others used moss.", ["una mosspack"], "una", "forest", "ad_forest_floor", "wide")
B("Some mosses soak up liquid like a sponge, and fight germs a little too.", ["una mosspack proud@germs"], shot="mid")
B("In the First World War, millions of wound dressings were made of moss.", ["doc mossbox"], "doc", "living", "ad_hospital_room", "wide")

# ------------------------------------------------------------ broken bones
C("broken bones")
B("Now, back to your broken leg.", ["grug lyleg"], "grug", "forest", "ad_forest_floor", "wide", ["[label] BROKEN BONES"])
B("Here is the good news. Bones want to heal.", ["doc healedbone"], "doc", "lab", "pl_lab", "wide")
B("A broken bone slowly grows new bone across the crack, all by itself.", ["doc bonemend"], shot="mid")
B("The hard part is keeping it straight, and keeping it still.", ["doc crookedbone"], shot="wide")
B("So first, someone pulls it straight.", ["grug lyleg", "bo pullleg"], "grug, bo", "cave", "pl_cave_fire", "wide")
B("Which hurts more than anything.", ["grug lyscream", "bo pullleg"], shot="wide")
B("Then they tie straight sticks around it, with cord or strips of hide.", ["grug lyleg", "bo splint"], shot="wide")
B("A splint.", ["grug lysplint"], "grug", "cave", "pl_cave_fire", "mid", ["[cue] splint | label SPLINT"])
B("And then you wait. Six weeks, maybe more.", ["grug waitheal"], shot="wide")
B("Which means someone else has to bring you food and water.", ["grug lysplint", "una bringfood"], "grug, una", "cave", "pl_cave_fire", "wide")
B("Six weeks of lying in a cave.", ["grug waitheal"], "grug", "cave", "pl_cave_fire", "wide")
B("No phone. No books. Just the ceiling.", ["grug bored"], shot="mid")
B("The kids draw on your splint.", ["grug lysplint", "kid drawsplint"], "grug, kid", "cave", "pl_cave_fire", "wide")
B("And everyone tells you the same hunting story, again.", ["grug bored", "bo brag"], "grug, bo", "cave", "pl_cave_fire", "wide")
B("But you are alive. And slowly, the bone knits back together.", ["doc bonemend"], "doc", "lab", "pl_lab", "wide")
B("One day, you stand up, wobble, and take your first step.", ["grug firststep"], "grug", "cave", "pl_cave_slab", "wide")
B("The Egyptians splinted broken arms too, with wood and linen.", ["ra egyptsplint"], "ra", "library", "pl_egypt_healer", "wide")
B("Splints like that have been found in their tombs, about four and a half thousand years old.", ["indy dig_splint proud@thousand"], "indy", "cave", "pl_dig", "wide")
B("And the cavemen? Their skeletons are full of healed breaks.", ["doc healedbone"], "doc", "lab", "pl_lab", "wide")
B("Neanderthals especially.", ["nea brag"], "nea", "field", "ad_meadow_green", "mid")
B("One study found that their injuries looked a lot like the injuries of modern rodeo riders.", ["nea gasp rodeo@rodeo"], shot="wide")
B("Mostly heads and necks.", ["nea eyehurt"], shot="mid")
B("Being a Neanderthal was a full contact sport.", ["nea rodeo brag@sport"], shot="wide")
B("Why? Because they hunted big, angry animals up close, with spears.", ["nea spearclose"], shot="wide")

# ------------------------------------------------------------ reality check + subscribe
C("reality check + subscribe")
B("Now, a reality check.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid", ["[label] REALITY CHECK"])
B("Many people did not survive.", ["grug sadfire"], "grug", "field", "ad_meadow_night", "wide")
B("Without antibiotics, even a small cut could get infected.", ["grug infected"], "grug", "cave", "pl_cave_slab", "wide")
B("Red skin. Swelling. Fever.", ["grug fever"], "grug", "cave", "pl_cave_fire", "wide")
B("A bad infection could kill in a few days.", ["grug fever", "una stayside"], "grug, una", "cave", "pl_cave_fire", "wide")
B("And if a broken bone came through the skin, the odds were terrible.", ["doc openfracture"], "doc", "lab", "pl_lab", "wide")
B("So the healed bones we find belong to the lucky ones.", ["doc healedbone"], shot="wide")
B("By the way, if you are enjoying this, hit like and subscribe.", ["grug pointup wincheer@subscribe"], "grug", "cave", "pl_cave_slab", "mid")
B("It is free, and it works better than a leaf on a wound.", ["grug pressleaf"], shot="wide")

# ------------------------------------------------------------ care
C("care")
B("And the lucky ones had one thing in common.", ["una sitwatch"], "una", "field", "pl_campfire", "wide")
B("They were not alone.", ["grug lysplint", "una stayside"], "grug, una", "field", "pl_campfire", "wide")
B("In a cave in Iraq called Shanidar, archaeologists found a Neanderthal man.", ["indy brushskel"], "indy", "cave", "pl_dig", "wide", ["[cue] Shanidar | label SHANIDAR"])
B("He had taken a terrible blow to the side of his head, and was probably blind in one eye.", ["nea eyehurt shrug@blind"], "nea", "cave", "pl_raqefet", "wide")
B("His right arm was withered and useless.", ["nea deadarm"], shot="mid")
B("He probably could not hear well, and he walked with a limp.", ["nea limpstick"], shot="mid")
B("And yet, he lived for years after his injuries.", ["nea yearspass"], shot="wide")
B("He could not hunt. So who fed him?", ["nea sitwatch"], shot="mid", extra=["[pop question above]"])
B("His group did.", ["nea sitwatch", "una carefeed"], "nea, una", "cave", "pl_raqefet", "wide")
B("In Spain, scientists even found a Neanderthal child with Down syndrome.", ["una carekid", "kid kidhold"], "una, kid", "cave", "pl_cave_hands", "wide")
B("She lived to at least six years old. Someone looked after her, every single day.", ["una carekid", "kid wincheer"], shot="wide")
B("So who was the doctor?", ["una sitwatch"], "una", "field", "ad_meadow_green", "mid", ["[pop question above]"])
B("Probably nobody in particular. And everybody.", ["una shrug", "bo shrug", "kid kidhold"], "una, bo, kid", "field", "ad_meadow_green", "wide")
B("Knowledge was passed down. This leaf for cuts. This bark for pain.", ["una herbteach", "kid kidhold"], "una, kid", "field", "ad_meadow_green", "wide")
B("And this root, never. It makes you sick.", ["una herbroot", "kid gasp"], shot="wide")
B("Hunter-gatherers living today know hundreds of healing plants.", ["una yarrowpick"], "una", "field", "ad_meadow_green", "wide")
B("No books. No school. All of it remembered.", ["una nobooks", "kid kidhold"], "una, kid", "field", "ad_meadow_green", "wide")

# ------------------------------------------------------------ surgery
C("surgery")
B("But the most incredible story was found in Borneo.", ["indy binocs"], "indy", "forest", "pl_sulawesi", "wide", ["[label] STONE AGE SURGERY"])
B("In a cave called Liang Tebo, archaeologists found the skeleton of a young person.", ["indy dig_legskel"], "indy", "cave", "pl_dig", "wide", ["[cue] Tebo | label LIANG TEBO"])
B("The bones were at least thirty-one thousand years old.", ["doc clockspin"], "doc", "lab", "pl_lab", "wide", ["[cue] thirty-one | label 31,000 YEARS OLD"])
B("And the lower part of the left leg was missing.", ["indy dig_legskel"], "indy", "cave", "pl_dig", "mid")
B("Not bitten off. Not broken. Cut.", ["doc cutbone"], "doc", "lab", "pl_lab", "wide")
B("Someone had amputated a child's leg, thirty-one thousand years ago.", ["doc gasp"], shot="mid")
B("And here is the part nobody expected. The child survived.", ["kid kidcrutch"], "kid", "forest", "pl_sulawesi", "wide")
B("The bone had healed cleanly, with no sign of infection.", ["doc cutbone"], "doc", "lab", "pl_lab", "mid")
B("The child lived for another six to nine years, in steep jungle mountains.", ["kid kidcrutch"], "kid", "forest", "pl_sulawesi", "wide")
B("Which means the people around that child carried them, helped them and protected them, for years.", ["kid kidcrutch", "bo helpwalk"], "kid, bo", "forest", "pl_sulawesi", "wide")
B("To do that, those people had to know where the blood vessels were, and how to stop the bleeding.", ["una tourniquet pointup@bleeding"], "una", "cave", "pl_cave_slab", "wide")
B("And how to keep the wound clean, for weeks.", ["una washwound"], shot="wide")
B("That is surgery. In the Stone Age.", ["kid kidcrutch wincheer@Stone"], "kid", "forest", "pl_sulawesi", "wide")
B("And their tools? Stone blades.", ["grug knapblade"], "grug", "cave", "pl_cave_slab", "wide")
B("A volcanic glass called obsidian can be sharper than a steel scalpel.", ["grug obsidian"], shot="mid", extra=["[cue] obsidian | label OBSIDIAN"])
B("Some surgeons still use obsidian blades today.", ["doc scalpel"], "doc", "living", "ad_hospital_room", "wide")
B("Later, people even cut holes in each other's skulls. It is called trepanation.", ["doc skullhole"], "doc", "library", "pl_museum", "wide", ["[cue] trepanation | label TREPANATION"])
B("Some of these skulls are more than seven thousand years old.", ["doc clockspin"], shot="wide")
B("And many show the bone growing back around the hole.", ["doc skullhole"], shot="wide")
B("Which means the patient woke up, and went on living.", ["grug headwrap"], "grug", "cave", "pl_cave_slab", "wide")

# ------------------------------------------------------------ the answer
C("the answer")
B("So now, go back to the beginning.", ["grug lyleg"], "grug", "forest", "ad_forest_floor", "wide")
B("You, a caveman, with a broken leg.", ["grug legcrack"], shot="wide")
B("Would you survive?", ["grug lyleg"], shot="wide", extra=["[pop question above]"])
B("The honest answer is, it depended.", ["grug shrug"], "grug", "cave", "pl_cave_slab", "mid")
B("On luck. On infection. On whether the bone broke through the skin.", ["grug shrug fever@infection openfracture@bone"], "grug", "cave", "pl_cave_slab", "wide")
B("But most of all, it depended on your people.", ["grug lysplint", "una stayside"], "grug, una", "field", "pl_campfire", "wide")
B("Someone to pull the bone straight. Someone to tie the splint.", ["grug lyleg", "bo splint"], "grug, bo", "cave", "pl_cave_fire", "wide")
B("Someone to bring you food, for six long weeks.", ["grug lysplint", "una bringfood"], "grug, una", "cave", "pl_cave_fire", "wide")
B("So answer me again.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid")
B("Yes or no. Would you survive a broken leg, twenty thousand years ago?", ["grug lyleg"], "grug", "cave", "pl_cave_fire", "wide", ["[pop question above]"])
B("Tell me in the comments. I read every one.", ["grug readcomments"], "grug", "cave", "pl_cave_slab", "mid")
B("And if this made you smile, like the video and subscribe.", ["grug pointup wincheer@subscribe"], shot="wide")
B("Because the oldest medicine in the world was not a plant, or honey, or an ant.", ["grug medsrow"], shot="wide")
B("It was someone who stayed.", ["grug lysplint", "una stayside"], "grug, una", "field", "pl_campfire", "wide")
beats.append("[music off]\n[plate pl_cave_slab]\n[end] WOULD YOU SURVIVE A BROKEN LEG? | Yes or no - tell me in the comments.")

script = HEAD + "\n".join(beats) + "\n"
os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "injury.txt"), "w", encoding="utf-8").write(script)
used = sorted(set(re.findall(r"\[plate (\w+)\]", script)))
open(os.path.join(OUT, "plates", "injury_copy.txt"), "w").write("\n".join("%s %s" % (PLATE_SOURCES[u], u) for u in used) + "\n")
lines = re.findall(r"^NARRATOR[^:]*:\s*(.*)$", script, re.M)
words = sum(len(x.split()) for x in lines)
print("beats", len(lines), "words", words, "chars", sum(len(x) for x in lines), "minutes ~%.1f" % (words / 158.0))
print("plates", used, "unknown", [u for u in used if u not in PLATE_SOURCES])
