extends SceneTree
## Bütün betikleri otomatik yüklemeler (Game, Patcher) hazırken derler; hata varsa çıkış kodu 1.
## Kullanım: godot --headless --path . -s res://tools/check_scripts.gd


func _initialize() -> void:
	await process_frame
	var bad := 0
	var files: Array[String] = []
	for d in ["res://scripts/", "res://scripts/models/", "res://tools/"]:
		for f in DirAccess.get_files_at(d):
			if f.ends_with(".gd") and f != "check_scripts.gd":
				files.append(d + f)
	for p in files:
		var s := load(p) as GDScript
		if s == null or not s.can_instantiate():
			print("BETİK HATASI: ", p)
			bad += 1
	print("betik_sayisi=%d betik_hata=%d" % [files.size(), bad])
	quit(1 if bad > 0 else 0)
