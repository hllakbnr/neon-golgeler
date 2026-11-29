extends SceneTree
## TreeKit sınamaları: godot --headless --path . -s res://tools/test_trees.gd (çıkış 0 = geçti)

var fails := 0


func check(name: String, cond: bool, info := "") -> void:
	if not cond:
		print("KALDI " + name + "  " + info)
		fails += 1


func _tris(m: Mesh) -> int:
	var n := 0
	for s in m.get_surface_count():
		var a := m.surface_get_arrays(s)
		n += (a[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3 if a[Mesh.ARRAY_INDEX] != null else (a[Mesh.ARRAY_VERTEX] as PackedVector3Array).size() / 3
	return n


func _initialize() -> void:
	await process_frame
	var kit = load("res://scripts/models/trees.gd")
	var kinds: Array = kit.KINDS
	check("10 tür", kinds.size() == 10, str(kinds))
	for k in kinds:
		for v in 3:
			for lod in 2:
				var m: Mesh = kit.mesh(k, v, lod)
				if m == null:
					check("%s/%d/%d var" % [k, v, lod], false)
					continue
				var t := _tris(m)
				var hgt := m.get_aabb().end.y
				if lod == 0:
					check("%s/%d LOD0 üçgen" % [k, v], t >= 1500 and t <= 12000, str(t))
				else:
					check("%s/%d LOD1 üçgen" % [k, v], t <= 400, str(t))
				check("%s/%d/%d boy 1 m" % [k, v, lod], hgt >= 0.95 and hgt <= 1.05, str(hgt))
				check("%s/%d/%d yerde" % [k, v, lod], m.get_aabb().position.y > -0.05, str(m.get_aabb().position.y))
	print("ağaç sınamaları: %d hata" % fails)
	quit(1 if fails > 0 else 0)
