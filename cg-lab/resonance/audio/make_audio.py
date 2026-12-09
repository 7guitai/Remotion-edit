"""音をすべて合成する → audio/out/mix.wav, render/bundle/mix.m4a

- たたいた音: グラスの音（520Hz・1390Hz・2580Hz、長く鳴る）＋コツッ。
- スピーカー: 400Hz（大きめで一定）、520Hz（だんだん大きく）。グラスも共振して 520Hz で鳴り出す（揺れに比例）。
- 割れる音: はじける音＋たくさんの高いカケラの音＋机に落ちる破片（Bullet の計算で机に当たった時刻から）。
  スローのカットは、同じ音を低く・ゆっくりに。
- 説明のカットの和音、時計のカチカチ、ラジオの雑音と音楽、橋の足音。ナレーション中は効果音を少し下げる。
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
FX = stereo()
T_ = np.arange(N) / SR


def glass_ping(f0, dur, decay, amps=((1.0, 1.0), (2.673, 0.35), (4.96, 0.15))):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = sum(a * np.sin(2 * math.pi * f0 * m * tt + m) * np.exp(-tt / (decay / m ** 0.7)) for m, a in amps)
    x += 0.3 * bp(rng.standard_normal(n), 3000, 9000) * np.exp(-tt / 0.003)
    return x / np.abs(x).max()


# たたいた音
add(FX, glass_ping(520.0, 4.5, 2.2), E["tap"], 0.2, 0.2)
add(FX, thud(900, 0.004, 0.3, 0.1), E["tap"], 0.15, 0.25)

# スピーカーとグラスの共振（5ms ごとの包絡線）
env_spk = np.zeros(N)
env_glass = np.zeros(N)
f_spk = np.zeros(N)
step = 240
for j in range(0, N, step):
    tv = j / SR
    s = plan.shot_at(tv)
    gt = plan.glass_time(tv)
    db, hz = plan.volume_db(gt)
    slow = s.get("kind") == "slow"
    if db is not None and plan.broken_time(tv) < 0:
        env_spk[j:j + step] = 10 ** ((db - 104) / 20) * (0.5 if slow else 1.0)
        f_spk[j:j + step] = hz * (0.5 if slow else 1.0)
        env_glass[j:j + step] = plan.glass_amp(tv)
env_spk = np.convolve(env_spk, np.ones(960) / 960, "same")
env_glass = np.convolve(env_glass, np.ones(960) / 960, "same")
ph = 2 * math.pi * np.cumsum(f_spk) / SR
spk = np.sin(ph) + 0.08 * np.sin(2 * ph)
FX[0][:] += spk * env_spk * 0.10
FX[1][:] += spk * env_spk * 0.08
sing = np.sin(ph * 1.0005 + 0.3) * (1 + 0.15 * np.sin(2 * math.pi * 3.1 * T_)) + 0.25 * np.sin(2.673 * ph)
FX[0][:] += sing * env_glass ** 1.2 * 0.09
FX[1][:] += sing * env_glass ** 1.2 * 0.11


def shatter(k=1.0):
    """割れる音（k < 1 で低く・ゆっくり）"""
    dur = 1.6 / k
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = 0.9 * bp(rng.standard_normal(n), 1500 * k, min(12000 * k, 20000)) * np.exp(-tt / (0.05 / k))
    x += 0.5 * thud(140 * k, 0.04 / k, 0.4, dur)[:n]
    for q in range(70):
        t0 = rng.exponential(0.12) / k
        f = rng.uniform(2200, 9000) * k
        p = glass_ping(f, 0.25 / k, 0.03 / k, ((1.0, 1.0), (1.7, 0.4)))
        i0 = int(t0 * SR)
        if i0 < n:
            seg = p[: n - i0]
            x[i0:i0 + len(seg)] += seg * rng.uniform(0.1, 0.35)
    return x / np.abs(x).max()


br = E["break"]
add(FX, shatter(1.0), br, 0.55, 0.0)
f_ = next(s for s in E["shots"] if s.get("kind") == "slow")
t_break_slow = f_["start"] + (0 - f_["t0"]) / f_["speed"]
add(FX, shatter(0.35), t_break_slow, 0.5, 0.0)
# 破片が机に落ちる音（Bullet の結果から、下向きの速さが止まったところ）
SIM = np.load(ROOT / "data" / "shards.npy")
z = SIM[:, :, 2]
vz = np.diff(z, axis=0) * 240
hits = []
for j in range(z.shape[1]):
    for i in range(1, vz.shape[0]):
        if vz[i - 1, j] < -0.25 and vz[i, j] > -0.05 and z[i, j] < 0.80:
            hits.append((i / 240, -vz[i - 1, j]))
for ts, v in hits:
    g = min(1.0, v / 2.5) ** 0.8
    for a, b_, r, sp in [(br, br + 2.4, br, 1.0), (f_["start"], f_["end"], t_break_slow, f_["speed"])]:
        tv = r + ts / sp
        if a <= tv < b_:
            k = 1.0 if sp == 1.0 else 0.4
            add(FX, glass_ping(rng.uniform(3000, 7000) * k, 0.3 / k, 0.02 / k, ((1.0, 1.0), (1.8, 0.4))), tv, 0.12 * g, rng.uniform(-0.5, 0.5))

# 時計のカチカチ、ラジオ、橋の足音
for q in range(7):
    add(FX, tick(4200, 0.0015), 44.6 + q, 0.12, 0.3)
rt = np.arange(int(4.8 * SR)) / SR
static = bp(rng.standard_normal(len(rt)), 800, 6000) * np.clip(1 - (rt - 2.6) / 0.3, 0, 1) * 0.5
mus = sum(np.sin(2 * math.pi * f * rt) * np.exp(-((rt - 2.9) % 0.5) / 0.25) for f in (523.3, 659.3, 784.0)) * (rt > 2.6) * 0.18
add(FX, static * 0.25 + mus, 51.7, 0.5, -0.2)
for q in range(13):
    add(FX, thud(70, 0.03, 0.5, 0.2), 56.8 + q / 1.8, 0.10, -0.3 if q % 2 else 0.3)

# ---------------------------------------------------------------- 和音
BG = stereo()


def pad_(t0, t1, freqs, gain, fade=0.8):
    n = int((t1 - t0) * SR)
    tt_ = np.arange(n) / SR
    env_ = np.minimum(1, tt_ / fade) * np.minimum(1, (t1 - t0 - tt_) / fade)
    for f, a in freqs:
        for det, pan in ((0.997, -0.5), (1.003, 0.5)):
            add(BG, a * env_ * np.sin(2 * math.pi * f * det * tt_) * (1 + 0.2 * np.sin(2 * math.pi * 0.2 * tt_)), t0, gain, pan)


pad_(27.0, 32.5, [(55.0, 0.6), (82.4, 0.35), (110.0, 0.2)], 0.05, 1.0)
pad_(32.5, 40.8, [(146.8, 0.5), (220.0, 0.35), (293.7, 0.3), (370.0, 0.2)], 0.022, 1.0)
pad_(40.8, 63.8, [(130.8, 0.5), (196.0, 0.35), (261.6, 0.3), (329.6, 0.2)], 0.02, 1.5)
pad_(63.8, DUR, [(174.6, 0.5), (261.6, 0.4), (349.2, 0.35), (440.0, 0.25), (523.3, 0.16)], 0.03, 1.5)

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
