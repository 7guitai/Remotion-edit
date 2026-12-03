"""ビー玉が跳ねながら曲を演奏する「らせん鉄琴タワー」を、MuJoCo で1枚ずつ設計する。

  python3 sim/design.py   → data/design.json（バーの位置・向き・音）, data/sim.json（ビー玉の軌跡・衝突）

考え方:
  1. ビー玉は放物線で飛ぶ。次の音の時刻 T に「ビー玉がいる場所」にバーを置けば、ちょうど T に鳴る。
  2. そのバーの傾き（法線）は、跳ね返ったビー玉が、らせん上の次の点へ、次の音の時刻に届くように決める
     （入射速度と出射速度の差の向き = 法線。反発係数とつじつまが合う高さを二分法で探す）。
  3. 実際の跳ね返りは MuJoCo で計算し、その結果（摩擦や回転の影響込み）から次のバーを決める。
     だから最後に全部のバーを置いて最初から計算し直しても、すべての音が狙った時刻に鳴る。
座標: Z が上。タワーの柱が原点。単位はメートル・秒。
"""
import json
import math
import sys
from pathlib import Path

import mujoco
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from score import NOTES, BEAT, note_freq  # noqa: E402

G = 9.81
MR = 0.008                         # ビー玉の半径
MM = 2500 * 4 / 3 * math.pi * MR ** 3
DT = 2e-5
SOLREF = "0.001 0.035"
SOLIMP = "0.95 0.99 0.0002"
FRIC = "0.25 0.002 0.0002"
E_EST = 0.88                       # 反発係数の見込み（実測で更新）
HR = 0.36                          # らせんの半径（バーの中心）
STEP = 2 * math.pi / 16            # 1音ごとの角度（16音で1周）
BAR_W, BAR_T = 0.032, 0.008        # バーの幅・厚さ（アルミ）
Z_START = 1.70                     # 最初のバーの高さの目安
REC_HZ = 480
T0 = 0.16                          # 転がり出てから最初の音まで


def bar_length(f):
    """アルミの棒（厚さ 8mm）の1次の曲げ振動数 f [Hz] になる長さ"""
    return math.sqrt(41.9 / f)


def helix_point(k, z):
    a = k * STEP
    return np.array([HR * math.cos(a), HR * math.sin(a), z])


def bar_frame(c, n):
    """接触点の球の中心 c と法線 n から、バーの中心と回転（3x3, 列が x=長さ方向, y=幅, z=法線）"""
    radial = np.array([c[0], c[1], 0.0])
    radial /= np.linalg.norm(radial)
    a = radial - n * np.dot(radial, n)
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    Rm = np.stack([a, b, n], axis=1)
    center = c - n * (MR + BAR_T / 2)
    return center, Rm


def quat_of(Rm):
    q = np.zeros(4)
    mujoco.mju_mat2Quat(q, Rm.flatten())
    return q


def xml_of(bars, extra=""):
    geoms = ""
    for i, b in enumerate(bars):
        q = b["quat"]
        geoms += (f'<geom name="bar{i}" type="box" size="{b["L"]/2:.5f} {BAR_W/2} {BAR_T/2}" '
                  f'pos="{b["pos"][0]:.6f} {b["pos"][1]:.6f} {b["pos"][2]:.6f}" quat="{q[0]:.7f} {q[1]:.7f} {q[2]:.7f} {q[3]:.7f}" '
                  f'solref="{SOLREF}" solimp="{SOLIMP}" friction="{FRIC}"/>')
    return f'''<mujoco><option timestep="{DT}" gravity="0 0 -{G}" integrator="implicitfast" cone="elliptic"/>
  <worldbody>
    <geom name="floor" type="plane" size="10 10 0.1" solref="0.002 0.3" friction="0.5 0.003 0.0003"/>
    {geoms}{extra}
    <body name="marble" pos="0 0 3"><freejoint/>
      <geom type="sphere" size="{MR}" mass="{MM:.8f}" solref="{SOLREF}" solimp="{SOLIMP}" friction="{FRIC}"/>
    </body>
  </worldbody></mujoco>'''


def solve_normal(c, v_in, target_xy, dt, e):
    """跳ね返り後に dt 秒で target_xy へ届き、反発係数 e とつじつまが合う高さ z' と法線 n"""
    def parts(z2):
        v_out = np.array([(target_xy[0] - c[0]) / dt, (target_xy[1] - c[1]) / dt, (z2 - c[2]) / dt + 0.5 * G * dt])
        n = v_out - v_in
        n /= np.linalg.norm(n)
        return v_out, n, np.dot(v_out, n) + e * np.dot(v_in, n)
    lo, hi = c[2] - 0.6, c[2] + 0.2
    flo = parts(lo)[2]
    for _ in range(60):
        mid = (lo + hi) / 2
        fm = parts(mid)[2]
        if (fm > 0) == (flo > 0):
            lo, flo = mid, fm
        else:
            hi = mid
    v_out, n, _ = parts((lo + hi) / 2)
    return (lo + hi) / 2, n, v_out


def simulate(bars, state0, t_end, extra=""):
    """state0 = (time, qpos, qvel) から t_end まで。状態の列と、バーごとの最初の接触時刻を返す"""
    model = mujoco.MjModel.from_xml_string(xml_of(bars, extra))
    data = mujoco.MjData(model)
    data.time, data.qpos[:], data.qvel[:] = state0[0], state0[1], state0[2]
    mujoco.mj_forward(model, data)
    snaps, hits = [], []
    was = set()
    while data.time < t_end:
        v_before = data.qvel[:3].copy()
        mujoco.mj_step(model, data)
        cur = set()
        for k in range(data.ncon):
            con = data.contact[k]
            for gid in (con.geom1, con.geom2):
                nm = model.geom(gid).name
                if nm:
                    cur.add(nm)
        for nm in cur - was:
            hits.append(dict(t=data.time, geom=nm, v=v_before.tolist(), pos=data.qpos[:3].tolist()))
        was = cur
        snaps.append((data.time, data.qpos.copy(), data.qvel.copy()))
    return snaps, hits, model


def design():
    times = [T0 + i * BEAT for i in range(len(NOTES))]
    # 最初: レールの端から接線方向に転がり出る
    a_prev = -STEP
    p0 = helix_point(-1, Z_START + 0.5 * G * T0 ** 2)
    tangent = np.array([-math.sin(a_prev), math.cos(a_prev), 0.0])
    v0 = tangent * (2 * HR * math.sin(STEP / 2) / T0)
    qpos = np.array([*p0, 1, 0, 0, 0])
    w = np.cross([0, 0, 1.0], tangent) * np.linalg.norm(v0) / MR   # レールを転がってきた回転
    qvel = np.array([*v0, *w])
    state = (0.0, qpos, qvel)
    bars = []
    e = E_EST
    for i, note in enumerate(NOTES):
        T = times[i]
        # T の直前まで飛ばす（まだ新しいバーはない）
        if state[0] < T - 0.002:
            snaps, hits, _ = simulate(bars, state, T - 0.002)
            assert not [h for h in hits if h["t"] > state[0] + 1e-4], f"note {i}: 予定外の接触 {hits}"
            state = snaps[-1]
        # 残りは放物線で正確に
        t, q, v = state
        dtf = T - t
        c = q[:3] + v[:3] * dtf + np.array([0, 0, -0.5 * G * dtf ** 2])
        v_in = v[:3] + np.array([0, 0, -G * dtf])
        dt_next = BEAT
        tgt = helix_point(i + 1, 0)[:2]
        z2, n, v_out = solve_normal(c, v_in, tgt, dt_next, e)
        center, Rm = bar_frame(c, n)
        f = note_freq(note)
        bars.append(dict(i=i, note=note, f=f, L=bar_length(f), pos=center.tolist(), quat=quat_of(Rm).tolist(),
                         n=n.tolist(), t=T, c=c.tolist()))
        # 跳ね返りを MuJoCo で
        snaps, hits, _ = simulate(bars, state, T + 0.012)
        state = snaps[-1]
        vn_in = np.dot(v_in, n)
        vn_out = np.dot(state[2][:3], n)
        e_meas = -vn_out / vn_in
        e = 0.5 * e + 0.5 * e_meas
        tilt = math.degrees(math.acos(min(1, n[2])))
        print(f"{i:2d} {note:4s} t={T:6.3f} z={c[2]:.3f} tilt={tilt:5.1f}° e={e_meas:.3f} hit={[round(h['t'],4) for h in hits if h['geom']==f'bar{i}']}", flush=True)
    return bars, (0.0, qpos, qvel)


def tray_for(bars, start):
    """最後のバーのあと、ビー玉が落ちる場所に木のトレーを置く"""
    snaps, _, _ = simulate(bars, start, bars[-1]["t"] + 0.02)
    t, q, v = snaps[-1]
    zf = 0.012 + MR
    # z(t) = q2 + v2 t - g t^2/2 = zf
    a, b, cc = -0.5 * G, v[2], q[2] - zf
    tt = (-b - math.sqrt(b * b - 4 * a * cc)) / (2 * a)
    land = q[:3] + v[:3] * tt
    d = np.array([v[0], v[1], 0.0])
    d /= np.linalg.norm(d)
    center = land[:2] + d[:2] * 0.07
    yaw = math.atan2(d[1], d[0])
    return dict(center=center.tolist(), yaw=yaw, size=[0.36, 0.26], wall=0.04, base=0.012)


def tray_xml(tr):
    cx, cy = tr["center"]
    yaw = tr["yaw"]
    L, W = tr["size"]
    q = [math.cos(yaw / 2), 0, 0, math.sin(yaw / 2)]
    s = 'solref="0.002 0.25" friction="0.4 0.003 0.0003"'
    out = f'<body name="tray" pos="{cx} {cy} 0" quat="{q[0]} 0 0 {q[3]}">'
    out += f'<geom name="tray_base" type="box" size="{L/2} {W/2} {tr["base"]/2}" pos="0 0 {tr["base"]/2}" solref="0.002 0.45" friction="0.5 0.004 0.0004"/>'
    h = tr["wall"]
    for k, (sx, sy, px, py) in enumerate(((L / 2, 0.006, 0, W / 2), (L / 2, 0.006, 0, -W / 2), (0.006, W / 2, L / 2, 0), (0.006, W / 2, -L / 2, 0))):
        out += f'<geom name="tray_wall{k}" type="box" size="{sx} {sy} {h/2}" pos="{px} {py} {tr["base"] + h/2}" {s}/>'
    return out + "</body>"


def main():
    bars, start = design()
    tr = tray_for(bars, start)
    # 全部のバーとトレーで、最初から通しで計算し直す
    t_end = bars[-1]["t"] + 3.5
    snaps, hits, model = simulate(bars, start, t_end, tray_xml(tr))
    bad = []
    for b in bars:
        hs = [h for h in hits if h["geom"] == f"bar{b['i']}"]
        if len(hs) != 1 or abs(hs[0]["t"] - b["t"]) > 0.004:
            bad.append((b["i"], [round(h["t"], 4) for h in hs], round(b["t"], 4)))
    print("check:", "OK" if not bad else bad)
    step = int(round(1 / (REC_HZ * DT)))
    frames = [[*s[1][:3].tolist(), *s[1][3:7].tolist()] for s in snaps[::step]]
    ev = [dict(t=round(h["t"], 5), geom=h["geom"], speed=float(np.linalg.norm(h["v"]))) for h in hits]
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(dict(bars=bars, tray=tr, marble_r=MR, helix_r=HR, start=dict(pos=start[1][:3].tolist(), vel=start[2][:3].tolist()),
                   bar_w=BAR_W, bar_t=BAR_T, beat=BEAT, t0=T0), open(ROOT / "data" / "design.json", "w"), indent=1)
    json.dump(dict(rec_hz=REC_HZ, frames=frames, events=ev), open(ROOT / "data" / "sim.json", "w"))
    print("bars", len(bars), "z range %.2f..%.2f" % (min(b["c"][2] for b in bars), max(b["c"][2] for b in bars)),
          "end", round(t_end, 2), "events", len(ev))


if __name__ == "__main__":
    main()
