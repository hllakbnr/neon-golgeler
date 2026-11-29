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
	# ton = yüzeyin ortalama rengi: koyu dokulu granit bile istenen açık taş rengine çıkar
	for k in M.NAMES:
		var t: Texture2D = M.get_mat(k).albedo_texture
		var img := t.get_image()
		if img.is_compressed():
			img.decompress()
		img.resize(32, 32)
		var mean := Vector3.ZERO
		for y in 32:
			for x in 32:
				var c := img.get_pixel(x, y).srgb_to_linear()
				mean += Vector3(c.r, c.g, c.b) / 1024.0
		var want := Color(0.74, 0.71, 0.66)
		var al: Color = M.get_mat(k, want).albedo_color.srgb_to_linear()
		var got := Vector3(mean.x * al.r, mean.y * al.g, mean.z * al.b)
		var wl := want.srgb_to_linear()
		var err := (got - Vector3(wl.r, wl.g, wl.b)).length() / Vector3(wl.r, wl.g, wl.b).length()
		if err > 0.12:
			print("KALDI ton ", k, " ", got, " ≠ ", wl, " (%.2f)" % err)
			bad += 1
	print("malzeme sınamaları: %d hata" % bad)
	quit(1 if bad > 0 else 0)
