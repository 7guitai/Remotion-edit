"""Colab で描くための持ち出し用一式: blender -b data/chladni.blend -P blender/make_bundle.py
→ render/bundle/{chladni.blend, hook.py, render_batch.py, use_gpu.py, list.txt, rt/(rt.py, plan.py, edit.json, sim/sand.py)}"""
import bpy, shutil
from pathlib import Path
ROOT = Path(bpy.data.filepath).parent.parent
B = ROOT / "render" / "bundle"
if B.exists():
    shutil.rmtree(B)
(B / "rt" / "sim").mkdir(parents=True)
for f in ("hook.py", "render_batch.py", "use_gpu.py"):
    shutil.copy(ROOT / "blender" / f, B / f)
for f in ("rt.py", "plan.py", "edit.json"):
    shutil.copy(ROOT / f, B / "rt" / f)
shutil.copy(ROOT / "sim" / "sand.py", B / "rt" / "sim" / "sand.py")
sc = bpy.context.scene
(B / "list.txt").write_text("\n".join(str(f) for f in range(sc.frame_start, sc.frame_end + 1)))
bpy.ops.wm.save_as_mainfile(filepath=str(B / "chladni.blend"), compress=True, copy=True)
print("bundle", B)
