# Blender: tanıtım haritası (3B kuşbakışı). harita3d/ klasöründeki height.png, albedo.png, trees.json, places.json okunur.
# Özgün sahne: arazi + su + alçak çokgen ağaçlar + basit simge yapılar. Çıktı: render PNG + etiket konumları (json).
import bpy, bmesh, json, math, os, random
import numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

BASE = os.path.join(os.path.expanduser("~"), "Documents", "NeonGolgeler_Kaan", "harita3d")
PX = 0.01            # 1 piksel = 1 cm (Blender)
SZ = 2200
ZS = 2.4             # yükseklik ölçeği (abartılı)

meta = json.load(open(os.path.join(BASE, "trees.json")))
LO, HI = meta["lo"], meta["hi"]
places = json.load(open(os.path.join(BASE, "places.json"), encoding="utf-8"))

bpy.ops.wm.read_homefile(use_empty=True)
sc = bpy.context.scene


def _bsdf(m):
    m.use_nodes = True
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None:
        b = nt.nodes.new("ShaderNodeBsdfPrincipled")
        o = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None) or nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(b.outputs[0], o.inputs["Surface"])
    return b


def _sock(node, name, typ, out=False):
    for so in (node.outputs if out else node.inputs):
        if so.name == name and so.type == typ and so.enabled:
            return so
    for so in (node.outputs if out else node.inputs):
        if so.name == name and so.type == typ:
            return so
    raise KeyError(name + typ)

def _act():
    return bpy.context.view_layer.objects.active



def to_xy(px, py):
    return (px - SZ / 2) * PX, -(py - SZ / 2) * PX


himg = bpy.data.images.load(os.path.join(BASE, "height.png")); himg.colorspace_settings.name = "Non-Color"
arr = np.empty(SZ * SZ * 4, np.float32); himg.pixels.foreach_get(arr)
Hm = arr.reshape(SZ, SZ, 4)[::-1, :, 0] * (HI - LO) + LO      # satır 0 = kuzey (PIL düzeni)


def hz(px, py):
    x = min(max(int(px), 0), SZ - 1); y = min(max(int(py), 0), SZ - 1)
    return float(Hm[y, x]) * ZS


def mat(name, rgb, rough=0.6, emit=None, estr=0.0, alpha=1.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = _bsdf(m)
    b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    return m


# ---------------- arazi
bpy.ops.mesh.primitive_grid_add(x_subdivisions=1100, y_subdivisions=1100, size=SZ * PX)
ter = _act(); ter.name = "Arazi"
tex = bpy.data.textures.new("yuk", "IMAGE"); tex.image = himg; tex.extension = "EXTEND"
dm = ter.modifiers.new("yuk", "DISPLACE"); dm.texture = tex; dm.texture_coords = "UV"
dm.strength = (HI - LO) * ZS; dm.mid_level = -LO / (HI - LO)
ter.data.polygons.foreach_set('use_smooth', [True] * len(ter.data.polygons))
mt = bpy.data.materials.new("Arazi"); mt.use_nodes = True
b = _bsdf(mt); nt = mt.node_tree
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = bpy.data.images.load(os.path.join(BASE, "albedo.png"))
hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 1.3
nt.links.new(ti.outputs["Color"], hsv.inputs["Color"]); nt.links.new(hsv.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = 0.85
ter.data.materials.append(mt)

# ---------------- su
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0.0))
water = _act(); water.name = "Su"
wm = bpy.data.materials.new("Su"); wm.use_nodes = True
wb = _bsdf(wm); wn = wm.node_tree
wb.inputs["Base Color"].default_value = (0.0, 0.22, 0.40, 1); wb.inputs["Roughness"].default_value = 0.08
wb.inputs["Alpha"].default_value = 0.8
noise = wn.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 60; noise.inputs["Detail"].default_value = 4
bump = wn.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
wn.links.new(noise.outputs["Fac"], bump.inputs["Height"]); wn.links.new(bump.outputs["Normal"], wb.inputs["Normal"])
try: wm.surface_render_method = "BLENDED"
except Exception: pass
water.data.materials.append(wm)

# ---------------- ağaçlar (Instance on Points)
TREE_MATS = {"yaprak": mat("Yaprak", (0.10, 0.42, 0.10), 0.7), "yaprak2": mat("Yaprak2", (0.22, 0.55, 0.14), 0.7),
             "kar": mat("Karli", (0.85, 0.90, 0.92), 0.6), "koyu": mat("Cengel", (0.04, 0.26, 0.10), 0.7),
             "govde": mat("Govde", (0.25, 0.14, 0.07), 0.8)}


def make_tree(name, crown_mat, r=0.035, h=0.05, tall=1.0, cone=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.006, radius2=0.006, depth=h * 0.5 * tall,
                          matrix=Matrix.Translation((0, 0, h * 0.25 * tall)))
    n0 = len(bm.faces)
    if cone:
        for k in range(3):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=r * (1 - k * 0.25), radius2=0.002, depth=h * 0.8,
                                  matrix=Matrix.Translation((0, 0, h * (0.55 + k * 0.38) * tall)))
    else:
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=Matrix.Translation((0, 0, h * 0.5 * tall + r * 0.7)))
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r * 0.7, matrix=Matrix.Translation((r * 0.5, r * 0.2, h * 0.5 * tall + r * 1.2)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(TREE_MATS["govde"]); me.materials.append(crown_mat)
    for i, p in enumerate(me.polygons): p.material_index = 0 if i < n0 else 1
    ob = bpy.data.objects.new(name, me); sc.collection.objects.link(ob); ob.hide_render = True; ob.hide_viewport = True
    ob.location = (0, 0, -50)
    return ob


tree_objs = [make_tree("Agac_yuvarlak", TREE_MATS["yaprak"], 0.055, 0.08), make_tree("Agac_hus", TREE_MATS["kar"], 0.05, 0.09, 1.0, True),
             make_tree("Agac_cengel", TREE_MATS["koyu"], 0.06, 0.1, 1.3), make_tree("Agac_acik", TREE_MATS["yaprak2"], 0.05, 0.07)]
pts_by = {0: [], 1: [], 2: [], 3: []}
for px, py, k in meta["trees"]:
    x, y = to_xy(px, py); pts_by[int(k)].append((x, y, hz(px, py)))
for k, pts in pts_by.items():
    me = bpy.data.meshes.new("nokta%d" % k); me.from_pydata(pts, [], []); ob = bpy.data.objects.new("Agaclar%d" % k, me)
    sc.collection.objects.link(ob)
    gn = bpy.data.node_groups.new("agac%d" % k, "GeometryNodeTree")
    gn.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    gn.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    gi = gn.nodes.new("NodeGroupInput"); go = gn.nodes.new("NodeGroupOutput")
    inst = gn.nodes.new("GeometryNodeInstanceOnPoints")
    oi = gn.nodes.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = tree_objs[k]
    rv = gn.nodes.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT"
    _sock(rv, "Min", "VALUE").default_value = 0.7; _sock(rv, "Max", "VALUE").default_value = 1.4
    rr = gn.nodes.new("FunctionNodeRandomValue"); rr.data_type = "FLOAT_VECTOR"
    _sock(rr, "Max", "VECTOR").default_value = (0, 0, 6.28)
    rl = gn.nodes.new("GeometryNodeRealizeInstances")
    gn.links.new(gi.outputs[0], inst.inputs["Points"]); gn.links.new(oi.outputs["Geometry"], inst.inputs["Instance"])
    gn.links.new(_sock(rv, "Value", "VALUE", True), inst.inputs["Scale"]); gn.links.new(_sock(rr, "Value", "VECTOR", True), inst.inputs["Rotation"])
    gn.links.new(inst.outputs[0], rl.inputs[0]); gn.links.new(rl.outputs[0], go.inputs[0])
    md = ob.modifiers.new("agac", "NODES"); md.node_group = gn

# ---------------- simge yapılar (basit, oyuncak görünümlü)
M = {"kirmizi": mat("Kirmizi", (0.55, 0.03, 0.02), 0.4), "siyah": mat("CatiSiyah", (0.03, 0.03, 0.04), 0.35),
     "beyaz": mat("Beyaz", (0.85, 0.85, 0.82), 0.5), "altin": mat("Altin", (0.9, 0.62, 0.12), 0.3, metal=0.8),
     "tas": mat("Tas", (0.45, 0.43, 0.40), 0.8), "ahsap": mat("Ahsap", (0.35, 0.18, 0.08), 0.8),
     "cati_turkuaz": mat("CatiTurkuaz", (0.05, 0.45, 0.45), 0.5), "cati_kirmizi": mat("CatiKiremit", (0.5, 0.12, 0.05), 0.5),
     "kum": mat("KumTasi", (0.8, 0.62, 0.35), 0.8), "lav": mat("Lav", (1, 0.3, 0.05), 0.5, (1, 0.35, 0.05), 12.0),
     "neon_p": mat("NeonPembe", (1, 0.2, 0.6), 0.3, (1, 0.15, 0.6), 8.0), "neon_m": mat("NeonMavi", (0.2, 0.8, 1), 0.3, (0.2, 0.8, 1), 8.0),
     "cam": mat("Cam", (0.55, 0.65, 0.75), 0.15, metal=0.3), "isik": mat("Isik", (1, 0.85, 0.5), 0.3, (1, 0.8, 0.45), 6.0),
     "bulut": mat("Bulut", (1, 1, 1), 0.9), "su_selale": mat("Selale", (0.8, 0.95, 1), 0.1, (0.6, 0.9, 1), 1.0)}


def box(x, y, z, sx, sy, sz, m, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + sz / 2)); o = _act()
    o.scale = (sx, sy, sz); o.rotation_euler.z = rot; o.data.materials.append(m); return o


def cone(x, y, z, r1, r2, d, m, seg=4, rot=math.pi / 4):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r1, radius2=r2, depth=d, location=(x, y, z + d / 2)); o = _act()
    o.rotation_euler.z = rot; o.data.materials.append(m); return o


def cyl(x, y, z, r, d, m, seg=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=d, location=(x, y, z + d / 2)); o = _act()
    o.data.materials.append(m); return o


def pagoda(x, y, z, s=1.0, wall="kirmizi", roof="siyah", n=3):
    for i in range(n):
        w = (0.16 - i * 0.035) * s; zz = z + i * 0.085 * s
        box(x, y, zz, w, w, 0.06 * s, M[wall])
        cone(x, y, zz + 0.055 * s, w * 1.05, w * 0.25, 0.05 * s, M[roof])
    cyl(x, y, z + n * 0.085 * s + 0.02 * s, 0.006 * s, 0.07 * s, M["altin"], 6)


rnd = random.Random(3)
for name, px, py, kind, size in places:
    x, y = to_xy(px, py); z = hz(px, py)
    if kind in ('manastir', 'tapinak_altin', 'tapinak_gri'):
        _ix, _iy = int(px), int(py); _w = Hm[_iy - 14:_iy + 15, _ix - 14:_ix + 15]
        _j = np.unravel_index(np.argmax(_w), _w.shape); py, px = _iy - 14 + _j[0], _ix - 14 + _j[1]
        x, y = to_xy(px, py); z = hz(px, py)
    _before = set(bpy.data.objects)
    if kind == "sehir":
        for i in range(420):
            a = rnd.random() * 6.283; k = math.sqrt(rnd.random()) * 0.55
            bx, by = x + 0.25 + math.cos(a) * k * 0.9, y + math.sin(a) * k * 1.2
            bh = 0.05 + rnd.random() * 0.45 * (1 - k / 0.6) ** 1.3
            bz = max(hz((bx / PX) + SZ / 2, -(by / PX) + SZ / 2), 0.02)
            w = 0.03 + rnd.random() * 0.035
            box(bx, by, bz, w, w, bh, M["cam"] if rnd.random() < 0.6 else M["beyaz"])
            box(bx, by, bz + bh, w * 1.02, w * 1.02, 0.008, M["neon_p"] if rnd.random() < 0.4 else M["neon_m"])
        cyl(x + 0.05, y + 0.05, z, 0.03, 0.62, M["cam"], 8); box(x + 0.05, y + 0.05, z + 0.62, 0.05, 0.05, 0.02, M["neon_m"])
    elif kind == "manastir":
        pagoda(x, y, z, 1.4); box(x, y - 0.12, z, 0.32, 0.02, 0.04, M["kirmizi"])
        for i in range(30):   # zirveye kıvrılan merdiven
            t = i / 30.0; a = t * 4.0
            sx, sy = x - 0.25 + math.cos(a) * 0.18 * (1 - t), y - 0.35 + t * 0.3 + math.sin(a) * 0.1
            box(sx, sy, hz(sx / PX + SZ / 2, -sy / PX + SZ / 2), 0.03, 0.02, 0.006, M["tas"])
    elif kind == "volkan":
        cyl(x, y, z - 0.02, 0.045, 0.05, M["lav"], 10)
        for i in range(6):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.05 + i * 0.012, location=(x + i * 0.02, y + i * 0.03, z + 0.12 + i * 0.07))
            _act().data.materials.append(mat("Duman%d" % i, (0.35, 0.33, 0.33), 0.9, alpha=0.7 - i * 0.08))
    elif kind == "piramit":
        cone(x, y, z, 0.14, 0.0, 0.16, M["kum"])
    elif kind == "selale":
        box(x, y, z - 0.05, 0.12, 0.02, 0.18, M["su_selale"]); box(x + 0.1, y + 0.05, z - 0.05, 0.06, 0.02, 0.14, M["su_selale"])
    elif kind == "stiix":
        for i in range(14):
            bx, by = x + (rnd.random() - 0.5) * 0.35, y + (rnd.random() - 0.5) * 0.35
            for cx_, cy_ in ((-0.015, -0.015), (0.015, 0.015)): box(bx + cx_, by + cy_, -0.02, 0.006, 0.006, 0.08, M["ahsap"])
            box(bx, by, 0.06, 0.05, 0.05, 0.05, M["ahsap"]); cone(bx, by, 0.11, 0.045, 0.0, 0.04, M["cati_kirmizi"])
            if i % 3 == 0: cyl(bx, by + 0.03, 0.1, 0.006, 0.01, M["isik"], 6)
    elif kind in ("koy", "koy_cay"):
        for i in range(10 if kind == "koy" else 4):
            bx, by = x + (rnd.random() - 0.5) * 0.3, y + (rnd.random() - 0.5) * 0.25
            bz = hz(bx / PX + SZ / 2, -by / PX + SZ / 2)
            box(bx, by, bz, 0.05, 0.04, 0.035, M["ahsap"], rnd.random()); cone(bx, by, bz + 0.035, 0.045, 0.0, 0.035, M["cati_turkuaz"] if i % 2 else M["cati_kirmizi"], rot=rnd.random())
    elif kind == "tapinak_altin":
        pagoda(x, y, z, 1.0, "altin", "kirmizi", 2)
    elif kind == "tapinak_gri":
        pagoda(x, y, z, 0.9, "tas", "siyah", 2)
    elif kind == "kulube":
        box(x, y, z, 0.06, 0.05, 0.04, M["ahsap"]); cone(x, y, z + 0.04, 0.05, 0.0, 0.04, M["beyaz"])
    elif kind == "mezar":
        box(x, y, z, 0.12, 0.08, 0.05, M["tas"]); cone(x, y, z + 0.05, 0.1, 0.0, 0.06, M["altin"])
    elif kind == "hapis":
        cyl(x, y, 0.0, 0.07, 0.04, M["tas"], 16); box(x, y, 0.04, 0.08, 0.08, 0.18, M["tas"]); box(x, y, 0.22, 0.09, 0.09, 0.02, M["isik"])
    elif kind == "fener":
        cyl(x, y, 0.0, 0.05, 0.03, M["tas"], 12); cyl(x, y, 0.03, 0.018, 0.16, M["beyaz"], 10); cyl(x, y, 0.19, 0.02, 0.03, M["isik"], 10)
    elif kind == "bulut":
        for i in range(9):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.12 + rnd.random() * 0.12,
                                                  location=(x + (rnd.random() - 0.5) * 0.7, y + (rnd.random() - 0.5) * 0.4, 5.0 + rnd.random() * 0.25))
            _act().data.materials.append(M["bulut"])
        pagoda(x, y, 5.2, 0.8, "beyaz", "altin", 2)
    elif kind in ("ada", "ada_chen"):
        if kind == "ada_chen": pagoda(x, y, 0.0, 0.9, "kirmizi", "siyah", 2)
        else:
            for i in range(8):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.04, location=(x + (rnd.random() - 0.5) * 0.4, y + (rnd.random() - 0.5) * 0.25, 0.06))
                _act().data.materials.append(TREE_MATS["koyu"])

    _k = {"bulut": 1.6, "sehir": 2.0, "stiix": 2.2, "koy": 2.4, "koy_cay": 2.4, "manastir": 2.2, "tapinak_altin": 2.4, "tapinak_gri": 2.4, "piramit": 2.8, "volkan": 2.2}.get(kind, 2.6)
    for _o in set(bpy.data.objects) - _before:
        _o.location = Vector((x, y, z)) + (_o.location - Vector((x, y, z))) * _k
        _o.scale = _o.scale * _k

# süs bulutları
_cr = random.Random(9)
for i in range(0):
    cx_, cy_ = (_cr.random() - 0.5) * 30, (_cr.random() - 0.5) * 26
    if abs(cx_ - 1) < 7 and abs(cy_) < 10 and _cr.random() < 0.7: continue
    for j in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.35 + _cr.random() * 0.45,
                                              location=(cx_ + (_cr.random() - 0.5) * 1.6, cy_ + (_cr.random() - 0.5) * 0.8, 3.2 + _cr.random() * 0.4))
        _act().data.materials.append(M["bulut"])
# derin okyanus tabanı
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -2.0)); _act().data.materials.append(mat("Okyanus", (0.01, 0.08, 0.2), 0.9))
# ---------------- ışık, gökyüzü, kamera
world = bpy.data.worlds.new("Gok"); sc.world = world; world.use_nodes = True
_wn = world.node_tree.nodes
bg = next((n for n in _wn if n.type == "BACKGROUND"), None) or _wn.new("ShaderNodeBackground")
_wo = next((n for n in _wn if n.type == "OUTPUT_WORLD"), None) or _wn.new("ShaderNodeOutputWorld")
world.node_tree.links.new(bg.outputs[0], _wo.inputs["Surface"])
try:
    sky = world.node_tree.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"; sky.sun_elevation = math.radians(35); sky.sun_rotation = math.radians(200)
    world.node_tree.links.new(sky.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.35
except Exception:
    bg.inputs["Color"].default_value = (0.45, 0.65, 0.95, 1)
bpy.ops.object.light_add(type="SUN", location=(0, 0, 20)); sun = _act()
sun.data.energy = 5.0; sun.data.color = (1.0, 0.93, 0.82); sun.data.angle = math.radians(3)
sun.rotation_euler = (math.radians(58), 0, math.radians(-40))
bpy.ops.object.camera_add(); cam = _act(); sc.camera = cam
cam.data.lens = 36; cam.data.clip_end = 300


def look(pos, tgt):
    cam.location = pos; d = Vector(tgt) - Vector(pos); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


look((1.0, -23.0, 21.0), (1.1, -0.2, 0.0))
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 2400, 1600
try:
    sc.eevee.use_raytracing = True; sc.eevee.use_shadows = True
except Exception: pass
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy" if "AgX - Punchy" in [i.identifier for i in sc.view_settings.bl_rna.properties["look"].enum_items] else "None"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BASE, "harita3d.blend"))


def render(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    labels = []
    for name, px, py, kind, size in places:
        x, y = to_xy(px, py); z = hz(px, py)
        if kind == "bulut": z = 5.2
        co = world_to_camera_view(sc, cam, Vector((x, y, max(z, 0.0))))
        labels.append([name, co.x * sc.render.resolution_x, (1 - co.y) * sc.render.resolution_y, kind, size])
    json.dump(labels, open(path + ".json", "w"), ensure_ascii=False)
    return labels
