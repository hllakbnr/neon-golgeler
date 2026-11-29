# Adım 3 — Kalite örneği — uygulama planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Üç küçük alan tamamen bitmiş kalitede: (1) Kasırga Manastırı'nın kaya kulesi + yalnız merdivenle çıkış,
(2) dibindeki pirinç tarlaları ve köy, (3) Eski Şehir'den bir sokak. Gündüz/gün batımı/gece görüntüleri, ölçüm, deneme linki.

**Architecture:** make_world.py: manastır kulesi (3550,2550), ikiz zirve, merdiven yolu (Python'da arazide oyulur,
noktaları `world.json: stair_path`), pirinç terasları (bant bant düz basamaklar + su maskesi `paddies`), köy ve
Eski Şehir sokak pad'leri. GDScript: `scripts/places/stairway.gd` (basamak MultiMesh + rampa çarpışması + fener/kapı),
`scripts/places/paddies.gd` (teras suyu + yakında pirinç öbekleri), modeller `pirinckoy.gd`, `eskisehir_sokak.gd`,
`kopru.gd`; manastir.gd'nin kendi kaya/merdiveni kaldırılır (bina aynen).

**Spec:** `docs/superpowers/specs/2026-11-29-dunya-yeniden-design.md` + `docs/stil-rehberi.md`

## Global Constraints
- Manastır zirvesi pirinç terasından ~420 m yukarıda (çıkış ~2 dk); araba yolu pirinç köyünde biter.
- Basamak 0,18 × 0,30 m, her ~25 m yükselişte düzlük (sahanlık) + taş fener; 3 sahanlıkta tori kapısı.
- Malzemeler yalnız `Mats` (+ ışık/kâğıt/su özel). Ölçüler stil rehberine göre.
- Bot sınamaları yeşil; `--olcum` takılma 0.

## Review Focus
1. Merdivende oyuncu yukarıdan aşağı yürürken boşluğa düşmemeli (rampa kenar duvarı) — Task 2 sınaması (iniş).
2. Pirinç suyu arazinin içine gömülmemeli / havada kalmamalı — Task 3 sınaması.
3. Eski manastır konumuna bağlı kodlar (intro/menü kamerası, World.MON) yeni yeri kullanmalı — Task 1.
4. Eski Kızılfener/Manastır yolu kaldırılınca yol sınaması hizalı kalmalı — Task 1.

---

### Task 1: Arazi — kule, ikiz zirve, merdiven yolu, teraslar, pad'ler
- [ ] Sınama (python): zirve (3550,2550) yüksekliği teras + 380..460; merdiven yolu noktaları sürekli, ardışık eğim ≤ 0.65,
  sahanlık aralığı ≤ 30 m yükseliş; teras bantları düz (bant içi std < 0.05); `paddies` maskesi yalnız teras bantlarında;
  Eski Şehir pad'i düz.
- [ ] Uygula; World.MON ve intro/boot kamera konumları güncellenir; selftest + buildtest. Commit.

### Task 2: Merdiven (stairway.gd)
- [ ] Sınama `_t_monastery_stairs`: oyuncu merdiven başından ileri yürüyerek ≤ 240 sn'de zirveye (y ≥ zirve−3) çıkar;
  zirveden aşağı ≤ 200 sn'de iner, düşmez (y hiçbir an yol yüksekliğinin 4 m altına inmez).
- [ ] Uygula (basamak MultiMesh, rampa çarpışması, yan duvar, fener, tori). Commit.

### Task 3: Pirinç terasları + köy
- [ ] Sınama `_t_paddies`: 50 rastgele su noktası teras yüksekliğinin 0.05–0.3 m üstünde; köy kapıları yürünebilir.
- [ ] Uygula (su yüzeyi, pirinç öbekleri yakında, set duvarları, köy modeli). Commit.

### Task 4: Eski Şehir sokağı
- [ ] Sınama: sokak yürünebilir (uçtan uca yürüyüş, takılma yok), kapılar yürünebilir.
- [ ] Uygula (12+ geleneksel ev, kanal + taş köprü, fener, tabela). Commit.

### Task 5: Görüntüler + ölçüm + deneme linki
- [ ] Vulkan görüntüleri: her alan için gündüz/gün batımı/gece; referanslarla yan yana sayfa.
- [ ] `--olcum` + CI `mod=deneme` derlemesi → test linki. Kullanıcıya göster, onay bekle.
