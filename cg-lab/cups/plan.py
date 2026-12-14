"""時間軸と物の動き（無声版）。逆さの紙コップの上に板をのせ、10kgの鉄の円盤6枚（60kg）を重ねて下ろす。
1個・2個・3個はつぶれ、4個で耐える。段ごとにカットで切りかえ、3個はつぶれる所、4個はのる瞬間をスローに。
Blender・音・Remotion で共有。python3 plan.py で data/timeline.json。

紙コップ1個（逆さ・真上から）は約18kgまで耐えるとした。60kg / 3 = 20kg > 18kg でつぶれ、60kg / 4 = 15kg で耐える。"""
import json, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent
EDIT = json.load(open(ROOT / "edit.json"))
FPS = EDIT["fps"]
TABLE_Z = 0.75
G = 9.8
CUP_H = 0.082                     # 紙コップの高さ
CUP_RB = 0.036                    # 口（下・机側）の半径
CUP_RT = 0.026                    # 底（上・板側）の半径
H_CR = 0.022                      # つぶれた高さ
BOARD = (0.30, 0.30, 0.012)       # 板
PLATE_R = 0.115                   # 鉄の円盤の半径
PLATE_T = 0.028
N_PLATES = 6
DROP0 = 0.035                     # 段の頭で、板は接地のこれだけ上
T_C = 0.40                        # 接地（実時間）
EL = {1: 0.0025, 2: 0.0025, 3: 0.003, 4: 0.0028}   # 接地後の弾性の縮み
RESIST = {1: 0.07, 2: 0.22, 3: 0.55}               # つぶれ始めるまで
G_EFF = 6.5                       # つぶれながら落ちる加速度
TILT = {1: (0.0, 5.0), 2: (5.0, 0.0), 3: (1.2, -0.8)}   # 着地後の傾き（x軸, y軸 回転・度）
LEAD = 0.10                       # 段の頭で、もう下ろし始めている

STAGES = [
    dict(n=1, t0=0.0, dur=1.9, slow=None),
    dict(n=2, t0=1.9, dur=2.1, slow=None),
    dict(n=3, t0=4.0, dur=3.5, slow=(0.70, 2.50, 0.25)),
    dict(n=4, t0=7.5, dur=7.6, slow=(0.18, 1.00, 0.30)),
]
DURATION = STAGES[-1]["t0"] + STAGES[-1]["dur"]
NFR = int(round(DURATION * FPS))
T_ANS = STAGES[-1]["t0"] + 3.0
CUP_XY = {
    1: [(0.0, 0.0)],
    2: [(-0.105, 0.0), (0.105, 0.0)],
    3: [(0.0, 0.105), (-0.091, -0.0525), (0.091, -0.0525)],
    4: [(-0.098, -0.098), (0.098, -0.098), (-0.098, 0.098), (0.098, 0.098)],
}


def smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def warp(i, u):
    s = STAGES[i]
    if s["slow"] is None:
        return u + LEAD
    u1, u2, r = s["slow"]
    if u < u1:
        tau = u
    elif u < u2:
        tau = u1 + (u - u1) * r
    else:
        tau = u1 + (u2 - u1) * r + (u - u2)
    return tau + LEAD


def unwarp(i, tau):
    s = STAGES[i]
    t = tau - LEAD
    if s["slow"] is None:
        return t
    u1, u2, r = s["slow"]
    if t < u1:
        return t
    if t < u1 + (u2 - u1) * r:
        return u1 + (t - u1) / r
    return u2 + (t - u1 - (u2 - u1) * r)


def t_video(i, tau):
    return STAGES[i]["t0"] + unwarp(i, tau)


def crush_times(n):
    """(つぶれ始め, 着地) 実時間"""
    if n not in RESIST:
        return None, None
    tb = T_C + RESIST[n]
    drop = CUP_H - EL[n] - H_CR
    return tb, tb + math.sqrt(2 * drop / G_EFF)


def state(n, tau):
    """実時間 tau → dict(h=コップの今の高さ, crush=0..1, tilt=(rx,ry)度, wob=板のゆれ)"""
    el = EL[n]
    if tau < T_C:
        return dict(h=CUP_H, gap=DROP0 * (1 - smooth(tau / T_C)) ** 1.0, crush=0.0, tilt=(0.0, 0.0), sq=0.0)
    tb, tl = crush_times(n)
    u = tau - T_C
    if tb is None or tau < tb:
        # 接地 → 弾性で縮む（耐える段は減衰しながら落ち着く）
        if tb is None:
            d = el * (1 - math.exp(-u / 0.05) * math.cos(u * 38))
        else:
            d = el * smooth(u / max(0.05, RESIST[n]))
            d += 0.0006 * math.sin(u * 90) * (u / RESIST[n])   # つぶれる直前のふるえ
        return dict(h=CUP_H - d, gap=0.0, crush=0.0, tilt=(0.0, 0.0), sq=d / CUP_H)
    drop = CUP_H - el - H_CR
    if tau < tl:
        v = tau - tb
        dz = 0.5 * G_EFF * v * v
        c = dz / drop
        tx, ty = TILT[n]
        return dict(h=CUP_H - el - dz, gap=0.0, crush=c, tilt=(tx * c ** 2, ty * c ** 2), sq=el / CUP_H * (1 - c))
    v = tau - tl
    b = 0.004 * math.exp(-v / 0.06) * abs(math.sin(v * 45))
    tx, ty = TILT[n]
    return dict(h=H_CR + b, gap=0.0, crush=1.0, tilt=(tx, ty), sq=0.0)


def stage_at(t):
    k = 0
    for i, s in enumerate(STAGES):
        if t >= s["t0"]:
            k = i
    return k


def at(t):
    i = stage_at(t)
    s = STAGES[i]
    return i, state(s["n"], warp(i, t - s["t0"]))


def events():
    ev = []
    for i, s in enumerate(STAGES):
        tb, tl = crush_times(s["n"])
        ev.append(dict(n=s["n"], t0=s["t0"], t_contact=t_video(i, T_C),
                       t_break=t_video(i, tb) if tb else None, t_table=t_video(i, tl) if tl else None))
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
    print("duration", DURATION, "nfr", NFR, "t_ans", T_ANS)
