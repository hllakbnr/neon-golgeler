extends RefCounted
class_name TreeKit
## Ağaç türleri: gerçek kabuk dokulu gövde + dizinin kabarık taç tarzı (öbekler) + rüzgâr.
## Her mesh 1 m boyundadır (tabanı y=0); örnek dönüşümü gerçek boya ölçekler.
## lod 0: yakın (1.5k–12k üçgen), lod 1: orta mesafe (≤400 üçgen). Sonuçlar önbellekte tutulur.

const KINDS := ["cam", "yuvarlak", "hus", "palmiye", "kaktus", "kuru", "sakura", "akcaagac", "kizil", "olu"]
## tür → [kabuk anahtarı, kabuk rengi, taç rengi, tipik boy m (doku yoğunluğu için)]
const LOOK := {
	"cam": ["kabuk_cam", Color(0.55, 0.42, 0.34), Color(0.16, 0.36, 0.2), 22.0],
	"yuvarlak": ["kabuk", Color(0.5, 0.42, 0.36), Color(0.3, 0.55, 0.2), 14.0],
	"hus": ["kabuk_hus", Color(0.92, 0.9, 0.86), Color(0.45, 0.66, 0.26), 17.0],
	"palmiye": ["kabuk_palmiye", Color(0.62, 0.5, 0.38), Color(0.32, 0.58, 0.2), 12.0],
	"kaktus": ["", Color(0.32, 0.52, 0.28), Color(0.32, 0.52, 0.28), 4.5],
	"kuru": ["kabuk", Color(0.5, 0.42, 0.34), Color(0.52, 0.5, 0.26), 3.0],
	"sakura": ["kabuk_sakura", Color(0.45, 0.34, 0.32), Color(0.98, 0.62, 0.78), 8.0],
	"akcaagac": ["kabuk", Color(0.5, 0.4, 0.34), Color(0.92, 0.46, 0.14), 13.0],
	"kizil": ["kabuk", Color(0.46, 0.36, 0.32), Color(0.78, 0.16, 0.12), 11.0],
	"olu": ["kabuk", Color(0.42, 0.38, 0.34), Color(0, 0, 0), 9.0],
}

static var _cache := {}
static var _bark_mats := {}
static var _leaf_mat: ShaderMaterial


static func mesh(kind: String, variant: int, lod: int) -> ArrayMesh:
	var key := "%s_%d_%d" % [kind, variant, lod]
	if _cache.has(key):
		return _cache[key]
	var b := _Builder.new(kind, variant, lod)
	var m := b.build()
	_cache[key] = m
	return m


## taç malzemesi (tek gölgelendirici; tür rengi köşe renginden gelir)
static var _man = null


static func _flora(key: String) -> Dictionary:
	# varlık manifestini doğrudan okur: oyun dışı araçlarda (atölye) da çalışır
	if _man == null:
		_man = {}
		if FileAccess.file_exists("res://assets/manifest.json"):
			_man = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manifest.json"))
	return (_man as Dictionary).get("flora", {}).get(key, {})


static func leaf_material() -> ShaderMaterial:
	if _leaf_mat:
		return _leaf_mat
	_leaf_mat = ShaderMaterial.new()
	_leaf_mat.shader = load("res://shaders/foliage.gdshader")
	var e: Dictionary = _flora("yaprak")
	if e.has("diff") and ResourceLoader.exists(e.diff):
		_leaf_mat.set_shader_parameter("leaf_tex", load(e.diff))
		_leaf_mat.set_shader_parameter("has_tex", true)
	return _leaf_mat


static var _card_mats := {}


## yaprak kartı malzemesi: yordamsal yaprak öbeği dokusu (alfa kesme), iki yüzlü
static func card_material(needles: bool) -> ShaderMaterial:
	if _card_mats.has(needles):
		return _card_mats[needles]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/foliage_card.gdshader")
	m.set_shader_parameter("card_tex", ImageTexture.create_from_image(_card_image(needles)))
	_card_mats[needles] = m
	return m


static func _card_image(needles: bool) -> Image:
	var S := 256
	var im := Image.create(S, S, false, Image.FORMAT_RGBA8)
	im.fill(Color(0, 0, 0, 0))
	var r := RandomNumberGenerator.new()
	r.seed = 4242 + int(needles)
	var n := 70 if needles else 34
	for k in n:
		var cx := r.randf_range(0.15, 0.85) * S
		var cy := r.randf_range(0.12, 0.9) * S
		var ang := r.randf_range(0, TAU) if not needles else r.randf_range(-0.5, 0.5) + PI * 0.5
		var L := (r.randf_range(26, 44) if not needles else r.randf_range(40, 70))
		var Wd := (r.randf_range(9, 15) if not needles else 3.6)
		var shade := r.randf_range(0.72, 1.0)
		var ca := cos(ang)
		var sa := sin(ang)
		for y in range(int(cy - L), int(cy + L)):
			for x in range(int(cx - L), int(cx + L)):
				if x < 0 or y < 0 or x >= S or y >= S:
					continue
				var dx := x - cx
				var dy := y - cy
				var u := (dx * ca + dy * sa) / L
				var v := (-dx * sa + dy * ca) / Wd
				var e := u * u + v * v * (1.0 + u * 0.6)
				if e < 1.0:
					var vein := 1.0 - 0.18 * exp(-v * v * 30.0)
					var c := Color(shade * vein, shade * vein, shade * vein, 1.0)
					im.set_pixel(x, y, c)
	im.generate_mipmaps()
	return im


static func _birch_image() -> Image:
	var im := Image.create(128, 256, false, Image.FORMAT_RGBA8)
	var r := RandomNumberGenerator.new()
	r.seed = 77
	for y in 256:
		for x in 128:
			var v := 0.9 + 0.06 * sin(x * 0.4 + y * 0.05)
			im.set_pixel(x, y, Color(v, v * 0.98, v * 0.95))
	for k in 46:
		var cy := r.randi_range(0, 255)
		var cx := r.randi_range(0, 127)
		var L := r.randi_range(6, 30)
		var th := r.randi_range(1, 3)
		for y in range(cy, mini(cy + th, 256)):
			for x in range(cx, mini(cx + L, 128)):
				im.set_pixel(x, y, Color(0.12, 0.11, 0.1))
	im.generate_mipmaps()
	return im


static func bark_material(kind: String) -> Material:
	var look: Array = LOOK[kind]
	var bk: String = look[0]
	if _bark_mats.has(kind):
		return _bark_mats[kind]
	var m := StandardMaterial3D.new()
	m.albedo_color = look[1]
	m.roughness = 0.92
	m.vertex_color_use_as_albedo = false
	var e: Dictionary = _flora(bk)
	if e.has("diff") and ResourceLoader.exists(e.diff):
		m.albedo_texture = load(e.diff)
		m.albedo_color = Color(1, 1, 1).lerp(look[1], 0.35)
		if e.has("nor") and ResourceLoader.exists(e.nor):
			m.normal_enabled = true
			m.normal_texture = load(e.nor)
	if kind == "hus":
		# huş: beyaz kabuk, yatay kara çizgiler (yordamsal doku)
		m.albedo_texture = ImageTexture.create_from_image(_birch_image())
		m.albedo_color = Color.WHITE
	if kind == "kaktus":
		m.albedo_texture = null
		m.albedo_color = look[1]
		m.roughness = 0.7
	_bark_mats[kind] = m
	return m


class _Builder:
	var kind: String
	var variant: int
	var lod: int
	var rng := RandomNumberGenerator.new()
	var noise := FastNoiseLite.new()
	var bark := SurfaceTool.new()
	var leaf := SurfaceTool.new()
	var card := SurfaceTool.new()
	var has_leaf := false
	var has_card := false
	var crown := Vector3(0, 0.7, 0)
	var tex_h := 14.0
	var leaf_col := Color.WHITE

	func _init(k: String, v: int, l: int) -> void:
		kind = k
		variant = v
		lod = l
		rng.seed = hash(k) + v * 7919
		noise.seed = rng.randi()
		noise.frequency = 3.0
		var look: Array = TreeKit.LOOK[k]
		tex_h = look[3]
		leaf_col = look[2]
		bark.begin(Mesh.PRIMITIVE_TRIANGLES)
		leaf.begin(Mesh.PRIMITIVE_TRIANGLES)
		card.begin(Mesh.PRIMITIVE_TRIANGLES)

	func build() -> ArrayMesh:
		match kind:
			"cam": _pine()
			"yuvarlak": _broadleaf(0.42, 0.22, 7, 0.0)
			"akcaagac": _broadleaf(0.4, 0.21, 7, 0.0)
			"kizil": _broadleaf(0.36, 0.17, 8, 0.25)
			"sakura": _broadleaf(0.32, 0.25, 8, -0.15)
			"hus": _birch()
			"palmiye": _palm()
			"kaktus": _cactus()
			"kuru": _shrub()
			"olu": _dead()
		bark.generate_tangents()
		var surfs: Array = [[bark.commit_to_arrays(), TreeKit.bark_material(kind)]]
		if has_leaf:
			surfs.append([leaf.commit_to_arrays(), TreeKit.leaf_material()])
		if has_card:
			surfs.append([card.commit_to_arrays(), TreeKit.card_material(kind == "cam")])
		# tam 1 m boy, taban y=0: örnek ölçeği gerçek boyu verir
		var lo := INF
		var hi := -INF
		for sf in surfs:
			for v in (sf[0][Mesh.ARRAY_VERTEX] as PackedVector3Array):
				lo = minf(lo, v.y)
				hi = maxf(hi, v.y)
		var k := 1.0 / maxf(hi - maxf(lo, 0.0), 0.01)
		var am := ArrayMesh.new()
		for sf in surfs:
			var arr: Array = sf[0]
			var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			for i in vs.size():
				vs[i] = Vector3(vs[i].x * k, (vs[i].y - maxf(lo, 0.0)) * k, vs[i].z * k)
			arr[Mesh.ARRAY_VERTEX] = vs
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			am.surface_set_material(am.get_surface_count() - 1, sf[1])
		return am

	# ---------------------------------------------------------- yapı taşları
	## eğri gövde/dal: noktalar boyunca daralan halka dizisi (kabuk UV: çevre × gerçek metre)
	func _tube(pts: Array, r0: float, r1: float, sides: int) -> void:
		var n := pts.size()
		var rings: Array = []
		for i in n:
			var p: Vector3 = pts[i]
			var dir: Vector3 = ((pts[mini(i + 1, n - 1)] as Vector3) - (pts[maxi(i - 1, 0)] as Vector3)).normalized()
			var side := dir.cross(Vector3.FORWARD if absf(dir.z) < 0.9 else Vector3.RIGHT).normalized()
			var up := side.cross(dir).normalized()
			var r := lerpf(r0, r1, float(i) / float(n - 1))
			var ring: Array = []
			for s in sides + 1:
				var a := TAU * s / sides
				var nrm := side * cos(a) + up * sin(a)
				ring.append([p + nrm * r * (1.0 + 0.08 * noise.get_noise_3dv(p * 4.0 + nrm)), nrm, Vector2(float(s) / sides * 2.0, p.y * tex_h / 3.0)])
			rings.append(ring)
		for i in n - 1:
			for s in sides:
				var a0: Array = rings[i][s]
				var a1: Array = rings[i][s + 1]
				var b0: Array = rings[i + 1][s]
				var b1: Array = rings[i + 1][s + 1]
				for v in [a0, b0, a1, a1, b0, b1]:
					bark.set_normal(v[1])
					bark.set_uv(v[2])
					bark.add_vertex(v[0])

	## kabarık taç öbeği: gürültüyle şişirilmiş küre; normaller taç merkezinden dışa doğru yumuşatılır
	func _blob(c: Vector3, r: Vector3, col: Color, detail: int) -> void:
		has_leaf = true
		var rings := detail * 2 + 2
		var segs := detail * 3 + 4
		var verts: Array = []
		for j in rings + 1:
			var v := float(j) / rings
			var th := v * PI
			var row: Array = []
			for i in segs + 1:
				var ph := float(i) / segs * TAU
				var d := Vector3(sin(th) * cos(ph), cos(th), sin(th) * sin(ph))
				var bump := 1.0 + 0.22 * noise.get_noise_3dv(d * 1.7 + c * 3.0) + 0.1 * noise.get_noise_3dv(d * 4.5 - c)
				var p := c + d * r * bump
				var soft := (p - crown).normalized()
				row.append([p, (d * 0.45 + soft * 0.55).normalized()])
			verts.append(row)
		for j in rings:
			for i in segs:
				var a0: Array = verts[j][i]
				var a1: Array = verts[j][i + 1]
				var b0: Array = verts[j + 1][i]
				var b1: Array = verts[j + 1][i + 1]
				for vv in [a0, a1, b0, a1, b1, b0]:
					leaf.set_color(col)
					leaf.set_normal(vv[1])
					leaf.add_vertex(vv[0])
		if lod == 0:
			_cards(c, r, col, int(clampf(r.x * r.y * 900.0, 6.0, 26.0)))

	## yaprak kartları: öbek yüzeyine dışa bakan alfa kesmeli küçük kartlar → taç kenarı tırtıklı, yapraklı görünür
	func _cards(c: Vector3, r: Vector3, col: Color, n: int) -> void:
		has_card = true
		for k in n:
			var d := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.6, 1), rng.randf_range(-1, 1)).normalized()
			var p := c + d * r * rng.randf_range(0.85, 1.05)
			var sz := (r.x + r.y) * rng.randf_range(0.32, 0.5)
			var t1 := d.cross(Vector3.UP if absf(d.y) < 0.95 else Vector3.RIGHT).normalized()
			var t2 := d.cross(t1).normalized()
			var roll := rng.randf() * TAU
			var ax := (t1 * cos(roll) + t2 * sin(roll)) * sz * 0.5
			var ay := (t2 * cos(roll) - t1 * sin(roll)) * sz * 0.5 + d * sz * 0.15
			var q := [p - ax - ay, p + ax - ay, p + ax + ay, p - ax + ay]
			var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
			var cc := Color(col.r * rng.randf_range(0.85, 1.15), col.g * rng.randf_range(0.85, 1.15), col.b * rng.randf_range(0.85, 1.15))
			var nn := ((p - crown).normalized() * 0.6 + d * 0.4).normalized()
			for idx in [0, 1, 2, 0, 2, 3]:
				card.set_color(cc)
				card.set_normal(nn)
				card.set_uv(uv[idx])
				card.add_vertex(q[idx])

	func _leafcol() -> Color:
		var c := leaf_col
		return Color(c.r * rng.randf_range(0.85, 1.12), c.g * rng.randf_range(0.88, 1.1), c.b * rng.randf_range(0.85, 1.1))

	func _sides() -> int:
		return 8 if lod == 0 else 4

	func _det() -> int:
		return 3 if lod == 0 else 1

	# ---------------------------------------------------------- türler
	func _trunk(top: float, r0: float, lean: float) -> Array:
		var pts: Array = []
		var n := (14 if kind == "olu" else 8) if lod == 0 else 3
		var ax := rng.randf_range(-1, 1) * lean
		var az := rng.randf_range(-1, 1) * lean
		for i in n + 1:
			var t := float(i) / n
			pts.append(Vector3(ax * t * t + 0.004 * noise.get_noise_1d(t * 9.0), t * top, az * t * t))
		_tube(pts, r0, r0 * 0.45, (14 if kind == "olu" else 8) if lod == 0 else 4)
		return pts

	func _pine() -> void:
		_trunk(0.97, 0.026, 0.01)
		crown = Vector3(0, 0.6, 0)
		var tiers := 8 if lod == 0 else 4
		var col := _leafcol()
		for i in tiers:
			var t := float(i) / (tiers - 1)
			var top := lerpf(0.42, 1.0, t)
			var bot := top - lerpf(0.3, 0.16, t)
			var rad := lerpf(0.23, 0.06, t) * rng.randf_range(0.92, 1.08)
			_cone(top, bot, rad, col.lerp(Color(col.r * 1.1, col.g * 1.12, col.b), t))

	## çam katı: sarkık, kenarı dişli koni (iğne öbekleri); altında koyu iç yüzey
	func _cone(top: float, bot: float, rad: float, col: Color) -> void:
		has_leaf = true
		var segs := 28 if lod == 0 else 8
		var rows := 4 if lod == 0 else 1
		var apex := Vector3(0, top, 0)
		var prev: Array = []
		for rr in rows + 1:
			var f := float(rr + 1) / (rows + 1)
			var row: Array = []
			for s2 in segs + 1:
				var a := TAU * s2 / segs
				var tooth := 1.0 + (0.22 * (1.0 if s2 % 2 == 0 else -0.3) + 0.1 * noise.get_noise_2d(a * 3.0, top * 20.0)) * f * f
				var rad2 := rad * f * tooth
				var y := lerpf(top, bot, pow(f, 0.8)) - (0.04 * f * f if s2 % 2 == 0 else 0.0)
				row.append(Vector3(cos(a) * rad2, y, sin(a) * rad2))
			if rr == 0:
				for s3 in segs:
					_tri(apex, row[s3 + 1], row[s3], col)
			else:
				for s3 in segs:
					_tri(prev[s3], prev[s3 + 1], row[s3], col)
					_tri(prev[s3 + 1], row[s3 + 1], row[s3], col)
			prev = row
		var dark := Color(col.r * 0.45, col.g * 0.5, col.b * 0.45)
		var inner := Vector3(0, bot + (top - bot) * 0.35, 0)
		for s3 in segs:
			_tri(inner, prev[s3], prev[s3 + 1], dark)
		if lod == 0:
			# iğne kartları: kat kenarı boyunca
			for k in segs / 2:
				var a2 := TAU * k / (segs / 2) + rng.randf_range(-0.1, 0.1)
				var p := Vector3(cos(a2) * rad * 0.92, bot + 0.02, sin(a2) * rad * 0.92)
				_cards_at(p, Vector3(cos(a2), -0.4, sin(a2)).normalized(), rad * 0.55, col)

	func _tri(a: Vector3, b: Vector3, c: Vector3, col: Color) -> void:
		for v in [a, b, c]:
			leaf.set_color(col)
			var radial := Vector3(v.x, 0.0, v.z)
			var nn := (radial.normalized() * 0.55 + Vector3.UP * 0.75).normalized() if radial.length() > 0.001 else Vector3.UP
			leaf.set_normal(nn)
			leaf.add_vertex(v)

	func _cards_at(p: Vector3, d: Vector3, sz: float, col: Color) -> void:
		has_card = true
		var t1 := d.cross(Vector3.UP).normalized()
		var ax := t1 * sz * 0.5
		var ay := d * sz * 0.5 + Vector3(0, -sz * 0.1, 0)
		var q := [p - ax, p + ax, p + ax + ay * 2.0, p - ax + ay * 2.0]
		var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		for idx in [0, 1, 2, 0, 2, 3]:
			card.set_color(col)
			card.set_normal((d * 0.5 + Vector3.UP * 0.5).normalized())
			card.set_uv(uv[idx])
			card.add_vertex(q[idx])

	func _broadleaf(cr: float, ch: float, clumps: int, flat: float) -> void:
		var pts := _trunk(0.62, 0.035, 0.05)
		var top: Vector3 = pts[pts.size() - 1]
		crown = top + Vector3(0, ch * 0.6, 0)
		var nb := 4 if lod == 0 else 0
		for b in nb:
			var a := TAU * b / nb + rng.randf_range(-0.4, 0.4)
			var start := top.lerp(pts[0], 0.25)
			var end := crown + Vector3(cos(a), 0.2, sin(a)) * cr * 0.6
			_tube([start, start.lerp(end, 0.5) + Vector3(0, 0.03, 0), end], 0.015, 0.006, 5)
		var n := clumps + 4 if lod == 0 else 3
		for i in n:
			var a2 := TAU * i / n + rng.randf_range(-0.3, 0.3)
			var d := rng.randf_range(0.3, 0.6) * cr if i > 0 else 0.0
			var c := crown + Vector3(cos(a2) * d, rng.randf_range(-0.6, 0.5) * ch * (1.0 - flat), sin(a2) * d)
			var s := rng.randf_range(0.42, 0.62) * cr
			_blob(c, Vector3(s, s * (0.78 - flat * 0.6), s), _leafcol(), _det())
		_normalize_height()

	func _birch() -> void:
		var pts := _trunk(0.95, 0.02, 0.03)
		crown = Vector3(pts[5].x if pts.size() > 5 else 0.0, 0.7, 0)
		var n := 9 if lod == 0 else 3
		for i in n:
			var t: float = float(i) / maxf(n - 1, 1)
			var a := TAU * i / n
			var c := Vector3(cos(a) * 0.06, lerpf(0.5, 0.88, t), sin(a) * 0.06)
			_blob(c, Vector3(0.11, 0.16, 0.11) * lerpf(1.0, 0.6, t), _leafcol(), _det())
		_normalize_height()

	func _palm() -> void:
		var pts: Array = []
		var n := 10 if lod == 0 else 4
		var bend := rng.randf_range(0.08, 0.16)
		for i in n + 1:
			var t := float(i) / n
			pts.append(Vector3(bend * t * t, t * 0.86, 0))
		_tube(pts, 0.03, 0.022, _sides())
		var top: Vector3 = pts[n]
		crown = top
		has_leaf = true
		var fronds := 10 if lod == 0 else 5
		var segs := 12 if lod == 0 else 2
		for f in fronds:
			var a := TAU * f / fronds + rng.randf_range(-0.2, 0.2)
			var dir := Vector3(cos(a), 0, sin(a))
			var side := Vector3(-dir.z, 0, dir.x)
			var col := _leafcol()
			var prev: Array = []
			for s in segs + 1:
				var t := float(s) / segs
				var p := top + dir * t * 0.36 + Vector3(0, 0.06 * sin(t * PI * 0.8) - 0.14 * t * t, 0)
				var wdt := (0.012 if lod == 0 else 0.055) * sin(PI * clampf(t * 1.1, 0.0, 1.0)) + 0.004
				var row := [p - side * wdt, p + side * wdt]
				if s > 0:
					_leafquad(prev[0], row[0], prev[1], row[1], col)
					if lod == 0:
						# yaprakçıklar: sapın iki yanından sarkan ince şeritler
						var ln := 0.075 * sin(PI * clampf(t, 0.05, 0.95))
						for sd in [-1.0, 1.0]:
							for q in 3:
								var base: Vector3 = (prev[0] as Vector3).lerp(row[0], q / 3.0)
								var tipv: Vector3 = base + side * sd * ln + Vector3(0, -ln * 0.55, 0) + dir * 0.01
								var w2 := 0.006
								_leafquad(base - dir * w2, tipv - dir * w2 * 0.3, base + dir * w2, tipv + dir * w2 * 0.3, col)
				prev = row
		_normalize_height()

	func _leafquad(a0: Vector3, a1: Vector3, b0: Vector3, b1: Vector3, col: Color) -> void:
		has_leaf = true
		for v in [a0, a1, b0, b0, a1, b1, a0, b0, a1, b0, b1, a1]:
			leaf.set_color(col)
			leaf.set_normal((Vector3.UP * 0.7 + (v - crown).normalized() * 0.3).normalized())
			leaf.add_vertex(v)

	func _cactus() -> void:
		var r := 0.09
		var sides := 12 if lod == 0 else 5
		_tube([Vector3.ZERO, Vector3(0, 0.5, 0), Vector3(0, 0.96, 0)], r, r * 0.9, sides)
		for s in [-1, 1]:
			var y := rng.randf_range(0.35, 0.55)
			var x: float = 0.08 * s
			_tube([Vector3(0, y, 0), Vector3(x * 1.6, y + 0.02, 0), Vector3(x * 2.0, y + 0.1, 0), Vector3(x * 2.0, y + 0.3, 0)], r * 0.6, r * 0.5, sides)
		# kaktüs gövdesi zaten 1.5k üçgene ulaşmaz: yakın ayrıntıda dikenli kabarcıklar eklenir
		if lod == 0:
			for i in 14:
				_blob(Vector3(rng.randf_range(-0.07, 0.07), rng.randf_range(0.1, 0.9), rng.randf_range(-0.07, 0.07)), Vector3.ONE * 0.012, Color(0.85, 0.82, 0.5), 2)

	func _shrub() -> void:
		_tube([Vector3.ZERO, Vector3(0, 0.25, 0)], 0.05, 0.03, _sides())
		crown = Vector3(0, 0.45, 0)
		var n := 8 if lod == 0 else 3
		for i in n:
			var a := TAU * i / n
			_blob(Vector3(cos(a) * 0.22, rng.randf_range(0.3, 0.55), sin(a) * 0.22), Vector3(0.24, 0.2, 0.24), _leafcol(), _det())
		_normalize_height()

	func _dead() -> void:
		var pts := _trunk(0.8, 0.04, 0.06)
		var nb := 16 if lod == 0 else 3
		for b in nb:
			var t := rng.randf_range(0.35, 0.95)
			var i := int(t * (pts.size() - 1))
			var start: Vector3 = pts[i]
			var a := rng.randf() * TAU
			var len := rng.randf_range(0.15, 0.32) * (1.2 - t)
			var mid := start + Vector3(cos(a) * len * 0.5, len * 0.35, sin(a) * len * 0.5)
			var end := start + Vector3(cos(a + 0.3) * len, len * 0.8, sin(a + 0.3) * len)
			_tube([start, mid, end], 0.016, 0.004, 9 if lod == 0 else 3)
			if lod == 0:
				var e2 := mid + Vector3(cos(a - 0.9) * len * 0.4, len * 0.45, sin(a - 0.9) * len * 0.4)
				_tube([mid, mid.lerp(e2, 0.5) + Vector3(0, 0.01, 0), e2], 0.009, 0.003, 5)
				# uç dalcıklar
				for tw in 2:
					var ta := a + rng.randf_range(-1.2, 1.2)
					_tube([end, end + Vector3(cos(ta) * len * 0.3, len * 0.3, sin(ta) * len * 0.3)], 0.004, 0.0015, 4)
		_tube([pts[pts.size() - 1], (pts[pts.size() - 1] as Vector3) + Vector3(0.02, 0.2, 0)], 0.018, 0.004, 5 if lod == 0 else 3)

	## taç tepesi 1 m'yi geçerse bütün mesh 1 m'ye sığdırılır (ölçek sınaması: boy 0.95–1.05)
	func _normalize_height() -> void:
		pass
