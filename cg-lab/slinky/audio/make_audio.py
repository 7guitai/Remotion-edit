"""音をすべて合成する → audio/out/mix.wav, render/bundle/mix.m4a

- 手を離す音: フックが抜けるカチッ＋電磁石が切れるコツッ。
- コイルどうしがぶつかる音: シミュレーションの接触の時刻と速さから、プラスチックのチチチ…（スローでは低く長く）。
- 床: スリンキーの束が落ちるドサッ＋カシャカシャ、鉄の玉が木の床に当たるコン。
- スローのカットは低いうなり、説明のカットはやわらかい和音。ナレーション中は効果音を少し下げる。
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
rng = np.random.default_rng(3)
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


FX = stereo()
segs = []                         # (tv0, tv1, release, speed)
for s in plan.EDIT["shots"]:
    if s["kind"] in ("drop", "slow"):
        segs.append((s["start"], s["end"], s["release"], s.get("speed", 1.0)))


def place(ts):
    """シミュレーションの時刻 → それが見えている各カットの動画の時刻と速さ"""
    out = []
    for a, b, r, sp in segs:
        tv = r + ts / sp
        if a <= tv < b:
            out.append((tv, sp))
    return out


ZT, ZB = S["z"][0][0], S["z"][0][-1]
# 手を離す音
for a, b, r, sp in segs:
    if a <= r < b:
        slow = sp < 0.5
        k = 0.45 if slow else 1.0
        add(FX, tick(3800 * k, 0.004 / k), r, 0.35, -0.15)
        add(FX, tick(2600 * k, 0.006 / k), r + 0.004 / sp * 0.4, 0.25, 0.25)
        add(FX, thud(160 * k, 0.03 / k, 0.2, 0.4), r, 0.25, 0.35)
# コイルどうしの接触
for ts, j, v in S["hits"]:
    if v < 0.08:
        continue
    for tv, sp in place(ts):
        slow = sp < 0.5
        k = 0.5 if slow else 1.0
        f = (2600 + 1400 * rng.random()) * k
        g = min(1.0, v / 3.0) ** 0.8 * (0.10 if not slow else 0.16)
        pan = -0.1 + 0.2 * rng.random()
        add(FX, tick(f, (0.0012 + 0.0008 * rng.random()) / k), tv, g, pan)
# 床: スリンキー
for ts, j, v in S["floor_hits"]:
    if v < 0.05:
        continue
    for tv, sp in place(ts):
        slow = sp < 0.5
        k = 0.55 if slow else 1.0
        g = min(1.0, v / 4.0) ** 0.7
        add(FX, thud(85 * k, 0.07 / k, 0.7), tv, 0.55 * g, -0.05)
        for q in range(10):
            add(FX, tick((1800 + 2500 * rng.random()) * k, 0.002 / k), tv + rng.random() * 0.05 / (sp if slow else 1), 0.12 * g, rng.uniform(-0.3, 0.3))
# 床: 鉄の玉
for ts, v in S["ball_hits"]:
    if v < 0.1:
        continue
    for tv, sp in place(ts):
        slow = sp < 0.5
        k = 0.55 if slow else 1.0
        g = min(1.0, v / 3.0) ** 0.8
        add(FX, thud(140 * k, 0.05 / k, 0.35, 0.6), tv, 0.6 * g, 0.35)
        add(FX, ring([(1900 * k, 0.5, 1.0), (3100 * k, 0.3, 0.6), (5200 * k, 0.2, 0.4)], 0.05 / k, 0.6), tv, 0.08 * g, 0.35)

# ---------------------------------------------------------------- スローの低いうなり、説明の和音、最後の和音
BG = stereo()


def pad(t0, t1, freqs, gain, fade=0.8):
    n = int((t1 - t0) * SR)
    tt = np.arange(n) / SR
    env = np.minimum(1, tt / fade) * np.minimum(1, (t1 - t0 - tt) / fade)
    for f, a in freqs:
        for det, pan in ((0.997, -0.5), (1.003, 0.5)):
            add(BG, a * env * np.sin(2 * math.pi * f * det * tt) * (1 + 0.2 * np.sin(2 * math.pi * 0.2 * tt)), t0, gain, pan)


for s in plan.EDIT["shots"]:
    if s["kind"] == "slow":
        pad(s["start"], s["end"], [(55.0, 0.6), (82.4, 0.35), (110.0, 0.2)], 0.05, 1.2)
pad(21.0, 29.0, [(146.8, 0.5), (220.0, 0.35), (293.7, 0.3), (370.0, 0.2)], 0.025, 1.0)
pad(29.0, 38.6, [(130.8, 0.5), (196.0, 0.35), (261.6, 0.3), (329.6, 0.2)], 0.025, 1.0)
pad(51.0, DUR, [(174.6, 0.5), (261.6, 0.4), (349.2, 0.35), (440.0, 0.25), (523.3, 0.16)], 0.03, 1.5)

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
