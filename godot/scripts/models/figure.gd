extends RefCounted
class_name Figure
## Oyuncak tuğla figürü (özgün model): kafa, saç, gövde, iki kol, iki el, kalça, iki bacak — her biri ayrı, adlı parça.
## Parça adları CharacterVisual'ın tanıdığı adlar (head, torso, arm_R, arm_L, hand_R, hand_L, hips, leg_R, leg_L, hair).
## Ölçüler milimetre (gerçek figür oranları), sonra SCALE ile oyun boyuna (~1,85 m) çevrilir. Ön yüz +z, sağ kol -x.

const SCALE := 0.044
const PLASTIC_ROUGH := 0.3

## görünüm: renkler + gövde baskısı + yüz + saç
var skin := Color(0.97, 0.80, 0.64)
var shirt := Color(0.07, 0.07, 0.08)
var jacket := Color(0.44, 0.45, 0.47)
var sleeve := Color(0.44, 0.45, 0.47)
var pants := Color(0.11, 0.17, 0.33)
var hair_col := Color(0.05, 0.045, 0.045)
var seed := 7


func build() -> Node3D:
	var root := Node3D.new()
	root.name = "Figur"
	var body := Node3D.new()
	body.name = "govde"
	body.scale = Vector3.ONE * SCALE
	root.add_child(body)
	var pl := func(c: Color, rough := PLASTIC_ROUGH) -> StandardMaterial3D:
		var m := StandardMaterial3D.new()
		m.albedo_color = c
		m.roughness = rough
		m.metallic_specular = 0.6
		m.clearcoat_enabled = true
		m.clearcoat = 0.25
		m.clearcoat_roughness = 0.35
		return m
	_add(body, "leg_R", _leg(-1.0), pl.call(pants))
	_add(body, "leg_L", _leg(1.0), pl.call(pants))
	_add(body, "hips", _hips(), pl.call(pants))
	var tm := pl.call(Color.WHITE) as StandardMaterial3D
	tm.albedo_texture = ImageTexture.create_from_image(_torso_print())
	_add(body, "torso", _torso(), tm)
	_add(body, "arm_R", _arm(-1.0), pl.call(sleeve))
	_add(body, "arm_L", _arm(1.0), pl.call(sleeve))
	_add(body, "hand_R", _hand(-1.0), pl.call(skin))
	_add(body, "hand_L", _hand(1.0), pl.call(skin))
	var hm := pl.call(Color.WHITE) as StandardMaterial3D
	hm.albedo_texture = ImageTexture.create_from_image(_face())
	_add(body, "head", _head(), hm)
	_add(body, "hair", _hair(), pl.call(hair_col, 0.38))
	return root


func _add(parent: Node3D, n: String, mesh: Mesh, mat: Material) -> void:
	var mi := MeshInstance3D.new()
	mi.name = n
	mi.mesh = mesh
	mi.material_override = mat
	parent.add_child(mi)


# ------------------------------------------------------------------ yardımcılar
static func _rbox(st: SurfaceTool, c: Vector3, size: Vector3, r: float, xf := Transform3D.IDENTITY) -> void:
	## köşeleri yuvarlatılmış kutu (yüzleri ayrı, kenarlar r yarıçaplı)
	# üç çekirdek kutu (her biri bir eksende tam boy) + köşe küreleri + kenar silindirleri = yuvarlatılmış kutu
	for ax in 3:
		var bx := BoxMesh.new()
		var sz := size - Vector3.ONE * r * 2.0
		sz[ax] = size[ax]
		bx.size = sz
		st.append_from(bx, 0, xf * Transform3D(Basis(), c))
	# kenar yuvarlatma: küre köşeleri yerine ince bir sarım yeterli — figür kenarları zaten küçük
	var sph := SphereMesh.new()
	sph.radius = r
	sph.height = r * 2.0
	sph.radial_segments = 8
	sph.rings = 4
	var half := size * 0.5 - Vector3.ONE * r
	for sx in [-1.0, 1.0]:
		for sy in [-1.0, 1.0]:
			for sz in [-1.0, 1.0]:
				st.append_from(sph, 0, xf * Transform3D(Basis(), c + Vector3(sx * half.x, sy * half.y, sz * half.z)))
	for ax in 3:
		for s1 in [-1.0, 1.0]:
			for s2 in [-1.0, 1.0]:
				var cy := CylinderMesh.new()
				cy.top_radius = r
				cy.bottom_radius = r
				cy.radial_segments = 8
				cy.rings = 1
				cy.cap_top = false
				cy.cap_bottom = false
				var p := c
				var bas := Basis()
				if ax == 0:
					cy.height = half.x * 2.0
					bas = Basis(Vector3.FORWARD, PI * 0.5)
					p += Vector3(0, s1 * half.y, s2 * half.z)
				elif ax == 1:
					cy.height = half.y * 2.0
					p += Vector3(s1 * half.x, 0, s2 * half.z)
				else:
					cy.height = half.z * 2.0
					bas = Basis(Vector3.RIGHT, PI * 0.5)
					p += Vector3(s1 * half.x, s2 * half.y, 0)
				st.append_from(cy, 0, xf * Transform3D(bas, p))


static func _tube(st: SurfaceTool, path: Array, radii: Array, seg := 16) -> void:
	## yol boyunca yuvarlak boru (uçlarda yarım küre kapak)
	var n := path.size()
	var frames := []
	var up := Vector3.UP
	for i in n:
		var t: Vector3
		if i == 0:
			t = (path[1] - path[0]).normalized()
		elif i == n - 1:
			t = (path[n - 1] - path[n - 2]).normalized()
		else:
			t = (path[i + 1] - path[i - 1]).normalized()
		var side := t.cross(up)
		if side.length() < 0.1:
			side = t.cross(Vector3.FORWARD)
		side = side.normalized()
		var up2 := side.cross(t).normalized()
		frames.append([side, up2])
	for i in n - 1:
		for k in seg:
			var a0 := TAU * k / seg
			var a1 := TAU * (k + 1) / seg
			var q := []
			for e in [[i, a0], [i + 1, a0], [i + 1, a1], [i, a1]]:
				var f: Array = frames[e[0]]
				var d: Vector3 = (f[0] as Vector3) * cos(e[1]) + (f[1] as Vector3) * sin(e[1])
				q.append([path[e[0]] + d * float(radii[e[0]]), d])
			for idx in [0, 2, 1, 0, 3, 2]:
				st.set_normal(q[idx][1])
				st.set_uv(Vector2(0.99, 0.01))
				st.add_vertex(q[idx][0])
	for e in [0, n - 1]:
		_ball(st, path[e], float(radii[e]), seg, 6)


static func _ball(st: SurfaceTool, c: Vector3, r: float, seg: int, rings: int) -> void:
	## elle küre (SurfaceTool'a dizinsiz eklenir; append_from ile karıştırınca köşeler bozuluyordu)
	for i in rings:
		for k in seg:
			var q := []
			for t in [[i, k], [i + 1, k], [i + 1, k + 1], [i, k + 1]]:
				var th: float = PI * float(t[0]) / rings - PI * 0.5
				var a: float = TAU * float(t[1]) / seg
				var d := Vector3(cos(th) * cos(a), sin(th), cos(th) * sin(a))
				q.append([c + d * r, d])
			for idx in [0, 1, 2, 0, 2, 3]:
				st.set_normal(q[idx][1])
				st.set_uv(Vector2(0.99, 0.01))
				st.add_vertex(q[idx][0])


# ------------------------------------------------------------------ parçalar (mm)
func _leg(sx: float) -> ArrayMesh:
	## bacak: kalçaya dönen yuvarlak üst, düz ön yüz, öne taşan ayak
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var x := sx * 3.95
	_rbox(st, Vector3(x, 6.6, -0.2), Vector3(7.6, 9.2, 5.8), 0.5)            # baldır
	_rbox(st, Vector3(x, 1.6, 0.6), Vector3(7.6, 3.2, 7.6), 0.45)            # ayak
	var cy := CylinderMesh.new()                                               # kalça mafsalı
	cy.top_radius = 2.9
	cy.bottom_radius = 2.9
	cy.height = 7.6
	cy.radial_segments = 20
	st.append_from(cy, 0, Transform3D(Basis(Vector3.FORWARD, PI * 0.5), Vector3(x, 11.0, -0.2)))
	st.generate_tangents()
	return st.commit()


func _hips() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_rbox(st, Vector3(0, 13.2, -0.2), Vector3(15.6, 2.6, 6.2), 0.5)
	_rbox(st, Vector3(0, 11.4, -0.2), Vector3(1.6, 2.4, 5.4), 0.4)             # ortadaki ayırıcı
	st.generate_tangents()
	return st.commit()


func _torso() -> ArrayMesh:
	## yamuk gövde: alt 15.6, üst 11.8 genişlik; ön/arka yüzler baskı dokusunun iki yarısına eşlenir
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var y0 := 14.4
	var y1 := 26.4
	var d := 3.9
	var B := [Vector3(-7.8, y0, d), Vector3(7.8, y0, d), Vector3(5.9, y1, d), Vector3(-5.9, y1, d)]
	var front := [B[0], B[1], B[2], B[3]]
	var back := []
	for v in front:
		back.append(Vector3(v.x, v.y, -d))
	# ön (doku sol yarısı: u 0..0.5) — sol-alt köşe figürün sağ eli tarafı (-x) değil, izleyicinin solu
	_face_quad(st, front, Vector3.BACK, [Vector2(0.0, 1.0), Vector2(0.5, 1.0), Vector2(0.5 - 0.0625, 0.0), Vector2(0.0625, 0.0)], false)
	_face_quad(st, [back[1], back[0], back[3], back[2]], Vector3.FORWARD, [Vector2(0.5, 1.0), Vector2(1.0, 1.0), Vector2(1.0 - 0.0625, 0.0), Vector2(0.5625, 0.0)], false)
	# yanlar, üst, alt: ceket rengi bölgesi (dokunun sağ üst köşesi)
	var g := Vector2(0.97, 0.03)
	for s in [[front[1], back[1], back[2], front[2]], [back[0], front[0], front[3], back[3]], [front[3], front[2], back[2], back[3]], [back[0], back[1], front[1], front[0]]]:
		var n: Vector3 = ((s[1] - s[0]) as Vector3).cross(s[3] - s[0]).normalized()
		_face_quad(st, s, -n, [g, g, g, g], false)
	# boyun
	var cy := CylinderMesh.new()
	cy.top_radius = 3.1
	cy.bottom_radius = 3.1
	cy.height = 1.8
	cy.radial_segments = 20
	var nst := SurfaceTool.new()
	nst.create_from(cy, 0)
	var arr := nst.commit_to_arrays()
	var vs: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var ns: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	for k in arr[Mesh.ARRAY_INDEX]:
		st.set_normal(ns[k])
		st.set_uv(Vector2(0.99, 0.01))
		st.add_vertex(vs[k] + Vector3(0, y1 + 0.9, 0))
	st.generate_tangents()
	return st.commit()


static func _face_quad(st: SurfaceTool, q: Array, n: Vector3, uv: Array, _flip: bool) -> void:
	for k in [0, 2, 1, 0, 3, 2]:
		st.set_normal(n)
		st.set_uv(uv[k])
		st.add_vertex(q[k])


func _arm(sx: float) -> ArrayMesh:
	## omuzdan inen, dirsekte öne kıvrılan kol
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := [Vector3(sx * 7.0, 24.6, 0.0), Vector3(sx * 8.4, 22.0, 0.1), Vector3(sx * 9.3, 19.3, 0.5), Vector3(sx * 9.6, 17.6, 1.8),
		Vector3(sx * 9.7, 16.9, 3.4)]
	_tube(st, p, [2.75, 2.7, 2.6, 2.45, 2.3], 18)
	st.generate_tangents()
	return st.commit()


func _hand(sx: float) -> ArrayMesh:
	## C biçimli el: bilekten çıkan kısa sap + açıklığı içeri bakan halka
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wrist := Vector3(sx * 9.6, 16.5, 4.0)
	var c := wrist + Vector3(0, -2.0, 0.5)
	_tube(st, [wrist + Vector3(0, 0.8, -0.6), wrist], [1.5, 1.5], 12)
	var ring := []
	var radii := []
	var gap_dir := -sx                                                         # açıklık gövdeye doğru
	for k in 15:
		var a := lerpf(0.55, TAU - 0.55, k / 14.0)
		var v := Vector3(cos(a) * gap_dir, sin(a), 0) * 1.75
		ring.append(c + Vector3(v.x, v.y, v.z * 0.0))
		radii.append(0.95)
	_tube(st, ring, radii, 12)
	st.generate_tangents()
	return st.commit()


func _head() -> ArrayMesh:
	## silindir kafa (yuvarlatılmış kenarlar); yüz dokusu silindirin çevresine sarılır, ön +z
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var r := 4.9
	var y0 := 26.7
	var y1 := 36.1
	var e := 1.1
	var seg := 40
	# profil: (yarıçap, y, v) — alt kenar yuvarlak, düz gövde, üst kenar yuvarlak
	var prof := []
	for k in 5:
		var a := lerpf(-PI * 0.5, 0.0, k / 4.0)
		prof.append([r - e + cos(a) * e, y0 + e + sin(a) * e])
	for k in 5:
		var a := lerpf(0.0, PI * 0.5, k / 4.0)
		prof.append([r - e + cos(a) * e, y1 - e + sin(a) * e])
	prof.push_front([0.0, y0])
	prof.append([0.0, y1])
	for i in prof.size() - 1:
		for k in seg:
			var q := []
			for t in [[i, k], [i + 1, k], [i + 1, k + 1], [i, k + 1]]:
				var a: float = TAU * float(t[1]) / seg
				var pr: Array = prof[t[0]]
				var pos := Vector3(sin(a) * pr[0], pr[1], cos(a) * pr[0])
				var vv: float = clampf(1.0 - (float(pr[1]) - y0) / (y1 - y0), 0.0, 1.0)
				var nrm := Vector3(sin(a), 0, cos(a)) if (float(pr[0]) >= r - e + 0.01) else (pos - Vector3(sin(a) * (r - e), (y0 + e) if pr[1] < (y0 + y1) * 0.5 else (y1 - e), cos(a) * (r - e))).normalized()
				q.append([pos, nrm, Vector2(float(t[1]) / seg, vv)])
			for idx in [0, 1, 2, 0, 2, 3]:
				st.set_normal(q[idx][1])
				st.set_uv(q[idx][2])
				st.add_vertex(q[idx][0])
	st.generate_tangents()
	return st.commit()


func _hair() -> ArrayMesh:
	## diken diken saç: kafayı saran başlık + yukarı/arkaya taranmış sivri tutamlar, önde sağa yatan perçem
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var c := Vector3(0, 34.6, -0.4)
	var R := Vector3(5.75, 4.9, 5.9)
	# başlık: alnı açık bırakan, arkada enseye inen yarım kabuk
	var seg := 36
	var rings := 14
	for i in rings:
		for k in seg:
			var q := []
			var keep := true
			for t in [[i, k], [i + 1, k], [i + 1, k + 1], [i, k + 1]]:
				var th := PI * 0.5 * (1.0 - float(t[0]) / rings) * 1.55 - 0.25      # tepe → aşağı
				var a: float = TAU * float(t[1]) / seg
				var dir := Vector3(sin(a) * cos(th), sin(th), cos(a) * cos(th))
				var front := cos(a)                                                    # +1 alın
				var low := lerpf(0.18, -0.55, (1.0 - front) * 0.5)                    # saç çizgisi: önde yüksek, arkada aşağıda
				if dir.y < low:
					keep = false
				q.append([c + dir * R, dir])
			if not keep:
				continue
			for idx in [0, 2, 1, 0, 3, 2]:
				st.set_normal(q[idx][1])
				st.set_uv(Vector2(0.99, 0.01))
				st.add_vertex(q[idx][0])
	# tutamlar: tepede yukarı-geriye dikilen kalın sivri tutamlar, önde yukarı kalkıp sağa yatan perçem
	for s in 34:
		var th := rng.randf_range(0.35, 1.45)
		var a := rng.randf_range(-PI, PI)
		var dir := Vector3(sin(a) * cos(th), sin(th), cos(a) * cos(th))
		var front := cos(a)
		if dir.y < lerpf(0.4, -0.2, (1.0 - front) * 0.5):
			continue
		var base := c + dir * R * 0.86
		var grow := (dir * 0.55 + Vector3(0.12, 1.0, -0.42)).normalized()
		var L := rng.randf_range(3.0, 5.2)
		var w := rng.randf_range(1.7, 2.6)
		if front > 0.5:                                                           # perçem
			grow = (Vector3(0.35, 1.0, 0.5) + dir * 0.3).normalized()
			L *= 1.2
		var bend := Vector3(rng.randf_range(-0.25, 0.45), -0.15, -0.55)
		var pts := [base, base + grow * L * 0.4, base + (grow + bend * 0.45).normalized() * L * 0.78, base + (grow + bend).normalized() * L]
		_tube(st, pts, [w, w * 0.78, w * 0.42, 0.14], 10)
	st.generate_tangents()
	return st.commit()


# ------------------------------------------------------------------ baskılar
func _torso_print() -> Image:
	## 1024 × 512: sol yarı ön, sağ yarı arka. Ön: siyah tişört, önü açık gri ceket, kapüşon, ipler, cepler.
	var W := 1024
	var H := 512
	var img := Image.create(W, H, false, Image.FORMAT_RGBA8)
	img.fill(jacket)
	var dark := jacket.darkened(0.45)
	var lite := jacket.lightened(0.25)
	var line := func(x0: float, y0: float, x1: float, y1: float, c: Color, t: float) -> void:
		var n := int(maxf(absf(x1 - x0), absf(y1 - y0)))
		for i in n + 1:
			var f := float(i) / maxi(n, 1)
			var px := lerpf(x0, x1, f)
			var py := lerpf(y0, y1, f)
			for dx in range(-int(t), int(t) + 1):
				for dy in range(-int(t), int(t) + 1):
					if dx * dx + dy * dy <= t * t:
						var xx := int(px) + dx
						var yy := int(py) + dy
						if xx >= 0 and yy >= 0 and xx < W and yy < H:
							img.set_pixel(xx, yy, c)
	# ön: tişört (üstte dar, altta geniş açıklık)
	for y in H:
		var f := float(y) / H
		var half := lerpf(52.0, 86.0, f)
		for x in range(int(256 - half), int(256 + half)):
			img.set_pixel(x, y, shirt)
	# ceket ön kenarları (koyu çizgi) ve kapüşon
	line.call(256 - 52, 40, 256 - 86, H - 1, dark, 3.0)
	line.call(256 + 52, 40, 256 + 86, H - 1, dark, 3.0)
	for k in 60:
		var a := lerpf(PI * 0.05, PI * 0.95, k / 59.0)
		var px := 256 + cos(a) * 120.0
		var py := 34 + sin(a) * 34.0
		line.call(px, py, px, py, dark, 3.0)
	# kapüşon kıvrımları
	line.call(130, 20, 175, 85, dark, 2.0)
	line.call(382, 20, 337, 85, dark, 2.0)
	# ipler (açık gri, uçlu)
	for sx in [-1.0, 1.0]:
		var x0: float = 256.0 + float(sx) * 60.0
		line.call(x0, 58, x0 + sx * 6.0, 220, lite, 2.5)
		line.call(x0 + sx * 6.0, 220, x0 + sx * 6.0, 236, lite.lightened(0.3), 4.0)
	# cepler
	for sx in [-1.0, 1.0]:
		var cx: float = 256.0 + float(sx) * 150.0
		for k in 30:
			var a := lerpf(0.0, PI * 0.9, k / 29.0)
			line.call(cx - sx * cos(a) * 40.0, 360 + sin(a) * 30.0, cx - sx * cos(a) * 40.0, 360 + sin(a) * 30.0, dark, 2.0)
	# etek bandı
	for y in range(H - 26, H):
		for x in 512:
			if img.get_pixel(x, y) != shirt:
				img.set_pixel(x, y, jacket.darkened(0.12))
	# arka: kapüşonun arkası
	for k in 80:
		var a := lerpf(0.0, PI, k / 79.0)
		var px := 768 + cos(a) * 130.0
		var py := 10 + sin(a) * 120.0
		line.call(px, py, px, py, dark, 3.0)
	for y in range(H - 26, H):
		for x in range(512, W):
			img.set_pixel(x, y, jacket.darkened(0.12))
	img.generate_mipmaps()
	return img


func _face() -> Image:
	## 1024 × 512 silindir dokusu; yüz u = 0 çevresinde (kafanın ön +z yüzü), v aşağı doğru
	var W := 1024
	var H := 512
	var img := Image.create(W, H, false, Image.FORMAT_RGBA8)
	img.fill(skin)
	var ink := Color(0.05, 0.04, 0.04)
	var dot := func(cx: float, cy: float, rx: float, ry: float, c: Color) -> void:
		for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
			for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
				var dx := (x - cx) / rx
				var dy := (y - cy) / ry
				if dx * dx + dy * dy <= 1.0:
					img.set_pixel(posmod(x, W), clampi(y, 0, H - 1), c)
	var stroke := func(pts: Array, t: float, c: Color) -> void:
		for i in pts.size() - 1:
			var a: Vector2 = pts[i]
			var b: Vector2 = pts[i + 1]
			var n := int(a.distance_to(b)) + 1
			for s in n + 1:
				var p := a.lerp(b, float(s) / n)
				dot.call(p.x, p.y, t, t, c)
	# u = 0 ön yüz: dokuda x = 0 çevresi (sarılır) — çizimleri x = W ortasında yapıp sonra yarı kaydırırız
	var cx := W * 0.5
	var ey := H * 0.47
	for sx in [-1.0, 1.0]:
		var ex: float = cx + float(sx) * 58.0
		dot.call(ex, ey, 16.0, 22.0, ink)                                    # göz
		dot.call(ex + 5.0, ey - 8.0, 5.5, 6.5, Color(1, 1, 1))              # parıltı
		stroke.call([Vector2(ex - 24.0, ey - 44.0 - sx * 2.0), Vector2(ex, ey - 50.0), Vector2(ex + 24.0, ey - 46.0 + sx * 2.0)], 4.5, ink)  # kaş
	# gülümseme (yana kayık, sağa kalkık)
	var sm := []
	for k in 21:
		var t := lerpf(-1.0, 1.0, k / 20.0)
		sm.append(Vector2(cx + 6.0 + t * 42.0, H * 0.70 + (1.0 - t * t) * 13.0 - t * 5.0))
	stroke.call(sm, 4.0, ink)
	stroke.call([Vector2(cx + 50.0, H * 0.70 - 7.0), Vector2(cx + 56.0, H * 0.70 - 13.0)], 3.0, ink)
	# çene çizgisi (hafif)
	stroke.call([Vector2(cx - 14.0, H * 0.84), Vector2(cx + 14.0, H * 0.84)], 2.0, skin.darkened(0.25))
	# ön yüz x = W/2'de çizildi; u = 0 öne baktığı için dokuyu yarım tur kaydır
	var out := Image.create(W, H, false, Image.FORMAT_RGBA8)
	out.blit_rect(img, Rect2i(W / 2, 0, W / 2, H), Vector2i(0, 0))
	out.blit_rect(img, Rect2i(0, 0, W / 2, H), Vector2i(W / 2, 0))
	out.generate_mipmaps()
	return out
