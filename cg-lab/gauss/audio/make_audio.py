"""音をすべて合成する → audio/out/mix.wav, render/bundle/mix.m4a

- 玉が磁石にぶつかる音: 段ごとの時刻と速さから、鋭い金属のカチン（速いほど大きく高く。スローでは低く長く）。
- 玉がレールを転がる音: 動いている玉の速さに合わせたゴロゴロ（レールの上にいるあいだ）。
- 床に落ちる音・壁に当たる音・床で弾む音。
- スローのカットは低いうなり、説明のカットはやわらかい和音、最後の和音。ナレーション中は効果音を少し下げる。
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
S = plan.sim()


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


FX = stereo()
segs = []                         # (tv0, tv1, t0 の対応, speed)
for s in plan.EDIT["shots"]:
    if s["kind"] == "drop":
        segs.append((s["start"], s["end"], s["release"], 1.0))
    elif s["kind"] == "slow":
        segs.append((s["start"], s["end"], s["start"] - s["t0"] / s["speed"], s["speed"]))


def place(ts):
    out = []
    for a, b, r, sp in segs:
        tv = r + ts / sp
        if a <= tv < b:
            out.append((tv, sp))
    return out


# 磁石にぶつかる
for ts, k, vin, vout in S["events"]:
    for tv, sp in place(ts):
        slow = sp < 0.5
        kk = 0.45 if slow else 1.0
        g = min(1.0, vin / 9.0) ** 0.7
        add(FX, ring([((3200 + 150 * k) * kk, 0.6, 1.0), ((5100 + 200 * k) * kk, 0.35, 0.6), (1700 * kk, 0.3, 0.8)], 0.025 / kk, 0.5), tv, 0.33 * g, -0.3 + 0.08 * k)
        add(FX, tick(2500 * kk, 0.0025 / kk), tv, 0.25 * g, -0.3 + 0.08 * k)
# 床・壁
for i, (ts, x, v) in enumerate(S["bounces"]):
    wall = i == 1
    for tv, sp in place(ts):
        slow = sp < 0.5
        kk = 0.5 if slow else 1.0
        g = min(1.0, v / 4.0) ** 0.8
        if wall:
            add(FX, thud(110 * kk, 0.05 / kk, 0.6, 0.6), tv, 0.40 * g, 0.5)
        else:
            add(FX, thud(160 * kk, 0.04 / kk, 0.5, 0.6), tv, 0.45 * g, 0.4)
            add(FX, tick(1200 * kk, 0.004 / kk), tv, 0.12 * g, 0.4)

# 転がる音（レールの上・床の上）
env = np.zeros(N)
step = 240
for j in range(0, N, step):
    tv = j / SR
    s = plan.shot_at(tv)
    if s["kind"] in ("static", "freeze"):
        continue
    ts = plan.sim_time(tv)
    i, v, k = plan.active(ts)
    x, z = plan.state(ts)
    on_rail = z[i] > 0.5
    on_floor = z[i] < S["R"] + 0.002
    sp = s.get("speed", 1.0)
    if on_rail or on_floor:
        env[j:j + step] = min(1.0, abs(v) / 8.0) ** 0.6 * (1.0 if on_rail else 0.5) * (0.6 if sp < 0.5 else 1.0)
env = np.convolve(env, np.ones(2400) / 2400, "same")
roll = bp(rng.standard_normal(N), 120, 900) + 0.3 * bp(rng.standard_normal(N), 1500, 4000)
roll /= np.abs(roll).max()
FX[0][:] += roll * env * 0.10
FX[1][:] += roll * env * 0.10

# ---------------------------------------------------------------- スローの低いうなり、説明の和音、最後の和音
BG = stereo()


def pad_(t0, t1, freqs, gain, fade=0.8):
    n = int((t1 - t0) * SR)
    tt_ = np.arange(n) / SR
    env_ = np.minimum(1, tt_ / fade) * np.minimum(1, (t1 - t0 - tt_) / fade)
    for f, a in freqs:
        for det, pan in ((0.997, -0.5), (1.003, 0.5)):
            add(BG, a * env_ * np.sin(2 * math.pi * f * det * tt_) * (1 + 0.2 * np.sin(2 * math.pi * 0.2 * tt_)), t0, gain, pan)


for s in plan.EDIT["shots"]:
    if s["kind"] == "slow":
        pad_(s["start"], s["end"], [(55.0, 0.6), (82.4, 0.35), (110.0, 0.2)], 0.05, 1.0)
    if s["kind"] == "freeze":
        pad_(s["start"], s["start"] + 6.0, [(146.8, 0.5), (220.0, 0.35), (293.7, 0.3), (370.0, 0.2)], 0.025, 1.0)
        pad_(s["start"] + 6.0, s["end"], [(130.8, 0.5), (196.0, 0.35), (261.6, 0.3), (329.6, 0.2)], 0.025, 1.0)
g = plan.EDIT["shots"][-1]
pad_(g["release"] + 2.0, DUR, [(174.6, 0.5), (261.6, 0.4), (349.2, 0.35), (440.0, 0.25), (523.3, 0.16)], 0.03, 1.5)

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
