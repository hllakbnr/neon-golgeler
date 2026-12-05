# Neon Gölgeler — Görsel Stil Rehberi (LEGO tarzı, 2026-12-05)

Kullanıcı kararı: **B + C** — LEGO Fortnite gibi stilize dünya; kaya/uçurumlar tuğla katmanlı; yapılar gerçek
LEGO parçalarından. Karakterler LDraw minifig (Kevin, Gwen). Her yeni yer bu rehbere uyar.

## 1. Zemin, su, gök
- Zemin: biyom rengi + yumuşak iki tonlu lekeler (`shaders/terrain.gdshader`, `lego = true`); foto doku yok.
- Dik yamaç: 1,26 m (3 tuğla) yatay katmanlar, şaşırtmalı dikey derzler, katman başına ton farkı.
- Su: canlı turkuaz → lacivert, keskin kenarlı kıyı köpüğü. Gök: açık mavi, sıcak güneş.
- Ortam: doygunluk 1,18, kontrast 1,06; hafif sis (hava perspektifi 0,22).

## 2. Yapılar (`tools/lego/`, `Lego.place`)
- Yalnız LDraw parçaları (resmi kütüphane; gerekirse resmi olmayan); renkler LDConfig kodları.
- Parçalar arası 0,3 LDU derz (tuğlalar tek tek okunur); örtülen studlar atılır.
- Ölçek: Blender 1 LDU = 0,016; oyunda × 1,1 (minifig ≈ 1,85 m). Kapı çerçevesi 1x4x6 ≈ 2,5 m.
- Her yapı: yakın GLB (≤ 150k üçgen) + `_uzak` GLB (≤ 8k), "-colonly" çarpışma kutuları, `_isikN` gece ışıkları.
- Yere oturma: taban plakası/temel, giriş basamağı, çevrede çit/fener/bitki (hepsi LEGO parçası).

## 3. Bölge renkleri (LDraw kodu)
| Bölge | Ana | Yardımcı | Vurgu |
|---|---|---|---|
| Manastır, köyler, eski mahalle | kırmızı 4 / koyu kırmızı 320 | kum yeşili 378 / koyu taş gri 72 çatı | altın 82 / sarı 14 |
| Ninjago Şehri merkezi | açık taş gri 71, cam 47 | beyaz 15 | neon: şeffaf renkler |
| Kayıp kentler | kum 19 / koyu ten 28 | kum yeşili 378 | şeffaf yeşil 34 |

## 4. Işık
- Gündüz sıcak güneş, yumuşak gölge; akşam fener/pencere ışıkları yanar (gerçek ışık yalnız yakında).

## 5. Performans bütçesi (GTX 1650 Ti, 1080p, 60 FPS)
- Simge yapı ≤ 150k üçgen yakın, ≤ 8k uzak; ev ≤ 25k yakın; ağaç ≤ 3k yakın.
- Her yeni yer: bot sınaması + `--olcum` takılma = 0.
