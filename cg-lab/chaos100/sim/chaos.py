"""二重振り子100本（1本の長い軸に 14mm おきに取り付け）を、放す角度だけほんの少し変えて計算する。

  python3 sim/chaos.py [DELTA_DEG] [--save] → data/sim.npz, data/sim.json

振り子 k（0〜99）の腕2の放す角度は 90° + (k − 49.5) × DELTA。腕・おもりは前作（cg-lab/pendulum）と同じ。

腕はアルミの平棒（質量が長さ方向に分布する剛体振り子）。先端に LED のおもり。
角度 θ は真下から反時計回り（正面から見て）。軸受けにごく小さな摩擦。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

ROOT = Path(__file__).resolve().parent.parent
g = 9.81
RHO = 2700.0
W, T = 0.022, 0.006           # 平棒の幅・厚み [m]
L1, L2 = 0.30, 0.22           # 軸〜ひじ、ひじ〜先端
E = 0.016                     # 棒の端の余り（軸より外側）


def bar(L):
    """両端に E の余りのある平棒: 質量、支点からの重心、重心まわりの慣性モーメント"""
    ln = L + 2 * E
    m = RHO * ln * W * T
    return m, L / 2, m * (ln ** 2 + W ** 2) / 12


m1, a1, I1 = bar(L1)
m2, a2, I2 = bar(L2)
# ひじの軸受け（腕2側の部品は腕2に含める）と先端の LED ホルダー
M_ELB1, M_ELB2, M_TIP = 0.012, 0.018, 0.020
m1t = m1 + M_ELB1
a1 = (m1 * a1 + M_ELB1 * L1) / m1t
I1 = I1 + m1 * (L1 / 2 - a1) ** 2 + M_ELB1 * (L1 - a1) ** 2
m2t = m2 + M_ELB2 + M_TIP
a2c = (m2 * L2 / 2 + M_TIP * L2) / m2t
I2 = I2 + m2 * (L2 / 2 - a2c) ** 2 + M_ELB2 * a2c ** 2 + M_TIP * (L2 - a2c) ** 2
A = I1 + m1t * a1 ** 2 + m2t * L1 ** 2
B = m2t * L1 * a2c
C = I2 + m2t * a2c ** 2
G1 = (m1t * a1 + m2t * L1) * g
G2 = m2t * a2c * g
D1, D2 = 1.2e-5, 0.8e-5       # 軸受けの粘性摩擦 [N m s]


def rhs(t, y):
    th1, th2, w1, w2 = y
    d = th1 - th2
    c, s = math.cos(d), math.sin(d)
    f1 = -B * s * w2 * w2 - G1 * math.sin(th1) - D1 * w1 - D2 * (w1 - w2)
    f2 = B * s * w1 * w1 - G2 * math.sin(th2) - D2 * (w2 - w1)
    det = A * C - (B * c) ** 2
    return [w1, w2, (C * f1 - B * c * f2) / det, (A * f2 - B * c * f1) / det]


TH1_0, TH2_0 = 75.0, 90.0    # 放す角度 [度]
N = 100
T_END = 40.0
REC = 240                      # 記録 [Hz]


def run(delta_deg):
    ts = np.arange(0, T_END + 1e-9, 1 / REC)
    out = []
    for k in range(N):
        if k % 20 == 0:
            print("pendulum", k, flush=True)
        y0 = [math.radians(TH1_0), math.radians(TH2_0 + (k - (N - 1) / 2) * delta_deg), 0, 0]
        sol = solve_ivp(rhs, (0, T_END), y0, method="DOP853", t_eval=ts, rtol=1e-12, atol=1e-13)
        out.append(sol.y[:2].T)
    return ts, np.array(out)        # [N, T, 2]


def tips(th):
    x = L1 * np.sin(th[..., 0]) + L2 * np.sin(th[..., 1])
    z = -L1 * np.cos(th[..., 0]) - L2 * np.cos(th[..., 1])
    return np.stack([x, z], -1)


if __name__ == "__main__":
    delta = float(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else 0.01
    ts, th = run(delta)
    p = tips(th)
    # 先端の広がり: 100本の先端の、いちばん離れた2本の距離（x と z の範囲の対角で近似）
    span = np.ptp(p, axis=0)
    sep = np.hypot(span[:, 0], span[:, 1])
    print(f"m1={m1t:.3f} m2={m2t:.3f} kg  delta={delta}°")
    for thr in (0.001, 0.005, 0.02, 0.05, 0.1, 0.3):
        i = np.argmax(sep > thr)
        print(f"  先端のズレ > {thr*100:g} cm : {ts[i]:.2f} s")
    for t in range(0, int(T_END) + 1, 3):
        i = t * REC
        print(t, f"sep={sep[i]*1000:.4f} mm", "th(deg)", np.round(np.degrees(th[50, i]), 1))
    if "--save" in sys.argv:
        np.savez_compressed(ROOT / "data" / "sim.npz", theta=th.astype(np.float32), sep=sep.astype(np.float32))
        json.dump(dict(n=N, rec_hz=REC, delta_deg=delta, L1=L1, L2=L2, theta0=[TH1_0, TH2_0]), open(ROOT / "data" / "sim.json", "w"))
        print("saved")
