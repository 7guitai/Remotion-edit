"""Episode 5: 2ch伝説「深夜2時の騒音」無言で撃退 (`noise-playlist-v3-short`) 生成スクリプト。

  .venv/bin/python scripts/props/make_v3_noise.py

生成物:
  - public/story/v3_ir/noise_*.png     (19点 <= 20点アサーション)
  - public/story/v3_props/noise_*.png  (PIL表情差分・色変え・手持ち小道具・計測スマホ・マグカップ)
  - src/episodes/noise-playlist-v3-short.json
"""
from __future__ import annotations

import colorsys
import io
import json
import re
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from sprite_fx import (  # noqa: E402
    add_blush_tears,
    add_gloom_forehead,
    add_smug_overlay,
    add_swirly_eyes,
    compose_held_prop,
    tint_clothes,
    upscale_crisp,
)

V3_IR = ROOT / "public" / "story" / "v3_ir"
V3_PROPS = ROOT / "public" / "story" / "v3_props"
SE_DIR = ROOT / "public" / "se"
EP_OUT = ROOT / "src" / "episodes" / "noise-playlist-v3-short.json"

FONT_BOLD = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")

ID = "noise-playlist-v3-short"

# 19 unique Irasutoya sprites (<= 20 strict limit)
IRASUTOYA_URLS = {
    # 俺 (noise_ore): 8 sprites
    "noise_ore_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEg_B4OvI3_qIWqYGuxvDhACWMnjkHT5UJDV3evezf81P_IBwE2p28YYMDw5LHn-tC84P4dMy2GWYTd-j77HarccHN6iNyvZJ5QBiNMRTIAN5jFMkUlu8I2AX1ZP_q7vWGpz6KdrrjCwT6A/s1600/business01_laugh.png",
    "noise_ore_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjNZa7ijupIB1glzdfPBDcjiYSmA5vivkbKmqryJ9C11F00i6aifmrQbVGFJcJBgN9SnkUMuQsor8OqrhFv6cc7Qc6_gBEHZjOgV457XveJw0jakqDI2_boGirQKY4h1DpFj4S-tddLG4k/s1600/business02_angry.png",
    "noise_ore_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjZF-DUamQz_w6Ka5SzD9j_nEZOCUNjj-9usKhQuMsLxDgSSuA-DjBL0DYoGlmoQRscUZGjKt2hAfWG35hHD9Q9o5GO8mnfhzFQTs98artL1CtFPm9neu6lfevfnjT-P_Vwkfl3MWpIMs8/s1600/business03_smile.png",
    "noise_ore_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiSLtP9FqUGfRPLB6E1lhRPQWKcoXM34FAP2rgphyphenhyphenVV73zlet3TYel13o29e1684uteT1FeqBBfRCjxRU7xTe13nMz-cq8ol8I5jVWfly4-0I4L08tdZsVjMRXhnDPu32UyXVES2cgrFOY/s1600/business04_cry.png",
    "noise_ore_idea.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEg9dDMsn4uGMvgVDo4dYBpeuq39kLtdCYlda2WLmbfl07aR3ZL_1AdETrAy5IUNbCwQxpRMzgskrwttZSIJT-hX5F0AaVdQTOSaYb4KAs6eyPMdvztSmuiPNoLEa5KW1U8q_bQ3WSYbSmM/s1600/business_idea.png",
    "noise_ore_shock.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgqz_jAtSWozeBba6Vo5En9hAQdyVaSz7OskjmbaJwm7HfjWZdx5Wvm7kBdpRh31CaCj_jJGVsMv579JPaiOllFeCiIbzGTY4TaaOSIL-7aMHYs4bj9df8Vla4gsD_pUVod6wzBWZKNwqY/s1600/business_shock.png",
    "noise_ore_surprise.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEj7ApX5YhnMCozyhYV5Jj8PksTW0mgcVntcfzP4f4yabEFzdN9VgUl1tO-9hLVnZwJkwJD1HGE66-p4CZdc7y_8uacyjmOlvGZkD6BUrcrwtxkzDXDg8qLNFfh-dG0kz6qffj9-pk8Tpvs/s1600/business_surprise.png",
    "noise_ore_think.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgG7bZctstFvNX1yeJ0TStyppkRdWA0w98QmyvpOOW50w9gnF-FmyjrAVRVOHuIiKpCyAagn4C5KTe6DFzvqHMkiimzQrOlccJ_SLyrOHBdrEreZNYiFVhZdAj1sdA5xn9_sKlYhlTUy2s/s1600/business_think.png",
    # 親友 (noise_friend): 4 sprites
    "noise_friend_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEipmtXLlGhw07IH2hfkbvfWIpcKk6nQo9evxh_07CPcJgkLqASpqFaFgOYgl3Afa-9lKZZjBmvjh3tUDBBLWUt7UucGyuq25xQgfWI8fRAqvMD4de8NbXiU-kQVCq-dsHS9bpDZYnpZBsU/s1600/man01_laugh.png",
    "noise_friend_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiHfXwr4z1ap6YyTYRP1fKrUCbqMF0oiYGz9QlIVwlU5Ojpx3Qd_xbz9WCuc-2M2JKWubeg1wDcwmqwmK8S8Sane0WZ1ftr4_Q3OrhfZmfev11Pb5744PwCO4WwX1-mBI7zX-3iM4fR5_U/s1600/man03_smile.png",
    "noise_friend_idea.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjxuBSqyjaz49eqtpb4-6TCQx5yccKp5B7cL9ox8-riMVpJ0xJ8_CnV7x33LovlgCAmvZhtdrdDoFdDg_7-2JgLu1adZJdwtpBYg54wzhHemGQ0vC8MTj5WQS3jHkwXR6jSTnOma3fkLZg/s1600/man_idea.png",
    "noise_friend_think.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjszv9Z2r12jZIoYlkfxYAosCS5eGqTiau4NuMGz2kJoiO9zsAZsigPltckbv645pW-ze2QYuFnqFVds6X6-8uazI9aPflVIymyKmta2X8OVHy7G10BEgW9S2krDkDTl2bhrIzpquIX3WY/s1600/man_think.png",
    # 騒音女 (noise_gal): 4 sprites
    "noise_gal_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjg5NDInAkC6Uo6IhjzfhklyrsJhTdguhpgNxKcxCAPiz15FkJFo3qb8pNezOuHBTXZyAwce7VYPFDFXDFw-YRhE0fpqCuWFasuh8CSbnnXavcjiyljADf5CgKdvdh-EX13hDJaM57INiuq/s1600/izakaya_woman1_smile.png",
    "noise_gal_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEi8xKDpaKsHNj5nX8o55r3wkZRyOP3GMj8PAULNRZflmriKVOWLMcr_DCvKFlcesn6A8bNzzmUOWXIEcE0fyAj9WT-c9kW7WSFFjM8ByDHVNdUB3Ag-pMsn0FMiQVHCPSYYdxEuzmRdMxk-/s1600/izakaya_woman2_angry.png",
    "noise_gal_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhG1SMk6sxWzgtyzF_vegW4o2hUWl9Sg4fkY4PmhCcsXw91XPrevWjUe1Js4_Z3zSdlPz9Dps5GP9hREH5djnEJ0h6AQ37R_Ccrv7npX4uWgdqEjLyz3NRaEj30mraJ6Hjqc438KXozEA4j/s1600/izakaya_woman3_cry.png",
    "noise_gal_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhmnfuHKGfwZYCT8zhU0VEKCyyNSiXUsn8ew1byd5L668Mrfh4Be3Cn56eTEORCP05-yYrnKk1MsKSZu2d2jIsXHDSYTowQ97cGH1hBiuTd-cs9sG7eSObYAp1oI7gDiBOlIrfxk02FBNdd/s1600/izakaya_woman4_laugh.png",
    # 騒音男 (noise_guy): 3 sprites
    "noise_guy_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiDopEEXQUslDFE0S0HFC7o7zmtNrcHDNKP-YSjAXGox-BvEkjLXBcv8nCpkkd1C03reLq3sjx3e6PGyJ8GaCODoeVV7WgaMKlFG-4oZuaALc3rQUdC0g1zCEo0Y55sR_Yl8gYIWQUBhRu0/s1600/writing_man2_angry.png",
    "noise_guy_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgLqB7oT9H-Akr_w2hpwI0YxZcv9lWGtMC5trBqT60-TMBjB2YlvrYyAReGWWwMahZgkoeM6UJmU8KIzW150k4_BVkIbLa4slLhEiAjm8VvUuof5C-MOmDv-F_oyyyVi2zbGypAnDKF1vFt/s1600/writing_man3_cry.png",
    "noise_guy_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjUORMvuvLPgQdxeHeKRQh2jKZ6eorFd-APmZGCE7KRyomXediPgeoMD0nZ5lCNxhqmtPgrxTQMY-eBdSFC5bWz7Q-CbF_kCs4McRMaST06_uyljlqUSlZJUgU2n18zeXaBrixIqfdziYAn/s1600/writing_man4_laugh.png",
}


def download_irasutoya() -> int:
    V3_IR.mkdir(parents=True, exist_ok=True)
    for fname, url in IRASUTOYA_URLS.items():
        dst = V3_IR / fname
        if not dst.exists() or dst.stat().st_size < 5000:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
            im = Image.open(io.BytesIO(data)).convert("RGBA")
            im = upscale_crisp(im, 900)
            im.save(dst)
        else:
            im = Image.open(dst).convert("RGBA")
            if im.width < 900:
                im = upscale_crisp(im, 900)
                im.save(dst)
    count = len(list(V3_IR.glob("noise_*.png")))
    assert count <= 20, f"Irasutoya count {count} exceeds 20!"
    assert count == len(IRASUTOYA_URLS), f"Expected {len(IRASUTOYA_URLS)}, got {count}"
    print(f"[v3_ir] ready: {count} unique Irasutoya sprites (<= 20 OK)")
    return count


def make_phone_db() -> Image.Image:
    """PIL小道具: 74 dB 騒音計測中のスマホ (noise_phone_db.png)。"""
    S = 2
    W, H = 560, 1020
    pad = 24 * S
    im = Image.new("RGBA", (W * S + pad * 2, H * S + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = pad, pad, pad + W * S, pad + H * S
    d.rounded_rectangle([x0, y0, x1, y1], 68 * S, fill=(44, 48, 60, 255), outline=(45, 34, 28, 255), width=9 * S)
    sx0, sy0, sx1, sy1 = x0 + 26 * S, y0 + 56 * S, x1 - 26 * S, y1 - 56 * S
    d.rounded_rectangle([sx0, sy0, sx1, sy1], 40 * S, fill=(22, 26, 38, 255))
    cx = (sx0 + sx1) // 2
    d.rounded_rectangle([cx - 55 * S, y0 + 24 * S, cx + 55 * S, y0 + 36 * S], 6 * S, fill=(22, 24, 30, 255))

    f_rec = ImageFont.truetype(FONT_BOLD, 34 * S)
    f_time = ImageFont.truetype(FONT_BOLD, 46 * S)
    f_db = ImageFont.truetype(FONT_BOLD, 128 * S)
    f_sub = ImageFont.truetype(FONT_BOLD, 38 * S)

    d.ellipse([sx0 + 32 * S, sy0 + 38 * S, sx0 + 60 * S, sy0 + 66 * S], fill=(255, 42, 66, 255))
    d.text((sx0 + 72 * S, sy0 + 52 * S), "REC", font=f_rec, fill=(255, 90, 110, 255), anchor="lm")
    d.text((sx1 - 30 * S, sy0 + 52 * S), "02:14", font=f_time, fill=(190, 210, 245, 255), anchor="rm")

    card_y0, card_y1 = sy0 + 130 * S, sy0 + 510 * S
    d.rounded_rectangle([sx0 + 24 * S, card_y0, sx1 - 24 * S, card_y1], 28 * S, fill=(255, 250, 246, 255), outline=(255, 52, 74, 255), width=6 * S)
    d.text((cx, card_y0 + 72 * S), "騒音計測", font=f_sub, fill=(40, 44, 58, 255), anchor="mm")
    d.text((cx, card_y0 + 215 * S), "74 dB", font=f_db, fill=(232, 16, 36, 255), anchor="mm")
    bx0, bx1 = sx0 + 54 * S, sx1 - 54 * S
    by0, by1 = card_y0 + 310 * S, card_y0 + 344 * S
    d.rounded_rectangle([bx0, by0, bx1, by1], 17 * S, fill=(225, 228, 236, 255))
    d.rounded_rectangle([bx0, by0, bx0 + int((bx1 - bx0) * 0.86), by1], 17 * S, fill=(238, 24, 48, 255))

    heights = [30, 65, 95, 50, 120, 85, 130, 70, 110, 60, 88, 42]
    bar_w = 24 * S
    gap = 12 * S
    total_bw = len(heights) * bar_w + (len(heights) - 1) * gap
    wx0 = cx - total_bw // 2
    wy_mid = sy1 - 210 * S
    for i, bh in enumerate(heights):
        bx = wx0 + i * (bar_w + gap)
        col = (255, 56, 78, 255) if bh >= 85 else (255, 175, 45, 255)
        d.rounded_rectangle([bx, wy_mid - bh * S // 2, bx + bar_w, wy_mid + bh * S // 2], 8 * S, fill=col)

    d.rounded_rectangle([sx0 + 36 * S, sy1 - 108 * S, sx1 - 36 * S, sy1 - 32 * S], 22 * S, fill=(232, 24, 48, 255))
    d.text((cx, sy1 - 70 * S), "証拠ログ保存", font=f_sub, fill=(255, 255, 255, 255), anchor="mm")

    out = im.resize((im.width // S, im.height // S), Image.Resampling.LANCZOS)
    out.save(V3_PROPS / "noise_phone_db.png")
    return out


def make_coffee() -> Image.Image:
    """PIL小道具: ほっと一息コーヒーマグ (noise_coffee.png)。"""
    W, H = 560, 560
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    line = (78, 56, 44, 255)
    for sx in (210, 275, 340):
        pts = [(sx + 16 * np.sin(t / 7.0), 185 - t * 2.0) for t in range(0, 62)]
        d.line(pts, fill=(245, 245, 240, 210), width=12, joint="curve")
    d.rounded_rectangle([350, 255, 480, 405], 55, outline=line, width=26)
    d.rounded_rectangle([356, 267, 468, 393], 44, outline=(255, 246, 224, 255), width=12)
    d.rounded_rectangle([120, 215, 400, 470], 48, fill=(255, 248, 232, 255), outline=line, width=9)
    d.rectangle([128, 318, 392, 372], fill=(72, 168, 132, 255))
    d.ellipse([120, 195, 400, 255], fill=(116, 68, 38, 255), outline=line, width=8)
    d.ellipse([155, 210, 290, 235], fill=(148, 92, 54, 255))
    im.save(V3_PROPS / "noise_coffee.png")
    return im


def make_ore_smug(base: Image.Image) -> Image.Image:
    """俺のメガネ内に収まるジト目ニヤリ顔 (add_smug_overlay 使用 + フレーム保持)。"""
    up = upscale_crisp(base, 900).copy()
    arr = np.array(up)
    ys, xs = np.where(arr[..., 3] > 30)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    bw, bh = x1 - x0, y1 - y0
    cx = (x0 + x1) // 2

    cheek = arr[y0 + int(bh * 0.50):y0 + int(bh * 0.55), cx - 30:cx + 30, :3]
    skin = tuple(int(v) for v in np.median(cheek.reshape(-1, 3), axis=0))

    glass_y0 = y0 + int(bh * 0.275)
    glass_y1 = y0 + int(bh * 0.435)
    rim_arr = np.zeros_like(arr)
    sub = arr[glass_y0:glass_y1]
    dark = (sub[..., 3] > 100) & (sub[..., :3].mean(axis=-1) < 95)
    ey = y0 + int(bh * 0.348)
    dx = int(bw * 0.150)
    yy_grid, xx_grid = np.ogrid[glass_y0:glass_y1, :up.width]
    in_pupil_L = ((xx_grid - (cx - dx)) ** 2 + (yy_grid - ey) ** 2) < (bw * 0.052) ** 2
    in_pupil_R = ((xx_grid - (cx + dx)) ** 2 + (yy_grid - ey) ** 2) < (bw * 0.052) ** 2
    rim_mask = dark & (~in_pupil_L) & (~in_pupil_R)
    rim_arr[glass_y0:glass_y1][rim_mask] = sub[rim_mask]
    rim_layer = Image.fromarray(rim_arr, "RGBA")

    clean = up.copy()
    cd = ImageDraw.Draw(clean)
    for sx in (-1, 1):
        ex = cx + sx * dx
        cd.ellipse([ex - bw * 0.068, ey - bw * 0.075, ex + bw * 0.068, ey + bw * 0.055], fill=skin + (255,))
    smug = add_smug_overlay(clean, eye_center_y_ratio=0.352, eye_dx_ratio=0.149, r_ratio=0.048)
    return Image.alpha_composite(smug, rim_layer)


def tint_gal_flashy(im: Image.Image) -> Image.Image:
    """騒音女: tint_clothes(hue_shift=0.82, y_min_ratio=0.595) + 帽子＆黒Tシャツを派手なマゼンタ/パープル系へ。"""
    base = tint_clothes(upscale_crisp(im, 900), hue_shift=0.82, y_min_ratio=0.595)
    arr = np.array(base).astype(np.float32)
    h, _w = arr.shape[:2]
    rgb = arr[..., :3] / 255.0
    a = arr[..., 3] / 255.0

    y_hat = int(h * 0.255)
    hat_rgb = rgb[:y_hat]
    hat_a = a[:y_hat]
    is_hat = (hat_a > 0.1) & ((hat_rgb[..., 2] - hat_rgb[..., 0]) > 0.08)
    hy, hx = np.where(is_hat)
    for yy, xx in zip(hy, hx):
        r, g, b = hat_rgb[yy, xx]
        hh, ss, vv = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        nhh = 0.84
        nss = min(1.0, max(0.55, ss * 1.15))
        nvv = min(0.85, vv * 1.25)
        nr, ng, nb = colorsys.hsv_to_rgb(nhh, nss, nvv)
        arr[yy, xx, 0] = nr * 255.0
        arr[yy, xx, 1] = ng * 255.0
        arr[yy, xx, 2] = nb * 255.0

    y_sh = int(h * 0.595)
    sh_rgb = rgb[y_sh:]
    sh_a = a[y_sh:]
    lum = sh_rgb.mean(axis=-1)
    is_shirt = (sh_a > 0.1) & (lum < 0.36) & ((sh_rgb[..., 2] - sh_rgb[..., 0]) >= -0.015)
    sy, sx = np.where(is_shirt)
    for yy, xx in zip(sy, sx):
        v = float(lum[yy, xx])
        k = max(0.25, min(1.0, v / 0.22))
        arr[y_sh + yy, xx, 0] = min(255.0, 156.0 * k)
        arr[y_sh + yy, xx, 1] = min(255.0, 44.0 * k)
        arr[y_sh + yy, xx, 2] = min(255.0, 144.0 * k)

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def tint_guy_sweater(im: Image.Image) -> Image.Image:
    """騒音男: tint_clothes(hue_shift=0.35) を首元の青い襟三角まで綺麗に適用（赤い口は除外）。"""
    up = upscale_crisp(im, 900)
    out = tint_clothes(up, hue_shift=0.35, y_min_ratio=0.57)
    arr = np.array(out).astype(np.float32)
    h, _w = arr.shape[:2]
    y0, y1 = int(h * 0.535), int(h * 0.575)
    sub = arr[y0:y1] / 255.0
    rgb = sub[..., :3]
    mx = rgb.max(axis=-1)
    mn = rgb.min(axis=-1)
    sat = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0.0)
    # 青色の肩襟のみ (B > R) をシームレスにシフト
    is_collar = (sub[..., 3] > 0.1) & (sat > 0.22) & ((rgb[..., 2] - rgb[..., 0]) > 0.06)
    ys, xs = np.where(is_collar)
    for yy, xx in zip(ys, xs):
        r, g, b = rgb[yy, xx]
        hh, ss, vv = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        nr, ng, nb = colorsys.hsv_to_rgb((hh + 0.35) % 1.0, ss, vv)
        arr[y0 + yy, xx, 0] = nr * 255.0
        arr[y0 + yy, xx, 1] = ng * 255.0
        arr[y0 + yy, xx, 2] = nb * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def build_props() -> None:
    V3_PROPS.mkdir(parents=True, exist_ok=True)
    phone_im = make_phone_db()
    coffee_im = make_coffee()

    ore_smile = Image.open(V3_IR / "noise_ore_smile.png").convert("RGBA")
    ore_cry = Image.open(V3_IR / "noise_ore_cry.png").convert("RGBA")
    ore_shock = Image.open(V3_IR / "noise_ore_shock.png").convert("RGBA")

    ore_smug = make_ore_smug(ore_smile)
    ore_smug.save(V3_PROPS / "noise_ore_smug.png")

    ore_gloom = add_gloom_forehead(upscale_crisp(ore_cry, 900), top_ratio=0.0, bot_ratio=0.38)
    ore_gloom.save(V3_PROPS / "noise_ore_gloom.png")

    ore_shock_gloom = add_gloom_forehead(upscale_crisp(ore_shock, 900), top_ratio=0.0, bot_ratio=0.38)
    ore_shock_gloom.save(V3_PROPS / "noise_ore_shock_gloom.png")

    ore_phone = compose_held_prop(ore_smile, phone_im, x_ratio=0.80, y_ratio=0.72, prop_w_ratio=0.36, angle=-10.0)
    ore_phone.save(V3_PROPS / "noise_ore_phone.png")

    ore_smug_phone = compose_held_prop(ore_smug, phone_im, x_ratio=0.80, y_ratio=0.72, prop_w_ratio=0.36, angle=-10.0)
    ore_smug_phone.save(V3_PROPS / "noise_ore_smug_phone.png")

    ore_coffee = compose_held_prop(ore_smug, coffee_im, x_ratio=0.78, y_ratio=0.76, prop_w_ratio=0.38, angle=6.0)
    ore_coffee.save(V3_PROPS / "noise_ore_coffee.png")

    for expr in ("laugh", "smile", "idea", "think"):
        im = Image.open(V3_IR / f"noise_friend_{expr}.png").convert("RGBA")
        out = tint_clothes(upscale_crisp(im, 900), hue_shift=0.72, y_min_ratio=0.68)
        out.save(V3_PROPS / f"noise_friend_{expr}.png")

    for expr in ("smile", "angry", "cry", "laugh"):
        im = Image.open(V3_IR / f"noise_gal_{expr}.png").convert("RGBA")
        out = tint_gal_flashy(im)
        out.save(V3_PROPS / f"noise_gal_{expr}.png")
    gal_cry_tinted = Image.open(V3_PROPS / "noise_gal_cry.png").convert("RGBA")
    gal_panic = add_swirly_eyes(gal_cry_tinted, eye_center_y_ratio=0.405, eye_dx_ratio=0.130, r_ratio=0.062)
    gal_panic = add_blush_tears(gal_panic, cheek_y_ratio=0.47, tear=False)
    gal_panic.save(V3_PROPS / "noise_gal_panic.png")

    for expr in ("angry", "cry", "laugh"):
        im = Image.open(V3_IR / f"noise_guy_{expr}.png").convert("RGBA")
        out = tint_guy_sweater(im)
        out.save(V3_PROPS / f"noise_guy_{expr}.png")
    guy_cry_tinted = Image.open(V3_PROPS / "noise_guy_cry.png").convert("RGBA")
    guy_panic = add_swirly_eyes(guy_cry_tinted, eye_center_y_ratio=0.369, eye_dx_ratio=0.145, r_ratio=0.056)
    guy_panic = add_gloom_forehead(guy_panic, top_ratio=0.0, bot_ratio=0.33)
    guy_panic.save(V3_PROPS / "noise_guy_panic.png")

    guy_angry_tinted = Image.open(V3_PROPS / "noise_guy_angry.png").convert("RGBA")
    guy_gloom = add_gloom_forehead(guy_angry_tinted, top_ratio=0.0, bot_ratio=0.33)
    guy_gloom.save(V3_PROPS / "noise_guy_gloom.png")

    print(f"[v3_props] generated {len(list(V3_PROPS.glob('noise_*.png')))} files")


# ---------- 台本・レイヤー組み立て ----------
_SRC_W_CACHE: dict[str, int] = {}
_SRC_H_CACHE: dict[str, int] = {}


def _dims(rel_src: str) -> tuple[int, int]:
    if rel_src not in _SRC_W_CACHE:
        p = ROOT / "public" / "story" / rel_src
        assert p.exists(), f"Missing sprite/prop: {p}"
        with Image.open(p) as im:
            _SRC_W_CACHE[rel_src] = im.width
            _SRC_H_CACHE[rel_src] = im.height
    return _SRC_W_CACHE[rel_src], _SRC_H_CACHE[rel_src]


def ch(
    rel_src: str,
    x: int = 540,
    w: int = 840,
    y: int | None = None,
    anim: str = "breathe",
    enter: str = "none",
    speaking: bool = False,
    flip: bool = False,
    at: float | None = None,
) -> dict:
    sw, sh = _dims(rel_src)
    if y is None:
        # 足元/裾が画面下端(1920)に綺麗に接する位置（最低 y >= 720）
        h = round(sh * w / sw)
        y = max(720, 1924 - h)
    d: dict = {
        "src": rel_src,
        "x": x,
        "y": y,
        "w": w,
        "srcW": sw,
        "char": True,
        "enter": enter,
        "anim": anim,
    }
    if speaking:
        d["speaking"] = True
    if flip:
        d["flip"] = True
    if at is not None:
        d["at"] = at
    return d


def prop_layer(
    rel_src: str,
    x: int = 540,
    y: int = 920,
    w: int = 440,
    rot: float = 0,
    enter: str = "pop",
    anim: str = "float",
    at: float | None = None,
    outline: bool = True,
) -> dict:
    sw, _ = _dims(rel_src)
    d: dict = {
        "src": rel_src,
        "x": x,
        "y": y,
        "w": w,
        "srcW": sw,
        "char": False,
        "outline": outline,
        "enter": enter,
        "anim": anim,
    }
    if rot:
        d["rot"] = rot
    if at is not None:
        d["at"] = at
    return d


# 背景
BG_NIGHT = "v3_bg/apartment_night.jpg"
BG_OFFICE = "v3_bg/office_day.jpg"

# キャラパス
ORE_SMILE = "v3_ir/noise_ore_smile.png"
ORE_LAUGH = "v3_ir/noise_ore_laugh.png"
ORE_ANGRY = "v3_ir/noise_ore_angry.png"
ORE_CRY = "v3_ir/noise_ore_cry.png"
ORE_IDEA = "v3_ir/noise_ore_idea.png"
ORE_SHOCK = "v3_ir/noise_ore_shock.png"
ORE_SURPRISE = "v3_ir/noise_ore_surprise.png"
ORE_THINK = "v3_ir/noise_ore_think.png"
ORE_SMUG = "v3_props/noise_ore_smug.png"
ORE_GLOOM = "v3_props/noise_ore_gloom.png"
ORE_SHOCK_GLOOM = "v3_props/noise_ore_shock_gloom.png"
ORE_PHONE = "v3_props/noise_ore_phone.png"
ORE_SMUG_PHONE = "v3_props/noise_ore_smug_phone.png"
ORE_COFFEE = "v3_props/noise_ore_coffee.png"

FR_LAUGH = "v3_props/noise_friend_laugh.png"
FR_SMILE = "v3_props/noise_friend_smile.png"
FR_IDEA = "v3_props/noise_friend_idea.png"
FR_THINK = "v3_props/noise_friend_think.png"

GAL_SMILE = "v3_props/noise_gal_smile.png"
GAL_ANGRY = "v3_props/noise_gal_angry.png"
GAL_CRY = "v3_props/noise_gal_cry.png"
GAL_LAUGH = "v3_props/noise_gal_laugh.png"
GAL_PANIC = "v3_props/noise_gal_panic.png"

GUY_ANGRY = "v3_props/noise_guy_angry.png"
GUY_CRY = "v3_props/noise_guy_cry.png"
GUY_LAUGH = "v3_props/noise_guy_laugh.png"
GUY_PANIC = "v3_props/noise_guy_panic.png"
GUY_GLOOM = "v3_props/noise_guy_gloom.png"

PHONE_DB = "v3_props/noise_phone_db.png"


def cut(
    cap: str,
    text: str,
    speech: str,
    speaker: int,
    layers: list[dict],
    bg: str | None = BG_NIGHT,
    bg_blur: bool = False,
    fx: str | None = None,
    fx_color: str | None = None,
    marks: list[dict] | None = None,
    card: dict | None = None,
    se: str | list[tuple[str, float, float]] | tuple[str, float] | None = None,
    shot: str = "bust",
    camera: str | None = None,
    flash: bool = False,
    speed: float = 1.24,
    pitch: float | None = None,
    intonation: float | None = None,
    hold: float | None = None,
) -> dict:
    plain = text.replace("**", "")
    lines = plain.split("\n")
    max_line = max(len(ln) for ln in lines)
    total_chars = len(plain.replace("\n", ""))
    assert max_line <= 9, f"1行9字超え ({max_line}): {text!r}"
    assert total_chars <= 16, f"1カット16字超え ({total_chars}): {text!r}"

    s: dict = {
        "type": "story",
        "cap": cap,
        "text": text,
        "speech": speech,
        "seconds": 1.4,
        "speaker": speaker,
        "speed": speed,
        "layers": layers,
        "shot": shot,
    }
    if bg:
        s["bg"] = bg
    if bg_blur:
        s["bgBlur"] = True
    if fx:
        s["fx"] = fx
    if fx_color:
        s["fxColor"] = fx_color
    if marks:
        s["marks"] = marks
    if card:
        s["card"] = card
    if camera:
        s["camera"] = camera
    if flash:
        s["flash"] = True
    if pitch is not None:
        s["pitch"] = pitch
    if intonation is not None:
        s["intonation"] = intonation
    if hold is not None:
        s["hold"] = hold
    if se:
        if isinstance(se, str):
            assert (SE_DIR / se).exists(), f"Missing SE: {se}"
            s["se"] = {"file": se, "at": 0, "volume": 0.65}
        elif isinstance(se, tuple):
            assert (SE_DIR / se[0]).exists(), f"Missing SE: {se[0]}"
            s["se"] = {"file": se[0], "at": 0, "volume": se[1]}
        elif isinstance(se, list):
            arr = []
            for f, at, vol in se:
                assert (SE_DIR / f).exists(), f"Missing SE: {f}"
                arr.append({"file": f, "at": at, "volume": vol})
            s["se"] = arr
    return s


def build_slides() -> list[dict]:
    slides = [
        # --- 0s フック (0-1) ---
        cut(
            "blue",
            "深夜2時の爆音\nもう限界だ…",
            "しんやにじのばくおんもうげんかい",
            13,
            [ch(ORE_GLOOM, x=540, w=820, anim="tremble", speaking=True)],
            bg=BG_NIGHT,
            marks=[
                {"type": "gloomMask", "x": 540, "y": 1030, "size": 250},
                {"type": "wavy", "x": 540, "y": 1240, "size": 95},
            ],
            se=("door-dondon1.mp3", 0.72),
            shot="hook",
            intonation=0.9,
        ),
        cut(
            "navy",
            "毎晩のように\n天井が揺れる",
            "まいばんてんじょうがゆれる",
            13,
            [ch(ORE_SHOCK_GLOOM, x=540, w=840, anim="shake", speaking=True)],
            bg=BG_NIGHT,
            fx="darkVignette",
            marks=[{"type": "shockWedges", "x": 540, "y": 825, "size": 170}],
            se=("anxiety-piano1.mp3", 0.55),
            shot="bust",
        ),
        # --- Peak 1: 騒音カップル (2-10) ---
        cut(
            "navy",
            "上階203号室\n騒音カップル",
            "うえのにーまるさんそうおんカップル",
            13,
            [ch(GAL_LAUGH, x=295, w=680, anim="laugh"), ch(GUY_LAUGH, x=785, w=680, anim="laugh")],
            bg=BG_NIGHT,
            shot="panR",
        ),
        cut(
            "pink",
            "音楽ガンガン\n最高じゃん♪",
            "おんがくガンガンさいこうじゃん",
            6,
            [ch(GAL_LAUGH, x=540, w=840, anim="laugh", speaking=True)],
            bg=BG_NIGHT,
            fx="burstYellow",
            marks=[{"type": "sparkle", "x": 820, "y": 900, "size": 95}],
            se=("stupid1.mp3", 0.55),
            shot="face",
            intonation=1.35,
        ),
        cut(
            "red",
            "重低音マジ\nアガるわ〜",
            "じゅうていおんマジあがる",
            82,
            [ch(GUY_LAUGH, x=540, w=800, anim="wobble", speaking=True)],
            bg=BG_NIGHT,
            fx="burstYellow",
            shot="face",
            pitch=0.03,
            intonation=1.3,
        ),
        cut(
            "navy",
            "眠れず俺は\n注意しに行く",
            "ねむれずちゅういにいった",
            13,
            [ch(ORE_ANGRY, x=540, w=840, anim="nod", speaking=True)],
            bg=BG_NIGHT,
            se=("sceneswitch1.mp3", 0.55),
            shot="bust",
        ),
        cut(
            "blue",
            "深夜は少し\n静かにしろ",
            "しんやしずかにしてくれ",
            13,
            [ch(ORE_ANGRY, x=295, w=680, anim="lunge", speaking=True), ch(GAL_ANGRY, x=785, w=680, anim="breathe")],
            bg=BG_NIGHT,
            marks=[{"type": "anger", "x": 450, "y": 1140, "size": 100}],
            shot="panR",
        ),
        cut(
            "pink",
            "は？**生活音**だ\n普通だが？w",
            "はぁ？せいかつおんだふつうだが？",
            6,
            [ch(GAL_LAUGH, x=295, w=680, anim="laugh", speaking=True), ch(GUY_LAUGH, x=785, w=680, anim="wobble")],
            bg=BG_NIGHT,
            fx="burstRed",
            marks=[{"type": "anger", "x": 540, "y": 980, "size": 115}],
            se=("tsukkomi-1.mp3", 0.68),
            shot="anger",
            camera="shake",
            intonation=1.45,
        ),
        cut(
            "pink",
            "てか騒音の\n**証拠あんの？**w",
            "てかそうおんのしょうこあんの？",
            0,
            [ch(GAL_SMILE, x=540, w=860, anim="wobble", speaking=True)],
            bg=BG_NIGHT,
            fx="burstRed",
            marks=[{"type": "word", "x": 810, "y": 920, "size": 95, "text": "ニヤッ", "rot": 12}],
            se=("ban1.mp3", 0.65),
            shot="face",
            intonation=1.4,
        ),
        cut(
            "red",
            "神経質すぎw\nドア閉めろ",
            "しんけいしつすぎドアしめろ",
            82,
            [ch(GUY_LAUGH, x=540, w=820, anim="laugh", speaking=True)],
            bg=BG_NIGHT,
            fx="spiral",
            marks=[{"type": "word", "x": 820, "y": 890, "size": 100, "text": "ウザw", "rot": 10}],
            se=("text-impact2.mp3", 0.65),
            shot="face",
            pitch=0.03,
            intonation=1.35,
        ),
        cut(
            "navy",
            "揉めれば逆に\n報復される…",
            "もめればぎゃくにやられる",
            13,
            [ch(ORE_CRY, x=540, w=840, anim="sink", speaking=True)],
            bg=BG_NIGHT,
            fx="gloom",
            marks=[
                {"type": "gloomMask", "x": 540, "y": 1020, "size": 250},
                {"type": "sweat", "x": 770, "y": 1060, "size": 95},
            ],
            se=("despair1.mp3", 0.55),
            shot="bust",
        ),
        # --- 親友の助言 (11-16) ---
        cut(
            "navy",
            "翌日、職場で\n親友に相談",
            "よくじつしんゆうにそうだん",
            13,
            [ch(ORE_THINK, x=295, w=680, anim="nod", speaking=True), ch(FR_THINK, x=785, w=680, anim="breathe")],
            bg=BG_OFFICE,
            se=("sceneswitch1.mp3", 0.55),
            shot="panL",
        ),
        cut(
            "green",
            "「証拠あんの」\nと言ったのか",
            "しょうこあんのといったのか",
            3,
            [ch(FR_THINK, x=540, w=840, anim="nod", speaking=True)],
            bg=BG_OFFICE,
            shot="bust",
            speed=1.26,
        ),
        cut(
            "green",
            "**直接言うな。**\n**無言で詰ませろ！**",
            "ちょくせついうな。むごんでつませろ！",
            1,
            [ch(FR_IDEA, x=540, w=840, anim="jump", speaking=True)],
            bg=BG_OFFICE,
            fx="burstYellow",
            flash=True,
            marks=[
                {"type": "glint", "x": 740, "y": 930, "size": 85},
                {"type": "accent", "x": 540, "y": 820, "size": 175},
            ],
            se=("flash1.mp3", 0.72),
            shot="face",
            speed=1.26,
            intonation=1.35,
        ),
        cut(
            "blue",
            "えっ…無言で\n反撃だと？",
            "えっむごんではんげき？",
            13,
            [ch(ORE_SURPRISE, x=540, w=840, anim="tremble", speaking=True)],
            bg=BG_OFFICE,
            marks=[{"type": "question", "x": 830, "y": 860, "size": 135}],
            se=("surprise1.mp3", 0.6),
            shot="bust",
        ),
        cut(
            "green",
            "証拠を揃えて\n**アレ**を変えろ",
            "しょうこをそろえてあれをかえろ",
            7,
            [ch(FR_LAUGH, x=540, w=840, anim="wobble", speaking=True)],
            bg=BG_OFFICE,
            fx="shuchu",
            marks=[{"type": "glint", "x": 730, "y": 930, "size": 80}],
            se=("shakin1.mp3", 0.62),
            shot="face",
            speed=1.26,
            intonation=1.25,
        ),
        cut(
            "navy",
            "その夜から\n反撃開始だ",
            "そのよるから、はんげき、かいし",
            13,
            [ch(ORE_IDEA, x=540, w=840, anim="nod", speaking=True)],
            bg=BG_NIGHT,
            shot="bust",
        ),
        # --- Turn / Hack: 証拠ログ + Bluetooth名反撃 (17-25) ---
        cut(
            "navy",
            "毎晩の爆音を\nスマホで記録",
            "まいばんのばくおんをろくおん",
            13,
            [ch(ORE_PHONE, x=540, w=840, anim="nod", speaking=True)],
            bg=BG_NIGHT,
            marks=[{"type": "glint", "x": 780, "y": 1150, "size": 75}],
            se=("camera-shutter1.mp3", 0.62),
            shot="bust",
        ),
        cut(
            "navy",
            "**74デシベル**を\n管理会社へ",
            "ななじゅうよんデシベルをていしゅつ",
            13,
            [],
            bg=BG_NIGHT,
            bg_blur=True,
            card={
                "type": "playlist",
                "db": 74,
                "time": "02:14",
                "title": "深夜騒音証拠ログ",
                "tracks": [
                    {"title": "重低音クラブ曲", "detail": "203号室・日時録音一致", "duration": "74 dB", "highlight": True},
                    {"title": "男女の大声・足音", "detail": "壁振動動画 14日分", "duration": "71 dB"},
                ],
                "status": "管理会社＆大家へ提出完了",
                "x": 540,
                "y": 1220,
                "w": 960,
            },
            se=("warning1.mp3", 0.65),
            shot="still",
        ),
        cut(
            "blue",
            "さらに俺は\nスマホ設定へ",
            "さらにおれはスマホせっていへ",
            13,
            [ch(ORE_SMUG_PHONE, x=540, w=840, anim="nod", speaking=True)],
            bg=BG_NIGHT,
            marks=[{"type": "glint", "x": 730, "y": 950, "size": 78}],
            se=("message-display1.mp3", 0.6),
            shot="bust",
        ),
        cut(
            "blue",
            "Bluetooth\n**名前を変更**w",
            "ブルートゥースめいをへんこう",
            83,
            [ch(ORE_SMUG, x=540, w=840, anim="wobble", speaking=True)],
            bg=BG_NIGHT,
            fx="burstYellow",
            marks=[{"type": "glint", "x": 740, "y": 960, "size": 85}],
            se=("papa1.mp3", 0.6),
            shot="face",
            intonation=1.2,
        ),
        cut(
            "navy",
            "その夜2時\n奴らが動く",
            "そのよるにじやつらがうごく",
            13,
            [ch(GAL_SMILE, x=295, w=680, anim="bob"), ch(GUY_LAUGH, x=785, w=680, anim="nod")],
            bg=BG_NIGHT,
            shot="panR",
        ),
        cut(
            "pink",
            "スピーカー\nどれだっけ？",
            "スピーカーどれだっけ？",
            0,
            [ch(GAL_SMILE, x=540, w=840, anim="sway", speaking=True)],
            bg=BG_NIGHT,
            marks=[{"type": "question", "x": 820, "y": 860, "size": 125}],
            se=("mobile-phone-pickup1.mp3", 0.65),
            shot="bust",
        ),
        cut(
            "navy",
            "画面に出た\n**この表示**！",
            "がめんにでたこのひょうじ！",
            13,
            [],
            bg=BG_NIGHT,
            bg_blur=True,
            flash=True,
            card={
                "type": "document",
                "docType": "card",
                "header": "Bluetooth 接続可能デバイス",
                "subheader": "02:15",
                "lines": [
                    {"label": "検出", "text": "203号室_深夜2時騒音\n管理会社へ提出済", "accent": True},
                    {"label": "状態", "text": "録音14日分 共有中"},
                ],
                "stamp": "提出済",
                "x": 540,
                "y": 1200,
                "w": 960,
            },
            se=("emergency-alert1.mp3", 0.68),
            shot="still",
        ),
        cut(
            "pink",
            "えっ…何これ\n**提出済**！？",
            "えっなにこれていしゅつずみ！？",
            36,
            [ch(GAL_PANIC, x=540, w=840, anim="tremble", speaking=True)],
            bg=BG_NIGHT,
            fx="spiralBlue",
            marks=[
                {"type": "shockWedges", "x": 540, "y": 820, "size": 165},
                {"type": "sweat", "x": 790, "y": 980, "size": 95},
            ],
            se=("shock3.mp3", 0.7),
            shot="face",
            intonation=1.35,
        ),
        cut(
            "red",
            "俺らの曲まで\nバレてる！？",
            "おれらのきょくまでバレてる！？",
            85,
            [ch(GUY_PANIC, x=540, w=800, anim="tremble", speaking=True)],
            bg=BG_NIGHT,
            fx="spiralBlue",
            marks=[
                {"type": "shock", "x": 540, "y": 790, "size": 130},
                {"type": "wavy", "x": 540, "y": 1180, "size": 95},
            ],
            se=("shock4.mp3", 0.68),
            shot="face",
            pitch=0.03,
            intonation=1.4,
        ),
        # --- Peak 2: 規約違反発覚＆退去通告 (26-35) ---
        cut(
            "navy",
            "さらに大家が\n規約を調査",
            "さらにおおやがきやくをちょうさ",
            13,
            [ch(ORE_SMUG, x=540, w=840, anim="nod", speaking=True)],
            bg=BG_NIGHT,
            fx="shuchu",
            marks=[{"type": "glint", "x": 740, "y": 950, "size": 85}],
            se=("flash2.mp3", 0.65),
            shot="bust",
        ),
        cut(
            "green",
            "実はあの男\n**無断同棲**だ",
            "じつはあのおとこむだんどうせいだ",
            7,
            [ch(FR_LAUGH, x=540, w=840, anim="nod", speaking=True)],
            bg=BG_OFFICE,
            fx="shuchu",
            marks=[{"type": "exclaim", "x": 820, "y": 870, "size": 125}],
            shot="bust",
            speed=1.26,
        ),
        cut(
            "navy",
            "しかも深夜の\n音響も禁止",
            "しかもしんやのおんきょうもきんし",
            13,
            [ch(GUY_GLOOM, x=540, w=800, anim="sink", speaking=True)],
            bg=BG_NIGHT,
            fx="darkVignette",
            marks=[{"type": "gloomLines", "x": 540, "y": 1150, "size": 110}],
            se=("doon1.mp3", 0.68),
            shot="bust",
        ),
        cut(
            "navy",
            "翌朝ポストに\n**退去通告**が！",
            "よくあさ、たいきょ、つうこくが！",
            13,
            [],
            bg=BG_NIGHT,
            bg_blur=True,
            flash=True,
            card={
                "type": "document",
                "docType": "report",
                "header": "管理会社・大家 通告書",
                "subheader": "203号室 御中",
                "lines": [
                    {"label": "違反内容", "text": "深夜2時 74dB重低音騒音\n(録音・日時ログ14日一致)", "accent": True},
                    {"label": "追加違反", "text": "無断同居・深夜スピーカー禁止", "accent": True},
                    {"label": "処分", "text": "即時退去勧告"},
                ],
                "stamp": "退去通告",
                "x": 540,
                "y": 1220,
                "w": 960,
            },
            se=("ban1.mp3", 0.72),
            shot="still",
        ),
        cut(
            "pink",
            "なんで日時まで\n**バレてんの！？**",
            "なんでにちじまでバレてんの！？",
            36,
            [ch(GAL_PANIC, x=540, w=840, anim="rage", speaking=True)],
            bg=BG_NIGHT,
            fx="burstManga",
            camera="shake",
            marks=[
                {"type": "shockWedges", "x": 540, "y": 820, "size": 170},
                {"type": "wavy", "x": 540, "y": 1220, "size": 95},
            ],
            se=("shock1.mp3", 0.72),
            shot="anger",
            intonation=1.4,
        ),
        cut(
            "red",
            "**強制退去**とか\nマジ無理！",
            "きょうせい、たいきょとか、むり！",
            85,
            [ch(GUY_PANIC, x=540, w=800, anim="rage", speaking=True)],
            bg=BG_NIGHT,
            fx="burstManga",
            camera="shake",
            marks=[
                {"type": "shockWedges", "x": 540, "y": 790, "size": 165},
                {"type": "sweat", "x": 790, "y": 980, "size": 95},
            ],
            se=("stunned1.mp3", 0.7),
            shot="anger",
            pitch=0.03,
            intonation=1.45,
        ),
        cut(
            "navy",
            "慌てて2人が\n謝罪に来た",
            "あわててふたりがしゃざいにきた",
            13,
            [ch(GAL_CRY, x=295, w=680, anim="tremble"), ch(GUY_CRY, x=785, w=680, anim="tremble")],
            bg=BG_NIGHT,
            fx="gloom",
            marks=[{"type": "gloomLines", "x": 540, "y": 1150, "size": 110}],
            shot="panL",
        ),
        cut(
            "blue",
            "**生活音**でしょ\n知りませんw",
            "せいかつおんでしょ？しりません",
            13,
            [ch(ORE_SMUG, x=540, w=840, anim="wobble", speaking=True)],
            bg=BG_NIGHT,
            fx="shuchu",
            marks=[
                {"type": "glint", "x": 730, "y": 950, "size": 90},
                {"type": "finger", "x": 860, "y": 1580, "size": 270, "rot": -18},
            ],
            se=("shakin1.mp3", 0.7),
            shot="face",
            intonation=1.25,
        ),
        cut(
            "red",
            "そんなぁ…\n許してくれ！",
            "そんなぁゆるしてくれ！",
            85,
            [ch(GAL_PANIC, x=295, w=680, anim="tremble"), ch(GUY_PANIC, x=785, w=680, anim="tremble", speaking=True)],
            bg=BG_NIGHT,
            fx="spiral",
            marks=[{"type": "wavy", "x": 540, "y": 1220, "size": 100}],
            se=("tin1.mp3", 0.62),
            shot="bust",
            pitch=0.03,
            intonation=1.35,
        ),
        cut(
            "navy",
            "数日後2人は\n**即退去**した",
            "すうじつご、ふたりは、そくたいきょ",
            13,
            [ch(ORE_LAUGH, x=540, w=840, anim="hop", speaking=True)],
            bg=BG_NIGHT,
            fx="burstYellow",
            se=("chan-chan1.mp3", 0.65),
            shot="bust",
        ),
        # --- Ending (36-38) ---
        cut(
            "green",
            "お前エグすぎ\n完璧だなw",
            "おまえエグすぎかんぺきだな！",
            1,
            [ch(FR_LAUGH, x=540, w=840, anim="laugh", speaking=True)],
            bg=BG_OFFICE,
            fx="sparkle",
            marks=[{"type": "sparkle", "x": 800, "y": 890, "size": 95}],
            se=("kira1.mp3", 0.6),
            shot="bust",
            speed=1.26,
            intonation=1.3,
        ),
        cut(
            "navy",
            "戻ってきた\n静かな夜",
            "もどってきたしずかなよる",
            13,
            [ch(ORE_SMILE, x=540, w=840, anim="breathe", speaking=True)],
            bg=BG_NIGHT,
            se=("clearing1.mp3", 0.55),
            shot="bust",
        ),
        cut(
            "blue",
            "今夜はよく\n**眠れそうだ♪**",
            "こんやはよくねむれそうだ",
            83,
            [ch(ORE_COFFEE, x=540, w=840, anim="nod", speaking=True)],
            bg=BG_NIGHT,
            fx="sparkle",
            marks=[
                {"type": "sparkle", "x": 270, "y": 900, "size": 95},
                {"type": "glint", "x": 740, "y": 940, "size": 85},
                {"type": "stamp", "text": "完全撃破！", "color": "#12872c", "x": 780, "y": 1460, "size": 76, "rot": -10},
            ],
            se=("kira2.mp3", 0.65),
            shot="bust",
            hold=0.08,
            intonation=1.2,
        ),
    ]
    return slides


def build_episode(irasutoya_count: int) -> None:
    slides = build_slides()
    assert 38 <= len(slides) <= 44, f"Slide count {len(slides)} not in 38..44"
    se_count = sum(len(s["se"]) if isinstance(s.get("se"), list) else (1 if s.get("se") else 0) for s in slides)
    assert 26 <= se_count <= 34, f"SE count {se_count} not in 26..34"

    # Check allowed speakers strictly (ずんだもん, 四国めたん, 青山龍星)
    allowed = {0, 2, 4, 6, 36, 37, 1, 3, 5, 7, 22, 38, 75, 76, 13, 81, 82, 83, 84, 85, 86}
    for i, s in enumerate(slides):
        assert s["speaker"] in allowed, f"Cut {i} invalid speaker {s['speaker']}"
        assert "w" not in s["speech"] and "♪" not in s["speech"] and "*" not in s["speech"], f"Cut {i} raw symbol in speech: {s['speech']}"

    ep = {
        "id": ID,
        "style": "chokotto",
        "fps": 30,
        "head": "pill",
        "capStyle": "pop",
        "charStyle": "clean",
        "camera": "jiwatto",
        "storyTitle": ["2ch伝説の撃退法", "深夜2時の騒音"],
        "headAccent": "無言で撃退w",
        "headGlow": "rgba(95, 240, 165, 0.90)",
        "title": "【2ch伝説】深夜2時に爆音で騒ぐ上階カップルに注意したら「証拠あんの？w」→親友の助言で「無言の反撃」を仕掛けた結果www #2ch #スカッと #shorts",
        "voice": {"speaker": 13, "speed": 1.28, "name": "青山龍星"},
        "voiceNames": ["ずんだもん", "四国めたん"],
        "bgm": {
            "file": "v3_odore_glockenspiel.mp3",
            "title": "おどれグロッケンシュピール",
            "credit": "しゃろう",
            "opentracks": 8662,
            "page": "https://opentracks.com/bgm/detail/8662",
        },
        "bgmVolume": 0.16,
        "seCredit": "効果音ラボ",
        "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {
            "protagonist": "noise_ore",
            "type": "man-30s",
            "others": ["noise_friend", "noise_gal", "noise_guy"],
            "firstFrame": "scene",
            "thumbAt": 46.0,
            "generated": ["v3_bg/apartment_night.jpg", "v3_bg/office_day.jpg"],
            "irasutoyaCount": irasutoya_count,
        },
        "thumb": {
            "style": "vs",
            "other": "v3_props/noise_gal_laugh.png",
            "hero": "v3_props/noise_ore_smug.png",
            "prop": "v3_props/noise_phone_db.png",
            "quote": "生活音だしw\n証拠あんの？",
            "hook": "Bluetooth名を変えた翌朝…",
            "label": "深夜騒音カップル撃退",
            "bg": "blue",
        },
        "description": "毎晩深夜2時に爆音と大声で騒ぐ上階カップル。注意すると「生活音だしw 証拠あんの？w」と逆ギレ嘲笑。\n職場の親友の助言で、俺は「無言の反撃」を仕掛けた――。\n\n※このお話はオリジナルのフィクションです。",
        "hashtags": ["2ch", "スカッと", "2ch伝説", "騒音トラブル", "撃退", "Shorts"],
        "slides": slides,
    }
    EP_OUT.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[episode] wrote {EP_OUT.relative_to(ROOT)} ({len(slides)} cuts, {se_count} SEs, irasutoya={irasutoya_count})")


if __name__ == "__main__":
    cnt = download_irasutoya()
    build_props()
    build_episode(cnt)
