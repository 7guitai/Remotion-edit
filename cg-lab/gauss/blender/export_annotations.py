"""オーバーレイ用のデータ: 毎フレーム、玉などの画面の座標（左上 0,0 → 右下 1,1）と、動いている玉の速さ・通過した段の数を
data/annotations.json へ。  blender -b data/gauss.blend -P blender/export_annotations.py"""
import bpy, json, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT = Path(bpy.data.filepath).parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402
sc = bpy.context.scene
ob = bpy.data.objects
S = plan.sim()
OFF, TY = S["OFFSET"], -0.5
land_x = S["land_x"] + OFF
keys = ["act", "b0", "mag0", "b1", "b2", "edge", "land", "landTop"]
out = {k: [] for k in keys}
out.update(speed=[], stage=[], radius=[])
for f in range(1, plan.NFR + 1):
    sc.frame_set(f)
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    cam = ms[-1].camera
    ts = plan.sim_time((f - 1) / plan.FPS)
    i, v, k = plan.active(ts)
    pts = {
        "act": ob[f"Ball{i:02d}"].matrix_world.translation,
        "b0": ob["Ball00"].matrix_world.translation,
        "mag0": ob["Magnet0"].matrix_world.translation,
        "b1": ob["Ball01"].matrix_world.translation,
        "b2": ob["Ball02"].matrix_world.translation,
        "edge": Vector((0.0, TY, 0.0)),
        "land": Vector((land_x, TY, 0.0)),
        "landTop": Vector((land_x, TY, 0.12)),
    }
    for key, p in pts.items():
        q = world_to_camera_view(sc, cam, Vector(p))
        out[key].append([round(q.x, 4), round(1 - q.y, 4)])
    # 玉の見かけの半径（画面の高さに対する割合）
    c = pts["act"]
    q1 = world_to_camera_view(sc, cam, c)
    up = cam.matrix_world.to_quaternion() @ Vector((0, 1, 0))
    q2 = world_to_camera_view(sc, cam, c + up * S["R"])
    out["radius"].append(round(abs(q2.y - q1.y), 4))
    out["speed"].append(round(abs(v), 3))
    out["stage"].append(k)
json.dump(out, open(ROOT / "data" / "annotations.json", "w"))
print("ok", len(out["act"]))
