extends RefCounted
class_name FrameStats
## Kare süresi ölçümü: ortalama FPS, en kötü kare, %1 düşük FPS ve takılma sayısı.
## Takılma = ortancanın 2,5 katından ve 33 ms'den uzun kare (düzenli yavaşlık takılma sayılmaz).

var _dts := PackedFloat32Array()


func add(dt: float) -> void:
	_dts.append(dt)


func report() -> Dictionary:
	var n := _dts.size()
	if n == 0:
		return {"frames": 0, "avg_fps": 0.0, "worst_ms": 0.0, "low1_fps": 0.0, "hitches": 0, "limit_ms": 0.0}
	var sorted := _dts.duplicate()
	sorted.sort()
	var total := 0.0
	for d in _dts:
		total += d
	var median := sorted[n / 2]
	var limit := maxf(0.0333, median * 2.5)
	var hitches := 0
	for d in _dts:
		if d > limit:
			hitches += 1
	var worst1 := sorted.slice(n - maxi(1, n / 100))
	var w1 := 0.0
	for d in worst1:
		w1 += d
	return {"frames": n, "avg_fps": n / total, "worst_ms": sorted[n - 1] * 1000.0,
		"low1_fps": worst1.size() / w1, "hitches": hitches, "limit_ms": limit * 1000.0}


func line() -> String:
	var r := report()
	return "TAKILMA: %d kare (eşik %.0f ms), en kötü %.0f ms, ort FPS %.1f, %%1 düşük %.1f" % [r.hitches, r.limit_ms, r.worst_ms, r.avg_fps, r.low1_fps]
