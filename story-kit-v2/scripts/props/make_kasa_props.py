"""「雨の日の黄色い傘」（kiiroi-kasa-story-short）の小道具を描く。

いらすとやの黒い傘（閉じた・開いた）を黄色に塗り替え、傘立てに挿す。
  python3 scripts/props/make_kasa_props.py
出力：public/story/kasa_yellow_close.png, kasa_yellow_open.png, kasatate_one.png, kasatate_many.png
"""
from pathlib import Path

import numpy as np
from PIL import Image

S = Path(__file__).resolve().parents[2] / "public" / "story"
DARK = np.array([30, 30, 36], float)
YEL_HI = np.array([255, 214, 64], float)
YEL_LO = np.array([214, 150, 20], float)


def yellow(src: str, keep, th=110) -> Image.Image:
    """暗い色（傘の布）だけを黄色に。keep(x, y) が True の所（柄など）は元のまま"""
    im = Image.open(S / src).convert("RGBA")
    a = np.asarray(im).astype(float)
    h, w = a.shape[:2]
    rgb = a[..., :3]
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    yy, xx = np.mgrid[0:h, 0:w]
    mask = (lum < th) & (sat < 40) & (a[..., 3] > 0) & ~keep(xx / w, yy / h)
    t = np.clip(lum / 90.0, 0, 1)[..., None]
    col = YEL_LO * (1 - t) + YEL_HI * t
    # 線（いちばん暗いところ）はこげ茶の輪郭に
    line = (lum < 28)[..., None]
    col = np.where(line, np.array([120, 78, 10], float), col)
    rgb[mask] = col[mask]
    a[..., :3] = rgb
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def main():
    # 閉じた傘：右上のフック（柄）と左下の先っぽは黒いまま
    close = yellow("kasa_close_black.png", lambda x, y: ((x > 0.42) & (y < 0.2)) | (y > 0.9))
    close.save(S / "kasa_yellow_close.png")
    # 開いた傘：布（上半分）だけ
    opn = yellow("kasa_open_black.png", lambda x, y: y > 0.72, th=80)
    opn.save(S / "kasa_yellow_open.png")

    stand = Image.open(S / "kasatate.png").convert("RGBA")
    sw, sh = stand.size

    def stand_with(n):
        W, H = sw, sh + 520
        out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        u = close.transpose(Image.FLIP_LEFT_RIGHT)  # フックを左上に
        u = u.resize((round(u.width * 0.95), round(u.height * 0.95)), Image.LANCZOS)
        xs = [W * 0.5] if n == 1 else list(np.linspace(W * 0.3, W * 0.7, n))
        for i, x in enumerate(xs):
            rot = (-8 + 16 * i / max(1, n - 1)) if n > 1 else -8
            v = u.rotate(rot - 30, expand=True, resample=Image.BICUBIC)  # 縦向きに近く
            back.alpha_composite(v, (round(x - v.width / 2), round(H - sh * 0.14 - v.height)))
        out.alpha_composite(back)
        out.alpha_composite(stand, (0, H - sh))
        return out.crop(out.getbbox())

    stand_with(1).save(S / "kasatate_one.png")
    stand_with(6).save(S / "kasatate_many.png")
    print("ok")


if __name__ == "__main__":
    main()
