"""「棚くずし v2」（tana-kuzushi-v2-chokotto-short）の小道具。旧版の特設台に「手前の低い段」を足す。

  .venv/bin/python scripts/props/make_tana_v2_props.py

できるもの（public/story/）：
  tokusetsu2_full.png … 完璧なピラミッド（手前の低い段は空）
  tokusetsu2_top.png  … てっぺんの 2 箱がない台
  tokusetsu2_low.png  … てっぺんの 2 箱が、手前の低い段（シルバーカーのかごの高さ）に置いてある台
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_tana_props import LINE, S, cookie_box, tokusetsu  # noqa: E402

W, H = 900, 1130


def make(top_gap: bool, low: bool) -> Image.Image:
    base = tokusetsu(False)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 手前の低い段（台の左前、床に近い木の台）
    x0, x1, y0 = 30, 470, 1000
    d.rounded_rectangle([x0, y0, x1, H - 20], 12, fill="#c98a4b", outline=LINE, width=5)
    d.rectangle([x0 + 12, y0 + 12, x1 - 12, y0 + 28], fill="#dba56b")
    d.rectangle([x0, H - 60, x1, H - 20], fill="#a86d36", outline=LINE, width=5)
    im.alpha_composite(base, (0, 0))
    if top_gap:
        # てっぺん（3 箱）の両端 2 箱を消す：板の色で塗り戻す
        bw, bh = 150, 120
        y = 700 - 3 * (bh - 4) - 6
        xs = (900 - 3 * (bw - 4)) // 2
        dd = ImageDraw.Draw(im)
        for i in (0, 2):
            bx = xs + i * (bw - 4)
            dd.rectangle([bx + 2, y + 2, bx + bw + 4, y + bh + 2], fill="#9c6434")
            dd.rectangle([bx + 2, y + bh - 6, bx + bw + 4, y + bh + 8], fill="#c98a4b")
        dd.rectangle([xs - 14, y + 2, xs + 3 * (bw - 4) + 14, y + bh + 2], outline=LINE, width=4)
        # 残った真ん中の 1 箱を描き直す
        im.alpha_composite(cookie_box(bw, bh, "#ffd25e", "#e0a92f"), (xs + (bw - 4), y))
    if low:
        im.alpha_composite(cookie_box(190, 150, "#f49ab4", "#d9708f"), (60, y0 - 150))
        im.alpha_composite(cookie_box(190, 150, "#ffd25e", "#e0a92f").rotate(-3, expand=True, resample=Image.BICUBIC), (250, y0 - 152))
    return im


if __name__ == "__main__":
    make(False, False).save(S / "tokusetsu2_full.png")
    make(True, False).save(S / "tokusetsu2_top.png")
    make(True, True).save(S / "tokusetsu2_low.png")
    print("ok")
