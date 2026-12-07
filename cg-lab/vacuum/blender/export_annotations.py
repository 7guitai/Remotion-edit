"""ラベルの位置: 毎フレーム、筒の上・玉・羽・真空計を画面の座標（左上 0,0 → 右下 1,1）にして data/annotations.json へ。
blender -b data/vacuum.blend -P blender/export_annotations.py"""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT = Path(bpy.data.filepath).parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402
sc = bpy.context.scene
ob = bpy.data.objects
keys = ["airLow", "vacLow", "airTop", "vacTop", "aball", "afeather", "vball", "vfeather", "gauge", "vballR", "vfeatherL"]
out = {k: [] for k in keys}
for f in range(1, plan.NFR + 1):
    sc.frame_set(f)
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    cam = ms[-1].camera
    pts = {
        "airLow": ob["Cap_air"].matrix_world.translation * Vector((1, 1, 0)) + Vector((0, -0.12, 0.42)),
        "vacLow": ob["Cap_vac"].matrix_world.translation * Vector((1, 1, 0)) + Vector((0, -0.12, 0.42)),
        "airTop": ob["Cap_air"].matrix_world.translation + Vector((0, 0, 0.05)),
        "vacTop": ob["Cap_vac"].matrix_world.translation + Vector((0, 0, 0.16)),
        "aball": ob["Ball_air"].matrix_world.translation,
        "afeather": ob["Feather_air"].matrix_world.translation,
        "vball": ob["Ball_vac"].matrix_world.translation + Vector((-0.022, 0, 0)),
        "vfeather": ob["Feather_vac"].matrix_world.translation + Vector((0.03, 0, 0)),
        "vballR": ob["Ball_vac"].matrix_world.translation + Vector((0.022, 0, 0)),
        "vfeatherL": ob["Feather_vac"].matrix_world.translation + Vector((-0.02, 0, 0)),
        "gauge": ob["Dial"].matrix_world.translation,
    }
    for key, p in pts.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        out[key].append([round(v.x, 4), round(1 - v.y, 4)])
json.dump(out, open(ROOT / "data" / "annotations.json", "w"))
print("ok", len(out["vball"]))
