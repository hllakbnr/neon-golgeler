# Manastır bölgesi (1.6 x 1.6 km) arazi üretici v2 — LEGO Fortnite tarzı: teraslı (katmanlı) kayalık tepeler,
# düz çimenli sahanlıklar, sırt üzerinde zirveye çıkan uzun taş merdiven (Ninjago Spinjitzu Manastırı).
# Koordinat: x doğu, y kuzey, metre. Izgara 2 m.
import numpy as np, json, math, os, sys
from scipy import ndimage
OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
R = 800.0; STEP = 2.0; N = int(2 * R / STEP) + 1
ax = np.linspace(-R, R, N); X, Y = np.meshgrid(ax, ax)
rng = np.random.default_rng(42)

def fbm(x, y, oct=5, f=1/300.0, seed=0):
    g = np.random.default_rng(seed); v = np.zeros_like(x); a = 1.0; tot = 0
    for o in range(oct):
        ph = g.uniform(0, 100, 3); ang = g.uniform(0, math.pi)
        u = x * math.cos(ang) - y * math.sin(ang); w = x * math.sin(ang) + y * math.cos(ang)
        v += a * (np.sin(u * f * 2 ** o + ph[0]) * np.sin(w * f * 2 ** o * 1.3 + ph[1]) + 0.5 * np.sin((u + w) * f * 2 ** o * 0.7 + ph[2]))
        tot += a; a *= 0.5
    return v / tot
def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cr(pts, n=10):
    P_ = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = [np.array(p, float) for p in P_[i - 1:i + 3]]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(np.array(pts[-1], float)); return np.array(out)
def segfield(pts, w_out):
    """poliline'a en yakın mesafe D, o noktadaki çizgi yüksekliği Hp, yol boyu parametresi S"""
    D = np.full(X.shape, 1e9); Hp = np.zeros(X.shape); S = np.zeros(X.shape)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts[:, :2], axis=0), axis=1))])
    for k in range(len(pts) - 1):
        a = pts[k]; b = pts[k + 1]
        x0, x1 = min(a[0], b[0]) - w_out, max(a[0], b[0]) + w_out
        y0, y1 = min(a[1], b[1]) - w_out, max(a[1], b[1]) + w_out
        i0, i1 = max(0, int((y0 + R) / STEP)), min(N, int((y1 + R) / STEP) + 2)
        j0, j1 = max(0, int((x0 + R) / STEP)), min(N, int((x1 + R) / STEP) + 2)
        if i0 >= i1 or j0 >= j1: continue
        xs = X[i0:i1, j0:j1]; ys = Y[i0:i1, j0:j1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = np.clip(((xs - a[0]) * dx + (ys - a[1]) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        d = np.hypot(xs - a[0] - t * dx, ys - a[1] - t * dy)
        sub = D[i0:i1, j0:j1]; m = d < sub
        sub[m] = d[m]
        Hp[i0:i1, j0:j1][m] = (a[2] + t * (b[2] - a[2]))[m]
        S[i0:i1, j0:j1][m] = (L[k] + t * (L[k + 1] - L[k]))[m]
    return D, Hp, S
def terrace(h, T, flat=0.72, seed=0):
    """LEGO Fortnite tarzı katmanlar: düz sahanlık + dik kaya basamağı"""
    q = h / T; f = q - np.floor(q)
    return (np.floor(q) + sstep(flat, 1.0, f)) * T

# ---------------- 1) yumuşak taban: çayır vadisi
H = 9.0 + 3.5 * fbm(X, Y, 4, 1/240, 1)
# ---------------- 2) dağlar (teraslanacak kütle)
MX, MY = 0.0, 150.0; TOP = 190.0; PLAT = 46.0
def koni(cx, cy, top, r0, r1, p=0.85, seed=0):
    d = np.hypot(X - cx, Y - cy) * (1 + 0.38 * fbm(X, Y, 4, 1/90, seed))
    t = np.clip((d - r0) / (r1 - r0), 0, 1)
    return top * (1 - t) ** p
mass = koni(MX, MY, TOP, PLAT, 200, 0.75, 3)
# merdiven sırtı: güneye uzanan omurga
RID = np.array([[0, 105, 190], [0, 64, 166.9], [-3, -21, 118.5], [3, -116, 63], [0, -170, 30], [0, -206, 11]], float)
Rp = cr(RID, 16)
Dr_, Hr_, _ = segfield(Rp, 120)
mass = np.maximum(mass, Hr_ * (1 - sstep(10, 110, Dr_ * (1 + 0.25 * fbm(X, Y, 3, 1/60, 5))) ** 1.0))
# komşu zirveler (Ninjago: manastırı çevreleyen dağlar)
for cx, cy, top, r1, sd in ((-260, 330, 135, 210, 6), (250, 360, 150, 230, 7), (-120, 560, 120, 220, 8), (380, 120, 95, 170, 9), (-330, 120, 70, 150, 10)):
    mass = np.maximum(mass, koni(cx, cy, top, 20, r1, 0.9, sd))
# çevre tepeleri (bölge sınırı doğal kalsın)
rr = np.hypot(X, Y * 1.05)
mass = np.maximum(mass, sstep(560, 790, rr) * (55 + 35 * fbm(X, Y, 3, 1/160, 11)))
mass += 9 * fbm(X, Y, 4, 1/70, 12) * sstep(15, 50, mass)
TM = terrace(mass + 17 * fbm(X, Y, 4, 1/75, 16), 12.0, 0.70)
kat = sstep(26, 46, mass)                     # alçak tepeler yumuşak çimen, yüksekler katmanlı kaya
_STl = np.array([[0, -215, 0], [0, 110, 0]], float)
_Dsp, _, _ = segfield(_STl, 80)
kat = kat * sstep(22, 60, _Dsp)               # merdiven sırtı katmansız, düzgün omurga
H = np.maximum(H, TM * kat + mass * (1 - kat))
# zirve düzlüğü
dm = np.hypot(X - MX, Y - MY)
dmw = dm * (1 + 0.10 * fbm(X, Y, 3, 1/25, 17))
H = np.where(dmw <= PLAT, TOP, H)
H = np.where((dmw > PLAT) & (dmw < PLAT + 8), np.minimum(H, TOP - 1.5 * sstep(PLAT, PLAT + 8, dmw)), H)
# ---------------- 3) merdiven: sırt üzerinde düz çizgi + iki sahanlık, köy kapısından zirveye
# merdiven profili: tek eğim (≈35°) + üç sahanlık + giriş düzlüğü; arazi sırtı buna uydurulur
y0s, y1s, h0s, h1s = -215.0, MY - PLAT + 1.0, 10.5, TOP
flats = [(-215.0, -197.0), (-125.0, -107.0), (-30.0, -12.0), (55.0, 73.0)]
run = (y1s - y0s) - sum(b_ - a_ for a_, b_ in flats); k_ = (h1s - h0s) / run
ST = []; h_ = h0s; y_ = y0s
for a_, b_ in flats:
    if a_ > y_: ST.append([0, y_, h_]); h_ += (a_ - y_) * k_; y_ = a_
    ST.append([0, y_, h_]); y_ = b_
ST.append([0, y_, h_]); h_ += (y1s - y_) * k_; ST.append([0, y1s, h_])
ST = np.array(ST, float); ST[-1, 2] = TOP
Dst, Hst, Sst = segfield(ST, 30)
w_in, w_out = 3.0, 9.0
wst = 1 - sstep(w_in, w_out, Dst)
# basamak tabanı: merdivenin 0.3 m altı; kenarda araziyle yumuşak; sırtın dışında yükseltilmiş set (taşma)
H = H * (1 - wst) + (Hst - 0.3) * wst
# ---------------- 4) köy terası
VX, VY = 0.0, -300.0
dv = np.hypot((X - VX) / 1.35, (Y - VY)) * (1 + 0.12 * fbm(X, Y, 3, 1/40, 13))
wv = 1 - sstep(80, 120, dv)
H = H * (1 - wv) + 10.5 * wv
# ---------------- 5) nehir + şelale + göl
_rc = np.array([[-790, 640, 34], [-650, 540, 28], [-560, 420, 24], [-480, 330, 20], [-450, 210, 17], [-400, 120, 15], [-410, 10, 13],
                [-350, -100, 11], [-300, -200, 9.5], [-310, -300, 8.5], [-240, -400, 7.0], [-160, -510, 5.6], [-60, -580, 4.6], [30, -630, 4.2]], float)
river = cr(_rc, 10)
Drv, Hrv, _ = segfield(river, 26)
bank = 1 - sstep(8, 24, Drv)
bedh = np.where(Drv < 8, Hrv - 1.8 + (Drv / 8) ** 2 * 1.2, Hrv - 0.6)
H = np.where(Drv < 24, H * (1 - bank) + bedh * bank, H)
fall = cr(np.array([[-46, 190, 150], [-90, 230, 104], [-160, 220, 56], [-260, 180, 24], [-330, 150, 18], [-405, 100, 15.2]], float), 10)
Dfa, Hfa, _ = segfield(fall, 12)
wf = 1 - sstep(3, 11, Dfa)
H = np.where(Dfa < 11, np.minimum(H, H * (1 - wf) + (Hfa - 1.2) * wf), H)
LX, LY, LR = 40.0, -660.0, 95.0
dl = np.hypot((X - LX) / 1.3, Y - LY) * (1 + 0.16 * fbm(X, Y, 3, 1/50, 9))
wl = 1 - sstep(LR - 30, LR + 22, dl)
H = H * (1 - wl) + 1.6 * wl
SU_GOL = 4.0
# ---------------- 6) pirinç terasları: köyün doğusunda kubbe tepe, eş yükselti eğrileri boyunca 1.6 m basamaklar
PCX, PCY = 290.0, -330.0
dpd = np.hypot((X - PCX) / 1.25, Y - PCY) * (1 + 0.10 * fbm(X, Y, 3, 1/70, 14))
dome = 10.5 + 26.0 * np.clip(1 - dpd / 160, 0, 1) ** 1.2
pad_mask = (dpd < 150) & (dpd > 18)
Hp_ = np.floor((dome - 10.5) / 1.6) * 1.6 + 10.5
H = np.where(dpd < 165, np.maximum(H * sstep(150, 165, dpd), np.where(pad_mask, Hp_, dome)), H)
# ---------------- 7) toprak yollar
roads = [
    [[VX, VY + 70], [0, -215]],                                            # köy -> merdiven kapısı
    [[VX - 100, VY + 10], [-170, -300], [-300, -305], [-420, -310], [-600, -330], [-790, -360]],   # batı (köprü)
    [[VX + 100, VY - 10], [140, -315], [175, -325]],                         # tarlalar
    [[VX + 20, VY - 90], [40, -470], [60, -560]],                            # göl
]
Droad = np.full(X.shape, 1e9)
for rd in roads:
    pts = np.array(cr(np.array(rd, float), 8))
    hh = ndimage.map_coordinates(H, [(pts[:, 1] + R) / STEP, (pts[:, 0] + R) / STEP], order=1)
    hh = ndimage.uniform_filter1d(hh, 9)
    D_, Hp2, _ = segfield(np.column_stack([pts, hh]), 10)
    w = 1 - sstep(2.6, 9, D_)
    H = np.where(D_ < 10, H * (1 - w) + Hp2 * w, H)
    Droad = np.minimum(Droad, D_)
kopru = [-301.0, -305.0]
# ---------------- 8) zemin türleri: 0 çimen 1 koyu çimen 2 toprak yol 3 kaya 4 kum 5 su yatağı 6 tarla 7 taş avlu 8 kar/açık kaya üstü
gy, gx = np.gradient(H, STEP)
slope = np.degrees(np.arctan(np.hypot(gx, gy)))
G = np.zeros(H.shape, np.uint8)
G[fbm(X, Y, 3, 1/150, 7) > 0.2] = 1
G[slope > 40] = 3
G[(Drv < 10) | (Dfa < 4.5)] = 5; G[(Drv >= 10) & (Drv < 15)] = 4
G[wl > 0.5] = 5; G[(wl > 0.15) & (wl <= 0.5)] = 4
G[pad_mask & (slope < 20)] = 6
G[(Droad < 2.6)] = 2
G[(dv < 34) & (fbm(X, Y, 2, 1/9, 21) > -0.15)] = 2
G[dv < 15] = 7
G[dm < 34] = 7
G[Dst < 3.4] = 7
# ---------------- 9) dağıtım
def h_at(x, y): return float(ndimage.map_coordinates(H, [[(y + R) / STEP], [(x + R) / STEP]], order=1)[0])
def at(x, y):
    i = int((y + R) / STEP); j = int((x + R) / STEP); return slope[i, j], G[i, j], Dst[i, j], Droad[i, j]
agac = []
for _ in range(30000):
    x, y = rng.uniform(-R + 6, R - 6, 2)
    sl, g, ds, dr = at(x, y)
    if g in (2, 4, 5, 6, 7) or sl > 22 or ds < 10 or dr < 6 or math.hypot((x - VX) / 1.35, y - VY) < 72: continue
    if dv[int((y + R) / STEP), int((x + R) / STEP)] < 130: continue
    h = h_at(x, y); dmm = math.hypot(x - MX, y - MY)
    if dmm < PLAT + 16: continue
    yog = 0.10 if g == 0 else 0.35
    if h > 30: yog = 0.42
    if rng.random() > yog: continue
    tur = "cam" if h > 45 else ("yuvarlak" if rng.random() < 0.7 else "cam")
    agac.append([round(x, 1), round(y, 1), round(h, 2), tur, round(rng.uniform(0.8, 1.3), 2), round(rng.uniform(0, 360))])
for _ in range(400):                                   # kiraz: köy çevresi ve merdiven boyu
    if rng.random() < 0.5:
        a = rng.uniform(0, 2 * math.pi); r_ = rng.uniform(95, 150); x, y = VX + r_ * math.cos(a) * 1.35, VY + r_ * math.sin(a)
    else:
        y = rng.uniform(-200, 80); x = rng.choice([-1, 1]) * rng.uniform(11, 22)
    sl, g, ds, dr = at(x, y)
    if g in (2, 4, 5, 6, 7) or sl > 30 or ds < 9 or dr < 5: continue
    if rng.random() > 0.25: continue
    agac.append([round(x, 1), round(y, 1), round(h_at(x, y), 2), "kiraz", round(rng.uniform(0.9, 1.2), 2), round(rng.uniform(0, 360))])
for _ in range(5000):                                  # bambu korusu: nehrin doğu yakası
    x, y = rng.uniform(-280, -150), rng.uniform(-260, -40)
    sl, g, ds, dr = at(x, y)
    if g in (2, 4, 5) or sl > 25 or dr < 5: continue
    if rng.random() > 0.13: continue
    agac.append([round(x, 1), round(y, 1), round(h_at(x, y), 2), "bambu", round(rng.uniform(0.8, 1.2), 2), round(rng.uniform(0, 360))])
kaya = []
for _ in range(12000):
    x, y = rng.uniform(-R + 6, R - 6, 2)
    sl, g, ds, dr = at(x, y)
    if ds < 7 or dr < 5 or g in (2, 6, 7): continue
    if dv[int((y + R) / STEP), int((x + R) / STEP)] < 110: continue
    p = 0.10 if g == 3 else (0.12 if g == 4 else 0.012)
    if rng.random() > p: continue
    kaya.append([round(x, 1), round(y, 1), round(h_at(x, y), 2), round(rng.uniform(0.6, 2.2) * (1.8 if g == 3 else 1.0), 2), round(rng.uniform(0, 360))])
# ---------------- yapı yerleşimleri (Blender koordinatı; yaw derece, Z ekseni etrafında)
def zmin(x, y, r=6):
    return min(h_at(x + ox, y + oy) for ox in (-r, 0, r) for oy in (-r, 0, r))
yapilar = [["manastir", MX, MY - 2.5, TOP, 0.0]]
_ev = [(26, a) for a in range(20, 360, 60)] + [(50, a + 22) for a in range(0, 360, 45)]
for k, (r_, a_) in enumerate(_ev):
    if r_ > 40 and (abs(((a_ - 90) + 180) % 360 - 180) < 20 or abs(((a_ - 180) + 180) % 360 - 180) < 20):
        continue                     # merdivene ve batı yoluna giden açıklıklar boş kalsın
    t_ = math.radians(a_)
    x, y = VX + r_ * math.cos(t_) * 1.35, VY + r_ * math.sin(t_)
    yapilar.append(["koy_evi", round(x, 2), round(y, 2), round(zmin(x, y) - 0.15, 2), round(a_ + 90 + rng.uniform(-8, 8), 1)])
kx, ky = kopru
yapilar.append(["kopru", kx, ky, round(max(h_at(kx - 15, ky), h_at(kx + 15, ky)) - 0.3, 2), 0.0])
np.save(os.path.join(OUT, "h.npy"), H.astype(np.float32)); np.save(os.path.join(OUT, "g.npy"), G)
meta = {"R": R, "step": STEP, "N": N, "dag": [MX, MY, TOP, PLAT], "merdiven": ST.tolist(), "roads": roads,
        "nehir": river.round(2).tolist(), "dere": fall.round(2).tolist(), "gol": [LX, LY, LR, SU_GOL], "koy": [VX, VY], "kopru": kopru,
        "agac": agac, "kaya": kaya, "yapilar": yapilar}
json.dump(meta, open(os.path.join(OUT, "bolge.json"), "w"))
from PIL import Image
pal = np.array([[120, 186, 70], [86, 156, 60], [196, 160, 104], [150, 142, 132], [232, 212, 150], [70, 150, 175], [140, 170, 90], [206, 190, 162]], np.float32)
c = pal[G]; lx, ly = np.gradient(H, STEP); sh = np.clip(0.8 + (-lx * 0.5 + ly * 0.5) * 0.6, 0.35, 1.3)
Image.fromarray(np.clip(c * sh[..., None], 0, 255).astype(np.uint8)[::-1]).resize((600, 600)).save(os.path.join(OUT, "onizleme.png"))
print("N", N, "H", float(H.min()), float(H.max()), "agac", len(agac), "kaya", len(kaya))
