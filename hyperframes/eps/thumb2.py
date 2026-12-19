"""thumb2.py: 構図の違うサムネを作る。 python3 thumb2.py <ep>  （設定は下の T）"""
import sys, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
STORY = "/home/user/Remotion-edit/story-kit-v2/public/story"
EXTRA = "/home/user/hf/engine/img"
F = "/home/user/hf/oso/assets/fonts/NotoSansJP-900.ttf"
W, H = 1080, 1920

def load(n):
    for d in (STORY, EXTRA):
        try:
            im = Image.open(f"{d}/{n}").convert("RGBA"); return im.crop(im.getbbox())
        except FileNotFoundError:
            pass
    raise SystemExit("missing " + n)

def fitw(im, w):
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)

def burst(c1, c2, cx=540, cy=960, n=36):
    im = Image.new("RGB", (W, H), c1); d = ImageDraw.Draw(im); R = 2600
    for i in range(n):
        if i % 2: continue
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2)
    return im

def text(base, s, xy, size, fill, outer, inner=(255, 255, 255), rot=0, anchor="mm", ow=26, iw=10):
    f = ImageFont.truetype(F, size)
    lay = Image.new("RGBA", (W * 2, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W, H // 2), s, font=f, fill=outer, stroke_width=ow, stroke_fill=outer, anchor="mm")
    d.text((W, H // 2), s, font=f, fill=fill, stroke_width=iw, stroke_fill=inner, anchor="mm")
    if rot: lay = lay.rotate(rot, resample=Image.BICUBIC, center=(W, H // 2))
    base.alpha_composite(lay, (int(xy[0] - W), int(xy[1] - H // 2)))

def fit_size(s, maxw, cap):
    return min(cap, int(maxw / max(1, len(s))))

def paste(base, im, x, y, shadow=True):
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(im.getchannel("A").point(lambda a: a * 0.45))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)), (x + 14, y + 18))
    base.alpha_composite(im, (x, y))

def outline(im, px=14, col=(255, 255, 255)):
    a = im.getchannel("A").filter(ImageFilter.MaxFilter(px * 2 + 1))
    o = Image.new("RGBA", im.size, col + (0,)); o.putalpha(a)
    o.alpha_composite(im); return o

def pad(im, p):
    o = Image.new("RGBA", (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); o.alpha_composite(im, (p, p)); return o

def cover(n, pos=0.5):
    im = load(n).convert("RGB"); s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1)); x = int((im.width - W) * pos)
    return im.crop((x, (im.height - H) // 2, x + W, (im.height - H) // 2 + H))

# ---- 構図 ----
def t_face(c):   # 顔のどアップ＋集中線＋斜めの大文字
    b = burst(*c["col"], cy=900).convert("RGBA")
    face = fitw(load(c["img"]), 1250)
    face = face.crop((0, 0, face.width, min(face.height, 1500)))
    paste(b, outline(pad(face, 20), 18), -105, 230)
    y = 1430
    for i, s in enumerate(c["lines"]):
        text(b, s, (540, y + i * 210), fit_size(s, 980, 190), c["fill"][i % 2], c["out"], rot=6)
    return b

def t_versus(c):  # 斜めに割って対決
    b = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(b)
    d.polygon([(0, 0), (W, 0), (W, 700), (0, 1250)], fill=c["col"][0]); d.polygon([(0, 1250), (W, 700), (W, H), (0, H)], fill=c["col"][1])
    for k in range(0, 40):
        d.line([(0, 1250 + k * 70 - 2800), (W, 700 + k * 70 - 2800)], fill=tuple(min(255, v + 25) for v in c["col"][0]), width=6)
    d = ImageDraw.Draw(b)
    zz = [(0, 1270), (300, 1100), (260, 1160), (620, 950), (580, 1010), (W, 760)]
    d.line(zz, fill=(255, 240, 60), width=34, joint="curve"); d.line(zz, fill=(255, 255, 255), width=14, joint="curve")
    L = fitw(load(c["L"]), 640); R = fitw(load(c["R"]), 640)
    paste(b, outline(pad(R, 16)), 440, 330); paste(b, outline(pad(L, 16)), -40, 1080)
    d = ImageDraw.Draw(b)
    d.polygon([(0, 110), (W, 60), (W, 330), (0, 380)], fill=(15, 15, 15))
    text(b, c["lines"][0], (540, 220), fit_size(c["lines"][0], 980, 170), (255, 255, 255), (200, 20, 30), rot=2)
    text(b, c["lines"][1], (700, 1730), fit_size(c["lines"][1], 700, 170), (255, 230, 0), (20, 20, 20), rot=-5)
    return b

def t_prop(c):   # 小道具をどーん、驚き顔は小さく
    b = Image.new("RGBA", (W, H), (18, 28, 70)); d = ImageDraw.Draw(b)
    random.seed(3)
    for _ in range(140):
        x = random.randint(0, W); d.line([(x, 0), (x, H)], fill=(255, 255, 255, 90), width=random.choice([2, 3, 5]))
    glow = Image.new("RGBA", (W, H)); ImageDraw.Draw(glow).ellipse([90, 520, 990, 1420], fill=(255, 240, 150, 200))
    b.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    p = fitw(load(c["prop"]), 820); paste(b, outline(pad(p, 16), 12), 130, 960 - p.height // 2)
    f = fitw(load(c["img"]), 520); paste(b, outline(pad(f, 16)), -40, H - f.height + 40)
    text(b, "？", (800, 1520), 360, (255, 255, 255), (30, 90, 200), rot=-12)
    d = ImageDraw.Draw(b); d.rectangle([0, 140, W, 520], fill=(255, 225, 40))
    for i, s in enumerate(c["lines"]):
        text(b, s, (540, 240 + i * 175), fit_size(s, 1000, 150), (20, 20, 20), (255, 255, 255), inner=(255, 255, 255), ow=14, iw=4)
    return b

def t_textheavy(c):  # 文字で押す＋人物は右下
    b = Image.new("RGBA", (W, H), c["col"][0]); d = ImageDraw.Draw(b)
    for k in range(-20, 40):
        d.polygon([(k * 90, 0), (k * 90 + 40, 0), (k * 90 + 40 - 700, H), (k * 90 - 700, H)], fill=c["col"][1])
    y = 170
    for i, s in enumerate(c["lines"]):
        sz = fit_size(s, 1000, 175)
        col = (230, 30, 40) if i == c.get("hl", 2) else (20, 20, 20)
        text(b, s, (540, y + sz // 2), sz, col, (255, 255, 255), inner=(255, 255, 255), ow=22, iw=6)
        y += sz + 40
    im = fitw(load(c["img"]), 560); paste(b, outline(pad(im, 16), 16, (20, 20, 20)), W - 540, H - im.height + 80)
    if c.get("img2"):
        im2 = fitw(load(c["img2"]), 380); paste(b, outline(pad(im2, 12)), 20, H - im2.height + 20)
    return b

def t_scene(c):  # 場所の写真＋人物＋赤丸
    b = cover(c["bg"], c.get("pos", 0.5)).convert("RGBA")
    b.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, 60)))
    if c.get("prop"):
        p = fitw(load(c["prop"]), 760); paste(b, p, 160, 860)
    L = fitw(load(c["L"]), 560); R = fitw(load(c["R"]), 560)
    paste(b, outline(pad(L, 14)), -40, H - L.height + 40); paste(b, outline(pad(R, 14)), 540, H - R.height + 40)
    d = ImageDraw.Draw(b)
    cx, cy = (c.get("circle") or (780, H - R.height // 2 - 40))
    d.ellipse([cx - 290, cy - 330, cx + 290, cy + 330], outline=(240, 20, 20), width=22)
    d.rounded_rectangle([40, 190, W - 40, 640], 40, fill=(255, 255, 255), outline=(20, 20, 20), width=10)
    for i, s in enumerate(c["lines"]):
        text(b, s, (540, 310 + i * 210), fit_size(s, 960, 170), (20, 20, 20) if i == 0 else (220, 30, 40), (255, 255, 255), ow=4, iw=2)
    return b

def t_aura(c):   # 黒紫オーラで怒り
    b = Image.new("RGBA", (W, H), (20, 6, 34)); d = ImageDraw.Draw(b)
    random.seed(5)
    for _ in range(26):
        x, y, r = random.randint(-100, W + 100), random.randint(300, H), random.randint(120, 320)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(90 + random.randint(0, 50), 20, 130 + random.randint(0, 60), 120))
    b = b.filter(ImageFilter.GaussianBlur(30)).convert("RGBA")
    im = fitw(load(c["img"]), 1000)
    aura = outline(pad(im, 60), 50, (170, 60, 255)).filter(ImageFilter.GaussianBlur(25))
    b.alpha_composite(aura, (40 - 60, H - im.height - 60 + 80))
    paste(b, outline(pad(im, 16), 14, (20, 20, 20)), 40, H - im.height + 80)
    d = ImageDraw.Draw(b)
    for k in range(9):   # 赤いギザギザ
        a = -2.4 + k * 0.18; r0, r1 = 470, 600; cx, cy = 540, H - im.height + 520
        d.line([(cx + r0 * math.cos(a), cy + r0 * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))], fill=(255, 40, 40), width=18)
    for i, s in enumerate(c["lines"]):
        text(b, s, (540, 300 + i * 200), fit_size(s, 1000, 175), (255, 255, 255) if i == 0 else (255, 120, 200), (60, 0, 90))
    return b

def t_phone(c):  # スマホ画面の中の人物＋外で驚く人
    b = burst((255, 214, 230), (255, 180, 210), cx=540, cy=1100).convert("RGBA"); d = ImageDraw.Draw(b)
    d.rounded_rectangle([170, 520, 910, 1720], 80, fill=(25, 25, 25))
    scr = Image.new("RGBA", (660, 1050), (230, 244, 255))
    o = fitw(load(c["img"]), 600); scr.alpha_composite(o, (30, 1050 - o.height if o.height < 1050 else 0))
    sd = ImageDraw.Draw(scr); sd.rectangle([0, 0, 660, 80], fill=(40, 170, 90))
    sd.text((330, 40), c.get("call", "ビデオ通話中"), font=ImageFont.truetype(F, 44), fill="white", anchor="mm")
    b.alpha_composite(scr, (210, 590))
    f = fitw(load(c["img2"]), 470); paste(b, outline(pad(f, 16)), W - 470, H - f.height + 30)
    for i, s in enumerate(c["lines"]):
        text(b, s, (540, 230 + i * 180), fit_size(s, 1000, 160), (255, 255, 255) if i == 0 else (255, 230, 0), (200, 20, 90), rot=-3)
    return b

T = {
    "01": dict(tpl=t_versus, L="kj_shock.png", R="hr_angry.png", col=[(30, 50, 120), (200, 30, 40)], lines=["逃がしません", "人違いです！！"]),
    "02": dict(tpl=t_prop, prop="e2_goshugi.png", img="hr_shock.png", lines=["記帳した瞬間", "腕を掴まれた"]),
    "03": dict(tpl=t_face, img="sr_shock.png", col=((255, 60, 40), (255, 190, 30)), lines=["30万円が", "消えた…！？"], fill=[(255, 255, 255), (255, 235, 0)], out=(160, 0, 0)),
    "04": dict(tpl=t_scene, bg="mc_condominium_1.jpg", pos=0.4, prop="e4_minivan.png", L="hr_angry.png", R="hh_laugh.png", lines=["昼間だけ", "勝手に駐車"]),
    "05": dict(tpl=t_textheavy, col=[(255, 214, 0), (255, 232, 90)], img="oj_tehe.png", img2="kj_shock.png", hl=2, lines=["トイレから", "戻ったら", "俺のサンド", "食われてた"]),
    "06": dict(tpl=t_aura, img="pcm_angry.png", lines=["それ俺の", "資料だろ"]),
    "07": dict(tpl=t_face, img="nn_angry.png", col=((40, 70, 170), (110, 160, 255)), lines=["還暦の宿を", "勝手にキャンセル"], fill=[(255, 255, 255), (255, 235, 0)], out=(10, 20, 80)),
    "08": dict(tpl=t_phone, img="oba_niyari.png" if False else "oba_tehe.png", img2="tz_shock.png", call="義母 ビデオ通話中", lines=["カメラの前で", "義母が自爆"]),
    "09": dict(tpl=t_versus, L="ms_angry.png", R="oj_laugh.png", col=[(110, 30, 140), (240, 150, 20)], lines=["それ私の提案書", "横取り課長"]),
}

if __name__ == "__main__":
    for ep in sys.argv[1:]:
        c = T[ep]; im = c["tpl"](c).convert("RGB")
        im.save(f"/home/user/hf/eps/ep{ep}_thumb.jpg", quality=90)
        im.resize((360, 640)).save(f"/tmp/th_{ep}.jpg")
        print(ep, "ok")
