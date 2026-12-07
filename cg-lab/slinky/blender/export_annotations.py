"""ラベルの位置: 毎フレーム、下の端・玉・「知らせ」の位置を画面の座標（左上 0,0 → 右下 1,1）にして data/annotations.json へ。
blender -b data/slinky.blend -P blender/export_annotations.py"""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT = Path(bpy.data.filepath).parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402
sc = bpy.context.scene
RC = 0.036
BX = bpy.data.objects["Ball"].location.x
out = {"bottom": [], "ball": [], "front": [], "top": [], "bottomR": [], "frontR": []}
for f in range(1, plan.NFR + 1):
    sc.frame_set(f)
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    cam = ms[-1].camera
    z, zb = plan.state(plan.sim_time((f - 1) / plan.FPS))
    zf, k = plan.front(z)
    pts = {"bottom": (-RC - 0.004, 0, z[-1]), "ball": (BX + 0.025, 0, zb), "front": (-RC - 0.004, 0, zf), "top": (0, 0, z[0]),
           "bottomR": (RC + 0.004, 0, z[-1]), "frontR": (RC + 0.004, 0, zf)}
    for key, p in pts.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        out[key].append([round(v.x, 4), round(1 - v.y, 4)])
json.dump(out, open(ROOT / "data" / "annotations.json", "w"))
print("ok", len(out["bottom"]))
