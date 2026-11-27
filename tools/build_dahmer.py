# Builds scripts/dahmer.txt and plates/dahmer.txt from one list, so every line has its picture.
import re, sys, os

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
PLATES = {}      # name -> description (first definition wins)
ORDER = []
BEATS = []       # (kind, payload)


def P(name, desc):
    if name in PLATES:
        raise SystemExit("plate defined twice: " + name)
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
CH("Chapter 0: Cold open")
B("d_corner_night", "push", "At two in the morning on May twenty-seventh, nineteen ninety-one, three young women see a boy on a street corner in Milwaukee.", "rumble",
  "extreme wide shot of an empty city street corner at two in the morning, brown brick apartment buildings, a single sodium streetlight making a hard cone of light on the wet pavement, bare trees, deep black shadows, one deep red glow from a distant traffic light")
B("d_women_phone", "push", "He is barefoot. He is confused. He cannot speak English. And he is bleeding.", "heartbeat",
  "medium shot from behind of three young Black women in early nineties clothes standing close together on a dark sidewalk under a streetlight, one of them holding a payphone receiver to her ear, their shoulders tense, the night street empty beyond them, the receiver cord deep red")
B("d_police_lights", "push", "They call nine one one. Two police officers arrive.", "phone_ring",
  "wide low-angle shot of a 1991 police patrol car parked at a dark city curb, its roof lights throwing hard beams across the brick walls, wet pavement reflecting them, the street otherwise black, the flashing light deep red")
B("d_tall_man_approach", "push", "Then a tall, polite, blond man walks up and says the boy is his friend. That he is nineteen. That he has just had too much to drink.",
  None, "wide shot from behind of the silhouette of {jeffrey} walking calmly out of the darkness towards two police officers under a streetlight, his long shadow stretching ahead of him across the wet pavement, the officers seen from behind, one deep red glint on his glasses")
B("d_officers_walk", "drift", "The officers believe him. They walk the boy back to the man's apartment, and they leave him there.", "hit_soft",
  "wide shot from behind of two police officers in dark 1991 uniforms walking into the doorway of {oxford}, a tall thin man ahead of them holding the door, a small blanket-wrapped shape between them seen only as a dark bundle, harsh light from the lobby, the street black, the lobby light deep red")
B("d_door_213", "push", "The boy was fourteen years old.", "hit",
  "extreme close-up of a plain dark apartment door in a narrow dim hallway, a heavy deadbolt and a second lock above the handle, one bare bulb overhead, deep shadow on either side, the brass of the deadbolt deep red")
B("d_jeffrey_glasses", "push", "The man was Jeffrey Dahmer.", "swell",
  "extreme close-up in profile of {jeffrey} in near darkness, only the edge of his face and his large glasses caught by a thin line of cold light, his expression blank and calm, solid black shadow everywhere else, the reflection in his glasses deep red")
B("d_candles_row", "drift", "Before he was caught, he would take the lives of seventeen young men and boys.",
  None, "wide shot of a long row of seventeen small white candles burning on a dark wooden shelf in total darkness, their flames perfectly still, smoke rising in thin threads, the nearest flame deep red")
B("d_warning_bell", "push", "And this is what makes his story so frightening. Again and again, someone saw something. Someone warned. And again and again, nobody stopped him.", "rumble",
  "low-angle wide shot of a row of dark windows in {oxford} at night, in one lit window the silhouette of a woman standing and watching the street below, the rest of the building black, one window deep red")
B("d_title_street", "pull", "This is the story of the warnings everyone ignored.", "hit",
  "extreme wide shot of {oxford} alone at night on its empty street, every window dark except one on the second floor glowing faintly, bare trees clawing at a starless sky, fog on the pavement, the one window deep red")

# ============================================================ Chapter 1: the boy from Bath
CH("Chapter 1: The boy from Bath, Ohio")
B("d_milwaukee_1960", "drift", "Jeffrey Lionel Dahmer was born in Milwaukee, Wisconsin, on May twenty-first, nineteen sixty.",
  None, "extreme wide shot of an industrial American city skyline at dawn in 1960, factory chimneys and church steeples along a grey lake shore, smoke drifting, low heavy clouds, one deep red sun low on the horizon")
B("d_parents_kitchen", "push", "His father, Lionel, was a chemistry student. His mother, Joyce, was often ill and anxious. The house was full of arguments.",
  None, "medium shot of a small 1960s kitchen at night, a man with dark hair and square glasses and a woman with a tight dark bob seen in silhouette arguing on either side of the table, a single hanging lamp swinging slightly, long shadows, the lampshade deep red")
B("d_hospital_crib", "push", "When he was four, he had surgery for a double hernia. His family later said he was never quite the same afterwards. Quieter. More withdrawn.",
  None, "medium shot of an empty metal hospital cot in a bare 1960s hospital ward at night, a small stuffed toy dog left on the pillow, cold moonlight through tall windows, deep shadows, the toy's collar deep red")
B("d_bath_house", "drift", "In nineteen sixty-eight, the family moved to Bath, Ohio, a quiet, wealthy town of woods and winding roads.",
  None, "extreme wide shot of {bath_house} at dusk in autumn, tall dark trees crowding around it, a long gravel driveway, one lit window, mist rising in the woods below, the lit window deep red")
B("d_woods_path", "push", "Young Jeff spent hours alone in those woods.", "swell",
  "wide shot of a narrow footpath disappearing into a dense dark forest in late autumn, bare branches knotted overhead, fallen leaves, a thin pale light between the trunks, total stillness, one deep red leaf on the path")
B("d_jars_shelf", "push", "He began collecting insects. Then animal bones. He kept them in jars in a shed behind the house.",
  None, "close-up of a dusty wooden shelf in a dark garden shed lined with old glass jars holding pale small animal bones and dried beetles, a thin shaft of light through a gap in the planks, cobwebs, one jar lid deep red")
B("d_father_chemistry", "push", "His father later wrote that he once showed his son how to bleach and clean animal bones. He thought it was a boy's interest in science.",
  None, "medium shot from behind of {lionel} standing at a workbench in a dim garage, a bowl and old glass bottles in front of him, a single bare bulb above, a thin young figure in silhouette watching from the doorway, the bulb's glow deep red")
B("d_school_hallway", "drift", "At school he was the class clown. But the jokes hid something.",
  None, "wide shot of an empty 1970s high school hallway after dark, rows of lockers, a waxed floor reflecting the exit light, deep shadows at both ends, a single deep red light over the far door")
B("d_bottle_locker", "push", "By fourteen, he was drinking every day. Beer and spirits, even during class.", "clock_tick",
  "close-up of an open metal school locker in shadow, a plain unmarked bottle half hidden behind a jacket, a thin slice of light across the shelf, the bottle glass deep red")
B("d_empty_house", "push", "In nineteen seventy-eight, his parents' marriage fell apart. His mother left with his younger brother, David.",
  None, "wide shot of a bare living room in {bath_house} emptied of furniture, pale rectangles on the walls where pictures used to hang, one chair left in the middle, grey daylight through dirty windows, the chair deep red")
B("d_alone_house", "drift", "For a time that summer, the eighteen-year-old was living in the family house almost alone.",
  None, "wide shot of {bath_house} at night from the dark woods, every window black except one small window at the back, the long empty driveway, fog creeping across the lawn, the one window deep red")

# ============================================================ Chapter 2: the first one
CH("Chapter 2: The first one")
B("d_country_road", "push", "On June eighteenth, nineteen seventy-eight, three weeks after his high school graduation, he picked up a hitchhiker.", "car_arrive",
  "wide shot of a lonely two-lane country road in Ohio at dusk in summer, an old dark sedan slowing on the gravel shoulder, the silhouette of a young man with his thumb out, tall grass and dark trees, the car's tail lights deep red")
B("d_hicks_boots", "drift", "Steven Hicks was eighteen. He was on his way to a rock concert.",
  None, "close-up of a pair of worn canvas sneakers and a rolled-up denim jacket lying on a gravel roadside in the last evening light, long grass bending, a cassette tape beside them, the jacket's patch deep red")
B("d_basement_door", "push", "Dahmer invited him back to the house for a few beers. When Steven wanted to leave, Dahmer did not let him go.", "hit",
  "close-up of a basement door standing half open at the top of dark stairs in {bath_house}, a single bulb on inside throwing a hard wedge of light onto the floor, the rest of the hallway black, the edge of the light deep red")
B("d_woods_ground", "push", "He killed Steven Hicks, and hid what was left of him in the woods behind the house.", "rumble",
  "wide shot of the dark woods behind {bath_house} at night, disturbed earth under a tangle of roots, a shovel leaning against a tree, moonlight in thin broken beams, the shovel handle deep red")
B("d_missing_poster_wall", "drift", "Steven's family searched for him for thirteen years. They never knew what had happened to him until Dahmer himself told police.",
  None, "medium shot of an empty kitchen table in a modest house at night, a single plate set out with no one to eat from it, a telephone waiting beside it, a lamp in the window, the lamp deep red")
B("d_quiet_years", "push", "After that first time, Dahmer said, he tried to stop. For nine years, as far as anyone knows, he did not kill again.", "clock_tick",
  "close-up of an old wall clock in a dark empty room, a plain white face marked only with twelve short black bars, its hands blurred with motion as if years were passing, dust in the air, the pendulum deep red")

# ============================================================ Chapter 3: running
CH("Chapter 3: Running")
B("d_university", "drift", "That autumn he went to Ohio State University. He drank so much that he lasted a single term.",
  None, "wide shot of an empty college dormitory room in the late seventies, an unmade bed, empty bottles lined along the window ledge catching the grey morning light, a bare desk, the bottle glass deep red")
B("d_army_barracks", "push", "His father pushed him to join the army. In nineteen seventy-nine he enlisted, trained as a combat medic, and was sent to West Germany.",
  None, "wide shot of a long row of army barracks in West Germany in winter, snow on the rooftops, soldiers' silhouettes marching in the distance, grey low sky, one lit doorway deep red")
B("d_army_discharge", "push", "The drinking followed him there. In nineteen eighty-one, the army sent him home early, unfit for service.",
  None, "medium shot from behind of {teen_jeffrey} in an army uniform walking alone down a long empty barracks corridor carrying a duffel bag, cold light from high windows, deep shadow, the duffel's strap deep red")
B("d_miami", "drift", "He drifted to Miami Beach for a few months. Then he came back to Ohio, and was arrested for being drunk and disorderly.",
  None, "wide shot of a shabby beach motel at night in 1981, palm trees black against a purple sky, a flickering neon tube bent into an abstract wave, an empty pool, the neon glow deep red")
B("d_grandma_house", "push", "At the end of nineteen eighty-one, his father sent him to live with his grandmother, Catherine, in West Allis, just outside Milwaukee.",
  None, "wide shot of {grandma_house} on a snowy winter afternoon, bare maple trees, a neat path shoveled to the door, warm light in the front window, a deep red front door")
B("d_grandma_church", "drift", "She was kind and religious. She took him to church. For a while, it seemed to help.",
  None, "medium shot from behind of {grandma} and {jeffrey} sitting side by side in a wooden church pew, soft light through a tall stained window, the other pews empty, dust in the air, a deep red hymn book on the pew")
B("d_state_fair", "push", "It did not last. In nineteen eighty-two he was arrested for exposing himself at the state fair. He was fined fifty dollars.", "hit_soft",
  "wide shot of an empty fairground at night after closing, a dark ferris wheel against the sky, scattered paper cups, a single police car's lights sweeping across the empty midway, the light deep red")
B("d_river_path", "push", "In nineteen eighty-six he was arrested again, for lewd behaviour in a public park.", "hit_soft",
  "wide shot of an empty riverside path in a city park at dusk, a low railing, dark water, bare trees reflected in it, a streetlamp just coming on, the lamp glow deep red")
B("d_probation_desk", "push", "The charge was reduced to disorderly conduct. He got a year of probation and was told to see a counsellor.", "gavel",
  "medium shot of a judge's bench in a small 1980s courtroom seen from low down, the bench empty, a gavel resting on it, cold overhead light, deep shadow, the gavel deep red")
B("d_first_warning", "pull", "It was the first warning on a public record. Nobody put it together with anything else.", "rumble",
  "high-angle shot of a single thin paper file lying alone on a huge empty wooden desk in a dark office, the lamp beside it switched off, grey light from the window, the file's clip deep red")

# ============================================================ Chapter 4: the chocolate factory
CH("Chapter 4: Nights at the chocolate factory")
B("d_factory_night", "drift", "By then he had a job on the night shift at the Ambrosia Chocolate factory in Milwaukee. Eleven at night to seven in the morning, six nights a week.", "clock_tick",
  "extreme wide shot of {factory} at night, steam rising from vents into the black sky, a few lit windows, wet cobbled street in front, the steam lit deep red from below")
B("d_factory_vats", "push", "Co-workers remembered him as quiet. Polite. A loner who kept to himself.",
  None, "wide shot of the inside of a huge dim chocolate factory at night, giant steel mixing vats in rows, pipes overhead, one lone worker in white overalls seen from behind in the distance, the glow of a gauge deep red")
B("d_bars_night", "push", "When the shift ended, he went to the bars.",
  None, "wide shot of a dark city street in the late eighties with several bar doorways spilling warm light onto the wet pavement, silhouettes of men standing and smoking, a glowing neon tube bent into an abstract curve, the neon deep red")
B("d_ambassador_hotel", "push", "In the autumn of nineteen eighty-seven, he met a young man named Steven Tuomi at a bar, and took him to a room at the Ambassador Hotel.",
  None, "wide shot of the grand old front of a 1920s city hotel at night, tall arched windows, a canopy over the entrance, the street empty, one high window lit, the lit window deep red")
B("d_hotel_room", "push", "Dahmer said that when he woke up the next morning, Steven Tuomi was dead, and he had no memory of what he had done.", "hit",
  "medium shot of a hotel room at dawn, two single beds, one of them empty and neatly made, heavy curtains letting in a thin blade of grey light, a tipped-over glass on the nightstand, the curtain edge deep red")
B("d_suitcase", "push", "He left the hotel with a large suitcase. Steven Tuomi's remains were never found.", "rumble",
  "close-up of a large old hard suitcase standing alone on a hotel corridor carpet, the long corridor stretching into darkness behind it, dim wall lamps, the suitcase handle deep red")
B("d_spiral", "pull", "After nine years, something had broken open. Now it happened again and again.", "swell",
  "top-down view of a dark spiral staircase descending into blackness, the handrail curling down and down, a single light far below, ink cross-hatching dense at the bottom, the light below deep red")
B("d_bus_stop_night", "push", "James Doxtator was fourteen. He was approached at a bus stop in January nineteen eighty-eight.",
  None, "wide shot of an empty city bus stop shelter at night in winter, snow falling through the glow of a streetlight, a bench with no one on it, the street empty in both directions, the bench deep red")
B("d_grandma_cellar", "push", "Richard Guerrero disappeared in March nineteen eighty-eight, after meeting Dahmer outside a bar.",
  None, "wide shot of a dark cellar with a low ceiling, stone walls, a single bulb hanging on a cord, old boxes and jars on shelves, deep shadows in every corner, the bulb's glow deep red")
B("d_polaroid_camera", "push", "His method was almost always the same. He offered young men money to come home with him and pose for photographs.", "hit_soft",
  "close-up of an old instant camera lying on a dark wooden table under a single lamp, a stack of blank white photo cards beside it, the rest of the room in total black, the camera's button deep red")
B("d_drink_glass", "push", "Then he gave them a drink laced with sleeping pills.", "heartbeat",
  "extreme close-up of a glass of dark drink on a kitchen counter at night, a few white pills dissolving and sinking in it, tiny bubbles rising, hard light from above, the drink's surface deep red")
B("d_flowers_hospital", "drift", "One young man, Ronald Flowers, woke up in a hospital with no memory of how he got there. He told police he had been drugged. Nothing came of it.",
  None, "medium shot of a man seen from behind sitting on the edge of a hospital bed in a pale gown, head in his hands, grey dawn light through blinds, an empty corridor beyond the open door, a deep red call button on the wall")
B("d_grandma_smell", "push", "At his grandmother's house, there were strange smells and late-night visitors. In September nineteen eighty-eight, she asked him to move out.",
  None, "medium shot from behind of {grandma} standing at the top of the cellar stairs holding a flashlight, looking down into the dark, the beam cutting through dust, her hand on the rail, the beam's glow deep red")

# ============================================================ Chapter 5: the second warning
CH("Chapter 5: The second warning")
B("d_apartment_24th", "push", "He moved into an apartment in Milwaukee. The very next day, he lured a thirteen-year-old boy there with the promise of money for photographs.",
  None, "wide shot of a narrow brick apartment building on a run-down Milwaukee street in 1988, bare trees, a cracked sidewalk, grey afternoon light, one window with a drawn blind, the blind deep red")
B("d_boy_escape_street", "push", "The boy got away, and told his family. Dahmer was arrested, and convicted of assaulting him.", "hit",
  "wide shot of a police car parked outside a small house at night, the front door open with warm light spilling out, a family's silhouettes gathered in the doorway, the police light deep red")
B("d_family_door", "drift", "Remember this family. The boy's surname was Sinthasomphone. They were refugees from Laos, and they had a younger son.", "swell",
  "medium shot of a small modest front porch at dusk, several pairs of shoes lined neatly by the door, a potted plant, warm light behind a curtained window, the door deep red")
B("d_boyle_court", "push", "In May nineteen eighty-nine, a judge sentenced him to one year in a work-release centre and five years of probation.", "gavel",
  "wide shot of a 1980s courtroom seen from the back, a judge in a black robe at the bench, a tall thin blond man standing before him from behind in a suit, the gallery nearly empty, the gavel deep red")
B("d_lionel_letter", "push", "Before his son was released, Lionel Dahmer wrote to the judge. He said he had reservations about Jeff's chances once he was back on the streets.",
  None, "close-up of a man's hand writing a letter with a fountain pen at a desk at night, the lines on the page soft and out of focus, a lamp casting a warm pool of light, the pen deep red")
B("d_released_gate", "push", "The judge let him out anyway, two months early, in the spring of nineteen ninety.", "hit_soft",
  "medium shot from behind of {jeffrey} walking out through an open metal gate of a correctional centre into a grey spring morning, his shadow long on the wet asphalt, the gate deep red")
B("d_anthony_sears", "drift", "What no one knew was that while he waited for sentencing, he had already taken another life. Anthony Sears, twenty-four, an aspiring model.",
  None, "wide shot of an empty nightclub dance floor after closing, chairs stacked on tables, a mirror ball hanging still, one spotlight left on over an empty spot on the floor, the spotlight deep red")

# ============================================================ Chapter 6: apartment 213
CH("Chapter 6: Apartment two one three")
B("d_oxford_day", "push", "On May fourteenth, nineteen ninety, Dahmer moved into the Oxford Apartments, at nine twenty-four North twenty-fifth Street.",
  None, "wide shot of {oxford} on a grey afternoon, cars parked along the curb, bare trees, a few people passing in the distance from behind, the main entrance deep red")
B("d_apt_interior", "push", "Apartment two one three. One bedroom. Three hundred dollars a month.",
  None, "wide shot of {apt} in the evening, a lamp on a side table, blinds closed, a large fish tank glowing in the corner, everything neat and bare, the fish tank's glow deep red")
B("d_fish_tank", "drift", "He kept a fish tank. He kept the place tidy. He installed extra locks, and a hidden camera by the door.",
  None, "close-up of a large home aquarium glowing in a dark room, small fish drifting among plastic weeds, bubbles rising, the reflection of a tall figure faint in the glass, one fish deep red")
B("d_neighbor_hall", "push", "His neighbours noticed a terrible smell coming from his apartment. When they asked about it, he said his freezer had broken and the meat had gone bad.", "hit_soft",
  "medium shot of a narrow apartment hallway at night, a woman seen from behind standing near a closed door, one hand raised to cover her nose, a single ceiling light flickering, the door handle deep red")
B("d_sounds_night", "push", "Some said they heard a power saw at night. And falls. And cries.", "heartbeat",
  "close-up of a woman's hand pressed flat against a thin apartment wall in the dark, her fingers tense, a line of light from under a door, the rest of the room black, her wedding ring deep red")
B("d_victims_list_1", "drift", "In the fourteen months he lived there, twelve more young men disappeared.", "clock_tick",
  "wide shot of a dark wall in a bus station at night covered in rows of blank white sheets of paper pinned up and fluttering slightly, a single overhead light, an empty bench below, one sheet deep red")
B("d_bus_station_man", "push", "Raymond Smith, thirty-two. Edward Smith, twenty-seven. Ernest Miller, twenty-two. David Thomas, twenty-two.",
  None, "wide shot of an empty city bus station waiting hall at night, long rows of plastic seats, a clock face with plain bars high on the wall, fluorescent light flickering, the floor wet and shining, one seat deep red")
B("d_marquette_stop", "push", "Curtis Straughter, seventeen. Errol Lindsey, nineteen. Tony Hughes, thirty-one. Tony was deaf, and loved to dance.",
  None, "wide shot of a city street corner at night near a university, a bus stop bench under a streetlight, snow on the ground, a single set of footprints leading away into darkness, the bench deep red")
B("d_victims_faces", "drift", "Almost all of them were young gay men of colour. Many were poor. Some were not reported missing for weeks.", "swell",
  "wide shot of a crowd of young men seen from behind walking away down a long dark city street at night, their silhouettes fading into fog one by one, streetlights overhead, one streetlight deep red")
B("d_mothers_calls", "push", "When their families called the police, they were often told that adult men go missing all the time.", "phone_ring",
  "medium shot of a woman seen from behind sitting at a kitchen table late at night, a telephone receiver pressed to her ear, her other hand clenched on the table, a single lamp, the lamp's shade deep red")
B("d_chester_office", "push", "All this time, Dahmer was on probation. His probation officer met him regularly, and helped him get treatment for his drinking.",
  None, "medium shot of a small cluttered government office in 1990, a probation officer seen from behind at her desk facing a tall thin blond man sitting opposite, filing cabinets, harsh fluorescent light, a deep red coffee mug")
B("d_home_visit_waived", "push", "Because of her workload, and the neighbourhood, she was allowed to skip the usual visits to his home.", "hit_soft",
  "close-up of a heavy apartment door with three locks seen from the dark hallway, a thin line of light under the door, no one outside it, a deep red glow in the keyhole")
B("d_never_inside", "pull", "So no one from the state ever stepped inside apartment two one three.", "rumble",
  "wide shot from inside {apt} looking at the locked front door from across the dark room, the chain on, a chair wedged under the handle, a faint light from the fish tank, the chain deep red")

# ============================================================ Chapter 7: the night of May 27
CH("Chapter 7: The night of May 27")
B("d_konerak_street", "push", "On May twenty-sixth, nineteen ninety-one, Dahmer met a boy on Wisconsin Avenue and offered him money to pose for photographs.",
  None, "wide shot of a busy city avenue on a warm spring afternoon in 1991, shop awnings, parked cars, people walking in the distance seen from behind, bright sun and hard shadows, one car deep red")
B("d_konerak_brother", "drift", "The boy's name was Konerak Sinthasomphone. He was fourteen.", "swell",
  "close-up of a single small white candle burning on a dark windowsill at night, a folded school jacket beside it, rain on the window glass behind, the flame deep red")
B("d_same_family", "push", "He was the younger brother of the boy Dahmer had assaulted three years earlier.", "hit",
  "medium shot of the same small modest front porch at night, two pairs of boys' sneakers side by side by the door, a single porch light, the street dark, the porch light deep red")
B("d_dahmer_bar", "push", "In the apartment, Dahmer drugged him. Then, late that night, he left the boy there and went out to a bar.",
  None, "medium shot from behind of {jeffrey} sitting alone at the end of a dim bar, a beer in front of him, other drinkers blurred in the dark, a clock with plain bars above the bar, the beer's glow deep red")
B("d_corner_found", "push", "When he walked back at around two in the morning, the boy was out on the street.", "heartbeat",
  "wide shot of the street corner at night under a streetlight, three young women seen from behind gathered around a small figure hidden by their bodies, one of them waving at a passing car, wet pavement, the streetlight deep red")
B("d_women_call", "push", "The young women who found him were Sandra Smith, Nicole Childress and Tina Spivey. They had called nine one one.", "phone_ring",
  "close-up of a young woman's hand gripping a payphone receiver at night, the metal cord taut, rain drops on the steel box, the street blurred behind, her nails deep red")
B("d_officers_arrive", "push", "Officers John Balcerzak and Joseph Gabrish arrived. So did a fire crew, who wrapped the boy in a blanket.", "car_arrive",
  "wide shot of the street corner lit by a police car and a fire truck at night, two police officers and firemen seen from behind standing in a loose circle, one fireman holding a blanket, lights sweeping the brick walls, the lights deep red")
B("d_dahmer_talks", "push", "Dahmer walked up, calm and reasonable. He said the boy was his nineteen-year-old boyfriend, that they had been drinking, and that this happened sometimes.",
  None, "medium shot from behind of two police officers listening to {jeffrey}, who stands facing them with his hands open and relaxed, his face in soft shadow, a streetlight behind him, the officers' radio light deep red")
B("d_women_protest", "push", "The women protested. They said the boy was a child. That he was bleeding. That he did not want to go with this man.", "heartbeat",
  "medium shot from behind of three young women standing together on the sidewalk facing a police officer, one of them pointing firmly, their bodies tense, the officer's back to us, cold streetlight, her pointing hand's bracelet deep red")
B("d_butt_out", "hit", "According to them, one officer told them to butt out, and to shut up.", "hit",
  "close-up from behind of a police officer's shoulder and cap in the foreground, turning away, the blurred faces of the young women behind him in the dark, the badge edge deep red")
B("d_fire_leave", "push", "The police sent the fire crew away.", "car_leave",
  "wide shot of a fire truck pulling away down a dark city street at night, its lights fading into the distance, the empty corner left behind under one streetlight, the tail lights deep red")
B("d_walk_upstairs", "push", "Three officers walked Dahmer and the boy back to apartment two one three.",
  None, "low-angle shot of a narrow dim apartment stairwell, the backs of police officers climbing the stairs in single file with a tall thin man leading them, a bare bulb above, the stair rail deep red")
B("d_smell_room", "push", "Inside, there was a strong smell. Later, it was learned that the body of Tony Hughes was lying in the bedroom at that moment.", "rumble",
  "wide shot of {apt} at night seen from the doorway, a police officer's silhouette standing in the middle of the room, the bedroom door slightly open onto total blackness, flies drifting in the lamplight, the gap in the bedroom door deep red")
B("d_polaroids_couch", "push", "Dahmer showed the officers photographs of the boy, to prove they were a couple. The officers did not search the bedroom.",
  None, "close-up of a police officer's hand holding a small instant photo card turned face-down, only its blank white back visible, a worn couch behind, lamp light, the officer's cuff deep red")
B("d_officers_leave", "pull", "They left. On their radio, they joked about reuniting the lovers.", "hit",
  "wide shot of two police officers walking away from {oxford} towards their patrol car at night, seen from behind, relaxed, the building's second-floor window lit behind them, the patrol car's light deep red")
B("d_after_they_left", "push", "Konerak did not survive the night.", "hit",
  "extreme close-up of an apartment door closing, the deadbolt sliding into place, a thin line of hallway light disappearing, darkness swallowing the frame, the bolt deep red")
B("d_glenda_window", "push", "Glenda Cleveland, the mother of Sandra Smith, did not let it go. She called the police herself, again and again, asking whether the boy was all right.", "phone_ring",
  "medium shot of a middle-aged Black woman seen from behind standing at her apartment window at night, a telephone receiver at her ear, looking down at the street, lamp light behind her, the telephone cord deep red")
B("d_glenda_reply", "push", "She was told everything had been taken care of.", "clock_tick",
  "close-up of a telephone receiver resting back in its cradle on a small table at night, a lamp, a thick book with a plain blank black cover beside it, the room silent, the cradle deep red")

# ============================================================ Chapter 8: the last summer
CH("Chapter 8: The last summer")
B("d_chicago_station", "drift", "After that night, he no longer seemed to fear anything.", "swell",
  "extreme wide shot of a huge city bus terminal at night, rows of buses with their lights on, a lone tall figure seen from behind walking through the empty concourse, echoing space, one bus light deep red")
B("d_matt_turner", "push", "Matt Turner, twenty, was met at a Chicago bus station at the end of June.",
  None, "wide shot of a long intercity bus pulling out of a Chicago terminal at night, rain on the windows, the city lights smeared behind, the tail lights deep red")
B("d_jeremiah", "push", "Jeremiah Weinberger, from Chicago, in early July.",
  None, "wide shot of a quiet Chicago street at night in summer, warm light from a bar doorway, a young man's silhouette seen from behind walking away under the elevated train tracks, the doorway glow deep red")
B("d_oliver_lacy", "push", "Oliver Lacy, twenty-four. He had a young son.",
  None, "close-up of a small child's baseball glove lying on a porch step at dusk, a man's worn cap beside it, soft evening light, the stitching on the glove deep red")
B("d_joseph_bradehoft", "push", "Joseph Bradehoft, twenty-five, a father of three.",
  None, "close-up of three small toothbrushes in a cup on a bathroom shelf at night, a man's razor beside them, cold light from a single bulb, one toothbrush deep red")
B("d_fired_factory", "push", "In the middle of July, he was fired from the chocolate factory for missing work.", "hit_soft",
  "medium shot from behind of {jeffrey} walking alone out of the gates of {factory} in the early morning, the gates closing behind him, steam rising, the gate deep red")
B("d_chester_last", "push", "Three days later, he told his probation officer that losing his job would be a good reason to kill himself. She had no idea what was in his apartment.",
  None, "close-up of a probation officer's hands folded on a desk across from a tall thin man's hands, which rest on his knees, the office lit by harsh fluorescent light, a deep red pen on the desk")
B("d_freezer", "push", "By then, apartment two one three had a new freezer, and a large blue barrel in the bedroom.", "rumble",
  "medium shot of a dark corner of a small bedroom, a large plastic barrel with a tight lid standing beside a chest freezer, a fly on the lid, a thin line of light from the door, the freezer's power light deep red")

# ============================================================ Chapter 9: Tracy Edwards
CH("Chapter 9: The one who got away")
B("d_mall", "drift", "On the evening of July twenty-second, nineteen ninety-one, Dahmer approached three men at the Grand Avenue Mall.",
  None, "wide shot of a busy downtown shopping mall in 1991, a glass atrium, escalators, people seen from behind, warm evening light through the glass roof, one shop's glow deep red")
B("d_tracy_walk", "push", "Only one agreed to come back with him. His name was Tracy Edwards. He was thirty-two.",
  None, "wide shot from behind of two men walking side by side down a city street at dusk, one tall and thin with blond hair, the other shorter and broad-shouldered, their shadows long, the street lights coming on, a traffic light deep red")
B("d_tracy_smell", "push", "Inside the apartment, Edwards noticed a horrible smell, and boxes of chemicals on the floor.", "heartbeat",
  "wide shot of {apt} at dusk, a man seen from behind standing just inside the door, looking at the room, plain unmarked boxes stacked against the wall, the fish tank glowing, the fish tank's glow deep red")
B("d_handcuff", "hit", "Then Dahmer snapped a handcuff onto his wrist.", "hit",
  "extreme close-up of a steel handcuff snapping shut around a man's wrist, the other cuff hanging open and swinging, hard lamp light, deep black background, the steel edge deep red")
B("d_knife_bedroom", "push", "He brought out a large knife. In the bedroom, he calmly told Edwards that he was going to kill him.", "heartbeat",
  "close-up of a large knife lying on a dark bedside table in a dim bedroom, a lamp on the floor casting long shadows up the wall, the edge of a bed, the knife's handle deep red")
B("d_tracy_talking", "push", "For hours, Edwards talked to him. He pretended to be his friend. He waited.", "clock_tick",
  "medium shot of two men seen from behind sitting on the edge of a bed in a dark bedroom, one with a handcuff dangling from his wrist, the other rocking slightly, a television glowing blue in front of them, the television glow deep red")
B("d_punch_run", "hit", "Then, in a moment when Dahmer's attention slipped, Edwards hit him, got to the door, and ran.", "hit",
  "wide shot of an apartment building stairwell at night, a man seen from behind running down the stairs three at a time, one hand with a handcuff swinging from the wrist, a bare bulb above, motion streaks, the handcuff deep red")
B("d_flag_police", "push", "Out on the street, with the handcuff still hanging from his wrist, he flagged down a police car.", "car_arrive",
  "wide shot of a man seen from behind standing in the middle of a dark street waving both arms at an approaching police car, its headlights blazing, a handcuff hanging from one wrist, the car's roof light deep red")
B("d_officers_213", "push", "Officers Robert Rauth and Rolf Mueller went back with him to apartment two one three to find the key.",
  None, "low-angle shot of two police officers and a man climbing the dim stairwell of {oxford}, seen from behind, one officer's hand resting on his holster, a bare bulb above, the stair rail deep red")
B("d_dahmer_door_calm", "push", "Dahmer opened the door, calm, and invited them in.", "hit_soft",
  "medium shot from the hallway of an apartment door opening, a tall thin blond man in a plain shirt standing in the doorway seen in silhouette against the lamp-lit room, the officers' shoulders in the foreground, the lamp deep red")
B("d_drawer_open", "push", "Officer Mueller went to the bedroom for the key. In an open drawer, he found dozens of photographs.", "swell",
  "close-up of an open dresser drawer in a dark bedroom full of a loose pile of small instant photo cards, every card turned face-down so only their blank white backs show, a flashlight beam across them, the flashlight's glow deep red")
B("d_these_are_real", "hit", "He showed them to his partner and said: these are for real.", "hit",
  "extreme close-up of a police officer's face in profile in the dark, his eyes wide, lit only by the beam of a flashlight from below, sweat on his temple, the flashlight's glow deep red")
B("d_struggle", "push", "Dahmer fought them. They forced him to the floor and handcuffed him.", "hit",
  "wide shot of a dark cramped apartment living room, two police officers seen from behind pinning a man to the floor, a lamp knocked over and throwing its light sideways across the ceiling, the lamp deep red")
B("d_fridge_door", "hit", "Then Officer Mueller opened the refrigerator.", "hit",
  "extreme close-up of an old refrigerator door handle in a dark kitchen, a hand reaching for it, the seam of the door leaking a thin line of cold white light, total black around it, the handle deep red")
B("d_fridge_light", "push", "What he found there, and in the freezer, the closet, and the blue barrel, would shock the world.", "rumble",
  "wide shot of a dark small kitchen seen from the doorway, the refrigerator standing open, its cold light spilling across the floor and the silhouette of a police officer stepping backwards, the inside of the fridge a blinding white glow, the edge of the glow deep red")
B("d_dahmer_floor", "push", "Pinned to the floor, Dahmer said quietly: for what I did, I should be dead.", "swell",
  "extreme close-up of {jeffrey} lying on a dark floor, his cheek pressed against the boards, his glasses knocked crooked, his eyes open and empty, a police officer's hand on his shoulder, the lens glint deep red")
B("d_crime_scene_street", "drift", "By morning, the street outside the Oxford Apartments was full of police vans, reporters and people in shock.",
  None, "extreme wide shot of the street outside {oxford} at dawn crowded with police vans, reporters' cameras on tripods and onlookers seen from behind held back by a rope, grey light, the building looming above, one van light deep red")
B("d_hazmat", "push", "Investigators came out wearing protective suits. The medical examiner said it was more like taking apart someone's museum than a crime scene.",
  None, "wide shot of investigators in full white protective suits and masks carrying a large sealed barrel out of the doorway of {oxford} in grey morning light, onlookers blurred behind, the barrel's lid deep red")

# ============================================================ Chapter 10: the confession
CH("Chapter 10: The confession")
B("d_interview_room", "push", "Dahmer did not ask for a lawyer. He started talking, and he did not stop.",
  None, "wide shot of a small bare police interview room at night, a metal table, two chairs, a tall thin blond man sitting alone with his hands folded, a detective seen from behind leaning in the doorway, a single hanging light, the ashtray deep red")
B("d_detective_kennedy", "push", "Over about two weeks, detectives Patrick Kennedy and Dennis Murphy interviewed him for more than sixty hours.", "clock_tick",
  "medium shot from behind of two detectives in shirt sleeves sitting across a metal table from {jeffrey}, cigarette smoke curling in the light of a single lamp, a tape recorder on the table, the recorder's light deep red")
B("d_confession_pages", "push", "The result was a confession of one hundred and seventy-eight pages.",
  None, "close-up of a very thick stack of paper on a metal table, the top page soft and out of focus, a pen lying across it, cigarette smoke drifting through the lamp light, the pen deep red")
B("d_he_said_horror", "push", "He said: I have created this horror, and it only makes sense I do everything to put an end to it.", "swell",
  "extreme close-up in profile of {jeffrey} in a dark room, his head slightly bowed, lamp light on the edge of his glasses, his face calm and exhausted, the lamp's reflection deep red")
B("d_ohio_woods_search", "push", "He even led investigators back to the woods in Ohio, where fragments of Steven Hicks were finally found, thirteen years later.",
  None, "wide shot of investigators in dark jackets searching a wooded hillside in Ohio in autumn, sieves and shovels, yellow leaves falling, a police car on the gravel road above, one leaf deep red")
B("d_city_outrage", "push", "Milwaukee exploded in anger. Most of his victims had been Black, Asian or Latino. Many were gay. People asked if the police would have acted faster if they had been white.", "rumble",
  "extreme wide shot of a large crowd of protesters seen from behind in front of a city hall at night holding candles and blank placards, the building floodlit, their breath fogging in the cold, one candle deep red")
B("d_tape_released", "push", "Then the police radio recording from May twenty-seventh was made public. The whole country heard the officers laughing.", "hit",
  "close-up of an old reel-to-reel tape recorder spinning in a dark room, the tape running, a small speaker grille beside it, dust in the lamp light, the tape reel deep red")
B("d_officers_fired", "push", "The officers were suspended, and later fired.", "hit_soft",
  "medium shot from behind of two men in plain clothes walking down the steps of a police headquarters in daylight, carrying cardboard boxes, reporters' cameras blurred at the bottom of the steps, a box's edge deep red")

# ============================================================ Chapter 11: the trial
CH("Chapter 11: The trial")
B("d_court_glass", "push", "In January nineteen ninety-two, Dahmer pleaded guilty but insane to fifteen counts of murder.", "gavel",
  "wide shot of {courtroom} seen from the gallery, the defendant's table behind the tall wall of glass, reporters packed into the benches, cold light from high windows, the glass edge deep red")
B("d_glass_wall", "push", "The courtroom was fitted with an eight-foot wall of bulletproof glass, to protect him from the public.",
  None, "close-up of a thick sheet of bulletproof glass in a courtroom, a faint handprint on it, the blurred shape of a tall thin man sitting beyond it, light reflecting across the surface, the reflection deep red")
B("d_question_sane", "push", "The jury did not have to decide whether he did it. Only whether he was sane.",
  None, "close-up of old brass scales of justice standing on a dark wooden desk, one pan slightly lower than the other, a single beam of light from above, dust drifting, the lower pan deep red")
B("d_defense_boyle", "push", "His lawyer, Gerald Boyle, argued that no sane person could have done these things. That he was sick, out of control, driven by compulsions.",
  None, "medium shot of an older defence lawyer in a grey suit standing in {courtroom}, one hand raised as he speaks to the jury, the jury box in shadow, a deep red folder on the table")
B("d_prosecutor_mccann", "push", "District attorney Michael McCann said the opposite. That Dahmer planned everything. That he knew exactly what he was doing, and hid it.",
  None, "medium side shot of a grey-haired prosecutor in a dark suit standing at a lectern in {courtroom}, pointing firmly, his face stern, the gallery in shadow, a deep red tie")
B("d_drank_before", "push", "A psychiatrist for the prosecution pointed out that he drank before every killing. If he truly could not help himself, why would he need to?", "hit_soft",
  "close-up of a single empty beer can standing on a dark wooden witness stand beside a microphone, a single hard light from above, deep shadow, the can deep red")
B("d_jury_out", "push", "The jury deliberated for about five hours.", "clock_tick",
  "wide shot of an empty jury room at dusk, twelve chairs around a long table, coffee cups, grey light through blinds, a clock with plain bars above the door, one coffee cup deep red")
B("d_verdict_sane", "hit", "On February fifteenth, nineteen ninety-two, they found him sane.", "gavel",
  "extreme close-up of a gavel striking a sound block in a dark courtroom, motion lines in the ink, a hard light from above, the gavel's head deep red")
B("d_families_speak", "push", "Two days later, the families of his victims spoke in court.",
  None, "wide shot of {courtroom} from behind the gallery, family members seen from behind sitting shoulder to shoulder in the front rows, one woman standing to speak at a microphone, the glass wall ahead, the microphone light deep red")
B("d_rita_isbell", "push", "Rita Isbell, the sister of Errol Lindsey, screamed at him across the courtroom, and had to be held back. Her grief was shown live on television.", "hit",
  "medium shot from behind of a young Black woman in a dark dress standing in a courtroom, her fists clenched and her body leaning forward with fury, two court officers reaching towards her arms, the tall glass wall ahead, her earring deep red")
B("d_sentence", "push", "The judge sentenced Dahmer to fifteen consecutive life terms. Later, Ohio added one more.", "gavel",
  "wide shot of an empty courtroom at night after the verdict, the lights dimmed, papers left on the tables, the glass wall reflecting the exit light, the judge's chair empty, the exit light deep red")
B("d_dahmer_statement", "push", "Before sentencing, he read a statement. He said he wanted no freedom. He said he knew he was sick, or evil, or both.", "swell",
  "medium shot in profile of {jeffrey} in a plain orange prison jumpsuit standing at a microphone behind the glass wall, reading from a single sheet of paper held low, his face calm, harsh light, the microphone's light deep red")

# ============================================================ Chapter 12: the end
CH("Chapter 12: The end")
B("d_prison_columbia", "drift", "He was sent to the Columbia Correctional Institution in Portage, Wisconsin.",
  None, "extreme wide shot of a large modern prison in snowy Wisconsin countryside at dusk, high fences with coils of wire, floodlights just switching on, a watchtower, the floodlight nearest deep red")
B("d_prison_cell", "push", "In prison, he said he had become a born-again Christian. He was baptised in a prison whirlpool tub.",
  None, "medium shot of a bare prison cell at night, a narrow bunk, a tall thin man seen from behind sitting on its edge with a book open on his knees, a single light through the bars, the book's ribbon deep red")
B("d_gym_work", "push", "On the morning of November twenty-eighth, nineteen ninety-four, he was assigned to clean a prison gym with two other inmates.", "clock_tick",
  "wide shot of an empty prison gymnasium in cold morning light, weight machines in rows, a mop and bucket in the middle of the floor, long shadows from barred windows, the bucket deep red")
B("d_scarver", "push", "One of them was Christopher Scarver, serving life for murder.", "heartbeat",
  "medium shot from behind of a tall broad-shouldered inmate in prison clothes standing still in the doorway of a locker room, his fists at his sides, the dim gym beyond, a caged ceiling light, the light deep red")
B("d_gym_empty_bar", "hit", "When the guards came back, Dahmer had been beaten. He died that morning. He was thirty-four.", "hit",
  "close-up of a heavy metal bar lying on the floor of an empty prison gym, a mop fallen beside it, cold light from a high window, deep shadow, the bar's end deep red")
B("d_scarver_god", "push", "Scarver also killed the other inmate, Jesse Anderson. He told a guard: God told me to do it.", "swell",
  "close-up of a prison cell door slamming shut, the bars in sharp focus, a guard's silhouette beyond, hard overhead light, the lock deep red")

# ============================================================ Chapter 13: what happened after
CH("Chapter 13: What happened after")
B("d_officers_back", "push", "The two officers who returned Konerak fought their firing. In nineteen ninety-four, they won their jobs back, with back pay.", "hit_soft",
  "medium shot from behind of two police officers in uniform walking back into a police station through glass doors in bright daylight, their reflections in the glass, the door handle deep red")
B("d_union_president", "push", "Years later, John Balcerzak was elected president of the Milwaukee police union.",
  None, "wide shot of a union hall with rows of folding chairs and a crowd of police officers seen from behind applauding towards a small stage, flags at the sides, hard light, one flag's stripe deep red")
B("d_settlement", "push", "In nineteen ninety-five, the city agreed to pay Konerak's family eight hundred and fifty thousand dollars.", "gavel",
  "close-up of a heavy fountain pen resting on a thick stack of plain paper seen at a steep angle, the paper soft and out of focus, a single lamp, the pen deep red")
B("d_building_demolished", "push", "The Oxford Apartments were torn down in November nineteen ninety-two.", "rumble",
  "wide shot of {oxford} being demolished, a wrecking ball swinging into the brick wall, dust exploding outward, a crowd watching from behind a fence, grey winter sky, the wrecking ball deep red")
B("d_empty_lot", "drift", "The lot at nine twenty-four North twenty-fifth Street is still empty today. A fence, and grass.",
  None, "wide shot of an empty grassy city lot surrounded by a chain-link fence on a grey day, weeds growing, a sidewalk and brick buildings on either side, a single crow on the fence, the crow's eye deep red")
B("d_belongings_destroyed", "push", "When his belongings were going to be sold, a Milwaukee businessman raised more than four hundred thousand dollars to buy them, and had them destroyed.",
  None, "wide shot of a large industrial incinerator at a waste facility, its furnace door open and blazing, workers seen from behind feeding boxes into the fire, the heat distorting the air, the flames deep red")
B("d_lionel_old", "push", "His father, Lionel, stood by him to the end, and wrote a book about the son he failed to understand. He died in December twenty twenty-three, aged eighty-seven.",
  None, "medium shot from behind of an old man with white hair and glasses sitting alone in an armchair by a window at dusk, a closed book on his knee, a cold cup of coffee beside him, the book's cover deep red")
B("d_netflix_screen", "push", "In twenty twenty-two, a Netflix drama made his story one of the most watched shows in the world.",
  None, "wide shot of a dark living room at night lit only by the blue glow of a large television screen showing soft blurred shapes, the silhouette of a person on a couch, the screen's standby light deep red")
B("d_families_angry", "push", "Many victims' families said no one had asked them. Rita Isbell said it felt like reliving everything again.", "hit_soft",
  "medium shot from behind of a middle-aged woman standing at her kitchen window at night, arms folded tightly, her reflection in the dark glass, a small framed picture turned face-down on the sill, the frame deep red")

# ============================================================ Chapter 14: the names
CH("Chapter 14: The names")
B("d_question_warnings", "push", "So think about how many times this could have ended sooner.", "rumble",
  "extreme wide shot of a long empty city street at night with a line of streetlights stretching into the fog, each light a little dimmer than the last, the nearest light deep red")
B("d_warnings_list", "push", "The arrest in nineteen eighty-six. The drugged man who woke up in hospital. The boy who escaped in nineteen eighty-eight.", "clock_tick",
  "high-angle shot of three thin paper files lying far apart on a huge dark wooden table, a single lamp lighting only the table's centre, each file alone in its own shadow, one file's clip deep red")
B("d_warnings_list2", "push", "A father's letter. A smell every neighbour noticed. A mother on the phone, begging to know if a child was safe.",
  None, "wide shot of a dark apartment hallway at night with a row of closed doors, light glowing under every one of them, a telephone ringing on a small table at the end of the hall, the telephone deep red")
B("d_who_failed", "push", "Was Jeffrey Dahmer simply impossible to stop? Or did people stop looking, because of who his victims were?", "swell",
  "close-up of old brass scales of justice in total darkness, one pan heavy with a pile of small white candles and the other empty, a thin beam of light from above, the candle flames deep red")
B("d_candles_names", "drift", "Remember their names.",
  None, "wide shot of seventeen small white candles burning in a long curved line on a dark stone floor, their light reflected in wet stone, total blackness beyond, the first flame deep red")
B("d_candles_close1", "drift", "Steven Hicks. Steven Tuomi. James Doxtator. Richard Guerrero. Anthony Sears. Raymond Smith. Edward Smith. Ernest Miller. David Thomas.",
  None, "close-up of a line of small white candles burning in the dark, the camera low along the floor, their flames soft and steady, hot wax running, the nearest flame deep red")
B("d_candles_close2", "drift", "Curtis Straughter. Errol Lindsey. Tony Hughes. Konerak Sinthasomphone. Matt Turner. Jeremiah Weinberger. Oliver Lacy. Joseph Bradehoft.",
  None, "close-up of the last candles in a long line burning in the dark, one small candle standing slightly apart from the others, smoke rising straight up, the lone candle's flame deep red")
B("d_subscribe", "pull", "Tell me in the comments who you think failed them most. And subscribe, for more stories the world should not forget.", "hit_soft",
  "extreme wide shot of the empty fenced city lot at night under a single streetlight, grass moving in the wind, seventeen small candle flames glowing along the fence, fog rising, the flames deep red")


# ------------------------------------------------------------------ one idea per picture: split long lines
SPLITS = {
 "d_city_outrage": ("Milwaukee exploded in anger. Most of his victims had been Black, Asian or Latino. Many were gay.",
   "d_city_question", "push", None, "People asked a painful question. If the victims had been white, would the police have acted faster?",
   "close-up of a young man seen from behind at a night protest holding a lit candle in both hands, the crowd blurred around him, the city hall floodlit and out of focus ahead, the candle flame deep red"),
 "d_lionel_old": ("His father, Lionel, stood by him to the end, and wrote a book about the son he failed to understand.",
   "d_lionel_grave", "drift", None, "Lionel Dahmer died in December twenty twenty-three. He was eighty-seven.",
   "wide shot of a quiet snowy Ohio cemetery at dusk, bare trees, rows of plain low stones with blank faces, a single fresh bouquet on the snow, the bouquet deep red"),
 "d_dahmer_talks": ("Dahmer walked up, calm and reasonable. He said the boy was his nineteen-year-old boyfriend.",
   "d_dahmer_explains", "push", None, "He said they had been drinking, and that this happened sometimes. He did not seem nervous at all.",
   "close-up of {jeffrey} in soft shadow under a streetlight, seen in three-quarter profile, his hands open in a reasonable gesture, his glasses catching the police lights, his mouth calm, the reflection in his glasses deep red"),
 "d_belongings_destroyed": ("When his belongings were going to be sold at auction, a Milwaukee businessman stepped in.",
   "d_zilber_fire", "push", "rumble", "He put up more than four hundred thousand dollars to buy all of it, and had every piece destroyed, so no one could ever own it.",
   "close-up of a furnace door at a waste facility with roaring flames inside, a cardboard box sliding into the fire, sparks spiralling up into the dark, the flames deep red"),
 "d_chester_last": ("Days later, he told his probation officer that losing his job would be a good reason to kill himself.",
   "d_chester_unaware", "push", "hit_soft", "She had no idea what was in his apartment.",
   "wide shot of a probation office corridor at dusk, a woman seen from behind locking her office door with a briefcase under her arm, the long corridor empty and dim, the key deep red"),
 "d_neighbor_hall": ("His neighbours noticed a terrible smell coming from his apartment.",
   "d_freezer_excuse", "push", None, "When they asked about it, he said his freezer had broken, and the meat inside had gone bad. They believed him.",
   "close-up of {jeffrey} standing in a narrow doorway in shadow, one hand on the door frame, half his face lit by the hallway light, a faint polite smile, the chain on the door deep red"),
 "d_glenda_window": ("Glenda Cleveland, the mother of Sandra Smith, did not let it go.",
   "d_glenda_phone2", "push", "phone_ring", "She called the police herself, again and again, asking whether the boy was all right, and who he really was.",
   "close-up of a middle-aged Black woman's hand dialling a rotary telephone at night, her other hand pressed to her chest, lamp light, a cold cup of tea beside the phone, the dial deep red"),
 "d_factory_night": ("By then he had a job at the Ambrosia Chocolate factory in Milwaukee.",
   "d_factory_clock", "push", "clock_tick", "The night shift. Eleven at night to seven in the morning, six nights a week.",
   "close-up of a punch-in time clock on a factory wall at night, a row of blank cards in a metal rack beside it, a worker's hand reaching for a card, harsh light, the clock's lever deep red"),
 "d_warning_bell": ("And this is what makes his story so frightening. Again and again, someone saw something. Someone warned.",
   "d_nobody_stopped", "pull", "hit", "And again and again, nobody stopped him.",
   "extreme wide shot of a police station at night seen across an empty street, every window lit and busy, the front doors closed, rain falling, the lamp over the doors deep red"),
 "d_rita_isbell": ("Rita Isbell, the sister of Errol Lindsey, screamed at him across the courtroom, and had to be held back.",
   "d_tv_courtroom", "push", None, "Her grief was shown live on television, across the whole country.",
   "wide shot of a row of old television sets in a shop window at night all glowing with the same blurred courtroom scene, a few passers-by seen from behind stopping to watch, rain on the glass, one screen's glow deep red"),
 "d_flowers_hospital": ("One young man, Ronald Flowers, woke up in a hospital with no memory of how he got there.",
   "d_flowers_police", "push", "hit_soft", "He told police he had been drugged. Nothing came of it.",
   "medium shot from behind of a young man standing at the front counter of a police station, a bored officer behind the counter writing without looking up, harsh fluorescent light, the officer's pen deep red"),
 "d_lionel_letter": ("Before his son was released, Lionel Dahmer wrote to the judge.",
   "d_lionel_worry", "push", None, "He said he had grave reservations about Jeff's chances, once he was back on the streets. He begged for his son to get real treatment.",
   "close-up of {lionel} in profile sitting at a desk at night, his glasses pushed up, his hand over his mouth, a sealed plain envelope in front of him, lamp light, the envelope's wax seal deep red"),
 "d_hazmat": ("Investigators came out wearing protective suits.",
   "d_museum", "push", "swell", "The medical examiner said it was more like taking apart someone's museum than working a crime scene.",
   "wide shot of a dark empty apartment living room after it has been searched, cupboard doors hanging open, bare shelves, a single work lamp on a stand throwing hard light, the lamp deep red"),
 "d_apartment_24th": ("He moved into an apartment in Milwaukee.",
   "d_boy_lured", "push", "heartbeat", "The very next day, he brought a thirteen-year-old boy there, with the promise of money for photographs.",
   "wide shot of an empty city sidewalk in the afternoon outside a brick apartment building, a front door standing slightly open onto a dark stairwell, long shadows, the door deep red"),
 "d_grandma_smell": ("At his grandmother's house, there were strange smells, and visitors late at night.",
   "d_grandma_asks", "drift", None, "In September nineteen eighty-eight, she asked him to move out.",
   "medium shot of {grandma_house} on a grey autumn morning, a small stack of boxes and a suitcase on the front step, the door closed, fallen leaves on the path, the suitcase deep red"),
 "d_hospital_crib": ("When he was four, he had surgery for a double hernia.",
   "d_withdrawn", "drift", None, "His family later said he was never quite the same afterwards. Quieter. More withdrawn.",
   "wide shot of an empty suburban backyard at dusk in the 1960s, a swing moving slightly on its own, a small tricycle tipped on its side in the grass, long shadows, the swing's seat deep red"),
 "d_drank_before": ("A psychiatrist for the prosecution pointed out that he drank before every killing.",
   "d_why_drink", "push", "hit_soft", "If he truly could not help himself, why would he need the courage from a drink?",
   "extreme close-up of a hand wrapped around a glass of beer on a dark bar, the foam sliding down the side, knuckles tense, hard light from above, the beer deep red"),
 "d_anthony_sears": ("What no one knew was that while he waited for sentencing, he had already taken another life.",
   "d_sears_club", "drift", None, "Anthony Sears was twenty-four. He wanted to be a model.",
   "close-up of a pair of polished men's shoes and a folded jacket left on a nightclub chair after closing, a spotlight falling across them, the room dark beyond, the jacket's lining deep red"),
 "d_defense_boyle": ("His lawyer, Gerald Boyle, argued that no sane person could have done these things.",
   "d_boyle_sick", "push", None, "That he was sick. Out of control. Driven by compulsions he could not stop.",
   "close-up in profile of {jeffrey} sitting at the defence table behind the glass wall, staring down at his folded hands, the courtroom lights reflected on the glass, his cuffs deep red"),
 "d_prosecutor_mccann": ("District attorney Michael McCann said the opposite.",
   "d_mccann_planned", "push", None, "That Dahmer planned everything. That he knew exactly what he was doing, and worked hard to hide it.",
   "high-angle close-up of a neat row of tools laid out on a dark cloth under a lamp, a roll of tape, a pair of gloves, a flashlight, everything in careful order, the flashlight deep red"),
 "d_tall_man_approach": ("Then a tall, polite, blond man walks up and says the boy is his friend.",
   "d_nineteen", "push", None, "That he is nineteen. That he has just had too much to drink.",
   "close-up from behind of a police officer's shoulder in the foreground nodding, a tall thin blond man out of focus beyond him under the streetlight, the officer's notebook closed, the notebook deep red"),
 "d_parents_kitchen": ("His father, Lionel, was a chemistry student. His mother, Joyce, was often ill and anxious.",
   "d_arguments", "push", None, "The house was full of arguments.",
   "close-up of a boy's bedroom door at night, a thin line of light beneath it, the shadows of two adults moving on the hallway wall outside, a small plastic toy soldier on the carpet, the toy soldier deep red"),
 "d_ambassador_hotel": ("In the autumn of nineteen eighty-seven, he met a young man named Steven Tuomi at a bar.",
   "d_hotel_corridor", "push", None, "He took him to a room at the Ambassador Hotel.",
   "wide shot of a long dim hotel corridor at night, patterned carpet, rows of closed doors, two men seen from behind walking away towards the far end, wall lamps glowing, one door deep red"),
 "d_officers_back": ("The two officers who returned Konerak fought their firing.",
   "d_backpay", "push", "gavel", "In nineteen ninety-four, a judge gave them their jobs back, with back pay.",
   "medium shot of a police officer seen from behind pinning his badge back onto his uniform in a locker room, the locker door open, harsh light, the badge edge deep red"),
}
new = []
for kind, pay in BEATS:
    new.append((kind, pay))
    if kind == "beat" and pay[0] in SPLITS:
        first, np_, mv, sfx2, second, desc = SPLITS[pay[0]]
        new[-1] = ("beat", (pay[0], pay[1], pay[2], first))
        P(np_, desc)
        new.append(("beat", (np_, mv, sfx2, second)))
missing = set(SPLITS) - {p[0] for k, p in BEATS if k == "beat"}
if missing:
    raise SystemExit("split targets not found: %s" % missing)
BEATS[:] = new


# ------------------------------------------------------------------ fewer effects: a sound only where it lands
_prev, _ticks, _kept = False, 0, []
for i, (kind, pay) in enumerate(BEATS):
    if kind != "beat" or not pay[2]:
        if kind == "beat":
            _prev = False
        continue
    plate, move, sfx, line = pay
    keep = True
    if _prev and sfx not in ("hit", "gavel"):
        keep = False                      # never two effects in a row, except the big hits
    if sfx == "clock_tick":
        _ticks += 1
        if _ticks > 6 or _prev:
            keep = False
    if sfx == "car_leave":
        keep = False                      # the long car recording sits on top of the voice
    if not keep:
        BEATS[i] = ("beat", (plate, move, None, line))
    _prev = keep

# ------------------------------------------------------------------ write out
HEADER = """TITLE: Jeffrey Dahmer: The Warnings Everyone Ignored
PLATES: dahmer
COVER: THEY GAVE HIM BACK. | 17 NAMES | the Jeffrey Dahmer case
FORMAT: 16x9
STYLE: inkline
COLOUR: vivid
CAPTIONS: off
MUSIC: horror drone
SOUNDS: on
VOICE: narrator | eleven:Harrison Gale
PACE: 0.98
# Jeffrey Dahmer - horror channel (Crimson Nib), 20-minute version, INK look.
# One picture per sentence, painted by AI Cartoon Lab into plates\\dahmer\\ (plates\\dahmer.txt).
# Only the AI ink pictures are on screen ([hide] on every beat). A quiet dark drone behind the voice.
# RULES: victims are never drawn as bodies and never as children; no gore; no sexual detail; the victims are named
# with respect; Dahmer from behind, in profile or in shadow; no text or numbers in any picture.
# The narration avoids graphic wording on purpose (ElevenLabs blocks it, YouTube limits ads on it).
# SOURCES: Wikipedia "Jeffrey Dahmer", "John Balcerzak", "Christopher Scarver", "Lionel Dahmer"; Biography.com timeline;
# Deseret News / Washington Post / UPI 17 Feb 1992 (15 consecutive life terms); Spokesman-Review 22 Mar 1995 ($850,000);
# Grunge on Donna Chester; Yahoo/Milwaukee Journal Sentinel on the Oxford Apartments lot and the $407,225 purchase;
# Fox News on Lionel Dahmer's death (Dec 2023); Today / Hollywood Reporter on the 2022 Netflix series and victims' families.
[scene room]
"""

PHEAD = """# Plates for scripts\\dahmer.txt - Jeffrey Dahmer, 20-minute version, horror channel INK look.
# Painted with --look:ink. Shot first, then subject, setting, light source, atmosphere and one deep red accent.
# Say only what IS there (the painter ignores 'no').
# RULES: no children, no bodies, no injuries, no gore; NO TEXT OR NUMBERS AT ALL (paper blank, face-down or out of
# focus, photos only from their blank backs, clocks with plain bars, neon and signs with no letters);
# real people from behind, in profile, in shadow or silhouette, always through their tag.
# CHARACTERS AND PLACES - written once, used in every picture, so they never change.
@jeffrey     = a tall thin pale man in his early thirties with straight sandy blond hair parted at the side, a thin blond moustache and large wire-rimmed glasses, in a plain dark shirt
@teen_jeffrey = a tall thin pale young man of about twenty with shaggy sandy blond hair and wire-rimmed glasses
@lionel      = a serious man in his forties with dark hair and large square glasses
@grandma     = a small elderly woman with short curled white hair in a cardigan
@bath_house  = a secluded brown 1970s ranch house on a wooded hillside in rural Ohio
@grandma_house = a small tidy two-storey white house with a neat lawn on a quiet suburban street
@factory     = a huge old brick chocolate factory with tall chimneys
@oxford      = a plain three-storey brown brick apartment building on a run-down Milwaukee street
@apt         = a small cramped one-bedroom apartment with bare walls, a worn couch, closed blinds and a heavy locked bedroom door
@courtroom   = a 1990s American courtroom with wood-panelled walls, a raised judge's bench and a tall wall of thick bulletproof glass in front of the defendant's table
# One per line:  name | what the picture shows (in the order they appear)
"""

lines, n_lines, chars = [], 0, 0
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
    n_lines += 1
    chars += len(line) + 1

os.makedirs(os.path.join(OUT, "scripts"), exist_ok=True)
os.makedirs(os.path.join(OUT, "plates"), exist_ok=True)
open(os.path.join(OUT, "scripts", "dahmer.txt"), "w", encoding="utf-8", newline="\n").write(HEADER + "\n".join(lines) + "\n")
width = max(len(k) for k in ORDER) + 1
body = "\n".join("%s| %s" % (k.ljust(width), PLATES[k]) for k in ORDER)
open(os.path.join(OUT, "plates", "dahmer.txt"), "w", encoding="utf-8", newline="\n").write(PHEAD + body + "\n")
used = {p[0] for k, p in BEATS if k == "beat"}
print("beats", n_lines, "plates", len(ORDER), "unused", sorted(set(ORDER) - used), "chars", chars,
      "minutes ~%.1f" % (chars / 16033 * 19.6))
