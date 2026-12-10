"""「祖父と駅前のバス停」（basutei-sofu-story-short）の小道具を描く。

祖父が運転していたころのバスの古い写真（人は写さない）。元絵はいらすとや「路線バス」。
  python3 scripts/props/make_bus_props.py
出力（public/story/）：
  bus_photo.png … セピアの古い写真（白いフチ・角の傷み・影）。路線バスと道と空
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

S = Path(__file__).resolve().parents[2] / "public" / "story"


def sepia(im: Image.Image) -> Image.Image:
    g = ImageOps.grayscale(im.convert("RGB"))
    return ImageOps.colorize(g, black=(58, 40, 24), white=(246, 226, 190), mid=(170, 130, 88))


def bus_photo() -> None:
    PW, PH = 900, 640
    scene = Image.new("RGBA", (PW, PH), (180, 210, 235, 255))
    d = ImageDraw.Draw(scene)
    # 空のグラデーション
    for y in range(PH):
        t = y / PH
        d.line([(0, y), (PW, y)], fill=(int(170 + 50 * t), int(205 + 30 * t), int(235 + 10 * t), 255))
    # 遠くの山並みと家並み
    d.polygon([(0, 360), (160, 290), (330, 340), (520, 270), (720, 330), (900, 300), (900, 420), (0, 420)], fill=(150, 175, 150, 255))
    rnd = random.Random(3)
    x = 0
    while x < PW:
        w = rnd.randint(60, 120)
        h = rnd.randint(50, 110)
        d.rectangle([x, 420 - h, x + w - 6, 430], fill=(rnd.randint(200, 230), rnd.randint(190, 215), rnd.randint(170, 200), 255))
        d.polygon([(x - 6, 420 - h), (x + w / 2 - 3, 420 - h - 30), (x + w, 420 - h)], fill=(120, 100, 90, 255))
        x += w
    # 道路
    d.rectangle([0, 430, PW, PH], fill=(150, 150, 150, 255))
    d.rectangle([0, 430, PW, 448], fill=(200, 200, 195, 255))
    for k in range(6):
        d.rectangle([40 + k * 170, 560, 130 + k * 170, 572], fill=(235, 235, 230, 255))
    # バス
    bus = Image.open(S / "src_bus" / "car_bus.png").convert("RGBA")
    bw = 640
    bus = bus.resize((bw, int(bus.height * bw / bus.width)), Image.LANCZOS)
    shadow = Image.new("RGBA", scene.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([150, 560, 760, 610], fill=(0, 0, 0, 90))
    scene = Image.alpha_composite(scene, shadow.filter(ImageFilter.GaussianBlur(8)))
    scene.alpha_composite(bus, (130, 590 - bus.height))

    photo = sepia(scene).convert("RGBA")
    # 色あせ：少しぼかしてコントラストを落とす＋ざらつき
    photo = photo.filter(ImageFilter.GaussianBlur(0.8))
    fade = Image.new("RGBA", photo.size, (240, 222, 190, 60))
    photo = Image.alpha_composite(photo, fade)
    noise = Image.effect_noise(photo.size, 18).convert("L")
    photo = Image.composite(photo, Image.new("RGBA", photo.size, (90, 70, 50, 255)), noise.point(lambda v: 255 if v > 30 else 235))
    # 周辺減光
    vig = Image.new("L", photo.size, 0)
    ImageDraw.Draw(vig).ellipse([-120, -100, PW + 120, PH + 100], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(70))
    dark = Image.new("RGBA", photo.size, (70, 50, 30, 255))
    photo = Image.composite(photo, dark, vig.point(lambda v: 150 + v * 105 // 255))

    # 白いフチ（少し黄ばみ）
    B = 44
    card = Image.new("RGBA", (PW + 2 * B, PH + 2 * B + 30), (244, 236, 214, 255))
    card.paste(photo, (B, B))
    cd = ImageDraw.Draw(card)
    # 角の傷み（白い折れ目）
    cd.line([(B + PW - 90, B), (B + PW, B + 70)], fill=(250, 246, 236, 255), width=5)
    cd.line([(B, B + PH - 60), (B + 70, B + PH)], fill=(250, 246, 236, 210), width=4)
    # 影つきで透明の台に置く
    W, H = card.width + 60, card.height + 60
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([34, 38, 34 + card.width, 38 + card.height], fill=(0, 0, 0, 110))
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(12)))
    out.alpha_composite(card, (24, 22))
    out.save(S / "bus_photo.png")
    print("bus_photo.png", out.size)


if __name__ == "__main__":
    bus_photo()
