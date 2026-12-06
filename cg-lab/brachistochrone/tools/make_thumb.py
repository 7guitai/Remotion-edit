"""サムネイル（1080×1920）: render/full の1枚に文字を重ねる → out/brachistochrone-thumbnail.jpg"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

R = Path(__file__).resolve().parent.parent
FR = int(sys.argv[1]) if len(sys.argv) > 1 else 660
FONT = sys.argv[2] if len(sys.argv) > 2 else "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
im = Image.open(R / f"render/full/f{FR:04d}.png").convert("RGB")
W, H = im.size
d = ImageDraw.Draw(im)


def font(size):
    return ImageFont.truetype(FONT, size, index=0)


def center(text, y, f, fill):
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


center("直線 vs 曲がった坂", 130, font(82), (31, 29, 26))
center("どっちが先に着く？", 232, font(82), (198, 100, 50))
center("最速降下曲線（サイクロイド）・原理模型", 1620, font(38), (118, 111, 99))

out = R / "out" / "brachistochrone-thumbnail.jpg"
out.parent.mkdir(parents=True, exist_ok=True)
im.save(out, quality=93)
print("thumb", out)
