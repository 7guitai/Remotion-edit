"""水曜の遠回り：メモ帳（表紙・中身）を PIL で描く。いらすとやに合わせて茶色っぽい太めのふち"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public" / "story"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
EDGE = (92, 62, 40)


def shadowed(img):
    sh = Image.new("RGBA", (img.width + 40, img.height + 40), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: 70 if v else 0)
    sh.paste((60, 40, 20, 255), (24, 28), a)
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    sh.alpha_composite(img, (10, 10))
    return sh


def cover():
    W, H = 760, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 36, fill=(236, 140, 150), outline=EDGE, width=8)
    d.rounded_rectangle((40, 40, W - 40, H - 40), 26, outline=(250, 196, 200), width=6)
    # 桜の花びら 5 つ
    import math
    for cx, cy, r in [(380, 430, 120), (200, 760, 60), (560, 800, 70)]:
        for k in range(5):
            a = math.radians(k * 72 - 90)
            x, y = cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a)
            d.ellipse((x - r * 0.42, y - r * 0.42, x + r * 0.42, y + r * 0.42), fill=(255, 238, 242), outline=EDGE, width=5)
        d.ellipse((cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2), fill=(250, 200, 80), outline=EDGE, width=4)
    f = ImageFont.truetype(HAND, 92)
    d.text((W / 2, 170), "さくら", font=f, fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=EDGE)
    shadowed(im).save(OUT / "memo_cover.png")


def page():
    W, H = 900, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 8, H - 8), 24, fill=(255, 251, 238), outline=EDGE, width=8)
    for y in range(190, H - 60, 130):
        d.line((50, y, W - 50, y), fill=(200, 215, 235), width=4)
    f = ImageFont.truetype(HAND, 76)
    f2 = ImageFont.truetype(HAND, 64)
    d.text((W / 2, 110), "お父さんへ", font=f, fill=(200, 60, 80), anchor="mm")
    lines = [("3/4", "つぼみ 3こ"), ("3/11", "つぼみ 12こ"), ("3/18", "さいた！1りん"), ("3/25", "")]
    for i, (a, b) in enumerate(lines):
        y = 170 + 130 * i + 60
        d.text((70, y), a, font=f2, fill=(60, 50, 45), anchor="lm")
        d.text((300, y), b, font=f2, fill=(60, 50, 45), anchor="lm")
    # 小さな桜の絵
    pass
    shadowed(im).save(OUT / "memo_open.png")


if __name__ == "__main__":
    cover()
    page()
    print("ok")
