"""v3 用いらすとやスプライト加工ヘルパー（PIL）。

- add_gloom_forehead(im): 額に暗いガーン影＋縦線を追加（参考動画 oardefault 準拠）
- add_swirly_eyes(im, eye_box): 目をぐるぐる（@_@）パニック顔に差し替え（参考動画 oar2 準拠）
- add_smug_overlay(im, eye_box): ジト目ニヤリ顔に加工（参考動画 oar2 準拠）
- add_blush_tears(im, cheek_box): 赤面＋涙を追加
- tint_clothes(im, hue_shift, target_sat_min=0.25, y_min_ratio=0.45): 衣装や髪色を差し替え
- compose_held_prop(char_im, prop_im, pos, angle=0, scale=1.0): キャラの手に小道具を持たせる
- upscale_crisp(im, min_w=900): ズーム耐性のための高画質リサイズ
"""
from __future__ import annotations

import colorsys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def upscale_crisp(im: Image.Image, min_w: int = 900) -> Image.Image:
    im = im.convert("RGBA")
    if im.width >= min_w:
        return im
    scale = min_w / im.width
    new_size = (round(im.width * scale), round(im.height * scale))
    return im.resize(new_size, Image.Resampling.LANCZOS)


def add_gloom_forehead(im: Image.Image, top_ratio: float = 0.08, bot_ratio: float = 0.36) -> Image.Image:
    """人物の頭〜眉あたり（不透明領域内のみ）に暗いガーン影グラデーション＋縦線を合成する。"""
    base = im.convert("RGBA")
    w, h = base.size
    a = base.split()[3]
    arr = np.array(base)
    ys, xs = np.where(arr[..., 3] > 20)
    if len(ys) == 0:
        return base
    y0_b, y1_b = int(ys.min()), int(ys.max())
    bh = max(1, y1_b - y0_b)
    gy0 = y0_b + int(bh * top_ratio)
    gy1 = y0_b + int(bh * bot_ratio)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for y in range(gy0, gy1):
        t = (y - gy0) / max(1, gy1 - gy0)
        alpha = int(170 * (1 - t ** 1.4))
        d.line([(0, y), (w, y)], fill=(25, 18, 52, alpha))
    # 細い縦影線
    cx = int((xs.min() + xs.max()) / 2)
    span = max(40, int((xs.max() - xs.min()) * 0.28))
    for dx in range(-span, span + 1, max(12, span // 6)):
        d.line([(cx + dx, gy0 + 8), (cx + dx, gy1 - 12)], fill=(12, 8, 28, 120), width=max(2, w // 180))

    # 元のアルファマスクでクリップ
    ov_a = np.minimum(np.array(overlay.split()[3]), np.array(a))
    ov_arr = np.array(overlay)
    ov_arr[..., 3] = ov_a
    clipped = Image.fromarray(ov_arr, "RGBA")
    return Image.alpha_composite(base, clipped)


def add_swirly_eyes(im: Image.Image, eye_center_y_ratio: float = 0.27, eye_dx_ratio: float = 0.11, r_ratio: float = 0.05) -> Image.Image:
    """キャラの目元に白いパッチ＋ぐるぐる渦巻き目（@_@）を描く。"""
    base = im.convert("RGBA")
    arr = np.array(base)
    ys, xs = np.where(arr[..., 3] > 30)
    if len(ys) == 0:
        return base
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    cx = (x0 + x1) // 2
    bw, bh = x1 - x0, y1 - y0
    ey = y0 + int(bh * eye_center_y_ratio)
    dx = int(bw * eye_dx_ratio)
    r = max(14, int(bw * r_ratio))

    d = ImageDraw.Draw(base)
    for sx in (-1, 1):
        ex = cx + sx * dx
        # 肌色に近いぼかしパッチで元の黒目を覆う
        patch = arr[max(0, ey - r - 8):min(base.height, ey - r - 2), max(0, ex - 6):min(base.width, ex + 6), :3]
        skin = tuple(int(v) for v in np.median(patch.reshape(-1, 3), axis=0)) if patch.size else (248, 210, 182)
        d.ellipse([ex - r * 1.15, ey - r * 0.9, ex + r * 1.15, ey + r * 0.9], fill=skin + (245,))
        # 渦巻き線
        pts = []
        for deg in range(0, 720, 15):
            rad = np.deg2rad(deg)
            rr = r * 0.85 * (deg / 720.0)
            pts.append((ex + rr * np.cos(rad) * sx, ey + rr * np.sin(rad)))
        d.line(pts, fill=(30, 30, 35, 255), width=max(4, r // 4))
    return base


def add_smug_overlay(im: Image.Image, eye_center_y_ratio: float = 0.27, eye_dx_ratio: float = 0.11, r_ratio: float = 0.055) -> Image.Image:
    """ジト目ニヤリ顔（半目＋下がり眉）を上描きする。"""
    base = im.convert("RGBA")
    arr = np.array(base)
    ys, xs = np.where(arr[..., 3] > 30)
    if len(ys) == 0:
        return base
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    cx = (x0 + x1) // 2
    bw, bh = x1 - x0, y1 - y0
    ey = y0 + int(bh * eye_center_y_ratio)
    dx = int(bw * eye_dx_ratio)
    r = max(14, int(bw * r_ratio))

    d = ImageDraw.Draw(base)
    lw = max(4, r // 4)
    for sx in (-1, 1):
        ex = cx + sx * dx
        patch = arr[max(0, ey - r - 10):min(base.height, ey - r - 2), max(0, ex - 6):min(base.width, ex + 6), :3]
        skin = tuple(int(v) for v in np.median(patch.reshape(-1, 3), axis=0)) if patch.size else (248, 210, 182)
        d.ellipse([ex - r * 1.1, ey - r * 0.85, ex + r * 1.1, ey + r * 0.6], fill=skin + (245,))
        # 白目の半円＋細い黒目＋上の水平線（ジト目）
        d.pieslice([ex - r, ey - r * 0.55, ex + r, ey + r * 0.55], 0, 180, fill=(255, 255, 255, 255), outline=(35, 35, 40, 255), width=max(2, lw // 2))
        d.ellipse([ex - r * 0.35, ey - r * 0.15, ex + r * 0.35, ey + r * 0.38], fill=(30, 30, 35, 255))
        d.line([(ex - r * 1.05, ey), (ex + r * 1.05, ey)], fill=(30, 30, 35, 255), width=lw)
        # 二重まぶた線
        d.line([(ex - r * 0.9, ey - r * 0.65), (ex + r * 0.9, ey - r * 0.45 if sx < 0 else ey - r * 0.65)], fill=(45, 35, 35, 220), width=max(3, lw - 1))
    return base


def add_blush_tears(im: Image.Image, cheek_y_ratio: float = 0.33, tear: bool = True) -> Image.Image:
    """赤面＋涙をほっぺ付近に追加する。"""
    base = im.convert("RGBA")
    arr = np.array(base)
    ys, xs = np.where(arr[..., 3] > 30)
    if len(ys) == 0:
        return base
    x0, x1 = int(xs.min()), int(xs.max())
    y0, y1 = int(ys.min()), int(ys.max())
    cx = (x0 + x1) // 2
    bw, bh = x1 - x0, y1 - y0
    cy = y0 + int(bh * cheek_y_ratio)
    dx = int(bw * 0.16)
    rx = max(16, int(bw * 0.07))
    ry = max(10, int(rx * 0.6))

    ov = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for sx in (-1, 1):
        px = cx + sx * dx
        d.ellipse([px - rx, cy - ry, px + rx, cy + ry], fill=(255, 115, 145, 130))
        if tear:
            tx = cx + sx * int(bw * 0.12)
            ty = cy - int(ry * 1.4)
            d.ellipse([tx - rx * 0.35, ty, tx + rx * 0.35, ty + ry * 1.6], fill=(135, 215, 255, 220))
    return Image.alpha_composite(base, ov)


def tint_clothes(im: Image.Image, hue_shift: float = 0.35, sat_min: float = 0.22, y_min_ratio: float = 0.44) -> Image.Image:
    """人物の下半身〜服領域の有彩色ピクセルの色相をシフトし、別キャラ差分を作る。"""
    base = im.convert("RGBA")
    arr = np.array(base).astype(np.float32)
    h, w = arr.shape[:2]
    y_cut = int(h * y_min_ratio)
    sub = arr[y_cut:] / 255.0
    rgb = sub[..., :3]
    mx = rgb.max(axis=-1)
    mn = rgb.min(axis=-1)
    df = mx - mn
    sat = np.where(mx > 0, df / (mx + 1e-6), 0.0)
    # 肌色を除外（R>G>B かつ高明度・橙肌トーン）
    is_skin = (rgb[..., 0] > 0.72) & (rgb[..., 1] > 0.50) & (rgb[..., 1] < 0.85) & (rgb[..., 2] < 0.72) & ((rgb[..., 0] - rgb[..., 2]) > 0.12)
    mask = (sub[..., 3] > 0.1) & (sat > sat_min) & (~is_skin)
    ys, xs = np.where(mask)
    for yy, xx in zip(ys, xs):
        r, g, b = rgb[yy, xx]
        hh, ss, vv = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        hh = (hh + hue_shift) % 1.0
        nr, ng, nb = colorsys.hsv_to_rgb(hh, ss, vv)
        arr[y_cut + yy, xx, 0] = nr * 255.0
        arr[y_cut + yy, xx, 1] = ng * 255.0
        arr[y_cut + yy, xx, 2] = nb * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def compose_held_prop(char_im: Image.Image, prop_im: Image.Image, x_ratio: float = 0.72, y_ratio: float = 0.58, prop_w_ratio: float = 0.34, angle: float = -12.0) -> Image.Image:
    """キャラ画像の上に手持ち小道具（警察手帳・スマホ・名刺・レシート等）を自然合成する。"""
    base = char_im.convert("RGBA")
    pr = prop_im.convert("RGBA")
    tw = max(40, int(base.width * prop_w_ratio))
    th = max(40, int(pr.height * (tw / pr.width)))
    pr = pr.resize((tw, th), Image.Resampling.LANCZOS)
    if angle:
        pr = pr.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
    px = int(base.width * x_ratio - pr.width / 2)
    py = int(base.height * y_ratio - pr.height / 2)
    canvas = Image.new("RGBA", base.size, (0, 0, 0, 0))
    canvas.paste(pr, (px, py), pr)
    return Image.alpha_composite(base, canvas)
