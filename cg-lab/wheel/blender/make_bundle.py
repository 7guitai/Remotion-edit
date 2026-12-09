"""Colab GPU レンダリング用の持ち出し blend を作る。
  blender -b data/wheel.blend -P blender/make_bundle.py → render/bundle/wheel.blend
"""
import bpy
from pathlib import Path

ROOT = Path(bpy.data.filepath).parent.parent
out = ROOT / "render" / "bundle" / "wheel.blend"
out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False, copy=True)
print("bundle", out)
