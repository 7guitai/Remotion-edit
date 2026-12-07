"""フレーム一覧を順にレンダリング（既にあるフレームは飛ばすので中断しても再開できる）。
blender -b chladni.blend -P render_batch.py -- OUTDIR LISTFILE
砂の状態は hook.py が毎フレーム進めるので、フレームは小さい順に（飛ばしたフレームの分もシミュレーションは進める）。"""
import bpy, sys, os, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hook
out, lst = sys.argv[sys.argv.index("--") + 1:][:2]
frames = sorted(int(x) for x in open(lst).read().split())
sc = bpy.context.scene
cuts = set(sc.get("cut_frames", []))
mb = sc.render.use_motion_blur
for f in frames:
    path = f"{out}/f{f:04d}.png"
    if os.path.exists(path):
        continue
    sc.frame_set(f)
    hook.update(sc, f)
    sc.render.use_motion_blur = mb and f not in cuts
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    sc.camera = ms[-1].camera
    sc.render.filepath = path + ".tmp.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".tmp.png", path)
    print(f"RENDERED {f} {time.time()-t:.1f}s", flush=True)
print("ALLDONE", flush=True)
