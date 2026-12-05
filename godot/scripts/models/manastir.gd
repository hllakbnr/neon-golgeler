extends "res://scripts/models/kit.gd"

## Dağ manastırı — LEGO parçalarıyla kurulu (tools/lego/manastir.py → assets/lego/manastir*.glb).
## Kule ve merdiven dünyanın parçası (make_world.py + stairway.gd); yerel +z kapı yönü, merdivenin geldiği tarafa bakar.
## Yerleşim (m): ön duvar ve kapı z=+12, avlu z≈+2, salon kapısı z=-10.2, salon z=-14, yan kanatlar x=±18, kule salonun ortasında.

func build() -> void:
	spawn = Vector3(0, 0.6, 6)
	add_door("manastir", "Kasırga Manastırı", "manastir", Vector3(0, 0.5, -10.2), 0.0)
	finalize()
	var m := Lego.place(self, "manastir", Transform3D(), 260.0)
	for l in m.find_children("*", "OmniLight3D", true, false):
		lights.append(l)
