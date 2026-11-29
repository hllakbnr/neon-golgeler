# Neon Gölgeler — Görsel Stil Rehberi

Kullanıcı kararı: **Tarz B** — dizinin şekilleri ve renkleri + gerçek dokular. Fotoğraf gerçekçiliği değil,
oyuncak da değil. Her yeni yapı, bitki ve yer bu rehbere uyar.

## 1. Malzeme: tek kütüphane
- Bütün yapılar `scripts/models/mats.gd` (`Mats.get_mat(anahtar, ton)` / kit içinde `_lib(...)`) kullanır.
  Kendi düz renkli malzemesini yalnız ışık, neon, cam, kâğıt gibi özel yüzeyler kurar.
- Anahtarlar: ahsap, ahsap_eski, kiremit, kiremit_kil, tas_duvar, arnavut, kaldirim, siva, bambu, metal, granit, tugla.
- Ton dizinin rengidir ve yüzeyin ortalama rengi olur; doku yalnız ayrıntıyı verir (ör. `_lib("ahsap", Color(0.72, 0.18, 0.12))` =
  kırmızı boyalı ahşap; koyu granit dokusu da açık tonla açık taşa döner).
- Arazi: `shaders/terrain.gdshader` (12 zemin dokusu), ağaçlar: `TreeKit`, kayalar: `RockKit`.

## 2. Bölge renkleri (ton olarak)
| Bölge | Ana | Yardımcı | Vurgu |
|---|---|---|---|
| Eski Şehir, manastır, köyler | kırmızı ahşap (0.72,0.18,0.12) | yeşil-gri kiremit (0.35,0.5,0.45) | altın (0.9,0.72,0.3) |
| Merkez / Neon Bulvar | cam-mavi (0.5,0.65,0.8) | beton gri | neon pembe/camgöbeği |
| Kayıp Yılan Kenti | yeşilimsi taş (0.35,0.55,0.5) | kum | yılan yeşili ışık |
| Karanlık Ada / Işık Tapınağı | siyah kaya (0.12,0.11,0.14) | beyaz-mavi taş | kristal mavi ışık |
| Kızılfener | kızıl ahşap + kar beyazı | koyu çatı | kırmızı fener |
| Sisliköy | soluk mavi-gri ahşap | yosun yeşili | sıcak sarı fener |

## 3. Ölçü kuralları (metre)
- Kapı 2,2 yüksek × 1,1 geniş; kat yüksekliği 3,2; basamak 0,18 yükseklik × 0,30 derinlik; korkuluk 1,0.
- Ağaç: çam 16–30, yaprak döken 10–18, sakura 6–10; çalı 2–4. İnsan 1,8.
- Pagoda çatı saçağı duvarın 0,8–1,5 dışına taşar; çatı eğimi 25–35°.

## 4. Her yapı yere oturur
- Taş temel/podyum (en az 0,3 m), girişte basamak; zemine gömülen kısım 0,5 m (yokuşta açık kalmasın).
- Çevre: patika (arnavut/kaldirim), çit ya da taş duvar, fener, saksı/çalı, 2–3 ağaç.
- Yıpranma: diplerde koyu kir/yosun bandı, köşelerde açık aşınma (gölgelendirici ya da köşe rengi).

## 5. Işık
- Gündüz: güneş gölgeli, gölgeler yumuşak; ortam ışığı gökyüzünden.
- Akşam (18–19): fenerler, pencereler, neonlar yanar. Gerçek ışık yalnız yakında (en yakın ~24); uzakta parlayan kartlar.
- Sis: hafif hava perspektifi (hacimsel sis yoğunluğu ~0.0005); uzak dağlar soluklaşmaz, mavimsi olur.

## 6. Performans bütçesi (GTX 1650 Ti, 1080p, 60 FPS)
- Yakın ağaç ≤ 12k üçgen; orta ≤ 400; uzak kart 2 üçgen.
- Bir simge yapı ≤ 150k üçgen, uzakta tek parça vekil.
- Doku 1K (önemli yüzeyler 2K), VRAM sıkıştırmalı.
- Her yeni yer için: bot sınaması + `--olcum` takılma = 0.
