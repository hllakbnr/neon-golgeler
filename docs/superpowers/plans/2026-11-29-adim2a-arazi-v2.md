# Adım 2A — Arazi v2 — uygulama planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** 4 m çözünürlüklü, 4 LOD katmanlı, yakın hücreleri arka planda kuran, zemin türü dokulu arazi.

**Architecture:** make_world.py 4 m veri + ayrıntılı gürültü üretir. Yeni `scripts/terrain.gd` (class_name Terrain)
hücreleri ve LOD'ları yönetir; world.gd `_terrain()` bunu çağırır. Zemin türü + ağırlıklar `world_g.bin` (RGBA8:
R=tür1, G=tür2, B=karışım, A=ıslaklık) → ImageTexture; `shaders/terrain.gdshader` Texture2DArray'den örnekler.

**Tech Stack:** Python numpy/scipy, GDScript, Godot 4.7 (WorkerThreadPool, visibility ranges), Poly Haven CC0.

**Spec:** `docs/superpowers/specs/2026-11-29-adim2-altyapi-design.md` (A)

## Global Constraints
- Hücre 256 m. LOD0 4 m ≤450 m (yalnız yakın hücreler, arka planda), LOD1 8 m ≤1400, LOD2 16 m ≤3500, LOD3 32 m sonsuz.
- Ana iş parçacığında tek karede en çok 1 hücre mesh'i GPU'ya gönderilir (takılma yok).
- Doku boyu ≤2K, VRAM sıkıştırmalı. Yerel ikili/eklenti yok.
- Bot sınamaları yeşil kalır; `--buildtest` geçer.

## Review Focus
1. Hücre sınırlarında farklı LOD'lar arasında çatlak/boşluk — etek (skirt) ile kapatılır; Task 2 sınaması.
2. Ejderhayla hızlı uçuşta LOD0 kuyruğu birikir → eski istekler iptal, en yakın önce; Task 2 sınaması.
3. Görsel yükseklik ≠ çarpışma (oyuncu havada/gömülü) — Task 2 sınaması (LOD0 tepe noktaları = terrain_h).
4. Deniz altı hücreler boşuna kurulmaz (hepsi SEA−7 altında ise atla).
5. Yükleme süresi artışı: arazi kurulumu ≤ 6 sn (headless ölçüm, buildtest'e satır).

---

### Task 1: 4 m veri + ayrıntılı dağ gürültüsü
**Files:** Modify `godot/tools/make_world.py` (STEP=4, gürültü), Test `godot/tools/test_world_data.py`
- [ ] Test: world.json step==4; w,h = 2501,2801; world_h.bin boyu w*h*4; en yüksek nokta 850–1300 m; dik yamaçlarda
  (eğim>35°) 4 m komşu fark std > 0,8 m (ayrıntı var); deniz/şehir düzlüğü korunur (city cell std < 0.05).
- [ ] STEP=4, yükseltilmiş ayrıntı: sırtlı fbm (6 oktav) dağ maskesiyle çarpılır, eğimli yerlere katmanlı (terrace) gürültü,
  scipy ile 2 tur hafif termal erozyon. Yollar/şehir düzlemesi sonrası uygulanmaz.
- [ ] Selftest + buildtest geçer. Commit.

### Task 2: Terrain sınıfı — hücreler, 4 LOD, etek, arka plan LOD0
**Files:** Create `godot/scripts/terrain.gd`; Modify `godot/scripts/world.gd` (`_terrain` → Terrain), `godot/scripts/selftest.gd` (`_t_terrain`)
**Interfaces:** `Terrain.new(world: World)`, `build() -> void` (LOD1–3 eşzamanlı), `update(cam_pos: Vector3) -> void` (her kare,
LOD0 iste/bırak), `lod0_loaded(cell: Vector2i) -> bool`, `pending() -> int`, `CELL := 256.0`.
- [ ] `_t_terrain`: (a) oyuncu konumunun hücresi 3 sn içinde LOD0 yüklü; (b) ejderha hızında (60 m/sn) 20 sn uçuş sonrası
  bekleyen iş ≤ 9, yüklü LOD0 hücreleri ≤ 25; (c) 0–5000 m her mesafe için en az bir LOD görünür aralıkta;
  (d) LOD0 tepe noktası yüksekliği = terrain_h (±0,01) 100 rastgele noktada.
- [ ] Uygula; world.gd eski `_chunk_mesh` kaldırılır.
- [ ] Commit.

### Task 3: Zemin türü dokusu + yeni gölgelendirici
**Files:** Modify `godot/tools/make_world.py` (world_g.bin), `godot/tools/fetch_assets.py` (Poly Haven: kaya, yar, çimen,
orman zemini, toprak, kum, kar, çakıl — 1K diff/nor_gl/rough), `godot/shaders/terrain.gdshader`, `godot/scripts/terrain.gd`
- [ ] Test (python): world_g.bin boyu w*h*4; zemin türleri 0..7; dağ tepesi düzlükte kar, çölde kum.
- [ ] Gölgelendirici: Texture2DArray albedo+normal+roughness; dik yerde triplanar kaya; uzaklıkla ölçek karışımı; ıslaklık.
- [ ] Ekran görüntüleri (atölye + `--dunya`): önce/sonra karşılaştırma. Commit.
