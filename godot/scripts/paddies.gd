extends Node3D
class_name Paddies
## Pirinç Tarlaları: basamak basamak su gözleri. world.json "paddies":
##   mask: dört köşesi aynı basamakta olan 4 m kareler (oyun/sınama için),
##   u: düğümlerde sürekli basamak alanı (tam kısım = basamak, kesir = basamak içindeki konum; 65535 = basamak dışı).
## Su ve toprak setler u'nun düzgün eş eğrilerinden çizilir: kenarlar 4 m ızgara basamağı değil, kıvrımlı çizgi olur.
## Her basamak: 12 cm su, aşağı kenarında set (yamaca inen toprak duvar), yakında sıra sıra genç pirinç.

const LIFT := 0.12          # su yüzeyi basamağın bu kadar üstünde
const CHUNK := 16           # 16 × 16 göz = 64 m'lik çizim parçaları
const SUB := 4              # basamak sınırı geçen gözde su 1 m'lik alt karelerle çizilir
const RICE_GAP := 0.8       # pirinç öbekleri arası (m)
const RICE_VIS := 120.0
const BUND_W := 0.6
const BUND_TOP := 0.32      # set üstü basamağın bu kadar üstünde (suyun üstünde kalır)
const BUND_DROP := 3.0      # set yamaca doğru bu kadar iner (alttaki basamakla arası görünmesin)

var x0 := 0.0
var z0 := 0.0
var step := 4.0
var band := 2.5
var w := 0
var h := 0
var mask := PackedByteArray()
var u := PackedFloat32Array()   # (h + 1) × (w + 1) düğüm; < 0 = basamak dışı
var _water_mat: StandardMaterial3D
var _rice_mat: StandardMaterial3D
var _bund_mat: StandardMaterial3D


func build(d: Dictionary, _world: Node) -> void:
	x0 = float(d.x0)
	z0 = float(d.z0)
	step = float(d.step)
	band = float(d.get("band", 2.5))
	w = int(d.w)
	h = int(d.h)
	mask = Marshalls.base64_to_raw(String(d.mask))
	var raw := Marshalls.base64_to_raw(String(d.u))
	u.resize((w + 1) * (h + 1))
	for k in u.size():
		var v := raw.decode_u16(k * 2)
		u[k] = -1.0 if v == 65535 else v / 1000.0
	_materials()
	var rice := _rice_mesh()
	var bund := BoxMesh.new()
	bund.size = Vector3.ONE
	for cj in range(0, h, CHUNK):
		for ci in range(0, w, CHUNK):
			_chunk(ci, cj, rice, bund)


func _center(i: int, j: int) -> Vector2:
	return Vector2(x0 + (i + 0.5) * step, z0 + (j + 0.5) * step)


func _un(i: int, j: int) -> float:
	if i < 0 or j < 0 or i > w or j > h:
		return -1.0
	return u[j * (w + 1) + i]


func _cell_ok(i: int, j: int) -> bool:
	return _un(i, j) >= 0.0 and _un(i + 1, j) >= 0.0 and _un(i, j + 1) >= 0.0 and _un(i + 1, j + 1) >= 0.0


func u_at(x: float, z: float) -> float:
	## sürekli basamak alanı (çift doğrusal); basamak dışı → -1
	var fx := (x - x0) / step
	var fz := (z - z0) / step
	var i := int(floor(fx))
	var j := int(floor(fz))
	if not _cell_ok(i, j):
		return -1.0
	var a := fx - i
	var b := fz - j
	return lerpf(lerpf(_un(i, j), _un(i + 1, j), a), lerpf(_un(i, j + 1), _un(i + 1, j + 1), a), b)


func cells() -> Array:
	var out := []
	for j in h:
		for i in w:
			if mask[j * w + i] != 0:
				out.append(_center(i, j))
	return out


func water_y(x: float, z: float) -> float:
	var v := u_at(x, z)
	if v < 0.0:
		return NAN
	return floor(v) * band + LIFT


func _materials() -> void:
	_water_mat = StandardMaterial3D.new()
	_water_mat.albedo_color = Color(0.16, 0.19, 0.13)
	_water_mat.roughness = 0.05
	_water_mat.metallic_specular = 0.6
	_rice_mat = StandardMaterial3D.new()
	_rice_mat.vertex_color_use_as_albedo = true
	_rice_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_rice_mat.roughness = 0.75
	_rice_mat.backlight_enabled = true
	_rice_mat.backlight = Color(0.25, 0.35, 0.1)
	_bund_mat = Mats.get_mat("siva", Color(0.4, 0.47, 0.24))     # çimenli toprak


func _rice_mesh() -> ArrayMesh:
	## genç pirinç öbeği: dışa eğilen 7 ince yaprak; dip koyu yeşil, uç sarımsı yeşil
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for b in 7:
		var a := TAU * b / 7.0 + rng.randf_range(-0.3, 0.3)
		var out := Vector3(cos(a), 0, sin(a))
		var side := Vector3(-out.z, 0, out.x) * 0.022
		var hgt := rng.randf_range(0.42, 0.62)
		var tip := out * rng.randf_range(0.12, 0.22) + Vector3(0, hgt, 0)
		var n := (out * 0.4 + Vector3.UP).normalized()
		var base := out * 0.03
		for v in [[base - side, Color(0.16, 0.30, 0.08)], [base + side, Color(0.16, 0.30, 0.08)], [tip, Color(0.55, 0.68, 0.22)]]:
			st.set_color(v[1])
			st.set_normal(n)
			st.add_vertex(v[0])
	return st.commit()


func _chunk(ci: int, cj: int, rice: Mesh, bund: Mesh) -> void:
	var verts := PackedVector3Array()
	var rice_x: Array = []
	var bund_x: Array = []
	var rng := RandomNumberGenerator.new()
	rng.seed = ci * 7919 + cj
	var per := int(step / RICE_GAP)
	for j in range(cj, mini(cj + CHUNK, h)):
		for i in range(ci, mini(ci + CHUNK, w)):
			if not _cell_ok(i, j):
				continue
			var ax := x0 + i * step
			var az := z0 + j * step
			var c := [_un(i, j), _un(i + 1, j), _un(i + 1, j + 1), _un(i, j + 1)]
			var kmin := floorf(minf(minf(c[0], c[1]), minf(c[2], c[3])))
			var kmax := floorf(maxf(maxf(c[0], c[1]), maxf(c[2], c[3])))
			# su: tek basamaklı gözde tek kare, sınır geçen gözde 1 m alt kareler (her biri kendi basamağında)
			var n := 1 if kmin == kmax else SUB
			var s := step / n
			for b in n:
				for a in n:
					var px := ax + (a + 0.5) * s
					var pz := az + (b + 0.5) * s
					var y := floorf(u_at(px, pz)) * band + LIFT
					_quad(verts, ax + a * s, az + b * s, s, y)
			# setler: basamak sınırının (u = tam sayı) bu gözden geçen parçaları
			var k := kmin + 1.0
			while k <= kmax:
				for seg in _iso(c, k):
					var p0 := Vector3(ax + seg[0].x * step, 0, az + seg[0].y * step)
					var p1 := Vector3(ax + seg[1].x * step, 0, az + seg[1].y * step)
					var gdir := Vector3((c[1] - c[0] + c[2] - c[3]) * 0.5, 0, (c[3] - c[0] + c[2] - c[1]) * 0.5)
					_bund(bund_x, p0, p1, k * band, -gdir)
				k += 1.0
			# basamak alanının dış kenarı: komşu göz basamak dışıysa kenar boyunca set
			for e in [[0, -1, 0, 1], [1, 0, 1, 2], [0, 1, 3, 2], [-1, 0, 0, 3]]:
				if _cell_ok(i + e[0], j + e[1]):
					continue
				var corners := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
				var q0: Vector2 = corners[e[2]]
				var q1: Vector2 = corners[e[3]]
				var top := maxf(floorf(c[e[2]]), floorf(c[e[3]])) * band
				_bund(bund_x, Vector3(ax + q0.x * step, 0, az + q0.y * step), Vector3(ax + q1.x * step, 0, az + q1.y * step), top, Vector3(e[0], 0, e[1]))
			# pirinç: sıra sıra, setlere değmeden
			for a in per:
				for b in per:
					var p := Vector3(ax + (a + 0.5) * RICE_GAP + rng.randf_range(-0.08, 0.08), 0,
						az + (b + 0.5) * RICE_GAP + rng.randf_range(-0.05, 0.05))
					var uv := u_at(p.x, p.z)
					var fr := uv - floorf(uv)
					if uv < 0.0 or fr < 0.04 or fr > 0.985:
						continue
					p.y = floorf(uv) * band + LIFT - 0.06
					var sc := rng.randf_range(0.8, 1.15)
					rice_x.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(sc, sc, sc)), p))
	if verts.is_empty():
		return
	var norms := PackedVector3Array()
	norms.resize(verts.size())
	norms.fill(Vector3.UP)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var wm := MeshInstance3D.new()
	wm.layers = World.LAYER_WIDE
	wm.mesh = am
	wm.material_override = _water_mat
	wm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wm.visibility_range_end = 3000.0
	add_child(wm)
	_mm(rice, rice_x, _rice_mat, RICE_VIS, false)
	_mm(bund, bund_x, _bund_mat, 1600.0, true)


static func _quad(verts: PackedVector3Array, ax: float, az: float, s: float, y: float) -> void:
	var q := [Vector3(ax, y, az), Vector3(ax + s, y, az), Vector3(ax + s, y, az + s), Vector3(ax, y, az + s)]
	for k in [0, 1, 2, 0, 2, 3]:
		verts.append(q[k])


static func _iso(c: Array, t: float) -> Array:
	## kare içinde u = t eş eğrisi (yürüyen kareler): köşeler 0 (0,0), 1 (1,0), 2 (1,1), 3 (0,1); dönüş: [[Vector2, Vector2], …]
	var pos := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
	var cut := {}
	for e in 4:
		var a: float = c[e]
		var b: float = c[(e + 1) % 4]
		if (a >= t) != (b >= t):
			var f := (t - a) / (b - a)
			cut[e] = (pos[e] as Vector2).lerp(pos[(e + 1) % 4], f)
	var ks := cut.keys()
	if ks.size() == 2:
		return [[cut[ks[0]], cut[ks[1]]]]
	if ks.size() == 4:
		# eyer durumu: ortadaki değere göre eşle
		var mid: float = (float(c[0]) + float(c[1]) + float(c[2]) + float(c[3])) * 0.25
		if (mid >= t) == (float(c[0]) >= t):
			return [[cut[0], cut[1]], [cut[2], cut[3]]]
		return [[cut[0], cut[3]], [cut[1], cut[2]]]
	return []


func _bund(out: Array, p0: Vector3, p1: Vector3, top: float, downhill: Vector3) -> void:
	## set: üstü basamak kenarında, gövdesi aşağı yamaca doğru ~35° yatık toprak sırt (dikey tepsi kenarı gibi durmasın)
	var d := p1 - p0
	var L := d.length()
	if L < 0.05:
		return
	var axis := d / L
	var bas := Basis.looking_at(axis, Vector3.UP)
	var s := signf(bas.x.dot(downhill))
	bas = bas.rotated(axis, -s * deg_to_rad(35.0))     # üst uç yokuş yukarı, alt uç yamaca
	var hgt := BUND_TOP + BUND_DROP
	var c := (p0 + p1) * 0.5 + Vector3(0, top + BUND_TOP, 0) - bas.y * hgt * 0.5
	out.append(Transform3D(bas.scaled_local(Vector3(BUND_W, hgt, L + 0.35)), c))


func _mm(mesh: Mesh, xs: Array, mat: Material, vis: float, shadow: bool) -> void:
	if xs.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = xs.size()
	for k in xs.size():
		mm.set_instance_transform(k, xs[k])
	var mi := MultiMeshInstance3D.new()
	mi.layers = World.LAYER_WIDE
	mi.multimesh = mm
	mi.material_override = mat
	mi.visibility_range_end = vis
	mi.visibility_range_end_margin = vis * 0.15
	mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	if not shadow:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
