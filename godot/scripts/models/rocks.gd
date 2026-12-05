extends RefCounted
class_name RockKit
## LEGO tarzı kayalar: pahlı tuğla blokları üst üste (6 çeşit, ~1 m). Örnek rengi × blok tonu (köşe rengi).

static var _cache := {}
static var _mat: StandardMaterial3D


static func mesh(variant: int) -> ArrayMesh:
	## LEGO tarzı kaya: üst üste, küçülerek ve kayarak dizilmiş pahlı tuğla blokları (1 m birim)
	if _cache.has(variant):
		return _cache[variant]
	var rng := RandomNumberGenerator.new()
	rng.seed = variant * 101 + 5
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var layers := rng.randi_range(3, 5)
	var hx := rng.randf_range(0.45, 0.55)
	var hz := rng.randf_range(0.38, 0.5)
	var cx := 0.0
	var cz := 0.0
	var y := -0.12
	var lh := 0.7 / layers
	for i in layers:
		_bevel_box(st, Vector3(cx, y + lh * 0.5, cz), Vector3(hx, lh * 0.5, hz), 0.035, 0.9 + 0.12 * rng.randf())
		y += lh
		hx *= rng.randf_range(0.62, 0.85)
		hz *= rng.randf_range(0.62, 0.85)
		cx += rng.randf_range(-0.12, 0.12)
		cz += rng.randf_range(-0.12, 0.12)
	st.generate_normals()
	var am := st.commit()
	am.surface_set_material(0, material())
	_cache[variant] = am
	return am


static func _bevel_box(st: SurfaceTool, c: Vector3, h: Vector3, b: float, shade: float) -> void:
	## pahlı kutu: iç kutunun 6 yüzü + 12 pah şeridi (köşeler küçük üçgen); düz gölgeli
	var e := Vector3(h.x - b, h.y - b, h.z - b)
	var dirs := [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD]
	st.set_color(Color(shade, shade, shade))
	st.set_smooth_group(0xFFFFFFFF)
	for d in dirs:
		var u: Vector3 = Vector3.UP if absf(d.y) < 0.5 else Vector3.RIGHT
		var v: Vector3 = (d as Vector3).cross(u)
		var su := absf(u.dot(e)) if true else 0.0
		var sv := absf(v.dot(e))
		var p: Vector3 = c + (d as Vector3) * absf((d as Vector3).dot(h))
		var q := [p - u * su - v * sv, p + u * su - v * sv, p + u * su + v * sv, p - u * su + v * sv]
		_quad(st, q, d)
		# pah: yüz kenarından komşu yüze eğik şerit
		for k in 4:
			var a: Vector3 = q[k]
			var bb: Vector3 = q[(k + 1) % 4]
			var mid := (a + bb) * 0.5 - p
			var out := mid.normalized()
			var a2: Vector3 = a - (d as Vector3) * b + out * b
			var b2: Vector3 = bb - (d as Vector3) * b + out * b
			_quad(st, [a, bb, b2, a2], ((d as Vector3) + out).normalized())


static func _quad(st: SurfaceTool, q: Array, n: Vector3) -> void:
	var nn := ((q[1] as Vector3) - (q[0] as Vector3)).cross((q[2] as Vector3) - (q[0] as Vector3))
	var order := [0, 1, 2, 0, 2, 3] if nn.dot(n) < 0.0 else [0, 2, 1, 0, 3, 2]
	for i in order:
		st.add_vertex(q[i])


static func material() -> StandardMaterial3D:
	if _mat:
		return _mat
	_mat = StandardMaterial3D.new()
	_mat.vertex_color_use_as_albedo = true
	_mat.roughness = 0.45            # plastik
	_mat.metallic_specular = 0.5
	return _mat
