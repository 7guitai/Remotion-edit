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
# BGM: 甘茶の音楽工房「シンプルスタイル」をループ（つなぎ目は2秒クロスフェード）
import subprocess
BGM = sys.argv[1] if len(sys.argv) > 1 else str(R / "audio/bgm/simplestyle.mp3")
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", BGM, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
src = np.frombuffer(raw, np.float32).astype(float)
xf = int(2 * SR); bg = np.zeros(N + len(src)); i = 0
ramp = np.linspace(0, 1, xf)
while i < N:
    seg = src.copy()
    if i > 0: seg[:xf] *= ramp; bg[i:i + xf] *= 1 - ramp; bg[i + xf:i + len(seg)] = 0
    bg[i:i + len(seg)] += seg; i += len(seg) - xf
bg = bg[:N]
env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.4 * SR)) / int(0.4 * SR), "same")
tt = np.arange(N) / SR
fade = np.minimum(1, np.minimum(tt / 1.0, (TL["duration"] - tt) / 2.0))
bg = bg / np.abs(bg).max() * 0.16 * (1 - 0.55 * np.clip(env * 3, 0, 1)) * fade
mix = vo * 0.9 + bg + fx
mix = np.stack([mix, mix], 1)
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix.wav", mix, SR)
print("ok", TL["duration"])
