#!/usr/bin/env python3
"""Neon Gölgeler dünya üreticisi (sürüm 2: büyük hilal kıta, yaklaşık 8 x 10 km).

Ninjago dünyasının genel coğrafyasından esinlenen ama özgün adlı bir kıta:
  - Neokent (başkent) kıtanın kuzeybatı kıyısında, dünya merkezinde (0, 0); doğusunda Çorak Topraklar ve Kum Denizi.
  - Kuzeyde Ak Huş Ormanı (karlı), Buzul Düzlükleri ve Rüzgârlı Zirveler; zirvelerin üstündeki fırtına gözünde Bulut Krallığı.
  - Zirvelerin eteğinde Hayalet Korusu ve terk edilmiş Rüzgâr Tapınağı.
  - Kum Denizi'nin ortasında kuma gömülü Kayıp Yılan Kenti; doğusunda Orta Sıradağlar ve Atalar Geçidi.
  - Doğu kıyısında Doğu Ormanları, nehir ve kazıklar üstündeki Sisliköy.
  - Güneyde Erişilmez Dağlar: en sivri tepede Kasırga Manastırı, yamaçta Kızılfener Köyü.
  - Hilal Koyu'nun güney kıyısında şelaleli Çay Vadisi (Demlenmiş Bilgelik çay çiftliği).
  - Koyun ağzında taş geçitle bağlı Karanlık Ada ve dağın içindeki Işık Tapınağı.

Çıktılar (godot/data/):
  world_h.bin  float32 yükseklik (satır = z, sütun = x)
  world_c.bin  uint8 RGBA zemin rengi (a = kaya oranı)
  world_r.bin  uint8 bölge kimliği
  world.json   yollar, nehirler, şehir, önemli yerler, simge yapılar, ağaçlar, adalar
  map.png      harita görseli
Hepsi deterministik (sabit tohum). numpy + scipy + pillow gerekir.
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'data')
X0, X1 = -2800.0, 7200.0
Z0, Z1 = -5200.0, 6000.0
STEP = 4.0
W = int((X1 - X0) / STEP) + 1
H = int((Z1 - Z0) / STEP) + 1
SEA = -1.2
xs = (X0 + np.arange(W) * STEP).astype(np.float32)
zs = (Z0 + np.arange(H) * STEP).astype(np.float32)
XX, ZZ = np.meshgrid(xs, zs)   # float32: 4 m ızgarada bellek yarıya iner

# şehir ızgarası (Godot ile aynı sabitler)
CELL, ROAD_W, WALK = 80.0, 12.0, 5.0
GX, GZ = 7, 5                     # bloklar: i = -GX..GX-1, j = -GZ..GZ-1
BLOCK = CELL - ROAD_W - WALK * 2
CITY_X, CITY_Z = GX * CELL, GZ * CELL
EDGE_X, EDGE_Z = CITY_X + 6, CITY_Z + 6

# simge yapıların yerleri (Godot'ta World sabitleriyle aynı olmalı)
MON_BASE = 40.0                    # kulenin eteği (merdiven buradan başlar)
MON_RISE = 420.0                   # etekten zirveye
MON = (3550.0, 2550.0, MON_BASE + MON_RISE)   # Kasırga Manastırı zirvesi (x, z, y)
MON_OLD = (3700.0, 3900.0)         # eski manastır yeri (Kızılfener yönü buna bağlı; adım 4'te köy taşınacak)
SKY = (3300.0, -3950.0, 1150.0)    # Bulut Krallığı merkezi (x, z, y)

rng = np.random.default_rng(20261129)


def px(x):
    return (x - X0) / STEP


def pz(z):
    return (z - Z0) / STEP


def fbm(seed, cells, octaves=5, pers=0.5):
    r = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        n = int(cells * 2 ** o) + 3
        g = r.standard_normal((n, int(n * W / H) + 3))
        up = ndimage.zoom(g.astype(np.float32), (H / g.shape[0] * 1.02, W / g.shape[1] * 1.02), order=3)[:H, :W]
        out += up * amp
        tot += amp
        amp *= pers
    return out / tot


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


_warp = None


def ell(cx, cz, rx, rz):
    global _warp
    if _warp is None:
        _warp = fbm(11, 9, 4)
    return np.sqrt(((XX - cx) / rx) ** 2 + ((ZZ - cz) / rz) ** 2) * (1 + _warp * 0.35)


def seg_dist(ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    L2 = dx * dx + dz * dz + 1e-9
    t = np.clip(((XX - ax) * dx + (ZZ - az) * dz) / L2, 0, 1)
    return np.hypot(XX - (ax + t * dx), ZZ - (az + t * dz)), t


def poly_dist(pts):
    d = np.full((H, W), 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        dd, _ = seg_dist(a[0], a[1], b[0], b[1])
        d = np.minimum(d, dd)
    return d


# ------------------------------------------------------------------ kıta şekli (hilal: koy batıya/güneybatıya açılır)
COAST = [(-650, 600), (-690, 0), (-700, -700), (-640, -1400), (-520, -2100), (-280, -2800), (80, -3500), (550, -4150),
         (1150, -4600), (1900, -4850), (2800, -4900), (3700, -4780), (4500, -4450), (5200, -3950), (5800, -3300),
         (6250, -2500), (6500, -1600), (6600, -700), (6560, 120),
         (6330, 330), (6140, 560), (6120, 800), (6280, 1020), (6520, 1200),                     # Sisliköy koyu
         (6560, 1900), (6420, 2800), (6060, 3700), (5500, 4500), (4800, 5150), (3900, 5600), (2900, 5800),
         (2000, 5660), (1250, 5320), (700, 4880), (380, 4470), (520, 4170),
         (1000, 4020), (1600, 3820), (2150, 3420), (2540, 2820), (2700, 2150), (2560, 1600), (2120, 1200),
         (1500, 1010), (900, 960), (300, 910), (-250, 860), (-600, 760)]
ISLANDS = [  # ad, merkez x, z, yarıçap
    ('ada', -1350, -1300, 160),        # Güvenlikli Ada
    ('karanlik', -120, 3480, 540),     # Karanlık Ada (Işık Tapınağı)
    ('orumcek', 1450, 2480, 230),      # Örümcek Adası
    ('atesA', -1750, 1650, 300),       # Ateş Adaları
    ('atesB', -2050, 2380, 180),
    ('atesC', -1320, 1080, 110),
    ('kucuk1', 6950, 2500, 70), ('kucuk2', -900, 2650, 90), ('kucuk3', 3200, -4990, 55), ('kucuk4', 5650, 5050, 85),
    ('kucuk5', -1100, 4600, 120)]
CAUSEWAY = [(470, 4300), (330, 4140), (180, 3990)]   # Karanlık Ada'ya taş geçit


def land_mask():
    img = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    d.polygon([(px(x), pz(z)) for x, z in COAST], fill=255)
    return np.array(img) > 127


def island_mask():
    img = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(img)
    for _, cx, cz, r in ISLANDS:
        d.ellipse([px(cx - r), pz(cz - r), px(cx + r), pz(cz + r)], fill=255)
    return np.array(img) > 127


def signed_dist(mask):
    inside = ndimage.distance_transform_edt(mask) * STEP
    outside = ndimage.distance_transform_edt(~mask) * STEP
    return inside - outside


print('kıta…', W, 'x', H)
m0 = land_mask()
sd = signed_dist(m0)
city_box = (np.abs(XX) < EDGE_X + 130) & (np.abs(ZZ) < EDGE_Z + 130)
coast_noise = fbm(1, 11, 6) * 190 + fbm(2, 44, 3) * 52 + fbm(21, 90, 2) * 16
# kuzeybatıda ve güneydoğuda fiyort benzeri girintiler
FJORDS = [[(-560, -2150), (-200, -2300), (60, -2500)], [(-200, -2900), (150, -3050), (380, -3300)], [(250, -3650), (600, -3700), (820, -3850)],
          [(6380, -2300), (6050, -2150), (5850, -2000)], [(6100, 3500), (5750, 3420), (5500, 3300)], [(5350, 4600), (5100, 4350)],
          [(3900, 5550), (3800, 5250)], [(1050, 5200), (1300, 4950)]]
for fj in FJORDS:
    fd = poly_dist(fj)
    sd = sd - 120 * np.exp(-(fd / 55.0) ** 2)
sisli_box = np.hypot(XX - 6250, ZZ - 760) < 520
sd = sd + np.where(city_box | sisli_box, 0, coast_noise)
land = sd > 0
isd = signed_dist(island_mask()) + fbm(22, 40, 3) * 28
land |= isd > 0
cw_d = poly_dist(CAUSEWAY)
land |= cw_d < 26                                         # taş geçit
border = (XX < X0 + 120) | (XX > X1 - 120) | (ZZ < Z0 + 120) | (ZZ > Z1 - 120)
land &= ~border
# şehrin batı kıyısı (liman + sahil) düz bir hatta kalsın
land |= (XX > -EDGE_X - 70) & (XX < EDGE_X + 300) & (np.abs(ZZ) < EDGE_Z + 60)
land &= ~((XX < -EDGE_X - 95) & (np.abs(ZZ) < EDGE_Z + 40))
land = ndimage.binary_opening(land, iterations=1) | (cw_d < 26)
din = ndimage.distance_transform_edt(land) * STEP          # kıyıdan içeri uzaklık
dout = ndimage.distance_transform_edt(~land) * STEP

# ------------------------------------------------------------------ yükseklik
print('yükseklik…')
n_lo = fbm(3, 7, 6)
n_mid = fbm(4, 24, 4)
n_hi = fbm(41, 70, 3)
n_ridge = 1 - np.abs(fbm(5, 14, 5) * 2.2)
hills = np.clip(fbm(31, 16, 5) * 1.6, -0.4, 1.0)
h = 1.2 + np.minimum(din * 0.025, 26) + n_lo * 16 + n_mid * 5 + n_hi * 0.9 + np.maximum(hills, 0) ** 1.5 * 70 * smoothstep(80, 500, din)
h = np.maximum(h, 0.6)

REG = {}  # bölge ağırlıkları (0..1)


def ridge(pts, Hm, w):
    d = poly_dist(pts)
    return Hm * np.exp(-(d / w) ** 2) * (0.72 + 0.48 * n_ridge)


def cone(cx, cz, Hm, w):
    d = np.hypot(XX - cx, ZZ - cz)
    return Hm * np.exp(-(d / w) ** 2)


alps = ridge([(1850, -4150), (2600, -4320), (3400, -4150), (4200, -3850), (4700, -3600)], 520, 420)
alps += cone(2700, -4250, 220, 230) + cone(3500, -4100, 260, 210) + cone(4150, -3800, 180, 200)
glacier = ridge([(250, -3700), (900, -4100), (1500, -4300)], 150, 380)
golden = (cone(5100, -3250, 400, 230) + cone(5450, -2900, 300, 170) + cone(4800, -2980, 250, 160) + cone(5600, -3450, 220, 150)) * (0.75 + 0.45 * n_ridge)
central = ridge([(4250, -3100), (4450, -1900), (4280, -700), (4480, 600), (4330, 1900)], 330, 300)
south = ridge([(3350, 2550), (3900, 3150), (4450, 3800), (4950, 4450)], 340, 430)
south += cone(4500, 3200, 220, 300) + cone(3200, 4350, 180, 260)
dark = cone(-160, 3420, 250, 330) * (0.65 + 0.55 * n_ridge) + cone(-380, 3650, 140, 160) + cone(120, 3250, 110, 140)
mtn = np.maximum.reduce([alps, glacier, golden, central, south, dark])
mtn *= smoothstep(0, 220, din)          # kıyıda dik düşmesin
mtn += cone(-1750, 1650, 190, 140) - cone(-1750, 1650, 70, 34) * 1.6     # volkan + krater
mtn += cone(-2050, 2380, 120, 90)
h = h + mtn
# dağ ayrıntısı (4 m ızgara): keskin sırtlar, yarlar, ince pürüz; dik yerlerde katman katman kaya
mmask = smoothstep(30, 260, mtn)
_rd = 1 - np.abs(fbm(21, 40, 5, 0.55) * 2.0)
_fine = fbm(22, 160, 3, 0.5)
h = h + mmask * (np.clip(_rd, 0, 1) ** 2 * 38 - 14 + _fine * 5)
_gz, _gx = np.gradient(h, STEP)
_tmask = smoothstep(0.55, 1.1, np.hypot(_gx, _gz)) * mmask
_ts = 7.0 + 3.0 * fbm(23, 6, 2)
_fr = (h / _ts) % 1.0
h = h * (1 - 0.45 * _tmask) + (np.floor(h / _ts) * _ts + _ts * smoothstep(0.3, 0.7, _fr)) * 0.45 * _tmask
del _rd, _fine, _gz, _gx, _fr


try:
    from numba import njit
except ImportError:          # numba yoksa erozyon atlanır (dünya yine üretilir, dağlar daha düz görünür)
    njit = None

if njit:
    @njit(cache=True)
    def _droplets(hh, mask, n, seed, inertia=0.05, cap_k=6.0, min_cap=0.02, erode_k=0.3, dep_k=0.3,
                  evap=0.015, grav=9.0, life=80, rad=2):
        # damla erozyonu (Sebastian Lague yöntemi): her damla yokuş aşağı akar, hızına ve suyuna göre
        # toprak taşır; yavaşlayınca bırakır → dere yatakları, keskin sırtlar, yamaç eteğinde birikinti
        np.random.seed(seed)
        H_, W_ = hh.shape
        done = 0
        tries = 0
        while done < n and tries < n * 20:
            tries += 1
            x = np.random.random() * (W_ - 3) + 1
            z = np.random.random() * (H_ - 3) + 1
            if mask[int(z), int(x)] < np.random.random():
                continue
            done += 1
            dx = 0.0
            dz = 0.0
            speed = 1.0
            water = 1.0
            sed = 0.0
            for _ in range(life):
                ix = int(x)
                iz = int(z)
                fx = x - ix
                fz = z - iz
                h00 = hh[iz, ix]; h10 = hh[iz, ix + 1]; h01 = hh[iz + 1, ix]; h11 = hh[iz + 1, ix + 1]
                gx = (h10 - h00) * (1 - fz) + (h11 - h01) * fz
                gz = (h01 - h00) * (1 - fx) + (h11 - h10) * fx
                hcur = h00 * (1 - fx) * (1 - fz) + h10 * fx * (1 - fz) + h01 * (1 - fx) * fz + h11 * fx * fz
                dx = dx * inertia - gx * (1 - inertia)
                dz = dz * inertia - gz * (1 - inertia)
                ln = np.sqrt(dx * dx + dz * dz)
                if ln < 1e-9:
                    break
                dx /= ln
                dz /= ln
                nx = x + dx
                nz = z + dz
                if nx < 1 or nz < 1 or nx >= W_ - 2 or nz >= H_ - 2:
                    break
                jx = int(nx); jz = int(nz); ux = nx - jx; uz = nz - jz
                hnew = (hh[jz, jx] * (1 - ux) * (1 - uz) + hh[jz, jx + 1] * ux * (1 - uz) +
                        hh[jz + 1, jx] * (1 - ux) * uz + hh[jz + 1, jx + 1] * ux * uz)
                dh = hnew - hcur
                cap = max(-dh, min_cap) * speed * water * cap_k
                if sed > cap or dh > 0:
                    amt = min(dh, sed) if dh > 0 else (sed - cap) * dep_k
                    sed -= amt
                    hh[iz, ix] += amt * (1 - fx) * (1 - fz)
                    hh[iz, ix + 1] += amt * fx * (1 - fz)
                    hh[iz + 1, ix] += amt * (1 - fx) * fz
                    hh[iz + 1, ix + 1] += amt * fx * fz
                else:
                    amt = min((cap - sed) * erode_k, -dh)
                    # yarıçaplı fırça: tek noktada çukur açmasın
                    tot = 0.0
                    for oz in range(-rad, rad + 1):
                        for ox in range(-rad, rad + 1):
                            d = np.sqrt(ox * ox + oz * oz)
                            if d <= rad:
                                tot += rad - d
                    for oz in range(-rad, rad + 1):
                        for ox in range(-rad, rad + 1):
                            d = np.sqrt(ox * ox + oz * oz)
                            px_ = ix + ox
                            pz_ = iz + oz
                            if d <= rad and 0 <= px_ < W_ and 0 <= pz_ < H_:
                                hh[pz_, px_] -= amt * (rad - d) / tot
                    sed += amt
                speed = np.sqrt(max(speed * speed + dh * -1.0 * grav * 0.1, 0.0))
                water *= (1 - evap)
                x = nx
                z = nz
        return done


if njit:
    print('erozyon…')
    _m = smoothstep(10, 120, mtn).astype(np.float32)
    _hh = h.astype(np.float32).copy()
    _n = _droplets(_hh, _m, 900000, 7)
    h = h + ndimage.gaussian_filter(_hh - h, 0.8) * _m
    print('  damla', _n)
    del _hh, _m
REG['golden'] = np.clip(golden / 150, 0, 1)
REG['alps'] = np.clip(alps / 200, 0, 1)

# Atalar Geçidi: orta sıradağı kesen geçit
pass_line = [(3950, 280), (4350, 300), (4750, 350)]
pd = poly_dist(pass_line)
pass_h = 70 + n_mid * 3
h = np.where(pd < 190, h * smoothstep(50, 180, pd) + pass_h * (1 - smoothstep(50, 180, pd)), h)
REG['pass'] = smoothstep(240, 80, pd)

# Kum Denizi (çöl): kumul dalgaları
desert = smoothstep(1.03, 0.86, ell(2850, -250, 1250, 1500))
dunes = (np.sin((XX * 0.8 + ZZ * 0.6) / 42 + fbm(6, 18, 3) * 3) * 0.5 + 0.5) * 8 + fbm(7, 40, 3) * 3.5
h = h * (1 - desert) + (14 + dunes + n_lo * 7) * desert
REG['desert'] = desert
# Çorak Topraklar (şehirle çöl arası)
bad = smoothstep(1.02, 0.85, ell(1150, -150, 480, 720)) * (1 - desert)
REG['bad'] = bad
# Kızıl Kanyon: kırmızı yayla + derin kanyon
canyon_reg = smoothstep(1.2, 0.62, ell(2050, -2250, 700, 460))
canyon_line = [(1350, -1950), (1750, -2150), (2150, -2330), (2600, -2480), (2900, -2600)]
cd = poly_dist(canyon_line)
plateau = 82 + n_mid * 6
cut = smoothstep(80, 30, cd)
h = h * (1 - canyon_reg) + (plateau * (1 - cut) + (16 + n_mid * 2) * cut) * canyon_reg
REG['canyon'] = canyon_reg
# Ak Huş Ormanı (karlı)
birch = smoothstep(1.02, 0.86, ell(450, -2450, 760, 760))
h = h * (1 - birch * 0.35) + (46 + n_mid * 8) * birch * 0.35
REG['birch'] = birch
REG['glacier'] = smoothstep(1.03, 0.84, ell(800, -3900, 750, 520))
# Hayalet Korusu (ölü ağaçlar, sis)
REG['haunt'] = smoothstep(1.03, 0.82, ell(1700, -3120, 420, 330))
# Doğu Ormanları, Sakin Orman, Güney Tepeleri
REG['east'] = smoothstep(1.1, 0.72, ell(5350, -200, 820, 2300))
REG['forest'] = smoothstep(1.1, 0.7, ell(3050, 1750, 460, 540))
REG['tail'] = smoothstep(1.1, 0.7, ell(1700, 5150, 900, 450))
REG['dark'] = smoothstep(560, 380, np.hypot(XX + 120, ZZ - 3480))
REG['dark'] = np.maximum(REG['dark'], smoothstep(40, 10, cw_d) * 0.6)

# ------------------------------------------------------------------ simge yapılar için düz alanlar (pad)
PADS = []   # x, z, iç yarıçap, dış yarıçap, y


def pad(x, z, r0, r1, y):
    PADS.append([x, z, r0, r1, y])


# Kasırga Manastırı: ovadan tek başına yükselen sivri kaya kulesi; zirvesi düz, yanında ikiz kule (köprüyle bağlı),
# eteğinde basamak basamak pirinç tarlaları. Merdiven batı eteğinden kulenin çevresinde kıvrılarak çıkar.
dm = np.hypot(XX - MON[0], ZZ - MON[1])
# ova: kulenin çevresindeki sırtlar alçaltılır, etekten denize doğru hafif inen arazi
low = 8.0 + 32.0 * smoothstep(950, 262, dm) + n_mid * 3.0 + n_lo * 6.0 * smoothstep(250, 500, dm)
bz = smoothstep(900, 600, dm)
h = h * (1 - bz) + low * bz
_ang = np.arctan2(ZZ - MON[1], XX - MON[0])
_sr = np.random.default_rng(31)
_strat = sum(np.sin(k * _ang + _sr.uniform(0, 6.283)) / k for k in (5, 7, 11, 13, 17, 23, 31, 41))
_strat = _strat / np.abs(_strat).max() * 0.6 + 0.6 * np.sin(2 * _ang + 1.1) + 0.45 * np.sin(3 * _ang + 4.0) + n_hi * 0.5


def pillar_h(d, top_r, base_r, rise, ex, strat, tier=38.0):
    """kule profili: d < top_r düz zirve. Yüzey üst üste binen dik kaya kademeleri (tier m) ve aralarında
    yosunlu raflardan oluşur (çamlar burada biter); raf genişliği açıya göre değişir, ince kaya kuşakları üstte."""
    d_eff = np.where(d < top_r + 4, d, top_r + 4 + (d - top_r - 4) * (1 + 0.1 * strat))
    t = np.clip((d_eff - top_r) / (base_r - top_r), 0, 1)
    p = rise * (1 - t) ** ex
    fr = (p / tier) % 1.0
    edge = 0.5 + 0.12 * np.clip(strat, -1.5, 1.5)
    big = np.floor(p / tier) * tier + tier * smoothstep(edge, edge + 0.3, fr)
    q = p + (big - p) * 0.85
    ts = 7.0
    fr2 = (q / ts) % 1.0
    band = np.floor(q / ts) * ts + ts * smoothstep(0.3, 0.7, fr2)
    q = q + (band - q) * 0.25
    return np.where(d < top_r + 4, p, np.minimum(q, rise))


near = dm < 300
h = np.where(near, np.maximum(h, MON_BASE + pillar_h(dm, 45.0, 260.0, MON_RISE, 1.35, _strat)), h)
h = np.where(dm < 45, MON[2], h)
# ikiz kule: güneydoğuda, arada ~90 m boşluk
_td = np.array([3800.0 - MON[0], 2450.0 - MON[1]]); _td /= np.linalg.norm(_td)
TWIN = (MON[0] + _td[0] * 172.0, MON[1] + _td[1] * 172.0, MON[2] - 35.0)
dt_ = np.hypot(XX - TWIN[0], ZZ - TWIN[1])
_ang2 = np.arctan2(ZZ - TWIN[1], XX - TWIN[0])
_strat2 = sum(np.sin(k * _ang2 + _sr.uniform(0, 6.283)) / k ** 0.7 for k in (4, 7, 9, 15, 21, 29))
_strat2 = _strat2 / np.abs(_strat2).max() * 0.6 + 0.5 * np.sin(2 * _ang2 + 2.3) + n_hi * 0.5
h = np.where(dt_ < 130, np.maximum(h, MON_BASE + pillar_h(dt_, 25.0, 110.0, TWIN[2] - MON_BASE, 1.4, _strat2, 28.0)), h)
h = np.where(dt_ < 25, TWIN[2], h)
del _ang, _ang2, _strat, _strat2


def stair_route():
    """batıdaki etekten başlayıp kuzey → doğu → güney yönünde kulenin çevresinde dolanan merdiven yolu.
    eğim 0.55; her 25 m yükselişte 6 m düz sahanlık. (x, y, z) noktaları ~2 m arayla."""
    def r_at(y, th=None):
        # kule yüzeyinin o yükseklikteki yarıçapı (büyük girinti-çıkıntılar dahil, ince yarıklar hariç), 3 m içeride
        f = np.clip((y - MON_BASE) / MON_RISE, 0, 1)
        r = 45.0 + 215.0 * (1 - f ** (1 / 1.35))
        if th is not None and r > 49.0:
            lobe = 0.6 * math.sin(2 * th + 1.1) + 0.45 * math.sin(3 * th + 4.0)
            r = 49.0 + (r - 49.0) / (1 + 0.1 * lobe)
        return r - 3.0
    y, th = MON_BASE, math.pi
    pts = [(MON[0] + r_at(y, th) * math.cos(th), y, MON[1] + r_at(y, th) * math.sin(th))]
    since, flat_left, run = 0.0, 0.0, 0.0
    ds = 0.25
    while y < MON[2] - 1e-6:
        if flat_left > 0:
            flat_left -= ds
            dy = 0.0
        else:
            dy = min(0.55 * ds, MON[2] - y)
        y += dy
        since += dy
        r = r_at(y, th)
        th += ds / max(r, 20.0)
        run += ds
        last = flat_left <= 0 and since >= 25.0 and y < MON[2] - 10
        if run >= 2.0 or last or (flat_left > 0 and flat_left <= ds) or y >= MON[2] - 1e-6:
            pts.append((MON[0] + r * math.cos(th), y, MON[1] + r * math.sin(th)))
            run = 0.0
        if last:
            since, flat_left = 0.0, 6.0
    # son nokta zirve düzlüğünün içinde
    r = r_at(MON[2]) - 4.0
    pts.append((MON[0] + r * math.cos(th + 0.05), MON[2], MON[1] + r * math.sin(th + 0.05)))
    return pts


STAIR = stair_route()
print('merdiven', len(STAIR), 'nokta, tur', round((math.atan2(STAIR[-1][2] - MON[1], STAIR[-1][0] - MON[0]) - math.pi) / 6.283, 2))
pad(MON[0] - 275, MON[1], 10, 34, MON_BASE)          # merdivenin başladığı alan
# Pirinç Tarlaları: kulenin batısında, yamaçta kıvrımlı basamaklar (2.5 m)
RICE = (3050.0, 2420.0, 205.0)
dr_ = np.hypot(XX - RICE[0], ZZ - RICE[1])
# tarlalar alçak, kıvrımlı bir tepenin yamaçlarına basamaklanır (eş yükselti eğrileri tepeyi dolanır)
_ra = np.arctan2(ZZ - RICE[1], XX - RICE[0])
_drl = dr_ * (1 + 0.22 * np.sin(2 * _ra + 0.7) + 0.12 * np.sin(3 * _ra + 2.1))   # tepe yuvarlak değil, loblu
_hill = 34.0 * np.exp(-(_drl / 165.0) ** 2) * (0.8 + 0.4 * n_ridge) + fbm(62, 40, 2) * 3.0 * smoothstep(260, 120, dr_)
del _ra, _drl
h = h + _hill * smoothstep(320, 200, dr_)
del _hill
PIRINC = (2870.0, 2300.0)
pirinc_y = 12.0     # kıyı yolunun (~8 m) biraz üstünde: batı kapısı yola yumuşak iner, doğuda tarlalara çıkılır
pad(PIRINC[0], PIRINC[1], 62, 140, pirinc_y)
# Kızılfener Köyü: dağ yamacında; arkasında kızıl kaya duvarı
VIL = (3420.0, 3530.0, 0.0)
VIL_DIR = np.array([MON_OLD[0] - VIL[0], MON_OLD[1] - VIL[1]]) / math.hypot(MON_OLD[0] - VIL[0], MON_OLD[1] - VIL[1])   # yokuş yukarı (manastıra doğru)
vil_y = float(np.median(h[np.hypot(XX - VIL[0], ZZ - VIL[1]) < 130]))
print('köy yüksekliği', round(vil_y, 1))
h += cone(VIL[0] + VIL_DIR[0] * 170, VIL[1] + VIL_DIR[1] * 170, 110, 110) * (0.75 + 0.5 * n_ridge) * smoothstep(110, 160, np.hypot(XX - VIL[0], ZZ - VIL[1]))
VIL = (VIL[0], VIL[1], vil_y)
pad(VIL[0], VIL[1], 85, 150, vil_y)
# Çay Vadisi: kayalık vadi + şelale yarı
TEA = (2230.0, 4480.0, 26.0)
x_cliff = 2462 + 38 * np.sin(ZZ / 90.0) + fbm(51, 60, 2) * 12
cliff_z = smoothstep(4050, 4200, ZZ) * smoothstep(4900, 4750, ZZ)
h += 125 * smoothstep(-14, 14, XX - x_cliff) * cliff_z * (0.92 + 0.16 * n_ridge)
pad(TEA[0], TEA[1], 110, 190, TEA[2])
REG['tea'] = smoothstep(260, 140, np.hypot(XX - TEA[0], ZZ - TEA[1]))
# Kayıp Yılan Kenti: çölde kuma gömülü çukur
SNAKE = (3000.0, -150.0, 8.0)
pad(SNAKE[0], SNAKE[1], 190, 260, SNAKE[2])
# Rüzgâr Tapınağı (Hayalet Korusu)
WIND = (1700.0, -3120.0, 0.0)
# Işık Tapınağı: Karanlık Ada'daki dağın içinde, kayalarla çevrili sahanlık
LIGHT = (-150.0, 3380.0, 150.0)
dl = np.hypot(XX - LIGHT[0], ZZ - LIGHT[1])
ang = np.arctan2(ZZ - LIGHT[1], XX - LIGHT[0])
# çevresinde yüksek kaya halkası, güneydoğuda (patikanın girdiği yer) açıklık
gap = smoothstep(0.55, 0.25, np.abs(np.angle(np.exp(1j * (ang - 0.9)))))
ring = 95 * np.exp(-((dl - 70) / 26) ** 2) * (1 - gap * 0.92) * (0.8 + 0.3 * n_ridge)
h = np.where(dl < 140, np.maximum(h, LIGHT[2] - 2 + ring * smoothstep(40, 60, dl)), h)
pad(LIGHT[0], LIGHT[1], 42, 60, LIGHT[2])
# Sisliköy: koyun kıyısında kazık köy (kıyı şeridi alçak)
SISLI = (6230.0, 770.0, 0.0)
# Atalar Geçidi heykelleri
GECIT = (4350.0, 300.0, 0.0)

# şehir düzlüğü
cbox = np.maximum(np.abs(XX) - EDGE_X, 0), np.maximum(np.abs(ZZ) - EDGE_Z, 0)
cd_city = np.hypot(*cbox)
city_w = smoothstep(150, 30, cd_city)
h = h * (1 - city_w) + 0.0 * city_w
coastal_city = (XX < -EDGE_X + 1) & (XX > -EDGE_X - 72) & (np.abs(ZZ) < EDGE_Z + 50)
h = np.where(coastal_city, np.where(ZZ < 0, -0.6, np.clip(0.4 - (-EDGE_X - XX) * 0.022, -2, 0.4)), h)
quay_box = (XX < -EDGE_X + 1) & (XX > -EDGE_X - 90) & (ZZ < 4) & (ZZ > -EDGE_Z - 10)
h = np.where(quay_box, np.minimum(h, -0.6), h)

# taş geçit: dalgaların üstünde alçak kayalık sırt
cwh = 4.5 + n_mid * 1.5
h = np.where(cw_d < 26, np.maximum(h * (cw_d / 26), cwh * smoothstep(26, 8, cw_d)), h)

# pad'leri uygula (manastır hariç: kendi şekli var)
for x, z, r0, r1, y in PADS:
    if r1 <= 0:
        continue
    d = np.hypot(XX - x, ZZ - z)
    wgt = 1 - smoothstep(r0, r1, d)
    h = h * (1 - wgt) + y * wgt

# Pirinç basamakları köy pad'inden SONRA: köye inen yamaç da basamaklanır (pad rampası tarlaları yarıda kesmesin)
_wig = fbm(61, 26, 2) * 6.5
lev = np.floor((h + _wig) / 2.5) * 2.5
# basamak alanının sürekli alanı (u: basamak numarası + kesir) — su ve set kenarları bu düzgün eğrilerden çizilir
_ri0, _ri1 = int(px(RICE[0] - RICE[2])), int(px(RICE[0] + RICE[2])) + 2
_rj0, _rj1 = int(pz(RICE[1] - RICE[2])), int(pz(RICE[1] + RICE[2])) + 2
RICE_U = np.where(dr_[_rj0:_rj1, _ri0:_ri1] < RICE[2] - 5, (h + _wig)[_rj0:_rj1, _ri0:_ri1] / 2.5, -1.0).astype(np.float32)
rw = (1 - smoothstep(RICE[2] - 5, RICE[2] + 45, dr_)) * smoothstep(64, 92, np.hypot(XX - PIRINC[0], ZZ - PIRINC[1]))   # köy düzlüğü basamaklanmaz
h = np.where(dr_ < RICE[2] + 50, h * (1 - rw) + np.maximum(lev, 2.5) * rw, h)
del _wig, lev

# Eski Şehir: Huş Deresi'nin kanal olarak ortasından geçtiği düz sokak alanı (dere yatağı sonra oyulur)
OLD = (-150.0, -1500.0, 3.0)
OLD_SIZE = (260.0, 120.0)
OLD_YAW = math.atan2(-1350 - -1900, -620 - 250)      # derenin bu kesimdeki yönü
_u = (XX - OLD[0]) * math.cos(OLD_YAW) + (ZZ - OLD[1]) * math.sin(OLD_YAW)
_v = -(XX - OLD[0]) * math.sin(OLD_YAW) + (ZZ - OLD[1]) * math.cos(OLD_YAW)
_rd = np.hypot(np.maximum(np.abs(_u) - OLD_SIZE[0] / 2, 0), np.maximum(np.abs(_v) - OLD_SIZE[1] / 2, 0))
_w = 1 - smoothstep(0, 50, _rd)
h = h * (1 - _w) + OLD[2] * _w
del _u, _v, _rd, _w

# merdiven sahanlığı: yol boyunca kayaya ~9 m genişlikte basamak oyulur, dış kenarı dolguyla desteklenir
from scipy.spatial import cKDTree
_dense = []
for a, b in zip(STAIR[:-1], STAIR[1:]):
    n = max(1, int(math.hypot(b[0] - a[0], b[2] - a[2]) / 0.5))
    for k in range(n):
        t = k / n
        _dense.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t))
_dense.append(STAIR[-1])
_dense = np.array(_dense)
_i0, _i1 = int(px(MON[0] - 330)), int(px(MON[0] + 330)) + 1
_j0, _j1 = int(pz(MON[1] - 330)), int(pz(MON[1] + 330)) + 1
_sub = h[_j0:_j1, _i0:_i1]
_q = np.stack([XX[_j0:_j1, _i0:_i1].ravel(), ZZ[_j0:_j1, _i0:_i1].ravel()], 1)
_dd, _ii = cKDTree(_dense[:, [0, 2]]).query(_q, distance_upper_bound=30.0)
_dd = _dd.reshape(_sub.shape)
_yv = _dense[np.minimum(_ii, len(_dense) - 1), 1].reshape(_sub.shape)
_tw = MON_BASE + pillar_h(np.hypot(_dense[:, 0] - TWIN[0], _dense[:, 2] - TWIN[1]), 25.0, 110.0, TWIN[2] - MON_BASE, 1.4, 0.0, 28.0)
print('  merdiven: ikiz kule en çok', round(float((_tw - _dense[:, 1]).max()), 1), 'm yukarıda')
_sub = np.where(_dd <= 6.0, _yv, _sub)
# iki yanda kaya kesiği en çok ~72°: oyuk yolun dibinde ızgara üçgenleri yola taşmaz
_sub = np.where((_dd > 6.0) & (_dd < 30) & (_sub > _yv), np.minimum(_sub, _yv + (_dd - 6.0) * 3.0), _sub)
_sub = np.where((_dd > 6.0) & (_dd < 12) & (_sub < _yv), np.maximum(_sub, _yv - (_dd - 6.0) * 2.2), _sub)
h[_j0:_j1, _i0:_i1] = _sub
stair_g = np.zeros((H, W), np.float32)            # merdiven sahanlığı: çakıl zemin
stair_g[_j0:_j1, _i0:_i1] = smoothstep(8.5, 5.5, np.minimum(_dd, 99.0))
del _q, _dd, _ii, _yv, _sub, _dense

# deniz tabanı + kumsal
sea_floor = SEA - 1.0 - np.clip(dout * 0.05, 0, 40)
beach = smoothstep(40, 0, din) * (1 - smoothstep(60, 140, mtn))
h = np.where(land, h * (1 - beach) + np.clip(h, 0.2, 1.4) * beach, sea_floor)
h = np.where(land & (din < 10), np.minimum(h, 0.3), h)
# Sisliköy kıyısı sığ: kazıklar suya otursun
sis_d = np.hypot(XX - SISLI[0], ZZ - SISLI[1])
h = np.where((sis_d < 230) & ~land, np.maximum(h, SEA - 3.5), h)

# ------------------------------------------------------------------ nehirler (yatak oyulur, su şeridi ayrı çizilir)
print('nehirler…')


def sample_h(x, z):
    fx, fz = px(x), pz(z)
    return float(ndimage.map_coordinates(h, [[fz], [fx]], order=1)[0])


def densify(pts, step=8.0, smooth=3):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(L / step))
        for k in range(n):
            t = k / n
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    out.append(pts[-1])
    sm = out
    for _ in range(smooth + 1):
        sm = [sm[0]] + [((sm[i - 1][0] + 2 * sm[i][0] + sm[i + 1][0]) / 4, (sm[i - 1][1] + 2 * sm[i][1] + sm[i + 1][1]) / 4) for i in range(1, len(sm) - 1)] + [sm[-1]]
    return sm


RIVERS = []


def snap_old_town(p):
    """Eski Şehir içinde dere sokak ekseni üstüne düz çekilir (kanal), uçlarda 80 m'de eski yatağına döner"""
    ca, sa = math.cos(OLD_YAW), math.sin(OLD_YAW)
    out = []
    for x, z in p:
        u = (x - OLD[0]) * ca + (z - OLD[1]) * sa
        v = -(x - OLD[0]) * sa + (z - OLD[1]) * ca
        k = 1 - float(smoothstep(OLD_SIZE[0] / 2, OLD_SIZE[0] / 2 + 80, abs(u)))
        v *= 1 - k
        out.append((OLD[0] + u * ca - v * sa, OLD[1] + u * sa + v * ca))
    return out


def river(name, pts, width, end_y=SEA, snap=None, cut=False):
    p = densify(pts, 10.0, 4)
    if snap:
        p = snap(p)
    ys = np.array([sample_h(x, z) for x, z in p])
    ys = np.convolve(np.pad(ys, 6, mode='edge'), np.ones(13) / 13, mode='same')[6:-6]
    ys[-1] = end_y
    for i in range(len(ys) - 2, -1, -1):          # akış yönünde hep inen
        if cut:                                    # aşağıdaki tepeyi yararak geçer (su yukarıdaki düzlüğün altında kalır)
            break
        ys[i] = max(ys[i], ys[i + 1] + 0.02)
    for i in range(1, len(ys)):
        ys[i] = min(ys[i], ys[i - 1])
    ys = np.maximum(ys - 2.0, end_y)              # su yüzeyi araziden biraz aşağıda
    RIVERS.append({'name': name, 'width': width, 'pts': [[round(x, 2), round(float(y), 2), round(z, 2)] for (x, z), y in zip(p, ys)]})
    return p, ys


def carve(p, ys, width, depth=2.2):
    half = width * 0.5
    for (ax, az), (bx, bz), ya, yb in zip(p[:-1], p[1:], ys[:-1], ys[1:]):
        x0i = int(max(0, px(min(ax, bx) - width * 2)))
        x1i = int(min(W - 1, px(max(ax, bx) + width * 2))) + 1
        z0i = int(max(0, pz(min(az, bz) - width * 2)))
        z1i = int(min(H - 1, pz(max(az, bz) + width * 2))) + 1
        sx, sz = XX[z0i:z1i, x0i:x1i], ZZ[z0i:z1i, x0i:x1i]
        dx, dz = bx - ax, bz - az
        L2 = dx * dx + dz * dz + 1e-9
        t = np.clip(((sx - ax) * dx + (sz - az) * dz) / L2, 0, 1)
        d = np.hypot(sx - (ax + t * dx), sz - (az + t * dz))
        yy = ya + (yb - ya) * t
        bed = yy - depth * (1 - smoothstep(0, half, d))
        bank = yy + 0.6 + (d - half) * 0.35
        tgt = np.where(d < half, bed, np.minimum(bank, h[z0i:z1i, x0i:x1i]))
        wgt = 1 - smoothstep(half, half * 3.2, d)
        sub = h[z0i:z1i, x0i:x1i]
        h[z0i:z1i, x0i:x1i] = np.where(wgt > 0, np.minimum(sub, sub * (1 - wgt) + tgt * wgt), sub)


rp, ry = river('Gümüş Nehir', [(4650, -3550), (4950, -2900), (5250, -2100), (5500, -1400), (5800, -900), (6150, -600), (6640, -420)], 26.0)
carve(rp, ry, 26.0)
rp2, ry2 = river('Huş Deresi', [(1000, -3350), (800, -2900), (520, -2450), (250, -1900), (-150, -1500), (-620, -1350), (-760, -1330)], 16.0,
                 snap=snap_old_town, cut=True)
carve(rp2, ry2, 16.0, 1.8)
# Eski Şehir kanalı: dere yatağının yamaçları sokak düzlüğüne geri doldurulur, kanal dik duvarlı (duvarlar modelde)
CANAL_W = 17.0
_ca, _sa = math.cos(OLD_YAW), math.sin(OLD_YAW)
_u = (XX - OLD[0]) * _ca + (ZZ - OLD[1]) * _sa
_v = -(XX - OLD[0]) * _sa + (ZZ - OLD[1]) * _ca
_in = (np.abs(_u) < OLD_SIZE[0] / 2) & (np.abs(_v) < OLD_SIZE[1] / 2)
_wy = float(min(y for (x_, z_), y in zip(rp2, ry2) if abs((x_ - OLD[0]) * _ca + (z_ - OLD[1]) * _sa) < OLD_SIZE[0] / 2))
# yatak duvarların bir hücre ötesine kadar oyulur: ızgara eğimi kanalın içinde değil, rıhtım taşının altında kalır
_bed = CANAL_W / 2 + STEP * 1.45
h = np.where(_in & (np.abs(_v) >= _bed), OLD[2], h)
h = np.where(_in & (np.abs(_v) < _bed), np.minimum(h, _wy - 1.6), h)
del _u, _v, _in
# Çay Vadisi deresi: şelalenin dibinden koya
FALL = (2430.0, 4470.0)                              # şelalenin düştüğü yer
FALL_TOP = sample_h(2510, 4480)
rp3, ry3 = river('Çay Deresi', [(FALL[0], FALL[1]), (2300, 4420), (2150, 4300), (1950, 4120), (1700, 3950)], 12.0)
carve(rp3, ry3, 12.0, 1.5)
WATERFALLS = [{'top': [2512.0, round(FALL_TOP + 2.0, 2), 4480.0], 'bottom': [FALL[0], round(float(ry3[0]), 2), FALL[1]], 'width': 18.0}]

# ------------------------------------------------------------------ yollar
print('yollar…')


def profile(pts, grade=0.09, fixed=None):
    ys = np.array([sample_h(x, z) for x, z in pts])
    ys = np.maximum(ys, 1.0)
    n = len(ys)
    fix = {}
    if fixed:
        for i, y in fixed.items():
            fix[i if i >= 0 else n + i] = y
    k = 9
    ys2 = np.convolve(np.pad(ys, k, mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), mode='same')[k:-k]
    for i, y in fix.items():
        ys2[i] = y
    L = [0.0]
    for a, b in zip(pts[:-1], pts[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for _ in range(6):  # eğim sınırı (sabit noktalar değişmez)
        for i in range(1, n):
            if i in fix:
                continue
            ys2[i] = np.clip(ys2[i], ys2[i - 1] - grade * (L[i] - L[i - 1]), ys2[i - 1] + grade * (L[i] - L[i - 1]))
        for i in range(n - 2, -1, -1):
            if i in fix:
                continue
            ys2[i] = np.clip(ys2[i], ys2[i + 1] - grade * (L[i + 1] - L[i]), ys2[i + 1] + grade * (L[i + 1] - L[i]))
    return ys2


ROADS = []


def road(name, pts, width=11.0, kind='yol', grade=0.09, fixed=None, start_city=True):
    p = densify(pts)
    fx = {0: 0.0} if start_city else {}
    if fixed:
        fx.update(fixed)
    ys = profile(p, grade, fx)
    L = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p[:-1], p[1:]))
    mx = max(abs(ys[i + 1] - ys[i]) / max(1e-3, math.hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1])) for i in range(len(p) - 1))
    print('  yol %-16s %5.0f m  %6.1f → %6.1f  en dik %.2f' % (name, L, ys[0], ys[-1], mx))
    ROADS.append({'name': name, 'kind': kind, 'width': width, 'pts': [[round(x, 2), round(float(y), 2), round(z, 2)] for (x, z), y in zip(p, ys)]})


# Doğu Otoyolu: Neokent → Çorak Topraklar → Kum Denizi → Atalar Geçidi → Doğu Ormanları → Sisliköy
road('Doğu Otoyolu', [(EDGE_X, 0), (800, 20), (1300, -60), (1900, -40), (2500, 120), (2850, 200), (3400, 260), (3950, 280),
                      (4350, 300), (4750, 350), (5200, 420), (5650, 560), (5950, 700), (6080, 760)], 15.0, 'otoyol', 0.07)
# Kayıp Yılan Kenti sapağı
road('Kum Yolu', [(2850, 200), (2950, 60), (3000, -20)], 10.0, 'yol', 0.08, {-1: SNAKE[2] + 0.3}, start_city=False)
# Kuzey Yolu: Neokent → Ak Huş Ormanı → Hayalet Korusu → Rüzgâr Tapınağı → Kızıl Kanyon → çöl
road('Kuzey Yolu', [(80, -EDGE_Z), (120, -900), (260, -1500), (420, -2100), (600, -2650), (900, -3000), (1300, -3150), (1600, -3150)],
     12.0, 'yol', 0.09)
road('Kanyon Yolu', [(420, -2100), (900, -2050), (1400, -2000), (1800, -2180), (2250, -2350), (2700, -2400), (3000, -2100), (3100, -1500),
                     (2950, -900), (2850, -500)], 11.0, 'yol', 0.09, start_city=False)
# Güney Yolu: Neokent → koy kıyısı → Sakin Orman → Kızılfener Köyü (+ çay vadisi sapağı)
road('Güney Yolu', [(360, EDGE_Z), (700, 760), (1250, 760), (1900, 880), (2500, 1150), (2750, 1600), (2800, 2150), (2720, 2650),
                    (2860, 3020), (3060, 3250), (3200, 3360), (VIL[0] - VIL_DIR[0] * 95, VIL[1] - VIL_DIR[1] * 95)], 12.0, 'yol', 0.1, {-1: vil_y + 0.2})
road('Çay Yolu', [(2720, 2650), (2620, 3100), (2560, 3600), (2450, 4000), (2250, 4250), (2120, 4380), (TEA[0] - 88, TEA[1] - 4)], 9.0, 'yol', 0.1,
     {-1: TEA[2] + 0.2}, start_city=False)
# Karanlık Ada patikası: güney kuyruğundan taş geçide ve dağın içindeki tapınağa
road('Gölge Patikası', [(1250, 5000), (900, 4700), (600, 4450), (470, 4300), (330, 4140), (180, 3990), (40, 3820), (60, 3660), (-20, 3560),
                        (LIGHT[0] + 55, LIGHT[1] + 45), (LIGHT[0] + 20, LIGHT[1] + 15)], 5.0, 'patika', 0.16,
     {-1: LIGHT[2] + 0.2}, start_city=False)
# Pirinç Tarlaları köyünün doğu kapısından tepenin güney eteğini dolanıp merdivenin başına çıkan patika
road('Pirinç Patikası', [(PIRINC[0] + 66, PIRINC[1]), (2945, 2255), (2952, 2200), (2985, 2150), (3100, 2120), (3230, 2140), (3300, 2220), (3305, 2380),
                          (3295, 2500), (MON[0] - 262, MON[1])],
     4.0, 'patika', 0.16, {0: pirinc_y + 0.05, -1: MON_BASE + 0.05}, start_city=False)
road('Kuyruk Yolu', [(2450, 4000), (2050, 4120), (1750, 4450), (1500, 4800), (1250, 5000)], 9.0, 'yol', 0.1, start_city=False)
# Sahil yolu (koy kıyısı, şehrin güneyi)
road('Sahil Yolu', [(-300, EDGE_Z), (-260, 700)], 9.0, 'yol', 0.08)
# köprü: şehrin kuzeybatısından Güvenlikli Ada'ya
BRIDGE = [(-480, -EDGE_Z), (-480, -520), (-560, -640), (-760, -830), (-1060, -1060), (-1210, -1180)]
bp = densify(BRIDGE, 8, 2)
by = []
Lb = [0.0]
for a, b in zip(bp[:-1], bp[1:]):
    Lb.append(Lb[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
tot = Lb[-1]
for L in Lb:
    t = L / tot
    by.append(min(16.0, 16.0 * min(1, t / 0.15)) if t < 0.5 else min(16.0, 3.0 + 13.0 * min(1, (1 - t) / 0.12)))
ROADS.append({'name': 'Kızıl Köprü', 'kind': 'kopru', 'width': 13.0, 'pts': [[round(x, 2), round(y, 2), round(z, 2)] for (x, z), y in zip(bp, by)]})

# yolları araziye oy (yarma/dolgu)
best_w = np.zeros((H, W))
best_h = np.zeros((H, W))
for r in ROADS:
    if r['kind'] == 'kopru':
        continue
    pts = r['pts']
    half = r['width'] * 0.5
    for a, b in zip(pts[:-1], pts[1:]):
        x0i = int(max(0, px(min(a[0], b[0]) - 40)))
        x1i = int(min(W - 1, px(max(a[0], b[0]) + 40))) + 1
        z0i = int(max(0, pz(min(a[2], b[2]) - 40)))
        z1i = int(min(H - 1, pz(max(a[2], b[2]) + 40))) + 1
        sx, sz = XX[z0i:z1i, x0i:x1i], ZZ[z0i:z1i, x0i:x1i]
        dx, dz = b[0] - a[0], b[2] - a[2]
        L2 = dx * dx + dz * dz + 1e-9
        t = np.clip(((sx - a[0]) * dx + (sz - a[2]) * dz) / L2, 0, 1)
        d = np.hypot(sx - (a[0] + t * dx), sz - (a[2] + t * dz))
        yy = a[1] + (b[1] - a[1]) * t
        w = 1 - smoothstep(half + 2, half + (14 if r['kind'] in ('patika', 'dag') else 22), d)
        sel = w > best_w[z0i:z1i, x0i:x1i]
        best_w[z0i:z1i, x0i:x1i] = np.where(sel, w, best_w[z0i:z1i, x0i:x1i])
        best_h[z0i:z1i, x0i:x1i] = np.where(sel, yy - 0.3, best_h[z0i:z1i, x0i:x1i])
# manastır kayasının altı ve köy/vadi pad'leri yol oyuğundan etkilenmesin
keep = (dm < 26)
h = np.where(keep, h, h * (1 - best_w) + best_h * best_w)
road_mask = best_w > 0.85

# ------------------------------------------------------------------ bölgeler
REGIONS = [  # kimlik, ad, etiket konumu
    (1, 'Neokent', (0, 0)), (2, 'Erişilmez Dağlar', (4150, 3650)), (3, 'Rüzgârlı Zirveler', (3100, -4300)),
    (4, 'Altın Doruklar', (5150, -3250)), (5, 'Çorak Topraklar', (1150, -150)), (6, 'Kum Denizi', (2700, -700)),
    (7, 'Kızıl Kanyon', (2050, -2300)), (8, 'Orta Sıradağlar', (4400, -1300)), (9, 'Atalar Geçidi', (4350, 300)),
    (10, 'Ak Huş Ormanı', (450, -2450)), (11, 'Buzul Düzlükleri', (800, -3900)), (12, 'Sisliköy', (6230, 770)),
    (13, 'Sakin Orman', (3050, 1750)), (14, 'Çay Vadisi', (2230, 4480)), (15, 'Ruhlar Koyu', (5500, 4350)),
    (16, 'Güvenlikli Ada', (-1350, -1300)), (17, 'Örümcek Adası', (1450, 2480)), (18, 'Ateş Adaları', (-1750, 1800)),
    (19, 'Güney Tepeleri', (1700, 5150)), (20, 'Doğu Ormanları', (5350, -900)), (21, 'Yeşil Ovalar', (1800, 1500)),
    (22, 'Karanlık Ada', (-160, 3480)), (23, 'Hayalet Korusu', (1700, -3120)), (24, 'Kızılfener Köyü', (3180, 3180)),
    (25, 'Batı Kıyısı', (-450, -1600)), (26, 'Hilal Koyu', (900, 2300)), (0, 'Açık Deniz', (0, 0))]
reg = np.zeros((H, W), np.uint8)
reg[land] = 21
reg[land & (XX < 300) & (ZZ < -500)] = 25
reg[(REG['tail'] > 0.5) & land] = 19
reg[(REG['east'] > 0.5) & land] = 20
reg[(REG['forest'] > 0.5) & land] = 13
reg[(south > 120) & land] = 2
reg[(central > 120) & land] = 8
reg[(alps > 140) & land] = 3
reg[(REG['glacier'] > 0.5) & land] = 11
reg[(REG['golden'] > 0.35) & land] = 4
reg[(REG['birch'] > 0.5) & land] = 10
reg[(REG['haunt'] > 0.5) & land] = 23
reg[(REG['bad'] > 0.5) & land] = 5
reg[(REG['desert'] > 0.5) & land] = 6
reg[(REG['canyon'] > 0.5) & land] = 7
reg[(REG['pass'] > 0.5) & land & (np.abs(XX - 4350) < 400)] = 9
reg[(REG['tea'] > 0.5) & land] = 14
reg[(np.hypot(XX - VIL[0], ZZ - VIL[1]) < 200) & land] = 24
reg[(np.hypot(XX - SISLI[0], ZZ - SISLI[1]) < 300)] = 12
reg[(np.hypot(XX - 5500, ZZ - 4350) < 500) & (ZZ > 3900)] = 15
for nm, cx, cz, r in ISLANDS:
    idx = {'ada': 16, 'orumcek': 17, 'atesA': 18, 'atesB': 18, 'atesC': 18, 'karanlik': 22}.get(nm, 0)
    if idx:
        reg[(np.hypot(XX - cx, ZZ - cz) < r + 60) & land] = idx
reg[(cw_d < 30) & land] = 22
bay = ~land & (XX > -700) & (XX < 2800) & (ZZ > 850) & (ZZ < 4500)
reg[bay] = 26
reg[(np.abs(XX) < EDGE_X + 75) & (np.abs(ZZ) < EDGE_Z + 60)] = 1

# ------------------------------------------------------------------ zemin rengi (sade, renkli, hafif çizgi film)
print('renkler…')
gy, gx = np.gradient(h, STEP)
slope = np.hypot(gx, gy)
C = np.zeros((H, W, 3))
# çimen: doğal (fosforlu değil) yeşil; geniş lekelerde zeytin/sarımsı tonlar
_olive = np.clip(smoothstep(-0.2, 0.5, n_lo), 0, 1)[..., None] * 0.55
grass = np.stack([0.29 + n_mid * 0.04, 0.45 + n_mid * 0.05, 0.18 + n_mid * 0.025], -1)
grass = grass * (1 - _olive) + np.array([0.38, 0.43, 0.2]) * _olive
del _olive
dry = np.array([0.66, 0.58, 0.34])
sand = np.array([0.92, 0.84, 0.62])
dsand = np.array([0.86, 0.64, 0.38])
rock = np.array([0.46, 0.43, 0.40])
red = np.array([0.70, 0.36, 0.22])
gold = np.array([0.86, 0.68, 0.32])
snow = np.array([0.95, 0.96, 0.99])
forest = np.array([0.22, 0.40, 0.18])
deep_forest = np.array([0.16, 0.30, 0.16])
haunt = np.array([0.42, 0.44, 0.36])
darkc = np.array([0.24, 0.22, 0.27])
tea = np.array([0.55, 0.68, 0.22])
autumn = np.array([0.70, 0.55, 0.24])


def mix(C, col, w):
    w = np.clip(w, 0, 1)[..., None]
    return C * (1 - w) + col * w


C[:] = grass
C = mix(C, dry, REG['bad'])
C = mix(C, forest, REG['forest'] * 0.8 + REG['tail'] * 0.3)
C = mix(C, deep_forest, REG['east'] * 0.85)
C = mix(C, dsand, REG['desert'])
cr = np.clip(REG['canyon'] * smoothstep(0.1, 0.4, slope) + REG['canyon'] * 0.6, 0, 1)
C = mix(C, red, cr)
C = mix(C, haunt, REG['haunt'])
C = mix(C, darkc, REG['dark'])
C = mix(C, tea, REG['tea'] * 0.9)
vil_w = smoothstep(260, 120, np.hypot(XX - VIL[0], ZZ - VIL[1]))
# Pirinç köyü avlusu: toprak zemin, yer yer çimen
pir_w = smoothstep(58, 44, np.hypot(XX - PIRINC[0], ZZ - PIRINC[1])) * (0.55 + 0.45 * smoothstep(-0.1, 0.3, n_hi))
C = mix(C, np.array([0.50, 0.43, 0.32]), pir_w)
_ou = (XX - OLD[0]) * math.cos(OLD_YAW) + (ZZ - OLD[1]) * math.sin(OLD_YAW)
_ov = -(XX - OLD[0]) * math.sin(OLD_YAW) + (ZZ - OLD[1]) * math.cos(OLD_YAW)
old_w = smoothstep(14, 0, np.hypot(np.maximum(np.abs(_ou) - OLD_SIZE[0] / 2, 0), np.maximum(np.abs(_ov) - OLD_SIZE[1] / 2, 0)))
C = mix(C, np.array([0.48, 0.42, 0.33]), old_w * 0.85)
del _ou, _ov
C = mix(C, autumn, vil_w * 0.4)
rk = np.clip(smoothstep(0.55, 1.0, slope) + smoothstep(220, 360, h) * 0.45 * smoothstep(260, 380, dm), 0, 1)   # kulenin rafları yosunlu
gk = np.clip(REG['golden'] * 0.9, 0, 1)[..., None]
rockcol = rock * (1 - gk) + gold * gk
rockcol = rockcol * (1 - cr[..., None]) + red * cr[..., None]
redwall = smoothstep(220, 100, np.hypot(XX - (VIL[0] + VIL_DIR[0] * 170), ZZ - (VIL[1] + VIL_DIR[1] * 170))) * smoothstep(0.35, 0.7, slope)
rockcol = rockcol * (1 - redwall[..., None]) + np.array([0.46, 0.27, 0.21]) * redwall[..., None]
dkk = np.clip(REG['dark'], 0, 1)[..., None]
rockcol = rockcol * (1 - dkk) + np.array([0.20, 0.18, 0.24]) * dkk
C = mix(C, rockcol, rk)
patch = smoothstep(-0.15, 0.25, fbm(61, 50, 3))
sn = np.clip(smoothstep(330, 400, h + n_mid * 25) + REG['birch'] * (0.55 + 0.4 * patch) + REG['glacier'] * 0.95
             + smoothstep(230, 300, h) * (alps > 120) + smoothstep(300, 360, h + n_mid * 20) * (south > 80), 0, 1)
sn = sn * (1 - smoothstep(0.95, 1.4, slope) * 0.5) * (0.35 + 0.65 * smoothstep(250, 520, dm)) * (1 - np.clip(REG['golden'] * 1.5, 0, 1)) * (1 - REG['desert'])
sn = sn * smoothstep(330, 430, dm)                 # manastır kulesi karsız
C = mix(C, snow, sn)
bch = (land & (din < 45) & (h < 2.2) & (reg != 1) & (REG['dark'] < 0.5))
C = mix(C, sand, bch * 1.0)
C = np.where(land[..., None], C, np.array([0.55, 0.5, 0.4]))
dirt = np.array([0.45, 0.38, 0.29])
rs = smoothstep(0.85, 0.55, best_w) * (best_w > 0.3)
C = mix(C, dirt, rs * 0.6)
C = mix(C, np.array([0.55, 0.52, 0.47]), stair_g)
A = np.clip(rk + (REG['canyon'] * 0.3), 0, 1)

# zemin türü ağırlıkları (gerçek dokular için; 8 m): renklerle aynı sırada karıştırılır
GROUND_TYPES = ['cimen', 'orman', 'toprak', 'col', 'kumsal', 'kar', 'kizil', 'catlak', 'cakil', 'volkan', 'altin', 'kaya']
GW8, GH8 = (W + 1) // 2, (H + 1) // 2
Wt = np.zeros((GH8, GW8, len(GROUND_TYPES)), np.float32)
Wt[..., 0] = 1.0


def mixw(idx, w):
    w = np.clip(w[::2, ::2], 0, 1).astype(np.float32)[..., None]
    one = np.zeros(len(GROUND_TYPES), np.float32)
    one[idx] = 1.0
    Wt[:] = Wt * (1 - w) + one * w


gi = GROUND_TYPES.index
mixw(gi('catlak'), REG['bad'])
mixw(gi('orman'), REG['forest'] * 0.8 + REG['tail'] * 0.3 + REG['east'] * 0.85)
mixw(gi('col'), REG['desert'])
mixw(gi('kizil'), cr)
mixw(gi('toprak'), REG['haunt'] * 0.8 + vil_w * 0.3 + pir_w * 0.85)
mixw(gi('cakil'), old_w * 0.8)
mixw(gi('volkan'), REG['dark'])
mixw(gi('kaya'), rk * (1 - np.clip(REG['golden'] * 1.2, 0, 1)) * (1 - cr) * (1 - REG['dark']))
mixw(gi('altin'), rk * np.clip(REG['golden'] * 1.2, 0, 1))
mixw(gi('kar'), sn)
mixw(gi('kumsal'), bch * 1.0)
mixw(gi('toprak'), rs * 0.7)
mixw(gi('cakil'), stair_g)
Wt /= np.maximum(Wt.sum(-1, keepdims=True), 1e-6)
Wq = np.round(Wt * 255).astype(np.uint8)
del Wt

# ------------------------------------------------------------------ şehir: bloklar, parseller, binalar
print('şehir…')
srng = np.random.default_rng(77)


def district(i, j):
    if i == -GX and j <= -1:
        return 'liman'
    if i == -GX:
        return 'sahil'
    if -GX + 1 <= i <= -GX + 3 and j <= 0:
        return 'eski'
    if j == -GZ and i <= -1:
        return 'eski'
    if i >= 2 and j <= -2:
        return 'tekno'
    if i >= 4 and j >= 0:
        return 'konut'
    if j == GZ - 1 and i >= 1:
        return 'konut'
    if 1 <= i <= 2 and 2 <= j <= 3:
        return 'lunapark'
    if -2 <= i <= 1 and -2 <= j <= 1:
        return 'merkez'
    return 'cadde'


DNAMES = {'merkez': 'Neon Bulvar', 'cadde': 'Neon Bulvar', 'eski': 'Eski Çarşı', 'liman': 'Liman', 'tekno': 'Teknoloji Merkezi',
          'konut': 'Doğu Konutları', 'sahil': 'Sahil', 'lunapark': 'Neon Lunapark'}
SIGNS = ['ERİŞTE', 'KAFE', 'OTEL', 'ÇAY', 'SUSHİ', 'ARCADE', 'BUTİK', 'ECZANE', 'RAMEN', 'KARAOKE', 'TEKNO', 'MANGA', 'BAR',
         'LOKUM', 'DÖNER', 'SİNEMA', 'PİDE', 'FIRIN', 'MARKET', 'OYUNCAK', 'KİTAP', 'SİMİT']
# önemli mekânlar: blok → (kimlik, ad, tür, iç mekân türü)
LANDMARKS = {(-4, -2): ('noodle', 'Noda Erişte Evi', 'food', 'restoran'), (-5, -1): ('weapons', 'Kılıç & Yıldız', 'weapons', 'silah'),
             (0, 1): ('boutique', 'Gölge Butik', 'clothes', 'butik'), (-1, 3): ('club', 'Neon Kulüp', 'club', 'kulup'),
             (-3, 1): ('police', 'Polis Merkezi', 'police', None), (3, -1): ('hospital', 'Hastane', 'hospital', None),
             (-3, 3): ('spray', 'Boya Atölyesi', 'spray', 'atolye'), (3, 1): ('dojo', "Turbo Tarık'ın Dojosu", 'dojo', 'dojo'),
             (4, -4): ('tower', 'Tekno Kule', 'tower', 'teknokule'), (1, -2): ('market', 'Kızıl Fener Market', 'food', 'market'),
             (-2, 0): ('bank', 'Ada Bankası', 'bank', None), (5, -2): ('arcade', 'Piksel Salonu', 'arcade', None),
             (-6, -3): ('cayevi', 'Demlenmiş Bilgelik', 'tea', 'cayevi')}
blocks = []
buildings = []
for i in range(-GX, GX):
    for j in range(-GZ, GZ):
        d = district(i, j)
        cx, cz = (i + 0.5) * CELL, (j + 0.5) * CELL
        b = {'i': i, 'j': j, 'd': d, 'c': [cx, cz]}
        blocks.append(b)
        if d == 'lunapark':
            continue
        lm = LANDMARKS.get((i, j))
        hh = BLOCK * 0.5
        if d == 'konut' and not lm:
            for gx_ in (-1, 1):
                for gz_ in (-1, 1):
                    w_, d_ = float(srng.uniform(10, 14)), float(srng.uniform(9, 12))
                    buildings.append({'c': [cx + gx_ * BLOCK * 0.25, cz + gz_ * BLOCK * 0.25], 's': [w_, d_], 'k': 'ev', 'd': d,
                                      'h': round(float(srng.uniform(5, 7.5)), 1), 'roof': int(srng.integers(0, 2))})
            continue
        if lm:
            if lm[0] == 'tower':
                lots = [(-hh + 6, -hh + 6, BLOCK - 12, BLOCK - 12)]
            elif lm[0] == 'cayevi':
                lots = [(-hh + 6, -hh + 6, BLOCK - 12, BLOCK - 12)]      # tek başına, çevresi bahçe
            else:
                lots = [(-hh, -hh, BLOCK, BLOCK * 0.55), (-hh, BLOCK * 0.55 - hh + 3, BLOCK * 0.5 - 1.5, BLOCK * 0.45 - 3),
                        (1.5, BLOCK * 0.55 - hh + 3, BLOCK * 0.5 - 1.5, BLOCK * 0.45 - 3)]
        else:
            lay = int(srng.integers(0, 3))
            if d in ('merkez', 'tekno'):
                lay = int(srng.choice([0, 3]))
            if d == 'liman':
                lay = 1
            if lay == 0:
                q = BLOCK * 0.5 - 2
                lots = [(-hh, -hh, q, q), (2, -hh, q, q), (-hh, 2, q, q), (2, 2, q, q)]
            elif lay == 1:
                lots = [(-hh, -hh, BLOCK, BLOCK * 0.42), (-hh, BLOCK * 0.42 - hh + 3, BLOCK * 0.45, BLOCK * 0.58 - 3),
                        (BLOCK * 0.45 - hh + 3, BLOCK * 0.42 - hh + 3, BLOCK * 0.55 - 3, BLOCK * 0.58 - 3)]
            elif lay == 2:
                lots = [(-hh, -hh, BLOCK * 0.62, BLOCK), (BLOCK * 0.62 - hh + 3, -hh, BLOCK * 0.38 - 3, BLOCK * 0.5 - 1.5),
                        (BLOCK * 0.62 - hh + 3, 1.5, BLOCK * 0.38 - 3, BLOCK * 0.5 - 1.5)]
            else:
                lots = [(-hh + 6, -hh + 6, BLOCK * 0.55, BLOCK * 0.55)]
                b['plaza'] = True
        # merkezden uzaklaştıkça binalar alçalır (silüet: ortada gökdelen ormanı)
        rc = math.hypot(cx / (CITY_X * 0.9), cz / (CITY_Z * 0.9))
        tall_p = {'merkez': 0.95, 'cadde': 0.45, 'eski': 0.0, 'sahil': 0.12, 'liman': 0.0, 'tekno': 0.95}.get(d, 0.2)
        tall_p *= float(np.clip(1.25 - rc * 0.55, 0.3, 1.0))
        for k, (lx, lz, lw, ld) in enumerate(lots):
            tall = srng.random() < tall_p
            if d in ('merkez', 'tekno') and tall:
                floors = int(srng.integers(18, 34) + max(0.0, 1.0 - rc) * 22)
            elif tall:
                floors = int(srng.integers(8, 18))
            elif d == 'eski':
                floors = int(srng.integers(1, 3))
            elif d == 'liman':
                floors = int(srng.integers(1, 3))
            else:
                floors = int(srng.integers(1, 6))
            kind = 'kule' if tall else ('pagoda' if d == 'eski' else ('depo' if d == 'liman' else 'bina'))
            bb = {'c': [round(cx + lx + lw * 0.5, 2), round(cz + lz + ld * 0.5, 2)], 's': [round(lw, 2), round(ld, 2)], 'k': kind, 'd': d,
                  'f': floors, 'h': round(4.6 + floors * 3.4, 1), 'glass': bool(tall and srng.random() < (0.8 if d == 'tekno' else 0.55)),
                  'seed': int(srng.integers(0, 1 << 30))}
            sides = []
            if lz <= -hh + 0.1:
                sides.append(1)   # -z
            if lz + ld >= hh - 0.1:
                sides.append(0)   # +z
            if lx <= -hh + 0.1:
                sides.append(3)   # -x
            if lx + lw >= hh - 0.1:
                sides.append(2)   # +x
            if sides and d != 'liman':
                bb['side'] = int(srng.choice(sides))
                bb['sign'] = SIGNS[int(srng.integers(0, len(SIGNS)))]
            if lm and k == 0:
                bb['lm'] = lm[0]
                bb['name'] = lm[1]
                bb['kind2'] = lm[2]
                if lm[3]:
                    bb['interior'] = lm[3]
                if lm[0] == 'tower':
                    bb['k'] = 'teknokule'
                    bb['h'] = 236.0
                    bb['f'] = 60
                    bb['glass'] = True
                    bb['side'] = 0
                elif lm[0] == 'cayevi':
                    bb['k'] = 'cayevi'
                    bb['h'] = 8.0
                    bb['side'] = 0
                    bb.pop('sign', None)
                else:
                    bb['h'] = max(bb['h'], 12.0) if bb['k'] != 'pagoda' else 9.0
                    bb['side'] = 0 if 0 in sides else (sides[0] if sides else 0)
                    bb.pop('sign', None)
            buildings.append(bb)

# ------------------------------------------------------------------ simge yapılar (scripts/models/*.gd) ve önemli yerler
LANDMARK_MODELS = [
    {'id': 'manastir', 'model': 'manastir', 'pos': [MON[0], MON[2], MON[1]], 'yaw': round(math.atan2(STAIR[-1][0] - MON[0], STAIR[-1][2] - MON[1]), 3)},   # kapı merdivene bakar
    {'id': 'pirinc', 'model': 'pirinckoy', 'pos': [PIRINC[0], round(pirinc_y, 2), PIRINC[1]], 'yaw': 0.0},
    {'id': 'eskisehir', 'model': 'eskisehir', 'pos': [OLD[0], OLD[2], OLD[1]], 'yaw': round(-OLD_YAW, 4)},
    {'id': 'kizilfener', 'model': 'kizilfener', 'pos': [VIL[0], vil_y, VIL[1]], 'yaw': round(math.atan2(-VIL_DIR[0], -VIL_DIR[1]), 3)},
    {'id': 'cay', 'model': 'cayciftligi', 'pos': [TEA[0], TEA[2], TEA[1]], 'yaw': -1.5708},
    {'id': 'yilan', 'model': 'yilankenti', 'pos': [SNAKE[0], SNAKE[2], SNAKE[1]], 'yaw': 0.0},
    {'id': 'ruzgar', 'model': 'ruzgartapinagi', 'pos': [WIND[0], round(sample_h(WIND[0], WIND[1]), 2), WIND[1]], 'yaw': 2.6},
    {'id': 'isik', 'model': 'isiktapinagi', 'pos': [LIGHT[0], LIGHT[2], LIGHT[1]], 'yaw': 0.9},
    {'id': 'sis', 'model': 'sislikoy', 'pos': [SISLI[0], SEA, SISLI[1]], 'yaw': -1.57},
    {'id': 'bulut', 'model': 'bulutkralligi', 'pos': [SKY[0], SKY[2], SKY[1]], 'yaw': 0.0},
]
POIS = [
    {'id': 'manastir', 'name': 'Kasırga Manastırı', 'kind': 'monastery', 'pos': [MON[0], MON[2], MON[1]]},
    {'id': 'smoothie', 'name': 'Ananas Smoothie', 'kind': 'food', 'pos': [-EDGE_X - 30, 0.4, 150], 'interior': 'smoothie'},
    {'id': 'liman', 'name': 'Liman', 'kind': 'harbor', 'pos': [-EDGE_X - 40, 0, -170]},
    {'id': 'sahil', 'name': 'Sahil', 'kind': 'beach', 'pos': [-EDGE_X - 40, 0, 120]},
    {'id': 'ada', 'name': 'Güvenlikli Ada', 'kind': 'secure', 'pos': [-1350, 4, -1300]},
    {'id': 'yilan', 'name': 'Kayıp Yılan Kenti', 'kind': 'ruins', 'pos': [SNAKE[0], SNAKE[2], SNAKE[1]]},
    {'id': 'gecit', 'name': 'Atalar Geçidi', 'kind': 'statues', 'pos': [GECIT[0], 0, GECIT[1]]},
    {'id': 'sis', 'name': 'Sisliköy', 'kind': 'town', 'pos': [SISLI[0] - 60, 0, SISLI[1]]},
    {'id': 'pirinc', 'name': 'Pirinç Tarlaları', 'kind': 'village', 'pos': [PIRINC[0], round(pirinc_y, 2), PIRINC[1]]},
    {'id': 'eskisehir', 'name': 'Eski Şehir', 'kind': 'town', 'pos': [OLD[0], OLD[2], OLD[1]]},
    {'id': 'koy', 'name': 'Kızılfener Köyü', 'kind': 'village', 'pos': [VIL[0], vil_y, VIL[1]]},
    {'id': 'cay', 'name': 'Demlenmiş Bilgelik Çay Çiftliği', 'kind': 'tea', 'pos': [TEA[0], TEA[2], TEA[1]]},
    {'id': 'hava', 'name': 'Rüzgâr Tapınağı', 'kind': 'temple', 'pos': [WIND[0], 0, WIND[1]]},
    {'id': 'isik', 'name': 'Işık Tapınağı', 'kind': 'light', 'pos': [LIGHT[0], LIGHT[2], LIGHT[1]]},
    {'id': 'bulut', 'name': 'Bulut Krallığı', 'kind': 'sky', 'pos': [SKY[0], SKY[2], SKY[1]]},
    {'id': 'volkan', 'name': 'Ateş Dağı', 'kind': 'volcano', 'pos': [-1750, 0, 1650]},
    {'id': 'huskulube', 'name': 'Mucit Kulübesi', 'kind': 'cabin', 'pos': [700, 0, -2650]},
    {'id': 'koylar', 'name': 'Ruhlar Koyu', 'kind': 'coves', 'pos': [5500, 0, 4350]},
    {'id': 'orumcek', 'name': 'Örümcek Adası', 'kind': 'island', 'pos': [1450, 0, 2480]},
    {'id': 'kopru', 'name': 'Kızıl Köprü', 'kind': 'bridge', 'pos': [-760, 16, -830]},
    {'id': 'selale', 'name': 'Çay Şelalesi', 'kind': 'waterfall', 'pos': [FALL[0], 0, FALL[1]]},
]
for p in POIS:
    if p['kind'] not in ('monastery', 'secure', 'sky', 'light', 'village', 'tea', 'ruins'):
        p['pos'][1] = round(float(max(sample_h(p['pos'][0], p['pos'][2]), p['pos'][1])), 2)

# ------------------------------------------------------------------ ağaçlar ve kayalar
print('ağaçlar…')
TREE_KINDS = ['cam', 'yuvarlak', 'hus', 'palmiye', 'kaktus', 'kuru', 'sakura', 'akcaagac', 'kizil', 'olu']
TREE_H = {'cam': (16, 30), 'yuvarlak': (10, 18), 'hus': (12, 22), 'palmiye': (9, 15), 'kaktus': (3, 6), 'kuru': (2, 4),
          'sakura': (6, 10), 'akcaagac': (10, 16), 'kizil': (8, 14), 'olu': (6, 12)}
tr = np.random.default_rng(99)
N = 1700000
cx_ = tr.uniform(X0, X1, N).astype(np.float32)
cz_ = tr.uniform(Z0, Z1, N).astype(np.float32)
fi = np.clip(((cx_ - X0) / STEP).astype(int), 0, W - 1)
fj = np.clip(((cz_ - Z0) / STEP).astype(int), 0, H - 1)
ok = land[fj, fi] & (h[fj, fi] >= 1.0) & (best_w[fj, fi] <= 0.2) & (reg[fj, fi] != 1) & (slope[fj, fi] <= 0.7)
for ax, az, ar in [(MON[0], MON[1], 50), (TWIN[0], TWIN[1], 30), (RICE[0], RICE[1], RICE[2] + 50), (PIRINC[0], PIRINC[1], 110),
                   (OLD[0], OLD[1], 150), (VIL[0], VIL[1], 120), (TEA[0], TEA[1], 120), (SNAKE[0], SNAKE[1], 230), (WIND[0], WIND[1], 45),
                   (LIGHT[0], LIGHT[1], 60), (SISLI[0], SISLI[1], 260), (GECIT[0], GECIT[1], 120)]:
    ok &= (cx_ - ax) ** 2 + (cz_ - az) ** 2 >= ar * ar
# nehir yatakları: nokta başına genişlikli disk ızgaraya işlenir
riv = np.zeros((H, W), bool)
for r in RIVERS:
    for p_ in r['pts']:
        rr = int(r['width'] * 0.9 / STEP) + 1
        ii, jj = int((p_[0] - X0) / STEP), int((p_[2] - Z0) / STEP)
        riv[max(jj - rr, 0):jj + rr + 1, max(ii - rr, 0):ii + rr + 1] = True
ok &= ~riv[fj, fi]
# kulenin raflarında çam olur ama merdivenin 9 m yakınında olmaz
_sd, _ = cKDTree(np.array([[x_, z_] for x_, y_, z_ in STAIR])).query(np.stack([cx_, cz_], 1), distance_upper_bound=12.0)
ok &= _sd > 9.0
del _sd
# köprü ayakları: köprü arazi oyuğuna girmediği için ayrıca boş bırakılır
for r in ROADS:
    if r['kind'] == 'kopru':
        for p_ in r['pts']:
            ok &= (cx_ - p_[0]) ** 2 + (cz_ - p_[2]) ** 2 >= (r['width'] * 0.5 + 3.0) ** 2
cx_, cz_, fi, fj = cx_[ok], cz_[ok], fi[ok], fj[ok]
r_ = reg[fj, fi]
y_ = h[fj, fi]
u = tr.random(len(cx_))
u2 = tr.random(len(cx_))
coast = (din[fj, fi] < 60) & (y_ < 6)
kind = np.full(len(cx_), -1, np.int16)
rock_s = np.zeros(len(cx_), np.float32)
K = TREE_KINDS.index


def put(mask, k):
    sel = mask & (kind < 0) & (rock_s == 0)
    kind[sel] = k


def rk(mask, sc):
    sel = mask & (kind < 0) & (rock_s == 0)
    rock_s[sel] = sc


def two(mask, a, b, pa):
    put(mask & (u2 < pa), K(a))
    put(mask & (u2 >= pa), K(b))


R = lambda *ids: np.isin(r_, ids)
put(R(6) & (u < 0.012), K('kaktus')); rk(R(6) & (u < 0.022), 1.4)
rk(R(7) & (u < 0.03), 2.2); put(R(7) & (u < 0.04), K('kuru'))
put(R(5) & (u < 0.02), K('kuru')); rk(R(5) & (u < 0.035), 1.0)
put(R(10) & (u < 0.30), K('hus')); put(R(10) & (u < 0.40), K('cam'))
put(R(23) & (u < 0.22), K('olu')); rk(R(23) & (u < 0.26), 1.6)
put(R(3, 8, 11, 2) & (y_ < 300) & (u < 0.20), K('cam')); rk(R(3, 8, 11, 2) & (u < 0.23), 2.0)
two(R(24) & (u < 0.22), 'kizil', 'cam', 0.7)
rk(R(4) & (u < 0.06), 2.5)
two(R(20) & (u < 0.34), 'yuvarlak', 'cam', 0.6)
m13 = R(13) & (u < 0.34)
put(m13 & (u2 < 0.55), K('yuvarlak')); put(m13 & (u2 >= 0.55) & (u2 < 0.82), K('akcaagac')); put(m13 & (u2 >= 0.82), K('sakura'))
put(R(14) & (u < 0.09), K('akcaagac'))
two(R(17) & (u < 0.36), 'palmiye', 'yuvarlak', 0.5)
put(R(18) & (u < 0.03), K('kuru')); rk(R(18) & (u < 0.07), 1.8)
put(R(22) & (u < 0.06), K('olu')); rk(R(22) & (u < 0.10), 2.0)
put(R(19) & coast & (u < 0.06), K('palmiye')); two(R(19) & (u < 0.11), 'yuvarlak', 'akcaagac', 0.7)
other = ~R(6, 7, 5, 10, 23, 3, 8, 11, 2, 24, 4, 20, 13, 14, 17, 18, 22, 19)
put(other & coast & (u < 0.05), K('palmiye')); two(other & (u < 0.07), 'yuvarlak', 'cam', 0.6)
ti = kind >= 0
lo = np.array([TREE_H[k][0] for k in TREE_KINDS], np.float32)
hi = np.array([TREE_H[k][1] for k in TREE_KINDS], np.float32)
kk = kind[ti]
th = lo[kk] + (hi[kk] - lo[kk]) * tr.random(ti.sum()).astype(np.float32)
tree_arr = np.zeros(ti.sum(), dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('s', '<f4'), ('k', 'u1')])
tree_arr['x'], tree_arr['y'], tree_arr['z'], tree_arr['s'], tree_arr['k'] = cx_[ti], y_[ti] - 0.2, cz_[ti], th, kk
ri = rock_s > 0
rocks = [[round(float(a_), 2), round(float(b_), 2), round(float(c_), 2), round(float(d_) * float(e_), 2)]
         for a_, b_, c_, d_, e_ in zip(cx_[ri], y_[ri], cz_[ri], rock_s[ri], tr.uniform(0.8, 1.45, ri.sum()))]
print({k: int((kk == i).sum()) for i, k in enumerate(TREE_KINDS)}, 'toplam', int(ti.sum()), 'kaya', len(rocks))

# ------------------------------------------------------------------ dosyalar
os.makedirs(OUT, exist_ok=True)
h32 = h.astype(np.float32)
h32.tofile(os.path.join(OUT, 'world_h.bin'))
col = np.concatenate([np.clip(C, 0, 1) * 255, A[..., None] * 255], -1).astype(np.uint8)
col.tofile(os.path.join(OUT, 'world_c.bin'))
reg.astype(np.uint8).tofile(os.path.join(OUT, 'world_r.bin'))
tree_arr.tofile(os.path.join(OUT, 'trees.bin'))
# zemin türleri: 3 düzlem × (gh, gw, 4) bayt (Godot üç RGBA8 doku olarak yükler)
np.ascontiguousarray(np.stack([Wq[..., 0:4], Wq[..., 4:8], Wq[..., 8:12]])).tofile(os.path.join(OUT, 'world_g.bin'))
# pirinç tarlası su gözleri: dört köşesi aynı basamakta olan 4 m kareler
import base64
_pi0, _pi1 = int(px(RICE[0] - RICE[2])), int(px(RICE[0] + RICE[2])) + 1
_pj0, _pj1 = int(pz(RICE[1] - RICE[2])), int(pz(RICE[1] + RICE[2])) + 1
_c = [h[_pj0:_pj1, _pi0:_pi1], h[_pj0:_pj1, _pi0 + 1:_pi1 + 1], h[_pj0 + 1:_pj1 + 1, _pi0:_pi1], h[_pj0 + 1:_pj1 + 1, _pi0 + 1:_pi1 + 1]]
_spread = np.maximum.reduce(_c) - np.minimum.reduce(_c)
_inr = np.hypot(XX[_pj0:_pj1, _pi0:_pi1] + STEP / 2 - RICE[0], ZZ[_pj0:_pj1, _pi0:_pi1] + STEP / 2 - RICE[1]) < RICE[2]
# u düğümleri (göz ızgarasıyla aynı köşeler): son arazide basamağı bozulmamış düğümler geçerli, diğerleri 65535
_un = RICE_U[_pj0 - _rj0:_pj1 - _rj0 + 1, _pi0 - _ri0:_pi1 - _ri0 + 1]
_hn = h[_pj0:_pj1 + 1, _pi0:_pi1 + 1]
_okn = (_un >= 0) & (np.abs(_hn - np.floor(_un) * 2.5) < 0.005) & (np.floor(_un) * 2.5 >= 2.5)
_pm = ((_spread < 0.01) & _inr & _okn[:-1, :-1] & _okn[1:, 1:] & _okn[:-1, 1:] & _okn[1:, :-1]).astype(np.uint8)
_uq = np.where(_okn, np.floor(_un) * 1000 + np.minimum(np.floor((_un - np.floor(_un)) * 1000), 999), 65535).astype('<u2')   # tam kısım korunur
PADDIES = {'x0': float(X0 + _pi0 * STEP), 'z0': float(Z0 + _pj0 * STEP), 'w': int(_pi1 - _pi0), 'h': int(_pj1 - _pj0), 'step': STEP,
           'mask': base64.b64encode(_pm.tobytes()).decode('ascii'), 'u': base64.b64encode(_uq.tobytes()).decode('ascii'), 'band': 2.5}
print('  basamak düğümü', int(_okn.sum()), '/', _okn.size)
print('pirinç gözü', int(_pm.sum()))
data = {
    'x0': X0, 'z0': Z0, 'step': STEP, 'w': W, 'h': H, 'sea': SEA,
    'gw': GW8, 'gh': GH8, 'ground_types': GROUND_TYPES,
    'city': {'cell': CELL, 'road_w': ROAD_W, 'walk': WALK, 'gx': GX, 'gz': GZ, 'blocks': blocks, 'buildings': buildings,
             'dnames': DNAMES},
    'roads': ROADS, 'rivers': RIVERS, 'waterfalls': WATERFALLS, 'stair': [],
    'monastery': [MON[0], MON[2], MON[1]], 'mon_base': MON_BASE, 'mon_twin': [round(TWIN[0], 2), TWIN[2], round(TWIN[1], 2)],
    'stair_path': [[round(x, 2), round(y, 2), round(z, 2)] for x, y, z in STAIR], 'paddies': PADDIES,
    'old_town': {'pos': [OLD[0], OLD[2], OLD[1]], 'size': list(OLD_SIZE), 'yaw': round(OLD_YAW, 4), 'canal_w': CANAL_W},
    'islands': [[n, cx, cz, r] for n, cx, cz, r in ISLANDS],
    'landmarks': LANDMARK_MODELS, 'sky': [SKY[0], SKY[2], SKY[1]],
    'pois': POIS, 'regions': [[i, n, list(p)] for i, n, p in REGIONS],
    'tree_kinds': TREE_KINDS,
    'rocks': [c for r in rocks for c in [round(float(v), 2) for v in r]],
    'canyon': canyon_line, 'pass': pass_line,
}
with open(os.path.join(OUT, 'world.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, separators=(',', ':'))

# ------------------------------------------------------------------ harita görseli
print('harita…')
MS = 2  # harita: 4 m/piksel
mw, mh = W * MS, H * MS
ls = np.array([-1.0, -1.2, 0.8])
ls /= np.linalg.norm(ls)
nx, nz = -gx, -gy
nl = (nx * ls[0] + nz * ls[1] + 1.0 * ls[2]) / np.sqrt(nx * nx + nz * nz + 1)
shade = np.clip(0.86 + nl * 0.26, 0.66, 1.12)
lum = C[..., 0] * 0.3 + C[..., 1] * 0.59 + C[..., 2] * 0.11
# oyun içi zemin renklerinden sade harita paleti: renk korunur, hafif açılır
mc = np.clip(C * 0.78 + 0.2, 0, 1)
mc = mc * (1 - A[..., None] * 0.35) + np.array([0.66, 0.66, 0.63]) * A[..., None] * 0.35
shallow = smoothstep(150, 0, dout)[..., None]
deep = np.clip(dout / 1100.0, 0, 1)[..., None]
water = np.array([0.36, 0.70, 0.85]) * shallow + (np.array([0.22, 0.49, 0.69]) * (1 - deep) + np.array([0.12, 0.28, 0.46]) * deep) * (1 - shallow)
mc = np.where(land[..., None], mc * shade[..., None], water)
img = Image.fromarray((np.clip(mc, 0, 1) * 255).astype(np.uint8)).resize((mw, mh), Image.BICUBIC)
dr = ImageDraw.Draw(img, 'RGBA')


def m(x, z):
    return ((x - X0) / STEP * MS, (z - Z0) / STEP * MS)


# nehirler
for r in RIVERS:
    pts = [m(p[0], p[2]) for p in r['pts']]
    dr.line(pts, fill=(92, 170, 214, 255), width=max(2, int(r['width'] / STEP * MS)), joint='curve')
# şehir: açık gri zemin, beyaz yollar, gri binalar
dr.rectangle([m(-EDGE_X - 4, -EDGE_Z - 4), m(EDGE_X + 4, EDGE_Z + 4)], fill=(186, 190, 196, 255))
for b in blocks:
    o = (BLOCK + WALK * 2) * 0.5
    cx, cz = b['c']
    col_b = {'lunapark': (150, 196, 170, 255), 'konut': (196, 204, 200, 255)}.get(b['d'], (205, 208, 214, 255))
    dr.rectangle([m(cx - o, cz - o), m(cx + o, cz + o)], fill=col_b)
for bb in buildings:
    cx, cz = bb['c']
    sw_, sd_ = bb['s']
    shade_b = 178 - min(bb['h'], 150) * 0.25
    dr.rectangle([m(cx - sw_ / 2, cz - sd_ / 2), m(cx + sw_ / 2, cz + sd_ / 2)], fill=(int(shade_b), int(shade_b + 4), int(shade_b + 12), 255))
for i in range(-GX, GX + 1):
    dr.line([m(i * CELL, -CITY_Z - 6), m(i * CELL, CITY_Z + 6)], fill=(250, 251, 252, 255), width=max(2, int(ROAD_W / STEP * MS * 1.2)))
for j in range(-GZ, GZ + 1):
    dr.line([m(-CITY_X - 6, j * CELL), m(CITY_X + 6, j * CELL)], fill=(250, 251, 252, 255), width=max(2, int(ROAD_W / STEP * MS * 1.2)))
for r in ROADS:
    pts = [m(p[0], p[2]) for p in r['pts']]
    wdt = max(2, int(r['width'] / STEP * MS * (1.3 if r['kind'] == 'otoyol' else 1.0)))
    if r['kind'] == 'patika':
        dr.line(pts, fill=(196, 170, 128, 255), width=2, joint='curve')
        continue
    dr.line(pts, fill=(120, 128, 130, 200), width=wdt + 2, joint='curve')
    fillc = {'otoyol': (255, 250, 226, 255), 'kopru': (236, 238, 242, 255)}.get(r['kind'], (248, 249, 250, 255))
    dr.line(pts, fill=fillc, width=wdt, joint='curve')
img = img.filter(ImageFilter.UnsharpMask(radius=1.0, percent=40))
img.save(os.path.join(OUT, 'map.png'), optimize=True)
print('tamam', W, H, 'yol', len(ROADS), 'bina', len(buildings), 'nehir', len(RIVERS))
