"""「裏方だけして」（suizoku-chokotto-short）の背景と小道具（PIL）。

  sz_bg.jpg     … イルカプールのプールサイド
  sz_bg_back.jpg… 調餌室（ステンレスの作業台・バケツ）
  sz_sara.png   … 小皿に並んだ細い骨
  sz_bucket.png … 魚の入ったバケツ
いらすとや：sz_show.png（イルカのショー）、sz_iruka.png（バンドウイルカ）
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, H, paste  # noqa: E402


def bg():
    im = Image.new("RGBA", (W, H), (200, 230, 248, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 900):  # 空のグラデーション
        c = int(200 + 40 * y / 900)
        d.line([(0, y), (W, y)], fill=(c - 40, c - 10, 255, 255))
    d.rectangle([0, 700, W, 900], fill=(230, 236, 240, 255), outline=LINE, width=5)  # 観客席
    for x in range(0, W, 60):
        d.line([(x, 700), (x, 900)], fill=(200, 206, 212, 255), width=3)
    d.rectangle([0, 900, W, 1500], fill=(70, 160, 220, 255))  # プール
    for y in range(930, 1500, 70):
        for x in range(-40, W, 160):
            d.arc([x, y, x + 120, y + 40], 200, 340, fill=(150, 210, 245, 255), width=5)
    d.rectangle([0, 1500, W, H], fill=(236, 232, 222, 255))  # プールサイド
    for x in range(0, W, 120):
        d.line([(x, 1500), (x, H)], fill=(214, 208, 196, 255), width=4)
    d.line([(0, 1500), (W, 1500)], fill=LINE, width=6)
    paste(im, "sz_iruka.png", 760, 1020, 420)
    im.convert("RGB").save(S / "sz_bg.jpg", quality=92)


def bg_back():
    im = Image.new("RGBA", (W, H), (226, 232, 236, 255))
    d = ImageDraw.Draw(im)
    for y in range(0, 1200, 80):  # タイル壁
        d.line([(0, y), (W, y)], fill=(206, 214, 220, 255), width=3)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, 1200)], fill=(206, 214, 220, 255), width=3)
    d.rectangle([0, 1200, W, H], fill=(170, 182, 190, 255))
    d.rectangle([0, 1100, W, 1160], fill=(214, 220, 226, 255), outline=LINE, width=6)  # 作業台
    d.rectangle([30, 1160, W - 30, 1560], fill=(186, 194, 202, 255), outline=LINE, width=6)
    for cx in (200, 520, 840):
        bucket(d, cx, 1600, 220)
    im.convert("RGB").save(S / "sz_bg_back.jpg", quality=92)


def bucket(d, cx, top, w):
    d.polygon([(cx - w // 2, top), (cx + w // 2, top), (cx + w // 2 - 30, top + w), (cx - w // 2 + 30, top + w)],
              fill=(90, 150, 210, 255), outline=LINE)
    d.ellipse([cx - w // 2, top - 30, cx + w // 2, top + 30], fill=(60, 110, 160, 255), outline=LINE, width=5)


def sara():
    im = Image.new("RGBA", (860, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([20, 120, 840, 540], fill=(250, 250, 250, 255), outline=LINE, width=8)
    d.ellipse([110, 190, 750, 470], outline=(210, 214, 220, 255), width=6)
    for i, (x, y, a) in enumerate([(220, 300, 0), (330, 360, 1), (450, 290, 0), (560, 350, 1), (640, 290, 0)]):
        d.line([(x, y), (x + 110, y + (30 if a else -30))], fill=(236, 226, 200, 255), width=10)
        d.line([(x, y), (x + 110, y + (30 if a else -30))], fill=(150, 140, 120, 255), width=2)
    im.save(S / "sz_sara.png")


def bucket_prop():
    im = Image.new("RGBA", (600, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i in range(5):  # 魚
        x = 120 + i * 80
        d.ellipse([x, 40 + (i % 2) * 30, x + 90, 140 + (i % 2) * 30], fill=(180, 196, 210, 255), outline=LINE, width=4)
    bucket(d, 300, 160, 460)
    im.save(S / "sz_bucket.png")


if __name__ == "__main__":
    bg()
    bg_back()
    sara()
    bucket_prop()
    print("ok")
