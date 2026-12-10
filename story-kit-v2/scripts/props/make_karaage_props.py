"""「唐揚げのおまけ」（karaage-omake-story-short）の小道具を描く。

茶色い紙袋（PIL で描く）に、いらすとやの唐揚げをのせる。小さい袋（いつもの）と大きい袋（最後の日）。
おまけのひとつかみは、黄色い光の輪で目立たせた版も作る。
  python3 scripts/props/make_karaage_props.py
出力：public/story/karaage_bag_s.png, karaage_bag_l.png, karaage_omake.png
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = Path(__file__).resolve().parents[2] / "public" / "story"
LINE = (110, 66, 30)


def bag(w: int, h: int, pieces: int) -> Image.Image:
    pad = 40
    W, H = w + pad * 2, h + pad * 2 + int(w * 0.5)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    top = H - pad - h
    # 唐揚げ（袋の口からのぞく）
    k = Image.open(S / "karaage.png").convert("RGBA")
    kw = int(w * 0.5)
    k = k.resize((kw, round(k.height * kw / k.width)), Image.LANCZOS)
    for i in range(pieces):
        x = pad + int(w * (0.02 + 0.46 * (i % 2))) - (i // 2) * int(w * 0.02) + (int(w * 0.23) if (i // 2) % 2 else 0) * (i % 2 == 0)
        y = top - int(k.height * 0.5) - (i // 2) * int(k.height * 0.28)
        im.alpha_composite(k, (x, y))
    d = ImageDraw.Draw(im)
    # 袋：少し台形、上のふちはギザギザ
    x0, x1 = pad, pad + w
    body = [(x0 + w * 0.04, top), (x1 - w * 0.04, top), (x1, H - pad), (x0, H - pad)]
    d.polygon(body, fill=(214, 168, 112), outline=LINE)
    d.line(body + [body[0]], fill=LINE, width=6, joint="curve")
    zig = []
    n = 12
    for i in range(n + 1):
        zig.append((x0 + w * 0.04 + (w * 0.92) * i / n, top + (10 if i % 2 else -6)))
    d.line(zig, fill=LINE, width=5)
    # 折り目と影
    d.line([(x0 + w * 0.5, top + 18), (x0 + w * 0.5, H - pad - 8)], fill=(186, 140, 90), width=4)
    shade = Image.new("L", im.size, 0)
    ImageDraw.Draw(shade).polygon([(x0 + w * 0.62, top + 10), (x1 - w * 0.06, top + 10), (x1 - 6, H - pad - 6), (x0 + w * 0.62, H - pad - 6)], fill=60)
    im.paste((120, 70, 20, 255), (0, 0), Image.composite(shade, Image.new("L", im.size, 0), im.split()[3]))
    d.line(body + [body[0]], fill=LINE, width=6, joint="curve")
    return im.crop(im.getbbox())


def main():
    bag(420, 380, 2).save(S / "karaage_bag_s.png")
    bag(620, 560, 6).save(S / "karaage_bag_l.png")
    # おまけのひとつかみ：光の輪
    one = Image.open(S / "karaage.png").convert("RGBA")
    one = one.crop(one.getbbox())
    W = int(one.width * 1.5)
    out = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    glow = Image.new("L", out.size, 0)
    ImageDraw.Draw(glow).ellipse((W * 0.08, W * 0.08, W * 0.92, W * 0.92), fill=200)
    glow = glow.filter(ImageFilter.GaussianBlur(W * 0.08))
    out.paste((255, 226, 120, 255), (0, 0), glow)
    out.alpha_composite(one, ((W - one.width) // 2, (W - one.height) // 2))
    out.save(S / "karaage_omake.png")
    print("ok")


if __name__ == "__main__":
    main()
