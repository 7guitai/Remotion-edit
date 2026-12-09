"""サムネ: 動画のフレームに大きな問いを重ねる。python3 tools/make_thumb.py FRAME.png → out/thumbnail.jpg"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
im = Image.open(sys.argv[1]).convert("RGB")
d = ImageDraw.Draw(im)
F = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
def text(y, s, size, col):
    f = ImageFont.truetype(F, size)
    w = d.textlength(s, font=f)
    d.text(((1080 - w) / 2, y), s, font=f, fill=col, stroke_width=14, stroke_fill="#111")
text(170, "風船 何個で", 150, "#ffffff")
text(350, "人は浮く？", 170, "#ffd21f")
im.save(R / "out/thumbnail.jpg", quality=92)
print("ok")
