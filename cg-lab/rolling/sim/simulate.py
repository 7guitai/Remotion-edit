"""坂を転がる2つの球を MuJoCo で計算して data/sim_<race>.json に書き出す。

  python3 sim/simulate.py race1   # 同じ大きさ・同じ重さ（中身ありのアルミ球 vs 中空の鉄球）
  python3 sim/simulate.py race2   # 大きくて重い中空の鉄球 vs 小さくて軽い中身ありの木の球

坂（板の上面）の形: 傾き THETA の斜面 → 半径 RF の円弧 → 平らな床。終わりにフェルトの止め。
x が進む向き、z が上。レーンは y = ±LANE。
"""
import json
import math
import sys
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

THETA = math.radians(12.0)
RF = 0.5            # 円弧の半径
ZF = 0.040          # 平らな部分の板の上面の高さ
XF = 0.0            # 円弧が平らになる x
L_INCL = 1.90       # 斜面（直線部分）の長さ
X_END = 1.75        # 止め（フェルト）の手前の面
X_FINISH = 0.90     # ゴールライン
X_FELT = 1.30       # ここから先はフェルトのマット（転がりを止める）
LANE = 0.085        # レーンの中心 |y|
G = 9.81

# 円弧の上端（斜面とつながる点）と斜面の上端
P1 = (XF - RF * math.sin(THETA), ZF + RF * (1 - math.cos(THETA)))
P0 = (P1[0] - L_INCL * math.cos(THETA), P1[1] + L_INCL * math.sin(THETA))
S_GATE = 0.20       # 斜面の上端から、スタートのゲートまでの距離（球の前端をゲートにそろえる）
GAP = 0.003


def s_start(R):
    return S_GATE - R - GAP


def surface_z(x):
    """板の上面の高さ"""
    if x >= XF:
        return ZF
    if x >= P1[0]:
        return ZF + RF - math.sqrt(max(0.0, RF * RF - (x - XF) ** 2))
    return P1[1] + (P1[0] - x) * math.tan(THETA)


def contact_on_incline(s):
    """斜面の上端から s の位置の板の上面の点"""
    return (P0[0] + s * math.cos(THETA), P0[1] - s * math.sin(THETA))


BALLS = {
    "race1": [
        # 中身ありのアルミ球（直径 8cm）
        dict(name="solid", R=0.040, rho=2700.0, r_in=0.0, lane=-LANE),
        # 中空の鉄球（直径 8cm・厚さ 4.6mm）: 重さをアルミ球と同じにする
        dict(name="hollow", R=0.040, rho=7850.0, r_in=None, lane=+LANE),
    ],
    "race2": [
        # 小さくて軽い木の球（直径 5cm・ブナ）
        dict(name="solid", R=0.025, rho=700.0, r_in=0.0, lane=-LANE),
        # 大きくて重い中空の鉄球（直径 12cm・厚さ 3mm）
        dict(name="hollow", R=0.060, rho=7850.0, r_in=0.057, lane=+LANE),
    ],
}


def shell_mass(R, r, rho):
    return rho * 4 / 3 * math.pi * (R ** 3 - r ** 3)


def finish(balls):
    """中空の球の内径（race1 は重さが同じになるように）・重さ・慣性モーメントを決める"""
    if balls[1]["r_in"] is None:
        m = shell_mass(balls[0]["R"], 0.0, balls[0]["rho"])
        R, rho = balls[1]["R"], balls[1]["rho"]
        r3 = R ** 3 - m / (rho * 4 / 3 * math.pi)
        balls[1]["r_in"] = r3 ** (1 / 3)
    for b in balls:
        R, r = b["R"], b["r_in"]
        b["m"] = shell_mass(R, r, b["rho"])
        b["k"] = 0.4 * (R ** 5 - r ** 5) / (R ** 3 - r ** 3) / R ** 2   # I = k m R^2
        b["I"] = b["k"] * b["m"] * R * R
    return balls


def build_xml(balls):
    geoms = []
    th = 0.03
    # 斜面（直線）
    cx, cz = (P0[0] + P1[0]) / 2, (P0[1] + P1[1]) / 2
    nx, nz = math.sin(THETA), math.cos(THETA)   # 上向きの法線
    geoms.append(f'<geom type="box" size="{L_INCL / 2 + 0.002} 0.3 {th}" pos="{cx - nx * th} 0 {cz - nz * th}" '
                 f'euler="0 {math.degrees(THETA)} 0" class="board"/>')
    # 円弧（細かい板に分ける）
    n = 40
    for i in range(n):
        a0, a1 = THETA * (1 - i / n), THETA * (1 - (i + 1) / n)
        pa = (XF - RF * math.sin(a0), ZF + RF * (1 - math.cos(a0)))
        pb = (XF - RF * math.sin(a1), ZF + RF * (1 - math.cos(a1)))
        am = (a0 + a1) / 2
        ln = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        mx, mz = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        nx, nz = math.sin(am), math.cos(am)
        geoms.append(f'<geom type="box" size="{ln / 2 + 0.0015} 0.3 {th}" pos="{mx - nx * th} 0 {mz - nz * th}" '
                     f'euler="0 {math.degrees(am)} 0" class="board"/>')
    # 平らな部分（板）→ フェルトのマット
    geoms.append(f'<geom type="box" size="{(X_FELT - XF) / 2} 0.3 {th}" pos="{(X_FELT + XF) / 2} 0 {ZF - th}" class="board"/>')
    geoms.append(f'<geom type="box" size="{(X_END + 0.2 - X_FELT) / 2} 0.3 {th}" pos="{(X_END + 0.2 + X_FELT) / 2} 0 {ZF - th}" class="mat"/>')
    # 止め（フェルトを貼った板）
    geoms.append(f'<geom type="box" size="0.03 0.3 0.05" pos="{X_END + 0.03} 0 {ZF + 0.05}" class="felt"/>')
    bodies = []
    for b in balls:
        sx, sz = contact_on_incline(s_start(b["R"]))
        px, pz = sx + b["R"] * math.sin(THETA), sz + b["R"] * math.cos(THETA)
        I = b["I"]
        bodies.append(f'''
    <body name="{b["name"]}" pos="{px} {b["lane"]} {pz}">
      <freejoint/>
      <inertial pos="0 0 0" mass="{b["m"]}" diaginertia="{I} {I} {I}"/>
      <geom type="sphere" size="{b["R"]}" class="ball"/>
    </body>''')
    return f'''<mujoco>
  <option timestep="0.0002" gravity="0 0 -{G}" integrator="implicitfast" cone="elliptic"/>
  <default>
    <default class="board"><geom friction="0.6 0.005 0.0001" condim="3" contype="1" conaffinity="2" solref="0.002 1"/></default>
    <default class="felt"><geom friction="0.25 0.005 0.0001" condim="3" contype="1" conaffinity="2" solref="0.03 5"/></default>
    <default class="mat"><geom friction="0.8 0.005 0.0025" condim="6" contype="1" conaffinity="2" solref="0.004 1"/></default>
    <default class="ball"><geom contype="2" conaffinity="1" condim="3" friction="0.6 0.005 0.0001" solref="0.002 1"/></default>
  </default>
  <worldbody>
    {"".join("    " + g + chr(10) for g in geoms)}
    {"".join(bodies)}
  </worldbody>
</mujoco>'''


def theory(balls):
    """転がり落ちる時間の理論値（斜面＋円弧の高さの差だけで速さが決まる）"""
    out = {}
    for b in balls:
        a = G * math.sin(THETA) / (1 + b["k"])
        out[b["name"]] = dict(a_incline=a, v_flat=math.sqrt(2 * G * (contact_on_incline(s_start(b["R"]))[1] - ZF) / (1 + b["k"])))
    return out


def run(race):
    balls = finish([dict(b) for b in BALLS[race]])
    model = mujoco.MjModel.from_xml_string(build_xml(balls))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)
    T = 4.5 if race == "race1" else 4.5
    HZ = 240
    every = int(round(1 / (HZ * model.opt.timestep)))
    frames = []
    hits = []
    in_contact = {b["name"]: False for b in balls}
    felt_id = model.ngeom - 1 - len(balls)
    ball_geom = {model.body(b["name"]).id: b["name"] for b in balls}
    cross = {}
    slip_max = {b["name"]: 0.0 for b in balls}
    steps = int(T / model.opt.timestep)
    for k in range(steps + 1):
        if k % every == 0:
            row = {"t": round(data.time, 5)}
            for b in balls:
                bid = model.body(b["name"]).id
                p = data.xpos[bid]
                q = data.xquat[bid]
                v = data.cvel[bid]   # [ang(3), lin(3)]（重心ではなく原点まわり。ここでは重心=原点）
                vel = np.zeros(6)
                mujoco.mj_objectVelocity(model, data, mujoco.mjtObj.mjOBJ_BODY, bid, vel, 0)
                row[b["name"]] = [round(float(x), 6) for x in (*p, *q)] + [round(float(np.linalg.norm(vel[3:])), 5),
                                                                          round(float(np.linalg.norm(vel[:3])), 4)]
                if p[0] < X_END - 0.2 and data.time > 0.05:
                    slip_max[b["name"]] = max(slip_max[b["name"]], abs(np.linalg.norm(vel[3:]) - np.linalg.norm(vel[:3]) * b["R"]))
            frames.append(row)
        # ゴールライン通過
        for b in balls:
            bid = model.body(b["name"]).id
            if b["name"] not in cross and data.xpos[bid][0] >= X_FINISH:
                cross[b["name"]] = round(data.time, 4)
        # 止めへの衝突
        now = {b["name"]: False for b in balls}
        for c in data.contact[:data.ncon]:
            g1, g2 = c.geom1, c.geom2
            for ga, gb in ((g1, g2), (g2, g1)):
                if ga == felt_id and model.geom_bodyid[gb] in ball_geom:
                    nm = ball_geom[model.geom_bodyid[gb]]
                    now[nm] = True
                    if not in_contact[nm]:
                        bid = model.geom_bodyid[gb]
                        vel = np.zeros(6)
                        mujoco.mj_objectVelocity(model, data, mujoco.mjtObj.mjOBJ_BODY, bid, vel, 0)
                        hits.append({"t": round(data.time, 4), "ball": nm, "v": round(float(abs(vel[3])), 4)})
        in_contact = now
        mujoco.mj_step(model, data)
    th = theory(balls)
    out = {
        "race": race, "hz": HZ, "theta_deg": math.degrees(THETA), "RF": RF, "ZF": ZF, "XF": XF, "L_incl": L_INCL,
        "P0": P0, "P1": P1, "X_END": X_END, "X_FINISH": X_FINISH, "LANE": LANE, "S_GATE": S_GATE, "GAP": GAP,
        "balls": [{k: (round(v, 6) if isinstance(v, float) else v) for k, v in b.items()} for b in balls],
        "cross": cross, "hits": hits, "theory": th, "slip_max": slip_max, "frames": frames,
    }
    json.dump(out, open(ROOT / "data" / f"sim_{race}.json", "w"))
    for b in balls:
        print(f'{b["name"]:6s} R={b["R"]*100:.1f}cm r_in={b["r_in"]*1000:.1f}mm m={b["m"]*1000:.0f}g k={b["k"]:.3f} '
              f'v_flat theory={th[b["name"]]["v_flat"]:.3f}')
    last = frames[-1]
    for b in balls:
        # 平らな部分での速さ（シミュレーション）
        vs = [f[b["name"]][7] for f in frames if 0.2 < f[b["name"]][0] < 0.8]
        print(f'  {b["name"]}: sim v_flat={np.mean(vs):.3f}  cross={cross.get(b["name"])}  slip_max={slip_max[b["name"]]:.4f} m/s  final x={last[b["name"]][0]:.3f}')
    print("hits", hits[:6])


if __name__ == "__main__":
    for r in (sys.argv[1:] or ["race1", "race2"]):
        run(r)
