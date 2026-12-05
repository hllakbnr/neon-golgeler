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
LIME = (30, 84, 50)   # koyu orman yeşili (adı eski)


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


# ================= STEVE NİNJA (Teknoloji) — özgün tasarım =================
SN_G = (30, 84, 50); SN_GD = (20, 58, 36); SN_T = (44, 206, 196); SN_W = (240, 240, 236); SN_K = (14, 16, 20)


def _devre(t, pts, w=0.010, dugum=0.018):
    """turkuaz devre izi: köşeli yol + uçta içi boş düğüm"""
    T = C(*SN_T); K = C(*SN_K)
    segs = list(zip(pts[:-1], pts[1:]))                      # köşeli: her parça ayrı çizilir
    for a, b in segs: t.stroke([a, b], w + 0.006, K, taper=False)
    for a, b in segs: t.stroke([a, b], w, T, taper=False)
    for p in (pts[-1],):
        r = dugum
        circ = [(p[0] + r * math.cos(a), p[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20)]
        t.poly(circ, K); t.poly([(p[0] + r * 0.65 * math.cos(a), p[1] + r * 0.65 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20)], T)
        t.poly([(p[0] + r * 0.3 * math.cos(a), p[1] + r * 0.3 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)], K)


def steve_ninja_govde():
    G = C(*SN_G); GD = C(*SN_GD); K = C(*SN_K); W = C(*SN_W); T = C(*SN_T); BL = C(22, 24, 28)
    on = govde_tuvali(SN_G, seed=91); ar = govde_tuvali(SN_G, seed=92)
    # --- ÖN: içte siyah alt giysi (V), çapraz kapanan üst
    on.poly([P(-0.30, 0.02), P(0.30, 0.02), P(0.0, -0.50)], BL)
    # alttaki yaka (kameradan sol omuzdan sağa iner) koyu yeşil, üstteki yaka beyaz biyeli
    on.poly([P(-0.30, 0.02), P(-0.18, 0.02), P(0.30, -0.62), P(0.30, -0.80)], GD)
    on.stroke([P(-0.30, 0.02), P(0.30, -0.80)], 0.008, K, taper=False)
    on.stroke([P(-0.18, 0.02), P(0.30, -0.62)], 0.008, K, taper=False)
    lap_o = [P(0.30, 0.02), P(0.42, 0.02), P(-0.42, -1.00), P(-0.56, -1.00)]                 # üst kat yaka (beyaz biye)
    on.poly(lap_o, W)
    on.stroke([P(0.30, 0.02), P(-0.56, -1.00)], 0.008, K, taper=False)
    on.stroke([P(0.42, 0.02), P(-0.42, -1.00)], 0.008, K, taper=False)
    on.stroke([P(0.36, 0.02), P(-0.49, -1.00)], 0.004, C(180, 182, 184), taper=False)
    # omuz zırhı (kameradan sağ omuz): katmanlı plakalar
    for i, (z0, z1) in enumerate(((-0.02, -0.16), (-0.14, -0.28))):
        x0 = 0.48 + i * 0.03
        on.poly([P(x0, z0), P(0.80, z0 - 0.02), P(0.80, z1 - 0.02), P(x0 + 0.02, z1)], GD)
        on.stroke([P(x0, z0), P(0.80, z0 - 0.02)], 0.008, K, taper=False)
        on.stroke([P(x0 + 0.02, z1), P(0.80, z1 - 0.02)], 0.008, K, taper=False)
        on.stroke([P(x0, z0), P(x0 + 0.02, z1)], 0.008, K, taper=False)
        on.stroke([P(x0 + 0.04, z1 + 0.03), P(0.78, z1 + 0.01)], 0.006, T, taper=False)
    # devre izleri (göğüs ve karın)
    _devre(on, [P(0.36, -0.40), P(0.46, -0.40), P(0.52, -0.46), P(0.52, -0.62)])
    _devre(on, [P(0.40, -0.52), P(0.44, -0.56), P(0.44, -0.78), P(0.58, -0.86)])
    _devre(on, [P(-0.20, -0.30), P(-0.36, -0.30), P(-0.44, -0.38), P(-0.44, -0.55)])
    _devre(on, [P(-0.56, -0.62), P(-0.62, -0.70), P(-0.62, -0.88)])
    # kıvrımlar
    for p in ([P(0.10, -0.72), P(0.20, -0.80), P(0.24, -0.90)], [P(-0.62, -0.30), P(-0.56, -0.44)]):
        on.stroke(p, 0.011, K)
    # kuşak (siyah) + yan düğüm
    on.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.02), P(-0.80, -1.02)], BL)
    on.stroke([P(-0.80, -1.02), P(0.80, -1.02)], 0.008, K, taper=False)
    on.stroke([P(-0.80, -1.10), P(0.80, -1.10)], 0.005, T, taper=False)
    kn = [P(-0.34, -0.98), P(-0.22, -1.00), P(-0.20, -1.14), P(-0.32, -1.16)]
    on.poly(kn, BL); on.stroke(kn + [kn[0]], 0.007, K, taper=False)
    on.stroke([P(-0.30, -1.15), P(-0.40, -1.30)], 0.020, BL, taper=False); on.stroke([P(-0.24, -1.15), P(-0.18, -1.30)], 0.020, BL, taper=False)
    # --- ARKA: element sembolü (özgün: altıgen çip + üç düğüm)
    cx, cz, R = 0.0, -0.46, 0.27
    hexo = [P(cx + R * math.cos(math.radians(30 + 60 * i)), cz + R * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    ar.poly(hexo, BL); ar.stroke(hexo + [hexo[0]], 0.010, T, taper=False)
    r2 = 0.13
    hexi = [P(cx + r2 * math.cos(math.radians(30 + 60 * i)), cz + r2 * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    ar.poly(hexi, T); ar.stroke(hexi + [hexi[0]], 0.006, K, taper=False)
    ar.poly([P(cx - 0.05, cz + 0.05), P(cx + 0.05, cz + 0.05), P(cx + 0.05, cz - 0.05), P(cx - 0.05, cz - 0.05)], BL)
    for a in (90, 210, 330):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        _devre(ar, [P(cx + ca * R, cz + sa * R), P(cx + ca * (R + 0.10), cz + sa * (R + 0.10)), P(cx + ca * (R + 0.10) + (0.08 if ca >= 0 else -0.08), cz + sa * (R + 0.10))])
    # arkada yaka çizgisi ve beyaz biye omuz üstünden iner
    ar.poly([P(-0.42, 0.02), P(-0.30, 0.02), P(-0.30, -0.10), P(-0.42, -0.10)], W)
    ar.stroke([P(-0.42, -0.10), P(-0.30, -0.10)], 0.008, K, taper=False)
    ar.stroke([P(-0.30, 0.02), P(-0.30, -0.10)], 0.008, K, taper=False); ar.stroke([P(-0.42, 0.02), P(-0.42, -0.10)], 0.008, K, taper=False)
    ar.stroke([P(-0.20, -0.03), P(0, -0.05), P(0.20, -0.03)], 0.010, K)
    for p in ([P(0.60, -0.70), P(0.54, -0.86)], [P(-0.62, -0.66), P(-0.56, -0.84)]):
        ar.stroke(p, 0.011, K)
    ar.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.02), P(-0.80, -1.02)], BL)
    ar.stroke([P(-0.80, -1.02), P(0.80, -1.02)], 0.008, K, taper=False); ar.stroke([P(-0.80, -1.10), P(0.80, -1.10)], 0.005, T, taper=False)
    return govde_carpit(on, ar, SN_G)


def steve_ninja_kalca(W=1024, H=1024):
    G = C(*SN_G); K = C(*SN_K); T = C(*SN_T); BL = C(22, 24, 28); WH = C(*SN_W)
    t = Tuval(W, H, G, seed=93)
    b0, b1 = 0.56, 0.68
    t.poly([(-0.01, b0), (1.01, b0), (1.01, 1.01), (-0.01, 1.01)], BL)
    t.stroke([(0, b0), (1, b0)], 0.008, K, taper=False)
    t.stroke([(0, (b0 + b1) / 2), (1, (b0 + b1) / 2)], 0.005, T, taper=False)
    bx = [(0.44, b0 - 0.012), (0.56, b0 - 0.012), (0.56, b1 + 0.012), (0.44, b1 + 0.012)]          # çip tokası
    t.poly(bx, C(60, 64, 70)); t.stroke(bx + [bx[0]], 0.006, K, taper=False)
    t.poly([(0.47, b0 + 0.02), (0.53, b0 + 0.02), (0.53, b1 - 0.02), (0.47, b1 - 0.02)], T)
    for y in (b0 + 0.025, (b0 + b1) / 2, b1 - 0.025):
        for s in (-1, 1):
            t.stroke([(0.5 + s * 0.06, y), (0.5 + s * 0.085, y)], 0.006, C(170, 172, 178), taper=False)
    # önde iki uç sarkan beyaz kumaş paneli
    pn = [(0.40, b0), (0.60, b0), (0.58, 0.30), (0.50, 0.26), (0.42, 0.30)]
    t.poly(pn, C(*SN_GD)); t.stroke(pn + [pn[0]], 0.007, K, taper=False)
    t.stroke([(0.5, b0), (0.5, 0.28)], 0.005, K, taper=False)
    return t


def steve_ninja_bacak(W=512, H=1024, sag=True):
    G = C(*SN_G); GD = C(*SN_GD); K = C(*SN_K); BL = C(22, 24, 28); T = C(*SN_T)
    t = Tuval(W, H, G, seed=95 if sag else 96)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    # ninja botu + bilek sargısı
    t.poly([(-0.01, -0.01), (w + 0.01, -0.01), (w + 0.01, 0.30), (-0.01, 0.30)], BL)
    for y in (0.18, 0.23, 0.28):
        t.stroke([(m(0.0), y - 0.02), (m(0.5), y + 0.02)], 0.006, C(70, 74, 80), taper=False)
    t.stroke([(0, 0.30), (w, 0.30)], 0.008, K, taper=False)
    # diz koruması
    kp = [(m(0.10), 0.62), (m(0.40), 0.62), (m(0.42), 0.48), (m(0.25), 0.42), (m(0.08), 0.48)]
    t.poly(kp, GD); t.stroke(kp + [kp[0]], 0.008, K, taper=False)
    t.stroke([(m(0.16), 0.52), (m(0.34), 0.52)], 0.006, T, taper=False)
    # dış yanda devre izi
    _devre(t, [(m(0.46), 0.98), (m(0.46), 0.80), (m(0.40), 0.74), (m(0.40), 0.68)], w=0.008, dugum=0.016)
    t.stroke([(m(0.12), 0.80), (m(0.22), 0.76)], 0.010, K)
    return t


# ---------- Steve ninja v2: Legacy dili (düz yeşil + koyu sargı + tek renk büyük baskı)
SN2_P = (64, 200, 188)      # baskı rengi (turkuaz)


def tek_ejderha(t, ctrl, sc=1.0, spike_side=1, baski=SN2_P, neg=SN_G):
    """tek renk LEGO baskısı ejderha: dolgu baskı rengi, iç çizgiler zemin renginde (negatif boşluk). Gölge yok."""
    G = C(*baski); N = C(*neg)
    sp = np.array(Tuval.smooth(ctrl, 14), float)
    def wf(s):
        if s < 0.10: return sc * (0.040 + 0.020 * (s / 0.10))
        if s < 0.40: return sc * 0.060
        return sc * max(0.004, 0.060 * (1 - (s - 0.40) / 0.60) ** 1.1)
    A, Bv, nr, tg, s, w = _offset(sp, wf)
    side_pts = A if spike_side > 0 else Bv
    t.poly([tuple(p) for p in A] + [tuple(p) for p in Bv[::-1]], G)
    k = 0
    for i in range(4, len(sp) - 6, 8):
        if s[i] > 0.85: break
        h = sc * 0.040 * (1 - s[i] * 0.55) * (1.0 if k % 2 == 0 else 0.7); k += 1
        b0 = side_pts[i]; b1 = side_pts[min(i + 8, len(sp) - 1)]
        tip = side_pts[i] + nr[i] * spike_side * h + tg[i] * h * 1.1
        t.poly([tuple(b0), tuple(tip), tuple(b1)], G)
    for i in range(8, len(sp) - 6, 6):                     # pul yayları (negatif)
        if s[i] > 0.85: break
        c = sp[i]; a = c + nr[i] * w[i] * 0.7; b = c - nr[i] * w[i] * 0.7; m = c - tg[i] * w[i] * 0.5
        t.stroke([tuple(a), tuple(m), tuple(b)], 0.007 * sc, N)
    t.stroke([tuple(p) for p in (sp - nr * (w[:, None] * 0.5) * spike_side)[3:-8:3]], 0.006 * sc, N)
    h0 = sp[0]; f = h0 - sp[3]; f /= np.linalg.norm(f); n = np.array([-f[1], f[0]]) * spike_side
    hs = sc * 1.45
    def Q(a, b): return tuple(h0 + f * a * hs + n * b * hs)
    head = [Q(0.0, 0.034), Q(0.030, 0.042), Q(0.060, 0.032), Q(0.092, 0.016), Q(0.100, 0.002), Q(0.072, -0.002),
            Q(0.094, -0.018), Q(0.080, -0.028), Q(0.045, -0.024), Q(0.020, -0.036), Q(-0.010, -0.032)]
    horn = [Q(0.020, 0.038), Q(-0.050, 0.085), Q(-0.020, 0.040), Q(-0.055, 0.058), Q(-0.006, 0.026)]
    t.poly(horn, G); t.poly(head, G)
    t.stroke([Q(0.074, -0.002), Q(0.046, -0.008), Q(0.030, -0.012)], 0.007 * sc, N, taper=False)   # ağız
    t.poly([Q(0.030, 0.012), Q(0.046, 0.022), Q(0.042, 0.006)], N)                                 # göz
    for j in range(3):                                                                               # yele
        a0 = 0.004 - j * 0.022
        t.poly([Q(a0, -0.030), Q(a0 - 0.050, -0.060 - j * 0.01), Q(a0 - 0.018, -0.014)], G)
    # kuyruk ucu: devre düğümü (teknoloji imzası)
    e = sp[-1]; r = 0.022 * sc
    t.poly([(e[0] + r * math.cos(a), e[1] + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 20)], G)
    t.poly([(e[0] + r * 0.45 * math.cos(a), e[1] + r * 0.45 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 16)], N)


def steve_ninja2_govde():
    G = C(*SN_G); GD = C(*SN_GD); K = C(*SN_K); PR = C(*SN2_P); BL = C(22, 24, 28); SV = C(168, 172, 178)
    on = govde_tuvali(SN_G, seed=97); ar = govde_tuvali(SN_G, seed=98)
    # ön: yaka V (koyu), kuşak sargısı kameradan sağ omuzdan sol kalçaya
    on.poly([P(-0.22, 0.02), P(0.22, 0.02), P(0.0, -0.34)], BL)
    on.stroke([P(-0.22, 0.02), P(0.0, -0.34), P(0.22, 0.02)], 0.008, K, taper=False)
    sash = [P(0.30, 0.02), P(0.50, 0.02), P(-0.30, -1.16), P(-0.56, -1.16)]
    on.poly(sash, GD)
    on.stroke([P(0.30, 0.02), P(-0.56, -1.16)], 0.009, K, taper=False); on.stroke([P(0.50, 0.02), P(-0.30, -1.16)], 0.009, K, taper=False)
    on.stroke([P(0.40, 0.02), P(-0.43, -1.16)], 0.005, C(14, 40, 26), taper=False)
    for zc in (-0.22, -0.42):                                                                    # teknoloji tokaları
        xc = 0.40 + (zc - 0.02) * (0.86 / 1.18)
        bx = [P(xc - 0.09, zc + 0.035), P(xc + 0.09, zc + 0.035), P(xc + 0.09, zc - 0.035), P(xc - 0.09, zc - 0.035)]
        on.poly(bx, SV); on.stroke(bx + [bx[0]], 0.006, K, taper=False)
        on.poly([P(xc - 0.03, zc + 0.015), P(xc + 0.03, zc + 0.015), P(xc + 0.03, zc - 0.015), P(xc - 0.03, zc - 0.015)], PR)
    # büyük baskı: sol yanda yukarı tırmanan teknoloji ejderhası
    tek_ejderha(on, [P(0.36, -0.34), P(0.58, -0.48), P(0.62, -0.70), P(0.40, -0.84), P(0.28, -0.98), P(0.46, -1.12)], sc=1.7, spike_side=-1)
    for p in ([P(-0.62, -0.40), P(-0.54, -0.58)], [P(-0.66, -0.74), P(-0.60, -0.90)]):
        on.stroke(p, 0.011, K)
    # bel: sargının ucu
    on.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.17), P(-0.80, -1.17)], GD)
    on.stroke([P(-0.80, -1.17), P(0.80, -1.17)], 0.008, K, taper=False)
    # ARKA: yuvarlak element amblemi + ejderha kuyruğu
    cx, cz, R = 0.0, -0.40, 0.22
    circ = [P(cx + R * math.cos(a), cz + R * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]
    ar.poly(circ, GD); ar.stroke(circ + [circ[0]], 0.010, PR, taper=False)
    r2 = 0.11
    hexi = [P(cx + r2 * math.cos(math.radians(30 + 60 * i)), cz + r2 * math.sin(math.radians(30 + 60 * i))) for i in range(6)]
    ar.poly(hexi, PR)
    ar.poly([P(cx - 0.045, cz + 0.045), P(cx + 0.045, cz + 0.045), P(cx + 0.045, cz - 0.045), P(cx - 0.045, cz - 0.045)], GD)
    for a in (90, 210, 330):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ar.stroke([P(cx + ca * r2, cz + sa * r2), P(cx + ca * (R - 0.03), cz + sa * (R - 0.03))], 0.010, PR, taper=False)
    tek_ejderha(ar, [P(0.36, -0.30), P(0.56, -0.44), P(0.58, -0.66), P(0.40, -0.80), P(0.46, -0.98), P(0.64, -1.10)], sc=1.4, spike_side=-1)
    ar.stroke([P(-0.20, -0.03), P(0, -0.05), P(0.20, -0.03)], 0.010, K)
    ar.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.17), P(-0.80, -1.17)], GD)
    ar.stroke([P(-0.80, -1.17), P(0.80, -1.17)], 0.008, K, taper=False)
    return govde_carpit(on, ar, SN_G)


def steve_ninja2_kalca(W=1024, H=1024):
    G = C(*SN_G); GD = C(*SN_GD); K = C(*SN_K)
    t = Tuval(W, H, G, seed=99)
    b0, b1 = 0.56, 0.68
    t.poly([(-0.01, b0), (1.01, b0), (1.01, 1.01), (-0.01, 1.01)], GD)
    t.stroke([(0, b0), (1, b0)], 0.008, K, taper=False)
    # sargının sarkan iki ucu
    for x0 in (0.30, 0.62):
        pn = [(x0, b0 + 0.01), (x0 + 0.10, b0 + 0.01), (x0 + 0.08, 0.36), (x0 + 0.02, 0.33)]
        t.poly(pn, GD); t.stroke(pn + [pn[0]], 0.008, K, taper=False)
    return t


def steve_ninja2_bacak(W=512, H=1024, sag=True):
    G = C(*SN_G); GD = C(*SN_GD); K = C(*SN_K); PR = C(*SN2_P)
    t = Tuval(W, H, G, seed=101 if sag else 102)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    # çapraz sargı şeritleri
    for y0 in (0.70, 0.40):
        band = [(m(-0.01), y0), (m(0.51), y0 + 0.08), (m(0.51), y0 + 0.15), (m(-0.01), y0 + 0.07)]
        t.poly(band, GD); t.stroke([band[0], band[1]], 0.008, K, taper=False); t.stroke([band[2], band[3]], 0.008, K, taper=False)
    # ayak üstünde küçük baskı işareti
    t.stroke([(m(0.10), 0.12), (m(0.18), 0.16), (m(0.25), 0.12), (m(0.32), 0.16), (m(0.40), 0.12)], 0.012, PR, taper=False)
    t.stroke([(m(0.14), 0.88), (m(0.26), 0.84)], 0.010, K)
    return t


# ---------- Steve ninja v3: Kevin/Gwen ninja baskılarının yoğunluğunda, özgün "mekanik ejderha" baskısı
S3_G = (30, 84, 50); S3_GD = (18, 52, 32); S3_GL = (52, 118, 74); S3_S = (222, 226, 222); S3_O = (10, 30, 18); S3_T = (64, 214, 200)


def _mx(pts, x0, z0, s, yon=-1):
    return [P(x0 + yon * a * s, z0 + b * s) for a, b in pts]


def mekanik_kafa(t, x0, z0, s, yon=-1):
    """köşeli plakalardan mekanik ejderha kafası; (x0,z0) burun ucu, yon=-1 sola bakar"""
    S = C(*S3_S); O = C(*S3_O); T = C(*S3_T)
    ust = [(0, 0.02), (0.06, 0.10), (0.26, 0.15), (0.40, 0.24), (0.50, 0.30), (0.84, 0.48), (0.70, 0.24), (0.98, 0.22), (1.02, -0.02), (0.56, -0.02), (0.30, 0.02)]
    alt = [(0.06, -0.08), (0.30, -0.06), (0.56, -0.06), (1.02, -0.06), (0.98, -0.22), (0.58, -0.18), (0.32, -0.14), (0.08, -0.12)]
    t.poly(_mx(ust, x0, z0, s, yon), S); t.poly(_mx(alt, x0, z0, s, yon), S)
    t.stroke(_mx(ust + [ust[0]], x0, z0, s, yon), 0.008, O, taper=False)
    t.stroke(_mx(alt + [alt[0]], x0, z0, s, yon), 0.008, O, taper=False)
    for a in (0.10, 0.20, 0.38, 0.48):                                                        # dişler
        t.poly(_mx([(a, -0.02), (a + 0.05, -0.02), (a + 0.025, -0.07)], x0, z0, s, yon), S)
        t.stroke(_mx([(a, -0.02), (a + 0.025, -0.07), (a + 0.05, -0.02)], x0, z0, s, yon), 0.005, O, taper=False)
    for seg in ([(0.30, 0.02), (0.36, 0.16)], [(0.56, -0.02), (0.62, 0.20)], [(0.78, 0.0), (0.82, 0.22)],      # plaka çizgileri
                [(0.56, -0.06), (0.62, -0.17)], [(0.80, -0.06), (0.84, -0.20)], [(0.12, 0.09), (0.30, 0.10)]):
        t.stroke(_mx(seg, x0, z0, s, yon), 0.007, O, taper=False)
    goz = [(0.40, 0.14), (0.54, 0.20), (0.56, 0.14), (0.44, 0.10)]                             # parlayan göz
    t.poly(_mx(goz, x0, z0, s, yon), T); t.stroke(_mx(goz + [goz[0]], x0, z0, s, yon), 0.006, O, taper=False)
    t.poly(_mx([(0.16, 0.06), (0.22, 0.08), (0.21, 0.04)], x0, z0, s, yon), O)                # burun deliği


def mekanik_govde_seridi(t, pts, w=0.085, uc_incel=True):
    """plakalı mekanik ejderha gövdesi: kalın çizgi parçaları (hızlı), sırt dikenleri, plaka ekleri"""
    S = C(*S3_S); O = C(*S3_O)
    sp = np.array(Tuval.smooth(pts, 6), float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]); s = L / L[-1]
    wf = (lambda q: w * (1 - 0.8 * max(0, q - 0.55) / 0.45)) if uc_incel else (lambda q: w)
    tg = np.gradient(sp, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-12
    nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
    ww = np.array([wf(q) for q in s])
    W2 = 1.0 / GH                                              # dünya -> tuval birimi
    chunks = [(i, min(i + 4, len(sp) - 1)) for i in range(0, len(sp) - 1, 4)]
    for k_, (i, j) in enumerate(chunks):                       # sırt dikenleri (altta kalsın), seyrek
        if s[i] > 0.85 or k_ % 3: continue
        h = ww[i] * W2 * 1.2; base = sp[i] + nr[i] * ww[i] * W2 * 0.8
        tip = base + nr[i] * h + tg[i] * h * 0.7; b1 = sp[j] + nr[j] * ww[j] * W2 * 0.8
        t.poly([tuple(base), tuple(tip), tuple(b1)], S); t.stroke([tuple(base), tuple(tip), tuple(b1)], 0.006, O, taper=False)
    for i, j in chunks:
        t.stroke([tuple(p) for p in sp[i:j + 1]], ww[i] * W2 + 0.008, O, taper=False)
    for i, j in chunks:
        t.stroke([tuple(p) for p in sp[i:j + 1]], ww[i] * W2, S, taper=False)
    for i in range(3, len(sp) - 2, 7):                         # plaka ekleri
        a_ = sp[i] + nr[i] * ww[i] * W2 * 0.95; b_ = sp[i] - nr[i] * ww[i] * W2 * 0.95
        t.stroke([tuple(a_), tuple(b_)], 0.006, O, taper=False)
    t.stroke([tuple(p) for p in (sp - nr * ww[:, None] * W2 * 0.45)[1:-2]], 0.005, O, taper=False)
    return sp, nr, tg


def steve_ninja3_govde():
    G = C(*S3_G); GD = C(*S3_GD); GL = C(*S3_GL); S = C(*S3_S); O = C(*S3_O); T = C(*S3_T)
    on = govde_tuvali(S3_G, seed=111); ar = govde_tuvali(S3_G, seed=112)
    # --- ÖN: V içinde "teknoloji örgüsü" (petek), iki geniş yaka bandı çaprazlanır
    vpoly = [P(-0.30, 0.02), P(0.30, 0.02), P(0.05, -0.80), P(-0.05, -0.80)]
    on.poly(vpoly, GD)
    m = on.poly_mask(vpoly)
    # petek deseni numpy ile: dünya koordinatında altıgen ızgara
    wx = on.X * GH + GX0; wz = on.Y * GH + GZ0; R = 0.040
    hgt = R * 1.5; row = np.floor(-wz / hgt); off = np.where(row % 2 == 1, R * 0.875, 0.0)
    cxg = np.round((wx - off) / (R * 1.75)) * R * 1.75 + off; czg = -row * hgt - hgt / 2
    dx = np.abs(wx - cxg); dz = np.abs(wz - czg)
    inside = (dx < R * 0.70) & (dz < R * 0.60) & (dx * 0.5 + dz * 0.866 < R * 0.70)
    on.put((inside & (m > 0.5)).astype(np.float32), GL)
    # sağ yaka bandı (kameradan): sol üstten sağ alta değil, iki bant çapraz
    b1 = [P(-0.48, 0.02), P(-0.26, 0.02), P(0.40, -1.17), P(0.14, -1.17)]
    b2 = [P(0.26, 0.02), P(0.48, 0.02), P(-0.14, -1.17), P(-0.40, -1.17)]
    for b in (b2, b1):
        on.poly(b, GD); on.stroke(b + [b[0]], 0.009, O, taper=False)
        on.stroke([((b[0][0] + b[1][0]) / 2, b[0][1]), ((b[2][0] + b[3][0]) / 2, b[2][1])], 0.010, GL)   # kumaş kıvrımı
    # kıvrımlar: uzun açık yeşil sivri çizgiler (Kevin'deki gri kıvrımlar gibi)
    for p in ([P(-0.70, -0.20), P(-0.62, -0.45), P(-0.58, -0.70)], [P(0.70, -0.18), P(0.64, -0.40)], [P(-0.66, -0.80), P(-0.52, -1.02)],
              [P(0.20, -0.30), P(0.10, -0.50)], [P(-0.20, -0.28), P(-0.10, -0.46)]):
        on.stroke(p, 0.012, GL)
    # mekanik ejderha: sağ altta kafa, solda kuyruk ucu
    mekanik_govde_seridi(on, [P(0.62, -0.88), P(0.72, -1.02), P(0.80, -1.30)], w=0.10, uc_incel=False)
    mekanik_kafa(on, 0.06, -0.84, 0.58, yon=1)
    mekanik_govde_seridi(on, [P(-0.80, -0.96), P(-0.62, -1.02), P(-0.46, -1.12), P(-0.36, -1.30)], w=0.07)
    # --- ARKA: halka çizen mekanik ejderha + ortada element diski
    cx, cz, Rr = 0.0, -0.62, 0.30
    ring = [P(cx + Rr * math.cos(math.radians(a)), cz + Rr * math.sin(math.radians(a))) for a in range(150, -190, -30)]
    mekanik_govde_seridi(ar, ring + [P(0.44, -1.10), P(0.62, -1.22)], w=0.08)
    disk = [P(cx + 0.21 * math.cos(a), cz + 0.21 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]
    ar.poly(disk, O)
    d2 = [P(cx + 0.18 * math.cos(a), cz + 0.18 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]
    ar.poly(d2, GD)
    hx = [P(cx + 0.11 * math.cos(math.radians(30 + 60 * k)), cz + 0.11 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    ar.poly(hx, S); ar.stroke(hx + [hx[0]], 0.006, O, taper=False)
    ar.poly([P(cx - 0.045, cz + 0.045), P(cx + 0.045, cz + 0.045), P(cx + 0.045, cz - 0.045), P(cx - 0.045, cz - 0.045)], GD)
    ar.poly([P(cx - 0.02, cz + 0.02), P(cx + 0.02, cz + 0.02), P(cx + 0.02, cz - 0.02), P(cx - 0.02, cz - 0.02)], T)
    mekanik_kafa(ar, -0.64, -0.46, 0.38, yon=1)
    ar.stroke([P(-0.24, -0.03), P(0, -0.055), P(0.24, -0.03)], 0.016, GL)
    for p in ([P(0.68, -0.30), P(0.62, -0.50)], [P(-0.70, -0.70), P(-0.62, -0.92)], [P(-0.40, -1.10), P(-0.22, -1.20)]):
        ar.stroke(p, 0.012, GL)
    return govde_carpit(on, ar, S3_G)


def steve_ninja3_kalca(W=1024, H=1024):
    G = C(*S3_G); GD = C(*S3_GD); GL = C(*S3_GL); O = C(*S3_O)
    t = Tuval(W, H, G, seed=113)
    b0, b1 = 0.54, 0.86
    t.poly([(-0.01, b0), (0.68, b0), (0.68, b1), (-0.01, b1)], GD)                           # Kevin'deki gibi kuşak bandı
    t.stroke([(0, b0), (0.68, b0)], 0.008, O, taper=False); t.stroke([(0, b1), (0.68, b1)], 0.008, O, taper=False)
    t.stroke([(0.04, 0.62), (0.30, 0.64)], 0.008, GL); t.stroke([(0.36, 0.60), (0.64, 0.68)], 0.008, GL)
    t.stroke([(0.34, b0), (0.34, 0.30)], 0.007, O, taper=False)
    t.poly([(0.68, 0.60), (1.01, 0.60), (1.01, 0.86), (0.68, 0.86)], GD)
    for y in (0.66, 0.72, 0.78): t.stroke([(0.69, y), (1.0, y + 0.02)], 0.006, O, taper=False)
    return t


def steve_ninja3_bacak(W=512, H=1024, sag=True):
    G = C(*S3_G); GD = C(*S3_GD); GL = C(*S3_GL); O = C(*S3_O); S = C(*S3_S)
    t = Tuval(W, H, G, seed=115 if sag else 116)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    # üstte kuşağın sarkan ucu + çapraz sargı
    sh = [(m(0.05), 1.01), (m(0.30), 1.01), (m(0.26), 0.70), (m(0.14), 0.64), (m(0.06), 0.72)]
    t.poly(sh, GD); t.stroke(sh + [sh[0]], 0.008, O, taper=False); t.stroke([(m(0.17), 0.98), (m(0.16), 0.72)], 0.007, GL)
    band = [(m(-0.01), 0.40), (m(0.51), 0.48), (m(0.51), 0.56), (m(-0.01), 0.48)]
    t.poly(band, GD); t.stroke([band[0], band[1]], 0.008, O, taper=False); t.stroke([band[2], band[3]], 0.008, O, taper=False)
    # ayak üstünde mekanik pençe işareti
    t.stroke([(m(0.10), 0.10), (m(0.17), 0.15), (m(0.25), 0.11), (m(0.33), 0.15), (m(0.40), 0.10)], 0.014, S, taper=False)
    t.stroke([(m(0.32), 0.86), (m(0.40), 0.80)], 0.010, GL)
    return t


# ---------- Steve ninja v4: fırça hissiyle organik ejderha (tek renk gümüş baskı, negatif boşluk detay)
def _yol(pts, n=8):
    sp = np.array(Tuval.smooth(pts, n), float)
    tg = np.gradient(sp, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None] + 1e-12
    return sp, tg, np.stack([-tg[:, 1], tg[:, 0]], 1)


def firca_ejderha(t, govde, kafa_yon_isareti=1, w0=0.075, renk=S3_S, zemin=S3_G, s=1.0):
    """govde: kuyruktan kafaya dünya noktaları. Tek renk, iç detaylar zemin rengiyle oyulur."""
    PR = C(*renk); N = C(*zemin); W2 = 1.0 / GH
    sp, tg, nr = _yol([P(x, z) for x, z in govde])
    n = len(sp); q = np.linspace(0, 1, n)
    ww = (0.15 + 0.85 * np.clip(q / 0.75, 0, 1) ** 0.8) * w0 * W2 * s       # kuyrukta ince, kafaya doğru kalın
    sg = kafa_yon_isareti
    # sırt yelesi: geriye yatık sivri fırça darbeleri
    for i in range(int(n * 0.25), n - 3, 6):
        b = sp[i] + nr[i] * ww[i] * sg * 0.7
        tip = b + nr[i] * ww[i] * sg * 1.1 - tg[i] * ww[i] * 1.4
        t.stroke([tuple(b), tuple((b + tip) / 2 + nr[i] * sg * ww[i] * 0.2), tuple(tip)], ww[i] * 0.45, PR)
    # gövde: üst üste binen parçalar
    for i in range(0, n - 1, 2):
        j = min(i + 3, n - 1)
        t.stroke([tuple(p) for p in sp[i:j + 1]], float(ww[i:j + 1].mean()), PR, taper=False)
    # pençeler (iki bacak)
    for f, yon in ((0.45, -1), (0.72, -1)):
        i = int(n * f); b = sp[i] - nr[i] * ww[i] * sg * 0.6
        knee = b - nr[i] * sg * ww[i] * 1.6 + tg[i] * ww[i] * 0.6
        foot = knee - tg[i] * ww[i] * 0.4 - nr[i] * sg * ww[i] * 0.6
        t.stroke([tuple(b), tuple(knee), tuple(foot)], ww[i] * 0.42, PR)
        for k in (-1, 0, 1):
            toe = foot + (-nr[i] * sg * 0.9 + tg[i] * k * 0.7) * ww[i] * 0.9
            t.stroke([tuple(foot), tuple(toe)], ww[i] * 0.18, PR)
    # negatif boşluk: karın çizgisi + pul yayları
    t.stroke([tuple(p) for p in (sp - nr * sg * ww[:, None] * 0.35)[int(n * 0.15):n - 4]], 0.0045 * s, N, taper=True)
    for i in range(int(n * 0.12), n - 5, 3):
        c = sp[i] + nr[i] * sg * ww[i] * 0.15
        a = c + nr[i] * ww[i] * 0.55 - tg[i] * ww[i] * 0.35; bb = c - nr[i] * ww[i] * 0.10 - tg[i] * ww[i] * 0.35
        t.stroke([tuple(a), tuple(c), tuple(bb)], 0.0035 * s, N)
    # kafa
    h0 = sp[-1]; d = tg[-1]; nn = nr[-1] * sg; hs = ww[-1] * 3.2
    def Q(a, b): return tuple(h0 + d * a * hs + nn * b * hs)
    head = [Q(-0.20, 0.32), Q(0.10, 0.40), Q(0.45, 0.34), Q(0.85, 0.22), Q(1.05, 0.14), Q(0.80, 0.06),
            Q(0.98, -0.12), Q(0.70, -0.16), Q(0.35, -0.26), Q(0.00, -0.32), Q(-0.25, -0.20)]
    t.poly(head, PR, smooth=True)
    t.stroke([Q(0.86, 0.10), Q(0.55, 0.02), Q(0.30, -0.02)], ww[-1] * 0.16, N)                       # ağız
    t.poly([Q(0.36, 0.16), Q(0.54, 0.22), Q(0.48, 0.10)], N)                                          # göz
    t.stroke([Q(0.70, 0.27), Q(0.88, 0.20)], ww[-1] * 0.10, N)                                        # burun çizgisi
    for hb, ht in (((0.05, 0.36), (-0.80, 0.95)), ((-0.10, 0.28), (-0.95, 0.60))):                    # boynuzlar
        t.stroke([Q(*hb), Q((hb[0] + ht[0]) / 2, (hb[1] + ht[1]) / 2 + 0.12), Q(*ht)], ww[-1] * 0.30, PR)
    for k in range(3):                                                                                # bıyık/yele
        t.stroke([Q(0.10 - k * 0.18, -0.24), Q(-0.30 - k * 0.20, -0.55 - k * 0.08), Q(-0.70 - k * 0.15, -0.60 - k * 0.1)], ww[-1] * 0.22, PR)
    t.stroke([Q(0.90, -0.10), Q(1.25, -0.30), Q(1.40, -0.62)], ww[-1] * 0.14, PR)                     # sakal teli


def steve_ninja4_govde():
    G = C(*S3_G); GD = C(*S3_GD); GL = C(*S3_GL); S = C(*S3_S); O = C(*S3_O); T = C(*S3_T)
    on = govde_tuvali(S3_G, seed=121); ar = govde_tuvali(S3_G, seed=122)
    # ÖN: koyu alt giysi V
    on.poly([P(-0.28, 0.02), P(0.28, 0.02), P(0.0, -0.62)], GD)
    on.stroke([P(-0.28, 0.02), P(0.0, -0.62), P(0.28, 0.02)], 0.008, O, taper=False)
    # iki çapraz yaka bandı (yapı aynı)
    b1 = [P(-0.48, 0.02), P(-0.26, 0.02), P(0.40, -1.17), P(0.14, -1.17)]
    b2 = [P(0.26, 0.02), P(0.48, 0.02), P(-0.14, -1.17), P(-0.40, -1.17)]
    for b in (b2, b1):
        on.poly(b, GD); on.stroke(b + [b[0]], 0.009, O, taper=False)
    # gümüş tokalar (bant üstünde)
    for zc in (-0.30, -0.52):
        xc = -0.37 + (0.02 - zc) * (0.64 / 1.19)
        bx = [P(xc - 0.07, zc + 0.04), P(xc + 0.07, zc + 0.04), P(xc + 0.07, zc - 0.04), P(xc - 0.07, zc - 0.04)]
        on.poly(bx, S); on.stroke(bx + [bx[0]], 0.006, O, taper=False)
        on.stroke([P(xc - 0.03, zc), P(xc + 0.03, zc)], 0.005, O, taper=False)
    # fırça kıvrımları (koyu)
    for p in ([P(-0.68, -0.22), P(-0.62, -0.42), P(-0.60, -0.62)], [P(-0.66, -0.80), P(-0.54, -1.00)], [P(0.10, -0.86), P(0.04, -1.02)]):
        on.stroke(p, 0.010, GD)
    # büyük ejderha: sağ yanda kuyruk alttan, kafa omuza doğru (sola bakar)
    firca_ejderha(on, [(-0.10, -1.12), (0.20, -1.08), (0.48, -0.98), (0.54, -0.80), (0.40, -0.66), (0.40, -0.48), (0.30, -0.36)], kafa_yon_isareti=1, w0=0.08)
    # bel bandı
    on.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.17), P(-0.80, -1.17)], GD)
    on.stroke([P(-0.80, -1.17), P(0.80, -1.17)], 0.008, O, taper=False)
    # ARKA: element diski + etrafında kıvrılan ejderha
    cx, cz = 0.0, -0.60
    disk = [P(cx + 0.22 * math.cos(a), cz + 0.22 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]
    ar.poly(disk, GD); ar.stroke(disk + [disk[0]], 0.010, S, taper=False)
    hx = [P(cx + 0.12 * math.cos(math.radians(30 + 60 * k)), cz + 0.12 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
    ar.poly(hx, S)
    ar.poly([P(cx - 0.05, cz + 0.05), P(cx + 0.05, cz + 0.05), P(cx + 0.05, cz - 0.05), P(cx - 0.05, cz - 0.05)], GD)
    for a in (90, 210, 330):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ar.stroke([P(cx + ca * 0.12, cz + sa * 0.12), P(cx + ca * 0.19, cz + sa * 0.19)], 0.008, S, taper=False)
    ring = [(cx + 0.33 * math.cos(math.radians(a)), cz + 0.33 * math.sin(math.radians(a))) for a in range(-150, 150, 30)]
    firca_ejderha(ar, ring + [(-0.36, -0.36)], kafa_yon_isareti=-1, w0=0.062)
    ar.stroke([P(-0.22, -0.03), P(0, -0.05), P(0.22, -0.03)], 0.012, GD)
    ar.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.17), P(-0.80, -1.17)], GD)
    ar.stroke([P(-0.80, -1.17), P(0.80, -1.17)], 0.008, O, taper=False)
    return govde_carpit(on, ar, S3_G)


# ---------- Steve ninja v5: onaylı LEGO baskı kuralları — her baskı şeklinin kalın siyah konturu, kıvrımlar siyah
def konturlu(t, ciz, renk, kalin_px=10):
    """ciz(tv, beyaz, siyah): geçici tuvale beyaz çizer; sonucu t'ye siyah konturla + renkle basar. İç oyuklar siyah kalır."""
    from scipy import ndimage
    tv = Tuval(t.W, t.H, C(0, 0, 0)); ciz(tv)
    M = tv.img[..., 0]
    D = ndimage.grey_dilation(M, size=(2 * kalin_px + 1, 2 * kalin_px + 1))
    t.put(D, C(*S3_O)); t.put(M, C(*renk))


def steve_ninja5_govde():
    G = C(*S3_G); GD = C(*S3_GD); S = C(*S3_S); O = C(*S3_O); K = C(*SN_K)
    on = govde_tuvali(S3_G, seed=131); ar = govde_tuvali(S3_G, seed=132)
    on.poly([P(-0.28, 0.02), P(0.28, 0.02), P(0.0, -0.62)], GD)
    on.stroke([P(-0.28, 0.02), P(0.0, -0.62), P(0.28, 0.02)], 0.010, K, taper=False)
    b1 = [P(-0.48, 0.02), P(-0.26, 0.02), P(0.40, -1.17), P(0.14, -1.17)]
    b2 = [P(0.26, 0.02), P(0.48, 0.02), P(-0.14, -1.17), P(-0.40, -1.17)]
    for b in (b2, b1):
        on.poly(b, GD); on.stroke(b + [b[0]], 0.010, K, taper=False)
    for zc in (-0.30, -0.52):
        xc = -0.37 + (0.02 - zc) * (0.64 / 1.19)
        bx = [P(xc - 0.07, zc + 0.04), P(xc + 0.07, zc + 0.04), P(xc + 0.07, zc - 0.04), P(xc - 0.07, zc - 0.04)]
        on.poly(bx, S); on.stroke(bx + [bx[0]], 0.008, K, taper=False)
        on.stroke([P(xc - 0.03, zc), P(xc + 0.03, zc)], 0.006, K, taper=False)
    for p in ([P(-0.68, -0.22), P(-0.62, -0.42), P(-0.60, -0.62)], [P(-0.66, -0.80), P(-0.54, -1.00)], [P(0.10, -0.86), P(0.04, -1.02)]):
        on.stroke(p, 0.011, K)
    konturlu(on, lambda tv: firca_ejderha(tv, [(-0.10, -1.12), (0.20, -1.08), (0.48, -0.98), (0.54, -0.80), (0.40, -0.66), (0.40, -0.48), (0.30, -0.36)],
                                          kafa_yon_isareti=1, w0=0.085, renk=(255, 255, 255), zemin=(0, 0, 0), s=1.15), S3_S)
    on.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.17), P(-0.80, -1.17)], GD)
    on.stroke([P(-0.80, -1.17), P(0.80, -1.17)], 0.010, K, taper=False)
    # ARKA
    cx, cz = 0.0, -0.60
    def amblem(tv):
        W_ = C(255, 255, 255); Z = C(0, 0, 0)
        ring = [P(cx + 0.22 * math.cos(a), cz + 0.22 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]
        tv.stroke(ring + [ring[0]], 0.012, W_, taper=False)
        hx = [P(cx + 0.12 * math.cos(math.radians(30 + 60 * k)), cz + 0.12 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
        tv.poly(hx, W_)
        tv.poly([P(cx - 0.05, cz + 0.05), P(cx + 0.05, cz + 0.05), P(cx + 0.05, cz - 0.05), P(cx - 0.05, cz - 0.05)], Z)
        for a in (90, 210, 330):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            tv.stroke([P(cx + ca * 0.12, cz + sa * 0.12), P(cx + ca * 0.20, cz + sa * 0.20)], 0.010, W_, taper=False)
        rg = [(cx + 0.34 * math.cos(math.radians(a)), cz + 0.34 * math.sin(math.radians(a))) for a in range(-150, 150, 30)]
        firca_ejderha(tv, rg + [(-0.36, -0.36)], kafa_yon_isareti=-1, w0=0.07, renk=(255, 255, 255), zemin=(0, 0, 0), s=1.0)
    disk = [P(cx + 0.22 * math.cos(a), cz + 0.22 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]
    ar.poly(disk, GD)
    konturlu(ar, amblem, S3_S)
    ar.stroke([P(-0.22, -0.03), P(0, -0.05), P(0.22, -0.03)], 0.012, K)
    for p in ([P(0.66, -0.30), P(0.60, -0.50)], [P(-0.68, -0.86), P(-0.60, -1.04)]):
        ar.stroke(p, 0.011, K)
    ar.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.17), P(-0.80, -1.17)], GD)
    ar.stroke([P(-0.80, -1.17), P(0.80, -1.17)], 0.010, K, taper=False)
    return govde_carpit(on, ar, S3_G)


def steve_ninja5_kalca(W=1024, H=1024):
    G = C(*S3_G); GD = C(*S3_GD); K = C(*SN_K)
    t = Tuval(W, H, G, seed=133)
    b0, b1 = 0.54, 0.86
    t.poly([(-0.01, b0), (0.68, b0), (0.68, b1), (-0.01, b1)], GD)
    t.stroke([(0, b0), (0.68, b0)], 0.010, K, taper=False); t.stroke([(0, b1), (0.68, b1)], 0.010, K, taper=False)
    t.stroke([(0.04, 0.62), (0.30, 0.65)], 0.010, K); t.stroke([(0.38, 0.60), (0.64, 0.68)], 0.010, K)
    t.stroke([(0.34, b0), (0.34, 0.30)], 0.009, K, taper=False)
    t.poly([(0.68, 0.60), (1.01, 0.60), (1.01, 0.86), (0.68, 0.86)], GD)
    for y in (0.66, 0.73, 0.80): t.stroke([(0.69, y), (1.0, y + 0.02)], 0.008, K, taper=False)
    return t


def steve_ninja5_bacak(W=512, H=1024, sag=True):
    G = C(*S3_G); GD = C(*S3_GD); K = C(*SN_K); S = C(*S3_S)
    t = Tuval(W, H, G, seed=135 if sag else 136)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    sh = [(m(0.05), 1.01), (m(0.30), 1.01), (m(0.26), 0.70), (m(0.14), 0.64), (m(0.06), 0.72)]
    t.poly(sh, GD); t.stroke(sh + [sh[0]], 0.010, K, taper=False)
    band = [(m(-0.01), 0.40), (m(0.51), 0.48), (m(0.51), 0.56), (m(-0.01), 0.48)]
    t.poly(band, GD); t.stroke([band[0], band[1]], 0.010, K, taper=False); t.stroke([band[2], band[3]], 0.010, K, taper=False)
    zz = [(m(0.10), 0.10), (m(0.17), 0.15), (m(0.25), 0.11), (m(0.33), 0.15), (m(0.40), 0.10)]
    t.stroke(zz, 0.020, K, taper=False); t.stroke(zz, 0.012, S, taper=False)
    t.stroke([(m(0.32), 0.86), (m(0.40), 0.80)], 0.011, K)
    return t


# ---------- Steve ninja v6: Legacy ailesine uygun — parlak yeşil, koyu yeşil vurgu, altın ejderha, beyaz kuşak, kalın fırça siyah
S6_G = (36, 128, 64); S6_GD = (16, 64, 34); S6_AU = (204, 164, 84); S6_W = (238, 238, 234); S6_K = (14, 16, 20)


def firca(t, pts, w, c=S6_K):
    """kalın, iki ucu sivri fırça darbesi"""
    t.stroke(pts, w, C(*c))


def steve_ninja6_govde():
    G = C(*S6_G); GD = C(*S6_GD); K = C(*S6_K); W = C(*S6_W)
    on = govde_tuvali(S6_G, seed=141); ar = govde_tuvali(S6_G, seed=142)
    # --- ÖN: koyu iç giysi V
    on.poly([P(-0.26, 0.02), P(0.26, 0.02), P(0.02, -0.56)], GD)
    # cüppe kenarı: sağ omuzdan (kameradan sol) sol bele inen kalın koyu yeşil biye + siyah kenarlar
    rob = [P(0.26, 0.02), P(0.40, 0.02), P(-0.46, -1.06), P(-0.62, -1.06)]
    on.poly(rob, GD)
    on.stroke([P(0.26, 0.02), P(-0.62, -1.06)], 0.014, K, taper=False)
    on.stroke([P(0.40, 0.02), P(-0.46, -1.06)], 0.010, K, taper=False)
    on.stroke([P(-0.26, 0.02), P(0.02, -0.56)], 0.012, K, taper=False)
    # fırça kıvrımları (kalın siyah)
    for p, w in (([P(-0.70, -0.10), P(-0.60, -0.30), P(-0.56, -0.52)], 0.016), ([P(-0.66, -0.66), P(-0.50, -0.86)], 0.014),
                 ([P(0.70, -0.92), P(0.62, -1.02)], 0.012), ([P(-0.20, -0.70), P(-0.04, -0.80)], 0.012), ([P(0.12, -0.08), P(0.22, -0.18)], 0.010)):
        firca(on, p, w)
    # büyük altın ejderha (göğsün sağ yarısı)
    konturlu(on, lambda tv: firca_ejderha(tv, [(-0.12, -1.00), (0.22, -0.96), (0.50, -0.84), (0.52, -0.64), (0.34, -0.54), (0.36, -0.38), (0.24, -0.28)],
                                          kafa_yon_isareti=1, w0=0.11, renk=(255, 255, 255), zemin=(0, 0, 0), s=1.0), S6_AU, kalin_px=9)
    # beyaz kuşak + sol yanda düğüm
    on.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.06), P(-0.80, -1.06)], W)
    on.stroke([P(-0.80, -1.06), P(0.80, -1.06)], 0.012, K, taper=False)
    for p in ([P(-0.70, -1.14), P(-0.40, -1.12)], [P(0.10, -1.16), P(0.50, -1.13)]):
        firca(on, p, 0.008)
    kn = [P(-0.40, -1.00), P(-0.24, -1.02), P(-0.22, -1.20), P(-0.40, -1.22)]
    on.poly(kn, W); on.stroke(kn + [kn[0]], 0.010, K, taper=False)
    firca(on, [P(-0.36, -1.08), P(-0.28, -1.14)], 0.008)
    # --- ARKA: altın element diski + etrafında ejderha
    cx, cz = 0.0, -0.56
    disk = [P(cx + 0.21 * math.cos(a), cz + 0.21 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]
    ar.poly(disk, GD)
    def amblem(tv):
        W_ = C(255, 255, 255); Z = C(0, 0, 0)
        ring = [P(cx + 0.21 * math.cos(a), cz + 0.21 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48)]
        tv.stroke(ring + [ring[0]], 0.012, W_, taper=False)
        hx = [P(cx + 0.11 * math.cos(math.radians(30 + 60 * k)), cz + 0.11 * math.sin(math.radians(30 + 60 * k))) for k in range(6)]
        tv.poly(hx, W_)
        tv.poly([P(cx - 0.045, cz + 0.045), P(cx + 0.045, cz + 0.045), P(cx + 0.045, cz - 0.045), P(cx - 0.045, cz - 0.045)], Z)
        for a in (90, 210, 330):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            tv.stroke([P(cx + ca * 0.11, cz + sa * 0.11), P(cx + ca * 0.19, cz + sa * 0.19)], 0.010, W_, taper=False)
        rg = [(cx + 0.34 * math.cos(math.radians(a)), cz + 0.34 * math.sin(math.radians(a))) for a in range(-150, 150, 30)]
        firca_ejderha(tv, rg + [(-0.30, -0.36)], kafa_yon_isareti=-1, w0=0.08, renk=(255, 255, 255), zemin=(0, 0, 0), s=1.0)
    konturlu(ar, amblem, S6_AU, kalin_px=9)
    firca(ar, [P(-0.22, -0.03), P(0, -0.06), P(0.22, -0.03)], 0.014)
    for p in ([P(0.68, -0.22), P(0.60, -0.46)], [P(-0.70, -0.80), P(-0.60, -1.00)]):
        firca(ar, p, 0.014)
    ar.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.06), P(-0.80, -1.06)], W)
    ar.stroke([P(-0.80, -1.06), P(0.80, -1.06)], 0.012, K, taper=False)
    return govde_carpit(on, ar, S6_G)


def steve_ninja6_kalca(W=1024, H=1024):
    G = C(*S6_G); GD = C(*S6_GD); K = C(*S6_K); Wh = C(*S6_W)
    t = Tuval(W, H, G, seed=143)
    b0, b1 = 0.54, 0.86
    t.poly([(-0.01, b0), (1.01, b0), (1.01, b1), (-0.01, b1)], Wh)                         # beyaz kuşak
    t.stroke([(0, b0), (1, b0)], 0.012, K, taper=False); t.stroke([(0, b1), (1, b1)], 0.012, K, taper=False)
    t.stroke([(0.06, 0.66), (0.30, 0.68)], 0.008, K); t.stroke([(0.70, 0.74), (0.96, 0.72)], 0.008, K)
    for x0, x1 in ((0.20, 0.30), (0.30, 0.42)):                                               # sarkan uçlar
        e = [(x0, b0 + 0.01), (x0 + 0.10, b0 + 0.01), (x1 + 0.06, 0.26), (x1 - 0.02, 0.24)]
        t.poly(e, Wh); t.stroke(e + [e[0]], 0.010, K, taper=False)
    firca(t, [(0.60, 0.50), (0.74, 0.36)], 0.014); firca(t, [(0.08, 0.44), (0.16, 0.30)], 0.012)
    return t


def steve_ninja6_bacak(W=512, H=1024, sag=True):
    G = C(*S6_G); GD = C(*S6_GD); K = C(*S6_K)
    t = Tuval(W, H, G, seed=145 if sag else 146)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    # fırça sargı şeritleri (koyu yeşil, siyah kenarlı)
    for y0, h in ((0.74, 0.07), (0.62, 0.06), (0.34, 0.07), (0.24, 0.05)):
        band = [(m(-0.01), y0), (m(0.51), y0 + 0.03), (m(0.51), y0 + 0.03 + h), (m(-0.01), y0 + h)]
        t.poly(band, GD)
        firca(t, [band[0], band[1]], 0.010); firca(t, [band[3], band[2]], 0.008)
    firca(t, [(m(0.06), 0.52), (m(0.30), 0.50)], 0.012)
    # ayak ucu kuş işareti
    t.stroke([(m(0.08), 0.06), (m(0.18), 0.11), (m(0.25), 0.07), (m(0.32), 0.11), (m(0.42), 0.06)], 0.014, K)
    return t


# ---------- Steve ninja v7: Legacy formülü + CC0 ejderha baskıları (baski_kaynak/)
S7_G = (35, 120, 60); S7_GD = (16, 62, 32); S7_AU = (206, 166, 86); S7_W = (240, 240, 236); S7_SV = (172, 176, 182); S7_K = (14, 16, 20)
_KAYNAK = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)) if "__file__" in globals() else ".", "baski_kaynak")


def resim_bas(t, dosya, x0, z0, x1, z1, renk, kontur_px=6, ayna=False, sade=0, ic_cizgi=True):
    """CC0 siluet PNG'yi dünya dikdörtgenine tek renk baskı olarak koyar: dış kontur siyah, iç boşluklar zemin rengi."""
    from PIL import Image as _I
    from scipy import ndimage
    im = _I.open(_os.path.join(_KAYNAK, dosya)).convert("RGBA")
    if ayna: im = im.transpose(_I.FLIP_LEFT_RIGHT)
    (X0, Y0), (X1, Y1) = P(x0, z0), P(x1, z1)
    c0, c1 = int(min(X0, X1) * t.H), int(max(X0, X1) * t.H); r0, r1 = int(min(Y0, Y1) * t.H), int(max(Y0, Y1) * t.H)
    a = np.asarray(im.resize((c1 - c0, r1 - r0), _I.LANCZOS))[..., 3].astype(np.float32)[::-1] / 255.0   # satır 0 = alt
    M = np.zeros((t.H, t.W), np.float32)
    rr0, rr1 = max(0, r0), min(t.H, r1); cc0, cc1 = max(0, c0), min(t.W, c1)
    M[rr0:rr1, cc0:cc1] = a[rr0 - r0:rr1 - r0, cc0 - c0:cc1 - c0]
    if sade:                                   # LEGO baskısı sadeliği: küçük delikleri doldur, ince uçları yumuşat
        B = M > 0.5
        hol = ndimage.binary_fill_holes(B) & ~B
        lab, n = ndimage.label(hol)
        if n:
            area = ndimage.sum(hol, lab, range(1, n + 1))
            small = np.isin(lab, np.nonzero(area < sade)[0] + 1)
            B = B | small
        B = ndimage.binary_closing(B, structure=np.ones((5, 5)), iterations=2)
        B = ndimage.gaussian_filter(B.astype(np.float32), 2.5) > 0.5
        if sade >= 10**8: B = ndimage.binary_fill_holes(B)
        # iç detay: gövdeyi takip eden tek ince negatif çizgi (LEGO baskısındaki iç kontur gibi)
        E = ndimage.binary_erosion(B, iterations=9)
        ic = E & ~ndimage.binary_erosion(E, iterations=3)
        lab, n = ndimage.label(ic)
        if n:
            area = ndimage.sum(ic, lab, range(1, n + 1))
            ic = np.isin(lab, np.nonzero(area > 400)[0] + 1)
        B2 = B & ~ic if ic_cizgi else B
        M = ndimage.gaussian_filter(B2.astype(np.float32), 0.8)
    dolu = ndimage.binary_fill_holes(M > 0.5).astype(np.float32)
    D = ndimage.grey_dilation(dolu, size=(2 * kontur_px + 1, 2 * kontur_px + 1))
    D = ndimage.gaussian_filter(D, 0.8)
    t.put(D * (1 - dolu) + dolu * (1 - M), C(*S3_G) if False else None) if False else None
    t.put(D, C(*S7_K))                       # dış kontur + (geçici) iç
    t.put(dolu * (1 - M), C(*S7_G))          # iç boşluklar zemin rengi
    t.put(M, C(*renk))


def steve_ninja7_govde():
    G = C(*S7_G); GD = C(*S7_GD); K = C(*S7_K); W = C(*S7_W); SV = C(*S7_SV)
    on = govde_tuvali(S7_G, res=1800, seed=151); ar = govde_tuvali(S7_G, res=1800, seed=152)
    # ÖN: beyaz iç giysi V
    on.poly([P(-0.24, 0.02), P(0.24, 0.02), P(0.0, -0.50)], W)
    # altın ejderha: sağ panel (önce, cüppe kenarı üstüne binsin diye)
    resim_bas(on, "ejderha_tribal_cc0.png", -0.10, -1.08, 0.76, -0.24, S7_AU, kontur_px=6, sade=10**9)
    # cüppe: üst kat kenarı sağ omuzdan sol bele; siyah biye
    on.stroke([P(0.24, 0.02), P(-0.54, -1.08)], 0.030, K, taper=False)
    on.stroke([P(-0.24, 0.02), P(0.0, -0.50)], 0.020, K, taper=False)
    # gümüş tokalar cüppe kenarında
    for zc in (-0.26, -0.50):
        xc = 0.24 + (zc - 0.02) * (0.78 / 1.10)
        bx = [P(xc - 0.07, zc + 0.035), P(xc + 0.07, zc + 0.035), P(xc + 0.07, zc - 0.035), P(xc - 0.07, zc - 0.035)]
        on.poly(bx, SV); on.stroke(bx + [bx[0]], 0.008, K, taper=False)
        on.stroke([P(xc - 0.035, zc), P(xc + 0.035, zc)], 0.006, K, taper=False)
    # fırça kıvrımları
    for p, w in (([P(-0.70, -0.14), P(-0.60, -0.34), P(-0.56, -0.56)], 0.015), ([P(-0.64, -0.72), P(-0.48, -0.92)], 0.013),
                 ([P(-0.30, -0.36), P(-0.16, -0.50)], 0.010), ([P(0.66, -1.00), P(0.58, -1.08)], 0.010)):
        firca(on, p, w)
    # kuşak (koyu yeşil, siyah çizgili)
    on.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.07), P(-0.80, -1.07)], GD)
    on.stroke([P(-0.80, -1.07), P(0.80, -1.07)], 0.010, K, taper=False)
    firca(on, [P(-0.60, -1.16), P(-0.20, -1.13)], 0.008); firca(on, [P(0.10, -1.18), P(0.56, -1.14)], 0.008)
    # ARKA: hilal içinde ejderha kafası amblemi
    resim_bas(ar, "ejderha_kafa_cc0.png", -0.36, -0.94, 0.36, -0.22, S7_AU, kontur_px=6, sade=300, ic_cizgi=False)
    firca(ar, [P(-0.22, -0.03), P(0, -0.06), P(0.22, -0.03)], 0.014)
    for p in ([P(0.66, -0.22), P(0.58, -0.44)], [P(-0.68, -0.80), P(-0.58, -1.00)]):
        firca(ar, p, 0.013)
    ar.poly([P(-0.80, -1.30), P(0.80, -1.30), P(0.80, -1.07), P(-0.80, -1.07)], GD)
    ar.stroke([P(-0.80, -1.07), P(0.80, -1.07)], 0.010, K, taper=False)
    return govde_carpit(on, ar, S7_G)


def steve_ninja7_kalca(W=1024, H=1024):
    G = C(*S7_G); GD = C(*S7_GD); K = C(*S7_K)
    t = Tuval(W, H, G, seed=153)
    b0, b1 = 0.54, 0.86
    t.poly([(-0.01, b0), (1.01, b0), (1.01, b1), (-0.01, b1)], GD)
    t.stroke([(0, b0), (1, b0)], 0.010, K, taper=False); t.stroke([(0, b1), (1, b1)], 0.010, K, taper=False)
    firca(t, [(0.06, 0.66), (0.30, 0.69)], 0.008); firca(t, [(0.66, 0.74), (0.94, 0.71)], 0.008)
    firca(t, [(0.60, 0.50), (0.74, 0.36)], 0.013)
    return t


def steve_ninja7_bacak(W=512, H=1024, sag=True):
    G = C(*S7_G); GD = C(*S7_GD); K = C(*S7_K)
    t = Tuval(W, H, G, seed=155 if sag else 156)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    # yan etek (coattail) paneli
    ct = [(m(0.20), 1.01), (m(-0.01), 1.01), (m(-0.01), 0.66), (m(0.10), 0.62)]
    t.poly(ct, GD); t.stroke([ct[0], ct[3], ct[2]], 0.010, K, taper=False)
    # diz sargıları
    for y0, h in ((0.50, 0.06), (0.40, 0.05)):
        band = [(m(-0.01), y0), (m(0.51), y0 + 0.03), (m(0.51), y0 + 0.03 + h), (m(-0.01), y0 + h)]
        t.poly(band, GD); firca(t, [band[0], band[1]], 0.010); firca(t, [band[3], band[2]], 0.008)
    firca(t, [(m(0.06), 0.30), (m(0.30), 0.27)], 0.011)
    # zori sandalet bağı
    t.stroke([(m(0.08), 0.06), (m(0.18), 0.11), (m(0.25), 0.07), (m(0.32), 0.11), (m(0.42), 0.06)], 0.014, K)
    return t
