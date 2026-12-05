def trees(cx, cy, r, n, c1, c2, sz=7, seed=1):
    r_ = np.random.default_rng(seed)
    for _ in range(n):
        a = r_.random() * 6.283; k = math.sqrt(r_.random()) * r
        px, py = cx + math.cos(a) * k, cy + math.sin(a) * k; ix, iy = int(px), int(py)
        if not (0 <= ix < W and 0 <= iy < H) or not land[iy, ix] or h[iy, ix] > 1.0: continue
        s = sz * (0.7 + r_.random() * 0.6)
        d.ellipse((px - s + 2, py - s + 3, px + s + 2, py + s + 3), fill=(0, 0, 0, 60))
        d.ellipse((px - s, py - s, px + s, py + s), fill=c1); d.ellipse((px - s * 0.6, py - s * 0.8, px + s * 0.2, py - s * 0.1), fill=c2)


def city(px, py):
    r_ = np.random.default_rng(11)
    for i in range(70):
        a = r_.random() * 6.283; k = math.sqrt(r_.random()) * 70
        bx, by = px + math.cos(a) * k, py + math.sin(a) * k * 0.8; w = 6 + r_.random() * 10; hh = 10 + r_.random() * 48 * (1 - k / 80)
        d.rectangle((bx - w / 2 + 3, by - hh + 3, bx + w / 2 + 3, by + 3), fill=(0, 0, 0, 60))
        d.rectangle((bx - w / 2, by - hh, bx + w / 2, by), fill=(int(200 + r_.random() * 40), int(200 + r_.random() * 40), 230, 255), outline=(60, 70, 90, 255))
        d.rectangle((bx - w / 2, by - hh, bx + w / 2, by - hh + 3), fill=(255, 80, 160, 255) if r_.random() < 0.3 else (70, 220, 255, 255))


def pagoda(px, py, c=(200, 40, 40), roof=(40, 40, 50), n=3, s=1.0):
    for i in range(n):
        w = (34 - i * 8) * s; y0 = py - i * 16 * s
        d.rectangle((px - w * 0.35, y0 - 12 * s, px + w * 0.35, y0), fill=c + (255,))
        d.polygon([(px - w * 0.7, y0 - 10 * s), (px + w * 0.7, y0 - 10 * s), (px, y0 - 22 * s)], fill=roof + (255,))


def houses(px, py, n=6, roofc=(60, 170, 180), seed=3, wall=(170, 110, 70)):
    r_ = np.random.default_rng(seed)
    for i in range(n):
        bx, by = px + (r_.random() - 0.5) * 60, py + (r_.random() - 0.5) * 40
        d.rectangle((bx - 8, by - 8, bx + 8, by + 4), fill=wall + (255,), outline=(80, 50, 30, 255))
        d.polygon([(bx - 11, by - 7), (bx + 11, by - 7), (bx, by - 17)], fill=roofc + (255,))


def volcano(px, py):
    d.polygon([(px - 40, py + 15), (px + 40, py + 15), (px + 10, py - 30), (px - 10, py - 30)], fill=(90, 70, 70, 255))
    d.polygon([(px - 10, py - 30), (px + 10, py - 30), (px + 4, py - 5), (px - 4, py - 10)], fill=(255, 100, 30, 255))


def torii(px, py, c=(220, 50, 40)):
    d.rectangle((px - 14, py - 24, px - 10, py), fill=c + (255,)); d.rectangle((px + 10, py - 24, px + 14, py), fill=c + (255,))
    d.rectangle((px - 19, py - 26, px + 19, py - 22), fill=(40, 30, 30, 255)); d.rectangle((px - 15, py - 18, px + 15, py - 15), fill=c + (255,))


def tower(px, py, c=(120, 120, 130), top=(60, 60, 70), glow=None):
    if glow: d.ellipse((px - 30, py - 70, px + 30, py - 10), fill=glow)
    d.rectangle((px - 8, py - 40, px + 8, py), fill=c + (255,), outline=(40, 40, 40, 255)); d.polygon([(px - 12, py - 40), (px + 12, py - 40), (px, py - 54)], fill=top + (255,))


def pyramid(px, py):
    d.polygon([(px - 34, py + 10), (px + 34, py + 10), (px, py - 34)], fill=(214, 170, 90, 255), outline=(120, 80, 40, 255))
    d.polygon([(px, py - 34), (px + 34, py + 10), (px + 8, py + 10)], fill=(180, 135, 70, 255))


def tomb(px, py):
    d.rectangle((px - 26, py - 14, px + 26, py + 8), fill=(150, 160, 175, 255), outline=(60, 60, 70, 255))
    d.polygon([(px - 32, py - 14), (px + 32, py - 14), (px, py - 36)], fill=(70, 80, 110, 255))
    d.rectangle((px - 6, py - 6, px + 6, py + 8), fill=(255, 220, 120, 255))


def falls(px, py):
    for k in range(3):
        d.rectangle((px - 20 + k * 16, py - 26, px - 12 + k * 16, py + 6), fill=(220, 245, 255, 230))
    d.ellipse((px - 28, py + 2, px + 28, py + 14), fill=(120, 220, 240, 220))


def islet(px, py, r, c=(110, 186, 72)):
    d.ellipse((px - r - 4, py - r * 0.7 - 4, px + r + 4, py + r * 0.7 + 4), fill=(235, 250, 252, 200))
    d.ellipse((px - r, py - r * 0.7, px + r, py + r * 0.7), fill=(240, 220, 160, 255))
    d.ellipse((px - r * 0.8, py - r * 0.55, px + r * 0.8, py + r * 0.5), fill=c + (255,))


