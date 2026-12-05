# Küçük LEGO yapıları (özgün): tori kapısı, taş fener, pazar tezgâhı, çit, kuyu. lego_build.py ve koy_evi.py renkleriyle.
# lego_build.py'den sonra exec edilir.
RED, DRED, BLACK, LBG, DBG, TYEL, TAN, DTAN, RBROWN, WHITE, GOLD = 4, 320, 0, 71, 72, 46, 19, 28, 70, 15, 297
PL = {1: "3024.dat", 2: "3023.dat", 3: "3623.dat", 4: "3710.dat", 6: "3666.dat", 8: "3460.dat"}
BR = {1: "3005.dat", 2: "3004.dat", 3: "3622.dat", 4: "3010.dat", 6: "3009.dat", 8: "3008.dat"}

def kiris(y, x0, x1, gz, top, color, files=PL):
    """x0..x1 (stud hücreleri) boyunca 1 genişlik sıra; gz satır merkezi"""
    x = x0
    while x < x1:
        for L in (8, 6, 4, 3, 2, 1):
            if x + L <= x1:
                y.add(files[L], color, x + L / 2.0, gz, top); x += L; break

def tori():
    """kırmızı tori kapısı: 2x2 yuvarlak sütunlar, nuki (alt kiriş), kasagi (siyah kıvrık üst kiriş). ~5 m genişlik iç açıklık"""
    y = Yapi("tori")
    for sx in (-7, 7):
        y.add("3003.dat", DBG, sx, 0, 3)                        # taş kaide
        y.add("3003.dat", DBG, sx, 0, 6)
        for L in range(9, 52, 3): y.add("3941.dat", RED, sx, 0, L)
        y.col_box(sx - 1, -1, 0, sx + 1, 1, 51)
    for gz in (-0.5, 0.5):
        kiris(y, -9, 10, gz, 40, RED, BR)                       # nuki
        kiris(y, -11, 12, gz, 52, RED, BR)                      # üst kiriş
        kiris(y, -12, 13, gz, 53, BLACK)                        # kasagi
        kiris(y, -12, 13, gz, 54, BLACK)
    for sx, ry in ((-12.5, 90), (12.5, 270)):                   # kıvrık uçlar
        y.add("3040.dat", BLACK, sx + (-0.5 if sx < 0 else 0.5), 0, 57, ry)
    y.add("3068b.dat", GOLD, 0, 0, 44)                          # ortada levha
    y.add("3068b.dat", GOLD, 0, 0, 47)
    y.add("3003.dat", BLACK, 0, 0, 49)
    return y

def tas_fener(isik=True):
    """taş fener (tōrō): kaide, sütun, ışık kutusu (sarı saydam), çatı"""
    y = Yapi("tas_fener")
    y.add("3003.dat", DBG, 0, 0, 3)
    y.add("3022.dat", LBG, 0, 0, 4)
    for L in (7, 10): y.add("3062b.dat", LBG, 0, 0, L) if False else y.add("3941.dat", LBG, 0, 0, L)
    y.add("3022.dat", LBG, 0, 0, 11)
    for dx, dz in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)):
        y.add("3005.dat", TYEL if (dx + dz) % 2 else LBG, dx, dz, 14)
    y.add("3022.dat", DBG, 0, 0, 15)
    y.add("3043.dat", DBG, 0, 0, 18) if False else y.add("3039.dat", DBG, 0, 0, 18)
    y.add("3062b.dat", DBG, 0, 0, 21) if False else None
    y.col_box(-1, -1, 0, 1, 1, 18)
    if isik: y.light(0, 0, 13, (1.0, 0.72, 0.36), 0.6)
    return y

def tezgah(cati=RED):
    """pazar tezgâhı: ahşap masa, 4 direk, çizgili tente, üstünde kutular"""
    y = Yapi("tezgah")
    for gx in range(-3, 3, 2):
        y.add("3022.dat", RBROWN, gx + 1, 0.5, 10); y.add("3022.dat", RBROWN, gx + 1, -1.5, 10)
    for sx, sz in ((-2.5, -1.5), (2.5, -1.5), (-2.5, 1.5), (2.5, 1.5)):
        for L in range(3, 25, 3): y.add("3005.dat", RBROWN, sx, sz, L)
    for gz, c in ((-2, cati), (-1, WHITE), (0, cati), (1, WHITE), (2, cati)):
        kiris(y, -4, 4, gz, 26 + (2 - abs(gz)), c)
    for gx, c in ((-2, 25), (0, 2), (2, 14)):                   # meyve/mal kutuları
        y.add("3003.dat", DTAN, gx, -0.5, 13); y.add("3024.dat", c, gx - 0.5, -1, 14); y.add("3024.dat", c, gx + 0.5, 0, 14)
    y.col_box(-3, -2, 0, 3, 2, 12)
    y.light(0, 0, 24, (1.0, 0.7, 0.4), 0.4)
    return y

def cit(L=8):
    """ahşap çit parçası: direkler + iki yatay kiriş"""
    y = Yapi("cit")
    for gx in range(0, L + 1, 4):
        for k in range(3, 16, 3): y.add("3005.dat", RBROWN, gx + 0.5 - L / 2, 0, k)
    kiris(y, -L / 2, L / 2 + 1, 0, 10, DTAN); kiris(y, -L / 2, L / 2 + 1, 0, 14, DTAN)
    y.col_box(-L / 2, -0.5, 0, L / 2 + 1, 0.5, 15)
    return y

def kuyu():
    """taş kuyu + ahşap çatı"""
    y = Yapi("kuyu")
    stone = lambda k, l: (DBG if (k * 7 + l) % 4 == 0 else LBG)
    for f in (-3, 2):
        wallc(y, "x", f, -3, 3, 0, 6, stone, files=MASON, brick_len=(2, 1))
        wallc(y, "z", f, -2, 2, 0, 6, stone, files=MASON, brick_len=(2, 1))
    for sx in (-3, 2):
        for L in range(9, 31, 3): y.add("3005.dat", RBROWN, sx + 0.5, -0.5, L)
    kiris(y, -3, 3, -0.5, 31, RBROWN)
    for gz, ry in ((-2, 0), (1, 180)):
        kiris(y, -4, 4, gz - 0.5 if gz < 0 else gz + 0.5, 33, 9003 if 9003 in LDCOL else RED)
    y.col_box(-3, -3, 0, 3, 3, 6)
    return y
