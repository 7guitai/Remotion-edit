"""「祖母のおつかいプリン」（otsukai-purin-story-short）の小道具を描く。

病室の小さな冷蔵庫（床頭台の下の段）を扉を開けた形で描き、中にいらすとやのプリン
（public/story/purin_cup.png）をぎっしり並べる。閉じた冷蔵庫も描く。
  python3 scripts/props/make_purin_props.py
出力：public/story/reizou_purin.png（開いた・中にプリン）, reizou_close.png（閉じた）
"""
from pathlib import Path

from PIL import Image, ImageDraw

S = Path(__file__).resolve().parents[2] / "public" / "story"
LINE = (110, 120, 135, 255)
BODY = (246, 247, 250, 255)
SHADE = (222, 226, 233, 255)
INSIDE = (214, 232, 242, 255)


def body(d: ImageDraw.ImageDraw, x0, y0, x1, y1):
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=BODY, outline=LINE, width=10)


def closed() -> Image.Image:
    W, H = 640, 820
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    body(d, 10, 10, W - 10, H - 40)
    d.rectangle([40, H - 52, 110, H - 8], fill=LINE)  # 脚
    d.rectangle([W - 110, H - 52, W - 40, H - 8], fill=LINE)
    d.rounded_rectangle([50, 50, W - 50, H - 90], 18, fill=BODY, outline=LINE, width=8)  # 扉
    d.rounded_rectangle([W - 120, 300, W - 92, 470], 12, fill=SHADE, outline=LINE, width=6)  # 取っ手
    return im


def opened() -> Image.Image:
    purin = Image.open(S / "purin_cup.png").convert("RGBA")
    purin = purin.crop(purin.getbbox())
    W, H = 1000, 860
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    bx0, bx1 = 40, 700
    body(d, bx0, 10, bx1, H - 40)
    d.rectangle([bx0 + 30, H - 52, bx0 + 100, H - 8], fill=LINE)
    d.rectangle([bx1 - 100, H - 52, bx1 - 30, H - 8], fill=LINE)
    ix0, iy0, ix1, iy1 = bx0 + 40, 50, bx1 - 40, H - 90
    d.rounded_rectangle([ix0, iy0, ix1, iy1], 14, fill=INSIDE, outline=LINE, width=8)
    rows = 3
    sh = (iy1 - iy0) / rows
    cw = 128
    pw = purin.resize((cw, round(purin.height * cw / purin.width)), Image.LANCZOS)
    for r in range(rows):
        shelf_y = round(iy0 + sh * (r + 1))
        n = 4
        gap = (ix1 - ix0 - 30 - n * cw) / (n - 1)
        # 奥の列（少し上・少し暗く・半分ずらす）→ 手前の列
        back = Image.eval(pw, lambda v: v)
        back = Image.merge("RGBA", [c.point(lambda v: int(v * 0.82)) for c in back.split()[:3]] + [back.split()[3]])
        for k in range(n - 1):
            x = round(ix0 + 15 + (k + 0.5) * (cw + gap))
            im.alpha_composite(back, (x, shelf_y - 14 - pw.height - 22))
        for k in range(n):
            x = round(ix0 + 15 + k * (cw + gap))
            im.alpha_composite(pw, (x, shelf_y - 14 - pw.height))
        if r < rows - 1:
            d.rectangle([ix0 + 4, shelf_y - 14, ix1 - 4, shelf_y - 4], fill=(250, 252, 255, 255), outline=LINE, width=4)
    # 中の明かり（上の方を少し明るく）
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rectangle([ix0 + 8, iy0 + 8, ix1 - 8, iy0 + 40], fill=(255, 255, 240, 120))
    im.alpha_composite(glow)
    # 開いた扉（斜めから見た細長い形）
    d.polygon([(bx1 + 8, 22), (W - 40, 70), (W - 40, H - 100), (bx1 + 8, H - 52)], fill=BODY, outline=LINE)
    d.line([(bx1 + 8, 22), (W - 40, 70), (W - 40, H - 100), (bx1 + 8, H - 52), (bx1 + 8, 22)], fill=LINE, width=10, joint="curve")
    d.polygon([(bx1 + 40, 120), (W - 72, 150), (W - 72, 330), (bx1 + 40, 320)], fill=SHADE, outline=LINE)  # 扉のポケット
    d.polygon([(bx1 + 40, 420), (W - 72, 430), (W - 72, 600), (bx1 + 40, 610)], fill=SHADE, outline=LINE)
    return im.crop(im.getbbox())


def main():
    opened().save(S / "reizou_purin.png")
    closed().save(S / "reizou_close.png")
    print("ok")


if __name__ == "__main__":
    main()
