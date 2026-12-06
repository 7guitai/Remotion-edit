"""GPU のある別のマシン（Mac など）でレンダリングするための持ち出し用 blend を作る。
blender -b data/slinky.blend -P blender/make_bundle.py  → render/bundle/slinky.blend
画像は //assets/ からの相対パスにする（bundle/assets に ambientCG のテクスチャを置く）。"""
import bpy
from pathlib import Path
ROOT = Path(bpy.data.filepath).parent.parent
A = (ROOT / "assets").resolve()
for img in bpy.data.images:
    p = Path(bpy.path.abspath(img.filepath)).resolve()
    if A in p.parents:
        img.filepath = "//assets/" + str(p.relative_to(A))
import shutil
out = ROOT / "render" / "bundle" / "slinky.blend"
out.parent.mkdir(parents=True, exist_ok=True)
shutil.copy(ROOT / "data" / "slinky.pc2", out.parent / "slinky.pc2")
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type == "MESH_CACHE":
            m.filepath = "//slinky.pc2"
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False, copy=True)
print("bundle", out, [i.filepath for i in bpy.data.images])
