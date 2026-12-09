"""GPU（OPTIX / CUDA / METAL）高速レンダリング設定。"""
import bpy

sc = bpy.context.scene
sc.cycles.samples = 16
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.04
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transparent_max_bounces = 6
sc.cycles.use_denoising = True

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
        sc.cycles.device = "GPU"
        sc.cycles.denoising_use_gpu = True
        print("GPU:", kind, [d.name for d in gpus], flush=True)
        break
else:
    print("GPU not found: CPU で描画します", flush=True)
