extends World
class_name BolgeWorld
## Yeni harita — ilk teslim bölgesi: Spinjitzu Manastırı çevresi (1,6 × 1,6 km), LEGO Fortnite tarzı.
## Veri: res://data/bolge/ (tools/bolge/manastir_bolge.py + bolge_godot.py üretir).
##   h.bin  yükseklik (float32, N×N, satır z artar)   c.bin  köşe rengi RGBA8 (alfa = zemin türü × 16)
##   bolge.json  merdiven, su yolları, yapılar, ağaçlar, kayalar, pirinç tarlası hücreleri, yer adları
## Arazi: Terrain (LOD'lu hücreler) + bolge_terrain.gdshader; doğa: kodda kurulan tombul, iki tonlu ağlar (MultiMesh).

const DIR := "res://data/bolge/"
const VCELL := 160.0              # doğa hücresi (görünürlük aralığı bu kareler üzerinden)
const TREE_FAR := 1100.0
const TREE_NEAR := 260.0
const GRASS_CELL := 64.0
const GRASS_FAR := 95.0
const VARYANT := 3
const OT_R := 52.0
const OT_ARALIK := 0.42

var bolge := {}
var yerler: Array = []
var spawn_pos := Vector3.ZERO
var mon_pos := Vector3.ZERO
var _vmat: StandardMaterial3D
var _agac_yerleri: Array = []
var _ot: MultiMeshInstance3D


func build(progress: Callable = Callable()) -> void:
	yeni_harita = true
	rng.seed = 20261205
	neon_mat = ShaderMaterial.new()
	neon_mat.shader = load("res://shaders/neon.gdshader")
	neon_batch_mat = ShaderMaterial.new()
	neon_batch_mat.shader = load("res://shaders/neon_batch.gdshader")
	holo_mat = ShaderMaterial.new()
	holo_mat.shader = load("res://shaders/holo.gdshader")
	props = StaticBody3D.new()
	add_child(props)
	_vmat = StandardMaterial3D.new()
	_vmat.vertex_color_use_as_albedo = true
	_vmat.vertex_color_is_srgb = true
	_vmat.roughness = 0.8
	_load_bolge()
	_environment()
	# LEGO Fortnite / Odyssey havası: filmsi ton eşleme, uzakta mavimsi pus (dağlar soluklaşır), yumuşak doygunluk
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_white = 8.0
	env.adjustment_saturation = 1.22
	env.adjustment_contrast = 1.04
	env.fog_density = 0.00055
	env.fog_aerial_perspective = 0.55
	env.fog_sky_affect = 0.0
	env.fog_sun_scatter = 0.12
	env.glow_intensity = 0.6
	env.glow_bloom = 0.1
	await _step(progress, 0.08, "Dağlar yükseliyor")
	_bolge_terrain()
	await _step(progress, 0.3, "Nehir ve göl")
	_bolge_water()
	await _step(progress, 0.4, "Manastır merdiveni")
	var sw := Stairway.new()
	sw.name = "ManastirMerdiveni"
	add_child(sw)
	var path: Array = bolge.merdiven
	sw.build(path, mon_pos)
	stairway = sw
	_bolge_bridge()
	await _step(progress, 0.5, "Manastır ve köy")
	_bolge_structures()
	_bolge_clouds()
	await _step(progress, 0.62, "Ağaçlar ve kayalar")
	_bolge_trees()
	await _step(progress, 0.78, "Çimenler ve çalılar")
	_bolge_calilar()
	_cayir_ot()
	await _step(progress, 0.9, "Son dokunuşlar")
	update_time(Game.time_of_day, true)


# ---------------------------------------------------------------- veri
func _load_bolge() -> void:
	bolge = JSON.parse_string(FileAccess.get_file_as_string(DIR + "bolge.json"))
	data = {"roads": [], "pois": [], "regions": [], "city": {"blocks": [], "buildings": []}}
	var R: float = bolge.R
	step = bolge.step
	x0 = -R
	z0 = -R
	hw = int(bolge.N)
	hh = int(bolge.N)
	heights = FileAccess.get_file_as_bytes(DIR + "h.bin").to_float32_array()
	colors = FileAccess.get_file_as_bytes(DIR + "c.bin")
	var img := Image.create_from_data(hw, hh, false, Image.FORMAT_RF, FileAccess.get_file_as_bytes(DIR + "h.bin"))
	height_tex = ImageTexture.create_from_image(img)
	if ResourceLoader.exists(DIR + "harita.png"):
		map_tex = load(DIR + "harita.png")
	var d: Array = bolge.dag.pos
	mon_pos = Vector3(d[0], d[1], d[2])
	var k: Array = bolge.koy
	spawn_pos = Vector3(k[0], 0, k[1] - 40.0)
	spawn_pos.y = terrain_h(spawn_pos.x, spawn_pos.z) + 0.5
	for y in bolge.yerler:
		yerler.append([String(y[0]), Vector2(y[1], y[2]), float(y[3])])
		region_labels.append([String(y[0]), Vector2(y[1], y[2])])
		pois.append({"id": String(y[0]), "name": String(y[0]), "kind": "yer", "pos": Vector3(y[1], terrain_h(y[1], y[2]), y[2])})


# ---------------------------------------------------------------- dünya API'si (şehir yok)
func ground_y(x: float, z: float) -> float:
	return terrain_h(x, z)


func in_city(_p: Vector3, _margin := 0.0) -> bool:
	return false


func city_floor(p: Vector3) -> float:
	return terrain_h(p.x, p.z)


func district_at(_p: Vector3) -> String:
	return "bolge"


func district_name(p: Vector3) -> String:
	var best := ""
	var bd := 1e9
	for y in yerler:
		var dd := Vector2(p.x, p.z).distance_to(y[1])
		if dd < y[2] and dd < bd:
			bd = dd
			best = y[0]
	return best


func world_rect() -> Rect2:
	return Rect2(x0, z0, (hw - 1) * step, (hh - 1) * step)


func route(_from: Vector3, _to: Vector3) -> PackedVector3Array:
	return PackedVector3Array()


func respawn_point(_kind: String) -> Vector3:
	return spawn_pos


func poi_pos(id: String) -> Vector3:
	for p in pois:
		if p.id == id:
			return p.pos
	return spawn_pos


func node_ok(_n: Vector2i) -> bool:
	return false


# ---------------------------------------------------------------- arazi
func _bolge_terrain() -> void:
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/bolge_terrain.gdshader")
	terrain = Terrain.new(self, mat)
	add_child(terrain)
	terrain.build()
	# çarpışma: 401×401 kare yükseklik karoları (Jolt hızlı yükseklik alanı)
	var T := 401
	var tj := 0
	while tj < hh - 1:
		var ti := 0
		while ti < hw - 1:
			var hd := PackedFloat32Array()
			hd.resize(T * T)
			for j in T:
				var gj := mini(tj + j, hh - 1)
				for i in T:
					hd[j * T + i] = heights[gj * hw + mini(ti + i, hw - 1)]
			var body := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var hs := HeightMapShape3D.new()
			hs.map_width = T
			hs.map_depth = T
			hs.map_data = hd
			cs.shape = hs
			cs.scale = Vector3(step, 1.0, step)
			cs.position = Vector3(x0 + (ti + (T - 1) * 0.5) * step, 0.0, z0 + (tj + (T - 1) * 0.5) * step)
			body.add_child(cs)
			add_child(body)
			ti += T - 1
		tj += T - 1


# ---------------------------------------------------------------- su
func _water_mat(flow := 0.0) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/bolge_su.gdshader")
	m.set_shader_parameter("flow", flow)
	return m


func _ribbon(pts: Array, half_w: float, drop: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var L := 0.0
	var prev_l := Vector3.ZERO
	var prev_r := Vector3.ZERO
	var prev_u := 0.0
	for k in pts.size():
		var p := Vector3(pts[k][0], pts[k][1] - drop, pts[k][2])
		var a: Array = pts[maxi(k - 1, 0)]
		var b: Array = pts[mini(k + 1, pts.size() - 1)]
		var t := Vector3(b[0] - a[0], 0, b[2] - a[2]).normalized()
		var n := Vector3(-t.z, 0, t.x)
		var l := p + n * half_w
		var r := p - n * half_w
		if k > 0:
			L += Vector3(pts[k][0] - pts[k - 1][0], 0, pts[k][2] - pts[k - 1][2]).length()
			var u := L / 20.0
			for q in [[prev_l, prev_u, 0.0], [r, u, 1.0], [prev_r, prev_u, 1.0], [prev_l, prev_u, 0.0], [l, u, 0.0], [r, u, 1.0]]:
				st.set_normal(Vector3.UP)
				st.set_uv(Vector2(q[1], q[2]))
				st.add_vertex(q[0])
		prev_l = l
		prev_r = r
		prev_u = L / 20.0
	return st.commit()


func _bolge_water() -> void:
	for spec in [[bolge.nehir, 9.5, 0.45, 0.6], [bolge.dere, 3.6, 0.45, 1.2]]:
		var mi := MeshInstance3D.new()
		mi.mesh = _ribbon(spec[0], spec[1], spec[2])
		mi.material_override = _water_mat(spec[3])
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
	# göl: elips
	var g: Dictionary = bolge.gol
	var c := Vector3(g.pos[0], g.pos[1], g.pos[2])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rx: float = float(g.r) * 1.35
	var rz: float = float(g.r) * 1.1
	var S := 64
	for i in S:
		var a0 := TAU * i / S
		var a1 := TAU * (i + 1) / S
		for v in [Vector3.ZERO, Vector3(cos(a1) * rx, 0, sin(a1) * rz), Vector3(cos(a0) * rx, 0, sin(a0) * rz)]:
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(v.x, v.z) * 0.05)
			st.add_vertex(c + v)
	var lake := MeshInstance3D.new()
	lake.mesh = st.commit()
	lake.material_override = _water_mat()
	lake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(lake)
	# pirinç tarlası: hücre başına sığ su
	var st2 := SurfaceTool.new()
	st2.begin(Mesh.PRIMITIVE_TRIANGLES)
	for cell in bolge.tarla:
		var x := x0 + float(cell[0]) * step
		var z := z0 + float(cell[1]) * step
		var y: float = float(cell[2]) + 0.12
		var q := [Vector3(x, y, z), Vector3(x + step, y, z), Vector3(x + step, y, z + step), Vector3(x, y, z + step)]
		for idx in [0, 1, 2, 0, 2, 3]:
			st2.set_normal(Vector3.UP)
			st2.set_uv(Vector2.ZERO)
			st2.add_vertex(q[idx])
	var pad := MeshInstance3D.new()
	pad.mesh = st2.commit()
	var pm := _water_mat()
	pm.set_shader_parameter("deep_col", Color(0.24, 0.46, 0.4))
	pm.set_shader_parameter("shallow_col", Color(0.36, 0.58, 0.46))
	pad.material_override = pm
	pad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(pad)


# ---------------------------------------------------------------- yapılar
func _bolge_structures() -> void:
	for y in bolge.yapilar:
		var nm := String(y[0])
		var pos := Vector3(y[1], y[2], y[3])
		var yaw := deg_to_rad(float(y[4]))
		if nm == "manastir":
			place_model("manastir", "manastir", pos, yaw)
		else:
			Lego.place(self, nm, Transform3D(Basis(Vector3.UP, yaw), pos), 240.0, self)
	_poi("manastir", "Spinjitzu Manastırı", "simge", mon_pos)


# ---------------------------------------------------------------- doğa ağları (kodda kurulur)
static func _sphere(st: SurfaceTool, c: Vector3, r: Vector3, col: Color, seg := 8, rings := 5, jit := 0.0, seed := 0) -> void:
	var rr := RandomNumberGenerator.new()
	rr.seed = seed
	var pts := []
	for j in rings + 1:
		var row := []
		var ph := PI * j / rings
		for i in seg + 1:
			var th := TAU * i / seg
			var k := 1.0 + (rr.randf_range(-jit, jit) if (j > 0 and j < rings and i < seg) else 0.0)
			row.append(Vector3(sin(ph) * cos(th), cos(ph), sin(ph) * sin(th)))
		pts.append(row)
	for j in rings:
		for i in seg:
			var a: Vector3 = pts[j][i]
			var b: Vector3 = pts[j][i + 1]
			var cc: Vector3 = pts[j + 1][i + 1]
			var d: Vector3 = pts[j + 1][i]
			for v in [a, b, cc, a, cc, d]:
				st.set_color(col.darkened(0.12 * (1.0 - (v.y * 0.5 + 0.5))))
				st.set_normal(v.normalized())
				st.add_vertex(c + Vector3(v.x * r.x, v.y * r.y, v.z * r.z))


static func _cone(st: SurfaceTool, c: Vector3, r0: float, r1: float, h: float, col: Color, seg := 8) -> void:
	for i in seg:
		var a0 := TAU * i / seg
		var a1 := TAU * (i + 1) / seg
		var p0 := c + Vector3(cos(a0) * r0, 0, sin(a0) * r0)
		var p1 := c + Vector3(cos(a1) * r0, 0, sin(a1) * r0)
		var q0 := c + Vector3(cos(a0) * r1, h, sin(a0) * r1)
		var q1 := c + Vector3(cos(a1) * r1, h, sin(a1) * r1)
		var slope := (r0 - r1) / h
		var n0 := Vector3(cos(a0), slope, sin(a0)).normalized()
		var n1 := Vector3(cos(a1), slope, sin(a1)).normalized()
		for v in [[p0, n0], [q1, n1], [p1, n1], [p0, n0], [q0, n0], [q1, n1]]:
			st.set_color(col)
			st.set_normal(v[1])
			st.add_vertex(v[0])
		if r0 > 0.3:       # alt kapak (tombul çam katmanlarının altı)
			for v in [c, p1, p0]:
				st.set_color(col.darkened(0.3))
				st.set_normal(Vector3.DOWN)
				st.add_vertex(v)


func _tree_mesh(kind: String, near: bool) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var trunk := Color8(116, 78, 52)
	var seg := 10 if near else 6
	var rings := 6 if near else 3
	match kind:
		"yuvarlak":
			_cone(st, Vector3.ZERO, 0.55, 0.32, 3.8, trunk, 7)
			var leaves := [[Vector3(0, 5.0, 0), 2.6, 0], [Vector3(1.6, 4.2, 0.6), 1.9, 1], [Vector3(-1.4, 4.4, -0.9), 2.0, 1], [Vector3(0.4, 5.7, -1.5), 1.7, 0], [Vector3(-0.6, 6.0, 1.3), 1.6, 1]]
			for l in (leaves if near else leaves.slice(0, 3)):
				_sphere(st, l[0], Vector3(l[1], l[1] * 0.86, l[1]), Color8(96, 178, 60) if l[2] == 0 else Color8(70, 150, 52), seg, rings)
		"kiraz":
			_cone(st, Vector3.ZERO, 0.45, 0.25, 3.0, trunk, 7)
			var leaves := [[Vector3(0, 4.2, 0), 2.3, 0], [Vector3(1.4, 3.6, 0.4), 1.6, 1], [Vector3(-1.3, 3.7, -0.6), 1.7, 1], [Vector3(0.2, 4.6, 1.3), 1.5, 0]]
			for l in (leaves if near else leaves.slice(0, 2)):
				_sphere(st, l[0], Vector3(l[1], l[1] * 0.8, l[1]), Color8(250, 168, 196) if l[2] == 0 else Color8(236, 128, 166), seg, rings)
		"cam":
			_cone(st, Vector3.ZERO, 0.45, 0.25, 2.2, trunk, 6)
			var tiers := [[1.6, 3.0, 3.4], [3.8, 2.4, 3.0], [5.8, 1.8, 2.7], [7.6, 1.1, 2.4]]
			for k in tiers.size():
				var t: Array = tiers[k]
				_cone(st, Vector3(0, t[0], 0), t[1], 0.15, t[2], Color8(40, 120, 70) if k % 2 == 0 else Color8(30, 98, 60), 9 if near else 6)
		"bambu":
			var rr := RandomNumberGenerator.new()
			rr.seed = 5
			for k in 7:
				var a := k * 2.4
				var dd := 0.25 + 0.35 * rr.randf()
				var x := dd * cos(a)
				var z := dd * sin(a)
				var h := rr.randf_range(6.0, 10.0)
				var n := int(h / 1.4)
				for s in n:
					_cone(st, Vector3(x, s * 1.4, z), 0.12, 0.11, 1.32, Color8(132, 178, 70) if s % 2 == 0 else Color8(120, 166, 64), 5 if near else 4)
				if near:
					for j in 4:
						var aa := j * 1.57 + k
						_sphere(st, Vector3(x + 0.55 * cos(aa), h - 0.4 - j * 0.9, z + 0.55 * sin(aa)), Vector3(0.85, 0.16, 0.26), Color8(90, 160, 60), 6, 3)
				else:
					_sphere(st, Vector3(x, h - 1.0, z), Vector3(0.9, 1.4, 0.9), Color8(90, 160, 60), 5, 3)
	st.index()
	return st.commit()


func _rock_mesh(seed: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rr := RandomNumberGenerator.new()
	rr.seed = seed
	var seg := 7
	var rings := 4
	var pts := []
	for j in rings + 1:
		var row := []
		for i in seg:
			var ph := PI * j / rings
			var th := TAU * i / seg
			var k := 1.0 + (rr.randf_range(-0.22, 0.22) if (j > 0 and j < rings) else 0.0)
			row.append(Vector3(sin(ph) * cos(th) * 1.3 * k, cos(ph) * 0.75 * k + 0.25, sin(ph) * sin(th) * k))
		pts.append(row)
	for j in rings:
		for i in seg:
			var a: Vector3 = pts[j][i]
			var b: Vector3 = pts[j][(i + 1) % seg]
			var c: Vector3 = pts[j + 1][(i + 1) % seg]
			var d: Vector3 = pts[j + 1][i]
			for tri in [[a, b, c], [a, c, d]]:
				var n: Vector3 = (tri[1] - tri[0]).cross(tri[2] - tri[0]).normalized()
				if n.dot((tri[0] + tri[1] + tri[2]) / 3.0 - Vector3(0, 0.25, 0)) < 0.0:
					n = -n
					tri = [tri[0], tri[2], tri[1]]
				var shade := 0.85 + 0.15 * clampf(n.y, 0.0, 1.0)
				for v in tri:
					st.set_color(Color8(150, 146, 140) * shade)
					st.set_normal(n)
					st.add_vertex(v)
	return st.commit()


func _mm_inst(mesh: Mesh, xfs: Array, center: Vector3, vbegin: float, vend: float, shadow := true, ovr := true) -> void:
	if xfs.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = xfs.size()
	for i in xfs.size():
		mm.set_instance_transform(i, xfs[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	if ovr:
		mi.material_override = _vmat
	mi.visibility_range_begin = vbegin
	mi.visibility_range_end = vend
	mi.visibility_range_begin_margin = 20.0 if vbegin > 0.0 else 0.0
	mi.visibility_range_end_margin = 30.0 if vend > 0.0 else 0.0
	mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	# görünürlük aralığı düğümün kendi konumuna göre: hücre ortasına taşı
	mi.position = center
	for i in xfs.size():
		var t: Transform3D = xfs[i]
		t.origin -= center
		mm.set_instance_transform(i, t)


func _bolge_trees() -> void:
	var kinds := ["yuvarlak", "kiraz", "cam", "bambu"]
	var near_m := {}
	var far_m := {}
	for k in kinds:
		for v in VARYANT:
			if k == "bambu":
				near_m[[k, v]] = _tree_mesh(k, true)
				far_m[[k, v]] = _tree_mesh(k, false)
			else:
				near_m[[k, v]] = Puf.agac(k, true, 101 + v * 37 + k.length() * 7, _vmat)
				far_m[[k, v]] = Puf.agac(k, false, 101 + v * 37 + k.length() * 7, _vmat)
	var cells := {}
	var body := StaticBody3D.new()
	body.name = "AgacGovdeleri"
	add_child(body)
	for a in bolge.agac:
		var p := Vector3(a[0], float(a[1]) - 0.3, a[2])
		var s: float = a[4]
		var xf := Transform3D(Basis(Vector3.UP, deg_to_rad(float(a[5]))).scaled(Vector3(s, s, s)), p)
		var c := Vector2i(int(floor(p.x / VCELL)), int(floor(p.z / VCELL)))
		var key := [c, [String(a[3]), int(absf(a[0] * 7.0 + a[2] * 3.0)) % VARYANT]]
		if not cells.has(key):
			cells[key] = []
		cells[key].append(xf)
		if String(a[3]) != "bambu":
			_agac_yerleri.append([p, String(a[3]), s])
			var cs := CollisionShape3D.new()
			var cy := CylinderShape3D.new()
			cy.radius = 0.5 * s
			cy.height = 3.6 * s
			cs.shape = cy
			cs.position = p + Vector3(0, 1.8 * s, 0)
			body.add_child(cs)
	for key in cells.keys():
		var c: Vector2i = key[0]
		var ctr := Vector3((c.x + 0.5) * VCELL, 0, (c.y + 0.5) * VCELL)
		ctr.y = terrain_h(ctr.x, ctr.z)
		var pf: bool = key[1][0] != "bambu"
		_mm_inst(near_m[key[1]], cells[key], ctr, 0.0, TREE_NEAR, true, not pf)
		_mm_inst(far_m[key[1]], cells[key], ctr, TREE_NEAR, TREE_FAR, false, not pf)
	# kayalar
	var rocks := [_rock_mesh(1), _rock_mesh(2), _rock_mesh(3)]
	var rc := {}
	for k in bolge.kaya.size():
		var r: Array = bolge.kaya[k]
		var s: float = r[3]
		var p := Vector3(r[0], float(r[1]) - 0.2 * s, r[2])
		var xf := Transform3D(Basis(Vector3.UP, deg_to_rad(float(r[4]))).scaled(Vector3(s * 1.4, s * 1.2, s * 1.4)), p)
		var key := [Vector2i(int(floor(p.x / VCELL)), int(floor(p.z / VCELL))), k % 3]
		if not rc.has(key):
			rc[key] = []
		rc[key].append(xf)
		if s > 1.2:
			var cs := CollisionShape3D.new()
			var sp := SphereShape3D.new()
			sp.radius = s * 1.0
			cs.shape = sp
			cs.position = p + Vector3(0, 0.3 * s, 0)
			body.add_child(cs)
	for key in rc.keys():
		var c: Vector2i = key[0]
		var ctr := Vector3((c.x + 0.5) * VCELL, 0, (c.y + 0.5) * VCELL)
		_mm_inst(rocks[key[1]], rc[key], ctr, 0.0, 900.0, true)


func _tuft_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for q in 5:
		var a := q * 1.26
		var h := 0.45 + 0.2 * (q % 3) / 2.0
		var dx := cos(a)
		var dz := sin(a)
		var base0 := Vector3(-dz * 0.06 + dx * 0.05, 0, dx * 0.06 + dz * 0.05)
		var base1 := Vector3(dz * 0.06 + dx * 0.05, 0, -dx * 0.06 + dz * 0.05)
		var tip := Vector3(dx * 0.22, h, dz * 0.22)
		var n := Vector3(dx, 0.6, dz).normalized()
		for v in [[base0, Color8(78, 150, 48)], [tip, Color8(150, 214, 88)], [base1, Color8(78, 150, 48)]]:
			st.set_color(v[1])
			st.set_normal(n)
			st.add_vertex(v[0])
	return st.commit()


func _flower_mesh(col: Color) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_cone(st, Vector3.ZERO, 0.03, 0.02, 0.32, Color8(80, 150, 50), 4)
	for k in 3:
		var a := k * 2.1
		_sphere(st, Vector3(cos(a) * 0.18, 0.32 + k * 0.03, sin(a) * 0.18), Vector3(0.11, 0.07, 0.11), col, 6, 3)
		_cone(st, Vector3(cos(a) * 0.18, 0.0, sin(a) * 0.18), 0.02, 0.02, 0.3, Color8(80, 150, 50), 3)
	return st.commit()


func _bolge_grass() -> void:
	var tuft := _tuft_mesh()
	var flowers := [_flower_mesh(Color8(252, 214, 70)), _flower_mesh(Color8(250, 250, 240)), _flower_mesh(Color8(170, 120, 230)), _flower_mesh(Color8(240, 90, 80))]
	var rr := RandomNumberGenerator.new()
	rr.seed = 99
	var g_cells := {}
	var f_cells := {}
	var area := (hw - 1) * step
	var n := int(area * area / 14.0)
	for i in n:
		var x := x0 + rr.randf() * area
		var z := z0 + rr.randf() * area
		var gi := int((x - x0) / step)
		var gj := int((z - z0) / step)
		var kind := int(round(colors[(gj * hw + gi) * 4 + 3] / 16.0))
		if kind > 1:
			continue
		var y := terrain_h(x, z)
		var sx := terrain_h(x + 1.0, z) - y
		var sz := terrain_h(x, z + 1.0) - y
		if sx * sx + sz * sz > 0.3:
			continue
		var c := Vector2i(int(floor(x / GRASS_CELL)), int(floor(z / GRASS_CELL)))
		var s := rr.randf_range(0.8, 1.5)
		var xf := Transform3D(Basis(Vector3.UP, rr.randf() * TAU).scaled(Vector3(s, s, s)), Vector3(x, y - 0.02, z))
		if rr.randf() < 0.1:
			var fk := [c, rr.randi() % 4]
			if not f_cells.has(fk):
				f_cells[fk] = []
			f_cells[fk].append(xf)
		else:
			if not g_cells.has(c):
				g_cells[c] = []
			g_cells[c].append(xf)
	for c in g_cells.keys():
		var ctr := Vector3((c.x + 0.5) * GRASS_CELL, 0, (c.y + 0.5) * GRASS_CELL)
		_mm_inst(tuft, g_cells[c], ctr, 0.0, GRASS_FAR, false)
	for k in f_cells.keys():
		var c: Vector2i = k[0]
		var ctr := Vector3((c.x + 0.5) * GRASS_CELL, 0, (c.y + 0.5) * GRASS_CELL)
		_mm_inst(flowers[k[1]], f_cells[k], ctr, 0.0, GRASS_FAR + 30.0, false)


# ---------------------------------------------------------------- Ninjago: iki kule arasındaki kaya köprü + bulutlar
func _bolge_bridge() -> void:
	## Merdiven döşemesi köprünün üstünü taşır (çarpışma dahil); burada altındaki kaya kemer kurulur:
	## ortada ince (3 m), uçlara doğru kalınlaşıp iki kulenin duvarına gömülen, katmanlı kaya.
	var ends: Array = bolge.kopru_kaya
	var a := Vector3(ends[0][0], ends[0][1], ends[0][2])
	var b := Vector3(ends[1][0], ends[1][1], ends[1][2])
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var dir := Vector3(b.x - a.x, 0, b.z - a.z)
	var L := dir.length()
	dir /= L
	var rr := RandomNumberGenerator.new()
	rr.seed = 77
	var n := 18
	var ext := 8.0                                   # kulelerin içine gömülen pay
	for k in n:
		var t0 := float(k) / n
		var t1 := float(k + 1) / n
		var tm := (t0 + t1) * 0.5
		var u := tm * 2.0 - 1.0
		var top := lerpf(a.y, b.y, tm) - 0.55
		var thick := 3.0 + 22.0 * pow(absf(u), 2.2)
		var w := 6.2 + 1.6 * absf(u) + rr.randf_range(-0.4, 0.4)
		var c := a.lerp(b, tm)
		var len_k := L / n + (ext * 2.0 / n)
		var col := Color8(150, 136, 118) if k % 2 == 0 else Color8(138, 124, 108)
		var xf := Transform3D(Basis.looking_at(dir, Vector3.UP), Vector3(c.x, top - thick * 0.5, c.z) - dir * ext * (1.0 - tm * 2.0))
		_box_into(st, xf, Vector3(w, thick, len_k * 1.08), col)
		# kenar taşları: kemerin iki yanında düzensiz çıkıntılar (el yapımı taş görünümü)
		for sd in [-1.0, 1.0]:
			var side: Vector3 = Vector3(-dir.z, 0, dir.x) * float(sd)
			var lump := Transform3D(Basis.looking_at(dir, Vector3.UP), xf.origin + side * (w * 0.5) + Vector3(0, rr.randf_range(-thick * 0.3, thick * 0.3), 0))
			_box_into(st, lump, Vector3(1.2, minf(thick * 0.6, 4.0), len_k * 0.8), col.darkened(0.1))
	var mi := MeshInstance3D.new()
	mi.name = "KayaKopru"
	mi.mesh = st.commit()
	mi.material_override = _vmat
	add_child(mi)


static func _box_into(st: SurfaceTool, xf: Transform3D, size: Vector3, col: Color) -> void:
	var h := size * 0.5
	var faces := [[Vector3.RIGHT, Vector3.UP, Vector3.BACK], [Vector3.LEFT, Vector3.UP, Vector3.FORWARD], [Vector3.UP, Vector3.BACK, Vector3.RIGHT],
		[Vector3.DOWN, Vector3.FORWARD, Vector3.RIGHT], [Vector3.BACK, Vector3.UP, Vector3.LEFT], [Vector3.FORWARD, Vector3.UP, Vector3.RIGHT]]
	for f in faces:
		var nrm: Vector3 = f[0]
		var u: Vector3 = f[1]
		var v: Vector3 = f[2]
		var c := nrm * h
		var uu := u * h
		var vv := v * h
		var q := [c - uu - vv, c - uu + vv, c + uu + vv, c + uu - vv]
		var shade := 0.82 + 0.18 * maxf(nrm.y, 0.0) if nrm.y >= 0.0 else 0.7
		for idx in [0, 2, 1, 0, 3, 2]:
			st.set_color(col * shade)
			st.set_normal(xf.basis * nrm)
			st.add_vertex(xf * (q[idx] as Vector3))


func _bolge_clouds() -> void:
	## kulelerin belinde asılı tombul bulutlar (çarpışmasız, gölge düşürmez)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rr := RandomNumberGenerator.new()
	rr.seed = 9
	for k in 7:
		var p := Vector3(rr.randf_range(-9, 9), rr.randf_range(-1.5, 2.0), rr.randf_range(-5, 5))
		var r := rr.randf_range(4.5, 8.0)
		_sphere(st, p, Vector3(r * 1.3, r * 0.75, r), Color(1, 1, 1), 10, 6)
	var cloud := st.commit()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.albedo_color = Color(1, 1, 1)
	mat.emission_enabled = true
	mat.emission = Color(0.55, 0.58, 0.65)
	mat.emission_energy_multiplier = 0.35
	mat.roughness = 1.0
	var xfs := []
	for c in bolge.bulut:
		var s: float = float(c[3]) * 1.6
		xfs.append(Transform3D(Basis(Vector3.UP, deg_to_rad(float(c[4]))).scaled(Vector3(s, s, s)), Vector3(c[0], c[1], c[2])))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = cloud
	mm.instance_count = xfs.size()
	for i in xfs.size():
		mm.set_instance_transform(i, xfs[i])
	var mi := MultiMeshInstance3D.new()
	mi.name = "Bulutlar"
	mi.multimesh = mm
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


# ---------------------------------------------------------------- pofuduk çalılar ve oyuncuyu izleyen çimen
func _zemin_tur(x: float, z: float) -> int:
	var gi := clampi(int((x - x0) / step + 0.5), 0, hw - 1)
	var gj := clampi(int((z - z0) / step + 0.5), 0, hh - 1)
	return int(round(colors[(gj * hw + gi) * 4 + 3] / 16.0))


func _egim(x: float, z: float) -> float:
	var y := terrain_h(x, z)
	return Vector2(terrain_h(x + 1.0, z) - y, terrain_h(x, z + 1.0) - y).length()


func _bolge_calilar() -> void:
	var meshes := [Puf.agac("cali", true, 11, _vmat), Puf.agac("cali", true, 23, _vmat), Puf.agac("cali", true, 37, _vmat)]
	var rr := RandomNumberGenerator.new()
	rr.seed = 404
	var cells := {}
	var pts := []
	# ağaç diplerinde 0-3 çalı (koru kenarı hissi)
	for t in _agac_yerleri:
		if t[1] == "cam":
			continue
		var p: Vector3 = t[0]
		for k in rr.randi_range(0, 3):
			var a := rr.randf() * TAU
			var d: float = rr.randf_range(2.5, 6.0) * float(t[2])
			pts.append(Vector2(p.x + cos(a) * d, p.z + sin(a) * d))
	# çayırlarda lekeler hâlinde öbekler
	var nz := FastNoiseLite.new()
	nz.seed = 7
	nz.frequency = 0.012
	var area := (hw - 1) * step
	for i in 2600:
		var x := x0 + rr.randf() * area
		var z := z0 + rr.randf() * area
		if nz.get_noise_2d(x, z) < 0.28:
			continue
		for k in rr.randi_range(2, 6):
			pts.append(Vector2(x + rr.randf_range(-6, 6), z + rr.randf_range(-6, 6)))
	for q in pts:
		if _zemin_tur(q.x, q.y) > 1 or _egim(q.x, q.y) > 0.45:
			continue
		var y := terrain_h(q.x, q.y)
		var s := rr.randf_range(0.8, 1.6)
		var xf := Transform3D(Basis(Vector3.UP, rr.randf() * TAU).scaled(Vector3(s, s * rr.randf_range(0.8, 1.1), s)), Vector3(q.x, y - 0.15, q.y))
		var key := [Vector2i(int(floor(q.x / VCELL)), int(floor(q.y / VCELL))), rr.randi() % 3]
		if not cells.has(key):
			cells[key] = []
		cells[key].append(xf)
	for key in cells.keys():
		var c: Vector2i = key[0]
		var ctr := Vector3((c.x + 0.5) * VCELL, 0, (c.y + 0.5) * VCELL)
		ctr.y = terrain_h(ctr.x, ctr.z)
		_mm_inst(meshes[key[1]], cells[key], ctr, 0.0, 240.0, true, false)


func _cayir_ot() -> void:
	var himg := Image.create_from_data(hw, hh, false, Image.FORMAT_RF, heights.to_byte_array())
	var cimg := Image.create_from_data(hw, hh, false, Image.FORMAT_RGBA8, colors)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/cayir_ot.gdshader")
	mat.set_shader_parameter("hmap", ImageTexture.create_from_image(himg))
	mat.set_shader_parameter("ctex", ImageTexture.create_from_image(cimg))
	mat.set_shader_parameter("map_origin", Vector2(x0 - step * 0.5, z0 - step * 0.5))
	mat.set_shader_parameter("map_size", Vector2(hw * step, hh * step))
	mat.set_shader_parameter("texel", Vector2(1.0 / hw, 1.0 / hh))
	mat.set_shader_parameter("cell_m", step)
	mat.set_shader_parameter("spacing", OT_ARALIK)
	mat.set_shader_parameter("radius", OT_R)
	var xfs := []
	var n := int(OT_R / OT_ARALIK)
	for j in range(-n, n + 1):
		for i in range(-n, n + 1):
			var o := Vector3(i * OT_ARALIK, 0, j * OT_ARALIK)
			if o.length() <= OT_R:
				xfs.append(Transform3D(Basis(), o))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = Puf.ot_obegi()
	mm.instance_count = xfs.size()
	for i in xfs.size():
		mm.set_instance_transform(i, xfs[i])
	_ot = MultiMeshInstance3D.new()
	_ot.name = "Cayir"
	_ot.multimesh = mm
	_ot.material_override = mat
	_ot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_ot.custom_aabb = AABB(Vector3(-OT_R - 2, -500, -OT_R - 2), Vector3(OT_R * 2 + 4, 2000, OT_R * 2 + 4))
	add_child(_ot)
	print("ÇAYIR ot öbeği: ", xfs.size())


func _process(delta: float) -> void:
	super(delta)
	if _ot:
		var cam := get_viewport().get_camera_3d()
		if cam:
			var p := cam.global_position
			_ot.global_position = Vector3(snappedf(p.x, OT_ARALIK), 0.0, snappedf(p.z, OT_ARALIK))


# Bölge ışığı: daha az ortam ışığı, biraz daha güçlü güneş → belirgin gölge/ışık ayrımı (Fortnite çayırları)
func update_time(h: float, force := false) -> void:
	super(h, force)
	if env:
		env.ambient_light_energy *= 0.62
	if sun:
		sun.light_energy *= 1.18
