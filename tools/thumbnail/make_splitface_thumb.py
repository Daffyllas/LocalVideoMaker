import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

S = 2                                   # draw at 2x, shrink at the end
W, H = 1280 * S, 720 * S
INK = (37, 34, 42)
FONT = '/tmp/thumb/fonts/Anton-Regular.woff'
rnd = random.Random(7)

def wob(pts, amp, seed):
    r = random.Random(seed)
    return [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]

def circle(cx, cy, rx, ry=None, n=90, amp=0, seed=0):
    ry = ry or rx
    pts = [(cx + math.cos(a) * rx, cy + math.sin(a) * ry) for a in [i / n * 2 * math.pi for i in range(n)]]
    return wob(pts, amp, seed) if amp else pts

def smooth(pts, closed=True, k=3):
    # chaikin smoothing: turns the jittered polygon into a hand-drawn curve
    for _ in range(k):
        out = []
        m = len(pts) if closed else len(pts) - 1
        for i in range(m):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]), (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])]
        if not closed:
            out = [pts[0]] + out + [pts[-1]]
        pts = out
    return pts

def stroke(d, pts, w, col=INK, closed=False):
    pts = smooth(pts, closed)
    if closed:
        pts = pts + [pts[0]]
    d.line(pts, fill=col, width=int(w), joint="curve")
    r = w / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)

def shape_mask(pts):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(smooth(pts, True), fill=255)
    return m

def ring(m, w):
    k = int(w) | 1
    return ImageChops.subtract(m.filter(ImageFilter.MaxFilter(k)), m.filter(ImageFilter.MinFilter(3)))

def blob(d, pts, fill, w=0, col=INK):
    m = shape_mask(pts)
    img.paste(Image.new("RGB", (W, H), fill), (0, 0), m)
    if w:
        img.paste(Image.new("RGB", (W, H), col), (0, 0), ring(m, w))

# ---------------------------------------------------------------- background
img = Image.new("RGB", (W, H))
a = np.zeros((H, W, 3), float)
x = np.linspace(0, 1, W)[None, :, None]
y = np.linspace(0, 1, H)[:, None, None]
left = np.array([120, 200, 255]) * (1 - 0.35 * y) + np.array([255, 240, 200]) * 0.35 * y
right = np.array([30, 24, 48]) * (1 - y) + np.array([12, 14, 22]) * y
t = np.clip((x - 0.47) / 0.06, 0, 1)
a = left * (1 - t) + right * t
# eerie green glow behind the dead half
gx, gy = W * 0.66, H * 0.55
d2 = ((np.arange(W)[None, :] - gx) ** 2 + (np.arange(H)[:, None] - gy) ** 2) ** 0.5
glow = np.clip(1 - d2 / (W * 0.33), 0, 1)[:, :, None] ** 2
a = a + glow * np.array([60, 160, 60]) * t
# sun rays behind the living half
cxs, cys = W * 0.3, H * 0.52
ang = np.arctan2(np.arange(H)[:, None] - cys, np.arange(W)[None, :] - cxs)
rays = (np.sin(ang * 14) > 0.55)[:, :, None] * (1 - t) * 0.12
a = a * (1 + rays)
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- the head
cx, cy, R = W * 0.5, H * 0.56, 470
SKIN_L = (217, 180, 140)
SKIN_R = (168, 196, 127)
# shirt and neck first
blob(d, [(cx - 330, H + 40), (cx - 300, cy + 430), (cx - 120, cy + 380), (cx + 120, cy + 380), (cx + 300, cy + 430), (cx + 330, H + 40)], (47, 143, 147), 22)
blob(d, [(cx - 110, cy + 390), (cx, cy + 520), (cx + 110, cy + 390)], (230, 225, 215), 14)
# ears
blob(d, circle(cx - R + 10, cy + 30, 70, 90, 30, 4, 11), SKIN_L, 22)
blob(d, circle(cx + R - 10, cy + 30, 70, 90, 30, 4, 12), SKIN_R, 22)
# the face: two halves
face = circle(cx, cy, R, R * 0.97, 120, 5, 3)
mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).polygon(smooth(face), fill=255)
halfL = Image.new("L", (W, H), 0)
ImageDraw.Draw(halfL).rectangle((0, 0, cx, H), fill=255)
fl = Image.new("RGB", (W, H), SKIN_L)
fr = Image.new("RGB", (W, H), SKIN_R)
img.paste(fr, (0, 0), mask)
img.paste(fl, (0, 0), ImageChops.multiply(mask, halfL))
d = ImageDraw.Draw(img)
# the dead half: marbled purple veins, clipped to the right half of the face
vein = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dv = ImageDraw.Draw(vein)
r = random.Random(5)
for k in range(9):
    y0 = cy - R * 0.8 + k * R * 0.2
    pts = [(cx + 20 + j * 60, y0 + r.uniform(-40, 40)) for j in range(9)]
    stroke(dv, pts, 9, (96, 52, 140, 235))
    if k % 2 == 0:
        bx = cx + r.uniform(80, 380)
        stroke(dv, [(bx, y0), (bx + r.uniform(-40, 40), y0 + 70), (bx + r.uniform(-60, 60), y0 + 140)], 6, (96, 52, 140, 200))
halfR = ImageChops.subtract(mask, halfL)
vein.putalpha(ImageChops.multiply(vein.getchannel("A"), halfR))
img.paste(vein, (0, 0), vein)
# dark rot shadow under the dead eye
d = ImageDraw.Draw(img, "RGBA")
d.ellipse((cx + 90, cy - 70, cx + 330, cy + 60), fill=(80, 60, 110, 90))
# blush on the living cheek
d.ellipse((cx - 390, cy + 60, cx - 250, cy + 150), fill=(235, 130, 120, 110))
# outline of the whole head
img.paste(Image.new("RGB", (W, H), INK), (0, 0), ring(mask, 27))
d = ImageDraw.Draw(img, "RGBA")
# the split: a jagged crack down the middle
crack = [(cx, cy - R - 30)]
yy = cy - R
while yy < cy + R + 40:
    yy += 55
    crack.append((cx + rnd.uniform(-26, 26), yy))
d.line(crack, fill=INK, width=30, joint="curve")
d.line(crack, fill=(255, 255, 255), width=10, joint="curve")
# hair: spikes across the top
for k in range(6):
    ax = cx - 240 + k * 95
    base_y = cy - R * math.cos(math.asin(max(-0.95, min(0.95, (ax - cx) / R)))) + 40
    tipx = ax - 90 + k * 12
    tipy = base_y - 230 - (k % 2) * 70
    blob(d, [(ax - 30, base_y), (tipx, tipy), (ax + 30, base_y)], INK)
d = ImageDraw.Draw(img, "RGBA")
# ---- left (alive): open eye, raised brow, big grin
ex, ey = cx - 210, cy - 40
d.ellipse((ex - 34, ey - 42, ex + 34, ey + 42), fill=INK)
d.ellipse((ex - 12, ey - 26, ex + 8, ey - 6), fill=(255, 255, 255))
stroke(d, [(ex - 90, ey - 130), (ex, ey - 160), (ex + 80, ey - 140)], 26)
# nose (a hook on the living side)
stroke(d, [(cx - 70, cy - 10), (cx - 115, cy + 60), (cx - 60, cy + 75)], 20)
# grin: a white D shape on the left half
gpts = [(cx - 330, cy + 150), (cx - 10, cy + 150), (cx - 10, cy + 240), (cx - 120, cy + 320), (cx - 260, cy + 280)]
blob(d, gpts, (255, 255, 255), 22)
stroke(d, [(cx - 310, cy + 195), (cx - 10, cy + 195)], 8)
# ---- right (dead): closed eye, droopy brow, flat mouth
ex, ey = cx + 210, cy - 20
stroke(d, [(ex - 70, ey), (ex, ey + 30), (ex + 70, ey)], 22)
stroke(d, [(ex - 80, ey - 110), (ex + 90, ey - 90)], 26)
stroke(d, [(cx + 20, cy + 230), (cx + 150, cy + 240), (cx + 280, cy + 215)], 22)

# ---------------------------------------------------------------- flies
def fly(d, x, y, s, seed):
    rr = random.Random(seed)
    tilt = rr.uniform(-30, 30)
    for side in (-1, 1):
        wing = Image.new("RGBA", (int(120 * s), int(80 * s)), (0, 0, 0, 0))
        dw = ImageDraw.Draw(wing)
        dw.ellipse((4, 4, wing.width - 4, wing.height - 4), fill=(225, 240, 255, 190), outline=INK, width=int(5 * s))
        wing = wing.rotate(side * 35 + tilt, expand=True)
        img.paste(wing, (int(x + side * 45 * s - wing.width / 2), int(y - 55 * s - wing.height / 2)), wing)
    d.ellipse((x - 55 * s, y - 38 * s, x + 55 * s, y + 38 * s), fill=(59, 74, 92), outline=INK, width=int(8 * s))
    d.ellipse((x + 30 * s, y - 30 * s, x + 70 * s, y + 10 * s), fill=(200, 69, 58), outline=INK, width=int(5 * s))
    for k in range(3):
        stroke(d, [(x - 30 * s + k * 28 * s, y + 30 * s), (x - 40 * s + k * 28 * s, y + 70 * s)], 6 * s)
for i, (fx, fy, fs) in enumerate(((cx + 520, cy - 380, 1.1), (cx + 600, cy + 40, 0.9), (cx + 380, cy - 560, 0.8), (cx + 560, cy + 330, 1.0), (cx + 760, cy - 180, 0.75))):
    fly(ImageDraw.Draw(img), fx, fy, fs, i)
    # little buzz lines
    dd = ImageDraw.Draw(img)
    for k in range(2):
        dd.arc((fx - 110 - k * 30, fy - 60 - k * 30, fx - 40 + k * 30, fy + 10 + k * 30), 120, 220, fill=(200, 230, 200), width=6)

# ---------------------------------------------------------------- labels
d = ImageDraw.Draw(img)
def label(text, x, y, size, fill, bg=None, anchor="mm"):
    f = ImageFont.truetype(FONT, size)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x + 10, y + 14), text, font=f, fill=(0, 0, 0, 170), anchor=anchor, stroke_width=22, stroke_fill=(0, 0, 0, 170))
    img.paste(sh.filter(ImageFilter.GaussianBlur(10)), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(img).text((x, y), text, font=f, fill=fill, anchor=anchor, stroke_width=20, stroke_fill=INK)
label("DAY 0", W * 0.17, H * 0.14, 200, (255, 255, 255))
label("DAY 30", W * 0.83, H * 0.14, 200, (255, 210, 63))

# ---------------------------------------------------------------- paper grain
a = np.asarray(img).astype(float)
r = np.random.default_rng(3)
grain = r.normal(1.0, 0.035, (H // 2, W // 2))
grain = np.kron(grain, np.ones((2, 2)))[:, :, None]
vig = 1 - 0.25 * (((np.arange(W)[None, :] / W - 0.5) ** 2 + (np.arange(H)[:, None] / H - 0.5) ** 2) * 2)[:, :, None]
a = np.clip(a * grain * vig, 0, 255).astype(np.uint8)
out = Image.fromarray(a).resize((1280, 720), Image.LANCZOS)
out.save("/tmp/pythumb/split_face.png")
print("ok")
