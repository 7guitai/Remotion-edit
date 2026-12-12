"""無声版の音: 物の音が主役 → audio/out/mix.wav（時間軸は plan.py。動画の時刻で置く）
- 出てくるポン、床で跳ねるドン（ボールごとの音色）、重なって当たるパンッ、上へ飛ぶヒュッ。
- 4段目は天井でゴンッ（スロー中なので低く長く）。最後に上昇チャイム。BGMは小さなパッドだけ。"""
import math, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(3)
L_ = np.zeros(N); R_ = np.zeros(N)
def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[: N - i]
    L_[i:i + len(sig)] += sig * g * math.cos((pan + 1) * math.pi / 4)
    R_[i:i + len(sig)] += sig * g * math.sin((pan + 1) * math.pi / 4)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
lp = lambda x, f: sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
def thump(f0, d=0.35, ring=0.06, noise=0.5, lo=80, hi=2500):
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.5 * np.exp(-t / 0.01))
    x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / ring)
    x += noise * bp(rng.standard_normal(n), lo, hi) * np.exp(-t / 0.008)
    return x / np.abs(x).max()
def bell(f0, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.5), (2.76, 0.4, 0.2), (5.4, 0.2, 0.08)))
    return x / np.abs(x).max()
def whoosh(d, f0, f1):
    n = int(d * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n); seg = 2048
    for a in range(0, n, seg):
        fc = f0 + (f1 - f0) * a / n
        out[a:a + seg] = bp(x[a:a + seg], fc * 0.6, min(fc * 1.6, 20000))
    env = np.sin(np.pi * t / d) ** 1.5
    return out * env / (np.abs(out).max() + 1e-9)
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
SOUND = {0: dict(f0=70, ring=0.09, noise=0.6, lo=60, hi=900, g=0.75),     # バスケ: ドン
         1: dict(f0=180, ring=0.03, noise=0.7, lo=300, hi=3000, g=0.35),  # テニス: ポコ
         2: dict(f0=520, ring=0.02, noise=0.4, lo=800, hi=6000, g=0.25),  # スーパーボール: ピン
         3: dict(f0=900, ring=0.015, noise=0.5, lo=1500, hi=8000, g=0.22)}  # ピンポン: カッ
scale = [60, 64, 67, 72]
for s in range(4):
    pan = plan.LANE_X[s] * 1.4
    ta = plan.tv_of_ts(plan.T_DROP[s] - plan.APPEAR)
    add(thump(700, 0.12, 0.02, 0.2, 1500, 6000), ta, 0.12, pan)                 # 出てくるポン
    tc = plan.tv_of_ts(plan.T_COL[s])
    add(thump(60, 0.5, 0.12, 0.8, 50, 1200), tc, 0.85, pan)                      # 床にドン
    if s:
        add(thump(300, 0.25, 0.03, 1.0, 500, 7000), tc + 0.004, 0.45, pan)      # 重なって当たるパンッ
        v = plan.chain(s + 1)[-1]
        add(whoosh(0.15 + 0.06 * v, 900, 3500 + 400 * v), tc, 0.10 + 0.02 * s, pan)
    add(bell(mf(scale[s] + 12)), tc + 0.05, 0.08, pan)
    for kind, t, k, v in plan.events(s):
        tv = plan.tv_of_ts(t)
        if kind == "floor":
            p = SOUND[k]
            add(thump(p["f0"], 0.4, p["ring"], p["noise"], p["lo"], p["hi"]), tv, p["g"] * min(1.0, v / 2.5), pan)
        elif kind == "ceil":
            # スロー中の天井ゴンッ：低く長く、少し残響
            x = thump(48, 1.6, 0.45, 1.0, 40, 700)
            rev = lp(rng.standard_normal(int(1.8 * SR)), 500) * np.exp(-np.arange(int(1.8 * SR)) / SR / 0.5)
            add(x, tv, 1.0, pan)
            add(rev / np.abs(rev).max(), tv, 0.12, pan)
# スローに入る直前に吸い込むような音
a, b = plan.TV_A, plan.tv_of_ts(plan.t_ceil())
add(whoosh(b - a + 0.05, 200, 900), a, 0.16)
# 最後に上昇チャイム
T_ANS = plan.TV_B + 1.0
for k2, m in enumerate((0, 4, 7, 12)):
    add(bell(mf(72 + m), 1.4), T_ANS + 0.08 * k2, 0.12)
tt = np.arange(N) / SR
# BGM: OpenTracks（旧DOVA）しゃろう「10℃」。assets_bgm/bgm.wav（48kHz、git に入れない。/mnt/project-files/tools/otget.sh で取得）
_b, _sr = sf.read(R / "assets_bgm/bgm.wav")
_b = _b[int(1.5 * _sr): int(1.5 * _sr) + N]
bgmL = np.zeros(N); bgmR = np.zeros(N); bgmL[: len(_b)] = _b[:, 0]; bgmR[: len(_b)] = _b[:, 1]
BG = 0.13
bgmL *= BG * np.minimum(1, tt / 0.3); bgmR *= BG * np.minimum(1, tt / 0.3)
duck = np.clip(1 - ((tt > plan.TV_A) & (tt < plan.TV_B)) * 0.8, 0, 1)
fade = np.minimum(1, np.minimum(tt / 0.02, (plan.DURATION - tt) / 0.4))
mix = np.stack([L_ + bgmL * duck, R_ + bgmR * duck], 1) * fade[:, None]
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix.wav", mix, SR)
print("ok", plan.DURATION, "ans", T_ANS)
