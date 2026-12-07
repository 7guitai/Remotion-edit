"""音をすべて合成する → audio/out/mix.wav

- 宇宙の空気: ごく低いうなりと、ゆっくり動く風のようなノイズ。
- 音楽: シンセのパッドとチェレスタ風のベル。
  2体（規則正しい）→ 落ち着いた分散和音。放す前 → 低い持続音で緊張を高める。
  3体（カオス）→ 低い脈動と暗い和音の上に、星どうしが近づくたびに鳴る音（シミュレーションから位置・近さを取り出して鳴らす）。
  はじき飛ばされる瞬間 → 大きな衝撃音のあと静かに。8の字 → 明るい和音と、星が8の字の交点を通るたびに鳴るベル（周期的）。
- ナレーション中は音楽と効果音を少し下げる。
"""
import json, math, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

SR = 48000
E = plan.EDIT
DUR = E["duration"]
N = int(DUR * SR)
rng = np.random.default_rng(11)
t_all = np.arange(N) / SR
SCREEN = json.load(open(ROOT / "data" / "screen.json"))


def stereo():
    return np.zeros(N), np.zeros(N)


def add(bufs, sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N:
        return
    sig = sig[: N - max(i, 0)]
    if i < 0:
        sig, i = sig[-i:], 0
    pan = max(-1.0, min(1.0, pan))
    bufs[0][i:i + len(sig)] += sig * math.cos((pan + 1) * math.pi / 4) * gain
    bufs[1][i:i + len(sig)] += sig * math.sin((pan + 1) * math.pi / 4) * gain


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, min(hi, SR / 2 - 100)], "bandpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def norm(x):
    return x / (np.abs(x).max() + 1e-9)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pan_at(tv, i):
    """星 i の画面上の左右の位置 → パン（-1〜1）"""
    f = min(int(tv * 24), len(SCREEN) - 1)
    p = SCREEN[f]["p"]
    if i >= len(p) or p[i] is None:
        return 0.0
    return (p[i][0] - 0.5) * 1.6


# ---------------------------------------------------------------- 楽器
def bell(f, dur=3.0, bright=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * tt) * np.exp(-tt / 1.3)
         + 0.4 * bright * np.sin(2 * math.pi * f * 2.0 * tt) * np.exp(-tt / 0.5)
         + 0.16 * bright * np.sin(2 * math.pi * f * 3.01 * tt) * np.exp(-tt / 0.22)
         + 0.08 * bright * np.sin(2 * math.pi * f * 5.43 * tt) * np.exp(-tt / 0.07))
    return x * np.minimum(1, tt / 0.003)


def pad(freqs, dur, cutoff=1200, att=1.5, rel=1.5, det=0.005):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for d in (1 - det, 1.0, 1 + det):
            ph = rng.random() * 2 * math.pi
            for h in range(1, 8):
                x += np.sin(2 * math.pi * f * d * h * tt + ph * h) / h * 0.25
    x = lp(x, cutoff)
    env = np.minimum(1, tt / att) * np.clip((dur - tt) / rel, 0, 1)
    return x * env


def sub(f, dur, att=0.02, dec=0.6):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    ff = f * (1 + 0.5 * np.exp(-tt / 0.03))
    x = np.sin(2 * math.pi * np.cumsum(ff) / SR)
    return x * np.minimum(1, tt / att) * np.exp(-tt / dec)


def whoosh(dur, f0, f1, q=1.5, shape=1.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n)
    nseg = 32
    for k in range(nseg):
        a, b = k * n // nseg, (k + 1) * n // nseg
        fc = f0 * (f1 / f0) ** (k / (nseg - 1))
        out[a:b] = bp(x, fc / q, fc * q)[a:b]
    env = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** shape
    return norm(out * env)


def swell(dur, f0=200, f1=4000):
    """逆再生のシンバルのように、だんだん大きくなる音"""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = whoosh(dur, f0, f1, 2.0, 0.5) * (tt / dur) ** 3
    return norm(x)


def boom(dur=4.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = sub(52, dur, 0.004, 1.4) * 1.0
    x += 0.6 * lp(rng.standard_normal(n), 180) * np.exp(-tt / 0.5)
    x += 0.25 * bp(rng.standard_normal(n), 800, 5000) * np.exp(-tt / 0.08)
    return norm(x)


# ---------------------------------------------------------------- 音楽
MUS = stereo()
# A: 2体（規則正しい）: D の明るい和音の分散和音を一定のテンポで
A0, A1 = 0.0, E["two"]["to"]
add(MUS, pad([midi(m) for m in (50, 57, 62, 66, 69)], A1 - A0 + 1.0, 1300, 1.2, 1.2), A0, 0.05)
notes = [74, 78, 81, 76, 74, 78, 81, 83]
step = 60 / 88 / 2
k = 0
t = 0.4
while t < A1 - 0.3:
    add(MUS, bell(midi(notes[k % len(notes)]), 2.5, 0.8), t, 0.085 * (1 if k % 2 == 0 else 0.7), -0.4 + 0.8 * ((k * 3) % 5) / 4)
    k += 1
    t += step
# 2体: 星が近づく（近点）たびに柔らかい低い音
s2 = plan.sim("two")
per2 = 2 * math.pi * math.sqrt(1.6 ** 3 / 1.5)
tau = E["two"]["tau0"]
while True:
    # 近点は τ = 半周期 + n·周期（遠点から始めているので）
    n_ = math.ceil((tau - per2 / 2) / per2)
    tp = per2 / 2 + n_ * per2
    tv = E["two"]["from"] + (tp - E["two"]["tau0"]) / E["two"]["rate"]
    if tv >= A1:
        break
    add(MUS, bell(midi(62), 3.0, 0.5), tv, 0.10, 0.0)
    add(MUS, sub(midi(38), 2.0, 0.05, 0.8), tv, 0.10, 0.0)
    tau = tp + 0.1

# B: 放す前: 低い持続音と、だんだん大きくなる音
B0, REL = E["pyth"]["from"], E["pyth"]["release"]
add(MUS, pad([midi(38), midi(45), midi(50)], REL - B0 + 0.8, 500, 1.5, 0.6), B0, 0.09)
add(MUS, pad([midi(62), midi(64), midi(69)], REL - B0, 2200, 3.0, 0.3, 0.008), B0 + 0.5, 0.025)
add(MUS, swell(3.2, 300, 6000), REL - 3.2, 0.10, 0.0)
for k, tk in enumerate(np.arange(B0 + 1.0, REL - 0.2, 60 / 88)):
    add(MUS, sub(midi(26), 0.5, 0.01, 0.15), tk, 0.10 + 0.08 * k / 10, 0.0)

# C〜D: カオス: 低い脈動（88 BPM）と暗い和音（Dm → B♭ → Gm → A）
EJ = E["pyth"]["eject_v"]
CH = [[38, 50, 53, 57], [34, 50, 53, 58], [31, 50, 55, 58], [33, 49, 52, 57]]
bar = 4 * 60 / 88
t = REL
k = 0
while t < EJ - 0.1:
    d = min(bar, EJ - t)
    add(MUS, pad([midi(m) for m in CH[k % 4][1:]], d + 0.6, 900 + 400 * min(1, (t - REL) / 15), 0.4, 0.5), t, 0.045)
    add(MUS, pad([midi(CH[k % 4][0])], d + 0.4, 300, 0.2, 0.4), t, 0.07)
    t += bar
    k += 1
for tk in np.arange(REL, EJ - 0.1, 60 / 88):
    add(MUS, sub(midi(26), 0.45, 0.005, 0.12), tk, 0.16, 0.0)
add(MUS, swell(2.2, 200, 5000), EJ - 2.2, 0.13, 0.0)

# 星どうしが近づくたびに鳴る音（シミュレーションから取り出す）
tvs = np.arange(REL, E["pyth"]["to"], 1 / 96)
D = []
for tv in tvs:
    _, _, p, _ = plan.at(tv)
    D.append([np.linalg.norm(p[0] - p[1]), np.linalg.norm(p[0] - p[2]), np.linalg.norm(p[1] - p[2])])
D = np.array(D)
PAIRS = [(0, 1), (0, 2), (1, 2)]
PENTA = [62, 65, 67, 69, 72, 74, 77, 79, 81]
events = []
for k, (i, j) in enumerate(PAIRS):
    d = D[:, k]
    for n in range(1, len(d) - 1):
        if d[n] < d[n - 1] and d[n] <= d[n + 1] and d[n] < 0.6:
            events.append((tvs[n], i, j, d[n]))
events.sort()
for tv, i, j, d in events:
    pan = (pan_at(tv, i) + pan_at(tv, j)) / 2
    close = min(1.0, 0.08 / max(d, 0.005)) ** 0.5
    if tv < EJ + 0.3:
        m = PENTA[int(rng.integers(0, len(PENTA)))]
        add(MUS, bell(midi(m), 2.6, 1.0), tv, 0.05 + 0.06 * close, pan)
        add(MUS, whoosh(0.7, 500, 3000, 1.6), tv - 0.35, 0.03 + 0.05 * close, pan)
    else:
        # はじき飛ばされた後のペア: 規則正しく小さくなっていく
        fade_ = max(0.0, 1 - (tv - EJ) / 12)
        add(MUS, bell(midi(74 if (i, j) == (1, 2) else 69), 1.6, 0.6), tv, 0.035 * fade_, pan)

# はじき飛ばされる: 衝撃音と、遠ざかる音
add(MUS, boom(4.5), EJ + 0.02, 0.32, 0.0)
add(MUS, whoosh(3.2, 2500, 300, 1.4, 0.7), EJ + 0.05, 0.10, 0.3)
add(MUS, bell(midi(86), 4.0, 1.3), EJ + 0.05, 0.07, 0.4)
# E〜F: 静かな和音（B♭ → F → Gm → D）
t = EJ + 0.6
for k, chd in enumerate([[46, 58, 62, 65], [41, 57, 60, 65], [43, 58, 62, 67], [38, 57, 62, 66]]):
    d = 3.3
    add(MUS, pad([midi(m) for m in chd], d + 1.0, 1100, 1.0, 1.2), t + k * d, 0.05)
# F: これまでの道すじが現れる
add(MUS, whoosh(2.6, 400, 6000, 1.8, 1.0), 42.3, 0.06, 0.0)
for k, m in enumerate([74, 78, 81, 86]):
    add(MUS, bell(midi(m), 3.0, 1.0), 42.6 + k * 0.12, 0.05, -0.4 + k * 0.25)

# G〜H: 8の字: 明るい和音（D → Bm → G → A）と、星が交点を通るたびのベル
G0 = E["eight"]["from"]
t = G0
for k, chd in enumerate([[38, 62, 66, 69, 73], [35, 62, 66, 69, 71], [31, 62, 66, 67, 71], [33, 61, 64, 69, 73]] * 2):
    d = 60 / 88 * 4 * 1.25
    if t > DUR - 0.5:
        break
    add(MUS, pad([midi(m) for m in chd[1:]], min(d + 1.0, DUR - t), 1500, 0.8, 1.0), t, 0.042)
    add(MUS, pad([midi(chd[0])], min(d + 0.6, DUR - t), 350, 0.3, 0.6), t, 0.06)
    t += d
# 交点（原点）を通る瞬間: x の符号が変わるとき（星ごとに音の高さを変える）
tvs8 = np.arange(G0, DUR, 1 / 96)
P8 = np.array([plan.at(tv)[2] for tv in tvs8])
SEQ = [[74, 78, 81], [76, 81, 85], [78, 81, 86]]
cnt = 0
for i in range(3):
    pass
cross = []
for i in range(3):
    x = P8[:, i, 0]
    for n in range(1, len(x)):
        if x[n - 1] * x[n] < 0 and abs(P8[n, i, 1]) < 0.3:
            cross.append((tvs8[n], i))
cross.sort()
for k, (tv, i) in enumerate(cross):
    m = SEQ[(k // 3) % 3][i]
    add(MUS, bell(midi(m), 2.8, 0.9), tv, 0.075, pan_at(tv, i))
# 終わり: D の和音
for k, m in enumerate([62, 66, 69, 74, 78, 81]):
    add(MUS, bell(midi(m), 4.0, 1.0), 62.2 + k * 0.08, 0.06, -0.5 + k * 0.2)

# ---------------------------------------------------------------- 宇宙の空気
amb = lp(rng.standard_normal(N), 220) * 0.6 + bp(rng.standard_normal(N), 300, 1200) * 0.15
amb *= 0.7 + 0.3 * np.sin(2 * math.pi * t_all / 9.0)
amb = norm(amb)
drone = sum(np.sin(2 * math.pi * midi(26) * h * t_all + h) / h for h in (1, 2, 3)) * (0.6 + 0.4 * np.sin(2 * math.pi * t_all / 13))
drone = norm(lp(drone, 200))

# ---------------------------------------------------------------- ナレーション
VO = stereo()
duck = np.ones(N)
dur = json.load(open(ROOT / "audio" / "voice" / "durations.json"))
for ln in E["narration"]:
    x, sr = sf.read(ROOT / "audio" / "voice" / f"{ln['id']}.wav")
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        from scipy.signal import resample_poly
        x = resample_poly(x, SR, sr)
    add(VO, x, ln["at"], 0.9, 0.0)
    a, b = int(ln["at"] * SR), int((ln["at"] + dur[ln["id"]]) * SR)
    duck[max(0, a - 2400):b + 4800] = 0.5
duck = np.convolve(duck, np.ones(9600) / 9600, "same")

# ---------------------------------------------------------------- 残響（広い空間）
ir_n = int(3.2 * SR)
it = np.arange(ir_n) / SR
irs = []
for k in range(2):
    ir = rng.standard_normal(ir_n) * np.exp(-it / (2.4 / 6.9))
    ir = lp(ir, 4500) * np.minimum(1, it / 0.02)
    ir[: int(0.02 * SR)] = 0
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
MG = 0.36
dryL, dryR = MUS[0] * MG * duck, MUS[1] * MG * duck
wetL = fftconvolve(dryL, irs[0])[:N] * 0.38
wetR = fftconvolve(dryR, irs[1])[:N] * 0.38
mixL = dryL + wetL + VO[0] + amb * 0.010 + drone * 0.012
mixR = dryR + wetR + VO[1] + np.roll(amb, 7919) * 0.010 + drone * 0.012
mix = np.stack([mixL, mixR], axis=1)
k = np.clip((DUR - t_all) / 1.0, 0, 1) * np.clip(t_all / 0.3, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.89
print("peak MUS", round(np.abs(MUS[0]).max(), 3), "VO", round(np.abs(VO[0]).max(), 3), "events", len(events), "cross", len(cross))

out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
print("ok", out / "mix.wav")
