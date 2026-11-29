extends Node3D
## Atölye vitrini: 10 ağaç türü tipik boylarında yan yana + 1,8 m insan ölçeği (görsel denetim).
## godot --path . --rendering-driver vulkan -s res://tools/atolye.gd -- res://tools/agac_vitrin.gd /tmp/agac

var atolye_ground := Color(0.36, 0.5, 0.26)


func build() -> void:
	var kit = load("res://scripts/models/trees.gd")
	var x := -60.0
	for k in kit.KINDS:
		var mi := MeshInstance3D.new()
		mi.mesh = kit.mesh(k, 0, 0)
		var hgt: float = kit.LOOK[k][3]
		mi.scale = Vector3.ONE * hgt
		mi.position = Vector3(x, 0, 0)
		add_child(mi)
		var lo := MeshInstance3D.new()
		lo.mesh = kit.mesh(k, 1, 1)
		lo.scale = Vector3.ONE * hgt
		lo.position = Vector3(x, 0, 18)
		add_child(lo)
		x += 13.0
	var man := MeshInstance3D.new()
	var cap := CapsuleMesh.new()
	cap.radius = 0.3
	cap.height = 1.8
	man.mesh = cap
	man.position = Vector3(-66, 0.9, 0)
	add_child(man)


func views() -> Dictionary:
	return {"agaclar_yan": [Vector3(-5, 9, -42), Vector3(-5, 9, 0), 60.0],
		"agaclar_yakin": [Vector3(-52, 3, -14), Vector3(-45, 8, 0), 60.0]}
