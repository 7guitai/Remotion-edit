"""GPU（Metal / OptiX / CUDA）で高速・高画質レンダリングする設定。render_batch.py の前に -P で読み込む。"""
import bpy

sc = bpy.context.scene
# 明るいスタジオシーン向けに OptiX デノイズ＋適応サンプリングで高速化（見た目劣化なし）
sc.cycles.samples = 24
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.03
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 2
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
