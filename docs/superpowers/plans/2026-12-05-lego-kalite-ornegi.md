# LEGO tarzı kalite örneği — uygulama planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Spinjitzu Manastırı dağı + pirinç köyü + Ninjago Şehri eski mahalle kanal sokağı, LEGO Fortnite tarzında (B+C), hatasız ve incelenmiş.

**Architecture:** Yapılar kullanıcının Blender'ında LDraw parçalarından kurulur (`godot/tools/lego/*.py`, PC'de çalışır), her biri
`assets/lego/<ad>.glb` (yakın, studlu) + `<ad>_uzak.glb` (studsuz sade vekil) olarak dışa aktarılır. Godot'ta `scripts/models/lego.gd`
bunları görünürlük mesafeleriyle yerleştirir. Arazi gölgelendiricisi stilize renk paletine, kayalar tuğla basamaklı modellere döner.

**Tech Stack:** Godot 4.7 (GDScript), Blender 5.3 Python (LDraw: `ld.py`), numpy.

**Spec:** `docs/superpowers/specs/2026-12-05-lego-kalite-ornegi-design.md` (+ yerleşim: `2026-11-29-dunya-yeniden-design.md`)

## Global Constraints
- Tarz: zemin/su/gök yumuşak stilize; kaya/uçurum tuğla basamaklı; yapı/köprü/ağaç/çit/fener/süs LDraw parçalarından.
- Ölçek: yapılar Kevin/Gwen GLB'leriyle aynı ölçekte üretilir (1 LDU = 0,016 Blender birimi); oyunda karakter modeline uygulanan çarpan (`Lego.SCALE`, Task 1) yapılara da uygulanır — kapı minifig'e göre doğru boyda olur.
- Lisans: yalnız CC0 / CC BY hazır model; kaynak `assets/lego/KAYNAKLAR.md`. Hesap gerekiyorsa kullanıcıya sor.
- İsimler Türkçe dublaj karşılıkları (Task 8 tablosu).
- Bir simge yapı ≤ 150k üçgen yakın, ≤ 8k uzak; `--olcum` takılma 0; bot sınamaları yeşil.
- Commit `[skip ci]`; sürüm yalnız "yayınla".

## Review Focus
1. LEGO yapının kapı/merdiven çarpışması görselle uyuşmalı (oyuncu duvardan geçmemeli, görünmez duvara çarpmamalı) — Task 4/5/6 sınamalarına kapıdan giriş.
2. Uzak vekile geçişte "pop" ya da delik — Task 1 sınaması: yakın ve uzak sınır kutuları %3 içinde.
3. Tuğla kayaların arasında boşluktan aşağı düşme — Task 3 sınaması: kule çevresinde 200 rastgele nokta zemin ışını bulur.
4. Yeni isimler eski kayıt/ayar dosyasında eski adla aranırsa çökme — Task 8 sınaması: eski adla yer sorgusu yeni yeri döndürür.
5. Gece fener/pencere ışıklarının LEGO modelde yanmaması — Task 9 gece görüntüsü kontrol listesi.

---

### Task 0: Bekleyen düzeltmeleri doğrula ve kaydet
- [ ] `godot --headless --path godot -s tools/check_scripts.gd` ve selftest (`_t_monastery_stairs`, `_t_paddies`, `_t_old_town`) çalıştır; yeşilse bekleyen 6 betik değişikliğini commit et.

### Task 1: LEGO model hattı
**Files:** Create `godot/tools/lego/lego_build.py` (PC Blender), `godot/scripts/models/lego.gd`, `godot/tools/test_lego.gd`; `godot/assets/lego/`.
**Interfaces — Produces:**
- Blender: `build(name: str, parts: list[(file, color, Matrix)]) -> obj`, `export_lod(obj, name)` → `assets/lego/<name>.glb`, `<name>_uzak.glb`.
- Godot: `Lego.place(parent: Node3D, name: String, xform: Transform3D, far_m := 220.0) -> Node3D`; çarpışma: `<name>_col` kutu listesi GLB içinde `-col` sonekli düğümler.
- [ ] Sınama `test_lego.gd`: örnek `deneme_ev` yüklenir; yakın/uzak düğüm var, visibility_range_end yakın = far_m; sınır kutuları %3 içinde; üçgen bütçesi.
- [ ] Uygula, sınamayı geçir, commit.

### Task 2: Stilize zemin, su, gök, ışık + stil rehberi
**Files:** Modify `shaders/terrain.gdshader`, `shaders/water.gdshader`, `shaders/sky.gdshader`, `scripts/world.gd` (ışık/ortam); rewrite `docs/stil-rehberi.md`.
- [ ] Zemin: foto doku yerine bölge paleti (çimen 3 ton, toprak, kum, kar) + yumuşak geçiş + hafif stud deseni yakında; su stilize (düz turkuaz, köpük kenarı); sıcak güneş, yumuşak gölge.
- [ ] Sınama `_t_terrain` + görüntü (gündüz) incelemesi; commit.

### Task 3: Tuğla basamaklı kaya kiti ve manastır kulesi
**Files:** `tools/lego/kaya.py` (Blender: 10 tuğla-kaya bloğu GLB), `scripts/models/rocks.gd` (LegoRock), kule yerleşimi `world.gd`/`terrain.gd`.
- [ ] Sınama `_t_tower_ground`: kule çevresinde 200 nokta zemin ışını bulur, oyuncu kayadan düşmez; merdiven sınaması yeşil kalır.
- [ ] Uygula, 6 açı görüntü incele, commit.

### Task 4: Spinjitzu Manastırı + merdiven
**Files:** `tools/lego/manastir.py`, `assets/lego/manastir*.glb`, `scripts/models/manastir.gd` (LEGO modeli yerleştirir), `scripts/stairway.gd` (basamaklar LEGO parçası, fener/torii LEGO).
- [ ] Referans araştırması (dizi + set 70670/2504/71699), not `docs/referans/manastir.md`.
- [ ] Sınama: `_t_monastery_stairs` + kapıdan avluya yürüyüş.
- [ ] Uygula, Blender 6 açı + oyun içi görüntü incele, commit.

### Task 5: Pirinç köyü
**Files:** `tools/lego/pirinckoy.py`, `scripts/models/pirinckoy.gd`, `scripts/paddies.gd` (stilize su, LEGO pirinç bitkisi).
- [ ] Sınama `_t_paddies` + köy kapıları yürünebilir. Uygula, incele, commit.

### Task 6: Ninjago Şehri eski mahalle kanal sokağı
**Files:** `tools/lego/eskisehir.py`, `scripts/models/eskisehir.gd`.
- [ ] Sınama `_t_old_town` + kapı. Uygula (≥12 LEGO ev, kanal, köprü, fener, tabela), incele, commit.

### Task 7: LEGO ağaç ve bitki
**Files:** `tools/lego/agac.py` (çam, sakura, yaprak döken, çalı — LDraw bitki parçaları), `scripts/models/trees.gd`, `scripts/vegetation.gd`.
- [ ] Sınama `_t_trees` (bütçe). Uygula, commit.

### Task 8: Dizideki Türkçe isimler
**Files:** `data/`, `godot/data/dialogs.json`, `scripts/*.gd` metinleri.
- [ ] Dublaj isimleri araştır, tablo `docs/isimler.md` (eski → yeni). Sınama: eski adla yer sorgusu yeni yeri bulur. Uygula, commit.

### Task 9: Görüntüler, inceleme, deneme linki
- [ ] Her alan gündüz/gün batımı/gece Vulkan görüntüsü + kontrol listesi (havada/gömülü/boşluk/ölçü/renk/gece ışığı).
- [ ] `--olcum`, CI `mod=deneme` derlemesi → kullanıcıya görüntüler + link; onay bekle.
