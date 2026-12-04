# Blender: figür kopyalama, poz verme, rüzgar efektleri
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix

SH = 0.4  # nesne ölçeği

def parts_of(col_name):
    out = {}
    for o in bpy.data.collections[col_name].objects:
        if o.type != "MESH": continue
        nm = o.name.split(".")[0]
        for key in ("arm_R", "arm_L", "hand_R", "hand_L", "leg_R", "leg_L", "head", "hair", "baslik", "torso", "hips", "etek"):
            if nm.endswith(key): out[key] = o
    return out

def copy_fig(src_col, dst_name):
    dst = bpy.data.collections.get(dst_name)
    if dst:
        for o in list(dst.objects): bpy.data.objects.remove(o, do_unlink=True)
    else:
        dst = bpy.data.collections.new(dst_name); bpy.context.scene.collection.children.link(dst)
    src = parts_of(src_col); new = {}
    base = src["torso"].location.copy()
    for k, o in src.items():
        c = o.copy(); dst.objects.link(c)
        c.location = o.location - base          # figür kökü (0,0,0.245)'e göre
        c.location.z += base.z
        new[k] = c
    bpy.context.view_layer.update()
    return new, dst

def _rot_about(obj, pivot_local, axis, ang):
    """pivot ve eksen figür-yerel (ölçeksiz mesh) koordinatında"""
    pw = obj.matrix_world @ Vector(pivot_local)
    aw = (obj.matrix_world.to_3x3() @ Vector(axis)).normalized()
    R = Matrix.Translation(pw) @ Matrix.Rotation(ang, 4, aw) @ Matrix.Translation(-pw)
    obj.matrix_world = R @ obj.matrix_world

def pose(P, armR=0, armL=0, legR=0, legL=0, head=0, handR=0, handL=0):
    """açılar derece. kol: + = öne/yukarı kaldır. bacak: + = öne. kafa: + = sola (figürün solu)"""
    for side, a in (("R", armR), ("L", armL)):
        if not a: continue
        sx = -1 if side == "R" else 1
        axis = (sx * 0.986, 0, 0.165)
        ang = math.radians(a) * (1 if side == "R" else -1)
        for k in ("arm_" + side, "hand_" + side):
            if k in P: _rot_about(P[k], (sx * 0.622, 0, -0.36), axis, ang)
    for side, a in (("R", legR), ("L", legL)):
        if a and "leg_" + side in P: _rot_about(P["leg_" + side], (0, 0, -1.76), (1, 0, 0), -math.radians(a))
    if head:
        for k in ("head", "hair", "baslik"):
            if k in P: _rot_about(P[k], (0, 0, 0), (0, 0, 1), math.radians(head))

def place(P, loc=(0, 0, 0), rotz=0, tilt=0, roll=0):
    """tüm figürü taşı/döndür (kök: ayak tabanı merkezi)"""
    foot = Vector((0, 0, 0.245 - 2.88 * SH))
    R = Matrix.Translation(Vector(loc)) @ Matrix.Rotation(math.radians(rotz), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Y") @ Matrix.Translation(-foot)
    for o in P.values(): o.matrix_world = R @ o.matrix_world

# ---------------- rüzgar malzemesi
def wind_mat(name="ruzgar", col=(0.62, 0.92, 1.0), strength=3.0, alpha=0.55):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    uv = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    # u: boy boyunca 0..1 -> uçlarda sön; v: genişlik 0..1 -> kenarda sön
    m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "SINE"
    k1 = nt.nodes.new("ShaderNodeMath"); k1.operation = "MULTIPLY"; k1.inputs[1].default_value = math.pi
    m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "SINE"
    k2 = nt.nodes.new("ShaderNodeMath"); k2.operation = "MULTIPLY"; k2.inputs[1].default_value = math.pi
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = 1.6
    a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = alpha
    L = nt.links
    L.new(uv.outputs["UV"], sep.inputs[0])
    L.new(sep.outputs[0], k1.inputs[0]); L.new(k1.outputs[0], m1.inputs[0])
    L.new(sep.outputs[1], k2.inputs[0]); L.new(k2.outputs[0], m2.inputs[0])
    L.new(m1.outputs[0], mul.inputs[0]); L.new(m2.outputs[0], mul.inputs[1])
    L.new(mul.outputs[0], pw.inputs[0]); L.new(pw.outputs[0], a.inputs[0])
    L.new(a.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], out.inputs[0])
    try: m.surface_render_method = "BLENDED"
    except Exception: m.blend_method = "BLEND"
    m.use_backface_culling = False
    return m

def vortex(col, mat, center, r0, r1, h, turns, n_strands=6, width=0.05, seed=0, pts=80, phase=0):
    rng = np.random.default_rng(seed); obs = []
    for s in range(n_strands):
        ph = phase + 2 * math.pi * s / n_strands + rng.uniform(-0.3, 0.3)
        z0 = rng.uniform(0, h * 0.25); z1 = rng.uniform(h * 0.7, h)
        tr = turns * rng.uniform(0.6, 1.0)
        P = []; W = []
        for i in range(pts):
            t = i / (pts - 1); z = z0 + (z1 - z0) * t
            r = r0 + (r1 - r0) * (z / h) + 0.04 * math.sin(t * 9 + s)
            a = ph + tr * 2 * math.pi * t
            P.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a), center[2] + z)); W.append(width * (0.5 + 0.8 * math.sin(math.pi * t)))
        obs.append(ribbon_c(col, "ruzgar_%d_%d" % (seed, s), P, W, mat))
    return obs

def ribbon_c(col, name, pts, width, mat):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    P = [Vector(p) for p in pts]; n = len(P)
    L = [0.0]
    for i in range(1, n): L.append(L[-1] + (P[i] - P[i-1]).length)
    left = []; right = []
    for i in range(n):
        t = (P[min(i+1, n-1)] - P[max(i-1, 0)]).normalized()
        side = t.cross(Vector((0, 0, 1)))
        if side.length < 1e-4: side = t.cross(Vector((1, 0, 0)))
        side.normalize(); nz = side.cross(t).normalized()
        w = width[i]
        left.append(bm.verts.new(P[i] + nz * w)); right.append(bm.verts.new(P[i] - nz * w))
    for i in range(n - 1):
        f = bm.faces.new((left[i], right[i], right[i+1], left[i+1]))
        for lp, (u, v) in zip(f.loops, ((L[i]/L[-1], 0), (L[i]/L[-1], 1), (L[i+1]/L[-1], 1), (L[i+1]/L[-1], 0))): lp[uvl].uv = (u, v)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); col.objects.link(o); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    return o

def streak(col, mat, start, direction, length, amp, width, name, waves=1.5, ph=0, pts=60):
    d = Vector(direction).normalized(); side = d.cross(Vector((0, 0, 1))).normalized(); upv = Vector((0, 0, 1))
    P = []; W = []
    for i in range(pts):
        t = i / (pts - 1)
        p = Vector(start) + d * length * t + upv * amp * math.sin(ph + waves * 2 * math.pi * t) + side * amp * 0.5 * math.cos(ph + waves * math.pi * t)
        P.append(p); W.append(width * math.sin(math.pi * t) ** 0.7)
    return ribbon_c(col, name, P, W, mat)

def leaf_mesh():
    me = bpy.data.meshes.get("yaprak")
    if me: return me
    me = bpy.data.meshes.new("yaprak"); bm = bmesh.new()
    pts = []
    for i in range(16):
        a = 2 * math.pi * i / 16; pts.append(bm.verts.new((0.06 * math.cos(a), 0.028 * math.sin(a) * (1 - 0.3 * math.cos(a)), 0.006 * math.cos(2 * a))))
    bm.faces.new(pts); bm.to_mesh(me); bm.free()
    return me

def leaves(col, center, n, r0, r1, h, seed=1, colors=((96, 160, 60), (140, 186, 70), (200, 190, 80))):
    rng = np.random.default_rng(seed); me = leaf_mesh()
    mats = []
    for i, c in enumerate(colors):
        m = bpy.data.materials.get("yaprak_%d" % i) or bpy.data.materials.new("yaprak_%d" % i); m.use_nodes = True
        b = [x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"][0]
        b.inputs["Base Color"].default_value = (*[(v/255) ** 2.2 for v in c], 1); b.inputs["Roughness"].default_value = 0.4
        try: b.inputs["Subsurface Weight"].default_value = 0.2
        except Exception: pass
        mats.append(m)
    obs = []
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi); z = rng.uniform(0, h); r = r0 + (r1 - r0) * z / h + rng.uniform(-0.1, 0.1)
        o = bpy.data.objects.new("yaprak_o", me); col.objects.link(o)
        o.location = (center[0] + r * math.cos(a), center[1] + r * math.sin(a), center[2] + z)
        o.rotation_euler = (rng.uniform(0, 6.28), rng.uniform(0, 6.28), a + 1.57)
        s = rng.uniform(0.7, 1.3); o.scale = (s, s, s)
        o.active_material = mats[i % len(mats)]; o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mats[i % len(mats)]
        obs.append(o)
    return obs


# ---------------- sahne yardımcıları
def teaser_world(c_center=(0.10, 0.42, 0.52), c_edge=(0.01, 0.03, 0.07)):
    w = bpy.data.worlds.get("TeaserWorld") or bpy.data.worlds.new("TeaserWorld"); w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld"); bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-0.5, -0.45, 0); mp.inputs["Scale"].default_value = (1.0, 1.3, 1)
    gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*c_edge, 1); cr.color_ramp.elements[1].color = (*c_center, 1)
    cr.color_ramp.elements[0].position = 0.0; cr.color_ramp.elements[1].position = 0.75
    L = nt.links
    L.new(tc.outputs["Window"], mp.inputs[0]); L.new(mp.outputs[0], gr.inputs[0]); L.new(gr.outputs["Fac"], cr.inputs[0])
    L.new(cr.outputs[0], bg.inputs[0]); L.new(bg.outputs[0], out.inputs[0])
    bg.inputs["Strength"].default_value = 1.0
    return w

def light(col, name, kind, loc, rot, energy, color, size=1.0):
    ld = bpy.data.lights.get(name) or bpy.data.lights.new(name, kind)
    ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size
    o = bpy.data.objects.new(name, ld); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o

def aim(o, target):
    d = Vector(target) - o.location; o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

def baseplate(col, loc, color_code=2, name="zemin"):
    me = bpy.data.meshes.get("bp_3811_%d" % color_code)
    if me is None:
        def mm(c):
            return plastic("bp_c%d" % c, LDCOL.get(c if c != 16 else color_code, (80, 140, 60)), 0.35)
        tris = ld_tris("3811.dat", color_code)
        me = ld_mesh("bp_3811_%d" % color_code, tris, mm)
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.scale = (SH, SH, SH); o.location = loc
    return o

def hand_pos(P, side):
    o = P["hand_" + side]; bpy.context.view_layer.update()
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return sum(vs, Vector()) / len(vs)
