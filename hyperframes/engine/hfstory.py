"""HyperFrames 用の 2ch 語りショート組み立てエンジン（ちょこっと日和）。

エピソードは Python で書く（eps/epXX.py）:
    E = Episode("ep01", band=("1行目", "2行目"), bgm=("file.mp3", "曲名", "作曲者", opentracks番号))
    E.cast("N", voice=3, color="#24346b")                       # 語り（画像なし）
    E.cast("hero", voice=3, color="#1f8a3b", img="kj")          # 画像は public/story/<img>_<expr>.png
    E.bg("eki", "mc_city_station_1.jpg")
    E.scene("eki", L=("hero", "shock"), R=("kuro", "angry"))    # 以後のカットの舞台
    E.say("N", "文。文。", fx="shake", slam="ガッ！", chip="高2の冬", card=("phone", "本文"))
    E.build()  → eps/<id>/index.html（声も作る）
"""
import hashlib, html as H, json, math, os, re, shutil, subprocess, urllib.parse, urllib.request, wave

HF = "/home/user/hf"
STORY = "/home/user/Remotion-edit/story-kit-v2/public/story"
SEDIR = "/home/user/Remotion-edit/story-kit-v2/public/se"
BGMDIR = "/home/user/Remotion-edit/story-kit-v2/public/bgm"
EXTRA = HF + "/engine/img"          # 追加で取った画像
VC = HF + "/vcache"
FPS = 30
VV = "http://127.0.0.1:50021"

# ---------- 声 ----------
def synth(text, spk, speed, pitch=0.0, inton=1.15):
    os.makedirs(VC, exist_ok=True)
    key = hashlib.md5(f"{text}|{spk}|{speed}|{pitch}|{inton}".encode()).hexdigest()[:16]
    p = f"{VC}/{key}.wav"
    if not os.path.exists(p):
        q = json.load(urllib.request.urlopen(urllib.request.Request(
            f"{VV}/audio_query?text={urllib.parse.quote(text)}&speaker={spk}", method="POST")))
        q.update(speedScale=speed, pitchScale=pitch, intonationScale=inton, prePhonemeLength=0.05, postPhonemeLength=0.08,
                 outputSamplingRate=48000)
        r = urllib.request.Request(f"{VV}/synthesis?speaker={spk}", data=json.dumps(q).encode(),
                                   headers={"Content-Type": "application/json"}, method="POST")
        open(p, "wb").write(urllib.request.urlopen(r).read())
    with wave.open(p) as w:
        return p, w.getnframes() / w.getframerate()

def kana(text, spk):
    q = json.load(urllib.request.urlopen(urllib.request.Request(
        f"{VV}/audio_query?text={urllib.parse.quote(text)}&speaker={spk}", method="POST")))
    return q["kana"]

# ---------- 文の分割と字幕 ----------
def split_voice(text, maxlen=26):
    parts = [p for p in re.findall(r"[^。！？!?]*[。！？!?」』]*", text) if p.strip()]
    out = []
    for p in parts:
        p = p.strip()
        while len(p) > maxlen:
            cands = [m.end() for m in re.finditer(r"[、，]", p) if 6 <= m.end() <= len(p) - 5]
            if not cands:
                break
            mid = len(p) / 2
            k = min(cands, key=lambda c: abs(c - mid))
            out.append(p[:k]); p = p[k:]
        out.append(p)
    # 短すぎる断片は前とつなぐ
    res = []
    for p in out:
        if res and len(re.sub(r"[、。！？…「」]", "", p)) <= 3 and len(res[-1]) + len(p) <= maxlen + 6:
            res[-1] += p
        else:
            res.append(p)
    return res

PART = set("はがをにでともへやねよかの")
def _kind(ch):
    if re.match(r"[\u30a0-\u30ffー]", ch): return "k"
    if re.match(r"[\u3040-\u309f]", ch): return "h"
    if re.match(r"[\u4e00-\u9fff々]", ch): return "c"
    if re.match(r"[0-9０-９a-zA-Z万千百]", ch): return "n"
    return "p"
def _cands(s):
    """各位置 k（s[:k] | s[k:]）の切れやすさ。大きいほど良い。0 は切らない"""
    sc = [0] * (len(s) + 1)
    for k in range(1, len(s)):
        a, b = s[k - 1], s[k]
        ka, kb = _kind(a), _kind(b)
        if b in "、。！？…ーっゃゅょッャュョ」）":
            continue
        if a in "、": sc[k] = 10
        elif a in "！？」…": sc[k] = 9
        elif ka == "h" and a in PART and kb in ("c", "k", "n", "p"): sc[k] = 8
        elif ka == "h" and kb in ("c", "k", "n"): sc[k] = 6
        elif ka == "h" and a in PART: sc[k] = 4
        elif ka in ("c", "k") and kb == "h": sc[k] = 0
        elif ka != kb and "p" not in (ka, kb): sc[k] = 2
    return sc
def wrap(cap, width=12):
    cap = cap.replace("。", "").replace("「", "").replace("」", "").replace("『", "「").replace("』", "」").strip()
    lines = []
    s = cap
    while len(s) > width:
        sc = _cands(s)
        best, bs = None, -1
        for k in range(2, width + 1):
            v = sc[k] * 10 + k + (0 if k >= width - 6 else -40)  # 良い切れ目を優先、同点なら長く
            if sc[k] > 0 and v > bs:
                best, bs = k, v
        if best is None:
            best = width
        lines.append(s[:best]); s = s[best:]
    if s:
        lines.append(s)
    lines = [l[:-1] if l.endswith("、") else l for l in lines]
    return lines

def pages(cap, width=12, maxlines=3):
    ls = [l for part in cap.split("\n") for l in wrap(part, width)]
    return [ls[i:i + maxlines] for i in range(0, len(ls), maxlines)]

# ---------- エピソード ----------
class Episode:
    def __init__(self, eid, band, bgm, title="", speed=1.3):
        self.id, self.band, self.bgm, self.title, self.speed = eid, band, bgm, title, speed
        self.casts, self.bgs, self.cuts, self.capfix = {}, {}, [], {}
        self.state = {"bg": None, "L": None, "R": None, "C": None}
        self.pending = {}

    def cast(self, key, voice, color, img=None, speed=None, pitch=0.0, inton=1.15, h=None, files=None, flip=False, name=None):
        self.casts[key] = dict(voice=voice, color=color, img=img, speed=speed or self.speed, pitch=pitch, inton=inton,
                               h=h, files=files or {}, flip=flip, name=name)

    def bg(self, key, file, pos="50% 50%", night=False, css=""):
        self.bgs[key] = (file, pos, ("filter:brightness(0.42) saturate(0.7) hue-rotate(-12deg);" if night else "") + css)

    def fix(self, **kw):  # 字幕だけ読みと違う表記にする  fix(じゅく="塾")
        self.capfix.update(kw)

    def scene(self, bg=None, L=None, R=None, C=None, keep=False):
        if bg: self.state["bg"] = bg
        if not keep:
            self.state["L"], self.state["R"], self.state["C"] = L, R, C
        else:
            for k, v in (("L", L), ("R", R), ("C", C)):
                if v is not None: self.state[k] = v
        return self

    def expr(self, key, e):
        for slot in "LRC":
            if self.state[slot] and self.state[slot][0] == key:
                self.state[slot] = (key, e)

    def say(self, spk, text, cap=None, hold=0.0, pre=0.0, **fx):
        segs = split_voice(text)
        caps = [cap] if cap and len(segs) == 1 else (split_voice(cap) if cap else segs)
        if len(caps) != len(segs):
            caps = segs
        for i, (sg, cp) in enumerate(zip(segs, caps)):
            f = fx if i == 0 else {k: v for k, v in fx.items() if k in ("dark", "sepia", "red", "lines")}
            if "e" in f:
                for k, e in f["e"].items():
                    self.expr(k, e)
            self.cuts.append(dict(spk=spk, text=sg, cap=cp, st=dict(self.state), fx=dict(f),
                                  hold=hold if i == len(segs) - 1 else 0.0, pre=pre if i == 0 else 0.0))
        return self

    # ---------- 組み立て ----------
    def build(self, cta_text="おもしろかったら\nチャンネル登録♪", cta_voice="おもしろかったら、チャンネル登録してね！", cta_spk="N", cta_img=None):
        out = f"{HF}/eps/{self.id}"
        A = out + "/assets"
        for d in ("img", "wv", "se", "fonts"):
            os.makedirs(f"{A}/{d}", exist_ok=True)
        for f in ("hyperframes.json", "package.json"):
            shutil.copy(f"{HF}/oso/{f}", out)
        json.dump({"id": self.id, "name": self.id, "createdAt": "2026-12-19T00:00:00Z"}, open(out + "/meta.json", "w"))
        shutil.copy(f"{HF}/oso/assets/fonts/NotoSansJP-900.ttf", A + "/fonts/")
        self.cuts.append(dict(spk=cta_spk, text=cta_voice, cap=cta_text, st=dict(self.state), fx={"cta": 1}, hold=0.9, pre=0.15))

        # 声
        T, DUR, VT, VD, wvs = [], [], [], [], []
        t = 0.0
        for i, c in enumerate(self.cuts):
            cs = self.casts[c["spk"]]
            p, d = synth(c["text"], cs["voice"], c["fx"].get("speed", cs["speed"]), cs["pitch"], cs["inton"])
            shutil.copy(p, f"{A}/wv/w{i:03d}.wav")
            pre = c["pre"] + (0.0 if i else 0.0)
            post = 0.12 + c["hold"]
            dd = math.ceil((pre + d + post) * FPS) / FPS
            T.append(round(t, 4)); DUR.append(round(dd, 4)); VT.append(round(t + pre, 4)); VD.append(round(d, 3)); t += dd
        END = round(t, 4)
        self.T, self.DUR, self.END = T, DUR, END

        # 画像
        def imgfile(cast, e):
            cs = self.casts[cast]
            if e in cs["files"]:
                return cs["files"][e]
            for cand in (f"{cs['img']}_{e}.png", f"{cs['img']}_smile.png", f"{cs['img']}_angry.png"):
                for d in (STORY, EXTRA):
                    if os.path.exists(f"{d}/{cand}"):
                        return cand
            raise SystemExit(f"no image {cast} {e}")
        def src(f):
            for d in (STORY, EXTRA):
                if os.path.exists(f"{d}/{f}"):
                    shutil.copy(f"{d}/{f}", f"{A}/img/{f}"); return f"assets/img/{f}"
            raise SystemExit("missing " + f)
        used = {}  # cast -> set(expr)
        for c in self.cuts:
            for slot in "LRC":
                a = c["st"][slot]
                if a: used.setdefault(a[0], set()).add(a[1])
        bgused = sorted({c["st"]["bg"] for c in self.cuts if c["st"]["bg"]})

        from PIL import Image
        def imgsize(f):
            for d in (STORY, EXTRA):
                if os.path.exists(f"{d}/{f}"):
                    return Image.open(f"{d}/{f}").size

        actors_html = []
        for k, es in used.items():
            imgs = []
            for e in sorted(es):
                f = imgfile(k, e)
                imgs.append(f'<img class="ex" data-e="{e}" id="x_{k}_{e}" src="{src(f)}">')
            actors_html.append(f'<div class="actor" id="a_{k}"><div class="bob">{"".join(imgs)}</div></div>')
        bg_html = "".join(f'<img class="bgi" id="bg_{k}" src="{src(self.bgs[k][0])}" style="object-position:{self.bgs[k][1]};{self.bgs[k][2]}">' for k in bgused)

        # 字幕
        caps = []
        for i, c in enumerate(self.cuts):
            cap = c["cap"]
            for a, b in self.capfix.items():
                cap = cap.replace(a, b)
            pg = pages(cap)
            col = self.casts[c["spk"]]["color"]
            n = sum(len("".join(p)) for p in pg) or 1
            t0 = T[i]
            for j, p in enumerate(pg):
                share = len("".join(p)) / n
                dur = DUR[i] * share if len(pg) > 1 else DUR[i]
                if j == len(pg) - 1:
                    dur = T[i] + DUR[i] - t0
                fs = min(100, int(1000 / max(len(l) for l in p)))
                inner = "<br>".join(H.escape(l) for l in p)
                caps.append(f'<div id="cap{i}_{j}" class="clip cap" data-start="{round(t0, 4)}" data-duration="{round(dur, 4)}" data-track-index="5">'
                            f'<div class="capin" style="--c:{col};font-size:{fs}px">{inner}</div></div>')
                t0 += dur

        # 効果音
        SE = []
        def se(f, t, v=0.5):
            p = f"{SEDIR}/{f}" if os.path.exists(f"{SEDIR}/{f}") else f"{HF}/oso/assets/se/{f}"
            if os.path.exists(p) and open(p, "rb").read(4)[:3] in (b"ID3", b"RIF") or (os.path.exists(p) and open(p, "rb").read(2) in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2")):
                SE.append((f, round(t, 3), v))
        se("text-impact3.mp3", 0.0, .5)
        prev = None
        for i, c in enumerate(self.cuts):
            fx = c["fx"]
            if fx.get("shake"): se("don-1.mp3", T[i], .45)
            if fx.get("ex"): se("surprise1.mp3", T[i], .5)
            if fx.get("q"): se("stupid3.mp3", T[i], .4)
            if fx.get("slam"): se("text-impact3.mp3", T[i] + .05, .5)
            if fx.get("card") or fx.get("prop"): se("kira2.mp3", T[i] + .05, .35)
            if fx.get("chip"): se("papa1.mp3", T[i], .35)
            if fx.get("flash"): se("shock1.mp3", T[i], .45)
            if fx.get("lines"): se("gogogogo1.mp3", T[i], .3) if not (prev and prev["fx"].get("lines")) else None
            if fx.get("gaan"): se("shock2.mp3", T[i], .5)
            if fx.get("chan"): se("chan-chan1.mp3", T[i] + .1, .45)
            if fx.get("good"): se("correct2.mp3", T[i], .45)
            if fx.get("heart"): se("heart2.mp3", T[i], .45)
            if fx.get("se"):
                for s in fx["se"] if isinstance(fx["se"], list) else [fx["se"]]:
                    se(s, T[i], .5)
            if prev and prev["st"]["bg"] != c["st"]["bg"]: se("papa1.mp3", T[i], .3)
            if fx.get("cta"): se("kira2.mp3", T[i] + .05, .4)
            prev = c
        for f, *_ in SE:
            for d in (SEDIR, f"{HF}/oso/assets/se"):
                if os.path.exists(f"{d}/{f}"):
                    shutil.copy(f"{d}/{f}", f"{A}/se/{f}"); break
        audio = "".join(f'<audio id="wv{i}" src="assets/wv/w{i:03d}.wav" data-start="{VT[i]}" data-duration="{VD[i]}" data-volume="1"></audio>' for i in range(len(self.cuts)))
        audio += "".join(f'<audio id="se{k}" src="assets/se/{f}" data-start="{a}" data-duration="1.2" data-volume="{v}"></audio>' for k, (f, a, v) in enumerate(SE))
        # BGM はループして長さを合わせる
        bf = self.bgm[0]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", f"{BGMDIR}/{bf}", "-t", str(END),
                        "-af", f"afade=t=out:st={max(0, END - 1.5)}:d=1.5", "-ar", "48000", f"{A}/bgm.mp3"], check=True)
        audio += f'<audio id="bgm" src="assets/bgm.mp3" data-start="0" data-duration="{END}" data-volume="0.11"></audio>'

        # 効果の HTML（カットごと）
        fxh = []
        for i, c in enumerate(self.cuts):
            fx = c["fx"]
            if fx.get("slam"):
                s = fx["slam"]; col = fx.get("slamc", "#c0392b")
                fs = min(170, int(980 / max(1, len(s))))
                extra = "top:1230px;" if (fx.get("prop") or fx.get("card")) else ""
                fxh.append(f'<div class="slam" id="slam{i}" style="font-size:{fs}px;-webkit-text-stroke-color:{col};{extra}">{H.escape(s)}</div>')
            if fx.get("chip"):
                fxh.append(f'<div class="chip" id="chip{i}">{H.escape(fx["chip"])}</div>')
            if fx.get("card"):
                kind, body = fx["card"]
                body = "<br>".join(H.escape(x) for x in body.split("\n"))
                fxh.append(f'<div class="card {kind}" id="card{i}"><div class="cb">{body}</div></div>')
            if fx.get("prop"):
                fxh.append(f'<img class="prop" id="prop{i}" src="{src(fx["prop"])}">')
            if fx.get("ex") or fx.get("q") or fx.get("anger") or fx.get("sweat") or fx.get("heart"):
                sym = "！？" if fx.get("ex") else "？" if fx.get("q") else "💢" if fx.get("anger") else "💦" if fx.get("sweat") else "💕"
                fxh.append(f'<div class="sym" id="sym{i}">{sym}</div>')

        # JS のカット情報
        JC = []
        for i, c in enumerate(self.cuts):
            st = c["st"]
            slots = {s: (st[s][0], st[s][1]) for s in "LRC" if st[s]}
            JC.append(dict(t=T[i], d=DUR[i], vt=VT[i], vd=VD[i], bg=st["bg"], slots=slots, spk=c["spk"],
                           fx={k: (v if isinstance(v, (int, float, str)) else 1) for k, v in c["fx"].items()}))
        hmap = {k: (v["h"] or 0) for k, v in self.casts.items()}
        flips = {k: v["flip"] for k, v in self.casts.items()}
        speaker_actor = {}  # 声の主→画像
        for k, v in self.casts.items():
            speaker_actor[k] = k if v["img"] or v["files"] else None
        b1, b2 = self.band
        f1 = min(84, int(1000 / max(1, len(b1)))); f2 = min(96, int(1000 / max(1, len(b2))))
        cta_img_html = f'<img class="who2" src="{src(cta_img)}">' if cta_img else ""
        css = CSS
        html = f'''<!doctype html>
<html lang="ja" data-resolution="portrait">
<head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{css}</style></head>
<body>
<div id="root" data-composition-id="{self.id}" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
 <div id="stage" class="clip" data-start="0" data-duration="{END}" data-track-index="0">
  <div id="shake"><div id="cam">{bg_html}{"".join(actors_html)}</div></div>
  <div id="sepia"></div><div id="dark"></div><div id="redt"></div>
  <div id="shu"></div>
  {"".join(fxh)}
  <div id="flash"></div>
 </div>
 <div id="cta" class="clip" data-start="{T[-1]}" data-duration="{DUR[-1]}" data-track-index="2">{cta_img_html}<div class="btn">🔔 チャンネル登録</div></div>
 <div id="band" class="clip" data-start="0" data-duration="{END}" data-track-index="4"><span class="b1" style="font-size:{f1}px">{H.escape(b1)}</span><span class="b2" style="font-size:{f2}px">{H.escape(b2)}</span></div>
 {"".join(caps)}
 {audio}
</div>
<script>
const C = {json.dumps(JC, ensure_ascii=False)}, END = {END};
const HMAP = {json.dumps(hmap)}, FLIP = {json.dumps(flips)}, SA = {json.dumps(speaker_actor)};
const BGS = {json.dumps(bgused)}, ACT = {json.dumps(list(used.keys()))};
{JS}
window.__timelines = window.__timelines || {{}};
window.__timelines["{self.id}"] = tl;
</script>
</body></html>'''
        open(out + "/index.html", "w").write(html)
        print(f"{self.id}: {len(self.cuts)} cuts, END {END:.2f}s")
        return END

CSS = """
@font-face { font-family:"NotoJP900"; src:url("assets/fonts/NotoSansJP-900.ttf"); font-weight:900; }
* { margin:0; padding:0; box-sizing:border-box; }
html,body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"NotoJP900"; }
.clip { position:absolute; inset:0; }
#shake { position:absolute; inset:0; }
#cam { position:absolute; left:0; top:0; width:1080px; height:1920px; transform-origin:540px 1250px; }
.bgi { position:absolute; left:-60px; top:240px; width:1200px; height:1740px; object-fit:cover; opacity:0; }
.actor { position:absolute; left:540px; top:1920px; width:2px; height:2px; opacity:0; z-index:2; }
.bob { position:absolute; left:0; bottom:0; transform-origin:50% 100%; }
.ex { position:absolute; bottom:0; opacity:0; transform:translateX(-50%); max-width:none; }
#sepia { position:absolute; inset:0; z-index:4; opacity:0; background:radial-gradient(circle, rgba(160,110,50,.25) 40%, rgba(60,30,0,.7) 100%); }
#dark { position:absolute; inset:0; z-index:4; opacity:0; background:radial-gradient(circle at 50% 65%, rgba(0,0,40,.15) 25%, rgba(0,0,30,.78) 100%); }
#redt { position:absolute; inset:0; z-index:4; opacity:0; background:radial-gradient(circle, rgba(255,60,40,.12) 30%, rgba(200,0,0,.5) 100%); }
#shu { position:absolute; left:-660px; top:-150px; width:2400px; height:2400px; border-radius:50%; opacity:0; z-index:4;
  background:repeating-conic-gradient(rgba(0,0,0,.8) 0 1.1deg, transparent 1.1deg 6.5deg); -webkit-mask:radial-gradient(circle, transparent 28%, #000 60%); mask:radial-gradient(circle, transparent 28%, #000 60%); }
#flash { position:absolute; inset:0; background:#fff; z-index:7; opacity:0; }
.slam { position:absolute; left:0; top:690px; width:1080px; text-align:center; white-space:nowrap; color:#ffe14d; -webkit-text-stroke:26px #c0392b; paint-order:stroke fill; opacity:0; z-index:6; }
.chip { position:absolute; left:40px; top:690px; padding:10px 34px; background:#ffe14d; border:8px solid #222; border-radius:18px; font-size:64px; color:#222; opacity:0; z-index:6; white-space:nowrap; transform-origin:0 50%; }
.card { position:absolute; left:150px; top:830px; width:780px; opacity:0; z-index:6; }
.card .cb { font-size:60px; line-height:1.35; color:#222; }
.card.phone { background:#222; border-radius:60px; padding:70px 34px 90px; box-shadow:0 20px 40px rgba(0,0,0,.4); }
.card.phone .cb { background:#e9f7e1; border-radius:28px; padding:34px 36px; min-height:300px; }
.card.paper { background:#fffdf3; border:6px solid #444; border-radius:10px; padding:46px 44px; box-shadow:0 18px 30px rgba(0,0,0,.35); transform:rotate(-2deg); }
.card.sign { background:#fff; border:14px solid #d6262f; border-radius:24px; padding:40px; text-align:center; }
.card.sign .cb { color:#d6262f; font-size:72px; }
.card.mail { background:#fff; border:6px solid #3a6ea5; border-radius:18px; padding:0 0 40px; overflow:hidden; box-shadow:0 18px 30px rgba(0,0,0,.35); }
.card.mail .cb { padding:36px 40px 0; }
.card.mail:before { content:"✉ メール"; display:block; background:#3a6ea5; color:#fff; font-size:50px; padding:14px 34px; }
.prop { position:absolute; left:330px; top:650px; width:420px; opacity:0; z-index:6; filter:drop-shadow(0 12px 18px rgba(0,0,0,.35)); }
.sym { position:absolute; left:700px; top:880px; font-size:170px; color:#ffe14d; -webkit-text-stroke:16px #c0392b; paint-order:stroke fill; opacity:0; z-index:6; }
#cta { z-index:8; background:linear-gradient(#ffe3ee,#ffc6da); }
#cta .who2 { position:absolute; left:290px; top:640px; width:500px; }
#cta .btn { position:absolute; left:140px; top:1380px; width:800px; padding:30px 0; text-align:center; background:#e0262f; color:#fff; font-size:76px; border-radius:30px; box-shadow:0 14px 0 #8f1218; white-space:nowrap; }
#band { z-index:9; bottom:auto; height:300px; background:#000; text-align:center; }
#band .b1 { display:block; padding-top:40px; color:#fff; -webkit-text-stroke:10px #c0392b; paint-order:stroke fill; line-height:1.25; white-space:nowrap; }
#band .b2 { display:block; color:#ffe14d; -webkit-text-stroke:10px #6b2a00; paint-order:stroke fill; line-height:1.25; white-space:nowrap; }
.cap { z-index:8; bottom:auto; height:680px; }
.capin { position:absolute; top:330px; left:30px; width:1020px; text-align:center; line-height:1.2; color:#fff; white-space:nowrap; -webkit-text-stroke:22px var(--c); paint-order:stroke fill; }
"""

JS = r"""
const tl = gsap.timeline({ paused: true });
const _ft = tl.fromTo.bind(tl);
tl.fromTo = (t, a, b, pos) => _ft(t, a, (pos > 0.001 ? Object.assign({ immediateRender: false }, b) : b), pos);
const POS = { L: [280, 940], R: [805, 940], C: [540, 1180] };
const cur = {};          // actor -> {slot, e}
let curBg = null, curFilter = "";
const camScales = [1.0, 1.06];
C.forEach((c, i) => {
  const t = c.t, fx = c.fx;
  // 背景
  if (c.bg !== curBg) {
    BGS.forEach(b => tl.set("#bg_" + b, { opacity: b === c.bg ? 1 : 0 }, t));
    curBg = c.bg;
  }
  // 役者
  const here = {};
  Object.entries(c.slots).forEach(([slot, [a, e]]) => { here[a] = [slot, e]; });
  ACT.forEach(a => {
    const was = cur[a];
    const now = here[a];
    if (!now) { if (was) tl.set("#a_" + a, { opacity: 0 }, t); delete cur[a]; return; }
    const [slot, e] = now;
    const [x, h0] = POS[slot];
    const h = HMAP[a] ? HMAP[a] * (slot === "C" ? 1.15 : 1) : h0;
    if (!was || was.slot !== slot) {
      const fromX = !was ? (slot === "R" ? x + 520 : slot === "L" ? x - 520 : x) : POS[was.slot][0];
      tl.set("#a_" + a, { opacity: 1 }, t);
      if (!was && i > 0 && !fx.noslide) tl.fromTo("#a_" + a, { x: fromX - 540 }, { x: x - 540, duration: 0.28, ease: "back.out(1.4)" }, t);
      else tl.set("#a_" + a, { x: x - 540 }, t);
      tl.set("#a_" + a + " .ex", { height: h }, t);
    }
    if (!was || was.e !== e || was.slot !== slot) {
      tl.set("#a_" + a + " .ex", { opacity: 0 }, t);
      tl.set("#x_" + a + "_" + e, { opacity: 1 }, t);
      if (was && was.e !== e) tl.fromTo("#a_" + a + " .bob", { scaleY: 0.92, scaleX: 1.05 }, { scaleY: 1, scaleX: 1, duration: 0.25, ease: "back.out(3)" }, t);
    }
    const fl = (FLIP[a] ? -1 : 1) * (slot === "L" ? 1 : slot === "R" ? -1 : 1) * (FLIP[a] ? 1 : 1);
    tl.set("#a_" + a + " .bob", { scaleX: 1 }, t);
    cur[a] = { slot, e };
  });
  // 小道具が出るカットは人物を少し縮めて顔を隠さない
  Object.keys(here).forEach(a => {
    if (fx.prop || fx.card) tl.fromTo("#a_" + a, { scale: 1 }, { scale: 0.74, duration: 0.25, ease: "power2.out" }, t);
    else tl.set("#a_" + a, { scale: 1 }, t);
  });
  // 話している人を跳ねさせる
  const sa = SA[c.spk];
  if (sa && here[sa]) {
    tl.fromTo("#a_" + sa + " .bob", { y: 0 }, { y: -26, duration: 0.11, yoyo: true, repeat: 1, ease: "power1.out" }, c.vt);
    const n = Math.max(0, Math.floor(c.vd / 0.5) - 1);
    if (n > 0) tl.fromTo("#a_" + sa + " .bob", { rotation: 0 }, { rotation: 1.6, duration: 0.25, yoyo: true, repeat: n, ease: "sine.inOut" }, c.vt + 0.22);
    tl.set("#a_" + sa + " .bob", { rotation: 0 }, c.t + c.d - 0.01);
    // 話していない人は少し暗く
    Object.keys(here).forEach(a => tl.set("#a_" + a, { filter: a === sa ? "brightness(1)" : "brightness(0.82)" }, t));
  } else {
    Object.keys(here).forEach(a => tl.set("#a_" + a, { filter: "brightness(1)" }, t));
  }
  // カメラ：カットごとにゆっくり寄る／引く。focus で話者に寄る
  let s0 = i % 2 ? 1.07 : 1.0, s1 = i % 2 ? 1.0 : 1.07, ox = 540;
  if (fx.zoom) { s0 = 1.12; s1 = 1.28; }
  if (sa && here[sa] && Object.keys(here).length > 1 && (fx.focus || i % 3 === 2)) { ox = POS[here[sa][0]][0]; s0 = 1.12; s1 = 1.2; }
  tl.set("#cam", { transformOrigin: ox + "px 1250px" }, t);
  tl.fromTo("#cam", { scale: s0 }, { scale: s1, duration: c.d, ease: "none" }, t);
  if (fx.punch) tl.fromTo("#cam", { scale: s0 * 1.18 }, { scale: s0, duration: 0.3, ease: "power3.out" }, t);
  // 画面効果
  const filt = fx.sepia ? "sepia(0.85) brightness(0.95)" : fx.mono ? "grayscale(1) brightness(0.8)" : "none";
  if (filt !== curFilter) { tl.set("#cam", { filter: filt }, t); curFilter = filt; }
  tl.set("#sepia", { opacity: fx.sepia ? 1 : 0 }, t);
  tl.set("#dark", { opacity: fx.dark ? 1 : 0 }, t);
  tl.set("#redt", { opacity: fx.red ? 1 : 0 }, t);
  if (fx.lines) { tl.set("#shu", { opacity: 1 }, t); tl.fromTo("#shu", { rotation: 0 }, { rotation: 12, duration: c.d, ease: "none" }, t); }
  else tl.set("#shu", { opacity: 0 }, t);
  if (fx.shake) tl.fromTo("#shake", { x: 0 }, { keyframes: { x: [-26, 22, -16, 12, -6, 0] }, duration: 0.42, ease: "none" }, t);
  if (fx.flash) tl.fromTo("#flash", { opacity: 0.95 }, { opacity: 0, duration: 0.35, ease: "power2.out" }, t);
  if (fx.slam) {
    tl.fromTo("#slam" + i, { opacity: 1, scale: 2.4, rotation: -8 }, { opacity: 1, scale: 1, rotation: -3, duration: 0.22, ease: "back.out(2)" }, t + 0.05);
    tl.set("#slam" + i, { opacity: 0 }, t + c.d);
  }
  if (fx.chip) {
    tl.fromTo("#chip" + i, { opacity: 1, scaleX: 0 }, { opacity: 1, scaleX: 1, duration: 0.25, ease: "back.out(2)" }, t);
    tl.set("#chip" + i, { opacity: 0 }, t + c.d);
  }
  if (fx.card) {
    tl.fromTo("#card" + i, { opacity: 1, y: 300, scale: 0.6 }, { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: "back.out(1.6)" }, t + 0.05);
    tl.set("#card" + i, { opacity: 0 }, t + c.d);
  }
  if (fx.prop) {
    tl.fromTo("#prop" + i, { opacity: 1, scale: 0, rotation: -20 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.3, ease: "back.out(2)" }, t + 0.05);
    tl.fromTo("#prop" + i, { y: 0 }, { y: -14, duration: 0.5, yoyo: true, repeat: Math.max(0, Math.floor((c.d - 0.4) / 0.5) - 1), ease: "sine.inOut" }, t + 0.4);
    tl.set("#prop" + i, { opacity: 0 }, t + c.d);
  }
  if (document.getElementById("sym" + i)) {
    let sx = 700;
    if (sa && here[sa]) sx = POS[here[sa][0]][0] + 120;
    else { const ks = Object.values(here); if (ks.length) sx = POS[ks[0][0]][0] + 120; }
    tl.set("#sym" + i, { x: Math.min(sx, 860) - 700 }, t);
    tl.fromTo("#sym" + i, { opacity: 1, scale: 0 }, { opacity: 1, scale: 1, duration: 0.2, ease: "back.out(3)" }, t + 0.05);
    tl.set("#sym" + i, { opacity: 0 }, t + c.d);
  }
  if (fx.jump && sa && here[sa]) tl.fromTo("#a_" + sa + " .bob", { y: 0 }, { y: -90, duration: 0.16, yoyo: true, repeat: 1, ease: "power2.out" }, t);
  if (fx.shrink && sa && here[sa]) tl.fromTo("#a_" + sa + " .bob", { scale: 1 }, { scale: 0.85, duration: 0.4, ease: "power2.out" }, t);
  if (fx.cta) {
    tl.fromTo("#cta .btn", { scale: 0 }, { scale: 1, duration: 0.25, ease: "back.out(2.5)" }, t + 0.15);
    tl.to("#cta .btn", { scale: 1.06, duration: 0.25, yoyo: true, repeat: Math.max(0, Math.floor((c.d - 0.45) / 0.25) - 1), ease: "sine.inOut" }, t + 0.4);
  }
});
"""
