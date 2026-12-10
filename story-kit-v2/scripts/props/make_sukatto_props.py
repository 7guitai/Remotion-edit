"""「手柄泥棒」（tegara-dorobou-sukatto-short）の素材を作る。

  .venv/bin/python scripts/props/make_sukatto_props.py
入力：public/story/src_boss/（いらすとや「怒る女性の上司のイラスト（三段階）」「オフィスのイラスト」）、bg_buildings.jpg
出力（public/story/）：
  bucho_shikaru.png / bucho_okoru.png / bucho_gekido.png … 上司（右の女性）だけを切り出したもの
  bg_office.jpg  … オフィスの中（窓の外にビル街）1080×1710
  bg_kaigi.jpg   … 会議室（ホワイトボード・長机）1080×1710
  pc_property.png … モニターに「企画書 のプロパティ」（作成者：佐藤）
  pc_circle.png   … pc_property.png に重ねる赤い輪（同じ大きさ）
"""
import math
import random
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
SRC = S / "src_boss"
BLACK = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-Black.ttf")
XB = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-ExtraBold.ttf")
LINE = (92, 70, 58, 255)  # いらすとや風のこげ茶のフチ


def label(m: np.ndarray):
    H, W = m.shape
    L = np.zeros((H, W), np.int32)
    n = 0
    boxes = {}
    for y in range(H):
        for x in range(W):
            if m[y, x] and not L[y, x]:
                n += 1
                q = deque([(y, x)])
                L[y, x] = n
                s, x0, x1, y0, y1 = 0, x, x, y, y
                while q:
                    cy, cx = q.popleft()
                    s += 1
                    x0, x1, y0, y1 = min(x0, cx), max(x1, cx), min(y0, cy), max(y1, cy)
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < H and 0 <= nx < W and m[ny, nx] and not L[ny, nx]:
                            L[ny, nx] = n
                            q.append((ny, nx))
                boxes[n] = (s, x0, x1, y0, y1)
    return L, boxes


def cut_boss(src: str, out: str) -> None:
    im = Image.open(SRC / src).convert("RGBA")
    a = np.array(im)
    L, boxes = label(a[:, :, 3] > 10)
    # 上司＝いちばん右まで伸びている大きなかたまり。頭の上の湯気（小さく、上のほう）も残す
    big = [k for k, b in boxes.items() if b[0] > 50000]
    boss = max(big, key=lambda k: boxes[k][2])
    bx0 = boxes[boss][1]
    keep = {boss}
    for k, (s, x0, x1, y0, y1) in boxes.items():
        if k != boss and s < 50000 and y1 < 235 and x1 > bx0 - 20:
            keep.add(k)
    mask = np.isin(L, list(keep))
    # フチのにじみ（アンチエイリアス）を拾うため少し広げる
    mimg = Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    a[:, :, 3] = np.minimum(a[:, :, 3], np.array(mimg))
    res = Image.fromarray(a)
    res = res.crop(res.getbbox())
    res.save(S / out)
    print("保存:", out, res.size)


def cover(img: Image.Image, W: int, H: int) -> Image.Image:
    r = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x = (img.width - W) // 2
    y = (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))


def vgrad(W: int, H: int, top, bottom) -> Image.Image:
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(top)[None, None, :] * (1 - g) + np.array(bottom)[None, None, :] * g)
    return Image.fromarray(np.repeat(arr, W, axis=1).astype(np.uint8), "RGB")


def bg_office() -> None:
    W, H = 1080, 1710
    im = vgrad(W, H, (236, 240, 244), (214, 220, 228))
    d = ImageDraw.Draw(im)
    # 窓（大きく、肩の上に空とビルが見えるように）
    wx0, wy0, wx1, wy1 = 40, 60, 1040, 1180
    city = cover(Image.open(S / "bg_buildings.jpg").convert("RGB"), wx1 - wx0, wy1 - wy0)
    im.paste(city, (wx0, wy0))
    # ブラインド（上 2 割だけ下りている）
    for i in range(14):
        y = wy0 + i * 17
        d.rectangle([wx0, y, wx1, y + 13], fill=(246, 247, 249))
        d.line([wx0, y + 13, wx1, y + 13], fill=(200, 205, 212), width=3)
    d.rectangle([wx0, wy0 + 14 * 17, wx1, wy0 + 14 * 17 + 18], fill=(226, 229, 234), outline=(170, 176, 186), width=3)
    # 窓枠と真ん中の桟
    d.rectangle([wx0 - 14, wy0 - 14, wx1 + 14, wy1 + 14], outline=(150, 158, 170), width=16)
    d.rectangle([wx0, wy0, wx1, wy1], outline=(190, 196, 206), width=6)
    d.rectangle([538, wy0, 552, wy1], fill=(176, 183, 194))
    # 窓台
    d.rectangle([wx0 - 30, wy1 + 10, wx1 + 30, wy1 + 44], fill=(232, 234, 238), outline=(170, 176, 186), width=4)
    # 床
    d.rectangle([0, 1400, W, H], fill=(196, 202, 210))
    d.line([0, 1400, W, 1400], fill=(160, 166, 176), width=6)
    for x in range(-400, W + 400, 140):
        d.line([540 + (x - 540) * 0.35, 1400, x, H], fill=(186, 192, 200), width=3)
    # オフィスの小物（左下）
    room = Image.open(SRC / "src_office_room.png").convert("RGBA")
    room = room.resize((600, round(600 * room.height / room.width)), Image.LANCZOS)
    im.paste(room, (-40, H - room.height - 40), room)
    im.save(S / "bg_office.jpg", quality=92)
    print("保存: bg_office.jpg")


def bg_kaigi() -> None:
    W, H = 1080, 1710
    im = vgrad(W, H, (244, 236, 222), (226, 214, 196))
    d = ImageDraw.Draw(im)
    # 腰壁
    d.rectangle([0, 1180, W, H], fill=(196, 170, 136))
    d.line([0, 1180, W, 1180], fill=(150, 120, 88), width=8)
    # ホワイトボード
    x0, y0, x1, y1 = 120, 160, 960, 860
    d.rounded_rectangle([x0 + 10, y0 + 14, x1 + 10, y1 + 14], 16, fill=(200, 190, 175))
    d.rounded_rectangle([x0, y0, x1, y1], 16, fill=(252, 253, 255), outline=(150, 156, 166), width=14)
    d.rectangle([x0 + 40, y1 + 6, x1 - 40, y1 + 30], fill=(170, 176, 186))
    # 棒グラフ（線だけ）
    bx = x0 + 150
    d.line([bx, 260, bx, 760, x1 - 120, 760], fill=(70, 90, 140), width=8)
    for i, h in enumerate([170, 250, 320, 430]):
        cx = bx + 90 + i * 150
        d.rectangle([cx, 760 - h, cx + 80, 760], outline=(60, 120, 210), width=8)
    d.line([bx + 130, 560, bx + 280, 480, bx + 430, 420, bx + 580, 300], fill=(225, 70, 60), width=8)
    # 長机（手前の縁）
    d.polygon([(-50, 1440), (W + 50, 1440), (W + 50, 1530), (-50, 1530)], fill=(150, 110, 72))
    d.rectangle([-10, 1420, W + 10, 1446], fill=(176, 134, 92), outline=LINE[:3], width=4)
    im.save(S / "bg_kaigi.jpg", quality=92)
    print("保存: bg_kaigi.jpg")


def pc_property() -> None:
    W, H = 1000, 900
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 台
    d.polygon([(430, 690), (570, 690), (600, 820), (400, 820)], fill=(150, 156, 166, 255), outline=LINE, width=7)
    d.rounded_rectangle([300, 800, 700, 860], 20, fill=(170, 176, 186, 255), outline=LINE, width=7)
    # 本体
    d.rounded_rectangle([30, 30, 970, 710], 34, fill=(72, 76, 86, 255), outline=LINE, width=9)
    d.rounded_rectangle([44, 44, 956, 110], 24, fill=(96, 100, 112, 255))  # 上のハイライト
    d.rounded_rectangle([30, 30, 970, 710], 34, outline=LINE, width=9)
    # 画面
    sx0, sy0, sx1, sy1 = 72, 72, 928, 660
    d.rectangle([sx0, sy0, sx1, sy1], fill=(228, 238, 250, 255))
    # ウィンドウ
    d.rounded_rectangle([sx0 + 26, sy0 + 26, sx1 - 26, sy1 - 26], 14, fill=(255, 255, 255, 255), outline=(120, 130, 150, 255), width=4)
    d.rounded_rectangle([sx0 + 26, sy0 + 26, sx1 - 26, sy0 + 120], 14, fill=(52, 108, 214, 255))
    d.rectangle([sx0 + 26, sy0 + 100, sx1 - 26, sy0 + 120], fill=(52, 108, 214, 255))
    ft = ImageFont.truetype(XB, 50)
    d.text((sx0 + 56, sy0 + 46), "企画書 のプロパティ", font=ft, fill=(255, 255, 255, 255))
    d.text((sx1 - 96, sy0 + 40), "×", font=ImageFont.truetype(XB, 56), fill=(255, 255, 255, 255))
    f1 = ImageFont.truetype(BLACK, 96)
    f2 = ImageFont.truetype(XB, 64)
    d.text((sx0 + 70, sy0 + 190), "作成者：佐藤", font=f1, fill=(30, 34, 44, 255))
    d.line([sx0 + 60, sy0 + 340, sx1 - 60, sy0 + 340], fill=(210, 216, 226, 255), width=4)
    d.text((sx0 + 70, sy0 + 380), "作成日：11月2日", font=f2, fill=(70, 76, 90, 255))
    d.text((sx0 + 70, sy0 + 460), "　　　　午前2時", font=f2, fill=(70, 76, 90, 255))
    im.save(S / "pc_property.png")
    print("保存: pc_property.png")

    # 赤い輪（手描き風に 2 周）
    c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dc = ImageDraw.Draw(c)
    cx, cy, rx, ry = sx0 + 370, sy0 + 250, 360, 105
    rnd = random.Random(3)
    for lap in range(2):
        pts = []
        for i in range(0, 361, 4):
            t = math.radians(i - 160)
            j = 1 + 0.03 * math.sin(i * 0.05 + lap) + lap * 0.04
            pts.append((cx + rx * j * math.cos(t) + rnd.uniform(-2, 2), cy + ry * j * math.sin(t) + rnd.uniform(-2, 2)))
        dc.line(pts, fill=(232, 20, 30, 255), width=16 - lap * 4, joint="curve")
    c.save(S / "pc_circle.png")
    print("保存: pc_circle.png")


if __name__ == "__main__":
    cut_boss("joushi_buka_women1_shikaru.png", "bucho_shikaru.png")
    cut_boss("joushi_buka_women2_okoru.png", "bucho_okoru.png")
    cut_boss("joushi_buka_women3_gekido.png", "bucho_gekido.png")
    bg_office()
    bg_kaigi()
    pc_property()
