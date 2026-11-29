extends RefCounted
class_name Mats
## Ortak yapı malzemeleri kütüphanesi (stil rehberi: docs/stil-rehberi.md).
## Bütün yapılar aynı kaynaktan malzeme alır → manastır, köy ve Eski Şehir aynı dünyadan görünür.
## Dokular dünya koordinatında üç yönlü (triplanar): her yüzeyde aynı doku yoğunluğu, UV derdi yok.
## Renk tonu: dizinin canlı renkleri doku ayrıntısıyla çarpılır (ör. kırmızı boyalı ahşap = ahşap × kırmızı).

## anahtar → [doku tekrar boyu (m), pürüz, normal şiddeti]
const SPEC := {
	"ahsap": [1.6, 0.75, 1.0], "ahsap_eski": [1.8, 0.85, 1.0], "kiremit": [1.4, 0.6, 1.2], "kiremit_kil": [1.6, 0.7, 1.2],
	"tas_duvar": [2.4, 0.9, 1.2], "arnavut": [2.0, 0.85, 1.0], "kaldirim": [2.2, 0.8, 0.8], "siva": [2.5, 0.92, 0.6],
	"bambu": [1.2, 0.6, 0.9], "metal": [1.5, 0.55, 0.8], "granit": [1.5, 0.4, 0.6], "tugla": [1.8, 0.85, 1.0],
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
