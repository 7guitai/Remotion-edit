"""Episode 3 (receipt-mystery-v3-short): 【意味怖】深夜コンビニの長いレシート…

ゾッとミステリー・意味怖逆転系 (v3 / pill header + pop captions + clean sprites + jiwatto camera)
- public/story/v3_ir/rec_*.png にいらすとや素材をダウンロード（<= 20 点、実際は 13 点）
- public/story/v3_props/rec_*.png に PIL 加工・手持ち小道具・高解像度リサイズ版を出力
- src/episodes/receipt-mystery-v3-short.json を生成
"""
from __future__ import annotations

import colorsys
import json
import math
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import sprite_fx  # noqa: E402

EP_ID = "receipt-mystery-v3-short"
IR_DIR = ROOT / "public" / "story" / "v3_ir"
PROPS_DIR = ROOT / "public" / "story" / "v3_props"
SE_DIR = ROOT / "public" / "se"
OUT_JSON = ROOT / "src" / "episodes" / f"{EP_ID}.json"

F9 = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F7 = str(ROOT / "public" / "fonts" / "NotoSansJP-700.ttf")

# 許可された VOICEVOX 話者 ID（ずんだもん / 四国めたん / 青山龍星 のみ）
NAR_CRISP = 3       # ずんだもん（ノーマル）
NAR_WHISPER = 22    # ずんだもん（ささやき）
GIRL_NORMAL = 2     # 四国めたん（ノーマル）
GIRL_SCARED = 37    # 四国めたん（ヒソヒソ）
GIRL_WARM = 0       # 四国めたん（あまあま）
CLERK_EERIE = 86    # 青山龍星（囁き）
CLERK_WARM = 84     # 青山龍星（しっとり）
COP_CALM = 13       # 青山龍星（ノーマル）
COP_URGENT = 81     # 青山龍星（熱血）

ALLOWED_SPEAKERS = {
    NAR_CRISP, NAR_WHISPER,
    GIRL_NORMAL, GIRL_SCARED, GIRL_WARM,
    CLERK_EERIE, CLERK_WARM,
    COP_CALM, COP_URGENT,
}

# いらすとや素材 13 点（<= 15 点 / <= 20 点）
IRASUTOYA_URLS = {
    # Girl (businesswoman1 & businesswoman2) -> 6点
    "rec_girl_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEi8JRRCjHOhLUuKAHrh4QK86p9XQZbOpV03MmFLw1TcN3J2d3GZ56JgWc54CZyhFmYOGbJUhnE2_Uiqup8-ITlEmt3q2V6Z3vOVIYCRGpYqJpwdZxY5JdfNa7v3ntMefPOjAzt4mp2VePM/s1600/businesswoman1_smile.png",
    "rec_girl_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiYgN6jgik7dPoyuWLMlV0AhLuPTNEG2R71AYLeu6Bq_FBVuvq815EU70LfW13Mv8gsw-bmpkR6Lt0w6aAwczwGDPGWCiSynlkbpVPQh0a2nedv0KKYIvSaBFuSpWvnhRTywJZN1NkoruI/s1600/businesswoman1_angry.png",
    "rec_girl_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhKTJpYqJ3Q52VldhgzoKghnRdbTAXosCe8dqcD-8Y-xlXO4VdgggojywjaoUZp7F7QQNfhALln3DITNc8HVW3V7HzaMpv-qPHBr7iyZORViVsEpTK2hZ63PfMqgFcxAo4pw8omQXuu6WQ/s1600/businesswoman1_cry.png",
    "rec_girl_shock.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjKaEMp9kumLUtepjntupIrR5waU756ZQSGyLv3Xyk0b9edCSAPX_cuLHkXjrzbWpZA9oWkaAPDuDRrkDOTZtavyKEpzuedOb2Hob8QnkpedUo4IPvIpMNOczUOmMyl2jU4WfvmZI0MPdw/s1600/businesswoman2_shock.png",
    "rec_girl_surprise.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhwncH7UrGjHcSEHMWK6j5rsRxpqfN05TjMfpVLoGVHY4qlEpS3vVnD_dKiZVds03J8ymyiq5pGRIS8S0dVi8FLwlxDROBtJz4z2S1bBw06O-NeLETNYRHIGWpn9eEPw2g760MP-xmxiI0/s1600/businesswoman2_surprise.png",
    "rec_girl_think.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjuZeloxxHAaGgjzR0cobBKH5Lc2AStTeijXZLtNXiq4CapEGGub8JNKcvOIeVsoSKEPTk1KBT10bdupEbXGUOoRwi6L_3lOHs7EcUKgODAkMMddLdQ-IcYupkwE_jptbK6YlPuMnabE-A/s1600/businesswoman2_think.png",
    # Clerk (apron_man1 & apron_man2) -> 4点
    "rec_clerk_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjEdq7rX8ZHVjEGQsrKywBnaw3C_Azn0GgDHJ5R7Oeu7mZfAIHyAAcetDFQ12_HET10siw4CJyw1MbqI9SUENfjp1skprti8ti-3OZztvqXZVRdBukw65aQRdxM3Y59bT7iSLyYBi-bPmeX/s1600/apron_man1-1smile.png",
    "rec_clerk_shock.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEj8apXyyr-cp-0SKo6dt4-cYDlH_mYAXVf52F3heoV0OhIMVxWC3LBAUu1Me7F8Pz0TF6NbB_8pH-UF1V-bDxn8KUwHvuZfNynHtCYFai37KIg3Pa66VQcQNWHg4I8pIOHN9Ljhq2qyjUi3/s1600/apron_man2-2shock.png",
    "rec_clerk_surprise.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjG17pt_86ev7LRrhbfyV87eiX_s0gqTUaT3cXWbnaYXD63SLU_Z_Nx6jU2GosIBG1OfRpd4UkUDX7Ojjnc8wCm4QjY8ozbZWSMv9VQUlEzfD9UIRCZ3rbb4bLzFvbkSKxlISE7C1ERrRwx/s1600/apron_man2-3surprise.png",
    "rec_clerk_think.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgNwSGRXl5nK1zK6ujrhcNqpi9yqjJtmeX-ovNK5DbbkJ0J2fsLK5KROVR56ZFJmefjEKVwo_yRJBZGYqm-6hO5cX2EAVGyR9QMD_5q0VaE3v8rHHw5JAv6q9r15MWm6dQPoiDUxV_rw9X1/s1600/apron_man2-4think.png",
    # Police Officer -> 3点
    "rec_cop_serious.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiT9sO5_Eoe2fxyyGn0_ptpaoK7NKRzm9-GtycbYzERThuoeZwlklMoW450R890jsitic2Chu2iYkPM9JxOMCLWRobVtYv-Y_Cf6fOmxpBAtGHWlzBqCzr33QeTWWjfy6dmcXdPQv0xFiIm/s1600/job_police_musen_serious_man.png",
    "rec_cop_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhbDKX1pbzNKTx3-NIpU3aGkcja_UThQrqg1yxSJM85KTT6NnZbP9zI3_UhBeTgcFF1iymXCOws47M9iEZ1HFTecm00C0m6h40SR36ry9r5gd_1RgHV4JGNj65PYWJ4Am_hgGp-gbvVp1N6/s1600/job_police_musen_man.png",
    "rec_cop_shirt.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiDHQbU9gn3QLmJxFIz0Z5YTjeDRPTqhRTl2H_J4frJUZY-Tva5iO-3lmcP50UbhyphenhyphenWAlDpkpR8f7UjP319TnfydMA8XGhA-c2RjjnOrx9skt3sXMPa99OQ6rLGNZKXifL96LKoGumVsIiZY/s1600/police_shirt_man2_middle.png",
}


def download_irasutoya() -> int:
    IR_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in IRASUTOYA_URLS.items():
        dst = IR_DIR / fname
        if not dst.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=45) as res:
                dst.write_bytes(res.read())
    ir_files = sorted(IR_DIR.glob("rec_*.png"))
    assert len(ir_files) <= 20, f"Irasutoya limit exceeded: {len(ir_files)} > 20"
    assert len(ir_files) == len(IRASUTOYA_URLS), f"Expected {len(IRASUTOYA_URLS)}, found {len(ir_files)}"
    return len(ir_files)


def trim_sym(im: Image.Image, pad: int = 20, bot_pad: int = 4) -> Image.Image:
    im = im.convert("RGBA")
    bbox = im.getbbox()
    if not bbox:
        return im
    c = im.crop(bbox)
    out = Image.new("RGBA", (c.width + pad * 2, c.height + pad + bot_pad), (0, 0, 0, 0))
    out.paste(c, (pad, pad), c)
    return out


def tint_girl_lavender(im: Image.Image) -> Image.Image:
    """スーツのジャケット部分を柔らかなカジュアル・ラベンダーパーカー/カーディガン色へ変更。"""
    base = sprite_fx.upscale_crisp(trim_sym(im), 900).convert("RGBA")
    arr = np.array(base).astype(np.float32)
    h, _ = arr.shape[:2]
    y_cut = int(h * 0.625)
    sub = arr[y_cut:] / 255.0
    rgb = sub[..., :3]
    mx = rgb.max(axis=-1)
    is_skin = (rgb[..., 0] > 0.62) & (rgb[..., 1] > 0.42) & ((rgb[..., 0] - rgb[..., 2]) > 0.09)
    is_jacket = (sub[..., 3] > 0.1) & (~is_skin) & (rgb[..., 2] > rgb[..., 0] + 0.02) & (mx >= 0.22)
    ys, xs = np.where(is_jacket)
    for yy, xx in zip(ys, xs):
        r, g, b = rgb[yy, xx]
        hh, ss, vv = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        hh = (hh + 0.14) % 1.0
        if not (0.70 <= hh <= 0.78):
            hh = 0.735
        ss = min(0.54, max(0.32, ss * 1.45))
        vv = min(0.92, vv * 1.48)
        nr, ng, nb = colorsys.hsv_to_rgb(hh, ss, vv)
        arr[y_cut + yy, xx, 0] = nr * 255.0
        arr[y_cut + yy, xx, 1] = ng * 255.0
        arr[y_cut + yy, xx, 2] = nb * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def tint_clerk_konbini(im: Image.Image) -> Image.Image:
    """緑エプロンを濃紺コンビニ制服ベスト（hue_shift=0.25）へ変更。口・鼻の誤着色防止のため y_min_ratio=0.61。"""
    base = sprite_fx.upscale_crisp(trim_sym(im), 900)
    return sprite_fx.tint_clothes(base, hue_shift=0.25, sat_min=0.45, y_min_ratio=0.61)


def make_girl_relieved(g_smile: Image.Image) -> Image.Image:
    """安堵の笑顔＋ほっぺ赤面＋目の下にかわいい嬉し涙。"""
    g_rel = sprite_fx.add_blush_tears(g_smile, cheek_y_ratio=0.45, tear=False)
    arr = np.array(g_rel)
    ys, xs = np.where(arr[..., 3] > 30)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    cx = (x0 + x1) // 2
    bw, bh = x1 - x0, y1 - y0
    d = ImageDraw.Draw(g_rel)
    for sx in (-1, 1):
        tx = cx + sx * int(bw * 0.165)
        ty = y0 + int(bh * 0.415)
        rw, rh = max(11, int(bw * 0.020)), max(15, int(bw * 0.030))
        d.ellipse([tx - rw, ty, tx + rw, ty + rh], fill=(135, 215, 255, 235))
    return g_rel


def add_hand_on_prop(im: Image.Image, hx_ratio: float, hy_ratio: float, r_ratio: float = 0.044) -> Image.Image:
    base = im.convert("RGBA")
    d = ImageDraw.Draw(base)
    hx = int(base.width * hx_ratio)
    hy = int(base.height * hy_ratio)
    r = max(14, int(base.width * r_ratio))
    d.ellipse(
        [hx - r * 1.05, hy - r * 0.85, hx + r * 1.05, hy + r * 0.85],
        fill=(250, 208, 175, 255),
        outline=(140, 100, 75, 255),
        width=max(3, r // 8),
    )
    return base


def make_receipt_prop() -> Image.Image:
    """長い白いレシート小道具（赤丸マーカー「すぐ裏を見ろ！」付き）。"""
    rw, rh = 560, 1120
    rec = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))
    d = ImageDraw.Draw(rec)
    mx, top_y, bot_y = 54, 36, rh - 36
    pts = []
    step = 22
    for x in range(mx, rw - mx + 1, step):
        pts.append((x, top_y if ((x - mx) // step) % 2 == 0 else top_y + 15))
    pts.append((rw - mx, top_y + 8))
    pts.append((rw - mx, bot_y - 8))
    for x in range(rw - mx, mx - 1, -step):
        pts.append((x, bot_y if ((x - mx) // step) % 2 == 0 else bot_y - 15))
    d.polygon(pts, fill=(252, 251, 246, 255), outline=(92, 88, 82, 255), width=5)

    f_hdr = ImageFont.truetype(F9, 42)
    f_sub = ImageFont.truetype(F7, 26)
    f_it = ImageFont.truetype(F7, 30)
    f_tot = ImageFont.truetype(F9, 34)
    f_hi = ImageFont.truetype(F9, 44)

    d.text((rw // 2, 108), "ミドリマート", font=f_hdr, fill=(32, 34, 40, 255), anchor="mm")
    d.text((rw // 2, 154), "深夜店  01:14", font=f_sub, fill=(98, 100, 110, 255), anchor="mm")
    d.line([(82, 190), (rw - 82, 190)], fill=(130, 132, 138, 255), width=4)

    items = [
        ("メロンパン", "¥160"),
        ("緑茶 500ml", "¥150"),
        ("合計", "¥310"),
        ("お預り", "¥500"),
        ("お釣り", "¥190"),
    ]
    y = 240
    for i, (nm, pr) in enumerate(items):
        if i == 2:
            d.line([(82, y - 12), (rw - 82, y - 12)], fill=(150, 150, 156, 255), width=3)
            y += 14
        font_use = f_tot if i == 2 else f_it
        d.text((86, y), nm, font=font_use, fill=(38, 38, 44, 255), anchor="lm")
        d.text((rw - 86, y), pr, font=font_use, fill=(38, 38, 44, 255), anchor="rm")
        y += 54

    d.line([(82, y + 10), (rw - 82, y + 10)], fill=(150, 150, 156, 255), width=3)
    for ly in range(y + 54, y + 305, 45):
        d.line([(104, ly), (rw - 104, ly)], fill=(208, 210, 215, 255), width=3)

    hy = 860
    d.rounded_rectangle([74, hy - 52, rw - 74, hy + 52], 14, fill=(255, 240, 155, 230))
    d.text((rw // 2, hy), "すぐ裏を見ろ！", font=f_hi, fill=(205, 16, 30, 255), anchor="mm")
    d.ellipse([48, hy - 68, rw - 48, hy + 68], outline=(230, 18, 34, 250), width=11)
    d.ellipse([54, hy - 62, rw - 42, hy + 72], outline=(230, 18, 34, 200), width=6)

    bx = 108
    for k in range(38):
        bw = 4 if k % 3 == 0 else (2 if k % 2 == 0 else 6)
        if k % 2 == 0:
            d.rectangle([bx, 972, bx + bw, 1028], fill=(38, 40, 46, 255))
        bx += bw + 4
    return rec


def make_melonpan_tea_prop() -> Image.Image:
    """メロンパンと緑茶ペットボトル（いらすとや風太線）。"""
    mw, mh = 920, 680
    mt = Image.new("RGBA", (mw, mh), (0, 0, 0, 0))
    md = ImageDraw.Draw(mt)
    LINE = (75, 52, 38, 255)
    md.rounded_rectangle([60, 420, 860, 620], 30, fill=(130, 142, 158, 255), outline=LINE, width=10)
    md.rounded_rectangle([95, 445, 825, 590], 20, fill=(105, 118, 134, 255), outline=LINE, width=6)
    md.ellipse([155, 265, 485, 535], fill=(242, 196, 110, 255), outline=LINE, width=10)
    md.ellipse([185, 290, 440, 450], fill=(252, 214, 134, 255))
    for gx in range(215, 450, 58):
        md.line([(gx, 285), (gx - 35, 510)], fill=(198, 140, 65, 255), width=7)
    for gy in range(315, 495, 54):
        md.line([(175, gy), (465, gy + 18)], fill=(198, 140, 65, 255), width=7)
    md.rounded_rectangle([555, 165, 755, 535], 38, fill=(115, 190, 88, 255), outline=LINE, width=10)
    md.polygon([(575, 175), (615, 105), (695, 105), (735, 175)], fill=(195, 230, 165, 255), outline=LINE, width=10)
    md.rounded_rectangle([612, 58, 698, 112], 10, fill=(45, 138, 62, 255), outline=LINE, width=8)
    md.rectangle([559, 255, 751, 415], fill=(38, 128, 56, 255), outline=LINE, width=7)
    md.text((655, 335), "緑茶", font=ImageFont.truetype(F9, 62), fill=(250, 248, 225, 255), anchor="mm")
    return mt


def make_stalker_shadow_prop() -> Image.Image:
    """不気味な黒い男のシルエット（滑らかなコート・フード輪郭＋冷たい眼光）。"""
    sw, sh = 900, 1200
    st = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(st)
    body_pts = []
    for t in np.linspace(0, 1, 24):
        x = 135 + 150 * (1 - math.cos(t * math.pi / 2))
        y = 1200 - 650 * math.sin(t * math.pi / 2)
        body_pts.append((x, y))
    body_pts.extend([(295, 480), (370, 440), (530, 440), (605, 480)])
    for t in np.linspace(1, 0, 24):
        x = 765 - 150 * (1 - math.cos(t * math.pi / 2))
        y = 1200 - 650 * math.sin(t * math.pi / 2)
        body_pts.append((x, y))
    d.polygon(body_pts, fill=(10, 13, 24, 248), outline=(56, 74, 118, 235), width=7)
    d.ellipse([295, 110, 605, 455], fill=(8, 10, 18, 252), outline=(62, 82, 132, 235), width=7)
    d.polygon([(275, 475), (345, 390), (450, 445), (555, 390), (625, 475), (545, 550), (355, 550)],
              fill=(16, 20, 34, 255), outline=(68, 92, 148, 235), width=5)
    d.polygon([(365, 290), (415, 298), (408, 309), (370, 304)], fill=(215, 232, 255, 215))
    d.polygon([(535, 290), (485, 298), (492, 309), (530, 304)], fill=(215, 232, 255, 215))
    return st.filter(ImageFilter.GaussianBlur(0.9))


def build_props() -> dict[str, int]:
    PROPS_DIR.mkdir(parents=True, exist_ok=True)
    widths: dict[str, int] = {}

    def save_sprite(name: str, im: Image.Image, min_w: int = 900) -> None:
        up = sprite_fx.upscale_crisp(im, min_w=min_w)
        out = PROPS_DIR / name
        up.save(out)
        widths[f"v3_props/{name}"] = up.width

    rec = make_receipt_prop()
    melon = make_melonpan_tea_prop()
    stalker = make_stalker_shadow_prop()
    save_sprite("rec_receipt_prop.png", rec, min_w=900)
    save_sprite("rec_melonpan_tea.png", melon, min_w=900)
    save_sprite("rec_stalker_shadow.png", stalker, min_w=900)

    # Girl sprites (lavender casual cardigan/hoodie)
    g_smile = tint_girl_lavender(Image.open(IR_DIR / "rec_girl_smile.png"))
    g_angry = tint_girl_lavender(Image.open(IR_DIR / "rec_girl_angry.png"))
    g_cry = tint_girl_lavender(Image.open(IR_DIR / "rec_girl_cry.png"))
    g_shock = tint_girl_lavender(Image.open(IR_DIR / "rec_girl_shock.png"))
    g_surp = tint_girl_lavender(Image.open(IR_DIR / "rec_girl_surprise.png"))
    g_think = tint_girl_lavender(Image.open(IR_DIR / "rec_girl_think.png"))

    g_dread = sprite_fx.add_gloom_forehead(g_surp, top_ratio=0.14, bot_ratio=0.42)
    g_relieved = make_girl_relieved(g_smile)
    g_with_rec = add_hand_on_prop(
        sprite_fx.compose_held_prop(g_think, rec, x_ratio=0.80, y_ratio=0.77, prop_w_ratio=0.28, angle=-10),
        0.66, 0.80, r_ratio=0.044,
    )
    g_shock_rec = add_hand_on_prop(
        sprite_fx.compose_held_prop(g_shock, rec, x_ratio=0.80, y_ratio=0.77, prop_w_ratio=0.28, angle=-8),
        0.66, 0.80, r_ratio=0.044,
    )

    for fname, img in [
        ("rec_girl_smile.png", g_smile),
        ("rec_girl_angry.png", g_angry),
        ("rec_girl_cry.png", g_cry),
        ("rec_girl_shock.png", g_shock),
        ("rec_girl_surprise.png", g_surp),
        ("rec_girl_think.png", g_think),
        ("rec_girl_dread.png", g_dread),
        ("rec_girl_relieved.png", g_relieved),
        ("rec_girl_with_receipt.png", g_with_rec),
        ("rec_girl_shock_receipt.png", g_shock_rec),
    ]:
        save_sprite(fname, img, min_w=900)

    # Clerk sprites (dark konbini vest + creepy/warm variants)
    c_warm = tint_clerk_konbini(Image.open(IR_DIR / "rec_clerk_smile.png"))
    c_shock = tint_clerk_konbini(Image.open(IR_DIR / "rec_clerk_shock.png"))
    c_urgent = tint_clerk_konbini(Image.open(IR_DIR / "rec_clerk_surprise.png"))
    c_think = tint_clerk_konbini(Image.open(IR_DIR / "rec_clerk_think.png"))

    c_eerie = sprite_fx.add_gloom_forehead(c_warm, top_ratio=0.14, bot_ratio=0.41)
    c_ominous = sprite_fx.add_gloom_forehead(c_think, top_ratio=0.14, bot_ratio=0.41)
    c_eerie_rec = add_hand_on_prop(
        sprite_fx.compose_held_prop(c_eerie, rec, x_ratio=0.80, y_ratio=0.77, prop_w_ratio=0.28, angle=-11),
        0.66, 0.80, r_ratio=0.044,
    )

    for fname, img in [
        ("rec_clerk_warm.png", c_warm),
        ("rec_clerk_eerie.png", c_eerie),
        ("rec_clerk_eerie_receipt.png", c_eerie_rec),
        ("rec_clerk_ominous.png", c_ominous),
        ("rec_clerk_urgent.png", c_urgent),
        ("rec_clerk_shock.png", c_shock),
    ]:
        save_sprite(fname, img, min_w=900)

    # Police officer sprites (upscaled >= 900)
    for fname in ("rec_cop_serious.png", "rec_cop_smile.png", "rec_cop_shirt.png"):
        im = trim_sym(Image.open(IR_DIR / fname))
        save_sprite(fname, im, min_w=900)

    return widths


def build_slides(widths: dict[str, int]) -> list[dict]:
    KONBINI = "v3_bg/konbini_night.jpg"
    KOBAN = "v3_bg/koban_night.jpg"

    def L(
        src: str,
        x: int,
        y: int,
        w: int,
        speaking: bool = False,
        anim: str = "breathe",
        enter: str = "none",
        flip: bool = False,
        char: bool = True,
        outline: bool | None = None,
    ) -> dict:
        assert src in widths, f"Unknown sprite: {src}"
        d: dict = {
            "src": src,
            "x": x,
            "y": y,
            "w": w,
            "srcW": widths[src],
            "char": char,
            "anim": anim,
            "enter": enter,
        }
        if speaking:
            d["speaking"] = True
        if flip:
            d["flip"] = True
        if outline is not None:
            d["outline"] = outline
        return d

    def SE(file: str, at: float = 0.0, volume: float = 0.55) -> dict:
        assert (SE_DIR / file).exists(), f"Missing SE file: {file}"
        return {"file": file, "at": at, "volume": volume}

    def cut(
        cap: str,
        text: str,
        layers: list[dict],
        speech: str | None = None,
        speaker: int = NAR_CRISP,
        speed: float = 1.25,
        bg: str | None = KONBINI,
        bg_blur: bool = False,
        fx: str | None = None,
        fx_color: str | None = None,
        marks: list[dict] | None = None,
        se: dict | list[dict] | None = None,
        shot: str = "bust",
        flash: bool = False,
        flash_color: str | None = None,
        camera: str | None = None,
        card: dict | None = None,
        pitch: float | None = None,
        intonation: float | None = None,
        hold: float | None = None,
        cap_highlight: str | None = None,
    ) -> dict:
        sp = speech if speech is not None else text.replace("**", "").replace("\n", "")
        s: dict = {
            "type": "story",
            "cap": cap,
            "text": text,
            "speech": sp,
            "seconds": 1.3,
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
        if se:
            s["se"] = se
        if flash:
            s["flash"] = True
        if flash_color:
            s["flashColor"] = flash_color
        if camera:
            s["camera"] = camera
        if card:
            s["card"] = card
        if pitch is not None:
            s["pitch"] = pitch
        if intonation is not None:
            s["intonation"] = intonation
        if hold is not None:
            s["hold"] = hold
        if cap_highlight:
            s["capHighlight"] = cap_highlight
        return s

    def nar(text: str, layers: list[dict], spk: int = NAR_CRISP, **kw) -> dict:
        return cut("navy", text, layers, speaker=spk, speed=1.13, **kw)

    def girl(text: str, layers: list[dict], spk: int = GIRL_NORMAL, **kw) -> dict:
        return cut("pink", text, layers, speaker=spk, speed=1.10, **kw)

    def clerk(text: str, layers: list[dict], cap: str = "purple", spk: int = CLERK_EERIE, **kw) -> dict:
        return cut(cap, text, layers, speaker=spk, speed=1.07, pitch=-0.02, **kw)

    def cop(text: str, layers: list[dict], spk: int = COP_CALM, **kw) -> dict:
        return cut("blue", text, layers, speaker=spk, speed=1.15, pitch=0.02, **kw)

    # 39カット構成（目標 52-60秒・各カット1.2-1.7秒でテンポよく展開）
    slides = [
        # 0: 0s Hook (firstFrame: "scene")
        clerk(
            "これ…絶対に\n**1人で**見てね",
            [
                L("v3_props/rec_clerk_eerie_receipt.png", 315, 900, 660, speaking=True, anim="breathe", enter="none"),
                L("v3_props/rec_girl_surprise.png", 770, 915, 660, anim="tremble", enter="none"),
            ],
            speech="これぜったいひとりでみてね",
            bg=KONBINI,
            fx="darkVignette",
            shot="hook",
            marks=[
                {"type": "gloomMask", "x": 315, "y": 1025, "size": 150},
                {"type": "glint", "x": 525, "y": 1270, "size": 80},
            ],
            se=SE("fear1.mp3", 0.0, 0.55),
        ),
        # 1: 時刻と場所
        nar(
            "深夜1時の\nコンビニ",
            [L("v3_props/rec_girl_smile.png", 540, 865, 820, anim="bob")],
            speech="しんやいちじのコンビニ",
            bg=KONBINI,
            se=SE("papa1.mp3", 0.0, 0.5),
        ),
        # 2: 買ったもの（小道具）
        nar(
            "パンとお茶\n1個ずつ",
            [L("v3_props/rec_melonpan_tea.png", 540, 960, 800, anim="float", char=False)],
            speech="パンとおちゃいっこずつ",
            bg=KONBINI,
            bg_blur=True,
            shot="bust",
            se=SE("tin1.mp3", 0.0, 0.55),
        ),
        # 3: 会計確認
        girl(
            "310円\nですよね",
            [L("v3_props/rec_girl_smile.png", 540, 865, 820, speaking=True, anim="nod")],
            speech="さんびゃくじゅうえんですよね",
            bg=KONBINI,
        ),
        # 4: 無言の店員
        nar(
            "店員は無言で\nレジを打つ",
            [L("v3_props/rec_clerk_ominous.png", 540, 865, 820, anim="breathe")],
            speech="むごんでレジをうつ",
            bg=KONBINI,
            marks=[{"type": "gloomLines", "x": 540, "y": 910, "size": 110}],
            se=SE("anxiety-piano1.mp3", 0.0, 0.5),
        ),
        # 5: 長いレシート出現
        nar(
            "出たのは\n**40cm**の紙",
            [L("v3_props/rec_receipt_prop.png", 540, 740, 480, anim="stretch", enter="pop", char=False)],
            speech="よんじっせんちのかみ",
            bg=KONBINI,
            bg_blur=True,
            shot="face",
            marks=[{"type": "question", "x": 830, "y": 820, "size": 115}],
            se=SE("surprise1.mp3", 0.0, 0.55),
        ),
        # 6: 少女の疑問
        girl(
            "パン1個で\n長すぎ…",
            [L("v3_props/rec_girl_with_receipt.png", 540, 865, 820, speaking=True, anim="sway")],
            speech="パンいっこでながすぎ",
            bg=KONBINI,
            marks=[{"type": "question", "x": 250, "y": 920, "size": 100}],
        ),
        # 7: 店員の不気味な視線
        nar(
            "店員の目が\n暗く光る",
            [L("v3_props/rec_clerk_eerie.png", 540, 865, 820, anim="breathe")],
            spk=NAR_WHISPER,
            speech="てんいんのめがひかる",
            bg=KONBINI,
            fx="darkVignette",
            shot="face",
            marks=[
                {"type": "gloomMask", "x": 540, "y": 1030, "size": 195},
                {"type": "glint", "x": 650, "y": 1160, "size": 75},
            ],
            se=SE("eye-shine1.mp3", 0.0, 0.55),
        ),
        # 8: 家で1人で見て
        clerk(
            "家で1人で見て\n今は開くな",
            [L("v3_props/rec_clerk_eerie_receipt.png", 540, 865, 820, speaking=True, anim="lunge")],
            speech="いえでみていまはひらくな",
            bg=KONBINI,
            fx="darkVignette",
            shot="face",
            marks=[{"type": "gloomMask", "x": 540, "y": 1030, "size": 195}],
            se=SE("shock1.mp3", 0.0, 0.55),
        ),
        # 9: 少女おびえ
        girl(
            "え…何なの\nこれ…",
            [L("v3_props/rec_girl_dread.png", 540, 865, 820, speaking=True, anim="tremble")],
            spk=GIRL_SCARED,
            speech="なんなのこれ",
            bg=KONBINI,
            marks=[{"type": "sweat", "x": 800, "y": 980, "size": 95}],
            se=SE("shivering1.mp3", 0.0, 0.5),
        ),
        # 10: 夜道へ
        nar(
            "震えながら\n夜道を歩く",
            [L("v3_props/rec_girl_shock.png", 540, 865, 820, anim="tremble")],
            speech="ふるえてよみちをあるく",
            bg=KOBAN,
            fx="gloom",
            marks=[{"type": "wavy", "x": 540, "y": 1220, "size": 100}],
            se=SE("approaching-fear1.mp3", 0.0, 0.55),
        ),
        # 11: 後ろの視線
        nar(
            "背後から\n嫌な気配",
            [
                L("v3_props/rec_stalker_shadow.png", 255, 880, 560, anim="sway"),
                L("v3_props/rec_girl_dread.png", 785, 1110, 620, anim="tremble"),
            ],
            spk=NAR_WHISPER,
            speech="はいごからいやなけはい",
            bg=KOBAN,
            fx="darkVignette",
            shot="panL",
            marks=[{"type": "sweat", "x": 920, "y": 1220, "size": 85}],
            se=SE("fear1.mp3", 0.0, 0.45),
        ),
        # 12: 怖くて早足
        girl(
            "気のせい…\n早く帰ろう",
            [L("v3_props/rec_girl_dread.png", 540, 865, 820, speaking=True, anim="tremble")],
            spk=GIRL_SCARED,
            speech="きのせいはやくかえろう",
            bg=KOBAN,
            marks=[{"type": "wavy", "x": 540, "y": 1220, "size": 95}],
        ),
        # 13: 交番の光の下で止まる
        nar(
            "交番の前で\n立ち止まる",
            [L("v3_props/rec_girl_with_receipt.png", 540, 865, 820, anim="breathe")],
            speech="こうばんのまえでとまる",
            bg=KOBAN,
            marks=[{"type": "exclaim", "x": 240, "y": 930, "size": 105}],
            se=SE("clearing1.mp3", 0.0, 0.5),
        ),
        # 14: 疑問再燃
        girl(
            "やっぱり\n長すぎる…",
            [L("v3_props/rec_girl_with_receipt.png", 540, 865, 820, speaking=True, anim="nod")],
            speech="やっぱりながすぎる",
            bg=KOBAN,
            bg_blur=True,
            marks=[{"type": "question", "x": 240, "y": 930, "size": 105}],
        ),
        # 15: レシートを開く
        nar(
            "光の下で\n広げてみた",
            [L("v3_props/rec_receipt_prop.png", 540, 740, 490, anim="float", char=False)],
            speech="ひかりのしたでひろげた",
            bg=KOBAN,
            bg_blur=True,
            shot="face",
            marks=[{"type": "glint", "x": 755, "y": 1350, "size": 95}],
            se=SE("message-display1.mp3", 0.0, 0.6),
        ),
        # 16: Card 1 (Receipt Front)
        nar(
            "一番下に\n**すぐ裏を見ろ**",
            [],
            speech="いちばんしたにすぐうらをみろ",
            bg=KOBAN,
            bg_blur=True,
            fx="shuchu",
            fx_color="#3f74e8",
            shot="still",
            hold=0.18,
            card={
                "type": "receipt",
                "store": "ミドリマート深夜店",
                "date": "01:14",
                "items": [
                    {"name": "メロンパン", "price": "¥160"},
                    {"name": "緑茶", "price": "¥150"},
                    {"name": "すぐ裏を見ろ", "price": "¥0", "highlight": True},
                ],
                "total": "¥310",
                "x": 540,
                "y": 1180,
                "w": 940,
            },
            se=SE("shock2.mp3", 0.0, 0.6),
        ),
        # 17: 少女の動揺
        girl(
            "えっ…\n裏を見る？",
            [L("v3_props/rec_girl_shock_receipt.png", 540, 865, 820, speaking=True, anim="tremble")],
            spk=GIRL_SCARED,
            speech="えっうらをみる",
            bg=KOBAN,
            bg_blur=True,
            fx="spiralBlue",
            shot="face",
            marks=[{"type": "shockWedges", "x": 540, "y": 870, "size": 190}],
            se=SE("surprise1.mp3", 0.0, 0.6),
        ),
        # 18: 裏返す溜め
        nar(
            "震える手で\n裏返すと",
            [L("v3_props/rec_girl_dread.png", 540, 865, 820, anim="tremble")],
            spk=NAR_WHISPER,
            speech="ふるえてうらがえすと",
            bg=KOBAN,
            bg_blur=True,
            fx="darkVignette",
            shot="face",
            marks=[{"type": "wavy", "x": 540, "y": 1200, "size": 100}],
            se=SE("drum-roll1.mp3", 0.0, 0.55),
        ),
        # 19: Card 2 (Receipt Back - Red Flash!)
        nar(
            "裏の文字に\n凍りついた",
            [],
            speech="うらのもじにこおりついた",
            bg=KOBAN,
            bg_blur=True,
            fx="shuchu",
            fx_color="#ff2233",
            flash=True,
            flash_color="#ff2233",
            shot="still",
            hold=0.25,
            card={
                "type": "receipt",
                "store": "ミドリマート深夜店",
                "items": [],
                "backNote": "後ろの黒い男に\n300m つけられてる。\n今すぐ交番に入れ！\n警察は俺が呼んだ",
                "showBack": True,
                "stamp": "緊急警告",
                "x": 540,
                "y": 1180,
                "w": 940,
            },
            se=SE("shock3.mp3", 0.0, 0.65),
        ),
        # 20: 衝撃のリピート
        nar(
            "**300m**も\n後ろに！？",
            [L("v3_props/rec_girl_shock.png", 540, 865, 820, anim="tremble")],
            speech="さんびゃくメートルもうしろに",
            bg=KOBAN,
            bg_blur=True,
            fx="spiralBlue",
            shot="face",
            marks=[{"type": "shock", "x": 540, "y": 840, "size": 210}],
            se=SE("stunned1.mp3", 0.0, 0.6),
        ),
        # 21: 恐怖の自覚
        girl(
            "ずっと後ろに\nいたの…",
            [L("v3_props/rec_girl_cry.png", 540, 865, 820, speaking=True, anim="tremble")],
            spk=GIRL_SCARED,
            speech="ずっとうしろにいたの",
            bg=KOBAN,
            fx="gloom",
            marks=[{"type": "sweat", "x": 790, "y": 980, "size": 95}],
        ),
        # 22: 振り向き
        nar(
            "恐る恐る\n振り返ると",
            [L("v3_props/rec_girl_dread.png", 540, 865, 820, anim="shake")],
            speech="そっとふりかえると",
            bg=KOBAN,
            fx="darkVignette",
            marks=[{"type": "exclaim", "x": 240, "y": 920, "size": 110}],
            se=SE("gust1.mp3", 0.0, 0.55),
        ),
        # 23: 黒い男出現 (Peak 2!)
        nar(
            "暗がりに\n**黒い影**！！",
            [L("v3_props/rec_stalker_shadow.png", 540, 740, 800, anim="slam")],
            speech="くらがりにくろいかげ！",
            bg=KOBAN,
            fx="shuchu",
            fx_color="#0e1426",
            flash=True,
            flash_color="#ff2233",
            shot="face",
            marks=[{"type": "shockWedges", "x": 540, "y": 790, "size": 210}],
            se=SE("shock1.mp3", 0.0, 0.7),
        ),
        # 24: 少女の悲鳴
        girl(
            "ひっ…！\n本当にいた！",
            [L("v3_props/rec_girl_shock.png", 540, 865, 820, speaking=True, anim="rage")],
            spk=GIRL_NORMAL,
            speech="ひっ！ほんとうにいた！",
            bg=KOBAN,
            fx="spiral",
            shot="anger",
            pitch=0.04,
            intonation=1.4,
            marks=[
                {"type": "shockWedges", "x": 540, "y": 850, "size": 210},
                {"type": "wavy", "x": 540, "y": 1220, "size": 95},
            ],
            se=SE("shock4.mp3", 0.0, 0.65),
        ),
        # 25: 警官飛び出し (Blue flash + siren/alert, around ~34s)
        nar(
            "その瞬間\n警官が！！",
            [L("v3_props/rec_cop_serious.png", 540, 680, 740, anim="lunge")],
            speech="そのしゅんかんけいかんが！",
            bg=KOBAN,
            fx="shuchu",
            fx_color="#2266ff",
            flash=True,
            flash_color="#2266ff",
            shot="bust",
            se=SE("emergency-alert1.mp3", 0.0, 0.55),
        ),
        # 26: 警官「確保だ！動くな！」 (Climax!)
        cop(
            "**確保だ！**\n動くな！！",
            [L("v3_props/rec_cop_serious.png", 540, 645, 880, speaking=True, anim="rage")],
            spk=COP_URGENT,
            speech="かくほだ！うごくな！",
            bg=KOBAN,
            fx="burstManga",
            flash=True,
            flash_color="#ff2233",
            shot="anger",
            intonation=1.35,
            marks=[
                {"type": "finger", "x": 860, "y": 1580, "size": 260, "rot": -18},
                {"type": "glint", "x": 670, "y": 860, "size": 115},
            ],
            se=SE("text-impact3.mp3", 0.0, 0.7),
        ),
        # 27: 不審者確保
        nar(
            "男をその場で\n即確保！",
            [
                L("v3_props/rec_stalker_shadow.png", 290, 960, 560, anim="sink"),
                L("v3_props/rec_cop_serious.png", 780, 720, 690, anim="slam"),
            ],
            speech="おとこをそくかくほ！",
            bg=KOBAN,
            shot="panR",
            marks=[{"type": "stamp", "text": "確保！", "color": "#e8121e", "rot": -12, "x": 310, "y": 1020, "size": 68}],
            se=SE("don-1.mp3", 0.0, 0.65),
        ),
        # 28: 警官が安心させる
        cop(
            "もう安全\nですよ",
            [
                L("v3_props/rec_cop_shirt.png", 310, 700, 670, speaking=True, anim="nod"),
                L("v3_props/rec_girl_cry.png", 775, 915, 650, anim="breathe"),
            ],
            spk=COP_CALM,
            speech="もうあんぜんですよ",
            bg=KOBAN,
            shot="bust",
            se=SE("correct1.mp3", 0.0, 0.55),
        ),
        # 29: 通報に気づく
        girl(
            "通報って\nまさか…",
            [L("v3_props/rec_girl_surprise.png", 540, 865, 820, speaking=True, anim="bob")],
            speech="つうほうってまさか",
            bg=KOBAN,
            shot="face",
            marks=[{"type": "exclaim", "x": 820, "y": 930, "size": 110}],
            se=SE("kira1.mp3", 0.0, 0.55),
        ),
        # 30: 警官の種明かし
        cop(
            "店員さんが\n呼んだんです",
            [L("v3_props/rec_cop_smile.png", 540, 680, 740, speaking=True, anim="nod")],
            spk=COP_CALM,
            speech="てんいんさんがよんだんです",
            bg=KOBAN,
            marks=[{"type": "glint", "x": 790, "y": 820, "size": 95}],
            se=SE("mobile-phone-pickup1.mp3", 0.0, 0.6),
        ),
        # 31: コンビニへ戻る
        nar(
            "急いで店へ\n戻ると…",
            [
                L("v3_props/rec_clerk_warm.png", 310, 900, 660, anim="nod"),
                L("v3_props/rec_girl_cry.png", 775, 915, 660, anim="bob"),
            ],
            speech="みせにもどると",
            bg=KONBINI,
            shot="panL",
            se=SE("clearing1.mp3", 0.0, 0.5),
        ),
        # 32: 少女の質問
        girl(
            "なぜあんな\n言い方を…",
            [L("v3_props/rec_girl_cry.png", 540, 865, 820, speaking=True, anim="breathe")],
            spk=GIRL_WARM,
            speech="なぜあんないいかたを",
            bg=KONBINI,
        ),
        # 33: Clerk の真意 1（優しいしっとり）
        clerk(
            "声に出すと\n**犯人にバレる**",
            [L("v3_props/rec_clerk_warm.png", 540, 865, 820, speaking=True, anim="nod")],
            cap="green",
            spk=CLERK_WARM,
            speech="こえだと、はんにんにバレる",
            bg=KONBINI,
            fx="warmGlow",
            flash=True,
            shot="face",
            marks=[{"type": "glint", "x": 790, "y": 980, "size": 95}],
            se=SE("kira2.mp3", 0.0, 0.6),
        ),
        # 34: Clerk の真意 2
        clerk(
            "長い紙なら\n外で気づくかと",
            [
                L("v3_props/rec_clerk_warm.png", 310, 900, 660, speaking=True, anim="nod"),
                L("v3_props/rec_girl_relieved.png", 775, 915, 660, anim="bob"),
            ],
            cap="green",
            spk=CLERK_WARM,
            speech="ながいかみなら、そとできづくかと",
            bg=KONBINI,
            fx="warmGlow",
            marks=[{"type": "sparkle", "x": 540, "y": 920, "size": 85}],
        ),
        # 35: ナレの回収
        nar(
            "怖い芝居も\n守るため…",
            [L("v3_props/rec_girl_relieved.png", 540, 865, 820, anim="bob")],
            speech="こわいしばいも、まもるため",
            bg=KONBINI,
            fx="warmGlow",
            shot="face",
            marks=[{"type": "heart", "x": 820, "y": 960, "size": 95}],
            se=SE("eye-shine1.mp3", 0.0, 0.45),
        ),
        # 36: 少女の感謝の涙
        cut(
            "purple",
            "私の**命の\n恩人**だ…！",
            [L("v3_props/rec_girl_relieved.png", 540, 865, 820, speaking=True, anim="hop")],
            speaker=GIRL_WARM,
            speed=1.30,
            speech="わたしの、いのちのおんじんだ",
            bg=KONBINI,
            fx="sparkle",
            shot="face",
            marks=[
                {"type": "sparkle", "x": 250, "y": 940, "size": 95},
                {"type": "heart", "x": 820, "y": 940, "size": 95},
            ],
            se=SE("kira2.mp3", 0.0, 0.6),
        ),
        # 37: 店員の優しい言葉
        clerk(
            "気をつけて\n帰ってね",
            [
                L("v3_props/rec_clerk_warm.png", 310, 900, 660, speaking=True, anim="nod"),
                L("v3_props/rec_girl_smile.png", 775, 915, 660, anim="hop"),
            ],
            cap="green",
            spk=CLERK_WARM,
            speech="きをつけてかえってね",
            bg=KONBINI,
            fx="warmGlow",
            marks=[{"type": "sparkle", "x": 540, "y": 920, "size": 85}],
            se=SE("kira1.mp3", 0.0, 0.5),
        ),
        # 38: 締めの余韻（ループ終端）
        nar(
            "深夜の優しい\nヒーロー",
            [
                L("v3_props/rec_clerk_warm.png", 310, 900, 660, anim="bob"),
                L("v3_props/rec_girl_smile.png", 775, 915, 660, anim="bob"),
            ],
            speech="しんやのやさしいヒーロー",
            bg=KONBINI,
            fx="warmGlow",
            marks=[{"type": "sparkle", "x": 540, "y": 920, "size": 95}],
            se=SE("chan-chan1.mp3", 0.0, 0.45),
        ),
    ]
    return slides


def validate_episode(ep: dict) -> None:
    slides = ep["slides"]
    assert 38 <= len(slides) <= 44, f"Cut count out of range: {len(slides)}"
    assert "bgm2" not in ep and "bgm3" not in ep, "Only 1 BGM allowed"
    assert ep["cast"]["irasutoyaCount"] <= 20, "Irasutoya count > 20"

    se_count = 0
    for i, s in enumerate(slides):
        assert not s.get("bgmMute"), f"bgmMute forbidden at cut {i}"
        spk = s.get("speaker", ep["voice"]["speaker"])
        assert spk in ALLOWED_SPEAKERS, f"Forbidden speaker {spk} at cut {i}"
        plain = s["text"].replace("**", "")
        lines = plain.split("\n")
        for ln in lines:
            assert len(ln) <= 9, f"Cut {i} line > 9 chars ({len(ln)}): {ln!r}"
        total = len(plain.replace("\n", ""))
        assert total <= 16, f"Cut {i} total > 16 chars ({total}): {plain!r}"
        if s.get("cap") in ("pink", "blue", "red", "green", "purple"):
            has_speaking = any(l.get("speaking") is True for l in s.get("layers", []))
            assert has_speaking, f"Cut {i} ({s['cap']}) missing speaking=True on active speaker layer!"
        for l in s.get("layers", []):
            p = ROOT / "public" / "story" / l["src"]
            assert p.exists(), f"Missing asset {l['src']}"
            im_w = Image.open(p).width
            assert l.get("srcW") == im_w, f"Cut {i} inaccurate srcW={l.get('srcW')} != {im_w} for {l['src']}"
        if s.get("se"):
            ses = s["se"] if isinstance(s["se"], list) else [s["se"]]
            se_count += len(ses)
            for item in ses:
                assert (SE_DIR / item["file"]).exists(), f"Missing SE {item['file']}"
    assert 26 <= se_count <= 34, f"SE count out of range (26-34): {se_count}"
    print(f"Validated OK: cuts={len(slides)}, se_count={se_count}, irasutoyaCount={ep['cast']['irasutoyaCount']}")


def main() -> None:
    ir_count = download_irasutoya()
    widths = build_props()
    slides = build_slides(widths)

    ep = {
        "id": EP_ID,
        "style": "chokotto",
        "fps": 30,
        "head": "pill",
        "capStyle": "pop",
        "charStyle": "clean",
        "camera": "jiwatto",
        "storyTitle": ["ゾッとする実話", "深夜コンビニの"],
        "headAccent": "長いレシート…",
        "headGlow": "rgba(70, 175, 255, 0.92)",
        "title": "【意味怖】深夜コンビニでパン1個だけ買ったのに店員が長いレシートを渡して「家で1人で見て」→交番の前で裏返した瞬間凍りついた理由… #意味怖 #ゾッとする話 #shorts",
        "voice": {"speaker": NAR_CRISP, "speed": 1.25, "name": "ずんだもん"},
        "voiceNames": ["四国めたん", "青山龍星"],
        "bgm": {
            "file": "v3_toshi_densetsu.mp3",
            "title": "都市伝説",
            "credit": "shimtone",
            "opentracks": 7809,
            "page": "https://opentracks.com/bgm/detail/7809",
        },
        "bgmVolume": 0.16,
        "seCredit": "効果音ラボ",
        "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {
            "protagonist": "rec_girl",
            "type": "teen-girl",
            "others": ["rec_clerk", "rec_cop"],
            "firstFrame": "scene",
            "thumbAt": 34.0,
            "generated": ["v3_bg/konbini_night.jpg", "v3_bg/koban_night.jpg"],
            "irasutoyaCount": ir_count,
        },
        "thumb": {
            "style": "vs",
            "other": "v3_props/rec_clerk_eerie.png",
            "hero": "v3_props/rec_girl_shock.png",
            "prop": "v3_props/rec_receipt_prop.png",
            "quote": "絶対に…\n1人で見てください",
            "hook": "レシートの裏を見た瞬間、凍りついた…",
            "label": "深夜コンビニの恐怖",
            "bg": "navy",
        },
        "description": "午前1時の深夜コンビニでパンとお茶だけ買ったのに、無言の店員が渡してきたのは40cmもの長いレシート。「家で1人で見て」の不気味な言葉に震えながら帰り、交番の明かりの下で裏返した瞬間——。\n\n※このお話はオリジナルのフィクションです。",
        "hashtags": ["意味怖", "ゾッとする話", "ゾッとする実話", "コンビニ", "ミステリー", "Shorts"],
        "slides": slides,
    }

    validate_episode(ep)
    OUT_JSON.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
