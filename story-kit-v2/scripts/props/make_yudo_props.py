"""「私だけ止める誘導員」（yudoin-tomaru-chokotto-short）の小道具。いらすとや風（茶色っぽい太いふち・ハイライトと影）。

  .venv/bin/python scripts/props/make_yudo_props.py

できるもの（public/story/）：
  tetsuban_gap.png  … 道路の敷き鉄板 2 枚と、そのあいだの細いすき間（真上から少し斜め）
  tetsuban_mat.png  … 同じ鉄板の上に黒いゴムマットを敷いたところ
  cone.png          … 赤白のカラーコーン
  ring_red.png      … 見てほしい所の赤い輪
  road_strip.png    … 工事中の歩道（鉄板＋コーン＋黄黒のバー。広い画の下に置く）
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = Path(__file__).resolve().parents[2] / "public" / "story"
LINE = "#5a4636"


def plate(w: int, h: int) -> Image.Image:
    """縞鋼板（しまこうはん）：灰色に斜めの小さい突起の模様。"""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 10, fill="#9aa3ab", outline=LINE, width=6)
    d.rectangle([8, 8, w - 9, 22], fill="#b9c1c8")  # 上側のハイライト
    d.rectangle([8, h - 26, w - 9, h - 9], fill="#7d868f")  # 下側の影
    for yy in range(40, h - 40, 46):
        for i, xx in enumerate(range(30, w - 30, 46)):
            off = 23 if (yy // 46) % 2 else 0
            x = xx + off
            if x > w - 30:
                continue
            ang = 1 if i % 2 else -1
            d.line([x - 9, yy - 9 * ang, x + 9, yy + 9 * ang], fill="#6f7880", width=6)
            d.line([x - 8, yy - 9 * ang - 3, x + 8, yy + 9 * ang - 3], fill="#c3cad0", width=2)
    # 四隅のボルト
    for bx, by in ((24, 24), (w - 24, 24), (24, h - 24), (w - 24, h - 24)):
        d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill="#6f7880", outline=LINE, width=3)
    return im


def tetsuban(mat: bool) -> Image.Image:
    W, H = 1000, 620
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 下のアスファルト（すき間から見える暗い所）
    d.rounded_rectangle([20, 40, W - 20, H - 40], 18, fill="#2b2b30", outline=LINE, width=6)
    gap = 40
    pw = (W - 40 - gap) // 2
    im.alpha_composite(plate(pw, H - 80), (20, 40))
    im.alpha_composite(plate(pw, H - 80), (20 + pw + gap, 40))
    # すき間の奥の影
    d.rectangle([20 + pw + 2, 48, 20 + pw + gap - 2, H - 48], fill="#141416")
    if mat:
        m = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        md = ImageDraw.Draw(m)
        md.rounded_rectangle([60, 70, W - 60, H - 70], 22, fill="#2f3033", outline=LINE, width=6)
        for x in range(100, W - 90, 34):  # 滑り止めの溝
            md.line([x, 96, x, H - 96], fill="#232427", width=12)
            md.line([x + 6, 96, x + 6, H - 96], fill="#45474c", width=3)
        md.rectangle([72, 82, W - 72, 92], fill="#4a4c52")  # ハイライト
        im.alpha_composite(m)
    return im


def cone() -> Image.Image:
    W, H = 300, 420
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, H - 60, W - 10, H - 10], 10, fill="#e2412f", outline=LINE, width=6)
    d.polygon([(130, 20), (170, 20), (250, H - 60), (50, H - 60)], fill="#ef5a3c", outline=LINE)
    d.line([(130, 20), (50, H - 60)], fill=LINE, width=6)
    d.line([(170, 20), (250, H - 60)], fill=LINE, width=6)
    d.line([(130, 20), (170, 20)], fill=LINE, width=6)
    for t0, t1 in ((0.32, 0.46), (0.62, 0.76)):  # 白い帯
        y0, y1 = 20 + (H - 80) * t0, 20 + (H - 80) * t1
        x0a, x0b = 130 - 80 * t0, 170 + 80 * t0
        x1a, x1b = 130 - 80 * t1, 170 + 80 * t1
        d.polygon([(x0a + 3, y0), (x0b - 3, y0), (x1b - 3, y1), (x1a + 3, y1)], fill="#ffffff")
    d.line([(140, 40), (100, H - 80)], fill="#ff9a7e", width=8)  # ハイライト
    return im


def ring() -> Image.Image:
    W = 600
    im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([20, 20, W - 20, W - 20], outline="#ffffff", width=40)
    d.ellipse([28, 28, W - 28, W - 28], outline="#e8121e", width=24)
    return im


def road_strip() -> Image.Image:
    """工事中の歩道：鉄板 2 枚（すき間あり）を手前に、左右にコーン、奥に黄黒のバー。"""
    W, H = 1080, 520
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 黄黒のバー（奥）
    d.rounded_rectangle([0, 40, W, 90], 8, fill="#ffd400", outline=LINE, width=5)
    for x in range(0, W, 70):
        d.polygon([(x, 44), (x + 35, 44), (x + 5, 86), (x - 30, 86)], fill="#222222")
    tb = tetsuban(False).resize((900, 300))
    im.alpha_composite(tb, (90, 170))
    c = cone().resize((150, 210))
    im.alpha_composite(c, (0, 260))
    im.alpha_composite(c, (W - 150, 260))
    return im


if __name__ == "__main__":
    tetsuban(False).save(S / "tetsuban_gap.png")
    tetsuban(True).save(S / "tetsuban_mat.png")
    cone().save(S / "cone.png")
    ring().save(S / "ring_red.png")
    road_strip().save(S / "road_strip.png")
    print("ok")


def helmet_on(name: str) -> None:
    """女性作業員（sagyo_w_*）にいらすとやの白いヘルメット（src_helmet.png）をかぶせる → sagyo_w_*_h.png。
    主人公（スーツの女性）と顔・髪型が同じなので、ヘルメットで見分けられるようにする。"""
    w = Image.open(S / f"sagyo_w_{name}.png").convert("RGBA")
    h = Image.open(S / "src_helmet.png").convert("RGBA")
    top = 120
    im = Image.new("RGBA", (w.width, w.height + top), (0, 0, 0, 0))
    im.alpha_composite(w, (0, top))
    im.alpha_composite(h, (72, top - 112))
    im.save(S / f"sagyo_w_{name}_h.png")


if __name__ == "__main__":
    for n in ("smile", "idea"):
        helmet_on(n)
