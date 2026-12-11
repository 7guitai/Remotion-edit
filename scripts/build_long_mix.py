"""ロングの仕上げ音声：ナレーション＋効果音（場面転換・章）＋静かなBGM（2曲を交互にクロスフェードでつなぐ）。
使い方: python3 scripts/build_long_mix.py <id> <bgmA.mp3> <bgmB.mp3> <sfxdir> <out.wav> [--start S --dur D]
"""
import json, subprocess, sys, wave
import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
eid, bgmA, bgmB, sfxdir, out = sys.argv[1:6]
start = float(sys.argv[sys.argv.index("--start") + 1]) if "--start" in sys.argv else 0.0
SR = 48000

def load(path, af=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", str(path)] + (["-af", af] if af else []) + ["-f", "s16le", "-ac", "1", "-ar", str(SR), "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768

ep = json.loads((ROOT / "src" / "math-long" / f"{eid}.json").read_text(encoding="utf-8"))
tm = json.loads((ROOT / "public" / "voice" / eid / "timing.json").read_text())
total = tm["total"]
dur = float(sys.argv[sys.argv.index("--dur") + 1]) if "--dur" in sys.argv else total - start
N = int(total * SR)
narr = load(ROOT / "public" / "voice" / eid / "narration.wav")[:N]
narr = np.pad(narr, (0, N - len(narr)))

# 効果音
sfx = np.zeros(N, np.float32)
wh, ch, pop = (load(Path(sfxdir) / f) for f in ("whoosh.wav", "chime.wav", "pop.wav"))
def put(sig, t, gain):
    o = int(t * SR)
    e = min(N, o + len(sig))
    if o < N:
        sfx[o:e] += sig[: e - o] * gain
for i, line in enumerate(ep["slides"]):
    s = line.get("scene")
    if not s:
        continue
    t0 = max(0, tm["starts"][i] - 0.15)
    if s["type"] == "chapter":
        put(ch, t0 + 0.2, 0.35)
    else:
        put(wh, t0, 0.22)
        if s["type"] == "big":
            rl = s.get("revealLine")
            # 答えを伏せた画面は、答えが出る瞬間に鳴らす
            put(pop, (tm["starts"][rl] - 0.15 + 0.35) if rl else t0 + 0.35, 0.18 if not rl else 0.24)

# BGM：A,B,A,B… を4秒クロスフェードでつなぐ
# 声の帯域（1〜3kHz）を少し削って、ナレーションとぶつからないようにする
EQ = "equalizer=f=1800:t=q:w=1.2:g=-6,equalizer=f=550:t=q:w=1.6:g=-5,equalizer=f=250:t=q:w=1:g=-2"
a, b = load(bgmA, EQ), load(bgmB, EQ)
X = 4 * SR
bed = np.zeros(N + max(len(a), len(b)), np.float32)
pos, k = 0, 0
while pos < N:
    tr = (a, b)[k % 2]
    seg = tr.copy()
    if pos > 0:
        seg[:X] *= np.linspace(0, 1, X)
    seg[-X:] *= np.linspace(1, 0, X)
    bed[pos : pos + len(seg)] += seg
    pos += len(seg) - X
    k += 1
bed = bed[:N]
fade = int(3 * SR)
bed[:fade] *= np.linspace(0, 1, fade)
bed[-fade:] *= np.linspace(1, 0, fade)
# BGMの大きさを約-30dB相当にそろえる（ナレーションの下に薄く）
rms = np.sqrt(np.mean(bed[: 60 * SR] ** 2)) + 1e-9
bed *= 0.013 / rms  # Neonの指摘で 2回下げた（0.032 → 0.018 → 0.013）
# ナレーション中はさらに約4dB下げる（ダッキング、0.4秒でなめらかに）
duck = np.ones(N, np.float32)
for st, d in zip(tm["starts"], tm["durs"]):
    duck[int(st * SR) : int((st + d) * SR)] = 0.5
k = int(0.4 * SR)
c = np.concatenate([[0.0], np.cumsum(duck, dtype=np.float64)])
idx = np.arange(N)
lo, hi = np.clip(idx - k // 2, 0, N), np.clip(idx + k // 2, 0, N)
duck = ((c[hi] - c[lo]) / np.maximum(1, hi - lo)).astype(np.float32)
bed *= duck

mix = narr + sfx + bed
s0, s1 = int(start * SR), int(min(total, start + dur) * SR)
mix = np.clip(mix[s0:s1], -1, 1)
with wave.open(out, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print(out, f"{(s1-s0)/SR:.1f}s")
