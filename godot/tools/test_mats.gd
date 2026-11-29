extends SceneTree
## Mats sınaması: godot --headless --path . -s res://tools/test_mats.gd (çıkış 0 = geçti)


func _initialize() -> void:
	await process_frame
	var M = load("res://scripts/models/mats.gd")
	var bad := 0
	for k in M.NAMES:
		var m: StandardMaterial3D = M.get_mat(k)
		var ok: bool = m != null and m.albedo_texture != null and m.uv1_triplanar and m.uv1_world_triplanar
		if not ok:
			print("KALDI ", k)
			bad += 1
	var a: Material = M.get_mat("ahsap", Color(0.8, 0.2, 0.15))
	var b: Material = M.get_mat("ahsap", Color(0.8, 0.2, 0.15))
	if a != b:
		print("KALDI önbellek")
		bad += 1
	print("malzeme sınamaları: %d hata" % bad)
	quit(1 if bad > 0 else 0)
