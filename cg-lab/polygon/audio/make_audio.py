"""無声版の音: 物の音が主役 → audio/out/mix.wav（時間軸は plan.py）
- 真ちゅうが板に落ちるコン（段階ごとに音程が上がる）、多角形の角が当たるコトコト、円板のころころ、止めに当たるカン。
- 転がったら短い上昇チャイム。BGMは小さなパッドだけ。"""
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
lp = lambda x, f: sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)
def knock(f0, d=0.35, bright=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for m, g, tau in ((1.0, 1.0, 0.05), (2.3, 0.5, 0.03), (4.1, 0.3 * bright, 0.015), (6.7, 0.2 * bright, 0.008)):
        x += g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau)
    x += 0.5 * bp(rng.standard_normal(n), 300, 3000) * np.exp(-t / 0.006)
    return x / np.abs(x).max()
def bell(f0, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.5), (2.76, 0.4, 0.2), (5.4, 0.2, 0.08)))
    return x / np.abs(x).max()
mf = lambda m: 440 * 2 ** ((m - 69) / 12)
scale = [60, 62, 64, 67, 69, 72, 74, 76]
for i, n in enumerate(plan.SIDES):
    land = plan.T_DROP[i] + plan.FALL
    pan = -plan.LANES[i] * 3
    add(knock(180 + 25 * i, bright=0.6), land, 0.55, pan)
    add(bell(mf(scale[i] + 12)), land + 0.02, 0.10, pan)
    if not plan.rolls(n):
        add(knock(260 + 25 * i, 0.2), land + 0.25, 0.18, pan)   # ぐらっと戻る
        continue
    for tk in plan.ticks(i):
        add(knock(420 + 40 * i, 0.15, 0.8), tk, 0.16, pan)
    te = plan.t_end(i)
    if n == 0:
        d = te - land
        k = int(d * SR); t = np.arange(k) / SR
        x = bp(rng.standard_normal(k), 200, 1800) * (t / d) ** 0.7 * (0.8 + 0.2 * np.sin(2 * math.pi * 31 * t * (t / d)))
        add(x / np.abs(x).max(), land, 0.22, pan)
    add(knock(140, 0.5, 0.4), te, 0.6, pan)
    for k2, m in enumerate((0, 4, 7)):
        add(bell(mf(scale[i] + 12 + m)), te + 0.05 + 0.07 * k2, 0.10, pan)
# 小さなパッド
tt = np.arange(N) / SR
# BGM: OpenTracks（旧DOVA）しゃろう「10℃」。assets_bgm/bgm.wav（48kHz、git に入れない。/mnt/project-files/tools/otget.sh で取得）
_b, _sr = sf.read(R / "assets_bgm/bgm.wav")
_b = _b[int(1.5 * _sr): int(1.5 * _sr) + N]
bgmL = np.zeros(N); bgmR = np.zeros(N); bgmL[: len(_b)] = _b[:, 0]; bgmR[: len(_b)] = _b[:, 1]
BG = 0.13
bgmL *= BG * np.minimum(1, tt / 0.3); bgmR *= BG * np.minimum(1, tt / 0.3)
fade = np.minimum(1, np.minimum(tt / 0.02, (plan.DURATION - tt) / 0.4))
mix = np.stack([L_ + bgmL, R_ + bgmR], 1) * fade[:, None]
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / "audio/out/mix.wav", mix, SR)
print("ok", plan.DURATION)
