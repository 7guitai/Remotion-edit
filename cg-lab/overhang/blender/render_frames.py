"""指定フレームだけレンダリングする（確認用）。
blender -b data/domino_preview.blend -P blender/render_frames.py -- OUTDIR 10 200 ...
"""
import bpy, sys, time
args = [a for a in sys.argv[sys.argv.index("--") + 1:] if not a.startswith("cfg:")]
out, frames = args[0], [int(a) for a in args[1:]]
sc = bpy.context.scene
for f in frames:
    sc.frame_set(f)
    # マーカーに紐づいたカメラを選ぶ
    ms = sorted([m for m in sc.timeline_markers if m.frame <= f], key=lambda m: m.frame)
    if ms:
        sc.camera = ms[-1].camera
    sc.render.filepath = f"{out}/f{f:04d}.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {f} {time.time()-t:.1f}s", flush=True)
