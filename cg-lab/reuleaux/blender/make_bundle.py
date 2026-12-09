"""Colab で描くための持ち出し用一式: blender -b data/reuleaux.blend -P blender/make_bundle.py
→ render/bundle/{reuleaux.blend, render_batch.py, use_gpu.py, list.txt}（動きはすべてキーに焼き込み済み）"""
import bpy, shutil
from pathlib import Path
ROOT = Path(bpy.data.filepath).parent.parent
B = ROOT / "render" / "bundle"
if B.exists():
    shutil.rmtree(B)
B.mkdir(parents=True)
for f in ("render_batch.py", "use_gpu.py"):
    shutil.copy(ROOT / "blender" / f, B / f)
sc = bpy.context.scene
(B / "list.txt").write_text("\n".join(str(f) for f in range(sc.frame_start, sc.frame_end + 1)))
bpy.ops.wm.save_as_mainfile(filepath=str(B / "reuleaux.blend"), compress=True, copy=True)
print("bundle", B)
