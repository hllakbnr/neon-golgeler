# Dünya yeniden yapımı — tasarım (2026-11-29)

Kullanıcı onaylı. Görsel plan: https://claude.ai/artifact/LuCdZxTznABbxumU25Wybx
(kaynak: `/home/claude/plan/` → draw_map.py, draw_city.py, build_html.py)

## Amaç ve neden
v25 dünya turu iptal edildi: yerler yol çekmeye uygun yerlere kondu, çevreler basitti, binalar küp,
şehir küçük/kare, su/kıyı/ağaç sahte. Hedef: **Ninjago dizisine sadık** yerleşim + **tutarlı, kaliteli
görüntü** + **GTA V gibi takılmasız akıcılık** (kullanıcının kartı GTX 1650 Ti 4 GB dizüstü, 1080p).

## Hedefler / hedef dışı / başarısızlık sayılanlar
- Hedef: her yer dizideki konumuna ve çevresine; 16 sorunun hepsi çözülür; 1650 Ti'de 60 FPS, sıfır takılma.
- Hedef dışı (bu tur): NPC, araba, tekne, binilen gökyüzü tramvayı, hava durumu sistemi, iç mekân içerikleri.
- Başarısızlık: güzel tek tek yapılar ama birbirine uymayan dünya; her yere araba yolu; düz zemine konmuş kutular;
  ilk görüşte takılma; kullanıcı onayı olmadan sürüm.

## Kararlar (kullanıcı)
1. Manastırın yeni yeri onaylı. 2. Diziden ek yerlerin hepsi: Meşale Dağı, Anakondrai Mezarı, Samuray X Mağarası,
   Hurdalık. 3. Yılan Kenti: yol çanak kenarına kadar, içi yaya. 4. Karanlık Ada körfezde kalır (yin-yang).
5. Önce kalite örneği. 6. Görsel tarz **B**: dizinin şekil/renkleri + gerçek dokular (manastır denemesi gibi).
7. Performans: **Yüksek ayar + 60 FPS**, SDFGI varsayılan kapalı (ayarda açılabilir).
8. Godot 4.7'ye geçiş ilk iş. 9. Ejderhayla hızlı/yüksek uçarken uzak detay biraz düşer.
10. Sürüm yalnız kullanıcı "yayınla" deyince. Kullanıcı "başla" demeden iş başlamaz (bu tasarım için dedi).

## Yerleşim (dünya koordinatı x doğu, z güney; metre)
Adanın şekli (make_world.py COAST) aynı kalır.
- **Neokent**: batı kıyısı, x −800..1200, z −2050..1150, organik. 11 semt (Eski Şehir K, Merkez+Tekno Kule (430,−1150),
  Rıhtım (ayaklı, iskeleli), Çarşı, Neon Bulvar, Şehir Meydanı (Metanet Tapınağı, titanyum ninja heykeli, Tarih Müzesi),
  Kraliyet Mahallesi (saray), Bahçeler (kanal/göl), Konutlar (Turbo Tarık dojosu, Boya Atölyesi), Lunapark (GD kıyı),
  Sahil (Ananas Smoothie)). Kuzeyde tepeler, doğuda Çorak Topraklar. Gökyüzü tramvayı görsel.
  Mevcut LANDMARKS dükkânları semtlere dağılır (bkz. draw_city.py B listesi).
- **Çorak Topraklar** x 1100..1900: otoyol + telefon direkleri. **Kum Denizi** x 1900..3900, z −2000..1700.
- **Kayıp Yılan Kenti** (3000,−150): ~600 m çaplı, ~50 m derin çanak; yılan başı kaya geçit; sekizgen arena,
  7 kare + 8 yamuk kuleli yapı, Yutucu heykeli; yol kenara kadar.
- **Kasırga Manastırı** (3550,2550) ~800 m kaya kulesi, ikiz zirve (3800,2450) + taş köprü; yalnız merdiven,
  merdiven başı **Pirinç Tarlaları** köyü (2850,2250) — kıyı yolu orada biter.
- **Kızılfener Köyü** (4150,3350) ~550 m karlı raf; dar toprak zikzak yol Pirinç Tarlaları'ndan.
- **Demlenmiş Bilgelik çay çiftliği** (2350,3900) körfez kıyısı dağ eteği, şelale + teraslar + köy; dar toprak yol.
- **Rüzgâr Tapınağı** (3900,−3000) Perili Tepe, terk edilmiş vadi köyü; yaya patikası Kızıl Kanyon'dan.
- **Bulut Krallığı** en yüksek zirvenin (≈2680,−4270) üstünde ~1600 m; altında fırtına girdabı; yeni bulutlar; ejderha.
- **Işık Tapınağı** Karanlık Ada (−150,3380) ~1,4 km'ye büyür, zirve ~350 m, siyah kaya + kristal; tapınak referansa göre
  baştan (yuvarlak taş meydan, iki katlı sütunlu yapı, ışık bulutu); güney koldan kayalık yaya geçidi.
- **Sisliköy** (6200,770) nehir ağzı bataklık deltası, ayaklı evler, sis; doğu yolu iskelede biter.
- **Kızıl Kanyon** (2050,−2300) gerçek kanyon, yol tabanda. **Atalar Geçidi** (4350,300). **Ak Huş**, **Buzul**,
  **Altın Doruklar** (5150,−3250), **Ruhlar Koyu**, **Örümcek Adası**, **Güvenlikli Ada**, **Mucit Kulübesi** yerinde.
- Ek: **Meşale Dağı** (3350,−1350), **Anakondrai Mezarı** (2350,900), **Samuray X Mağarası** (−550,−2350),
  **Hurdalık** (3950,−700).
- Yollar: asfalt = şehir + Çorak/çöl otoyolu → Atalar → Sisliköy iskelesi + Ninjaball Run halkası (çöl → Kızıl Kanyon
  → Ak Huş → kuzeyden şehre) + kıyı yolu şehir → Pirinç Tarlaları. Toprak = köy/çiftlik/Yılan kenarı. Gerisi patika/merdiven.

## Görsel kalite kuralları
- Ortak malzeme kütüphanesi (ahşap, kiremit, taş, sıva, metal, cam), Poly Haven CC0 dokular (1K, önemli 2K, VRAM sıkıştırma).
- Bölge renk paletleri; ölçü kuralları: kapı 2,2 m, kat 3,2 m, basamak 18 cm, ağaç 15–30 m.
- Her yapı yere oturur (temel, basamak, çit, bitki), hafif yıpranma.
- Işık: gölge kademeleri, SSAO, SSIL, sis, ışıma, gerçek gökyüzü; akşam pencere/fener/neon yanar.
- Bölgesel efektler: kar, Sisliköy sisi, çöl kumu, Karanlık Ada tozu.

## Performans (GTA V araştırması → Godot)
- Godot 4.7 (ubershader + pipeline ön derleme → ilk görüş takılması yok; Jolt fizik).
- Terrain3D (clipmap arazi, LOD'lu bitki yerleştirici). Ada hücrelere bölünür, arka planda yüklenir.
- HLOD: uzakta semt/köy tek kaba model (visibility range + visibility parent, fade).
- Ağaç: yakında model, uzakta impostor; MultiMesh. Uzak ışıklar = parlayan kartlar, gerçek ışık yalnız yakında.
- Occlusion culling şehirde. Ucuz yansıma (kaba dünyadan prob, düşük çöz. su yansıması).
- Ejderha hızlı/yüksekken uzak detay düşer.
- Ölçüm: selftest takılma sayacı (>33 ms kareler), FPS; ayarlarda kullanılan GPU adı.

## Sıra
1. Godot 4.7 geçişi + 24 test + takılma sayacı + GPU adı (yama sistemi: motor değişince tam indirme gerekir — kontrol).
2. Altyapı (arazi, hücreler, HLOD, impostor, LOD ışıklar, malzeme kütüphanesi, stil rehberi).
3. Kalite örneği: manastır dağı + pirinç tarlaları + Eski Şehir sokağı; gündüz/gün batımı/gece + ölçümler +
   kullanıcıya ayrı deneme linki. Onay beklenir.
4. Bütün ada: arazi/su/bitki → Neokent → yerler. Her adımda görüntü.
5. Bot testleri, kullanıcı "yayınla" deyince sürüm.

## Kurucuya kalanlar
Hücre boyu, LOD mesafeleri, doku seçimi, bina parçaları kaynağı (Kenney/Quaternius/Poly Haven + kit), impostor yöntemi.
