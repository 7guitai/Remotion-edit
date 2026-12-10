"""「母の遠回り」の小道具：絵馬（アップ・並んだ絵馬）、遠回りの地図、合格発表の掲示板を描く。

絵馬の元絵はいらすとや「無地の絵馬のイラスト」（public/story/src_ema/ema_muji.png）。字は Yuji Syuku で手書き風に。
python3 scripts/props/make_ema_props.py → public/story/ema_close.png, ema_rack.png, route_map.png, goukaku_board.png
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public" / "story"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
BOLD = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-ExtraBold.ttf")
INK = (48, 34, 26, 255)
EMA = Image.open(OUT / "src_ema" / "ema_muji.png").convert("RGBA")  # 795×802、板は y≈255〜780


def hand_text(img, lines, box, size, rnd, fill=INK):
    """box（x0,y0,x1,y1）の中に行を中央寄せで、少しずつ傾け・ずらして書く"""
    x0, y0, x1, y1 = box
    f = ImageFont.truetype(HAND, size)
    lh = size * 1.25
    top = y0 + ((y1 - y0) - lh * len(lines)) / 2
    for k, line in enumerate(lines):
        w = f.getlength(line)
        layer = Image.new("RGBA", (int(w + size), int(size * 1.6)), (0, 0, 0, 0))
        ImageDraw.Draw(layer).text((size / 2, size * 0.2), line, font=f, fill=fill)
        layer = layer.rotate(rnd.uniform(-2.5, 2.5), resample=Image.BICUBIC, expand=True)
        cx = (x0 + x1) / 2 + rnd.uniform(-6, 6)
        img.alpha_composite(layer, (int(cx - layer.width / 2), int(top + lh * k + rnd.uniform(-3, 3))))


def ema_close():
    rnd = random.Random(3)
    img = EMA.copy()
    hand_text(img, ["娘が", "春に笑って", "いられますように"], (70, 360, 725, 680), 72, rnd)
    f = ImageFont.truetype(HAND, 50)
    ImageDraw.Draw(img).text((615, 690), "母", font=f, fill=INK)
    img.save(OUT / "ema_close.png")
    print("wrote ema_close.png", img.size)


def small_ema(rnd, scale):
    e = EMA.copy()
    lines = rnd.choice([["娘が", "春に笑って", "いられますように"], ["娘が", "風邪を", "ひきませんように"], ["娘が", "ぐっすり", "眠れますように"], ["娘が", "あきらめ", "ませんように"]])
    hand_text(e, lines, (70, 360, 725, 700), 72, rnd)
    w = int(e.width * scale)
    return e.resize((w, int(e.height * scale)), Image.LANCZOS)


def ema_rack():
    rnd = random.Random(12)
    W, H = 1100, 900
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    wood, dark = (150, 100, 60, 255), (95, 60, 35, 255)
    # 柱と屋根
    for x in (40, W - 80):
        d.rectangle((x, 60, x + 40, H - 10), fill=wood, outline=dark, width=6)
    d.polygon([(0, 70), (W, 70), (W - 40, 10), (40, 10)], fill=(70, 70, 80, 255), outline=(40, 40, 50, 255))
    rows = [110, 360, 610]
    for y in rows:
        d.rectangle((40, y, W - 40, y + 22), fill=wood, outline=dark, width=5)
    # 絵馬を横木に掛ける（ひもの結び目が横木の高さに来るように）
    for y in rows:
        x = 90
        while x < W - 150:
            e = small_ema(rnd, rnd.uniform(0.23, 0.25)).rotate(rnd.uniform(-6, 6), resample=Image.BICUBIC, expand=True)
            img.alpha_composite(e, (int(x), int(y - 4)))
            x += e.width * rnd.uniform(0.8, 0.88)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(img.getchannel("A").point(lambda a: min(a, 70)))
    out = Image.new("RGBA", (W + 20, H + 20), (0, 0, 0, 0))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (14, 14))
    out.alpha_composite(img, (0, 0))
    out.save(OUT / "ema_rack.png")
    print("wrote ema_rack.png", out.size)


def route_map():
    W, H = 900, 1000
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((10, 10, W - 10, H - 10), 40, fill=(250, 244, 228, 255), outline=(120, 100, 80, 255), width=8)
    # 区画（薄い緑と灰色）
    rnd = random.Random(5)
    for gx in range(60, W - 100, 170):
        for gy in range(60, H - 100, 170):
            c = rnd.choice([(222, 234, 208, 255), (232, 228, 218, 255), (226, 232, 214, 255)])
            d.rounded_rectangle((gx, gy, gx + 140, gy + 140), 18, fill=c)
    road = (190, 186, 178, 255)
    juku, home = (230, 230), (670, 800)
    # 近道（まっすぐ）
    d.line([juku, home], fill=road, width=26)
    # 遠回り（右上を回る）
    longway = [juku, (670, 230), (790, 230), (790, 520), (670, 520), home]
    d.line(longway, fill=road, width=26, joint="curve")
    # 遠回りの道を赤い点線で
    def dashed(pts):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = int(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 // 40)
            for i in range(n):
                t0, t1 = i / n, (i + 0.55) / n
                d.line([(ax + (bx - ax) * t0, ay + (by - ay) * t0), (ax + (bx - ax) * t1, ay + (by - ay) * t1)], fill=(220, 60, 60, 255), width=12)
    dashed(longway)
    # 鳥居
    t = Image.open(OUT / "torii.png").convert("RGBA")
    t = t.resize((150, int(150 * t.height / t.width)), Image.LANCZOS)
    img.alpha_composite(t, (800 - 75 - 10, 330))
    f = ImageFont.truetype(BOLD, 56)

    def pin(xy, label, color):
        x, y = xy
        d.ellipse((x - 50, y - 50, x + 50, y + 50), fill=color, outline=(255, 255, 255, 255), width=8)
        w = f.getlength(label)
        d.text((x - w / 2, y - 38), label, font=f, fill=(255, 255, 255, 255))

    pin(juku, "塾", (70, 120, 200, 255))
    pin(home, "家", (230, 120, 50, 255))
    img.save(OUT / "route_map.png")
    print("wrote route_map.png", img.size)


def goukaku_board():
    W, H = 1000, 900
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 脚
    for x in (150, W - 190):
        d.rectangle((x, 700, x + 40, H), fill=(120, 120, 128, 255), outline=(70, 70, 76, 255), width=5)
    d.rectangle((20, 20, W - 20, 760), fill=(255, 255, 255, 255), outline=(60, 60, 70, 255), width=10)
    f1 = ImageFont.truetype(BOLD, 64)
    title = "合格者受験番号"
    d.text(((W - f1.getlength(title)) / 2, 50), title, font=f1, fill=(40, 40, 50, 255))
    d.line((60, 140, W - 60, 140), fill=(60, 60, 70, 255), width=5)
    f2 = ImageFont.truetype(BOLD, 52)
    nums = [1103, 1104, 1107, 1108, 1111, 1112, 1115, 1118, 1119, 1121, 1124, 1126, 1127, 1130, 1131, 1133, 1136, 1138, 1139, 1142]
    for k, n in enumerate(nums):
        x = 95 + (k % 5) * 170
        y = 180 + (k // 5) * 135
        d.text((x, y), str(n), font=f2, fill=(40, 40, 50, 255))
        if n == 1124:
            d.ellipse((x - 26, y - 14, x + 150, y + 78), outline=(225, 50, 50, 255), width=9)
    img.save(OUT / "goukaku_board.png")
    print("wrote goukaku_board.png", img.size)


if __name__ == "__main__":
    ema_close()
    ema_rack()
    route_map()
    goukaku_board()
