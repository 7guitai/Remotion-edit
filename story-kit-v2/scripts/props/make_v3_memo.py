"""Episode 4 (memo-trash-v3-short) — 誤解→ジワッと感動系・ちょこっと進化版

毎朝私の引き継ぎメモをゴミ箱に捨てて「もう帰って」と冷たい先輩→机のファイルを見つけた瞬間、涙が止まらなくなった理由…

実行:
  .venv/bin/python scripts/props/make_v3_memo.py
"""
from __future__ import annotations

import io
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
STORY = ROOT / "public" / "story"
IR_DIR = STORY / "v3_ir"
PROP_DIR = STORY / "v3_props"
sys.path.insert(0, str(ROOT / "scripts"))
from sprite_fx import (  # noqa: E402
    add_blush_tears,
    add_gloom_forehead,
    compose_held_prop,
    tint_clothes,
    upscale_crisp,
)

ID = "memo-trash-v3-short"
GOTH9 = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
GOTH7 = str(ROOT / "public" / "fonts" / "NotoSansJP-700.ttf")
ROUND9 = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-Black.ttf")
LINE = "#4e3d30"

IRASUTOYA_URLS = {
    # Mom (memo_mom): 2012/06/blog-post_28.html + 2013/04/blog-post_7305.html
    "memo_mom_laugh.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhWQuhi7Tbo-nakLW2EUXE6Gfqmd4l89cY5YVXEcQlM8fJA5vipnn0r7_xfH6YnKkIv7zEV1gNZJQlP-BnxqasmDrDmIZfGzSu6XDSgKikejIxUFy8_ZiK1Je6Dt2aNR3eCwKoovFnwYA0/s1600/obasan01_laugh.png",
    "memo_mom_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEi6QGrimkBsKaJDwkNc2eymE6sRNNvFSh6s7rLoGXqPOCaBd495eY0D8PtWhyphenhyphen4IL5xwpDmkfhH54uU0DRIh7-LAp4hyBii2t3gw2-L-991m0kQo9hgiR3oy9ZByw1AfFC0dT7zDy_x7Ymg/s1600/obasan02_angry.png",
    "memo_mom_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhllOikSgR0629V1eL5Wt_vHK3nitcMjKpjIFJ_oe5nGEWBgeZ7uuvYu-zRiANuFY2l3_bIgwT0qeqvGN_WTy_OHwWEcarDj6LwR_5Mo8Kv5p5jUzHLuX-KP8My1uDEbBhnVGAz_kpDOAY/s1600/obasan03_smile.png",
    "memo_mom_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEglc9CsQ_SSwmjq2lUpwDpTt-5kogiC_DdDv2KSeKlba5prQ6wolKag1l1n5zP_vMLd37NGrCk8JqAYKW40nMeD2497PZV3sK4OkmrrrRdSJwFKAVnnCxs631aODzughJS2VSbKuiS-eUA/s1600/obasan04_cry.png",
    "memo_mom_idea.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhZ65fQhELzqUqm-jKrczsMwwJLAyNakGbIjHekWO_ZzXC_eqsD33LYUN_AeF8B4yuKk3caYkVcJCl1GpnFbBZ27KmyvjG1UqcBPZ8eXjZ3AFLqkDte1XVY8sKmb-Hfc0L936Q4DrlsBK4/s1600/obasan_idea.png",
    "memo_mom_shock.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjeqvDZtnZgmgxX0DuPLp2PUJLZDaXfMbxL1zFLsoytRiyv0CDhBTCuTeHLs1mQO9ajpFEvr6AIm3VF2_Azi2cjEYjuFxqqxqclXUG0t-o-dqoAZLUcZAaYeRzeq1SD77j050-xlUegLH4/s1600/obasan_shock.png",
    "memo_mom_surprise.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEg5nwErvyP-Hp73SJdItmoHbKbywytuGw39koPVzW8I1ehJj3i02AmzG6_-RNS4dq95ickXLFPFOuAAqZrTMhT4PWQWzNTYfVDWJ-3svF4FELXgvhBYGHAnAUd2QoRrVdG_qI_54GwVv-4/s1600/obasan_surprise.png",
    "memo_mom_think.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjIqQFol__-Gfa7xQF5bRqb-AtO10sgkzwnarKcGbkLNEx1qThRGzpuwZmXkS7a6o3pxVPEhHMNmjMoRZuatq4T0AaoKPTIBw9OMM7crwh85Rvy3Tw3LCAWXn6dYs7sLUi2yxioHelCnjs/s1600/obasan_think.png",
    # Senior (memo_senpai): 2019/04/blog-post_87.html
    "memo_senpai_smile.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEinCa3_I-Cu_oduFEXJgdqLfVVLTpVDzeeKvJU1P7Tmvy0-LJIQn6eLnUde-sOqyUxlU6Kmf_3nN832P3E5_MuqE_VM3ZUP598T9aA9RBjhVVPZm3OC_fuKOQA5qHw61GXMAvDTEmgmtV9n/s1600/business_man1_1_smile.png",
    "memo_senpai_angry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEhUielHk8qrDrtuW8Lhh5kbE0fwmNRSstAtgO9BRT8b6Cqo81aM0yYq8F979ZGi_kpeRpW8qOPdYtDG6Y0f_juJ_K0wVu3k2MXuIQojg0UVdTxAWmShgrpbNZQR_tP5ORT1FBjaZNSyWwdd/s1600/business_man1_2_angry.png",
    "memo_senpai_cry.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEiMwrKPOp3kuJfDea-QwL6S8fu7rCCziqC6OzaS8QbRjwJBlajVoZYrghnt531VLj9G0XmIdNdKAXu3FV_T_Y0haoD6b8Rbtg_q_5hDOOdcDH5g4UUQTu3HEX2FWa-jo-PHGAZqtdwxhyphenhyphen_B/s1600/business_man1_3_cry.png",
    "memo_senpai_shock.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEj_6HziRfnEDt4hyphenhyphenAYghphhjJh930C5aFyyh31XDYKkS_FIrNOY4liMDdMhU1e6w9wN3hgGgH-mjLmSteUs3jy_t_H2JltQ2VoSx0lH5Yz2BE_iXyysblzC1LkUMb3XNen3Pe0Vj7HXuYdU/s1600/business_man2_2_shock.png",
    "memo_senpai_think.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEh4f8UNlNx6rgIq-4BDpGQszhhYthGnl10m47e0hgtvKX3ikrea74r0uu9wm7yI7U9kwe9FT01JCbBLYA0aHOjQaaqYq2hsL2Q_eNgmOG5fzH6V2x_XUxF8mx_mEuzmbhXwQbuSuYx4QrYG/s1600/business_man2_4_think.png",
    "memo_senpai_stern.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEh-_r1tYuiOicwB0kiiTCh8agF8SToBv9jqsc4LcnWPdgfAE65qjQmPobIVnj1j9iX_x3hsvaQke3Za0nmVGXG1LT5HG-sSX1W6t_Sy4oMh1dtA3H3eTmGMaaoDRb4mtEqS31VG3h2LlwH7/s1600/businessman7_angry.png",
    "memo_senpai_ponder.png": "https://blogger.googleusercontent.com/img/b/R29vZ2xl/AVvXsEjOk9eOPvqEClDGLB3wpGDccYDQcRDrBAaB7o4gWqdrfIKsqJY79RRPloj5qZM4-uNstWBdaxA7txXU-CWsi5nu6bIwvCvZ1BEXnfRh79JNBjVKUT09XsiKgvBA76wiO0xONNEi2eA_MRtA/s1600/businessman2_kangaechu.png",
}


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def download_sprites() -> int:
    IR_DIR.mkdir(parents=True, exist_ok=True)
    assert len(IRASUTOYA_URLS) <= 20, f"Too many Irasutoya assets: {len(IRASUTOYA_URLS)}"
    for fname, url in IRASUTOYA_URLS.items():
        dest = IR_DIR / fname
        if dest.exists() and Image.open(dest).width >= 900:
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            im = Image.open(io.BytesIO(r.read())).convert("RGBA")
        im = upscale_crisp(im, 900)
        im.save(dest)
    count = len(list(IR_DIR.glob("memo_*.png")))
    assert count <= 20, f"Downloaded Irasutoya count exceeds 20: {count}"
    assert count <= 15, f"Expected <= 15 unique Irasutoya assets, got {count}"
    print(f"[assets] v3_ir/memo_*.png count = {count} (<= 15, <= 20 OK)")
    return count


def tint_mom_cardigan(im: Image.Image) -> Image.Image:
    """お母さんの服を暖かいオフィスカーディガン風に色変え（髪・顔・口元を保護）。"""
    up = upscale_crisp(im, 900)
    tinted = tint_clothes(up, hue_shift=0.18, sat_min=0.15, y_min_ratio=0.62)
    orig_arr = np.array(up)
    tint_arr = np.array(tinted)
    h, _ = orig_arr.shape[:2]
    rgb = orig_arr[..., :3].astype(np.float32) / 255.0
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    # 茶髪と赤い口元を保護し、紫〜ピンクの衣服領域のみを差し替える
    is_hair = (r > g) & (g >= b) & (r < 0.65) & ((r - b) > 0.05)
    is_garment = (b > g * 0.94) & (r > g * 0.85) & ((r - b) < 0.25)
    yy = np.arange(h)[:, None]
    keep_tint = (yy >= int(h * 0.63)) & is_garment & (~is_hair)
    out = orig_arr.copy()
    out[keep_tint] = tint_arr[keep_tint]
    return Image.fromarray(out, "RGBA")


def add_soft_gloom_mom(im: Image.Image) -> Image.Image:
    """Mom 用の柔らかなガーン影（茶髪上端が段差にならないよう上下フェード）。"""
    base = im.convert("RGBA")
    arr = np.array(base)
    ys, xs = np.where(arr[..., 3] > 20)
    if len(ys) == 0:
        return base
    y0_b, y1_b = int(ys.min()), int(ys.max())
    bh = max(1, y1_b - y0_b)
    gy0 = y0_b + int(bh * 0.14)
    gy1 = y0_b + int(bh * 0.44)
    w, h = base.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for y in range(gy0, gy1):
        t = (y - gy0) / max(1, gy1 - gy0)
        fade = min(1.0, t / 0.22) * ((1.0 - t) ** 1.2)
        alpha = int(165 * fade)
        d.line([(0, y), (w, y)], fill=(25, 18, 52, alpha))
    cx = int((xs.min() + xs.max()) / 2)
    span = max(40, int((xs.max() - xs.min()) * 0.26))
    for dx in range(-span, span + 1, max(12, span // 6)):
        d.line([(cx + dx, gy0 + 26), (cx + dx, gy1 - 14)], fill=(12, 8, 28, 105), width=max(2, w // 180))
    ov_a = np.minimum(np.array(ov.split()[3]), arr[..., 3])
    ov_arr = np.array(ov)
    ov_arr[..., 3] = ov_a
    return Image.alpha_composite(base, Image.fromarray(ov_arr, "RGBA"))


def make_note_crumpled() -> Path:
    """黄色い付箋「16時早退 引継」＋ゴミ箱イラスト（PIL 描画）。"""
    W, H = 960, 920
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 1. ゴミ箱（右下〜中央下）
    bx0, bx1, by0, by1 = 300, 820, 410, 875
    inset = 58
    # 影（底面）
    d.ellipse([bx0 + 30, by1 - 28, bx1 - 30, by1 + 20], fill=(35, 42, 56, 70))
    # 本体台形
    body_pts = [(bx0, by0), (bx1, by0), (bx1 - inset, by1), (bx0 + inset, by1)]
    d.polygon(body_pts, fill="#7c96b2", outline=LINE, width=9)
    # 右側の陰影と左側のハイライト
    d.polygon([(bx0 + 18, by0 + 14), (bx0 + 115, by0 + 14), (bx0 + inset + 85, by1 - 12), (bx0 + inset + 12, by1 - 12)], fill="#9ab5d1")
    d.polygon([(bx1 - 135, by0 + 14), (bx1 - 16, by0 + 14), (bx1 - inset - 10, by1 - 12), (bx1 - inset - 105, by1 - 12)], fill="#627b96")
    d.polygon(body_pts, outline=LINE, width=9)
    # 縦リブ線
    for frac in (0.28, 0.50, 0.72):
        tx = bx0 + (bx1 - bx0) * frac
        bx_f = (bx0 + inset) + ((bx1 - inset) - (bx0 + inset)) * frac
        d.line([(tx, by0 + 86), (bx_f, by1 - 26)], fill="#516882", width=7)
    # リサイクル風バッジ
    cx, cy = (bx0 + bx1) // 2, (by0 + by1) // 2 + 52
    d.ellipse([cx - 66, cy - 66, cx + 66, cy + 66], fill="#eef7f2", outline="#3c8a5e", width=8)
    # 緑のリサイクル矢印風の三角形マーク
    for ang in (0, 120, 240):
        rad = np.deg2rad(ang - 90)
        x1 = cx + 34 * np.cos(rad)
        y1 = cy + 34 * np.sin(rad)
        rad2 = np.deg2rad(ang + 25 - 90)
        x2 = cx + 34 * np.cos(rad2)
        y2 = cy + 34 * np.sin(rad2)
        d.line([(x1, y1), (x2, y2)], fill="#2f855a", width=11)
        d.ellipse([x2 - 8, y2 - 8, x2 + 8, y2 + 8], fill="#2f855a")
    # 口縁（楕円）
    d.ellipse([bx0 - 14, by0 - 44, bx1 + 14, by0 + 46], fill="#607791", outline=LINE, width=9)
    d.ellipse([bx0 + 18, by0 - 28, bx1 - 18, by0 + 30], fill="#2e3a48", outline=LINE, width=6)

    # 2. くしゃっと落ちる黄色い引き継ぎメモ（左上〜ゴミ箱の口へ）
    memo = Image.new("RGBA", (660, 560), (0, 0, 0, 0))
    md = ImageDraw.Draw(memo)
    # 少し折れ曲がった付箋の輪郭
    pts = [
        (55, 65), (295, 42), (575, 58), (605, 195),
        (568, 435), (430, 488), (110, 468), (38, 305),
    ]
    md.polygon(pts, fill="#ffe86b", outline=LINE, width=9)
    # 左上ハイライト & 右下折れ影
    md.polygon([(62, 74), (295, 52), (562, 68), (540, 140), (74, 150)], fill="#fff5a8")
    md.polygon([(568, 435), (430, 488), (465, 365), (582, 330)], fill="#e0ba38")
    md.line([(465, 365), (430, 488)], fill=LINE, width=6)
    md.line([(465, 365), (582, 330)], fill=LINE, width=6)
    # しわ・折れ線
    md.line([(92, 235), (205, 255), (150, 315)], fill="#c8a22b", width=5)
    md.line([(455, 145), (528, 200)], fill="#c8a22b", width=5)
    md.polygon(pts, outline=LINE, width=9)
    # 上部の赤い付箋帯
    md.polygon([(62, 74), (568, 66), (572, 114), (60, 124)], fill="#ffcf40", outline=LINE, width=6)
    # 文字（「16時早退」「引継」）— サムネ縮小でも一目で読める太さ
    md.text((312, 218), "16時早退", font=font(ROUND9, 96), fill="#c81e1e", anchor="mm")
    md.line([(115, 292), (490, 292)], fill="#c49a2c", width=5)
    md.text((306, 372), "引継メモ", font=font(ROUND9, 102), fill="#261f18", anchor="mm")

    memo_rot = memo.rotate(8, expand=True, resample=Image.Resampling.BICUBIC)
    im.alpha_composite(memo_rot, (54, 48))

    # 落下モーション線（上・左）
    for (x0, y0, x1, y1) in [(90, 18, 126, 70), (150, 10, 175, 58), (645, 52, 628, 108)]:
        d.line([(x0, y0), (x1, y1)], fill="#607791", width=8)

    bbox = im.getbbox()
    if bbox:
        im = im.crop((max(0, bbox[0] - 12), max(0, bbox[1] - 12), min(W, bbox[2] + 12), min(H, bbox[3] + 12)))
    out = PROP_DIR / "memo_note_crumpled.png"
    im.save(out)
    return out


def make_binder() -> Path:
    """整然と清書された全社共有マニュアルバインダー（PIL 描画）。"""
    W, H = 940, 1040
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 背面ページ束（右と上の厚み）
    d.rounded_rectangle([165, 58, 845, 965], 28, fill="#f5f2e8", outline=LINE, width=9)
    for x_off in (802, 816, 830):
        d.line([(x_off, 82), (x_off, 945)], fill="#cfc9b8", width=4)

    # 表紙（厚手の紺青バインダー）
    d.rounded_rectangle([105, 82, 805, 992], 28, fill="#2454a1", outline=LINE, width=10)
    # 背表紙＋ハイライト帯
    d.rounded_rectangle([105, 82, 205, 992], 26, fill="#1a3f7a", outline=LINE, width=9)
    d.rectangle([208, 92, 232, 982], fill="#3e72c4")
    # 下部シャドウ
    d.rectangle([208, 932, 795, 982], fill="#1b4180")
    d.rounded_rectangle([105, 82, 805, 992], 28, outline=LINE, width=10)

    # 表紙の白い印字プレート
    lx0, ly0, lx1, ly1 = 265, 195, 748, 810
    d.rounded_rectangle([lx0 + 8, ly0 + 10, lx1 + 8, ly1 + 10], 20, fill=(14, 30, 64, 110))
    d.rounded_rectangle([lx0, ly0, lx1, ly1], 20, fill="#fffef8", outline="#1a3869", width=7)
    # 上帯バッジ「全社共有」
    d.rounded_rectangle([lx0 + 36, ly0 + 34, lx1 - 36, ly0 + 114], 14, fill="#1d4d99")
    d.text(((lx0 + lx1) // 2, ly0 + 74), "全社共有", font=font(GOTH9, 54), fill="#ffffff", anchor="mm")
    # メイン題名
    d.text(((lx0 + lx1) // 2, ly0 + 225), "業務改善", font=font(GOTH9, 86), fill="#1b2233", anchor="mm")
    d.text(((lx0 + lx1) // 2, ly0 + 335), "マニュアル", font=font(GOTH9, 82), fill="#1b2233", anchor="mm")
    d.line([(lx0 + 48, ly0 + 412), (lx1 - 48, ly0 + 412)], fill="#cbd5e1", width=5)
    # 起案者クレジット帯
    d.rounded_rectangle([lx0 + 36, ly0 + 448, lx1 - 36, ly0 + 558], 14, fill="#fff3c4", outline="#e6a817", width=5)
    d.text(((lx0 + lx1) // 2, ly0 + 503), "起案：佐藤", font=font(GOTH9, 64), fill="#b81d13", anchor="mm")

    # 赤い「本社採用」スタンプ
    sx, sy = 695, 860
    d.rounded_rectangle([sx - 125, sy - 46, sx + 125, sy + 46], 16, fill="#fff8f8", outline="#d91e2a", width=8)
    d.text((sx, sy), "本社採用", font=font(GOTH9, 48), fill="#d91e2a", anchor="mm")

    # 少し傾けて立体感
    im = im.rotate(-4, expand=True, resample=Image.Resampling.BICUBIC)
    bbox = im.getbbox()
    if bbox:
        im = im.crop((max(0, bbox[0] - 12), max(0, bbox[1] - 12), min(im.width, bbox[2] + 12), min(im.height, bbox[3] + 12)))
    out = PROP_DIR / "memo_binder.png"
    im.save(out)
    return out


def make_white_manual_binder() -> Image.Image:
    """先輩の手持ち合成用の白い清潔マニュアルバインダー。"""
    W, H = 440, 540
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # ページ厚み
    d.rounded_rectangle([62, 24, 412, 502], 20, fill="#eae6da", outline=LINE, width=8)
    # 白表紙
    d.rounded_rectangle([32, 34, 392, 514], 20, fill="#fcfcf8", outline=LINE, width=9)
    # 青い背表紙アクセント
    d.rounded_rectangle([32, 34, 88, 514], 16, fill="#2454a1", outline=LINE, width=8)
    # 青いタイトル帯
    d.rounded_rectangle([114, 96, 362, 238], 12, fill="#eef4ff", outline="#2454a1", width=5)
    d.text((238, 138), "全社共有", font=font(GOTH9, 36), fill="#2454a1", anchor="mm")
    d.text((238, 194), "マニュアル", font=font(GOTH9, 40), fill="#1b2233", anchor="mm")
    # 起案ライン
    d.rounded_rectangle([118, 282, 358, 364], 12, fill="#fff6d6", outline="#e0a820", width=4)
    d.text((238, 323), "起案：佐藤", font=font(GOTH9, 42), fill="#c81e1e", anchor="mm")
    return im


def build_props_and_sprites() -> dict[str, int]:
    """全キャラ加工・小道具生成を実行し、各ファイルの正確な幅(srcW)マップを返す。"""
    PROP_DIR.mkdir(parents=True, exist_ok=True)
    widths: dict[str, int] = {}

    # 1. Mom (memo_mom) 8表情のカーディガン色替え → v3_props/
    mom_keys = [
        "laugh", "angry", "smile", "cry",
        "idea", "shock", "surprise", "think",
    ]
    for k in mom_keys:
        src_im = Image.open(IR_DIR / f"memo_mom_{k}.png")
        tinted = tint_mom_cardigan(src_im)
        if k == "cry":
            # 原画の涙に頬の赤みを添えて切実さアップ
            tinted = add_blush_tears(tinted, cheek_y_ratio=0.47, tear=False)
        out = PROP_DIR / f"memo_mom_{k}.png"
        tinted.save(out)
        widths[f"v3_props/memo_mom_{k}.png"] = tinted.width

    # Mom 追加感情バリエーション: gloom & blush
    mom_think_tinted = Image.open(PROP_DIR / "memo_mom_think.png")
    mom_gloom = add_soft_gloom_mom(mom_think_tinted)
    mom_gloom.save(PROP_DIR / "memo_mom_gloom.png")
    widths["v3_props/memo_mom_gloom.png"] = mom_gloom.width

    mom_laugh_tinted = Image.open(PROP_DIR / "memo_mom_laugh.png")
    mom_blush = add_blush_tears(mom_laugh_tinted, cheek_y_ratio=0.47, tear=False)
    mom_blush.save(PROP_DIR / "memo_mom_blush.png")
    widths["v3_props/memo_mom_blush.png"] = mom_blush.width

    # 2. Senior (memo_senpai) v3_ir の元幅記録 + v3_props 加工版
    for fname in IRASUTOYA_URLS:
        if fname.startswith("memo_senpai_"):
            im = Image.open(IR_DIR / fname)
            widths[f"v3_ir/{fname}"] = im.width

    # 冷徹・威圧顔（額ガーン影）
    senpai_ponder = upscale_crisp(Image.open(IR_DIR / "memo_senpai_ponder.png"), 900)
    senpai_cold = add_gloom_forehead(senpai_ponder, top_ratio=0.10, bot_ratio=0.38)
    senpai_cold.save(PROP_DIR / "memo_senpai_cold.png")
    widths["v3_props/memo_senpai_cold.png"] = senpai_cold.width

    # 白マニュアル手持ち合成版
    senpai_smile = upscale_crisp(Image.open(IR_DIR / "memo_senpai_smile.png"), 900)
    white_binder = make_white_manual_binder()
    senpai_binder = compose_held_prop(
        senpai_smile, white_binder, x_ratio=0.73, y_ratio=0.76, prop_w_ratio=0.40, angle=-8.0
    )
    senpai_binder.save(PROP_DIR / "memo_senpai_binder.png")
    widths["v3_props/memo_senpai_binder.png"] = senpai_binder.width

    # 3. PIL 小道具 2 点
    p_note = make_note_crumpled()
    widths["v3_props/memo_note_crumpled.png"] = Image.open(p_note).width
    p_binder = make_binder()
    widths["v3_props/memo_binder.png"] = Image.open(p_binder).width

    return widths


# ---------- 読み辞書 & カット定義 ----------
READ = {
    "佐藤さん": "さとうさん",
    "佐藤": "さとう",
    "16時直前": "じゅうろくじちょくぜん",
    "16時": "じゅうろくじ",
    "時短": "じたん",
    "保育園": "ほいくえん",
    "引き継ぎ": "ひきつぎ",
    "引き継がせて": "ひきつがせて",
    "私": "わたし",
    "俺": "おれ",
    "先輩": "せんぱい",
    "不要": "ふよう",
    "翌朝": "よくあさ",
    "戦力外": "せんりょくがい",
    "夕方": "ゆうがた",
    "退社": "たいしゃ",
    "業務": "ぎょうむ",
    "起案者": "きあんしゃ",
    "付箋": "ふせん",
    "名前": "なまえ",
    "本社採用": "ほんしゃさいよう",
    "本社": "ほんしゃ",
    "原本は": "げんぽんは、",
    "原本": "げんぽん",
    "破棄": "はき",
    "清書": "せいしょ",
    "他部署": "たぶしょ",
    "介護": "かいご",
    "職場": "しょくば",
    "宝": "たから",
    "お先": "おさき",
    "ゴミ箱": "ゴミばこ",
    "今日": "きょう",
    "昨日": "きのう",
    "工夫": "くふう",
    "否定": "ひてい",
    "変更": "へんこう",
    "鍵": "かぎ",
    "青い": "あおい",
    "笑顔": "えがお",
    "優しさ": "やさしさ",
    "全部": "ぜんぶ",
    "忘れ物": "わすれもの",
    "表紙": "ひょうし",
}

SPEAKER_MAP = {
    "N": 3,      # ずんだもん ノーマル (gentle clear)
    "NW": 1,     # ずんだもん あまあま (warm ending)
    "M": 2,      # 四国めたん ノーマル
    "MH": 6,     # 四国めたん ツンツン (hurt/protest)
    "MG": 0,     # 四国めたん あまあま (tearful gratitude)
    "SC": 82,    # 青山龍星 不機嫌 (blunt/gruff)
    "SW": 84,    # 青山龍星 しっとり (warm sincere confession)
}
CAP_MAP = {
    "N": "navy", "NW": "navy",
    "M": "pink", "MH": "pink", "MG": "pink",
    "SC": "green", "SW": "green",
}
SPEED_MAP = {
    "N": 1.25, "NW": 1.25,
    "M": 1.22, "MH": 1.22, "MG": 1.22,
    "SC": 1.22, "SW": 1.12,
}

BG_DAY = "v3_bg/office_day.jpg"
BG_EVE = "v3_bg/office_evening.jpg"

CARD_MANUAL = {
    "type": "document",
    "docType": "manual",
    "header": "業務改善マニュアル",
    "subheader": "起案：佐藤（時短）",
    "lines": [
        {"label": "01 引継手順", "text": "16時前チェック表（佐藤案）"},
        {"label": "02 誤記防止", "text": "請求書・納期ダブル確認ルール"},
        {"label": "03 共有形式", "text": "5分で読める定型連絡メモ"},
        {"label": "起案者", "text": "佐藤（時短勤務）", "accent": True},
    ],
    "x": 540,
    "y": 1220,
    "w": 960,
}

CARD_MEMO_1 = {
    "type": "document",
    "docType": "memo",
    "header": "先輩のメモ裏の付箋",
    "lines": [
        {"text": "手書きのまま回すと「誰が雑に書いた」と\n他部署が時短を責める。", "accent": True},
        {"text": "俺が清書して名前ごと本社へ通した。"},
        {"text": "元の紙は情報漏洩防止で即破棄。"},
    ],
    "x": 540,
    "y": 1220,
    "w": 960,
}

CARD_MEMO_2 = {
    "type": "document",
    "docType": "memo",
    "header": "先輩のメモ裏の付箋",
    "lines": [
        {"text": "手書きのまま回すと「誰が雑に書いた」と\n他部署が時短を責める。"},
        {"text": "俺が清書して名前ごと本社へ通した。", "accent": True},
        {"text": "元の紙は情報漏洩防止で即破棄。"},
    ],
    "stamp": "本社採用",
    "x": 540,
    "y": 1220,
    "w": 960,
}


def build_slides(widths: dict[str, int]) -> list[dict]:
    def L(src: str, x: int = 540, y: int = 700, w: int = 860, char: bool = True, **kw) -> dict:
        d = {
            "src": src,
            "x": x,
            "y": y,
            "w": w,
            "char": char,
            "srcW": widths[src],
            "enter": kw.pop("enter", "none"),
            "anim": kw.pop("anim", "breathe"),
        }
        d.update(kw)
        return d

    def P(src: str, x: int = 540, y: int = 740, w: int = 720, **kw) -> dict:
        return L(src, x=x, y=y, w=w, char=False, outline=kw.pop("outline", False), **kw)

    def mk(t: str, x: int, y: int, size: int, **kw) -> dict:
        return {"type": t, "x": x, "y": y, "size": size, **kw}

    def se(file: str, at: float = 0.0, volume: float = 0.55) -> dict:
        return {"file": file, "at": at, "volume": volume}

    def to_speech(txt: str) -> str:
        sp = txt.replace("**", "").replace("\n", "").replace("…？", "？").replace("…！", "！").replace("…", "、")
        for k in sorted(READ, key=len, reverse=True):
            sp = sp.replace(k, READ[k])
        return sp.strip("、").replace("、、", "、")

    def cut(role: str, text: str, layers: list[dict], **kw) -> dict:
        speech = kw.pop("speech", None) or to_speech(text)
        s = {
            "type": "story",
            "cap": CAP_MAP[role],
            "text": text,
            "speech": speech,
            "seconds": kw.pop("seconds", 1.3),
            "speaker": SPEAKER_MAP[role],
            "speed": kw.pop("speed", SPEED_MAP[role]),
            "layers": layers,
            "shot": kw.pop("shot", "bust"),
        }
        if role == "SC":
            s.setdefault("pitch", -0.02)
            s.setdefault("intonation", 0.8)
        elif role == "SW":
            s.setdefault("intonation", 1.3)
        s.update(kw)
        return s

    M_SMILE = "v3_props/memo_mom_smile.png"
    M_LAUGH = "v3_props/memo_mom_laugh.png"
    M_ANGRY = "v3_props/memo_mom_angry.png"
    M_CRY = "v3_props/memo_mom_cry.png"
    M_IDEA = "v3_props/memo_mom_idea.png"
    M_SHOCK = "v3_props/memo_mom_shock.png"
    M_SURP = "v3_props/memo_mom_surprise.png"
    M_THINK = "v3_props/memo_mom_think.png"
    M_GLOOM = "v3_props/memo_mom_gloom.png"
    M_BLUSH = "v3_props/memo_mom_blush.png"

    S_COLD = "v3_props/memo_senpai_cold.png"
    S_BINDER = "v3_props/memo_senpai_binder.png"
    S_SMILE = "v3_ir/memo_senpai_smile.png"
    S_ANGRY = "v3_ir/memo_senpai_angry.png"
    S_CRY = "v3_ir/memo_senpai_cry.png"
    S_SHOCK = "v3_ir/memo_senpai_shock.png"
    S_THINK = "v3_ir/memo_senpai_think.png"
    S_PONDER = "v3_ir/memo_senpai_ponder.png"

    NOTE = "v3_props/memo_note_crumpled.png"
    BINDER = "v3_props/memo_binder.png"

    slides = [
        # 0: 0s Hook (firstFrame: face)
        cut("SC", "このメモ**不要**。\n早く帰って",
            [L(S_COLD, x=540, y=640, w=960, speaking=True, anim="none")],
            bg=BG_DAY, bgBlur=True, fx="gloom", shot="hook",
            marks=[mk("gloomLines", 210, 770, 120), mk("exclaim", 860, 720, 140)],
            se=se("shock1.mp3", 0.0, 0.65), pitch=-0.02, intonation=0.8),

        # 1: 冒頭リアクション
        cut("MH", "えっ…今\n**捨てた**！？",
            [L(M_SHOCK, x=540, y=680, w=940, speaking=True, anim="shake")],
            fx="spiralBlue", shot="face",
            marks=[mk("shock", 540, 660, 180), mk("sweat", 830, 790, 120)],
            se=se("surprise1.mp3", 0.0, 0.6), intonation=1.35,
            speech="えっ、いますてた！？"),

        # 2-9: 状況設定＆毎朝のゴミ箱ルーティン
        cut("N", "時短勤務の\n私",
            [L(M_SMILE, x=540, y=720, w=820, anim="nod")],
            bg=BG_DAY, shot="bust",
            speech="じたんきんむのわたし"),

        cut("N", "16時のお迎え\n毎日必死",
            [L(M_IDEA, x=540, y=720, w=800, anim="bob")],
            bg=BG_DAY, bgBlur=True, shot="bust",
            marks=[mk("accent", 540, 770, 230)],
            speech="じゅうろくじのおむかえまいにちひっし"),

        cut("M", "引き継ぎメモ\n書きました！",
            [L(M_LAUGH, x=540, y=710, w=840, speaking=True, anim="hop")],
            bg=BG_DAY, shot="bust",
            marks=[mk("sparkle", 850, 740, 120)],
            se=se("kira1.mp3", 0.05, 0.45), intonation=1.2,
            speech="ひきつぎメモかきました！"),

        cut("N", "丁寧にメモを\n残すのに",
            [L(M_SMILE, x=280, y=940, w=660, anim="nod"), L(S_THINK, x=790, y=830, w=650, anim="none")],
            bg=BG_DAY, shot="panR",
            speech="ていねいにメモをのこすのに"),

        cut("N", "翌朝 先輩は\n無言で",
            [L(S_COLD, x=540, y=680, w=860, anim="none")],
            bg=BG_DAY, bgBlur=True, shot="bust",
            marks=[mk("glint", 760, 770, 85)],
            se=se("eye-shine1.mp3", 0.05, 0.45),
            speech="よくあさせんぱいはむごんで"),

        cut("N", "**ゴミ箱**へ\n捨ててしまう",
            [P(NOTE, x=540, y=770, w=720, enter="drop", anim="shake")],
            fx="gloom", shot="face",
            marks=[mk("shock", 850, 740, 140)],
            se=se("shock2.mp3", 0.0, 0.55),
            speech="ゴミばこへすててしまう"),

        cut("M", "昨日も\n今日も…",
            [L(M_THINK, x=540, y=720, w=820, speaking=True, anim="breathe")],
            bg=BG_DAY, bgBlur=True, shot="bust",
            marks=[mk("sweat", 810, 800, 110)],
            speech="きのうもきょうも"),

        cut("N", "忙しいのかと\n耐えていた",
            [L(S_PONDER, x=540, y=700, w=820, anim="none")],
            bg=BG_DAY, bgBlur=True, shot="bust",
            marks=[mk("gloomLines", 240, 780, 110)],
            speech="いそがしいのかとたえていた"),

        # 10-15: 限界＆Peak 1（16時直前の突き放し）
        cut("N", "16時直前\n急な変更",
            [L(M_SURP, x=540, y=720, w=840, anim="shake")],
            bg=BG_DAY, shot="bust",
            marks=[mk("exclaim", 850, 720, 140)],
            se=se("warning1.mp3", 0.0, 0.45),
            speech="じゅうろくじちょくぜんきゅうなへんこう"),

        cut("MH", "これだけ\n引き継がせて！",
            [L(M_ANGRY, x=280, y=940, w=660, speaking=True, anim="lunge"), L(S_COLD, x=790, y=830, w=650, anim="none")],
            bg=BG_DAY, bgBlur=True, fx="shuchu", fxColor="#1c2d52", shot="panL",
            se=se("tsukkomi-1.mp3", 0.0, 0.55), intonation=1.4,
            speech="これだけひきつがせて！"),

        cut("SC", "もういい\n帰って",
            [L(S_COLD, x=540, y=670, w=920, speaking=True, anim="rage")],
            fx="burstRed", camera="shake", shot="anger",
            marks=[mk("anger", 830, 700, 150), mk("zigzag", 540, 710, 110)],
            se=se("don-1.mp3", 0.0, 0.65), pitch=-0.02, intonation=0.85,
            speech="もういい、かえって"),

        cut("MH", "私って…\n**戦力外**ですか…",
            [L(M_CRY, x=540, y=680, w=920, speaking=True, anim="tremble")],
            fx="gloom", shot="face",
            marks=[mk("gloomLines", 230, 780, 120), mk("wavy", 540, 1120, 120)],
            se=se("despair1.mp3", 0.0, 0.5), intonation=1.1,
            speech="わたしってせんりょくがいですか"),

        cut("N", "先輩は\n背を向けた",
            [L(S_THINK, x=540, y=690, w=820, anim="none")],
            bg=BG_DAY, bgBlur=True, shot="bust",
            speech="せんぱいはせをむけた"),

        cut("N", "泣きながら\n会社を出た",
            [L(M_GLOOM, x=540, y=720, w=840, anim="sink")],
            bg=BG_EVE, bgBlur=True, fx="darkVignette", shot="bust",
            se=se("shock3.mp3", 0.0, 0.4),
            speech="なきながらかいしゃをでた"),

        # 16-24: Peak 2（夕方のオフィスで物を発見・自力真相）
        cut("N", "忘れ物で\n席へ戻る",
            [L(M_SURP, x=540, y=740, w=800, anim="nod")],
            bg=BG_EVE, shot="bust",
            se=se("sceneswitch1.mp3", 0.0, 0.5),
            speech="わすれものでせきへもどる"),

        cut("N", "机の上に\n**青いファイル**",
            [P(BINDER, x=540, y=700, w=740, enter="pop", anim="float")],
            bg=BG_EVE, bgBlur=True, shot="face",
            marks=[mk("question", 860, 730, 140)],
            se=se("eye-shine1.mp3", 0.05, 0.5),
            speech="つくえのうえにあおいファイル"),

        cut("M", "業務\nマニュアル？",
            [L(M_SURP, x=540, y=700, w=860, speaking=True, anim="nod")],
            bg=BG_EVE, bgBlur=True, shot="face",
            marks=[mk("word", 840, 720, 110, text="ハッ！", rot=10)],
            intonation=1.25,
            speech="ぎょうむマニュアル？"),

        cut("N", "表紙をそっと\n開くと",
            [P(BINDER, x=540, y=680, w=800, anim="stretch")],
            bg=BG_EVE, bgBlur=True, flash=True, shot="face",
            marks=[mk("glint", 820, 720, 120)],
            se=se("kira2.mp3", 0.0, 0.6),
            speech="ひょうしをそっとひらくと"),

        # Card 1: 全社共有・業務改善マニュアル
        cut("M", "えっ…これ\n**私のメモ**！？",
            [],
            bg=BG_EVE, bgBlur=True, shot="bust",
            card=CARD_MANUAL, hold=0.05,
            se=se("flash1.mp3", 0.0, 0.5), intonation=1.35,
            speech="えっこれわたしのメモ！？"),

        cut("M", "起案者も\n**私の名前**…！",
            [L(M_IDEA, x=540, y=680, w=920, speaking=True, anim="hop")],
            bg=BG_EVE, bgBlur=True, fx="shuchu", fxColor="#ffe17d", shot="face",
            marks=[mk("exclaim", 860, 700, 150)],
            se=se("kira1.mp3", 0.0, 0.55), intonation=1.35,
            speech="きあんしゃもわたしのなまえ！"),

        cut("N", "奥に一枚の\n付箋が",
            [P(BINDER, x=540, y=700, w=740, anim="float")],
            bg=BG_EVE, bgBlur=True, shot="bust",
            marks=[mk("accent", 540, 760, 220)],
            se=se("papa1.mp3", 0.0, 0.45),
            speech="おくにいちまいのふせんが"),

        # Card 2: 先輩のメモ裏の付箋 (2カットで全文読ませる)
        cut("SW", "手書きだと\n他部署が責める",
            [],
            bg=BG_EVE, bgBlur=True, shot="bust",
            card=CARD_MEMO_1, speed=1.18, intonation=1.15,
            se=se("message-display1.mp3", 0.0, 0.5),
            speech="てがきだとたぶしょがせめる"),

        cut("SW", "清書し本社へ\n原本は破棄",
            [],
            bg=BG_EVE, bgBlur=True, shot="bust",
            card=CARD_MEMO_2, speed=1.18, intonation=1.25, hold=0.05,
            se=se("correct1.mp3", 0.1, 0.5),
            speech="せいしょし、ほんしゃへ。げんぽんははき"),

        # 25-32: 感情の揺さぶり・先輩の再登場と告白
        cut("MG", "**守って**\nくれてたの…",
            [L(M_CRY, x=540, y=680, w=920, speaking=True, anim="tremble")],
            bg=BG_EVE, bgBlur=True, fx="warmGlow", shot="face",
            marks=[mk("heart", 850, 740, 120)],
            se=se("kira2.mp3", 0.0, 0.5), intonation=1.2,
            speech="まもってくれてたの"),

        cut("N", "そこへ\n先輩が戻る",
            [L(S_PONDER, x=540, y=700, w=820, enter="slideR", anim="none")],
            bg=BG_EVE, shot="bust",
            marks=[mk("exclaim", 820, 720, 130)],
            se=se("surprise1.mp3", 0.0, 0.5),
            speech="そこへせんぱいがもどる"),

        cut("MG", "知らずに\nすみません！",
            [L(S_CRY, x=290, y=840, w=650, anim="none"), L(M_CRY, x=790, y=940, w=660, speaking=True, anim="bow")],
            bg=BG_EVE, bgBlur=True, shot="panR",
            marks=[mk("sweat", 450, 820, 100)],
            intonation=1.25,
            speech="しらずにすみません！"),

        cut("SW", "いや\n悪かったな",
            [L(S_CRY, x=540, y=680, w=860, speaking=True, anim="nod")],
            bg=BG_EVE, bgBlur=True, shot="bust",
            intonation=1.25, speech="いや、わるかったな"),

        cut("SW", "昔俺も介護時短で\n冷たくされたから…",
            [L(S_THINK, x=540, y=670, w=920, speaking=True, anim="breathe")],
            fx="gloom", shot="face",
            se=se("anxiety-piano1.mp3", 0.0, 0.45), intonation=1.3,
            speech="むかしおれもかいごじたんでつめたくされたから"),

        cut("SW", "工夫は\n否定させない",
            [L(S_PONDER, x=540, y=690, w=840, speaking=True, anim="nod")],
            bg=BG_EVE, bgBlur=True, shot="bust",
            marks=[mk("accent", 540, 760, 230)],
            intonation=1.3,
            speech="くふうはひていさせない"),

        cut("SW", "君のメモは\n**職場の宝**だ",
            [L(S_SMILE, x=540, y=670, w=900, speaking=True, anim="nod")],
            bg=BG_EVE, bgBlur=True, fx="warmGlow", shot="face",
            marks=[mk("glint", 790, 740, 100), mk("sparkle", 240, 780, 110)],
            se=se("clearing1.mp3", 0.0, 0.5), intonation=1.35,
            speech="きみのメモはしょくばのたからだ"),

        cut("MG", "先輩…\n泣けてきます",
            [L(M_CRY, x=540, y=680, w=920, speaking=True, anim="nod")],
            bg=BG_EVE, bgBlur=True, fx="warmGlow", shot="face",
            marks=[mk("heart", 850, 740, 130)],
            intonation=1.3,
            speech="せんぱい、なけてきます"),

        # 33-38: 翌朝コールバック＆温かなループ締め
        cut("N", "翌朝 先輩が\n来た",
            [L(S_BINDER, x=540, y=680, w=820, enter="slideL", anim="nod")],
            bg=BG_DAY, fx="warmGlow", shot="bust",
            se=se("sceneswitch1.mp3", 0.0, 0.45),
            speech="よくあさせんぱいがきた"),

        cut("SW", "**本社採用**だ\n胸を張れ",
            [L(S_BINDER, x=540, y=670, w=880, speaking=True, anim="nod")],
            bg=BG_DAY, bgBlur=True, fx="warmGlow", shot="bust",
            marks=[mk("sparkle", 250, 760, 120), mk("glint", 820, 740, 105)],
            se=se("kira2.mp3", 0.0, 0.55), intonation=1.3,
            speech="ほんしゃさいようだ、むねをはれ"),

        cut("N", "16時\n笑顔の私に",
            [L(M_SMILE, x=540, y=690, w=880, enter="pop", anim="hop")],
            bg=BG_DAY, bgBlur=True, fx="warmGlow", shot="face",
            marks=[mk("glint", 830, 730, 110), mk("sparkle", 230, 800, 110)],
            se=se("correct1.mp3", 0.0, 0.5),
            speech="じゅうろくじえがおのわたしに"),

        cut("SW", "佐藤さん、今日も\n**お先にどうぞ**",
            [L(S_BINDER, x=540, y=670, w=880, speaking=True, anim="nod")],
            bg=BG_DAY, bgBlur=True, fx="warmGlow", shot="face",
            marks=[mk("sparkle", 860, 740, 120)],
            se=se("pa1.mp3", 0.05, 0.45), intonation=1.3,
            speech="さとうさん、きょうもおさきにどうぞ"),

        cut("MG", "はい！**ありがとう**\nございます！",
            [L(M_BLUSH, x=540, y=690, w=900, speaking=True, anim="hop")],
            bg=BG_DAY, bgBlur=True, fx="warmGlow", shot="face",
            marks=[mk("blush", 540, 1110, 160), mk("heart", 830, 760, 120), mk("sparkle", 240, 780, 120)],
            se=se("kira2.mp3", 0.0, 0.55), intonation=1.35,
            speech="はい！ありがとうございます！"),

        cut("NW", "全部 **優しさ**\nだった",
            [L(S_BINDER, x=280, y=860, w=650, anim="nod"), L(M_BLUSH, x=790, y=940, w=660, anim="hop")],
            bg=BG_DAY, bgBlur=True, fx="warmGlow", shot="bust",
            marks=[mk("heart", 540, 760, 130), mk("sparkle", 870, 780, 110)],
            se=se("chan-chan1.mp3", 0.15, 0.4),
            speech="ぜんぶ、やさしさだった"),
    ]

    # バリデーション
    assert 38 <= len(slides) <= 44, f"Cut count {len(slides)} not in 38..44"
    se_total = sum(len(s["se"]) if isinstance(s.get("se"), list) else (1 if s.get("se") else 0) for s in slides)
    assert 24 <= se_total <= 30, f"SE count {se_total} not in 24..30"
    allowed_spk = {0, 1, 2, 3, 6, 82, 84}
    for idx, s in enumerate(slides):
        assert s["speaker"] in allowed_spk, f"Bad speaker at {idx}: {s['speaker']}"
        plain = s["text"].replace("**", "")
        lines = plain.split("\n")
        assert len(lines) <= 2, f"Too many lines at {idx}: {plain!r}"
        max_ln = max(len(x) for x in lines)
        tot_c = len(plain.replace("\n", ""))
        assert max_ln <= 9, f"Line > 9 chars at {idx}: {plain!r}"
        assert tot_c <= 17, f"Cut > 17 chars at {idx}: {plain!r}"
        for l in s["layers"]:
            assert (STORY / l["src"]).exists(), f"Missing layer file: {l['src']}"
            assert l["srcW"] > 0
            if s["cap"] in ("pink", "green") and len(s["layers"]) == 1 and l["char"]:
                assert l.get("speaking") is True, f"Active speaker should have speaking=True at {idx}"
        if s.get("se"):
            se_list = s["se"] if isinstance(s["se"], list) else [s["se"]]
            for x in se_list:
                assert (ROOT / "public" / "se" / x["file"]).exists(), f"Missing SE: {x['file']}"
    return slides


def main() -> None:
    ir_count = download_sprites()
    widths = build_props_and_sprites()
    slides = build_slides(widths)

    ep = {
        "id": ID,
        "style": "chokotto",
        "fps": 30,
        "head": "pill",
        "capStyle": "pop",
        "charStyle": "clean",
        "camera": "jiwatto",
        "storyTitle": ["ちょこっと名言集", "毎朝メモを"],
        "headAccent": "捨てる先輩…",
        "headGlow": "rgba(255, 195, 75, 0.92)",
        "title": "【感動】毎朝私の引き継ぎメモをゴミ箱に捨てて「もう帰って」と冷たい先輩→机のファイルを見つけた瞬間、涙が止まらなくなった理由… #ちょこっと日和 #感動 #shorts",
        "voice": {"speaker": 3, "speed": 1.25, "name": "ずんだもん"},
        "voiceNames": ["四国めたん", "青山龍星"],
        "bgm": {
            "file": "v3_morning.mp3",
            "title": "Morning",
            "credit": "しゃろう",
            "opentracks": 2445,
            "page": "https://opentracks.com/bgm/detail/2445",
        },
        "bgmVolume": 0.16,
        "seCredit": "効果音ラボ",
        "illustrations": {"story": {"credit": "いらすとや"}},
        "cast": {
            "protagonist": "memo_mom",
            "type": "mother-30s",
            "others": ["memo_senpai"],
            "firstFrame": "face",
            "thumbAt": 46.0,
            "generated": ["v3_bg/office_day.jpg", "v3_bg/office_evening.jpg"],
            "irasutoyaCount": ir_count,
        },
        "thumb": {
            "style": "vs",
            "other": "v3_props/memo_senpai_cold.png",
            "hero": "v3_props/memo_mom_cry.png",
            "prop": "v3_props/memo_note_crumpled.png",
            "quote": "このメモ不要。\n早く帰って。",
            "hook": "ファイル棚の真実を知った瞬間…",
            "label": "毎朝メモを捨てる先輩",
            "bg": "teal",
        },
        "description": "16時退社の時短勤務。周りに迷惑をかけたくなくて毎朝ていねいに引き継ぎメモを残していた私。それなのに先輩は目の前でメモをゴミ箱へ捨て「もういい、帰って」と冷たく突き放す。忘れ物を取りに戻った夕方のオフィスで、先輩の机に分厚いファイルを見つけた瞬間――。\n\n※このお話はオリジナルのフィクションです。",
        "hashtags": ["ちょこっと日和", "感動", "泣ける話", "ワーママ", "職場", "Shorts"],
        "slides": slides,
    }

    out = ROOT / "src" / "episodes" / f"{ID}.json"
    out.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    se_total = sum(len(s["se"]) if isinstance(s.get("se"), list) else (1 if s.get("se") else 0) for s in slides)
    print(f"Wrote {out.relative_to(ROOT)}: {len(slides)} cuts, {se_total} SEs, irasutoya={ir_count}")


if __name__ == "__main__":
    main()
