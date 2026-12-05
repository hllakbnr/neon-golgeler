# Aga için özgün, detaylı yüz baskısı: kafa silindirine oturan ince çokgen "baskı" katmanı (Blender).
import bpy, bmesh, math
from mathutils import Vector
R = 0.5213 + 0.0025          # kafa yarıçapı (yerel) + baskı payı
def P(u, v):
    a = u / R
    return Vector((R * math.sin(a), -R * math.cos(a), v))
def ellipse(cx, cy, rx, ry, n=20):
    return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
def stroke(pts, w0, w1=None):
    """çizgiyi şeride çevir (uçlara doğru incelme w0->w1)"""
    w1 = w0 if w1 is None else w1
    L, R_ = [], []
    n = len(pts)
    for i, (x, y) in enumerate(pts):
        a = pts[max(i - 1, 0)]; b = pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        nx, ny = -dy / l, dx / l
        t = i / (n - 1); w = (w0 * (1 - t) + w1 * t) / 2
        tp = math.sin(math.pi * t) ** 0.35 if w1 == w0 else 1.0
        L.append((x + nx * w * tp, y + ny * w * tp)); R_.append((x - nx * w * tp, y - ny * w * tp))
    return L + R_[::-1]
def bez(p0, p1, p2, n=12):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / (n - 1) for i in range(n)]]
SHAPES = []   # (poly, malzeme, katman)
V0 = -0.42
# gözler
for s in (-1, 1):
    SHAPES.append((ellipse(s * 0.115, V0 + 0.06, 0.030, 0.042), "siyah", 1))
    SHAPES.append((ellipse(s * 0.115 + 0.010, V0 + 0.077, 0.010, 0.012, 10), "beyaz", 2))
    SHAPES.append((stroke(bez((s * 0.075, V0 + 0.10), (s * 0.115, V0 + 0.118), (s * 0.155, V0 + 0.098)), 0.008, 0.004), "siyah", 1))   # üst kapak
    SHAPES.append((stroke(bez((s * 0.085, V0 + 0.012), (s * 0.12, V0 + 0.0), (s * 0.15, V0 + 0.015)), 0.006, 0.003), "ten_koyu", 1))  # göz altı
# kaşlar: kalın, içe doğru aşağı (kararlı bakış)
for s in (-1, 1):
    br = [(s * 0.045, V0 + 0.128), (s * 0.10, V0 + 0.148), (s * 0.16, V0 + 0.158), (s * 0.205, V0 + 0.150)]
    SHAPES.append((stroke(br, 0.034, 0.016), "siyah", 1))
# kaşta yara izi (karakterin sağ kaşı): kaşı bölen açık çizgi + altında ince iz
SHAPES.append((stroke([(-0.150, V0 + 0.182), (-0.128, V0 + 0.122)], 0.010), "ten", 3))
SHAPES.append((stroke([(-0.126, V0 + 0.118), (-0.118, V0 + 0.098)], 0.006, 0.003), "ten_koyu", 3))
# burun
SHAPES.append((stroke(bez((-0.022, V0 - 0.040), (0.0, V0 - 0.058), (0.026, V0 - 0.042)), 0.008, 0.004), "ten_koyu", 1))
# elmacık çizgileri
for s in (-1, 1):
    SHAPES.append((stroke(bez((s * 0.17, V0 - 0.01), (s * 0.19, V0 - 0.05), (s * 0.18, V0 - 0.09)), 0.007, 0.003), "ten_koyu", 1))
# ağız: kendinden emin yarım gülüş (sağa doğru kalkık)
SHAPES.append((stroke(bez((-0.085, V0 - 0.118), (0.0, V0 - 0.128), (0.078, V0 - 0.100)), 0.013, 0.009), "siyah", 1))
SHAPES.append((stroke(bez((0.074, V0 - 0.090), (0.090, V0 - 0.100), (0.086, V0 - 0.118)), 0.006, 0.003), "siyah", 1))   # gamze
SHAPES.append((stroke(bez((-0.035, V0 - 0.150), (0.0, V0 - 0.158), (0.035, V0 - 0.150)), 0.007, 0.004), "ten_koyu", 1))   # alt dudak gölgesi
SHAPES.append((stroke(bez((-0.03, V0 - 0.215), (0.0, V0 - 0.222), (0.03, V0 - 0.215)), 0.006, 0.003), "ten_koyu", 1))      # çene


def build_face(head_obj, mats):
    bm = bmesh.new()
    me = bpy.data.meshes.new("aga_yuz_baski")
    order = ["ten", "ten_koyu", "siyah", "beyaz"]
    for poly, mname, layer in SHAPES:
        off = 0.0006 * layer
        cen = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
        vc = bm.verts.new(P(cen[0], cen[1]) * (1 + off / R))
        ring = [bm.verts.new(P(u, v) * (1 + off / R)) for (u, v) in poly]
        for i in range(len(ring)):
            f = bm.faces.new((vc, ring[i], ring[(i + 1) % len(ring)]))
            f.material_index = order.index(mname)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(Vector((c.x, c.y, 0))) < 0: f.normal_flip()
    bm.to_mesh(me); bm.free()
    for n in order: me.materials.append(mats[n])
    ob = bpy.data.objects.get("aga_yuz")
    if ob: bpy.data.objects.remove(ob, do_unlink=True)
    ob = bpy.data.objects.new("aga_yuz", me)
    for c in head_obj.users_collection: c.objects.link(ob)
    ob.parent = head_obj; ob.matrix_parent_inverse.identity()
    return ob
