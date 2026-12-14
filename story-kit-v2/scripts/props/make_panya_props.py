"""「あなたには焼きたては売れない」（panya-chokotto-short）の背景と小道具（PIL）。
  pn_bg.jpg（パン屋の店内）/ pn_hari.png（張り紙）/ pn_tag.png（卵・乳なしの札）
いらすとや：pn_man.png, pn_set.png, pn_kame.png, bmom_*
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
    im = Image.new("RGBA", (W, H), (250, 238, 214, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 260], fill=(150, 90, 50, 255))
    d.text((W // 2, 130), "ベーカリー", font=F(GOTH, 100), fill="white", anchor="mm")
    for y in (480, 760, 1040):  # 棚
        d.rectangle([40, y, W - 40, y + 30], fill=(170, 120, 70, 255), outline=LINE, width=5)
        for x in range(80, W - 120, 170):
            d.ellipse([x, y - 80, x + 140, y + 10], fill=(220, 160, 80, 255), outline=LINE, width=4)
    d.rectangle([0, 1250, W, H], fill=(190, 150, 110, 255))
    d.rectangle([680, 300, 1040, 460], fill=(90, 90, 96, 255), outline=LINE, width=6)  # 窯
    d.rectangle([720, 340, 1000, 430], fill=(255, 140, 40, 255))
    im.convert("RGB").save(S / "pn_bg.jpg", quality=92)


def tag():
    im = Image.new("RGBA", (700, 380), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 690, 370], 20, fill=(255, 255, 255, 255), outline=LINE, width=6)
    d.text((350, 120), "卵・乳 不使用", font=F(GOTH, 80), fill=RED, anchor="mm")
    d.text((350, 260), "翌朝渡し", font=F(GOTH, 90), fill=PEN, anchor="mm")
    im.save(S / "pn_tag.png")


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
    tag()
    paper("pn_hari.png", [("焼きたての棚は", 60, PEN, GOTH), ("卵・乳の生地と同じ窯です", 50, RED, GOTH), ("アレルギーのお子さん用は", 52, PEN, GOTH),
                          ("毎朝5時 窯と道具を洗い", 54, RED, GOTH), ("別に焼いています", 60, RED, GOTH), ("店主", 56, PEN, GOTH)], h=1000, title="アレルギー対応パンについて")
    print("ok")
