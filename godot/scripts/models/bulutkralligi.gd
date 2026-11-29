extends "res://scripts/models/kit.gd"
## Bulut Krallığı — Rüzgârlı Zirveler'in üstündeki fırtına gözünde süzülen adalar (özgün tasarım).
## Kırmızı-mor, alt uçları sivri sarkık kaya adaları; beyaz, altın bilezikli ince kuleler ve altın
## başlıklar; en büyük adada kat kat kırmızı çatılı tapınak; adaları bağlayan taş köprüler;
## aşağıda kabarık bulut denizi ve yerden de görünen dönen fırtına hunisi. Yalnızca ejderhayla gidilir.
## Model kökü ana adanın yüzeyi (y = 0).

var atolye_ground = null
var atolye_cloud_y := -420.0
var rng := RandomNumberGenerator.new()
var islands: Array = []     # [merkez, yarıçap]


func views() -> Dictionary:
	return {"uzak": [Vector3(220, 20, 260), Vector3(0, -10, 0), 45.0], "kus": [Vector3(120, 120, 150), Vector3(0, -10, 0), 45.0],
		"tapinak": [Vector3(10, 2.0, 46), Vector3(0, 12, 0), 60.0], "alt": [Vector3(60, -260, 120), Vector3(0, -60, 0), 55.0]}


func build() -> void:
	rng.seed = 71
	view_range = 9000.0
	detail_range = 700.0
	var rockc := Color(0.50, 0.24, 0.30)
	# ana ada + uydu adalar
	_island(Vector3(0, 0, 0), 44.0, 70.0, rockc, 1)
	islands.append([Vector3.ZERO, 44.0])
	var sats := [[Vector3(-95, 18, -30), 18.0], [Vector3(-70, -10, 70), 22.0], [Vector3(90, 8, -50), 20.0], [Vector3(100, -14, 55), 24.0],
		[Vector3(10, 30, -110), 16.0], [Vector3(-150, -30, 40), 14.0], [Vector3(160, 26, 0), 13.0], [Vector3(30, -40, 120), 15.0]]
	var k := 2
	for s in sats:
		_island(s[0], s[1], s[1] * 1.8, rockc, k)
		islands.append(s)
		k += 1
	# köprüler: ana adadan ilk dört uyduya
	for i in range(1, 5):
		_bridge(islands[0][0], islands[0][1], islands[i][0], islands[i][1])
	_bridge(islands[3][0], islands[3][1], islands[7][0], islands[7][1])
	# merkez tapınak
	_temple(Vector3(0, 0, -6))
	# kuleler: her uyduda bir-iki, ana adanın köşelerinde dört
	for i in range(1, islands.size()):
		var c: Vector3 = islands[i][0]
		_tower(c + Vector3(rng.randf_range(-4, 4), 0, rng.randf_range(-4, 4)), rng.randf_range(26, 44))
		if islands[i][1] > 18.0:
			_tower(c + Vector3(rng.randf_range(-10, 10), 0, rng.randf_range(-10, 10)), rng.randf_range(16, 24))
	for a in [0.6, 2.2, 3.9, 5.4]:
		_tower(Vector3(cos(a) * 34.0, 0, sin(a) * 34.0), 30.0)
	# palmiyeler ve altın fenerler
	for i in 22:
		var isl: Array = islands[rng.randi_range(0, islands.size() - 1)]
		var a := rng.randf() * TAU
		var p: Vector3 = isl[0] + Vector3(cos(a), 0, sin(a)) * isl[1] * rng.randf_range(0.5, 0.85)
		if p.length() < 26.0:
			continue
		_palm(p)
	# bulut denizi ve fırtına hunisi
	_clouds()
	_vortex()
	spawn = Vector3(0, 0.4, 30)
	finalize()


func _island(c: Vector3, r: float, depth: float, col: Color, seed: int) -> void:
	## üstü düz, altı sivri sarkık kaya ada
	var top := _textured("bk_top", Color(0.62, 0.52, 0.42), 0.2, 0.2, 81, 0.05)
	_cyl(r, 1.0, c + Vector3(0, -0.5, 0), top, null, 28)
	var layers := 5
	for k in layers:
		var t := float(k) / layers
		var rr := r * (1.0 - t * 0.82) * rng.randf_range(0.9, 1.05)
		var sy := depth / layers * 1.4
		var y := -sy * 0.62 - 0.4 - depth * pow(t, 1.25)
		_rock(c + Vector3(rng.randf_range(-r * 0.06, r * 0.06), y, rng.randf_range(-r * 0.06, r * 0.06)), Vector3(rr, sy, rr * rng.randf_range(0.85, 1.0)),
			col.lerp(Color(0.38, 0.2, 0.28), t), seed * 10 + k, null, 0.35, k == 0)
	_rock(c + Vector3(0, -depth - 4.0, 0), Vector3(r * 0.18, depth * 0.3, r * 0.18), col.darkened(0.3), seed * 10 + 9, null, 0.3)


func _bridge(a: Vector3, ra: float, b: Vector3, rb: float) -> void:
	var d := (b - a)
	d.y = 0
	var dir := d.normalized()
	var p0 := a + dir * (ra - 2.0)
	var p1 := b - dir * (rb - 2.0)
	p0.y = a.y
	p1.y = b.y
	var stone := _textured("bk_bridge", Color(0.82, 0.78, 0.70), 0.15, 0.2, 82, 0.06)
	var pts := []
	var n := 12
	for k in n + 1:
		var t := float(k) / n
		pts.append(p0.lerp(p1, t) + Vector3(0, sin(t * PI) * 3.0, 0))
	_path(pts, 4.0, 0.6, stone)
	var gold := _m("bk_gold", GOLD, 0.35, 0.8)
	var side := Vector3(-dir.z, 0, dir.x)
	for sx in [-1.0, 1.0]:
		var rail := []
		for q in pts:
			rail.append(q + side * sx * 1.9 + Vector3(0, 1.0, 0))
		_path(rail, 0.2, 0.2, gold)
	# kemer altı (taşıyıcı yay)
	var arc := []
	for k in n + 1:
		var t := float(k) / n
		arc.append(p0.lerp(p1, t) + Vector3(0, sin(t * PI) * 3.0 - 1.0 - sin(t * PI) * 2.0, 0))
	_path(arc, 3.0, 1.2, stone)


func _tower(p: Vector3, h: float) -> void:
	## beyaz ince kule: altın bilezikler, süslü pencereler, altın pagoda başlık
	var white := _textured("bk_white", Color(0.94, 0.92, 0.88), 0.08, 0.2, 83, 0.05)
	var gold := _m("bk_gold", GOLD, 0.35, 0.8)
	var r := 2.6
	_cyl(r + 0.6, 2.0, p + Vector3(0, 1.0, 0), gold, null, 14)
	_cyl(r, h, p + Vector3(0, h * 0.5, 0), white, null, 14)
	var k := 0
	var y := 4.0
	while y < h:
		_cyl(r + 0.2, 0.6, p + Vector3(0, y, 0), gold, null, 14)
		y += rng.randf_range(4.0, 7.0)
		k += 1
	# süslü pencere şeritleri
	detail = true
	for i in 6:
		var a := i * TAU / 6.0
		_box(Vector3(0.6, 1.6, 0.1), p + Vector3(cos(a) * (r + 0.02), h * 0.55, sin(a) * (r + 0.02)), _m("bk_win", Color(0.32, 0.22, 0.4), 0.5), null, Vector3(0, -a + PI * 0.5, 0))
	detail = false
	# başlık: altın gövdeli küçük köşk + iki katlı altın çatı + sivri uç
	_cyl(r + 0.4, 3.0, p + Vector3(0, h + 1.5, 0), _m("bk_redgold", Color(0.85, 0.55, 0.2), 0.4, 0.6), null, 12)
	var cap := _node(p + Vector3(0, h + 3.0, 0))
	_roof(r * 2.0, r * 2.0, 1.6, 1.4, 0.7, cap, 0.0, Color(0.80, 0.60, 0.22))
	_roof(r * 1.1, r * 1.1, 1.2, 0.8, 0.4, cap, 2.2, Color(0.80, 0.60, 0.22))
	_cyl(0.12, 3.0, p + Vector3(0, h + 8.2, 0), gold, null, 6, 0.02)


func _temple(p: Vector3) -> void:
	## kat kat kırmızı çatılı, altın süslü merkez tapınak
	var white := _textured("bk_white", Color(0.94, 0.92, 0.88), 0.08, 0.2, 83, 0.05)
	var red := _m("bk_red", Color(0.62, 0.14, 0.12), 0.6)
	var gold := _m("bk_gold", GOLD, 0.35, 0.8)
	var n := _node(p)
	_box(Vector3(28, 1.2, 22), Vector3(0, 0.6, 0), white, n)
	_box(Vector3(24, 0.6, 18), Vector3(0, 1.5, 0), gold, n)
	var y := 1.8
	var w := 20.0
	var d := 14.0
	for t in 4:
		var h := 4.2 - t * 0.5
		_box(Vector3(w, h, d), Vector3(0, y + h * 0.5, 0), red if t % 2 == 0 else white, n)
		detail = true
		for sx in [-1.0, 1.0]:
			for k in 3:
				_box(Vector3(1.4, h * 0.55, 0.12), Vector3(sx * (2.0 + k * w * 0.14), y + h * 0.5, d * 0.5 + 0.05), _m("bk_lattice", Color(0.95, 0.8, 0.4), 0.5, 0.4), n)
		detail = false
		_roof(w, d, 1.8, 1.6, 0.8, n, y + h, Color(0.62, 0.14, 0.12))
		y += h + 1.6
		w *= 0.74
		d *= 0.74
	_cyl(0.25, 5.0, Vector3(0, y + 2.5, 0), gold, n, 8, 0.05)
	# giriş merdiveni ve altın aslan fenerleri
	_box(Vector3(6, 1.2, 4), Vector3(0, 0.6, 12.8), white, n)
	for sx in [-1.0, 1.0]:
		_cyl(0.5, 3.0, Vector3(sx * 4.0, 1.5, 12.5), gold, n, 10)
		_sphere(0.6, Vector3(sx * 4.0, 3.4, 12.5), _emis("bk_lamp", Color(1.0, 0.8, 0.4), 2.5), n, -1, 10)
	add_door("bulut_tapinak", "Bulut Tapınağı", "bulut", p + Vector3(0, 1.8, 7.6), 0.0)


func _palm(p: Vector3) -> void:
	var trunk := _m("bk_trunk", Color(0.55, 0.42, 0.28), 0.9)
	var leaf := _two_sided(_m("bk_leaf", Color(0.25, 0.55, 0.28), 0.8))
	var lean := Vector3(rng.randf_range(-1.2, 1.2), 0, rng.randf_range(-1.2, 1.2))
	var top := p + Vector3(0, 6.5, 0) + lean
	_path([p, p + Vector3(0, 3.2, 0) + lean * 0.3, top], 0.45, 0.45, trunk)
	var was := nocollide
	nocollide = true
	for k in 7:
		var a := k * TAU / 7.0
		var tip := top + Vector3(cos(a) * 3.2, -1.2, sin(a) * 3.2)
		_path([top, top + Vector3(cos(a) * 1.6, 0.4, sin(a) * 1.6), tip], 0.9, 0.06, leaf)
	nocollide = was


func _clouds() -> void:
	## adaların altında ve çevresinde kabarık bulut kümeleri (çarpışmasız)
	var cloud := _emis("bk_cloud", Color(0.55, 0.55, 0.6), 0.6, Color(0.97, 0.96, 0.98))
	var was := nocollide
	nocollide = true
	for i in 46:
		var a := rng.randf() * TAU
		var r := rng.randf_range(30.0, 240.0)
		var c := Vector3(cos(a) * r, rng.randf_range(-130.0, -70.0), sin(a) * r)
		var s := rng.randf_range(10.0, 24.0)
		for k in 4:
			var o := Vector3(rng.randf_range(-1.6, 1.6), rng.randf_range(-0.2, 0.35), rng.randf_range(-1.2, 1.2)) * s
			_sphere(1.0, c + o, cloud, null, -1, 10).scale = Vector3(s * rng.randf_range(1.0, 1.6), s * rng.randf_range(0.3, 0.45), s * rng.randf_range(0.9, 1.3))
	nocollide = was


func _vortex() -> void:
	## yerden görünen dönen fırtına hunisi (adaların altında, aşağı doğru daralır)
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 300.0
	cm.bottom_radius = 70.0
	cm.height = 520.0
	cm.radial_segments = 48
	cm.rings = 8
	cm.cap_top = false
	cm.cap_bottom = false
	mi.mesh = cm
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode cull_disabled, depth_draw_never, unshaded;
uniform vec3 tint = vec3(0.82, 0.84, 0.92);
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	float t = TIME * 0.035;
	vec2 uv = vec2(UV.x * 6.0 + t * (2.0 - UV.y) * 3.0 + UV.y * 2.5, UV.y * 4.0);
	float v = n(uv * 2.0) * 0.6 + n(uv * 5.0) * 0.3 + n(uv * 11.0) * 0.1;
	float band = smoothstep(0.35, 0.75, v);
	float fade = smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.7, UV.y);
	ALBEDO = tint * (0.75 + 0.35 * v);
	ALPHA = band * fade * 0.55;
}
"""
	var m := ShaderMaterial.new()
	m.shader = sh
	mi.material_override = m
	mi.position = Vector3(0, -330.0, 0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_meta("keep", true)
	mi.visibility_range_end = 9000.0
	add_child(mi)
