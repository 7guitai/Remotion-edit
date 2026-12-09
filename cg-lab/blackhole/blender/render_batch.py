"""フレーム一覧を順にレンダリング（既にあるフレームは飛ばす）。"""
import bpy, sys, os, time

out, lst = sys.argv[sys.argv.index("--") + 1:][:2]
frames = [int(x) for x in open(lst).read().split()]
sc = bpy.context.scene
for f in frames:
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
