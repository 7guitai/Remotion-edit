"""音をすべて合成する（ナレーションも BGM もなし。鳴るのはビー玉が打つバーの音だけ）。

  python3 audio/make_audio.py   → audio/out/mix.wav, render/bundle/mix.m4a, data/hits.json

- 鉄琴のバー: アルミの棒の曲げ振動（1 : 2.76 : 5.40）。基音は長く、上の倍音は早く消える。強さは衝突の速さから。
- ビー玉がガラスなので、打った瞬間に短い「チッ」という高い音を足す。
- トレー: クルミ材の板の数個の固有振動（コトッ）と、転がる音（低いざらつき）。
- レールを転がる音、ゲートが開くカチッという音、部屋の静けさ（ごく小さなノイズ）。
- 部屋の残響は合成したインパルス応答で畳み込む。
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
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)
LW = np.zeros(N)   # 残響に多めに送る分
RW = np.zeros(N)


def add(sig, t, gain=1.0, pan=0.0, wet=0.0):
    i = int(round(t * SR))
    if i >= N:
        return
    sig = sig[: N - max(i, 0)]
    if i < 0:
        sig, i = sig[-i:], 0
    gl = math.cos((pan + 1) * math.pi / 4) * gain
    gr = math.sin((pan + 1) * math.pi / 4) * gain
    L[i:i + len(sig)] += sig * gl
    R[i:i + len(sig)] += sig * gr
    if wet:
        LW[i:i + len(sig)] += sig * gl * wet
        RW[i:i + len(sig)] += sig * gr * wet


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


# ---------------------------------------------------------------- 鉄琴のバー
def bar_tone(f, vel, long=1.0):
    t60 = 2.6 * (600 / f) ** 0.45 * long
    dur = min(t60 * 1.1, 4.5)
    t = np.arange(int(dur * SR)) / SR
    out = np.zeros_like(t)
    parts = [(1.0, 1.0, 1.0), (2.756, 0.20 + 0.15 * vel, 0.30), (5.404, 0.06 + 0.10 * vel, 0.12), (8.93, 0.02 + 0.05 * vel, 0.06)]
    for ratio, amp, dec in parts:
        fr = f * ratio
        if fr > 19000:
            continue
        ph = rng.uniform(0, 2 * math.pi)
        tau = t60 * dec / 6.9
        # ごくわずかに離れた2つのモード（うなり）で金属らしい揺らぎ
        det = 1 + rng.uniform(0.0004, 0.0012)
        out += amp * np.exp(-t / tau) * (0.75 * np.sin(2 * math.pi * fr * t + ph) + 0.25 * np.sin(2 * math.pi * fr * det * t + ph))
    att = np.minimum(1, t / 0.0008)
    return out * att


def glass_tick(vel):
    n = int(0.012 * SR)
    t = np.arange(n) / SR
    nz = hp(rng.standard_normal(n), 5200) * np.exp(-t / 0.0012)
    ping = np.sin(2 * math.pi * rng.uniform(6800, 7600) * t) * np.exp(-t / 0.003)
    return (0.5 * nz + 0.35 * ping) * vel


# ---------------------------------------------------------------- 木のトレー
WOOD_MODES = [(318, 0.08), (742, 0.05), (1170, 0.035), (1840, 0.025), (2630, 0.018), (3900, 0.010)]


def wood_knock(vel):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for f, tau in WOOD_MODES:
        out += rng.uniform(0.5, 1.0) * np.sin(2 * math.pi * f * rng.uniform(0.97, 1.03) * t) * np.exp(-t / tau)
    out += 0.6 * bp(rng.standard_normal(n), 1500, 6000) * np.exp(-t / 0.002)
    return out * vel


def noise_env(env_t, env_v, lo, hi, t0, t1):
    n = int((t1 - t0) * SR)
    x = bp(rng.standard_normal(n), lo, hi)
    tt = t0 + np.arange(n) / SR
    return x * np.interp(tt, env_t, env_v)


# ---------------------------------------------------------------- イベントから音を置く
bars = {f"bar{b['i']}": b for b in plan.DESIGN["bars"]}
hits = []
for tv, kind, e in plan.events():
    if kind == "gate":
        n = int(0.06 * SR)
        t = np.arange(n) / SR
        click = (np.sin(2 * math.pi * 3150 * t) * np.exp(-t / 0.008) + 0.6 * np.sin(2 * math.pi * 5230 * t) * np.exp(-t / 0.005)
                 + 0.8 * hp(rng.standard_normal(n), 3000) * np.exp(-t / 0.0015))
        add(click, tv, 0.22, -0.1, 0.4)
        continue
    if kind in ("bar", "bar_slow"):
        b = bars[e["geom"]]
        vel = min(1.0, (e["speed"] / 1.7) ** 1.3)
        ang = math.atan2(b["c"][1], b["c"][0])
        pan = 0.45 * math.sin(ang)
        slow = kind == "bar_slow"
        g = 0.30 * (0.55 + 0.45 * vel)
        add(bar_tone(b["f"], vel, 1.6 if slow else 1.0), tv, g, pan, 0.9 if slow else 0.35)
        add(glass_tick(vel), tv, 0.10 * (0.6 if slow else 1.0), pan, 0.2)
        if kind == "bar":
            hits.append(dict(t=round(tv, 4), i=b["i"], note=b["note"]))
        continue
    if kind == "tray" and e["speed"] > 0.12:
        vel = min(1.0, e["speed"] / 3.3) ** 0.8
        add(wood_knock(vel), tv, 0.30, 0.2, 0.3)
        add(glass_tick(vel * 0.7), tv, 0.08, 0.2, 0.1)

# レールを転がる音（静止 → 出口）
tt = np.linspace(plan.RELEASE, plan.S0, 60)
sp = np.array([np.linalg.norm(plan.marble_pose(a + 1e-3)[0] - plan.marble_pose(a)[0]) / 1e-3 for a in tt])
roll = noise_env(tt, sp / sp.max(), 180, 1400, plan.RELEASE, plan.S0)
roll += 0.25 * noise_env(tt, sp / sp.max(), 2500, 5000, plan.RELEASE, plan.S0)
add(roll, plan.RELEASE, 0.10, -0.15, 0.2)

# トレーの中を転がる音（シミュレーションの位置と速さから）
FR = plan.FR
base_z = plan.DESIGN["tray"]["base"] + plan.MR
ts = np.arange(len(FR)) / plan.REC
v = np.r_[0, np.linalg.norm(np.diff(FR[:, :3], axis=0), axis=1) * plan.REC]
on = (FR[:, 2] < base_z + 0.0015) & (ts > 20.7)
env = np.where(on, np.clip(v / 1.2, 0, 1), 0.0)
env = np.convolve(env, np.ones(24) / 24, "same")
t_end_real = plan.SHOTS["G_slow"]["start"]
a0, a1 = 20.7 + plan.S0, t_end_real
rumble = noise_env(ts + plan.S0, env, 90, 900, a0, a1) + 0.3 * noise_env(ts + plan.S0, env, 1800, 4200, a0, a1)
fade = np.minimum(1, (a1 - (a0 + np.arange(len(rumble)) / SR)) / 0.3)
add(rumble * fade, a0, 0.16, 0.2, 0.15)

# 部屋の静けさ
room = lp(np.cumsum(rng.standard_normal(N)) * 0.02, 600)
room = room - lp(room, 40)
room /= np.abs(room).max()
L += room * 0.004
R += np.roll(room, 977) * 0.004

# ---------------------------------------------------------------- 残響（部屋）
ir_n = int(1.8 * SR)
it = np.arange(ir_n) / SR
irs = []
for k in range(2):
    ir = rng.standard_normal(ir_n) * np.exp(-it / (1.25 / 6.9))
    ir = lp(ir, 6500) * np.minimum(1, it / 0.012)
    ir[: int(0.008 * SR)] = 0
    irs.append(ir / np.sqrt(np.sum(ir ** 2)))
send = 0.22
wl = fftconvolve(L * send + LW, irs[0])[:N]
wr = fftconvolve(R * send + RW, irs[1])[:N]
mix = np.stack([L + wl * 0.5, R + wr * 0.5], axis=1)

# 終わりのフェード
fo = plan.EDIT["duration"] - 1.2
k = np.clip((plan.EDIT["duration"] - np.arange(N) / SR) / 1.2, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 0.95 * 1.2) / math.tanh(1.2)
mix *= 0.89

out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
json.dump(hits, open(ROOT / "data" / "hits.json", "w"))
b = ROOT / "render" / "bundle"
b.mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(out / "mix.wav"), "-c:a", "aac", "-b:a", "256k", str(b / "mix.m4a")], check=True)
print("mix", round(DUR, 2), "s, peak before norm", round(float(peak), 3), "hits", len(hits))
