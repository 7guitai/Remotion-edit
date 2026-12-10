"""「僕だけ奥の席」（okuseki-chokotto-short）の小道具。

  .venv/bin/python scripts/props/make_okuseki_props.py

できるもの（public/story/）：
  yoyaku_omote.png … いらすとや「予約席のイラスト」（src_yoyaku.png）そのまま
  yoyaku_ura.png   … 予約席の札の裏（店長の手書き「ベビーカーの方 優先」「風の来ない席」）
Gemini で作った絵（agy-ask の画像生成・人物なし・文字なし）：gen_okuseki.png（奥の席とストーブ）、gen_madogiwa.png（風の当たる窓ぎわ）
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
LINE = "#5a4636"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")


def ura():
    W, H = 1000, 720
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(60, 120), (W - 60, 120), (W - 20, H - 60), (20, H - 60)], fill="#fbfaf3", outline=LINE)
    d.line([(60, 120), (W - 60, 120), (W - 20, H - 60), (20, H - 60), (60, 120)], fill=LINE, width=7)
    d.rectangle([20, H - 60, W - 20, H - 20], fill="#e6e1d3", outline=LINE, width=6)
    f = ImageFont.truetype(HAND, 118)
    d.text((W // 2, 240), "土曜 お昼", font=ImageFont.truetype(HAND, 100), fill="#2b3440", anchor="mm")
    d.text((W // 2, 390), "ベビーカーの方", font=f, fill="#2b3440", anchor="mm")
    d.text((W // 2, 550), "優先", font=ImageFont.truetype(HAND, 140), fill="#d23a2f", anchor="mm")
    im.save(S / "yoyaku_ura.png")


def cafe_v():  # 横長の喫茶店の背景を縦長に（上はぼかした拡大、下に机のある所をくっきり）
    from PIL import ImageFilter
    im = Image.open(S / "bg_cafe.jpg").convert("RGB")
    W, H = 1080, 1920
    bw = int(im.width * H / im.height)
    big = im.resize((bw, H)).crop(((bw - W) // 2, 0, (bw - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(18))
    big.paste(im.resize((2000, 1125)).crop((460, 0, 460 + W, 1125)), (0, H - 1125))
    big.save(S / "bg_cafe_v.jpg", quality=92)


def okuseki_top():  # 奥の席の上半分だけ（ストーブが映らない・真相の前に使う）
    from PIL import ImageDraw as D
    im = Image.open(S / "gen_okuseki.png")
    c = im.crop((0, 0, im.width, int(im.height * 0.56))).convert("RGBA")
    m = Image.new("L", c.size, 0)
    D.Draw(m).rounded_rectangle([0, 0, c.width - 1, c.height - 1], 40, fill=255)
    c.putalpha(m)
    c.save(S / "gen_okuseki_top.png")


if __name__ == "__main__":
    cafe_v()
    Image.open(S / "src_yoyaku.png").save(S / "yoyaku_omote.png")
    ura()
    okuseki_top()
    print("ok")
