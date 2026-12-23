"""フレーム一覧を順にレンダリング（あるフレームは飛ばすので再開できる）。
blender -b data/train.blend -P blender/use_gpu.py -P blender/render_batch.py -- OUTDIR FIRST LAST"""
import bpy, sys, os, time
out, a, b = sys.argv[sys.argv.index("--") + 1:][:3]
sc = bpy.context.scene
for f in range(int(a), int(b) + 1):
    path = f"{out}/f{f:04d}.png"
    if os.path.exists(path):
        continue
    sc.frame_set(f)
    sc.render.filepath = path + ".tmp.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".tmp.png", path)
    print(f"RENDERED {f} {time.time()-t:.1f}s", flush=True)
print("ALLDONE", flush=True)
