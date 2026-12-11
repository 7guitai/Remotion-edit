"""「予約できない客」（biyo-chokotto-short）の小道具。

  .venv/bin/python scripts/props/make_biyo_props.py

できるもの（public/story/）：
  biyo_book.png     … 予約帳の見開き（毎日 12:00 の欄に鉛筆で「佐藤様」）
  biyo_book_top.png … 予約帳の上だけ（12:00 の欄が映らない・真相の前に使う）
  biyo_rule.png     … 本部の規定の貼り紙「当日のキャンセル 3,000円」
  biyo_fusen.png    … 予約帳の隅の付箋「予約にしない」
  biyo_card.png     … 会員証
Gemini で作る背景（人物なし・文字なし）：biyo_bg1.jpg（店内・鏡と椅子）、biyo_bg2.jpg（受付・予約帳）
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
LINE = "#5a4636"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
PENCIL = "#55585e"


def font(p, s):
    try:
        return ImageFont.truetype(p, s)
    except OSError:
        return ImageFont.truetype(HAND, s)


def book(name="biyo_book.png", show_noon=True):
    W, H = 1200, 860
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 30, W - 10, H - 10], 30, fill="#7b4a2e")  # 表紙
    for x0 in (40, W // 2 + 8):
        d.rectangle([x0, 50, x0 + W // 2 - 48, H - 40], fill="#fdfbf4", outline=LINE, width=4)
    d.line([(W // 2, 50), (W // 2, H - 40)], fill="#b9a98f", width=10)
    f_day = font(HAND, 44)
    f_t = font(HAND, 40)
    f_n = font(HAND, 52)
    days = ["月", "火", "水", "木", "金", "土"]
    for k, x0 in enumerate((40, W // 2 + 8)):
        for j in range(3):
            cx = x0 + 18 + j * ((W // 2 - 84) // 3)
            cw = (W // 2 - 84) // 3
            d.text((cx + cw // 2, 90), days[k * 3 + j], font=f_day, fill="#2b3440", anchor="mm")
            for r, t in enumerate(["10:00", "11:00", "12:00", "13:00", "14:00"]):
                y = 140 + r * 130
                d.line([(cx, y), (cx + cw, y)], fill="#c9bfae", width=3)
                if j == 0:
                    d.text((cx + 4, y + 24), t, font=font(HAND, 26), fill="#8a7d6b", anchor="lm")
                if t == "12:00":
                    if show_noon:
                        d.rectangle([cx + 2, y + 2, cx + cw - 2, y + 128], fill="#fff3c4")
                        d.text((cx + cw // 2, y + 80), "佐藤様", font=f_n, fill=PENCIL, anchor="mm")
                elif (r + j + k) % 3 == 0:
                    nm = ["田中様", "鈴木様", "高橋様", "伊藤様", "山本様"][(r * 7 + j * 3 + k) % 5]
                    d.text((cx + cw // 2, y + 80), nm, font=f_t, fill="#2b3440", anchor="mm")
    im.save(S / name)


def book_mark():  # 12:00 の行を赤い枠で囲む（真相のカット）
    im = Image.open(S / "biyo_book.png").convert("RGBA")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([30, 398, im.width - 30, 535], 24, outline="#e0281e", width=14)
    im.save(S / "biyo_book_mark.png")


def book_top():
    im = Image.open(S / "biyo_book.png")
    im.crop((0, 0, im.width, 400)).save(S / "biyo_book_top.png")


def rule():
    W, H = 900, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([30, 30, W - 30, H - 30], fill="#fffdf6", outline=LINE, width=8)
    d.ellipse([W // 2 - 18, 8, W // 2 + 18, 44], fill="#d23a2f")
    d.text((W // 2, 140), "本部の規定", font=font(GOTH, 96), fill="#2b3440", anchor="mm")
    d.line([(90, 220), (W - 90, 220)], fill=LINE, width=5)
    d.text((W // 2, 340), "当日のキャンセルは", font=font(GOTH, 76), fill="#2b3440", anchor="mm")
    d.text((W // 2, 500), "3,000円", font=font(GOTH, 150), fill="#d23a2f", anchor="mm")
    d.text((W // 2, 640), "いただきます", font=font(GOTH, 70), fill="#2b3440", anchor="mm")
    im.save(S / "biyo_rule.png")


def fusen():
    W, H = 620, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(30, 40), (W - 20, 20), (W - 40, H - 30), (20, H - 20)], fill="#ffe36e", outline="#c9a92a")
    d.text((W // 2, 170), "佐藤さん", font=font(HAND, 96), fill=PENCIL, anchor="mm")
    d.text((W // 2, 330), "予約に", font=font(HAND, 110), fill="#d23a2f", anchor="mm")
    d.text((W // 2, 460), "しない", font=font(HAND, 110), fill="#d23a2f", anchor="mm")
    im.save(S / "biyo_fusen.png")


def card():
    W, H = 900, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, W - 10, H - 10], 40, fill="#f4e9f0", outline="#b2557a", width=10)
    d.rounded_rectangle([10, 10, W - 10, 150], 40, fill="#b2557a")
    d.rectangle([10, 100, W - 10, 150], fill="#b2557a")
    d.text((W // 2, 80), "美容室 ひだまり", font=font(GOTH, 70), fill="white", anchor="mm")
    d.text((W // 2, 260), "会員証", font=font(GOTH, 100), fill="#2b3440", anchor="mm")
    d.text((W // 2, 420), "佐藤 様", font=font(HAND, 90), fill="#2b3440", anchor="mm")
    im.save(S / "biyo_card.png")


if __name__ == "__main__":
    book()
    book_top()
    book_mark()
    book("biyo_book_plain.png", show_noon=False)
    rule()
    fusen()
    card()
    print("ok")
