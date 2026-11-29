extends RefCounted
class_name Mats
## Ortak yapı malzemeleri kütüphanesi (stil rehberi: docs/stil-rehberi.md).
## Bütün yapılar aynı kaynaktan malzeme alır → manastır, köy ve Eski Şehir aynı dünyadan görünür.
## Dokular dünya koordinatında üç yönlü (triplanar): her yüzeyde aynı doku yoğunluğu, UV derdi yok.
## Renk tonu: verilen ton yüzeyin ortalama rengi olur; doku yalnız ayrıntıyı verir (ör. kırmızı boyalı ahşap = kırmızı + ahşap damarı).

## anahtar → [doku tekrar boyu (m), pürüz, normal şiddeti]
const SPEC := {
	"ahsap": [1.6, 0.75, 1.0], "ahsap_eski": [1.8, 0.85, 1.0], "kiremit": [1.4, 0.6, 1.2], "kiremit_kil": [1.6, 0.7, 1.2],
	"tas_duvar": [2.4, 0.9, 1.2], "arnavut": [2.0, 0.85, 1.0], "kaldirim": [2.2, 0.8, 0.8], "siva": [2.5, 0.92, 0.6],
	"bambu": [1.2, 0.6, 0.9], "metal": [1.5, 0.55, 0.8], "granit": [1.5, 0.4, 0.6], "tugla": [1.8, 0.85, 1.0],
}
## dokuların ortalama rengi (doğrusal) — ton verildiğinde yüzeyin ortalaması tona eşitlenir (test_mats.gd doğrular)
const MEAN := {
	"ahsap": Color(0.191, 0.099, 0.041), "ahsap_eski": Color(0.08, 0.057, 0.043), "kiremit": Color(0.285, 0.187, 0.091),
	"kiremit_kil": Color(0.299, 0.083, 0.025), "tas_duvar": Color(0.204, 0.189, 0.161), "arnavut": Color(0.272, 0.221, 0.142),
	"kaldirim": Color(0.179, 0.125, 0.085), "siva": Color(0.27, 0.244, 0.197), "bambu": Color(0.235, 0.147, 0.087),
	"metal": Color(0.05, 0.074, 0.034), "granit": Color(0.076, 0.077, 0.077), "tugla": Color(0.274, 0.136, 0.083),
}
const NAMES := ["ahsap", "ahsap_eski", "kiremit", "kiremit_kil", "tas_duvar", "arnavut", "kaldirim", "siva", "bambu", "metal", "granit", "tugla"]

static var _cache := {}
static var _man = null


static func _entry(key: String) -> Dictionary:
	if _man == null:
		_man = {}
		if FileAccess.file_exists("res://assets/manifest.json"):
			_man = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manifest.json"))
	return (_man as Dictionary).get("mats", {}).get(key, {})


## Ortak malzeme: aynı (anahtar, ton) için hep aynı nesne döner (çizim grupları birleşir)
static func get_mat(key: String, tint := Color.WHITE) -> StandardMaterial3D:
	var ck := key + "|" + tint.to_html()
	if _cache.has(ck):
		return _cache[ck]
	var sp: Array = SPEC.get(key, [2.0, 0.85, 1.0])
	var m := StandardMaterial3D.new()
	m.albedo_color = tint
	m.roughness = sp[1]
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE / float(sp[0])
	m.uv1_triplanar_sharpness = 4.0
	var e := _entry(key)
	if e.has("diff") and ResourceLoader.exists(e.diff):
		m.albedo_texture = load(e.diff)
		if tint != Color.WHITE and MEAN.has(key):
			# ton = istenen ortalama renk: doku ayrıntısı korunur, ortalaması tona çekilir (koyu doku da açık taşa döner)
			var mn: Color = MEAN[key]
			var tl := tint.srgb_to_linear()
			m.albedo_color = Color(tl.r / mn.r, tl.g / mn.g, tl.b / mn.b).linear_to_srgb()
	if e.has("nor") and ResourceLoader.exists(e.nor):
		m.normal_enabled = true
		m.normal_texture = load(e.nor)
		m.normal_scale = sp[2]
	if e.has("rough") and ResourceLoader.exists(e.rough):
		m.roughness_texture = load(e.rough)
		m.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
	if key == "metal":
		m.metallic = 0.6
	_cache[ck] = m
	return m
