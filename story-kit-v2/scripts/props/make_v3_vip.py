"""Episode 1 (vip-claimer-v3-short): 自称VIPの客「俺は社長の親友だ！全品タダにしろ！」

王道 2ch スカッと撃退系 (v3 / 参考動画 Xtjfw3uTlXA 直系)
- public/story/v3_ir/vip_*.png にいらすとや素材をダウンロード（<= 20 点アサート）
- public/story/v3_props/vip_*.png に PIL 加工・手持ち小道具・高解像度リサイズ版を出力
- src/episodes/vip-claimer-v3-short.json を生成
"""
from __future__ import annotations

import colorsys
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import sprite_fx  # noqa: E402

EP_ID = "vip-claimer-v3-short"
IR_DIR = ROOT / "public" / "story" / "v3_ir"
PROPS_DIR = ROOT / "public" / "story" / "v3_props"
SE_DIR = ROOT / "public" / "se"
OUT_JSON = ROOT / "src" / "episodes" / f"{EP_ID}.json"

F9 = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
F7 = str(ROOT / "public" / "fonts" / "NotoSansJP-700.ttf")

# 許可された VOICEVOX 話者 ID（ずんだもん / 四国めたん / 青山龍星 のみ）
NAR_SPK = 3          # ずんだもん（ノーマル）
CLERK_POLITE = 2     # 四国めたん（ノーマル）
CLERK_SHARP = 6      # 四国めたん（ツンツン）
CLERK_SWEET = 0      # 四国めたん（あまあま）
MAN_ARROGANT = 82    # 青山龍星（不機嫌）
MAN_YELL = 81        # 青山龍星（熱血）
MAN_CRY = 85         # 青山龍星（かなしみ）
BOSS_COOL = 13       # 青山龍星（ノーマル）
BOSS_STRICT = 81     # 青山龍星（熱血）

ALLOWED_SPEAKERS = {
    NAR_SPK,
    CLERK_POLITE, CLERK_SHARP, CLERK_SWEET,
    MAN_ARROGANT, MAN_YELL, MAN_CRY,
    BOSS_COOL, BOSS_STRICT,
}

# いらすとや素材 15 点（<= 20 点）
IRASUTOYA_URLS = {
    # Clerk (izakaya_woman 1..4) -> 4点
    "vip_clerk_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjg5NDInAkC6Uo6IhjzfhklyrsJhTdguhpgNxKcxCAPiz15FkJFo3qb8pNezOuHBTXZyAwce7VYPFDFXDFw-YRhE0fpqCuWFasuh8CSbnnXavcjiyljADf5CgKdvdh-EX13hDJaM57INiuq/s1600/izakaya_woman1_smile.png",
    "vip_clerk_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEi8xKDpaKsHNj5nX8o55r3wkZRyOP3GMj8PAULNRZflmriKVOWLMcr_DCvKFlcesn6A8bNzzmUOWXIEcE0fyAj9WT-c9kW7WSFFjM8ByDHVNdUB3Ag-pMsn0FMiQVHCPSYYdxEuzmRdMxk-/s1600/izakaya_woman2_angry.png",
    "vip_clerk_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhG1SMk6sxWzgtyzF_vegW4o2hUWl9Sg4fkY4PmhCcsXw91XPrevWjUe1Js4_Z3zSdlPz9Dps5GP9hREH5djnEJ0h6AQ37R_Ccrv7npX4uWgdqEjLyz3NRaEj30mraJ6Hjqc438KXozEA4j/s1600/izakaya_woman3_cry.png",
    "vip_clerk_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhmnfuHKGfwZYCT8zhU0VEKCyyNSiXUsn8ew1byd5L668Mrfh4Be3Cn56eTEORCP05-yYrnKk1MsKSZu2d2jIsXHDSYTowQ97cGH1hBiuTd-cs9sG7eSObYAp1oI7gDiBOlIrfxk02FBNdd/s1600/izakaya_woman4_laugh.png",
    # Claimer (ojisan1 & ojisan2) -> 7点
    "vip_man_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjgxuYzJpNNBQaXa51SaC76iG4CBQYvttpL4E_oH8DYhmVF2iy87TAA1AdJonMZR1FROQl70GawNKUVUzHrUEs8nVkZi5J-s4irT8zWKxeYAXwHwveaVWO00KAmCDHnSvX3JBjUPW3pkCo/s1600/ojisan1_smile.png",
    "vip_man_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjbtMN9sLgbqqmOJOzFwWB1hYDuTU5p6-6bwKvcYG4FQ0FEsPi08hhgkq9dSv9JM1umHsNZg54-NAyvcFY12DmyqybYzuDCpwahzWlUDs1LcPbNpjHguWonlrkmq7zgzl8GXb9Wgoo_2qM/s1600/ojisan1_angry.png",
    "vip_man_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgBBzy2cqNZqbMiUcpc7XedYOuCyE2yo552GALKnMF1_qhWjr9pZtWTSdms4ZhS2zMYUN2bekhvY3R9ui-epNzeymyiobShxcMaePuVPhg3yrkfEG5XlIPAP81vdlfgWxmycTvuhs548XI/s1600/ojisan1_laugh.png",
    "vip_man_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjY0U9ZVb0h6wwHCZMOCVObdDaaqqCAaw0oCHkn9OA1WeZsZb1ZsGQWUGHqulXXyQZUSrheJWXMHzzZFMChk_8SBkcbKNNKomDoP8-grIyQ81ka5IAJu1ffu2vjVIuntZ8U2l_USOz06ic/s1600/ojisan1_cry.png",
    "vip_man_shock.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjNJIVAkZXWVxhyphenhyphen5YrB2Bz2WTKEUa7Mxgs4pBjP2i1jEHVmTvamuuDjH_1zxYMli2n9WB7rsd8BLaq0MWShyewhipdjxViOPpIfyd_wRBHX9j47ETTpjyHI_PJYIPIQhJKRBUo4L7lWkqQ/s1600/ojisan2_shock.png",
    "vip_man_surprise.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgtbBv-pOb8aD0HIId_bEAvKaCXZ_UtgtwQUUhsiTJIOC4iyXQf8gVhhIzjFWpNTPMWc9E1_rSuyFTi-eHcb6W3gAYwlQLFz956A9FkOQcrfAdwuzbOy3AXDBDfZFiMe2xXllAXdZhC3eI/s1600/ojisan2_surprise.png",
    "vip_man_think.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhNSlP4iI3uWNjOXEg6g-Fmf3A5oORd6mBR75_PUOF4goM6eFtyFoJ4JBERuTjd5HZRP2CNefXxJLtXXyJ9sqLWsMvGFZ4q2lRlzWsiu5KaFbBzD-HiijTvymYx-voFyrNt02lWW_SywZE/s1600/ojisan2_think.png",
    # Boss (phone_businessman & business_man) -> 4点
    "vip_boss_phone_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEgUqp1MqnNsP2AYOs4ikoTcw-PJI9ikyHZF_nWzgXKBzhZyVByGjz0FgD3mlkJ3fBWyRV9J8fGI5J7g9X2lrFg1ZrhfUsfSAIFbcuqd3G_8VZoE_gUgQ1xQRjP8ZK5gKbEiF9gcPrKg-dY/s1600/phone_businessman1_smile.png",
    "vip_boss_phone_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiimceZUvMV1DFH4KsTBJXY9mvgEjw8dVEQZPUSZ1ZCQjmT7YdP4U3_iV7w1-aqV2ClPKfvZiHsv-exK8Skh9R8a8EdUnVYX8QovqTOXCnmf2wr1jD-pCymHV0XgQ2iXR_QdYzY9Ktzy7w/s1600/phone_businessman2_angry.png",
    "vip_boss_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEinCa3_I-Cu_oduFEXJgdqLfVVLTpVDzeeKvJU1P7Tmvy0-LJIQn6eLnUde-sOqyUxlU6Kmf_3nN832P3E5_MuqE_VM3ZUP598T9aA9RBjhVVPZm3OC_fuKOQA5qHw61GXMAvDTEmgmtV9n/s1600/business_man1_1_smile.png",
    "vip_boss_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEh-_r1tYuiOicwB0kiiTCh8agF8SToBv9jqsc4LcnWPdgfAE65qjQmPobIVnj1j9iX_x3hsvaQke3Za0nmVGXG1LT5HG-sSX1W6t_Sy4oMh1dtA3H3eTmGMaaoDRb4mtEqS31VG3h2LlwH7/s1600/businessman7_angry.png",
}


def download_irasutoya() -> int:
    IR_DIR.mkdir(parents=True, exist_ok=True)
    for fname, url in IRASUTOYA_URLS.items():
        dst = IR_DIR / fname
        if not dst.exists():
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as res:
                dst.write_bytes(res.read())
    ir_files = sorted(IR_DIR.glob("vip_*.png"))
    assert len(ir_files) <= 20, f"Irasutoya limit exceeded: {len(ir_files)} > 20"
    assert len(ir_files) == len(IRASUTOYA_URLS), f"Expected {len(IRASUTOYA_URLS)}, found {len(ir_files)}"
    return len(ir_files)


def trim_sym(im: Image.Image, pad: int = 24, bot_pad: int = 8) -> Image.Image:
    """透明余白を均等トリミングし、左右センタリング＆下端揃えにする。"""
    im = im.convert("RGBA")
    bbox = im.getbbox()
    if not bbox:
        return im
    c = im.crop(bbox)
    out = Image.new("RGBA", (c.width + pad * 2, c.height + pad + bot_pad), (0, 0, 0, 0))
    out.paste(c, (pad, pad), c)
    return out


def make_cafe_clerk(im: Image.Image) -> Image.Image:
    """バンダナをカフェグリーンに色相変更し、エプロンを自然合成する。"""
    base = im.convert("RGBA")
    arr = np.array(base).astype(np.float32)
    h, _ = arr.shape[:2]
    y_cut = int(h * 0.28)
    sub = arr[:y_cut] / 255.0
    rgb = sub[..., :3]
    mx, mn = rgb.max(axis=-1), rgb.min(axis=-1)
    sat = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0.0)
    mask = (sub[..., 3] > 0.1) & (sat > 0.18) & (rgb[..., 2] > rgb[..., 0])
    ys, xs = np.where(mask)
    for yy, xx in zip(ys, xs):
        r, g, b = rgb[yy, xx]
        _, ss, vv = colorsys.rgb_to_hsv(float(r), float(g), float(b))
        nr, ng, nb = colorsys.hsv_to_rgb(0.36, min(0.55, ss * 1.1), min(0.75, vv * 1.12))
        arr[yy, xx, 0] = nr * 255.0
        arr[yy, xx, 1] = ng * 255.0
        arr[yy, xx, 2] = nb * 255.0
    res = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    rarr = np.array(res)
    a_mask = rarr[..., 3] > 40
    ov = Image.new("RGBA", res.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    row = np.where(a_mask[int(h * 0.75)])[0]
    if len(row):
        tx0, tx1 = int(row.min()), int(row.max())
        tcx = (tx0 + tx1) // 2
        tw = tx1 - tx0
        top_y = int(h * 0.655)
        bot_y = int(h * 0.99)
        bib_w = int(tw * 0.62)
        apron_col = (74, 134, 90, 255)
        apron_hi = (98, 160, 114, 255)
        apron_edge = (46, 86, 56, 255)
        strap_w = max(14, int(tw * 0.085))
        d.rectangle([tcx - bib_w // 2, int(h * 0.58), tcx - bib_w // 2 + strap_w, top_y + 20], fill=apron_col, outline=apron_edge, width=3)
        d.rectangle([tcx + bib_w // 2 - strap_w, int(h * 0.58), tcx + bib_w // 2, top_y + 20], fill=apron_col, outline=apron_edge, width=3)
        d.rounded_rectangle([tcx - bib_w // 2, top_y, tcx + bib_w // 2, bot_y], radius=12, fill=apron_col, outline=apron_edge, width=4)
        d.rounded_rectangle([tcx - bib_w // 2 + 10, top_y + 10, tcx + bib_w // 2 - 10, top_y + 36], radius=6, fill=apron_hi)
        pw = int(bib_w * 0.56)
        ph = int((bot_y - top_y) * 0.34)
        py0 = top_y + int((bot_y - top_y) * 0.38)
        d.rounded_rectangle([tcx - pw // 2, py0, tcx + pw // 2, py0 + ph], radius=8, fill=apron_hi, outline=apron_edge, width=3)
        is_shirt = (rarr[..., 3] > 30) & (rarr[..., :3].max(axis=-1) < 115)
        ov_arr = np.array(ov)
        ov_arr[..., 3] = np.where(is_shirt, ov_arr[..., 3], 0)
        res = Image.alpha_composite(res, Image.fromarray(ov_arr, "RGBA"))
    return res


def erase_eyes_skin(im: Image.Image, eye_y_ratio: float, eye_dx_ratio: float, r_ratio: float) -> Image.Image:
    base = im.convert("RGBA")
    arr = np.array(base)
    ys, xs = np.where(arr[..., 3] > 30)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    cx = (x0 + x1) // 2
    bw, bh = x1 - x0, y1 - y0
    ey = y0 + int(bh * eye_y_ratio)
    dx = int(bw * eye_dx_ratio)
    r = max(12, int(bw * r_ratio))
    d = ImageDraw.Draw(base)
    for sx in (-1, 1):
        ex = cx + sx * dx
        patch = arr[max(0, ey - r - 12):min(base.height, ey - r - 4), max(0, ex - 6):min(base.width, ex + 6), :3]
        skin = tuple(int(v) for v in np.median(patch.reshape(-1, 3), axis=0)) if patch.size else (248, 210, 182)
        d.ellipse([ex - r * 1.15, ey - r * 1.25, ex + r * 1.15, ey + r * 0.85], fill=skin + (255,))
    return base


def add_hand(im: Image.Image, hx_ratio: float, hy_ratio: float, radius_ratio: float = 0.064) -> Image.Image:
    base = im.convert("RGBA")
    d = ImageDraw.Draw(base)
    hx = int(base.width * hx_ratio)
    hy = int(base.height * hy_ratio)
    r = max(16, int(base.width * radius_ratio))
    d.ellipse(
        [hx - r, hy - r * 0.85, hx + r, hy + r * 0.85],
        fill=(250, 208, 175, 255),
        outline=(140, 100, 75, 255),
        width=max(3, r // 9),
    )
    return base


def make_vip_card() -> Image.Image:
    W, H = 560, 360
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, W - 12, H - 12], radius=28, fill=(28, 30, 42, 255), outline=(218, 172, 48, 255), width=12)
    d.rounded_rectangle([28, 28, W - 28, H - 28], radius=18, outline=(250, 215, 95, 220), width=4)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(ov).polygon([(80, 28), (190, 28), (110, H - 28), (28, H - 28)], fill=(255, 235, 140, 55))
    im = Image.alpha_composite(im, ov)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([54, 70, 134, 130], radius=12, fill=(242, 198, 65, 255), outline=(140, 100, 20, 255), width=4)
    f_big = ImageFont.truetype(F9, 108)
    f_sub = ImageFont.truetype(F9, 46)
    d.text((W // 2 + 30, 132), "VIP", font=f_big, fill=(255, 220, 75, 255), anchor="mm", stroke_width=6, stroke_fill=(80, 50, 0, 255))
    d.rounded_rectangle([80, 230, W - 80, 306], radius=14, fill=(218, 45, 55, 255))
    d.text((W // 2, 268), "特別会員", font=f_sub, fill=(255, 255, 255, 255), anchor="mm")
    return im


def make_phone_prop() -> Image.Image:
    W, H = 300, 500
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, W - 12, H - 12], radius=36, fill=(32, 36, 48, 255), outline=(15, 18, 24, 255), width=8)
    d.rounded_rectangle([28, 46, W - 28, H - 46], radius=18, fill=(235, 248, 238, 255))
    d.rounded_rectangle([42, 66, W - 42, 150], radius=14, fill=(26, 156, 78, 255))
    f1 = ImageFont.truetype(F9, 48)
    f2 = ImageFont.truetype(F9, 40)
    d.text((W // 2, 108), "社長", font=f1, fill=(255, 255, 255, 255), anchor="mm")
    d.ellipse([W // 2 - 60, 185, W // 2 + 60, 305], fill=(38, 178, 92, 255), outline=(20, 110, 55, 255), width=5)
    d.polygon([(W // 2 - 30, 230), (W // 2 - 10, 230), (W // 2 + 18, 205), (W // 2 + 18, 285), (W // 2 - 10, 260), (W // 2 - 30, 260)], fill="white")
    d.arc([W // 2 + 10, 222, W // 2 + 44, 268], -55, 55, fill="white", width=6)
    d.text((W // 2, 365), "通話中", font=f2, fill=(20, 120, 55, 255), anchor="mm")
    return im


def make_bill_prop() -> Image.Image:
    W, H = 440, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, 14, W - 14, H - 14], radius=16, fill=(252, 250, 242, 255), outline=(74, 58, 42, 255), width=8)
    d.rectangle([32, 36, W - 32, 114], fill=(45, 95, 65, 255))
    f_hdr = ImageFont.truetype(F9, 50)
    f_amt = ImageFont.truetype(F9, 76)
    f_sub = ImageFont.truetype(F7, 36)
    d.text((W // 2, 75), "お会計", font=f_hdr, fill="white", anchor="mm")
    d.text((W // 2, 180), "カフェ全品", font=f_sub, fill=(60, 60, 60, 255), anchor="mm")
    d.line([(44, 225), (W - 44, 225)], fill=(180, 175, 165, 255), width=4)
    d.text((W // 2, 310), "¥12,000", font=f_amt, fill=(215, 24, 34, 255), anchor="mm")
    d.rounded_rectangle([110, 380, W - 110, 438], radius=12, outline=(215, 24, 34, 255), width=5)
    d.text((W // 2, 409), "割引なし", font=f_sub, fill=(215, 24, 34, 255), anchor="mm")
    return im


def build_props() -> dict[str, int]:
    PROPS_DIR.mkdir(parents=True, exist_ok=True)
    widths: dict[str, int] = {}

    def save_sprite(name: str, im: Image.Image, min_w: int = 1050) -> None:
        up = sprite_fx.upscale_crisp(im, min_w=min_w)
        out = PROPS_DIR / name
        up.save(out)
        widths[f"v3_props/{name}"] = up.width

    # Standalone props
    card = make_vip_card()
    phone = make_phone_prop()
    bill = make_bill_prop()
    save_sprite("vip_card_held.png", card, min_w=900)
    save_sprite("vip_phone_prop.png", phone, min_w=900)
    save_sprite("vip_bill_prop.png", bill, min_w=900)

    # Clerk expressions (cafe apron + sage headband)
    c_smile = trim_sym(make_cafe_clerk(Image.open(IR_DIR / "vip_clerk_smile.png")))
    c_angry = trim_sym(make_cafe_clerk(Image.open(IR_DIR / "vip_clerk_angry.png")))
    c_cry = trim_sym(make_cafe_clerk(Image.open(IR_DIR / "vip_clerk_cry.png")))
    c_laugh = trim_sym(make_cafe_clerk(Image.open(IR_DIR / "vip_clerk_laugh.png")))

    c_clean = erase_eyes_skin(c_smile, 0.370, 0.148, 0.056)
    c_smug = sprite_fx.add_smug_overlay(c_clean, eye_center_y_ratio=0.372, eye_dx_ratio=0.148, r_ratio=0.056)
    c_gloom = sprite_fx.add_gloom_forehead(c_cry, top_ratio=0.22, bot_ratio=0.42)
    c_blush = sprite_fx.add_blush_tears(c_laugh, cheek_y_ratio=0.44, tear=False)
    c_smile_phone = add_hand(
        sprite_fx.compose_held_prop(c_smile, phone, x_ratio=0.82, y_ratio=0.70, prop_w_ratio=0.31, angle=-10),
        0.72, 0.86, radius_ratio=0.056,
    )
    c_smug_phone = add_hand(
        sprite_fx.compose_held_prop(c_smug, phone, x_ratio=0.82, y_ratio=0.70, prop_w_ratio=0.31, angle=-10),
        0.72, 0.86, radius_ratio=0.056,
    )
    c_bill_polite = add_hand(
        sprite_fx.compose_held_prop(c_smile, bill, x_ratio=0.78, y_ratio=0.77, prop_w_ratio=0.42, angle=-6),
        0.76, 0.91, radius_ratio=0.058,
    )
    c_bill = add_hand(
        sprite_fx.compose_held_prop(c_smug, bill, x_ratio=0.78, y_ratio=0.77, prop_w_ratio=0.42, angle=-6),
        0.76, 0.91, radius_ratio=0.058,
    )

    for fname, img in [
        ("vip_clerk_smile.png", c_smile),
        ("vip_clerk_angry.png", c_angry),
        ("vip_clerk_cry.png", c_cry),
        ("vip_clerk_laugh.png", c_laugh),
        ("vip_clerk_smug.png", c_smug),
        ("vip_clerk_gloom.png", c_gloom),
        ("vip_clerk_blush.png", c_blush),
        ("vip_clerk_smile_phone.png", c_smile_phone),
        ("vip_clerk_smug_phone.png", c_smug_phone),
        ("vip_clerk_smile_bill.png", c_bill_polite),
        ("vip_clerk_bill.png", c_bill),
    ]:
        save_sprite(fname, img)

    # Claimer expressions
    m_smile = trim_sym(Image.open(IR_DIR / "vip_man_smile.png"))
    m_angry = trim_sym(Image.open(IR_DIR / "vip_man_angry.png"))
    m_laugh = trim_sym(Image.open(IR_DIR / "vip_man_laugh.png"))
    m_cry = trim_sym(Image.open(IR_DIR / "vip_man_cry.png"))
    m_shock = trim_sym(Image.open(IR_DIR / "vip_man_shock.png"))
    m_surp = trim_sym(Image.open(IR_DIR / "vip_man_surprise.png"))
    m_think = trim_sym(Image.open(IR_DIR / "vip_man_think.png"))

    m_angry_gloom = sprite_fx.add_gloom_forehead(m_angry, top_ratio=0.10, bot_ratio=0.35)
    m_cry_gloom = sprite_fx.add_gloom_forehead(m_cry, top_ratio=0.10, bot_ratio=0.35)
    m_panic = sprite_fx.add_swirly_eyes(m_surp, eye_center_y_ratio=0.353, eye_dx_ratio=0.142, r_ratio=0.044)
    m_panic = sprite_fx.add_gloom_forehead(m_panic, top_ratio=0.06, bot_ratio=0.29)
    m_angry_card = add_hand(
        sprite_fx.compose_held_prop(m_angry, card, x_ratio=0.81, y_ratio=0.78, prop_w_ratio=0.44, angle=-8),
        0.74, 0.87, radius_ratio=0.060,
    )
    m_laugh_card = add_hand(
        sprite_fx.compose_held_prop(m_laugh, card, x_ratio=0.81, y_ratio=0.78, prop_w_ratio=0.44, angle=-8),
        0.74, 0.87, radius_ratio=0.060,
    )

    for fname, img in [
        ("vip_man_smile.png", m_smile),
        ("vip_man_angry.png", m_angry),
        ("vip_man_angry_gloom.png", m_angry_gloom),
        ("vip_man_laugh.png", m_laugh),
        ("vip_man_cry.png", m_cry),
        ("vip_man_cry_gloom.png", m_cry_gloom),
        ("vip_man_shock.png", m_shock),
        ("vip_man_surprise.png", m_surp),
        ("vip_man_think.png", m_think),
        ("vip_man_panic.png", m_panic),
        ("vip_man_angry_card.png", m_angry_card),
        ("vip_man_laugh_card.png", m_laugh_card),
    ]:
        save_sprite(fname, img)

    # Boss expressions
    b_p_smile = trim_sym(Image.open(IR_DIR / "vip_boss_phone_smile.png"))
    b_p_angry = trim_sym(Image.open(IR_DIR / "vip_boss_phone_angry.png"))
    b_smile = trim_sym(Image.open(IR_DIR / "vip_boss_smile.png"))
    b_angry = trim_sym(Image.open(IR_DIR / "vip_boss_angry.png"))

    for fname, img in [
        ("vip_boss_phone_smile.png", b_p_smile),
        ("vip_boss_phone_angry.png", b_p_angry),
        ("vip_boss_smile.png", b_smile),
        ("vip_boss_angry.png", b_angry),
    ]:
        save_sprite(fname, img)

    return widths


def build_slides(widths: dict[str, int]) -> list[dict]:
    BG = "v3_bg/cafe_interior.jpg"

    def L(src: str, x: int, y: int, w: int, speaking: bool = False, anim: str = "breathe", enter: str = "none", flip: bool = False) -> dict:
        assert src in widths, f"Unknown sprite: {src}"
        d = {
            "src": src,
            "x": x,
            "y": y,
            "w": w,
            "srcW": widths[src],
            "char": True,
            "anim": anim,
            "enter": enter,
        }
        if speaking:
            d["speaking"] = True
        if flip:
            d["flip"] = True
        return d

    def SE(file: str, at: float = 0.0, volume: float = 0.55) -> dict:
        assert (SE_DIR / file).exists(), f"Missing SE file: {file}"
        return {"file": file, "at": at, "volume": volume}

    def cut(
        cap: str,
        text: str,
        layers: list[dict],
        speech: str | None = None,
        speaker: int = NAR_SPK,
        speed: float = 1.32,
        bg: str | None = BG,
        bg_blur: bool = False,
        fx: str | None = None,
        fx_color: str | None = None,
        marks: list[dict] | None = None,
        se: dict | list[dict] | None = None,
        shot: str = "bust",
        flash: bool = False,
        camera: str | None = None,
        card: dict | None = None,
        pitch: float | None = None,
        intonation: float | None = None,
        hold: float | None = None,
    ) -> dict:
        sp = speech if speech is not None else text.replace("**", "").replace("\n", "")
        s: dict = {
            "type": "story",
            "cap": cap,
            "text": text,
            "speech": sp,
            "seconds": 1.35,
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
        return s

    # 話者ごとのショートカット
    def nar(text: str, layers: list[dict], **kw) -> dict:
        return cut("navy", text, layers, speaker=NAR_SPK, speed=1.32, **kw)

    def clerk(text: str, layers: list[dict], spk: int = CLERK_POLITE, **kw) -> dict:
        return cut("pink", text, layers, speaker=spk, speed=1.25, **kw)

    def man(text: str, layers: list[dict], cap: str = "blue", spk: int = MAN_ARROGANT, **kw) -> dict:
        return cut(cap, text, layers, speaker=spk, speed=1.28, **kw)

    def boss(text: str, layers: list[dict], spk: int = BOSS_COOL, **kw) -> dict:
        return cut("green", text, layers, speaker=spk, speed=1.22, pitch=-0.04, **kw)

    slides = [
        # 0: 0秒フック（two-shot完成画面）
        man(
            "タダにしろ！\n俺は**VIP**だぞ",
            [
                L("v3_props/vip_clerk_smile.png", 805, 650, 720, anim="breathe", enter="none"),
                L("v3_props/vip_man_angry_card.png", 295, 765, 750, speaking=True, anim="rage", enter="none"),
            ],
            cap="red",
            spk=MAN_YELL,
            speech="ただにしろ おれはVIPだぞ",
            bg=None,
            fx="burstRed",
            shot="hook",
            intonation=1.35,
            marks=[
                {"type": "anger", "x": 150, "y": 780, "size": 120},
                {"type": "glint", "x": 950, "y": 745, "size": 92},
            ],
            se=SE("don-1.mp3", 0, 0.7),
        ),
        # 1: 状況説明
        nar(
            "バイト初日の\n昼のこと",
            [L("v3_props/vip_clerk_smile.png", 540, 680, 740, anim="bob", enter="slideR")],
            speech="バイトしょにちのひる",
            marks=[{"type": "sparkle", "x": 820, "y": 760, "size": 75}],
            se=SE("papa1.mp3", 0, 0.5),
        ),
        # 2: 厄介客の登場
        nar(
            "横柄な客が\nレジに来た",
            [L("v3_props/vip_man_think.png", 540, 770, 770, anim="sway", enter="slideL")],
            speech="おうへいなきゃくがレジにきた",
            marks=[{"type": "gloomMask", "x": 540, "y": 910, "size": 170}],
        ),
        # 3: 大量注文
        man(
            "一番高いやつ\n全部出せ！",
            [L("v3_props/vip_man_laugh.png", 540, 750, 810, speaking=True, anim="wobble")],
            speech="いちばんたかいやつぜんぶだせ",
            se=SE("text-impact1.mp3", 0, 0.55),
        ),
        # 4: 会計提示
        clerk(
            "お会計\n1万2千円です",
            [L("v3_props/vip_clerk_smile_bill.png", 540, 670, 750, speaking=True, anim="nod")],
            speech="おかいけいいちまんにせんえんです",
            marks=[{"type": "exclaim", "x": 840, "y": 770, "size": 100}],
        ),
        # 5: イラつき
        man(
            "俺の顔も\n**知らん**のか",
            [L("v3_props/vip_man_angry_gloom.png", 540, 740, 840, speaking=True, anim="lunge")],
            speech="おれのかおもしらんのか",
            bg=None,
            fx="darkVignette",
            shot="face",
            marks=[
                {"type": "anger", "x": 790, "y": 820, "size": 120},
                {"type": "glint", "x": 340, "y": 860, "size": 85},
            ],
            se=SE("shock1.mp3", 0, 0.6),
        ),
        # 6: 暴言ピーク
        man(
            "社長の親友だ\n**タダ**にしろ！",
            [L("v3_props/vip_man_angry.png", 540, 740, 860, speaking=True, anim="rage")],
            cap="red",
            spk=MAN_YELL,
            speech="しゃちょうのしんゆうだ ただにしろ",
            bg=None,
            fx="burstRed",
            shot="anger",
            intonation=1.35,
            marks=[
                {"type": "zigzag", "x": 540, "y": 770, "size": 110},
                {"type": "anger", "x": 810, "y": 840, "size": 120},
            ],
            se=SE("ban1.mp3", 0, 0.65),
        ),
        # 7: カード取り出し
        nar(
            "ドヤ顔で\n出したのは",
            [L("v3_props/vip_man_laugh_card.png", 540, 750, 840, anim="wobble")],
            speech="ドヤ顔でだしたのは",
            bg_blur=True,
            se=SE("jajean1.mp3", 0, 0.55),
        ),
        # 8: カード自慢
        man(
            "ほら見ろ！\n特注**VIP**だ",
            [L("v3_props/vip_man_laugh_card.png", 540, 720, 900, speaking=True, anim="slam")],
            speech="ほらみろ とくちゅうVIPだ",
            bg=None,
            fx="shuchu",
            fx_color="#ffe14a",
            shot="face",
            marks=[
                {"type": "accent", "x": 540, "y": 880, "size": 300},
                {"type": "glint", "x": 830, "y": 1520, "size": 110},
            ],
            se=SE("flash1.mp3", 0, 0.6),
        ),
        # 9: 新人の冷静な観察
        clerk(
            "…お客様\nよく見ますと",
            [L("v3_props/vip_clerk_smug.png", 540, 670, 760, speaking=True, anim="nod")],
            speech="おきゃくさま よくみますと",
            marks=[{"type": "question", "x": 810, "y": 770, "size": 110}],
        ),
        # 10: Peak 1 カード鑑定インサート
        nar(
            "よく見たら\nまさかの事実",
            [],
            speech="よくみたらまさかのじじつ",
            bg_blur=True,
            fx="shuchu",
            fx_color="#3f74e8",
            shot="still",
            card={
                "type": "document",
                "docType": "card",
                "header": "VIP PLATINUM",
                "subheader": "自称・特別会員",
                "lines": [
                    {"label": "名義", "text": "田中 太郎 様"},
                    {"label": "実態", "text": "ただの期限切れ\nポイントカード", "accent": True},
                ],
                "stamp": "無効",
                "x": 540,
                "y": 1200,
                "w": 960,
            },
            se=SE("stupid3.mp3", 0, 0.6),
        ),
        # 11: ツッコミ論破
        clerk(
            "**期限切れ**の\nポイントカード",
            [L("v3_props/vip_clerk_smug.png", 540, 660, 820, speaking=True, anim="bob")],
            spk=CLERK_SHARP,
            speech="きげんぎれのポイントカード",
            bg=None,
            fx="burstYellow",
            marks=[
                {"type": "stamp", "text": "バレバレ", "color": "#e8121e", "rot": -13, "x": 240, "y": 900, "size": 68},
                {"type": "glint", "x": 810, "y": 780, "size": 90},
            ],
            se=SE("tsukkomi-1.mp3", 0, 0.65),
        ),
        # 12: 逆ギレ
        man(
            "うるさい！\n社長を呼べ！",
            [L("v3_props/vip_man_angry_gloom.png", 540, 740, 870, speaking=True, anim="rage")],
            cap="red",
            spk=MAN_YELL,
            speech="うるさい しゃちょうをよべ",
            bg=None,
            fx="spiral",
            shot="anger",
            intonation=1.35,
            marks=[
                {"type": "anger", "x": 800, "y": 820, "size": 120},
                {"type": "zigzag", "x": 540, "y": 770, "size": 100},
            ],
            se=SE("shock2.mp3", 0, 0.6),
        ),
        # 13: 店の空気
        nar(
            "店内も\nザワつき始め…",
            [
                L("v3_props/vip_man_angry.png", 290, 790, 730, anim="rage"),
                L("v3_props/vip_clerk_gloom.png", 790, 695, 720, anim="tremble"),
            ],
            speech="てんないもざわつきはじめ",
            fx="gloom",
            marks=[{"type": "sweat", "x": 930, "y": 840, "size": 90}],
            se=SE("anxiety-piano1.mp3", 0, 0.5),
        ),
        # 14: 店員の反撃開始
        clerk(
            "お望み通り\nお繋ぎします",
            [L("v3_props/vip_clerk_smile_phone.png", 540, 670, 780, speaking=True, anim="nod")],
            speech="おのぞみどおりおつなぎします",
            marks=[{"type": "glint", "x": 820, "y": 1460, "size": 95}],
            se=SE("mobile-phone-pickup1.mp3", 0, 0.65),
        ),
        # 15: スピーカーON
        nar(
            "スマホを\n**スピーカー**に！",
            [L("v3_props/vip_clerk_smug_phone.png", 540, 660, 840, anim="bob")],
            speech="スマホをスピーカーに",
            bg_blur=True,
            fx="shuchu",
            fx_color="#ffffff",
            flash=True,
            marks=[
                {"type": "exclaim", "x": 250, "y": 820, "size": 110},
                {"type": "glint", "x": 840, "y": 1460, "size": 100},
            ],
            se=SE("mobile-phone-ringtone1.mp3", 0, 0.5),
        ),
        # 16: 男の余裕
        man(
            "ビビって\n謝る気か？w",
            [
                L("v3_props/vip_man_laugh.png", 310, 780, 680, speaking=True, anim="laugh"),
                L("v3_props/vip_clerk_smug_phone.png", 765, 695, 660, anim="breathe"),
            ],
            speech="ビビってあやまるきか？",
            shot="panR",
            se=SE("boyon1.mp3", 0, 0.55),
        ),
        # 17: 電話報告
        clerk(
            "社長、**親友**が\nタダにと",
            [L("v3_props/vip_clerk_smug_phone.png", 540, 670, 800, speaking=True, anim="bob")],
            spk=CLERK_SWEET,
            speech="しゃちょう しんゆうがただにと",
            marks=[{"type": "accent", "x": 540, "y": 870, "size": 290}],
        ),
        # 18: 自称VIPの名乗り
        man(
            "俺だ！\n田中だよ！",
            [L("v3_props/vip_man_smile.png", 540, 750, 800, speaking=True, anim="wobble")],
            speech="おれだ たなかだよ",
        ),
        # 19: 社長の冷たい第一声前の溜め
        nar(
            "すると\n冷たい声が…",
            [L("v3_props/vip_boss_phone_smile.png", 540, 670, 760, anim="breathe")],
            speech="すると冷たい声が",
            bg=None,
            fx="darkVignette",
            marks=[{"type": "question", "x": 810, "y": 770, "size": 100}],
            se=SE("gust1.mp3", 0, 0.55),
        ),
        # 20: Peak 2 社長「誰だ？」
        boss(
            "…誰だ？\n田中など知らん",
            [L("v3_props/vip_boss_phone_angry.png", 540, 665, 830, speaking=True, anim="slam")],
            spk=BOSS_COOL,
            speech="だれだ たなかなどしらん",
            bg=None,
            fx="spiralBlue",
            shot="face",
            flash=True,
            hold=0.10,
            marks=[{"type": "shockWedges", "x": 540, "y": 730, "size": 210}],
            se=SE("don-1.mp3", 0, 0.65),
        ),
        # 21: 男の動揺
        man(
            "えっ！？\n社長の声…",
            [
                L("v3_props/vip_man_surprise.png", 290, 780, 740, speaking=True, anim="tremble"),
                L("v3_props/vip_clerk_smug_phone.png", 790, 695, 720, anim="breathe"),
            ],
            spk=MAN_CRY,
            speech="えっ しゃちょうのこえ",
            shot="panL",
            marks=[
                {"type": "shock", "x": 160, "y": 830, "size": 105},
                {"type": "sweat", "x": 430, "y": 880, "size": 85},
            ],
            se=SE("surprise1.mp3", 0, 0.6),
        ),
        # 22: 社長の正論
        boss(
            "親族でも\n**全額払え**",
            [L("v3_props/vip_boss_phone_angry.png", 540, 660, 860, speaking=True, anim="rage")],
            spk=BOSS_STRICT,
            speech="しんぞくでもぜんがくはらえ",
            bg=None,
            fx="shuchu",
            fx_color="#1b1b1b",
            intonation=1.25,
            marks=[{"type": "anger", "x": 810, "y": 790, "size": 115}],
            se=SE("text-impact2.mp3", 0, 0.6),
        ),
        # 23: 男の負け惜しみ
        man(
            "チッ…\n電話越しに…",
            [L("v3_props/vip_man_think.png", 540, 770, 790, speaking=True, anim="sink")],
            spk=MAN_CRY,
            speech="チッ でんわごしに",
            bg=None,
            fx="gloom",
            marks=[{"type": "gloomLines", "x": 540, "y": 810, "size": 100}],
        ),
        # 24: 二段構えの伏線回収
        clerk(
            "ちなみに\n社長は今…",
            [L("v3_props/vip_clerk_smug.png", 540, 660, 830, speaking=True, anim="bob")],
            spk=CLERK_SWEET,
            speech="ちなみにしゃちょうはいま",
            shot="face",
            marks=[{"type": "glint", "x": 790, "y": 820, "size": 95}],
            se=SE("eye-shine1.mp3", 0, 0.6),
        ),
        # 25: ダブルツイスト告知
        clerk(
            "**奥で試食中**\nですよ♪",
            [L("v3_props/vip_clerk_laugh.png", 540, 660, 850, speaking=True, anim="hop")],
            spk=CLERK_SHARP,
            speech="おくでししょくちゅうですよ",
            bg=None,
            fx="burstYellow",
            flash=True,
            marks=[
                {"type": "accent", "x": 540, "y": 875, "size": 290},
                {"type": "sparkle", "x": 830, "y": 790, "size": 85},
            ],
            se=SE("shakin1.mp3", 0, 0.65),
        ),
        # 26: 絶句
        man(
            "は？\n**おく…！？**",
            [L("v3_props/vip_man_shock.png", 540, 740, 880, speaking=True, anim="tremble")],
            spk=MAN_CRY,
            speech="はぁ おく？",
            bg=None,
            fx="spiralBlue",
            shot="face",
            hold=0.10,
            marks=[
                {"type": "shockWedges", "x": 540, "y": 740, "size": 220},
                {"type": "sweat", "x": 810, "y": 880, "size": 95},
            ],
            se=SE("stunned1.mp3", 0, 0.65),
        ),
        # 27: 社長登場
        nar(
            "奥から本物が\n出てきた！",
            [L("v3_props/vip_boss_smile.png", 540, 680, 780, anim="slam", enter="slideR")],
            speech="おくからほんものがでてきた",
            marks=[{"type": "exclaim", "x": 820, "y": 780, "size": 110}],
            se=SE("door-dondon1.mp3", 0, 0.6),
        ),
        # 28: 社長激怒1
        boss(
            "偽物とは\nいい度胸だ",
            [L("v3_props/vip_boss_angry.png", 540, 840, 920, speaking=True, anim="lunge")],
            spk=BOSS_STRICT,
            speech="にせものとはいいどきょうだ",
            bg=None,
            fx="darkVignette",
            shot="bust",
            intonation=1.25,
            marks=[{"type": "glint", "x": 635, "y": 980, "size": 100}],
            se=SE("doon1.mp3", 0, 0.65),
        ),
        # 29: 社長激怒2（参考動画 oar3 直系クライマックス）
        boss(
            "悪用は**即通報**\nだぞ！",
            [L("v3_props/vip_boss_angry.png", 540, 730, 1080, speaking=True, anim="rage")],
            spk=BOSS_STRICT,
            speech="あくようはそくつうほうだぞ",
            bg=None,
            fx="burstManga",
            shot="anger",
            intonation=1.35,
            marks=[
                {"type": "glint", "x": 660, "y": 900, "size": 120},
                {"type": "finger", "x": 860, "y": 1580, "size": 280, "rot": -18},
            ],
            se=SE("text-impact3.mp3", 0, 0.7),
        ),
        # 30: 自称VIPパニック（@_@ + gloomMask + shockWedges）
        man(
            "ヒィッ！\n本物かよ！",
            [L("v3_props/vip_man_panic.png", 540, 740, 880, speaking=True, anim="tremble")],
            cap="red",
            spk=MAN_CRY,
            speech="ヒィッ ほんものかよ",
            bg=None,
            fx="spiralBlue",
            marks=[
                {"type": "shockWedges", "x": 540, "y": 740, "size": 210},
                {"type": "wavy", "x": 540, "y": 1160, "size": 95},
            ],
            se=SE("shock4.mp3", 0, 0.6),
        ),
        # 31: 震え上がる
        nar(
            "男はもう\n全身ガクガク",
            [
                L("v3_props/vip_man_panic.png", 265, 810, 700, anim="tremble"),
                L("v3_props/vip_boss_angry.png", 795, 910, 880, anim="lunge"),
            ],
            speech="おとこはもうぜんしんガクガク",
            fx="gloom",
            marks=[
                {"type": "gloomMask", "x": 265, "y": 920, "size": 165},
                {"type": "anger", "x": 945, "y": 970, "size": 110},
            ],
            se=SE("shivering1.mp3", 0, 0.55),
        ),
        # 32: 謝罪・降伏
        man(
            "すみません！\n**払います**！",
            [L("v3_props/vip_man_cry_gloom.png", 540, 770, 820, speaking=True, anim="bow")],
            spk=MAN_CRY,
            speech="すみません はらいます",
            bg=None,
            fx="gloom",
            marks=[
                {"type": "sweat", "x": 790, "y": 900, "size": 95},
                {"type": "gloomLines", "x": 540, "y": 820, "size": 100},
            ],
            se=SE("despair1.mp3", 0, 0.55),
        ),
        # 33: 支払い
        nar(
            "震える手で\n財布を出し…",
            [
                L("v3_props/vip_man_cry_gloom.png", 310, 790, 680, anim="sink"),
                L("v3_props/vip_clerk_bill.png", 765, 695, 670, anim="bob"),
            ],
            speech="ふるえるてでさいふをだし",
            shot="panL",
        ),
        # 34: 店員の決めセリフ（完敗スタンプ）
        clerk(
            "VIP様\n**一万二千円**♪",
            [L("v3_props/vip_clerk_bill.png", 540, 660, 860, speaking=True, anim="wobble")],
            spk=CLERK_SWEET,
            speech="VIPさま いちまんにせんえん",
            bg=None,
            fx="burstYellow",
            flash=True,
            marks=[
                {"type": "stamp", "text": "完敗！", "color": "#e8121e", "rot": -12, "x": 245, "y": 910, "size": 68},
                {"type": "sparkle", "x": 850, "y": 780, "size": 85},
            ],
            se=SE("correct1.mp3", 0, 0.65),
        ),
        # 35: レシートインサート
        nar(
            "満額きっちり\nお支払い！",
            [],
            speech="まんがくきっちりおしはらい",
            bg_blur=True,
            shot="still",
            card={
                "type": "receipt",
                "store": "カフェ・ルミエール",
                "date": "本日 お会計",
                "items": [
                    {"name": "人気メニュー全品", "price": "¥12,000", "highlight": True},
                    {"name": "VIP割引", "price": "¥0"},
                ],
                "total": "¥12,000",
                "x": 540,
                "y": 1220,
                "w": 920,
            },
            se=SE("decision1.mp3", 0, 0.55),
        ),
        # 36: 社長の称賛
        boss(
            "新人なのに\nナイスだ",
            [
                L("v3_props/vip_boss_smile.png", 290, 695, 720, speaking=True, anim="nod"),
                L("v3_props/vip_clerk_laugh.png", 790, 695, 720, anim="hop"),
            ],
            spk=BOSS_COOL,
            speech="しんじんなのにナイスだ",
            bg=None,
            fx="warmGlow",
            marks=[{"type": "sparkle", "x": 540, "y": 760, "size": 90}],
            se=SE("kira2.mp3", 0, 0.55),
        ),
        # 37: 新人の喜び
        clerk(
            "ありがとう\nございます♪",
            [L("v3_props/vip_clerk_blush.png", 540, 670, 820, speaking=True, anim="hop")],
            spk=CLERK_SWEET,
            speech="ありがとうございます",
            bg=None,
            fx="sparkle",
            marks=[{"type": "heart", "x": 810, "y": 790, "size": 90}],
        ),
        # 38: オチの後日談
        nar(
            "男は慌てて\n逃げたが…",
            [L("v3_props/vip_man_cry_gloom.png", 540, 780, 780, anim="sink")],
            speech="おとこはあわててにげたが",
            marks=[{"type": "gloomMask", "x": 540, "y": 910, "size": 170}],
        ),
        # 39: 0秒目へ滑らかにループ
        nar(
            "今日もカフェに\nクレーマーが…",
            [
                L("v3_props/vip_clerk_smile.png", 820, 700, 700, anim="breathe"),
                L("v3_props/vip_man_angry_card.png", 280, 815, 740, anim="rage"),
            ],
            speech="きょうもカフェにクレーマーが",
            marks=[
                {"type": "anger", "x": 150, "y": 820, "size": 100},
                {"type": "glint", "x": 960, "y": 790, "size": 80},
            ],
            se=SE("chan-chan2.mp3", 0, 0.45),
        ),
    ]
    return slides


def validate_episode(ep: dict) -> None:
    slides = ep["slides"]
    assert 38 <= len(slides) <= 44, f"Cut count out of range: {len(slides)}"
    assert "bgm2" not in ep and "bgm3" not in ep, "Only 1 BGM allowed"
    se_count = 0
    for i, s in enumerate(slides):
        assert not s.get("bgmMute"), f"bgmMute forbidden at cut {i}"
        spk = s.get("speaker", ep["voice"]["speaker"])
        assert spk in ALLOWED_SPEAKERS, f"Forbidden speaker {spk} at cut {i}"
        plain = s["text"].replace("**", "")
        lines = plain.split("\n")
        for ln in lines:
            assert len(ln) <= 10, f"Cut {i} line too long ({len(ln)}): {ln!r}"
        total = len(plain.replace("\n", ""))
        assert total <= 18, f"Cut {i} total chars too long ({total}): {plain!r}"
        if s.get("cap") in ("pink", "blue", "red", "green"):
            has_speaking = any(l.get("speaking") is True for l in s.get("layers", []))
            assert has_speaking, f"Cut {i} ({s['cap']}) missing speaking=True on active speaker layer!"
        for l in s.get("layers", []):
            assert "srcW" in l and l["srcW"] > 0, f"Cut {i} missing srcW on {l['src']}"
            assert (ROOT / "public" / "story" / l["src"]).exists(), f"Missing asset {l['src']}"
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
        "storyTitle": ["スカッと迷言集", "自称VIPの"],
        "headAccent": "無理な要求…",
        "headGlow": "rgba(255, 210, 45, 0.92)",
        "title": "【スカッと】自称VIPの客「俺は社長の親友だ！全品タダにしろ！」→新人店員が本物の社長にスピーカー通話した結果www #2ch #スカッと #shorts",
        "voice": {"speaker": NAR_SPK, "speed": 1.32, "name": "ずんだもん"},
        "voiceNames": ["四国めたん", "青山龍星"],
        "bgm": {
            "file": "v3_crazy_cooking.mp3",
            "title": "クレイジークッキング",
            "credit": "稿屋 隆",
            "opentracks": 95,
            "page": "https://opentracks.com/bgm/detail/95",
        },
        "bgmVolume": 0.16,
        "seCredit": "効果音ラボ",
        "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {
            "protagonist": "vip_clerk",
            "type": "woman-30s",
            "others": ["vip_man", "vip_boss"],
            "firstFrame": "two",
            "thumbAt": 46.0,
            "generated": ["v3_bg/cafe_interior.jpg"],
            "irasutoyaCount": ir_count,
        },
        "thumb": {
            "style": "vs",
            "other": "v3_props/vip_man_angry.png",
            "hero": "v3_props/vip_clerk_smug.png",
            "prop": "v3_props/vip_card_held.png",
            "quote": "タダにしろ！\n社長の親友だぞ",
            "hook": "スピーカーで社長に繋いだ結果…",
            "label": "自称VIPの末路",
            "bg": "red",
        },
        "description": "おしゃれなカフェに現れた自称VIPの客「俺は社長の親友だ！全品タダにしろ！」\n新人店員が冷静に本物の社長へスピーカー通話で繋いだ結果――。\n\n※このお話はオリジナルのフィクションです。",
        "hashtags": ["2ch", "スカッと", "スカッと迷言集", "自称VIP", "Shorts"],
        "slides": slides,
    }

    validate_episode(ep)
    OUT_JSON.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
