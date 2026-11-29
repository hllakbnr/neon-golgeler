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


for name, fn in list(globals().items()):
    if name.startswith('test_'):
        fn()
        print('GEÇTİ', name)
print('dünya verisi sınamaları tamam')
