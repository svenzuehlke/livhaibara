"""Favicon and OG image proposals for the Liv Haibara site. Writes into brand/."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

F = "/tmp/brand/"  # fonts converted from fonts/*.woff2
OUT = os.path.join(os.path.dirname(__file__), "..", "brand"); os.makedirs(OUT, exist_ok=True)
ROOT = os.path.join(os.path.dirname(__file__), "..")
RED, INK, BG, WHITE = (186, 11, 47), (22, 18, 19), (235, 230, 225), (247, 243, 240)
font = lambda n, s: ImageFont.truetype(F + n + ".ttf", s)
KANTOR, YUJI, INTER, INTER4 = "Kantor", "YujiBoku-haibara", "inter-tight-latin-500-normal", "inter-tight-latin-400-normal"

def centered(d, xy, txt, f, fill, anchor="mm"): d.text(xy, txt, font=f, fill=fill, anchor=anchor)

def rounded(size, r, fill):
    m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size - 1, size - 1], r, fill=255)
    im = Image.new("RGBA", (size, size), fill + (255,)); im.putalpha(m); return im

S = 512
# ---- favicon A: just the red seal dot
a = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(a).ellipse([40, 40, S - 40, S - 40], fill=RED + (255,))
# ---- favicon B: ハ on warm light, red dot top right (the logo, reduced to its first sign)
b = rounded(S, 112, INK); d = ImageDraw.Draw(b)  # white sign on black, drawn bigger and with a stroke so it holds up at 16 px
d.text((S * .46, S * .50), "ハ", font=font(YUJI, 470), fill=WHITE, anchor="mm", stroke_width=14, stroke_fill=WHITE); d.ellipse([S * .75, S * .12, S * .90, S * .27], fill=RED)
# ---- favicon C: L in Kantor, white on ink, red dot
c = rounded(S, 112, INK); d = ImageDraw.Draw(c)
centered(d, (S * .46, S * .54), "L", font(KANTOR, 400), WHITE); d.ellipse([S * .66, S * .62, S * .80, S * .76], fill=RED)
for n, im in zip("abc", (a, b, c)):
    im.save(f"{OUT}/favicon-{n}.png")
    im.resize((180, 180), Image.LANCZOS).save(f"{OUT}/favicon-{n}-180.png")
    im.save(f"{OUT}/favicon-{n}.ico", sizes=[(16, 16), (32, 32), (48, 48)])

# ---- OG images, 1200 x 630
W, H = 1200, 630
def cover(path, w, h, focus=(.5, .4)):
    im = Image.open(path).convert("RGB"); return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=focus)

def mark(d, x, y, s, fill):  # ハイバラ + red dot
    f = font(YUJI, s); d.text((x, y), "ハイバラ", font=f, fill=fill)
    bb = d.textbbox((x, y), "ハイバラ", font=f); r = s * .1; d.ellipse([bb[2] + s * .04, bb[1] - r * .2, bb[2] + s * .04 + 2 * r, bb[1] + r * 1.8], fill=RED)

# A: the header — film still, name big on the left
og = cover(f"{ROOT}/video/header.jpg", W, H, (.5, .35)).convert("RGBA")
grad = Image.new("L", (W, 1)); grad.putdata([int(235 * max(0, 1 - x / (W * .62)) ** 1.2) for x in range(W)])
og.alpha_composite(Image.merge("RGBA", [Image.new("L", (W, H), 0)] * 3 + [grad.resize((W, H))]))
d = ImageDraw.Draw(og); mark(d, 60, 44, 54, WHITE)
d.rectangle([62, 236, 190, 240], fill=RED)
d.text((58, 258), "LIV", font=font(KANTOR, 118), fill=WHITE); d.text((58, 372), "HAIBARA", font=font(KANTOR, 118), fill=WHITE)
d.text((62, 540), "AI-generated artist · debut album lost youth", font=font(INTER4, 26), fill=(240, 232, 236))
og.convert("RGB").save(f"{OUT}/og-a.jpg", quality=88)

# B: light studio — warm grey page, a portrait card on the right, quiet type on the left
og = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(og)
ph = cover(f"{ROOT}/img/m-window.jpg", 420, 530, (.5, .3)); msk = Image.new("L", ph.size, 0); ImageDraw.Draw(msk).rounded_rectangle([0, 0, *ph.size], 22, fill=255)
og.paste(ph, (W - 420 - 60, 50), msk)
mark(d, 60, 56, 50, INK)
d.text((58, 230), "Liv", font=font(KANTOR, 120), fill=INK); d.text((58, 340), "Haibara", font=font(KANTOR, 120), fill=INK)
d.text((62, 488), "Virtual artist. Debut album", font=font(INTER4, 28), fill=(90, 80, 84))
d.text((62, 524), "lost youth is on its way.", font=font(INTER4, 28), fill=RED)
og.save(f"{OUT}/og-b.jpg", quality=88)

# C: red — like the marquee band, the logo huge, one line under it
og = Image.new("RGB", (W, H), RED); d = ImageDraw.Draw(og)
f = font(YUJI, 210); bb = d.textbbox((0, 0), "ハイバラ", font=f); tw = bb[2] - bb[0] + 60
x = (W - tw) / 2 - bb[0]; d.text((x, 120), "ハイバラ", font=f, fill=WHITE)
bb2 = d.textbbox((x, 120), "ハイバラ", font=f); d.ellipse([bb2[2] + 12, bb2[1] - 6, bb2[2] + 54, bb2[1] + 36], fill=INK)
centered(d, (W / 2, 500), "LIV HAIBARA", font(KANTOR, 74), WHITE)
centered(d, (W / 2, 565), "debut album lost youth", font(INTER4, 26), (255, 220, 226))
og.save(f"{OUT}/og-c.jpg", quality=88)

# overview sheet
sheet = Image.new("RGB", (1240, 980), (245, 242, 238)); d = ImageDraw.Draw(sheet); lab = font(INTER, 22)
for k, n in enumerate("abc"):
    x = 40 + k * 400; im = Image.open(f"{OUT}/favicon-{n}.png").convert("RGBA")
    big = im.resize((150, 150), Image.LANCZOS); sheet.paste(big, (x, 60), big)
    for j, s in enumerate((32, 16)):
        sm = im.resize((s, s), Image.LANCZOS); sheet.paste(sm, (x + 180 + j * 50, 60 + 150 - s), sm)
    d.text((x, 20), f"Favicon {n.upper()}", font=lab, fill=INK)
for k, n in enumerate("abc"):
    im = Image.open(f"{OUT}/og-{n}.jpg").resize((600, 315), Image.LANCZOS); x, y = 20 + (k % 2) * 620, 260 + (k // 2) * 360
    d.text((x, y), f"OG image {n.upper()}", font=lab, fill=INK); sheet.paste(im, (x, y + 34))
sheet.save(f"{OUT}/overview.png")
print("ok")
