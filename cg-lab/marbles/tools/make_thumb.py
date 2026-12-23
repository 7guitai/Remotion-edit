"""サムネ: Blender のフレームに大きな問い。python3 tools/make_thumb.py render/full/f0600.png → out/thumbnail.jpg"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
im = Image.open(sys.argv[1]).convert("RGB").resize((1080, 1920), Image.LANCZOS)
d = ImageDraw.Draw(im)
F = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
def text(y, s, size, col):
    f = ImageFont.truetype(F, size); w = d.textlength(s, font=f)
    d.text(((1080 - w) / 2, y), s, font=f, fill=col, stroke_width=14, stroke_fill="#111")
text(150, "ビー玉が毎秒2倍", 112, "#ffffff")
text(310, "何秒であふれる？", 118, "#ffd21f")
(R / "out").mkdir(exist_ok=True)
im.save(R / "out/thumbnail.jpg", quality=92)
print("ok")
