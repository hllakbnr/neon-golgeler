extends "res://scripts/models/kit.gd"
## Eski Şehir — kanal sokağı (özgün tasarım). Huş Deresi sokağın ortasından taş duvarlı düz bir kanal olarak akar.
## Kanalın iki yanında taş rıhtım, kiraz ve akçaağaçlar, fenerler; arkasında iki katlı, kırmızı ahşap direkli,
## kafes cepheli dükkân evleri (yeşil-gri kiremit çatı, altın süs, asılı tabelalar). Ortada taş kemer köprü,
## doğuda ahşap yaya köprüsü; sokak uçlarında ahşap mahalle kapıları.
## Yerel +x: kanal boyu (dere akışı), z: kanalın karşısı (kanal ekseni z = 0). Taban y = 0 = sokak düzeyi.

const LEN := 260.0          # sokak boyu (Eski Şehir düzlüğü)
const CANAL := 8.5          # kanal yarı genişliği (world.json canal_w / 2)
const STREET := [9.4, 20.0] # rıhtım + sokak (kanal ekseninden uzaklık)
const BRIDGES := [0.0, 78.0]
const ROOF := Color(0.27, 0.37, 0.34)
const REDWOOD := Color(0.72, 0.18, 0.12)
const GOLDC := Color(0.9, 0.72, 0.3)
const SHOPS := ["ÇAY", "ERİŞTE", "FENER", "BAHARAT", "KUMAŞ", "DEMİRCİ", "TATLI", "ŞİFACI", "ÇÖMLEK", "KİTAP", "OYUNCAK", "BALIK", "PİRİNÇ", "HAN"]

var rng := RandomNumberGenerator.new()
var dark: Material
var red: Material
var plaster: Material
var stone: Material
var paving: Material
var gold: Material


func views() -> Dictionary:
	return {"kanal": [Vector3(-60, 6, 4), Vector3(20, 3, 0), 55.0], "sokak": [Vector3(-40, 1.7, 15), Vector3(10, 3, 18), 60.0],
		"kus": [Vector3(60, 70, 120), Vector3(0, 0, 0), 45.0]}


func build() -> void:
	rng.seed = 51
	view_range = 2500.0
	dark = _lib("ahsap_eski", Color(0.2, 0.13, 0.09))
	red = _lib("ahsap", REDWOOD)
	plaster = _lib("siva", Color(0.88, 0.85, 0.78))
	stone = _lib("tas_duvar", Color(0.6, 0.58, 0.54))
	paving = _lib("arnavut", Color(0.62, 0.6, 0.56))
	gold = _m("es_gold", GOLDC, 0.35, 0.7)
	var half := LEN * 0.5
	for sz in [-1.0, 1.0]:
		# kanal duvarı (su yüzeyinin 3.6 m altından sokağın 0.45 m üstüne), rıhtım ve sokak taşı
		# kanal duvarı ve kenar taşı köprü ağızlarında kesilir
		var cuts := [[-half, BRIDGES[0] - 2.3], [BRIDGES[0] + 2.3, BRIDGES[1] - 1.7], [BRIDGES[1] + 1.7, half]]
		for c in cuts:
			var a: float = c[0]
			var e: float = c[1]
			_box(Vector3(e - a, 4.05, 1.2), Vector3((a + e) * 0.5, -1.58, sz * (CANAL + 0.4)), stone)
			_box(Vector3(e - a, 0.2, 1.5), Vector3((a + e) * 0.5, 0.5, sz * (CANAL + 0.45)), _lib("granit", Color(0.66, 0.64, 0.6)))
		nocollide = true
		for b in BRIDGES:
			_box(Vector3(5.0, 4.05, 1.2), Vector3(b, -1.6, sz * (CANAL + 0.4)), stone)
		nocollide = false
		# sokak taşı (yürünür): altında kanal yatağının ızgara eğimi kalır
		# (uçlarda düzlüğün dışına 8 m taşar: yatak oyuğunun ızgara eğimi sınırda da örtülür)
		_box(Vector3(LEN + 16.0, 0.4, STREET[1] - STREET[0] + 0.4), Vector3(0, -0.12, sz * (STREET[0] + STREET[1]) * 0.5), paving)
		# rıhtım: ağaç ve fenerler sırayla
		var x := -half + 8.0
		var k := 0
		while x < half - 4.0:
			var bridge_near := false
			for b in BRIDGES:
				if absf(x - b) < 7.0:
					bridge_near = true
			if not bridge_near:
				if k % 2 == 0:
					_tree("sakura" if k % 4 == 0 else "akcaagac", Vector3(x, 0, sz * 11.6), rng.randf_range(7.0, 9.0))
				else:
					_post_lantern(Vector3(x, 0, sz * 11.0), k % 4 == 1)
			x += 9.0
			k += 1
		# evler
		var hx := -half + 6.0
		var n := 0
		while hx < half - 10.0:
			var w := rng.randf_range(11.0, 14.0)
			_house(Vector3(hx + w * 0.5, 0, sz * STREET[1]), sz, w, n + (0 if sz < 0 else 7))
			hx += w + rng.randf_range(1.8, 3.0)
			n += 1
		# mahalle kapıları (sokak uçları)
		for ex in [-1.0, 1.0]:
			_street_gate(Vector3(ex * (half - 2.0), 0, sz * (STREET[0] + STREET[1]) * 0.5))
	_arch_bridge(BRIDGES[0])
	_foot_bridge(BRIDGES[1])
	spawn = Vector3(0, 0.3, 15)
	finalize()


func _house(front: Vector3, sz: float, w: float, idx: int) -> void:
	## iki katlı dükkân evi; ön cephe kanala (−sz yönüne) bakar. Yerel düğüm: +z ön cephe yönü.
	var d := rng.randf_range(10.0, 12.0)
	var n := _node(front + Vector3(0, 0, sz * d * 0.5), 0.0 if sz < 0 else PI)
	var fh := 3.4
	_box(Vector3(w + 0.4, 0.4, d + 0.4), Vector3(0, 0.2, 0), stone, n)
	# gövde: alt kat koyu ahşap, üst kat sıva
	_box(Vector3(w, fh, d), Vector3(0, 0.4 + fh * 0.5, 0), dark, n)
	_box(Vector3(w, fh - 0.4, d - 0.6), Vector3(0, 0.4 + fh * 1.5 - 0.2, -0.3), plaster, n)
	# kırmızı köşe direkleri ve kat kirişi
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.38, fh * 2 + 0.2, 0.38), Vector3(sx * (w * 0.5 - 0.1), 0.4 + fh, d * 0.5 - 0.1), red, n)
	_box(Vector3(w + 0.3, 0.3, 0.45), Vector3(0, 0.4 + fh, d * 0.5 - 0.05), red, n)
	# alt kat: kafes cephe (koshi) + ortada açık dükkân girişi, perde (noren)
	detail = true
	var bars := int(w / 0.22)
	for i in bars:
		var bx := -w * 0.5 + 0.4 + i * (w - 0.8) / bars
		if absf(bx) < 1.4:
			continue
		_box(Vector3(0.06, 2.4, 0.08), Vector3(bx, 0.4 + 1.25, d * 0.5 + 0.06), dark, n)
	var cloth := _m("es_noren_%d" % (idx % 3), [Color(0.15, 0.22, 0.42), Color(0.55, 0.12, 0.1), Color(0.2, 0.3, 0.22)][idx % 3], 0.9)
	for c in 3:
		_box(Vector3(0.88, 1.0, 0.04), Vector3(-0.95 + c * 0.95, 0.4 + 2.15, d * 0.5 + 0.25), cloth, n)
	detail = false
	_box(Vector3(2.8, 2.6, 0.1), Vector3(0, 0.4 + 1.3, d * 0.5 - 0.2), _shoji("es_shoji", 0.6), n)
	# kat arası saçak ve üst kat ahşap balkon
	_roof(w, 0.4, 0.5, 0.0, 0.1, _node(Vector3(0, 0, d * 0.5 + 0.6), 0.0, n), 0.4 + fh - 0.1, ROOF, 0.0, false)
	if idx % 2 == 0:
		_box(Vector3(w - 1.0, 0.12, 1.0), Vector3(0, 0.4 + fh + 0.45, d * 0.5 + 0.2), red, n)
		detail = true
		for i in int(w / 0.6):
			_box(Vector3(0.05, 0.9, 0.05), Vector3(-w * 0.5 + 0.8 + i * 0.6, 0.4 + fh + 0.95, d * 0.5 + 0.65), red, n)
		detail = false
		_box(Vector3(w - 1.0, 0.08, 0.1), Vector3(0, 0.4 + fh + 1.4, d * 0.5 + 0.65), red, n)
	else:
		detail = true
		for i in 3:
			_box(Vector3(1.4, 0.7, 0.06), Vector3(-w * 0.3 + i * w * 0.3, 0.4 + fh + 1.6, d * 0.5 - 0.27), _shoji("es_win", 0.4), n)
		detail = false
	# çatı + altın mahya süsleri
	_roof(w, d, 2.0 + w * 0.06, 1.2, 0.45, n, 0.4 + fh * 2, ROOF)
	detail = true
	_sphere(0.3, Vector3(0, 0.4 + fh * 2 + 2.0 + w * 0.06 + 0.6, 0), gold, n, 0.6, 8)     # mahya ortasında altın top
	detail = false
	# tabela: dikey ahşap levha, altın yazı; kapı yanında kırmızı fenerler
	var shop: String = SHOPS[idx % SHOPS.size()]
	var sign_n := _node(Vector3(w * 0.5 - 1.2, 0.4 + fh + 0.2, d * 0.5 + 0.9), 0.0, n)
	_box(Vector3(0.9, 2.6, 0.12), Vector3(0, 0, 0), dark, sign_n)
	_box(Vector3(1.1, 0.1, 0.2), Vector3(0, 1.35, 0), gold, sign_n)
	var t := n.transform * sign_n.transform
	var lbl := _label("\n".join(shop.split("")), t * Vector3(0, 0, 0.08), GOLDC, 64, 0.008, n.rotation.y)
	lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	lbl.line_spacing = -6
	for sx in [-1.0, 1.0]:
		_lantern(Vector3(sx * 1.7, 0.4 + 2.75, d * 0.5 + 0.55), n, Color(0.95, 0.14, 0.08), 0.28)
	if idx % 3 == 0:
		_light(Vector3(0, 0.4 + 2.6, d * 0.5 + 1.4), Color(1.0, 0.6, 0.35), 1.8, 10.0, n)


func _post_lantern(p: Vector3, lit: bool) -> void:
	## rıhtım feneri: taş ayak, ahşap direk, kâğıt kutu, küçük çatı
	_box(Vector3(0.6, 0.4, 0.6), p + Vector3(0, 0.2, 0), stone)
	_box(Vector3(0.18, 2.4, 0.18), p + Vector3(0, 1.6, 0), dark)
	detail = true
	_box(Vector3(0.5, 0.6, 0.5), p + Vector3(0, 3.0, 0), _emis("es_paper", Color(1.0, 0.75, 0.45), 1.6, Color(0.98, 0.92, 0.8)))
	detail = false
	_prism(Vector3(0.8, 0.3, 0.8), p + Vector3(0, 3.45, 0), dark)
	if lit:
		_light(p + Vector3(0, 3.0, 0), Color(1.0, 0.68, 0.4), 1.4, 9.0)


func _tree(kind: String, p: Vector3, hgt: float) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = TreeKit.mesh(kind, int(absf(p.x)) % 3, 0)
	mi.set_meta("keep", true)
	mi.position = p
	mi.rotation.y = fposmod(p.x * 0.37, TAU)
	mi.scale = Vector3.ONE * hgt
	mi.visibility_range_end = 900.0
	add_child(mi)


func _street_gate(c: Vector3) -> void:
	## mahalle kapısı (kido): iki direk, üst kiriş, küçük çatı; açıklık sokak boyunca 9 m, kiriş altı 3.9 m
	var n := _node(c, PI * 0.5)
	var span := (STREET[1] - STREET[0]) * 0.5 - 0.2
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.36, 4.4, 0.36), Vector3(sx * span, 2.2, 0), red, n)
		_box(Vector3(0.6, 0.4, 0.6), Vector3(sx * span, 0.2, 0), stone, n)
	_box(Vector3(span * 2 + 1.0, 0.32, 0.4), Vector3(0, 4.15, 0), dark, n)
	_box(Vector3(span * 2, 0.22, 0.26), Vector3(0, 3.95, 0), red, n)
	_roof(span * 2 + 0.6, 1.2, 0.6, 0.4, 0.15, n, 4.3, ROOF, 0.0, true)
	for sx in [-1.0, 1.0]:
		_lantern(Vector3(sx * (span - 0.6), 3.4, 0.4), n, Color(0.95, 0.14, 0.08), 0.3)


func _arch_bridge(x: float) -> void:
	## taş kemer köprü: tepesi sokaktan 1.3 m yüksek; basamaksız yumuşak eğim (çarpışma: eğik dilimler)
	var L := (STREET[0] + 3.0) * 2.0
	var segs := 14
	var pts: Array[Vector3] = []
	for i in segs + 1:
		var t := float(i) / segs
		var z := -L * 0.5 + L * t
		pts.append(Vector3(x, 0.08 + 1.3 * sin(PI * t), z))
	var deck := _lib("granit", Color(0.68, 0.66, 0.62))
	for i in segs:
		var a := pts[i]
		var b := pts[i + 1]
		var mid := (a + b) * 0.5
		var mi := _box(Vector3(4.6, 0.5, a.distance_to(b) + 0.06), mid - Vector3(0, 0.25, 0), deck)
		mi.basis = Basis.looking_at((b - a).normalized(), Vector3.UP)
		mi.position = mid - mi.basis.y * 0.25
		for sx in [-1.0, 1.0]:
			var r := _box(Vector3(0.45, 0.85, a.distance_to(b) + 0.06), mid, stone)
			r.basis = mi.basis
			r.position = mid + Vector3(sx * 2.5, 0, 0) + mi.basis.y * 0.42
	# kemer gövdesi (görsel): suyun üstünde yarım halka
	nocollide = true
	_torus(CANAL - 0.6, CANAL + 0.9, Vector3(x, -3.2, 0), stone, null, Vector3(0, 0, PI * 0.5)).scale = Vector3(0.45, 3.0, 1)
	nocollide = false
	for sz in [-1.0, 1.0]:
		_stone_post(Vector3(x - 2.5, 0, sz * L * 0.5))
		_stone_post(Vector3(x + 2.5, 0, sz * L * 0.5))


func _stone_post(p: Vector3) -> void:
	_box(Vector3(0.6, 1.4, 0.6), p + Vector3(0, 0.7, 0), stone)
	_sphere(0.32, p + Vector3(0, 1.55, 0), _lib("granit", Color(0.66, 0.64, 0.6)), null, 0.5, 8)


func _foot_bridge(x: float) -> void:
	## ahşap yaya köprüsü: düz döşeme, kırmızı korkuluk
	var L := (CANAL + 2.0) * 2.0
	_box(Vector3(3.2, 0.25, L), Vector3(x, 0.2, 0), _lib("ahsap", Color(0.5, 0.36, 0.24)))
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.14, 0.12, L), Vector3(x + sx * 1.5, 1.05, 0), red)
		detail = true
		for i in 7:
			_box(Vector3(0.14, 1.0, 0.14), Vector3(x + sx * 1.5, 0.6, -L * 0.5 + 0.4 + i * (L - 0.8) / 6.0), red)
		detail = false
