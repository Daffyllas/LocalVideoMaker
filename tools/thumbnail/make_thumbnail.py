"""Crimson Nib thumbnail: one of our own ink pictures + real type + red ink.

    python make_thumbnail.py picture.png out.png "11 SAID ILL." "1 SAID NO." \
        --tag "THE LINDSAY CLANCY CASE" --circle 0.83,0.55,0.13 --focus 0.62

Nothing here is painted by an AI: the picture is one of the video's own ink
plates, the words are set in real fonts, and the red ink (circle, underline,
splatter) is drawn with code - so the text is always spelled right.
"""
import argparse
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
RED = (178, 8, 24)
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
BIG = os.path.join(FONTS, "Anton-Regular.woff")
TAG = os.path.join(FONTS, "SpecialElite-Regular.woff")


def crop_frame(im):
    """Cut off the white page margin and the black panel line the ink look draws."""
    g = np.asarray(im.convert("L")).astype(float)
    h, w = g.shape

    def first(lines):
        for i, ln in enumerate(lines):
            if not (ln.mean() > 238 and ln.std() < 16):
                return i
        return 0
    t, b = first(g), first(g[::-1])
    l, r = first(g.T), first(g.T[::-1])
    pad = int(0.012 * w)                      # the panel border line itself
    box = (l + pad, t + pad, w - r - pad, h - b - pad)
    return im.crop(box)


def cover(im, focus_x):
    """Fill 1280x720, keeping horizontal focus_x (0..1 of the picture) in frame."""
    s = max(W / im.width, H / im.height) * 1.04
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    x = int(focus_x * im.width - W * 0.62)
    x = max(0, min(im.width - W, x))
    y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def ink_mono(im):
    """Keep it black and white except the red that is already there; more contrast."""
    a = np.asarray(im).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    lum = np.clip((lum - 128) * 1.18 + 122, 0, 255)
    redness = np.clip((r - np.maximum(g, b) - 18) / 40, 0, 1)
    out = np.stack([lum] * 3, -1)
    keep = a.copy()
    keep[..., 0] = np.clip(keep[..., 0] * 1.35 + 20, 0, 255)     # the red, a little stronger
    out = out * (1 - redness[..., None]) + keep * redness[..., None]
    return Image.fromarray(out.astype(np.uint8))


def shade_left(im, upto=0.58):
    """Darken the text side so white and red words stand out."""
    a = np.asarray(im).astype(float)
    x = np.linspace(0, 1, W)[None, :, None]
    k = np.clip((x - upto * 0.35) / (upto * 0.75), 0, 1) ** 1.6
    k = 0.10 + 0.90 * k
    y = np.linspace(-1, 1, H)[:, None, None]
    vig = 1 - 0.35 * (np.abs(y) ** 2.2)
    return Image.fromarray(np.clip(a * k * vig, 0, 255).astype(np.uint8))


def rough_circle(d, cx, cy, rad, rng):
    """A red ink circle drawn by hand: three wobbly passes, open at the end."""
    for p in range(3):
        pts = []
        start = rng.uniform(-0.6, -0.2)
        span = 2 * math.pi * rng.uniform(1.04, 1.12)
        ph1, ph2 = rng.uniform(0, 6.3), rng.uniform(0, 6.3)
        for i in range(160):
            t = start + span * i / 159
            wob = 1 + 0.045 * math.sin(3 * t + ph1) + 0.02 * math.sin(7 * t + ph2) + p * 0.02
            pts.append((cx + rad * 1.18 * wob * math.cos(t), cy + rad * wob * math.sin(t)))
        for i in range(len(pts) - 1):
            wdt = int(4 + 7 * math.sin(math.pi * i / len(pts)))
            d.line([pts[i], pts[i + 1]], fill=RED + (235,), width=max(2, wdt))


def splatter(d, x, y, rng, n=14, spread=60):
    for _ in range(n):
        r = rng.uniform(1.5, 6) if rng.random() < 0.85 else rng.uniform(7, 11)
        a, dist = rng.uniform(0, 6.3), abs(rng.gauss(0, spread))
        px, py = x + dist * math.cos(a), y + dist * math.sin(a) * 0.6
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED + (230,))


def nib_stroke(d, x0, x1, y, rng, drip=True):
    """The crimson nib: one tapered red ink stroke under the red line, dripping at the end."""
    n = 80
    top, bot = [], []
    for i in range(n):
        t = i / (n - 1)
        x = x0 + (x1 - x0) * t
        yy = y + 4 * math.sin(t * 3.1 + 0.4) - 5 * t
        th = 2 + 9 * (math.sin(math.pi * min(1.0, t * 1.1)) ** 0.5) * (1 - 0.5 * t)
        top.append((x, yy - th))
        bot.append((x, yy + th))
    d.polygon(top + bot[::-1], fill=RED + (245,))
    ex, ey = bot[-1]
    if drip:
        d.line([(x1 - 30, y + 2), (x1 - 28, y + 34)], fill=RED + (240,), width=5)       # a drip
        d.ellipse([x1 - 35, y + 30, x1 - 21, y + 46], fill=RED + (240,))


def fit_font(path, text, max_w, start):
    size = start
    while size > 20:
        f = ImageFont.truetype(path, size)
        if f.getbbox(text)[2] <= max_w:
            return f
        size -= 4
    return ImageFont.truetype(path, size)


def text_block(canvas, lines, x, y, max_w, rng):
    """lines: [(text, colour)] - Anton, stacked, black shadow; returns bottom y of each."""
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    bottoms = []
    for text, col, size in lines:
        f = fit_font(BIG, text, max_w, size)
        bb = f.getbbox(text)
        ds.text((x + 6, y + 7 - bb[1]), text, font=f, fill=(0, 0, 0, 255))
        d.text((x, y - bb[1]), text, font=f, fill=col + (255,), stroke_width=3, stroke_fill=(8, 8, 8, 255))
        bottoms.append((y + bb[3] - bb[1], x + bb[2]))
        y += (bb[3] - bb[1]) + int(size * 0.16)
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    canvas.alpha_composite(sh)
    canvas.alpha_composite(lay)
    return bottoms


def red_backlight(im, strength=0.85):
    """Horror backlight: the dark background on the right glows blood red, the lit face stays white."""
    a = np.asarray(im.convert("RGB")).astype(float)
    lum = a.mean(2) / 255.0
    yy, xx = np.mgrid[0:H, 0:W]
    rad = np.clip(1 - np.hypot((xx - W * 1.02) / (W * 0.62), (yy - H * 0.35) / (H * 0.95)), 0, 1) ** 1.3
    dark = np.clip((0.42 - lum) / 0.42, 0, 1)          # only where it is already dark
    k = (rad * dark * strength)[..., None]
    red = np.array([150, 6, 18], float)
    a = a * (1 - k) + (red * (0.55 + 0.45 * rad[..., None])) * k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def big_question(canvas, x, y, size):
    """A huge faint red question mark behind the words."""
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    f = ImageFont.truetype(BIG, size)
    ImageDraw.Draw(lay).text((x, y), "?", font=f, fill=RED + (70,))
    canvas.alpha_composite(lay.filter(ImageFilter.GaussianBlur(1.5)))


def brush_slab(d, x0, y0, x1, y1, rng):
    """A rough red brush band - torn ragged edges, like a stroke from a wide nib."""
    top, bot = [], []
    n = 90
    for i in range(n):
        t = i / (n - 1)
        x = x0 + (x1 - x0) * t
        top.append((x, y0 + rng.gauss(0, 3.5) + 6 * math.sin(t * 5 + 1)))
        bot.append((x, y1 + rng.gauss(0, 3.5) + 5 * math.sin(t * 4)))
    # ragged ends
    left = [(x0 - rng.uniform(0, 18), y0 + (y1 - y0) * k / 6) for k in range(1, 6)]
    right = [(x1 + rng.uniform(0, 26), y0 + (y1 - y0) * k / 6) for k in range(5, 0, -1)]
    d.polygon(top + right + bot[::-1] + left[::-1], fill=RED + (255,))
    for _ in range(0):                                   # (streaks off the end: off - they crossed the face)
        yy = rng.uniform(y0 + 6, y1 - 6)
        L = rng.uniform(20, 90)
        d.line([(x1 + 10, yy), (x1 + 10 + L, yy + rng.uniform(-3, 3))], fill=RED + (int(rng.uniform(90, 200)),),
               width=int(rng.uniform(2, 6)))


def punch_text(canvas, line1, line2, x, y, max_w, rng):
    """Clickbait layout: huge white line, then white words on a torn red slab, tilted."""
    f1 = fit_font(BIG, line1, max_w, 200)
    bb1 = f1.getbbox(line1)
    f2 = fit_font(BIG, line2, max_w - 30, 150)
    bb2 = f2.getbbox(line2)
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    ds.text((x + 7, y + 9 - bb1[1]), line1, font=f1, fill=(0, 0, 0, 255))
    d.text((x, y - bb1[1]), line1, font=f1, fill=(248, 245, 238, 255), stroke_width=4, stroke_fill=(10, 10, 10, 255))
    y2 = y + (bb1[3] - bb1[1]) + 26
    h2 = bb2[3] - bb2[1]
    slab = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    brush_slab(ImageDraw.Draw(slab), x - 18, y2 - 16, x + bb2[2] + 22, y2 + h2 + 18, rng)
    ImageDraw.Draw(slab).text((x + 2, y2 - bb2[1]), line2, font=f2, fill=(250, 247, 240, 255))
    slab = slab.rotate(2.2, resample=Image.BICUBIC, center=(x, y2))
    slab_sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    slab_sh.paste((0, 0, 0, 200), (0, 0), slab.split()[3])
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    canvas.alpha_composite(lay)
    canvas.alpha_composite(slab_sh.filter(ImageFilter.GaussianBlur(12)), (8, 10))
    canvas.alpha_composite(slab)


def grain(im, amount=13, seed=7):
    rng = np.random.default_rng(seed)
    a = np.asarray(im).astype(float)
    n = rng.normal(0, amount, (H, W, 1))
    paper = np.asarray(Image.fromarray((rng.random((H // 4, W // 4)) * 255).astype(np.uint8))
                       .resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))).astype(float)
    a = a + n + (paper[..., None] - 128) * 0.06
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("picture")
    ap.add_argument("out")
    ap.add_argument("line1")
    ap.add_argument("line2")
    ap.add_argument("--tag", default="")
    ap.add_argument("--focus", type=float, default=0.6, help="0..1, where in the picture to keep in frame")
    ap.add_argument("--circle", default="", help="x,y,r as fractions of the thumbnail")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--punch", action="store_true",
                    help="clickbait layout: red backlight, huge faint ?, second line on a torn red slab")
    ap.add_argument("--clean", action="store_true",
                    help="no drip or splatter - use it when a face is in the picture, so no red lands on it")
    a = ap.parse_args()
    rng = random.Random(a.seed)

    im = Image.open(a.picture).convert("RGB")
    im = cover(crop_frame(im), a.focus)
    im = shade_left(ink_mono(im)).convert("RGBA")

    ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ink)
    if a.circle:
        cx, cy, r = [float(v) for v in a.circle.split(",")]
        rough_circle(d, cx * W, cy * H, r * H, rng)
    im.alpha_composite(ink.filter(ImageFilter.GaussianBlur(0.6)))

    x0, max_w = 52, int(W * 0.50)
    top = 150 if a.tag else 120
    if a.punch:
        im = red_backlight(im)
        big_question(im, -30, 60, 820)
        punch_text(im, a.line1, a.line2, x0, top + 4, int(W * 0.52), rng)
    else:
        bottoms = text_block(im, [(a.line1, (245, 242, 235), 170), (a.line2, RED, 170)], x0, top, max_w, rng)
        ink2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d2 = ImageDraw.Draw(ink2)
        yb, xr = bottoms[-1]
        nib_stroke(d2, x0 + 4, xr + 6, yb + 30, rng, drip=not a.clean)
        if not a.clean:
            splatter(d2, xr + 30, yb + 20, rng, n=10, spread=30)
        im.alpha_composite(ink2.filter(ImageFilter.GaussianBlur(0.5)))

    if a.tag:
        f = ImageFont.truetype(TAG, 34)
        bb = f.getbbox(a.tag)
        tag = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dt = ImageDraw.Draw(tag)
        dt.rectangle([x0 - 14, 52, x0 + bb[2] + 16, 52 + (bb[3] - bb[1]) + 22], fill=(240, 236, 226, 255))
        dt.text((x0 + 1, 52 + 11 - bb[1]), a.tag, font=f, fill=(12, 12, 12, 255))
        tag = tag.rotate(-1.2, resample=Image.BICUBIC, center=(x0, 60))
        im.alpha_composite(tag)

    out = grain(im.convert("RGB"), seed=a.seed)
    out.save(a.out, quality=95)
    print("saved", a.out)


if __name__ == "__main__":
    main()
