"""ナレーション + 小さなBGM（声の下で下げる）+ 章の切りかえのシュッ → audio/out/mix.wav"""
import json, math, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
TL = json.load(open(R / "data/timeline.json"))
S = json.load(open(R / "script.json"))
SR = 48000
N = int(TL["duration"] * SR)
rng = np.random.default_rng(3)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
vo = np.zeros(N); fx = np.zeros(N)
for l in TL["lines"]:
    x, sr = sf.read(R / f"audio/voice/{l['id']}.wav"); x = x if x.ndim == 1 else x.mean(1)
    i = int(l["a"] * SR); x = x[: N - i]; vo[i:i + len(x)] += x
for l, s in zip(TL["lines"], S["lines"]):
    if s["slide"] and s["slide"]["type"] in ("chapter", "title"):
        n = int(0.4 * SR); t = np.arange(n) / SR
        w = bp(rng.standard_normal(n), 900, 6000) * np.sin(math.pi * t / 0.4) ** 2
        i = max(0, int((l["a"] - 0.35) * SR)); w = w[: N - i]; fx[i:i + len(w)] += w / np.abs(w).max() * 0.12
# BGM: やさしいアルペジオ（4和音を回す）
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
beat = 60 / 92
def pluck(f, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * math.pi * f * t) + 0.25 * np.sin(4 * math.pi * f * t)) * np.exp(-t / 0.35) * (1 - np.exp(-t / 0.005))
bg = np.zeros(N); k = 0
while k * beat / 2 < TL["duration"]:
    ch = chords[(k // 8) % 4]; i = int(k * beat / 2 * SR)
    s_ = pluck(mf(ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12))[: N - i]; bg[i:i + len(s_)] += s_ * 0.5
    if k % 8 == 0:
        s_ = pluck(mf(ch[0] - 12), 2.5)[: N - i] * 0.7; bg[i:i + len(s_)] += s_
    k += 1
env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.4 * SR)) / int(0.4 * SR), "same")
tt = np.arange(N) / SR
fade = np.minimum(1, np.minimum(tt / 1.0, (TL["duration"] - tt) / 2.0))
bg = bg / np.abs(bg).max() * 0.09 * (1 - 0.5 * np.clip(env * 3, 0, 1)) * fade
mix = vo * 0.9 + bg + fx
mix = np.stack([mix, mix], 1)
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix.wav", mix, SR)
print("ok", TL["duration"])
