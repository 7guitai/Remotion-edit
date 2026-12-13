"""「紙で出して」（kami-chokotto-short）の小道具（PIL）。

  .venv/bin/python scripts/props/make_kami_props.py

  km_denpyo.png   … 俺の手書き伝票（余白に「Bライン 軸の異音／梅雨前に点検」）
  km_denpyo_m.png … 余白の走り書きを赤丸で囲んだ版
  km_ringi.png    … 稟議書「大型画面と新端末の導入」承認済
  km_memo.png     … 課長への補足メモ「老眼のことは絶対伏せて」
  km_screen.png   … 極小の文字が並ぶ業務画面
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
PENCIL = "#3b3f46"
RED = "#d8251c"
F = lambda p, s: ImageFont.truetype(p, s)


def paper(w, h, fill="#fbfbf6"):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], fill=fill, outline=LINE, width=6)
    return im, d


def denpyo(mark=False):
    im, d = paper(820, 1000)
    d.text((410, 90), "作業伝票", font=F(GOTH, 70), fill="#2b3440", anchor="mm")
    d.line([(60, 160), (760, 160)], fill="#7a8a96", width=4)
    rows = [("品番", "A-2041"), ("数量", "1,200"), ("ライン", "B"), ("担当", "田中")]
    for i, (k, v) in enumerate(rows):
        y = 230 + i * 100
        d.rectangle([60, y - 40, 760, y + 40], outline="#9aa8b2", width=3)
        d.text((90, y), k, font=F(GOTH, 44), fill="#6a7682", anchor="lm")
        d.text((330, y), v, font=F(HAND, 60), fill=PENCIL, anchor="lm")
    d.text((90, 690), "Bライン 軸の異音", font=F(HAND, 64), fill=PENCIL, anchor="lm")
    d.text((90, 790), "梅雨前に点検", font=F(HAND, 64), fill=PENCIL, anchor="lm")
    if mark:
        d.ellipse([50, 620, 780, 860], outline=RED, width=12)
    im.save(S / ("km_denpyo_m.png" if mark else "km_denpyo.png"))


def ringi():
    im, d = paper(820, 1000)
    d.text((410, 100), "稟 議 書", font=F(GOTH, 80), fill="#2b3440", anchor="mm")
    d.line([(60, 180), (760, 180)], fill="#7a8a96", width=4)
    d.text((410, 320), "大型画面と", font=F(GOTH, 76), fill=PENCIL, anchor="mm")
    d.text((410, 430), "新端末の導入", font=F(GOTH, 76), fill=PENCIL, anchor="mm")
    d.text((410, 560), "申請：総務課 佐藤", font=F(GOTH, 44), fill="#6a7682", anchor="mm")
    d.ellipse([520, 680, 740, 900], outline=RED, width=10)
    d.text((630, 790), "承認", font=F(GOTH, 64), fill=RED, anchor="mm")
    im.save(S / "km_ringi.png")


def memo():
    im = Image.new("RGBA", (820, 700), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(30, 40), (800, 20), (780, 670), (20, 680)], fill="#ffe36e", outline="#c9a92a")
    d.text((410, 140), "課長へ", font=F(HAND, 84), fill=PENCIL, anchor="mm")
    d.text((410, 300), "老眼のことは", font=F(HAND, 100), fill=RED, anchor="mm")
    d.text((410, 440), "絶対 伏せて", font=F(HAND, 100), fill=RED, anchor="mm")
    d.text((410, 590), "導入まで私が入力", font=F(HAND, 64), fill=PENCIL, anchor="mm")
    im.save(S / "km_memo.png")


def screen():
    im = Image.new("RGBA", (900, 640), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 890, 580], 24, fill="#2b3440")
    d.rectangle([40, 40, 860, 550], fill="#f4f7fa")
    d.rectangle([40, 40, 860, 80], fill="#5aa0d0")
    f = F(GOTH, 14)
    for r in range(22):
        y = 100 + r * 20
        for c in range(6):
            d.text((60 + c * 135, y), "0000123 ABC", font=f, fill="#7a8a96")
    d.polygon([(380, 580), (520, 580), (560, 630), (340, 630)], fill="#2b3440")
    im.save(S / "km_screen.png")


if __name__ == "__main__":
    denpyo()
    denpyo(True)
    ringi()
    memo()
    screen()
    print("ok")
