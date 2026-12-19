"""本番：「おそろい事件」HyperFrames 版（ちょこっと日和・長編）
主人公＝僕（ずんだもん、語りも）／彼女（めたん）／店員（つむぎ）／ひそひそおばさん（ひまり）／酔っぱらい（青山龍星）
python3 gen_oso.py → oso/index.html
"""
import json, math
from PIL import Image

D = json.load(open("/home/user/hf/oso/assets/wv/dur.json"))
NAV, MAN, WOM, TEN, OBA, OJI = "#24346b", "#1f8a3b", "#e0457b", "#e07a1f", "#7a3fa0", "#6b4a2b"
# (字幕, 色, 声の前の間, 声の後の間)
CUTS = [
    ("初デートで\n服がまるかぶり", NAV, 0.0, 0.3),          # 0 つかみ
    ("話は三日前に\nさかのぼる", NAV, 0.1, 0.35),          # 1 巻き戻し
    ("デートの服を\n探しに駅ビルへ", NAV, 0.0, 0.15),       # 2
    ("今年いちばん\n人気の色です！", TEN, 0.15, 0.15),      # 3
    ("試着してみたら\n悪くない", NAV, 0.0, 0.15),           # 4
    ("その場で\n即決した", NAV, 0.0, 0.25),                 # 5
    ("お似合い\nですよー！", TEN, 0.0, 0.55),               # 6 （奥に人影）
    ("そして\nデート当日", NAV, 0.0, 0.2),                  # 7
    ("おまたせー！", WOM, 0.75, 0.15),                      # 8
    ("…え？", MAN, 0.05, 0.25),                             # 9
    ("服が\n完全におそろい", NAV, 0.15, 0.4),               # 10
    ("あらやだ\nペアルックよ", OBA, 0.1, 0.15),             # 11
    ("おう兄ちゃん\n仲ええなあ！", OJI, 0.2, 0.15),          # 12
    ("顔から\n火が出そうだ", NAV, 0.0, 0.2),                # 13
    ("着替えてくる！", MAN, 0.0, 0.65),                     # 14
    ("さっきの店に\n駆け込んだ", NAV, 0.3, 0.15),           # 15
    ("あら\nさっきの…", TEN, 0.0, 0.2),                     # 16
    ("別の色を\nください！", MAN, 0.0, 0.15),               # 17
    ("では こちらの\nオレンジを", TEN, 0.0, 0.25),          # 18
    ("これでもう\nかぶらない！", MAN, 0.35, 0.15),          # 19
    ("…あれ？", MAN, 0.0, 0.75),                            # 20
    ("しかも\nまた同じ色！？", MAN, 0.1, 0.45),             # 21
    ("ひとまず\nカフェに入った", NAV, 0.1, 0.15),           # 22
    ("…ごめん\n実はね", WOM, 0.0, 0.3),                     # 23
    ("三日前 駅ビルで\nあなたを見かけたの", WOM, 0.0, 0.3),  # 24 回想
    ("同じ服を着たら\n喜ぶかなって", WOM, 0.0, 0.2),         # 25
    ("さっきも 店員\nさんに聞いちゃった", WOM, 0.0, 0.15),   # 26 回想
    ("彼氏さん オレンジ\nにされましたよ", TEN, 0.0, 0.3),    # 27 回想
    ("かぶったんじゃ\nなくて…", MAN, 0.0, 0.35),             # 28
    ("そろえたの", WOM, 0.0, 0.75),                          # 29
    ("顔から\nまた火が出た", NAV, 0.0, 0.25),                # 30
    ("今では 服は\n二人で買いに行く", NAV, 0.0, 0.15),       # 31
    ("本日も\nおそろいで？", TEN, 0.1, 0.55),                # 32
    ("ほっこりしたら\nチャンネル登録♪", WOM, 0.1, 0.6),       # 33
]
FPS = 30
T, DUR, VT = [], [], []
t = 0.0
for i, (txt, col, pre, post) in enumerate(CUTS):
    d = math.ceil((pre + D[i] + post) * FPS) / FPS
    T.append(round(t, 4)); DUR.append(round(d, 4)); VT.append(round(t + pre, 4)); t += d
END = round(t, 4)
for i, (txt, *_r) in enumerate(CUTS):
    for ln in txt.split("\n"):
        assert len(ln) <= 9, (i, ln)

IMG = "/home/user/hf/oso/assets/img/"
MAN_H, WOM_H = 980, 945
def variant(name, h):
    im = Image.open(IMG + name + ".png")
    k = h / (im.height - 300)
    bw = (im.width - 300) * k
    return round(im.width * k), round(150 * k + bw / 2)
MV = ["mg_base", "mg_think", "mg_laugh", "mg_surprise", "mg_shock", "mg_cry",
      "mo_smile", "mo_laugh", "mo_think", "mo_surprise", "mo_shock", "mo_cry"]
WV = ["wg_base", "wg_think", "wg_surprise", "wg_laugh", "wo_smile", "wo_think", "wo_idea", "wo_shock", "wo_laugh", "wo_cry"]
def vimgs(names, h):
    o = []
    for n in names:
        w, off = variant(n, h)
        o.append(f'<img id="{n}" class="v" src="assets/img/{n}.png" style="width:{w}px;left:{-off}px">')
    return "".join(o)
def single(name, h):
    im = Image.open(IMG + name + ".png"); w = round(im.width * h / im.height)
    return f'<img class="s" src="assets/img/{name}.png" style="width:{w}px;left:{-w // 2}px">'

caps = "".join(
    f'<div id="cap{i}" class="clip cap" data-start="{T[i]}" data-duration="{DUR[i]}" data-track-index="5">'
    f'<div class="capin" style="--c:{c}">' + "<br>".join("".join(f'<span class="ch">{ch}</span>' for ch in ln) for ln in txt.split("\n")) + '</div></div>'
    for i, (txt, c, _, _) in enumerate(CUTS))

audio = "".join(f'<audio id="wv{i}" src="assets/wv/w{i:02d}.wav" data-start="{VT[i]}" data-duration="{round(D[i], 3)}" data-volume="1"></audio>' for i in range(len(CUTS)))
steps, SE = [], []
def walk_steps(t0, dur, gap=0.26, vol=0.3):
    x = t0
    while x < t0 + dur - 0.05:
        steps.append((round(x, 3), vol)); x += gap
def se(f, t, v=0.5): SE.append((f, round(t, 3), v))
se("text-impact3.mp3", 0.0, .55)
se("tsukkomi-1.mp3", T[1], .45)
walk_steps(T[2], 0.9)
se("kira2.mp3", T[3] + 0.1, .4)
se("kira2.mp3", T[4] + 0.1, .4)
se("chan-chan1.mp3", T[5] + 0.1, .45)
walk_steps(T[7], 1.0)
walk_steps(T[8], 0.75)
se("heart2.mp3", VT[8], .4)
se("surprise1.mp3", T[9], .6)
se("text-impact3.mp3", T[10] + 0.12, .6)
se("shock1.mp3", T[11], .4)
se("don-1.mp3", T[13], .45)
walk_steps(VT[14] + D[14] - 0.1, 0.55, 0.12, 0.35)
walk_steps(T[15], 0.45, 0.12, 0.35)
se("surprise1.mp3", T[17], .45)
walk_steps(T[19], 0.85)
se("surprise1.mp3", T[20] + 0.45, .5)
se("text-impact3.mp3", T[21] + 0.08, .6)
se("shock1.mp3", T[23], .35)
se("papa1.mp3", T[24], .4)
se("papa1.mp3", T[26], .4)
se("heart2.mp3", T[29] + 0.05, .55)
se("don-1.mp3", T[30], .45)
walk_steps(T[31], 1.0)
se("tsukkomi-1.mp3", T[32] + 0.1, .5)
se("kira2.mp3", T[33] + 0.05, .4)
audio += "".join(f'<audio id="st{k}" src="assets/se/step.wav" data-start="{a}" data-duration="0.09" data-volume="{v}"></audio>' for k, (a, v) in enumerate(steps))
audio += "".join(f'<audio id="se{k}" src="assets/se/{f}" data-start="{a}" data-duration="1.0" data-volume="{v}"></audio>' for k, (f, a, v) in enumerate(SE))
audio += f'<audio id="bgm" src="assets/kakekko.mp3" data-start="0" data-duration="{END}" data-volume="0.12"></audio>'

def many(cls, n, html):
    return "".join(html(k) for k in range(n))
hearts = many("ht", 6, lambda k: f'<div class="ht" id="ht{k}">♥</div>')
eyes = "".join(f'<div class="eye" id="ey{k}" style="left:{x}px;top:{y}px">👀</div>' for k, (x, y) in enumerate([(820, 700), (40, 1120), (860, 1150)]))
fires = many("fi", 3, lambda k: f'<div class="fire" id="fi{k}">🔥</div>')
conf = "".join(f'<div class="cf" id="cf{k}" style="left:{60 + (k * 137) % 940}px;background:{["#ff5a7a","#ffd23f","#3fc1ff","#7be36b","#ff9f43"][k % 5]}"></div>' for k in range(20))
spd = many("spd", 8, lambda k: f'<div class="spd" id="sp{k}" style="top:{1000 + k * 70}px"></div>')
hiso = "".join(f'<div class="hiso" id="hs{k}" style="left:{x}px;top:{y}px">ヒソ</div>' for k, (x, y) in enumerate([(430, 1300), (520, 1220)]))

BGS = {"eki": ("ag_ekimae.png", "50% 70%"), "mall": ("mc_mall_1.jpg", "35% 50%"), "cafe": ("mc_cafe_1.jpg", "40% 50%")}
bgimgs = "".join(f'<img id="bg_{k}" class="bgi" src="assets/img/{f}" style="object-position:{p}">' for k, (f, p) in BGS.items())

html = f'''<!doctype html>
<html lang="ja" data-resolution="portrait">
<head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face {{ font-family:"NotoJP900"; src:url("assets/fonts/NotoSansJP-900.ttf"); font-weight:900; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html,body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"NotoJP900"; }}
.clip {{ position:absolute; inset:0; }}
#cam {{ position:absolute; left:-300px; top:-100px; width:1800px; height:2400px; transform-origin:0 0; }}
.bgi {{ position:absolute; inset:0; width:1800px; height:2400px; object-fit:cover; opacity:0; }}
.actor {{ position:absolute; left:900px; top:2260px; width:2px; height:2px; z-index:2; }}
.flip, .bob {{ position:absolute; left:0; bottom:0; transform-origin:0 100%; }}
.v, .s {{ position:absolute; bottom:0; }}
.v {{ opacity:0; }}
.shadow {{ position:absolute; left:-170px; bottom:-18px; width:340px; height:44px; border-radius:50%; background:rgba(0,0,0,.28); }}
#ten, #yop {{ z-index:1; }}
#sil {{ z-index:1; }}
#sil .v {{ filter:brightness(0.08); opacity:1; }}
#blush {{ position:absolute; z-index:3; opacity:0; }}
#blush i {{ position:absolute; width:90px; height:46px; border-radius:50%; background:rgba(255,70,90,.55); }}
.ht {{ position:absolute; font-size:120px; color:#ff4f7d; -webkit-text-stroke:8px #fff; paint-order:stroke fill; opacity:0; z-index:6; }}
.eye {{ position:absolute; font-size:150px; opacity:0; z-index:6; }}
.fire {{ position:absolute; font-size:150px; opacity:0; z-index:6; }}
.hiso {{ position:absolute; font-size:84px; color:#fff; -webkit-text-stroke:12px #7a3fa0; paint-order:stroke fill; opacity:0; z-index:7; }}
#hikku {{ position:absolute; left:760px; top:1100px; font-size:90px; color:#fff; -webkit-text-stroke:12px #6b4a2b; paint-order:stroke fill; opacity:0; z-index:7; }}
#uwasa {{ position:absolute; left:-40px; bottom:0; width:620px; opacity:0; z-index:6; }}
#yopov {{ position:absolute; right:-80px; bottom:0; width:620px; opacity:0; z-index:6; }}
.spd {{ position:absolute; left:0; width:1080px; height:12px; background:rgba(255,255,255,.85); border-radius:6px; opacity:0; z-index:5; }}
.word {{ position:absolute; font-size:180px; color:#fff; -webkit-text-stroke:16px #24346b; paint-order:stroke fill; opacity:0; z-index:6; white-space:nowrap; }}
#bubble {{ position:absolute; left:560px; top:820px; padding:22px 40px; background:#fff; border:10px solid #e0457b; border-radius:60px; font-size:80px; color:#e0457b; opacity:0; z-index:6; white-space:nowrap; }}
#bubble:after {{ content:""; position:absolute; left:80px; bottom:-56px; border:28px solid transparent; border-top:40px solid #e0457b; }}
.pill {{ position:absolute; padding:12px 34px; border-radius:50px; border:9px solid #222; font-size:72px; color:#222; opacity:0; z-index:6; white-space:nowrap; background:#fff; }}
.pill i {{ display:inline-block; width:62px; height:62px; border-radius:50%; border:6px solid #222; vertical-align:-8px; margin-left:10px; }}
.spk {{ position:absolute; font-size:110px; opacity:0; z-index:6; }}
#sweat {{ position:absolute; left:640px; top:900px; width:70px; height:110px; background:#8fd3ff; border:7px solid #1d5ea8; border-radius:50% 50% 50% 50%/60% 60% 40% 40%; opacity:0; z-index:6; }}
#shu {{ position:absolute; left:-660px; top:-300px; width:2400px; height:2400px; border-radius:50%; opacity:0; z-index:4;
  background:repeating-conic-gradient(rgba(0,0,0,.85) 0 1.2deg, transparent 1.2deg 7deg); -webkit-mask:radial-gradient(circle, transparent 30%, #000 58%); mask:radial-gradient(circle, transparent 30%, #000 58%); }}
.slam {{ position:absolute; left:0; top:1400px; width:1080px; text-align:center; font-size:124px; white-space:nowrap; color:#ffe14d; -webkit-text-stroke:24px #c0392b; paint-order:stroke fill; opacity:0; z-index:6; }}
.tag {{ position:absolute; padding:10px 26px; background:#ffe14d; border:8px solid #222; border-radius:20px; font-size:62px; color:#222; opacity:0; z-index:6; white-space:nowrap; }}
#rew {{ position:absolute; inset:0; z-index:6; opacity:0; background:repeating-linear-gradient(0deg, rgba(255,255,255,.10) 0 6px, transparent 6px 14px); }}
#rew b {{ position:absolute; right:150px; top:760px; font-size:120px; color:#fff; -webkit-text-stroke:10px #000; paint-order:stroke fill; }}
#days {{ position:absolute; left:240px; top:1200px; width:600px; text-align:center; font-size:150px; color:#fff; background:#24346b; border:12px solid #fff; border-radius:30px; opacity:0; z-index:7; }}
#sepia {{ position:absolute; inset:0; z-index:5; opacity:0; background:radial-gradient(circle, rgba(160,110,50,.25) 40%, rgba(60,30,0,.75) 100%); mix-blend-mode:multiply; }}
#kaiso {{ position:absolute; left:60px; top:700px; padding:8px 30px; font-size:66px; color:#fff; background:rgba(60,30,0,.75); border-radius:16px; opacity:0; z-index:7; }}
#dark {{ position:absolute; inset:0; z-index:4; opacity:0; background:radial-gradient(circle, transparent 35%, rgba(0,0,30,.7) 100%); }}
#redt {{ position:absolute; inset:0; z-index:4; opacity:0; background:rgba(255,60,40,.25); }}
#pinkf {{ position:absolute; inset:0; z-index:5; opacity:0; background:radial-gradient(circle, rgba(255,255,255,.0) 20%, rgba(255,120,170,.55) 100%); }}
#wipe {{ position:absolute; left:540px; top:960px; width:10px; height:10px; margin:-5px; border-radius:50%; background:#fff; z-index:7; opacity:0; }}
#flash {{ position:absolute; inset:0; background:#fff; z-index:7; opacity:0; }}
.cf {{ position:absolute; top:-80px; width:34px; height:56px; border-radius:6px; z-index:6; }}
#cta {{ z-index:8; background:linear-gradient(#ffe3ee,#ffc6da); }}
#cta .who2 {{ position:absolute; left:220px; top:560px; width:640px; }}
#cta .btn {{ position:absolute; left:140px; top:1350px; width:800px; padding:30px 0; text-align:center; background:#e0262f; color:#fff; font-size:76px; border-radius:30px; box-shadow:0 14px 0 #8f1218; white-space:nowrap; }}
#band {{ z-index:9; bottom:auto; height:300px; background:#000; text-align:center; }}
#band .s1 {{ display:block; padding-top:46px; font-size:66px; color:#ff9f43; -webkit-text-stroke:10px #3a1a00; paint-order:stroke fill; }}
#band .s2 {{ display:block; font-size:104px; background:linear-gradient(#fff6c0,#f5c542 45%,#c8860f); -webkit-background-clip:text; background-clip:text; color:transparent; }}
.cap {{ z-index:8; bottom:auto; height:640px; }}
.capin {{ position:absolute; top:330px; left:40px; width:860px; text-align:center; font-size:92px; line-height:1.2; color:#fff; white-space:nowrap; -webkit-text-stroke:22px var(--c); paint-order:stroke fill; }}
.ch {{ display:inline-block; }}
</style></head>
<body>
<div id="root" data-composition-id="oso" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
 <div id="stage" class="clip" data-start="0" data-duration="{END}" data-track-index="0">
  <div id="cam">
   {bgimgs}
   <div id="ten" class="actor"><div class="flip"><div class="bob">{single("tenin", 930)}</div></div></div>
   <div id="sil" class="actor"><div class="flip"><div class="bob">{vimgs(["wg_think"], WOM_H).replace('id="wg_think" class="v"', 'id="sil_v" class="v sv"')}</div></div></div>
   <div id="man" class="actor"><div class="shadow"></div><div class="flip"><div class="bob">{vimgs(MV, MAN_H)}</div></div></div>
   <div id="wom" class="actor"><div class="shadow"></div><div class="flip"><div class="bob">{vimgs(WV, WOM_H)}</div></div></div>
   <div id="sweat"></div>
  </div>
  <div id="sepia"></div><div id="dark"></div><div id="redt"></div><div id="pinkf"></div>
  <div id="shu"></div>
  <div class="slam" id="slam0">まるかぶり！？</div>
  <div class="slam" id="slam1">おそろい！？</div>
  <div class="slam" id="slam2">またおそろい！？</div>
  <div class="tag" id="tg1" style="left:40px;top:1330px">緑のニット</div>
  <div class="tag" id="tg2" style="left:640px;top:1330px">緑のニット</div>
  <div class="tag" id="tg3" style="left:70px;top:1330px">オレンジ</div>
  <div class="tag" id="tg4" style="left:680px;top:1330px">オレンジ</div>
  <div class="pill" id="p_ninki">人気No.1<i style="background:#7aa84a"></i></div>
  <div class="pill" id="p_price" style="background:#ffe14d">即決！</div>
  <div class="pill" id="p_or">オレンジ<i style="background:#e07a2f"></i></div>
  <div class="pill" id="p_two" style="background:#ffd6e5">おそろい</div>
  <div class="spk" id="sk1" style="left:760px;top:900px">✨</div>
  <div class="spk" id="sk2" style="left:150px;top:1250px">✨</div>
  <div class="spk" id="q1" style="left:300px;top:880px">❓</div>
  <div id="bubble">おまたせー！</div>
  {hearts}{eyes}{fires}{hiso}{spd}
  <img id="uwasa" src="assets/img/uwasa.png">
  <img id="yopov" src="assets/img/yopparai.png">
  <div id="hikku">ヒック</div>
  <div class="word" id="dash" style="left:600px;top:1150px">ダッ！</div>
  <div class="word" id="chin" style="left:620px;top:1180px;-webkit-text-stroke-color:#e07a1f">チーン</div>
  <div id="rew"><b>◀◀</b></div>
  <div id="days">3日前</div>
  <div id="kaiso">回想</div>
  <div id="wipe"></div><div id="flash"></div>
  {conf}
 </div>
 <div id="cta" class="clip" data-start="{T[33]}" data-duration="{DUR[33]}" data-track-index="2"><img class="who2" src="assets/img/wo_smile.png"><div class="btn">🔔 チャンネル登録</div></div>
 <div id="band" class="clip" data-start="0" data-duration="{END}" data-track-index="4"><span class="s1">ちょこっと日和</span><span class="s2">おそろい事件</span></div>
 {caps}
 {audio}
</div>
<script>
const T = {json.dumps(T)}, D = {json.dumps(DUR)}, VT = {json.dumps(VT)}, VD = {json.dumps([round(x, 3) for x in D])}, END = {END};
const tl = gsap.timeline({{ paused: true }});
const _ft = tl.fromTo.bind(tl);
tl.fromTo = (t, a, b, pos) => _ft(t, a, (pos > 0.001 ? Object.assign({{ immediateRender: false }}, b) : b), pos);
const MV = {json.dumps(MV)}, WV = {json.dumps(WV)};
function face(list, name, t) {{ list.forEach(n => tl.set("#" + n, {{ opacity: n === name ? 1 : 0 }}, t)); }}
const man = (n, t) => face(MV, n, t), wom = (n, t) => face(WV, n, t);
const look = (id, dir, t) => tl.set("#" + id + " .flip", {{ scaleX: dir }}, t);   // 絵は左向き。-1 で右向き
const place = (id, x, t) => tl.set("#" + id, {{ x }}, t);
const bg = (k, t) => ["eki", "mall", "cafe"].forEach(b => tl.set("#bg_" + b, {{ opacity: b === k ? 1 : 0 }}, t));
// カメラ：cam の点 (px,py) を画面 (540,1000) に置く。黒が見えないように制限
function camXY(px, py, s) {{
  px = Math.min(Math.max(px, 540 / s), 1800 - 540 / s); py = Math.min(Math.max(py, 1000 / s), 2400 - 920 / s);
  return {{ x: 840 - s * px, y: 1100 - s * py, scale: s }};
}}
const cam = (t, px, py, s, d = 0.35, e = "power3.inOut") => d <= 0 ? tl.set("#cam", camXY(px, py, s), t) : tl.to("#cam", Object.assign(camXY(px, py, s), {{ duration: d, ease: e }}), t);
const TWO = [900, 1500, 0.94];
const faceOf = (x, h = 980) => [900 + x, 2260 - h + 200, 1.75];
function walk(id, t0, dur, x0, x1, step = 0.26) {{
  tl.fromTo("#" + id, {{ x: x0 }}, {{ x: x1, duration: dur, ease: "none" }}, t0);
  const n = Math.max(2, Math.round(dur / step) * 2);
  tl.fromTo("#" + id + " .bob", {{ y: 0 }}, {{ y: -24, duration: dur / n, yoyo: true, repeat: n - 1, ease: "sine.out" }}, t0);
  tl.fromTo("#" + id + " .bob", {{ rotation: -3 }}, {{ rotation: 3, duration: dur / (n / 2), yoyo: true, repeat: n / 2 - 1, ease: "sine.inOut" }}, t0);
  tl.to("#" + id + " .bob", {{ rotation: 0, y: 0, duration: 0.05 }}, t0 + dur);
  tl.fromTo("#" + id + " .flip", {{ scaleY: 0.92 }}, {{ scaleY: 1, duration: 0.35, ease: "elastic.out(1,0.4)" }}, t0 + dur);
}}
const hop = (sel, t, h = 60) => tl.to(sel, {{ y: -h, duration: 0.13, yoyo: true, repeat: 1, ease: "power2.out" }}, t);
const talk = (sel, i) => tl.to(sel, {{ scaleY: 1.03, duration: 0.11, yoyo: true, repeat: Math.max(1, Math.floor(VD[i] / 0.11) - 1), ease: "sine.inOut" }}, VT[i]);
const pop = (sel, t, out) => {{ tl.fromTo(sel, {{ opacity: 0, scale: 0.2 }}, {{ opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2.5)" }}, t); if (out) tl.to(sel, {{ opacity: 0, duration: 0.08 }}, out); }};
const show = (sel, t, out) => {{ tl.set(sel, {{ opacity: 1 }}, t); if (out !== undefined) tl.set(sel, {{ opacity: 0 }}, out); }};
function slam(sel, t, out, rot = -4) {{
  tl.fromTo(sel, {{ scale: 3.2, opacity: 0, rotation: rot * 3 }}, {{ scale: 1, opacity: 1, rotation: rot, duration: 0.2, ease: "power4.out" }}, t).to(sel, {{ opacity: 0, duration: 0.05 }}, out);
}}
function shu(t, out, dir = 1) {{ tl.fromTo("#shu", {{ opacity: 1, rotation: 0 }}, {{ opacity: 1, rotation: 14 * dir, duration: out - t, ease: "none" }}, t).to("#shu", {{ opacity: 0, duration: 0.04 }}, out); }}
const shake = (t, n = 9) => tl.to("#cam", {{ x: "+=18", duration: 0.04, yoyo: true, repeat: n, ease: "none" }}, t);
const flash = t => tl.fromTo("#flash", {{ opacity: 0.9 }}, {{ opacity: 0, duration: 0.2 }}, t);
function heartsUp(t, out, x = 700) {{
  for (let k = 0; k < 6; k++) tl.fromTo("#ht" + k, {{ x: x + (k % 3) * 90, y: 1250, opacity: 0, scale: 0.4 }}, {{ y: 900 - k * 40, opacity: 1, scale: 1, duration: 0.6, ease: "power1.out" }}, t + k * 0.1).to("#ht" + k, {{ opacity: 0, duration: 0.15 }}, out);
}}
function fire(t, out) {{
  show("#redt", t, out);
  for (let k = 0; k < 3; k++) tl.fromTo("#fi" + k, {{ x: 300 + k * 170, y: 820, opacity: 0, scale: 0.5 }}, {{ y: 640 - (k % 2) * 50, opacity: 1, scale: 1.1, duration: 0.35, ease: "back.out(2)" }}, t + k * 0.08)
    .to("#fi" + k, {{ scale: 0.9, duration: 0.12, yoyo: true, repeat: 5 }}, t + 0.45).to("#fi" + k, {{ opacity: 0, duration: 0.08 }}, out);
}}
// 0 フレーム目：駅前で2人とも青ざめている（完成した画面から始める）
bg("eki", 0); man("mg_shock", 0); wom("wg_surprise", 0); look("man", -1, 0); look("wom", 1, 0);
place("man", -230, 0); place("wom", 230, 0); place("ten", 2000, 0); place("sil", 2000, 0);
cam(0, ...TWO, 0);
tl.set("#shu", {{ opacity: 1 }}, 0); tl.to("#shu", {{ rotation: 10, duration: T[1], ease: "none" }}, 0); tl.set("#shu", {{ opacity: 0 }}, T[1]);
tl.set("#slam0", {{ opacity: 1, rotation: -4 }}, 0); tl.set("#slam0", {{ opacity: 0 }}, T[1]);
tl.to(["#man .bob", "#wom .bob"], {{ x: 5, duration: 0.05, yoyo: true, repeat: 15, ease: "none" }}, 0.1);
// 1 巻き戻し：2人が後ろ向きに画面の外へ
show("#rew", T[1], T[2]); pop("#days", T[1] + 0.35, T[2]);
tl.to("#man", {{ x: -1300, duration: 0.6, ease: "power2.in" }}, T[1] + 0.15); tl.to("#wom", {{ x: 1300, duration: 0.6, ease: "power2.in" }}, T[1] + 0.15);
tl.to("#cam", {{ rotation: -2, duration: 0.1, yoyo: true, repeat: 5 }}, T[1]);
// 2 駅ビル。僕が歩いてくる
bg("mall", T[2]); man("mg_think", T[2]); look("man", -1, T[2]); cam(T[2], 900, 1500, 1.0, 0);
walk("man", T[2], 0.9, -900, -260);
// 3 店員が出てくる
place("ten", 260, T[3]); tl.fromTo("#ten", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.2, ease: "back.out(2)" }}, T[3]);
talk("#ten .bob", 3); pop("#p_ninki", T[3] + 0.25, T[4]);
tl.set("#p_ninki", {{ left: 520, top: 1180 }}, 0);
// 4 試着：鏡の前でキラッ
man("mg_laugh", T[4]); cam(T[4], ...faceOf(-260), 0.25); pop("#sk1", T[4] + 0.1, T[5]); pop("#sk2", T[4] + 0.25, T[5]);
tl.to("#man .bob", {{ rotation: -5, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut" }}, T[4]);
// 5 即決
cam(T[5], 900, 1500, 1.0, 0.25); hop("#man .bob", T[5] + 0.05, 50);
tl.set("#p_price", {{ left: 120, top: 1180 }}, 0); pop("#p_price", T[5] + 0.05, T[6]); pop("#chin", T[5] + 0.2, T[6]);
// 6 「お似合いですよー」…奥の柱のかげに、だれかの人影（あとで回収）
talk("#ten .bob", 6); man("mg_base", T[6]);
place("sil", 620, T[6]); tl.fromTo("#sil", {{ x: 760 }}, {{ x: 610, duration: 0.4, ease: "power2.out" }}, T[6] + 0.25);
cam(T[6], 1000, 1500, 0.94, 0.3);
// 7 デート当日：駅前
bg("eki", T[7]); place("ten", 2000, T[7]); place("sil", 2000, T[7]); man("mg_base", T[7]); look("man", -1, T[7]);
cam(T[7], 760, 1500, 1.0, 0); walk("man", T[7], 1.0, -1000, -230);
// 8 彼女が右から
wom("wg_base", T[8]); look("wom", 1, T[8]); cam(T[8], ...TWO, 0.6); walk("wom", T[8], 0.75, 1000, 230);
pop("#bubble", VT[8], T[9]);
// 9 「…え？」
man("mg_surprise", T[9]); cam(T[9], ...faceOf(-230), 0.18, "power4.out");
tl.set("#sweat", {{ left: 720 }}, 0);
tl.fromTo("#sweat", {{ opacity: 0, y: 0 }}, {{ opacity: 1, y: 90, duration: 0.5, ease: "power1.in" }}, T[9] + 0.1).to("#sweat", {{ opacity: 0, duration: 0.05 }}, T[10]);
// 10 おそろい！？
tl.fromTo("#wipe", {{ opacity: 1, scale: 0 }}, {{ opacity: 1, scale: 260, duration: 0.15, ease: "power2.in" }}, T[10] - 0.13).to("#wipe", {{ opacity: 0, duration: 0.15 }}, T[10] + 0.03);
cam(T[10], ...TWO, 0); man("mg_shock", T[10]); wom("wg_surprise", T[10]);
shu(T[10], T[11]); slam("#slam1", T[10] + 0.12, T[11]); shake(T[10] + 0.3); hop(["#man .bob", "#wom .bob"], T[10] + 0.12, 70);
pop("#tg1", T[10] + 0.5, T[11]); pop("#tg2", T[10] + 0.7, T[11]);
// 11 ひそひそおばさん
man("mg_cry", T[11]);
tl.fromTo("#uwasa", {{ opacity: 0, x: -300 }}, {{ opacity: 1, x: 0, duration: 0.25, ease: "power3.out" }}, T[11]).to("#uwasa", {{ opacity: 0, duration: 0.1 }}, T[12]);
pop("#hs0", T[11] + 0.2, T[12]); pop("#hs1", T[11] + 0.4, T[12]);
for (let k = 0; k < 3; k++) pop("#ey" + k, T[11] + 0.15 + k * 0.15, T[12] + D[12]);
// 12 酔っぱらい（青山）
tl.fromTo("#yopov", {{ opacity: 0, x: 300, rotation: 8 }}, {{ opacity: 1, x: 0, rotation: -4, duration: 0.3, ease: "power3.out" }}, T[12])
  .to("#yopov", {{ rotation: 4, duration: 0.3, yoyo: true, repeat: 3, ease: "sine.inOut" }}, T[12] + 0.3).to("#yopov", {{ opacity: 0, duration: 0.1 }}, T[13]);
pop("#hikku", T[12] + 0.35, T[13]);
// 13 顔から火
cam(T[13], ...faceOf(-230), 0.22); fire(T[13], T[14]);
tl.to("#man .bob", {{ x: 6, duration: 0.04, yoyo: true, repeat: Math.floor(D[13] / 0.04) - 1, ease: "none" }}, T[13]);
// 14 「着替えてくる！」→ 左へ走る
look("man", 1, T[14]); man("mg_shock", T[14]); cam(T[14], ...TWO, 0.25); talk("#man .bob", 14);
const run1 = VT[14] + VD[14] - 0.1;
walk("man", run1, 0.55, -230, -1500, 0.12);
for (let k = 0; k < 8; k++) tl.fromTo("#sp" + k, {{ opacity: 1, x: 1080 }}, {{ x: -1200, duration: 0.3, ease: "none" }}, run1 + k * 0.04);
pop("#dash", run1, T[15]);
// 15 さっきの店へ駆け込む
bg("mall", T[15]); place("wom", 2000, T[15]); look("man", -1, T[15]); cam(T[15], 900, 1500, 1.0, 0);
walk("man", T[15], 0.45, -1200, -260, 0.12); place("ten", 260, T[15]);
// 16 「あら、さっきの…」
talk("#ten .bob", 16); cam(T[16], 1160, 1500, 1.25, 0.3);
// 17 「別の色をください！」
man("mg_shock", T[17]); cam(T[17], ...faceOf(-260), 0.2); hop("#man .bob", T[17], 40);
// 18 「では、こちらのオレンジを」
cam(T[18], 900, 1500, 1.0, 0.3); talk("#ten .bob", 18); tl.set("#p_or", {{ left: 520, top: 1180 }}, 0); pop("#p_or", T[18] + 0.2, T[19]);
// 19 オレンジで戻る（彼女は画面の外）
bg("eki", T[19]); place("ten", 2000, T[19]); man("mo_laugh", T[19]); wom("wo_smile", T[19]); look("wom", 1, T[19]); place("wom", 230, T[19]);
look("man", -1, T[19]); cam(T[19], 520, 1500, 1.15, 0); walk("man", T[19], 0.85, -1100, -230);
// 20 「…あれ？」カメラが右へ振れて、オレンジの彼女
man("mo_surprise", T[20]); pop("#q1", T[20] + 0.05, T[21]); cam(T[20] + 0.25, 1130, 1500, 1.2, 0.5);
// 21 またおそろい！？
flash(T[21]); cam(T[21], ...TWO, 0); man("mo_shock", T[21]); wom("wo_shock", T[21]);
shu(T[21], T[22], -1); slam("#slam2", T[21] + 0.1, T[22], 3); shake(T[21] + 0.25); hop(["#man .bob", "#wom .bob"], T[21] + 0.1, 70);
pop("#tg3", T[21] + 0.45, T[22]); pop("#tg4", T[21] + 0.6, T[22]);
// 22 カフェ
bg("cafe", T[22]); man("mo_think", T[22]); wom("wo_think", T[22]); cam(T[22], ...TWO, 0);
tl.to("#cam", Object.assign(camXY(900, 1450, 1.05), {{ duration: D[22], ease: "none" }}), T[22]);
// 23 「…ごめん。実はね」
cam(T[23], ...faceOf(230, 945), 0.35); show("#dark", T[23], T[24]);
// 24 回想：駅ビルで試着する僕と、柱のかげの彼女（6 の人影の正体）
bg("mall", T[24]); show("#sepia", T[24], T[25]); tl.set("#cam", {{ filter: "sepia(0.85) brightness(0.95)" }}, T[24]); tl.set("#cam", {{ filter: "none" }}, T[25]); show("#kaiso", T[24], T[25]); place("wom", 2000, T[24]);
man("mg_laugh", T[24]); look("man", -1, T[24]); place("man", -260, T[24]); place("sil", 2000, T[24]);
place("ten", 2000, T[24]);
tl.set("#wg_think", {{ opacity: 1 }}, T[24]);
// 彼女を柱のかげに（緑のニットはまだ着ていない設定なので、顔だけのぞかせる）
tl.set("#wom", {{ x: 610 }}, T[24]); wom("wg_think", T[24]); look("wom", 1, T[24]);
cam(T[24], 1000, 1500, 0.94, 0); tl.to("#cam", Object.assign(camXY(1350, 1350, 1.3), {{ duration: 0.6, ease: "power2.inOut" }}), T[24] + 0.6);
// 25 カフェに戻る：「同じ服を着たら喜ぶかなって」
bg("cafe", T[25]); place("man", -230, T[25]); place("wom", 230, T[25]); man("mo_think", T[25]); wom("wo_idea", T[25]);
cam(T[25], ...faceOf(230, 945), 0); heartsUp(T[25] + 0.2, T[26], 640);
// 26 回想：彼女が店員さんに聞く
bg("mall", T[26]); show("#sepia", T[26], T[28]); tl.set("#cam", {{ filter: "sepia(0.85) brightness(0.95)" }}, T[26]); tl.set("#cam", {{ filter: "none" }}, T[28]); show("#kaiso", T[26], T[28] - 0.001);
place("man", 2000, T[26]); wom("wg_base", T[26]); place("wom", -260, T[26]); look("wom", -1, T[26]); place("ten", 260, T[26]);
cam(T[26], 900, 1500, 1.0, 0);
// 27 店員（回想）
talk("#ten .bob", 27); cam(T[27], 1160, 1500, 1.25, 0.3); pop("#p_or", T[27] + 0.2, T[28]);
// 28 カフェ：「かぶったんじゃなくて…」
bg("cafe", T[28]); place("ten", 2000, T[28]); place("man", -230, T[28]); place("wom", 230, T[28]); look("wom", 1, T[28]);
man("mo_think", T[28]); wom("wo_smile", T[28]); cam(T[28], ...faceOf(-230), 0);
// 29 「そろえたの」
cam(T[29], ...faceOf(230, 945), 0.25); show("#pinkf", T[29], T[30]); heartsUp(T[29] + 0.1, T[30], 620);
tl.fromTo("#wom .bob", {{ rotation: 0 }}, {{ rotation: -6, duration: 0.3, yoyo: true, repeat: 1 }}, T[29] + 0.1);
// 30 また火が出た（13 と同じ演出で回収）
man("mo_cry", T[30]); cam(T[30], ...faceOf(-230), 0.2); fire(T[30], T[31]);
// 31 今では二人で買いに行く
bg("mall", T[31]); man("mo_laugh", T[31]); wom("wo_laugh", T[31]); look("man", -1, T[31]); look("wom", -1, T[31]);
cam(T[31], 900, 1500, 1.0, 0); walk("man", T[31], 1.0, -1300, -330); walk("wom", T[31], 1.0, -1000, 80);
tl.set("#p_two", {{ left: 340, top: 1130 }}, 0); pop("#p_two", T[31] + 1.0, T[32]);
// 32 店員「本日も、おそろいで？」
place("ten", 380, T[32]); tl.fromTo("#ten", {{ x: 700 }}, {{ x: 380, duration: 0.3, ease: "power3.out" }}, T[32]);
look("wom", 1, T[32]); cam(T[32], 1000, 1500, 0.94, 0.3); talk("#ten .bob", 32);
hop(["#man .bob", "#wom .bob"], T[32] + 0.8, 40);
for (let k = 0; k < 20; k++) tl.fromTo("#cf" + k, {{ y: 0, rotation: 0, opacity: 1 }}, {{ y: 2100, rotation: 360 + k * 40, x: (k % 2 ? 60 : -60), duration: 1.4 + (k % 4) * 0.2, ease: "power1.in" }}, T[32] + 0.5 + (k % 6) * 0.05);
// 33 チャンネル登録（最後まで）
tl.fromTo("#cta .who2", {{ y: 80, scale: 0.9 }}, {{ y: 0, scale: 1, duration: 0.3, ease: "back.out(2)" }}, T[33]);
tl.fromTo("#cta .btn", {{ scale: 0 }}, {{ scale: 1, duration: 0.25, ease: "back.out(2.5)" }}, T[33] + 0.15);
tl.to("#cta .btn", {{ scale: 1.06, duration: 0.25, yoyo: true, repeat: Math.max(1, Math.floor((D[33] - 0.45) / 0.25) - 1), ease: "sine.inOut" }}, T[33] + 0.4);
// 話している人の上下ゆれ
[[8, "#wom .bob"], [17, "#man .bob"], [19, "#man .bob"], [23, "#wom .bob"], [24, "#man .bob"], [26, "#wom .bob"]].forEach(([i, s]) => talk(s, i));
// 字幕：1文字ずつポン（最初は 0 フレーム目から完成）
for (let i = 1; i < T.length; i++) tl.fromTo("#cap" + i + " .ch", {{ scale: 0.3, y: 30 }}, {{ scale: 1, y: 0, duration: 0.14, ease: "back.out(3)", stagger: 0.02 }}, T[i]);
window.__timelines["oso"] = tl;
tl.seek(0);
</script>
</body></html>'''
open("/home/user/hf/oso/index.html", "w").write(html)
print("END", END)
print(" ".join(f"{i}:{T[i]}" for i in range(len(T))))
