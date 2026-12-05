# Merdiven altı kaya kaması: basamakların oturduğu eğik kaya kütlesi (manastır sahnesi, Blender).
# Kaya_Ana'nın değiştiricilerini (yumru, ince, şerit, yumuşat) ve KayaCimen malzemesini kopyalar.
import bpy, bmesh
from mathutils import Vector


def kama(name, a, b, base_z, hw=9.0, ext=10.0, drop=0.35):
    sc = bpy.context.scene
    src = bpy.data.objects["Kaya_Ana"]
    a = Vector(a); b = Vector(b)
    d = Vector((b.x - a.x, b.y - a.y, 0)); L = d.length; u = d / L; s = Vector((-u.y, u.x, 0))
    a2 = a - u * 2.0; b2 = b + u * ext
    tops = [Vector((a2.x, a2.y, a.z - drop)), Vector((b.x, b.y, b.z - drop)), Vector((b2.x, b2.y, b.z - drop))]
    pts = [p + s * sg * hw for p in tops for sg in (-1, 1)]
    for p in (a2, b2):
        for sg in (-1, 1): pts.append(Vector((p.x, p.y, base_z - 25)) + s * sg * (hw + 4))
    bm = bmesh.new()
    for p in pts: bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.get(name) or bpy.data.objects.new(name, me); o.data = me
    if o.name not in sc.collection.objects: sc.collection.objects.link(o)
    for m in list(o.modifiers): o.modifiers.remove(m)
    rm = o.modifiers.new("remesh", 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.6
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier="remesh")
    o.vertex_groups.clear()
    vg = o.vertex_groups.new(name="yan"); full = []
    for v in o.data.vertices:
        t = min(1.0, max(0.0, (0.55 - v.normal.z) / 0.3))
        if t > 0.999: full.append(v.index)
        elif t > 0: vg.add([v.index], t, 'REPLACE')
    vg.add(full, 1.0, 'REPLACE')
    for nm in ("yumru", "ince", "serit", "yumusat"):
        s0 = src.modifiers[nm]; dd = o.modifiers.new(nm, s0.type)
        for p in ("strength", "mid_level", "texture_coords", "vertex_group", "factor", "iterations"):
            if hasattr(s0, p): setattr(dd, p, getattr(s0, p))
        if hasattr(s0, "texture"): dd.texture = s0.texture; dd.texture_coords_object = s0.texture_coords_object
    o.modifiers["yumru"].strength *= 0.5
    o.data.materials.clear(); o.data.materials.append(bpy.data.materials["KayaCimen"])
    for p in o.data.polygons: p.use_smooth = True
    return o
