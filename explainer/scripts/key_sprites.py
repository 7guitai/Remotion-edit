#!/usr/bin/env python3
"""Gemini で作った「純緑背景」の画像を透過PNGにして public/ に入れる

  python3 scripts/key_sprites.py chars <入力フォルダ> konoha   # 立ち絵 → public/chars/konoha/
  python3 scripts/key_sprites.py icons <入力フォルダ>          # アイコン → public/icons/
  python3 scripts/key_sprites.py bg <入力フォルダ>             # 背景 → public/bg/（1920x1080）

キャラの緑の小物（葉っぱのクリップ等）を消さないよう、純緑に近い色だけを抜く。
立ち絵は足元をそろえ、頭のてっぺん〜足元の高さでサイズをそろえる（上げた腕は除いて測る）。
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent


def key(img: Image.Image) -> Image.Image:
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx = np.maximum(r, b)
    greenness = g - mx  # 純緑なら ~255
    # 背景色を端から推定
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bg = np.median(border, axis=0)
    dist = np.sqrt(((a - bg) ** 2).sum(-1))
    # 純緑に近い色だけ透明にする（葉っぱのくすんだ緑は残る）
    hard = (greenness > 110) & (g > 150) & (dist < 140)
    soft = (greenness > 60) & (g > 120) & (dist < 190)
    alpha = np.ones(r.shape, np.float32)
    alpha[soft] = np.clip(1 - (greenness[soft] - 60) / 60, 0, 1)
    alpha[hard] = 0
    # 緑のにじみを取る
    out = a.copy()
    spill = g > mx + 10
    out[..., 1] = np.where(spill & ((alpha < 1) | (greenness > 30)), np.minimum(g, mx + 10), g)
    rgba = np.dstack([out, alpha * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, "RGBA")
    # 縁を少しだけ締める
    al = im.getchannel("A").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
    im.putalpha(al)
    return im


def body_box(im: Image.Image):
    al = np.asarray(im.getchannel("A")) > 40
    ys, xs = np.where(al)
    if len(ys) == 0:
        return None
    widths = al.sum(1)
    wmax = widths.max()
    rows = np.where(widths > wmax * 0.28)[0]
    top = rows.min()  # 頭のてっぺん（細い腕は除く）
    bottom = ys.max()
    lower = al[(top + bottom) // 2 : bottom + 1]
    cx = np.where(lower.any(0))[0]
    center = (cx.min() + cx.max()) / 2
    return top, bottom, center


def chars(src: Path, name: str):
    out = ROOT / "public" / "chars" / name
    out.mkdir(parents=True, exist_ok=True)
    S = 1024
    target_h = 900  # 頭〜足の高さ
    foot = 1000
    for p in sorted(src.glob("*.png")):
        if p.stem in ("base",) or p.stem.startswith("cand"):
            continue
        im = key(Image.open(p))
        bb = body_box(im)
        if not bb:
            continue
        top, bottom, center = bb
        sc = target_h / max(1, bottom - top)
        im2 = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
        canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        dx = round(S / 2 - center * sc)
        dy = round(foot - bottom * sc)
        canvas.paste(im2, (dx, dy), im2)
        canvas.save(out / f"{p.stem}.png", optimize=True)
        print("char", p.stem, f"scale {sc:.2f}")


def icons(src: Path):
    out = ROOT / "public" / "icons"
    out.mkdir(parents=True, exist_ok=True)
    for p in sorted(src.glob("*.png")):
        im = key(Image.open(p))
        bbox = im.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox()
        if not bbox:
            continue
        im = im.crop(bbox)
        side = int(max(im.size) * 1.08)
        canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        canvas.paste(im, ((side - im.width) // 2, (side - im.height) // 2), im)
        canvas.resize((512, 512), Image.LANCZOS).save(out / f"{p.stem}.png", optimize=True)
        print("icon", p.stem)


def bgs(src: Path):
    out = ROOT / "public" / "bg"
    out.mkdir(parents=True, exist_ok=True)
    for p in sorted(src.glob("*.png")) + sorted(src.glob("*.jpg")):
        im = Image.open(p).convert("RGB")
        W, H = 1920, 1080
        sc = max(W / im.width, H / im.height)
        im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
        l, t = (im.width - W) // 2, (im.height - H) // 2
        im.crop((l, t, l + W, t + H)).save(out / f"{p.stem}.png", optimize=True)
        print("bg", p.stem)


if __name__ == "__main__":
    kind, src = sys.argv[1], Path(sys.argv[2])
    if kind == "chars":
        chars(src, sys.argv[3] if len(sys.argv) > 3 else "konoha")
    elif kind == "icons":
        icons(src)
    else:
        bgs(src)
