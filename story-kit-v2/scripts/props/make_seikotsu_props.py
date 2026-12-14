"""「あんたは今日も揉まない」（seikotsu-chokotto-short）の背景と小道具（PIL）。
  sk_bg.jpg（整骨院の施術室）/ sk_shutter.jpg（シャッター）/ sk_hari.png（張り紙）
いらすとや：sk_sensei.png, sk_sejutsu.png, sk_udon.png, sm3_*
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
    im = Image.new("RGBA", (W, H), (246, 240, 228, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 240], fill=(70, 120, 110, 255))
    d.text((W // 2, 120), "整骨院", font=F(GOTH, 100), fill="white", anchor="mm")
    for x0 in (40, 580):  # ベッド
        d.rounded_rectangle([x0, 980, x0 + 460, 1080], 20, fill=(120, 170, 200, 255), outline=LINE, width=6)
        d.rectangle([x0 + 40, 1080, x0 + 70, 1260], fill=(160, 160, 160, 255), outline=LINE, width=4)
        d.rectangle([x0 + 390, 1080, x0 + 420, 1260], fill=(160, 160, 160, 255), outline=LINE, width=4)
    d.rectangle([500, 300, 560, 1300], fill=(230, 230, 236, 255), outline=LINE, width=4)  # カーテン
    for y in range(320, 1300, 60):
        d.line([(505, y), (555, y + 30)], fill=(200, 200, 210, 255), width=3)
    d.rectangle([700, 420, 960, 760], fill=(255, 255, 255, 255), outline=LINE, width=6)  # 骨格ポスター
    d.ellipse([790, 450, 870, 530], outline=LINE, width=5)
    d.line([(830, 530), (830, 700)], fill=LINE, width=6)
    d.rectangle([0, 1300, W, H], fill=(200, 180, 150, 255))
    im.convert("RGB").save(S / "sk_bg.jpg", quality=92)
    im = Image.new("RGBA", (W, H), (120, 126, 132, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=(40, 50, 80, 255))
    d.rectangle([60, 300, W - 60, 1300], fill=(170, 176, 182, 255), outline=LINE, width=8)
    for y in range(330, 1300, 40):
        d.line([(60, y), (W - 60, y)], fill=(140, 146, 152, 255), width=5)
    d.rectangle([0, 1300, W, H], fill=(90, 94, 98, 255))
    im.convert("RGB").save(S / "sk_shutter.jpg", quality=92)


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
    paper("sk_hari.png", [("当面 19時で閉めます", 62, RED, GOTH), ("炎症の強い腰痛に効く", 52, PEN, GOTH), ("新しい施術を習うため", 52, PEN, GOTH),
                          ("毎晩 師匠の院へ", 62, RED, GOTH), ("通っています", 62, RED, GOTH), ("院長", 56, PEN, GOTH)], h=1000, title="営業時間変更のお知らせ")
    print("ok")
