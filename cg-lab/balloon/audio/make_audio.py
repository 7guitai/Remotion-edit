"""ナレーション・BGM・効果音を合成 → audio/out/mix.wav
- 風船を足すたびのキュッ（数が増えるほど細かく）、0kg のチャイム、浮き上がる風の音。
- BGM は明るいアルペジオ（C-G-Am-F）。ナレーション中は少し下げる。
時間軸は remotion/src/plan.ts と同じ計算。"""
import json, math
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

R = Path(__file__).resolve().parent.parent
E = json.load(open(R / "edit.json")); S = json.load(open(R / "script.json"))
D = json.load(open(R / "audio/voice/durations.json"))
SR = 48000
t = E["start"]; L = {}
for l in S["lines"]:
    L[l["id"]] = (t, t + D[l["id"]]); t += D[l["id"]] + E["gaps"][l["id"]]
DUR = math.ceil((t + 0.4) * 10) / 10
N = int(DUR * SR)
P = E["physics"]; r = P["balloon_d_m"] / 2
LIFT = (4 / 3) * math.pi * r ** 3 * 1000 * (P["rho_air"] - P["rho_he"]) - P["rubber_g"]
NF = math.ceil(P["mass_kg"] * 1000 / LIFT)
sm = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
def ramp(tt, a, b, n0, n1):
    x = min(1, max(0, (tt - a) / (b - a))); return n0 * (n1 / n0) ** sm(x)
TZ = L["n08"][0] + 1.6
def count(tt):
    if tt < L["n03"][0] + 0.6: return 0
    if tt < L["n05"][0]: return 1
    if tt < L["n06"][0]: return round(ramp(tt, *L["n05"], 1, 100))
    if tt < L["n07"][0]: return round(ramp(tt, L["n06"][0], L["n06"][1] - 0.3, 100, 1000))
    if tt < L["n08"][0]: return round(ramp(tt, L["n07"][0], L["n08"][0], 1000, 4300))
    if tt < TZ: return round(ramp(tt, L["n08"][0], TZ, 4300, NF))
    return round(min(NF + 140, NF + (tt - TZ) * 70))
print("duration", DUR, "N_FLOAT", NF, "lift g", round(LIFT, 2), "T_ZERO", round(TZ, 2))

rng = np.random.default_rng(3)
L_ = np.zeros(N); R_ = np.zeros(N)
def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N: return
    sig = sig[: N - i]
    L_[i:i + len(sig)] += sig * g * math.cos((pan + 1) * math.pi / 4)
    R_[i:i + len(sig)] += sig * g * math.sin((pan + 1) * math.pi / 4)
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)

def squeak(f):  # 風船のキュッ（短い上昇音）
    n = int(0.09 * SR); tt = np.arange(n) / SR
    ph = 2 * math.pi * np.cumsum(f * (1 + 0.6 * tt / 0.09)) / SR
    return np.sin(ph) * np.exp(-tt / 0.03) * (1 - np.exp(-tt / 0.003))
def bell(f, d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * math.pi * f * m * tt) * np.exp(-tt / (d * 0.35 / m ** 0.5)) for m, a in [(1, 1), (2.01, 0.5), (3.0, 0.3), (4.2, 0.15)])
    return x * (1 - np.exp(-tt / 0.002))

# 風船を足す音
prev = 0; last = -1
for k in range(int(DUR * 100)):
    tt = k / 100; n = count(tt)
    if n > prev and tt - last > max(0.04, 0.5 / (1 + (n - prev) * 2)):
        add(squeak(700 + rng.random() * 500), tt, 0.10 if n > 1 else 0.22, rng.uniform(-0.6, 0.6)); last = tt
    prev = n
# 0kg のチャイム
for i, f in enumerate([1046.5, 1318.5, 1568.0, 2093.0]): add(bell(f), TZ + i * 0.09, 0.16)
# 浮き上がる風
n = int((DUR - TZ) * SR); tt = np.arange(n) / SR
wind = bp(rng.standard_normal(n), 300, 1800) * np.minimum(1, tt / 3) * (0.7 + 0.3 * np.sin(tt * 1.3))
add(wind / np.abs(wind).max(), TZ + 0.2, 0.05)

# BGM
bpm = 112; beat = 60 / bpm
chords = [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]]
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, d=0.5):
    n = int(d * SR); tt = np.arange(n) / SR
    return (np.sin(2 * math.pi * f * tt) + 0.3 * np.sin(4 * math.pi * f * tt)) * np.exp(-tt / 0.18) * (1 - np.exp(-tt / 0.004))
bg = np.zeros(N)
k = 0
while k * beat / 2 < DUR:
    ch = chords[(k // 8) % 4]; at = k * beat / 2
    s = pluck(mf(ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + 12)); i = int(at * SR); s = s[: N - i]; bg[i:i + len(s)] += s * 0.5
    if k % 8 == 0:
        s = pluck(mf(ch[0] - 12), 1.8) * 0.8; s = s[: N - i]; bg[i:i + len(s)] += s
    k += 1
# ナレーション
vo = np.zeros(N)
for id_, (a, b) in L.items():
    x, sr = sf.read(R / f"audio/voice/{id_}.wav"); x = x if x.ndim == 1 else x.mean(1)
    i = int(a * SR); x = x[: N - i]; vo[i:i + len(x)] += x
env = np.convolve((np.abs(vo) > 0.01).astype(float), np.ones(int(0.3 * SR)) / int(0.3 * SR), "same")
duck = 1 - 0.45 * np.clip(env * 3, 0, 1)
fade = np.minimum(1, (N - np.arange(N)) / (1.0 * SR))
bg = bg / np.abs(bg).max() * 0.10 * duck * fade
mix = np.stack([L_ + bg + vo * 0.9, R_ + bg + vo * 0.9], 1)
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix.wav", mix, SR)
print("ok", round(np.abs(mix).max(), 3))
