# v3 haritasının yerleri (R birimi: x doğu, y güney; merkez CX,CY). Blender sahnesi ve etiketler bunu okur.
import json, sys
CX, CY, R = 1040.0, 1100.0, 930.0
PLACES = [
    # ad, x, y, tür, etiket boyu (1 büyük, 2 orta, 3 küçük)
    ["NİNJAGO ŞEHRİ", -0.40, -0.58, "sehir", 1],
    ["Spinjitzu Manastırı", 0.62, 0.58, "manastir", 1],
    ["Kum Denizi", 0.20, -0.42, "bolge", 2],
    ["Ouroboros", 0.0, -0.50, "cukur", 2],
    ["Çorak Topraklar", -0.10, -0.33, "bolge", 3],
    ["Aspheera'nın Piramidi", -0.30, -0.14, "piramit", 2],
    ["Huş Ormanı", -0.22, -0.78, "bolge", 2],
    ["Dr. Julien'in Atölyesi", -0.20, -0.86, "kulube", 3],
    ["Buzul Çorakları", 0.08, -0.93, "bolge", 3],
    ["Çarpışma Kanyonu", 0.06, -0.73, "bolge", 3],
    ["Feryat Dağları", 0.50, -0.84, "bolge", 2],
    ["Bulut Krallığı", 0.42, -1.04, "bulut", 2],
    ["Airjitzu Tapınağı", 0.28, -0.66, "tapinak_gri", 3],
    ["Altın Zirveler", 0.80, -0.45, "tapinak_altin", 2],
    ["İlkel Göz", 0.62, -0.12, "selale", 2],
    ["Stiix", 0.93, 0.06, "stiix", 2],
    ["Ateş Tapınağı", 0.62, 0.28, "volkan", 2],
    ["Huzur Ormanı", 0.78, 0.30, "bolge", 3],
    ["Ignacia", 0.40, 0.30, "koy", 2],
    ["Erişilmez Yükseklik Dağları", 0.80, 0.56, "bolge", 3],
    ["Pirinç Tarlaları", 0.42, 0.70, "bolge", 3],
    ["Jamanakai Köyü", 0.78, 0.76, "koy", 2],
    ["Wu'nun Çay Çiftliği", 0.40, 0.90, "koy_cay", 3],
    ["İlk Spinjitzu Ustası'nın Mezarı", 0.88, 0.44, "mezar", 3],
    ["Kryptarium", -0.62, -1.02, "hapis", 3],
    ["Kaplan Dul Adası", 1.13, -0.28, "ada", 3],
    ["Chen'in Adası", 1.06, 0.88, "ada_chen", 3],
    ["Fener Adası", -0.72, -0.40, "fener", 3],
]
if __name__ == "__main__":
    out = [[n, CX + x * R, CY + y * R, k, s] for n, x, y, k, s in PLACES]
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False)
