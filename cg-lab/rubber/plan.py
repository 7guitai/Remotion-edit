"""時間軸と物の動き（無声版）。木のスタンドの横棒に輪ゴムをかけ、1kgのおもりを横棒の高さから落とす。
1本・2本・3本は伸びきって切れ、4本で止まる。段ごとにカットで切りかえ、3本と4本は伸びる所をスローにする。
Blender・音・Remotion で共有。python3 plan.py で data/timeline.json。

輪ゴム1本: ばね定数 K=45 N/m、伸び X_BREAK=0.17 m で切れる（自然長の約3.4倍）。
おもり 1kg を、輪ゴムがたるんだ状態から H0=0.06 m 落とす。エネルギー: m g (H0 + x) = n K x^2 / 2
  1本 0.49m・2本 0.27m・3本 0.19m（>0.17 で切れる）、4本 0.15m（耐える）。そっと吊るすなら 2本で 0.11m（耐える）。"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
G = 9.8
M = 1.0
K = 45.0
X_BREAK = 0.17
DAMP = 0.2                        # 輪ゴムの内部摩擦（N·s/m、1本あたり）
BAR_Z = TABLE_Z + 0.36           # 横棒の中心の高さ
BAR_R = 0.011                    # 横棒の半径
L0 = 0.07                        # たるみがなくなる長さ（横棒の中心〜フックの輪の中心）
H0 = 0.06                        # 落とす高さ（たるみの分）
RING_R = 0.008                   # フックの輪（おもりの上）の半径
W_R = 0.026                      # おもりの底の半径
W_BODY = 0.072                   # おもりの底〜つまみの上
HOOK_UP = 0.016                  # つまみの上〜輪の中心
W_TOTAL = W_BODY + HOOK_UP       # おもりの底〜輪の中心
LEAD = 0.04                      # 段の頭で、もう落ち始めている

# 段: 本数, 開始, 映像の長さ, スロー区間（段の頭からの映像時間 [u1, u2], 速さ）
STAGES = [
    dict(n=1, t0=0.0, dur=2.6, slow=None),
    dict(n=2, t0=2.6, dur=2.7, slow=None),
    dict(n=3, t0=5.3, dur=3.6, slow=(0.06, 1.5, 0.18)),
    dict(n=4, t0=8.9, dur=8.1, slow=(0.06, 1.90, 0.20)),
]
DURATION = STAGES[-1]["t0"] + STAGES[-1]["dur"]
NFR = int(round(DURATION * FPS))
T_ANS = 12.2
DT = 1e-4


def simulate(n):
    """τ（実時間、離した瞬間=0）ごとの (hook_z, v, broken)。hook_z は輪の中心の高さ"""
    z0 = BAR_Z - (L0 - H0)
    z, v, tau = z0, 0.0, 0.0
    out = []
    broken_at = None
    landed = None
    while tau < 9.0:
        x = (BAR_Z - L0) - z            # 伸び（>0 で張っている）
        if broken_at is None:
            f = -M * G
            if x > 0:
                f += n * K * x - n * DAMP * v * (v < 0) - n * DAMP * 0.6 * v * (v >= 0)
            if x >= X_BREAK:
                broken_at = (tau, z, v)
        else:
            f = -M * G
        a = f / M
        v += a * DT
        z += v * DT
        bottom = z - W_TOTAL
        if broken_at is not None and bottom <= TABLE_Z:
            z = TABLE_Z + W_TOTAL
            if landed is None:
                landed = tau
            v = -v * 0.15 if abs(v) > 0.3 else 0.0
        tau += DT
        out.append((tau, z, v))
    return out, broken_at, landed


SIMS = []
for s in STAGES:
    tr, br, ld = simulate(s["n"])
    SIMS.append(dict(tr=tr, br=br, ld=ld))


def warp(i, u):
    """段の頭からの映像時間 u → 実時間 τ（離した瞬間=0）"""
    s = STAGES[i]
    if s["slow"] is None:
        return u - LEAD
    u1, u2, r = s["slow"]
    if u < u1:
        tau = u
    elif u < u2:
        tau = u1 + (u - u1) * r
    else:
        tau = u1 + (u2 - u1) * r + (u - u2)
    return tau - LEAD


def unwarp(i, tau):
    s = STAGES[i]
    t = tau + LEAD
    if s["slow"] is None:
        return t
    u1, u2, r = s["slow"]
    if t < u1:
        return t
    if t < u1 + (u2 - u1) * r:
        return u1 + (t - u1) / r
    return u2 + (t - u1 - (u2 - u1) * r)


def stage_at(t):
    k = 0
    for i, s in enumerate(STAGES):
        if t >= s["t0"]:
            k = i
    return k


def state(i, t):
    """映像時間 t → (hook_z, v, broken, tau)"""
    s = STAGES[i]
    tau = warp(i, t - s["t0"])
    sim = SIMS[i]
    z0 = BAR_Z - (L0 - H0)
    if tau <= 0:
        return z0, 0.0, False, tau
    k = min(len(sim["tr"]) - 1, int(tau / DT))
    _, z, v = sim["tr"][k]
    br = sim["br"]
    return z, v, br is not None and tau >= br[0], tau


def stretch(z):
    return max(0.0, (BAR_Z - L0) - z)


def t_video(i, tau):
    return STAGES[i]["t0"] + unwarp(i, tau)


def events():
    ev = []
    for i, s in enumerate(STAGES):
        sim = SIMS[i]
        tf = math.sqrt(2 * H0 / G)
        e = dict(n=s["n"], t0=s["t0"], t_taut=t_video(i, tf))
        # 一番伸びた時刻（耐える段）
        if sim["br"] is None:
            tr = sim["tr"]
            kmin = min(range(len(tr)), key=lambda k: tr[k][1] if tr[k][0] < 1.5 else 9)
            e["t_max"] = t_video(i, tr[kmin][0])
            e["x_max"] = stretch(tr[kmin][1])
            e["t_break"] = None
            e["t_table"] = None
        else:
            e["t_break"] = t_video(i, sim["br"][0])
            e["t_table"] = t_video(i, sim["ld"]) if sim["ld"] else None
        ev.append(e)
    return ev


SHOTS = [("A", 0.0, STAGES[1]["t0"]), ("A2", STAGES[1]["t0"], STAGES[2]["t0"]), ("B", STAGES[2]["t0"], STAGES[3]["t0"]),
         ("D", STAGES[3]["t0"], DURATION)]


def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "t_ans": T_ANS, "stages": events(), "shots": SHOTS,
           "slow": [[s["t0"] + s["slow"][0], s["t0"] + s["slow"][1]] for s in STAGES if s["slow"]]}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)
    return out


if __name__ == "__main__":
    o = export()
    for e in o["stages"]:
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in e.items()})
    print("duration", DURATION, "static 1本", round(M * G / K, 3), "2本", round(M * G / 2 / K, 3))
