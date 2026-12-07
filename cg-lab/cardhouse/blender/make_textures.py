"""トランプの表（52枚を 13×4 に並べたアトラス）と裏の画像を作る（オリジナルのデザイン）。

  python blender/make_textures.py   → data/tex/faces.png, data/tex/back.png

マークは多角形で描くのでフォントに依存しない（数字・文字だけフォントを使う）。
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "tex"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 512, 717                     # 63.5 × 88.9 mm
SS = 2                              # 2倍で描いて縮小（なめらかに）
RED = (196, 22, 38)
BLACK = (22, 22, 26)
PAPER = (248, 246, 240)
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
SUITS = ["spade", "heart", "diamond", "club"]


def font(size, bold=True):
    for p in ("/System/Library/Fonts/Supplemental/Georgia Bold.ttf", "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
              "/Library/Fonts/Georgia Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def suit_shape(d, kind, cx, cy, s, col, flip=False):
    """中心 (cx, cy)、大きさ s（高さ）のマーク"""
    f = -1 if flip else 1
    if kind == "diamond":
        d.polygon([(cx, cy - s / 2 * f), (cx + s * 0.38, cy), (cx, cy + s / 2 * f), (cx - s * 0.38, cy)], fill=col)
        return
    if kind in ("heart", "spade"):
        hf = f if kind == "heart" else -f
        r = s * 0.27
        y0 = cy - s * 0.18 * hf
        for sx in (-1, 1):
            d.ellipse([cx + sx * r * 0.95 - r, y0 - r, cx + sx * r * 0.95 + r, y0 + r], fill=col)
        pts = []
        for k in range(41):
            a = k / 40
            x = cx + (-1 + 2 * a) * r * 1.92
            # 下に向かって細くなる曲線
            pts.append((x, y0 + 0.15 * r * hf))
        pts.append((cx, cy + s * 0.5 * hf))
        d.polygon(pts, fill=col)
        if kind == "spade":
            d.polygon([(cx, cy + s * 0.05 * f), (cx + s * 0.17, cy + s * 0.5 * f), (cx - s * 0.17, cy + s * 0.5 * f)], fill=col)
        return
    if kind == "club":
        r = s * 0.21
        for (dx, dy) in ((0, -0.24), (-0.24, 0.06), (0.24, 0.06)):
            x, y = cx + dx * s, cy + dy * s * f
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        d.ellipse([cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6], fill=col)
        d.polygon([(cx, cy), (cx + s * 0.16, cy + s * 0.5 * f), (cx - s * 0.16, cy + s * 0.5 * f)], fill=col)


# 数字のカードのマークの並び（列 x: -1/0/1, 行 y: 0..1）
PIPS = {
    1: [(0, .5)], 2: [(0, 0), (0, 1)], 3: [(0, 0), (0, .5), (0, 1)],
    4: [(-1, 0), (1, 0), (-1, 1), (1, 1)], 5: [(-1, 0), (1, 0), (0, .5), (-1, 1), (1, 1)],
    6: [(-1, 0), (1, 0), (-1, .5), (1, .5), (-1, 1), (1, 1)],
    7: [(-1, 0), (1, 0), (0, .25), (-1, .5), (1, .5), (-1, 1), (1, 1)],
    8: [(-1, 0), (1, 0), (0, .25), (-1, .5), (1, .5), (0, .75), (-1, 1), (1, 1)],
    9: [(-1, 0), (1, 0), (-1, 1 / 3), (1, 1 / 3), (0, .5), (-1, 2 / 3), (1, 2 / 3), (-1, 1), (1, 1)],
    10: [(-1, 0), (1, 0), (0, 1 / 6), (-1, 1 / 3), (1, 1 / 3), (-1, 2 / 3), (1, 2 / 3), (0, 5 / 6), (-1, 1), (1, 1)],
}


def face(rank, suit):
    w, h = W * SS, H * SS
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    col = RED if suit in ("heart", "diamond") else BLACK
    # 角の数字とマーク（左上と、180°回して右下）
    corner = Image.new("RGBA", (int(w * 0.2), int(h * 0.22)), (0, 0, 0, 0))
    cd = ImageDraw.Draw(corner)
    f = font(int(h * 0.085))
    tw = cd.textlength(rank, font=f)
    cd.text((corner.width / 2 - tw / 2, 0), rank, font=f, fill=col)
    suit_shape(cd, suit, corner.width / 2, h * 0.14, h * 0.06, col)
    im.paste(corner, (int(w * 0.025), int(h * 0.03)), corner)
    rc = corner.rotate(180)
    im.paste(rc, (int(w - w * 0.025 - corner.width), int(h - h * 0.03 - corner.height)), rc)
    i = RANKS.index(rank) + 1
    if i <= 10:
        x0, x1 = w * 0.30, w * 0.70
        y0, y1 = h * 0.18, h * 0.82
        size = h * (0.30 if i == 1 else 0.125)
        for (px, py) in PIPS[i]:
            x = (x0 + x1) / 2 + px * (x1 - x0) / 2
            y = y0 + py * (y1 - y0)
            suit_shape(d, suit, x, y, size, col, flip=(py > 0.5 and i > 1))
    else:
        # 絵札: 枠の中に大きな文字と、上下対称の飾り
        bx0, by0, bx1, by1 = w * 0.17, h * 0.13, w * 0.83, h * 0.87
        d.rectangle([bx0, by0, bx1, by1], outline=col, width=int(w * 0.008))
        d.rectangle([bx0 + w * 0.02, by0 + w * 0.02, bx1 - w * 0.02, by1 - w * 0.02], outline=(200, 160, 60), width=int(w * 0.006))
        half = Image.new("RGBA", (int(bx1 - bx0), int((by1 - by0) / 2)), (0, 0, 0, 0))
        hd = ImageDraw.Draw(half)
        fb = font(int(h * 0.26))
        tw = hd.textlength(rank, font=fb)
        hd.text((half.width / 2 - tw / 2, half.height * 0.12), rank, font=fb, fill=col)
        suit_shape(hd, suit, half.width * 0.22, half.height * 0.28, h * 0.07, col)
        for k in range(7):
            x = half.width * (0.15 + 0.7 * k / 6)
            hd.ellipse([x - 6, half.height - 18, x + 6, half.height - 6], fill=(200, 160, 60))
        im.paste(half, (int(bx0), int(by0)), half)
        hr = half.rotate(180)
        im.paste(hr, (int(bx0), int(by0 + half.height)), hr)
    return im.resize((W, H), Image.LANCZOS)


def back():
    w, h = W * SS, H * SS
    im = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(im)
    m = int(w * 0.055)
    navy = (28, 44, 96)
    d.rectangle([m, m, w - m, h - m], fill=navy)
    # 斜めの格子と小さな星
    step = w * 0.06
    for k in range(-40, 60):
        x = m + k * step
        d.line([(x, m), (x + (h - 2 * m), h - m)], fill=(70, 92, 150), width=3)
        d.line([(x, h - m), (x + (h - 2 * m), m)], fill=(70, 92, 150), width=3)
    im2 = Image.new("RGB", (w, h), PAPER)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rectangle([m, m, w - m, h - m], fill=255)
    im = Image.composite(im, im2, mask)
    d = ImageDraw.Draw(im)
    d.rectangle([m + 10, m + 10, w - m - 10, h - m - 10], outline=(220, 200, 140), width=6)
    cx, cy = w / 2, h / 2
    for r, c in ((w * 0.2, (220, 200, 140)), (w * 0.185, navy), (w * 0.15, (220, 200, 140)), (w * 0.14, navy)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    for k in range(4):
        a = k * math.pi / 2
        suit_shape(d, SUITS[k], cx + math.cos(a) * w * 0.075, cy + math.sin(a) * w * 0.075, w * 0.07, (220, 200, 140))
    return im.resize((W, H), Image.LANCZOS)


atlas = Image.new("RGB", (W * 13, H * 4), PAPER)
for r, s in enumerate(SUITS):
    for c, rk in enumerate(RANKS):
        atlas.paste(face(rk, s), (c * W, r * H))
atlas.save(OUT / "faces.png", optimize=True)
back().save(OUT / "back.png", optimize=True)
prev = Image.new("RGB", (W * 4, H), (0, 0, 0))
for k, (rk, s) in enumerate((("A", "spade"), ("7", "heart"), ("Q", "diamond"), ("10", "club"))):
    prev.paste(face(rk, s), (k * W, 0))
prev = prev.resize((W * 2, H // 2))
prev.save(OUT / "preview.jpg")
back().resize((W // 2, H // 2)).save(OUT / "back_preview.jpg")
print("ok", atlas.size)
