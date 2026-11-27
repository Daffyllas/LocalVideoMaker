# -*- coding: utf-8 -*-
"""The reader: who does what, read off the sentence itself.

The rule of the channel is that the characters do exactly what the
narrator says. staging.read_line knows the big events (thrown, the wave,
the strike). This module reads the ORDINARY sentence:

    "The nurse tapes the line in while you stare at the ceiling."

    the nurse -> whoever has the role nurse   -> tapehand
    you       -> the hero (first on stage)    -> gaze

It splits the line into clauses, finds the subject of each clause (a
name, a pronoun, a role word) and the first verb the engine can draw,
and hands back {name: [action, cue]}. Objects the clause names that the
engine can put in a hand ("with a torch", "her phone") come back too.

VERBS is the vocabulary. Add a verb, and every story has it.
"""
import re

# ---------------------------------------------------------------- verbs
# (regex, action). Scanned per clause; the earliest match wins, and the
# longest match at the same word wins over a shorter one, so "push the
# plunger" is a syringe and "push the car" is a push.
_V = [
    # ---- lying on the table / in a bed
    (r"(lie|lies|lying|laid|lay|lain) (flat|back|down|still|there|on (the|a|your|his|her) (table|trolley|gurney|slab|stretcher|back))", 'lietable'),
    (r"star\w* (up )?at the ceiling|(look|looks|looking|eyes) (up )?at the ceiling|the ceiling|(flat|stretched) out|flat on (your|his|her|the) back|on the (operating )?table|onto the (table|trolley|gurney)|strapped (in|down)", 'lietable'),
    (r"big breaths?|deep breaths?|breathe? for me|breaths? for me|just oxygen|(the|some|pure|a bit of) oxygen|oxygen (first|for|to start)|the mask (goes|is|comes|slips|sits|drops)|(oxygen|the|a) mask (on|over)|breathe? (in )?(deep|deeply|through the mask|the oxygen|this|slowly|for me)|mask over (your|his|her) (face|mouth|nose)", 'oxymask'),
    (r"count\w* (back|down|backwards|backward|from|out loud|to ten)|ten[.,]? nine|nine[.,]? eight|eight[.,]? seven|go(es|ing)? under|drift\w* (off|away|under)|los\w* consciousness|the lights go out for you|slip\w* (under|away)|out like a light", 'countdown'),
    (r"(the )?(breathing )?tube (goes|slides|is|comes) (down|in|into)|tube down (your|his|her|the) throat|intubat\w*|ventilat\w*|tape\w* (over |shut )?(your|his|her|the) eyes|airway|paralys\w*|paralyz\w*|breath\w* for you|machine breathes|on a ventilator", 'intubated'),
    (r"stop\w* breathing|breathing stops|chest (stops|goes still|does not rise|doesn't rise|is still)|no breath|flatlin\w*|heart stops|(cardiac )?arrest\w*|no pulse|goes into arrest", 'stillchest'),
    (r"(every|each|the) muscle .{0,30}(stops|stop|goes|go) (working|slack|limp|dead)|muscles? (go|goes|went) (slack|limp|dead)|arm (drops|falls|flops|goes limp|goes dead|is lifted|is raised)|lift\w* (your|his|her) arm|let\w* go of (your|his|her) arm|limp arm|drop\w* (your|his|her) arm", 'armdrop'),
    (r"fingers (come|twitch|curl|move|return|creep|wake|are the first|first)|cannot move|can't move|try\w* to (move|grip|squeeze|lift|shout|scream|open|speak|wave|signal)|fingers (try|twitch|will not|won't|refuse)|locked in|frozen (in place|there|solid)|can't (speak|scream|shout|open|lift|feel)|cannot (speak|scream|shout|open|lift)|unable to move", 'gripfail'),
    (r"\baware\b|awake (under|during|in|on the table|through)|can hear|hear\w* (them|every|voices|the saw|the surgeon|the nurses|the drill|everything)|eyes? (moves?|flickers?|twitch\w*) under|wake\w* (up )?(during|mid|on the table|under)", 'aware'),
    (r"shiver\w* in (the|a) bed|shak\w* in (the|a) bed|cold in (the|a) bed|chatter\w* under|shiver\w* under|shak\w* under (the|a) blanket", 'shiverbed'),
    (r"(heated |warm |warmed )?blanket|warm\w* (you|him|her|them) (up|back)|covered (in|with|by|up)|tuck\w* (you|him|her|them) in|foil wrap", 'blanketed'),
    (r"wake\w* (up )?(in|on) (a|the|recovery|bed|the ward)|(come|comes|came|coming) (round|to|back)(?= (in|on|slowly|with|and|at|,)|[.;!?]|$)|(in|to) recovery|recovery (room|bay|ward)|open\w* (your|his|her) eyes|surface\w* (from|out|slowly|again)|swim\w* up (out|from|through)", 'wakebed'),
    (r"(lie|lies|lying|lay) in (a|the) bed|in (a |the )?bed\b|asleep|sleep\w*|doz\w*|nap\w*|out cold|unconscious|on the ward\b|(lie|lies|lying) (there|still|quiet)", 'liebed'),
    (r"sit\w* (up )?(in|on) (the|a|his|her|your) bed|sit\w* up (and stare|staring|in bed)|star\w* at (nothing|the wall|the floor|the curtain)|blank\w*|(can't|cannot|do not|don't) remember|confus\w*|deliri\w*|disorient\w*|where am i", 'sitbed'),
    (r"(lie|lies|lying|lay|laid) (on|in|down in|down on) the (ice|snow|frozen|cold|frost)|on the ice (flat|face|back)|frozen to the (ground|ice|floor)|collaps\w* (in|on|into) the snow|sleep\w* (in|on) the (snow|ice)", 'lieice'),
    # ---- the theatre staff
    (r"(the |a |another |the second |the first |the white |the next |a second |a reversal |the reversal )?(drug|dose|propofol|sedative|anaesthetic|anesthetic|relaxant|antidote|reversal|infusion) (goes|is|slides|runs|flows|drips|pumps|is pushed|is given|is pumped|is fed) ?(in|into|through|down|on board)?|reversal drug|the antidote|push\w* (the|a|in|on) (plunger|syringe|drug|drugs|dose|propofol|medicine|medication|sedative|anaesthetic|anesthetic|shot|milk)|inject\w*|syringe|plunger|(give|gives|giving|gave) (you|him|her|them|the patient) (the|a|an|another|more|some|your|his|her) (drug|drugs|dose|shot|injection|sedative|propofol|anaesthetic|anesthetic|medicine|jab|boost|antidote|reversal)|dos\w* (you|him|her|them)|draw\w* (it |the drug |the dose )?up|needle|jab\w* (you|him|her|them)|top\w* (you|him|her|them) up|the white (drug|stuff|liquid)", 'syringe'),
    (r"(plastic |thin |small |little )?tube (goes |slides |is put |put )?(into|in) (the back of )?(your|his|her|the) (hand|arm|wrist)|cannula|drip|the line (goes|is|slides|into|in)|(a|the) line in (your|his|her|the)|tape\w* (the|it|down|in|up|a|him|her|you)|\biv\b|vein|needle in (your|his|her) (hand|arm|wrist)|find\w* a vein|tourniquet|plaster\w*|secure\w* (the|it)|back of (your|his|her) hand", 'tapehand'),
    (r"cut(s|ting)? (a|an|the|in|into|open|through|him|her|you|along|down|across|away|out|off|deep)|incis\w*|scalpel|slic\w*|open\w* (you|him|her|the chest|the belly|the skin|the abdomen|the skull) (up)?|operat(e|es|ed|ing) on|surgery (begins|starts|is under way|is underway)|saw\w* (through|the|into)|drill\w* (into|through|the)|the blade|stitch\w* (you|him|her|the wound|it) (up|closed|shut)|clos\w* (you|him|her|the wound) up", 'cut'),
    (r"the (pump|machine|gas|drip|propofol|infusion|vapour|vaporiser|vaporizer) (stops|is stopped|switches off|goes off|is switched off|is turned off|clicks off|is off|shuts off|is shut off|goes quiet|winds down|stops running)|press\w* (the|a|that) (button|switch|pump|alarm)|switch\w* (off|on|it|the)|turn\w* (off|on|up|down) (the|it)|turn\w* the (pump|machine|dial|gas|drip|flow|valve) (off|on|up|down)?|flick\w* (the|a) (switch|button)|hit\w* (the|a) (button|switch|alarm)|set\w* the (pump|dial|dose|machine|rate)|adjust\w* (the|a) (pump|dial|dose|drip|flow|gas|rate)|dial\w* (it|the gas|the dose) (up|down|back)", 'pressbutton'),
    (r"lean\w* over (you|him|her|the (patient|table|head|body))|check\w* (your|his|her|the) (airway|pupils|eyes|jaw|throat|neck|pulse|face|mouth|breathing|chest|reflexes)|hold\w* (your|his|her|the) (jaw|chin|head|mask|face)|tilt\w* (your|his|her|the) head|lift\w* (your|his|her|the) chin|bag\w* (you|him|her)|squeez\w* the bag|listen\w* to (your|his|her) chest|at (your|his|her|the) head|watch\w* (you|him|her) breathe|shin\w* a (light|torch) in|feel\w* for a pulse|(a|two) fingers on (your|his|her) (neck|wrist)", 'attend'),
    (r"(watch|watches|watching|check|checks|checking|read|reads|reading|eye|eyes|study|studies|studying|scan|scans|scanning) (the |his |her |your |their |every |each )?(monitor|monitors|screen|screens|trace|numbers|readout|vitals|display|dials?|gauge|gauges|chart|graph|readings?|sats?|feed|data|instruments)|the monitor|the screen|the trace|readout|vitals|the numbers (on|drop|climb|fall|rise|dip|spike|are)|heart rate|blood pressure|oxygen (level|levels|sat|sats|drops|falls|climbs|saturation)|the beep\w*|alarm (sounds|goes|beeps|rings|screams)|gauge|the dials?|the chart|the notes|clipboard|writ\w* (it|that|the|a|on|down|up)|record\w* (it|the|every)|log\w* (it|the)|not\w* (it|that|the|down)|tick\w* (the|a|it) (box|list|form)|keep\w* (an eye|watch) on|eyes on the (screen|monitor|trace|numbers)", 'watchmonitor'),
    (r"the trolley|gurney|wheel\w* (you|him|her|them|the|down|along|through|into|in|out|away)|roll\w* (you|him|her|the bed|the trolley|down the|along the|through the|into the|out of)|push\w* (you|him|her|the bed|the trolley|the gurney|the wheelchair|the chair) |wheelchair|stretcher|transfer\w* (you|him|her|the patient)|mov\w* (you|him|her|the patient) (to|into|through|down|along|next door)|porter\w*|the bed (rolls|moves|goes|is wheeled)|slid\w* (you|him|her|across|over) (onto|to|on)", 'pushtrolley'),
    (r"(paper |hospital |the |a |your |his |her )?gown|undress\w*|strip\w* (off|down)|chang\w* into|get\w* changed|paper (knickers|pants|underwear)|(the |a )?robe\b|open at the back|take\w* (off|your|his|her) (clothes|shirt|shoes|jewellery|jewelry|ring|watch)", 'gown'),
    (r"(the |a |an |a folded |the folded )?(cloth|sponge|rag|handkerchief)\b|ether|chloroform|inhal\w* (the|from|it)|over (his|her|your|the) (mouth|nose|face) (and|until|while)", 'holdcloth'),
    # ---- talking, listening, looking
    (r"(say|says|said|saying|tell|tells|told|telling|explain\w*|speak\w*|spoke|talk\w*|ask\w*|answer\w*|argu\w*|whisper\w*|shout\w*|yell\w*|call\w* out|warn\w*|promis\w*|introduc\w*|describ\w*|reassur\w*|chat\w*|mutter\w*|mention\w*|greet\w*|thank\w*|apolog\w*|agree\w*|jok\w*|confess\w*|insist\w*|repeat\w*|read\w* (it |them |you )?(out|aloud)|announc\w*|consent|brief\w* (you|him|her|them)|run\w* through|go\w* through (the|your|his|her|a) (list|checklist|questions|form|risks|history)|question\w*|interview\w*|calm\w* (you|him|her|them) down|comfort\w*|encourag\w*|swear\w*|beg\w*|plead\w*|pray\w*|sing\w*|hum\w*|laugh\w*|giggl\w*|chuckl\w*|snap\w* at|bark\w* (at|an order)|order\w* (you|him|her|them)|lie\w* to (you|him|her|them)|nod\w*|reply|replies|replied|respond\w*|discuss\w*|debat\w*|argue|name (and|,)|your name|date of birth|what (are|is) (we|the) (doing|plan|procedure|operation)|allerg\w*|the speech|three sentences|the words)", 'talk'),
    (r"(listen\w*|hear\w*|heard|overhear\w*|wait\w*|paus\w*|freez\w*|hold\w* (his|her|your|their) breath|go(es)? quiet|fall\w* silent|stand\w* (still|there|frozen|and wait)|stop\w* (dead|still|and listen)|not a sound|silence|silent|quiet|hush\w*|eavesdrop\w*|strain\w* to hear|prick\w* up|footsteps|a voice|voices|the sound of|you can hear|(the |a )?(sound|noise|roar|boom|bang|thunder|rumble|crack) (arrives|comes|reaches|hits|rolls|goes on|comes in|rolls in|is next))", 'listen'),
    (r"(the monitor|screen|trace|numbers|readout|vitals|display|dials?|graph|readings?)", 'watchmonitor'),
    (r"(point\w* (up|at the sky|to the sky|skyward|above)|look\w* (up|skyward|at the sky|to the sky|overhead)|up at the sky|in the sky|across the sky|overhead|above (you|him|her|them|the)|the sky (goes|turns|is|lights|fills|splits)|second sun|a light in the sky|a streak|the flash on the horizon)", 'pointup'),
    (r"(griev\w*|weep\w*|cr(y|ies|ied|ying)|sob\w*|mourn\w*|break\w* down|in tears|head in (his|her|your|their) hands|is gone|are gone|did not make it|didn't make it|are dead|is dead|never (came|comes) back|say\w* goodbye|kneel\w* (by|beside|at) (the|his|her|your) (body|grave|bed)|hold\w* (the|his|her|your) (body|hand) (and|as|while)|no answer|nobody (answers|picks up)|lost (everything|everyone|them all|the house|his|her))", 'grieve'),
    (r"(shrug\w*|no idea|does not know|doesn't know|don't know|do not know|have no idea|nobody knows|not sure|unsure|guess\w*|who knows|can't (say|tell)|cannot (say|tell)|no one (knows|can say|is sure)|nobody (can|is) (sure|certain)|maybe|who can say|how would (you|anyone) know)", 'shrug'),
    (r"(phones? (start|starts|begin|begins|starting|beginning) (to )?(buzz|ring|light|vibrat|ping|beep|go)\w*|phone (buzz|ring|light|vibrat|ping|beep|goes)\w*|phones (buzz|ring|light|vibrat|ping|go)\w*|check\w* (the|your|his|her|their) phone|text\w*|call\w* (home|mum|mom|dad|911|999|112|the|your|his|her|an ambulance|for help)|scroll\w*|dial\w*|googl\w*|the alert|an alert|the news|the warning (comes|arrives|reaches|pops)|the app|push notification|a message|messag\w*|refresh\w*|the feed|social media|twitter|tiktok|livestream|film\w* it|record\w* it|hold\w* up (the|a|his|her|your) phone|on (your|his|her|their) phones?)", 'checkphone'),
    (r"(wav\w* (at|to|down|over|them|him|her|back)|flag\w* down|signal\w*|hail\w*|beckon\w*|wav\w* (your|his|her|both) arms?|arms in the air|shout\w* to (the|a|them|him|her)|call\w* (them|him|her) (over|back|in)|get\w* (their|his|her) attention|help\b!|over here)", 'wave_at'),
    (r"(look\w* (out|up|at|for|across|around|round|down|into|through|toward|towards|over|back|ahead|hard|closely|again)|star\w* (at|out|into|across|down|up|ahead)|scan\w*|search\w* (the|for|every)|watch\w* (the|for|as|it|them|him|her|from)|sees?\b|saw\b|seen\b|notic\w*|spot\w*|squint\w*|peer\w*|glanc\w*|check\w* the (sky|sea|horizon|window|door|street|water|road|beach|clock|time)|observ\w*|stud\w* (the|it|them)|examin\w*|inspect\w*|surve\w*|the horizon|out to sea|the view|the window|in the distance|far off|on the horizon|eyes (on|to|toward|towards) the|keep\w* watch|stand\w* guard|the shoreline|the coast\b|the sea (does|is|goes|has|pulls|looks)|the water (is|does|goes|has|pulls|looks|turns))", 'gaze'),
    # ---- getting hit by the world
    (r"(thrown|flung|hurled|launched|into the air|airborne|somersault\w*|tumbl\w*|catapult\w*|off (your|his|her|their) feet|blown (away|off|over|back)|swept up|lifted off)", 'tumble'),
    (r"(dragged|drag\w* (you|him|her|them) (along|away|out|down|under|back)|swept (away|along|off|out|down)|pulled (along|away|under|out)|hauled (along|away|off)|carried (away|off|out) by)", 'dragged'),
    (r"(slid\w*|skid\w*|slip\w*|los\w* (your|his|her|their) footing|feet go (out|from)|on the ice (and|,)|no grip|no purchase)", 'slide'),
    (r"(hold\w* on(to)?|hang\w* on|cling\w*|grip\w* (the|a|on)|grab\w* (the|a|hold|on|for)|clutch\w* (the|a|at)|brac\w* against|white knuckles?|knuckles white|hold\w* (tight|fast|the rail|the post|the pole|the tree)|arms? (a)?round (the|a) (post|pole|tree|rail|lamp|railing|pillar)|wrap\w* (your|his|her) (arms|self) (a)?round)", 'hang'),
    (r"(crawl\w*|on (all fours|hands and knees)|creep\w*|inch\w* (forward|along|toward|towards|across)|drag\w* (yourself|himself|herself|themselves)|on (your|his|her|their) (belly|stomach|elbows|knees))", 'crawl'),
    (r"(lean\w* into|brac\w*|the wind|a gust|gust\w*|gale|push\w* against the wind|shield\w* (your|his|her|their) (face|eyes)|arm over (your|his|her|the) (face|eyes)|head down (into|against)|into the (storm|blizzard|blast|heat|spray|sand|dust)|against the (wind|blast|current|storm)|the blast|shockwave|shock wave|the pressure wave|the heat (hits|comes|arrives|reaches))", 'brace'),
    (r"(duck\w*|take\w* cover|cover\w* (your|his|her|their) (head|ears|face|eyes)|hid\w*|crouch\w*|shelter\w*|get\w* down|drop\w* to the (ground|floor|deck)|curl\w* up|huddl\w* (under|behind|in)|behind (the|a) (wall|car|rock|tree|door|desk|counter|sofa|bench)|under (the|a) (table|desk|bed|car|bench|stairs)|hands over (your|his|her|their) (head|ears)|cover\w* up|flat on the (ground|floor|deck)|brace position|hit the (deck|floor|ground|dirt))", 'cover'),
    (r"(stumbl\w*|lurch\w*|trip\w*|stagger\w*|totter\w*|reel\w*|wobbl\w*|los\w* (your|his|her|their) balance|the ground (moves|shifts|lurches|jumps|drops|heaves|bucks|tilts)|the floor (moves|shifts|lurches|jumps|drops|heaves|tilts)|knock\w* (you|him|her|them) (off|over|down|sideways)|thrown (off|to one side)|catch\w* (yourself|himself|herself))", 'stumble'),
    (r"(cower\w*|scream\w*|shriek\w*|panic\w*|terrif\w*|cring\w*|flinch\w*|trembl\w*|quak\w* with|back\w* away|recoil\w*|freak\w* out|los\w* it|hysteri\w*|whimper\w*|the fear|frightened|scared|afraid|dread\w*|horror|horrif\w*|shrink\w* (back|away|from)|can't look|cannot look|close\w* (your|his|her) eyes|jump\w* (at|back|out of)|startl\w*)", 'cower'),
    (r"(hold\w* (each other|her|him|them|hands|(your|his|her|my|their) hands?|onto each|on to each|the kids?|the child|the baby|your (wife|husband|partner|son|daughter|kids?|child|mother|father|mum|dad))|embrac\w*|hug\w* (her|him|them|each|the|your|his)|cling\w* to (each other|her|him|them|your|his)|arm (a)?round (her|him|them|each|your|his)|hand in hand|take\w* (her|his|their|your|the child's|the kid's) hand|squeez\w* (her|his|their|your) hand|pull\w* (her|him|them) (close|in|to you|tight)|together (now|,)|stay\w* (close|together)|keep\w* (them|him|her|the kids?) close|the kids? (against|between|behind|beside) (you|him|her))", 'holdon'),
    (r"(run\w* (away|off|from|for|out|inland|uphill|for it|to|toward|towards|up|down|through|across|back|home|like|until|as|and)|ran\b|flee\w*|fled|escap\w*|sprint\w*|bolt\w*|dash\w*|rac\w* (to|for|up|out|away|inland|home|back|down|through)|make\w* a run|rush\w*|hurr\w*|scrambl\w*|get\w* out of|evacuat\w*|head\w* (for|to) (high|the hills|higher)|as fast as|run\b|running\b|legs? (go|going|pumping)|move\b!|go\b!|now\b!|get\w* (away|clear|out|moving|going)|every second counts)", 'flee'),
    (r"(float\w*|drift\w*|weightless|hover\w*|bob\w* (on|in|up)|carried on the|adrift)", 'float'),
    (r"(drown\w*|go(es|ne|ing)? under|sink\w*|sank|sunk|submerg\w*|underwater|swim\w*|tread\w* water|swept under|dragged under|gasp\w* for air|surfac\w* (and|for|gasping)|the water (closes|takes|swallows|pulls|drags|rises over|is over)|over (your|his|her|their) head|mouthful of (water|sea)|kick\w* (for|toward|towards|up|to) the surface|lungs (fill|burn|full of water)|can't breathe|cannot breathe)", 'sink'),
    (r"(fall\w* (over|down|off|through|flat|to the|onto|into|forward|backward|backwards|sideways|like|and|,)|falls\b|fell\b|fallen\b|collaps\w*|toppl\w*|drop\w* (to the|down|like|dead|where)|faint\w*|pass\w* out|black\w* out|keel\w* over|go(es)? down (hard|like|on|in|and)|hit\w* the (ground|floor|deck|pavement|dirt|sand)|crumpl\w*|slump\w*|(legs|knees) (go|buckle|give)|down (hard|in a heap)|flat on (your|his|her|their) face|on the ground (now|,|and|with)|knocked (out|down|flat|unconscious))", 'fall'),
    # ---- doing things with the hands
    (r"(hand\w* (it|him|her|them|over|out|the|a|you|across|round|around|back)|giv\w* (it|him|her|them|you|the|a|out|away|back|up the)|gave\b|pass\w* (it|him|her|them|the|a|round|around|over|across|back)|offer\w*|shar\w* (it|the|a|out|what)|lend\w*|slip\w* (him|her|them|you) (the|a)|press\w* (it|the|a) into (his|her|your|their) hand)", 'give'),
    (r"(eat\w*|ate\b|eaten|chew\w*|bit\w* (into|off|down)|swallow\w*|feast\w*|snack\w*|munch\w*|have (breakfast|lunch|dinner|a meal|a bite|something to eat)|had (breakfast|lunch|dinner|a meal|a bite)|hungry|starv\w*|the (last|first) (meal|food|bite)|food (in|to|goes|is|runs)|meal\b|ration\w*|nibbl\w*|gnaw\w*|lick\w*|taste\w*)", 'eat'),
    (r"(drink\w*|drank|drunk\b|sip\w*|gulp\w*|swig\w*|swallow\w* (the|a|some|your|his|her) (water|drink|tea|coffee|wine|beer|milk)|thirst\w*|a (glass|cup|mug|bottle) of|water (in|to|down|from) (your|his|her) (mouth|throat|lips|hand|hands)|cupped hand|to (your|his|her|their) lips)", 'drink'),
    (r"(throw\w* (it|the|a|his|her|your|them|one|rocks?|stones?|bottles?|spears?|everything|whatever|something)|threw|toss\w*|hurl\w*|fling\w*|lob\w*|chuck\w*|pelt\w*|launch\w* (it|the|a|one|them))", 'throw'),
    (r"(stab\w*|jab\w*|lung\w* (at|forward|with)|spear\w* (it|the|him|a|them|through)|skewer\w*|pierc\w*|thrust\w*|drive\w* (the|it|a) (spear|blade|knife|point) (in|into|through)|run\w* (it|him|them|the) through|the kill|move\w* in for)", 'thrust'),
    (r"(knap\w*|chip\w* (the|a|at|away)|flak\w* (the|a|off)|strik\w* (the|a) (stone|core|flint|edge|blade|flake)|shap\w* (the|a) (stone|blade|core|tool|point|edge)|sharpen\w*|whittl\w*|carv\w*|work\w* (the|a) (stone|flint|edge|core|blade)|make\w* (a|the) (blade|tool|point|spear|axe|knife|edge)|hammer\w* (the|a|at|on)|grind\w*|file\w* (the|it|down)|hone\w*|tool\w*making|stone (tool|tools|on stone)|flint\b)", 'knap'),
    (r"(limp\w*|hobbl\w*|drag\w* (your|his|her|a|one|the) (leg|foot)|on one (leg|foot)|favour\w* (the|his|her|your|one) (leg|foot|side|ankle)|favor\w* (the|his|her|your|one) (leg|foot|side|ankle)|(can't|cannot) (walk|put weight|stand)|won't (hold|take) (your|his|her) weight|a leg that will not|the leg (gives|goes|drags|won't)|hop\w* (on|along|to|back|across))", 'limp'),
    (r"(tend\w* (the|a|to the) fire|feed\w* the fire|stok\w*|keep\w* the fire|pok\w* the fire|build\w* (up )?(a|the) fire|bank\w* the fire|the fire (needs|wants|dies|goes out|burns low|has to)|add\w* (wood|a log|logs|branches|fuel|sticks) (to|on)|more wood|kindling on|throw\w* (wood|a log|logs|another log|branches|fuel|sticks) on|(camp|the )?fire (going|alive|lit|burning))", 'tend'),
    (r"(track\w*|follow\w* (the|a|its|their|his|her) (trail|tracks|prints|footprints|blood|scent|marks|hoof)|read\w* the ground|the hunt\b|hunt\w*|stalk\w*|trail\w* (it|them|the)|kneel\w* (at|by|over) the ground|check\w* the (ground|prints|tracks|mud|snow|dust|dirt)|study\w* the (ground|prints|tracks|mud|snow|dirt)|(prints|tracks|footprints|hoofprints|pawprints) in the|find\w* (tracks|prints|footprints|the trail|a trail|droppings|dung|scat)|sniff\w*|crouch\w* (over|by|at) the)", 'track'),
    (r"(brush\w* (the|it|off|away|dirt|dust|sand|soil|earth|away)|sweep\w* (the dirt|the dust|the sand|it|away|off|back)|dust\w* (it|off|the|away|down)|uncover\w*|excavat\w*|unearth\w*|wip\w* (it|the dirt|the dust|the mud|the sand|off|away|clean)|blow\w* (the dust|the sand|the dirt|it) (off|away)|clear\w* (the|away the) (dirt|dust|sand|soil|earth|mud|debris|rubble)|dig\w* (it|them|him|her|the) (out|free|up|clear)|scrap\w* (the|away the|off the) (dirt|dust|sand|soil|mud|rust|ice)|find\w* (a|an|the|it|them|something|bones?|a skull|a tooth|teeth|a fossil|a skeleton|a shell)|found (a|an|the|it|them|something|bones?|a skull|a tooth|teeth|a fossil|a skeleton|a shell))", 'brush'),
    (r"(gather\w*|forag\w*|pick\w* (berries|fruit|plants|nuts|roots|leaves|flowers|mushrooms|greens|herbs|apples|the last)|collect\w*|harvest\w*|glean\w*|root\w* (around|about|through)|strip\w* (the|a) (bush|tree|branch|vine)|dig\w* (for|up) (roots|tubers|bulbs|worms|clams|shellfish)|scaveng\w*|rummag\w*|scour\w* (the|for)|comb\w* (the|through)|hunt\w* (for|through) (food|scraps|anything|supplies)|find\w* (food|anything to eat|something to eat|scraps|supplies|water))", 'gather'),
    (r"(carr\w* (everything|the pack|the bundle|it all|supplies|water|wood|the load|a load|the bag|the bags|bags|the box|boxes|the crate|crates|the rest|what (you|he|she|they) can|all (you|he|she|they) can|what is left|what's left|the children's|the baby's|the tent|the food|the sack|sacks|a sack|logs|branches|firewood|the body|the wounded|the injured|the stretcher)|lug\w*|haul\w* (it|the|a|them|everything|supplies|water|wood)|shoulder\w* (the|a|your|his|her)|load\w* (up|the|it|them|everything)|pack\w* (up|the|it|them|everything|a bag|bags|the car|the truck|light|heavy)|mov\w* (out|on|camp|house|north|south|east|west|inland|away)|set\w* (off|out)|migrat\w*|trek\w*|the long walk|walk\w* (for|north|south|east|west|miles|all|inland|uphill|day and night|until|days|weeks)|on (your|his|her|their) back\b|everything (you|he|she|they) own|bag\w* on (your|his|her|their) (back|shoulder|shoulders)|rucksack|backpack|suitcase\w*|the tent\b|supplies\b|provisions)", 'carry'),
    (r"(help\w* (him|her|them|up|you|the|each|one another|an old|a stranger|the injured|the hurt|the wounded|the old|the kid|the child)|support\w* (him|her|them|you|the)|lift\w* (him|her|them|you) (up|out|off|onto|to|clear|free)|carr\w* (him|her|them|you) (out|to|up|down|home|across|back|clear|through|off|in)|prop\w* (him|her|them|you) up|hold\w* (him|her|them|you) up|drag\w* (him|her|them|you) (out|to|back|clear|free|up|in|through|off)|pull\w* (him|her|them|you) (out|up|clear|free|back|in|through|off|to)|shoulder\w* (him|her|them|you)|arm (over|around|round) (your|his|her|their) (shoulder|shoulders|neck)|lean\w* on (you|him|her|them|each other)|get\w* (him|her|them|you) (up|out|to|home|back|clear|free|through)|pick\w* (him|her|them|you) up|haul\w* (him|her|them|you) (up|out|clear|free|back|in|over)|rescu\w* (him|her|them|you|the)|save\w* (him|her|them|you|the|a))", 'help'),
    (r"(teach\w*|show\w* (him|her|them|you|the (child|kid|boy|girl|young|others|rest|new)) (how|the|what|where|a)|train\w* (him|her|them|you|the)|instruct\w*|demonstrat\w*|pass\w* (it|the skill|the knowledge|this|that) (on|down)|learn\w* (it|this|that|how) from|hand\w* (it|the skill|this|that) down|generation to generation|the (young|old|elders?) (learn|watch|show|teach)|apprentic\w*|explain\w* (how|the trick|the knack|the way))", 'teach'),
    (r"(watch\w* (him|her|them|closely|and learn|every move|his|her|their|the (old|master|elder|expert))|learn\w* (by|from|how|the)|copy\w* (him|her|them|it|the move|every)|imitat\w*|mimic\w*|stud\w* (him|her|them|his|her|their) (hands|moves|every)|pay\w* attention|take\w* (it|notes|note|it all) in|observ\w* (him|her|them|the))", 'watch'),
    (r"(shiver\w*|(you|he|she|they|we) (shake|shakes|shiver|shivers|tremble|trembles|are shaking|is shaking|are shivering|is shivering)|(shaking|shivering|trembling) (with|from|in) (the )?cold|shak\w* with (the )?cold|freez\w*|frostbit\w*|teeth chatter\w*|numb\b|hypotherm\w*|hug\w* (yourself|himself|herself|themselves)|arms (wrapped|tight|around) (round|around|yourself|himself|herself|themselves|your|his|her|their) (body|chest|self|selves|ribs|middle)|(so|too|bitterly|deadly|deathly|dangerously) cold|the cold (bites|gets|takes|comes|goes|reaches|creeps|eats)|cold (in|to|through) (your|his|her|the) (bones|core|marrow|skin|clothes)|below (zero|freezing)|minus \w+|trembl\w* with cold|blue (lips|fingers|hands)|chatter\w*|goosebumps|shudder\w*|can't (feel|stop) (your|his|her|the|shivering|shaking))", 'shiver'),
    (r"(blow\w* (on|into|onto) (your|his|her|their) hands|warm\w* (your|his|her|their) hands|cup\w* (your|his|her|their) hands|breath\w* (out|into|onto|on) (your|his|her|their|the) (hands|fingers|palms)|breath (in the air|clouds|fogs|mists|steams|hangs|smokes)|see\w* (your|his|her|their) breath|breath (is|comes out) (white|visible|a cloud|as a cloud)|rub\w* (your|his|her|their) hands)", 'breath'),
    (r"(touch\w*|feel\w* (the|for|along|around|across|your way|his way|her way)|press\w* (a|your|his|her|the) (hand|palm|fingers?) (on|against|to|flat|into)|lay\w* a hand|put\w* (a|your|his|her) hand (on|against|flat|to|over|out)|test\w* the (ice|ground|water|surface|rail|door|handle)|tap\w* (the|it|on|at)|strok\w*|pat\w* (the|it|him|her|them)|run\w* (a|your|his|her) (hand|finger|fingers|palm) (over|along|across|down|up|through)|hand (on|against|flat on|to) the (wall|ice|glass|ground|door|window|rock|bark|trunk|hull|metal|cold|surface|water)|palm (on|against|flat on|to) the|fingertips? (on|against|to)|(is|feels|goes|turns) (cold|warm|hot|wet|dry|rough|smooth|sticky|solid|hard|soft) (to the touch|under (your|his|her) (hand|palm|fingers))|the ice (is|holds|creaks|cracks|groans) under)", 'touch'),
    (r"(scoop\w*|a handful of (snow|sand|earth|dirt|soil|water|ash|seeds|grain)|dig\w* (your|his|her|their|both) hands into|grab\w* (a|some|a fistful of|two handfuls of) (snow|sand|earth|dirt|soil|mud|ash)|fill\w* (your|his|her|their) hands with|pack\w* (a|the) snowball|snowball\w*|pick\w* up (a|some|a handful of) (snow|sand|earth|dirt|soil|ash|gravel)|cup\w* (the|some|a little) (water|snow|sand)|sift\w* (it|the|through)|let\w* it (run|fall|trickle) through (your|his|her) fingers)", 'scoop'),
    (r"(pick\w* (it|them|something|that|this|one|up|the|a|an|his|her|your)|lift\w* (it|the|a|an|them|one|this|that|something)|retriev\w*|tak\w* (it|the|a|an|one|them|this|that|something|what|whatever) (from|off|out|down|up|and)|reach\w* (for|down|in|into|out|under|behind|up for|over for|across for)|find\w* (it|them|a|an|the|one|something)|found (it|them|a|an|the|one|something|this|that)|hold\w* (it|them|the|a|an|one|this|that|something) (up|out|in|to|at|against|close|still|steady)|examin\w* (it|them|the|a|an|one)|inspect\w* (it|them|the|a|an|one)|turn\w* (it|them|one|the) (over|round|around|in (your|his|her) hands?)|weigh\w* (it|them|one) in|grab\w* (it|them|the|a|an|one|this|that|something|whatever|what)|snatch\w* (it|them|the|a|an|up)|pluck\w*|fish\w* (it|them|the|a|an|one|something) (out|from)|unwrap\w*|unpack\w*|open\w* (it|the|a|an|one|this|that) (up|and|to|,)|dig\w* (it|them|one|the) out|bend\w* (down|over) (and|to|for)|stoop\w*|kneel\w* (and|to|down and) (pick|lift|take|grab|find|examine|look))", 'pickup'),
    (r"(push\w* (the|a|it|against|open|through|on|hard|back|at|forward|with|until|as|and|,)|shov\w* (the|a|it|against|open|hard|at|with)|heav\w* (the|a|it|against|at|on|with|until)|forc\w* (the|it|a|open|your way|his way|her way|their way|through)|ram\w* (the|it|a|into|against)|barg\w* (through|into|the|past)|lean\w* on (the|a|it)|strain\w* (against|at|to)|wrench\w*|shoulder\w* (the|a|it|through|open|against|into)|the door (will not|won't|is stuck|is jammed|is blocked|does not move|doesn't move|holds|gives)|(will not|won't|doesn't|does not) (budge|move|open|give|shift)|budg\w*|try\w* (to open|the door|the handle|the hatch|the window|again|the lock|to move|to shift|to lift)|pull\w* (the|a|it|at|on|against|hard|with|open|back|up|free|off|away|down|until|as|and|,)|tug\w*|yank\w*|haul\w* (on|at|the|it|back|up|open)|drag\w* (the|a|it|them|back|out|off|away|up|down|across|along|clear))", 'push'),
    (r"(dig(s|ging)?\b|dug\b|shovel\w*|burrow\w*|excavat\w*|scrap\w* (a|the|at|out|away|down|through)|tunnel\w*|bur(y|ies|ied|ying)|dig(s|ging)? (a|the) (hole|pit|trench|grave|ditch)|claw\w* (at|through|into) the (ground|earth|dirt|soil|snow|sand|rubble)|clear\w* (the|a) (path|way|road|drive|door|entrance) (of|through|in)|hollow\w* out|plant\w* (the|a|seeds?|it|them|potatoes|crops|a tree|trees|a garden))", 'dig'),
    (r"(fish\w*|spear\w* (a|the|for) fish|catch\w* (a|the|some|any|enough|no) fish|angl\w*|net\w* (a|the|some|fish)|the catch\b|at the water(s)? edge with|by the (river|lake|stream|water|shore) with (a|the) (spear|stick|line|net|rod))", 'fish'),
    (r"(sew\w*|stitch\w*|mend\w*|patch\w* (it|the|a|them|up|your|his|her|their)|thread\w*|knit\w*|tie\w* (it|the|a|them|off|up|down|back|together|around|round|on)|knot\w*|bind\w* (it|the|them|up|together|around|round)|wrap\w* (it|the|a|them|your|his|her|their|yourself|himself|herself|themselves) (in|with|around|round|up|tight|tighter)|lac\w* (it|the|them|up)|weav\w*|braid\w*|plait\w*|hem\w*|darn\w*|cut\w* (the|a|some|strips of|a length of) (cloth|hide|leather|rope|cord|string|fabric|thread|wool|sinew)|needle and|bone needle|a needle\b)", 'sew'),
    (r"(huddl\w*|crowd\w* (together|round|around|in|close|into)|gather\w* (round|around|close|together|in)|sit\w* close|shoulder to shoulder|pack\w* (in|together|close)|squeez\w* (in|together|close|up)|cram\w*|press\w* together|body heat|share\w* (the|their|your|our|a) (warmth|heat|blanket|coat|fire)|for (the )?(warmth|heat)|close together|the whole family (in|under|around|round|by)|everyone (in|under|around|round|by) (the|one|a) (fire|blanket|bed|room|tent|car|corner)|all (of you|of them|of us) (in|under|around|round|by) (the|one|a)|together (under|in|by|around|round) (the|one|a) (blanket|fire|bed|room|tent|car|corner))", 'huddle'),
    (r"(hurt\w*|injur\w*|in (agony|pain)|clutch\w* (your|his|her|the|their|a|at (your|his|her|the|their)) (leg|ankle|knee|foot|arm|side|chest|stomach|belly|shoulder|hand|wrist|ribs|hip|thigh|shin|calf)|twist\w* (an|your|his|her|the|their) (ankle|knee|foot)|sprain\w*|groan\w*|winc\w*|nurs\w* (a|the|his|her|your|their) (leg|arm|wound|ankle|knee|foot|hand|wrist|shoulder|ribs)|the pain|it hurts|screams? of pain|(broken|broke|breaks|fractured|snapped|crushed|smashed|shattered|bleeding|bloody|swollen|useless|mangled|torn) (leg|ankle|knee|foot|arm|shoulder|hand|wrist|ribs|hip|thigh|shin|toes?|fingers?|bone|bones)|(leg|ankle|knee|foot|arm|shoulder|hand|wrist|ribs|hip) (is|was|are|were|gets|got|goes|went) (broken|snapped|crushed|smashed|shattered|torn|swollen|useless|numb|dead|black|blue|white|mangled)|bleed\w*|the (wound|cut|gash|bite|burn|fracture|break)\b|wound\w*|gash\w*|hold\w* (your|his|her|the|their) (leg|ankle|knee|foot|arm|side|chest|stomach|belly|shoulder|hand|wrist|ribs|hip|head) (and|,|as|while|tight|still)|sit\w* (down )?(on|in|by|at|against) (the|a) .{0,20}(hurt|injured|bleeding|broken|wounded|in pain|holding|clutching)|(can't|cannot) (get up|stand|stand up|move (your|his|her|the) (leg|arm|foot|hand|toes|fingers))|stay\w* (down|where (you|he|she|they) (fell|are|is|landed)))", 'hurtsit'),
    (r"(dress\w* (the|a|his|her|your|their|it) (wound|cut|leg|foot|arm|hand|gash|bite|burn|stump)|bandag\w*|patch\w* (him|her|them|you|it) up|splint\w*|clean\w* (the|a|his|her|your|their|it) (wound|cut|gash|bite|burn)|stitch\w* (the|him|her|you|it|a|his|her|your) (wound|cut|gash|up|closed|shut|leg|arm|hand|head)|treat\w* (him|her|them|you|it|the wound|the cut|the burn|the bite|the injury|the leg|the arm)|tape\w* (up|the|his|her|your|their) (leg|arm|ankle|wrist|knee|foot|hand|ribs|it)|pack\w* (it|the wound|the cut|the gash) with|press\w* (on|down on|a cloth on|a rag on|a hand on) (it|the wound|the cut|the gash)|stop\w* the (bleeding|blood)|tourniquet|set\w* (the|his|her|your|their|a) (bone|leg|arm|break|fracture)|kneel\w* (at|by|beside|over) (him|her|them|you|the (body|wounded|injured|patient|leg|foot|arm))|check\w* (him|her|them|you) over|look\w* (at|after) (his|her|their|your|the) (leg|arm|foot|hand|wound|cut|ankle|knee|injury|injuries)|see\w* to (him|her|them|it|the wound|the cut|the leg)|tend\w* (to )?(him|her|them|you|the (wounded|injured|sick|hurt|patient|wound|cut|leg))|hold\w* (him|her|them|you) (down|still)|pin\w* (him|her|them|you) down|cauteris\w*|cauteriz\w*|amputat\w*|honey|moss|salve|poultice|antiseptic|a compress|ice on (it|the|his|her|your))", 'dress'),
    (r"(wak\w* (up|him|her|them|you|to|with|in|at|and|,|from)|woke\b|woken|waken\w*|stir\w* (and|,|in|awake|at)|rous\w*|get\w* up (and|,|from|off|slowly|at|to)|sit\w* (up|bolt upright)|bolt upright|eyes (open|snap open|flick open)|open\w* (your|his|her|their) eyes|com\w* (round|to|awake)|first light|dawn (comes|breaks|and)|the alarm (goes|rings|sounds)|(in the|by|next|come) morning|morning (comes|arrives|breaks))", 'wake'),
    (r"((am|is|are|was|were|be|been|get|gets|got|getting|feel|feels|felt|feeling|go|goes|went|become|becomes|became|turn|turns|turned) (very |so |too |suddenly |violently |quite |pretty )?(sick|ill|nauseous|queasy|dizzy|faint|weak|feverish|green)|vomit\w*|throw\w* up|threw up|retch\w*|nause\w*|queas\w*|gag\w*|heav\w* (into|over|up)|puk\w*|poison\w*|cramp\w*|doubl\w* (over|up)|stomach (turns|churns|cramps|heaves|rebels|empties|is|goes)|guts? (turn|churn|cramp|heave|twist)|diarrh\w*|dysenter\w*|fever\w*|delirium|the runs\b|food poisoning|bad (water|meat|food|mussels|fish|berries|mushrooms))", 'sick'),
    (r"(mak\w* (a )?fire|start\w* (a|the) fire|light\w* (a|the) fire|rub\w* (two |the )?sticks|spark\w*|strik\w* (a|the) (flint|spark|match|light)|kindl\w*|bow drill|fire drill|friction|get\w* (a|the) (fire|flame) going|blow\w* on the (ember|tinder|spark|embers|coals|glow)|tinder|coax\w* (a|the) (flame|fire|ember|spark)|the first (flame|spark|smoke)|smoke, then|catch\w* (light|fire|alight)|nurs\w* (a|the) (flame|spark|ember)|a match|matches|lighter|fire (from|out of|with) (nothing|two sticks|friction|flint|a bow|sparks))", 'firedrill'),
    (r"(the (shelves|shelf|aisles?|supermarket|store|shop|grocer\w*|checkout|tills?|counter)|shop\w* (for|at|until|till)|shopping|stock\w* up|bu(y|ys|ying|ought) (food|water|supplies|everything|what|whatever|bread|milk|tins|cans|batteries|candles|fuel|petrol|gas|a|the|some|more|enough)|queu\w*|panic.?bu\w*|the tills?|ration\w* (out|the|what)|sold out|nothing left (on|in) the|empty (shelf|shelves|store|shop|supermarket|aisles?)|the last (loaf|tin|can|bottle|pack|bag|box) (on|in|of|goes|is))", 'shop'),
    (r"(burn\w* (the|their|your|his|her|a|our|every|any) (furniture|chair|chairs|table|tables|door|doors|books?|floorboards|fence|fences|shelves|shelf|bed|beds|wood|desk|desks|cupboard|wardrobe|banister|stairs|frames?|skirting|panelling|paneling|piano|bookshelf|bookshelves|library)|chop\w* up (the|a|their|your|his|her)|break\w* up (the|a|their|your|his|her) (chair|chairs|table|furniture|bed|desk|door|cupboard|wardrobe|floor|floorboards)|smash\w* (the|a|up the|their|your|his|her) (chair|chairs|table|furniture|bed|desk|door|cupboard|wardrobe) (for|to|and|into)|(chairs?|tables?|furniture|floorboards|books|doors|shelves|the piano) (go|goes|went|on|into|in) (on |into |to )?the (fire|flames|stove|grate|hearth)|feed\w* (the|a) (fire|stove|flames|grate) (with|the|a|their|your|his|her)|anything that (burns|will burn|would burn|can burn)|everything that (burns|will burn|would burn|can burn)|nothing left to burn)", 'burnfurniture'),
    (r"((light|lit|set fire to|burn|burns|burned|burnt|torch|torched|fire|fires|fired) (up )?(the|a|their|its) (track|tracks|rail|rails|railway|railroad|line|lines|points|switches|junction|sleepers)|fire (on|along|down|under|between|over) the (rails|tracks|line|lines|points|switches)|thaw\w* (out )?(the|a) (rails|tracks|points|line|switches|junction)|(rails|tracks|points|switches|the line) (freeze|froze|frozen|iced|ice up|iced up|seize|seized)|(kerosene|oil|petrol|fuel|diesel) (on|along|down|over|under) the (rails|tracks|line))", 'lighttracks'),
    (r"(a spit\b|the spit\b|spit.?roast\w*|roast\w* (an|the|a|whole) (ox|pig|boar|deer|lamb|sheep|goat|cow|bull|beast|animal|carcass|haunch|leg|side)|ox roast|turn\w* the (spit|crank|handle|roast|meat|carcass)|barbecu\w*|grill\w*|cook\w* (the|an|a|over|on|meat|dinner|supper|breakfast|it|them|what|whatever)|on the (fire|flames|coals|embers|spit|grill|griddle|hearth) (for|until|till|to|and|,)|over (the|an open|a) (fire|flame|flames|coals|embers|hearth) (for|until|till|to|and|,)|the meat (cooks|roasts|sizzles|spits|crackles|turns|browns|chars|burns|is|smells)|(fat|juice|juices) (drips|drip|hisses|hiss|spits|spit) (into|onto|on|in) the (fire|flames|coals|embers)|frost fair|the fair\b)", 'turnspit'),
    (r"(print\w*|the press\b|press (the|a) lever|pull\w* the lever|publish\w*|newspaper\w*|pamphlet\w*|poster\w*|leaflet\w*|the ink\b|ink (and|on|is|goes|dries|smudges|runs)|typeset\w*|(the|a) (broadsheet|broadside|flyer|flyers|handbill|handbills|gazette|tract|tracts|edition|headline|headlines|front page)|(the|a) (paper|papers) (say|says|said|print|prints|printed|report|reports|reported|run|runs|ran)|hot off the|set\w* the type|press\w* (a|the|another|one more|the next) (sheet|page|copy|run))", 'printpress'),
    (r"(rais\w* (a|the|your|his|her|their|our) (glass|goblet|cup|toast|mug|tankard|drink|flagon)|a toast\b|toast\w* (to|the|him|her|them|you|each|one another|the new|the old|the dead|the living)|cheers\b|lift\w* (a|the|your|his|her|their|our) (glass|goblet|cup|mug|tankard|drink|flagon)|(the|a|his|her|your|their) (wine|beer|ale|mead|brandy|whisky|whiskey|gin|rum|champagne|cider|port|sherry) (is|was|has|had|freezes|froze|frozen|turns|turned|solid|in|to)|pour\w* (a|the|out|it|yourself|himself|herself|them|him|her|you|some|more|another|wine|beer|ale|mead|brandy|whisky|whiskey|gin|rum|champagne|cider|port|sherry|a drink|drinks)|(drinks|a drink|glasses|goblets|cups|tankards|the bottle) (go|goes|come|comes|are|is|round|around|up|raised|lifted|clink|clinked|passed)|clink\w*|to (your|his|her|their|our) health|drink\w* to (the|him|her|them|you|each|one another|that|it|this|your|his|her|their|our)|the (party|feast|banquet|celebration|wedding|festival|dinner|ball|reception|revels|revelry)\b)", 'raiseglass'),
    (r"(walk\w* (the|a|your|his|her|their|our) (dog|dogs|horse|horses|animal|animals|pony|donkey|mule|goat|goats|sheep|cow|cows|cattle|camel|camels|llama|llamas|reindeer|herd|flock|beast|beasts|ox|oxen|bull|pig|pigs)|lead\w* (the|a|your|his|her|their|our|it|them|him|her) (dog|dogs|horse|horses|animal|animals|pony|donkey|mule|goat|goats|sheep|cow|cows|cattle|camel|camels|llama|llamas|reindeer|herd|flock|beast|beasts|ox|oxen|bull|pig|pigs|by the|on a|along|out|in|home|back|away|through|across|up|down|to)|(a|the|on a|with a|by a|by the|with the|on the) (rope|halter|lead|leash|bridle|reins|tether|line) (to|in|on|round|around|and|,|behind|from)|tether\w*|herd\w* (the|them|it|a|your|his|her|their|our|sheep|cattle|goats|cows|reindeer|horses|pigs|animals|the flock|the herd)|driv\w* (the|a|your|his|her|their|our) (herd|flock|cattle|sheep|goats|cows|horses|animals|reindeer|pigs|oxen|beasts|livestock|stock)|(the |a |your |his |her |their |our )?(horse|horses|dog|dogs|animal|animals|pony|donkey|mule|goat|goats|sheep|cow|cows|cattle|camel|camels|llama|llamas|reindeer|herd|flock|beast|beasts|ox|oxen|bull|pig|pigs|livestock) (follows?|following|followed|trails?|trailing|trailed|behind|plods?|plodding|plodded|walks? behind|walking behind|walked behind|comes? (along|behind|after)|coming (along|behind|after)|came (along|behind|after)|on (a|the) (rope|halter|lead|leash|line|tether)|in tow))", 'lead'),
    (r"((push|pushes|pushing|pushed|shove|shoves|shoving|shoved|rock|rocks|rocking|rocked|heave|heaves|heaving|heaved|free|frees|freeing|freed|dig out|digs out|digging out|dug out) (the|a|your|his|her|their|our|my) (car|truck|van|bus|lorry|vehicle|jeep|pickup|suv|4x4|taxi|cab|ambulance|tractor|trailer|caravan|motorhome|rv|minibus|coach)|stuck in (the|a) (snow|mud|sand|drift|ditch|drifts|slush|ice)|(car|truck|van|bus|lorry|vehicle|jeep|pickup|suv|taxi|cab|ambulance|tractor|trailer|caravan|coach) (is|was|gets|got|sits|sat|stuck|stalls|stalled|won't|will not|doesn't|does not|dies|died|slides|slid|spins|spun|skids|skidded|bogged|buried|wedged|jammed|in the ditch|in a ditch|off the road|on its side|nose down|nose first)|wheels? (spin|spins|spinning|spun|whine|whines|whining|whined|dig in|digging in|dug in)|tow(s|ed|ing)? (it|the|a|them|out|away|him|her|you)|a tow (truck|rope)|jump.?start\w*|the engine (won't|will not|doesn't|does not|dies|died|coughs|coughed|turns over|turned over|catches|caught|stalls|stalled|is dead|is frozen|freezes|froze)|(battery|batteries|the battery) (is|was|are|were|dead|flat|died|dies|gone|frozen|froze))", 'pushtruck'),
    (r"(walk\w* in|enter\w*|arriv\w*|com\w* (in|through|into|along|down|up|round|around|over|back|home)|step\w* (in|inside|through|into|out|onto|forward|up|down|off|over|back|across)|go(es|ing)? (in|inside|into|through) (?!(that|this|it|him|her|them|you|with|what|everything|all|a lot|the (list|checklist|questions|form|risks|history|motions|day|night|same|whole|roof|floor)))|get\w* (in|to|there|home|inside|through|out|off|on|down|up|across|to the)|reach\w* (the|a|home|it|them|there|safety|high|higher|shore|land|the shore|the top|the door|the street|the road|the car|the beach|the water)|turn\w* up|show\w* up|appear\w*|walk\w*|stroll\w*|wander\w*|pac\w* (the|up|back|around|round|about)|march\w*|head\w* (to|for|down|up|out|back|home|inside|outside|in|off|over|across|toward|towards|into|through|along)|cross\w*|climb\w*|go(es|ing)? (to|down|up|out|back|home|outside|over|across|along|off|round|around|past|toward|towards) (?!(that|this|it|him|her|them|you|with|what|everything|all|a lot|the (list|checklist|questions|form|risks|history|motions|day|night|same|whole|roof|floor|top|edge|limit|wire|line)))|went (to|down|up|out|back|home|outside|over|across|along|off|round|around|past|toward|towards|in|inside|into|through) (?!(that|this|it|him|her|them|you|with|what|everything|all|a lot|the (list|checklist|questions|form|risks|history|motions|day|night|same|whole|roof|floor|top|edge|limit|wire|line)))|gone (to|down|up|out|back|home|inside|outside|through|over|across|along|off|on|round|around|in|past)|leav\w*|left (the|for|home|town|the house|the room|the beach|the car|him|her|them|it|early|late|before|after|at|as|and|,)|exit\w*|approach\w*|follow\w* (him|her|them|you|the|a|it|us|me|along|behind|on|through|down|up|into|out|across)|lead\w* (you|him|her|them|us|me|the way) (to|in|down|through|out|up|along|across|into|over|back|home)|(walk|stroll|wander|march|head|step|climb|cross|make (your|his|her|their|our) way|find (your|his|her|their|our) way|pick (your|his|her|their|our) way|drive|cycle|ride|jog|hike|trudge|wade|slog|struggle|push|fight|thread|edge|inch|creep|sneak|slip|dart|hurry|rush|stride|stomp|storm|stumble|shuffle|drift|stagger|limp|hobble|crawl|swim|run|sprint|race|dash|bolt|flee|escape|paddle|row|sail)\w* (in|out|into|through|across|along|over|down|up|back|home|away|off|on|past|toward|towards|to|from|round|around|inside|outside|forward|onward|onwards|ahead|behind|beyond|below|above|beneath|under|between|among|amongst|amid|amidst|beside|by|near|nearer|closer|further|farther|nearby|next|onto|upon|via|beside|alongside|opposite|against|about|after|before|until|till|as far as|all the way)|on (your|his|her|their|our) way|en route|(a|the) (walk|stroll|wander|march|hike|trek|trudge|slog|journey|trip|drive|ride|crossing|climb|descent|ascent|route|road|path|track|trail|way) (to|in|into|through|across|along|over|down|up|back|home|away|off|out|past|toward|towards|from|round|around|inside|outside|forward|onward|onwards|ahead|behind|beyond|below|above|beneath|under|between|among|amongst|amid|amidst|beside|by|near|nearer|closer|further|farther|nearby|next|onto|upon|via|alongside|opposite|against|about|after|before|until|till|as far as|all the way|is|was|takes|took|begins|began|starts|started|ends|ended)|corridor|hallway|the doors? (open|opens|opened|swing|swings|swung|slide|slides|slid|close|closes|closed|shut|shuts|bang|bangs|banged|slam|slams|slammed)|through the doors?|down the (corridor|hall|hallway|stairs|street|road|path|track|trail|beach|slope|hill|mountain|valley|aisle|passage|tunnel|ramp|steps|lane|alley|avenue|boulevard|highway|motorway|freeway|main street|high street)|up the (corridor|hall|hallway|stairs|street|road|path|track|trail|beach|slope|hill|mountain|valley|aisle|passage|tunnel|ramp|steps|lane|alley|avenue|boulevard|highway|motorway|freeway|main street|high street)|along the (corridor|hall|hallway|street|road|path|track|trail|beach|shore|coast|river|bank|ridge|wall|fence|line|edge|front|promenade|pier|jetty|quay|dock|wharf|harbour|harbor|seafront|waterfront|boardwalk|esplanade|aisle|passage|tunnel|ramp|lane|alley|avenue|boulevard|highway|motorway|freeway|main street|high street)|out (of|onto|into|to) the (street|road|car park|parking lot|lot|garden|yard|field|beach|sand|water|sea|open|air|night|day|light|dark|cold|snow|rain|sun|street|road)|into the (street|road|car park|parking lot|lot|garden|yard|field|beach|sand|water|sea|open|air|night|day|light|dark|cold|snow|rain|sun|room|house|building|hospital|theatre|theater|ward|bay|corridor|hall|hallway|lift|elevator|car|truck|van|bus|train|boat|ship|plane|helicopter|cave|forest|wood|woods|trees|hills|mountains|valley|desert|jungle|river|lake|ocean|surf|waves|crowd|dark|darkness|unknown|distance|fog|mist|smoke|dust|storm|blizzard|wind|rain|snow|night|morning|evening|dawn|dusk|sunset|sunrise|sun|light|shade|shadow|shadows))", 'enter'),
    (r"(sit\w* (down|on|in|by|at|back|there|still|with|and|,|beside|next|near|against|under|cross|quietly|in silence|for|until|till|while|as)|sat\b|sitting\b|seated|rest(s|ed|ing)?|relax(es|ed|ing)?|loung\w*|sunbath\w*|lie\w* back|tak\w* a seat|park\w* (yourself|himself|herself|themselves)|on (a|the) (bench|chair|seat|step|steps|wall|rock|log|kerb|curb|sand|grass|ground|floor|towel|blanket|deckchair|sunbed|lounger)|in (a|the) (chair|seat|armchair|deckchair|sunbed|lounger|sand|grass)|day at the beach|a (picnic|barbecue|bbq|cookout|lazy|slow|quiet|perfect|normal|ordinary|nice|lovely|beautiful|warm|hot|sunny) (day|afternoon|morning|evening|sunday|saturday)|towel\w*|sunscreen|sun cream|ice cream|sandcastle\w*|sunglasses|deck.?chair|nothing to do|nothing happens|nothing is happening|kill\w* time|hang\w* (out|around|about)|chill(s|ed|ing)?|laz(y|ing|ed)|idl(e|es|ing|ed)|doz\w* (in|on|under)|snooz\w*|catch\w* (some|the) (sun|rays))", 'sitsand'),
    (r"(carr\w* (the|a|your|his|her|their|my|our) (kid|kids|child|children|baby|boy|girl|son|daughter|toddler|infant|little one|little ones)|pick\w* (up )?(the|a|your|his|her|their|my|our) (kid|kids|child|children|baby|boy|girl|son|daughter|toddler|infant|little one|little ones)( up)?|scoop\w* (up )?(the|a|your|his|her|their|my|our) (kid|kids|child|children|baby|boy|girl|son|daughter|toddler|infant|little one|little ones)( up)?|grab\w* (the|a|your|his|her|their|my|our) (kid|kids|child|children|baby|boy|girl|son|daughter|toddler|infant|little one|little ones)|(the|a|your|his|her|their|my|our) (kid|kids|child|children|baby|boy|girl|son|daughter|toddler|infant|little one|little ones) (in|on|over|across|under) (your|his|her|their|my|our|one|both) (arms?|shoulders?|hip|back|chest)|run\w* with (the|a|your|his|her|their|my|our) (kid|kids|child|children|baby|boy|girl|son|daughter|toddler|infant|little one|little ones)|(the|a|your|his|her|their|my|our) (kid|kids|child|children|baby|boy|girl|son|daughter|toddler|infant|little one|little ones) (on|over|across) (your|his|her|their|my|our) (shoulder|shoulders|hip|back)|(get|gets|getting|got|take|takes|taking|took|bring|brings|bringing|brought|haul|hauls|hauling|hauled|drag|drags|dragging|dragged|sweep|sweeps|sweeping|swept|lift|lifts|lifting|lifted|hoist|hoists|hoisting|hoisted|snatch|snatches|snatching|snatched|swing|swings|swinging|swung|throw|throws|throwing|threw) (the|a|your|his|her|their|my|our) (kid|kids|child|children|baby|boy|girl|son|daughter|toddler|infant|little one|little ones) (up|out|off|away|clear|onto|over|across|into|inside|upstairs|to safety|to higher|to high|to the|in your|in his|in her|in their|in my|in our|under your|under his|under her|under their|under my|under our|onto your|onto his|onto her|onto their|onto my|onto our))", 'carrykid'),
]
VERBS = [(re.compile(r"(?<![a-z])(?:" + p + r")(?![a-z])", re.I), a) for p, a in _V]

# a clause that denies the verb does not stage it
_NEG = re.compile(r"\b(not|cannot|can't|never|no|nobody|without|don't|doesn't|didn't|won't|wouldn't|couldn't|nothing|none|neither|nor)\s+(\w+\s+){0,3}$", re.I)

# the lying family: a posture, held until something lying-ish ends it
LYING = {'lietable', 'oxymask', 'countdown', 'intubated', 'aware', 'gripfail', 'stillchest', 'armdrop', 'lieice'}
LYING_EXIT = {'wakebed', 'sitbed', 'gown', 'wake'}
LYING_OK = LYING | LYING_EXIT       # the only actions a lying person can take next
BED = {'wakebed', 'sitbed', 'shiverbed', 'liebed', 'blanketed'}   # in a bed, awake or not
# what a standing action becomes when the person is on the table / in a bed
POSTURE_MAP = {'shiver': 'shiverbed', 'wake': 'wakebed', 'sitsand': 'lietable', 'cower': 'gripfail', 'listen': 'aware',
               'breath': 'oxymask', 'gaze': 'lietable', 'sick': 'armdrop', 'hurtsit': 'gripfail', 'huddle': 'blanketed',
               'talk': 'lietable', 'shrug': 'gripfail', 'grieve': 'aware', 'checkphone': 'lietable'}
BED_MAP = {'shiver': 'shiverbed', 'gaze': 'sitbed', 'talk': 'wakebed', 'listen': 'wakebed', 'sick': 'sitbed', 'grieve': 'sitbed',
           'checkphone': 'sitbed', 'huddle': 'blanketed', 'sitsand': 'sitbed', 'wake': 'wakebed', 'cower': 'shiverbed',
           'breath': 'shiverbed', 'shrug': 'sitbed', 'eat': 'sitbed', 'drink': 'sitbed', 'pickup': 'sitbed', 'touch': 'sitbed'}
# actions that get somebody out of a bed (never off the table: that takes the tube out first)
STAND_UP = {'gown', 'enter', 'flee', 'carry', 'limp', 'push', 'help', 'shop', 'pushtrolley', 'wave_at', 'fall', 'stumble',
            'tumble', 'brace', 'cover', 'crawl', 'hang', 'dragged', 'slide', 'float', 'sink', 'throw', 'thrust', 'carrykid'}


def posture_next(current, action):
    """(action to draw, posture afterwards) for somebody in `current` posture doing `action`."""
    if not current:
        return action, (action if action in LYING or action in BED else None)
    if current in LYING:
        if action in LYING:
            return action, action
        if action in LYING_EXIT:
            return action, (action if action in BED else None)
        m = POSTURE_MAP.get(action)
        return (m, m) if m else (current, current)
    # in a bed
    if action in BED or action in LYING:
        return action, action
    if action in STAND_UP:
        return action, None
    m = BED_MAP.get(action)
    return (m, m) if m else (current, current)


# things that happen TO the patient: the hero does them, whoever the sentence
# names as doing it ("the dentist put a man to sleep")
PATIENT_ACTIONS = LYING | BED | {'gown', 'wake', 'sitbed'}
# what people do when a THING does something: the phones buzz, the sound
# arrives, the sky lights up, the sea pulls back - everybody on stage reacts
REACT_ACTIONS = {'checkphone', 'listen', 'pointup', 'gaze', 'cover', 'brace', 'cower', 'shiver', 'stumble', 'holdon', 'shrug', 'grieve'}
# things done TO the patient, by somebody with a job; the roles that do them
STAFF_ACTIONS = {
    'syringe': ('anaesthetist', 'doctor', 'nurse'), 'tapehand': ('nurse', 'anaesthetist', 'doctor'),
    'cut': ('surgeon', 'doctor'), 'pressbutton': ('anaesthetist', 'nurse', 'doctor'), 'attend': ('anaesthetist', 'doctor', 'nurse', 'paramedic'),
    'watchmonitor': ('nurse', 'anaesthetist', 'doctor', 'scientist', 'pilot'), 'holdcloth': ('doctor', 'anaesthetist', 'surgeon'),
    'pushtrolley': ('porter', 'nurse'), 'dress': ('nurse', 'doctor', 'paramedic', 'friend', 'partner', 'mother'),
    'help': ('friend', 'partner', 'stranger', 'lifeguard', 'paramedic'), 'teach': ('elder', 'teacher', 'hunter', 'father', 'mother'),
}

# ---------------------------------------------------------------- subjects
_PRON_YOU = re.compile(r"\b(you|your|yours|yourself|you're|you've|you'll|you'd)\b", re.I)
_PRON_I = re.compile(r"\b(i|me|my|mine|myself|i'm|i've|i'll|i'd)\b", re.I)
_PRON_3 = re.compile(r"\b(he|him|his|himself|she|her|hers|herself|they|them|their|themselves)\b", re.I)
# a clause whose subject is a THING ("the wave comes in", "it goes over the
# road"): nobody walks in. Only what is done to the patient, or by staff, stands.
_THING = re.compile(r"^(?:and |but |then |so |because |as |while |when |until |now |suddenly |slowly |finally |first |next |later |only )*(?:the|a|an|this|that|these|those|its|it|every|each|another|one|two|three|some|no|nothing|everything|something|anything)\b\s*(\w*)", re.I)
_PRON_WE = re.compile(r"\b(we|us|our|ours|ourselves|everyone|everybody|all of (you|us|them)|both of (you|us|them)|the (crowd|family|others|rest|group|team|staff|whole (room|ward|theatre|theater|beach|street|town|city|family|crew|team))|people|the room\b|nobody|no one)\b", re.I)
_CLAUSE_SPLIT = re.compile(r"(?<=[.;:!?])\s+|,\s+(?=(?:and|but|then|while|as|so|because|until|when|before|after|which|who|where)\b)|\s+(?=(?:and then|then|while|as|before|after|until|because|so that|so)\s+(?:you|your|he|she|they|it|the|a|an|his|her|their|everyone|everybody|nobody|somebody|someone)\b)|,\s+", re.I)
_SOMEONE = re.compile(r"\b(somebody|someone|anyone|anybody|some (guy|man|woman|bloke|kid)|a (stranger|passer.?by|bystander))\b", re.I)


_AND_WHO = re.compile(r"\s+(?:and|but|while|as|then)\s+(?=(?:a|an|the|his|her|their|your|my|our|another|one|two|some|every|each)\s+(\w+)|(you|he|she|they|we|it|everyone|everybody|nobody|somebody|someone)\b)", re.I)


def clauses(line, names=()):
    """Split a line into the pieces that each have their own subject and verb."""
    import sets as SETS_
    s = str(line or '').strip()
    if not s:
        return []
    parts = [p for p in _CLAUSE_SPLIT.split(s) if p and not re.fullmatch(r"(and|but|then|while|as|so|because|until|when|before|after|which|who|where|and then|so that)", p, re.I)]
    out = []
    for p in parts:
        # "a dentist put a man to sleep and a surgeon cut": two doers, two clauses
        at = 0
        for m in _AND_WHO.finditer(p):
            w = (m.group(1) or m.group(2) or '').lower()
            if m.group(2) or SETS_.role_of(w) or w in names:
                piece = p[at:m.start()].strip(" ,;:.!?")
                if piece:
                    out.append(piece)
                at = m.end()
        p = p[at:].strip(" ,;:.!?")
        if p:
            out.append(p)
    return out or [s]


def verbs_in(clause):
    """[(position, action, cue word)] for every drawable verb in the clause, first first."""
    low = clause.lower()
    hits = []
    for i, (rx, a) in enumerate(VERBS):
        for m in rx.finditer(low):
            if _NEG.search(low[max(0, m.start() - 30):m.start()]):
                continue
            hits.append((m.start(), -(m.end() - m.start()), i, a, clause[m.start():m.end()].split()[0].strip(".,;:!?\"'")))
    hits.sort()
    out, seen = [], set()
    for st, _l, _i, a, c in hits:
        if st in seen:
            continue                 # the longest match at a word wins
        seen.add(st)
        if not out or out[-1][1] != a:
            out.append((st, a, c))
    return out


PREFER = {'talk': {'shrug', 'grieve', 'pointup', 'checkphone', 'wave_at', 'carrykid', 'holdon'},
          'gaze': {'pointup', 'checkphone', 'wave_at', 'carrykid'}, 'listen': {'shrug', 'checkphone', 'cover'}}
# a weak read: a big world event in the line beats it
WEAK = {'enter', 'talk', 'gaze', 'sitsand', 'shrug', 'listen', 'checkphone', 'watch', 'eat', 'drink'}


def verb_in(clause):
    """(action, cue word, position) for the first drawable verb in the clause."""
    v = verbs_in(clause)
    if not v:
        return None, None, None
    return v[0][1], v[0][2], v[0][0]


class Cast:
    """Who is who for one scene: names, roles, the hero, what was last meant by 'they'."""

    def __init__(self, names, roles, hero, set_name=None, guessed=()):
        self.names = list(names)
        self.roles = dict(roles or {})
        self.guessed = set(guessed)  # roles the set guessed, not the script: they can move
        self.hero = hero
        self.set = set_name
        self.last = None            # the last subject a clause resolved to

    def by_role(self, wanted, busy=()):
        import sets as SETS_
        if wanted in ('you', 'all', 'others'):
            return []
        hits = [nm for nm in self.names if SETS_.matches(self.roles.get(nm), wanted)]
        if hits:
            return hits
        # nobody declared: one other person on stage with no role takes it
        # (somebody with nothing to do this beat first)
        free = [nm for nm in self.names if nm != self.hero and nm not in self.roles]
        free.sort(key=lambda nm: nm in busy)
        if free:
            self.roles[free[0]] = wanted
            return free[:1]
        # or somebody whose role was only the set's guess, in the same line of work
        cands = [nm for nm in self.names if nm != self.hero and nm in self.guessed and SETS_.same_trade(self.roles.get(nm), wanted)]
        cands.sort(key=lambda nm: nm in busy)
        if cands:
            self.roles[cands[0]] = wanted
            return cands[:1]
        return []

    def staff_for(self, action):
        """Somebody with a job to do this TO the hero, or None."""
        prefs = STAFF_ACTIONS.get(action)
        if not prefs:
            return None
        for r in prefs:
            hit = [nm for nm in self.names if nm != self.hero and self.roles.get(nm) == r]
            if hit:
                return hit[0]
        others = [nm for nm in self.names if nm != self.hero]
        if not others:
            return None
        for r in prefs:
            hit = self.by_role(r)
            hit = [nm for nm in hit if nm != self.hero]
            if hit:
                return hit[0]
        return others[0]

    def subjects(self, clause, speaker=None):
        """The people a clause is about, in the order the clause names them."""
        import sets as SETS_
        low = clause.lower()
        found = []        # (position, [names])
        for nm in self.names:
            m = re.search(r"\b" + re.escape(nm) + r"('s)?\b", low)
            if m:
                found.append((m.start(), [nm]))
        for m in re.finditer(r"\b(the|a|an|your|his|her|their|my|our|one|two|three|some|every|each|another|that|this|old|young|little|big|new|other)\s+(\w+(?:\s+\w+)?)", low):
            words = m.group(2).split()
            for w in (words[:1] if len(words) == 1 else [words[0], words[1], " ".join(words)]):
                r = SETS_.role_of(w)
                if r:
                    if r == 'you':
                        found.append((m.start(), [self.hero] if self.hero else []))
                    elif r == 'all':
                        found.append((m.start(), list(self.names)))
                    elif r == 'others':
                        found.append((m.start(), [n for n in self.names if n != self.hero]))
                    else:
                        found.append((m.start(), ('role', r)))
                    break
        m = _PRON_WE.search(low)
        if m:
            found.append((m.start(), list(self.names)))
        m = _SOMEONE.search(low)
        if m:
            found.append((m.start(), ('role', 'stranger')))
        m = _PRON_YOU.search(low)
        if m:
            tgt = [self.hero] if self.hero else []
            if speaker and speaker == self.hero:
                tgt = [n for n in self.names if n != speaker]
            found.append((m.start(), tgt))
        if speaker and speaker in self.names:
            m = _PRON_I.search(low)
            if m:
                found.append((m.start(), [speaker]))
        m = _PRON_3.search(low)
        if m:
            found.append((m.start(), [self.last] if self.last else []))
        out = []
        for p, ns in found:
            if isinstance(ns, tuple):
                out.append((p, ns))                      # a role, resolved only if it has to act
            else:
                ns = [n for n in ns if n in self.names]
                if ns:
                    out.append((p, ns))
        out.sort(key=lambda f: f[0])
        return out

    def resolve(self, spec, busy=()):
        if isinstance(spec, tuple):
            return self.by_role(spec[1], busy)
        return list(spec)


def SETS_role(w):
    import sets as SETS_
    return SETS_.role_of(w)


def read_beat(line, names, roles, hero, speaker=None, set_name=None, cast=None, guessed=()):
    """{name: [action, cue]} and {name: object} for one spoken line."""
    if not line or not names:
        return {}, {}, cast
    if cast is None or cast.names != list(names):
        cast = Cast(names, roles, hero, set_name, guessed)
    else:
        for nm, r in (roles or {}).items():
            if nm not in guessed:
                cast.roles[nm] = r            # a declared [role] always wins
            elif nm not in cast.roles:
                cast.roles[nm] = r
        cast.hero = hero
    acts, holds = {}, {}
    prev_subject = None
    for cl in clauses(line, names):
        hits = verbs_in(cl)
        if hits and hits[0][1] in PREFER:
            for h in hits[1:]:
                if h[1] in PREFER[hits[0][1]]:
                    hits = [h] + [x for x in hits if x is not h]   # "you say you don't know": a shrug
                    break
        action, cue, pos = (hits[0][1], hits[0][2], hits[0][0]) if hits else (None, None, None)
        subs = cast.subjects(cl, speaker)
        # the subject of the clause is the person named BEFORE the verb;
        # somebody named after it is who it is done to ("the nurse tapes
        # your hand": the nurse does it, you lie there)
        before = [ns for p, ns in subs if pos is None or p <= pos]
        after = [ns for p, ns in subs if pos is not None and p > pos]
        explicit = bool(before)
        tm = _THING.match(cl)
        thing = bool(tm) and not SETS_role(tm.group(1)) and tm.group(1).lower() not in names and not before
        if thing and action and action not in PATIENT_ACTIONS and action not in STAFF_ACTIONS and action not in REACT_ACTIONS:
            continue
        if before:
            who = cast.resolve(before[0], set(acts)) if action else []
            if action and not who:
                # the sentence names somebody who is not on stage: nobody
                # on stage does it
                continue
        else:
            who = prev_subject or ([hero] if hero else [])
            if thing and action in PATIENT_ACTIONS and hero:
                who = [hero]
            elif thing and action in REACT_ACTIONS:
                who = list(names)
        if action:
            doers = list(who)
            staff_fallback = []
            if action in PATIENT_ACTIONS and hero and who != [hero] and explicit and isinstance(before[0], tuple):
                # "the dentist put a man to sleep": the sleeping is the patient's
                staff_fallback = [nm for nm in who if nm != hero]
                doers = [hero]
                cast.last = hero
            elif action in PATIENT_ACTIONS and hero and hero in who and len(who) > 1:
                doers = [hero]                     # "we'll put you to sleep": only you sleep
                cast.last = hero
            elif action in STAFF_ACTIONS and (not explicit or who == [hero]) and cast.staff_for(action):
                # "the drug goes in": done to you, by somebody whose job it is
                doers = [cast.staff_for(action)]
            for nm in doers:
                if nm not in acts:
                    acts[nm] = [action, cue]
                elif acts[nm][0] in LYING or acts[nm][0] in BED:
                    if action in LYING or action in BED:
                        acts[nm] = [action, cue]      # "you wake up... and you shake": the later state
                    elif acts[nm][0] in BED and action in BED_MAP:
                        acts[nm] = [BED_MAP[action], cue]
                    elif acts[nm][0] in LYING and action in POSTURE_MAP:
                        acts[nm] = [POSTURE_MAP[action], cue]
                elif len(acts[nm]) == 2 and acts[nm][0] != action and action not in STAFF_ACTIONS and action not in LYING and action not in BED and acts[nm][0] not in LYING and acts[nm][0] not in BED:
                    acts[nm] += [action, cue]              # "you slide, then you fly"
            # a second thing in the same clause done TO the subject by staff
            for st, a2, c2 in hits[1:]:
                if a2 in STAFF_ACTIONS and a2 != action:
                    st_nm = (staff_fallback or [cast.staff_for(a2)])[0]
                    if st_nm and st_nm not in acts:
                        acts[st_nm] = [a2, c2]
                    break
            for nm in staff_fallback:
                if nm not in acts:
                    acts[nm] = ['attend', cue]
        if who:
            prev_subject = who
            cast.last = who[0] if len(who) == 1 else cast.last
        obj = object_in(cl)
        if obj:
            for nm in (who or []):
                holds.setdefault(nm, obj)
    return acts, holds, cast


# ---------------------------------------------------------------- objects
# things the engine can put in a hand, said in the line
_SKIP_OBJ = {'water', 'drink', 'cell', 'stone', 'box', 'package', 'notebook', 'shoe', 'clothes', 'washing',
             'laundry', 'brush', 'mascara', 'snack', 'food', 'cam', 'micro', 'key', 'blade', 'scraper', 'line',
             'controller', 'remote', 'sneakerheld', 'makeupbrush', 'crisps', 'tea', 'coffee', 'flake'}
_OBJ_CUE = re.compile(r"\b(with|holding|holds|hold|carrying|carries|carry|clutching|clutches|clutch|gripping|grips|grip|grabs|grab|grabbing|picks up|pick up|picked up|raises|raise|lifts|lift|waving|waves|wave|hands|hand|passes|pass|drops|drop|in (your|his|her|their|my|one|both|a) hands?|(your|his|her|their|my|the|a|an)) (\w+)", re.I)


def object_in(clause):
    try:
        import screenplay as S
    except Exception:
        return None
    for m in _OBJ_CUE.finditer(clause):
        w = m.group(m.lastindex).lower()
        if w in _SKIP_OBJ:
            continue
        ob = S.HOLDS.get(w)
        if ob:
            return ob
    return None
