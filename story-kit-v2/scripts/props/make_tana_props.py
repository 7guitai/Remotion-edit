"""「毎朝、私の棚だけ崩していく先輩」（chokotto v2 試作）の背景と小道具を描く。

  .venv/bin/python scripts/props/make_tana_props.py

できるもの（public/story/）：
  bg_super.jpg     … スーパーの売り場（いらすとや「商品棚」src_tana.png を並べ、床と壁を描く）
  bg_backyard.jpg  … バックヤード（コンクリの壁・棚・いらすとや「食べ物が入ったダンボール箱」src_foodbox.png）
  tokusetsu_full.png … クッキーの箱をピラミッドに積んだ特設台（手書きポップ「新商品」付き）
  tokusetsu_gap.png  … 真ん中の 2 箱を抜いた同じ台
  box_pair.png       … 抜いた 2 箱
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
LINE = (92, 62, 40)
W, H = 1080, 1710


def bg_super() -> None:
    im = Image.new("RGB", (W, H), "#f6efdc")
    d = ImageDraw.Draw(im)
    # 天井の照明
    d.rectangle([0, 0, W, 120], fill="#fbf8ef")
    for x in range(60, W, 260):
        d.rounded_rectangle([x, 40, x + 180, 62], 10, fill="#ffffff", outline="#d9d2c0", width=3)
    # 壁の帯
    d.rectangle([0, 120, W, 170], fill="#e94f3d")
    d.rectangle([0, 170, W, 182], fill="#c33a2c")
    # 棚を並べる
    tana = Image.open(S / "src_tana.png").convert("RGBA")
    th = 900
    tw = round(tana.width * th / tana.height)
    tana = tana.resize((tw, th), Image.LANCZOS)
    y = 230
    for i, x in enumerate(range(-tw // 3, W, tw - 6)):
        im.paste(tana, (x, y), tana)
    # 床（タイル）
    fy = y + th - 10
    d.rectangle([0, fy, W, H], fill="#dcd8cf")
    for k in range(0, 14):
        yy = fy + int((k / 13) ** 1.6 * (H - fy))
        d.line([0, yy, W, yy], fill="#c9c4b8", width=3)
    for k in range(-8, 9):
        d.line([W / 2 + k * 40, fy, W / 2 + k * 260, H], fill="#c9c4b8", width=3)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    im.save(S / "bg_super.jpg", quality=92)


def bg_backyard() -> None:
    im = Image.new("RGB", (W, H), "#c9ccce")
    d = ImageDraw.Draw(im)
    rnd = random.Random(3)
    for _ in range(900):  # コンクリのざらざら
        x, y = rnd.randrange(W), rnd.randrange(1200)
        d.ellipse([x, y, x + 4, y + 4], fill="#bcc0c2")
    for yy in range(0, 1200, 300):
        d.line([0, yy, W, yy], fill="#b3b7ba", width=4)
    # 金属の棚
    for x0 in (40, 600):
        d.rectangle([x0, 200, x0 + 440, 1180], outline="#7d858c", width=10)
        for yy in (480, 800):
            d.rectangle([x0, yy, x0 + 440, yy + 18], fill="#8f979e", outline="#6c737a", width=3)
    box = Image.open(S / "src_foodbox.png").convert("RGBA")
    bw = 300
    box = box.resize((bw, round(box.height * bw / box.width)), Image.LANCZOS)
    for x0, yy in [(60, 480), (300, 480), (620, 800), (760, 480), (90, 800)]:
        im.paste(box, (x0, yy - box.height + 8), box)
    d.rectangle([0, 1180, W, H], fill="#9aa1a5")
    d.line([0, 1180, W, 1180], fill="#7d858c", width=8)
    im = im.filter(ImageFilter.GaussianBlur(1.0))
    im.save(S / "bg_backyard.jpg", quality=92)


def cookie_box(w: int, h: int, color: str, dark: str) -> Image.Image:
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([4, 4, w + 4, h + 4], 10, fill=color, outline=LINE, width=4)
    d.rectangle([10, 10, w - 2, 22], fill=(255, 255, 255, 90))  # ハイライト
    d.rectangle([8, h - 14, w, h], fill=dark)  # 下の影
    # 窓（クッキーが見える）
    cx, cy, r = w // 2 + 4, h // 2 + 2, min(w, h) // 3
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="#fff6e4", outline=LINE, width=3)
    for dx, dy in [(-r // 3, -r // 4), (r // 4, r // 5)]:
        rr = r // 2
        d.ellipse([cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr], fill="#d79a52", outline=LINE, width=3)
        for k in range(3):
            px, py = cx + dx + (k - 1) * rr // 2, cy + dy + ((k % 2) * 2 - 1) * rr // 3
            d.ellipse([px - 4, py - 4, px + 4, py + 4], fill="#6b3d1e")
    return im


def tokusetsu(gap: bool) -> Image.Image:
    w, h = 900, 980
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 台（木の平台）
    d.rounded_rectangle([40, 700, w - 40, 950], 14, fill="#c98a4b", outline=LINE, width=5)
    d.rectangle([52, 712, w - 52, 730], fill="#dba56b")
    d.rectangle([40, 900, w - 40, 950], fill="#a86d36", outline=LINE, width=5)
    # 箱のピラミッド（下から 5・4・3）
    bw, bh = 150, 120
    colors = [("#f49ab4", "#d9708f"), ("#ffd25e", "#e0a92f")]
    rows = [5, 4, 3]
    # 奥の板（箱を抜くと見える）
    for r, n in enumerate(rows):
        y = 700 - (r + 1) * (bh - 4) - 10
        x0 = (w - n * (bw - 4)) // 2 - 14
        d.rectangle([x0, y, x0 + n * (bw - 4) + 28, 700], fill="#9c6434", outline=LINE, width=4)
    # ひな壇の段（上の 2 段は板の上に乗っている）
    for r, n in enumerate(rows):
        if r == 0:
            continue
        y = 700 - r * (bh - 4)
        x0 = (w - n * (bw - 4)) // 2 - 14
        x1 = x0 + n * (bw - 4) + 28
        d.rectangle([x0, y - 6, x1, y + 14], fill="#c98a4b", outline=LINE, width=4)
        d.rectangle([x0 + 20, y + 14, x0 + 34, 700], fill="#a86d36", outline=LINE, width=3)
        d.rectangle([x1 - 34, y + 14, x1 - 20, 700], fill="#a86d36", outline=LINE, width=3)
    for r, n in enumerate(rows):
        y = 700 - (r + 1) * (bh - 4) - (6 if r else 0)
        x0 = (w - n * (bw - 4)) // 2
        for i in range(n):
            if gap and r == 1 and i in (1, 2):
                continue
            c = colors[(i + r) % 2]
            b = cookie_box(bw, bh, *c)
            # 抜いた所の隣は少しずれる
            dx = (-6 if i == 0 else 6 if i == 3 else 0) if (gap and r == 1) else 0
            rot = (-4 if i == 0 else 4) if (gap and r == 1 and i in (0, 3)) else 0
            if rot:
                b = b.rotate(rot, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(b, (x0 + i * (bw - 4) + dx, y))
    # 手書きポップ
    pop = Image.new("RGBA", (330, 200), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pop)
    pd.rounded_rectangle([4, 4, 326, 196], 18, fill="#fffdf2", outline="#e2463a", width=8)
    font = ImageFont.truetype(str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf"), 92)
    pd.text((165, 100), "新商品", font=font, fill="#e2463a", anchor="mm")
    pop = pop.rotate(-6, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(pop, (w - pop.width - 10, 0))
    # ポップの棒
    d.line([w - 170, 190, w - 160, 360], fill=LINE, width=8)
    return im


if __name__ == "__main__":
    bg_super()
    bg_backyard()
    tokusetsu(False).save(S / "tokusetsu_full.png")
    tokusetsu(True).save(S / "tokusetsu_gap.png")
    # 抜いた 2 箱（先輩が持つ）
    pair = Image.new("RGBA", (330, 270), (0, 0, 0, 0))
    pair.alpha_composite(cookie_box(300, 120, "#ffd25e", "#e0a92f"), (10, 140))
    pair.alpha_composite(cookie_box(300, 120, "#f49ab4", "#d9708f").rotate(4, expand=True, resample=Image.BICUBIC), (6, 8))
    pair.save(S / "box_pair.png")
    print("ok")
