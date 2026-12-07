"""サムネイル（1080×1920）: render/full の1枚に文字を重ねる → out/metronome-thumbnail.jpg"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
FONT = sys.argv[1] if len(sys.argv) > 1 else "/home/user/_tools/fonts/NotoSansJP.ttf"
im = Image.open(R / "render/full/f0820.png").convert("RGB")
W, H = im.size
black = Image.new("RGB", (W, H))
g = Image.new("L", (1, H))
for y in range(H):
    a = 0 if y < H * 0.52 else int(220 * min(1, (y - H * 0.52) / (H * 0.24)))
    a = max(a, int(150 * max(0, 1 - y / 320)))
    g.putpixel((0, y), a)
im = Image.composite(black, im, g.resize((W, H)))
d = ImageDraw.Draw(im)


def font(size):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name("Black")
    return f


def center(text, y, f, fill, stroke=10):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


center("メトロノーム32台", 80, font(84), (255, 255, 255), 8)
big = font(130)
center("バラバラでも", 1230, big, (255, 255, 255))
center("放っておくと", 1400, big, (255, 255, 255))
center("そろう？", 1570, big, (255, 214, 0))
im.save(R / "out/metronome-thumbnail.jpg", quality=92)
print("ok")
