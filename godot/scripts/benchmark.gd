extends Node
class_name Benchmark
## Performans ölçümü: sabit bir kamera yolu (şehirde yürüyüş, otoyolda araba hızı, ejderha uçuşu, orman)
## boyunca kare sürelerini ölçer. Rapor: her bölüm için ort. FPS, %1 düşük, takılma; ekran kartı adı.
## CI/yerel: godot -- --olcum ; oyunda: Ayarlar → Grafik → Performans ölçümü.

signal finished(report: String)

var world: World
var cam: Camera3D


func run() -> String:
	var lines := PackedStringArray()
	lines.append("Ekran kartı: " + SettingsUI.gpu_info())
	lines.append("Çözünürlük: %s" % str(get_viewport().get_visible_rect().size))
	var segs := _segments()
	var all := FrameStats.new()
	for sg in segs:
		var st := FrameStats.new()
		var pts: Array = sg[1]
		var spd: float = sg[2]
		var hover: float = sg[3]
		var total := 0.0
		for i in pts.size() - 1:
			total += (pts[i] as Vector3).distance_to(pts[i + 1])
		var dist := 0.0
		var t := 0.0
		var dur := minf(total / spd, sg[4])
		# ısınma: bölüm başında 1 sn (yükleme ölçüme karışmasın)
		_place_cam(pts, 0.0, hover)
		for k in 60:
			await get_tree().process_frame
		while t < dur:
			var dt := get_process_delta_time()
			await get_tree().process_frame
			t += dt
			dist = t * spd
			_place_cam(pts, dist, hover)
			st.add(dt)
			all.add(dt)
		var r := st.report()
		lines.append("%s: ort %.0f FPS, %%1 düşük %.0f, en kötü %.0f ms, takılma %d" % [sg[0], r.avg_fps, r.low1_fps, r.worst_ms, r.hitches])
	var ra := all.report()
	lines.append("SONUÇ: ort %.0f FPS, %%1 düşük %.0f, takılma %d" % [ra.avg_fps, ra.low1_fps, ra.hitches])
	var rep := "\n".join(lines)
	var f := FileAccess.open("user://olcum.txt", FileAccess.WRITE)
	if f:
		f.store_string(rep)
	print(rep)
	finished.emit(rep)
	return rep


func _place_cam(pts: Array, d: float, hover: float) -> void:
	var acc := 0.0
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]
		var b: Vector3 = pts[i + 1]
		var L := a.distance_to(b)
		if acc + L >= d or i == pts.size() - 2:
			var p := a.lerp(b, clampf((d - acc) / maxf(L, 0.001), 0.0, 1.0))
			p.y = maxf(p.y, world.ground_y(p.x, p.z) + hover)
			var ahead := p + (b - a).normalized() * 30.0
			ahead.y = p.y - hover * 0.25
			cam.look_at_from_position(p, ahead, Vector3.UP)
			return
		acc += L


func _segments() -> Array:
	var road: Array = []
	for r in world.roads:
		if String(r.name).begins_with("Doğu"):
			for q in r.pts:
				road.append(Vector3(q[0], q[1] + 1.5, q[2]))
	if road.size() < 2:
		road = [Vector3(600, 2, 0), Vector3(2000, 2, 0)]
	var forest := world.vegetation.densest_point() if world.vegetation else Vector3(600, 0, -2500)
	return [
		["Şehir (yürüyüş)", [Vector3(-450, 1.7, 0.5), Vector3(450, 1.7, 0.5)], 8.0, 1.7, 15.0],
		["Otoyol (araba)", road, 25.0, 1.5, 15.0],
		["Ejderha uçuşu", [Vector3(0, 0, 0), Vector3(2600, 0, -1200), Vector3(3400, 0, -3600)], 60.0, 120.0, 20.0],
		["Orman", [forest + Vector3(-200, 0, -150), forest + Vector3(200, 0, 150)], 12.0, 6.0, 12.0],
	] + _quality_segments()


func _quality_segments() -> Array:
	## adım 3 kalite örneği: manastır merdiveni, pirinç tarlaları, Eski Şehir kanal sokağı
	var out := []
	var sp: Array = world.data.get("stair_path", [])
	if sp.size() > 40:
		var st: Array = []
		for k in range(0, 160, 4):
			st.append(Vector3(sp[k][0], sp[k][1] + 1.7, sp[k][2]))
		out.append(["Manastır merdiveni", st, 5.0, 1.7, 12.0])
	var pd: Node3D = world.models.get("pirinc")
	if pd:
		out.append(["Pirinç Tarlaları", [pd.global_position + Vector3(-40, 0, 0), Vector3(3050, 0, 2420), Vector3(3290, 0, 2550)], 15.0, 25.0, 15.0])
	var es: Node3D = world.models.get("eskisehir")
	if es:
		out.append(["Eski Şehir", [es.global_transform * Vector3(-125, 0, 15), es.global_transform * Vector3(125, 0, 15)], 5.0, 1.7, 15.0])
	return out
