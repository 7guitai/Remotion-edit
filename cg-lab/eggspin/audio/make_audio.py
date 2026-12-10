"""ナレーション・BGM・効果音 → audio/out/mix.wav（時間軸は plan.py）
- 卵が机の上で回るゴロゴロ（回転の速さに合わせる）、回し始めのシュッ、立ち上がるヒュイーン、鉛筆のコツッ。"""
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
tt0 = np.arange(N) / SR
def spin_noise(speed_fn, rise_fn, gain, pan, seed):
    ts = np.arange(0, plan.DURATION + 0.02, 0.01)
    w = np.array([speed_fn(x) for x in ts]) / plan.TAU          # rev/s
    rr = np.array([rise_fn(x) for x in ts])
    w_s = np.interp(tt0, ts, w); r_s = np.interp(tt0, ts, rr)
    ph = np.cumsum(w_s) / SR * 2 * math.pi
    nz = np.random.default_rng(seed).standard_normal(N)
    low = bp(nz, 80, 700); high = bp(nz, 1500, 6000)
    lying = (1 - r_s) * (0.55 + 0.45 * np.abs(np.sin(ph))) * low
    stand = r_s * 0.35 * high
    x = (lying + stand) * np.clip(w_s / 2.0, 0, 1) ** 0.7
    x /= np.abs(x).max() + 1e-9
    L_[:] += x * gain * math.cos((pan + 1) * math.pi / 4)
    R_[:] += x * gain * math.sin((pan + 1) * math.pi / 4)
def boil_speed(x, dt=1 / 100):
    return (plan.boil_angle(x + dt) - plan.boil_angle(x - dt)) / (2 * dt)
spin_noise(boil_speed, plan.rise, 0.30, -0.3, 1)
spin_noise(plan.raw_speed, lambda x: 0.0, 0.30, 0.3, 2)
def whoosh(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 800, 5000) * np.sin(math.pi * t / d) ** 2
    return x / np.abs(x).max()
def sweep(d=0.9, f0=500, f1=1400):
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / d) ** 1.5
    x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.sin(math.pi * t / d) * 0.7
    return x
def tick():
    n = int(0.12 * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 1200, 5000) * np.exp(-t / 0.01) + 0.6 * np.sin(2 * math.pi * 900 * t) * np.exp(-t / 0.02)
    return x / np.abs(x).max()
add(whoosh(), plan.T_SPIN - 0.15, 0.25)
add(sweep(), plan.T_RISE, 0.10)
add(whoosh(0.3), plan.T_RESPIN - 0.1, 0.18, 0.3)
add(tick(), plan.T_STOP, 0.45, 0.3)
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
# 止めて離す前後は BGM を止めて緊張させる
gate = np.clip(np.abs(tt - (plan.T_GO - 0.4)) / 1.0, 0, 1) ** 0.5
gate[tt > plan.T_GO + 1.5] = 1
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
