extends "res://scripts/models/kit.gd"
## Sisliköy — suyun üstünde ahşap kazıklara oturan, eğri büğrü kıyı köyü (özgün tasarım).
## Tahta iskeleler, çok katlı yamuk evler, gözetleme kuleleri, demir vinçler, hurda mavnası,
## köyü çevreleyen sudan dimdik yükselen kireçtaşı kayalar; gece sarı pencereler ve mavi lambalar.
## Model kökü deniz seviyesinde (y = 0 su yüzeyi). Yerel +z: kara tarafı, -z: açık deniz.

var atolye_ground := Color(0.18, 0.34, 0.42)
var rng := RandomNumberGenerator.new()
const DECK := 2.6          # iskele yüksekliği (su üstü)


func views() -> Dictionary:
	return {"deniz": [Vector3(30, 14, -190), Vector3(0, 10, 0), 50.0], "kus": [Vector3(140, 110, -120), Vector3(0, 0, 0), 45.0],
		"iskele": [Vector3(-4, DECK + 1.7, 20), Vector3(10, DECK + 4, -30), 62.0]}


func build() -> void:
	rng.seed = 31
	view_range = 3000.0
	var pile := _m("sk_pile", Color(0.25, 0.18, 0.12), 0.95)
	var deck := _planks("sk_deck", Color(0.46, 0.34, 0.22), 0.25)
	# ana iskele ağı: kıyıdan denize uzanan omurga + yan kollar
	var walks := [[Vector3(0, 0, 92), Vector3(0, 0, -70)], [Vector3(-110, 0, -10), Vector3(110, 0, -10)],
		[Vector3(-90, 0, 40), Vector3(80, 0, 40)], [Vector3(-60, 0, -10), Vector3(-60, 0, -80)], [Vector3(60, 0, -10), Vector3(60, 0, -90)],
		[Vector3(-100, 0, 40), Vector3(-100, 0, -40)], [Vector3(95, 0, 40), Vector3(95, 0, -50)]]
	for w in walks:
		_boardwalk(w[0], w[1], 4.0, deck, pile)
	# kıyıya rampa
	_box(Vector3(6, 0.4, 14), Vector3(0, DECK - 0.4, 98), deck, null, Vector3(-0.12, 0, 0))
	# evler: iskelelerin iki yanına
	var n := 0
	for w in walks:
		var a: Vector3 = w[0]
		var b: Vector3 = w[1]
		var L := a.distance_to(b)
		var dir := (b - a).normalized()
		var side := Vector3(-dir.z, 0, dir.x)
		var t := 14.0
		while t < L - 8.0:
			for sgn in [-1.0, 1.0]:
				if rng.randf() < 0.62:
					var off := rng.randf_range(9.0, 12.0)
					var p: Vector3 = a + dir * t + side * sgn * off
					if p.z > 80.0:
						continue
					_house(p, atan2(-side.x * sgn, -side.z * sgn), deck, pile, n)
					# iskeleden eve köprü tahtası
					var q0: Vector3 = a + dir * t + side * sgn * 1.8
					var q1: Vector3 = a + dir * t + side * sgn * (off - 4.0)
					_box(Vector3(2.2, 0.3, q0.distance_to(q1)), (q0 + q1) * 0.5 + Vector3(0, DECK, 0), deck, null, Vector3(0, atan2(side.x, side.z), 0))
					n += 1
			t += rng.randf_range(14.0, 20.0)
	# gözetleme kuleleri
	for p in [Vector3(-112, 0, -50), Vector3(108, 0, -62), Vector3(0, 0, -78)]:
		_tower(p, deck, pile)
	# vinçler ve mavna
	_crane(Vector3(-40, 0, -60), 0.0)
	_crane(Vector3(46, 0, -40), 0.6)
	_barge(Vector3(30, 0, -110), 0.4)
	# kireçtaşı kayalar (sudan dimdik)
	_karst(Vector3(-170, 0, -40), 70.0, 26.0, 1)
	_karst(Vector3(170, 0, 10), 95.0, 32.0, 2)
	_karst(Vector3(-140, 0, 90), 55.0, 22.0, 3)
	_karst(Vector3(130, 0, -150), 60.0, 20.0, 4)
	# tabelalar ve mekân kapıları
	_shop(Vector3(-28, 0, -21.5), 0.0, "KAÇAKÇI BARI", Color(1.0, 0.3, 0.6), "sisli_bar", "Sis Barı")
	_shop(Vector3(32, 0, 29.0), PI, "HURDACI", Color(0.3, 0.9, 1.0), "sisli_hurda", "Hurdacı Rıfat")
	_shop(Vector3(-11.5, 0, 60), PI * 0.5, "BALIKÇI", Color(1.0, 0.8, 0.3), "sisli_balik", "Balıkçı Nermin")
	spawn = Vector3(0, DECK + 0.3, 70)
	finalize()


func _boardwalk(a: Vector3, b: Vector3, w: float, deck: Material, pile: Material) -> void:
	var d := b - a
	var L := d.length()
	var mid := (a + b) * 0.5
	var yaw := atan2(d.x, d.z)
	_box(Vector3(w, 0.35, L), mid + Vector3(0, DECK, 0), deck, null, Vector3(0, yaw, 0))
	var dir := d / L
	var side := Vector3(-dir.z, 0, dir.x)
	var t := 0.0
	while t <= L:
		for s in [-1.0, 1.0]:
			var p: Vector3 = a + dir * t + side * s * (w * 0.5 - 0.2)
			_cyl(0.18, DECK + 6.0, p + Vector3(0, DECK * 0.5 - 3.0, 0), pile, null, 6)
		# korkuluk direkleri
		var was := detail
		detail = true
		_box(Vector3(0.12, 1.0, 0.12), a + dir * t + side * (w * 0.5 - 0.1) + Vector3(0, DECK + 0.6, 0), pile)
		detail = was
		t += 4.0
	_path([a + side * (w * 0.5 - 0.1) + Vector3(0, DECK + 1.05, 0), b + side * (w * 0.5 - 0.1) + Vector3(0, DECK + 1.05, 0)], 0.1, 0.1, pile)


func _house(p: Vector3, yaw: float, deck: Material, pile: Material, idx: int) -> void:
	var n := _node(p, yaw + rng.randf_range(-0.08, 0.08))
	var pal := [Color(0.42, 0.30, 0.20), Color(0.30, 0.38, 0.34), Color(0.48, 0.38, 0.28), Color(0.36, 0.24, 0.18), Color(0.40, 0.42, 0.38)]
	var wallm := _planks("sk_w%d" % (idx % 5), pal[idx % 5], 0.22)
	var w := rng.randf_range(7.0, 10.0)
	var d := rng.randf_range(6.0, 8.0)
	var floors := 1 + int(rng.randf() < 0.5) + int(rng.randf() < 0.25)
	# kazık platform
	_box(Vector3(w + 2.0, 0.35, d + 2.0), Vector3(0, DECK, 0), deck, n)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_cyl(0.22, DECK + 6.0, Vector3(sx * w * 0.5, DECK * 0.5 - 3.0, sz * d * 0.5), pile, n, 6)
	var y := DECK + 0.2
	var cw := w
	var cd := d
	for f in floors:
		var fh := 3.2
		var lean := rng.randf_range(-0.05, 0.05)
		var fn := _node(Vector3(rng.randf_range(-0.4, 0.4), y, rng.randf_range(-0.4, 0.4)), 0.0, n)
		fn.rotation.z = lean
		_box(Vector3(cw, fh, cd), Vector3(0, fh * 0.5, 0), wallm, fn)
		# pencereler (gece sarı yanar) + kapı
		detail = true
		for sx in [-1.0, 1.0]:
			_box(Vector3(1.1, 1.1, 0.12), Vector3(sx * cw * 0.25, fh * 0.6, cd * 0.5 + 0.05), _emis("sk_win", Color(1.0, 0.78, 0.35), 0.9, Color(0.9, 0.75, 0.45)), fn)
		if f == 0:
			_box(Vector3(1.2, 2.2, 0.12), Vector3(0, 1.1, cd * 0.5 + 0.06), _planks("sk_door", Color(0.22, 0.15, 0.1)), fn)
		detail = false
		if f < floors - 1 and rng.randf() < 0.6:
			# çıkıntılı balkon
			_box(Vector3(cw * 0.6, 0.25, 1.6), Vector3(0, fh + 0.1, cd * 0.5 + 0.8), deck, fn)
		y += fh
		cw *= rng.randf_range(0.82, 1.0)
		cd *= rng.randf_range(0.82, 1.0)
	# sivri, kat kat çatı
	var rn := _node(Vector3(0, y, 0), rng.randf_range(-0.1, 0.1), n)
	var rc: Color = [Color(0.30, 0.34, 0.36), Color(0.40, 0.22, 0.16), Color(0.26, 0.30, 0.24)][idx % 3]
	_roof(cw, cd, 2.4 + rng.randf() * 1.4, 0.9, 0.6, rn, 0.0, rc)
	if rng.randf() < 0.4:
		_box(Vector3(cw * 0.4, 1.6, cd * 0.4), Vector3(0, 2.6, 0), wallm, rn)
		_roof(cw * 0.4, cd * 0.4, 1.4, 0.5, 0.3, rn, 3.4, rc)
	if rng.randf() < 0.5:
		_lantern(Vector3(cw * 0.5 + 0.3, DECK + 2.6, cd * 0.5 + 0.4), n, Color(0.3, 0.6, 1.0) if idx % 2 == 0 else Color(1.0, 0.8, 0.35), 0.24)


func _tower(p: Vector3, deck: Material, pile: Material) -> void:
	var n := _node(p)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_path([Vector3(sx * 3.0, -4.0, sz * 3.0), Vector3(sx * 1.6, 20.0, sz * 1.6)], 0.4, 0.4, pile, n)
	for k in 4:
		var y := 4.0 + k * 4.5
		var s := 2.9 - k * 0.32
		_path([Vector3(-s, y, -s), Vector3(s, y, s)], 0.18, 0.18, pile, n)
		_path([Vector3(s, y, -s), Vector3(-s, y, s)], 0.18, 0.18, pile, n)
	_box(Vector3(5.5, 0.4, 5.5), Vector3(0, 20.0, 0), deck, n)
	_box(Vector3(4.6, 2.6, 4.6), Vector3(0, 21.5, 0), _planks("sk_w0", Color(0.42, 0.30, 0.20), 0.22), n)
	_roof(4.6, 4.6, 2.2, 0.8, 0.6, n, 22.8, Color(0.30, 0.34, 0.36))
	_lantern(Vector3(2.9, 21.0, 2.9), n, Color(0.3, 0.6, 1.0), 0.3)
	_light(p + Vector3(0, 21.0, 0), Color(0.4, 0.65, 1.0), 3.0, 30.0)


func _crane(p: Vector3, yaw: float) -> void:
	## demir portal vinç: iki kafes ayak + üst kiriş + halatla asılı yük
	var n := _node(p, yaw)
	var steel := _m("sk_steel", Color(0.52, 0.30, 0.18), 0.6, 0.5)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_path([Vector3(sx * 12.0, -3.0, sz * 2.0), Vector3(sx * 11.0, 22.0, sz * 1.4)], 0.6, 0.6, steel, n)
		for k in 5:
			_path([Vector3(sx * 11.8, k * 4.5, -1.9), Vector3(sx * 11.4, k * 4.5 + 4.5, 1.9)], 0.25, 0.25, steel, n)
	_box(Vector3(30, 1.4, 3.4), Vector3(0, 22.6, 0), steel, n)
	_box(Vector3(3.0, 2.2, 3.6), Vector3(4.0, 24.4, 0), _m("sk_cab", Color(0.85, 0.7, 0.25), 0.5), n)
	_cyl(0.05, 9.0, Vector3(4.0, 17.5, 0), _m("dark", DARK), n, 4)
	_box(Vector3(2.4, 1.8, 2.4), Vector3(4.0, 12.2, 0), _m("sk_crate", Color(0.35, 0.45, 0.5), 0.7), n)


func _barge(p: Vector3, yaw: float) -> void:
	var n := _node(p, yaw)
	var hull := _m("sk_hull", Color(0.22, 0.45, 0.40), 0.6, 0.2)
	_box(Vector3(14, 3.0, 38), Vector3(0, 0.6, 0), hull, n)
	_box(Vector3(14.4, 0.4, 38.4), Vector3(0, 2.2, 0), _m("sk_rim", Color(0.15, 0.15, 0.15), 0.6), n)
	var junk := [Color(0.45, 0.35, 0.28), Color(0.5, 0.5, 0.52), Color(0.38, 0.28, 0.2), Color(0.3, 0.35, 0.4)]
	for i in 26:
		var q := Vector3(rng.randf_range(-5.5, 5.5), 2.4 + rng.randf_range(0.0, 2.4), rng.randf_range(-16, 16))
		_box(Vector3(rng.randf_range(1, 3), rng.randf_range(0.6, 2.2), rng.randf_range(1, 3)), q, _m("sk_junk%d" % (i % 4), junk[i % 4], 0.8, 0.3), n, Vector3(rng.randf() * 0.4, rng.randf() * TAU, rng.randf() * 0.4))
	for sz in [-1.0, 1.0]:
		for k in 4:
			_torus(0.5, 0.9, Vector3(7.2, 1.2, sz * 4.0 + k * 3.0 - 4.5), _m("sk_tire", Color(0.08, 0.08, 0.08), 0.9), n, Vector3(0, 0, PI * 0.5))


func _karst(p: Vector3, h: float, r: float, seed: int) -> void:
	## sudan dimdik yükselen, üstü yeşil kireçtaşı kule
	var col := Color(0.58, 0.54, 0.46)
	var y := -4.0
	var k := 0
	while y < h:
		var s := r * (1.0 - 0.25 * (y / h)) * rng.randf_range(0.85, 1.1)
		var seg := s * 0.9
		_rock(p + Vector3(rng.randf_range(-2, 2), y + seg * 0.5, rng.randf_range(-2, 2)), Vector3(s, seg, s * rng.randf_range(0.8, 1.1)), col, seed * 10 + k, null, 0.3)
		y += seg * 0.8
		k += 1
	_rock(p + Vector3(0, y + 1.0, 0), Vector3(r * 0.75, 4.0, r * 0.7), Color(0.32, 0.45, 0.24), seed * 10 + 9, null, 0.3, true)


func _shop(p: Vector3, yaw: float, text: String, col: Color, interior: String, name: String) -> void:
	## iskele kenarında tabelalı mekân (içine girilir)
	var n := _node(p, yaw)
	var wallm := _planks("sk_shop", Color(0.30, 0.22, 0.17), 0.22)
	_box(Vector3(12, 0.35, 10), Vector3(0, DECK, 0), _planks("sk_deck", Color(0.46, 0.34, 0.22), 0.25), n)
	_box(Vector3(10, 4.0, 8), Vector3(0, DECK + 2.2, 0), wallm, n)
	_roof(10, 8, 2.2, 0.9, 0.5, n, DECK + 4.2, Color(0.26, 0.28, 0.30))
	_box(Vector3(1.6, 2.4, 0.15), Vector3(0, DECK + 1.4, 4.05), _planks("sk_door", Color(0.22, 0.15, 0.1)), n)
	_box(Vector3(6.0, 1.2, 0.2), Vector3(0, DECK + 3.6, 4.2), _m("sk_board", Color(0.06, 0.06, 0.08), 0.5), n)
	var fwd := Vector3(sin(yaw), 0, cos(yaw))
	_label(text, p + Vector3(0, DECK + 3.6, 0) + fwd * 4.35, col, 110, 0.009, yaw, col.darkened(0.4))
	var was := nocollide
	nocollide = true
	_box(Vector3(6.2, 0.08, 0.08), Vector3(0, DECK + 4.25, 4.3), _emis("sk_neon_%s" % interior, col, 3.0), n)
	_box(Vector3(6.2, 0.08, 0.08), Vector3(0, DECK + 2.95, 4.3), _emis("sk_neon_%s" % interior, col, 3.0), n)
	nocollide = was
	add_door(interior, name, interior, p + Vector3(0, DECK + 0.3, 0) + fwd * 4.6, yaw)
	_light(p + Vector3(0, DECK + 3.0, 0) + fwd * 5.5, col, 2.0, 9.0)
