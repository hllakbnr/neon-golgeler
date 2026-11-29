extends Node
class_name SelfTest
## Otomatik oyun testleri (godot --headless -- --selftest): bir "bot" oyunu oynar, hataları yakalar.
## Her sınama ✓ / ✗ yazar; sonunda özet ve user://selftest.txt raporu. CI her sürümde çalıştırır.

var boot: Node
var world: World
var player: Player
var results: Array = []
var _errors := 0
var stats := FrameStats.new()


func _process(delta: float) -> void:
	stats.add(delta)
	if OS.has_environment("NG_DBG") and delta > 0.034:
		print("YAVAS %.0f ms  süreç %.1f fizik %.1f nesne %d" % [delta * 1000.0, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0,
			Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0, Performance.get_monitor(Performance.OBJECT_NODE_COUNT)])


func _ok(name: String, pass_: bool, detail := "") -> void:
	results.append([name, pass_, detail])
	print(("TEST ✓ " if pass_ else "TEST ✗ ") + name + ("" if detail == "" else "  (" + detail + ")"))


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _hold(action: String, frames: int) -> void:
	Input.action_press(action)
	await _frames(frames)
	Input.action_release(action)


func _place(p: Vector3, yaw := PI) -> void:
	if player.car:
		player.exit_car()
		await _frames(3)
	player.global_position = p
	player.velocity = Vector3.ZERO
	player.yaw = yaw
	await _frames(4)


func run() -> void:
	world = boot.world
	player = boot.player
	await _frames(30)
	var only := OS.get_environment("NG_ONLY")
	for t in ["_t_walls", "_t_peds_solid", "_t_peds_buildings", "_t_traffic", "_t_car_drive", "_t_props", "_t_spin_traffic",
			"_t_interiors", "_t_dragon", "_t_police_spawn", "_t_ui", "_t_world", "_t_sky", "_t_elevator", "_t_stairs", "_t_terrain", "_t_trees",
			"_t_monastery_stairs", "_t_paddies", "_t_old_town"]:
		if only != "" and not t.contains(only):
			continue
		await call(t)
	var fails := 0
	var lines := PackedStringArray()
	for r in results:
		if not r[1]:
			fails += 1
		lines.append(("✓ " if r[1] else "✗ ") + String(r[0]) + ("" if String(r[2]) == "" else "  (" + String(r[2]) + ")"))
	lines.append(stats.line())
	print(stats.line())
	var summary := "SONUÇ: %d sınama, %d hata" % [results.size(), fails]
	lines.append(summary)
	print(summary)
	var f := FileAccess.open("user://selftest.txt", FileAccess.WRITE)
	if f:
		f.store_string("\n".join(lines))
	if OS.has_environment("NG_ST_OUT"):
		var f2 := FileAccess.open(OS.get_environment("NG_ST_OUT"), FileAccess.WRITE)
		if f2:
			f2.store_string("\n".join(lines))


# ---------------------------------------------------------------- sınamalar
func _t_walls() -> void:
	## oyuncu bina duvarına yürür: içine girmemeli
	var inside := 0
	for k in 4:
		var c := Vector3(-120.0 + k * 80.0, 0.3, -40.0)       # blok merkezi
		var start := c + Vector3(0, 0, 36.0)                    # kaldırım (+z tarafı)
		await _place(start, 0.0)                                 # kamera +z'ye bakar → ileri = -z (binaya doğru)
		Input.action_press("move_forward")
		Input.action_press("sprint")
		for i in 90:
			await get_tree().physics_frame
			var p := player.global_position
			for bb in world.data.city.buildings:
				if absf(p.x - float(bb.c[0])) < float(bb.s[0]) * 0.5 - 0.3 and absf(p.z - float(bb.c[1])) < float(bb.s[1]) * 0.5 - 0.3:
					inside += 1
					break
		Input.action_release("move_forward")
		Input.action_release("sprint")
	_ok("Oyuncu bina duvarından geçmiyor", inside == 0, "%d kare bina içinde" % inside)


func _t_peds_solid() -> void:
	## oyuncu yayaya doğru yürür: içinden geçmemeli
	var ped: Pedestrian = null
	var bd := 1e9
	for n in get_tree().get_nodes_in_group("people"):
		var d := (n as Node3D).global_position.distance_to(player.global_position)
		if d < bd:
			bd = d
			ped = n
	if ped == null:
		_ok("Yaya katı (içinden geçilmez)", false, "yaya yok")
		return
	ped.state = Pedestrian.S.IDLE
	ped._t = 20.0
	var pp := ped.global_position
	await _place(pp + Vector3(0, 0.2, 3.0), 0.0)
	var minimum := 99.0
	Input.action_press("move_forward")
	for i in 70:
		await get_tree().physics_frame
		var d := Vector2(player.global_position.x - ped.global_position.x, player.global_position.z - ped.global_position.z).length()
		minimum = minf(minimum, d)
	Input.action_release("move_forward")
	_ok("Yaya katı (içinden geçilmez)", minimum > 0.35, "en yakın %.2f m" % minimum)


func _t_peds_buildings() -> void:
	## yayaları korkut, dövüştür, savur: hiçbiri bina içine girmemeli
	var peds: Array = get_tree().get_nodes_in_group("people")
	var k := 0
	for n in peds:
		var pd := n as Pedestrian
		if pd == null or pd._far:
			continue
		k += 1
		match k % 3:
			0:
				pd._start_flee(player)
			1:
				pd.take_hit(10.0, pd.global_position + Vector3(randf_range(-1, 1), 0, randf_range(-1, 1)), true, player, 0.0)
			2:
				pd.threat = player
				pd.state = Pedestrian.S.FIGHT
	var bad := 0
	for i in 300:
		await get_tree().physics_frame
		if i % 10 == 0:
			for n in peds:
				var pd2 := n as Pedestrian
				if pd2 and is_instance_valid(pd2) and not world.walk_ok(pd2.global_position):
					bad += 1
	if Wanted.inst:
		Wanted.inst.clear()
	_ok("Yayalar bina içine girmiyor", bad == 0, "%d ihlal" % bad)


func _cars() -> Array:
	return get_tree().get_nodes_in_group("traffic")


func _t_traffic() -> void:
	## 60 saniyelik trafik: araçlar iç içe ya da üst üste olmamalı
	var overlaps := 0
	var stacked := 0
	var worst := ""
	for i in 3600:
		await get_tree().physics_frame
		if i % 30 != 0:
			continue
		var cs := _cars()
		for a in cs.size():
			var ca := cs[a] as TrafficCar
			if ca.global_position.y > 1.2 and ca.crashed <= 0.0:
				stacked += 1
			for b in range(a + 1, cs.size()):
				var cb := cs[b] as TrafficCar
				var d := ca.global_position - cb.global_position
				if Vector2(d.x, d.z).length() < 1.6 and absf(d.y) < 1.5:
					overlaps += 1
					worst = "%s ~ %s" % [ca.global_position.snapped(Vector3.ONE * 0.1), cb.global_position.snapped(Vector3.ONE * 0.1)]
					if OS.has_environment("NG_DBG"):
						print("OVL t=%d a[%s c=%.1f v=%.1f %s>%s fr=%s] b[%s c=%.1f v=%.1f %s>%s fr=%s]" % [i, ca.name, ca.crashed, ca.speed, ca.from, ca.to, ca.freeze, cb.name, cb.crashed, cb.speed, cb.from, cb.to, cb.freeze])
	_ok("Trafik: araçlar iç içe girmiyor (60 sn)", overlaps <= 2, "%d çakışma %s" % [overlaps, worst])
	_ok("Trafik: araç üst üste binmiyor", stacked == 0, "%d" % stacked)


func _t_car_drive() -> void:
	## oyuncu arabaya biner, ileri sürer, frenler, iner (başlangıç noktasındaki park hâlindeki araç)
	await _place(Vector3(-88.5, 0.4, -36.0), PI)
	var car: Car = null
	var bd := 1e9
	for c in get_tree().get_nodes_in_group("cars"):
		var d := (c as Node3D).global_position.distance_to(player.global_position)
		if d < bd and (c as Car).model != "tractor":
			bd = d
			car = c
	if car == null:
		_ok("Araba sürüşü", false, "araba yok")
		return
	if OS.has_environment("NG_DBG"):
		print("ARABA ", car.model, " ", car.global_position, " oyuncu ", player.global_position)
	await _place(car.global_position + Vector3(1.6, 0.3, 0))
	player._try_enter()
	await _frames(10)
	var p0 := car.global_position
	await _hold("move_forward", 180)
	var moved := car.global_position.distance_to(p0)
	var spd := car.linear_velocity.length()
	await _hold("move_back", 120)
	var upright := car.global_transform.basis.y.y > 0.8
	player.exit_car()
	await _frames(10)
	_ok("Araba sürüşü: hızlanıyor", moved > 8.0, "%.1f m, %.1f m/s" % [moved, spd])
	_ok("Araba sürüşü: devrilmiyor", upright)
	_ok("Araçtan inince oyuncu yerde", absf(player.global_position.y - world.city_floor(player.global_position)) < 1.0 or player.is_on_floor())


func _t_props() -> void:
	var b0: Dictionary = world.breakables[3]
	var ok := world.hit_props(Vector3(b0.pos.x, b0.pos.y + 1.0, b0.pos.z), 1.0, Vector3(5, 0, 0))
	await _frames(60)
	_ok("Eşya kırılıyor ve fizikle düşüyor", ok and world.breaker.debris.size() > 0)


func _t_spin_traffic() -> void:
	## arabaların yanında kasırga: hiçbir araç havaya fırlamamalı
	var c := _cars()[0] as TrafficCar
	await _place(c.global_position + Vector3(2.5, 0.3, 0))
	player.combat.stamina = 100.0
	player.powers.spin_cd = 0.0
	player.powers._spin_start()
	var hidden := not player.visual.visible
	var high := 0.0
	for i in 240:
		await get_tree().physics_frame
		for n in _cars():
			high = maxf(high, (n as Node3D).global_position.y)
	_ok("Kasırgada karakter gizleniyor", hidden)
	_ok("Kasırga arabaları fırlatmıyor", high < 3.0, "en yüksek %.1f m" % high)
	await _frames(60)


func _t_interiors() -> void:
	var bad := []
	for d in world.doors:
		if String(d.interior) == "atolye":
			continue
		await _place((d.pos as Vector3) + Vector3(0, 0.3, 0))
		world.try_door(player)
		await get_tree().create_timer(1.2).timeout
		var ins: String = world.interiors.current
		if ins == "":
			bad.append(String(d.interior) + ":girmedi")
			continue
		# içeride 2 sn yürü: düşmemeli, duvardan çıkmamalı
		var b: Dictionary = world.interiors.built[ins]
		await _hold("move_forward", 120)
		var p := player.global_position
		var root: Node3D = b.root
		var lp := p - root.global_position
		var st: Dictionary = Interiors.STYLE[ins]
		if absf(lp.x) > float(st.w) * 0.5 or absf(lp.z) > float(st.d) * 0.5 or lp.y < -0.5:
			bad.append(ins + ":dışarı/düştü")
		player.global_position = b.door
		world.try_door(player)
		await get_tree().create_timer(1.2).timeout
		if world.interiors.current != "":
			bad.append(ins + ":çıkamadı")
	_ok("İç mekânlara girip çıkılıyor, içeride kalınıyor", bad.is_empty(), ", ".join(bad))


func _t_dragon() -> void:
	await _place(Vector3(-88.5, 0.4, -36.0))
	player.powers._summon()
	await _frames(30)
	await _hold("move_forward", 120)
	await _hold("jump", 60)
	var flew := player.global_position.y > 4.0
	var d := player.powers.dragon
	d.dismiss()
	for i in 240:
		await get_tree().physics_frame
		if player.mount == null:
			break
	await _frames(30)
	var g := world.city_floor(player.global_position) if world.in_city(player.global_position) else world.ground_y(player.global_position.x, player.global_position.z)
	_ok("Ejderha uçuyor", flew)
	_ok("Ejderhadan inince bulunduğun yere iniliyor", player.mount == null and absf(player.global_position.y - g) < 30.0 and player.global_position.distance_to(Vector3(-88.5, 0, -36)) > 5.0, "y=%.1f zemin=%.1f" % [player.global_position.y, g])


func _t_police_spawn() -> void:
	await _place(Vector3(-88.5, 0.4, -36.0))
	var before := {}
	for n in get_tree().get_nodes_in_group("police"):
		before[n] = true
	Wanted.inst._raise(3, player.global_position)
	var seen_spawn := 0
	for i in 300:
		await get_tree().physics_frame
		for n in get_tree().get_nodes_in_group("police"):
			if before.has(n):
				continue
			before[n] = true
			var cam := get_viewport().get_camera_3d()
			var p := (n as Node3D).global_position
			if cam and not cam.is_position_behind(p) and cam.global_position.distance_to(p) < 40.0:
				var sp := cam.unproject_position(p)
				if Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).has_point(sp) and (n as Pedestrian).spawned:
					seen_spawn += 1
	Wanted.inst.clear()
	_ok("Polis gözümüzün önünde belirmiyor", seen_spawn == 0, "%d görünür doğma" % seen_spawn)


func _t_ui() -> void:
	## arayüzler: açılıp kapanırken hata vermemeli
	var m: MapScreen = boot.open_map()
	await get_tree().process_frame
	m._pick_cat(2)
	m._focus_sel(true)
	await get_tree().process_frame
	m.closed.emit()
	m.queue_free()
	await get_tree().process_frame
	var ph := Phone.new()
	ph.player = player
	player.phone = ph
	boot.add_child(ph)
	for app in ["kisiler", "mesaj", "yolculuk", "banka", "radyo", "neongram", "gardirop"]:
		ph._open(app)
		await get_tree().process_frame
		ph._back()
	ph.close()
	Input.action_press("weapon_wheel")
	player.combat._open_wheel()
	await _frames(5)
	Input.action_release("weapon_wheel")
	await _frames(5)
	_ok("Harita, telefon, silah çarkı açılıp kapanıyor", true)
	var su := SettingsUI.new()
	boot.add_child(su)
	await get_tree().process_frame
	su.select_tab(1)
	await get_tree().process_frame
	var gpu_row := false
	for c in su.find_children("*", "", true, false):
		if (c is Label or c is Button) and String(c.text).contains("Ekran Kartı"):
			gpu_row = true
	su.queue_free()
	_ok("Ayarlarda kullanılan ekran kartı yazıyor", gpu_row)


func _ray_down(p: Vector3, dist := 60.0) -> Dictionary:
	var q := PhysicsRayQueryParameters3D.create(p, p + Vector3(0, -dist, 0))
	q.exclude = [player.get_rid()]
	return world.get_world_3d().direct_space_state.intersect_ray(q)


func _t_world() -> void:
	## yeni dünya: simge yapılar kuruldu mu, her birine inip yürünebiliyor mu, kapıların önünde zemin var mı, yollar sağlam mı
	var want := ["manastir", "kizilfener", "cay", "yilan", "ruzgar", "isik", "sis", "bulut", "tower", "cayevi"]
	var missing := []
	for id in want:
		if not world.models.has(id):
			missing.append(id)
	_ok("Simge yapıların hepsi kuruldu", missing.is_empty(), "eksik: %s" % ", ".join(missing) if not missing.is_empty() else "%d yapı" % want.size())
	# her yapının giriş noktasına in, 1 sn bekle, 1,5 sn ileri yürü: düşmemeli, takılmamalı
	var bad := []
	for id in want:
		if not world.models.has(id):
			continue
		var sp: Vector3 = world.model_spawn(id)
		var hit := _ray_down(sp + Vector3(0, 6, 0), 40.0)
		if hit.is_empty():
			bad.append("%s:zemin yok" % id)
			continue
		await _place((hit.position as Vector3) + Vector3(0, 0.6, 0), 0.0)
		await _frames(40)
		var y0 := player.global_position.y
		if y0 < (hit.position as Vector3).y - 2.0:
			bad.append("%s:düştü" % id)
			continue
		Input.action_press("move_forward")
		await _frames(90)
		Input.action_release("move_forward")
		await _frames(20)
		if player.global_position.y < y0 - 6.0:
			bad.append("%s:yürürken düştü (%.0f m)" % [id, y0 - player.global_position.y])
	_ok("Simge yapılara inilip yüründü", bad.is_empty(), ", ".join(bad))
	# kapıların önünde zemin olmalı (havada ya da su altında kapı yok)
	var floating := []
	for d in world.doors:
		var p: Vector3 = d.pos
		if p.x > 20000.0:
			continue
		var h := _ray_down(p + Vector3(0, 1.5, 0), 6.0)
		if h.is_empty():
			floating.append(String(d.id))
	_ok("Kapıların önü yürünebilir", floating.is_empty(), ", ".join(floating) if not floating.is_empty() else "%d kapı" % world.doors.size())
	# yollar: her 150 m'de bir yol yüzeyi yolun hizasında olmalı (çökük/uçan yol yok)
	var road_bad := 0
	var road_n := 0
	var worst := ""
	for r in world.roads:
		var acc := 0.0
		var last := Vector3.ZERO
		for k in r.pts.size():
			var p := Vector3(r.pts[k][0], r.pts[k][1], r.pts[k][2])
			if k > 0:
				acc += p.distance_to(last)
			last = p
			if acc < 150.0:
				continue
			acc = 0.0
			road_n += 1
			var h := _ray_down(p + Vector3(0, 8, 0), 20.0)
			if h.is_empty() or absf((h.position as Vector3).y - (p.y + 0.22)) > 1.2:
				road_bad += 1
				worst = "%s @ %s" % [r.name, p.snapped(Vector3.ONE)]
	_ok("Yollar araziyle hizalı (%d nokta)" % road_n, road_bad <= 2, "%d sorunlu %s" % [road_bad, worst])
	# Bulut Krallığı'nın ana adasının üstü sağlam zemin
	var sky := _ray_down(World.SKY + Vector3(0, 20, 30), 60.0)
	_ok("Bulut Krallığı'nda yere basılıyor", not sky.is_empty() and absf((sky.position as Vector3).y - World.SKY.y) < 3.0, "" if not sky.is_empty() else "zemin yok")
	await _place(Vector3(-88.5, 0.4, -36.0), PI)



func _t_sky() -> void:
	## ejderhayla Bulut Krallığı'na yükselip ana adaya inilebiliyor mu
	var start := Vector3(World.SKY.x - 260, 0, World.SKY.z + 320)
	start.y = world.ground_y(start.x, start.z) + 1.0
	await _place(start)
	player.powers._summon()
	await _frames(30)
	var d = player.powers.dragon
	if d == null:
		_ok("Ejderhayla Bulut Krallığı'na çıkılıyor", false, "ejderha çağrılamadı")
		return
	var y0 := player.global_position.y
	Input.action_press("jump")
	Input.action_press("sprint")
	Input.action_press("move_forward")
	await _frames(300)
	Input.action_release("move_forward")
	Input.action_release("sprint")
	Input.action_release("jump")
	var climb := (player.global_position.y - y0) / 5.0
	var need := (World.SKY.y + 20.0 - y0) / maxf(climb, 0.1)
	_ok("Ejderhayla Bulut Krallığı'na çıkılıyor", climb > 8.0 and need < 120.0, "%.0f m/sn tırmanış, ~%.0f sn" % [climb, need])
	# ana adanın üstüne getir ve in
	d.global_position = World.SKY + Vector3(0, 25, 30)
	d.vel = Vector3.ZERO
	d.speed = 0.0
	await _frames(5)
	d.dismiss()
	for i in 600:
		await get_tree().physics_frame
		if player.mount == null:
			break
	await _frames(40)
	var on := player.mount == null and absf(player.global_position.y - World.SKY.y) < 4.0
	_ok("Ejderhadan Bulut Krallığı'na iniliyor", on, "y=%.1f (ada %.0f)" % [player.global_position.y, World.SKY.y])
	await _place(Vector3(-88.5, 0.4, -36.0), PI)


func _t_elevator() -> void:
	## Tekno Kule: lobiye gir, asansörle seyir terasına çık, terastan lobiye dön ve sokağa çık
	var tower_door := {}
	for d in world.doors:
		if String(d.id) == "tower":
			tower_door = d
	if tower_door.is_empty():
		_ok("Tekno Kule asansörü", false, "kapı yok")
		return
	await _place((tower_door.pos as Vector3) + Vector3(0, 0.3, 0))
	world.try_door(player)
	await _frames(50)
	var inside: bool = world.interiors.current == "teknokule"
	world.interiors.elevator(player)
	await _frames(60)
	var top := player.global_position.y > 180.0
	await _frames(60)
	var stay := player.global_position.y > 180.0 and player.is_on_floor()
	_ok("Tekno Kule: lobi + asansörle seyir terası", inside and top and stay, "lobi=%s teras_y=%.0f" % [inside, player.global_position.y])
	await _place(Vector3(-88.5, 0.4, -36.0), PI)


func _t_stairs() -> void:
	# Manastıra yalnız merdivenle çıkılıyor: oyuncu 18 cm basamaklı 20 basamağı ileri yürüyerek çıkabilmeli.
	var base := Vector3(-2600, 500, 4000)
	var root := StaticBody3D.new()
	world.add_child(root)
	var boxes: Array = [[Vector3(0, -0.25, 1.5), Vector3(4, 0.5, 4)]]
	for i in 20:
		var h := 0.18 * (i + 1)
		boxes.append([Vector3(0, h * 0.5, -0.5 - 0.3 * i - 0.15), Vector3(3, h, 0.3)])
	boxes.append([Vector3(0, 3.6 * 0.5, -0.5 - 6.0 - 25.0), Vector3(4, 3.6, 50)])
	for b in boxes:
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = b[1]
		cs.shape = sh
		cs.position = base + (b[0] as Vector3)
		root.add_child(cs)
	if player.mount:
		player.dismount()
		await _frames(5)
	await _place(base + Vector3(0, 1.0, 1.5), 0.0)
	await _frames(20)
	Input.action_press("move_forward")
	await _frames(360)
	Input.action_release("move_forward")
	await _frames(10)
	var climbed := player.global_position.y - base.y
	var on_top := absf(player.global_position.x - base.x) < 2.0 and player.global_position.z < base.z - 6.5 and player.global_position.z > base.z - 56.0
	_ok("Merdiven çıkılıyor (20 × 18 cm)", on_top and climbed >= 3.4 and climbed < 4.2, "%.2f m yükseldi, %.1f m ilerledi" % [climbed, base.z + 1.5 - player.global_position.z])
	root.queue_free()


func _walk_path(pts: Array[Vector3], limit: int, sprint: bool) -> Dictionary:
	## oyuncuyu yol noktalarını izleyerek yürütür (ileri tuşu basılı, yön her karede sonraki noktaya)
	var k := 1
	var worst := 0.0
	var f := 0
	Input.action_press("move_forward")
	if sprint:
		Input.action_press("sprint")
	while f < limit:
		var p := player.global_position
		while k < pts.size() - 1 and Vector2(pts[k].x - p.x, pts[k].z - p.z).length() < 3.0:
			k += 1
		var t := pts[k]
		player.yaw = atan2(-(t.x - p.x), -(t.z - p.z))
		var nd := INF
		var ny := p.y
		for j in range(maxi(k - 4, 0), mini(k + 2, pts.size())):
			var dd := Vector2(pts[j].x - p.x, pts[j].z - p.z).length()
			if dd < nd:
				nd = dd
				ny = pts[j].y
		worst = minf(worst, p.y - ny)
		if k == pts.size() - 1 and Vector2(t.x - p.x, t.z - p.z).length() < 2.0:
			break
		if f % 300 == 0 and OS.get_environment("NG_DBG") != "":
			print("YOL k=%d/%d p=%s hız=%.2f" % [k, pts.size(), p, Vector2(player.velocity.x, player.velocity.z).length()])
			for ci in player.get_slide_collision_count():
				var c := player.get_slide_collision(ci)
				print("  çarpışma ", c.get_collider(), " ", (c.get_collider() as Node).get_path() if c.get_collider() is Node else "", " n=", c.get_normal(), " at ", c.get_position())
		await _frames(1)
		f += 1
	Input.action_release("move_forward")
	Input.action_release("sprint")
	return {"frames": f, "worst": worst, "end": player.global_position}


func _t_monastery_stairs() -> void:
	# Kasırga Manastırı: batı eteğinden kule çevresinde kıvrılan merdivenle zirveye yürüyerek çıkılır, inerken düşülmez
	var sp: Array = world.data.get("stair_path", [])
	if sp.size() < 2 or world.get("stairway") == null:
		_ok("Manastır merdiveni çıkılıyor", false, "merdiven yok")
		return
	if player.mount:
		player.dismount()
		await _frames(5)
	var pts: Array[Vector3] = []
	for q in sp:
		pts.append(Vector3(q[0], q[1], q[2]))
	var top: float = pts[pts.size() - 1].y
	await _place(pts[0] + Vector3(0, 1.0, 0), atan2(-(pts[2].x - pts[0].x), -(pts[2].z - pts[0].z)))
	await _frames(30)
	var up := await _walk_path(pts, 240 * 60, false)
	var e: Vector3 = up.end
	_ok("Manastır merdiveni çıkılıyor (≤ 240 sn)", e.y >= top - 3.0 and up.frames < 240 * 60 and up.worst > -4.0,
		"%.0f sn, y %.1f / %.1f, en derin %.1f m" % [up.frames / 60.0, e.y, top, up.worst])
	var down: Array[Vector3] = pts.duplicate()
	down.reverse()
	await _place(down[0] + Vector3(0, 1.0, 0), atan2(-(down[2].x - down[0].x), -(down[2].z - down[0].z)))
	await _frames(30)
	var dn := await _walk_path(down, 200 * 60, true)
	var e2: Vector3 = dn.end
	# zirvede merdivenin bittiği yerden manastırın kapısından avluya yürünür
	var mon: Node3D = world.models.get("manastir")
	if mon != null:
		var gate: Vector3 = mon.global_transform * Vector3(0, 0, 12)
		var outside: Vector3 = mon.global_transform * Vector3(0, 0, 20)
		var yard: Vector3 = mon.global_transform * Vector3(0, 0, 2)
		await _place(pts[pts.size() - 1] + Vector3(0, 1.0, 0))
		await _frames(20)
		var g := await _walk_path([pts[pts.size() - 1], outside, gate, yard], 30 * 60, false)
		var ge: Vector3 = g.end
		_ok("Merdivenin ucundan manastır avlusuna girilir", Vector2(ge.x - yard.x, ge.z - yard.z).length() < 3.0 and absf(ge.y - top) < 2.0,
			"avluya %.1f m, y %.1f" % [Vector2(ge.x - yard.x, ge.z - yard.z).length(), ge.y])
	else:
		_ok("Merdivenin ucundan manastır avlusuna girilir", false, "manastır modeli yok")
	_ok("Manastır merdiveninden iniliyor, düşülmüyor (≤ 200 sn)", absf(e2.y - pts[0].y) < 3.0 and dn.frames < 200 * 60 and dn.worst > -4.0,
		"%.0f sn, y %.1f, en derin %.1f m" % [dn.frames / 60.0, e2.y, dn.worst])


func _t_paddies() -> void:
	# Pirinç Tarlaları: su gözleri basamağın 5–30 cm üstünde; köyün iki kapısından içeri yürünüyor
	var pd = world.get("paddies")
	if pd == null:
		_ok("Pirinç tarlası suyu basamağın üstünde", false, "tarla yok")
	else:
		var cells: Array = pd.cells()
		var rng := RandomNumberGenerator.new()
		rng.seed = 7
		var bad := 0
		var note := ""
		for i in 50:
			if cells.is_empty():
				break
			var c: Vector2 = cells[rng.randi_range(0, cells.size() - 1)]
			var d: float = pd.water_y(c.x, c.y) - world.terrain_h(c.x, c.y)
			if d < 0.05 or d > 0.3:
				bad += 1
				note = "%.2f m @ %s" % [d, c]
		_ok("Pirinç tarlası suyu basamağın 5–30 cm üstünde", cells.size() >= 2000 and bad == 0, "%d göz, %d hatalı %s" % [cells.size(), bad, note])
	var v: Node3D = world.models.get("pirinc")
	if v == null:
		_ok("Pirinç köyü kapılarından girilir", false, "köy yok")
		return
	if player.mount:
		player.dismount()
		await _frames(5)
	var c0 := v.global_position
	var gates: Array = v.GATES
	var ok := 0
	var notes := PackedStringArray()
	for g in gates:
		var gw: Vector3 = v.global_transform * (g as Vector3)
		var outd := Vector3(gw.x - c0.x, 0, gw.z - c0.z).normalized()
		var start := gw + outd * 14.0
		start.y = world.terrain_h(start.x, start.z) + 1.0
		var inner := c0 + Vector3(0, gw.y - c0.y, 0)
		await _place(start, atan2(outd.x, outd.z))
		await _frames(20)
		var r := await _walk_path([start, gw, inner], 25 * 60, false)
		var e: Vector3 = r.end
		var dist := Vector2(e.x - c0.x, e.z - c0.z).length()
		if dist < 6.0:
			ok += 1
		notes.append("%.1f m" % dist)
	_ok("Pirinç köyü kapılarından girilir", gates.size() >= 2 and ok == gates.size(), ", ".join(notes))


func _t_old_town() -> void:
	# Eski Şehir: kanalın iki yanındaki sokaklar uçtan uca (sokak kapılarından geçerek) yürünür; iki köprüden karşıya geçilir
	var m: Node3D = world.models.get("eskisehir")
	if m == null:
		_ok("Eski Şehir sokağı uçtan uca yürünür", false, "model yok")
		return
	if player.mount:
		player.dismount()
		await _frames(5)
	var xf := m.global_transform
	var notes := PackedStringArray()
	var ok := 0
	var routes := [[Vector3(-142, 0, 15), Vector3(142, 0, 15)], [Vector3(142, 0, -15), Vector3(-142, 0, -15)]]
	for b in m.BRIDGES:
		routes.append([Vector3(b, 0, 15), Vector3(b, 0, -15)])
	for r in routes:
		var a: Vector3 = xf * (r[0] as Vector3)
		var b2: Vector3 = xf * (r[1] as Vector3)
		a.y = world.terrain_h(a.x, a.z) + 1.0
		var pts: Array[Vector3] = []
		for k in 21:
			pts.append(a.lerp(b2, k / 20.0))
		await _place(a, atan2(-(b2.x - a.x), -(b2.z - a.z)))
		await _frames(20)
		var res := await _walk_path(pts, 80 * 60, false)
		var e: Vector3 = res.end
		var d := Vector2(e.x - b2.x, e.z - b2.z).length()
		if d < 3.0 and e.y > m.global_position.y - 1.0:
			ok += 1
		notes.append("%.1f m" % d)
	_ok("Eski Şehir sokağı uçtan uca yürünür, köprülerden geçilir", ok == routes.size() and routes.size() >= 4, ", ".join(notes))


func _t_terrain() -> void:
	var t: Terrain = world.terrain
	if t == null:
		_ok("Arazi: yakın hücre ayrıntısı yükleniyor", false, "Terrain yok")
		return
	if player.mount:
		player.dismount()
		await _frames(5)
	# (a) oyuncunun bulunduğu hücre 3 sn içinde en ince ayrıntıyla (LOD0) yüklenir
	var p := Vector3(1200, 0, -2300)
	await _place(Vector3(p.x, world.terrain_h(p.x, p.z) + 2.0, p.z))
	var waited := 0
	while not t.lod0_loaded(t.cell_of(player.global_position)) and waited < 180:
		await _frames(1)
		waited += 1
	_ok("Arazi: yakın hücre ayrıntısı yükleniyor", t.lod0_loaded(t.cell_of(player.global_position)), "%.1f sn" % (waited / 60.0))
	# (b) ejderha hızında (60 m/sn) uçarken iş kuyruğu birikmez, bellek şişmez
	var worst_pending := 0
	for i in 1200:
		player.global_position += Vector3(1.0, 0, 0.3)
		player.global_position.y = world.terrain_h(player.global_position.x, player.global_position.z) + 40.0
		player.velocity = Vector3.ZERO
		await get_tree().process_frame
		worst_pending = maxi(worst_pending, t.pending())
	_ok("Arazi: hızlı uçuşta kuyruk birikmiyor", worst_pending <= 9 and t.lod0_count() <= 50, "kuyruk en çok %d, yüklü %d" % [worst_pending, t.lod0_count()])
	# (c) her mesafede en az bir ayrıntı katmanı görünür (boşluk yok)
	var holes := 0
	for loaded in [true, false]:
		for d in range(0, 6000, 25):
			if t.visible_lod(float(d), loaded) < 0:
				holes += 1
	_ok("Arazi: hiçbir mesafede delik yok", holes == 0, "%d delik" % holes)
	# (d) ince katmanın tepe noktaları çarpışma yüksekliğiyle aynı
	var bad := 0
	var rng2 := RandomNumberGenerator.new()
	rng2.seed = 7
	for i in 100:
		var c: Vector2i = t.cell_of(player.global_position)
		var v: Vector3 = t.lod0_vertex(c, rng2.randi_range(0, 4000))
		if absf(v.y - world.terrain_h(v.x, v.z)) > 0.01:
			bad += 1
	_ok("Arazi: görünen yüzey = çarpışma yüzeyi", bad == 0, "%d uyumsuz nokta" % bad)
	var tm := t.mat as ShaderMaterial
	var arr = tm.get_shader_parameter("alb") if tm else null
	var w0 = tm.get_shader_parameter("w0") if tm else null
	_ok("Arazi: 12 gerçek zemin dokusu + zemin türü haritası", tm != null and arr is Texture2DArray and (arr as Texture2DArray).get_layers() == 12 and w0 is Texture2D,
		"katman %d" % ((arr as Texture2DArray).get_layers() if arr is Texture2DArray else 0))


func _t_trees() -> void:
	var v: Vegetation = world.vegetation
	if v == null:
		_ok("Ağaçlar: yakındaki gövdelere çarpılıyor", false, "Vegetation yok")
		return
	if player.mount:
		player.dismount()
		await _frames(5)
	# en sık hücredeki bir ağacın yanı
	var p := v.densest_point() + Vector3(3, 0, 2)
	await _place(Vector3(p.x, world.terrain_h(p.x, p.z) + 2.0, p.z))
	for i in 120:
		await get_tree().process_frame
	var near: Array = v.trees_near(player.global_position, 30.0)
	var missing := 0
	for t in near:
		if not v.has_collider(t):
			missing += 1
	_ok("Ağaçlar: yakındaki gövdelere çarpılıyor", near.size() > 0 and missing == 0, "%d ağaç, %d çarpışmasız" % [near.size(), missing])
	for i in 1200:
		player.global_position += Vector3(1.0, 0, 0.3)
		player.global_position.y = world.terrain_h(player.global_position.x, player.global_position.z) + 40.0
		player.velocity = Vector3.ZERO
		await get_tree().process_frame
	_ok("Ağaçlar: hızlı uçuşta yük birikmiyor", v.collider_cells() <= 12 and v.live_groups() <= 600, "çarpışmalı hücre %d, canlı grup %d" % [v.collider_cells(), v.live_groups()])
