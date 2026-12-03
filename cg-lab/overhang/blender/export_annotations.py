"""edit.json の overlays（寸法線・机の端の線）の端点を、フレームごとの画面上の位置に変換して書き出す。
blender -b data/overhang.blend -P blender/export_annotations.py  → data/annotations.json
点は {"p": [x,y,z]}（ワールド座標）か {"blk": j, "p": [...]}（積み木 Blk_j のローカル座標）。"""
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


def world(pt):
    v = Vector(pt["p"])
    if "blk" in pt:
        return bpy.data.objects[f"Blk_{pt['blk']:02d}"].matrix_world @ v
    return v


out = []
frames = {}
for k, ov in enumerate(E["overlays"]):
    f0, f1 = int(round(ov["from"] * FPS)) + 1, int(round(ov["to"] * FPS))
    for f in range(f0, f1 + 1):
        frames.setdefault(f, []).append(k)
    out.append(dict(ov, rows=[]))
for f in sorted(frames):
    sc.frame_set(f)
    cam = cam_at(f)
    for k in frames[f]:
        ov = out[k]
        pts = []
        for key in ("a", "b"):
            p = world_to_camera_view(sc, cam, world(ov[key]))
            pts.append([round(p.x, 5), round(1 - p.y, 5)])
        ov["rows"].append(dict(f=f, a=pts[0], b=pts[1]))
json.dump(out, open(ROOT / "data" / "annotations.json", "w"))
print("ok", [(o["label"] if "label" in o else o["type"], len(o["rows"])) for o in out])
