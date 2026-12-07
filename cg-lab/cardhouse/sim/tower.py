"""トランプタワー（10段・155枚）を MuJoCo で組み、立つか・1枚抜くとどう崩れるかを計算する。

  python sim/tower.py stable            # 何もしないで 3 秒: 立ち続けるか
  python sim/tower.py pull [段] [番号]    # 下の段の1枚を手前に引き抜く → data/sim_pull.json

座標: Z が上、X がタワーの横幅、Y が奥行き（カメラは -Y 側）。単位はメートル・秒・キログラム。
カードは 63.5×88.9mm、厚さ 0.3mm、1.8g（ポーカーサイズ）。
「合掌」（2枚を寄りかからせた山）の上に、平らなカードを渡して次の段の床にする。
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
try:
    import mujoco
except ImportError:          # Blender の中では物理は使わない（配置だけ）
    mujoco = None

ROOT = Path(__file__).resolve().parent.parent

N = 10                      # 段数
CW, CH, CT = 0.0635, 0.0889, 0.0003
CT_COL = 0.0005             # 当たり判定の厚さ（薄すぎるとすり抜けるので少しだけ厚く）
MASS = 0.0018
PHI = math.radians(float(__import__("os").environ.get("PHI", 19)))   # 鉛直からの傾き
S = CH + 0.0002             # 合掌の間隔（天井のカードが端と端で並ぶ）
MU_CARD = float(__import__("os").environ.get("MU", 0.5))
MU_TABLE = 0.6
DT = 1e-4
TABLE_Z = 0.75


def mat2quat(R):
    w = math.sqrt(max(0.0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    x = math.copysign(math.sqrt(max(0.0, 1 + R[0, 0] - R[1, 1] - R[2, 2])) / 2, R[2, 1] - R[1, 2])
    y = math.copysign(math.sqrt(max(0.0, 1 - R[0, 0] + R[1, 1] - R[2, 2])) / 2, R[0, 2] - R[2, 0])
    z = math.copysign(math.sqrt(max(0.0, 1 - R[0, 0] - R[1, 1] + R[2, 2])) / 2, R[1, 0] - R[0, 1])
    q = np.array([w, x, y, z])
    return q / np.linalg.norm(q)


def card_quat(kind, side=0):
    """kind: 'lean'（side=-1 左, +1 右）or 'flat'。ボックスのローカル x=幅(CW)… を使わず、
    サイズ (CW/2, CH/2, CT/2) で y=高さ方向 にしたいので、回転で合わせる"""
    if kind == "flat":
        # 長い辺（CH）を X 方向に: ローカル y → ワールド x、ローカル z → ワールド z
        R = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.0]])
    else:
        # ローカル y（高さ方向）→ u = (side*sinφ... 左のカードは右へ寄りかかる: u = (+sinφ, 0, cosφ)
        s = -side
        u = np.array([s * math.sin(PHI), 0, math.cos(PHI)])
        ex = np.array([0, 1.0, 0])            # 幅は奥行き方向
        n = np.cross(ex, u)
        R = np.stack([ex, u, n], axis=1)
    return mat2quat(R), R


def layout():
    """[(name, kind, level, idx, pos, quat)] を下の段から"""
    cards = []
    base = TABLE_Z
    for k in range(N):
        nk = N - k
        xs = [(j - (nk - 1) / 2) * S for j in range(nk)]
        top = None
        for j, xc in enumerate(xs):
            for side in (-1, 1):
                q, R = card_quat("lean", side)
                u, nrm = R[:, 1], R[:, 2]
                # 内側の上の角が xc に来て、下の角が床に触れる
                cz = base + math.cos(PHI) * CH / 2 + math.sin(PHI) * CT_COL / 2
                cx = xc + side * (math.sin(PHI) * CH / 2 + math.cos(PHI) * CT_COL / 2)
                cards.append((f"L{k}_{j}_{'l' if side < 0 else 'r'}", "lean", k, j, [cx, 0.0, cz], q))
            top = base + math.cos(PHI) * CH + math.sin(PHI) * CT_COL
        if nk > 1:
            q, _ = card_quat("flat")
            for j in range(nk - 1):
                xc = (xs[j] + xs[j + 1]) / 2
                cards.append((f"F{k}_{j}", "flat", k, j, [xc, 0.0, top + CT_COL / 2 + 0.00002], q))
            base = top + CT_COL + 0.00004
    return cards


def xml(cards, pulls=()):
    bodies = ""
    for (nm, kind, k, j, p, q) in cards:
        bodies += (f'<body name="{nm}" pos="{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}" quat="{q[0]:.7f} {q[1]:.7f} {q[2]:.7f} {q[3]:.7f}">'
                   f'<freejoint/><geom type="box" size="{CW/2} {CH/2} {CT_COL/2}" mass="{MASS}" friction="{MU_CARD} 0.002 0.0001" '
                   f'solref="0.002 1" solimp="0.95 0.99 0.0002" condim="4"/></body>\n')
    mocap = ""
    eq = ""
    for k, nm in enumerate(pulls):
        p, q = next((c[4], c[5]) for c in cards if c[0] == nm)
        mocap += f'<body name="hand{k}" mocap="true" pos="{p[0]} {p[1]} {p[2]}" quat="{q[0]} {q[1]} {q[2]} {q[3]}"/>'
        eq += f'<weld name="grip{k}" body1="hand{k}" body2="{nm}" solref="0.004 1" active="false"/>'
    if eq:
        eq = f"<equality>{eq}</equality>"
    return f'''<mujoco>
  <option timestep="{DT}" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic" noslip_iterations="3"/>
  <size memory="400M"/>
  <worldbody>
    <geom name="table" type="box" size="1.0 0.6 0.02" pos="0 0 {TABLE_Z - 0.02}" friction="{MU_TABLE} 0.003 0.0001" solref="0.002 1"/>
    <geom name="floor" type="plane" size="5 5 0.1" friction="0.6 0.003 0.0001"/>
    {mocap}
    {bodies}
  </worldbody>
  {eq}
</mujoco>'''


def run(mode, t_end, pulls=(), first=0.5, gap=1.4, pull_dur=0.25, rec_hz=480, after=3.5):
    """pulls のカードを順に手前（-Y）へ引き抜く。崩れたら（10mm 以上動いたカードが 20 枚を超えたら）それ以降は抜かない"""
    import time
    cards = layout()
    m = mujoco.MjModel.from_xml_string(xml(cards, pulls))
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    ids = [mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, c[0]) for c in cards]
    p0 = d.xpos[ids].copy()
    hands = [m.body(f"hand{k}").mocapid[0] for k in range(len(pulls))]
    hp0 = [d.mocap_pos[h].copy() for h in hands]
    starts = [first + k * gap for k in range(len(pulls))]
    frames, events, log = [], [], []
    step = int(round(1 / (rec_hz * DT)))
    n = 0
    prev_contacts = set()
    collapse_t = None
    done_pulls = 0
    t0 = time.time()
    while d.time < t_end:
        for k, h in enumerate(hands):
            if k >= done_pulls and collapse_t is not None:
                continue
            u = (d.time - starts[k]) / pull_dur
            if u < -0.02:
                continue
            if u >= -0.02 and not d.eq_active[k] and u < 1.2:
                d.eq_active[k] = 1
            e = min(1.0, max(0.0, u))
            e = e * e * (3 - 2 * e)
            d.mocap_pos[h] = hp0[k] + np.array([0, -0.12 * e, 0.0])
            if u > 1.2 and d.eq_active[k]:
                d.eq_active[k] = 0
                done_pulls = max(done_pulls, k + 1)
                log.append(dict(pull=pulls[k], t_start=starts[k], t_end=round(d.time, 3)))
        mujoco.mj_step(m, d)
        if n % step == 0:
            frames.append(np.concatenate([d.xpos[ids], d.xquat[ids]], axis=1).round(6).tolist())
            cur = {}
            for c in range(d.ncon):
                con = d.contact[c]
                b1, b2 = m.geom_bodyid[con.geom1], m.geom_bodyid[con.geom2]
                key = (min(b1, b2), max(b1, b2))
                if key not in cur:
                    v = np.zeros(6)
                    mujoco.mj_objectVelocity(m, d, mujoco.mjtObj.mjOBJ_BODY, max(b1, b2), v, 0)
                    cur[key] = float(np.linalg.norm(v[3:]))
            for key in set(cur) - prev_contacts:
                if cur[key] > 0.05:
                    events.append(dict(t=round(d.time, 4), a=int(key[0]), b=int(key[1]), speed=round(cur[key], 3)))
            prev_contacts = set(cur)
            if collapse_t is None:
                pulled = set(ids[[c[0] for c in cards].index(nm)] for nm in pulls[:done_pulls + 1])
                dr = np.linalg.norm(d.xpos[ids] - p0, axis=1)
                moved = [i for i, b in enumerate(ids) if dr[i] > 0.01 and b not in pulled]
                if len(moved) > 20:
                    collapse_t = d.time
                    t_end = min(t_end, d.time + after)
                    print(f"collapse at t={d.time:.3f} after {done_pulls} pulls (+ pulling #{done_pulls+1}?)", flush=True)
        n += 1
    dr = np.linalg.norm(d.xpos[ids] - p0, axis=1)
    print(f"{mode}: t={d.time:.2f}s wall={time.time()-t0:.0f}s  moved>5mm: {int((dr > 0.005).sum())}/{len(ids)}  "
          f"fallen to floor: {int((d.xpos[ids][:,2] < TABLE_Z - 0.05).sum())}  pulls done {done_pulls}", flush=True)
    return cards, frames, events, dict(collapse_t=collapse_t, pulls=log, starts=starts)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "stable"
    if mode == "stable":
        run("stable", float(sys.argv[2]) if len(sys.argv) > 2 else 2.0)
    else:
        # 一番下の段の右側のカードを、真ん中から外へ順に
        order = [4, 5, 3, 6, 2, 7, 1, 8, 0, 9]
        pulls = [f"L0_{j}_r" for j in order]
        cards, frames, events, info = run("seq", 0.5 + 1.4 * len(pulls) + 4.0, pulls)
        (ROOT / "data").mkdir(exist_ok=True)
        json.dump(dict(names=[c[0] for c in cards], kinds=[c[1] for c in cards], rec_hz=480, info=info,
                       card=[CW, CH, CT], frames=frames, events=events), open(ROOT / "data" / "sim_seq.json", "w"))
        print("saved", len(frames), "frames", len(events), "events", info)
