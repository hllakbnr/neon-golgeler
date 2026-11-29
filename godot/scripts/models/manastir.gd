extends "res://scripts/models/kit.gd"

var _mn := FastNoiseLite.new()
## Dağ manastırı (özgün tasarım): uçurum tepesinde avlulu, kavisli kiremit çatılı yapı.
## Tamamen koddan üretilir; build() çağrılınca kurulur. Ölçüler metre.

func build() -> void:
	_mn.seed = 7
	_mn.frequency = 1.0
	_mountain()
	_courtyard()
	_wing(Vector3(0, 0, -14), 42.0, 6.0, 0.0)
	_wing(Vector3(-18, 0, 0), 22.0, 6.0, PI * 0.5)
	_wing(Vector3(18, 0, 0), 22.0, 6.0, -PI * 0.5)
	_front_wall()
	_gate(Vector3(0, 0, 12))
	_tower(Vector3(0, 0, -14))
	_stairs()
	_boulders()
	spawn = Vector3(0, 0.3, 6)
	add_door("manastir", "Kasırga Manastırı", "manastir", Vector3(0, 0.5, -10.2), 0.0)
	finalize()


# ------------------------------------------------------------------ kanatlar
func _wing(center: Vector3, L: float, D: float, rot: float) -> void:
	var w := Node3D.new()
	add_child(w)
	w.position = center
	w.rotation.y = rot
	var plaster := _plaster()
	var red := _m("red", RED, 0.6)
	var wood := _planks("wood", WOOD)
	_box(Vector3(L, 0.45, D), Vector3(0, 0.22, 0), wood, w)
	# dış duvar (avluya ters taraf) + kırmızı çerçeve
	_box(Vector3(L, 3.4, 0.4), Vector3(0, 0.45 + 1.7, -D * 0.5 + 0.2), plaster, w)
	_box(Vector3(L, 0.35, 0.08), Vector3(0, 0.75, -D * 0.5 - 0.02), red, w)
	_box(Vector3(L, 0.3, 0.08), Vector3(0, 3.55, -D * 0.5 - 0.02), red, w)
	var n := int(L / 4.2)
	for i in n + 1:
		var x := -L * 0.5 + 0.15 + i * (L - 0.3) / n
		_box(Vector3(0.3, 3.1, 0.08), Vector3(x, 2.15, -D * 0.5 - 0.02), red, w)
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.4, 3.4, D), Vector3(sx * (L * 0.5 - 0.2), 2.15, 0), plaster, w)
	# avlu tarafı: kâğıt sürgü duvar, sundurma direkleri, kiriş, fenerler
	var sm := _shoji()
	_box(Vector3(L - 0.8, 3.1, 0.12), Vector3(0, 0.45 + 1.55, D * 0.5 - 2.4), sm, w)
	var np := int(L / 3.6)
	for i in np + 1:
		var x := -L * 0.5 + 0.5 + i * (L - 1.0) / np
		_cyl(0.17, 3.2, Vector3(x, 0.45 + 1.6, D * 0.5 - 0.35), red, w)
		_box(Vector3(0.14, 3.1, 0.2), Vector3(x, 0.45 + 1.55, D * 0.5 - 2.4), wood, w)
		if i % 2 == 1:
			_lantern(Vector3(x - (L - 1.0) / np * 0.5, 2.9, D * 0.5 - 0.5), w, Color(1, 0.95, 0.85), 0.22)
	_box(Vector3(L, 0.32, 0.34), Vector3(0, 3.62, D * 0.5 - 0.35), red, w)
	_box(Vector3(L, 0.16, D), Vector3(0, 3.82, 0), wood, w)
	_roof(L, D, 3.0, 1.5, 1.0, w, 3.9)


# ------------------------------------------------------------------ avlu, ön duvar, kapı
func _courtyard() -> void:
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
vec2 h2(vec2 p) { p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3))); return fract(sin(p) * 43758.5453); }
void fragment() {
	vec2 p = wp.xz / 0.95;
	vec2 i = floor(p); vec2 f = fract(p);
	float d1 = 8.0; float d2 = 8.0; vec2 id = vec2(0.0);
	for (int y = -1; y <= 1; y++) { for (int x = -1; x <= 1; x++) {
		vec2 g = vec2(float(x), float(y)); vec2 r = g + h2(i + g) - f; float d = dot(r, r);
		if (d < d1) { d2 = d1; d1 = d; id = i + g; } else if (d < d2) { d2 = d; }
	} }
	float edge = sqrt(d2) - sqrt(d1);
	float m = smoothstep(0.03, 0.10, edge);
	vec2 rnd = h2(id * 1.7);
	vec3 c = mix(vec3(0.58, 0.52, 0.43), vec3(0.50, 0.48, 0.45), rnd.x) * (0.88 + 0.2 * rnd.y);
	ALBEDO = mix(vec3(0.24, 0.22, 0.20), c, m);
	ROUGHNESS = 0.9;
}
"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	_mats.flag = mat
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(30.4, 23.0)
	mi.mesh = pm
	mi.material_override = mat
	mi.position = Vector3(0, 0.03, 0.5)
	add_child(mi)
	# avlu süsü: ortada taş halka + eğitim kuklaları + taş fener (özgün)
	var ring := _cyl(4.2, 0.06, Vector3(0, 0.06, 0), _m("ringstone", Color(0.45, 0.42, 0.40), 0.9), self, 48)
	ring.name = "halka"
	_cyl(3.8, 0.08, Vector3(0, 0.07, 0), _m("ringin", Color(0.47, 0.43, 0.38), 0.9), self, 48)
	for p in [Vector3(-2.2, 0, -0.6), Vector3(2.2, 0, -0.6)]:
		_dummy(p)
	for p in [Vector3(-5, 0, 8.5), Vector3(5, 0, 8.5)]:
		_stone_lantern(p)


func _dummy(p: Vector3) -> void:
	var wood := _m("wood", WOOD, 0.8)
	_cyl(0.32, 0.3, p + Vector3(0, 0.15, 0), _m("stone", STONE, 0.9), self)
	_cyl(0.16, 1.9, p + Vector3(0, 1.1, 0), wood, self)
	for k in 3:
		var arm := _box(Vector3(0.12, 0.12, 0.7), p + Vector3(0, 1.0 + k * 0.35, 0.3), wood, self)
		arm.rotation.y = k * 2.1
	_cyl(0.2, 0.3, p + Vector3(0, 2.15, 0), wood, self)


func _stone_lantern(p: Vector3) -> void:
	var s := _m("lstone", Color(0.55, 0.54, 0.52), 0.95)
	_box(Vector3(0.9, 0.25, 0.9), p + Vector3(0, 0.12, 0), s)
	_cyl(0.18, 1.0, p + Vector3(0, 0.75, 0), s)
	_box(Vector3(0.7, 0.15, 0.7), p + Vector3(0, 1.3, 0), s)
	var lm := _m("glow", Color(1, 0.8, 0.5), 0.9).duplicate()
	lm.emission_enabled = true
	lm.emission = Color(1, 0.7, 0.35)
	lm.emission_energy_multiplier = 1.5
	_box(Vector3(0.45, 0.45, 0.45), p + Vector3(0, 1.6, 0), lm)
	var cap := MeshInstance3D.new()
	var pr := PrismMesh.new()
	pr.size = Vector3(1.0, 0.5, 1.0)
	cap.mesh = pr
	cap.material_override = s
	cap.position = p + Vector3(0, 2.08, 0)
	add_child(cap)


func _front_wall() -> void:
	var plaster := _plaster()
	var red := _m("red", RED, 0.6)
	for seg in [[-21.0, -2.8], [2.8, 21.0]]:
		var a: float = seg[0]
		var b: float = seg[1]
		var L := b - a
		var w := Node3D.new()
		add_child(w)
		w.position = Vector3((a + b) * 0.5, 0, 12)
		_box(Vector3(L, 3.0, 0.8), Vector3(0, 1.5, 0), plaster, w)
		_box(Vector3(L, 0.4, 0.86), Vector3(0, 0.3, 0), red, w)
		var n := maxi(1, int(L / 4.5))
		for i in n + 1:
			_box(Vector3(0.3, 2.8, 0.86), Vector3(-L * 0.5 + 0.15 + i * (L - 0.3) / n, 1.5, 0), red, w)
		_roof(L, 0.8, 0.55, 0.55, 0.2, w, 3.0)


func _gate(p: Vector3) -> void:
	var g := Node3D.new()
	add_child(g)
	g.position = p
	var red := _m("red", RED, 0.6)
	var door := _m("door", Color(0.30, 0.13, 0.09), 0.7)
	var brass := _m("brass", Color(0.85, 0.66, 0.3), 0.35, 0.8)
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.75, 5.0, 0.9), Vector3(sx * 2.4, 2.5, 0), red, g)
		_box(Vector3(1.0, 0.35, 1.1), Vector3(sx * 2.4, 0.17, 0), _m("stone", STONE, 0.9), g)
	_box(Vector3(5.6, 0.5, 0.8), Vector3(0, 4.6, 0), red, g)
	_box(Vector3(4.6, 0.25, 0.6), Vector3(0, 3.95, 0), red, g)
	for sx in [-1.0, 1.0]:
		var leaf := _box(Vector3(1.98, 3.7, 0.2), Vector3(sx * 1.0, 1.95, 0), door, g)
		for iy in 5:
			for ix in 3:
				var st := MeshInstance3D.new()
				var sp := SphereMesh.new()
				sp.radius = 0.06
				sp.height = 0.12
				st.mesh = sp
				st.material_override = brass
				st.position = Vector3(sx * 1.0 + (ix - 1) * 0.55, 0.9 + iy * 0.62, 0.12)
				g.add_child(st)
		var ringh := MeshInstance3D.new()
		var tr := TorusMesh.new()
		tr.inner_radius = 0.13
		tr.outer_radius = 0.18
		ringh.mesh = tr
		ringh.material_override = brass
		ringh.rotation.x = PI * 0.5
		ringh.position = Vector3(sx * 0.3, 1.9, 0.14)
		g.add_child(ringh)
		leaf.name = "kanat"
	_roof(5.6, 2.0, 1.4, 0.7, 0.6, g, 4.85)


# ------------------------------------------------------------------ kule
func _tower(c: Vector3) -> void:
	var t := Node3D.new()
	add_child(t)
	t.position = c
	var plaster := _plaster()
	var red := _m("red", RED, 0.6)
	_box(Vector3(6, 5.0, 6), Vector3(0, 7.5, 0), plaster, t)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_box(Vector3(0.4, 5.0, 0.4), Vector3(sx * 2.95, 7.5, sz * 2.95), red, t)
	_box(Vector3(6.2, 0.35, 6.2), Vector3(0, 9.85, 0), red, t)
	# yuvarlak pencere (dört yüzde)
	for k in 4:
		var f := Node3D.new()
		t.add_child(f)
		f.rotation.y = k * PI * 0.5
		var ring := MeshInstance3D.new()
		var tr := TorusMesh.new()
		tr.inner_radius = 0.95
		tr.outer_radius = 1.2
		ring.mesh = tr
		ring.material_override = red
		ring.rotation.x = PI * 0.5
		ring.position = Vector3(0, 7.8, 3.02)
		f.add_child(ring)
		var disc := _cyl(0.95, 0.05, Vector3(0, 7.8, 3.0), _shoji(), f, 24)
		disc.rotation.x = PI * 0.5
		_box(Vector3(1.9, 0.08, 0.06), Vector3(0, 7.8, 3.05), red, f)
		_box(Vector3(0.08, 1.9, 0.06), Vector3(0, 7.8, 3.05), red, f)
	_roof(6.0, 6.0, 2.1, 1.5, 0.9, t, 10.0)
	_box(Vector3(3.4, 2.6, 3.4), Vector3(0, 12.9, 0), plaster, t)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			_box(Vector3(0.3, 2.6, 0.3), Vector3(sx * 1.65, 12.9, sz * 1.65), red, t)
	_box(Vector3(3.6, 0.3, 3.6), Vector3(0, 14.25, 0), red, t)
	for k in 4:
		var f2 := Node3D.new()
		t.add_child(f2)
		f2.rotation.y = k * PI * 0.5
		_box(Vector3(1.6, 1.4, 0.06), Vector3(0, 12.9, 1.72), _shoji(), f2)
		_box(Vector3(1.8, 0.12, 0.1), Vector3(0, 13.65, 1.74), red, f2)
		_box(Vector3(1.8, 0.12, 0.1), Vector3(0, 12.15, 1.74), red, f2)
	_box(Vector3(6.3, 0.25, 6.3), Vector3(0, 6.3, 0), red, t)
	_roof(3.4, 3.4, 1.9, 1.2, 0.7, t, 14.4)
	_cyl(0.09, 2.4, Vector3(0, 17.4, 0), _m("dark", DARK), t)
	var top := MeshInstance3D.new()
	var sp := SphereMesh.new()
	sp.radius = 0.22
	sp.height = 0.44
	top.mesh = sp
	top.material_override = _m("brass", Color(0.85, 0.66, 0.3), 0.35, 0.8)
	top.position = Vector3(0, 18.6, 0)
	t.add_child(top)
	# bayrak ipleri: kule tepesinden kanat köşelerine üçgen flamalar
	var cols := [Color(0.85, 0.25, 0.2), Color(0.95, 0.8, 0.3), Color(0.95, 0.95, 0.9)]
	for tgt in [Vector3(-21, 7.2, 3), Vector3(21, 7.2, 3)]:
		var a := Vector3(0, 16.4, 0)
		var b: Vector3 = tgt
		var n := int(a.distance_to(b) / 0.9)
		for i in n + 1:
			var s := float(i) / n
			var q := a.lerp(b, s) + Vector3.DOWN * (sin(PI * s) * 1.8)
			var fl := MeshInstance3D.new()
			var pr := PrismMesh.new()
			pr.size = Vector3(0.45, 0.55, 0.02)
			fl.mesh = pr
			var fm := _m("flag%d" % (i % 3), cols[i % 3], 0.9).duplicate()
			fm.cull_mode = BaseMaterial3D.CULL_DISABLED
			fl.material_override = fm
			fl.position = q + Vector3(0, -0.3, 0)
			fl.rotation = Vector3(PI, atan2(b.x - a.x, b.z - a.z) + PI * 0.5, 0)
			t.add_child(fl)


# ------------------------------------------------------------------ kaya ve merdiven
func _rpt(a: float, y: float) -> Vector3:
	## kaya yüzeyindeki nokta (açı, yükseklik) — merdiven de bunu kullanır
	var cs := cos(a)
	var sn := sin(a)
	var r := 1.0 / pow(pow(absf(cs) / 25.0, 4.0) + pow(absf(sn) / 20.5, 4.0), 0.25)
	var nf := smoothstep(0.0, 5.0, -y)
	var k := 1.0 + 0.004 * -y + 0.05 * sin(y * 0.12 + a * 3.0) * nf
	var x := cs * r * k
	var z := sn * r * k - 1.0
	var n := _mn.get_noise_3d(x * 0.05, y * 0.07, z * 0.05) * 6.0 + _mn.get_noise_3d(x * 0.16, y * 0.22, z * 0.16) * 2.2
	var top := _mn.get_noise_2d(cs * 30.0, sn * 30.0) * 0.8
	var rr := r * k + n * nf + top * (1.0 - nf)
	return Vector3(cs * rr, y, sn * rr - 1.0)


func _mountain() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var na := 110
	var rings := []
	var ys := [0.0, -0.6, -1.8, -3.5, -5.5, -8.0, -11.0, -14.5, -18.5, -23.0, -28.0, -34.0, -42.0, -52.0, -64.0]
	for yi in ys.size():
		var y: float = ys[yi]
		var ring := []
		for i in na:
			var p := _rpt(TAU * i / na, y)
			p.y += _mn.get_noise_2d(i * 3.1, y) * 0.7 * smoothstep(0.0, 3.0, -y)
			ring.append(p)
		rings.append(ring)
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	for yi in rings.size() - 1:
		for i in na:
			var a: Vector3 = rings[yi][i]
			var b: Vector3 = rings[yi][(i + 1) % na]
			var c: Vector3 = rings[yi + 1][i]
			var d: Vector3 = rings[yi + 1][(i + 1) % na]
			for tri in [[a, b, c], [b, d, c]]:
				var g := 0.17 + rng.randf() * 0.09
				var warm := rng.randf() * 0.02
				st.set_color(Color(g + warm, g, g * 1.04))
				for v in tri:
					st.add_vertex(v)
	# üst yüzey: yosunlu kaya
	var ctr := Vector3(0, -0.02, -1.0)
	for i in na:
		st.set_color(Color(0.21, 0.22, 0.19))
		st.add_vertex(ctr)
		st.add_vertex(rings[0][(i + 1) % na])
		st.add_vertex(rings[0][i])
	st.generate_normals()
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.roughness = 0.95
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	var mi := MeshInstance3D.new()
	mi.mesh = _commit(st)
	mi.material_override = m
	add_child(mi)


func _stairs() -> void:
	var stone := _m("stairs", Color(0.50, 0.48, 0.45), 0.95)
	var side := _m("stone", STONE, 0.9)
	# kapıdan kaya kenarına taş yol
	_box(Vector3(4.6, 0.2, 8.0), Vector3(0, 0.06, 16.2), _mats.get("flag", stone))
	# kayanın yüzüne oyulmuş, dönerek inen basamaklar
	var a0 := PI * 0.5 + 0.05
	for i in 90:
		var y := -0.2 - i * 0.34
		var a := a0 + i * 0.021
		var p := _rpt(a, y)
		var n := Vector3(p.x, 0, p.z + 1.0).normalized()
		var t := Vector3.UP.cross(n).normalized()
		var b := Basis(t, Vector3.UP, n)
		var step := _box(Vector3(0.62, 0.34, 2.8), Vector3.ZERO, stone)
		step.transform = Transform3D(b, p + n * 0.5)
		var sup := _box(Vector3(0.64, 2.6, 2.9), Vector3.ZERO, side)
		sup.transform = Transform3D(b, p + n * 0.45 + Vector3.DOWN * 1.45)
		var rail := _box(Vector3(0.66, 0.55, 0.28), Vector3.ZERO, side)
		rail.transform = Transform3D(b, p + n * 1.78 + Vector3.UP * 0.42)


func _boulders() -> void:
	## kayanın üst kenarına ve yamaçlarına iri, yuvarlatılmış kaya blokları (tek parça boru görüntüsünü bozar)
	var rng := RandomNumberGenerator.new()
	rng.seed = 17
	for i in 46:
		var a := rng.randf() * TAU
		var y := -rng.randf_range(2.0, 58.0) if i > 10 else -rng.randf_range(1.0, 3.0)
		var p := _rpt(a, y)
		var n := Vector3(p.x, 0, p.z + 1.0).normalized()
		# merdiven yolunun üstüne gelmesin
		var sa := fposmod(a - (PI * 0.5 + 0.05), TAU)
		var sy := -0.2 - sa / 0.021 * 0.34
		if sa < 1.95 and absf(y - sy) < 6.0:
			continue
		var s := rng.randf_range(2.2, 5.2) * (0.6 if i <= 10 else 1.0)
		if absf(angle_difference(a, PI * 0.5)) < 0.7 and y > -8.0:
			continue
		var g := rng.randf_range(0.19, 0.27)
		_rock(p + n * s * 0.25 + Vector3(0, s * 0.1, 0), Vector3(s * 1.3, s * 0.8, s), Color(g, g * 0.98, g * 1.02), i + 3, null, 0.38)
	# kenarda kurumuş kıvrık bir ağaç
	var tp := _rpt(PI * 0.5 + 0.9, 0.0)
	var dark := _m("treebark", Color(0.32, 0.22, 0.15), 0.9)
	var pts := [tp + Vector3(0, -0.3, 0), tp + Vector3(0.6, 2.0, 0.8), tp + Vector3(0.2, 3.6, 2.0), tp + Vector3(1.4, 4.6, 3.2)]
	_path(pts, 0.35, 0.35, dark)
	_path([pts[2], tp + Vector3(-1.0, 4.4, 2.6), tp + Vector3(-1.8, 5.0, 3.6)], 0.2, 0.2, dark)
	_path([pts[3], tp + Vector3(2.6, 5.0, 3.0)], 0.15, 0.15, dark)
