extends Node3D
class_name Vegetation
## Ağaçlar: 256 m hücreler. Yakın (LOD0 ≤240 m) ve orta (LOD1 ≤1000 m) gruplar kameraya göre kurulup bırakılır;
## bütün ada için uzak kartlar (her 512 m'de tek MultiMesh, 2 üçgen/ağaç) açılışta kurulur.
## Gövde çarpışması yalnız oyuncuya yakın hücrelerde (≤160 m) vardır.

const CELL := 256.0
const FAR_CELL := 512.0
const L0_END := 240.0
const L1_END := 1000.0
const CARD_END := 3200.0
const COL_R := 160.0

var w: World
var kinds: Array = []
var cells := {}          # Vector2i -> PackedFloat32Array (x, y, z, boy, tür) × n
var groups := {}         # "cx_cz_lod" -> Array[MultiMeshInstance3D]
var colliders := {}      # Vector2i -> StaticBody3D
var _queue: Array = []
var _card_mat: ShaderMaterial
var _card_mesh: QuadMesh


func _init(world: World) -> void:
	w = world
	name = "Bitkiler"
	kinds = w.data.get("tree_kinds", [])


func build() -> void:
	if not FileAccess.file_exists("res://data/trees.bin"):
		return
	var raw := FileAccess.get_file_as_bytes("res://data/trees.bin")
	var n := raw.size() / 17
	var far := {}
	for i in n:
		var o := i * 17
		var x := raw.decode_float(o)
		var y := raw.decode_float(o + 4)
		var z := raw.decode_float(o + 8)
		var s := raw.decode_float(o + 12)
		var k := float(raw[o + 16])
		var c := Vector2i(int(floor((x - w.x0) / CELL)), int(floor((z - w.z0) / CELL)))
		# not: Packed*Array sözlükten alınınca kopyalanır; önce düz dizide biriktirilir
		if not cells.has(c):
			cells[c] = []
		(cells[c] as Array).append_array([x, y, z, s, k])
		var fc := Vector2i(int(floor((x - w.x0) / FAR_CELL)), int(floor((z - w.z0) / FAR_CELL)))
		if not far.has(fc):
			far[fc] = []
		(far[fc] as Array).append_array([x, y, z, s, k])
	for c in cells.keys():
		cells[c] = PackedFloat32Array(cells[c])
	# modeller açılışta üretilir (oyun sırasında ilk kez gerektiğinde takılma olmasın)
	for kd in kinds.size():
		for v in 3:
			TreeKit.mesh(kinds[kd], v, 0)
		for v in 2:
			TreeKit.mesh(kinds[kd], v, 1)
	for fc in far.keys():
		far[fc] = PackedFloat32Array(far[fc])
	_cards(far)


## uzak kartlar: türün yordamsal silüeti (atlas), kameraya dönük; renk ve atlas sırası örnek verisinde
func _cards(far: Dictionary) -> void:
	_card_mat = ShaderMaterial.new()
	_card_mat.shader = load("res://shaders/tree_card.gdshader")
	_card_mat.set_shader_parameter("atlas", ImageTexture.create_from_image(_card_atlas()))
	_card_mat.set_shader_parameter("count", float(kinds.size()))
	_card_mesh = QuadMesh.new()
	_card_mesh.size = Vector2(1, 1)
	_card_mesh.center_offset = Vector3(0, 0.5, 0)
	for fc in far.keys():
		var arr: PackedFloat32Array = far[fc]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = _card_mesh
		mm.instance_count = arr.size() / 5
		for i in mm.instance_count:
			var b := i * 5
			var s: float = arr[b + 3]
			var kd := int(arr[b + 4])
			var wdt: float = s * (0.42 if kinds[kd] == "cam" else 0.75)
			mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(wdt, s, wdt)), Vector3(arr[b], arr[b + 1], arr[b + 2])))
			mm.set_instance_custom_data(i, Color(kd, fmod(arr[b] * 0.37 + arr[b + 2] * 0.11, 1.0), 0, 0))
		var mmi := MultiMeshInstance3D.new()
		mmi.layers = World.LAYER_WIDE
		mmi.multimesh = mm
		mmi.material_override = _card_mat
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mmi.visibility_range_begin = L1_END - 40.0
		mmi.visibility_range_end = CARD_END
		mmi.visibility_range_end_margin = 200.0
		add_child(mmi)


func _card_atlas() -> Image:
	var S := 64
	var im := Image.create(S * kinds.size(), S * 2, false, Image.FORMAT_RGBA8)
	im.fill(Color(0, 0, 0, 0))
	var r := RandomNumberGenerator.new()
	r.seed = 11
	for ki in kinds.size():
		var k: String = kinds[ki]
		var look: Array = TreeKit.LOOK.get(k, [null, Color.BROWN, Color.GREEN, 10.0])
		var leaf: Color = look[2]
		var bark: Color = look[1]
		var ox := ki * S
		for y in S * 2:
			var v := 1.0 - float(y) / (S * 2)       # 0 dip, 1 tepe
			for x in S:
				var u := (float(x) + 0.5) / S * 2.0 - 1.0
				var inside := false
				var trunk := absf(u) < 0.06 and v < 0.45
				match k:
					"cam":
						var wd := (1.0 - v) * 0.95 * (0.85 + 0.15 * sin(v * 40.0))
						inside = v > 0.12 and absf(u) < wd
					"palmiye":
						var dy := (v - 0.88) * 3.0
						inside = v > 0.75 and absf(u) < 1.0 - absf(dy) * 1.2 and absf(dy) < 0.7
						trunk = absf(u - (1.0 - v) * 0.1) < 0.06 and v < 0.85
					"kaktus", "olu":
						inside = false
						trunk = absf(u) < (0.18 if k == "kaktus" else 0.08) and v < 0.97
					_:
						var cy := 0.66
						var d := Vector2(u, (v - cy) * 2.6).length()
						inside = d < 0.95 + 0.05 * sin(atan2(v - cy, u) * 7.0)
				if inside:
					var sh := 0.65 + 0.5 * v + r.randf_range(-0.08, 0.08)
					im.set_pixel(ox + x, y, Color(leaf.r * sh, leaf.g * sh, leaf.b * sh, 1.0))
				elif trunk:
					im.set_pixel(ox + x, y, Color(bark.r * 0.7, bark.g * 0.7, bark.b * 0.7, 1.0))
	im.generate_mipmaps()
	return im


var _last_cell := Vector2i(-99999, -99999)
var _todo: Array = []
var _tick := 0


func update(cam: Vector3) -> void:
	var cc := Vector2i(int(floor((cam.x - w.x0) / CELL)), int(floor((cam.z - w.z0) / CELL)))
	_tick += 1
	# istenen gruplar yalnız hücre değişince (ya da yarım saniyede bir) yeniden hesaplanır; kuyruk her kare bir grup kurar
	if cc != _last_cell or _tick % 30 == 0:
		_last_cell = cc
		_plan(cam, cc)
	if not _todo.is_empty():
		var it: Array = _todo.pop_front()
		if not groups.has(it[1]):
			groups[it[1]] = _group(it[2], it[3])
	if _tick % 3 == 0:
		_colliders(cam)


func _plan(cam: Vector3, cc: Vector2i) -> void:
	var r := int(ceil(L1_END / CELL)) + 1
	var want := {}
	for dz in range(-r, r + 1):
		for dx in range(-r, r + 1):
			var c := cc + Vector2i(dx, dz)
			if not cells.has(c):
				continue
			var d := _dist(c, cam)
			if d < L1_END + 120.0:
				want["%d_%d_1" % [c.x, c.y]] = [c, 1, d]
			if d < L0_END + 120.0:
				want["%d_%d_0" % [c.x, c.y]] = [c, 0, d]
	for key in groups.keys():
		if not want.has(key):
			for mmi in groups[key]:
				(mmi as Node).queue_free()
			groups.erase(key)
	_todo.clear()
	for key in want.keys():
		if not groups.has(key):
			_todo.append([want[key][2], key, want[key][0], want[key][1]])
	_todo.sort_custom(func(a, b): return a[0] < b[0])


func _colliders(cam: Vector3) -> void:
	# çarpışma: yalnız oyuncuya yakın hücreler
	var pl := cam
	var tree := get_tree()
	if tree:
		var p = tree.get_first_node_in_group("player")
		if p:
			pl = (p as Node3D).global_position
	var pc := Vector2i(int(floor((pl.x - w.x0) / CELL)), int(floor((pl.z - w.z0) / CELL)))
	for c in colliders.keys():
		if _dist(c, pl) > COL_R + 90.0:
			(colliders[c] as Node).queue_free()
			colliders.erase(c)
	var best = null
	var bd := INF
	for dz in range(-2, 3):
		for dx in range(-2, 3):
			var c2 := pc + Vector2i(dx, dz)
			if cells.has(c2) and not colliders.has(c2):
				var d := _dist(c2, pl)
				if d < COL_R + 128.0 and d < bd:
					bd = d
					best = c2
	if best != null:
		colliders[best] = _collide(best)   # karede en çok bir hücre, en yakından başlayarak


func _dist(c: Vector2i, p: Vector3) -> float:
	var cx := w.x0 + (c.x + 0.5) * CELL
	var cz := w.z0 + (c.y + 0.5) * CELL
	return maxf(Vector2(cx - p.x, cz - p.z).length() - CELL * 0.7, 0.0)


func _group(c: Vector2i, lod: int) -> Array:
	var arr: PackedFloat32Array = cells[c]
	var buckets := {}
	for i in arr.size() / 5:
		var b := i * 5
		var kd := int(arr[b + 4])
		# orta mesafede 2 çeşit yeter (daha az çizim grubu); yakında 3 çeşit
		var var_ := int(absf(arr[b] * 7.31 + arr[b + 2] * 3.17)) % (3 if lod == 0 else 2)
		var key := kd * 3 + var_
		if not buckets.has(key):
			buckets[key] = []
		var s: float = arr[b + 3]
		var rot := fmod(arr[b] * 13.1 + arr[b + 2] * 7.7, TAU)
		var lean := Basis(Vector3(1, 0, 0), sin(arr[b] * 0.7) * 0.03)
		(buckets[key] as Array).append(Transform3D((Basis(Vector3.UP, rot) * lean).scaled(Vector3.ONE * s), Vector3(arr[b], arr[b + 1], arr[b + 2])))
	var out: Array = []
	for key in buckets.keys():
		var xfs: Array = buckets[key]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = TreeKit.mesh(kinds[key / 3], key % 3, lod)
		mm.instance_count = xfs.size()
		mm.buffer = _buffer(xfs)
		var mmi := MultiMeshInstance3D.new()
		mmi.layers = World.LAYER_WIDE
		mmi.multimesh = mm
		if lod == 0:
			mmi.visibility_range_end = L0_END
			mmi.visibility_range_end_margin = 20.0
		else:
			mmi.visibility_range_begin = L0_END
			mmi.visibility_range_begin_margin = 20.0
			mmi.visibility_range_end = L1_END
			mmi.visibility_range_end_margin = 40.0
		add_child(mmi)
		out.append(mmi)
	return out


## MultiMesh tamponu tek seferde (örnek başına 12 kayan sayı, satır düzeni): örnek örnek atamadan çok hızlı
static func _buffer(xfs: Array) -> PackedFloat32Array:
	var buf := PackedFloat32Array()
	buf.resize(xfs.size() * 12)
	var o := 0
	for t in xfs:
		var xf: Transform3D = t
		var bs := xf.basis
		buf[o] = bs.x.x; buf[o + 1] = bs.y.x; buf[o + 2] = bs.z.x; buf[o + 3] = xf.origin.x
		buf[o + 4] = bs.x.y; buf[o + 5] = bs.y.y; buf[o + 6] = bs.z.y; buf[o + 7] = xf.origin.y
		buf[o + 8] = bs.x.z; buf[o + 9] = bs.y.z; buf[o + 10] = bs.z.z; buf[o + 11] = xf.origin.z
		o += 12
	return buf


func _collide(c: Vector2i) -> StaticBody3D:
	var body := StaticBody3D.new()
	var arr: PackedFloat32Array = cells[c]
	for i in arr.size() / 5:
		var b := i * 5
		if kinds[int(arr[b + 4])] in ["kuru"]:
			continue
		var s: float = arr[b + 3]
		var cs := CollisionShape3D.new()
		var sh := CylinderShape3D.new()
		sh.radius = clampf(s * 0.028, 0.12, 0.7)
		sh.height = 4.0
		cs.shape = sh
		cs.position = Vector3(arr[b], arr[b + 1] + 2.0, arr[b + 2])
		cs.set_meta("tree", Vector2(arr[b], arr[b + 2]))
		body.add_child(cs)
	add_child(body)
	return body


# ---------------------------------------------------------------- sınama yardımcıları
func trees_near(p: Vector3, r: float) -> Array:
	var out: Array = []
	var c := Vector2i(int(floor((p.x - w.x0) / CELL)), int(floor((p.z - w.z0) / CELL)))
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			var arr = cells.get(c + Vector2i(dx, dz))
			if arr == null:
				continue
			for i in (arr as PackedFloat32Array).size() / 5:
				var b := i * 5
				if kinds[int(arr[b + 4])] == "kuru":
					continue
				if Vector2(arr[b] - p.x, arr[b + 2] - p.z).length() < r:
					out.append(Vector2(arr[b], arr[b + 2]))
	return out


func has_collider(t: Vector2) -> bool:
	var c := Vector2i(int(floor((t.x - w.x0) / CELL)), int(floor((t.y - w.z0) / CELL)))
	if not colliders.has(c):
		return false
	for cs in (colliders[c] as Node).get_children():
		if (cs.get_meta("tree", Vector2.INF) as Vector2).distance_to(t) < 0.01:
			return true
	return false


func densest_point() -> Vector3:
	var best := Vector2i.ZERO
	var bn := -1
	for c in cells.keys():
		var n := (cells[c] as PackedFloat32Array).size()
		if n > bn:
			bn = n
			best = c
	var arr: PackedFloat32Array = cells[best]
	return Vector3(arr[0], arr[1], arr[2])


func collider_cells() -> int:
	return colliders.size()


func live_groups() -> int:
	var n := 0
	for k in groups.keys():
		n += (groups[k] as Array).size()
	return n
