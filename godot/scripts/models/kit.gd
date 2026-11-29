extends Node3D
## Simge yapılar için ortak model kiti (Kasırga Manastırı, Tekno Kule, köyler, tapınaklar…).
## Her model bu betiği genişletir ve build() içinde parçalarını kurar; sonunda finalize() çağrılır:
##   - aynı malzemeli parçalar tek mesh'te birleştirilir (az çizim çağrısı),
##   - kutu/silindir parçalara basit, diğerlerine üçgen çarpışma şekli verilir,
##   - küçük süs parçaları ("detay") kısa mesafeden sonra çizilmez.
## Modeller dünyadan bağımsızdır: atölyede (tools/atolye.gd) tek başına da kurulup fotoğraflanabilir.

const TILE := Color(0.50, 0.22, 0.16)
const RED := Color(0.56, 0.18, 0.13)
const PLASTER := Color(0.80, 0.75, 0.64)
const WOOD := Color(0.42, 0.27, 0.16)
const DARKWOOD := Color(0.24, 0.14, 0.09)
const DARK := Color(0.16, 0.16, 0.20)
const STONE := Color(0.30, 0.30, 0.32)
const GOLD := Color(0.88, 0.68, 0.30)

var doors: Array = []          # {id, name, interior, pos (yerel), yaw}
var lights: Array = []         # gece yanan ışıklar (OmniLight3D)
var spawn := Vector3.ZERO      # yapıya ışınlanınca durulacak yer (yerel)
var view_range := 4000.0       # ana gövdenin görünme mesafesi
var detail_range := 450.0      # küçük süslerin görünme mesafesi
var detail := false            # true iken eklenen parçalar "detay" sayılır
var nocollide := false         # true iken eklenen parçalara çarpışma verilmez

var _mats := {}
var _tile_shader: Shader
var _noise := FastNoiseLite.new()


func build() -> void:
	pass


# ------------------------------------------------------------------ malzemeler
## ortak malzeme kütüphanesinden (bkz. docs/stil-rehberi.md): yeni yapılar bunu kullanır
func _lib(key: String, tint := Color.WHITE) -> Material:
	return Mats.get_mat(key, tint)


func _m(key: String, col: Color, rough := 0.8, metal := 0.0) -> StandardMaterial3D:
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = col
	m.roughness = rough
	m.metallic = metal
	_mats[key] = m
	return m


func _emis(key: String, col: Color, energy := 1.5, albedo := Color(-1, 0, 0)) -> StandardMaterial3D:
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = col if albedo.r < 0 else albedo
	m.emission_enabled = true
	m.emission = col
	m.emission_energy_multiplier = energy
	m.roughness = 0.6
	_mats[key] = m
	return m


func _two_sided(m: BaseMaterial3D) -> BaseMaterial3D:
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m


func _noise_img(seed: int, freq: float, size := 256) -> Image:
	var fn := FastNoiseLite.new()
	fn.seed = seed
	fn.frequency = freq
	fn.fractal_octaves = 4
	return fn.get_image(size, size, false, false, true)


func _textured(key: String, base: Color, var_amt := 0.12, scale := 0.12, seed := 11, freq := 0.03, rough := 0.95) -> StandardMaterial3D:
	## hafif lekeli dünya-koordinatlı doku (sıva, taş, kum)
	if _mats.has(key):
		return _mats[key]
	var src := _noise_img(seed, freq)
	var img := Image.create(256, 256, false, Image.FORMAT_RGB8)
	for y in 256:
		for x in 256:
			var v := src.get_pixel(x, y).r
			img.set_pixel(x, y, base * (1.0 - var_amt * 0.5 + var_amt * v))
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3(scale, scale, scale)
	m.roughness = rough
	_mats[key] = m
	return m


func _plaster(col := PLASTER) -> StandardMaterial3D:
	return _textured("plaster_%s" % col.to_html(), col, 0.14, 0.12, 11, 0.03)


func _planks(key: String, col: Color, plank := 0.3) -> StandardMaterial3D:
	## tahta kaplama: dikey tahtalar + lekeler
	if _mats.has(key):
		return _mats[key]
	var src := _noise_img(5, 0.05)
	var img := Image.create(128, 128, false, Image.FORMAT_RGB8)
	for y in 128:
		for x in 128:
			var b := x % 32
			var seam := 0.72 if b < 2 else 1.0
			var tone := 0.9 + 0.12 * sin(float(x / 32) * 2.3 + 0.7)
			var v := src.get_pixel(x, (y + x / 32 * 37) % 128).r
			img.set_pixel(x, y, col * seam * tone * (0.92 + 0.16 * v))
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * (0.25 / plank)
	m.roughness = 0.85
	_mats[key] = m
	return m


func _shoji(key := "shoji", glow := 0.12) -> StandardMaterial3D:
	if _mats.has(key):
		return _mats[key]
	var img := Image.create(128, 128, false, Image.FORMAT_RGB8)
	img.fill(Color(0.95, 0.91, 0.80))
	for i in 128:
		for k in [0, 1, 42, 43, 85, 86, 126, 127]:
			img.set_pixel(k, i, Color(0.45, 0.30, 0.18))
			img.set_pixel(i, k, Color(0.45, 0.30, 0.18))
	var m := StandardMaterial3D.new()
	m.albedo_texture = ImageTexture.create_from_image(img)
	m.uv1_triplanar = true
	m.uv1_scale = Vector3(0.6, 0.6, 0.6)
	m.roughness = 0.9
	m.emission_enabled = true
	m.emission = Color(1.0, 0.8, 0.5)
	m.emission_energy_multiplier = glow
	_mats[key] = m
	return m


func _tile_mat(col: Color, round_tiles := false) -> ShaderMaterial:
	var key := "tile_%s_%s" % [col.to_html(), round_tiles]
	if _mats.has(key):
		return _mats[key]
	if _tile_shader == null:
		_tile_shader = Shader.new()
		_tile_shader.code = """
shader_type spatial;
render_mode cull_disabled;
uniform vec3 col;
uniform vec3 under = vec3(0.30, 0.17, 0.11);
uniform float snow = 0.0;
varying vec3 wn;
void vertex() { wn = (MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz; }
void fragment() {
	float r = fract(UV.y / 0.42);
	float band = smoothstep(0.0, 0.10, r) * (1.0 - 0.25 * smoothstep(0.75, 1.0, r));
	float g = abs(fract(UV.x / 0.34) - 0.5) * 2.0;
	float groove = 1.0 - 0.28 * smoothstep(0.55, 0.95, g);
	vec3 c = col * (0.62 + 0.38 * band) * groove;
	float up = clamp(normalize(wn).y, 0.0, 1.0);
	c = mix(c, vec3(0.94, 0.95, 0.98), snow * smoothstep(0.35, 0.75, up) * (0.75 + 0.25 * band));
	ALBEDO = FRONT_FACING ? c : under;
	ROUGHNESS = 0.72;
}
"""
	var m := ShaderMaterial.new()
	m.shader = _tile_shader
	var lc := col.srgb_to_linear()      # renkler stil rehberinde sRGB verilir; gölgelendirici doğrusal çalışır
	m.set_shader_parameter("col", Vector3(lc.r, lc.g, lc.b))
	_mats[key] = m
	return m


# ------------------------------------------------------------------ parçalar
func _add(mi: MeshInstance3D, parent: Node3D) -> MeshInstance3D:
	if detail:
		mi.set_meta("detail", true)
	if nocollide or detail:
		mi.set_meta("nocol", true)
	(parent if parent else self).add_child(mi)
	return mi


func _box(size: Vector3, pos: Vector3, mat: Material, parent: Node3D = null, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var b := BoxMesh.new()
	b.size = size
	mi.mesh = b
	mi.material_override = mat
	mi.position = pos
	mi.rotation = rot
	return _add(mi, parent)


func _cyl(r: float, h: float, pos: Vector3, mat: Material, parent: Node3D = null, seg := 12, r_top := -1.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = r if r_top < 0.0 else r_top
	c.bottom_radius = r
	c.height = h
	c.radial_segments = seg
	c.rings = 1
	mi.mesh = c
	mi.material_override = mat
	mi.position = pos
	return _add(mi, parent)


func _sphere(r: float, pos: Vector3, mat: Material, parent: Node3D = null, hgt := -1.0, seg := 12) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = r
	s.height = r * 2.0 if hgt < 0.0 else hgt
	s.radial_segments = seg
	s.rings = maxi(4, seg / 2)
	mi.mesh = s
	mi.material_override = mat
	mi.position = pos
	return _add(mi, parent)


func _torus(r_in: float, r_out: float, pos: Vector3, mat: Material, parent: Node3D = null, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var t := TorusMesh.new()
	t.inner_radius = r_in
	t.outer_radius = r_out
	t.rings = 24
	t.ring_segments = 8
	mi.mesh = t
	mi.material_override = mat
	mi.position = pos
	mi.rotation = rot
	return _add(mi, parent)


func _prism(size: Vector3, pos: Vector3, mat: Material, parent: Node3D = null, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var p := PrismMesh.new()
	p.size = size
	mi.mesh = p
	mi.material_override = mat
	mi.position = pos
	mi.rotation = rot
	return _add(mi, parent)


func _path(points: Array, w: float, h: float, mat: Material, parent: Node3D = null) -> void:
	## nokta dizisi boyunca kalın şerit (mahya, kiriş, korkuluk, halat)
	for i in points.size() - 1:
		var a: Vector3 = points[i]
		var b: Vector3 = points[i + 1]
		var d := b - a
		if d.length() < 0.01:
			continue
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = Vector3(w, h, d.length() + w * 0.6)
		mi.mesh = bm
		mi.material_override = mat
		var up := Vector3.UP if absf(d.normalized().y) < 0.95 else Vector3.RIGHT
		mi.transform = Transform3D(Basis.looking_at(d, up), (a + b) * 0.5)
		_add(mi, parent)


func _mesh(m: Mesh, mat: Material, parent: Node3D = null, xf := Transform3D()) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = m
	mi.material_override = mat
	mi.transform = xf
	return _add(mi, parent)


func _node(pos := Vector3.ZERO, yaw := 0.0, parent: Node3D = null) -> Node3D:
	var n := Node3D.new()
	n.position = pos
	n.rotation.y = yaw
	(parent if parent else self).add_child(n)
	return n


# ------------------------------------------------------------------ kavisli çatı
func _roof(L: float, D: float, h: float, over: float, lift: float, parent: Node3D, y0: float, col := TILE, snow := 0.0, horns := true) -> void:
	## kırma çatı: uzun eksen x; saçaklar düz, mahyaya doğru dikleşir, köşeler yukarı kalkar
	var ex := L * 0.5 + over
	var ez := D * 0.5 + over
	var r := maxf(0.0, ex - ez)
	var c := [Vector2(-ex, -ez), Vector2(ex, -ez), Vector2(ex, ez), Vector2(-ex, ez)]
	var R0 := Vector2(-r, 0)
	var R1 := Vector2(r, 0)
	var sides := [[c[3], c[2], R0, R1], [c[1], c[0], R1, R0], [c[2], c[1], R1, R1], [c[0], c[3], R0, R0]]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var fs := SurfaceTool.new()
	fs.begin(Mesh.PRIMITIVE_TRIANGLES)
	var base := 0
	var fbase := 0
	var hips := []
	var slope := sqrt(ez * ez + h * h)
	for sd in sides:
		var A: Vector2 = sd[0]
		var B: Vector2 = sd[1]
		var RA: Vector2 = sd[2]
		var RB: Vector2 = sd[3]
		var elen := A.distance_to(B)
		var ns := clampi(int(elen / 0.17), 6, 220)
		var nt := 14
		var hip := []
		for j in nt + 1:
			for i in ns + 1:
				var s := float(i) / ns
				var t := float(j) / nt
				var q := A.lerp(B, s).lerp(RA.lerp(RB, s), t)
				var y := y0 + h * pow(t, 1.7) + lift * pow(absf(2.0 * s - 1.0), 5.0) * pow(1.0 - t, 2.0)
				var u := s * elen
				y += 0.07 * pow(absf(sin(PI * u / 0.34)), 0.5)
				st.set_uv(Vector2(u, t * slope))
				st.add_vertex(Vector3(q.x, y, q.y))
				if i == 0:
					hip.append(Vector3(q.x, y0 + h * pow(t, 1.7) + lift * pow(1.0 - t, 2.0) + 0.12, q.y))
		for j in nt:
			for i in ns:
				var a := base + j * (ns + 1) + i
				var b := a + 1
				var cc := a + ns + 1
				var d := cc + 1
				st.add_index(a)
				st.add_index(cc)
				st.add_index(b)
				st.add_index(b)
				st.add_index(cc)
				st.add_index(d)
		base += (ns + 1) * (nt + 1)
		hips.append(hip)
		for i in ns + 1:
			var s := float(i) / ns
			var q := A.lerp(B, s)
			var y := y0 + lift * pow(absf(2.0 * s - 1.0), 5.0)
			fs.add_vertex(Vector3(q.x, y + 0.05, q.y))
			fs.add_vertex(Vector3(q.x, y - 0.32, q.y))
		for i in ns:
			var a := fbase + i * 2
			fs.add_index(a)
			fs.add_index(a + 1)
			fs.add_index(a + 2)
			fs.add_index(a + 2)
			fs.add_index(a + 1)
			fs.add_index(a + 3)
		fbase += (ns + 1) * 2
	st.generate_normals()
	var tm := _tile_mat(col)
	if snow > 0.0:
		tm = tm.duplicate()
		tm.set_shader_parameter("snow", snow)
	_mesh(_commit(st), tm, parent)
	fs.generate_normals()
	_mesh(_commit(fs), _two_sided(_m("fascia_%s" % col.to_html(), col.darkened(0.45), 0.7)), parent)
	var dark := _m("ridge", DARK, 0.6)
	_path([Vector3(R0.x - 0.2, y0 + h + 0.1, 0), Vector3(R1.x + 0.2, y0 + h + 0.1, 0)], 0.42, 0.42, dark, parent)
	var sc := clampf(h / 3.0, 0.45, 1.0)
	for hip in hips:
		_path(hip, 0.28, 0.28, dark, parent)
		if not horns:
			continue
		var corner: Vector3 = hip[0]
		var out := Vector3(corner.x, 0, corner.z).normalized() if r == 0.0 else Vector3(signf(corner.x), 0, signf(corner.z) * 0.6).normalized()
		var curl := [corner]
		for k in [0.25, 0.5, 0.75, 1.0]:
			curl.append(corner + out * k * 0.45 * sc + Vector3.UP * (k * k * 0.6 * sc))
		curl.append(corner + out * 0.3 * sc + Vector3.UP * 0.78 * sc)
		var was := detail
		detail = true
		_path(curl, 0.15, 0.15, dark, parent)
		detail = was
	if horns:
		var was2 := detail
		detail = true
		for sx in [-1.0, 1.0]:
			var p := Vector3((R1.x + 0.2) * sx, y0 + h + 0.1, 0)
			_path([p, p + Vector3(0.22 * sx, 0.32, 0) * sc, p + Vector3(0.1 * sx, 0.6, 0) * sc, p + Vector3(-0.12 * sx, 0.66, 0) * sc], 0.18, 0.18, dark, parent)
		detail = was2


func _gable(L: float, D: float, h: float, over: float, parent: Node3D, y0: float, mat: Material) -> void:
	## düz kırma olmayan basit beşik çatı (köy evleri, kulübeler)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ex := L * 0.5 + over
	var ez := D * 0.5 + over
	var A := Vector3(-ex, y0, -ez)
	var B := Vector3(ex, y0, -ez)
	var Cc := Vector3(ex, y0 + h, 0)
	var Dd := Vector3(-ex, y0 + h, 0)
	var E := Vector3(-ex, y0, ez)
	var F := Vector3(ex, y0, ez)
	var slope := sqrt(ez * ez + h * h)
	for q in [[A, B, Cc, Dd], [F, E, Dd, Cc]]:
		st.set_uv(Vector2(0, 0))
		st.add_vertex(q[0])
		st.set_uv(Vector2(2 * ex, 0))
		st.add_vertex(q[1])
		st.set_uv(Vector2(2 * ex, slope))
		st.add_vertex(q[2])
		st.set_uv(Vector2(0, 0))
		st.add_vertex(q[0])
		st.set_uv(Vector2(2 * ex, slope))
		st.add_vertex(q[2])
		st.set_uv(Vector2(0, slope))
		st.add_vertex(q[3])
	st.generate_normals()
	_mesh(_commit(st), mat, parent)


# ------------------------------------------------------------------ kaya kütleleri
func _rock(center: Vector3, size: Vector3, col: Color, seed := 1, parent: Node3D = null, rough := 0.35, flat_top := false) -> MeshInstance3D:
	## iri, yuvarlatılmış, köşeli kaya bloğu (gürültüyle bozulmuş küre, düz gölgelendirme)
	var sm := SphereMesh.new()
	sm.radius = 1.0
	sm.height = 2.0
	sm.radial_segments = 14
	sm.rings = 9
	var arr := sm.get_mesh_arrays()
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	_noise.seed = seed
	_noise.frequency = 1.3
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var moved := PackedVector3Array()
	moved.resize(vs.size())
	for i in vs.size():
		var v := vs[i]
		var n := _noise.get_noise_3dv(v * 1.0 + Vector3(seed, 0, 0))
		var k := 1.0 + n * rough
		var p := v * k
		if flat_top and p.y > 0.55:
			p.y = 0.55 + (p.y - 0.55) * 0.15
		moved[i] = Vector3(p.x * size.x, p.y * size.y, p.z * size.z)
	var i := 0
	while i < idx.size():
		var g := 0.88 + rng.randf() * 0.2
		st.set_color(Color(col.r * g, col.g * g, col.b * g))
		st.add_vertex(moved[idx[i]])
		st.add_vertex(moved[idx[i + 1]])
		st.add_vertex(moved[idx[i + 2]])
		i += 3
	st.generate_normals()
	var m := _vc_mat()
	var mi := _mesh(_commit(st), m, parent, Transform3D(Basis(), center))
	return mi


func _vc_mat() -> StandardMaterial3D:
	if _mats.has("vc"):
		return _mats.vc
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.roughness = 0.95
	_mats.vc = m
	return m


# ------------------------------------------------------------------ küçük süsler
func _lantern(pos: Vector3, parent: Node3D = null, col := Color(1.0, 0.2, 0.15), r := 0.22) -> void:
	## kâğıt fener (gece parlar)
	var was := detail
	detail = true
	_sphere(r, pos, _emis("lantern_%s" % col.to_html(), col.lerp(Color(1, 0.7, 0.4), 0.3), 1.2, col), parent, r * 2.3, 10)
	_cyl(r * 0.55, 0.06, pos + Vector3(0, r * 1.15, 0), _m("dark", DARK), parent, 8)
	_cyl(0.012, 0.4, pos + Vector3(0, r * 1.15 + 0.2, 0), _m("dark", DARK), parent, 4)
	detail = was


func _light(pos: Vector3, col: Color, energy := 2.0, rng := 12.0, parent: Node3D = null) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.light_color = col
	l.light_energy = energy
	l.omni_range = rng
	l.position = pos
	l.shadow_enabled = false
	l.distance_fade_enabled = true
	l.distance_fade_begin = 120.0
	l.distance_fade_length = 40.0
	(parent if parent else self).add_child(l)
	lights.append(l)
	return l


func _flags(a: Vector3, b: Vector3, sag: float, parent: Node3D = null, size := 0.5) -> void:
	## bayrak ipi: üçgen flamalar
	var cols := [Color(0.85, 0.25, 0.2), Color(0.95, 0.8, 0.3), Color(0.95, 0.95, 0.9), Color(0.3, 0.6, 0.9)]
	var n := int(a.distance_to(b) / (size * 1.8))
	var was := detail
	detail = true
	var prev := a
	for i in n + 1:
		var s := float(i) / maxi(n, 1)
		var q := a.lerp(b, s) + Vector3.DOWN * (sin(PI * s) * sag)
		if i > 0:
			_path([prev, q], 0.02, 0.02, _m("dark", DARK), parent)
		prev = q
		var fm := _two_sided(_m("flag%d" % (i % 4), cols[i % 4], 0.9))
		_prism(Vector3(size, size * 1.2, 0.02), q + Vector3(0, -size * 0.6, 0), fm, parent, Vector3(PI, atan2(b.x - a.x, b.z - a.z) + PI * 0.5, 0))
	detail = was


func _font() -> Font:
	var g := get_node_or_null("/root/Game")
	if g and g.get("font_display"):
		return g.font_display
	return null


func _label(text: String, pos: Vector3, col: Color, size := 120, px := 0.012, yaw := 0.0, outline := Color(0, 0, 0, 0)) -> Label3D:
	var lbl := Label3D.new()
	lbl.text = text
	lbl.font_size = size
	lbl.pixel_size = px
	lbl.modulate = col
	lbl.shaded = false
	lbl.double_sided = false
	if outline.a > 0.0:
		lbl.outline_modulate = outline
		lbl.outline_size = 16
	else:
		lbl.outline_size = 0
	var f := _font()
	if f:
		lbl.font = f
	lbl.position = pos
	lbl.rotation.y = yaw
	lbl.visibility_range_end = 400.0
	lbl.set_meta("keep", true)
	add_child(lbl)
	return lbl


func add_door(id: String, name: String, interior: String, pos: Vector3, yaw: float) -> void:
	doors.append({"id": id, "name": name, "interior": interior, "pos": pos, "yaw": yaw})


# ------------------------------------------------------------------ birleştirme + çarpışma
func _commit(st: SurfaceTool) -> ArrayMesh:
	## mesh verisinin bir kopyası işlemcide de tutulur (çarpışma ve başsız/headless çalışma için)
	var arr := st.commit_to_arrays()
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	am.set_meta("arr", arr)
	return am


static func _arrays(mesh: Mesh) -> Array:
	if mesh.has_meta("arr"):
		return mesh.get_meta("arr")
	if mesh is PrimitiveMesh:
		return (mesh as PrimitiveMesh).get_mesh_arrays()
	return mesh.surface_get_arrays(0)


static func _faces(mesh: Mesh, xf: Transform3D, out: PackedVector3Array) -> void:
	var arr := _arrays(mesh)
	if arr.is_empty():
		return
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var ix = arr[Mesh.ARRAY_INDEX]
	if ix is PackedInt32Array and (ix as PackedInt32Array).size() > 0:
		for i in ix:
			out.append(xf * vs[i])
	else:
		for v in vs:
			out.append(xf * v)

## Otomatik ayrıntı düzeyleri: uzaktan bakınca aynı mesh'in seyreltilmiş sürümü çizilir (Godot ekran boyuna göre seçer)
static func _importer(am: ArrayMesh) -> ImporterMesh:
	var im := ImporterMesh.new()
	for s in am.get_surface_count():
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, am.surface_get_arrays(s), [], {}, am.surface_get_material(s))
	im.generate_lods(25.0, 60.0, [])
	return im


static func lodded(am: ArrayMesh) -> ArrayMesh:
	return _importer(am).get_mesh()


static func lod_levels(am: ArrayMesh) -> int:
	var im := _importer(am)
	return im.get_surface_lod_count(0) + 1 if im.get_surface_count() > 0 else 0


const MAX_SHAPES := 200


func finalize(collide := true) -> void:
	var groups := {}
	var faces := PackedVector3Array()
	var body: StaticBody3D = null
	var shapes := 0
	var headless := DisplayServer.get_name() == "headless"
	for mi in find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null or m.get_meta("keep", false):
			continue
		var xf := _rel(m)
		var det: bool = m.get_meta("detail", false)
		var mat := m.material_override
		var fmt: int = Mesh.ARRAY_FORMAT_TEX_UV
		if m.mesh.has_meta("arr"):
			var a: Array = m.mesh.get_meta("arr")
			fmt = (Mesh.ARRAY_FORMAT_TEX_UV if a[Mesh.ARRAY_TEX_UV] != null else 0) | (Mesh.ARRAY_FORMAT_COLOR if a[Mesh.ARRAY_COLOR] != null else 0)
		var key := "%d_%d_%s" % [mat.get_instance_id() if mat else 0, fmt, det]
		if not headless:
			if not groups.has(key):
				var st := SurfaceTool.new()
				st.begin(Mesh.PRIMITIVE_TRIANGLES)
				groups[key] = [st, mat, det]
			(groups[key][0] as SurfaceTool).append_from(m.mesh, 0, xf)
		if collide and not m.get_meta("nocol", false):
			# Jolt: tek gövdede çok fazla alt şekil olunca bileşik şekil kurulamıyor → gövdeyi böl
			var flat_cyl: bool = m.mesh is CylinderMesh and absf((m.mesh as CylinderMesh).top_radius - (m.mesh as CylinderMesh).bottom_radius) < 0.01
			if (m.mesh is BoxMesh or flat_cyl) and shapes % MAX_SHAPES == 0:
				body = StaticBody3D.new()
				body.name = "Govde%d" % (shapes / MAX_SHAPES)
				add_child(body)
			if m.mesh is BoxMesh:
				shapes += 1
				var cs := CollisionShape3D.new()
				var bs := BoxShape3D.new()
				bs.size = (m.mesh as BoxMesh).size
				cs.shape = bs
				cs.transform = xf
				body.add_child(cs)
			elif flat_cyl:
				shapes += 1
				var cs2 := CollisionShape3D.new()
				var cy := CylinderShape3D.new()
				cy.radius = (m.mesh as CylinderMesh).bottom_radius
				cy.height = (m.mesh as CylinderMesh).height
				cs2.shape = cy
				cs2.transform = xf
				body.add_child(cs2)
			else:
				_faces(m.mesh, xf, faces)
		m.get_parent().remove_child(m)
		m.queue_free()
	if collide and faces.size() > 0:
		var cs3 := CollisionShape3D.new()
		var cp := ConcavePolygonShape3D.new()
		cp.backface_collision = true
		cp.set_faces(faces)
		cs3.shape = cp
		var surf := StaticBody3D.new()
		surf.name = "GovdeYuzey"
		add_child(surf)
		surf.add_child(cs3)
	for key in groups.keys():
		var g: Array = groups[key]
		var st2: SurfaceTool = g[0]
		var out := MeshInstance3D.new()
		out.mesh = lodded(st2.commit())
		out.material_override = g[1]
		if g[2]:
			out.visibility_range_end = detail_range
			out.visibility_range_end_margin = detail_range * 0.1
			out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			out.visibility_range_end = view_range
			out.visibility_range_end_margin = 200.0
		add_child(out)
	# boş kalan ara düğümleri temizle
	for n in get_children():
		if n is Node3D and not (n is MeshInstance3D) and not (n is StaticBody3D) and not (n is Light3D) and n.get_child_count() == 0 and not n.has_meta("keep"):
			n.queue_free()


func _rel(n: Node3D) -> Transform3D:
	var xf := n.transform
	var p := n.get_parent()
	while p != null and p != self:
		if p is Node3D:
			xf = (p as Node3D).transform * xf
		p = p.get_parent()
	return xf
