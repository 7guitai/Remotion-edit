"""「子どもたちだけ見て」（hoiku-chokotto-short）の背景と小道具（PIL）。

  .venv/bin/python scripts/props/make_hoiku_props.py

  hk_bg.jpg       … 保育園の部屋（ガーランド・窓・時計・おもちゃ棚）
  hk_bg_office.jpg… 職員室（机・書類棚）
  hk_file.png     … 赤いファイル「苦情対応記録」
  hk_file_open.png… 開いたページ（保護者からの抗議／本人に伏せる）
  hk_dakoku.png   … 主任の 21時台の退勤打刻が並ぶタイムカード
  hk_nafuda.png   … 僕の名札
  hk_shazai.png   … 「保護者様より謝罪／来週から制限解除」
いらすとや：hk_kids.png（子供たちを見守る保育士）
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, clock, paste, room, shelf  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
PENCIL = "#3b3f46"
RED = "#d8251c"
F = lambda p, s: ImageFont.truetype(p, s)
COLS = [(232, 140, 160, 255), (150, 200, 220, 255), (240, 210, 120, 255), (170, 210, 160, 255)]


def window(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(190, 225, 245, 255), outline=LINE, width=8)
    d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=LINE, width=6)
    d.ellipse([x0 + 30, y1 - 120, x0 + 200, y1 - 10], fill=(160, 205, 140, 255))


def bg():
    im, d = room(1300)
    window(d, 80, 300, 520, 760)
    clock(d, 820, 420, 110, 4, 0)
    for i in range(12):  # ガーランド
        x = 40 + i * 90
        d.polygon([(x, 180), (x + 80, 180), (x + 40, 260)], fill=COLS[i % 4], outline=LINE)
    d.line([(20, 180), (W - 20, 180)], fill=LINE, width=4)
    shelf(d, 600, 800, 1040, COLS)
    shelf(d, 600, 1020, 1040, COLS[::-1])
    for i, c in enumerate(COLS):  # 床のつみき
        d.rectangle([120 + i * 110, 1500, 200 + i * 110, 1580], fill=c, outline=LINE, width=4)
    im.convert("RGB").save(S / "hk_bg.jpg", quality=92)


def bg_office():
    im, d = room(1280)
    window(d, 620, 300, 1000, 720)
    clock(d, 300, 420, 100, 9, 0)
    shelf(d, 60, 820, 520, [(200, 200, 205, 255)] * 4)
    shelf(d, 60, 1040, 520, [(230, 120, 110, 255), (200, 200, 205, 255), (150, 190, 220, 255), (200, 200, 205, 255)])
    d.rectangle([0, 1180, W, 1240], fill=(200, 205, 210, 255), outline=LINE, width=6)  # 机
    d.rectangle([40, 1240, W - 40, 1640], fill=(150, 156, 164, 255), outline=LINE, width=6)
    im.convert("RGB").save(S / "hk_bg_office.jpg", quality=92)


def paper(w, h, fill="#fbfbf6"):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], fill=fill, outline=LINE, width=6)
    return im, d


def file_closed():
    im = Image.new("RGBA", (760, 960), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 740, 940], 30, fill="#c8302a", outline=LINE, width=8)
    d.rectangle([110, 220, 650, 420], fill="#fbfbf6", outline=LINE, width=5)
    d.text((380, 280), "苦情対応", font=F(GOTH, 80), fill="#2b3440", anchor="mm")
    d.text((380, 370), "記録", font=F(GOTH, 70), fill="#2b3440", anchor="mm")
    d.text((380, 840), "園長・主任のみ", font=F(GOTH, 48), fill="white", anchor="mm")
    im.save(S / "hk_file.png")


def file_open():
    im, d = paper(860, 1000)
    d.text((430, 90), "苦情対応記録", font=F(GOTH, 64), fill="#2b3440", anchor="mm")
    d.line([(60, 160), (800, 160)], fill="#7a8a96", width=4)
    d.text((80, 230), "対象：佐藤先生（男性）", font=F(GOTH, 44), fill=PENCIL, anchor="lm")
    d.text((80, 330), "男の先生は不安", font=F(HAND, 64), fill=PENCIL, anchor="lm")
    d.text((80, 430), "名前をネットに書く", font=F(HAND, 64), fill=PENCIL, anchor="lm")
    d.line([(60, 510), (800, 510)], fill="#cfd6dc", width=3)
    d.text((80, 600), "主任：本人には伏せる", font=F(HAND, 62), fill=RED, anchor="lm")
    d.text((80, 700), "お迎えは私が立つ", font=F(HAND, 62), fill=RED, anchor="lm")
    d.text((80, 800), "どの家庭かも伏せる", font=F(HAND, 62), fill=RED, anchor="lm")
    im.save(S / "hk_file_open.png")


def dakoku():
    im, d = paper(700, 1000, "#f3efe2")
    d.text((350, 90), "タイムカード", font=F(GOTH, 60), fill="#2b3440", anchor="mm")
    d.text((350, 160), "主任 田村", font=F(GOTH, 44), fill="#6a7682", anchor="mm")
    for i, (day, t) in enumerate([("10/02", "21:14"), ("10/03", "21:32"), ("10/06", "21:08"), ("10/07", "21:40"),
                                  ("10/08", "21:25"), ("10/09", "21:51")]):
        y = 260 + i * 110
        d.text((120, y), day, font=F(GOTH, 50), fill=PENCIL, anchor="lm")
        d.text((420, y), t, font=F(GOTH, 56), fill=RED, anchor="lm")
    im.save(S / "hk_dakoku.png")


def nafuda():
    im = Image.new("RGBA", (620, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 600, 400], 60, fill="#ffd36e", outline=LINE, width=8)
    d.text((310, 150), "ひよこぐみ", font=F(GOTH, 56), fill="#2b3440", anchor="mm")
    d.text((310, 280), "さとう せんせい", font=F(GOTH, 64), fill="#2b3440", anchor="mm")
    im.save(S / "hk_nafuda.png")


def shazai():
    im, d = paper(860, 760)
    d.text((430, 110), "11/20 追記", font=F(GOTH, 56), fill="#2b3440", anchor="mm")
    d.text((430, 290), "保護者様より", font=F(HAND, 90), fill=PENCIL, anchor="mm")
    d.text((430, 410), "謝罪あり", font=F(HAND, 90), fill=PENCIL, anchor="mm")
    d.text((430, 590), "来週から制限解除", font=F(HAND, 80), fill=RED, anchor="mm")
    im.save(S / "hk_shazai.png")


if __name__ == "__main__":
    bg()
    bg_office()
    file_closed()
    file_open()
    dakoku()
    nafuda()
    shazai()
    print("ok")
