# Adım 2B — Bitki örtüsü — uygulama planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Doğru boyda (15–30 m), gerçek kabuk dokulu, dizinin kabarık taç tarzında ağaçlar; sık ormanlar; uzakta kart;
çarpışma yalnız yakında. Küre kayalar yerine gerçek kaya biçimleri.

**Architecture:** make_world.py ağaçları `data/trees.bin`e yazar (float32 x,y,z,boy + uint8 tür, 17 bayt/ağaç).
`scripts/models/trees.gd` (class_name TreeKit) tür başına 3 çeşit × 2 ayrıntı mesh'i üretir (gövde: Poly Haven kabuk dokusu;
taç: kabarık öbekler + yaprak dokusu + rüzgâr gölgelendiricisi). `scripts/vegetation.gd` (class_name Vegetation) 256 m
hücrelerde MultiMesh (yakın: LOD0 ≤220 m, orta: LOD1 ≤900 m, uzak: kart ≤3000 m) kurar, oyuncuya yakın hücrelere gövde çarpışması ekler.

**Spec:** `docs/superpowers/specs/2026-11-29-adim2-altyapi-design.md` (B)

## Global Constraints
- Boy (m): çam 16–30, yuvarlak 10–18, huş 12–22, palmiye 9–15, sakura 6–10, akçaağaç 10–16, kızıl 8–14, ölü 6–12, kuru 2–4, kaktüs 3–6.
- Ağaç yok: yol (≤ yol genişliği+3 m), şehir, su, eğim>35°, simge yapı pad'leri.
- Çarpışma yalnız oyuncuya ≤ 200 m hücrelerde. Kart (impostor) çiziminde saydamlık alfa-kesme (sıralama yok).

## Review Focus
1. Ejderhayla hızlı geçişte çarpışma gövdeleri birikmez (bırakılır) — Task 3.
2. Ağaç yol/kapı/bina üstünde — Task 1 veri sınaması + Task 3 kapı önü sınaması mevcut.
3. Headless (CI selftest) kart üretimi SubViewport'suz düşer → kart yerine LOD1 uzak mesafeye uzatılır.

---

### Task 1: Ağaç verisi (trees.bin) — yoğunluk ve gerçek boy
**Files:** `godot/tools/make_world.py`, `godot/tools/test_world_data.py`
- [ ] Sınama: trees.bin boyu 17×n, n 60k–160k; tür boyları kısıt aralığında; yol/şehir/su/eğim>35° üstünde ağaç yok (örnek 5000).
- [ ] Uygula; world.json'dan `trees` kaldırılır (`tree_kinds` listesi kalır). Commit.

### Task 2: TreeKit — tür modelleri
**Files:** Create `godot/scripts/models/trees.gd`, `godot/shaders/foliage.gdshader`; `godot/tools/fetch_assets.py` (kabuk: pine_bark, bark_brown_02, sakura_bark, palm_tree_bark, bark_willow; yaprak: forest_leaves_02)
**Interfaces:** `TreeKit.mesh(kind: String, variant: int, lod: int) -> ArrayMesh`, `TreeKit.KINDS: Array[String]`, mesh yüksekliği = 1 m (örnek boyla ölçeklenir).
- [ ] Sınama (headless betik): her tür/çeşit/LOD mesh'i var; LOD0 üçgen 1.5k–12k, LOD1 ≤ 400; AABB yüksekliği 0.95–1.05.
- [ ] Atölye görüntüsü (Vulkan): 10 tür yan yana + insan boyu ölçek. Commit.

### Task 3: Vegetation — hücreli çizim, kart, yakın çarpışma
**Files:** Create `godot/scripts/vegetation.gd`; Modify `godot/scripts/places.gd` (`trees()` → Vegetation), `godot/scripts/world.gd` (_process update), `godot/scripts/selftest.gd` (`_t_trees`)
- [ ] `_t_trees`: (a) oyuncunun 30 m çevresindeki ağaçların hepsinin gövde çarpışması var; (b) 60 m/sn 20 sn uçuş sonrası çarpışmalı hücre ≤ 12; (c) görünür ağaç örneği (MultiMesh toplamı) sınırlı.
- [ ] Kayalar: kit `_rock` tabanlı 6 çeşit + arazi kaya dokusu. Commit + ekran görüntüsü.
