#!/usr/bin/env python3
"""サムネ「A 定番型」(2026-12-11 採用): 明るめの写真＋上に白「寝ながら聴く60分」＋下に黄色の安心ワード（太字・黒ふち）。
使い方: python3 scripts/make_thumb_a.py --script episodes/<id>.json  → out/<id>/<id>-thumbnail-a.jpg
エピソードJSONの thumbCatch（下の黄色文字, 12字前後）, thumbTop（省略時「寝ながら聴く60分」）, thumbnailPhoto を使う。"""
import argparse, json, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
ROOT = Path(__file__).resolve().parent.parent
FONT = ROOT / "assets/fonts/DelaGothicOne-Regular.ttf"
W, H = 1280, 720
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--script", required=True); a = ap.parse_args()
    ep = json.loads(Path(a.script).read_text(encoding="utf-8"))
    if not FONT.exists():
        FONT.write_bytes(urllib.request.urlopen("https://raw.githubusercontent.com/google/fonts/main/ofl/delagothicone/DelaGothicOne-Regular.ttf").read())
    im = Image.open(ROOT / "assets/photos" / f"{ep['thumbnailPhoto']}.jpg").convert("RGB")
    s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
    im = ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(1.35)).enhance(1.15).convert("RGBA")
    ov = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(ov); n = int(H * 0.3)
    for i in range(n):
        al = int(150 * (1 - i / n)); d.line([(0, i), (W, i)], fill=(10, 8, 20, al)); d.line([(0, H - 1 - i), (W, H - 1 - i)], fill=(10, 8, 20, al))
    im = Image.alpha_composite(im, ov); d = ImageDraw.Draw(im)
    def fit(t, size):
        while ImageFont.truetype(str(FONT), size).getlength(t) > W - 70: size -= 4
        return ImageFont.truetype(str(FONT), size)
    top = ep.get("thumbTop", "寝ながら聴く60分"); cat = ep["thumbCatch"]
    d.text((W // 2, 95), top, font=fit(top, 120), fill=(255, 255, 255), stroke_width=10, stroke_fill=(20, 16, 30), anchor="mm")
    d.text((W // 2, H - 95), cat, font=fit(cat, 124), fill=(255, 226, 74), stroke_width=11, stroke_fill=(20, 16, 30), anchor="mm")
    out = ROOT / "out" / ep["id"]; out.mkdir(parents=True, exist_ok=True)
    p = out / f"{ep['id']}-thumbnail-a.jpg"; im.convert("RGB").save(p, quality=92); print(p)
if __name__ == "__main__": main()
