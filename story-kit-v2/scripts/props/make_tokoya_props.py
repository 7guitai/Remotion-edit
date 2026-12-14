"""「あんたの髪は今日も切らない」（tokoya-chokotto-short）の背景と小道具（PIL）。
  tk_bg.jpg（町の床屋）/ tk_hari.png（張り紙）/ tk_card.png（結婚式の招待状）
いらすとや：tk_man.png, tk_kaozori.png, kaku_m_*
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
    im = Image.new("RGBA", (W, H), (236, 230, 220, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 260], fill=(40, 60, 110, 255))
    d.text((W // 2, 130), "理容 さとう", font=F(GOTH, 100), fill="white", anchor="mm")
    for x0 in (80, 580):  # 鏡
        d.rounded_rectangle([x0, 340, x0 + 420, 900], 30, fill=(200, 225, 235, 255), outline=LINE, width=8)
        d.line([(x0 + 60, 420), (x0 + 160, 320 + 200)], fill=(240, 250, 255, 255), width=10)
        d.rounded_rectangle([x0 + 60, 1000, x0 + 360, 1200], 30, fill=(150, 40, 40, 255), outline=LINE, width=6)  # 椅子
        d.rectangle([x0 + 190, 1200, x0 + 230, 1330], fill=(160, 160, 160, 255), outline=LINE, width=4)
    for i, c in enumerate([(220, 30, 40), (255, 255, 255), (30, 60, 180)] * 3):  # サインポール
        d.polygon([(1010, 300 + i * 60), (1060, 270 + i * 60), (1060, 330 + i * 60), (1010, 360 + i * 60)], fill=c)
    d.rectangle([0, 1330, W, H], fill=(200, 190, 170, 255))
    for x in range(0, W, 120):
        d.rectangle([x, 1330, x + 60, 1390], fill=(60, 60, 60, 255))
    im.convert("RGB").save(S / "tk_bg.jpg", quality=92)


def card():
    im = Image.new("RGBA", (720, 520), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 710, 510], 20, fill=(255, 252, 244, 255), outline=LINE, width=6)
    d.rectangle([40, 40, 680, 480], outline=(210, 170, 80, 255), width=6)
    d.text((360, 170), "ご招待状", font=F(GOTH, 96), fill="#b8860b", anchor="mm")
    d.text((360, 320), "結婚披露宴", font=F(GOTH, 72), fill=PEN, anchor="mm")
    d.text((360, 420), "♥", font=F(GOTH, 60), fill="#e2307c", anchor="mm")
    im.save(S / "tk_card.png")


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
    card()
    paper("tk_hari.png", [("式の前のお客様へ", 62, PEN, GOTH), ("早く切りすぎると", 58, PEN, GOTH), ("当日に形が崩れます", 58, RED, GOTH),
                          ("式の前夜は", 62, PEN, GOTH), ("夜10時まで開けて", 62, RED, GOTH), ("お待ちしています", 60, RED, GOTH), ("店主", 54, PEN, GOTH)], h=1060, title="お知らせ")
    print("ok")
