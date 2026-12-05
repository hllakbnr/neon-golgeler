# Taş kemerli köprü (özgün tasarım): taş ayaklar, üç yükseltilmiş kemer, ahşap güverte, kırmızı korkuluk ve fenerler.
# lego_build.py + koy_evi.py'den sonra exec edilir. Köprü x ekseni boyunca, genişlik z -3..3.
def kopru():
    y = Yapi("kopru")
    stone = lambda k, l: DBG if (k * 3 + l) % 7 == 0 else LBG
    DECK = 10
    # yan dayanaklar (masonry)
    for x0, x1 in ((-15, -9), (9, 15)):
        for fz in (-3, 2):
            wallc(y, "x", fz, x0, x1, 0, 9, stone, files=MASON, brick_len=(2, 1))
        for fx in (x0, x1 - 1):
            wallc(y, "z", fx, -2, 2, 0, 9, stone, files=MASON, brick_len=(2, 1))
        y.col_box(x0, -3, 0, x1, 3, DECK)
    # ara ayaklar
    for px in (-3, 2):
        for fz in (-3, 2):
            wallc(y, "x", fz, px, px + 1, 0, 6, stone, files=MASON, brick_len=(2, 1))
        wallc(y, "z", px, -2, 2, 0, 6, stone, files=MASON, brick_len=(2, 1))
        y.col_box(px, -3, 0, px + 1, 3, 6)
    # kemerler (1x6 yükseltilmiş kemer) her sırada
    for ax in (-6, 0, 6):
        for z in range(-3, 3):
            y.add("92950.dat", LBG, ax, z + 0.5, 9)
    # güverte: koyu bej 1x4 karolar (enine) + kenar kirişi
    for x in range(-15, 15):
        for z0 in (-3, 1):
            y.add("2431.dat" if z0 == -3 else "3069b.dat", DTAN if x % 3 else TAN, x + 0.5, z0 + (2 if z0 == -3 else 1), DECK, 90)
    y.col_box(-15, -3, 0, 15, 3, DECK)
    # basamaklar (iki uç): 1x6 tuğla + plaka yığını, üstü açık gri
    for sgn in (-1, 1):
        for i, top in enumerate((8, 6, 4, 2)):
            xs = sgn * (15 + i) + (0 if sgn > 0 else -1)
            l = 0
            while l + 3 <= top:
                y.add("3009.dat", LBG if (i + l) % 2 else DBG, xs + 0.5, 0, l + 3, 90); l += 3
            while l < top:
                y.add("3666.dat", LBG, xs + 0.5, 0, l + 1, 90); l += 1
            y.col_box(xs, -3, 0, xs + 1, 3, top)
    # korkuluk: yuvarlak direkler + üst tırabzan
    for fz in (-2.5, 2.5):
        for x in range(-14, 15, 3):
            y.add("3062b.dat", DRED, x + 0.5 if x < 14 else x - 0.5, fz, DECK + 3); y.add("3062b.dat", DRED, x + 0.5 if x < 14 else x - 0.5, fz, DECK + 6)
        for x in range(-14, 14, 4):
            y.add("3710.dat", DRED, x + 2, fz, DECK + 7)
        y.col_box(-15, fz - 0.5, DECK, 15, fz + 0.5, DECK + 7)
    # uç fenerleri
    for (x, fz) in ((-14.5, -2.5), (-14.5, 2.5), (14.5, -2.5), (14.5, 2.5)):
        y.add("3062b.dat", 36, x, fz, DECK + 9); y.add("6141.dat", GOLD, x, fz, DECK + 9.4)
        y.light(x, fz, DECK + 8, (1.0, 0.5, 0.3), 0.6)
    y.hide_studs(-16, -4, 16, 4, DECK - 1, DECK + 1)
    return y
