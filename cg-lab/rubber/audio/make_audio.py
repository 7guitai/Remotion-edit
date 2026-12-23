"""無声版の音: 物の音が主役 → audio/out/mix.wav（BG=0 なら sfx.wav）。時間軸は plan.py。
- 段の頭のポン（段ごとに音程が上がる）と、手をはなすシュッ。輪ゴムが張るビヨン、伸びる間のキュー、切れるバチン、
  おもりが机に落ちるゴトン＋真ちゅうの響き。耐える段は、はずむたびにビヨン。最後に上昇チャイム。スロー区間は低いうなり。"""
import math, os, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
import plan
SR = 48000
N = int(plan.DURATION * SR)
rng = np.random.default_rng(13)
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


def knock(f0, d=0.35, bright=0.5):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.zeros(n)
    for m, g, tau in ((1.0, 1.0, 0.06), (2.3, 0.5, 0.03), (4.1, 0.3 * bright, 0.015), (6.7, 0.2 * bright, 0.008)):
        x += g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau)
    x += 0.5 * bp(rng.standard_normal(n), 200, 3000) * np.exp(-t / 0.006)
    return norm(x)


def brass(d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(sum(g * np.sin(2 * math.pi * f * t) * np.exp(-t / tau) for f, g, tau in ((1870, 1, 0.25), (3120, 0.6, 0.15), (4410, 0.4, 0.09), (6050, 0.2, 0.05))))


def bell(f0, d=0.9):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(sum(g * np.sin(2 * math.pi * f0 * m * t) * np.exp(-t / tau) for m, g, tau in ((1, 1, 0.5), (2.76, 0.4, 0.2), (5.4, 0.2, 0.08))))


def whoosh(d=0.15):
    n = int(d * SR); t = np.arange(n) / SR
    return norm(bp(rng.standard_normal(n), 300, 2000) * np.sin(math.pi * t / d) ** 2)


def twang(f0=95, d=0.45, bend=0.25):
    """輪ゴムのビヨン: 低い弦の音が少し上がって消える"""
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 * (1 + bend * (1 - np.exp(-t / 0.05)))
    ph = 2 * math.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.exp(-t / 0.12)
    x += 0.3 * bp(rng.standard_normal(n), 400, 2500) * np.exp(-t / 0.01)
    return norm(x)


def squeak(d=0.3, f0=900, f1=1600):
    """伸びるときのキュー（ゴムがこすれる）"""
    n = int(d * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * t / d
    ph = 2 * math.pi * np.cumsum(f) / SR
    am = 0.5 + 0.5 * np.sin(2 * math.pi * 38 * t) ** 2
    x = np.sin(ph) * am * np.sin(math.pi * t / d) + 0.3 * bp(rng.standard_normal(n), 1500, 5000) * np.sin(math.pi * t / d)
    return norm(x)


def snap(d=0.12):
    """バチン: 鋭いクラック＋ムチの音"""
    n = int(d * SR); t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 800, 12000) * np.exp(-t / 0.004)
    x += 0.6 * bp(rng.standard_normal(n), 2000, 9000) * np.exp(-t / 0.03) * (t > 0.008)
    x += 0.5 * np.sin(2 * math.pi * 180 * t) * np.exp(-t / 0.02)
    return norm(x)


mf = lambda m: 440 * 2 ** ((m - 69) / 12)
steps = [60, 62, 64, 67]
EV = plan.events()
for i, (s, e) in enumerate(zip(plan.STAGES, EV)):
    t0 = s["t0"]
    slow = s["slow"]
    add(bell(mf(steps[i] + 12), 0.5), t0, 0.10)
    add(whoosh(0.12), t0, 0.06)
    add(twang(92 + 6 * i, 0.5), e["t_taut"], 0.32, 0.1)
    if e["t_break"] is not None:
        # 伸びる間のキュー → バチン → ゴトン
        dur = max(0.05, e["t_break"] - e["t_taut"])
        add(squeak(dur, 800, 1500 + 200 * i), e["t_taut"], 0.10)
        for k in range(s["n"]):
            add(snap(), e["t_break"] + k * 0.006, 0.75 / math.sqrt(s["n"]), rng.uniform(-0.3, 0.3))
        for k in range(2 * s["n"]):
            add(knock(rng.uniform(2200, 3600), 0.04, 1.0), e["t_break"] + 0.02 + rng.uniform(0, 0.08), 0.05, rng.uniform(-0.6, 0.6))
        if e["t_table"] is not None:
            add(knock(85, 0.5, 0.4), e["t_table"], 0.9)
            add(brass(1.0), e["t_table"], 0.12)
            add(knock(85, 0.3, 0.4), e["t_table"] + 0.07, 0.15)
    else:
        # 一番伸びるまでキュー（スローなので長い）、はずむたびにビヨン
        add(squeak(e["t_max"] - e["t_taut"], 700, 1300), e["t_taut"], 0.12)
        tr = plan.SIMS[i]["tr"]
        x_prev, taut = 0.0, True
        for k in range(0, len(tr), 20):
            tau, z, v = tr[k]
            x = plan.stretch(z)
            if x > 0 and not taut:
                tv = plan.t_video(i, tau)
                if tv < plan.DURATION - 0.2 and tv > e["t_max"]:
                    add(twang(98, 0.4, 0.15), tv, 0.18 * math.exp(-(tv - e["t_max"]) / 3), 0.1)
            taut = x > 0
    if slow:
        a, b = t0 + slow[0], t0 + slow[1]
        env = np.clip((tt - a) / 0.15, 0, 1) * np.clip((b - tt) / 0.25, 0, 1)
        hum = np.sin(2 * math.pi * 55 * tt) * 0.5 + bp(rng.standard_normal(N), 60, 300) * 2
        L_[:] += hum * env * 0.05; R_[:] += hum * env * 0.05
for k2, m in enumerate((0, 4, 7, 12)):
    add(bell(mf(72 + m), 1.4), plan.T_ANS + 0.08 * k2, 0.14)
# BGM: OpenTracks（旧DOVA）しゃろう「2:23 AM」。assets_bgm/bgm.wav（git に入れない。bash .agents/prepare.sh zatsugaku で取得）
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
