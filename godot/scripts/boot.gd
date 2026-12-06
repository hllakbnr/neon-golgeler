extends Node
## Açılış akışı: şehir → anahtar görseller → ana menü (arkada canlı şehir) → yükleme ekranı → oyun.
## --shots=<klasör> ile çalışırsa (CI) ekran görüntülerini kaydedip kapanır.

var world: World
var menu: MainMenu
var hud: HUD
var player: Player
var menu_cam: Camera3D
var playing := false
var _orbit := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if Game.pose_test:
		await _pose_test()
		get_tree().quit()
		return
	if OS.get_cmdline_user_args().has("--selftest"):
		Game.test_mode = true
		_self_test()
		return
	if OS.get_cmdline_user_args().has("--bolge"):
		await _bolge_test()
		get_tree().quit()
		return
	if OS.get_cmdline_user_args().has("--dunya"):
		await _world_shots()
		get_tree().quit()
		return
	if OS.get_cmdline_user_args().has("--olcum"):
		await _benchmark()
		get_tree().quit()
		return
	if OS.get_cmdline_user_args().has("--buildtest"):
		await _build_test()
		get_tree().quit()
		return
	if Updater.should_run():
		var up := Updater.new()
		add_child(up)
		up.run()
		await up.finished
	var ld := LoadingScreen.new()
	add_child(ld)
	ld.step(0.02, "Ada hazırlanıyor")
	await get_tree().process_frame
	await get_tree().process_frame
	world = BolgeWorld.new() if Game.yeni_harita() else World.new()
	world.process_mode = Node.PROCESS_MODE_PAUSABLE
	add_child(world)
	await world.build(ld.step)
	menu_cam = Camera3D.new()
	menu_cam.fov = 55
	menu_cam.far = 7000
	world.add_child(menu_cam)
	menu_cam.make_current()
	ld.step(0.8, "Anahtar görseller çekiliyor")
	await _capture_keyart()
	ld.step(1.0, "Hazır")
	await get_tree().create_timer(0.4).timeout
	ld.queue_free()
	Game.time_of_day = 18.2
	menu = MainMenu.new()
	add_child(menu)
	menu.play_pressed.connect(_start_game)
	menu.resume_pressed.connect(_resume)
	menu.map_pressed.connect(func():
		_resume()
		open_map())
	menu.settings_action.connect(_on_settings_action)
	menu.open(false)
	if Game.shots_dir != "":
		_run_shots()


func _capture_keyart() -> void:
	## anahtar görseller ayrı bir SubViewport'ta çekilir (yükleme ekranı açık kalır), diske de kaydedilir
	var M := World.MON
	var shots := BOLGE_KEYART if world is BolgeWorld else [
		[Vector3(-163, 2.2, -8), Vector3(-158, 8.0, -80), 18.0],            # Eski Çarşı fenerleri
		[Vector3(-418, 3.0, 30), Vector3(-482, 2.0, 220), 11.0],            # Sahil
		[Vector3(-560, 90, 520), Vector3(100, 40, -150), 21.5],             # gece Neokent
		[M + Vector3(70, 30, 150), M + Vector3(0, 8, -10), 8.0],            # Kasırga Manastırı
	]
	var sv := SubViewport.new()
	sv.size = Vector2i(1600, 900)
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	sv.msaa_3d = get_viewport().msaa_3d
	sv.screen_space_aa = get_viewport().screen_space_aa
	add_child(sv)
	var cam := Camera3D.new()
	cam.fov = 55
	cam.far = 2500
	sv.add_child(cam)
	cam.current = true
	DirAccess.make_dir_recursive_absolute("user://keyart")
	var k := 0
	for s in shots:
		Game.time_of_day = s[2]
		world.update_time(s[2], true)
		cam.look_at_from_position(s[0], s[1], Vector3.UP)
		for i in range(10):
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := sv.get_texture().get_image()
		if img:
			Game.keyart.append(ImageTexture.create_from_image(img))
			img.save_jpg("user://keyart/k%d.jpg" % k, 0.85)
		k += 1
	sv.queue_free()


func _process(delta: float) -> void:
	if not playing and menu_cam:
		_orbit += delta * 0.035
		if world is BolgeWorld:
			var m: Vector3 = (world as BolgeWorld).mon_pos
			var c2 := Vector3(m.x, m.y * 0.55, m.z - 120.0)
			menu_cam.look_at_from_position(c2 + Vector3(cos(_orbit) * 420, 150 + sin(_orbit * 0.7) * 20, sin(_orbit) * 420), c2, Vector3.UP)
			return
		var c := Vector3(0, 25, 0)
		menu_cam.look_at_from_position(c + Vector3(cos(_orbit) * 210, 72 + sin(_orbit * 0.7) * 14, sin(_orbit) * 210), c, Vector3.UP)


const SPAWN := Vector3(-88.5, 0.4, -36.0)
const PEDS := 130
const TRAFFIC_N := 46
var dialog: DialogBox
var wanted: Wanted
var radio: Radio


func _start_game() -> void:
	if world is BolgeWorld:
		await _start_bolge()
		return
	menu.visible = false
	var ld := LoadingScreen.new()
	add_child(ld)
	ld.step(0.05, "Kevin hazırlanıyor")
	await get_tree().process_frame
	# oyuncu: Kevin, merkezin batısındaki caddede kaldırımda
	player = Player.new()
	player.world = world
	world.add_child(player)
	player.global_position = SPAWN
	player.yaw = PI
	ld.step(0.25, "Araçlar park ediliyor")
	await get_tree().process_frame
	# park hâlindeki araçlar (yol kenarında)
	var M := World.MON
	var parked := [["sedan-sports", Vector3(-84.6, 0.5, -46.0), 0.0], ["taxi", Vector3(-84.6, 0.5, -24.0), 0.0], ["suv", Vector3(-75.4, 0.5, -12.0), PI],
		["police", Vector3(-155.4, 0.5, 30.0), 0.0], ["hatchback-sports", Vector3(84.6, 0.5, 30.0), 0.0], ["van", Vector3(-164.6, 0.5, 60.0), 0.0],
		["suv-luxury", Vector3(20.0, 0.5, 235.4), -PI * 0.5], ["sedan", Vector3(124.0, 0.5, -155.4), PI * 0.5],
		["truck", Vector3(-600.0, 0.6, -40.0), 0.0], ["sedan-sports", Vector3(-596.0, 0.6, -110.0), PI],
		["suv", Vector3(3090.0, -1.0, 3135.0), PI], ["hatchback-sports", Vector3(650.0, -1.0, 12.0), -PI * 0.5],
		["police", Vector3(-1350.0, -1.0, -1250.0), 0.0], ["suv", Vector3(6020.0, -1.0, 742.0), PI],
		["race", Vector3(155.4, 0.5, -60.0), 0.0], ["race-future", Vector3(244.6, 0.5, 60.0), PI], ["ambulance", Vector3(235.4, 0.5, -30.0), 0.0],
		["delivery", Vector3(-235.4, 0.5, -140.0), 0.0], ["garbage-truck", Vector3(-4.6, 0.5, 140.0), PI], ["firetruck", Vector3(-84.6, 0.5, 140.0), PI],
		["truck-flat", Vector3(-610.0, 0.6, -200.0), 0.0], ["tractor", Vector3(2262.0, -1.0, 4412.0), 0.0], ["sedan", Vector3(4.6, 0.5, -100.0), 0.0]]
	for p in parked:
		var c := Car.new()
		c.model = p[0]
		world.add_child(c)
		var pos: Vector3 = p[1]
		if pos.y < 0.0:
			pos.y = world.ground_y(pos.x, pos.z) + 1.2
		c.global_position = pos
		c.rotation.y = p[2]
	ld.step(0.45, "Trafik başlıyor")
	await get_tree().process_frame
	# trafik: her araç farklı bir kavşaktan başlar (üst üste doğmaz)
	var nodes := []
	for x in range(-World.GX, World.GX + 1):
		for y in range(-World.GZ, World.GZ + 1):
			if Vector3(x * World.CELL, 0, y * World.CELL).distance_to(SPAWN) > 40.0:
				nodes.append(Vector2i(x, y))
	nodes.shuffle()
	var dirs := [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
	for i in range(mini(TRAFFIC_N, nodes.size())):
		var a: Vector2i = nodes[i]
		dirs.shuffle()
		var to := a
		for d in dirs:
			var n: Vector2i = a + d
			if world.node_ok(n):
				to = n
				break
		var t := TrafficCar.new()
		t.world = world
		t.model = CarModel.TRAFFIC[i % CarModel.TRAFFIC.size()]
		t.from = a
		t.to = to
		world.add_child(t)
	ld.step(0.65, "Sokaklar doluyor")
	await get_tree().process_frame
	wanted = Wanted.new()
	wanted.player = player
	wanted.world = world
	add_child(wanted)
	radio = Radio.new()
	radio.player = player
	add_child(radio)
	# yayalar
	var yaya_slots := []
	for k in Game.SLOTS.keys():
		if String(k).begins_with("yaya"):
			yaya_slots.append(k)
	for i in range(PEDS):
		var r: Rect2 = world.blocks[(i * 7) % world.blocks.size()]
		var loop := world.sidewalk_loop(r)
		var n := Pedestrian.new()
		n.world = world
		n.slot = "polis" if i % 13 == 5 else yaya_slots[i % yaya_slots.size()]
		n.role = "police" if i % 13 == 5 else "civ"
		n.path = loop if i % 2 == 0 else [loop[0], loop[3], loop[2], loop[1]]
		n.idx = randi() % loop.size()
		world.add_child(n)
		n.global_position = loop[n.idx].lerp(loop[(n.idx + 1) % loop.size()], randf())
		if i % 12 == 11:
			ld.step(0.65 + i * 0.0018, "Sokaklar doluyor")
			await get_tree().process_frame
	ld.step(0.88, "Işıklar yakılıyor")
	hud = HUD.new()
	hud.player = player
	hud.world = world
	add_child(hud)
	dialog = DialogBox.new()
	add_child(dialog)
	Game.time_of_day = 16.5
	for i in range(20):
		await get_tree().process_frame
		ld.step(0.88 + i * 0.006, "Işıklar yakılıyor")
	ld.step(1.0, "Hazır")
	await get_tree().create_timer(0.6).timeout
	ld.queue_free()
	playing = true
	menu_cam.current = false
	player.cam.make_current()
	if Game.shots_dir == "" and not Game.test_mode:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
		var intro := Intro.new()
		intro.world = world
		intro.player = player
		add_child(intro)
		intro.finished.connect(func(): get_tree().create_timer(1.0).timeout.connect(func(): dialog.play_scene("intro")))


func _unhandled_input(e: InputEvent) -> void:
	if playing and e is InputEventKey and e.pressed and not e.is_echo() and (e as InputEventKey).keycode == KEY_F9 and not get_tree().paused:
		var br := BugReport.new()
		br.player = player
		br.world = world
		add_child(br)
		get_viewport().set_input_as_handled()
		return
	if playing and e.is_action_pressed("map") and not get_tree().paused:
		open_map()
		get_viewport().set_input_as_handled()
		return
	if playing and e.is_action_pressed("pause") and not get_tree().paused:
		_pause()
		get_viewport().set_input_as_handled()
	if playing and e is InputEventMouseButton and e.pressed and not get_tree().paused:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func open_map() -> MapScreen:
	var m := MapScreen.new()
	m.world = world
	m.player = player
	get_tree().paused = true
	Game.paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	m.closed.connect(func():
		get_tree().paused = false
		Game.paused = false
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if Game.shots_dir == "" else Input.MOUSE_MODE_VISIBLE)
	add_child(m)
	return m


func _pause() -> void:
	get_tree().paused = true
	Game.paused = true
	menu.open(true)


func _resume() -> void:
	menu.visible = false
	get_tree().paused = false
	Game.paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


# ---------------------------------------------------------------- CI ekran görüntüleri
func _pose_test() -> void:
	## hızlı animasyon denetimi: her animasyon belirli bir anda dondurulup tek karede gösterilir
	await get_tree().process_frame
	var root := Node3D.new()
	add_child(root)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.16, 0.17, 0.22)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.75, 0.75, 0.8)
	env.ambient_light_energy = 0.7
	var we := WorldEnvironment.new()
	we.environment = env
	root.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 30, 0)
	sun.shadow_enabled = true
	root.add_child(sun)
	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(60, 30)
	floor_mi.mesh = pm
	root.add_child(floor_mi)
	var cam := Camera3D.new()
	cam.fov = 40
	root.add_child(cam)
	cam.look_at_from_position(Vector3(0, 9.0, 27.0), Vector3(0, 0.6, -2.0), Vector3.UP)
	cam.make_current()
	var mf := "user://test_minifig.glb"
	_make_test_minifig(mf)
	var tests := [["kaan", "idle", 0.5], ["kaan", "walk", 0.2], ["kaan", "walk", 0.55], ["kaan", "jog", 0.2], ["kaan", "sprint", 0.2], ["kaan", "crouch_idle", 0.5],
		["kaan", "crouch_walk", 0.3], ["kaan", "punch_cross", 0.18], ["kaan", "sword_a", 0.2], ["kaan", "jump", 0.2], ["kaan", "drive", 0.3], ["kaan", "die", 2.0],
		["xbot", "idle", 0.5], ["xbot", "walk", 0.2], ["xbot", "jog", 0.2], ["xbot", "punch_cross", 0.18], ["xbot", "crouch_idle", 0.5],
		["mini", "idle", 0.5], ["mini", "walk", 0.2], ["mini", "jog", 0.2], ["mini", "punch_cross", 0.18], ["mini", "crouch_walk", 0.3]]
	Game.admin.slots["yaya1"] = {"type": "glb", "path": "res://assets/chars/human.glb"}
	Game.admin.slots["yaya2"] = {"type": "glb", "path": mf}
	var per_row := 12
	for i in tests.size():
		var t: Array = tests[i]
		var slot: String = {"kaan": "kaan", "xbot": "yaya1", "mini": "yaya2"}[t[0]]
		var v := CharacterVisual.new()
		root.add_child(v)
		v.setup(slot, Game.slot_default_skin(slot))
		var row := i / per_row
		var col := i % per_row
		v.position = Vector3((col - (per_row - 1) * 0.5) * 2.1, 0, -row * 3.2)
		v.rotation.y = 0.5
		v.play(t[1], 0.0)
		if v.anim:
			var nm := v._resolve(t[1])
			if nm != "":
				v.anim.play(nm, 0.0)
				v.anim.seek(minf(t[2], v.anim.get_animation(nm).length), true)
				v.anim.pause()
		var lbl := Label3D.new()
		lbl.text = "%s\n%s" % [t[0], t[1]]
		lbl.font_size = 40
		lbl.pixel_size = 0.006
		lbl.position = v.position + Vector3(0, 2.25, 0)
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		root.add_child(lbl)
		print("POZ ", t[0], " ", t[1], " mod=", v.mode, " çözülen=", v._resolve(t[1]), " not=", v.note)
	for k in range(6):
		await get_tree().process_frame
	await Game.shot("poz_" + str(Game.version))
	cam.look_at_from_position(Vector3(-7.5, 1.7, 6.0), Vector3(-7.5, 1.0, 0), Vector3.UP)
	for k in range(3):
		await get_tree().process_frame
	await Game.shot("poz_yakin")
	cam.look_at_from_position(Vector3(3.2, 2.0, 3.6), Vector3(3.2, 1.0, -3.2), Vector3.UP)
	for k in range(3):
		await get_tree().process_frame
	await Game.shot("poz_minifig")
	# yönetici önizlemesindeki sıra: iskeletli model oynarken tek parça modele geçiş (CI'da çökme vardı)
	var pv := CharacterVisual.new()
	root.add_child(pv)
	pv.position = Vector3(0, 0, 4)
	pv.setup("yaya1", "texture-a.png")
	pv.play("walk")
	for k in range(10):
		await get_tree().process_frame
	pv.play_once("punch_cross", 0.1)
	for k in range(10):
		await get_tree().process_frame
	print("GEÇİŞ başlıyor")
	pv.setup("yaya2", "texture-b.png")
	pv.play("walk")
	for k in range(20):
		await get_tree().process_frame
	print("GEÇİŞ tamam mod=", pv.mode)
	await Game.shot("poz_gecis")
	# yönetici paneli: oyun duraklatılmışken, alt görüntü alanında aynı sıra
	get_tree().paused = true
	var ap := AdminPanel.new()
	add_child(ap)
	for k in range(10):
		await get_tree().process_frame
	ap.list.select(3)
	ap._select("yaya1")
	for k in range(15):
		await get_tree().process_frame
	ap.preview.play_once("punch_cross", 0.1)
	for k in range(10):
		await get_tree().process_frame
	print("PANEL geçiş başlıyor")
	Game.admin.slots.erase("yaya1")
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_minifig.glb"))
	_make_test_minifig("user://test_minifig.glb")
	ap.list.select(4)
	ap._select("yaya2")
	for k in range(20):
		await get_tree().process_frame
	print("PANEL geçiş tamam mod=", ap.preview.mode)
	await Game.shot("poz_panel")


func _self_test() -> void:
	await get_tree().process_frame
	world = World.new()
	add_child(world)
	await world.build(Callable())
	menu_cam = Camera3D.new()
	world.add_child(menu_cam)
	menu = MainMenu.new()
	add_child(menu)
	await _start_game()
	var st := SelfTest.new()
	st.boot = self
	add_child(st)
	await st.run()
	get_tree().quit()


const WORLD_SHOTS := [["d01_ada", Vector3(-1500, 1300, 4500), Vector3(1800, 0, 600), 12.0], ["d02_neokent", Vector3(-900, 160, 700), Vector3(150, 40, -100), 17.5],
	["d03_teknokule", Vector3(560, 260, -60), Vector3(360, 160, -280), 13.0], ["d04_cayevi", Vector3(-428, 5, -163), Vector3(-440, 5, -200), 15.0],
	["d05_manastir", Vector3(3650, 500, 2700), Vector3(3550, 466, 2550), 9.5], ["d06_manastir_uzak", Vector3(2760, 70, 2180), Vector3(3550, 330, 2550), 17.0],
	["d05b_merdiven", Vector3(3472, 172, 2353), Vector3(3506, 167, 2377), 10.0],
	["d05c_merdiven_basi", Vector3(3262, 47, 2560), Vector3(3330, 62, 2528), 16.5],
	["d05d_pirinc", Vector3(2830, 125, 2170), Vector3(3090, 25, 2450), 10.0], ["d05e_koy", Vector3(2826, 13.8, 2301), Vector3(2890, 14.5, 2297), 10.0, "yer"],
	["q1_manastir_gunduz", Vector3(3000, 120, 2140), Vector3(3500, 300, 2530), 11.0], ["q2_manastir_gunbatimi", Vector3(3000, 120, 2140), Vector3(3500, 300, 2530), 17.4],
	["q3_manastir_gece", Vector3(3000, 120, 2140), Vector3(3500, 300, 2530), 21.5],
	["q4_pirinc_gunduz", Vector3(2830, 125, 2170), Vector3(3090, 25, 2450), 11.0], ["q5_pirinc_gunbatimi", Vector3(2830, 125, 2170), Vector3(3090, 25, 2450), 17.4],
	["q6_pirinc_gece", Vector3(2830, 125, 2170), Vector3(3090, 25, 2450), 21.5],
	["q7_eskisehir_gunduz", Vector3(-92.4, 8.0, -1539.9), Vector3(-158.5, 4.5, -1494.7), 11.0, "yer"],
	["q8_eskisehir_gunbatimi", Vector3(-92.4, 8.0, -1539.9), Vector3(-158.5, 4.5, -1494.7), 17.4, "yer"],
	["q9_eskisehir_gece", Vector3(-92.4, 8.0, -1539.9), Vector3(-158.5, 4.5, -1494.7), 21.5, "yer"],
	["q10_koy_gece", Vector3(2826, 13.8, 2301), Vector3(2890, 14.5, 2297), 21.0, "yer"],
	["d05f_kanal", Vector3(-92.4, 8.0, -1539.9), Vector3(-158.5, 4.5, -1494.7), 10.0, "yer"], ["d05g_sokak", Vector3(-120, 4.7, -1536.7), Vector3(-163.8, 6.0, -1512.5), 10.0, "yer"],
	["d07_kizilfener", Vector3(3330, 160, 3410), Vector3(3420, 104, 3530), 16.5], ["d08_cay_ciftligi", Vector3(2110, 60, 4480), Vector3(2230, 28, 4480), 10.0],
	["d09_selale", Vector3(2330, 110, 4400), Vector3(2470, 130, 4475), 11.0], ["d10_isik", Vector3(-70, 220, 3470), Vector3(-150, 152, 3380), 21.0],
	["d11_ruzgar", Vector3(1760, 30, -3040), Vector3(1700, 8, -3120), 18.0], ["d12_yilan", Vector3(3150, 90, 50), Vector3(3000, 8, -150), 14.0],
	["d13_sisli", Vector3(6450, 40, 600), Vector3(6230, 5, 770), 19.5], ["d14_bulut", Vector3(3550, 1175, -3690), Vector3(3300, 1150, -3950), 12.0],
	["d15_bulut_yerden", Vector3(2600, 380, -3000), Vector3(3300, 1000, -3950), 12.0], ["d16_col", Vector3(1800, 90, -500), Vector3(2800, 10, -200), 12.0],
	["d17_kanyon", Vector3(1500, 160, -1900), Vector3(2000, 60, -2250), 12.0], ["d18_huslar", Vector3(300, 90, -2200), Vector3(500, 40, -2500), 12.0],
	["d19_gecit", Vector3(4100, 120, 450), Vector3(4350, 75, 300), 12.0], ["d20_kopru", Vector3(-600, 26, -350), Vector3(-900, 14, -900), 19.8],
	["d21_zirveler", Vector3(2200, 300, -2600), Vector3(3200, 400, -4200), 12.0], ["d22_dogu", Vector3(5000, 150, -900), Vector3(5800, 20, -500), 12.0]]


## ayarlardan performans ölçümü: menü gizlenir, sabit uçuş ölçülür, sonuç ekranda gösterilir
func _on_settings_action(key: String) -> void:
	if key != "benchmark" or world == null:
		return
	menu.visible = false
	menu.settings_ui.visible = false
	var was_paused := get_tree().paused
	get_tree().paused = false
	var prev := get_viewport().get_camera_3d()
	menu_cam.current = true
	var b := Benchmark.new()
	b.world = world
	b.cam = menu_cam
	add_child(b)
	var rep: String = await b.run()
	b.queue_free()
	if prev:
		prev.current = true
	get_tree().paused = was_paused
	var panel := PanelContainer.new()
	panel.set_anchors_preset(Control.PRESET_CENTER)
	var lbl := Game.styled_label("PERFORMANS ÖLÇÜMÜ\n\n" + rep + "\n\n(Bu ekranın görüntüsünü gönderebilirsin. Kapatmak için Esc / bir tuş.)", 22, Color.WHITE)
	panel.add_child(lbl)
	var layer := CanvasLayer.new()
	layer.layer = 40
	layer.add_child(panel)
	add_child(layer)
	panel.position = get_viewport().get_visible_rect().size * 0.5 - Vector2(420, 220)
	while Input.is_anything_pressed():       # başlatma tuşu bırakılsın
		await get_tree().process_frame
	while not Input.is_anything_pressed():
		await get_tree().process_frame
	layer.queue_free()
	menu.visible = true
	menu.settings_ui.visible = true
	menu.settings_ui.grab()


func _benchmark() -> void:
	## performans ölçümü (CI/yerel): dünyayı kur, sabit kamera yolunu ölç, raporu yaz
	await get_tree().process_frame
	world = World.new()
	add_child(world)
	await world.build(Callable())
	menu_cam = Camera3D.new()
	menu_cam.far = 7000.0
	world.add_child(menu_cam)
	menu_cam.current = true
	playing = true
	_set_time(13.0)
	var b := Benchmark.new()
	b.world = world
	b.cam = menu_cam
	add_child(b)
	await b.run()


func _world_shots() -> void:
	## yerel/CI: yalnızca dünya manzaraları (simge yapılar) — hızlı görsel denetim
	await get_tree().process_frame
	world = World.new()
	add_child(world)
	await world.build(Callable())
	menu_cam = Camera3D.new()
	menu_cam.far = 7000.0
	world.add_child(menu_cam)
	playing = true
	var only := OS.get_environment("NG_ONLY")
	if only == "harita":
		menu = MainMenu.new()
		add_child(menu)
		await _start_game()
		await _wait(20)
		var mp := open_map()
		await _wait(10)
		await Game.shot("h1_harita")
		mp._zoom = 0.3
		mp._cam = Vector2(1800, 600)
		mp.canvas.queue_redraw()
		await _wait(4)
		await Game.shot("h2_harita_yakin")
		mp._zoom = 0.9
		mp._cam = Vector2(0, 0)
		mp.canvas.queue_redraw()
		await _wait(4)
		await Game.shot("h3_harita_sehir")
		return
	for spec in WORLD_SHOTS:
		if only != "" and not String(spec[0]).contains(only):
			continue
		_set_time(spec[3])
		var g := world.ground_y(spec[1].x, spec[1].z)
		var clear: float = 1.6 if spec.size() > 4 and String(spec[4]) == "yer" else 12.0
		_free_cam(spec[1] + Vector3(0, maxf(0.0, g + clear - spec[1].y), 0), spec[2])
		await _wait(12)
		# yakın arazi ayrıntısı (LOD0) yüklenene kadar bekle
		var n := 0
		while n < 900 and world.terrain and world.terrain.pending() > 0:
			await _wait(1)
			n += 1
		await _wait(6)
		if OS.get_environment("NG_DBG") != "":
			print("BELLEK görüntü %d MB, doku %d MB, tampon %d MB, sabit %d MB" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576,
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED) / 1048576,
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED) / 1048576, OS.get_static_memory_usage() / 1048576])
			print("ÇİZİM nesne %d, çağrı %d, üçgen %dk, gölge ışığı %d" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME),
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000,
				world.street_lights.filter(func(l): return is_instance_valid(l) and l.shadow_enabled).size()])
		await Game.shot(spec[0])


func _build_test() -> void:
	## yerel/CI hızlı deneme: dünyayı kur, oyunu başlat, birkaç saniye oynat, haritayı aç (çizim beklemez)
	await get_tree().process_frame
	var t0 := Time.get_ticks_msec()
	world = World.new()
	add_child(world)
	await world.build(Callable())
	print("DUNYA %d ms, poi %d, kapı %d, bina %d" % [Time.get_ticks_msec() - t0, world.pois.size(), world.doors.size(), world.data.city.buildings.size()])
	menu_cam = Camera3D.new()
	world.add_child(menu_cam)
	menu = MainMenu.new()
	add_child(menu)
	await _start_game()
	for k in range(120):
		await get_tree().physics_frame
	print("OYUNCU ", player.global_position, " bölge=", world.district_name(player.global_position))
	var r := world.route(player.global_position, Vector3(180, 0, -1000))
	print("ROTA nokta=", r.size())
	# dövüş / aranma / eşya kırma denemesi
	for id in Weapons.ORDER:
		player.combat.equip(id)
	player.combat.equip("katana")
	var ped: Pedestrian = null
	var bd := 1e9
	for n in get_tree().get_nodes_in_group("people"):
		var d := (n as Node3D).global_position.distance_to(player.global_position)
		if d < bd:
			bd = d
			ped = n
	if ped:
		player.global_position = ped.global_position + Vector3(1.0, 0.3, 0)
		player.visual.rotation.y = atan2(-1.0, 0.0)
		for k in range(6):
			player.combat.busy = 0.0
			player.combat._attack(k == 5)
			for j in range(45):
				await get_tree().physics_frame
		print("DOVUS yaya can=%.0f durum=%d yildiz=%d" % [ped.health, ped.state, wanted.stars])
	wanted._raise(3, player.global_position)
	for j in range(240):
		await get_tree().physics_frame
	print("POLIS yaya=%d araba=%d yildiz=%d" % [get_tree().get_nodes_in_group("police").size(), wanted.cars.size(), wanted.stars])
	var b0: Dictionary = world.breakables[0]
	var okp := world.hit_props(Vector3(b0.pos.x, b0.pos.y + 1.0, b0.pos.z), 1.0, Vector3(5, 0, 0))
	for j in range(30):
		await get_tree().physics_frame
	print("ESYA kirildi=", okp, " tur=", b0.kind, " parca=", world.breaker.debris.size())
	player.combat.take_hit(500.0, player.global_position + Vector3(1, 0, 0), true, null)
	await get_tree().create_timer(5.0).timeout
	print("YENIDEN can=%.0f konum=%s yildiz=%d" % [player.combat.health, player.global_position, wanted.stars])
	# iç mekânlar + dükkân
	for d in world.doors:
		if String(d.interior) == "atolye":
			continue
		player.global_position = (d.pos as Vector3) + Vector3(0, 0.3, 0)
		await get_tree().physics_frame
		var pr: String = world.door_prompt(player.global_position)
		var ok := world.try_door(player)
		await get_tree().create_timer(1.2).timeout
		var ins := world.interiors.current
		player.global_position = world.interiors.built[ins].counter if ins != "" else player.global_position
		await get_tree().physics_frame
		var pr2: String = world.door_prompt(player.global_position)
		if ins != "":
			world.try_door(player)
			await get_tree().process_frame
			for n in get_children():
				if n is ShopUI:
					(n as ShopUI)._buy()
					(n as ShopUI)._close()
			player.global_position = world.interiors.built[ins].door
			world.try_door(player)
			await get_tree().create_timer(1.2).timeout
		print("KAPI %s istem='%s' girdi=%s ic='%s' tezgah='%s' para=%d" % [d.interior, pr, ok, ins, pr2, Game.money])
	# telefon, radyo, kıyafet, güçler, ejderha
	player.global_position = SPAWN
	await get_tree().physics_frame
	var ph := Phone.new()
	ph.player = player
	player.phone = ph
	add_child(ph)
	for app in ["kisiler", "mesaj", "yolculuk", "banka", "radyo", "neongram", "gardirop"]:
		ph._open(app)
		await get_tree().process_frame
		ph._back()
	ph.close()
	radio.select("neonfm")
	print("RADYO istasyon=", radio.station)
	Outfits.apply(player, "ates")
	await get_tree().process_frame
	print("KIYAFET ", Game.outfit)
	player.powers._spin_start()
	for j in range(60):
		await get_tree().physics_frame
	print("KASIRGA kalan=%.1f" % player.powers.spin_t)
	player.combat.stamina = 100.0
	player.powers.elem_cd = 0.0
	player.powers._element()
	await get_tree().create_timer(1.5).timeout
	player.powers._summon()
	for j in range(120):
		await get_tree().physics_frame
	print("EJDERHA binildi=%s y=%.1f" % [player.mount != null, player.global_position.y])
	player.powers.dragon.dismiss()
	for j in range(60):
		await get_tree().physics_frame
	print("EJDERHA indi=%s" % [player.mount == null])
	var mp := open_map()
	await get_tree().process_frame
	mp.queue_free()
	print("BITTI")


func _make_test_minifig(path: String) -> bool:
	## tek yüzeyli, iskeletsiz, oyuncak figür benzeri test modeli üretip glb olarak yazar
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var parts := [[Vector3(-0.245, 0.5, 0), Vector3(0.45, 1.0, 0.5)], [Vector3(0.245, 0.5, 0), Vector3(0.45, 1.0, 0.5)],
		[Vector3(0, 1.125, 0), Vector3(0.96, 0.25, 0.5)], [Vector3(0, 1.62, 0), Vector3(0.9, 0.75, 0.45)],
		[Vector3(-0.6, 1.62, 0), Vector3(0.24, 0.7, 0.3)], [Vector3(0.6, 1.62, 0), Vector3(0.24, 0.7, 0.3)],
		[Vector3(-0.6, 1.17, 0.02), Vector3(0.2, 0.2, 0.2)], [Vector3(0.6, 1.17, 0.02), Vector3(0.2, 0.2, 0.2)],
		[Vector3(0, 2.05, 0), Vector3(0.3, 0.1, 0.3)], [Vector3(0, 2.35, 0), Vector3(0.6, 0.5, 0.6)]]
	for p in parts:
		var bm := BoxMesh.new()
		bm.size = p[1]
		st.append_from(bm, 0, Transform3D(Basis(), p[0]))
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.95, 0.8, 0.2)
	mi.material_override = mat
	var root := Node3D.new()
	root.add_child(mi)
	mi.owner = root
	var doc := GLTFDocument.new()
	var gs := GLTFState.new()
	if doc.append_from_scene(root, gs) != OK:
		root.free()
		return false
	var err := doc.write_to_filesystem(gs, path)
	root.free()
	return err == OK


func _wait(n: int) -> void:
	for i in range(n):
		await get_tree().process_frame


func _free_cam(pos: Vector3, look: Vector3) -> void:
	menu_cam.current = true
	menu_cam.look_at_from_position(pos, look, Vector3.UP)


func _player_cam() -> void:
	menu_cam.current = false
	player.cam.make_current()


func _set_time(h: float) -> void:
	Game.time_of_day = h
	world.update_time(h, true)


func _run_shots() -> void:
	await _wait(30)
	await Game.shot("01_menu")
	menu.settings_ui.visible = true
	menu.settings_ui.select_tab(3)
	await _wait(10)
	await Game.shot("02_ayarlar")
	menu.settings_ui.visible = false
	var ld := LoadingScreen.new()
	add_child(ld)
	ld.step(0.62, "Şehir blokları")
	await _wait(18)
	await Game.shot("03_yukleme")
	ld.queue_free()
	await _start_game()
	_set_time(11.0)
	await _wait(24)
	await Game.shot("04_gunduz")
	dialog.play_scene("intro")
	_set_time(18.4)
	await _wait(18)
	await Game.shot("05_gunbatimi_diyalog")
	_set_time(22.5)
	await _wait(18)
	await Game.shot("06_gece")
	# araç: sürücü koltuğunda, gündüz
	_set_time(12.5)
	var car: Car = get_tree().get_nodes_in_group("cars")[0]
	player.global_position = car.global_position + Vector3(2.2, 0, 0)
	await _wait(5)
	player._try_enter()
	await _wait(20)
	_free_cam(car.global_position + Vector3(4.2, 2.3, 5.0), car.global_position + Vector3(0, 1.0, 0))
	await _wait(10)
	await Game.shot("07_arac")
	# sürüş: 3 sn gaz, oyuncu kamerasından (FPS, kamera, araç duruşu)
	_player_cam()
	Input.action_press("move_forward")
	await _wait(18)
	Input.action_press("move_left", 0.6)
	await _wait(25)
	await Game.shot("22_surus")
	Input.action_release("move_left")
	Input.action_release("move_forward")
	await _wait(20)
	player.exit_car()
	await _wait(16)
	await Game.shot("23_inis")
	# yakın plan karakter (önden)
	player.global_position = SPAWN + Vector3(0, 0, 4)
	player.visual.rotation.y = PI
	await _wait(20)
	var pp := player.global_position
	_free_cam(pp + Vector3(0.6, 1.6, -3.4), pp + Vector3(0, 1.1, 0))
	await _wait(10)
	await Game.shot("08_karakter")
	player.visual.crouch = true
	player.visual.set_motion(0.0, true)
	await _wait(20)
	await Game.shot("24_egilme")
	player.visual.crouch = false
	# gece şehir manzaraları
	_set_time(22.0)
	_free_cam(Vector3(-118, 34, -118), Vector3(0, 12, 0))
	await _wait(18)
	await Game.shot("09_gece_merkez")
	_free_cam(Vector3(-163, 2.2, -8), Vector3(-158, 8.0, -80))
	await _wait(16)
	await Game.shot("10_eski_carsi")
	_free_cam(Vector3(-6, 2.4, -58), Vector3(-6, 6.0, 10))
	await _wait(16)
	await Game.shot("11_gece_cadde")
	_set_time(18.1)
	_free_cam(Vector3(-578, 3.0, 30), Vector3(-642, 2.0, 220))
	await _wait(18)
	await Game.shot("12_sahil_gunbatimi")
	_set_time(15.0)
	_free_cam(Vector3(175, 78, 175), Vector3(40, 15, 40))
	await _wait(16)
	await Game.shot("13_monoray")
	# ada: havadan, manastır, köprü, liman
	_free_cam(Vector3(2200, 3800, 5000), Vector3(2200, 0, 500))
	await _wait(18)
	await Game.shot("18_ada_hava")
	var M := World.MON
	_set_time(9.5)
	_free_cam(M + Vector3(70, 28, 120), M + Vector3(0, 6, 0))
	await _wait(18)
	await Game.shot("19_manastir")
	_set_time(19.8)
	_free_cam(Vector3(-600, 26, -350), Vector3(-900, 14, -900))
	await _wait(18)
	await Game.shot("20_kopru")
	_set_time(17.2)
	_free_cam(Vector3(-560, 16, 0), Vector3(-630, 2, -200))
	await _wait(18)
	await Game.shot("21_liman")
	_set_time(12.0)
	for spec in [["28_col", Vector3(1800, 90, -500), Vector3(2800, 10, -200)], ["29_gecit", Vector3(4100, 120, 450), Vector3(4350, 75, 300)],
			["30_sis", Vector3(6450, 40, 600), Vector3(6230, 5, 770)], ["31_lunapark", Vector3(90, 32, 200), Vector3(160, 12, 330)],
			["32_kanyon", Vector3(1500, 160, -1900), Vector3(2000, 60, -2250)], ["33_huslar", Vector3(300, 90, -2200), Vector3(500, 40, -2500)],
			["26_teknokule", Vector3(560, 260, -60), Vector3(360, 160, -280)], ["27_cayevi", Vector3(-428, 5, -163), Vector3(-440, 5, -200)],
			["48_kizilfener", Vector3(3330, 160, 3410), Vector3(3420, 104, 3530)], ["49_cay_ciftligi", Vector3(2110, 60, 4480), Vector3(2230, 28, 4480)],
			["50_isik", Vector3(-70, 220, 3470), Vector3(-150, 152, 3380)], ["51_ruzgar", Vector3(1760, 30, -3040), Vector3(1700, 8, -3120)],
			["52_yilan", Vector3(3150, 90, 50), Vector3(3000, 8, -150)], ["53_bulut", Vector3(3550, 1175, -3690), Vector3(3300, 1150, -3950)],
			["54_bulut_yerden", Vector3(2600, 380, -3000), Vector3(3300, 1000, -3950)], ["55_selale", Vector3(2330, 110, 4400), Vector3(2470, 130, 4475)]]:
		var g := world.ground_y(spec[1].x, spec[1].z)
		_free_cam(spec[1] + Vector3(0, maxf(0.0, g + 15.0 - spec[1].y), 0), spec[2])
		await _wait(14)
		await Game.shot(spec[0])
	var mp := open_map()
	await _wait(8)
	await Game.shot("34_harita")
	mp._zoom = 0.9
	mp._cam = Vector2(0, 0)
	mp.canvas.queue_redraw()
	await _wait(4)
	await Game.shot("35_harita_sehir")
	mp.closed.emit()
	mp.queue_free()
	await _wait(2)
	# arazi çarpışması: oyuncu tepede yürüyebiliyor mu
	_set_time(13.0)
	var tp := Vector3(60, world.terrain_h(60, -430) + 1.5, -430)
	player.global_position = tp
	player.velocity = Vector3.ZERO
	_player_cam()
	await _wait(20)
	print("ARAZI oyuncu_y=", player.global_position.y, " arazi_y=", world.terrain_h(player.global_position.x, player.global_position.z))
	await Game.shot("25_arazi")
	# dövüş: katana, yaya karşılık veriyor; aranma yıldızları; silah çarkı; etkileşim menüsü
	_set_time(18.2)
	player.global_position = Vector3(-88.5, 0.3, -52.0)
	player.yaw = PI + 0.25
	player.visual.rotation.y = 0.0
	var foe := Pedestrian.new()
	foe.world = world
	foe.slot = "yaya3"
	foe.path = world.sidewalk_loop(world.blocks[0])
	world.add_child(foe)
	foe.global_position = Vector3(-88.5, 0.18, -50.4)
	foe.brave = true
	foe.threat = player
	foe.hostile = true
	foe.state = Pedestrian.S.FIGHT
	player.combat.equip("katana")
	_player_cam()
	await _wait(12)
	player.combat.busy = 0.0
	player.combat._attack(false)
	await _wait(9)
	await Game.shot("36_dovus")
	wanted._raise(3, player.global_position)
	await _wait(40)
	await Game.shot("37_aranma")
	Input.action_press("weapon_wheel")
	player.combat._open_wheel()
	await _wait(10)
	await Game.shot("38_silah_carki")
	Input.action_release("weapon_wheel")
	await _wait(4)
	wanted.clear()
	Game.set_slowmo(1.0)
	if is_instance_valid(foe):
		foe._set_walk()
		foe.global_position = player.global_position + Vector3(1.4, 0, 0)
		var tm := TalkMenu.new()
		tm.player = player
		tm.ped = foe
		player.talk = tm
		add_child(tm)
		await _wait(8)
		await Game.shot("39_etkilesim")
		tm._close()
	# giriş sineması (ilk kare) ve eşya sekmesi
	var intro := Intro.new()
	intro.world = world
	intro.player = player
	add_child(intro)
	await _wait(8)
	await Game.shot("47_giris")
	intro._skip = true
	await _wait(12)
	player.controls = true
	_player_cam()
	# güçler: kasırga, ejderha
	player.combat.stamina = 100.0
	player.powers._spin_start()
	await _wait(16)
	await Game.shot("40_kasirga")
	player.powers._spin_end()
	await _wait(6)
	player.global_position = Vector3(-440.0, 1.0, 170.0)
	player.velocity = Vector3.ZERO
	_set_time(17.6)
	await _wait(6)
	player.powers._summon()
	await _wait(5)
	player.pitch = -0.12
	player.yaw = PI * 0.5
	for j in range(40):
		Input.action_press("move_forward")
		await get_tree().process_frame
	Input.action_release("move_forward")
	await Game.shot("41_ejderha")
	player.powers.dragon.dismiss()
	await _wait(10)
	player.global_position = SPAWN
	player.velocity = Vector3.ZERO
	await _wait(10)
	# telefon
	var ph := Phone.new()
	ph.player = player
	player.phone = ph
	add_child(ph)
	await _wait(8)
	await Game.shot("42_telefon")
	ph._open("neongram")
	await _wait(4)
	await Game.shot("43_telefon_neongram")
	ph.close()
	await _wait(8)
	# dükkân ve kulüp iç mekânları
	for d in world.doors:
		if String(d.interior) in ["restoran", "kulup", "silah"]:
			player.global_position = (d.pos as Vector3) + Vector3(0, 0.3, 0)
			await _wait(2)
			world.try_door(player)
			await _wait(14)
			var ins: String = world.interiors.current
			if ins != "":
				player.global_position = world.interiors.built[ins].counter + Vector3(0, 0, -2.5)
				player.yaw = PI
				await _wait(8)
				await Game.shot("44_ic_" + ins)
				if ins == "restoran":
					world.try_door(player)
					player.global_position = world.interiors.built[ins].counter
					world.try_door(player)
					await _wait(8)
					await Game.shot("45_dukkan_menusu")
					for n in get_children():
						if n is ShopUI:
							(n as ShopUI)._close()
				player.global_position = world.interiors.built[ins].door
				world.try_door(player)
				await _wait(14)
	# radyo çarkı (araçta)
	var car0: Car = null
	for c in get_tree().get_nodes_in_group("cars"):
		car0 = c
		break
	if car0:
		player.global_position = car0.global_position + Vector3(1.5, 0.3, 0)
		await _wait(3)
		player._try_enter()
		await _wait(10)
		Input.action_press("radio")
		radio._open_wheel()
		await _wait(10)
		await Game.shot("46_radyo_carki")
		Input.action_release("radio")
		await _wait(4)
		player.exit_car()
		await _wait(10)
	_player_cam()
	_pause()
	await _wait(10)
	var ap := AdminPanel.new()
	add_child(ap)
	await _wait(25)
	await Game.shot("14_yonetici")
	# iskeletli özel model testi (admin yuvasına geçici olarak bağla, kaydetme)
	if FileAccess.file_exists("res://assets/chars/human.glb"):
		Game.admin.slots["yaya1"] = {"type": "glb", "path": "res://assets/chars/human.glb"}
		ap.list.select(3)
		ap._select("yaya1")
		await _wait(16)
		await Game.shot("16_ozel_model_yuru")
		ap.preview.play_once("punch_cross", 0.1)
		await _wait(12)
		await Game.shot("17_ozel_model_yumruk")
		Game.admin.slots.erase("yaya1")
	# tek parça "minifig" testi poz testinde (animtest.yml) yapılıyor
	ap.queue_free()
	await _wait(5)
	await Game.shot("15_duraklat")
	get_tree().quit()


# ---------------------------------------------------------------- yeni harita: manastır bölgesi
## [kamera, bakış, saat] — Godot koordinatı: manastır kuzeyde (z−), köy güneyde (z+)
const BOLGE_KEYART := [
	[Vector3(40, 40, 300), Vector3(0, 175, -90), 9.5],          # köyden İmkânsız Yükseklikteki Dağlar ve manastır
	[Vector3(75, 168, 25), Vector3(-15, 150, -62), 17.8],       # kaya köprü, gün batımı
	[Vector3(-150, 45, 250), Vector3(-40, 20, 120), 10.5],      # pirinç terasları, merdiven girişi
	[Vector3(120, 90, 700), Vector3(40, 4, 640), 20.5],         # göl, akşam
]


func _start_bolge() -> void:
	menu.visible = false
	var ld := LoadingScreen.new()
	add_child(ld)
	ld.step(0.2, "Kevin köye iniyor")
	await get_tree().process_frame
	var bw := world as BolgeWorld
	player = Player.new()
	player.world = world
	world.add_child(player)
	player.global_position = bw.spawn_pos
	player.yaw = 0.0
	hud = HUD.new()
	hud.player = player
	hud.world = world
	add_child(hud)
	dialog = DialogBox.new()
	add_child(dialog)
	Game.time_of_day = 9.0
	for i in 10:
		await get_tree().process_frame
		ld.step(0.3 + i * 0.07, "Manastır görünüyor")
	ld.queue_free()
	playing = true
	menu_cam.current = false
	player.cam.make_current()
	if Game.shots_dir == "" and not Game.test_mode:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


## --bolge: yeni bölgeyi kur, oyuncuyu köyden merdivenle manastıra yürüt (sınama), görüntüleri kaydet.
func _bolge_test() -> void:
	Game.test_mode = true
	await get_tree().process_frame
	var t0 := Time.get_ticks_msec()
	world = BolgeWorld.new()
	add_child(world)
	await world.build(Callable())
	var bw := world as BolgeWorld
	print("BOLGE kurulum %d ms, ağaç %d, poi %d" % [Time.get_ticks_msec() - t0, bw.bolge.agac.size(), bw.pois.size()])
	menu_cam = Camera3D.new()
	menu_cam.far = 4000.0
	world.add_child(menu_cam)
	menu_cam.make_current()
	menu = MainMenu.new()
	add_child(menu)
	menu.visible = false
	await _start_bolge()
	# yürüyüş sınaması: merdiven noktalarını sırayla hedefle
	var ok := true
	var path: Array = bw.bolge.merdiven
	var tgt := 0
	var t := 0.0
	var stuck := 0.0
	var last := player.global_position
	var maxy := -1e9
	var first: Vector3 = Vector3(path[0][0], path[0][1], path[0][2])
	var second: Vector3 = Vector3(path[1][0], path[1][1], path[1][2])
	var back := Vector3(first.x - second.x, 0, first.z - second.z).normalized() * 10.0
	player.global_position = Vector3(first.x + back.x, bw.terrain_h(first.x + back.x, first.z + back.z) + 1.0, first.z + back.z)
	await _wait(10)
	if Game.shots_dir != "":
		tgt = path.size()          # çekim modunda yürüyüş atlanır (yazılımsal çizimde çok yavaş); başsız sınama yürür
		player.global_position = Vector3(path[-1][0], path[-1][1] + 1.0, path[-1][2])
	while t < 240.0 and tgt < path.size():
		var q := Vector3(path[tgt][0], path[tgt][1], path[tgt][2])
		var d := Vector3(q.x - player.global_position.x, 0, q.z - player.global_position.z)
		if d.length() < 1.5:
			tgt += 1
			continue
		player.yaw = atan2(-d.x, -d.z)
		Input.action_press("move_forward")
		await get_tree().physics_frame
		t += 1.0 / 60.0
		maxy = maxf(maxy, player.global_position.y)
		if Engine.get_physics_frames() % 60 == 0:
			if player.global_position.distance_to(last) < 0.5:
				stuck += 1.0
				if stuck > 4.0:
					print("BOLGE takıldı: ", player.global_position, " hedef ", tgt)
					ok = false
					break
			else:
				stuck = 0.0
			last = player.global_position
	Input.action_release("move_forward")
	var top: Array = path[path.size() - 1]
	print("BOLGE merdiven: hedef %d/%d, süre %.0f s, en yüksek %.1f (zirve %.1f), son %s" % [tgt, path.size(), t, maxy, top[1], player.global_position])
	if tgt < path.size():
		ok = false
	print("BOLGE yürüyüş ", "TAMAM" if ok else "HATA")
	if Game.shots_dir != "":
		var shots := BOLGE_KEYART + [
			[player.global_position + Vector3(0, 2.5, 6), player.global_position + Vector3(0, 1.5, -20), 12.0],
			[bw.spawn_pos + Vector3(0, 1.8, 8), bw.spawn_pos + Vector3(0, 1.5, -30), 11.0],
			[Vector3(10, 292, -95), Vector3(-30, 140, 40), 15.0],
			[Vector3(-80, 120, 10), Vector3(-40, 110, -20), 13.0],
		]
		# NG_KARE="x,dy,z,lx,ldy,lz,saat;..." → yalnız bu kareler (dy: araziye göre yükseklik)
		var ek := OS.get_environment("NG_KARE")
		if ek != "":
			shots = []
			for parca in ek.split(";", false):
				var f := parca.split_floats(",")
				shots.append([Vector3(f[0], bw.terrain_h(f[0], f[2]) + f[1], f[2]), Vector3(f[3], bw.terrain_h(f[3], f[5]) + f[4], f[5]), f[6]])
		playing = true
		var k := 0
		for s in shots:
			_set_time(s[2])
			_free_cam(s[0], s[1])
			await _wait(12)
			var n := 0
			while n < 600 and world.terrain.pending() > 0:
				await _wait(1)
				n += 1
			await _wait(6)
			print("CIZIM nesne %d, çağrı %d, üçgen %dk" % [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME),
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000])
			await Game.shot("b%d" % k)
			k += 1
