"""無声版の音: 物の音が主役 → audio/out/mix.wav（時間軸は plan.py）
- 段の頭のポン（段ごとに音程が上がる）、球が落ちる風切り、ティッシュに当たるボスッ、破れるビリッ（枚数が多いほど長く低い）、
  びんの底に当たるコーン＋ガラスの響き。スローの間は低いうねり。16枚で受け止めたらボフッ→上昇チャイム。"""
import math, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(12)
L_ = np.zeros(N); R_ = np.zeros(N)
def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[: N - i]
    L_[i:i + len(sig)] += sig * g * math.cos((pan + 1) * math.pi / 4)
    R_[i:i + len(sig)] += sig * g * math.sin((pan + 1) * math.pi / 4)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
norm = lambda x: x / (np.abs(x).max() + 1e-9)
def thump(f0=110, d=0.25):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * math.pi * f0 * t * (1 - 0.3 * t / d)) * np.exp(-t / 0.05) + 0.6 * bp(rng.standard_normal(n), 150, 1500) * np.exp(-t / 0.02)
    return norm(x)
def rip(d=0.15, lo=800, hi=9000):
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), lo, hi)
    grain = (rng.random(n) < 0.02).astype(float)
    grain = np.convolve(grain, np.exp(-np.arange(200) / 30), "same")
    env = np.minimum(1, t / 0.01) * np.exp(-t / (d * 0.6))
    return norm(x * (0.4 + grain) * env)
def glass(d=1.6):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(g * np.sin(2 * math.pi * f * t) * np.exp(-t / tau) for f, g, tau in ((1320, 1, 0.5), (2290, 0.7, 0.35), (3770, 0.5, 0.22), (5410, 0.3, 0.12), (7650, 0.15, 0.06)))
    x += 0.5 * bp(rng.standard_normal(n), 2000, 10000) * np.exp(-t / 0.004)
    return norm(x)
def bell(f0, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.5), (2.76, 0.4, 0.2), (5.4, 0.2, 0.08)))
    return norm(x)
def whoosh(d=0.3):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(bp(rng.standard_normal(n), 400, 3000) * (t / d) ** 2)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
steps = [60, 62, 64, 67, 72]
tt = np.arange(N) / SR
drone = np.zeros(N)
for i, s in enumerate(plan.STAGES):
    t0 = s["t0"]; n = s["n"]
    add(bell(mf(steps[i] + 12), 0.5), t0 + 0.0, 0.10)
    tc = plan.t_contact(i)
    add(whoosh(max(0.1, tc - t0)), t0, 0.06)
    add(thump(150 - 4 * n, 0.3), tc, 0.25 + 0.03 * math.log2(n + 1))
    # スローの間のうねり
    u1, u2, k = plan._win(i)
    a_ = t0 + u1; b_ = t0 + u1 + (u2 - u1) / k
    m_ = (tt > a_) & (tt < b_ + 0.3)
    drone += m_ * np.sin(2 * math.pi * 55 * tt) * 0.05 * np.clip((tt - a_) / 0.15, 0, 1) * np.clip((b_ + 0.3 - tt) / 0.3, 0, 1)
    ttr = plan.t_tear(i)
    if ttr is not None:
        add(rip(0.12 + 0.05 * math.log2(n), 600 if n >= 8 else 1200, 9000), ttr, 0.8)
        for b, vz in plan.bounces(i):
            if b > ttr and vz > 0.05:
                add(glass(1.4), b, min(0.55, 0.25 + 0.25 * vz))
                add(thump(220, 0.12), b, min(0.3, 0.3 * vz))
# 16枚: ボフッと受け止めて上昇チャイム
tc4 = plan.t_contact(4)
add(thump(80, 0.5), tc4 + 0.05, 0.5)
for k2, m in enumerate((0, 4, 7, 12)):
    add(bell(mf(72 + m), 1.4), plan.T_ANS + 0.08 * k2, 0.14)
# BGM: OpenTracks（旧DOVA）しゃろう「10℃」。assets_bgm/bgm.wav（48kHz、git に入れない。/mnt/project-files/tools/otget.sh で取得）
_b, _sr = sf.read(R / "assets_bgm/bgm.wav")
_b = _b[int(1.5 * _sr): int(1.5 * _sr) + N]
pad = np.zeros(N); pad[: len(_b)] = _b.mean(1) * 0.0
bgmL = np.zeros(N); bgmR = np.zeros(N); bgmL[: len(_b)] = _b[:, 0]; bgmR[: len(_b)] = _b[:, 1]
BG = float(__import__("os").environ.get("BG", "0.13"))
fade_in = np.minimum(1, tt / 0.3)
bgmL *= BG * fade_in; bgmR *= BG * fade_in
fade = np.minimum(1, np.minimum(tt / 0.02, (plan.DURATION - tt) / 0.4))
mix = np.stack([L_ + bgmL, R_ + bgmR], 1) * fade[:, None]
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / ("audio/out/sfx.wav" if BG == 0 else "audio/out/mix.wav"), mix, SR)
print("ok", plan.DURATION)
