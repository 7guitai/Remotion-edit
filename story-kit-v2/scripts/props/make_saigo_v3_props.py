"""一番最後の患者（v3）の小道具：ノートの書き込み、閉院の張り紙、合格通知"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
LINE = "#5a4636"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
GOTH7 = str(ROOT / "public" / "fonts" / "NotoSansJP-700.ttf")


def f(p, s):
    return ImageFont.truetype(p, s)


def lines(d, x0, y0, x1, y1, step=64):
    for y in range(y0 + step, y1, step):
        d.line([(x0 + 20, y), (x1 - 20, y)], fill="#c9d6e6", width=3)


def note_rule():
    W, H = 960, 700
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, W - 10, H - 10], 20, fill="#fffdf6", outline=LINE, width=7)
    lines(d, 10, 10, W - 10, H - 10)
    d.text((70, 150), "毎回15分", font=f(HAND, 120), fill="#1f2a44", anchor="lm")
    d.text((70, 330), "最後の枠なら", font=f(HAND, 105), fill="#1f2a44", anchor="lm")
    d.text((70, 480), "後ろを待たせない", font=f(HAND, 105), fill="#1f2a44", anchor="lm")
    d.line([(70, 560), (W - 80, 560)], fill="#d23a3a", width=8)
    im.save(S / "note_rule.png")


def harigami():
    W, H = 760, 1000
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], fill="#fbfaf4", outline=LINE, width=7)
    for x in (60, W - 60):
        d.rectangle([x - 26, 0, x + 26, 40], fill="#e8d9a8", outline=LINE, width=3)
    d.text((W // 2, 140), "閉院のお知らせ", font=f(GOTH, 86), fill="#1b1b1b", anchor="mm")
    d.line([(80, 220), (W - 80, 220)], fill="#1b1b1b", width=5)
    y = 330
    for t in ["来月末をもって", "閉院いたします"]:
        d.text((W // 2, y), t, font=f(GOTH, 92), fill="#c81e1e", anchor="mm")
        y += 130
    y += 60
    for t in ["長い間、本当に", "ありがとうございました"]:
        d.text((W // 2, y), t, font=f(GOTH7, 58), fill="#333", anchor="mm")
        y += 90
    d.text((W - 80, H - 90), "院長", font=f(GOTH7, 56), fill="#333", anchor="rm")
    im.save(S / "harigami_heiin.png")


def gokaku():
    W, H = 820, 600
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], fill="#fffef8", outline=LINE, width=7)
    d.rectangle([40, 40, W - 40, H - 40], outline="#b8902a", width=6)
    d.text((W // 2, 170), "合格通知書", font=f(GOTH, 110), fill="#1b1b1b", anchor="mm")
    d.text((W // 2, 300), "あなたは本試験に", font=f(GOTH7, 60), fill="#333", anchor="mm")
    d.text((W // 2, 395), "合格しました", font=f(GOTH, 84), fill="#c81e1e", anchor="mm")
    d.ellipse([W - 170, H - 160, W - 70, H - 60], outline="#c81e1e", width=7)
    d.text((W - 120, H - 110), "印", font=f(GOTH, 50), fill="#c81e1e", anchor="mm")
    im.save(S / "gokaku.png")


if __name__ == "__main__":
    note_rule(); harigami(); gokaku(); print("ok")
