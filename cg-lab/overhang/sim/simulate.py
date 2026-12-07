"""積み木のはみ出し実験を MuJoCo で計算する。

  python3 sim/simulate.py one       # 1個を鉛筆で押し出す → data/sim_one.json
  python3 sim/simulate.py collapse  # 31段のてっぺんに1個足す → data/sim_collapse.json

座標系: 机の天板の端が x=0、+X が机の外（はみ出す向き）、Z が上。天板の高さ TZ。
単位はメートル・キログラム・秒。出力は各ボディの位置・回転（wxyz）を REC_HZ で記録、
衝突イベント（時刻・相手・衝撃・相対速度）は効果音用。
"""
import json, math, sys
from pathlib import Path
import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
L, W, H = 0.20, 0.06, 0.03     # 積み木（長さ・幅・高さ）
DENS = 680.0                   # メープル材
TZ = 0.75                      # 天板の高さ
TABLE = dict(x0=-1.5, x1=0.0, y0=-0.42, y1=0.42, t=0.035)
MU_WOOD = 0.42
REC_HZ = 480
MASS = DENS * L * W * H


def harmonic(n, f=1.0):
    """n 段の調和級数の積み方。上から j 段目（j=1..n）の中心 x。下が j=n"""
    out = []
    for j in range(1, n + 1):
        x = sum(f * L / (2 * i) for i in range(j, n + 1)) - L / 2
        z = TZ + H * (n - j) + H / 2
        out.append((x, z))
    return out


def block_geom(name_extra=""):
    return (f'<geom type="box" size="{L/2} {W/2} {H/2}" mass="{MASS:.6f}" friction="{MU_WOOD} 0.003 0.0003" '
            f'solref="0.0006 1" solimp="0.98 0.999 0.0001" condim="4"/>')


def world_xml(extra_bodies, timestep):
    t = TABLE
    tcx, tcy = (t["x0"] + t["x1"]) / 2, (t["y0"] + t["y1"]) / 2
    legs = ""
    for lx in (t["x0"] + 0.06, t["x1"] - 0.06):
        for ly in (t["y0"] + 0.06, t["y1"] - 0.06):
            legs += f'<geom type="box" size="0.025 0.025 {(TZ - t["t"])/2:.4f}" pos="{lx} {ly} {(TZ - t["t"])/2:.4f}" friction="0.5 0.003 0.0003"/>'
    return f'''
<mujoco>
  <option timestep="{timestep}" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic" impratio="4"/>
  <worldbody>
    <geom name="floor" type="plane" size="20 20 0.1" friction="0.55 0.003 0.0003" solref="0.0006 1" solimp="0.98 0.999 0.0001"/>
    <geom name="table" type="box" size="{(t['x1']-t['x0'])/2} {(t['y1']-t['y0'])/2} {t['t']/2}" pos="{tcx} {tcy} {TZ - t['t']/2}"
          friction="{MU_WOOD} 0.003 0.0003" solref="0.0006 1" solimp="0.98 0.999 0.0001"/>
    {legs}
    {extra_bodies}
  </worldbody>
</mujoco>'''


def run(model, data, names, t_end, mocap_fn=None):
    ids = [model.body(n).id for n in names]
    gb = model.geom_bodyid
    frames, events = [], []
    active = {}
    spr = int(round(1 / (REC_HZ * model.opt.timestep)))
    f6 = np.zeros(6)
    mujoco.mj_forward(model, data)
    for s in range(int(t_end / model.opt.timestep) + 1):
        if mocap_fn:
            mocap_fn(data.time, data)
        if s % spr == 0:
            frames.append([[round(float(v), 6) for v in (*data.xpos[b], *data.xquat[b])] for b in ids])
        mujoco.mj_step(model, data)
        cur = {}
        for c in range(data.ncon):
            con = data.contact[c]
            key = tuple(sorted((int(gb[con.geom1]), int(gb[con.geom2]))))
            mujoco.mj_contactForce(model, data, c, f6)
            cur[key] = max(cur.get(key, 0.0), abs(f6[0]))
        t = data.time
        for key, f in cur.items():
            st = active.get(key)
            if st is None:
                b1, b2 = key
                # 接触点での相対速度（重心速度で近似）
                v1 = data.cvel[b1][3:] if b1 else np.zeros(3)
                v2 = data.cvel[b2][3:] if b2 else np.zeros(3)
                active[key] = dict(t0=t, peak=f, last=t, v=float(np.linalg.norm(v1 - v2)))
            else:
                st["peak"] = max(st["peak"], f)
                st["last"] = t
        for key in list(active):
            if key not in cur and t - active[key]["last"] > 0.004:
                st = active.pop(key)
                events.append(dict(t=round(st["t0"], 5), a=model.body(key[0]).name or "world",
                                   b=model.body(key[1]).name or "world", peak=st["peak"], v=st["v"]))
    for key, st in active.items():
        events.append(dict(t=round(st["t0"], 5), a=model.body(key[0]).name or "world",
                           b=model.body(key[1]).name or "world", peak=st["peak"], v=st["v"]))
    return frames, events


def smoothstep(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- 1個を押し出す
# 鉛筆の先端の x（時刻の関数）。build_scene.py も同じ関数を使って鉛筆を動かす
ONE_X0 = -0.14                       # 積み木の中心の初期位置（前端が机の端の 4cm 手前）
PENCIL_KEYS = [                      # (時刻, 鉛筆の先端 x)  ※先端が積み木の後ろの面に触れる x = 中心 - L/2
    (0.00, ONE_X0 - L / 2 - 0.035),
    (0.45, ONE_X0 - L / 2 - 0.0004),  # 近づいて触れる
    (2.05, -L / 2 - 0.0010),          # 積み木の中心がちょうど机の端（はみ出し 1/2）
    (3.35, -L / 2 - 0.0010),          # 止まる（「それを超えると……」まで）
    (4.05, -L / 2 + 0.016),           # ほんの少し押す → 傾いて落ちる
    (4.70, -L / 2 + 0.016),
    (5.60, -L / 2 - 0.035),           # 鉛筆を引く
]


def pencil_x(t):
    ks = PENCIL_KEYS
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, x0), (t1, x1) in zip(ks, ks[1:]):
        if t < t1:
            return x0 + (x1 - x0) * smoothstep((t - t0) / (t1 - t0))
    return ks[-1][1]


PENCIL_Z = TZ + H * 0.5


def sim_one():
    body = f'''
    <body name="b0" pos="{ONE_X0} 0 {TZ + H/2 + 0.0002}"><freejoint/>{block_geom()}</body>
    <body name="pencil" mocap="true" pos="{pencil_x(0)} 0 {PENCIL_Z}">
      <geom type="sphere" size="0.0016" pos="-0.0016 0 0" friction="0.25 0.003 0.0003" solref="0.0006 1" solimp="0.98 0.999 0.0001"/>
    </body>'''
    model = mujoco.MjModel.from_xml_string(world_xml(body, 4e-5))
    data = mujoco.MjData(model)
    mujoco.mj_forward(model, data)

    def mocap(t, d):
        d.mocap_pos[0] = (pencil_x(t), 0, PENCIL_Z)

    frames, events = run(model, data, ["b0", "pencil"], 6.9, mocap)
    xs = [fr[0][0] for fr in frames]
    print("block x at 2.1s %.4f  at 3.3s %.4f  final z %.3f" % (xs[int(2.1 * REC_HZ)], xs[int(3.3 * REC_HZ)], frames[-1][0][2]))
    return dict(rec_hz=REC_HZ, names=["b0", "pencil"], frames=frames, events=events, pencil_keys=PENCIL_KEYS)


# ---------------------------------------------------------------- 31段 ＋ 1個
NSTACK = 31
STACK_F = 1.0                       # 理論値ちょうど（映像の静止シーンと同じ位置から始める）
TOP_OFFSET = float(__import__('os').environ.get('TOP_OFF', -0.45)) * L  # 32個目は、てっぺんの積み木の後ろ寄りに置く（上の8段が耐えられなくなる）
DROP = float(__import__('os').environ.get('DROP', 0.002))                       # 32個目を離す高さ


def sim_collapse():
    pos = harmonic(NSTACK, STACK_F)
    xml = ""
    names = []
    for j, (x, z) in enumerate(pos):        # j=0 がてっぺん
        name = f"s{j+1:02d}"
        names.append(name)
        xml += f'<body name="{name}" pos="{x:.6f} 0 {z:.6f}"><freejoint/>{block_geom()}</body>'
    tx, tz = pos[0]
    xml += f'<body name="extra" pos="{tx + TOP_OFFSET:.6f} 0 {tz + H + DROP:.6f}"><freejoint/>{block_geom()}</body>'
    names.append("extra")
    model = mujoco.MjModel.from_xml_string(world_xml(xml, 4e-5))
    data = mujoco.MjData(model)
    frames, events = run(model, data, names, 5.0)
    # 最初に大きく動き出した時刻
    tops = [fr[0] for fr in frames]
    t_move = next((i / REC_HZ for i, p in enumerate(tops) if abs(p[0] - tops[0][0]) > 0.003), None)
    print("top starts moving at", t_move, "rest z of extra %.3f" % frames[-1][-1][2])
    return dict(rec_hz=REC_HZ, names=names, frames=frames, events=events, stack_f=STACK_F,
                top_offset=TOP_OFFSET, drop=DROP, t_move=t_move)


def sim_stable(n=NSTACK, f=STACK_F, t_end=3.0):
    """静止した積み方が崩れないかの確認用"""
    pos = harmonic(n, f)
    xml = "".join(f'<body name="s{j}" pos="{x:.6f} 0 {z + 0.00003 * (n - j):.6f}"><freejoint/>{block_geom()}</body>'
                  for j, (x, z) in enumerate(pos))
    model = mujoco.MjModel.from_xml_string(world_xml(xml, 4e-5))
    data = mujoco.MjData(model)
    frames, _ = run(model, data, [f"s{j}" for j in range(n)], t_end)
    d = max(abs(frames[-1][j][0] - frames[0][j][0]) + abs(frames[-1][j][2] - frames[0][j][2]) for j in range(n))
    print(f"n={n} f={f}: max drift after {t_end}s = {d*1000:.2f} mm")
    return d


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "one"
    if mode == "stable":
        sim_stable(int(sys.argv[2]), float(sys.argv[3]))
        sys.exit()
    out = sim_one() if mode == "one" else sim_collapse()
    p = Path(__import__("os").environ.get("OUT", ROOT / "data" / f"sim_{mode}.json"))
    p.parent.mkdir(exist_ok=True)
    json.dump(dict(L=L, W=W, H=H, TZ=TZ, table=TABLE, **out), open(p, "w"))
    print("wrote", p, len(out["frames"]), "frames", len(out["events"]), "events")
