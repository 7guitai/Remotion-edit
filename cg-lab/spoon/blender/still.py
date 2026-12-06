"""プレビュー: 指定フレームを書き出す。blender -b data/spoon_preview.blend -P blender/still.py -- OUTDIR f1 f2 ..."""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
out, frames = a[0], [int(x) for x in a[1:]]
sc = bpy.context.scene
pov = set(sc.get("pov_frames", []))
nsh = set(sc.get("noshadow_frames", []))
for f in frames:
    sc.frame_set(f)
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    sc.camera = ms[-1].camera
    for o in bpy.data.objects:
        if o.get("doll"):
            o.visible_camera = f not in pov
    for o in bpy.data.objects:
        if o.get("noshadow"):
            o.visible_shadow = f not in nsh
    sc.render.filepath = f"{out}/s{f:04d}.png"
    bpy.ops.render.render(write_still=True)
    print("STILL", f, flush=True)
