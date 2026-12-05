# 3B harita render'ının üstüne yer etiketleri, başlık, çerçeve ve pusula ekler (teaser görseli).
# python3 teaser_compose.py render.png render.png.json çıktı.png
import sys, json, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

src, lab_json, out_p = sys.argv[1:4]
im = Image.open(src).convert("RGB")
W, H = im.size
im = ImageEnhance.Color(im).enhance(1.12)
im = ImageEnhance.Contrast(im).enhance(1.06)
# kenar kararması
vig = Image.new("L", (W, H), 0); vd = ImageDraw.Draw(vig)
for i in range(60):
    vd.rectangle((i * 6, i * 6, W - i * 6, H - i * 6), outline=int(255 * (1 - i / 60) ** 2))
vig = vig.filter(ImageFilter.GaussianBlur(60))
dark = Image.new("RGB", (W, H), (8, 20, 45))
im = Image.composite(dark, im, vig.point(lambda v: int(v * 0.75)))
d = ImageDraw.Draw(im, "RGBA")
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FC = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"
fonts = {1: ImageFont.truetype(F, 46), 2: ImageFont.truetype(FC, 32), 3: ImageFont.truetype(FC, 25)}
style = {1: ((150, 20, 20, 235), (255, 215, 90, 255), (255, 245, 220)),
         2: ((20, 35, 60, 215), (110, 210, 255, 255), (255, 255, 255)),
         3: ((20, 30, 45, 190), (200, 200, 210, 200), (235, 240, 245))}
labels = json.load(open(lab_json, encoding="utf-8"))
# etiket kaydırmaları (çakışmayı önlemek için elle ayarlı)
off = {"NİNJAGO ŞEHRİ": (-40, -150), "Spinjitzu Manastırı": (170, 70), "Kum Denizi": (60, -110), "Ouroboros": (0, 70),
       "Çorak Topraklar": (-40, 60), "Aspheera'nın Piramidi": (-230, 40), "Huş Ormanı": (-170, -70), "Dr. Julien'in Atölyesi": (-250, -150),
       "Buzul Çorakları": (-60, -150), "Çarpışma Kanyonu": (-20, -90), "Feryat Dağları": (-210, -120), "Bulut Krallığı": (150, -30),
       "Airjitzu Tapınağı": (60, -60), "Altın Zirveler": (190, -40), "İlkel Göz": (-200, -30), "Stiix": (190, 0),
       "Ateş Tapınağı": (210, -60), "Huzur Ormanı": (220, 30), "Ignacia": (-200, 30), "Erişilmez Yükseklik Dağları": (300, 160),
       "Pirinç Tarlaları": (-230, 60), "Jamanakai Köyü": (220, 120), "Wu'nun Çay Çiftliği": (-230, 40),
       "İlk Spinjitzu Ustası'nın Mezarı": (300, 60), "Kryptarium": (0, -70), "Kaplan Dul Adası": (0, 70), "Chen'in Adası": (0, 70),
       "Fener Adası": (0, 70)}
placed = [(30, 30, 140 + 900, 260), (W - 260, H - 300, W, H)]          # başlık ve pusula alanları
def hit(bx):
    return any(not (bx[2] < q[0] or bx[0] > q[2] or bx[3] < q[1] or bx[1] > q[3]) for q in placed)
labels = [l for l in labels if 0 < l[1] < W and 0 < l[2] < H]
labels.sort(key=lambda l: l[4])
marks = [(l[1], l[2]) for l in labels]
for name, x, y, kind, size in labels:
    f = fonts[size]; bg, edge, txt = style[size]
    tw = d.textlength(name, font=f); th = f.size
    padx, pady = (22, 12) if size == 1 else (14, 8)
    best = None
    for rad in range(60, 420, 20):
        for k in range(24):
            ang = -math.pi / 2 + k * math.pi / 12 * (1 if k % 2 == 0 else -1) / 1.0
            ang = -math.pi / 2 + ((k + 1) // 2) * (math.pi / 12) * (1 if k % 2 else -1)
            lx, ly = x + math.cos(ang) * rad * 1.3, y + math.sin(ang) * rad
            bx = (lx - tw / 2 - padx - 6, ly - th / 2 - pady - 6, lx + tw / 2 + padx + 6, ly + th / 2 + pady + 10)
            if bx[0] < 30 or bx[1] < 30 or bx[2] > W - 30 or bx[3] > H - 30 or hit(bx):
                continue
            if any(bx[0] < mx < bx[2] and bx[1] < my < bx[3] for mx, my in marks):
                continue
            best = (lx, ly, bx); break
        if best: break
    if not best: continue
    lx, ly, bx = best; placed.append(bx)
    box = (lx - tw / 2 - padx, ly - th / 2 - pady, lx + tw / 2 + padx, ly + th / 2 + pady + 4)
    d.line((x, y, lx, ly), fill=(255, 255, 255, 210), width=3)
    d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=edge, outline=(20, 20, 30, 255), width=3)
    d.rounded_rectangle((box[0] + 5, box[1] + 6, box[2] + 5, box[3] + 6), 12, fill=(0, 0, 0, 90))
    d.rounded_rectangle(box, 12, fill=bg, outline=edge, width=4 if size == 1 else 3)
    d.text((lx - tw / 2, ly - th / 2), name, font=f, fill=txt + (255,))

# karanlık ada imi (batıdaki boş deniz)
fd = ImageFont.truetype(F, 54); t = "KARANLIK ADA"; tw = d.textlength(t, font=fd)
gx, gy = W * 0.20, H * 0.70
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.text((gx - tw / 2, gy), t, font=fd, fill=(170, 90, 255, 255))
glow = glow.filter(ImageFilter.GaussianBlur(14))
im.paste(glow, (0, 0), glow); d = ImageDraw.Draw(im, "RGBA")
d.text((gx - tw / 2, gy), t, font=fd, fill=(225, 205, 255, 255), stroke_width=3, stroke_fill=(40, 10, 70, 255))
fs = ImageFont.truetype(FC, 30); s2 = "…yakında karanlık yükseliyor"
d.text((gx - d.textlength(s2, font=fs) / 2, gy + 70), s2, font=fs, fill=(220, 200, 255, 255), stroke_width=3, stroke_fill=(40, 10, 70, 255))

# başlık
ft = ImageFont.truetype(F, 96); title = "NEON GÖLGELER"
d.rounded_rectangle((40, 36, 120 + d.textlength(title, font=ft), 240), 26, fill=(120, 15, 15, 225), outline=(255, 210, 80, 255), width=6)
d.text((80, 50), title, font=ft, fill=(255, 220, 90, 255), stroke_width=5, stroke_fill=(70, 10, 5, 255))
d.text((84, 168), "Ninjago adası · keşfedilecek dünya", font=ImageFont.truetype(FC, 40), fill=(255, 245, 225, 255))
# pusula
cx, cy, r = W - 140, H - 150, 80
d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(20, 30, 50, 200), outline=(255, 210, 80, 255), width=5)
for a, c in ((0, (220, 40, 40, 255)), (180, (240, 240, 240, 255)), (90, (200, 200, 210, 255)), (270, (200, 200, 210, 255))):
    t_ = math.radians(a - 90); L = r * (0.85 if a in (0, 180) else 0.55)
    tip = (cx + math.cos(t_) * L, cy + math.sin(t_) * L)
    sx, sy = math.cos(t_ + math.pi / 2) * 14, math.sin(t_ + math.pi / 2) * 14
    d.polygon([tip, (cx + sx, cy + sy), (cx - sx, cy - sy)], fill=c)
d.text((cx - 12, cy - r - 46), "K", font=ImageFont.truetype(F, 36), fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(20, 20, 30, 255))
# çerçeve
d.rectangle((8, 8, W - 9, H - 9), outline=(255, 210, 80, 255), width=6)
d.rectangle((22, 22, W - 23, H - 23), outline=(120, 15, 15, 255), width=3)
im.save(out_p, quality=95)
print("ok", out_p)
