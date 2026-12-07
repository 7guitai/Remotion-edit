"""サムネイル: 動画の1フレームに英語の短い文字を載せる。python3 tools/make_thumb.py [frame]"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R = Path(__file__).resolve().parent.parent
f = int(sys.argv[1]) if len(sys.argv) > 1 else 145
tmp = R / "out" / "_thumb.png"
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(R / "out/pendwave-short.mp4"), "-vf", f"select=eq(n\\,{f - 1})", "-frames:v", "1", str(tmp)], check=True)
im = Image.open(tmp).convert("RGB")
d = ImageDraw.Draw(im)
font = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 120)
for i, (txt, col) in enumerate([("15 pendulums", (255, 255, 255)), ("1 perfect loop", (255, 214, 0))]):
    w = d.textlength(txt, font=font)
    d.text(((im.width - w) / 2, 150 + i * 150), txt, font=font, fill=col, stroke_width=10, stroke_fill=(0, 0, 0))
im.save(R / "out" / "pendwave-thumbnail.jpg", quality=92)
tmp.unlink()
print("ok")
