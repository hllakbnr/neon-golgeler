extends "res://scripts/models/kit.gd"
## Pirinç Tarlaları Köyü — Kasırga Manastırı kulesinin eteğinde, teraslı tarlaların yanında çiftçi köyü (özgün tasarım).
## Çevresi alçak ahşap çit; doğu kapısı merdivene giden patikaya, batı kapısı kıyı yoluna açılır.
## Ortada taş meydan, kuyu ve köy ağasının iki katlı evi; sokak boyunca beyaz sıvalı, koyu ahşap çatkılı çiftlik evleri,
## ambar (kura), pirinç kurutma iskeleleri, küçük türbe ve torii. Yerel +x: doğu (merdiven yönü). Taban y = 0.

const GATES := [Vector3(-54, 0, 0), Vector3(54, 0, 0)]   # kapı ortaları (yerel)
const R := 54.0                                            # çit yarıçapı
const ROOF := Color(0.25, 0.32, 0.31)                      # stil rehberi: yeşil-gri kiremit (koyu)
const REDWOOD := Color(0.72, 0.18, 0.12)

var rng := RandomNumberGenerator.new()
var wood: Material
var post: Material
var plaster: Material
var stone: Material
var gravel: Material


func views() -> Dictionary:
	return {"kus": [Vector3(70, 55, 80), Vector3(0, 2, 0), 45.0], "sokak": [Vector3(-50, 2.0, 1.5), Vector3(10, 3, -2), 60.0],
		"dogu": [Vector3(72, 3, 10), Vector3(0, 4, 0), 55.0]}


func build() -> void:
	rng.seed = 31
	view_range = 2500.0
	wood = _lib("ahsap", Color(0.42, 0.29, 0.18))
	post = _lib("ahsap_eski", Color(0.22, 0.15, 0.1))
	plaster = _lib("siva", Color(0.86, 0.83, 0.75))
	stone = _lib("tas_duvar", Color(0.58, 0.56, 0.52))
	gravel = _lib("arnavut", Color(0.6, 0.56, 0.48))
	# sokak (batı kapısı → doğu kapısı) ve meydan
	nocollide = true
	_box(Vector3(R * 2 + 14, 0.08, 5.0), Vector3(0, 0.04, 0), gravel)
	_cyl(10.0, 0.1, Vector3(0, 0.05, 0), _lib("kaldirim", Color(0.62, 0.6, 0.56)), null, 32)
	nocollide = false
	_well(Vector3(7.5, 0, -8.0))
	for sx in [-1.0, 1.0]:
		_stone_lantern(Vector3(sx * 6.5, 0, 7.0))
	# evler: kuzey sırası (+z'ye, sokağa bakar) ve güney sırası
	var north := [[-38.0, -17.0, 0], [-19.0, -19.0, 1], [0.0, -24.0, 2], [21.0, -19.0, 1], [39.0, -16.0, 0]]
	var south := [[-37.0, 17.0, 1], [-16.0, 19.0, 0], [16.0, 19.0, 3], [36.0, 17.0, 0]]
	var k := 0
	for s in north:
		_building(Vector3(s[0], 0, s[1]), PI, int(s[2]), k)
		k += 1
	for s in south:
		_building(Vector3(s[0], 0, s[1]), 0.0, int(s[2]), k)
		k += 1
	# pirinç kurutma iskeleleri (güneyde, çitin içinde)
	for i in 3:
		_drying_rack(Vector3(-8.0 + i * 8.5, 0, 33.0), 0.0)
	_drying_rack(Vector3(-30.0, 0, 34.0), 0.25)
	# türbe (kuzeydoğu köşesi)
	_shrine(Vector3(32.0, 0, -36.0), -0.6)
	# çit ve kapılar
	_fence()
	for g in GATES:
		_gate(g as Vector3)
	# fener ipi sokak boyunca
	_lantern_string(Vector3(-30, 4.4, -3.2), Vector3(-6, 4.4, -3.2))
	_lantern_string(Vector3(6, 4.4, 3.2), Vector3(30, 4.4, 3.2))
	# bostanlar (evlerin arkasında) ve ağaçlar
	for g in [[Vector3(-28, 0, -36), 0.1], [Vector3(-5, 0, -40), -0.05], [Vector3(-36, 0, 32), 0.2], [Vector3(26, 0, 36), -0.15]]:
		_garden(g[0], g[1])
	for t in [["sakura", Vector3(-9, 0, -12), 7.5], ["sakura", Vector3(11, 0, 12), 7.0], ["sakura", Vector3(-46, 0, 8), 8.0],
			["sakura", Vector3(45, 0, -9), 7.0], ["cam", Vector3(-30, 0, -44), 15.0], ["yuvarlak", Vector3(8, 0, -44), 11.0],
			["yuvarlak", Vector3(44, 0, 28), 10.0], ["cam", Vector3(-46, 0, -24), 14.0]]:
		_tree(String(t[0]), t[1], t[2])
	spawn = Vector3(62, 0.3, 0)
	finalize()


func _building(p: Vector3, yaw: float, kind: int, idx: int) -> void:
	## kind 0: çiftlik evi · 1: verandalı ev · 2: köy ağasının iki katlı evi · 3: ambar (kura)
	var n := _node(p, yaw)
	var w: float = [10.0, 9.0, 14.0, 7.0][kind] + rng.randf_range(-0.6, 0.6)
	var d: float = [7.5, 7.0, 9.5, 6.0][kind]
	var floors := 2 if kind == 2 else 1
	var fh := 3.2
	var base := 0.55
	_box(Vector3(w + 0.8, base, d + 0.8), Vector3(0, base * 0.5, 0), stone, n)
	var wall_h := fh * floors
	if kind == 3:
		# ambar: kalın beyaz duvar, koyu taban kuşağı, küçük tek pencere
		_box(Vector3(w, wall_h + 0.6, d), Vector3(0, base + (wall_h + 0.6) * 0.5, 0), plaster, n)
		_box(Vector3(w + 0.08, 1.1, d + 0.08), Vector3(0, base + 0.55, 0), _lib("kiremit", Color(0.22, 0.23, 0.25)), n)
		_box(Vector3(1.6, 2.2, 0.2), Vector3(0, base + 1.1, -d * 0.5 - 0.05), post, n)
		_roof(w, d, 1.8, 0.8, 0.3, n, base + wall_h + 0.6, ROOF)
		return
	# çatkı: köşe ve ara dikmeler, yatay kirişler; arada sıva
	_box(Vector3(w - 0.1, wall_h, d - 0.1), Vector3(0, base + wall_h * 0.5, 0), plaster, n)
	var cols := int(w / 2.2)
	for i in cols + 1:
		var x: float = -w * 0.5 + w * i / cols
		for sz in [-1.0, 1.0]:
			_box(Vector3(0.24, wall_h, 0.24), Vector3(x, base + wall_h * 0.5, sz * d * 0.5), post, n)
	for f in floors + 1:
		var y := base + f * fh - (0.1 if f == floors else 0.0)
		for sz in [-1.0, 1.0]:
			_box(Vector3(w + 0.2, 0.22, 0.26), Vector3(0, y, sz * d * 0.5), post, n)
		for sx in [-1.0, 1.0]:
			_box(Vector3(0.26, 0.22, d + 0.2), Vector3(sx * w * 0.5, y, 0), post, n)
	# ön cephe (yerel -z: sokak tarafı): sürgülü kâğıt kapılar, yanlarda pencere
	detail = true
	for i in range(1, cols - 1):
		var x: float = -w * 0.5 + w * (i + 0.5) / cols
		_box(Vector3(w / cols - 0.3, 2.1, 0.08), Vector3(x, base + 1.15, -d * 0.5 - 0.06), _shoji("pk_shoji", 0.45), n)
	detail = false
	# veranda (engawa)
	if kind != 0:
		_box(Vector3(w, 0.18, 1.3), Vector3(0, base + 0.25, -d * 0.5 - 0.75), wood, n)
		for i in cols + 1:
			_box(Vector3(0.18, 0.5, 0.18), Vector3(-w * 0.5 + w * i / cols, base * 0.5, -d * 0.5 - 1.3), post, n)
	if floors == 2:
		# ikinci kat saçağı: kat arası küçük çatı
		_roof(w, d, 0.9, 1.1, 0.25, n, base + fh, ROOF, 0.0, false)
	_roof(w, d, 1.7 + w * 0.09, 1.1, 0.45, n, base + wall_h, ROOF)
	_lantern(Vector3(w * 0.32, base + 2.5, -d * 0.5 - 0.9), n, Color(0.95, 0.15, 0.08), 0.26)
	if idx % 3 == 0:
		_light(Vector3(w * 0.32, base + 2.3, -d * 0.5 - 1.6), Color(1.0, 0.6, 0.35), 1.6, 9.0, n)


func _well(p: Vector3) -> void:
	_cyl(1.3, 0.9, p + Vector3(0, 0.45, 0), stone, null, 16)
	nocollide = true
	_cyl(1.05, 0.05, p + Vector3(0, 0.86, 0), _m("pk_water", Color(0.08, 0.1, 0.1), 0.05), null, 16)
	nocollide = false
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.2, 2.6, 0.2), p + Vector3(sx * 1.2, 1.3, 0), post)
	_box(Vector3(2.8, 0.2, 0.25), p + Vector3(0, 2.5, 0), post)
	_roof(3.2, 2.2, 0.6, 0.3, 0.15, _node(p), 2.6, ROOF, 0.0, false)


func _stone_lantern(p: Vector3) -> void:
	var g := _lib("granit", Color(0.6, 0.58, 0.55))
	_cyl(0.45, 0.25, p + Vector3(0, 0.125, 0), g, null, 6)
	_cyl(0.15, 0.9, p + Vector3(0, 0.7, 0), g, null, 6)
	_cyl(0.4, 0.16, p + Vector3(0, 1.23, 0), g, null, 6, 0.36)
	detail = true
	_cyl(0.27, 0.42, p + Vector3(0, 1.52, 0), _emis("pk_fire", Color(1.0, 0.62, 0.3), 2.0, Color(1.0, 0.8, 0.5)), null, 6)
	detail = false
	_cyl(0.62, 0.34, p + Vector3(0, 1.9, 0), g, null, 6, 0.12)


func _drying_rack(p: Vector3, yaw: float) -> void:
	## hazakake: iki ayak, iki yatay sırık, üstünde asılı altın sarısı pirinç demetleri
	var n := _node(p, yaw)
	for sx in [-3.0, 3.0]:
		_box(Vector3(0.14, 2.4, 0.14), Vector3(sx, 1.2, 0), post, n)
	_box(Vector3(6.6, 0.1, 0.1), Vector3(0, 2.0, 0), post, n)
	_box(Vector3(6.6, 0.1, 0.1), Vector3(0, 1.3, 0), post, n)
	detail = true
	var straw := _lib("bambu", Color(0.82, 0.68, 0.36))
	for i in 11:
		var x := -2.7 + i * 0.54
		_prism(Vector3(0.5, 0.75, 0.35), Vector3(x, 1.68, 0), straw, n, Vector3(PI, 0, 0))
	detail = false


func _shrine(p: Vector3, yaw: float) -> void:
	## hokora: taş kaide üstünde küçük ahşap türbe; önünde kırmızı torii
	var n := _node(p, yaw)
	_box(Vector3(2.4, 0.8, 2.0), Vector3(0, 0.4, 0), stone, n)
	_box(Vector3(1.4, 1.2, 1.1), Vector3(0, 1.4, 0), wood, n)
	_roof(1.4, 1.1, 0.5, 0.35, 0.15, n, 2.0, ROOF, 0.0, false)
	var red := _lib("ahsap", REDWOOD)
	for sx in [-1.0, 1.0]:
		_cyl(0.13, 2.8, Vector3(sx * 1.2, 1.4, 3.2), red, n, 10)
	_box(Vector3(3.4, 0.2, 0.3), Vector3(0, 2.85, 3.2), _lib("ahsap", Color(0.1, 0.09, 0.09)), n)
	_box(Vector3(2.9, 0.16, 0.18), Vector3(0, 2.35, 3.2), red, n)


func _fence() -> void:
	## alçak ahşap çit: 24 köşeli halka, kapılarda açık
	var pts: Array = []
	for k in 24:
		pts.append(Vector3(cos(TAU * k / 24.0) * R, 0, sin(TAU * k / 24.0) * R))
	var runs := [[Vector3(R, 0, 2.7)], [Vector3(-R, 0, -2.7)]]
	for k in range(1, 12):
		runs[0].append(pts[k])
	runs[0].append(Vector3(-R, 0, 2.7))
	for k in range(13, 24):
		runs[1].append(pts[k])
	runs[1].append(Vector3(R, 0, -2.7))
	for run in runs:
		for i in (run as Array).size() - 1:
			var a: Vector3 = run[i]
			var b: Vector3 = run[i + 1]
			_box(Vector3(0.2, 1.3, 0.2), a + Vector3(0, 0.65, 0), post)
			var segs := int(ceil(a.distance_to(b) / 2.4))
			for s in range(1, segs):
				var q := a.lerp(b, float(s) / segs)
				detail = true
				_box(Vector3(0.12, 1.1, 0.12), q + Vector3(0, 0.55, 0), post)
				detail = false
			_path([a + Vector3(0, 1.05, 0), b + Vector3(0, 1.05, 0)], 0.1, 0.12, wood)
			_path([a + Vector3(0, 0.5, 0), b + Vector3(0, 0.5, 0)], 0.1, 0.12, wood)
		_box(Vector3(0.2, 1.3, 0.2), (run[run.size() - 1] as Vector3) + Vector3(0, 0.65, 0), post)


func _gate(g: Vector3) -> void:
	## köy kapısı: iki kalın dikme, üstte kiriş ve küçük kiremit çatı; açıklık 5 m, kiriş altı 3.8 m
	var n := _node(g, PI * 0.5)
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.4, 4.3, 0.4), Vector3(sx * 2.7, 2.15, 0), post, n)
		_box(Vector3(0.6, 0.5, 0.6), Vector3(sx * 2.7, 0.25, 0), stone, n)
	_box(Vector3(6.6, 0.35, 0.45), Vector3(0, 4.05, 0), _lib("ahsap", REDWOOD), n)
	_box(Vector3(5.6, 0.25, 0.3), Vector3(0, 3.55, 0), post, n)
	_roof(6.4, 1.3, 0.7, 0.5, 0.2, n, 4.25, ROOF, 0.0, true)
	for sx in [-1.0, 1.0]:
		_lantern(Vector3(sx * 2.7, 3.2, 0.5), n, Color(0.95, 0.15, 0.08), 0.28)
	_light(Vector3(0, 3.0, 1.2), Color(1.0, 0.6, 0.35), 1.8, 10.0, n)


func _lantern_string(a: Vector3, b: Vector3) -> void:
	## sarkan ip üstünde kırmızı kâğıt fenerler
	var k := int(a.distance_to(b) / 2.4)
	var prev := a
	var was := detail
	detail = true
	for i in k + 1:
		var t := float(i) / maxi(k, 1)
		var q := a.lerp(b, t) + Vector3.DOWN * sin(PI * t) * 0.8
		if i > 0:
			_path([prev, q], 0.03, 0.03, _m("dark", DARK))
		prev = q
		if i > 0 and i < k:
			_lantern(q + Vector3(0, -0.35, 0), null, Color(0.95, 0.15, 0.08), 0.24)
	detail = was


func _garden(p: Vector3, yaw: float) -> void:
	## bostan: koyu toprak tarhlar, üstünde sıra sıra yeşillik, çevresinde alçak bambu çit
	var n := _node(p, yaw)
	var soil := _lib("kaldirim", Color(0.30, 0.22, 0.15))
	var leaf := _m("pk_leaf", Color(0.24, 0.42, 0.14), 0.8)
	nocollide = true
	for r in 5:
		var z := -4.0 + r * 2.0
		_box(Vector3(9.0, 0.3, 1.2), Vector3(0, 0.15, z), soil, n)
		detail = true
		for c in 12:
			_sphere(0.28, Vector3(-4.2 + c * 0.76, 0.38, z), leaf, n, 0.4, 6)
		detail = false
	nocollide = false
	var bam := _lib("bambu", Color(0.62, 0.55, 0.36))
	for e in [[Vector3(0, 0.45, -5.4), Vector3(10.4, 0.08, 0.08)], [Vector3(0, 0.45, 5.4), Vector3(10.4, 0.08, 0.08)],
			[Vector3(-5.2, 0.45, 0), Vector3(0.08, 0.08, 10.8)], [Vector3(5.2, 0.45, 0), Vector3(0.08, 0.08, 10.8)]]:
		detail = true
		_box(e[1], e[0], bam, n)
		detail = false


func _tree(kind: String, p: Vector3, hgt: float) -> void:
	## dünyadaki ağaçlarla aynı TreeKit ağacı (köyün içi, yakın ayrıntı)
	var mi := MeshInstance3D.new()
	mi.mesh = TreeKit.mesh(kind, int(absf(p.x + p.z)) % 3, 0)
	mi.set_meta("keep", true)
	mi.position = p
	mi.rotation.y = fposmod(p.x * 0.37 + p.z * 0.11, TAU)
	mi.scale = Vector3.ONE * hgt
	mi.visibility_range_end = 900.0
	add_child(mi)
