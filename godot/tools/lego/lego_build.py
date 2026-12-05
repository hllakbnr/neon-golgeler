# LEGO yapı kurucu — kullanıcının Blender'ında çalışır (yardim.py + ld.py yüklendikten sonra exec edilir).
# Birim: LDraw LDU. Yerleşim tuğla ızgarasında: 1 stud = 20 LDU, 1 plaka = 8 LDU, 1 tuğla = 24 LDU.
# Blender'da mesh LDU*0.04, nesne ölçeği 0.4 (Kevin/Gwen ile aynı) -> oyunda Lego.SCALE (1.1) ile çarpılır.
import bpy, bmesh, math, os
from mathutils import Matrix, Vector

STUD_TOP = {"stud.dat", "stud2.dat", "stud2a.dat", "stud10.dat", "stud15.dat", "stud9.dat", "stud-logo.dat", "stud17a.dat"}
UNDER = {"stud3.dat", "stud3a.dat", "stud4.dat", "stud4a.dat", "stud4o.dat", "stud4h.dat", "stud4s.dat", "stud6.dat",
         "stud6a.dat", "stud12.dat", "stud16.dat", "stud18a.dat"}
TRANS = {33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 52, 54, 57, 231, 234, 284, 285, 293}
GLOW = {}   # renk kodu -> ışıma (fener içi vb.)

_pmemo = {}
GAP = 0.3   # LDU: parça derzi (yarım genişlik)
# İç oyuk temizliği: bu parçaların alt boşluğu (tavan + iç dikey duvarlar) hiç görünmez -> atılır.
# Kemer, pencere, kapı, ters eğim gibi altı görünen parçalar BU LİSTEDE OLMAMALI.
HOLLOW = {"85984", "54200", "3001", "3002", "3003", "3004", "3005", "3008", "3009", "3010", "3622", "3037", "3038", "3039", "3040b", "3041",
          "3042", "3043", "3044b", "3045", "3048b", "4445", "4286", "3298", "3297", "3299", "61678",
          "3020", "3021", "3022", "3023b", "3024", "3031", "3030", "3032", "3034", "3035", "3036", "3033", "3027", "3028", "3029",
          "3710", "3666", "3460", "3832", "4282", "41539", "92438", "3958", "2357", "6111", "6112", "3007", "3006"}
ROUND = {"3941", "3062b", "6143", "3943b", "4589", "3942c"}   # yuvarlak: iç oyuk eksene uzaklıkla ayıklanır
TEXTURED = {"30136", "30137", "98283", "2877"}   # dış yüzü oluklu: yalnız derindeki iç yüzler atılır
_cmemo = {}


def _collect(name, color, M, tris, studs, under=False):
    """name alt dosyasını M dönüşümüyle topla. studs: [(Matrix, color)] — üst studlar ayrı (örtülenler sonra atılır)."""
    key = (name.lower(), color)
    if key not in _pmemo:
        loc_tris, loc_studs = [], []
        t = ld_fetch(name)
        if t:
            for line in t.splitlines():
                p = line.split()
                if not p: continue
                c = int(p[1]) if len(p) > 1 and p[1].lstrip("-").isdigit() else 16
                cc = color if c == 16 else c
                if p[0] == "1" and len(p) >= 15:
                    v = list(map(float, p[2:14])); sub = " ".join(p[14:]).lower().replace("\\", "/")
                    m = Matrix(((v[3], v[4], v[5], v[0]), (v[6], v[7], v[8], v[1]), (v[9], v[10], v[11], v[2]), (0, 0, 0, 1)))
                    base = sub.split("/")[-1]
                    if base in UNDER and not under: continue
                    if base in STUD_TOP: loc_studs.append((m, cc)); continue
                    st, ss = [], []
                    _collect(sub, cc, Matrix.Identity(4), st, ss, under)
                    for tri, tc in st: loc_tris.append((tuple(m @ x for x in tri), tc))
                    for sm, sc in ss: loc_studs.append((m @ sm, sc))
                elif p[0] == "3" and len(p) >= 11:
                    q = list(map(float, p[2:11])); loc_tris.append(((Vector(q[0:3]), Vector(q[3:6]), Vector(q[6:9])), cc))
                elif p[0] == "4" and len(p) >= 14:
                    q = list(map(float, p[2:14])); a, b, c2, d = Vector(q[0:3]), Vector(q[3:6]), Vector(q[6:9]), Vector(q[9:12])
                    loc_tris.append(((a, b, c2), cc)); loc_tris.append(((a, c2, d), cc))
        _pmemo[key] = (loc_tris, loc_studs)
    lt, ls = _pmemo[key]
    if M == Matrix.Identity(4):
        tris.extend(lt); studs.extend(ls)
    else:
        for tri, tc in lt: tris.append((tuple(M @ x for x in tri), tc))
        for sm, sc in ls: studs.append((M @ sm, sc))


def cull(pt, round_=False, margin=1.5):
    """görünmeyen iç oyuk üçgenlerini at (LDraw y aşağı; normal yönleri tutarsız olabildiği için mutlak değer)"""
    if not pt: return pt
    lo, hi = _bbox(pt); out = []
    cx, cz, r = (lo.x + hi.x) / 2, (lo.z + hi.z) / 2, min(hi.x - lo.x, hi.z - lo.z) / 2
    for tri, c in pt:
        a, b, d = tri; n = (b - a).cross(d - a)
        if n.length < 1e-9: continue
        n.normalize(); cen = (a + b + d) / 3
        flat_mid = abs(n.y) > 0.98 and lo.y + 1.0 < cen.y < hi.y - 1.0
        if round_:
            inner_v = abs(n.y) < 0.3 and math.hypot(cen.x - cx, cen.z - cz) < r - 1.5
        else:
            inner_v = abs(n.y) < 0.3 and lo.x + margin < cen.x < hi.x - margin and lo.z + margin < cen.z < hi.z - margin
        if flat_mid or inner_v: continue
        out.append((tri, c))
    return out


def part_tris(part, color):
    """parça üçgenleri (+ stud matrisleri); HOLLOW parçalar iç oyuktan arındırılır"""
    key = (part.lower(), color)
    if key not in _cmemo:
        pt, ps = [], []
        _collect(part, color, Matrix.Identity(4), pt, ps)
        nm = part.lower().replace(".dat", "")
        if nm in HOLLOW: pt = cull(pt)
        elif nm in ROUND: pt = cull(pt, True)
        elif nm in TEXTURED: pt = cull(pt, False, 3.5)
        _cmemo[key] = (pt, ps)
    return _cmemo[key]


def rot_y(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Y")


class Yapi:
    """parça listesi + çarpışma kutuları. Koordinat: ızgara (stud x, stud z, plaka katı y)."""
    def __init__(self, name):
        self.name = name; self.parts = []; self.cols = []; self.lights = []; self.nostud = []; self.extra = []

    def ldu(self, gx, gz, layer):
        # LDraw: y aşağı. layer = zeminden plaka katı sayısı (parçanın ÜST yüzü)
        return Vector((gx * 20.0, -layer * 8.0, gz * 20.0))

    def add(self, part, color, gx, gz, top_layer, ry=0, M=None):
        """parçanın üst yüzü top_layer plaka yüksekliğinde; gx,gz parça merkezi (stud cinsinden, yarım olabilir)"""
        T = Matrix.Translation(self.ldu(gx, gz, top_layer)) @ rot_y(ry)
        if M is not None: T = T @ M
        self.parts.append((part, color, T)); return T

    def add_ldu(self, part, color, M):
        self.parts.append((part, color, M))

    def col_box(self, gx0, gz0, l0, gx1, gz1, l1):
        """çarpışma kutusu (ızgara köşeleri, stud/plaka)"""
        self.cols.append((Vector((gx0 * 20, -l1 * 8, gz0 * 20)), Vector((gx1 * 20, -l0 * 8, gz1 * 20))))

    def quad(self, pts, color):
        """serbest dörtgen (LDU noktaları) — çatı arkalığı gibi görünmez dolgu yüzeyleri; iki yüzlü eklenir"""
        a, b, c, d = [Vector(p) for p in pts]
        for t in ((a, b, c), (a, c, d), (a, c, b), (a, d, c)): self.extra.append((t, color))

    def merge(self, sub, M):
        """alt yapıyı M dönüşümüyle (LDU) bu yapıya kat: parçalar, serbest üçgenler, döndürülmüş çarpışma kutuları, ışıklar"""
        for (part, color, T) in sub.parts: self.parts.append((part, color, M @ T))
        for (tri, c) in sub.extra: self.extra.append((tuple(M @ v for v in tri), c))
        for cbox in sub.cols:
            lo, hi = cbox[0], cbox[1]; Mc = cbox[2] if len(cbox) > 2 else Matrix.Identity(4)
            self.cols.append((lo, hi, M @ Mc))
        for (p, c, e) in sub.lights: self.lights.append((M @ p, c, e))
        for b in sub.nostud:
            cs = [M @ Vector((x, yy, z)) for x in (b[0], b[2]) for yy in (b[4], b[5]) for z in (b[1], b[3])]
            self.nostud.append((min(v.x for v in cs), min(v.z for v in cs), max(v.x for v in cs), max(v.z for v in cs), min(v.y for v in cs), max(v.y for v in cs)))

    def blob(self, cx, cz, yc, r, color, sub=1):
        """alçak çokgen küre (ağaç tacı vb.); cx,cz stud, yc LDU yukarı"""
        import bmesh as _bm
        bm = _bm.new(); _bm.ops.create_icosphere(bm, subdivisions=sub, radius=r)
        for f in bm.faces:
            vs = [Vector((cx * 20 + v.co.x, -(yc + v.co.z), cz * 20 + v.co.y)) for v in f.verts]
            for i in range(1, len(vs) - 1): self.extra.append(((vs[0], vs[i + 1], vs[i]), color))
        bm.free()

    def hide_studs(self, gx0, gz0, gx1, gz1, l0=-999, l1=999):
        """bu kutudaki studlar (iç mekân, görünmeyen) çizilmez"""
        self.nostud.append((gx0 * 20, gz0 * 20, gx1 * 20, gz1 * 20, -l1 * 8, -l0 * 8))

    def light(self, gx, gz, layer, color=(1.0, 0.75, 0.4), energy=1.0):
        self.lights.append((self.ldu(gx, gz, layer), color, energy))

    # ---------- yüksek düzey yardımcılar
    def wall(self, axis, fixed, a, b, l0, l1, color, gaps=(), brick_len=(4, 2, 1)):
        """duvar: axis "x" -> z hücresi `fixed`, x hücreleri a..b-1; axis "z" -> x hücresi `fixed`, z hücreleri a..b-1.
        Kat l0..l1 (plaka, 3'ün katı), şaşırtmalı 1xN tuğla. gaps: [(ga, gb, la, lb)] hücre ga..gb-1, kat la..lb boş"""
        L = b - a
        files = {1: "3005.dat", 2: "3004.dat", 3: "3622.dat", 4: "3010.dat", 6: "3009.dat", 8: "3008.dat"}
        for row, layer in enumerate(range(l0, l1, 3)):
            free = [True] * L
            for (ga, gb, la, lb) in gaps:
                if la <= layer < lb:
                    for k in range(max(0, ga - a), min(L, gb - a)): free[k] = False
            k = 0; first = True
            while k < L:
                if not free[k]:
                    k += 1; first = True; continue
                n = 1
                order = ((2,) + tuple(brick_len)) if (first and row % 2 == 1) else brick_len
                for cand in order:
                    if k + cand <= L and all(free[k:k + cand]): n = cand; break
                c = a + k + n / 2.0
                if axis == "x": self.add(files[n], color, c, fixed + 0.5, layer + 3, 0)
                else: self.add(files[n], color, fixed + 0.5, c, layer + 3, 90)
                k += n; first = False


BRICKS = {1: "3005.dat", 2: "3004.dat", 3: "3622.dat", 4: "3010.dat", 6: "3009.dat", 8: "3008.dat"}
LOGS = {2: "30136.dat", 4: "30137.dat", 1: "3062b.dat"}
MASON = {2: "98283.dat", 1: "3005.dat"}


def wallc(y, axis, fixed, a, b, l0, l1, colfn, gaps=(), brick_len=(4, 3, 2, 1), files=None):
    """renk desenli duvar: colfn(hücre, kat) -> renk (None = boş). Aynı renkteki koşular şaşırtmalı tuğlalarla dolar."""
    files = files or BRICKS
    brick_len = tuple(n for n in brick_len if n in files)
    for row, layer in enumerate(range(l0, l1, 3)):
        cols = []
        for k in range(a, b):
            c = colfn(k, layer)
            for (ga, gb, la, lb) in gaps:
                if ga <= k < gb and la <= layer < lb: c = None
            cols.append(c)
        k = 0; L = b - a; first = True
        while k < L:
            if cols[k] is None:
                k += 1; first = True; continue
            n = 1
            order = ((2,) + tuple(brick_len)) if (first and row % 2 == 1 and 2 in files) else brick_len
            for cand in order:
                if k + cand <= L and all(cc == cols[k] for cc in cols[k:k + cand]): n = cand; break
            c = a + k + n / 2.0
            if axis == "x": y.add(files[n], cols[k], c, fixed + 0.5, layer + 3, 0)
            else: y.add(files[n], cols[k], fixed + 0.5, c, layer + 3, 90)
            nxt = k + n
            first = nxt < L and cols[nxt] != cols[k]
            k = nxt


def mat_for(code):
    rgb = LDCOL.get(code, (200, 200, 200))
    if code in TRANS:
        m = bpy.data.materials.get("lg_t%d" % code)
        if m is None:
            m = plastic("lg_t%d" % code, rgb, 0.05, 0.0, 0.6)
            b = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
            b.inputs["Alpha"].default_value = 0.45
            try: m.surface_render_method = "BLENDED"
            except Exception: m.blend_method = "BLEND"
        return m
    return bpy.data.materials.get("lg_%d" % code) or plastic("lg_%d" % code, rgb, 0.3, 0.0, 0.3)


def _bbox(tris):
    xs = [v.x for t, _ in tris for v in t]; ys = [v.y for t, _ in tris for v in t]; zs = [v.z for t, _ in tris for v in t]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))


def _mesh_from(name, tris):
    codes = sorted(set(c for _, c in tris))
    bm = bmesh.new()
    for tri, c in tris:
        vs = [bm.verts.new((x.x * 0.04, x.z * 0.04, -x.y * 0.04)) for x in tri]
        try:
            f = bm.faces.new(vs); f.material_index = codes.index(c)
        except Exception: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for c in codes: me.materials.append(mat_for(c))
    for p in me.polygons: p.use_smooth = True
    try: me.set_sharp_from_angle(angle=math.radians(35))
    except Exception: pass
    return me


def build(y, studs=True):
    """Yapi -> (tris, stud_count). Örtülen studlar atılır."""
    tris, stud_list, boxes = [], [], []
    for (part, color, M) in y.parts:
        pt, ps = part_tris(part, color)
        if pt:
            lo, hi = _bbox(pt)
            corners = [M @ Vector((a, b, c)) for a in (lo.x, hi.x) for b in (lo.y, hi.y) for c in (lo.z, hi.z)]
            boxes.append((Vector((min(v.x for v in corners), min(v.y for v in corners), min(v.z for v in corners))),
                          Vector((max(v.x for v in corners), max(v.y for v in corners), max(v.z for v in corners)))))
        if pt:
            # parçalar arasında ince derz: her parça kendi kutusunun merkezine doğru GAP LDU büzülür
            blo, bhi = boxes[-1]; cen = (blo + bhi) / 2; half = (bhi - blo) / 2
            k = Vector(tuple(max(0.5, (h - GAP) / h) if h > GAP * 2 else 1.0 for h in half))
            for tri, tc in pt:
                out = []
                for x in tri:
                    w = M @ x; d = w - cen
                    out.append(Vector((cen.x + d.x * k.x, cen.y + d.y * k.y, cen.z + d.z * k.z)))
                tris.append((tuple(out), tc))
        for sm, sc in ps: stud_list.append((M @ sm, sc))
    tris.extend(y.extra)
    kept = 0
    if studs:
        st, _ = [], []
        _collect("stud.dat", 16, Matrix.Identity(4), st, _)
        # kaba ızgara hash ile örtülme sınaması
        cell = 40.0; grid = {}
        for i, (lo, hi) in enumerate(boxes):
            for gx in range(int(math.floor(lo.x / cell)), int(math.floor(hi.x / cell)) + 1):
                for gz in range(int(math.floor(lo.z / cell)), int(math.floor(hi.z / cell)) + 1):
                    grid.setdefault((gx, gz), []).append(i)
        for sm, sc in stud_list:
            p = sm @ Vector((0, -2.0, 0)); up = sm.to_3x3() @ Vector((0, -1, 0))
            covered = any(b[0] < p.x < b[2] and b[1] < p.z < b[3] and b[4] <= p.y <= b[5] for b in y.nostud)
            if not covered and up.y < -0.9:   # yukarı bakan stud: üstünde parça var mı
                q = p + Vector((0, -3.0, 0))
                for i in grid.get((int(math.floor(q.x / cell)), int(math.floor(q.z / cell))), []):
                    lo, hi = boxes[i]
                    if lo.x + 0.5 < q.x < hi.x - 0.5 and lo.z + 0.5 < q.z < hi.z - 0.5 and lo.y - 0.1 < q.y < hi.y + 0.1:
                        covered = True; break
            if covered: continue
            kept += 1
            for tri, tc in st: tris.append((tuple(sm @ x for x in tri), sc if tc == 16 else tc))
    return tris, kept


def make(y, col):
    """yakın (studlu) + uzak (studsuz, sadeleştirilmiş) nesneler + çarpışma kutuları + ışık işaretleri; collection'a koy"""
    for o in list(col.objects): bpy.data.objects.remove(o, do_unlink=True)
    tris, kept = build(y, True)
    near = bpy.data.objects.new(y.name, _mesh_from(y.name, tris)); col.objects.link(near)
    far_tris, _ = build(y, False)
    far = bpy.data.objects.new(y.name + "_uzak", _mesh_from(y.name + "_uzak", far_tris)); col.objects.link(far)
    dm = far.modifiers.new("sade", "DECIMATE"); dm.ratio = min(0.25, 7000.0 / max(1, len(far_tris)))   # uzak bütçe ≤ 8k
    for o in (near, far): o.scale = (0.4, 0.4, 0.4)
    for i, cbox in enumerate(y.cols):
        lo, hi = cbox[0], cbox[1]; Mc = cbox[2] if len(cbox) > 2 else Matrix.Identity(4)
        me = bpy.data.meshes.new("k"); bm = bmesh.new()
        vs = {}
        for ix, xv in enumerate((lo.x, hi.x)):
            for iy, yv in enumerate((lo.y, hi.y)):
                for iz, zv in enumerate((lo.z, hi.z)):
                    w = Mc @ Vector((xv, yv, zv))
                    vs[(ix, iy, iz)] = bm.verts.new((w.x * 0.04, w.z * 0.04, -w.y * 0.04))
        for f in (((0,0,0),(1,0,0),(1,1,0),(0,1,0)), ((0,0,1),(0,1,1),(1,1,1),(1,0,1)), ((0,0,0),(0,1,0),(0,1,1),(0,0,1)),
                  ((1,0,0),(1,0,1),(1,1,1),(1,1,0)), ((0,0,0),(0,0,1),(1,0,1),(1,0,0)), ((0,1,0),(1,1,0),(1,1,1),(0,1,1))):
            bm.faces.new([vs[k] for k in f])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        k = bpy.data.objects.new("%s_k%d-colonly" % (y.name, i), me); col.objects.link(k); k.parent = near
        k.hide_render = True; k.display_type = "WIRE"
    for i, (p, c, e) in enumerate(y.lights):
        em = bpy.data.objects.new("%s_isik%d" % (y.name, i), None); col.objects.link(em); em.parent = near
        em.location = (p.x * 0.04, p.z * 0.04, -p.y * 0.04); em["isik"] = list(c) + [e]
    return near, far, len(tris), kept


def export(near, far, outdir):
    os.makedirs(outdir, exist_ok=True)
    res = {}
    for objs, fn in (([near] + list(near.children), near.name + ".glb"), ([far], far.name + ".glb")):
        bpy.ops.object.select_all(action="DESELECT")
        for o in objs:
            o.hide_set(False); o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        p = os.path.join(outdir, fn)
        bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=True, export_apply=True,
                                  export_yup=True, export_extras=True, export_lights=False)
        res[fn] = os.path.getsize(p)
    return res


def log(y, axis, fixed, a, b, yc, color, cap=None, r=10.4, seg=10):
    """yatay kütük (LEGO Fortnite kulübe tarzı): eksen 'x' ya da 'z', fixed = diğer eksende merkez (stud),
    a..b uzunluk (stud), yc = merkez yüksekliği (LDU, yukarı pozitif). Uçlar açık renkli halka."""
    cap = cap if cap is not None else color
    ring = []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        ring.append((math.cos(t) * r, math.sin(t) * r * 0.96))
    def P(u, c):
        cu, cv = c
        if axis == "x": return Vector((u * 20, -(yc + cv), fixed * 20 + cu))
        return Vector((fixed * 20 + cu, -(yc + cv), u * 20))
    for i in range(seg):
        c0, c1 = ring[i], ring[(i + 1) % seg]
        q = (P(a, c0), P(b, c0), P(b, c1), P(a, c1))
        y.extra.append(((q[0], q[1], q[2]), color)); y.extra.append(((q[0], q[2], q[3]), color))
    for u, rev in ((a, False), (b, True)):
        cen = P(u, (0, 0))
        for i in range(seg):
            c0, c1 = ring[i], ring[(i + 1) % seg]
            t = (cen, P(u, c1), P(u, c0)) if not rev else (cen, P(u, c0), P(u, c1))
            y.extra.append((t, cap))


def log_wall(y, axis, fixed, a, b, l0, l1, color, cap, holes=(), ext=1.0, phase=0.0, d=20.0):
    """kütük duvar: l0..l1 plaka aralığında d LDU arayla yatay kütükler; holes: [(ha, hb, la, lb)] stud/plaka.
    ext: köşelerde dışarı taşma (stud); phase: ilk kütüğün kaydırması (LDU)"""
    yc = l0 * 8 + d / 2 + phase
    while yc + d / 2 <= l1 * 8 + 0.1:
        segs = [(a - ext, b + ext)]
        for (ha, hb, la, lb) in holes:
            if la * 8 < yc + d / 2 - 2 and lb * 8 > yc - d / 2 + 2:
                ns = []
                for (s0, s1) in segs:
                    if hb <= s0 or ha >= s1: ns.append((s0, s1)); continue
                    if ha > s0: ns.append((s0, ha))
                    if hb < s1: ns.append((hb, s1))
                segs = ns
        for (s0, s1) in segs:
            if s1 - s0 > 0.4: log(y, axis, fixed, s0, s1, yc, color, cap)
        yc += d


def shingle(y, cx, cz, bottom, ry, color, w=2):
    """hafif 'peynir eğim' pulu (85984/54200 görünümünde, ~10 üçgen): alt yüzü bottom katında, alçak kenarı yerel -z'de"""
    hx = w * 10 - 0.35
    T = Matrix.Translation(Vector((cx * 20, -bottom * 8.0, cz * 20))) @ rot_y(ry)
    P = lambda x, yy, z: T @ Vector((x, yy, z))
    a0, a1 = P(-hx, 0, -9.65), P(hx, 0, -9.65)          # ön alt
    b0, b1 = P(-hx, -3.2, -9.65), P(hx, -3.2, -9.65)    # ön dudak üstü
    c0, c1 = P(-hx, -15.6, 9.65), P(hx, -15.6, 9.65)    # arka üst
    d0, d1 = P(-hx, 0, 9.65), P(hx, 0, 9.65)            # arka alt
    for q in ((b0, b1, c1, c0), (a0, a1, b1, b0), (d1, d0, c0, c1), (a0, b0, c0, d0), (a1, d1, c1, b1)):
        y.extra.append(((q[0], q[2], q[1]), color)); y.extra.append(((q[0], q[3], q[2]), color))
