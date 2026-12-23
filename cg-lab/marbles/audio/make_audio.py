"""無声版の音: 物の音が主役 → audio/out/mix.wav（BG=0 なら sfx.wav）。
シミュ（data/sim.npz）の衝突から、ビー玉がガラスに当たるカチン・ビー玉どうしのカチカチ・お盆に落ちるコトコトを作る。
毎秒の頭にポン（秒ごとに音程が上がる）。あふれる所はスローのうなり。答えで上昇チャイム。"""
import math, os, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(23)
L_ = np.zeros(N); R_ = np.zeros(N)
tt = np.arange(N) / SR


def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[: N - i]
    L_[i:i + len(sig)] += sig * g * math.cos((pan + 1) * math.pi / 4)
    R_[i:i + len(sig)] += sig * g * math.sin((pan + 1) * math.pi / 4)


bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
norm = lambda x: x / (np.abs(x).max() + 1e-9)


def clink(f0, d=0.12):
    """ガラス玉のカチン"""
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.035), (2.32, 0.6, 0.02), (4.25, 0.35, 0.01)))
    x += 0.3 * bp(rng.standard_normal(n), 3000, 12000) * np.exp(-t / 0.002)
    return norm(x)


def knock(f0, d=0.2):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * math.pi * f0 * t) * np.exp(-t / 0.03) + 0.5 * np.sin(2 * math.pi * f0 * 2.7 * t) * np.exp(-t / 0.012)
    x += 0.4 * bp(rng.standard_normal(n), 300, 3000) * np.exp(-t / 0.004)
    return norm(x)


def bell(f0, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.5), (2.76, 0.4, 0.2), (5.4, 0.2, 0.08))))


# 衝突: シミュの各ビー玉の速度の急変（衝撃）を拾う
d = np.load(R / "data/sim.npz")
P, SPN = d["P"], d["spawn"]
dt = 1 / plan.SFPS
V = np.diff(P, axis=0) / dt                 # (F-1, M, 3)
A = np.linalg.norm(np.diff(V, axis=0), axis=2) / dt   # 加速度の大きさ
GZ = plan.TRAY[2]
events = []
for k in range(P.shape[1]):
    for f in range(1, A.shape[0]):
        st = f * dt
        if st < SPN[k] + 0.06:
            continue
        a = A[f, k]
        if a > 25 and A[f - 1, k] < a and (f + 1 >= A.shape[0] or A[f + 1, k] <= a):
            p = P[f + 1, k]
            r = math.hypot(p[0], p[1])
            kind = "glass" if (r > plan.GL_RI - 0.012 and r < plan.GL_RI + 0.006 and p[2] < plan.GL_H + GZ) or (p[2] < GZ + 0.012 and r < plan.GL_RI) else (
                "tray" if p[2] < GZ + plan.MR + 0.004 else "marble")
            events.append((st, min(1.0, (a / 400) ** 0.7), kind, p[0]))
events.sort()
print("events", len(events))
# 同じ瞬間に多すぎると濁るので、20ms あたり最大6個
last = {}
cnt = 0
for st, g, kind, x in events:
    tv = plan.video_of_sim(st)
    if tv < 0 or tv >= plan.DURATION:
        continue
    b = int(tv / 0.02)
    last[b] = last.get(b, 0) + 1
    if last[b] > 6:
        continue
    slow = any(a <= st < bb for a, bb, r in plan.SLOWS)
    pan = max(-0.8, min(0.8, x / 0.15))
    if kind == "glass":
        add(clink(rng.uniform(2600, 3400) * (0.85 if slow else 1)), tv, 0.30 * g, pan)
    elif kind == "marble":
        add(clink(rng.uniform(3800, 5200) * (0.85 if slow else 1), 0.06), tv, 0.20 * g, pan)
    else:
        add(knock(rng.uniform(260, 420)), tv, 0.30 * g, pan)
        add(clink(rng.uniform(3000, 4200), 0.05), tv, 0.08 * g, pan)
    cnt += 1
print("used", cnt)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
scale = [60, 62, 64, 65, 67, 69, 71, 72, 74]
for s in plan.SEC:
    tv = 0.0 if s == 0 else plan.video_of_sim(s)
    add(bell(mf(scale[s] + 12), 0.5), tv, 0.10)
for a, b, r in plan.SLOWS:
    if r > 0.45:
        continue
    va, vb = plan.video_of_sim(a), plan.video_of_sim(b)
    env = np.clip((tt - va) / 0.15, 0, 1) * np.clip((vb - tt) / 0.25, 0, 1)
    hum = np.sin(2 * math.pi * 55 * tt) * 0.5 + bp(rng.standard_normal(N), 60, 300) * 2
    L_[:] += hum * env * 0.05; R_[:] += hum * env * 0.05
for k2, m in enumerate((0, 4, 7, 12)):
    add(bell(mf(72 + m), 1.4), plan.T_ANS + 0.08 * k2, 0.14)
# BGM: OpenTracks（旧DOVA）しゃろう「10℃」。assets_bgm/bgm.wav（git に入れない）
_b, _sr = sf.read(R / "assets_bgm/bgm.wav")
_b = _b[int(0.5 * _sr): int(0.5 * _sr) + N]
bgmL = np.zeros(N); bgmR = np.zeros(N); bgmL[: len(_b)] = _b[:, 0]; bgmR[: len(_b)] = _b[:, 1]
BG = float(os.environ.get("BG", "0.13"))
fade_in = np.minimum(1, tt / 0.3)
bgmL *= BG * fade_in; bgmR *= BG * fade_in
mix_ = np.stack([L_, R_], 1)
mix_ /= max(1, np.abs(mix_).max() / 0.9)
fade = np.minimum(1, np.minimum(tt / 0.02, (plan.DURATION - tt) / 0.4))
mix = (mix_ + np.stack([bgmL, bgmR], 1)) * fade[:, None]
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / ("audio/out/sfx.wav" if BG == 0 else "audio/out/mix.wav"), mix, SR)
print("ok", plan.DURATION)
