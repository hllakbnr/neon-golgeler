extends "res://scripts/models/kit.gd"
## Işık Tapınağı — Karanlık Ada'daki dağın içinde, kayalarla çevrili yuvarlak sahanlık (özgün tasarım).
## Mavi-gri çatlak taş zemin; arkada kat kat tahta kirişli eski yapı ve tepeleri yığma kubbeli iki
## taş sütun; kenarlarda yıkık, eğik turuncu taş dikitler; ortada parlayan kristal ve gökten düşen ışık huzmesi.
## Yerel -z: arka (yapı), +z: patikanın geldiği giriş. Taban y = 0.

var atolye_ground := Color(0.2, 0.2, 0.24)
var rng := RandomNumberGenerator.new()


func views() -> Dictionary:
	return {"kus": [Vector3(40, 45, 60), Vector3(0, 4, -6), 45.0], "giris": [Vector3(6, 2.0, 34), Vector3(0, 8, -20), 60.0],
		"kristal": [Vector3(8, 3, 10), Vector3(0, 4, 0), 55.0]}


func build() -> void:
	rng.seed = 41
	view_range = 2500.0
	var floor_m := _floor_mat()
	var stone := _textured("it_stone", Color(0.70, 0.72, 0.76), 0.18, 0.2, 21, 0.06)
	var orange := _textured("it_orange", Color(0.72, 0.38, 0.20), 0.22, 0.25, 22, 0.07)
	var wood := _planks("it_wood", Color(0.42, 0.24, 0.12))
	var dark := _planks("it_dwood", Color(0.20, 0.12, 0.08))
	# zemin: yuvarlak çatlak taş sahanlık
	_cyl(31, 1.2, Vector3(0, -0.6, 0), floor_m, null, 48)
	nocollide = true
	_torus(30.4, 31.6, Vector3(0, 0.0, 0), stone).scale = Vector3(1, 0.4, 1)
	nocollide = false
	# arka yapı: taş temel, iki katlı tahta kiriş rafları, kafes parmaklıklar
	var bz := -20.0
	_box(Vector3(22, 1.6, 8), Vector3(0, 0.8, bz), stone)
	for sx in [-8.0, -3.2, 3.2, 8.0]:
		_box(Vector3(1.0, 9.0, 1.0), Vector3(sx, 5.5, bz + 2.5), wood)
		_box(Vector3(1.0, 9.0, 1.0), Vector3(sx, 5.5, bz - 2.5), wood)
	for k in 3:
		var y := 4.0 + k * 3.4
		_box(Vector3(24 - k * 3.0, 0.5, 9), Vector3(0, y, bz), dark)
	nocollide = true
	for k in 6:
		_box(Vector3(0.25, 3.0, 0.25), Vector3(-5.5 + k * 2.2, 2.6, bz + 3.4), _m("it_bar", Color(0.25, 0.4, 0.42), 0.5, 0.4))
	nocollide = false
	_box(Vector3(12, 3.0, 0.4), Vector3(0, 2.6, bz - 2.0), _m("it_glow_wall", Color(0.25, 0.45, 0.3), 0.8))
	_box(Vector3(20, 0.6, 10), Vector3(0, 14.6, bz), _m("it_roofslab", Color(0.24, 0.22, 0.26), 0.8))
	# iki taş sütun: tepelerinde üst üste yığılı kubbeler
	for sx in [-1.0, 1.0]:
		var p := Vector3(sx * 6.2, 0, bz + 0.5)
		_cyl(1.5, 16.0, p + Vector3(0, 8.0, 0), stone, null, 14)
		for k in 4:
			_box(Vector3(3.4, 0.5, 3.4), p + Vector3(0, 3.0 + k * 3.6, 0), _m("it_band", Color(0.3, 0.55, 0.6), 0.4, 0.3))
		var y := 16.0
		for k in 4:
			var r := 2.6 - k * 0.45
			_sphere(r, p + Vector3(0, y + r * 0.35, 0), _m("it_dome", Color(0.52, 0.34, 0.18), 0.7), null, r * 0.9, 16)
			y += r * 0.7
		_cyl(0.6, 1.4, p + Vector3(0, y + 0.6, 0), _m("it_cap", Color(0.88, 0.9, 0.92), 0.5), null, 10)
	# kenardaki yıkık turuncu dikitler ve sunaklar
	for i in 16:
		var a := rng.randf_range(0.0, TAU)
		if absf(angle_difference(a, PI * 0.5)) < 0.5:
			continue
		var r := rng.randf_range(20.0, 28.0)
		var p := Vector3(cos(a) * r, 0, sin(a) * r)
		if p.z < -14.0 and absf(p.x) < 14.0:
			continue
		var h := rng.randf_range(1.5, 6.0)
		_box(Vector3(rng.randf_range(1.2, 2.4), h, rng.randf_range(1.0, 2.0)), p + Vector3(0, h * 0.45, 0), orange if i % 3 != 0 else stone, null,
			Vector3(rng.randf_range(-0.25, 0.25), rng.randf() * TAU, rng.randf_range(-0.25, 0.25)))
	for p in [Vector3(-14, 0, -6), Vector3(14, 0, -8), Vector3(-17, 0, 10)]:
		_box(Vector3(3.0, 0.8, 2.0), p + Vector3(0, 0.4, 0), orange)
		_box(Vector3(1.2, 1.0, 1.2), p + Vector3(0, 1.3, 0), stone)
	# ortada kaide + kristal + ışık huzmesi
	_cyl(2.6, 0.8, Vector3(0, 0.4, 2), stone, null, 16)
	_cyl(1.6, 1.6, Vector3(0, 1.6, 2), stone, null, 12, 1.2)
	var cry := _emis("it_crystal", Color(0.65, 0.95, 1.0), 5.0)
	nocollide = true
	_prism(Vector3(1.0, 2.6, 1.0), Vector3(0, 3.7, 2), cry, null, Vector3(0, 0.6, 0))
	_prism(Vector3(1.0, 1.8, 1.0), Vector3(0, 2.6, 2), cry, null, Vector3(PI, 0.6, 0))
	var beam := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 6.0
	cm.bottom_radius = 2.4
	cm.height = 260.0
	cm.radial_segments = 24
	cm.cap_top = false
	cm.cap_bottom = false
	beam.mesh = cm
	beam.material_override = _beam_mat()
	beam.position = Vector3(0, 130.0, 2)
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	beam.set_meta("keep", true)
	add_child(beam)
	nocollide = false
	_light(Vector3(0, 5.0, 2), Color(0.6, 0.9, 1.0), 4.0, 26.0)
	spawn = Vector3(0, 0.3, 24)
	finalize()


func _floor_mat() -> ShaderMaterial:
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
vec2 h2(vec2 p) { p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3))); return fract(sin(p) * 43758.5453); }
void fragment() {
	vec2 p = wp.xz / 2.2;
	vec2 i = floor(p); vec2 f = fract(p);
	float d1 = 8.0; float d2 = 8.0; vec2 id = vec2(0.0);
	for (int y = -1; y <= 1; y++) { for (int x = -1; x <= 1; x++) {
		vec2 g = vec2(float(x), float(y)); vec2 r = g + h2(i + g) - f; float d = dot(r, r);
		if (d < d1) { d2 = d1; d1 = d; id = i + g; } else if (d < d2) { d2 = d; }
	} }
	float edge = sqrt(d2) - sqrt(d1);
	float m = smoothstep(0.02, 0.07, edge);
	vec2 rnd = h2(id * 1.3);
	vec3 c = mix(vec3(0.42, 0.55, 0.62), vec3(0.55, 0.64, 0.70), rnd.x) * (0.85 + 0.25 * rnd.y);
	ALBEDO = mix(vec3(0.12, 0.14, 0.18), c, m);
	ROUGHNESS = 0.85;
}
"""
	var m := ShaderMaterial.new()
	m.shader = sh
	return m


func _beam_mat() -> ShaderMaterial:
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never;
void fragment() {
	float v = UV.y;
	float edge = pow(sin(UV.x * 3.14159 * 2.0 * 6.0) * 0.5 + 0.5, 4.0) * 0.15 + 0.85;
	ALBEDO = vec3(0.55, 0.85, 1.0) * (0.25 * smoothstep(0.0, 0.25, 1.0 - v)) * edge;
}
"""
	var m := ShaderMaterial.new()
	m.shader = sh
	return m
