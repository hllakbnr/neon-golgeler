# Manastır kırmızı kemer köprüsü (LEGO): kahverengi karo güverte, kırmızı kenar kirişleri, basamaklı tuğla kemer kaburgaları,
# kemerden güverteye yuvarlak tuğla dikmeler, korkuluk, iki uçta torii ve fenerler.
# lego_build.py'den sonra exec edilir. Yerel: köprü +x boyunca (0..L stud), genişlik z (-W/2..W/2).
# layer 0 = kemer ayaklarının altı; güverte üstü DECK plaka.
RED, DRED, RBROWN, DBROWN, BLACK, LBG, DBG, GOLD, TYEL = 4, 320, 70, 308, 0, 71, 72, 297, 46
P8 = {8: "3460.dat", 6: "3666.dat", 4: "3710.dat", 2: "3023.dat", 1: "3024.dat"}
T8 = {8: "4162.dat", 6: "6636.dat", 4: "2431.dat", 2: "3069b.dat", 1: "3070b.dat"}
B8 = {8: "3008.dat", 6: "3009.dat", 4: "3010.dat", 3: "3622.dat", 2: "3004.dat", 1: "3005.dat"}


def _x_sira(y, files, z, x0, x1, top, color_fn, start=8):
    """z hücresinde x0..x1 boyunca 1xN parçalar (ry=0: uzunluk x'te)"""
    x = x0; k = 0
    while x < x1:
        n = start if k else (start // 2 if z % 2 else start)
        while n > x1 - x or n not in files:
            n = {8: 6, 6: 4, 4: 3 if 3 in files else 2, 3: 2, 2: 1}[n]
        y.add(files[n], color_fn(k), x + n / 2.0, z + 0.5, top, 0)
        x += n; k += 1


def kopru_lego(name="LKopru", L=184, W=16, DECK=160, SAG=128):
    y = Yapi(name)
    z0, z1 = -W // 2, W // 2
    c = L / 2.0; half = L / 2.0
    # güverte: alt plaka + üst karo (tahta)
    for z in range(z0, z1):
        _x_sira(y, P8, z, 0, L, DECK - 1, lambda k: DBROWN)
        _x_sira(y, T8, z, 0, L, DECK, lambda k, z=z: (DBROWN if (k + z) % 4 == 0 else RBROWN))
    y.col_box(0, z0, DECK - 2, L, z1, DECK)
    # kenar kirişleri: güvertenin altında kırmızı 1x8 tuğla sırası (iki sıra)
    for z in (z0, z1 - 1):
        _x_sira(y, B8, z, 0, L, DECK - 2, lambda k: RED)
        _x_sira(y, B8, z, 0, L, DECK - 5, lambda k: DRED)
    # kemer kaburgaları: 2 stud aralıklı sütunlar, kalınlık 2 tuğla, parabol
    def arch_top(xm):
        u = (xm - c) / half
        return int(round((DECK - 6 - SAG * u * u) / 3.0)) * 3
    for zr in (z0 + 1, z1 - 2):
        for i in range(0, L, 2):
            t = arch_top(i + 1)
            # komşu sütunlarla boşluk kalmasın: alt uç, komşuların üstünden 2 tuğla aşağıya iner
            low = min(t, arch_top(max(i - 1, 0)), arch_top(min(i + 3, L))) - 6
            k = 0; l = t
            while l > low:
                y.add("3004.dat", RED if k == 0 else DRED, i + 1, zr + 0.5, l, 0); l -= 3; k += 1
    # dikmeler: kemerden kenar kirişine kadar 1x1 yuvarlak tuğla yığını (her 12 stud)
    for i in range(6, L - 5, 12):
        t = arch_top(i)
        for zr in (z0 + 1, z1 - 2):
            l = t + 3
            while l <= DECK - 5:
                y.add("3062b.dat", RED, i + 0.5, zr + 0.5, l); l += 3
        # enine bağ kirişi (kemer üstü)
        _z = z0 + 1
        while _z < z1 - 1:
            n = 8 if z1 - 1 - _z >= 8 else (6 if z1 - 1 - _z >= 6 else 4)
            y.add(P8[n], DRED, i + 0.5, _z + n / 2.0, t + 1, 90); _z += n
    # korkuluk: her 4 studda 1x1 yuvarlak direk (3 tuğla), üstte 1x8 plaka tırabzan, ortada karo
    for z in (z0, z1 - 1):
        for i in range(0, L + 1, 4):
            xi = min(i, L - 1) + 0.5
            for k in range(3):
                y.add("3062b.dat", RED, xi, z + 0.5, DECK + 3 * (k + 1))
        _x_sira(y, P8, z, 0, L, DECK + 10, lambda k: RED)
        _x_sira(y, T8, z, 0, L, DECK + 11, lambda k: DRED)
        y.col_box(0, z, DECK, L, z + 1, DECK + 11)
    # uçlarda torii: 2x2 yuvarlak tuğla direkler, kırmızı alt kiriş, siyah üst kiriş (uçlar kalkık)
    for xt in (2, L - 2):
        for zt in (z0 - 1, z1 + 1):
            l = DECK
            while l < DECK + 66:
                y.add("3941.dat", RED, xt, zt, l + 3); l += 3
        z = z0 - 3
        while z < z1 + 3:
            n = 8 if z1 + 3 - z >= 8 else (6 if z1 + 3 - z >= 6 else 4)
            y.add(B8[n], RED, xt, z + n / 2.0, DECK + 57, 90)
            y.add(P8[n], BLACK, xt, z + n / 2.0, DECK + 70, 90)
            y.add(B8[n], BLACK, xt, z + n / 2.0, DECK + 69, 90)
            z += n
        for zz, ry in ((z0 - 4, 90), (z1 + 3, 270)):
            y.add("3040b.dat", BLACK, xt, zz + 0.5, DECK + 72, ry)
        y.add("3005.dat", GOLD, xt, 0, DECK + 63)
    # fenerler: köprü uçlarında taş ayak + sarı ışık
    for xt in (6, L - 6):
        for zt in (z0 - 1, z1):
            for l in (DECK + 3, DECK + 6):
                y.add("3005.dat", LBG, xt + 0.5, zt + 0.5, l)
            y.add("3062b.dat", TYEL, xt + 0.5, zt + 0.5, DECK + 9)
            y.add("4073.dat", DBG, xt + 0.5, zt + 0.5, DECK + 10)
            y.light(xt + 0.5, zt + 0.5, DECK + 8, (1.0, 0.7, 0.35), 1.2)
    return y
