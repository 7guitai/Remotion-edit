"""各フレームで、ビー玉が画面のどこに写るか（0..1）を調べる。外に出ていたら知らせる。
blender -b data/chime_preview.blend -P blender/check_framing.py"""
import bpy
from bpy_extras.object_utils import world_to_camera_view
sc = bpy.context.scene
mb = bpy.data.objects["Marble"]
bad = {}
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    cam = ms[-1].camera
    if ms[-1].name in ("D_wide", "H_end"):
        continue
    p = world_to_camera_view(sc, cam, mb.matrix_world.translation)
    ok = 0.05 < p.x < 0.95 and 0.08 < p.y < 0.92 and p.z > 0
    if not ok:
        bad.setdefault(ms[-1].name, []).append((f, round(p.x, 2), round(p.y, 2)))
for k, v in bad.items():
    print("OUT", k, len(v), v[:6], flush=True)
print("CHECKED", flush=True)
