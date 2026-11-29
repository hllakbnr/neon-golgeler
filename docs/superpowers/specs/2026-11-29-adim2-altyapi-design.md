# Adım 2 — dünya altyapısı (arazi, uzak detay, bitki, ışık, malzeme) — tasarım

Üst tasarım: `2026-11-29-dunya-yeniden-design.md` (Performans + Görsel kalite bölümleri). Kullanıcı "nasıl"ı bana bıraktı.

## Yaklaşımlar (arazi)
1. **Terrain3D eklentisi** — clipmap, LOD'lu bitki yerleştirici. Bu oturumda indirilmiş yerel kod (GDExtension .so/.dll)
   çalıştırmama izin verilmedi; ayrıca dışa aktarmaya yerel ikili ekler, CI'da sınaması zor. **Reddedildi.**
2. **Kendi parçalı arazimiz (seçilen)** — bugünkü 512 m parçalı ızgara genişletilir: 4 m veri, 4 LOD katmanı,
   yakın parçalar arka planda (WorkerThreadPool) kurulur. Her şey GDScript + Godot yerleşik özellikleri; tam kontrol.
3. Godot HeightMapShape + tek dev mesh — bellek ve çizim maliyeti kabul edilemez.

## Parçalar
- **A. Arazi v2**: make_world.py 4 m ızgara (2501×2801) + daha ayrıntılı dağ gürültüsü (sırtlı gürültü, hafif erozyon,
  yarlarda katman). Çalışma anı: 256 m hücre; LOD0 4 m (≤450 m, yalnız yakın hücreler, arka planda kurulur),
  LOD1 8 m (≤1400 m), LOD2 16 m (≤3500 m), LOD3 32 m (ötesi, hep yüklü); dithered geçiş + etek (çatlak gizleme).
  Çarpışma: HeightMapShape3D 4 m. Malzeme: zemin türü dokusu (dünya koordinatından örneklenir, 4 m),
  Poly Haven CC0 dokular Texture2DArray; dik yamaçta triplanar kaya, düzde toprak/çimen, yüksek+düzde kar;
  uzaklık karışımı ile döşeme tekrarını gizleme.
- **B. Bitki**: hücre başına MultiMesh; yakında model (Poly Haven / Quaternius CC0), uzakta impostor (yükleme
  sırasında SubViewport ile 8 açıdan çekilmiş kart). Ağaç boyu 15–30 m.
- **C. HLOD + uzak ışıklar**: her model (kit) kendi kaba vekilini üretir (birleşik, düşük ayrıntı, tek malzeme),
  ötede vekil görünür. Şehir blokları blok başına vekil. Uzak lambalar parlayan kart MultiMesh'i; gerçek ışık en yakın N.
- **D. Malzeme kütüphanesi + stil rehberi**: `scripts/models/mats.gd` ortak malzemeler; `docs/stil-rehberi.md`.
- **E. Ölçüm modu**: `--olcum` sabit kamera rotası (yürüyüş, araba hızı, ejderha) + FrameStats raporu; kullanıcının
  bilgisayarında çalışacak deneme sürümünde ayarlar menüsünden de başlatılabilir.

## Kabul ölçütleri
- Bot sınamaları yeşil + yeni: arazi yüksekliği görsel/çarpışma uyumu (≤0,3 m), yakın hücre yüklenmesi,
  LOD geçişinde boşluk yok (kameradan aşağı ışın her zaman araziye çarpar).
- `--olcum` takılma = 0 (CI yazılım çizicide ortancaya göre), bellek < 2 GB.
- Ekran görüntüleri: dağlar kayalık ve katmanlı, ağaçlar doğru ölçekte.
