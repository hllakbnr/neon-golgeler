# LEGO baskı tarzı (düz renk + net kontur): Tuval'in kumaş/gölge efektlerini kapatır, çıktıyı az renge indirger ve sınırlara kontur çizer.
import numpy as np
from scipy import ndimage
def duz_mod(T):
    T.fabric = lambda self, *a, **k: None
    T.knit = lambda self, *a, **k: None
    T.shade_x = lambda self, *a, **k: None
    T.shade_y = lambda self, *a, **k: None
def duzle(rgba, k=8, line=(0.10, 0.10, 0.11), lw=2, seed=0, keep_bright=True, blur=2.5, mf=9):
    """rgba: HxWx4 (0..1). k-ortalama ile k renge indirger, renk bölgeleri arasına koyu kontur çizer."""
    img = rgba[..., :3].copy(); H, W, _ = img.shape
    sm = ndimage.gaussian_filter(ndimage.median_filter(img, size=(5, 5, 1)), sigma=(blur, blur, 0))
    X = sm.reshape(-1, 3); rng = np.random.default_rng(seed)
    sub = X[rng.choice(len(X), min(20000, len(X)), replace=False)]
    C = sub[rng.choice(len(sub), k, replace=False)]
    for _ in range(12):
        d = ((sub[:, None, :] - C[None]) ** 2).sum(-1); lab = d.argmin(1)
        for j in range(k):
            m = lab == j
            if m.any(): C[j] = sub[m].mean(0)
    lab = np.empty(len(X), np.int32)
    for i in range(0, len(X), 200000):
        lab[i:i + 200000] = ((X[i:i + 200000, None, :] - C[None]) ** 2).sum(-1).argmin(1)
    lab = lab.reshape(H, W)
    lab = ndimage.median_filter(lab, size=mf)
    # küçük adacıkları komşu renge kat
    for j in range(k):
        cc, nc = ndimage.label(lab == j)
        if nc == 0: continue
        sizes = ndimage.sum(np.ones_like(cc), cc, range(1, nc + 1))
        small = np.isin(cc, np.nonzero(sizes < (H * W) * 0.0004)[0] + 1)
        if small.any():
            grown = ndimage.grey_dilation(np.where(small, -1, lab), size=7)
            lab = np.where(small, grown, lab)
    out = C[lab]
    edge = np.zeros((H, W), bool)
    edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]; edge[1:, :] |= lab[1:, :] != lab[:-1, :]
    # açık renk ile koyu arasındaki sınırlar çizgi olur; çok benzer tonlar arasında çizgi olmasın
    lum = out @ np.array([0.3, 0.59, 0.11])
    gl = np.maximum(np.abs(np.diff(lum, axis=1, prepend=lum[:, :1])), np.abs(np.diff(lum, axis=0, prepend=lum[:1, :])))
    edge &= gl > 0.06
    if lw > 1: edge = ndimage.binary_dilation(edge, iterations=lw - 1)
    out[edge] = line
    res = rgba.copy(); res[..., :3] = out
    return res
