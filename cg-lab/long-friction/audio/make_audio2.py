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
SEG = {"drumroll": 0.55, "quiz_q": 0.6, "switch": 0.7, "jajan": 0.7, "chanchan": 0.7, "pafu": 0.6}
SEV = {}
for k, (l, s) in enumerate(zip(TL["lines"], S["lines"])):
    put(vo, load(R / f"audio/voice2/{l['id']}.wav"), l["a"])
    nxt = TL["lines"][k + 1]["a"] if k + 1 < len(TL["lines"]) else TL["duration"]
    for name in s["se"]:
        end = name.startswith("@end:"); name = name.replace("@end:", "")
        x = load(R / f"assets/se/{name}.mp3"); x = x / (np.abs(x).max() + 1e-9)
        t0 = (l["b"] + 0.05) if end else (l["a"] - (0.35 if name in ("switch",) else 0.08))
        if name == "drumroll":  # 次の行の頭で切る
            n = int(max(0.3, nxt - t0) * SR); x = x[:n].copy(); f = min(len(x), int(0.08 * SR)); x[-f:] *= np.linspace(1, 0, f)
        put(se, x, max(0, t0), SEG.get(name, 0.5))
        SEV.setdefault(l["id"], []).append([name, round(max(0, t0), 3)])
# BGM（ループ・2秒クロスフェード）
src = load(R / "assets/bgm/nandeshou.mp3"); xf = int(2 * SR); bg = np.zeros(N + len(src)); i = 0; ramp = np.linspace(0, 1, xf)
while i < N:
    seg = src.copy()
    if i > 0: seg[:xf] *= ramp; bg[i:i + xf] *= 1 - ramp; bg[i + xf:i + len(seg)] = 0
    bg[i:i + len(seg)] += seg; i += len(seg) - xf
bg = bg[:N]
env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
tt = np.arange(N) / SR
fade = np.minimum(1, np.minimum(tt / 0.8, (TL["duration"] - tt) / 2.5))
bg = bg / np.abs(bg).max() * 0.20 * (1 - 0.45 * np.clip(env * 3, 0, 1)) * fade
vo = vo / np.abs(vo).max() * 0.85
mix = vo + bg + se * 0.55
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix2.wav", np.stack([mix, mix], 1), SR)
print("ok", TL["duration"])
