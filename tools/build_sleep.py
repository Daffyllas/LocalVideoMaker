# -*- coding: utf-8 -*-
"""Builds scripts/sleep.txt and plates/sleep.txt - "How Did Ancient Humans Sleep?"
(Hypothesis.Animated, storyteller voice, one sentence per beat).

    python tools/build_sleep.py <out_root>
"""
import os
import re
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

HEAD = """TITLE: How Did Ancient Humans Sleep?
PLATES: sleep
COVER: HOW DID CAVEMEN | SLEEP AT NIGHT? | (it's not what you think)
FORMAT: 16x9
STYLE: inkline
CAMERA: off
COLOUR: vivid
CAPTIONS: off
MUSIC: thinking
SOUNDS: on
VOICE: narrator | eleven:Eric
PACE: 0.95
CAST: grug | stick | short | black | pale | loincloth
CAST: una | skirt | long | black | pale | gatherer
CAST: bo | stick | curly | brown | pale | hides | beard
CAST: kid | child | short | black | pale | loincloth
CAST: gramps | stick | short | grey | pale | hides | beard
CAST: nea | stick | short | black | pale | furs | huge | beard | height:0.9
CAST: ra | stick | short | black | bronze | egyptian
CAST: ea | stick | short | black | olive | sumerian | beard
CAST: doc | stick | short | brown | pale | labcoat | glasses
CAST: ada | skirt | bun | grey | pale | labcoat
CAST: indy | stick | short | brown | tan | explorer
# "How Did Ancient Humans Sleep?" - storyteller cut, same voice and mood as
# pleasure_story.txt: calm, second person, short sentences, no contractions,
# a yes/no question in the hook answered at the end, "why does that matter?",
# one reality check, a mid-video subscribe. ONE SENTENCE PER BEAT.
# Facts (checked): Border Cave grass bedding ~200,000 yrs, ash layer under the
# grass against crawling insects, camphor-bush leaves, old bedding burned
# (Wadley et al., Science 2020); Sibudu bedding ~77,000 yrs, sedges + leaves of
# Cryptocarya woodii (insecticidal), burned to clean (Wadley et al. 2011);
# Hadza: 33 adults, 20 days, all asleep together for only 18 minutes (Samson et
# al. 2017, sentinel hypothesis; older = early risers, younger = late);
# Hadza/San/Tsimane: ~6.4 h a night, asleep ~3.3 h after sunset, wake before
# dawn, sleep timed by falling temperature, San and Tsimane have no word for
# insomnia (Yetish et al., Current Biology 2015); humans sleep least of the
# primates but with the largest share of REM (Samson & Nunn 2015), owl monkeys
# ~17 h; chimpanzees build a new tree nest every night; mammoth-bone huts at
# Mezhyrich, Ukraine ~15,000 yrs; hibernation idea for Sima de los Huesos
# (Bartsiokas & Arsuaga 2020) - disputed; stone headrests in early
# Mesopotamia; Tutankhamun buried with several headrests.
# Added: all great apes build nests; Lucy (A. afarensis) curved finger bones,
# fall-from-a-tree death proposed (Kappelman et al., Nature 2016) - disputed;
# Wonderwerk Cave burnt bone and plant ash ~1 million yrs (Berna et al. 2012);
# hunter-gatherer infants co-sleep with mothers; 'first and second sleep' in
# old European writings (Ekirch 2001), not found in the Hadza/San/Tsimane
# (Yetish 2015); Herodotus Histories 2.95: marsh fishermen sleep under their
# nets, mosquitoes bite through clothes but not the net, upriver people sleep
# in towers; Egyptian dream book (Papyrus Chester Beatty III, ~1275 BC):
# eating crocodile flesh = good, becoming an official.
"""

PLATES_HEAD = """# Plates for scripts\\sleep.txt - How Did Ancient Humans Sleep? (Hypothesis.Animated, INK look).
# Painted with --look:ink. Places only - the characters are drawn by Video Maker on top.
# Say only what IS there (the painter ignores 'no'). No text, no numbers, no people, no animals.
# The pl_* places used too are copied from plates\\pleasure by PAINT_SLEEP_PICTURES.bat.
"""

PLATES = [
    ("s_savanna_night", "wide shot of an open African savanna at night, a big pale full moon, a few flat-topped acacia trees, tall dry grass, a wide patch of bare flat ground in the front, deep blue shadows"),
    ("s_savanna_dusk", "wide shot of an open African savanna at dusk, an orange and purple sky, a few distant flat-topped acacia trees on the horizon, short dry grass, a wide patch of bare flat ground in the front"),
    ("s_forest_dusk", "wide shot of the edge of a tropical forest at dusk, tall dark trees behind, a small clearing of flat ground with leaf litter in the front, warm low light between the trunks"),
    ("s_border_cave", "the inside of a big rock shelter high on a cliff in the hills of southern Africa, a curved rock overhang, a back wall of warm stone, a wide flat sandy floor, a ring of hearth stones with grey ash, soft evening light from the open front"),
    ("s_sibudu", "a wide rock shelter in a green river valley in southern Africa, a sandstone overhang, a flat dusty floor, ferns and bushes at the edge, a river glinting below, late afternoon light"),
    ("s_hadza_camp", "a small bush camp at night in dry African woodland, three low dome-shaped grass huts at the back, a stone fire ring with glowing embers in the middle, flat sandy ground in the front, stars overhead"),
    ("s_tundra_night", "an Ice Age frozen plain at night, deep snow, a dark blue sky full of stars, low snowy hills on the horizon, a wide flat stretch of packed snow in the front, cold blue light"),
    ("s_tundra_day", "an Ice Age frozen plain on a grey winter day, deep snow, low snowy hills, a few bare stunted trees, a wide flat stretch of packed snow in the front"),
    ("s_nile_marsh", "wide shot of a marshy river bank in ancient Egypt on a sunny day, tall papyrus reeds, calm blue water, palm trees on the far bank, a wide flat strip of dry mud ground in the front"),
    ("s_nile_night", "wide shot of a marshy river bank in ancient Egypt at night, tall dark papyrus reeds, still water with moonlight, a deep blue starry sky, a wide flat strip of dry mud ground in the front"),
    ("s_bedroom_night", "a modern bedroom at night seen from the side, a plain wall, a window with dark blue night sky and distant city lights, a small bedside lamp switched off, a wide empty wooden floor in the front"),
]
PLATE_COPY = ["pl_cave_fire", "pl_cave_snow", "pl_campfire", "pl_museum", "pl_lab", "pl_dig", "pl_mesopotamia",
              "pl_tomb", "pl_cave_slab", "pl_cave_sunset"]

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
B("Imagine it is fifty thousand years ago, and the sun has just gone down.", ["grug nightfall"], "grug", "field", "s_savanna_dusk", "far")
B("There are no walls. No door. No lock.", ["grug nowalls"], shot="wide")
B("Out there in the dark, lions, hyenas and leopards are just waking up.", ["grug bigcats"], "grug", "field night", "s_savanna_night", "wide")
B("And you have to close your eyes.", ["grug yawnsleep"], shot="mid")
B("Every night, for hundreds of thousands of years, our ancestors had to do something very dangerous.", ["grug curlshiver"], shot="wide")
B("They had to fall asleep.", ["grug curlshiver sleep@asleep"], shot="mid")
B("So how did they survive it?", ["grug shrug"], "grug", "cave night", "pl_cave_fire", "mid", ["[pop question above]"])
B("We picture them curled up on the bare ground, shivering until morning.", ["grug curlshiver"], shot="wide")
B("That picture is wrong.", ["grug shrug"], shot="close", extra=["[pop cross above]"])
B("They built beds. They used bug spray. They took turns keeping watch.", ["grug grassbed leafbed@bug watchfire@watch"], "grug", "cave", "s_border_cave", "wide")
B("And the way they slept may explain why you cannot sleep tonight.", ["grug phonebed"], "grug", "living night", "s_bedroom_night", "wide")
beats.append("[title] HOW DID ANCIENT HUMANS | SLEEP AT NIGHT?")
B("So what really happened, every night, after dark?", ["grug shrug"], "grug", "cave night", "pl_cave_fire", "mid", ["[pop question above]"])
B("But first, give me a quick yes or no in the comments.", ["grug pointup readcomments@comments"], "grug", "cave night", "pl_cave_slab", "mid")
B("Do you sleep better than a caveman?", ["grug shrug sleep@caveman"], shot="wide", extra=["[pop question above]"])
B("Hold on to that answer. I am coming back to it at the very end.", ["grug pointup proud@end"], shot="mid")

# ------------------------------------------------------------ the trees
C("in the trees")
B("Let us start at the very beginning, before the ground. In the trees.", ["grug gaze treedoze@trees"], "grug", "forest", "s_forest_dusk", "far", ["[label] IN THE TREES"])
B("Every evening, a chimpanzee climbs into a tree and builds a fresh bed.", ["grug chimpnest"], shot="wide")
B("It bends the branches into a springy platform, and lines it with leaves.", ["grug chimpnest"], shot="mid")
B("It takes only a few minutes, and it does it every single night.", ["grug chimpnest monkeysleep@night"], shot="wide", extra=["[pop clock left]"])
B("In fact, chimpanzees, bonobos, gorillas and orangutans all build beds like this.", ["grug pointup grassbed@beds"], shot="far")
B("Our earliest ancestors were small, and at night the ground belonged to big cats.", ["grug bigcats"], "grug", "field night", "s_savanna_night", "wide")
B("So many scientists think they slept the same way, up in the branches, out of reach.", ["grug treedoze"], shot="wide")
B("The bones of a famous early ancestor called Lucy have long, curved fingers.", ["indy lucybones"], "indy", "cave", "pl_dig", "wide")
B("Fingers made for gripping branches.", ["indy lucybones"], shot="mid")
B("Why does that matter?", ["grug treedoze"], "grug", "forest", "s_forest_dusk", "mid", ["[pop question above]"])
B("Because a branch is a terrible place for deep sleep.", ["grug treedoze"], shot="wide")
B("Roll over too far, and you fall.", ["grug treeroll"], shot="wide")
B("Some scientists think that is exactly how Lucy died, more than three million years ago.", ["grug treedoze treeroll@died"], "grug", "forest", "s_forest_dusk", "wide", ["[cue] three | label ~3.2 MILLION YEARS AGO"])
B("Not everyone agrees. But a night in the branches was never safe.", ["indy lucybones shrug@agrees"], "indy", "cave", "pl_dig", "wide")
B("So the sleep stayed light and short. Always half awake.", ["grug treedoze"], "grug", "forest", "s_forest_dusk", "mid")

# ------------------------------------------------------------ fire
C("fire")
B("Then something changed everything. Fire.", ["grug firesleep"], "grug", "field night", "s_savanna_night", "wide", ["[label] FIRE"])
B("Burnt bones and plant ash in a South African cave suggest our ancestors were using fire about a million years ago.", ["indy dig_ash"], "indy", "cave", "s_border_cave", "wide", ["[cue] million | label ~1,000,000 YEARS AGO"])
B("Once our ancestors could keep a fire burning all night, the ground became a different place.", ["grug watchfire"], "grug", "field night", "s_savanna_night", "wide")
B("Fire kept them warm.", ["grug curlshiver firesleep@warm"], shot="mid")
B("It drove the biting insects away with its smoke.", ["grug firesleep"], shot="wide")
B("And most animals will not walk into the light of the flames.", ["grug watchfire"], shot="far")
B("But a fire does not burn all night on its own.", ["grug stokefire"], shot="wide")
B("Somebody had to wake up, again and again, and feed it.", ["grug sleep stokefire@wake"], shot="mid")
B("Keep that in mind. It comes back later.", ["grug stokefire pointup@mind"], shot="wide")
B("Some researchers think this is when humans came down from the trees for good.", ["grug climbdown"], shot="wide")
B("And on the ground, you can stretch out. You can sleep deeper. You can dream.", ["grug firesleep dreamsleep@dream"], shot="mid")
B("Here is the part that gets me.", ["grug dreamsleep"], shot="wide")
beats.append("[chart bars] Hours asleep a day | Owl monkey 17 | Human 7")
B("Some monkeys sleep up to seventeen hours a day. Humans sleep less than almost any other primate.", ["grug monkeysleep"], "grug", "forest", "s_forest_dusk", "wide", ["[cue] seventeen | label UP TO 17 HOURS A DAY"])
B("But we spend more of our sleep dreaming than any of them.", ["grug dreamsleep"], "grug", "field night", "s_savanna_night", "mid", ["[world] off"])
B("Shorter nights. Deeper dreams. A brain built for sleeping on the ground.", ["grug wakeearly dreamsleep@Deeper bedsleep@brain"], shot="wide")

# ------------------------------------------------------------ beds
C("the oldest beds")
B("So did they just lie in the dirt? No. They made beds.", ["grug curlshiver grassbed@beds"], "grug", "cave", "s_border_cave", "wide", ["[label] THE OLDEST BEDS"])
B("In Border Cave, in South Africa, archaeologists found the oldest beds ever discovered.", ["indy dig_bed"], "indy", "cave", "s_border_cave", "wide")
B("They are about two hundred thousand years old.", ["indy dig_bed proud@years"], shot="mid", extra=["[cue] two | label ~200,000 YEARS OLD"])
B("They were bundles of grass, laid out near the back of the cave, close to the fire.", ["grug grassbed"], "grug", "cave", "s_border_cave", "wide")
B("And underneath the grass, there was a layer of ash.", ["grug ashlayer"], shot="mid")
B("Why ash? Because crawling insects struggle to move through fine powder.", ["grug ashlayer"], shot="close")
B("It was a barrier. Ancient pest control.", ["grug ashlayer bedsleep@pest"], shot="wide")
B("In another South African cave called Sibudu, there are beds about seventy-seven thousand years old.", ["una leafbed"], "una", "riverbank", "s_sibudu", "far", ["[cue] seventy | label ~77,000 YEARS OLD"])
B("They were made of soft reeds, and the leaves of a wild laurel tree.", ["una grassbed leafbed@leaves"], shot="wide")
B("Those leaves contain natural chemicals that kill mosquitoes.", ["una leafbed"], shot="mid")
B("They were sleeping on insect repellent.", ["una bedsleep"], shot="wide")
B("And when a bed got old and dirty, they did not wash it.", ["una dirtybed"], shot="mid")
B("They set it on fire, cleared the floor, and laid down a new one.", ["una burnbed grassbed@new"], shot="wide")
B("A fresh mattress, again and again, for thousands of years.", ["una bedsleep"], shot="mid")

# ------------------------------------------------------------ the watch
C("the night watch")
B("But a soft bed does not stop a hungry lion.", ["bo lionprowl"], "bo", "campsite night", "s_hadza_camp", "wide")
B("So how did a whole group stay safe?", ["bo bedsleep", "una bedsleep"], "bo, una", shot="far", extra=["[pop question above]"])
B("Scientists studied the Hadza, hunter-gatherers in Tanzania who still sleep in small camps.", ["doc campboard"], "doc", "lab", "pl_lab", "wide", ["[label] THE NIGHT WATCH"])
B("They tracked thirty-three adults for twenty nights.", ["bo trackersleep", "una trackersleep"], "bo, una", "campsite night", "s_hadza_camp", shot="wide", extra=["[cue] thirty | label 33 PEOPLE - 20 NIGHTS"])
B("And in all that time, everyone was asleep at the same moment for just eighteen minutes.", ["gramps bedsleep", "bo bedsleep", "una bedsleep", "kid bedsleep"], "gramps, bo, una, kid", "campsite night", "s_hadza_camp", "far", ["[cue] eighteen | label 18 MINUTES"])
B("Eighteen minutes, in twenty nights.", ["gramps bedsleep", "bo trackersleep", "una trackersleep", "kid bedsleep"], shot="wide", extra=["[pop clock above]"])
B("The rest of the time, somebody was always awake, or only lightly asleep.", ["gramps bedsleep", "bo watchfire", "una bedsleep", "kid bedsleep"], shot="wide")
B("And nobody planned it.", ["gramps bedsleep", "bo shrug", "una bedsleep", "kid bedsleep"], shot="mid")
B("The older people went to bed early, and woke up before dawn.", ["gramps wakeearly"], "gramps", shot="wide")
B("The younger ones stayed up late by the fire.", ["bo latefire", "una latefire"], "bo, una", shot="wide")
B("And the fire was never left alone.", ["bo stokefire", "una latefire"], shot="mid")
B("Without a single rule, the group had a night watch.", ["gramps wakeearly", "bo latefire", "una bedsleep", "kid bedsleep"], "gramps, bo, una, kid", shot="far")
B("Which means that grandpa who is up at five in the morning might be an ancient survival system.", ["gramps wakeearly proud@survival"], "gramps", shot="mid")
B("And the children? They never slept alone either.", ["bo furpile"], "bo", shot="wide")
B("In almost every hunter-gatherer group, babies sleep right next to their mothers, all night long.", ["una cosleep"], "una", shot="mid", extra=["[pop heart above]"])
B("A baby alone on the ground is a baby in danger.", ["kid aloneeyes"], "kid", shot="wide")
B("So the whole family slept as one warm bundle, close to the fire.", ["bo furpile"], "bo", shot="wide")

# ------------------------------------------------------------ reality check
C("reality check + subscribe")
B("Now, a quick reality check.", ["doc pointup"], "doc", "library", "pl_museum", "wide")
B("Nobody can put a sleep tracker on someone who lived two hundred thousand years ago.", ["doc blankscroll"], shot="wide")
B("What we have are beds, ashes, hearths and living hunter-gatherers.", ["doc sleepfinds"], shot="wide")
B("So we read them carefully, and we do not pretend to know more than they show.", ["doc readtablet shrug@pretend"], shot="mid")
B("But they all point the same way. Ancient sleep was shared, short and watchful.", ["grug pointup furpile@shared wakeearly@short watchfire@watchful"], "grug", "campsite night", "s_hadza_camp", "wide")
B("If you are enjoying this, hit like and subscribe.", ["grug pointup wincheer@subscribe"], "grug", "cave night", "pl_cave_slab", "mid")
B("It really helps a small channel like this one keep going.", ["grug shywave proud@going"], shot="close")

# ------------------------------------------------------------ how long
C("how long")
B("So how long did they actually sleep?", ["grug shrug"], "grug", "cave night", "pl_cave_fire", "mid", ["[label] HOW LONG?"])
B("Scientists put sleep trackers on people in three societies without electricity, in Tanzania, Namibia and Bolivia.", ["grug trackersleep"], "grug", "campsite night", "s_hadza_camp", "wide")
B("They slept about six and a half hours a night. Less than most of us think we need.", ["grug trackersleep shrug@Less"], shot="mid", extra=["[cue] six | label ~6.5 HOURS"])
B("They did not go to bed when the sun went down.", ["grug latefire"], shot="wide")
B("They stayed up for about three more hours.", ["grug latefire"], shot="mid", extra=["[pop clock above]"])
B("They fell asleep as the night grew cold.", ["grug coldsleep"], shot="wide")
B("And they woke up in the coldest hour, just before dawn.", ["grug coldsleep wakeearly@woke"], shot="wide")
B("Their clock was not the sun. It was the temperature.", ["grug coldsleep"], shot="mid")
B("And their only light at night was fire.", ["grug firesleep"], shot="wide")
B("Firelight is dim, warm and orange.", ["grug firesleep"], shot="mid")
B("But your brain reads bright blue light as daytime.", ["grug phonebed"], "grug", "living night", "s_bedroom_night", "wide")
B("And what glows blue in your bedroom at midnight?", ["grug phonebed"], shot="mid", extra=["[pop question above]"])
B("And here is the strangest part. Two of those groups did not even have a word for insomnia.", ["doc talk", "ada blankscroll"], "doc, ada", "lab", "pl_lab", "wide")
B("When the researchers explained it, people did not really understand what they meant.", ["doc talk", "ada shrug"], shot="mid", extra=["[pop question above]"])

# ------------------------------------------------------------ two sleeps
C("two sleeps")
B("Maybe you have heard that people once slept in two shifts.", ["grug shrug"], "grug", "cave night", "pl_cave_fire", "mid", ["[label] TWO SLEEPS?"])
B("A first sleep, then an hour or so awake in the middle of the night, then a second sleep.", ["grug bedsleep midwake@awake bedsleep@second"], shot="wide")
B("A historian found it in hundreds of old European writings.", ["doc papyrus"], "doc", "library", "pl_museum", "wide")
B("People woke up, lit a candle, prayed, talked, and even visited the neighbours.", ["grug midwake"], "grug", "cave night", "pl_cave_fire", "wide")
B("But here is the twist.", ["grug pointup"], shot="mid")
B("When scientists tracked the hunter-gatherers, they did not find two sleeps.", ["grug trackersleep"], "grug", "campsite night", "s_hadza_camp", "wide", ["[pop cross above]"])
B("They slept in one long stretch.", ["grug bedsleep"], shot="mid")
B("So the two sleeps may have been a habit of long, dark European winters, not something built into all of us.", ["grug bedsleep shrug@habit"], shot="wide")

# ------------------------------------------------------------ ice age
C("ice age")
B("Now take all of that, and drop it into the Ice Age.", ["grug coldhungry"], "grug", "snow night", "s_tundra_night", "far", ["[label] THE ICE AGE"])
B("In the far north, winter nights were long, and the cold could kill you in your sleep.", ["grug curlshiver"], shot="wide")
B("So people slept together. Piled up, skin to skin, under thick furs.", ["grug furpile"], "grug", "snow night", "s_tundra_night", "wide")
B("One body loses heat. A pile of bodies keeps it.", ["grug curlshiver furpile@pile"], shot="mid")
B("In what is now Ukraine, people built huts out of mammoth bones, about fifteen thousand years ago.", ["bo buildhut"], "bo", "snow", "s_tundra_day", "wide", ["[cue] fifteen | label ~15,000 YEARS AGO", "[world] off"])
B("Jaw bones were stacked like bricks, with tusks bent over the top like a roof.", ["bo buildhut buildtusks@tusks"], shot="wide")
B("And animal skins were stretched over all of it.", ["bo buildskins"], shot="mid")
B("Inside, a fire. And a family, asleep in the safest house on the frozen plains.", ["bo hutsleep"], "bo", "snow night", "s_tundra_night", "wide")
B("Some scientists even suggested that early humans in Spain slept through the worst winters, almost like bears.", ["nea hibernate"], "nea", "snow", "pl_cave_snow", "wide", ["[world] off"])
B("Most experts do not buy it. But it shows how brutal those winters were.", ["nea hibernate coldhungry@brutal"], shot="mid", extra=["[pop question above]"])

# ------------------------------------------------------------ pillows
C("pillows")
B("And what about pillows?", ["ea shrug"], "ea", "tavern", "pl_mesopotamia", "wide", ["[label] PILLOWS"])
B("In some of the first towns of Mesopotamia, people rested their heads on carved stone.", ["ea liftstone stonepillow@rested"], shot="wide")
B("Hard, yes. But a raised head kept bugs out of your ears, nose and hair.", ["ea stonepillow"], shot="mid")
B("In Egypt, the rich slept on wooden headrests.", ["ra headrest"], "ra", "throneroom night", "pl_tomb", "wide")
B("The boy king Tutankhamun was buried with several of them.", ["ra kingtomb"], shot="wide")
B("Comfort was not the point. Safety was.", ["ra headrest"], shot="mid")
B("In the marshes of Egypt, the Greek traveller Herodotus saw fishermen use a clever trick.", ["ra gaze castnet@trick"], "ra", "riverbank", "s_nile_marsh", "wide")
B("By day, they caught fish with their nets.", ["ra castnet"], shot="mid")
B("At night, they draped the same net over their bed, and slept underneath it.", ["ra netsleep"], "ra", "riverbank night", "s_nile_night", "wide")
B("He wrote that mosquitoes bite straight through clothes, but do not even try to get through a net.", ["ra bitten netsleep@net"], shot="mid")
B("Other Egyptians slept up in towers, high above the mosquitoes.", ["ra towersleep"], shot="far")
B("And when they slept, the Egyptians took their dreams very seriously.", ["ra dreamsleep"], "ra", "throneroom night", "pl_tomb", "wide")
B("One papyrus, more than three thousand years old, is a whole dream dictionary.", ["ra dreambook"], shot="wide", extra=["[cue] three | label ~3,200 YEARS OLD"])
B("Every dream was marked good, or bad.", ["ra dreambook"], shot="mid")
B("Dream that you are eating crocodile meat? Good. You will become an important official.", ["ra crocdream proud@official"], shot="wide")
B("They did not just sleep. They tried to read their sleep.", ["ra dreamsleep"], shot="mid")

# ------------------------------------------------------------ the answer
C("the answer")
B("So now, go back to the beginning.", ["grug talk"], "grug", "cave night", "pl_cave_fire", "mid")
B("We pictured ancient people curled up in the dirt, terrified all night.", ["grug curlshiver"], shot="wide")
B("But look at what they did.", ["grug pointup"], shot="mid")
B("Trees. Fire. Grass beds. Bug spray. A night watch. Bone houses.", ["grug treedoze firesleep@fire grassbed@grass leafbed@bug watchfire@watch buildhut@bone"], shot="wide")
B("And notice something. Almost every one of those tricks was shared.", ["grug furpile"], "grug", "cave night", "pl_cave_fire", "wide")
B("They never slept alone.", ["grug furpile"], shot="mid")
B("We do it the other way round.", ["grug shrug"], "grug", "living night", "s_bedroom_night", "wide")
B("A locked door. A dark room. A glowing phone. And one person, wide awake at two in the morning.", ["grug lockedbed"], shot="mid")
B("Maybe that is why your brain still jumps at every little noise in the night.", ["grug noisewake"], shot="wide")
B("It is still on watch.", ["grug noisewake"], shot="close", extra=["[pop eye above]"])
B("So now, answer me again.", ["grug pointup"], "grug", "cave night", "pl_cave_slab", "mid")
B("Yes or no. Do you sleep better than a caveman?", ["grug shrug sleep@caveman"], shot="wide", extra=["[pop question above]"])
B("Tell me in the comments. I read every one.", ["grug readcomments"], shot="mid")
B("And if this made you think about your own nights, like the video and subscribe.", ["grug pointup wincheer@subscribe"], shot="wide")
B("Tonight, when you lie down in the dark, remember this.", ["grug firesleep"], "grug", "campsite night", "s_hadza_camp", "wide")
B("You are doing what humans have done for hundreds of thousands of years.", ["bo furpile"], "bo", shot="wide")
B("Trusting that somewhere, someone is still awake.", ["gramps watchfire"], "gramps", shot="far")
beats.append("[music off]\n[plate pl_cave_slab]\n[end] DO YOU SLEEP BETTER THAN A CAVEMAN? | Yes or no - tell me in the comments.")

script = HEAD + "\n".join(beats) + "\n"
plates = PLATES_HEAD + "\n".join("%-18s | %s" % (n, d) for n, d in PLATES) + "\n"
for n, d in PLATES:
    assert not re.search(r"\d", d), n
os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "sleep.txt"), "w", encoding="utf-8").write(script)
open(os.path.join(OUT, "plates", "sleep.txt"), "w", encoding="utf-8").write(plates)
lines = re.findall(r"^NARRATOR[^:]*:\s*(.*)$", script, re.M)
words = sum(len(x.split()) for x in lines)
used = set(re.findall(r"\[plate (\w+)\]", script))
print("beats", len(lines), "words", words, "chars", sum(len(x) for x in lines), "minutes ~%.1f" % (words / 135.0))
print("new plates", len(PLATES), "copied", sorted(used & set(PLATE_COPY)), "unknown", sorted(used - set(PLATE_COPY) - {n for n, _ in PLATES}))
open(os.path.join(OUT, "plates", "sleep_copy.txt"), "w").write("\n".join(sorted(used & set(PLATE_COPY))) + "\n")
