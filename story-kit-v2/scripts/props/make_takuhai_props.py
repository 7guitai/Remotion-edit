"""「あんただけ裏口に回ってくれ」（takuhai-chokotto-short）の背景と小道具（PIL）。
  td_bg.jpg（営業所の正面窓口）/ td_ura.jpg（薄暗い裏口）/ td_hari.png（張り紙）/ td_box.png（ワレモノの箱）
いらすとや：td_nimotsu.png, td_tougei.png
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, H, paste  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
PEN, RED = "#3b3f46", "#d8251c"



def bg():
    im = Image.new("RGBA", (W, H), (240, 238, 230, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 260], fill=(40, 110, 70, 255))
    d.text((W // 2, 130), "宅配便 営業所", font=F(GOTH, 90), fill="white", anchor="mm")
    d.rectangle([0, 1000, W, 1180], fill=(150, 120, 90, 255), outline=LINE, width=8)  # カウンター
    d.rectangle([0, 820, W, 900], fill=(90, 96, 104, 255), outline=LINE, width=6)  # コンベア
    for x in range(20, W, 80):
        d.ellipse([x, 880, x + 40, 920], fill=(60, 64, 70, 255))
    for x in (120, 420, 760):
        d.rectangle([x, 690, x + 200, 820], fill=(206, 170, 120, 255), outline=LINE, width=5)
    d.rectangle([0, 1180, W, H], fill=(200, 200, 196, 255))
    im.convert("RGB").save(S / "td_bg.jpg", quality=92)
    im = Image.new("RGBA", (W, H), (70, 70, 74, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([260, 300, 820, 1200], fill=(110, 110, 104, 255), outline=LINE, width=10)  # 裏口の扉
    d.rectangle([300, 340, 780, 560], fill=(150, 170, 180, 255), outline=LINE, width=6)
    d.ellipse([500, 140, 580, 220], fill=(255, 236, 160, 255), outline=LINE, width=5)  # 裸電球
    d.text((540, 640), "搬入口", font=F(GOTH, 80), fill="#e8e2c8", anchor="mm")
    d.rectangle([0, 1200, W, H], fill=(50, 50, 54, 255))
    for x in (60, 860):
        d.rectangle([x, 1000, x + 170, 1200], fill=(180, 150, 110, 255), outline=LINE, width=5)
    im.convert("RGB").save(S / "td_ura.jpg", quality=92)


def box():
    im = Image.new("RGBA", (760, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(80, 200), (380, 80), (680, 200), (380, 320)], fill=(226, 192, 140, 255), outline=LINE)
    d.polygon([(80, 200), (380, 320), (380, 600), (80, 480)], fill=(206, 170, 120, 255), outline=LINE)
    d.polygon([(380, 320), (680, 200), (680, 480), (380, 600)], fill=(186, 150, 104, 255), outline=LINE)
    d.rectangle([120, 300, 340, 420], fill="#d8251c")
    d.text((230, 360), "ワレモノ", font=F(GOTH, 44), fill="white", anchor="mm")
    im.save(S / "td_box.png")


def paper(name, lines, w=820, h=1000, fill="#fbfbf6", title=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], fill=fill, outline=LINE, width=6)
    y = 110
    if title:
        d.text((w // 2, 100), title, font=F(GOTH, 64), fill="#2b3440", anchor="mm")
        d.line([(60, 170), (w - 60, 170)], fill="#7a8a96", width=4)
        y = 270
    for text, size, col, font in lines:
        d.text((w // 2, y), text, font=F(font, size), fill=col, anchor="mm")
        y += int(size * 1.6)
    im.save(S / name)


if __name__ == "__main__":
    bg()
    box()
    paper("td_hari.png", [("正面受付の荷物は", 60, PEN, GOTH), ("自動仕分け機を通ります", 52, PEN, GOTH),
                          ("手積みでの対応は", 62, RED, GOTH), ("8時50分まで", 80, RED, GOTH), ("裏口のみ", 80, RED, GOTH)], h=900, title="お知らせ")
    print("ok")
