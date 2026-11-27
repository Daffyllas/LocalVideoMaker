"""The thumbnail.

This used to be 130 lines drawing its own face out of its own hardcoded
palette - SKIN, HAIR, SHIRT, INK were constants in this file. It knew nothing
about the art styles and nothing about CAST, so a pastel video got a thumbnail
that was not pastel, a pixel video got one that was not pixel art, and a heavy
bearded character in a hat got a thin stranger with none of those things.

Now the picture is a real frame of your video, drawn by the same renderer, and
everything on top of it is yours to move: which shot, which face, where each
line of text sits, how big and what colour. The Cover tab in the editor writes
those numbers onto a COVER LAYOUT: line, so a thumbnail you liked is saved with
the script rather than being a thing you got once and could not get back.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fonts as _fonts                                        # noqa: E402
import screenplay as _sp                                      # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "covers")          # your own background pictures
INK = (20, 18, 24)


def image_dir():
    os.makedirs(IMAGES, exist_ok=True)
    return IMAGES


def own_images():
    """Background pictures you dropped in covers/."""
    d = image_dir()
    return sorted(f for f in os.listdir(d)
                  if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")))


# ------------------------------------------------------------------ picture
def pick_shot(beats, want=None):
    """Which shot of the script becomes the picture.

    Told which one, use it. Otherwise find the best candidate rather than the
    first: a thumbnail wants a face doing something, so a strong expression
    beats a neutral one and any person beats a title card.
    """
    live = [(i, b) for i, b in enumerate(beats or [])
            if b.get("chars") and not b.get("diagram")
            and b.get("bg") not in ("card", "black")]
    if not live:
        return None
    if want:
        for i, b in live:
            if i + 1 == want:
                return b
    # score them: a thumbnail wants a face doing something, standing up and
    # facing out. Lying in bed reads as nothing at postage-stamp size.
    UP = ("stand", "point", "panic", "wired", "coffee")
    DOWN = ("lie", "collapse", "sitbed")
    # eyes open, wide, looking at you. shut / strain / exhausted all draw the
    # eyes closed, and a closed-eyed face at postage-stamp size reads as asleep
    LOUD = ("shock", "panic", "wired", "angry")
    CLOSED = ("shut", "strain", "exhausted")

    def score(b):
        n = 0
        for nm, x, pose, expr in b["chars"]:
            n += 4 if expr in LOUD else (1 if expr in _sp.STRONG_EXPR else 0)
            n -= 3 if expr in CLOSED else 0
            n += 2 if pose in UP else 0
            n -= 3 if pose in DOWN else 0
        return n - (len(b["chars"]) - 1)          # one face beats a crowd

    return max(live, key=lambda ib: score(ib[1]))[1]


# The two renders behind a cutout depend on the shot, the face, the pose, the
# scene, the style and the size - and on nothing else. Glow, punch, vignette
# and the background treatment all happen afterwards. Without this, every click
# on a colour in the Cover tab redrew the whole frame twice: about five seconds
# to change a number that never touched the drawing.
_frames = {}


def render_frame(beats, cast, style, w, h, lay, empty=False):
    """One frame of the actual video, at thumbnail size, with no text on it.

    `empty` draws the same frame with nobody in it. Rendering it twice and
    subtracting is how the character gets cut out: no alpha channel, no
    segmentation model, and the mask is exact because the two pictures are
    identical everywhere the character is not.
    """
    import horizontal as hz
    b = pick_shot(beats, lay.get("shot"))
    if b is None:
        return None
    key = (style, w, h, empty, lay.get("shot"), lay.get("face"), lay.get("pose"),
           lay.get("scene"), repr(b), repr(sorted((cast or {}).items())))
    hit = _frames.get(key)
    if hit is not None:
        return hit
    b = dict(b)
    # a thumbnail with a subtitle bar across it is a screenshot, not a cover
    b.pop("label", None)
    b["captions"] = "none"
    b["shot"] = "close"
    # the wide cut puts the face on the right and leaves the left for words;
    # the tall cut has room above and below, so the face stays centred
    b["camoff"] = 0.24 if w > h else 0.0
    if lay.get("scene"):
        b["bg"] = _sp.SCENES.get(lay["scene"].lower(), b["bg"])
    if lay.get("face") or lay.get("pose"):
        chars = []
        for nm, x, pose, expr in b["chars"]:
            chars.append((nm, x,
                          _sp.pose_of(lay["pose"]) or pose if lay.get("pose") else pose,
                          _sp.expr_of(lay["face"]) or expr if lay.get("face") else expr))
        b["chars"] = chars
    if empty:
        # the people stay in the beat so the camera lands in the same place -
        # the renderer just does not draw them
        b["nochars"] = True
    if style:
        hz.set_theme(style)
    hz.use(beats, {}, "none", cast or {})
    hz.set_format(w, h, 2)
    frames = hz.render_beat(b, 1.0, 7)
    im = Image.fromarray(frames[len(frames) // 2])
    if len(_frames) > 12:                  # a handful is plenty; they are big
        _frames.clear()
    _frames[key] = im
    return im


def own_picture(name, w, h, ox=0.5, oy=0.5, zoom=1.0):
    """Your own image, scaled to fill the frame and cropped.

    `ox`/`oy` are which point of the picture ends up in the middle of the
    thumbnail, 0 to 1. `zoom` is how much closer than fill. Together they are
    a pan and a zoom, and they exist because a centre crop is wrong about half
    the time: the face you want is rarely in the middle of the photograph, and
    before this there was no way to say so.
    """
    p = name if os.path.isabs(name) else os.path.join(image_dir(), name)
    if not os.path.exists(p):
        sys.stderr.write(f"      (cover image not found: {name})\n")
        return None
    im = Image.open(p).convert("RGB")
    zoom = max(1.0, min(4.0, float(zoom or 1.0)))
    sc = max(w / im.width, h / im.height) * zoom
    im = im.resize((max(w, round(im.width * sc)),
                    max(h, round(im.height * sc))), Image.LANCZOS)
    # the crop window slides across whatever spare picture the scale left over
    x = int(round((im.width - w) * min(1.0, max(0.0, float(ox)))))
    y = int(round((im.height - h) * min(1.0, max(0.0, float(oy)))))
    return im.crop((x, y, x + w, y + h))


# ------------------------------------------------------------------ effects
def cutout_mask(full, empty, tol=3):
    """Where the character is, from two renders of the same frame.

    No segmentation model and no alpha channel: the two pictures are identical
    everywhere the character is not, so the difference IS the character. It is
    exact, it costs one extra render, and it works in every art style including
    pixel - which no general-purpose cutout would.

    The tolerance is tiny on purpose. Both frames come out of a deterministic
    renderer, so anywhere the character is not, the two are identical to the
    byte - there is no noise to ignore. A generous tolerance only loses the
    places where he happens to be a similar colour to what is behind him, and
    those show up as holes.
    """
    a = np.asarray(full).astype(np.int16)
    b = np.asarray(empty).astype(np.int16)
    m = (np.abs(a - b).max(2) > tol).astype(np.uint8) * 255
    im = Image.fromarray(m, "L")
    # A morphological close: grow, then shrink by the same amount. That fills
    # the pinholes the line art leaves inside the figure - and they matter,
    # because against a flat background every hole is a window through him -
    # without fattening the silhouette. The last small grow is a one-pixel
    # fringe so the antialiased edge of the drawing is not left behind.
    im = (im.filter(ImageFilter.MaxFilter(7))
            .filter(ImageFilter.MinFilter(7))
            .filter(ImageFilter.MaxFilter(3)))
    return fill_holes(biggest_blob(im))


def biggest_blob(mask):
    """Keep the character and throw away the confetti.

    Where he overlaps something - a picture on the wall, the edge of a desk -
    the pixels he covers differ between the two frames, so bits of scenery an
    arm crosses end up marked as him and float in the cover on their own. He is
    one connected shape; nothing else in the mask is attached to him, so
    keeping the largest island is enough to be rid of all of it.
    """
    a = np.asarray(mask)
    if a.max() == 0:
        return mask
    work = mask.copy()
    best, best_n, tag = None, 0, 0
    while True:
        w = np.asarray(work)
        ys, xs = np.nonzero(w == 255)
        if len(ys) == 0:
            break
        tag += 1
        if tag > 60:                        # pathological mask; take what we have
            break
        ImageDraw.floodfill(work, (int(xs[0]), int(ys[0])), 1)
        got = np.asarray(work)
        n = int((got == 1).sum())
        if n > best_n:
            best_n, best = n, (got == 1)
        work = Image.fromarray(np.where(got == 1, 0, got).astype(np.uint8), "L")
    if best is None:
        return mask
    return Image.fromarray((best * 255).astype(np.uint8), "L")


def fill_holes(mask):
    """Anything enclosed by the silhouette is part of the silhouette.

    The difference trick has one blind spot: where the character happens to be
    the EXACT colour of what is behind him, the two frames match and the mask
    gets a slit. His hat and the picture frame on the wall are the same brown
    out of the same palette, so a hard-edged sliver of wall showed through the
    hat - and no tolerance can fix that, because the difference there is
    genuinely zero.

    So instead of judging by colour: flood the outside of the mask from the
    border. Whatever the flood cannot reach is enclosed by him, whatever its
    colour, and belongs to him. Gaps that open to the outside - between an arm
    and the body - are reached, and correctly stay holes.
    """
    w, h = mask.size
    inv = Image.new("L", (w + 2, h + 2), 255)          # a border to flood from
    inv.paste(mask.point(lambda v: 255 - v), (1, 1))
    ImageDraw.floodfill(inv, (0, 0), 0)                # the outside -> 0
    enclosed = inv.crop((1, 1, w + 1, h + 1))          # what is left is inside
    return ImageChops.lighter(mask, enclosed)


def treat(im, how, w, h):
    """What happens to the background once the subject is lifted off it."""
    if not how:
        return im
    if how.startswith("#") or how.startswith("flat"):
        c = how.split(":")[-1] if ":" in how else how
        return Image.new("RGB", (w, h), _hex(c))
    if how == "blur":
        return im.filter(ImageFilter.GaussianBlur(max(4, h // 60)))
    if how == "dark":
        return ImageEnhance.Brightness(im).enhance(0.42)
    if how == "grey":
        return ImageEnhance.Color(
            ImageEnhance.Brightness(im).enhance(0.78)).enhance(0.12)
    if how == "wash":
        # a colour gradient over a darkened picture - cheap, and it makes any
        # background look deliberate instead of accidental
        base = ImageEnhance.Color(
            ImageEnhance.Brightness(im).enhance(0.55)).enhance(0.35)
        g = Image.new("RGB", (w, h))
        a = np.zeros((h, w, 3), np.float32)
        top, bot = np.array((36, 44, 92)), np.array((122, 40, 78))
        for y in range(h):
            a[y] = top + (bot - top) * (y / max(1, h - 1))
        g = Image.fromarray(a.astype(np.uint8))
        return Image.blend(base, g, 0.55)
    if how == "burst":
        base = ImageEnhance.Brightness(im).enhance(0.5)
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        import math
        fx, fy = w * (0.68 if w > h else 0.5), h * (0.5 if w > h else 0.55)
        L = max(w, h) * 1.8
        for i in range(0, 360, 14):
            a0, a1 = math.radians(i), math.radians(i + 6)
            d.polygon([(fx, fy), (fx + math.cos(a0) * L, fy + math.sin(a0) * L),
                       (fx + math.cos(a1) * L, fy + math.sin(a1) * L)],
                      fill=(255, 240, 200, 34))
        return Image.alpha_composite(base.convert("RGBA"), ov).convert("RGB")
    return im


def add_glow(bg, mask, colour, size, h):
    """A coloured halo around the cut-out figure, drawn under it."""
    r = max(2, int(h * float(size) / 100.0))
    spread = mask.filter(ImageFilter.MaxFilter(min(63, r * 2 + 1)))
    soft = spread.filter(ImageFilter.GaussianBlur(r * 0.9))
    lay = Image.new("RGB", bg.size, _hex(colour))
    return Image.composite(lay, bg, soft)


def punch_up(im, amount):
    """Thumbnails are looked at for a third of a second next to nine others.
    The video's palette is calibrated for watching, not for competing."""
    a = max(0.6, min(1.8, float(amount)))
    if abs(a - 1.0) < 0.01:
        return im
    im = ImageEnhance.Color(im).enhance(1.0 + (a - 1.0) * 1.5)
    return ImageEnhance.Contrast(im).enhance(1.0 + (a - 1.0) * 0.8)


def vignette(im, amount):
    a = max(0.0, min(1.0, float(amount or 0)))
    if a < 0.01:
        return im
    w, h = im.size
    y, x = np.mgrid[0:h, 0:w]
    dx = (x - w / 2) / (w / 2)
    dy = (y - h / 2) / (h / 2)
    d = np.sqrt(dx * dx + dy * dy) / 1.42
    k = np.clip(1.0 - a * np.clip(d - 0.35, 0, 1) / 0.65, 0, 1)[..., None]
    return Image.fromarray((np.asarray(im) * k).astype(np.uint8))


def background(beats, cast, style, w, h, lay):
    """The picture behind the text, with whatever was asked of it.

    The order matters: treat the background, glow, drop the subject back on
    top, then punch and vignette the whole thing - so the effects land on the
    finished picture rather than on one layer of it.
    """
    own = own_picture(lay["bg"], w, h, lay.get("bgx", 0.5),
                      lay.get("bgy", 0.5), lay.get("bgzoom", 1.0)) \
        if lay.get("bg") else None
    want_cut = bool(lay.get("cut") or lay.get("glow"))
    full = empty = mask = None
    try:
        full = render_frame(beats, cast, style, w, h, lay)
        if full is not None and (want_cut or (own is None and lay.get("bgfx"))):
            empty = render_frame(beats, cast, style, w, h, lay, empty=True)
            # the mask is as expensive as a render and depends on exactly the
            # same things, so it is remembered with them
            mkey = ("mask", style, w, h, lay.get("shot"), lay.get("face"),
                    lay.get("pose"), lay.get("scene"))
            mask = _frames.get(mkey)
            if mask is None:
                mask = cutout_mask(full, empty)
                _frames[mkey] = mask
    except Exception as e:                                     # pragma: no cover
        sys.stderr.write(f"      (could not draw the cover picture: {e})\n")

    if full is None and own is None:
        return Image.new("RGB", (w, h), (38, 44, 62))

    if own is not None and not want_cut:
        im = treat(own, lay.get("bgfx"), w, h)
    elif full is None:
        im = treat(own, lay.get("bgfx"), w, h)
    elif not want_cut:
        im = treat(full, lay.get("bgfx"), w, h) if lay.get("bgfx") and empty is None \
            else (treat(empty, lay.get("bgfx"), w, h) if lay.get("bgfx") else full)
        if lay.get("bgfx") and mask is not None:
            im = Image.composite(full, im, mask)
    else:
        base = own if own is not None else (empty if empty is not None else full)
        im = treat(base, lay.get("bgfx"), w, h)
        if mask is not None:
            if lay.get("glow"):
                im = add_glow(im, mask, lay["glow"], lay.get("glowsize", 1.4), h)
            im = Image.composite(full, im, mask)
        else:
            im = full

    # Move the picture inside the frame.
    #
    # An uploaded image was panned already, up in own_picture, where the spare
    # pixels the fill-crop left over are still available - that is the better
    # place to do it and it works even at zoom 1. A RENDERED frame has no spare:
    # it is drawn at exactly this size. So it is zoomed into instead, which is
    # what a thumbnail wants anyway - the subject pushed off to one side and the
    # words given the room. It costs sharpness, which is why it only happens
    # when you actually ask for it.
    if own is None:
        im = reframe(im, w, h, lay.get("bgx", 0.5), lay.get("bgy", 0.5),
                     lay.get("bgzoom", 1.0))
    im = punch_up(im, lay.get("punch", 1.0))
    return vignette(im, lay.get("vignette", 0.0))


def reframe(im, w, h, ox=0.5, oy=0.5, zoom=1.0):
    """Zoom into a finished picture and slide the window across it."""
    zoom = max(1.0, min(4.0, float(zoom or 1.0)))
    if zoom <= 1.001:
        return im
    big = im.resize((max(w, round(w * zoom)), max(h, round(h * zoom))),
                    Image.LANCZOS)
    x = int(round((big.width - w) * min(1.0, max(0.0, float(ox)))))
    y = int(round((big.height - h) * min(1.0, max(0.0, float(oy)))))
    return big.crop((x, y, x + w, y + h))


# --------------------------------------------------------------------- text
def _hex(c):
    c = str(c or "").strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    try:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return (255, 210, 63)


def draw_text(im, texts, lay):
    """The three lines, wherever you put them.

    Each line is drawn onto its own transparent layer rather than straight onto
    the picture. That is what lets it be tilted: you cannot rotate text that has
    already been baked into a background.
    """
    shadow = bool(lay.get("shadow"))
    for i, spec in enumerate(lay.get("texts") or []):
        txt = (texts[i] if i < len(texts) else "") or ""
        if not txt.strip():
            continue
        # Size is a percentage of the frame WIDTH, not its height. With one
        # layout serving both the wide and the tall cut, height is the wrong
        # ruler: 17% of height is 184px across 1920, and the same 17% is 326px
        # across a 1080-wide phone cover - the words ran off the side. Width
        # keeps a line the same fraction of the frame in both shapes.
        size = max(8, int(im.width * float(spec.get("size", 8)) / 100.0))
        f = _fonts.get(size, "bold")
        # the outline is what keeps a caption readable over any picture -
        # a thumbnail is looked at as a postage stamp on a phone
        sw = max(2, int(size * 0.11))
        off = int(size * 0.10)
        pad = sw * 2 + off + int(size * 0.5)

        probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
        b = probe.textbbox((0, 0), txt, font=f, stroke_width=sw)
        tw, th = b[2] - b[0], b[3] - b[1]
        lay_im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay_im)
        ox, oy = pad - b[0], pad - b[1]

        band = spec.get("band")
        if band:
            m = int(size * 0.22)
            ld.rectangle([pad - m, pad - m * 0.6,
                          pad + tw + m, pad + th + m * 0.6], fill=_hex(band))
        if shadow:
            # a hard offset block, not a blur: big type wants weight, and a
            # soft shadow at thumbnail size just reads as a printing error
            ld.text((ox + off, oy + off), txt, font=f, fill=(0, 0, 0, 190),
                    stroke_width=sw, stroke_fill=(0, 0, 0, 190))
        ld.text((ox, oy), txt, font=f, fill=_hex(spec.get("colour")),
                stroke_width=sw, stroke_fill=INK)

        tilt = float(spec.get("tilt") or 0)
        if abs(tilt) > 0.05:
            lay_im = lay_im.rotate(tilt, resample=Image.BICUBIC, expand=True)

        x = int(im.width * float(spec.get("x", 6)) / 100.0) - pad
        y = int(im.height * float(spec.get("y", 10)) / 100.0) - pad
        im.paste(lay_im, (x, y), lay_im)


def compose(texts, beats, cast, style, w, h, lay):
    im = background(beats, cast, style, w, h, lay)
    draw_text(im, texts, lay)
    return im


# -------------------------------------------------------------------- entry
def make_covers(T, outdir=".", wide=True, tall=True,
                beats=None, cast=None, style=None, layout=None):
    """Thumbnails, one per cut being made. No point drawing a vertical cover
    for a video that was never rendered vertical."""
    lay = layout or _sp.cover_layout(None)
    texts = [T.get("big", ""), T.get("mid", ""), T.get("punch", "")]
    for on, size, name in ((wide, (1920, 1080), "cover_16x9.png"),
                           (tall, (1080, 1920), "cover_9x16.png")):
        if not on:
            continue
        p = os.path.join(outdir, name)
        compose(texts, beats, cast, style, size[0], size[1], lay).save(p)
        print("saved", p, size)


if __name__ == "__main__":
    make_covers(dict(big="WHAT IF", mid="YOU TRIED", punch="THIS?!"))
