#!/usr/bin/env python3
"""口を閉じた立ち絵から「口を開けた版（_talk）」を作る（画像生成の枠が足りないとき用）
  python3 scripts/make_talk.py konoha cheer:490,382 idle:480,390 ...
座標は口のだいたいの中心。暗い線を探して口の幅を測り、その上に開いた口を描く。
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent


def make(name, pose, cx, cy, shape="d", scale=1.0):
    p = ROOT / "public" / "chars" / name / f"{pose}.png"
    im = Image.open(p).convert("RGBA")
    a = np.asarray(im).astype(int)
    lum = a[..., :3].mean(-1)
    x0, x1, y0, y1 = cx - 45, cx + 45, cy - 22, cy + 22
    win = lum[y0:y1, x0:x1] < 120
    ys, xs = np.where(win)
    if len(xs) == 0:
        mx0, mx1, my = cx - 18, cx + 18, cy
    else:
        mx0, mx1 = xs.min() + x0, xs.max() + x0
        my = int(np.median(ys)) + y0
    w = max(26, mx1 - mx0)
    mcx = (mx0 + mx1) / 2
    # 口の線を肌色で消す
    skin = tuple(int(v) for v in np.median(a[my - 34 : my - 24, int(mcx) - 6 : int(mcx) + 6, :3].reshape(-1, 3), axis=0))
    d = ImageDraw.Draw(im)
    if len(xs):
        d.rectangle((mx0 - 3, ys.min() + y0 - 3, mx1 + 3, ys.max() + y0 + 3), fill=skin + (255,))
    ow = w * (0.62 if shape == "d" else 0.42) * scale
    oh = ow * (0.78 if shape == "d" else 1.15)
    top = my - oh * 0.28
    box = (mcx - ow / 2, top, mcx + ow / 2, top + oh)
    S = 4  # なめらかに描くため拡大して描く
    layer = Image.new("RGBA", (im.width * S, im.height * S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    bx = tuple(v * S for v in box)
    ink, inner, tongue = (70, 38, 30, 255), (150, 60, 62, 255), (236, 128, 128, 255)
    if shape == "d":
        # 上が平らで下が丸い口
        ld.chord((bx[0], bx[1] - (bx[3] - bx[1]), bx[2], bx[3]), 0, 180, fill=inner, outline=ink, width=3 * S)
        tw = (bx[2] - bx[0]) * 0.56
        tc = (bx[0] + bx[2]) / 2
        ld.chord((tc - tw / 2, bx[3] - (bx[3] - bx[1]) * 0.55, tc + tw / 2, bx[3] + (bx[3] - bx[1]) * 0.25), 180, 360, fill=tongue)
        ld.chord((bx[0], bx[1] - (bx[3] - bx[1]), bx[2], bx[3]), 0, 180, outline=ink, width=3 * S)
    else:
        ld.ellipse(bx, fill=inner, outline=ink, width=3 * S)
    layer = layer.resize(im.size, Image.LANCZOS)
    im.alpha_composite(layer)
    out = p.with_name(f"{pose}_talk.png")
    im.save(out, optimize=True)
    print(pose, "mouth", (mx0, mx1, my), "->", out.name)


if __name__ == "__main__":
    name = sys.argv[1]
    for arg in sys.argv[2:]:
        pose, xy = arg.split(":")
        parts = xy.split("/")
        x, y = map(int, parts[0].split(","))
        shape = parts[1] if len(parts) > 1 else "d"
        scale = float(parts[2]) if len(parts) > 2 else 1.0
        make(name, pose, x, y, shape, scale)
