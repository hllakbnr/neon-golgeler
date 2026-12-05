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
