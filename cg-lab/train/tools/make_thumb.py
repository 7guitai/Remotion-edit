"""サムネ: Blender のフレームに大きな問い。python3 tools/make_thumb.py render/full/f0560.png → out/thumbnail.jpg"""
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
text(150, "30トンの電車", 140, "#ffffff")
text(320, "何人で動く？", 160, "#ffd21f")
im.save(R / "out/thumbnail.jpg", quality=92)
print("ok")
