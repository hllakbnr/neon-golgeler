extends "res://scripts/models/kit.gd"
## Demlenmiş Bilgelik — Usta'nın Neokent'teki çay evi (özgün tasarım).
## Tek katlı geniş ahşap yapı; yeşil kiremitli, uçları kıvrık iki kademeli çatı; çatıda yuvarlak
## çaydanlık tabelası ve neon yazı; kafesli büyük pencereler, kırmızı fenerler, saksı çiçekleri.
## Ön cephe +z yönünde (sokağa bakar), taban y = 0.

var atolye_ground := Color(0.6, 0.6, 0.6)
var W := 24.0
var D := 17.0


func views() -> Dictionary:
	return {"on": [Vector3(14, 9, 30), Vector3(0, 4, 0), 50.0], "kus": [Vector3(-26, 22, 26), Vector3(0, 3, 0), 45.0],
		"yakin": [Vector3(4, 2.2, 14), Vector3(-2, 2.6, 8), 60.0]}


func build() -> void:
	view_range = 1200.0
	detail_range = 260.0
	var wall := _planks("cy_wall", Color(0.36, 0.11, 0.10))
	var beam := _planks("cy_beam", Color(0.30, 0.18, 0.10))
	var stone := _textured("cy_stone", Color(0.55, 0.53, 0.5), 0.18, 0.2, 7, 0.06)
	var green := Color(0.20, 0.42, 0.36)
	var glass := _m("cy_glass", Color(0.12, 0.2, 0.28), 0.1, 0.4)
	# taş kaide + duvarlar
	_box(Vector3(W + 1.2, 0.6, D + 1.2), Vector3(0, 0.3, 0), stone)
	_box(Vector3(W, 3.6, 0.35), Vector3(0, 2.4, -D * 0.5 + 0.17), wall)
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.35, 3.6, D), Vector3(sx * (W * 0.5 - 0.17), 2.4, 0), wall)
	# ön cephe: ortada sürgülü kapı, iki yanda büyük kafesli pencereler
	var fz := D * 0.5 - 0.17
	for sx in [-1.0, 1.0]:
		_box(Vector3(W * 0.5 - 2.2, 1.0, 0.35), Vector3(sx * (W * 0.25 + 1.1), 1.1, fz), wall)          # pencere altı
		_box(Vector3(W * 0.5 - 2.2, 0.6, 0.35), Vector3(sx * (W * 0.25 + 1.1), 3.9, fz), wall)          # pencere üstü
		_box(Vector3(W * 0.5 - 2.4, 2.2, 0.1), Vector3(sx * (W * 0.25 + 1.1), 2.6, fz), glass)
		detail = true
		for k in 7:
			_box(Vector3(0.08, 2.2, 0.14), Vector3(sx * (2.4 + k * 1.5), 2.6, fz + 0.06), beam)
		_box(Vector3(W * 0.5 - 2.4, 0.08, 0.14), Vector3(sx * (W * 0.25 + 1.1), 2.6, fz + 0.06), beam)
		detail = false
		_box(Vector3(0.5, 3.8, 0.5), Vector3(sx * 2.2, 2.5, fz + 0.2), beam)
		_box(Vector3(0.5, 3.8, 0.5), Vector3(sx * (W * 0.5 - 0.25), 2.5, fz + 0.2), beam)
	_box(Vector3(3.8, 3.4, 0.12), Vector3(0, 2.3, fz - 0.05), _shoji("cy_door", 0.25))
	_box(Vector3(W + 0.6, 0.45, 0.6), Vector3(0, 4.35, fz + 0.1), beam)
	add_door("cayevi", "Demlenmiş Bilgelik", "cayevi", Vector3(0, 0.6, fz + 0.4), 0.0)
	spawn = Vector3(0, 0.6, D * 0.5 + 3.0)
	# çatı: alt geniş kat + üstte yükseltilmiş ışıklık
	_roof(W, D, 3.4, 1.8, 0.9, self, 4.6, green)
	_box(Vector3(9, 2.0, 6), Vector3(0, 7.4, 0), wall)
	_roof(9, 6, 1.8, 1.1, 0.5, self, 8.4, green)
	# çatıda yuvarlak çaydanlık tabelası (iki direk üstünde)
	var sign_c := Vector3(-5.0, 11.6, 1.5)
	var board := _m("cy_board", Color(0.08, 0.1, 0.12), 0.4)
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.25, 4.0, 0.25), sign_c + Vector3(sx * 1.2, -2.6, -0.3), board)
	var disc := _cyl(2.3, 0.3, sign_c, board, null, 32)
	disc.rotation.x = PI * 0.5
	var teal := _emis("cy_teal", Color(0.15, 0.85, 0.85), 3.0)
	nocollide = true
	_torus(2.0, 2.25, sign_c + Vector3(0, 0, 0.18), teal, null, Vector3(PI * 0.5, 0, 0))
	# çaydanlık silueti: gövde + kapak + emzik + kulp
	_torus(0.75, 0.9, sign_c + Vector3(0, -0.25, 0.2), teal, null, Vector3(PI * 0.5, 0, 0))
	_box(Vector3(0.8, 0.14, 0.08), sign_c + Vector3(0, 0.65, 0.2), teal)
	_box(Vector3(0.18, 0.3, 0.08), sign_c + Vector3(0, 0.85, 0.2), teal)
	_box(Vector3(0.9, 0.14, 0.08), sign_c + Vector3(1.1, 0.05, 0.2), teal, null, Vector3(0, 0, 0.7))
	_torus(0.35, 0.47, sign_c + Vector3(-1.1, -0.15, 0.2), teal, null, Vector3(PI * 0.5, 0, 0))
	for k in 3:
		_box(Vector3(0.08, 0.5, 0.08), sign_c + Vector3(-0.3 + k * 0.3, 1.35 + (k % 2) * 0.15, 0.2), teal)
	nocollide = false
	_label("DEMLENMİŞ BİLGELİK", Vector3(3.4, 9.7, 3.25), Color(1.0, 0.92, 0.35), 120, 0.0092, 0.0, Color(0.9, 0.45, 0.1))
	_box(Vector3(9.0, 1.4, 0.2), Vector3(3.4, 9.7, 3.08), board)
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.2, 2.0, 0.2), Vector3(3.4 + sx * 3.8, 8.6, 2.9), board)
	# fenerler, saksılar
	for sx in [-1.0, 1.0]:
		for k in 3:
			_lantern(Vector3(sx * (3.6 + k * 3.8), 3.9, fz + 1.4), null, Color(0.95, 0.15, 0.1), 0.28)
	var pot := _m("cy_pot", Color(0.15, 0.3, 0.6), 0.4)
	var bloom := _m("cy_bloom", Color(0.95, 0.4, 0.6), 0.8)
	for sx in [-1.0, 1.0]:
		var p := Vector3(sx * 3.4, 0.6, fz + 1.3)
		_cyl(0.42, 0.8, p + Vector3(0, 0.4, 0), pot, null, 10, 0.5)
		detail = true
		for k in 5:
			var a := k * TAU / 5.0
			_sphere(0.28, p + Vector3(cos(a) * 0.25, 1.05 + (k % 2) * 0.15, sin(a) * 0.25), bloom, null, -1, 6)
		_sphere(0.35, p + Vector3(0, 0.95, 0), _m("cy_leaf", Color(0.2, 0.45, 0.2)), null, -1, 6)
		detail = false
	_light(Vector3(0, 3.0, fz + 2.0), Color(1.0, 0.75, 0.45), 2.5, 10.0)
	_garden()
	finalize()


func _garden() -> void:
	## çay evinin çevresindeki bahçe: çimen, taş yol, akçaağaçlar, taş fenerler, alçak çit
	var rng := RandomNumberGenerator.new()
	rng.seed = 9
	nocollide = true
	_box(Vector3(54, 0.12, 54), Vector3(0, 0.06, 0), _textured("cy_grass", Color(0.34, 0.52, 0.24), 0.25, 0.12, 15, 0.05, 1.0))
	_box(Vector3(4.0, 0.16, 18), Vector3(0, 0.1, D * 0.5 + 9.0), _textured("cy_path", Color(0.6, 0.58, 0.54), 0.2, 0.25, 16, 0.08))
	nocollide = false
	var stone := _textured("cy_stone", Color(0.55, 0.53, 0.5), 0.18, 0.2, 7, 0.06)
	for p in [Vector3(-4.5, 0, D * 0.5 + 6), Vector3(4.5, 0, D * 0.5 + 6), Vector3(-4.5, 0, D * 0.5 + 14), Vector3(4.5, 0, D * 0.5 + 14)]:
		_box(Vector3(0.8, 0.25, 0.8), p + Vector3(0, 0.12, 0), stone)
		_cyl(0.16, 0.9, p + Vector3(0, 0.7, 0), stone)
		_box(Vector3(0.42, 0.42, 0.42), p + Vector3(0, 1.35, 0), _emis("cy_lamp", Color(1, 0.75, 0.4), 1.4))
		_prism(Vector3(0.9, 0.45, 0.9), p + Vector3(0, 1.8, 0), stone)
	var bark := _m("cy_bark", Color(0.3, 0.2, 0.14), 0.9)
	var cols := [Color(0.92, 0.45, 0.15), Color(0.85, 0.25, 0.12), Color(1.0, 0.68, 0.78)]
	for i in 10:
		var a := rng.randf() * TAU
		var r := rng.randf_range(17.0, 24.0)
		var p := Vector3(cos(a) * r, 0, sin(a) * r)
		if p.z > 8.0 and absf(p.x) < 6.0:
			continue
		_cyl(0.25, 3.0, p + Vector3(0, 1.5, 0), bark, null, 6, 0.16)
		nocollide = true
		for k in 5:
			_sphere(rng.randf_range(1.1, 1.6), p + Vector3(rng.randf_range(-1.3, 1.3), rng.randf_range(3.2, 4.6), rng.randf_range(-1.3, 1.3)), _m("cy_tree%d" % (i % 3), cols[i % 3], 0.85), null, -1, 8)
		nocollide = false
	# alçak bambu çit
	var bamboo := _m("cy_bamboo", Color(0.6, 0.62, 0.3), 0.7)
	for side in 4:
		var n := _node(Vector3.ZERO, side * PI * 0.5)
		for k in 22:
			var x := -26.0 + k * 2.48
			if side == 0 and absf(x) < 3.0:
				continue
			_cyl(0.07, 1.1, Vector3(x, 0.55, 26.6), bamboo, n, 5)
		_box(Vector3(52, 0.08, 0.08), Vector3(0, 0.85, 26.6), bamboo, n)
