"""「予約できない客」の背景（縦 1080x1920）を PIL で描く（Gemini の背景が受け取れないときの代わり）。

  .venv/bin/python scripts/props/make_biyo_bg.py

  biyo_bg1.jpg … 美容室の店内（大きな鏡・美容椅子・棚・ペンダントライト・植物）
  biyo_bg2.jpg … 受付（木のカウンター・花瓶・壁の時計 11:30・棚）
いらすとやの小物：src_kabin.png（花瓶）、src_pendant.png（ペンダントライト）、src_plant.png（ビカクシダ）
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
W, H = 1080, 1920
LINE = (92, 70, 54)


def paste(im, src, cx, top, w):
    p = Image.open(S / src).convert("RGBA")
    p = p.resize((w, int(p.height * w / p.width)), Image.LANCZOS)
    im.alpha_composite(p, (int(cx - w / 2), int(top)))


def room(floor_y):
    im = Image.new("RGBA", (W, H), (246, 238, 226, 255))
    d = ImageDraw.Draw(im)
    for x in range(0, W, 90):  # 壁のうすいストライプ
        d.rectangle([x, 0, x + 44, floor_y], fill=(241, 231, 216, 255))
    d.rectangle([0, floor_y - 26, W, floor_y], fill=(214, 196, 172, 255))  # 幅木
    d.line([(0, floor_y - 26), (W, floor_y - 26)], fill=LINE, width=4)
    d.rectangle([0, floor_y, W, H], fill=(205, 160, 112, 255))  # 木の床（遠近）
    vx = W / 2
    for i in range(-10, 11):
        x = vx + i * 160
        d.line([(vx + i * 40, floor_y), (x, H)], fill=(184, 140, 95, 255), width=4)
    y, step = floor_y, 30
    while y < H:
        d.line([(0, y), (W, y)], fill=(190, 146, 100, 255), width=3)
        y += step
        step = int(step * 1.25)
    return im, d


def mirror(im, d, x0, y0, x1, y1):
    d.rounded_rectangle([x0 - 22, y0 - 22, x1 + 22, y1 + 22], 60, fill=(160, 112, 72, 255), outline=LINE, width=6)
    g = Image.new("RGBA", (x1 - x0, y1 - y0))
    gd = ImageDraw.Draw(g)
    for yy in range(y1 - y0):
        t = yy / (y1 - y0)
        gd.line([(0, yy), (x1 - x0, yy)], fill=(int(208 + 20 * t), int(228 + 10 * t), int(238 + 6 * t), 255))
    for k in (0.18, 0.32):  # 鏡の光
        off = int((x1 - x0) * k)
        gd.polygon([(off, 0), (off + 70, 0), (off - 200, y1 - y0), (off - 270, y1 - y0)], fill=(250, 252, 255, 150))
    m = Image.new("L", g.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, g.width - 1, g.height - 1], 44, fill=255)
    im.paste(g, (x0, y0), m)
    d.rounded_rectangle([x0, y0, x1, y1], 44, outline=LINE, width=5)


def chair(d, cx, floor):
    d.rectangle([cx - 14, floor - 240, cx + 14, floor - 40], fill=(170, 176, 184, 255), outline=LINE, width=4)  # 柱
    d.ellipse([cx - 150, floor - 60, cx + 150, floor + 10], fill=(150, 156, 164, 255), outline=LINE, width=5)  # 台
    d.rounded_rectangle([cx - 170, floor - 560, cx + 170, floor - 300], 60, fill=(68, 56, 52, 255), outline=LINE, width=6)  # 背
    d.rounded_rectangle([cx - 200, floor - 330, cx + 200, floor - 230], 40, fill=(80, 66, 60, 255), outline=LINE, width=6)  # 座面
    for s in (-1, 1):  # ひじかけ
        d.rounded_rectangle([cx + s * 200 - 40, floor - 420, cx + s * 200 + 40, floor - 300], 24, fill=(80, 66, 60, 255),
                            outline=LINE, width=5)
    d.rounded_rectangle([cx - 110, floor - 640, cx + 110, floor - 560], 30, fill=(68, 56, 52, 255), outline=LINE, width=5)  # ヘッドレスト


def shelf(d, x0, y, x1, colors):
    d.rectangle([x0, y, x1, y + 22], fill=(160, 112, 72, 255), outline=LINE, width=4)
    n = len(colors)
    for i, c in enumerate(colors):
        bx = x0 + 20 + i * (x1 - x0 - 40) // n
        bw = (x1 - x0 - 40) // n - 16
        bh = 70 + (i * 37) % 50
        d.rounded_rectangle([bx, y - bh, bx + bw, y], 12, fill=c, outline=LINE, width=4)
        d.rectangle([bx + bw // 3, y - bh - 22, bx + bw * 2 // 3, y - bh], fill=(240, 240, 240, 255), outline=LINE, width=3)


def bg1():
    im, d = room(1260)
    paste(im, "src_pendant.png", 270, -60, 300)
    paste(im, "src_pendant.png", 810, -60, 300)
    mirror(im, d, 250, 300, 830, 1130)
    chair(d, 540, 1520)
    shelf(d, 40, 760, 210, [(232, 140, 160, 255), (150, 200, 220, 255)])
    shelf(d, 870, 760, 1040, [(240, 210, 120, 255), (170, 210, 160, 255)])
    shelf(d, 40, 1000, 210, [(200, 170, 230, 255), (240, 170, 120, 255)])
    shelf(d, 870, 1000, 1040, [(150, 200, 220, 255), (232, 140, 160, 255)])
    paste(im, "src_plant.png", 960, 1120, 220)
    im.convert("RGB").save(S / "biyo_bg1.jpg", quality=92)


def clock(d, cx, cy, r, hh, mm):
    d.ellipse([cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14], fill=(160, 112, 72, 255), outline=LINE, width=5)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 253, 246, 255), outline=LINE, width=4)
    for k in range(12):
        a = math.radians(k * 30)
        d.line([(cx + (r - 26) * math.sin(a), cy - (r - 26) * math.cos(a)), (cx + (r - 8) * math.sin(a), cy - (r - 8) * math.cos(a))],
               fill=LINE, width=6 if k % 3 == 0 else 3)
    am = math.radians(mm * 6)
    ah = math.radians((hh % 12) * 30 + mm * 0.5)
    d.line([(cx, cy), (cx + r * 0.5 * math.sin(ah), cy - r * 0.5 * math.cos(ah))], fill=(40, 40, 40, 255), width=12)
    d.line([(cx, cy), (cx + r * 0.8 * math.sin(am), cy - r * 0.8 * math.cos(am))], fill=(40, 40, 40, 255), width=7)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(210, 60, 50, 255))


def bg2():
    im, d = room(1380)
    paste(im, "src_pendant.png", 540, -80, 320)
    clock(d, 820, 470, 120, 11, 30)
    for y, cols in ((760, [(232, 140, 160, 255), (150, 200, 220, 255), (240, 210, 120, 255), (170, 210, 160, 255)]),
                    (980, [(200, 170, 230, 255), (240, 170, 120, 255), (150, 200, 220, 255), (232, 140, 160, 255)])):
        shelf(d, 80, y, 560, cols)
    paste(im, "src_plant.png", 940, 760, 200)
    # カウンター
    d.rectangle([0, 1180, W, 1240], fill=(226, 196, 150, 255), outline=LINE, width=6)  # 天板
    d.rectangle([20, 1240, W - 20, 1700], fill=(170, 120, 78, 255), outline=LINE, width=6)
    for x in range(20, W - 20, 130):
        d.line([(x, 1250), (x, 1690)], fill=(150, 104, 66, 255), width=4)
    paste(im, "src_kabin.png", 880, 900, 230)
    book = Image.open(S / "biyo_book_plain.png").convert("RGBA")
    book = book.resize((420, int(book.height * 420 / book.width)))
    book = book.transform(book.size, Image.AFFINE, (1, 0.25, -70, 0, 1, 0), Image.BICUBIC)  # 少し寝かせる
    book = book.resize((book.width, int(book.height * 0.45)))
    im.alpha_composite(book, (180, 1210 - book.height + 20))
    im.convert("RGB").save(S / "biyo_bg2.jpg", quality=92)


def clock_prop():
    im = Image.new("RGBA", (840, 840), (0, 0, 0, 0))
    clock(ImageDraw.Draw(im), 420, 420, 390, 11, 30)
    im.save(S / "biyo_clock.png")


if __name__ == "__main__":
    clock_prop()
    bg1()
    bg2()
    print("ok")
