extends RefCounted
class_name Lego
## LEGO parçalarından kurulmuş yapılar (Blender'da tools/lego/*.py ile üretilir):
##   assets/lego/<ad>.glb       yakın model (studlu) + "-colonly" çarpışma kutuları + "<ad>_isikN" ışık işaretleri
##   assets/lego/<ad>_uzak.glb  uzak sade vekil (studsuz, azaltılmış)
## Blender ölçeği karakterlerle aynı (1 LDU = 0,016); oyunda SCALE ile minifig boyuna (~1,85 m) çevrilir.

const SCALE := 1.1
const DIR := "res://assets/lego/"
const FADE := 12.0


static func place(parent: Node3D, name: String, xform: Transform3D, far_m := 220.0, world: Node = null) -> Node3D:
	var root := Node3D.new()
	root.name = name
	root.transform = xform
	parent.add_child(root)
	var near_ps := load(DIR + name + ".glb") as PackedScene
	if near_ps == null:
		push_error("Lego: model yok " + name)
		return root
	var near := near_ps.instantiate() as Node3D
	near.name = "yakin"
	near.scale = Vector3.ONE * SCALE
	root.add_child(near)
	_set_range(near, 0.0, far_m)
	var fp := DIR + name + "_uzak.glb"
	if ResourceLoader.exists(fp):
		var far := (load(fp) as PackedScene).instantiate() as Node3D
		far.name = "uzak"
		far.scale = Vector3.ONE * SCALE
		root.add_child(far)
		_set_range(far, far_m, 0.0)
	_lights(near, world)
	return root


static func _set_range(n: Node, begin: float, end: float) -> void:
	if n is GeometryInstance3D:
		var g := n as GeometryInstance3D
		g.visibility_range_begin = begin
		g.visibility_range_end = end
		g.visibility_range_begin_margin = FADE if begin > 0.0 else 0.0
		g.visibility_range_end_margin = FADE if end > 0.0 else 0.0
		g.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	for c in n.get_children():
		_set_range(c, begin, end)


static func _lights(n: Node, world: Node) -> void:
	## "<ad>_isikN" düğümleri (Blender extras: isik = [r, g, b, enerji]) -> gece yanan küçük ışık
	for c in n.get_children():
		_lights(c, world)
	if n is Node3D and String(n.name).contains("_isik"):
		var ex: Variant = n.get_meta("extras", {})
		var v: Array = (ex as Dictionary).get("isik", [1.0, 0.75, 0.4, 1.0]) if ex is Dictionary else [1.0, 0.75, 0.4, 1.0]
		var l := OmniLight3D.new()
		l.light_color = Color(float(v[0]), float(v[1]), float(v[2]))
		l.light_energy = 1.6 * float(v[3])
		l.omni_range = 7.0
		l.shadow_enabled = false
		l.distance_fade_enabled = true
		l.distance_fade_begin = 120.0
		l.distance_fade_length = 40.0
		(n as Node3D).add_child(l)
		if world:
			(world.get("street_lights") as Array).append(l)


static func triangles(n: Node) -> int:
	var t := 0
	if n is MeshInstance3D and (n as MeshInstance3D).mesh:
		var m := (n as MeshInstance3D).mesh
		for s in m.get_surface_count():
			var a := m.surface_get_arrays(s)
			var idx: PackedInt32Array = a[Mesh.ARRAY_INDEX] if a[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
			t += idx.size() / 3 if idx.size() > 0 else (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() / 3
	for c in n.get_children():
		t += triangles(c)
	return t


static func aabb(n: Node, xf := Transform3D()) -> AABB:
	var box := AABB()
	var first := true
	var stack := [[n, xf]]
	while not stack.is_empty():
		var it: Array = stack.pop_back()
		var node: Node = it[0]
		var t: Transform3D = it[1]
		if node is Node3D:
			t = t * (node as Node3D).transform
		if node is MeshInstance3D and (node as MeshInstance3D).mesh:
			var b := t * (node as MeshInstance3D).mesh.get_aabb()
			box = b if first else box.merge(b)
			first = false
		for c in node.get_children():
			stack.append([c, t])
	return box
