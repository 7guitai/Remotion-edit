"""時間軸（edit.json）→ 各時刻の板のゆれ方。Blender（rt.py）・音・Remotion 用データの共通の元。
モード (n, m): W = [cos(nπx)cos(mπy) + cos(mπx)cos(nπy)]/2。n, m とも偶数なので中心（支える軸）は大きくゆれる場所。
周波数は n²+m² に比例（板の曲げ振動は波数の2乗に比例）。"""
import json, math
from pathlib import Path
E = json.load(open(Path(__file__).resolve().parent / "edit.json"))
FPS = E["fps"]
NF = int(round(E["duration"] * FPS))
MODES = E["modes"]

def smooth(u):
    u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)

def freq_of(n, m):
    return E["f0"] * (n * n + m * m)

def at(t):
    """→ dict(modes=[(n,m,weight)], A=砂をはねる強さ 0〜1, hz=音の高さ, vol=音の大きさ 0〜1, deform=板の見せ方の曲がり[m], dphase)"""
    on, off = E["tone_on"], E["tone_off"]
    cur = 0
    for i, md in enumerate(MODES[1:], 1):
        if t >= md["glide"][0]:
            cur = i
    md = MODES[cur]
    modes = [(md["n"], md["m"], 1.0)]
    hz = freq_of(md["n"], md["m"])
    A = 1.0
    if cur > 0 and t < md["glide"][1]:
        g0, g1 = md["glide"]; u = (t - g0) / (g1 - g0)
        p = MODES[cur - 1]; k = smooth(u)
        modes = [(p["n"], p["m"], 1 - k), (md["n"], md["m"], k)]
        h0, h1 = freq_of(p["n"], p["m"]), hz
        hz = h0 * (h1 / h0) ** smooth(u)
        A = 1 - 0.8 * math.sin(math.pi * u)   # 共鳴からはずれる間はあまりゆれない
    env = smooth((t - on) / 1.4) * (1 - smooth((t - off) / 1.2))
    D = E["deform"]
    dk = smooth((t - D["in"][0]) / (D["in"][1] - D["in"][0])) * (1 - smooth((t - D["out"][0]) / (D["out"][1] - D["out"][0])))
    return dict(modes=modes, A=A * env, hz=hz, vol=A * env, deform=D["amp"] * dk, dk=dk,
                dphase=math.sin(2 * math.pi * D["hz"] * (t - D["in"][0])))

def shot_at(t):
    for s in E["shots"]:
        if s["t0"] <= t < s["t1"]:
            return s
    return E["shots"][-1]
