#!/usr/bin/env python3
"""make_world.py çıktısının sınamaları. Kullanım: python3 tools/test_world_data.py [data klasörü]"""
import json, os, sys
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


for name, fn in list(globals().items()):
    if name.startswith('test_'):
        fn()
        print('GEÇTİ', name)
print('dünya verisi sınamaları tamam')
