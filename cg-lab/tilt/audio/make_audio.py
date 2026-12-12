"""無声版の音: 物の音が主役 → audio/out/mix.wav（時間軸は plan.py）
- クランクを回すカチカチ（0.5°ごと）、すべり出しの「ズッ」とこすれる音（材質ごと）、止めに当たるコン。
- 最後の消しゴムがすべったら上昇チャイム。BGMは小さなパッドと、じりじり上がる緊張音だけ。"""
import math, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(7)
L_ = np.zeros(N); R_ = np.zeros(N)
def add(sig, at, g=1.0, pan=0.0):
    i = int(at * SR)
    if i >= N or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[: N - i]
    L_[i:i + len(sig)] += sig * g * math.cos((pan + 1) * math.pi / 4)
    R_[i:i + len(sig)] += sig * g * math.sin((pan + 1) * math.pi / 4)
bp = lambda x, lo, hi: sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)
def knock(f0, d=0.35, bright=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for m, g, tau in ((1.0, 1.0, 0.05), (2.3, 0.5, 0.03), (4.1, 0.3 * bright, 0.015), (6.7, 0.2 * bright, 0.008)):
        x += g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau)
    x += 0.5 * bp(rng.standard_normal(n), 300, 3000) * np.exp(-t / 0.006)
    return x / np.abs(x).max()
def click():
    n = int(0.03 * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 1800, 7000) * np.exp(-t / 0.003) + 0.4 * np.sin(2 * math.pi * 2400 * t) * np.exp(-t / 0.004)
    return x / np.abs(x).max()
def bell(f0, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.5), (2.76, 0.4, 0.2), (5.4, 0.2, 0.08)))
    return x / np.abs(x).max()
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
# クランクのカチカチ
last = 0
for k in range(int(plan.DURATION * 200)):
    t = k / 200
    q = int(plan.theta_deg(t) / 0.5)
    if q > last:
        add(click(), t, 0.10, -0.4); last = q
# すべり
TONE = {"ice": (2500, 9000, 0.10), "phone": (900, 5000, 0.16), "wood": (250, 1800, 0.30), "eraser": (150, 1200, 0.34)}
scale = [64, 67, 71, 76]
for i, it in enumerate(plan.ITEMS):
    name = it[0]; pan = -it[7] * 3
    tr = plan.t_release(i); th, v = plan.t_hit(i)
    lo, hi, g = TONE[name]
    d = th - tr; n = int(d * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / 0.05) * (0.3 + 0.7 * t / d)
    x = bp(rng.standard_normal(n), lo, hi) * env
    if name == "eraser":  # ゴムのビビり
        x *= 1 + 0.6 * np.sign(np.sin(2 * math.pi * 38 * t))
    add(x / np.abs(x).max(), tr, g, pan)
    add(knock(140 + 30 * i, 0.4, 0.5), th, 0.6, pan)
    add(bell(mf(scale[i] + 12)), tr + 0.02, 0.09, pan)
# 最後に上昇チャイム
for k2, m in enumerate((0, 4, 7, 12)):
    add(bell(mf(72 + m), 1.4), plan.T_ANS + 0.08 * k2, 0.14)
tt = np.arange(N) / SR
# BGM: OpenTracks（旧DOVA）しゃろう「2:23 AM」。assets_bgm/bgm.wav（48kHz、git に入れない。/mnt/project-files/tools/otget.sh で取得）
_b, _sr = sf.read(R / "assets_bgm/bgm.wav")
_b = _b[int(0.5 * _sr): int(0.5 * _sr) + N]
bgmL = np.zeros(N); bgmR = np.zeros(N); bgmL[: len(_b)] = _b[:, 0]; bgmR[: len(_b)] = _b[:, 1]
BG = 0.13
bgmL *= BG * np.minimum(1, tt / 0.3); bgmR *= BG * np.minimum(1, tt / 0.3)
# 消しゴムの前、緊張のうなり（14秒〜すべるまで）
tr = plan.t_release(3)
ten = np.sin(2 * math.pi * mf(43) * tt) * 0.02 * np.clip((tt - 13.5) / (tr - 13.5), 0, 1) ** 2 * (tt < tr)
fade = np.minimum(1, np.minimum(tt / 0.02, (plan.DURATION - tt) / 0.4))
mix = np.stack([L_ + bgmL, R_ + bgmR], 1) * fade[:, None]
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix.wav", mix, SR)
print("ok", plan.DURATION)
