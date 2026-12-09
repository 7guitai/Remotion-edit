"""GPU（Mac は Metal、NVIDIA は OptiX/CUDA）でレンダリングする設定。render_batch.py の前に -P で読み込む。
blender -b render/bundle/reuleaux.blend -P blender/use_gpu.py -P blender/render_batch.py -- OUT LIST"""
import bpy
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
    try:
        prefs.compute_device_type = kind
    except TypeError:
        continue
    prefs.get_devices()
    gpus = [d for d in prefs.devices if d.type == kind]
    if gpus:
        for d in prefs.devices:
            d.use = d.type == kind
        bpy.context.scene.cycles.device = "GPU"
        bpy.context.scene.cycles.denoising_use_gpu = True
        print("GPU:", kind, [d.name for d in gpus], flush=True)
        break
else:
    print("GPU not found: CPU で描画します", flush=True)
