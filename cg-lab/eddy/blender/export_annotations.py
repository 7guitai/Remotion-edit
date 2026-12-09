"""オーバーレイ用: 毎フレーム、3本のパイプの下の口・銅の磁石・うず電流のリング（上と下）の画面の位置 → data/annotations.json
blender -b data/eddy.blend -P blender/export_annotations.py"""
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
H = S["H_MAG"]
keys = ["acrylic_bot", "alu_bot", "copper_bot", "acrylic_top", "alu_top", "copper_top", "mag", "ring_lo", "ring_hi", "mag_r"]
out = {k: [] for k in keys}
for f in range(1, plan.NFR + 1):
    sc.frame_set(f)
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    cam = ms[-1].camera
    m = ob["Magnet_copper"].matrix_world.translation
    pts = {}
    for k in plan.KINDS:
        x = ob[f"Magnet_{k}"].matrix_world.translation.x
        top = ob["Pipe_copper_back"].bound_box
        pts[k + "_bot"] = Vector((x, -0.011, 0.78 + 0.18 + 0.12 - 0.02))
        pts[k + "_top"] = Vector((x, -0.011, 0.78 + 0.18 + 0.12 + S["PIPE_L"] + 0.10))
    pts["mag"] = m
    pts["ring_lo"] = m + Vector((0.0, -0.009, -(H / 2 + 0.014)))
    pts["ring_hi"] = m + Vector((0.0, -0.009, H / 2 + 0.014))
    pts["mag_r"] = m + Vector((0.0095, -0.004, 0))
    for key, p in pts.items():
        v = world_to_camera_view(sc, cam, Vector(p))
        out[key].append([round(v.x, 4), round(1 - v.y, 4)])
json.dump(out, open(ROOT / "data" / "annotations.json", "w"))
print("ok", len(out["mag"]))
