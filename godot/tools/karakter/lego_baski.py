# LEGO baskı tarzı normal kıyafetler (ninja kostümleriyle aynı dil):
# düz plastik rengi + 1-2 baskı rengi, kalın sivri uçlu çizgiler, gradyan / kumaş dokusu / dikiş noktası yok.
# detay.py ve aga.py'den sonra exec edilir (Tuval, C, tone, aga_ceket, KOT, KEHR).
import numpy as np


def _duz(T):
    for n in ("fabric", "knit", "shade_x", "shade_y"):
        setattr(T, n, lambda self, *a, **k: None)


# ---------------- BACAK (512x1024, X 0..0.5, ön orta ≈0.25, dış yan ≈0.47)
def lego_bacak(base, baski, W=512, H=1024, bot=None, sag=True):
    B = C(*base); P = C(*baski); K = tone(B, 0.55); KS = C(14, 16, 20)
    t = Tuval(W, H, B, seed=3)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    if bot is not None:
        t.poly([(-0.01, -0.01), (w + 0.01, -0.01), (w + 0.01, 0.17), (-0.01, 0.17)], C(*bot))
        t.stroke([(0, 0.172), (w, 0.172)], 0.008, tone(C(*bot), 0.5), taper=False)
        t.stroke([(m(0.06), 0.09), (m(0.20), 0.10)], 0.007, C(78, 80, 86))
    # ön cep ağzı: kalın açık baskı + koyu iç çizgi
    pk = [(m(0.49), 0.80), (m(0.38), 0.85), (m(0.31), 0.93), (m(0.29), 1.02)]
    t.stroke(pk, 0.010, KS, taper=False)
    # diz kıvrımları (sivri uçlu, baskı rengi)
    for p in ([(m(0.10), 0.55), (m(0.22), 0.52), (m(0.34), 0.54)], [(m(0.14), 0.46), (m(0.26), 0.445)], [(m(0.30), 0.72), (m(0.40), 0.68)]):
        t.stroke(p, 0.010, KS)
    # paça
    y0 = 0.20 if bot is None else 0.19
    t.stroke([(m(0.02), y0 + 0.02), (m(0.24), y0), (m(0.48), y0 + 0.025)], 0.009, KS)
    return t


# ---------------- KALÇA (1024x1024, kemer bandı b0..b1)
def lego_kalca(base, baski, toka, W=1024, H=1024):
    B = C(*base); P = C(*baski); BL = C(26, 22, 20); TK = C(*toka); KK = C(12, 12, 14)
    t = Tuval(W, H, B, seed=5)
    b0, b1 = 0.575, 0.665
    t.poly([(-0.01, b0), (1.01, b0), (1.01, 1.01), (-0.01, 1.01)], BL)
    for x in (0.18, 0.82):                                          # kemer köprüleri
        t.poly([(x - 0.02, b0 - 0.03), (x + 0.02, b0 - 0.03), (x + 0.02, b1 + 0.01), (x - 0.02, b1 + 0.01)], B)
        t.stroke([(x - 0.02, b0 - 0.03), (x - 0.02, b1 + 0.01)], 0.004, KK, taper=False)
        t.stroke([(x + 0.02, b0 - 0.03), (x + 0.02, b1 + 0.01)], 0.004, KK, taper=False)
    t.poly([(0.445, b0 - 0.01), (0.555, b0 - 0.01), (0.555, b1 + 0.012), (0.445, b1 + 0.012)], TK)   # toka
    t.poly([(0.47, b0 + 0.014), (0.53, b0 + 0.014), (0.53, b1 - 0.012), (0.47, b1 - 0.012)], BL)
    t.stroke([(0.445, b0 - 0.01), (0.555, b0 - 0.01), (0.555, b1 + 0.012), (0.445, b1 + 0.012), (0.445, b0 - 0.01)], 0.004, KK, taper=False)
    t.stroke([(0.5, b0 - 0.01), (0.5, 0.33)], 0.007, KK, taper=False)                  # fermuar
    t.stroke([(0.555, b0 - 0.02), (0.555, 0.40), (0.53, 0.35), (0.5, 0.335)], 0.008, KK, taper=False)
    return t


# ---------------- KOL (1024x1024, X çevre, ön 0.5; Y 1 omuz, 0 bilek)
def lego_kol(base, manset=None, W=1024, H=1024):
    B = C(*base); K = C(14, 16, 20)
    t = Tuval(W, H, B, seed=7)
    for p in ([(0.40, 0.46), (0.49, 0.42), (0.60, 0.44)], [(0.44, 0.37), (0.53, 0.35)]):   # dirsek
        t.stroke(p, 0.012, K)
    if manset is not None:
        M = C(*manset)
        t.poly([(-0.01, -0.01), (1.01, -0.01), (1.01, 0.12), (-0.01, 0.12)], M)
        t.stroke([(0, 0.122), (1, 0.122)], 0.008, K, taper=False)
    return t


# ---------------- GWEN ETEK (2048x512, X 0..4 çevre)
def lego_etek(W=2048, H=512, n=14):
    G = C(92, 96, 102); K = C(16, 16, 20); L = tone(G, 1.35)
    t = Tuval(W, H, G, seed=9)
    Lw = W / H
    for i in range(n):
        x = (i + 0.5) * Lw / n
        t.stroke([(x, 0.02), (x + 0.01, 0.45), (x + 0.015, 0.80)], 0.014, K)                     # pli katı
        t.stroke([(x + 0.06, 0.02), (x + 0.065, 0.30)], 0.008, L)                                 # pli parlaması
    t.poly([(-0.01, 0.84), (Lw + 0.01, 0.84), (Lw + 0.01, 1.01), (-0.01, 1.01)], tone(G, 0.82))  # bel
    t.stroke([(0, 0.84), (Lw, 0.84)], 0.012, K, taper=False)
    t.stroke([(0, 0.025), (Lw, 0.025)], 0.012, K, taper=False)
    return t


# ---------------- GWEN BACAK (ten / çorap / ayakkabı)
def lego_gwen_bacak(W=512, H=1024, z_sh=(-2.88, -2.5766), z_so=(-2.5766, -2.3324), z_top=-1.4288, z_bot=-2.88):
    def v(z): return (z - z_bot) / (z_top - z_bot)
    SK = C(238, 204, 178); SO = C(240, 240, 236); SH = C(20, 20, 22); KK = C(40, 40, 46)
    t = Tuval(W, H, SK, seed=11)
    w = W / H; vs, vo = v(z_sh[1]), v(z_so[1])
    t.poly([(-0.01, -0.01), (w + 0.01, -0.01), (w + 0.01, vs), (-0.01, vs)], SH)
    t.poly([(-0.01, vs), (w + 0.01, vs), (w + 0.01, vo), (-0.01, vo)], SO)
    t.stroke([(0, vo), (w, vo)], 0.008, C(150, 150, 150), taper=False)
    t.stroke([(0, vo - 0.025), (w, vo - 0.025)], 0.006, C(190, 190, 188), taper=False)
    t.stroke([(0.03, vs - 0.04), (w - 0.03, vs - 0.04)], 0.016, KK, taper=False)                   # kayış
    t.poly([(w/2 - 0.035, vs - 0.06), (w/2 + 0.035, vs - 0.06), (w/2 + 0.035, vs - 0.02), (w/2 - 0.035, vs - 0.02)], C(170, 172, 178))
    t.stroke([(0.10, vs * 0.45), (0.22, vs * 0.50)], 0.010, C(96, 98, 108))                       # parlak vurgu
    return t


# ---------------- GWEN KAZAK (1024x512: ön X 0..1, arka 1..2)
def lego_gwen_kazak(W=1024, H=512):
    T = C(37, 100, 111); TD = C(26, 74, 82); TL = C(78, 150, 160); KK = C(12, 18, 20); WH = C(236, 236, 232)
    t = Tuval(W, H, T, seed=13)
    # V yaka bandı
    t.poly([(0.26, 1.01), (0.74, 1.01), (0.5, 0.56)], TD)
    t.poly([(0.32, 1.01), (0.68, 1.01), (0.5, 0.66)], WH)
    t.stroke([(0.26, 1.0), (0.5, 0.56), (0.74, 1.0)], 0.010, KK, taper=False)
    t.stroke([(0.32, 1.0), (0.5, 0.66), (0.68, 1.0)], 0.007, KK, taper=False)
    t.stroke([(0.42, 0.99), (0.5, 0.86)], 0.007, C(180, 180, 178))          # gömlek yaka çizgisi
    t.stroke([(0.58, 0.99), (0.5, 0.86)], 0.007, C(180, 180, 178))
    # kıvrımlar (açık baskı, sivri uçlu)
    for p in ([(0.06, 0.62), (0.14, 0.52), (0.18, 0.42)], [(0.94, 0.62), (0.86, 0.52), (0.82, 0.42)],
              [(0.34, 0.36), (0.44, 0.31), (0.52, 0.31)], [(0.66, 0.40), (0.58, 0.35)]):
        t.stroke(p, 0.011, KK)
    # etek ribanası (ön + arka)
    for x0, x1 in ((0.0, 1.0), (1.0, 2.0)):
        t.poly([(x0, -0.01), (x1, -0.01), (x1, 0.10), (x0, 0.10)], TD)
        t.stroke([(x0, 0.10), (x1, 0.10)], 0.010, KK, taper=False)
        for i in range(24):
            x = x0 + (i + 0.5) / 24
            t.stroke([(x, 0.0), (x, 0.085)], 0.005, KK, taper=False)
    # arka
    t.poly([(1.36, 1.01), (1.64, 1.01), (1.60, 0.93), (1.40, 0.93)], TD)
    t.poly([(1.41, 1.01), (1.59, 1.01), (1.57, 0.96), (1.43, 0.96)], WH)
    t.stroke([(1.36, 1.0), (1.40, 0.93), (1.60, 0.93), (1.64, 1.0)], 0.010, KK, taper=False)
    for p in ([(1.08, 0.60), (1.16, 0.48), (1.20, 0.38)], [(1.92, 0.60), (1.84, 0.48), (1.80, 0.38)], [(1.40, 0.30), (1.5, 0.27), (1.60, 0.30)]):
        t.stroke(p, 0.011, KK)
    return t


# ---------------- AGA CEKET: mevcut çizimi LEGO çizgi diline çevir
def lego_aga_ceket():
    orig = Tuval.stroke
    def st(self, pts, w, c, op=1.0, taper=True, dash=None, soft=1.0):
        if dash is not None or soft > 1.5:      # dikiş noktaları ve yumuşak gölgeler yok
            return
        cc = np.asarray(c, np.float32)
        if cc.mean() > 0.30 and op < 0.7:      # açık vurgu çizgileri yok
            return
        if cc.mean() < 0.30: cc = C(14, 16, 20)  # koyu çizgiler -> neredeyse siyah (Kevin ceketi gibi)
        return orig(self, pts, w * 1.7, cc, 1.0, taper, None, 1.0)
    Tuval.stroke = st
    try:
        t = aga_ceket()
    finally:
        Tuval.stroke = orig
    return t


# ---------------- AGA: açık fermuarlı yarış ceketi (fıstık yeşili, tek düz beyaz şerit; logo/numara yok)
LIME = (118, 188, 44)


def lego_aga_yaris_ceket(W=2048, H=1024):
    J = C(*LIME); JD = tone(J, 0.78); KS = C(14, 16, 20); WH = C(240, 240, 236)
    TS = C(*KOMUR); TSL = C(70, 72, 78); ZP = C(92, 94, 100)
    t = Tuval(W, H, J, seed=81)
    # ---- ÖN: içte siyah tişört
    tee = [(0.31, 1.01), (0.69, 1.01), (0.66, 0.60), (0.64, 0.20), (0.635, -0.02), (0.365, -0.02), (0.36, 0.20), (0.34, 0.60)]
    t.poly(tee, TS, smooth=True)
    t.stroke([(0.39, 1.0), (0.44, 0.94), (0.5, 0.925), (0.56, 0.94), (0.61, 1.0)], 0.012, TSL, taper=False)
    t.poly([(0.5, 0.72), (0.535, 0.665), (0.5, 0.61), (0.465, 0.665)], C(*KEHR))            # Aga'nın kendi elmas işareti
    t.poly([(0.5, 0.695), (0.515, 0.665), (0.5, 0.635), (0.485, 0.665)], TS)
    for p in ([(0.41, 0.48), (0.47, 0.44), (0.53, 0.435)], [(0.59, 0.32), (0.53, 0.29)]):
        t.stroke(p, 0.010, TSL)
    # beyaz şerit (giyenin sol göğsü): omuzdan eteğe düz
    sx0, sx1 = 0.805, 0.875
    t.poly([(sx0, -0.01), (sx1, -0.01), (sx1, 1.01), (sx0, 1.01)], WH)
    t.stroke([(sx0, -0.01), (sx0, 1.01)], 0.007, KS, taper=False); t.stroke([(sx1, -0.01), (sx1, 1.01)], 0.007, KS, taper=False)
    # açık fermuar: iki kenarda fermuar dişi bandı + koyu kontur
    for s in (-1, 1):
        e = [(0.5 + s*0.19, 1.01), (0.5 + s*0.16, 0.60), (0.5 + s*0.14, 0.20), (0.5 + s*0.135, -0.01)]
        t.stroke(e, 0.016, ZP, taper=False)
        t.stroke([(x - s*0.012, y) for x, y in e], 0.006, KS, taper=False)
        t.stroke([(x + s*0.012, y) for x, y in e], 0.006, KS, taper=False)
    # dik yaka (omuzlara doğru dar bant) + çıtçıt
    for s in (-1, 1):
        cb = [(0.5 + s*0.19, 0.99), (0.5 + s*0.27, 0.975), (0.5 + s*0.36, 0.985)]
        t.stroke(cb, 0.010, KS)
    t.poly([(0.30, 0.94), (0.33, 0.94), (0.33, 0.91), (0.30, 0.91)], ZP); t.stroke([(0.30, 0.91), (0.33, 0.91), (0.33, 0.94), (0.30, 0.94), (0.30, 0.91)], 0.004, KS, taper=False)
    # eğik cep ağızları
    for s in (-1, 1):
        x = 0.5 + s*0.24
        t.stroke([(x, 0.36), (x + s*0.03, 0.20)], 0.011, KS, taper=False)
    # kıvrımlar
    for p in ([(0.06, 0.64), (0.12, 0.55), (0.15, 0.46)], [(0.94, 0.64), (0.90, 0.55)], [(0.10, 0.34), (0.16, 0.28)], [(0.69, 0.50), (0.73, 0.42)]):
        t.stroke(p, 0.011, KS)
    # bel bandı
    for x0, x1 in ((0.0, 0.365), (0.635, 1.0)):
        t.poly([(x0, -0.01), (x1, -0.01), (x1, 0.07), (x0, 0.07)], JD)
        t.stroke([(x0, 0.07), (x1, 0.07)], 0.008, KS, taper=False)
    # ---- ARKA
    bx0, bx1 = 1.125, 1.195                                                                  # şerit omuzdan sırta iner
    t.poly([(bx0, 0.07), (bx1, 0.07), (bx1, 1.01), (bx0, 1.01)], WH)
    t.stroke([(bx0, 0.07), (bx0, 1.01)], 0.007, KS, taper=False); t.stroke([(bx1, 0.07), (bx1, 1.01)], 0.007, KS, taper=False)
    t.stroke([(1.30, 0.985), (1.5, 0.97), (1.70, 0.985)], 0.010, KS)                         # yaka
    for p in ([(1.42, 0.40), (1.5, 0.36), (1.58, 0.40)], [(1.90, 0.60), (1.84, 0.48), (1.80, 0.40)], [(1.30, 0.62), (1.34, 0.52)]):
        t.stroke(p, 0.011, KS)
    t.poly([(1.0, -0.01), (2.0, -0.01), (2.0, 0.07), (1.0, 0.07)], JD); t.stroke([(1.0, 0.07), (2.0, 0.07)], 0.008, KS, taper=False)
    return t


def lego_aga_yaris_kol(W=1024, H=1024):
    J = C(*LIME); KS = C(14, 16, 20); WH = C(240, 240, 236)
    t = lego_kol(LIME, tuple(int(v * 255) for v in tone(J, 0.78)))
    for y0, y1 in ((0.66, 0.70), (0.73, 0.77)):                                                # kolda iki beyaz şerit
        t.poly([(-0.01, y0), (1.01, y0), (1.01, y1), (-0.01, y1)], WH)
        t.stroke([(0, y0), (1, y0)], 0.006, KS, taper=False); t.stroke([(0, y1), (1, y1)], 0.006, KS, taper=False)
    return t


# ================= DÜNYA KOORDİNATINDA GÖVDE ÇİZİMİ =================
# Gövdenin UV'si yamuk ve üçgen üçgen eğik açılmış: UV'de düz çizilen dikey şerit modelde kırılır.
# Çözüm: ön/arka yüzü gerçek (x, z) koordinatlarında dikdörtgen tuvale çiz, sonra UV'ye çarpıt.
# Ön tuval: soldan sağa x = -0.76..0.76 (kameradan bakınca), z = -1.28..0. Arka tuval: arkadan bakınca soldan sağa.
import json as _json, os as _os
GX0, GW, GZ0, GH = -0.76, 1.52, -1.28, 1.28


def P(x, z):
    """dünya (x, z) -> gövde tuvali koordinatı"""
    return ((x - GX0) / GH, (z - GZ0) / GH)


def govde_tuvali(base, res=1600, seed=1):
    return Tuval(int(res * GW / GH), res, C(*base), seed=seed)


def govde_carpit(on, arka, base, W=2048, H=1024, uvjson=None):
    from scipy import ndimage
    uvjson = uvjson or _os.path.join(_os.path.dirname(_os.path.abspath(__file__)) if "__file__" in globals() else ".", "torso_uv.json")
    tris = _json.load(open(uvjson))
    v, u = np.mgrid[0:H, 0:W].astype(np.float64)
    u = (u + 0.5) / W; v = (v + 0.5) / H
    out = np.zeros((H, W, 3), np.float32); out[:] = C(*base)
    best = np.full((H, W), -9.0); X = np.zeros((H, W)); Z = np.zeros((H, W)); side = np.zeros((H, W))
    for tr in tris:
        a, b, c, sd = tr[0], tr[1], tr[2], tr[3][0]
        half = (u >= 0.5) if sd > 0 else (u < 0.5)
        (x1, z1, u1, v1), (x2, z2, u2, v2), (x3, z3, u3, v3) = a, b, c
        den = (v2 - v3) * (u1 - u3) + (u3 - u2) * (v1 - v3)
        if abs(den) < 1e-12: continue
        l1 = ((v2 - v3) * (u - u3) + (u3 - u2) * (v - v3)) / den
        l2 = ((v3 - v1) * (u - u3) + (u1 - u3) * (v - v3)) / den
        l3 = 1 - l1 - l2
        mn = np.minimum(np.minimum(l1, l2), l3)
        sel = half & (mn > best)
        L1, L2, L3 = [np.clip(l, 0, 1) for l in (l1, l2, l3)]
        s = L1 + L2 + L3; L1, L2, L3 = L1 / s, L2 / s, L3 / s
        best[sel] = mn[sel]
        X[sel] = (L1 * x1 + L2 * x2 + L3 * x3)[sel]; Z[sel] = (L1 * z1 + L2 * z2 + L3 * z3)[sel]; side[sel] = sd
    for sd, tv in ((-1, on), (1, arka)):
        m = side == sd
        img = tv.img; th, tw = img.shape[:2]
        xs = X if sd < 0 else -X                      # arka tuval arkadan bakış: x ters
        px = (xs - GX0) / GW * tw - 0.5; py = (Z - GZ0) / GH * th - 0.5
        for ch in range(3):
            out[..., ch][m] = ndimage.map_coordinates(img[..., ch], [py[m], px[m]], order=1, mode="nearest")
    return out          # satır 0 = v 0 (alt)


def lego_aga_yaris_ceket2():
    J = C(*LIME); JD = tone(J, 0.78); KS = C(14, 16, 20); WH = C(240, 240, 236)
    TS = C(*KOMUR); TSL = C(70, 72, 78); ZP = C(92, 94, 100)
    on = govde_tuvali(LIME, seed=81); ar = govde_tuvali(LIME, seed=82)
    ex_t, ex_b = 0.20, 0.17                                  # ceket kenarı (merkezden yarı genişlik): üst / alt
    # ---- ÖN
    on.poly([P(-ex_t, 0.02), P(ex_t, 0.02), P(ex_b, -1.30), P(-ex_b, -1.30)], TS)       # tişört
    on.stroke([P(-0.14, 0.0), P(-0.08, -0.06), P(0, -0.075), P(0.08, -0.06), P(0.14, 0.0)], 0.012, TSL, taper=False)
    d = [P(0, -0.30), P(0.035, -0.36), P(0, -0.42), P(-0.035, -0.36)]
    on.poly(d, C(*KEHR)); on.poly([P(0, -0.33), P(0.016, -0.36), P(0, -0.39), P(-0.016, -0.36)], TS)
    for p in ([P(-0.10, -0.62), P(-0.02, -0.66), P(0.06, -0.655)], [P(0.10, -0.90), P(0.03, -0.93)]):
        on.stroke(p, 0.010, TSL)
    # bel bandı (ceket kısmı)
    for s in (-1, 1):
        xa, xb = s * ex_b, s * 0.80
        on.poly([P(xa, -1.30), P(xb, -1.30), P(xb, -1.17), P(xa, -1.17)], JD)
        on.stroke([P(xa, -1.17), P(xb, -1.17)], 0.008, KS, taper=False)
    # beyaz şerit (giyenin sol göğsü = kameradan sağ), tamamen dikey
    sx0, sx1 = 0.33, 0.42
    on.poly([P(sx0, -1.17), P(sx1, -1.17), P(sx1, 0.02), P(sx0, 0.02)], WH)
    for x in (sx0, sx1): on.stroke([P(x, -1.17), P(x, 0.02)], 0.007, KS, taper=False)
    # açık fermuar
    for s in (-1, 1):
        e = [P(s * ex_t, 0.02), P(s * ex_b, -1.30)]
        on.stroke(e, 0.018, ZP, taper=False)
        on.stroke([P(s * (ex_t - 0.018), 0.02), P(s * (ex_b - 0.018), -1.30)], 0.006, KS, taper=False)
        on.stroke([P(s * (ex_t + 0.018), 0.02), P(s * (ex_b + 0.018), -1.30)], 0.006, KS, taper=False)
    # dik yaka: omuz şeridinde
    for s in (-1, 1):
        on.stroke([P(s * (ex_t + 0.02), -0.035), P(s * 0.30, -0.045), P(s * 0.44, -0.04)], 0.010, KS)
    # eğik cep ağızları
    on.stroke([P(-0.52, -0.74), P(-0.58, -0.98)], 0.011, KS, taper=False)
    on.stroke([P(0.52, -0.74), P(0.58, -0.98)], 0.011, KS, taper=False)
    # kıvrımlar (az ve kenarlarda)
    for p in ([P(-0.60, -0.30), P(-0.50, -0.42), P(-0.45, -0.55)], [P(0.62, -0.32), P(0.56, -0.46)], [P(-0.34, -0.95), P(-0.28, -1.05)]):
        on.stroke(p, 0.011, KS)
    # ---- ARKA (arkadan bakış: x_arka = -x)
    bx0, bx1 = -sx1, -sx0
    ar.poly([P(bx0, -1.17), P(bx1, -1.17), P(bx1, 0.02), P(bx0, 0.02)], WH)
    for x in (bx0, bx1): ar.stroke([P(x, -1.17), P(x, 0.02)], 0.007, KS, taper=False)
    ar.stroke([P(-0.22, -0.03), P(0, -0.05), P(0.22, -0.03)], 0.010, KS)                    # yaka
    ar.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.17), P(-0.80, -1.17)], JD)
    ar.stroke([P(-0.80, -1.17), P(0.80, -1.17)], 0.008, KS, taper=False)
    for p in ([P(0.62, -0.30), P(0.54, -0.46), P(0.50, -0.58)], [P(-0.62, -0.62), P(-0.55, -0.80)]):
        ar.stroke(p, 0.011, KS)
    return govde_carpit(on, ar, LIME)
