"""音をすべて合成する: くぎに当たるチッという音（シミュレーションの時刻どおり）、ビンに落ちて止まる音、
ゲートを引く音、ナレーション、部屋の残響。

  python3 audio/make_audio.py → audio/out/mix.wav, render/bundle/mix.m4a

- くぎ: 真ちゅうのくぎに鉄の玉が当たる短い高い音。速いほど大きく、左右は当たった位置。
- ビン: 玉がビンの中で止まったときの、玉どうしが当たるカチッ（低めでこもる）。
- ナレーション中は全体を少し下げる。最後にやわらかい和音を1つ。
"""
import json
import math
import subprocess
import sys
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
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)



S = plan.sim()
P_, HB = S["P"], S["HB"]
XW = S["NBIN"] / 2 * P_

# ---------------------------------------------------------------- 音色を何種類か作っておく
def ping(f0, n_modes, tau, noise_tau, seed):
    r = np.random.default_rng(seed)
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k, ratio in enumerate([1.0, 2.76, 5.4, 8.9][:n_modes]):
        out += (0.8 ** k) * np.sin(2 * math.pi * f0 * ratio * r.uniform(0.97, 1.03) * t + r.uniform(0, 6.28)) * np.exp(-t / (tau / (1 + k)))
    out += hp(r.standard_normal(n), 3000) * np.exp(-t / noise_tau) * 0.8
    return out * np.minimum(1, t / 0.0002)


PEG = [ping(rng.uniform(3400, 4600), 3, 0.010, 0.0005, 100 + i) for i in range(24)]
LAND = [lp(ping(rng.uniform(2200, 3000), 2, 0.004, 0.0008, 300 + i), 4500) for i in range(16)]

FX = stereo()
hits = S["hits"]
for k, (t, x, z, v, red) in enumerate(hits):
    if t < 0:
        continue
    g = 0.035 * min(1.3, v / 1.2) ** 1.3 * (1.6 if red else 1.0)
    add(FX, PEG[k % len(PEG)], t, g, 0.8 * x / XW)

# ビンに入って止まった瞬間（120Hz の軌跡から）
pos = S["pos"]
fps = S["fps"]
spd = np.linalg.norm(np.diff(pos, axis=0), axis=2) * fps
for i in range(S["n"]):
    inside = np.nonzero(pos[1:, i, 2] < HB - 0.002)[0]
    if len(inside) == 0:
        continue
    f0 = inside[0]
    st = np.nonzero(spd[f0:, i] < 0.03)[0]
    if len(st) == 0:
        continue
    t = (f0 + st[0]) / fps
    if pos[0, i, 2] < 0:          # 赤い玉の待機位置
        pass
    v = float(spd[max(f0 + st[0] - 3, 0), i])
    g = 0.03 * min(1.0, 0.3 + v)
    add(FX, LAND[i % len(LAND)], t, g, 0.8 * float(pos[f0 + st[0], i, 0]) / XW)

# ゲートを引く音（真ちゅうの板がこすれる）
n = int(0.18 * SR)
tt = np.arange(n) / SR
scrape = bp(rng.standard_normal(n), 1500, 6000) * np.sin(math.pi * tt / tt[-1]) * 0.5
scrape += hp(rng.standard_normal(n), 3000) * np.exp(-((tt - 0.16) / 0.004) ** 2) * 0.8
add(FX, scrape, S["gate_open"] - 0.03, 0.25, 0.1)

TL, TR = stereo()
WL, WR = stereo()
# ---------------------------------------------------------------- ナレーション
VO = stereo()
duck = np.ones(N)
dur = json.load(open(ROOT / "audio" / "voice" / "durations.json"))
for ln in plan.EDIT["narration"]:
    x, sr = sf.read(ROOT / "audio" / "voice" / f"{ln['id']}.wav")
    if x.ndim > 1:
        x = x.mean(axis=1)
    assert sr == SR
    add(VO, x, ln["at"], 0.9, 0.0)
    a, b = int(ln["at"] * SR), int((ln["at"] + dur[ln["id"]]) * SR)
    duck[max(0, a - 2400):b + 4800] = 0.55
duck = np.convolve(duck, np.ones(9600) / 9600, "same")

# ---------------------------------------------------------------- 最後のやわらかい和音（F メジャー）
EN = stereo()
t0 = 36.5
n = int((DUR - t0) * SR)
tt = np.arange(n) / SR
env = np.minimum(1, tt / 1.8) * np.minimum(1, (DUR - t0 - tt) / 1.6)
for f, a in [(174.61, 0.5), (261.63, 0.4), (349.23, 0.35), (440.0, 0.25), (523.25, 0.16)]:
    for det, pan in ((0.998, -0.4), (1.002, 0.4)):
        add(EN, a * env * np.sin(2 * math.pi * f * det * tt) * (1 + 0.15 * np.sin(2 * math.pi * 0.3 * tt)), t0, 0.04, pan)

# ---------------------------------------------------------------- 部屋
room = lp(np.cumsum(rng.standard_normal(N)) * 0.02, 500)
room = room - lp(room, 40)
room /= np.abs(room).max()
ir_n = int(1.2 * SR)
it = np.arange(ir_n) / SR
irs = []
for k in range(2):
    ir = rng.standard_normal(ir_n) * np.exp(-it / (0.7 / 6.9))
    ir = lp(ir, 6000) * np.minimum(1, it / 0.008)
    ir[: int(0.006 * SR)] = 0
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
dryL = (FX[0] + WL + TL) * duck
dryR = (FX[1] + WR + TR) * duck
wetL = fftconvolve(dryL, irs[0])[:N] * 0.18
wetR = fftconvolve(dryR, irs[1])[:N] * 0.18
mixL = dryL + wetL + VO[0] + EN[0] + room * 0.003
mixR = dryR + wetR + VO[1] + EN[1] + np.roll(room, 911) * 0.003
mix = np.stack([mixL, mixR], axis=1)
k = np.clip((DUR - t_all) / 1.0, 0, 1) * np.clip(t_all / 0.15, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.89

out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
b = ROOT / "render" / "bundle"
b.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out / "mix.wav"), "-c:a", "aac", "-b:a", "256k",
                str(b / "mix.m4a")], check=True)
print("ok", out / "mix.wav")
