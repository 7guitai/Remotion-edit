"""「写真に写らない父」（chichi-kage-story-short）の小道具を描く。

いらすとやの背景と人物（男の子・スーツの男性の表情シリーズ）を組み合わせて、
白いフチの写真にする。どの写真にも、撮っている人の影（カメラを構えた形）が右下（または左下）にのびている。

  python3 scripts/props/make_story_photos.py
出力：public/story/photo_*.png, album_open.png
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"

IW, IH = 900, 680  # 写真の中身
BORDER, BOTTOM = 34, 92


def cover(im: Image.Image, w: int, h: int, fx=0.5, fy=0.5) -> Image.Image:
    im = im.convert("RGB")
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = round((im.width - w) * fx)
    y = round((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def photographer(slim=False) -> Image.Image:
    """カメラを構えた人のシルエット（立った姿、500×1000、白＝影）"""
    m = Image.new("L", (500, 1000), 0)
    d = ImageDraw.Draw(m)
    k = 0.85 if slim else 1.0
    cx = 250
    # 胴と肩
    d.polygon([(cx - 140 * k, 520), (cx + 140 * k, 520), (cx + 120 * k, 1000), (cx - 120 * k, 1000)], fill=255)
    d.ellipse((cx - 150 * k, 450, cx + 150 * k, 590), fill=255)
    d.rectangle((cx - 34, 380, cx + 34, 480), fill=255)
    # 頭
    d.ellipse((cx - 82, 250, cx + 82, 420), fill=255)
    # 腕（ひじを横に張ってカメラを顔の前に）
    for sx in (-1, 1):
        pts = [(cx + sx * 120 * k, 520), (cx + sx * 245, 400), (cx + sx * 100, 330)]
        d.line(pts, fill=255, width=58, joint="curve")
        for p in pts:
            d.ellipse((p[0] - 29, p[1] - 29, p[0] + 29, p[1] + 29), fill=255)
        # 腕の内側も塗る（穴があくと形が読みにくい）
        d.polygon([pts[0], pts[1], pts[2], (cx, 330), (cx, 520)], fill=255)
    # カメラとレンズ
    d.rounded_rectangle((cx - 110, 285, cx + 110, 385), radius=18, fill=255)
    d.rounded_rectangle((cx - 42, 215, cx + 42, 300), radius=10, fill=255)
    return m


def persp_coeffs(src, dst):
    """dst（出力）の点 → src（入力）の点 の射影変換の係数（PIL の PERSPECTIVE 用）"""
    a = []
    b = []
    for (x, y), (u, v) in zip(dst, src):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b += [u, v]
    return np.linalg.solve(np.array(a, float), np.array(b, float)).tolist()


def cast_shadow(scene: Image.Image, side="right", slim=False, strength=0.5) -> Image.Image:
    """地面にのびた影：足もとは写真の下の外、頭とカメラは奥（上）に向かって細くなる"""
    w, h = scene.size
    sil = photographer(slim)
    if side == "right":
        bx = w * 0.78
        tx = w * 0.72
    else:
        bx = w * 0.22
        tx = w * 0.28
    # 下は広く（手前）、上は狭く（奥）
    # 上半身（頭・カメラ・ひじ〜胸）だけが写真に入る。足もとは写真の外
    bw, tw = w * 0.50, w * 0.46
    top, bot = h * 0.42, h * 1.12
    dst = [(tx - tw / 2, top), (tx + tw / 2, top), (bx + bw / 2, bot), (bx - bw / 2, bot)]
    src = [(0, 190), (500, 190), (500, 760), (0, 760)]
    mask = sil.transform((w, h), Image.PERSPECTIVE, persp_coeffs(src, dst), Image.BILINEAR)
    mask = mask.filter(ImageFilter.GaussianBlur(3))
    arr = np.asarray(scene).astype(float)
    mk = np.asarray(mask).astype(float)[..., None] / 255.0
    tint = np.array([40, 46, 70], float)
    out = arr * (1 - strength * mk) + tint * (strength * 0.35 * mk)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def make_photo(bg, person, *, pw=None, px=0.36, side="right", slim=False, strength=0.5, fx=0.5, fy=0.6, warm=0.0, flip=False):
    scene = cover(Image.open(S / bg), IW, IH, fx, fy)
    p = Image.open(S / person).convert("RGBA")
    if flip:
        p = p.transpose(Image.FLIP_LEFT_RIGHT)
    pw = pw or int(IW * 0.56)
    ph = round(p.height * pw / p.width)
    p = p.resize((pw, ph), Image.LANCZOS)
    scene.paste(p, (round(IW * px - pw / 2), IH - ph + 10), p)
    scene = cast_shadow(scene, side, slim, strength)
    if warm:
        # 古い写真っぽく少し黄ばませる
        arr = np.asarray(scene).astype(float)
        arr = arr * (1 - warm) + (arr * np.array([1.06, 0.98, 0.82])) * warm
        scene = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    card = Image.new("RGB", (IW + BORDER * 2, IH + BORDER + BOTTOM), (250, 248, 240))
    card.paste(scene, (BORDER, BORDER))
    return card


def with_drop(card: Image.Image, pad=30) -> Image.Image:
    out = Image.new("RGBA", (card.width + pad * 2, card.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).rectangle((pad + 6, pad + 12, pad + card.width + 6, pad + card.height + 12), fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    out.paste((0, 0, 0, 255), (0, 0), sh)
    out.paste(card, (pad, pad))
    return out


def main():
    photos = {
        # 運動会（校庭・笑顔）
        "photo_undoukai.png": make_photo("bg_koutei.jpg", "boy_laugh.png", warm=0.5, fy=0.75),
        # 「撮らないでよ！」（夕方の帰り道・怒った顔）
        "photo_angry.png": make_photo("bg_town_evening.jpg", "boy_angry.png", warm=0.5, px=0.34),
        # 誕生日（リビング・にっこり）
        "photo_birthday.png": make_photo("bg_living.jpg", "boy_smile.png", warm=0.5, strength=0.35),
        # 入学式（校庭・泣き顔）
        "photo_cry.png": make_photo("bg_koutei.jpg", "boy_cry.png", warm=0.5, fx=0.2, fy=0.75, px=0.32),
        # 最後に「僕」が撮った父の写真（夕方の町・笑った顔）。影は左下で少し細い
        "photo_father.png": make_photo("bg_town_evening.jpg", "dad_laugh.png", px=0.62, pw=int(IW * 0.5), side="left", slim=True),
    }
    for name, card in photos.items():
        with_drop(card).save(S / name)
        print(S / name)

    # 開いたアルバム（見開き）：左右のページに写真2枚ずつ
    W, H = 1000, 720
    al = Image.new("RGBA", (W + 60, H + 60), (0, 0, 0, 0))
    d = ImageDraw.Draw(al)
    sh = Image.new("L", al.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((36, 44, W + 36, H + 44), radius=26, fill=120)
    al.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle((24, 24, W + 24, H + 24), radius=24, fill=(122, 32, 38))
    for x0 in (44, W // 2 + 30):
        d.rectangle((x0, 44, x0 + W // 2 - 50, H + 4), fill=(246, 240, 226))
    # のど（真ん中）の影
    g = Image.new("L", al.size, 0)
    ImageDraw.Draw(g).rectangle((W // 2 + 4, 44, W // 2 + 44, H + 4), fill=90)
    al.paste((60, 30, 10, 255), (0, 0), g.filter(ImageFilter.GaussianBlur(10)))
    slots = [
        ("photo_undoukai.png", 268, 214, -4),
        ("photo_birthday.png", 282, 548, 3),
        ("photo_cry.png", 805, 214, 4),
        ("photo_angry.png", 790, 548, -3),
    ]
    for name, cx, cy, rot in slots:
        p = Image.open(S / name).convert("RGBA")
        p = p.resize((round(p.width * 0.38), round(p.height * 0.38)), Image.LANCZOS).rotate(rot, expand=True, resample=Image.BICUBIC)
        al.alpha_composite(p, (round(cx - p.width / 2), round(cy - p.height / 2)))
    al.save(S / "album_open.png")
    print(S / "album_open.png")


if __name__ == "__main__":
    main()
