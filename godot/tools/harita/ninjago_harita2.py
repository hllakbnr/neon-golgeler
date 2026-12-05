# Ninjago dünyası taslak haritası v2 (özgün çizim, kıyılar koddan üretilir).
# Coğrafya: batıda hilal biçimli, parçalı kıyılı Karanlık Ada; doğuda yuvarlak Ninjago adası; arada Sonsuz Deniz.
# python3 ninjago_harita2.py <çıktı.png>
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

W, H = 2400, 1800
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def fbm(octaves, base, seed):
    r = np.random.default_rng(seed); out = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.random((n + 3, int(n * W / H) + 3)).astype(np.float32)
        z = ndimage.zoom(g, (H / n, H / n), order=3)[:H, :W]
        out += z * amp; tot += amp; amp *= 0.5
    return out / tot


N1 = fbm(6, 3, 1); N2 = fbm(5, 7, 2); N3 = fbm(4, 14, 3); N4 = fbm(3, 40, 4)

# ---- Karanlık Ada: doğuya açılan hilal (yay boyunca kalınlık), dişli fiyort kıyısı
acx, acy, arad = 1000.0, 920.0, 600.0
ang = np.arctan2(yy - acy, xx - acx)               # -pi..pi (y aşağı)
a_rel = np.where(ang < 0, ang + 2 * np.pi, ang)    # 0..2pi, batı = pi
t = (a_rel - np.pi) / (0.62 * np.pi)               # -1 (kuzey ucu) .. +1 (güney ucu)
dist_arc = np.abs(np.hypot(xx - acx, yy - acy) - arad)
thick = 215 * np.clip(1 - np.abs(t) ** 2.0, 0, 1) + 30
spikes = (N3 - 0.5) * 300 + (N4 - 0.5) * 220 + (N2 - 0.5) * 140
dark_f = thick - dist_arc + spikes
dark_f = np.where(np.abs(t) <= 1.15, dark_f, -999)
# kuzey ucunda adacık zinciri
for i, (cx, cy, r) in enumerate([(930, 240, 70), (1040, 220, 60), (1140, 235, 50), (1230, 260, 40), (1300, 290, 28)]):
    dark_f = np.maximum(dark_f, r - np.hypot(xx - cx, yy - cy) + (N3 - 0.5) * 120 + (N4 - 0.5) * 60)
dark = dark_f > 0

# ---- Ninjago: yuvarlak ada, batı kıyısında körfezler, güneybatıda adacıklar
ncx, ncy, nr = 1830.0, 930.0, 540.0
nf = nr - np.hypot((xx - ncx) * 1.0, (yy - ncy) * 1.08) + (N1 - 0.5) * 260 + (N2 - 0.5) * 140 + (N3 - 0.5) * 70
nf -= np.clip(150 - np.hypot(xx - 1300, yy - 1040), 0, None) * 0.9          # batı körfezi
nf -= np.clip(120 - np.hypot(xx - 1420, yy - 1380), 0, None) * 1.2          # güneybatı koyu
for (cx, cy, r) in [(1480, 1560, 45), (1600, 1600, 35), (1390, 1500, 28), (2180, 1420, 30)]:
    nf = np.maximum(nf, r - np.hypot(xx - cx, yy - cy) + (N3 - 0.5) * 60)
light = (nf > 0) & ~dark
land = dark | light

U = (xx - ncx) / nr; V = (yy - ncy) / nr            # Ninjago yerel birimi


def blob(cx, cy, r, sharp=2.0):
    return np.exp(-((U - cx) ** 2 + (V - cy) ** 2) / (r * r) * sharp)


dist_sea = ndimage.distance_transform_edt(land) / 500.0
h = np.clip(dist_sea * 3.0, 0, 0.35) + (N1 - 0.5) * 0.25 + (N2 - 0.5) * 0.12
ridge = 1 - np.abs(N3 * 2 - 1)
mtn_l = blob(0.0, -0.78, 0.16) * 1.3 + blob(-0.42, 0.10, 0.13) * 1.2 + blob(-0.30, 0.02, 0.09) * 0.8 + blob(0.55, 0.36, 0.10) * 0.9
h = h + mtn_l * (0.6 + ridge * 0.6) * light
h = h + dark * (np.clip(dark_f / 300, 0, 1) * 0.6 + ridge * 0.35)
h = np.where(land, h, -0.2)

desert = np.clip((blob(0.22, 0.22, 0.30) + blob(-0.80, -0.15, 0.12) + blob(-0.18, -0.12, 0.12) * 0.7) * 1.6, 0, 1) * light
snow = np.clip((-V - 0.50) * 3, 0, 1) * light + np.clip((h - 1.0) * 3, 0, 1) * light
jungle = np.clip(blob(0.12, -0.30, 0.17) * 1.4, 0, 1) * light
swamp = blob(0.82, -0.32, 0.10) * light
forest = blob(-0.05, 0.62, 0.16) * light


def col(*c): return np.array(c, np.float32) / 255.0
img = np.zeros((H, W, 3), np.float32)
depth = np.clip(ndimage.distance_transform_edt(~land) / 260, 0, 1)
img[:] = col(70, 205, 220) * (1 - depth[..., None]) + col(25, 95, 165) * depth[..., None]
g = col(112, 188, 74) * (0.85 + 0.3 * N2[..., None]) * (1 - 0.12 * N3[..., None])
g = g * (1 - desert[..., None]) + col(226, 186, 116) * desert[..., None] * (0.9 + 0.2 * N3[..., None])
g = g * (1 - jungle[..., None]) + col(40, 128, 62) * jungle[..., None]
g = g * (1 - swamp[..., None]) + col(90, 118, 74) * swamp[..., None]
g = g * (1 - forest[..., None]) + col(60, 150, 70) * forest[..., None]
g = g * (1 - snow[..., None].clip(0, 1)) + col(238, 244, 250) * snow[..., None].clip(0, 1)
rock = (np.clip((h - 0.8) * 2.2, 0, 1) * (1 - snow.clip(0, 1)))[..., None]
g = g * (1 - rock) + col(150, 138, 124) * rock
gold = (blob(0.55, 0.36, 0.10) * light)[..., None].clip(0, 1)
g = g * (1 - gold * 0.6) + col(232, 182, 62) * gold * 0.6
dk = col(70, 56, 58) * (0.75 + 0.45 * N2[..., None]) + col(40, 66, 44) * np.clip((N3[..., None] - 0.55) * 2, 0, 1)
# Jankikai cengeli (güneybatı) biraz yeşil
jk = np.exp(-((xx - 430) ** 2 + (yy - 1260) ** 2) / (170 ** 2))[..., None]
dk = dk * (1 - jk * 0.7) + col(36, 90, 50) * jk * 0.7
gl = np.where(dark[..., None], dk, g)
beach = land & (ndimage.distance_transform_edt(land) < 7) & light
gl[beach] = col(240, 222, 165)
img = np.where(land[..., None], gl, img)
foam = (~land) & (ndimage.distance_transform_edt(~land) < 5)
img[foam] = img[foam] * 0.4 + col(235, 250, 252) * 0.6
gy, gx = np.gradient(ndimage.gaussian_filter(h, 2.0))
shade = np.clip(1.0 + (-gx * 0.7 - gy * 0.7) * 60, 0.55, 1.35)
img = np.where(land[..., None], img * shade[..., None], img)
# pirinç tarlaları: manastır dağının batı yamacında kademeler
rp = blob(-0.62, 0.14, 0.09, 1.5) * light
rings = (np.sin(np.hypot(U + 0.42, V - 0.10) * 420) > 0.5) & (rp > 0.4)
img[rings] = img[rings] * 0.55 + col(150, 215, 120) * 0.45
# Işık Tapınağı çevresi aydınlık leke (karanlık adadaki tek ışık)
lt = (np.hypot(xx - 640, yy - 1010) < 70 + (N2 - 0.5) * 30) & dark
img[lt] = img[lt] * 0.35 + col(240, 215, 130) * 0.65
lava = dark & (np.abs(N3 - 0.5) < 0.006) & (N1 > 0.55)
img[lava] = col(255, 110, 40)
out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
d = ImageDraw.Draw(out, "RGBA")
S = W
P = lambda x, y: (ncx + x * nr, ncy + y * nr)          # Ninjago yerel → piksel
Q = lambda x, y: (x, y)                                  # piksel


def trees(cx, cy, r, n, c1, c2, sz=7, seed=1):
    r_ = np.random.default_rng(seed)
    for _ in range(n):
        a = r_.random() * 6.283; k = math.sqrt(r_.random()) * r
        px, py = cx + math.cos(a) * k, cy + math.sin(a) * k; ix, iy = int(px), int(py)
        if not (0 <= ix < W and 0 <= iy < H) or not land[iy, ix] or h[iy, ix] > 1.0: continue
        s = sz * (0.7 + r_.random() * 0.6)
        d.ellipse((px - s + 2, py - s + 3, px + s + 2, py + s + 3), fill=(0, 0, 0, 60))
        d.ellipse((px - s, py - s, px + s, py + s), fill=c1); d.ellipse((px - s * 0.6, py - s * 0.8, px + s * 0.2, py - s * 0.1), fill=c2)


def city(px, py):
    r_ = np.random.default_rng(11)
    for i in range(70):
        a = r_.random() * 6.283; k = math.sqrt(r_.random()) * 70
        bx, by = px + math.cos(a) * k, py + math.sin(a) * k * 0.8; w = 6 + r_.random() * 10; hh = 10 + r_.random() * 48 * (1 - k / 80)
        d.rectangle((bx - w / 2 + 3, by - hh + 3, bx + w / 2 + 3, by + 3), fill=(0, 0, 0, 60))
        d.rectangle((bx - w / 2, by - hh, bx + w / 2, by), fill=(int(200 + r_.random() * 40), int(200 + r_.random() * 40), 230, 255), outline=(60, 70, 90, 255))
        d.rectangle((bx - w / 2, by - hh, bx + w / 2, by - hh + 3), fill=(255, 80, 160, 255) if r_.random() < 0.3 else (70, 220, 255, 255))


def pagoda(px, py, c=(200, 40, 40), roof=(40, 40, 50), n=3, s=1.0):
    for i in range(n):
        w = (34 - i * 8) * s; y0 = py - i * 16 * s
        d.rectangle((px - w * 0.35, y0 - 12 * s, px + w * 0.35, y0), fill=c + (255,))
        d.polygon([(px - w * 0.7, y0 - 10 * s), (px + w * 0.7, y0 - 10 * s), (px, y0 - 22 * s)], fill=roof + (255,))


def houses(px, py, n=6, roofc=(60, 170, 180), seed=3, wall=(170, 110, 70)):
    r_ = np.random.default_rng(seed)
    for i in range(n):
        bx, by = px + (r_.random() - 0.5) * 60, py + (r_.random() - 0.5) * 40
        d.rectangle((bx - 8, by - 8, bx + 8, by + 4), fill=wall + (255,), outline=(80, 50, 30, 255))
        d.polygon([(bx - 11, by - 7), (bx + 11, by - 7), (bx, by - 17)], fill=roofc + (255,))


def volcano(px, py):
    d.polygon([(px - 40, py + 15), (px + 40, py + 15), (px + 10, py - 30), (px - 10, py - 30)], fill=(90, 70, 70, 255))
    d.polygon([(px - 10, py - 30), (px + 10, py - 30), (px + 4, py - 5), (px - 4, py - 10)], fill=(255, 100, 30, 255))


def torii(px, py, c=(220, 50, 40)):
    d.rectangle((px - 14, py - 24, px - 10, py), fill=c + (255,)); d.rectangle((px + 10, py - 24, px + 14, py), fill=c + (255,))
    d.rectangle((px - 19, py - 26, px + 19, py - 22), fill=(40, 30, 30, 255)); d.rectangle((px - 15, py - 18, px + 15, py - 15), fill=c + (255,))


def tower(px, py, c=(120, 120, 130), top=(60, 60, 70), glow=None):
    if glow: d.ellipse((px - 30, py - 70, px + 30, py - 10), fill=glow)
    d.rectangle((px - 8, py - 40, px + 8, py), fill=c + (255,), outline=(40, 40, 40, 255)); d.polygon([(px - 12, py - 40), (px + 12, py - 40), (px, py - 54)], fill=top + (255,))


def pyramid(px, py):
    d.polygon([(px - 34, py + 10), (px + 34, py + 10), (px, py - 34)], fill=(214, 170, 90, 255), outline=(120, 80, 40, 255))
    d.polygon([(px, py - 34), (px + 34, py + 10), (px + 8, py + 10)], fill=(180, 135, 70, 255))


def tomb(px, py):
    d.rectangle((px - 26, py - 14, px + 26, py + 8), fill=(150, 160, 175, 255), outline=(60, 60, 70, 255))
    d.polygon([(px - 32, py - 14), (px + 32, py - 14), (px, py - 36)], fill=(70, 80, 110, 255))
    d.rectangle((px - 6, py - 6, px + 6, py + 8), fill=(255, 220, 120, 255))


def falls(px, py):
    for k in range(3):
        d.rectangle((px - 20 + k * 16, py - 26, px - 12 + k * 16, py + 6), fill=(220, 245, 255, 230))
    d.ellipse((px - 28, py + 2, px + 28, py + 14), fill=(120, 220, 240, 220))


def islet(px, py, r, c=(110, 186, 72)):
    d.ellipse((px - r - 4, py - r * 0.7 - 4, px + r + 4, py + r * 0.7 + 4), fill=(235, 250, 252, 200))
    d.ellipse((px - r, py - r * 0.7, px + r, py + r * 0.7), fill=(240, 220, 160, 255))
    d.ellipse((px - r * 0.8, py - r * 0.55, px + r * 0.8, py + r * 0.5), fill=c + (255,))


# ---- ağaçlar
trees(*P(0.12, -0.30), 0.17 * nr, 260, (30, 120, 55, 255), (70, 170, 80, 255), 8, 2)       # İlkel Göz cengeli
trees(*P(0.38, -0.62), 0.14 * nr, 200, (210, 225, 215, 255), (250, 255, 250, 255), 6, 3)   # Huş Ormanı
trees(*P(-0.05, 0.62), 0.16 * nr, 220, (40, 140, 60, 255), (90, 190, 90, 255), 8, 4)       # Huzur Ormanı
trees(430, 1260, 160, 200, (25, 80, 45, 255), (50, 120, 60, 255), 8, 5)                   # Jankikai
trees(*P(0.75, 0.05), 0.12 * nr, 90, (60, 150, 70, 255), (110, 200, 100, 255), 7, 6)

# ---- yerler: Ninjago
city(*P(-0.58, -0.58))
pyramid(*P(-0.84, -0.15))
falls(*P(0.12, -0.30))
tower(*P(0.0, -0.80), (230, 236, 245), (180, 190, 210))                    # Feryat Dağları
pagoda(*P(-0.42, 0.06), s=1.1); torii(*P(-0.55, 0.16))                     # Manastır
houses(*P(-0.20, 0.28), 7, (60, 170, 180), 3)                              # Jamanakai
houses(*P(-0.62, 0.48), 6, (190, 70, 40), 4)                               # Ignacia
volcano(*P(-0.05, 0.62)); torii(*P(0.06, 0.70), (230, 120, 40))            # Ateş Tapınağı
houses(*P(0.86, -0.34), 9, (90, 70, 60), 5, (120, 100, 80))                # Stiix (kazıklı şehir)
pagoda(*P(0.55, 0.34), (232, 182, 62), (150, 100, 20), 2, 0.8)            # Altın Zirveler
tomb(*P(0.50, 0.78))                                                       # İlk Spinjitzu Ustası'nın Mezarı
pagoda(*P(0.48, -0.70), (200, 220, 240), (90, 110, 140), 1, 0.8)          # Dr. Julien
# denizdeki adalar
islet(1150, 620, 26); tower(1150, 620, (240, 240, 240), (220, 50, 40), (255, 240, 120, 90))      # Fener Adası
islet(1520, 1490, 46, (40, 110, 55))                                                            # Kaplan Dul Adası
islet(1040, 1380, 30, (90, 80, 110)); islet(1110, 1430, 20, (90, 80, 110))                      # Keşfedilmemiş Adalar
islet(2240, 1600, 30, (120, 120, 120)); tower(2240, 1600, (110, 110, 120), (50, 50, 60))        # Kryptarium
islet(1330, 1700, 40, (60, 40, 80)); pagoda(1330, 1700, (120, 40, 140), (30, 20, 40), 2, 0.9)     # Chen
# ---- yerler: Karanlık Ada
tower(640, 1010, (250, 230, 150), (240, 190, 60), (255, 240, 160, 120))     # Işık Tapınağı
tower(430, 640, (70, 60, 80), (30, 20, 40))                                 # Gök Saati
tower(720, 330, (90, 80, 70), (40, 30, 30))                                 # Kimsesiz Yar
d.rectangle((560, 790, 610, 812), fill=(255, 140, 60, 255))                 # Kazıcı Çukuru

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f1 = ImageFont.truetype(F, 28); f2 = ImageFont.truetype(F, 21); f3 = ImageFont.truetype(F, 40); fs = ImageFont.truetype(F, 17)


def lab(px, py, t, f=f2, c=(255, 255, 255), dy=14):
    w = d.textlength(t, font=f)
    d.text((px - w / 2, py + dy), t, font=f, fill=c + (255,), stroke_width=4, stroke_fill=(25, 25, 40, 230))


def L(x, y, t, f=f2, c=(255, 255, 255), dy=14): lab(*P(x, y), t, f, c, dy)


L(-0.58, -0.58, "NİNJAGO ŞEHRİ", f1, dy=26)
L(-0.84, -0.15, "Aspheera'nın Piramidi", fs, (255, 225, 170), dy=16)
L(0.12, -0.30, "İlkel Göz", f2, (200, 255, 210), dy=18)
L(0.0, -0.80, "Feryat Dağları", f2, (230, 240, 255), dy=6)
L(0.40, -0.55, "Huş Ormanı", fs, (230, 245, 255))
L(0.48, -0.70, "Dr. Julien'in Atölyesi", ImageFont.truetype(F, 14), dy=6)
L(0.30, -0.86, "Buzul Çorakları", fs, (220, 240, 255), dy=0)
L(-0.24, -0.34, "Çorak Topraklar", fs, (255, 230, 200), dy=0)
L(0.22, 0.16, "KUM DENİZİ", f2, (255, 240, 200), dy=0)
L(-0.42, 0.06, "Spinjitzu Manastırı", f2, (255, 230, 120), dy=8)
L(-0.36, -0.12, "Erişilmez Yükseklik Dağları", fs, (235, 235, 245), dy=0)
L(-0.62, 0.30, "Pirinç Tarlaları", fs, (220, 255, 200), dy=0)
L(-0.20, 0.28, "Jamanakai Köyü", f2)
L(-0.62, 0.48, "Ignacia", f2, (255, 210, 180))
L(-0.05, 0.62, "Ateş Tapınağı", f2, (255, 190, 120), dy=18)
L(-0.05, 0.80, "Huzur Ormanı", fs, (200, 255, 200), dy=0)
L(0.86, -0.34, "Stiix", f2, (230, 220, 180))
L(0.55, 0.34, "Altın Zirveler", f2, (255, 220, 100))
L(0.50, 0.78, "İlk Spinjitzu Ustası'nın Mezarı", fs, (220, 230, 255), dy=12)
lab(1150, 620, "Fener Adası", fs, dy=26)
lab(1520, 1490, "Kaplan Dul Adası", fs, (210, 255, 200), dy=30)
lab(1075, 1405, "Keşfedilmemiş Adalar", fs, (220, 210, 240), dy=34)
lab(2240, 1600, "Kryptarium", fs, (220, 220, 230), dy=26)
lab(1330, 1700, "Chen'in Adası", fs, (230, 200, 255), dy=30)
lab(640, 1010, "Işık Tapınağı", f2, (255, 240, 160), dy=6)
lab(430, 640, "Gök Saati Dağı", fs, (220, 210, 235), dy=6)
lab(720, 330, "Kimsesiz Yar", fs, (230, 215, 200), dy=6)
lab(585, 812, "Kazıcı Çukuru", fs, (255, 170, 120), dy=4)
lab(1060, 760, "Gölge Koyu", fs, (210, 200, 240), dy=0)
lab(430, 1260, "Jankikai Cengeli", fs, (200, 240, 200), dy=0)
lab(420, 900, "KARANLIK ADA", f3, (215, 195, 255), dy=0)
lab(1290, 1060, "SONSUZ DENİZ", ImageFont.truetype(F, 32), (220, 245, 255), dy=0)
lab(1820, 1500, "NİNJAGO", f3, (255, 230, 150), dy=0)

d.text((W - 640, 40), "NİNJAGO DÜNYASI", font=ImageFont.truetype(F, 56), fill=(255, 210, 60, 255), stroke_width=6, stroke_fill=(60, 20, 10, 255))
d.text((W - 640, 112), "Taslak dünya haritası v2", font=f1, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(30, 30, 40, 230))
cx, cy = 150, H - 150
d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(255, 255, 255, 120), outline=(40, 40, 50, 255), width=3)
d.polygon([(cx, cy - 62), (cx - 14, cy), (cx + 14, cy)], fill=(200, 40, 40, 255)); d.polygon([(cx, cy + 62), (cx - 14, cy), (cx + 14, cy)], fill=(240, 240, 240, 255))
d.text((cx - 8, cy - 100), "K", font=f1, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(30, 30, 40, 255))
out = out.filter(ImageFilter.SMOOTH)
out.save(sys.argv[1]); print("ok")
