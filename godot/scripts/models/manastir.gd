extends "res://scripts/models/kit.gd"

## Dağ manastırı — LEGO parçalarıyla kurulu (tools/lego/manastir.py → assets/lego/manastir*.glb).
## Kule ve merdiven dünyanın parçası (make_world.py + stairway.gd); yerel +z kapı yönü, merdivenin geldiği tarafa bakar.
## Yerleşim (m): sekizgen (iç yarıçap ≈19,7 m), kapı z≈+19,7, avlu ortası z≈+1,4, salon kapısı z=-17,9, kule salonun üstünde.

func build() -> void:
	spawn = Vector3(0, 0.6, 6)
	add_door("manastir", "Spinjitzu Manastırı", "manastir", Vector3(0, 0.6, -17.9), 0.0)
	finalize()
	var m := Lego.place(self, "manastir", Transform3D(), 260.0)
	for l in m.find_children("*", "OmniLight3D", true, false):
		lights.append(l)
