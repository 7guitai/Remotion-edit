"""ドミノ表面のマスク画像を作る（Blender から読み込む）。
R = 白い塗料（目・中央線）, G = 真鍮の鋲, B = 高さ（1=表面, 0=彫り込み）
画像の横 = ドミノの幅、縦 = 高さ（幅:高さ = 1:2）。
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

OUT = Path(__file__).resolve().parent.parent / "data" / "tex"
OUT.mkdir(parents=True, exist_ok=True)
FACES = [(0, 1), (1, 2), (2, 3), (1, 4), (3, 5), (2, 6), (4, 4), (3, 6), (5, 5), (1, 6), (5, 6), (4, 6), (6, 6)]
PIPS = {
    0: [], 1: [(.5, .5)], 2: [(.27, .27), (.73, .73)], 3: [(.27, .27), (.5, .5), (.73, .73)],
    4: [(.27, .27), (.73, .27), (.27, .73), (.73, .73)],
    5: [(.27, .27), (.73, .27), (.5, .5), (.27, .73), (.73, .73)],
    6: [(.27, .25), (.73, .25), (.27, .5), (.73, .5), (.27, .75), (.73, .75)],
}

def make(i, top, bottom, W):
    S = 2  # スーパーサンプリング
    w, h = W * S, W * 2 * S
    paint = Image.new("L", (w, h), 0); brass = Image.new("L", (w, h), 0); depth = Image.new("L", (w, h), 255)
    dp, db, dd = ImageDraw.Draw(paint), ImageDraw.Draw(brass), ImageDraw.Draw(depth)
    r = 0.078 * w
    for half, n in ((0, top), (1, bottom)):
        for (u, v) in PIPS[n]:
            # 余白を取って半面（正方形）に配置
            cx = (0.08 + 0.84 * u) * w
            cy = (half * 0.5 + 0.04 + 0.42 * v) * h
            box = [cx - r, cy - r, cx + r, cy + r]
            dp.ellipse(box, fill=255); dd.ellipse(box, fill=40)
    # 中央線（彫り込み＋塗料）
    lt = 0.012 * h
    line = [0.12 * w, h / 2 - lt / 2, 0.88 * w, h / 2 + lt / 2]
    dp.rounded_rectangle(line, radius=lt / 2, fill=255); dd.rounded_rectangle(line, radius=lt / 2, fill=90)
    # 真鍮の鋲
    sr = 0.055 * w
    sb = [w / 2 - sr, h / 2 - sr, w / 2 + sr, h / 2 + sr]
    db.ellipse(sb, fill=255); dp.ellipse(sb, fill=0); dd.ellipse(sb, fill=255)
    # 彫り込みの縁を丸める
    depth = depth.filter(ImageFilter.GaussianBlur(0.012 * w))
    img = Image.merge("RGB", (paint, brass, depth)).resize((W, W * 2), Image.LANCZOS)
    img.save(OUT / f"d{i:02d}.png")

for i, (a, b) in enumerate(FACES):
    make(i, a, b, 2048 if i >= 9 else 1024)
print("ok")
