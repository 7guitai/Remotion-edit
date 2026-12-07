"""羽と鉄の玉の落下を計算する → data/sim.npz, data/sim.json

  python3 sim/fall.py --save

- 鉄の玉（直径4cm・268g）: 空気の抵抗は小さいので、空気ありでも自由落下にごく弱い抵抗（2次）だけ入れる。
  下のゴムのパッドで跳ね返る（はね返り係数 0.28）。
- 羽（長さ12cm・0.1g）
  - 空気なし: 玉とまったく同じ自由落下。回りもしない。パッドに着いたらそのまま止まる。
  - 空気あり: 2次の抵抗で終端速度 0.55 m/s 前後に落ち着き、そこに「落ち葉の揺れ」をのせる
    （横にゆれ、ゆれの端で落ちる速さがゆるみ、ゆれの向きに傾く。ゆっくり向きを変えながら落ちる）。
    着いたら 0.25 秒かけて平らに寝る。
時刻 t=0 が手を離す（扉が開き始める）瞬間。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
G = 9.81
REC = 1000                     # 記録の刻み [1/s]
T_END = 4.0
DT = 1.0 / REC

# 寸法 [m]（Blender と共有）
TUBE_R_IN = 0.105              # 筒の内半径
DOOR_Z = 1.560                 # 扉の上面の高さ
PAD_Z = 0.140                  # パッドの上面の高さ
RB = 0.020                     # 玉の半径
FEATHER_T = 0.002              # 羽の厚み（中心の高さの基準）
BALL_XY = (-0.050, 0.0)
FEATHER_XY = (0.045, 0.0)
FEATHER_YAW0 = math.pi / 3        # 羽の向き（扉の右半分に斜めにのせる）
FEATHER_YAW1 = 1.5 * math.pi       # 空気ありで着いたときの向き（y 方向 = 玉に重ならない）
FEATHER_L = 0.120
M_BALL = 7.85e3 * 4 / 3 * math.pi * RB ** 3      # 0.263 kg
M_FEATHER = 0.0001
E_PAD = 0.28
DOOR_OPEN = 0.045              # 扉が開ききるまでの時間 [s]


def ball(air):
    """玉の中心の高さと、跳ねた時刻・速さ"""
    n = int(T_END * REC) + 1
    z = np.empty(n)
    zc, v = DOOR_Z + RB, 0.0
    # 空気あり: 0.5 ρ Cd A v^2 / m（ρ=1.2, Cd=0.47）
    k = 0.5 * 1.2 * 0.47 * math.pi * RB ** 2 / M_BALL if air else 0.0
    hits = []
    for i in range(n):
        z[i] = zc
        sub = 10
        for _ in range(sub):
            a = -G + k * v * v * (1 if v < 0 else -1)
            v += a * DT / sub
            zc += v * DT / sub
            if zc < PAD_Z + RB:
                zc = PAD_Z + RB
                if abs(v) > 0.05:
                    hits.append((i * DT, abs(v)))
                    v = -v * E_PAD
                else:
                    v = 0.0
    return z, hits


def feather_vac():
    n = int(T_END * REC) + 1
    t = np.arange(n) * DT
    z0 = DOOR_Z + FEATHER_T / 2
    z = np.maximum(z0 - 0.5 * G * t * t, PAD_Z + FEATHER_T / 2)
    land = math.sqrt(2 * (z0 - PAD_Z - FEATHER_T / 2) / G)
    P = np.zeros((n, 6))                 # x, y, z, yaw, tilt_axis_angle, tilt
    P[:, 0], P[:, 1], P[:, 2] = FEATHER_XY[0], FEATHER_XY[1], z
    P[:, 3] = FEATHER_YAW0
    return P, land


def feather_air():
    n = int(T_END * REC) + 1
    P = np.zeros((n, 6))
    VT = 0.56
    k = G / VT ** 2
    W = 2 * math.pi / 1.05             # ゆれの角速度
    z, vz = DOOR_Z + FEATHER_T / 2, 0.0
    land = None
    yaw_rate = None
    for i in range(n):
        t = i * DT
        ramp = 1 - math.exp(-max(t - 0.12, 0) / 0.35) if t > 0.12 else 0.0
        ph = W * t
        if land is None:
            # 下向きの速さ: 抵抗で終端速度へ。ゆれの端（横の速さが 0）でゆるむ
            target = VT * (1 + 0.42 * ramp * math.cos(2 * ph))
            a = -G + k * vz * vz * (VT / target) ** 2
            vz += a * DT
            z += vz * DT
            if z <= PAD_Z + FEATHER_T / 2:
                z = PAD_Z + FEATHER_T / 2
                land = t
        amp = 0.022 * ramp
        cx = 0.015 + (FEATHER_XY[0] - 0.015) * math.exp(-t / 0.3)
        cy = 0.006 * math.sin(0.7 * t)
        al = 0.35 + 0.33 * t                 # ゆれの向き
        tl = t if land is None else land
        s = amp * math.sin(W * tl)
        x = cx + s * math.cos(al)
        y = cy + s * math.sin(al)
        P[i, :3] = (x if land is None else P[i - 1, 0], y if land is None else P[i - 1, 1], z)
        # 向き: 着いたとき y 方向（玉に重ならない）になるように、ゆっくり回る
        if yaw_rate is None:
            yaw_rate = (FEATHER_YAW1 - FEATHER_YAW0) / 2.62
        P[i, 3] = FEATHER_YAW0 + yaw_rate * tl
        # 傾き: ゆれの速さの向きに傾く（最大 約26°）＋ 羽軸の根元がわずかに下
        tilt = 0.46 * ramp * math.cos(W * tl)
        if land is not None:
            tilt *= max(0.0, 1 - (t - land) / 0.25)
        P[i, 4] = al
        P[i, 5] = tilt
    return P, land


def main():
    t = np.arange(int(T_END * REC) + 1) * DT
    ba, hits_a = ball(True)
    bv, hits_v = ball(False)
    fv, land_v = feather_vac()
    fa, land_a = feather_air()
    land_ba = hits_a[0][0]
    land_bv = hits_v[0][0]
    info = dict(REC=REC, DT=DT, G=G, TUBE_R_IN=TUBE_R_IN, DOOR_Z=DOOR_Z, PAD_Z=PAD_Z, RB=RB, FEATHER_T=FEATHER_T,
                BALL_XY=BALL_XY, FEATHER_XY=FEATHER_XY, FEATHER_YAW0=FEATHER_YAW0, FEATHER_L=FEATHER_L, M_BALL=M_BALL, M_FEATHER=M_FEATHER,
                DOOR_OPEN=DOOR_OPEN, land_ball_air=land_ba, land_ball_vac=land_bv, land_feather_vac=land_v,
                land_feather_air=land_a, hits_air=hits_a, hits_vac=hits_v, ratio=M_BALL / M_FEATHER)
    print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in info.items() if not k.startswith("hits")}, ensure_ascii=False))
    print("hits vac", [(round(a, 3), round(b, 2)) for a, b in hits_v][:5])
    # 筒の壁に当たっていないか（羽の両端）
    ends = []
    for P in (fa, fv):
        for s in (-1, 1):
            ex = P[:, 0] + s * FEATHER_L / 2 * np.cos(P[:, 3])
            ey = P[:, 1] + s * FEATHER_L / 2 * np.sin(P[:, 3])
            ends.append(np.hypot(ex, ey).max())
    print("feather end max radius", [round(e, 4) for e in ends], "tube", TUBE_R_IN)
    if "--save" in sys.argv:
        (ROOT / "data").mkdir(exist_ok=True)
        np.savez_compressed(ROOT / "data" / "sim.npz", t=t, ball_air=ba, ball_vac=bv, feather_air=fa, feather_vac=fv)
        json.dump(info, open(ROOT / "data" / "sim.json", "w"), indent=1)
        print("saved")


if __name__ == "__main__":
    main()
