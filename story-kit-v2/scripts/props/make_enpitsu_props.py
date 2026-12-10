"""「父が夜中に削っていた鉛筆」（yoru-enpitsu-story-short）の小道具を描く。

いらすとやに「ナイフで削った鉛筆」「小刀」がないので、コードで描く。
  python3 scripts/props/make_enpitsu_props.py
出力（public/story/）：
  enpitsu_knife.png  … 新聞紙の上の削りかす・ナイフで削った鉛筆3本・折りたたみナイフ
  enpitsu_row.png    … ナイフで削った鉛筆が5本、きれいに並んだところ
  enpitsu_chibi.png  … 短くなった（ちびた）鉛筆1本
  bg_kitchen_yoru.jpg … bg_kitchen.png を夜にして、テーブルの上だけ明かり
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = Path(__file__).resolve().parents[2] / "public" / "story"
LINE = (70, 60, 50, 255)
GREEN = (76, 140, 70, 255)
GREEN_D = (52, 104, 50, 255)
WOOD = (238, 200, 150, 255)
WOOD_D = (214, 170, 118, 255)
LEAD = (60, 60, 64, 255)


def pencil(length: int, width: int = 64, seed: int = 0) -> Image.Image:
    """横向き（右に芯）。ナイフで削ったので木の面がでこぼこ。"""
    rnd = random.Random(seed)
    tip = int(width * 2.4)
    W, H = length + 20, width + 20
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y0, y1 = 10, 10 + width
    body_end = 10 + length - tip
    # 軸（六角形の面を3本の帯で）
    d.rounded_rectangle([10, y0, body_end + 8, y1], 8, fill=GREEN, outline=LINE, width=5)
    d.rectangle([14, y0 + width // 3, body_end + 4, y0 + 2 * width // 3], fill=GREEN_D)
    d.rounded_rectangle([10, y0, body_end + 8, y1], 8, outline=LINE, width=5)
    # 削った木の部分：不ぞろいな面
    cy = (y0 + y1) / 2
    tx = 10 + length
    pts = [(body_end, y0)]
    n = 4
    for k in range(1, n):
        f = k / n
        pts.append((body_end + (tx - body_end) * f + rnd.uniform(-8, 8), y0 + (cy - y0) * f + rnd.uniform(-3, 3)))
    pts.append((tx, cy))
    for k in range(n - 1, 0, -1):
        f = k / n
        pts.append((body_end + (tx - body_end) * f + rnd.uniform(-8, 8), y1 - (y1 - cy) * f + rnd.uniform(-3, 3)))
    pts.append((body_end, y1))
    d.polygon(pts, fill=WOOD)
    # 面の境目（ナイフの跡）
    for k in range(3):
        sx = body_end + rnd.uniform(0.15, 0.45) * (tx - body_end)
        d.line([(sx, y0 + 4 + (sx - body_end) * 0.35), (sx + rnd.uniform(18, 34), cy + rnd.uniform(-6, 6))], fill=WOOD_D, width=4)
    # 波打つ削り口
    for k in range(5):
        yy = y0 + width * (k + 0.5) / 5
        d.ellipse([body_end - 8, yy - 7, body_end + 8, yy + 7], fill=WOOD)
    # 芯
    lx = tx - tip * 0.32
    d.polygon([(lx, cy - width * 0.16), (tx, cy), (lx, cy + width * 0.16)], fill=LEAD)
    d.line(pts + [pts[0]], fill=LINE, width=5, joint="curve")
    return im


def shaving(rnd: random.Random) -> Image.Image:
    w = rnd.randint(60, 110)
    im = Image.new("RGBA", (w + 20, w + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = (w + 20) / 2
    # くるっと巻いた削りかす：外側が緑のフチ
    d.pieslice([10, 10, 10 + w, 10 + w], rnd.randint(0, 360), rnd.randint(0, 360) + 230, fill=WOOD, outline=LINE, width=4)
    d.arc([10, 10, 10 + w, 10 + w], 0, 360, fill=GREEN, width=7)
    d.ellipse([c - w * 0.18, c - w * 0.18, c + w * 0.18, c + w * 0.18], fill=WOOD_D)
    return im.rotate(rnd.uniform(0, 360), expand=True, resample=Image.BICUBIC)


def knife() -> Image.Image:
    im = Image.new("RGBA", (560, 120), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 柄（折りたたみナイフ・金属の柄）
    d.rounded_rectangle([10, 30, 290, 96], 26, fill=(150, 156, 166, 255), outline=LINE, width=6)
    d.line([(40, 50), (260, 50)], fill=(196, 202, 210, 255), width=8)
    d.ellipse([250, 48, 278, 76], fill=(110, 116, 126, 255), outline=LINE, width=4)
    # 刃
    d.polygon([(286, 40), (540, 52), (500, 86), (286, 86)], fill=(220, 226, 234, 255), outline=LINE)
    d.line([(286, 40), (540, 52), (500, 86), (286, 86)], fill=LINE, width=6, joint="curve")
    d.line([(300, 78), (500, 80)], fill=(245, 248, 252, 255), width=5)
    return im


def make_knife_scene():
    rnd = random.Random(7)
    W, H = 1000, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # 新聞紙
    paper = Image.new("RGBA", (920, 640), (0, 0, 0, 0))
    pd = ImageDraw.Draw(paper)
    pd.rectangle([0, 0, 919, 639], fill=(236, 232, 220, 255), outline=(150, 145, 130, 255), width=6)
    for col in range(4):
        x0 = 40 + col * 215
        for row in range(22):
            yy = 50 + row * 25
            ln = rnd.randint(120, 185)
            pd.line([(x0, yy), (x0 + ln, yy)], fill=(190, 186, 176, 255), width=8)
    pd.rectangle([40, 12, 600, 34], fill=(170, 166, 156, 255))
    paper = paper.rotate(-4, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(paper, (20, 50))
    # 削りかすの山
    for _ in range(26):
        sh = shaving(rnd)
        x = int(rnd.gauss(560, 110))
        y = int(rnd.gauss(470, 60))
        im.alpha_composite(sh, (max(0, min(W - sh.width, x)), max(0, min(H - sh.height, y))))
    # 鉛筆3本
    for k, (x, y, r) in enumerate([(70, 140, 8), (110, 250, -3), (60, 360, 12)]):
        p = pencil(560, 60, seed=k + 3).rotate(r, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(p, (x, y))
    # ナイフ
    kn = knife().rotate(-14, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(kn, (300, 540))
    im.save(S / "enpitsu_knife.png")


def make_row():
    W, H = 1000, 900
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for k in range(5):
        p = pencil(820, 70, seed=20 + k).rotate(90, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(p, (110 + k * 165, (H - p.height) // 2 if p.height < H else 0))
    im = im.crop(im.getbbox())
    im.save(S / "enpitsu_row.png")


def make_chibi():
    p = pencil(620, 170, seed=42)
    p = p.rotate(28, expand=True, resample=Image.BICUBIC)
    p.crop(p.getbbox()).save(S / "enpitsu_chibi.png")


def make_night_kitchen():
    bg = Image.open(S / "bg_kitchen.png").convert("RGB")
    W, H = bg.size
    dark = Image.new("RGB", (W, H), (18, 24, 52))
    night = Image.blend(bg, dark, 0.84)
    # 明かり（テーブルの上・ペンダントライトの光）
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    cx, cy, r = W * 0.5, H * 0.8, min(W, H) * 0.3
    md.ellipse([cx - r * 1.1, cy - r, cx + r * 1.1, cy + r], fill=230)
    mask = mask.filter(ImageFilter.GaussianBlur(r * 0.45))
    warm = Image.blend(Image.blend(bg, dark, 0.35), Image.new("RGB", (W, H), (255, 190, 110)), 0.3)
    out = Image.composite(warm, night, mask)
    out.save(S / "bg_kitchen_yoru.jpg", quality=92)


if __name__ == "__main__":
    make_knife_scene()
    make_row()
    make_chibi()
    make_night_kitchen()
    print("ok")
