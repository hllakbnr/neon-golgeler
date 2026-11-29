#!/usr/bin/env python3
"""make_world.py çıktısının sınamaları. Kullanım: python3 tools/test_world_data.py [data klasörü]"""
import json, math, os, sys
import numpy as np

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'data')
meta = json.load(open(os.path.join(D, 'world.json')))
W, H, STEP = int(meta['w']), int(meta['h']), float(meta['step'])
h = np.fromfile(os.path.join(D, 'world_h.bin'), np.float32)


def test_resolution_is_4m():
    assert STEP == 4.0 and (W, H) == (2501, 2801), (STEP, W, H)
    assert h.size == W * H


def test_highest_peak_range():
    assert 850 <= h.max() <= 1300, h.max()


def test_steep_slopes_have_detail():
    g = h.reshape(H, W)
    gy, gx = np.gradient(g, STEP)
    steep = np.degrees(np.arctan(np.hypot(gx, gy))) > 35
    # 4 m komşu farkın, çevresinin düzgün eğiminden sapması (yerel pürüz)
    lap = np.abs(g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:])
    rough = lap[steep[1:-1, 1:-1]]
    assert steep.sum() > 20000, steep.sum()
    assert np.median(rough) > 0.6, np.median(rough)


def test_city_stays_flat():
    g = h.reshape(H, W)
    i0, i1 = int((-400 - meta['x0']) / STEP), int((400 - meta['x0']) / STEP)
    j0, j1 = int((-300 - meta['z0']) / STEP), int((300 - meta['z0']) / STEP)
    assert g[j0:j1, i0:i1].std() < 0.05, g[j0:j1, i0:i1].std()


GT = ['cimen', 'orman', 'toprak', 'col', 'kumsal', 'kar', 'kizil', 'catlak', 'cakil', 'volkan', 'altin', 'kaya']


def _ground():
    gw, gh = int(meta['gw']), int(meta['gh'])
    g = np.fromfile(os.path.join(D, 'world_g.bin'), np.uint8).reshape(3, gh, gw, 4)
    return np.concatenate([g[0], g[1], g[2]], -1), gw, gh   # (gh, gw, 12)


def _at(g, gw, gh, x, z):
    i = int((x - meta['x0']) / (STEP * 2))
    j = int((z - meta['z0']) / (STEP * 2))
    return g[j, i]


def test_ground_types_file():
    assert meta.get('ground_types') == GT, meta.get('ground_types')
    g, gw, gh = _ground()
    s = g.astype(int).sum(-1)
    land = h.reshape(H, W)[::2, ::2][:gh, :gw] > 0.5
    assert np.abs(s[land] - 255).max() <= 6, np.abs(s[land] - 255).max()


def test_ground_types_follow_biomes():
    g, gw, gh = _ground()
    assert np.argmax(_at(g, gw, gh, 2900, -900)) == GT.index('col')       # Kum Denizi
    assert np.argmax(_at(g, gw, gh, 2050, -2300)) == GT.index('kizil')    # Kızıl Kanyon
    hh = h.reshape(H, W)
    j, i = np.unravel_index(np.argmax(hh), hh.shape)
    top = g[min(j // 2, gh - 1), min(i // 2, gw - 1)]
    assert np.argmax(top) in (GT.index('kar'), GT.index('kaya')), top


TREE_H = {'cam': (16, 30), 'yuvarlak': (10, 18), 'hus': (12, 22), 'palmiye': (9, 15), 'kaktus': (3, 6), 'kuru': (2, 4),
          'sakura': (6, 10), 'akcaagac': (10, 16), 'kizil': (8, 14), 'olu': (6, 12)}


def _trees():
    return np.fromfile(os.path.join(D, 'trees.bin'), dtype=[('x', '<f4'), ('y', '<f4'), ('z', '<f4'), ('s', '<f4'), ('k', 'u1')])


def test_tree_count_and_heights():
    t = _trees()
    assert 60000 <= len(t) <= 160000, len(t)
    kinds = meta['tree_kinds']
    for i, k in enumerate(kinds):
        s = t['s'][t['k'] == i]
        if len(s):
            lo, hi = TREE_H[k]
            assert s.min() >= lo - 0.01 and s.max() <= hi + 0.01, (k, s.min(), s.max())


def test_trees_avoid_roads_city_water_cliffs():
    t = _trees()[::max(1, len(_trees()) // 5000)]
    g = h.reshape(H, W)
    i = ((t['x'] - meta['x0']) / STEP).astype(int)
    j = ((t['z'] - meta['z0']) / STEP).astype(int)
    assert (g[j, i] > 0.5).all()
    gz, gx = np.gradient(g, STEP)
    assert (np.hypot(gx, gz)[j, i] <= 0.75).all(), np.hypot(gx, gz)[j, i].max()
    assert not ((np.abs(t['x']) < 566) & (np.abs(t['z']) < 406)).any()
    pts = np.array([[p[0], p[2]] for r in meta['roads'] for p in r['pts']])
    for x, z in zip(t['x'], t['z']):
        d = np.min(np.hypot(pts[:, 0] - x, pts[:, 1] - z))
        assert d > 5.5, (x, z, d)



# ------------------------------------------------------------------ adım 3: manastır kulesi, merdiven, pirinç terasları, Eski Şehir
def _grid():
    return h.reshape(H, W)


def _hn(x, z):
    """en yakın ızgara noktasındaki yükseklik"""
    return float(_grid()[int(round((z - meta['z0']) / STEP)), int(round((x - meta['x0']) / STEP))])


def _hb(x, z):
    """çift doğrusal örnek (oyuncunun bastığı yüzey)"""
    g = _grid()
    fx, fz = (x - meta['x0']) / STEP, (z - meta['z0']) / STEP
    i, j = int(fx), int(fz)
    u, v = fx - i, fz - j
    return float(g[j, i] * (1 - u) * (1 - v) + g[j, i + 1] * u * (1 - v) + g[j + 1, i] * (1 - u) * v + g[j + 1, i + 1] * u * v)


def _disc(x, z, r0, r1=None):
    g = _grid()
    xs = meta['x0'] + np.arange(W) * STEP
    zs = meta['z0'] + np.arange(H) * STEP
    i0, i1 = np.searchsorted(xs, x - (r1 or r0) - 8), np.searchsorted(xs, x + (r1 or r0) + 8)
    j0, j1 = np.searchsorted(zs, z - (r1 or r0) - 8), np.searchsorted(zs, z + (r1 or r0) + 8)
    XX, ZZ = np.meshgrid(xs[i0:i1], zs[j0:j1])
    d = np.hypot(XX - x, ZZ - z)
    sel = d <= r0 if r1 is None else (d >= r0) & (d <= r1)
    return g[j0:j1, i0:i1][sel]


def test_monastery_pillar():
    mx, my, mz = meta['monastery']
    assert (mx, mz) == (3550.0, 2550.0), (mx, mz)
    base = meta['mon_base']
    top = _hn(mx, mz)
    assert 380 <= top - base <= 460, (top, base)
    assert abs(my - top) < 0.5, (my, top)
    assert _disc(mx, mz, 35).std() < 0.3, _disc(mx, mz, 35).std()
    # kule tek başına yükselir: eteğinin ötesi alçak
    assert np.median(_disc(mx, mz, 330, 430)) < base + 60, np.median(_disc(mx, mz, 330, 430))


def test_monastery_twin_peak():
    mx, my, mz = meta['monastery']
    tx, ty, tz = meta['mon_twin']
    assert 150 <= math.hypot(tx - mx, tz - mz) <= 200
    assert 25 <= my - ty <= 50, (my, ty)
    assert abs(_hn(tx, tz) - ty) < 0.5, (_hn(tx, tz), ty)
    # iki kule arasında derin boşluk (köprü buradan geçecek)
    seg = [_hn(mx + (tx - mx) * f, mz + (tz - mz) * f) for f in np.linspace(0.3, 0.75, 20)]
    assert min(seg) < ty - 100, (min(seg), ty)


def test_stair_path():
    mx, my, mz = meta['monastery']
    sp = np.array(meta['stair_path'], float)
    assert len(sp) > 100
    dxz = np.hypot(np.diff(sp[:, 0]), np.diff(sp[:, 2]))
    dy = np.diff(sp[:, 1])
    assert dxz.min() > 0.2 and dxz.max() <= 6.0, (dxz.min(), dxz.max())
    grade = np.abs(dy) / dxz
    assert grade.max() <= 0.65, grade.max()
    assert (dy >= -0.01).all()               # hep yukarı
    assert abs(sp[0, 1] - meta['mon_base']) < 2.0, (sp[0, 1], meta['mon_base'])
    assert abs(sp[-1, 1] - my) < 1.0, (sp[-1, 1], my)
    assert math.hypot(sp[-1, 0] - mx, sp[-1, 2] - mz) <= 46
    # sahanlıklar: en çok 30 m yükselişte bir düz kesim
    flat = grade < 0.02
    ys = sp[1:, 1][flat]
    marks = np.concatenate([[sp[0, 1]], ys, [sp[-1, 1]]])
    assert np.diff(marks).max() <= 30.0, np.diff(marks).max()
    # yol kayaya oyulmuş bir sahanlıkta: arazi merdivenin hemen altında
    err = np.array([abs(_hb(x, z) - y) for x, y, z in sp[::3]])
    assert np.mean(err < 1.0) > 0.95, np.mean(err < 1.0)


def _paddies():
    import base64
    p = meta['paddies']
    m = np.frombuffer(base64.b64decode(p['mask']), np.uint8).reshape(p['h'], p['w'])
    return p, m


def test_rice_terraces_flat():
    p, m = _paddies()
    assert p['step'] == STEP
    g = _grid()
    i0 = int(round((p['x0'] - meta['x0']) / STEP))
    j0 = int(round((p['z0'] - meta['z0']) / STEP))
    jj, ii = np.nonzero(m)
    assert len(jj) >= 2000, len(jj)
    c = np.stack([g[j0 + jj, i0 + ii], g[j0 + jj, i0 + ii + 1], g[j0 + jj + 1, i0 + ii], g[j0 + jj + 1, i0 + ii + 1]])
    spread = c.max(0) - c.min(0)
    assert spread.max() < 0.05, spread.max()       # her su gözü düz
    levels = np.unique(np.round(c[0], 1))
    assert len(levels) >= 6, levels                # basamak basamak
    assert c[0].min() >= 2.0, c[0].min()           # deniz/kıyı değil
    # düzgün basamak alanı u: geçerli düğümde basamak yüksekliği = floor(u) × 2.5; her su gözünün dört köşesi geçerli
    import base64
    u = np.frombuffer(base64.b64decode(p['u']), '<u2').reshape(p['h'] + 1, p['w'] + 1)
    ok = u != 65535
    hn = g[j0:j0 + p['h'] + 1, i0:i0 + p['w'] + 1]
    assert np.abs(hn[ok] - np.floor(u[ok] / 1000.0) * p['band']).max() < 0.01
    assert ok[jj, ii].all() and ok[jj + 1, ii + 1].all() and ok[jj, ii + 1].all() and ok[jj + 1, ii].all()


def test_old_town_pad_flat():
    # Eski Şehir: Huş Deresi sokağın ortasından dümdüz, taş duvarlı bir kanal olarak geçer; kanal dışı düz
    o = meta['old_town']
    (x, y, z), (sl, sw), yaw = o['pos'], o['size'], o['yaw']
    g = _grid()
    xs = meta['x0'] + np.arange(W) * STEP
    zs = meta['z0'] + np.arange(H) * STEP
    i0, i1 = np.searchsorted(xs, x - 200), np.searchsorted(xs, x + 200)
    j0, j1 = np.searchsorted(zs, z - 200), np.searchsorted(zs, z + 200)
    XX, ZZ = np.meshgrid(xs[i0:i1], zs[j0:j1])
    ax, az = math.cos(yaw), math.sin(yaw)
    u = (XX - x) * ax + (ZZ - z) * az
    v = -(XX - x) * az + (ZZ - z) * ax
    inside = (np.abs(u) < sl / 2 - 10) & (np.abs(v) < sw / 2 - 10)
    cw = o['canal_w']
    a = g[j0:j1, i0:i1][inside & (np.abs(v) > cw / 2 + 10)]
    assert a.size > 900 and a.std() < 0.05 and abs(a.mean() - y) < 0.1, (a.size, a.std(), a.mean(), y)
    # kanal: eksen boyunca, suyun altında oyulmuş
    riv = [r for r in meta['rivers'] if r['name'] == 'Huş Deresi'][0]
    rp = np.array([[p_[0], p_[2], p_[1]] for p_ in riv['pts']])
    ru = (rp[:, 0] - x) * ax + (rp[:, 1] - z) * az
    rv = -(rp[:, 0] - x) * az + (rp[:, 1] - z) * ax
    on = np.abs(ru) < sl / 2 - 10
    assert on.sum() >= 10 and np.abs(rv[on]).max() < 0.5, np.abs(rv[on]).max()
    assert rp[on, 2].max() < y - 0.8, (rp[on, 2].max(), y)          # su sokağın altında akar
    bed = g[j0:j1, i0:i1][inside & (np.abs(v) < cw / 2 - 2)]
    assert bed.size > 50 and bed.max() < rp[on, 2].min() - 0.5, (bed.max(), rp[on, 2].min())


for name, fn in list(globals().items()):
    if name.startswith('test_'):
        fn()
        print('GEÇTİ', name)
print('dünya verisi sınamaları tamam')
