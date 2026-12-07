"""GPU のある別のマシン（Colab など）でレンダリングするための持ち出し用 blend を作る。
blender -b data/vacuum.blend -P blender/make_bundle.py  → render/bundle/vacuum.blend
画像は //assets/ からの相対パスにする（bundle/assets に ambientCG のテクスチャを置く）。真空計の文字盤は blend に埋め込み済み。"""
import bpy
from pathlib import Path
ROOT = Path(bpy.data.filepath).parent.parent
A = (ROOT / "assets").resolve()
for img in bpy.data.images:
    if img.packed_file:
        continue
    p = Path(bpy.path.abspath(img.filepath)).resolve()
    if A in p.parents:
        img.filepath = "//assets/" + str(p.relative_to(A))
out = ROOT / "render" / "bundle" / "vacuum.blend"
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False, copy=True)
print("bundle", out, [i.filepath for i in bpy.data.images])
