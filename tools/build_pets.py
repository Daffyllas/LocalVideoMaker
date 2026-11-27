# -*- coding: utf-8 -*-
"""Builds scripts/pets.txt and plates/pets_copy.txt - "Did Cavemen Have Pets?"
(Hypothesis.Animated, storyteller voice, funny, one sentence per beat).
No new pictures are painted: every background is an existing cartoon plate
(pleasure / afterdeath / sleep videos), copied into plates\\pets by MAKE_PETS_VIDEO.bat.

    python tools/build_pets.py <out_root>
"""
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

HEAD = """TITLE: Did Cavemen Have Pets?
PLATES: pets
COVER: DID CAVEMEN | HAVE PETS? | (one sick puppy says yes)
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
CAST: doc | stick | short | brown | pale | labcoat | glasses
CAST: indy | stick | short | brown | tan | explorer
CAST: dan | stick | short | black | pale | hoodieblue
CAST: ra | stick | short | black | bronze | egyptian
CAST: rich | stick | short | black | olive | king | beard
CAST: kalli | skirt | bun | black | olive | toga
CAST: nikos | stick | curly | brown | olive | toga
CAST: vesp | stick | short | grey | pale | toga
CAST: julia | skirt | bun | brown | pale | toga
CAST: catul | stick | curly | brown | pale | toga
# "Did Cavemen Have Pets?" - storyteller cut, same voice and mood as sleep / toilet /
# injury / jealousy: calm, second person, short sentences, no contractions, dry humour,
# a yes/no question in the hook answered at the end, a reality check, a mid-video
# subscribe. ONE SENTENCE PER BEAT.
# Facts (checked): dogs come from an ancient wolf population, domesticated at least
# ~15,000 years ago (maybe earlier); Lahtinen et al., Scientific Reports 2021: Ice Age hunters
# had more lean meat than they could safely eat and could share the surplus with wolves;
# Belyaev's silver fox experiment (from 1959): after about ten generations some foxes wagged
# their tails and sought human attention, later floppy ears and curly tails; Kaminski et al.,
# PNAS 2019: dogs have an inner-eyebrow muscle (puppy eyes) that wolves mostly lack; Nagasawa
# et al., Science 2015: mutual gazing raises oxytocin in dogs and owners; Zhokhov Island
# (Arctic Siberia): sled dogs ~9,500 years old; Bonn-Oberkassel (Germany, ~14,000 years): man,
# woman and a ~7-month-old puppy that survived canine distemper for weeks thanks to care
# (Janssens et al. 2018); Ain Mallaha (Israel, ~12,000 years): an old person buried with a
# hand on a puppy (Davis & Valla, Nature 1978); Uyun al-Hammam (Jordan, ~16,500 years): man
# buried with a fox, the fox bones moved with him when the grave was moved (Maher et al.,
# PLoS ONE 2011); Shillourokambos (Cyprus, ~9,500 years): cat buried near a person, no native
# wild cats on Cyprus (Vigne et al., Science 2004); Herodotus 2.66 (eyebrows shaved for a cat,
# whole body and head for a dog); Diodorus 1.83 (a Roman killed by a mob for killing a cat);
# 1890: ~180,000 cat mummies shipped from Beni Hasan to Liverpool and sold as fertiliser;
# Egyptian dog names (Brave One, Reliable, Good Herdsman, Useless); Abuwtiyuw's royal burial
# (Giza); Berenike pet cemetery (~2,000 years: cats with iron collars, dogs, monkeys from
# India); Plutarch: Alexander named a city after his dog Peritas; Pompeii "Cave canem"
# mosaic; the Margarita epitaph (British Museum); Pliny NH 9.172 (Antonia's earrings on her
# moray); Crassus mourning his moray; Catullus 2 and 3 (Lesbia's sparrow).
"""

PLATE_SOURCES = {
    "pl_cave_slab": "pleasure", "pl_campfire": "pleasure", "pl_dig": "pleasure", "pl_lab": "pleasure",
    "pl_museum": "pleasure", "pl_egypt_hall": "pleasure", "pl_cave_sunset": "pleasure", "pl_wheat": "pleasure",
    "pl_tomb": "pleasure", "pl_valdaro": "pleasure", "pl_roman_bath": "pleasure", "pl_cave_snow": "pleasure",
    "ad_forest_floor": "afterdeath", "ad_meadow_green": "afterdeath", "ad_farm_field": "afterdeath",
    "ad_cemetery": "afterdeath", "ad_winter_field": "afterdeath", "ad_meadow_night": "afterdeath",
    "s_bedroom_night": "sleep", "s_nile_marsh": "sleep", "s_tundra_day": "sleep",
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
B("Imagine you are a caveman, and a wolf is staring at you from the bushes.", ["grug wolfeyes"], "grug", "forest", "ad_forest_floor", "wide")
B("It is hungry. You are hungry.", ["grug tummyrumble"], shot="mid")
B("And you are holding a big leg of meat.", ["grug holdmeat"], shot="wide")
B("You could run. Or you could throw it the meat.", ["grug throwmeat"], shot="wide")
B("Fifteen thousand years later, its great great grandchildren are sleeping on your bed.", ["dan dogonbed"], "dan", "living", "s_bedroom_night", "wide")
B("And chewing your shoes.", ["dan dogshoe"], shot="wide")
B("So here is the question.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid")
B("Did cavemen have real pets? Animals they loved, fed and cried over?", ["grug puppyhug"], shot="wide", extra=["[pop question above]"])
beats.append("[title] DID CAVEMEN | HAVE PETS?")
B("But first, a quick yes or no in the comments.", ["grug pointup readcomments@comments"], "grug", "cave", "pl_cave_slab", "mid")
B("Did cavemen have pets, just like us?", ["grug shrug"], shot="wide", extra=["[pop question above]"])
B("Hold on to that answer. I am asking again at the end.", ["grug pointup proud@end"], shot="mid")

# ------------------------------------------------------------ wolves to dogs
C("wolves to dogs")
B("Every dog alive today comes from wolves.", ["doc wolfcard"], "doc", "lab", "pl_lab", "wide", ["[label] WOLF TO DOG"])
B("Not from the grey wolves around today, but from an old group of wolves that has since died out.", ["doc wolfghost"], shot="wide")
B("Nobody knows exactly when it happened.", ["doc shrug"], shot="mid")
B("But it was at least fifteen thousand years ago, and maybe much earlier.", ["doc dogtimeline"], shot="wide")
B("So how do you turn a wolf into a dog?", ["grug shrug"], "grug", "field", "pl_cave_sunset", "mid", ["[pop question above]"])
B("One idea is that the calmest wolves came close to human camps, looking for scraps.", ["grug wolfsneak"], shot="wide")
B("The scared wolves ran away. The calm ones stayed, and got fed.", ["grug wolfscrap"], shot="wide")
B("Ice Age winters were long, and hunters often had more lean meat than they could eat.", ["grug meatpile"], "grug", "field", "ad_winter_field", "wide", ["[label] THE ICE AGE"])
B("Too much lean meat can actually make a human sick.", ["grug meatsick"], shot="mid")
B("Wolves have no such problem. So the leftovers could go to the wolves.", ["grug wolffeed"], shot="wide")
B("The calmest wolves ate best, and their pups grew up around people.", ["grug wolfpups"], shot="wide")
B("Generation after generation, the wolves got friendlier, smaller, and cuter.", ["doc wolfmorph"], "doc", "field", "ad_meadow_green", "wide")
B("Does that sound too fast to be true?", ["doc shrug"], shot="mid", extra=["[pop question above]"])
B("In nineteen fifty nine, a Russian scientist named Dmitry Belyaev tried it with wild foxes.", ["doc foxcage"], "doc", "field", "ad_farm_field", "wide", ["[cue] Belyaev | label THE FOX EXPERIMENT"])
B("The foxes came from fur farms. They were wild, and they bit.", ["doc foxbite"], shot="wide")
B("Every year, he let only the calmest, friendliest foxes have babies.", ["doc foxpick"], shot="wide")
B("After about ten generations, some foxes wagged their tails and begged for attention, like puppies.", ["doc foxwag"], shot="wide")
B("Later, some even got floppy ears and curly tails.", ["doc foxfloppy"], shot="wide")
B("Some of those tame foxes have even been sold as pets.", ["doc foxhug"], shot="wide")
B("And dogs changed their faces too.", ["doc pointup"], "doc", "lab", "pl_lab", "mid")
B("Dogs have a special little muscle above the eyes that makes sad puppy eyes.", ["doc puppyeyes"], shot="wide", extra=["[cue] puppy | label PUPPY EYES"])
B("Most wolves do not have it.", ["doc wolfface"], shot="wide")
B("And the dogs who made puppy eyes probably got more food.", ["grug dogbeg"], "grug", "cave", "pl_cave_slab", "wide")
B("Today, when you and your dog look into each other's eyes, both of your brains release a love hormone.", ["grug dogstare"], shot="wide")
B("So yes. Your dog has been training you for thousands of years.", ["grug dogboss"], shot="wide")

# ------------------------------------------------------------ dog jobs
C("dog jobs")
B("But a cave dog was not a sofa dog. It had jobs.", ["grug shrug"], "grug", "field", "ad_meadow_green", "mid", ["[label] DOG JOBS"])
B("It helped with the hunt, chasing animals and cornering them.", ["grug dogwork"], shot="wide")
B("At night, it was the alarm system.", ["grug guarddog"], "grug", "field", "ad_meadow_night", "wide")
B("Bark, bark. Something is out there.", ["grug dogbark"], shot="wide")
B("In the far north, dogs even pulled sleds, about nine thousand five hundred years ago.", ["grug sleddog"], "grug", "field", "s_tundra_day", "wide", ["[cue] sleds | label SLED DOGS"])
B("And dogs had one more job. They cleaned up.", ["grug dogbones"], "grug", "field", "pl_cave_sunset", "wide")
B("Bones, scraps, and yes, if you remember our toilet video, also the things behind the bush.", ["grug dogbush"], "grug", "field", "ad_meadow_green", "wide")
B("Very useful. But useful is not the same as love.", ["grug shrug"], shot="mid", extra=["[label] PET OR WORKER?"])

# ------------------------------------------------------------ the sick puppy
C("the sick puppy")
B("Then, in Germany, archaeologists found a grave about fourteen thousand years old.", ["indy dig_grave3"], "indy", "cave", "pl_valdaro", "wide", ["[cue] Germany | label BONN, GERMANY"])
B("In it lay a man, a woman, and a dog.", ["indy dig_grave3 binocs@dog"], shot="wide")
B("The dog was a puppy, only about seven months old.", ["indy puppycard"], shot="wide")
B("Its teeth showed that it had caught a terrible dog disease called distemper.", ["doc toothlook"], "doc", "lab", "pl_lab", "wide")
B("Without help, a puppy that sick dies within a few weeks.", ["doc puppysick"], shot="wide")
B("This one lived for many weeks longer.", ["doc puppydays"], shot="wide")
B("And remember, this was the Ice Age. No vet, no medicine, no heating.", ["doc novet"], shot="wide")
B("Someone kept it warm, kept it clean, and gave it food and water.", ["grug puppycare"], "grug", "cave", "pl_cave_snow", "wide")
B("A sick puppy cannot hunt. It cannot guard. It cannot pull anything.", ["grug puppynojob"], shot="wide")
B("Somebody looked after it anyway.", ["grug puppyhug"], shot="mid")
B("That is not a worker. That is a pet.", ["grug puppyproud"], shot="wide", extra=["[cue] pet | label A PET"])
B("And it is not the only one.", ["indy pointup"], "indy", "cave", "pl_valdaro", "mid")
B("In Israel, in a grave about twelve thousand years old, an old person was buried with one hand resting on a puppy.", ["indy dig_handpuppy"], shot="wide")

# ------------------------------------------------------------ fox and cat
C("the fox and the cat")
B("And dogs were not the only ones.", ["grug shrug"], "grug", "field", "ad_meadow_green", "mid")
B("In Jordan, about sixteen thousand years ago, a man was buried with a fox.", ["indy dig_fox"], "indy", "cave", "pl_valdaro", "wide", ["[cue] Jordan | label 16,500 YEARS AGO"])
B("Later, people opened the grave and moved the man to a new one.", ["grug carrybones"], "grug", "field", "ad_meadow_green", "wide")
B("And they moved the fox too.", ["grug carryfox"], shot="wide")
B("Somebody decided those two had to stay together.", ["indy gravetogether"], "indy", "cave", "pl_valdaro", "wide")
B("And cats? Cats took their time.", ["grug catignore"], "grug", "field", "ad_meadow_green", "wide", ["[label] CATS"])
B("When people started farming, they stored grain in big jars.", ["una graindump"], "una", "field", "pl_wheat", "wide")
B("Grain brought mice. And mice brought wild cats.", ["una miceandcat"], shot="wide")
B("The farmers did not mind at all. Free pest control.", ["una catcatch"], shot="wide")
B("In China, about five thousand years ago, cats were already eating the mice that ate the farmers' millet.", ["una catmillet"], shot="wide", extra=["[cue] China | label CHINA"])
B("And some of them were also stealing the farmers' leftovers.", ["una catsteal"], shot="wide")
B("On the island of Cyprus, archaeologists found a cat buried next to a person, about nine thousand five hundred years ago.", ["indy dig_cat"], "indy", "cave", "pl_valdaro", "wide", ["[cue] Cyprus | label CYPRUS"])
B("The cat was about eight months old, and it lay right next to its human.", ["indy catcard"], shot="wide")
B("But there were no wild cats on Cyprus.", ["doc islandnocat"], "doc", "lab", "pl_lab", "wide")
B("So somebody brought that cat across the sea, in a little boat.", ["grug catboat"], "grug", "field", "ad_meadow_green", "wide")
B("Imagine sailing for hours with an angry cat.", ["grug catscratch"], shot="mid")
B("That cat was almost certainly tame.", ["grug catpurr"], "grug", "cave", "pl_cave_slab", "wide")

# ------------------------------------------------------------ reality check + subscribe
C("reality check + subscribe")
B("Now, a reality check.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid", ["[label] REALITY CHECK"])
B("We cannot ask these people how they felt about their animals.", ["indy dig_nothing"], "indy", "cave", "pl_dig", "wide")
B("Some of the oldest dog bones might really belong to wolves.", ["doc wolfordog"], "doc", "lab", "pl_lab", "wide")
B("And an animal back then was a helper, a guard, and sometimes, sadly, dinner.", ["grug dogdinner"], "grug", "field", "ad_meadow_green", "wide")
B("But keeping a dying puppy alive for weeks is very hard to explain any other way.", ["grug puppycare"], "grug", "cave", "pl_cave_snow", "wide")
B("By the way, if you are enjoying this, hit like and subscribe.", ["grug pointup wincheer@subscribe"], "grug", "cave", "pl_cave_slab", "mid")
B("Your dog would want you to.", ["grug dogplease"], shot="wide")

# ------------------------------------------------------------ egypt
C("egypt")
B("Once people started writing, the pets turned up everywhere.", ["ra papyrus"], "ra", "library", "pl_egypt_hall", "wide", ["[label] EGYPT"])
B("The ancient Egyptians loved cats so much, they had a cat goddess called Bastet.", ["ra bastet"], shot="wide", extra=["[cue] Bastet | label BASTET"])
B("The Greek historian Herodotus wrote that when a family cat died, everyone in the house shaved off their eyebrows.", ["ra eyebrowshave"], shot="wide")
B("And when the family dog died, they shaved their whole body and head.", ["ra bodyshave"], shot="wide")
B("He also wrote that during a house fire, Egyptians worried more about saving the cats than about putting out the fire.", ["ra catfire"], shot="wide")
B("Killing a cat, even by accident, could get you attacked by an angry crowd.", ["bo catcrime"], "bo", "field", "s_nile_marsh", "wide")
B("Egyptians also turned cats into mummies. Millions of them.", ["ra catmummies"], "ra", "library", "pl_tomb", "wide")
B("Thousands of years later, in eighteen ninety, about one hundred eighty thousand cat mummies were shipped to England.", ["bo mummyship"], "bo", "field", "s_nile_marsh", "wide", ["[cue] eighteen | label 1890"])
B("And ground up to make fertiliser for farm fields.", ["bo fertilizer"], "bo", "field", "ad_farm_field", "wide")
B("Egyptians loved their dogs too.", ["ra petdog"], "ra", "library", "pl_egypt_hall", "wide")
B("Their dogs had names like Brave One, Reliable, and Good Herdsman.", ["ra dognames"], shot="wide")
B("One dog was even called Useless.", ["ra uselessdog"], shot="wide")
B("And one king gave his guard dog a royal funeral, with a coffin, fine linen and incense.", ["rich dogfuneral"], "rich", "library", "pl_tomb", "wide")
B("His name was Abuwtiyuw, and he got a tomb of his own, like a nobleman.", ["rich dogtombking"], shot="wide", extra=["[cue] Abuwtiyuw | label ABUWTIYUW"])
B("At Berenike, an old Roman port in Egypt, archaeologists found a pet cemetery about two thousand years old.", ["indy petgraves"], "indy", "cave", "pl_dig", "wide", ["[cue] Berenike | label BERENIKE"])
B("Cats with iron collars, dogs, and even monkeys brought all the way from India.", ["indy collars"], shot="wide")

# ------------------------------------------------------------ greece and rome
C("greece and rome")
B("The Greeks loved their dogs as well.", ["kalli petdog"], "kalli", "field", "ad_meadow_green", "wide", ["[label] GREECE AND ROME"])
B("Alexander the Great is said to have named a whole city after his dog, Peritas.", ["nikos dogcity"], "nikos", "field", "ad_meadow_green", "wide", ["[cue] Peritas | label PERITAS"])
B("The Romans put a sign at the door: cave canem. Beware of the dog.", ["vesp cavecanem"], "vesp", "tavern", "pl_roman_bath", "wide")
B("And they wrote sweet poems on their dogs' graves.", ["vesp dogtomb"], "vesp", "field", "ad_cemetery", "wide")
B("One little dog named Margarita, which means pearl, got her own marble tombstone.", ["vesp pearltomb"], shot="wide")
B("It says she never barked without a reason. But now she is silent.", ["vesp silentstone"], shot="mid")
B("Rich Roman ladies carried tiny lapdogs around, a bit like handbag dogs today.", ["julia lapdog"], "julia", "tavern", "pl_roman_bath", "wide")
B("Rich Romans also had much stranger pets.", ["vesp shrug"], "vesp", "tavern", "pl_roman_bath", "mid")
B("A Roman lady named Antonia put gold earrings on her favourite pet eel.", ["julia eelpond"], "julia", "tavern", "pl_roman_bath", "wide")
B("And when the rich politician Crassus lost his pet eel, he dressed in mourning clothes and wept.", ["vesp eelcry"], "vesp", "tavern", "pl_roman_bath", "wide")
B("The Roman poet Catullus wrote a poem about his girlfriend's pet sparrow.", ["catul sparrow"], "catul", "tavern", "pl_roman_bath", "wide")
B("And then another one, when the little sparrow died.", ["catul sparrowsad"], shot="wide")

# ------------------------------------------------------------ the answer
C("the answer")
B("So now, go back to the beginning.", ["grug pointup"], "grug", "forest", "ad_forest_floor", "mid")
B("The hungry wolf, staring at you from the bushes.", ["grug wolfeyes"], shot="wide")
B("Did cavemen have pets?", ["grug shrug"], shot="mid", extra=["[pop question above]"])
B("Almost certainly, yes.", ["grug wincheer"], shot="mid")
B("Fourteen thousand years ago, somebody nursed a sick puppy that could not do any work at all.", ["grug puppycare"], "grug", "cave", "pl_cave_snow", "wide")
B("Sixteen thousand years ago, somebody could not leave his fox behind.", ["indy gravetogether"], "indy", "cave", "pl_valdaro", "wide")
B("A pet probably started as a helper, a guard, or a mouse catcher.", ["grug dogwork"], "grug", "field", "ad_meadow_green", "wide")
B("It started with a hungry wolf and a leg of meat.", ["grug wolffeed"], "grug", "field", "ad_winter_field", "wide")
B("But somewhere along the way, it became family.", ["grug petfamily"], "grug", "cave", "pl_cave_slab", "wide")
B("Today, hundreds of millions of dogs and cats live with us.", ["dan petcrowd"], "dan", "living", "s_bedroom_night", "wide")
B("Some of them have more clothes than we do.", ["dan dogsweater"], shot="wide")
B("So answer me again. Yes or no. Did cavemen have pets, just like us?", ["grug shrug"], "grug", "cave", "pl_cave_slab", "wide", ["[pop question above]"])
B("Tell me in the comments. And tell me your pet's name.", ["grug readcomments"], shot="mid")
B("And if this made you smile, like the video and subscribe.", ["grug pointup wincheer@subscribe"], shot="wide")
B("Then go and give your pet a treat.", ["dan givetreat"], "dan", "living", "s_bedroom_night", "wide")
B("After fifteen thousand years of puppy eyes, it has earned it.", ["dan dogwink"], shot="wide")
beats.append("[music off]\n[plate pl_cave_slab]\n[end] DID CAVEMEN HAVE PETS? | Yes or no - tell me in the comments.")

script = HEAD + "\n".join(beats) + "\n"
os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "pets.txt"), "w", encoding="utf-8").write(script)
used = sorted(set(re.findall(r"\[plate (\w+)\]", script)))
open(os.path.join(OUT, "plates", "pets_copy.txt"), "w").write("\n".join("%s %s" % (PLATE_SOURCES[u], u) for u in used) + "\n")
lines = re.findall(r"^NARRATOR[^:]*:\s*(.*)$", script, re.M)
words = sum(len(x.split()) for x in lines)
print("beats", len(lines), "words", words, "chars", sum(len(x) for x in lines), "minutes ~%.1f" % (words / 158.0))
print("plates", used, "unknown", [u for u in used if u not in PLATE_SOURCES])
