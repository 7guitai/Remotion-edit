"""音をすべて合成する: メトロノームのカチッ（シミュレーションの時刻どおり）＋ナレーション＋部屋の残響。

  python3 audio/make_audio.py → audio/out/mix.wav, render/bundle/mix.m4a

- カチッ: 脱進機の爪が当たる短い高い音 ＋ 木の箱の数個の固有振動。1台ごとに少しずつ音色が違う。
  左右の位置（板の上の列）で定位、奥の列ほど小さく・こもる。
- ナレーション中はカチッを少し下げる。最後にやわらかい和音を1つ。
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
rng = np.random.default_rng(3)
L, R = np.zeros(N), np.zeros(N)


def add(sig, t, gain=1.0, pan=0.0, bufs=(L, R)):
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


# ---------------------------------------------------------------- 1台ごとの音色
NM = plan.sim()["n"]
VOICES = []
for i in range(NM):
    r = np.random.default_rng(1000 + i)
    VOICES.append(dict(
        modes=[(f * r.uniform(0.94, 1.06), a, tau) for f, a, tau in
               [(1180, 1.0, 0.018), (1960, 0.7, 0.012), (2870, 0.5, 0.008), (4300, 0.3, 0.005), (720, 0.35, 0.025)]],
        click=r.uniform(5200, 6800),
    ))


def tick(i, side, vel):
    """side: 左右どちらへ振れたときのカチッか（爪が違うので少し音が違う）"""
    v = VOICES[i]
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f, a, tau in v["modes"]:
        f2 = f * (1.0 if side > 0 else 1.035)
        out += a * np.sin(2 * math.pi * f2 * t + rng.uniform(0, 6.28)) * np.exp(-t / tau)
    out += 1.4 * hp(rng.standard_normal(n), v["click"]) * np.exp(-t / 0.0009)
    out *= np.minimum(1, t / 0.0002)
    return out * vel


# ---------------------------------------------------------------- カチッを置く
amp0 = None
for tv, i, w in plan.ticks():
    sx, sy = plan.slot(i)
    th_prev = plan.theta(tv - 0.01)[i]
    side = 1 if th_prev > 0 else -1
    vel = min(1.2, w / 1.9) ** 1.5
    depth = (sy + 0.2) / 0.4            # 0: 手前 〜 1: 奥
    g = 0.055 * (1.0 - 0.45 * depth)
    sig = tick(i, side, vel)
    if depth > 0.3:
        sig = lp(sig, 7000 - 3500 * depth)
    add(sig, tv + depth * 0.0012, g, pan=0.75 * sx / 0.46)

clicks_l, clicks_r = L.copy(), R.copy()
L[:], R[:] = 0, 0

# ---------------------------------------------------------------- ナレーション
VL, VR = np.zeros(N), np.zeros(N)
duck = np.ones(N)
dur = json.load(open(ROOT / "audio" / "voice" / "durations.json"))
for ln in plan.EDIT["narration"]:
    x, sr = sf.read(ROOT / "audio" / "voice" / f"{ln['id']}.wav")
    if x.ndim > 1:
        x = x.mean(axis=1)
    assert sr == SR
    add(x, ln["at"], 0.9, 0.0, (VL, VR))
    a, b = int(ln["at"] * SR), int((ln["at"] + dur[ln["id"]]) * SR)
    duck[max(0, a - 2400):b + 4800] = 0.5
duck = np.convolve(duck, np.ones(9600) / 9600, "same")

# ---------------------------------------------------------------- 最後のやわらかい和音（D メジャー）
EL, ER = np.zeros(N), np.zeros(N)
t0 = 43.5
n = int((DUR - t0) * SR)
t = np.arange(n) / SR
env = np.minimum(1, t / 1.6) * np.minimum(1, (DUR - t0 - t) / 1.5)
for f, a in [(146.83, 0.5), (220.0, 0.4), (293.66, 0.35), (369.99, 0.25), (440.0, 0.18)]:
    for det, pan in ((0.998, -0.4), (1.002, 0.4)):
        add(a * env * np.sin(2 * math.pi * f * det * t) * (1 + 0.15 * np.sin(2 * math.pi * 0.3 * t)), t0, 0.045, pan, (EL, ER))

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
cl = clicks_l * duck
cr = clicks_r * duck
wl = fftconvolve(cl, irs[0])[:N] * 0.16
wr = fftconvolve(cr, irs[1])[:N] * 0.16
mixL = cl + wl + VL + EL + room * 0.003
mixR = cr + wr + VR + ER + np.roll(room, 911) * 0.003
mix = np.stack([mixL, mixR], axis=1)
k = np.clip((DUR - np.arange(N) / SR) / 1.0, 0, 1)
k *= np.clip(np.arange(N) / SR / 0.15, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.89

out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
b = ROOT / "render" / "bundle"
b.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out / "mix.wav"), "-c:a", "aac", "-b:a", "256k", str(b / "mix.m4a")], check=True)
print("mix", DUR, "s  peak", round(float(peak), 3), "ticks", len(plan.ticks()))
