# Script format

Two ways to work:

- **Double-click `edit.bat`** for the visual editor - script on the left, live
  preview on the right, click-to-insert for every scene, mood and pose, and a
  Render button. Put the cursor on a line and you see that shot.
- Or write `script.txt` in any text editor and double-click **`run.bat`**.

Both use the same format, described below.

Lines beginning with `#` are notes to yourself and are ignored.

---

## The only thing you actually need

```
NARRATOR: The sun is a star, and it is closer than you think.
SAM: How close?
NARRATOR: Eight light-minutes.
```

Three lines of text is a valid script. Everything below is optional.

Any name before the colon becomes a speaker. `NARRATOR` (or `NARR`, `N`, `VO`)
gets the narrator voice and a caption along the bottom. Any other name gets a
character voice and a speech bubble, and appears on screen.

**Timing is automatic.** Each line stays on screen exactly as long as it takes
to say. You never set durations.

---

## You don't have to repeat yourself

A line with no name carries on from the line before:

```
SAM (tired): I only slept four hours.
And I have a meeting at nine.
And I forgot to buy coffee.
BOB: That is three problems.
Solve them in order.
```

Sam says the first three lines, Bob the last two.

---

## The words are looser than they look

You do not have to remember the exact word. `confused` and `thinking` are read
as `dazed`, `worried` as `sad`, `annoyed` as `angry`, `scared` as `panic`,
`surprised` as `shock`, `sleepy` as `tired`, `sitting` as `sit`, `lying` as
`lie`. Places too, though these now reach the real thing rather than a
stand-in: `loo` is the bathroom, `datacenter` is the server room, `orbit` is
space, `petrol` is the filling station, `tube` is the subway. Over two hundred
words reach the fifty-nine locations.

And when a word really is unknown, the error suggests the closest one:

```
line 8: don't recognise (wooried). Did you mean 'worried'?
```

---

## Stage directions

All optional. Each goes on its own line.

| Direction | What it does |
|---|---|
| `[scene kitchen]` | change location. Fifty-nine of them, grouped and listed in `VOCABULARY.md`. A location holds until you change it. |
| `[scene kitchen night flood]` | the same place in a different state. **How it is lit:** `night` `emergency` `candle` `smoke`. **What happened to it:** `flood` `frozen` `ruin` `messy`. Two independent axes, so they combine. |
| `[fx] explosion` | something happening, on the next shot **only** - it does not carry on like a scene does. `fire` `explosion` `blood` `shake` `rain` `snow` `lightning` `sparks` `speedlines`. Each has a sound of its own. Add `left` `right` `middle` `high` `low` to place it, or `quiet` for no sound - left alone it goes off beside whoever is on screen, somewhere different every time |
| `[pop burger]` | an object swings into the next shot and is gone again. Fourteen of them, listed in `VOCABULARY.md`, each with its own sound. It lands on whichever side the person is not; add `left` `right` `above` to place it or `quiet` to silence it |
| `[chart bars] Calories a day \| Real food 2100 \| Processed 2600` | a picture of your numbers, as its own shot. `bars` `pie` `line` `scale` `stat` `steps` |
| `[trans] flash` | how the next shot arrives: `fade` `dissolve` `wipe` `slide` `iris` `blinds` `flash` `zoom` `blocks` `paper`. One join only |
| `[title] BIG LINE \| small line` | full-screen title card |
| `[label] HOUR 24` | banner across the top of the next spoken line |
| `[diagram brain]` | cut to a diagram. Available: `brain`, `clockface`, `meter`. `[diagram meter] WILLPOWER \| 100 \| 20` labels the bar and sets where it starts and ends. |
| `[list] HEADING \| item \| item \| item` | a full-screen bulleted card (up to 7 items) |
| `[note] some small print` | a small centred text box |
| `[end] BIG GOODBYE \| small line under it` | end card |
| `[pause] 1.5` | a beat of silence, in seconds - the picture holds. `[pause black] 1.5` cuts to black instead |
| `[bars] 2` | hold for two bars of the music. Use it with a dialogue line that has nothing after the colon for a shot where nobody speaks |
| `[sfx] boom` | a sound on the next line. `whoosh`, `boom`, `ding`, `thud`, `chime`, `tick` |
| `[music tense]` | change the music from here on: a ready-made name, a tune you wrote, `groove`, `synth`, a file from your `music` folder, or `off` |
| `[hide]` / `[show]` | take the character off screen / bring them back |
| `[captions pop]` | how dialogue appears from here on: `on` / `pop` / `off` / `none` |
| `[stage] sam, bob, joe` | put several people on screen at once, left to right (up to 8) |
| `[move] push` | how the camera travels across the next line: `still` `drift` `push` `pull` `left` `right` `up` `down` `sweep` `hit`. Never chosen for you. The cast travels slightly against the room during a move, which is what gives a flat picture depth. Pixel art never moves |
| `[mark] circle` | somebody draws on the picture in red pen: `circle` `arrow` `cross` `underline` `box` `tick` `scribble`. It gets drawn on over the first third of the line, the way a hand would. Add `left` `right` `above` to place it |
| `[crowd] 20` | fill the place behind the cast with people who are only scenery - no names, no lines, no moods. Up to 60. Drawn once into the background and kept, so forty of them cost the same per frame as none. `[crowd] off` empties it. It belongs to the **place**, so changing location clears it - write it after the `[scene]` line |
| `[shot] close` | how close the camera sits for the next line: `far`, `wide`, `mid`, `close`. Left alone the app chooses per shot - but never `far`, which is yours to ask for |
| `[bars] 4` | hold for four bars of the music, nobody speaking. The tune's tempo decides how long that is |

The `|` character separates parts. Spaces around it don't matter.

---

## A video with nobody talking

Leave the line off and the character is on screen saying nothing:

```
MUSIC: driving
CAST: max | stick | short | black | tan

[scene living]
MAX (happy, point):
MAX (wired):
[bars] 2
MAX (tired, slump):
```

That is a complete script. No narration, no voice needed - a character who
never speaks is not asked to have one - just moods and poses over the music.

**Silent beats are measured in music, not seconds.** One beat is one bar of
whatever tune is playing, so every cut lands on the beat; `[bars] 4` holds for
four. Change the music part way and the timing follows it: a bar of `driving`
is 2.3 seconds and a bar of `sad` is 3.75, and the app works that out from the
tempo rather than making you count.

You can mix the two freely - a spoken section, then a silent one over the
music, then back. A script with nothing spoken *and* `MUSIC: off` is refused,
because that video would have no soundtrack at all.

---

## More than one person on screen

Anyone who speaks walks on automatically. To put a group on screen before they
say anything - or to control the order they stand in - use `[stage]`:

```
[stage] sam, bob, joe, hank
NARRATOR: Four men volunteered for something they did not understand.
BOB (angry): I have a gun.
JOE (dazed): I have a gun and no plan.
```

Everyone keeps their own mood until you change it, so Bob stays angry while Joe
looks lost. The speech bubble points at whoever is talking. Up to eight people
fit; past two they shrink and stagger into rows so they overlap naturally.

`[stage]` with new names replaces the group. A `[scene]` change keeps the group
but resets everyone to that location's default pose.

**Making them look different** - `CAST` gives a person a fixed appearance:

```
CAST: mia | skirt | long | blond | glasses
CAST: gus | heavy | bald | beard
CAST: pip | child | curly | ginger | pale
CAST: bob | stick | short | grey | moustache | hat
```

| Dial | Words |
|---|---|
| body | `stick` `skirt` `heavy` `child` (also `thin` `dress` `big` `kid`) |
| hair | `short` `long` `bob` `bun` `ponytail` `curly` `bald` (also `afro`) |
| hair colour | `brown` `black` `blond` `grey` `ginger` |
| skin | `pale` `olive` `tan` `bronze` `dark` |
| shirt | `rose` `sage` `mustard` `blue` `lilac` `teal` `steel` `violet` `forest` `brick` |
| extras | `glasses` `beard` `moustache` `hat` |
| build | `skinny` `slim` `normal` `fit` `buff` `huge` |
| costume | `lifter` `gymbro` `runner` `coach` `boxer` `yoga` `newbie` `knight` `soldier` `king` `queen` `monk` `nun` `bishop` `peasant` `jester` `archer` `plague` `blacksmith` `merchant` `outlaw` `squire` `judge` `executioner` `witch` `hag` `hides` `furs` `loincloth` `gatherer` `shaman` (and the wardrobe below) |

**Build** is how much muscle somebody has, and it is a **different dial from
body** on purpose: `heavy` is fat and `buff` is muscle, so the same person can
be one, the other, both or neither. It runs `skinny` → `slim` → `normal` →
`fit` → `buff` → `huge`, and the jump from `normal` to `fit` is where the
V-taper appears — which is the whole before-and-after a training video is made
of. Other words that reach it: `scrawny` `lanky` `lean` `toned` `athletic`
`muscular` `jacked` `ripped` `swole` `bodybuilder` `massive` `hench`. Write
`build:normal` for the middle one — bare `normal` already means a stick body
and has since the first script.

A **costume** is one word and it changes the whole person — the garment, the
headpiece and the colour of every limb — so `CAST: pius | monk` is a brown robe
and a hood, arms included. Plenty of other words reach the same costume:
`armour` `lord` `friar` `priest` `serf` `fool` `hangman` `inquisitor` `beggar`
`accused` `crone`. Two of them are worth knowing apart: `witch` is what a woman
accused of witchcraft actually looked like — a neighbour in a shawl and a
headscarf — and `hag` is the pointed hat everybody pictures. Having both means
a script can put them side by side.

Words go in any order, and a second `CAST` line for the same person **adds to**
the first rather than replacing it — so you can define someone once at the top
and adjust them later.

Two words mean two things, so there's a rule: bare `short` and `long` are
**hair**, and bare `round` is a **body**. For the other meaning, name the dial:
`head:round`, `head:long`. Height is its own dial too — `height:tall`,
`height:small`, or a number from 0.7 to 1.25. Head shape is `head:` only —
`oval` `round` `square` `long` — and `height:` also takes a number from 0.7 to
1.25.

`CAST` describes people you can **see**, so `CAST: narrator` is refused — the
narrator is a voice. Give that voice a face with a line of its own:

```
NARRATOR BODY: sam
```

Sam then mouths every narrator line whenever sam is on screen, however many
other people are standing there — and nobody else ever does. A narrator's
`(mood)` becomes sam's mood as well, so `NARRATOR (sus):` puts the look on the
face you chose instead of on whoever happened to be nearby.

Leave the line out and narration moves no mouth at all. The engine used to
guess — the one person on screen got the narration, a group got nothing — which
meant the same voice came out of a different face in every scene and out of
nobody as soon as a second person walked on. That is what broken lip sync looks
like, so the guess is gone. A voice with no face beats the wrong face.

`NARRATED BY:` is accepted as the same line.

Skin works in both styles — though `sketch` keeps its white face unless you ask
for another tone. Shirt colour only means something in `pastel`: `sketch` draws
bodies as black line, so there is nothing to colour, and the editor hides the
shirt row when that style is selected.

You never have to touch any of this: anyone you don't define gets a look derived
from their name, so they still won't be identical twins. And in the editor's
**Look** tab you can click the pictures instead of learning the words — put the
cursor on one of their lines and click, and it writes the `CAST` line for you.

A stage direction on a `NARRATOR:` line applies to its explicit body, or to
the lone visible actor when no body is assigned. The latter changes acting only,
not lip-sync. For a group, use `[act] name pose mood` to select who acts.

To put a face on somebody who is **not speaking**, use `[mood]`:

```
[mood] stoned                  everyone on screen, and anyone who walks on later
[mood] agnes stoned            just that one
[mood] agnes stoned, tom happy several at once
```

`[build]` works exactly the same way and changes how much muscle somebody has
from that point on:

```
[build] buff                   everyone on screen, and anyone who arrives later
[build] dan buff               just that one
[build] dan buff, rob huge     several at once
```

`CAST` sets a shape for the whole script; `[build]` changes it mid-video, which
is the entire before-and-after. Without it the person at the start and the
person at the end have to be two different characters, and that is not the
story.

A bare `[mood]` with no name is the "everyone in this video" version — it
dresses the people currently on stage *and* becomes the default for anybody who
appears afterwards, so one line at the top covers the whole script. A named
`[mood]` overrides that one person from there on. Either way it holds until you
change it.

---

## The meter

`[diagram meter] WILLPOWER` draws a bar that **drains from 100% to 5%** over the
shot. That is a story about something running out, and it is the wrong story
for anything that climbs - so you can say where it starts and where it ends:

```
[diagram meter] GRAVITY | 100 | 200     climbs from 100 to 200
[diagram meter] BATTERY | 90 | 4        drains from 90 to 4
[diagram meter] EFFORT | 70             sits at 70, no movement
[diagram meter] WILLPOWER               unchanged: 100 down to 5
```

Above 100 the bar simply stays full and the number keeps counting - a bar
cannot be 200% full, but the figure next to it can say so.

**The editor shows one frame of this, not the whole thing.** Use the slider
under the preview to scrub through the shot: the meter moves, the clock hands
turn, the camera drifts and the pop captions light up word by word. Without it,
a meter looks permanently stuck at whatever value it happens to have at the
moment the preview samples.

---

## The camera

You do not have to think about this one. The frame used to sit in the same
place for the whole video, which is fine for thirty seconds and deadly for ten
minutes, so the app now picks a distance for every shot the way an editor
would:

- **wide** when the location changes, or when more than two people are on
  screen, so you can see where everyone is
- **close** when a face changes to a strong mood, or a short line lands hard -
  never two close-ups in a row
- **mid** the rest of the time

Held shots drift in very slightly over their own length, so a long line is
never a frozen picture.

Because it chooses, **the framing changes on lines you never wrote anything
on** - that is the feature, not a bug. If you would rather do it all yourself,
put `CAMERA: off` at the top: every shot then stays wide until a `[shot]` line
says otherwise, and adding one changes that shot and nothing else.

There is a third setting, for a channel whose whole look is one locked frame.
`CAMERA: wide` means there is one distance and nothing can change it - not the
app, and not a `[shot]` line either. This is the only place in the format where
a written line loses to a header, and that is the point of it: a script on its
sixth draft has close-ups scattered all through it, and finding and deleting
them by hand is the work you typed one line to avoid.

It locks the framing, not the frame. `[move]` still works, so the picture can
still drift, pan and tilt - a frame that never moves at all is a photograph
with a voice over it. The three moves that change how much of the room you can
see - `push`, `pull` and `hit` - quietly become `drift`, and `[shots]`, which
cuts inside one line, is dropped: a locked camera does not cut.

Override a single line with `[shot] close`, `[shot] mid` or `[shot] wide`
(also `face`, `tight`, `medium`). It applies to the next spoken line only, like
`[label]`.

There is a fourth, `[shot] far`, and the app never picks it for you. It stands
roughly twice as far back as `wide`: the room, the furniture and the people are
all drawn smaller together and the frame shows more of the place. It is not the
same as shrinking the characters — the scenery moves with them, which is the
difference between somebody standing across the room and somebody who is
suddenly a child. Use it when the point of the shot is where they are rather
than who they are: the establishing shot of a new place, or a person made small
by the size of what is around them.

Everything is drawn at twice the output size, so a close-up is a crop of a
bigger picture rather than a blown-up small one - it costs nothing in
sharpness. Cards, titles, lists and diagrams are composed as whole pictures and
are never cropped.

---

## Somebody doing more than one thing

`[react]` puts a person into a new pose and a new mood partway through a line:

```
[act] sam stand calm
[react] sam point shock 1.0
[react] sam celebrate happy on finally
NARRATOR: He stands there, and then he sees it, and finally he loves it.
```

The number is seconds into the line. `on WORD` is better where there is a word
to hang it on, because it is measured off the narration that was actually
spoken rather than guessed at from the length of the sentence.

Several of them on one person is a **track**: three poses across one line, in
order. That has always worked. What `MOVEMENT: on` at the top of the script
adds is that the body *travels* between them instead of cutting - the arm
swings up over about a quarter of a second, carries very slightly past where it
is going, and comes back. And each pose starts its own performance from the
moment it was called for, so a `jawdrop` two seconds into a line actually
drops, rather than arriving with its mouth already open.

Two poses that are not built from the same limbs - standing and lying on the
floor, say - still cut. A number halfway between those two is not half a
person, and a clean cut beats a confident mess.

It is off unless the script asks for it, so nothing you have already made
changes.

---

## Transitions

By default one shot simply becomes the next, which is right most of the time —
the eye stitches two shots together without being asked. A transition is
punctuation, and it says one of three things: time passed, we went somewhere
else, or that section is over.

One line at the top does the whole video:

```
TRANSITION: dissolve
```

That fires on every **change of place** — a new room, a card, a change of light
— and leaves two lines in the same room as a straight cut, because there is no
join there worth dressing.

There are ten, plus `cut` for none: `fade`, `dissolve`, `wipe`, `slide`,
`iris`, `blinds`, `flash`, `zoom`, `blocks`, `paper`. They are in the Look tab
as pictures, each caught halfway through. For one join on its own, put
`[trans] flash` on its own line before the shot it belongs to — like `[fx]`, it
covers one join and one only, and it beats the `TRANSITION:` line.

A warning worth more than the feature: a transition on every single cut is the
fastest way to make a video feel slow.

---

## Effect and object sounds

Every `[fx]` and every `[pop]` has a sound of its own — nine effects and
fourteen objects — and not one of them is a file. They are synthesised from
noise and sine waves at render time, which is why there is no samples folder,
nothing to download and no licence to worry about. Click any effect or object
in the Look tab to hear it.

One line at the top decides which of them play:

```
SOUNDS: on          effects and objects both (the default)
SOUNDS: effects     only [fx] — objects arrive silently
SOUNDS: objects     only [pop]
SOUNDS: off         neither
```

And a single one can be silenced where it stands:

```
[pop clock quiet]
[fx] explosion quiet
```

**Room tone.** Every location also carries an ambience under it — air and a
hum indoors, traffic on a street, surf on a beach, a monitor in a ward.
Generated to length, so there is no loop to hear and still no file. It is
deliberately barely there: you should only notice it when it stops. A card
keeps whatever room you were in.

**Transitions** make a noise too — a whoosh on a wipe, slide, zoom, iris or
paper, a stutter on blinds and blocks, a crack on a flash, a swell on a
fade. `dissolve` and `cut` stay silent, because the one job a dissolve has
is to go unnoticed.

An object's sound lands when the object does — a quarter of the way into its
beat, as it finishes swinging in — not at the start of the line.

---

## Moods and poses

Put one in brackets after the name:

```
SAM (tired): I'll just push through it.
SAM (shock, point): Wait, what is THAT?
```

**Moods:** `neutral` `happy` `tired` `exhausted` `shock` `dazed` `wired` `sad`
`strain` `angry` `shut` `panic`

**Poses:** `stand` `point` `rub` `slump` `coffee` `panic` `sit` `sitbed` `lie`
`collapse` `armsout` `kneel` `bow` `pray` `sword` `chained` `carry` `ride`

**Gym poses:** `squat` `deadlift` `press` `curl` `flex` `plank` `pushup` `run`
`stretch`. `squat`, `deadlift` and `press` come with a loaded bar, `curl` with
a pair of dumbbells, and `flex` is the double-biceps pose — put it on a `huge`
build and that is the shot the whole video is building to.

`kneel` `bow` and `ride` change what the legs do, so they are whole postures
rather than arm positions — `ride` draws the horse too. `sword` puts a raised
blade in one hand, `chained` puts irons on both wrists, and `carry` puts a load
in front. Most of what happens in a hall, a church or a court is somebody
putting themselves lower than somebody else, which is what `kneel` and `bow`
are for.

If you don't give a mood, one is guessed from the words in the line — "I'm so
tired" gets the tired face on its own. A mood or pose stays until you change it.

Because `panic` and `wired` are both a mood and a pose, a bare `(panic)` is read
as the mood. Write `(pose:panic)` if you meant the pose.

---

---

## Making content

The other packs describe the world. This one describes a **person being a
person in a room** — somebody who films things, checks their phone, is late,
and has to live with what the comments said. Most of it is meant to be used
with no narration at all.

### A phone is not a pose

It is a **thing**, and the same thing has to survive standing up, sitting down,
running for a bus and lying on the floor. So it is a dial, like a costume, and
every pose publishes where its carrying hand ended up:

```
[hold] phone            everyone on screen, from here on
[hold] mia phone        just that one
[hold] mia phone, dan cup
[hold] none             hands empty again
```

Twelve things fit in a hand: `phone` `cup` `keys` `bag` `camera` `mic`
`laptop` `clothes` `brush` `bottle` `snack` `remote`. It can go on a `CAST`
line too — `CAST: mia | skirt | hold:phone` — when somebody is never without
one.

The phone poses below bring **their own phone**, so you do not have to write
`[hold] phone` as well as `(selfie)`.

### Where they look

```
[look] phone            everyone on screen
[look] mia camera       just that one
[look] ahead            straight on again
```

`camera` `phone` `down` `up` `left` `right` `away`. It is the pupils and a few
percent of the head, and it costs one line — a character holding a phone while
staring down the lens is a mannequin, and this is the one word that fixes it.

### What the body is doing

Phone: `phone` `texting` `scroll` `selfie` `film` `showphone` `shockphone`.
Making things: `typing` `vogue` `makeup` `hair` `headphones` `mirror` `dance`
`dress`. Reactions: `facepalm` `hideface` `cringe` `celebrate` `shrug`
`freeze` `peek` `sneak` `search` `rush`.

`pose` and `posing` have meant the bodybuilder's flex since the gym pack
shipped, so the one where somebody strikes a pose for a camera is **`vogue`**.

Three new faces come with it — `bored`, `awkward` and `embarrassed`. The other
four the brief asked for already existed under other names: a side-eye is
`sus`, proud is `smug`, excited is `happy`, and a cringing face is `strain`.

### Acting: what they DO while the line is said (inkline)

A pose is a shape the body holds. A `[react]` is a flinch on one word. Neither
is what a person does while the narrator says "you slide, then you fly", and
in the `inkline` style there is a third thing for that: an **action**, which
lasts for the whole line and carries into the next one in the same place.

```
[do] hang                everyone on stage streams sideways off a post
[do] sam tumble          just Sam, thrown into the air and spinning
[do] jo cover            Jo crouches with her arms over her head
[do] off                 back to their poses
```

Actions: `tumble` `hang` `cling` `dragged` `slide` `crawl` `brace` `cover`
`stumble` `cower` `holdon` `listen` `flee` `float` `sink`; for a hunt, a
fire and a find: `track` (crouched over prints) `thrust` (a spear jab)
`throw` `knap` (striking flakes off a core) `tend` (feeding the fire)
`gather` (kneeling at a bush, picking) `eat` `give` `brush` (dusting off a
find) `fall` (a bad step, down holding the leg) `limp` `carry` (bent under
a bundle on the back) `enter` (walking in from the edge of the frame)
`watch` (crouched beside somebody, learning) `ghost` (the same figure at a
third of the ink) `fade` (thinning out to nothing over four seconds); for
a survival story: `drink` (crouched at the water, hand to mouth) `sick`
`firedrill` (crouched over a board spinning a stick; smoke after a while,
and with `[world] ember` the glow and the flame) `dig` `fish` (spear
angled at the water, jabbing) `sew` (a hide across the lap) `huddle`
(everyone sits shoulder to shoulder) `wake` (flat on the ground, up on
one arm, sitting). Three
are for a PAIR, and split themselves: `feed` (the first on stage eats, the
rest give), `help` (the first limps, the rest hold them up and walk them
home), `teach` (the first knaps, the rest crouch and watch), `treat` (the first
sits hurt with the leg out, the rest kneel and dress it). A held object is
dropped the moment its owner stops standing still, and a `[hold]` no longer
follows anybody into a different location. When somebody is down on the
ground the caption moves to the top of the frame so it is not across them.

The place acts too:

```
[world] fly              everything loose leaves the frame eastward
[world] return           it all comes back the other way
[world] wind 0.5         streaks and leaves, at half strength
[world] tilt             the ground lurches and the picture shakes
[world] wave             a wall of water crosses the frame
[world] fly, dark        two at once
[world] off
```

Effects: `fly` `return` `wind` `tilt` `wave` `debris` `still` `dark` `rumble`
`footprints` `smoke` `deer` (an animal grazing ahead) `flee` (it bolts)
`blood` (a splatter where something bad happened) `plants` (berry bushes)
`eyes` (pairs of eyes in the dark at the edges) `mammoth` (one on the far
ground, walking; `[world] mammoth 2` puts it on the person's own ground,
enormous, for the reveal) `blizzard` `ember` (the glow in the tinder, growing into
a flame, in front of whoever is making fire). A line that DENIES an action
("he cannot make fire", "he does not fall") stages nothing.
Both hold until the scene changes or `off`. The room itself never moves on
its own: the mountains, rocks and clouds of a place are drawn once per scene
and stay put until the location changes.

### The reader: the sentence stages itself (inkline)

You do not have to write `[do]` for every line. The engine reads each
spoken sentence, finds WHO is doing WHAT, and stages it:

```
NARRATOR: The nurse tapes the line in while you stare at the ceiling.
          -> lena: tapehand    sam: lietable
NARRATOR: The anaesthetist pushes the plunger. You go under.
          -> pal: syringe      sam: countdown
NARRATOR: You pick up the kid and run inland as the wave comes in.
          -> sam: carrykid, then flee; the others cover; [world] tsunami
```

Who is who comes from `[role]`, or from the set when you do not say:

```
[role] lena nurse, pal anaesthetist, mary kid, sam you
```

`you` (also `hero`, `patient`) is the person the narrator means by "you";
without it, that is the first on stage. Roles last the whole script.
Role words the narrator can use: nurse, anaesthetist (anesthesiologist),
surgeon, doctor (dentist, medic), paramedic, porter, kid (child, boy,
girl, son, daughter, baby), mother, father, partner (wife, husband),
friend, stranger (person, man, woman, somebody), lifeguard, police,
soldier, teacher, student, neighbour, pilot, driver, captain, crew,
scientist, hunter, elder, reporter; `everyone`/`people`/`the family` is
everybody on stage. "The doctor" finds an anaesthetist or a surgeon too.

The SET is read off the plate name (`theatre_*`, `ward_*`, `corridor`,
`beach_*`, `kitchen`, `street`, `hilltop` ...): hospital, ward, corridor,
beach, home, street, wild. In a set, a cast with no roles takes the set's
roles in order (hospital: anaesthetist, nurse, surgeon, porter; beach:
partner, kid, lifeguard, stranger), and everybody with nothing to do
does their role's BUSINESS - a nurse watches the monitor, the
anaesthetist leans over the head of the table, a kid holds on, a
lifeguard scans the sea, whoever is speaking talks. Nobody stands there.

Rules the reader follows:

- The first person named before the verb does it. "The nurse tapes your
  hand": the nurse. Things done TO you by somebody with a job ("the drug
  goes in", "the tube goes down your throat", "a dentist put a man to
  sleep with ether") go to the right person: the drug to the
  anaesthetist, the tube to you, the ether cloth to the dentist.
- A sentence with a THING as its subject ("the wave comes in", "it goes
  over the road") makes nobody walk in; but everybody reacts to it when
  the verb is a reaction (the phones buzz: everyone checks a phone; the
  sound arrives: everyone listens).
- Somebody lying on the table stays lying until the line gets them up:
  "the surgeon cuts" does not stand the patient up, "you shiver" in a bed
  is `shiverbed`, "you look up" on the table is `lietable`. A `[do]`
  written on THIS line always wins; a `[do]` from an earlier line is the
  default the reader can move on from ("you count backwards" after
  `[do] sam lietable` is a countdown).
- A denied verb stages nothing ("he does not fall", "you can't move" is
  `gripfail`, not a move). Two verbs for one person chain ("you slide,
  then you fly").
- An object in the sentence the engine can draw in a hand ("with a
  torch", "her phone") goes into that hand for the rest of the scene.

Check what a line does without writing a script:

```
python tools\say.py "The surgeon cuts while the nurse watches the trace." sam,pal,lena pal=surgeon hospital
python tools\say.py --verbs        every verb the reader knows, by action
python tools\say.py --roles        every role word, the sets, the business
```

And before any render, `run.bat` prints the SAID vs SHOWN table
(`tools\coverage.py`) and writes a BEAT SHEET (`out\<name>\beats_1.png`):
one frame per line with the line and the actions under it. A beat whose
picture is not what the line says is a beat to fix - a verb the reader
does not know yet (add it to `vm\reader.py` VERBS: one regex, one action,
every story has it from then on), or a `[do]`/`[role]` in the script.

**The detail shot.** `[shot] detail` crops in on the point where the tool
meets the work - the drill on the board, the hammer on the core, the hands
on the wound, the spear at the fish - instead of the face. Use it in the
middle of the pattern WIDE (the situation) → DETAIL (the mechanism) →
reaction (the consequence). The hands are solved so they land on the tool,
and the drill, core, ember and fish are drawn where the hands are.

**Sequences.** Some lines describe a process rather than a moment, and for
those there are whole-screen diagrams that BUILD while the line is spoken
(`[stage]` with nobody, then the diagram):

```
[diagram compare] sam nea    the two of them side by side, measured: shorter, wider, deeper, shorter limbs
[diagram levallois]          a core shaped blow by blow, the blade drawn dotted before it exists, one strike
[diagram healing]            a bone breaking (a splatter), knitting week by week into a ridge that stays
[diagram valleys]            small groups in valleys; forests open, animals move, ice comes down, groups go out
[diagram mixing]             generation by generation, a small line absorbed into a larger one
[diagram bush]               a ladder crossed out; a bush where most branches stop and one carries on
[diagram range]              two home sites: a day's walk from one, shell and stone from far away for the other
[diagram riverfilter]        the bank in section: murky river, a hole dug a step back, water seeping through sand and rising clear
[diagram firemaking]         tinder, board and drill; spin; dust, smoke, a coal; into the nest; blow; flame
[diagram deadfall]           a rock propped on a stick with bait; the animal nudges it; thud
[diagram burn] HEADING | 400 | 800   what the cold costs per hour as bars (your two numbers: shivering, walking in snow; none = proportions only), beside a fat store draining
```

Places for a night and a hut: `nightfire` (open ground at night, stars, a
fire ring that is the only light) and `bonehut` (inside a hut of mammoth
bones and hides, hearth lit).

**The frozen world** (the "worst winter" episode). Real landmarks drawn
under ice, all outdoors, snow on every ledge: `frozenfalls` (Niagara: the
curtain frozen into ribs, mounds of frozen mist, slabs in the river; also
`niagara`) `frostfair` (the Thames frozen solid, the old bridge, tents on
the ice; `thames`, `london`) `chicago` (the skyline, steam off the frozen
lake) `darkstreet` (a street with the power out, poles and iced lines; `texas`,
`blackout`) `orangegrove` (rows of orange trees under frost; `florida`)
`drifts` (brownstones buried to the second floor, a pole down; `newyork`)
`timessquare` (dark screens, an empty street, one traffic light blinking)
`venice` (a frozen canal, a gondola stuck in it) `colosseum` (`rome`)
`paris` (the iron tower rimed, ice blocks piling against a bridge; `seine`)
`snowdunes` (orange dunes with snow on every crest; `sahara`) `redsquare`
(`moscow`) `icepalace` (a palace of ice blocks, lanterns inside, at night)
`oymyakon` (log houses, smoke straight up, ice fog, a car left running;
`siberia`) `tokyo` (a street of signs and lanterns, a train stopped)
`volcano` (`tambora`: the column, the cloud spreading, ash) `harbour`
(`sydney`: full sun, the arch bridge, the sails) `departures` (the board,
every line red).

Actions for the cold, each one putting the body in touch with the place:
`shiver` (hugging himself, trembling, breath in the air) `breath` (both
hands cupped to the mouth, a cloud on every breath) `touch` (a hand laid
flat on a block of ice ahead, frost spreading under the palm) `scoop`
(kneeling, both hands into the snow, lifting a handful) `pickup` (crouched
on the dry riverbed, picking something up and holding it to the light)
`push` (leaning into a stalled car, both hands on it, feet dug in),
`burnfurniture` (kneeling at a fire, feeding it a chair leg). And the
events a narration names in passing, ACTED rather than popped in as an
icon - the thing is drawn where the hands are, in the place: `lighttracks`
(kneeling at the rails with a torch, the fire running along them)
`turnspit` (turning the crank, an ox over the fire ahead) `printpress`
(hauling the lever) `raiseglass` (a goblet lifted, the wine in it frozen)
`lieice` (flat on a bed of ice) `shop` (reaching into empty shelves)
`pushtruck` (leaning into a stuck delivery truck) `lead` (walking on with
a rope back to the animal). The place can hold the big things too:
`[world] elephant 2` (on the person's ground), `[world] train` (nosed
into a drift on the far ground), `[world] ship` (held in the ice of the
water behind), and `[diagram toll] TEXAS, 2021 | 200` draws the dead as a
crowd of figures going red to the number. `[pop]` objects for the rest:
`envelope` `trackfire` `chair` `ox` `press` `elephant` `wine` `icebed`
`orange` `candle` `gondola` `locomotive` `ship` `truck` `shelves`
`thermometer` `snowflake` `sunicon` `jeticon` - use them only when nobody
can act the thing. The
world: `snow` (steady snowfall) `frost` (ice crystals growing in from the
corners of the frame) `blackout` (every light dies; a cold dark drops)
`ash` (grey ash drifting down, the light going brown) `steam` (plumes off
the ground or water) `sun` (full sun, the frame warming). Sequences:

```
[diagram vortex]                  the Earth from above the pole: a ring of wind spinning tight, then wobbling, splitting, the cold spilling out
[diagram stratwarm]               a slice of the air: the stratosphere 30 km up heating in days, the cold under it pushed down and out
[diagram coldmap]                 the north from above: the blue pouring over North America, then Europe, then Asia
[diagram tambora]                 a volcano, ash across the sky, the sun dimming, snow on green fields
[diagram hemisphere]              the globe side-on: the north half white, the south in the sun; then it rolls
[diagram thermo] CHICAGO | 0 | -31   a thermometer dropping from the first number to the second, the figure counting down
[diagram timeline] 1683, 1709, 1888  a line of years, each dropping in as a pin (a heading first if it is not a number)
[diagram icejam]                  the river from above: ice blown into the mouth until it packs shut, the falls going quiet
```

Lines that say *frostbite*, *solid ice*, *picked up things*, *engines
running*, *snow falls on*, *lose power*, *the ash*, *it's summer* stage
these on their own.

`[hide]` empties the stage for a beat (a room with nobody in it); the next
`[stage]` fills it again.

**A painted place behind the cast.** `[plate niagara]` puts
`plates\niagara.png` behind the people instead of the drawn room - a
picture painted in AI Cartoon Lab (or any image; it is scaled to fill the
frame). Write the `[scene]` first: it still gives the shot its ground
line and its mood, and the plate holds until the next `[scene]` or
`[plate off]`. Everything else is unchanged: the cast acts on the
painting, the world effects fall over it, the captions and pops sit on
top. A missing plate falls back to the drawn room and says so once.
`plates\winter_short.txt` lists `name | what the picture shows`, and
`ai_cartoon_lab\MAKE_PLATES.bat` paints every one that is not there yet
(about 40 seconds each; no people in them, by prompt). The two-minute
episode `scripts\winter_short.txt` is built this way, and
`MAKE_PLATES.bat asteroid_earth` paints another episode's list.

**Plates are still pictures.** The movement in a shot comes from Video
Maker: the cast acting, the effects over the painting, the pops. (The
engine can also play a `plates\name.mp4` clip under the cast if one is
put there by hand, forward and back for the whole line, and
`MAKE_PLATES.bat name --clips` would make them with the Lab's AI video;
that is off by default because the AI clips are not reliable.)

**The rule, and the check for it.** Everything the narrator says is on
screen, acted by the people or drawn as a sequence; a person standing
next to a picture is a mistake. `tools\coverage.py scripts\x.txt` lists
every spoken beat as SAID vs SHOWN (who does what, the world effect, the
sequence, the pop, the plate) and marks `[!!]` any beat where somebody is
idle while the line describes something being done, or a thing in the
line has no picture. `run.bat` prints it before every render. Aim for
`0 of N beats flagged`.

**Which app draws what.** AI Cartoon Lab paints the PLACE, and only the
place: no fireball, no wave, no explosion in the painting (the AI gets
those wrong). Video Maker draws the event over it - `[world] strike` is
the whole hit on the open sea: the rock comes down out of the top of the
frame, the flash, the column climbs and falls, the rings roll out - and
the people acting the line, the effects that have to time to the words (the
flash, the sea pulling back, the wave rising, the ash), the pops, the
captions and every mechanism sequence (`[diagram]`), because those have
to build while the line is spoken. `scripts\asteroid_earth.txt` is the
ten-minute episode built this way: twenty one painted plates.

**A sequence over a painting.** A `[plate]` before a `[diagram]` beat keeps
the picture under the sequence, through a wash of paper, so the drawing
about the Chilean coast is drawn over the Chilean coast.

**You mostly do not have to write any of this.** In `inkline`, every line is
read for what it says: *thrown*, *slide*, *fly*, *hold on*, *wind*, *wall of
water*, *the ground stops*, *silence*, *comes back* and so on stage the
people on screen and the room from the word that says it, and "you slide,
then you fly" slides first and flies second. A `[react] sam falling` is a
tumble from its cue word on. A noun with a picture (car, moon, tree, clock,
water...) pops its icon on the word, with a whoosh. A line ending in `?` or
`!` cuts to the face for its last third. Anything you write by hand wins over
all of it; `[do] off` and `[world] off` switch the guessing off for that
place.

**A director on your own PC (free).** `python tools\direct.py scripts\x.txt`
reads every narrated line the script does not stage itself and asks a local
language model (Ollama, https://ollama.com, no account) what each person on
stage should be doing and what the place should show, checked against the
lists above; it writes `x_directed.txt` with the `[do]` / `[world]` /
`[diagram]` lines inserted for you to read and render. Without Ollama it
prints what the built-in rules stage for each line, which is the same thing
`make_video` does on its own.

### The phone's own furniture

```
[notification] DRIVER | Arriving in 2 min
[message] MUM | are you coming or not
[comment] user_2481 | why does he walk like that | 4.2K
[counter] VIEWS | 2.8M
```

Each one goes up on **a beat of its own** — the interruption is the shot — and
then **stays up** over the reaction that follows. It comes down when the
location changes, or when you say so:

```
[notification] off
```

It is drawn last of everything, above the characters and the cards, and it
lives in the top half of the frame where no subtitle can reach it. Deliberately
nobody's app: a dark rounded card, a square where an icon goes, a bold line and
a quiet one. The bundled fonts have no emoji in them, so an emoji inside one is
dropped rather than printed as a hollow box.

### Changing what they are wearing

`CAST` dresses somebody for a whole video. `[wear]` changes it part way
through — which is the only way to write a video whose entire subject is the
clothes:

```
[wear] archer           everyone on screen, from here on
[wear] sam monk         just that one
[wear] sam king, jo nun
[wear] off              their own clothes again
```

It takes any of the costumes a `CAST` line takes. A floor-length robe swallows
most arm poses, so a reveal shot of one is worth framing on the outfit rather
than on a gesture.

### Four rooms

`creatorstudio` `vanity` `closet` `carinterior` — and every one of them takes
`messy`, which is where most of the jokes are:

```
[scene creatorstudio messy]
```

Everything else a creator video needs is already here. A bedroom is a bedroom
whoever is filming in it.

### Framing a shot nobody speaks on

`[shot]` now works on a silent beat. It used to be quietly overwritten by
whatever the previous shot was, which only mattered once scripts started being
written with no dialogue in them at all — and a silent beat **is** a shot:

```
[look] mia camera
[shot] close
MIA (shockphone, shock):
```

---

---

## Fit checks, and everything worn

A male fashion video is five shots in some order: front, side, back, shoes,
watch. The engine could draw one of them.

### The five shots

```
[shot] fit
MAX (fitfront):
[trans] handcover
MAX (fitside):
MAX (fitback):
MAX (watchshow):
MAX (shoeshow):
```

`[shot] fit` frames **head to toe**. `wide` shows the room and `mid` cuts the
legs off at the knee, and neither is any use for a video about a pair of shoes.

`fitback` draws the character **without a face** - turned away. `shoulderpose`
is the other one: turned away with the head round, which is the single frame
that shows an outfit and a face at the same time.

### Standing still, on purpose

`handsinpockets` `onehandpocket` `armscrossed` `adjust` `adjustcuffs`
`chinrub` `leanwall` `sitforward` `manspread` `lookdownatfit` `fitfront`.
Half of these are deliberately almost nothing - fashion content is made of
somebody standing there looking comfortable, and every pose in this engine
before them was busy doing something.

`fistbump` and `brohug` are built for two: put both characters on stage and
give them the same pose facing each other.

`doublebicep` and `chestpose` are the physique ones. `flex` is still the
one-arm version it always was.

### Worn, not held

These go on a `CAST` line and stay on. They are not poses:

```
CAST: max | stick | short | black | shoes:chunky | wrist:watch | neck:chain
CAST: max | hat:cap | glasses:shades
```

Shoes: `low` `chunky` `high` `runner` `boot` `loafer` `slide`.
Wrist: `watch` `smartwatch` `bracelet` `band`.
Neck: `chain` `pendant` `cord`.
Hats: `cap` `beanie` - and plain `hat` is the one it always was.
Glasses: `shades` - and plain `glasses` is the one it always was.

Most of them work as a bare word too: `CAST: max | sneakers | watch | chain`.
Bare `cap` still means the old hat, because it always has.

The watch lands on whichever hand ends up furthest across the frame, which is
the one every pose raises - so `watchshow` needs no special case.

### Changing outfit on a beat

```
[trans] handcover      a hand crosses the lens and the clothes have changed
[trans] snap           a jump cut with a kick in it. Lands on a music beat
[trans] spin           whips out sideways, whips back in
```

Put one before a `[wear]` line and the change happens inside the transition.

### Gaming, tech and cars

Rooms: `gamingroom` `driveway` - plus `carinterior` from the creator pack.
Poses: `gaming` `rage` `victory` `headseton` `unbox` `drive` `startcar`
`leanoncar`.
In the hand: `controller` `headset` `keyfob` `shoebox` `shoe` `tablet`.

`gaming` brings its own controller and `unbox` its own box, the same way the
phone poses bring a phone.

---

---

## The wardrobe

Forty outfits, on top of the gym and medieval sets that were already there.
They go on a `CAST` line or a `[wear]` line, same as any costume:

```
CAST: sam | stick | short | brown | tan | varsity
[wear] sam trench
[wear] sam off
```

**The ice age** `hides` (one hide over a shoulder, a cord at the waist)
`furs` (a heavy fur cloak with a hood) `loincloth` `gatherer` (a hide dress
with a shell necklace) `shaman` (bone necklace, antlers). Aliases: `caveman`,
`prehistoric`, `huntergatherer`, `neanderthal`, `iceage`, `forager`, `elder`.
Every costume, body (`skirt` `heavy` `child`), build (`skinny` to `huge`),
height, hair colour, beard, moustache and glasses is drawn in `inkline` too.

**Jackets** `varsity` `bomber` `biker` `leatherjacket` `technical`
`denimjacket` `shearling` `stagejacket` `fringe` `racing` `quilted`

**Suits** `relaxedsuit` `velvetsuit` `creamsuit` `emeraldsuit` `goldbuttons`
`pinstripe` `ascot` `tailcoat` `cubansuit`

**Coats** `trench` `overcoat` `capecoat` `longcardigan`

**Knitwear** `cricketknit` `graphicknit` `rugby`

**Bulk** `puffer` `anorak`

**Open shirts** `campshirt` `satinshirt` `crochet`

**Layered over** `waistcoat` `utilityvest`

**Wrapped** `wrapjacket` `kiltlayer`

**On its own** `sailorsuit`, plus `hoodieblue` and `tracksuit`.

Most take a plainer word too - `suit` `leather` `denim` `cape` `kimono`
`hawaiian` `tuxedo` `cowboy` `kilt` `sailor` `trackies`. As everywhere else
in this format the bare words were added LAST, so nothing you have already
written changes meaning.

### What forty outfits actually buys you

Nine shapes carry all forty. That is not a shortcut, it is the honest limit
of the format: at 9:16 on a phone a suit is a suit, and four suits differ by
colour and nothing else, because a pinstripe is one pixel wide there. What
DOES survive is the silhouette - where the hem falls, how wide the shoulder
sits, whether the front is open, what the collar does.

So expect about twenty distinct pictures out of the forty names. The rest are
palette changes, which are still worth having when a script needs three fits
in a row that read as different outfits.

---

---

## Landing something on a word

Everything else in this format happens at the top of a beat. `[cue]` happens
on a **word**.

```
[cue] pressure | pop bang
[cue] 465 | label 465 DEGREES
[cue] melt | fx shake
SAM (point, focused): The surface is about 465 degrees and the pressure is ninety-two times ours.
```

The word is matched in the line underneath. A cue can fire `pop` (any object),
`label` (the same banner `[label]` draws) or `fx` (any effect) - the three
things that already know how to start at a moment and play out from there. A
camera `[move]` is not on the list, because a move belongs to the whole beat
and half a push is not a thing.

### How it knows when the word is said

Off the voice itself. The engine already measures a "how much speaking has
happened by now" curve from the rendered clip - it is what makes the pop
captions follow the voice - and a cue reads the same curve. So a pause at a
comma consumes no words and the cue still lands on the right one, which
counting on the clock would not.

Word weights are syllables rather than letters, for the same reason: `2,920`
is five characters and takes most of a second to say.

### Numbers

`[cue] 465` means the word `465` if the line contains it, and the 465th word
if it does not. The literal always wins, because that is what anybody writing
it meant.

---

## How big the letters are

Every card's text size used to be fixed, so a title one word too long ran off
the side of the frame. Now any card takes a size word inside its brackets:

```
[title huge] WHAT IF | you never slept
[end small] ONCE THE HUNT STARTED, WHO WAS NEXT? | Subscribe for more.
[list big] WHAT SLIPS | Reaction time | Memory
[note tiny] Practices varied by country and by century.
[label big] HOUR 24
```

Sizes: `tiny` `small` `normal` `big` `huge`. Works on `[title]` `[card]`
`[list]` `[note]` `[end]` and `[label]`.

For the whole script at once, including the headings on charts and diagrams:

```
CARD TEXT: big
```

A card that names its own size beats that. Nothing shrinks to fit on its own —
if you write a long line at `huge` it will run off, and that is your call to
make.

---

## An ElevenLabs voice

If you have an ElevenLabs plan, any voice in your account can narrate:

```
VOICE: narrator | eleven:Adam          a voice from My Voices, by name (or its voice id)
VOICE: pal      | eleven:v3:Brian      the v3 model: more acting, no speed control
```

Put your API key on one line in `video_maker\eleven_key.txt` (never in a
script). `python tools\eleven_voices.py` lists your voices and how much
credit is left; `python tools\eleven_voices.py Adam` speaks a test line.
Every line is cached under `voices\eleven\cache`, so a re-render costs
nothing and only new or changed lines use credit (a 10-minute video is
about 9,000 characters). The mood of a line sets the voice's stability and
style, and `PACE:` sets its speed, the same as the built-in voices.

## Metadata

Put these anywhere, usually at the top:

```
STYLE: pastel
FORMAT: both
TITLE: What If You Never Slept?
COVER: WHAT IF | YOU NEVER | SLEPT?!
VOICE: sam | daffy
CAPTIONS: off
MUSIC: chase
```

`STYLE` picks how the whole video is drawn (see **Art styles** below). Leave it
out and you get `sketch`.

`FORMAT` picks which cuts to render (see **Which cuts** below). Leave it out and
you get both.

`COVER` sets the three lines of thumbnail text.

### The thumbnail

The cover is now a real frame of your video — right art style, right character,
no subtitle bar — with your three lines of text over it. **Open the Cover tab in
the editor and drag them where you want.** Everything you do there is written
back onto two lines of your script, so a cover you liked is still there
tomorrow:

```
COVER: GRAVITY | DOUBLES | FOR 1 HOUR.
COVER LAYOUT: shot:4 | face:panic | t1:5,7,17,#ffd23f | t2:5,31,8.5,#fbfbf7 | t3:5,44,13,#e8493f
```

`t1`, `t2`, `t3` are the three lines: **x, y, size, colour**. All three are
percentages, not pixels, so one layout works for both cuts: x and y are measured
from the top-left, and **size is a percentage of the frame width**. Width rather
than height on purpose — 17% of the height is 184px across a 1920 cover and
326px across a 1080-wide phone cover, and the words ran off the side.
Colour takes a hex value or a name (`yellow` `white` `red` `black` `blue`
`green` `orange` `pink`).

| Dial | What it does |
|---|---|
| `shot:4` | which shot of your script becomes the picture. Leave it out and the app picks the best face it can find — eyes open, standing, strong expression |
| `face:panic` | override the expression on that shot |
| `pose:point` | override the pose |
| `scene:field` | override the location |
| `bg:mypicture.png` | use your own picture instead of a frame. Put the file in the `covers` folder, or add it from the Cover tab |

### Making it loud

A thumbnail is looked at for a third of a second next to nine others, so it is
allowed to be louder than the video. All of these are off unless you turn them
on, in the Cover tab or on the same `COVER LAYOUT:` line.

| Effect | What it does |
|---|---|
| `cut:on` | **the character alone, with no background** — cut out and dropped on top of whatever is behind. Works over your own photo, over a flat colour, over anything |
| `glow:yellow` | a coloured halo around the cut-out figure. Any colour name or hex; `glowsize:2` makes it thicker |
| `bgfx:blur` | what happens behind him: `blur` `dark` `grey` `burst` `wash`, or a hex colour for a flat background |
| `punch:1.3` | saturation and contrast lift on the finished picture |
| `vignette:0.5` | darkened corners, pulling the eye to the middle |
| `shadow:on` | a hard offset shadow under the text — big type wants weight |
| `t1:x,y,size,colour,band,tilt` | the last two are optional: a solid block behind that line, and a tilt in degrees |

**How the cutout works**, since it looks like it should need a model: the shot
is rendered twice, once with the character and once without, and the two are
subtracted. Everywhere he is not, the frames are identical to the byte — so the
difference *is* him, exactly, in every art style including pixel.

Nothing here is required. With no `COVER LAYOUT:` line at all you still get a
sensible thumbnail.

### Voices

**Built-in voices (free, licensed, no recording).** Run
`tools\install_kokoro.bat` once, then name a voice on the `VOICE:` line:

```
VOICE: narrator | am_michael
PACE: 1.1                   <- how fast everyone talks: a number 0.7-1.4, or slow / fast / faster
COLOUR: vivid               <- inkline only: a sky, greener ground, brighter fills, a saturation lift. `paper` is the muted default
VOICE: mia | af_heart
```

American women: `af_heart` `af_bella` `af_sarah` `af_nicole` `af_sky` `af_nova`;
American men: `am_michael` `am_adam` `am_fenrir` `am_liam` `am_eric` `am_onyx`;
British: `bf_emma` `bf_isabella` `bm_george` `bm_lewis`. These are Kokoro
voices (Apache 2.0): fast on a CPU, very stable, no accent but the one you
pick, and the mood in brackets changes their pace. Words the voice does not
know go in `pronounce.txt` at the top of the project, one `word = how` per
line (a few for this channel are built in: Neanderthal, Denisovan, Shanidar).

**A voice of your own, by mixing.** Two or three built-in voices can be
averaged into a new one nobody else has: `VOICE: narrator |
am_onyx*0.6+am_michael*0.4` (weights optional; `af_heart+af_sky` is half
and half). Built-in voices also now take their mood from the brackets in
three ways rather than one: pace, a little pitch (a `(tired)` line sits
about 2.5% lower, `(shock)` 3% higher) and a little level; every line
gets its own +/-1.5% nudge to the rate so no two sentences are read at
one identical speed; and sentences get a soft breath in front of them
from a synthetic bank, the way cloned voices get the speaker's own.

Otherwise, **every part is spoken in a voice you recorded**,
in the editor's **Voices** tab — a 10-30 second sample each, once, and the app
can then say anything in that voice.

Which recorded voice plays which part is decided in this order:

1. a `VOICE:` line, if you wrote one — `VOICE: mia | wife`
2. a recorded voice with the **same name as the character** — record one called
   `sam` and every `SAM:` line uses it, no `VOICE:` line needed
3. for narration only, a voice called **`narrator`**

If a character is left with nobody to speak for them, the app says so before it
starts rather than twelve minutes into a render. While you are still writing
it is only a warning along the bottom of the editor — you can write and preview
a script long before you have recorded anyone.

Setup is one-time: run `tools\install_voice_cloning.bat` (about 2 GB), then the
first line you generate downloads the model (about 1 GB). After that it is
fully offline like everything else.

**Speed.** Cloning runs about 7× slower than realtime on a CPU, so a two-minute
video takes roughly twelve minutes the first time — much faster with an NVIDIA
GPU. Every clip is then cached against the exact words that made it, so
re-rendering after an edit only re-speaks the lines you actually changed. The
second render of a script is usually seconds.

**How a line is delivered.** The mood in brackets is heard, not just seen:
`NARRATOR (tired): ...` is quieter and slower, `SAM (shock): ...` louder and
quicker, `sad` softer, `angry` harder, and so on for every mood the format
knows. A line with more than one sentence in it, where one is short, is
spoken in pieces with a breath between them - "Off. Like a light." lands as
two, with a longer pause in front of the short one. Numbers are said as
numbers: 1,600 is sixteen hundred, not "one, six hundred"; $2,300,000,000 is
two billion three hundred million dollars; 21st is twenty-first; km/h is
kilometres an hour.

**More than one recording per voice (optional, recommended).** Next to the
`reference.wav` the editor records, you can drop extra clips in the same
folder (`voices\custom\<name>\`):

```
reference_soft.wav       quiet, slow, low - read something sad or tired
reference_intense.wav    urgent, loud - read something that scares you
reference_shock.wav      a clip for one specific mood, if you want one
```

Lines in a soft mood (tired, sad, exhausted, worried...) are cloned from
the soft clip, intense moods (shock, panic, angry, yell...) from the intense
one, everything else from `reference.wav`. The timbre is the same you; the
tone comes from a recording that already has it, which the model does far
better than it fakes it. Ten to twenty seconds each, same microphone, same
distance.

Only clone your own voice, or one you have permission to use. Cloning someone
else without it is illegal in a growing number of places, and every generated
clip carries an inaudible AI-voice watermark.

### Subtitles

`CAPTIONS: pop` gives you the big centred captions that light up one word at a
time - what short-form video looks like now, and what people read when they
watch with the sound off. It replaces both the narrator bar and the speech
bubbles: one style for everybody.

| `CAPTIONS:` | What you get |
|---|---|
| `on` *(default)* | narrator bar along the bottom, speech bubbles for characters |
| `pop` | one big caption for everybody, word by word |
| `off` | speech bubbles only, no narrator bar |
| `none` | no on-screen text at all |

The word timing is measured from the narration itself. Each clip is read back
and the highlight follows where the sound actually is, so a pause the voice
takes does not advance the words. Numbers are weighed by how they are *said* -
`2,920` is five characters but six spoken words, and takes 78% of the time to
say "That's 2,920 hours." Counting characters put the highlight on `hours.`
while the voice was still saying the number; measuring the clip does not.
No alignment model, nothing to install.

`CAPTIONS` controls on-screen dialogue text. Narration always plays either way;
this only changes what is drawn.

| Value | Narrator subtitle bar | Speech bubbles |
|---|---|---|
| `on` | yes | yes |
| `off` *(what the shipped scripts use)* | no | yes |
| `none` | no | no |

`[captions off]` mid-script switches it for the shots that follow, so you can
drop subtitles for one wide shot and keep them elsewhere. `--captions on` on the
command line overrides whatever the script says.

Title cards, `[label]` banners, `[list]`, `[note]` and `[end]` are unaffected -
they are on-screen graphics, not subtitles.

### Music

There are four things `MUSIC:` can name, and they all work the same way:

| `MUSIC:` | What plays |
|---|---|
| a ready-made name | `steady` `driving` `tense` `gentle` `sad` `playful` `epic` `news` `hype` `thinking` `dark` `chase` — nothing to write |
| a tune you wrote | a `TUNE` block in this script — see below |
| `groove` | the built-in drum-and-bass kit |
| `synth` *(default)* | the old humming tone bed |
| a file name | anything in your `music` folder |
| `off` | silence |

`MUSIC: tense` is a complete answer — the ready-made tunes work by name and
need nothing else in the script. Name a tune of your own `tense` and yours wins,
so a preset is a starting point rather than something you have to work around.
The editor's **Music** tab lists all twelve as buttons: clicking one drops it
into your script as an ordinary `TUNE` block you can then edit.

Mid-script, `[music name]` switches to any of them from that shot onwards, and
the change cross-fades over about 1.6 seconds:

```
MUSIC: chase                <- for the whole video

[music groove]              <- from this shot on
[music off]                 <- silence under this part
```

### Writing a tune

A tune is written in the script like everything else:

```
TUNE: chase
  tempo 96
  chords Am | Am | F | G
  kick    x...x...x...x...
  snare   ....x.......x...
  hat     x.x.x.x.x.x.x.x.
  bass    x.....x.x.......
  chord   x...............
END

MUSIC: chase
```

Sixteen steps is one bar. `x` is a hit, `X` is an accent, anything else is a
rest, and spaces are ignored — write `x... x... x... x...` if it reads better.
Write thirty-two steps and it is a two-bar phrase; a short row repeats inside a
long one, so `hat x.` is a valid hi-hat part.

Everything except the rows is optional. The shortest tune that works is:

```
TUNE: simple
  kick  x...x...x...x...
END
```

| Line | What it does |
|---|---|
| `tempo 96` | beats per minute, 40 to 200. Left out, you get 82 |
| `chords Am \| Am \| F \| G` | one chord per bar, repeating. `Am`, `C`, `F7`, `Dm7`, `Gmaj7`, `Esus4`, `Bb5`, `Cdim` and friends all work |
| `kick` `snare` `hat` `openhat` `bass` `chord` | the six parts |

Put a tune block anywhere — above or below the script, it makes no difference.
Write as many as you like and switch between them with `[music]`.

**You do not have to type any of it.** The editor's **Music** tab is the same
tune as a clickable grid: click steps in, set the tempo and chords, and the
`TUNE` block is written into your script as you go — the same round-trip the
Cover tab does.

- Clicking a ready-made name **plays it and writes nothing**. Try all twelve
  and your script is still untouched; it only becomes a `TUNE` block if you
  change something in it, and **Use in video** on one you have not changed is
  a single `MUSIC:` line.
- **Delete** removes a tune, and any `MUSIC:` or `[music]` line left pointing
  at nothing goes with it. Ctrl+Z puts it all back.
- **Play** plays it immediately, without rendering anything.
- **under my voice** plays it beneath one of your recorded voices, through the
  real ducking and limiting, because that is the only question that matters.
- A marker runs across the grid as it plays, so you can see the step you are
  hearing.
- Clicking an instrument's name silences it while you listen. That is an ear
  thing only — it never changes the rendered video.

### What the app does to the sound

The six sounds are generated, so a tune needs no files at all. Drop your own
`kick.wav`, `snare.wav`, `hat.wav`, `openhat.wav`, `bass.wav` or `chord.wav`
into `music/samples/` and those are used instead — see the README in there.

Whichever bed is playing — a tune, the kit, the tone bed or a file of yours —
it is levelled to the same place, ducked about 12 dB under speech, and looped
or written to fit the video exactly. A file of yours also gets a 2-second
cross-fade at its loop point if it is shorter than the video. Nothing is
uploaded and nothing is charged; see `music/README.md` for the one licence
question the app cannot answer for you.

---

## A complete example

```
TITLE: Why Do We Get Hiccups?
COVER: WHY DO WE | GET | HICCUPS?!

[scene living]
NARRATOR: Everyone gets them. Almost nobody knows why.
SAM (shock): They just... start.

[title] WHY DO WE | GET HICCUPS?

[diagram brain]
NARRATOR: A hiccup starts with the diaphragm, the sheet of muscle under your lungs.

[list] COMMON TRIGGERS | Eating too fast | Fizzy drinks | Sudden temperature changes | Stress

[scene living]
SAM (happy): So holding my breath actually works?
NARRATOR: Sometimes. It raises carbon dioxide, which can settle the reflex.

[end] NOW YOU KNOW. | Subscribe for more.
[note] Educational entertainment, not medical advice.
```

---

## Brief and Check

Two tabs that do the part of the job that happens before and after the writing.
Neither of them calls anything, costs anything, or needs to be online.

**Brief** is nineteen decisions — topic, length, platform, tone, pacing, how
technical, how dramatic, what the ending does. It turns them into one block of
text you paste into whichever AI you already have open, with the *live*
vocabulary attached, because the parser refuses anything it does not recognise
and that list is generated from the parser itself. The AI writes; the app
checks. That split is deliberate: writing is what a model is good at, and
validating is what it is bad at.

The same answers become **targets**. Say three minutes and Check tells you when
you are at four. Say fast pacing and it holds you to a tighter band between
visual changes. Say strict on facts and it starts looking for *always*,
*never*, *proves* — the words people reach for when they are overstating.

**Check** is everything about a script you can know without rendering it, and
it exists because of the twenty-five minutes. Cloning a voice runs about seven
times slower than real time, so finding a ten-second dead patch in your first
minute *after* the render is finding it too late. It reports:

- how long the video will be, predicted from character count and calibrated
  against your own past renders — measured at 2% on a real 4:13 video
- every stretch where the picture will sit still too long, with timestamps
- lines the voice will struggle with, too long or too short
- what the voice will say that is not what you wrote
- the same room at the same distance three beats running
- big effects arriving too close together to still mean anything
- narration repeating a card word for word
- missing voices, missing cast, a TITLE and COVER that disagree

Nothing in it scores the writing. "Is the ending stronger than the middle" is
not a number, and dressing it up as one would only invite you to trust it.

---

## When something is wrong

The parser stops on the first thing it doesn't understand and tells you the line
number and what it expected. Nothing is silently ignored:

```
Problem in script.txt:
  line 14: unknown scene 'ktichen'. Did you mean 'kitchen'?
  Locations: living, kitchen, bathroom, bed, desk, hallway, attic, basement,
  garage, supermarket, shop, restaurant, classroom, office, hospital, ...
  Variants:  day, night, emergency, candle, smoke, flood, frozen, ruin, messy
```

---

## Art styles

Put one line at the top of the script and the whole video changes:

```
STYLE: pastel
```

`sketch` *(default)* - stick-figure bodies, oversized hand-drawn white faces,
flat saturated colour, heavy black linework. Renders a **native 9:16** pass, so
the vertical cut fills the phone screen instead of sitting letterboxed.

`pastel` - flat modern cartoon. Thick even outlines, soft muted colour, bodies
filled in rather than drawn as sticks, clothes and skin tones, simple dot-eyed
faces, loose marks in the background. Same scenes, same poses, same moods, same
native 9:16 - it is the same engine answering different questions about line,
colour and faces.

Every character gets their own skin, hair, shirt and trousers, picked from the
name so they look the same in every shot and in every render.

`inkline` - ink on paper, drawn as vectors. A confident hand-drawn line that
boils at 6 fps, one accent colour per character, one spot colour per room, and
a face rig: the mouth follows the voice, the eyes blink, the brows carry the
mood. Poses tween into each other instead of cutting. Native 9:16.

A `--style` on the command line overrides whatever the script says.

---

## Which cuts

```
FORMAT: both      wide and phone (default)
FORMAT: 16x9      wide only  - YouTube, desktop
FORMAT: 9x16      phone only - Shorts, Reels, TikTok
```

Also accepted: `wide`, `landscape`, `youtube`, and `phone`, `vertical`,
`tiktok`, `shorts`, `reels`.

The phone cut is not a crop of the wide one. It is a second full render,
composed for the taller frame — and at 1080x1920 it is more pixels than
1280x720, so it costs *more* than the wide cut, not less. Measured on a
13-shot script: 30s for the wide pass, 63s for the phone pass. Rendering a cut
you are not going to post is the most expensive way to waste time here.

Narration is generated once and shared, so it costs the same either way.

`run.bat --format 9x16 script.txt out\v` overrides whatever the script says.

---

## Where the output goes

`out\video\` gets four files:

- `video_16x9.mp4` — YouTube
- `video_9x16.mp4` — Shorts / Reels / TikTok
- `cover_16x9.png`, `cover_9x16.png` — thumbnails
- `_generated_beats.py` — the Python the parser produced from your text. You
  never need to look at it, but if you want to hand-tune a single shot, it's
  there and you can render it directly with
  `python make_video.py --script out\video\_generated_beats.py --out out\video2`.


## Visual storytelling: Explain panel

The **Explain** tab inserts editable examples for comparisons, cause and effect,
processes, routes, alternating sides, eye demonstrations, cutaways and attached
objects. Change the heading and labels, insert an example, then adapt its narration.
These are authored visual instructions, not automatic understanding of arbitrary
narration. Everything draws locally using Pillow and the existing character/icon
library; no paid API or generated image asset is required.

### Direct acting without changing the voice

`[act] juliane falling shock` sets Juliane's pose and mood for subsequent shots.
The character must be on stage. This adds no spoken line or extra pause.
Narrator parentheticals now direct the one visible character when there is no
explicit narrator body. They do not make that character lip-sync to the narrator.
With multiple or no visible actors, the editor warns instead of silently choosing
someone. Use named `[act]` instructions for groups. `NARRATOR BODY` still explicitly
controls who mouths the narration.

### Persistent visual scenes

Start with `[visual compare] HEADING`. Supported layouts: `compare`, `process`,
`cause`, `timeline`, `route`, `cycle`, `cutaway`, `board`. They adapt automatic
placement to landscape and portrait. Use `[visual title] NEW HEADING` to change
only the heading, preserving objects. `[visual off]` returns to the ordinary
scene; changing `[scene]` alone does not turn off a visual board.

```
[visual compare] SAME START, DIFFERENT RESULT
[item] slow | Lasts longer | bar | 100 | teal
[item] fast | Runs out sooner | bar | 100 | orange
NARRATOR: Both start with the same amount.
[animate] slow | value | 70 | 0 | 100
[animate] fast | value | 20 | 0 | 100
NARRATOR: One lasts longer. The other runs out faster.
NARRATOR: The final values stay on screen.
[visual off]
```

`[item] id | label | symbol | optional value | optional colour` creates an object.
Ids are unique lowercase names. Up to eight objects fit on one board; use fewer
for phone readability. Existing icon names are supported, plus `box`, `circle`,
`bar`, `water`, `plane`, `aircraft`, `seat`, `belt`, `tree`, `boat`, `phone`, `eye`,
`brain`, `cell`, `food`, `clock`, `photo`, `text` and `actor:castname`.
Actor items use a character declared with CAST. Illustrations are schematic, not
anatomically accurate simulations. Adapt them to the claim being explained.

- `[place] id | x | y | size`: percentages of frame width/height, with size a
  percentage of the shorter dimension. This overrides automatic placement.
- `[animate] id | property | target | start | end`: move from the current value
  to the target during the next beat. Start/end are percentages of that beat;
  omit both for its whole duration. Supported properties: `x`, `y`, `size`,
  `value`, `opacity`, `reveal`, `rotation`. Value is 0–100, opacity/reveal 0–1,
  rotation degrees, size 2–40. Set an initial position before animating x/y.
- A start such as `@broke` cues an animation to that word in the next spoken line.
  Timing uses the engine's existing speech-envelope/word-weight estimate, not
  forced word alignment. Missing words are rejected. Preview before voice audio
  exists uses estimated timing. End remains a percentage of the beat.
- `[state] id | new label | optional symbol` changes the object for the next beat.
- `[connect] first | second | optional label` draws a relationship. Process,
  route, cause, timeline and cycle also supply default arrows when none are given.
- `[attach] child | parent | x-offset | y-offset` makes an object follow another's
  translation and visibility. Offsets are frame percentages; rotation and size
  remain independent. Attachment loops are rejected.
- `[perform] actor_item | pose | mood` directs an actor inside a visual board.

State persists until `[visual off]` or a new visual scene. Animation endpoints
become the next beat's starting values. Each saved beat contains its own snapshot,
so preview scrubbing does not depend on which shot was rendered previously.
Visual scenes replace the ordinary room/cast composition; captions and effects
still render on top. Avoid adding ordinary title/chart directives inside a board.

Bar value controls fill; water value controls level; eye value controls opening;
clock value controls hand position; aircraft value controls cabin separation
(100 intact, 0 separated). For other symbols use movement/size/reveal rather than
assuming value has a physical meaning. Flat diagrams intentionally remain crisp
in every art style; actor items use the existing character painter.

The editor flags runs of five standing-only spoken shots as a review hint. This
is not an automatic judgement that a story is good or bad. Review the video muted:
the important action, comparison or change should still be understandable.

Examples: `scripts/explain_*.txt`. `explain_amazon.txt` illustrates cabin separation,
a seat/passenger attachment, and a downstream route. Existing exported MP4s do
not change; re-render a script to use the upgraded engine.

Validation: `python tools/verify.py` and `python tools/verify_visual_story.py`.


## Continuous visual actions

In an existing `[visual board]`, define and `[place]` both items, then add:

```text
[action] pick | person | parcel
NARRATOR: First, pick it up.
[action] give | person | friend
NARRATOR: Then pass it over.
```

Actions run during the following narration beat and persist into the next beat.
Optional fourth field `@word` starts at a word in that narration (estimated timing).
Supported recipes: `pick`, `give`, `put`, `sit`, `walk`, `pour`, `spill`, `open`, `close`, `break`, `flow`.
Give/put use the prop previously picked up. Sit targets a `seat`; open/close target a `door`.
Pour transfers a free cup/jug into another free cup/jug; spill transfers into a `puddle`.
Fluid uses the item's 0–100 value. Break targets a box, gear or machine.
Flow sends a signal to a target; a machine's lamps turn green.
New symbols: cup, jug, puddle, door, gear, machine.
Use one action per involved object per beat; conflicting animations are rejected.

Open Explain for five runnable examples, also saved as `scripts/actions_*.txt`.
These are deterministic schematic interactions, not a physics simulation or automatic interpretation of narration.
Contact actions use a simplified articulated body with existing character heads and colours.
Existing ordinary character poses remain available outside these actions.
