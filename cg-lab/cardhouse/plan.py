"""時間軸: 動画の時刻 tv → 155枚のカードの位置・回転・表示、ピンセットの位置、効果音のイベント。
Blender（キーフレームの焼き込み）と make_audio.py で共有する。

  積み上げ（build）: 正確な配置へ、上から1枚ずつ降りてくる（手付け）
  引き抜き・崩壊（sim / slow）: MuJoCo の計算結果（data/sim_seq.json）を再生
    ts = tv - offset（1枚目を抜いたあと hold_at 秒の時点で hold 秒だけ止めて間を作る）
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "sim"))
import tower  # noqa: E402

EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
SHOTS = {s["id"]: s for s in EDIT["shots"]}
SIMCFG = EDIT["sim"]
SIM = json.load(open(ROOT / "data" / "sim_seq.json"))
FR = np.array(SIM["frames"])            # [frame, card, 7]
REC = SIM["rec_hz"]
T_END = (len(FR) - 1) / REC
INFO = SIM["info"]
CARDS = tower.layout()
NAMES = [c[0] for c in CARDS]
NC = len(CARDS)
CW, CH, CT = tower.CW, tower.CH, tower.CT
TABLE_Z = tower.TABLE_Z
PULL_NAMES = ["L0_4_r", "L0_5_r"]
PULL_DUR = 0.25

# ---------------------------------------------------------------- 積む順番（下の段から、左の山→天井のカード）
ORDER = []
for k in range(tower.N):
    nk = tower.N - k
    for j in range(nk):
        ORDER += [NAMES.index(f"L{k}_{j}_l"), NAMES.index(f"L{k}_{j}_r")]
        if j >= 1:
            ORDER.append(NAMES.index(f"F{k}_{j-1}"))
RANK_OF = {ci: r for r, ci in enumerate(ORDER)}

# 各カードの絵柄（52枚のどれか）と、表がどちら向きか
rng = random.Random(11)
DECK = []
while len(DECK) < NC:
    d = list(range(52))
    rng.shuffle(d)
    DECK += d
FACE = DECK[:NC]
FLIP = [rng.random() < 0.5 for _ in range(NC)]


def _sched():
    """各カードを置き始める時刻と、降りてくる時間"""
    t0 = {}
    b = SHOTS["B_tent"]["build"]
    c = SHOTS["C_build"]["build"]
    nb = 5
    for r, ci in enumerate(ORDER):
        if r < nb:
            t0[ci] = (b[0] + (b[1] - b[0]) * r / nb, 0.5)
        else:
            u = (r - nb) / (NC - nb)
            t0[ci] = (c[0] + (c[1] - c[0]) * u ** 0.85, 0.22)
    return t0


SCHED = _sched()
LAYOUT_POS = np.array([c[4] for c in CARDS])
LAYOUT_Q = np.array([c[5] for c in CARDS])


def qmul(a, b):
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                     w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2])


def qaxis(ax, ang):
    s = math.sin(ang / 2)
    return np.array([math.cos(ang / 2), ax[0] * s, ax[1] * s, ax[2] * s])


def slerp(a, b, u):
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + (b - a) * u
        return q / np.linalg.norm(q)
    th = math.acos(d)
    return (math.sin((1 - u) * th) * a + math.sin(u * th) * b) / math.sin(th)


def shot_at(tv):
    for s in EDIT["shots"]:
        if s["start"] <= tv < s["end"]:
            return s
    return EDIT["shots"][-1]


def sim_time(tv):
    """None = シミュレーション前（正確な配置）"""
    s = shot_at(tv)
    if s["kind"] == "slow":
        return s["sim_from"] + (tv - s["start"]) * s["rate"]
    if s["kind"] == "still_end":
        return T_END
    if s["kind"] != "sim":
        return None
    t = tv - SIMCFG["offset"]
    if t < 0:
        return 0.0
    if t < SIMCFG["hold_at"]:
        return t
    if t < SIMCFG["hold_at"] + SIMCFG["hold"]:
        return SIMCFG["hold_at"]
    return min(T_END, t - SIMCFG["hold"])


def tv_of_sim(ts):
    """実時間のカットで、シミュレーションの時刻 ts が来る動画の時刻"""
    if ts <= SIMCFG["hold_at"]:
        return ts + SIMCFG["offset"]
    return ts + SIMCFG["offset"] + SIMCFG["hold"]


def sim_frame(ts):
    x = min(max(ts, 0.0), T_END) * REC
    i = min(int(x), len(FR) - 2)
    u = x - i
    P = FR[i, :, :3] * (1 - u) + FR[i + 1, :, :3] * u
    Q = np.array([slerp(FR[i, c, 3:], FR[i + 1, c, 3:], u) for c in range(NC)])
    return P, Q


def build_pose(ci, tv):
    """(pos, quat, visible)"""
    t0, dur = SCHED[ci]
    p, q = LAYOUT_POS[ci], LAYOUT_Q[ci]
    if tv < t0:
        return p, q, False
    u = min(1.0, (tv - t0) / dur)
    e = 1 - (1 - u) ** 3
    lift = (1 - e)
    off = np.array([0.0, -0.035 * lift, 0.07 * lift])
    tilt = qaxis((0, 1, 0), 0.25 * lift * (1 if ci % 2 else -1))
    return p + off, qmul(tilt, q), True


def state(tv):
    """カード: [(pos, quat, visible)]、ピンセット: (pos, quat, visible)"""
    ts = sim_time(tv)
    if ts is None:
        s = shot_at(tv)
        if s["kind"] == "build":
            cards = [build_pose(ci, tv) for ci in range(NC)]
        else:
            cards = [(LAYOUT_POS[ci], LAYOUT_Q[ci], True) for ci in range(NC)]
        return dict(cards=cards, tweezer=tweezer_pose(-1.0), ts=None)
    P, Q = sim_frame(ts)
    return dict(cards=[(P[c], Q[c], True) for c in range(NC)], tweezer=tweezer_pose(ts), ts=ts)


# ---------------------------------------------------------------- ピンセット（引き抜くカードの手前の辺の真ん中をつまむ）
GRIP_LOCAL = np.array([-CW / 2 - 0.001, 0.0, 0.0])   # カードのローカル座標（x=幅、y=高さ方向）


def qrot(q, v):
    w, x, y, z = q
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                  [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                  [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
    return R @ v


def tweezer_pose(ts):
    """先端の位置と、visible。向きは Blender 側で固定（手前・上から差し込む）"""
    if ts < 0:
        return None
    starts = INFO["starts"]
    for k, nm in enumerate(PULL_NAMES):
        t0 = starts[k]
        ci = NAMES.index(nm)
        grip0 = LAYOUT_POS[ci] + qrot(LAYOUT_Q[ci], GRIP_LOCAL)
        if k == 0 and ts < t0 - 0.0:
            # 近づく（0.45 秒前から）
            u = min(1.0, max(0.0, (ts - (t0 - 0.45)) / 0.45))
            e = 1 - (1 - u) ** 3
            return grip0 + np.array([0, -0.10, 0.05]) * (1 - e)
        t_rel = t0 + PULL_DUR * 1.2
        if t0 <= ts < t_rel:
            P, Q = sim_frame(ts)
            return P[ci] + qrot(Q[ci], GRIP_LOCAL)
        nxt = starts[k + 1] if k + 1 < len(PULL_NAMES) else None
        if ts >= t_rel and (nxt is None or ts < nxt):
            P, Q = sim_frame(t_rel)
            g = P[ci] + qrot(Q[ci], GRIP_LOCAL)
            if nxt is None:
                u = min(1.0, (ts - t_rel) / 0.5)
                return g + np.array([0, -0.08, 0.10]) * (1 - (1 - u) ** 2)
            # 次のカードへ移動（hold の間はここで待つ）
            g1 = LAYOUT_POS[NAMES.index(PULL_NAMES[k + 1])] + qrot(LAYOUT_Q[NAMES.index(PULL_NAMES[k + 1])], GRIP_LOCAL)
            u = min(1.0, max(0.0, (ts - t_rel) / max(0.05, nxt - t_rel)))
            back = g + np.array([0, -0.05, 0.03]) * min(1.0, (ts - t_rel) / 0.2)
            e = u * u * (3 - 2 * u)
            if ts - t_rel < 0.2:
                return back
            mid = g1 + np.array([0, -0.06, 0.03])
            return back + (mid - back) * min(1.0, e * 1.6) + (g1 - mid) * max(0.0, (e - 0.6) / 0.4)
    return None


# ---------------------------------------------------------------- 音のイベント（動画の時刻）
def events():
    out = []
    # 置く音
    for ci, (t0, dur) in SCHED.items():
        out.append((t0 + dur * 0.85, "place", dict(card=ci, slow=dur > 0.3)))
    nb = 1 + len(PULL_NAMES)        # world + hands
    real = [s for s in EDIT["shots"] if s["kind"] == "sim"]
    slow = SHOTS["G_slow"]
    t_cut = slow["start"]
    for e in SIM["events"]:
        a, b = e["a"] - nb, e["b"] - nb
        kind = "table" if e["a"] == 0 else "card"
        tv = tv_of_sim(e["t"])
        if tv < t_cut:
            out.append((tv, kind, dict(e, slow=False)))
        if slow["sim_from"] <= e["t"] <= slow["sim_from"] + (slow["end"] - slow["start"]) * slow["rate"]:
            out.append((slow["start"] + (e["t"] - slow["sim_from"]) / slow["rate"], kind, dict(e, slow=True)))
    for k, t0 in enumerate(INFO["starts"][:len(PULL_NAMES)]):
        out.append((tv_of_sim(t0), "pull", dict(k=k)))
    return sorted(out, key=lambda x: x[0])


if __name__ == "__main__":
    print("cards", NC, "sim end", round(T_END, 2), "collapse", INFO["collapse_t"], "pulls", INFO["pulls"])
    print("pull1 tv", round(tv_of_sim(INFO["starts"][0]), 2), "pull2 tv", round(tv_of_sim(INFO["starts"][1]), 2),
          "collapse tv", round(tv_of_sim(INFO["collapse_t"]), 2))
    P, Q = sim_frame(T_END)
    print("final spread x", P[:, 0].min().round(3), P[:, 0].max().round(3), "y", P[:, 1].min().round(3), P[:, 1].max().round(3),
          "z min", P[:, 2].min().round(3))
    ev = events()
    print(len(ev), "events")
    for tv in (0, 6, 12, 22, 24.4, 27, 29.3, 36):
        s = state(tv)
        print(tv, shot_at(tv)["id"], "ts", s["ts"], "visible", sum(c[2] for c in s["cards"]), "tweezer", None if s["tweezer"] is None else s["tweezer"].round(3))
