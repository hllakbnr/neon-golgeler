extends "res://scripts/models/kit.gd"
## Demlenmiş Bilgelik çay çiftliği — Usta'nın şehir dışındaki evi (özgün tasarım).
## Şelaleli kayalık vadide: arkada ana çay evi (çatısında dev çaydanlık), önünde desenli taş
## mozaik avlu, kemerli duvarlar, yan kulübeler, tahta kapı kemeri, basamaklı çay tarlaları.
## Yerel -z: arka (şelale tarafı), +z: ön giriş. Taban y = 0.

var atolye_ground := Color(0.62, 0.68, 0.34)


func views() -> Dictionary:
	return {"kus": [Vector3(70, 55, 90), Vector3(0, 0, -6), 45.0], "avlu": [Vector3(6, 2.0, 32), Vector3(0, 6, -30), 60.0],
		"tarla": [Vector3(-80, 16, 40), Vector3(-30, 0, 20), 55.0]}


func build() -> void:
	view_range = 2500.0
	var plaster := _plaster(Color(0.84, 0.74, 0.55))
	var wood := _planks("cf_wood", Color(0.46, 0.30, 0.16))
	var dwood := _planks("cf_dwood", Color(0.30, 0.18, 0.10))
	var paving := _textured("cf_pave", Color(0.66, 0.63, 0.56), 0.1, 0.2, 3, 0.05)
	var stone := _textured("cf_stone", Color(0.62, 0.58, 0.52), 0.2, 0.25, 9, 0.08)
	var roofc := Color(0.40, 0.30, 0.24)
	# zemin: açık taş avlu + mozaik
	_cyl(34, 0.3, Vector3(0, 0.15, 0), paving, null, 48)
	_mosaic(Vector3(0, 0.31, 2), 22.0, stone)
	_box(Vector3(6, 0.25, 30), Vector3(0, 0.12, 48), paving)                    # giriş yolu
	# ana çay evi (arkada)
	var hz := -38.0
	_box(Vector3(26, 1.0, 15), Vector3(0, 0.5, hz), stone)
	_box(Vector3(22, 4.4, 11), Vector3(0, 3.2, hz), plaster)
	for sx in [-1.0, 0.0, 1.0]:
		if sx != 0.0:
			_box(Vector3(5.5, 2.6, 0.12), Vector3(sx * 6.5, 3.2, hz + 5.56), _shoji("cf_shoji", 0.2))
	_box(Vector3(4.0, 3.4, 0.14), Vector3(0, 2.7, hz + 5.57), _planks("cf_door", Color(0.36, 0.2, 0.1)))
	for sx in [-11.0, -5.5, 0.0, 5.5, 11.0]:
		_box(Vector3(0.45, 4.6, 0.45), Vector3(sx, 3.3, hz + 5.8), dwood)
	var hn := _node(Vector3(0, 0, hz))
	_roof(22, 11, 3.2, 2.0, 0.9, hn, 5.4, roofc)
	_box(Vector3(10, 2.4, 6), Vector3(0, 9.0, hz), plaster)
	_roof(10, 6, 1.8, 1.2, 0.5, hn, 10.2, roofc)
	_teapot(Vector3(0, 12.4, hz))
	add_door("cay_ev", "Demlenmiş Bilgelik Çay Evi", "ciftlik", Vector3(0, 1.0, hz + 6.4), 0.0)
	spawn = Vector3(0, 0.4, 30)
	# kemerli duvarlar (çay evinden iki yana)
	for sx in [-1.0, 1.0]:
		_arch_wall(Vector3(sx * 22.0, 0, hz + 1.0), 18.0, plaster, roofc, sx)
	# yan kulübeler
	_cottage(Vector3(-30, 0, -14), 0.5, plaster, wood, roofc)
	_cottage(Vector3(31, 0, -20), -0.4, plaster, wood, roofc)
	_cottage(Vector3(-36, 0, 10), 1.2, plaster, wood, roofc)
	# tahta kapı kemeri (girişte)
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.6, 6.0, 0.6), Vector3(sx * 3.4, 3.0, 36), dwood)
	_path([Vector3(-5.2, 6.2, 36), Vector3(0, 6.6, 36), Vector3(5.2, 6.2, 36)], 0.7, 0.6, dwood)
	_box(Vector3(7.4, 0.35, 0.4), Vector3(0, 5.2, 36), dwood)
	_box(Vector3(1.6, 1.0, 0.15), Vector3(0, 4.4, 36.25), _planks("cf_sign", Color(0.5, 0.36, 0.2)))
	# taş fenerler, kayalar, gölcük
	for p in [Vector3(-8, 0, 30), Vector3(8, 0, 30), Vector3(-14, 0, -24), Vector3(14, 0, -24)]:
		_stone_lantern(p, stone)
	_cyl(4.0, 0.35, Vector3(24, 0.18, 14), stone, null, 20)
	nocollide = true
	_cyl(3.5, 0.1, Vector3(24, 0.4, 14), _m("cf_water", Color(0.25, 0.5, 0.55), 0.05, 0.2), null, 20)
	nocollide = false
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i in 18:
		var a := rng.randf() * TAU
		var r := rng.randf_range(36, 60)
		var p := Vector3(cos(a) * r, 0, sin(a) * r - 6)
		if p.z > 26 and absf(p.x) < 8:
			continue
		_rock(p, Vector3.ONE * rng.randf_range(0.8, 2.2), Color(0.58, 0.5, 0.42), 40 + i)
	# turuncu yapraklı ağaçlar
	for p in [Vector3(-20, 0, -30), Vector3(20, 0, -30), Vector3(-44, 0, -8), Vector3(40, 0, 2), Vector3(-26, 0, 26), Vector3(28, 0, 28)]:
		_maple(p, rng)
	# basamaklı çay tarlaları (iki yanda)
	for side in [-1.0, 1.0]:
		for row in 7:
			var r0 := 44.0 + row * 4.2
			var y := -0.2 + row * 0.55 * (1.0 if side < 0 else 0.4)
			_tea_row(Vector3(0, y, 6), r0, side, rng)
	_light(Vector3(0, 4.5, hz + 7.0), Color(1.0, 0.75, 0.45), 2.5, 14.0)
	finalize()


func _mosaic(c: Vector3, R: float, stone: Material) -> void:
	## avludaki desenli taş halkalar (yassı): dış halka + altı yaprak + merkez
	var dark := _textured("cf_mos", Color(0.48, 0.44, 0.38), 0.25, 0.3, 4, 0.1)
	nocollide = true
	var flat := Vector3(1, 0.1, 1)
	_torus(R - 1.2, R, c, dark).scale = flat
	_torus(R * 0.32 - 0.7, R * 0.32, c, dark).scale = flat
	for k in 6:
		var a := k * TAU / 6.0
		var p := c + Vector3(cos(a), 0, sin(a)) * R * 0.6
		_torus(R * 0.24 - 0.6, R * 0.24, p, dark).scale = flat
		_torus(R * 0.1 - 0.4, R * 0.1, p, dark).scale = flat
	_cyl(R * 0.12, 0.08, c, dark, null, 16)
	nocollide = false


func _teapot(p: Vector3) -> void:
	## çatıdaki dev çaydanlık heykeli + buhar
	var jade := _m("cf_jade", Color(0.36, 0.66, 0.46), 0.35, 0.1)
	_sphere(2.2, p + Vector3(0, 1.6, 0), jade, null, 3.4, 18)
	_cyl(1.2, 0.5, p + Vector3(0, 3.4, 0), jade, null, 16, 0.9)
	_sphere(0.35, p + Vector3(0, 3.85, 0), jade, null, -1, 10)
	_path([p + Vector3(2.0, 1.3, 0), p + Vector3(3.0, 2.0, 0), p + Vector3(3.6, 3.0, 0)], 0.5, 0.5, jade)
	_torus(1.0, 1.35, p + Vector3(-2.3, 1.8, 0), jade, null, Vector3(PI * 0.5, 0, 0))
	_cyl(1.4, 0.6, p + Vector3(0, 0.3, 0), jade, null, 16, 1.8)
	detail = true
	nocollide = true
	var steam := _m("cf_steam", Color(0.96, 0.97, 1.0), 0.9)
	for k in 4:
		_sphere(0.5 + k * 0.18, p + Vector3(3.8 + k * 0.4, 3.6 + k * 0.8, sin(k) * 0.4), steam, null, -1, 8)
	detail = false
	nocollide = false


func _arch_wall(p: Vector3, L: float, plaster: Material, roofc: Color, side: float) -> void:
	## yuvarlak kemer kapılı alçak duvar
	var n := _node(p + Vector3(side * L * 0.5 - side * 9.0, 0, 0))
	_box(Vector3(L, 3.6, 1.2), Vector3(side * 1.0, 1.8, 0), plaster, n)
	_roof(L, 1.2, 0.6, 0.6, 0.15, n, 3.6, roofc, 0.0, false)
	# kemer: boşluk görüntüsü için koyu disk + çerçeve
	nocollide = true
	_torus(1.4, 1.75, Vector3(side * 1.0, 1.75, 0.62), _m("cf_frame", Color(0.42, 0.34, 0.24)), n, Vector3(PI * 0.5, 0, 0))
	_cyl(1.4, 1.26, Vector3(side * 1.0, 1.75, 0), _m("cf_hole", Color(0.15, 0.17, 0.12)), n, 20).rotation.x = PI * 0.5
	nocollide = false


func _cottage(p: Vector3, yaw: float, plaster: Material, wood: Material, roofc: Color) -> void:
	var n := _node(p, yaw)
	_box(Vector3(8, 3.2, 6), Vector3(0, 1.6, 0), plaster, n)
	_box(Vector3(1.4, 2.2, 0.12), Vector3(0, 1.1, 3.02), wood, n)
	_box(Vector3(1.6, 1.0, 0.1), Vector3(2.4, 1.9, 3.02), _shoji("cf_shoji", 0.2), n)
	_gable(8, 6, 2.2, 0.8, n, 3.2, _tile_mat(roofc))


func _stone_lantern(p: Vector3, s: Material) -> void:
	_box(Vector3(0.9, 0.25, 0.9), p + Vector3(0, 0.12, 0), s)
	_cyl(0.18, 1.0, p + Vector3(0, 0.75, 0), s)
	_box(Vector3(0.7, 0.15, 0.7), p + Vector3(0, 1.3, 0), s)
	_box(Vector3(0.45, 0.45, 0.45), p + Vector3(0, 1.6, 0), _emis("cf_glow", Color(1, 0.75, 0.4), 1.4))
	_prism(Vector3(1.0, 0.5, 1.0), p + Vector3(0, 2.08, 0), s)


func _maple(p: Vector3, rng: RandomNumberGenerator) -> void:
	var bark := _m("cf_bark", Color(0.34, 0.24, 0.16), 0.9)
	_cyl(0.3, 3.4, p + Vector3(0, 1.7, 0), bark, null, 7, 0.2)
	var cols := [Color(0.95, 0.55, 0.15), Color(0.9, 0.42, 0.12), Color(0.98, 0.68, 0.2)]
	for k in 6:
		var o := Vector3(rng.randf_range(-1.6, 1.6), rng.randf_range(3.4, 5.4), rng.randf_range(-1.6, 1.6))
		var was := nocollide
		nocollide = true
		_sphere(rng.randf_range(1.2, 1.9), p + o, _m("cf_maple%d" % (k % 3), cols[k % 3], 0.85), null, -1, 8)
		nocollide = was


func _tea_row(c: Vector3, r: float, side: float, rng: RandomNumberGenerator) -> void:
	## yay şeklinde çay çalısı sırası (yuvarlak hatlı, parlak sarı-yeşil)
	var bush := _m("cf_tea", Color(0.62, 0.74, 0.18), 0.85)
	var soil := _m("cf_soil", Color(0.42, 0.28, 0.18), 1.0)
	var a0 := PI * 0.5 + side * 0.35
	var a1 := PI * 0.5 + side * 1.25
	var n := int(absf(a1 - a0) * r / 3.0)
	for k in n:
		var a := lerpf(a0, a1, (k + 0.5) / n)
		var p := c + Vector3(cos(a) * r, 0, sin(a) * r)
		var yaw := -a
		var was := nocollide
		nocollide = true
		var b := _box(Vector3(3.3, 1.0, 1.4), p + Vector3(0, 0.55, 0), bush, null, Vector3(0, yaw + PI * 0.5, 0))
		b.mesh = _round_bush()
		_box(Vector3(3.4, 0.3, 2.6), p + Vector3(0, 0.05, 0), soil, null, Vector3(0, yaw + PI * 0.5, 0))
		nocollide = was


var _bush_mesh: Mesh


func _round_bush() -> Mesh:
	if _bush_mesh:
		return _bush_mesh
	var cm := CapsuleMesh.new()
	cm.radius = 0.7
	cm.height = 3.3
	cm.radial_segments = 8
	cm.rings = 3
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.append_from(cm, 0, Transform3D(Basis(Vector3(0, 0, 1), PI * 0.5).scaled(Vector3(1.0, 1.0, 1.0)), Vector3.ZERO))
	_bush_mesh = _commit(st)
	return _bush_mesh
