"""時間軸と物の動き（無声版）。ガラスびんの口にティッシュを張り、上から鉄球（直径4cm・263g）を落とす。
1枚・2枚・4枚・8枚は破れて、16枚で受け止める。段ごとにカットで切りかえる。
膜の力は F = n·k3·δ³（δ=中央の沈み）。1枚あたり F_TEAR を超えると破れる（破れる深さは枚数によらず同じで、
吸収できるエネルギーが枚数に比例する）。python3 plan.py で data/timeline.json。"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
G = 9.8
JAR_R = 0.068          # びんの口（内側）の半径
JAR_H = 0.17           # びんの高さ
GLASS_T = 0.004
BOTTOM_T = 0.012
RIM_Z = TABLE_Z + JAR_H
BALL_R = 0.02
BALL_M = 0.263
DROP_H = 0.32          # 球の底とティッシュの間
K3 = 4.0e4             # 1枚あたり（N/m^3）
F_TEAR = 7.0           # 1枚あたり破れる力（N）
SHEET_T = 0.00012

# 本数, 段の長さ(見かけの秒), スロー倍率, スローの長さ(シミュレーション秒)
STAGES = [
    dict(n=1,  dur=2.0, k=0.25, w=0.05),
    dict(n=2,  dur=2.1, k=0.25, w=0.06),
    dict(n=4,  dur=2.4, k=0.18, w=0.07),
    dict(n=8,  dur=3.4, k=0.10, w=0.10),
    dict(n=16, dur=6.6, k=0.12, w=0.22),
]
_t = 0.0
for _s in STAGES:
    _s["t0"] = _t
    _t += _s["dur"]
DURATION = _t
NFR = int(round(DURATION * FPS))
T_ANS = STAGES[-1]["t0"] + 3.3
LEAD = 0.12            # 段の頭で球はもう落ちている


def t_end(i):
    return STAGES[i + 1]["t0"] if i + 1 < len(STAGES) else DURATION


def stage_at(t):
    k = 0
    for i, s in enumerate(STAGES):
        if t >= s["t0"]:
            k = i
    return k


def _sim(i):
    """ステージの局所シミュレーション時間 u（0=段の頭、球はすでに LEAD 秒落ちている）で積分。
    戻り値: [(u, 球の底の高さ, 膜の沈み)], 破れ(u, v, δ), 接触(u, v)"""
    n = STAGES[i]["n"]
    dt = 1 / 2000
    zc = RIM_Z + n * SHEET_T
    v = -G * LEAD
    z = zc + DROP_H - 0.5 * G * LEAD ** 2
    u = 0.0
    tear = None
    contact = None
    out = []
    zbot = TABLE_Z + BOTTOM_T
    while u <= 8.0:
        d = max(0.0, zc - z)
        F = 0.0
        if tear is None and d > 0:
            if contact is None:
                contact = (u, v)
            F = n * K3 * d ** 3 - v * (0.25 if n < 16 else 1.5) * math.sqrt(n)
            if n * K3 * d ** 3 > n * F_TEAR:
                tear = (u, v, d)
                F = 0.0
        a = -G + F / BALL_M
        v += a * dt
        z += v * dt
        if tear is not None and z <= zbot:
            z = zbot
            v = -v * 0.32 if abs(v) > 0.15 else 0.0
        mem = d if tear is None else 0.0
        out.append((u, z, mem))
        u += dt
    return out, tear, contact


_C = {}


def sim(i):
    if i not in _C:
        _C[i] = _sim(i)
    return _C[i]


def _win(i):
    s = STAGES[i]
    uc = sim(i)[2][0]
    return uc - 0.015, uc - 0.015 + s["w"], s["k"]


def vis_of_u(i, u):
    """局所シミュレーション時間 → 見かけの時刻（段の頭からの秒）"""
    u1, u2, k = _win(i)
    if u <= u1:
        return u
    if u <= u2:
        return u1 + (u - u1) / k
    return u1 + (u2 - u1) / k + (u - u2)


def u_of(i, t):
    """見かけの絶対時刻 → 局所シミュレーション時間"""
    w = t - STAGES[i]["t0"]
    u1, u2, k = _win(i)
    if w <= u1:
        return w
    if w <= u1 + (u2 - u1) / k:
        return u1 + (w - u1) * k
    return u2 + (w - u1 - (u2 - u1) / k)


def slowmo(t):
    i = stage_at(t)
    u1, u2, k = _win(i)
    u = u_of(i, t)
    return k if u1 < u <= u2 else 1.0


def at(i, t):
    """見かけの絶対時刻 t の (球の底の高さ, 膜の沈み)"""
    arr = sim(i)[0]
    kk = int(round(u_of(i, t) * 2000))
    kk = max(0, min(len(arr) - 1, kk))
    return arr[kk][1], arr[kk][2]


def _abs(i, u):
    return None if u is None else STAGES[i]["t0"] + vis_of_u(i, u)


def t_tear(i):
    tr = sim(i)[1]
    return _abs(i, tr[0]) if tr else None


def t_contact(i):
    return _abs(i, sim(i)[2][0])


def t_bottom(i):
    arr = sim(i)[0]
    tr = sim(i)[1]
    if tr is None:
        return None
    for u, z, _ in arr:
        if u > tr[0] and z <= TABLE_Z + BOTTOM_T + 1e-6:
            return _abs(i, u)
    return None


def bounces(i):
    """球が底（または膜の上）で向きを変えた時刻（見かけ、音用）と速さ"""
    arr = sim(i)[0]
    out = []
    for k in range(1, len(arr) - 1):
        if arr[k][1] < arr[k - 1][1] and arr[k][1] <= arr[k + 1][1]:
            vz = (arr[k - 1][1] - arr[k][1]) * 2000
            tv = _abs(i, arr[k][0])
            if tv < t_end(i):
                out.append((tv, vz))
    return out


SHOTS = [(sid, s["t0"], t_end(i)) for i, (sid, s) in enumerate(zip(("A", "A2", "B", "C", "D"), STAGES))]


def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "t_ans": T_ANS,
           "stages": [{"n": s["n"], "t0": s["t0"], "t_contact": t_contact(i), "t_tear": t_tear(i), "t_bottom": t_bottom(i),
                       "dmax": max(m for _, _, m in sim(i)[0]), "bounces": bounces(i)} for i, s in enumerate(STAGES)],
           "slow": [[s["t0"] + _win(i)[0], s["t0"] + _win(i)[0] + (_win(i)[1] - _win(i)[0]) / _win(i)[2]] for i, s in enumerate(STAGES)],
           "shots": SHOTS}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    export()
    print("duration", DURATION, "ans", T_ANS)
    for i, s in enumerate(STAGES):
        tr = sim(i)[1]
        print(s["n"], "t0", round(s["t0"], 2), "contact", round(t_contact(i), 3), "tear", t_tear(i) and round(t_tear(i), 3),
              tr and (round(tr[1], 2), round(tr[2], 4)), "bottom", t_bottom(i) and round(t_bottom(i), 3),
              "dmax", round(max(m for _, _, m in sim(i)[0]), 4), "bounces", [(round(a, 2), round(b, 2)) for a, b in bounces(i)][:4])
