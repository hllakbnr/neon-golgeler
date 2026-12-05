# Ninjago dünyası taslak haritası (özgün çizim): yin-yang biçiminde bölünmüş iki ada.
# Yerleşim dizinin anlatımındaki ipuçlarına göre; çizim tamamen koddan üretilir.
# python3 ninjago_harita.py <çıktı.png>
import sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

S = 2000                 # görüntü boyu
R = 800.0                # dünya diski yarıçapı (px)
C = S / 2
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
X = (xx - C) / R; Y = (yy - C) / R          # birim: R (y aşağı = güney)


def fbm(octaves=6, base=4, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((S, S), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base * 2 ** o
        g = r.random((n + 3, n + 3)).astype(np.float32)
        z = ndimage.zoom(g, S / n, order=3)[:S, :S]
        out += z * amp; tot += amp; amp *= 0.5
    return out / tot


N1 = fbm(6, 3, 1); N2 = fbm(5, 6, 2); N3 = fbm(4, 10, 3)
# --- yin-yang bölünmesi: karanlık = batı yarısı ∪ üst küçük daire − alt küçük daire
wob = (N1 - 0.5) * 0.10
d_top = np.hypot(X, Y + 0.5) + wob; d_bot = np.hypot(X, Y - 0.5) + wob
dark = ((X + wob < 0) | (d_top < 0.5)) & ~(d_bot < 0.5)
# ayrılık kanalı: S eğrisine uzaklık yaklaşığı
seam = np.minimum(np.abs(d_top - 0.5) * ((Y < 0) & (X > -0.05)) + 9 * ~((Y < 0) & (X > -0.05)),
                  np.abs(d_bot - 0.5) * ((Y > 0) & (X < 0.05)) + 9 * ~((Y > 0) & (X < 0.05)))
rr = np.hypot(X, Y)
coast = 0.93 + (N2 - 0.5) * 0.16 - (rr - 0.0) * 0
land = (rr < coast) & (seam > 0.035 + (N3 - 0.5) * 0.03)


def blob(cx, cy, r, sharp=2.0):
    return np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (r * r) * sharp)


# --- yükseklik
dist_sea = ndimage.distance_transform_edt(land) / R
h = np.clip(dist_sea * 3.0, 0, 0.35) + (N1 - 0.5) * 0.25 + (N2 - 0.5) * 0.1
mtn = (blob(0.20, 0.30, 0.13) * 1.1 + blob(0.10, 0.36, 0.09) * 0.8 + blob(0.30, 0.24, 0.08) * 0.7)   # Erişilmez Yükseklik
gold = blob(0.62, 0.46, 0.09) * 0.9
north = blob(0.50, -0.62, 0.16) * 0.5
volc = blob(0.0, 0.50, 0.05) * 1.2
dark_m = blob(-0.42, -0.30, 0.12) * 1.0 + blob(-0.60, 0.05, 0.10) * 0.6 + blob(-0.25, -0.65, 0.10) * 0.7
ridge = 1 - np.abs(N3 * 2 - 1)
h = h + (mtn + gold + north * 0.6 + dark_m) * (0.6 + ridge * 0.6) + volc
h = np.where(land, h, -0.2 - (1 - np.clip(dist_sea, 0, 1)) * 0)

# --- biyomlar (0..1 maskeler)
light = land & ~dark
desert = np.clip((blob(0.42, -0.06, 0.22) + blob(0.58, 0.14, 0.12)) * 1.8, 0, 1) * light
snow = np.clip((-Y - 0.36) * 4, 0, 1) * light + np.clip((h - 0.95) * 3, 0, 1) * light
jungle = blob(0.35, 0.72, 0.16) * light
swamp = blob(0.82, 0.14, 0.10) * light
tranq = blob(0.0, 0.50, 0.2) * light

# --- renk
def col(*c): return np.array(c, np.float32) / 255.0
img = np.zeros((S, S, 3), np.float32)
depth = np.clip(ndimage.distance_transform_edt(~land) / R * 6, 0, 1)
sea = col(64, 196, 214) * (1 - depth[..., None]) + col(30, 110, 170) * depth[..., None]
img[:] = sea
grass = col(110, 186, 72) * (0.85 + 0.3 * N2[..., None]) * (1 - 0.15 * N3[..., None])
g = grass.copy()
g = g * (1 - desert[..., None].clip(0, 1)) + col(232, 196, 128) * desert[..., None].clip(0, 1) * (0.9 + 0.2 * N3[..., None])
g = g * (1 - jungle[..., None]) + col(46, 130, 60) * jungle[..., None]
g = g * (1 - swamp[..., None]) + col(92, 120, 70) * swamp[..., None]
g = g * (1 - snow[..., None].clip(0, 1)) + col(238, 244, 250) * snow[..., None].clip(0, 1)
rock = np.clip((h - 0.75) * 2.2, 0, 1)[..., None] * (1 - snow[..., None].clip(0, 1))
g = g * (1 - rock) + col(150, 140, 128) * rock
gl = (gold * light)[..., None].clip(0, 1)
g = g * (1 - gl * 0.6) + col(230, 180, 60) * gl * 0.6
dk = col(58, 52, 70) * (0.8 + 0.4 * N2[..., None]) + col(30, 70, 40) * np.clip((N3[..., None] - 0.6) * 2, 0, 1)
gland = np.where(dark[..., None], dk, g)
beach = (land & (dist_sea < 0.012))[..., None]
gland = np.where(beach & ~dark[..., None], col(240, 220, 160), gland)
img = np.where(land[..., None], gland, img)
eye_l = (np.hypot(X, Y + 0.5) < 0.11 + (N2 - 0.5) * 0.04) & land
img[eye_l] = img[eye_l] * 0.3 + col(250, 215, 110) * 0.7
eye_d = (np.hypot(X, Y - 0.5) < 0.11 + (N2 - 0.5) * 0.04) & land
img[eye_d] = img[eye_d] * 0.35 + col(55, 45, 50) * 0.65
# köpük
foam = (~land) & (ndimage.distance_transform_edt(~land) < 6)
img[foam] = img[foam] * 0.4 + col(235, 250, 252) * 0.6
# tepe gölgelendirme
gy, gx = np.gradient(ndimage.gaussian_filter(h, 2.0))
shade = np.clip(1.0 + (-gx * 0.7 - gy * 0.7) * 60, 0.55, 1.35)
img = np.where(land[..., None], img * shade[..., None], img)
# pirinç tarlaları (manastır dağının batı eteği): kademe çizgileri
rp = blob(0.04, 0.24, 0.07, 1.5) * light
rings = (np.sin(np.hypot(X - 0.20, Y - 0.27) * 300) > 0.55) & (rp > 0.35)
img[rings] = img[rings] * 0.6 + col(150, 210, 120) * 0.4
img[(rp > 0.35) & ~rings] = img[(rp > 0.35) & ~rings] * 0.75 + col(170, 220, 160) * 0.25
# karanlık adada lav çatlakları
lava = dark & land & (np.abs(N3 - 0.5) < 0.005) & (N1 > 0.58)
img[lava] = col(255, 110, 40)
out = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))

d = ImageDraw.Draw(out, "RGBA")
P = lambda x, y: (C + x * R, C + y * R)

# ağaçlar
def trees(cx, cy, r, n, c1, c2, sz=7, seed=1):
    r_ = np.random.default_rng(seed)
    for _ in range(n):
        a = r_.random() * 6.283; k = math.sqrt(r_.random()) * r
        x, y = cx + math.cos(a) * k, cy + math.sin(a) * k
        px, py = P(x, y); ix, iy = int(px), int(py)
        if not (0 <= ix < S and 0 <= iy < S) or not land[iy, ix] or h[iy, ix] > 0.95: continue
        s = sz * (0.7 + r_.random() * 0.6)
        d.ellipse((px - s + 2, py - s + 3, px + s + 2, py + s + 3), fill=(0, 0, 0, 60))
        d.ellipse((px - s, py - s, px + s, py + s), fill=c1)
        d.ellipse((px - s * 0.6, py - s * 0.8, px + s * 0.2, py - s * 0.1), fill=c2)

trees(0.0, 0.5, 0.2, 260, (40, 140, 60, 255), (90, 190, 90, 255), 8, 2)          # Huzur Ormanı
trees(0.66, -0.40, 0.14, 220, (210, 225, 215, 255), (250, 255, 250, 255), 6, 3)  # Huş Ormanı (karlı)
trees(0.35, 0.72, 0.16, 300, (20, 110, 50, 255), (60, 160, 70, 255), 9, 4)      # orman/cengel
trees(0.72, -0.15, 0.14, 120, (60, 150, 70, 255), (110, 200, 100, 255), 7, 5)
trees(-0.62, -0.12, 0.18, 90, (40, 60, 50, 255), (70, 90, 70, 255), 7, 6)          # karanlık adada cılız orman

# simgeler
def sh(fn, *a, **k): fn(*a, **k)
def city(x, y):
    px, py = P(x, y); r_ = np.random.default_rng(11)
    for i in range(60):
        a = r_.random() * 6.283; k = math.sqrt(r_.random()) * 60
        bx, by = px + math.cos(a) * k, py + math.sin(a) * k * 0.8; w = 6 + r_.random() * 10; hh = 10 + r_.random() * 40 * (1 - k / 70)
        d.rectangle((bx - w / 2 + 3, by - hh + 3, bx + w / 2 + 3, by + 3), fill=(0, 0, 0, 60))
        d.rectangle((bx - w / 2, by - hh, bx + w / 2, by), fill=(int(200 + r_.random() * 40), int(200 + r_.random() * 40), 230, 255), outline=(60, 70, 90, 255))
        d.rectangle((bx - w / 2, by - hh, bx + w / 2, by - hh + 3), fill=(255, 80, 160, 255) if r_.random() < 0.3 else (70, 220, 255, 255))
def pagoda(x, y, c=(200, 40, 40), roof=(40, 40, 50), n=3, s=1.0):
    px, py = P(x, y)
    for i in range(n):
        w = (34 - i * 8) * s; yy0 = py - i * 16 * s
        d.rectangle((px - w * 0.35, yy0 - 12 * s, px + w * 0.35, yy0), fill=c + (255,))
        d.polygon([(px - w * 0.7, yy0 - 10 * s), (px + w * 0.7, yy0 - 10 * s), (px, yy0 - 22 * s)], fill=roof + (255,))
def houses(x, y, n=6, roofc=(60, 170, 180), seed=3):
    px, py = P(x, y); r_ = np.random.default_rng(seed)
    for i in range(n):
        bx, by = px + (r_.random() - 0.5) * 60, py + (r_.random() - 0.5) * 40
        d.rectangle((bx - 8, by - 8, bx + 8, by + 4), fill=(170, 110, 70, 255), outline=(80, 50, 30, 255))
        d.polygon([(bx - 11, by - 7), (bx + 11, by - 7), (bx, by - 17)], fill=roofc + (255,))
def volcano(x, y):
    px, py = P(x, y)
    d.polygon([(px - 40, py + 15), (px + 40, py + 15), (px + 10, py - 30), (px - 10, py - 30)], fill=(90, 70, 70, 255))
    d.polygon([(px - 10, py - 30), (px + 10, py - 30), (px + 4, py - 5), (px - 4, py - 10)], fill=(255, 100, 30, 255))
    d.ellipse((px - 14, py - 52, px + 14, py - 30), fill=(120, 120, 120, 120))
def torii(x, y, c=(220, 50, 40)):
    px, py = P(x, y)
    d.rectangle((px - 14, py - 24, px - 10, py), fill=c + (255,)); d.rectangle((px + 10, py - 24, px + 14, py), fill=c + (255,))
    d.rectangle((px - 19, py - 26, px + 19, py - 22), fill=(40, 30, 30, 255)); d.rectangle((px - 15, py - 18, px + 15, py - 15), fill=c + (255,))
def tower(x, y, c=(120, 120, 130), top=(60, 60, 70), glow=None):
    px, py = P(x, y)
    if glow: d.ellipse((px - 30, py - 70, px + 30, py - 10), fill=glow)
    d.rectangle((px - 8, py - 40, px + 8, py), fill=c + (255,), outline=(40, 40, 40, 255)); d.polygon([(px - 12, py - 40), (px + 12, py - 40), (px, py - 54)], fill=top + (255,))
def ruins(x, y):
    px, py = P(x, y)
    for i, (ox, oy) in enumerate([(-20, 0), (5, -10), (25, 5)]):
        d.ellipse((px + ox - 18, py + oy + 18, px + ox + 18, py + oy + 26), fill=(0, 0, 0, 50))
        d.polygon([(px + ox - 16, py + oy), (px + ox + 16, py + oy), (px + ox + 8, py + oy + 12), (px + ox - 8, py + oy + 12)], fill=(150, 130, 100, 255))
        d.rectangle((px + ox - 6, py + oy - 14, px + ox + 6, py + oy), fill=(200, 190, 160, 255))
def island(x, y, r, c=(110, 186, 72)):
    px, py = P(x, y)
    d.ellipse((px - r - 4, py - r * 0.7 - 4, px + r + 4, py + r * 0.7 + 4), fill=(235, 250, 252, 200))
    d.ellipse((px - r, py - r * 0.7, px + r, py + r * 0.7), fill=(240, 220, 160, 255))
    d.ellipse((px - r * 0.8, py - r * 0.55, px + r * 0.8, py + r * 0.5), fill=c + (255,))

island(0.98, -0.62, 26); island(-0.78, 0.98, 40, (40, 120, 60)); island(0.95, 0.68, 30, (120, 120, 120))
city(0.16, -0.06)
pagoda(0.20, 0.27, s=1.1); torii(0.08, 0.31)
houses(0.33, 0.40, 7, (60, 170, 180), 3)                 # Jamanakai
houses(-0.20, 0.50, 6, (190, 70, 40), 4)                 # Ignacia
volcano(0.0, 0.52); torii(-0.04, 0.60, (230, 120, 40))
houses(0.84, 0.15, 8, (110, 90, 60), 5)                  # Stiix
tower(0.95, 0.68, (110, 110, 120), (50, 50, 60))         # Kryptarium
tower(0.98, -0.62, (240, 240, 240), (220, 50, 40), (255, 240, 120, 90))   # Fener
pagoda(-0.78, 0.95, (120, 40, 140), (30, 20, 40), 2, 0.9) # Chen
ruins(0.72, -0.22)                                        # Yüzen Harabeler
tower(0.0, -0.5, (250, 230, 150), (240, 190, 60), (255, 240, 160, 120))   # Işık Tapınağı
tower(-0.42, -0.33, (70, 60, 80), (30, 20, 40))           # Gök Saati
pagoda(0.76, -0.50, (200, 220, 240), (90, 110, 140), 1, 0.8)   # Dr. Julien atölyesi
pagoda(0.62, 0.43, (230, 180, 60), (150, 100, 20), 2, 0.8)     # Altın Zirveler tapınağı

# yazılar
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
f1 = ImageFont.truetype(F, 26); f2 = ImageFont.truetype(F, 19); f3 = ImageFont.truetype(F, 34)
def lab(x, y, t, f=f2, c=(255, 255, 255), dy=14):
    px, py = P(x, y)
    w = d.textlength(t, font=f)
    d.text((px - w / 2, py + dy), t, font=f, fill=c + (255,), stroke_width=4, stroke_fill=(30, 30, 40, 230))

lab(0.16, -0.06, "NİNJAGO ŞEHRİ", f1, dy=24)
lab(0.45, -0.10, "Kum Denizi", f2, (255, 240, 200))
lab(0.34, 0.05, "Çorak Topraklar", ImageFont.truetype(F, 15), (255, 230, 200), dy=2)
lab(0.57, 0.14, "Umutsuzluk Mağaraları", ImageFont.truetype(F, 15), dy=8)
lab(0.20, 0.27, "Spinjitzu Manastırı", f2, (255, 230, 120), dy=8)
lab(0.22, 0.14, "Erişilmez Yükseklik Dağları", ImageFont.truetype(F, 15), (230, 230, 240), dy=0)
lab(-0.02, 0.20, "Pirinç Tarlaları", ImageFont.truetype(F, 15), (220, 255, 200), dy=0)
lab(0.33, 0.40, "Jamanakai Köyü", f2)
lab(-0.20, 0.50, "Ignacia", f2, (255, 210, 180))
lab(0.0, 0.52, "Ateş Tapınağı", f2, (255, 190, 120), dy=18)
lab(0.0, 0.66, "Huzur Ormanı", f2, (200, 255, 200))
lab(0.66, -0.34, "Huş Ormanı", f2, (230, 245, 255))
lab(0.76, -0.50, "Dr. Julien'in Atölyesi", ImageFont.truetype(F, 14), dy=6)
lab(0.50, -0.76, "Buzul Çorakları", f2, (220, 240, 255))
lab(0.63, -0.62, "Donmuş Topraklar", ImageFont.truetype(F, 16), (220, 240, 255))
lab(0.72, -0.22, "Yüzen Harabeler", f2, dy=26)
lab(0.84, 0.15, "Stiix", f2, (230, 220, 180))
lab(0.62, 0.43, "Altın Zirveler", f2, (255, 220, 100))
lab(0.36, 0.74, "Vahşi Cengel", f2, (200, 255, 200))
lab(0.95, 0.68, "Kryptarium", f2, (220, 220, 230), dy=24)
lab(0.98, -0.62, "Fener Adası", f2, dy=24)
lab(-0.78, 0.98, "Chen'in Adası", f2, (230, 200, 255), dy=22)
lab(-0.45, -0.05, "KARANLIK ADA", f3, (210, 190, 255), dy=0)
lab(0.0, -0.5, "Işık Tapınağı", f2, (255, 240, 160), dy=6)
lab(-0.42, -0.33, "Gök Saati Dağı", f2, (210, 200, 230), dy=6)
lab(-0.55, 0.22, "Kazıcı Çukuru", f2, (255, 170, 120))
lab(-0.30, -0.70, "Taş Ordu Mezarı", f2, (200, 190, 220))
lab(0.0, -1.02, "SONSUZ DENİZ", ImageFont.truetype(F, 30), (220, 245, 255), dy=0)

# başlık + pusula
try:
    ft = ImageFont.truetype(F, 64)
except Exception:
    ft = ImageFont.truetype(F, 80)
t = "NİNJAGO DÜNYASI"
w = d.textlength(t, font=ft); d.text((S - w - 60, 40), t, font=ft, fill=(255, 210, 60, 255), stroke_width=6, stroke_fill=(60, 20, 10, 255))
d.text((S - 470, 150), "Taslak dünya haritası", font=f1, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(30, 30, 40, 230))
cx, cy = 120, S - 140
d.ellipse((cx - 70, cy - 70, cx + 70, cy + 70), fill=(255, 255, 255, 120), outline=(40, 40, 50, 255), width=3)
d.polygon([(cx, cy - 62), (cx - 14, cy), (cx + 14, cy)], fill=(200, 40, 40, 255)); d.polygon([(cx, cy + 62), (cx - 14, cy), (cx + 14, cy)], fill=(240, 240, 240, 255))
d.text((cx - 8, cy - 100), "K", font=f1, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(30, 30, 40, 255))
out = out.filter(ImageFilter.SMOOTH)
out.save(sys.argv[1])
print("ok", sys.argv[1])
