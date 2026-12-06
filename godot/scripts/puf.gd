class_name Puf
extends RefCounted
## Pofuduk bitki örücü (LEGO Fortnite / Odyssey tarzı): gövde + yaprak kartlarından taç.
## Kartların normalleri taç merkezinden dışa doğrudur → ışık tacı yumuşak bir top gibi aydınlatır.
## Her mesh iki yüzeylidir: 0 = gövde (köşe rengi), 1 = yaprak (puf_yaprak shader'ı).

const LEAF_TEX := "res://textures/puf/yaprak_kume.png"

static var _mats := {}


static func yaprak_mat(kind: String) -> ShaderMaterial:
	if _mats.has(kind):
		return _mats[kind]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/puf_yaprak.gdshader")
	m.set_shader_parameter("leaf_tex", load(LEAF_TEX))
	var p: Array = {
		"yuvarlak": [Color(0.42, 0.68, 0.17), Color(0.24, 0.50, 0.13), Color(0.80, 0.86, 0.34)],
		"kiraz": [Color(0.99, 0.66, 0.80), Color(0.92, 0.48, 0.66), Color(1.0, 0.88, 0.92)],
		"cam": [Color(0.20, 0.46, 0.22), Color(0.13, 0.34, 0.17), Color(0.46, 0.66, 0.28)],
		"cali": [Color(0.33, 0.60, 0.15), Color(0.19, 0.42, 0.11), Color(0.64, 0.76, 0.27)],
		"selvi": [Color(0.16, 0.40, 0.20), Color(0.10, 0.30, 0.15), Color(0.38, 0.58, 0.26)],
	}[kind]
	m.set_shader_parameter("col_a", p[0])
	m.set_shader_parameter("col_b", p[1])
	m.set_shader_parameter("col_tip", p[2])
	_mats[kind] = m
	return m


## Bir taç öbeği: c merkezli r yarıçaplı elipsoit içine n kart. ccen = tüm tacın merkezi (normal karışımı için).
static func _blob(st: SurfaceTool, rng: RandomNumberGenerator, c: Vector3, r: Vector3, n: int, size: float, ccen: Vector3, crad: Vector3) -> void:
	for k in n:
		var dir := Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized()
		var f := lerpf(0.4, 1.0, sqrt(rng.randf()))
		var p := c + dir * r * f
		var a := Vector3(rng.randfn(), rng.randfn(), rng.randfn()).normalized()
		var t1 := a.cross(dir)
		if t1.length() < 0.05:
			t1 = Vector3.RIGHT.cross(dir)
		t1 = t1.normalized()
		# kartı rastgele eğ: tamamen teğet değil, biraz dışa açık
		var t2 := dir.cross(t1).normalized()
		t2 = (t2 + dir * rng.randf_range(-0.6, 0.6)).normalized()
		var hs := size * rng.randf_range(0.8, 1.2) * 0.5
		var corners := [p - t1 * hs - t2 * hs, p + t1 * hs - t2 * hs, p + t1 * hs + t2 * hs, p - t1 * hs + t2 * hs]
		var uvs := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		var up := dir.y * 0.5 + 0.5
		var ao := clampf(0.3 + 0.55 * f + 0.25 * up, 0.0, 1.0)
		var rim := clampf(f * (0.45 + 0.55 * up), 0.0, 1.0)
		for idx in [0, 1, 2, 0, 2, 3]:
			var v: Vector3 = corners[idx]
			var nb := ((v - c) / r).normalized()
			var nc := ((v - ccen) / crad).normalized()
			st.set_normal((nb * 0.55 + nc * 0.45).normalized())
			st.set_color(Color(ao, 1.0, rim))
			st.set_uv(uvs[idx])
			st.add_vertex(v)


## Kıvrımlı, sivrilen gövde/dal (köşe rengiyle)
static func _dal(st: SurfaceTool, a: Vector3, b: Vector3, r0: float, r1: float, col: Color, seg := 7, bend := Vector3.ZERO) -> void:
	var rings := 4
	var pts := []
	for j in rings + 1:
		var t := float(j) / rings
		pts.append(a.lerp(b, t) + bend * sin(t * PI))
	for j in rings:
		var p0: Vector3 = pts[j]
		var p1: Vector3 = pts[j + 1]
		var ax := (p1 - p0).normalized()
		var side := ax.cross(Vector3.FORWARD if absf(ax.z) < 0.9 else Vector3.RIGHT).normalized()
		var side2 := ax.cross(side)
		var ra := lerpf(r0, r1, float(j) / rings)
		var rb := lerpf(r0, r1, float(j + 1) / rings)
		for i in seg:
			var q0 := TAU * i / seg
			var q1 := TAU * (i + 1) / seg
			var n0 := side * cos(q0) + side2 * sin(q0)
			var n1 := side * cos(q1) + side2 * sin(q1)
			var shade := 0.82 + 0.18 * (float(i % 3) / 2.0)
			var cc := col * shade
			cc.a = 1.0
			for e in [[p0, n0, ra], [p1, n0, rb], [p1, n1, rb], [p0, n0, ra], [p1, n1, rb], [p0, n1, ra]]:
				st.set_color(cc)
				st.set_normal(e[1])
				st.add_vertex(e[0] + e[1] * e[2])


static func agac(kind: String, near: bool, seed: int, trunk_mat: Material) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var bark := Color8(150, 108, 76)
	var g := SurfaceTool.new()
	g.begin(Mesh.PRIMITIVE_TRIANGLES)
	var l := SurfaceTool.new()
	l.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dens := 1.0 if near else 0.22
	var big := 1.0 if near else 1.9
	var seg := 7 if near else 4
	var blobs := []      # [merkez, yarıçap]
	match kind:
		"yuvarlak", "kiraz":
			var lean := Vector3(rng.randf_range(-0.5, 0.5), 0, rng.randf_range(-0.5, 0.5))
			var top := Vector3(0, 3.4, 0) + lean
			_dal(g, Vector3.ZERO, top, 0.42, 0.26, bark, seg, lean * 0.3)
			var main := top + Vector3(0, 1.8, 0)
			blobs.append([main, Vector3(2.5, 2.1, 2.5)])
			var nb := rng.randi_range(4, 6)
			for k in nb:
				var a := TAU * k / nb + rng.randf_range(-0.4, 0.4)
				var c := main + Vector3(cos(a) * rng.randf_range(1.6, 2.3), rng.randf_range(-1.0, 1.0), sin(a) * rng.randf_range(1.6, 2.3))
				blobs.append([c, Vector3.ONE * rng.randf_range(1.4, 1.9)])
				if near:
					_dal(g, top + Vector3(0, -0.3, 0), c.lerp(top, 0.35), 0.17, 0.08, bark, 5)
			blobs.append([main + Vector3(0, 1.5, 0), Vector3(1.7, 1.4, 1.7)])
		"cam":
			# Japon çamı (Ninjago): kıvrımlı uzun gövde, yatay yassı yaprak yastıkları
			var b1 := Vector3(rng.randf_range(-0.8, 0.8), 3.0, rng.randf_range(-0.8, 0.8))
			var b2 := b1 + Vector3(rng.randf_range(-1.0, 1.0), 3.0, rng.randf_range(-1.0, 1.0))
			_dal(g, Vector3.ZERO, b1, 0.38, 0.28, bark * 0.85, seg, Vector3(0.4, 0, 0))
			_dal(g, b1, b2, 0.28, 0.16, bark * 0.85, seg, Vector3(-0.3, 0, 0.3))
			blobs.append([b2 + Vector3(0, 0.6, 0), Vector3(2.2, 0.75, 2.2)])
			var nb := rng.randi_range(3, 4)
			for k in nb:
				var t := float(k + 1) / (nb + 1)
				var base := Vector3.ZERO.lerp(b1, 1.0) if t > 0.5 else b1 * 0.8
				base = b1.lerp(b2, t)
				var a := TAU * k / nb + rng.randf_range(-0.5, 0.5)
				var tip := base + Vector3(cos(a) * 2.4, rng.randf_range(-0.6, 0.4), sin(a) * 2.4)
				if near:
					_dal(g, base, tip, 0.13, 0.06, bark * 0.85, 5)
				blobs.append([tip + Vector3(0, 0.25, 0), Vector3(1.7, 0.55, 1.7) * rng.randf_range(0.85, 1.15)])
		"selvi":
			_dal(g, Vector3.ZERO, Vector3(0, 1.4, 0), 0.25, 0.2, bark, seg)
			for k in 4:
				blobs.append([Vector3(0, 2.6 + k * 1.7, 0), Vector3(1.1, 1.5, 1.1) * (1.0 - k * 0.16)])
		"cali":
			var nb := rng.randi_range(2, 4)
			for k in nb:
				var a := TAU * k / nb + rng.randf()
				var rr := rng.randf_range(0.75, 1.15)
				blobs.append([Vector3(cos(a) * 0.6, 0.55 * rr + 0.1, sin(a) * 0.6), Vector3(rr, rr * 0.8, rr)])
	# taç merkezi ve kaba yarıçapı
	var ccen := Vector3.ZERO
	for b in blobs:
		ccen += b[0]
	ccen /= blobs.size()
	var crad := Vector3.ONE * 0.5
	for b in blobs:
		var d: Vector3 = (b[0] - ccen).abs() + b[1]
		crad = crad.max(d)
	for b in blobs:
		var r: Vector3 = b[1]
		var area := r.x * r.z + r.x * r.y + r.y * r.z
		var n := maxi(3, int(area * 5.5 * dens))
		_blob(l, rng, b[0], r, n, 1.25 * big * clampf(r.length() / 2.6, 0.55, 1.2), ccen, crad)
	var mesh := ArrayMesh.new()
	if kind != "cali":
		g.commit(mesh)
		mesh.surface_set_material(0, trunk_mat)
	l.commit(mesh)
	mesh.surface_set_material(mesh.get_surface_count() - 1, yaprak_mat(kind))
	return mesh


## Çimen öbeği: 7 eğri, sivri ot yaprağı (yükseklik 0..0.6 m; boyu shader ölçekler)
static func ot_obegi() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng := RandomNumberGenerator.new()
	rng.seed = 3
	for b in 7:
		var a := rng.randf() * TAU
		var off := Vector3(cos(a), 0, sin(a)) * rng.randf_range(0.0, 0.14)
		var lean := Vector3(cos(a + 0.4), 0, sin(a + 0.4)) * rng.randf_range(0.08, 0.22)
		var h := rng.randf_range(0.38, 0.6)
		var w := rng.randf_range(0.022, 0.038)
		var side := Vector3(-sin(a + 1.2), 0, cos(a + 1.2)) * w
		var p := [off - side, off + side, off + lean * 0.4 + Vector3(0, h * 0.55, 0) + side * 0.7,
			off + lean * 0.4 + Vector3(0, h * 0.55, 0) - side * 0.7, off + lean + Vector3(0, h, 0)]
		for tri in [[0, 1, 2], [0, 2, 3], [3, 2, 4]]:
			for i in tri:
				st.set_normal(Vector3.UP)
				st.add_vertex(p[i])
	return st.commit()
