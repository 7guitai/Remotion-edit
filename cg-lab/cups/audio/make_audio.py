"""無声版の音: 物の音が主役 → audio/out/mix.wav（BG=0 なら sfx.wav）。時間軸は plan.py。
- 段の頭のポン（段ごとに音程が上がる）、板が紙コップにのるコトッ、紙がきしむミシミシ、つぶれるグシャッ（紙のバリバリ）、
  鉄の円盤が机に落ちるドスン＋鉄の響き。耐える段はミシッと鳴って静かになる。最後に上昇チャイム。スロー区間は低いうなり。"""
import math, os, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(17)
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
lp = lambda x, hi: sosfilt(butter(2, hi, "lowpass", fs=SR, output="sos"), x)
norm = lambda x: x / (np.abs(x).max() + 1e-9)


def knock(f0, d=0.35, bright=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for m, g, tau in ((1.0, 1.0, 0.06), (2.3, 0.5, 0.03), (4.1, 0.3 * bright, 0.015), (6.7, 0.2 * bright, 0.008)):
        x += g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau)
    x += 0.5 * bp(rng.standard_normal(n), 200, 3000) * np.exp(-t / 0.006)
    return norm(x)


def iron(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(sum(g * np.sin(2 * math.pi * f * t) * np.exp(-t / tau) for f, g, tau in ((410, 1, 0.3), (1130, 0.5, 0.18), (2240, 0.3, 0.09), (3570, 0.15, 0.05))))


def thud(d=0.6):
    """ドスン: 低い衝撃（重い鉄が机に）"""
    n = int(d * SR); t = np.arange(n) / SR
    f = 55 + 40 * np.exp(-t / 0.03)
    x = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
    x += 0.7 * lp(rng.standard_normal(n), 900) * np.exp(-t / 0.03)
    return norm(x)


def bell(f0, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.5), (2.76, 0.4, 0.2), (5.4, 0.2, 0.08))))


def whoosh(d=0.15):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(bp(rng.standard_normal(n), 300, 2000) * np.sin(math.pi * t / d) ** 2)


def crinkle(d, dens=180, lo=1200, hi=9000):
    """紙のバリバリ: 細かいパチパチの粒"""
    n = int(d * SR); x = np.zeros(n)
    k = int(dens * d)
    for _ in range(k):
        i = rng.integers(0, max(1, n - 400))
        L = rng.integers(60, 400)
        g = rng.uniform(0.2, 1.0)
        x[i:i + L] += g * rng.standard_normal(L) * np.exp(-np.arange(L) / (L / 4))
    return norm(bp(x, lo, hi))


def creak(d, f0=180):
    """ミシミシ: 紙の筒がきしむ（ざらついた低いきしみ）"""
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.15 * np.sin(2 * math.pi * 3 * t))
    ph = 2 * math.pi * np.cumsum(f) / SR
    am = (np.sin(2 * math.pi * 23 * t) > 0.3) * 1.0
    x = (np.sin(ph) + 0.5 * np.sin(2.7 * ph)) * lp(am, 200) + 0.3 * crinkle(d, 40, 800, 4000)
    return norm(x * np.sin(math.pi * np.minimum(1, t / d)) )


mf = lambda m: 440 * 2 ** ((m - 69) / 12)
steps = [60, 62, 64, 67]
EV = plan.events()
for i, (s, e) in enumerate(zip(plan.STAGES, EV)):
    t0 = s["t0"]
    slow = s["slow"]
    add(bell(mf(steps[i] + 12), 0.5), t0, 0.10)
    add(whoosh(0.12), t0, 0.05)
    add(knock(140, 0.3, 0.6), e["t_contact"], 0.45)            # 板がのるコトッ
    for k in range(s["n"]):
        add(knock(rng.uniform(900, 1400), 0.06, 0.9), e["t_contact"] + rng.uniform(0, 0.02), 0.06, rng.uniform(-0.5, 0.5))
    if e["t_break"] is not None:
        dur = max(0.08, e["t_break"] - e["t_contact"])
        add(creak(dur, 160 + 20 * i), e["t_contact"] + 0.02, 0.22)
        dcr = e["t_table"] - e["t_break"]
        add(crinkle(dcr + 0.25, 260 if slow else 380), e["t_break"], 0.65)
        add(crinkle(0.5, 120, 600, 3000), e["t_break"] + dcr * 0.6, 0.35)
        add(thud(0.7), e["t_table"], 1.0)
        add(iron(1.3), e["t_table"], 0.22)
        add(knock(70, 0.4, 0.3), e["t_table"] + 0.05, 0.3)
    else:
        add(creak(0.9, 150), e["t_contact"] + 0.02, 0.20)
        add(knock(220, 0.2, 0.4), e["t_contact"] + 0.05, 0.15)
    if slow:
        a, b = t0 + slow[0], t0 + slow[1]
        env = np.clip((tt - a) / 0.15, 0, 1) * np.clip((b - tt) / 0.25, 0, 1)
        hum = np.sin(2 * math.pi * 55 * tt) * 0.5 + bp(rng.standard_normal(N), 60, 300) * 2
        L_[:] += hum * env * 0.05; R_[:] += hum * env * 0.05
for k2, m in enumerate((0, 4, 7, 12)):
    add(bell(mf(72 + m), 1.4), plan.T_ANS + 0.08 * k2, 0.14)
# BGM: OpenTracks（旧DOVA）しゃろう「2:23 AM」。assets_bgm/bgm.wav（git に入れない。/mnt/project-files/tools/otget.sh で取得）
_b, _sr = sf.read(R / "assets_bgm/bgm.wav")
_b = _b[int(0.5 * _sr): int(0.5 * _sr) + N]
bgmL = np.zeros(N); bgmR = np.zeros(N); bgmL[: len(_b)] = _b[:, 0]; bgmR[: len(_b)] = _b[:, 1]
BG = float(os.environ.get("BG", "0.13"))
fade_in = np.minimum(1, tt / 0.3)
bgmL *= BG * fade_in; bgmR *= BG * fade_in
fade = np.minimum(1, np.minimum(tt / 0.02, (plan.DURATION - tt) / 0.4))
mix = np.stack([L_ + bgmL, R_ + bgmR], 1) * fade[:, None]
mix /= max(1, np.abs(mix).max() / 0.95)
(R / "audio/out").mkdir(parents=True, exist_ok=True)
sf.write(R / ("audio/out/sfx.wav" if BG == 0 else "audio/out/mix.wav"), mix, SR)
print("ok", plan.DURATION)
