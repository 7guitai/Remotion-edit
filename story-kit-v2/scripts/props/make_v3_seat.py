#!/usr/bin/env python3
"""Episode 2 (seat-swap-v3-short): 学園おもしろ逆転コント系
席替えクジを強奪するギャル vs 先生の「表を上下逆にして座れ」！

実行:
  .venv/bin/python scripts/props/make_v3_seat.py
"""
from __future__ import annotations

import io
import json
import math
import re
import sys
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import sprite_fx as fx  # noqa: E402

IR_DIR = ROOT / "public" / "story" / "v3_ir"
PROPS_DIR = ROOT / "public" / "story" / "v3_props"
OUT_JSON = ROOT / "src" / "episodes" / "seat-swap-v3-short.json"
FONT_BLACK = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
FONT_POP = str(ROOT / "public" / "fonts" / "MochiyPopOne-Regular.ttf")

ID = "seat-swap-v3-short"
VOICEVOX_URL = "http://127.0.0.1:50021"

# 15 unique Irasutoya sprites (strictly <= 16 <= 20)
IRASUTOYA_URLS = {
    "seat_boy_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiMthksSpqn934goyS2_wAR_wsemQHL_Jb32lpkC2kj2U1bpn25yqkFWeXdA3gQSySkV_Ws_VT8I2E114TTrDKIbOJL6y6gKVDkcBddWfrwzbrfUdiNAFMZv61BZ9gDRk6XPlmZgokKKHQ/s1600/boy01_laugh.png",
    "seat_boy_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhcj-sEENkEV4Mp3fpfby4UjIEwFTtwivcmF9XTePvs1OjxulWOs096YZ6lR7B5W8m4mz8qiJnqIoq4O3YHxxeXkIUYiIZW09TAQ9zpA6KOCwNSGcAT32vvByn0N8jG9XFoaK4mR20KE8k/s1600/boy02_angry.png",
    "seat_boy_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhS2HT3yjw8f7KJn4KhBa9XODvrQjZuiUI3KK54q2DFRfR35c02079yRTWkooHsM12Ix1FS666FVVCN7u57DdV_gUFk_bFM6cJnczV8rht3WOS4N9ZtpBiGvXJGPhI9LoN_8pFpqXYEcs4/s1600/boy03_smile.png",
    "seat_boy_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgpszTLSQM7VNa6Fqw5eORiKLJ_P4modJO8bD71l-hr1GRDkotZMiHBYEPlEDgUrvaMX6_TxHAcG1WFcjtSQcKCDi7NPKTYCpQvlIJ4tlvVE_lXZIMkimUJkeWmmDkBHFsgQ-_55Q7bv9k/s1600/boy04_cry.png",
    "seat_boy_stand.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEg2OmuUmon0A2PrhwXAUI_xHMw3ZqaQ8APFia-NjpipPWhbZslK6KHbhjHtUIc_8KcWy0XEC3FVRMFbAw_MP-3Pg3jijZZny8mJ2GzcEXFDuRsQ_VPGDZcwtFTpLsee2-0vYi_NHsxA3TmY/s1600/smartphone_schoolboy_stand.png",
    "seat_gal_stand.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiib_BqqPUAibDzECm6HJoKuG7O_n1YMJjp0g8H6wzV2-5FgJ4Lv1Bey8KwekfpMfTGzXCHzWudiZjYN_Y50uptzdqFibqcLn1S8k3hCPU0Ksm9QaEhataV0J4LXt9ziP8M9WHEkoCJIe50TrRyNyC25swYSJjm83qmxtZ7EYJZ4JzSlWfazEPjT2hH7EMr/s1600/jirai_stand.png",
    "seat_gal_uruuru.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjasZYTT95UiBaHnJCEzSsqB5QMCOD9RVdZc_XiI60eDP4ReKUQ4Rlf8bQkLWJN8ST6rEtfWaFVe8A-1P2JNHQ5fxU27L7mk47q_i_jw2wbvpN-daHMn6kL3LFcuzMJZM6G9TCjgiitzBlmTww55GsG27mySj3jDCsRoQ8MQgQX8uvl9oupiqu9NDu7kdPa/s1600/jirai_uruuru.png",
    "seat_gal_peace.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgjUWf6XAT4ryz8WH5xvpglwJVravgf_wPHEDi_iwVcImB72etTb9kw5FNWhZ6iNjxxqz2PC_-gUGPmwcjX-_8BYJ4ezH742i1exYCCABHVdYXiZFWdfkASsslUc7BJufXLyZap-TZuMSpKqy_ZG8CO5Kf_4dTdx8-tKMz9DyoY7vIEQtl3oAF91rVVQxGa/s1600/jirai_peace.png",
    "seat_gal_jump.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgih8APIWDjHFVSvX7Je2hAJc_C9gbGxgNaO5lUgi9wH1bV8Kn5HrvEuY14arPVsywqV_OcbiSQg-_owHpR2uCmXXlqKDtxwXCMkADqkDARaoZneesouWnSy4Mr6SqHMQak0V4-i9tnZTUn0y_6QaK-j_CoFb6pe2KbV_AVY6ilCs2re3lTiycDEJ50yqIK/s1600/jirai_jump.png",
    "seat_gal_haku.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgay9_jf3dRmh51o9f33YjI9WkqEKcR6403kcDHydm47WqEHon1i8Sz-VLBq0BMrk_-AyHgeWo9BDTkqtCXQrnQhlLxzKQqNAHkil4gQWOAtM9nSqEw8MShrJNIxKoygOKDwOBeDe1USVGI3Sya7qsKmE5Tu1mT2HRWNalDG_QYifJSQX6jh8oUuPuBWiQf/s1600/jirai_haku.png",
    "seat_sensei_class.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhp1f02Sid7HxXDMH3ZXXSoXV68SH5X-_hc0CTpVkFRpsuhgfByFX5Q0fMQ6nWrgCwoDGbzvyidbob-7nB6T3FyJfAEKTQZcZO-hEnCSliV3621S-qIbl8hQDNHNW57a1G5IZFYp8SWcMGw/s1600/school_class_seifuku_woman.png",
    "seat_sensei_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgKIGkR0NAsKhA679VI-_AHno_N3kOZwDEDErKUvypLVOHeDP4mSJAL1BjcGdpQUT3entVehgWv5XUgqmaCT0Bk6JAxMC0KLDQ8ro14IqpaQVGADgeXzmKsvaKYorWY3JtENTkKNC1xaoD4/s1600/business_woman1_1_smile.png",
    "seat_sensei_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEieAeI8ijO5STgO5_khv-yLs6YEmCim2YRL0pf2AmPs8n5BrLbNRlAPl2Xr-L0GPMrY2bHy03KwyS0AD5MEDr_cyvOIziLeJ1wE7j1zJOo3vuA2Rxcbhbzlu3OsLUo3CBrW1wCEEtWKWVgv/s1600/business_woman1_4_laugh.png",
    "seat_ikemen_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEipmtXLlGhw07IH2hfkbvfWIpcKk6nQo9evxh_07CPcJgkLqASpqFaFgOYgl3Afa-9lKZZjBmvjh3tUDBBLWUt7UucGyuq25xQgfWI8fRAqvMD4de8NbXiU-kQVCq-dsHS9bpDZYnpZBsU/s1600/man01_laugh.png",
    "seat_ikemen_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiHfXwr4z1ap6YyTYRP1fKrUCbqMF0oiYGz9QlIVwlU5Ojpx3Qd_xbz9WCuc-2M2JKWubeg1wDcwmqwmK8S8Sane0WZ1ftr4_Q3OrhfZmfev11Pb5744PwCO4WwX1-mBI7zX-3iM4fR5_U/s1600/man03_smile.png",
}


def download_ir_sprites() -> int:
    IR_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in IRASUTOYA_URLS.items():
        out = IR_DIR / fname
        if not out.exists() or out.stat().st_size < 1000:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
            im = Image.open(io.BytesIO(data)).convert("RGBA")
            im.save(out)
    ir_files = list(IR_DIR.glob("seat_*.png"))
    assert len(ir_files) <= 20, f"Irasutoya count {len(ir_files)} > 20!"
    assert len(ir_files) <= 16, f"Keep Irasutoya count <= 16, got {len(ir_files)}"
    return len(ir_files)


def make_kuji_slip(num: str, accent_rgb: tuple[int, int, int], tag_text: str) -> Image.Image:
    """PILで描く折り目つき席替えクジ用紙（太い茶縁・大きな数字）。"""
    W, H = 640, 740
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # Card base with slight drop shadow
    card = Image.new("RGBA", (540, 640), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cw, ch = card.size
    cd.rounded_rectangle([8, 8, cw - 9, ch - 9], radius=30, fill=(255, 252, 242, 255), outline=(90, 70, 54, 255), width=10)
    # Paper texture / shading
    for y in range(320, ch - 18):
        shade = int(12 * ((y - 320) / (ch - 338)))
        cd.line([(20, y), (cw - 20, y)], fill=(255 - shade, 251 - shade, 238 - shade, 255))
    # Red/Blue top header bar
    cd.rounded_rectangle([24, 24, cw - 24, 118], radius=18, fill=accent_rgb + (255,))
    f_hdr = ImageFont.truetype(FONT_BLACK, 52)
    cd.text((cw // 2, 71), "席替えクジ", font=f_hdr, fill=(255, 255, 255, 255), anchor="mm")

    # Center fold crease
    cd.line([(20, 315), (cw - 20, 315)], fill=(205, 192, 168, 220), width=5)
    cd.line([(20, 321), (cw - 20, 321)], fill=(255, 255, 255, 210), width=4)

    # Dashed inner frame
    for x in range(44, cw - 44, 26):
        cd.line([(x, 142), (min(x + 14, cw - 44), 142)], fill=accent_rgb + (180,), width=5)
        cd.line([(x, ch - 46), (min(x + 14, cw - 44), ch - 46)], fill=accent_rgb + (180,), width=5)

    # Big bold seat number
    f_num = ImageFont.truetype(FONT_POP, 240 if len(num) <= 2 else 190)
    f_ban = ImageFont.truetype(FONT_BLACK, 88)
    # Subtle highlight behind number
    cd.ellipse([cw // 2 - 170, 200, cw // 2 + 170, 510], fill=accent_rgb + (24,))
    cd.text((cw // 2, 345), num, font=f_num, fill=(28, 32, 48, 255), anchor="mm", stroke_width=8, stroke_fill=(255, 255, 255, 255))
    cd.text((cw // 2, 530), "番", font=f_ban, fill=accent_rgb + (255,), anchor="mm")

    # Small corner stamp
    f_tag = ImageFont.truetype(FONT_BLACK, 34)
    cd.rounded_rectangle([cw - 146, 152, cw - 36, 204], radius=10, fill=(255, 255, 255, 235), outline=accent_rgb + (255,), width=4)
    cd.text((cw - 91, 178), tag_text, font=f_tag, fill=accent_rgb + (255,), anchor="mm")

    # Re-stroke rounded outline cleanly on top
    cd.rounded_rectangle([8, 8, cw - 9, ch - 9], radius=30, fill=None, outline=(90, 70, 54, 255), width=10)

    # Soft shadow + paste onto 640x740
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    alpha = card.split()[3]
    sh_card = Image.new("RGBA", card.size, (0, 0, 0, 120))
    sh_card.putalpha(alpha.point(lambda v: v * 120 // 255))
    sh.paste(sh_card, (62, 66), sh_card)
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    im = Image.alpha_composite(im, sh)
    im.alpha_composite(card, (50, 50))
    return im


def tint_gal_pop_pink(im: Image.Image, *, has_rainbow: bool = False, skirt_max_y: float = 0.84) -> Image.Image:
    """地雷系女子の黒/グレー服を、肌・髪・虹を守りつつ鮮やかなポップピンクのギャル服に加工する。"""
    base = im.convert("RGBA")
    # First run sprite_fx.tint_clothes on high-saturation accessories in bottom skirt/shoe area (protecting skin & rainbow)
    arr0 = np.array(base).astype(np.float32)
    h, w = arr0.shape[:2]
    ys, xs = np.where(arr0[..., 3] > 30)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    bw, bh = x1 - x0, y1 - y0
    cx = (x0 + x1) / 2

    Y, X = np.ogrid[:h, :w]
    rgb0 = arr0[..., :3] / 255.0
    is_skin = (rgb0[..., 0] > 0.72) & (rgb0[..., 1] > 0.55) & (rgb0[..., 2] > 0.45) & ((rgb0[..., 0] - rgb0[..., 2]) > 0.05)

    # Subtle hue_shift=0.14 on accessories in lower area (per spec), then restore skin & hair & rainbow
    if not has_rainbow:
        tinted = fx.tint_clothes(base, hue_shift=0.14, sat_min=0.45, y_min_ratio=0.62)
        t_arr = np.array(tinted).astype(np.float32)
        t_arr[is_skin] = arr0[is_skin]
        # Keep hair pigtails (far left/right above 0.65*bh) untouched
        pigtails = (Y < y0 + 0.65 * bh) & ((X < cx - 0.22 * bw) | (X > cx + 0.22 * bw))
        t_arr[pigtails] = arr0[pigtails]
        arr = t_arr
    else:
        arr = arr0

    # Body zone: below chin down to skirt hem
    body_mask = (
        (arr[..., 3] > 30)
        & (Y >= y0 + 0.515 * bh)
        & (Y <= y0 + skirt_max_y * bh)
        & (X >= cx - 0.40 * bw)
        & (X <= cx + 0.40 * bw)
    )
    # Exclude outer hair pigtails (brownish-black side tails)
    outer_hair = (Y < y0 + 0.60 * bh) & ((X < cx - 0.24 * bw) | (X > cx + 0.24 * bw))
    body_mask = body_mask & (~outer_hair)
    if has_rainbow:
        # Rainbow vomit sits on the left side (x < cx - 0.02*bw) -> only tint right-side clothes!
        body_mask = body_mask & (X >= cx - 0.02 * bw)

    rgb = arr[..., :3] / 255.0
    mx = rgb.max(axis=-1)
    mn = rgb.min(axis=-1)
    sat = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0.0)
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    # Dark dress (black pinafore/skirt) -> vibrant pop-pink (#ff4ca8)
    dress_dark = body_mask & (~is_skin) & (sat < 0.22) & (lum < 0.22)
    # Gray sleeves/collar -> creamy pastel pink-white (#ffe4f2)
    sleeves_gray = body_mask & (~is_skin) & (sat < 0.22) & (lum >= 0.22) & (lum < 0.60)

    d_lum = lum[dress_dark] / 0.18
    arr[dress_dark, 0] = np.clip(236 + d_lum * 19, 0, 255)
    arr[dress_dark, 1] = np.clip(72 + d_lum * 50, 0, 255)
    arr[dress_dark, 2] = np.clip(162 + d_lum * 42, 0, 255)

    s_lum = (lum[sleeves_gray] - 0.22) / 0.38
    arr[sleeves_gray, 0] = np.clip(240 + s_lum * 15, 0, 255)
    arr[sleeves_gray, 1] = np.clip(192 + s_lum * 40, 0, 255)
    arr[sleeves_gray, 2] = np.clip(220 + s_lum * 28, 0, 255)

    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def paint_skin_eye_patch(base: Image.Image, boxes: list[tuple[int, int, int, int]], sample_box: tuple[int, int, int, int], protect_dark_hair: bool = False) -> Image.Image:
    """元の目領域を周囲の肌色で自然に塗りつぶす（前髪は保護）。"""
    out = base.convert("RGBA")
    arr = np.array(out)
    sx0, sy0, sx1, sy1 = sample_box
    patch = arr[sy0:sy1, sx0:sx1]
    skin_rgb = np.median(patch[patch[..., 3] > 200][..., :3], axis=0).astype(np.uint8)
    rgb = arr[..., :3].astype(np.float32) / 255.0
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]

    for (x0, y0, x1, y1) in boxes:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
        Y, X = np.ogrid[:arr.shape[0], :arr.shape[1]]
        ell = (((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2) <= 1.0
        if protect_dark_hair:
            bangs = (Y < y0 + (y1 - y0) * 0.24) & (lum < 0.22)
            ell = ell & (~bangs)
        ell = ell & (arr[..., 3] > 100)
        arr[ell, :3] = skin_rgb
    return Image.fromarray(arr, "RGBA")


def draw_smug_eyes(im: Image.Image, centers: list[tuple[int, int]], rx: int, ry: int) -> Image.Image:
    out = im.convert("RGBA")
    d = ImageDraw.Draw(out)
    lw = max(5, rx // 7)
    for idx, (ex, ey) in enumerate(centers):
        d.pieslice([ex - rx, ey - ry, ex + rx, ey + ry], 0, 180, fill=(255, 255, 255, 255), outline=(32, 28, 32, 255), width=max(3, lw // 2))
        d.ellipse([ex - rx * 0.32, ey - ry * 0.18, ex + rx * 0.32, ey + ry * 0.62], fill=(28, 25, 30, 255))
        d.line([(ex - rx * 1.1, ey), (ex + rx * 1.1, ey)], fill=(28, 25, 30, 255), width=lw + 1)
        tilt = -4 if idx == 0 else 4
        d.line([(ex - rx * 0.85, ey - ry * 1.05 + tilt), (ex + rx * 0.85, ey - ry * 1.05 - tilt)], fill=(45, 35, 35, 230), width=max(4, lw - 1))
    return out


def draw_swirly_eyes(im: Image.Image, centers: list[tuple[int, int]], r: int) -> Image.Image:
    out = im.convert("RGBA")
    d = ImageDraw.Draw(out)
    lw = max(4, r // 6)
    for sx, (ex, ey) in zip((-1, 1), centers):
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 255, 255, 255), outline=(35, 30, 35, 255), width=max(3, lw))
        pts = []
        for deg in range(0, 810, 15):
            rad = math.radians(deg)
            rr = r * 0.82 * (deg / 810.0)
            pts.append((ex + rr * math.cos(rad) * sx, ey + rr * math.sin(rad)))
        d.line(pts, fill=(28, 26, 32, 255), width=lw)
    return out


def build_all_props() -> dict[str, tuple[int, int]]:
    PROPS_DIR.mkdir(parents=True, exist_ok=True)
    sizes: dict[str, tuple[int, int]] = {}

    def save_prop(name: str, im: Image.Image, upscale_w: int = 1080, is_char: bool = True) -> None:
        if is_char:
            im = fx.upscale_crisp(im, min_w=upscale_w)
        out = PROPS_DIR / name
        im.save(out)
        sizes[f"v3_props/{name}"] = im.size

    # 1. Folded lottery slips (PIL)
    kuji17 = make_kuji_slip("17", (224, 34, 54), "大当り")
    kuji1 = make_kuji_slip("1", (32, 74, 178), "指定")
    save_prop("seat_kuji_17.png", kuji17, is_char=False)
    save_prop("seat_kuji_1.png", kuji1, is_char=False)

    # 2. Hero Boy (boy01..04 + smartphone_schoolboy_stand + smug + gloom + held props)
    boy_smile = Image.open(IR_DIR / "seat_boy_smile.png").convert("RGBA")
    boy_laugh = Image.open(IR_DIR / "seat_boy_laugh.png").convert("RGBA")
    boy_angry = Image.open(IR_DIR / "seat_boy_angry.png").convert("RGBA")
    boy_cry = Image.open(IR_DIR / "seat_boy_cry.png").convert("RGBA")
    boy_stand = Image.open(IR_DIR / "seat_boy_stand.png").convert("RGBA")

    boy_smug = paint_skin_eye_patch(
        boy_laugh,
        boxes=[(148, 198, 224, 260), (284, 198, 352, 260)],
        sample_box=(232, 210, 276, 245),
    )
    boy_smug = draw_smug_eyes(boy_smug, centers=[(186, 232), (318, 232)], rx=32, ry=19)

    boy_gloom = fx.add_gloom_forehead(boy_cry, top_ratio=0.06, bot_ratio=0.36)
    boy_kuji17 = fx.compose_held_prop(boy_smile, kuji17, x_ratio=0.80, y_ratio=0.73, prop_w_ratio=0.40, angle=-10)
    boy_kuji1 = fx.compose_held_prop(boy_cry, kuji1, x_ratio=0.80, y_ratio=0.74, prop_w_ratio=0.40, angle=8)
    boy_smug_kuji1 = fx.compose_held_prop(boy_smug, kuji1, x_ratio=0.80, y_ratio=0.73, prop_w_ratio=0.40, angle=-8)

    for name, im in [
        ("seat_boy_smile.png", boy_smile),
        ("seat_boy_laugh.png", boy_laugh),
        ("seat_boy_angry.png", boy_angry),
        ("seat_boy_cry.png", boy_cry),
        ("seat_boy_stand.png", boy_stand),
        ("seat_boy_smug.png", boy_smug),
        ("seat_boy_gloom.png", boy_gloom),
        ("seat_boy_kuji17.png", boy_kuji17),
        ("seat_boy_kuji1.png", boy_kuji1),
        ("seat_boy_smug_kuji1.png", boy_smug_kuji1),
    ]:
        save_prop(name, im, upscale_w=1080, is_char=True)

    # 3. Gal (jirai_* -> pop-pink gal outfit + smug + swirly + gloom + held prop)
    gal_stand = tint_gal_pop_pink(Image.open(IR_DIR / "seat_gal_stand.png"), skirt_max_y=0.86)
    gal_uruuru = tint_gal_pop_pink(Image.open(IR_DIR / "seat_gal_uruuru.png"), skirt_max_y=0.95)
    gal_peace = tint_gal_pop_pink(Image.open(IR_DIR / "seat_gal_peace.png"), skirt_max_y=0.86)
    gal_jump = tint_gal_pop_pink(Image.open(IR_DIR / "seat_gal_jump.png"), skirt_max_y=0.88)
    gal_haku = tint_gal_pop_pink(Image.open(IR_DIR / "seat_gal_haku.png"), has_rainbow=True, skirt_max_y=0.86)

    gal_smug = paint_skin_eye_patch(
        gal_stand,
        boxes=[(330, 315, 438, 412), (506, 315, 614, 412)],
        sample_box=(450, 345, 495, 388),
        protect_dark_hair=True,
    )
    gal_smug = draw_smug_eyes(gal_smug, centers=[(384, 372), (560, 372)], rx=44, ry=24)

    def trim_bbox(im: Image.Image) -> Image.Image:
        bbox = im.getbbox()
        return im.crop(bbox) if bbox else im

    gal_smug_bust = trim_bbox(gal_smug)
    gal_kuji17 = fx.compose_held_prop(gal_smug_bust, kuji17, x_ratio=0.20, y_ratio=0.56, prop_w_ratio=0.38, angle=12)

    gal_shock = paint_skin_eye_patch(
        gal_uruuru,
        boxes=[(316, 294, 452, 432), (490, 294, 626, 432)],
        sample_box=(452, 345, 492, 388),
        protect_dark_hair=True,
    )
    gal_shock = draw_swirly_eyes(gal_shock, centers=[(384, 362), (558, 362)], r=46)
    gal_shock = fx.add_gloom_forehead(gal_shock, top_ratio=0.05, bot_ratio=0.36)

    gal_haku_panic = paint_skin_eye_patch(
        gal_haku,
        boxes=[(250, 282, 400, 414), (432, 282, 582, 414)],
        sample_box=(400, 336, 434, 374),
        protect_dark_hair=True,
    )
    gal_haku_panic = draw_swirly_eyes(gal_haku_panic, centers=[(330, 352), (502, 352)], r=46)
    gal_haku_panic = fx.add_gloom_forehead(gal_haku_panic, top_ratio=0.05, bot_ratio=0.34)

    for name, im in [
        ("seat_gal_stand.png", trim_bbox(gal_stand)),
        ("seat_gal_uruuru.png", trim_bbox(gal_uruuru)),
        ("seat_gal_peace.png", trim_bbox(gal_peace)),
        ("seat_gal_jump.png", trim_bbox(gal_jump)),
        ("seat_gal_smug.png", gal_smug_bust),
        ("seat_gal_kuji17.png", gal_kuji17),
        ("seat_gal_shock.png", trim_bbox(gal_shock)),
        ("seat_gal_haku.png", trim_bbox(gal_haku_panic)),
    ]:
        save_prop(name, im, upscale_w=1080, is_char=True)

    # 4. Teacher (tint_clothes hue_shift=0.42 on blue suit pixels only so hair stays dark brown)
    def tint_sensei_suit(im: Image.Image) -> Image.Image:
        base = im.convert("RGBA")
        arr0 = np.array(base)
        tinted = np.array(fx.tint_clothes(base, hue_shift=0.42, sat_min=0.16, y_min_ratio=0.61))
        # Protect hair pixels (dark brown hair has R >= B; blue suit has B > R)
        r0, g0, b0 = arr0[..., 0].astype(int), arr0[..., 1].astype(int), arr0[..., 2].astype(int)
        not_blue_suit = b0 <= r0 + 4
        tinted[not_blue_suit] = arr0[not_blue_suit]
        return Image.fromarray(tinted, "RGBA")

    sensei_class = Image.open(IR_DIR / "seat_sensei_class.png").convert("RGBA")
    sensei_smile = tint_sensei_suit(Image.open(IR_DIR / "seat_sensei_smile.png"))
    sensei_laugh = tint_sensei_suit(Image.open(IR_DIR / "seat_sensei_laugh.png"))
    for name, im in [
        ("seat_sensei_class.png", sensei_class),
        ("seat_sensei_smile.png", sensei_smile),
        ("seat_sensei_laugh.png", sensei_laugh),
    ]:
        save_prop(name, im, upscale_w=1080, is_char=True)

    # 5. Ikemen (navy school blazer via hue_shift=0.30 on lower green sweater, keeping face crisp!)
    ikemen_smile = fx.tint_clothes(Image.open(IR_DIR / "seat_ikemen_smile.png"), hue_shift=0.30, sat_min=0.22, y_min_ratio=0.68)
    ikemen_laugh = fx.tint_clothes(Image.open(IR_DIR / "seat_ikemen_laugh.png"), hue_shift=0.30, sat_min=0.22, y_min_ratio=0.68)
    for name, im in [
        ("seat_ikemen_smile.png", ikemen_smile),
        ("seat_ikemen_laugh.png", ikemen_laugh),
    ]:
        save_prop(name, im, upscale_w=1080, is_char=True)

    return sizes


def build_slides(sizes: dict[str, tuple[int, int]]) -> list[dict]:
    BG = "v3_bg/school_classroom.jpg"

    def L(src: str, x: int, y: int, w: int, *, char: bool = True, speaking: bool = False, enter: str = "none", anim: str = "breathe", rot: float = 0, flip: bool = False, outline: bool | None = None, at: float | None = None) -> dict:
        d: dict = {"src": src, "x": x, "y": y, "w": w, "char": char, "enter": enter, "anim": anim}
        if char:
            d["srcW"] = sizes[src][0]
        if speaking:
            d["speaking"] = True
        if rot:
            d["rot"] = rot
        if flip:
            d["flip"] = True
        if outline is not None:
            d["outline"] = outline
        if at is not None:
            d["at"] = at
        return d

    def S(cap: str, text: str, speech: str, *, speaker: int = 3, speed: float = 1.32, shot: str = "bust", layers: list[dict] = (), fx_name: str | None = None, se: tuple[str, float] | None = None, marks: list[dict] = (), card: dict | None = None, flash: bool = False, bg_blur: bool = False, camera: str | None = None, hold: float = 0.0, intonation: float | None = None, pitch: float | None = None) -> dict:
        plain = text.replace("**", "")
        lines = plain.split("\n")
        for ln in lines:
            assert len(ln) <= 9, f"Line > 9 chars ({len(ln)}): {ln!r}"
        total = len(plain.replace("\n", ""))
        assert total <= 16, f"Cut > 16 chars ({total}): {plain!r}"

        s: dict = {
            "type": "story",
            "cap": cap,
            "text": text,
            "speech": speech,
            "seconds": 1.3,
            "bg": BG,
            "shot": shot,
            "speaker": speaker,
            "speed": speed,
            "layers": list(layers),
        }
        if bg_blur:
            s["bgBlur"] = True
        if fx_name:
            s["fx"] = fx_name
        if se:
            s["se"] = {"file": se[0], "at": 0, "volume": se[1]}
        if marks:
            s["marks"] = list(marks)
        if card:
            s["card"] = card
        if flash:
            s["flash"] = True
        if camera:
            s["camera"] = camera
        if hold > 0:
            s["hold"] = hold
        if intonation is not None:
            s["intonation"] = intonation
        if pitch is not None:
            s["pitch"] = pitch
        return s

    B = "v3_props/seat_boy_"
    G = "v3_props/seat_gal_"
    T = "v3_props/seat_sensei_"
    K = "v3_props/seat_ikemen_"
    P = "v3_props/seat_kuji_"

    # 39 snappy cuts tuned to ~1.3-1.45s each (52-60s total via VOICEVOX)
    slides = [
        # 0: 0s Hook (firstFrame: "prop")
        S("pink", "**17番**はアタシ！\nアンタ1番ね♪", "17番はアタシ！アンタ1番ね！",
          speaker=6, speed=1.34, shot="hook", fx_name="burstYellow", se=("don-1.mp3", 0.60),
          layers=[
              L(f"{P}17.png", 265, 760, 440, char=False, rot=-8, anim="float", outline=True),
              L(f"{G}smug.png", 730, 740, 890, speaking=True, anim="wobble"),
          ],
          marks=[
              {"type": "shockWedges", "x": 730, "y": 790, "size": 210},
              {"type": "glint", "x": 420, "y": 820, "size": 85},
          ]),

        # 1: Boy setup
        S("navy", "席替えで俺\n**神席**を引いた", "席替えで俺が神席を引いた",
          speaker=3, speed=1.38, shot="bust", se=("school-chime1.mp3", 0.28),
          layers=[L(f"{B}kuji17.png", 540, 730, 1040, speaking=True, anim="hop")],
          marks=[{"type": "sparkle", "x": 850, "y": 1150, "size": 95}]),

        # 2: Back seat 17!
        S("navy", "なんと後ろの\n**17番**だ！", "後ろの17番だ！",
          speaker=3, speed=1.38, shot="bust", se=("papa1.mp3", 0.50),
          layers=[
              L(f"{B}laugh.png", 580, 730, 1020, speaking=True, anim="bob"),
              L(f"{P}17.png", 230, 780, 340, char=False, rot=-10, anim="float", outline=True),
          ],
          marks=[{"type": "glint", "x": 340, "y": 830, "size": 75}]),

        # 3: Phone freedom in back (consistent protagonist!)
        S("navy", "スマホもバレず\n**最高**すぎる", "スマホもバレず最高すぎる",
          speaker=3, speed=1.38, shot="bust",
          layers=[L(f"{B}smug.png", 540, 730, 1020, anim="wobble")],
          marks=[{"type": "sparkle", "x": 820, "y": 840, "size": 95}]),

        # 4: Ikemen Haruto joins
        S("navy", "モテ男**ハルト**\n後ろ希望で", "モテ男ハルトは後ろ希望",
          speaker=3, speed=1.38, shot="bust", se=("kira1.mp3", 0.50),
          layers=[L(f"{K}smile.png", 540, 660, 940, anim="nod")],
          marks=[{"type": "sparkle", "x": 790, "y": 760, "size": 90}]),

        # 5: Ikemen wishes
        S("orange", "後ろの席が\nいいなぁ", "後ろの席がいいなあ",
          speaker=13, speed=1.30, shot="bust",
          layers=[L(f"{K}laugh.png", 540, 660, 940, speaking=True, anim="hop")]),

        # 6: Gal locks on
        S("pink", "ハルトくん\n**後ろ**狙い！？", "ハルトくん後ろ狙い！？",
          speaker=6, speed=1.34, shot="face", fx_name="shuchu", se=("eye-shine1.mp3", 0.55),
          layers=[L(f"{G}peace.png", 540, 700, 1080, speaking=True, anim="stretch")],
          marks=[{"type": "glint", "x": 720, "y": 820, "size": 90}]),

        # 7: Gal drew 1
        S("navy", "だがギャルは\n**1番**を引いた", "だがギャルは1番を引いた",
          speaker=3, speed=1.38, shot="bust", fx_name="gloom", se=("shock1.mp3", 0.50),
          layers=[
              L(f"{G}shock.png", 340, 860, 920, anim="tremble"),
              L(f"{P}1.png", 805, 790, 380, char=False, rot=8, anim="float", outline=True),
          ],
          marks=[{"type": "gloomLines", "x": 335, "y": 770, "size": 110}]),

        # 8: Card 1 - Seating Chart (before flip)
        S("navy", "**1番**はなんと\n教卓の前！", "1番は教卓の前！",
          speaker=3, speed=1.38, shot="still", bg_blur=True, se=("message-display1.mp3", 0.55), hold=0.05,
          card={
              "type": "seating",
              "title": "席替え座席表",
              "rows": 4,
              "cols": 5,
              "highlightSeat": 17,
              "badSeat": 1,
              "rotated": False,
              "targetLabel": "ギャルの狙い：17番",
              "x": 540,
              "y": 1200,
              "w": 960,
          }),

        # 9: Gal marches to Boy
        S("navy", "ギャルが俺の\n机に迫った", "ギャルが俺の机に迫った",
          speaker=3, speed=1.38, shot="panR",
          layers=[
              L(f"{B}smile.png", 300, 990, 720, anim="breathe"),
              L(f"{G}stand.png", 765, 830, 800, enter="slideR", anim="hop"),
          ]),

        # 10: Gal checks slip
        S("pink", "ねぇそれ\n**17番**よね？", "ねえそれ17番よね？",
          speaker=6, speed=1.34, shot="bust", fx_name="burstYellow", se=("text-impact1.mp3", 0.55), intonation=1.25,
          layers=[L(f"{G}smug.png", 540, 700, 1060, speaking=True, anim="wobble")]),

        # 11: Gal snatches 17
        S("red", "**17**よこしな\n地味は1番！", "17番よこしな！地味は1番！",
          speaker=6, speed=1.34, shot="anger", camera="shake", fx_name="burstRed", se=("don-1.mp3", 0.62), intonation=1.35, pitch=0.03,
          layers=[L(f"{G}kuji17.png", 540, 700, 1080, speaking=True, anim="lunge")],
          marks=[{"type": "anger", "x": 850, "y": 760, "size": 120}, {"type": "zigzag", "x": 540, "y": 690, "size": 110}]),

        # 12: Boy protests
        S("blue", "えっ 俺が\n引いたのに", "えっ俺が引いたのに",
          speaker=3, speed=1.38, shot="bust", se=("tsukkomi-1.mp3", 0.55), intonation=1.20,
          layers=[L(f"{B}angry.png", 540, 730, 1040, speaking=True, anim="shake")],
          marks=[{"type": "sweat", "x": 830, "y": 820, "size": 95}]),

        # 13: Gal brags
        S("pink", "ハルトの隣は\n**アタシ**の席♪", "ハルトの隣はアタシの席",
          speaker=6, speed=1.34, shot="bust", fx_name="shuchu",
          layers=[L(f"{G}jump.png", 540, 740, 1140, speaking=True, anim="laugh")],
          marks=[{"type": "heart", "x": 820, "y": 770, "size": 95}]),

        # 14: Gal shoves 1 onto Boy
        S("pink", "最前列で\nお勉強しな", "最前列でお勉強しな",
          speaker=6, speed=1.34, shot="panL", se=("boyon1.mp3", 0.50),
          layers=[
              L(f"{G}smug.png", 315, 830, 800, speaking=True, anim="laugh"),
              L(f"{B}kuji1.png", 775, 990, 720, anim="sink"),
          ],
          marks=[{"type": "word", "text": "強奪！", "color": "#ff3d77", "x": 540, "y": 730, "size": 92, "rot": -10}]),

        # 15: Boy gloomy
        S("navy", "強引に**1番**\n押し付けられ", "強引に1番押し付けられ",
          speaker=3, speed=1.38, shot="bust", fx_name="gloom", se=("despair1.mp3", 0.50),
          layers=[L(f"{B}gloom.png", 540, 730, 1040, speaking=True, anim="sink")],
          marks=[{"type": "gloomLines", "x": 540, "y": 760, "size": 120}]),

        # 16: Boy politely yields
        S("blue", "あ どうぞ\n**1番**でいいよ", "あどうぞ1番でいいよ",
          speaker=1, speed=1.38, shot="bust",
          layers=[L(f"{B}kuji1.png", 540, 730, 1040, speaking=True, anim="nod")]),

        # 17: Gal rejoices
        S("pink", "サンキュ♪\n後ろ**サイコー**", "サンキュ！後ろサイコー",
          speaker=0, speed=1.34, shot="bust", fx_name="sparkle", se=("kira2.mp3", 0.52),
          layers=[L(f"{G}peace.png", 540, 700, 1080, speaking=True, anim="hop")],
          marks=[{"type": "sparkle", "x": 260, "y": 760, "size": 100}, {"type": "heart", "x": 830, "y": 790, "size": 95}]),

        # 18: Gal flirts with Haruto
        S("pink", "ハルトくんも\n後ろがいいな", "ハルトくんも後ろがいいな",
          speaker=0, speed=1.34, shot="panR",
          layers=[
              L(f"{G}uruuru.png", 315, 920, 840, speaking=True, anim="sway"),
              L(f"{K}smile.png", 770, 820, 720, anim="breathe"),
          ],
          marks=[{"type": "heart", "x": 430, "y": 760, "size": 95}]),

        # 19: Haruto hasn't opened yet
        S("orange", "まだクジ\n見てないや", "まだクジ見てないや",
          speaker=13, speed=1.30, shot="bust",
          layers=[L(f"{K}smile.png", 540, 660, 940, speaking=True, anim="nod")],
          marks=[{"type": "sweat", "x": 790, "y": 770, "size": 90}]),

        # 20: Teacher appears! (consistent seat_teacher sprite!)
        S("navy", "そこへ**先生**\n一言放った", "そこへ先生がひとこと放った",
          speaker=3, speed=1.38, shot="bust", flash=True, se=("flash1.mp3", 0.55),
          layers=[L(f"{T}smile.png", 540, 650, 920, enter="slideR", anim="nod")],
          marks=[{"type": "exclaim", "x": 830, "y": 750, "size": 130}]),

        # 21: Teacher announces misprint
        S("green", "印刷ミスで\n**上下逆**です", "印刷ミスで上下逆です",
          speaker=4, speed=1.26, shot="face", fx_name="shuchu", se=("shock2.mp3", 0.55), intonation=1.25,
          layers=[L(f"{T}smile.png", 540, 560, 1120, speaking=True, anim="breathe")],
          marks=[{"type": "shockWedges", "x": 540, "y": 640, "size": 210}]),

        # 22: Teacher gives upside-down order
        S("green", "表を**逆**にし\n座りなさい！", "逆にして座りなさい",
          speaker=4, speed=1.26, shot="bust", fx_name="burstYellow", flash=True, se=("don-1.mp3", 0.62), intonation=1.30,
          layers=[L(f"{T}laugh.png", 540, 655, 950, speaking=True, anim="hop")],
          marks=[{"type": "glint", "x": 760, "y": 760, "size": 95}, {"type": "word", "text": "逆転！", "color": "#ffe600", "x": 280, "y": 760, "size": 92, "rot": -10}]),

        # 23: Gal freezes
        S("pink", "はぁ？\n上下…**逆**？", "はぁ？上下逆？",
          speaker=36, speed=1.34, shot="bust", se=("tin1.mp3", 0.52),
          layers=[L(f"{G}stand.png", 540, 700, 1060, speaking=True, anim="tremble")],
          marks=[{"type": "question", "x": 830, "y": 760, "size": 130}, {"type": "sweat", "x": 250, "y": 820, "size": 90}]),

        # 24: Card 2 - Seating Chart rotates 180 deg!
        S("navy", "180度回転\n**17**が最前列！", "回転して17が前！",
          speaker=3, speed=1.38, shot="still", bg_blur=True, flash=True, se=("shakin1.mp3", 0.58), hold=0.12,
          card={
              "type": "seating",
              "title": "席替え座席表【上下逆】",
              "rows": 4,
              "cols": 5,
              "highlightSeat": 1,
              "badSeat": 17,
              "rotated": True,
              "targetLabel": "17番＝教卓目の前！",
              "x": 540,
              "y": 1200,
              "w": 960,
          }),

        # 25: Gal shocked
        S("red", "**17番**が\n教卓の前！？", "17番が教卓の前！？",
          speaker=6, speed=1.34, shot="face", fx_name="spiralBlue", se=("shock3.mp3", 0.56), intonation=1.40,
          layers=[L(f"{G}shock.png", 540, 740, 1090, speaking=True, anim="tremble")],
          marks=[{"type": "shockWedges", "x": 540, "y": 740, "size": 210}, {"type": "wavy", "x": 540, "y": 1080, "size": 110}]),

        # 26: Teacher confirms scrutiny
        S("green", "そこ居眠り\n**即バレ**席よ", "そこ居眠り即バレ席よ",
          speaker=4, speed=1.26, shot="bust",
          layers=[L(f"{T}laugh.png", 540, 655, 940, speaking=True, anim="nod")],
          marks=[{"type": "sparkle", "x": 810, "y": 760, "size": 90}]),

        # 27: And 1 is back corner!
        S("navy", "逆に**1番**は\n後ろの端！", "1番は後ろの端！",
          speaker=3, speed=1.38, shot="bust", fx_name="burstYellow", se=("flash2.mp3", 0.52),
          layers=[L(f"{B}kuji1.png", 540, 730, 1040, speaking=True, anim="hop")],
          marks=[{"type": "glint", "x": 820, "y": 820, "size": 85}, {"type": "accent", "x": 540, "y": 840, "size": 480}]),

        # 28: Haruto opens his slip!
        S("navy", "ハルトも\nクジを開くと", "ハルトもクジを開くと",
          speaker=3, speed=1.38, shot="bust", se=("drum-roll1.mp3", 0.52),
          layers=[L(f"{K}smile.png", 540, 660, 940, anim="breathe")],
          marks=[{"type": "exclaim", "x": 800, "y": 750, "size": 130}]),

        # 29: Haruto is #2!
        S("orange", "俺**2番**だ！\n後ろの端！", "俺2番だ！後ろの端！",
          speaker=83, speed=1.30, shot="face", fx_name="burstYellow", flash=True, se=("jajean1.mp3", 0.58), intonation=1.25,
          layers=[L(f"{K}laugh.png", 540, 560, 1120, speaking=True, anim="hop")],
          marks=[{"type": "sparkle", "x": 260, "y": 760, "size": 100}, {"type": "accent", "x": 540, "y": 690, "size": 460}]),

        # 30: Haruto greets Boy!
        S("orange", "1番お前か\n**隣**よろしく", "1番お前か！隣よろしく",
          speaker=83, speed=1.30, shot="panR", se=("kira1.mp3", 0.50),
          layers=[
              L(f"{K}laugh.png", 320, 820, 720, speaking=True, anim="bob"),
              L(f"{B}smile.png", 760, 980, 720, anim="hop"),
          ],
          marks=[{"type": "sparkle", "x": 540, "y": 820, "size": 95}]),

        # 31: Gal rainbow vomit panic!
        S("red", "ウソでしょ\n**1番**返して！", "ウソでしょ1番返して",
          speaker=6, speed=1.34, shot="anger", camera="shake", fx_name="spiral", se=("incorrect1.mp3", 0.58), intonation=1.50, pitch=0.04,
          layers=[L(f"{G}haku.png", 540, 690, 1060, speaking=True, anim="tremble")],
          marks=[{"type": "shock", "x": 850, "y": 760, "size": 120}, {"type": "wavy", "x": 540, "y": 1040, "size": 110}]),

        # 32: Gal begs Boy
        S("pink", "お願いよ\n戻してぇ…", "お願いよ戻してえ",
          speaker=36, speed=1.34, shot="bust", se=("stunned1.mp3", 0.52),
          layers=[L(f"{G}uruuru.png", 540, 730, 1090, speaking=True, anim="shake")],
          marks=[{"type": "sweat", "x": 840, "y": 780, "size": 95}, {"type": "gloomLines", "x": 540, "y": 760, "size": 120}]),

        # 33: Teacher blocks trade-back
        S("green", "交換は**自己責任**\n前へどうぞ", "交換は自己責任！前へどうぞ",
          speaker=4, speed=1.26, shot="bust", fx_name="shuchu", se=("ban1.mp3", 0.56), intonation=1.20,
          layers=[L(f"{T}laugh.png", 540, 655, 940, speaking=True, anim="nod")],
          marks=[{"type": "glint", "x": 760, "y": 760, "size": 95}, {"type": "finger", "x": 840, "y": 1560, "size": 270, "rot": -16}]),

        # 34: Boy smugly refuses
        S("blue", "もう**交換**\n確定でしょ？", "もう交換確定でしょ",
          speaker=7, speed=1.38, shot="face", fx_name="burstManga", se=("shakin1.mp3", 0.58), intonation=1.25,
          layers=[L(f"{B}smug_kuji1.png", 540, 670, 1120, speaking=True, anim="wobble")],
          marks=[{"type": "stamp", "text": "自業自得！", "color": "#e8121e", "x": 280, "y": 1460, "size": 76, "rot": -12}, {"type": "accent", "x": 540, "y": 780, "size": 500}]),

        # 35: Boy thanks her with smug smirk
        S("blue", "譲ってくれ\nマジ**感謝**♪", "譲ってくれてマジ感謝",
          speaker=7, speed=1.38, shot="face", fx_name="burstYellow", se=("text-impact2.mp3", 0.58),
          layers=[L(f"{B}smug.png", 540, 670, 1120, speaking=True, anim="laugh")],
          marks=[{"type": "glint", "x": 790, "y": 780, "size": 95}, {"type": "accent", "x": 540, "y": 780, "size": 500}]),

        # 36: Aftermath - Gal watched by teacher at front row
        S("navy", "ギャルは前で\n**監視**地獄…", "ギャルは前で監視地獄",
          speaker=3, speed=1.38, shot="bust", fx_name="gloom", se=("chan-chan1.mp3", 0.48),
          layers=[
              L(f"{G}shock.png", 315, 910, 840, anim="sink"),
              L(f"{T}smile.png", 775, 820, 720, anim="nod"),
          ],
          marks=[{"type": "gloomLines", "x": 315, "y": 790, "size": 100}]),

        # 37: Boy & Haruto chilling in back row
        S("navy", "俺とハルト\n後ろで**快適**", "俺とハルト後ろで快適",
          speaker=3, speed=1.38, shot="panL", fx_name="sparkle", se=("kira2.mp3", 0.50),
          layers=[
              L(f"{B}laugh.png", 310, 980, 720, speaking=True, anim="hop"),
              L(f"{K}laugh.png", 765, 820, 720, anim="laugh"),
          ],
          marks=[{"type": "sparkle", "x": 540, "y": 820, "size": 95}]),

        # 38: Final loop-ready punchline!
        S("blue", "強奪**17番**\nお似合いだぜ", "奪った17お似合いだぜ",
          speaker=7, speed=1.38, shot="bust", fx_name="burstYellow", se=("chan-chan2.mp3", 0.55), hold=0.05,
          layers=[L(f"{B}smug_kuji1.png", 540, 700, 1060, speaking=True, anim="wobble")],
          marks=[{"type": "glint", "x": 820, "y": 820, "size": 90}, {"type": "stamp", "text": "スカッと！", "color": "#1d3aa6", "x": 280, "y": 1460, "size": 76, "rot": -10}]),
    ]

    assert 38 <= len(slides) <= 44, f"Slide count {len(slides)} not in 38..44"
    se_count = sum(1 for s in slides if s.get("se"))
    assert 26 <= se_count <= 34, f"SE count {se_count} not in 26..34"
    return slides


def measure_voice_timing_and_kana(ep: dict) -> tuple[float, list[str]]:
    """VOICEVOX /audio_query と /synthesis（メモリ上）で正確な尺と読みを確認する。"""
    urllib.request.urlopen(VOICEVOX_URL + "/version", timeout=3)
    slides = ep["slides"]
    total = 0.0
    kana_lines = []
    last = len(slides) - 1
    for i, s in enumerate(slides):
        text = s.get("speech", s["text"]).replace("\n", "")
        spk = s.get("speaker", ep["voice"]["speaker"])
        q_url = f"{VOICEVOX_URL}/audio_query?" + urllib.parse.urlencode({"text": text, "speaker": spk})
        req = urllib.request.Request(q_url, data=b"", headers={"Content-Type": "application/json"}, method="POST")
        q = json.loads(urllib.request.urlopen(req, timeout=30).read())
        kana_lines.append(f"{i:2d} [{spk:2d}] {q['kana']}  ({text})")
        q["speedScale"] = s.get("speed", ep["voice"]["speed"])
        if "intonation" in s:
            q["intonationScale"] = s["intonation"]
        if "pitch" in s:
            q["pitchScale"] = s["pitch"]
        q["prePhonemeLength"] = 0.02
        q["postPhonemeLength"] = 0.05
        q["pauseLengthScale"] = 0.6

        s_url = f"{VOICEVOX_URL}/synthesis?speaker={spk}"
        s_req = urllib.request.Request(s_url, data=json.dumps(q).encode(), headers={"Content-Type": "application/json"}, method="POST")
        wav_bytes = urllib.request.urlopen(s_req, timeout=60).read()
        with wave.open(io.BytesIO(wav_bytes)) as wf:
            vs = wf.getnframes() / wf.getframerate()
        sec = vs + (0.0 if i == last else 0.05) + s.get("hold", 0.0)
        n_frames = round(sec * 30) if i == last else math.ceil(sec * 30)
        dt = n_frames / 30.0
        s["seconds"] = round(dt, 3)
        total += dt
    return total, kana_lines


def main() -> None:
    ir_count = download_ir_sprites()
    sizes = build_all_props()
    slides = build_slides(sizes)

    ep = {
        "id": ID,
        "style": "chokotto",
        "fps": 30,
        "head": "pill",
        "capStyle": "pop",
        "charStyle": "clean",
        "camera": "jiwatto",
        "storyTitle": ["学園スカッと劇場", "席替えクジを"],
        "headAccent": "奪うギャル…",
        "headGlow": "rgba(255, 160, 40, 0.92)",
        "title": "【スカッと】席替えでイケメンの隣を狙うギャルが俺の17番クジを強奪→先生が「表を上下逆にして座れ」と言った結果www #2ch #スカッと #shorts",
        "bgm": {
            "file": "v3_honey_lemon.mp3",
            "title": "しゅわしゅわハニーレモン350ml",
            "credit": "しゃろう",
            "opentracks": 14621,
            "page": "https://opentracks.com/bgm/detail/14621",
        },
        "bgmVolume": 0.16,
        "seCredit": "効果音ラボ",
        "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {
            "protagonist": "seat_boy",
            "type": "teen-boy",
            "others": ["seat_gal", "seat_sensei", "seat_ikemen"],
            "firstFrame": "prop",
            "thumbAt": 44.0,
            "generated": ["v3_bg/school_classroom.jpg"],
            "irasutoyaCount": ir_count,
        },
        "thumb": {
            "style": "vs",
            "other": "v3_props/seat_gal_smug.png",
            "hero": "v3_props/seat_boy_smug.png",
            "prop": "v3_props/seat_kuji_17.png",
            "quote": "17番よこしなさい！\n地味は端っこね♪",
            "hook": "表が上下逆だと気づいた瞬間…",
            "label": "席替えクジ強奪の末路",
            "bg": "yellow",
        },
        "voice": {"speaker": 3, "speed": 1.32, "name": "ずんだもん"},
        "voiceNames": ["四国めたん", "青山龍星"],
        "description": "席替えで後列の17番を引いた俺。イケメンの隣を狙うギャルに17番を奪われ、最前列の1番を押し付けられてしまう。ところが担任の先生が一言「表を上下逆にして座れ」――！？\n\n※このお話はオリジナルのフィクションです。",
        "hashtags": ["スカッと", "学園コント", "2ch", "席替え", "Shorts"],
        "slides": slides,
    }

    try:
        total_sec, kana_lines = measure_voice_timing_and_kana(ep)
        print(f"VOICEVOX exact duration: {total_sec:.2f}s ({len(slides)} cuts)")
        # Show where thumbAt=44.0 lands
        acc = 0.0
        for idx, s in enumerate(slides):
            dt = s["seconds"]
            if acc <= 44.0 < acc + dt:
                print(f"thumbAt=44.0s lands on cut #{idx} ({acc:.2f}s..{acc+dt:.2f}s): {s['text']!r}")
            acc += dt
    except Exception as e:
        print(f"VOICEVOX timing skipped ({e})")

    OUT_JSON.write_text(json.dumps(ep, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    se_count = sum(1 for s in slides if s.get("se"))
    print(f"Generated {OUT_JSON.relative_to(ROOT)} | ir_count={ir_count} | cuts={len(slides)} | se={se_count} | props={len(sizes)}")


if __name__ == "__main__":
    main()
