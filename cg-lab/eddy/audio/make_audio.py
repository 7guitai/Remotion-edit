"""音をすべて合成する → audio/out/mix.wav, render/bundle/mix.m4a

- 磁石: すべり板が開くカチッ、パイプの口に当たるチン、出てスポンジに落ちるトン（シミュレーションの時刻から）。
  銅・アルミの中を落ちるあいだは、かすかなジー。
- 断面図はうず電流の低いブーン、身の回りの図解は風・IH・硬貨の音。
- 和音、ナレーション中は効果音を少し下げる。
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
DUR = plan.EDIT["duration"]
N = int(DUR * SR)
rng = np.random.default_rng(5)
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


def tick(freq, decay, n=None):
    n = n or int(decay * 8 * SR)
    tt = np.arange(n) / SR
    x = rng.standard_normal(n) * np.exp(-tt / decay)
    x = bp(x, freq * 0.6, freq * 1.6)
    x += 0.5 * np.sin(2 * math.pi * freq * tt) * np.exp(-tt / (decay * 1.5))
    return x / (np.abs(x).max() + 1e-9)


def thud(f0, decay, noise_amt=0.4, dur=0.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = np.sin(2 * math.pi * f0 * tt * (1 + 0.6 * np.exp(-tt / 0.01))) * np.exp(-tt / decay)
    x += noise_amt * lp(rng.standard_normal(n), 1800) * np.exp(-tt / (decay * 0.3))
    return x / np.abs(x).max()


def ring(freqs, decay, dur=0.8):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * math.pi * f * tt) * np.exp(-tt / (decay * d)) for f, a, d in freqs)
    x = x + 0.6 * bp(rng.standard_normal(n), 1500, 7000) * np.exp(-tt / 0.004)
    return x / np.abs(x).max()


def swish(dur, f0, f1):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = rng.standard_normal(n)
    x = bp(x, f0, f1) * np.sin(math.pi * tt / dur) ** 2
    return x / (np.abs(x).max() + 1e-9)


E = plan.EDIT
S = plan.sim()
FX = stereo()


def clink(f0, decay, n_dur=0.25):
    """金属の小さな音（磁石が板や台に当たる）"""
    return ring([(f0, 0.6, 1.0), (f0 * 1.63, 0.35, 0.7), (f0 * 2.71, 0.2, 0.5)], decay, n_dur)


# 磁石の音: 落とす（すべり板）、パイプの口に入る、出てスポンジに落ちる
PANS = {"acrylic": -0.3, "alu": 0.0, "copper": 0.3}
for s in E["shots"]:
    for k, st in s["pipes"].items():
        if st[0] != "drop":
            continue
        r = st[1]
        add(FX, tick(2400, 0.003), r - 0.03, 0.18, PANS[k])
        info = S[k]
        add(FX, clink(1900, 0.02, 0.3), r + info["t_in"], 0.10, PANS[k])
        if r + info["t_land"] < s["end"]:
            add(FX, thud(110, 0.05, 0.6, 0.4), r + info["t_land"], 0.35, PANS[k])
            add(FX, clink(2600, 0.012, 0.2), r + info["t_land"] + 0.01, 0.06, PANS[k])
        # 銅・アルミの中: かすかな「ジー」という音（パイプの中を通るあいだ、うず電流の音のつもり）
        if k != "acrylic":
            d0, d1 = r + info["t_in"] + 0.05, r + info["t_out"]
            n = int((d1 - d0) * SR)
            tt = np.arange(n) / SR
            hum = (np.sin(2 * math.pi * 180 * tt) * 0.5 + bp(rng.standard_normal(n), 300, 1500) * 0.5)
            env = np.minimum(1, tt / 0.3) * np.minimum(1, (d1 - d0 - tt) / 0.2)
            add(FX, hum * env, d0, 0.025, PANS[k])

# 断面図: うず電流のブーンという低い音
d0, d1 = 34.6, 52.6
n = int((d1 - d0) * SR)
tt = np.arange(n) / SR
hum = np.sin(2 * math.pi * 110 * tt) * (0.6 + 0.4 * np.sin(2 * math.pi * 0.5 * tt)) + 0.3 * np.sin(2 * math.pi * 220 * tt)
env = np.minimum(1, tt / 1.0) * np.minimum(1, (d1 - d0 - tt) / 1.0)
add(FX, hum * env, d0, 0.03, 0.0)

# 身の回り: フリーフォール（風）、IH（ジー）、自販機（硬貨が転がって落ちる）
n = int(4.0 * SR); tt = np.arange(n) / SR
whoosh = bp(rng.standard_normal(n), 300, 3000) * np.exp(-((tt - 1.0) / 0.45) ** 2)
add(FX, whoosh, 55.7, 0.12, 0.0)
n = int(4.8 * SR); tt = np.arange(n) / SR
ih = np.sin(2 * math.pi * 60 * tt) * 0.3 + bp(rng.standard_normal(n), 4000, 9000) * 0.15
add(FX, ih * np.minimum(1, tt / 0.3) * np.minimum(1, (4.8 - tt) / 0.3), 60.7, 0.08, 0.0)
for q in range(10):
    add(FX, tick(3000 + 300 * (q % 3), 0.002), 66.3 + q * 0.18, 0.08, -0.2 + q * 0.04)
add(FX, clink(3100, 0.03, 0.4), 68.6, 0.08, 0.3)

# ---------------------------------------------------------------- 和音
BG = stereo()


def pad_(t0, t1, freqs, gain, fade=0.8):
    n = int((t1 - t0) * SR)
    tt_ = np.arange(n) / SR
    env_ = np.minimum(1, tt_ / fade) * np.minimum(1, (t1 - t0 - tt_) / fade)
    for f, a in freqs:
        for det, pan in ((0.997, -0.5), (1.003, 0.5)):
            add(BG, a * env_ * np.sin(2 * math.pi * f * det * tt_) * (1 + 0.2 * np.sin(2 * math.pi * 0.2 * tt_)), t0, gain, pan)


pad_(2.8, 7.6, [(55.0, 0.6), (82.4, 0.35), (110.0, 0.2)], 0.04, 1.0)
pad_(34.6, 52.6, [(146.8, 0.5), (220.0, 0.35), (293.7, 0.3), (370.0, 0.2)], 0.022, 1.2)
pad_(52.6, 71.6, [(130.8, 0.5), (196.0, 0.35), (261.6, 0.3), (329.6, 0.2)], 0.02, 1.5)
pad_(71.6, DUR, [(174.6, 0.5), (261.6, 0.4), (349.2, 0.35), (440.0, 0.25), (523.3, 0.16)], 0.03, 1.5)

# ---------------------------------------------------------------- ナレーション
VO = stereo()
duck = np.ones(N)
dur = json.load(open(ROOT / "audio" / "voice" / "durations.json"))
for ln in plan.EDIT["narration"]:
    x, sr = sf.read(ROOT / "audio" / "voice" / f"{ln['id']}.wav")
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        from scipy.signal import resample_poly
        x = resample_poly(x, SR, sr)
    add(VO, x, ln["at"], 0.9, 0.0)
    a, b = int(ln["at"] * SR), int((ln["at"] + dur[ln["id"]]) * SR)
    duck[max(0, a - 2400):b + 4800] = 0.6
duck = np.convolve(duck, np.ones(9600) / 9600, "same")

# ---------------------------------------------------------------- 部屋の残響
room = lp(np.cumsum(rng.standard_normal(N)) * 0.02, 500)
room = room - lp(room, 40)
room /= np.abs(room).max()
ir_n = int(1.0 * SR)
it = np.arange(ir_n) / SR
irs = []
for k in range(2):
    ir = rng.standard_normal(ir_n) * np.exp(-it / (0.55 / 6.9))
    ir = lp(ir, 6000) * np.minimum(1, it / 0.008)
    ir[: int(0.006 * SR)] = 0
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
dryL, dryR = FX[0] * duck, FX[1] * duck
wetL = fftconvolve(dryL, irs[0])[:N] * 0.2
wetR = fftconvolve(dryR, irs[1])[:N] * 0.2
mixL = dryL + wetL + VO[0] + BG[0] * duck + room * 0.003
mixR = dryR + wetR + VO[1] + BG[1] * duck + np.roll(room, 911) * 0.003
mix = np.stack([mixL, mixR], axis=1)
k = np.clip((DUR - t_all) / 0.8, 0, 1) * np.clip(t_all / 0.15, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.89
print("peak FX", np.abs(FX[0]).max(), "VO", np.abs(VO[0]).max())

out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
b = ROOT / "render" / "bundle"
b.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out / "mix.wav"), "-c:a", "aac", "-b:a", "256k", str(b / "mix.m4a")], check=True)
print("ok", out / "mix.wav")
