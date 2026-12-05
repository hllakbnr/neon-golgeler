# Karakter baskı stili (onaylı, 2026-12-05)

Bütün karakter kıyafetleri (normal + ninja) bu dille çizilir. Referans: Kevin'in gri ceketi
(`assets/characters/kaan/kaan_govde_atlas.png`) ve `tools/karakter/lego_baski.py`.

- Düz plastik rengi: gradyan, diz/omuz gölgesi, kumaş/örgü dokusu YOK.
- Çizgiler kalın ve neredeyse siyah (≈ RGB 14,16,20), uçları sivri (taper). İnce/soluk çizgi yok.
- Dikiş noktası (kesikli çizgi), yumuşak gölge, açık "parlama" çizgisi yok.
- En fazla 1–2 baskı rengi (ör. kehribar biye, beyaz yaka); her renk alanı net kenarlı.
- Kollar çoğunlukla düz renk + dirsekte 1–2 kalın kıvrım + manşet bandı.
- Bacaklar düz renk + cep ağzı + birkaç diz kıvrımı; ayak/bot ayrı düz renk.
- Ribanalar seyrek ve kalın dikey çizgilerle; ince sık çizgi yok.
- Yüzler gerçek LDraw baskıları (ör. 3626cp7n, 3626cp8i).

Blender notu: kaan.blend içindeki resimler gömülü (packed). Yeni doku yüklerken önce
`im.unpack(method='REMOVE')`, sonra `filepath` + `reload()` + `pack()`; yoksa eski resim kalır.
