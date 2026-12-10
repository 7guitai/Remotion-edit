#!/usr/bin/env python3
# いらすとやなどの人物を Real-ESRGAN anime6B で 2.5 倍に（public/story/hi/。再配布しないので Git に入れない）
# 準備: python3 -m venv /tmp/esrv && /tmp/esrv/bin/pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu && /tmp/esrv/bin/pip install spandrel pillow numpy
# 重み: curl -Lo /tmp/esr/anime6b.pth https://huggingface.co/amd/realesrgan-x4plus-anime-6b/resolve/main/RealESRGAN_x4plus_anime_6B.pth
# 使い方: cd public/story && /tmp/esrv/bin/python -I ../../scripts/upscale.py a.png hi/a.png b.png hi/b.png
import sys, numpy as np, torch
from PIL import Image
from spandrel import ModelLoader
m = ModelLoader().load_from_file("/tmp/esr/anime6b.pth").eval()
torch.set_num_threads(4)
for src, dst in zip(sys.argv[1::2], sys.argv[2::2]):
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im).astype(np.float32) / 255
    rgb = a[..., :3] * a[..., 3:] + (1 - a[..., 3:])  # 白に合成
    x = torch.from_numpy(rgb).permute(2, 0, 1)[None]
    with torch.no_grad():
        y = m(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()
    H, W = y.shape[:2]
    alpha = Image.fromarray((a[..., 3] * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
    out = Image.fromarray((y * 255).round().astype(np.uint8)).convert("RGBA")
    out.putalpha(alpha)
    # 4倍→2.5倍に落とす（十分な大きさ・ファイルを軽く）
    out = out.resize((int(im.width * 2.5), int(im.height * 2.5)), Image.LANCZOS)
    out.save(dst)
    print(dst, out.size, flush=True)
