"""「あなたは一番古い椅子だ」（haisha-chokotto-short）の背景と小道具（PIL）。
  hs_bg.jpg（歯科医院の診察室）/ hs_old.png（黄ばんだ古い椅子）/ hs_hari.png（張り紙）/ hs_saiyo.png（採用通知）
いらすとや：hs_chiryo.png, hs_build.png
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


def chair(d, x, y, s, seat, base):
    k = lambda v: int(v * s)
    d.rounded_rectangle([x, y, x + k(60), y + k(200)], 20, fill=seat, outline=LINE, width=5)  # 背
    d.rounded_rectangle([x + k(40), y + k(160), x + k(260), y + k(220)], 20, fill=seat, outline=LINE, width=5)  # 座
    d.rectangle([x + k(120), y + k(220), x + k(150), y + k(300)], fill=base, outline=LINE, width=4)
    d.rounded_rectangle([x + k(60), y + k(290), x + k(220), y + k(320)], 10, fill=base, outline=LINE, width=4)
    d.line([(x + k(200), y + k(160)), (x + k(230), y + k(40)), (x + k(300), y + k(40))], fill=LINE, width=6)
    d.ellipse([x + k(280), y + k(20), x + k(330), y + k(60)], fill="#fff6c8", outline=LINE, width=4)


def bg():
    im = Image.new("RGBA", (W, H), (236, 244, 246, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 1150, W, H], fill=(196, 214, 220, 255))
    for x in range(0, W, 120):
        d.line([(x, 1150), (x, H)], fill=(180, 200, 206, 255), width=3)
    d.rectangle([80, 120, 500, 420], fill=(190, 226, 244, 255), outline=LINE, width=8)  # 窓
    d.line([(290, 120), (290, 420)], fill=LINE, width=6)
    for i in range(3):
        chair(d, 60 + i * 330, 820, 1.0, (90, 170, 220, 255), (220, 224, 228, 255))
    chair(d, 760, 520, 0.8, (214, 196, 120, 255), (150, 140, 120, 255))  # 奥の古い椅子
    d.text((880, 470), "5", font=F(GOTH, 70), fill="#2b3440", anchor="mm")
    im.convert("RGB").save(S / "hs_bg.jpg", quality=92)


def old():
    im = Image.new("RGBA", (760, 760), (0, 0, 0, 0))
    chair(ImageDraw.Draw(im), 80, 120, 1.9, (214, 196, 120, 255), (150, 140, 120, 255))
    im.save(S / "hs_old.png")


def paper(name, lines, w=820, h=1000, fill="#fbfbf6", title=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], fill=fill, outline=LINE, width=6)
    y = 110
    if title:
        d.text((w // 2, 100), title, font=F(GOTH, 64), fill="#2b3440", anchor="mm")
        d.line([(60, 170), (w - 60, 170)], fill="#7a8a96", width=4)
        y = 260
    for text, size, col, font in lines:
        d.text((w // 2, y), text, font=F(font, size), fill=col, anchor="mm")
        y += int(size * 1.5)
    im.save(S / name)


if __name__ == "__main__":
    bg()
    old()
    paper("hs_hari.png", [("5番台の旧型チェアは", 54, PEN, GOTH), ("撤去を見送りました", 54, PEN, GOTH),
                          ("角度を1ミリ単位で", 58, RED, GOTH), ("手動調整できる唯一の台", 52, RED, GOTH),
                          ("顎の痛みが強い方のため", 50, PEN, GOTH), ("毎朝 院長が手動点検", 56, PEN, GOTH),
                          ("開始が遅れる場合あり", 52, PEN, GOTH)], h=1060, title="お知らせ")
    paper("hs_saiyo.png", [("採用", 160, RED, GOTH), ("内定のお知らせ", 70, PEN, GOTH)], h=600, title="通知")
    print("ok")
