"""「あんたは一番風呂に入れない」（sento-chokotto-short）の背景と小道具（PIL）。
  sn_bg.jpg（銭湯の湯船）/ sn_noren.jpg（のれんの入口）/ sn_hari.png（張り紙）/ sn_ken.png（回数券）
いらすとや：se_*（番台のおばあさん）, toku_*（俺）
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
    im = Image.new("RGBA", (W, H), (230, 240, 244, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 700], fill=(150, 200, 235, 255))  # 富士山の壁画
    d.polygon([(140, 700), (540, 220), (940, 700)], fill=(70, 110, 170, 255), outline=LINE)
    d.polygon([(420, 365), (540, 220), (660, 365), (600, 340), (540, 380), (480, 340)], fill=(255, 255, 255, 255))
    for y in range(700, 1100, 60):  # タイル
        for x in range(0, W, 60):
            d.rectangle([x, y, x + 58, y + 58], fill=(244, 248, 250, 255), outline=(200, 210, 216, 255))
    d.rectangle([0, 1100, W, 1180], fill=(180, 140, 100, 255), outline=LINE, width=6)  # 湯船のふち
    d.rectangle([0, 1180, W, H], fill=(120, 190, 220, 255))
    for x in (200, 520, 840):
        for k in range(3):
            d.arc([x - 40 + k * 20, 1000 - k * 60, x + k * 20, 1060 - k * 60], 180, 360, fill=(255, 255, 255, 255), width=6)
    im.convert("RGB").save(S / "sn_bg.jpg", quality=92)
    im = Image.new("RGBA", (W, H), (110, 90, 70, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=(60, 50, 40, 255))
    d.rectangle([120, 300, 960, 900], fill=(40, 70, 140, 255), outline=LINE, width=8)  # のれん
    d.line([(540, 300), (540, 900)], fill=LINE, width=8)
    d.text((330, 600), "ゆ", font=F(GOTH, 260), fill="white", anchor="mm")
    d.text((750, 600), "ゆ", font=F(GOTH, 260), fill="white", anchor="mm")
    d.rectangle([60, 900, W - 60, 1400], fill=(150, 120, 90, 255), outline=LINE, width=8)
    d.rectangle([0, 1400, W, H], fill=(130, 130, 130, 255))
    im.convert("RGB").save(S / "sn_noren.jpg", quality=92)


def ken():
    im = Image.new("RGBA", (760, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 750, 410], 20, fill=(250, 236, 200, 255), outline=LINE, width=6)
    d.text((380, 120), "入浴回数券", font=F(GOTH, 80), fill="#2b3440", anchor="mm")
    for i in range(6):
        d.rectangle([60 + i * 110, 220, 150 + i * 110, 350], outline=RED, width=5)
    im.save(S / "sn_ken.png")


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
    ken()
    paper("sn_hari.png", [("開店すぐのお湯は", 60, PEN, GOTH), ("とても熱くなっています", 54, RED, GOTH), ("心臓の弱い方は", 58, PEN, GOTH),
                          ("湯を足してから", 62, RED, GOTH), ("ご案内しています", 62, RED, GOTH), ("番台", 56, PEN, GOTH)], h=1000, title="一番風呂のお知らせ")
    print("ok")
