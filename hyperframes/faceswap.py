"""全身のいらすとやに、表情シリーズの頭を差し替える。
python3 faceswap.py <body.png> <head_series.png> <out.png> [scale]
首＝体の上 25〜40% でいちばん細い行。頭の幅（首の上 1/3 あたりの最大幅）で合わせる。
"""
import sys
import numpy as np
from PIL import Image


def neck_row(mask, lo, hi):
    return min(range(lo, hi), key=lambda y: mask[y].sum() if mask[y].sum() > 0 else 10**9)


def head_box(mask, ny):
    rows = range(int(ny * 0.3), ny)
    y = max(rows, key=lambda r: mask[r].sum())
    xs = np.where(mask[y])[0]
    return xs.min(), xs.max()


def swap(body_p, head_p, out_p, k=1.0):
    body = Image.open(body_p).convert("RGBA"); B = np.array(body); bm = B[:, :, 3] > 10
    H = body.height
    ny = neck_row(bm, int(H * 0.25), int(H * 0.42))
    bx0, bx1 = head_box(bm, ny)
    f = Image.open(head_p).convert("RGBA"); F = np.array(f); fm = F[:, :, 3] > 10
    fny = neck_row(fm, int(f.height * 0.45), int(f.height * 0.72))
    fx0, fx1 = head_box(fm, fny)
    sc = (bx1 - bx0) / (fx1 - fx0) * 1.02 * k
    head = f.crop((0, 0, f.width, fny + 12))
    head = head.resize((round(head.width * sc), round(head.height * sc)), Image.LANCZOS)
    B[: ny - 4, :, 3] = 0
    out = Image.fromarray(B)
    cv = Image.new("RGBA", (body.width + 300, body.height + 300), (0, 0, 0, 0))
    ox, oy = 150, 300
    cv.paste(out, (ox, oy), out)
    px = round(ox + (bx0 + bx1) / 2 - (fx0 + fx1) / 2 * sc)
    py = round(oy + ny + 6 - head.height)
    cv.alpha_composite(head, (max(0, px), max(0, py)))
    # 足もとを基準にそろえるため、下端と体の左右だけで切る（上は頭まで）
    cv.save(out_p)  # 体の位置がそろうよう、切り抜かずに保存
    return cv.size


if __name__ == "__main__":
    print(swap(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1.0))
