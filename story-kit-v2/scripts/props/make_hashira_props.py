"""「祖母の家の柱の背くらべ」（hashira-sekurabe-story-short）の小道具を描く。

いらすとやに「背くらべの線が刻まれた柱」がないので、コードで描く。字は Yuji Syuku（手書き風）。
  python3 scripts/props/make_hashira_props.py
出力（public/story/）：
  hashira_kids.png  … 柱の全体。子どものころ（6〜12さい）の墨の線だけ
  hashira_full.png  … 柱の全体。来なかった年（13〜21さい）の鉛筆の線も入る
  hashira_close.png … 上のほうのアップ。鉛筆の線と「13さい？」…「17〜21さい？」「たぶん もう このくらい」
  hashira_new.png   … アップに、今年の赤い線「22さい ほんもの」を足したもの
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
FONT = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
MARU = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-Medium.ttf")

OUT = (104, 70, 42, 255)
WOOD = (205, 160, 108, 255)
WOOD_L = (222, 182, 132, 255)
WOOD_D = (180, 136, 88, 255)
GRAIN = (168, 122, 78, 255)
INK = (52, 36, 26, 255)
PENCIL = (78, 76, 92, 255)
RED = (205, 40, 50, 255)

KIDS = [(6, 115), (7, 121), (8, 127), (9, 132), (10, 138), (11, 144), (12, 150)]
GUESS = [(13, 153, "13さい？"), (14, 156, "14さい？"), (15, 158, "15さい？"), (16, 159, "16さい？"), (17, 160, "17〜21さい？")]
REAL = 160


def pillar(W: int, H: int, x0: int, x1: int, seed: int) -> Image.Image:
    rnd = random.Random(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([x0, -10, x1, H + 10], fill=WOOD)
    w = x1 - x0
    d.rectangle([x0, -10, x0 + w * 0.16, H + 10], fill=WOOD_L)
    d.rectangle([x1 - w * 0.14, -10, x1, H + 10], fill=WOOD_D)
    # 木目：ゆるく波打つ縦の線
    for k in range(9):
        gx = x0 + w * (0.12 + 0.09 * k) + rnd.uniform(-6, 6)
        pts = []
        amp = rnd.uniform(2, 7)
        ph = rnd.uniform(0, 6)
        for y in range(-10, H + 20, 20):
            import math

            pts.append((gx + amp * math.sin(y / rnd.uniform(90, 140) + ph), y))
        d.line(pts, fill=GRAIN, width=max(2, w // 150))
    # 節（ふし）を1つ
    cx, cy = x0 + w * 0.68, H * rnd.uniform(0.2, 0.3)
    d.ellipse([cx - w * 0.05, cy - w * 0.09, cx + w * 0.05, cy + w * 0.09], outline=GRAIN, width=max(3, w // 110))
    d.ellipse([cx - w * 0.02, cy - w * 0.04, cx + w * 0.02, cy + w * 0.04], fill=GRAIN)
    lw = max(6, w // 45)
    d.line([(x0, -10), (x0, H + 10)], fill=OUT, width=lw)
    d.line([(x1, -10), (x1, H + 10)], fill=OUT, width=lw)
    return im


def mark(d: ImageDraw.ImageDraw, xa: float, xb: float, y: float, color, width: int, seed: int):
    rnd = random.Random(seed)
    # 少しだけ傾いた、手で引いた線
    tilt = rnd.uniform(-2.5, 2.5) * width / 6
    d.line([(xa, y - tilt), (xb, y + tilt)], fill=color, width=width)


def label(d: ImageDraw.ImageDraw, x: float, y: float, text: str, size: int, color, anchor="ls"):
    d.text((x, y), text, font=ImageFont.truetype(FONT, size), fill=color, anchor=anchor)


def full(with_guess: bool) -> Image.Image:
    W, H = 560, 1320
    x0, x1 = 90, 470
    im = pillar(W, H, x0, x1, seed=3)
    d = ImageDraw.Draw(im)

    def cy(cm: float) -> float:
        return 1180 - (cm - 108) * 16

    for i, (age, cm) in enumerate(KIDS):
        mark(d, x0 + 30, x0 + 230, cy(cm), INK, 7, i)
        label(d, x0 + 240, cy(cm) + 10, f"{age}さい", 38, INK)
    if with_guess:
        for i, (age, cm, _) in enumerate(GUESS):
            mark(d, x0 + 30, x0 + 230, cy(cm), PENCIL, 5, 20 + i)
        label(d, x0 + 240, cy(160) + 4, "？", 40, PENCIL)
        label(d, x0 + 240, cy(156) + 8, "？", 36, PENCIL)
    return im


def close(with_real: bool) -> Image.Image:
    W, H = 900, 1000
    x0, x1 = 110, 790
    im = pillar(W, H, x0, x1, seed=5)
    d = ImageDraw.Draw(im)

    def cy(cm: float) -> float:
        return 990 - (cm - 149) * 70

    mark(d, x0 + 40, x1 - 60, cy(150), INK, 11, 1)
    label(d, x0 + 50, cy(150) - 16, "12さい", 52, INK)
    for i, (age, cm, t) in enumerate(GUESS):
        mark(d, x0 + 40, x1 - 60, cy(cm), PENCIL, 7, 30 + i)
        if "〜" in t:
            # Yuji Syuku に「〜」がないので、そこだけ丸ゴシックで
            a, b = t.split("〜")
            f = ImageFont.truetype(FONT, 46)
            x = x0 + 50
            label(d, x, cy(cm) - 14, a, 46, PENCIL)
            x += f.getlength(a) + 2
            d.text((x, cy(cm) - 14), "〜", font=ImageFont.truetype(MARU, 40), fill=PENCIL, anchor="ls")
            x += 42
            label(d, x, cy(cm) - 14, b, 46, PENCIL)
        else:
            label(d, x0 + 50, cy(cm) - 14, t, 46, PENCIL)
    # いちばん上の線のさらに上に、小さな字で
    label(d, x0 + 50, cy(160) - 120, "たぶん もう", 50, PENCIL)
    label(d, x0 + 50, cy(160) - 64, "このくらい", 50, PENCIL)
    if with_real:
        mark(d, x0 + 20, x1 - 30, cy(REAL) + 2, RED, 12, 99)
        label(d, x1 - 50, cy(REAL) - 76, "22さい", 56, RED, anchor="rs")
        label(d, x1 - 50, cy(REAL) - 16, "ほんもの", 56, RED, anchor="rs")
    # アップなので上下の切れ目をぼかす（透明へ）
    a = im.split()[3]
    fade = Image.new("L", (W, H), 255)
    fd = ImageDraw.Draw(fade)
    for y in range(45):
        v = int(255 * y / 45)
        fd.line([(0, y), (W, y)], fill=v)
        fd.line([(0, H - 1 - y), (W, H - 1 - y)], fill=v)
    from PIL import ImageChops

    im.putalpha(ImageChops.multiply(a, fade))
    return im


def backgrounds():
    """和室（いらすとやの 587px）を 1080×1620 に、いなかの家は空と地面を描いて家（いらすとや）を置く"""
    src = S / "src_hashira"
    w = Image.open(src / "washitsu.png").convert("RGB")
    w = w.resize((1620, 1620), Image.LANCZOS).crop((270, 0, 1350, 1620))
    w.save(S / "bg_washitsu.jpg", quality=92)

    W, H = 1080, 1620
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = min(1, y / 1050)
        d.line([(0, y), (W, y)], fill=(int(120 + 95 * t), int(190 + 45 * t), int(240 + 10 * t)))
    # 入道雲
    for cx, cy, r in [(220, 520, 120), (330, 470, 150), (460, 530, 110), (800, 620, 90), (900, 590, 120), (990, 640, 80)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(252, 252, 255))
    d.rectangle([0, 1080, W, H], fill=(128, 186, 92))
    d.rectangle([0, 1080, W, 1110], fill=(108, 164, 78))
    d.polygon([(380, H), (700, H), (600, 1180), (480, 1180)], fill=(214, 190, 150))  # 玄関へ続く道
    house = Image.open(src / "kominka.png").convert("RGBA")
    hw = 1000
    house = house.resize((hw, round(house.height * hw / house.width)), Image.LANCZOS)
    bg.paste(house, ((W - hw) // 2, 1200 - house.height), house)
    bg.save(S / "bg_kominka.jpg", quality=92)


if __name__ == "__main__":
    backgrounds()
    full(False).save(S / "hashira_kids.png")
    full(True).save(S / "hashira_full.png")
    close(False).save(S / "hashira_close.png")
    close(True).save(S / "hashira_new.png")
    print("ok")
