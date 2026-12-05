# Teaser görsellerine başlık yazıları (Shinobi yazı tipi): isim altın, unvan buz mavisi, logo sağ üstte
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

def yazi(img, text, xy, size, ust, alt, kontur, font, kalin=6, golge=True, anchor="la"):
    F = ImageFont.truetype(font, size)
    W, H = img.size
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.text(xy, text, font=F, fill=255, anchor=anchor)
    k = Image.new("L", (W, H), 0); dk = ImageDraw.Draw(k)
    dk.text(xy, text, font=F, fill=255, anchor=anchor, stroke_width=kalin, stroke_fill=255)
    bb = k.getbbox()
    if golge:
        s = k.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.65))
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(s.transform((W, H), Image.AFFINE, (1, 0, -6, 0, 1, -8)))
        img.alpha_composite(sh)
    kc = Image.new("RGBA", (W, H), kontur + (255,)); kc.putalpha(k); img.alpha_composite(kc)
    y0, y1 = bb[1], bb[3]
    t = np.clip((np.arange(H)[:, None] - y0) / max(1, y1 - y0), 0, 1)
    g = np.zeros((H, W, 4), np.uint8)
    for i in range(3): g[..., i] = (np.array(ust[i]) * (1 - t) + np.array(alt[i]) * t).astype(np.uint8)
    g[..., 3] = np.asarray(m)
    img.alpha_composite(Image.fromarray(g, "RGBA"))

def teaser(src, out, isim, unvan, font, grup=False):
    im = Image.open(src).convert("RGBA")
    W, H = im.size
    # hafif vinyet
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    v = np.clip((r - 0.75) * 0.55, 0, 0.45)
    vi = Image.fromarray((v * 255).astype(np.uint8)); dark = Image.new("RGBA", (W, H), (0, 0, 0, 255)); dark.putalpha(vi); im.alpha_composite(dark)
    GOLD = ((255, 222, 120), (226, 128, 28)); ICE = ((245, 252, 255), (128, 200, 240))
    if not grup:
        yazi(im, isim, (70, 20), 190, *GOLD, (70, 22, 12), font, kalin=8)
        yazi(im, unvan, (85, 225), 82, *ICE, (16, 26, 54), font, kalin=6)
        yazi(im, "NEON GÖLGELER", (W - 60, 30), 62, (255, 255, 255), (190, 225, 255), (16, 26, 54), font, kalin=5, anchor="ra")
    else:
        yazi(im, "NEON GÖLGELER", (W // 2, 30), 150, *GOLD, (70, 22, 12), font, kalin=8, anchor="ma")
        yazi(im, unvan, (W // 2, 200), 70, *ICE, (16, 26, 54), font, kalin=6, anchor="ma")
    im.convert("RGB").save(out, quality=95)

if __name__ == "__main__":
    teaser(*sys.argv[1:6], grup=(len(sys.argv) > 6))
