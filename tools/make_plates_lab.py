"""Paint a set of Video Maker plates with AI Cartoon Lab's engine.

    python make_plates_lab.py  <plates.txt>  [--redo] [--steps 8] [--size 1024x576] [--story]

--look=3d paints the story pictures as stylised 3D game renders instead
of 2D cartoons, and --into=<folder> puts a set in plates\<folder>\ so the
same script can have two looks (PLATES: <folder> in the script picks it).
--story paints STORY PICTURES instead of backgrounds: a video told in
stills (no drawn cast), so people are allowed and the picture is the shot;
they are painted at 1280x720 (the frame's own size). Every picture is then
upscaled 2x with Real-ESRGAN (tools\realesrgan\) so a camera push stays
sharp; --no-upscale skips that.

Reads `name | description` lines, and writes `<name>.png` beside the list.
Pictures only, unless you pass --clips: then a third part,
`name | description | what moves`, ALSO animates the picture
with the Lab's AI video (Wan 2.2 Turbo, the "AI: small motion" of the
Storyboard) into `<name>.mp4`, about two seconds at 832x480, two to three
minutes each on the RX 6600 XT. Video Maker plays that clip forward and
back under the cast for the whole line ([plate name] finds the .mp4 itself).
(video_maker\\plates\\), using the same engine and models the Lab uses for a
"Draw picture": Z-Image Turbo on your graphics card, ~40 seconds a picture.
Plates that already exist are skipped, so the list can be re-run after
adding a line. The pictures are BACKGROUNDS - the prompt says no people -
because the Inkline cast is drawn on top of them by Video Maker.

Copied into ai_cartoon_lab\\tools\\ by MAKE_PLATES.bat; it needs the Lab's
folders (engine\\, models\\) next to it.
"""
import json
import os
import random
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB = HERE.parent if (HERE.parent / "engine").exists() else None
if LAB is None:
    for cand in (Path.cwd(), Path.cwd().parent, HERE.parent.parent / "ai_cartoon_lab"):
        if (cand / "engine" / "sd-cli.exe").exists():
            LAB = cand
            break
if LAB is None:
    print("Put this script in ai_cartoon_lab\\tools\\ (next to engine\\ and models\\), or run it from that folder.")
    sys.exit(1)

STYLE_PREFIX = ("2D cartoon background painting for an animated explainer video, wide establishing shot, "
                "empty scene with no people, no characters, no animals, no text, no watermark. Scene: ")
STYLE_SUFFIX = (". Clean bold dark outlines, flat cel shading with soft shadows, softly painted sky, "
                "muted natural colors, cinematic 16:9 composition, the lower third of the picture is open flat ground")
WAN_NEGATIVE = ("色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，"
                "JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，"
                "手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走, people, person, text, watermark")
NEGATIVE = "people, person, man, woman, child, face, character, figure, silhouette, text, letters, watermark, logo, blurry"

# --story: STORY PICTURES, not backgrounds. The picture IS the shot (a video
# told in stills, no drawn cast on top), so people are allowed, faces are
# small or turned away, and there is no "open ground" rule. A line can also
# force this on its own by starting its description with "story:".
STORY_PREFIX = ("funny 2D cartoon illustration for an animated explainer video, cinematic still frame, cel-shaded, "
                "comedic exaggerated cartoon characters with hilarious over-the-top facial expressions, huge expressive eyes, "
                "big mouths, rubbery faces, no text, no watermark, absolutely no speech bubbles or thought bubbles. Scene: ")
STORY_SUFFIX = (". Clean bold dark outlines, flat cel shading with soft shadows, dramatic lighting, rich cartoon colors "
                "with one warm accent, cinematic 16:9 composition, the character's funny face clearly visible and large, "
                "simple readable shapes, in the style of a modern comedy explainer cartoon")
STORY_NEGATIVE = "speech bubble, speech balloon, thought bubble, empty bubble, white oval, dialogue balloon, text, letters, words, caption, watermark, logo, blurry, deformed hands, extra fingers, distorted face, frame border"


# --look=3d: the same story pictures as stylised 3D game renders (smooth
# plastic shading, blocky characters with big round eyes, soft depth of
# field), instead of 2D cel-shaded cartoons.
LOOKS = {
    "3d": (
        "stylized 3D cartoon render like a cutscene from a modern low-poly indie video game, smooth plastic-like "
        "shading, soft studio lighting, simple blocky characters with big round eyes and hilarious over-the-top "
        "facial expressions, chunky proportions, everything in sharp focus from front to back, bright clean colors, "
        "no text, no watermark, absolutely no speech bubbles. Scene: ",
        ". Cinematic 16:9 composition, the character's funny face large and clearly visible, simple geometric shapes, "
        "smooth surfaces, subtle ambient occlusion, rendered in a game engine, screenshot quality",
        "2D, flat, drawing, sketch, ink outlines, comic book, painting, watercolor, speech bubble, thought bubble, "
        "text, letters, words, watermark, logo, blurry, deformed hands, extra fingers, distorted face, photorealistic, "
        "real photo, depth of field, blurred background, bokeh, out of focus, frame border",
    ),
}


# Horror looks (HORROR_STYLES.bat): five ways to paint the same scary scene.
# Each is (prefix, suffix, negative), used with --look:<name>.
HORROR = {
    "ink": (
        "black and white horror manga panel, stark hand-drawn ink illustration, dense cross-hatching and fine pen "
        "lines, deep solid black shadows, unsettling atmosphere, pure monochrome except for one small accent of "
        "deep red, no text, no speech bubbles. Scene: ",
        ". Cinematic 16:9 composition, high contrast, eerie stillness, meticulous detailed linework, printed on "
        "rough paper",
        "color, colorful, cute, cheerful, 3d render, photo, text, letters, speech bubble, watermark, logo, blurry, "
        "deformed hands, extra fingers, gore",
    ),
    "gothic": (
        "dark gothic storybook illustration, pen and ink with muted watercolor washes, old engraving texture, "
        "desaturated sepia, slate grey and faded blue, candlelight and fog, eerie fairy-tale mood, elongated "
        "spindly shapes, no text. Scene: ",
        ". Cinematic 16:9 composition, visible paper grain, deep vignette, quietly unsettling, hand-made look",
        "bright colors, saturated, cute, 3d render, photo, text, letters, speech bubble, watermark, logo, blurry, "
        "deformed hands, extra fingers, gore",
    ),
    "vhs": (
        "still frame from a 1990s hand-drawn horror cartoon played from an old VHS tape, cel animation with thick "
        "uneven outlines, slightly washed-out colors, sickly green and purple night palette, analog noise, faint "
        "scanlines and soft color bleed, no text, no timestamp, no logo. Scene: ",
        ". 16:9 frame, eerie and nostalgic, low fidelity, a creepy lingering shot",
        "3d render, photo, modern digital art, crisp, text, letters, timestamp, subtitles, speech bubble, "
        "watermark, logo, deformed hands, extra fingers, gore",
    ),
    "ps1": (
        "low-poly 3D horror video game screenshot from a 1990s PlayStation era survival horror game, jagged low "
        "polygon models, blurry low-resolution pixelated textures, heavy distance fog fading to black, dithered "
        "colors, dim flashlight lighting, no HUD, no text. Scene: ",
        ". Cinematic 16:9 framing, lonely oppressive atmosphere, retro game graphics",
        "high poly, smooth, modern graphics, photorealistic, 2D, drawing, painting, HUD, health bar, text, "
        "letters, watermark, logo, gore",
    ),
    "painted": (
        "dark cinematic digital painting, still from a moody animated horror film, semi-realistic stylized "
        "characters, painterly brush strokes, volumetric light shafts, cold blue moonlight against one warm orange "
        "light source, deep shadows, no text. Scene: ",
        ". Cinematic 16:9 widescreen composition, rich atmosphere, subtle film grain, dread-filled, concept art "
        "quality",
        "cute, cheerful, bright, flat, cartoon, anime, text, letters, speech bubble, watermark, logo, blurry, "
        "deformed hands, extra fingers, gore",
    ),
}
LOOKS.update(HORROR)


# Ten art styles to choose from (ART_STYLES_10.bat paints the same scenes in each).
# Used with --look:<name>. No mention of words, letters or bubbles in these on
# purpose: naming a thing, even to forbid it, makes this model draw it.
STYLES10 = {
    "flat": (
        "flat vector illustration for a science explainer video, simple geometric shapes, bold flat colours, "
        "no outlines, soft gradients and long soft shadows, clean and modern, rounded friendly characters. Scene: ",
        ". Wide 16:9 composition, crisp edges, limited harmonious palette, lots of depth from overlapping shapes",
        "photo, 3d render, sketch, messy, watermark",
    ),
    "paper": (
        "layered paper cut-out collage, every shape cut from coloured craft paper and card, visible paper grain "
        "and torn edges, soft drop shadows between the layers like a shadow box diorama. Scene: ",
        ". Wide 16:9 composition, handmade and tactile, warm light from above, gentle depth of field",
        "photo of people, glossy, 3d render, lineart, watermark",
    ),
    "clay": (
        "stop-motion claymation still, characters and props sculpted from plasticine with visible fingerprints "
        "and tool marks, a handmade miniature set, soft studio lighting. Scene: ",
        ". Wide 16:9 composition, charming handmade look, shallow depth of field like a real miniature",
        "2d, drawing, flat, painting, watermark",
    ),
    "watercolor": (
        "loose ink and watercolour sketchbook illustration, quick expressive pen lines, transparent watercolour "
        "washes bleeding softly, white paper showing through, warm and human. Scene: ",
        ". Wide 16:9 composition, airy, light touch, artist's travel journal feel",
        "3d render, photo, digital, glossy, watermark",
    ),
    "comic": (
        "bold colour graphic novel panel, heavy confident black inks, strong dramatic lighting with deep "
        "shadows, halftone dot shading, rich saturated colours, cinematic camera angle. Scene: ",
        ". Wide 16:9 panel, dynamic composition, grown-up serious tone",
        "cute, chibi, 3d render, photo, watermark",
    ),
    "gouache": (
        "painterly gouache illustration from a beautiful illustrated history book, visible textured brush "
        "strokes, warm glowing light, rich earthy colours, gently stylised realistic people with calm "
        "natural expressions. Scene: ",
        ". Wide 16:9 composition, atmospheric, museum-quality book illustration",
        "cartoon, chibi, 3d render, photo, watermark",
    ),
    "film3d": (
        "still from a modern 3D animated feature film, soft cinematic lighting, subsurface skin, expressive "
        "appealing characters with natural emotions, richly detailed environment, gentle depth of field. Scene: ",
        ". Wide 16:9 cinematic frame, warm colour grade, family film quality",
        "2d, flat, drawing, sketch, photo of real people, watermark",
    ),
    "retro50s": (
        "1950s mid-century modern cartoon, flat stylised shapes, angular characters, limited palette of mustard, "
        "teal, coral and black, textured print grain, off-register colour, graphic backgrounds. Scene: ",
        ". Wide 16:9 composition, vintage educational film look, playful and graphic",
        "3d render, photo, modern digital gradients, watermark",
    ),
    "woodcut": (
        "old hand-coloured woodcut engraving from a centuries-old book, fine black carved lines and "
        "cross-hatching on aged parchment, soft hand-tinted colours in ochre, red and blue. Scene: ",
        ". Wide 16:9 composition, antique, scholarly, like a plate from an old medical history",
        "3d render, photo, cartoon, glossy, modern, watermark",
    ),
    "chalk": (
        "hand-drawn chalk illustration on a dark green school blackboard, coloured chalk lines and smudged "
        "chalk shading, simple friendly drawings, dusty texture. Scene: ",
        ". Wide 16:9 composition, classroom explainer feel, clear and simple",
        "photo, 3d render, paper, watermark",
    ),
}
LOOKS.update(STYLES10)


# --look:simplebg - plain backgrounds for a video whose people are DRAWN on top
# by Video Maker: flat calm colour, thin ink lines, almost no detail, nobody in it.
LOOKS["simplebg"] = (
    "simple flat 2D cartoon background for an animated explainer video, an empty place with nobody in it, "
    "minimal detail, large calm areas of flat muted colour, thin clean dark ink outlines, soft paper texture, "
    "gentle warm palette. Scene: ",
    ". Wide 16:9 composition, uncluttered and low contrast so characters drawn on top stand out, "
    "the bottom third of the picture is plain flat ground",
    "people, person, man, woman, child, character, figure, face, animal, busy, cluttered, detailed, 3d render, photo, watermark",
)


def upscale(png, target_w=2560):
    """2x with Real-ESRGAN (anime video model, made for cartoon lines), if
    tools\realesrgan\realesrgan-ncnn-vulkan.exe is there. Replaces the
    file: 1280x720 becomes 2560x1440. Video Maker keeps a plate at up to
    twice its frame, so a camera push into it stays sharp. A few seconds."""
    exe = HERE / "realesrgan" / "realesrgan-ncnn-vulkan.exe"
    if not exe.exists():
        return False
    tmp = png.with_name(png.stem + "_2x.png")
    try:
        from PIL import Image
        w0 = Image.open(png).width
    except Exception:
        w0 = 1280
    scale = "2" if w0 * 2 >= target_w else "4"       # a 1024-wide picture goes x4, then Video Maker keeps 2x the frame
    try:
        rc = subprocess.call([str(exe), "-i", str(png), "-o", str(tmp), "-n", "realesr-animevideov3", "-s", scale,
                              "-m", str(HERE / "realesrgan" / "models")],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if rc == 0 and tmp.exists() and tmp.stat().st_size > 0:
            tmp.replace(png)
            return True
    except OSError:
        pass
    try:
        tmp.unlink()
    except OSError:
        pass
    return False


def cfg():
    try:
        return json.load(open(LAB / "config.json", encoding="utf-8"))
    except Exception:
        return {}


def engine_args(c):
    a = []
    if c.get("device"):
        a += ["--backend", c["device"]]
    if c.get("offload_to_cpu", True):
        a.append("--offload-to-cpu")
    if c.get("flash_attention", True):
        a.append("--diffusion-fa")
    return a


def run(cmd):
    print("  " + " ".join('"%s"' % x if " " in x else x for x in cmd[:1]) + " ... (%d args)" % len(cmd))
    t0 = time.time()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    tail = []
    # watchdog: if the engine prints nothing for STALL seconds it is stuck (usually the
    # graphics card swapping to shared memory while finishing the picture) - stop it so
    # the slower, safer settings below get their turn instead of waiting forever.
    import threading, queue
    q = queue.Queue()
    threading.Thread(target=lambda: ([q.put(l) for l in p.stdout], q.put(None)), daemon=True).start()
    STALL = 300
    while True:
        try:
            line = q.get(timeout=STALL)
        except queue.Empty:
            print("\n  the engine has been silent for %d s - it is stuck, stopping it" % STALL)
            p.kill()
            tail.append("stuck: no output for %d s (not enough graphics memory to finish the picture)" % STALL)
            break
        if line is None:
            break
        line = line.rstrip()
        tail = (tail + [line])[-12:]
        if "/" in line and ("it/s" in line or "s/it" in line):
            print("\r  " + line[-70:], end="", flush=True)
    p.wait()
    if p.returncode == 0 and tail and tail[-1].startswith("stuck:"):
        return 1
    print("\r  done in %.0f s (rc %d)" % (time.time() - t0, p.returncode))
    if p.returncode != 0:
        print("  the engine said:")
        for line in tail:
            if line.strip():
                print("    " + line[-160:])
    return p.returncode


def animate(name, still, motion, out_dir, c, frames=49):
    """The still -> a short AI clip of it moving (image-to-video), like the Lab's do_video."""
    exe = LAB / "engine" / "sd-cli.exe"
    models = LAB / "models"
    need = ("Wan2_2-TI2V-5B-Turbo-Q4_K_M.gguf", "wan2.2_vae.safetensors", "umt5-xxl-encoder-Q4_K_M.gguf")
    if not all((models / m).exists() for m in need):
        print("  (no AI video models - open the Lab's Setup tab and install AI video; the still is used)")
        return False
    w, h = 832, 480
    fit = out_dir / "_frames" / (name + "_fit.png")
    fit.parent.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(still), "-vf",
                    "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d" % (w, h, w, h), str(fit)], capture_output=True)
    if not fit.exists():
        print("  (ffmpeg not found - cannot fit the picture for the video engine; the still is used)")
        return False
    avi = out_dir / "_frames" / (name + ".avi")
    seed = random.Random(name + "clip").randint(0, 2**31 - 1)
    prompt = "2D cartoon animation, " + motion + ", the camera holds still, no people, no text"
    cmd = [str(exe), "-M", "vid_gen", "--diffusion-model", str(models / need[0]),
           "--tae", str(models / "taew2_2.safetensors") if (models / "taew2_2.safetensors").exists() else "",
           "--t5xxl", str(models / need[2]),
           "-p", prompt, "-n", WAN_NEGATIVE, "--cfg-scale", "1.0", "--sampling-method", "euler",
           "--steps", "6", "-W", str(w), "-H", str(h), "--video-frames", str(frames), "--fps", "24",
           "--flow-shift", "5.0", "-s", str(seed), "-o", str(avi), "-i", str(fit)]
    if not cmd[cmd.index("--tae") + 1]:
        i = cmd.index("--tae")
        cmd[i:i + 2] = ["--vae", str(models / need[1])]
    c2 = dict(c); c2["offload_to_cpu"] = True; c2["flash_attention"] = False
    cmd += engine_args(c2) + ["--vae-tiling", "--temporal-tiling", "--max-vram", "-1"]
    print("  animating (about two to three minutes)")
    rc = run(cmd)
    if rc != 0 or not avi.exists():
        print("  the video engine failed - the still is used for this plate")
        return False
    mp4 = out_dir / (name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(avi), "-r", "24", "-c:v", "libx264",
                    "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(mp4)], capture_output=True)
    try:
        avi.unlink()
    except OSError:
        pass
    return mp4.exists()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = [a for a in sys.argv[1:] if a.startswith("--")]
    if not args:
        print(__doc__)
        sys.exit(1)
    lst = Path(args[0]).resolve()
    out_dir = lst.parent
    redo = "--redo" in flags
    story = "--story" in flags        # story pictures: people allowed, the picture is the shot
    look = None
    into = None
    for f in flags:
        # --look=3d or --look:3d (a .bat splits on "=", so ":" is the safe spelling there)
        if f.startswith("--look"):
            look = re.split(r"[=:]", f, 1)[1].strip().lower() if re.search(r"[=:]", f) else None
            story = True
        if f.startswith("--into"):
            into = re.split(r"[=:]", f, 1)[1].strip() if re.search(r"[=:]", f) else None
    if look and look not in LOOKS:
        print("unknown look %r - looks: %s" % (look, ", ".join(LOOKS)))
        sys.exit(1)
    if into:
        out_dir = lst.parent / into           # a second set of the same pictures: plates\<into>\
        out_dir.mkdir(parents=True, exist_ok=True)
        print("painting into plates\\%s\\  (the script says  PLATES: %s)" % (into, into))
    clips = "--clips" in flags        # off by default: still pictures only
    steps = 8
    size = "1280x720" if story else "1024x576"     # story pictures at the frame's own size: no upscale blur
    noup = "--no-upscale" in flags
    for f in flags:
        if f.startswith("--steps") and re.search(r"[=:]", f):
            steps = int(re.split(r"[=:]", f, 1)[1])
        if f.startswith("--size") and re.search(r"[=:]", f):
            size = re.split(r"[=:]", f, 1)[1]
    w, h = [int(v) for v in size.lower().split("x")]
    exe = LAB / "engine" / "sd-cli.exe"
    models = LAB / "models"
    for m in ("z_image_turbo-Q4_K.gguf", "ae.safetensors", "Qwen3-4B-Instruct-2507-Q4_K_M.gguf"):
        if not (models / m).exists():
            print("Missing model %s - open AI Cartoon Lab's Setup tab first." % m)
            sys.exit(1)
    c = cfg()
    items = []
    for raw in lst.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "|" not in line:
            continue
        parts = [x.strip() for x in line.split("|")]
        name, desc = parts[0], parts[1]
        motion = parts[2] if len(parts) > 2 and clips else ""
        items.append((name.lower(), desc, motion))
    print("%d plates listed in %s" % (len(items), lst.name))
    todo = [(n, d, m) for n, d, m in items
            if redo or not (out_dir / (n + ".png")).exists() or (m and not (out_dir / (n + ".mp4")).exists())]
    nclip = sum(1 for _, _, m in todo if m and (redo or not (out_dir / (_ + ".mp4")).exists()))
    print("%d to make (about %d minutes: %d clips)\n" % (len(todo), max(1, int(len(todo) * 0.75 + nclip * 2.5)), nclip))
    for i, (name, desc, motion) in enumerate(todo, 1):
        out = out_dir / (name + ".png")
        if out.exists() and not redo:
            print("[%d/%d] %s (painted)" % (i, len(todo), name))
            if motion and (redo or not (out_dir / (name + ".mp4")).exists()):
                animate(name, out, motion, out_dir, c)
            continue
        seed = random.Random(name).randint(0, 2**31 - 1)      # the same name always paints the same picture
        m_seed = re.search(r"\[seed\s*(\d+)\]", desc)
        if m_seed:
            seed = int(m_seed.group(1))                        # "[seed 7]" in the description: another roll of the dice
            desc = re.sub(r"\s*\[seed\s*\d+\]", "", desc).strip()
        this_story = story or desc.lower().startswith("story:")
        if desc.lower().startswith("story:"):
            desc = desc[6:].strip()
        if look:
            lp, ls_, ln = LOOKS[look]
            prompt, neg = lp + desc + ls_, ln
        else:
            prompt = (STORY_PREFIX + desc + STORY_SUFFIX) if this_story else (STYLE_PREFIX + desc + STYLE_SUFFIX)
            neg = STORY_NEGATIVE if this_story else NEGATIVE
        print("[%d/%d] %s%s" % (i, len(todo), name, "  (story picture)" if this_story else ""))
        cmd = [str(exe), "--diffusion-model", str(models / "z_image_turbo-Q4_K.gguf"),
               "--vae", str(models / "ae.safetensors"),
               "--llm", str(models / "Qwen3-4B-Instruct-2507-Q4_K_M.gguf"),
               "-p", prompt, "-n", neg, "--cfg-scale", "1.0", "--steps", str(steps),
               "-W", str(w), "-H", str(h), "-s", str(seed), "-o", str(out)] + engine_args(c)
        if "--safe" in flags:        # low graphics memory: weights in RAM, picture finished on the processor
            cmd += [x for x in ("--offload-to-cpu", "--vae-on-cpu") if x not in cmd]
        elif "--fast" not in flags:
            # finish the picture on the processor: on this card the engine otherwise finishes it
            # in two halves when memory is short and leaves a thin line across the middle.
            cmd += ["--vae-on-cpu"]
        rc = run(cmd)
        if rc != 0 and ("--diffusion-fa" in cmd or "--offload-to-cpu" in cmd):
            print("  retrying with safer settings")
            drop = ("--diffusion-fa",) if "--safe" in flags else ("--diffusion-fa", "--offload-to-cpu")
            rc = run([x for x in cmd if x not in drop])
        if rc != 0 and "--offload-to-cpu" not in cmd:
            # out of graphics memory (another program is holding it): keep the weights in
            # normal RAM and hand them to the card piece by piece - slower, but full size.
            # NOT --vae-tiling: it decodes the picture in two halves and leaves a visible
            # line straight across the middle of every picture.
            print("  not enough graphics memory - retrying with the model kept in normal RAM")
            cmd = cmd + ["--offload-to-cpu"]
            rc = run(cmd)
            if rc != 0:
                print("  still not enough - finishing the picture on the processor instead (slower)")
                cmd = cmd + ["--vae-on-cpu"]
                rc = run(cmd)
        elif rc != 0 and "--vae-on-cpu" not in cmd:
            print("  not enough graphics memory - finishing the picture on the processor instead (slower)")
            cmd = cmd + ["--vae-on-cpu"]
            rc = run(cmd)
        if rc != 0 and (w > 1024 or h > 576):
            print("  retrying at 1024x576 (the upscale makes up the difference)")
            cmd2 = list(cmd)
            cmd2[cmd2.index("-W") + 1] = "1024"
            cmd2[cmd2.index("-H") + 1] = "576"
            rc = run(cmd2)
            if rc == 0:
                w, h = 1024, 576
        if rc != 0 or not out.exists():
            print("  FAILED - see the engine's message above; the drawn room will be used for this shot.")
        else:
            try:                     # safety net: smooth away a middle line if one still slipped through
                sys.path.insert(0, str(Path(__file__).resolve().parent))
                import fix_seam
                if fix_seam.heal(out):
                    print("  smoothed a line across the middle of the picture")
            except Exception:
                pass
            up = (not noup) and upscale(out)
            if up:
                print("  upscaled 2x (Real-ESRGAN)")
            (out_dir / (name + ".json")).write_text(json.dumps({"prompt": prompt, "seed": seed, "steps": steps,
                                                                "width": w, "height": h, "engine": "z_image_turbo",
                                                                "upscaled": 2 if up else 1,
                                                                "motion": motion}, indent=2))
            if motion:
                animate(name, out, motion, out_dir, c)
    print("\nAll done. Now render:  run.bat scripts\\%s.txt out\\%s" % (lst.stem, lst.stem))


if __name__ == "__main__":
    main()
