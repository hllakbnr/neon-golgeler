# Ninjago adası taslak haritası v3 (özgün çizim): tek büyük ada = yin-yang'ın aydınlık yarısı.
# Karanlık yarı (Karanlık Ada) ileride ek paket olarak batıdaki koya oturacak; haritada kesik çizgiyle gösterilir.
# python3 ninjago_harita3.py <çıktı.png>
import sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

W, H = 2200, 2200
R = 930.0                     # yin-yang dairesi yarıçapı (px) ≈ 5 km
CX, CY = 1040.0, 1100.0
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
X = (xx - CX) / R; Y = (yy - CY) / R


def fbm(octaves, base, seed):
    r = np.random.default_rng(seed); out = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.random((n + 3, n + 3)).astype(np.float32)
        z = ndimage.zoom(g, H / n, order=3)[:H, :W]
        out += z * amp; tot += amp; amp *= 0.5
    return out / tot


N1 = fbm(6, 3, 1); N2 = fbm(5, 7, 2); N3 = fbm(4, 14, 3); N4 = fbm(3, 40, 4)
wob = (N1 - 0.5) * 0.12 + (N3 - 0.5) * 0.05 + (N4 - 0.5) * 0.02
rr = np.hypot(X, Y)
d_top = np.hypot(X, Y + 0.5); d_bot = np.hypot(X + 0.08, Y - 0.56); RB = 0.40
# aydınlık yarı: doğu yarım daire ∪ üst küçük daire − alt küçük daire (kanal payı ile)
gap = 0.035
f_big = (0.97 + wob) - rr                       # dış kıyı
f_half = np.minimum(X - gap + wob * 0.6, 9)     # doğu yarısı
f_top = (0.5 + gap * -1 + wob * 0.6) - d_top    # üst küçük daire (baş)
f_bot = d_bot - (RB + gap + wob * 0.6)         # alt küçük daire oyuğu (koy)
f = np.minimum(f_big, np.minimum(np.maximum(f_half, f_top), f_bot))
land = f > 0
# karanlık yarı (yalnız hayalet çizgi)
g_half = np.minimum(np.minimum(0.97 - rr, np.maximum(-X - gap, (RB - gap) - d_bot)), d_top - (0.5 + gap))
ghost = g_half > 0


def blob(cx, cy, r, sharp=2.0):
    return np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (r * r) * sharp)


dist_sea = ndimage.distance_transform_edt(land) / R
h = np.clip(dist_sea * 4.0, 0, 0.35) + (N1 - 0.5) * 0.25 + (N2 - 0.5) * 0.12
ridge = 1 - np.abs(N3 * 2 - 1)
mtn = (blob(0.50, -0.82, 0.16) * 1.4 + blob(0.30, -0.90, 0.10) * 0.9 + blob(0.80, -0.45, 0.10) * 0.9 +
       blob(0.62, 0.60, 0.13) * 1.4 + blob(0.74, 0.70, 0.09) * 1.0 + blob(0.45, -0.30, 0.08) * 0.6)
h = h + mtn * (0.6 + ridge * 0.6) + blob(0.62, 0.28, 0.035) * 1.0
eye = blob(0.0, -0.5, 0.11, 3.0)
h = h - eye * 0.25
h = np.where(land, h, -0.2)

desert = np.clip((blob(0.12, -0.45, 0.24) + blob(-0.10, -0.58, 0.10) + blob(-0.30, -0.15, 0.10)) * 1.7, 0, 1) * land
snow = (np.clip((-Y - 0.72) * 4, 0, 1) + np.clip((h - 1.05) * 3, 0, 1)) * land
jungle = np.clip(blob(0.62, -0.12, 0.15) * 1.4, 0, 1) * land
swamp = blob(0.92, 0.06, 0.09) * land
forest = np.clip(blob(0.60, 0.30, 0.14) * 1.3, 0, 1) * land
birch = blob(-0.22, -0.82, 0.13) * land


def col(*c): return np.array(c, np.float32) / 255.0
img = np.zeros((H, W, 3), np.float32)
depth = np.clip(ndimage.distance_transform_edt(~land) / 220, 0, 1)
img[:] = col(70, 205, 220) * (1 - depth[..., None]) + col(25, 95, 165) * depth[..., None]
g = col(112, 188, 74) * (0.85 + 0.3 * N2[..., None]) * (1 - 0.12 * N3[..., None])
for m, c in ((desert, col(228, 188, 118)), (jungle, col(40, 128, 62)), (swamp, col(90, 118, 74)), (forest, col(60, 150, 70))):
    g = g * (1 - m[..., None]) + c * m[..., None]
sn = np.clip(snow + birch * 0.7, 0, 1)[..., None]
g = g * (1 - sn) + col(238, 244, 250) * sn
rock = (np.clip((h - 0.85) * 2.2, 0, 1) * (1 - np.clip(snow, 0, 1)))[..., None]
g = g * (1 - rock) + col(150, 138, 124) * rock
gold = (blob(0.80, -0.45, 0.10) * land)[..., None].clip(0, 1)
g = g * (1 - gold * 0.6) + col(232, 182, 62) * gold * 0.6
# yin-yang gözü: kumun ortasında koyu çöküntü (Ouroboros)
e = np.clip((eye - 0.35) * 3, 0, 1)[..., None]
g = g * (1 - e * 0.8) + col(52, 42, 46) * e * 0.8
beach = land & (ndimage.distance_transform_edt(land) < 7)
img = np.where(land[..., None], g, img)
img[beach] = col(240, 222, 165)
foam = (~land) & (ndimage.distance_transform_edt(~land) < 5)
img[foam] = img[foam] * 0.4 + col(235, 250, 252) * 0.6
gy, gx = np.gradient(ndimage.gaussian_filter(h, 2.0))
shade = np.clip(1.0 + (-gx * 0.7 - gy * 0.7) * 60, 0.55, 1.35)
img = np.where(land[..., None], img * shade[..., None], img)
rp = blob(0.44, 0.64, 0.07, 1.5) * land
rings = (np.sin(np.hypot(X - 0.62, Y - 0.60) * 380) > 0.5) & (rp > 0.4)
img[rings] = img[rings] * 0.55 + col(150, 215, 120) * 0.45
# hayalet karanlık yarı: koyu taramalı
gh = ghost & ~land
hat = gh & (((xx + yy) % 26) < 2)
img[gh] = img[gh] * 0.82 + col(40, 30, 60) * 0.18
img[hat] = img[hat] * 0.6 + col(30, 20, 50) * 0.4
edge = ghost & (ndimage.binary_dilation(~ghost, iterations=3))
dash = edge & (((xx // 18 + yy // 18) % 2) == 0)
img[dash] = col(230, 220, 255)
if os.environ.get("NG_EXPORT"):
    od = os.environ["NG_EXPORT"]; os.makedirs(od, exist_ok=True)
    base = np.clip(dist_sea * 4.0, 0, 0.30) + (N1 - 0.5) * 0.18 + (N2 - 0.5) * 0.08
    mmask = np.clip(ndimage.gaussian_filter((mtn > 0.18).astype(np.float32), 14) * 1.6, 0, 1)
    rd = np.clip(1 - np.abs(fbm(6, 9, 11) * 2 - 1), 0, 1) ** 2.2
    rd2 = np.clip(1 - np.abs(fbm(5, 22, 12) * 2 - 1), 0, 1) ** 2
    rng_h = mmask * (rd * 1.5 + rd2 * 0.35) * (0.6 + 0.6 * np.clip(mtn, 0, 1.2))
    hills = np.clip(1 - np.abs(fbm(5, 16, 13) * 2 - 1), 0, 1) ** 2 * 0.12
    det = base + rng_h + hills - h + blob(0.62, 0.28, 0.035) * 0.9 - eye * 0.25 + (fbm(5, 40, 9) - 0.5) * 0.04
    seafloor = -0.02 - np.clip(ndimage.distance_transform_edt(~land) / 260.0, 0, 1) * 0.5
    hh = np.where(land, np.maximum(h + det, 0.012), seafloor)
    hh = ndimage.gaussian_filter(hh, 1.0)
    lo, hi = -0.6, 2.4
    Image.fromarray(((np.clip(hh, lo, hi) - lo) / (hi - lo) * 65535).astype(np.uint16)).save(od + "/height.png")
    alb = np.where(land[..., None], g, col(214, 200, 150) * (1 - depth[..., None]) + col(40, 110, 120) * depth[..., None])
    alb[beach] = col(240, 222, 165)
    Image.fromarray((np.clip(alb, 0, 1) * 255).astype(np.uint8)).save(od + "/albedo.png")
    r_ = np.random.default_rng(5); pts = []
    dens = [(np.clip(birch * 1.4, 0, 1) * 0.020, 1), (jungle * 0.030, 2), (forest * 0.026, 0),
            (np.clip(1 - desert - snow - jungle - forest - birch, 0, 1) * 0.0 * (h < 0.9), 3)]
    for m, kind in dens:
        mm = np.where(land & ~beach, m, 0)
        ys, xs = np.nonzero(r_.random((H, W)) < mm)
        for yv, xv in zip(ys, xs):
            pts.append([float(xv), float(yv), kind])
    import json
    json.dump({"W": W, "H": H, "lo": lo, "hi": hi, "trees": pts}, open(od + "/trees.json", "w"))
    print("export", len(pts), "ağaç"); sys.exit(0)
out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
d = ImageDraw.Draw(out, "RGBA")
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "_h.py"), encoding="utf-8").read())
P = lambda x, y: (CX + x * R, CY + y * R)

trees(*P(-0.22, -0.82), 0.13 * R, 220, (210, 225, 215, 255), (250, 255, 250, 255), 6, 3)   # Huş
trees(*P(0.62, -0.12), 0.15 * R, 260, (30, 120, 55, 255), (70, 170, 80, 255), 8, 2)       # İlkel Göz
trees(*P(0.60, 0.30), 0.14 * R, 220, (40, 140, 60, 255), (90, 190, 90, 255), 8, 4)        # Huzur
trees(*P(0.50, 0.86), 0.08 * R, 90, (60, 150, 70, 255), (110, 200, 100, 255), 7, 6)
trees(*P(0.85, 0.30), 0.10 * R, 90, (60, 150, 70, 255), (110, 200, 100, 255), 7, 7)

city(*P(-0.40, -0.58))
pyramid(*P(-0.30, -0.14))
d.ellipse((*[v - 26 for v in P(0.0, -0.5)], *[v + 26 for v in P(0.0, -0.5)]), outline=(255, 160, 90, 255), width=4)
falls(*P(0.62, -0.12))
tower(*P(0.50, -0.86), (230, 236, 245), (180, 190, 210))
d.ellipse((*[v - 70 for v in P(0.42, -1.02)], *[v + 70 for v in P(0.42, -1.02)]), fill=(255, 255, 255, 150))     # Bulut Krallığı
pagoda(*P(0.80, -0.45), (232, 182, 62), (150, 100, 20), 2, 0.8)
pagoda(*P(-0.20, -0.86), (200, 220, 240), (90, 110, 140), 1, 0.8)        # Dr. Julien
pagoda(*P(0.28, -0.66), (120, 110, 130), (60, 50, 70), 2, 0.8)           # Airjitzu Tapınağı (perili)
houses(*P(0.93, 0.06), 9, (90, 70, 60), 5, (120, 100, 80))              # Stiix
volcano(*P(0.62, 0.28)); torii(*P(0.55, 0.36), (230, 120, 40))
pagoda(*P(0.62, 0.58), s=1.15); torii(*P(0.50, 0.64))
houses(*P(0.78, 0.76), 7, (60, 170, 180), 3)                            # Jamanakai
houses(*P(0.40, 0.30), 6, (190, 70, 40), 4)                             # Ignacia
houses(*P(0.40, 0.90), 3, (60, 120, 70), 8, (200, 170, 120))            # Wu'nun çay çiftliği
tomb(*P(0.86, 0.44))
islet(*P(-0.62, -1.02), 30, (120, 120, 120)); tower(*P(-0.62, -1.02), (110, 110, 120), (50, 50, 60))   # Kryptarium
islet(*P(1.13, -0.28), 40, (40, 110, 55))                                                            # Kaplan Dul
islet(*P(1.06, 0.88), 34, (60, 40, 80)); pagoda(*P(1.06, 0.88), (120, 40, 140), (30, 20, 40), 2, 0.9)  # Chen
islet(*P(-0.72, -0.40), 22); tower(*P(-0.72, -0.40), (240, 240, 240), (220, 50, 40), (255, 240, 120, 90))  # Fener

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f1 = ImageFont.truetype(F, 30); f2 = ImageFont.truetype(F, 21); f3 = ImageFont.truetype(F, 38); fs = ImageFont.truetype(F, 17)


def L(x, y, t, f=f2, c=(255, 255, 255), dy=14):
    px, py = P(x, y); w = d.textlength(t, font=f)
    d.text((px - w / 2, py + dy), t, font=f, fill=c + (255,), stroke_width=4, stroke_fill=(25, 25, 40, 230))


L(-0.40, -0.58, "NİNJAGO ŞEHRİ", f1, dy=26)
L(-0.10, -0.36, "Çorak Topraklar", fs, (255, 230, 200), dy=0)
L(0.20, -0.42, "KUM DENİZİ", f2, (255, 240, 200), dy=0)
L(0.0, -0.5, "Ouroboros", fs, (255, 200, 150), dy=30)
L(-0.30, -0.14, "Aspheera'nın Piramidi", fs, (255, 225, 170), dy=14)
L(-0.22, -0.74, "Huş Ormanı", fs, (230, 245, 255), dy=0)
L(-0.20, -0.86, "Dr. Julien'in Atölyesi", ImageFont.truetype(F, 14), dy=6)
L(0.08, -0.96, "Buzul Çorakları", fs, (220, 240, 255), dy=0)
L(0.06, -0.75, "Çarpışma Kanyonu", fs, (255, 210, 190), dy=0)
L(0.50, -0.86, "Feryat Dağları", f2, (230, 240, 255), dy=6)
L(0.42, -1.02, "Bulut Krallığı", fs, (90, 110, 150), dy=-8)
L(0.28, -0.66, "Airjitzu Tapınağı", fs, (220, 210, 235), dy=6)
L(0.80, -0.45, "Altın Zirveler", f2, (255, 220, 100))
L(0.62, -0.12, "İlkel Göz", f2, (200, 255, 210), dy=18)
L(0.93, 0.06, "Stiix", f2, (230, 220, 180))
L(0.62, 0.28, "Ateş Tapınağı", fs, (255, 190, 120), dy=16)
L(0.78, 0.30, "Huzur Ormanı", fs, (200, 255, 200), dy=0)
L(0.40, 0.30, "Ignacia", f2, (255, 210, 180))
L(0.62, 0.58, "Spinjitzu Manastırı", f2, (255, 230, 120), dy=8)
L(0.80, 0.56, "Erişilmez Yükseklik Dağları", fs, (235, 235, 245), dy=0)
L(0.42, 0.70, "Pirinç Tarlaları", fs, (220, 255, 200), dy=0)
L(0.78, 0.76, "Jamanakai Köyü", f2)
L(0.40, 0.90, "Wu'nun Çay Çiftliği", fs, (230, 255, 220))
L(0.88, 0.44, "İlk Spinjitzu Ustası'nın Mezarı", fs, (220, 230, 255), dy=12)
L(-0.62, -1.02, "Kryptarium", fs, (220, 220, 230), dy=26)
L(1.13, -0.28, "Kaplan Dul Adası", fs, (210, 255, 200), dy=28)
L(1.06, 0.88, "Chen'in Adası", fs, (230, 200, 255), dy=28)
L(-0.72, -0.40, "Fener Adası", fs, dy=20)
L(-0.40, 0.20, "KARANLIK ADA", f3, (225, 210, 255), dy=0)
L(-0.40, 0.28, "(ileride ek paket)", f2, (225, 210, 255), dy=0)
L(0.62, -0.30, "NİNJAGO", f3, (255, 235, 160), dy=0)

d.text((40, 36), "NİNJAGO — Taslak harita v3", font=ImageFont.truetype(F, 50), fill=(255, 210, 60, 255), stroke_width=6, stroke_fill=(60, 20, 10, 255))
d.text((40, 100), "Tek büyük ada (yin-yang'ın aydınlık yarısı) · yaklaşık 7,5 × 10 km", font=f2, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(30, 30, 40, 230))
cx, cy = W - 150, H - 150
d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(255, 255, 255, 120), outline=(40, 40, 50, 255), width=3)
d.polygon([(cx, cy - 62), (cx - 14, cy), (cx + 14, cy)], fill=(200, 40, 40, 255)); d.polygon([(cx, cy + 62), (cx - 14, cy), (cx + 14, cy)], fill=(240, 240, 240, 255))
d.text((cx - 8, cy - 100), "K", font=f1, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(30, 30, 40, 255))
out = out.filter(ImageFilter.SMOOTH)
out.save(sys.argv[1]); print("ok")
