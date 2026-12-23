"""コミカル版の音: 声 + 効果音（効果音ラボ）+ BGM（OpenTracks「なんでしょう？」）→ audio/out/mix2.wav"""
import json, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
R = Path(__file__).resolve().parent.parent
TL = json.load(open(R / "data/timeline2.json")); S = json.load(open(R / "script2.json"))
SR = 48000; N = int(TL["duration"] * SR)
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)
def put(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= N: return
    x = x[: N - i]; buf[i:i + len(x)] += x * g
vo = np.zeros(N); se = np.zeros(N)
SEG = {"drumroll": 0.08, "quiz_q": 0.45, "switch": 0.5, "jajan": 0.55, "chanchan": 0.55, "kirakira": 0.35, "shock": 0.45}
SEV = {}
for k, (l, s) in enumerate(zip(TL["lines"], S["lines"])):
    put(vo, load(R / f"audio/voice2/{l['id']}.wav"), l["a"])
    nxt = TL["lines"][k + 1]["a"] if k + 1 < len(TL["lines"]) else TL["duration"]
    for name in s["se"]:
        end = name.startswith("@end:"); name = name.replace("@end:", "")
        x = load(R / f"assets/se/{name}.mp3"); x = x / (np.abs(x).max() + 1e-9)
        t0 = (l["b"] + 0.05) if end else (l["a"] - (0.35 if name in ("switch",) else 0.45 if name in ("shock", "odoroku") else 0.08))
        if name == "drumroll": t0 = max(t0, l["b"] - 1.6)   # 溜めは行の終わりの1.6秒だけ
        if name == "drumroll":  # 次の行の頭で切る
            n = int(min(1.8, max(0.3, nxt - t0)) * SR); x = x[:n].copy(); f = min(len(x), int(0.08 * SR)); x[-f:] *= np.linspace(1, 0, f)
        put(se, x, max(0, t0), SEG.get(name, 0.42))
        SEV.setdefault(l["id"], []).append([name, round(max(0, t0), 3)])
# BGM: 章ごとに定番曲を切りかえる（OpenTracks）。章の頭で0.6秒クロスフェード。ツッコミ（fx "stop"）の瞬間は0.8秒止める
CH_BGM = {"オープニング": "nandeshou", "01": "kaeru", "02": "honwaka", "03": "nandeshou", "まとめ": "kaeru"}
LEV = {"nandeshou": 1.0, "kaeru": 1.0, "honwaka": 0.7, "oikake": 0.5}
segs = []
for l, s_ in zip(TL["lines"], S["lines"]):
    key = s_["chapter"].split(" ")[0]
    if not segs or segs[-1][0] != key: segs.append([key, l["a"] - (0.4 if segs else 0)])
bg = np.zeros(N); cache = {}
for j, (key, t0) in enumerate(segs):
    t1 = segs[j + 1][1] if j + 1 < len(segs) else TL["duration"]
    name = CH_BGM[key]
    if name not in cache:
        x = load(R / f"assets/bgm/{name}.mp3"); cache[name] = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * LEV[name] * 0.024
    src = cache[name]; n = int((t1 - t0 + 0.6) * SR); rep = np.tile(src, n // len(src) + 1)[:n].copy()
    f = int(0.6 * SR); rep[:f] *= np.linspace(0, 1, f); rep[-f:] *= np.linspace(1, 0, f)
    i0 = int(t0 * SR); rep = rep[: N - i0]; bg[i0:i0 + len(rep)] += rep
for l, s_ in zip(TL["lines"], S["lines"]):
    if "stop" in s_["fx"]:
        i0, i1 = int((l["a"] - 0.05) * SR), int((l["a"] + 0.8) * SR)
        g = np.ones(i1 - i0); f = int(0.05 * SR); g[:f] = np.linspace(1, 0, f); g[f:-int(0.3 * SR)] = 0; g[-int(0.3 * SR):] = np.linspace(0, 1, int(0.3 * SR))
        bg[i0:i1] *= g[: len(bg[i0:i1])]
env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
tt = np.arange(N) / SR
fade = np.minimum(1, np.minimum(tt / 0.8, (TL["duration"] - tt) / 2.5))
# 答えの前のタメ（ドラムロールの行）は BGM を止めて、次の行の頭から戻す
LN = TL["lines"]
for j, (l, s_) in enumerate(zip(LN, S["lines"])):
    if "drumroll" in s_["se"] and j + 1 < len(LN):
        i0, i1 = int(max(0, l["b"] - 1.7) * SR), int((LN[j + 1]["a"] + 0.4) * SR)
        g = np.zeros(i1 - i0); f = int(0.12 * SR); g[:f] = np.linspace(1, 0, f); r = int(0.4 * SR); g[-r:] = np.linspace(0, 1, r)
        bg[i0:i1] *= g[: len(bg[i0:i1])]
# 結果を待つ行（スライドが「…」で終わる）は BGM を下げて実験音を聞かせる
for j, (l, s_) in enumerate(zip(LN, S["lines"])):
    sl = s_["slide"] or {}
    if str(sl.get("value", "")).endswith("…") or "1秒" in s_["text"]:
        i0, i1 = int(l["a"] * SR), int(min(TL["duration"], (LN[j + 1]["a"] if j + 1 < len(LN) else l["b"]) + 0.2) * SR)
        g = np.full(i1 - i0, 0.35); f = int(0.15 * SR); g[:f] = np.linspace(1, 0.35, f); g[-f:] = np.linspace(0.35, 1, f)
        bg[i0:i1] *= g[: len(bg[i0:i1])]
bg = bg * 0.9 * (1 - 0.6 * np.clip(env * 3, 0, 1)) * fade
# 実験映像の物の音（ショートの音から BGM を抜いた sfx.wav）。映像と同じ時刻の対応でたどる。遅いスローは鳴らさない
fol = np.zeros(N); FSRC = {}
demo = None; demoA = 0.0
for i, (l, s_) in enumerate(zip(TL["lines"], S["lines"])):
    if s_["slide"] and s_["demo"] != "keep" and not s_["demo"]:
        demo = None
    if s_["demo"] and s_["demo"] != "keep":
        demo = s_["demo"]; demoA = l["a"]
    t1 = TL["lines"][i + 1]["a"] if i + 1 < len(TL["lines"]) else TL["duration"]
    if not demo or demo.get("rate", 1) < 0.45:
        continue
    src = demo["src"]
    if src not in FSRC:
        FSRC[src] = load(R / f"../{src}/audio/out/sfx.wav")
    x = FSRC[src]
    i0, i1 = int(l["a"] * SR), min(N, int(t1 * SR))
    tt_ = np.arange(i0, i1) / SR - demoA
    st = demo["from"] + tt_ * demo.get("rate", 1)
    ok = st < demo["to"]
    idx = np.clip((st * SR).astype(int), 0, len(x) - 1)
    fol[i0:i1] += np.where(ok, x[idx], 0.0)
vo = vo / np.abs(vo).max() * 0.85
mix = vo + bg + se * 0.32 + fol * 0.45
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix2.wav", np.stack([mix, mix], 1), SR)
print("ok", TL["duration"])
