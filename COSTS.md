# The rule: a render costs nothing

**Nothing in this app may cost money per video.** No paid APIs, no per-minute
services, no credits, no keys. Everything runs on the machine it is installed
on. If a feature can only work by calling somebody's server, the feature does
not get built — a free version that is slightly worse always wins.

Anything new gets checked against this list before it goes in:

1. Does it call a network service at render time? → no.
2. Does it need an API key or an account? → no.
3. Does it have a free tier that could be removed later? → treat that as paid.
4. Can it be run commercially? → check the licence, not just the price.

Point 4 is the one that bites. Free to download is not the same as free to use.

---

## What is in the app today

| Piece | What it is | Cost | Licence |
|---|---|---|---|
| Rendering | Pillow + numpy, drawn locally | free | permissive (HPND / BSD) |
| Encoding | ffmpeg, downloaded once by `run.bat` | free | GPL build — fine to *use*; matters only if you redistribute ffmpeg itself |
| Narration | your own recorded voices, cloned locally by Chatterbox | free | MIT — commercial use allowed |
| Fonts | DejaVu, in `assets/fonts` | free | DejaVu licence — commercial use allowed |
| Music + sfx | sequenced and synthesised in `groove.py` / `audio.py` — including tunes you write yourself | free | ours, and the arrangement is yours |
| Your own music | files you put in `music/`, read off your disk while it renders | free | **the one thing you have to check yourself** — see below |

No account, no key, no quota anywhere in the pipeline. The only network traffic
is one-time setup downloads.

### The one licence the app cannot check for you

Everything above is settled. Music you supply is not: the app plays whatever
file you point it at, and whether you are allowed to monetise a video with that
music is between you and whoever wrote it. Two rules cover most of it — a
`CC BY-NC` licence does **not** allow ads on the video, and even correctly
licensed music can trip a YouTube Content ID claim, so keep the licence page
saved. `music/README.md` lists the usual free, commercially usable sources.

### Chatterbox watermarks its output

Every clip Chatterbox generates carries Resemble AI's inaudible "Perth"
watermark, and it cannot be turned off. It does not affect how anything sounds
and it does not restrict use. It is arguably useful: the EU AI Act's
machine-readable-marking duty for synthetic media applies from 2 August 2026,
and a watermark is one way of satisfying it.

---

## Why there are no built-in voices any more

There used to be two downloaded Piper voices. One of them, `ryan`, is trained on
the RyanSpeech dataset, whose model card says `License: CC BY-NC-SA 4.0` — **NC
means non-commercial**, and it was the default narrator in every script. Free to
run, not free to sell. The other, `libritts`, was CC BY 4.0 and would have been
fine with attribution.

Both are gone. Every part is now spoken in a voice recorded in the editor, which
settles the question rather than managing it:

- nothing is licensed from anyone — the recordings are yours
- no attribution line is owed to anybody
- no audio ever leaves the machine, which is also the honest answer to "where
  does my wife's voice go?"
- the videos sound like actual people instead of like every other tool

The cost is speed: cloning runs about 7× slower than realtime on a CPU. That is
paid once per line — clips are cached against the exact words that produced
them, so a re-render only re-speaks what changed.
