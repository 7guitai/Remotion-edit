"""フレーム一覧を順にレンダリング（既にあるフレームは飛ばし、静止ホールドフレームは直前フレームを再利用して高速化）。
  blender -b render/bundle/wheel.blend -P blender/render_batch.py -- OUTDIR LISTFILE
"""
import bpy, sys, os, time, shutil

out, lst = sys.argv[sys.argv.index("--") + 1:][:2]
frames = [int(x) for x in open(lst).read().split()]
sc = bpy.context.scene


def scene_sig(f):
    sc.frame_set(f)
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    cam = ms[-1].camera
    vals = [cam.name]
    for name in ("BlueWheel_Root", "CopperWheel_Root", "CouplingAxle", "Lower_Trail", "Upper_Trail"):
        o = bpy.data.objects.get(name)
        if o:
            vals.append(tuple(round(v, 5) for v in (*o.location, *o.rotation_euler, *o.scale)))
    vals.append(tuple(round(v, 5) for v in (*cam.location, *cam.rotation_euler)))
    return tuple(vals), cam


prev_sig = None
prev_path = None
for f in frames:
    path = f"{out}/f{f:04d}.png"
    sig, cam = scene_sig(f)
    if os.path.exists(path):
        prev_sig = sig
        prev_path = path
        continue
    if prev_sig is not None and sig == prev_sig and prev_path and os.path.exists(prev_path):
        shutil.copy2(prev_path, path)
        print(f"RENDERED {f} 0.0s (static)", flush=True)
        prev_path = path
        continue
    sc.camera = cam
    sc.render.filepath = path + ".tmp.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".tmp.png", path)
    print(f"RENDERED {f} {time.time()-t:.1f}s", flush=True)
    prev_sig = sig
    prev_path = path
print("ALLDONE", flush=True)
