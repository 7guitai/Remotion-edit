"""時間軸とシミュレーション結果: 動画の時刻 tv → 玉の位置、ビンに入った数、くぎに当たった音の時刻。
sim/board.py → data/sim.json, data/traj.npz。Blender・音・Remotion 用データで共有する。
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
BASE_H = 0.035
BZ = TABLE_Z + BASE_H          # シミュレーションの z=0（ビンの底）の高さ

_sim = None


def sim():
    global _sim
    if _sim is None:
        S = json.load(open(ROOT / "data" / "sim.json"))
        T = np.load(ROOT / "data" / "traj.npz")
        S["pos"] = T["pos"]
        _sim = S
    return _sim


def pos_at(tv):
    """[n, 3] シミュレーション座標の玉の位置（線形補間）"""
    s = sim()
    P = s["pos"]
    x = min(max(tv, 0.0), (len(P) - 1) / s["fps"]) * s["fps"]
    i = min(int(x), len(P) - 2)
    u = x - i
    return P[i] * (1 - u) + P[i + 1] * u


def landed(tv):
    """ゲートを開けてからビンに入った黒い玉の数"""
    s = sim()
    p = pos_at(tv)[: s["nb"]]
    # いちばん下のくぎより下まで来た玉（ビンからあふれて仕切りの上に乗った玉も数える）
    return int(np.sum(p[:, 2] < s["Z_LAST"] - s["RP"] - s["R"] - 0.001))


def bell():
    """最後の山の高さに合わせた釣り鐘の曲線: (mu, sigma, A, h0) x[m] → 高さ h0 + A exp(-(x-mu)^2 / 2 sigma^2)"""
    s = sim()
    p = s["pos"][-1][: s["nb"]]
    P, HB = s["P"], s["HB"]
    tops = []
    for k in range(-10, 11):
        m = (np.abs(p[:, 0] - k * P) < P / 2) & (p[:, 2] < HB)
        tops.append((k * P, float(p[m, 2].max() + s["R"]) if m.any() else 0.0))
    xs = np.array([t[0] for t in tops])
    hs = np.array([t[1] for t in tops])
    # 中心・幅・高さを最小二乗で合わせる（中心と幅は格子で探し、高さはそのつど解く）
    best = None
    for mu in np.linspace(-1.5 * P, 1.5 * P, 61):
        for sig in np.linspace(1.0 * P, 5.0 * P, 161):
            g = np.exp(-(xs - mu) ** 2 / (2 * sig ** 2))
            A = (g * hs).sum() / (g * g).sum()
            err = ((A * g - hs) ** 2).sum()
            if best is None or err < best[0]:
                best = (err, float(mu), float(sig), float(A))
    return best[1], best[2], best[3], tops


def export():
    n = int(round(EDIT["duration"] * FPS))
    return [landed(f / FPS) for f in range(n)]


if __name__ == "__main__":
    s = sim()
    print("counts", s["counts"])
    for tv in range(0, int(EDIT["duration"]) + 1, 2):
        print(tv, landed(tv))
    print("bell", bell()[:3])


# かき混ぜ棒（sim/board.py の STIR_* と同じ値）
STIR_Z, STIR_R, STIR_A, STIR_HZ = 0.008, 0.0012, 0.0025, 6.0


def stir_x(tv):
    return STIR_A * math.sin(2 * math.pi * STIR_HZ * tv) if tv >= sim()["gate_open"] else 0.0
