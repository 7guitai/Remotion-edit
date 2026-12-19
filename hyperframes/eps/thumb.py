"""thumb.py <ep> <time> <style> <line1> [line2]  style: top|bottom|red|blue|purple"""
import sys, subprocess
from PIL import Image, ImageDraw, ImageFont
ep, t, style = sys.argv[1], float(sys.argv[2]), sys.argv[3]
lines = sys.argv[4:]
F = "/home/user/hf/oso/assets/fonts/NotoSansJP-900.ttf"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", f"/home/user/hf/eps/ep{ep}_final.mp4", "-frames:v", "1", "/tmp/th.png"], check=True)
im = Image.open("/tmp/th.png").convert("RGB")
d = ImageDraw.Draw(im)
pal = {"top": ((255, 225, 77), (20, 20, 20), (192, 57, 43)), "bottom": ((255, 214, 0), (30, 30, 30), (220, 30, 40)),
       "red": ((200, 20, 30), (255, 255, 255), (255, 230, 0)), "blue": ((20, 60, 140), (255, 255, 255), (255, 214, 0)),
       "purple": ((90, 30, 120), (255, 255, 255), (255, 120, 180)), "black": ((0, 0, 0), (255, 255, 255), (255, 60, 60))}
bgc, c1, c2 = pal[style]
H = 170 * len(lines) + 60
y0 = 1920 - H if style != "top" else 300
d.rectangle([0, y0, 1080, y0 + H], fill=bgc)
y = y0 + 30
for i, ln in enumerate(lines):
    sz = min(150, int(1020 / max(1, len(ln))))
    f = ImageFont.truetype(F, sz)
    w = d.textlength(ln, font=f)
    col = c1 if i == 0 else c2
    sc = (0, 0, 0) if col == (255, 255, 255) or col[0] > 200 and col[1] > 200 else (255, 255, 255)
    d.text(((1080 - w) / 2, y + (160 - sz) / 2 - 10), ln, font=f, fill=col, stroke_width=8, stroke_fill=sc)
    y += 170
im.save(f"/home/user/hf/eps/ep{ep}_thumb.jpg", quality=90)
im.resize((360, 640)).save(f"/tmp/th_{ep}.jpg")
