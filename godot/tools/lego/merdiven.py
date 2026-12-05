# LEGO taş merdiven (manastır kayalığı): her basamak 2 plaka yükseklik, 1 stud derinlik.
# Altta 1xN plaka, üstte 1xN düz karo (stud görünmez, LEGO Fortnite taş basamak görünümü);
# iki yanda basamakla birlikte yükselen 3 tuğla yüksekliğinde örme taş korkuluk.
# lego_build.py'den sonra exec edilir. Yerel eksen: basamaklar +x yönünde çıkar, genişlik z'de ortalı.
LBG, DBG, TAN, DTAN, WHITE = 71, 72, 19, 28, 15
PLATES = {8: "3460.dat", 6: "3666.dat", 4: "3710.dat", 2: "3023.dat", 1: "3024.dat"}
TILES = {8: "4162.dat", 6: "6636.dat", 4: "2431.dat", 2: "3069b.dat", 1: "3070b.dat"}


def _sira(y, files, x, z0, z1, top, color_fn, offset):
    """x hücresinde z0..z1 arası 1xN parçalarla doldur (z boyunca); offset ile derzler basamaktan basamağa kayar"""
    segs = [8, 6] if offset % 2 == 0 else [6, 8]
    z = z0
    k = 0
    while z < z1:
        n = segs[k % len(segs)]
        while n > z1 - z:
            n = {8: 6, 6: 4, 4: 2, 2: 1}[n]
        y.add(files[n], color_fn(k), x + 0.5, z + n / 2.0, top, 90)
        z += n
        k += 1


def merdiven_lego(name, n, W=14, duvar=True):
    y = Yapi(name)
    z0, z1 = -W // 2, W // 2
    for i in range(n):
        top = 2 * (i + 1)
        _sira(y, PLATES, i, z0, z1, top - 1, lambda k: DBG, i)
        _sira(y, TILES, i, z0, z1, top, lambda k, i=i: (TAN if (i * 7 + k * 3) % 11 == 0 else LBG), i + 1)
        y.col_box(i, z0, 0, i + 1, z1, top)
    if duvar:
        for side in (z0 - 1, z1):
            for i in range(0, n, 2):
                base = 2 * (i + 1)
                for j, t in enumerate((base + 3, base, base - 3)):
                    c = DBG if (i // 2 + j) % 3 == 0 else LBG
                    y.add("98283.dat", c, i + 1, side + 0.5, t, 0)
            y.col_box(0, side, 0, n, side + 1, 2 * n + 3)
    return y
