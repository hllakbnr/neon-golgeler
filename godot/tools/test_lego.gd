extends SceneTree
## godot --headless --path godot -s tools/test_lego.gd : LEGO model hattı sınaması (deneme_ev)

func _init() -> void:
	var fails := 0
	var root := Node3D.new()
	get_root().add_child(root)
	var y := Lego.place(root, "deneme_ev", Transform3D(), 200.0)
	var near := y.get_node_or_null("yakin")
	var far := y.get_node_or_null("uzak")
	fails += _ok("yakın ve uzak model yüklendi", near != null and far != null)
	if near == null or far == null:
		quit(1)
		return
	var g := _first_geo(near)
	fails += _ok("yakın görünürlük sonu 200 m", g != null and is_equal_approx(g.visibility_range_end, 200.0), str(g.visibility_range_end if g else -1))
	var gf := _first_geo(far)
	fails += _ok("uzak görünürlük başı 200 m", gf != null and is_equal_approx(gf.visibility_range_begin, 200.0))
	var a := Lego.aabb(near)
	var b := Lego.aabb(far)
	var d := (a.size - b.size).abs()
	var ok_box := d.x <= a.size.x * 0.03 + 0.02 and d.y <= a.size.y * 0.03 + 0.02 and d.z <= a.size.z * 0.03 + 0.02
	fails += _ok("yakın/uzak sınır kutuları %3 içinde", ok_box, "%s / %s" % [a.size, b.size])
	# ölçü: çatı x boyu 10 stud = 200 LDU × 0,016 × 1,1 = 3,52 m
	fails += _ok("ölçek: 10 stud = 3,52 m (±3%)", absf(a.size.x - 3.52) < 0.11, "%.2f" % a.size.x)
	var tn := Lego.triangles(near)
	var tf := Lego.triangles(far)
	fails += _ok("üçgen bütçesi (yakın ≤ 150k, uzak ≤ 8k)", tn <= 150000 and tf <= 8000, "%d / %d" % [tn, tf])
	var shapes := _count(near, "CollisionShape3D")
	fails += _ok("çarpışma kutuları var", shapes >= 6, str(shapes))
	fails += _landmark(root, "manastir", 40.0, 44.0, 60, 20)
	fails += _landmark(root, "koy_evi", 7.0, 9.0, 8, 2, 25000)
	fails += _landmark(root, "kopru", 12.0, 15.0, 8, 4, 25000)
	print("SONUÇ: %d hata" % fails)
	quit(1 if fails > 0 else 0)


func _ok(name: String, p: bool, detail := "") -> int:
	print(("TEST ✓ " if p else "TEST ✗ ") + name + ("" if detail == "" else "  (" + detail + ")"))
	return 0 if p else 1


func _first_geo(n: Node) -> GeometryInstance3D:
	if n is GeometryInstance3D:
		return n
	for c in n.get_children():
		var r := _first_geo(c)
		if r:
			return r
	return null


func _count(n: Node, cls: String) -> int:
	var k := 1 if n.is_class(cls) else 0
	for c in n.get_children():
		k += _count(c, cls)
	return k


func _landmark(root: Node3D, name: String, min_x: float, max_x: float, min_cols: int, min_lights: int, budget := 150000) -> int:
	## büyük yapı: bütçe, ölçü, çarpışma, ışık
	var f := 0
	var y := Lego.place(root, name, Transform3D(), 220.0)
	var near := y.get_node_or_null("yakin")
	var far := y.get_node_or_null("uzak")
	f += _ok(name + ": yakın+uzak yüklendi", near != null and far != null)
	if near == null or far == null:
		return f + 1
	var tn := Lego.triangles(near)
	var tf := Lego.triangles(far)
	f += _ok(name + ": üçgen bütçesi (yakın ≤ %dk, uzak ≤ 8k)" % (budget / 1000), tn <= budget and tf <= 8000, "%d / %d" % [tn, tf])
	var a := Lego.aabb(near)
	f += _ok(name + ": genişlik %.0f–%.0f m" % [min_x, max_x], a.size.x >= min_x and a.size.x <= max_x, "%.1f" % a.size.x)
	var shapes := _count(near, "CollisionShape3D")
	f += _ok(name + ": çarpışma kutuları ≥ %d" % min_cols, shapes >= min_cols, str(shapes))
	var lights := _count(near, "OmniLight3D")
	f += _ok(name + ": ışıklar ≥ %d" % min_lights, lights >= min_lights, str(lights))
	return f
