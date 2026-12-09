"""サムネイル（1080×1920）: render/full の1枚に文字を重ねる → out/blackhole-thumbnail.jpg"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).resolve().parent.parent
FR = int(sys.argv[1]) if len(sys.argv) > 1 else 1020
FONT = sys.argv[2] if len(sys.argv) > 2 else "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
im = Image.open(R / f"render/full/f{FR:04d}.png").convert("RGB")
W, H = im.size
d = ImageDraw.Draw(im)


def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def center(text, y, f, fill, stroke=10):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))


center("ブラックホールの大きさ、", 130, font(78), (255, 255, 255), 8)
center("知らないほうがよかった。", 232, font(78), (255, 196, 72), 8)
center("TON 618（太陽系の40倍以上）", 1620, font(40), (200, 210, 230), 6)

out = R / "out" / "blackhole-thumbnail.jpg"
out.parent.mkdir(parents=True, exist_ok=True)
im.save(out, quality=93)
print("thumb", out)
