# LEGO tarzı kalite örneği — tasarım (2026-12-05)

Kullanıcı onaylı ("geriye kalan her şeyi onaylıyorum, başla"). Önceki dünya tasarımının
(`2026-11-29-dunya-yeniden-design.md`) yerleşimi ve performans kuralları geçerli; görsel tarz ve
kalite örneğinin içeriği bu belgeyle değişir. `docs/stil-rehberi.md` bu tarza göre yeniden yazılır.

## Amaç ve neden
Görsel tarz "gerçekçi dokular"dan **LEGO Fortnite tarzına** döndü (karakterler LDraw minifig).
Dünya karakterlerle uyumlu olmalı. Önce üç alanlık bir kalite örneği kurulur; kullanıcı onayladığı
görüntü bütün adanın ölçüsü olur.

## Tarz: B + C (kullanıcı kararı)
- **Zemin, su, gökyüzü:** yumuşak, stilize, sıcak renkli (LEGO Fortnite gibi). Gerçekçi foto doku yok;
  düz renk alanları + hafif ton geçişi, yumuşak gölge, sıcak güneş.
- **Kaya, uçurum, dağ yamacı:** tuğla basamaklı (yatay katmanlı, köşeli bloklar, yer yer stud).
- **Yapılar, köprüler, ağaçlar, çit, fener, süs:** gerçek LEGO parçalarından (LDraw) kurulur;
  plastik malzeme (Kevin/Gwen ile aynı: hafif parlak, yumuşak pah).
- Diziden yapılar mümkünse gerçek Ninjago setlerine bakılarak tasarlanır (LDraw OMR'de dijital kopyası
  varsa kullanılabilir); diziden olmayanlar Claude'un tasarımı.
- Hazır modeller serbestçe kullanılır **eğer tarza uyuyorsa ve lisansı serbestse** (CC0 / CC BY);
  oyunlardan sökülmüş modeller kullanılmaz. Hesap gerektiren siteden indirme gerekirse kullanıcıya haber verilir.

## Kapsam: üç alan (yeni tarzda baştan)
1. **Spinjitzu Manastırı** dağı ve tepeye yalnız merdivenle çıkış (sahanlıklar, fenerler, torii).
2. Dağın dibindeki **pirinç tarlaları köyü** (teraslar, su, köy evleri).
3. **Ninjago Şehri**'nin eski mahallesinden bir kanal sokağı.
Yerleşim önceki tasarımdaki konumlarda kalır.

## İsimler
Dizideki orijinal isimler, **Türkçe dublajdaki halleriyle** (oyun Türkçe). Uydurma isimler
(Neokent, Kasırga Manastırı, Kızılfener, Karanlık Ada vb.) dizideki karşılıklarıyla değişir;
dublaj karşılığı bulunamayan yer adı Türkçe çeviriyle yazılır. İsim değişikliği oyundaki tüm
metinlere (harita, diyalog, menü) uygulanır.

## Üretim yolu
- Modeller kullanıcının Blender'ında (bağlı) üretilir: LDraw parçaları (`ld.py`), gerekirse kendi
  modelleme; GLB olarak `godot/assets/` altına, her yapı için yakın model + uzak sade vekil (LOD).
- Referanslar internetten Claude tarafından bulunur (dizi görüntüleri, set fotoğrafları).
- Arazi tarzı Godot gölgelendiricisi + uçurum/kaya için tuğla basamaklı modeller.

## Kalite güvencesi ("hatalı bir yer görmek istemiyorum")
- Her yapı Blender'da en az 6 açıdan + oyunda gündüz/gün batımı/gece görüntülenip incelenir:
  havada kalan/gömülen parça, boşluk, iç içe geçme, ölçü (kapı 2,2 m, minifig boyuna oranlı), yanlış renk.
- Bot sınamaları (merdivenden çıkış/iniş, düşmeme, su yüksekliği, sokak yürünebilir, kapılar).
- Performans: `--olcum` takılma 0; 60 FPS ölçümü kullanıcının bilgisayarında deneme sürümüyle yapılır.

## Hedef dışı
NPC, araç, bütün ada (onaydan sonra), iç mekân içerikleri, sürüm (yalnız kullanıcı "yayınla" deyince).

## Kurucuya kalanlar
Parça seçimi, LOD mesafeleri, hazır model seçimi, arazi gölgelendiricisi ayrıntısı.
