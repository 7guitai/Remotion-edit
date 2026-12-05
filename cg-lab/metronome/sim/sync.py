"""32台のメトロノームの同期（板が缶の上で左右に動けるとき）。

  python3 sim/sync.py [seed] → data/sim.json

モデル（Pantaleone 2002 と同じ形）:
  振り子 i:  θ_i'' = -ω_i² sinθ_i - ε((θ_i/θ0)² - 1) θ_i' - α cosθ_i x''
  板:        x''  = -( Σ γ d²(sinθ_i)/dt² + c x' )
    α = m r / I（振り子の重心の距離 r と慣性モーメント I）, γ = m r / 板とメトロノーム全部の質量
  ε の項は、ぜんまいの脱進機（振れが小さいと押し、大きいと弱める）
  x'' は両方の式に出てくるので、毎ステップ連立で解く。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
N = 32
BPM = 120                    # 1拍 0.5 秒 → 振り子の周期 1 秒（真ん中を通るたびにカチッ）
W0 = 2 * math.pi * BPM / 120
AMP = math.radians(34)       # 振れ幅（ファン・デル・ポールの項は振れ幅 2θ0 で落ち着く）
TH0 = AMP / 2
EPS = 0.3
ALPHA = W0 ** 2 / 9.81       # 1/m
GAMMA = float(sys.argv[2]) if len(sys.argv) > 2 else 8e-4
C = 0.2                      # 缶の転がり抵抗 (1/s)
SPREAD = 0.0025              # 個体差（テンポのばらつき ±0.25%）
T_END = 50.0
DT = 1 / 2400
REC = 240                    # 記録 Hz


def run(seed, gamma=GAMMA, t_end=T_END):
    rng = np.random.default_rng(seed)
    w2 = (W0 * (1 + rng.uniform(-SPREAD, SPREAD, N))) ** 2
    ph = rng.uniform(0, 2 * math.pi, N)
    th = AMP * np.cos(ph)
    om = -AMP * W0 * np.sin(ph)
    x = 0.0
    v = -gamma * float(np.sum(np.cos(th) * om))   # 全体の運動量 0（板が流れていかない）

    def acc(th, om, v):
        s, c = np.sin(th), np.cos(th)
        f = -w2 * s - EPS * ((th / TH0) ** 2 - 1) * om          # x'' 以外の部分
        # x'' = -(γ Σ (θ'' c - θ'² s) + C v),  θ'' = f - α c x''
        num = -(gamma * np.sum(f * c - om * om * s) + C * v)
        den = 1 - gamma * ALPHA * np.sum(c * c)
        a = num / den
        return f - ALPHA * c * a, a

    steps = int(t_end / DT)
    every = int(round(1 / (DT * REC)))
    rec_th, rec_om, rec_x, ticks = [], [], [], []
    for k in range(steps + 1):
        if k % every == 0:
            rec_th.append(th.copy())
            rec_om.append(om.copy())
            rec_x.append(x)
        # RK4
        a1, b1 = acc(th, om, v)
        a2, b2 = acc(th + 0.5 * DT * om, om + 0.5 * DT * a1, v + 0.5 * DT * b1)
        a3, b3 = acc(th + 0.5 * DT * (om + 0.5 * DT * a1), om + 0.5 * DT * a2, v + 0.5 * DT * b2)
        a4, b4 = acc(th + DT * (om + 0.5 * DT * a2), om + DT * a3, v + DT * b3)
        th_n = th + DT * (om + DT / 6 * (a1 + a2 + a3))
        om_n = om + DT / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        x += DT * (v + DT / 6 * (b1 + b2 + b3))
        v += DT / 6 * (b1 + 2 * b2 + 2 * b3 + b4)
        cross = np.nonzero(np.sign(th_n) != np.sign(th))[0]
        for i in cross:
            u = th[i] / (th[i] - th_n[i])
            ticks.append((round((k + u) * DT, 5), int(i), round(float(abs(om[i])), 3)))
        th, om = th_n, om_n
    return np.array(rec_th), np.array(rec_om), np.array(rec_x), sorted(ticks)


def order(TH, OM):
    """各時刻のそろい度 R（0〜1）: 位相 φ = atan2(-θ'/ω, θ) の秩序パラメータ |mean e^{iφ}|"""
    ph = np.arctan2(-OM / W0, TH)
    return np.abs(np.mean(np.exp(1j * ph), axis=1))


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    TH, OM, X, ticks = run(seed)
    R = order(TH, OM)
    for t in range(0, int(T_END) + 1, 4):
        i = min(t * REC, len(R) - 1)
        print(f"t={t:2d}  R={R[i]:.3f}  x={X[i]*1000:+.2f}mm  swing={np.ptp(X[max(0,i-REC):i+1])*500:.2f}mm  amp={np.abs(TH[max(0,i-REC):i+1]).max(axis=0).mean():.3f}")
    if "--save" in sys.argv:
        json.dump(dict(n=N, rec_hz=REC, bpm=BPM, seed=seed, gamma=GAMMA,
                       theta=np.round(TH, 5).tolist(), omega=np.round(OM, 4).tolist(), x=np.round(X, 6).tolist(),
                       R=np.round(R, 4).tolist(), ticks=ticks), open(ROOT / "data" / "sim.json", "w"))
        print("saved", len(ticks), "ticks")
