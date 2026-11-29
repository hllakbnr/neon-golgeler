extends "res://scripts/models/kit.gd"
## Kayıp Yılan Kenti — Kum Denizi'nin ortasında kuma gömülü eski kent (özgün tasarım).
## Kalın, alçak duvarlı, düz damlı çatlak taş yapılardan oluşan labirent; köşelerde sivri koni taş
## dikitler; sokaklar ortadaki meydanda birleşir: dev yılan totemi, iki boynuzlu sütun, taht avlusu
## ve yeşil ışık saçan gizli oda. Yer yer kum yığınları yapıların üstüne taşar.
## Taban y = 0 (çukurun dibi). Ana cadde +z yönünden girer.

var atolye_ground := Color(0.86, 0.70, 0.46)
var rng := RandomNumberGenerator.new()


func views() -> Dictionary:
	return {"kus": [Vector3(120, 110, 170), Vector3(0, 0, 0), 45.0], "cadde": [Vector3(0, 2.0, 120), Vector3(0, 6, 0), 55.0],
		"totem": [Vector3(18, 4, 30), Vector3(0, 10, 0), 55.0]}


func build() -> void:
	rng.seed = 61
	view_range = 3000.0
	var sand := _textured("yk_sandst", Color(0.80, 0.68, 0.48), 0.2, 0.15, 71, 0.04)
	var trim := _textured("yk_trim", Color(0.55, 0.56, 0.36), 0.2, 0.2, 72, 0.06)
	var dune := _m("yk_dune", Color(0.88, 0.72, 0.48), 1.0)
	# ızgara labirent: bloklar (her blok kalın duvarlı, düz damlı yapı)
	var cell := 34.0
	for i in range(-4, 4):
		for j in range(-4, 4):
			var c := Vector3((i + 0.5) * cell, 0, (j + 0.5) * cell)
			if c.length() > 140.0:
				continue
			if absf(c.x) < cell and absf(c.z) < cell:
				continue                     # meydan
			if absf(c.x) < cell * 0.6 and c.z > 0:
				continue                     # ana cadde
			var u := rng.randf()
			var s := cell - 9.0
			if u < 0.45:
				_block(c, Vector2(s, s), sand, trim)
			elif u < 0.75:
				var ax := rng.randf() < 0.5
				for k in [-1.0, 1.0]:
					var o := Vector3(k * s * 0.27, 0, 0) if ax else Vector3(0, 0, k * s * 0.27)
					_block(c + o, Vector2(s * 0.44, s) if ax else Vector2(s, s * 0.44), sand, trim)
			else:
				for kx in [-1.0, 1.0]:
					for kz in [-1.0, 1.0]:
						if rng.randf() < 0.85:
							_block(c + Vector3(kx * s * 0.27, 0, kz * s * 0.27), Vector2(s * 0.42, s * 0.42), sand, trim)
	# ana caddenin iki yanında çadır biçimli koni dikitler
	for k in 6:
		for sx in [-1.0, 1.0]:
			_obelisk(Vector3(sx * 10.0, 0, 40.0 + k * 16.0), sand)
	# meydan: yılan totemi + boynuzlu sütunlar + taht avlusu
	_cyl(26, 0.4, Vector3(0, 0.2, 0), _textured("yk_plaza", Color(0.68, 0.58, 0.42), 0.25, 0.2, 73, 0.05), null, 40)
	var tn := _node(Vector3(0, 0, -6))
	tn.scale = Vector3.ONE * 1.5
	_totem(Vector3.ZERO, sand, trim, tn)
	for sx in [-1.0, 1.0]:
		_horned_pillar(Vector3(sx * 13.0, 0, -8), sand, trim)
	_throne_court(Vector3(0, 0, -30), sand, trim)
	# kum yığınları (gömülü görüntüsü)
	nocollide = true
	for i in 34:
		var a := rng.randf() * TAU
		var r := rng.randf_range(40.0, 150.0)
		var p := Vector3(cos(a) * r, -2.0, sin(a) * r)
		if absf(p.x) < 14.0 and p.z > 0:
			continue
		var s := rng.randf_range(8.0, 22.0)
		_sphere(1.0, p, dune, null, -1, 12).scale = Vector3(s, s * 0.32, s * rng.randf_range(0.6, 1.2))
	nocollide = false
	add_door("yilan_taht", "Kayıp Yılan Kenti — Gizli Oda", "yilan", Vector3(-17, 0.6, -34.4), 0.0)
	spawn = Vector3(0, 0.3, 130)
	finalize()


func _block(c: Vector3, sz: Vector2, sand: Material, trim: Material) -> void:
	var h := rng.randf_range(3.5, 9.5)
	var n := _node(c)
	var s := minf(sz.x, sz.y)
	_box(Vector3(sz.x, h, sz.y), Vector3(0, h * 0.5 - 0.6, 0), sand, n)
	# dam kenarı (parapet) + yeşilimsi süs bandı + yarık pencereler
	_box(Vector3(sz.x + 0.6, 0.6, sz.y + 0.6), Vector3(0, h - 0.3, 0), trim, n)
	detail = true
	for face in 4:
		var f := _node(Vector3.ZERO, face * PI * 0.5, n)
		var half := (sz.y if face % 2 == 0 else sz.x) * 0.5
		for k in 4:
			_box(Vector3(0.5, 1.8, 0.1), Vector3(-s * 0.3 + k * s * 0.2, h * 0.45, half + 0.03), _m("yk_slit", Color(0.12, 0.1, 0.08)), f)
		# pul deseni: küçük yuvarlak oymalar
		for k in 3:
			_sphere(0.35, Vector3(-s * 0.25 + k * s * 0.25, h - 1.3, half + 0.02), trim, f, 0.3, 6)
	detail = false
	# çatlaklı damda kırık kapaklar
	if rng.randf() < 0.5:
		_box(Vector3(s * 0.3, 0.3, s * 0.2), Vector3(rng.randf_range(-2, 2), h + 0.1, rng.randf_range(-2, 2)), sand, n, Vector3(0.1, 0.3, 0.0))
	for sx in [-1.0, 1.0]:
		for sz2 in [-1.0, 1.0]:
			if rng.randf() < 0.3:
				_obelisk(c + Vector3(sx * (sz.x * 0.5 + 1.6), 0, sz2 * (sz.y * 0.5 + 1.6)), sand, 0.7)


func _obelisk(p: Vector3, sand: Material, k := 1.0) -> void:
	## sivri koni taş dikit, ucu koyu
	var h := rng.randf_range(6.0, 9.0) * k
	_cyl(1.6 * k, h, p + Vector3(0, h * 0.5 - 0.4, 0), sand, null, 8, 0.35 * k)
	var was := detail
	detail = true
	_cyl(0.36 * k, 1.0 * k, p + Vector3(0, h - 0.1, 0), _m("yk_tip", Color(0.18, 0.14, 0.1)), null, 8, 0.05)
	detail = was


func _totem(p: Vector3, sand: Material, trim: Material, par: Node3D) -> void:
	## dev yılan totemi: üst üste halkalı gövde + açık ağızlı baş + iki dişli
	var green := _m("yk_jade", Color(0.32, 0.52, 0.38), 0.5, 0.2)
	_box(Vector3(10, 2.0, 10), p + Vector3(0, 1.0, 0), sand, par)
	var y := 2.0
	for k in 6:
		var r := 3.2 - k * 0.2
		_cyl(r, 2.6, p + Vector3(0, y + 1.3, 0), sand if k % 2 == 0 else green, par, 14)
		_torus(r - 0.2, r + 0.25, p + Vector3(0, y + 2.6, 0), trim, par).scale = Vector3(1, 0.5, 1)
		y += 2.6
	# baş
	var hp := p + Vector3(0, y + 2.2, 1.0)
	_box(Vector3(6.0, 3.2, 7.0), hp, green, par)
	_box(Vector3(5.2, 1.0, 5.0), hp + Vector3(0, -2.4, 2.4), green, par, Vector3(0.35, 0, 0))
	var eye := _emis("yk_eye", Color(1.0, 0.85, 0.15), 4.0)
	for sx in [-1.0, 1.0]:
		_sphere(0.55, hp + Vector3(sx * 2.0, 0.8, 3.4), eye, par, -1, 10)
		_cyl(0.35, 2.0, hp + Vector3(sx * 1.6, -2.0, 3.6), _m("yk_fang", Color(0.95, 0.93, 0.86), 0.4), par, 6, 0.02)
		_path([hp + Vector3(sx * 2.6, 1.6, -1.0), hp + Vector3(sx * 4.0, 3.6, -2.4), hp + Vector3(sx * 4.4, 5.6, -2.0)], 0.6, 0.6, trim, par)


func _horned_pillar(p: Vector3, sand: Material, trim: Material) -> void:
	_box(Vector3(4, 1.4, 4), p + Vector3(0, 0.7, 0), sand)
	_cyl(1.3, 18.0, p + Vector3(0, 10.0, 0), sand, null, 10)
	for k in 3:
		_box(Vector3(3.0, 0.6, 3.0), p + Vector3(0, 5.0 + k * 5.0, 0), trim)
	for sx in [-1.0, 1.0]:
		_path([p + Vector3(0, 18.5, 0), p + Vector3(sx * 2.0, 20.5, 0), p + Vector3(sx * 2.6, 23.5, 0), p + Vector3(sx * 2.0, 25.5, 0)], 0.7, 0.7, trim)


func _throne_court(p: Vector3, sand: Material, trim: Material) -> void:
	## taht avlusu: alçak duvarlar, iki yan oda, ortada basamaklı taht ve yeşil ışıklı kapı
	for sx in [-1.0, 1.0]:
		_box(Vector3(1.6, 4.0, 18), p + Vector3(sx * 12.0, 2.0, -2), sand)
		_box(Vector3(8, 5.0, 8), p + Vector3(sx * 17.0, 2.5, -10), sand)
		_box(Vector3(8.6, 0.6, 8.6), p + Vector3(sx * 17.0, 5.3, -10), trim)
	_box(Vector3(25.6, 6.0, 1.6), p + Vector3(0, 3.0, -11), sand)
	for k in 3:
		_box(Vector3(8 - k * 2.0, 0.5, 3 - k * 0.6), p + Vector3(0, 0.25 + k * 0.5, -6.5 - k * 0.6), trim)
	_box(Vector3(2.4, 3.0, 1.0), p + Vector3(0, 2.6, -8.2), sand)
	_box(Vector3(3.6, 0.6, 1.6), p + Vector3(0, 1.4, -7.6), sand)
	# yeşil ışıklı oda kapısı (iç mekân)
	var glow := _emis("yk_glow", Color(0.3, 1.0, 0.45), 3.5)
	var was := nocollide
	nocollide = true
	_box(Vector3(3.0, 3.6, 0.2), p + Vector3(-17.0, 1.8, -5.9), glow)
	nocollide = was
	_light(p + Vector3(-17.0, 3.0, -3.0), Color(0.3, 1.0, 0.45), 4.0, 18.0)
