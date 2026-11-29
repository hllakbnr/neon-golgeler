extends "res://scripts/models/kit.gd"
## Tekno Kule — Neokent'in en yüksek binası (özgün tasarım).
## Beyaz, köşeleri pahlı gövde; gövdeye yaslanan açılı kanatlar; tepede içi boş altıgen taç ve
## ortasında parlayan amblem; gövdeden taşan uçan daire biçimli iniş pistleri; seyir terası.
## Taban 0'da, kule merkezi yerel (0, 0). Lobi kapısı +z cephesinde.

const H := 236.0
var _facade: ShaderMaterial
var _glass: ShaderMaterial
var terrace := Vector3.ZERO      # seyir terasının üstü (yerel) — asansör buraya çıkar
var atolye_ground := Color(0.55, 0.56, 0.58)


func views() -> Dictionary:
	return {"uzak": [Vector3(220, 60, 260), Vector3(0, 110, 0), 45.0], "alt": [Vector3(40, 2, 70), Vector3(0, 120, 0), 60.0],
		"tac": [Vector3(45, 230, 60), Vector3(0, 214, 0), 50.0], "lobi": [Vector3(14, 3, 46), Vector3(0, 6, 10), 55.0]}


func build() -> void:
	view_range = 9000.0
	detail_range = 600.0
	var white := _facade_mat(Color(0.93, 0.93, 0.95))
	var grey := _m("tk_grey", Color(0.55, 0.57, 0.62), 0.5, 0.3)
	var dark := _m("tk_dark", Color(0.12, 0.13, 0.16), 0.3, 0.4)
	var glow := _emis("tk_glow", Color(0.2, 0.95, 0.9), 4.0)
	# podyum + lobi
	_box(Vector3(40, 9, 32), Vector3(0, 4.5, -2), white)
	_box(Vector3(22, 7, 0.4), Vector3(0, 3.6, 14.1), _glass_mat())
	_box(Vector3(26, 0.6, 6), Vector3(0, 7.6, 16.5), grey)                 # giriş saçağı
	for sx in [-1.0, 1.0]:
		_box(Vector3(0.6, 7.4, 0.6), Vector3(sx * 12.5, 3.7, 19.0), grey)
	nocollide = true
	_box(Vector3(26.4, 0.12, 6.4), Vector3(0, 7.25, 16.5), glow)             # saçak altı ışık şeridi
	nocollide = false
	add_door("tower", "Tekno Kule", "teknokule", Vector3(0, 0.3, 15.0), 0.0)
	spawn = Vector3(0, 0.3, 24.0)
	# ana gövde: iki katmanlı omurga
	_box(Vector3(16, 200, 13), Vector3(0, 100, 0), white)
	_box(Vector3(4.0, 196, 13.6), Vector3(0, 102, 0), _glass_mat())          # ortadaki cam şerit
	_box(Vector3(11, 150, 15), Vector3(-6.5, 84, -1), white)
	# açılı kanatlar (pahlı altıgen kesitli, gövdeye yaslı)
	_wing(Vector3(9.5, 6, 0), 74.0, 9.0, 13.0, 1.0, white)
	_wing(Vector3(-12.5, 8, 0), 118.0, 8.0, 12.0, -1.0, white)
	_wing(Vector3(8.5, 92, 0), 70.0, 6.0, 11.0, 1.0, white)
	# yan cephelerde koyu pencere şeritleri
	for k in 14:
		var y := 14.0 + k * 13.0
		if y > 196.0:
			break
		_box(Vector3(16.4, 0.5, 13.4), Vector3(0, y, 0), grey)
	# iniş pistleri (uçan daire)
	_pad(Vector3(14.0, 88, 2.0), 1.0, grey, dark, glow)
	_pad(Vector3(-20.0, 132, -1.0), -1.0, grey, dark, glow)
	# seyir terası: gövdeden taşan sekizgen çanak
	var plain := _m("tk_white", Color(0.94, 0.94, 0.96), 0.45)
	var tp := Vector3(0, 192, 0)
	_cyl(9.0, 1.6, tp, grey, null, 8, 13.5)
	_cyl(13.6, 0.5, tp + Vector3(0, 1.05, 0), plain, null, 8)
	for k in 24:
		var a := k * TAU / 24.0
		var was := detail
		detail = true
		_box(Vector3(0.12, 1.2, 3.6), tp + Vector3(cos(a) * 13.3, 1.9, sin(a) * 13.3), _glass_mat(), null, Vector3(0, -a, 0))
		detail = was
	terrace = tp + Vector3(0, 1.35, 10.8)
	add_door("tower_teras", "Tekno Kule — Asansör", "teknokule", tp + Vector3(0, 1.35, 9.2), 0.0)
	# taç: içi boş altıgen çerçeve (dikey düzlemde) + amblem
	var cy := 216.0
	var R := 15.0
	var hexp := []
	for k in 7:
		var a := PI * 0.5 + k * TAU / 6.0
		hexp.append(Vector3(cos(a) * R * 0.78, cy + sin(a) * R, 0))
	_path(hexp, 3.2, 6.0, plain)
	_path(hexp, 3.4, 0.7, glow)
	nocollide = true
	_torus(5.2, 6.0, Vector3(0, cy, 0), glow, null, Vector3(PI * 0.5, 0, 0))
	_torus(2.4, 3.0, Vector3(0, cy, 0), glow, null, Vector3(PI * 0.5, 0, 0))
	for k in 3:
		var a := k * TAU / 3.0 + 0.4
		_box(Vector3(0.6, 3.4, 0.4), Vector3(cos(a) * 4.0, cy + sin(a) * 4.0, 0), glow, null, Vector3(0, 0, a))
	_cyl(4.8, 0.3, Vector3(0, cy, -0.4), _emis("tk_disc", Color(0.05, 0.4, 0.45), 1.5), null, 24)
	(get_child(get_child_count() - 1) as Node3D).rotation.x = PI * 0.5
	nocollide = false
	# tepe: anten ve kırmızı ikaz ışıkları
	_cyl(0.9, 14.0, Vector3(0, cy + R + 7.0, 0), plain, null, 8)
	_cyl(0.3, 12.0, Vector3(0, cy + R + 20.0, 0), grey, null, 6)
	var red := _emis("tk_red", Color(1.0, 0.1, 0.05), 6.0)
	detail = false
	nocollide = true
	_sphere(0.6, Vector3(0, cy + R + 26.4, 0), red, null, -1, 8)
	for sx in [-1.0, 1.0]:
		_cyl(0.25, 6.0, Vector3(sx * 8.0, cy + R * 0.5 + 3.0, 0), grey, null, 6)
		_sphere(0.45, Vector3(sx * 8.0, cy + R * 0.5 + 6.2, 0), red, null, -1, 8)
	nocollide = false
	_light(Vector3(0, cy, 4.0), Color(0.2, 1.0, 0.9), 6.0, 40.0)
	finalize()


func _facade_mat(col: Color) -> ShaderMaterial:
	if _facade:
		return _facade
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
global uniform float night;
uniform vec3 col;
varying vec3 wp;
varying vec3 wn;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz); }
void fragment() {
	vec3 c = col;
	float rough = 0.55;
	vec3 em = vec3(0.0);
	if (abs(wn.y) < 0.5) {
		float hz = abs(wn.x) > 0.5 ? wp.z : wp.x;
		float fy = fract(wp.y / 3.4);
		float fx = fract(hz / 2.2);
		float win = step(0.32, fy) * step(fy, 0.84) * step(0.04, fx) * step(fx, 0.96) * step(9.5, wp.y) * step(wp.y, 200.0);
		vec2 id = vec2(floor(hz / 2.2), floor(wp.y / 3.4));
		float lit = step(0.55, hash(id)) * night;
		c = mix(c, vec3(0.10, 0.14, 0.20), win * 0.92);
		em = vec3(1.0, 0.85, 0.6) * win * lit * 1.6;
		rough = mix(rough, 0.08, win);
		// ince panel derzleri
		c *= 1.0 - 0.06 * step(fract(wp.y / 13.6), 0.02);
	}
	ALBEDO = c;
	ROUGHNESS = rough;
	METALLIC = 0.05;
	EMISSION = em;
}
"""
	_facade = ShaderMaterial.new()
	_facade.shader = sh
	_facade.set_shader_parameter("col", Vector3(col.r, col.g, col.b))
	return _facade


func _glass_mat() -> ShaderMaterial:
	if _glass:
		return _glass
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
global uniform float night;
varying vec3 wp;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float fy = fract(wp.y / 3.4);
	vec2 id = vec2(floor((wp.x + wp.z) / 1.6), floor(wp.y / 3.4));
	ALBEDO = vec3(0.09, 0.16, 0.24) * (0.85 + 0.15 * step(0.08, fy));
	ROUGHNESS = 0.06;
	METALLIC = 0.6;
	EMISSION = vec3(0.4, 0.85, 1.0) * step(0.6, hash(id)) * night * 1.2 + vec3(0.2, 0.6, 0.7) * step(fy, 0.05) * 0.6;
}
"""
	_glass = ShaderMaterial.new()
	_glass.shader = sh
	return _glass


func _wing(base: Vector3, hgt: float, w: float, d: float, side: float, mat: Material) -> void:
	## pahlı altıgen kanat: alt ve üst uçları içe doğru eğik, gövdeye yaslanır
	var poly := PackedVector2Array([Vector2(0, 0), Vector2(w * side, w * 0.9), Vector2(w * side, hgt - w * 1.1), Vector2(0, hgt), Vector2(-1.0 * side, hgt - 2.0), Vector2(-1.0 * side, 2.0)])
	var tris := Geometry2D.triangulate_polygon(poly)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hz := d * 0.5
	for zz in [hz, -hz]:
		for i in range(0, tris.size(), 3):
			var order := [0, 1, 2] if (zz > 0) == (side > 0) else [0, 2, 1]
			for o in order:
				var v := poly[tris[i + o]]
				st.add_vertex(base + Vector3(v.x, v.y, zz))
	for i in poly.size():
		var a := poly[i]
		var b := poly[(i + 1) % poly.size()]
		var q := [Vector3(a.x, a.y, hz), Vector3(b.x, b.y, hz), Vector3(b.x, b.y, -hz), Vector3(a.x, a.y, -hz)]
		var ord := [0, 2, 1, 0, 3, 2] if side > 0 else [0, 1, 2, 0, 2, 3]
		for o in ord:
			st.add_vertex(base + q[o])
	st.generate_normals()
	var mi := _mesh(_commit(st), _two_sided(StandardMaterial3D.new()) if false else mat)
	mi.set_meta("nocol", false)


func _pad(p: Vector3, side: float, grey: Material, dark: Material, glow: Material) -> void:
	## gövdeden çıkan kol + uçan daire biçimli iniş pisti
	_box(Vector3(10.0, 1.6, 3.0), p + Vector3(-side * 5.0, -1.2, 0), grey)
	_cyl(6.5, 1.0, p + Vector3(side * 3.0, 0, 0), dark, null, 20, 7.5)
	_cyl(4.0, 1.6, p + Vector3(side * 3.0, -1.2, 0), grey, null, 20, 6.5)
	var was := nocollide
	nocollide = true
	_torus(6.8, 7.2, p + Vector3(side * 3.0, 0.55, 0), glow)
	nocollide = was
