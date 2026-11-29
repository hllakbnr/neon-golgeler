extends SceneTree
## Model atölyesi: bir model betiğini ayrı sahnede kurar, birkaç açıdan fotoğraflar.
## Kullanım: xvfb-run -a godot --path godot --rendering-driver opengl3 --resolution 1280x720 \
##           --script res://tools/atolye.gd -- <model.gd> <çıktı klasörü> [açı adı...]

const VIEWS := {
	"ust_on": [Vector3(38, 30, 44), Vector3(0, 0, -2), 45.0],
	"alt": [Vector3(14, -14, 78), Vector3(0, 3, 0), 38.0],
	"yan": [Vector3(-62, 16, 6), Vector3(0, 2, -2), 45.0],
	"avlu": [Vector3(4, 1.7, 6), Vector3(-1, 6, -14), 60.0],
	"kapi": [Vector3(6, 1.8, 24), Vector3(0, 2.5, 12), 55.0],
	"merdiven": [Vector3(-30, -6, 48), Vector3(-6, -10, 18), 50.0],
	"kus": [Vector3(0, 90, 0.1), Vector3(0, 0, 0), 40.0],
}


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var model_path := args[0] if args.size() > 0 else "res://scripts/models/manastir.gd"
	var out := args[1] if args.size() > 1 else "/tmp/atolye"
	var only := args.slice(2)
	DirAccess.make_dir_recursive_absolute(out)
	var env := WorldEnvironment.new()
	var e := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.32, 0.52, 0.82)
	sm.sky_horizon_color = Color(0.98, 0.82, 0.66)
	sm.ground_horizon_color = Color(0.85, 0.82, 0.8)
	sm.ground_bottom_color = Color(0.55, 0.62, 0.72)
	sm.sun_angle_max = 20.0
	sky.sky_material = sm
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.25
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = 0.62
	e.fog_enabled = true
	e.fog_light_color = Color(0.85, 0.82, 0.8)
	e.fog_density = 0.002
	env.environment = e
	root.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.88, 0.74)
	sun.light_energy = 0.9
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 160.0
	sun.rotation = Vector3(deg_to_rad(-38), deg_to_rad(-35), 0)
	root.add_child(sun)
	var scr = load(model_path)
	if scr == null or not scr.can_instantiate():
		print("ATOLYE HATA")
		quit(1)
		return
	var m: Node3D = scr.new()
	root.add_child(m)
	if m.has_method("build"):
		m.build()
	var gp = m.get("atolye_ground")
	if gp is Color:
		var gm := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(4000, 4000)
		gm.mesh = pm
		var mat := StandardMaterial3D.new()
		mat.albedo_color = gp
		mat.roughness = 1.0
		gm.material_override = mat
		gm.position.y = -0.05
		root.add_child(gm)
	else:
		var cy = m.get("atolye_cloud_y")
		_clouds(cy if cy != null else -38.0)
	var views: Dictionary = m.views() if m.has_method("views") else VIEWS
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.current = true
	cam.far = 1500.0
	for k in views:
		if only.size() > 0 and not only.has(k):
			continue
		var v: Array = views[k]
		cam.fov = v[2]
		cam.look_at_from_position(v[0], v[1])
		for i in 4:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out.path_join(k + ".png"))
		print("ATOLYE ", k)
	quit()


func _clouds(y := -38.0) -> void:
	## bulut denizi: kayanın etrafında yumuşak beyaz zemin
	var sh := Shader.new()
	sh.code = """
shader_type spatial;
render_mode unshaded;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float h(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float n(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = wp.xz / 28.0; float v = 0.0; float a = 0.5;
	for (int i = 0; i < 5; i++) { v += n(p) * a; p *= 2.1; a *= 0.5; }
	ALBEDO = mix(vec3(0.55, 0.62, 0.74), vec3(0.97, 0.95, 0.93), smoothstep(0.35, 0.75, v));
}
"""
	var mat := ShaderMaterial.new()
	mat.shader = sh
	var mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(3000, 3000)
	mi.mesh = pm
	mi.material_override = mat
	mi.position = Vector3(0, y, 0)
	root.add_child(mi)
