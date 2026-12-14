"""「あなたは30分で上がって」（pool-chokotto-short）の背景と小道具（PIL）。
  pl_bg.jpg（市民プール）/ pl_lobby.jpg（ロビー）/ pl_hari.png（張り紙）/ pl_photo.png（式の写真）
いらすとや：pl_kanshi.png, pl_dai.png, pl_walk.png, pmom_*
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
    im = Image.new("RGBA", (W, H), (226, 238, 244, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 180):  # 窓
        d.rectangle([x + 20, 120, x + 160, 520], fill=(200, 230, 250, 255), outline=LINE, width=5)
    d.rectangle([0, 900, W, H], fill=(70, 170, 220, 255))
    for y in (1100, 1350, 1600):  # レーン
        for x in range(0, W, 60):
            d.ellipse([x, y - 14, x + 40, y + 14], fill=(255, 80, 80, 255) if (x // 60) % 2 else (255, 255, 255, 255))
    for y in range(940, H, 70):
        d.arc([100, y, 500, y + 40], 200, 340, fill=(150, 210, 240, 255), width=4)
        d.arc([600, y + 30, 1000, y + 70], 200, 340, fill=(150, 210, 240, 255), width=4)
    d.rectangle([0, 820, W, 900], fill=(236, 236, 230, 255), outline=LINE, width=5)
    d.text((140, 990), "1", font=F(GOTH, 90), fill="white", anchor="mm")
    im.convert("RGB").save(S / "pl_bg.jpg", quality=92)
    im = Image.new("RGBA", (W, H), (240, 232, 214, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 260], fill=(40, 120, 170, 255))
    d.text((W // 2, 130), "市民プール", font=F(GOTH, 100), fill="white", anchor="mm")
    d.rectangle([0, 1050, W, 1230], fill=(170, 130, 90, 255), outline=LINE, width=8)
    d.text((W // 2, 1140), "受付", font=F(GOTH, 80), fill="white", anchor="mm")
    d.rectangle([0, 1230, W, H], fill=(210, 200, 186, 255))
    im.convert("RGB").save(S / "pl_lobby.jpg", quality=92)


def photo():
    im = Image.new("RGBA", (760, 600), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, 750, 590], fill=(255, 255, 255, 255), outline=LINE, width=6)
    d.rectangle([40, 40, 720, 560], fill=(250, 226, 230, 255))
    d.ellipse([200, 140, 330, 270], fill=(255, 224, 196, 255), outline=LINE, width=5)  # 娘
    d.polygon([(150, 560), (265, 270), (380, 560)], fill=(255, 255, 255, 255), outline=LINE)
    d.ellipse([420, 170, 540, 290], fill=(255, 224, 196, 255), outline=LINE, width=5)  # 母
    d.rectangle([400, 290, 560, 560], fill=(120, 110, 170, 255), outline=LINE, width=5)
    for x, y in ((90, 90), (640, 110), (620, 470)):
        d.text((x, y), "♥", font=F(GOTH, 60), fill="#e2307c", anchor="mm")
    im.save(S / "pl_photo.png")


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
    photo()
    paper("pl_hari.png", [("開館30分間限定", 64, RED, GOTH), ("第1レーンの水温を", 56, PEN, GOTH), ("少し上げています", 62, RED, GOTH),
                          ("膝のリハビリの方の", 54, PEN, GOTH), ("冷えを防ぐため", 54, PEN, GOTH), ("毎朝 手動で調整", 58, PEN, GOTH)], h=1000, title="水温アップのお知らせ")
    print("ok")
