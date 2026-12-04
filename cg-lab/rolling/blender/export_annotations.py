"""edit.json の labels（球や断面の上に出すラベル）の位置を、フレームごとの画面上の位置に変換して書き出す。
blender -b data/rolling.blend -P blender/export_annotations.py  → data/annotations.json
obj はオブジェクト名、off はその原点からのワールド座標でのずれ。"""
import bpy, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(bpy.data.filepath).parent.parent
E = json.load(open(ROOT / "edit.json"))
sc = bpy.context.scene
FPS = E["fps"]


def cam_at(f):
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    return ms[-1].camera


out = []
frames = {}
for k, lb in enumerate(E["labels"]):
    f0, f1 = int(round(lb["from"] * FPS)) + 1, int(round(lb["to"] * FPS))
    for f in range(f0, f1 + 1):
        frames.setdefault(f, []).append(k)
    out.append(dict(lb, rows=[]))
for f in sorted(frames):
    sc.frame_set(f)
    cam = cam_at(f)
    for k in frames[f]:
        lb = out[k]
        o = bpy.data.objects[lb["obj"]]
        p = world_to_camera_view(sc, cam, o.matrix_world.translation + Vector(lb["off"]))
        a = world_to_camera_view(sc, cam, o.matrix_world.translation)
        lb["rows"].append(dict(f=f, p=[round(p.x, 5), round(1 - p.y, 5)], a=[round(a.x, 5), round(1 - a.y, 5)]))
json.dump(out, open(ROOT / "data" / "annotations.json", "w"), ensure_ascii=False)
print("ok", [(o["text"], len(o["rows"])) for o in out])
