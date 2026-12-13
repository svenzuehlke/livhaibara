"""Cut scene props for the Orbit page out of the diorama layers.
Wall pieces (moon, angel, crack, headland) are turned into RGBA that reads like it is printed on the light studio wall;
floor props (grass, umbrella, pillars, hydrant, rocks) keep their own colour with soft bottoms."""
import sys, os, numpy as np, cv2
from PIL import Image

D = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
S = 4.25  # sheet px -> image px
BG = np.array([226, 221, 216], np.float32)  # page background behind the scenes

def load(n, rgba=False):
    im = Image.open(os.path.join(D, n)).convert("RGBA" if rgba else "RGB")
    return np.asarray(im).astype(np.float32)

def box(b): return [int(v * S) for v in b]

def save(a, name, maxw=None):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    if maxw and im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    bb = im.getbbox()
    if bb: im = im.crop(bb)
    im.save(os.path.join(OUT, name + ".webp"), quality=86, method=6)
    print(name, im.size)

def wallprint(rgb, close=61, gain=1.0, tint=None, desat=0.0, floor=0.0):
    """multiply-style layer: how much darker than the local wall each pixel is, as colour+alpha over BG"""
    g = rgb.mean(2)
    wall = cv2.dilate(g, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close, close)))
    wall = cv2.GaussianBlur(wall, (0, 0), close / 3)
    m = np.clip(rgb / np.maximum(wall, 1)[..., None], 0, 1)  # per-channel multiply factor
    if desat: m = m * (1 - desat) + m.mean(2, keepdims=True) * desat
    if tint is not None: m = 1 - (1 - m) * np.array(tint, np.float32)
    m = 1 - (1 - m) * gain
    a = np.clip(1 - m.min(2), 0, 1)  # darkest channel sets coverage
    if floor:  # drop the faint wall texture, keep the marks
        a2 = np.clip((a - floor) / (1 - floor), 0, 1); m = 1 - (1 - m) * (a2 / np.maximum(a, 1e-3))[..., None]; a = a2
    c = BG * (m - (1 - a[..., None])) / np.maximum(a[..., None], 1e-3)
    return np.dstack([np.clip(c, 0, 255), a * 255])

def mound(a, cy=.72, ry=.72, feather=.25, bottom=.18):
    """soft oval footprint so a cut-out piece of a scene reads as an object, not a rectangle"""
    h, w = a.shape[:2]; y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    r = np.sqrt(((x - .5) / .5) ** 2 + ((y - cy) / ry) ** 2)
    k = np.clip((1 - r) / feather, 0, 1) ** 1.4 * np.clip((1 - y) / bottom, 0, 1) ** 1.2
    a[..., 3] *= k; return a

def fade(a, top=0, bottom=0, left=0, right=0, radial=None):
    h, w = a.shape[:2]; y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    k = np.ones((h, w), np.float32)
    if top: k *= np.clip(y / top, 0, 1) ** 1.5
    if bottom: k *= np.clip((1 - y) / bottom, 0, 1) ** 1.5
    if left: k *= np.clip(x / left, 0, 1) ** 1.5
    if right: k *= np.clip((1 - x) / right, 0, 1) ** 1.5
    if radial:
        r = np.sqrt(((x - .5) / .5) ** 2 + ((y - .5) / .5) ** 2)
        k *= np.clip((1 - r) / radial, 0, 1) ** 1.6
    a[..., 3] *= k; return a

# ---------- halfmoon: moon on the wall, grass tufts on the floor
back = load("halfmoon back.png")
x0, y0, x1, y1 = box((285, 55, 360, 125)); moon = back[y0:y1, x0:x1]
g = moon.mean(2); sky = np.median(np.concatenate([g[:8].ravel(), g[-8:].ravel()]))
a = np.clip((g - sky - 30) / 45, 0, 1); a = cv2.GaussianBlur(a, (0, 0), 1.0)
col = np.clip((moon - sky * .45) * 1.2, 0, 255); col = col * .7 + col.mean(2, keepdims=True) * .3
col = col * .8 + np.array([250, 244, 232]) * .2  # warm it so it sits on the studio wall
lum = np.dstack([col, a * 255]); save(fade(lum, bottom=.3), "halfmoon-moon", 700)

front = load("half moon front.png", True)
H, W = front.shape[:2]
# only the fringe: stems and flowers against the sky, the dense dark meadow below fades out into the floor
for i, (xa, xb) in enumerate([(0, 380), (420, 760), (900, 1240), (1560, 1900), (1980, 2330), (2380, 2720)]):
    t = front[int(H * .3):int(H * .74), xa:xb].copy()
    h, w = t.shape[:2]; y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    k = np.clip((1 - y) / .45, 0, 1) ** 1.3  # fade the dense bottom
    k = k * np.clip(1 - np.abs(x - .5) * 2, 0, 1) ** .6  # thin out to the sides
    t[..., 3] *= k; save(t, f"halfmoon-grass-{i}", 420)

# ---------- ashes: angel explosion on the wall, umbrella on the floor
back = load("ashes back.png")
x0, y0, x1, y1 = box((300, 55, 580, 265)); ang = wallprint(back[y0:y1, x0:x1], close=71, gain=1.1, desat=1, floor=.1)
save(fade(ang, top=.12, bottom=.1, left=.1, right=.1), "ashes-angel", 1400)
mid = load("ashes middle.png", True)
x0, y0, x1, y1 = box((40, 160, 350, 330)); save(mid[y0:y1, x0:x1], "ashes-umbrella", 1100)

# ---------- low battery: pillars built from the fluted column, hydrant + cable on the floor (cut later with rembg)
mid = load("low battery middle.png", True)
cx0, cx1 = 1758, 2120
shaft = mid[612:1190, cx0:cx1]; base = mid[1190:1372, cx0:cx1]
shaft = cv2.resize(shaft, (shaft.shape[1], shaft.shape[0] * 3), interpolation=cv2.INTER_CUBIC)
pil = np.concatenate([shaft, base], 0); pil = fade(pil, top=.55)
pil[..., :3] = pil[..., :3] * .9 + 255 * .1 * 0  # keep colour
save(pil, "low-battery-pillar", 360)
back = load("low battery back.png")
for n, b in {"hydrant": (80, 248, 112, 316), "cable": (150, 298, 215, 320)}.items():
    x0, y0, x1, y1 = box(b); Image.fromarray(back[y0:y1, x0:x1].astype(np.uint8)).save(f"/tmp/cs/raw-{n}.png")

# ---------- kintsugi: only the gold of the crack, on the wall
back = load("kintsugi bacl.png")
x0, y0, x1, y1 = box((150, 0, 480, 300)); k = back[y0:y1, x0:x1]
hsv = cv2.cvtColor(k.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
gold = np.clip((hsv[..., 1] - 70) / 70, 0, 1) * ((hsv[..., 0] > 8) & (hsv[..., 0] < 35))
gold = cv2.GaussianBlur(gold.astype(np.float32), (0, 0), .7)
col = np.clip(k * 1.05, 0, 255)
cr = np.dstack([col, gold * 255]); save(fade(cr, top=.08, bottom=.15, left=.2, right=.2, radial=.35), "kintsugi-crack", 1300)

# ---------- beyond: headland + lighthouse as a pale print on the wall, rock island with spray on the floor
back = load("beyond back.png")
x0, y0, x1, y1 = box((0, 95, 470, 200)); hl = back[y0:y1, x0:x1]
p = wallprint(hl, close=121, gain=1.2, desat=.85, tint=(1.0, .95, .9), floor=.1)
save(fade(p, top=.25, bottom=.35, right=.35, left=.05), "beyond-headland", 1500)
mid = load("beyond middle.png", True)
rng = np.random.default_rng(7)
def blob(h, w, cy, ry, seed):
    """irregular rock outline: a noisy oval, flattened at the bottom where it sits on the floor"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x /= w; y /= h
    ang = np.arctan2((y - cy) / ry, (x - .5) / .5); d = np.sqrt(((x - .5) / .5) ** 2 + ((y - cy) / ry) ** 2)
    rad = .95 + sum(r.uniform(.006, .022) * np.sin(k * ang + r.uniform(0, 6.28)) for k in (3, 5, 8, 13, 19))
    m = np.clip((rad - d) / .03, 0, 1); m *= np.clip((.97 - y) / .03, 0, 1); return m
for i, b in enumerate([(150, 120, 330, 330), (330, 125, 540, 330)]):
    x0, y0, x1, y1 = box(b); r = mid[y0:y1, x0:x1].copy(); h, w = r.shape[:2]
    m = blob(h, w, .66, .42, i + 3); yy = np.linspace(0, 1, h)[:, None]
    spray = np.clip((.5 - yy) / .2, 0, 1) * np.clip(1 - np.abs(np.linspace(-1, 1, w))[None, :] ** 2, 0, 1)  # keep the splash above the rock
    r[..., 3] *= np.maximum(m, spray); save(r, f"beyond-rock-{i}", 800)
