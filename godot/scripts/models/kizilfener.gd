extends "res://scripts/models/kit.gd"
## Kızılfener Köyü — dağ yamacındaki karlı köy (özgün tasarım).
## İki teraslı yerleşim: alt terasta evler ve kıvrılan taş yol, üst terasta meydan, çeşme ve
## iki katlı Kızılfener Hanı. Kalın kum rengi duvarlar, karlı koyu kiremit çatılar, her yerde
## kırmızı kâğıt fenerler, kızıl yapraklı ağaçlar, bayraklı gözetleme kuleleri.
## Yerel -z: yamacın yukarısı (kaya duvarı), +z: aşağı/giriş. Taban y = 0.

var atolye_ground := Color(0.86, 0.86, 0.88)
var rng := RandomNumberGenerator.new()


func views() -> Dictionary:
	return {"kus": [Vector3(80, 60, 110), Vector3(0, 2, -6), 45.0], "meydan": [Vector3(10, 6.5, 6), Vector3(-4, 7, -30), 62.0],
		"giris": [Vector3(-6, 2.0, 92), Vector3(0, 4, 40), 55.0]}


func build() -> void:
	rng.seed = 24
	view_range = 2500.0
	var wall := _textured("kf_wall", Color(0.80, 0.68, 0.50), 0.16, 0.14, 13, 0.035)
	var stone := _textured("kf_stone", Color(0.52, 0.50, 0.48), 0.25, 0.25, 9, 0.07)
	var path := _textured("kf_path", Color(0.62, 0.56, 0.46), 0.2, 0.3, 2, 0.05)
	var snowm := _m("kf_snow", Color(0.93, 0.95, 0.98), 0.8)
	var roofc := Color(0.20, 0.17, 0.16)
	# zemin: alt teras (y 0) + üst teras (y 5), istinat duvarı ve merdiven
	_box(Vector3(150, 5.0, 70), Vector3(0, 2.5, -45), _textured("kf_ground", Color(0.46, 0.40, 0.30), 0.25, 0.08, 14, 0.04, 1.0))
	_box(Vector3(150, 5.6, 1.6), Vector3(0, 2.8, -10.2), stone)
	nocollide = true
	for k in 10:
		_box(Vector3(10, 0.5, 1.0), Vector3(-4, 0.25 + k * 0.5, -1.0 - k * 1.0), path)
	nocollide = false
	_box(Vector3(10, 5.0, 10), Vector3(-4, 2.4, -5.5), stone)   # merdiven gövdesi (çarpışma)
	(get_child(get_child_count() - 1) as MeshInstance3D).set_meta("nocol", true)
	_ramp(Vector3(-4, 0, -0.5), Vector3(-4, 5.0, -10.5), 10.0)
	# kar lekeleri
	nocollide = true
	for i in 26:
		var p := Vector3(rng.randf_range(-75, 75), 0.02, rng.randf_range(-75, 70))
		var top := p.z < -11.0
		p.y = 5.02 if top else 0.02
		_cyl(rng.randf_range(3, 9), 0.06, p, snowm, null, 12).scale = Vector3(1, 1, rng.randf_range(0.5, 1.0))
	nocollide = false
	# kıvrılan taş yol (girişten merdivene)
	_path([Vector3(0, 0.05, 75), Vector3(-10, 0.05, 55), Vector3(6, 0.05, 35), Vector3(-6, 0.05, 15), Vector3(-4, 0.05, 2)], 4.5, 0.12, path)
	# üst teras: meydan, çeşme, han
	_cyl(16, 0.2, Vector3(6, 5.1, -30), path, null, 28)
	_fountain(Vector3(6, 5.2, -30), stone)
	_inn(Vector3(-2, 5.0, -56), wall, stone, roofc)
	# evler
	var spots := [[Vector3(-50, 0, 40), 0.1], [Vector3(-30, 0, 52), -0.2], [Vector3(-56, 0, 14), 0.3], [Vector3(-30, 0, 24), 0.0],
		[Vector3(30, 0, 50), 0.2], [Vector3(50, 0, 34), -0.1], [Vector3(28, 0, 20), 0.15], [Vector3(54, 0, 8), 0.4],
		[Vector3(-52, 5, -30), 0.1], [Vector3(-34, 5, -40), -0.15], [Vector3(-56, 5, -54), 0.0], [Vector3(34, 5, -44), 0.2],
		[Vector3(52, 5, -26), -0.3], [Vector3(46, 5, -58), 0.1], [Vector3(20, 0, 66), -0.25], [Vector3(-14, 0, 64), 0.3]]
	var n := 0
	for s in spots:
		_house(s[0], s[1], wall, stone, roofc, n)
		n += 1
	# gözetleme kuleleri (bayraklı)
	_watchtower(Vector3(-70, 0, 66), wall, stone, roofc)
	_watchtower(Vector3(68, 5, -64), wall, stone, roofc)
	# alçak taş duvar + giriş kapısı
	_path([Vector3(-80, 0.6, 72), Vector3(-6, 0.6, 76)], 1.0, 1.2, stone)
	_path([Vector3(6, 0.6, 76), Vector3(80, 0.6, 70)], 1.0, 1.2, stone)
	for sx in [-1.0, 1.0]:
		_box(Vector3(1.2, 4.0, 1.2), Vector3(sx * 4.5, 2.0, 76), stone)
		_lantern(Vector3(sx * 4.5, 4.6, 76.8), null, Color(0.95, 0.12, 0.08), 0.35)
	var gn := _node(Vector3(0, 0, 76))
	_box(Vector3(11, 0.6, 1.6), Vector3(0, 4.3, 0), _planks("kf_beam", Color(0.30, 0.16, 0.10)), gn)
	_roof(10, 1.6, 0.9, 0.7, 0.4, gn, 4.6, roofc, 0.5)
	# fener ipleri
	for k in 8:
		var a := Vector3(rng.randf_range(-60, 60), 0, rng.randf_range(-70, 60))
		var b := a + Vector3(rng.randf_range(10, 18), 0, rng.randf_range(-6, 6))
		var y := 5.0 if a.z < -11 else 0.0
		_lantern_string(a + Vector3(0, y + 5.2, 0), b + Vector3(0, y + 5.2, 0))
	# kızıl yapraklı ağaçlar
	for i in 16:
		var p := Vector3(rng.randf_range(-78, 78), 0, rng.randf_range(-78, 72))
		if absf(p.x - 6) < 18 and absf(p.z + 30) < 18:
			continue
		p.y = 5.0 if p.z < -11 else 0.0
		_red_tree(p)
	spawn = Vector3(0, 0.3, 80)
	finalize()


func _ramp(a: Vector3, b: Vector3, w: float) -> void:
	## merdivenin altında görünmez yürünebilir rampa
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(w, 0.3, a.distance_to(b) + 0.6)
	cs.shape = bs
	sb.add_child(cs)
	add_child(sb)
	sb.set_meta("keep", true)
	var mid := (a + b) * 0.5 - Vector3(0, 0.15, 0)
	sb.transform = Transform3D(Basis.looking_at(b - a, Vector3.UP), mid)


func _house(p: Vector3, yaw: float, wall: Material, stone: Material, roofc: Color, idx: int) -> void:
	var n := _node(p, yaw)
	var w := rng.randf_range(8.0, 12.0)
	var d := rng.randf_range(7.0, 9.0)
	var floors := 1 + int(rng.randf() < 0.35)
	var h := 3.6 * floors
	_box(Vector3(w + 0.6, 0.6, d + 0.6), Vector3(0, 0.3, 0), stone, n)
	_box(Vector3(w, h, d), Vector3(0, 0.6 + h * 0.5, 0), wall, n)
	var dark := _planks("kf_door", Color(0.32, 0.16, 0.10))
	_box(Vector3(1.4, 2.3, 0.15), Vector3(-w * 0.2, 1.75, d * 0.5 + 0.05), dark, n)
	detail = true
	for k in floors:
		for sx in [-1.0, 1.0]:
			if k == 0 and sx < 0:
				continue
			_box(Vector3(1.2, 1.0, 0.12), Vector3(sx * w * 0.28, 2.2 + k * 3.6, d * 0.5 + 0.05), _shoji("kf_win", 0.5), n)
	detail = false
	_roof(w, d, 2.0 + w * 0.08, 1.0, 0.5, n, 0.6 + h, roofc, 0.55)
	_lantern(Vector3(w * 0.15, 0.6 + h - 0.4, d * 0.5 + 1.0), n, Color(0.95, 0.12, 0.08), 0.3)


func _inn(p: Vector3, wall: Material, stone: Material, roofc: Color) -> void:
	var n := _node(p)
	_box(Vector3(26, 1.0, 16), Vector3(0, 0.5, 0), stone, n)
	_box(Vector3(22, 4.4, 12), Vector3(0, 3.2, 0), wall, n)
	var red := _planks("kf_red", Color(0.58, 0.16, 0.12))
	for sx in [-10.6, -5.3, 0.0, 5.3, 10.6]:
		_box(Vector3(0.5, 4.4, 0.5), Vector3(sx, 3.2, 6.2), red, n)
	_box(Vector3(3.2, 3.0, 0.15), Vector3(0, 2.5, 6.05), _planks("kf_door", Color(0.32, 0.16, 0.10)), n)
	_roof(22, 12, 2.6, 1.6, 0.8, n, 5.4, roofc, 0.55)
	_box(Vector3(14, 3.0, 8), Vector3(0, 7.2, 0), wall, n)
	for sx in [-1.0, 1.0]:
		_box(Vector3(2.2, 1.4, 0.12), Vector3(sx * 3.4, 7.4, 4.05), _shoji("kf_win", 0.5), n)
	_roof(14, 8, 2.2, 1.2, 0.6, n, 8.7, roofc, 0.55)
	_box(Vector3(6, 1.4, 0.2), Vector3(0, 5.0, 6.6), _planks("kf_sign", Color(0.2, 0.1, 0.06)), n)
	var lbl := _label("KIZILFENER HANI", p + Vector3(0, 5.0, 6.75), Color(1.0, 0.78, 0.35), 96, 0.0095)
	lbl.outline_size = 0
	for sx in [-1.0, 1.0]:
		_lantern(Vector3(sx * 4.0, 4.6, 7.4), n, Color(0.95, 0.12, 0.08), 0.42)
	add_door("kizilfener_han", "Kızılfener Hanı", "han", p + Vector3(0, 1.0, 6.6), 0.0)
	_light(p + Vector3(0, 4.0, 9.0), Color(1.0, 0.55, 0.3), 3.0, 16.0)


func _fountain(p: Vector3, stone: Material) -> void:
	_cyl(4.2, 0.9, p + Vector3(0, 0.45, 0), stone, null, 20)
	nocollide = true
	_cyl(3.7, 0.1, p + Vector3(0, 0.86, 0), _m("kf_water", Color(0.3, 0.55, 0.62), 0.05, 0.2), null, 20)
	nocollide = false
	_cyl(0.6, 2.2, p + Vector3(0, 1.4, 0), stone, null, 10)
	_cyl(1.6, 0.35, p + Vector3(0, 2.4, 0), stone, null, 14)


func _watchtower(p: Vector3, wall: Material, stone: Material, roofc: Color) -> void:
	var n := _node(p)
	_box(Vector3(6, 12, 6), Vector3(0, 6, 0), wall, n)
	_box(Vector3(6.6, 0.6, 6.6), Vector3(0, 12.3, 0), stone, n)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_box(Vector3(0.4, 3.0, 0.4), Vector3(sx * 2.8, 14.0, sz * 2.8), _planks("kf_red", Color(0.58, 0.16, 0.12)), n)
	_roof(6, 6, 2.4, 1.2, 0.6, n, 15.4, roofc, 0.55)
	# bayrak direği
	_cyl(0.12, 6.0, Vector3(0, 20.0, 0), _m("dark", DARK), n, 6)
	var flag := _two_sided(_m("kf_flag", Color(0.85, 0.12, 0.1), 0.8))
	_box(Vector3(2.6, 1.2, 0.04), Vector3(1.4, 22.2, 0), flag, n)
	_box(Vector3(2.0, 0.9, 0.04), Vector3(1.1, 20.9, 0), flag, n)


func _lantern_string(a: Vector3, b: Vector3) -> void:
	var k := int(a.distance_to(b) / 2.2)
	var prev := a
	var was := detail
	detail = true
	for i in k + 1:
		var s := float(i) / maxi(k, 1)
		var q := a.lerp(b, s) + Vector3.DOWN * sin(PI * s) * 1.0
		if i > 0:
			_path([prev, q], 0.03, 0.03, _m("dark", DARK))
		prev = q
		if i > 0 and i < k:
			_lantern(q + Vector3(0, -0.35, 0), null, Color(0.95, 0.12, 0.08), 0.24)
	detail = was


func _red_tree(p: Vector3) -> void:
	var bark := _m("kf_bark", Color(0.30, 0.2, 0.14), 0.9)
	var h := rng.randf_range(3.0, 4.5)
	_path([p, p + Vector3(rng.randf_range(-0.6, 0.6), h * 0.6, rng.randf_range(-0.6, 0.6)), p + Vector3(0, h, 0)], 0.35, 0.35, bark)
	var reds := [Color(0.82, 0.1, 0.08), Color(0.95, 0.22, 0.12), Color(0.7, 0.06, 0.08)]
	var was := nocollide
	nocollide = true
	for k in 7:
		var o := Vector3(rng.randf_range(-1.8, 1.8), h + rng.randf_range(-0.6, 1.2), rng.randf_range(-1.8, 1.8))
		_sphere(rng.randf_range(0.9, 1.5), p + o, _m("kf_leaf%d" % (k % 3), reds[k % 3], 0.85), null, rng.randf_range(1.2, 2.0), 7)
	nocollide = was
