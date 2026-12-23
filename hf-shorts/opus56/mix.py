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
voice, fx = np.zeros(N, np.float32), np.zeros(N, np.float32)
for i in range(len(T)):
    v = load(f"voice/{i:02d}.wav"); add(voice, v * (0.11 / np.sqrt(np.mean(v[np.abs(v) > 0.01] ** 2))), s(i), 1)
# 効果音は Mixkit のフリー素材（se.sh で取得）。いちばん強い瞬間を、画の動きが止まる時刻に合わせる
def sample(n):
    x = load(f"se/{n}.wav"); e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); return x / e.max(), e.argmax() / SR
SE = {n: sample(n) for n in (1468, 1471, 1461, 1143, 498, 2299, 2568, 3124, 2364, 2585, 2073, 2520, 2569)}
def se(n, at, g):
    x, pk = SE[n]; cut = max(0, int((pk - at) * SR)); add(fx, x[cut:], max(0, at - pk), g)
turn = 0
def air(at, g=0.11):  # 場面の送り。風の音を3種類で回す
    global turn; se((1468, 1471, 1461)[turn % 3], at + 0.14, g); turn += 1
def tap(at, g=0.13): se(2568, at, g)      # 文字が乗る
def pick(at, g=0.12): se(3124, at, g)     # 図の要素が乗る
def big(at, g=0.24): se(2299, at, g); se(2364, at, g * 0.45)  # 大きな数字が決まる
def tick(at, g=0.05): se(2585, at, g)     # 数字が進む

for i in (3, 4, 5, 6, 8, 10, 12, 14): air(s(i))
big(p(0, 1) + 0.42); se(1143, p(2, 0) + 0.1, 0.34); air(p(2, 2)); tap(p(2, 2) + 0.2); tap(p(2, 2) + 1.03); tap(p(2, 3) + 0.08)
tap(s(3) + 0.15); big(s(3) + 0.63, 0.2)
for k in range(12): se(2073, s(4) + 0.5 + k * 0.48 + 0.07 * (k % 3), 0.07)
se(2569, p(4, 3) + 0.42, 0.24)
for k in range(9): se(2073, s(5) + 0.15 + k * 0.105, 0.05 + 0.005 * k)
se(2520, p(5, 0) + 0.12, 0.16); big(p(5, 0) + 0.08, 0.2); tap(s(6) + 0.2)
def grow(at, d=0.5, g=0.2, last=big):  # 棒が伸びる間は数字の音、止まった所で決まる音
    for k in range(6): tick(at + 0.1 + k * d / 7, 0.045)
    last(at + d, g)
air(p(6, 1) + 0.25); grow(s(7) + 0.35, last=pick, g=0.14); grow(p(7, 1) - 0.1); grow(p(7, 2) - 0.05, last=pick, g=0.14)
tap(s(8) + 0.6); big(p(9, 0) - 0.02, 0.18); big(p(9, 0) + 0.33, 0.22); air(p(9, 1)); grow(p(9, 2) + 0.1, last=pick, g=0.14); grow(p(9, 3) + 0.02, g=0.25)
tap(s(10) + 0.12); air(s(11) + 0.6); grow(p(11, 1) + 0.05); grow(p(11, 2) - 0.05, last=pick, g=0.14)
big(s(12) + 0.15, 0.18); tap(p(12, 1) + 0.05); tap(p(12, 1) + 0.82); air(p(12, 3) + 0.1); se(2569, p(12, 3) + 0.45, 0.18)
se(1143, s(13) + 0.12, 0.34); se(498, p(13, 0) + 0.08, 0.2); tap(s(14) + 0.3); tap(s(14) + 1.05); big(p(14, 0) + 0.15, 0.2)

air(s(15)); tap(s(15) + 0.15); big(p(15, 2) + 0.08, 0.2)
se(1143, s(16) + 0.12, 0.3); tap(p(16, 1) + 0.05); tap(p(16, 1) + 0.35); pick(p(16, 3)); se(2364, p(16, 3) + 0.62, 0.2); se(2520, p(16, 3) + 0.8, 0.17)

b = load("bgm.mp3")[:N]; b = np.pad(b, (0, N - len(b))); b *= 0.040 / np.sqrt(np.mean(b ** 2))
env = np.ones(N, np.float32)
for l in T: env[int(l["start"] * SR) : int((l["start"] + l["dur"]) * SR)] = 0.6
k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, "same") * np.clip((TOTAL - np.arange(N) / SR) / 0.7, 0, 1)
mix = np.tanh((voice + fx + b * env) * 1.4).astype(np.float32)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "mix.wav"], input=mix.tobytes())
