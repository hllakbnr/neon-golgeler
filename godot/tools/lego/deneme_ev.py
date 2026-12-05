# Hattı sınamak için küçük ev (8x6 stud, kapı, 2 pencere, beşik çatı). lego_build.py'den sonra exec edilir.
RED, WHITE, TAN, DKGRAY, BROWN = 4, 15, 19, 72, 70


def deneme_ev():
    y = Yapi("deneme_ev")
    y.add("3036.dat", DKGRAY, 4, 3, 1)                         # 8x6 taban plakası
    y.col_box(0, 0, 0, 8, 6, 1)
    # ön duvar (z=0): ortada kapı
    y.wall("x", 0, 0, 8, 1, 19, WHITE, gaps=[(2, 6, 1, 19)])
    y.add("60596.dat", BROWN, 4, 0.5, 19)
    y.add("60623.dat", RED, 2.4, 0.5, 19 - 0.5)
    # arka duvar (z=5): iki pencere
    y.wall("x", 5, 0, 8, 1, 19, WHITE, gaps=[(1, 3, 7, 13), (5, 7, 7, 13)])
    for wx in (2, 6):
        y.add("60592.dat", BROWN, wx, 5.5, 13); y.add("60601.dat", 47, wx, 5.5, 13)
    # yan duvarlar
    y.wall("z", 0, 1, 5, 1, 19, WHITE)
    y.wall("z", 7, 1, 5, 1, 19, WHITE)
    for (x0, z0, x1, z1) in ((0, 0, 8, 1), (0, 5, 8, 6), (0, 1, 1, 5), (7, 1, 8, 5)):
        if z0 == 0 and z1 == 1:
            y.col_box(0, 0, 1, 2, 1, 19); y.col_box(6, 0, 1, 8, 1, 19); y.col_box(2, 0, 16, 6, 1, 19)
        else:
            y.col_box(x0, z0, 1, x1, z1, 19)
    # alın üçgenleri (yan duvarların üstü)
    for k in range(2):
        for fx in (0, 7):
            y.wall("z", fx, 1 + k, 5 - k, 19 + 3 * k, 22 + 3 * k, WHITE)
    # beşik çatı: 3037 (2x4) + uçta 3039 (2x2); -1..9 x boyunca
    for k in range(3):
        top = 19 + 3 * (k + 1)
        for (xc, part) in ((1, "3037.dat"), (5, "3037.dat"), (8, "3039.dat")):
            y.add(part, RED, xc, k + 0.5, top, 0)      # ön yüz (-z'ye bakar)
            y.add(part, RED, xc, 5.5 - k, top, 180)    # arka yüz
    for (xc, part) in ((1, "3041.dat"), (5, "3041.dat")):
        y.add(part, RED, xc, 3, 19 + 12, 0)
    y.add("3043.dat", RED, 8, 3, 19 + 12, 0)
    y.col_box(-1, -1, 19, 9, 7, 31)
    y.light(4, -0.6, 17, (1.0, 0.75, 0.4), 1.0)
    return y
