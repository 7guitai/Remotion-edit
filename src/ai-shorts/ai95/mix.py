"""声・BGM・効果音を混ぜて out/ai95.wav を作る。 python3 src/ai-shorts/ai95/mix.py <効果音フォルダ>"""
import json, subprocess, sys
import numpy as np
SR = 48000
SE = sys.argv[1]
tm = json.load(open("src/ai-shorts/ai95/timing.json"))
T, TOTAL = tm["lines"], tm["total"]
N = int(TOTAL * SR)

def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def add(buf, x, at, g):
    a = int(at * SR)
    if a < len(buf):
        x = x[: len(buf) - a]
        buf[a : a + len(x)] += x * g

s = lambda i: T[i]["start"]
p = lambda i, j: T[i]["start"] + T[i]["pauses"][j]

voice = np.zeros(N, np.float32)
for i in range(len(T)):
    v = load(f"public/voice/ai95/{i:02d}.wav")
    add(voice, v * (0.11 / np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2))), s(i), 1)

# ---- 効果音 ----
def blip(f0, f1, d=0.09):
    t = np.arange(int(d * SR)) / SR
    f = f0 + (f1 - f0) * t / d
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / d * 4) * np.minimum(1, t / 0.003)).astype(np.float32)

def whoosh(d=0.3):
    t = np.linspace(0, 1, int(d * SR))
    n = np.random.default_rng(1).normal(size=len(t))
    n = np.convolve(n, np.ones(12) / 12, "same")
    return (n * np.sin(np.pi * t) ** 2).astype(np.float32)

fx = np.zeros(N, np.float32)
se = lambda name, at, g: add(fx, load(f"{SE}/{name}.mp3"), at, g)
for at in [s(i) for i in (4, 8, 10, 11, 12, 14, 15)]:
    add(fx, whoosh(), at - 0.1, 0.35)
for k in range(20):
    add(fx, blip(500 + k * 35, 700 + k * 35, 0.06), p(0, 0) + 0.1 + k * 0.07, 0.10)
for k in range(5, 20):
    add(fx, blip(300, 160, 0.12) if k == 13 else blip(880, 1000, 0.05), (k - 5) * 0.09, 0.22 if k == 13 else 0.08)
se("stupid3", p(0, 1), 0.28)
se("papa1", s(1) + 1.9, 0.25)
se("text-impact3", p(2, 0), 0.6); se("don-1", p(2, 0), 0.45)
se("surprise1", s(3), 0.25)

def steps(keys):
    out = [keys[0][0]]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        out += [a + (n - x) / (y - x) * (b - a) for n in range(x + 1, y + 1)]
    return out
A = steps([(p(4, 1) + 0.1, 0), (p(5, 0), 5), (p(6, 0), 10), (p(7, 0), 20)])
B = steps([(s(12) + 0.75, 0), (p(13, 0), 20)])
for n in range(1, 21):
    add(fx, blip(620 - n * 14, 260 - n * 5, 0.13), A[n], 0.20)      # 脱落: だんだん低く
    add(fx, blip(520 + n * 28, 760 + n * 30, 0.07), B[n], 0.13)     # 確認あり: だんだん高く
se("don-1", A[20] + 0.1, 0.4)
se("correct2", B[20] + 0.1, 0.4)
add(fx, blip(900, 180, 0.9), p(9, 1), 0.10)
se("don-1", p(9, 1) + 0.9, 0.35)
se("kira2", s(11) + 0.3, 0.22)
se("text-impact3", p(14, 0), 0.35)
se("papa1", s(15), 0.2); se("chan-chan1", p(15, 1), 0.3)

# ---- BGM: 声の間は下げ、答えの直前で止める ----
b = load("public/bgm/ai95.mp3")
b = np.resize(b, N); b *= 0.042 / np.sqrt(np.mean(b ** 2))
t = np.arange(N) / SR
env = np.ones(N, np.float32)
for i, l in enumerate(T):
    env[int(l["start"] * SR) : int((l["start"] + l["dur"]) * SR)] = 0.55
env[int((s(2) - 0.15) * SR) : int((p(2, 0) + 0.7) * SR)] = 0
k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, "same")
env *= np.clip((TOTAL - t) / 0.6, 0, 1)
mix = voice + fx + b * env
np.tanh(mix * 1.4, out=mix)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "out/ai95.wav"], input=mix.astype(np.float32).tobytes())
