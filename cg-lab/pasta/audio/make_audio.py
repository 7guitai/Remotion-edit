"""無声版の音: 物の音が主役 → audio/out/mix.wav（時間軸は plan.py）
- 段の頭のポン（段ごとに音程が上がる）、おもりがパスタに乗るコッ、折れるパキッ（本数が多いほど細かいヒビが重なる）、
  机に落ちるゴトン＋真ちゅうの響き、破片がカラカラ。耐えている間のミシミシ。最後に上昇チャイム。"""
import math, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(11)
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
def knock(f0, d=0.35, bright=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for m, g, tau in ((1.0, 1.0, 0.06), (2.3, 0.5, 0.03), (4.1, 0.3 * bright, 0.015), (6.7, 0.2 * bright, 0.008)):
        x += g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau)
    x += 0.5 * bp(rng.standard_normal(n), 200, 3000) * np.exp(-t / 0.006)
    return norm(x)
def crack(d=0.025, lo=1500, hi=12000):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(bp(rng.standard_normal(n), lo, hi) * np.exp(-t / (d / 5)))
def brass(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(g * np.sin(2 * math.pi * f * t) * np.exp(-t / tau) for f, g, tau in ((1870, 1, 0.25), (3120, 0.6, 0.15), (4410, 0.4, 0.09), (6050, 0.2, 0.05)))
    return norm(x)
def bell(f0, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.5), (2.76, 0.4, 0.2), (5.4, 0.2, 0.08)))
    return norm(x)
def whoosh(d=0.15):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(bp(rng.standard_normal(n), 300, 2000) * np.sin(math.pi * t / d) ** 2)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
steps = [60, 62, 64, 67, 72]
for i, s in enumerate(plan.STAGES):
    t0 = s["t0"]; n = s["n"]
    add(bell(mf(steps[i] + 12), 0.5), t0 + 0.0, 0.10)
    add(whoosh(0.12), t0, 0.05)
    tl = plan.t_land(i)
    add(knock(420, 0.2, 0.9), tl, 0.35)
    tb = plan.t_break(i)
    hold_end = tb if tb is not None else plan.DURATION
    # ミシミシ（耐えている間。後半ほど密に）
    if hold_end - tl > 0.3:
        tt = tl + 0.1
        while tt < hold_end - 0.03:
            q = (tt - tl) / max(0.3, hold_end - tl)
            add(crack(0.012, 2500, 9000), tt, 0.05 + 0.12 * q * (tb is not None), rng.uniform(-0.3, 0.3))
            dt = (0.35 - 0.28 * q) if tb is not None else rng.uniform(0.5, 1.4)
            tt += dt * rng.uniform(0.5, 1.4)
    if tb is not None:
        # パキッ（本数ぶんのヒビを 0〜40ms に散らす）
        for k in range(max(1, min(n, 12))):
            add(crack(0.03, 1200, 14000), tb + rng.uniform(0, 0.012 + 0.002 * n), 0.9 / math.sqrt(min(n, 12)) + 0.15, rng.uniform(-0.4, 0.4))
        add(knock(900, 0.08, 1.0), tb, 0.25)
        tt_ = plan.weight_land_table(i)
        add(knock(85, 0.5, 0.4), tt_, 0.9)
        add(brass(1.0), tt_, 0.12)
        add(knock(85, 0.3, 0.4), tt_ + 0.06, 0.15)
        # 破片がカラカラ
        for k in range(3 + min(n, 8)):
            add(knock(rng.uniform(1800, 3200), 0.05, 1.0), tb + 0.3 + rng.uniform(0, 0.25), 0.07, rng.uniform(-0.6, 0.6))
# 20本の緊張（着地〜折れるまで上がっていくうなり）
tt = np.arange(N) / SR
tl3, tb3 = plan.t_land(3), plan.t_break(3)
ten = np.sin(2 * math.pi * mf(43) * tt) * 0.025 * np.clip((tt - tl3) / (tb3 - tl3), 0, 1) ** 2 * (tt < tb3) * (tt > tl3)
tl4 = plan.t_land(4)
ten += np.sin(2 * math.pi * mf(45) * tt) * 0.02 * np.clip((tt - tl4) / 2.5, 0, 1) * (tt < plan.T_ANS)
for k2, m in enumerate((0, 4, 7, 12)):
    add(bell(mf(72 + m), 1.4), plan.T_ANS + 0.08 * k2, 0.14)
# BGM: OpenTracks（旧DOVA）しゃろう「2:23 AM」。assets_bgm/bgm.wav（48kHz、git に入れない。/mnt/project-files/tools/otget.sh で取得）
_b, _sr = sf.read(R / "assets_bgm/bgm.wav")
_b = _b[int(0.5 * _sr): int(0.5 * _sr) + N]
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
