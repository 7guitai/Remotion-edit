"""プレビュー用の静止画: blender -b data/chladni_preview.blend -P blender/still.py -- OUTDIR f1 f2 ...（フレームは小さい順に）"""
import bpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hook
a = sys.argv[sys.argv.index("--") + 1:]
out, frames = a[0], sorted(int(x) for x in a[1:])
sc = bpy.context.scene
for f in frames:
    sc.frame_set(f)
    hook.update(sc, f)
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    sc.camera = ms[-1].camera
    sc.render.filepath = f"{out}/s{f:04d}.png"
    bpy.ops.render.render(write_still=True)
    print("STILL", f, flush=True)
