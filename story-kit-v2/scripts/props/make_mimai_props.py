"""「見舞いはいらん」（mimai-chokotto-short）の小道具と背景。

  .venv/bin/python scripts/props/make_mimai_props.py

  bg_byoshitsu_v.jpg … いらすとや「病室のイラスト（背景素材）」bg_byoshitsu.jpg を縦に組み直した物
  mimai_techo.png    … じいちゃんの手帳（12月のカレンダー・説明会の日に赤い丸・最終面接）
  mimai_last.png     … 手帳の最後のページ（震える字「わしの見舞いで 夢を捨てさせるな」）
  mimai_memo.png     … ベッドに残されたメモ「退院した 家で待つ」
  mimai_mikan.png    … みかん（PIL）
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
LINE = "#5a4636"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
RED = "#d8251c"


def vbg(src, dst):
    im = Image.open(S / src).convert("RGB")
    W, H = 1080, 1920
    bw = int(im.width * H / im.height)
    big = im.resize((bw, H)).crop(((bw - W) // 2, 0, (bw - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(18))
    h2 = int(im.height * 2000 / im.width)
    big.paste(im.resize((2000, h2)).crop((460, 0, 460 + W, h2)), (0, H - h2))
    big.save(S / dst, quality=92)


def page(W, H):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, W - 1, H - 1], 26, fill="#3d5a7a")  # 手帳の表紙（紺）
    d.rectangle([24, 24, W - 24, H - 24], fill="#fdfaf1", outline=LINE, width=4)
    return im, d


def techo():
    W, H = 1000, 900
    im, d = page(W, H)
    d.text((W // 2, 80), "12月", font=ImageFont.truetype(GOTH, 64), fill="#2b3440", anchor="mm")
    days = "日月火水木金土"
    cw, ch = (W - 80) // 7, 120
    for i, c in enumerate(days):
        d.text((40 + cw * i + cw // 2, 150), c, font=ImageFont.truetype(GOTH, 38), fill=RED if i == 0 else "#2b3440", anchor="mm")
    f = ImageFont.truetype(HAND, 40)
    marks = {3: "説明会", 5: "説明会", 10: "説明会", 12: "説明会", 17: "説明会", 19: "面接"}
    for n in range(1, 32):
        k = n + 1  # 1 日＝月曜
        r, c = divmod(k, 7)
        x0, y0 = 40 + cw * c, 190 + ch * r
        if y0 + ch > H - 30:
            break
        d.rectangle([x0, y0, x0 + cw, y0 + ch], outline="#d6ccbb", width=2)
        d.text((x0 + 10, y0 + 6), str(n), font=ImageFont.truetype(GOTH, 30), fill="#555")
        if n in marks:
            d.ellipse([x0 + 8, y0 + 30, x0 + cw - 8, y0 + ch - 4], outline=RED, width=7)
            d.text((x0 + cw // 2, y0 + 78), marks[n], font=ImageFont.truetype(GOTH, 34 if len(marks[n]) > 3 else 40),
                   fill=RED, anchor="mm")
    im.save(S / "mimai_techo.png")


def shaky(d, xy, text, size, fill, seed=3):
    random.seed(seed)
    x, y = xy
    f = ImageFont.truetype(HAND, size)
    for ch in text:
        d.text((x + random.randint(-4, 4), y + random.randint(-6, 6)), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + 4


def last():
    W, H = 900, 820
    im, d = page(W, H)
    shaky(d, (90, 200), "わしの見舞いで", 96, "#2b3440")
    shaky(d, (90, 400), "夢を捨てさせるな", 86, "#2b3440", seed=7)
    d.line([(90, 640), (W - 90, 640)], fill="#d6ccbb", width=3)
    d.text((W - 110, 700), "じい", font=ImageFont.truetype(HAND, 56), fill="#2b3440", anchor="rm")
    im.save(S / "mimai_last.png")


def memo():
    W, H = 760, 600
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(20, 30), (W - 30, 14), (W - 14, H - 30), (30, H - 14)], fill="#fffef6", outline="#b9ad98")
    shaky(d, (90, 150), "退院した", 120, "#2b3440", seed=11)
    shaky(d, (90, 330), "家で待つ", 120, "#2b3440", seed=13)
    im.save(S / "mimai_memo.png")


def mikan():
    W, H = 900, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([60, 500, 840, 620], fill=(0, 0, 0, 40))
    for cx, cy, r in ((260, 380, 190), (620, 380, 190), (440, 230, 180)):
        d.ellipse([cx - r, cy - r * 0.9, cx + r, cy + r * 0.9], fill="#f7a21b", outline=LINE, width=7)
        d.ellipse([cx - r * 0.55, cy - r * 0.6, cx - r * 0.15, cy - r * 0.3], fill="#ffc760")
        d.ellipse([cx - 14, cy - r * 0.9 - 6, cx + 14, cy - r * 0.9 + 16], fill="#6b8a2a", outline=LINE, width=4)
    im.save(S / "mimai_mikan.png")


if __name__ == "__main__":
    vbg("bg_byoshitsu.jpg", "bg_byoshitsu_v.jpg")
    techo()
    last()
    memo()
    mikan()
    print("ok")
