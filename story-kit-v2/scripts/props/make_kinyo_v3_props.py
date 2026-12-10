"""金曜は君だけ帰れ v3 の小道具：退職届、付箋「発表者 佐藤」、サッカー場の背景（いらすとやの soccer_stadium_src.png から）"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from make_kinyo_props import fusen, S, LINE  # noqa: E402

GOTH = str(S.parents[1] / "public" / "fonts" / "NotoSansJP-900.ttf") if False else str(S.parent / "fonts" / "NotoSansJP-900.ttf")


def taishoku():
    W, H = 520, 900
    im = Image.new("RGBA", (W + 40, H + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((20, 20, W + 20, H + 20), fill=(252, 252, 248), outline=LINE, width=8)
    f = ImageFont.truetype(GOTH, 130)
    for i, ch in enumerate("退職届"):
        d.text((W // 2 + 20, 230 + i * 190), ch, font=f, fill=(30, 30, 30), anchor="mm")
    im.save(S / "taishoku.png")


def bg_soccer():
    W, H = 1080, 1710
    bg = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(150 + 80 * t), int(205 + 30 * t), 255) if y < 900 else (110, 180, 70))
    st = Image.open(S / "soccer_stadium_src.png").convert("RGBA")
    st = st.resize((1500, int(1500 * st.height / st.width)), Image.LANCZOS)
    bg.paste(st, ((W - 1500) // 2, 380), st)
    bg.save(S / "bg_soccer.jpg", quality=92)


if __name__ == "__main__":
    taishoku()
    fusen("fusen_happyo.png", ["発表者", "佐藤"], "#ffe36a", "#c0392b", size=170)
    bg_soccer()
    print("ok")
