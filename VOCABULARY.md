# Vocabulary

*Generated from the code — every word here is one the parser really
accepts. Regenerated each time the editor starts.*

## Art style

One line at the top of the script picks how the whole video is drawn.
Leave it out and you get `sketch`.

| Write this | You get |
|---|---|
| `STYLE: sketch` | hand-drawn ink, white faces, black stick bodies |
| `STYLE: pastel` | flat cartoon, thick outlines, soft colour, dot eyes |
| `STYLE: pixel` | pixel art, painted on a 320x180 grid and blown up 4x |
| `STYLE: chibi` | oversized round heads, short bodies, glossy eyes and pastel colour |
| `STYLE: inkline` | ink and paper - hand-drawn line that boils, one accent colour, a face rig driven by the voice |

## Which cuts to render

The phone cut is a second, separate render, and a bigger one than the
wide cut - so it costs more, not less. Only make what you will post.

| Write this | You get |
|---|---|
| `FORMAT: both` | a wide cut and a phone cut (default) |
| `FORMAT: 16x9` | wide only - YouTube, desktop |
| `FORMAT: 9x16` | phone only - Shorts, Reels, TikTok |

*Also accepted: `wide`, `landscape`, `youtube` for 16x9, and `phone`,*
*`vertical`, `tiktok`, `shorts`, `reels` for 9x16.*

## Moods

Put one in brackets after a name: `SAM (tired): I need coffee.`

- `neutral`
- `happy`
- `tired`
- `exhausted`
- `shock`
- `dazed`
- `wired`
- `sad`
- `strain`
- `angry`
- `shut`
- `panic`
- `laugh`
- `cry`
- `smug`
- `confused`
- `evil`
- `love`
- `dead`
- `yell`
- `disgust`
- `sus`
- `stoned`
- `drunk`
- `baked`
- `blazed`
- `zonked`
- `giggly`
- `munchies`
- `couch`
- `paranoid`
- `blissed`
- `glazed`
- `wasted`
- `bored`
- `awkward`
- `embarrassed`
- `focused`

## Poses

Same brackets, and you can combine one of each:
`SAM (tired, slump): ...`

- `stand`
- `point`
- `rub`
- `slump`
- `coffee`
- `panic`
- `wired`
- `sit`
- `sitbed`
- `lie`
- `collapse`
- `armsout`
- `wade`
- `falling`
- `hurtarm`
- `lookup`
- `kneel`
- `bow`
- `pray`
- `sword`
- `chained`
- `carry`
- `ride`
- `squat`
- `deadlift`
- `press`
- `curl`
- `flex`
- `plank`
- `pushup`
- `run`
- `stretch`
- `phone`
- `texting`
- `scroll`
- `selfie`
- `film`
- `showphone`
- `shockphone`
- `hideface`
- `facepalm`
- `cringe`
- `celebrate`
- `shrug`
- `freeze`
- `typing`
- `vogue`
- `makeup`
- `hair`
- `headphones`
- `mirror`
- `peek`
- `rush`
- `sneak`
- `search`
- `dance`
- `dress`
- `fitfront`
- `turntoside`
- `backpose`
- `shoulderpose`
- `shoeflex`
- `watchshow`
- `checkwatch`
- `handsinpockets`
- `onehandpocket`
- `armscrossed`
- `adjust`
- `adjustcuffs`
- `chinrub`
- `fistbump`
- `brohug`
- `doublebicep`
- `chestpose`
- `sunglasseson`
- `lookdownatfit`
- `leanwall`
- `sitforward`
- `manspread`
- `gaming`
- `rage`
- `victory`
- `headseton`
- `unbox`
- `drive`
- `startcar`
- `leanoncar`
- `doubletake`
- `eyeroll`
- `jawdrop`
- `fakelaugh`

*`panic` and `wired` are both a mood and a pose. A bare `(panic)` is read as the mood — write `(pose:panic)` for the pose.*

*`pose` and `posing` have meant the bodybuilder's flex since the gym pack, so the one where somebody strikes a pose for the camera is `vogue`.*

## In their hand

A phone is not a pose. It is a **thing**, and the same thing has to
survive standing, sitting, running for a bus and lying on the floor —
so it is a dial, and every pose publishes where its carrying hand
ended up. That is the difference between twelve objects and two
hundred and sixty nearly identical poses.

```
[hold] phone            everyone on screen, from here on
[hold] sam phone        just that one
[hold] sam phone, jo cup
[hold] none             hands empty again
```

It can also go on a `CAST` line — `CAST: mia | skirt | hold:phone` —
when somebody is never without one.

| Object | What it is for |
|---|---|
| `phone` | the one the whole pack turns on. Screen towards them, back to us |
| `cup` | coffee, tea, the thing somebody is holding while they talk |
| `keys` | a ring with keys on it - the object of every rushing-out joke |
| `bag` | a bag with a strap. Leaving, arriving, carrying too much |
| `camera` | a proper camera, for a shot about making something |
| `mic` | a handheld microphone |
| `laptop` | carried open, screen out |
| `clothes` | an armful of them, not folded. The getting-ready shot |
| `brush` | something small held up to the face |
| `bottle` | water. The gym and the desk both run on it |
| `snack` | food in one hand |
| `remote` | the television, or whatever they are pointing it at |
| `controller` | a gamepad. Two grips and a body - the grips are the read |
| `headset` | over the ears, with a band. Drawn over the head, not beside it |
| `keyfob` | a car key. Two buttons and a ring |
| `shoebox` | a box with the lid coming off. The unboxing shot |
| `shoe` | one shoe, held up and turned. Bigger than the one on a foot |
| `tablet` | a big lit screen, held in two hands |
| `spear` | a wooden shaft with a knapped point lashed on, carried upright |
| `flake` | one struck stone flake, held between finger and thumb |

## Where they look

Half of what makes a shot read as a person rather than an
illustration is that they are looking at **something**. A character
holding a phone while staring down the lens is a mannequin, and this
is the one word that fixes it.

```
[look] phone            everyone on screen
[look] sam camera       just that one
[look] ahead            straight on again
```

Directions: `camera`, `phone`, `down`, `up`, `left`, `right`, `away`.


## The phone's own furniture

A notification, a message, a comment, a counter. It is drawn over
everything else, because it is an interface laid over the world
rather than an object in it, and it sits in the top half where no
subtitle can reach it.

Each one goes up on **a beat of its own** — the interruption is the
shot — and then **stays up** over the reaction that follows, until
the location changes or you write it off:

```
[notification] off
```

| Write | What appears |
|---|---|
| `[notification] DRIVER | Arriving in 2 min` | a banner sliding in from the top - the interruption |
| `[message] MUM | are you coming or not` | somebody texted. A sender, and what they said |
| `[comment] user_2481 | why does he walk like that | 4.2K` | one comment: a username, the comment, and its likes |
| `[counter] VIEWS | 2.8M` | one enormous number - views, likes, followers |

*Deliberately nobody's app: a dark rounded card, a square where
an icon goes, a bold line and a quiet one. No real logo, no cloned
layout, no trademarked colour.*

*The bundled fonts have no emoji in them, so an emoji in one of
these is dropped rather than printed as a hollow box.*

## Locations

`[scene kitchen]`. There are 96 of them, and they are
built out of shells and props rather than drawn one at a time — which
is why there can be this many. A location holds until you change it.

**In a house** — `living`, `kitchen`, `bathroom`, `bed`, `desk`, `hallway`, `attic`, `basement`, `garage`

**Places you go** — `supermarket`, `shop`, `restaurant`, `classroom`, `office`, `hospital`, `hotel`, `cinema`, `airport`, `library`, `gym`, `elevator`

**Getting about** — `street`, `suburb`, `bus`, `train`, `subway`, `corridor`, `school`, `warehouse`, `parking`, `highway`

**Outside** — `field`, `forest`, `park`, `playground`, `beach`, `desert`, `snow`, `farm`, `mountain`, `riverbank`, `campsite`, `rooftop`, `construction`, `garage_forecourt`

**What if** — `bunker`, `shelter`, `lab`, `controlroom`, `powerstation`, `server`, `mine`, `cave`, `underwater`

**Off the planet** — `space`, `station`, `moon`, `mars`, `sky`, `venus`, `mercury`, `marsbare`

**The gym** — `gym`, `weightroom`, `cardio`, `studio`, `changingroom`, `homegym`, `boxgym`, `track`, `calisthenics`

**Making content** — `creatorstudio`, `vanity`, `closet`, `carinterior`, `gamingroom`, `driveway`, `bed`, `living`, `street`, `elevator`

**The middle ages** — `greathall`, `throneroom`, `tavern`, `cottage`, `castle`, `siege`, `dungeon`, `forge`, `village`, `marketsquare`, `square`, `monastery`, `courtroom`, `warcamp`, `duckingpond`

Other words that reach the same places:

| Location | Also written as |
|---|---|
| `airport` | `gate`, `terminal` |
| `attic` | `loft` |
| `basement` | `cellar` |
| `bathroom` | `bath`, `loo`, `shower`, `toilet`, `washroom` |
| `beach` | `pier`, `sand`, `seaside`, `shore` |
| `bed` | `asleep`, `bedroom`, `bedroom2` |
| `black` | `dark` |
| `bonehut` | `bonehouse`, `mammothhut` |
| `boxgym` | `boxing`, `crossfit`, `ring` |
| `bunker` | `silo2`, `vault` |
| `bus` | `coach` |
| `cabin` | `aircraft`, `airliner`, `plane`, `planeseat` |
| `calisthenics` | `bars`, `outdoorgym`, `streetworkout` |
| `campsite` | `camp`, `tent` |
| `canopy` | `fromabove`, `treetops` |
| `card` | `color`, `colour` |
| `cardio` | `machines`, `treadmill` |
| `carinterior` | `backseat`, `driving`, `incar`, `passenger` |
| `castle` | `fortress`, `stronghold` |
| `cave` | `cavern`, `underground` |
| `changingroom` | `changing`, `locker`, `lockerroom` |
| `chicago` | `lakefront`, `skyline` |
| `cinema` | `film`, `movies`, `theatre` |
| `classroom` | `lecture`, `lesson` |
| `closet` | `clothes`, `walkin`, `wardrobe` |
| `coldsteppe` | `coldvalley`, `icevalley`, `tundra` |
| `colosseum` | `arena`, `rome` |
| `construction` | `building_site`, `roadworks`, `site` |
| `controlroom` | `command`, `control`, `mission` |
| `corridor` | `landing`, `passage` |
| `cottage` | `hovel`, `hut` |
| `courtroom` | `assize`, `inquisition`, `trial`, `tribunal` |
| `creatorstudio` | `contentroom`, `filmingroom`, `ringlight`, `setup` |
| `creek` | `shallows`, `stream2`, `wading`, `watercourse` |
| `darkstreet` | `blackout`, `powerlines`, `texas` |
| `deepforest` | `deepjungle`, `lostforest` |
| `departures` | `cancelled`, `flightboard` |
| `desert` | `dunes`, `wasteland` |
| `desk` | `computer`, `laptop`, `study`, `work` |
| `drifts` | `blizzard1888`, `buried`, `newyork`, `snowdrifts` |
| `driveway` | `carexterior`, `outsidecar` |
| `duckingpond` | `ducking`, `ordeal`, `swimming` |
| `dungeon` | `gaol`, `jail`, `oubliette` |
| `elevator` | `lift` |
| `explain` | `blank`, `board_bg`, `diagrambg`, `plain_bg` |
| `farm` | `barn`, `countryside`, `field2` |
| `field` | `garden`, `outdoors`, `outside` |
| `forest` | `woods` |
| `forge` | `blacksmith`, `smithy` |
| `frostfair` | `frozenriver`, `london`, `thames` |
| `frozenfalls` | `falls`, `niagara`, `waterfall` |
| `gamingroom` | `battlestation`, `gaming_room`, `gamingsetup` |
| `garage` | `car`, `workshop` |
| `garage_forecourt` | `fuel`, `gas`, `petrol`, `station2` |
| `greathall` | `banquet`, `feast`, `hall`, `keep` |
| `hallway` | `corridor2`, `passageway` |
| `harbour` | `harbor`, `sydney` |
| `highway` | `freeway`, `motorway` |
| `hilltop` | `highground`, `lookout`, `ridge` |
| `homegym` | `basementgym`, `garagegym` |
| `hospital` | `clinic`, `doctor`, `ward` |
| `hotel` | `motel`, `room2` |
| `icepalace` | `palaceofice` |
| `kitchen` | `cooking`, `fridge` |
| `lab` | `laboratory`, `research`, `science` |
| `library` | `books`, `reading` |
| `living` | `couch`, `flat`, `home`, `house`, `lounge`, `room`, `sofa` |
| `marketsquare` | `bazaar`, `fair`, `stalls` |
| `mars` | `colony`, `martian` |
| `marsbare` | `baremars`, `marssurface`, `redplanet` |
| `mercury` | `mercurysurface` |
| `mine` | `shaft`, `tunnel` |
| `monastery` | `abbey`, `cathedral`, `chapel`, `cloister`, `priory` |
| `moon` | `lunar` |
| `mountain` | `cliff`, `hills`, `peak` |
| `nightfire` | `campfire`, `firecircle` |
| `office` | `cubicle`, `meeting`, `work2` |
| `openocean` | `atsea`, `opensea` |
| `orangegrove` | `florida`, `grove`, `orchard` |
| `oymyakon` | `frozenvillage`, `siberia` |
| `paris` | `eiffel`, `seine` |
| `parking` | `carpark`, `lot` |
| `port` | `containerport`, `docks`, `harbourport` |
| `powerstation` | `generator`, `plant`, `reactor` |
| `rainforest` | `amazon`, `jungle`, `undergrowth` |
| `redsquare` | `kremlin`, `moscow` |
| `restaurant` | `bar`, `cafe`, `canteen`, `diner`, `takeaway` |
| `riverbank` | `lake`, `river`, `stream` |
| `rivershack` | `boat`, `hunterhut`, `riverhut` |
| `rooftop` | `ledge`, `roof` |
| `school` | `lockers` |
| `server` | `datacenter`, `datacentre`, `servers` |
| `shelter` | `refuge`, `safehouse` |
| `shelterfire` | `camphearth`, `hearthcave`, `rockshelter` |
| `shop` | `store` |
| `siege` | `attack`, `battlefield`, `battlement`, `rampart`, `walls` |
| `sky` | `above`, `air`, `clouds` |
| `snow` | `blizzard`, `winter` |
| `snowdunes` | `ainsefra`, `desertsnow`, `sahara` |
| `space` | `galaxy`, `orbit`, `stars`, `void` |
| `square` | `execution`, `pyre`, `scaffold` |
| `station` | `airlock`, `fieldstation`, `iss`, `panguana`, `researchstation`, `spacestation` |
| `steppe` | `grassland`, `plain`, `valley` |
| `steppedusk` | `valleydusk` |
| `street` | `city`, `downtown`, `road`, `town` |
| `studio` | `class`, `pilates`, `yoga` |
| `suburb` | `houses`, `neighborhood`, `neighbourhood` |
| `subway` | `metro`, `platform`, `tube` |
| `supermarket` | `aisle`, `groceries`, `market` |
| `tavern` | `alehouse`, `inn` |
| `throneroom` | `audience`, `court` |
| `timessquare` | `citysquare`, `emptysquare` |
| `tokyo` | `japan`, `shibuya` |
| `track` | `athletics`, `lane`, `running` |
| `underwater` | `ocean`, `sea`, `sunken` |
| `vanity` | `dresser`, `gettingready`, `makeupdesk` |
| `venice` | `canal`, `lagoon` |
| `venus` | `venussurface` |
| `village` | `hamlet`, `manor` |
| `volcano` | `eruption`, `tambora` |
| `warcamp` | `army`, `encampment` |
| `warehouse` | `depot`, `stockroom`, `storage` |
| `waterfront` | `esplanade`, `promenade`, `seafront` |
| `weightroom` | `freeweights`, `ironroom`, `weights` |

## Crowds

`[crowd] 20` fills the place behind your cast with people who are
only ever scenery — no names, no lines, no moods. They are drawn
**once** into the background and kept, so forty of them cost the
same per frame as none at all.

| Write this | You get |
|---|---|
| `[crowd] 0` | empty - just the cast |
| `[crowd] 8` | a handful. A waiting room, a small class |
| `[crowd] 20` | a proper group. A ward, a meeting, a bus queue |
| `[crowd] 40` | busy. A street, a supermarket, a crowd you are lost in |
| `[crowd] off` | empty it again |

Up to 60. They stand at different distances, and the ones
at the back fade toward the colour of the wall — which is what makes
it read as a crowd rather than a row.

**A crowd belongs to a place.** Changing the location empties it, so
the ward full of volunteers does not follow you into your kitchen.
Write `[crowd]` *after* the `[scene]` line — the same rule `[hide]`
has.

## Variants — the same place, in a different state

Write them after the location. Two independent axes, so they combine:
`[scene living night flood]` is the flooded living room after dark.
Every location has all of them.

**How it is lit**

| Word | You get |
|---|---|
| `day` | normal daylight |
| `night` | after dark |
| `emergency` | red emergency lighting, mains down |
| `candle` | one warm light - a candle, a lamp, a laptop |
| `smoke` | smoke, dust or fog in the air |

**What happened to it**

| Word | You get |
|---|---|
| `clean` | the place as it normally is |
| `flood` | standing water |
| `frozen` | ice and cold |
| `ruin` | cracked, dark and full of rubble |
| `messy` | lived in - things left on the floor |

*62 spellings are accepted — `flooded`, `underwater`, `icy`, `snowy`, `destroyed`, `abandoned`, `blackout`, `lamp`, `foggy` all land somewhere sensible.*

## Effects — the things that happen

`[fx] explosion`, on its own line, before the shot it belongs to.

Unlike a location or a variant, an effect lasts for **one beat only**
and does not carry on to the next line — fire that stays lit for the
rest of the video because it was written once is not what anybody
means. Write it again to keep it going.

| Write this | You get |
|---|---|
| `[fx] fire` | flames along the bottom, and their light on the room |
| `[fx] explosion` | a flash, a fireball, then smoke |
| `[fx] blood` | a splash across the frame, then it runs |
| `[fx] shake` | the ground moves - an earthquake, an impact |
| `[fx] rain` | rain falling, and the grey that comes with it |
| `[fx] snow` | snow drifting down |
| `[fx] lightning` | a strike, and the flash that fills the room |
| `[fx] sparks` | sparks thrown off and falling |
| `[fx] speedlines` | lines to the centre - impact, shock, speed |
| `[fx] sweat` | beads that swell and run - effort, heat, fear |
| `[fx] steam` | heat coming off, rising and going pale |
| `[fx] pump` | the swell on the last rep - a ring pushing out, twice |
| `[fx] tear` | fibres splitting open and knitting shut again |
| `[fx] pulse` | a heartbeat you can see, the frame beating with it |
| `[fx] spiral` | a thought going round and getting tighter - rumination |
| `[fx] haze` | everything soft and far away - fog, dissociation, no sleep |
| `[fx] double` | two of everything, slightly apart - unreality |
| `[fx] static` | noise over the picture - intrusive, overwhelming |
| `[fx] closein` | the walls coming in - panic, dread |
| `[fx] flashback` | a frame of white out of nowhere - an intrusive memory |

*100 spellings are accepted — `earthquake`, `boom`, `flames`, `thunder`, `splash`, `storm`, `blizzard` and the rest all reach one of the above. `[fx] none` cancels a pending one.*

Effects are drawn in front of the characters and behind the captions,
so fire licks over somebody's legs but a subtitle stays readable.

**Where it happens.** Left alone, an effect goes off beside whoever
is on screen, and in a slightly different spot every time — two
explosions in the identical place stop reading as two things
happening. To place one on purpose, add a word after it:

```
[fx] explosion left
[fx] sparks right high
[fx] fire left
```

*`left`, `right`, `middle`, `high`, `low`. Weather and a room on fire
fill the frame, so they only move if you name a side.*

## Sound

Every effect and every object has a **sound of its own**, and none of
them is a file: they are worked out from scratch every render, which
is why there is no samples folder and nothing to download. Click one
in the Look tab to hear it.

One line at the top decides which of them you want:

| Write this | You get |
|---|---|
| `SOUNDS: on` | effects and objects both make a noise (the default) |
| `SOUNDS: effects` | only [fx] does - objects arrive silently |
| `SOUNDS: objects` | only [pop] does |
| `SOUNDS: off` | neither |

**Room tone.** Every location also carries an ambience under it —
air and a hum indoors, traffic on a street, surf on a beach, a
monitor in a ward. Generated to length, so there is no loop to hear
and still no file. It is deliberately barely there: you should only
notice it when it stops. A card keeps whatever room you were in.

**Transitions** make a noise too — a whoosh on a wipe, slide, zoom,
iris or paper, a stutter on blinds and blocks, a crack on a flash
and a swell on a fade. `dissolve` and `cut` stay silent, because the
one job a dissolve has is to go unnoticed.

And one of them can be silenced on its own with `quiet`:

```
[pop clock quiet]
[fx] explosion quiet
```

## Camera moves

A held shot is what loses people. Measured on a real 4:13 render:
eleven stretches over six seconds where nothing on screen changed,
the worst of them ten seconds, and one at 0:29 — inside the window
where most of an audience leaves. `[move]` fixes those without a
word of the script changing.

`[move] push` on its own line, before the shot it belongs to. Like
`[shot]` it is one line only, and the app never picks one for you —
a camera that wanders on its own is worse than one that never moves.

| Write this | You get |
|---|---|
| `[move] push` | in, slowly, landing on the line. The workhorse |
| `[move] pull` | out. Shows you where you actually are |
| `[move] left` | the frame travels left |
| `[move] right` | the frame travels right |
| `[move] up` | tilts up |
| `[move] down` | tilts down |
| `[move] sweep` | a long pan across. For an establishing shot |
| `[move] drift` | barely moves. Just enough that it is not a photograph |
| `[move] still` | nothing at all. For a card, or a joke that needs stillness |
| `[move] hit` | a punch in on the first frame that settles back. For a line that lands |

The cast travels slightly against the room during a move. Two planes
at different speeds is the whole of what tells an eye that a flat
picture has depth in it — and it is why a pan here looks like a
camera rather than a slide.

*Pixel art never moves: a pixel frame can only be cropped to sizes
the output divides exactly, so a smooth move would snap between them
and read as jolting.*

## Marks — drawing on the picture

`[mark] circle` and somebody circles whatever is on screen, in red
pen, over the first third of the line. It is the oldest attention
device there is and it costs one stroke.

| Write this | You get |
|---|---|
| `[mark] circle` | a ring round it, overshot the way a hand does |
| `[mark] arrow` | an arrow comes in from the edge and points at it |
| `[mark] cross` | two strokes through it. No |
| `[mark] underline` | a highlighter dragged under it |
| `[mark] box` | a box round it |
| `[mark] tick` | a tick. Yes |
| `[mark] scribble` | crossed out, angrily |

Add `left`, `right` or `above` to place one; left alone it lands on
whoever is on screen.

## Transitions — how one shot becomes the next

One line at the top does the whole video:

```
TRANSITION: dissolve
```

That joins every **change of place** — a new room, a card, a change
of light — and leaves two lines in the same room as a straight cut,
because there is no join there worth dressing.

For one shot on its own, `[trans] flash` on its own line, before the
shot it belongs to. Like `[fx]` it is one join only, and it beats the
`TRANSITION:` line.

| Write this | You get |
|---|---|
| `[trans] cut` | no transition. The next shot is simply there. Right most of the time |
| `[trans] fade` | out to black, then in. The strongest full stop there is - use it when a section ends, not between two lines |
| `[trans] dissolve` | the old shot melts into the new one. Says time passed, gently |
| `[trans] wipe` | a hard edge sweeps across and the new shot is behind it |
| `[trans] slide` | the new shot shoves the old one off the screen. Reads as 'and then', and it is quick |
| `[trans] iris` | a circle opens out of the middle. Old cartoons, and it still works |
| `[trans] blinds` | the new shot arrives in bars, like a blind being shut |
| `[trans] flash` | one white blink covers the join. Cheap, loud, and great on a punchline |
| `[trans] zoom` | the old shot rushes at you and is gone. For a hard change of subject |
| `[trans] blocks` | the picture breaks into squares that turn over one at a time |
| `[trans] paper` | the new shot slides in on a diagonal, like a sheet laid on top |
| `[trans] handcover` | a hand crosses the lens and the outfit behind it has changed. The one every fashion reel is built out of |
| `[trans] snap` | a jump cut with a kick in it - the frame lurches and the new shot is already there. Lands on a music beat |
| `[trans] spin` | the old shot whips out sideways and the new one whips in, with a smear across the middle |

*71 spellings are accepted — `crossfade`, `push`, `circle`, `whip`, `shatter`, `page` and the rest all reach
one of the above.*

A word of warning worth more than the feature: a transition on every
single cut is the fastest way to make a video feel slow. They are
punctuation. Most cuts are commas and want nothing at all.

## Charts

`[chart bars] Calories a day | Real food 2100 | Processed 2600`

Title first, then each value as a label with its number on the end.
Up to eight. Each chart is its own card, and it draws itself as the
beat runs rather than appearing all at once.

The number may carry a unit — `18%`, `£40`, `23.4°`, `48,500`. The
chart draws the bare figure and moves the unit into the label, so
`Tilt toward one side 18%` reads as **TILT TOWARD ONE SIDE (%)** over a big **18**.

| Write this | You get |
|---|---|
| `[chart bars]` | bars side by side - the workhorse for comparing two numbers |
| `[chart pie]` | a ring, with the biggest share as a percentage in the hole |
| `[chart line]` | a trend, drawing itself left to right |
| `[chart scale]` | a balance beam - the tilt is the argument |
| `[chart stat]` | one enormous number. The most screenshot-able frame you can cut |
| `[chart steps]` | A to B to C, with arrows between |

`steps` is the exception: it draws no value, so it takes plain
labels with no numbers after them.

One of each, ready to paste:

```
[chart bars] Calories a day | Real food 2100 | Processed 2600
[chart pie] What is in it | Sugar 40 | Water 35 | Food 25
[chart line] Weight, week by week | 1 82 | 2 84 | 3 87 | 4 91
[chart scale] Same salt | Home cooked 1.2 | Ready meal 3.8
[chart stat] Every single day | Extra calories 500
[chart steps] How it gets in | Grown | Processed | Sold | You
```

## Objects

`[pop burger]` puts an object in the next shot. Like `[fx]` it lasts
**one beat** - an object that stays up all video is a sticker, not a
point.

It swings in from the edge of the frame and lands on whichever side
the person is *not* standing on, in a slightly different spot each
time. Add `left`, `right` or `above` to place it yourself.

| Object | Reach for it when | Also written as |
|---|---|---|
| `dna` | a ladder with a twist in it - ancestry, inheritance, genetics | — |
| `family` | branching lineages ending in circles, only one of them alive | — |
| `map` | two landmasses and the water between them, schematic and unlabelled | — |
| `burger` | food, a meal, the junk you are talking about | `eat`, `food`, `junk`, `meal` |
| `clock` | time passing, how long it took, being late | `hours`, `late`, `time`, `wait` |
| `heart` | health, a pulse, caring about something | `health`, `love`, `pulse` |
| `question` | the thing nobody knows yet | `huh`, `unknown`, `what`, `why` |
| `bang` | warning. Danger. Look at this bit | `alert`, `careful`, `danger`, `warning` |
| `skull` | poison, death, the worst case | `dead`, `death`, `poison`, `toxic` |
| `bulb` | the idea. The answer landing | `answer`, `idea`, `light`, `think` |
| `money` | what it costs | `cash`, `cost`, `dollar`, `price` |
| `pill` | medicine, a dose, a drug | `dose`, `drug`, `medicine` |
| `up` | it went up | `higher`, `increase`, `more`, `rise` |
| `down` | it went down | `decrease`, `fall`, `less`, `lower` |
| `tick` | yes, this one is fine | `correct`, `good`, `right2`, `yes` |
| `cross` | no, this one is not | `bad`, `no`, `stop`, `wrong` |
| `brainicon` | what it does to your head | `brain`, `head`, `mind` |
| `eye` | seeing, looking, what the eye does and does not | `blind`, `look`, `see`, `sight`, `stare`, `vision`, `watch` |
| `hand` | do this with your hand. Touching, holding, pushing | `finger`, `fingers`, `hold`, `palm`, `push`, `touch` |
| `foot` | do this with your foot. Standing, walking, moving | `feet`, `leg`, `step`, `walk` |
| `door` | a doorway, open. Going through, or standing in one | `doorframe`, `doorway`, `exit`, `frame` |
| `sword` | war, an oath, a knight. Held point down, the way it is on a tomb | `blade`, `knight`, `war`, `weapon` |
| `shield` | defence, a house, whose side somebody is on | `arms`, `defend`, `guard` |
| `crown` | the king. Power, and who has it | `king`, `queen`, `royal`, `throne` |
| `scroll` | a charter, a law, an order with a seal on it | `charter`, `decree`, `law`, `order` |
| `coin` | money in the period - a wage, a tax, a bribe | `coins`, `gold`, `tax`, `wage` |
| `flame` | fire. The burning, the beacon, the forge, the stake | `burn`, `burning`, `fire`, `stake`, `torch` |
| `noose` | hanging. The sentence, and what it actually meant | `gallows`, `hang`, `hanging`, `rope` |
| `mask` | the plague doctor's beak. Plague, quarantine, the wrong century | `beak`, `doctor`, `plague`, `quarantine` |
| `rat` | plague, filth, what was really carrying it | `filth`, `rats`, `vermin` |
| `book` | the bible, the ledger, the law - all one object here | `bible`, `ledger`, `read`, `records` |
| `key` | a lock, a cell, being let out or shut in | `cell`, `lock`, `prison`, `unlock` |
| `axe` | the block. Execution, and the other kind of war | `behead`, `block`, `chop`, `execution` |
| `chalice` | the church. Communion, an oath sworn on it | `church`, `communion`, `cup`, `oath` |
| `hourglass` | time running out. The trial, the siege, the deadline | `running out`, `sand` |
| `quill` | writing it down - a charter, a confession, a name on a list | `confession`, `feather`, `pen`, `sign`, `write` |
| `bread` | the whole economy. What a wage buys, what a famine takes | `famine`, `harvest`, `loaf`, `wheat` |
| `cat` | the familiar - the one accusation that turned a neighbour into a witch | `familiar`, `kitten`, `omen`, `witchcraft` |
| `dumbbell` | a weight. Lifting, training, the work itself | `gym`, `lifting`, `train`, `weight`, `weights` |
| `barbell` | the big lifts - squat, bench, deadlift | `bar`, `deadlift`, `squat` |
| `plate` | how much is on the bar. A number people care about | `kilo`, `kilos`, `plates` |
| `bicep` | the arm, flexed. What the whole subject is actually about | `arm`, `flex`, `gains`, `muscle`, `strong` |
| `shaker` | protein, supplements, what people drink after | `protein`, `shake`, `supplement` |
| `scale` | bodyweight, and the number the video is usually arguing with | `bodyweight`, `kg`, `scales`, `weigh` |
| `stopwatch` | how long. Rest, tempo, a time to beat | `rest`, `seconds`, `timer` |
| `tape` | measuring yourself - the number that beats the scale | `inches`, `measure`, `waist` |
| `egg` | protein from food. Cheap, and the one everybody knows | `breakfast`, `eggs` |
| `steak` | meat, calories, eating enough | `calories`, `eating`, `meat` |
| `syringe` | steroids. The thing half the comments are about anyway | `juice`, `needle`, `peds`, `steroids` |
| `whistle` | a coach, a trainer, somebody telling you what to do | `coach`, `referee`, `trainer` |
| `nose` | a nose, in profile. Smell, breathing, the airway | `face2`, `nostril`, `profile`, `smell`, `sniff` |
| `airflow` | the nose with air out of ONE side and not the other - the whole nasal cycle in a single object | `air`, `breath`, `breathe`, `breathing`, `flow`, `nostrils` |
| `phoneicon` | a phone. The object itself, popped into a shot | — |
| `like` | a heart. Liked it, loved it, how many people did | — |
| `commenticon` | a speech bubble. What people said underneath | — |
| `share` | an arrow leaving. Sending it on, reposting it | — |
| `views` | an eye with a count under it. How many people saw | — |
| `follower` | a person with a plus. Somebody new | — |
| `wifi` | signal. Or the lack of it, which is usually the joke | — |
| `battery` | how much is left. Nearly always not much | — |
| `bell` | notifications. The thing that will not leave you alone | — |
| `play` | a play triangle. A video, about to start or not loading | — |
| `pin` | a map pin. Where somebody is, or says they are | — |
| `parcel` | a delivery. It is here, or it is not | — |
| `car` | a car, side on. The lift that is outside | — |
| `snowflake` | snow, ice, cold | `cold`, `frost`, `ice`, `snow` |
| `sunicon` | the sun, heat, summer | `heat`, `summer`, `sun` |
| `jeticon` | a plane - flights, travel, the airport | `airport`, `flight`, `flights`, `plane` |
| `locomotive` | a train nosed into a snowdrift - trains stopped, trapped | `rails`, `railway`, `stucktrain`, `trains` |
| `ship` | a cargo ship held in the ice - ports frozen, shipping stopped | `cargo`, `port`, `ports`, `ships` |
| `truck` | a delivery truck in the snow - deliveries that cannot move | `delivery`, `lorry`, `trucks` |
| `shelves` | empty shelves, crossed out - the shops running out | `emptyshelves`, `groceries`, `grocery`, `shelf` |
| `envelope` | a letter with a red cross - the mail that stopped | `letter`, `mail`, `nomail`, `post` |
| `trackfire` | rails on fire - tracks set alight to keep them from cracking | `burningtracks`, `railfire` |
| `chair` | a chair going onto the fire - burning the furniture to stay warm | `burnfurniture`, `chairfire`, `furniture` |
| `ox` | an ox on a spit over a fire - the roast on the ice | `oxen`, `roast`, `spit` |
| `press` | a printing press | `printing`, `printingpress` |
| `elephant` | an elephant | — |
| `wine` | a glass of wine, frozen | `frozenwine`, `goblet`, `wineglass` |
| `icebed` | a bed made of ice | `bedofice`, `icefurniture` |
| `orange` | an orange with frost on it - the crop | `citrus`, `orangejuice`, `oranges` |
| `candle` | a candle - the only light | `candlelight` |
| `gondola` | a gondola stuck in the ice | `gondolastuck` |
| `thermometer` | a thermometer | `thermo` |

## Diagrams

A diagram is a picture that **changes** over the line it sits on -
that is the whole difference between one of these and an object. An
icon of a muscle explains nothing; a muscle that visibly tears and
comes back thicker IS the point being made. Each one takes the
whole frame, like a card.

| Write this | You get |
|---|---|
| `[diagram brain]` | a brain, with the lights going out across it |
| `[diagram clockface]` | a clock running fast |
| `[diagram meter]` | a labelled bar that fills or drains between two numbers |
| `[diagram muscle]` | a fibre bundle: intact, torn, then repaired thicker than before |
| `[diagram heartbeat]` | a heart trace drawing itself, beats tightening as the rate climbs |
| `[diagram body]` | a figure with one part lit up - the label IS the part |
| `[diagram lungs]` | lungs filling and emptying, with the air going in and out |
| `[diagram gut]` | mouth to stomach to intestine, with food travelling the whole way |
| `[diagram bone]` | a cross-section whose inner lattice thins as the number falls |
| `[diagram blindspot]` | a cross and a dot for the blind-spot test - deliberately the one picture here that never moves |
| `[diagram feudal]` | the pyramid of society, stacking from the peasants up - who owed what to whom, and who it all stood on |
| `[diagram plague]` | a coast and its ports, with the Black Death sailing from one to the next, year by year |
| `[diagram castle]` | a castle cut open: moat, mound, keep, wall - the two things that made it work are the two you cannot see from outside |
| `[diagram siegeplan]` | a siege from above - the ring closing, and nobody going anywhere near the walls |
| `[diagram traderoute]` | the road east, lighting up stop by stop - silk, spice, silver, wool |
| `[diagram yearwheel]` | the farming year as a dial: plough, sow, harvest, slaughter, and round again |
| `[diagram ordeal]` | the swimming test, with both verdicts on screen at once - float and she burns, sink and she drowns |
| `[diagram strength]` | the strength curve drawing itself, steep at first and then flat - newbie gains and the plateau in one picture |
| `[diagram calories]` | in against out, as two columns, with the gap between them named. Takes two numbers |
| `[diagram protein]` | a day's protein built out of real food, block by block, up to the target |
| `[diagram zones]` | the five heart-rate zones, with a needle climbing through them and what each one is actually for |
| `[diagram recovery]` | the line that goes DOWN during the session and comes back higher - the point nobody believes |
| `[diagram sets]` | three sets of ten, filling in one rep at a time |
| `[diagram nasalcycle]` | both nostrils side by side, one swollen shut, swapping over as the line is spoken - plus the same swap six times across a day |
| `[diagram turbinate]` | a cross-section inside the face: the tissue filling with blood and closing the gap. The answer to 'but why would it do that' |
| `[diagram nosetest]` | block one nostril and breathe - the second picture in this engine that deliberately never moves, because the reveal belongs to the viewer's own body and not to the video |
| `[diagram compare]` | two of the cast side by side on one ground line, in their own costumes, with the differences measured as the line names them: shorter, wider, deeper chest, shorter limbs. Label = the two names, like [diagram compare] sam nea |
| `[diagram levallois]` | a stone core being shaped blow by blow, flakes leaving; the blade you planned drawn dotted on it before it exists; then one strike and it slides free |
| `[diagram healing]` | a long bone breaking (a splatter), then knitting week by week into a thick ridge that stays - the proof somebody fed him |
| `[diagram valleys]` | a continent of small groups in valleys: the forests open, the animals move north, the ice comes down, the paths between groups vanish and the groups go out one by one |
| `[diagram mixing]` | generation by generation, a small line of people meeting a larger one and stopping existing separately without anybody dying - down to the flecks of it in everybody today |
| `[diagram bush]` | a ladder with us on top, crossed out; then a bush growing, most branches stopping at a stub (Flores, Neanderthals, Denisovans) and one carrying on |
| `[diagram range]` | two home sites on a map: a day's walk from one; from the other, a shell coming back from a far coast and stone from over the mountain |
| `[diagram riverfilter]` | the bank in cross-section: the murky river, a hole dug a step back, water seeping through the sand and rising clear |
| `[diagram firemaking]` | fire by friction: tinder, board and drill, the hands spinning, dust then smoke then a coal, into the nest, blow, flame - each step lit as it happens |
| `[diagram deadfall]` | a flat rock propped on a stick with bait under it; the animal walks in, nudges the stick, the rock drops |
| `[diagram burn]` | what the cold costs per hour - resting, shivering, walking in snow - as bars, beside a fat store draining |
| `[diagram vortex]` | the Earth from above the pole: a ring of wind spinning tight round the cold, then wobbling, stretching, and splitting in two - and the cold spilling out |
| `[diagram stratwarm]` | a slice of the air above the pole: the stratosphere 30 km up glowing warm in days, the cold under it pushed down and out |
| `[diagram coldmap]` | the north from above: the blue pouring down over North America, then Europe, then Asia - and staying |
| `[diagram tambora]` | a volcano throwing ash up; the ash drifting across the sky and dimming the sun; snow starting to fall on green fields |
| `[diagram hemisphere]` | the Earth side-on: the north half going white, the south half in the sun; then the globe rolls so the south is on top |
| `[diagram thermo]` | a big thermometer, the column dropping from the first number to the second, the figure counting down beside it: [diagram thermo] CHICAGO | 0 | -30 |
| `[diagram timeline]` | a line of years, each one dropping in as a pin: [diagram timeline] 1683, 1709, 1816, 1888, 1963 |
| `[diagram icejam]` | the river from above: ice blown into the mouth at the lake until it packs shut, the river below running dry, the falls going quiet |
| `[diagram toll]` | how many died: a crowd of small figures going red one by one until the number is reached: [diagram toll] TEXAS, 2021 | 200 |
| `[diagram sizes]` | rocks drawn next to a person, a house, a city block, growing to the two sizes you give in metres: [diagram sizes] HOW BIG | 20 | 300 |
| `[diagram impact]` | the sea in section: the rock hits, punches a hole to the seabed |
| `[diagram column]` | the hole in the sea collapses, the water rebounds as a column and falls |
| `[diagram decay]` | the impact wave running out from the centre and dying with distance |
| `[diagram shoal]` | a wave meeting the shallows: slower, taller, breaking on the shore |
| `[diagram coastmap]` | a world map, the coasts lighting up where people live |
| `[diagram ports]` | a web of ports and the lines between them, going dark one by one |
| `[diagram vapour]` | what went up: the plume, the water and salt spreading in the sky |
| `[diagram neos]` | the near-Earth asteroids as dots, the ones found lighting up |
| `[diagram dart]` | a small craft hitting a small moon, the orbit shortening |
| `[diagram verdict]` | the size bands: below 200 m, around 300 m, above 500 m, each judged |
| `[diagram brainwaves]` | an EEG trace: the awake scribble, then the one-a-second slow wave of propofol |
| `[diagram disconnect]` | the brain as a web of regions; the links snap one by one until each is an island |
| `[diagram odds]` | a crowd of small figures and ONE goes red: [diagram odds] AWARENESS | 19600 |
| `[diagram countdown]` | ten to one along a line, the said numbers greying out, the figure slumping: [diagram countdown] LABEL | 6 |
| `[diagram drugcurve]` | the drug in the blood over the operation: the push, the plateau, the fall at the end |
| `[diagram aspirate]` | a body in section: the full stomach, the reflexes off, the contents climbing into the lungs |
| `[diagram heatloss]` | a body from the front: the warm core, the skin flushing, the heat flowing out, the reading dropping |
| `[diagram fog]` | a head in profile: the clear thoughts blurring to smudges, the days ticking past |

`meter`, `muscle`, `heartbeat` and `bone` take a label and two
numbers - where the thing starts and where it ends:

```
[diagram muscle] MUSCLE FIBRE | 100 | 155
[diagram heartbeat] UNDER LOAD | 62 | 178
[diagram bone] BONE DENSITY | 100 | 58
```

`body` is different: its label IS the part to light up, so
`[diagram body] knee` is the whole instruction. It knows 33 parts —
`head`, `brain`, `face`, `neck`, `shoulder`, `shoulders`, `chest`, `heart`, `lungs`, `arm`, `arms`, `bicep`, `elbow`, `hand`, `back`, `spine`, `shoulderblade`, `liver`, `kidney`, `stomach`, `gut`, `core`, `abs`, `hip`, `hips`, `leg`, `legs`, `quad`, `hamstring`, `knee`, `calf`, `ankle`, `foot`.

## Directions

| Write this | It does |
|---|---|
| `[action] pick | person | parcel` | perform a continuous interaction; its result persists |
| `[act] sam point focused` | direct a named actor independently of narration |
| `[visual compare] A AND B` | start an explanatory visual scene |
| `[item] a | First item | box | 100 | teal` | add a named object to the visual scene |
| `[animate] a | value | 20 | 0 | 100` | animate an object property; its final state persists |
| `[place] a | 25 | 50 | 13` | position an object in percentages |
| `[state] a | New label | circle` | change an object's label or symbol |
| `[connect] a | b | leads to` | connect two objects |
| `[attach] child | parent | 0 | 0` | keep a child object moving with its parent |
| `[perform] actor_item | sit | shock` | set acting on a visual-board character |
| `[visual off]` | return to the ordinary scene |
| `[scene living]` | change location |
| `[fx] explosion` | something happening, on this shot only: fire, explosion, blood, shake, rain, snow, lightning, sparks, speedlines. Unlike a scene it does not carry on to the next line. Add left, right, middle, high or low to say where - left alone it happens beside whoever is on screen, in a different spot every time |
| `[scene living flood]` | the same place in a different state: how it is lit (night, emergency, candle, smoke) and what happened to it (flood, frozen, ruin, messy). They combine: [scene desk night flood] |
| `[stage] sam, bob` | put several people on screen |
| `[crowd] 20` | fill the place behind the cast with people who are only scenery - no names, no lines, drawn once and cached, so forty of them cost the same per frame as none. Holds until the location changes |
| `[title] BIG | small` | full-screen title card |
| `[title big] BIG | small` | how big the LETTERS are on a card: tiny, small, normal, big, huge. Works on [title] [card] [list] [note] [end] and [label]. CARD TEXT: big at the top sets the default for the whole script, including chart and diagram headings |
| `[label] HOUR 24` | banner over the next line |
| `[diagram meter] LABEL | 100 | 20` | cut to a diagram: brain, clockface, meter. The two numbers are where the bar starts and ends |
| `[list] HEAD | one | two` | bulleted card |
| `[note] small print` | small centred box |
| `[end] GOODBYE | small` | end card |
| `[mark] circle` | somebody draws on the picture: circle, arrow, cross, underline, box, tick, scribble. It gets drawn on over the first third of the line, the way a hand would. One shot only |
| `[move] push` | how the camera travels across the next line: still, drift, push, pull, left, right, up, down, sweep. Never chosen for you - a camera that wanders on its own is worse than one that never moves |
| `[synfig] crouch 2.8 | reach footprint` | an ANIMATED scene, rendered by Synfig from our own character rather than drawn frame by frame. Actions with times or word cues: idle, look, walk, stop, turn, point, crouch, stand_up, reach, pickup, react. Needs Synfig - the render stops and says so if it is missing |
| `[shot] close` | how close the camera sits for the next line: far, wide, mid, close. Wide, mid and close are chosen for you if you never write one; far never is - it stands twice as far back as wide, so the room wins and the people are small in it |
| `[trans] dissolve` | how the next shot arrives: fade, dissolve, wipe, slide, iris, blinds, flash, zoom, blocks, paper. Like [fx] it is one join only. `TRANSITION: dissolve` at the top does every change of place for you |
| `[wear] knight` | change what somebody is wearing part way through: any of the costumes a CAST line takes. [wear] sam king for one of them; [wear] off puts them back in their own clothes. CAST dresses somebody for a whole video - this is for the video that is ABOUT the clothes |
| `[do] sam hang` | what they DO for the whole line - tumble, hang, cling, dragged, slide, crawl, brace, cover, stumble, cower, holdon, listen, flee, float, sink; off to stop (inkline) |
| `[world] fly` | what the place does - fly, return, wind, tilt, wave, debris, still, dark, rumble; off to stop (inkline) |
| `[hold] phone` | put something in their hand and leave it there: phone, cup, keys, bag, camera, mic, laptop, clothes, brush, bottle, snack, remote. It survives standing, sitting, running and lying down, because it is a dial rather than a pose. [hold] sam phone for one of them; [hold] none for empty hands |
| `[look] phone` | where the eyes go: camera, phone, down, up, left, right, away. The one word that stops somebody holding a phone while staring down the lens |
| `[notification] DRIVER | Arriving in 2 min` | a banner slides in from the top and STAYS UP over the reaction, until the scene changes or you write [notification] off |
| `[message] FRIEND | I'm outside` | a text, in a bubble, with who sent it |
| `[comment] user123 | why does he walk like that | 4.2K` | one comment: a handle, what they said, and optionally its likes |
| `[counter] VIEWS | 2.8M` | one enormous number over the shot |
| `[pause] 1.5` | a beat of silence - the picture holds ([pause black] cuts to black) |
| `[sfx] boom` | sound on the next line |
| `[music calm]` | change the music from here on: a file name from your music folder, synth for the built-in bed, or off for silence |
| `[captions pop]` | how dialogue appears: on, pop, off, none |
| `[mood] stoned` | put a face on everyone on screen without anybody having to speak - the one thing a spoken (mood) cannot do. [mood] agnes stoned names one of them, [mood] agnes stoned, tom happy names several. It holds until you change it |
| `[build] buff` | change how much muscle somebody has, mid-video. CAST sets a shape for the whole script; this changes it from here on, which is the entire before-and-after. [build] dan buff names one |
| `[hide]` | take the character off screen |
| `[show]` | bring them back |

## Character looks

One line per person, anywhere in the script. Words in any order, and
a second `CAST` line for the same person adds to the first.

```
CAST: mia | skirt | long | blond | glasses
CAST: gus | heavy | bald | beard | tall | bronze
CAST: pip | child | curly | ginger | pale
```

| Dial | Words |
|---|---|
| body | `big`, `child`, `dress`, `heavy`, `kid`, `normal`, `round`, `skirt`, `stick`, `thin`, `wide` |
| hair | `afro`, `bald`, `bob`, `bun`, `curly`, `long`, `ponytail`, `short`, `tail` |
| hair colour | `auburn`, `black`, `blond`, `blonde`, `brown`, `fair`, `ginger`, `gray`, `grey`, `red`, `white` |
| skin | `pale`, `olive`, `tan`, `bronze`, `dark` |
| shirt | `rose`, `sage`, `mustard`, `blue`, `lilac`, `teal`, `steel`, `violet`, `forest`, `brick` |
| extras | `beard`, `bearded`, `cap`, `glasses`, `hat`, `moustache`, `mustache`, `specs` |

Two words mean two things, so they have a rule: bare `short` and
`long` are **hair**, and bare `round` is a **body**. For the other
meaning, name the dial: `head:round`, `head:long`, `height:short`.

Skin works in both styles. Shirt colour only means something in `pastel` - `sketch` draws bodies as black line, so there is nothing to colour.

`CAST` is for people you can see, so `CAST: narrator` is refused — the narrator is a voice. Give that voice a face instead:

```
NARRATOR BODY: sam
```

From then on **sam** mouths every narrator line whenever sam is on screen, however many other people are up there — and **nobody else ever does**. A narrator's `(mood)` becomes sam's mood too.

Leave the line out and narration moves no mouth at all. That is deliberate: the engine used to hand the narration to whoever happened to be standing alone, so the same voice came out of a different face in every scene and out of nobody the moment a second person walked on. A voice with no face is better than the wrong face.

`NARRATED BY:` is the same line if you prefer it.

Height is `height:` — `tall`, `small`, or a number from 0.7 to 1.25. Head shape is `head:` only — `long`, `oval`, `round`, `square` — and `height:` also takes a number from 0.7 to 1.25.

