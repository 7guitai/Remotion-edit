"""「私だけ夕飯聞く」（yuhan-kiku-chokotto-short）の小道具。

  .venv/bin/python scripts/props/make_yuhan_props.py

できるもの（public/story/）：
  musume_*.png   … 娘。いらすとや「いろいろな表情の電話をする会社員（女性）」yome_*（src）の髪を茶色、黒いスーツをベージュに塗り替え
                   （オーナーの声「いつも同じイラスト」＝黒いスーツの若い女性 dau_* と一目で別人に見せる）
  memo_kondate.png … 娘のメモ（父の毎晩の答え・赤字「野菜ゼロ」・「23時〜 作りおき」）
Gemini で作った絵（agy-ask の画像生成・人物なし・文字なし）：gen_box.png（段ボールのおかず）、gen_sakuoki.png（夜の台所）
"""
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
S = ROOT / "public" / "story"
LINE = "#5a4636"
HAND = str(ROOT / "public" / "fonts" / "YujiSyuku-Regular.ttf")


def comps(mask):
    H, W = mask.shape
    seen = np.zeros_like(mask)
    out = []
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        q, c = deque([(y0, x0)]), []
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            c.append((y, x))
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        out.append(c)
    return out


def recolor(src, dst):
    a = np.array(Image.open(S / src).convert("RGBA")).astype(np.float32)
    rgb = a[..., :3]
    lum = rgb.mean(axis=2)
    sat = rgb.max(axis=2) - rgb.min(axis=2)
    H, W = lum.shape
    dark = (lum < 120) & (sat < 40) & (a[..., 3] > 0)
    for c in comps(dark):
        if len(c) < H * W * 0.01:
            continue  # 目・口・ふち線
        ys, xs = map(np.array, zip(*c))
        cy = ys.mean() / H
        t = lum[ys, xs] / 120.0  # 0 暗い〜1 明るい（陰影を残す）
        if cy < 0.45:  # 髪 → 明るい茶色
            base, hi = np.array([120, 72, 40]), np.array([170, 112, 66])
        else:  # 黒いスーツ → ベージュのジャケット
            base, hi = np.array([168, 128, 86]), np.array([214, 178, 128])
        rgb[ys, xs] = base + (hi - base) * t[:, None]
    a[..., :3] = rgb
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(S / dst)


def memo():
    W, H = 1000, 1180
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, W - 20, H - 20], 18, fill="#fffdf4", outline=LINE, width=7)
    for y in range(190, H - 60, 150):
        d.line([(60, y + 95), (W - 60, y + 95)], fill="#a9c3df", width=3)
    d.line([(150, 40), (150, H - 40)], fill="#e6a0a0", width=3)
    f = ImageFont.truetype(HAND, 96)
    ink, red = "#2b3440", "#d23a2f"
    rows = ["1日 カップめん", "2日 菓子パン", "3日 カップめん"]
    for i, t in enumerate(rows):
        d.text((180, 190 + i * 150), t, font=f, fill=ink)
    d.text((180, 190 + 3 * 150), "野菜 ゼロ！", font=ImageFont.truetype(HAND, 110), fill=red)
    d.ellipse([150, 160 + 3 * 150, 720, 330 + 3 * 150], outline=red, width=8)
    d.text((180, 190 + 4 * 150 + 40), "肉じゃが 煮魚 送る", font=ImageFont.truetype(HAND, 84), fill=red)
    im.rotate(3, expand=True, resample=Image.BICUBIC).save(S / "memo_kondate.png")


def clock7():  # 19 時の掛け時計（娘の「残業前の 1 分」）。金曜の回の時計と同じ描き方
    import importlib.util
    spec = importlib.util.spec_from_file_location("kinyo", Path(__file__).with_name("make_kinyo_props.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.clock("clock_7.png", 7)


if __name__ == "__main__":
    clock7()
    for e in ("smile", "angry", "cry", "laugh"):
        recolor(f"src_yome_{e}.png", f"musume_{e}.png")
    memo()
    print("ok")
