extends "res://scripts/models/kit.gd"
## Rüzgâr Tapınağı — Hayalet Korusu'nda terk edilmiş üç katlı tapınak (özgün tasarım).
## Kırmızı-kahve tahta gövde, her katta katlanmış kâğıt gibi keskin zikzak saçaklar ve boynuz gibi
## kıvrılan uçlar; köşelerde basamaklı çıkıntılı kirişler; tahtayla çakılmış pencereler, sarmaşıklar.
## Önünde kemerli küçük köprü, taş merdiven, hasır şapkalı taş heykel, sivri gri kayalar.
## Yerel +z: ön (köprü). Taban y = 0.

var atolye_ground := Color(0.55, 0.42, 0.26)
var rng := RandomNumberGenerator.new()


func views() -> Dictionary:
	return {"on": [Vector3(22, 6, 46), Vector3(0, 9, 0), 55.0], "kus": [Vector3(-45, 40, 50), Vector3(0, 6, 0), 45.0],
		"kopru": [Vector3(-6, 2.0, 30), Vector3(2, 4, 12), 60.0]}


func build() -> void:
	rng.seed = 51
	view_range = 2500.0
	var wood := _planks("rz_wood", Color(0.46, 0.20, 0.12))
	var dwood := _planks("rz_dwood", Color(0.26, 0.14, 0.08))
	var stone := _textured("rz_stone", Color(0.58, 0.60, 0.56), 0.2, 0.25, 31, 0.07)
	var moss := Color(0.40, 0.48, 0.34)
	# taş kaide + merdiven
	_box(Vector3(24, 1.6, 20), Vector3(0, 0.8, 0), stone)
	nocollide = true
	for k in 4:
		_box(Vector3(6, 0.4, 1.0), Vector3(0, 0.2 + k * 0.4, 10.4 + (3 - k) * 1.0), stone)
	nocollide = false
	_ramp(Vector3(0, 0.0, 14.4), Vector3(0, 1.6, 10.0), 6.0)
	# üç kat: gövde + zikzak saçak
	var y := 1.6
	var tiers := [[18.0, 14.0, 5.0], [14.0, 11.0, 4.2], [10.0, 8.0, 3.6]]
	for t in tiers.size():
		var w: float = tiers[t][0]
		var d: float = tiers[t][1]
		var h: float = tiers[t][2]
		_box(Vector3(w, h, d), Vector3(0, y + h * 0.5, 0), wood)
		_corner_beams(w, d, y, h, dwood)
		_windows(w, d, y, h, t, dwood)
		var roof_h := 2.2 if t < 2 else 3.6
		_zigzag_roof(w + 5.0 - t, d + 5.0 - t, y + h, roof_h if t == 2 else 1.6, moss, t)
		y += h + (0.9 if t < 2 else 0.0)
	# tepe sivri ucu
	_cyl(0.18, 4.0, Vector3(0, y + 5.4, 0), _m("rz_spike", Color(0.55, 0.12, 0.08), 0.6), null, 6, 0.04)
	# ön kapılar (ikiz beyaz kapı, yuvarlak amblem)
	for sx in [-1.0, 1.0]:
		_box(Vector3(2.4, 3.6, 0.2), Vector3(sx * 3.4, 3.4, 7.05), _m("rz_door", Color(0.78, 0.8, 0.82), 0.7))
		_torus(0.5, 0.65, Vector3(sx * 3.4, 3.7, 7.2), _m("rz_emb", Color(0.5, 0.55, 0.6), 0.5, 0.3), null, Vector3(PI * 0.5, 0, 0))
	add_door("ruzgar", "Rüzgâr Tapınağı", "ruzgar", Vector3(0, 1.7, 7.6), 0.0)
	# sarmaşıklar (gövdeden sarkan yeşil şeritler)
	detail = true
	for i in 14:
		var a := rng.randf() * TAU
		var p := Vector3(cos(a) * 9.2, rng.randf_range(4.0, 12.0), sin(a) * 7.2)
		_path([p, p + Vector3(rng.randf_range(-0.4, 0.4), -rng.randf_range(2.0, 4.5), 0)], 0.18, 0.12, _m("rz_vine", Color(0.25, 0.42, 0.2), 0.9))
	detail = false
	# kemerli köprü (kuru dere üstünde) + taş heykel
	_bridge(Vector3(0, 0, 22.0))
	_statue(Vector3(5.5, 0, 16.0))
	# sivri kayalar
	for i in 16:
		var a := rng.randf() * TAU
		var r := rng.randf_range(16.0, 32.0)
		var p := Vector3(cos(a) * r, 0, sin(a) * r)
		if p.z > 0.0 and absf(p.x) < 16.0:
			continue
		var s := rng.randf_range(1.2, 3.2)
		_rock(p + Vector3(0, s * 0.8, 0), Vector3(s, s * 1.8, s * 0.9), Color(0.40, 0.42, 0.40), 60 + i, null, 0.3)
	spawn = Vector3(0, 0.3, 30)
	finalize()


func _ramp(a: Vector3, b: Vector3, w: float) -> void:
	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(w, 0.3, a.distance_to(b) + 0.6)
	cs.shape = bs
	sb.add_child(cs)
	add_child(sb)
	sb.set_meta("keep", true)
	sb.transform = Transform3D(Basis.looking_at(b - a, Vector3.UP), (a + b) * 0.5 - Vector3(0, 0.15, 0))


func _corner_beams(w: float, d: float, y: float, h: float, dwood: Material) -> void:
	## köşelerde basamak gibi dışarı taşan kiriş uçları
	detail = true
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_box(Vector3(0.6, h, 0.6), Vector3(sx * w * 0.5, y + h * 0.5, sz * d * 0.5), dwood)
			for k in int(h / 0.8):
				_box(Vector3(1.4, 0.22, 0.4), Vector3(sx * (w * 0.5 + 0.35), y + 0.4 + k * 0.8, sz * d * 0.5), _m("rz_beamend", Color(0.82, 0.84, 0.86), 0.7))
	detail = false


func _windows(w: float, d: float, y: float, h: float, tier: int, dwood: Material) -> void:
	## tahtayla çakılmış pencereler (terk edilmiş)
	var board := _planks("rz_board", Color(0.42, 0.40, 0.26))
	detail = true
	for face in 4:
		var n := _node(Vector3.ZERO, face * PI * 0.5)
		var half := (d if face % 2 == 0 else w) * 0.5
		var span := (w if face % 2 == 0 else d)
		var cnt := 2 if span > 12.0 else 1
		for k in cnt:
			if tier == 0 and face == 0:
				continue
			var x := (k - (cnt - 1) * 0.5) * span * 0.45
			var c := Vector3(x, y + h * 0.55, half + 0.06)
			_box(Vector3(2.6, 2.0, 0.08), c, _m("rz_hole", Color(0.08, 0.06, 0.05), 0.9), n)
			for b in 3:
				_box(Vector3(3.0, 0.32, 0.12), c + Vector3(0, -0.6 + b * 0.6, 0.06), board, n, Vector3(0, 0, rng.randf_range(-0.25, 0.25)))
	detail = false


func _zigzag_roof(w: float, d: float, y0: float, h: float, col: Color, tier: int) -> void:
	## katlanmış kâğıt saçak: kenar boyunca testere dişi, dişlerden tepeye üçgen yüzler
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ex := w * 0.5
	var ez := d * 0.5
	var top_y := y0 + h + 1.4
	var r := maxf(0.0, ex - ez) * 0.6
	var corners := [Vector2(-ex, ez), Vector2(ex, ez), Vector2(ex, -ez), Vector2(-ex, -ez)]
	var ridge := [Vector2(-r, 0), Vector2(r, 0), Vector2(r, 0), Vector2(-r, 0)]
	for s in 4:
		var A: Vector2 = corners[s]
		var B: Vector2 = corners[(s + 1) % 4]
		var RA: Vector2 = ridge[s] if s % 2 == 0 else ridge[s]
		var RB: Vector2 = ridge[(s + 1) % 4]
		var L := A.distance_to(B)
		var teeth := maxi(4, int(L / 1.4))
		for k in teeth:
			var t0 := float(k) / teeth
			var t1 := float(k + 1) / teeth
			var tm := (t0 + t1) * 0.5
			var e0 := A.lerp(B, t0)
			var e1 := A.lerp(B, t1)
			var em := A.lerp(B, tm)
			var lift := pow(absf(2.0 * tm - 1.0), 4.0) * 1.6
			var out := (em - A.lerp(B, 0.5)).normalized() * 0.0 + Vector2(em.x, em.y).normalized() * 0.9
			var p0 := Vector3(e0.x, y0 + pow(absf(2.0 * t0 - 1.0), 4.0) * 1.6, e0.y)
			var p1 := Vector3(e1.x, y0 + pow(absf(2.0 * t1 - 1.0), 4.0) * 1.6, e1.y)
			var pm := Vector3(em.x + out.x, y0 - 0.55 + lift, em.y + out.y)
			var rm := RA.lerp(RB, tm)
			var ptop := Vector3(rm.x, top_y, rm.y)
			# iki yüz: (p0, pm, top) ve (pm, p1, top) — kırık, katlanmış görüntü
			for tri in [[p0, ptop, pm], [pm, ptop, p1]]:
				for v in tri:
					st.add_vertex(v)
	st.generate_normals()
	var m := _two_sided(_m("rz_roof_%d" % tier, col.darkened(tier * 0.05), 0.75))
	_mesh(_commit(st), m)
	# köşe boynuzları
	var horn := _m("rz_horn", Color(0.62, 0.16, 0.08), 0.6)
	detail = true
	for c in corners:
		var p := Vector3(c.x, y0 + 1.6, c.y)
		var o := Vector3(c.x, 0, c.y).normalized()
		_path([p, p + o * 0.8 + Vector3(0, 0.5, 0), p + o * 1.3 + Vector3(0, 1.4, 0), p + o * 1.1 + Vector3(0, 2.2, 0)], 0.3, 0.3, horn)
	detail = false


func _bridge(p: Vector3) -> void:
	var red := _m("rz_bridge", Color(0.6, 0.18, 0.12), 0.6)
	var stone := _textured("rz_stone", Color(0.58, 0.60, 0.56), 0.2, 0.25, 31, 0.07)
	var pts := []
	for k in 9:
		var t := float(k) / 8.0
		pts.append(p + Vector3(0, 0.3 + sin(t * PI) * 1.4, -5.0 + t * 10.0))
	_path(pts, 3.2, 0.35, stone)
	for sx in [-1.0, 1.0]:
		var rail := []
		for q in pts:
			rail.append(q + Vector3(sx * 1.5, 1.0, 0))
		_path(rail, 0.18, 0.18, red)
		for k in range(0, 9, 2):
			_box(Vector3(0.18, 1.0, 0.18), pts[k] + Vector3(sx * 1.5, 0.5, 0), red)
	# kuru dere yatağı
	nocollide = true
	_box(Vector3(30, 0.1, 5.0), p + Vector3(0, 0.03, 0), _m("rz_creek", Color(0.42, 0.36, 0.28), 1.0))
	nocollide = false


func _statue(p: Vector3) -> void:
	var s := _textured("rz_statue", Color(0.62, 0.63, 0.6), 0.2, 0.3, 33, 0.1)
	_box(Vector3(1.4, 0.6, 1.4), p + Vector3(0, 0.3, 0), s)
	_cyl(0.45, 1.6, p + Vector3(0, 1.4, 0), s, null, 10, 0.35)
	_sphere(0.38, p + Vector3(0, 2.45, 0), s, null, -1, 10)
	_cyl(1.0, 0.45, p + Vector3(0, 2.85, 0), s, null, 14, 0.05)
