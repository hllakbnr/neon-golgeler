# "Aga" (adı sonra belli olacak): Kevin'in yolunu açan, ondan büyük lider karakter. Özgün tasarım.
# Zümrüt yeşili bomber ceket (kehribar ribanalar), açık gri tişört + küçük kehribar elmas işareti, koyu zincir,
# koyu antrasit düz pantolon, siyah bot. detay.py'den sonra exec edilir (Tuval, C, tone, kol).
BORDO = (30, 116, 52); KEHR = (204, 128, 36); KOMUR = (24, 25, 28); GUMUS = (120, 124, 132); KARGO = (46, 48, 54)   # BORDO adı eski: artık zümrüt yeşili


def aga_ceket(W=2048, H=1024):
    J = C(*BORDO); JD = tone(J, 0.60); JL = tone(J, 1.35); A_ = C(*KEHR); AD = tone(A_, 0.7)
    TS = C(*KOMUR); TSL = C(64, 66, 72)
    t = Tuval(W, H, J, seed=41)
    # ---------- ÖN: açık ceket, içte tişört
    tee = [(0.31, 1.01), (0.69, 1.01), (0.66, 0.60), (0.64, 0.20), (0.635, -0.02), (0.365, -0.02), (0.36, 0.20), (0.34, 0.60)]
    t.poly(tee, TS, smooth=True)
    t.stroke([(0.39, 1.0), (0.44, 0.94), (0.5, 0.925), (0.56, 0.94), (0.61, 1.0)], 0.010, TSL, taper=False)
    # gümüş zincir
    t.stroke([(0.41, 0.995), (0.45, 0.90), (0.5, 0.875), (0.55, 0.90), (0.59, 0.995)], 0.006, C(*GUMUS), taper=False, dash=(0.010, 0.004))
    # küçük kehribar elmas işareti
    t.poly([(0.5, 0.70), (0.535, 0.645), (0.5, 0.59), (0.465, 0.645)], A_)
    t.poly([(0.5, 0.675), (0.515, 0.645), (0.5, 0.615), (0.485, 0.645)], TS)
    for p in ([(0.41, 0.50), (0.47, 0.46), (0.53, 0.455)], [(0.59, 0.36), (0.54, 0.32), (0.48, 0.315)], [(0.43, 0.22), (0.49, 0.19)]):
        t.stroke(p, 0.005, TSL, 0.7)
    # ceket kenarı + kehribar biye
    for s in (-1, 1):
        e = [(0.5 + s*0.19, 1.01), (0.5 + s*0.16, 0.60), (0.5 + s*0.14, 0.20), (0.5 + s*0.135, -0.01)]
        t.stroke([(x + s*0.014, y) for x, y in e], 0.014, JD, 0.55, taper=False, soft=4)
        t.stroke(e, 0.007, A_, taper=False)
        t.stroke([(x + s*0.03, y) for x, y in e[:-1]] + [(e[-1][0] + s*0.03, 0.12)], 0.0022, JL, 0.8, taper=False, dash=(0.012, 0.009))
    # kehribar ribana yaka (omuzlardan inen kalın bant)
    for sd in (-1, 1):
        hb = [(0.5 + sd*0.40, 1.02), (0.5 + sd*0.32, 0.97), (0.5 + sd*0.24, 0.90), (0.5 + sd*0.195, 0.84)]
        t.stroke(hb, 0.034, A_, taper=False)
        rib = [(x + sd*0.0, y - 0.0) for x, y in hb]
        t.stroke([(x - sd*0.022, y + 0.012) for x, y in rib], 0.004, AD, 0.9, taper=False)
        t.stroke([(x + sd*0.022, y - 0.012) for x, y in rib], 0.004, AD, 0.9, taper=False)
    # göğüs cebi (sol) + kol kancası
    t.poly([(0.20, 0.66), (0.29, 0.66), (0.285, 0.56), (0.205, 0.56)], tone(J, 0.9))
    t.stroke([(0.20, 0.66), (0.29, 0.66)], 0.006, A_, taper=False)
    t.stroke([(0.205, 0.56), (0.285, 0.56)], 0.0025, JL, 0.8, taper=False, dash=(0.01, 0.007))
    # yan cepler
    for s in (-1, 1):
        cp = [(0.5 + s*0.20, 0.36), (0.5 + s*0.25, 0.26), (0.5 + s*0.30, 0.17)]
        t.stroke(cp, 0.006, JD, taper=False); t.stroke([(x + s*0.015, y) for x, y in cp], 0.0022, JL, 0.8, taper=False, dash=(0.012, 0.009))
    for p in ([(0.06, 0.62), (0.13, 0.55), (0.17, 0.47)], [(0.94, 0.66), (0.87, 0.58), (0.84, 0.50)], [(0.08, 0.36), (0.14, 0.30)], [(0.92, 0.34), (0.86, 0.29)]):
        t.stroke(p, 0.006, JD, 0.85); t.stroke([(x + 0.008, y + 0.008) for x, y in p], 0.004, JL, 0.5)
    # alt ribana (kehribar şeritli)
    for x0, x1 in ((0.0, 0.365), (0.635, 1.0)):
        t.poly([(x0, 0.0), (x1, 0.0), (x1, 0.08), (x0, 0.08)], tone(J, 0.85))
        t.poly([(x0, 0.03), (x1, 0.03), (x1, 0.045), (x0, 0.045)], A_)
    rib = (np.abs(((t.X * 90) % 1) - 0.5) < 0.12) & (t.Y < 0.08) & ((t.X < 0.365) | ((t.X > 0.635) & (t.X < 1.0)))
    t.mul(rib.astype(np.float32), 0.82)
    # ---------- ARKA
    t.stroke([(1.0, 0.80), (1.5, 0.84), (2.0, 0.80)], 0.004, JD, 0.9, taper=False)                 # sırt dikişi
    t.stroke([(1.0, 0.795), (1.5, 0.835), (2.0, 0.795)], 0.0022, JL, 0.7, taper=False, dash=(0.012, 0.009))
    # sırtta kehribar kanat-gölge işareti (özgün)
    t.poly([(1.5, 0.66), (1.62, 0.56), (1.74, 0.58), (1.60, 0.47), (1.5, 0.40), (1.40, 0.47), (1.26, 0.58), (1.38, 0.56)], A_, smooth=True)
    t.poly([(1.5, 0.60), (1.58, 0.53), (1.5, 0.46), (1.42, 0.53)], J)
    t.stroke([(1.5, 0.99), (1.5, 0.85)], 0.003, JD, 0.6, taper=False)
    for p in ([(1.10, 0.55), (1.18, 0.45), (1.22, 0.36)], [(1.90, 0.55), (1.82, 0.45), (1.78, 0.36)], [(1.35, 0.30), (1.45, 0.25)], [(1.65, 0.32), (1.57, 0.27)]):
        t.stroke(p, 0.006, JD, 0.85)
    t.poly([(1.0, 0.0), (2.0, 0.0), (2.0, 0.08), (1.0, 0.08)], tone(J, 0.85)); t.poly([(1.0, 0.03), (2.0, 0.03), (2.0, 0.045), (1.0, 0.045)], A_)
    rib = (np.abs(((t.X * 90) % 1) - 0.5) < 0.12) & (t.Y < 0.08) & (t.X > 1.0)
    t.mul(rib.astype(np.float32), 0.82)
    t.shade_x(0, 1, 0.86, 0.16); t.shade_x(1, 2, 0.86, 0.16); t.shade_y(0.35, 0.0, 0.92)
    t.fabric(0.025)
    return t


def aga_kargo_bacak(W=512, H=1024, sag=True):
    D = C(*KARGO); DL = tone(D, 1.4); DD = tone(D, 0.6); ST = C(120, 122, 126)
    t = Tuval(W, H, D, seed=51 if sag else 52)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    # bot (alt kısım siyah) + bağcık izi
    t.poly([(m(0.0), -0.01), (m(0.5), -0.01), (m(0.5), 0.20), (m(0.0), 0.20)], C(22, 22, 24))
    t.stroke([(m(0.02), 0.20), (m(0.48), 0.20)], 0.006, C(60, 60, 64), taper=False)
    # pantolon paçası kıvrımı
    t.stroke([(m(0.03), 0.225), (m(0.25), 0.215), (m(0.47), 0.23)], 0.006, DD, taper=False)
    t.stroke([(m(0.465), 0.98), (m(0.47), 0.24)], 0.0035, ST, 0.8, taper=False, dash=(0.016, 0.01))
    for p in ([(m(0.12), 0.56), (m(0.24), 0.53), (m(0.32), 0.545)], [(m(0.10), 0.40), (m(0.22), 0.385), (m(0.30), 0.40)], [(m(0.08), 0.30), (m(0.18), 0.29)]):
        t.stroke(p, 0.006, DL, 0.45); t.stroke([(x, y - 0.010) for x, y in p], 0.0045, DD, 0.6)
    t.fabric(0.03)
    return t


def aga_kargo_kalca(W=1024, H=1024):
    D = C(*KARGO); BL = C(26, 24, 24); ST = C(120, 122, 126)
    t = Tuval(W, H, D, seed=53)
    b0, b1 = 0.575, 0.665
    t.poly([(-0.01, b0), (1.01, b0), (1.01, 1.01), (-0.01, 1.01)], BL)
    t.poly([(0.455, b0 - 0.005), (0.545, b0 - 0.005), (0.545, b1 + 0.01), (0.455, b1 + 0.01)], C(*KEHR))   # kehribar toka
    t.poly([(0.47, b0 + 0.012), (0.53, b0 + 0.012), (0.53, b1 - 0.005), (0.47, b1 - 0.005)], BL)
    t.stroke([(0.5, b0 - 0.005), (0.5, 0.30)], 0.003, tone(D, 0.55), taper=False)
    t.stroke([(0.545, b0 - 0.01), (0.545, 0.40), (0.525, 0.36), (0.5, 0.35)], 0.003, ST, 0.85, taper=False, dash=(0.016, 0.01))
    t.fabric(0.03)
    return t


KOT = (44, 82, 146)


def aga_kot_bacak(W=512, H=1024, sag=True):
    D = C(*KOT); DL = tone(D, 1.35); DD = tone(D, 0.62); ST = C(186, 140, 80)
    t = Tuval(W, H, D, seed=61 if sag else 62)
    w = W / H
    m = (lambda x: x) if sag else (lambda x: w - x)
    t.poly([(m(0.0), -0.01), (m(0.5), -0.01), (m(0.5), 0.17), (m(0.0), 0.17)], C(26, 26, 28))      # siyah bot
    t.stroke([(m(0.03), 0.20), (m(0.25), 0.185), (m(0.47), 0.205)], 0.006, DD, taper=False)
    t.stroke([(m(0.465), 0.98), (m(0.47), 0.22)], 0.0035, ST, 0.85, taper=False, dash=(0.016, 0.01))
    for p in ([(m(0.12), 0.56), (m(0.24), 0.53), (m(0.36), 0.545)], [(m(0.10), 0.40), (m(0.22), 0.385), (m(0.33), 0.40)], [(m(0.30), 0.78), (m(0.40), 0.74)]):
        t.stroke(p, 0.006, DL, 0.45); t.stroke([(x, y - 0.010) for x, y in p], 0.0045, DD, 0.6)
    t.stroke([(m(0.47), 0.80), (m(0.36), 0.86), (m(0.30), 0.95), (m(0.29), 1.01)], 0.0045, DD, taper=False)
    kd = np.exp(-(((t.X - m(0.25)) / 0.16) ** 2 + ((t.Y - 0.52) / 0.2) ** 2)); t.mul(kd, 1.22)
    t.fabric(0.03); t.knit(0.008, 0.04)
    return t


def aga_kot_kalca(W=1024, H=1024):
    D = C(*KOT); BL = C(30, 24, 22); ST = C(186, 140, 80)
    t = Tuval(W, H, D, seed=63)
    b0, b1 = 0.575, 0.665
    t.poly([(-0.01, b0), (1.01, b0), (1.01, 1.01), (-0.01, 1.01)], BL)
    t.poly([(0.455, b0 - 0.005), (0.545, b0 - 0.005), (0.545, b1 + 0.01), (0.455, b1 + 0.01)], C(*KEHR))
    t.poly([(0.47, b0 + 0.012), (0.53, b0 + 0.012), (0.53, b1 - 0.005), (0.47, b1 - 0.005)], BL)
    t.stroke([(0.5, b0 - 0.005), (0.5, 0.30)], 0.003, tone(D, 0.55), taper=False)
    t.stroke([(0.545, b0 - 0.01), (0.545, 0.40), (0.525, 0.36), (0.5, 0.35)], 0.003, ST, 0.85, taper=False, dash=(0.016, 0.01))
    t.fabric(0.03); t.knit(0.008, 0.04)
    return t


def gwen_kazak_duz(W=1024, H=512):
    """Gwen'in V yaka kazağı, düz LEGO baskı tarzında (ön X 0..1, arka X 1..2; Y 0 alt, 1 üst)"""
    T = C(37, 100, 111); TD = C(24, 68, 75); TR = C(46, 112, 122); WH = C(228, 228, 226)
    t = Tuval(W, H, T, seed=71)
    # ön: V yaka bandı + beyaz yaka
    t.poly([(0.27, 1.01), (0.73, 1.01), (0.5, 0.60)], TR)
    t.poly([(0.33, 1.01), (0.67, 1.01), (0.5, 0.68)], WH)
    t.poly([(0.40, 1.01), (0.47, 1.01), (0.5, 0.86)], C(205, 205, 203))
    t.stroke([(0.27, 1.0), (0.5, 0.60), (0.73, 1.0)], 0.006, TD, taper=False)
    t.stroke([(0.33, 1.0), (0.5, 0.68), (0.67, 1.0)], 0.005, TD, taper=False)
    # birkaç kıvrım çizgisi
    for p in ([(0.22, 0.48), (0.30, 0.44)], [(0.78, 0.48), (0.70, 0.44)], [(0.40, 0.26), (0.5, 0.24), (0.60, 0.26)]):
        t.stroke(p, 0.006, TD)
    # ribanalı etek
    for x0, x1 in ((0.0, 1.0), (1.0, 2.0)):
        t.poly([(x0, 0.0), (x1, 0.0), (x1, 0.09), (x0, 0.09)], TR)
        t.stroke([(x0, 0.09), (x1, 0.09)], 0.006, TD, taper=False)
    rib = (np.abs(((t.X * 60) % 1) - 0.5) < 0.08) & (t.Y < 0.085)
    t.mul(rib.astype(np.float32), 0.85)
    # arka: küçük beyaz yaka
    t.poly([(1.40, 1.01), (1.60, 1.01), (1.57, 0.95), (1.43, 0.95)], WH)
    t.stroke([(1.40, 1.0), (1.43, 0.95), (1.57, 0.95), (1.60, 1.0)], 0.005, TD, taper=False)
    t.stroke([(1.40, 0.26), (1.5, 0.24), (1.60, 0.26)], 0.006, TD)
    return t
