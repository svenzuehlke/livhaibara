"""Cut the Higgsfield prop sheets (props/*.png) into the scene pieces for the Orbit page (orbit/scn/*.webp).
usage: python3 props.py <props dir> <out dir>"""
import sys, os, numpy as np, cv2
from PIL import Image
from rembg import remove, new_session

D, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
K = 2720 / 2576  # boxes below are measured on the 2576px preview
SES = new_session("isnet-general-use")

def load(n): return np.asarray(Image.open(os.path.join(D, n)).convert("RGB")).astype(np.float32)
def bx(b): return [int(v * K) for v in b]
def crop(a, b): x0, y0, x1, y1 = bx(b); return a[y0:y1, x0:x1].copy()

def save(rgba, name, maxw=900):
    im = Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), "RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    if bb: im = im.crop(bb)
    if im.width > maxw: im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, name + ".webp"), quality=88, method=6); print(name, im.size)

def cut(rgb):
    """rembg alpha for a solid object"""
    o = remove(Image.fromarray(rgb.astype(np.uint8)), session=SES)
    return np.asarray(o).astype(np.float32)[..., 3] / 255

def bottom_fade(a, f):
    h = a.shape[0]; y = np.linspace(0, 1, h)[:, None]; a[..., 3] *= np.clip((1 - y) / f, 0, 1) ** 1.3; return a

def ink(rgb, white=None, floor=.04):
    """dark marks on a white sheet -> colour + alpha (like printing them on the wall)"""
    w = white if white is not None else cv2.GaussianBlur(cv2.dilate(rgb.mean(2), np.ones((41, 41))), (0, 0), 20)
    m = np.clip(rgb / np.maximum(w, 1)[..., None], 0, 1)
    a = np.clip(1 - m.min(2), 0, 1); a = np.clip((a - floor) / (1 - floor), 0, 1)
    c = np.clip(rgb - (1 - a[..., None]) * w[..., None], 0, 255) / np.maximum(a[..., None], 1e-3)
    return np.dstack([np.clip(c, 0, 255), a * 255])

# ---------- kintsugi: gold only
k = np.asarray(Image.open(os.path.join(D, "kintsugi.png")).convert("RGB")).astype(np.float32)
hsv = cv2.cvtColor(k.astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
g = np.clip((hsv[..., 1] - 28) / 70, 0, 1)  # the sheet is white, everything with colour is gold
g = cv2.GaussianBlur(g, (0, 0), .6)
save(np.dstack([k, g * 255])[:, int(780 * K):int(2420 * K)], "kintsugi-crack", 1400)

# ---------- ashes: umbrella (solid, rembg) + angel (ink on white)
a = load("ashes.png")
u = crop(a, (125, 455, 1075, 1100)); save(np.dstack([u, cut(u) * 255]), "ashes-umbrella", 900)
ang = crop(a, (1030, 70, 2570, 1440)); save(bottom_fade(ink(ang), .08), "ashes-angel", 1400)

# ---------- halfmoon: five bunches (soil hidden by a bottom fade), the moon
h = load("halfmoon.png")
for i, b in enumerate([(105, 215, 545, 1335), (555, 85, 1065, 1345), (1085, 325, 1615, 1325), (1635, 295, 1965, 1325), (1955, 615, 2495, 1315)]):
    c = crop(h, b); al = cut(c); save(bottom_fade(np.dstack([c, al * 255]), .2), f"halfmoon-grass-{i}", 520)
m = crop(h, (2050, 105, 2400, 450)); lum = m.mean(2)
ma = cv2.erode(cut(m), np.ones((7, 7))) * np.clip((lum - 75) / 60, 0, 1)  # the night side melts into the wall, so it reads as a half moon
save(np.dstack([np.clip(m * 1.08 + 8, 0, 255), ma * 255]), "halfmoon-moon", 420)

# ---------- low battery: three pillars, hydrant, cable reel, papers
l = load("low-battery.png")
for n, b in {"pillar-0": (665, 140, 1065, 1120), "pillar-1": (1125, 110, 1520, 1120), "pillar-2": (1605, 195, 2000, 1110),
             "hydrant": (325, 775, 625, 1355), "reel": (755, 1125, 1385, 1390), "papers": (1485, 1150, 2275, 1395)}.items():
    c = crop(l, b); save(np.dstack([c, cut(c) * 255]), "low-battery-" + n, 700)

# ---------- beyond: rocks with spray (rembg for the rock, brightness for the spray), headland
bb = load("beyond.png")
for i, b in enumerate([(100, 240, 965, 1170), (1085, 470, 1730, 1165), (1855, 940, 2480, 1160)]):
    c = crop(bb, b); rock = cut(c)
    bgc = np.median(np.concatenate([c[:, :20].reshape(-1, 3), c[:, -20:].reshape(-1, 3)]), 0)  # sheet grey at this height
    lift = np.clip((c.mean(2) - bgc.mean() - 10) / (250 - bgc.mean()), 0, 1)  # white spray and drops
    al = np.maximum(rock, lift)
    spray = np.clip(bgc + (c - bgc) / np.maximum(al[..., None], 1e-3), 0, 255) * np.array([.6, .67, .75])  # a cool grey so it reads on the light wall
    col = np.where(rock[..., None] > .5, c, spray)
    save(np.dstack([col, al * 255]), f"beyond-rock-{i}", 800)
hl = crop(bb, (1540, 200, 2576, 425)); bgr = np.median(hl[:30].reshape(-1, 3), 0)
dark = np.clip((bgr.mean() - hl.mean(2) - 6) / 70, 0, 1)  # the land: darker than the sheet
lite = np.clip((hl.mean(2) - bgr.mean() - 12) / 80, 0, 1)  # the lighthouse: lighter
al = np.maximum(dark, lite); col = np.where(lite[..., None] > dark[..., None], np.full_like(hl, 250), hl * .9)
r = np.dstack([col, al * 255]); w = r.shape[1]; r[..., 3] *= np.clip(np.linspace(0, 1, w)[None, :] / .08, 0, 1) * np.clip((1 - np.linspace(0, 1, w))[None, :] / .2, 0, 1)
save(r, "beyond-headland", 1300)
