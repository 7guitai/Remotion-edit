"""「父の曲がった野菜」（magatta-yasai-story-short）の小道具を描く。

いらすとやのキュウリ・トマト・キャベツの葉・段ボール箱（public/story/src_yasai/）をもとに、
  曲がったキュウリ／ひびの入ったトマト／虫食いのキャベツの葉／不格好な野菜が入った段ボール
を PIL で作る。
  python3 scripts/props/make_yasai_props.py
出力：public/story/kyuuri_magari.png, tomato_ware.png, cabbage_mushi.png（白フチ版 cabbage_mushi_b.png）, yasai_box.png
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = Path(__file__).resolve().parents[2] / "public" / "story"
SRC = S / "src_yasai"


def trim(im: Image.Image) -> Image.Image:
    return im.crop(im.getbbox())


def one_cucumber() -> Image.Image:
    """2本描かれたキュウリから左上の1本だけを切り出し、横向きにする"""
    im = Image.open(SRC / "kyuuri_cucumber.png").convert("RGBA")
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    # 2本は右上→左下の斜めに並ぶ。対角線 x/w + y/h の小さい側が1本目
    first = (xx / w + yy / h) < 1.02
    a[~first, 3] = 0
    one = trim(Image.fromarray(a))
    # 傾きを測って水平に
    al = np.asarray(one)[..., 3] > 0
    ys, xs = np.nonzero(al)
    ang = math.degrees(math.atan2(-(np.polyfit(xs, ys, 1)[0]), 1))
    return trim(one.rotate(-ang, expand=True, resample=Image.BICUBIC))


def bend(im: Image.Image, k: float, twist: float = 0.0) -> Image.Image:
    """横向きの細長い絵を弓なりに曲げる（各列を縦にずらす）。端ほど大きく持ち上がる"""
    a = np.asarray(im)
    h, w = a.shape[:2]
    pad = int(abs(k) * h * 1.6) + 10
    out = np.zeros((h + pad * 2, w, 4), np.uint8)
    for x in range(w):
        t = x / (w - 1) * 2 - 1  # -1..1
        dy = k * h * (t * t) + twist * h * max(0.0, t) ** 3
        y0 = pad - int(round(dy))
        out[y0 : y0 + h, x] = a[:, x]
    return trim(Image.fromarray(out))


def arc(im: Image.Image, deg: float) -> Image.Image:
    """横向きの細長い絵を、太さを保ったまま円弧に沿って曲げる（deg＝弧の角度）"""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    th = math.radians(deg)
    R = w / th  # 中心線の半径
    size = int(2 * (R + h)) + 4
    cx, cy = size / 2, size / 2
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    r = np.hypot(dx, dy)
    ang = np.arctan2(dx, dy)  # 下向きが 0
    sx = (ang / th + 0.5) * (w - 1)
    sy = (r - (R - h / 2))
    ok = (sx >= 0) & (sx <= w - 1) & (sy >= 0) & (sy <= h - 1)
    x0 = np.clip(sx.astype(int), 0, w - 1)
    y0 = np.clip(sy.astype(int), 0, h - 1)
    out = np.zeros((size, size, 4), np.uint8)
    out[ok] = a[y0[ok], x0[ok]].astype(np.uint8)
    return trim(Image.fromarray(out))


def kyuuri_magari() -> Image.Image:
    c = one_cucumber()
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    b = arc(c, 95)
    b = b.resize((b.width // 2, b.height // 2), Image.LANCZOS)
    return trim(b.rotate(-12, expand=True, resample=Image.BICUBIC))


def tomato_ware() -> Image.Image:
    im = Image.open(SRC / "tomato_red.png").convert("RGBA")
    w, h = im.size
    cx, top = w * 0.5, h * 0.2  # へたのあたり
    lines = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lines)
    rnd = random.Random(7)
    for base, length in [(-0.7, 0.26), (0.0, 0.3), (0.65, 0.24), (-1.45, 0.18), (1.35, 0.16)]:
        pts = []
        ang = math.pi / 2 + base * 0.9
        x, y = cx + math.cos(ang) * w * 0.07, top + h * 0.08 + math.sin(ang) * h * 0.03
        for i in range(10):
            pts.append((x, y))
            ang += rnd.uniform(-0.5, 0.5) * (1 if i % 2 else -1) * 0.8
            x += math.cos(ang) * w * length / 9
            y += math.sin(ang) * h * length / 9
        # ひびの割れ目：茶色の太い線＋黄土色の中身
        d.line(pts, fill=(105, 35, 20, 255), width=int(w * 0.05), joint="curve")
        d.line(pts, fill=(214, 160, 82, 255), width=int(w * 0.026), joint="curve")
    # トマトの外にははみ出さない
    alpha = np.asarray(im)[..., 3]
    la = np.asarray(lines).copy()
    la[..., 3] = np.minimum(la[..., 3], (alpha > 200).astype(np.uint8) * 255)
    out = im.copy()
    out.alpha_composite(Image.fromarray(la))
    # 少しいびつに（横につぶす・傾ける）
    out = out.resize((int(w * 1.06), int(h * 0.94)), Image.LANCZOS)
    return trim(out.rotate(-7, expand=True, resample=Image.BICUBIC))


def cabbage_mushi() -> Image.Image:
    im = Image.open(SRC / "vegetable_cabbage_leaf.png").convert("RGBA")
    w, h = im.size
    rnd = random.Random(3)
    holes = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(holes)
    centers = [(0.3, 0.3), (0.62, 0.22), (0.72, 0.5), (0.27, 0.58), (0.5, 0.42), (0.6, 0.72), (0.38, 0.78), (0.82, 0.33), (0.18, 0.42)]
    for i, (fx, fy) in enumerate(centers):
        r = w * rnd.uniform(0.025, 0.06)
        pts = []
        ph = rnd.uniform(0, 6.3)
        for j in range(40):
            a = j / 40 * 2 * math.pi
            rr = r * (1 + 0.18 * math.sin(3 * a + ph) + 0.1 * math.sin(5 * a + ph * 2))
            pts.append((fx * w + math.cos(a) * rr, fy * h + math.sin(a) * rr * 0.85))
        d.polygon(pts, fill=255)
    # 縁をかじられた跡
    for fx, fy, r in [(0.04, 0.5, 0.07), (0.95, 0.6, 0.06), (0.5, 0.02, 0.06), (0.88, 0.15, 0.05)]:
        d.ellipse([fx * w - r * w, fy * h - r * w, fx * w + r * w, fy * h + r * w], fill=255)
    holes = holes.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 128 else 0)
    holes_np = np.asarray(holes) > 0
    ring = np.asarray(holes.filter(ImageFilter.MaxFilter(int(w * 0.022) | 1))) > 0
    a = np.asarray(im).copy()
    leaf = a[..., 3] > 0
    edge = ring & ~holes_np & leaf
    a[edge, :3] = (np.array([150, 150, 60]) * 0.6 + a[edge, :3] * 0.4).astype(np.uint8)
    a[holes_np, 3] = 0
    return trim(Image.fromarray(a))


def yasai_box(kyu, tom, cab) -> Image.Image:
    box = Image.open(SRC / "food_box.png").convert("RGBA")
    bw, bh = box.size
    a = np.asarray(box)
    # 箱の前面（段ボール色の長方形）だけを取る：中央列で段ボール色が続く範囲
    col = a[:, bw // 2, :3].astype(int)
    card = (abs(col[:, 0] - 190) < 40) & (abs(col[:, 1] - 140) < 40) & (abs(col[:, 2] - 95) < 45)
    ys = np.nonzero(card)[0]
    y0 = ys[np.argmax(np.diff(np.r_[0, (np.diff(ys) > 3).cumsum()]) >= 0)]
    # 連続した一番長い区間の頭
    runs, start = [], ys[0]
    for i in range(1, len(ys)):
        if ys[i] - ys[i - 1] > 3:
            runs.append((start, ys[i - 1]))
            start = ys[i]
    runs.append((start, ys[-1]))
    y0, y1 = max(runs, key=lambda r: r[1] - r[0])
    front = trim(box.crop((0, y0, bw, bh)))
    front = front.resize((front.width, int(front.height * 0.62)), Image.LANCZOS)
    fw, fh = front.size
    W, H = fw + 160, fh + 520
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def put(im, cx, by, wid, rot):
        im = im.resize((wid, round(im.height * wid / im.width)), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
        out.alpha_composite(im, (round(cx - im.width / 2), round(by - im.height)))

    top = H - fh
    bx = (W - fw) / 2
    put(cab, bx + fw * 0.27, top + 120, int(fw * 0.62), 14)
    put(kyu.rotate(-62, expand=True, resample=Image.BICUBIC), bx + fw * 0.5, top + 60, int(fw * 0.36), 0)
    put(kyu.transpose(Image.FLIP_LEFT_RIGHT).rotate(55, expand=True, resample=Image.BICUBIC), bx + fw * 0.64, top + 50, int(fw * 0.32), 0)
    put(tom, bx + fw * 0.79, top + 90, int(fw * 0.38), 6)
    out.alpha_composite(front, ((W - fw) // 2, H - fh))
    # 送り状（白い紙）とガムテープの跡で「宅配の箱」に見せる
    d = ImageDraw.Draw(out)
    lx, ly = bx + fw * 0.58, H - fh + fh * 0.3
    d.rounded_rectangle([lx, ly, lx + fw * 0.3, ly + fh * 0.42], 8, fill=(250, 248, 240, 255), outline=(150, 120, 80, 255), width=4)
    for i in range(4):
        yy = ly + fh * (0.09 + i * 0.085)
        d.line([lx + 18, yy, lx + fw * 0.3 - 18 - (40 if i == 3 else 0), yy], fill=(170, 160, 150, 255), width=5)
    d.rectangle([bx + fw * 0.08, H - fh + 4, bx + fw * 0.2, H - 4], fill=(214, 182, 120, 200))
    return trim(out)


def sticker(im: Image.Image, r=10) -> Image.Image:
    """白フチと影を付ける（畑の背景の上でも葉が埋もれないように）"""
    pad = r * 4
    base = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    base.alpha_composite(im, (pad, pad))
    a = base.getchannel("A")
    rim = a.filter(ImageFilter.MaxFilter(r * 2 + 1))
    shadow = rim.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * 0.45))
    out = Image.new("RGBA", base.size, (0, 0, 0, 0))
    out.alpha_composite(Image.merge("RGBA", [Image.new("L", base.size, 40)] * 3 + [shadow]), (0, r // 2))
    out.alpha_composite(Image.merge("RGBA", [Image.new("L", base.size, 255)] * 3 + [rim]))
    out.alpha_composite(base)
    return trim(out)


def main():
    kyu = kyuuri_magari()
    kyu.save(S / "kyuuri_magari.png")
    tom = tomato_ware()
    tom.save(S / "tomato_ware.png")
    cab = cabbage_mushi()
    cab.save(S / "cabbage_mushi.png")
    sticker(cab).save(S / "cabbage_mushi_b.png")
    yasai_box(kyu, tom, cab).save(S / "yasai_box.png")
    print("ok")


if __name__ == "__main__":
    main()
