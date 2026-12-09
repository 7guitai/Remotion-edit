"""音をすべて合成する → audio/out/mix.wav

- コロ・円板が転がる音: 回る速さ（data/overlay.json）に比例した、木やアクリルが台をころがる低いゴロゴロ。
  ルーローの三角形は角が下に来るたびに、角を支点に倒れ込むので「コトッ」と小さく鳴る（角が下に来る角度は plan.py から）。
- 定規の間で回す音、ペンが台をこする音、作図のコンパスの音（鉛筆のさらさら）。
- 音楽: 静かなパッドとベル（D のキー）。ナレーション中は音楽を少し下げる。
audio/voice/*.wav が無いとき（VOICEVOX をまだ動かしていないとき）は、ナレーション抜きで作る。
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
OV = json.load(open(ROOT / "data" / "overlay.json"))
TL = OV["frames"]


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


def norm(x):
    return x / (np.abs(x).max() + 1e-9)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def per_frame(key):
    v = np.array([o[key] for o in TL], float)
    return np.interp(t_all, np.arange(len(v)) / plan.FPS, v)


def knock(f0=180.0, dur=0.25, bright=1.0):
    """木が台に当たる「コトッ」"""
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f0 * tt) * np.exp(-tt / 0.035) + 0.5 * np.sin(2 * math.pi * f0 * 2.7 * tt) * np.exp(-tt / 0.018)
         + 0.4 * bright * bp(rng.standard_normal(n), 1500, 6000) * np.exp(-tt / 0.006))
    return x * np.minimum(1, tt / 0.0008)


def bell(f, dur=3.0, bright=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = (np.sin(2 * math.pi * f * tt) * np.exp(-tt / 1.4) + 0.35 * bright * np.sin(2 * math.pi * f * 2.0 * tt) * np.exp(-tt / 0.5)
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
    return x * np.minimum(1, tt / att) * np.clip((dur - tt) / rel, 0, 1)


FX = [np.zeros(N), np.zeros(N)]
# ---------------------------------------------------------------- A/B/G: コロと板
roll = per_frame("roll")                        # コロの角速度 [rad/s]
rumble = lp(rng.standard_normal(N), 260) + 0.35 * bp(rng.standard_normal(N), 300, 1400)
rumble = norm(rumble) * np.clip(roll / 1.2, 0, 1.3) ** 0.8
add(FX, rumble, 0, 0.55, -0.1)
add(FX, np.roll(rumble, 3331), 0, 0.55, 0.1)
# 角が下に来るとき: (phi + phase) が 60° + 120°k を通る瞬間
ts = np.arange(0, DUR, 1 / 400)
phis = np.array([plan.rollers_at(t)[2] for t in ts])
for j, ph in enumerate(E["rollers"]["phases_deg"]):
    k = np.floor((np.degrees(phis) + ph - 60) / 120)
    for i in np.nonzero(np.diff(k) != 0)[0]:
        sp = abs(phis[i + 1] - phis[i]) * 400
        add(FX, knock(150 + 25 * j), ts[i + 1], 0.35 * min(1, sp / 1.0), -0.4 + 0.4 * j)

# ---------------------------------------------------------------- C: 定規の間で回す（アクリルがこすれる）
cal = per_frame("cal")
scr = bp(rng.standard_normal(N), 900, 5000) * np.clip(cal / 1.5, 0, 1.2)
add(FX, scr, 0, 0.12, 0.0)

# ---------------------------------------------------------------- D: コンパスで弧を描く（鉛筆のさらさら）
T0 = [s for s in E["shots"] if s["id"] == "D_build"][0]["t0"] + 0.6
for k in range(3):
    a = T0 + 2.0 + k * 1.15
    n = int(0.95 * SR)
    tt = np.arange(n) / SR
    env = np.sin(math.pi * tt / 0.95) ** 0.6
    x = bp(rng.standard_normal(n), 2500, 9000) * env * (1 + 0.4 * np.sin(2 * math.pi * 23 * tt))
    add(FX, x, a, 0.10, -0.3 + 0.3 * k)
    add(FX, knock(900, 0.08, 0.3), a - 0.1, 0.06, 0.0)       # 針を紙にさす

# ---------------------------------------------------------------- E: 転がりくらべ
rc = per_frame("race_c")
rr = per_frame("race_r")
for sp, pan, seed in ((rc, 0.35, 11), (rr, -0.35, 12)):
    g = np.random.default_rng(seed)
    x = lp(g.standard_normal(N), 500) + 0.3 * bp(g.standard_normal(N), 800, 3000)
    add(FX, norm(x) * np.clip(sp / 0.10, 0, 1.3) ** 0.8, 0, 0.35, pan)
a, b = E["race"]["roll"]
pr = np.array([2 * math.pi * plan.ease((t - a) / (b - a)) for t in ts])
k = np.floor((np.degrees(pr) - 60) / 120)
for i in np.nonzero(np.diff(k) != 0)[0]:
    add(FX, knock(320, 0.2, 0.6), ts[i + 1], 0.30, -0.35)

# ---------------------------------------------------------------- F: ペンが台をこする
dr = per_frame("drill")
pen = bp(rng.standard_normal(N), 1800, 7000) * np.clip(dr / 1.2, 0, 1.2) * (1 + 0.3 * np.sin(2 * math.pi * 31 * t_all))
add(FX, pen, 0, 0.10, 0.1)

# ---------------------------------------------------------------- 音楽（D のキー）
MUS = [np.zeros(N), np.zeros(N)]
CH = [
    (0.0, 8.6, [50, 62, 66, 69]),        # D
    (8.0, 7.6, [47, 62, 66, 71]),        # Bm
    (15.0, 7.4, [43, 59, 62, 67]),       # G
    (22.0, 6.8, [45, 61, 64, 69]),       # A
    (28.4, 4.6, [50, 62, 66, 69, 74]),   # D（名前）
    (32.4, 8.0, [47, 62, 66, 71]),       # Bm
    (40.2, 6.0, [43, 59, 62, 67]),       # G（同じ！）
    (46.0, 9.0, [45, 61, 64, 69]),       # A
    (55.0, 4.5, [50, 57, 62, 66, 69]),   # D（おわり）
]
for t0, d, notes in CH:
    x = pad([midi(m) for m in notes], d + 1.5)
    add(MUS, x, t0, 0.5, -0.25)
    add(MUS, np.roll(x, 997), t0, 0.5, 0.25)
for t0, ns in {5.1: [74, 78, 81], 28.6: [74, 78, 81, 86], 40.4: [78, 81, 86], 51.2: [81, 86]}.items():
    for k_, m in enumerate(ns):
        add(MUS, bell(midi(m), 3.5, 0.8), t0 + 0.16 * k_, 0.11, -0.4 + 0.8 * k_ / max(1, len(ns) - 1))
for k_, m in enumerate([86, 81, 78, 74, 69]):
    add(MUS, bell(midi(m), 5.0, 0.5), 55.8 + 0.35 * k_, 0.10, 0.3 - 0.15 * k_)
room = norm(lp(rng.standard_normal(N), 400) + 0.3 * bp(rng.standard_normal(N), 400, 3000))

# ---------------------------------------------------------------- ナレーション
VO = [np.zeros(N), np.zeros(N)]
duck = np.ones(N)
vdir = ROOT / "audio" / "voice"
dur = json.load(open(vdir / "durations.json"))
missing = []
for ln in E["narration"]:
    p = vdir / f"{ln['id']}.wav"
    a_, b_ = int(ln["at"] * SR), int((ln["at"] + dur[ln["id"]]) * SR)
    duck[max(0, a_ - 2400):b_ + 4800] = 0.55
    if not p.exists():
        missing.append(ln["id"])
        continue
    x, sr = sf.read(p)
    if x.ndim > 1:
        x = x.mean(axis=1)
    if sr != SR:
        from scipy.signal import resample_poly
        x = resample_poly(x, SR, sr)
    add(VO, x, ln["at"], 0.9, 0.0)
if missing:
    print("WARNING: ナレーションの wav が無いので抜いて作る:", ",".join(missing))
duck = np.convolve(duck, np.ones(9600) / 9600, "same")


def ir(sec, seed):
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    it = np.arange(n) / SR
    h = r.standard_normal(n) * np.exp(-it / (sec / 6.9))
    h = lp(h, 5000) * np.minimum(1, it / 0.01)
    h[: int(0.012 * SR)] = 0
    return h / np.sqrt(np.sum(h ** 2))


big = [ir(2.6, 1), ir(2.6, 2)]
small = [ir(0.45, 3), ir(0.45, 4)]
MG = 0.30
FG = 0.32 * (0.65 + 0.35 * duck)
mix = []
for c in (0, 1):
    m_ = MUS[c] * MG * duck
    m_ = m_ + fftconvolve(m_, big[c])[:N] * 0.35
    fx = FX[c] * FG
    fx = fx + fftconvolve(fx, small[c])[:N] * 0.25
    mix.append(m_ + fx + VO[c] + np.roll(room, 7919 * c) * 0.004)
mix = np.stack(mix, axis=1)
k = np.clip((DUR - t_all) / 1.0, 0, 1) * np.clip(t_all / 0.3, 0, 1)
mix *= k[:, None]
peak = np.abs(mix).max()
mix = np.tanh(mix / peak * 1.1) / math.tanh(1.1) * 0.89
out = ROOT / "audio" / "out"
out.mkdir(parents=True, exist_ok=True)
sf.write(out / "mix.wav", mix.astype(np.float32), SR, subtype="PCM_24")
print("ok", out / "mix.wav")
