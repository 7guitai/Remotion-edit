"""時間軸と物の動き（無声版）。本の山2つ（すき間12cm）に紙1枚を渡し、10円玉を1枚ずつのせていく。
平らな紙は2枚目で折れて落ちる。じゃばら折りにした同じ紙は、100枚（450g）のせても耐える。
Blender・音・Remotion で共有。python3 plan.py で data/timeline.json。"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
G = 9.8
STACK_H = 0.152
TOP_Z = TABLE_Z + STACK_H        # 紙がのる面
HALF = 0.06                      # 支点（本の内側の角）x=±HALF
PAPER_L = 0.297                  # A4 の長い辺を x に
PAPER_W = 0.21
PAPER_T = 0.0001
ACC_W = 0.105                    # じゃばら折りの幅（y）
ACC_PITCH = 0.0105               # 山と山の間
ACC_H = 0.008                    # 山の高さ
COIN_R = 0.0235 / 2
COIN_T = 0.0015
DROP = 0.10                      # 10円玉を落とす高さ
T_FALL = math.sqrt(2 * DROP / G)
LEAD = 0.06

# 段1: 平らな紙。2枚目がのると折れて落ちる
T1 = 0.0
FLAT_DROPS = [T1 - LEAD, T1 + 1.25]           # 手をはなす時刻
FLAT_SAG = [0.0045, 0.011]                     # 1枚目のたわみ / 2枚目で折れ始めるたわみ
T_COLLAPSE = FLAT_DROPS[1] + T_FALL + 0.12     # 折れ始め
T_SLIP = T_COLLAPSE + 0.22                     # 紙が本からすべり落ちる
T2 = 3.3                                       # 段2: じゃばら

# 段2: じゃばら。はじめはゆっくり、だんだん速く100枚
N_ACC = 100
ACC_DROPS = []
t = T2 - LEAD
dt = 0.55
for k in range(N_ACC):
    ACC_DROPS.append(t)
    t += dt
    dt = max(0.075, dt * 0.93)
T_LAST = ACC_DROPS[-1] + T_FALL
T_ANS = T_LAST + 0.5
DURATION = round(T_ANS + 3.0, 2)
NFR = int(round(DURATION * FPS))
ACC_SAG_PER = 0.00006            # 1枚あたりのたわみ（m）

# じゃばらの上の積み方: 3x3 の山に順番に
GRID = [(gx, gy) for gy in (-0.0315, 0.0, 0.0315) for gx in (-0.026, 0.0, 0.026)]


def acc_slot(k):
    g = GRID[k % len(GRID)]
    lvl = k // len(GRID)
    r = (k * 7919) % 1000 / 1000.0
    jitter = ((r - 0.5) * 0.0016, (((k * 104729) % 1000) / 1000.0 - 0.5) * 0.0016)
    return g[0] + jitter[0], g[1] + jitter[1], lvl


def shape(x):
    """たわみの形（中央=1、支点=0）"""
    u = min(1.0, abs(x) / HALF)
    return (1 - u) ** 2 * (1 + 2 * u)


def acc_count(t):
    return sum(1 for d in ACC_DROPS if t >= d + T_FALL)


def acc_sag(t):
    n = acc_count(t)
    # 着いた直後に少しはずむ
    s = n * ACC_SAG_PER
    if n:
        u = t - (ACC_DROPS[n - 1] + T_FALL)
        s += ACC_SAG_PER * 3 * math.exp(-u * 14) * math.sin(u * 60)
    return s


def flat_sag(t):
    l1 = FLAT_DROPS[0] + T_FALL
    l2 = FLAT_DROPS[1] + T_FALL
    if t < l1:
        return 0.0
    if t < l2:
        u = t - l1
        return FLAT_SAG[0] * (1 - math.exp(-u * 10) * math.cos(u * 30))
    if t < T_COLLAPSE:
        u = (t - l2) / (T_COLLAPSE - l2)
        return FLAT_SAG[0] + (FLAT_SAG[1] - FLAT_SAG[0]) * u
    u = t - T_COLLAPSE
    return FLAT_SAG[1] + 0.5 * 2.2 * u * u      # 折れて一気に沈む


def flat_count(t):
    return sum(1 for d in FLAT_DROPS if t >= d + T_FALL)


SHOTS = [("A", 0.0, T2), ("B", T2, T2 + 5.0), ("C", T2 + 5.0, DURATION)]


def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "t_ans": T_ANS, "t2": T2,
           "flat_land": [d + T_FALL for d in FLAT_DROPS], "t_collapse": T_COLLAPSE, "t_slip": T_SLIP,
           "acc_land": [d + T_FALL for d in ACC_DROPS], "shots": SHOTS}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    export()
    print("collapse", round(T_COLLAPSE, 2), "last", round(T_LAST, 2), "ans", round(T_ANS, 2), "dur", DURATION, "drops at 10/30/60:",
          [round(ACC_DROPS[k], 2) for k in (9, 29, 59)])
