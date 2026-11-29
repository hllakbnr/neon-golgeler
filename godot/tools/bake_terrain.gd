extends SceneTree
## Arazinin LOD1–3 katmanlarını önceden hesaplayıp data/terrain_lods.res'e yazar (açılış 30 sn → <1 sn).
## CI: make_world.py ve içe aktarmadan sonra. Kullanım: godot --headless --path . -s res://tools/bake_terrain.gd
## World/Terrain sınıfları otomatik yüklemelere (Game) bağlı olduğundan çalışma anında yüklenir.


func _initialize() -> void:
	await process_frame
	var t0 := Time.get_ticks_msec()
	var w: Node3D = load("res://scripts/world.gd").new()
	w.call("_load_data")
	var t: Node3D = load("res://scripts/terrain.gd").new(w, null)
	var r: Resource = t.call("bake")
	var path := "res://data/terrain_lods.res"
	var err := ResourceSaver.save(r, path, ResourceSaver.FLAG_COMPRESS)
	print("ARAZİ PİŞİRME: %d hücre, %d ms, hata=%d, boyut=%.1f MB" % [(t.get("cells") as Dictionary).size(), Time.get_ticks_msec() - t0, err,
		FileAccess.get_file_as_bytes(path).size() / 1e6])
	t.free()
	w.free()
	quit(0 if err == OK else 1)
