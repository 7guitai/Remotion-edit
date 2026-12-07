"""1.5倍ずつ大きくなるドミノ倒しを MuJoCo で計算し、data/sim.json に書き出す。

座標系: +X がドミノの並ぶ向き、Z が上。単位はメートル・キログラム・秒。
出力: 各ボディの位置・回転（クォータニオン wxyz）を 1/600 秒ごとに記録、
      衝突イベント（時刻・相手・衝撃の強さ）も記録（効果音用）。
"""
import json, math, sys
from pathlib import Path
import mujoco
import numpy as np

OUT = Path(sys.argv[5]) if len(sys.argv) > 5 else Path(__file__).resolve().parent.parent / "data" / "sim.json"

N = 13            # ドミノの枚数
RATIO = 1.5       # 1枚ごとの拡大率
H0 = 0.015        # 1枚目の高さ 1.5cm
W_RATIO = 0.5     # 幅 / 高さ
T_RATIO = 0.16    # 厚さ / 高さ
GAP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.8   # すき間 / 高さ
DENSITY = 1200.0  # 樹脂
MARBLE_R = 0.008  # ビー玉 半径8mm
MARBLE_V = float(sys.argv[2]) if len(sys.argv) > 2 else 0.45  # ビー玉の初速 m/s
MU = float(sys.argv[3]) if len(sys.argv) > 3 else 0.2   # ドミノ同士の摩擦係数
X0 = 0.0
T_END = float(sys.argv[4]) if len(sys.argv) > 4 else 10.5
REC_HZ = 600

def dominoes():
    out = []
    x = X0
    for i in range(N):
        h = H0 * RATIO**i
        w, t = h * W_RATIO, h * T_RATIO
        out.append(dict(i=i, h=h, w=w, t=t, x=x + t / 2))
        x += t + GAP * h
    return out

D = dominoes()

def build_xml():
    bodies = []
    for d in D:
        m = DENSITY * d["h"] * d["w"] * d["t"]
        bodies.append(f'''
    <body name="d{d['i']}" pos="{d['x']:.6f} 0 {d['h']/2:.6f}">
      <freejoint/>
      <geom type="box" size="{d['t']/2:.6f} {d['w']/2:.6f} {d['h']/2:.6f}" mass="{m:.9f}"
            friction="{MU} 0.002 0.0002" solref="{0.002*(d['h']/H0)**0.5:.6f} 1" solimp="0.97 0.995 {0.0003*d['h']/H0:.6f}"/>
    </body>''')
    mr = MARBLE_R
    mm = 2500 * 4 / 3 * math.pi * mr**3
    marble_x = D[0]["x"] - 0.85
    bodies.append(f'''
    <body name="marble" pos="{marble_x:.6f} 0 {mr:.6f}">
      <freejoint/>
      <geom type="sphere" size="{mr}" mass="{mm:.9f}" friction="0.4 0.002 0.0002" solref="0.002 1" solimp="0.97 0.995 0.0003"/>
    </body>''')
    return f'''
<mujoco>
  <option timestep="0.00004" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic" impratio="10"/>
  <worldbody>
    <geom name="floor" type="plane" size="20 20 0.1" friction="0.9 0.005 0.0005" solref="0.002 1" solimp="0.97 0.995 0.0003"/>
    {''.join(bodies)}
  </worldbody>
</mujoco>'''

def main():
    model = mujoco.MjModel.from_xml_string(build_xml())
    data = mujoco.MjData(model)
    names = [f"d{i}" for i in range(N)] + ["marble"]
    ids = [model.body(n).id for n in names]
    # ビー玉に初速（転がり：角速度も合わせる）
    mid = model.body("marble").id
    jadr = model.jnt_dofadr[model.body_jntadr[mid]]
    data.qvel[jadr + 0] = MARBLE_V
    data.qvel[jadr + 4] = MARBLE_V / MARBLE_R
    geom_body = model.geom_bodyid
    frames = []
    events = []
    prev_contacts = {}
    steps_per_rec = int(round(1 / (REC_HZ * model.opt.timestep)))
    nsteps = int(T_END / model.opt.timestep)
    f6 = np.zeros(6)
    for s in range(nsteps):
        mujoco.mj_step(model, data)
        # 接触の開始を検出し、衝撃（接触法線力）を記録
        cur = {}
        for c in range(data.ncon):
            con = data.contact[c]
            b1, b2 = geom_body[con.geom1], geom_body[con.geom2]
            key = tuple(sorted((int(b1), int(b2))))
            mujoco.mj_contactForce(model, data, c, f6)
            cur[key] = max(cur.get(key, 0.0), abs(f6[0]))
        t = data.time
        for key, f in cur.items():
            st = prev_contacts.get(key)
            if st is None:
                prev_contacts[key] = dict(t0=t, peak=f, last=t, rel=None)
                # 相対速度
                b1, b2 = key
                v1 = data.cvel[b1][3:] if b1 else np.zeros(3)
                v2 = data.cvel[b2][3:] if b2 else np.zeros(3)
                prev_contacts[key]["rel"] = float(np.linalg.norm(v1 - v2))
            else:
                st["peak"] = max(st["peak"], f)
                st["last"] = t
        for key in list(prev_contacts):
            if key not in cur and t - prev_contacts[key]["last"] > 0.002:
                st = prev_contacts.pop(key)
                if st["peak"] > 1e-4:
                    events.append(dict(t=round(st["t0"], 5), a=bname(model, key[0]), b=bname(model, key[1]),
                                       peak=st["peak"], v=st["rel"]))
        if s % steps_per_rec == 0:
            fr = []
            for b in ids:
                p = data.xpos[b]; q = data.xquat[b]
                fr.append([round(float(v), 6) for v in (*p, *q)])
            frames.append(fr)
    # 各ドミノが倒れきった時刻
    fall_t = []
    for k, b in enumerate(ids[:N]):
        tt = None
        for fi, fr in enumerate(frames):
            w, x, y, z = fr[k][3:]
            # 傾き角
            ang = 2 * math.degrees(math.asin(min(1, abs(y))))
            if tt is None and ang > 80:
                tt = fi / REC_HZ
        fall_t.append(tt)
    print("GAP", GAP, "fall times:", [None if t is None else round(t, 3) for t in fall_t])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    json.dump(dict(rec_hz=REC_HZ, dominoes=D, marble_r=MARBLE_R, names=names, frames=frames,
                   events=events, fall_t=fall_t), open(OUT, "w"))

def bname(model, b):
    return model.body(b).name or "floor"

if __name__ == "__main__":
    main()
