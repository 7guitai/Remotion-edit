"""時間軸と物の動き（無声版）。本の山2つの間にパスタを渡し、1kgのおもりを中央に落とす。
1本・5本・10本・20本は折れて、25本で耐える。段ごとにカットで切りかえる。
Blender・音・Remotion で共有。python3 plan.py で data/timeline.json。"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
G = 9.8
STACK_H = 0.152                    # 本の山の高さ
TOP_Z = TABLE_Z + STACK_H          # パスタが乗る面
HALF = 0.10                        # 支点（本の内側の角）x=±HALF
PASTA_L = 0.25
PASTA_D = 0.0017
PITCH = 0.00185
W_R = 0.026                        # おもりの底の半径
W_H = 0.072                        # おもりの全高
DROP = 0.045                       # 落とす高さ（おもりの底とパスタの上の間）

# 段: 本数, 開始, 折れるまでの時間（None=耐える）, 折れる直前のたわみ(m)
STAGES = [
    dict(n=1,  t0=0.0,  hold=0.02, sag=0.004),
    dict(n=5,  t0=2.3,  hold=0.16, sag=0.006),
    dict(n=10, t0=4.8,  hold=0.60, sag=0.009),
    dict(n=20, t0=7.9,  hold=2.70, sag=0.014),
    dict(n=25, t0=13.1, hold=None, sag=0.011),
]
DURATION = 20.0
NFR = int(round(DURATION * FPS))
T_ANS = 16.6
T_FALL = math.sqrt(2 * DROP / G)
LEAD = 0.05                        # 段の頭からおもりが動いている（1フレーム目から動く）


def stage_at(t):
    k = 0
    for i, s in enumerate(STAGES):
        if t >= s["t0"]:
            k = i
    return k


def t_end(i):
    return STAGES[i + 1]["t0"] if i + 1 < len(STAGES) else DURATION


def t_land(i):
    return STAGES[i]["t0"] + T_FALL - LEAD


def t_break(i):
    h = STAGES[i]["hold"]
    return None if h is None else t_land(i) + h


def sag(i, t):
    """中央のたわみ（m）。着地で沈み、折れる段はじわじわ増える。耐える段は減衰振動して落ち着く"""
    s = STAGES[i]
    tl = t_land(i)
    if t < tl:
        return 0.0
    u = t - tl
    if s["hold"] is None:
        d = s["sag"]
        return d * (1 - math.exp(-u * 9) * math.cos(u * 46)) + 0.0012 * min(1, u / 4)
    tb = t_break(i)
    u = min(u, s["hold"])
    if s["hold"] < 0.1:
        return s["sag"] * min(1, u / max(0.01, s["hold"]))
    q = u / s["hold"]
    base = 0.55 * (1 - math.exp(-u * 30) * math.cos(u * 40))
    return s["sag"] * (base + 0.45 * q ** 2.2)


def shape(x):
    """たわみの形（中央=1、支点=0）"""
    u = min(1.0, abs(x) / HALF)
    return (1 - u) ** 2 * (1 + 2 * u)


def weight_z(i, t):
    """おもりの底の高さ"""
    s = STAGES[i]
    top = TOP_Z + PASTA_D
    tl = t_land(i)
    if t < tl:
        u = t - (s["t0"] - LEAD)
        return top + DROP - 0.5 * G * u * u
    tb = t_break(i)
    if tb is None or t < tb:
        return top - sag(i, t)
    # 折れた後: 机まで落ちて少し跳ねる
    z0 = top - sag(i, tb)
    u = t - tb
    zf = TABLE_Z
    tf = math.sqrt(2 * (z0 - zf) / G)
    if u < tf:
        return z0 - 0.5 * G * u * u
    v = G * tf * 0.18
    u2 = u - tf
    tb2 = 2 * v / G
    if u2 < tb2:
        return zf + v * u2 - 0.5 * G * u2 * u2
    return zf


def weight_land_table(i):
    tb = t_break(i)
    if tb is None:
        return None
    z0 = TOP_Z + PASTA_D - sag(i, tb)
    return tb + math.sqrt(2 * (z0 - TABLE_Z) / G)


SHOTS = [("A", 0.0, 2.3), ("A2", 2.3, 4.8), ("B", 4.8, 7.9), ("C", 7.9, 13.1), ("D", 13.1, DURATION)]


def export():
    out = {"fps": FPS, "duration": DURATION, "nfr": NFR, "t_ans": T_ANS,
           "stages": [{"n": s["n"], "t0": s["t0"], "t_land": t_land(i), "t_break": t_break(i),
                       "t_table": weight_land_table(i)} for i, s in enumerate(STAGES)],
           "shots": SHOTS}
    (ROOT / "data").mkdir(exist_ok=True)
    json.dump(out, open(ROOT / "data/timeline.json", "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    export()
    for i, s in enumerate(STAGES):
        print(s["n"], "land", round(t_land(i), 3), "break", t_break(i) and round(t_break(i), 3), "table", weight_land_table(i) and round(weight_land_table(i), 3))
