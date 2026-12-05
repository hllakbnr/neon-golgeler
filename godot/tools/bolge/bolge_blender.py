# Blender: manastır bölgesi sahnesi (LEGO Fortnite tarzı stilize arazi + su + taş basamaklar). Birim: oyun metresi.
import bpy, bmesh, numpy as np, json, math, os
B = os.path.join(os.path.expanduser("~"), "Documents", "NeonGolgeler_Kaan", "bolge")
H = np.load(os.path.join(B, "h.npy")); G = np.load(os.path.join(B, "g.npy"))
M = json.load(open(os.path.join(B, "bolge.json")))
R, STEP, N = M["R"], M["step"], M["N"]

def lin(c): return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)

def coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
    return c

def mat_vc(name, rough=0.85, spec=0.15):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = spec
    except: pass
    nt.links.new(a.outputs[0], b.inputs["Base Color"]); nt.links.new(b.outputs[0], o.inputs[0])
    return m

def mat_flat(name, rgb, rough=0.5, metal=0.0, alpha=1.0, emit=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputMaterial"); b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*lin(rgb), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*lin(rgb), 1); b.inputs["Emission Strength"].default_value = emit
    nt.links.new(b.outputs[0], o.inputs[0]); return m

# ---------------- zemin paleti (LEGO Fortnite: doygun, sıcak, temiz)
PAL = {0: (126, 196, 74), 1: (92, 166, 62), 2: (204, 166, 108), 3: (146, 138, 126), 4: (236, 216, 156),
       5: (128, 116, 86), 6: (132, 160, 70), 7: (214, 200, 172)}

def terrain():
    c = coll("B_Arazi")
    me = bpy.data.meshes.new("arazi")
    ax = np.linspace(-R, R, N)
    X, Y = np.meshgrid(ax, ax)
    verts = np.column_stack([X.ravel(), Y.ravel(), H.ravel()]).astype(np.float32)
    ii, jj = np.meshgrid(np.arange(N - 1), np.arange(N - 1), indexing="ij")
    a = (ii * N + jj).ravel(); b = a + 1; cc = a + N + 1; d = a + N
    faces = np.column_stack([a, b, cc, d])
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4))
    me.polygons.foreach_set("loop_total", np.full(len(faces), 4))
    me.update(); me.validate()
    # renk: tür paleti + büyük leke varyasyonu + yükseklik ısınması
    rng = np.random.default_rng(3)
    base = np.array([PAL[int(g)] for g in range(8)], np.float32)[G] / 255.0
    from_n = (np.sin(X / 37.0) * np.sin(Y / 41.0) + np.sin((X + Y) / 23.0) * 0.5) * 0.06
    # kaya katman bantları (her 13 m katmanda açık-koyu sırayla) — stilize tabaka görünümü
    band = (np.floor(H / 4.3) % 2) * 0.07 - 0.035
    rock = (G == 3)[..., None]
    col = np.clip(base * (1 + from_n[..., None] + np.where(rock, band[..., None], 0)), 0, 1)
    col = col ** 2.2
    vc = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    rgba = np.concatenate([col.reshape(-1, 3), np.ones((N * N, 1))], 1).astype(np.float32)
    vc.data.foreach_set("color", rgba.ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    ob = bpy.data.objects.new("arazi", me); c.objects.link(ob)
    me.materials.append(mat_vc("b_arazi"))
    return ob

def water():
    c = coll("B_Su")
    w = mat_flat("b_su", (70, 170, 200), rough=0.08, alpha=0.82)
    w.blend_method = "BLEND" if hasattr(w, "blend_method") else None
    # göl
    LX, LY, LR, SU = M["gol"]
    bpy.ops.mesh.primitive_circle_add(vertices=64, radius=LR * 1.35, fill_type="NGON", location=(LX, LY, SU))
    o = bpy.context.view_layer.objects.active; o.name = "gol"; o.scale.y = 1 / 1.3 * 1.05
    for cl in o.users_collection: cl.objects.unlink(o)
    c.objects.link(o); o.data.materials.append(w)
    # nehir ve dere şeritleri
    for nm, pts, wd in (("nehir", M["nehir"], 9.5), ("dere", M["dere"], 3.6)):
        pts = np.array(pts, float); v = []; f = []
        for k in range(len(pts)):
            p = pts[k]; q = pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]
            t = q[:2] / (np.linalg.norm(q[:2]) + 1e-9); n = np.array([-t[1], t[0]])
            z = p[2] - 0.45
            v += [(p[0] + n[0] * wd, p[1] + n[1] * wd, z), (p[0] - n[0] * wd, p[1] - n[1] * wd, z)]
            if k: f.append((2 * k - 2, 2 * k - 1, 2 * k + 1, 2 * k))
        me = bpy.data.meshes.new(nm); me.from_pydata(v, [], f); me.update()
        o = bpy.data.objects.new(nm, me); c.objects.link(o); me.materials.append(w)

def stairs():
    """taş merdiven: ST çizgisi boyunca 0.25 m yükseliş, sahanlıklar düz; iki yanda taş korkuluk + direkler"""
    c = coll("B_Basamak")
    P = np.array(M["merdiven"], float)
    W = 4.0; bm = bmesh.new()
    def kutu(cx, cy, cz, dx, dy, dz, yaw=0.0):
        m = bmesh.ops.create_cube(bm, size=1.0)
        ca, sa = math.cos(yaw), math.sin(yaw)
        for v in m["verts"]:
            x, y, z = v.co.x * dx, v.co.y * dy, v.co.z * dz
            v.co = (cx + x * ca - y * sa, cy + x * sa + y * ca, cz + z)
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]
        L = math.hypot(b[0] - a[0], b[1] - a[1]); yaw = math.atan2(b[1] - a[1], b[0] - a[0]) - math.pi / 2
        dz = b[2] - a[2]
        dirx, diry = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        if dz < 0.5:                       # sahanlık: taş döşeme
            cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            kutu(cx, cy, a[2] - 0.5, W + 2.0, L + 0.6, 1.0, yaw)
            continue
        n = max(1, int(round(dz / 0.25))); run = L / n; rise = dz / n
        for i in range(n):
            t = (i + 0.5) / n
            cx, cy = a[0] + dirx * L * t, a[1] + diry * L * t
            top = a[2] + rise * (i + 1)
            kutu(cx, cy, top - 0.8, W, run + 0.02, 1.6, yaw)
        # korkuluk: eğimli taş duvar parçaları
        m_ = max(1, int(L / 3.0))
        for i in range(m_):
            t = (i + 0.5) / m_
            cx, cy = a[0] + dirx * L * t, a[1] + diry * L * t; z = a[2] + dz * t
            for sd in (-1, 1):
                ox, oy = -diry * sd * (W / 2 + 0.3), dirx * sd * (W / 2 + 0.3)
                kutu(cx + ox, cy + oy, z + 0.25, 0.55, L / m_ + 0.05, 1.3 + abs(dz / L) * L / m_, yaw)
    me = bpy.data.meshes.new("basamak"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("basamak", me); c.objects.link(o)
    me.materials.append(mat_flat("b_tas", (184, 176, 164), rough=0.8))
    return o

def sky_light():
    sc = bpy.context.scene
    w = sc.world or bpy.data.worlds.new("World"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    o = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.0; rp.color_ramp.elements[0].color = (*lin((214, 232, 244)), 1)
    rp.color_ramp.elements[1].position = 0.45; rp.color_ramp.elements[1].color = (*lin((96, 164, 230)), 1)
    nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], rp.inputs[0])
    bg.inputs[1].default_value = 1.0
    nt.links.new(rp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0])
    c = coll("B_Isik")
    sd = bpy.data.lights.new("gunes", "SUN"); sd.energy = 3.2; sd.angle = math.radians(3); sd.color = (1.0, 0.95, 0.86)
    so = bpy.data.objects.new("gunes", sd); so.rotation_euler = (math.radians(50), 0, math.radians(35)); c.objects.link(so)

def kur():
    terrain(); water(); stairs(); sky_light()


# ---------------- yapı yerleşimi (yapilar.blend'den eklenen koleksiyonlar; Blender birimi x1.1 = oyun metresi)
from mathutils import Matrix, Vector
OYUN = 1.1
def h_at(x, y):
    from scipy import ndimage as _nd
    return float(_nd.map_coordinates(H, [[(y + R) / STEP], [(x + R) / STEP]], order=1)[0]) if False else _h_bilin(x, y)
def _h_bilin(x, y):
    fx = (x + R) / STEP; fy = (y + R) / STEP; j = int(fx); i = int(fy); tx = fx - j; ty = fy - i
    return float(H[i, j] * (1 - tx) * (1 - ty) + H[i, j + 1] * tx * (1 - ty) + H[i + 1, j] * (1 - tx) * ty + H[i + 1, j + 1] * tx * ty)

def kopya(src_col, name, loc, yaw_deg, dst):
    """src koleksiyonundaki görünen ağları bağlı kopya olarak yerleştirir (uzak/çarpışma nesneleri hariç)"""
    M_ = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(yaw_deg), 4, "Z") @ Matrix.Scale(OYUN, 4)
    out = []
    for o in bpy.data.collections[src_col].all_objects:
        if o.type not in ("MESH", "LIGHT") or "colonly" in o.name or o.name.endswith("_uzak"): continue
        c = o.copy(); c.name = name + "_" + o.name; c.matrix_world = M_ @ o.matrix_world
        dst.objects.link(c); out.append(c)
    return out

def yerlestir():
    for n in ("manastir2", "koy_evi", "kopru"):
        lc = bpy.context.view_layer.layer_collection.children.get(n)
        if lc: lc.exclude = True
    dst = coll("B_Yapilar")
    MX, MY, TOP, PLAT = M["dag"]
    kopya("manastir2", "manastir", (MX, MY - 2.5, TOP), 0, dst)
    # köy: meydan çevresinde 7 ev, kapılar meydana dönük
    VX, VY = M["koy"]
    evler = [(-42, 18, -110), (-46, -22, -70), (-14, -46, -10), (26, -44, 15), (48, -12, 80), (44, 26, 115), (-22, 46, 200)]
    for k, (dx, dy, yaw) in enumerate(evler):
        x, y = VX + dx * 1.35, VY + dy * 1.25
        z = min(_h_bilin(x + ox, y + oy) for ox in (-6, 0, 6) for oy in (-6, 0, 6)) - 0.15
        kopya("koy_evi", "ev%d" % k, (x, y, z), yaw, dst)
    # köprü: nehrin üstünde, doğu-batı
    kx, ky = M["kopru"]
    z = max(_h_bilin(kx - 15, ky), _h_bilin(kx + 15, ky)) - 0.3
    kopya("kopru", "kopru", (kx, ky, z), 0, dst)


# ---------------- LEGO Fortnite tarzı doğa: yumuşak, tombul, iki tonlu modeller (oyunda da aynı ağlar MultiMesh olur)
def _bm_obj(name, bm, mats, smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return me

def _ico(bm, c, r, sub=2, sq=(1, 1, 1), mat=0, jit=0.0, seed=0):
    import random as _r
    rr = _r.Random(seed)
    g = bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in g["verts"]:
        k = 1 + rr.uniform(-jit, jit)
        v.co = Vector((c[0] + v.co.x * sq[0] * k, c[1] + v.co.y * sq[1] * k, c[2] + v.co.z * sq[2] * k))
    for f in {f for v in g["verts"] for f in v.link_faces}: f.material_index = mat

def _cone(bm, c, r0, r1, h, seg=10, mat=0):
    g = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=h)
    for v in g["verts"]: v.co += Vector((c[0], c[1], c[2] + h / 2))
    for f in {f for v in g["verts"] for f in v.link_faces}: f.material_index = mat

def proto():
    """örnek ağaç/kaya ağları (1 birim ölçek)"""
    gov = mat_flat("v_govde", (116, 78, 52), 0.8)
    yp1 = mat_flat("v_yaprak1", (96, 178, 60), 0.75); yp2 = mat_flat("v_yaprak2", (66, 146, 50), 0.75)
    cam1 = mat_flat("v_cam1", (40, 120, 70), 0.75); cam2 = mat_flat("v_cam2", (30, 98, 60), 0.75)
    kr1 = mat_flat("v_kiraz1", (250, 168, 196), 0.7); kr2 = mat_flat("v_kiraz2", (236, 128, 166), 0.7)
    bam = mat_flat("v_bambu", (132, 178, 70), 0.6); bamy = mat_flat("v_bambu_y", (90, 160, 60), 0.75)
    kay = mat_flat("v_kaya", (150, 146, 140), 0.85)
    P = {}
    bm = bmesh.new(); _cone(bm, (0, 0, 0), 0.55, 0.32, 3.6, 8, 0)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 5.0, 2.6), (1.6, 0.6, 4.2, 1.9), (-1.4, -0.9, 4.4, 2.0), (0.4, -1.5, 5.7, 1.7), (-0.6, 1.3, 6.0, 1.6))):
        _ico(bm, (dx, dy, dz), r, 2, (1, 1, 0.86), 1 + (k % 2), 0.06, k)
    P["yuvarlak"] = _bm_obj("p_yuvarlak", bm, [gov, yp1, yp2])
    bm = bmesh.new(); _cone(bm, (0, 0, 0), 0.45, 0.25, 2.2, 8, 0)
    for k, (z, r, h) in enumerate(((1.6, 3.0, 3.4), (3.8, 2.4, 3.0), (5.8, 1.8, 2.7), (7.6, 1.1, 2.4))):
        _cone(bm, (0, 0, z), r, 0.15, h, 9, 1 + (k % 2))
    P["cam"] = _bm_obj("p_cam", bm, [gov, cam1, cam2])
    bm = bmesh.new(); _cone(bm, (0, 0, 0), 0.45, 0.25, 3.0, 8, 0)
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 4.2, 2.3), (1.4, 0.4, 3.6, 1.6), (-1.3, -0.6, 3.7, 1.7), (0.2, 1.3, 4.6, 1.5))):
        _ico(bm, (dx, dy, dz), r, 2, (1, 1, 0.8), 1 + (k % 2), 0.08, k + 10)
    P["kiraz"] = _bm_obj("p_kiraz", bm, [gov, kr1, kr2])
    bm = bmesh.new()
    import random as _r; rr = _r.Random(5)
    for k in range(7):
        a = k * 2.4; d = 0.25 + 0.35 * rr.random(); x, y = d * math.cos(a), d * math.sin(a); h = rr.uniform(6, 10)
        for s_ in range(int(h / 1.4)):
            _cone(bm, (x, y, s_ * 1.4), 0.12, 0.11, 1.32, 6, 0)
        for j in range(4):                               # ince uzun yaprak salkımları
            aa = j * 1.57 + k; zz = h - 0.4 - j * 0.9
            _ico(bm, (x + 0.55 * math.cos(aa), y + 0.55 * math.sin(aa), zz), 0.55, 1, (1.5, 0.45, 0.28), 1, 0.1, k * 7 + j)
    P["bambu"] = _bm_obj("p_bambu", bm, [bam, bamy])
    for k in range(3):
        bm = bmesh.new(); _ico(bm, (0, 0, 0.25), 1.0, 1, (1.3, 1.0, 0.75), 0, 0.22, 20 + k)
        P["kaya%d" % k] = _bm_obj("p_kaya%d" % k, bm, [kay], smooth=False)
    return P

def doga():
    c = coll("B_Doga")
    P = proto()
    import random as _r; rr = _r.Random(1)
    for x, y, z, tur, s, rot in M["agac"]:
        o = bpy.data.objects.new("a_" + tur, P[tur]); c.objects.link(o)
        o.location = (x, y, z - 0.3); o.scale = (s, s, s); o.rotation_euler = (0, 0, math.radians(rot))
    for k, (x, y, z, s, rot) in enumerate(M["kaya"]):
        o = bpy.data.objects.new("kaya", P["kaya%d" % (k % 3)]); c.objects.link(o)
        o.location = (x, y, z - 0.2 * s); o.scale = (s * 1.4, s * 1.4, s * 1.2); o.rotation_euler = (0, 0, math.radians(rot))


def suslemeler():
    """tori kapıları, merdiven fenerleri, köy tezgâhları, kuyu, çitler"""
    dst = coll("B_Sus")
    ST = np.array(M["merdiven"], float)
    # tori: merdiven girişi ve her sahanlık
    flats = [(ST[k], ST[k + 1]) for k in range(len(ST) - 1) if abs(ST[k + 1][2] - ST[k][2]) < 0.3]
    for k, (a, b) in enumerate(flats):
        y = (a[1] + b[1]) / 2; kopya("P_tori", "tori%d" % k, (0, y, a[2]), 0, dst)
    # fenerler: her 22 m'de bir çift, merdiven kenarında
    yol = []
    for k in range(len(ST) - 1):
        a, b = ST[k], ST[k + 1]; L = abs(b[1] - a[1]); n = max(1, int(L / 22))
        for i in range(n):
            t = (i + 0.5) / n; yol.append((a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t))
    for k, (y, z) in enumerate(yol):
        for sd in (-1, 1):
            x = sd * 3.4
            kopya("P_tas_fener", "fener%d_%d" % (k, sd), (x, y, z + 0.9), 0, dst)
    VX, VY = M["koy"]
    # köy meydanı: kuyu, tezgâhlar, fenerler
    kopya("P_kuyu", "kuyu", (VX, VY, _h_bilin(VX, VY) - 0.1), 15, dst)
    for k, (dx, dy, yaw) in enumerate(((-16, 10, 90), (-16, -8, 90), (16, 10, 270), (16, -8, 270))):
        x, y = VX + dx, VY + dy
        kopya("P_tezgah", "tezgah%d" % k, (x, y, _h_bilin(x, y) - 0.1), yaw, dst)
    for k in range(10):
        a = k / 10 * 2 * math.pi + 0.3; x, y = VX + 30 * math.cos(a) * 1.2, VY + 30 * math.sin(a)
        kopya("P_tas_fener", "kfener%d" % k, (x, y, _h_bilin(x, y) - 0.1), 0, dst)

def tarla_suyu():
    """pirinç tarlası basamaklarında sığ su yüzeyi (her hücre: zemin + 0.12 m)"""
    c = coll("B_Tarla")
    m = (G == 6)
    m = ndimage_erode(m)
    ii, jj = np.nonzero(m[:-1, :-1] & m[1:, 1:] & m[:-1, 1:] & m[1:, :-1])
    verts = {}; vs = []; fs = []
    def vid(i, j):
        k = (i, j)
        if k not in verts:
            verts[k] = len(vs); vs.append((-R + j * STEP, -R + i * STEP, float(H[i, j]) + 0.12))
        return verts[k]
    for i, j in zip(ii, jj):
        if abs(H[i, j] - H[i + 1, j + 1]) > 0.2 or abs(H[i, j + 1] - H[i + 1, j]) > 0.2: continue
        fs.append((vid(i, j), vid(i, j + 1), vid(i + 1, j + 1), vid(i + 1, j)))
    me = bpy.data.meshes.new("tarla_su"); me.from_pydata(vs, [], fs); me.update()
    o = bpy.data.objects.new("tarla_su", me); c.objects.link(o)
    me.materials.append(mat_flat("b_tarla_su", (110, 176, 170), rough=0.1, alpha=0.75))
    # pirinç filizleri: küçük yeşil demetler
    import random as _r; rr = _r.Random(4)
    bm = bmesh.new()
    for _ in range(900):
        k = rr.randrange(len(ii)); i, j = ii[k], jj[k]
        x = -R + j * STEP + rr.uniform(0, STEP); y = -R + i * STEP + rr.uniform(0, STEP); z = float(H[i, j])
        for q in range(3):
            g = bmesh.ops.create_cone(bm, cap_ends=False, segments=3, radius1=0.08, radius2=0.0, depth=0.7)
            a = rr.uniform(0, 6.28)
            for v in g["verts"]: v.co += Vector((x + 0.12 * math.cos(a + q * 2), y + 0.12 * math.sin(a + q * 2), z + 0.35))
    me = bpy.data.meshes.new("pirinc"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("pirinc", me); c.objects.link(o); me.materials.append(mat_flat("v_pirinc", (150, 200, 70), 0.7))

def ndimage_erode(m):
    out = m.copy()
    out[1:] &= m[:-1]; out[:-1] &= m[1:]; out[:, 1:] &= m[:, :-1]; out[:, :-1] &= m[:, 1:]
    return out

def cimen_cicek():
    """çimen tutamları ve çiçekler: çimen zeminlerde, merdiven ve köy çevresinde yoğun"""
    c = coll("B_Cimen")
    import random as _r; rr = _r.Random(9)
    mats = [mat_flat("v_cimen", (110, 190, 64), 0.8), mat_flat("v_cicek_s", (252, 214, 70), 0.6),
            mat_flat("v_cicek_b", (250, 250, 240), 0.6), mat_flat("v_cicek_m", (170, 120, 230), 0.6), mat_flat("v_cicek_k", (240, 90, 80), 0.6)]
    bm = bmesh.new()
    gy, gx = np.gradient(H, STEP); sl = np.hypot(gx, gy)
    cnt = 0
    while cnt < 14000:
        x, y = rr.uniform(-R * 0.75, R * 0.75), rr.uniform(-R * 0.75, R * 0.6)
        j = int((x + R) / STEP); i = int((y + R) / STEP)
        if G[i, j] not in (0, 1) or sl[i, j] > 0.5: continue
        z = _h_bilin(x, y); cnt += 1
        if rr.random() < 0.8:
            for q in range(4):
                a = rr.uniform(0, 6.28); h = rr.uniform(0.35, 0.7)
                g = bmesh.ops.create_cone(bm, cap_ends=False, segments=3, radius1=0.09, radius2=0.0, depth=h)
                for v in g["verts"]:
                    v.co = Vector((x + v.co.x + 0.1 * math.cos(a) + v.co.z * 0.3 * math.cos(a), y + v.co.y + 0.1 * math.sin(a), z + h / 2 + v.co.z))
                for f in {f for v in g["verts"] for f in v.link_faces}: f.material_index = 0
        else:
            mi = rr.randrange(1, 5)
            for q in range(3):
                g = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.13)
                ox, oy = rr.uniform(-0.3, 0.3), rr.uniform(-0.3, 0.3)
                for v in g["verts"]: v.co = Vector((x + ox + v.co.x, y + oy + v.co.y, z + 0.32 + v.co.z * 0.6))
                for f in {f for v in g["verts"] for f in v.link_faces}: f.material_index = mi
    me = bpy.data.meshes.new("cimen"); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new("cimen", me); c.objects.link(o)
