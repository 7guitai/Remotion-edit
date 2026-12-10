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
    d.text((86, 96), "受付メモ（3年前から）", font=f, fill=(255, 255, 255), anchor="lm")
    rows = ["・娘さんと3年話していない", "・電気が動けば元気な証拠", "・毎週月曜 使用量を伝える"]
    for i, t in enumerate(rows):
        y = 230 + i * 150
        d.text((90, y), t, font=f2, fill=(40, 40, 50), anchor="lm")
        d.line((86, y + 62, W - 50, y + 62), fill=(205, 215, 228), width=4)
    sh = im.filter(ImageFilter.GaussianBlur(0))
    sh.save(OUT / "screen_memo.png")


if __name__ == "__main__":
    screen()
    print("ok")
