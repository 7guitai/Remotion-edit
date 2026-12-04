"""ナレーション＋効果音＋BGM を合成する。

  python audio/make_audio.py   → audio/out/mix.wav

- カードを置く音: 紙が当たる短いノイズ（積み上げのタイムラプスはパラパラと連なる）
- 引き抜く音: ピンセットのカチッ＋紙がこすれる音
- 崩れる音: MuJoCo の接触イベント（カードどうし＝紙の音、テーブル＝フェルトの鈍い音）。スローは低く長く
- BGM: 積むあいだはオルゴール風の分散和音、引き抜く場面は低い持続音だけ、崩れる直前は無音、最後に和音
"""
import json
import math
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
SFX = np.zeros((N, 2))
MUS = np.zeros((N, 2))
VOX = np.zeros(N)


def put(buf, sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig, i = sig[-i:], 0
    sig = sig[: N - i]
    gl, gr = math.cos((pan + 1) * math.pi / 4) * gain, math.sin((pan + 1) * math.pi / 4) * gain
    if buf.ndim == 1:
        buf[i:i + len(sig)] += sig * gain
    else:
        buf[i:i + len(sig), 0] += sig * gl
        buf[i:i + len(sig), 1] += sig * gr


def bp(x, lo, hi, o=2):
    return sosfilt(butter(o, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, f, o=2):
    return sosfilt(butter(o, f, "lowpass", fs=SR, output="sos"), x)


def paper(dec=0.006, lo=1200, hi=7000, body=900):
    n = int((dec * 8 + 0.01) * SR)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), lo, hi) * np.exp(-t / dec)
    x += 0.35 * np.sin(2 * math.pi * body * rng.uniform(0.85, 1.15) * t) * np.exp(-t / (dec * 1.5))
    return x / (np.abs(x).max() + 1e-9)


def felt(dec=0.02):
    n = int((dec * 8 + 0.01) * SR)
    t = np.arange(n) / SR
    x = bp(rng.standard_normal(n), 120, 900) * np.exp(-t / dec)
    return x / (np.abs(x).max() + 1e-9)


# ---------------------------------------------------------------- 効果音
pos_x = plan.LAYOUT_POS[:, 0]
dens = {}
for tv, kind, e in plan.events():
    if kind == "place":
        ci = e["card"]
        g = 0.22 if e["slow"] else 0.06
        put(SFX, paper(0.004, 1500, 8000, 700), tv, g, float(np.clip(pos_x[ci] * 1.6, -0.7, 0.7)))
        continue
    if kind == "pull":
        # ピンセットでつまむ音 → 紙のこすれ
        n = int(0.012 * SR)
        t = np.arange(n) / SR
        click = np.sin(2 * math.pi * 4200 * t) * np.exp(-t / 0.002) + 0.6 * bp(rng.standard_normal(n), 3000, 9000) * np.exp(-t / 0.001)
        put(SFX, click, tv - 0.03, 0.25)
        n = int(plan.PULL_DUR * 1.25 * SR)
        t = np.arange(n) / SR
        env = np.sin(np.pi * np.clip(t / (plan.PULL_DUR * 1.25), 0, 1)) ** 0.7
        scrape = bp(rng.standard_normal(n), 1800, 9000) * env * (0.6 + 0.4 * np.sin(2 * math.pi * 31 * t))
        put(SFX, scrape, tv, 0.20)
        continue
    sp = e["speed"]
    if sp < 0.08:
        continue
    slow = e["slow"]
    key = (round(tv / 0.012), slow)
    dens[key] = dens.get(key, 0) + 1
    if dens[key] > 6:                  # 同じ瞬間の音が多すぎるときは間引く
        continue
    v = min(1.0, (sp / 1.2) ** 1.1)
    pan = float(rng.uniform(-0.6, 0.6))
    if kind == "table":
        s = felt(0.05 if slow else 0.018)
        if slow:
            s = lp(s, 400)
        put(SFX, s, tv, 0.30 * v, pan)
    else:
        s = paper(0.02 if slow else 0.006, 500 if slow else 1200, 3500 if slow else 7500, 350 if slow else 900)
        put(SFX, s, tv, 0.16 * v, pan)

# 崩れるときの「ザッ」という塊の音と、スローの低いうなり
ct = plan.tv_of_sim(plan.INFO["collapse_t"])
n = int(1.1 * SR)
t = np.arange(n) / SR
whoosh = bp(rng.standard_normal(n), 300, 5000) * np.exp(-((t - 0.35) / 0.25) ** 2)
put(SFX, whoosh, ct, 0.16)
gs = plan.SHOTS["G_slow"]
n = int((gs["end"] - gs["start"]) * SR)
t = np.arange(n) / SR
rumble = lp(rng.standard_normal(n), 220) * np.minimum(1, t / 0.6) * np.minimum(1, (t[-1] - t) / 1.0)
put(SFX, rumble / np.abs(rumble).max(), gs["start"], 0.10)

# ---------------------------------------------------------------- BGM
def pluck(f, dur=1.6, bright=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for h, a in ((1, 1.0), (2, 0.45 * bright), (3, 0.22 * bright), (4, 0.1 * bright), (6, 0.04 * bright)):
        x += a * np.sin(2 * math.pi * f * h * t) * np.exp(-t * (2.2 + 1.6 * h))
    return x * np.minimum(1, t / 0.003)


def note(name):
    names = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
    p, o = name[:-1], int(name[-1])
    return 440 * 2 ** ((names[p] + 12 * (o + 1) - 69) / 12)


BPM = 104
beat = 60 / BPM
prog = [["D4", "F#4", "A4", "D5"], ["B3", "D4", "F#4", "B4"], ["G3", "B3", "D4", "G4"], ["A3", "C#4", "E4", "A4"]]
t = 0.25
end_music = 20.4
k = 0
while t < end_music:
    ch = prog[(k // 8) % 4]
    pat = [0, 1, 2, 3, 2, 1, 2, 3]
    f = note(ch[pat[k % 8]])
    fade = min(1.0, (end_music - t) / 1.5)
    put(MUS, pluck(f * 2, 1.4, 0.6), t, 0.10 * fade, -0.25 if k % 2 else 0.25)
    if k % 8 == 0:
        put(MUS, pluck(note(ch[0]) / 2, 3.0, 0.3), t, 0.14 * fade)
    t += beat / 2
    k += 1

# 引き抜く場面: 低い持続音（崩れる 0.6 秒前で止める）
d0, d1 = 20.6, ct - 0.6
n = int((d1 - d0) * SR)
tt = np.arange(n) / SR
drone = sum(a * np.sin(2 * math.pi * f * tt + p) for f, a, p in ((73.4, 1.0, 0), (110.0, 0.5, 1), (146.8, 0.25, 2)))
drone *= np.minimum(1, tt / 2.0) * np.minimum(1, (tt[-1] - tt) / 0.15) * (0.8 + 0.2 * np.sin(2 * math.pi * 0.25 * tt))
put(MUS, drone, d0, 0.045)
# 最後の和音
for i, nm in enumerate(["D3", "A3", "D4", "F#4", "A4"]):
    put(MUS, pluck(note(nm), 4.5, 0.4), 40.2 + i * 0.06, 0.09)

# ---------------------------------------------------------------- ナレーション
durs = json.load(open(ROOT / "audio" / "voice" / "durations.json"))
for nar in plan.EDIT["narration"]:
    v, sr = sf.read(ROOT / "audio" / "voice" / f"{nar['id']}.wav")
    if v.ndim > 1:
        v = v.mean(1)
    put(VOX, v, nar["at"], 0.9)

# ナレーション中は BGM と効果音を下げる
env = np.abs(VOX)
env = np.convolve(env, np.ones(2400) / 2400, "same")
duck = 1 - 0.55 * np.clip(env / 0.02, 0, 1)
duck = np.convolve(duck, np.ones(4800) / 4800, "same")
MUS *= duck[:, None]
SFX *= (0.6 + 0.4 * duck)[:, None]

# 部屋の残響（効果音と BGM に薄く）
it = np.arange(int(0.9 * SR)) / SR
ir = [lp(rng.standard_normal(len(it)), 6000) * np.exp(-it / 0.12) for _ in range(2)]
ir = [x / np.sqrt(np.sum(x ** 2)) for x in ir]
wet = np.stack([fftconvolve(SFX[:, c] + MUS[:, c], ir[c])[:N] for c in range(2)], axis=1)
mix = SFX + MUS + 0.18 * wet + VOX[:, None]
k = np.clip((DUR - np.arange(N) / SR) / 0.8, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.9
out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
print("mix", DUR, "s, peak before", round(float(peak), 3))
