"""サムネイル（1080×1920）: render/full の1枚に文字を重ねる → out/pendulum-thumbnail.jpg
  python3 tools/make_thumb.py [フレーム番号] [フォント]（フォントは apt の fonts-noto-cjk-extra）"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
FR = int(sys.argv[1]) if len(sys.argv) > 1 else 560
FONT = sys.argv[2] if len(sys.argv) > 2 else "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
im = Image.open(R / f"render/full/f{FR:04d}.png").convert("RGB")
W, H = im.size
black = Image.new("RGB", (W, H))
g = Image.new("L", (1, H))
for y in range(H):
    a = 0 if y < H * 0.55 else int(220 * min(1, (y - H * 0.55) / (H * 0.22)))
    a = max(a, int(150 * max(0, 1 - y / 320)))
    g.putpixel((0, y), a)
im = Image.composite(black, im, g.resize((W, H)))
d = ImageDraw.Draw(im)


def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def center(text, y, f, fill, stroke=10):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


center("二重振り子 3本", 80, font(84), (255, 255, 255), 8)
big = font(128)
center("0.001度だけ違う", 1260, font(112), (255, 255, 255))
center("同時に放すと", 1420, big, (255, 255, 255))
center("どうなる？", 1590, big, (255, 214, 0))
(R / "out").mkdir(exist_ok=True)
im.save(R / "out/pendulum-thumbnail.jpg", quality=92)
print("ok")
