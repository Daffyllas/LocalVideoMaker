# -*- coding: utf-8 -*-
"""Builds scripts/high.txt and plates/high_copy.txt - "When Did Humans First Get High?"
(Hypothesis.Animated, documentary storyteller voice: second person cold open, contractions,
'here's the thing', a wild theory, a reality check, a mid-video subscribe).
No new pictures are painted: every background is an existing cartoon plate, copied into
plates\\high by MAKE_HIGH_VIDEO.bat.

    python tools/build_high.py <out_root>
"""
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

HEAD = """TITLE: When Did Humans First Get High?
PLATES: high
COVER: WHEN DID HUMANS | FIRST GET HIGH? | (older than you think)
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
CAST: dan | stick | short | black | pale | hoodieblue
CAST: sham | stick | long | black | tan | shaman
CAST: ea | stick | short | black | olive | sumerian | beard
CAST: ra | stick | short | black | bronze | egyptian
CAST: nikos | stick | curly | black | olive | toga | beard
CAST: kalli | skirt | bun | black | olive | toga
# "When Did Humans First Get High?" - documentary storyteller cut: second-person cold open,
# conversational, contractions allowed, short punchy lines mixed with longer ones, a wild
# theory, a reality check, a mid-video subscribe. ONE OR TWO SENTENCES PER BEAT.
# Not medical advice and not an invitation: several of these plants are deadly.
# Facts (checked): Raqefet Cave (Israel), Natufians, ~13,000-year-old residue of brewed
# wheat/barley beer in stone mortars, linked to funerary feasting (Liu et al. 2018); Jiahu
# (China), ~9,000-year-old mixed drink of rice, honey and fruit (McGovern et al. 2004);
# Bossou, Guinea: wild chimpanzees drink fermented raffia palm sap with leaf sponges
# (Hockings et al. 2015); the marula-drunk elephant story was argued to be a myth (Morris et
# al. 2006); Tasmanian wallabies eating opium poppies and making crop circles (2009 report);
# reindeer and fly agaric mushrooms (Siberian folklore and observation); dolphins nibbling
# pufferfish filmed for the BBC (2013, anecdotal); Ronald K. Siegel, Intoxication (1989):
# the "fourth drive"; Robert Dudley's "drunken monkey" idea; Shanidar "flower burial"
# pollen now thought to come from burrowing rodents or bees; Cueva de los Murcielagos
# (Spain): directly dated opium poppy capsules ~6,200 years old in grass bags with burials;
# Shumla Caves (Texas): peyote buttons ~5,700 years old; Jirzankal cemetery (Pamirs, China),
# ~2,500 years old: wooden braziers with burned high-THC cannabis, harps in the graves
# (Ren et al. 2019); Es Carritx (Menorca), ~3,000 years: hair in sealed wood/antler tubes
# with atropine, scopolamine and ephedrine (Guerra-Doce et al. 2023); Mesoamerican
# mushroom stones up to ~3,000 years old; Cueva del Chileno (Bolivia) ~1,000-year-old
# ritual bundle of three fox snouts with DMT, harmine, bufotenine and cocaine traces
# (Miller et al. 2019); ayahuasca combines a vine and a leaf; Egyptian blue lotus art;
# the Sumerian "joy plant" name is a doubtful translation; Eleusinian Mysteries, kykeon,
# secrecy on pain of death; ergot found in a cup and between a dead man's teeth at Mas
# Castellar de Ponts, Spain (debated); Terence McKenna, Food of the Gods (1992): the
# "stoned ape" idea - rejected by most scientists; psilocybin grows new neural connections
# in mice (Shao et al. 2021).
"""

PLATE_SOURCES = {
    "pl_raqefet": "pleasure", "pl_jiahu": "pleasure", "pl_cave_fire": "pleasure", "pl_lascaux": "pleasure",
    "pl_sulawesi": "pleasure", "pl_cave_hands": "pleasure", "pl_rooftop": "pleasure", "pl_dig": "pleasure",
    "pl_lab": "pleasure", "pl_museum": "pleasure", "pl_egypt_hall": "pleasure", "pl_mesopotamia": "pleasure",
    "pl_wheat": "pleasure", "pl_cave_slab": "pleasure",
    "ad_forest_floor": "afterdeath", "ad_meadow_green": "afterdeath", "ad_farm_field": "afterdeath",
    "s_tundra_day": "sleep", "s_tundra_night": "sleep", "s_savanna_dusk": "sleep", "s_nile_marsh": "sleep",
    "s_bedroom_night": "sleep",
}

beats = []
_cur = {"stage": None, "scene": None, "plate": None}


def B(line, dos=(), stage=None, scene=None, plate=None, shot="wide", extra=()):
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
B("Imagine it's thirteen thousand years ago, and you're crouched in a cave on a hillside in what is now Israel.", ["una wildgrain mortarpound@crouched"], "una", "cave", "pl_raqefet", "wide")
B("Someone important has died, and the whole band is getting ready for a farewell feast.", ["grug mourn", "una mortarpound"], "grug, una", "cave", "pl_raqefet", "wide")
B("You're pounding wild wheat into a hole carved straight into the cave floor.", ["una mortarpound"], "una", "cave", "pl_raqefet", "mid")
B("You add water. You wait a few days. It starts to bubble, and it starts to smell a little funny.", ["una mortarbubble"], shot="wide")
B("You take a sip. And something strange happens inside your head.", ["una firstsip"], shot="mid")
B("Thousands of years later, scientists scraped those stone holes and found the chemical leftovers of beer.", ["doc residuescrape"], "doc", "cave", "pl_raqefet", "wide", ["[cue] beer | label 13,000-YEAR-OLD BEER"])
B("The oldest beer ever found. Brewed before farms, before towns, before anyone had written a single word.", ["doc beertimeline"], "doc", "lab", "pl_lab", "wide")
B("And here's the thing. That beer isn't the beginning of this story. Not even close.", ["doc pointup"], shot="mid")
B("Because the urge to change how your own mind feels might be older than farming, older than language, and maybe even older than humans.", ["grug thinkspiral timelinepush@farming"], "grug", "cave", "pl_cave_slab", "wide")
B("And there's one theory about it so wild that most scientists won't touch it.", ["grug whisper"], shot="mid")
B("We'll get there. Stay with me.", ["grug pointup"], shot="mid")
beats.append("[title] WHEN DID HUMANS | FIRST GET HIGH?")

# ------------------------------------------------------------ animals
C("animals")
B("Before we even talk about people, let's talk about animals. Because a lot of them do this too.", ["doc shrug"], "doc", "field", "ad_meadow_green", "mid", ["[label] ANIMALS DO IT TOO"])
B("In Siberia, reindeer go looking for a bright red mushroom with white spots called fly agaric.", ["doc reindeermush"], "doc", "field", "s_tundra_day", "wide", ["[cue] fly | label FLY AGARIC"])
B("They eat it, and then they stagger around, twitch their heads and run in strange little circles.", ["doc reindeerwobble"], shot="wide")
B("In Tasmania, wallabies have broken into fields of opium poppies grown for medicine.", ["doc wallabypoppy"], "doc", "field", "ad_farm_field", "wide", ["[cue] Tasmania | label TASMANIA"])
B("They munched the poppies, then hopped around in circles, flattening the crop.", ["doc wallabycircle"], shot="wide")
B("The farmers called them crop circles. A government report actually had to mention the wallabies.", ["doc cropreport"], shot="wide")
B("In the Amazon, jaguars have been filmed chewing on a vine that people use in a famous hallucinogenic brew.", ["doc jaguarvine"], "doc", "forest", "pl_sulawesi", "wide")
B("After chewing it, they roll around on the ground like house cats with catnip.", ["doc jaguarroll"], shot="wide")
B("And then there are the dolphins.", ["doc dolphinsea"], "doc", "field", "s_nile_marsh", "wide")
B("A film crew caught young dolphins gently chewing a pufferfish, then passing it to a friend.", ["doc dolphinpass"], shot="wide")
B("The pufferfish releases a tiny dose of poison. And the dolphins float at the surface, staring at their own reflections.", ["doc dolphinpass dolphinfloat@float"], shot="wide")
B("Nobody knows for sure if they were getting high. But it really looked like they were.", ["doc shrug"], shot="mid")
B("Now, you may have heard that elephants get drunk on fallen marula fruit. That one is probably a myth.", ["doc elephantmyth"], "doc", "field", "ad_meadow_green", "wide")
B("Scientists worked out an elephant would need to eat a mountain of rotten fruit, very fast, to feel anything.", ["doc elephantfruitpile"], shot="wide")
B("But our closest cousins? They really do drink.", ["doc chimpcousin"], "doc", "forest", "ad_forest_floor")
B("In Guinea, villagers collect sweet palm sap in plastic containers up in the trees, and it ferments into palm wine.", ["doc palmtap toast@ferments"], shot="wide", extra=["[cue] Guinea | label PALM WINE"])
B("Wild chimpanzees climb up, chew leaves into a sponge, dip it in, and suck out the wine.", ["doc chimpsponge"], shot="wide")
B("Some of them drink enough to look clearly tipsy. Then they go to sleep.", ["doc chimpsleepy"], shot="wide")
B("A scientist named Ronald Siegel spent years studying animals like these.", ["doc readbook"], "doc", "lab", "pl_lab", "wide")
B("He came to a bold conclusion. That wanting to change your mind might be a basic drive, like hunger, thirst and love.", ["doc drivechart"], shot="wide", extra=["[cue] drive | label THE FOURTH DRIVE"])
B("Another scientist thinks our love of alcohol started when our ape ancestors ate ripe, fermenting fruit off the forest floor.", ["doc readbook fruitape@ape"], shot="wide")
B("Ripe fruit smelled of alcohol. And ripe fruit meant sugar, energy, and survival.", ["doc fruitsmell"], shot="wide")
B("So when the first humans found plants that did strange things to their heads, they weren't inventing something new.", ["grug pickmushroom"], "grug", "field", "ad_meadow_green", "wide")
B("They were following a very, very old instinct.", ["grug sniffplant"], shot="mid")

# ------------------------------------------------------------ the evidence problem
C("the evidence problem")
B("So when did humans start? Honestly, we'll probably never know the exact moment.", ["indy shrug"], "indy", "cave", "pl_dig", "mid", ["[label] THE PROBLEM", "[pop question above]"])
B("Because getting high leaves almost nothing behind.", ["indy dig_nothing"], shot="wide")
B("Leaves rot. Smoke drifts away. Mushrooms turn to mush. Even bones crumble to dust.", ["indy rotaway"], shot="wide")
B("To find proof, archaeologists need a lucky accident. Sticky residue in a sealed pot. Seeds in a dry cave. Hair that never rotted.", ["indy luckyfinds"], shot="wide")
B("And some famous finds turned out to be wrong.", ["indy pointup"], shot="mid")
B("In Iraq, a Neanderthal grave was once called the flower burial, full of pollen from medicinal plants.", ["indy flowergrave"], "indy", "cave", "pl_dig", "wide")
B("Today, many experts think little burrowing rodents carried the pollen in much later.", ["indy gerbilpollen"], shot="wide")
B("So every real find is just the tip of the iceberg. The habit was almost certainly older than the evidence.", ["indy iceberg"], shot="wide")

# ------------------------------------------------------------ the oldest evidence
C("the oldest evidence")
B("With that in mind, here's what we actually have.", ["doc cluewall"], "doc", "lab", "pl_lab", "wide", ["[label] THE OLDEST PROOF"])
B("In a cave in southern Spain, people buried their dead with little woven grass bags.", ["indy grassbag"], "indy", "cave", "pl_cave_hands", "wide")
B("Inside some bags were the seed heads of opium poppies, about six thousand two hundred years old.", ["indy poppypod"], shot="wide", extra=["[cue] opium | label OPIUM POPPIES"])
B("In a rock shelter in Texas, archaeologists found little peyote buttons from a cactus, dated to about five thousand seven hundred years ago.", ["indy dig_nothing peyotebutton@peyote"], "indy", "field", "s_savanna_dusk", "wide", ["[cue] Texas | label PEYOTE"])
B("And peyote is still used in ceremonies today, by people who see it as sacred medicine, not a party drug.", ["sham peyoteceremony spiritcall@sacred"], "sham", "field", "s_savanna_dusk", "wide")
B("High in the mountains of western China, there is a cemetery about two and a half thousand years old.", ["indy mountaingrave"], "indy", "field", "s_tundra_night", "wide")
B("In the tombs, archaeologists found wooden bowls with burned stones inside.", ["indy brazierfind"], shot="wide")
B("The stones were coated in burned cannabis. And not the weak kind. A strong variety.", ["doc cannabischem"], "doc", "lab", "pl_lab", "wide", ["[cue] cannabis | label CANNABIS"])
B("So picture the funeral. Smoke rising in a closed tent. Mourners breathing it in.", ["sham smokefuneral"], "sham", "cave", "pl_cave_fire", "wide")
B("And the graves also held harps. Music, smoke and grief, all at once.", ["sham harpplay"], shot="wide")
B("Now go west, to the island of Menorca in Spain, about three thousand years ago.", ["indy torchcave"], "indy", "cave", "pl_cave_fire", "wide", ["[cue] Menorca | label MENORCA"])
B("Deep in a cave, people hid small sealed tubes carved from wood and antler.", ["indy tubefind"], shot="wide")
B("Inside, there were locks of human hair.", ["indy hairlock"], shot="mid")
B("When scientists tested that hair, they found chemicals from plants like henbane and mandrake.", ["doc hairtest"], "doc", "lab", "pl_lab", "wide")
B("Those plants can cause wild visions, delirium, and the feeling of flying out of your own body.", ["sham flyvision"], "sham", "cave", "pl_cave_fire", "wide")
B("They can also kill you. These were not toys. Only a specialist would have dared to use them.", ["sham skullwarn"], shot="wide")
B("In the Americas, people carved stones shaped like mushrooms, some of them about three thousand years old.", ["doc mushstone"], "doc", "library", "pl_museum", "wide")
B("And in Bolivia, a cave held a leather bag about a thousand years old, sewn from three fox snouts.", ["indy foxbag"], "indy", "forest", "pl_sulawesi", "wide", ["[cue] Bolivia | label BOLIVIA"])
B("Inside were traces of several mind-altering plants, including the ones used to make ayahuasca.", ["indy bagopen"], shot="wide", extra=["[cue] ayahuasca | label AYAHUASCA"])
B("Ayahuasca is a jungle brew that only works if you combine one vine with one leaf, prepared just right.", ["sham vineleaf"], "sham", "forest", "pl_sulawesi", "wide")
B("Either one alone does almost nothing.", ["sham vinealone"], shot="mid")
B("Out of tens of thousands of plants in the rainforest, someone found that exact pair.", ["sham plantmaze"], shot="wide")
B("Ask how, and many Amazon healers will tell you the plants themselves explained it.", ["sham plantwhisper"], shot="wide")

# ------------------------------------------------------------ religion
C("religion")
B("Here's something that surprises almost everyone.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid", ["[label] THE SACRED PLANTS"])
B("Nearly all of this oldest evidence isn't about partying. It's about funerals, ceremonies and gods.", ["grug threecards"], shot="wide")
B("The poppies were in graves. The cannabis was in tombs. The hair was hidden with the dead.", ["indy gravetrio"], "indy", "cave", "pl_dig", "wide")
B("Over and over, in places that never met, people used these plants to talk to spirits, ancestors and gods.", ["sham spiritcall"], "sham", "cave", "pl_lascaux", "wide")
B("Some researchers think these strange experiences may have helped shape the very first religions.", ["sham visionwall"], shot="wide")
B("Imagine a healer coming back from a vision and telling the tribe, with total certainty: there is another world.", ["sham tribetell"], "sham", "cave", "pl_cave_fire", "wide")
B("That's a big idea. And most historians would say it's only one possible piece of the puzzle.", ["doc shrug"], "doc", "lab", "pl_lab", "mid")

# ------------------------------------------------------------ reality check + subscribe
C("reality check + subscribe")
B("So, a quick reality check.", ["grug pointup"], "grug", "cave", "pl_cave_slab", "mid", ["[label] REALITY CHECK"])
B("A lot of what you see online about ancient drugs is exaggerated, or just made up.", ["dan phonefake"], "dan", "living", "s_bedroom_night", "wide")
B("And many of these plants are deadly poisons. Ancient specialists spent lifetimes learning them. And people still died.", ["sham skullwarn"], "sham", "cave", "pl_cave_fire", "wide")
B("By the way, if you're enjoying this, hit like and subscribe. It helps the channel more than you think.", ["grug pointup wincheer@subscribe"], "grug", "cave", "pl_cave_slab", "mid")

# ------------------------------------------------------------ alcohol
C("alcohol")
B("Now let's talk about the drug humans love most. Alcohol.", ["grug cheersbowl"], "grug", "cave", "pl_cave_slab", "wide", ["[label] ALCOHOL"])
B("In China, at a village called Jiahu, people mixed rice, honey and fruit and let it ferment about nine thousand years ago.", ["una wildgrain jiahubrew@mixed"], "una", "field", "pl_jiahu", "wide", ["[cue] Jiahu | label JIAHU, 9,000 YEARS"])
B("Archaeologists found the residue inside their clay jars.", ["doc jarresidue"], "doc", "lab", "pl_lab", "wide")
B("And remember the thirteen-thousand-year-old beer in that cave in Israel?", ["una mortarbubble"], "una", "cave", "pl_raqefet", "wide")
B("Those brewers weren't even farmers yet. They collected wild grain and still found a way to brew.", ["una wildgrain"], "una", "field", "pl_wheat", "wide")
B("That led to one of the funniest debates in archaeology. The beer before bread idea.", ["grug beervsbread"], "grug", "field", "pl_wheat", "wide", ["[cue] bread | label BEER BEFORE BREAD?"])
B("Maybe people didn't start farming grain to bake bread. Maybe they started farming it to make beer.", ["grug farmforbeer"], shot="wide")
B("Most experts think that's going too far. You can't live on beer.", ["grug shrug"], "grug", "field", "pl_wheat", "mid")
B("But beer and feasts did help bring people together, and that may have helped early farming spread.", ["grug feastgroup"], "grug", "cave", "pl_raqefet", "wide")

# ------------------------------------------------------------ ancient civilizations
C("ancient civilizations")
B("Once people started writing, the mind-altering plants showed up everywhere.", ["ea readtablet"], "ea", "library", "pl_mesopotamia", "wide", ["[label] WRITTEN DOWN"])
B("In Mesopotamia, beer was so important that workers were paid in it, and there was a goddess of beer, Ninkasi.", ["ea beerpay"], shot="wide", extra=["[cue] Ninkasi | label NINKASI"])
B("You may have read that the Sumerians called the poppy the joy plant. That translation is very shaky.", ["ea poppyquestion"], shot="wide")
B("In Egypt, artists painted one flower again and again. The blue water lily.", ["ra bluelotus"], "ra", "library", "pl_egypt_hall", "wide", ["[cue] lily | label BLUE LILY"])
B("It's on tomb walls, on jewellery, in the hands of kings and gods. Some think it was soaked in wine for a gentle, dreamy effect.", ["ra bluelotus lotuswine@soaked"], shot="wide")
B("And then there's ancient Greece. And the most famous secret in the ancient world.", ["nikos shhh"], "nikos", "field", "pl_rooftop", "wide", ["[label] THE GREEK SECRET"])
B("For almost two thousand years, thousands of people walked every autumn to a town called Eleusis.", ["nikos procession"], shot="wide", extra=["[cue] Eleusis | label ELEUSIS"])
B("After days of fasting, they entered a dark hall and drank a special drink called the kykeon.", ["kalli kykeondrink"], "kalli", "cave", "pl_cave_fire", "wide", ["[cue] kykeon | label KYKEON"])
B("What they saw inside was so secret that telling anyone could get you executed.", ["kalli secretcut"], shot="wide")
B("And the people who took part described the same thing. They lost their fear of death.", ["kalli lightburst"], shot="wide")
B("The famous thinkers Plato and Cicero are thought to have been initiated.", ["nikos bustpair"], "nikos", "library", "pl_museum", "wide")
B("So what was in the drink? Barley, water and mint, according to an old hymn.", ["kalli kykeonrecipe"], "kalli", "cave", "pl_cave_fire", "wide")
B("But barley can get infected with a dark fungus called ergot. And LSD was first made from chemicals found in ergot.", ["doc ergotgrain"], "doc", "lab", "pl_lab", "wide", ["[cue] ergot | label ERGOT"])
B("At a Greek-style shrine in Spain, archaeologists found ergot inside a cup, and stuck between a dead man's teeth.", ["indy ergotcup"], "indy", "library", "pl_museum", "wide")
B("Did that prove the kykeon was psychedelic? No. Historians still argue about it. But it's a very interesting clue.", ["indy shrug"], shot="mid")

# ------------------------------------------------------------ the wild theory
C("the wild theory")
B("And now, the theory I promised you. The one that makes scientists roll their eyes.", ["grug whisper"], "grug", "cave", "pl_cave_slab", "mid", ["[label] THE WILD THEORY"])
B("It's called the stoned ape theory. It was made famous by a writer named Terence McKenna in 1992.", ["doc readbook"], "doc", "lab", "pl_lab", "wide", ["[cue] stoned | label THE STONED APE"])
B("Picture Africa, around two million years ago. Our early ancestors are following herds of grazing animals.", ["bo followherd"], "bo", "field", "s_savanna_dusk", "wide")
B("Where there are herds, there's dung. And in that dung, certain mushrooms grow.", ["bo dungmush"], shot="wide")
B("Magic mushrooms.", ["bo mushroomhold"], shot="mid")
B("McKenna said our ancestors ate them, again and again, for thousands of generations.", ["bo mushroomeat"], shot="wide")
B("Small doses, he claimed, made them sharper hunters. Bigger doses brought visions, bonding, and maybe even the first words.", ["bo mushroomvision"], shot="wide")
B("And that, he said, is why the human brain suddenly grew so big.", ["doc brainswell"], "doc", "lab", "pl_lab", "wide")
B("So in his story, we became human because a hungry ape ate a mushroom out of a pile of dung.", ["bo shrug dungsurprise@hungry"], "bo", "field", "s_savanna_dusk", "wide")
B("Now, most scientists say this doesn't work.", ["doc wavesno"], "doc", "lab", "pl_lab", "mid")
B("You can't pass a drug trip to your children through your genes. And there's no fossil evidence for any of it.", ["doc dnano"], shot="wide")
B("But a few parts are oddly hard to throw away.", ["doc pointup"], shot="mid")
B("Experiments in mice found that the main chemical in these mushrooms helps brain cells grow new connections.", ["doc neurongrow"], shot="wide")
B("And a few respected mushroom experts say the idea, at least in a softer form, deserves a closer look.", ["doc mushroomexpert"], shot="wide")
B("Is the stoned ape theory true? Probably not. But that's exactly why it refuses to die.", ["bo shrug mushroomhold@refuses"], "bo", "field", "s_savanna_dusk", "wide")

# ------------------------------------------------------------ the answer
C("the answer")
B("So, when did humans first get high?", ["grug thinkspiral"], "grug", "cave", "pl_cave_slab", "mid", ["[label] THE ANSWER", "[pop question above]"])
B("The honest answer is, before we have any way to prove it.", ["indy dig_nothing"], "indy", "cave", "pl_dig", "wide")
B("Every few years, a new find pushes the date further back.", ["indy timelinepush"], "indy", "lab", "pl_lab", "wide")
B("What we do know is that almost every culture on Earth found the plants, mushrooms or drinks that grew around them.", ["indy worldmap"], shot="wide")
B("And most of them didn't treat it as a party. They treated it as something sacred, and something dangerous.", ["sham spiritcall"], "sham", "cave", "pl_lascaux", "wide")
B("They used it to mourn the dead, to heal, to celebrate, and to try to understand the universe.", ["sham mourn4"], "sham", "cave", "pl_cave_fire", "wide")
B("Today, scientists are carefully testing some of these old substances as medicine, in hospitals, with doctors watching every step.", ["doc clinictrial"], "doc", "lab", "pl_lab", "wide")
B("Which means in a strange way, modern science is circling back to what some ancient healers already believed.", ["doc circleback"], shot="wide")
B("And somewhere in that cave in Israel, thirteen thousand years ago, someone lifted a stone bowl of the first beer, took a careful sip,", ["una mortarbubble firstsip@lifted"], "una", "cave", "pl_raqefet", "wide")
B("and thought the same thing billions of people have thought ever since.", ["una ohthat"], shot="mid")
B("Oh. That's something.", ["una ohthat2"], shot="mid")
B("Tell me in the comments: what surprised you most? And if you liked this, subscribe for more strange history.", ["grug readcomments wincheer@subscribe"], "grug", "cave", "pl_cave_slab", "mid")
beats.append("[music off]\n[plate pl_cave_slab]\n[end] WHEN DID HUMANS FIRST GET HIGH? | What surprised you most? Tell me in the comments.")

script = HEAD + "\n".join(beats) + "\n"
os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "high.txt"), "w", encoding="utf-8").write(script)
used = sorted(set(re.findall(r"\[plate (\w+)\]", script)))
open(os.path.join(OUT, "plates", "high_copy.txt"), "w").write("\n".join("%s %s" % (PLATE_SOURCES[u], u) for u in used) + "\n")
lines = re.findall(r"^NARRATOR[^:]*:\s*(.*)$", script, re.M)
words = sum(len(x.split()) for x in lines)
print("beats", len(lines), "words", words, "chars", sum(len(x) for x in lines), "minutes ~%.1f" % (words / 158.0))
print("plates", used, "unknown", [u for u in used if u not in PLATE_SOURCES])
