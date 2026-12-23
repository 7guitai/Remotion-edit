"""声・BGM・効果音の共通部品。各フォルダの mix.py から from sound import * で使い、最後に finish() を呼ぶ。"""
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
# 効果音は Mixkit のフリー素材（tools/se.sh で取得）。いちばん強い瞬間を、画の動きが止まる時刻に合わせる
def sample(n):
    x = load(f"../tools/se/{n}.wav"); e = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same")); return x / e.max(), e.argmax() / SR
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
def grow(at, d=0.5, g=0.2, last=big):  # 棒が伸びる間は数字の音、止まった所で決まる音
    for k in range(6): tick(at + 0.1 + k * d / 7, 0.045)
    last(at + d, g)
def subscribe(at, text, btn):  # kit.js の subscribe() に合わせる
    se(1143, at + 0.12, 0.3); tap(text + 0.05); tap(text + 0.35); pick(btn); se(2364, btn + 0.62, 0.2); se(2520, btn + 0.8, 0.17)
def finish():
    b = load("bgm.mp3")[:N]; b = np.pad(b, (0, N - len(b))); b *= 0.040 / np.sqrt(np.mean(b ** 2))
    env = np.ones(N, np.float32)
    for l in T: env[int(l["start"] * SR) : int((l["start"] + l["dur"]) * SR)] = 0.6
    k = int(0.12 * SR); env = np.convolve(env, np.ones(k) / k, "same") * np.clip((TOTAL - np.arange(N) / SR) / 0.7, 0, 1)
    mix = np.tanh((voice + fx + b * env) * 1.4).astype(np.float32)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000", "-ac", "2", "mix.wav"], input=mix.tobytes())
