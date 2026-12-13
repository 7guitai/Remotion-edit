"""「今日は出せません」（yakkyoku-chokotto-short）の背景と小道具。

  .venv/bin/python scripts/props/make_yakkyoku_props.py

  yk_bg.jpg      … 調剤薬局の店内（受付カウンター・薬の棚・待合のいす・時計）を PIL で描く
  yk_envelope.png… 処方せんの入った薬局の封筒
  yk_shohosen.png… 処方箋
  yk_fusen.png   … 処方箋の裏から落ちた付箋「病院に確認中／別の薬と重複？」
  yk_fusen_ura.png… 付箋の裏（先月・先々月の日付がびっしり）
いらすとや：yk_boy_kyunyu.png（吸入器のスペーサーを使う子供・男の子）、yk_techo.png（お薬手帳）
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_biyo_bg import LINE, S, W, H, clock, paste, room, shelf  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")
GOTH = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
PENCIL = "#3b3f46"
RED = "#d8251c"


def boxes(d, x0, y, x1):  # 薬の箱がならぶ棚
    d.rectangle([x0, y, x1, y + 20], fill=(200, 200, 205, 255), outline=LINE, width=4)
    cols = [(255, 255, 255, 255), (210, 232, 250, 255), (250, 222, 222, 255), (222, 245, 222, 255)]
    x, i = x0 + 12, 0
    while x < x1 - 70:
        w = 60 + (i * 23) % 30
        h = 80 + (i * 37) % 40
        d.rectangle([x, y - h, x + w, y], fill=cols[i % 4], outline=LINE, width=3)
        d.rectangle([x + 8, y - h + 14, x + w - 8, y - h + 26], fill=(120, 170, 220, 255) if i % 2 else (230, 120, 120, 255))
        x += w + 10
        i += 1


def bg():
    im, d = room(1380)
    d.rectangle([0, 0, W, H], fill=(244, 248, 250, 255))
    im, d = room(1380)
    clock(d, 870, 360, 100, 18, 40)
    for y in (620, 820, 1020):
        boxes(d, 60, y, 700)
    d.rectangle([40, 380, 720, 1040], outline=LINE, width=6)
    d.rectangle([0, 1160, W, 1220], fill=(240, 240, 236, 255), outline=LINE, width=6)  # カウンター
    d.rectangle([20, 1220, W - 20, 1700], fill=(120, 170, 200, 255), outline=LINE, width=6)
    for x in range(20, W - 20, 150):
        d.line([(x, 1230), (x, 1690)], fill=(100, 150, 182, 255), width=4)
    paste(im, "src_plant.png", 930, 700, 200)
    im.convert("RGB").save(S / "yk_bg.jpg", quality=92)


def envelope():
    w, h = 760, 1000
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, w - 20, h - 20], fill="#fdfdf8", outline=LINE, width=7)
    d.polygon([(20, 20), (w - 20, 20), (w // 2, 200)], fill="#eef0ea", outline=LINE)
    d.rectangle([90, 300, w - 90, 420], fill="#5aa0d0")
    d.text((w // 2, 360), "おくすり", font=ImageFont.truetype(GOTH, 86), fill="white", anchor="mm")
    d.text((w // 2, 560), "高田 様", font=ImageFont.truetype(HAND, 96), fill=PENCIL, anchor="mm")
    d.text((w // 2, 760), "ひだまり薬局", font=ImageFont.truetype(GOTH, 64), fill="#2b3440", anchor="mm")
    im.save(S / "yk_envelope.png")


def shohosen():  # 処方箋（薬が出なかったので封筒ではなくこれを持ち帰る）
    w, h = 720, 1000
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, w - 20, h - 20], fill="#fbfbf6", outline=LINE, width=6)
    d.text((w // 2, 110), "処 方 箋", font=ImageFont.truetype(GOTH, 84), fill="#2b3440", anchor="mm")
    d.line([(60, 190), (w - 60, 190)], fill="#7a8a96", width=4)
    d.text((80, 260), "高田 ゆうと 様  6歳", font=ImageFont.truetype(GOTH, 46), fill=PENCIL, anchor="lm")
    for i, t in enumerate(["吸入薬", "せき止め", "たん切り"]):
        y = 400 + i * 130
        d.rectangle([70, y - 45, w - 70, y + 45], outline="#9aa8b2", width=3)
        d.text((100, y), "Rp." + str(i + 1) + "  " + t, font=ImageFont.truetype(GOTH, 50), fill=PENCIL, anchor="lm")
    d.text((w // 2, 860), "よぞら夜間クリニック", font=ImageFont.truetype(GOTH, 48), fill="#2b3440", anchor="mm")
    im.save(S / "yk_shohosen.png")


def fusen(name, lines, color="#ffe36e"):
    w, h = 820, 760
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(30, 40), (w - 20, 20), (w - 40, h - 30), (20, h - 20)], fill=color, outline="#c9a92a")
    y = 120
    for text, size, col in lines:
        d.text((w // 2, y), text, font=ImageFont.truetype(HAND, size), fill=col, anchor="mm")
        y += int(size * 1.35)
    im.save(S / name)


if __name__ == "__main__":
    bg()
    envelope()
    shohosen()
    fusen("yk_fusen.png", [("病院に確認中", 96, PENCIL), ("別の薬と", 110, RED), ("重複？", 110, RED), ("小児科の薬と同じ成分", 62, PENCIL)])
    fusen("yk_fusen_ura.png", [("11/14 確認", 84, PENCIL), ("10/16 確認", 84, PENCIL), ("9/12 確認", 84, PENCIL),
                               ("8/15 確認", 84, PENCIL), ("毎回 直した", 92, RED)])
    print("ok")
