# -*- coding: utf-8 -*-
"""Builds scripts/dyatlov.txt and plates/dyatlov.txt from ONE table, so every
sentence has its own ink picture and the two files never drift apart.

Horror channel (Crimson Nib): Harrison Gale, INK look, [hide] on every beat,
NO camera movement ([move] still), a new picture about every 4 seconds.
Run:  python tools/build_dyatlov.py
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

HEADER = """TITLE: The Dyatlov Pass Incident: Nine Hikers Who Ran Into the Snow
PLATES: dyatlov
COVER: THEY CUT THE TENT | FROM THE INSIDE | the Dyatlov Pass incident
FORMAT: 16x9
STYLE: inkline
COLOUR: vivid
CAPTIONS: off
MUSIC: horror drone
SOUNDS: on
VOICE: narrator | eleven:Harrison Gale
PACE: 0.98
# The Dyatlov Pass incident - horror channel (Crimson Nib), INK look, about 13 minutes.
# One picture per sentence, painted by AI Cartoon Lab into plates\\dyatlov\\ (plates\\dyatlov.txt).
# Only the AI ink pictures are on screen ([hide] on every beat). NO camera movement: [move] still everywhere,
# so the pictures change fast instead (one short sentence per beat, about 4 seconds each).
# RULES: nobody is ever shown dead or hurt - the dead are told through objects (a boot, a scarf, a torn tent,
# a camera in the snow) and through the searchers' faces; no gore; no text or numbers in any picture.
# The hikers are shown alive, as they were in their own photographs.
# SOURCES: Wikipedia "Dyatlov Pass incident" (names, ages, dates, distances, injuries, 1959 verdict 'compelling
# natural force', 2019 reopening, 2020 Kuryakov announcement, Lev Ivanov 1990 article, Yudin d. 2013);
# Gaume & Puzrin, Communications Earth & Environment, 28 Jan 2021 (slab avalanche, cut in the slope, katabatic
# wind, delay of hours, slope under 30 degrees) and EPFL / ETH press material; Mental Floss on the Frozen snow
# code and the 1970s General Motors crash tests; Donnie Eichar, "Dead Mountain" (2013) for the infrasound idea.
[scene room]
"""

# A plate name starting with '=' REUSES a picture painted earlier (never the one just before it).
# (sfx or '', plate, narration, picture prompt or None)
T = []
def C(title):
    T.append(('#', title, None, None))
def B(sfx, plate, text, prompt=None):
    T.append((sfx, plate, text, prompt))

# ---------------------------------------------------------------- characters & places
TAGS = """@igor     = a lean serious young Soviet man of twenty-three with short dark hair swept back, a strong jaw and a thick knitted 1950s ski sweater
@zina     = a cheerful young Soviet woman of twenty-two with dark hair in a short wavy bob, a wide smile and a knitted cap
@lyuda    = a young Soviet woman of twenty with light hair in two short braids under a fur-lined hat and a padded ski jacket
@semyon   = a stocky Soviet man of thirty-eight with a short military haircut, a broad tired face and a heavy wool coat
@yudin    = a thin young Soviet man of twenty-one with a long face, short hair and round spectacles, in a padded jacket
@group    = nine young Soviet hikers of the 1950s in thick wool sweaters, padded jackets and fur hats, with wooden skis and huge canvas rucksacks
@searchers = Soviet search volunteers of 1959 in long padded coats, fur hats and felt boots, with wooden skis and long metal probing poles
@tent     = a long low canvas ridge tent of the 1950s, sewn from several old tents, held up by ski poles and guy ropes
@slope    = a bare treeless snow slope high on a mountain in the Northern Ural mountains, wind-carved snow, a dark ridge above
@forest   = the edge of a dark Siberian pine and birch forest at the foot of a mountain, deep snow between the trunks
@cedar    = a huge old lone Siberian pine tree standing at the edge of the forest, its lower branches snapped off
@ravine   = a narrow steep-sided ravine in deep snow below the forest, a frozen stream at the bottom, stones under the snow"""

# ======================================================================== COLD OPEN
C("Cold open: the tent")
B('rumble', 'dy_slope_wide', "February the twenty-sixth, nineteen fifty-nine.",
  "extreme wide shot of {slope} under a heavy grey sky, wind lifting snow off the crest in long streamers, empty and lifeless, one deep red streak of light along the horizon")
B('', 'dy_searchers_climb', "A small search party climbs a bare mountain slope in the Northern Urals.",
  "wide shot from behind of five {searchers} climbing in a line up {slope}, bent into the wind, their skis on their shoulders, one man's scarf deep red")
B('', 'dy_tent_far', "Then one of them sees something dark in the snow.",
  "extreme wide shot of {slope} with a tiny dark shape half buried in the snow far above, a lone searcher in the foreground pointing at it, the shape deep red")
B('hit_soft', 'dy_tent_buried', "It is a tent. Half collapsed, half buried.",
  "wide shot of {tent} on {slope}, sagging and half collapsed under drifted snow, guy ropes slack, ski poles leaning, the whole camp silent, one guy rope deep red")
B('', 'dy_tent_empty_call', "They call out. Nobody answers.",
  "medium shot of two {searchers} standing beside the snow-covered {tent} with their hands cupped to their mouths, shouting into the wind, empty snow all around, one searcher's mitten deep red")
B('', 'dy_tent_inside', "Inside, everything is still there.",
  "medium shot inside a half-collapsed {tent}, sagging canvas lit by grey daylight through a long slit, rucksacks, folded blankets and tin mugs lying in rows, the tent empty, one tin mug deep red")
B('', 'dy_boots_row', "Their boots. Their coats. Their food.",
  "close-up of a row of nine pairs of heavy leather boots and felt boots standing neatly inside a tent, frost on the leather, padded coats folded above them, one boot lace deep red")
B('hit', 'dy_slash_canvas', "And the side of the tent has been cut open.",
  "extreme close-up of long ragged knife slashes running down the side of a frosted canvas tent, the edges of the canvas flapping in the wind, darkness beyond, the cut edges deep red")
B('hit', 'dy_slash_inside_out', "Not from the outside. From the inside.",
  "close-up from inside a dark tent looking out through a long ragged slash in the canvas at blinding white snow and wind beyond, a knife lying on a blanket below the cut, the knife handle deep red")
B('', 'dy_footprints_line', "Below the tent, footprints lead down the mountain.",
  "high-angle wide shot of a line of footprints leading away from a lone tent down a long bare snow slope into grey darkness, the tracks close together, one footprint deep red")
B('', 'dy_footprint_sock', "Some were made in socks. Some by bare feet.",
  "extreme close-up of a single footprint pressed into hard snow, the clear print of a bare foot beside the softer print of a woolen sock, frost crystals glittering, the sock print's edge deep red")
B('rumble', 'dy_nine_tracks', "Nine people walked out into a night of minus thirty, almost undressed.",
  "wide shot at night of nine faint silhouettes in sweaters and socks walking in a line down a snow slope into a howling blizzard, bare-headed and coatless, the tent tiny behind them, one figure's sweater deep red")
B('', 'dy_none_came_back', "None of them came back.",
  "extreme wide shot of {tent} alone on {slope} at dusk, the snow around it untouched, the line of footprints vanishing into the dark below, one deep red glow on the canvas")
B('', 'dy_question_mark', "What could make nine experienced hikers cut their way out of their own tent?",
  "extreme close-up of a gloved hand gripping a knife against the inside wall of a canvas tent, the blade just piercing the cloth, the hand's knuckles white, total darkness, the blade's edge deep red")
B('swell', 'dy_match_dark', "By the end of this story, you will have to decide.",
  "extreme close-up of a lone burning match held in a gloved hand in total darkness, snowflakes drifting through its light, the flame deep red")
B('', 'dy_hook_choice', "Was it nature? Or was it something else?",
  "wide shot of a lone figure standing at a fork in a snowy path at night, one path leading to a dark mountain, the other into a black forest, two faint lights in the sky, one of the lights deep red")
B('hit', 'dy_title', "This is the Dyatlov Pass incident.",
  "extreme wide shot of a lonely mountain pass in the Northern Urals at night, a dark rounded summit under a sky full of cold stars, a single tent shape far away on the slope, wind-blown snow, one deep red star")

# ======================================================================== THE GROUP
C("Chapter 1: The group")
B('', 'dy_sverdlovsk', "In January nineteen fifty-nine, the city of Sverdlovsk lies deep in snow.",
  "extreme wide shot of a 1950s Soviet industrial city in winter, smoking factory chimneys, wide snowy avenues, blocks of grey apartment buildings, a tram in the distance, one deep red tram light")
B('', 'dy_institute', "At the Ural Polytechnic Institute, a group of students is planning a trip.",
  "wide shot of a grand Soviet university building with tall columns in winter, students in long coats and fur hats crossing the snowy square in front of it, one student's scarf deep red")
B('', 'dy_map_table', "Not a holiday. A test.",
  "top-down close-up of a large hand-drawn route map spread on a wooden table, compasses, a pencil and a mug of tea holding the corners down, a finger tracing a route through mountains, the pencil line deep red")
B('', 'dy_otorten_far', "Their goal is a mountain called Otorten, far in the north.",
  "extreme wide shot of a remote snow-covered mountain summit rising above endless dark taiga forest, low clouds, total wilderness, one deep red sunbeam on the peak")
B('', 'dy_grade_three', "Weeks on skis. Hundreds of kilometres. The hardest grade of trek there was.",
  "wide shot of a long line of skiers with huge rucksacks crossing a vast frozen white plain toward distant mountains, their tracks stretching behind them, one rucksack deep red")
B('', 'dy_igor', "Their leader is Igor Dyatlov. He is twenty-three.",
  "medium close-up portrait of {igor} looking straight ahead, calm and determined, a coil of rope over his shoulder, snow falling softly behind him, his sweater's collar deep red")
B('', 'dy_igor_radio', "He is a radio engineering student. Careful. Clever. He builds his own equipment.",
  "medium shot of {igor} bent over a workbench soldering a homemade radio set by lamplight, wires and valves spread around him, the soldering iron's tip deep red")
B('', 'dy_zina', "Zina Kolmogorova, twenty-two. The heart of the group.",
  "medium shot of {zina} laughing beside a campfire in the snow, holding a tin mug in both hands, friends' shoulders in the foreground, her knitted cap deep red")
B('', 'dy_lyuda', "Lyuda Dubinina, twenty. The youngest. Stubborn, and never left behind.",
  "medium shot of {lyuda} on skis pushing hard up a snowy hill, her braids flying, her jaw set, other skiers ahead of her, her mittens deep red")
B('', 'dy_friends_row', "Yuri. Georgiy. Rustem. Nikolai. Alexander.",
  "wide shot of five young Soviet men in sweaters and fur hats standing shoulder to shoulder in the snow, grinning for the camera, skis planted beside them, one man's hat deep red")
B('', 'dy_semyon', "And one older man. Semyon Zolotaryov, thirty-eight. A war veteran. A mountain instructor.",
  "medium shot of {semyon} standing slightly apart from younger hikers, arms folded, looking out over the snow with a hard tired gaze, his old army belt buckle deep red")
B('', 'dy_semyon_stranger', "None of them had known him long.",
  "medium shot of a group of young hikers chatting in a cramped room, and {semyon} sitting alone in the corner by the window, half in shadow, smoking, the cigarette's tip deep red")
B('', 'dy_yudin', "And the tenth member. Yuri Yudin. Remember his name.",
  "medium close-up portrait of {yudin} adjusting his round spectacles, a shy half smile, a railway station in soft focus behind him, the rim of his glasses deep red")

# ======================================================================== THE JOURNEY
C("Chapter 2: The journey north")
B('', 'dy_train', "On January the twenty-third, the ten of them board a night train north.",
  "wide shot of a 1950s steam train standing at a snowy Soviet platform at night, steam rising, young people with skis climbing aboard, the lantern of the engine deep red")
B('', 'dy_train_singing', "They sing all night. They play the mandolin. Their photographs show them laughing.",
  "medium shot inside a crowded 1950s train carriage at night, young hikers squeezed together on wooden benches, one playing a mandolin, the others singing and laughing, the mandolin deep red")
B('', 'dy_truck', "From the town of Ivdel, a truck takes them further, to Vizhai.",
  "wide shot of an old Soviet open-back truck crawling along a snowy forest road, young hikers sitting on their rucksacks in the back, tall dark pines either side, one rucksack deep red")
B('', 'dy_vizhai', "A logging settlement. The last place with people in it.",
  "extreme wide shot of a tiny logging settlement of dark wooden huts half buried in snow, smoke rising from a few chimneys, endless forest all around, one window deep red")
B('', 'dy_last_people', "After this, there is only forest, ice and mountains.",
  "extreme wide shot of a lone line of skiers leaving a few wooden huts behind and heading into a vast snowy wilderness of forest and distant mountains, one skier's hat deep red")
B('hit_soft', 'dy_yudin_knee', "On January the twenty-eighth, Yuri Yudin is in pain. His knee. His back.",
  "medium shot of {yudin} sitting on a sled in the snow, wincing, rubbing his knee, a friend crouching beside him with a hand on his shoulder, the sled's rope deep red")
B('', 'dy_yudin_goodbye', "He cannot go on. He hugs each of his friends, and turns back.",
  "wide shot of {yudin} embracing a young woman with braids in the snowy forest, other hikers waiting with their skis, grey morning light, his scarf deep red")
B('', 'dy_yudin_alone', "He would be the only one to come home.",
  "extreme wide shot from behind of {yudin} skiing alone back along a forest trail, very small among the huge dark trees, his friends' tracks heading the other way, his rucksack deep red")
B('', 'dy_nine_ski', "Now there are nine.",
  "wide shot of nine skiers in a line moving through a snowy birch forest, their breath clouding in the cold, low sun between the trunks, the last skier's scarf deep red")
B('', 'dy_diary', "They keep a group diary. They take hundreds of photographs.",
  "close-up of a gloved hand writing in a small worn notebook by firelight, a folding camera beside it on a log, snowflakes landing on the pages, the camera strap deep red")
B('', 'dy_camp_fire_happy', "Their days are hard, but they are happy.",
  "wide shot of a small evening camp in a snowy forest clearing, hikers gathered around a crackling fire, laughing, pots of food steaming, one person's cup raised, the fire deep red")
B('', 'dy_storehouse', "On January the thirty-first, they build a store in the trees.",
  "medium shot of hikers stacking bags of food and spare equipment onto a small platform of logs built in the snow between trees, covering it with canvas, one canvas strap deep red")
B('', 'dy_store_close', "Spare food. Spare equipment. For the way back.",
  "close-up of tins, sacks of flour, a spare pair of skis and a mandolin case stacked under a frosted canvas sheet on a log platform in a snowy forest, the mandolin case deep red")

# ======================================================================== THE LAST NIGHT
C("Chapter 3: The last night")
B('', 'dy_storm_wind', "February the first. The wind is getting worse.",
  "wide shot of skiers struggling along the edge of a forest in a rising storm, snow blowing sideways, trees bending, the sky dark grey, one skier's scarf deep red")
B('', 'dy_whiteout', "Snow and cloud close in. They can barely see.",
  "wide shot of a whiteout on a mountainside, three ghostly figures on skis barely visible through blowing snow, everything else white and grey, one figure's glove deep red")
B('', 'dy_drift_west', "They drift west, off their route, onto a bare slope.",
  "high-angle wide shot of a tiny line of skiers moving across {slope}, a dotted path of their tracks curving away from a distant valley they should have entered, the tracks deep red")
B('rumble', 'dy_kholat', "The local Mansi people call this mountain Kholat Syakhl.",
  "extreme wide shot of a dark rounded mountain summit in the Northern Urals under a black sky, bare treeless snow on its flanks, a thin crescent moon, the moon deep red")
B('hit', 'dy_dead_mountain', "It means: Dead Mountain.",
  "extreme low-angle shot of the dark summit of a bare mountain looming against a stormy night sky, snow streaming off its crest like smoke, one deep red glint of light on the summit")
B('', 'dy_igor_decides', "It is late. Dyatlov decides to camp right there, on the open slope.",
  "medium shot of {igor} standing on {slope} in the wind, pointing down at the snow with his ski pole, the others around him dropping their rucksacks, the pole's basket deep red")
B('', 'dy_digging', "They dig a flat platform into the snow for the tent.",
  "wide shot of hikers digging into {slope} with shovels and skis, cutting a flat step into the snow, snow blocks piled beside them, the light fading, one shovel deep red")
B('', 'dy_cut_slope', "Remember that. They cut into the slope.",
  "close-up of a deep clean cut in layered snow on a mountainside, the white layers stacked like pages, a shovel blade resting in the cut, the edge of the cut deep red")
B('', 'dy_tent_pitched', "Around five in the evening, the tent is up.",
  "wide shot of {tent} freshly pitched on a flat step dug into {slope}, skis laid flat under it, the last grey light of day, wind tugging at the canvas, the tent's door flap deep red")
B('', 'dy_inside_warm', "Inside, they eat, and they joke.",
  "medium shot inside {tent} lit by a single candle, hikers sitting in a row in their sweaters, eating from tin bowls and laughing, frost on the canvas above, the candle flame deep red")
B('', 'dy_newspaper', "That night they write a little joke newspaper. They call it Evening Otorten.",
  "close-up of two hands holding a single handwritten sheet of paper inside a tent by candlelight, the writing too small to read, a pencil and a mug beside it, the candle deep red")
B('', 'dy_yeti_joke', "One line says that snowmen live in the Northern Urals.",
  "wide shot of a vast snowy mountain ridge at night, and far away on the crest a huge shaggy silhouette standing upright against the stars, impossible to make out clearly, its eyes two deep red points")
B('', 'dy_sleep_row', "Then they lie down to sleep, side by side.",
  "high-angle shot inside {tent} at night, nine sleeping shapes lying side by side under blankets in a long row, a small candle almost burnt out, the frosted canvas above, the candle's last flame deep red")
B('hit', 'dy_last_photo', "These are the last moments anyone can be sure of.",
  "extreme close-up of an old folding camera lying on a blanket in a dark tent, its lens catching the last of the candlelight, frost on the metal, the lens deep red")

# ======================================================================== THE SEARCH
C("Chapter 4: The search")
B('', 'dy_telegram_wait', "Dyatlov had promised to send a telegram by February the twelfth.",
  "medium shot of a small 1950s Soviet telegraph office counter, an old telegraph machine and a stack of blank forms, a clock on the wall with plain bars, the machine's lamp deep red")
B('clock_tick', 'dy_clock_waiting', "The twelfth comes. Nothing.",
  "close-up of a wall clock with a plain blank face in a dim office, its hands moving, a calendar on the wall beside it with blank pages, the clock's pendulum deep red")
B('', 'dy_families', "At first, nobody worries. Long trips often run late.",
  "medium shot of an older woman standing at a frosted apartment window in winter, looking out at the empty snowy street, a kettle steaming behind her, her shawl deep red")
B('', 'dy_families_demand', "But by February the twentieth, the families are demanding a search.",
  "wide shot of a small crowd of worried parents in long coats and headscarves standing in a university corridor, one mother clutching a photograph to her chest, its blank back to us, her scarf deep red")
B('', 'dy_planes', "Volunteers, soldiers, and planes go north.",
  "wide shot of an old Soviet propeller plane flying low over endless snowy forest and mountains, skiers in a line far below, the plane's tail deep red")
B('', 'dy_sharavin', "On February the twenty-sixth, a student named Mikhail Sharavin finds the tent.",
  "medium shot of a young searcher in a fur hat kneeling beside a snow-covered tent on a mountain slope, brushing snow off the canvas with his mitten, his face shocked, his mitten deep red")
B('', 'dy_open_slash', "He opens the cut in the canvas and looks inside.",
  "close-up of a searcher's gloved hands pulling apart a long slash in frozen canvas, darkness inside, snow blowing around the edges, the canvas edges deep red")
B('hit_soft', '=dy_boots_row', "Boots. Coats. Axes. Food. Everything they needed to survive.")
B('', 'dy_flask', "There is even a flask of alcohol.",
  "close-up of a battered metal flask lying on a folded blanket inside a dark tent, frost on its cap, a tin mug beside it, the flask's cap deep red")
B('', 'dy_searchers_look', "The searchers look at each other. Why would anyone leave all this behind?",
  "medium shot of three {searchers} standing around a collapsed tent in the snow, staring at each other in silence, the wind tugging at their coats, one man's scarf deep red")
B('', '=dy_footprints_line', "Then they follow the footprints.")
B('', 'dy_tracks_walking', "Eight or nine sets of tracks, close together, in an orderly line.",
  "high-angle close shot of several lines of footprints walking side by side down a snow slope, spaced evenly in tidy rows, frozen hard into the snow, one print deep red")
B('hit', 'dy_not_running', "Here is the strange part. They were not running. They were walking.",
  "wide shot at night of a calm line of figures walking slowly down a snow slope in single file, heads down into the wind, one figure looking back over its shoulder, his eyes deep red")
B('', 'dy_tracks_vanish', "After about five hundred metres, the tracks disappear under fresh snow.",
  "wide shot of footprints on a snow slope fading and vanishing under smooth wind-blown snow, only white beyond, a searcher's ski pole planted where they end, the pole deep red")
B('', 'dy_toward_forest', "But they lead toward the forest. One and a half kilometres below.",
  "extreme wide shot looking down {slope} toward the dark edge of {forest} far below, the line of the trail pointing toward it, grey sky, one deep red pine at the treeline")

# ======================================================================== THE CEDAR
C("Chapter 5: The cedar tree")
B('', 'dy_cedar_wide', "At the edge of the forest stands a huge old cedar tree.",
  "extreme wide shot of {cedar} standing alone at the edge of {forest}, huge and dark against the grey sky, deep snow around its roots, one deep red patch of bark")
B('', 'dy_fire_remains', "Under it, the searchers find the remains of a small fire.",
  "close-up of the blackened remains of a small campfire in a hollow of snow at the foot of a huge tree, charred twigs and ash, a few broken branches beside it, one ember deep red")
B('hit_soft', 'dy_two_friends', "And two of the hikers. Yuri Doroshenko and Georgiy Krivonischenko.",
  "medium shot of four {searchers} standing in a silent half circle at the foot of a huge tree, their hats in their hands, heads bowed, looking down at something hidden by the snow, one hat deep red")
B('', 'dy_underwear', "They are wearing only their underwear.",
  "close-up of a thin cotton undershirt and a single wool sock lying in the snow beside a dead fire, frost on the fabric, the sock deep red")
B('', 'dy_branches_broken', "The cedar's branches are broken off, up to five metres high.",
  "low-angle shot looking up the huge trunk of {cedar}, its lower branches snapped and torn away up to a great height, raw pale wood showing, snow falling, one broken branch deep red")
B('', 'dy_climb_look', "As if someone climbed it, desperately, to look back toward the tent.",
  "wide shot at night of a dark figure in a sweater clinging high in the branches of a huge pine tree, looking back up a snowy mountainside toward a tiny tent far away, the tent deep red")
B('', 'dy_fire_burning', "The fire had burned for perhaps an hour and a half. Then it went out.",
  "medium shot at night of a small fire burning in the snow under a huge tree, two figures in sweaters huddled close to it, their hands stretched to the flames, the dark forest around, the fire deep red")
B('rumble', 'dy_three_slope', "Then, between the cedar and the tent, they find three more.",
  "extreme wide shot of {slope} between a lone tree below and a tiny tent above, three small dark marks in the snow spaced far apart along the line between them, searchers walking slowly, one mark deep red")
B('', 'dy_igor_branch', "Igor Dyatlov. Three hundred metres from the cedar. One hand raised, holding a branch.",
  "close-up of a broken pine branch lying in the snow on a mountain slope, a worn wool mitten beside it, snow drifting over both, the mitten deep red")
B('', 'dy_zina_slope', "Zina Kolmogorova. Six hundred and thirty metres. Still facing the tent.",
  "close-up of a knitted woman's cap lying half buried in the snow of a mountain slope, facing uphill toward a tiny dark tent in the distance, the cap deep red")
B('', 'dy_rustem', "Rustem Slobodin. In between. A crack in his skull.",
  "close-up of a single heavy felt boot lying on its side on a frozen snow slope, wind-carved snow around it, a long shadow, the boot's stitching deep red")
B('hit', 'dy_facing_tent', "All three had died facing the tent. They were trying to go back.",
  "wide shot at night of three dark figures struggling uphill in a blizzard, spaced far apart, bent double into the wind, all heading toward a tiny tent far above, the tent deep red")
B('', 'dy_hypothermia', "The doctors said all five died of the cold.",
  "medium shot of a doctor in a white coat in a bare 1950s examination room, standing by a window with frost on the glass, his head bowed, a clipboard hanging from his hand, the clipboard's clip deep red")
B('', 'dy_four_missing', "But four people were still missing.",
  "wide shot of the empty snowy forest edge at dusk, four sets of skis stuck upright in the empty snow, long shadows, one ski deep red")

# ======================================================================== THE RAVINE
C("Chapter 6: The ravine")
B('', 'dy_spring_melt', "The search goes on for months. Spring comes. The snow begins to melt.",
  "wide shot of a forest edge in early spring, snow melting into grey slush, dark earth showing between patches of snow, water dripping from the branches, one deep red bud on a branch")
B('', 'dy_probes', "The searchers push long metal poles into the snow, metre by metre.",
  "wide shot of a line of {searchers} pushing long metal probing poles deep into the snow in a slow line across a ravine, their faces grim, one pole deep red")
B('hit_soft', 'dy_den', "In a ravine, under four metres of snow, they find a floor of branches.",
  "high-angle shot into {ravine}, a square platform made of cut fir branches laid neatly on the snow deep at the bottom, the sides of the snow pit towering above, one branch deep red")
B('', 'dy_den_clothes', "Someone built a shelter here. They laid out clothes on it.",
  "close-up of pieces of clothing laid carefully on a floor of fir branches in a snow pit, a sweater, a scarf and a trouser leg, frost on the wool, the scarf deep red")
B('rumble', 'dy_may_fourth', "On May the fourth, nearby, in the stream, they find the last four.",
  "wide shot of {searchers} standing in a silent line at the edge of {ravine}, looking down at the dark meltwater stream below, their hats removed, one man's hat deep red")
B('', 'dy_four_names', "Lyuda Dubinina. Semyon Zolotaryov. Nikolai Thibeaux-Brignolles. Alexander Kolevatov.",
  "close-up of four small objects laid in a row on a rock in the snow: a knitted mitten, a pocket compass, a wristwatch with a plain face and a fur hat, all wet with meltwater, the mitten deep red")
B('', 'dy_clothes_cut', "Some of them are wearing their dead friends' clothes. Cut off, and taken.",
  "close-up of a pair of hands cutting a strip from a burned pair of trousers with a knife in the dark, by the light of a dying fire, the cut cloth deep red")
B('', 'dy_lyuda_foot', "Lyuda's foot is wrapped in a piece of Georgiy's trousers.",
  "close-up of a woolen sock wrapped in a scorched strip of trouser cloth, tied with string, lying on wet snow, the knot deep red")
B('hit', 'dy_injuries_doctor', "And this time, the doctor finds terrible injuries.",
  "medium shot from behind of a doctor in a white coat standing in a bare morgue room under a single hanging lamp, his hands on a metal table's edge, head lowered, the lamp deep red")
B('', 'dy_ribs', "Lyuda and Semyon have crushed chests. Many ribs broken.",
  "extreme close-up of an old black-and-white medical X-ray film clipped to a lightbox in a dark room, the pale shapes of ribs and many dark crack lines, the lightbox edge deep red")
B('', 'dy_skull', "Nikolai's skull is fractured.",
  "close-up of a doctor's hand holding a pencil over a blank medical report on a metal desk, an X-ray of a skull blurred on a lightbox behind him, the pencil deep red")
B('hit', 'dy_car_crash', "The doctor said the force was like being hit by a car.",
  "wide shot at night of the headlights of an old 1950s car blazing out of a snowstorm on an empty road, the light hard and blinding, snow streaking through the beams, the headlights deep red")
B('hit', 'dy_no_bruises', "But on the outside, there were almost no wounds at all.",
  "close-up of a doctor in a white coat holding up a magnifying glass in a dim room, his face confused, his eyebrows drawn together, the lens deep red")
B('rumble', 'dy_tongue', "And Lyuda's tongue was missing. Her eyes too.",
  "extreme close-up of dark meltwater running fast over stones in a frozen ravine at night, ice along the edges, one deep red ripple in the water")
B('', 'dy_orange_skin', "The searchers said the bodies had a strange orange-brown colour.",
  "close-up of a searcher's face lit from below by a lantern in the dark, his eyes wide, his lips tight, his skin catching a strange warm light, the lantern deep red")
B('', 'dy_geiger', "Then a test showed radiation on some of their clothing.",
  "close-up of an old 1950s Geiger counter with its needle swinging, its probe held over a folded wool sweater on a table, a single bulb above, the needle deep red")
B('', 'dy_camera_neck', "Semyon was found with a camera still around his neck.",
  "close-up of an old folding camera on a leather strap lying on wet stones in a ravine stream, water running around it, its lens cracked, the strap deep red")
B('hit_soft', 'dy_lights_sky', "And people in the region reported strange orange lights in the night sky.",
  "extreme wide shot of a snowy mountain range at night, a glowing orange sphere hanging in the black sky above the peaks, its light spreading in a strange halo, small figures watching from a ridge, the sphere deep red")

# ======================================================================== CASE CLOSED
C("Chapter 7: Case closed")
B('', 'dy_ivanov_office', "The investigator, Lev Ivanov, works for three months.",
  "medium shot of a tired Soviet investigator in a dark suit sitting at a desk piled with folders under a green desk lamp, smoke curling from an ashtray, the lamp deep red")
B('hit', 'dy_verdict', "In May, he closes the case. The cause of death: a compelling natural force.",
  "close-up of a hand pressing a heavy rubber stamp down onto a closed cardboard folder on a desk, dust rising, the stamp's handle deep red")
B('', 'dy_archive', "The files are locked away in a secret archive.",
  "wide shot of a long dark archive corridor lined with metal shelves of identical cardboard boxes, a single bulb at the far end, a heavy door closing, the door's handle deep red")
B('', 'dy_area_closed', "And for three years, the area is closed to hikers.",
  "wide shot of a snowy mountain trail blocked by a wooden barrier and a coil of wire, a blank sign board nailed to a post, the mountains beyond in cloud, the wire deep red")
B('', 'dy_ivanov_1990', "Thirty years later, Ivanov admits he was ordered to drop the strangest parts.",
  "medium shot of an old man with white hair sitting alone at a kitchen table in the 1990s, an old typewriter in front of him, a single sheet in it turned away from us, the lamp beside him deep red")
B('', 'dy_ivanov_lights', "He said he believed the lights in the sky had something to do with it.",
  "close-up of an old man's face at a dark window, looking up at the night sky, a faint glowing sphere reflected in the glass, the reflection deep red")
B('swell', 'dy_stay', "So what really happened that night?",
  "wide shot of a long table in a dark room covered with scattered photographs face down, maps, a compass and a candle, an empty chair pulled back, the candle deep red")
B('', 'dy_theory_wall', "Here is every theory. And then, the answer scientists found.",
  "medium shot of a dark wall covered with pinned maps, blank index cards and photographs turned face down, connected by taut threads, a single desk lamp lighting it, the threads deep red")

# ======================================================================== THEORIES
C("Chapter 8: The theories")
B('', 'dy_mansi', "First suspects: the Mansi, the local hunters. Maybe the hikers entered sacred ground.",
  "wide shot of a group of Mansi reindeer herders in long fur coats standing beside their reindeer sleds at the edge of a snowy forest, watching silently, one reindeer's harness deep red")
B('', 'dy_mansi_cleared', "But there were no other footprints. Nothing was stolen. The Mansi were cleared.",
  "high-angle shot of untouched snow around a lone tent, only one set of tracks leading away from it, empty white snow for miles, the tracks deep red")
B('', '=dy_yeti_joke', "Then the Yeti. The hikers joked about snowmen that very night.")
B('', 'dy_yeti_no', "But there were no strange tracks. No claws. Nothing.",
  "close-up of smooth wind-carved snow beside a tent, perfectly smooth and clean, a searcher's hand brushing it, the hand's mitten deep red")
B('', 'dy_rocket_reason', "Many believe it was a secret military test.",
  "wide shot of a military truck with its headlights off parked at the edge of a snowy forest at night, soldiers in long coats standing in shadow, one soldier's cigarette deep red")
B('', 'dy_rocket', "A rocket, or a weapon, falling from the sky.",
  "extreme wide shot at night of a rocket's glowing trail arcing over a dark mountain range, a burst of orange light high in the sky, the snowy slopes lit below, the burst deep red")
B('', '=dy_lights_sky', "It could explain the orange lights, the radiation, and the secrecy.")
B('', 'dy_radiation_reason', "But Georgiy had once worked at a secret nuclear plant.",
  "wide shot of a huge grey Soviet industrial plant behind barbed wire in winter, cooling towers steaming, a lone young man in a coat walking out of the gate, the gate's lamp deep red")
B('', '=dy_geiger', "The traces on the clothes may simply have come from there.")
B('', 'dy_semyon_shadow', "Some say Semyon was a secret agent.",
  "close-up of {semyon} half in deep shadow by a frosted window at night, his eyes watchful, the collar of his coat turned up, a thin line of light across his face, the light deep red")
B('', 'dy_spy', "And the trip was cover for a meeting that went wrong.",
  "wide shot at night of two shadowy men in long coats meeting at the edge of a snowy forest, one handing the other a small package, their faces hidden by their hats, the package deep red")
B('', 'dy_ear_listen', "Others say it was sound.",
  "extreme close-up of a young man's face in a dark tent, eyes open, listening, his head tilted, frost on the canvas behind him trembling, his eye deep red")
B('', 'dy_infrasound', "Wind over the mountain, making a low hum you cannot hear, only feel.",
  "wide shot at night of wind streaming over a rounded mountain summit, the air drawn as rippling ghostly bands curling behind the peak, a tiny tent below, one band deep red")
B('', 'dy_panic', "A hum that fills you with pure terror.",
  "extreme close-up of a young man's terrified eyes in the dark of a tent, sweat on his brow, his hands over his ears, the canvas trembling behind him, his eyes' reflection deep red")
B('', '=dy_question_mark', "Enough to make you cut your way out.")
B('', 'dy_avalanche_idea', "And then, the simplest idea. An avalanche.",
  "wide shot of a mass of snow sliding down a mountainside at dusk, a white cloud rising from it, the forest below, one deep red streak in the cloud")
B('', 'dy_experts_laugh', "But for decades, people laughed at it.",
  "medium shot of three older men in suits around a table in a smoky 1990s office, one waving his hand dismissively, the others smirking, a mountain photograph face down on the table, an ashtray deep red")
B('', 'dy_avalanche_doubts', "The slope was too gentle. The tent was still standing.",
  "wide shot of {tent} still standing on a gentle smooth snow slope, the snow around it clean and even, poles upright, footprints leading away, one pole deep red")
B('', 'dy_why_walk', "And why would the injured walk a kilometre and a half in the dark?",
  "wide shot at night of a long dark distance between a tiny tent high on a slope and a black forest far below, a faint line of tracks between them, one footprint deep red")

# ======================================================================== THE ANSWER
C("Chapter 9: The answer")
B('', 'dy_reopen', "In twenty nineteen, Russia reopened the case.",
  "wide shot of a modern Russian prosecutor's office, a stack of old cardboard files from the 1950s untied on a desk, dust in the light from a tall window, a file's string deep red")
B('', 'dy_reopen_verdict', "In twenty twenty, they announced their answer. A slab avalanche.",
  "medium shot of a man in a dark suit standing at a lectern with microphones in front of a plain wall, cameras flashing, his face serious, one camera flash deep red")
B('', 'dy_scientists', "And in twenty twenty-one, two scientists in Switzerland showed how it could happen.",
  "medium shot of two scientists in a modern laboratory, one pointing at a screen showing a simulated snow slope, the other holding a block of snow, the screen's glow deep red")
B('', 'dy_frozen_code', "They used computer code made to animate the snow in the Disney movie Frozen.",
  "close-up of a computer screen glowing in a dark room, showing a sparkling simulated snowfall drawn from millions of tiny particles, a hand on the mouse, the screen's light deep red")
B('', 'dy_crash_tests', "And data from old car crash tests,",
  "wide shot of an old 1970s crash test laboratory, a car mounted on rails facing a concrete wall, harsh lights, cables everywhere, a warning light deep red")
B('', '=dy_scientists', "to measure what a block of snow could do to a human body.")
B('', '=dy_cut_slope', "Here is what they believe happened. Remember the cut in the slope.")
B('', 'dy_wind_carry', "That night, a fierce wind blew down the mountain, carrying snow.",
  "wide shot at night of wind blowing loose snow down {slope} in long ghostly streams, piling it above a small tent, the stars hidden, one stream of snow deep red")
B('', 'dy_snow_piles', "Hour after hour, the snow piled up above the tent.",
  "close-up at night of snow building up in a heavy overhanging layer on the slope just above a tent's ridge, cracks starting to appear in it, the tent below dark, one crack deep red")
B('rumble', 'dy_crack', "Until, deep in the night, a block of snow broke loose.",
  "extreme close-up of a sharp crack splitting across a layer of packed snow in the dark, snow dust leaping from it, the crack deep red")
B('hit', 'dy_slab_hit', "A slab. Smaller than a car. But heavy enough to crush.",
  "wide shot at night of a hard slab of snow sliding down onto the uphill side of a tent, the canvas buckling under its weight, snow spraying, the canvas deep red")
B('', 'dy_woke_dark', "Imagine waking in total darkness, with snow pressing down on you.",
  "extreme close-up inside a collapsed tent in darkness, canvas pressing down on a young woman's face, her eyes wide, snow pushing through a gap, her breath frozen, her eyes deep red")
B('', 'dy_cut_out', "The door is buried. So you take a knife, and you cut your way out.",
  "close-up of a knife tearing through frozen canvas from the inside at night, a hand pushing through the gap into the blizzard, the blade deep red")
B('', 'dy_fear_more', "And you run from the slope, before more snow comes down.",
  "wide shot at night of a group of figures in sweaters and socks hurrying away from a collapsed tent down a snowy slope, looking back over their shoulders at the dark mountain above, the mountain's crest deep red")
B('', 'dy_plan_return', "You plan to come back for your boots in the morning.",
  "close-up of a single pair of heavy boots left standing at the entrance of a collapsed tent at night, snow slowly covering them, the laces deep red")
B('', 'dy_thermometer', "But it is minus thirty, and the wind is screaming.",
  "extreme close-up of an old glass thermometer with a blank scale nailed to a frozen pine trunk at night, the liquid sunk almost to the bottom, ice crystals on the glass, the liquid deep red")
B('', 'dy_lost_dark', "In the dark, you cannot find the tent again.",
  "wide shot at night of a lone figure in a sweater standing in a blizzard, arms wrapped around himself, staring into total white darkness, only blowing snow around him, the figure's sweater deep red")
B('', '=dy_slab_hit', "Some think the injured were hurt in the tent, by the snow.")
B('', 'dy_ravine_fall', "Others think they fell into the ravine, onto the rocks.",
  "wide shot at night of a snow bridge collapsing over a deep ravine, snow and broken branches falling onto dark rocks and a stream below, the stream deep red")
B('', 'dy_tongue_answer', "And the missing tongue? Three months in running water. Small animals. Nature.",
  "close-up of a frozen stream in early spring, water running under thin ice past stones, a small fox's footprints along the bank, one paw print deep red")
B('', 'dy_heroic', "The prosecutors called it a heroic struggle.",
  "wide shot at night of nine young people huddled together around a tiny fire under a huge tree, sharing their last clothes, wrapping each other's feet, the fire deep red")
B('', 'dy_fire_dying', "There was no panic. But they had no chance.",
  "close-up at night of the last embers of a small fire in the snow under a huge tree, snowflakes falling onto them and hissing out, darkness closing in, the last ember deep red")
B('', 'dy_not_everyone', "Not everyone believes it. Many families never did.",
  "medium shot of an elderly woman in a dark headscarf sitting by a window with an old photograph in her lap, its blank back to us, her gaze far away, the photograph's frame deep red")
B('', 'dy_still_debated', "The orange lights. The radiation. The secrecy. Some questions were never answered.",
  "extreme wide shot of the dark mountain pass at night, a faint orange sphere low in the sky above it, a lone tent far away on the slope, wind-blown snow, the sphere deep red")

# ======================================================================== THE END
C("Chapter 10: The tenth man")
B('', 'dy_yudin_old', "And Yuri Yudin, the man who turned back, lived until twenty thirteen.",
  "medium shot of an old man with white hair and round spectacles sitting alone on a wooden bench in a snowy park, his hands folded, looking down, his scarf deep red")
B('', 'dy_yudin_quote', "He once said, if he could ask God just one question,",
  "close-up of an old man's hands holding a faded 1950s group photograph showing nine young hikers smiling in the snow, his thumb resting on the edge, the photo's corner deep red")
B('', 'dy_yudin_sky', "it would be this. What really happened to my friends that night?",
  "medium shot from behind of an old man with white hair standing alone at a dark window at night, looking up at the stars over snowy rooftops, his reflection faint in the glass, one star deep red")
B('', 'dy_pass_named', "Today, that place has a name. Dyatlov Pass.",
  "wide shot of a lonely snowy mountain pass at dawn, a small stone memorial with a blank plaque standing on a rocky outcrop, fresh flowers frozen in the snow before it, the flowers deep red")
B('', 'dy_memorial_flowers', "People still climb there every year, to leave flowers.",
  "wide shot from behind of a small group of modern hikers in bright jackets standing silently before a stone memorial on a snowy mountain pass, one laying flowers, the flowers deep red")
B('swell', '=dy_match_dark', "So now, you decide.")
B('', 'dy_final_question', "Was it nature, a slab of snow in the dark? Or was it something else?",
  "extreme wide shot of {slope} at night under a sky full of stars, a single tent glowing faintly from inside, a strange orange light hanging low over the summit above it, the light deep red")
B('', 'dy_comment', "Tell me in the comments. And subscribe, for more stories that were never fully explained.",
  "extreme wide shot of the dark mountain pass at night, nine faint stars in a line above the summit, the snow slope empty and silent, one star deep red")


# ---------------------------------------------------------------- write
def build():
    s = [HEADER]
    p = ["# Plates for scripts\\dyatlov.txt - The Dyatlov Pass incident, horror channel INK look.",
         "# Painted with --look:ink. Shot first, then subject, setting, light source, atmosphere and one deep red accent.",
         "# Say only what IS there (the painter ignores 'no').",
         "# RULES: nobody dead or hurt is ever shown - only objects, places and the searchers' faces; NO TEXT OR NUMBERS",
         "# (papers blank, face-down or turned away, photographs from their blank backs, clocks with plain bars).",
         "# CHARACTERS AND PLACES - written once, used in every picture, so they never change.",
         TAGS,
         "# One per line:  name | what the picture shows (in the order they appear)"]
    seen, last = set(), None
    for sfx, plate, text, prompt in T:
        if sfx == '#':
            s.append("# ============================================ " + plate)
            continue
        name = plate.lstrip('=')
        if plate.startswith('='):
            assert name in seen, "reused before painted: " + name
        else:
            assert name not in seen, "painted twice: " + name
            assert prompt, name
            seen.add(name)
            p.append("%-22s | %s" % (name, prompt))
        assert name != last, "same picture twice in a row: " + name
        last = name
        if sfx:
            s.append("[sfx] " + sfx)
        s.append("[plate %s]" % name)
        s.append("[hide]")
        s.append("[move] still")
        s.append("NARRATOR (neutral, idle): " + text)
    s.append("")
    open(os.path.join(ROOT, 'scripts', 'dyatlov.txt'), 'w', encoding='utf-8', newline='\r\n').write("\n".join(s))
    open(os.path.join(ROOT, 'plates', 'dyatlov.txt'), 'w', encoding='utf-8', newline='\r\n').write("\n".join(p) + "\n")
    words = sum(len(t[2].split()) for t in T if t[0] != '#')
    beats = sum(1 for t in T if t[0] != '#')
    chars = sum(len(t[2]) for t in T if t[0] != '#')
    print("beats %d  pictures %d  words %d  chars %d  ~%.1f min at 139 wpm" % (beats, len(seen), words, chars, words / 139.0))


if __name__ == '__main__':
    build()
