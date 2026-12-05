extends Node3D
class_name Terrain
## Parçalı arazi: 256 m hücreler, 4 ayrıntı katmanı (LOD).
## LOD1–3 açılışta kurulur. LOD0 (4 m, en ince) yalnız kameraya yakın hücrelerde, arka planda kurulur.
## Aynı hücrenin bütün katmanları aynı sınır kutusunu paylaşır; görünürlük aralıkları birbirine boşluksuz dayanır.

const CELL := 256.0
## [ızgara adımı (veri hücresi sayısı), görünür başlangıç, bitiş (0 = sonsuz)]
const LODS := [[1, 0.0, 450.0], [2, 450.0, 1400.0], [4, 1400.0, 3500.0], [8, 3500.0, 0.0]]
const MARGIN := 30.0
const LOAD_R := 700.0      # LOD0 istenen uzaklık (hücre merkezine)
const DROP_R := 1000.0     # LOD0 bırakılan uzaklık
const MAX_JOBS := 4
const SKIRT := 12.0

var w: World
var mat: Material
var nx := 0
var nz := 0
var per := 64              # bir hücredeki veri aralığı sayısı (CELL / step)
var cells := {}            # Vector2i -> {"lods": [MeshInstance3D|null ×4], "aabb": AABB}
var lod0 := {}             # Vector2i -> MeshInstance3D
var _jobs := {}            # Vector2i -> görev kimliği
var _done := {}            # Vector2i -> Array (hazır dizi)
var _mutex := Mutex.new()


## zemin türü başına doku döşeme boyu (metre)
const TILE := {"cimen": 3.0, "orman": 4.0, "toprak": 3.0, "col": 6.0, "kumsal": 4.0, "kar": 6.0, "kizil": 8.0,
	"catlak": 5.0, "cakil": 2.5, "volkan": 5.0, "altin": 8.0, "kaya": 10.0}


## Arazi malzemesi: zemin türü haritası (world_g.bin) + 12 gerçek doku dizisi. Doku yoksa sade görünüm.
static func make_material(w: World) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/terrain.gdshader")
	var types: Array = w.data.get("ground_types", [])
	var man: Dictionary = Game.manifest.get("terrain", {})
	if types.size() != 12 or not FileAccess.file_exists("res://data/world_g.bin"):
		return mat
	var gw := int(w.data.gw)
	var gh := int(w.data.gh)
	var raw := FileAccess.get_file_as_bytes("res://data/world_g.bin")
	var plane := gw * gh * 4
	for k in 3:
		var im := Image.create_from_data(gw, gh, false, Image.FORMAT_RGBA8, raw.slice(k * plane, (k + 1) * plane))
		mat.set_shader_parameter("w%d" % k, ImageTexture.create_from_image(im))
	mat.set_shader_parameter("origin", Vector2(w.x0 - w.step, w.z0 - w.step))
	mat.set_shader_parameter("gsize", Vector2(gw * w.step * 2.0, gh * w.step * 2.0))
	var albs: Array[Image] = []
	var nrms: Array[Image] = []
	var rghs: Array[Image] = []
	var means := PackedVector3Array()
	var tiles := PackedFloat32Array()
	for t in types:
		var e: Dictionary = man.get(t, {})
		if e.is_empty() or not ResourceLoader.exists(e.get("diff", "")):
			return mat
		var a: Image = (load(e.diff) as Texture2D).get_image()
		albs.append(a)
		nrms.append((load(e.nor) as Texture2D).get_image())
		rghs.append((load(e.rough) as Texture2D).get_image())
		var small := a.duplicate() as Image
		if small.is_compressed():
			small.decompress()
		small.resize(4, 4, Image.INTERPOLATE_BILINEAR)
		var acc := Color(0, 0, 0)
		for y in 4:
			for x in 4:
				acc += small.get_pixel(x, y).srgb_to_linear()
		acc /= 16.0
		means.append(Vector3(acc.r, acc.g, acc.b))
		tiles.append(TILE.get(t, 4.0))
	for pair in [["alb", albs], ["nrm", nrms], ["rgh", rghs]]:
		var ta := Texture2DArray.new()
		if ta.create_from_images(pair[1]) != OK:
			push_warning("Arazi doku dizisi kurulamadı: " + String(pair[0]))
			return mat
		mat.set_shader_parameter(pair[0], ta)
	mat.set_shader_parameter("mean_col", means)
	mat.set_shader_parameter("tile", tiles)
	mat.set_shader_parameter("has_tex", true)
	return mat


func _init(world: World, material: Material) -> void:
	w = world
	mat = material
	name = "Arazi"
	per = int(round(CELL / w.step))
	nx = int(ceil(float(w.hw - 1) / per))
	nz = int(ceil(float(w.hh - 1) / per))


const BAKE := "res://data/terrain_lods.res"


## Açılış: hazır pişirilmiş katmanlar (CI'da tools/bake_terrain.gd üretir) varsa onları yükler, yoksa hesaplar.
func build() -> void:
	var t0 := Time.get_ticks_msec()
	var src := FileAccess.get_md5("res://data/world_h.bin")
	if w.yeni_harita:
		_compute_all()
		print("ARAZİ (yeni harita) hesap %d ms" % (Time.get_ticks_msec() - t0))
		return
	if ResourceLoader.exists(BAKE):
		var r: Resource = load(BAKE)
		if r and r.get_meta("src", "") == src:
			_from_bake(r)
			print("ARAZİ pişmiş %d ms" % (Time.get_ticks_msec() - t0))
			return
	_compute_all()
	print("ARAZİ hesap %d ms" % (Time.get_ticks_msec() - t0))


## Bütün hücrelerin LOD1–3 dizilerini hesaplar ve tek kaynakta toplar (CI pişirme aracı çağırır).
func bake() -> Resource:
	_compute_all()
	var r := Resource.new()
	var keys := PackedInt32Array()
	var meshes: Array = []
	for c in cells.keys():
		keys.append_array([c.x, c.y])
		for k in range(1, 4):
			var m = cells[c].lods[k]
			meshes.append((m as MeshInstance3D).mesh if m else null)
	r.set_meta("keys", keys)
	r.set_meta("meshes", meshes)
	r.set_meta("src", FileAccess.get_md5("res://data/world_h.bin"))
	return r


func _from_bake(r: Resource) -> void:
	var keys: PackedInt32Array = r.get_meta("keys")
	var meshes: Array = r.get_meta("meshes")
	for n in keys.size() / 2:
		var c := Vector2i(keys[n * 2], keys[n * 2 + 1])
		var aabb := _cell_aabb(c)
		var lods: Array = [null, null, null, null]
		for k in range(1, 4):
			var m = meshes[n * 3 + k - 1]
			if m:
				lods[k] = _instance_mesh(m, aabb, k)
		cells[c] = {"lods": lods, "aabb": aabb}
		_set_lod1_begin(c, false)


func _compute_all() -> void:
	for cz in nz:
		for cx in nx:
			var c := Vector2i(cx, cz)
			var aabb := _cell_aabb(c)
			if aabb.size.y < 0.0:
				continue
			var lods: Array = [null, null, null, null]
			for k in range(1, 4):
				var arr := _arrays(c, LODS[k][0], true)
				if arr.is_empty():
					continue
				lods[k] = _instance(arr, aabb, k)
			cells[c] = {"lods": lods, "aabb": aabb}
			_set_lod1_begin(c, false)


func cell_of(p: Vector3) -> Vector2i:
	return Vector2i(clampi(int((p.x - w.x0) / CELL), 0, nx - 1), clampi(int((p.z - w.z0) / CELL), 0, nz - 1))


func lod0_loaded(c: Vector2i) -> bool:
	return lod0.has(c) or not cells.has(c)


func lod0_count() -> int:
	return lod0.size()


func pending() -> int:
	return _jobs.size()


## Görünürlük aralıklarının sınama yardımcısı: bu uzaklıkta hangi katman görünür (-1 = hiçbiri).
func visible_lod(d: float, lod0_present: bool) -> int:
	for k in 4:
		if k == 0 and not lod0_present:
			continue
		var b: float = LODS[k][1]
		if k == 1 and not lod0_present:
			b = 0.0
		var e: float = LODS[k][2]
		if d >= b and (e <= 0.0 or d < e):
			return k
	return -1


## LOD0 dizisinden bir tepe noktası (sınama için).
func lod0_vertex(c: Vector2i, i: int) -> Vector3:
	var arr := _arrays(c, 1, false)
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	return vs[i % vs.size()]


func update(cam: Vector3) -> void:
	# hazır olan en fazla bir hücreyi sahneye ekle (tek karede tek yükleme → takılma yok)
	var ready_c = null
	_mutex.lock()
	for c in _done.keys():
		ready_c = c
		break
	var arr: Array = []
	if ready_c != null:
		arr = _done[ready_c]
		_done.erase(ready_c)
	_mutex.unlock()
	var _t0 := Time.get_ticks_usec()
	if ready_c != null:
		WorkerThreadPool.wait_for_task_completion(_jobs[ready_c])
		_jobs.erase(ready_c)
		if cells.has(ready_c) and not lod0.has(ready_c) and _dist(ready_c, cam) < DROP_R and not arr.is_empty():
			lod0[ready_c] = _instance(arr, cells[ready_c].aabb, 0)
			_set_lod1_begin(ready_c, true)
		if OS.has_environment("NG_DBG") and Time.get_ticks_usec() - _t0 > 12000:
			print("ARAZI lod0 %d us" % (Time.get_ticks_usec() - _t0))
	# uzaklaşanları bırak
	for c in lod0.keys():
		if _dist(c, cam) > DROP_R:
			(lod0[c] as MeshInstance3D).queue_free()
			lod0.erase(c)
			_set_lod1_begin(c, false)
	# yakındakileri en yakından başlayarak iste
	if _jobs.size() >= MAX_JOBS:
		return
	var cc := cell_of(cam)
	var want: Array = []
	var r := int(ceil(LOAD_R / CELL)) + 1
	for dz in range(-r, r + 1):
		for dx in range(-r, r + 1):
			var c := cc + Vector2i(dx, dz)
			if not cells.has(c) or lod0.has(c) or _jobs.has(c):
				continue
			var d := _dist(c, cam)
			if d < LOAD_R:
				want.append([d, c])
	want.sort_custom(func(a, b): return a[0] < b[0])
	for it in want:
		if _jobs.size() >= MAX_JOBS:
			break
		var c2: Vector2i = it[1]
		_jobs[c2] = WorkerThreadPool.add_task(_job.bind(c2))


func _job(c: Vector2i) -> void:
	var arr := _arrays(c, 1, true)
	_mutex.lock()
	_done[c] = arr
	_mutex.unlock()


func _dist(c: Vector2i, cam: Vector3) -> float:
	var ctr: Vector3 = cells[c].aabb.get_center() if cells.has(c) else Vector3(w.x0 + (c.x + 0.5) * CELL, 0, w.z0 + (c.y + 0.5) * CELL)
	return Vector2(ctr.x - cam.x, ctr.z - cam.z).length()


## LOD0 yokken LOD1 en yakından itibaren görünür; LOD0 gelince LOD1 450 m'den başlar.
func _set_lod1_begin(c: Vector2i, has0: bool) -> void:
	var m = cells[c].lods[1]
	if m:
		(m as MeshInstance3D).visibility_range_begin = LODS[1][1] if has0 else 0.0
		(m as MeshInstance3D).visibility_range_begin_margin = MARGIN if has0 else 0.0


func _instance(arr: Array, aabb: AABB, k: int) -> MeshInstance3D:
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return _instance_mesh(am, aabb, k)


func _instance_mesh(am: Mesh, aabb: AABB, k: int) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.layers = World.LAYER_WIDE
	mi.mesh = am
	mi.material_override = mat
	mi.custom_aabb = aabb
	mi.visibility_range_begin = LODS[k][1]
	mi.visibility_range_end = LODS[k][2]
	mi.visibility_range_begin_margin = MARGIN if LODS[k][1] > 0.0 else 0.0
	mi.visibility_range_end_margin = MARGIN if LODS[k][2] > 0.0 else 0.0
	mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	if k >= 2:
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	return mi


func _cell_aabb(c: Vector2i) -> AABB:
	var i0 := c.x * per
	var j0 := c.y * per
	var lo := INF
	var hi := -INF
	for j in range(j0, mini(j0 + per, w.hh - 1) + 1):
		for i in range(i0, mini(i0 + per, w.hw - 1) + 1):
			var hv := w.heights[j * w.hw + i]
			lo = minf(lo, hv)
			hi = maxf(hi, hv)
	if hi < World.SEA - 7.0:
		return AABB(Vector3.ZERO, Vector3(0, -1, 0))
	return AABB(Vector3(w.x0 + i0 * w.step, lo - SKIRT, w.z0 + j0 * w.step), Vector3(per * w.step, hi - lo + SKIRT, per * w.step))


## Bir hücrenin s adımlı ızgara dizisi (+ kenarda aşağı sarkan etek). İş parçacığında da çağrılır: yalnız okur.
func _arrays(c: Vector2i, s: int, skirt: bool) -> Array:
	var i0 := c.x * per
	var j0 := c.y * per
	var i1 := mini(i0 + per, w.hw - 1)
	var j1 := mini(j0 + per, w.hh - 1)
	var ii := PackedInt32Array()
	var i := i0
	while i < i1:
		ii.append(i)
		i += s
	ii.append(i1)
	var jj := PackedInt32Array()
	var j := j0
	while j < j1:
		jj.append(j)
		j += s
	jj.append(j1)
	var cw := ii.size()
	var ch := jj.size()
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var cols := PackedColorArray()
	verts.resize(cw * ch)
	norms.resize(cw * ch)
	cols.resize(cw * ch)
	var k := 0
	var st := w.step
	for jv in jj:
		for iv in ii:
			var hv := w.heights[jv * w.hw + iv]
			verts[k] = Vector3(w.x0 + iv * st, hv, w.z0 + jv * st)
			var dx := w.h_at(iv + s, jv) - w.h_at(iv - s, jv)
			var dz := w.h_at(iv, jv + s) - w.h_at(iv, jv - s)
			norms[k] = Vector3(-dx, 2.0 * st * s, -dz).normalized()
			var ci := (jv * w.hw + iv) * 4
			cols[k] = Color8(w.colors[ci], w.colors[ci + 1], w.colors[ci + 2], w.colors[ci + 3])
			k += 1
	var idx := PackedInt32Array()
	var any := false
	for b in ch - 1:
		for a in cw - 1:
			var v0 := b * cw + a
			var v1 := v0 + 1
			var v2 := v0 + cw
			var v3 := v2 + 1
			if maxf(maxf(verts[v0].y, verts[v3].y), maxf(verts[v1].y, verts[v2].y)) < World.SEA - 7.0:
				continue
			var mx := (verts[v0].x + verts[v3].x) * 0.5
			var mz := (verts[v0].z + verts[v3].z) * 0.5
			if not w.yeni_harita and absf(mx) < World.EDGE_X - 10.0 and absf(mz) < World.EDGE_Z - 10.0:
				continue
			idx.append_array([v0, v1, v2, v1, v3, v2])
			any = true
	if not any:
		return []
	if skirt:
		# hücre kenarı boyunca aşağı sarkan şerit: komşu hücre farklı katmandaysa aradaki çatlağı örter
		var ring := PackedInt32Array()
		for a in cw:
			ring.append(a)
		for b in range(1, ch):
			ring.append(b * cw + cw - 1)
		for a in range(cw - 2, -1, -1):
			ring.append((ch - 1) * cw + a)
		for b in range(ch - 2, 0, -1):
			ring.append(b * cw)
		ring.append(0)
		var base := verts.size()
		for r in ring:
			verts.append(verts[r] - Vector3(0, SKIRT, 0))
			norms.append(norms[r])
			cols.append(cols[r])
		for q in ring.size() - 1:
			var t0 := ring[q]
			var t1 := ring[q + 1]
			idx.append_array([t0, base + q, t1, t1, base + q, base + q + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_INDEX] = idx
	return arr
