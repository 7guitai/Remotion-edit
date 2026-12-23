"""声・BGM・効果音を mix.wav にまとめる。 python3 mix.py（このフォルダで実行）"""
import json, subprocess
import numpy as np
SR = 48000
tm = json.load(open("timing.json")); T, TOTAL = tm["lines"], tm["total"]; N = int(TOTAL * SR)

def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def add(buf, x, at, g):
    a = max(0, int(at * SR)); x = x[: max(0, len(buf) - a)]; buf[a : a + len(x)] += x * g
s = lambda i: T[i]["start"]
p = lambda i, j: T[i]["start"] + T[i]["pauses"][j]
def blip(f0, f1, d=0.09):
    t = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * t / d) / SR) * np.exp(-t / d * 4) * np.minimum(1, t / 0.003)).astype(np.float32)
def whoosh(d=0.28):
    t = np.linspace(0, 1, int(d * SR)); n = np.convolve(np.random.default_rng(1).normal(size=len(t)), np.ones(14) / 14, "same")
    return (n * np.sin(np.pi * t) ** 2).astype(np.float32)

voice, fx = np.zeros(N, np.float32), np.zeros(N, np.float32)
for i in range(len(T)):
    v = load(f"voice/{i:02d}.wav"); add(voice, v * (0.11 / np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2))), s(i), 1)
# 効果音は4種類だけ: 送り（air）、文字が乗る音（tap）、数が進む音（tick）、熱い画面に切り替わる低音（hit）
def air(at, g=0.20): add(fx, whoosh(0.34), at - 0.12, g)
def tap(at, g=0.30):
    t = np.arange(int(0.12 * SR)) / SR; n = np.random.default_rng(3).normal(size=len(t))
    add(fx, ((np.sin(2 * np.pi * 190 * t) * np.exp(-t * 55) + 0.18 * n * np.exp(-t * 320)) * np.minimum(1, t / 0.001)).astype(np.float32), at, g)
def tick(at, g=0.05, f=1500): add(fx, blip(f, f * 0.9, 0.022), at, g)
def hit(at, g=0.55):
    t = np.arange(int(0.9 * SR)) / SR; f = 46 + 70 * np.exp(-t * 22)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.5) + 0.35 * np.sin(4 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12)
    add(fx, (x * np.minimum(1, t / 0.002)).astype(np.float32), at, g); add(fx, whoosh(0.4), at - 0.22, 0.32)

for i in (1, 2, 4, 6, 7, 8, 9, 10, 11, 12, 13): air(s(i))
tap(0.55); hit(1.9, 0.4); tap(p(0, 1) + 0.04, 0.5)
for k in range(14): tick(s(1) + 1.05 + k * 0.06, 0.05, 1900 - k * 70)
for k in range(26): tick(s(2) + 0.3 + k * 0.062, 0.045)
hit(p(2, 2) - 0.02)
for k in range(24): tick(s(4) + 0.1 + k * 0.062, 0.045)
tap(p(4, 0) + 0.02); air(p(4, 1) + 0.6, 0.16); tap(p(4, 2) - 0.1); tap(p(4, 3) - 0.05)
tap(s(6) + 0.1, 0.4); tap(p(6, 0) + 0.27); tap(p(6, 0) + 1.12)
tap(s(7) + 0.5); add(fx, blip(420, 70, 0.9), p(7, 1), 0.14); tap(p(7, 1) + 1.05, 0.4)
for k in range(5): tap(s(8) + 0.72 + k * 0.32, 0.24)
tap(s(9) + 0.3, 0.3)
for k in range(7): tap(p(9, 1) + 0.2 + k * 0.1, 0.17)
hit(p(9, 2) + 0.07, 0.35)
tap(s(10) + 0.1, 0.22); tap(s(10) + 0.6, 0.22); tap(p(10, 0) + 0.65); tap(p(10, 0) + 1.0, 0.42)
air(p(11, 0) + 0.3, 0.24); tap(p(11, 0) + 0.42)
for k in range(12): tick(p(12, 0) - 0.12 + k * 0.045, 0.05, 1100 + k * 50)
tap(p(12, 0) + 0.45, 0.4); air(p(12, 1) + 0.4); tap(p(12, 2) + 0.2); tap(p(12, 3) + 0.4)
tap(s(13) + 0.8, 0.45); hit(p(13, 0) + 0.02); tap(p(13, 0) + 0.45, 0.22); tap(p(13, 0) + 0.85, 0.22)

b = load("bgm.mp3")[:N]; b = np.pad(b, (0, N - len(b))); b *= 0.040 / np.sqrt(np.mean(b ** 2))
env = np.ones(N, np.float32)
for l in T: env[int(l["start"] * SR) : int((l["start"] + l["dur"]) * SR)] = 0.6
k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, "same") * np.clip((TOTAL - np.arange(N) / SR) / 0.7, 0, 1)
mix = np.tanh((voice + fx + b * env) * 1.4).astype(np.float32)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "mix.wav"], input=mix.tobytes())
