"""「祖母の間違い電話」の小道具：スマホのロック画面（鳴らない夜）と発信中の画面を描く。

python3 scripts/props/make_denwa_props.py → public/story/sumaho_lock.png, sumaho_call.png
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public" / "story"
FONT = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-ExtraBold.ttf")
FONT_M = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-Medium.ttf")

S = 2  # 2倍で描いて縮める
W, H = 620, 1180


def font(size, medium=False):
    return ImageFont.truetype(FONT_M if medium else FONT, size * S)


def phone_base(top, bottom):
    pad = 30 * S
    img = Image.new("RGBA", (W * S + pad * 2, H * S + pad * 2), (0, 0, 0, 0))
    # 影
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        (pad + 10 * S, pad + 18 * S, pad + W * S + 10 * S, pad + H * S + 18 * S), 80 * S, fill=(0, 0, 0, 90)
    )
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(14 * S)))
    d = ImageDraw.Draw(img)
    # 本体（いらすとや風の太い輪郭）
    d.rounded_rectangle((pad, pad, pad + W * S, pad + H * S), 80 * S, fill=(52, 54, 62, 255), outline=(30, 30, 36, 255), width=8 * S)
    # 画面（縦のグラデーション）
    sx0, sy0, sx1, sy1 = pad + 30 * S, pad + 70 * S, pad + (W - 30) * S, pad + (H - 70) * S
    grad = Image.new("RGBA", (sx1 - sx0, sy1 - sy0))
    gd = ImageDraw.Draw(grad)
    for y in range(grad.height):
        t = y / grad.height
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,)
        gd.line((0, y, grad.width, y), fill=c)
    mask = Image.new("L", grad.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, grad.width, grad.height), 40 * S, fill=255)
    img.paste(grad, (sx0, sy0), mask)
    # スピーカーとカメラ
    cx = pad + W * S // 2
    d.rounded_rectangle((cx - 60 * S, pad + 30 * S, cx + 60 * S, pad + 42 * S), 6 * S, fill=(25, 25, 30, 255))
    d.ellipse((cx + 85 * S, pad + 28 * S, cx + 101 * S, pad + 44 * S), fill=(25, 25, 30, 255))
    # ボタン
    d.ellipse((cx - 34 * S, pad + (H - 56) * S, cx + 34 * S, pad + (H - 56) * S + 40 * S), outline=(90, 92, 100, 255), width=5 * S)
    return img, d, (sx0, sy0, sx1, sy1), cx


def centered(d, cx, y, text, f, fill):
    w = d.textlength(text, font=f)
    d.text((cx - w / 2, y), text, font=f, fill=fill)


def finish(img, name):
    img = img.resize((img.width // S, img.height // S), Image.LANCZOS)
    img.save(OUT / name)
    print("wrote", OUT / name, img.size)


def lock():
    img, d, (x0, y0, x1, y1), cx = phone_base((28, 36, 78), (70, 60, 110))
    # 星
    for (px, py, r) in [(0.18, 0.08, 3), (0.8, 0.12, 2), (0.65, 0.05, 2), (0.3, 0.2, 2), (0.88, 0.3, 3), (0.1, 0.34, 2)]:
        X, Y = x0 + (x1 - x0) * px, y0 + (y1 - y0) * py
        d.ellipse((X - r * S, Y - r * S, X + r * S, Y + r * S), fill=(255, 250, 220, 230))
    centered(d, cx, y0 + 120 * S, "日曜日", font(44, True), (230, 232, 245, 255))
    centered(d, cx, y0 + 170 * S, "20:03", font(150), (255, 255, 255, 255))
    # 通知なし
    bx0, by0, bx1, by1 = x0 + 40 * S, y0 + 520 * S, x1 - 40 * S, y0 + 640 * S
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(ov).rounded_rectangle((bx0, by0, bx1, by1), 30 * S, fill=(255, 255, 255, 45))
    img.alpha_composite(ov)
    d = ImageDraw.Draw(img)
    centered(d, cx, by0 + 34 * S, "新しい通知はありません", font(34, True), (225, 228, 240, 255))
    finish(img, "sumaho_lock.png")


def call():
    img, d, (x0, y0, x1, y1), cx = phone_base((40, 120, 110), (24, 70, 80))
    centered(d, cx, y0 + 110 * S, "発信中…", font(40, True), (215, 240, 232, 255))
    # アイコン（人の形）
    r = 110 * S
    cy = y0 + 330 * S
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 228, 205, 255), outline=(255, 255, 255, 255), width=6 * S)
    d.ellipse((cx - 42 * S, cy - 70 * S, cx + 42 * S, cy + 14 * S), fill=(170, 150, 130, 255))
    d.pieslice((cx - 78 * S, cy + 20 * S, cx + 78 * S, cy + 170 * S), 180, 360, fill=(170, 150, 130, 255))
    centered(d, cx, cy + r + 40 * S, "おばあちゃん", font(62), (255, 255, 255, 255))
    # 赤い終話ボタン
    by = y1 - 200 * S
    d.ellipse((cx - 70 * S, by - 70 * S, cx + 70 * S, by + 70 * S), fill=(232, 72, 72, 255))
    # 受話器（太い弧）
    d.arc((cx - 44 * S, by - 30 * S, cx + 44 * S, by + 50 * S), 200, 340, fill=(255, 255, 255, 255), width=18 * S)
    finish(img, "sumaho_call.png")


if __name__ == "__main__":
    lock()
    call()
