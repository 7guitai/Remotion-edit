"""音をすべて合成する（ナレーションも BGM もなし。鳴るのは玉がチューブを打つ音だけ）。

  python3 audio/make_audio.py   → audio/out/mix.wav, render/bundle/mix.m4a

- チューブ: 両端自由の棒の曲げ振動（1 : 2.76 : 5.40 : 8.93）。基音は長く、上の倍音は早く消える。
- 打った瞬間の小さな金属の「チッ」。
- ループ: 2周分を合成して2周目を切り出す → 前の周の余韻が頭につながり、つなぎ目が聞こえない。
"""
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
LOOP = plan.LOOP
N = int(2 * LOOP * SR)
L = np.zeros(N)
R = np.zeros(N)


def lp(x, f):
    return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f):
    return sosfilt(butter(2, f, "highpass", fs=SR, output="sos"), x)


def tube_tone(f, rng):
    t60 = 3.4 * (400 / f) ** 0.5
    dur = min(t60 * 1.05, 6.0)
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for ratio, amp, dec in [(1.0, 1.0, 1.0), (2.756, 0.32, 0.35), (5.404, 0.12, 0.14), (8.933, 0.05, 0.07)]:
        fr = f * ratio
        if fr > 18000:
            continue
        ph = rng.uniform(0, 2 * math.pi)
        tau = t60 * dec / 6.9
        det = 1 + rng.uniform(0.0006, 0.0015)
        out += amp * np.exp(-t / tau) * (0.7 * np.sin(2 * math.pi * fr * t + ph) + 0.3 * np.sin(2 * math.pi * fr * det * t + ph))
    return out * np.minimum(1, t / 0.0015)


def tick(rng):
    n = int(0.01 * SR)
    t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 4500) * np.exp(-t / 0.0010) * 0.6 + np.sin(2 * math.pi * rng.uniform(5200, 6200) * t) * np.exp(-t / 0.002) * 0.3


for tv, n, k in plan.strikes(loops=2):
    rng = np.random.default_rng(1000 * n + k)      # 同じ (n, k) は毎周同じ音 → ループが一致
    f = plan.hz(plan.NOTE_OF[n])
    vel = 0.85 + 0.15 * rng.random()
    # 列の位置で左右に振る（画面の手前右が短い振り子）
    pan = 0.55 * (n - (plan.NP - 1) / 2) / ((plan.NP - 1) / 2)
    g = 0.16 * vel * (300 / f) ** 0.15
    sig = tube_tone(f, rng) * g
    tk = tick(rng)
    sig[: len(tk)] += tk * 0.03 * vel
    i = int(round(tv * SR))
    sig = sig[: N - i]
    gl, gr = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    L[i:i + len(sig)] += sig * gl
    R[i:i + len(sig)] += sig * gr

# 部屋の静けさ（ごく小さく）
rng = np.random.default_rng(3)
room = lp(rng.standard_normal(N), 500) * 0.0015
L += room
R += np.roll(room, 4111)

# 残響
ir_n = int(2.2 * SR)
it = np.arange(ir_n) / SR
irs = []
for k in range(2):
    ir = rng.standard_normal(ir_n) * np.exp(-it / (1.6 / 6.9))
    ir = lp(ir, 7000) * np.minimum(1, it / 0.015)
    ir[: int(0.010 * SR)] = 0
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
wl = fftconvolve(L, irs[0])[:N]
wr = fftconvolve(R, irs[1])[:N]
mix = np.stack([L + wl * 0.10, R + wr * 0.10], axis=1)

# 2周目だけ使う
a = int(LOOP * SR)
mix = mix[a:a + int(LOOP * SR)]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.89

out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
b = ROOT / "render" / "bundle"
b.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out / "mix.wav"), "-c:a", "aac", "-b:a", "256k", str(b / "mix.m4a")], check=True)
print("mix", LOOP, "s, peak", round(float(peak), 3), "strikes", len(plan.strikes()))
