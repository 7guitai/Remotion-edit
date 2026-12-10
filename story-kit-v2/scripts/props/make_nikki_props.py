"""「とくになしの日記」（tokuninashi-nikki-story-short）の小物を PIL で描く。

いらすとやの日記帳は英字（DIARY）入りなので、小学校のノート風の日記帳とページはコードで描く。
  public/story/nikki_cover.png  … 小学校の日記帳（表紙「にっき」）
  public/story/nikki_page.png   … 毎日「とくになし」＋先生の赤ペンの返事
  public/story/nikki_back.png   … 最後のページ：先生の赤い字でびっしり
  public/story/nikki_otona.png  … 大人になってからの日記帳（表紙・文字なし）
  public/story/nikki_ima.png    … 今の日記のページ「今日のいいこと」
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public" / "story"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
ROUND = str(ROOT / "public" / "fonts" / "MPLUSRounded1c-ExtraBold.ttf")

PENCIL = (78, 78, 86)
RED = (206, 34, 46)
INK = (34, 52, 104)


def font(path, size):
    return ImageFont.truetype(path, size)


def shadowed(im: Image.Image, pad=40, blur=16, alpha=90) -> Image.Image:
    """透明の余白と、やわらかい影を付ける"""
    W, H = im.size
    out = Image.new("RGBA", (W + pad * 2, H + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad + 8, pad + 14, pad + W + 8, pad + H + 14), 18, fill=(0, 0, 0, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(sh)
    out.alpha_composite(im, (pad, pad))
    return out


def hand_text(d: ImageDraw.ImageDraw, xy, text, size, color, seed, jitter=3, rot_img=None):
    """手書き風：1文字ずつ少しずらして書く"""
    rnd = random.Random(seed)
    f = font(HAND, size)
    x, y = xy
    for ch in text:
        if ch == " ":
            x += size * 0.45
            continue
        dy = rnd.uniform(-jitter, jitter)
        d.text((x + rnd.uniform(-jitter, jitter) * 0.5, y + dy), ch, font=f, fill=color)
        x += f.getlength(ch) + rnd.uniform(-1, 2)
    return x


def on_line(d, line_y, x, text, size, color, seed, jitter=2):
    """罫線の少し上に文字を置く（line_y＝罫線の y）"""
    return hand_text(d, (x, line_y - size * 1.12), text, size, color, seed, jitter)


def ruled_page(W, H, top=150, gap=96, color=(250, 248, 238)):
    im = Image.new("RGBA", (W, H), color + (255,))
    d = ImageDraw.Draw(im)
    for y in range(top, H - 40, gap):
        d.line((50, y, W - 50, y), fill=(150, 175, 205), width=3)
    # 左の余白線（赤）
    d.line((120, 40, 120, H - 40), fill=(232, 160, 160), width=3)
    return im, d


def cover():
    W, H = 700, 960
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W, H), 22, fill=(126, 190, 222))
    # 背の布テープ
    d.rounded_rectangle((0, 0, 70, H), 22, fill=(52, 104, 160))
    d.rectangle((40, 0, 70, H), fill=(52, 104, 160))
    # 下のほうの模様（小さな花）
    rnd = random.Random(4)
    for _ in range(14):
        cx, cy = rnd.randint(110, W - 40), rnd.randint(700, H - 40)
        for k in range(5):
            import math

            a = k * math.pi * 2 / 5
            d.ellipse((cx + 18 * math.cos(a) - 12, cy + 18 * math.sin(a) - 12, cx + 18 * math.cos(a) + 12, cy + 18 * math.sin(a) + 12), fill=(255, 255, 255))
        d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(255, 214, 92))
    # 名前シール
    d.rounded_rectangle((150, 130, W - 80, 560), 26, fill=(255, 253, 244), outline=(52, 104, 160), width=6)
    f = font(ROUND, 150)
    t = "にっき"
    d.text((150 + (W - 80 - 150 - f.getlength(t)) / 2, 190), t, font=f, fill=(52, 104, 160))
    f2 = font(ROUND, 56)
    t2 = "4年2組"
    d.text((150 + (W - 80 - 150 - f2.getlength(t2)) / 2, 430), t2, font=f2, fill=(80, 90, 100))
    # 角の使い込んだ感じ
    d.line((W - 30, 8, W - 6, 32), fill=(255, 255, 255, 120), width=4)
    shadowed(im).save(OUT / "nikki_cover.png")


def otona_cover():
    W, H = 700, 960
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, W, H), 22, fill=(150, 98, 64))
    d.rounded_rectangle((26, 26, W - 26, H - 26), 14, outline=(214, 170, 120), width=4)
    # しおりのひも
    d.rectangle((W - 170, H - 10, W - 150, H + 0), fill=(190, 40, 50))
    # ゴムバンド
    d.rectangle((W - 120, 0, W - 96, H), fill=(60, 40, 30))
    shadowed(im).save(OUT / "nikki_otona.png")


def page():
    W, H = 900, 1180
    im, d = ruled_page(W, H, top=130, gap=110)
    L = [130 + 110 * k for k in range(10)]
    on_line(d, L[0], 150, "4月12日（金）", 56, PENCIL, 1)
    on_line(d, L[1] + 6, 200, "とくになし", 100, PENCIL, 2, jitter=5)
    on_line(d, L[2], 170, "明日は なにが あるかな？", 54, RED, 3)
    on_line(d, L[4], 150, "4月15日（月）", 56, PENCIL, 4)
    on_line(d, L[5] + 6, 200, "とくになし", 100, PENCIL, 5, jitter=5)
    on_line(d, L[6], 170, "雨の音は すきですか？", 54, RED, 6)
    # 赤ペンの花丸
    import math

    cx, cy = 720, 960
    pts = []
    for k in range(361):
        a = math.radians(k)
        r = 70 + 12 * math.sin(a * 8)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.line(pts, fill=RED, width=6)
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), outline=RED, width=6)
    shadowed(im).save(OUT / "nikki_page.png")


def back():
    W, H = 900, 1180
    im, d = ruled_page(W, H, top=120, gap=96)
    lines = [
        ("4月12日", "教室の花に 水をあげていた"),
        ("5月20日", "給食の牛乳を 運んでいた"),
        ("6月3日", "転んだ子に ばんそうこう"),
        ("7月8日", "落とし物を とどけていた"),
        ("9月14日", "黒板を きれいにしていた"),
        ("10月2日", "一年生に 道を教えていた"),
        ("11月19日", "うさぎに 話しかけていた"),
        ("12月7日", "友だちの 話を聞いていた"),
        ("1月25日", "雪だるまを 作っていた"),
        ("2月16日", "ろうかの ごみを拾っていた"),
        ("3月4日", "ずっと 笑っていた"),
    ]
    for n, (day, txt) in enumerate(lines):
        ly = 120 + 96 * n
        on_line(d, ly, 140, day, 36, RED, 10 + n, jitter=1.2)
        on_line(d, ly, 320, txt, 42, RED, 40 + n, jitter=1.2)
    shadowed(im).save(OUT / "nikki_back.png")


def ima():
    W, H = 900, 1100
    im, d = ruled_page(W, H, color=(252, 250, 244))
    L = [150 + 96 * k for k in range(10)]
    on_line(d, L[0], 150, "11月11日", 54, INK, 70, jitter=1)
    on_line(d, L[1] + 10, 170, "今日のいいこと", 80, INK, 71, jitter=1.5)
    d.line((170, L[1] + 14, 740, L[1] + 14), fill=(240, 200, 80), width=10)
    on_line(d, L[3], 190, "駅で 道を聞かれて", 56, INK, 72, jitter=1)
    on_line(d, L[4], 190, "いっしょに 歩いた", 56, INK, 73, jitter=1)
    on_line(d, L[6], 190, "夕焼けが きれいだった", 56, INK, 74, jitter=1)
    shadowed(im).save(OUT / "nikki_ima.png")


if __name__ == "__main__":
    cover()
    otona_cover()
    page()
    back()
    ima()
    print("done")
