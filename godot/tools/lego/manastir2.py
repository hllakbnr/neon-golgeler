# Dağ manastırı v2 (özgün tasarım, LEGO Fortnite tarzı): sekizgen taş platform, çevrede revaklı galeriler,
# önde kapı yapısı, arkada iki katlı ana salon ve üstünde üç katlı pagoda kule. lego_build.py + koy_evi.py'den sonra exec edilir.
# Izgara: stud; -z = kapı (Godot +z). Godot yerleşim sınırları: kapı z=+12 m (LDraw -34), salon kapısı z=-10.2 m (LDraw +29).
import math
A = 56               # sekizgen iç yarıçap (apothem, stud) ≈ 19,7 m
T22 = math.tan(math.radians(22.5))
HS = A * T22         # galeri yarı uzunluğu (dış duvarda)
Lm = lambda z: abs(z) * T22   # z derinliğinde (yerel, merkeze uzaklık) gönye sınırı
PT = 5               # platform üstü (plaka)
GW = PT + 18         # galeri duvar üstü
RED_, DKRED_, BLACK_, WHITE_, LBG_, DBG_, TAN_, DTAN_, GOLD_ = 4, 320, 0, 15, 71, 72, 19, 28, 297
LDCOL[9010] = (34, 36, 42)      # koyu arduvaz çatı
LDCOL[9011] = (48, 50, 58)
LDCOL[9012] = (22, 22, 26)


def hip_roof(y, cx, cz, h0, base, rings, color, alt=None, flare=True):
    """kırma (dört yana eğimli) pullu çatı: her halkada 1 stud içe, 2 plaka yukarı. h0: saçak yarı genişliği (stud)."""
    for k in range(rings):
        h = h0 - k; bl = base + 2 * k
        if h < 1: break
        for side, ry in ((0, 0), (1, 180), (2, 90), (3, -90)):
            x = -h + (1 if k % 2 else 0)
            while x + 2 <= h:
                c = alt if (alt is not None and int(x * 5 + k * 3 + side) % 4 == 0) else color
                u = x + 1
                if side == 0: shingle(y, cx + u, cz - h + 0.5, bl, ry, c)
                elif side == 1: shingle(y, cx - u, cz + h - 0.5, bl, ry, c)
                elif side == 2: shingle(y, cx - h + 0.5, cz - u, bl, ry, c)
                else: shingle(y, cx + h - 0.5, cz + u, bl, ry, c)
                x += 2
    top = base + 2 * rings
    if flare:   # köşelerde yukarı kıvrık uçlar
        for sx in (-1, 1):
            for sz in (-1, 1):
                y.add("32807.dat", DKRED_, cx + sx * (h0 - 0.5), cz + sz * (h0 - 0.5), base + 2.5, 45 + (0 if sx * sz > 0 else 90) + (180 if sz > 0 else 0))
    return top


def hip_backing(y, cx, cz, h0, base, rings, color):
    hs = h0 - rings
    la = -(base - 1.2) * 8.0; lb = -(base - 1.2 + 2 * rings) * 8.0
    c = [(-h0, -h0), (h0, -h0), (h0, h0), (-h0, h0)]; ci = [(-hs, -hs), (hs, -hs), (hs, hs), (-hs, hs)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]; ai, bi = ci[i], ci[(i + 1) % 4]
        y.quad([((cx + a[0]) * 20, la, (cz + a[1]) * 20), ((cx + b[0]) * 20, la, (cz + b[1]) * 20),
                ((cx + bi[0]) * 20, lb, (cz + bi[1]) * 20), ((cx + ai[0]) * 20, lb, (cz + ai[1]) * 20)], color)
    y.quad([((cx - hs) * 20, lb, (cz - hs) * 20), ((cx + hs) * 20, lb, (cz - hs) * 20), ((cx + hs) * 20, lb, (cz + hs) * 20), ((cx - hs) * 20, lb, (cz + hs) * 20)], color)


def gallery(gate=False):
    """bir sekizgen kenarı (yerel: dış yüz -z'de, z=-A). Dış duvar, iç revak direkleri, beşik pullu çatı.
    Her şey köşelerde 22,5° gönye çizgisinde kesilir; komşu kenarla üst üste binmez."""
    s = Yapi("g")
    def wall_col(k, l):
        if l < PT + 6: return DBG_
        if l >= GW - 3: return DKRED_
        if k % 6 in (2, 3) and PT + 9 <= l < GW - 6: return WHITE_
        return RED_
    gaps = [(-6, 6, 0, 999)] if gate else []
    W0 = math.ceil(Lm(A))
    wallc(s, "x", -A, -W0, W0, PT, GW, wall_col, gaps=gaps)
    if gate:
        s.col_box(-HS, -A, PT, -6, -A + 1, GW); s.col_box(6, -A, PT, HS, -A + 1, GW)
    else:
        s.col_box(-HS, -A, PT, HS, -A + 1, GW)
    Lin = Lm(A - 7)
    npil = max(2, int(round((2 * Lin - 4) / 7.0)) + 1)
    us = [-Lin + 2 + i * (2 * Lin - 4) / (npil - 1) for i in range(npil)]
    for u in us:
        if gate and -9 < u < 9: continue
        for i in range(6): s.add("3003.dat", DKRED_, u, -A + 7, PT + 3 * (i + 1))
        s.add("3003.dat", DBG_, u, -A + 7, PT + 3)
        s.col_box(u - 1, -A + 6, PT, u + 1, -A + 8, GW)
    Lb = int(Lm(A - 6))
    wallc(s, "x", -A + 6, -Lb, Lb, GW - 3, GW, lambda k, l: DKRED_, gaps=gaps if gate else [])
    if not gate:
        for i in range(npil - 1):
            u = (us[i] + us[i + 1]) / 2.0
            if i % 2 == 0:
                s.add("3062b.dat", 36, u, -A + 6.5, GW - 4); s.add("6141.dat", GOLD_, u, -A + 6.5, GW - 3.6)
                s.light(u, -A + 6.5, GW - 5, (1.0, 0.5, 0.3), 0.7)
    # tavan plakaları (gönye içinde)
    for u in range(-Lb, Lb, 2):
        s.add("3795.dat", DBG_, u + 1, -A + 3, GW + 1, 90)
    s.hide_studs(-HS - 2, -A - 2, HS + 2, -A + 9, GW, GW + 2)
    if gate:
        return s
    # gönyeli pullu çatı
    zf, zb, base = -A - 2, -A + 10, GW + 1
    n = (zb - zf) // 2
    for k in range(n):
        bl = base + 2 * k
        for side in (0, 1):
            zc = (zf + k + 0.5) if side == 0 else (zb - k - 0.5)
            ry = 0 if side == 0 else 180
            Lr = Lm(zc)
            x = -Lr
            if k % 2:
                shingle(s, x + 0.5, zc, bl, ry, 9010, 1); x += 1
            while x + 2 <= Lr:
                c = 9011 if int((x + 50) * 3 + k * 7 + side) % 5 == 0 else 9010
                shingle(s, x + 1, zc, bl, ry, c); x += 2
            if Lr - x >= 0.6: shingle(s, x + 0.5, zc, bl, ry, 9010, 1)
    for side in (0, 1):     # arkalık
        za = (zf + 0.2) if side == 0 else (zb - 0.2); zm_ = zf + n if side == 0 else zb - n
        la, lb = -(base - 1.2) * 8.0, -(base - 1.2 + 2 * abs(zm_ - za)) * 8.0
        s.quad([(-Lm(za) * 20, la, za * 20), (Lm(za) * 20, la, za * 20), (Lm(zm_) * 20, lb, zm_ * 20), (-Lm(zm_) * 20, lb, zm_ * 20)], 9012)
    zm = (zf + zb) / 2.0; ridge = base + 2 * n
    for u in range(-int(Lm(zm)), int(Lm(zm))):
        s.add("3044b.dat", 9012, u + 0.5, zm, ridge + 3)
    # gönye (köşe) mahya şeritleri: iki yanda, çatı yüzeyinin biraz üstünde
    hsurf = lambda z: (base + 2 * (z - zf) + 2.4) if z <= zm else (base + 2 * (zb - z) + 2.4)
    for sg in (-1, 1):
        zs = [zf + t * (zb - zf) / 12.0 for t in range(13)]
        for z0, z1 in zip(zs[:-1], zs[1:]):
            p = []
            for z, du in ((z0, -0.55), (z1, -0.55), (z1, 0.55), (z0, 0.55)):
                p.append(((sg * Lm(z) + du) * 20, -hsurf(z) * 8.0, z * 20))
            s.quad(p, 9012)
            for z, zz in ((z0, z1),):
                for du in (-0.55, 0.55):
                    s.quad([((sg * Lm(z) + du) * 20, -hsurf(z) * 8.0, z * 20), ((sg * Lm(zz) + du) * 20, -hsurf(zz) * 8.0, zz * 20),
                            ((sg * Lm(zz) + du) * 20, -(hsurf(zz) - 1.2) * 8.0, zz * 20), ((sg * Lm(z) + du) * 20, -(hsurf(z) - 1.2) * 8.0, z * 20)], 9012)
        s.add("32807.dat", DKRED_, sg * (Lm(zf) - 0.3), zf + 0.5, base + 2.5, 0)
    s.col_box(-HS - 1, -A - 2, GW, HS + 1, -A + 10, ridge + 3)
    return s


def gate_house(s):
    """kapı: iki kalın direk, çift kiriş, pullu kırma çatı, altın levha"""
    for u in (-7, 7):
        for i in range(10): s.add("3003.dat", DKRED_, u, -A + 0.5, PT + 3 * (i + 1))
        s.add("3003.dat", DBG_, u, -A + 0.5, PT + 3)
        s.col_box(u - 1, -A - 0.5, PT, u + 1, -A + 1.5, PT + 30)
    wallc(s, "x", -A, -9, 9, PT + 21, PT + 24, lambda k, l: DKRED_, brick_len=(8, 6, 4, 2))
    wallc(s, "x", -A, -10, 10, PT + 30, PT + 33, lambda k, l: BLACK_, brick_len=(8, 6, 4, 2))
    s.add("87079.dat", GOLD_, 0, -A - 0.1, PT + 28.5, 0, Matrix.Rotation(math.radians(-90), 4, "X"))
    for u in range(-10, 10, 2): s.add("3795.dat", DBG_, u + 1, -A + 0.5, PT + 34, 90)
    top = hip_roof(s, 0, -A + 0.5, 11, PT + 34, 6, 9010, 9011)
    hip_backing(s, 0, -A + 0.5, 11, PT + 34, 6, 9012)
    s.add("3062b.dat", GOLD_, 0, -A + 0.5, top + 3); s.add("3062b.dat", GOLD_, 0, -A + 0.5, top + 6)
    s.light(0, -A - 1.5, PT + 20, (1.0, 0.7, 0.4), 1.0)
    s.col_box(-11, -A - 10.5, PT + 33, 11, -A + 11.5, top)


def main_hall(y):
    """arka: iki katlı salon (z 31..47) + pagoda kule"""
    X0, X1, Z0, Z1 = -22, 22, A - 3, A + 15
    hall = lambda k, l: DBG_ if l < PT + 6 else (DKRED_ if (k % 4 == 0 or l >= PT + 21) else (WHITE_ if PT + 9 <= l < PT + 18 else RED_))
    wallc(y, "x", Z0 + 3, X0, X1, PT, PT + 24, hall, gaps=[(-3, 3, PT, PT + 18)])
    y.add("60596.dat", DKRED_, 0, Z0 + 3.5, PT + 18); y.add("60623.dat", RED_, -1.6, Z0 + 3.5, PT + 17.5)
    wallc(y, "x", Z1 - 1, X0, X1, PT, PT + 24, hall)
    for fx in (X0, X1 - 1): wallc(y, "z", fx, Z0 + 4, Z1 - 1, PT, PT + 24, hall)
    y.col_box(X0, Z0 + 3, PT, X1, Z1, PT + 24)
    for u in (-19.5, -11.5, 11.5, 19.5):
        for i in range(8): y.add("3062b.dat", DKRED_, u, Z0 + 0.5, PT + 3 * (i + 1))
        y.col_box(u - 0.5, Z0, PT, u + 0.5, Z0 + 1, PT + 24)
    for lx in (-6.5, 6.5, -15.5, 15.5):
        y.add("3062b.dat", 36, lx, Z0 + 1, PT + 23); y.add("6141.dat", GOLD_, lx, Z0 + 1, PT + 23.4)
        y.light(lx, Z0 + 1, PT + 22, (1.0, 0.5, 0.3), 0.8)
    y.add("87079.dat", GOLD_, 0, Z0 + 2.9, PT + 21.5, 0, Matrix.Rotation(math.radians(-90), 4, "X"))
    # birinci kat çatısı (kırma, ortası açık: üstüne ikinci kat oturur)
    for gx in range(X0 - 2, X1 + 2, 2):
        y.add("3795.dat", DBG_, gx + 1, Z0 + 3 - 3 + 3, PT + 25, 90); y.add("3795.dat", DBG_, gx + 1, Z0 + 9 + 3, PT + 25, 90)
    y.hide_studs(X0 - 3, Z0 - 3, X1 + 3, Z1 + 3, PT + 23, PT + 26)
    # salonun ön/arka/yan saçakları: 4 kenar, 4 halka
    rings = 4; cx, cz = 0, (Z0 + Z1) // 2
    hx, hz = (X1 - X0) / 2 + 3, (Z1 - Z0) / 2 + 3
    for k in range(rings):
        bl = PT + 25 + 2 * k
        for side, ry in ((0, 0), (1, 180)):
            x = -hx + k + (1 if k % 2 else 0)
            while x + 2 <= hx - k:
                zc = (cz - hz + k + 0.5) if side == 0 else (cz + hz - k - 0.5)
                shingle(y, x + 1, zc, bl, ry, 9010 if (int(x) + k) % 5 else 9011); x += 2
        for side, ry in ((2, 90), (3, -90)):
            z = -hz + k + 1 + (1 if k % 2 else 0)
            while z + 2 <= hz - k - 1:
                xc = (cx - hx + k + 0.5) if side == 2 else (cx + hx - k - 0.5)
                shingle(y, xc, cz + z + 1, bl, ry, 9010 if (int(z) + k) % 5 else 9011); z += 2
    # birinci kat çatı arkalığı
    la, lb = -(PT + 25 - 1.2) * 8.0, -(PT + 25 - 1.2 + 2 * rings) * 8.0
    co = [(-hx, -hz), (hx, -hz), (hx, hz), (-hx, hz)]; ci = [(-hx + rings, -hz + rings), (hx - rings, -hz + rings), (hx - rings, hz - rings), (-hx + rings, hz - rings)]
    for i in range(4):
        a_, b_, ai, bi = co[i], co[(i + 1) % 4], ci[i], ci[(i + 1) % 4]
        y.quad([(a_[0] * 20, la, (cz + a_[1]) * 20), (b_[0] * 20, la, (cz + b_[1]) * 20), (bi[0] * 20, lb, (cz + bi[1]) * 20), (ai[0] * 20, lb, (cz + ai[1]) * 20)], 9012)
    for sx in (-1, 1):
        for sz in (-1, 1):
            y.add("32807.dat", DKRED_, cx + sx * (hx - 0.5), cz + sz * (hz - 0.5), PT + 27.5, 45 + (0 if sx * sz > 0 else 90) + (180 if sz > 0 else 0))
    y.col_box(X0 - 3, Z0 - 3, PT + 24, X1 + 3, Z1 + 3, PT + 33)
    # ikinci kat
    U0 = PT + 33
    up = lambda k, l: DKRED_ if (k % 3 == 0 or l >= U0 + 12) else (WHITE_ if U0 + 3 <= l < U0 + 9 else RED_)
    wallc(y, "x", Z0 + 4, -16, 16, U0 - 9, U0 + 15, up); wallc(y, "x", Z1 - 2, -16, 16, U0 - 9, U0 + 15, up)
    for fx in (-16, 15): wallc(y, "z", fx, Z0 + 5, Z1 - 2, U0 - 9, U0 + 15, up)
    y.hide_studs(-17, Z0 + 3, 17, Z1, U0 + 14, U0 + 16)
    top2 = hip_roof(y, 0, cz, 19, U0 + 16, 7, 9010, 9011)
    hip_backing(y, 0, cz, 19, U0 + 16, 7, 9012)
    y.col_box(-19, cz - 19, U0 - 9, 19, cz + 19, top2)
    # pagoda kule: iki kat daha
    T0 = top2
    for tier, (hw, hh, rings2) in enumerate(((8, 15, 6), (5, 12, 5))):
        tw = lambda k, l, hh=hh, T0=T0: DKRED_ if (k % 2 == 0 or l >= T0 + hh - 3) else RED_
        wallc(y, "x", cz - hw, -hw, hw, T0, T0 + hh, tw); wallc(y, "x", cz + hw - 1, -hw, hw, T0, T0 + hh, tw)
        for fx in (-hw, hw - 1): wallc(y, "z", fx, cz - hw + 1, cz + hw - 1, T0, T0 + hh, tw)
        y.hide_studs(-hw - 1, cz - hw - 1, hw + 1, cz + hw + 1, T0 + hh - 1, T0 + hh + 1)
        T1 = hip_roof(y, 0, cz, hw + 4, T0 + hh + 1, rings2 + 2, 9010, 9011)
        hip_backing(y, 0, cz, hw + 4, T0 + hh + 1, rings2 + 2, 9012)
        y.col_box(-hw - 4, cz - hw - 4, T0, hw + 4, cz + hw + 4, T1)
        T0 = T1
    y.add("3062b.dat", GOLD_, 0, cz, T0 + 3); y.add("3062b.dat", GOLD_, 0, cz, T0 + 6); y.add("3062b.dat", GOLD_, 0, cz, T0 + 9)
    y.light(0, Z0 + 2, PT + 26, (1.0, 0.7, 0.4), 1.0)


def platform(y):
    """sekizgen taş platform + öne basamaklar + arkada salon tabanı"""
    for i in range(8):
        s = Yapi("p")
        wallc(s, "x", -A - 1, -math.ceil(Lm(A + 1)), math.ceil(Lm(A + 1)), 0, PT - 2, lambda k, l: DBG_ if (k + l) % 4 else LBG_, brick_len=(4, 3, 2, 1))
        for u in range(-math.ceil(Lm(A + 1)), math.ceil(Lm(A + 1)), 2):
            s.add("3069b.dat", LBG_, u + 1, -A - 0.5, PT - 1)
        y.merge(s, rot_y(i * 45))
    # platform dolgu plakaları (studları gizli): sekizgen içine sığan 8x8 / 4x4 / 2x2 plakalar
    def ins(x, z, m=A + 0.6):
        return all(abs(x * math.cos(math.radians(a)) + z * math.sin(math.radians(a))) <= m for a in range(0, 180, 45)) or (-23 <= x <= 23 and A - 6 <= z <= A + 17)
    def fill(x0, z0, sz):
        cs = [(x0, z0), (x0 + sz, z0), (x0, z0 + sz), (x0 + sz, z0 + sz)]
        if all(ins(cx_, cz_) for cx_, cz_ in cs):
            y.add({8: "41539.dat", 4: "3031.dat", 2: "3022.dat"}[sz], DBG_, x0 + sz / 2, z0 + sz / 2, PT - 1); return
        if sz > 2:
            h = sz // 2
            for dx in (0, h):
                for dz in (0, h): fill(x0 + dx, z0 + dz, h)
    for gx in range(-64, 64, 8):
        for gz in range(-64, 80, 8): fill(gx, gz, 8)
    y.hide_studs(-70, -70, 70, 80, PT - 2, PT)
    # avlu karoları (6x6) iç sekizgende
    for gx in range(-48, 48, 6):
        for gz in range(-48, 48, 6):
            cxx, czz = gx + 3, gz + 3
            if all(abs(cxx * math.cos(math.radians(a)) + czz * math.sin(math.radians(a))) < A - 9 for a in range(0, 180, 45)):
                y.add("10202.dat", LBG_ if (gx * 7 + gz * 3) % 5 else DTAN_, cxx, czz, PT)
    # dış basamaklar (ön)
    for k, top in enumerate((PT - 1, PT - 3)):
        for u in range(-6, 6, 2):
            y.add("3022.dat", LBG_, u + 1, -A - 2 - k * 2 + 0.0, top)
        wallc(y, "x", -A - 2 - k * 2, -6, 6, 0, top - 1 if top - 1 > 0 else 0, lambda kk, l: DBG_, brick_len=(4, 2))
    y.col_box(-6, -A - 4, 0, 6, -A - 2, PT - 3); y.col_box(-6, -A - 2, 0, 6, -A, PT - 1)
    y.col_box(-A, -A, 0, A, A, PT); y.col_box(-23, A - 6, 0, 23, A + 17, PT)
    # salon tabanı (arka çıkıntı) kenar taşları
    wallc(y, "x", A + 17, -23, 23, 0, PT - 2, lambda k, l: DBG_)
    for fx in (-23, 22): wallc(y, "z", fx, A, A + 17, 0, PT - 2, lambda k, l: DBG_)


def courtyard(y):
    # ortada altın amblem halkası
    y.add("4150.dat", GOLD_, 0, -4, PT + 1)
    for (dx, dz, ry) in ((0, -2.5, 0), (0, 2.5, 0), (-2.5, 0, 90), (2.5, 0, 90)):
        y.add("87079.dat", DKRED_, dx, -4 + dz, PT + 1, ry)
    # taş fenerler
    for (gx, gz) in ((-16, -28), (16, -28), (-16, 22), (16, 22)):
        y.add("3941.dat", LBG_, gx, gz, PT + 3); y.add("3941.dat", LBG_, gx, gz, PT + 6)
        y.add("3022.dat", DBG_, gx, gz, PT + 7); y.add("3941.dat", 46, gx, gz, PT + 10); y.add("3022.dat", BLACK_, gx, gz, PT + 11)
        y.add("3688.dat", 9012, gx, gz, PT + 17)
        y.light(gx, gz, PT + 9, (1.0, 0.78, 0.45), 0.8)
        y.col_box(gx - 1, gz - 1, PT, gx + 1, gz + 1, PT + 17)
    # antrenman kuklaları
    for (gx, gz) in ((-26, 0), (26, 0), (-26, 6), (26, 6)):
        y.add("2453b.dat", DBROWN, gx, gz, PT + 15); y.add("3062b.dat", TAN_, gx, gz, PT + 18)
        y.add("3623.dat", DBROWN, gx, gz, PT + 11); y.add("3623.dat", DBROWN, gx, gz, PT + 8, 90)
        y.col_box(gx - 1, gz - 1, PT, gx + 1, gz + 1, PT + 18)
    # sakura ağaçları (doğal öğe: kütük gövde + pembe taç)
    for (gx, gz) in ((-32, 28), (33, -26)):
        for i in range(5): y.add("3062b.dat", RBROWN, gx, gz, PT + 3 * (i + 1))
        for (ox, oz, oy, r) in ((0, 0, 0, 62), (2.5, 1, -10, 46), (-2.5, -1, -8, 48), (0.5, -2.5, 14, 40), (-1, 2.5, 12, 40)):
            y.blob(gx + ox, gz + oz, PT * 8 + 15 * 8 + 40 + oy, r, 9020 if (ox + oz) % 2 else 9021)
        y.col_box(gx - 1, gz - 1, PT, gx + 1, gz + 1, PT + 15)


LDCOL[9020] = (240, 150, 190)
LDCOL[9021] = (250, 185, 210)


def manastir2():
    y = Yapi("manastir")
    platform(y)
    for i in range(8):
        if i == 4: continue                  # arka kenarda ana salon
        g = gallery(gate=(i == 0))
        if i == 0: gate_house(g)
        y.merge(g, rot_y(i * 45))
    main_hall(y)
    courtyard(y)
    return y
