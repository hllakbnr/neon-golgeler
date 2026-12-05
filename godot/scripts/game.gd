extends Node
## Küresel oyun durumu: ayarlar, giriş haritası, gün saati, varlık manifesti, ortak materyaller.

signal settings_changed

const SETTINGS_PATH := "user://settings.cfg"

var manifest := {"tex": {}, "models": {}, "chars": {}, "fonts": {}, "kenney": {}}
const ADMIN_PATH := "user://admin/slots.json"
## admin bölümünde değiştirilebilen karakter yuvaları
const SLOTS := {
	"kaan": ["Kevin", "kaan.png"], "ela": ["Gwen", "ela.png"],
	"polis": ["Polis", "texture-j.png"],
	"yaya1": ["Yaya 1", "texture-a.png"], "yaya2": ["Yaya 2", "texture-b.png"], "yaya3": ["Yaya 3", "texture-c.png"],
	"yaya4": ["Yaya 4", "texture-e.png"], "yaya5": ["Yaya 5", "texture-f.png"], "yaya6": ["Yaya 6", "texture-g.png"],
	"yaya7": ["Yaya 7", "texture-i.png"], "yaya8": ["Yaya 8", "texture-l.png"], "yaya9": ["Yaya 9", "texture-m.png"],
	"yaya10": ["Yaya 10", "texture-o.png"], "yaya11": ["Yaya 11", "texture-p.png"], "yaya12": ["Yaya 12", "texture-q.png"],
}
var admin := {"pin": "", "slots": {}}
var _blocky: PackedScene
var _car_cache := {}
var settings := {
	"quality": 2,          # 0 düşük · 1 orta · 2 yüksek
	"sdfgi": true,
	"ssr": true,
	"fov": 70.0,
	"sens": 1.0,
	"invert_y": false,
	"fullscreen": true,
	"volume": 0.8,
	"time_speed": 1,       # 0 yavaş · 1 normal · 2 hızlı
	"move_speed": 2,       # 0 yürü · 1 hızlı yürü · 2 hafif koşu
	"render_scale": 1.0,
	"subtitles": true,
	"auto_update": true,
	"voice_volume": 1.0,
	"music_volume": 0.6,
}
var version := 0           # derleme numarası (res://version.txt, CI yazar)
var time_of_day := 17.5    # saat (0..24)
var day := 1
var paused := false
var shots_dir := ""        # CI ekran görüntüsü modu
var pose_test := false     # CI: yalnızca animasyon pozlarını çiz
var money := 500           # cüzdan (₺)
var outfit := "varsayilan"
var owned_outfits: Array = ["varsayilan"]
var accessories := {}      # maske / gozluk / sapka → açık mı
var items := {"kit": 1, "icecek": 1}   # sarf malzemeleri
var photos := 0            # telefonla çekilen fotoğraflar
var feed: Array = []       # NeonGram akışı (oyuncunun olaylarına tepki veren gönderiler)
var bank := 2500           # banka hesabı
var has_waypoint := false
var waypoint := Vector3.ZERO
var route := PackedVector3Array()
var keyart: Array = []     # yükleme ekranı görselleri
var test_mode := false     # otomatik testler (giriş sineması vb. atlanır)


## Yeni harita (LEGO Fortnite tarzı manastır bölgesi) varsayılan; NG_ESKI=1 ve sınama/çekim modları eski dünyayı kullanır.
func yeni_harita() -> bool:
	return OS.get_environment("NG_ESKI") == "" and shots_dir == "" and not test_mode
var hud: Node = null       # oyun içi arayüz (bildirimler için)
var base_ts := 1.0         # silah çarkı vb. yavaş çekim taban hızı
var _hitstop := 0
var night := 0.0           # 0 gündüz · 1 gece (World günceller)
var font_display: Font
var font_ui: Font
var _mat_cache := {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shots="):
			shots_dir = a.substr(8)
		if a.begins_with("--poses="):
			shots_dir = a.substr(8)
			pose_test = true
	if not RenderingServer.global_shader_parameter_get_list().has(&"night"):
		RenderingServer.global_shader_parameter_add(&"night", RenderingServer.GLOBAL_VAR_TYPE_FLOAT, 0.0)
	if FileAccess.file_exists("res://version.txt"):
		version = int(FileAccess.get_file_as_string("res://version.txt").strip_edges())
	_load_manifest()
	_load_settings()
	_load_admin()
	_setup_input()
	_load_fonts()
	apply_settings()


func _load_manifest() -> void:
	if FileAccess.file_exists("res://assets/manifest.json"):
		var f := FileAccess.open("res://assets/manifest.json", FileAccess.READ)
		var d = JSON.parse_string(f.get_as_text())
		if d is Dictionary:
			for k in d.keys():
				manifest[k] = d[k]


func _load_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(SETTINGS_PATH) == OK:
		for k in settings.keys():
			settings[k] = cfg.get_value("s", k, settings[k])
	if shots_dir != "":
		settings.fullscreen = false


func save_settings() -> void:
	var cfg := ConfigFile.new()
	for k in settings.keys():
		cfg.set_value("s", k, settings[k])
	cfg.save(SETTINGS_PATH)


func apply_settings() -> void:
	if shots_dir == "":
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if settings.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED)
	get_viewport().scaling_3d_scale = settings.render_scale
	AudioServer.set_bus_volume_db(0, linear_to_db(max(0.001, settings.volume)))
	for bus in [["Voice", settings.voice_volume], ["Music", settings.music_volume], ["SFX", settings.get("sfx_volume", 0.9)], ["Radio", settings.music_volume]]:
		var i := AudioServer.get_bus_index(bus[0])
		if i < 0:
			AudioServer.add_bus()
			i = AudioServer.bus_count - 1
			AudioServer.set_bus_name(i, bus[0])
			AudioServer.set_bus_send(i, "Master")
		AudioServer.set_bus_volume_db(i, linear_to_db(max(0.001, float(bus[1]))))
	settings_changed.emit()


func _load_fonts() -> void:
	var fd = manifest.fonts.get("display", "")
	var fu = manifest.fonts.get("ui", "")
	if fd != "" and ResourceLoader.exists(fd):
		font_display = load(fd)
	if fu != "" and ResourceLoader.exists(fu):
		font_ui = load(fu)
	if font_ui:
		var th := Theme.new()
		th.default_font = font_ui
		th.default_font_size = 18
		get_tree().root.theme = th


func _input(e: InputEvent) -> void:
	# F11: tam ekran aç / kapat (her yerde)
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_F11:
		settings.fullscreen = not settings.fullscreen
		save_settings()
		apply_settings()
		get_viewport().set_input_as_handled()


func _key(action: String, keys: Array, buttons: Array = [], mouse: Array = []) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	for k in keys:
		var e := InputEventKey.new()
		e.physical_keycode = k
		InputMap.action_add_event(action, e)
	for b in buttons:
		var j := InputEventJoypadButton.new()
		j.button_index = b
		InputMap.action_add_event(action, j)
	for m in mouse:
		var mb := InputEventMouseButton.new()
		mb.button_index = m
		InputMap.action_add_event(action, mb)


func _setup_input() -> void:
	_key("move_forward", [KEY_W])
	_key("move_back", [KEY_S])
	_key("move_left", [KEY_A])
	_key("move_right", [KEY_D])
	_key("map", [KEY_M], [JOY_BUTTON_BACK])
	_key("phone", [KEY_UP], [JOY_BUTTON_DPAD_UP])
	_key("ui_phone_down", [KEY_DOWN], [JOY_BUTTON_DPAD_DOWN])
	_key("ui_phone_left", [KEY_LEFT], [JOY_BUTTON_DPAD_LEFT])
	_key("ui_phone_right", [KEY_RIGHT], [JOY_BUTTON_DPAD_RIGHT])
	_key("weapon_wheel", [KEY_TAB], [JOY_BUTTON_LEFT_SHOULDER])
	_key("radio", [KEY_Q], [JOY_BUTTON_DPAD_LEFT])
	_key("heavy_attack", [KEY_Q], [JOY_BUTTON_Y])
	_key("block", [KEY_V], [JOY_BUTTON_RIGHT_SHOULDER])
	_key("aim", [], [], [MOUSE_BUTTON_RIGHT])
	_key("spinjitzu", [KEY_X], [])
	_key("element", [KEY_Z], [])
	_key("dragon", [KEY_B], [])
	_key("weapon_next", [], [], [MOUSE_BUTTON_WHEEL_DOWN])
	_key("weapon_prev", [], [], [MOUSE_BUTTON_WHEEL_UP])
	_key("sprint", [KEY_SHIFT], [JOY_BUTTON_LEFT_STICK])
	_key("jump", [KEY_SPACE], [JOY_BUTTON_A])
	_key("vehicle", [KEY_F], [JOY_BUTTON_Y])
	_key("interact", [KEY_E], [JOY_BUTTON_B])
	_key("attack", [], [JOY_BUTTON_X], [MOUSE_BUTTON_LEFT])
	_key("handbrake", [KEY_SPACE], [JOY_BUTTON_A])
	_key("pause", [KEY_ESCAPE], [JOY_BUTTON_START])
	_key("time_fast", [KEY_T])
	_key("crouch", [KEY_C, KEY_CTRL], [JOY_BUTTON_RIGHT_STICK])
	_key("horn", [KEY_H], [JOY_BUTTON_LEFT_STICK])
	# gamepad eksenleri
	for pair in [["move_left", JOY_AXIS_LEFT_X, -1.0], ["move_right", JOY_AXIS_LEFT_X, 1.0], ["move_forward", JOY_AXIS_LEFT_Y, -1.0], ["move_back", JOY_AXIS_LEFT_Y, 1.0], ["throttle", JOY_AXIS_TRIGGER_RIGHT, 1.0], ["brake", JOY_AXIS_TRIGGER_LEFT, 1.0]]:
		if not InputMap.has_action(pair[0]):
			InputMap.add_action(pair[0])
		var m := InputEventJoypadMotion.new()
		m.axis = pair[1]
		m.axis_value = pair[2]
		InputMap.action_add_event(pair[0], m)


func _process(delta: float) -> void:
	if paused:
		return
	# 1 oyun saati = 60 sn (normal); yavaş 120 sn; hızlı 15 sn
	var hour_secs: float = [120.0, 60.0, 15.0][int(settings.time_speed)]
	if Input.is_action_pressed("time_fast"):
		hour_secs = 1.0
	time_of_day += delta / hour_secs
	if time_of_day >= 24.0:
		time_of_day -= 24.0
		day += 1


func notify(text: String, secs := 4.0) -> void:
	if hud and is_instance_valid(hud) and hud.has_method("notify"):
		hud.notify(text, secs)


func big_message(text: String, col := Color.WHITE) -> void:
	if hud and is_instance_valid(hud) and hud.has_method("big_message"):
		hud.big_message(text, col)


func set_slowmo(ts: float) -> void:
	base_ts = ts
	Engine.time_scale = ts


func hitstop(t: float) -> void:
	## vuruş anında çok kısa duraklama (darbe hissi)
	_hitstop += 1
	var id := _hitstop
	Engine.time_scale = base_ts * 0.08
	get_tree().create_timer(t, true, false, true).timeout.connect(func():
		if id == _hitstop:
			Engine.time_scale = base_ts)


func clock_text() -> String:
	var h := int(time_of_day)
	var m := int((time_of_day - h) * 60.0)
	return "%02d:%02d" % [h, m]


# ---------------------------------------------------------------- materyaller
func tex(key: String, slot: String) -> Texture2D:
	var t = manifest.tex.get(key, {})
	var p = t.get(slot, "")
	if p != "" and ResourceLoader.exists(p):
		return load(p)
	return null


func pbr(key: String, tint := Color.WHITE, uv := 0.25, rough := 0.8) -> StandardMaterial3D:
	var ck := "%s|%s|%s" % [key, tint.to_html(), uv]
	if _mat_cache.has(ck):
		return _mat_cache[ck]
	var m := StandardMaterial3D.new()
	m.albedo_color = tint
	m.roughness = rough
	var d := tex(key, "diff")
	if d:
		m.albedo_texture = d
		m.uv1_triplanar = true
		m.uv1_world_triplanar = true
		m.uv1_scale = Vector3(uv, uv, uv)
		var n := tex(key, "nor")
		if n:
			m.normal_enabled = true
			m.normal_texture = n
			m.normal_scale = 1.0
		var r := tex(key, "rough")
		if r:
			m.roughness_texture = r
			m.roughness = 1.0
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_mat_cache[ck] = m
	return m


func paint(color: Color, metal := 0.0, rough := 0.35, clearcoat := 0.0) -> StandardMaterial3D:
	var ck := "p|%s|%s|%s|%s" % [color.to_html(), metal, rough, clearcoat]
	if _mat_cache.has(ck):
		return _mat_cache[ck]
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.metallic = metal
	m.roughness = rough
	if clearcoat > 0.0:
		m.clearcoat_enabled = true
		m.clearcoat = clearcoat
		m.clearcoat_roughness = 0.1
	_mat_cache[ck] = m
	return m


func emissive(color: Color, energy := 4.0) -> StandardMaterial3D:
	var ck := "e|%s|%s" % [color.to_html(), energy]
	if _mat_cache.has(ck):
		return _mat_cache[ck]
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.emission_enabled = true
	m.emission = color
	m.emission_energy_multiplier = energy
	_mat_cache[ck] = m
	return m


func model(key: String) -> PackedScene:
	var p = manifest.models.get(key, "")
	if p != "" and ResourceLoader.exists(p):
		return load(p)
	return null


func blocky_scene() -> PackedScene:
	if _blocky:
		return _blocky
	for p in manifest.kenney.get("blocky", []):
		if ResourceLoader.exists(p):
			_blocky = load(p)
			return _blocky
	return null


func skin_path(file: String) -> String:
	if file.begins_with("res://") or file.begins_with("user://") or file.is_absolute_path():
		return file
	return "res://assets/kenney/blocky/Textures/" + file


func load_texture(path: String) -> Texture2D:
	path = skin_path(path)
	if path.begins_with("res://"):
		return load(path) if ResourceLoader.exists(path) else null
	if FileAccess.file_exists(path):
		var img := Image.load_from_file(path)
		if img:
			img.generate_mipmaps()
			return ImageTexture.create_from_image(img)
	return null


func car_scene(name: String) -> PackedScene:
	if _car_cache.has(name):
		return _car_cache[name]
	var p := "res://assets/kenney/cars/%s.glb" % name
	var sc: PackedScene = load(p) if ResourceLoader.exists(p) else null
	_car_cache[name] = sc
	return sc


# ---------------------------------------------------------------- admin yuvaları
func _load_admin() -> void:
	if FileAccess.file_exists(ADMIN_PATH):
		var d = JSON.parse_string(FileAccess.get_file_as_string(ADMIN_PATH))
		if d is Dictionary:
			admin.merge(d, true)


func save_admin() -> void:
	DirAccess.make_dir_recursive_absolute("user://admin")
	var f := FileAccess.open(ADMIN_PATH, FileAccess.WRITE)
	f.store_string(JSON.stringify(admin, "  "))


func slot_cfg(slot: String) -> Dictionary:
	return admin.slots.get(slot, {})


func slot_default_skin(slot: String) -> String:
	return SLOTS[slot][1] if SLOTS.has(slot) else "texture-a.png"


func styled_label(text: String, size: int, color := Color.WHITE, display := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if display and font_display:
		l.add_theme_font_override("font", font_display)
	return l


func shot(name: String) -> void:
	## CI: ekran görüntüsü kaydet (--shots=/klasör)
	if shots_dir == "":
		return
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(shots_dir)
	img.save_png(shots_dir.path_join(name + ".png"))
	print("SHOT ", name)
