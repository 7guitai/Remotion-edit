"""音をすべて合成する → audio/out/mix.wav, render/bundle/mix.m4a

- 扉が開く音: ばねで弾ける金属のカチャッ（扉が下で止まるコツッ）。
- 玉がパッドに当たる音: シミュレーションの跳ねた時刻と速さから、ゴムのドスッ（スローでは低く長く）。
- 羽が着く音: 空気ありのときだけ、ごく小さなサッ。
- 真空ポンプ: 回り始めてから、モーターのうなり＋ポンプのカタカタ（カメラが離れるカットでは小さく）。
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
# 筒の左右の位置（パン）: カットごとに、画面の中の筒の位置から
PAN = {"air": -0.35, "vac": 0.35}
segs = []                         # (tube, tv0, tv1, release, speed)
for s in plan.EDIT["shots"]:
    for tube in ("air", "vac"):
        if s[tube] in ("drop", "slow"):
            segs.append((tube, s["start"], s["end"], s["release"], s.get("speed", 1.0)))


def place(ts, tube):
    """シミュレーションの時刻 → それが見えている各カットの動画の時刻と速さ"""
    out = []
    for tb, a, b, r, sp in segs:
        if tb != tube:
            continue
        tv = r + ts / sp
        if a <= tv < b:
            out.append((tv, sp))
    return out


for tube in ("air", "vac"):
    pan = PAN[tube]
    # 扉が開く
    for tv, sp in place(0.0, tube):
        slow = sp < 0.5
        k = 0.5 if slow else 1.0
        add(FX, tick(3400 * k, 0.004 / k), tv, 0.30, pan)
        add(FX, thud(220 * k, 0.02 / k, 0.3, 0.3), tv, 0.18, pan)
        for tv2, sp2 in place(S["DOOR_OPEN"], tube):
            add(FX, ring([(1500 * k, 0.5, 1.0), (2400 * k, 0.3, 0.6)], 0.03 / k, 0.4), tv2, 0.10, pan)
    # 玉がパッドに当たる
    hits = S["hits_air"] if tube == "air" else S["hits_vac"]
    for ts, v in hits:
        for tv, sp in place(ts, tube):
            slow = sp < 0.5
            k = 0.5 if slow else 1.0
            g = min(1.0, v / 5.3) ** 0.8
            add(FX, thud(95 * k, 0.06 / k, 0.5, 0.7), tv, 0.28 * g, pan)
            add(FX, tick(900 * k, 0.006 / k), tv, 0.10 * g, pan)
    # 羽が着く（空気ありだけ、ごく小さく）
    if tube == "air":
        for tv, sp in place(S["land_feather_air"], tube):
            add(FX, swish(0.12, 1500, 6000), tv - 0.03, 0.035, pan)

# ---------------------------------------------------------------- 真空ポンプ
P = plan.EDIT["pump"]
PUMP = np.zeros(N)
i0 = int(P["start"] * SR)
tt = np.arange(N - i0) / SR
spin = np.minimum(1, tt / 0.8)                            # 回り始め
f_motor = 50 * (0.6 + 0.4 * spin)
ph = 2 * math.pi * np.cumsum(f_motor) / SR
motor = 0.5 * np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph + 0.4)
rattle = bp(rng.standard_normal(len(tt)), 600, 3000) * (0.5 + 0.5 * np.sin(ph * 0.5) ** 8)
hiss = bp(rng.standard_normal(len(tt)), 2000, 9000) * np.exp(-tt / 1.8)  # 空気が吸い出される音
sig = (motor * 0.6 + rattle * 0.25) * spin + hiss * 0.35
PUMP[i0:] = sig / np.abs(sig).max()
# カメラが近いカット（C）では大きく、それ以外は小さく
pump_gain = np.full(N, 0.05)
for s in plan.EDIT["shots"]:
    a, b = int(s["start"] * SR), int(s["end"] * SR)
    if s["id"] == "C_pump":
        pump_gain[a:b] = 0.09
    elif s["id"] in ("E_slow", "F_why"):
        pump_gain[a:b] = 0.025
pump_gain = np.convolve(pump_gain, np.ones(4800) / 4800, "same")
FX[0][:] += PUMP * pump_gain * 0.9
FX[1][:] += PUMP * pump_gain * 1.1
# スイッチを入れる音
add(FX, tick(2200, 0.003), P["start"] - 0.05, 0.3, 0.4)

# ---------------------------------------------------------------- スローの低いうなり、説明の和音、最後の和音
BG = stereo()


def pad_(t0, t1, freqs, gain, fade=0.8):
    n = int((t1 - t0) * SR)
    tt_ = np.arange(n) / SR
    env = np.minimum(1, tt_ / fade) * np.minimum(1, (t1 - t0 - tt_) / fade)
    for f, a in freqs:
        for det, pan in ((0.997, -0.5), (1.003, 0.5)):
            add(BG, a * env * np.sin(2 * math.pi * f * det * tt_) * (1 + 0.2 * np.sin(2 * math.pi * 0.2 * tt_)), t0, gain, pan)


for s in plan.EDIT["shots"]:
    if s["vac"] == "slow":
        pad_(s["start"], s["end"], [(55.0, 0.6), (82.4, 0.35), (110.0, 0.2)], 0.05, 1.2)
    if s["vac"] == "freeze":
        pad_(s["start"], s["start"] + 7.0, [(146.8, 0.5), (220.0, 0.35), (293.7, 0.3), (370.0, 0.2)], 0.025, 1.0)
        pad_(s["start"] + 7.0, s["end"], [(130.8, 0.5), (196.0, 0.35), (261.6, 0.3), (329.6, 0.2)], 0.025, 1.0)
g = plan.EDIT["shots"][-1]
pad_(g["release"] + 2.6, DUR, [(174.6, 0.5), (261.6, 0.4), (349.2, 0.35), (440.0, 0.25), (523.3, 0.16)], 0.03, 1.5)
# 「同時に着いた！」のあとの小さなきらっ
d = plan.EDIT["shots"][3]
add(BG, ring([(1760, 0.5, 1.0), (2640, 0.35, 0.8), (3520, 0.2, 0.5)], 0.25, 1.5), d["release"] + S["land_ball_vac"] + 0.15, 0.05, 0.2)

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
