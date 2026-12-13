"""「お土産は二度と買うな」（akikan-chokotto-short）の小道具（PIL）。

  ak_kan.png    … 焼き菓子の缶（ふた付き）
  ak_saiho.png  … 裁縫箱になった同じ缶（針山・糸）
  ak_phone.png  … 夫のスマホの写真（裁縫箱）
  ak_kinchaku.png … 缶から出てきた手作りの巾着
  ak_bag.png    … デパ地下の紙袋
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
BLUE = (70, 110, 170, 255)


def kan(d, x0, y0, w, h, lid=True):
    d.rounded_rectangle([x0, y0 + 40, x0 + w, y0 + h], 30, fill=BLUE, outline=LINE, width=7)
    for i in range(4):
        cx = x0 + 70 + i * (w - 140) // 3
        d.ellipse([cx - 40, y0 + h // 2, cx + 40, y0 + h // 2 + 80], fill=(240, 220, 160, 255), outline=LINE, width=4)
    if lid:
        d.rounded_rectangle([x0 - 20, y0, x0 + w + 20, y0 + 80], 26, fill=(90, 135, 200, 255), outline=LINE, width=7)
        d.text((x0 + w // 2, y0 + 40), "COOKIES", font=F(GOTH, 46), fill="white", anchor="mm")


def can():
    im = Image.new("RGBA", (760, 560), (0, 0, 0, 0))
    kan(ImageDraw.Draw(im), 60, 60, 640, 460)
    im.save(S / "ak_kan.png")


def saiho(name="ak_saiho.png", size=(760, 600)):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    kan(d, 60, 120, 640, 440, lid=False)
    d.rectangle([90, 170, 670, 260], fill=(60, 95, 150, 255))
    for i, c in enumerate([(230, 80, 90), (250, 200, 80), (120, 180, 110), (240, 240, 240)]):
        x = 150 + i * 120
        d.rectangle([x - 30, 70, x + 30, 190], fill=c + (255,), outline=LINE, width=4)  # 糸巻き
    d.ellipse([560, 60, 700, 170], fill=(220, 80, 90, 255), outline=LINE, width=5)  # 針山
    for x in (590, 620, 650):
        d.line([(x, 70), (x - 10, 20)], fill=(120, 120, 120, 255), width=4)
    im.save(S / name)


def phone():
    saiho("_ak_tmp.png")
    im = Image.new("RGBA", (620, 1060), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 600, 1040], 60, fill=(40, 44, 52, 255), outline=LINE, width=6)
    d.rectangle([50, 100, 570, 960], fill=(236, 226, 210, 255))
    p = Image.open(S / "_ak_tmp.png").convert("RGBA").resize((480, 379))
    im.alpha_composite(p, (70, 340))
    (S / "_ak_tmp.png").unlink()
    im.save(S / "ak_phone.png")


def kinchaku():
    im = Image.new("RGBA", (640, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(150, 180), (490, 180), (580, 640), (60, 640)], fill=(236, 120, 150, 255), outline=LINE)
    for x in range(120, 560, 70):
        for y in range(240, 620, 70):
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(255, 255, 255, 255))
    d.rectangle([140, 160, 500, 200], fill=(220, 90, 120, 255), outline=LINE, width=4)
    d.line([(320, 170), (250, 60)], fill=(240, 200, 80, 255), width=10)
    d.line([(320, 170), (390, 60)], fill=(240, 200, 80, 255), width=10)
    im.save(S / "ak_kinchaku.png")


def bag():
    im = Image.new("RGBA", (600, 760), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([60, 200, 540, 740], fill=(250, 246, 238, 255), outline=LINE, width=7)
    d.arc([180, 60, 420, 300], 180, 360, fill=LINE, width=12)
    d.rectangle([60, 360, 540, 460], fill=(160, 40, 60, 255))
    d.text((300, 410), "高級洋菓子", font=F(GOTH, 52), fill="white", anchor="mm")
    im.save(S / "ak_bag.png")


if __name__ == "__main__":
    can()
    saiho()
    phone()
    kinchaku()
    bag()
    print("ok")
