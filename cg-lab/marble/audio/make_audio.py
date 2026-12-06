"""音をすべて合成する（ナレーションも BGM もなし）。 python3 audio/make_audio.py → audio/out/mix.wav

- 真ちゅうのバー: ビー玉が当たる音程（棒の曲げ振動 1 : 2.76 : 5.40）。
- レールに落ちる: ガラス玉が鋼の棒に当たる「カチッ」。
- 転がる: レールの上はざらつきのある細い音（速さとともに強く）。
- 戻り: 木の受け皿に入る「コトッ」。出口: 小さな「チッ」。昇降機: モーターのかすかなうなり。
- ループ: 2周分を合成して2周目を切り出す。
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


def bp(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, f):
    return sosfilt(butter(2, f, "lowpass", fs=SR, output="sos"), x)


def hp(x, f):
    return sosfilt(butter(2, f, "highpass", fs=SR, output="sos"), x)


def add(sig, t, gain, pan):
    i = int(round(t * SR))
    if i >= N:
        return
    sig = sig[: N - i]
    gl, gr = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    L[i:i + len(sig)] += sig * gain * gl
    R[i:i + len(sig)] += sig * gain * gr


def bar_tone(f, rng):
    t60 = 2.4 * (700 / f) ** 0.4
    t = np.arange(int(t60 * 1.1 * SR)) / SR
    out = np.zeros_like(t)
    for ratio, amp, dec in [(1.0, 1.0, 1.0), (2.756, 0.30, 0.3), (5.404, 0.10, 0.12)]:
        fr = f * ratio
        ph = rng.uniform(0, 2 * math.pi)
        det = 1 + rng.uniform(0.0005, 0.0012)
        out += amp * np.exp(-t / (t60 * dec / 6.9)) * (0.75 * np.sin(2 * math.pi * fr * t + ph) + 0.25 * np.sin(2 * math.pi * fr * det * t + ph))
    return out * np.minimum(1, t / 0.0006)


def glass_click(rng, bright=1.0):
    n = int(0.04 * SR)
    t = np.arange(n) / SR
    out = hp(rng.standard_normal(n), 3500) * np.exp(-t / 0.0012) * 0.7
    for f0, tau in [(rng.uniform(2900, 3400), 0.010), (rng.uniform(5200, 6100), 0.006), (rng.uniform(8200, 9400), 0.004)]:
        out += bright * np.sin(2 * math.pi * f0 * t) * np.exp(-t / tau) * 0.35
    return out


def wood_knock(rng):
    n = int(0.2 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f, tau in [(290, 0.05), (690, 0.035), (1220, 0.02), (2100, 0.012)]:
        out += rng.uniform(0.5, 1) * np.sin(2 * math.pi * f * t) * np.exp(-t / tau)
    return out + 0.5 * bp(rng.standard_normal(n), 1200, 5000) * np.exp(-t / 0.002)


def pan_of(x):
    return float(np.clip(x / 0.25, -1, 1)) * 0.6


SEG = {kind: (t0, t1) for t0, t1, f, kind in plan.SEGS}
for t, kind, info, i in plan.events(loops=2):
    rng = np.random.default_rng(hash((kind, info, i)) % (2 ** 32))
    if kind == "bar":
        b = plan.BARS[info]
        add(bar_tone(plan.hz(b["note"]), rng), t, 0.20, pan_of(b["x"]))
        add(glass_click(rng, 0.6), t, 0.05, pan_of(b["x"]))
    elif kind == "land":
        r = plan.RAILS[info]
        add(glass_click(rng), t, 0.10, pan_of(r["x0"]))
        add(glass_click(rng, 0.5), t + 0.045, 0.03, pan_of(r["x0"]))       # 小さく1回跳ねる
    elif kind == "home":
        add(wood_knock(rng), t, 0.16, pan_of(plan.XL))
        add(glass_click(rng, 0.4), t, 0.04, pan_of(plan.XL))
    elif kind == "exit":
        add(glass_click(rng, 0.5), t + 0.05, 0.05, pan_of(plan.XL))
    elif kind == "rail_on":
        r = plan.RAILS[info]
        t0, t1 = SEG[f"rail{info}"]
        T = t1 - t0
        n = int(T * SR)
        u = np.arange(n) / n
        env = (0.35 + 0.65 * u) * np.minimum(1, u * 25) * np.minimum(1, (1 - u) * 60)
        x = bp(rng.standard_normal(n), 700, 3200) * 0.6 + bp(rng.standard_normal(n), 3500, 7000) * 0.25
        # 支えの腕を通るときの小さなコツコツ
        for ua in (0.12, 0.5, 0.88):
            k = int(ua * n)
            x[k:k + 400] += np.sin(2 * math.pi * 1800 * np.arange(min(400, n - k)) / SR) * np.exp(-np.arange(min(400, n - k)) / 60) * 0.6
        xs = r["x0"] + (r["x1"] - r["x0"]) * u
        pans = np.clip(xs / 0.25, -1, 1) * 0.6
        gl, gr = np.cos((pans + 1) * math.pi / 4), np.sin((pans + 1) * math.pi / 4)
        i0 = int(round(t * SR))
        m = min(n, N - i0)
        L[i0:i0 + m] += (x * env * gl)[:m] * 0.035
        R[i0:i0 + m] += (x * env * gr)[:m] * 0.035

# 昇降機のモーター（低いうなり、ねじの回転で少し揺れる）
rng = np.random.default_rng(5)
tt = np.arange(N) / SR
hum = (np.sin(2 * math.pi * 96 * tt) * 0.5 + np.sin(2 * math.pi * 192 * tt) * 0.3 + lp(rng.standard_normal(N), 300) * 2.0)
hum *= 1 + 0.15 * np.sin(2 * math.pi * plan.SCREW_RPS * tt)
pl = pan_of(plan.XL)
L += hum * 0.004 * math.cos((pl + 1) * math.pi / 4)
R += hum * 0.004 * math.sin((pl + 1) * math.pi / 4)
room = lp(rng.standard_normal(N), 500) * 0.0012
L += room
R += np.roll(room, 3001)

ir_n = int(1.6 * SR)
it = np.arange(ir_n) / SR
irs = []
for k in range(2):
    ir = rng.standard_normal(ir_n) * np.exp(-it / (1.1 / 6.9))
    ir = lp(ir, 7000) * np.minimum(1, it / 0.012)
    ir[: int(0.008 * SR)] = 0
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
mix = np.stack([L + fftconvolve(L, irs[0])[:N] * 0.12, R + fftconvolve(R, irs[1])[:N] * 0.12], axis=1)
a = int(LOOP * SR)
mix = mix[a:a + int(LOOP * SR)]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.2) / math.tanh(1.2) * 0.89
out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
b = ROOT / "render" / "bundle"
b.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out / "mix.wav"), "-c:a", "aac", "-b:a", "256k", str(b / "mix.m4a")], check=True)
print("mix", LOOP, "s peak", round(float(peak), 3), "events", len(plan.events()))
