extends RefCounted
class_name RockKit
## Doğal kaya biçimleri: gürültüyle ezilmiş, kesik yüzeyli, tabanı düz küreler (6 çeşit, 1 m çaplı).
## Malzeme: dünya koordinatında üç yönlü gerçek kaya dokusu (arazinin kaya dokusu), örnek rengiyle boyanır.

static var _cache := {}
static var _mat: StandardMaterial3D


static func mesh(variant: int) -> ArrayMesh:
	if _cache.has(variant):
		return _cache[variant]
	var sm := SphereMesh.new()
	sm.radius = 0.5
	sm.height = 1.0
	sm.radial_segments = 20
	sm.rings = 12
	var arr := sm.get_mesh_arrays()
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var n := FastNoiseLite.new()
	n.seed = 31 + variant * 17
	n.frequency = 1.6
	n.fractal_octaves = 4
	var rng := RandomNumberGenerator.new()
	rng.seed = variant * 101 + 5
	# rastgele kesme düzlemleri: kayaya köşeli, kırık yüzler verir
	var cuts: Array = []
	for i in 5:
		var d := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.2, 1), rng.randf_range(-1, 1)).normalized()
		cuts.append([d, rng.randf_range(0.3, 0.42)])
	var sq := Vector3(rng.randf_range(0.9, 1.3), rng.randf_range(0.55, 0.85), rng.randf_range(0.8, 1.1))
	for i in vs.size():
		var p := vs[i]
		p *= 1.0 + 0.28 * n.get_noise_3dv(p * 2.0)
		for c in cuts:
			var dd: float = p.dot(c[0])
			if dd > c[1]:
				p -= (c[0] as Vector3) * (dd - c[1])
		p *= sq
		p.y = maxf(p.y, -0.12)
		vs[i] = p
	arr[Mesh.ARRAY_VERTEX] = vs
	var st := SurfaceTool.new()
	st.create_from_arrays(arr)
	st.generate_normals()
	var am := ArrayMesh.new()
	st.commit(am)
	am.surface_set_material(0, material())
	_cache[variant] = am
	return am


static func material() -> StandardMaterial3D:
	if _mat:
		return _mat
	_mat = StandardMaterial3D.new()
	_mat.vertex_color_use_as_albedo = true
	_mat.roughness = 0.95
	_mat.uv1_triplanar = true
	_mat.uv1_world_triplanar = true
	_mat.uv1_scale = Vector3.ONE * 0.18
	var man := {}
	if FileAccess.file_exists("res://assets/manifest.json"):
		man = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manifest.json"))
	var e: Dictionary = man.get("terrain", {}).get("kaya", {})
	if e.has("diff") and ResourceLoader.exists(e.diff):
		_mat.albedo_texture = load(e.diff)
		if e.has("nor") and ResourceLoader.exists(e.nor):
			_mat.normal_enabled = true
			_mat.normal_texture = load(e.nor)
	return _mat
