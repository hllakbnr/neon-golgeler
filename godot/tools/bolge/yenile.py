# Blender: bolge.blend içinde B_* koleksiyonlarını yeniden kur ve önizleme çek. exec(open(...).read()) ile çalışır.
import bpy, os, math
from mathutils import Vector
BB = os.path.join(os.path.expanduser("~"), "Documents", "NeonGolgeler_Kaan", "bolge")
for n in [c.name for c in bpy.data.collections if c.name.startswith("B_")]:
    c = bpy.data.collections[n]
    for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(c)
for m in list(bpy.data.meshes):
    if m.users == 0: bpy.data.meshes.remove(m)
NS = {}
exec(open(os.path.join(BB, "bolge_blender.py"), encoding="utf-8").read(), NS)
for f in KUR: NS[f]()
sc = bpy.context.scene
cam = bpy.data.objects.get("Kam")
if not cam:
    cd = bpy.data.cameras.new("Kam"); cam = bpy.data.objects.new("Kam", cd); sc.collection.objects.link(cam)
sc.camera = cam; cam.data.clip_end = 5000
sc.render.resolution_x = 1280; sc.render.resolution_y = 720
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
def shot(loc, tgt, fn, lens=35):
    cam.location = Vector(loc); cam.data.lens = lens
    cam.rotation_euler = (Vector(tgt) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(BB, fn); bpy.ops.render.render(write_still=True)
for s_ in SHOTS: shot(*s_)
bpy.ops.wm.save_mainfile()
