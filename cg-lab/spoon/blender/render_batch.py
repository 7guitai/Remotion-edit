"""フレーム一覧を順にレンダリング（既にあるフレームは飛ばすので中断しても再開できる）。
blender -b data/domino.blend -P blender/render_batch.py -- OUTDIR LISTFILE"""
import bpy, sys, os, time
out, lst = sys.argv[sys.argv.index("--") + 1:][:2]
frames = [int(x) for x in open(lst).read().split()]
sc = bpy.context.scene
cuts = set(sc.get("cut_frames", []))
mb = sc.render.use_motion_blur
pov = set(sc.get("pov_frames", []))
nsh = set(sc.get("noshadow_frames", []))
doll = [o for o in bpy.data.objects if o.get("doll")]
for f in frames:
    path = f"{out}/f{f:04d}.png"
    if os.path.exists(path):
        continue
    sc.frame_set(f)
    sc.render.use_motion_blur = mb and f not in cuts
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    sc.camera = ms[-1].camera
    for o in doll:
        o.visible_camera = f not in pov
    for o in bpy.data.objects:
        if o.get("noshadow"):
            o.visible_shadow = f not in nsh
    sc.render.filepath = path + ".tmp.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".tmp.png", path)
    print(f"RENDERED {f} {time.time()-t:.1f}s", flush=True)
print("ALLDONE", flush=True)
