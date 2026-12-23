#!/usr/bin/env python3
"""ふつうの立ち絵から「しょんぼり顔（sad）」を作る（画像生成の枠が足りないとき用）
口の線を肌色で消して「への字」の口を描き、困り眉（内側が上がった眉）を足す。口を開けた版（sad_talk）も作る。
  python3 scripts/make_sad.py konoha idle 480,390
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
INK = (70, 44, 34, 255)


def mouth_box(a, cx, cy):
    lum = a[..., :3].mean(-1)
    x0, x1, y0, y1 = cx - 45, cx + 45, cy - 22, cy + 22
    ys, xs = np.where(lum[y0:y1, x0:x1] < 120)
    return xs.min() + x0, xs.max() + x0, ys.min() + y0, ys.max() + y0


def make(name, base, cx, cy, brows):
    src = ROOT / "public" / "chars" / name / f"{base}.png"
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im).astype(int)
    mx0, mx1, my0, my1 = mouth_box(a, cx, cy)
    mcx, my = (mx0 + mx1) / 2, (my0 + my1) / 2
    skin = tuple(int(v) for v in np.median(a[int(my) - 34:int(my) - 24, int(mcx) - 6:int(mcx) + 6, :3].reshape(-1, 3), axis=0))
    d = ImageDraw.Draw(im)
    d.rectangle((mx0 - 3, my0 - 3, mx1 + 3, my1 + 3), fill=skin + (255,))
    S = 4
    w = (mx1 - mx0) * 0.62

    def layer_draw(fn):
        layer = Image.new("RGBA", (im.width * S, im.height * S), (0, 0, 0, 0))
        fn(ImageDraw.Draw(layer))
        return layer.resize(im.size, Image.LANCZOS)

    def brows_fn(ld):
        for (xa, ya, xb, yb) in brows:  # 困り眉: 内側を上げる
            ld.line((xa * S, ya * S, xb * S, yb * S), fill=INK, width=5 * S)
            for x, y in ((xa, ya), (xb, yb)):
                ld.ellipse(((x - 2.5) * S, (y - 2.5) * S, (x + 2.5) * S, (y + 2.5) * S), fill=INK)

    def frown(ld):  # への字（下向きの弧）
        bx = ((mcx - w / 2) * S, (my - 2) * S, (mcx + w / 2) * S, (my + w * 0.7) * S)
        ld.arc(bx, 200, 340, fill=INK, width=int(3.2 * S))

    def open_mouth(ld):  # 話している口: 小さな下がり気味の楕円
        ow, oh = w * 0.62, w * 0.42
        bx = ((mcx - ow / 2) * S, (my - oh * 0.3) * S, (mcx + ow / 2) * S, (my + oh * 0.7) * S)
        ld.ellipse(bx, fill=(150, 60, 62, 255), outline=INK, width=3 * S)

    base_im = im.copy()
    base_im.alpha_composite(layer_draw(brows_fn))
    sad = base_im.copy()
    sad.alpha_composite(layer_draw(frown))
    sad.save(src.with_name("sad.png"), optimize=True)
    talk = base_im.copy()
    talk.alpha_composite(layer_draw(open_mouth))
    talk.save(src.with_name("sad_talk.png"), optimize=True)
    print("sad.png / sad_talk.png", (mx0, mx1, my0, my1))


if __name__ == "__main__":
    name, base, xy = sys.argv[1], sys.argv[2], sys.argv[3]
    cx, cy = map(int, xy.split(","))
    brows = []  # 眉は前髪に重なって不自然なので描かない（への字の口＋汗マーク＋沈む動きで表す）
    make(name, base, cx, cy, brows)
