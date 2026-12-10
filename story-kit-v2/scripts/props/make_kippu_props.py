"""昔の電車の切符（硬券）を描く → public/story/kippu.png（祖父の切符の話）

  python3 scripts/props/make_kippu_props.py
いらすとやの切符は英字「Ticket」入りで合わなかったので、PIL で描いた例。駅名「ひなた野」は架空。
"""
import glob
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
random.seed(3)
FONT = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-ExtraBold.ttf")
W, H = 900, 520
im = Image.new("RGBA", (W + 40, H + 40), (0, 0, 0, 0))
card = Image.new("RGBA", (W, H), (236, 226, 196, 255))
d = ImageDraw.Draw(card)
for y in range(0, H, 9):  # 地紋（細かい点）
    for x in range(0, W, 6):
        d.point((x + (y // 9) % 2 * 3, y), fill=(214, 200, 160, 255))
for _ in range(2500):  # 紙のむら
    x, y, c = random.randrange(W), random.randrange(H), random.randint(-14, 8)
    d.point((x, y), fill=(222 + c, 210 + c, 175 + c, 255))
d.rectangle([18, 18, W - 19, H - 19], outline=(150, 60, 50, 255), width=4)
f = lambda s: ImageFont.truetype(FONT, s)
red, ink = (170, 45, 40, 255), (55, 45, 40, 255)
d.text((W / 2, 78), "乗　車　券", font=f(58), fill=red, anchor="mm")
d.line([60, 125, W - 60, 125], fill=red, width=3)
d.text((W / 2, 235), "東 京  →  ひなた野", font=f(96), fill=ink, anchor="mm")
d.text((W / 2, 340), "片道　大人　　有効２日", font=f(46), fill=ink, anchor="mm")
d.text((W / 2, 420), "下車前途無効", font=f(34), fill=(120, 100, 80, 255), anchor="mm")
d.text((W - 70, 470), "No. 0417", font=f(28), fill=(120, 100, 80, 255), anchor="rm")
m = Image.new("L", (W, H), 0)
ImageDraw.Draw(m).rounded_rectangle([0, 0, W - 1, H - 1], radius=26, fill=255)
ImageDraw.Draw(m).ellipse([W - 130, 40, W - 96, 74], fill=0)  # パンチ穴
card.putalpha(m)
sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
s = Image.new("RGBA", (W, H), (0, 0, 0, 90))
s.putalpha(m.point(lambda v: v * 90 // 255))
sh.paste(s, (26, 30), s)
im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
im.alpha_composite(card, (20, 20))
out = ROOT / "public" / "story" / "kippu.png"
im.save(out)
print(out)
