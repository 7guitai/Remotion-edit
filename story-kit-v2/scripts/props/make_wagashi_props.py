"""「店頭に立つな」（wagashi-chokotto-short）の背景と小道具（PIL）。

  wg_bg.jpg     … 老舗和菓子屋の店内（のれん・ショーケース）
  wg_back.jpg   … 裏の作業場（箱の山）
  wg_box.png    … 菓子折の箱
  wg_box_broken.png … 床で割れた菓子折
  wg_shippu.png … 女将の手首の湿布
いらすとや：wg_kashi.png（茶菓子）
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, paste, room, shelf  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda p, s: ImageFont.truetype(p, s)


def bg():
    im, d = room(1350)
    d.rectangle([0, 120, W, 420], fill=(60, 70, 110, 255))  # のれん
    for x in range(0, W, 270):
        d.line([(x, 120), (x, 420)], fill=(240, 240, 240, 255), width=6)
    d.text((W // 2, 270), "和 菓 子", font=F(GOTH, 110), fill="white", anchor="mm")
    d.rectangle([40, 1000, W - 40, 1340], fill=(170, 120, 78, 255), outline=LINE, width=6)  # ショーケース
    d.rectangle([60, 860, W - 60, 1000], fill=(220, 236, 244, 160), outline=LINE, width=5)
    for i, x in enumerate(range(160, W - 100, 220)):
        paste(im, "wg_kashi.png", x, 870, 170)
    shelf(d, 120, 700, 960, [(200, 80, 80, 255), (240, 230, 210, 255), (90, 120, 80, 255), (240, 230, 210, 255)])
    im.convert("RGB").save(S / "wg_bg.jpg", quality=92)


def back():
    im, d = room(1300)
    for row in range(5):
        for col in range(4):
            x, y = 100 + col * 230, 1240 - row * 120
            d.rectangle([x, y - 110, x + 210, y], fill=(250, 246, 236, 255), outline=LINE, width=4)
            d.rectangle([x + 90, y - 110, x + 120, y], fill=(200, 80, 80, 255))
    im.convert("RGB").save(S / "wg_back.jpg", quality=92)


def box(name, broken=False):
    im = Image.new("RGBA", (760, 560), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if not broken:
        d.rectangle([40, 120, 720, 500], fill=(250, 246, 236, 255), outline=LINE, width=7)
        d.rectangle([340, 120, 420, 500], fill=(200, 80, 80, 255), outline=LINE, width=4)
        d.text((200, 310), "御菓子", font=F(GOTH, 64), fill="#2b3440", anchor="mm")
    else:
        d.polygon([(40, 300), (360, 240), (330, 520), (60, 500)], fill=(250, 246, 236, 255), outline=LINE)
        d.polygon([(400, 260), (720, 330), (700, 520), (420, 500)], fill=(250, 246, 236, 255), outline=LINE)
        for x, y in ((380, 160), (520, 200), (230, 180), (600, 120)):
            d.ellipse([x - 50, y - 40, x + 50, y + 40], fill=(230, 170, 190, 255), outline=LINE, width=4)
        d.line([(360, 240), (400, 260)], fill=LINE, width=6)
    im.save(S / name)


def shippu():
    im = Image.new("RGBA", (700, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 100, 660, 320], 100, fill=(250, 220, 190, 255), outline=LINE, width=6)
    d.rectangle([220, 110, 480, 310], fill=(255, 255, 255, 255), outline=LINE, width=4)
    for y in range(140, 300, 30):
        d.line([(240, y), (460, y)], fill=(210, 220, 230, 255), width=3)
    im.save(S / "wg_shippu.png")


if __name__ == "__main__":
    bg()
    back()
    box("wg_box.png")
    box("wg_box_broken.png", True)
    shippu()
    print("ok")
