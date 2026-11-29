extends SceneTree
## FrameStats sınamaları: godot --headless --path . -s res://tools/test_frame_stats.gd  (çıkış 0 = geçti)

var fails := 0


func check(name: String, cond: bool, info := "") -> void:
	print(("GEÇTİ " if cond else "KALDI ") + name + ("" if info == "" else "  " + info))
	if not cond:
		fails += 1


func _initialize() -> void:
	var a := FrameStats.new()
	for i in 100:
		a.add(1.0 / 60.0)
	a.add(0.080)
	a.add(0.080)
	var r := a.report()
	check("iki takılma sayılır", r.hitches == 2, str(r))
	check("en kötü kare 80 ms", absf(r.worst_ms - 80.0) < 0.5, str(r))
	check("ortalama FPS ~57", r.avg_fps > 55.0 and r.avg_fps < 59.0, str(r))
	var b := FrameStats.new()
	for i in 100:
		b.add(0.050)
	check("düzenli yavaşlık takılma değildir", b.report().hitches == 0, str(b.report()))
	check("boş ölçüm patlamaz", FrameStats.new().report().frames == 0)
	quit(1 if fails > 0 else 0)
