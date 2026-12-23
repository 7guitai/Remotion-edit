"""声・BGM・効果音を mix.wav にまとめる。 python3 mix.py <効果音フォルダ>（このフォルダで実行）"""
import json, subprocess, sys
import numpy as np
SR, SE = 48000, sys.argv[1]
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
se = lambda n, at, g: add(fx, load(f"{SE}/{n}.mp3"), at, g)
tick = lambda at, k=0, g=0.10: add(fx, blip(760 + k * 40, 900 + k * 40, 0.05), at, g)
for i in (1, 2, 4, 6, 7, 8, 9, 10, 11, 12, 13): add(fx, whoosh(), s(i) - 0.08, 0.28)
for k in range(15): tick(0.05 + k * 0.105, 0, 0.05)
add(fx, blip(700, 420, 0.2), 1.7, 0.22); add(fx, blip(950, 620, 0.2), 1.8, 0.18)
se("don-1", p(0, 2) - 0.05, 0.42)
add(fx, blip(900, 300, 1.6), s(1) + 0.9, 0.06)
for k in range(24): tick(s(2) + 0.1 + k * 0.1, k * 0.4, 0.04)
se("text-impact3", p(2, 2), 0.5)
for k in range(24): tick(s(4) + k * 0.108, 0, 0.04)
se("papa1", p(4, 1), 0.18); add(fx, blip(500, 900, 0.4), p(4, 1) + 0.5, 0.12)
tick(p(4, 2) - 0.1, 4, 0.2); tick(p(4, 3) - 0.05, 10, 0.2)
se("tsukkomi-1", p(6, 0) + 0.45, 0.25); tick(p(6, 0) + 1.0, 8, 0.2); se("text-impact3", p(6, 1), 0.3)
add(fx, blip(700, 90, 0.8), p(7, 1) + 0.25, 0.25); se("don-1", p(7, 1) + 0.65, 0.35)
tick(s(8) + 1.1, 6, 0.15); tick(s(8) + 1.6, 6, 0.15); tick(p(8, 1), 10, 0.18)
for k in range(8): add(fx, blip(300 - k * 8, 180, 0.09), p(9, 1) + 0.45 + k * 0.13, 0.16)
se("text-impact3", p(9, 3) - 0.05, 0.4)
for k in range(3): tick(p(10, 0) + 0.2 + k * 0.23, k * 2, 0.15)
se("tsukkomi-1", p(10, 0) + 1.0, 0.25)
add(fx, blip(400, 1100, 0.3), p(11, 0) + 0.1, 0.18); se("don-1", p(11, 0) + 0.4, 0.3)
se("kira2", p(12, 0) + 0.4, 0.25); tick(p(12, 1), 0, 0.15); add(fx, blip(600, 250, 0.5), p(12, 2), 0.16)
for k in range(4): tick(p(13, 0) - 0.05 + k * 0.22, k * 4, 0.2)

b = load("bgm.mp3")[:N]; b = np.pad(b, (0, N - len(b))); b *= 0.040 / np.sqrt(np.mean(b ** 2))
env = np.ones(N, np.float32)
for l in T: env[int(l["start"] * SR) : int((l["start"] + l["dur"]) * SR)] = 0.6
k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, "same") * np.clip((TOTAL - np.arange(N) / SR) / 0.7, 0, 1)
mix = np.tanh((voice + fx + b * env) * 1.4).astype(np.float32)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "mix.wav"], input=mix.tobytes())
