"""パンチのあるサムネ（1080x1920）を out/<id>-thumb.jpg に作る。
  上：黒帯に金の大きな題 / 中：大きな字幕（話し手の色の太いフチ）/ 下：放射線の背景に顔のどアップ＋怒りマーク
  episode["thumb"] = {"char": "x_angry.png", "text": "1行目\n2行目", "cap": "pink", "bg": "red"|"blue"|"yellow", "mark": "anger"|"sweat"|"none"}
  .venv/bin/python scripts/make_thumb.py <id>
"""
import json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
STORY = ROOT / "public" / "story"
F9 = str(ROOT / "public" / "fonts" / "NotoSansJP-900.ttf")
CAP = {"red": "#e8121e", "blue": "#1a4fd6", "green": "#12872c", "orange": "#f07800", "navy": "#1d3aa6", "pink": "#e2307c", "black": "#222222"}
BG = {"red": ((255, 70, 60), (200, 0, 20)), "blue": ((90, 150, 255), (20, 50, 170)), "yellow": ((255, 230, 80), (250, 150, 0))}
W, H, BAND = 1080, 1920, 330


def burst(kind):
    a, b = BG.get(kind, BG["red"])
    im = Image.new("RGB", (W, H), b)
    d = ImageDraw.Draw(im)
    cx, cy, n = W / 2, 1250, 28
    for i in range(n):
        if i % 2:
            continue
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        d.polygon([(cx, cy), (cx + 3000 * math.cos(t0), cy + 3000 * math.sin(t0)), (cx + 3000 * math.cos(t1), cy + 3000 * math.sin(t1))], fill=a)
    return im


def gold_text(base, text, y, maxw=1020, maxsize=170):
    size = maxsize
    while True:
        f = ImageFont.truetype(F9, size)
        w = ImageDraw.Draw(base).textlength(text, font=f)
        if w <= maxw or size < 60:
            break
        size -= 4
    stroke = max(6, size // 9)
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).text((W / 2, y), text, font=f, fill=255, anchor="mm")
    sh = Image.new("L", base.size, 0)
    ImageDraw.Draw(sh).text((W / 2, y), text, font=f, fill=255, anchor="mm", stroke_width=stroke)
    glow = sh.filter(ImageFilter.GaussianBlur(14))
    base.paste(Image.new("RGB", base.size, (255, 190, 40)), (0, 0), glow.point(lambda v: v * 0.6))
    base.paste(Image.new("RGB", base.size, (58, 31, 0)), (0, 0), sh)
    grad = Image.new("RGB", base.size)
    gd = ImageDraw.Draw(grad)
    top, bot = y - size / 2, y + size / 2
    stops = [(0, (255, 251, 224)), (0.35, (255, 227, 106)), (0.62, (242, 183, 5)), (1, (201, 138, 0))]
    for yy in range(int(top) - 5, int(bot) + 6):
        t = min(1, max(0, (yy - top) / (bot - top)))
        for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
            if t0 <= t <= t1:
                k = (t - t0) / (t1 - t0)
                gd.line([(0, yy), (W, yy)], fill=tuple(int(c0[j] + (c1[j] - c0[j]) * k) for j in range(3)))
                break
    base.paste(grad, (0, 0), mask)


def caption(base, text, cap, top):
    lines = text.split("\n")
    longest = max(len(l) for l in lines)
    size = min(150, int(1000 / longest))
    f = ImageFont.truetype(F9, size)
    d = ImageDraw.Draw(base)
    for i, l in enumerate(lines):
        y = top + i * size * 1.15 + size / 2
        d.text((W / 2 + 6, y + 8), l, font=f, fill="#111", anchor="mm", stroke_width=size // 5, stroke_fill="#111")
        d.text((W / 2, y), l, font=f, fill="white", anchor="mm", stroke_width=size // 5, stroke_fill=CAP.get(cap, "#e8121e"))
    return top + len(lines) * size * 1.15


def anger(base, x, y, s):
    d = ImageDraw.Draw(base)
    for ang in (45, 135, 225, 315):
        r = math.radians(ang)
        px, py = x + s * 0.35 * math.cos(r), y + s * 0.35 * math.sin(r)
        q = math.radians(ang + 90)
        for k in (-1, 1):
            d.arc([px - s * 0.3 + k * s * 0.18 * math.cos(q), py - s * 0.3 + k * s * 0.18 * math.sin(q),
                   px + s * 0.3 + k * s * 0.18 * math.cos(q), py + s * 0.3 + k * s * 0.18 * math.sin(q)],
                  ang + 180 - 50, ang + 180 + 50, fill=(230, 20, 30), width=max(8, s // 9))


def main(eid):
    ep = json.loads((ROOT / "src" / "episodes" / f"{eid}.json").read_text())
    t = ep.get("thumb") or {}
    if not t:  # 既定：怒り・叫びの最初のカット
        s = next((s for s in ep["slides"] if s.get("fx") == "burstRed" and s.get("cap") == "pink"), None) \
            or next((s for s in ep["slides"] if s.get("fx") == "burstRed"), ep["slides"][0])
        ch = next((l["src"] for l in s["layers"] if l.get("char")), None)
        t = {"char": ch, "text": s["text"], "cap": s.get("cap", "red"), "bg": "red"}
    im = burst(t.get("bg", "red"))
    if t.get("image"):  # シーン画像をバンド下いっぱいに（focus で寄せる）
        sc = Image.open(STORY / t["image"]).convert("RGBA")
        fx, fy = t.get("focus", [0.5, 0.4])
        z = t.get("zoom", 1.0)
        hh = H - BAND
        s = max(W / sc.width, hh / sc.height) * z
        sc = sc.resize((int(sc.width * s), int(sc.height * s)), Image.LANCZOS)
        x0 = int(min(max(fx * sc.width - W / 2, 0), sc.width - W))
        y0 = int(min(max(fy * sc.height - hh / 2, 0), sc.height - hh))
        im.paste(sc.crop((x0, y0, x0 + W, y0 + hh)), (0, BAND))
        t = dict(t, char=None)
    src = (t["char"] or "").split("/")[-1]
    p = STORY / "hi" / src
    if not src:
        return finish(im, ep, t, eid)
    ch = Image.open(p if p.exists() else STORY / src).convert("RGBA")
    ch = ch.crop(ch.getbbox())
    # 顔のどアップ：字幕の下から画面の下までを、横幅 1250px の上半身で埋める
    lines = t["text"].split("\n")
    cap_bottom = BAND + 40 + len(lines) * min(150, int(1000 / max(len(l) for l in lines))) * 1.15
    top = int(cap_bottom - 30)
    scale = 1250 / ch.width
    keep = min(ch.height, int((H - top) / scale))
    ch = ch.crop((0, 0, ch.width, keep)).resize((1250, int(keep * scale)), Image.LANCZOS)
    edge = ch.split()[3].filter(ImageFilter.MaxFilter(25))
    white = Image.new("RGBA", ch.size, (255, 255, 255, 255))
    white.putalpha(edge)
    y0 = max(top, H - ch.height)
    im.paste(white, ((W - 1250) // 2, y0), white)
    im.paste(ch, ((W - 1250) // 2, y0), ch)
    if t.get("mark", "none") == "anger":
        anger(im, 900, y0 + 120, 300)
        anger(im, 150, y0 + 300, 200)
    finish(im, ep, t, eid)


def finish(im, ep, t, eid):
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, BAND], fill="black")
    if ep.get("seriesLabel"):
        f = ImageFont.truetype(F9, 44)
        tw = d.textlength(ep["seriesLabel"], font=f)
        d.rounded_rectangle([W / 2 - tw / 2 - 20, 52, W / 2 + tw / 2 + 20, 112], 10, fill="#c8102e")
        d.text((W / 2, 82), ep["seriesLabel"], font=f, fill="white", anchor="mm")
    gold_text(im, ep["storyTitle"][-1], 220)
    caption(im, t["text"], t.get("cap", "red"), BAND + 40)
    out = ROOT / "out" / f"{eid}-thumb.jpg"
    im.convert("RGB").save(out, quality=90)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1])
