"""「お前の車は一番最後だ」（seibi-chokotto-short）の背景と小道具（PIL）。
  sb_bg.jpg（町の整備工場）/ sb_memo.png（作業メモ表）/ sb_memo_ura.png（裏の一言）/ sb_hari.png（廃業の張り紙）
いらすとや：sb_car.png, sb_car_bad.png
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, H, paste  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
PEN, RED = "#3b3f46", "#d8251c"


def bg():
    im = Image.new("RGBA", (W, H), (120, 126, 132, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 300], fill=(60, 70, 90, 255))

    for y in range(320, 1200, 40):  # シャッター
        d.line([(60, y), (W - 60, y)], fill=(150, 156, 162, 255), width=6)
    d.rectangle([60, 300, W - 60, 1200], outline=LINE, width=8)
    for x, y in ((120, 460), (120, 560), (120, 660)):  # 工具の壁
        d.rectangle([x, y, x + 260, y + 60], fill=(200, 80, 60, 255), outline=LINE, width=4)
    d.rectangle([0, 1200, W, H], fill=(90, 94, 98, 255))
    for x in range(0, W, 140):
        d.line([(x, 1200), (x - 200, H)], fill=(110, 114, 118, 255), width=4)
    paste(im, "sb_car.png", 640, 820, 640)
    im.convert("RGB").save(S / "sb_bg.jpg", quality=92)


def paper(name, lines, w=820, h=1000, fill="#fbfbf6", title=None):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([16, 16, w - 16, h - 16], fill=fill, outline=LINE, width=6)
    y = 110
    if title:
        d.text((w // 2, 100), title, font=F(GOTH, 70), fill="#2b3440", anchor="mm")
        d.line([(60, 170), (w - 60, 170)], fill="#7a8a96", width=4)
        y = 270
    for text, size, col, font in lines:
        d.text((w // 2, y), text, font=F(font, size), fill=col, anchor="mm")
        y += int(size * 1.5)
    im.save(S / name)


if __name__ == "__main__":
    bg()
    paper("sb_memo.png", [("ブレーキ", 80, PEN, HAND), ("すり減り 限界", 90, RED, HAND), ("部品取り寄せ", 70, PEN, HAND),
                          ("夜に交換済み", 80, PEN, HAND), ("代金 部品代のみ", 70, RED, HAND)], title="作業メモ")
    paper("sb_memo_ura.png", [("母ちゃんを", 96, PEN, HAND), ("乗せる車だ", 96, PEN, HAND), ("一番最後に", 100, RED, HAND),
                              ("一番長く見る", 100, RED, HAND)], fill="#f3efe2")
    paper("sb_hari.png", [("お知らせ", 90, "#2b3440", GOTH), ("年内をもちまして", 70, PEN, GOTH), ("廃業いたします", 90, RED, GOTH),
                          ("長い間 ありがとう", 60, PEN, GOTH), ("ございました", 60, PEN, GOTH)], h=900)
    print("ok")
