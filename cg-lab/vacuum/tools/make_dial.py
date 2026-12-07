"""真空計の文字盤（0 〜 -0.1 MPa、270° の目盛り）を data/dial.png に描く（512×512、円の外は透明）。
  python3 tools/make_dial.py
針の角度: 0 MPa が上から -135°、-0.1 MPa が +135°（時計回り）。"""
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).resolve().parent.parent
S = 1024
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)
c = S / 2
d.ellipse([8, 8, S - 8, S - 8], fill=(246, 245, 240, 255))
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"


def pt(r, deg):
    a = math.radians(deg)
    return c + r * math.sin(a), c - r * math.cos(a)


# 赤い帯（-0.08 〜 -0.1: 「ほぼ真空」）
for k in range(200):
    deg = -135 + 270 * (0.8 + 0.2 * k / 199)
    x0, y0 = pt(392, deg)
    x1, y1 = pt(430, deg)
    d.line([x0, y0, x1, y1], fill=(200, 30, 25, 255), width=6)
for i in range(51):
    deg = -135 + 270 * i / 50
    big = i % 10 == 0
    mid = i % 5 == 0
    r0 = 360 if big else (380 if mid else 395)
    d.line([*pt(r0, deg), *pt(440, deg)], fill=(20, 20, 22, 255), width=10 if big else (6 if mid else 4))
f = ImageFont.truetype(FONT, 74, index=0)
for i in range(6):
    deg = -135 + 270 * i / 5
    s = "0" if i == 0 else f"-{i * 0.02:.2f}".replace("0.", ".", 1) if False else ("0" if i == 0 else f"-0.{i * 2:02d}"[:5])
    s = {0: "0", 1: "-.02", 2: "-.04", 3: "-.06", 4: "-.08", 5: "-.1"}[i]
    x, y = pt(282, deg)
    w = d.textlength(s, font=f)
    d.text((x - w / 2, y - 48), s, font=f, fill=(20, 20, 22, 255))
f2 = ImageFont.truetype(FONT, 64, index=0)
for s, y in (("MPa", 640), ("VACUUM", 720)):
    w = d.textlength(s, font=f2)
    d.text((c - w / 2, y), s, font=f2, fill=(60, 60, 64, 255))
d.ellipse([8, 8, S - 8, S - 8], outline=(30, 30, 32, 255), width=10)
im = im.resize((512, 512), Image.LANCZOS)
(R / "data").mkdir(exist_ok=True)
im.save(R / "data" / "dial.png")
print("ok")
