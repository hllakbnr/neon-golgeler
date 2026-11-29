extends SceneTree
## pck.py ile yazılmış bir paketi motorun gerçekten yükleyebildiğini sınar (tools/test_pck.py çağırır).


func _initialize() -> void:
	var path: String = OS.get_cmdline_user_args()[0]
	var ok := ProjectSettings.load_resource_pack(path)
	var txt := FileAccess.get_file_as_string("res://_pcktest/merhaba.txt") if ok else ""
	print("PCK_OKUNDU=", txt)
	quit()
