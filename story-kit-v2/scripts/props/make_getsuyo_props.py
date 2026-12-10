"""月曜9時の電話：オペレーターの画面（受付メモ）を PIL で描く"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public" / "story"
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-700.ttf")
EDGE = (70, 60, 55)


def screen():
    W, H = 980, 760
    im = Image.new("RGBA", (W + 40, H + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, W + 20, H + 20), 30, fill=(60, 64, 72), outline=EDGE, width=8)
    d.rounded_rectangle((52, 52, W - 12, H - 12), 14, fill=(244, 248, 252))
    d.rectangle((52, 52, W - 12, 140), fill=(40, 110, 190))
    f = ImageFont.truetype(GOTH, 50)
    f2 = ImageFont.truetype(GOTH, 56)
    d.text((86, 96), "受付メモ（3年前）", font=f, fill=(255, 255, 255), anchor="lm")
    rows = ["・娘さんと3年話していない", "・電気が動けば元気な証拠", "・毎週月曜 使用量を伝える", "　　　　　　　　 担当 佐々木"]
    for i, t in enumerate(rows):
        y = 220 + i * 135
        d.text((90, y), t, font=f2, fill=(40, 40, 50), anchor="lm")
        d.line((86, y + 62, W - 50, y + 62), fill=(205, 215, 228), width=4)
    sh = im.filter(ImageFilter.GaussianBlur(0))
    sh.save(OUT / "screen_memo.png")


def graph():
    W, H = 980, 760
    im = Image.new("RGBA", (W + 40, H + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, W + 20, H + 20), 30, fill=(60, 64, 72), outline=EDGE, width=8)
    d.rounded_rectangle((52, 52, W - 12, H - 12), 14, fill=(244, 248, 252))
    d.rectangle((52, 52, W - 12, 140), fill=(40, 110, 190))
    f = ImageFont.truetype(GOTH, 50)
    fs = ImageFont.truetype(GOTH, 40)
    fb = ImageFont.truetype(GOTH, 64)
    d.text((86, 96), "東京のお部屋　週ごとの使用量", font=f, fill=(255, 255, 255), anchor="lm")
    vals = [52, 58, 49, 61, 55, 63, 0]
    base, top = 640, 230
    bw = 92
    for i, v in enumerate(vals):
        x = 110 + i * 122
        h = (base - top) * v / 70
        col = (90, 160, 220) if v else (220, 40, 40)
        if v:
            d.rectangle((x, base - h, x + bw, base), fill=col)
        d.text((x + bw / 2, base + 40), "先週" if i == 6 else f"{i - 6}週", font=fs, fill=(40, 40, 50) if i < 6 else (220, 40, 40), anchor="mm")
    d.line((90, base, W - 50, base), fill=(80, 80, 90), width=5)
    d.text((110 + 6 * 122 + bw / 2, base - 60), "0", font=fb, fill=(220, 40, 40), anchor="mm")
    d.rounded_rectangle((520, 170, 950, 250), 16, fill=(255, 235, 235), outline=(220, 40, 40), width=5)
    d.text((735, 210), "今月末で解約", font=f, fill=(220, 40, 40), anchor="mm")
    im.save(OUT / "graph_zero.png")


def jihyo():
    W, H = 520, 900
    im = Image.new("RGBA", (W + 40, H + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W + 20, H + 20), fill=(252, 252, 248), outline=EDGE, width=8)
    d.polygon([(20, 20), (W + 20, 20), (W // 2 + 20, 140)], fill=(240, 240, 234), outline=EDGE)
    f = ImageFont.truetype(GOTH, 150)
    for i, ch in enumerate("辞表"):
        d.text((W // 2 + 20, 360 + i * 200), ch, font=f, fill=(30, 30, 30), anchor="mm")
    im.save(OUT / "jihyo.png")


if __name__ == "__main__":
    screen()
    graph()
    jihyo()
    print("ok")
