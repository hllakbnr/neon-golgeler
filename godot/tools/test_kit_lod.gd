extends SceneTree
## kit mesh LOD sınaması: godot --headless --path . -s res://tools/test_kit_lod.gd


func _initialize() -> void:
	await process_frame
	var K = load("res://scripts/models/kit.gd")
	var sm := SphereMesh.new()
	sm.radial_segments = 64
	sm.rings = 32
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, sm.get_mesh_arrays())
	var n: int = K.lod_levels(am)
	print("kit LOD düzeyi: ", n)
	quit(0 if n >= 2 else 1)
