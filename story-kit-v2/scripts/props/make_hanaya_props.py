"""「その花束は客に売るな」（hanaya-chokotto-short）の背景と小道具（PIL）。

  hn_bg.jpg      … 花屋の店内（バケツの花・棚・レジ）
  hn_bouquet.png … 僕の花束
  hn_bouquet_w.png… しおれかけた花束
  hn_fuda.png    … カフェの花束に添えた札「新人作」
  hn_baiyaku.png … 札「ご予約済み」
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, room, shelf  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
FLW = [(236, 110, 140), (250, 200, 80), (240, 150, 190), (255, 255, 255), (200, 120, 220), (250, 140, 90)]


def flowers(d, cx, cy, r, n, seed, droop=0):
    rnd = random.Random(seed)
    for _ in range(n):
        a, rr = rnd.uniform(0, 2 * math.pi), rnd.uniform(0, r)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) * 0.7 + droop * rr / r * 60
        s = rnd.randint(34, 56)
        col = FLW[rnd.randrange(len(FLW))]
        if droop:
            col = tuple(int(c * 0.75 + 40) for c in col)
        for k in range(5):
            b = k * 2 * math.pi / 5
            px, py = x + s * 0.55 * math.cos(b), y + s * 0.55 * math.sin(b)
            d.ellipse([px - s * 0.45, py - s * 0.45, px + s * 0.45, py + s * 0.45], fill=col + (255,), outline=LINE, width=3)
        d.ellipse([x - s * 0.25, y - s * 0.25, x + s * 0.25, y + s * 0.25], fill=(250, 220, 90, 255), outline=LINE, width=2)


def bouquet(name, droop=0):
    im = Image.new("RGBA", (700, 1000), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(10):  # 葉
        a = math.pi + k * math.pi / 9
        d.ellipse([350 + 230 * math.cos(a) - 50, 360 + 160 * math.sin(a) - 25, 350 + 230 * math.cos(a) + 50,
                   360 + 160 * math.sin(a) + 25], fill=(110, 170, 100, 255), outline=LINE, width=3)
    flowers(d, 350, 330, 220, 26, 7, droop)
    d.polygon([(110, 420), (590, 420), (390, 960), (310, 960)], fill=(250, 236, 214, 255), outline=LINE)
    d.line([(150, 430), (330, 950)], fill=(230, 210, 180, 255), width=4)
    d.ellipse([280, 600, 420, 680], fill=(230, 80, 100, 255), outline=LINE, width=4)  # リボン
    d.polygon([(330, 650), (290, 760), (340, 720)], fill=(230, 80, 100, 255), outline=LINE)
    d.polygon([(370, 650), (410, 760), (360, 720)], fill=(230, 80, 100, 255), outline=LINE)
    im.save(S / name)


def bg():
    im, d = room(1350)
    for i, x in enumerate((140, 400, 660, 920)):  # 床のバケツと花
        d.polygon([(x - 100, 1200), (x + 100, 1200), (x + 80, 1420), (x - 80, 1420)], fill=(150, 170, 190, 255), outline=LINE)
        flowers(d, x, 1150, 110, 9, i + 3)
    shelf(d, 80, 700, 1000, [(240, 150, 190, 255), (250, 200, 80, 255), (200, 120, 220, 255), (255, 255, 255, 255)])
    for i, x in enumerate((180, 450, 720)):
        flowers(d, x, 620, 70, 6, i + 20)
    d.rectangle([0, 160, W, 300], fill=(110, 170, 100, 255))
    d.text((W // 2, 230), "FLOWER", font=F(GOTH, 90), fill="white", anchor="mm")
    im.convert("RGB").save(S / "hn_bg.jpg", quality=92)


def fuda(name, text, size=110):
    im = Image.new("RGBA", (620, 360), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 600, 340], 30, fill=(253, 251, 244, 255), outline=LINE, width=7)
    d.text((310, 180), text, font=F(HAND, size), fill="#3b3f46", anchor="mm")
    im.save(S / name)


if __name__ == "__main__":
    bg()
    bouquet("hn_bouquet.png")
    bouquet("hn_bouquet_w.png", droop=1)
    fuda("hn_fuda.png", "新人作")
    fuda("hn_baiyaku.png", "ご予約済み", 90)
    print("ok")
