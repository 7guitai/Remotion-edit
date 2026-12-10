"""「私だけ一番最後」（saigo-junban-chokotto-short）の小道具。いらすとや風（茶色っぽい太いふち・ハイライトと影）。

  .venv/bin/python scripts/props/make_saigo_props.py

できるもの（public/story/）：
  note_open.png   … 開いた手書きノート（右ページに大きく「12/15 試験」を赤丸で囲む）
  note_corner.png … ノートの隅の書き込み「試験 がんばれ」（オチのアップ用）
  clock.png       … 掛け時計（12時40分＝昼休みが削られている）
  coffee.png      … 湯気の立つコーヒーカップ
  ring_red.png は make_yudo_props.py のものを使う
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
LINE = "#5a4636"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")


def font(size):
    return ImageFont.truetype(HAND, size)


def page_lines(d, x0, y0, x1, y1, step=58):
    for y in range(y0 + step, y1 - 20, step):
        d.line([x0 + 24, y, x1 - 24, y], fill="#c9d6e6", width=3)


def note_open():
    W, H = 1100, 760
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 40, W - 20, H - 10], 26, fill="#3d6fa8", outline=LINE, width=7)  # 表紙（青）
    for x0, x1 in ((50, W // 2 - 6), (W // 2 + 6, W - 50)):
        d.rounded_rectangle([x0, 20, x1, H - 40], 14, fill="#fffdf6", outline=LINE, width=5)
        d.rectangle([x0 + 6, H - 78, x1 - 6, H - 46], fill="#efe9da")  # 下の影
        page_lines(d, x0, 20, x1, H - 80)
    d.line([W // 2, 24, W // 2, H - 44], fill=LINE, width=6)
    # 左ページ：細かい書き込み（読ませない線）
    for i, y in enumerate(range(110, H - 120, 58)):
        d.line([90, y, 90 + [380, 300, 420, 260, 350, 390, 220, 330, 400, 280][i % 10], y], fill="#56606b", width=5)
    # 右ページ：大きく「12/15 試験」と赤丸
    f = font(120)
    d.text((W * 3 // 4, H // 2 - 70), "12/15", font=f, fill="#2b3440", anchor="mm")
    d.text((W * 3 // 4, H // 2 + 80), "試験", font=font(130), fill="#2b3440", anchor="mm")
    cx, cy, r = W * 3 // 4, H // 2 + 5, 225
    for k in range(3):
        d.ellipse([cx - r - k * 6, cy - r + 30 - k * 4, cx + r + k * 4, cy + r - 30 + k * 6], outline="#e02a2a", width=9)
    im.save(S / "note_open.png")


def note_corner():
    W, H = 900, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, W - 10, H - 10], 20, fill="#fffdf6", outline=LINE, width=7)
    d.rectangle([18, H - 60, W - 18, H - 18], fill="#efe9da")
    page_lines(d, 10, 10, W - 10, H - 60, step=64)
    d.text((W // 2, H // 2 - 80), "試験", font=font(170), fill="#d23a6a", anchor="mm")
    d.text((W // 2, H // 2 + 110), "がんばれ", font=font(170), fill="#d23a6a", anchor="mm")
    # 小さなハート
    hx, hy = W - 120, 120
    d.polygon([(hx, hy + 40), (hx - 40, hy), (hx - 20, hy - 22), (hx, hy - 6), (hx + 20, hy - 22), (hx + 40, hy)], fill="#e8507a")
    im.save(S / "note_corner.png")


def clock():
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

    def hand(deg, length, width):
        a = math.radians(deg)
        d.line([c, c, c + length * math.sin(a), c - length * math.cos(a)], fill="#3a2e25", width=width)

    hand(0 + 40 * 0.5, R - 150, 18)  # 12時40分の短針
    hand(240, R - 95, 12)  # 長針（40分）
    d.ellipse([c - 18, c - 18, c + 18, c + 18], fill="#e02a2a", outline=LINE, width=4)
    im.save(S / "clock.png")


def coffee():
    W, H = 640, 640
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([60, 470, 580, 590], fill="#f2efe8", outline=LINE, width=7)  # 受け皿
    d.rounded_rectangle([140, 250, 470, 540], 60, fill="#ffffff", outline=LINE, width=8)  # カップ
    d.rectangle([150, 250, 460, 300], fill="#ffffff")
    d.ellipse([140, 220, 470, 290], fill="#7a4a2a", outline=LINE, width=7)  # コーヒー
    d.ellipse([175, 236, 330, 262], fill="#9a6a45")
    d.arc([430, 300, 560, 450], -90, 90, fill=LINE, width=26)  # 取っ手
    d.arc([436, 312, 548, 438], -90, 90, fill="#ffffff", width=12)
    d.rectangle([160, 460, 450, 520], fill="#eeeae2")  # 下側の影
    for x in (230, 300, 370):  # 湯気
        pts = [(x + 18 * math.sin(t / 8), 200 - t * 2.2) for t in range(0, 70)]
        d.line(pts, fill="#c9c3b8", width=12, joint="curve")
    im.save(S / "coffee.png")


if __name__ == "__main__":
    note_open()
    note_corner()
    clock()
    coffee()
    print("ok")


def brown_hair(name):
    """看護師の髪を明るい茶色に塗り替える（私＝スーツ女性と同じ顔なので見分けるため）。元絵は src_<name> に残す。"""
    import numpy as np
    from collections import deque

    src = S / f"src_{name}"
    if not src.exists():
        (S / name).rename(src)
    im = Image.open(src).convert("RGBA")
    a = np.array(im).astype(np.int32)
    lum = a[..., :3].mean(axis=2)
    dark = (lum < 90) & (a[..., 3] > 0)
    H, W = dark.shape
    seen = np.zeros_like(dark)
    hair = np.zeros_like(dark)
    for y0 in range(H):
        for x0 in range(W):
            if dark[y0, x0] and not seen[y0, x0]:
                q, comp = deque([(y0, x0)]), []
                seen[y0, x0] = True
                while q:
                    y, x = q.popleft()
                    comp.append((y, x))
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < H and 0 <= nx < W and dark[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            q.append((ny, nx))
                if len(comp) > H * W * 0.01:  # 大きい塊＝髪（目・口は小さい）
                    ys, xs = zip(*comp)
                    hair[list(ys), list(xs)] = True
    k = (lum[hair] / 90.0)[:, None]
    base = np.array([150, 95, 55])
    a[hair, :3] = (base * (0.55 + 0.6 * k)).clip(0, 255).astype(np.int32)
    Image.fromarray(a.astype(np.uint8)).save(S / name)


if __name__ == "__main__":
    for n in ("kango_smile.png", "kango_cry.png", "kango_shock.png", "kango_think.png"):
        brown_hair(n)
    print("hair ok")
