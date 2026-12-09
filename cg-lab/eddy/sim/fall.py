"""磁石（ネオジム、直径15mm・長さ15mm・20g）がパイプ（長さ1m）を落ちる → data/sim.json

  python3 sim/fall.py --save

うず電流のブレーキ: 力 = k × 速さ（上向き）。k はパイプの材料で決まり、終端速度 v_t = m g / k。
  銅 v_t = 0.20 m/s（1m を約5秒）、アルミ 0.33 m/s（約3秒）、透明（アクリル）0。
パイプに入りかけ・出かけは、磁石のまわりの銅が少ないのでブレーキが弱い（3cm でなめらかに変える）。
磁石はパイプの上 6cm の台から落とし、パイプの下 12cm のスポンジに落ちる。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
G = 9.81
H_MAG = 0.015
M = 7.5e3 * math.pi * 0.0075 ** 2 * H_MAG      # 約 20g
PIPE_L = 1.0
GAP_TOP = 0.06               # 台からパイプの上まで（磁石の下端）
GAP_BOT = 0.12               # パイプの下からスポンジまで
VT = {"acrylic": None, "alu": 0.33, "copper": 0.20}
REC = 1000
T_END = 7.0


def fall(kind):
    """磁石の下端の高さ z（パイプの上 = 0、下向きが負）の時系列"""
    vt = VT[kind]
    k = 0.0 if vt is None else M * G / vt
    z, v = GAP_TOP, 0.0
    floor = -PIPE_L - GAP_BOT
    n = int(T_END * REC) + 1
    zs = np.empty(n)
    t_in = t_out = t_land = None
    dt = 1.0 / REC / 20
    for i in range(n):
        zs[i] = z
        for _ in range(20):
            # 磁石の中心がパイプの中にある割合（入口・出口の 3cm でなめらかに）
            zc = z + H_MAG / 2
            a_in = min(1.0, max(0.0, (0.0 - zc) / 0.03))
            a_out = min(1.0, max(0.0, (zc + PIPE_L) / 0.03))
            f = k * v * min(a_in, a_out) if z > floor else 0.0
            acc = -G - f / M
            v += acc * dt
            z += v * dt
            if z <= floor:
                z, v = floor, 0.0
        t = i / REC
        if t_in is None and z < 0:
            t_in = t
        if t_out is None and z + H_MAG < -PIPE_L:
            t_out = t
        if t_land is None and z <= floor + 1e-9:
            t_land = t
    return zs, dict(t_in=t_in, t_out=t_out, t_land=t_land, through=(t_out - t_in) if t_out else None)


if __name__ == "__main__":
    out = dict(REC=REC, H_MAG=H_MAG, M=M, PIPE_L=PIPE_L, GAP_TOP=GAP_TOP, GAP_BOT=GAP_BOT, VT=VT)
    for kind in VT:
        zs, info = fall(kind)
        out[kind] = info
        out[kind + "_z"] = [round(float(x), 5) for x in zs]
        print(kind, {k: round(v, 3) if v else v for k, v in info.items()})
    print("free fall 1m:", round(math.sqrt(2 * 1.0 / G), 3), "s", "mass", round(M * 1000, 1), "g")
    if "--save" in sys.argv:
        json.dump(out, open(ROOT / "data" / "sim.json", "w"))
        print("saved")
