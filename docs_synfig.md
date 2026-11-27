# Animated scenes with Synfig

An ordinary beat is drawn frame by frame by `style_sketch/horizontal.py`. A
beat with a `[synfig]` line on it is **animated** instead: the same character,
the same geometry, the same face, handed to Synfig as a document with a
timeline on it, and the frames come back into the same pipeline that has
always encoded them.

Nothing is drawn twice. There is no second character, no second art style and
no second caption system. The `.sif` is generated from `character()`, which
means every art style, every `CAST` dial and every new pose works in Synfig
the moment it works in the app.

## Writing one

```
[scene steppe]
[stage] sam
[synfig] walk 0 until 2.4 | stop 2.6 | look 3.1 to down | crouch 4.2 | reach footprint 5.4 | react 7.2 hold 1.6 face shock | turn 7.8
NARRATOR: You spot a footprint in the mud. It's bigger than your hand.
```

Actions are separated by `|` and read left to right. Each takes a time in
seconds, or `on WORD` to hang it on a word of the narration - which is
measured off the voice that was actually recorded, not guessed from the
length of the sentence.

| word | what it does |
|---|---|
| `idle` | stands, breathing |
| `look` | the gaze moves, the body does not. `to down` / `to left` |
| `walk` | a walk cycle. `until 2.4` says when it stops |
| `stop` | the travel ends on a settle |
| `turn` | turns toward something |
| `point` | points at a named prop |
| `crouch` | hip drops, knees solve, feet stay put. `depth 300`, `lean 18` |
| `stand_up` | the reverse, same planted feet |
| `reach` | a hand travels to a named prop and arrives on it |
| `pickup` | reach, and the object follows the hand |
| `react` | a readable surprise. `hold 1.6`, `face shock` |

Any bare word that is not a keyword is a **prop** - `reach footprint` puts a
footprint on the scene and reaches for it.

## Adding an action

Two places, and both of them refuse rather than guess:

1. `vm/synfig/deform.py` - the movement itself, as a function from one pose's
   geometry to another's. Everything there works on `[hip, knee, ankle]`
   chains and solves joints with the same `_ik2` the renderer uses, so a new
   action is arithmetic on points rather than a drawing.
2. `vm/synfig/build.py` - one `elif` in `keys_for`, turning the script's word
   into key poses at times.

Then add the word to `_SYNFIG_ACTIONS` in `screenplay.py` and to `ACTIONS` in
`vm/synfig/plan.py`. Until it is in both, the parser refuses it by name and
says what it does support. **Do not** map a new word onto an existing action
that is merely similar: a character who shrugs because the engine had no word
for what the script asked is worse than an error message, because nobody
finds out.

## Adding a scene

Nothing special - it is an ordinary beat with a `[synfig]` line. Timing comes
from the narration, so the scene is as long as the line takes to say.

## What it needs

Synfig. The app looks in this order and stops at the first hit:

1. `SYNFIG_EXE`, if you set it
2. `tools/synfig/bin/synfig.exe` - the bundled copy
3. `C:\Program Files\Synfig\bin\synfig.exe`
4. `C:\Program Files (x86)\Synfig\bin\synfig.exe`
5. `synfig` on PATH

If it finds none of them, and the script has animated scenes in it, **the
render stops before it starts** and says exactly where it looked. It does not
export a video with a hole in it.

## Caching

A render is keyed on the document, the output size, the frame rate, the frame
count and Synfig's own version. Change a colour, a pose, a time or the
resolution and it re-renders; change nothing and it does not. Measured on the
footprint scene: 14.1s cold, 0.01s cached.

Cached frames live in `.cache/synfig/`. Deleting that folder costs nothing but
time.

## What is supported, honestly

**Works, demonstrated:**

- One character, front view, in all eight art styles
- Walk with no foot sliding, crouch and stand with planted feet, reach that
  arrives on its target, five faces cut on the frame
- Layered scenery - ridge, ground, bushes, foreground grass - at separate
  depths
- Locked wide camera
- Our captions, our soundtrack, our encoder, our covers

**Not built yet:**

- Only a **front** view. `turn` changes the face, not the body - there is no
  drawn profile of Sam, so a real turn is not available and asking for one
  gets you a face change and nothing else.
- **One character** per animated scene. Two would need their positions
  negotiating and that is not written.
- `pickup` reaches but the object does not yet follow the hand.
- No camera moves inside an animated scene - it is locked wide.
- `blob` and `chibi` need their own `figure` size; the default is calibrated
  for the stick-bodied styles.
- Frames go through disk, which ordinary beats do not. That is what a
  separate renderer costs.
