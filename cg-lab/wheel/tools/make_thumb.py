"""サムネイル（1080×1920）: render/full の1枚に文字を重ねる → out/wheel-thumbnail.jpg
  python3 tools/make_thumb.py [フレーム番号] [フォント]
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).resolve().parent.parent
FR = int(sys.argv[1]) if len(sys.argv) > 1 else 160
FONT = sys.argv[2] if len(sys.argv) > 2 else "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
im = Image.open(R / f"render/full/f{FR:04d}.png").convert("RGB")
W, H = im.size
d = ImageDraw.Draw(im)


def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def center(text, y, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


center("大小の車輪、", 130, font(86), (31, 29, 26))
center("1回転で同じ距離？", 235, font(86), (30, 91, 142))
center("アリストテレスの車輪・原理模型", 1620, font(40), (118, 111, 99))

out = R / "out" / "wheel-thumbnail.jpg"
out.parent.mkdir(parents=True, exist_ok=True)
im.save(out, quality=93)
print("thumb", out)
