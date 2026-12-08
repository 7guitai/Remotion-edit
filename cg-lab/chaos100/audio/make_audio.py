"""音をすべて合成する → audio/out/mix.wav, render/bundle/mix.m4a

- 放す音: ゲートが振り下ろされる金属のガチャン。
- 風を切る音: 100本の腕の速さ（平均）に合わせたヒュンヒュン（スローでは低く）。
- きらめき: 100本の先端の広がり（対数）に合わせて大きくなる、虹のような和音（ばらける瞬間を耳でも）。
- 説明のカットはやわらかい和音、最後の和音。ナレーション中は効果音を少し下げる。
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
segs = []
for s in plan.EDIT["shots"]:
    if s["kind"] == "drop":
        segs.append((s["start"], s["end"], s["release"], 1.0))
    elif s["kind"] == "slow":
        segs.append((s["start"], s["end"], s["start"] - s["t0"] / s["speed"], s["speed"]))

# 放す音（そのカットで ts=0 が見えているとき）
for a, b, r, sp in segs:
    if a <= r < b and sp == 1.0:
        add(FX, ring([(900, 0.6, 1.0), (1530, 0.4, 0.7), (2710, 0.25, 0.5)], 0.06, 0.8), r, 0.30, 0.3)
        add(FX, thud(120, 0.05, 0.6, 0.5), r + 0.06, 0.35, 0.3)

# 風を切る音と、きらめき（毎 5ms の包絡線）
step = 240
n_env = N // step + 1
wind = np.zeros(n_env)
shim = np.zeros(n_env)
TH = S["TH"]
REC = S["rec_hz"]
for j in range(n_env):
    tv = j * step / SR
    s = plan.shot_at(tv)
    if s["kind"] == "static":
        continue
    ts = plan.sim_time(tv)
    if ts <= 0:
        continue
    i = min(int(ts * REC), TH.shape[1] - 2)
    w = np.abs(TH[:, i + 1] - TH[:, i]).mean() * REC           # 平均の角速度 [rad/s]
    sp = s.get("speed", 1.0)
    wind[j] = min(1.0, w / 12.0) * (0.6 if sp < 1 else 1.0)
    mm = plan.spread(ts) * 1000
    shim[j] = np.clip((math.log10(max(mm, 1e-3)) + 1) / 4.0, 0, 1)   # 0.1mm → 0、1m → 1
env_w = np.interp(np.arange(N), np.arange(n_env) * step, wind)
env_s = np.interp(np.arange(N), np.arange(n_env) * step, shim)
env_w = np.convolve(env_w, np.ones(1200) / 1200, "same")
env_s = np.convolve(env_s, np.ones(4800) / 4800, "same")
noise_ = rng.standard_normal(N)
w_sig = bp(noise_, 300, 2500) * env_w ** 1.5
FX[0][:] += w_sig * 0.06
FX[1][:] += np.roll(w_sig, 300) * 0.06
# きらめき: 虹の7色に見立てた7音（C メジャー9th）に、ゆっくりとしたゆらぎ
t_ = np.arange(N) / SR
notes = [523.3, 659.3, 784.0, 987.8, 1174.7, 1318.5, 1568.0]
sh = np.zeros(N)
for q, f in enumerate(notes):
    sh += np.sin(2 * math.pi * f * t_ + q) * (0.5 + 0.5 * np.sin(2 * math.pi * (0.7 + 0.13 * q) * t_ + q * 1.7))
sh /= len(notes)
FX[0][:] += sh * env_s ** 2 * 0.07
FX[1][:] += np.roll(sh, 500) * env_s ** 2 * 0.07

# ---------------------------------------------------------------- 説明の和音、最後の和音
BG = stereo()


def pad_(t0, t1, freqs, gain, fade=0.8):
    n = int((t1 - t0) * SR)
    tt_ = np.arange(n) / SR
    env_ = np.minimum(1, tt_ / fade) * np.minimum(1, (t1 - t0 - tt_) / fade)
    for f, a in freqs:
        for det, pan in ((0.997, -0.5), (1.003, 0.5)):
            add(BG, a * env_ * np.sin(2 * math.pi * f * det * tt_) * (1 + 0.2 * np.sin(2 * math.pi * 0.2 * tt_)), t0, gain, pan)


pad_(0.0, 14.0, [(110.0, 0.5), (164.8, 0.35), (220.0, 0.25)], 0.03, 1.5)
pad_(31.6, 43.0, [(55.0, 0.6), (82.4, 0.35), (110.0, 0.2)], 0.05, 1.0)
pad_(36.0, 52.5, [(130.8, 0.5), (196.0, 0.35), (261.6, 0.3), (329.6, 0.2)], 0.022, 1.2)
pad_(52.5, DUR, [(174.6, 0.5), (261.6, 0.4), (349.2, 0.35), (440.0, 0.25), (523.3, 0.16)], 0.03, 1.5)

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
