"""サムネイル（1080×1920）: render/full の1枚に文字を重ねる → out/chaos100-thumbnail.jpg
  python3 tools/make_thumb.py [フレーム番号]"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
FR = int(sys.argv[1]) if len(sys.argv) > 1 else 860
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
im = Image.open(R / f"render/full/f{FR:04d}.png").convert("RGB")
W, H = im.size
black = Image.new("RGB", (W, H))
g = Image.new("L", (1, H))
for y in range(H):
    a = int(200 * max(0, 1 - y / 620))
    a = max(a, 0 if y < H * 0.72 else int(210 * min(1, (y - H * 0.72) / (H * 0.12))))
    g.putpixel((0, y), a)
im = Image.composite(black, im, g.resize((W, H)))
d = ImageDraw.Draw(im)


def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def center(text, y, f, fill, stroke=10):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


center("二重振り子100本", 110, font(104), (255, 255, 255))
center("違いは0.0001度", 260, font(132), (255, 255, 255))
center("何秒でバラける？", 430, font(128), (255, 214, 0))
(R / "out").mkdir(exist_ok=True)
im.save(R / "out/chaos100-thumbnail.jpg", quality=92)
print("ok")
