"""音をすべて合成する → audio/out/mix.wav

- 板をふるわせる音: 時間軸どおりの高さの正弦波（高い音ほど小さめにして耳に痛くないように）。音を変えるときは高さがすべるように上がる。
- 砂の音: 砂がはねる量（シミュレーションから。data/timeline.json の act）に合わせた、さらさら・ぱちぱちという音。
- 音楽: 静かなパッドとベル（A のキー。板の音 220 Hz = A と合う）。
- 部屋の空気: ごく小さいノイズ。ナレーション中は音楽を少し下げる。
"""
import json, math, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import plan  # noqa: E402

SR = 48000
E = plan.E
DUR = E["duration"]
N = int(DUR * SR)
rng = np.random.default_rng(5)
t_all = np.arange(N) / SR
TL = json.load(open(ROOT / "data" / "timeline.json"))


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


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


def norm(x):
    return x / (np.abs(x).max() + 1e-9)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def per_frame(key):
    """毎フレームの値 → 音のサンプルごとの値（なめらかに）"""
    v = np.array([o[key] for o in TL], float)
    tf = np.arange(len(v)) / plan.FPS
    return np.interp(t_all, tf, v)


def bell(f, dur=3.0, bright=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * tt) * np.exp(-tt / 1.4)
         + 0.35 * bright * np.sin(2 * math.pi * f * 2.0 * tt) * np.exp(-tt / 0.5)
         + 0.12 * bright * np.sin(2 * math.pi * f * 3.01 * tt) * np.exp(-tt / 0.2))
    return x * np.minimum(1, tt / 0.004)


def pad(freqs, dur, cutoff=1100, att=2.0, rel=2.0, det=0.004):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = np.zeros(n)
    for f in freqs:
        for d in (1 - det, 1.0, 1 + det):
            ph = rng.random() * 2 * math.pi
            for h in range(1, 7):
                x += np.sin(2 * math.pi * f * d * h * tt + ph * h) / h * 0.25
    x = lp(x, cutoff)
    env = np.minimum(1, tt / att) * np.clip((dur - tt) / rel, 0, 1)
    return x * env


# ---------------------------------------------------------------- 板をふるわせる音（主役）
hz = np.array([plan.at(t)["hz"] for t in np.arange(0, DUR, 1 / 200)])
vol = np.array([plan.at(t)["vol"] for t in np.arange(0, DUR, 1 / 200)])
tk = np.arange(len(hz)) / 200
hz = np.interp(t_all, tk, hz)
vol = np.interp(t_all, tk, vol)
ph = 2 * math.pi * np.cumsum(hz) / SR
tone = np.sin(ph) + 0.10 * np.sin(2 * ph) + 0.03 * np.sin(3 * ph)
# 高い音ほど耳にきつく感じるので小さく
loud = (hz / 220.0) ** -0.42
TONE = tone * vol * loud
# 板のびりびり（ごく小さい、少しゆらぐ倍音）
TONE += 0.04 * np.sin(2 * ph + 0.3 * np.sin(2 * math.pi * 7 * t_all)) * vol * loud

# ---------------------------------------------------------------- 砂の音
act = per_frame("act")
vf = per_frame("vol")
grain = np.zeros(N)
# ぱちぱち: 粒が板に当たる小さな音を、はねる量に比例した頻度でばらまく
rate = 2200 * act / 0.05 * (vf > 0.01)
ev = rng.random(N) < rate / SR
amp = rng.random(N) ** 2
grain[ev] = amp[ev] * (rng.integers(0, 2, ev.sum()) * 2 - 1)
click = np.exp(-np.arange(64) / 6.0) * np.sin(np.arange(64) * 1.9)
grain = fftconvolve(grain, click)[:N]
grain = hp(grain, 1500)
hiss = bp(rng.standard_normal(N), 3000, 11000) * np.sqrt(np.clip(act / 0.05, 0, 3)) * vf
SAND_L = norm(grain) * 0.55 + norm(hiss) * 0.20
SAND_R = norm(np.roll(grain, 377)) * 0.55 + norm(np.roll(hiss, 911)) * 0.20

# ---------------------------------------------------------------- 音楽（A のキー）
MUS = stereo()
CH = [  # (時刻, 長さ, 和音)
    (0.0, 6.5, [45, 57, 61, 64]),      # A
    (5.6, 6.2, [42, 57, 61, 66]),      # F#m
    (11.2, 5.8, [38, 54, 57, 62]),     # D
    (16.4, 7.2, [40, 56, 59, 64]),     # E（なぜ？）
    (23.0, 6.0, [42, 57, 61, 66]),     # F#m
    (28.4, 5.8, [38, 54, 57, 62]),     # D
    (33.6, 5.0, [40, 56, 59, 64]),     # E
    (38.2, 8.4, [45, 57, 61, 64, 69]),  # A（クラドニ図形）
    (46.0, 5.0, [38, 54, 57, 62]),     # D
    (50.4, 6.6, [45, 52, 57, 61, 64]),  # A（おわり）
]
for t0, d, notes in CH:
    x = pad([midi(m) for m in notes], d + 1.5)
    add(MUS, x, t0, 0.5, -0.25)
    add(MUS, np.roll(x, 997), t0, 0.5, 0.25)
# ベル: 模様ができあがるたび、きらっと
SPARK = {5.4: [76, 81], 12.4: [78, 83], 23.8: [81, 85], 30.5: [83, 88], 34.7: [85, 90], 38.4: [88, 93]}
for t0, ns in SPARK.items():
    for k, m in enumerate(ns):
        add(MUS, bell(midi(m), 3.5, 0.8), t0 + 1.0 + 0.18 * k, 0.11, -0.4 + 0.8 * k)
# 名前が出るところ: やわらかい上昇
for k, m in enumerate([69, 73, 76, 81]):
    add(MUS, bell(midi(m), 4.0, 0.6), 38.9 + 0.22 * k, 0.12, -0.3 + 0.2 * k)
for k, m in enumerate([81, 76, 73, 69, 64]):
    add(MUS, bell(midi(m), 5.0, 0.5), 51.0 + 0.35 * k, 0.10, 0.3 - 0.15 * k)

# 部屋の空気
room = lp(rng.standard_normal(N), 400) + 0.3 * bp(rng.standard_normal(N), 400, 3000)
room = norm(room)

# ---------------------------------------------------------------- ナレーション
VO = stereo()
duck = np.ones(N)
dur = json.load(open(ROOT / "audio" / "voice" / "durations.json"))
for ln in E["narration"]:
    x, sr = sf.read(ROOT / "audio" / "voice" / f"{ln['id']}.wav")
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        from scipy.signal import resample_poly
        x = resample_poly(x, SR, sr)
    add(VO, x, ln["at"], 0.9, 0.0)
    a, b = int(ln["at"] * SR), int((ln["at"] + dur[ln["id"]]) * SR)
    duck[max(0, a - 2400):b + 4800] = 0.55
duck = np.convolve(duck, np.ones(9600) / 9600, "same")

# ---------------------------------------------------------------- 残響（スタジオ）
def ir(sec, seed):
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    it = np.arange(n) / SR
    h = r.standard_normal(n) * np.exp(-it / (sec / 6.9))
    h = lp(h, 5000) * np.minimum(1, it / 0.01)
    h[: int(0.012 * SR)] = 0
    return h / np.sqrt(np.sum(h ** 2))


big = [ir(2.6, 1), ir(2.6, 2)]
room_ir = [ir(0.5, 3), ir(0.5, 4)]
MG = 0.30
TG = 0.085 * (0.6 + 0.4 * duck)      # ナレーション中は板の音も少し下げる
SG = 0.030 * (0.6 + 0.4 * duck)
L = MUS[0] * MG * duck
R_ = MUS[1] * MG * duck
L = L + fftconvolve(L, big[0])[:N] * 0.35
R_ = R_ + fftconvolve(R_, big[1])[:N] * 0.35
tL, tR = TONE * TG, TONE * TG
tL = tL + fftconvolve(tL, room_ir[0])[:N] * 0.25
tR = tR + fftconvolve(tR, room_ir[1])[:N] * 0.25
mixL = L + tL + SAND_L * SG + VO[0] + room * 0.004
mixR = R_ + tR + SAND_R * SG + VO[1] + np.roll(room, 7919) * 0.004
mix = np.stack([mixL, mixR], axis=1)
k = np.clip((DUR - t_all) / 1.0, 0, 1) * np.clip(t_all / 0.3, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.89


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)


for a_, b_, name in ((0.5, 5.3, "VOのみ"), (7.0, 9.0, "板の音+VO"), (13.8, 15.0, "板の音のみ"), (40, 44, "高い音+VO")):
    s_ = slice(int(a_ * SR), int(b_ * SR))
    print(name, round(db(mix[s_, 0]), 1), "dB")
out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
print("ok", out / "mix.wav")
