"""音をすべて合成する → audio/out/mix.wav, render/bundle/mix.m4a

- 音楽: オルゴールのような音の、ゆっくりしたアルペジオ（F→Am→B♭→C）。カットに合わせて濃さを変える。
  F_near で近づくところは上がっていく音とフィルターで盛り上げ、「大きく、ふつうの向きに」で明るい和音。
- 効果音: スプーンが回るときのシュッ＋陶器のふちに当たるカチッ＋金属の響き、文字が出るときのポン、
  図の光の線が引かれるときのきらっとした音、窓の外の小鳥、部屋の空気。ナレーション中は少し下げる。
"""
import json, math, subprocess, sys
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
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR


def stereo():
    return np.zeros(N), np.zeros(N)


def add(bufs, sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N:
        return
    sig = sig[: N - max(i, 0)]
    if i < 0:
        sig, i = sig[-i:], 0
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


# ---------------------------------------------------------------- 楽器
def musicbox(f, dur=2.2, bright=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * tt) * np.exp(-tt / 0.9)
         + 0.35 * bright * np.sin(2 * math.pi * f * 2.0 * tt) * np.exp(-tt / 0.35)
         + 0.18 * bright * np.sin(2 * math.pi * f * 5.4 * tt) * np.exp(-tt / 0.08)
         + 0.10 * np.sin(2 * math.pi * f * 3.0 * tt) * np.exp(-tt / 0.25))
    x *= np.minimum(1, tt / 0.002)
    return x


def pluck_bass(f, dur=2.4):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = np.sin(2 * math.pi * f * tt) + 0.25 * np.sin(2 * math.pi * 2 * f * tt) * np.exp(-tt / 0.2)
    return x * np.exp(-tt / 0.9) * np.minimum(1, tt / 0.008)


def pad_tone(freqs, dur, cutoff=1400, fade=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for det in (0.996, 1.0, 1.004):
            ph = rng.random() * 2 * math.pi
            # のこぎり波を数本の倍音で
            for h in range(1, 7):
                x += np.sin(2 * math.pi * f * det * h * tt + ph * h) / h * 0.3
    x = lp(x, cutoff)
    env = np.minimum(1, tt / fade) * np.minimum(1, (dur - tt) / fade)
    return x * env


# ---------------------------------------------------------------- 音楽
MUS = stereo()
BPM = 92
BEAT = 60 / BPM
BAR = 4 * BEAT
# F, Am, B♭, C（ルート, 和音の音）
CHORDS = [(53, [65, 69, 72, 77]), (57, [64, 69, 72, 76]), (58, [62, 65, 70, 74]), (60, [64, 67, 72, 76])]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]


def section(t0, t1, density, gain, bass=True, padg=0.0, bright=1.0, start_bar=0):
    """t0〜t1 にアルペジオを並べる（density: 1拍あたりの音の数 1 or 2）"""
    t = t0
    bar = start_bar
    while t < t1 - 0.05:
        root, notes = CHORDS[bar % 4]
        if bass:
            add(MUS, pluck_bass(midi(root - 12)), t, gain * 0.55, 0.0)
        steps = int(4 * density)
        for k in range(steps):
            tk = t + k * BEAT / density
            if tk >= t1 - 0.05:
                break
            m = notes[ARP[k % len(ARP)]] + 12
            add(MUS, musicbox(midi(m), bright=bright), tk + rng.normal(0, 0.004), gain * (0.5 if k % 2 else 0.62),
                -0.35 + 0.7 * ((k * 3) % 5) / 4)
        if padg:
            add(MUS, pad_tone([midi(n) for n in notes[:3]], min(BAR, t1 - t) + 0.6, 1100, 0.5), t, padg, 0.0)
        t += BAR
        bar += 1


# A〜C: ふしぎな感じ（まばらな音）
section(0.0, 10.0, 0.5, 0.11, bass=False, padg=0.010)
section(10.0, 17.2, 1, 0.10, bass=True, padg=0.010, start_bar=2)
# D〜E: 説明（ていねいに刻む）
section(17.2, 40.2, 1, 0.085, bass=True, padg=0.008)
# F: 近づく前（静かに）
section(40.2, 43.0, 0.5, 0.08, bass=False, padg=0.008)
# 近づく: 上がっていく音
t = 43.0
m = 72
while t < 48.0:
    add(MUS, musicbox(midi(m), 1.2, 0.8), t, 0.09, 0.2 * math.sin(t * 3))
    m += 1
    t += max(0.12, 0.42 - (t - 43.0) * 0.06)
# 近づくときの盛り上がり（フィルターが開いていく和音）
n = int(5.2 * SR)
tt = np.arange(n) / SR
sw = pad_tone([midi(53), midi(60), midi(65), midi(69)], 5.2, 5000, 0.3)
sw = sosfilt(butter(2, 600, "lowpass", fs=SR, output="sos"), sw) * (tt / 5.2) ** 2 + hp(sw, 1500) * (tt / 5.2) ** 3 * 0.6
add(MUS, norm(sw), 43.0, 0.05, 0.0)
# 「大きく、ふつうの向きに」: 明るい和音
for k, mm in enumerate([65, 69, 72, 77, 81, 84]):
    add(MUS, musicbox(midi(mm + 12), 3.0, 1.2), 48.1 + k * 0.035, 0.12, -0.5 + k * 0.2)
add(MUS, pad_tone([midi(53), midi(65), midi(69), midi(72)], 3.0, 2500, 0.05), 48.1, 0.03, 0.0)
add(MUS, pluck_bass(midi(41)), 48.1, 0.09)
section(50.0, 54.2, 1, 0.08, bass=True, padg=0.008)
# G: 終わり（ゆっくり、最後は F の和音で止まる）
section(54.2, 57.6, 1, 0.09, bass=True, padg=0.010)
for k, mm in enumerate([65, 69, 72, 77, 81]):
    add(MUS, musicbox(midi(mm + 12), 3.0), 57.6 + k * 0.09, 0.11, -0.4 + k * 0.2)
add(MUS, pluck_bass(midi(41), 3.0), 57.6, 0.08)

# ---------------------------------------------------------------- 効果音
FX = stereo()


def whoosh(dur, f0, f1, q=1.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n)
    nseg = 24
    for k in range(nseg):
        a, b = k * n // nseg, (k + 1) * n // nseg
        fc = f0 * (f1 / f0) ** (k / (nseg - 1))
        out[a:b] = bp(x, fc / q, fc * q)[a:b]
    env = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 1.5
    return norm(out * env)


def ting(f, dur=2.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    parts = [(1.0, 1.0, 1.2), (2.76, 0.5, 0.5), (5.4, 0.25, 0.25), (8.9, 0.12, 0.12)]
    x = sum(a * np.sin(2 * math.pi * f * r * tt) * np.exp(-tt / d) for r, a, d in parts)
    x += 0.3 * hp(rng.standard_normal(n), 4000) * np.exp(-tt / 0.003)
    return norm(x)


def clink(f=2600):
    n = int(0.25 * SR)
    tt = np.arange(n) / SR
    x = bp(rng.standard_normal(n), f * 0.7, f * 1.6) * np.exp(-tt / 0.006)
    x += 0.4 * np.sin(2 * math.pi * f * 1.3 * tt) * np.exp(-tt / 0.03)
    return norm(x)


def pop(f=880):
    n = int(0.25 * SR)
    tt = np.arange(n) / SR
    ff = f * (1 + 0.6 * np.exp(-tt / 0.02))
    x = np.sin(2 * math.pi * np.cumsum(ff) / SR) * np.exp(-tt / 0.05)
    return norm(x * np.minimum(1, tt / 0.001))


def shimmer(dur=0.9, f=3000):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for k in range(10):
        t0 = k * dur / 14
        i = int(t0 * SR)
        fk = f * 2 ** (k / 12 * 2)
        seg = np.sin(2 * math.pi * fk * tt[: n - i]) * np.exp(-tt[: n - i] / 0.12)
        x[i:] += seg * (0.7 ** (k * 0.3))
    return norm(x * np.minimum(1, tt / 0.01))


def bird(t0, pan):
    """小鳥のさえずり（短いチュンチュン）"""
    for k in range(rng.integers(2, 5)):
        n = int(0.09 * SR)
        tt = np.arange(n) / SR
        f = 3600 + 900 * rng.random()
        ff = f * (1 + 0.25 * np.sin(np.pi * tt / 0.09)) * (1 + 0.15 * np.sin(2 * math.pi * 38 * tt))
        x = np.sin(2 * math.pi * np.cumsum(ff) / SR) * np.sin(np.pi * tt / 0.09) ** 2
        add(FX, x, t0 + k * (0.12 + 0.05 * rng.random()), 0.012, pan)


for s in E["spins"]:
    d = s["end"] - s["start"]
    pov = plan.shot_at(s["start"])["pov"]
    g = 1.0 if pov else 0.6
    add(FX, clink(2400), s["start"], 0.10 * g, 0.1)
    add(FX, whoosh(d + 0.2, 900, 3500), s["start"] - 0.05, 0.10 * g, -0.1)
    add(FX, ting(1568, 2.2), s["start"] + d * 0.45, 0.05 * g, 0.2)
    add(FX, clink(2900), s["end"] - 0.02, 0.08 * g, -0.1)
for tg in E["tags"]:
    add(FX, pop(740 if "逆" in tg["text"] else 988), tg["from"], 0.16, 0.0)
for dg in E["diagrams"]:
    add(FX, whoosh(0.5, 2500, 800, 2.0), dg["from"] - 0.1, 0.04, 0.0)
    for st in dg["steps"]:
        add(FX, shimmer(0.9, 2400), st + 0.25, 0.035, 0.25)
# 近づくとき: ゆっくり大きくなるシューッ
add(FX, whoosh(5.6, 250, 2200, 1.3), 43.0, 0.11, 0.0)
add(FX, shimmer(1.4, 3500), 48.1, 0.07, -0.2)
# 小鳥
tb = 1.0
while tb < DUR - 3:
    bird(tb, rng.uniform(-0.8, 0.8))
    tb += rng.uniform(4.0, 9.0)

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
    duck[max(0, a - 2400):b + 4800] = 0.55
duck = np.convolve(duck, np.ones(9600) / 9600, "same")

# ---------------------------------------------------------------- 部屋の空気と残響
room = lp(np.cumsum(rng.standard_normal(N)) * 0.02, 400)
room = room - lp(room, 40)
room /= np.abs(room).max()
ir_n = int(1.6 * SR)
it = np.arange(ir_n) / SR
irs = []
for k in range(2):
    ir = rng.standard_normal(ir_n) * np.exp(-it / (0.9 / 6.9))
    ir = lp(ir, 5000) * np.minimum(1, it / 0.01)
    ir[: int(0.012 * SR)] = 0
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
MG = 0.42
dryL, dryR = (FX[0] + MUS[0] * MG) * duck, (FX[1] + MUS[1] * MG) * duck
wetL = fftconvolve(dryL, irs[0])[:N] * 0.28
wetR = fftconvolve(dryR, irs[1])[:N] * 0.28
mixL = dryL + wetL + VO[0] + room * 0.003
mixR = dryR + wetR + VO[1] + np.roll(room, 911) * 0.003
mix = np.stack([mixL, mixR], axis=1)
k = np.clip((DUR - t_all) / 1.0, 0, 1) * np.clip(t_all / 0.1, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.89
print("peak MUS", round(np.abs(MUS[0]).max(), 3), "FX", round(np.abs(FX[0]).max(), 3), "VO", round(np.abs(VO[0]).max(), 3))

out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
print("ok", out / "mix.wav")
