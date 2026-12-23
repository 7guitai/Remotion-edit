"""ナレーション・BGM・効果音 → audio/out/mix.wav（時間軸は plan.py）
- 本を置くたびのドサッ（積むほど低く重く）、15冊をこえるとミシッ、19冊目でバキッ＋グシャ。"""
import json, math, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(8)
L_ = np.zeros(N); R_ = np.zeros(N)
def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[: N - i]
    L_[i:i + len(sig)] += sig * g * math.cos((pan + 1) * math.pi / 4)
    R_[i:i + len(sig)] += sig * g * math.sin((pan + 1) * math.pi / 4)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
lp = lambda x, f: sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
def thud(f0, d=0.4, noise=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * math.pi * f0 * t) * np.exp(-t / 0.07) + noise * lp(rng.standard_normal(n), 900) * np.exp(-t / 0.03)
    return x / np.abs(x).max()
def creak(d=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    f = 180 + 60 * np.sin(2 * math.pi * 3 * t)
    x = bp(rng.standard_normal(n), 300, 1600) * (0.5 + 0.5 * np.sign(np.sin(2 * math.pi * np.cumsum(f) / SR))) * np.sin(math.pi * t / d)
    return x / np.abs(x).max()
def crack():
    n = int(0.6 * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(14):
        i = int(rng.uniform(0, 0.12) * SR); m = int(0.02 * SR)
        x[i:i + m] += bp(rng.standard_normal(m), 1500, 9000) * np.exp(-np.arange(m) / SR / 0.004) * rng.uniform(0.4, 1)
    x += 0.8 * lp(rng.standard_normal(n), 500) * np.exp(-t / 0.08)
    return x / np.abs(x).max()
def squish():
    n = int(0.5 * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 200, 1200) * np.exp(-t / 0.12) * (1 + 0.5 * np.sin(2 * math.pi * 23 * t))
    return x / np.abs(x).max()
for i, a in enumerate(plan.LAND):
    add(thud(110 - i * 2.5, noise=0.5 + i * 0.02), a, 0.20 + i * 0.006, rng.uniform(-0.2, 0.2))
    if i >= 13:
        add(creak(), a + 0.15, 0.05 + 0.01 * (i - 13), 0.1)
add(crack(), plan.T_CRACK, 0.55)
add(squish(), plan.T_CRACK + 0.08, 0.30)
add(thud(60, 0.8, 0.9), plan.T_CRACK + 0.18, 0.45)
# BGM
beat = 60 / 104
chords = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, d=0.6):
    n = int(d * SR); t = np.arange(n) / SR
    return (np.sin(2 * math.pi * f * t) + 0.3 * np.sin(4 * math.pi * f * t)) * np.exp(-t / 0.2) * (1 - np.exp(-t / 0.004))
bg = np.zeros(N); k = 0
while k * beat / 2 < plan.DURATION:
    ch = chords[(k // 8) % 4]; i = int(k * beat / 2 * SR)
    s = pluck(mf(ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12))[: N - i]; bg[i:i + len(s)] += s * 0.5
    if k % 8 == 0:
        s = pluck(mf(ch[0] - 12), 2.0)[: N - i] * 0.8; bg[i:i + len(s)] += s
    k += 1
tt = np.arange(N) / SR
# 割れる直前の 2 秒は BGM を止めて緊張させる
gate = np.clip(np.abs(tt - (plan.T_CRACK - 0.6)) / 1.2, 0, 1) ** 0.5
gate[tt > plan.T_CRACK + 1.5] = 1
vo = np.zeros(N)
for id_, (a, b) in plan.L.items():
    x, sr = sf.read(R / f"audio/voice/{id_}.wav"); x = x if x.ndim == 1 else x.mean(1)
    i = int(a * SR); x = x[: N - i]; vo[i:i + len(x)] += x
env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
fade = np.minimum(1, (N - np.arange(N)) / SR)
bg = bg / np.abs(bg).max() * 0.10 * (1 - 0.45 * np.clip(env * 3, 0, 1)) * fade * gate
mix = np.stack([L_ + bg + vo * 0.9, R_ + bg + vo * 0.9], 1)
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix.wav", mix, SR)
print("ok", plan.DURATION)
