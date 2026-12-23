"""ナレーション・BGM・効果音 → audio/out/mix.wav（時間軸は plan.py）
- 10円玉がカップに入るたびのチャリン（たまるほどこもる）、本がズズッとすべる音、カップが木箱に着くゴトッ、台車のコロコロ。"""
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
def clink(f0, damp):
    n = int(0.35 * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for k, (m, g) in enumerate(((1.0, 1.0), (2.76, 0.6), (5.4, 0.35), (8.9, 0.2))):
        x += g * np.sin(2 * math.pi * f0 * m * t + rng.uniform(0, 6)) * np.exp(-t / (0.09 / (1 + k) * (1 - 0.6 * damp)))
    x += 0.4 * bp(rng.standard_normal(n), 2000, 9000) * np.exp(-t / 0.006)
    x = lp(x, 9000 - 6000 * damp)
    return x / np.abs(x).max()
def scrape(d):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 120, 1400) * (0.6 + 0.4 * np.sin(2 * math.pi * 31 * t)) * np.sin(math.pi * np.clip(t / d, 0, 1)) ** 0.5
    return x / np.abs(x).max()
def roll(d):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 300, 2500) * (0.5 + 0.5 * np.abs(np.sin(2 * math.pi * 7 * t))) * np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.5)
    return x / np.abs(x).max()
for part, lst in ((1, plan.COIN1), (2, plan.COIN2)):
    for i, a in enumerate(lst):
        damp = min(1, i / 40) if part == 1 else 0.0
        add(clink(rng.uniform(2300, 3100) * (1 - 0.25 * damp), damp), a, 0.16 + 0.04 * damp, rng.uniform(-0.15, 0.15))
add(scrape(plan.SLIDE_T + 0.05), plan.T_SLIDE, 0.35)
land = plan.T_SLIDE + plan.SLIDE_T
add(thud(95, 0.5, 0.8), land, 0.45)
for k in range(6):
    add(clink(rng.uniform(2000, 2600), 0.7), land + rng.uniform(0.0, 0.12), 0.12)
add(roll(plan.ROLL_T + 0.5), plan.T_ROLL, 0.18)
add(thud(110, 0.4, 0.7), plan.T_ROLL + plan.ROLL_T, 0.3)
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
# 動く直前の 2 秒は BGM を止めて緊張させる
gate = np.clip(np.abs(tt - (plan.T_SLIDE - 0.6)) / 1.2, 0, 1) ** 0.5
gate[tt > plan.T_SLIDE + 1.5] = 1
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
