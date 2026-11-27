# -*- coding: utf-8 -*-
"""Builds scripts/toilet.txt and plates/toilet_copy.txt - "How Did Ancient Humans Go to the Toilet?"
(Hypothesis.Animated, storyteller voice, funny, one sentence per beat).
No new pictures are painted: every background is an existing cartoon plate
(pleasure / afterdeath videos), copied into plates\\toilet by MAKE_TOILET_VIDEO.bat.

    python tools/build_toilet.py <out_root>
"""
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

HEAD = """TITLE: How Did Ancient Humans Go to the Toilet?
PLATES: toilet
COVER: HOW DID CAVEMEN | GO TO THE TOILET? | (it's worse than you think)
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
CAST: nea | stick | short | black | pale | furs | huge | beard | height:0.9
CAST: ea | stick | short | black | olive | sumerian | beard
CAST: dev | stick | short | black | tan | peasant
CAST: rich | stick | short | black | olive | king | beard
CAST: marcus | stick | short | brown | pale | toga
CAST: rufus | stick | curly | black | olive | toga | beard
CAST: titus | stick | short | black | pale | toga
CAST: vesp | stick | short | grey | pale | king
CAST: nikos | stick | curly | black | olive | toga | beard
CAST: li | stick | short | black | pale | peasant
CAST: wen | stick | long | black | pale | monk
CAST: ra | stick | short | black | bronze | egyptian
CAST: sir | stick | short | brown | pale | knight
CAST: doc | stick | short | brown | pale | labcoat | glasses
CAST: indy | stick | short | brown | tan | explorer
# "How Did Ancient Humans Go to the Toilet?" - storyteller cut, same voice and
# mood as pleasure_story / sleep: calm, second person, short sentences, no
# contractions, dry humour, a yes/no question in the hook answered at the end,
# a reality check, a mid-video subscribe. ONE SENTENCE PER BEAT.
# Facts (checked): oldest human faeces, El Salt, Spain, ~50,000 yrs, Neanderthal,
# meat + plants (Sistiaga et al. 2014); Mesopotamian built toilets from at least
# the early 3rd millennium BC, pits of perforated ceramic rings, fewer than half
# the houses at Nippur and Ur had one (ANE Today); Babylonian toilet demon Shulak;
# Mohenjo-daro house toilets draining to covered street sewers (~2500 BC);
# Jerusalem, Armon Hanatziv: 2,700-yr-old private limestone toilet over a cesspit,
# 30-40 bowls found, perhaps aromatic oils, "only the rich could afford toilets"
# (Smithsonian 2019); Roman public latrines, benches side by side, e.g. 20 seats
# at Ostia, Martial's dinner-hunter, sewer gas could catch fire, Fortuna painted
# on the walls (PopSci / Koloski-Ostrow); tersorium, sponge on a stick rinsed in
# water or vinegar, its use still debated (NatGeo); fullers used urine, Vespasian's
# urine tax, "pecunia non olet"; Roman latrines did not cut parasites, waste used
# as fertiliser (Mitchell, Parasitology 2016); Greek pessoi, pebbles and pottery
# shards (Charitos et al., BMJ 2012); Han dynasty latrine-over-pigsty models
# (Art Institute of Chicago); Silk Road hygiene sticks wrapped in cloth, ~2,000
# yrs, parasite eggs (Xuanquanzhi); Yan Zhitui, 6th c., would not use paper with
# the Classics on it; 1393 Ming court: 720,000 sheets a year, ~60 x 90 cm, 15,000
# soft perfumed sheets for the emperor's family; Gayetty's paper 1857 (Wikipedia
# "Toilet paper"); before it, newspapers and corn cobs.
"""

PLATE_SOURCES = {
    "pl_cave_fire": "pleasure", "pl_cave_slab": "pleasure", "pl_campfire": "pleasure", "pl_dig": "pleasure",
    "pl_lab": "pleasure", "pl_museum": "pleasure", "pl_mesopotamia": "pleasure", "pl_great_bath": "pleasure",
    "pl_roman_bath": "pleasure", "pl_sumer_stage": "pleasure", "pl_jiahu": "pleasure", "pl_wheat": "pleasure",
    "pl_egypt_hall": "pleasure", "pl_rooftop": "pleasure", "pl_valdaro": "pleasure",
    "ad_forest_floor": "afterdeath", "ad_meadow_green": "afterdeath", "ad_hospital_room": "afterdeath",
    "ad_winter_field": "afterdeath",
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
B("Imagine you are a caveman, and nature is calling.", ["grug urge"], "grug", "field", "ad_meadow_green", "wide")
B("There is no bathroom. No door. No toilet paper.", ["grug notp"], shot="wide")
B("So where do you go?", ["grug urge"], shot="mid", extra=["[pop question above]"])
B("And more importantly, what do you wipe with?", ["grug leafwipe"], shot="mid")
B("For most of human history, this was a real problem. Every single day.", ["grug urge"], shot="wide", extra=["[pop clock right]"])
B("For kings and farmers, soldiers and philosophers. Everybody has to go.", ["rich queue", "li queue", "sir queue", "nikos queue"], "rich, li, sir, nikos", "field", "ad_meadow_green", "wide")
B("And the answers people came up with were clever, strange, and sometimes completely disgusting.", ["grug leafwipe yuck@disgusting"], "grug", "field", "ad_meadow_green", "wide")
beats.append("[title] HOW DID ANCIENT HUMANS | GO TO THE TOILET?")
B("So what did people really do, before the toilet as we know it?", ["grug shrug"], "grug", "cave", "pl_cave_fire", "mid", ["[pop question above]"])
B("But first, give me a quick yes or no in the comments.", ["grug pointup readcomments@comments"], "grug", "cave", "pl_cave_slab", "mid")
B("Would you survive one day in the past without toilet paper?", ["grug urge"], shot="wide", extra=["[pop question above]"])
B("Hold on to that answer. I am asking again at the end.", ["grug pointup proud@end"], shot="mid")

# ------------------------------------------------------------ cavemen
C("cavemen")
B("Let us start with the cavemen.", ["grug gaze"], "grug", "forest", "ad_forest_floor", "far", ["[label] THE CAVEMEN"])
B("For hundreds of thousands of years, the toilet was simply outside.", ["grug bushgo"], shot="wide")
B("Behind a bush. Away from camp. Ideally, downhill.", ["grug bushgo"], shot="mid")
B("And they did not sit. They squatted, like billions of people still do today.", ["grug squat"], shot="wide")
B("Why away from camp? Because poop brings flies, and flies bring sickness.", ["grug fliespile"], shot="wide")
B("And hungry animals could follow the smell.", ["grug sniffcat"], shot="wide")
B("So what did a caveman wipe with?", ["grug leafwipe"], shot="mid", extra=["[pop question above]"])
B("Whatever nature offered. Leaves. Grass. Moss. Smooth stones.", ["grug wipeoptions"], shot="wide")
B("And in winter, snow.", ["grug snowwipe"], "grug", "snow", "ad_winter_field", "mid")
B("In many places, people simply used water and their left hand. Many still do.", ["grug waterwash"], "grug", "forest", "ad_forest_floor", "wide")
B("Choose the wrong leaf, and you would remember it for days.", ["grug itchyleaf"], "grug", "forest", "ad_forest_floor", "wide")
B("How do we know any of this? Because some of it is still here.", ["indy dig_poop"], "indy", "cave", "pl_dig", "wide")
B("In Spain, at a site called El Salt, scientists found the oldest human poop ever discovered.", ["indy dig_poop proud@discovered"], shot="wide")
B("It is about fifty thousand years old, and it came from a Neanderthal.", ["nea proud"], "nea", "cave", "pl_cave_fire", "wide", ["[cue] fifty | label ~50,000 YEARS OLD"])
B("Scientists ground it into powder and studied it.", ["doc grindpoop"], "doc", "lab", "pl_lab", "wide")
B("It showed that Neanderthals ate meat, but also plants.", ["nea eatmeat eatberries@plants"], "nea", "cave", "pl_cave_fire", "wide")
B("One tiny fossil poop changed what we know about their whole diet.", ["nea eatberries"], shot="mid")
B("Fossil poop even has a fancy name. A coprolite.", ["doc poopcase"], "doc", "library", "pl_museum", "wide", ["[cue] coprolite | label COPROLITE"])
B("And yes, museums put them on display. Proudly.", ["doc poopcase proud@Proudly"], shot="mid")

# ------------------------------------------------------------ first toilets
C("the first toilets")
B("Then people started living in towns, and everything changed.", ["ea gaze"], "ea", "tavern", "pl_mesopotamia", "far", ["[label] THE FIRST TOILETS"])
B("Thousands of people in one place, all needing to go.", ["ea queue", "dev queue", "rich queue"], "ea, dev, rich", shot="wide")
B("In Mesopotamia, almost five thousand years ago, people built some of the first real toilets.", ["ea firsttoilet"], "ea", shot="wide", extra=["[cue] five | label ~5,000 YEARS AGO"])
B("A seat of mud brick, over a deep pit lined with clay rings.", ["ea pitrings"], shot="wide")
B("But fewer than half of the houses had one.", ["ea queue"], shot="mid")
B("Everybody else used a pot, a hole outside, or the street.", ["ea potday"], shot="wide")
B("And the Babylonians believed something lived down there.", ["ea toiletdemon"], shot="wide")
B("A demon called Shulak. The lurker of the bathroom.", ["ea toiletdemon"], shot="mid")
B("If you got sick after a visit to the toilet, Shulak got the blame.", ["ea sicktoilet"], shot="wide")
B("Further east, in the Indus Valley, the city of Mohenjo-daro did something amazing.", ["dev gaze"], "dev", "tavern", "pl_great_bath", "far")
B("Many homes had a toilet, connected by drains to covered sewers under the street.", ["dev drainflush"], shot="wide")
B("The street drains had covers that workers could lift, to clean them out.", ["dev drainflush"], shot="mid")
B("That was about four and a half thousand years ago.", ["dev drainflush proud@years"], shot="wide", extra=["[cue] four | label ~4,500 YEARS AGO"])
B("Some cities today still do not have that.", ["dev shrug"], shot="mid")
B("In Jerusalem, archaeologists found a private toilet about two thousand seven hundred years old.", ["indy dig_seat"], "indy", "cave", "pl_dig", "wide", ["[cue] two | label ~2,700 YEARS OLD"])
B("It was carved from smooth limestone, with a hole in the middle, over a deep pit.", ["indy dig_seat"], shot="mid")
B("Only the rich could afford one.", ["rich throne"], "rich", "throneroom", "pl_egypt_hall", "wide")
B("And around it, archaeologists found dozens of little bowls.", ["rich airfresh"], shot="wide")
B("They may have held perfumed oils. Ancient air freshener.", ["rich airfresh"], shot="mid")
B("In ancient Egypt, some rich homes also had a seat of limestone.", ["ra egyptseat"], "ra", "throneroom", "pl_egypt_hall", "wide")
B("Under the seat sat a pot, filled with sand.", ["ra sandpot"], shot="wide")
B("When the pot was full, a servant carried it away.", ["dev carrypot"], "dev", shot="wide")
B("Being the toilet servant was not a dream job.", ["dev carrypot yuck@dream"], shot="mid")

# ------------------------------------------------------------ rome
C("rome")
B("And then came the Romans.", ["marcus proud"], "marcus", "tavern", "pl_roman_bath", "wide", ["[label] ANCIENT ROME"])
B("Rome had public toilets. And I mean very public.", ["marcus latrine", "rufus latrine", "titus latrine"], "marcus, rufus, titus", shot="wide")
B("Long stone benches with holes, side by side. No walls. No doors.", ["marcus latrine", "rufus latrineshy", "titus latrine"], shot="far", extra=["[pop cross above]"])
B("Some were beautiful, with marble seats, statues and running water at your feet.", ["marcus latrine", "rufus latrine", "titus latrine"], shot="mid")
B("Some had room for twenty people or more.", ["marcus latrine", "rufus latrine", "titus latrine"], shot="wide", extra=["[cue] twenty | label 20+ SEATS"])
B("And people did not just sit there. They chatted.", ["marcus latrinechat", "rufus latrinechat", "titus latrinechat"], shot="wide")
B("Business. Gossip. The news of the day.", ["marcus latrinechat", "rufus latrinechat", "titus latrinechat"], shot="mid")
B("One Roman poet mocked a man who sat in the toilets all day, hoping somebody would invite him to dinner.", ["rufus latrinewait"], "rufus", shot="wide")
B("Now, the famous part.", ["marcus pointup"], "marcus", shot="mid")
B("At Vindolanda, a Roman fort in Britain, archaeologists even found a wooden toilet seat almost two thousand years old.", ["indy dig_woodseat"], "indy", "cave", "pl_dig", "wide")
B("It is the only one ever found. And yes, it is in a museum.", ["indy dig_woodseat proud@museum"], shot="mid")
B("Next to the seats there was often a sponge on a stick. The tersorium.", ["marcus spongestick"], "marcus", "tavern", "pl_roman_bath", "wide", extra=["[cue] tersorium | label TERSORIUM"])
B("Many historians think Romans wiped with it, then rinsed it in water or vinegar.", ["marcus spongerinse"], shot="wide")
B("And then, maybe, left it there for the next person.", ["marcus spongepass", "rufus spongehorror"], "marcus, rufus", shot="wide")
B("Historians still argue about this. Some think it was only for cleaning the toilet.", ["doc shrug"], "doc", "library", "pl_museum", "wide", ["[pop question above]"])
B("Either way, I would bring my own.", ["grug leafwipe proud@own"], "grug", "cave", "pl_cave_slab", "mid")
B("Roman toilets had other dangers too.", ["marcus latrine"], "marcus", "tavern", "pl_roman_bath", "wide")
B("Gas from the sewer could catch fire, and flames could burst out from under the seats.", ["marcus latrinefire"], shot="wide")
B("Romans also feared demons and creatures crawling up from below.", ["marcus toiletdemon"], shot="wide")
B("So they painted Fortuna, the goddess of luck, on the walls. Just in case.", ["marcus fortunawall"], shot="wide")
B("They even had a goddess of the sewer. Her name was Cloacina.", ["marcus fortunawall"], shot="mid", extra=["[cue] Cloacina | label CLOACINA"])
B("Rome's great sewer, the Cloaca Maxima, was built about two and a half thousand years ago. Parts of it still work today.", ["marcus sewerpeek"], shot="wide")
B("The walls were also covered in graffiti.", ["marcus graffiti"], shot="wide")
B("One Roman poet even told writers to copy his poems on the toilet walls, so everybody would read them.", ["marcus graffiti"], shot="mid")
B("At home, at night, Romans used a chamber pot.", ["marcus chamberpot"], "marcus", "tavern night", "pl_mesopotamia", "wide")
B("And many simply emptied it out of the window, into the street.", ["marcus windowpour", "rufus splashed"], "marcus, rufus", shot="wide")
B("It happened so often that Roman law let you sue if something landed on you.", ["rufus angrylaw"], "rufus", shot="wide")
B("And the Romans wasted nothing. Not even urine.", ["titus urinepot"], "titus", shot="wide")
B("Laundries collected it in pots, because it helped get the dirt out of clothes.", ["titus urinewash"], shot="wide")
B("Workers stomped the togas clean in tubs of it.", ["titus urinewash"], shot="mid")
B("Emperor Vespasian even put a tax on it.", ["vesp urinetax"], "vesp", "throneroom", "pl_egypt_hall", "wide")
B("When his son complained, he held a coin under his nose and asked if it smelled bad.", ["vesp smellcoin", "titus sniffcoin"], "vesp, titus", shot="wide")
B("Money does not stink. Pecunia non olet.", ["vesp proud", "titus shrug"], shot="mid", extra=["[cue] Pecunia | label PECUNIA NON OLET"])
B("So did all these toilets make Romans healthier? Not really.", ["doc shrug"], "doc", "lab", "pl_lab", "wide")
B("A study found that Romans were still full of worms and parasites.", ["doc worms"], shot="wide")
B("Partly because they spread human waste on their fields, as fertilizer.", ["li fertilize"], "li", "field", "pl_wheat", "wide")

# ------------------------------------------------------------ reality check + subscribe
C("reality check + subscribe")
B("Now, a quick reality check.", ["doc pointup"], "doc", "library", "pl_museum", "wide")
B("Most ancient people never wrote about their toilet habits.", ["doc blankscroll"], shot="wide")
B("We have drains, stone seats, fossil poop, and a few jokes from old poets.", ["doc poopcase"], shot="wide")
B("So some details, like that sponge, are still argued about.", ["doc readtablet shrug@argued"], shot="mid")
B("If you are enjoying this, hit like and subscribe.", ["grug pointup wincheer@subscribe"], "grug", "cave", "pl_cave_slab", "mid")
B("It really helps a small channel like this one keep going.", ["grug shywave proud@going"], shot="close")

# ------------------------------------------------------------ greece
C("greece")
B("The ancient Greeks had a different solution. Rocks.", ["nikos pickpebbles"], "nikos", "field", "ad_meadow_green", "wide", ["[label] ANCIENT GREECE"])
B("Small smooth pebbles, or pieces of broken pottery, called pessoi.", ["nikos pickpebbles"], shot="mid", extra=["[cue] pessoi | label PESSOI"])
B("An old saying claimed that three stones were enough to wipe.", ["nikos threestones"], shot="wide")
B("Some historians even think people wiped with pottery that had their enemies' names on it.", ["nikos enemyshard"], shot="wide")
B("Doctors today think rough stones like that caused some very painful problems.", ["nikos itchyleaf"], shot="wide")

# ------------------------------------------------------------ china
C("china")
B("In ancient China, some farms had something even stranger. The pig toilet.", ["li pigtoilet"], "li", "riverbank", "pl_jiahu", "wide", ["[label] ANCIENT CHINA"])
B("The toilet was built right above the pig pen.", ["li pigtoilet"], shot="wide")
B("What fell down, the pigs ate.", ["li pigtoilet"], shot="mid")
B("The pigs' manure then fertilized the fields.", ["li fertilize"], "li", "field", "pl_wheat", "wide")
B("And then the people ate the pigs.", ["li eatmeat"], "li", "riverbank", "pl_jiahu", "mid")
B("Recycling, two thousand years ago.", ["li cycle"], shot="wide")
B("On Korea's Jeju Island, pig toilets were still in use in the twentieth century.", ["li pigtoilet"], shot="wide")
B("Along the Silk Road, travellers used sticks wrapped in cloth.", ["li hygienestick"], shot="wide")
B("Scientists found some that are two thousand years old, and the cloth still held parasite eggs.", ["doc worms"], "doc", "lab", "pl_lab", "wide")
B("And then China invented something the whole world would one day fight over in supermarkets. Toilet paper.", ["wen papersheet"], "wen", "tavern", "pl_sumer_stage", "wide")
B("Around fifteen hundred years ago, a scholar wrote that he would never use paper with the words of the great classics on it.", ["wen scholarpaper"], shot="wide")
B("In 1393, the emperor's court used seven hundred and twenty thousand sheets a year.", ["wen papermountain"], shot="wide", extra=["[cue] seven | label 720,000 SHEETS A YEAR"])
B("Each sheet was about sixty by ninety centimeters. Bigger than a towel.", ["wen bigsheet"], shot="wide")
B("And the emperor's own family got fifteen thousand extra soft, perfumed sheets.", ["vesp perfumesheet"], "vesp", "throneroom", "pl_egypt_hall", "wide")
B("When an Arab traveller visited China in the year 851, he wrote, in shock, that the Chinese wiped with paper instead of washing with water.", ["wen papersheet", "ea gasp"], "wen, ea", "tavern", "pl_sumer_stage", "wide", ["[cue] 851 | label YEAR 851"])

# ------------------------------------------------------------ middle ages
C("middle ages")
B("Now jump forward, to the castles of the Middle Ages.", ["sir gaze"], "sir", "field", "ad_meadow_green", "far", ["[label] THE MIDDLE AGES"])
B("Their toilet was a little stone room, sticking out of the castle wall.", ["sir garderobe"], shot="wide")
B("The hole went straight down. Into the moat.", ["sir garderobe"], shot="wide")
B("Which is one more reason never to swim in a castle moat.", ["sir moatno"], shot="mid")
B("Some say people even hung their clothes in there, hoping the smell would keep the moths away.", ["sir clothesmoths"], shot="wide")
B("And in Tudor England, somebody had to empty the cesspits.", ["bo gongfarmer"], "bo", "campsite night", "pl_campfire", "wide")
B("They were called gong farmers, and they were only allowed to work at night.", ["bo gongfarmer"], shot="wide")
B("It was a horrible job. But it paid well.", ["bo gongfarmer paycoins@paid"], shot="mid")

# ------------------------------------------------------------ modern
C("modern")
B("The first flushing toilet in England was built in 1596, by Sir John Harington, for Queen Elizabeth the First.", ["sir flushqueen"], "sir", "living", "ad_hospital_room", "wide", ["[cue] 1596 | label 1596"])
B("He named it the Ajax. And he wrote a whole book about it, full of toilet jokes.", ["sir flushqueen bellylaugh@jokes"], shot="wide")
B("It was so far ahead of its time that almost nobody copied it, for nearly two hundred years.", ["sir shrug"], shot="mid")
B("And the roll you know? That came much, much later.", ["grug tpbox"], "grug", "living", "ad_hospital_room", "wide")
B("In America, the first packaged toilet paper went on sale in 1857.", ["grug tpbox"], shot="wide", extra=["[cue] 1857 | label 1857"])
B("Before that, many people used old newspapers. And corn cobs.", ["grug newspaperwipe corncob@corn"], shot="wide")
B("Yes. Corn cobs.", ["grug corncob"], shot="close")

# ------------------------------------------------------------ the answer
C("the answer")
B("So now, go back to the beginning.", ["grug talk"], "grug", "cave", "pl_cave_fire", "mid")
B("We pictured cavemen with nothing.", ["grug urge"], shot="wide")
B("But everywhere, people found an answer.", ["grug pointup"], shot="mid")
B("Leaves. Pebbles. Sponges. Pigs. Paper.", ["grug leafwipe pickpebbles@Pebbles spongestick@Sponges pigtoilet@Pigs papersheet@Paper"], shot="wide")
B("Some were clever. Some were disgusting. All of them were human.", ["grug proud yuck@disgusting shrug@human"], shot="wide")
B("So the next time the toilet paper runs out, do not panic.", ["grug urge"], shot="wide")
B("You could always try three smooth stones.", ["grug threestones"], shot="mid")
B("So answer me again.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid")
B("Yes or no. Would you survive one day in the past without toilet paper?", ["grug urge"], shot="wide", extra=["[pop question above]"])
B("Tell me in the comments. I read every one.", ["grug readcomments"], shot="mid")
B("And if this made you laugh, like the video and subscribe.", ["grug pointup wincheer@subscribe"], shot="wide")
B("Next time you sit down, be grateful for one small thing.", ["grug moderntoilet"], "grug", "living", "ad_hospital_room", "wide")
B("Nobody is handing you a sponge.", ["grug hugroll"], shot="mid")
beats.append("[music off]\n[plate pl_cave_slab]\n[end] WOULD YOU SURVIVE WITHOUT TOILET PAPER? | Yes or no - tell me in the comments.")

script = HEAD + "\n".join(beats) + "\n"
os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "toilet.txt"), "w", encoding="utf-8").write(script)
used = sorted(set(re.findall(r"\[plate (\w+)\]", script)))
open(os.path.join(OUT, "plates", "toilet_copy.txt"), "w").write("\n".join("%s %s" % (PLATE_SOURCES[u], u) for u in used) + "\n")
lines = re.findall(r"^NARRATOR[^:]*:\s*(.*)$", script, re.M)
words = sum(len(x.split()) for x in lines)
print("beats", len(lines), "words", words, "chars", sum(len(x) for x in lines), "minutes ~%.1f" % (words / 158.0))
print("plates", used, "unknown", [u for u in used if u not in PLATE_SOURCES])
