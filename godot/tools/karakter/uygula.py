# Blender içinde: detay dokularını karakterlere uygula
import bpy, bmesh, math, numpy as np
from mathutils import Vector

def set_img(name, t):
    arr = t.rgba(); h, w = arr.shape[:2]
    im = bpy.data.images.get(name)
    if im is None: im = bpy.data.images.new(name, w, h)
    if tuple(im.size) != (w, h): im.scale(w, h)
    im.pixels.foreach_set(arr.ravel()); im.pack(); return im

def tex_mat(src, name, img):
    """src malzemesini kopyala (metalik vb. korunur), taban rengini dokuya bağla"""
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials[src].copy(); m.name = name
    nt = m.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
    t = [n for n in nt.nodes if n.type == "TEX_IMAGE"]
    t = t[0] if t else nt.nodes.new("ShaderNodeTexImage")
    t.image = img; t.interpolation = "Cubic"; t.location = (b.location.x - 400, b.location.y)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); return m

def uvl(me):
    return me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UV")

def fix_seam(me, l):
    for p in me.polygons:
        us = [l.data[i].uv.x for i in p.loop_indices]
        if max(us) - min(us) > 0.5:
            for i in p.loop_indices:
                if l.data[i].uv.x < 0.5: l.data[i].uv.x += 1.0

def arm_uv(obj, mat):
    me = obj.data; l = uvl(me)
    co = np.array([v.co[:] for v in me.vertices])
    z = co[:, 2]; zr = z.max() - z.min()
    sh = co[z > z.max() - 0.25 * zr].mean(0); wr = co[z < z.min() + 0.2 * zr].mean(0)
    a = Vector(wr - sh); L = a.length; a.normalize()
    f = Vector((0, -1, 0)); f = (f - a * f.dot(a)).normalized(); s = a.cross(f)
    for p in me.polygons:
        for li in p.loop_indices:
            r = Vector(co[me.loops[li].vertex_index]) - Vector(sh)
            t = r.dot(a) / L; rr = r - a * r.dot(a)
            th = math.atan2(rr.dot(s), rr.dot(f))
            l.data[li].uv = (0.5 + th / (2 * math.pi), max(0.0, min(1.0, 1.0 - t)))
    fix_seam(me, l)
    me.materials[0] = mat
    for i in range(1, len(me.materials)):
        pass

def cyl_uv(obj, mat_index=None):
    me = obj.data; l = uvl(me); zs = [v.co.z for v in me.vertices]; z0, z1 = min(zs), max(zs)
    for p in me.polygons:
        if mat_index is not None: p.material_index = mat_index
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            th = math.atan2(c.x, -c.y)
            l.data[li].uv = (0.5 + th / (2 * math.pi), (c.z - z0) / (z1 - z0))
    fix_seam(me, l)

def front_uv2(obj, mat_index, flip=False, cond=None):
    me = obj.data; l = uvl(me)
    xs = [v.co.x for v in me.vertices]; zs = [v.co.z for v in me.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    for p in me.polygons:
        if p.normal.y < -0.5 and (cond is None or cond(p)):
            p.material_index = mat_index
            for li in p.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                u = (c.x - x0) / (x1 - x0); u = 1 - u if flip else u
                l.data[li].uv = (u, (c.z - z0) / (z1 - z0))

def add_slot(obj, mat):
    me = obj.data
    for i, m in enumerate(me.materials):
        if m == mat: return i
    me.materials.append(mat); return len(me.materials) - 1

def lego_surface(m):
    """sadece Blender görüntüsü için: mikro doku + pürüzlülük farkı (oyuna aktarımda yok sayılır)"""
    if not m or not m.use_nodes or "lego_yuzey" in m.node_tree.nodes: return
    nt = m.node_tree; b = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.name = "lego_yuzey"; nz.inputs["Scale"].default_value = 900; nz.inputs["Detail"].default_value = 2
    bm = nt.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.025; bm.inputs["Distance"].default_value = 0.002
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    r = b.inputs["Roughness"].default_value
    b.inputs["Roughness"].default_value = max(r, 0.32)
    try: b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Coat Roughness"].default_value = 0.12
    except Exception: pass
    b.inputs["Specular IOR Level"].default_value = 0.45
    b.location  # no-op
