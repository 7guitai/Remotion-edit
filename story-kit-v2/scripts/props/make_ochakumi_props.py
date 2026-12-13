"""「お茶汲みはあなただけ」（ochakumi-chokotto-short）の背景と小道具（PIL）。

  bk_bg.jpg   … 地方銀行の店内（窓口・番号表示）
  bk_osetsu.jpg … 応接室（ソファ・ローテーブル）
  bk_cha.png  … お盆の湯のみ
  bk_tsuchi.png … 本部からの通知「特別推薦 法人営業部」
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, clock, room  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda p, s: ImageFont.truetype(p, s)


def bg():
    im, d = room(1300)
    d.rectangle([0, 150, W, 330], fill=(40, 110, 90, 255))
    d.text((W // 2, 240), "ひだまり銀行", font=F(GOTH, 90), fill="white", anchor="mm")
    d.rectangle([700, 420, 1000, 580], fill=(30, 34, 40, 255), outline=LINE, width=6)
    d.text((850, 500), "0 2 5", font=F(GOTH, 80), fill=(250, 90, 80, 255), anchor="mm")
    clock(d, 260, 500, 100, 10, 0)
    d.rectangle([0, 1060, W, 1120], fill=(230, 226, 214, 255), outline=LINE, width=6)
    d.rectangle([20, 1120, W - 20, 1500], fill=(120, 150, 140, 255), outline=LINE, width=6)
    for x in range(20, W, 260):
        d.rectangle([x + 20, 720, x + 240, 1060], fill=(220, 236, 244, 120), outline=LINE, width=4)
    im.convert("RGB").save(S / "bk_bg.jpg", quality=92)


def osetsu():
    im, d = room(1250)
    d.rectangle([340, 360, 740, 640], fill=(240, 236, 220, 255), outline=LINE, width=8)  # 額
    d.polygon([(380, 600), (520, 440), (620, 540), (700, 600)], fill=(110, 160, 110, 255))
    d.rounded_rectangle([60, 900, 1020, 1250], 60, fill=(120, 70, 50, 255), outline=LINE, width=8)  # ソファ
    d.rounded_rectangle([100, 800, 980, 960], 50, fill=(140, 85, 60, 255), outline=LINE, width=8)
    d.rectangle([200, 1380, 880, 1440], fill=(170, 120, 78, 255), outline=LINE, width=6)  # テーブル
    im.convert("RGB").save(S / "bk_osetsu.jpg", quality=92)


def cha():
    im = Image.new("RGBA", (760, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([20, 320, 740, 480], fill=(110, 70, 50, 255), outline=LINE, width=7)
    for cx in (230, 530):
        d.polygon([(cx - 110, 140), (cx + 110, 140), (cx + 80, 380), (cx - 80, 380)], fill=(240, 236, 226, 255), outline=LINE)
        d.ellipse([cx - 110, 110, cx + 110, 170], fill=(150, 190, 100, 255), outline=LINE, width=5)
        d.line([(cx - 20, 90), (cx - 40, 30)], fill=(200, 200, 200, 255), width=6)
        d.line([(cx + 20, 90), (cx + 40, 20)], fill=(200, 200, 200, 255), width=6)
    im.save(S / "bk_cha.png")


def tsuchi():
    im = Image.new("RGBA", (820, 1000), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, 804, 984], fill=(252, 252, 246, 255), outline=LINE, width=6)
    d.text((410, 110), "通 知", font=F(GOTH, 80), fill="#2b3440", anchor="mm")
    d.line([(60, 190), (760, 190)], fill="#7a8a96", width=4)
    d.text((410, 340), "正社員登用", font=F(GOTH, 72), fill="#3b3f46", anchor="mm")
    d.text((410, 460), "特別推薦", font=F(GOTH, 110), fill=(216, 37, 28, 255), anchor="mm")
    d.text((410, 620), "推薦先：法人営業部", font=F(GOTH, 58), fill="#3b3f46", anchor="mm")
    d.text((410, 860), "ひだまり銀行 本部", font=F(GOTH, 48), fill="#6a7682", anchor="mm")
    im.save(S / "bk_tsuchi.png")


if __name__ == "__main__":
    bg()
    osetsu()
    cha()
    tsuchi()
    print("ok")
