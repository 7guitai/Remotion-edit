"""ナレーション・BGM・効果音 → audio/out/mix.wav（時間軸は plan.py）
- 人が加わるたびのロープがピンと張る音、動き出しのゴトン＋チャイム、動いているあいだの車輪のゴー（速さに比例）。"""
import json, math, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(4)
L_ = np.zeros(N); R_ = np.zeros(N)
def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[: N - i]
    L_[i:i + len(sig)] += sig * g * math.cos((pan + 1) * math.pi / 4)
    R_[i:i + len(sig)] += sig * g * math.sin((pan + 1) * math.pi / 4)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
lp = lambda x, f: sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
def taut():  # ロープがピンと張る
    n = int(0.35 * SR); tt = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 300, 2500) * np.exp(-tt / 0.06) + 0.6 * np.sin(2 * math.pi * 140 * tt) * np.exp(-tt / 0.08)
    return x / np.abs(x).max()
def thud(f0=55, d=0.9):
    n = int(d * SR); tt = np.arange(n) / SR
    x = np.sin(2 * math.pi * f0 * tt * (1 - 0.2 * tt)) * np.exp(-tt / 0.25) + 0.4 * lp(rng.standard_normal(n), 400) * np.exp(-tt / 0.08)
    return x / np.abs(x).max()
def bell(f, d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * math.pi * f * m * tt) * np.exp(-tt / (d * 0.35 / m ** 0.5)) for m, a in [(1, 1), (2.01, 0.5), (3.0, 0.3)])
    return x * (1 - np.exp(-tt / 0.002))
for i, a in enumerate(plan.JOIN): add(taut(), a + 0.05, 0.22, 0.3)
add(thud(), plan.T_MOVE, 0.5)
for i, f in enumerate([784.0, 987.8, 1174.7, 1568.0]): add(bell(f), plan.L["n07"][0] + i * 0.08, 0.13)
# 車輪のゴー（速さに比例）＋ レールのつなぎ目のカタン（25m ごと…は届かないので、車輪の回転ごとに小さく）
tt = np.arange(N) / SR
v = np.array([plan.motion(t)[1] for t in tt[::480]]); v = np.repeat(v, 480)[:N]
rum = lp(rng.standard_normal(N), 180) + 0.3 * bp(rng.standard_normal(N), 800, 3000)
add(rum / np.abs(rum).max() * np.clip(v / 0.3, 0, 1), 0, 0.35)
xs = np.array([plan.motion(t)[0] for t in tt[::480]])
for k in range(1, 30):
    hit = np.argmax(xs >= k * 2 * math.pi * 0.43 / 2) if xs[-1] >= k * 2 * math.pi * 0.43 / 2 else None
    if hit: add(thud(120, 0.3), hit * 480 / SR, 0.08)
# BGM（ゆっくり明るいアルペジオ）
beat = 60 / 100
chords = [[57, 60, 64, 69], [53, 57, 60, 65], [60, 64, 67, 72], [55, 59, 62, 67]]
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, d=0.6):
    n = int(d * SR); t2 = np.arange(n) / SR
    return (np.sin(2 * math.pi * f * t2) + 0.3 * np.sin(4 * math.pi * f * t2)) * np.exp(-t2 / 0.2) * (1 - np.exp(-t2 / 0.004))
bg = np.zeros(N); k = 0
while k * beat / 2 < plan.DURATION:
    ch = chords[(k // 8) % 4]; i = int(k * beat / 2 * SR)
    s = pluck(mf(ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12))[: N - i]; bg[i:i + len(s)] += s * 0.5
    if k % 8 == 0:
        s = pluck(mf(ch[0] - 12), 2.0)[: N - i] * 0.8; bg[i:i + len(s)] += s
    k += 1
vo = np.zeros(N)
for id_, (a, b) in plan.L.items():
    x, sr = sf.read(R / f"audio/voice/{id_}.wav"); x = x if x.ndim == 1 else x.mean(1)
    i = int(a * SR); x = x[: N - i]; vo[i:i + len(x)] += x
env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
fade = np.minimum(1, (N - np.arange(N)) / SR)
bg = bg / np.abs(bg).max() * 0.10 * (1 - 0.45 * np.clip(env * 3, 0, 1)) * fade
mix = np.stack([L_ + bg + vo * 0.9, R_ + bg + vo * 0.9], 1)
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix.wav", mix, SR)
print("ok", plan.DURATION)
