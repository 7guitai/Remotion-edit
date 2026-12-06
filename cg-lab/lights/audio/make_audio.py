"""音をすべて合成する（ナレーションなし）。 python3 audio/make_audio.py → audio/out/mix.wav

- 玉が山の頂上に来るたびに、中心からの距離（輪）ごとの音程でガラスのような「ポーン」を鳴らす。
  同じ輪で同時に頂上に来た玉の数で強さを決める → 波紋は内から外へのアルペジオ、ほかの模様はそれぞれのリズムになる。
- 下にやわらかい和音のパッド（D の和音。ループに合わせてゆっくり明るさが変わる）。
- ループ: 2 周分を合成して 2 周目を使う。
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
rng = np.random.default_rng(11)


def lp(x, f):
    return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)


# 輪: 中心からの距離で 10 段
NRING = 10
ring = np.minimum((plan.RAD / 1.15 * NRING).astype(int), NRING - 1)
SCALE = [0, 2, 4, 7, 9]
NOTES = [62 + 12 * (k // 5) + SCALE[k % 5] for k in range(NRING)]   # D4 から上へ（外ほど高い）


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def plink(f):
    dur = 2.2
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    for ratio, amp, tau in [(1.0, 1.0, 0.9), (2.0, 0.25, 0.4), (3.01, 0.12, 0.25), (4.2, 0.05, 0.12)]:
        out += amp * np.sin(2 * math.pi * f * ratio * t + rng.uniform(0, 6.28)) * np.exp(-t / tau)
    return out * np.minimum(1, t / 0.004)


TONES = [plink(hz(n)) for n in NOTES]

# 頂上の検出（240 Hz で 2 周分）
RATE = 240
ts = np.arange(int(2 * LOOP * RATE) + 2) / RATE
prev2 = prev1 = None
count = 0
last = np.full(NRING, -9.0)
REFRACT = 0.30                 # 同じ輪は 0.3 秒に 1 回まで
for k, t in enumerate(ts):
    _, n = plan.height(t % LOOP)
    if prev2 is not None:
        peak = (prev1 > prev2) & (prev1 >= n) & (prev1 > 0.45)
        if peak.any():
            tp = ts[k - 1]
            for r in range(NRING):
                c = int((peak & (ring == r)).sum())
                if c < 4 or tp - last[r] < REFRACT:
                    continue
                last[r] = tp
                g = 0.05 * min(1.0, c / 10) ** 0.6
                pan = float(np.clip(np.mean(plan.U[peak & (ring == r)]), -1, 1)) * 0.6
                sig = TONES[r]
                i = int(tp * SR)
                m = min(len(sig), N - i)
                L[i:i + m] += sig[:m] * g * math.cos((pan + 1) * math.pi / 4)
                R[i:i + m] += sig[:m] * g * math.sin((pan + 1) * math.pi / 4)
                count += 1
    prev2, prev1 = prev1, n

# パッド（D・A・F#・E を重ねた、ゆっくり揺れる和音）
tt = np.arange(N) / SR
pad = np.zeros(N)
for note, a in [(38, 0.5), (50, 0.35), (57, 0.25), (62, 0.2), (66, 0.14), (69, 0.1), (76, 0.06)]:
    f = hz(note)
    for det in (-0.7, 0.0, 0.7):
        pad += a * np.sin(2 * math.pi * (f + det * f / 440) * tt + rng.uniform(0, 6.28))
bright = 0.5 + 0.5 * np.sin(2 * math.pi * tt / LOOP)
pad = lp(pad, 900) * (0.6 + 0.4 * bright)
L += pad * 0.010
R += np.roll(pad, 2400) * 0.010

ir_n = int(3.0 * SR)
it = np.arange(ir_n) / SR
irs = []
for k in range(2):
    ir = rng.standard_normal(ir_n) * np.exp(-it / (2.6 / 6.9))
    ir = lp(ir, 6000) * np.minimum(1, it / 0.02)
    ir[: int(0.015 * SR)] = 0
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
mix = np.stack([L + fftconvolve(L, irs[0])[:N] * 0.22, R + fftconvolve(R, irs[1])[:N] * 0.22], axis=1)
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
print("mix", LOOP, "s peak", round(float(peak), 3), "notes (2 loops)", count)
