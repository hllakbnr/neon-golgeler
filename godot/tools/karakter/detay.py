# LEGO baskı detayları: numpy ile vektör tarzı doku çizimi (Blender'da ve yerelde çalışır)
import numpy as np, math

def C(*c):
    return np.array(c[:3], np.float32) / 255.0

def tone(c, k):
    """k<1 koyulaştır, k>1 açıklaştır (beyaza doğru)"""
    c = np.asarray(c, np.float32)
    return np.clip(c * k, 0, 1) if k <= 1 else np.clip(c + (1 - c) * (k - 1), 0, 1)

def _box(a, r):
    if r < 1: return a
    c = np.cumsum(np.cumsum(np.pad(a, ((r + 1, r), (r + 1, r)), mode="edge"), 0), 1)
    return (c[2*r+1:, 2*r+1:] - c[:-2*r-1, 2*r+1:] - c[2*r+1:, :-2*r-1] + c[:-2*r-1, :-2*r-1]) / (2*r+1)**2

class Tuval:
    """Koordinatlar: X = u*W/H, Y = v (0 alt, 1 üst). Satır 0 = alt (Blender piksel düzeni)."""
    def __init__(self, W, H, base, seed=1):
        self.W, self.H = W, H
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        self.X = (x + 0.5) / H; self.Y = (y + 0.5) / H
        self.px = 1.0 / H
        self.img = np.zeros((H, W, 3), np.float32); self.img[:] = base
        self.rng = np.random.default_rng(seed)

    # --- maskeler
    def put(self, mask, c, op=1.0):
        a = np.clip(mask, 0, 1)[..., None] * op
        self.img = self.img * (1 - a) + np.asarray(c, np.float32) * a

    def mul(self, mask, k):
        self.img *= (1 + (k - 1) * np.clip(mask, 0, 1))[..., None]

    def _segd(self, ax, ay, bx, by, X=None, Y=None):
        X = self.X if X is None else X; Y = self.Y if Y is None else Y
        dx, dy = bx - ax, by - ay
        t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
        return np.sqrt((X - ax - t * dx) ** 2 + (Y - ay - t * dy) ** 2), t

    @staticmethod
    def smooth(pts, n=10):
        if len(pts) < 3: return [tuple(p) for p in pts]
        out = []; P = [pts[0]] + list(pts) + [pts[-1]]
        for i in range(1, len(P) - 2):
            p0, p1, p2, p3 = [np.array(p, float) for p in P[i-1:i+3]]
            for k in range(n):
                t = k / n
                out.append(tuple(0.5 * ((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t*t + (-p0+3*p1-3*p2+p3)*t**3)))
        out.append(tuple(pts[-1])); return out

    def _bbox(self, pts, pad):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0 = max(0, int((min(xs) - pad) * self.H)); x1 = min(self.W, int((max(xs) + pad) * self.H) + 2)
        y0 = max(0, int((min(ys) - pad) * self.H)); y1 = min(self.H, int((max(ys) + pad) * self.H) + 2)
        return y0, y1, x0, x1

    def curve_field(self, pts, pad):
        """bbox içinde: mesafe, eğri boyunca parametre (0..1), yay uzunluğu"""
        sp = self.smooth(pts)
        y0, y1, x0, x1 = self._bbox(sp, pad)
        X = self.X[y0:y1, x0:x1]; Y = self.Y[y0:y1, x0:x1]
        d = np.full(X.shape, 9.0, np.float32); tt = np.zeros(X.shape, np.float32)
        L = [0.0]
        for p, q in zip(sp[:-1], sp[1:]): L.append(L[-1] + math.dist(p, q))
        tot = max(L[-1], 1e-9)
        for i, (p, q) in enumerate(zip(sp[:-1], sp[1:])):
            di, t = self._segd(*p, *q, X, Y)
            b = di < d; d = np.where(b, di, d); tt = np.where(b, (L[i] + t * (L[i+1] - L[i])) / tot, tt)
        return (y0, y1, x0, x1), d, tt, tot

    def stroke(self, pts, w, c, op=1.0, taper=True, dash=None, soft=1.0):
        """w: yarı kalınlık (Y birimi). dash=(açık, kapalı) yay uzunluğu birimiyle"""
        (y0, y1, x0, x1), d, tt, tot = self.curve_field(pts, w + 3 * self.px)
        ww = w * (np.sin(np.pi * np.clip(tt, 0.03, 0.97)) ** 0.6 if taper else 1.0)
        m = (ww - d) / (self.px * soft) + 0.5
        if dash:
            s = (tt * tot) % (dash[0] + dash[1]); m = m * (s < dash[0])
        a = np.clip(m, 0, 1)[..., None] * op
        sub = self.img[y0:y1, x0:x1]; self.img[y0:y1, x0:x1] = sub * (1 - a) + np.asarray(c, np.float32) * a

    def poly(self, pts, c, op=1.0, smooth=False, feather=1.0):
        P = self.smooth(pts) if smooth else [tuple(p) for p in pts]
        y0, y1, x0, x1 = self._bbox(P, 3 * self.px)
        X = self.X[y0:y1, x0:x1]; Y = self.Y[y0:y1, x0:x1]
        inside = np.zeros(X.shape, bool); d = np.full(X.shape, 9.0, np.float32)
        n = len(P)
        for i in range(n):
            (ax, ay), (bx, by) = P[i], P[(i + 1) % n]
            cr = ((ay > Y) != (by > Y)) & (X < (bx - ax) * (Y - ay) / (by - ay + 1e-12) + ax)
            inside ^= cr
            d = np.minimum(d, self._segd(ax, ay, bx, by, X, Y)[0])
        sd = np.where(inside, d, -d)
        a = np.clip(sd / (self.px * feather) + 0.5, 0, 1)[..., None] * op
        sub = self.img[y0:y1, x0:x1]; self.img[y0:y1, x0:x1] = sub * (1 - a) + np.asarray(c, np.float32) * a
        return inside

    def poly_mask(self, pts, smooth=False):
        keep = self.img.copy(); self.img[:] = 0
        self.poly(pts, (1, 1, 1), smooth=smooth); m = self.img[..., 0].copy(); self.img = keep; return m

    # --- yüzey
    def fabric(self, amt=0.025, scale=1):
        n = self.rng.standard_normal((self.H, self.W)).astype(np.float32)
        n = _box(n, scale) * (2 * scale + 1)
        self.img *= (1 + amt * np.clip(n, -3, 3))[..., None]

    def knit(self, period=0.012, amt=0.06, mask=None):
        r = 0.5 + 0.5 * np.cos(2 * np.pi * self.X / period)
        k = 1 - amt * r
        if mask is not None: k = 1 + (k - 1) * mask
        self.img *= k[..., None]

    def shade_x(self, x0, x1, k_edge=0.85, width=0.18):
        """kenarlara doğru yumuşak koyulaşma (x0..x1 paneli)"""
        e = np.minimum(self.X - x0, x1 - self.X)
        m = np.clip(1 - e / width, 0, 1) ** 1.5 * ((self.X >= x0) & (self.X <= x1))
        self.mul(m, k_edge)

    def shade_y(self, y0, y1, k, mask=None):
        t = np.clip((self.Y - y0) / (y1 - y0), 0, 1); m = t * t * (3 - 2 * t)
        if mask is not None: m = m * mask
        self.mul(m, k)

    def blur(self, r=1):
        for c in range(3): self.img[..., c] = _box(self.img[..., c], r)

    def rgba(self):
        out = np.ones((self.H, self.W, 4), np.float32); out[..., :3] = np.clip(self.img, 0, 1); return out


# ======================= DESENLER =======================
def fold(t, pts, w, col, op=0.9):
    t.stroke(pts, w, col, op)

def kevin_ceket(W=2048, H=1024):
    J = C(84, 88, 95); JD = tone(J, 0.62); JL = tone(J, 1.28)
    TS = C(24, 25, 28); TSD = C(10, 10, 12); TSL = C(52, 54, 60)
    t = Tuval(W, H, J, seed=11)
    # ---------- ÖN (X 0..1)
    # tişört paneli (ceket açık)
    tee = [(0.30, 1.01), (0.70, 1.01), (0.665, 0.60), (0.64, 0.20), (0.63, -0.02), (0.37, -0.02), (0.36, 0.20), (0.335, 0.60)]
    t.poly(tee, TS, smooth=True)
    # tişört yaka
    t.stroke([(0.38, 1.0), (0.43, 0.935), (0.5, 0.915), (0.57, 0.935), (0.62, 1.0)], 0.009, TSL, taper=False)
    # tişört kıvrımları
    for p in ([(0.40, 0.55), (0.46, 0.50), (0.52, 0.49)], [(0.58, 0.40), (0.53, 0.36), (0.47, 0.355)], [(0.42, 0.24), (0.48, 0.20), (0.55, 0.205)], [(0.60, 0.70), (0.56, 0.66)]):
        t.stroke(p, 0.0055, TSL, 0.85)
    # ceket kenarları: fermuar şeridi + gölge
    for s in (-1, 1):
        e = [(0.5 + s*0.20, 1.01), (0.5 + s*0.165, 0.60), (0.5 + s*0.14, 0.20), (0.5 + s*0.13, -0.01)]
        t.stroke([(x + s*0.012, y) for x, y in e], 0.012, JD, 0.55, taper=False, soft=4)   # yumuşak gölge
        t.stroke(e, 0.0075, JL, taper=False)                                                 # fermuar bandı
        t.stroke([(x - s*0.0005, y) for x, y in e], 0.0025, tone(JL, 1.3), taper=False, dash=(0.006, 0.006))  # dişler
        # dikiş
        t.stroke([(x + s*0.03, y) for x, y in e[:-1]] + [(e[-1][0] + s*0.03, 0.11)], 0.0022, JL, 0.8, taper=False, dash=(0.012, 0.009))
    # kapüşon kenarı (omuzdan fermuara inen kalın bant)
    for sd in (-1, 1):
        hb = [(0.5 + sd*0.40, 1.02), (0.5 + sd*0.33, 0.96), (0.5 + sd*0.25, 0.88), (0.5 + sd*0.205, 0.80)]
        t.stroke([(x + sd*0.01, y - 0.01) for x, y in hb], 0.040, JD, 0.35, taper=False, soft=6)
        t.stroke(hb, 0.032, tone(J, 0.86), taper=False)
        t.stroke([(x - sd*0.026, y + 0.012) for x, y in hb], 0.0045, JD, 0.9, taper=False)
        t.stroke([(x + sd*0.004, y - 0.004) for x, y in hb], 0.0035, JL, 0.6, taper=False)
    # kapüşon ipleri
    for s in (-1, 1):
        x0 = 0.5 + s*0.225
        t.stroke([(x0, 0.88), (x0 + s*0.006, 0.74), (x0 + s*0.002, 0.60)], 0.0065, C(206, 208, 212), taper=False)
        t.poly([(x0 + s*0.002 - 0.009, 0.60), (x0 + s*0.002 + 0.009, 0.60), (x0 + s*0.002 + 0.008, 0.565), (x0 + s*0.002 - 0.008, 0.565)], C(150, 152, 158))
    # kanguru/yan cepler: eğik cep ağzı
    for s in (-1, 1):
        cp = [(0.5 + s*0.19, 0.40), (0.5 + s*0.235, 0.29), (0.5 + s*0.29, 0.17)]
        t.stroke([(x + s*0.01, y - 0.008) for x, y in cp], 0.014, JD, 0.4, taper=False, soft=5)
        t.stroke(cp, 0.005, JD, taper=False)
        t.stroke([(x + s*0.016, y) for x, y in cp], 0.0022, JL, 0.8, taper=False, dash=(0.012, 0.009))
    # kıvrımlar
    for p in ([(0.06, 0.62), (0.13, 0.55), (0.17, 0.47)], [(0.94, 0.66), (0.87, 0.58), (0.84, 0.50)], [(0.08, 0.36), (0.14, 0.30)],
              [(0.92, 0.34), (0.86, 0.29)], [(0.24, 0.72), (0.29, 0.66)], [(0.77, 0.75), (0.72, 0.69)]):
        t.stroke(p, 0.006, JD, 0.85)
        t.stroke([(x + 0.008, y + 0.008) for x, y in p], 0.004, JL, 0.5)
    # alt ribana
    t.poly([(0.0, 0.0), (0.36, 0.0), (0.36, 0.075), (0.0, 0.075)], tone(J, 0.9)); t.poly([(0.64, 0.0), (1.0, 0.0), (1.0, 0.075), (0.64, 0.075)], tone(J, 0.9))
    rib = (np.abs(((t.X * 90) % 1) - 0.5) < 0.12) & (t.Y < 0.075) & ((t.X < 0.36) | ((t.X > 0.64) & (t.X < 1.0)))
    t.mul(rib.astype(np.float32), 0.8)
    t.stroke([(0.0, 0.077), (0.36, 0.077)], 0.004, JD, taper=False); t.stroke([(0.64, 0.077), (1.0, 0.077)], 0.004, JD, taper=False)
    # ---------- ARKA (X 1..2)
    hood = [(1.18, 1.01), (1.82, 1.01), (1.78, 0.86), (1.66, 0.74), (1.5, 0.70), (1.34, 0.74), (1.22, 0.86)]
    t.poly(hood, tone(J, 0.9), smooth=True)
    t.stroke(hood[1:] + [hood[0]], 0.006, JD, taper=False)
    t.stroke([(1.30, 0.97), (1.40, 0.84), (1.5, 0.81), (1.60, 0.84), (1.70, 0.97)], 0.005, JD, 0.8)
    t.stroke([(1.5, 0.70), (1.5, 0.08)], 0.0025, JL, 0.7, taper=False, dash=(0.012, 0.009))
    for p in ([(1.10, 0.55), (1.18, 0.45), (1.22, 0.36)], [(1.90, 0.55), (1.82, 0.45), (1.78, 0.36)], [(1.35, 0.30), (1.45, 0.25)], [(1.65, 0.32), (1.57, 0.27)]):
        t.stroke(p, 0.006, JD, 0.85)
    t.poly([(1.0, 0.0), (2.0, 0.0), (2.0, 0.075), (1.0, 0.075)], tone(J, 0.9))
    rib = (np.abs(((t.X * 90) % 1) - 0.5) < 0.12) & (t.Y < 0.075) & (t.X > 1.0)
    t.mul(rib.astype(np.float32), 0.8); t.stroke([(1.0, 0.077), (2.0, 0.077)], 0.004, JD, taper=False)
    # tonlama
    t.shade_x(0, 1, 0.86, 0.16); t.shade_x(1, 2, 0.86, 0.16)
    t.shade_y(0.35, 0.0, 0.92)
    t.fabric(0.02)
    return t

def kevin_kot_bacak(W=512, H=1024, sag=True):
    D = C(20, 34, 62); DL = tone(D, 1.45); ST = C(176, 128, 70)
    t = Tuval(W, H, D, seed=21 if sag else 22)
    w = W / H  # 0.5
    m = (lambda x: x) if sag else (lambda x: w - x)   # iç taraf yansıt
    # ayak bileği kıvrımı (alt kısım ~ ayak)
    t.stroke([(m(0.03), 0.20), (m(0.25), 0.185), (m(0.47), 0.205)], 0.006, tone(D, 0.6), taper=False)
    t.stroke([(m(0.03), 0.212), (m(0.25), 0.197), (m(0.47), 0.217)], 0.004, DL, 0.6, taper=False)
    # dış dikiş
    t.stroke([(m(0.465), 0.98), (m(0.47), 0.22)], 0.0035, ST, 0.85, taper=False, dash=(0.016, 0.01))
    # diz kıvrımları
    for p in ([(m(0.12), 0.56), (m(0.24), 0.53), (m(0.36), 0.545)], [(m(0.16), 0.50), (m(0.27), 0.485)], [(m(0.10), 0.40), (m(0.22), 0.385), (m(0.33), 0.40)],
              [(m(0.30), 0.78), (m(0.40), 0.74)], [(m(0.08), 0.30), (m(0.18), 0.29)]):
        t.stroke(p, 0.006, DL, 0.45)
        t.stroke([(x, y - 0.010) for x, y in p], 0.0045, tone(D, 0.6), 0.6)
    # ön cep ağzı (üst dış köşe)
    t.stroke([(m(0.47), 0.80), (m(0.36), 0.86), (m(0.30), 0.95), (m(0.29), 1.01)], 0.0045, tone(D, 0.55), taper=False)
    t.stroke([(m(0.47), 0.785), (m(0.345), 0.85), (m(0.28), 0.95), (m(0.272), 1.01)], 0.003, ST, 0.85, taper=False, dash=(0.016, 0.01))
    # yıkama efekti: dizde açık
    kd = np.exp(-(((t.X - m(0.25)) / 0.16) ** 2 + ((t.Y - 0.52) / 0.2) ** 2))
    t.mul(kd, 1.25)
    t.fabric(0.03)
    t.knit(0.008, 0.04)
    return t

def kevin_kot_kalca(W=1024, H=1024):
    """kalça ön yüzü: görünen kısım v≈0.53-0.66 (gövde altı), altı bacak arası"""
    D = C(20, 34, 62); ST = C(176, 128, 70); BL = C(28, 22, 20)
    t = Tuval(W, H, D, seed=23)
    b0, b1 = 0.575, 0.665
    t.poly([(-0.01, b0), (1.01, b0), (1.01, 1.01), (-0.01, 1.01)], BL)
    t.stroke([(0, b0 + 0.006), (1, b0 + 0.006)], 0.003, C(70, 58, 50), taper=False)
    t.stroke([(0, b1 - 0.008), (1, b1 - 0.008)], 0.003, C(70, 58, 50), taper=False)
    t.poly([(0.455, b0 - 0.005), (0.545, b0 - 0.005), (0.545, b1 + 0.01), (0.455, b1 + 0.01)], C(160, 160, 166))
    t.poly([(0.47, b0 + 0.012), (0.53, b0 + 0.012), (0.53, b1 - 0.005), (0.47, b1 - 0.005)], BL)
    for x in (0.2, 0.8):
        t.poly([(x - 0.018, b0 - 0.02), (x + 0.018, b0 - 0.02), (x + 0.018, 1.0), (x - 0.018, 1.0)], D)
        t.stroke([(x - 0.018, b0 - 0.02), (x + 0.018, b0 - 0.02)], 0.002, ST, 0.8, taper=False)
    t.stroke([(0.5, b0 - 0.005), (0.5, 0.30)], 0.003, tone(D, 0.55), taper=False)
    t.stroke([(0.545, b0 - 0.01), (0.545, 0.40), (0.525, 0.36), (0.5, 0.35)], 0.003, ST, 0.85, taper=False, dash=(0.016, 0.01))
    t.fabric(0.03); t.knit(0.008, 0.04)
    return t

def kol(W=1024, H=1024, base=(84, 88, 95), cuff=None, cuff_rib=False, fold_dark=0.62, fold_light=1.28, line=None, seed=31):
    """silindirik kol: X 0..1 çevre (ön = 0.5), Y 1 = omuz, 0 = bilek"""
    B = C(*base); t = Tuval(W, H, B, seed=seed)
    FD = tone(B, fold_dark) if line is None else C(*line); FL = tone(B, fold_light)
    # dirsek kıvrımları (iç/ön taraf)
    for p in ([(0.38, 0.47), (0.47, 0.43), (0.58, 0.44)], [(0.42, 0.40), (0.50, 0.37), (0.56, 0.375)], [(0.36, 0.56), (0.44, 0.535)],
              [(0.62, 0.30), (0.70, 0.27)], [(0.30, 0.25), (0.38, 0.22)], [(0.88, 0.55), (0.95, 0.50)], [(0.05, 0.45), (0.12, 0.42)]):
        t.stroke(p, 0.009, FD, 0.85)
        if line is None: t.stroke([(x + 0.01, y + 0.014) for x, y in p], 0.006, FL, 0.45)
    if cuff is not None:
        cc = C(*cuff)
        t.poly([(-0.01, -0.01), (1.01, -0.01), (1.01, 0.12), (-0.01, 0.12)], cc)
        if cuff_rib:
            rib = (np.abs(((t.X * 70) % 1) - 0.5) < 0.15) & (t.Y < 0.12); t.mul(rib.astype(np.float32), 0.82)
        t.stroke([(0, 0.123), (1, 0.123)], 0.004, tone(cc, 0.6), taper=False)
    t.shade_y(0.6, 1.0, 1.06)
    t.fabric(0.02)
    return t

def gwen_etek(W=2048, H=512, n=28):
    G = C(92, 96, 102); t = Tuval(W, H, G, seed=41)
    L = W / H
    ph = (t.X / L * n) % 1.0
    # pli: her plinin bir yüzü açık, bir yüzü koyu, kat çizgisi
    face = np.where(ph < 0.55, 1.08 - 0.10 * ph / 0.55, 0.80 + 0.12 * (ph - 0.55) / 0.45)
    t.img *= face[..., None]
    crease = np.clip(1 - np.abs(ph - 0.55) / 0.035, 0, 1) * np.clip(1.2 - t.Y * 0.4, 0, 1)
    t.mul(crease, 0.6)
    hl = np.clip(1 - np.abs(ph - 0.02) / 0.03, 0, 1); t.mul(hl, 1.18)
    # bel bandı
    band = np.clip((t.Y - 0.86) / 0.01, 0, 1); t.img = t.img * (1 - band[..., None]) + tone(G, 0.9) * band[..., None]
    t.stroke([(0, 0.86), (L, 0.86)], 0.006, tone(G, 0.6), taper=False)
    t.stroke([(0, 0.875), (L, 0.875)], 0.003, tone(G, 1.25), 0.6, taper=False, dash=(0.03, 0.02))
    # etek ucu
    t.stroke([(0, 0.035), (L, 0.035)], 0.006, tone(G, 0.7), taper=False)
    t.shade_y(0.0, 0.85, 1.0)
    t.fabric(0.025)
    return t

def gwen_bacak(W=512, H=1024, z_sh=(-2.88, -2.5766), z_so=(-2.5766, -2.3324), z_top=-1.4288, z_bot=-2.88, sag=True):
    """bacak ön yüzü: ten / çorap / ayakkabı bölgeleri mevcut malzeme sınırlarına göre"""
    def v(z): return (z - z_bot) / (z_top - z_bot)
    SK = C(238, 204, 178); SO = C(236, 236, 232); SH = C(18, 18, 20)
    t = Tuval(W, H, SK, seed=51 if sag else 52)
    w = W / H; vs, vo = v(z_sh[1]), v(z_so[1])
    t.poly([(-0.01, -0.01), (w + 0.01, -0.01), (w + 0.01, vs), (-0.01, vs)], SH, feather=0.5)
    t.poly([(-0.01, vs), (w + 0.01, vs), (w + 0.01, vo), (-0.01, vo)], SO, feather=0.5)
    # çorap ribana
    rib = (np.abs(((t.X * 60) % 1) - 0.5) < 0.18) & (t.Y > vs) & (t.Y < vo); t.mul(rib.astype(np.float32), 0.9)
    t.stroke([(0, vo - 0.01), (w, vo - 0.01)], 0.004, C(200, 200, 196), taper=False)
    # ayakkabı: bağcık/kayış ve parlama
    t.stroke([(0.04, vs - 0.035), (w - 0.04, vs - 0.035)], 0.010, C(40, 40, 44), taper=False)
    t.poly([(w/2 - 0.03, vs - 0.05), (w/2 + 0.03, vs - 0.05), (w/2 + 0.03, vs - 0.02), (w/2 - 0.03, vs - 0.02)], C(150, 150, 156))
    hl = np.exp(-(((t.X - 0.32*w*2) / 0.08) ** 2 + ((t.Y - vs * 0.45) / 0.03) ** 2)); t.put(hl, C(90, 92, 100), 0.6)
    t.stroke([(0.02, 0.012), (w - 0.02, 0.012)], 0.005, C(60, 60, 66), taper=False)
    # diz gölgesi
    kd = np.exp(-(((t.Y - 0.72) / 0.05) ** 2)) * np.exp(-(((t.X - w/2) / 0.2) ** 2)); t.mul(kd, 0.94)
    t.fabric(0.012)
    return t


# ======================= ALTIN EJDERHA (Gwen ninja) =======================
GOLD = (213, 173, 98)

def _offset(sp, wf):
    """spine noktaları + genişlik fonksiyonu -> sol/sağ kenar, normal"""
    sp = np.array(sp, float); n = len(sp)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]); s = L / L[-1]
    tg = np.gradient(sp, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-12
    nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
    w = np.array([wf(x) for x in s])[:, None]
    return sp + nr * w, sp - nr * w, nr, tg, s, w[:, 0]

def ejderha(t, ctrl, sc=1.0, spike_side=1, gold=GOLD):
    G = C(*gold); GD = C(150, 108, 42); GL = C(242, 210, 130)
    sp = np.array(Tuval.smooth(ctrl, 14), float)
    def wf(s):
        if s < 0.10: return sc * (0.036 + 0.020 * (s / 0.10))       # boyun
        if s < 0.40: return sc * 0.056
        return sc * max(0.004, 0.056 * (1 - (s - 0.40) / 0.60) ** 1.1)
    A, Bv, nr, tg, s, w = _offset(sp, wf)
    side_pts = A if spike_side > 0 else Bv
    body = [tuple(p) for p in A] + [tuple(p) for p in Bv[::-1]]
    # sırt dikenleri (gölge + altın)
    spikes = []
    k = 0
    for i in range(4, len(sp) - 6, 8):
        if s[i] > 0.85: break
        h = sc * 0.036 * (1 - s[i] * 0.55) * (1.0 if k % 2 == 0 else 0.75); k += 1
        base0 = side_pts[i]; base1 = side_pts[min(i + 8, len(sp) - 1)]
        outv = nr[i] * spike_side
        tip = side_pts[i] + outv * h + tg[i] * h * 1.1
        spikes.append([tuple(base0), tuple(tip), tuple(base1)])
    for sp_ in spikes: t.poly([(x + 0.004, y - 0.004) for x, y in sp_], GD, 0.5)
    t.poly([(x + 0.004, y - 0.004) for x, y in body], GD, 0.5)
    for sp_ in spikes: t.poly(sp_, G)
    t.poly(body, G)
    # pullar: gövde boyunca enine yaylar
    for i in range(8, len(sp) - 6, 5):
        if s[i] > 0.85: break
        c = sp[i]; a = c + nr[i] * w[i] * 0.8; b = c - nr[i] * w[i] * 0.8; m = c - tg[i] * w[i] * 0.45
        t.stroke([tuple(a), tuple(m), tuple(b)], 0.0028 * sc, GD, 0.8)
    # karın çizgisi + parlama
    t.stroke([tuple(p) for p in (sp - nr * (w[:, None] * 0.55) * spike_side)[2:-6:3]], 0.0028 * sc, GD, 0.7)
    t.stroke([tuple(p) for p in (sp + nr * (w[:, None] * 0.45) * spike_side)[2:int(len(sp) * 0.7):3]], 0.004 * sc, GL, 0.7)
    # kafa
    h0 = sp[0]; f = h0 - sp[3]; f /= np.linalg.norm(f); n = np.array([-f[1], f[0]]) * spike_side
    hs = sc * 1.35
    def P(a, b): return tuple(h0 + f * a * hs + n * b * hs)
    head = [P(0.0, 0.032), P(0.030, 0.040), P(0.058, 0.030), P(0.088, 0.016), P(0.096, 0.004), P(0.070, -0.002),
            P(0.092, -0.016), P(0.080, -0.026), P(0.045, -0.022), P(0.020, -0.034), P(-0.010, -0.030)]
    horn = [P(0.020, 0.036), P(-0.045, 0.080), P(-0.020, 0.040), P(-0.050, 0.055), P(-0.006, 0.026)]
    mane = [[P(-0.005, -0.028), P(-0.045, -0.050), P(-0.020, -0.012)], [P(-0.020, -0.015), P(-0.060, -0.022), P(-0.030, 0.005)]]
    for poly_ in [horn] + mane + [head]: t.poly([(x + 0.004, y - 0.004) for x, y in poly_], GD, 0.5)
    for poly_ in [horn] + mane: t.poly(poly_, G)
    t.poly(head, G)
    t.stroke([P(0.070, -0.002), P(0.045, -0.006), P(0.030, -0.010)], 0.003 * sc, GD, taper=False)   # ağız
    t.stroke([P(0.050, 0.030), P(0.075, 0.020)], 0.0025 * sc, GL, 0.8)                                # burun parlaması
    t.poly([P(0.030, 0.012), P(0.044, 0.020), P(0.040, 0.008)], GD)                                  # göz
    t.poly([P(0.091, 0.003), P(0.086, 0.008), P(0.083, 0.002)], C(250, 245, 230))                    # diş
    # kuyruk ucu alevi
    e = sp[-1]; fe = sp[-1] - sp[-4]; fe /= np.linalg.norm(fe); ne = np.array([-fe[1], fe[0]])
    fl = [tuple(e - ne * 0.01 * sc), tuple(e + fe * 0.035 * sc + ne * 0.015 * sc), tuple(e + fe * 0.01 * sc), tuple(e + fe * 0.03 * sc - ne * 0.02 * sc), tuple(e + ne * 0.008 * sc)]
    t.poly(fl, G, feather=1.5)

def gwen_ninja_ejderha(orj_img, base=(89, 93, 101)):
    """orj_img: (H,W,3) float, satır 0 = alt. Yaprakları sil, ejderha çiz."""
    H, W = orj_img.shape[:2]
    t = Tuval(W, H, (0, 0, 0)); t.img = orj_img.copy()
    a = t.img
    gold = (a[..., 0] > 0.55) & (a[..., 1] > 0.40) & (a[..., 2] < 0.58) & (a[..., 0] - a[..., 2] > 0.2)
    near = _box(gold.astype(np.float32), 16) > 0.01
    bl = C(*base).mean()
    blue = (a[..., 2] - a[..., 0] > 0.15); dark = a.mean(-1) < 0.13
    m = (_box(gold.astype(np.float32), 6) > 0.01) | (near & (a.mean(-1) > bl + 0.015))
    m &= ~blue & ~dark
    region = ((t.X < 1.0) & (t.Y > 0.18)) | ((t.X > 1.15) & (t.X < 1.85) & (t.Y > 0.35))
    m &= region
    fill = np.ones_like(a) * C(*base)
    n = _box(t.rng.standard_normal((H, W)).astype(np.float32), 1) * 3
    fill *= (1 + 0.02 * n)[..., None]
    t.img = np.where(m[..., None], fill, a)
    # ön: yakaların yanında, kafalar omuzda içe bakar
    L = [(0.215, 0.855), (0.155, 0.80), (0.115, 0.68), (0.13, 0.55), (0.17, 0.44), (0.19, 0.33)]
    ejderha(t, L, 1.0, spike_side=-1)
    ejderha(t, [(1 - x, y) for x, y in L], 1.0, spike_side=1)
    # arka
    Lb = [(1.385, 0.83), (1.32, 0.79), (1.27, 0.71), (1.29, 0.59), (1.35, 0.50), (1.39, 0.44)]
    ejderha(t, Lb, 0.85, spike_side=-1)
    ejderha(t, [(3 - x, y) for x, y in Lb], 0.85, spike_side=1)
    return t
