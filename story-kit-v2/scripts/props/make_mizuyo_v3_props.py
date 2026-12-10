"""水曜の遠回り v3 の小道具：メモ帳のページ（近道。見られず）、3月のカレンダー、車いすのおじいさん（いらすとやを切り出し）"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public" / "story"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
EDGE = (90, 70, 54)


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
    rows = [("3/4", "つぼみ 3こ", (60, 50, 45)), ("3/11", "つぼみ 12こ", (60, 50, 45)), ("3/18", "近道。見られず", (70, 80, 140))]
    for i, (a, b, c) in enumerate(rows):
        y = 230 + 130 * i
        d.text((70, y), a, font=f2, fill=c, anchor="lm")
        d.text((280, y), b, font=f2, fill=c, anchor="lm")
    im.save(OUT / "memo_v3.png")


def calendar():
    W, H = 900, 820
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, W - 10, H - 10), fill=(255, 255, 252), outline=EDGE, width=8)
    d.rectangle((10, 10, W - 10, 170), fill=(232, 120, 150), outline=EDGE, width=8)
    d.text((W / 2, 92), "3月", font=ImageFont.truetype(GOTH, 110), fill="white", anchor="mm")
    f = ImageFont.truetype(GOTH, 50)
    cw = (W - 60) / 7
    for i, w in enumerate("日月火水木金土"):
        d.text((30 + cw * i + cw / 2, 220), w, font=f, fill=(200, 40, 40) if i == 0 else (60, 60, 70), anchor="mm")
    start = 0  # 2026/3/1 は日曜
    for day in range(1, 32):
        k = start + day - 1
        x = 30 + cw * (k % 7) + cw / 2
        y = 310 + (k // 7) * 100
        d.text((x, y), str(day), font=f, fill=(60, 60, 70), anchor="mm")
        if day == 25:
            d.ellipse((x - 52, y - 52, x + 52, y + 52), outline=(220, 30, 30), width=9)
            d.text((x, y + 62), "満開", font=ImageFont.truetype(GOTH, 34), fill=(220, 30, 30), anchor="mm")
    im.save(OUT / "calendar_3.png")


def otto(src):
    im = Image.open(src).convert("RGBA")
    im = im.crop(im.getbbox())
    im.save(OUT / "otto_smile.png")


if __name__ == "__main__":
    import sys
    page(); calendar()
    if len(sys.argv) > 1:
        otto(sys.argv[1])
    print("ok")
