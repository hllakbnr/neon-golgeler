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
H = 9.0 + 3.5 * fbm(X, Y, 4, 1/240, 1) + 6.5 * fbm(X, Y, 3, 1/115, 41)   # dalgalı çayır tepecikleri
# ---------------- 2) İmkânsız Yükseklikteki Dağlar (Ninjago Legacy): dik, dar kaya kuleleri
# Merdiven iki kuleye oyulmuş: önce Birinci Kule (pirinç tarlalarından çıkar), tepesinden kaya köprüyle
# en yüksek kuleye geçilir, oradan dolanarak manastıra varılır.
RNA = 0.07                                         # kule duvarındaki girinti-çıkıntı payı
def kule_r(cx, cy, rt, top, rc, h, th, sd):
    """h yüksekliğinde, th açısındaki duvar yarıçapı (gürültülü)"""
    rn = rt + (top - h) * rc; r = rn
    for _ in range(3):
        px = np.array([[cx + r * math.cos(th)]]); py = np.array([[cy + r * math.sin(th)]])
        r = rn / (1 + RNA * float(fbm(px, py, 4, 1/60, sd)[0, 0]) + RNA * 0.8 * float(fbm(px, py, 2, 1/22, sd + 100)[0, 0]))
    return r
def kule(cx, cy, rt, top, rc, sd, T=7.0, rna=RNA):
    d = np.hypot(X - cx, Y - cy) * (1 + rna * fbm(X, Y, 4, 1/60, sd) + rna * 0.8 * fbm(X, Y, 2, 1/22, sd + 100))
    h = np.clip((rt + top * rc - d) / rc, 0, top)
    ht = terrace(h, T, 0.78)                        # LEGO katmanları: dar sahanlık + dik kaya bandı
    ht = np.where(h > top - 0.5, top, ht)
    return ht
C2 = (40.0, 160.0); RT2, TOP2, RC2 = 46.0, 280.0, 0.34       # manastır kulesi
U = (math.cos(math.radians(60)), math.sin(math.radians(60)))   # 1. kuleden 2. kuleye yön
RT1, TOP1, RC1 = 24.0, 150.0, 0.30
r2b = RT2 + (TOP2 - TOP1) * RC2                                # köprü ayağında 2. kule yarıçapı
BR = 45.0                                                      # köprü açıklığı
C1 = (C2[0] - U[0] * (r2b + BR + RT1), C2[1] - U[1] * (r2b + BR + RT1))
MX, MY, TOP, PLAT = C2[0], C2[1], TOP2, RT2
mass = np.zeros_like(X)
mass = np.maximum(mass, kule(C2[0], C2[1], RT2, TOP2, RC2, 31))
mass = np.maximum(mass, kule(C1[0], C1[1], RT1, TOP1, RC1, 32))
# arka plandaki sıradağ: karlı, bulutların üstüne çıkan ince kuleler
DAGLAR = [(-270, 340, 30, 240, 0.30), (280, 400, 34, 310, 0.30), (-110, 620, 40, 360, 0.32), (430, 150, 26, 200, 0.33),
          (-250, 40, 22, 170, 0.32), (160, 660, 36, 280, 0.30), (-380, 520, 34, 290, 0.31), (500, 540, 38, 330, 0.30),
          (-640, 260, 30, 210, 0.34), (650, 300, 30, 230, 0.33), (20, 470, 28, 250, 0.31)]
_yan = []
for k, (cx, cy, rt, top, rc) in enumerate(DAGLAR):
    mass = np.maximum(mass, kule(cx, cy, rt, top, rc, 40 + k, 9.0, 0.16))
    a = rng.uniform(0, 2 * math.pi); off = rt + top * rc * 0.55          # yanında daha alçak ikiz kule: sıradağ dişli görünsün
    _yan.append((cx + off * math.cos(a), cy + off * math.sin(a), rt * 0.6, top * rng.uniform(0.5, 0.7), rc * 1.05))
    mass = np.maximum(mass, kule(*_yan[-1], 70 + k, 8.0, 0.18))
# kule ayakları: yumuşak, çimenli etek tepeleri
rr = np.hypot(X, Y * 1.05)
etek = sstep(560, 790, rr) * (55 + 35 * fbm(X, Y, 3, 1/160, 11))
for cx, cy, rt, top, rc in [(C2[0], C2[1], RT2, TOP2, RC2), (C1[0], C1[1], RT1, TOP1, RC1)] + DAGLAR:
    rb = rt + top * rc
    etek = np.maximum(etek, 30 * (1 - sstep(rb * 0.75, rb * 1.45, np.hypot(X - cx, Y - cy))) * (0.75 + 0.25 * fbm(X, Y, 3, 1/80, 12)))
H = np.maximum(H, terrace(etek + 6 * fbm(X, Y, 4, 1/70, 16), 6.0, 0.72) * sstep(6, 14, etek) + H * 0)
H = np.maximum(H, mass)
dm = np.hypot(X - MX, Y - MY)
# ---------------- 3) merdiven: kulelerin duvarına oyulmuş, kuleye sarılarak çıkan basamaklar
def sarmal(C, rt, top, rc, sd, th0, h0, h1, yon, ucus, egim, sahanlik, ic=2.5, ds=3.0, bas=0.0):
    pts = []; th = th0; h = h0; k = math.tan(math.radians(egim)); rise = (h1 - h0) / ucus
    def nokta():
        r = kule_r(C[0], C[1], rt, top, rc, h, th, sd) - ic
        return [C[0] + r * math.cos(th), C[1] + r * math.sin(th), h], r
    p, r = nokta(); pts.append(p)
    if bas > 0:
        n0 = max(1, int(round(bas / ds)))
        for i in range(n0):
            th += yon * (bas / n0) / r; p, r = nokta(); pts.append(p)
    for f in range(ucus):
        hz = rise / k; n = max(1, int(round(hz / ds)))
        for i in range(n):
            h += rise / n; th += yon * (hz / n) / r; p, r = nokta(); pts.append(p)
        if f < ucus - 1:
            n2 = max(1, int(round(sahanlik / ds)))
            for i in range(n2):
                th += yon * (sahanlik / n2) / r; p, r = nokta(); pts.append(p)
    return pts, th
H0 = 24.0
def _yon(p, q):
    v = np.array(q[:2], float) - np.array(p[:2], float); return v / (np.linalg.norm(v) + 1e-9)
def _ileri(p, d, L, z=None):
    return [p[0] + d[0] * L, p[1] + d[1] * L, p[2] if z is None else z]
def kavis(P, r=5.0, k=6):
    """düz (sahanlık) köşelerini yay ile yumuşatır: merdiven duvarları dönemeçte yolu kesmesin"""
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a_, p_, b_ = np.array(P[i - 1], float), np.array(P[i], float), np.array(P[i + 1], float)
        di, do = _yon(a_, p_), _yon(p_, b_)
        flat = abs(p_[2] - a_[2]) < 0.01 and abs(b_[2] - p_[2]) < 0.01
        ang = math.degrees(math.acos(float(np.clip(np.dot(di, do), -1, 1))))
        if not flat or ang < 12:
            out.append(P[i]); continue
        rr_ = min(r, 0.45 * np.linalg.norm(p_[:2] - a_[:2]), 0.45 * np.linalg.norm(b_[:2] - p_[:2]))
        q0 = p_[:2] - di * rr_; q1 = p_[:2] + do * rr_
        for t in np.linspace(0, 1, k):
            q = (1 - t) ** 2 * q0 + 2 * (1 - t) * t * p_[:2] + t * t * q1
            out.append([float(q[0]), float(q[1]), float(p_[2])])
    out.append(P[-1]); return out
s1, th1 = sarmal(C1, RT1, TOP1, RC1, 32, -math.pi / 2, H0, TOP1, 1, 6, 33, 10)
s1[-1][2] = TOP1
t0 = _yon(s1[0], s1[1])
giris = [s1[0][0] - t0[0] * 14, s1[0][1] - t0[1] * 14, H0]                  # tarladan merdivene giriş düzlüğü (teğet)
s1_son = _ileri(s1[-1], _yon(s1[-2], s1[-1]), 6.0, TOP1)                    # 1. kule tepesi: kısa düzlük
kafa = [C1[0] + U[0] * (RT1 - 1), C1[1] + U[1] * (RT1 - 1), TOP1]            # köprü başı (1. kule)
kafa_ic = _ileri(kafa, (-U[0], -U[1]), 7.0)
ayak_th = math.atan2(-U[1], -U[0])                                           # köprü ayağı 2. kulede
KH = TOP1 + 1.08
s2, th2 = sarmal(C2, RT2, TOP2, RC2, 31, ayak_th, KH, TOP2, -1, 6, 30, 25, bas=8.0)   # köprü ayağında düz dönemeç
s2[-1][2] = TOP2
kopru_son = _ileri(s2[0], (-U[0], -U[1]), 6.0, KH)
s2_son = _ileri(s2[-1], _yon(s2[-2], s2[-1]), 6.0, TOP2)
son = [C2[0] + (RT2 - 2.5) * math.cos(th2), C2[1] + (RT2 - 2.5) * math.sin(th2), TOP2]
on_giris = [giris[0], giris[1] - 12, H0]                                     # köy yolunun merdivene bağlandığı yer
ST = kavis([on_giris, giris] + s1 + [s1_son, kafa_ic, kafa, kopru_son] + s2 + [s2_son, son])
ST = np.array(ST, float)
KAPI_YAW = math.degrees(th2) + 90.0                                         # manastır kapısı merdivenin vardığı yöne bakar
KB = int(np.argmin(np.hypot(ST[:, 0] - kafa[0], ST[:, 1] - kafa[1])))       # köprü: ST[KB] -> ST[KB+1]
# köprü kesimi ayrı tutulur: altından 1. kuledeki basamaklar geçer, en yakın çizgi köprü sanılmasın
Da, Ha, Sa = segfield(ST[:KB + 1], 30)
Db, Hb, Sb = segfield(ST[KB + 1:], 30)
_bb = Db < Da
Dst = np.where(_bb, Db, Da); Hst = np.where(_bb, Hb, Ha); Sst = np.where(_bb, Sb, Sa)
kopru_bolge = np.zeros(X.shape, bool)
oy = (Dst < 3.4)
H = np.where(oy & ~kopru_bolge, Hst - 0.3, H)                                 # kayaya oyulmuş basamak rafı
# zirveler: tam düz (manastır ve köprü başı)
H = np.where((dm <= RT2) & ~oy, TOP2, H)
H = np.where((np.hypot(X - C1[0], Y - C1[1]) <= RT1) & ~oy, TOP1, H)
KOPRU_UC = [ST[KB].tolist(), ST[KB + 1].tolist()]
# ---------------- 4) köy terası
VX, VY = 0.0, -360.0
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
# şelale: manastır kulesinin batı duvarından dökülüp nehre karışan dere (yükseklik araziden, hep aşağı)
_fr = kule_r(C2[0], C2[1], RT2, TOP2, RC2, 130, math.pi, 31) - 1.0
_fxy = cr(np.array([[C2[0] - _fr, C2[1]], [C2[0] - _fr - 30, C2[1] + 12], [-150, 182], [-230, 168], [-310, 140], [-405, 100]], float), 12)
_fh = ndimage.map_coordinates(H, [(_fxy[:, 1] + R) / STEP, (_fxy[:, 0] + R) / STEP], order=1)
_fh = np.minimum.accumulate(np.minimum(_fh, 130.0)) - 0.4
_fh[-1] = min(_fh[-1], 15.2)
fall = np.column_stack([_fxy, _fh])
Dfa, Hfa, _ = segfield(fall, 12)
wf = 1 - sstep(3, 11, Dfa)
H = np.where(Dfa < 11, np.minimum(H, H * (1 - wf) + (Hfa - 1.2) * wf), H)
LX, LY, LR = 40.0, -660.0, 95.0
dl = np.hypot((X - LX) / 1.3, Y - LY) * (1 + 0.16 * fbm(X, Y, 3, 1/50, 9))
wl = 1 - sstep(LR - 30, LR + 22, dl)
H = H * (1 - wl) + 1.6 * wl
SU_GOL = 4.0
# ---------------- 6) pirinç terasları: köyden merdiven girişine yükselen yamaç, eş yükselti boyunca 1.6 m basamaklar
PCX, PCY = -30.0, -150.0
dpd = np.hypot((X - PCX) / 160.0, (Y - PCY) / 105.0) * (1 + 0.10 * fbm(X, Y, 3, 1/70, 14))
ramp = 10.5 + 13.5 * np.clip((Y + 250) / 200, 0, 1)
Hp_ = np.floor((ramp + 2.2 * fbm(X, Y, 3, 1/45, 15) - 10.5) / 1.6) * 1.6 + 10.5
Hp_ = np.clip(Hp_, 10.5, H0 - 0.3)
pad_mask = dpd < 1.0
_ic = (dpd < 1.08) & (H < ramp + 6)
H = np.where(_ic, np.where(pad_mask, Hp_, ramp * (1 - sstep(1.0, 1.08, dpd)) + H * sstep(1.0, 1.08, dpd)), H)
# ---------------- 7) toprak yollar
roads = [
    [[VX, VY + 70], [-25, -200], [on_giris[0], on_giris[1] - 30], [on_giris[0], on_giris[1]]],   # köy -> tarlalar -> merdiven kapısı
    [[VX - 100, VY + 10], [-170, -300], [-300, -305], [-420, -310], [-600, -330], [-790, -360]],   # batı (köprü)
    [[VX + 100, VY - 10], [250, -380], [420, -420]],                         # doğu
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
G[(Dst < 3.4) & ~kopru_bolge] = 7
G[(H > 225) & (dm > RT2 + 8) & (slope < 55)] = 8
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
    if dmm < PLAT + 16 or h > 215: continue
    if mass[int((y + R) / STEP), int((x + R) / STEP)] > 35 and rng.random() > 0.12: continue   # kule duvarı: seyrek
    yog = 0.10 if g == 0 else 0.35
    if h > 30: yog = 0.42
    if rng.random() > yog: continue
    tur = "cam" if h > 45 else ("yuvarlak" if rng.random() < 0.7 else "cam")
    agac.append([round(x, 1), round(y, 1), round(h, 2), tur, round(rng.uniform(0.8, 1.3), 2), round(rng.uniform(0, 360))])
for _ in range(400):                                   # kiraz: köy çevresi ve tarla kenarları
    a = rng.uniform(0, 2 * math.pi)
    if rng.random() < 0.5:
        r_ = rng.uniform(95, 150); x, y = VX + r_ * math.cos(a) * 1.35, VY + r_ * math.sin(a)
    else:
        x, y = PCX + 175 * math.cos(a) * rng.uniform(1.0, 1.15), PCY + 118 * math.sin(a) * rng.uniform(1.0, 1.15)
    sl, g, ds, dr = at(x, y)
    if g in (2, 4, 5, 6, 7) or sl > 30 or ds < 9 or dr < 5: continue
    if rng.random() > 0.25: continue
    agac.append([round(x, 1), round(y, 1), round(h_at(x, y), 2), "kiraz", round(rng.uniform(0.9, 1.2), 2), round(rng.uniform(0, 360))])
# Ninjago: köprü başında ve manastır kulesinin eteğinde sakura
for (cx, cy, rr_, hh_) in ((C1[0], C1[1], RT1 - 7, TOP1), (C2[0], C2[1], RT2 - 4, TOP2)):
    for a in (2.3, 4.0):
        x, y = cx + rr_ * math.cos(a), cy + rr_ * math.sin(a)
        if at(x, y)[2] > 6: agac.append([round(x, 1), round(y, 1), hh_, "kiraz", 1.3, round(rng.uniform(0, 360))])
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
yapilar = [["manastir", MX, MY, TOP, round(KAPI_YAW, 1)]]
_ev = [(26, a) for a in range(20, 360, 60)] + [(50, a + 22) for a in range(0, 360, 45)]
for k, (r_, a_) in enumerate(_ev):
    if r_ > 40 and (abs(((a_ - 90) + 180) % 360 - 180) < 20 or abs(((a_ - 180) + 180) % 360 - 180) < 20):
        continue                     # merdivene ve batı yoluna giden açıklıklar boş kalsın
    t_ = math.radians(a_)
    x, y = VX + r_ * math.cos(t_) * 1.35, VY + r_ * math.sin(t_)
    yapilar.append(["koy_evi", round(x, 2), round(y, 2), round(zmin(x, y) - 0.15, 2), round(a_ + 90 + rng.uniform(-8, 8), 1)])
kx, ky = kopru
yapilar.append(["kopru", kx, ky, round(max(h_at(kx - 15, ky), h_at(kx + 15, ky)) - 0.3, 2), 0.0])
bulut = []
for cx, cy, rt, top, rc in [(C2[0], C2[1], RT2, TOP2, RC2), (C1[0], C1[1], RT1, TOP1, RC1)] + DAGLAR:
    for k in range(3 if top > 200 else 2):
        a = rng.uniform(0, 2 * math.pi); z = top * rng.uniform(0.42, 0.72); r_ = (rt + (top - z) * rc) * (1 + RNA * 2.5) + rng.uniform(28, 50)
        x, y = cx + r_ * math.cos(a), cy + r_ * math.sin(a)
        if np.min(np.hypot(ST[:, 0] - x, ST[:, 1] - y) + np.abs(ST[:, 2] - z) * 0.5) < 45: continue
        bulut.append([round(x, 1), round(y, 1), round(z, 1), round(rng.uniform(0.8, 1.6), 2), round(rng.uniform(0, 360))])
np.save(os.path.join(OUT, "h.npy"), H.astype(np.float32)); np.save(os.path.join(OUT, "g.npy"), G)
meta = {"R": R, "step": STEP, "N": N, "dag": [MX, MY, TOP, PLAT], "merdiven": ST.tolist(), "roads": roads,
        "nehir": river.round(2).tolist(), "dere": fall.round(2).tolist(), "gol": [LX, LY, LR, SU_GOL], "koy": [VX, VY], "kopru": kopru,
        "agac": agac, "kaya": kaya, "yapilar": yapilar, "bulut": bulut, "kopru_kaya": KOPRU_UC,
        "kule1": [C1[0], C1[1], TOP1, RT1], "tarla_merkez": [PCX, PCY]}
json.dump(meta, open(os.path.join(OUT, "bolge.json"), "w"))
from PIL import Image
pal = np.array([[120, 186, 70], [86, 156, 60], [196, 160, 104], [150, 142, 132], [232, 212, 150], [70, 150, 175], [140, 170, 90], [206, 190, 162], [240, 244, 250]], np.float32)
c = pal[G]; lx, ly = np.gradient(H, STEP); sh = np.clip(0.8 + (-lx * 0.5 + ly * 0.5) * 0.6, 0.35, 1.3)
Image.fromarray(np.clip(c * sh[..., None], 0, 255).astype(np.uint8)[::-1]).resize((600, 600)).save(os.path.join(OUT, "onizleme.png"))
print("N", N, "H", float(H.min()), float(H.max()), "agac", len(agac), "kaya", len(kaya))
