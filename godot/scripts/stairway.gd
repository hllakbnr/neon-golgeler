extends Node3D
class_name Stairway
## Kasırga Manastırı merdiveni: kaya kulesinin çevresinde kıvrılarak zirveye çıkan taş merdiven (world.json stair_path).
## Görünüş: 18 cm basamaklar, sahanlık taşları, iki yanda taş duvar, sahanlıklarda taş fenerler, aralıklarla torii kapıları.
## Çarpışma: basamak burunlarının ortasından geçen eğik rampalar + iki yan duvar → yürürken takılma yok, kenardan düşme yok.

const WIDTH := 4.0          # basamak genişliği
const RISER := 0.18         # stil rehberi: basamak 0.18 × 0.30
const WALL_T := 0.5
const WALL_OUT := 0.95      # uçurum tarafı korkuluk
const WALL_IN := 0.6        # kaya tarafı bordür
const MAX_SHAPES := 150     # Jolt bileşik şekil sınırının altında
const VIS := 2600.0

var pts: Array[Vector3] = []
var center := Vector3.ZERO
var landings: Array = []    # [orta nokta, yatay yön, dış yön işareti]
var bodies: Array[StaticBody3D] = []
var _shapes := 0


func build(path: Array, mon: Vector3) -> void:
	for q in path:
		pts.append(Vector3(q[0], q[1], q[2]))
	center = mon
	if pts.size() < 2:
		return
	var steps: Array = []
	var slabs: Array = []
	var walls: Array = []
	var run_start := -1
	for i in pts.size() - 1:
		var a := pts[i]
		var b := pts[i + 1]
		var hd := Vector3(b.x - a.x, 0, b.z - a.z)
		var L := hd.length()
		if L < 0.05:
			continue
		var d := hd / L
		var side := Vector3(-d.z, 0, d.x)
		var mid := (a + b) * 0.5
		var sg := signf(side.dot(Vector3(mid.x - center.x, 0, mid.z - center.z)))
		if sg == 0.0:
			sg = 1.0
		var yb := Basis.looking_at(d, Vector3.UP)
		var dy := b.y - a.y
		if dy < 0.01:
			# sahanlık: tek düz taş
			slabs.append(Transform3D(yb.scaled_local(Vector3(WIDTH + 0.2, 0.5, L + 0.3)), mid - Vector3(0, 0.25, 0)))
			if run_start < 0:
				run_start = i
		else:
			if run_start >= 0:
				_landing(run_start, i)
				run_start = -1
			var n := maxi(1, roundi(dy / RISER))
			var tread := L / n
			for k in n:
				var top := a.y + dy * (k + 1) / n
				var hgt := dy / n + 0.45
				var c := a + d * tread * (k + 0.5)
				steps.append(Transform3D(yb.scaled_local(Vector3(WIDTH, hgt, tread + 0.02)), Vector3(c.x, top - hgt * 0.5, c.z)))
		# eğik rampa çarpışması: üst yüzü basamak burunları ile basamak dipleri arasından geçer
		var ra := a + Vector3(0, 0.09 if dy >= 0.01 else 0.0, 0)
		var rb := b + Vector3(0, 0.09 if dy >= 0.01 else 0.0, 0)
		var rd := rb - ra
		var rbas := Basis.looking_at(rd.normalized(), Vector3.UP)
		_box_shape(Vector3(WIDTH + 0.4, 0.4, rd.length() + 0.3), Transform3D(rbas, (ra + rb) * 0.5 - rbas.y * 0.2))
		# iki yan duvar (eğime paralel)
		for wside in [[sg, WALL_OUT], [-sg, WALL_IN]]:
			var off: Vector3 = side * float(wside[0]) * (WIDTH * 0.5 + WALL_T * 0.5)
			var hh: float = wside[1]
			var wl := rd.length() + 0.35
			var wx := Transform3D(rbas, (a + b) * 0.5 + off + rbas.y * (hh * 0.5 - 0.15))
			walls.append(Transform3D(wx.basis.scaled_local(Vector3(WALL_T, hh + 0.3, wl)), wx.origin))
			_box_shape(Vector3(WALL_T, hh + 0.3, wl), wx)
	if run_start >= 0:
		_landing(run_start, pts.size() - 1)
	var unit := BoxMesh.new()
	unit.size = Vector3.ONE
	_mm(unit, steps, Mats.get_mat("granit", Color(0.74, 0.71, 0.66)))
	_mm(unit, slabs, Mats.get_mat("kaldirim", Color(0.78, 0.75, 0.7)))
	_mm(unit, walls, Mats.get_mat("tas_duvar", Color(0.72, 0.69, 0.64)))
	_lanterns()
	_torii()


func _landing(i0: int, i1: int) -> void:
	var a := pts[i0]
	var b := pts[i1]
	var hd := Vector3(b.x - a.x, 0, b.z - a.z)
	if hd.length() < 0.5:
		return
	var d := hd.normalized()
	var mid := (a + b) * 0.5
	var side := Vector3(-d.z, 0, d.x)
	var sg := signf(side.dot(Vector3(mid.x - center.x, 0, mid.z - center.z)))
	landings.append([mid, d, sg if sg != 0.0 else 1.0])


func _box_shape(size: Vector3, xf: Transform3D) -> void:
	if _shapes % MAX_SHAPES == 0:
		var sb := StaticBody3D.new()
		sb.name = "MerdivenGovde%d" % bodies.size()
		add_child(sb)
		bodies.append(sb)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = size
	cs.shape = bs
	cs.transform = xf
	bodies[bodies.size() - 1].add_child(cs)
	_shapes += 1


func _mm(mesh: Mesh, xforms: Array, mat: Material, vis := VIS) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = xforms.size()
	for i in xforms.size():
		mm.set_instance_transform(i, xforms[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.material_override = mat
	mmi.visibility_range_end = vis
	mmi.visibility_range_end_margin = vis * 0.08
	add_child(mmi)
	return mmi


static func _cyl(r_top: float, r_bot: float, h: float, sides := 6) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r_top
	c.bottom_radius = r_bot
	c.height = h
	c.radial_segments = sides
	c.rings = 1
	return c


static func _merge(parts: Array) -> ArrayMesh:
	## parts: [mesh, Transform3D] → tek yüzeyli mesh
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for p in parts:
		st.append_from(p[0], 0, p[1])
	st.generate_tangents()
	return st.commit()


func _lanterns() -> void:
	## taş fener (tōrō): altıgen ayak, direk, tabla, ışık kutusu, çatı, tepelik; kaya tarafındaki düzlükte durur
	var T := func(y: float) -> Transform3D: return Transform3D(Basis(), Vector3(0, y, 0))
	var body := _merge([[_cyl(0.42, 0.5, 0.25), T.call(0.125)], [_cyl(0.14, 0.17, 0.9), T.call(0.7)], [_cyl(0.42, 0.36, 0.16), T.call(1.23)],
		[_cyl(0.62, 0.12, 0.34, 6), T.call(1.92)], [_cyl(0.06, 0.12, 0.22, 6), T.call(2.19)]])
	var fire := _merge([[_cyl(0.27, 0.27, 0.44, 6), T.call(1.53)]])
	var xs: Array = []
	for L in landings:
		var mid: Vector3 = L[0]
		var d: Vector3 = L[1]
		var side := Vector3(-d.z, 0, d.x) * -float(L[2])      # kaya tarafı
		xs.append(Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)), mid + side * (WIDTH * 0.5 + WALL_T + 0.9)))
	_mm(body, xs, Mats.get_mat("granit", Color(0.55, 0.53, 0.5)), 3000.0)
	var glow := StandardMaterial3D.new()
	glow.albedo_color = Color(1.0, 0.78, 0.45)
	glow.emission_enabled = true
	glow.emission = Color(1.0, 0.62, 0.28)
	glow.emission_energy_multiplier = 4.0
	_mm(fire, xs, glow, 3000.0)          # gece uzaktan kuleye dolanan ışık dizisi görünür
	for x in xs:
		var l := OmniLight3D.new()
		l.position = (x as Transform3D).origin + Vector3(0, 1.55, 0)
		l.light_color = Color(1.0, 0.68, 0.38)
		l.light_energy = 1.6
		l.omni_range = 9.0
		l.distance_fade_enabled = true
		l.distance_fade_begin = 500.0
		l.distance_fade_length = 150.0
		add_child(l)


func _torii() -> void:
	## kırmızı torii: iki direk, kara üst kiriş (kasagi), kırmızı alt kirişler (shimaki, nuki), ortada levha
	var red := Mats.get_mat("ahsap", Color(0.78, 0.15, 0.08))
	var black := Mats.get_mat("ahsap", Color(0.09, 0.08, 0.08))
	var B := func(sz: Vector3, p: Vector3) -> Array:
		var b := BoxMesh.new()
		b.size = sz
		return [b, Transform3D(Basis(), p)]
	var span := WIDTH * 0.5 + WALL_T + 0.45
	var red_parts := [B.call(Vector3(span * 2 + 1.6, 0.34, 0.42), Vector3(0, 5.55, 0)), B.call(Vector3(span * 2 + 0.7, 0.28, 0.24), Vector3(0, 4.7, 0)),
		B.call(Vector3(0.3, 0.8, 0.2), Vector3(0, 5.12, 0))]
	var black_parts := [B.call(Vector3(span * 2 + 2.2, 0.32, 0.6), Vector3(0, 5.88, 0))]
	for sd in [-1.0, 1.0]:
		red_parts.append([_cyl(0.24, 0.28, 5.7, 12), Transform3D(Basis(), Vector3(sd * span, 2.85, 0))])
		black_parts.append([_cyl(0.33, 0.33, 0.45, 12), Transform3D(Basis(), Vector3(sd * span, 0.22, 0))])
	var red_mesh := _merge(red_parts)
	var black_mesh := _merge(black_parts)
	var xs: Array = []
	var d0 := Vector3(pts[1].x - pts[0].x, 0, pts[1].z - pts[0].z).normalized()
	xs.append(Transform3D(Basis(Vector3.UP, atan2(d0.x, d0.z)), pts[0] - d0 * 3.0))
	var picks := {}
	for q in [0.25, 0.5, 0.75]:              # plan: üç sahanlıkta torii (+ başta ve zirvede)
		picks[clampi(roundi(landings.size() * q), 0, landings.size() - 1)] = true
	for i in landings.size():
		if picks.has(i):
			var L: Array = landings[i]
			var d: Vector3 = L[1]
			xs.append(Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)), L[0]))
	var n := pts.size()
	var de := Vector3(pts[n - 1].x - pts[n - 2].x, 0, pts[n - 1].z - pts[n - 2].z).normalized()
	xs.append(Transform3D(Basis(Vector3.UP, atan2(de.x, de.z)), pts[n - 2]))
	_mm(red_mesh, xs, red)
	_mm(black_mesh, xs, black)
