# Blender: LDrawFig (Kevin normal) kopyalanır, "Aga" koleksiyonunda özgün kıyafet/yüz/saçla kurulur.
import bpy, os
B = os.path.join(os.path.expanduser("~"), "Documents", "NeonGolgeler_Kaan")
for f in ("yardim.py", "ld.py", "detay.py", "aga.py"):
    exec(open(os.path.join(B, f), encoding="utf-8").read())
exec(open(os.path.join(B, "uygula.py"), encoding="utf-8").read())

col = bpy.data.collections.get("Aga") or bpy.data.collections.new("Aga")
if col.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(col)
for o in list(col.objects): bpy.data.objects.remove(o, do_unlink=True)
OFF = 3.0
src = bpy.data.collections["LDrawFig"].objects
new = {}
for o in src:
    c = o.copy(); c.data = o.data.copy(); c.name = "aga_" + o.name
    c.location.x += OFF
    col.objects.link(c); new[o.name] = c
# dokular
im_g = set_img("aga_govde_atlas", aga_ceket())
im_k = set_img("aga_kol", kol(base=BORDO, cuff=KEHR, cuff_rib=True, seed=33))
im_h = set_img("aga_kalca", aga_kot_kalca())
im_l = set_img("aga_bacak", aga_kot_bacak())
def remat(obj, mapping):
    for i, m in enumerate(obj.data.materials):
        if m and m.name in mapping:
            nm, img, base = mapping[m.name]
            mm = bpy.data.materials.get(nm)
            if mm is None:
                mm = m.copy(); mm.name = nm
                b = next(n for n in mm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                if base is not None: b.inputs["Base Color"].default_value = (*lin(base), 1)
                for n in mm.node_tree.nodes:
                    if n.type == "TEX_IMAGE" and img is not None: n.image = img
            obj.data.materials[i] = mm
for _nm in ("aga_ceket", "aga_govde_baski", "aga_ceket_kol", "aga_pantolon", "aga_kalca", "aga_bacak"):
    _m = bpy.data.materials.get(_nm)
    if _m: bpy.data.materials.remove(_m)
mp = {"ceket": ("aga_ceket", None, BORDO), "govde_baski": ("aga_govde_baski", im_g, None),
      "ceket_kol": ("aga_ceket_kol", im_k, BORDO), "pantolon": ("aga_pantolon", None, KOT),
      "kot_kalca": ("aga_kalca", im_h, KOT), "kot_bacak": ("aga_bacak", im_l, KOT)}
for o in new.values(): remat(o, mp)
# yüz: 3626cp8k (kendinden emin gülümseme)
hd = new["head"]
def _mm(c, skin=bpy.data.materials["ten"]):
    if c == 16: return skin
    n = "ld_c%d" % c
    return bpy.data.materials.get(n) or plastic(n, LDCOL.get(c, (128, 128, 128)), 0.3, 0.0, 0.4)
hd.data = ld_mesh("aga_kafa_cp7g", ld_tris("3626cp7g.dat", 16), _mm)   # seçilen yüz: sakin gülümseme
# parmaksız siyah eldivenler
eld = bpy.data.materials.get("aga_eldiven")
if eld: bpy.data.materials.remove(eld)
eld = plastic("aga_eldiven", (30, 30, 33), 0.5, 0.0, 0.2)
for hn in ("hand_R", "hand_L"):
    h = new[hn]
    for i, m in enumerate(h.data.materials):
        if m and m.name == "ten": h.data.materials[i] = eld
# saç: LDraw 20597 (kısa dağınık, kalkık tutam), siyah
old = bpy.data.materials.get("aga_sac")
if old: bpy.data.materials.remove(old)
sac = plastic("aga_sac", (84, 56, 36), 0.35, 0.0, 0.3)   # ölçülü kahve
hr = new["hair"]
me = ld_mesh("aga_sac_20597", ld_tris("20597.dat", 16), lambda c: sac)   # seçilen saç
hr.data = me
hr.location.z += 0.41
result_info = {k: [round(v, 3) for v in o.dimensions] for k, o in new.items()}
