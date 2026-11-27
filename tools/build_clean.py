# -*- coding: utf-8 -*-
"""Builds scripts/clean.txt and plates/clean_copy.txt - "How Did Cavemen Stay Clean Without Soap?"
(Hypothesis.Animated, storyteller voice, funny, one sentence per beat).
No new pictures are painted: every background is an existing cartoon plate
(pleasure / afterdeath / sleep videos), copied into plates\\clean by MAKE_CLEAN_VIDEO.bat.

    python tools/build_clean.py <out_root>
"""
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

HEAD = """TITLE: How Did Cavemen Stay Clean Without Soap?
PLATES: clean
COVER: HOW DID CAVEMEN | STAY CLEAN? | (no soap, no shower)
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
CAST: zana | skirt | long | brown | tan | gatherer
CAST: ra | stick | short | black | bronze | egyptian
CAST: ea | stick | short | black | olive | sumerian | beard
CAST: vesp | stick | short | grey | pale | toga
CAST: julia | skirt | bun | brown | pale | toga
CAST: catul | stick | curly | brown | pale | toga
# "How Did Cavemen Stay Clean Without Soap?" - storyteller cut, same voice and mood as
# sleep / toilet / injury / jealousy / pets: calm, second person, short sentences, no
# contractions, dry humour, a yes/no question in the hook answered at the end, a reality
# check, a mid-video subscribe. ONE SENTENCE PER BEAT.
# Facts (checked): Japanese macaques bathe in hot springs (Jigokudani); chimpanzees groom each
# other to remove dirt and parasites; human pubic lice came from gorilla lice ~3 million years
# ago (Reed et al. 2007); clothing lice split from head lice ~83,000-170,000 years ago, a clue
# to when clothes began (Toups et al. 2011); the Lachish ivory comb, ~1700 BC, "May this tusk
# root out the lice of the hair and the beard", with louse remains on it (Vainstub et al.
# 2022); saponin plants (soapwort, yucca root) foam in water; wood ash + water makes lye; Himba
# women use otjize (butter + red ochre) and daily smoke baths instead of water; olfactory
# adaptation ("nose blindness"); Babylon ~2800 BC: fat boiled with ash, early soap-like
# recipes mostly for washing wool and cloth; Ebers papyrus ~1550 BC: oils + alkaline salts;
# natron; Herodotus 2.37: priests shave the whole body every other day and wash in cold water
# twice a day and twice a night; Mohenjo-daro Great Bath ~2500 BC; Greek and Roman oil and the
# strigil; athletes' scraped grime (gloios) sold as medicine; the gladiator face-cream story is
# not well sourced; Marcus Aurelius, Meditations 8.24 (oil, sweat, dirt, greasy water); Roman
# fullers washed clothes in urine; Vespasian's urine tax, "money does not stink"; Catullus 39
# (Egnatius' urine-white teeth); Pliny NH 28.191: Gauls' soap of tallow and ash, for reddening
# hair; Aretaeus: Gallic soap used on the body.
"""

PLATE_SOURCES = {
    "pl_cave_slab": "pleasure", "pl_campfire": "pleasure", "pl_hotspring": "pleasure", "pl_great_bath": "pleasure",
    "pl_roman_bath": "pleasure", "pl_egypt_hall": "pleasure", "pl_mesopotamia": "pleasure", "pl_sumer_stage": "pleasure",
    "pl_dig": "pleasure", "pl_lab": "pleasure", "pl_museum": "pleasure", "pl_cave_snow": "pleasure", "pl_cave_sunset": "pleasure",
    "ad_meadow_green": "afterdeath", "ad_forest_floor": "afterdeath",
    "s_nile_marsh": "sleep", "s_bedroom_night": "sleep", "s_savanna_dusk": "sleep", "s_hadza_camp": "sleep", "s_tundra_day": "sleep",
}

beats = []
_cur = {"stage": None, "scene": None, "plate": None}


def B(line, dos=(), stage=None, scene=None, plate=None, shot="wide", extra=()):
    # whoever acts must be on stage: carry the last scene/plate and re-stage when the cast changes
    who = [d.split()[0] for d in dos]
    if stage is None and who and _cur["stage"] is not None and sorted(who) != sorted(_cur["stage"].split(", ")):
        stage = ", ".join(who)
        scene = scene or _cur["scene"]
        plate = plate or _cur["plate"]
    if stage:
        _cur["stage"] = stage
    if scene:
        _cur["scene"] = scene
    if plate:
        _cur["plate"] = plate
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
B("Imagine you are a caveman, and you just spent the whole day hunting.", ["grug huntdirty"], "grug", "field", "s_savanna_dusk", "wide")
B("You are covered in mud. And sweat. And blood. And a little bit of smoke.", ["grug mudlayers"], shot="wide")
B("The flies have noticed you.", ["grug flybuzz"], shot="mid")
B("Your hair has twigs in it. And something is moving in your beard.", ["grug beardbug"], shot="mid")
B("You come home to the cave, and your partner takes one sniff.", ["una sniffwhoa", "grug flybuzz"], "una, grug", "cave", "pl_cave_slab", "wide")
B("There is no soap. No shower. No shampoo. No deodorant.", ["grug nosoapcards"], "grug", "cave", "pl_cave_slab", "wide")
B("So here is the question.", ["grug pointup"], shot="mid")
B("Did cavemen ever wash? Or did everyone just stink, all the time?", ["grug stinkcloud"], shot="wide", extra=["[pop question above]"])
beats.append("[title] HOW DID CAVEMEN | STAY CLEAN?")
B("But first, a quick yes or no in the comments.", ["grug pointup readcomments@comments"], "grug", "cave", "pl_cave_slab", "mid")
B("Did cavemen stink?", ["grug sniffarmpit"], shot="wide", extra=["[pop question above]"])
B("Hold on to that answer. I am asking again at the end.", ["grug pointup proud@end"], shot="mid")

# ------------------------------------------------------------ animals clean themselves
C("animals")
B("Let us start with something simple. Animals stay clean without soap all the time.", ["doc shrug"], "doc", "field", "ad_meadow_green", "mid", ["[label] ANIMALS DO IT"])
B("Cats lick themselves for hours every day.", ["doc catlick"], shot="wide")
B("Birds take baths in dust, to shake out the bugs.", ["doc dustbird"], shot="wide")
B("Elephants throw mud on their backs, like sunscreen.", ["doc elephantmud"], shot="wide")
B("Pigs roll in mud too. It cools them down, and when it dries, the bugs come off with it.", ["doc pigmud"], shot="wide")
B("And in Japan, snow monkeys sit in hot springs in the middle of winter.", ["doc snowmonkey"], "doc", "field", "pl_hotspring", "wide", ["[cue] Japan | label SNOW MONKEYS"])
B("Our closest cousins, the chimpanzees, have another trick.", ["doc chimpwatch"], "doc", "forest", "ad_forest_floor", "wide")
B("They clean each other.", ["doc chimpgroom"], shot="wide")
B("A chimp will spend hours picking dirt, dead skin and little bugs out of a friend's fur.", ["doc chimpgroom2"], shot="wide")
B("It keeps them clean. And it keeps them friends.", ["doc chimphug"], shot="mid")
B("So the very first way humans stayed clean was probably the same.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid")
B("Fingers, and a friend.", ["una groomhead", "grug groomsit"], "una, grug", "cave", "pl_cave_slab", "wide")

# ------------------------------------------------------------ lice
C("lice")
B("Because the real enemy was not dirt. It was lice.", ["grug liceitch"], "grug", "field", "ad_meadow_green", "wide", ["[label] LICE"])
B("Tiny bugs that live in your hair and drink your blood.", ["doc licecard"], "doc", "lab", "pl_lab", "wide")
B("And lice are older than humans. Our ape ancestors already had them.", ["doc licetimeline"], shot="wide")
B("One kind of human louse even jumped over from gorillas, about three million years ago.", ["doc gorillalice"], shot="wide", extra=["[cue] gorillas | label FROM GORILLAS"])
B("Nobody knows exactly how. And honestly, nobody wants to know.", ["doc facecover"], shot="mid")
B("So how do you fight lice with no shampoo?", ["grug liceitch"], "grug", "cave", "pl_cave_slab", "mid", ["[pop question above]"])
B("You pick them out, one by one, and crush them between your nails.", ["una licecrush", "grug groomsit"], "una, grug", "cave", "pl_cave_slab", "wide")
B("Or you get rid of the hair completely.", ["grug headshave"], "grug", "cave", "pl_cave_slab", "wide")
B("Scientists even used lice to find out when we started wearing clothes.", ["doc pointup"], "doc", "lab", "pl_lab", "mid")
B("Body lice are a special kind that can only live in clothing.", ["doc liceclothes"], shot="wide")
B("Their DNA says they split from head lice somewhere around one hundred thousand years ago.", ["doc licedna"], shot="wide", extra=["[cue] hundred | label ~100,000+ YEARS AGO"])
B("So that is roughly when people started wearing clothes all the time. And the lice moved in.", ["grug licemove"], "grug", "field", "ad_meadow_green", "wide")
B("Later, people made combs to fight them.", ["indy combfind"], "indy", "cave", "pl_dig", "wide")
B("In Israel, archaeologists found an ivory comb about three thousand seven hundred years old.", ["indy combcard"], shot="wide", extra=["[cue] Israel | label ~3,700 YEARS OLD"])
B("It has one of the oldest sentences ever written in an alphabet.", ["doc combtext"], "doc", "library", "pl_museum", "wide")
B("And the sentence says: may this tusk root out the lice of the hair and the beard.", ["doc combread"], shot="wide")
B("When scientists looked closer, they found a dead louse still stuck in the comb.", ["doc combmagnify"], shot="wide")
B("The oldest sentence in the alphabet is about lice. Humans have priorities.", ["grug bellylaugh"], "grug", "cave", "pl_cave_slab", "wide")

# ------------------------------------------------------------ the caveman toolkit
C("the caveman toolkit")
B("So what did cavemen use to wash?", ["grug shrug"], "grug", "field", "s_nile_marsh", "mid", ["[label] THE CAVEMAN KIT", "[pop question above]"])
B("First, water. Rivers, lakes and the sea.", ["grug riverdip"], shot="wide")
B("In summer, that is lovely.", ["grug riversplash"], shot="wide")
B("In the Ice Age, it is a terrible idea.", ["grug icewater"], "grug", "field", "s_tundra_day", "wide")
B("Second, sand and grit, to scrub off the dirt, like a rough sponge.", ["grug sandscrub"], "grug", "field", "s_nile_marsh", "wide")
B("Third, ash from the fire.", ["una ashscoop"], "una", "cave", "pl_cave_slab", "wide")
B("Mix wood ash with water, and you get something slippery that cuts through grease.", ["una ashmix"], shot="wide")
B("That slippery stuff is called lye. Remember it. It will be important later.", ["una lyeshow"], shot="mid", extra=["[cue] lye | label LYE"])
B("Fourth, plants.", ["zana pickplant"], "zana", "field", "ad_meadow_green", "wide")
B("Some plants, like soapwort and yucca root, make real foam when you rub them in water.", ["zana plantfoam"], shot="wide", extra=["[cue] soapwort | label SOAPWORT"])
B("Nature's shampoo.", ["zana foamhair"], shot="mid")
B("Fifth, scraping. A smooth stick or a bone, to scrape the sweat and grease off your skin.", ["grug bonescrape"], "grug", "cave", "pl_cave_slab", "wide")
B("And mud. Rub it on, let it dry, and peel it off. The dirt comes with it.", ["grug mudpeel"], "grug", "field", "s_nile_marsh", "wide")
B("In the cold, people probably rubbed animal fat into their skin too, like a lotion, to stop it cracking.", ["grug icewater fatlotion@fat"], "grug", "cave", "pl_cave_snow", "wide")
B("And finally, the most surprising one. Smoke.", ["una smokecloud"], "una", "cave", "pl_cave_slab", "wide")
B("In Namibia today, Himba women are not allowed to wash with water.", ["zana nowater"], "zana", "field", "s_savanna_dusk", "wide", ["[cue] Namibia | label NAMIBIA"])
B("Instead, every day, they bend over smoking herbs and let the smoke clean their skin.", ["zana smokebath"], shot="wide")
B("Then they cover their skin and hair with butter mixed with red earth, called otjize.", ["zana otjize"], shot="wide", extra=["[cue] otjize | label OTJIZE"])
B("It protects them from the sun, from bugs, and it smells good.", ["zana redshine"], shot="wide")
B("And in some places, people got lucky.", ["grug steamspot"], "grug", "field", "s_tundra_day", "wide")
B("They had hot springs. A natural hot bath, with no fire needed.", ["grug hotsoak"], "grug", "field", "pl_hotspring", "wide")

# ------------------------------------------------------------ did they stink?
C("did they stink")
B("But be honest. Did cavemen smell?", ["grug sniffarmpit"], "grug", "cave", "pl_cave_slab", "mid")
B("To us, today, probably yes.", ["dan nosepinch"], "dan", "living", "s_bedroom_night", "wide")
B("But to them? Probably not much.", ["grug shrug"], "grug", "cave", "pl_cave_slab", "mid")
B("Your nose gets used to smells very fast. Scientists call it nose blindness.", ["doc noseblind"], "doc", "lab", "pl_lab", "wide", ["[cue] blindness | label NOSE BLINDNESS"])
B("And here is a funny fact. Fresh sweat has almost no smell at all.", ["doc sweatdrop"], shot="wide")
B("The smell comes from tiny bacteria on your skin, eating your sweat.", ["doc bacteriaeat"], shot="wide")
B("So no washing means more bacteria. And more bacteria means more smell.", ["doc bacteriamore"], shot="wide")
B("If everyone in the tribe smells like smoke and sweat, nobody notices.", ["grug tribesmoke"], "grug", "cave", "pl_cave_slab", "wide")
B("And smoke actually helps. It covers smells, and it keeps bugs away.", ["grug smokeflies"], shot="wide")
B("A new person walking in, though? That person you would notice.", ["dan cavevisit"], "dan", "cave", "pl_cave_slab", "wide")

# ------------------------------------------------------------ reality check + subscribe
C("reality check + subscribe")
B("Now, a reality check.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid", ["[label] REALITY CHECK"])
B("Washing leaves no bones and no tools behind.", ["indy dig_nothing"], "indy", "cave", "pl_dig", "wide")
B("We cannot dig up a bath from forty thousand years ago.", ["indy dig_nothing shrug@bath"], shot="wide")
B("So a lot of this is a careful guess, built from animals, lice, and people who live without soap today.", ["doc cleanclues licecard@lice"], "doc", "lab", "pl_lab", "wide")
B("By the way, if you are enjoying this, hit like and subscribe.", ["grug pointup wincheer@subscribe"], "grug", "cave", "pl_cave_slab", "mid")
B("It is free. Unlike soap, back then.", ["grug soapbar"], shot="wide")

# ------------------------------------------------------------ the first soap
C("the first soap")
B("So who invented soap?", ["ea shrug"], "ea", "library", "pl_mesopotamia", "mid", ["[label] THE FIRST SOAP", "[pop question above]"])
B("Remember the lye? The slippery ash water?", ["una lyeshow"], "una", "cave", "pl_cave_slab", "mid")
B("About four thousand eight hundred years ago, in Babylon, people wrote down a recipe: boil animal fat with ash.", ["ea readtablet soapboil@boil"], "ea", "library", "pl_mesopotamia", "wide", ["[cue] Babylon | label BABYLON"])
B("Fat plus lye. That is the basic recipe for soap, even today.", ["ea soapequation"], shot="wide")
B("But here is the funny part. They mostly did not use it on people.", ["ea shrug"], shot="mid")
B("They used it to wash wool and cloth.", ["ea woolwash"], "ea", "library", "pl_sumer_stage", "wide")
B("In Egypt, a medical scroll about three and a half thousand years old mixes oils with alkaline salts, to treat skin problems.", ["ra papyrus perfume@oils"], "ra", "library", "pl_egypt_hall", "wide")
B("So for a long time, your clothes got soap, and you did not.", ["grug soapjealous"], "grug", "cave", "pl_cave_slab", "wide")

# ------------------------------------------------------------ egypt and the indus
C("egypt and the indus")
B("The ancient Egyptians were famous for being clean.", ["ra proud"], "ra", "library", "pl_egypt_hall", "wide", ["[label] EGYPT"])
B("They washed with natron, a natural salt from dry lakes that cleans skin and kills smells.", ["ra natron"], "ra", "field", "s_nile_marsh", "wide", ["[cue] natron | label NATRON"])
B("They mixed oils with plants and salts into creams and perfumes.", ["ra perfume"], "ra", "library", "pl_egypt_hall", "wide")
B("Rich Egyptians even had a bathroom: a stone slab where a servant poured water over them, and a drain to take it away.", ["ra showerslab coldwash@poured"], shot="wide")
B("And paintings show party guests with strange cones on their heads.", ["ra headcone"], shot="wide")
B("Some experts think they were made of scented fat that slowly melted in the heat. Nobody is completely sure.", ["ra headcone conemelt@melted"], shot="wide")
B("And the priests were extreme.", ["ra pointup"], shot="mid")
B("The Greek historian Herodotus wrote that they shaved their whole body every other day, so no lice could live on them.", ["ra baldshave shiverbath@lice"], shot="wide")
B("And they washed in cold water twice every day, and twice every night.", ["ra coldwash"], shot="wide")
B("Four cold baths a day. Just to be safe.", ["ra shiverbath"], shot="mid")
B("Even earlier, about four thousand five hundred years ago, the city of Mohenjo daro in the Indus Valley built a giant public bath.", ["indy binocs pointbath@giant"], "indy", "field", "pl_great_bath", "wide", ["[cue] Mohenjo | label THE GREAT BATH"])
B("Bricks sealed with tar, so not a drop leaked out.", ["indy brickseal"], shot="wide")
B("One of the oldest public pools in the world.", ["grug poolswim"], "grug", "field", "pl_great_bath", "wide")

# ------------------------------------------------------------ greece and rome
C("greece and rome")
B("Then came the Greeks and Romans. And they had a very strange way of getting clean.", ["vesp shrug"], "vesp", "tavern", "pl_roman_bath", "mid", ["[label] GREECE AND ROME"])
B("Greek athletes trained naked in the gymnasium, and got very, very sweaty.", ["catul athleterun"], "catul", "field", "ad_meadow_green", "wide")
B("No soap. Instead, they rubbed olive oil all over their body.", ["vesp oilrub"], shot="wide")
B("The oil soaked up the dirt and sweat.", ["vesp oilshine"], shot="wide")
B("Then a slave scraped it all off with a curved metal tool called a strigil.", ["vesp strigil"], shot="wide", extra=["[cue] strigil | label STRIGIL"])
B("The grey goo that came off was not always thrown away.", ["vesp googoo"], shot="wide")
B("The scrapings from famous athletes were sold as medicine.", ["vesp goosell"], shot="wide")
B("Some stories even say rich Romans bought gladiator sweat as face cream. Historians are not sure that one is true.", ["julia facecream shrug@Historians"], "julia", "tavern", "pl_roman_bath", "wide")
B("The Romans also loved their public baths.", ["vesp bathwave"], "vesp", "tavern", "pl_roman_bath", "wide")
B("Hot rooms, warm pools, cold pools, massages and snacks. A whole day out.", ["vesp bathday"], shot="wide")
B("It was also very loud. The writer Seneca lived above a bath and complained about the noise.", ["vesp earscover"], shot="wide")
B("Grunting weightlifters, sellers shouting about sausages, and a hair plucker pulling out armpit hairs while his customers screamed.", ["vesp earscover armpitpluck@plucker"], shot="wide")
B("The biggest ones could hold more than a thousand people at once.", ["vesp bathcrowd"], shot="wide")
B("The floors were heated by fires burning underneath, in a system called a hypocaust.", ["vesp hypocaust"], shot="wide", extra=["[cue] hypocaust | label HYPOCAUST"])
B("Some baths even let men and women bathe together, until later emperors banned it.", ["julia bathban"], "julia", "tavern", "pl_roman_bath", "wide")
B("But the water was not changed very often.", ["vesp dirtywater"], shot="wide")
B("The emperor Marcus Aurelius described his bath as oil, sweat, dirt and greasy water.", ["vesp eww"], shot="mid")
B("And how did Romans wash their clothes?", ["catul shrug"], "catul", "tavern", "pl_roman_bath", "mid", ["[pop question above]"])
B("With urine.", ["catul peepot"], shot="wide")
B("The ammonia in old urine cuts through grease, so laundries collected it in big pots on the street.", ["catul peecollect"], "catul", "field", "pl_sumer_stage", "wide")
B("Workers then stomped the clothes in it, like grapes.", ["catul stomp"], shot="wide")
B("The emperor Vespasian even put a tax on it.", ["vesp coinsmell"], "vesp", "tavern", "pl_roman_bath", "wide")
B("When his son complained, he held up a coin and said: money does not stink.", ["vesp coinsniff"], shot="mid", extra=["[cue] money | label MONEY DOES NOT STINK"])
B("The poet Catullus even made fun of a man whose teeth were super white, because he brushed them with urine.", ["catul pointlaugh whiteteeth@white"], "catul", "tavern", "pl_roman_bath", "wide")
B("And real soap for your body? The Romans wrote that the Gauls, in France, made it from fat and ash.", ["catul soapbar soapgaul@Gauls"], shot="wide")
B("But the Gauls mostly used it to dye their hair red.", ["catul redhair"], shot="wide")
B("And after Rome fell, many bathhouses in Europe closed.", ["grug bathclosed"], "grug", "tavern", "pl_roman_bath", "wide")
B("Centuries later, some doctors even warned that hot water opened your skin to disease.", ["doc doctorwarn"], "doc", "lab", "pl_lab", "wide")
B("So in some ways, a Roman was cleaner than a person living a thousand years after him.", ["vesp proud"], "vesp", "tavern", "pl_roman_bath", "wide")

# ------------------------------------------------------------ the answer
C("the answer")
B("So now, go back to the beginning.", ["grug pointup"], "grug", "field", "s_savanna_dusk", "mid")
B("You, a caveman, covered in mud and sweat, with flies all around you.", ["grug mudlayers"], shot="wide")
B("Did cavemen stink?", ["grug sniffarmpit"], shot="mid", extra=["[pop question above]"])
B("To our noses today, almost certainly, yes.", ["dan nosepinch"], "dan", "living", "s_bedroom_night", "wide")
B("But they were not just dirty and lazy.", ["grug shrug"], "grug", "field", "s_nile_marsh", "mid")
B("They used rivers, sand, ash, foaming plants, smoke, and a friend's fingers to pick out the lice.", ["grug toolkitrow"], shot="wide")
B("And when they finally invented soap, they used it on their sheep first.", ["ea woolwash"], "ea", "library", "pl_sumer_stage", "wide")
B("The Romans scraped themselves with oil, and washed their clothes in urine.", ["vesp strigil"], "vesp", "tavern", "pl_roman_bath", "wide")
B("Today, you can take a hot shower with soap every single morning.", ["dan showersong"], "dan", "living", "s_bedroom_night", "wide")
B("That would have looked like magic to a caveman. And like a waste of perfectly good fat.", ["grug soapbar"], "grug", "cave", "pl_cave_slab", "wide")
B("So answer me again. Yes or no. Did cavemen stink?", ["grug stinkcloud"], shot="wide", extra=["[pop question above]"])
B("Tell me in the comments. I read every one.", ["grug readcomments"], shot="mid")
B("And if this made you smile, like the video and subscribe.", ["grug pointup wincheer@subscribe"], shot="wide")
B("Then go and enjoy your shower.", ["dan showersong"], "dan", "living", "s_bedroom_night", "wide")
B("Your ancestors would have killed for it. Well, they would have killed a mammoth for the fat.", ["dan soapthumb"], shot="wide")
beats.append("[music off]\n[plate pl_cave_slab]\n[end] HOW DID CAVEMEN STAY CLEAN? | Did they stink? Yes or no - tell me in the comments.")

script = HEAD + "\n".join(beats) + "\n"
os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "clean.txt"), "w", encoding="utf-8").write(script)
used = sorted(set(re.findall(r"\[plate (\w+)\]", script)))
open(os.path.join(OUT, "plates", "clean_copy.txt"), "w").write("\n".join("%s %s" % (PLATE_SOURCES[u], u) for u in used) + "\n")
lines = re.findall(r"^NARRATOR[^:]*:\s*(.*)$", script, re.M)
words = sum(len(x.split()) for x in lines)
print("beats", len(lines), "words", words, "chars", sum(len(x) for x in lines), "minutes ~%.1f" % (words / 158.0))
print("plates", used, "unknown", [u for u in used if u not in PLATE_SOURCES])
