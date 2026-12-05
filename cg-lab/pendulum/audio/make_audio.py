"""音をすべて合成する: 放す瞬間のカチッ、腕が空気を切る音、3本の振り子の「音程」、ナレーション、部屋の残響。

  python3 audio/make_audio.py → audio/out/mix.wav, render/bundle/mix.m4a

- 音程: 3本それぞれ、先端の高さを音の高さにした柔らかい音（低いほど低い音）。
  そろっている間は1つの音、ズレ始めると3つの音に分かれて濁る。
- 風切り音: 先端の速さに応じたノイズ（左右は先端の位置）。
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
REL = plan.RELEASE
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


# ---------------------------------------------------------------- 振り子の状態を音のレートで
S = plan.sim()
rec = S["rec"]
TH = S["TH"]                                     # [n, T, 2]
ts_sim = np.arange(TH.shape[1]) / rec
tv_sim = np.clip(t_all - REL, 0, ts_sim[-1])
NP = S["n"]
tipx, tipz, speed = [], [], []
for k in range(NP):
    x, z = plan.tip_xz(TH[k])
    vx, vz = np.gradient(x) * rec, np.gradient(z) * rec
    tipx.append(np.interp(tv_sim, ts_sim, x))
    tipz.append(np.interp(tv_sim, ts_sim, z))
    speed.append(np.interp(tv_sim, ts_sim, np.hypot(vx, vz)) * (t_all >= REL))
RMAX = S["L1"] + S["L2"]

# ---------------------------------------------------------------- 放す瞬間（ソレノイドのカチッ＋ピンが抜ける金属音）
FX = stereo()
n = int(0.25 * SR)
tt = np.arange(n) / SR
thunk = lp(rng.standard_normal(n), 900) * np.exp(-tt / 0.012) * 1.8
thunk += np.sin(2 * math.pi * 140 * tt) * np.exp(-tt / 0.03) * 0.8
click = hp(rng.standard_normal(n), 4000) * np.exp(-tt / 0.0015) * 1.2
ring = sum(a * np.sin(2 * math.pi * f * tt) * np.exp(-tt / d) for f, a, d in [(3150, 0.25, 0.05), (5230, 0.15, 0.03), (7400, 0.1, 0.02)])
add(FX, thunk + click + ring, REL - 0.07, 0.35, 0.35)

# ---------------------------------------------------------------- 風切り音
WL, WR = stereo()
for k in range(NP):
    nz = bp(rng.standard_normal(N), 300, 2600)
    env = np.clip(speed[k] / 4.5, 0, 1.4) ** 1.8
    env = np.convolve(env, np.ones(480) / 480, "same")
    pan = np.clip(tipx[k] / RMAX, -1, 1) * 0.7
    sig = nz * env * 0.04
    WL += sig * np.cos((pan + 1) * math.pi / 4)
    WR += sig * np.sin((pan + 1) * math.pi / 4)

# ---------------------------------------------------------------- 3本の音程（先端が高いほど高い音、2オクターブ弱）
TL, TR = stereo()
fade_in = np.clip((t_all - 1.0) / 2.0, 0, 1)
fade_out = np.clip((DUR - 1.5 - t_all) / 3.0, 0, 1)
for k in range(NP):
    h = np.clip((tipz[k] + RMAX) / (2 * RMAX), 0, 1)
    h = np.convolve(h, np.ones(960) / 960, "same")
    f = 174.6 * 2 ** (h * 1.6)
    ph = 2 * math.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    trem = 1 + 0.06 * np.sin(2 * math.pi * (0.4 + 0.07 * k) * t_all)
    pan = (k - 1) * 0.55
    sig = tone * trem * fade_in * fade_out * 0.016
    TL += sig * np.cos((pan + 1) * math.pi / 4)
    TR += sig * np.sin((pan + 1) * math.pi / 4)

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
t0 = 42.5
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
