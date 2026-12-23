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

def load(path, af=None, ac=1):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", str(path)] + (["-af", af] if af else []) + ["-f", "s16le", "-ac", str(ac), "-ar", str(SR), "-"]
    raw = subprocess.check_output(cmd)
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    return x.reshape(-1, ac) if ac > 1 else x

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
    elif s["type"] in ("big", "diagram", "timeline"):
        # 場面転換の音は、見出し・図・年表に替わるときだけ（毎回鳴らすと単調になるため）
        put(wh, t0, 0.16)
        if s["type"] == "big":
            rl = s.get("revealLine")
            # 答えを伏せた画面は、答えが出る瞬間に鳴らす
            put(pop, (tm["starts"][rl] - 0.15 + 0.35) if rl else t0 + 0.35, 0.18 if not rl else 0.24)

# BGM：A,B,A,B… を4秒クロスフェードでつなぐ（ステレオのまま。声は中央、BGMは左右に広げる）
# 声の帯域を少し削って、ナレーションとぶつからないようにする
EQ = "equalizer=f=1800:t=q:w=1.2:g=-6,equalizer=f=550:t=q:w=1.6:g=-5,equalizer=f=250:t=q:w=1:g=-2"
a, b = load(bgmA, EQ, 2), load(bgmB, EQ, 2)
X = 4 * SR
def chain(ta, tb):
    bed = np.zeros(N + max(len(ta), len(tb)), np.float32)
    pos, k = 0, 0
    while pos < N:
        seg = (ta, tb)[k % 2].copy()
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
    return bed
L, R = chain(a[:, 0], b[:, 0]), chain(a[:, 1], b[:, 1])
M, Sd = (L + R) / 2, (L - R) / 2
M *= 0.8; Sd *= 1.4  # 中央を空けて左右に広げる
L, R = M + Sd, M - Sd
rms = np.sqrt(np.mean(((L[: 60 * SR] + R[: 60 * SR]) / 2) ** 2)) + 1e-9
g = 0.013 / rms  # Neonの指摘で 2回下げた（0.032 → 0.018 → 0.013）
# ナレーション中は約6dB下げる。文の合間（1.5秒未満）は下げたまま保ち、戻りは1.2秒かけてゆっくり（ポンピング防止）
duck = np.ones(N, np.float32)
ss, dd = tm["starts"], tm["durs"]
for j, (st, d) in enumerate(zip(ss, dd)):
    e = st + d
    if j + 1 < len(ss) and ss[j + 1] - e < 1.5:
        e = ss[j + 1]
    duck[int(st * SR) : int(e * SR)] = 0.5
k = int(1.2 * SR)
c = np.concatenate([[0.0], np.cumsum(duck, dtype=np.float64)])
idx = np.arange(N)
lo, hi = np.clip(idx - k // 2, 0, N), np.clip(idx + k // 2, 0, N)
duck = ((c[hi] - c[lo]) / np.maximum(1, hi - lo)).astype(np.float32)
L *= g * duck; R *= g * duck

s0, s1 = int(start * SR), int(min(total, start + dur) * SR)
mono = (narr + sfx)[s0:s1]
st2 = np.stack([mono + L[s0:s1], mono + R[s0:s1]], axis=1)
st2 = np.clip(st2, -1, 1)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st2 * 32767).astype(np.int16).tobytes())
print(out, f"{(s1-s0)/SR:.1f}s")
