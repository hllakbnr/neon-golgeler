# Dağ manastırı (LEGO parçalarıyla özgün tasarım). lego_build.py'den sonra exec edilir.
# Izgara: stud. LDraw z ekseni Godot'ta -z olur -> kapı (Godot +z) burada NEGATİF z tarafında.
# Godot yerel yerleşim (m) korunur: ön duvar/kapı z=+12, avlu z=+2, salon kapısı z=-10.2, salon z=-14, yan kanatlar x=±18.
RED, DKRED, BLACK, WHITE, LBG, DBG, TAN, DKTAN, GOLD, TYEL = 4, 320, 0, 15, 71, 72, 19, 28, 297, 46

FLOOR = 1      # temel plaka üstü
YARD = 2       # avlu karo üstü
POD = 4        # bina kaidesi üstü (1 tuğla)
WALL0 = 5      # duvar başlangıcı (kaide + 1 plaka karo)
WALL1 = WALL0 + 24   # duvar üstü (8 tuğla ≈ 3.4 m)
EAVE = WALL1 + 4     # ilk çatı sırası üstü


def roof_gable(y, axis, s0, s1, d0, d1, eave, color, skip=(), ends=True):
    """33° beşik çatı (3297 3x4 / 3298 3x2 sıraları, 2 stud içe / 1 tuğla yukarı).
    axis "x": mahya x boyunca, s0..s1 x aralığı, d0..d1 z derinliği. axis "z": tersi.
    skip: [(s_a, s_b, d_a, d_b)] bu dikdörtgenle kesişen parçalar konmaz (kule vb.)."""
    D = d1 - d0; n = 1   # her yandan sıra sayısı: en küçük n, 2*(1+2n) >= D
    while 2 * (1 + 2 * n) < D: n += 1
    def put(part, sc, w, f, b, top, ry):
        for (sa, sb, da, db) in skip:
            if sc - w / 2 < sb and sc + w / 2 > sa and f < db and b > da: return
        dc = (f + b) / 2.0
        if axis == "x": y.add(part, color, sc, (f + 2.5) if ry == 0 else (b - 2.5), top, ry)
        else: y.add(part, color, (f + 2.5) if ry == 90 else (b - 2.5), sc, top, ry)
    for k in range(n):
        top = eave + 3 * k
        f = d0 + 2 * k; b = d1 - 2 * k
        ry_f, ry_b = (0, 180) if axis == "x" else (90, -90)
        s = s0
        while s < s1:
            w = 4 if s + 4 <= s1 else 2
            part = "3297.dat" if w == 4 else "3298.dat"
            put(part, s + w / 2.0, w, f, f + 3, top, ry_f)
            put(part, s + w / 2.0, w, b - 3, b, top, ry_b)
            s += w
    # arkalık: sıra derzlerinden içerisi görünmesin diye eğim düzleminin 2 plaka altında siyah yüzey
    mid = (d0 + d1) / 2.0
    for (da, db) in ((d0 + 0.3, mid), (d1 - 0.3, mid)):
        la = (eave - 3 - 2) * -8.0; lb = (eave - 3 - 2 + 1.5 * abs(db - da)) * -8.0
        if axis == "x":
            pts = [(s0 * 20, la, da * 20), (s1 * 20, la, da * 20), (s1 * 20, lb, db * 20), (s0 * 20, lb, db * 20)]
        else:
            pts = [(da * 20, la, s0 * 20), (da * 20, la, s1 * 20), (db * 20, lb, s1 * 20), (db * 20, lb, s0 * 20)]
        y.quad(pts, 0)
    # mahya: çift eğimli 3299 (2x4)
    top = eave + 3 * n
    mid = (d0 + d1) / 2.0
    s = s0
    while s < s1:
        sc = s + 2.0
        hit = any(sc - 2 < sb and sc + 2 > sa and mid - 1 < db and mid + 1 > da for (sa, sb, da, db) in skip)
        if not hit:
            if axis == "x": y.add("3299.dat", color, sc, mid, top, 0)
            else: y.add("3299.dat", color, mid, sc, top, 90)
        s += 4
    return n, top


def gable_fill(y, axis, fixed, d0, d1, base, n, colfn):
    """çatı altındaki üçgen alın duvarı: her sırada 2 stud daralır"""
    for j in range(n):
        a = d0 + 3 + 2 * j; b = d1 - 3 - 2 * j
        if b - a < 1: break
        wallc(y, axis, fixed, a, b, base + 3 * j, base + 3 * j + 3, colfn)


def pyramid(y, cx, cz, S, top, color, stop=0):
    """45° kırma (piramit) çatı halkaları: 3039 kenar + 3045 köşe; S kenar (çift), her halka 2 küçülür."""
    k = 0
    while S >= max(4, stop + 2):
        h = S / 2.0; t = top + 3 * k
        # köşeler: 3045 ry=0'da +x ve -z'ye eğimli, stud orijinde; ayak izi orijinden (+0.5,-0.5) kayık
        for (sx, sz, ry) in ((-1, -1, 90), (1, -1, 0), (1, 1, 270), (-1, 1, 180)):
            y.add("3045.dat", color, cx + sx * (h - 1.5), cz + sz * (h - 1.5), t, ry)
        m = int(S - 4) // 2
        for i in range(m):
            o = -h + 2 + 2 * i + 1
            y.add("3039.dat", color, cx + o, cz - h + 1.5, t, 0)       # -z yüzü
            y.add("3039.dat", color, cx + o, cz + h - 1.5, t, 180)     # +z yüzü
            y.add("3039.dat", color, cx - h + 1.5, cz + o, t, 90)      # -x yüzü
            y.add("3039.dat", color, cx + h - 1.5, cz + o, t, -90)     # +x yüzü
        S -= 2; k += 1
    return top + 3 * (k - 1)


def lantern_post(y, gx, gz):
    """taş fener: 2x2 yuvarlak gövde, sarı ışık camı, siyah başlık"""
    for i in range(2): y.add("3941.dat", LBG, gx, gz, YARD + 3 * (i + 1))
    y.add("3022.dat", DBG, gx, gz, YARD + 7)
    y.add("3941.dat", TYEL, gx, gz, YARD + 10)
    y.add("3022.dat", BLACK, gx, gz, YARD + 11)
    y.add("3688.dat", BLACK, gx, gz, YARD + 17)
    y.light(gx, gz, YARD + 9, (1.0, 0.78, 0.45), 0.8)
    y.col_box(gx - 1, gz - 1, YARD, gx + 1, gz + 1, YARD + 17)


def hang_lantern(y, gx, gz, top):
    y.add("3062b.dat", 182, gx, gz, top - 1)       # şeffaf turuncu
    y.add("3024.dat", DKRED, gx, gz, top)
    y.add("3024.dat", DKRED, gx, gz, top - 4)
    y.light(gx, gz, top - 2, (1.0, 0.6, 0.35), 0.5)


def shoji(base_col=DKRED):
    def f(k, layer):
        if layer < WALL0 + 6: return base_col
        if k % 4 == 0: return DKRED
        if WALL0 + 15 <= layer < WALL0 + 18 or layer >= WALL1 - 3: return DKRED
        return WHITE
    return f


def outer(k, layer):
    if layer < WALL0 + 6: return DBG
    if layer >= WALL1 - 3: return DKRED
    return RED


def manastir():
    y = Yapi("manastir")
    X0, X1, Z0, Z1 = -64, 64, -32, 48
    # ---- temel: koyu gri plakalar (16x8), avlu karoları
    for gx in range(X0, X1, 16):
        for gz in range(Z0, Z1, 8):
            y.add("92438.dat", DBG, gx + 8, gz + 4, FLOOR)
    y.col_box(X0, Z0, 0, X1, Z1, FLOOR)
    for i, gx in enumerate(range(-40, 40, 16)):
        for j, gz in enumerate(range(-32, 32, 8)):
            y.add("90498.dat", LBG, gx + 8, gz + 4, YARD)
    y.col_box(-43, -32, 0, 43, 31, YARD)
    # avlu kenarı (karo olmayan yerler) studları: kaide/duvar altı -> gizle
    y.hide_studs(X0, Z0, X1, Z1, FLOOR - 1, FLOOR + 0.5)

    # ---- ANA SALON (arka kanat): kaide gz 31..48, gövde 36..48, veranda 31..36
    wallc(y, "x", 31, -60, 60, FLOOR, POD, lambda k, l: DBG)            # kaide ön yüz
    for gz in range(32, 48, 4):
        for gx in range(-60, 60, 8):
            y.add("3035.dat", TAN, gx + 4, gz + 2, POD + 1)   # 4x8 tan döşeme
    y.hide_studs(-62, 29, 62, 52, POD, POD + 2)
    y.hide_studs(-62, 29, 62, 52, WALL1 - 1, WALL1 + 1)     # duvar üstleri (çatı altında)
    y.col_box(-60, 31, FLOOR, 60, 48, POD + 1)
    # duvarlar
    wallc(y, "x", 36, -60, 60, WALL0, WALL1, shoji(), gaps=[(-4, 4, WALL0, WALL0 + 18)])
    y.add("60596.dat", DKRED, 0, 36.5, WALL0 + 18)
    y.add("60623.dat", RED, -1.6, 36.5, WALL0 + 17.5)
    wallc(y, "x", 47, -60, 60, WALL0, WALL1, outer)
    wallc(y, "z", -60, 37, 47, WALL0, WALL1, outer)
    wallc(y, "z", 59, 37, 47, WALL0, WALL1, outer)
    y.col_box(-60, 36, POD, 60, 48, WALL1 + 1)
    # veranda direkleri + kiriş + fenerler
    for gx in range(-56, 57, 8):
        for i in range(8): y.add("3941.dat", DKRED, gx, 32, WALL0 + 3 * (i + 1))
        y.col_box(gx - 1, 31, POD, gx + 1, 33, WALL1)
    wallc(y, "x", 32, -60, 60, WALL1, WALL1 + 3, lambda k, l: DKRED)
    for gx in range(-52, 53, 8):
        if abs(gx) > 4: hang_lantern(y, gx, 32, WALL1 - 1)
    # tavan plakası (saçak altı)
    for gx in range(-60, 60, 8):
        for gz in range(29, 49, 4):
            y.add("3035.dat", DKRED, gx + 4, gz + 2, WALL1 + 4)
    y.hide_studs(-62, 29, 62, 51, WALL1 + 3, WALL1 + 5)
    # çatı + alınlar (kule boşluğu)
    TW = (-6, 6, 36, 48)
    n, ridge = roof_gable(y, "x", -62, 62, 29, 51, EAVE + 3, BLACK, skip=[TW])
    for fx in (-60, 59):
        gable_fill(y, "z", fx, 29, 51, WALL1 + 4, n, lambda k, l: RED)
    y.col_box(-62, 29, WALL1, 62, 51, ridge)

    # ---- YAN KANATLAR (sağ: gx 43..60 / sol ayna), gz -32..31
    for side in (-1, 1):
        def gx_(v): return v if side > 0 else -v
        lo, hi = (43, 60) if side > 0 else (-60, -43)
        wallc(y, "z", gx_(43) if side > 0 else -44, -32, 31, FLOOR, POD, lambda k, l: DBG)
        for gz in range(-32, 31, 8):
            for gx in range(lo, hi, 4):
                y.add("3035.dat", TAN, gx + 2, gz + 4, POD + 1, 90)
        y.hide_studs(lo - 2, -34, hi + 2, 33, POD, POD + 2)
        y.hide_studs(lo - 3, -35, hi + 3, 36, WALL1 - 1, WALL1 + 1)
        y.col_box(lo, -32, FLOOR, hi, 31, POD + 1)
        inner = 47 if side > 0 else -48
        outerx = 59 if side > 0 else -60
        wallc(y, "z", inner, -31, 31, WALL0, WALL1, shoji(), gaps=[(-2, 2, WALL0, WALL0 + 18)])
        y.add("60596.dat", DKRED, inner + 0.5, 0, WALL0 + 18, 90)
        y.add("60623.dat", RED, inner + 0.5, 1.6 * side, WALL0 + 17.5, 90 if side > 0 else -90)
        wallc(y, "z", outerx, -31, 31, WALL0, WALL1, outer)
        wallc(y, "x", -32, min(inner, outerx), max(inner, outerx) + 1, WALL0, WALL1, outer)
        b0, b1 = (47, 60) if side > 0 else (-60, -47)
        y.col_box(b0, -32, POD, b1, 31, WALL1 + 1)
        px = 44 if side > 0 else -44
        for gz in range(-28, 29, 8):
            for i in range(8): y.add("3941.dat", DKRED, px, gz, WALL0 + 3 * (i + 1))
            y.col_box(px - 1, gz - 1, POD, px + 1, gz + 1, WALL1)
            if gz < 28: hang_lantern(y, px, gz + 4, WALL1 - 1)
        wallc(y, "z", px if side > 0 else px - 1, -32, 31, WALL1, WALL1 + 3, lambda k, l: DKRED)
        s0, s1 = (41, 62) if side > 0 else (-62, -41)
        for gz in range(-34, 30, 8):
            for gx in range(s0, s1 - 3, 4):
                y.add("3035.dat", DKRED, gx + 2, gz + 4, WALL1 + 4, 90)
        y.hide_studs(s0, -34, s1, 31, WALL1 + 3, WALL1 + 5)
        n2, r2 = roof_gable(y, "z", -34, 38, s0, s1, EAVE + 3, BLACK)
        gable_fill(y, "x", -32, s0, s1, WALL1 + 4, n2, lambda k, l: RED)
        y.col_box(s0, -34, WALL1, s1, 38, r2)

    # ---- ÖN DUVAR + KAPI
    for fz in (-32, -31):
        wallc(y, "x", fz, -43, 43, FLOOR, FLOOR + 24, lambda k, l: DBG if l < FLOOR + 6 else RED, gaps=[(-6, 6, 0, 999)])
    for gx in range(-42, 42, 4):
        if not (-8 < gx + 2 < 8): y.add("3299.dat", BLACK, gx + 2, -31, FLOOR + 27)
    y.col_box(-43, -32, FLOOR, -6, -30, FLOOR + 27)
    y.col_box(6, -32, FLOOR, 43, -30, FLOOR + 27)
    # kapı direkleri (2x2 yuvarlak, koyu kırmızı) + kirişler
    for gx in (-7, 7):
        y.add("3941.dat", DBG, gx, -31, FLOOR + 3)
        for i in range(1, 15): y.add("3941.dat", DKRED, gx, -31, FLOOR + 3 * (i + 1))
        y.col_box(gx - 1, -32, FLOOR, gx + 1, -30, FLOOR + 45)
    wallc(y, "x", -31, -9, 9, FLOOR + 33, FLOOR + 36, lambda k, l: DKRED)
    wallc(y, "x", -31, -11, 11, FLOOR + 42, FLOOR + 45, lambda k, l: BLACK)
    y.add("3068b.dat", GOLD, 0, -32.1, FLOOR + 40, 0, Matrix.Rotation(math.radians(-90), 4, "X"))
    # kapı çatısı
    for gx in range(-12, 12, 8):
        for gz in range(-35, -27, 4):
            y.add("3035.dat", DKRED, gx + 4, gz + 2, FLOOR + 46)
    y.hide_studs(-12, -35, 12, -27, FLOOR + 45, FLOOR + 47)
    ng, rg = roof_gable(y, "x", -13, 13, -36, -26, FLOOR + 49, BLACK)
    y.col_box(-13, -36, FLOOR + 33, 13, -26, rg)

    # ---- KULE (salonun ortasında, 12x12 -> 10 -> 6)
    T1 = WALL1 + 30
    def tower_col(k, l):
        if l >= T1 - 3: return DKRED
        return WHITE if (k % 3 != 0 and WALL1 + 15 <= l < T1 - 6) else RED
    for (ax, fx, a, b) in (("x", 36, -6, 6), ("x", 47, -6, 6), ("z", -6, 37, 47), ("z", 5, 37, 47)):
        wallc(y, ax, fx, a, b, WALL1, T1, tower_col)
    y.col_box(-6, 36, WALL1, 6, 48, T1)
    y.hide_studs(-7, 35, 7, 49, T1 - 1, T1 + 1)
    t = pyramid(y, 0, 42, 18, T1 + 3, BLACK, stop=10)
    T2a = t; T2 = T2a + 15
    for (ax, fx, a, b) in (("x", 37, -5, 5), ("x", 46, -5, 5), ("z", -5, 38, 46), ("z", 4, 38, 46)):
        wallc(y, ax, fx, a, b, T2a, T2, lambda k, l: DKRED if (k % 3 == 0 or l >= T2 - 3) else RED)
    t2 = pyramid(y, 0, 42, 14, T2 + 3, BLACK, stop=6)
    y.hide_studs(-6, 36, 6, 48, T2 - 1, T2 + 1)
    T3 = t2 + 12
    for (ax, fx, a, b) in (("x", 39, -3, 3), ("x", 44, -3, 3), ("z", -3, 40, 44), ("z", 2, 40, 44)):
        wallc(y, ax, fx, a, b, t2, T3, lambda k, l: DKRED if l >= T3 - 3 else RED)
    y.hide_studs(-4, 38, 4, 46, T3 - 1, T3 + 1)
    t3 = pyramid(y, 0, 42, 10, T3 + 3, BLACK, stop=0)
    y.add("3688.dat", BLACK, 0, 42, t3 + 6)
    for i in range(3): y.add("3062b.dat", GOLD, 0, 42, t3 + 6 + 3 * (i + 1))
    y.col_box(-9, 33, T1, 9, 51, T3 + 15)

    # ---- AVLU: fenerler, gong
    for (gx, gz) in ((-10, -20), (10, -20), (-10, 0), (10, 0), (-10, 20), (10, 20)):
        lantern_post(y, gx, gz)
    # gong çerçevesi (kapının iç sol yanında)
    for gx in (-20, -14):
        for i in range(6): y.add("3062b.dat", DKRED, gx, -24, YARD + 3 * (i + 1))
    wallc(y, "x", -25, -21, -13, YARD + 18, YARD + 21, lambda k, l: BLACK)
    y.add("3960.dat", GOLD, -17, -24, YARD + 16, 0, Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Translation((0, -8, 0)))
    y.col_box(-21, -25, YARD, -13, -23, YARD + 21)
    # ışıklar: kapı, salon kapısı
    y.light(0, -34, FLOOR + 30, (1.0, 0.75, 0.45), 1.0)
    y.light(0, 34, WALL0 + 20, (1.0, 0.75, 0.45), 1.0)
    return y
