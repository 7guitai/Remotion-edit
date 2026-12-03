"""時間軸: 動画の時刻 tv → ビー玉の位置・回転、レバーの角度、音のイベント。
Blender（キーフレームの焼き込み）と音（make_audio.py）と Remotion 用データ（export_hits）で共有する。

  シミュレーションの時刻 ts = tv - sim_offset（ふつうのカット）。ts < 0 はレールを転がっている間（手計算の運動）。
  スローモーションのカットは ts = sim_from + (tv - start) * rate。
"""
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
DESIGN = json.load(open(ROOT / "data" / "design.json"))
SIM = json.load(open(ROOT / "data" / "sim.json"))
FPS = EDIT["fps"]
S0 = EDIT["sim_offset"]
SHOTS = {s["id"]: s for s in EDIT["shots"]}
MR = DESIGN["marble_r"]
G = 9.81

FR = np.array(SIM["frames"])          # [x y z qw qx qy qz] at REC_HZ
REC = SIM["rec_hz"]
T_END = (len(FR) - 1) / REC

# ---------------------------------------------------------------- レール（シミュレーションの出発点へ、接線方向に転がり出る）
P0 = np.array(DESIGN["start"]["pos"])
V0 = np.array(DESIGN["start"]["vel"])
SPEED0 = float(np.linalg.norm(V0))
DIR = V0 / SPEED0                        # 水平
AXIS = np.cross([0, 0, 1.0], DIR)        # 転がりの回転軸
TAN_T = math.tan(math.radians(14))
U1, CC = 0.025, 0.03
H_REST = SPEED0 ** 2 / (2 * (5 / 7) * G)  # 転がり（回転のエネルギー込み）で SPEED0 になる高さ


def rail_h(u):
    """出口から u [m]（水平）さかのぼった所のレールの高さ（ビー玉の中心の高さの差）"""
    def h(x):
        x = x - U1
        return TAN_T * 0.5 * (x + math.sqrt(x * x + CC * CC) - CC)
    return h(u) - h(0.0)


def rail_slope(u, e=1e-5):
    return (rail_h(u + e) - rail_h(u - e)) / (2 * e)


def _find_rest():
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if rail_h(m) < H_REST else (lo, m)
    return (lo + hi) / 2


U_REST = _find_rest()
RAIL_LEN = U_REST + 0.05


def _roll_table():
    """静止から出口までの転がり: 時刻 → u, 出口までの残りの道のり"""
    dt = 1e-4
    u, v, t = U_REST, 0.0, 0.0
    rows = [(0.0, u)]
    while u > 0:
        sl = rail_slope(u)
        c = 1 / math.sqrt(1 + sl * sl)
        a = (5 / 7) * G * sl * c
        v += a * dt
        u -= v * c * dt
        t += dt
        rows.append((t, max(u, 0.0)))
    return np.array(rows), v


ROLL, V_EXIT = _roll_table()
T_ROLL = float(ROLL[-1, 0])
RELEASE = S0 - T_ROLL                   # ゲートが開いて転がり始める時刻
US = np.linspace(0, RAIL_LEN, 400)
ARC = np.concatenate([[0], np.cumsum(np.hypot(np.diff(US), np.diff([rail_h(u) for u in US])))])


def rail_point(u):
    return P0 - DIR * u + np.array([0, 0, rail_h(u)])


def quat_axis(axis, ang):
    s = math.sin(ang / 2)
    return np.array([math.cos(ang / 2), *(np.asarray(axis) * s)])


def gate_angle(tv):
    """ゲート（真鍮の小さな板）の開き角 [rad]"""
    u = (tv - (RELEASE - 0.07)) / 0.13
    u = min(1.0, max(0.0, u))
    return math.radians(82) * (u * u * (3 - 2 * u))


# ---------------------------------------------------------------- 時刻の対応
def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def sim_time(tv):
    s = shot_at(tv)
    if s["kind"] == "slow":
        return s["sim_from"] + (tv - s["start"]) * s["rate"]
    if s["kind"] == "still":
        return T_END
    return tv - S0


def slerp(a, b, u):
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + (b - a) * u
        return q / np.linalg.norm(q)
    th = math.acos(d)
    return (math.sin((1 - u) * th) * a + math.sin(u * th) * b) / math.sin(th)


def sim_pose(ts):
    x = min(max(ts, 0.0), T_END) * REC
    i = min(int(x), len(FR) - 2)
    u = x - i
    p = FR[i, :3] * (1 - u) + FR[i + 1, :3] * u
    q = slerp(FR[i, 3:], FR[i + 1, 3:], u)
    return p, q


def marble_pose(tv):
    """動画の時刻 tv のビー玉の (位置, 四元数 wxyz)"""
    ts = sim_time(tv)
    if ts >= 0:
        return sim_pose(ts)
    tau = tv - RELEASE
    if tau <= 0:
        u = U_REST
    else:
        u = float(np.interp(tau, ROLL[:, 0], ROLL[:, 1]))
    s_rem = float(np.interp(u, US, ARC))
    return rail_point(u), quat_axis(AXIS, -s_rem / MR)


# ---------------------------------------------------------------- 音のイベント（動画の時刻）
def events():
    """[(tv, kind, info)]。kind: bar / tray / roll_rail / gate"""
    out = [(RELEASE - 0.07, "gate", {})]
    slow = [s for s in EDIT["shots"] if s["kind"] == "slow"]
    t_cut = slow[0]["start"] if slow else 1e9
    for e in SIM["events"]:
        tv = e["t"] + S0
        if tv < t_cut:
            out.append((tv, "bar" if e["geom"].startswith("bar") else "tray", e))
    for s in slow:
        dur = s["end"] - s["start"]
        for e in SIM["events"]:
            if s["sim_from"] <= e["t"] <= s["sim_from"] + dur * s["rate"]:
                out.append((s["start"] + (e["t"] - s["sim_from"]) / s["rate"], "bar_slow" if e["geom"].startswith("bar") else "tray", e))
    return sorted(out, key=lambda x: x[0])


def bar_hits():
    """カウンター用: 実時間のバーの打撃の動画時刻"""
    return [tv for tv, k, e in events() if k == "bar"]


if __name__ == "__main__":
    print(f"rail: rest u={U_REST:.3f} m, drop {H_REST*1000:.1f} mm, roll {T_ROLL:.3f} s, exit speed {V_EXIT:.3f} (target {SPEED0:.3f})")
    print(f"release at tv={RELEASE:.3f}, sim end {T_END:.2f}")
    ev = events()
    print(len(ev), "events;", len(bar_hits()), "bar hits", round(bar_hits()[0], 3), round(bar_hits()[-1], 3))
    for tv in (0, RELEASE, RELEASE + 0.3, S0, S0 + 0.16, 27.0):
        p, q = marble_pose(tv)
        print(round(tv, 3), p.round(4), q.round(3))
