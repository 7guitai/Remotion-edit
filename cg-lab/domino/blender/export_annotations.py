"""寸法の注釈（1.5cm / 約2m）を描くため、ドミノの縦の辺の画面上の位置をフレームごとに書き出す。
blender -b data/domino.blend -P blender/export_annotations.py  → data/annotations.json"""
import bpy, json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
ROOT = Path(bpy.data.filepath).parent.parent
E = json.load(open(ROOT / "edit.json"))
sc = bpy.context.scene
out = {}
for shot, obj in (("C1_tiny", "Domino_00"), ("C2_giant", "Domino_12")):
    s = next(x for x in E["shots"] if x["id"] == shot)
    cam = bpy.data.objects[f"Cam_{shot}"]
    o = bpy.data.objects[obj]
    f0, f1 = int(round(s["start"] * E["fps"])) + 1, int(round(s["end"] * E["fps"]))
    rows = []
    for f in range(f0, f1 + 1):
        sc.frame_set(f)
        bb = [Vector(c) for c in o.bound_box]
        xmin = min(v.x for v in bb); ymin = min(v.y for v in bb); zmin = min(v.z for v in bb); zmax = max(v.z for v in bb)
        pts = []
        for z in (zmin, zmax):
            p = world_to_camera_view(sc, cam, o.matrix_world @ Vector((xmin, ymin, z)))
            pts.append([round(p.x, 5), round(1 - p.y, 5)])
        rows.append(dict(f=f, bottom=pts[0], top=pts[1]))
    out[shot] = rows
json.dump(out, open(ROOT / "data" / "annotations.json", "w"))
print("ok", {k: (v[0], v[-1]) for k, v in out.items()})
