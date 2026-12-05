# Jamanakai köy evi (özgün tasarım): taş kaide, kütük duvarlar, verandalı, pullu turkuaz çatı, kıvrık saçak uçları.
# lego_build.py'den sonra exec edilir. Izgara: stud; kapı yönü -z (LDraw) = Godot +z.
RBROWN, DBROWN, DTAN, TAN, LBG, DBG, TEAL, DRED, RED, GOLD, TRED, TYEL, GREEN, WHITE = 70, 308, 28, 19, 71, 72, 3, 320, 4, 297, 36, 46, 2, 15

F0 = 0          # zemin
FT = 7          # kaide üstü (2 tuğla + plaka)
W1 = FT + 21    # duvar üstü (7 tuğla)


def shingle_roof(y, x0, x1, zf, zb, base, color, skip=(), alt=None):
    """pullu çatı: her sırada 85984 (1x2 peynir eğim) 1 stud içe, 2 plaka yukarı; tek sıralar yarım kaydırmalı.
    zf: ön saçak hücresi (eğim -z'ye bakar), zb: arka saçak hücresi (dahil değil). Döndür: (sıra sayısı, mahya altı katı)"""
    D = zb - zf; n = D // 2
    for k in range(n):
        bl = base + 2 * k                     # parçanın alt yüzü (plaka)
        for side in (0, 1):
            zc = (zf + k + 0.5) if side == 0 else (zb - k - 0.5)
            ry = 0 if side == 0 else 180
            x = x0 + (1 if k % 2 else 0)
            if k % 2: shingle(y, x0 + 0.5, zc, bl, ry, color, 1)        # yarım pul
            while x + 2 <= x1:
                c = alt if (alt is not None and (int(x * 7 + k * 13 + side * 5) % 5 == 0)) else color
                shingle(y, x + 1, zc, bl, ry, c); x += 2
            if x < x1: shingle(y, x + 0.5, zc, bl, ry, color, 1)
    # arkalık (derzlerden içerisi görünmesin) — eğim düzleminin biraz altında koyu yüzey
    for side in (0, 1):
        za = (zf + 0.2) if side == 0 else (zb - 0.2)
        zm = zf + n if side == 0 else zb - n
        la, lb = -(base - 1.2) * 8.0, -(base - 1.2 + 2 * abs(zm - za)) * 8.0
        y.quad([(x0 * 20, la, za * 20), (x1 * 20, la, za * 20), (x1 * 20, lb, zm * 20), (x0 * 20, lb, zm * 20)], DBROWN)
    return n, base + 2 * n


LDCOL[9003] = (10, 86, 98)     # LEGO Fortnite tarzı koyu turkuaz çatı
LDCOL[9004] = (22, 108, 116)
LDCOL[9005] = (8, 70, 80)


def pane(y, cx, cz, top, ry=0, color=40):
    """pencere camı yerine iki yüzlü koyu düzlem (60603 yerine, 4 üçgen)"""
    T = Matrix.Translation(Vector((cx * 20, -top * 8.0, cz * 20))) @ rot_y(ry)
    pts = [T @ Vector(v) for v in ((-36, 4, 0), (36, 4, 0), (36, 68, 0), (-36, 68, 0))]
    y.quad([(v.x, v.y, v.z) for v in pts], color)


def ev():
    y = Yapi("koy_evi")
    X0, X1 = -7, 7
    # ---- taş kaide (önde veranda + basamak)
    stone = lambda k, l: (DBG if (k * 7 + l) % 5 == 0 else LBG)
    for fz in (-4, 8):
        wallc(y, "x", fz, X0 - 1, X1 + 1, F0, F0 + 6, stone, files=MASON, brick_len=(2, 1))
    for fx in (X0 - 1, X1):
        wallc(y, "z", fx, -3, 8, F0, F0 + 6, stone, files=MASON, brick_len=(2, 1))
    for gx in range(X0 - 1, X1 + 1, 8):
        for gz in range(-4, 9, 4):
            w = min(8, X1 + 1 - gx)
            part = "3035.dat" if w == 8 else "3031.dat"
            if gz + 4 > 9:
                y.add("3034.dat" if w == 8 else "3022.dat", DTAN, gx + w / 2.0, gz + 0.5 + 0.5, FT)
            else:
                y.add(part, DTAN, gx + w / 2.0, gz + 2, FT)
    y.hide_studs(X0, 0, X1, 8, FT - 1, FT + 1)                   # ev içi
    y.col_box(X0 - 1, -4, F0, X1 + 1, 9, FT)
    # basamaklar (ön orta)
    for i, (gz, top) in enumerate(((-5, 5), (-6, 3), (-7, 1))):
        wallc(y, "x", gz, -2, 2, F0, top - 1 if top > 1 else 0, lambda k, l: LBG, files=MASON, brick_len=(2, 1))
        for gx in (-2, 0):
            y.add("3022.dat", DTAN, gx + 1, gz + 0.5 + 0.5 - 0.5, top)
    y.col_box(-2, -7, F0, 2, -4, 5)
    # ---- kütük duvarlar (yatay kütük, köşelerde taşan açık renkli uçlar; ön/arka ile yanlar yarım kaydırmalı)
    holes_f = [(-6, -2, FT + 6, FT + 15), (-2, 2, FT, FT + 18), (2, 6, FT + 6, FT + 15)]
    log_wall(y, "x", 0.5, X0, X1, FT, W1, RBROWN, DTAN, holes_f)
    log_wall(y, "x", 7.5, X0, X1, FT, W1, RBROWN, DTAN, [(-2, 2, FT + 6, FT + 15)])
    for fx in (X0 + 0.5, X1 - 0.5):
        log_wall(y, "z", fx, 0, 8, FT, W1 - 1, RBROWN, DTAN, [(2, 6, FT + 6, FT + 15)], phase=10.0)
    # kapı + pencereler
    y.add("60596.dat", DBROWN, 0, 0.5, FT + 18); y.add("60623.dat", DRED, -1.6, 0.5, FT + 17.5)
    for wx in (-4, 4):
        y.add("60594.dat", DBROWN, wx, 0.5, FT + 15); pane(y, wx, 0.5, FT + 15)
        y.add("3710.dat", DBROWN, wx, -0.5, FT + 6)                        # pencere pervazı
        for i, c in enumerate((RED, 14, 5)):
            y.add("6141.dat", c, wx - 1.5 + i * 1.5, -0.5, FT + 6 + 0.4)       # çiçekler
    y.add("60594.dat", DBROWN, 0, 7.5, FT + 15, 180); pane(y, 0, 7.5, FT + 15, 180)
    for fx, ry in ((X0, 90), (X1 - 1, -90)):
        y.add("60594.dat", DBROWN, fx + 0.5, 4, FT + 15, ry); pane(y, fx + 0.5, 4, FT + 15, ry)
    y.col_box(X0, 0, FT, X1, 8, W1)
    # ---- veranda: direkler + kiriş + fener
    for px in (-6.5, -2.5, 2.5, 6.5):
        y.add("2453b.dat", DBROWN, px, -3.5, FT + 15); y.add("3005.dat", DBROWN, px, -3.5, FT + 18)
        y.add("3005.dat", DBROWN, px, -3.5, FT + 21)
        y.col_box(px - 0.5, -4, FT, px + 0.5, -3, W1)
    wallc(y, "x", -4, X0 - 1, X1 + 1, W1 - 3, W1, lambda k, l: DBROWN, brick_len=(8, 6, 4, 2, 1))
    for lx in (-4.5, 4.5):
        y.add("3062b.dat", TRED, lx, -3.5, W1 - 4); y.add("6141.dat", GOLD, lx, -3.5, W1 - 3.6)
        y.add("6141.dat", GOLD, lx, -3.5, W1 - 7.0)
        y.light(lx, -3.5, W1 - 5, (1.0, 0.45, 0.3), 0.8)
    y.add("87079.dat", DRED, 0, -0.6, FT + 20, 0, Matrix.Rotation(math.radians(-90), 4, "X"))   # kapı üstü tabela
    y.add("3068b.dat", GOLD, 0, -0.75, FT + 20.2, 0, Matrix.Rotation(math.radians(-90), 4, "X"))
    # ---- saçak altı plakaları + çatı
    for gx in range(X0, X1, 2):
        for gz in (-5, 1, 4):
            y.add("3795.dat", DBROWN, gx + 1, gz + 3, W1 + 1, 90)
    y.hide_studs(X0 - 2, -5, X1 + 2, 10, W1, W1 + 2)
    n, ridge = shingle_roof(y, X0 - 2, X1 + 2, -5, 10, W1 + 1, 9003, alt=9004)
    # alın üçgenleri: kütükler çatı çizgisine göre kısalır
    rh = lambda z: W1 + 1 + 2 * min(z + 5, 10 - z)          # çatı alt yüzü (plaka) z konumunda
    for fx in (X0 + 0.5, X1 - 0.5):
        yc = W1 * 8 + 10
        while True:
            top_pl = (yc + 10) / 8.0
            za = (top_pl - (W1 + 1)) / 2.0 - 5; zb = 10 - (top_pl - (W1 + 1)) / 2.0
            za, zb = max(za, 0.3), min(zb, 7.7)
            if zb - za < 0.8: break
            log(y, "z", fx, za, zb, yc, RBROWN, DTAN)
            yc += 20
    # mahya + kıvrık uçlar
    zm = (-5 + 10) / 2.0
    for gx in range(X0 - 2, X1 + 2):
        y.add("3044b.dat", 9005, gx + 0.5, zm, ridge + 3)
    for sx, ry in ((X0 - 1.5, 90), (X1 + 1.5, -90)):
        y.add("32807.dat", DRED, sx, zm, ridge + 3.0, ry)
    y.col_box(X0 - 2, -5, W1, X1 + 2, 10, ridge + 3)
    return y
