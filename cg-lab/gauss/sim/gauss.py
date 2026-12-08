"""磁石の加速器（ガウス加速器）: 8段の「磁石＋鉄の玉2個」にそっと玉を転がす → data/sim.npz, data/sim.json

  python3 sim/gauss.py --save

1次元（レールの上）＋最後に机から飛び出す放物運動。
- 鉄の玉: 直径 25.4mm・67g。レールの上を転がる（並進の慣性は 7/5 倍）。
- 磁石: 25.4mm 角のネオジム（123g）、レールに固定。玉との引力のポテンシャル
  U(g) = -A / (1 + g/G0)^3（g は玉の表面と磁石の面のすき間）。
- ぶつかったとき: 玉 → 磁石 → 玉 → 玉 の順の衝突（はね返り係数 e）で勢いが伝わる（ニュートンのゆりかごと同じ）。
  磁石と、あいだの玉はほとんど動かない（テープで固定）。最後の玉はすべりながら飛び出し、すぐ転がりに変わる。
- 飛び出した玉: 磁石から離れるほど引き戻す力が弱いので、ほとんど速いまま次の段へ。
- 机の端から飛び出して、床（0.75m 下）に落ちて弾む。
時刻 t=0 は最初の玉が坂を下り終えてレールに乗った瞬間。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
D = 0.0254
R = D / 2
M_BALL = 7.85e3 * 4 / 3 * math.pi * R ** 3      # 8.4 g
M_MAG = 7.5e3 * D ** 3                           # 15 g
A = 0.84             # くっつくときに出るエネルギー [J]（1インチ角のネオジム磁石）
G0 = 0.007
E_REST = 0.96
K_ROLL = 7 / 5
MU_ROLL = 0.002      # 転がり抵抗
MU_SLIDE = 0.12      # すべり摩擦（鉄の玉とアルミのレール）
G = 9.81
N_STAGE = 8
X0 = 0.0             # 最初の玉の中心（レールの上）
V0 = 0.30            # 最初の玉の速さ [m/s]
STAGE_X0 = 0.30      # 1段目の磁石の上流側の面
PITCH = 0.250        # 段の間隔
TABLE_EDGE = STAGE_X0 + PITCH * (N_STAGE - 1) + D * 3 + 0.18   # レールの終わり＝机の端
TABLE_H = 0.75
OFFSET = -TABLE_EDGE     # シミュレーションの x → 部屋の x（机の端を部屋の x=0 に置く）
WALL_X = 3.4 - 0.015 - OFFSET   # 部屋の右の壁（幅木の手前）
RAIL_Z = TABLE_H + 0.015          # 玉の下端の高さ（レールの溝）
DT = 2e-6
REC = 2000           # 記録 [1/s]
T_END = 2.6


def U(g):
    return -A / (1 + max(g, 0.0) / G0) ** 3


def F(g):
    """引力の大きさ（すき間 g が小さくなる向き）"""
    g = max(g, 0.0)
    return 3 * A / G0 / (1 + g / G0) ** 4


def mag_face(k):
    return STAGE_X0 + k * PITCH


def stage_balls(k):
    """k 段目の磁石の下流側にくっついている玉2個の中心"""
    f = mag_face(k) + D
    return [f + R, f + D + R]


def transfer(v):
    """玉 → 磁石 → 玉 → 玉 の順の衝突。最後の玉の速さと、ほかの速さ"""
    masses = [M_BALL, M_MAG, M_BALL, M_BALL]
    vel = [v, 0.0, 0.0, 0.0]
    for i in range(3):
        m1, m2 = masses[i], masses[i + 1]
        u1, u2 = vel[i], vel[i + 1]
        p = m1 * u1 + m2 * u2
        w1 = (p - m2 * E_REST * (u1 - u2)) / (m1 + m2)
        w2 = (p + m1 * E_REST * (u1 - u2)) / (m1 + m2)
        vel[i], vel[i + 1] = w1, w2
    return vel[-1]


def step(v, u, f):
    """1ステップ: 並進 v と回転 u=ωR。f は磁石の力（+ が進む向き）"""
    if abs(v - u) < 1e-4:
        need = (2 / 7) * abs(f) / M_BALL            # 転がり続けるのに要る摩擦の加速度
        if need <= MU_SLIDE * G:
            a = f / (K_ROLL * M_BALL) - MU_ROLL * G * (1 if v > 0 else 0)
            return v + a * DT, v + a * DT
    s_ = 1.0 if v > u else -1.0
    v2 = v + (f / M_BALL - MU_SLIDE * G * s_) * DT
    u2 = u + 2.5 * MU_SLIDE * G * s_ * DT
    if (v2 - u2) * s_ < 0:                          # すべりが終わった
        w = (v2 * 2 + u2 * 5) / 7 if False else (5 * v2 + 2 * u2) / 7
        return w, w
    return v2, u2


def main():
    # 玉ごとの x(t)。玉の番号: 0 = 最初の玉、1+2k, 2+2k = k 段目の玉（2+2k が飛び出す）
    nb = 1 + 2 * N_STAGE
    n = int(T_END * REC) + 1
    t_rec = np.arange(n) / REC
    X = np.zeros((n, nb))
    Z = np.full((n, nb), RAIL_Z + R)
    pos0 = [X0] + [x for k in range(N_STAGE) for x in stage_balls(k)]
    X[:] = pos0
    events = []          # (時刻, 段, 当たる速さ, 飛び出す速さ)
    cur, x, v, t = 0, X0, V0, 0.0
    u = V0                # 回転の速さ ωR（はじめは転がっている）
    k = 0
    rec_i = 0

    def record_until(tt, xx, idx):
        nonlocal rec_i
        while rec_i < n and t_rec[rec_i] <= tt:
            X[rec_i:, idx] = xx
            rec_i += 1

    speeds = []
    while k < N_STAGE:
        face = mag_face(k)
        # 磁石へ向かう（前の段の磁石からの引き戻し＋この段の引き寄せ）。すべり／転がりを分けて計算
        while True:
            g = face - (x + R)
            f = F(g)
            if k > 0:
                f -= F(x - R - (mag_face(k - 1) + D))
            v, u = step(v, u, f)
            x += v * DT
            t += DT
            record_until(t, x, cur)
            if face - (x + R) <= 0:
                x = face - R
                break
        v_in = v
        v_out = transfer(v_in)
        record_until(t, x, cur)
        # 飛び出した玉は回っていない（すべりながら出て、摩擦でゆっくり回り始める）
        v, u = v_out, 0.0
        cur = 2 + 2 * k
        x = stage_balls(k)[1]
        events.append((t, k, v_in, v_out))
        speeds.append(v_out)
        k += 1
    # 最後の段のあと: 磁石の引き戻しを受けながら机の端まで
    while x < TABLE_EDGE:
        v, u = step(v, u, -F(x - R - (mag_face(N_STAGE - 1) + D)))
        x += v * DT
        t += DT
        record_until(t, x, cur)
    v_launch = v
    t_launch = t
    # 放物運動（空気抵抗: 球の Cd=0.47）→ 床で弾む（e=0.45）→ 転がって止まる
    z = RAIL_Z + R
    vx, vz = v, 0.0
    kd = 0.5 * 1.2 * 0.47 * math.pi * R * R / M_BALL
    bounces = []
    dt = 1e-5
    while t < T_END:
        sp = math.hypot(vx, vz)
        ax = -kd * sp * vx
        az = -G - kd * sp * vz
        if z <= R + 1e-9 and abs(vz) < 0.05:
            vz, z = 0.0, R
            az = 0.0
            ax = -0.03 * G * (1 if vx > 0 else -1 if vx < 0 else 0)   # 床を転がる
        vx += ax * dt
        vz += az * dt
        x += vx * dt
        z += vz * dt
        t += dt
        if x > WALL_X - R:
            x = WALL_X - R
            if vx > 0:
                bounces.append((t, x, vx))
                vx = -vx * 0.5
        if z < R:
            z = R
            if vz < -0.05:
                bounces.append((t, x, -vz))
                vz = -vz * 0.45
                vx *= 0.85
        while rec_i < n and t_rec[rec_i] <= t:
            X[rec_i:, cur] = x
            Z[rec_i:, cur] = z
            rec_i += 1
    land = bounces[0] if bounces else None
    info = dict(D=D, R=R, M_BALL=M_BALL, M_MAG=M_MAG, A=A, G0=G0, N_STAGE=N_STAGE, X0=X0, V0=V0, STAGE_X0=STAGE_X0,
                PITCH=PITCH, TABLE_EDGE=TABLE_EDGE, OFFSET=OFFSET, WALL_X=WALL_X, TABLE_H=TABLE_H, RAIL_Z=RAIL_Z, REC=REC,
                events=events, speeds=speeds, v_launch=v_launch, t_launch=t_launch, bounces=bounces,
                land_t=land[0] if land else None, land_x=land[1] if land else None)
    for e in events:
        print(f"stage {e[1] + 1}: t={e[0]:.4f}s in {e[2]:5.2f} m/s → out {e[3]:5.2f}")
    print(f"launch v={v_launch:.2f} m/s = {v_launch * 3.6:.1f} km/h at t={t_launch:.3f}")
    if land:
        print(f"land t={land[0]:.3f} x={land[1]:.3f} → {land[1] - TABLE_EDGE:.2f} m from the edge")
    if "--save" in sys.argv:
        (ROOT / "data").mkdir(exist_ok=True)
        np.savez_compressed(ROOT / "data" / "sim.npz", t=t_rec, x=X, z=Z)
        json.dump(info, open(ROOT / "data" / "sim.json", "w"), indent=1)
        print("saved")


if __name__ == "__main__":
    main()
