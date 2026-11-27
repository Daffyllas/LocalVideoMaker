# Builds scripts/maryceleste.txt and plates/maryceleste.txt from one list, so every line has its picture.
# Crimson Nib horror channel, INK look, ~17 minutes. Same pattern as build_dahmer.py.
import re, sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
PLATES, ORDER, BEATS = {}, [], []


def P(name, desc):
    if name in PLATES:
        raise SystemExit("plate defined twice: " + name)
    if re.search(r"\d", desc):
        raise SystemExit("digit in picture description (the painter turns digits into garbled text): " + name)
    PLATES[name] = desc
    ORDER.append(name)


def B(plate, move, line, sfx=None, desc=None):
    if desc:
        P(plate, desc)
    elif plate not in PLATES:
        raise SystemExit("no description yet for " + plate)
    BEATS.append(("beat", (plate, move, sfx, line)))


def CH(title):
    BEATS.append(("chapter", title))


# ============================================================ Chapter 0: cold open
CH("Chapter 0: Cold open - the ship on the horizon")
B("m_open_sea", "push", "On the afternoon of December the fourth, eighteen seventy-two, a lookout high above the Atlantic Ocean spots a sail on the horizon.", "rumble",
  "extreme wide shot of an endless grey Atlantic Ocean under a low heavy sky, long rolling swells, a tiny distant sailing ship on the far horizon, a thin break of pale light in the clouds, one deep red streak of light on the water")
B("m_lookout", "push", "It is a small two-masted ship, a brigantine, and it is moving strangely.", None,
  "low-angle shot from behind of a sailor in an oilskin coat clinging to the rigging high on a wooden mast, looking out to sea through a brass telescope, wind tearing at his coat, grey clouds racing, the telescope's brass deep red")
B("m_drifting_far", "drift", "It yaws from side to side. Its sails are torn. Nobody seems to be steering it.", "creak",
  "wide shot of {mary} drifting across a heaving grey sea, sails torn and hanging loose, ropes trailing, the ship leaning at an odd angle, no one visible on deck, spray blowing off the waves, one torn sail deep red")
B("m_morehouse_watch", "push", "The captain of the Dei Gratia, David Morehouse, watches it for almost two hours. No one answers his signals. No one appears on deck.", None,
  "medium shot from behind of {morehouse} standing at the rail of {deigratia}, staring across the water at a distant drifting brigantine, his hands gripping the rail, wind and spray, the sky darkening, his scarf deep red")
B("m_rowing_over", "push", "So he sends three men across in a small boat.", "splash",
  "wide shot of a small wooden rowing boat with three sailors pulling hard at the oars across steep grey waves towards a silent drifting brigantine, spray bursting over the bow, the brigantine looming dark ahead, one oar blade deep red")
B("m_empty_deck", "push", "They climb aboard and call out. Nobody answers.", "hit_soft",
  "wide shot of the empty wet wooden deck of {mary}, coiled ropes, an open hatch, torn sails flapping overhead, a ship's wheel turning slightly by itself, grey light, total emptiness, the wheel's spokes deep red")
B("m_empty_cabin_open", "push", "The ship is completely empty. Ten people are gone.", "hit",
  "{cabin} seen through a half-open door, the bunk unmade, belongings in their places, a lamp swinging slowly, grey light through the porthole, nobody there, the lamp's glass deep red")
B("m_food_store", "drift", "There is food and fresh water for six months. Their clothes are still in their chests. The cargo has not been touched.", None,
  "medium shot of a ship's dim storeroom packed with sacks, wooden casks and barrels lashed in neat rows, a hanging oil lamp, everything untouched and orderly, deep shadows, one cask band deep red")
B("m_lifeboat_gone", "push", "Only one thing is missing. The ship's lifeboat.", "swell",
  "close-up of the empty wooden cradle on a ship's deck where a lifeboat used to rest, two cut ropes hanging loose from it, wet planks, grey sea beyond the rail, the cut rope ends deep red")
B("m_title_ship", "pull", "The ship was called the Mary Celeste. Her captain, his wife, their two-year-old daughter and seven sailors were never seen again. Not one of them. Not ever.", "rumble",
  "extreme wide shot of {mary} alone on a vast dark ocean at dusk, pale sails glowing faintly, fog drifting low across the water, no other ship anywhere, the last light on the horizon deep red")
B("m_title_question", "push", "More than a hundred and fifty years later, nobody can say for certain what happened on that ship. Tonight, we are going to try.", None,
  "close-up of a single oil lamp burning on a wet wooden table in a dark ship's cabin, the flame steady, rain streaking a porthole behind it, black shadows all around, the flame deep red")

# ============================================================ Chapter 1: the Amazon
CH("Chapter 1: A ship born unlucky")
B("m_shipyard", "drift", "Her story begins eleven years earlier, in a small shipyard on Spencer's Island, in Nova Scotia, Canada.", None,
  "wide shot of a small wooden shipyard on a rocky Canadian shore, the half-built ribs of a wooden ship on a slipway, pine forest behind, cold grey morning mist, a few workmen in silhouette, one lantern deep red")
B("m_launch", "push", "In the spring of eighteen sixty-one, she slid into the water for the first time. Her name back then was the Amazon.", None,
  "wide shot of a newly built wooden brigantine sliding down a slipway into a calm grey bay, a small crowd on the shore in Victorian clothes, gulls overhead, mist on the water, one flag deep red")
B("m_first_captain_sick", "push", "On her very first voyage, her captain fell ill. Within days, he was dead.", "heartbeat",
  "medium shot of a narrow bunk in a dim ship's cabin, a man lying under a blanket seen only as a still shape in shadow, a doctor's bag on the floor, an oil lamp burning low, the lamp flame deep red")
B("m_storm_aground", "push", "Six years later, a storm drove her ashore on Cape Breton Island. Her owners gave up on her and abandoned the wreck.", "rumble",
  "wide shot of a wooden brigantine thrown onto rocks on a stormy coast, waves bursting over her, masts leaning, black clouds and driving rain, a lighthouse beam in the distance, the lighthouse beam deep red")
B("m_rebuilt", "drift", "But someone bought the broken ship, rebuilt her, and sailed her to New York. And there, she was given a new name.", None,
  "wide shot of a wooden ship in dry dock in a busy Victorian harbour, scaffolding and ladders against her hull, workmen with mallets, tall masts of other ships behind, grey sky, one lantern deep red")
B("m_new_name", "push", "The Mary Celeste.", "swell",
  "close-up of the dark wooden stern of a sailing ship freshly painted, a carved wooden scroll decoration, the paint still glossy, harbour water reflecting below, a single deep red line of trim")
B("m_ny_harbour", "drift", "By eighteen seventy-two she had been lengthened, given a new deck, and was ready for the Atlantic.", None,
  "extreme wide shot of a crowded Victorian New York harbour in autumn, a forest of masts and rigging, smoke from steamships, brick warehouses along the waterfront, low grey sky, one deep red flag among the masts")

# ============================================================ Chapter 2: the people
CH("Chapter 2: The ten people aboard")
B("m_briggs", "push", "Her new captain was Benjamin Spooner Briggs. Thirty-seven years old. A Massachusetts sea captain from a family of sea captains.", None,
  "medium portrait shot of {briggs} standing on the deck of a ship, three-quarter view, calm and serious, harbour masts blurred behind him, soft grey light, the brass buttons on his coat deep red")
B("m_briggs_bible", "push", "He was deeply religious, did not drink, and had a reputation as a fair and careful master.", None,
  "close-up of a worn leather Bible lying closed on a wooden chart table beside a brass ship's compass and a pair of folded spectacles, warm lamplight, deep shadows, the Bible's ribbon marker deep red")
B("m_sarah", "push", "This time, he was not sailing alone. His wife, Sarah, came with him.", None,
  "medium shot of {sarah} standing at the rail of a ship in a long dark dress and shawl, looking out at a grey harbour, her face in soft profile, wind moving her shawl, the shawl's fringe deep red")
B("m_melodeon", "drift", "She brought her melodeon, a small organ, so she could play music on the long weeks at sea.", None,
  "close-up of a small Victorian melodeon, a wooden reed organ with ivory keys and carved panels, standing in a cramped ship's cabin beside a porthole, a candle on top, its lid open, the candle flame deep red")
B("m_sophia_toys", "push", "And they brought their daughter, Sophia. She was two years old.", None,
  "close-up of a small wooden toy horse and a little rag doll lying on a folded child's blanket on a ship's bunk, soft lamplight, deep shadows around them, the doll's ribbon deep red")
B("m_arthur_window", "drift", "Their son, Arthur, was seven. He stayed at home in Massachusetts, so he could go to school.", None,
  "wide shot from behind of a small boy standing at the window of a white New England house, looking out at a grey sea far below, autumn trees, the room behind him dim, the curtain deep red")
B("m_crew", "push", "The crew was small. A first mate, Albert Richardson. A second mate, Andrew Gilling. A cook, Edward Head, who had just been married. And four German sailors, two of them brothers.", None,
  "wide shot of seven Victorian sailors in rough wool jackets and caps standing in a loose line on a ship's deck, seen from behind and in silhouette against a grey harbour sky, coiled ropes at their feet, one sailor's scarf deep red")
B("m_crew_good", "drift", "Briggs wrote that they seemed to be a good, quiet crew. Ten people in total. One small ship.", None,
  "medium shot of the cramped crew quarters of a sailing ship, wooden bunks, sea chests, hammocks swaying, a single hanging lantern, warm but tight, deep shadows in the corners, the lantern deep red")
B("m_barrels", "push", "Down in the hold was the cargo. One thousand, seven hundred and one barrels of pure alcohol, bound for Genoa, in Italy.", "creak",
  "wide shot of the dark wooden hold of a sailing ship packed with rows of oak barrels stacked tight to the ceiling, ropes lashing them, a single beam of light from an open hatch above, dust in the air, one barrel hoop deep red")

# ============================================================ Chapter 3: departure
CH("Chapter 3: The voyage")
B("m_departure_dock", "drift", "On November the fifth, eighteen seventy-two, the Mary Celeste left her pier in New York.", None,
  "wide shot of {mary} being towed away from a wooden pier in a grey Victorian harbour, sails furled, a small tugboat puffing black smoke ahead of her, figures on the dock in dark coats, the tug's smoke tinged deep red")
B("m_waiting_weather", "push", "Bad weather forced her to wait at anchor for two days. Then, on November the seventh, she sailed out into the Atlantic.", None,
  "wide shot of {mary} at anchor in a grey choppy bay under heavy dark clouds, rain sweeping across the water, the lights of a city faint on the shore, one riding lamp on her mast deep red")
B("m_dinner_rumour", "push", "There is a story that the night before she sailed, Captain Briggs and his wife had dinner with another sea captain. Captain David Morehouse.", None,
  "medium shot of a candlelit Victorian hotel dining room, two bearded sea captains and a woman in a dark dress seated at a white-clothed table, seen in soft shadow, wine glasses, a chandelier above, the candle flames deep red")
B("m_dinner_unproven", "drift", "Nobody has ever proven that dinner happened. But remember his name. Because his ship, the Dei Gratia, was sailing the same way just eight days later.", "clock_tick",
  "wide shot of {deigratia} leaving a crowded grey harbour under full sail, a long wake behind her, gulls following, low clouds, the ship small against the sea, one pennant deep red")
B("m_atlantic_night", "drift", "For more than two weeks, the Mary Celeste crossed the ocean. The weather was rough. The log records strong winds and heavy seas.", "rumble",
  "wide shot of {mary} at night pitching through huge black waves, white spray exploding over her bow, sails reefed, lightning flickering in the far clouds, one lantern on deck deep red")
B("m_log_slate", "push", "The crew kept a rough log on a slate, to copy into the logbook later.", None,
  "close-up of a wooden-framed writing slate lying on a ship's chart table beside a stub of chalk, seen at a low angle so its surface is only a dark grey shine, an oil lamp beside it, the chalk dust deep red")
B("m_santa_maria", "push", "The last entry was written at eight o'clock in the morning on November the twenty-fifth. The ship was passing the island of Santa Maria, in the Azores.", None,
  "extreme wide shot of a dark volcanic island rising from a grey sea at dawn, cliffs and green slopes, clouds on its peak, a tiny sailing ship passing far off its coast, the rising sun deep red")
B("m_after_last", "push", "Everything was normal. Nothing in that last entry suggests a problem.", "clock_tick",
  "medium shot of a ship's deck at dawn from behind the wheel, a calm grey sea ahead, the horizon empty, the wheel unattended for a moment, soft morning light, the brass hub of the wheel deep red")
B("m_never_written", "drift", "After that, nobody ever wrote in the log again.", "hit",
  "close-up of a heavy leather-bound ship's logbook lying closed on a wooden table, a quill pen beside a dry ink pot, dust settling, a thin line of grey light across it, the ink pot deep red")

# ============================================================ Chapter 4: what they found
CH("Chapter 4: What the boarding party found")
B("m_dei_gratia_close", "push", "Nine days later and hundreds of miles further east, the Dei Gratia found her.", None,
  "wide shot of {deigratia} sailing close alongside a silent drifting brigantine on a grey sea, the two ships a short distance apart, sailors at the rail of the nearer ship pointing, low clouds, one sailor's cap deep red")
B("m_deveau", "push", "The man who led the boarding party was the Dei Gratia's first mate, Oliver Deveau.", None,
  "medium portrait of {deveau} standing on a heaving deck in an oilskin coat, three-quarter view, rain on his face, determined, grey sky behind, the collar of his coat deep red")
B("m_deveau_climb", "push", "He climbed aboard with the second mate, John Wright.", "creak",
  "low-angle shot of two sailors climbing a rope ladder up the dark wet side of a drifting wooden ship, waves slapping the hull below, torn sails above them against a grey sky, one rope deep red")
B("m_torn_sails", "drift", "Some sails were set. Some were torn. Some were gone completely. Ropes hung loose everywhere.", None,
  "low-angle shot looking up at the masts of {mary}, sails ripped and flapping, loose ropes swinging in the wind, a grey sky racing behind, a gull circling, one tattered sail deep red")
B("m_wheel_free", "push", "The wheel was not tied. The ship had simply been sailing itself.", None,
  "close-up of a ship's wooden steering wheel turning slowly on its own on an empty wet deck, its rope lashings hanging loose, grey sea beyond, spray on the planks, one spoke deep red")
B("m_compass_broken", "push", "The binnacle, the stand that holds the compass, had been knocked out of place, and its glass was broken.", "hit_soft",
  "close-up of a brass ship's binnacle knocked crooked on its wooden stand, its glass cover cracked, rain beading on the brass, the deck beyond empty, the cracked glass reflecting deep red")
B("m_water_hold", "push", "Below deck, there was water. About three and a half feet of it, sloshing in the hold.", "splash",
  "low-angle shot inside a dark ship's hold half flooded with black water, oak barrels standing in it, the water sloshing with the roll of the ship, a shaft of grey light from a hatch above, the reflection deep red")
B("m_not_sinking", "drift", "That sounds serious. It was not. The ship was perfectly sound. She was in no danger of sinking at all.", None,
  "wide shot of {mary} riding steadily over a long grey swell, upright and solid, her hull strong and dry above the waterline, clouds breaking behind her, one thin ray of light deep red")
B("m_hatches", "push", "The main hatch was closed. But two smaller hatches, at the front and the back of the ship, were open, with their covers lying beside them.", None,
  "close-up of an open wooden hatch on a ship's deck, its heavy cover lying on the planks beside it, a black square of darkness below, rain falling into it, one iron ring on the cover deep red")
B("m_cabin_wet", "push", "In the captain's cabin, everything was wet. Water had come in through the skylight and the door.", None,
  "{cabin} soaked and dripping, water pooled on the floor, the skylight above leaking, papers stuck to the table, the light grey and cold, one wet curtain deep red")
B("m_bunk_child", "push", "The bed was unmade. It looked as if a small child had been sleeping in it.", "heartbeat",
  "close-up of a narrow ship's bunk with rumpled blankets and a small dent in the pillow where a child had lain, a little knitted shoe on the blanket, dim grey light, the knitted shoe deep red")
B("m_clothes_toys", "drift", "Sarah's dresses were still there. A pair of women's overshoes. Children's clothes. Children's toys.", None,
  "close-up of an open wooden sea chest in a dim cabin filled with folded Victorian dresses, a pair of small women's overshoes beside it on the floor, a child's toy horse on top, the dress ribbon deep red")
B("m_melodeon_silent", "push", "Sarah's melodeon stood against the wall, opposite the captain's bed.", "swell",
  "{cabin} in grey silence, the small melodeon standing against the wall with its lid open, a sheet of music paper seen from its blank back, water on the floor reflecting it, the melodeon's cloth panel deep red")
B("m_sea_chests", "drift", "In the crew's quarters, the sailors' sea chests were packed with their clothes. Their pipes were still there. Nobody had taken anything with them.", None,
  "medium shot of a dim ship's crew cabin, wooden sea chests closed and lined up, oilskin coats hanging on hooks, clay pipes resting on a shelf, hammocks still, grey light through a small port, one pipe bowl deep red")
B("m_galley", "drift", "The galley was neat. The pots were clean and put away. There was no sign of a fight. No sign of fire.", None,
  "medium shot of a tiny ship's galley with an iron stove gone cold, pots and pans hanging neatly on hooks, plates stacked in a rack, everything clean and orderly, cold grey light, one copper pot deep red")
B("m_sword", "push", "Under the captain's bed lay a sword in its scabbard.", "hit_soft",
  "close-up of an old naval sword in a dark leather scabbard lying in shadow under a wooden bunk, dust on the floorboards, a thin line of light catching its brass hilt, the hilt deep red")
B("m_missing_tools", "push", "But some things were gone. The ship's papers. The captain's sextant. And the chronometer, the clock a captain needs to know where he is at sea.", "clock_tick",
  "close-up of an open wooden box with an empty velvet-lined hollow where a ship's clock should be, on a chart table beside a brass navigation instrument case lying open and empty, lamplight, the velvet deep red")
B("m_logbook_left", "drift", "Only the logbook had been left behind.", None,
  "close-up of a thick leather ship's logbook lying alone on a wet chart table in a dim cabin, its cover closed, an empty space beside it where other papers had been, grey light, its leather spine deep red")
B("m_sounding_rod", "push", "On deck, lying where someone had dropped it, was a sounding rod. A long stick used to measure how much water is in the hold.", None,
  "close-up of a long wooden measuring rod lying abandoned across the wet planks of a ship's deck beside an open pump hatch, rain falling, the empty deck beyond, one notch on the rod deep red")
B("m_halyard", "push", "And over the side, a thick rope was hanging. The main halyard, one of the ship's strongest ropes. Broken. Trailing in the sea behind the ship.", "creak",
  "low-angle shot over the stern rail of a sailing ship of a thick frayed rope trailing down into a churning grey wake, its broken end swaying under the water, spray and foam, the rope's frayed end deep red")
B("m_cradle_ropes", "push", "The lifeboat had been stored across the main hatch. The ropes that held it had been cut. Not untied. Cut.", "hit",
  "close-up of thick ropes on a ship's deck sliced clean through, their cut ends splayed and wet, an empty wooden cradle beside them, a seaman's knife mark on the timber, the cut rope fibres deep red")
B("m_left_fast", "drift", "Whoever left that ship, left in a hurry. And they never came back.", "swell",
  "wide shot of a tiny empty patch of sea beside a drifting brigantine, foam swirling where a small boat had been, the grey ocean stretching away forever, low cloud, one patch of foam deep red")

# ============================================================ Chapter 5: Gibraltar
CH("Chapter 5: The trial in Gibraltar")
B("m_sail_to_gib", "drift", "Deveau and two other men sailed the Mary Celeste six hundred miles to Gibraltar. Under the law of the sea, whoever saves an abandoned ship can claim a reward.", None,
  "wide shot of {mary} sailing alone across a calm silver sea under patched sails, three small figures on her deck, a dark coastline rising ahead, evening light, one patched sail deep red")
B("m_gibraltar", "push", "She arrived on December the thirteenth. And the questions started immediately.", "rumble",
  "extreme wide shot of {gibraltar} at dusk, the huge dark rock towering over the town and harbour, sailing ships at anchor below, lights coming on, heavy clouds, the setting sun deep red")
B("m_court", "push", "A court hearing began. The man leading the questions was the Attorney General of Gibraltar, Frederick Solly-Flood.", "gavel",
  "wide shot of {court}, a stern judge in a wig at the raised bench, lawyers in black robes, sea captains in dark coats on wooden benches, grey light through tall windows, the judge's sash deep red")
B("m_solly_flood", "push", "Solly-Flood did not believe this was an accident. He believed it was a crime.", None,
  "medium portrait shot of {solly} standing in a courtroom in a black legal gown and grey wig, three-quarter view, sharp and suspicious, tall windows behind, one ring on his hand deep red")
B("m_flood_theory", "push", "His theory was that the crew had broken into the alcohol, got drunk, and murdered the captain and his family. Then they fled.", None,
  "wide shot of a dark ship's hold lit by one swinging lantern, the shadows of sailors stretched huge and distorted across the stacked barrels, an overturned tin cup on the floor, the lantern deep red")
B("m_flood_evidence", "push", "He pointed to what looked like bloodstains on the sword, and on the ship's rail. To strange cuts in the wood near the bow. Marks he thought were made by an axe.", "hit_soft",
  "close-up of rough cuts and splinters in the dark wooden planking of a ship's bow, rainwater running through the gouges, a faint dark stain on the rail above, grey light, the stain deep red")
B("m_flood_wrong", "drift", "He was wrong. Scientific tests showed the stains were not blood. Experts said the marks on the bow were natural damage from the sea.", None,
  "medium shot of a Victorian laboratory bench with glass bottles, test tubes and a brass microscope, a man in shirtsleeves seen from behind leaning over it, gaslight, the liquid in one tube deep red")
B("m_crew_nodrink", "push", "And the alcohol they were supposed to have drunk was industrial alcohol. Drinking it would have made them violently ill.", None,
  "close-up of a single oak barrel in a dark hold with a wooden tap, a small puddle of clear liquid on the floor beneath it, a skull-shaped shadow cast by a hanging rope, the puddle reflecting deep red")
B("m_suspect_rescuers", "push", "Then suspicion turned on the rescuers themselves. Had Morehouse and Briggs planned it together? Had the Dei Gratia's crew done something?", "heartbeat",
  "medium shot of {morehouse} sitting on a wooden bench in a dim courtroom, his cap in his hands, eyes lowered, a shaft of grey window light falling across him, others in shadow around him, the cap's band deep red")
B("m_no_proof", "drift", "No evidence was ever found against them. In the end, the court gave the Dei Gratia's crew a reward of one thousand, seven hundred pounds. About a fifth of what the ship and cargo were worth.", "gavel",
  "close-up of a heavy wooden judge's gavel resting on a stack of closed leather law books on a dark courtroom bench, a quill and an inkwell beside it, grey light, the gavel's band deep red")
B("m_small_reward", "push", "Many people saw that small reward as a sign the court still suspected something. Nobody was ever charged. Nobody was ever explained.", None,
  "wide shot of a dark empty Victorian courtroom after everyone has left, wooden benches in rows, papers scattered on a table, dust in the light from a tall window, one chair pushed back, the dust lit deep red")

# ============================================================ Chapter 6: the myths
CH("Chapter 6: The legend grows")
B("m_newspapers", "drift", "With no answers, people began to invent them.", None,
  "close-up of a messy pile of old Victorian newspapers on a wooden desk, seen at a steep angle so only blurred grey columns and folds show, a candle burning beside them, the candle flame deep red")
B("m_myth_breakfast", "push", "Ten years later, a newspaper printed a story that the ship was found with a fire still burning in the galley and dinner untouched on the table. It wasn't true.", None,
  "medium shot of a ship's cabin table set for a meal, plates of food and cups of tea still steaming, chairs pushed back as if people had just stood up, an oil lamp, ghostly cold light, the steam lit deep red")
B("m_conan_doyle", "push", "Then, in eighteen eighty-four, a young doctor named Arthur Conan Doyle wrote a short story about the ship.", None,
  "medium shot from behind of a young Victorian man with a moustache writing at a cluttered desk by gaslight, a pen in his hand, books stacked around him, a window black with night, the lamp's glass deep red")
B("m_marie", "drift", "He changed the details and called her the Marie Celeste. He was not yet famous for Sherlock Holmes. But the story spread, and many readers took it as fact.", None,
  "wide shot of a crowded Victorian street in London fog, people in top hats and long coats gathered around a newspaper seller, gas lamps glowing, the paper held up seen only from its blank back, one lamp deep red")
B("m_myth_squid", "push", "Over the years came more. A giant squid that pulled the crew off the deck. Fake survivors who sold their stories.", None,
  "wide shot from below the waves of a dark sailing ship's hull silhouetted on the surface far above, long shadowy tentacles curling up through the murky water towards it, shafts of light, one tentacle edge deep red")
B("m_myth_triangle", "drift", "Some even blamed the Bermuda Triangle. The Mary Celeste was nowhere near it.", None,
  "extreme wide shot of a dark old sea chart spread on a table, unreadable faded markings, a brass divider standing on it, a candle melting beside it, the shadow of the divider stretched long, the candle flame deep red")

# ============================================================ Chapter 7: what really happened
CH("Chapter 7: What really happened?")
B("m_facts_back", "push", "So let's put the myths aside, and look only at the facts.", "swell",
  "close-up of a brass ship's lantern hanging from a hook in a dark cabin, swinging gently, its light sweeping across the wooden walls, black shadows sliding, the flame deep red")
B("m_pirates_no", "push", "Pirates? Pirates would have taken the cargo, the money, and the captain's things. Everything was still there.", None,
  "wide shot of a shadowy pirate-style sailing ship with black sails on a moonlit horizon, fading into mist like a ghost, the sea calm and silver, the moon's reflection deep red")
B("m_mutiny_no", "push", "A mutiny? There was no sign of a fight. Briggs was respected, and the crew had a good reputation.", None,
  "medium shot of a ship's quiet crew quarters, a chess board with pieces still standing on a sea chest, a folded blanket, a hanging lamp, everything peaceful, soft light, one chess piece deep red")
B("m_choose_leave", "push", "The cut ropes, the missing chronometer, the missing papers. All of it says the same thing. Captain Briggs chose to leave the ship. He took what he needed to navigate, and he left fast.", None,
  "medium shot from behind of {briggs} standing on a stormy deck at night, holding a wooden instrument box under one arm, looking down over the rail at a small boat in the waves, rain lashing, his lantern deep red")
B("m_why_leave", "drift", "But why would an experienced captain abandon a ship that was not sinking? And put his wife and his two-year-old daughter into a small open boat, in the middle of the Atlantic?", "heartbeat",
  "wide shot of a small open wooden boat crowded with dark shapes of people sitting low in it, tossed on enormous grey waves in the open ocean, the sky dark and wide, one shawl among them deep red")
B("m_theory_pump", "push", "One theory is the sounding rod. If the pumps failed, or the rod gave a false reading, Briggs may have believed the ship was filling with water, and about to go down.", None,
  "close-up of a hand-operated ship's water pump with its wooden handle, half taken apart, iron parts laid on the wet deck beside it, rain falling, grey light, one iron bolt deep red")
B("m_theory_waterspout", "drift", "Another is a waterspout. A tornado on the sea, passing right over the ship. It could explain the water inside, the torn sails, and the broken glass.", "rumble",
  "extreme wide shot of a giant dark waterspout twisting down from black storm clouds onto a churning grey sea, a tiny sailing ship close to its base, rain curtains and spray, a flash of lightning deep red")
B("m_theory_alcohol", "push", "But the theory many experts favour starts with the cargo.", None,
  "low-angle wide shot of rows of oak barrels in a pitch black ship's hold, a faint shimmering haze rising from them in a thin beam of light, the air heavy and still, the haze deep red")
B("m_nine_barrels", "push", "When the barrels were unloaded in Genoa, nine of them were found to be empty. Those nine were made of red oak, a more porous wood than the others.", "hit_soft",
  "close-up of a single oak barrel in a dim hold with dark wet seams, beads of liquid seeping slowly through the wood and dripping onto the floor, a thin beam of light across it, the drops deep red")
B("m_fumes", "push", "If alcohol had been leaking for weeks, the hold would have filled with fumes.", None,
  "wide shot of a ship's closed hold filled with a thick drifting haze, barrels barely visible through it, the air shimmering, a single crack of light from the hatch above cutting through, the light deep red")
B("m_bang", "push", "Opening the hatch, a spark, or a sudden rush of vapour, could cause a terrifying blast. A burst of flame and a bang loud enough to shake the whole ship.", "hit",
  "wide shot of a blinding burst of pale blue flame flashing out of an open hatch on a dark ship's deck at night, the shockwave shaking the sails, sailors thrown back in silhouette, the burst edged deep red")
B("m_sella", "drift", "In two thousand and six, a chemist at University College London, Andrea Sella, recreated that kind of explosion in a model of the hold.", None,
  "medium shot of a modern science laboratory, a scientist in a white coat seen from behind standing over a box-shaped wooden model of a ship's hold, safety glasses on the bench, cool blue light, one warning light deep red")
B("m_sella_result", "push", "The flash was frightening. But it passed so fast that it left no scorch marks, and nothing caught fire.", "swell",
  "close-up of a ghostly wave of pale blue flame rolling across the inside of a model box filled with small paper barrels, the paper untouched and unburnt, darkness around it, the flame's tip deep red")
B("m_the_plan", "drift", "So imagine it. A bang from the hold. Fumes. A captain with his wife and child aboard, sure the whole ship is about to explode.", "heartbeat",
  "medium shot of {briggs} at night on a heaving deck, shouting an order with one arm raised, sailors running past him in silhouette, smoke curling from an open hatch, his lantern deep red")
B("m_rope_tow", "push", "He orders everyone into the lifeboat. But he does not let the ship go. He ties the boat to the Mary Celeste with a long, strong rope, so they can wait at a safe distance and climb back aboard if nothing happens.", None,
  "wide shot from a low angle on the water of a small crowded lifeboat being towed at the end of a long rope behind a dark sailing ship, waves between them, the rope stretched taut, grey dusk, the rope deep red")
B("m_rope_snaps", "push", "Then the wind picks up. The ship surges forward. And the rope snaps.", "hit",
  "close-up of a thick rope stretched to breaking between a ship and the sea, its fibres bursting apart in a spray of water, waves crashing, the snapping fibres deep red")
B("m_ship_leaving", "drift", "Remember the main halyard, broken, trailing in the sea behind the ship.", "creak",
  "wide shot from a tiny lifeboat low on the waves of {mary} sailing away into the mist, her pale sails shrinking, a broken rope trailing in her wake, the people in the boat seen from behind, the ship's last lantern deep red")
B("m_watching", "drift", "The ten people in that little boat would have watched their ship sail away from them, empty, perfectly safe, and impossible to catch.", "swell",
  "extreme wide shot of a tiny lifeboat alone on an enormous grey ocean, a distant sailing ship vanishing on the horizon, rain curtains falling between them, the sky vast and dark, one tiny lantern in the boat deep red")
B("m_ocean_empty", "push", "Whatever happened to them next, the sea kept it. The lifeboat was never found.", "rumble",
  "extreme wide shot of an empty grey ocean under a low heavy sky, nothing on the water at all, long slow swells to the horizon, a single seabird gliding, one fleck of light on a wave deep red")

# ============================================================ Chapter 8: the curse
CH("Chapter 8: The curse of the Mary Celeste")
B("m_unwanted", "drift", "The Mary Celeste herself sailed on for years. But sailors called her cursed, and many refused to sail on her.", None,
  "wide shot of {mary} tied up alone at the end of a rotting wooden wharf in fog, her paint peeling, gulls on her yards, other ships far from her, the water black, one gull's beak deep red")
B("m_owners", "push", "She changed owners again and again, losing money every time.", None,
  "close-up of a stack of old coins and a pile of folded papers seen from their blank backs on a Victorian merchant's desk, a candle stub burning low, deep shadows, the candle flame deep red")
B("m_tuthill", "push", "In eighteen seventy-nine, one of her captains fell ill on a voyage and died, on the remote island of Saint Helena.", "heartbeat",
  "extreme wide shot of a lonely dark volcanic island rising out of the empty South Atlantic, steep cliffs, a tiny harbour and white houses, storm clouds, a sailing ship anchored small below, the lighthouse lamp deep red")
B("m_parker", "push", "Her last captain was a man named Gilman Parker. And he had a plan.", None,
  "medium portrait shot of {parker} in a dark coat and bowler hat on a ship's deck, three-quarter view, a sly calculating look, grey sky behind, his watch chain deep red")
B("m_fake_cargo", "push", "He loaded her with a cargo of almost worthless goods, insured it as if it were worth a fortune, and sailed for Haiti.", None,
  "wide shot of dock workers loading battered wooden crates and broken barrels into a ship's hold on a grey wharf, a man in a bowler hat watching with his hands behind his back, the crates' rope deep red")
B("m_reef", "push", "On January the third, eighteen eighty-five, he ran the Mary Celeste straight onto a coral reef. On purpose.", "hit",
  "wide shot of {mary} crashing onto a jagged coral reef in turquoise-grey Caribbean water, her bow ripping open, masts snapping forward, spray exploding, a dark storm sky, the splintering timber deep red")
B("m_wreck_reef", "drift", "Then he rowed ashore and tried to collect the insurance money.", None,
  "wide shot of the broken hull of a wooden ship stuck on a reef at sunset, waves washing through her ribs, a small rowing boat heading away towards a palm-lined shore, the sunset deep red")
B("m_fraud_caught", "push", "The insurers found out. Parker was put on trial in Boston for fraud. The jury could not agree.", "gavel",
  "wide shot of a crowded Victorian courtroom, a man in a dark coat standing at the dock seen from behind, a jury of men in suits on wooden benches, gaslight, the judge's red-bound book deep red")
B("m_parker_dies", "drift", "But he never sailed again. His career was ruined, and within months, Gilman Parker was dead.", "swell",
  "close-up of a bowler hat resting on an empty wooden chair in a bare dim room, a cold fireplace behind it, dust in a beam of grey window light, the hatband deep red")
B("m_curse", "push", "Every captain the ship ever had seemed to come to a bad end. The ship born unlucky had died unlucky.", "rumble",
  "extreme wide shot of a ghostly pale outline of a sailing ship standing on a dark sea in fog at night, translucent sails, no lights, no crew, the moon behind clouds, the moon's halo deep red")

# ============================================================ Chapter 9: the search and the ending
CH("Chapter 9: The search")
B("m_cussler", "drift", "In two thousand and one, a team led by the adventure writer Clive Cussler announced that they had found her wreck, on that reef off Haiti.", None,
  "wide shot of modern divers with lights swimming over the scattered remains of an old wooden shipwreck on a shallow coral reef, timbers half buried in sand, beams of sunlight from above, one diver's light deep red")
B("m_wood_test", "push", "But when scientists tested the wood, they found it came from trees that were still growing in the eighteen nineties. Years after the Mary Celeste was wrecked.", None,
  "close-up of a slice of old dark wood under a magnifying glass on a laboratory table, its tree rings clearly visible, a pair of tweezers beside it, cool light, one ring highlighted deep red")
B("m_not_her", "drift", "It was not her. The remains of the Mary Celeste, like her crew, have never been found.", "hit_soft",
  "wide shot of an empty stretch of reef under clear shallow water, nothing but sand, coral and drifting seaweed, light rippling across it, a lone fish passing, one coral branch deep red")

CH("Ending: The safest place")
B("m_end_ship", "push", "Think about how this story really ends.", None,
  "extreme wide shot of {mary} sailing alone and perfectly steady across a calm grey sea at dawn, every rope swaying, no one at the wheel, the first light on the horizon deep red")
B("m_end_safe", "push", "The Mary Celeste never sank. She was found floating, sound and steady, with food and water for six months on board.", None,
  "medium shot of {cabin} in soft dawn light, everything in its place, the melodeon, the bunk, a child's toy on the blanket, sunlight moving across the floor, the toy deep red")
B("m_end_twist", "push", "The one thing that killed those ten people was the decision to leave her.", "hit",
  "wide shot looking down from the stern of a sailing ship at a small empty wooden lifeboat drifting away on dark water, oars inside it, mist closing in, the oar handles deep red")
B("m_end_sophia", "drift", "Somewhere out there, in that grey water, are a sea captain who made the safest choice he could think of, his wife, his two-year-old daughter, and seven men who trusted him.", "swell",
  "extreme wide shot of an endless grey Atlantic at dusk seen from just above the waves, a single small wooden toy horse floating on the swell in the foreground, the horizon empty, the toy deep red")
B("m_end_question", "push", "What do you think happened on the Mary Celeste? Tell me in the comments. And if you want more of the darkest mysteries in history, subscribe to Crimson Nib.", "rumble",
  "extreme wide shot of {mary} fading into thick fog at night, her pale sails the last thing visible, the dark sea calm and silent, the faint glow of her stern lantern deep red")

# ------------------------------------------------------------------ write
HEADER = """TITLE: The Mary Celeste: The Ghost Ship That Sailed On Without Its Crew
PLATES: maryceleste
COVER: TEN PEOPLE VANISHED. | THE SHIP SAILED ON. | the Mary Celeste mystery
FORMAT: 16x9
STYLE: inkline
COLOUR: vivid
CAPTIONS: off
MUSIC: horror drone
SOUNDS: on
VOICE: narrator | eleven:Harrison Gale
PACE: 0.98
# The Mary Celeste - horror channel (Crimson Nib), INK look, about 17 minutes.
# One picture per sentence, painted by AI Cartoon Lab into plates\\maryceleste\\ (plates\\maryceleste.txt).
# Only the AI ink pictures are on screen ([hide] on every beat). A quiet dark drone behind the voice.
# RULES: nobody is ever shown dead or hurt; the little girl appears only as her toys and things;
# no text or numbers in any picture (the ship's name is never painted - stern, papers and slates are blank or edge-on).
# Myths are told as myths and corrected (no warm tea, no half-eaten breakfast, not the Bermuda Triangle).
# SOURCES: Wikipedia "Mary Celeste", "Dei Gratia (brigantine)", "Frederick Solly-Flood"; American Heritage, Feb 1981,
# "The Mystery of the Mary Celeste" (cabin contents, Astor House dinner 'may have'); maryceleste.net (nine red-oak barrels,
# main halyard broken and trailing); Andrea Sella's 2006 UCL experiment (pressure-wave flame, no scorch);
# NUMA / Clive Cussler 2001 find and the later dendrochronology (trees growing in 1894).
[scene room]
"""

PHEAD = """# Plates for scripts\\maryceleste.txt - The Mary Celeste, horror channel INK look.
# Painted with --look:ink. Shot first, then subject, setting, light source, atmosphere and one deep red accent.
# Say only what IS there (the painter ignores 'no').
# RULES: nobody dead or hurt on screen; the child only as her toys and things; NO TEXT OR NUMBERS AT ALL -
# the ship's name is never painted, sterns are plain, papers and slates are seen edge-on or from their blank backs,
# clocks only as empty boxes. No digits anywhere in these descriptions (the build script refuses them).
# CHARACTERS AND PLACES - written once, used in every picture, so they never change.
@briggs    = a calm serious Victorian sea captain in his late thirties with a full dark brown beard and short dark hair, in a dark navy wool captain's coat with brass buttons
@sarah     = a gentle young Victorian woman in her early thirties with dark brown hair pinned up in a low bun, in a long dark blue dress and a grey wool shawl
@morehouse = a broad-shouldered Victorian sea captain in his forties with a short greying beard and a dark peaked cap, in a heavy pea coat
@deveau    = a tall strong Victorian first mate in his thirties with a thick dark moustache, in a yellow oilskin coat and sou'wester hat
@solly     = a sharp-faced elderly Victorian lawyer with grey side-whiskers and a hooked nose
@parker    = a thin sly Victorian sea captain in his fifties with a grey goatee, in a dark frock coat and bowler hat
@mary      = a small two-masted wooden sailing brigantine with a dark hull, square sails on the front mast and a tall fore-and-aft sail on the rear mast, pale weathered canvas
@deigratia = a small two-masted wooden sailing brigantine with a pale grey hull and clean white sails
@cabin     = the captain's tiny wooden cabin on a Victorian sailing ship, a narrow bunk bed, a small table, a little reed organ against the wall, a round porthole and a hanging oil lamp
@gibraltar = the huge rock of Gibraltar towering over a harbour full of Victorian sailing ships and a small white town
@court     = a Victorian colonial courtroom with dark wood panelling, a raised judge's bench and tall arched windows
# One per line:  name | what the picture shows (in the order they appear)
"""

lines, n, chars = [], 0, 0
for kind, pay in BEATS:
    if kind == "chapter":
        lines.append("# ============================================ " + pay)
        continue
    plate, move, sfx, line = pay
    if sfx:
        lines.append("[sfx] " + sfx)
    lines.append("[plate %s]" % plate)
    lines.append("[hide]")
    lines.append("[move] " + move)
    lines.append("NARRATOR (neutral, idle): " + line)
    n += 1
    chars += len(line) + 1
os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "maryceleste.txt"), "w", encoding="utf-8", newline="\n").write(HEADER + "\n".join(lines) + "\n")
width = max(len(k) for k in ORDER) + 1
body = "\n".join("%s| %s" % (k.ljust(width), PLATES[k]) for k in ORDER)
open(os.path.join(OUT, "plates", "maryceleste.txt"), "w", encoding="utf-8", newline="\n").write(PHEAD + body + "\n")
used = {p[0] for k, p in BEATS if k == "beat"}
print("beats", n, "plates", len(ORDER), "unused", sorted(set(ORDER) - used), "chars", chars,
      "minutes ~%.1f" % (chars / 16033 * 19.6))
