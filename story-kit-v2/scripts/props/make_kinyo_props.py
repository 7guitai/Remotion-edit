"""「金曜は君だけ帰れ」（kinyo-kaere-chokotto-short）の小道具。いらすとや風（茶色っぽい太いふち・ハイライトと影）。

  .venv/bin/python scripts/props/make_kinyo_props.py

できるもの（public/story/）：
  fusen_kinyo.png   … 課長の机の付箋「金曜 佐藤さんの分」（手書き風・黄色）
  fusen_thanks.png  … 私が置く付箋「いつも ありがとう ございます」（ピンク）
  shiryo_sato.png   … 「企画書 佐藤」と書いた青い表紙の資料の束
  soccer_ball.png   … サッカーボール
  clock_9.png       … 掛け時計（9時）
  clock_6.png       … 掛け時計（6時）
  bg_office_night.jpg … bg_office.jpg を夜（暗く青く・窓の外は黒）にしたもの
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
LINE = "#5a4636"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
ROUND = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-ExtraBold.ttf")


def fusen(name, lines, fill, ink, size=150):
    W, H = 760, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(30, 40), (W - 30, 30), (W - 40, H - 30), (40, H - 20)], fill=fill, outline=LINE)
    d.line([(30, 40), (W - 30, 30), (W - 40, H - 30), (40, H - 20), (30, 40)], fill=LINE, width=6)
    d.rectangle([36, 46, W - 36, 120], fill=tuple(max(0, c - 18) for c in Image.new("RGB", (1, 1), fill).getpixel((0, 0))))
    f = ImageFont.truetype(HAND, size)
    n = len(lines)
    for i, t in enumerate(lines):
        d.text((W // 2, 140 + (H - 180) * (i + 0.5) / n), t, font=f, fill=ink, anchor="mm")
    im.rotate(-4, expand=True, resample=Image.BICUBIC).save(S / name)


def shiryo():
    W, H = 900, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(4, 0, -1):  # 下の紙の束
        d.rounded_rectangle([40 + k * 8, 60 + k * 14, W - 40 + k * 4, H - 30 + k * 4], 12, fill="#fbfaf5", outline=LINE, width=4)
    d.rounded_rectangle([30, 40, W - 60, H - 60], 14, fill="#3f6fb0", outline=LINE, width=7)
    d.rectangle([40, 50, W - 70, 80], fill="#5d8bc9")
    d.rounded_rectangle([120, 150, W - 150, H - 150], 10, fill="#fffdf6", outline=LINE, width=5)
    f = ImageFont.truetype(ROUND, 110)
    d.text(((W - 30) // 2, 250), "企画書", font=f, fill="#2b3440", anchor="mm")
    d.text(((W - 30) // 2, 380), "佐藤", font=ImageFont.truetype(HAND, 120), fill="#2b3440", anchor="mm")
    im.save(S / "shiryo_sato.png")


def ball():
    R = 280
    im = Image.new("RGBA", (2 * R + 20, 2 * R + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R + 10
    d.ellipse([10, 10, 2 * R + 10, 2 * R + 10], fill="#ffffff", outline=LINE, width=8)

    def pent(cx, cy, r, rot=0):
        pts = [(cx + r * math.sin(math.radians(rot + 72 * i)), cy - r * math.cos(math.radians(rot + 72 * i))) for i in range(5)]
        d.polygon(pts, fill="#2c2c2c")
        return pts

    pts = pent(c, c, 80)
    for (px, py), i in zip(pts, range(5)):
        ang = math.radians(72 * i)
        ox, oy = c + 210 * math.sin(ang), c - 210 * math.cos(ang)
        d.line([px, py, ox, oy], fill="#2c2c2c", width=8)
        pent(ox, oy, 70, 36)
    d.ellipse([10, 10, 2 * R + 10, 2 * R + 10], outline=LINE, width=8)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse([10, 10, 2 * R + 10, 2 * R + 10], fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im, (0, 0), mask)
    ImageDraw.Draw(out).ellipse([10, 10, 2 * R + 10, 2 * R + 10], outline=LINE, width=8)
    out.save(S / "soccer_ball.png")


def clock(name, hour, minute=0):
    R = 300
    im = Image.new("RGBA", (2 * R + 20, 2 * R + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = R + 10
    d.ellipse([10, 10, 2 * R + 10, 2 * R + 10], fill="#e7b25c", outline=LINE, width=8)
    d.ellipse([46, 46, 2 * R - 26, 2 * R - 26], fill="#fffdf6", outline=LINE, width=5)
    for i in range(12):
        a = math.radians(i * 30)
        r0, r1 = R - 70, R - (100 if i % 3 == 0 else 85)
        d.line([c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)], fill=LINE, width=10 if i % 3 == 0 else 6)
    for deg, length, width in ((hour % 12 * 30 + minute * 0.5, R - 150, 18), (minute * 6, R - 95, 12)):
        a = math.radians(deg)
        d.line([c, c, c + length * math.sin(a), c - length * math.cos(a)], fill="#3a2e25", width=width)
    d.ellipse([c - 18, c - 18, c + 18, c + 18], fill="#e02a2a", outline=LINE, width=4)
    im.save(S / name)


def office_night():
    im = Image.open(S / "bg_office.jpg").convert("RGB")
    im = ImageEnhance.Brightness(im).enhance(0.45)
    blue = Image.new("RGB", im.size, (20, 30, 80))
    im = Image.blend(im, blue, 0.35)
    im.save(S / "bg_office_night.jpg", quality=92)


if __name__ == "__main__":
    fusen("fusen_kinyo.png", ["金曜", "佐藤さん", "の分"], "#ffe27a", "#2b3440")
    fusen("fusen_thanks.png", ["いつも", "ありがとう", "ございます"], "#ffc4d6", "#c22d5e", size=130)
    shiryo()
    ball()
    clock("clock_9.png", 9)
    clock("clock_6.png", 6)
    office_night()
    print("ok")
