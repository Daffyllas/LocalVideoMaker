# Music

There are two ways to get music under a video, and neither costs anything.

**Write it yourself.** A `TUNE` block in your script, or the clickable grid in
the editor's **Music** tab, sequences drums and bass into a bed that fits the
video exactly. Nothing is licensed, so nothing can ever be claimed. See
`SCRIPT_FORMAT.md`, and `samples/README.md` for swapping in your own sounds.

**Or use a file.** Drop audio in this folder and the app will play it.

    music/
      calm loop.mp3
      punchy.wav

Then in a script:

    MUSIC: calm loop          <- the whole video

    [music punchy]            <- from this shot on
    [music synth]             <- back to the built-in tone bed
    [music off]               <- silence

Names are matched loosely: `calm loop`, `Calm Loop`, `calmloop` and
`CALM-LOOP` all find `calm loop.mp3`. Write a name that is not here and the
render stops and tells you what is, rather than quietly using the wrong thing.

`.mp3`, `.wav`, `.m4a`, `.ogg`, `.opus`, `.flac`, `.aac` and `.aiff` all work.

## What the app does to your file

* **Levels it.** Whatever it arrives at, it is matched to the same level the
  built-in bed sat at, so a quiet track and a loud one both end up in the same
  place under the voice. You do not have to prepare anything.
* **Ducks it under speech.** The music drops about 12 dB whenever somebody is
  talking and comes straight back in the gaps.
* **Loops it.** A 30-second track under a 10-minute video is fine - the end
  laps over the start with a 2-second cross-fade, so there is no click and no
  obvious seam.
* **Cross-fades track changes** over about 1.6 seconds.

Your files never leave this machine, and nothing is charged for using them.

## Where to get music you are allowed to use

You need a licence that covers monetised YouTube. These are the usual free
routes:

* **YouTube Audio Library** (studio.youtube.com -> Audio Library) - free for
  YouTube, some tracks want a credit in the description.
* **Free Music Archive** and **ccMixter** - Creative Commons. Read the licence:
  `CC BY` needs a credit, **`CC BY-NC` does not allow monetised video**.
* **Pixabay Music**, **Incompetech** (Kevin MacLeod, `CC BY`).

Two things to watch:

* **NC means no.** A `-NC` licence rules out ads on the video. It is the single
  most common way people get this wrong.
* **Content ID.** Even correctly licensed music can trip an automatic claim.
  Keep the licence page saved so you can dispute it.

If you want a record of where each track came from, keep a `CREDITS.md` next
to the files - future you will not remember.
