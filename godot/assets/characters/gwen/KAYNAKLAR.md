# Gwen (rüzgar ustası) — model kaynakları

Hazır: hikâye modunda kullanılmak üzere. 3 hal:

| Dosya | Hal |
|---|---|
| `gwen_normal.glb` | Normal kıyafet (kazak, pileli etek, at kuyruğu saç) |
| `gwen_ninja.glb` | Ninja kostümü, maskeli |
| `gwen_ninja_maskesiz.glb` | Ninja kostümü, maskesiz (normal kafa + saç) |

Her GLB parçalara ayrık: `*_torso`, `*_hips`, `*_leg_R/L`, `*_arm_R/L`,
`*_hand_R/L`, `*_head`, `*_hair` / `gn_baslik` (normalde ayrıca `gwen_etek`).
Figür kökü x=0; parçaların merkezleri figür kökündedir (animasyon için
pivotlar: omuz ±0.249, 0, -0.144 · kalça/bacak 0, 0, -0.704 — 0.4 ölçekli
figür birimi, Blender Z-yukarı).

## LDraw parçaları (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/)

LDraw™ is a trademark owned and licensed by the Estate of James Jessiman.

| Parça | LDraw dosyası | Yazar |
|---|---|---|
| Gövde | 973.dat Minifig Torso | Steve Bliss |
| Kalça | 3815.dat Minifig Hips | Steve Bliss |
| Bacaklar | 3816.dat / 3817.dat | Steve Bliss |
| Kollar | 3818.dat / 3819.dat | Chris Dee |
| Eller | 3820.dat Minifig Hand | Orion Pobursky |
| Kafa | 3626c.dat Minifig Head with Hollow Stud | J.C. Tchang |
| Yüz deseni | 28621p0u.dat (gözler yeşile boyandı, kaşlar kızıl) | Chris Böhnke |
| Çiller | 3626cp8b.dat deseninden | Howard Lande |
| Saç | 62696.dat Minifig Hair Ponytail with Long Bangs | Andy Westrate |

## Diğer kaynaklar

- Ninja kostümü baskısı (gövde, kalça, bacak ön yüzü): kullanıcının verdiği
  LEGO Ninjago Nya minifig fotoğrafından alındı. NINJAGO ve baskı tasarımı
  LEGO Group'a aittir — yalnızca kişisel/hayran projesi kullanımı.
- Ninja maskesi (`gn_baslik`): kullanıcının verdiği referans modelden; mavi
  bant / gri başlık ayrımı `Water_Ninja.glb` referansından aktarıldı.
- Kıyafet baskıları (kazak, etek, çorap/ayakkabı, kol): `godot/tools/karakter/detay.py`
  ile çizildi.
- Teaser görsellerindeki yazı fontu: "Shinobi" (LNP Fonts, Stelian Cioarec) —
  yalnızca kişisel kullanım; ticari kullanımda lisans gerekir. Font repoda yok.

Kaynak sahne: kullanıcının bilgisayarında `Belgeler\NeonGolgeler_Kaan\kaan.blend`
(koleksiyonlar `Gwen`, `GwenNinja`, `GwenNinjaAcik`).
