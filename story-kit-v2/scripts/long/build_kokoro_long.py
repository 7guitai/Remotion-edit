"""横型ロング「寝る前に聞く 心に染みる話」を台本 md から作る（クラウド用・Remotion を使わない軽い版）。

  .venv/bin/python scripts/long/build_kokoro_long.py <台本.md> <id>

台本の書式（kokoro-matome-01.md）：
  ## 第一話　タイトル   … 話の区切り（## オープニング / ## エンディング も可）
  ナレ　地の文…         … 語り（冥鳴ひまり）。「。」ごとに 1 コマ
  先生「セリフ」         … 役のセリフ（STORIES の voices）
1 コマ＝背景＋人物 2 人（主人公が左、相手が右）＋下の字幕。声は VOICEVOX、BGM は 1 曲を通しで。
出力：out/long/<id>/<id>.mp4（1920x1080・30fps）と chapters.txt
"""
import json, re, subprocess, sys, urllib.parse, urllib.request, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ST = ROOT / "public" / "story"
FONT = str(ROOT / "public/fonts/NotoSansJP-900.ttf")
FONT7 = str(ROOT / "public/fonts/NotoSansJP-700.ttf")
W, H = 1920, 1080
NARR = {"speaker": 14, "speed": 1.0}
VV = "http://127.0.0.1:50021"

# 話ごとの配役：役名 → (声, 速さ, 高さ, 絵の頭, 主人公か)
STORIES = {
    "第一話": dict(title="一番最後の患者", hero="kaku_m", other="isha",
                 voices={"先生": (13, 0.95, 0, "isha"), "看護師": (16, 1.0, 0, "kango"), "僕": (12, 1.0, 0, "kaku_m")},
                 bgs=[("", "bg_shinsatsu.jpg"), ("張り紙", "bg_byoin_soto.jpg"), ("その夜、母", "bg_jutaku_yoru.jpg"), ("合格通知", "bg_shinsatsu.jpg")]),
    "第二話": dict(title="月曜九時の電話", hero="op", other="toku",
                 voices={"おじいさん": (42, 0.95, 0, "toku"), "僕": (11, 1.0, 0, "op"), "先輩": (53, 1.0, 0, None), "父": (53, 0.95, 0, None)},
                 bgs=[("", "bg_office.jpg"), ("その夜、僕は辞表", "bg_jutaku_yoru.jpg"), ("半年後", "bg_office.jpg")]),
    "第三話": dict(title="水曜の遠回り", hero="unten", other="kiku",
                 voices={"おばあさん": (16, 0.95, -0.04, "kiku"), "俺": (21, 1.0, 0, "unten"), "おじいさん": (42, 0.95, 0, "otto")},
                 bgs=[("", "bg_kawazoi.jpg"), ("その夜、座席", "bg_sakura_yoru.jpg"), ("病院の前で待って", "bg_byoin_soto.jpg"), ("翌週の水曜", "bg_sakura_namiki.jpg"), ("四月の水曜", "bg_kawazoi.jpg")]),
    "第四話": dict(title="僕だけ奥の席", hero="papa", other="master",
                 voices={"店長": (20, 1.0, 0, "master"), "僕": (52, 1.0, 0, "papa")},
                 bgs=[("", "bg_cafe_v.jpg")]),
    "第五話": dict(title="金曜は君だけ帰れ", hero="pc_w", other="kacho",
                 voices={"課長": (53, 0.95, 0, "kacho"), "私": (20, 1.0, 0, "pc_w"), "部長": (82, 0.95, 0, "kacho")},
                 bgs=[("", "scenes/bg/01.jpg"), ("泣きながら", "bg_city_rain.jpg"), ("取りに戻ると", "scenes/bg/14.jpg"), ("家に帰って", "bg_living.jpg"), ("月曜の朝", "scenes/bg/01.jpg"), ("発表の日", "scenes/bg/20.jpg"), ("週末のグラウンド", "bg_soccer.jpg")]),
}
EXPR = {  # 絵にある表情
    "isha": "cry laugh smile surprise think", "kango": "cry shock think", "kaku_m": "angry cry smile",
    "op": "angry cry laugh smile", "toku": "cry laugh smile", "unten": "angry cry laugh smile surprise",
    "kiku": "angry cry laugh smile", "otto": "smile", "papa": "angry cry laugh smile", "master": "cry laugh smile",
    "pc_w": "angry cry smile", "kacho": "angry cry laugh smile surprise think",
}
CRY = "すみません|ごめん|泣|ゼロ|せいだ|閉院|持つか|辞表|退職届|二度と|迷惑|出てくれん|失礼|ケンカ|戦力外|最後なんですか|もう、来ません"
ANGRY = "！|最悪|よそでやって|暇だと|じゃまな|ダメなんですか|甘やかす"
LAUGH = "笑|きれい|あったか|倍に|ついてきて|元気|すやすや|満開|知ってたよ|合格|全員定時|悪くない|いつもの席|おやすみ"


def expr(prefix, text, default="smile"):
    have = EXPR.get(prefix, "smile").split()
    for k, pat in (("cry", CRY), ("angry", ANGRY), ("laugh", LAUGH)):
        if re.search(pat, text):
            for cand in {"cry": ["cry"], "angry": ["angry", "surprise", "think"], "laugh": ["laugh", "smile"]}[k]:
                if cand in have:
                    return cand
    return default if default in have else have[0]


def parse(md):
    secs, cur = [], None
    for raw in Path(md).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        m = re.match(r"^## (.+)$", line)
        if m:
            name = m.group(1)
            key = re.split(r"[　 （]", name)[0]
            cur = dict(name=name, key=key, lines=[]); secs.append(cur); continue
        if not cur or not line or line.startswith(("#", "-", "※", "---")):
            continue
        m = re.match(r"^ナレ[　 ](.+)$", line)
        if m:
            cur["lines"].append(("ナレ", m.group(1))); continue
        m = re.match(r"^([^「　 ]{1,6})「(.+)」$", line)
        if m:
            cur["lines"].append((m.group(1), m.group(2))); continue
        if cur["lines"] and cur["lines"][-1][0] == "ナレ":  # 段落の続き
            cur["lines"].append(("ナレ", line))
    return secs


def split_sentences(t):
    parts = re.findall(r"[^。！？]+[。！？」]*", t)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if out and (p.startswith("」") or len(p) <= 2):
            out[-1] += p
        else:
            out.append(p)
    return out


def post(path, body=None, js=None):
    data = json.dumps(js).encode() if js is not None else body
    req = urllib.request.Request(VV + path, data=data, method="POST", headers={"Content-Type": "application/json"})
    return urllib.request.urlopen(req, timeout=120).read()


def speak(text, spk, speed, pitch, out):
    if out.exists():
        return
    say = re.sub(r"[「」『』…—―]", "", text).replace("……", "、")
    q = json.loads(post("/audio_query?" + urllib.parse.urlencode({"text": say, "speaker": spk})))
    q["speedScale"], q["pitchScale"] = speed, pitch
    q["prePhonemeLength"], q["postPhonemeLength"] = 0.1, 0.15
    q["volumeScale"] = 1.0
    out.write_bytes(post(f"/synthesis?speaker={spk}", js=q))


def wav_len(p):
    with wave.open(str(p)) as w:
        return w.getnframes() / w.getframerate()


BIG = {"papa": 1.9}  # ベビーカーごとの縦長の絵は大きくして下をはみ出させる
_cache = {}
def img(rel):
    if rel not in _cache:
        _cache[rel] = Image.open(ST / rel).convert("RGBA")
    return _cache[rel]


def cover(rel):
    im = img(rel).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x, y = (im.width - W) // 2, int((im.height - H) * 0.45)
    return im.crop((x, y, x + W, y + H))


def char(prefix, e, h):
    rel = f"hi/{prefix}_{e}.png"
    if not (ST / rel).exists():
        rel = f"hi/{prefix}_smile.png"
    im = img(rel)
    im = im.crop(im.getbbox())
    s = h / im.height
    return im.resize((int(im.width * s), h), Image.LANCZOS)


def wrap(t, n=24):
    t = t.strip()
    if len(t) <= n:
        return [t]
    # 「、」で切れるならそこで
    best = None
    for i, c in enumerate(t):
        if c in "、，" and 8 <= i + 1 <= n:
            best = i + 1
    k = best or n
    while k < len(t) and t[k] in "、。」！？…":
        k += 1
    rest = t[k:]
    return [t[:k]] + wrap(rest, n)


def frame(bgrel, left, right, speaking, title, sub, color):
    base = cover(bgrel).filter(ImageFilter.GaussianBlur(1.2))
    dark = Image.new("RGB", (W, H), (20, 16, 28))
    base = Image.blend(base, dark, 0.18).convert("RGBA")
    for side, c in (("L", left), ("R", right)):
        if not c:
            continue
        prefix, e = c
        h = 820 if speaking == side else 740
        h = int(h * BIG.get(prefix, 1.0))
        im = char(prefix, e, h)
        if speaking and speaking != side:
            im = Image.blend(Image.new("RGBA", im.size, (0, 0, 0, 0)), im, 0.88)
        x = 330 - im.width // 2 if side == "L" else 1590 - im.width // 2
        if side == "R" and prefix in ("isha", "kacho", "toku", "master", "kiku", "kango", "otto"):
            pass
        y = H - im.height + 40 if prefix not in BIG else 130
        base.alpha_composite(im, (max(0, min(W - im.width, x)), y))
    d = ImageDraw.Draw(base)
    # 左上の話のタイトル
    if title:
        f = ImageFont.truetype(FONT, 46)
        tw = d.textlength(title, font=f)
        d.rounded_rectangle((36, 30, 36 + tw + 56, 30 + 82), 18, fill=(255, 250, 240, 235))
        d.text((64, 42), title, font=f, fill=(90, 60, 40))
    # 下の字幕
    if sub:
        lines = wrap(sub)[:3]
        f = ImageFont.truetype(FONT, 62)
        lh = 84
        top = H - 40 - lh * len(lines) - 30
        band = Image.new("RGBA", (W, H - top + 10), (0, 0, 0, 0))
        bd = ImageDraw.Draw(band)
        bd.rounded_rectangle((200, 0, W - 200, H - top - 20), 28, fill=(10, 10, 20, 170))
        base.alpha_composite(band, (0, top - 10))
        for i, ln in enumerate(lines):
            tw = d.textlength(ln, font=f)
            d.text(((W - tw) / 2, top + 6 + i * lh), ln, font=f, fill=color, stroke_width=4, stroke_fill=(20, 20, 30))
    return base.convert("RGB")


def title_card(text, sub, bgrel):
    base = cover(bgrel).filter(ImageFilter.GaussianBlur(10))
    base = Image.blend(base, Image.new("RGB", (W, H), (25, 20, 35)), 0.45)
    d = ImageDraw.Draw(base)
    f1, f2 = ImageFont.truetype(FONT7, 64), ImageFont.truetype(FONT, 120)
    for t, f, y, c in ((text, f1, 380, (255, 225, 160)), (sub, f2, 480, (255, 255, 255))):
        tw = d.textlength(t, font=f)
        d.text(((W - tw) / 2, y), t, font=f, fill=c, stroke_width=5, stroke_fill=(30, 25, 40))
    return base


def main():
    md, eid = sys.argv[1], sys.argv[2]
    out = ROOT / "out" / "long" / eid
    (out / "voice").mkdir(parents=True, exist_ok=True)
    (out / "img").mkdir(exist_ok=True)
    clips = []  # (img, wav or None, seconds)
    chapters = []
    t = 0.0
    n = 0
    secs = parse(md)
    for sec in secs:
        cfg = next((v for v in STORIES.values() if v["title"] in sec["name"]), None)
        if cfg:
            num = sec["key"]
            chapters.append((t, f"{num}　{cfg['title']}"))
            n += 1; p = out / "img" / f"{n:04d}.jpg"
            title_card(num, cfg["title"], cfg["bgs"][0][1]).save(p, quality=92)
            w = out / "voice" / f"{n:04d}.wav"
            speak(f"{num}、{cfg['title']}。", NARR["speaker"], 0.95, 0, w)
            dur = wav_len(w) + 1.6
            clips.append((p, w, dur)); t += dur
        else:
            chapters.append((t, sec["name"].split("（")[0]))
            cfg = dict(title="", hero=None, other=("isha" if "オープニング" in sec["name"] else None), voices=dict(next(iter(STORIES.values()))["voices"]), bgs=[("", "bg_town_evening.jpg")])
        bg = cfg["bgs"][0][1]
        hero_e, other_e = "smile", "smile"
        other = cfg["other"]
        for role, text in sec["lines"]:
            for kw, b in cfg["bgs"][1:]:
                if kw and kw in text:
                    bg = b
            pieces = split_sentences(text) if role == "ナレ" else [text]
            for piece in pieces:
                if role == "ナレ":
                    spk, sp, pi, pre = NARR["speaker"], NARR["speed"], 0, None
                    hero_e = expr(cfg["hero"], piece, hero_e) if cfg["hero"] else hero_e
                    speaking, color = None, (255, 255, 255)
                else:
                    spk, sp, pi, pre = cfg["voices"].get(role, (13, 1.0, 0, None))
                    if pre == cfg["hero"]:
                        hero_e = expr(pre, piece, "smile"); speaking, color = "L", (255, 205, 225)
                    else:
                        if pre:
                            other = pre
                        other_e = expr(other, piece, "smile") if other else other_e
                        speaking, color = "R", (205, 240, 210)
                n += 1
                w = out / "voice" / f"{n:04d}.wav"
                speak(piece, spk, sp, pi, w)
                p = out / "img" / f"{n:04d}.jpg"
                L = (cfg["hero"], hero_e) if cfg["hero"] else None
                R = (other, other_e) if other else None
                sub = piece if role == "ナレ" else f"「{piece}」"
                frame(bg, L, R, speaking, cfg["title"], sub, color).save(p, quality=90)
                gap = 0.55 if role == "ナレ" else 0.45
                dur = wav_len(w) + gap
                clips.append((p, w, dur)); t += dur
        # 話のあとに少し間
        n += 1; p = out / "img" / f"{n:04d}.jpg"
        frame(bg, (cfg["hero"], hero_e) if cfg["hero"] else None, (other, other_e) if other else None, None, cfg["title"], "", (255, 255, 255)).save(p, quality=90)
        clips.append((p, None, 1.8)); t += 1.8
        print(sec["name"], round(t / 60, 1), "min", flush=True)
    # 映像：静止画を並べる
    with open(out / "frames.txt", "w") as f:
        for p, _, d in clips:
            f.write(f"file '{p}'\nduration {d:.3f}\n")
        f.write(f"file '{clips[-1][0]}'\n")
    # 声：無音を挟んでつなぐ
    sr = 24000
    import array
    pcm = array.array("h")
    for _, w, d in clips:
        total = int(d * sr)
        if w:
            with wave.open(str(w)) as wf:
                assert wf.getframerate() == sr
                a = array.array("h", wf.readframes(wf.getnframes()))
            a = a[:total]
            pcm.extend(a); pcm.extend([0] * (total - len(a)))
        else:
            pcm.extend([0] * total)
    with wave.open(str(out / "voice.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(pcm.tobytes())
    with open(out / "chapters.txt", "w") as f:
        for s, name in chapters:
            f.write(f"{int(s // 60)}:{int(s % 60):02d} {name}\n")
    print("total", round(t / 60, 2), "min", len(clips), "clips")


if __name__ == "__main__":
    main()
