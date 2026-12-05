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
im_h = set_img("aga_kalca", aga_kargo_kalca())
im_l = set_img("aga_bacak", aga_kargo_bacak())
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
      "ceket_kol": ("aga_ceket_kol", im_k, BORDO), "pantolon": ("aga_pantolon", None, KARGO),
      "kot_kalca": ("aga_kalca", im_h, KARGO), "kot_bacak": ("aga_bacak", im_l, KARGO)}
for o in new.values(): remat(o, mp)
# yüz: 3626cp8k (kendinden emin gülümseme)
hd = new["head"]
hd.data = bpy.data.objects["cand_K3"].data.copy()   # genç, kendinden emin: tek kaş kalkık yarım gülüş
# parmaksız siyah eldivenler
eld = bpy.data.materials.get("aga_eldiven")
if eld: bpy.data.materials.remove(eld)
eld = plastic("aga_eldiven", (30, 30, 33), 0.5, 0.0, 0.2)
for hn in ("hand_R", "hand_L"):
    h = new[hn]
    for i, m in enumerate(h.data.materials):
        if m and m.name == "ten": h.data.materials[i] = eld
# saç: LDraw 62810 (geriye taranmış), koyu kahve
old = bpy.data.materials.get("aga_sac")
if old: bpy.data.materials.remove(old)
sac = plastic("aga_sac", (28, 22, 20), 0.35, 0.0, 0.3)
hr = new["hair"]
me = ld_mesh("aga_sac_62810", ld_tris("62810.dat", 16), lambda c: sac)
hr.data = me
hr.location.z += 0.41
result_info = {k: [round(v, 3) for v in o.dimensions] for k, o in new.items()}
